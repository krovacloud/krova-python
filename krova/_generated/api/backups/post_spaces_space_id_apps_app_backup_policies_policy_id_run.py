from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_200 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200,
)
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_400 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400,
)
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_401 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401,
)
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_403 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403,
)
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_404 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404,
)
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_409 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409,
)
from ...models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_422 import (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    policy_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/apps/{app}/backup-policies/{policy_id}/run".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            policy_id=quote(str(policy_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    app: str,
    policy_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
]:
    """Queue a backup from a policy now (keeps the policy schedule).

     Queue a backup from a policy now (keeps the policy schedule). Requires the `Backups` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        policy_id (str):  Example: policyId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        policy_id=policy_id,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    policy_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
    | None
):
    """Queue a backup from a policy now (keeps the policy schedule).

     Queue a backup from a policy now (keeps the policy schedule). Requires the `Backups` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        policy_id (str):  Example: policyId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        policy_id=policy_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    policy_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
]:
    """Queue a backup from a policy now (keeps the policy schedule).

     Queue a backup from a policy now (keeps the policy schedule). Requires the `Backups` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        policy_id (str):  Example: policyId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        policy_id=policy_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    policy_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409
    | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
    | None
):
    """Queue a backup from a policy now (keeps the policy schedule).

     Queue a backup from a policy now (keeps the policy schedule). Requires the `Backups` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        policy_id (str):  Example: policyId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse200 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse400 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse401 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse404 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse409 | PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            policy_id=policy_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
