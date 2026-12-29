from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.task_stats_schema import TaskStatsSchema
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    namespace: None | str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    json_namespace: None | str | Unset
    if isinstance(namespace, Unset):
        json_namespace = UNSET
    else:
        json_namespace = namespace
    params["namespace"] = json_namespace

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/tasks/~stats/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | TaskStatsSchema | None:
    if response.status_code == 200:
        response_200 = TaskStatsSchema.from_dict(response.json())

        return response_200

    if response.status_code == 403:
        response_403 = ErrorSchema.from_dict(response.json())

        return response_403

    if response.status_code == 503:
        response_503 = ErrorSchema.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ErrorSchema | TaskStatsSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    namespace: None | str | Unset = UNSET,
) -> Response[ErrorSchema | TaskStatsSchema]:
    """Task Stats

     Task status totals and filter facets (global administrator, or ``namespace:write`` when
    ``namespace`` is set).

    Without ``namespace``, totals count all retained jobs; ``task_types`` and ``namespaces`` come from
    the newest 500
    per queue and state. With ``namespace``, totals and facets cover only matching jobs within that same
    scan window.

    Args:
        namespace (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TaskStatsSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    namespace: None | str | Unset = UNSET,
) -> ErrorSchema | TaskStatsSchema | None:
    """Task Stats

     Task status totals and filter facets (global administrator, or ``namespace:write`` when
    ``namespace`` is set).

    Without ``namespace``, totals count all retained jobs; ``task_types`` and ``namespaces`` come from
    the newest 500
    per queue and state. With ``namespace``, totals and facets cover only matching jobs within that same
    scan window.

    Args:
        namespace (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TaskStatsSchema
    """

    return sync_detailed(
        client=client,
        namespace=namespace,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    namespace: None | str | Unset = UNSET,
) -> Response[ErrorSchema | TaskStatsSchema]:
    """Task Stats

     Task status totals and filter facets (global administrator, or ``namespace:write`` when
    ``namespace`` is set).

    Without ``namespace``, totals count all retained jobs; ``task_types`` and ``namespaces`` come from
    the newest 500
    per queue and state. With ``namespace``, totals and facets cover only matching jobs within that same
    scan window.

    Args:
        namespace (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TaskStatsSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    namespace: None | str | Unset = UNSET,
) -> ErrorSchema | TaskStatsSchema | None:
    """Task Stats

     Task status totals and filter facets (global administrator, or ``namespace:write`` when
    ``namespace`` is set).

    Without ``namespace``, totals count all retained jobs; ``task_types`` and ``namespaces`` come from
    the newest 500
    per queue and state. With ``namespace``, totals and facets cover only matching jobs within that same
    scan window.

    Args:
        namespace (None | str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TaskStatsSchema
    """

    return (
        await asyncio_detailed(
            client=client,
            namespace=namespace,
        )
    ).parsed
