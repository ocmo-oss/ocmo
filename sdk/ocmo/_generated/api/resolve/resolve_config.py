from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.resolve_response_schema import ResolveResponseSchema
from ...types import UNSET, Response, Unset


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    version: str | Unset = "latest",
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    mark_stable: bool | Unset = False,
    ignore_configs_with_missing_tags: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["version"] = version

    json_cast: None | str | Unset
    if isinstance(cast, Unset):
        json_cast = UNSET
    else:
        json_cast = cast
    params["cast"] = json_cast

    params["trace_only"] = trace_only

    params["mark-stable"] = mark_stable

    params["ignore-configs-with-missing-tags"] = ignore_configs_with_missing_tags

    params["no-creds"] = no_creds

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/api/v1/ns/{namespace}/~resolve/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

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
    version: str | Unset = "latest",
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    mark_stable: bool | Unset = False,
    ignore_configs_with_missing_tags: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> Response[ResolveResponseSchema]:
    """Resolve Config

     Resolve a Config (or every Config under a folder path) through the
    parameters → extend → render → cast pipeline.

    When ``mark-stable=true``, advance the reserved ``stable`` tag on resolved
    Config root(s) to the version that was just resolved (Configs only).

    When ``ignore-configs-with-missing-tags=true`` and ``path`` is a folder,
    skip Configs that do not have the requested ``version`` tag or number
    instead of failing the whole folder resolve.

    When ``no-creds=true``, secret parameters are replaced with the dummy
    value ``<secret-value-placeholder>`` without fetching or decrypting secrets
    (``secret:resolve`` is not required).

    When authenticated as a Resolver, ``path`` is relative to the resolver's
    scope. Use ``'.'`` to resolve the scope root folder.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        mark_stable (bool | Unset):  Default: False.
        ignore_configs_with_missing_tags (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ResolveResponseSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        version=version,
        cast=cast,
        trace_only=trace_only,
        mark_stable=mark_stable,
        ignore_configs_with_missing_tags=ignore_configs_with_missing_tags,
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
    version: str | Unset = "latest",
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    mark_stable: bool | Unset = False,
    ignore_configs_with_missing_tags: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> ResolveResponseSchema | None:
    """Resolve Config

     Resolve a Config (or every Config under a folder path) through the
    parameters → extend → render → cast pipeline.

    When ``mark-stable=true``, advance the reserved ``stable`` tag on resolved
    Config root(s) to the version that was just resolved (Configs only).

    When ``ignore-configs-with-missing-tags=true`` and ``path`` is a folder,
    skip Configs that do not have the requested ``version`` tag or number
    instead of failing the whole folder resolve.

    When ``no-creds=true``, secret parameters are replaced with the dummy
    value ``<secret-value-placeholder>`` without fetching or decrypting secrets
    (``secret:resolve`` is not required).

    When authenticated as a Resolver, ``path`` is relative to the resolver's
    scope. Use ``'.'`` to resolve the scope root folder.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        mark_stable (bool | Unset):  Default: False.
        ignore_configs_with_missing_tags (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.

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
        version=version,
        cast=cast,
        trace_only=trace_only,
        mark_stable=mark_stable,
        ignore_configs_with_missing_tags=ignore_configs_with_missing_tags,
        no_creds=no_creds,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    version: str | Unset = "latest",
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    mark_stable: bool | Unset = False,
    ignore_configs_with_missing_tags: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> Response[ResolveResponseSchema]:
    """Resolve Config

     Resolve a Config (or every Config under a folder path) through the
    parameters → extend → render → cast pipeline.

    When ``mark-stable=true``, advance the reserved ``stable`` tag on resolved
    Config root(s) to the version that was just resolved (Configs only).

    When ``ignore-configs-with-missing-tags=true`` and ``path`` is a folder,
    skip Configs that do not have the requested ``version`` tag or number
    instead of failing the whole folder resolve.

    When ``no-creds=true``, secret parameters are replaced with the dummy
    value ``<secret-value-placeholder>`` without fetching or decrypting secrets
    (``secret:resolve`` is not required).

    When authenticated as a Resolver, ``path`` is relative to the resolver's
    scope. Use ``'.'`` to resolve the scope root folder.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        mark_stable (bool | Unset):  Default: False.
        ignore_configs_with_missing_tags (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ResolveResponseSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        version=version,
        cast=cast,
        trace_only=trace_only,
        mark_stable=mark_stable,
        ignore_configs_with_missing_tags=ignore_configs_with_missing_tags,
        no_creds=no_creds,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    version: str | Unset = "latest",
    cast: None | str | Unset = UNSET,
    trace_only: bool | Unset = False,
    mark_stable: bool | Unset = False,
    ignore_configs_with_missing_tags: bool | Unset = False,
    no_creds: bool | Unset = False,
) -> ResolveResponseSchema | None:
    """Resolve Config

     Resolve a Config (or every Config under a folder path) through the
    parameters → extend → render → cast pipeline.

    When ``mark-stable=true``, advance the reserved ``stable`` tag on resolved
    Config root(s) to the version that was just resolved (Configs only).

    When ``ignore-configs-with-missing-tags=true`` and ``path`` is a folder,
    skip Configs that do not have the requested ``version`` tag or number
    instead of failing the whole folder resolve.

    When ``no-creds=true``, secret parameters are replaced with the dummy
    value ``<secret-value-placeholder>`` without fetching or decrypting secrets
    (``secret:resolve`` is not required).

    When authenticated as a Resolver, ``path`` is relative to the resolver's
    scope. Use ``'.'`` to resolve the scope root folder.

    Args:
        namespace (str):
        path (str):
        version (str | Unset):  Default: 'latest'.
        cast (None | str | Unset):
        trace_only (bool | Unset):  Default: False.
        mark_stable (bool | Unset):  Default: False.
        ignore_configs_with_missing_tags (bool | Unset):  Default: False.
        no_creds (bool | Unset):  Default: False.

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
            version=version,
            cast=cast,
            trace_only=trace_only,
            mark_stable=mark_stable,
            ignore_configs_with_missing_tags=ignore_configs_with_missing_tags,
            no_creds=no_creds,
        )
    ).parsed
