"""Backups of deleted or exported Cubes, and the shares that copy a backup to another Space.

Backup calls need the Backups permissions (``backup.view`` to read, ``backup.manage`` for the
rest), not the Cube ones: a key whose member holds only Cube permissions gets a 403 here.
"""

from __future__ import annotations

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
from ._generated.models.get_spaces_space_id_backups_backup_id_download_response_200 import (
    GetSpacesSpaceIdBackupsBackupIdDownloadResponse200,
)
from ._generated.models.get_spaces_space_id_backups_backup_id_response_200 import (
    GetSpacesSpaceIdBackupsBackupIdResponse200,
)
from ._generated.models.get_spaces_space_id_backups_response_200 import (
    GetSpacesSpaceIdBackupsResponse200,
)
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
from ._http import Transport


class Backups:
    """``client.backups``: a Space's backups."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list(self) -> list[Backup]:
        """List the Space's backups."""
        response = self._transport.call(_list_backups, self._space_id)
        return GetSpacesSpaceIdBackupsResponse200.from_dict(response.json()).backups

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

    def list(self) -> GetSpacesSpaceIdBackupSharesResponse200:
        """Pending, unexpired shares into (``incoming``) and out of (``outgoing``) the Space."""
        response = self._transport.call(_list_shares, self._space_id)
        return GetSpacesSpaceIdBackupSharesResponse200.from_dict(response.json())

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
