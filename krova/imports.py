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
import threading
import time
from collections.abc import Mapping, Sequence
from concurrent.futures import Future, ThreadPoolExecutor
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
from ._generated.api.public import get_images as _get_images
from ._generated.models.get_images_response_200 import GetImagesResponse200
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

# Product behavior, as in the Krova CLI: parts in flight at once, tries per part, and the waits
# between tries in seconds.
_PART_PARALLELISM = 4
_PART_ATTEMPTS = 3
_RETRY_DELAYS = (0.5, 1.5)


# The ranges the API accepts for an imported Cube (``config/platform.ts`` in krova-cloud): vCPUs
# 1 to 32; RAM 1024 to 131072 MB in steps of 1024; disk 5 to 64000 GB in steps of 5. The API stays
# the authority; these only catch a typo before an upload or a call.
_CPU_RANGE = (1, 32, 1)
_RAM_MB_RANGE = (1024, 131_072, 1024)
_DISK_GB_RANGE = (5, 64_000, 5)


def _check_range(name: str, value: int, low_high_step: tuple[int, int, int]) -> None:
    low, high, step = low_high_step
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or not low <= value <= high
        or (value - low) % step
    ):
        raise ValueError(f"{name} must be a whole number from {low} to {high} in steps of {step}")


def _check_sizes(vcpus: int, ram_mb: int, disk_limit_gb: int) -> None:
    _check_range("vcpus", vcpus, _CPU_RANGE)
    _check_range("ram_mb", ram_mb, _RAM_MB_RANGE)
    _check_range("disk_limit_gb", disk_limit_gb, _DISK_GB_RANGE)


def _read_chunk(stream: BinaryIO, size: int) -> bytes:
    """Read ``size`` bytes, or whatever is left at the end. A short read is not the end: pipes
    and sockets hand back less than asked for, so keep reading until the chunk is full."""
    chunk = bytearray()
    while len(chunk) < size:
        piece = stream.read(size - len(chunk))
        if not piece:
            break
        chunk += piece
    return bytes(chunk)


@dataclass(frozen=True)
class ImportPart:
    """One uploaded part: its number (from 1) and the ETag the storage answered with."""

    part_number: int
    etag: str


