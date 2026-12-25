from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.lock_payload import LockPayload
from ...models.lock_schema import LockSchema
from ...types import Response


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    body: LockPayload,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~lock/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | LockSchema | None:
    if response.status_code == 201:
        response_201 = LockSchema.from_dict(response.json())

        return response_201

    if response.status_code == 404:
        response_404 = ErrorSchema.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = ErrorSchema.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = ErrorSchema.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ErrorSchema | LockSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: LockPayload,
) -> Response[ErrorSchema | LockSchema]:
    """Create Lock

     Create a lock on an existing tree path. Returns 409 if already locked.

    Args:
        namespace (str):
        path (str):
        body (LockPayload): Body for creating or replacing a subtree lock.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | LockSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: LockPayload,
) -> ErrorSchema | LockSchema | None:
    """Create Lock

     Create a lock on an existing tree path. Returns 409 if already locked.

    Args:
        namespace (str):
        path (str):
        body (LockPayload): Body for creating or replacing a subtree lock.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | LockSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: LockPayload,
) -> Response[ErrorSchema | LockSchema]:
    """Create Lock

     Create a lock on an existing tree path. Returns 409 if already locked.

    Args:
        namespace (str):
        path (str):
        body (LockPayload): Body for creating or replacing a subtree lock.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | LockSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: LockPayload,
) -> ErrorSchema | LockSchema | None:
    """Create Lock

     Create a lock on an existing tree path. Returns 409 if already locked.

    Args:
        namespace (str):
        path (str):
        body (LockPayload): Body for creating or replacing a subtree lock.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | LockSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            body=body,
        )
    ).parsed
