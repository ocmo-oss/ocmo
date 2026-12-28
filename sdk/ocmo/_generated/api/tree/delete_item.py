from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_schema import DeleteSchema
from ...models.error_schema import ErrorSchema
from ...types import UNSET, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    preview: bool | Unset = True,
    version: None | str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["preview"] = preview

    json_version: None | str | Unset
    if isinstance(version, Unset):
        json_version = UNSET
    else:
        json_version = version
    params["version"] = json_version

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/ns/{namespace}/~delete/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> DeleteSchema | ErrorSchema | None:
    if response.status_code == 200:
        response_200 = DeleteSchema.from_dict(response.json())

        return response_200

    if response.status_code == 404:
        response_404 = ErrorSchema.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[DeleteSchema | ErrorSchema]:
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
    preview: bool | Unset = True,
    version: None | str | Unset = UNSET,
) -> Response[DeleteSchema | ErrorSchema]:
    """Delete Item

     Delete a tree item or a specific version. preview=true (default) is a dry run.

    Args:
        namespace (str):
        path (str):
        preview (bool | Unset):  Default: True.
        version (None | str | Unset): Soft-delete only this version (number or tag, e.g. 2 or
            stable)

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        preview=preview,
        version=version,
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
    preview: bool | Unset = True,
    version: None | str | Unset = UNSET,
) -> DeleteSchema | ErrorSchema | None:
    """Delete Item

     Delete a tree item or a specific version. preview=true (default) is a dry run.

    Args:
        namespace (str):
        path (str):
        preview (bool | Unset):  Default: True.
        version (None | str | Unset): Soft-delete only this version (number or tag, e.g. 2 or
            stable)

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSchema | ErrorSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        preview=preview,
        version=version,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    preview: bool | Unset = True,
    version: None | str | Unset = UNSET,
) -> Response[DeleteSchema | ErrorSchema]:
    """Delete Item

     Delete a tree item or a specific version. preview=true (default) is a dry run.

    Args:
        namespace (str):
        path (str):
        preview (bool | Unset):  Default: True.
        version (None | str | Unset): Soft-delete only this version (number or tag, e.g. 2 or
            stable)

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        preview=preview,
        version=version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    preview: bool | Unset = True,
    version: None | str | Unset = UNSET,
) -> DeleteSchema | ErrorSchema | None:
    """Delete Item

     Delete a tree item or a specific version. preview=true (default) is a dry run.

    Args:
        namespace (str):
        path (str):
        preview (bool | Unset):  Default: True.
        version (None | str | Unset): Soft-delete only this version (number or tag, e.g. 2 or
            stable)

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSchema | ErrorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            preview=preview,
            version=version,
        )
    ).parsed