def _put_part(storage: httpx.Client, number: int, url: str, chunk: bytes) -> ImportPart:
    """PUT one part, trying up to ``_PART_ATTEMPTS`` times on a 5xx or a dropped connection."""
    error: KrovaError | None = None
    for attempt in range(_PART_ATTEMPTS):
        if attempt:
            time.sleep(_RETRY_DELAYS[min(attempt - 1, len(_RETRY_DELAYS) - 1)])
        try:
            response = storage.put(url, content=chunk)
        except httpx.TransportError as err:
            error = KrovaError(f"Part {number} could not be sent: {err}")
            continue
        if response.is_success:
            etag = response.headers.get("etag")
            if not etag:
                raise KrovaError(
                    f"Storage answered part {number} without an ETag header, so the upload "
                    "cannot be completed",
                    status=response.status_code,
                )
            return ImportPart(number, etag.replace('"', ""))
        error = KrovaError(
            f"Storage refused part {number} (HTTP {response.status_code})",
            status=response.status_code,
        )
        if response.status_code < 500:  # an expired or refused URL will not get better
            raise error
    assert error is not None
    raise error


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
        from the regions catalog; omit it or pass ``auto`` to let Krova choose any region with
        capacity. The overrides set the Cube's size; a disk override can only grow the disk.
        ``expected_config`` is ``{"vcpus": ..., "ram_mb": ..., "disk_limit_gb": ...}`` from the
        archive's manifest, so the plan check at this step uses the Cube's real size.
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
        cancel_on_failure: bool = True,
    ) -> list[ImportPart]:
        """Send the archive to the URLs ``initiate`` returned; give the parts to ``complete``.

        ``file`` is a path or a binary file object, read once from its current position in
        ``chunk_size_bytes`` pieces, in order, with no more than four parts in memory and in
        flight at once. A part is tried three times when storage answers 5xx or the connection
        drops; a 4xx (an expired or refused URL) is not retried. The URLs belong to the storage
        service, not to the API, so this does not send your API key to them. ``timeout`` is the
        limit in seconds on each part's request, for connecting, sending and waiting each.

        The URLs expire one hour after ``initiate``. For a file that takes longer, start the
        import again rather than resuming. The file must hold exactly the number of bytes the
        import was started with: a shorter file, or one with bytes left after the last part,
        raises ``KrovaError``, as does storage refusing a part or answering without an ETag.
        On any failure the import is canceled so the half-uploaded parts do not stay behind
        (pass ``cancel_on_failure=False`` to keep it); a failed cancel never hides the error.
        """
        parts = initiated.parts if not isinstance(initiated.parts, Unset) else []
        chunk_size = initiated.chunk_size_bytes
        if isinstance(chunk_size, Unset) or not chunk_size:
            raise KrovaError("The import answer has no chunk size to upload with")

        opened = isinstance(file, (str, os.PathLike))
        stream: BinaryIO = open(Path(file), "rb") if opened else file  # type: ignore[arg-type]
        try:
            ordered = sorted(parts, key=lambda p: p.part_number)
            return self._send_parts(ordered, chunk_size, stream, timeout)
        except Exception:
            if cancel_on_failure and not isinstance(initiated.import_id, Unset):
                self._cancel_quietly(initiated.import_id)
            raise
        finally:
            if opened:
                stream.close()

    def _send_parts(
        self,
        parts: Sequence[Any],
        chunk_size: int,
        stream: BinaryIO,
        timeout: float,
    ) -> list[ImportPart]:
        storage_args: dict[str, Any] = {"timeout": httpx.Timeout(timeout)}
        if self._storage_transport is not None:
            storage_args["transport"] = self._storage_transport
        slots = threading.BoundedSemaphore(_PART_PARALLELISM)
        failed = threading.Event()

        def finished(future: Future[ImportPart]) -> None:
            if future.exception() is not None:
                failed.set()
            slots.release()

        futures: list[Future[ImportPart]] = []
        with (
            httpx.Client(**storage_args) as storage,
            ThreadPoolExecutor(max_workers=_PART_PARALLELISM) as pool,
        ):
            for index, part in enumerate(parts):
                slots.acquire()  # a slot is free once an earlier part has finished
                if failed.is_set():
                    slots.release()
                    break
                try:
                    chunk = _read_chunk(stream, chunk_size)
                    last = index == len(parts) - 1
                    if not chunk:
                        raise KrovaError(
                            f"The file ended before part {part.part_number}: it is shorter than "
                            "the size the import was started with"
                        )
                    if len(chunk) < chunk_size and not last:
                        raise KrovaError(
                            f"The file ended inside part {part.part_number}: it is shorter than "
                            "the size the import was started with"
                        )
                    if last and stream.read(1):
                        raise KrovaError(
                            "The file is longer than the size the import was started with: bytes "
                            f"are left after part {part.part_number}"
                        )
                except BaseException:
                    slots.release()
                    raise
                future = pool.submit(_put_part, storage, part.part_number, part.url, chunk)
                future.add_done_callback(finished)
                futures.append(future)
        return [future.result() for future in futures]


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
        archive's, and must equal ``disk_gb_override`` if you set one at ``initiate``. A size
        outside the ranges the API accepts raises ``ValueError`` before anything is sent, so the
        import stays open to try again; ``check_config`` also checks the image, and is best run
        before ``initiate``.

        A refused call does not cancel the import. When the API refuses before it starts the
        import (400 for a bad body, size or image, 403, 429), the import stays ``uploading``, so
        fix the cause and call ``complete`` again with the same parts. After it starts (422 when
        the Space cannot afford an hour of that size, or any later failure) the import is marked
        ``failed`` and cannot be completed again (409); start a new import. Stale imports are
        cleared by the server, so there is nothing to clean up here.
        """
        _check_sizes(vcpus, ram_mb, disk_limit_gb)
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

    def check_config(
        self, *, vcpus: int, ram_mb: int, disk_limit_gb: int, image_id: str
    ) -> None:
        """Check a Cube's size and image against what ``complete`` accepts, before you upload.

        Raises ``ValueError`` naming the problem. The sizes are checked locally first; the image
        needs one request to the public images catalog. The API stays the authority: this only
        spares you an upload that ``complete`` would refuse.
        """
        _check_sizes(vcpus, ram_mb, disk_limit_gb)
        response = self._transport.call(_get_images)
        images = [i.id for i in GetImagesResponse200.from_dict(response.json()).images]
        if image_id not in images:
            raise ValueError(f"image_id must be one of: {', '.join(images)}")

    def _cancel_quietly(self, import_id: str) -> None:
        """Cancel an import after a failure. The failure is the error to report, not this."""
        try:
            self.cancel(import_id)
        except Exception:  # noqa: S110
            pass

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
