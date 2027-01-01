from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.put_spaces_space_id_env_body_scope import PutSpacesSpaceIdEnvBodyScope
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.put_spaces_space_id_env_body_descriptions import (
        PutSpacesSpaceIdEnvBodyDescriptions,
    )
    from ..models.put_spaces_space_id_env_body_scope_flags import (
        PutSpacesSpaceIdEnvBodyScopeFlags,
    )
    from ..models.put_spaces_space_id_env_body_secret_flags import (
        PutSpacesSpaceIdEnvBodySecretFlags,
    )
    from ..models.put_spaces_space_id_env_body_set import PutSpacesSpaceIdEnvBodySet


T = TypeVar("T", bound="PutSpacesSpaceIdEnvBody")


@_attrs_define
class PutSpacesSpaceIdEnvBody:
    """
    Attributes:
        descriptions (PutSpacesSpaceIdEnvBodyDescriptions | Unset): Optional description per key (null clears it).
        scope (PutSpacesSpaceIdEnvBodyScope | Unset): Scope for every key in set when omitted from scopeFlags.
        scope_flags (PutSpacesSpaceIdEnvBodyScopeFlags | Unset): Per-key scope edits without a value.
        secret (bool | Unset): Mark every key in set as secret.
        secret_flags (PutSpacesSpaceIdEnvBodySecretFlags | Unset): Per-key secret flag edits without a value.
        set_ (PutSpacesSpaceIdEnvBodySet | Unset): Keys to set or update (merge-only). Values are never returned.
        unset (list[str] | Unset): Key names to remove.
    """

    descriptions: PutSpacesSpaceIdEnvBodyDescriptions | Unset = UNSET
    scope: PutSpacesSpaceIdEnvBodyScope | Unset = UNSET
    scope_flags: PutSpacesSpaceIdEnvBodyScopeFlags | Unset = UNSET
    secret: bool | Unset = UNSET
    secret_flags: PutSpacesSpaceIdEnvBodySecretFlags | Unset = UNSET
    set_: PutSpacesSpaceIdEnvBodySet | Unset = UNSET
    unset: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        descriptions: dict[str, Any] | Unset = UNSET
        if not isinstance(self.descriptions, Unset):
            descriptions = self.descriptions.to_dict()

        scope: str | Unset = UNSET
        if not isinstance(self.scope, Unset):
            scope = self.scope.value

        scope_flags: dict[str, Any] | Unset = UNSET
        if not isinstance(self.scope_flags, Unset):
            scope_flags = self.scope_flags.to_dict()

        secret = self.secret

        secret_flags: dict[str, Any] | Unset = UNSET
        if not isinstance(self.secret_flags, Unset):
            secret_flags = self.secret_flags.to_dict()

        set_: dict[str, Any] | Unset = UNSET
        if not isinstance(self.set_, Unset):
            set_ = self.set_.to_dict()

        unset: list[str] | Unset = UNSET
        if not isinstance(self.unset, Unset):
            unset = self.unset

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if descriptions is not UNSET:
            field_dict["descriptions"] = descriptions
        if scope is not UNSET:
            field_dict["scope"] = scope
        if scope_flags is not UNSET:
            field_dict["scopeFlags"] = scope_flags
        if secret is not UNSET:
            field_dict["secret"] = secret
        if secret_flags is not UNSET:
            field_dict["secretFlags"] = secret_flags
        if set_ is not UNSET:
            field_dict["set"] = set_
        if unset is not UNSET:
            field_dict["unset"] = unset

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.put_spaces_space_id_env_body_descriptions import (
            PutSpacesSpaceIdEnvBodyDescriptions,
        )
        from ..models.put_spaces_space_id_env_body_scope_flags import (
            PutSpacesSpaceIdEnvBodyScopeFlags,
        )
        from ..models.put_spaces_space_id_env_body_secret_flags import (
            PutSpacesSpaceIdEnvBodySecretFlags,
        )
        from ..models.put_spaces_space_id_env_body_set import PutSpacesSpaceIdEnvBodySet

        d = dict(src_dict)
        _descriptions = d.pop("descriptions", UNSET)
        descriptions: PutSpacesSpaceIdEnvBodyDescriptions | Unset
        if isinstance(_descriptions, Unset):
            descriptions = UNSET
        else:
            descriptions = PutSpacesSpaceIdEnvBodyDescriptions.from_dict(_descriptions)

        _scope = d.pop("scope", UNSET)
        scope: PutSpacesSpaceIdEnvBodyScope | Unset
        if isinstance(_scope, Unset):
            scope = UNSET
        else:
            scope = PutSpacesSpaceIdEnvBodyScope(_scope)

        _scope_flags = d.pop("scopeFlags", UNSET)
        scope_flags: PutSpacesSpaceIdEnvBodyScopeFlags | Unset
        if isinstance(_scope_flags, Unset):
            scope_flags = UNSET
        else:
            scope_flags = PutSpacesSpaceIdEnvBodyScopeFlags.from_dict(_scope_flags)

        secret = d.pop("secret", UNSET)

        _secret_flags = d.pop("secretFlags", UNSET)
        secret_flags: PutSpacesSpaceIdEnvBodySecretFlags | Unset
        if isinstance(_secret_flags, Unset):
            secret_flags = UNSET
        else:
            secret_flags = PutSpacesSpaceIdEnvBodySecretFlags.from_dict(_secret_flags)

        _set_ = d.pop("set", UNSET)
        set_: PutSpacesSpaceIdEnvBodySet | Unset
        if isinstance(_set_, Unset):
            set_ = UNSET
        else:
            set_ = PutSpacesSpaceIdEnvBodySet.from_dict(_set_)

        unset = cast(list[str], d.pop("unset", UNSET))

        put_spaces_space_id_env_body = cls(
            descriptions=descriptions,
            scope=scope,
            scope_flags=scope_flags,
            secret=secret,
            secret_flags=secret_flags,
            set_=set_,
            unset=unset,
        )

        put_spaces_space_id_env_body.additional_properties = d
        return put_spaces_space_id_env_body

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
