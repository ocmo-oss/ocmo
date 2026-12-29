# Transformators

A transformator is a Python function stored in a namespace. It receives the config data during a resolve, after parameters and extend, before render and cast. Use it to fix values or structure that YAML, parameters and extend cannot express, or to reject a config that breaks a rule.

They are not related to [parameter transformers](parameters.md) (`{!name|upper}`), which change a single placeholder value.

Transformators are **opt-in per namespace** (like change requests). Turn on **Enable transformators** in **Namespace settings** (`transformators_enabled` on the namespace API). When off, the Transformators UI and API are hidden. Resolves fail if a config lists names in `_ocmo.transformators`; global transformators are skipped with no error when nothing is listed.

---

## Write one

You write only the function body. The header is fixed:

```python
def transform(config, context):
```

The body must return the (possibly modified) config or raise an exception.

```python
# Kubernetes-style names, and a guard rail
if config["replicas"] < 1:
    raise ValueError("replicas must be at least 1")

config["name"] = config["name"].lower().replace("_", "-")
return config
```

`config` is the parsed data: usually a `dict`, but any YAML value is possible. `context` is read-only information about the resolve:

| Key | Content |
|-----|---------|
| `context["namespace"]` | Namespace name |
| `context["config"]` | `path`, `name`, `version`, and `tag` (the requested version) |
| `context["metadata"]` | The config's `_ocmo` block as written, before parameter substitution |
| `context["parameters"]` | Effective parameter values. Secret parameters are left out |

### Create it

```bash
ocmo -n prod create transformator fix-names -f fix_names.py --description "Kubernetes-safe names"
ocmo -n prod create transformator require-owner -f require_owner.py --type global

ocmo -n prod get transformator                    # list
ocmo -n prod get transformator fix-names --field code
ocmo -n prod update transformator fix-names -f fix_names.py
ocmo -n prod delete transformator fix-names
```

`-f` takes the raw function body, not a YAML document.

```python
prod.create_transformator("fix-names", code=open("fix_names.py").read())
```

