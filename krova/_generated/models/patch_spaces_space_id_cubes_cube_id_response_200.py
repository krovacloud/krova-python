from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.cube import Cube


T = TypeVar("T", bound="PatchSpacesSpaceIdCubesCubeIdResponse200")


@_attrs_define
class PatchSpacesSpaceIdCubesCubeIdResponse200:
    """
    Attributes:
        cube (Cube):  Example: {'autoSnapshots': True, 'backupOnDelete': True, 'billing': 'pool', 'cancelAtCycleEnd':
            False, 'createdAt': '2026-01-01T00:00:00Z', 'deleteAfter': None, 'deleteAt': None, 'deleteWhenStopped': False,
            'id': 'tz4a98xxat96iws9zmbrgj3a', 'idleAction': 'stop', 'idleTimeoutMinutes': None, 'image': 'ubuntu-24.04',
            'labels': {}, 'lastActiveAt': '2026-01-01T00:05:00Z', 'lastError': None, 'monthlyPriceUsd': None, 'name': 'my-
            cube', 'operation': None, 'paidThrough': None, 'publicIpv4': None, 'resources': {'diskGb': 5, 'ramGb': 1,
            'vcpu': 1}, 'sandbox': False, 'sshUser': 'ubuntu', 'state': 'running', 'terminationProtection': False,
            'terminationProtectionChangedAt': None, 'terminationProtectionChangedBy': None, 'updatedAt':
            '2026-01-01T00:05:00Z'}.
    """

    cube: Cube
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        cube = self.cube.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "cube": cube,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube import Cube

        d = dict(src_dict)
        cube = Cube.from_dict(d.pop("cube"))

        patch_spaces_space_id_cubes_cube_id_response_200 = cls(
            cube=cube,
        )

        patch_spaces_space_id_cubes_cube_id_response_200.additional_properties = d
        return patch_spaces_space_id_cubes_cube_id_response_200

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
