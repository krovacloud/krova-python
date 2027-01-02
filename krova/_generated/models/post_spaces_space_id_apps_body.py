from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

from ..models.post_spaces_space_id_apps_body_engine import (
    PostSpacesSpaceIdAppsBodyEngine,
)
from ..models.post_spaces_space_id_apps_body_kind import PostSpacesSpaceIdAppsBodyKind
from ..models.post_spaces_space_id_apps_body_restart_policy import (
    PostSpacesSpaceIdAppsBodyRestartPolicy,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_apps_body_compose_type_1 import (
        PostSpacesSpaceIdAppsBodyComposeType1,
    )
    from ..models.post_spaces_space_id_apps_body_env_keys_item import (
        PostSpacesSpaceIdAppsBodyEnvKeysItem,
    )
    from ..models.post_spaces_space_id_apps_body_health_check import (
        PostSpacesSpaceIdAppsBodyHealthCheck,
    )
    from ..models.post_spaces_space_id_apps_body_labels import (
        PostSpacesSpaceIdAppsBodyLabels,
    )
    from ..models.post_spaces_space_id_apps_body_limits import (
        PostSpacesSpaceIdAppsBodyLimits,
    )
    from ..models.post_spaces_space_id_apps_body_source_type_0 import (
        PostSpacesSpaceIdAppsBodySourceType0,
    )
    from ..models.post_spaces_space_id_apps_body_source_type_1 import (
        PostSpacesSpaceIdAppsBodySourceType1,
    )
    from ..models.post_spaces_space_id_apps_body_source_type_2 import (
        PostSpacesSpaceIdAppsBodySourceType2,
    )
    from ..models.post_spaces_space_id_apps_body_source_type_3 import (
        PostSpacesSpaceIdAppsBodySourceType3,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdAppsBody")


@_attrs_define
class PostSpacesSpaceIdAppsBody:
    """
    Attributes:
        name (str):
        auto_deploy (bool | Unset):
        compose (PostSpacesSpaceIdAppsBodyComposeType1 | str | Unset):
        engine (PostSpacesSpaceIdAppsBodyEngine | Unset): Database engine when kind is database.
        engine_version (str | Unset):
        env_keys (list[PostSpacesSpaceIdAppsBodyEnvKeysItem] | Unset):
        health_check (PostSpacesSpaceIdAppsBodyHealthCheck | Unset): Health check settings: type (http, tcp, command or
            none), path or port, command, interval, timeout, retries and start period.
        kind (PostSpacesSpaceIdAppsBodyKind | Unset):
        labels (PostSpacesSpaceIdAppsBodyLabels | Unset):
        limits (PostSpacesSpaceIdAppsBodyLimits | Unset):
        port (int | Unset):
        project_id (str | Unset):
        restart_policy (PostSpacesSpaceIdAppsBodyRestartPolicy | Unset):
        source (PostSpacesSpaceIdAppsBodySourceType0 | PostSpacesSpaceIdAppsBodySourceType1 |
            PostSpacesSpaceIdAppsBodySourceType2 | PostSpacesSpaceIdAppsBodySourceType3 | Unset): Where the app comes from.
            `git` uses provider, owner, repo and ref; `image` uses an image reference; `drop` is an uploaded zip/tar.gz
            archive whose `archiveKey` comes from the console upload flow (there is no public v1 presign upload route);
            `compose` uses YAML or a Git compose source. Templates deploy through the template deploy route, not as an app
            source.
        trigger_tags (list[str] | Unset):
    """

    name: str
    auto_deploy: bool | Unset = UNSET
    compose: PostSpacesSpaceIdAppsBodyComposeType1 | str | Unset = UNSET
    engine: PostSpacesSpaceIdAppsBodyEngine | Unset = UNSET
    engine_version: str | Unset = UNSET
    env_keys: list[PostSpacesSpaceIdAppsBodyEnvKeysItem] | Unset = UNSET
    health_check: PostSpacesSpaceIdAppsBodyHealthCheck | Unset = UNSET
    kind: PostSpacesSpaceIdAppsBodyKind | Unset = UNSET
    labels: PostSpacesSpaceIdAppsBodyLabels | Unset = UNSET
    limits: PostSpacesSpaceIdAppsBodyLimits | Unset = UNSET
    port: int | Unset = UNSET
    project_id: str | Unset = UNSET
    restart_policy: PostSpacesSpaceIdAppsBodyRestartPolicy | Unset = UNSET
    source: (
        PostSpacesSpaceIdAppsBodySourceType0
        | PostSpacesSpaceIdAppsBodySourceType1
        | PostSpacesSpaceIdAppsBodySourceType2
        | PostSpacesSpaceIdAppsBodySourceType3
        | Unset
    ) = UNSET
    trigger_tags: list[str] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.post_spaces_space_id_apps_body_compose_type_1 import (
            PostSpacesSpaceIdAppsBodyComposeType1,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_0 import (
            PostSpacesSpaceIdAppsBodySourceType0,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_1 import (
            PostSpacesSpaceIdAppsBodySourceType1,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_2 import (
            PostSpacesSpaceIdAppsBodySourceType2,
        )

        name = self.name

        auto_deploy = self.auto_deploy

        compose: dict[str, Any] | str | Unset
        if isinstance(self.compose, Unset):
            compose = UNSET
        elif isinstance(self.compose, PostSpacesSpaceIdAppsBodyComposeType1):
            compose = self.compose.to_dict()
        else:
            compose = self.compose

        engine: str | Unset = UNSET
        if not isinstance(self.engine, Unset):
            engine = self.engine.value

        engine_version = self.engine_version

        env_keys: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.env_keys, Unset):
            env_keys = []
            for env_keys_item_data in self.env_keys:
                env_keys_item = env_keys_item_data.to_dict()
                env_keys.append(env_keys_item)

        health_check: dict[str, Any] | Unset = UNSET
        if not isinstance(self.health_check, Unset):
            health_check = self.health_check.to_dict()

        kind: str | Unset = UNSET
        if not isinstance(self.kind, Unset):
            kind = self.kind.value

        labels: dict[str, Any] | Unset = UNSET
        if not isinstance(self.labels, Unset):
            labels = self.labels.to_dict()

        limits: dict[str, Any] | Unset = UNSET
        if not isinstance(self.limits, Unset):
            limits = self.limits.to_dict()

        port = self.port

        project_id = self.project_id

        restart_policy: str | Unset = UNSET
        if not isinstance(self.restart_policy, Unset):
            restart_policy = self.restart_policy.value

        source: dict[str, Any] | Unset
        if isinstance(self.source, Unset):
            source = UNSET
        elif (
            isinstance(self.source, PostSpacesSpaceIdAppsBodySourceType0)
            or isinstance(self.source, PostSpacesSpaceIdAppsBodySourceType1)
            or isinstance(self.source, PostSpacesSpaceIdAppsBodySourceType2)
        ):
            source = self.source.to_dict()
        else:
            source = self.source.to_dict()

        trigger_tags: list[str] | Unset = UNSET
        if not isinstance(self.trigger_tags, Unset):
            trigger_tags = self.trigger_tags

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "name": name,
            }
        )
        if auto_deploy is not UNSET:
            field_dict["autoDeploy"] = auto_deploy
        if compose is not UNSET:
            field_dict["compose"] = compose
        if engine is not UNSET:
            field_dict["engine"] = engine
        if engine_version is not UNSET:
            field_dict["engineVersion"] = engine_version
        if env_keys is not UNSET:
            field_dict["envKeys"] = env_keys
        if health_check is not UNSET:
            field_dict["healthCheck"] = health_check
        if kind is not UNSET:
            field_dict["kind"] = kind
        if labels is not UNSET:
            field_dict["labels"] = labels
        if limits is not UNSET:
            field_dict["limits"] = limits
        if port is not UNSET:
            field_dict["port"] = port
        if project_id is not UNSET:
            field_dict["projectId"] = project_id
        if restart_policy is not UNSET:
            field_dict["restartPolicy"] = restart_policy
        if source is not UNSET:
            field_dict["source"] = source
        if trigger_tags is not UNSET:
            field_dict["triggerTags"] = trigger_tags

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_apps_body_compose_type_1 import (
            PostSpacesSpaceIdAppsBodyComposeType1,
        )
        from ..models.post_spaces_space_id_apps_body_env_keys_item import (
            PostSpacesSpaceIdAppsBodyEnvKeysItem,
        )
        from ..models.post_spaces_space_id_apps_body_health_check import (
            PostSpacesSpaceIdAppsBodyHealthCheck,
        )
        from ..models.post_spaces_space_id_apps_body_labels import (
            PostSpacesSpaceIdAppsBodyLabels,
        )
        from ..models.post_spaces_space_id_apps_body_limits import (
            PostSpacesSpaceIdAppsBodyLimits,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_0 import (
            PostSpacesSpaceIdAppsBodySourceType0,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_1 import (
            PostSpacesSpaceIdAppsBodySourceType1,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_2 import (
            PostSpacesSpaceIdAppsBodySourceType2,
        )
        from ..models.post_spaces_space_id_apps_body_source_type_3 import (
            PostSpacesSpaceIdAppsBodySourceType3,
        )

        d = dict(src_dict)
        name = d.pop("name")

        auto_deploy = d.pop("autoDeploy", UNSET)

        def _parse_compose(
            data: object,
        ) -> PostSpacesSpaceIdAppsBodyComposeType1 | str | Unset:
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                compose_type_1 = PostSpacesSpaceIdAppsBodyComposeType1.from_dict(data)

                return compose_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(PostSpacesSpaceIdAppsBodyComposeType1 | str | Unset, data)

        compose = _parse_compose(d.pop("compose", UNSET))

        _engine = d.pop("engine", UNSET)
        engine: PostSpacesSpaceIdAppsBodyEngine | Unset
        if isinstance(_engine, Unset):
            engine = UNSET
        else:
            engine = PostSpacesSpaceIdAppsBodyEngine(_engine)

        engine_version = d.pop("engineVersion", UNSET)

        _env_keys = d.pop("envKeys", UNSET)
        env_keys: list[PostSpacesSpaceIdAppsBodyEnvKeysItem] | Unset = UNSET
        if _env_keys is not UNSET:
            env_keys = []
            for env_keys_item_data in _env_keys:
                env_keys_item = PostSpacesSpaceIdAppsBodyEnvKeysItem.from_dict(
                    env_keys_item_data
                )

                env_keys.append(env_keys_item)

        _health_check = d.pop("healthCheck", UNSET)
        health_check: PostSpacesSpaceIdAppsBodyHealthCheck | Unset
        if isinstance(_health_check, Unset):
            health_check = UNSET
        else:
            health_check = PostSpacesSpaceIdAppsBodyHealthCheck.from_dict(_health_check)

        _kind = d.pop("kind", UNSET)
        kind: PostSpacesSpaceIdAppsBodyKind | Unset
        if isinstance(_kind, Unset):
            kind = UNSET
        else:
            kind = PostSpacesSpaceIdAppsBodyKind(_kind)

        _labels = d.pop("labels", UNSET)
        labels: PostSpacesSpaceIdAppsBodyLabels | Unset
        if isinstance(_labels, Unset):
            labels = UNSET
        else:
            labels = PostSpacesSpaceIdAppsBodyLabels.from_dict(_labels)

        _limits = d.pop("limits", UNSET)
        limits: PostSpacesSpaceIdAppsBodyLimits | Unset
        if isinstance(_limits, Unset):
            limits = UNSET
        else:
            limits = PostSpacesSpaceIdAppsBodyLimits.from_dict(_limits)

        port = d.pop("port", UNSET)

        project_id = d.pop("projectId", UNSET)

        _restart_policy = d.pop("restartPolicy", UNSET)
        restart_policy: PostSpacesSpaceIdAppsBodyRestartPolicy | Unset
        if isinstance(_restart_policy, Unset):
            restart_policy = UNSET
        else:
            restart_policy = PostSpacesSpaceIdAppsBodyRestartPolicy(_restart_policy)

        def _parse_source(
            data: object,
        ) -> (
            PostSpacesSpaceIdAppsBodySourceType0
            | PostSpacesSpaceIdAppsBodySourceType1
            | PostSpacesSpaceIdAppsBodySourceType2
            | PostSpacesSpaceIdAppsBodySourceType3
            | Unset
        ):
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_0 = PostSpacesSpaceIdAppsBodySourceType0.from_dict(data)

                return source_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_1 = PostSpacesSpaceIdAppsBodySourceType1.from_dict(data)

                return source_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                source_type_2 = PostSpacesSpaceIdAppsBodySourceType2.from_dict(data)

                return source_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            source_type_3 = PostSpacesSpaceIdAppsBodySourceType3.from_dict(data)

            return source_type_3

        source = _parse_source(d.pop("source", UNSET))

        trigger_tags = cast(list[str], d.pop("triggerTags", UNSET))

        post_spaces_space_id_apps_body = cls(
            name=name,
            auto_deploy=auto_deploy,
            compose=compose,
            engine=engine,
            engine_version=engine_version,
            env_keys=env_keys,
            health_check=health_check,
            kind=kind,
            labels=labels,
            limits=limits,
            port=port,
            project_id=project_id,
            restart_policy=restart_policy,
            source=source,
            trigger_tags=trigger_tags,
        )

        return post_spaces_space_id_apps_body
