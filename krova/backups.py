"""Backups of deleted or exported Cubes, and the shares that copy a backup to another Space.

Backup calls need the Backups permissions (``backup.view`` to read, ``backup.manage`` for the
rest), not the Cube ones: a key whose member holds only Cube permissions gets a 403 here.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import ceil
from typing import Any

from ._app_platform import call, space_path
from ._generated.api.backups import (
    get_spaces_space_id_backup_shares as _list_shares,
)
from ._generated.api.backups import (
    get_spaces_space_id_backups as _list_backups,
)
from ._generated.api.backups import (
    get_spaces_space_id_backups_backup_id as _get_backup,
)
from ._generated.api.backups import (
    get_spaces_space_id_backups_backup_id_download as _download_backup,
)
from ._generated.api.backups import (
    post_spaces_space_id_backup_shares_share_id_accept as _accept_share,
)
from ._generated.api.backups import (
    post_spaces_space_id_backup_shares_share_id_cancel as _cancel_share,
)
from ._generated.api.backups import (
    post_spaces_space_id_backup_shares_share_id_decline as _decline_share,
)
from ._generated.api.backups import (
    post_spaces_space_id_backups_backup_id_shares as _share_backup,
)
from ._generated.models.backup import Backup
from ._generated.models.backup_share import BackupShare
from ._generated.models.get_spaces_space_id_backup_shares_response_200 import (
    GetSpacesSpaceIdBackupSharesResponse200,
)
from ._generated.models.get_spaces_space_id_backup_shares_response_200_pagination import (
    GetSpacesSpaceIdBackupSharesResponse200Pagination,
)
from ._generated.models.get_spaces_space_id_backups_backup_id_download_response_200 import (
    GetSpacesSpaceIdBackupsBackupIdDownloadResponse200,
)
from ._generated.models.get_spaces_space_id_backups_backup_id_response_200 import (
    GetSpacesSpaceIdBackupsBackupIdResponse200,
)
from ._generated.models.get_spaces_space_id_backups_response_200 import (
    GetSpacesSpaceIdBackupsResponse200,
)
from ._generated.models.pagination import Pagination
from ._generated.models.post_spaces_space_id_backup_shares_share_id_accept_response_200 import (
    PostSpacesSpaceIdBackupSharesShareIdAcceptResponse200,
)
from ._generated.models.post_spaces_space_id_backup_shares_share_id_cancel_response_200 import (
    PostSpacesSpaceIdBackupSharesShareIdCancelResponse200,
)
from ._generated.models.post_spaces_space_id_backup_shares_share_id_decline_response_200 import (
    PostSpacesSpaceIdBackupSharesShareIdDeclineResponse200,
)
from ._generated.models.post_spaces_space_id_backups_backup_id_shares_body import (
    PostSpacesSpaceIdBackupsBackupIdSharesBody,
)
from ._generated.models.post_spaces_space_id_backups_backup_id_shares_response_201 import (
    PostSpacesSpaceIdBackupsBackupIdSharesResponse201,
)
from ._generated.types import UNSET
from ._http import Transport, body_dict, complete_page
from .app_models import (
    AppBackup,
    AppBackupDownload,
    AppBackupLog,
    BackupDestination,
    BackupDestinationTestResult,
    BackupQueued,
    BackupRestoreResult,
    Deleted,
)

# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class BackupPage:
    """One page of ``Backups.list_page``: the backups on it and where it sits in the whole list."""

    backups: list[Backup]
    page: int
    limit: int
    total: int
    total_pages: int


@dataclass(frozen=True)
class BackupSharePage:
    """One page of ``BackupShares.list_page``: the shares on it and where each side sits.

    The API pages ``incoming`` and ``outgoing`` independently with the same ``page`` and ``limit``,
    so each side carries its own bounds: ``incoming_pagination`` and ``outgoing_pagination`` each
    have ``page``, ``limit``, ``total`` and ``total_pages``.
    """

    incoming: list[BackupShare]
    outgoing: list[BackupShare]
    incoming_pagination: Pagination
    outgoing_pagination: Pagination


def _complete_page(total: int) -> Pagination:
    """Pagination for a list ``list`` has already read in full, as one page at the max limit."""
    return Pagination(
        page=1,
        limit=_MAX_PAGE_SIZE,
        total=total,
        total_pages=ceil(total / _MAX_PAGE_SIZE),
    )


class Backups:
    """``client.backups``: a Space's backups."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(self, *, page: int | None = None, limit: int | None = None) -> BackupPage:
        """Fetch one page of the Space's backups, newest first, with its place in the whole list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. For every backup, call ``list`` instead.
        """
        response = self._transport.call(
            _list_backups,
            self._space_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["backups"])
        parsed = GetSpacesSpaceIdBackupsResponse200.from_dict(data)
        return BackupPage(
            backups=parsed.backups,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self) -> list[Backup]:
        """List every backup in the Space, newest first.

        The API returns 10 backups per page unless asked for more, so this reads each page at 100
        until the last one. The pages are read one after another, so a backup added or removed
        while the walk runs shifts the later ones: one that moves down a page is seen twice and
        returned once, and one that moves up a page can be missed. Call ``list`` again if backups
        are changing while you read them.
        """
        backups: dict[str, Backup] = {}
        page = 1
        while True:
            result = self.list_page(page=page, limit=_MAX_PAGE_SIZE)
            for backup in result.backups:
                backups.setdefault(backup.id, backup)
            if page >= result.total_pages:
                return list(backups.values())
            page += 1

    def get(self, backup_id: str) -> Backup:
        """Get one backup."""
        response = self._transport.call(_get_backup, self._space_id, backup_id)
        return GetSpacesSpaceIdBackupsBackupIdResponse200.from_dict(response.json()).backup

    def download(self, backup_id: str) -> GetSpacesSpaceIdBackupsBackupIdDownloadResponse200:
        """Get a short-lived URL to download the backup as a ``.cube`` archive.

        The result carries ``url``, ``filename``, ``size_bytes`` and ``expires_at``. Fetch the URL
        before it expires; it is not an API call, so send no API key with it.
        """
        response = self._transport.call(_download_backup, self._space_id, backup_id)
        return GetSpacesSpaceIdBackupsBackupIdDownloadResponse200.from_dict(response.json())

    # ── App-platform backups ─────────────────────────────────────────────

    def list_for_app(self, app_id: str) -> list[AppBackup]:
        """List the backups of one app."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "backups"),
        )
        return [
            AppBackup.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    list_app = list_for_app

    def create_for_app(
        self,
        app_id: str,
        *,
        destination_id: str | None = None,
        target_kind: str | None = None,
        target: Mapping[str, Any] | None = None,
        volume_id: str | None = None,
        db_service: str | None = None,
        db_engine: str | None = None,
        idempotency_key: str | None = None,
    ) -> BackupQueued:
        """Start a manual backup of an app."""
        target_data: dict[str, Any] = dict(target) if target is not None else {}
        if volume_id is not None:
            target_data["volumeId"] = volume_id
        if db_service is not None:
            target_data["dbService"] = db_service
        if db_engine is not None:
            target_data["dbEngine"] = db_engine
        body = body_dict(
            destination_id=UNSET if destination_id is None else destination_id,
            target_kind=UNSET if target_kind is None else target_kind,
            target=target_data or UNSET,
        )
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "apps", app_id, "backups"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return BackupQueued.from_dict(data)

    create_app = create_for_app

    def get_for_app(self, app_id: str, backup_id: str) -> AppBackup:
        """Get one backup of an app."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "backups", backup_id),
        )
        return AppBackup.from_dict(data)

    get_app = get_for_app

    def delete_for_app(
        self,
        app_id: str,
        backup_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> Deleted:
        """Delete a backup of an app (send ``confirm=True``)."""
        data = call(
            self._transport,
            "DELETE",
            space_path(self._space_id, "apps", app_id, "backups", backup_id),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    delete_app = delete_for_app

    def restore_for_app(
        self,
        app_id: str,
        backup_id: str,
        *,
        confirm: bool | str = False,
        idempotency_key: str | None = None,
    ) -> BackupRestoreResult:
        """Restore an app backup (send ``confirm=True`` or ``confirm="restore"``)."""
        value: bool | str = (
            "restore" if confirm is True or confirm == "restore" else confirm
        )
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "apps", app_id, "backups", backup_id, "restore"),
            body={"confirm": value},
            idempotency_key=idempotency_key,
        )
        return BackupRestoreResult.from_dict(data)

    restore_app = restore_for_app

    def download_for_app(self, app_id: str, backup_id: str) -> AppBackupDownload:
        """Get a short-lived download URL for a succeeded app backup."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "backups", backup_id, "download"),
        )
        return AppBackupDownload.from_dict(data)

    download_app = download_for_app

    def log_for_app(self, app_id: str, backup_id: str) -> AppBackupLog:
        """Read the run log lines of an app backup job."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "backups", backup_id, "log"),
        )
        return AppBackupLog.from_dict(data)

    log_app = log_for_app

    def share(
        self,
        backup_id: str,
        *,
        destination_space_id: str,
        idempotency_key: str | None = None,
    ) -> BackupShare:
        """Offer a copy of a backup to another Space and return the pending share.

        Nothing is copied until the destination accepts, within 48 hours: its owner, or a member
        there with ``backup.manage``. The accepted copy is the destination's own and is billed to
        it; this Space's backup and bill do not change. Through the API a share is always a
        request, even when you own both Spaces. An ``idempotency_key`` (at most 255 characters,
        scoped per Space) makes a retried call return the original share.
        """
        body = PostSpacesSpaceIdBackupsBackupIdSharesBody(destination_space_id=destination_space_id)
        response = self._transport.call(
            _share_backup,
            self._space_id,
            backup_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        return PostSpacesSpaceIdBackupsBackupIdSharesResponse201.from_dict(response.json()).share


class BackupShares:
    """``client.backup_shares``: backup copies offered into and out of a Space."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self, *, page: int | None = None, limit: int | None = None
    ) -> BackupSharePage:
        """Fetch one page of the Space's shares into and out of it, and where each side sits.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. ``page`` and ``limit`` apply to ``incoming`` and
        ``outgoing`` separately. For every share, call ``list`` instead.
        """
        response = self._transport.call(
            _list_shares,
            self._space_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = {
                "incoming": complete_page(data["incoming"]),
                "outgoing": complete_page(data["outgoing"]),
            }
        parsed = GetSpacesSpaceIdBackupSharesResponse200.from_dict(data)
        return BackupSharePage(
            incoming=parsed.incoming,
            outgoing=parsed.outgoing,
            incoming_pagination=parsed.pagination.incoming,
            outgoing_pagination=parsed.pagination.outgoing,
        )

    def list(self) -> GetSpacesSpaceIdBackupSharesResponse200:
        """Every pending, unexpired share into (``incoming``) and out of (``outgoing``) the Space.

        The API returns 10 of each per page unless asked for more, so this reads each page at 100
        until both sides reach their last page. The pages are read one after another, so a share
        added or removed while the walk runs shifts the later ones: one that moves down a page is
        seen twice and returned once, and one that moves up a page can be missed. Call ``list``
        again if shares are changing while you read them.
        """
        incoming: dict[str, BackupShare] = {}
        outgoing: dict[str, BackupShare] = {}
        page = 1
        while True:
            result = self.list_page(page=page, limit=_MAX_PAGE_SIZE)
            for share in result.incoming:
                incoming.setdefault(share.id, share)
            for share in result.outgoing:
                outgoing.setdefault(share.id, share)
            last_page = max(
                result.incoming_pagination.total_pages,
                result.outgoing_pagination.total_pages,
            )
            if page >= last_page:
                incoming_list = list(incoming.values())
                outgoing_list = list(outgoing.values())
                return GetSpacesSpaceIdBackupSharesResponse200(
                    incoming=incoming_list,
                    outgoing=outgoing_list,
                    pagination=GetSpacesSpaceIdBackupSharesResponse200Pagination(
                        incoming=_complete_page(len(incoming_list)),
                        outgoing=_complete_page(len(outgoing_list)),
                    ),
                )
            page += 1

    def accept(self, share_id: str) -> PostSpacesSpaceIdBackupSharesShareIdAcceptResponse200:
        """Accept an incoming share. Returns the share and the new backup in this Space.

        The copy is billed to this Space. The API checks its billing and verification here, not
        when the share is offered.
        """
        response = self._transport.call(_accept_share, self._space_id, share_id)
        return PostSpacesSpaceIdBackupSharesShareIdAcceptResponse200.from_dict(response.json())

    def decline(self, share_id: str) -> BackupShare:
        """Decline an incoming share and return it."""
        response = self._transport.call(_decline_share, self._space_id, share_id)
        return PostSpacesSpaceIdBackupSharesShareIdDeclineResponse200.from_dict(
            response.json()
        ).share

    def cancel(self, share_id: str) -> BackupShare:
        """Cancel a share you offered and return it."""
        response = self._transport.call(_cancel_share, self._space_id, share_id)
        return PostSpacesSpaceIdBackupSharesShareIdCancelResponse200.from_dict(
            response.json()
        ).share


class BackupDestinations:
    """``client.backup_destinations``: S3-compatible backup destinations (session/OAuth only)."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def _path(self, *parts: object) -> str:
        return space_path(self._space_id, "backup-destinations", *parts)

    def list(self) -> list[BackupDestination]:
        """List the Space's backup destinations."""
        data = call(self._transport, "GET", self._path())
        return [
            BackupDestination.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def create(
        self,
        *,
        name: str,
        provider: str,
        bucket: str,
        region: str,
        access_key_id: str,
        secret_access_key: str,
        endpoint: str | None = None,
        path_prefix: str | None = None,
        encryption: str | None = None,
        idempotency_key: str | None = None,
    ) -> BackupDestination:
        """Create a backup destination. Its secret is never returned."""
        body = body_dict(
            name=name,
            provider=provider,
            bucket=bucket,
            region=region,
            access_key_id=access_key_id,
            secret_access_key=secret_access_key,
            endpoint=UNSET if endpoint is None else endpoint,
            path_prefix=UNSET if path_prefix is None else path_prefix,
            encryption=UNSET if encryption is None else encryption,
        )
        data = call(
            self._transport,
            "POST",
            self._path(),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("destination") if isinstance(data, Mapping) else None
        return BackupDestination.from_dict(raw if isinstance(raw, Mapping) else data)

    def update(
        self,
        destination_id: str,
        *,
        name: str | None | Any = UNSET,
        bucket: str | None | Any = UNSET,
        region: str | None | Any = UNSET,
        endpoint: str | None | Any = UNSET,
        path_prefix: str | None | Any = UNSET,
        access_key_id: str | None | Any = UNSET,
        secret_access_key: str | None | Any = UNSET,
        idempotency_key: str | None = None,
    ) -> BackupDestination:
        """Update a backup destination."""
        body = body_dict(
            name=name,
            bucket=bucket,
            region=region,
            endpoint=endpoint,
            path_prefix=path_prefix,
            access_key_id=access_key_id,
            secret_access_key=secret_access_key,
        )
        data = call(
            self._transport,
            "PATCH",
            self._path(destination_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("destination") if isinstance(data, Mapping) else None
        return BackupDestination.from_dict(raw if isinstance(raw, Mapping) else data)

    def delete(
        self, destination_id: str, *, idempotency_key: str | None = None
    ) -> Deleted:
        """Delete a backup destination."""
        data = call(
            self._transport,
            "DELETE",
            self._path(destination_id),
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    def test(
        self, destination_id: str, *, idempotency_key: str | None = None
    ) -> BackupDestinationTestResult:
        """Test a backup destination's connection."""
        data = call(
            self._transport,
            "POST",
            self._path(destination_id, "test"),
            idempotency_key=idempotency_key,
        )
        return BackupDestinationTestResult.from_dict(data)