In the web UI open **Transformators** in the namespace activity bar. REST endpoints are listed in the [API reference](../../reference/rest-api.md#transformators).

Names start with a letter or digit and contain letters, digits, `-` and `_`.

---

## Test before saving

The web UI editor has a **Test** button next to **Create** / **Save**. It runs the code as it is in the editor, on dummy data you enter, and shows the returned config (or the error and its line) and what the code printed. Nothing is saved.

| Field | Content |
|-------|---------|
| Config | YAML passed as `config`. A `_ocmo` block is removed, as during a resolve, and used as `context["metadata"]` |
| Context | Optional YAML with `config` (`path`, `version`, `tag`), `parameters` and `metadata`; the rest is filled in |

Only the code under test runs: no `extend`, no parameter substitution and no other transformators, including global ones. Testing needs `transformator:write` and a running worker. The SDK and CLI do not offer it.

### Debug with `print()`

`print()` output is shown by **Test** (up to 64 KiB, even if the code fails or times out). During a resolve it is discarded: it is neither stored nor logged, so it is safe to leave in.

---

## Simple and global

| Type | Runs on | Counts toward the limit |
|------|---------|-------------------------|
| `simple` (default) | Configs that list it in `_ocmo.transformators` | Yes |
| `global` | Every config resolved in the namespace | No |

### Simple

```yaml
_ocmo:
  transformators: [fix-names, add-labels]

name: My_Service
```

- They run in the listed order; each receives the previous result.
- A list holds at most `OCMO_MAX_CONFIG_TRANSFORMATORS` names (default 3), without duplicates.
- **Listing a name is enough to use it.** No `transformator:*` permission is checked, so anyone who can write a config can use any simple transformator of the namespace.
- An unknown name fails the resolve.

### Global (breaking glass)

A global transformator changes the output of every config in the namespace as soon as it is saved, including configs whose authors never heard of it. A mistake in one stops all resolves in the namespace. Use it for emergencies and namespace-wide invariants.

- Global ones run after the simple ones, sorted by name.
- Listing a global one in `_ocmo.transformators` has no effect: it still runs once.
- Built-in configs (`_permissions`, `_webhooks`, `_git_sync`, ...) are never passed to global ones, so a broken one cannot stop webhooks or git sync. It can still be removed with `ocmo delete transformator`.

---

## Where they run

```
parameters → extend → output name → transformators → render → cast
```

- A simple transformator applies to the config that declares it. With `extend`, a source's own transformators run on the source **before** it is merged; the extending config's run on the merged result.
- Global ones run once, on the final merged result of the resolved config, not on extend sources.
- With extend modes that produce several outputs, each output is transformed separately.
- `_ocmo.name` and schema validation on save see the data **before** transformation. Render and cast see it after.
- [Draft resolve](README.md#draft-resolve-preview-before-saving) and `trace_only` run them too.
- The trace lists what ran, as `transformator:<name>@<revision>`.

---

## What the code may use

Code is checked when saved and executed in a WebAssembly sandbox (CPython on WASI) with no network, no environment variables, no subprocesses and no writable or host file system.

**Imports** (anything else is rejected):

| Purpose | Modules |
|---------|---------|
| Text | `re`, `string`, `textwrap`, `difflib`, `fnmatch`, `shlex` (`split`, `quote`, `join`), `unicodedata`, `html` |
| Data formats | `json`, `csv`, `tomllib`, `configparser`, `base64`, `binascii` |
| Numbers and dates | `math`, `decimal`, `fractions`, `statistics`, `datetime`, `calendar` |
| Collections | `copy`, `collections`, `itertools`, `functools`, `operator` |
| Network values (no I/O) | `urllib.parse`, `ipaddress` |
| Hashes and ids | `hashlib`, `hmac`, `uuid` (`UUID`, `uuid3`, `uuid5` and namespaces) |
| In-memory buffers | `io` (`StringIO`, `BytesIO`) |
| Path strings | `os` (`path`, `sep`, `extsep`, `curdir`, `pardir`, `linesep`); `os.path` (`join`, `split`, `splitext`, `basename`, `dirname`, `normpath`, `commonpath`, `isabs`, `relpath`) |

A few members that reach attributes by string or change shared state are hidden, for example `operator.attrgetter`, `functools.wraps` and `string.Formatter`. Nothing in `os` reaches the file system, environment or processes: `os.environ`, `os.path.exists` and the like are not there, and using one fails when the code runs.

**Not allowed:** classes, `async`, `yield`, `global`, names or attributes starting with `_`, frame and code attributes, assigning attributes, `eval`, `exec`, `compile`, `open`, `input`, `getattr`, `setattr`, `globals`, `locals`, `vars`.

A rejected body returns `422` with one `Line N: message` per problem.

The result must hold the same kinds of values YAML can: mappings, lists, strings, numbers, booleans, null, dates, datetimes and binary data.

Results are cached, so a transformator should depend only on `config` and `context`. A value based on the current time stays frozen until the cache entry expires.

Because the data passes through plain Python objects, comments and quoting style from the source YAML may not survive in the output.

---

## Errors

| Situation | Status |
|-----------|--------|
| The body raises, returns `None` or an unsupported value, or exceeds a sandbox limit | `422` |
| `_ocmo.transformators` names an unknown transformator or is over the limit | `422` |
| No worker picked the job up in time, or the sandbox runtime is missing | `503` |

The `422` response of a resolve includes the exception message and line number. Do not put secret values into exception messages: whoever resolves the config sees them. The audit log records only which transformator failed.

A folder resolve fails as a whole if any config in it fails.

---

## Caching

Creating, updating or deleting any transformator invalidates **all** cached resolves of the namespace. Download URLs issued before the change keep serving the old artifact until they expire (`OCMO_RESOLVE_URL_TTL`, 300 s).

---

## Permissions

| Operation | Allows |
|-----------|--------|
| `transformator:read` | List and view, including code |
| `transformator:write` | Create and update, simple and global |
| `transformator:delete` | Delete |

The policy resource is the transformator name, so `"resources": ["team-a-*"]` limits a policy to those names.

> **Check existing policies.** A policy that grants `*:*` or `*:write` on `**` now also grants `transformator:write`, including for global transformators.

`transformator:write` is powerful: it changes what other people's configs resolve to.

---

## Operating them

Transformators run in the background worker on the `sandbox` queue, so resolves that use them need the [task broker](../../quickstart/configuration.md) and at least one `ocmo-api worker`. A worker handles one job at a time; run more workers if resolves queue up. A config with no listed transformators, in a namespace without global ones, does not depend on the worker.

Global administrators can inspect recent sandbox jobs on **Background tasks** (type **Transformator**): namespace, config path, transformator names, and **finished** vs **failed** (when the code raised or returned an error). Finished jobs are kept for about two hours; config data and results stay hidden.

| Setting | Default | Meaning |
|---------|---------|---------|
| `OCMO_MAX_CONFIG_TRANSFORMATORS` | 3 | Simple transformators per config |
| `OCMO_TRANSFORMATOR_WAIT_SECONDS` | 20 | How long a resolve waits for the worker |
| `OCMO_SANDBOX_TIMEOUT_SECONDS` | 10 | Execution time for all transformators of one config |
| `OCMO_SANDBOX_MEMORY_MB` | 128 | Sandbox memory |
| `OCMO_SANDBOX_MAX_OUTPUT_BYTES` | 1 MiB | Output size, per config output |

One body is limited to 64 KiB.

---

## Related

- [Resolving](README.md)
- [The `_ocmo` block](../../concepts/ocmo-metadata.md)
- [Permission operations](../../reference/permissions.md)
