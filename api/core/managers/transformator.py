from __future__ import annotations

from typing import Any

from django.conf import settings
from django.db import transaction
from django.db.models import F, Q
from django.db.utils import IntegrityError
from redis.exceptions import RedisError
from rq.exceptions import NoSuchJobError

from ..constants.audit_operations import (
    OP_CREATE_TRANSFORMATOR,
    OP_DELETE_TRANSFORMATOR,
    OP_LIST_TRANSFORMATORS,
    OP_READ_TRANSFORMATOR,
    OP_TEST_TRANSFORMATOR,
    OP_UPDATE_TRANSFORMATOR,
)
from ..decorators import PermCheck, audit, require_permissions
from ..exceptions import (
    CannotCast,
    SandboxError,
    TaskError,
    TransformatorAlreadyExists,
    TransformatorFailed,
    TransformatorNotEnabled,
    TransformatorUnavailable,
)
from ..models import Namespace, Transformator
from ..tasks import run_in_sandbox
from ..tasks.sandbox.guest import codec
from ..utils.transformator_test_input import build_test_input
from ..utils.transformator_validation import validate_transformator_body
from .auth import AuthManager
from .cast import CastManager


class TransformatorManager:
    """CRUD for the transformators of a namespace."""

    def __init__(self, namespace, name: str = "", *, auth):
        self.namespace = namespace
        self.name = name
        self.auth = auth

    def _feature_enabled(self) -> bool:
        return bool(self.namespace.transformators_enabled)

    def _require_feature(self) -> None:
        if not self._feature_enabled():
            raise TransformatorNotEnabled("Transformators are not enabled for this namespace")

    @audit("transformator", object_id_attr=lambda self: "*", operation=OP_LIST_TRANSFORMATORS)
    def list_readable(self, *, limit: int = 100, offset: int = 0) -> dict:
        """Return the transformators the caller may read."""
        self._require_feature()
        items = list(Transformator.objects.filter(namespace=self.namespace).defer("code"))
        if self.auth is not None:
            permissions = self.auth.permissions(self.namespace)
            items = [item for item in items if permissions.check_tree("transformator:read", item.name)]
        return {"transformators": items[offset : offset + limit], "count": len(items)}

    @audit("transformator", object_id_attr="name", operation=OP_READ_TRANSFORMATOR)
    @require_permissions(PermCheck("transformator:read", resource=lambda self: self.name))
    def get(self) -> Transformator:
        self._require_feature()
        return self._get_or_raise()

    @audit("transformator", object_id_attr="name", operation=OP_CREATE_TRANSFORMATOR)
    @require_permissions(PermCheck("transformator:write", resource=lambda self: self.name))
    def create(self, *, type: str, description: str, code: str) -> Transformator:
        self._require_feature()
        item = Transformator(
            namespace=self.namespace,
            name=self.name,
            type=type,
            description=description,
            code=code,
            updated_by=AuthManager.resolve_actor_identity(self.auth),
        )
        item.full_clean(validate_unique=False, validate_constraints=False)
        validate_transformator_body(code)
        with transaction.atomic():
            try:
                with transaction.atomic():
                    item.save()
            except IntegrityError:
                raise TransformatorAlreadyExists(f"Transformator '{self.name}' already exists") from None
            self._bump_revision()
        return item

    @audit("transformator", object_id_attr="name", operation=OP_UPDATE_TRANSFORMATOR)
    @require_permissions(PermCheck("transformator:write", resource=lambda self: self.name))
    def replace(self, *, type: str | None, description: str | None, code: str) -> Transformator:
        self._require_feature()
        validate_transformator_body(code)
        with transaction.atomic():
            item = self._get_or_raise(for_update=True)
            item.type = type or item.type
            item.description = item.description if description is None else description
            item.code = code
            item.revision += 1
            item.updated_by = AuthManager.resolve_actor_identity(self.auth)
            item.full_clean(validate_unique=False, validate_constraints=False)
            item.save()
            self._bump_revision()
        return item

    @audit("transformator", object_id_attr="name", operation=OP_DELETE_TRANSFORMATOR)
    @require_permissions(PermCheck("transformator:delete", resource=lambda self: self.name))
    def delete(self) -> None:
        self._require_feature()
        with transaction.atomic():
            self._get_or_raise(for_update=True).delete()
            self._bump_revision()

    @audit("transformator", object_id_attr="name", operation=OP_TEST_TRANSFORMATOR)
    @require_permissions(PermCheck("transformator:write", resource=lambda self: self.name))
    def test(self, *, code: str, config: str, context: str) -> dict:
        """Run unsaved ``code`` on dummy data. Nothing is stored and no other transformator runs."""
        self._require_feature()
        validate_transformator_body(code)
        item, run_context, config_path = build_test_input(self.namespace.name, config, context)
        response = self._run_in_worker(
            [(self.name, code)], [item], run_context, capture_output=True, config_path=config_path
        )
        result = {
            "ok": response["ok"],
            "output": response.get("output", ""),
            "output_truncated": response.get("output_truncated", False),
        }
        if not response["ok"]:
            return result | {"error": response["error"], "line": response.get("line")}
        try:
            text = CastManager("yaml", {}, source_label=self.name).cast(codec.decode(response["items"][0]))
        except CannotCast as exc:
            return result | {"ok": False, "error": str(exc)}
        return result | {"result": text}

    def apply(self, data: list[Any], *, declared: list[str], include_global: bool, context: dict) -> tuple[list, list]:
        """Run the transformators of one config over its outputs, during a resolve.

        Listing a name is enough to use it: no ``transformator:*`` permission is checked.
        ``declared`` simple ones run first, in order, then global ones by name. Returns the
        transformed ``data`` and the ``(name, revision)`` pairs that ran.
        """
        if not self._feature_enabled():
            if declared:
                config_path = context["config"]["path"]
                raise TransformatorFailed(
                    "Transformators are not enabled for this namespace",
                    f"Config '{config_path}' lists transformators in _ocmo.transformators",
                )
            return data, []

        config_path = context["config"]["path"]
        wanted = Q(name__in=declared)
        if include_global:
            wanted |= Q(type=Transformator.Type.GLOBAL)
        found = {t.name: t for t in Transformator.objects.filter(wanted, namespace=self.namespace)}

        missing = [name for name in declared if name not in found]
        if missing:
            raise TransformatorFailed(f"Unknown transformator '{missing[0]}' listed in config '{config_path}'")
        # A global one listed by name still runs only once, in the global step.
        steps = [found[name] for name in declared if found[name].type == Transformator.Type.SIMPLE]
        if include_global:
            steps += sorted((t for t in found.values() if t.type == Transformator.Type.GLOBAL), key=lambda t: t.name)
        if not steps or not data:
            return data, []

        try:
            items = [codec.encode(value) for value in data]
            encoded_context = codec.encode(context)
        except TypeError as exc:
            raise TransformatorFailed(f"Cannot transform config '{config_path}'", str(exc)) from exc

        response = self._run_in_worker(
            [(t.name, t.code) for t in steps], items, encoded_context, config_path=config_path
        )
        if not response["ok"]:
            name = response.get("function")
            summary = f"Transformator '{name}' failed" if name else "Transformators failed"
            line = response.get("line")
            detail = f"{response['error']} (line {line})" if line else response["error"]
            raise TransformatorFailed(f"{summary} on config '{config_path}'", detail)
        return [codec.decode(item) for item in response["items"]], [(t.name, t.revision) for t in steps]

    def _run_in_worker(
        self,
        functions: list,
        items: list,
        context: dict,
        *,
        capture_output: bool = False,
        config_path: str,
    ) -> dict:
        wait = settings.OCMO_TRANSFORMATOR_WAIT_SECONDS
        job_meta = {
            "ocmo_namespace": self.namespace.name,
            "ocmo_config_path": config_path,
            "ocmo_transformators": [name for name, _body in functions],
        }
        try:
            # The queue TTL drops a job nobody waits for any more.
            handle = run_in_sandbox.using(queue_ttl=wait + 1, job_meta=job_meta)(
                functions, items, context, capture_output=capture_output
            )
            return handle.wait(timeout=wait)
        except (RedisError, NoSuchJobError, TaskError, SandboxError) as exc:
            # Job errors can echo config data, so the cause is not passed on.
            raise TransformatorUnavailable(
                "Transformators cannot run right now: the sandbox worker is unavailable or busy"
            ) from exc

    def _get_or_raise(self, *, for_update: bool = False) -> Transformator:
        queryset = Transformator.objects.filter(namespace=self.namespace, name=self.name)
        if for_update:
            queryset = queryset.select_for_update()
        item = queryset.first()
        if item is None:
            raise Transformator.DoesNotExist(f"Transformator '{self.name}' not found")
        return item

    def _bump_revision(self) -> None:
        """Invalidate every cached resolve of the namespace, in the writing transaction."""
        rows = Namespace.objects.filter(pk=self.namespace.pk)
        rows.update(transformators_revision=F("transformators_revision") + 1)
        self.namespace.transformators_revision = rows.values_list("transformators_revision", flat=True).get()
