"""Transformators: CRUD, permissions, validation, resolve behaviour and cache invalidation.

Resolve tests run the real WASI guest and are skipped when the runtime is not installed.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

from django.conf import settings
from django.core.cache import caches
from django.test import Client, TestCase, override_settings
from redis.exceptions import ConnectionError as RedisConnectionError
from ruamel.yaml import YAML

from core.managers.resolving import ResolvePipelineManager
from core.managers.tree import TreeManager
from core.models import AuditEvent, Namespace, Transformator
from core.tests.namespace_helpers import create_test_namespace

_HAS_RUNTIME = Path(settings.OCMO_SANDBOX_DIR, "python.wasm").is_file()

_SET_UTF8 = "config['encoding'] = 'UTF-8'\nreturn config\n"


@override_settings(OCMO_AUDIT_MODE="all")
class _TransformatorTestCase(TestCase):
    def setUp(self):
        caches["resolve"].clear()
        self.client = Client()
        self.ns = create_test_namespace("transform-test")
        self.ns.transformators_enabled = True
        self.ns.save(update_fields=["transformators_enabled"])

    def _url(self, suffix: str) -> str:
        return f"/api/v1/ns/{self.ns.name}/{suffix}"

    def _send(self, method: str, name: str, **payload):
        return getattr(self.client, method)(
            self._url(f"~transformator/{name}"), data=json.dumps(payload), content_type="application/json"
        )

    def _add(self, name: str, code: str, type: str = "simple", description: str = ""):
        response = self._send("post", name, code=code, type=type, description=description)
        self.assertEqual(response.status_code, 201, response.content)
        return response.json()

    def _replace(self, name: str, code: str, type: str = "simple"):
        response = self._send("put", name, code=code, type=type)
        self.assertEqual(response.status_code, 200, response.content)
        return response.json()

    def _config(self, path: str, body: str, *, ns: Namespace | None = None):
        ns = ns or self.ns
        response = self.client.post(
            f"/api/v1/ns/{ns.name}/~config/~create/{path}", data=body.encode(), content_type="application/yaml"
        )
        self.assertEqual(response.status_code, 201, response.content)

    def _resolve(self, path: str, *, ns: Namespace | None = None, **params):
        params.setdefault("cast", "json")
        return self.client.get(f"/api/v1/ns/{(ns or self.ns).name}/~resolve/{path}", params)

    def _download(self, item: dict):
        parts = urlsplit(item["url"])
        response = self.client.get(f"{parts.path}?{parts.query}")
        self.assertEqual(response.status_code, 200)
        return json.loads(b"".join(response.streaming_content) if response.streaming else response.content)

    def _data(self, path: str, **params):
        response = self._resolve(path, **params)
        self.assertEqual(response.status_code, 200, response.content)
        return self._download(response.json()["items"][0])


class TransformatorApiTests(_TransformatorTestCase):
    def test_disabled_namespace_hides_api(self):
        self.ns.transformators_enabled = False
        self.ns.save(update_fields=["transformators_enabled"])
        response = self.client.get(self._url("~transformator/"))
        self.assertEqual(response.status_code, 404, response.content)

    def test_disabled_namespace_rejects_resolve_with_declared_transformator(self):
        self._add("fix", _SET_UTF8)
        self._config("app/cfg", "_ocmo:\n  transformators: [fix]\nk: 1\n")
        self.ns.transformators_enabled = False
        self.ns.save(update_fields=["transformators_enabled"])
        response = self._resolve("app/cfg")
        self.assertEqual(response.status_code, 422, response.content)

    def test_disabled_namespace_does_not_reuse_transformed_resolve_cache(self):
        from django.core.cache import caches

        caches["resolve"].clear()
        self._add("fix", _SET_UTF8)
        self._config("app/cfg", "_ocmo:\n  transformators: [fix]\nencoding: utf8\n")
        self.assertEqual(self._data("app/cfg"), {"encoding": "UTF-8"})
        self.assertEqual(self._resolve("app/cfg").headers.get("X-Ocmo-Resolve-Cache"), "hit")
        self.ns.transformators_enabled = False
        self.ns.save(update_fields=["transformators_enabled"])
        response = self._resolve("app/cfg")
        self.assertEqual(response.status_code, 422, response.content)
        self.assertIn(b"not enabled", response.content)

    def test_crud_bumps_revisions(self):
        created = self._add("fix", _SET_UTF8, description="Normalize encoding")
        self.assertEqual((created["type"], created["revision"]), ("simple", 1))

        replaced = self._replace("fix", "return config", type="global")
        self.assertEqual((replaced["type"], replaced["revision"]), ("global", 2))

        listed = self.client.get(self._url("~transformator/")).json()
        self.assertEqual(listed["count"], 1)
        self.assertNotIn("code", listed["transformators"][0])
        self.assertEqual(self.client.get(self._url("~transformator/fix")).json()["code"], "return config")

        self.assertEqual(self.client.delete(self._url("~transformator/fix")).status_code, 204)
        self.assertEqual(self.client.get(self._url("~transformator/fix")).status_code, 404)
        self.ns.refresh_from_db()
        self.assertEqual(self.ns.transformators_revision, 3)

    def test_replace_keeps_omitted_type_and_description(self):
        self._add("fix", "return config", type="global", description="keep me")
        updated = self._send("put", "fix", code="return dict(config)").json()
        self.assertEqual((updated["type"], updated["description"]), ("global", "keep me"))

    def test_conflict_and_missing(self):
        self._add("fix", "return config")
        self.assertEqual(self._send("post", "fix", code="return config").status_code, 409)
        self.assertEqual(self._send("put", "nope", code="return config").status_code, 404)
        self.assertEqual(self.client.delete(self._url("~transformator/nope")).status_code, 404)

    def test_invalid_name_type_and_body(self):
        self.assertEqual(self._send("post", "_reserved", code="return config").status_code, 422)
        self.assertEqual(self._send("post", "x", code="return config", type="other").status_code, 422)
        for body in (
            "import subprocess\nreturn config",
            "import urllib.request\nreturn config",
            "return config.__class__",
            "open('/etc/passwd')\nreturn config",
            "config['a'] = 1",
            "class A: pass\nreturn config",
            "return (",
            "return '" + "x" * 65536 + "'",
        ):
            with self.subTest(body=body[:40]):
                self.assertEqual(self._send("post", "x", code=body).status_code, 422)
        self.assertFalse(Transformator.objects.exists())

    def test_validation_error_reports_line(self):
        response = self._send("post", "x", code="value = 1\nimport socket\nreturn config")
        self.assertIn("Line 2", json.dumps(response.json()))

    def test_namespace_save_keeps_revision(self):
        stale = Namespace.objects.get(pk=self.ns.pk)
        self._add("fix", "return config")
        stale.description = "changed"
        stale.save()
        stale.refresh_from_db()
        self.assertEqual((stale.description, stale.transformators_revision), ("changed", 1))

    def test_permissions_by_name(self):
        self._add("team-fix", "return config")
        self._add("other", "return config")
        TreeManager(self.ns, "_permissions", auth=None).update_item(
            "policies:\n"
            "  - effect: Allow\n"
            "    actors: [{kind: User, claims: {email: '*'}}]\n"
            "    actions: ['transformator:read']\n"
            "    resources: ['team-*']\n"
        )
        listed = self.client.get(self._url("~transformator/")).json()
        self.assertEqual([t["name"] for t in listed["transformators"]], ["team-fix"])
        self.assertEqual(self.client.get(self._url("~transformator/team-fix")).status_code, 200)
        self.assertEqual(self.client.get(self._url("~transformator/other")).status_code, 403)
        self.assertEqual(self._send("post", "team-new", code="return config").status_code, 403)
        self.assertEqual(self._send("put", "team-fix", code="return config").status_code, 403)
        self.assertEqual(self.client.delete(self._url("~transformator/team-fix")).status_code, 403)

    def test_operations_are_audited(self):
        self._add("fix", "return config")
        self._replace("fix", "return config")
        self.client.get(self._url("~transformator/"))
        self.client.delete(self._url("~transformator/fix"))
        operations = set(AuditEvent.objects.filter(object_type="transformator").values_list("operation", flat=True))
        self.assertEqual(
            operations,
            {"Create transformator", "Update transformator", "List transformators", "Delete transformator"},
        )

    def test_metadata_limit_and_duplicates(self):
        for body in (
            "_ocmo:\n  transformators: [a, b, c, d]\nk: 1\n",
            "_ocmo:\n  transformators: [a, a]\nk: 1\n",
            "_ocmo:\n  transformators: ['bad name']\nk: 1\n",
        ):
            response = self.client.post(
                self._url("~config/~create/bad"), data=body.encode(), content_type="application/yaml"
            )
            self.assertEqual(response.status_code, 422, response.content)


@unittest.skipUnless(_HAS_RUNTIME, "WASI runtime not installed")
class TransformatorTestRunTests(_TransformatorTestCase):
    def _test(self, code: str, config: str = "name: api\n", context: str = "", name: str = "draft"):
        return self.client.post(
            self._url(f"~transformator/{name}/~test/"),
            data=json.dumps({"code": code, "config": config, "context": context}),
            content_type="application/json",
        )

    def test_returns_result_and_output_without_saving(self):
        response = self._test("print('seen', config['name'])\nconfig['name'] = 'API'\nreturn config")

        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(
            response.json(),
            {
                "ok": True,
                "result": "name: API\n",
                "error": None,
                "line": None,
                "output": "seen api\n",
                "output_truncated": False,
            },
        )
        self.assertFalse(Transformator.objects.exists())
        self.ns.refresh_from_db()
        self.assertEqual(self.ns.transformators_revision, 0)
        event = AuditEvent.objects.get(object_type="transformator")
        self.assertEqual((event.operation, event.object_id), ("Test transformator", "draft"))

    def test_context_is_shaped_like_a_resolve(self):
        response = self._test(
            "return {'context': context, 'config': config}",
            "_ocmo:\n  cast: {format: json}\nk: 1\n",
            "config:\n  path: apps/api/prod\n  tag: stable\nparameters:\n  env: prod\n",
        )

        result = YAML(typ="safe").load(response.json()["result"])
        self.assertEqual(result["config"], {"k": 1})
        context = result["context"]
        self.assertEqual(context["namespace"], self.ns.name)
        self.assertEqual(context["config"], {"path": "apps/api/prod", "name": "prod", "version": 1, "tag": "stable"})
        self.assertEqual(context["parameters"], {"env": "prod"})
        self.assertEqual(context["metadata"]["cast"]["format"], "json")

    def test_failure_is_a_result_with_line_and_output(self):
        response = self._test("print('before')\nraise ValueError('boom')")

        body = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            (body["ok"], body["error"], body["line"], body["output"]), (False, "ValueError: boom", 2, "before\n")
        )

    def test_rejected_code_and_bad_data(self):
        bomb = "a: &a [x, x, x, x, x, x, x, x]\n" + "".join(
            f"{name}: &{name} [{', '.join([f'*{previous}'] * 8)}]\n"
            for previous, name in zip("abcdefgh", "bcdefghi", strict=True)
        )
        for code, config, context, message in (
            ("import subprocess\nreturn config", "a: 1", "", "Line 1"),
            ("return config", "password: hunter2\n  bad: 1", "", "Config is not valid YAML (line 2)"),
            ("return config", "# nothing", "", "Config is empty"),
            ("return config", "a: 1", "namespace: other\n", "Context.namespace"),
            ("return config", "_ocmo: {nope: hunter2}\nk: 1\n", "", "_ocmo"),
            ("return config", bomb, "", "aliases"),
            ("return config", "a: &a [*a]\n", "", "not valid YAML"),
        ):
            with self.subTest(message=message):
                response = self._test(code, config, context)
                self.assertEqual(response.status_code, 422, response.content)
                self.assertIn(message, json.dumps(response.json()))
                self.assertNotIn("hunter2", json.dumps(response.json()))

    def test_needs_write_permission(self):
        TreeManager(self.ns, "_permissions", auth=None).update_item(
            "policies:\n"
            "  - effect: Allow\n"
            "    actors: [{kind: User, claims: {email: '*'}}]\n"
            "    actions: ['transformator:read']\n"
            "    resources: ['**']\n"
        )

        self.assertEqual(self._test("return config").status_code, 403)

    def test_worker_unavailable(self):
        with patch("core.managers.transformator.run_in_sandbox") as task:
            task.using.return_value.side_effect = RedisConnectionError("down")
            self.assertEqual(self._test("return config").status_code, 503)


@unittest.skipUnless(_HAS_RUNTIME, "WASI runtime not installed (ocmo-api sandbox install)")
class TransformatorResolveTests(_TransformatorTestCase):
    def test_simple_runs_only_when_listed(self):
        self._add("fix", _SET_UTF8)
        self._config("app/listed", "_ocmo:\n  transformators: [fix]\nencoding: utf8\n")
        self._config("app/plain", "encoding: utf8\n")

        response = self._resolve("app/listed")
        item = response.json()["items"][0]
        self.assertEqual(self._download(item), {"encoding": "UTF-8"})
        self.assertIn("transformator:fix@1", item["trace"])
        self.assertEqual(self._data("app/plain"), {"encoding": "utf8"})

    def test_using_needs_no_transformator_permission(self):
        self._add("fix", _SET_UTF8)
        self._config("app/cfg", "_ocmo:\n  transformators: [fix]\nencoding: utf8\n")
        TreeManager(self.ns, "_permissions", auth=None).update_item(
            "policies:\n"
            "  - effect: Allow\n"
            "    actors: [{kind: User, claims: {email: '*'}}]\n"
            "    actions: ['config:resolve']\n"
            "    resources: ['**']\n"
        )
        self.assertEqual(self._data("app/cfg"), {"encoding": "UTF-8"})

    def test_order_declared_then_global_by_name(self):
        for name, type_ in (("s2", "simple"), ("s1", "simple"), ("z-global", "global"), ("a-global", "global")):
            self._add(name, f"config['order'].append('{name}')\nreturn config", type=type_)
        self._config("app/cfg", "_ocmo:\n  transformators: [s2, a-global, s1]\norder: []\n")
        self.assertEqual(self._data("app/cfg"), {"order": ["s2", "s1", "a-global", "z-global"]})

    def test_extend_source_is_transformed_before_merge_and_global_once(self):
        self._add("on-base", "config['base_seen'] = sorted(config)\nreturn config")
        self._add("on-child", "config['child_seen'] = sorted(config)\nreturn config")
        self._add("count", "config['globals'] = config.get('globals', 0) + 1\nreturn config", type="global")
        self._config("base/cfg", "_ocmo:\n  transformators: [on-base]\nb: 1\n")
        self._config("app/cfg", "_ocmo:\n  extend:\n    configs: [base/cfg]\n  transformators: [on-child]\nc: 2\n")
        self.assertEqual(
            self._data("app/cfg"),
            {"b": 1, "c": 2, "base_seen": ["b"], "child_seen": ["b", "base_seen", "c"], "globals": 1},
        )

    def test_runs_before_render(self):
        self._add("upper", "config['name'] = config['name'].upper()\nreturn config")
        response = self.client.post(
            self._url("~template/~create/tpl/hello"), data=b"hello {{ name }}", content_type="text/plain"
        )
        self.assertEqual(response.status_code, 201, response.content)
        self._config("app/cfg", "_ocmo:\n  transformators: [upper]\n  render:\n    templates: [tpl/hello]\nname: ops\n")
        rendered = self.client.get(self._url("~resolve/app/cfg"))
        self.assertEqual(rendered.status_code, 200, rendered.content)
        item = rendered.json()["items"][0]
        parts = urlsplit(item["url"])
        downloaded = self.client.get(f"{parts.path}?{parts.query}")
        content = b"".join(downloaded.streaming_content) if downloaded.streaming else downloaded.content
        self.assertEqual(content.decode(), "hello OPS")

    def test_context(self):
        self._add("show", "config['ctx'] = context\nreturn config")
        self._config(
            "app/cfg",
            "_ocmo:\n  transformators: [show]\n  parameters:\n"
            "    env: {type: dynamic, value: dev, description: Environment}\n"
            "k: '{!env}'\n",
        )
        ctx = self._data("app/cfg", param_env="prod")["ctx"]
        self.assertEqual(ctx["namespace"], self.ns.name)
        self.assertEqual(
            (ctx["config"]["path"], ctx["config"]["name"], ctx["config"]["version"]), ("app/cfg", "cfg", 1)
        )
        self.assertEqual(ctx["parameters"], {"env": "prod"})
        self.assertEqual(ctx["metadata"]["transformators"], ["show"])

    def test_yaml_types_survive(self):
        self._add("copy", "return dict(config)", type="global")
        self._config("app/cfg", "day: 2020-01-02\n1: one\nflag: true\nratio: 1.5\nnothing: null\n")
        response = self._resolve("app/cfg", cast="yaml")
        self.assertEqual(response.status_code, 200, response.content)
        parts = urlsplit(response.json()["items"][0]["url"])
        downloaded = self.client.get(f"{parts.path}?{parts.query}")
        content = b"".join(downloaded.streaming_content) if downloaded.streaming else downloaded.content
        self.assertEqual(content.decode(), "day: 2020-01-02\n1: one\nflag: true\nratio: 1.5\nnothing: null\n")

    def test_failure_is_422_and_message_is_not_audited(self):
        self._add("guard", "raise ValueError('bad ' + config['password'])")
        self._config("app/cfg", "_ocmo:\n  transformators: [guard]\npassword: hunter2\n")
        response = self._resolve("app/cfg")
        self.assertEqual(response.status_code, 422, response.content)
        self.assertIn("ValueError: bad hunter2", json.dumps(response.json()))
        events = list(AuditEvent.objects.values())
        self.assertNotIn("hunter2", str(events))
        self.assertIn("Transformator 'guard' failed", str(events))

    def test_unknown_name_is_422(self):
        self._config("app/cfg", "_ocmo:\n  transformators: [missing]\nk: 1\n")
        response = self._resolve("app/cfg")
        self.assertEqual(response.status_code, 422)
        self.assertIn("Unknown transformator 'missing'", json.dumps(response.json()))

    @override_settings(OCMO_SANDBOX_TIMEOUT_SECONDS=1)
    def test_runaway_code_is_422(self):
        self._add("loop", "while True:\n    pass\nreturn config", type="global")
        self._config("app/cfg", "k: 1\n")
        response = self._resolve("app/cfg")
        self.assertEqual(response.status_code, 422, response.content)

    def test_broker_and_runtime_problems_are_503(self):
        self._add("fix", "return config", type="global")
        self._config("app/cfg", "k: 1\n")
        with patch("core.tasks.registry.get_queue", side_effect=RedisConnectionError("down")):
            self.assertEqual(self._resolve("app/cfg").status_code, 503)
        with override_settings(OCMO_SANDBOX_DIR="/nonexistent"):
            self.assertEqual(self._resolve("app/cfg").status_code, 503)

    def test_builtin_configs_skip_global(self):
        self._add("breaker", "raise RuntimeError('frozen')", type="global")
        builtin = ResolvePipelineManager(self.ns, "_permissions", "latest", auth=None).resolve_data_only(chain=[])
        self.assertIn("policies", builtin[0]["data"])
        self._config("app/cfg", "k: 1\n")
        self.assertEqual(self._resolve("app/cfg").status_code, 422)

    def test_global_changes_invalidate_every_cached_resolve(self):
        other = create_test_namespace("transform-other")
        self._config("app/one", "k: 1\n")
        self._config("app/two", "k: 2\n")
        self._config("app/cfg", "k: 3\n", ns=other)

        def statuses(ns=None, paths=("app/one", "app/two"), cast="json"):
            return [self._resolve(p, ns=ns, cast=cast)["X-Ocmo-Resolve-Cache"] for p in paths]

        def warm():
            statuses()
            self.assertEqual(statuses(), ["hit", "hit"])

        statuses(other, ("app/cfg",))
        changes = (
            ("create", lambda: self._add("g", "config['g'] = 1\nreturn config", type="global"), 1),
            ("update", lambda: self._replace("g", "config['g'] = 2\nreturn config", type="global"), 2),
            ("to simple", lambda: self._replace("g", "return config"), None),
            ("to global", lambda: self._replace("g", "config['g'] = 3\nreturn config", type="global"), 3),
            ("delete", lambda: self.client.delete(self._url("~transformator/g")), None),
        )
        warm()
        for label, change, expected in changes:
            with self.subTest(label):
                change()
                # Neither cache layer may answer: not the artifact one, nor the cast-independent one.
                self.assertEqual(statuses(cast="yaml"), ["miss", "miss"])
                self.assertEqual(statuses(), ["cast", "cast"])
                self.assertEqual(self._data("app/one").get("g"), expected)
                self.assertEqual(statuses(other, ("app/cfg",)), ["hit"])
                warm()

    def test_folder_resolve(self):
        self._add("mark", "config['path'] = context['config']['path']\nreturn config", type="global")
        self._config("app/one", "k: 1\n")
        self._config("app/two", "k: 2\n")
        items = self._resolve("app").json()["items"]
        self.assertEqual(sorted(self._download(i)["path"] for i in items), ["app/one", "app/two"])
