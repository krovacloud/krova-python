from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_200 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200,
)
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_400 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400,
)
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_401 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401,
)
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_403 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403,
)
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_404 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404,
)
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_409 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409,
)
from ...models.post_spaces_space_id_template_runs_template_run_id_retry_response_422 import (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    template_run_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/template-runs/{template_run_id}/retry".format(
            space_id=quote(str(space_id), safe=""),
            template_run_id=quote(str(template_run_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422.from_dict(
                response.json()
            )
        )

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
]:
    """Retry failed services in a run.

     Retry failed services in a run. Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        template_run_id=template_run_id,
        idempotency_key=idempotency_key,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
    | None
):
    """Retry failed services in a run.

     Retry failed services in a run. Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
    """

    return sync_detailed(
        space_id=space_id,
        template_run_id=template_run_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    template_run_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
]:
    """Retry failed services in a run.

     Retry failed services in a run. Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        template_run_id=template_run_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    template_run_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409
    | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
    | None
):
    """Retry failed services in a run.

     Retry failed services in a run. Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        template_run_id (str):  Example: templateRunId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse200 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse400 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse401 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse403 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse404 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse409 | PostSpacesSpaceIdTemplateRunsTemplateRunIdRetryResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            template_run_id=template_run_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
