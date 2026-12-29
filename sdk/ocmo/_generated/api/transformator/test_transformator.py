from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.transformator_test_payload import TransformatorTestPayload
from ...models.transformator_test_result_schema import TransformatorTestResultSchema
from ...types import Response


def _get_kwargs(
    namespace: str,
    name: str,
    *,
    body: TransformatorTestPayload,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~transformator/{name}/~test/".format(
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
) -> ErrorSchema | TransformatorTestResultSchema | None:
    if response.status_code == 200:
        response_200 = TransformatorTestResultSchema.from_dict(response.json())

        return response_200

    if response.status_code == 404:
        response_404 = ErrorSchema.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = ErrorSchema.from_dict(response.json())

        return response_422

    if response.status_code == 503:
        response_503 = ErrorSchema.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ErrorSchema | TransformatorTestResultSchema]:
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
    body: TransformatorTestPayload,
) -> Response[ErrorSchema | TransformatorTestResultSchema]:
    """Test Transformator

     Run unsaved code on dummy data. Used by the web UI; `name` need not exist yet.

    Args:
        namespace (str):
        name (str):
        body (TransformatorTestPayload): Unsaved transformator code and the dummy data to run it
            on.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TransformatorTestResultSchema]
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
    body: TransformatorTestPayload,
) -> ErrorSchema | TransformatorTestResultSchema | None:
    """Test Transformator

     Run unsaved code on dummy data. Used by the web UI; `name` need not exist yet.

    Args:
        namespace (str):
        name (str):
        body (TransformatorTestPayload): Unsaved transformator code and the dummy data to run it
            on.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TransformatorTestResultSchema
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
    body: TransformatorTestPayload,
) -> Response[ErrorSchema | TransformatorTestResultSchema]:
    """Test Transformator

     Run unsaved code on dummy data. Used by the web UI; `name` need not exist yet.

    Args:
        namespace (str):
        name (str):
        body (TransformatorTestPayload): Unsaved transformator code and the dummy data to run it
            on.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TransformatorTestResultSchema]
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
    body: TransformatorTestPayload,
) -> ErrorSchema | TransformatorTestResultSchema | None:
    """Test Transformator

     Run unsaved code on dummy data. Used by the web UI; `name` need not exist yet.

    Args:
        namespace (str):
        name (str):
        body (TransformatorTestPayload): Unsaved transformator code and the dummy data to run it
            on.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TransformatorTestResultSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            name=name,
            client=client,
            body=body,
        )
    ).parsed
