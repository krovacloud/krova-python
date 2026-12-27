from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_previews_body import (
    PostSpacesSpaceIdCubesCubeIdPreviewsBody,
)
from ...models.post_spaces_space_id_cubes_cube_id_previews_response_202 import (
    PostSpacesSpaceIdCubesCubeIdPreviewsResponse202,
)
from ...models.post_spaces_space_id_cubes_cube_id_previews_response_422 import (
    PostSpacesSpaceIdCubesCubeIdPreviewsResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    cube_id: str,
    *,
    body: PostSpacesSpaceIdCubesCubeIdPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes/{cube_id}/previews".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
    | None
):
    if response.status_code == 202:
        response_202 = PostSpacesSpaceIdCubesCubeIdPreviewsResponse202.from_dict(
            response.json()
        )

        return response_202

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = cast(Any, None)
        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = cast(Any, None)
        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdCubesCubeIdPreviewsResponse422.from_dict(
            response.json()
        )

        return response_422

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if response.status_code == 503:
        response_503 = cast(Any, None)
        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdCubesCubeIdPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
]:
    """Create a private preview link for a Cube port

     Makes a private link to one port of the Cube. The link is returned in this response and never again;
    anyone who holds it can open the port until `expiresAt` or a revoke, so share it as you would a
    password. Krova does not store the link, not even for an idempotent retry: repeating the request
    with the same `Idempotency-Key` returns the preview with `link` set to `null` and `linkShownOnce`
    set to `true`. If you lost the link, revoke the preview and create another. Open it in a browser:
    the first visit trades the token for a cookie and redirects to the clean address. Do not paste it
    into a command-line tool or a script, where it lands in shell history and logs. A preview is created
    in the background: the link works once `status` is `ready` (the `cube.preview.created` webhook, or
    poll the GET). Opening it earlier can cache a failed lookup for up to 15 minutes. The cookie is
    `SameSite=Lax`, so a preview page embedded in an iframe on another site will not carry its cookie.
    `mode` is recorded and returned but does not restrict a visitor. Ports 22, 2019, 2822, 2823, 2824,
    2825 and 2826 are refused, and so is a Cube whose SSH port was changed. A Cube holds at most 25
    previews and a space 100; a space can create 30 an hour.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202 | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdCubesCubeIdPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
    | None
):
    """Create a private preview link for a Cube port

     Makes a private link to one port of the Cube. The link is returned in this response and never again;
    anyone who holds it can open the port until `expiresAt` or a revoke, so share it as you would a
    password. Krova does not store the link, not even for an idempotent retry: repeating the request
    with the same `Idempotency-Key` returns the preview with `link` set to `null` and `linkShownOnce`
    set to `true`. If you lost the link, revoke the preview and create another. Open it in a browser:
    the first visit trades the token for a cookie and redirects to the clean address. Do not paste it
    into a command-line tool or a script, where it lands in shell history and logs. A preview is created
    in the background: the link works once `status` is `ready` (the `cube.preview.created` webhook, or
    poll the GET). Opening it earlier can cache a failed lookup for up to 15 minutes. The cookie is
    `SameSite=Lax`, so a preview page embedded in an iframe on another site will not carry its cookie.
    `mode` is recorded and returned but does not restrict a visitor. Ports 22, 2019, 2822, 2823, 2824,
    2825 and 2826 are refused, and so is a Cube whose SSH port was changed. A Cube holds at most 25
    previews and a space 100; a space can create 30 an hour.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202 | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
    """

    return sync_detailed(
        space_id=space_id,
        cube_id=cube_id,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdCubesCubeIdPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
]:
    """Create a private preview link for a Cube port

     Makes a private link to one port of the Cube. The link is returned in this response and never again;
    anyone who holds it can open the port until `expiresAt` or a revoke, so share it as you would a
    password. Krova does not store the link, not even for an idempotent retry: repeating the request
    with the same `Idempotency-Key` returns the preview with `link` set to `null` and `linkShownOnce`
    set to `true`. If you lost the link, revoke the preview and create another. Open it in a browser:
    the first visit trades the token for a cookie and redirects to the clean address. Do not paste it
    into a command-line tool or a script, where it lands in shell history and logs. A preview is created
    in the background: the link works once `status` is `ready` (the `cube.preview.created` webhook, or
    poll the GET). Opening it earlier can cache a failed lookup for up to 15 minutes. The cookie is
    `SameSite=Lax`, so a preview page embedded in an iframe on another site will not carry its cookie.
    `mode` is recorded and returned but does not restrict a visitor. Ports 22, 2019, 2822, 2823, 2824,
    2825 and 2826 are refused, and so is a Cube whose SSH port was changed. A Cube holds at most 25
    previews and a space 100; a space can create 30 an hour.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202 | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdCubesCubeIdPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202
    | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
    | None
):
    """Create a private preview link for a Cube port

     Makes a private link to one port of the Cube. The link is returned in this response and never again;
    anyone who holds it can open the port until `expiresAt` or a revoke, so share it as you would a
    password. Krova does not store the link, not even for an idempotent retry: repeating the request
    with the same `Idempotency-Key` returns the preview with `link` set to `null` and `linkShownOnce`
    set to `true`. If you lost the link, revoke the preview and create another. Open it in a browser:
    the first visit trades the token for a cookie and redirects to the clean address. Do not paste it
    into a command-line tool or a script, where it lands in shell history and logs. A preview is created
    in the background: the link works once `status` is `ready` (the `cube.preview.created` webhook, or
    poll the GET). Opening it earlier can cache a failed lookup for up to 15 minutes. The cookie is
    `SameSite=Lax`, so a preview page embedded in an iframe on another site will not carry its cookie.
    `mode` is recorded and returned but does not restrict a visitor. Ports 22, 2019, 2822, 2823, 2824,
    2825 and 2826 are refused, and so is a Cube whose SSH port was changed. A Cube holds at most 25
    previews and a space 100; a space can create 30 an hour.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdPreviewsResponse202 | PostSpacesSpaceIdCubesCubeIdPreviewsResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
