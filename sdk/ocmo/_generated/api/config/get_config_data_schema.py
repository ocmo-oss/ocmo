from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.get_config_data_schema_response import GetConfigDataSchemaResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    version: str | Unset = "latest",
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["version"] = version

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/ns/{namespace}/~config-schema/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | GetConfigDataSchemaResponse | None:
    if response.status_code == 200:
        response_200 = GetConfigDataSchemaResponse.from_dict(response.json())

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
) -> Response[ErrorSchema | GetConfigDataSchemaResponse]:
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
    version: str | Unset = "latest",
) -> Response[ErrorSchema | GetConfigDataSchemaResponse]:
    """Config data JSON Schema

     Return JSON Schema for a config's data body, if one is defined.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | GetConfigDataSchemaResponse]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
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
    version: str | Unset = "latest",
) -> ErrorSchema | GetConfigDataSchemaResponse | None:
    """Config data JSON Schema

     Return JSON Schema for a config's data body, if one is defined.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | GetConfigDataSchemaResponse
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        version=version,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    version: str | Unset = "latest",
) -> Response[ErrorSchema | GetConfigDataSchemaResponse]:
    """Config data JSON Schema

     Return JSON Schema for a config's data body, if one is defined.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | GetConfigDataSchemaResponse]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        version=version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    version: str | Unset = "latest",
) -> ErrorSchema | GetConfigDataSchemaResponse | None:
    """Config data JSON Schema

     Return JSON Schema for a config's data body, if one is defined.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | GetConfigDataSchemaResponse
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            version=version,
        )
    ).parsed
