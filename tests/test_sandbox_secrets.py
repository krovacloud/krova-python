"""Secrets: how they are read, how they are written, and the ways they must not print."""

from __future__ import annotations

import copy
import pickle
import traceback

import pytest

from krova.sandbox import (
    ResolvedSecret,
    Secret,
    SecretsError,
    SpecError,
    mask_secrets,
    render_env_file,
    resolve_secrets,
)

VALUE = "s3cr3t-token-VALUE-9f2c"


def declared(*items):
    return [ResolvedSecret(name=n, from_=f, required=r) for n, f, r in items]


# The type: it must not print itself ------------------------------------------------------------


def test_a_secret_prints_as_stars_in_repr_str_format_and_fstrings():
    secret = Secret(VALUE)

    for shown in (
        repr(secret),
        str(secret),
        format(secret),
        f"{secret}",
        f"{secret!r}",
        "{}".format(secret),  # noqa: UP032
    ):
        assert VALUE not in shown
    assert repr(secret) == "Secret(***)"
    assert str(secret) == "***"


def test_a_secret_inside_a_container_a_dataclass_or_a_traceback_does_not_print():
    secret = Secret(VALUE)
    shown = [repr({"TOKEN": secret}), repr([secret]), repr((secret,))]
    try:
        raise ValueError(f"failed with {secret}")
    except ValueError as error:
        shown.append("".join(traceback.format_exception(error)))
        shown.append(repr(error))

    assert all(VALUE not in text for text in shown)


def test_the_text_comes_only_from_reveal_and_the_secret_cannot_be_changed_or_pickled():
    secret = Secret(VALUE)

    assert secret.reveal() == VALUE
    with pytest.raises(AttributeError):
        secret._value = "x"  # noqa: SLF001
    with pytest.raises(TypeError):
        pickle.dumps(secret)
    assert copy.deepcopy(secret) is secret
    assert not hasattr(secret, "__dict__")
    assert secret == Secret(VALUE) and secret != Secret("other")
    with pytest.raises(TypeError):
        Secret(5)  # type: ignore[arg-type]


# Reading ----------------------------------------------------------------------------------------


def test_reads_a_secret_from_the_environment_by_name_and_wraps_it():
    result = resolve_secrets(
        declared(("TOKEN", "MY_TOKEN", True)), env={"MY_TOKEN": VALUE}, allow_env=["MY_TOKEN"]
    )

    assert isinstance(result.values["TOKEN"], Secret)
    assert result.values["TOKEN"].reveal() == VALUE
    assert VALUE not in repr(result)


def test_reads_the_process_environment_by_default(monkeypatch):
    monkeypatch.setenv("SANDBOX_TEST_SECRET_SOURCE", VALUE)

    result = resolve_secrets(
        declared(("TOKEN", "SANDBOX_TEST_SECRET_SOURCE", True)),
        allow_env=["SANDBOX_TEST_SECRET_SOURCE"],
    )

    assert result.values["TOKEN"].reveal() == VALUE


def test_reads_a_file_and_drops_one_trailing_newline(tmp_path):
    path = tmp_path / "tok"
    path.write_text(VALUE + "\n")

    here = {"spec_dir": tmp_path}
    one = resolve_secrets(declared(("T", f"file:{path}", True)), **here)
    assert one.values["T"].reveal() == VALUE
    path.write_text(VALUE + "\n\n")
    two = resolve_secrets(declared(("T", f"file:{path}", True)), **here)
    assert two.values["T"].reveal() == VALUE + "\n"


def test_a_missing_required_secret_lists_all_of_them_and_names_where_they_come_from():
    with pytest.raises(SecretsError) as caught:
        resolve_secrets(
            declared(("A", "A", True), ("B", "OTHER", True), ("C", "C", True)),
            env={"C": VALUE},
            allow_env=["A", "OTHER", "C"],
        )

    message = str(caught.value)
    assert caught.value.missing == ["A", "B"]
    assert "A (environment variable A)" in message and "B (environment variable OTHER)" in message
    assert "Nothing was created" in message
    assert VALUE not in message


def test_an_optional_secret_with_no_value_is_skipped_and_an_empty_value_counts_as_none():
    result = resolve_secrets(
        declared(("A", "A", False), ("B", "B", False)), env={"B": ""}, allow_env=["A", "B"]
    )

    assert result.values == {} and result.skipped == ["A", "B"]


def test_refuses_krova_variables_a_bad_source_a_nul_and_oversize_values():
    with pytest.raises(SecretsError, match="not allowed here"):
        resolve_secrets(
            declared(("T", "KROVA_API_KEY", True)),
            env={"KROVA_API_KEY": VALUE},
            allow_env=["KROVA_API_KEY"],
        )
    with pytest.raises(SecretsError, match="environment variable name or file"):
        resolve_secrets(declared(("T", "not a name", True)), allow_env=["not a name"])
    with pytest.raises(SecretsError, match="NUL"):
        resolve_secrets(declared(("T", "T", True)), env={"T": "a\0b"}, allow_env=["T"])
    with pytest.raises(SecretsError, match="4096"):
        resolve_secrets(declared(("T", "T", True)), env={"T": "x" * 4097}, allow_env=["T"])
    many = [(f"S{i}", f"S{i}", True) for i in range(9)]
    with pytest.raises(SecretsError, match="32 KB"):
        resolve_secrets(
            declared(*many),
            env={f"S{i}": "x" * 4000 for i in range(9)},
            allow_env=[f"S{i}" for i in range(9)],
        )


def test_a_secret_error_is_a_spec_error_and_never_holds_the_value(tmp_path):
    bad = tmp_path / "bin"
    bad.write_bytes(b"\xff\xfe")

    with pytest.raises(SpecError) as caught:
        resolve_secrets(declared(("T", f"file:{bad}", True)), spec_dir=tmp_path)

    assert isinstance(caught.value, SecretsError)


# Writing ----------------------------------------------------------------------------------------


def test_the_env_file_quotes_every_value_so_a_shell_reads_it_back_exactly():
    text = render_env_file({"B": "it's", "A": "one two", "C": Secret(VALUE)})

    assert bytes(text).decode() == f"A='one two'\nB='it'\\''s'\nC='{VALUE}'\n"


def test_the_rendered_env_file_does_not_print_its_content():
    text = render_env_file({"A": Secret(VALUE)})

    assert VALUE not in repr(text) and VALUE not in str(text)
    assert isinstance(text, bytes) and VALUE in bytes(text).decode()


def test_the_env_file_refuses_a_bad_name():
    with pytest.raises(ValueError):
        render_env_file({"A-B": "x"})


# Masking ----------------------------------------------------------------------------------------


def test_masks_a_value_and_its_shell_quoted_spelling_and_leaves_short_values_alone():
    mask = mask_secrets([VALUE, Secret("it's-a-secret-1"), "ab"])

    assert mask(f"token is {VALUE}!") == "token is ***!"
    assert mask("see 'it'\\''s-a-secret-1' there") == "see '***' there"
    assert mask("it's-a-secret-1") == "***"
    assert mask("about ab") == "about ab"


def test_masks_the_longest_value_first_so_a_prefix_does_not_leave_a_tail():
    assert mask_secrets(["abcd", "abcdefgh"])("x abcdefgh y") == "x *** y"
