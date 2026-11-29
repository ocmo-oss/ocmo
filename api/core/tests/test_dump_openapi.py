"""Tests for offline OpenAPI export."""

import json
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import SimpleTestCase

from core.constants.webhook_events import WEBHOOK_EVENTS


class DumpOpenAPICommandTests(SimpleTestCase):
    def test_dump_openapi_writes_schema_to_stdout(self):
        out = StringIO()
        call_command("dump_openapi", stdout=out)
        schema = json.loads(out.getvalue())
        self.assertEqual(schema["openapi"], "3.1.0")
        self.assertIn("paths", schema)
        self.assertTrue(schema["paths"])

    def test_dump_openapi_writes_schema_to_file(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            output = Path(tmp_dir) / "openapi.json"
            call_command("dump_openapi", output=str(output))
            schema = json.loads(output.read_text(encoding="utf-8"))
            self.assertIn("/api/health", schema["paths"])

    def test_openapi_hides_db_primary_keys_for_path_addressed_resources(self):
        """Namespaces and tree items are referenced by path/name only."""
        out = StringIO()
        call_command("dump_openapi", stdout=out)
        components = json.loads(out.getvalue())["components"]["schemas"]
        for name in (
            "NamespaceSchema",
            "ConfigSchema",
            "TemplateSchema",
            "SecretSchema",
            "ResolverSchema",
            "FolderSchema",
            "LockSchema",
        ):
            props = components[name]["properties"]
            self.assertNotIn("id", props, msg=name)
        resolver_whoami = components["ResolverWhoAmIDetails"]["properties"]
        self.assertNotIn("namespace_id", resolver_whoami)
        self.assertIn("namespace", resolver_whoami)

    def test_openapi_webhooks_match_events_and_use_typed_schemas(self):
        out = StringIO()
        call_command("dump_openapi", stdout=out)
        schema = json.loads(out.getvalue())
        webhooks = schema.get("webhooks") or {}
        self.assertEqual(set(webhooks), set(WEBHOOK_EVENTS))
        components = schema["components"]["schemas"]

        lock_ref = webhooks["lock.created"]["post"]["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        self.assertTrue(lock_ref.endswith("/LockCreatedWebhook"))
        lock_props = components["LockCreatedWebhook"]["properties"]
        self.assertIn("details", lock_props)
        self.assertEqual(
            lock_props["details"]["$ref"],
            "#/components/schemas/LockWebhookDetails",
        )

        tree_ref = webhooks["config.updated"]["post"]["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        self.assertTrue(tree_ref.endswith("/ConfigUpdatedWebhook"))
        self.assertNotIn("details", components["ConfigUpdatedWebhook"]["properties"])

        cr_post = webhooks["change_request.rejected"]["post"]["requestBody"]["content"]["application/json"]
        cr_ref = cr_post["schema"]["$ref"]
        cr_details = components[cr_ref.rsplit("/", 1)[-1]]["properties"]["details"]
        self.assertEqual(cr_details["$ref"], "#/components/schemas/ChangeRequestWebhookDetails")
        reject_kind = components["ChangeRequestWebhookDetails"]["properties"]["reject_kind"]
        self.assertIn("withdrawn", reject_kind["anyOf"][0]["enum"])
