from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...types import UNSET, Response


def _get_kwargs(
    namespace: str,
    path: str,
    comment_id: int,
    *,
    number: int,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["number"] = number

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/api/v1/ns/{namespace}/~change-requests/{path}/~comments/{comment_id}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
            comment_id=quote(str(comment_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> Any | ErrorSchema | None:
    if response.status_code == 204:
        response_204 = cast(Any, None)
        return response_204

    if response.status_code == 403:
        response_403 = ErrorSchema.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = ErrorSchema.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> Response[Any | ErrorSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    namespace: str,
    path: str,
    comment_id: int,
    *,
    client: AuthenticatedClient,
    number: int,
) -> Response[Any | ErrorSchema]:
    """Delete Change Request Comment

    Args:
        namespace (str):
        path (str):
        comment_id (int):
        number (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        comment_id=comment_id,
        number=number,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    namespace: str,
    path: str,
    comment_id: int,
    *,
    client: AuthenticatedClient,
    number: int,
) -> Any | ErrorSchema | None:
    """Delete Change Request Comment

    Args:
        namespace (str):
        path (str):
        comment_id (int):
        number (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | ErrorSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        comment_id=comment_id,
        client=client,
        number=number,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    comment_id: int,
    *,
    client: AuthenticatedClient,
    number: int,
) -> Response[Any | ErrorSchema]:
    """Delete Change Request Comment

    Args:
        namespace (str):
        path (str):
        comment_id (int):
        number (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        comment_id=comment_id,
        number=number,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    comment_id: int,
    *,
    client: AuthenticatedClient,
    number: int,
) -> Any | ErrorSchema | None:
    """Delete Change Request Comment

    Args:
        namespace (str):
        path (str):
        comment_id (int):
        number (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | ErrorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            comment_id=comment_id,
            client=client,
            number=number,
        )
    ).parsed
