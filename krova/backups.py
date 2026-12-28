"""Backups of deleted or exported Cubes, and the shares that copy a backup to another Space.

Backup calls need the Backups permissions (``backup.view`` to read, ``backup.manage`` for the
rest), not the Cube ones: a key whose member holds only Cube permissions gets a 403 here.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil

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
from ._http import Transport, complete_page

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
