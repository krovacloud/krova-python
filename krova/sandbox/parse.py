"""Read a spec from YAML or JSON text, safely.

JSON is YAML. The reader follows the YAML 1.2 core schema, so ``yes``, ``no`` and ``on`` are
strings, ``0644`` is the number 644 (not octal) and a date stays text. It refuses duplicate keys,
more than one document, merge keys (``<<`` stays a plain key, which the schema then refuses),
every tag that is not a plain string, list, map, number, boolean or null, and an alias bomb.
Nothing here can build an object from a tag, as ``yaml.load`` with an unsafe loader can.
"""

from __future__ import annotations

import re
from typing import Any

import yaml
from yaml.constructor import ConstructorError, SafeConstructor
from yaml.nodes import MappingNode, Node, ScalarNode

from .types import SpecError, SpecIssue

# Longest spec text read. A spec is configuration, not data.
MAX_SPEC_BYTES = 256 * 1024
# The most aliases (``*name``) one document may use, and the most values it may hold.
MAX_ALIASES = 20
MAX_NODES = 200_000
_BOM = chr(0xFEFF)

_NULL = re.compile(r"^(?:~|null|Null|NULL|)$")
_BOOL = re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$")
_INT = re.compile(r"^(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)$")
_FLOAT = re.compile(
    r"^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?"
    r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$"
)


class _SpecLoader(yaml.SafeLoader):
    """YAML 1.2 core schema, duplicate keys refused, no merge keys, only the plain tags."""


def _build_loader() -> None:
    _SpecLoader.yaml_implicit_resolvers = {}
    # Registered in the order the core schema tries them; an int is tried before a float.
    for tag, regex, first in (
        ("tag:yaml.org,2002:null", _NULL, ["~", "n", "N", ""]),
        ("tag:yaml.org,2002:bool", _BOOL, list("tTfF")),
        ("tag:yaml.org,2002:int", _INT, list("-+0123456789")),
        ("tag:yaml.org,2002:float", _FLOAT, list("-+0123456789.")),
    ):
        _SpecLoader.add_implicit_resolver(tag, regex, first)

    def construct_null(loader: SafeConstructor, node: Node) -> None:
        loader.construct_scalar(node)
        return None

    def construct_bool(loader: SafeConstructor, node: Node) -> bool:
        return str(loader.construct_scalar(node)).lower() == "true"

    def construct_int(loader: SafeConstructor, node: Node) -> int:
        text = str(loader.construct_scalar(node))
        try:
            if text.startswith("0o"):
                return int(text[2:], 8)
            if text.startswith("0x"):
                return int(text[2:], 16)
            return int(text, 10)
        except ValueError:
            # Python refuses to turn thousands of digits into an int: say so as a spec error.
            raise ConstructorError(
                None, None, "an integer with more digits than a spec can use", node.start_mark
            ) from None

    def construct_float(loader: SafeConstructor, node: Node) -> float:
        text = str(loader.construct_scalar(node)).lower()
        if text.endswith(".inf"):
            return float("-inf") if text.startswith("-") else float("inf")
        if text == ".nan":
            return float("nan")
        return float(text)

    # Only these tags build anything; every other tag has no constructor and is an error.
    _SpecLoader.yaml_constructors = {
        "tag:yaml.org,2002:null": construct_null,
        "tag:yaml.org,2002:bool": construct_bool,
        "tag:yaml.org,2002:int": construct_int,
        "tag:yaml.org,2002:float": construct_float,
        "tag:yaml.org,2002:str": SafeConstructor.construct_yaml_str,
        "tag:yaml.org,2002:seq": SafeConstructor.construct_yaml_seq,
        "tag:yaml.org,2002:map": SafeConstructor.construct_yaml_map,
        # Without this entry an unknown tag is read as a plain value; with it, it is an error.
        None: SafeConstructor.construct_undefined,
    }


def _construct_mapping(self: _SpecLoader, node: MappingNode, deep: bool = False) -> dict[Any, Any]:
    # No flatten_mapping: a merge key is not special here.
    if not isinstance(node, MappingNode):
        raise ConstructorError(
            None, None, f"expected a mapping node, but found {node.id}", node.start_mark
        )
    mapping: dict[str, Any] = {}
    for key_node, value_node in node.value:
        if not isinstance(key_node, ScalarNode):
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                "a key must be plain text",
                key_node.start_mark,
            )
        # Keys are the text as written, so 1: and true: are the keys "1" and "true".
        key = str(key_node.value)
        if key in mapping:
            raise ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found a duplicate key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = self.construct_object(value_node, deep=deep)
    return mapping


_SpecLoader.construct_mapping = _construct_mapping  # type: ignore[method-assign]
_build_loader()


def _fail(message: str) -> SpecError:
    return SpecError([SpecIssue("", message)])


def _line_of(error: yaml.YAMLError) -> str:
    mark = getattr(error, "problem_mark", None) or getattr(error, "context_mark", None)
    problem = getattr(error, "problem", None) or getattr(error, "context", None) or "syntax error"
    where = f" (line {mark.line + 1}, column {mark.column + 1})" if mark is not None else ""
    return f"The spec could not be read: {problem}{where}."


def parse_spec_text(text: str) -> Any:
    """Read a spec from YAML or JSON text and return the plain value; it checks nothing else.

    Raises ``SpecError`` for a syntax error (with the line), a duplicate key, more than one
    document, an unsafe tag, an alias bomb, empty input or text over 256 KB.
    """
    if len(text.encode("utf-8", "surrogatepass")) > MAX_SPEC_BYTES:
        raise _fail(f"The spec is too large: the limit is {MAX_SPEC_BYTES // 1024} KB.")
    # A leading byte order mark is not content.
    source = text[1:] if text.startswith(_BOM) else text
    try:
        events = yaml.parse(source, Loader=_SpecLoader)
        aliases = sum(1 for event in events if isinstance(event, yaml.AliasEvent))
    except yaml.YAMLError as error:
        raise _fail(_line_of(error)) from None
    if aliases > MAX_ALIASES:
        raise _fail(f"The spec uses {aliases} aliases; the limit is {MAX_ALIASES}.")
    loader = _SpecLoader(source)
    try:
        value = loader.get_single_data()
    except yaml.YAMLError as error:
        raise _fail(_line_of(error)) from None
    finally:
        loader.dispose()
    if value is None:
        raise _fail("The spec is empty.")
    return value
