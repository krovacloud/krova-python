"""Cube imports: bring a ``.cube`` archive in as a new Cube.

An import has three steps. ``initiate`` declares the archive's size and returns one presigned
upload URL per part. ``upload_parts`` sends the file to those URLs. ``complete`` hands the
collected ETags and the Cube's final size back, and Krova provisions the Cube. ``get`` follows its
progress and ``cancel`` abandons one that is still uploading.

The archive is a ``.cube`` file, such as one downloaded with ``client.backups.download``. The SDK
does not open it: ``complete`` needs the Cube's size and image, which the archive's own manifest
holds, so you pass them in.
"""

from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO, Literal

import httpx

from ._generated.api.imports import (
    delete_spaces_space_id_cubes_imports_import_id as _cancel_import,
)
from ._generated.api.imports import (
    get_spaces_space_id_cubes_imports_import_id as _get_import,
)
from ._generated.api.imports import (
    post_spaces_space_id_cubes_imports as _initiate_import,
)
from ._generated.api.imports import (
    post_spaces_space_id_cubes_imports_import_id_complete as _complete_import,
)
from ._generated.models.get_spaces_space_id_cubes_imports_import_id_response_200 import (
    GetSpacesSpaceIdCubesImportsImportIdResponse200,
)
from ._generated.models.get_spaces_space_id_cubes_imports_import_id_response_200_import import (
    GetSpacesSpaceIdCubesImportsImportIdResponse200Import,
)
from ._generated.models.post_spaces_space_id_cubes_imports_body_ssh_key_mode import (
    PostSpacesSpaceIdCubesImportsBodySshKeyMode,
)
from ._generated.models.post_spaces_space_id_cubes_imports_import_id_complete_body import (
    PostSpacesSpaceIdCubesImportsImportIdCompleteBody,
)
from ._generated.models.post_spaces_space_id_cubes_imports_import_id_complete_body_config import (
    PostSpacesSpaceIdCubesImportsImportIdCompleteBodyConfig,
)
from ._generated.models.post_spaces_space_id_cubes_imports_import_id_complete_body_parts_item import (  # noqa: E501
    PostSpacesSpaceIdCubesImportsImportIdCompleteBodyPartsItem,
)
from ._generated.models.post_spaces_space_id_cubes_imports_import_id_complete_response_200 import (
    PostSpacesSpaceIdCubesImportsImportIdCompleteResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_imports_response_201 import (
    PostSpacesSpaceIdCubesImportsResponse201,
)
from ._generated.types import UNSET, Unset
from ._http import JsonBody, Transport, body_dict, camel
from .errors import KrovaError


@dataclass(frozen=True)
class ImportPart:
    """One uploaded part: its number (from 1) and the ETag the storage answered with."""

    part_number: int
    etag: str


class Imports:
    """``client.imports``: bring a ``.cube`` archive in as a new Cube."""

    def __init__(
        self,
        transport: Transport,
        space_id: str,
        storage_transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._transport = transport
        self._space_id = space_id
        self._storage_transport = storage_transport

    def initiate(
        self,
        *,
        name: str,
        file_size_bytes: int,
        ssh_key_mode: Literal["replace", "keep"] | Unset = UNSET,
        ssh_public_key: str | None | Unset = UNSET,
        region: str | None | Unset = UNSET,
        vcpus_override: int | None | Unset = UNSET,
        ram_mb_override: int | None | Unset = UNSET,
        disk_gb_override: int | None | Unset = UNSET,
        user_data: str | None | Unset = UNSET,
        expected_config: Mapping[str, int] | None | Unset = UNSET,
    ) -> PostSpacesSpaceIdCubesImportsResponse201:
        """Start an import and return where to upload: ``import_id``, ``chunk_size_bytes`` and one
        presigned ``url`` per part. The URLs expire after an hour.

        ``file_size_bytes`` is the archive's size (1 MB to 60 GB). ``ssh_key_mode="replace"`` (the
        default) writes ``ssh_public_key`` to the login user and requires it; ``"keep"`` leaves the
        image's own keys untouched, so you must already hold a key it accepts. ``region`` is a slug
        from the regions catalog. The overrides set the Cube's size; a disk override can only grow
        the disk. ``expected_config`` is ``{"vcpus": ..., "ram_mb": ..., "disk_limit_gb": ...}``
        from the archive's manifest, so the plan check at this step uses the Cube's real size.
        """
        if not isinstance(ssh_key_mode, Unset):
            ssh_key_mode = PostSpacesSpaceIdCubesImportsBodySshKeyMode(ssh_key_mode).value
        if isinstance(expected_config, Mapping):
            expected_config = {camel(k): v for k, v in expected_config.items()}
        body = JsonBody(
            body_dict(
                name=name,
                file_size_bytes=file_size_bytes,
                ssh_key_mode=ssh_key_mode,
                ssh_public_key=ssh_public_key,
                region=region,
                vcpus_override=vcpus_override,
                ram_mb_override=ram_mb_override,
                disk_gb_override=disk_gb_override,
                user_data=user_data,
                expected_config=expected_config,
            )
        )
        response = self._transport.call(_initiate_import, self._space_id, body=body)
        return PostSpacesSpaceIdCubesImportsResponse201.from_dict(response.json())

    def upload_parts(
        self,
        initiated: PostSpacesSpaceIdCubesImportsResponse201,
        file: str | os.PathLike[str] | BinaryIO,
        *,
        timeout: float = 600.0,
    ) -> list[ImportPart]:
        """Send the archive to the URLs ``initiate`` returned; give the parts to ``complete``.

        ``file`` is a path or a binary file object, read once from its current position in
        ``chunk_size_bytes`` pieces, one part at a time. The URLs belong to the storage service,
        not to the API, so this does not send your API key to them. Raises ``KrovaError`` when
        storage refuses a part, answers without an ETag, or the file holds fewer bytes than parts.
        """
        parts = initiated.parts if not isinstance(initiated.parts, Unset) else []
        chunk_size = initiated.chunk_size_bytes
        if isinstance(chunk_size, Unset) or not chunk_size:
            raise KrovaError("The import answer has no chunk size to upload with")

        opened = isinstance(file, (str, os.PathLike))
        stream: BinaryIO = open(Path(file), "rb") if opened else file  # type: ignore[arg-type]
        uploaded: list[ImportPart] = []
        storage_args: dict[str, Any] = {"timeout": httpx.Timeout(timeout)}
        if self._storage_transport is not None:
            storage_args["transport"] = self._storage_transport
        try:
            with httpx.Client(**storage_args) as storage:
                for part in sorted(parts, key=lambda p: p.part_number):
                    number = part.part_number
                    chunk = stream.read(chunk_size)
                    if not chunk:
                        raise KrovaError(
                            f"The file ended before part {number}: it is shorter than the size "
                            "the import was started with"
                        )
                    response = storage.put(part.url, content=chunk)
                    if not response.is_success:
                        raise KrovaError(
                            f"Storage refused part {number} (HTTP {response.status_code})",
                            status=response.status_code,
                        )
                    etag = response.headers.get("etag")
                    if not etag:
                        raise KrovaError(
                            f"Storage answered part {number} without an ETag header, so the "
                            "upload cannot be completed",
                            status=response.status_code,
                        )
                    uploaded.append(ImportPart(number, etag.replace('"', "")))
        finally:
            if opened:
                stream.close()
        return uploaded

    def complete(
        self,
        import_id: str,
        *,
        parts: Sequence[ImportPart],
        vcpus: int,
        ram_mb: int,
        disk_limit_gb: int,
        image_id: str,
        user_data: str | None | Unset = UNSET,
    ) -> PostSpacesSpaceIdCubesImportsImportIdCompleteResponse200:
        """Finish an uploaded import: Krova provisions the Cube. Returns ``cube_id`` and status.

        ``parts`` is what ``upload_parts`` returned. ``vcpus``, ``ram_mb``, ``disk_limit_gb`` and
        ``image_id`` are the Cube's final size and image; the disk cannot be smaller than the
        archive's, and must equal ``disk_gb_override`` if you set one at ``initiate``. The API
        answers 409 unless the import is still ``uploading``, and 422 when the Space cannot afford
        an hour of that size.
        """
        config = PostSpacesSpaceIdCubesImportsImportIdCompleteBodyConfig(
            vcpus=vcpus,
            ram_mb=ram_mb,
            disk_limit_gb=disk_limit_gb,
            image_id=image_id,
            user_data=user_data,
        )
        body = PostSpacesSpaceIdCubesImportsImportIdCompleteBody(
            parts=[
                PostSpacesSpaceIdCubesImportsImportIdCompleteBodyPartsItem(
                    part_number=p.part_number, etag=p.etag
                )
                for p in parts
            ],
            config=config,
        )
        response = self._transport.call(_complete_import, self._space_id, import_id, body=body)
        return PostSpacesSpaceIdCubesImportsImportIdCompleteResponse200.from_dict(response.json())

    def get(self, import_id: str) -> GetSpacesSpaceIdCubesImportsImportIdResponse200Import:
        """Get an import: ``status`` is uploading, finalizing, provisioning, complete, failed or
        expired, with ``cube_id`` once the Cube exists and ``error`` when it failed."""
        response = self._transport.call(_get_import, self._space_id, import_id)
        parsed = GetSpacesSpaceIdCubesImportsImportIdResponse200.from_dict(response.json())
        if isinstance(parsed.import_, Unset):
            raise KrovaError(
                "The API returned no import",
                status=response.status_code,
                request_id=response.headers.get("x-request-id"),
            )
        return parsed.import_

    def cancel(self, import_id: str) -> None:
        """Cancel an import that is still uploading and release what was uploaded."""
        self._transport.call(_cancel_import, self._space_id, import_id)
