from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.paged_namespace_schema import PagedNamespaceSchema
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    name_filter: str | Unset = UNSET,
    limit: int | Unset = 100,
    offset: int | Unset = 0,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["name_filter"] = name_filter

    params["limit"] = limit

    params["offset"] = offset

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/ns/",
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> PagedNamespaceSchema | None:
    if response.status_code == 200:
        response_200 = PagedNamespaceSchema.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[PagedNamespaceSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    name_filter: str | Unset = UNSET,
    limit: int | Unset = 100,
    offset: int | Unset = 0,
) -> Response[PagedNamespaceSchema]:
    """List Namespaces

     List existing namespaces with optional name filter.

    Args:
        name_filter (str | Unset):
        limit (int | Unset):  Default: 100.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PagedNamespaceSchema]
    """

    kwargs = _get_kwargs(
        name_filter=name_filter,
        limit=limit,
        offset=offset,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    name_filter: str | Unset = UNSET,
    limit: int | Unset = 100,
    offset: int | Unset = 0,
) -> PagedNamespaceSchema | None:
    """List Namespaces

     List existing namespaces with optional name filter.

    Args:
        name_filter (str | Unset):
        limit (int | Unset):  Default: 100.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PagedNamespaceSchema
    """

    return sync_detailed(
        client=client,
        name_filter=name_filter,
        limit=limit,
        offset=offset,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    name_filter: str | Unset = UNSET,
    limit: int | Unset = 100,
    offset: int | Unset = 0,
) -> Response[PagedNamespaceSchema]:
    """List Namespaces

     List existing namespaces with optional name filter.

    Args:
        name_filter (str | Unset):
        limit (int | Unset):  Default: 100.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PagedNamespaceSchema]
    """

    kwargs = _get_kwargs(
        name_filter=name_filter,
        limit=limit,
        offset=offset,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    name_filter: str | Unset = UNSET,
    limit: int | Unset = 100,
    offset: int | Unset = 0,
) -> PagedNamespaceSchema | None:
    """List Namespaces

     List existing namespaces with optional name filter.

    Args:
        name_filter (str | Unset):
        limit (int | Unset):  Default: 100.
        offset (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PagedNamespaceSchema
    """

    return (
        await asyncio_detailed(
            client=client,
            name_filter=name_filter,
            limit=limit,
            offset=offset,
        )
    ).parsed
