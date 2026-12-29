# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) from `1.0.0` onward.
Before `1.0.0`, minor releases may include breaking API or behavior changes.

## [0.11.0]

### Added

- **[feat] API:** Transformators: per-namespace Python functions that change or validate config data during resolve, after extend and before render. Simple ones are listed in `_ocmo.transformators` (limit `OCMO_MAX_CONFIG_TRANSFORMATORS`, default 3); global ones run on every resolve in the namespace. Code is validated on save and executed in the WASI sandbox (issue #51).
- **[feat] API:** `~transformator/` endpoints, `transformator:read`, `transformator:write` and `transformator:delete` policy actions, audit operations.
- **[feat] Frontend:** **Transformators** area with list and Python editor; name completion for `_ocmo.transformators`.
- **[feat] API / Frontend:** **Test** button in the transformator editor: runs unsaved code on dummy config and context and shows the result and `print()` output (`~transformator/{name}/~test/`, needs `transformator:write`; not exposed in the SDK or CLI).
- **[feat] API:** Transformators can use `print()` for debugging (discarded during resolve) and the path-string subset of `os` / `os.path`.
- **[feat] SDK / CLI:** Manage transformators (`ocmo create|get|update|delete transformator`).
- **[feat] API / Frontend:** Transformators are opt-in per namespace (`transformators_enabled`); enable in **Namespace settings** like change requests.

### Fixed

- **[fix] API:** Resolve no longer runs or serves cached transformator output when transformators are disabled for the namespace.
- **[fix] API:** Canceling a running transformator job no longer SIGKILLs the worker; started sandbox jobs cannot be canceled and end at the sandbox timeout.
- **[fix] API:** Global task stats count logical transformator failures as failed, matching the task list.
- **[fix] Frontend:** Transformator pages explain when the feature is disabled instead of a generic not-found state; the activity bar shows Transformators for read or write.

### Changed

- **[feat] API:** Existing policies that grant `*:*` or `*:write` on `**` now also grant `transformator:write`, including for global transformators. Review them before upgrading.
- **[feat] API:** Resolving a config that uses transformators needs the task broker and a worker on the `sandbox` queue; `sandbox` jobs run in the worker process without forking.
- **[chore] API:** The resolve cache key format changed, so entries cached by earlier versions are not reused.

### Fixed

- **[fix] API:** Syncing built-in schemas during migration no longer fails on a namespace that lacks `_permissions.schema`; the schema is created.

## [0.10.0]

### Added

- **[feat] API:** Internal async task worker (`core.tasks`) on RQ 3 with Valkey/Redis broker; CLI (`ocmo-api worker`, `tasks`, `cron`); encrypted queue payloads and failure tracebacks; task allowlist; CPython WASI sandbox runner for transformation bodies (issue #51 groundwork).
- **[feat] API:** Global-admin HTTP API to list, inspect, cancel, and retry background tasks, with status totals (`/api/v1/tasks/`, `~stats/`, `{id}`, `{id}/~cancel/`, `{id}/~retry/`).
- **[feat] API:** `/api/health` reports the task broker as `checks.task_broker` (informational; does not fail the probe).
- **[feat] API:** The production image includes the CPython WASI runtime; its download is verified against a pinned SHA-256.
- **[feat] Frontend:** **Background tasks** page on the namespace picker (global administrators) to browse, cancel, and retry RQ jobs.

### Changed

- **[feat] API:** Background work requires Valkey (or Redis) and `ocmo-api worker` processes; drop in-process `embedded` runtime. Dev compose includes Valkey and a worker by default. If the broker is unreachable, committed writes still succeed and the undelivered events are logged.
- **[chore] API:** Calling an `@ocmo_task` function enqueues it, and jobs are stored under a stable task name; webhook delivery is `WebhookManager.deliver`. The worker now enforces the task allowlist. Transformation-body AST validation removed from `core.tasks` (deferred to the transformations feature).

## [0.9.0]

### Added

- **[feat] API:** OpenAPI 3.1 webhook documentation with per-event payload schemas (typed `details` for locks, change requests, propagation, `secret.resolved`).
- **[feat] API:** PEP 810 `lazy` imports for circular manager dependencies; Python 3.15 runtime (`sentinel()`, canonical multi-`except` syntax).

### Changed

- **[chore] API:** Django 6.1.3, django-ninja 1.8, pydantic 2.14; PostgreSQL via `psycopg[binary]` 3.x; ruff 0.17; slimmer API Docker images.
- **[chore] API:** FK `on_delete` chain uses `DB_CASCADE` / `DB_SET_NULL` (`0020_db_cascade_fks`).
- **[chore] Docs:** webhook event list matches runtime (`config.*` for templates; remove `template.*`).

### Fixed

- **[fix] API:** data migrations `0014`/`0016`/`0017` build live `Namespace` rows from historical models (fresh CI DB / Django 6 FK checks).

## [0.8.27]

### Fixed

- **[fix] Frontend:** production CSP headers (nginx + Vite) with strict `script-src 'self'`; Monaco editor worker via Vite `?worker` so YAML/schema features work under CSP.
- **[fix] Frontend:** `frame-ancestors 'self'` and development `connect-src` `http:` so OIDC silent renew and standalone `pnpm dev` against local Dex/API work.
- **[fix] Dependencies:** PyJWT ≥2.15, certifi refresh, Zod 4, and pnpm overrides for transitive npm advisories; nginx base images pinned to `1.30.7-alpine`.

### Changed

- **[chore] Docs:** web UI install guide for same-origin `/api/` proxy and `VITE_API_BASE_URL=""`.
- **[chore] CI:** post-build CSP/Monaco production artifact checks.

## [0.8.26]

### Added

- **[feat] API:** change requests for config, template, and secret — propose, approve, apply, comments, `path@~N` resolve refs, namespace policy fields.
- **[feat] Frontend:** change requests tab, detail view with diff and discussion, namespace settings, create CR from editor.
- **[feat] CLI:** `ocmo apply-cr` to merge change requests.

## [0.8.25]

### Changed

- **[chore] Frontend:** Node.js 24 in CI and Docker images; Vite 7, Vitest 5, and `@vitejs/plugin-react` 5; Vitest includes `*.test.tsx` files.
- **[chore] API / smoke:** Django 6.1.1, PyJWT 2.15.0, urllib3 2.8.0 (lockfile; includes security fixes in urllib3).

## [0.8.24]

### Added

- **[feat] Frontend:** editor focus mode for config, template, secret, and resolver views — blurred backdrop, animated panel, and compact save/exit toolbar.
- **[feat] Frontend:** in-focus resolve split on configs (orientation-aware) with shared resolve workflow and `focus-split` resolve panel layout.

### Changed

- **[chore] CI:** run frontend ESLint, Prettier, build, tests, and Docker build as parallel jobs.

## [0.8.23]

### Added

- **[feat] API:** `skip_missing` on extend config references — optional sources may be absent; replicate with a missing optional base yields empty outputs.
- **[feat] CLI:** exit code `10` when resolve produces empty output.
- **[feat] Frontend:** object-form extend completion snippets and narrowed URI reference scopes (configs for extend/validation/propagation, templates for render).
- **[feat] Frontend:** larger completion documentation panel for suggest items.

### Fixed

- **[fix] Frontend:** suppress `_ocmo` property suggestions when the typed key prefix is invalid on an empty document.
- **[fix] Frontend:** URI suggestions for scalar extend refs after an object-form array item.
- **[fix] Frontend:** do not suggest array items before typing `-`.
- **[fix] Frontend:** nested anchor warning in tree folder labels.
- **[fix] Docker/HMR:** gateway frontend upstream env for Vite dev server after container recreate.

### Changed

- **[chore] Docs:** extend `skip_missing`, CLI exit codes, and resolve troubleshooting notes.

## [0.8.22]

### Changed (breaking)

- **[feat] Output naming:** `_ocmo.name` is evaluated after extend merge using `{.selector}` placeholders (merged data + `{._ocmo.*}` metadata). `{!param}` in names is rejected. Extend `replicate` no longer auto-suffixes; dedup adds `-1`, `-2` only on name collisions.

### Added

- **[feat] API:** name-owner rules per extend mode (`stack`, `broadcast`, `zip`, `replicate`) and render precedence documented in `docs/features/resolving/output-naming.md`.
- **[feat] Frontend:** `_ocmo.name` metadata placeholder autocomplete in the YAML editor.
- **[feat] Frontend:** double-click the current tree item to collapse all branches except the path to it.
- **[feat] Frontend:** compact tree header with whole-tree reload control.
- **[chore] Smoke:** naming coverage for plain, extend, render, and extend+render scenarios.

### Fixed

- **[fix] API:** extend+render resolve uses extend-resolved `_ocmo.name` when the template has no `# ocmo.name:` header (instead of always using the template filename leaf).

## [0.8.21]

### Changed (breaking)

- **`_ocmo.extend.mode` renamed:** `accumulate` → `stack`, `distribute` → `broadcast`, `align` → `zip`. Added `replicate`.
- **`_ocmo.render.mode` renamed:** `distribute` → `broadcast`, `align` → `zip`. Added `replicate`.
- **Output naming:** `_ocmo.name` uses deferred `{.selector}` placeholders (merged data + `{._ocmo.*}` metadata). `{!param}` in names is rejected. Extend `replicate` no longer auto-suffixes; dedup adds `-1`, `-2` only on name collisions.

Legacy mode values are no longer accepted.

### Added

- **`extend.replicate`:** merge one base config with each element at `by` (1 × N outputs).
- **`render.replicate`:** render one template once per element at `by`.

## [0.8.20]

### Docs

- **Tutorial:** end-to-end guide for installing cert-manager on Kubernetes with OCMO (`docs/tutorials/install-k8s-application/`).
- Highlighted changes related to bugs fixes below

### Fixed

- **API:** Now on folder copy/move OCMO will try to built graph of nested elements and copy them in proper order to pass creation time items reference validation. Also separate `skip_reference_validation` API option was added to skip such validation entirely
- **API:** Fixed special syntax for list items extend on resolve actually replaced list item instead of merge
- **API:** Fixed resolver cast configuration fails to merge with cast configuration from other places
- **API:** Fixed dynamic parameters wasn't propagated to nested configs on resolve with extend configuration
- **CLI:** Fixed dry-run description for several commands
- **CLI:** Now OCMO CLI has missed `mark-stable` flag for `ocmo resolve` command to mark config with `stable` tag on successful resolve
- **CLI:** Fixed `ocmo tag item` command didn't set tag (but finished with succes) when target version is not explicitly defined. Now `latest` version is used as tag target
- **Frontend:** Fixed Resolve widget didn't close on switching to another config in element tree
- **Frontend:** Add support of new `skip_reference_validation` API configuration for copy/move feature in frontend


## [0.8.19] - 2026-08-29

### Added

- Initial open-source monorepo publication: API, SDK, CLI, frontend, gateway, and documentation.
- Apache 2.0 license, contributor guidelines, and security policy.

[0.8.22]: https://github.com/ocmo-oss/ocmo/compare/v0.8.21...v0.8.22
[0.8.21]: https://github.com/ocmo-oss/ocmo/compare/v0.8.20...v0.8.21
[0.8.20]: https://github.com/ocmo-oss/ocmo/compare/v0.8.19...v0.8.20
[0.8.19]: https://github.com/ocmo-oss/ocmo/releases/tag/v0.8.19
