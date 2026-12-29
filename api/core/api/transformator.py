from ninja import Query, Router

from ..managers.audit import AuditManager
from ..managers.auth import AuthManager
from ..managers.namespace import NamespaceManager
from ..managers.transformator import TransformatorManager
from ..operation_ids import (
    CREATE_TRANSFORMATOR,
    DELETE_TRANSFORMATOR,
    GET_TRANSFORMATOR,
    LIST_TRANSFORMATORS,
    REPLACE_TRANSFORMATOR,
    TEST_TRANSFORMATOR,
)
from ..schemas import ErrorSchema, TransformatorSchema, TransformatorsListSchema, TransformatorTestResultSchema
from ..schemas.requests import TransformatorPayload, TransformatorTestPayload, TransformatorUpdatePayload

router = Router()


def _manager(request, namespace: str, name: str = "") -> TransformatorManager:
    auth = AuthManager.from_request(request)
    ns = NamespaceManager(namespace, auth=auth).get_or_raise()
    AuditManager.bind(request, auth, namespace=ns)
    return TransformatorManager(ns, name, auth=auth)


@router.get(
    "/ns/{namespace}/~transformator/",
    response={200: TransformatorsListSchema, 404: ErrorSchema},
    tags=["Transformator"],
    operation_id=LIST_TRANSFORMATORS,
)
def list_transformators(
    request,
    namespace: str,
    limit: int = Query(100, ge=1),
    offset: int = Query(0, ge=0),
):
    """List the transformators of the namespace that the caller can read."""
    return _manager(request, namespace).list_readable(limit=limit, offset=offset)


@router.get(
    "/ns/{namespace}/~transformator/{name}",
    response={200: TransformatorSchema, 404: ErrorSchema},
    tags=["Transformator"],
    operation_id=GET_TRANSFORMATOR,
)
def get_transformator(request, namespace: str, name: str):
    """Get a transformator with its code."""
    return _manager(request, namespace, name).get()


@router.post(
    "/ns/{namespace}/~transformator/{name}",
    response={201: TransformatorSchema, 404: ErrorSchema, 409: ErrorSchema, 422: ErrorSchema},
    tags=["Transformator"],
    operation_id=CREATE_TRANSFORMATOR,
)
def create_transformator(request, namespace: str, name: str, payload: TransformatorPayload):
    """Create a transformator. A `global` one takes effect on every resolve immediately."""
    return 201, _manager(request, namespace, name).create(**payload.dict())


@router.put(
    "/ns/{namespace}/~transformator/{name}",
    response={200: TransformatorSchema, 404: ErrorSchema, 422: ErrorSchema},
    tags=["Transformator"],
    operation_id=REPLACE_TRANSFORMATOR,
)
def replace_transformator(request, namespace: str, name: str, payload: TransformatorUpdatePayload):
    """Replace a transformator's code and, when given, its type and description."""
    return _manager(request, namespace, name).replace(**payload.dict())


@router.delete(
    "/ns/{namespace}/~transformator/{name}",
    response={204: None, 404: ErrorSchema},
    tags=["Transformator"],
    operation_id=DELETE_TRANSFORMATOR,
)
def delete_transformator(request, namespace: str, name: str):
    """Delete a transformator. Configs that still list it stop resolving."""
    _manager(request, namespace, name).delete()
    return 204, None


@router.post(
    "/ns/{namespace}/~transformator/{name}/~test/",
    response={200: TransformatorTestResultSchema, 404: ErrorSchema, 422: ErrorSchema, 503: ErrorSchema},
    tags=["Transformator"],
    operation_id=TEST_TRANSFORMATOR,
)
def test_transformator(request, namespace: str, name: str, payload: TransformatorTestPayload):
    """Run unsaved code on dummy data. Used by the web UI; `name` need not exist yet."""
    return _manager(request, namespace, name).test(**payload.dict())
