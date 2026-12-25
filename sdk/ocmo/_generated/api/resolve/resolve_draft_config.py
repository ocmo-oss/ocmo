from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.resolve_response_schema import ResolveResponseSchema
from ...types import UNSET, File, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    body: str | File | Unset = UNSET,
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    json_cast: None | str | Unset
    if isinstance(cast, Unset):
        json_cast = UNSET
    else:
        json_cast = cast
    params["cast"] = json_cast

    params["trace_only"] = trace_only

    params["no-creds"] = no_creds

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~resolve-draft/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    if isinstance(body, str):
        _kwargs["json"] = body

        headers["Content-Type"] = "application/json"
    if isinstance(body, File):
        _kwargs["content"] = body.payload
        headers["Content-Type"] = "application/octet-stream"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> ResolveResponseSchema | None:
    if response.status_code == 200:
        response_200 = ResolveResponseSchema.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ResolveResponseSchema]:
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
    body: str | File | Unset = UNSET,
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> Response[ResolveResponseSchema]:
    """Resolve Draft Config

     Resolve unsaved draft YAML at the given path without persisting it.

    The full parameters → extend → render → cast pipeline runs against the
    submitted content. ``config:resolve`` is required on the path and all
    transitive participants. Results are returned as download URLs (same
    shape as ``GET /~resolve/{path}``). Response items use ``version=0``.

    Args:
        namespace (str):
        path (str):
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.
        body (str): Config YAML document.
        body (File):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ResolveResponseSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
        cast=cast,
        trace_only=trace_only,
        no_creds=no_creds,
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
    body: str | File | Unset = UNSET,
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> ResolveResponseSchema | None:
    """Resolve Draft Config

     Resolve unsaved draft YAML at the given path without persisting it.

    The full parameters → extend → render → cast pipeline runs against the
    submitted content. ``config:resolve`` is required on the path and all
    transitive participants. Results are returned as download URLs (same
    shape as ``GET /~resolve/{path}``). Response items use ``version=0``.

    Args:
        namespace (str):
        path (str):
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.
        body (str): Config YAML document.
        body (File):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ResolveResponseSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        body=body,
        cast=cast,
        trace_only=trace_only,
        no_creds=no_creds,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: str | File | Unset = UNSET,
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> Response[ResolveResponseSchema]:
    """Resolve Draft Config

     Resolve unsaved draft YAML at the given path without persisting it.

    The full parameters → extend → render → cast pipeline runs against the
    submitted content. ``config:resolve`` is required on the path and all
    transitive participants. Results are returned as download URLs (same
    shape as ``GET /~resolve/{path}``). Response items use ``version=0``.

    Args:
        namespace (str):
        path (str):
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.
        body (str): Config YAML document.
        body (File):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ResolveResponseSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
        cast=cast,
        trace_only=trace_only,
        no_creds=no_creds,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: str | File | Unset = UNSET,
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> ResolveResponseSchema | None:
    """Resolve Draft Config

     Resolve unsaved draft YAML at the given path without persisting it.

    The full parameters → extend → render → cast pipeline runs against the
    submitted content. ``config:resolve`` is required on the path and all
    transitive participants. Results are returned as download URLs (same
    shape as ``GET /~resolve/{path}``). Response items use ``version=0``.

    Args:
        namespace (str):
        path (str):
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.
        body (str): Config YAML document.
        body (File):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ResolveResponseSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            body=body,
            cast=cast,
            trace_only=trace_only,
            no_creds=no_creds,
        )
    ).parsed
