"""Open enums: a value the API adds later must not break the call that reads it.

The generated models read a string field that the OpenAPI document lists as an enum (a Cube's
``state`` or ``billing``, a backup's ``status``) with ``Enum(value)``, which raises ``ValueError``
for a value the SDK has never seen. Krova adds states and kinds over time, and one new value would
then make ``cubes.list`` fail for every Cube in the Space. ``scripts/open_enums.py`` gives every
enum that is read from a response a ``_missing_`` hook that calls ``open_enum_member``, which makes
a member for the unknown value instead. It compares equal to the plain string, its ``.value`` is
that string, and it is not one of the members the SDK knows, so ``cube.state`` still reads the text
the API sent and code that tests for the known members works as before.

Enums that only appear in a request body stay closed on purpose: the SDK still rejects a wrong
argument before anything is sent.
"""

from __future__ import annotations

from enum import Enum
from typing import Any


def open_enum_member(cls: type[Enum], value: Any) -> Enum | None:
    """A member of ``cls`` for a string value the enum does not list, or ``None`` for anything
    else (which Python then refuses with its usual ``ValueError``)."""
    if not isinstance(value, str):
        return None
    member = str.__new__(cls, value)  # type: ignore[call-overload]
    member._name_ = value
    member._value_ = value
    return member
