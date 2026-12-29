from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_template_runs_template_run_id_response_200 import (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200,
)
from ...models.get_spaces_space_id_template_runs_template_run_id_response_400 import (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400,
)
from ...models.get_spaces_space_id_template_runs_template_run_id_response_401 import (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401,
)
from ...models.get_spaces_space_id_template_runs_template_run_id_response_403 import (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403,
)
from ...models.get_spaces_space_id_template_runs_template_run_id_response_404 import (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    template_run_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/template-runs/{template_run_id}".format(
            space_id=quote(str(space_id), safe=""),
            template_run_id=quote(str(template_run_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404.from_dict(
            response.json()
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    template_run_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
]:
    """Template run status.

     Template run status. Requires the `Templates` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        template_run_id=template_run_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    template_run_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
    | None
):
    """Template run status.

     Template run status. Requires the `Templates` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
    """

    return sync_detailed(
        space_id=space_id,
        template_run_id=template_run_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    template_run_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
]:
    """Template run status.

     Template run status. Requires the `Templates` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        template_run_id=template_run_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    template_run_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403
    | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
    | None
):
    """Template run status.

     Template run status. Requires the `Templates` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse200 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse400 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse401 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse403 | GetSpacesSpaceIdTemplateRunsTemplateRunIdResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            template_run_id=template_run_id,
            client=client,
        )
    ).parsed
