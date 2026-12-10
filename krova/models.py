"""The models the SDK's calls return, under short names.

These are the generated models, re-exported so you can annotate and import them without reaching
into ``krova._generated``, which is private and changes whenever the OpenAPI document does. The
long generated names stay available as the values these names point at.
"""

from __future__ import annotations

from ._generated.models.backup import Backup
from ._generated.models.backup_config import BackupConfig
from ._generated.models.backup_share import BackupShare
from ._generated.models.backup_share_status import BackupShareStatus
from ._generated.models.backup_status import BackupStatus
from ._generated.models.cube import Cube as CubeData
from ._generated.models.dns_record import DnsRecord
from ._generated.models.dns_record_status import DnsRecordStatus
from ._generated.models.domain import Domain
from ._generated.models.get_pricing_response_200 import GetPricingResponse200 as Pricing
from ._generated.models.get_spaces_space_id_backup_shares_response_200 import (
    GetSpacesSpaceIdBackupSharesResponse200 as BackupShareList,
)
from ._generated.models.get_spaces_space_id_backups_backup_id_download_response_200 import (
    GetSpacesSpaceIdBackupsBackupIdDownloadResponse200 as BackupDownload,
)
from ._generated.models.get_spaces_space_id_cubes_cube_id_domains_mapping_id_records_response_200 import (  # noqa: E501
    GetSpacesSpaceIdCubesCubeIdDomainsMappingIdRecordsResponse200 as DomainRecords,
)
from ._generated.models.get_spaces_space_id_cubes_imports_import_id_response_200_import import (
    GetSpacesSpaceIdCubesImportsImportIdResponse200Import as CubeImport,
)
from ._generated.models.image import Image
from ._generated.models.pagination import Pagination
from ._generated.models.post_spaces_space_id_backup_shares_share_id_accept_response_200 import (
    PostSpacesSpaceIdBackupSharesShareIdAcceptResponse200 as AcceptedBackupShare,
)
from ._generated.models.post_spaces_space_id_cubes_imports_import_id_complete_response_200 import (
    PostSpacesSpaceIdCubesImportsImportIdCompleteResponse200 as CompletedImport,
)
from ._generated.models.post_spaces_space_id_cubes_imports_response_201 import (
    PostSpacesSpaceIdCubesImportsResponse201 as InitiatedImport,
)
from ._generated.models.preview import Preview
from ._generated.models.preview_mode import PreviewMode
from ._generated.models.preview_status import PreviewStatus
from ._generated.models.region import Region
from ._generated.models.snapshot import Snapshot
from ._generated.models.space import Space
from ._generated.models.tcp_mapping import TcpMapping
from ._generated.models.webhook import Webhook
from ._generated.models.webhook_delivery import WebhookDelivery

__all__ = [
    "AcceptedBackupShare",
    "Backup",
    "BackupConfig",
    "BackupDownload",
    "BackupShare",
    "BackupShareList",
    "BackupShareStatus",
    "BackupStatus",
    "CompletedImport",
    "CubeData",
    "CubeImport",
    "DnsRecord",
    "DnsRecordStatus",
    "Domain",
    "DomainRecords",
    "Image",
    "InitiatedImport",
    "Pagination",
    "Pricing",
    "Preview",
    "PreviewMode",
    "PreviewStatus",
    "Region",
    "Snapshot",
    "Space",
    "TcpMapping",
    "Webhook",
    "WebhookDelivery",
]
