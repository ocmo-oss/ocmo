from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.transformator_schema import TransformatorSchema
from ...models.transformator_update_payload import TransformatorUpdatePayload
from ...types import Response


def _get_kwargs(
    namespace: str,
    name: str,
    *,
    body: TransformatorUpdatePayload,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/api/v1/ns/{namespace}/~transformator/{name}".format(
            namespace=quote(str(namespace), safe=""),
            name=quote(str(name), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | TransformatorSchema | None:
    if response.status_code == 200:
        response_200 = TransformatorSchema.from_dict(response.json())

        return response_200

    if response.status_code == 404:
        response_404 = ErrorSchema.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = ErrorSchema.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ErrorSchema | TransformatorSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    namespace: str,
    name: str,
    *,
    client: AuthenticatedClient,
    body: TransformatorUpdatePayload,
) -> Response[ErrorSchema | TransformatorSchema]:
    """Replace Transformator

     Replace a transformator's code and, when given, its type and description.

    Args:
        namespace (str):
        name (str):
        body (TransformatorUpdatePayload): Body for replacing a transformator's code; omitted
            fields keep their current value.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TransformatorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        name=name,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    namespace: str,
    name: str,
    *,
    client: AuthenticatedClient,
    body: TransformatorUpdatePayload,
) -> ErrorSchema | TransformatorSchema | None:
    """Replace Transformator

     Replace a transformator's code and, when given, its type and description.

    Args:
        namespace (str):
        name (str):
        body (TransformatorUpdatePayload): Body for replacing a transformator's code; omitted
            fields keep their current value.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TransformatorSchema
    """

    return sync_detailed(
        namespace=namespace,
        name=name,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    name: str,
    *,
    client: AuthenticatedClient,
    body: TransformatorUpdatePayload,
) -> Response[ErrorSchema | TransformatorSchema]:
    """Replace Transformator

     Replace a transformator's code and, when given, its type and description.

    Args:
        namespace (str):
        name (str):
        body (TransformatorUpdatePayload): Body for replacing a transformator's code; omitted
            fields keep their current value.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TransformatorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        name=name,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    name: str,
    *,
    client: AuthenticatedClient,
    body: TransformatorUpdatePayload,
) -> ErrorSchema | TransformatorSchema | None:
    """Replace Transformator

     Replace a transformator's code and, when given, its type and description.

    Args:
        namespace (str):
        name (str):
        body (TransformatorUpdatePayload): Body for replacing a transformator's code; omitted
            fields keep their current value.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TransformatorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            name=name,
            client=client,
            body=body,
        )
    ).parsed
