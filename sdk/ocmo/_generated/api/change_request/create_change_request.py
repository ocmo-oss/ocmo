from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.change_request_schema import ChangeRequestSchema
from ...models.error_schema import ErrorSchema
from ...types import UNSET, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    title: str,
    description: str | Unset = "",
    base_version: None | str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["title"] = title

    params["description"] = description

    json_base_version: None | str | Unset
    if isinstance(base_version, Unset):
        json_base_version = UNSET
    else:
        json_base_version = base_version
    params["base_version"] = json_base_version

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~change-requests/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ChangeRequestSchema | ErrorSchema | None:
    if response.status_code == 201:
        response_201 = ChangeRequestSchema.from_dict(response.json())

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
) -> Response[ChangeRequestSchema | ErrorSchema]:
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
    title: str,
    description: str | Unset = "",
    base_version: None | str | Unset = UNSET,
) -> Response[ChangeRequestSchema | ErrorSchema]:
    """Create Change Request

    Args:
        namespace (str):
        path (str):
        title (str):
        description (str | Unset):  Default: ''.
        base_version (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ChangeRequestSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        title=title,
        description=description,
        base_version=base_version,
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
    title: str,
    description: str | Unset = "",
    base_version: None | str | Unset = UNSET,
) -> ChangeRequestSchema | ErrorSchema | None:
    """Create Change Request

    Args:
        namespace (str):
        path (str):
        title (str):
        description (str | Unset):  Default: ''.
        base_version (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ChangeRequestSchema | ErrorSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        title=title,
        description=description,
        base_version=base_version,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    title: str,
    description: str | Unset = "",
    base_version: None | str | Unset = UNSET,
) -> Response[ChangeRequestSchema | ErrorSchema]:
    """Create Change Request

    Args:
        namespace (str):
        path (str):
        title (str):
        description (str | Unset):  Default: ''.
        base_version (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ChangeRequestSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        title=title,
        description=description,
        base_version=base_version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    title: str,
    description: str | Unset = "",
    base_version: None | str | Unset = UNSET,
) -> ChangeRequestSchema | ErrorSchema | None:
    """Create Change Request

    Args:
        namespace (str):
        path (str):
        title (str):
        description (str | Unset):  Default: ''.
        base_version (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ChangeRequestSchema | ErrorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            title=title,
            description=description,
            base_version=base_version,
        )
    ).parsed
