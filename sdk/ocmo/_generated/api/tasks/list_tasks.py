import datetime
from http import HTTPStatus
from typing import Any

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error_schema import ErrorSchema
from ...models.task_list_schema import TaskListSchema
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    status: None | str | Unset = UNSET,
    task_type: None | str | Unset = UNSET,
    namespace: None | str | Unset = UNSET,
    id: None | str | Unset = UNSET,
    name: None | str | Unset = UNSET,
    enqueued_from: datetime.datetime | None | Unset = UNSET,
    enqueued_to: datetime.datetime | None | Unset = UNSET,
    page: int | Unset = 1,
    page_size: int | Unset = 50,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    json_status: None | str | Unset
    if isinstance(status, Unset):
        json_status = UNSET
    else:
        json_status = status
    params["status"] = json_status

    json_task_type: None | str | Unset
    if isinstance(task_type, Unset):
        json_task_type = UNSET
    else:
        json_task_type = task_type
    params["task_type"] = json_task_type

    json_namespace: None | str | Unset
    if isinstance(namespace, Unset):
        json_namespace = UNSET
    else:
        json_namespace = namespace
    params["namespace"] = json_namespace

    json_id: None | str | Unset
    if isinstance(id, Unset):
        json_id = UNSET
    else:
        json_id = id
    params["id"] = json_id

    json_name: None | str | Unset
    if isinstance(name, Unset):
        json_name = UNSET
    else:
        json_name = name
    params["name"] = json_name

    json_enqueued_from: None | str | Unset
    if isinstance(enqueued_from, Unset):
        json_enqueued_from = UNSET
    elif isinstance(enqueued_from, datetime.datetime):
        json_enqueued_from = enqueued_from.isoformat()
    else:
        json_enqueued_from = enqueued_from
    params["enqueued_from"] = json_enqueued_from

    json_enqueued_to: None | str | Unset
    if isinstance(enqueued_to, Unset):
        json_enqueued_to = UNSET
    elif isinstance(enqueued_to, datetime.datetime):
        json_enqueued_to = enqueued_to.isoformat()
    else:
        json_enqueued_to = enqueued_to
    params["enqueued_to"] = json_enqueued_to

    params["page"] = page

    params["page_size"] = page_size

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/tasks/",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ErrorSchema | TaskListSchema | None:
    if response.status_code == 200:
        response_200 = TaskListSchema.from_dict(response.json())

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
) -> Response[ErrorSchema | TaskListSchema]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    status: None | str | Unset = UNSET,
    task_type: None | str | Unset = UNSET,
    namespace: None | str | Unset = UNSET,
    id: None | str | Unset = UNSET,
    name: None | str | Unset = UNSET,
    enqueued_from: datetime.datetime | None | Unset = UNSET,
    enqueued_to: datetime.datetime | None | Unset = UNSET,
    page: int | Unset = 1,
    page_size: int | Unset = 50,
) -> Response[ErrorSchema | TaskListSchema]:
    """List Tasks

     List background tasks (global administrator, or ``namespace:write`` when ``namespace`` is set).

    Filtering and ``total`` cover the newest 500 jobs per queue and state.

    Args:
        status (None | str | Unset):
        task_type (None | str | Unset):
        namespace (None | str | Unset):
        id (None | str | Unset):
        name (None | str | Unset): Case-insensitive substring match on the task display name
        enqueued_from (datetime.datetime | None | Unset):
        enqueued_to (datetime.datetime | None | Unset):
        page (int | Unset):  Default: 1.
        page_size (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TaskListSchema]
    """

    kwargs = _get_kwargs(
        status=status,
        task_type=task_type,
        namespace=namespace,
        id=id,
        name=name,
        enqueued_from=enqueued_from,
        enqueued_to=enqueued_to,
        page=page,
        page_size=page_size,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    status: None | str | Unset = UNSET,
    task_type: None | str | Unset = UNSET,
    namespace: None | str | Unset = UNSET,
    id: None | str | Unset = UNSET,
    name: None | str | Unset = UNSET,
    enqueued_from: datetime.datetime | None | Unset = UNSET,
    enqueued_to: datetime.datetime | None | Unset = UNSET,
    page: int | Unset = 1,
    page_size: int | Unset = 50,
) -> ErrorSchema | TaskListSchema | None:
    """List Tasks

     List background tasks (global administrator, or ``namespace:write`` when ``namespace`` is set).

    Filtering and ``total`` cover the newest 500 jobs per queue and state.

    Args:
        status (None | str | Unset):
        task_type (None | str | Unset):
        namespace (None | str | Unset):
        id (None | str | Unset):
        name (None | str | Unset): Case-insensitive substring match on the task display name
        enqueued_from (datetime.datetime | None | Unset):
        enqueued_to (datetime.datetime | None | Unset):
        page (int | Unset):  Default: 1.
        page_size (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TaskListSchema
    """

    return sync_detailed(
        client=client,
        status=status,
        task_type=task_type,
        namespace=namespace,
        id=id,
        name=name,
        enqueued_from=enqueued_from,
        enqueued_to=enqueued_to,
        page=page,
        page_size=page_size,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    status: None | str | Unset = UNSET,
    task_type: None | str | Unset = UNSET,
    namespace: None | str | Unset = UNSET,
    id: None | str | Unset = UNSET,
    name: None | str | Unset = UNSET,
    enqueued_from: datetime.datetime | None | Unset = UNSET,
    enqueued_to: datetime.datetime | None | Unset = UNSET,
    page: int | Unset = 1,
    page_size: int | Unset = 50,
) -> Response[ErrorSchema | TaskListSchema]:
    """List Tasks

     List background tasks (global administrator, or ``namespace:write`` when ``namespace`` is set).

    Filtering and ``total`` cover the newest 500 jobs per queue and state.

    Args:
        status (None | str | Unset):
        task_type (None | str | Unset):
        namespace (None | str | Unset):
        id (None | str | Unset):
        name (None | str | Unset): Case-insensitive substring match on the task display name
        enqueued_from (datetime.datetime | None | Unset):
        enqueued_to (datetime.datetime | None | Unset):
        page (int | Unset):  Default: 1.
        page_size (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorSchema | TaskListSchema]
    """

    kwargs = _get_kwargs(
        status=status,
        task_type=task_type,
        namespace=namespace,
        id=id,
        name=name,
        enqueued_from=enqueued_from,
        enqueued_to=enqueued_to,
        page=page,
        page_size=page_size,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    status: None | str | Unset = UNSET,
    task_type: None | str | Unset = UNSET,
    namespace: None | str | Unset = UNSET,
    id: None | str | Unset = UNSET,
    name: None | str | Unset = UNSET,
    enqueued_from: datetime.datetime | None | Unset = UNSET,
    enqueued_to: datetime.datetime | None | Unset = UNSET,
    page: int | Unset = 1,
    page_size: int | Unset = 50,
) -> ErrorSchema | TaskListSchema | None:
    """List Tasks

     List background tasks (global administrator, or ``namespace:write`` when ``namespace`` is set).

    Filtering and ``total`` cover the newest 500 jobs per queue and state.

    Args:
        status (None | str | Unset):
        task_type (None | str | Unset):
        namespace (None | str | Unset):
        id (None | str | Unset):
        name (None | str | Unset): Case-insensitive substring match on the task display name
        enqueued_from (datetime.datetime | None | Unset):
        enqueued_to (datetime.datetime | None | Unset):
        page (int | Unset):  Default: 1.
        page_size (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorSchema | TaskListSchema
    """

    return (
        await asyncio_detailed(
            client=client,
            status=status,
            task_type=task_type,
            namespace=namespace,
            id=id,
            name=name,
            enqueued_from=enqueued_from,
            enqueued_to=enqueued_to,
            page=page,
            page_size=page_size,
        )
    ).parsed
