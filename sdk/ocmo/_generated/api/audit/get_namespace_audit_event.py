from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.audit_event_schema import AuditEventSchema
from ...models.error_schema import ErrorSchema
from ...types import Response


def _get_kwargs(
    namespace: str,
    event_id: str,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/ns/{namespace}/~audit/{event_id}".format(
            namespace=quote(str(namespace), safe=""),
            event_id=quote(str(event_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> AuditEventSchema | ErrorSchema | None:
    if response.status_code == 200:
        response_200 = AuditEventSchema.from_dict(response.json())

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
) -> Response[AuditEventSchema | ErrorSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    namespace: str,
    event_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[AuditEventSchema | ErrorSchema]:
    """Get Namespace Audit Event

     Get a single audit event within a namespace.

    Args:
        namespace (str):
        event_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuditEventSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        event_id=event_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    namespace: str,
    event_id: str,
    *,
    client: AuthenticatedClient,
) -> AuditEventSchema | ErrorSchema | None:
    """Get Namespace Audit Event

     Get a single audit event within a namespace.

    Args:
        namespace (str):
        event_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuditEventSchema | ErrorSchema
    """

    return sync_detailed(
        namespace=namespace,
        event_id=event_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    event_id: str,
    *,
    client: AuthenticatedClient,
) -> Response[AuditEventSchema | ErrorSchema]:
    """Get Namespace Audit Event

     Get a single audit event within a namespace.

    Args:
        namespace (str):
        event_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AuditEventSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        event_id=event_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    event_id: str,
    *,
    client: AuthenticatedClient,
) -> AuditEventSchema | ErrorSchema | None:
    """Get Namespace Audit Event

     Get a single audit event within a namespace.

    Args:
        namespace (str):
        event_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AuditEventSchema | ErrorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            event_id=event_id,
            client=client,
        )
    ).parsed
