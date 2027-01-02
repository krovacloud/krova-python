from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_status import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_actor import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemActor,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_error_type_0 import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_release_type_0 import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_rollback_of_type_0 import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_source_detail import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemSourceDetail,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_timings import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTimings,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_trigger import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTrigger,
    )
    from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_verify_type_0 import (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem")


@_attrs_define
class GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItem:
    """A deployment with its applicable step timeline, duration, trigger and actor, source repo/branch/commit or image and
    digest, release number and short digest, verify result, and mapped error copy. Never includes environment values or
    tokens.

        Example:
            {'actor': {'kind': 'webhook', 'label': 'GitHub webhook', 'name': None, 'userId': None}, 'appId': 'app_1',
                'appName': 'atlas-web', 'attempt': 1, 'createdAt': '2026-12-29T10:00:00.000Z', 'currentStep': None,
                'durationMs': 102000, 'error': None, 'errorCode': None, 'errorMessage': None, 'failedStep': None, 'finishedAt':
                '2026-12-29T10:01:44.000Z', 'id': 'dep_1', 'message': None, 'phase': None, 'release': {'id': 'rel_1',
                'imageDigest': 'sha256:9c27f8d1e4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1', 'imageRef':
                'registry.krova.cloud/apps/atlas-web', 'number': 4821, 'shortCommit': 'c41f2ab', 'shortDigest': '9c27f8d1e4a5',
                'sourceCommit': 'c41f2ab9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3'}, 'releaseId': 'rel_1', 'releaseNumber': 4821,
                'rollbackOf': None, 'servedProbeAt': '2026-12-29T10:01:42.000Z', 'source': {'owner': 'acme', 'provider':
                'github', 'ref': 'main', 'repo': 'atlas-web', 'type': 'git'}, 'sourceDetail': {'branch': 'main', 'commit':
                'c41f2ab9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3', 'digest': None, 'image': None, 'kind': 'git', 'provider': 'github',
                'repository': 'acme/atlas-web', 'shortCommit': 'c41f2ab', 'shortDigest': None}, 'startedAt':
                '2026-12-29T10:00:02.000Z', 'status': 'succeeded', 'steps': [{'key': 'build', 'label': 'Build', 'state':
                'done'}, {'key': 'publish', 'label': 'Publish', 'state': 'done'}, {'key': 'start', 'label': 'Start', 'state':
                'done'}, {'key': 'verify', 'label': 'Verify', 'state': 'done'}, {'key': 'live', 'label': 'Live', 'state':
                'done'}], 'timings': {'durationMs': 102000, 'finishedAt': '2026-12-29T10:01:44.000Z', 'queuedAt':
                '2026-12-29T10:00:00.000Z', 'startedAt': '2026-12-29T10:00:02.000Z'}, 'trigger': {'branch': 'main', 'commit':
                'c41f2ab9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3', 'kind': 'auto_deploy', 'label': 'GitHub push', 'repository':
                'acme/atlas-web', 'via': 'github'}, 'verify': {'attempts': 1, 'durationMs': 420, 'hostname': 'atlas-
                web.k3f9.a04.2sc.dev', 'lastErrorCode': None, 'lastHttpStatus': 200, 'state': 'passed', 'via': 'edge'},
                'verifyAttempts': 1, 'verifyHostname': 'atlas-web.k3f9.a04.2sc.dev', 'verifyLastErrorCode': None,
                'verifyLastHttpStatus': 200, 'verifyState': 'passed', 'verifyVia': 'edge'}

        Attributes:
            actor (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemActor | Unset):
            app_id (str | Unset):
            app_name (str | Unset):
            attempt (int | Unset):
            created_at (str | Unset):
            current_step (None | str | Unset):
            duration_ms (int | None | Unset):
            error (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0 | None | Unset):
            error_code (None | str | Unset):
            error_message (None | str | Unset):
            failed_step (None | str | Unset):
            id (str | Unset):
            phase (None | str | Unset):
            release (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0 | None | Unset):
            release_number (int | None | Unset):
            rollback_of (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0 | None | Unset):
            served_probe_at (None | str | Unset):
            source_detail (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemSourceDetail | Unset):
            status (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus | Unset):
            steps (list[GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem] | Unset):
            timings (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTimings | Unset):
            trigger (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTrigger | Unset):
            verify (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0 | None | Unset):
            verify_state (None | str | Unset):
    """

    actor: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemActor | Unset = UNSET
    app_id: str | Unset = UNSET
    app_name: str | Unset = UNSET
    attempt: int | Unset = UNSET
    created_at: str | Unset = UNSET
    current_step: None | str | Unset = UNSET
    duration_ms: int | None | Unset = UNSET
    error: (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0 | None | Unset
    ) = UNSET
    error_code: None | str | Unset = UNSET
    error_message: None | str | Unset = UNSET
    failed_step: None | str | Unset = UNSET
    id: str | Unset = UNSET
    phase: None | str | Unset = UNSET
    release: (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0
        | None
        | Unset
    ) = UNSET
    release_number: int | None | Unset = UNSET
    rollback_of: (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0
        | None
        | Unset
    ) = UNSET
    served_probe_at: None | str | Unset = UNSET
    source_detail: (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemSourceDetail | Unset
    ) = UNSET
    status: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus | Unset = UNSET
    steps: (
        list[GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem] | Unset
    ) = UNSET
    timings: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTimings | Unset = (
        UNSET
    )
    trigger: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTrigger | Unset = (
        UNSET
    )
    verify: (
        GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0 | None | Unset
    ) = UNSET
    verify_state: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_error_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_release_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_rollback_of_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_verify_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0,
        )

        actor: dict[str, Any] | Unset = UNSET
        if not isinstance(self.actor, Unset):
            actor = self.actor.to_dict()

        app_id = self.app_id

        app_name = self.app_name

        attempt = self.attempt

        created_at = self.created_at

        current_step: None | str | Unset
        if isinstance(self.current_step, Unset):
            current_step = UNSET
        else:
            current_step = self.current_step

        duration_ms: int | None | Unset
        if isinstance(self.duration_ms, Unset):
            duration_ms = UNSET
        else:
            duration_ms = self.duration_ms

        error: dict[str, Any] | None | Unset
        if isinstance(self.error, Unset):
            error = UNSET
        elif isinstance(
            self.error, GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0
        ):
            error = self.error.to_dict()
        else:
            error = self.error

        error_code: None | str | Unset
        if isinstance(self.error_code, Unset):
            error_code = UNSET
        else:
            error_code = self.error_code

        error_message: None | str | Unset
        if isinstance(self.error_message, Unset):
            error_message = UNSET
        else:
            error_message = self.error_message

        failed_step: None | str | Unset
        if isinstance(self.failed_step, Unset):
            failed_step = UNSET
        else:
            failed_step = self.failed_step

        id = self.id

        phase: None | str | Unset
        if isinstance(self.phase, Unset):
            phase = UNSET
        else:
            phase = self.phase

        release: dict[str, Any] | None | Unset
        if isinstance(self.release, Unset):
            release = UNSET
        elif isinstance(
            self.release,
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0,
        ):
            release = self.release.to_dict()
        else:
            release = self.release

        release_number: int | None | Unset
        if isinstance(self.release_number, Unset):
            release_number = UNSET
        else:
            release_number = self.release_number

        rollback_of: dict[str, Any] | None | Unset
        if isinstance(self.rollback_of, Unset):
            rollback_of = UNSET
        elif isinstance(
            self.rollback_of,
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0,
        ):
            rollback_of = self.rollback_of.to_dict()
        else:
            rollback_of = self.rollback_of

        served_probe_at: None | str | Unset
        if isinstance(self.served_probe_at, Unset):
            served_probe_at = UNSET
        else:
            served_probe_at = self.served_probe_at

        source_detail: dict[str, Any] | Unset = UNSET
        if not isinstance(self.source_detail, Unset):
            source_detail = self.source_detail.to_dict()

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        steps: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.steps, Unset):
            steps = []
            for steps_item_data in self.steps:
                steps_item = steps_item_data.to_dict()
                steps.append(steps_item)

        timings: dict[str, Any] | Unset = UNSET
        if not isinstance(self.timings, Unset):
            timings = self.timings.to_dict()

        trigger: dict[str, Any] | Unset = UNSET
        if not isinstance(self.trigger, Unset):
            trigger = self.trigger.to_dict()

        verify: dict[str, Any] | None | Unset
        if isinstance(self.verify, Unset):
            verify = UNSET
        elif isinstance(
            self.verify,
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0,
        ):
            verify = self.verify.to_dict()
        else:
            verify = self.verify

        verify_state: None | str | Unset
        if isinstance(self.verify_state, Unset):
            verify_state = UNSET
        else:
            verify_state = self.verify_state

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if actor is not UNSET:
            field_dict["actor"] = actor
        if app_id is not UNSET:
            field_dict["appId"] = app_id
        if app_name is not UNSET:
            field_dict["appName"] = app_name
        if attempt is not UNSET:
            field_dict["attempt"] = attempt
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if current_step is not UNSET:
            field_dict["currentStep"] = current_step
        if duration_ms is not UNSET:
            field_dict["durationMs"] = duration_ms
        if error is not UNSET:
            field_dict["error"] = error
        if error_code is not UNSET:
            field_dict["errorCode"] = error_code
        if error_message is not UNSET:
            field_dict["errorMessage"] = error_message
        if failed_step is not UNSET:
            field_dict["failedStep"] = failed_step
        if id is not UNSET:
            field_dict["id"] = id
        if phase is not UNSET:
            field_dict["phase"] = phase
        if release is not UNSET:
            field_dict["release"] = release
        if release_number is not UNSET:
            field_dict["releaseNumber"] = release_number
        if rollback_of is not UNSET:
            field_dict["rollbackOf"] = rollback_of
        if served_probe_at is not UNSET:
            field_dict["servedProbeAt"] = served_probe_at
        if source_detail is not UNSET:
            field_dict["sourceDetail"] = source_detail
        if status is not UNSET:
            field_dict["status"] = status
        if steps is not UNSET:
            field_dict["steps"] = steps
        if timings is not UNSET:
            field_dict["timings"] = timings
        if trigger is not UNSET:
            field_dict["trigger"] = trigger
        if verify is not UNSET:
            field_dict["verify"] = verify
        if verify_state is not UNSET:
            field_dict["verifyState"] = verify_state

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_actor import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemActor,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_error_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_release_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_rollback_of_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_source_detail import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemSourceDetail,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_timings import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTimings,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_trigger import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTrigger,
        )
        from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_verify_type_0 import (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0,
        )

        d = dict(src_dict)
        _actor = d.pop("actor", UNSET)
        actor: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemActor | Unset
        if isinstance(_actor, Unset):
            actor = UNSET
        else:
            actor = (
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemActor.from_dict(
                    _actor
                )
            )

        app_id = d.pop("appId", UNSET)

        app_name = d.pop("appName", UNSET)

        attempt = d.pop("attempt", UNSET)

        created_at = d.pop("createdAt", UNSET)

        def _parse_current_step(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        current_step = _parse_current_step(d.pop("currentStep", UNSET))

        def _parse_duration_ms(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        duration_ms = _parse_duration_ms(d.pop("durationMs", UNSET))

        def _parse_error(
            data: object,
        ) -> (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0
            | None
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                error_type_0 = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0.from_dict(
                    data
                )

                return error_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemErrorType0
                | None
                | Unset,
                data,
            )

        error = _parse_error(d.pop("error", UNSET))

        def _parse_error_code(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        error_code = _parse_error_code(d.pop("errorCode", UNSET))

        def _parse_error_message(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        error_message = _parse_error_message(d.pop("errorMessage", UNSET))

        def _parse_failed_step(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        failed_step = _parse_failed_step(d.pop("failedStep", UNSET))

        id = d.pop("id", UNSET)

        def _parse_phase(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        phase = _parse_phase(d.pop("phase", UNSET))

        def _parse_release(
            data: object,
        ) -> (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0
            | None
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                release_type_0 = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0.from_dict(
                    data
                )

                return release_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemReleaseType0
                | None
                | Unset,
                data,
            )

        release = _parse_release(d.pop("release", UNSET))

        def _parse_release_number(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        release_number = _parse_release_number(d.pop("releaseNumber", UNSET))

        def _parse_rollback_of(
            data: object,
        ) -> (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0
            | None
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                rollback_of_type_0 = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0.from_dict(
                    data
                )

                return rollback_of_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemRollbackOfType0
                | None
                | Unset,
                data,
            )

        rollback_of = _parse_rollback_of(d.pop("rollbackOf", UNSET))

        def _parse_served_probe_at(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        served_probe_at = _parse_served_probe_at(d.pop("servedProbeAt", UNSET))

        _source_detail = d.pop("sourceDetail", UNSET)
        source_detail: (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemSourceDetail | Unset
        )
        if isinstance(_source_detail, Unset):
            source_detail = UNSET
        else:
            source_detail = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemSourceDetail.from_dict(
                _source_detail
            )

        _status = d.pop("status", UNSET)
        status: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus | Unset
        if isinstance(_status, Unset):
            status = UNSET
        else:
            status = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStatus(
                _status
            )

        _steps = d.pop("steps", UNSET)
        steps: (
            list[GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem]
            | Unset
        ) = UNSET
        if _steps is not UNSET:
            steps = []
            for steps_item_data in _steps:
                steps_item = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem.from_dict(
                    steps_item_data
                )

                steps.append(steps_item)

        _timings = d.pop("timings", UNSET)
        timings: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTimings | Unset
        if isinstance(_timings, Unset):
            timings = UNSET
        else:
            timings = (
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTimings.from_dict(
                    _timings
                )
            )

        _trigger = d.pop("trigger", UNSET)
        trigger: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTrigger | Unset
        if isinstance(_trigger, Unset):
            trigger = UNSET
        else:
            trigger = (
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemTrigger.from_dict(
                    _trigger
                )
            )

        def _parse_verify(
            data: object,
        ) -> (
            GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0
            | None
            | Unset
        ):
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                verify_type_0 = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0.from_dict(
                    data
                )

                return verify_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemVerifyType0
                | None
                | Unset,
                data,
            )

        verify = _parse_verify(d.pop("verify", UNSET))

        def _parse_verify_state(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        verify_state = _parse_verify_state(d.pop("verifyState", UNSET))

        get_spaces_space_id_apps_app_deployments_response_200_items_item = cls(
            actor=actor,
            app_id=app_id,
            app_name=app_name,
            attempt=attempt,
            created_at=created_at,
            current_step=current_step,
            duration_ms=duration_ms,
            error=error,
            error_code=error_code,
            error_message=error_message,
            failed_step=failed_step,
            id=id,
            phase=phase,
            release=release,
            release_number=release_number,
            rollback_of=rollback_of,
            served_probe_at=served_probe_at,
            source_detail=source_detail,
            status=status,
            steps=steps,
            timings=timings,
            trigger=trigger,
            verify=verify,
            verify_state=verify_state,
        )

        get_spaces_space_id_apps_app_deployments_response_200_items_item.additional_properties = d
        return get_spaces_space_id_apps_app_deployments_response_200_items_item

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
