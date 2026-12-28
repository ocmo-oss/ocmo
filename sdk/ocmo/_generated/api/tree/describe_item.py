from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.config_schema import ConfigSchema
from ...models.describe_payload import DescribePayload
from ...models.error_schema import ErrorSchema
from ...models.folder_schema import FolderSchema
from ...models.resolver_schema import ResolverSchema
from ...models.secret_schema import SecretSchema
from ...models.template_schema import TemplateSchema
from ...types import Response


def _get_kwargs(
    namespace: str,
    path: str,
    *,
    body: DescribePayload,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/v1/ns/{namespace}/~describe/{path}".format(
            namespace=quote(str(namespace), safe=""),
            path=quote(str(path), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema | None:
    if response.status_code == 200:

        def _parse_response_200(
            data: object,
        ) -> ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_0 = ConfigSchema.from_dict(data)

                return response_200_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_1 = TemplateSchema.from_dict(data)

                return response_200_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_2 = SecretSchema.from_dict(data)

                return response_200_type_2
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_3 = ResolverSchema.from_dict(data)

                return response_200_type_3
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            response_200_type_4 = FolderSchema.from_dict(data)

            return response_200_type_4

        response_200 = _parse_response_200(response.json())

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
) -> Response[ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema]:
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
    body: DescribePayload,
) -> Response[ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema]:
    """Describe Item

     Set the Markdown description of any tree item without creating a new version.

    Args:
        namespace (str):
        path (str):
        body (DescribePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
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
    body: DescribePayload,
) -> ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema | None:
    """Describe Item

     Set the Markdown description of any tree item without creating a new version.

    Args:
        namespace (str):
        path (str):
        body (DescribePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema
    """

    return sync_detailed(
        namespace=namespace,
        path=path,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: DescribePayload,
) -> Response[ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema]:
    """Describe Item

     Set the Markdown description of any tree item without creating a new version.

    Args:
        namespace (str):
        path (str):
        body (DescribePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema]
    """

    kwargs = _get_kwargs(
        namespace=namespace,
        path=path,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    namespace: str,
    path: str,
    *,
    client: AuthenticatedClient,
    body: DescribePayload,
) -> ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema | None:
    """Describe Item

     Set the Markdown description of any tree item without creating a new version.

    Args:
        namespace (str):
        path (str):
        body (DescribePayload):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ConfigSchema | FolderSchema | ResolverSchema | SecretSchema | TemplateSchema | ErrorSchema
    """

    return (
        await asyncio_detailed(
            namespace=namespace,
            path=path,
            client=client,
            body=body,
        )
    ).parsed
