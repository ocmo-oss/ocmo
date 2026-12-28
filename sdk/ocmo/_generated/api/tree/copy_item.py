from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.copied_items_schema import CopiedItemsSchema
from ...models.error_schema import ErrorSchema
from ...models.location_payload import LocationPayload
from ...types import UNSET, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    body: LocationPayload,
    tag_to_copy: str | Unset = "latest",
    skip_reference_validation: bool | Unset = False,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["tag_to_copy"] = tag_to_copy

    params["skip_reference_validation"] = skip_reference_validation

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~copy/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> CopiedItemsSchema | ErrorSchema | None:
    if response.status_code == 200:
        response_200 = CopiedItemsSchema.from_dict(response.json())

        return response_200

    if response.status_code == 404:
        response_404 = ErrorSchema.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = ErrorSchema.from_dict(response.json())

        return response_409

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[CopiedItemsSchema | ErrorSchema]:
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
    body: LocationPayload,
    tag_to_copy: str | Unset = "latest",
    skip_reference_validation: bool | Unset = False,
) -> Response[CopiedItemsSchema | ErrorSchema]:
    """Copy Item

     Copy an item or subtree. Only the version at tag_to_copy is copied.

    Args:
        namespace (str):
        path (str):
        tag_to_copy (str | Unset):  Default: 'latest'.
        skip_reference_validation (bool | Unset):  Default: False.
        body (LocationPayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CopiedItemsSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
        tag_to_copy=tag_to_copy,
        skip_reference_validation=skip_reference_validation,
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
    body: LocationPayload,
    tag_to_copy: str | Unset = "latest",
    skip_reference_validation: bool | Unset = False,
) -> CopiedItemsSchema | ErrorSchema | None:
    """Copy Item

     Copy an item or subtree. Only the version at tag_to_copy is copied.

    Args:
        namespace (str):
        path (str):
        tag_to_copy (str | Unset):  Default: 'latest'.
        skip_reference_validation (bool | Unset):  Default: False.
        body (LocationPayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CopiedItemsSchema | ErrorSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        body=body,
        tag_to_copy=tag_to_copy,
        skip_reference_validation=skip_reference_validation,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: LocationPayload,
    tag_to_copy: str | Unset = "latest",
    skip_reference_validation: bool | Unset = False,
) -> Response[CopiedItemsSchema | ErrorSchema]:
    """Copy Item

     Copy an item or subtree. Only the version at tag_to_copy is copied.

    Args:
        namespace (str):
        path (str):
        tag_to_copy (str | Unset):  Default: 'latest'.
        skip_reference_validation (bool | Unset):  Default: False.
        body (LocationPayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CopiedItemsSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
        tag_to_copy=tag_to_copy,
        skip_reference_validation=skip_reference_validation,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: LocationPayload,
    tag_to_copy: str | Unset = "latest",
    skip_reference_validation: bool | Unset = False,
) -> CopiedItemsSchema | ErrorSchema | None:
    """Copy Item

     Copy an item or subtree. Only the version at tag_to_copy is copied.

    Args:
        namespace (str):
        path (str):
        tag_to_copy (str | Unset):  Default: 'latest'.
        skip_reference_validation (bool | Unset):  Default: False.
        body (LocationPayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CopiedItemsSchema | ErrorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            body=body,
            tag_to_copy=tag_to_copy,
            skip_reference_validation=skip_reference_validation,
        )
    ).parsed
