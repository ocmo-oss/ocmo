from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.resolver_schema import ResolverSchema
from ...types import UNSET, File, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    body: str | File | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~resolver/~create/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
    }

    if isinstance(body, str):
        if not isinstance(body, Unset):
            _kwargs["json"] = body

        headers["Content-Type"] = "application/json"
    if isinstance(body, File):
        if not isinstance(body, Unset):
            _kwargs["content"] = body.payload
        headers["Content-Type"] = "application/octet-stream"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | ResolverSchema | None:
    if response.status_code == 201:
        response_201 = ResolverSchema.from_dict(response.json())

        return response_201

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
) -> Response[ErrorSchema | ResolverSchema]:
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
    body: str | File | Unset = UNSET,
) -> Response[ErrorSchema | ResolverSchema]:
    """Create Resolver

     Create a new Resolver. Returns token1 in full on creation.

    Args:
        namespace (str):
        path (str):
        body (str | Unset): Resolver configuration YAML. Default: ''.
        body (File | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | ResolverSchema]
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
    body: str | File | Unset = UNSET,
) -> ErrorSchema | ResolverSchema | None:
    """Create Resolver

     Create a new Resolver. Returns token1 in full on creation.

    Args:
        namespace (str):
        path (str):
        body (str | Unset): Resolver configuration YAML. Default: ''.
        body (File | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | ResolverSchema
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
    body: str | File | Unset = UNSET,
) -> Response[ErrorSchema | ResolverSchema]:
    """Create Resolver

     Create a new Resolver. Returns token1 in full on creation.

    Args:
        namespace (str):
        path (str):
        body (str | Unset): Resolver configuration YAML. Default: ''.
        body (File | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | ResolverSchema]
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
    body: str | File | Unset = UNSET,
) -> ErrorSchema | ResolverSchema | None:
    """Create Resolver

     Create a new Resolver. Returns token1 in full on creation.

    Args:
        namespace (str):
        path (str):
        body (str | Unset): Resolver configuration YAML. Default: ''.
        body (File | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | ResolverSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            body=body,
        )
    ).parsed
