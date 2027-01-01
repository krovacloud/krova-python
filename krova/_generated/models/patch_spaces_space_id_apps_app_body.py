from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.patch_spaces_space_id_apps_app_body_restart_policy import (
    PatchSpacesSpaceIdAppsAppBodyRestartPolicy,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_apps_app_body_build import (
        PatchSpacesSpaceIdAppsAppBodyBuild,
    )
    from ..models.patch_spaces_space_id_apps_app_body_build_secrets import (
        PatchSpacesSpaceIdAppsAppBodyBuildSecrets,
    )
    from ..models.patch_spaces_space_id_apps_app_body_compose_type_1 import (
        PatchSpacesSpaceIdAppsAppBodyComposeType1,
    )
    from ..models.patch_spaces_space_id_apps_app_body_health_check import (
        PatchSpacesSpaceIdAppsAppBodyHealthCheck,
    )
    from ..models.patch_spaces_space_id_apps_app_body_labels import (
        PatchSpacesSpaceIdAppsAppBodyLabels,
    )
    from ..models.patch_spaces_space_id_apps_app_body_limits import (
        PatchSpacesSpaceIdAppsAppBodyLimits,
    )
    from ..models.patch_spaces_space_id_apps_app_body_preview_type_0 import (
        PatchSpacesSpaceIdAppsAppBodyPreviewType0,
    )
    from ..models.patch_spaces_space_id_apps_app_body_source_type_0 import (
        PatchSpacesSpaceIdAppsAppBodySourceType0,
    )
    from ..models.patch_spaces_space_id_apps_app_body_source_type_1 import (
        PatchSpacesSpaceIdAppsAppBodySourceType1,
    )
    from ..models.patch_spaces_space_id_apps_app_body_source_type_2 import (
        PatchSpacesSpaceIdAppsAppBodySourceType2,
    )
    from ..models.patch_spaces_space_id_apps_app_body_source_type_3 import (
        PatchSpacesSpaceIdAppsAppBodySourceType3,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdAppsAppBody")


@_attrs_define
class PatchSpacesSpaceIdAppsAppBody:
    """
    Attributes:
        revision (int): Current app revision from GET; a stale revision is refused with revision_conflict.
        args (list[str] | None | Unset): Container start arguments; null clears them.
        auto_deploy (bool | Unset):
        build (PatchSpacesSpaceIdAppsAppBodyBuild | Unset): Builder settings and timeoutSeconds (60 to 7200).
        build_secrets (PatchSpacesSpaceIdAppsAppBodyBuildSecrets | Unset): Build-time secrets merged by key; write-only.
        command (None | str | Unset): Container start command override; null clears it.
        compose (PatchSpacesSpaceIdAppsAppBodyComposeType1 | str | Unset):
        git_token (None | str | Unset): Per-source Git token; null clears the stored token.
        health_check (PatchSpacesSpaceIdAppsAppBodyHealthCheck | Unset): Health check settings: type (http, tcp, command
            or none), path or port, command, interval, timeout, retries and start period.
        labels (PatchSpacesSpaceIdAppsAppBodyLabels | Unset):
        limits (PatchSpacesSpaceIdAppsAppBodyLimits | Unset):
        log_max_files (int | Unset):
        log_max_size_mb (int | Unset):
        name (str | Unset):
        pids_limit (int | None | Unset):
        port (int | Unset):
        preview (None | PatchSpacesSpaceIdAppsAppBodyPreviewType0 | Unset): Preview settings: enabled, defaultTtlSeconds
            and related fields; null clears them.
        project_id (str | Unset):
        restart_policy (PatchSpacesSpaceIdAppsAppBodyRestartPolicy | Unset):
        source (PatchSpacesSpaceIdAppsAppBodySourceType0 | PatchSpacesSpaceIdAppsAppBodySourceType1 |
            PatchSpacesSpaceIdAppsAppBodySourceType2 | PatchSpacesSpaceIdAppsAppBodySourceType3 | Unset): Where the app
            comes from. `git` uses provider, owner, repo and ref; `image` uses an image reference; `drop` is an uploaded
            zip/tar.gz archive whose `archiveKey` comes from the console upload flow (there is no public v1 presign upload
            route); `compose` uses YAML or a Git compose source. Templates deploy through the template deploy route, not as
            an app source.
        stop_grace_seconds (int | Unset):
        trigger_tags (list[str] | Unset):
    """

    revision: int
    args: list[str] | None | Unset = UNSET
    auto_deploy: bool | Unset = UNSET
    build: PatchSpacesSpaceIdAppsAppBodyBuild | Unset = UNSET
    build_secrets: PatchSpacesSpaceIdAppsAppBodyBuildSecrets | Unset = UNSET
    command: None | str | Unset = UNSET
    compose: PatchSpacesSpaceIdAppsAppBodyComposeType1 | str | Unset = UNSET
    git_token: None | str | Unset = UNSET
    health_check: PatchSpacesSpaceIdAppsAppBodyHealthCheck | Unset = UNSET
    labels: PatchSpacesSpaceIdAppsAppBodyLabels | Unset = UNSET
    limits: PatchSpacesSpaceIdAppsAppBodyLimits | Unset = UNSET
    log_max_files: int | Unset = UNSET
    log_max_size_mb: int | Unset = UNSET
    name: str | Unset = UNSET
    pids_limit: int | None | Unset = UNSET
    port: int | Unset = UNSET
    preview: None | PatchSpacesSpaceIdAppsAppBodyPreviewType0 | Unset = UNSET
    project_id: str | Unset = UNSET
    restart_policy: PatchSpacesSpaceIdAppsAppBodyRestartPolicy | Unset = UNSET
    source: (
        PatchSpacesSpaceIdAppsAppBodySourceType0
        | PatchSpacesSpaceIdAppsAppBodySourceType1
        | PatchSpacesSpaceIdAppsAppBodySourceType2
        | PatchSpacesSpaceIdAppsAppBodySourceType3
        | Unset
    ) = UNSET
    stop_grace_seconds: int | Unset = UNSET
    trigger_tags: list[str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.patch_spaces_space_id_apps_app_body_compose_type_1 import (
            PatchSpacesSpaceIdAppsAppBodyComposeType1,
        )
        from ..models.patch_spaces_space_id_apps_app_body_preview_type_0 import (
            PatchSpacesSpaceIdAppsAppBodyPreviewType0,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_0 import (
            PatchSpacesSpaceIdAppsAppBodySourceType0,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_1 import (
            PatchSpacesSpaceIdAppsAppBodySourceType1,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_2 import (
            PatchSpacesSpaceIdAppsAppBodySourceType2,
        )

        revision = self.revision

        args: list[str] | None | Unset
        if isinstance(self.args, Unset):
            args = UNSET
        elif isinstance(self.args, list):
            args = self.args

        else:
            args = self.args

        auto_deploy = self.auto_deploy

        build: dict[str, Any] | Unset = UNSET
        if not isinstance(self.build, Unset):
            build = self.build.to_dict()

        build_secrets: dict[str, Any] | Unset = UNSET
        if not isinstance(self.build_secrets, Unset):
            build_secrets = self.build_secrets.to_dict()

        command: None | str | Unset
        if isinstance(self.command, Unset):
            command = UNSET
        else:
            command = self.command

        compose: dict[str, Any] | str | Unset
        if isinstance(self.compose, Unset):
            compose = UNSET
        elif isinstance(self.compose, PatchSpacesSpaceIdAppsAppBodyComposeType1):
            compose = self.compose.to_dict()
        else:
            compose = self.compose

        git_token: None | str | Unset
        if isinstance(self.git_token, Unset):
            git_token = UNSET
        else:
            git_token = self.git_token

        health_check: dict[str, Any] | Unset = UNSET
        if not isinstance(self.health_check, Unset):
            health_check = self.health_check.to_dict()

        labels: dict[str, Any] | Unset = UNSET
        if not isinstance(self.labels, Unset):
            labels = self.labels.to_dict()

        limits: dict[str, Any] | Unset = UNSET
        if not isinstance(self.limits, Unset):
            limits = self.limits.to_dict()

        log_max_files = self.log_max_files

        log_max_size_mb = self.log_max_size_mb

        name = self.name

        pids_limit: int | None | Unset
        if isinstance(self.pids_limit, Unset):
            pids_limit = UNSET
        else:
            pids_limit = self.pids_limit

        port = self.port

        preview: dict[str, Any] | None | Unset
        if isinstance(self.preview, Unset):
            preview = UNSET
        elif isinstance(self.preview, PatchSpacesSpaceIdAppsAppBodyPreviewType0):
            preview = self.preview.to_dict()
        else:
            preview = self.preview

        project_id = self.project_id

        restart_policy: str | Unset = UNSET
        if not isinstance(self.restart_policy, Unset):
            restart_policy = self.restart_policy.value

        source: dict[str, Any] | Unset
        if isinstance(self.source, Unset):
            source = UNSET
        elif (
            isinstance(self.source, PatchSpacesSpaceIdAppsAppBodySourceType0)
            or isinstance(self.source, PatchSpacesSpaceIdAppsAppBodySourceType1)
            or isinstance(self.source, PatchSpacesSpaceIdAppsAppBodySourceType2)
        ):
            source = self.source.to_dict()
        else:
            source = self.source.to_dict()

        stop_grace_seconds = self.stop_grace_seconds

        trigger_tags: list[str] | Unset = UNSET
        if not isinstance(self.trigger_tags, Unset):
            trigger_tags = self.trigger_tags

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "revision": revision,
            }
        )
        if args is not UNSET:
            field_dict["args"] = args
        if auto_deploy is not UNSET:
            field_dict["autoDeploy"] = auto_deploy
        if build is not UNSET:
            field_dict["build"] = build
        if build_secrets is not UNSET:
            field_dict["buildSecrets"] = build_secrets
        if command is not UNSET:
            field_dict["command"] = command
        if compose is not UNSET:
            field_dict["compose"] = compose
        if git_token is not UNSET:
            field_dict["gitToken"] = git_token
        if health_check is not UNSET:
            field_dict["healthCheck"] = health_check
        if labels is not UNSET:
            field_dict["labels"] = labels
        if limits is not UNSET:
            field_dict["limits"] = limits
        if log_max_files is not UNSET:
            field_dict["logMaxFiles"] = log_max_files
        if log_max_size_mb is not UNSET:
            field_dict["logMaxSizeMb"] = log_max_size_mb
        if name is not UNSET:
            field_dict["name"] = name
        if pids_limit is not UNSET:
            field_dict["pidsLimit"] = pids_limit
        if port is not UNSET:
            field_dict["port"] = port
        if preview is not UNSET:
            field_dict["preview"] = preview
        if project_id is not UNSET:
            field_dict["projectId"] = project_id
        if restart_policy is not UNSET:
            field_dict["restartPolicy"] = restart_policy
        if source is not UNSET:
            field_dict["source"] = source
        if stop_grace_seconds is not UNSET:
            field_dict["stopGraceSeconds"] = stop_grace_seconds
        if trigger_tags is not UNSET:
            field_dict["triggerTags"] = trigger_tags

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_apps_app_body_build import (
            PatchSpacesSpaceIdAppsAppBodyBuild,
        )
        from ..models.patch_spaces_space_id_apps_app_body_build_secrets import (
            PatchSpacesSpaceIdAppsAppBodyBuildSecrets,
        )
        from ..models.patch_spaces_space_id_apps_app_body_compose_type_1 import (
            PatchSpacesSpaceIdAppsAppBodyComposeType1,
        )
        from ..models.patch_spaces_space_id_apps_app_body_health_check import (
            PatchSpacesSpaceIdAppsAppBodyHealthCheck,
        )
        from ..models.patch_spaces_space_id_apps_app_body_labels import (
            PatchSpacesSpaceIdAppsAppBodyLabels,
        )
        from ..models.patch_spaces_space_id_apps_app_body_limits import (
            PatchSpacesSpaceIdAppsAppBodyLimits,
        )
        from ..models.patch_spaces_space_id_apps_app_body_preview_type_0 import (
            PatchSpacesSpaceIdAppsAppBodyPreviewType0,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_0 import (
            PatchSpacesSpaceIdAppsAppBodySourceType0,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_1 import (
            PatchSpacesSpaceIdAppsAppBodySourceType1,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_2 import (
            PatchSpacesSpaceIdAppsAppBodySourceType2,
        )
        from ..models.patch_spaces_space_id_apps_app_body_source_type_3 import (
            PatchSpacesSpaceIdAppsAppBodySourceType3,
        )

        d = dict(src_dict)
        revision = d.pop("revision")

        def _parse_args(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                args_type_0 = cast(list[str], data)

                return args_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        args = _parse_args(d.pop("args", UNSET))

        auto_deploy = d.pop("autoDeploy", UNSET)

        _build = d.pop("build", UNSET)
        build: PatchSpacesSpaceIdAppsAppBodyBuild | Unset
        if isinstance(_build, Unset):
            build = UNSET
        else:
            build = PatchSpacesSpaceIdAppsAppBodyBuild.from_dict(_build)

        _build_secrets = d.pop("buildSecrets", UNSET)
        build_secrets: PatchSpacesSpaceIdAppsAppBodyBuildSecrets | Unset
        if isinstance(_build_secrets, Unset):
            build_secrets = UNSET
        else:
            build_secrets = PatchSpacesSpaceIdAppsAppBodyBuildSecrets.from_dict(
                _build_secrets
            )

        def _parse_command(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        command = _parse_command(d.pop("command", UNSET))

        def _parse_compose(
            data: object,
        ) -> PatchSpacesSpaceIdAppsAppBodyComposeType1 | str | Unset:
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                compose_type_1 = PatchSpacesSpaceIdAppsAppBodyComposeType1.from_dict(
                    data
                )

                return compose_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(PatchSpacesSpaceIdAppsAppBodyComposeType1 | str | Unset, data)

        compose = _parse_compose(d.pop("compose", UNSET))

        def _parse_git_token(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        git_token = _parse_git_token(d.pop("gitToken", UNSET))

        _health_check = d.pop("healthCheck", UNSET)
        health_check: PatchSpacesSpaceIdAppsAppBodyHealthCheck | Unset
        if isinstance(_health_check, Unset):
            health_check = UNSET
        else:
            health_check = PatchSpacesSpaceIdAppsAppBodyHealthCheck.from_dict(
                _health_check
            )

        _labels = d.pop("labels", UNSET)
        labels: PatchSpacesSpaceIdAppsAppBodyLabels | Unset
        if isinstance(_labels, Unset):
            labels = UNSET
        else:
            labels = PatchSpacesSpaceIdAppsAppBodyLabels.from_dict(_labels)

        _limits = d.pop("limits", UNSET)
        limits: PatchSpacesSpaceIdAppsAppBodyLimits | Unset
        if isinstance(_limits, Unset):
            limits = UNSET
        else:
            limits = PatchSpacesSpaceIdAppsAppBodyLimits.from_dict(_limits)

        log_max_files = d.pop("logMaxFiles", UNSET)

        log_max_size_mb = d.pop("logMaxSizeMb", UNSET)

        name = d.pop("name", UNSET)

        def _parse_pids_limit(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        pids_limit = _parse_pids_limit(d.pop("pidsLimit", UNSET))

        port = d.pop("port", UNSET)

        def _parse_preview(
            data: object,
        ) -> None | PatchSpacesSpaceIdAppsAppBodyPreviewType0 | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                preview_type_0 = PatchSpacesSpaceIdAppsAppBodyPreviewType0.from_dict(
                    data
                )

                return preview_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PatchSpacesSpaceIdAppsAppBodyPreviewType0 | Unset, data)

        preview = _parse_preview(d.pop("preview", UNSET))

        project_id = d.pop("projectId", UNSET)

        _restart_policy = d.pop("restartPolicy", UNSET)
        restart_policy: PatchSpacesSpaceIdAppsAppBodyRestartPolicy | Unset
        if isinstance(_restart_policy, Unset):
            restart_policy = UNSET
        else:
            restart_policy = PatchSpacesSpaceIdAppsAppBodyRestartPolicy(_restart_policy)

        def _parse_source(
            data: object,
        ) -> (
            PatchSpacesSpaceIdAppsAppBodySourceType0
            | PatchSpacesSpaceIdAppsAppBodySourceType1
            | PatchSpacesSpaceIdAppsAppBodySourceType2
            | PatchSpacesSpaceIdAppsAppBodySourceType3
            | Unset
        ):
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_0 = PatchSpacesSpaceIdAppsAppBodySourceType0.from_dict(data)

                return source_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_1 = PatchSpacesSpaceIdAppsAppBodySourceType1.from_dict(data)

                return source_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_2 = PatchSpacesSpaceIdAppsAppBodySourceType2.from_dict(data)

                return source_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            source_type_3 = PatchSpacesSpaceIdAppsAppBodySourceType3.from_dict(data)

            return source_type_3

        source = _parse_source(d.pop("source", UNSET))

        stop_grace_seconds = d.pop("stopGraceSeconds", UNSET)

        trigger_tags = cast(list[str], d.pop("triggerTags", UNSET))

        patch_spaces_space_id_apps_app_body = cls(
            revision=revision,
            args=args,
            auto_deploy=auto_deploy,
            build=build,
            build_secrets=build_secrets,
            command=command,
            compose=compose,
            git_token=git_token,
            health_check=health_check,
            labels=labels,
            limits=limits,
            log_max_files=log_max_files,
            log_max_size_mb=log_max_size_mb,
            name=name,
            pids_limit=pids_limit,
            port=port,
            preview=preview,
            project_id=project_id,
            restart_policy=restart_policy,
            source=source,
            stop_grace_seconds=stop_grace_seconds,
            trigger_tags=trigger_tags,
        )

        return patch_spaces_space_id_apps_app_body
