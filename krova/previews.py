"""Private preview links to a port of a Cube: list, create, get and revoke."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal

from ._app_platform import call, clean_params, space_path
from ._generated.api.previews import (
    delete_spaces_space_id_cubes_cube_id_previews_preview_id as _revoke_preview,
)
from ._generated.api.previews import (
    get_spaces_space_id_cubes_cube_id_previews as _list_previews,
)
from ._generated.api.previews import (
    get_spaces_space_id_cubes_cube_id_previews_preview_id as _get_preview,
)
from ._generated.api.previews import (
    post_spaces_space_id_cubes_cube_id_previews as _create_preview,
)
from ._generated.models.delete_spaces_space_id_cubes_cube_id_previews_preview_id_response_202 import (  # noqa: E501
    DeleteSpacesSpaceIdCubesCubeIdPreviewsPreviewIdResponse202,
)
from ._generated.models.get_spaces_space_id_cubes_cube_id_previews_preview_id_response_200 import (  # noqa: E501
    GetSpacesSpaceIdCubesCubeIdPreviewsPreviewIdResponse200,
)
from ._generated.models.get_spaces_space_id_cubes_cube_id_previews_response_200 import (
    GetSpacesSpaceIdCubesCubeIdPreviewsResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_previews_body import (
    PostSpacesSpaceIdCubesCubeIdPreviewsBody,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_previews_body_mode import (
    PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_previews_response_202 import (
    PostSpacesSpaceIdCubesCubeIdPreviewsResponse202,
)
from ._generated.models.preview import Preview
from ._generated.types import UNSET, Unset
from ._http import Transport, body_dict, complete_page
from .app_models import AppPreview, AppPreviewCreated, Deleted, PreviewLinkResult

# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class PreviewPage:
    """One page of ``Previews.list_page``: the previews on it and where they sit in the list."""

    previews: list[Preview]
    page: int
    limit: int
    total: int
    total_pages: int


@dataclass(frozen=True)
class PreviewCreated:
    """A new preview and its private link.

    The link is shown once, in the create response: Krova stores only a hash of its token, so a
    read never shows it. A retry of the create with the same ``idempotency_key`` returns the
    preview with ``link`` set to ``None`` and ``link_shown_once`` true; revoke the preview and
    create another if the link was lost. Anyone who holds the link can open the port until the
    preview expires or is revoked, so treat it as a password. It is left out of ``repr``, so
    printing or logging this object does not leak it.
    """

    preview: Preview
    link: str | None = field(repr=False)
    link_shown_once: bool = False


class Previews:
    """``client.previews``: private links to a Cube's ports, for sharing a dev server."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self,
        cube_id: str,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> PreviewPage:
        """Fetch one page of a Cube's previews, newest first, with their place in the list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. A read shows each preview's hostname and state and never
        its link. For every preview, call ``list`` instead.
        """
        response = self._transport.call(
            _list_previews,
            self._space_id,
            cube_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["previews"])
        parsed = GetSpacesSpaceIdCubesCubeIdPreviewsResponse200.from_dict(data)
        return PreviewPage(
            previews=parsed.previews,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self, cube_id: str) -> list[Preview]:
        """List every preview of a Cube, newest first.

        The API returns 10 previews per page unless asked for more, so this reads each page at 100
        until the last one. A read shows each preview's hostname and state and never its link.
        The pages are read one after another, so a preview added or removed while the walk runs
        shifts the later ones: one that moves down a page is seen twice and returned once, and one
        that moves up a page can be missed. Call ``list`` again if previews are changing while you
        read them.
        """
        previews: dict[str, Preview] = {}
        page = 1
        while True:
            result = self.list_page(cube_id, page=page, limit=_MAX_PAGE_SIZE)
            for preview in result.previews:
                previews.setdefault(preview.id, preview)
            if page >= result.total_pages:
                return list(previews.values())
            page += 1

    def create(
        self,
        cube_id: str,
        *,
        port: int,
        mode: Literal["view", "control"] | None = None,
        ttl_seconds: int | None = None,
        idempotency_key: str | None = None,
    ) -> PreviewCreated:
        """Make a private link to one port of the Cube and return it with the preview.

        The preview starts ``creating``; the link works once ``preview.status`` is ``ready``
        (the ``cube.preview.created`` webhook, or poll ``get``). Opening it earlier can cache a
        failed lookup for up to 15 minutes. Open the link in a browser: the first visit trades
        the token for a cookie. Do not paste it into a command-line tool or script, where it
        lands in shell history and logs.

        ``port`` is 1 to 65535; ports 22, 2019, 2822, 2823, 2824, 2825 and 2826 are refused, and
        so is a Cube whose SSH port was changed. ``mode`` is ``"view"`` (the default) or
        ``"control"``: it is metadata shown with the preview and restricts nothing. ``ttl_seconds``
        is 60 to 604800 and defaults to 3600; the link stops working then. A Cube holds at most 25
        previews, a Space 100, and a Space can create 30 an hour.

        Errors are ``KrovaError``: 403 with code ``abuse_notice`` (an abuse notice on the Space
        owner blocks new links), 409 with code ``disabled`` (previews are off), 409 with
        ``cube_pending_deletion`` or for a suspended Cube, a Cube with no address yet or a cap
        reached, and 503 with code ``unavailable`` (the preview service is down: retry later).
        """
        body = PostSpacesSpaceIdCubesCubeIdPreviewsBody(
            port=port,
            mode=UNSET if mode is None else PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode(mode),
            ttl_seconds=UNSET if ttl_seconds is None else ttl_seconds,
        )
        response = self._transport.call(
            _create_preview,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        parsed = PostSpacesSpaceIdCubesCubeIdPreviewsResponse202.from_dict(response.json())
        shown_once = parsed.link_shown_once
        return PreviewCreated(
            preview=parsed.preview,
            link=parsed.link,
            link_shown_once=False if isinstance(shown_once, Unset) else shown_once,
        )

    def get(self, cube_id: str, preview_id: str) -> Preview:
        """Read one preview: its status, hostname and expiry. It never carries the link."""
        response = self._transport.call(_get_preview, self._space_id, cube_id, preview_id)
        return GetSpacesSpaceIdCubesCubeIdPreviewsPreviewIdResponse200.from_dict(
            response.json()
        ).preview

    def delete(self, cube_id: str, preview_id: str) -> Preview:
        """Revoke a preview and return it. The host is told first and the call repeats until the
        host confirms, so the preview can read ``revoking`` for a short while. Repeating the call
        answers the same."""
        response = self._transport.call(_revoke_preview, self._space_id, cube_id, preview_id)
        return DeleteSpacesSpaceIdCubesCubeIdPreviewsPreviewIdResponse202.from_dict(
            response.json()
        ).preview

    # ── App-platform previews ────────────────────────────────────────────

    def list_app(self, app_id: str) -> list[AppPreview]:
        """List the live preview deployments of an app."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "previews"),
        )
        return [
            AppPreview.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, dict)
        ]

    list_for_app = list_app

    def create_app(
        self,
        app_id: str,
        *,
        ref: str,
        ref_type: str | None = None,
        port: int | None = None,
        ttl_seconds: int | None = None,
        deploy: bool | None = None,
        commit_sha: str | None = None,
        env: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> AppPreviewCreated:
        """Create a preview deployment and its private link (the link is shown once)."""
        body = body_dict(
            ref=ref,
            ref_type=UNSET if ref_type is None else ref_type,
            port=UNSET if port is None else port,
            ttl_seconds=UNSET if ttl_seconds is None else ttl_seconds,
            deploy=UNSET if deploy is None else deploy,
            commit_sha=UNSET if commit_sha is None else commit_sha,
            env=UNSET if env is None else dict(env),
        )
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "apps", app_id, "previews"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return AppPreviewCreated.from_dict(data)

    create_for_app = create_app

    def get_app(self, preview_id: str) -> AppPreview:
        """Get one app preview."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", "previews", preview_id),
        )
        raw = data.get("preview") if isinstance(data, dict) else None
        return AppPreview.from_dict(raw if isinstance(raw, dict) else data)

    get_for_app = get_app

    def delete_app(
        self,
        preview_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> Deleted:
        """Delete a preview deployment."""
        data = call(
            self._transport,
            "DELETE",
            space_path(self._space_id, "apps", "previews", preview_id),
            params=clean_params(confirm=confirm),
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    delete_for_app = delete_app

    def rotate_app_link(
        self, preview_id: str, *, idempotency_key: str | None = None
    ) -> PreviewLinkResult:
        """Rotate an app preview's private link (the new link is shown once)."""
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "apps", "previews", preview_id, "link"),
            idempotency_key=idempotency_key,
        )
        return PreviewLinkResult.from_dict(data)

    rotate_for_app = rotate_app_link

    def revoke_app_link(
        self, preview_id: str, *, idempotency_key: str | None = None
    ) -> PreviewLinkResult:
        """Revoke an app preview's private link."""
        data = call(
            self._transport,
            "DELETE",
            space_path(self._space_id, "apps", "previews", preview_id, "link"),
            idempotency_key=idempotency_key,
        )
        return PreviewLinkResult.from_dict(data)

    revoke_for_app = revoke_app_link
