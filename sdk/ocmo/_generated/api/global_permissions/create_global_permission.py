from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.global_permission_rule_payload import GlobalPermissionRulePayload
from ...models.global_permission_rule_schema import GlobalPermissionRuleSchema
from ...types import Response


def _get_kwargs(
    *,
    body: GlobalPermissionRulePayload,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/global-permissions/",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | GlobalPermissionRuleSchema | None:
    if response.status_code == 201:
        response_201 = GlobalPermissionRuleSchema.from_dict(response.json())

        return response_201

    if response.status_code == 422:
        response_422 = ErrorSchema.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ErrorSchema | GlobalPermissionRuleSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    body: GlobalPermissionRulePayload,
) -> Response[ErrorSchema | GlobalPermissionRuleSchema]:
    """Create Global Permission

     Append a new Global Permission rule at the end of the ordered list.

    Args:
        body (GlobalPermissionRulePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | GlobalPermissionRuleSchema]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    body: GlobalPermissionRulePayload,
) -> ErrorSchema | GlobalPermissionRuleSchema | None:
    """Create Global Permission

     Append a new Global Permission rule at the end of the ordered list.

    Args:
        body (GlobalPermissionRulePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | GlobalPermissionRuleSchema
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    body: GlobalPermissionRulePayload,
) -> Response[ErrorSchema | GlobalPermissionRuleSchema]:
    """Create Global Permission

     Append a new Global Permission rule at the end of the ordered list.

    Args:
        body (GlobalPermissionRulePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | GlobalPermissionRuleSchema]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    body: GlobalPermissionRulePayload,
) -> ErrorSchema | GlobalPermissionRuleSchema | None:
    """Create Global Permission

     Append a new Global Permission rule at the end of the ordered list.

    Args:
        body (GlobalPermissionRulePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | GlobalPermissionRuleSchema
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
