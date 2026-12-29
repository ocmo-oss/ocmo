"""Per-config resolving pipeline: parameters → extend → render → cast.

Implements the design described in ``docs/resolving-*.md``.

Each :class:`ResolvePipelineManager` instance resolves **one** Config through
the documented pipeline steps:

    1. Load YAML body
    2. Pop and validate the ``_ocmo`` metadata block (strip it from data)
    3. Apply parameters (``{!param}`` placeholders + ``{!omit}``)
    4. Apply ``_ocmo.extend`` (stack / broadcast / zip / replicate)
    5. Apply ``_ocmo.name`` after merge (``{.selector}`` placeholders on pre-transform data),
       then run transformators (``_ocmo.transformators``, then global ones)
    6. Apply ``_ocmo.render`` (broadcast / zip / replicate) — incompatible with cast
    7. Deduplicate output names when needed
    8. Apply cast (priority: ``?cast=`` → resolver default → ``_ocmo.cast`` → yaml)

Orchestration (path classification, artifact storage, cache, mark-stable,
download URLs, folder iteration) lives in
:class:`~.resolution.ResolutionManager`.

Recursive sub-resolves (``extend.configs`` / ``render.templates``) construct
new :class:`ResolvePipelineManager` instances; their
:attr:`_participants` lists are merged into the parent's so the calling
orchestrator has a complete flat list for short-circuit cache validation.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, cast

from django.conf import settings
from django.core.exceptions import ValidationError
from jinja2 import TemplateError
from ruamel.yaml import YAML

from ..constants.resolve import OMIT
from ..decorators import PermCheck, arg, require_permissions
from ..exceptions import (
    CannotCast,
    CannotResolveConfig,
    InvalidCastOption,
    NotFound,
    TemplateRenderError,
    TransformatorFailed,
    UnknownCastFormat,
    UnknownCastOption,
)
from ..models import Config, Template, TreeItem
from ..schemas import (
    ConfigCastSchema,
    ConfigExtendRefSchema,
    ConfigExtendSchema,
    ConfigRenderSchema,
    normalize_extend_ref,
)
from ..shortcuts import (
    SelectorLookupError,
    embed_at_path,
    eval_selector,
    json_path,
    make_template_environment,
    parse_ref,
    resolve_relative_path,
)
from ..utils.deep_merge import deep_merge, strip_omit
from ..utils.output_naming import (
    NameOwnerContext,
    OutputNameError,
    deduplicate_output_names,
    finalize_output_name,
)
from .auth import AuthManager
from .cast import CastManager
from .config_validation import ConfigValidationManager
from .resolve_parameters import ResolveParametersManager
from .transformator import TransformatorManager
from .tree import TreeManager
from .tree_capabilities import BUILTIN_NAMESPACE_PATHS, normalize_tree_path
lazy from .change_request import ChangeRequestManager

logger = logging.getLogger(__name__)


def effective_cast(
    override_fmt: str | None,
    override_opts: dict[str, Any] | None,
    metadata_cast,  # ConfigCastSchema | None
) -> tuple[str, dict[str, Any]]:
    """Compute the effective (format, options) for casting one resolved output.

    Priority: caller override > per-config _ocmo.cast default > yaml.

    When the override format matches the metadata format, options are merged
    (override wins per key).  This mirrors the logic inside
    ``ResolvePipelineManager._effective_cast`` and must stay identical to it.
    """
    if override_fmt:
        opts: dict[str, Any] = dict(override_opts or {})
        if metadata_cast is not None and metadata_cast.get("format") == override_fmt:
            merged = dict(metadata_cast.get("options") or {})
            merged.update(opts)
            opts = merged
        return override_fmt, opts
    if metadata_cast is not None:
        return metadata_cast["format"], dict(metadata_cast.get("options") or {})
    return "yaml", {}


@dataclass
class CacheParticipant:
    """One resolved entity that participated in a config's resolution chain.

    Stored in the short-circuit cache entry so the cache manager can
    revalidate whether each participant's ref still resolves to the same
    version (i.e. nothing has changed).
    """

    kind: str  # "config" | "template" | "secret"
    path: str
    ref: str  # original version reference (e.g. "latest", "stable", "3")
    version: int  # resolved version number
    from_cache: bool = False
    cr_stamp: str | None = None  # change-request draft fingerprint when ref is ``~N``


@dataclass
class _DraftVersion:
    data: str
    version: int = 0


@dataclass
class _MockConfig:
    path: str
    name: str


class _ResolvedOutput:
    """In-flight resolved item (data still in memory; not yet stored)."""

    __slots__ = (
        "name",
        "name_template",
        "name_owner",
        "version",
        "format",
        "data_text",
        "raw_data",
        "trace",
        "rendered",
    )

    def __init__(
        self,
        *,
        name: str = "",
        name_template: str | None = None,
        name_owner: NameOwnerContext | None = None,
        version: int,
        format: str,
        data_text: str | None,
        raw_data: Any = None,
        trace: dict | None = None,
        rendered: bool = False,
    ):
        self.name = name
        self.name_template = name_template
        self.name_owner = name_owner
        self.version = version
        self.format = format
        self.data_text = data_text  # finalized bytes-string (after cast/render)
        self.raw_data = raw_data  # pre-cast YAML data (used when re-merged from extend)
        self.trace = trace if trace is not None else {}
        self.rendered = rendered  # True for render-pipeline outputs; never re-cast


class ResolvePipelineManager:
    """Resolve **one** Config through the _ocmo pipeline end-to-end.

    Parameters
    ----------
    namespace:
        ``Namespace`` instance (already loaded).
    path:
        Path of the Config to resolve.
    version_ref:
        Tag name, ``latest``, ``stable``, or numeric version string.
    dynamic_params:
        Caller-supplied dynamic parameter values (raw strings from query).
    cast_override:
        Format override (from ``?cast=`` or resolver default cast).
    cast_options_override:
        Format options override (from ``?cast_option_*=`` or resolver defaults).
    """

    _OCMO_NAME_HEADER = re.compile(r"^#\s*ocmo\.name:\s*(.+)\s*$")

    def __init__(
        self,
        namespace,
        path: str,
        version_ref: str = "latest",
        *,
        dynamic_params: dict[str, Any] | None = None,
        cast_override: str | None = None,
        cast_options_override: dict[str, Any] | None = None,
        auth: AuthManager | None = None,
        no_creds: bool = False,
        draft_content: str | None = None,
        config_obj: Config | _MockConfig | None = None,
        defer_output_naming: bool = False,
    ):
        self.namespace = namespace
        self.auth = auth
        normalized_path = path.strip("/")
        if draft_content is not None:
            if config_obj is not None:
                self.config_obj = config_obj
            else:
                try:
                    self.config_obj = TreeManager(namespace, normalized_path, auth=None).get_or_raise(["config"])
                except TreeItem.DoesNotExist, NotFound:
                    name = normalized_path.split("/")[-1]
                    self.config_obj = _MockConfig(path=normalized_path, name=name)
            self.version_obj = _DraftVersion(data=draft_content, version=0)
            self.requested_version = "draft"
        elif config_obj is not None:
            self.config_obj = config_obj
            self.version_obj = TreeManager.resolve_version(self.config_obj, version_ref)
            self.requested_version = version_ref
        else:
            self.config_obj = TreeManager(namespace, normalized_path, auth=None).get_or_raise(["config"])
            self.version_obj = TreeManager.resolve_version(self.config_obj, version_ref)
            self.requested_version = version_ref
        parent_segments = self.config_obj.path.split("/")[:-1]
        self.base_folder = "/".join(parent_segments)
        self.dynamic_params = dict(dynamic_params or {})
        self.cast_override = cast_override
        self.cast_options_override = cast_options_override or {}
        self.no_creds = no_creds
        self.defer_output_naming = defer_output_naming

        self._yaml = YAML()
        self._yaml.preserve_quotes = True

        # Flat list of every Config / Template / Secret consulted during this
        # resolution (including recursive sub-resolves). Populated during
        # resolve() / resolve_data_only(); read by ResolutionManager for cache.
        self._participants: list[CacheParticipant] = []
        # Optional extend sources skipped as absent; used for resolve-cache revalidation.
        self._skipped_optional_extend: list[dict[str, str]] = []

        # Per-config _ocmo.cast default, captured during the top-level
        # _resolve_recursive call. None until resolve() completes.
        self.metadata_cast: Any | None = None

    @staticmethod
    def resolve_webhooks_config(
        namespace,
    ) -> tuple[dict[str, Any], frozenset[str]] | None:
        """Resolve ``_webhooks`` config body and consulted secret paths."""
        version_info = TreeManager.get_webhooks_config_version(namespace)
        if version_info is None:
            return None
        tag, _version_number = version_info
        try:
            resolve_mgr = ResolvePipelineManager(namespace, "_webhooks", tag, auth=None)
            items = resolve_mgr.resolve_data_only(chain=[])
            resolved_body = items[0]["data"] if items else {}
            secret_paths = frozenset(
                normalize_tree_path(p.path) for p in resolve_mgr._participants if p.kind == "secret"
            )
            return resolved_body, secret_paths
        except Exception as exc:
            logger.warning(
                "Failed to resolve webhooks config for %s: %s",
                namespace.name,
                exc,
            )
            return None

    # ----- public API -----

    @require_permissions(PermCheck("config:resolve", resource=lambda self: self.config_obj.path))
    def resolve(self) -> list[_ResolvedOutput]:
        """Resolve this Config and return a list of finalized outputs."""
        return self._resolve_recursive(chain=[])

    @require_permissions(PermCheck("config:resolve", resource=lambda self: self.config_obj.path))
    def resolve_data_only(self, chain: list[str]) -> list[dict[str, Any]]:
        """Return ``[{name, data, trace}, ...]`` for use as an extend source.

        ``data`` is the structured Python dict/list (pre-cast), so it can be
        merged into the calling config.
        """
        outputs = self._resolve_recursive(chain=chain, want_data=True)
        return [
            {
                "name": o.name,
                "name_template": o.name_template,
                "name_owner": o.name_owner,
                "data": o.raw_data,
                "trace": o.trace,
            }
            for o in outputs
        ]

    @require_permissions(PermCheck("config:resolve", resource=arg("resolved_path")))
    def load_render_template(self, resolved_path: str, version_ref: str) -> Template:
        """Load a template for render after ``config:resolve`` permission check."""
        tmpl = TreeManager(self.namespace, resolved_path, auth=None).get_or_raise(["template"])
        return TreeManager.resolve_version(tmpl, version_ref)

    # ----- internals -----

    def _trace_key(self) -> str:
        return f"{self.config_obj.path}@{self.version_obj.version}"

    def _name_owner_context(self) -> NameOwnerContext:
        return NameOwnerContext(
            path=self.config_obj.path,
            name=self.config_obj.name,
            version_tag=self.requested_version,
            version_number=self.version_obj.version,
        )

    @staticmethod
    def _finalize_output_name(output: _ResolvedOutput) -> None:
        if output.name_owner is None:
            output.name = "output"
            return
        try:
            output.name = finalize_output_name(
                name_template=output.name_template,
                merged_data=output.raw_data,
                owner=output.name_owner,
            )
        except OutputNameError as exc:
            raise CannotResolveConfig(str(exc)) from exc

    def _resolve_recursive(self, *, chain: list[str], want_data: bool = False) -> list[_ResolvedOutput]:
        # Depth + loop guard.
        if len(chain) >= settings.OCMO_MAX_CONFIG_RESOLVE_DEPTH:
            raise CannotResolveConfig(
                "Maximum config resolve depth "
                f"({settings.OCMO_MAX_CONFIG_RESOLVE_DEPTH}) reached. "
                f"Chain: {' -> '.join(chain)}"
            )
        my_key = self._trace_key()
        if my_key in chain:
            raise CannotResolveConfig(
                f"Recursion not allowed during configs resolving. Chain: {' -> '.join(chain)} -> {my_key}"
            )

        # Record this config as a cache participant.
        cr_stamp = (
            ChangeRequestManager.cache_stamp_for(self.config_obj, self.requested_version)
            if isinstance(self.config_obj, Config)
            else None
        )
        self._participants.append(
            CacheParticipant(
                kind="config",
                path=self.config_obj.path,
                ref=self.requested_version,
                version=self.version_obj.version,
                cr_stamp=cr_stamp,
            )
        )

        # 1–2) Load YAML body and extract & validate _ocmo
        try:
            metadata, raw_doc = ConfigValidationManager.parse_config_yaml_document(self.version_obj.data)
        except ValidationError as exc:
            raise CannotResolveConfig(f"Cannot resolve {self.config_obj.path}: {exc}") from exc

        # 3) Evaluate parameters and substitute into body + metadata fields.
        params_mgr = ResolveParametersManager(
            self.namespace,
            cast(Config, self.config_obj),
            base_folder=self.base_folder,
            version_tag=self.requested_version,
            version_number=self.version_obj.version,
            dynamic_params=self.dynamic_params,
            auth=self.auth,
            no_creds=self.no_creds,
        )
        # Kept for transformators: parameter substitution rewrites metadata fields.
        metadata_as_written = metadata.model_copy(deep=True)
        data, metadata = params_mgr.apply(raw_doc, metadata)

        # Record resolved secrets as cache participants and add to trace.
        for sec in params_mgr.resolved_secrets:
            secret_item = TreeManager(self.namespace, sec["path"], auth=None).get_item("secret")
            cr_stamp = (
                ChangeRequestManager.cache_stamp_for(secret_item, sec["ref"]) if secret_item is not None else None
            )
            self._participants.append(
                CacheParticipant(
                    kind="secret",
                    path=sec["path"],
                    ref=sec["ref"],
                    version=sec["version"],
                    cr_stamp=cr_stamp,
                )
            )

        # 4) Build base output (this config's own data as one item).
        #    Keep the _OMIT sentinels around: extend may need them to drive
        #    dict-key removal and list-item omission during deep-merge; we
        #    strip them once at the end of the resolve.
        my_trace: dict[str, Any] = {}

        # Add resolved secrets as redacted trace entries.
        for sec in params_mgr.resolved_secrets:
            my_trace[f"secret:{sec['path']}@{sec['version']}"] = {}

        new_chain = chain + [my_key]
        outputs: list[_ResolvedOutput] = [
            _ResolvedOutput(
                name_template=metadata.name,
                name_owner=self._name_owner_context(),
                version=self.version_obj.version,
                format="yaml",
                data_text=None,
                raw_data=data,
                trace=my_trace,
            )
        ]

        # 5) Extend
        if metadata.extend is not None:
            outputs = self._apply_extend(
                metadata.extend,
                outputs,
                new_chain,
                my_trace,
                generating_name_template=metadata.name,
                generating_owner=self._name_owner_context(),
            )
        else:
            # No extend → still need to drop any leftover _OMIT sentinels
            # that came from {!omit} placeholders inside this config.
            outputs[0].raw_data = strip_omit(outputs[0].raw_data)
            if not self.defer_output_naming:
                self._finalize_output_name(outputs[0])

        # Transformators: an extend source is transformed before it is merged.
        self._apply_transformators(metadata_as_written, params_mgr, outputs, is_root=not chain)

        # 6) Render (incompatible with cast — schema enforces this).
        if metadata.render is not None:
            outputs = self._apply_render(metadata.render, outputs, new_chain, my_trace)
            if want_data:
                for out in outputs:
                    out.raw_data = out.data_text

        # Capture _ocmo.cast for the top-level caller (not recursive sub-resolves).
        if not chain:
            self.metadata_cast = metadata.cast

        if len(outputs) > 1:
            deduplicate_output_names(outputs)

        # 8) Cast (priority: cast_override → metadata.cast → yaml)
        cast_fmt, cast_opts = self._effective_cast(metadata.cast)
        if want_data:
            return outputs

        caster = CastManager(cast_fmt, cast_opts, source_label=self.config_obj.path)
        for out in outputs:
            if out.rendered:
                continue
            try:
                out.format = cast_fmt
                out.data_text = caster.cast(out.raw_data)
            except (
                UnknownCastFormat,
                CannotCast,
                UnknownCastOption,
                InvalidCastOption,
            ):
                raise

        return outputs

    # ----- transformators -----

    def _apply_transformators(self, metadata, params_mgr, outputs: list[_ResolvedOutput], *, is_root: bool) -> None:
        path = self.config_obj.path
        if not self.namespace.transformators_enabled:
            if metadata.transformators:
                raise TransformatorFailed(
                    "Transformators are not enabled for this namespace",
                    f"Config '{path}' lists transformators in _ocmo.transformators",
                )
            return

        # Built-in configs skip global ones, so a broken one cannot stop webhooks or git sync.
        include_global = is_root and normalize_tree_path(path) not in BUILTIN_NAMESPACE_PATHS
        if not metadata.transformators and not include_global:
            return
        context = {
            "namespace": self.namespace.name,
            "config": {
                "path": path,
                "name": self.config_obj.name,
                "version": self.version_obj.version,
                "tag": self.requested_version,
            },
            "metadata": metadata.model_dump(mode="json", by_alias=True, exclude_none=True),
            "parameters": {
                name: params_mgr.parameters_effective[name]
                for name, meta in params_mgr.parameters_meta.items()
                if meta["type"] != "secret" and params_mgr.parameters_effective[name] is not OMIT
            },
        }
        data, applied = TransformatorManager(self.namespace, auth=self.auth).apply(
            [out.raw_data for out in outputs],
            declared=metadata.transformators,
            include_global=include_global,
            context=context,
        )
        for out, value in zip(outputs, data, strict=True):
            out.raw_data = value
            for name, revision in applied:
                out.trace[f"transformator:{name}@{revision}"] = {}

    # ----- extend -----

    def _prepare_extend_fragment(
        self,
        ref: ConfigExtendRefSchema,
        raw_data: Any,
        *,
        source_path: str,
    ) -> Any:
        if ref.key:
            try:
                value = eval_selector(raw_data, ref.key)
            except SelectorLookupError as exc:
                raise CannotResolveConfig(f"Extend key {exc.expr!r} not found in config {source_path!r}") from exc
        else:
            value = raw_data
        if ref.as_:
            return embed_at_path(ref.as_, value)
        if value == []:
            return {}
        return value

    def _record_skipped_extend_source(
        self,
        trace: dict[str, Any],
        resolved_path: str,
        version: str,
    ) -> None:
        trace[f"{resolved_path}@{version}"] = {
            "skipped": True,
            "reason": "not_found",
        }
        self._skipped_optional_extend.append({"path": resolved_path, "ref": version})

    def _resolve_extend_source_outputs(
        self,
        norm: ConfigExtendRefSchema,
        chain: list[str],
        trace: dict[str, Any],
    ) -> list[_ResolvedOutput] | None:
        path, version = parse_ref(norm.path)
        resolved_path = resolve_relative_path(self.base_folder, path)
        status = TreeManager(self.namespace, resolved_path, auth=self.auth).classify_extend_source(version)
        if status == "missing":
            if norm.skip_missing:
                self._record_skipped_extend_source(trace, resolved_path, version)
                return None
            raise CannotResolveConfig(f"Extend source config {resolved_path!r}@{version!r} not found")
        if status == "invalid":
            raise CannotResolveConfig(f"Extend source {resolved_path!r} is not a config")

        sub_mgr = ResolvePipelineManager(
            self.namespace,
            resolved_path,
            version,
            dynamic_params=self.dynamic_params,
            auth=self.auth,
            no_creds=self.no_creds,
            defer_output_naming=True,
        )
        sub_items = sub_mgr.resolve_data_only(chain=chain)
        self._participants.extend(sub_mgr._participants)
        self._skipped_optional_extend.extend(sub_mgr._skipped_optional_extend)
        ref_trace: dict[str, Any] = {}
        if norm.key is not None:
            ref_trace["key"] = norm.key
        if norm.as_ is not None:
            ref_trace["as"] = norm.as_
        trace_entry = self._collect_trace(sub_items)
        if ref_trace:
            trace_entry = {**trace_entry, **ref_trace}
        trace[sub_mgr._trace_key()] = trace_entry
        outputs: list[_ResolvedOutput] = []
        for item in sub_items:
            fragment = self._prepare_extend_fragment(
                norm,
                item["data"],
                source_path=resolved_path,
            )
            outputs.append(
                _ResolvedOutput(
                    name_template=item.get("name_template"),
                    name_owner=item.get("name_owner"),
                    version=sub_mgr.version_obj.version,
                    format="yaml",
                    data_text=None,
                    raw_data=fragment,
                    trace=item["trace"],
                )
            )
        return outputs

    def _apply_extend(
        self,
        extend: ConfigExtendSchema,
        outputs: list[_ResolvedOutput],
        chain: list[str],
        trace: dict[str, Any],
        *,
        generating_name_template: str | None,
        generating_owner: NameOwnerContext,
    ) -> list[_ResolvedOutput]:
        assert len(outputs) == 1, "extend operates on this config's single output"
        current = outputs[0]
        current_data = current.raw_data
        mode = extend.mode

        if mode == "replicate" and len(extend.configs) == 1:
            norm = normalize_extend_ref(extend.configs[0])
            path, version = parse_ref(norm.path)
            resolved_path = resolve_relative_path(self.base_folder, path)
            status = TreeManager(self.namespace, resolved_path, auth=self.auth).classify_extend_source(version)
            if status == "missing" and norm.skip_missing:
                self._record_skipped_extend_source(trace, resolved_path, version)
                return []

        patch_value = json_path(current_data, extend.by) if extend.by else current_data

        if mode == "zip":
            if not isinstance(patch_value, list):
                raise CannotResolveConfig(f"extend mode 'zip' requires by={extend.by!r} to resolve to a list")
            if len(patch_value) != len(extend.configs):
                raise CannotResolveConfig(
                    f"extend 'zip' length mismatch: {len(extend.configs)} configs vs "
                    f"{len(patch_value)} items at {extend.by!r}"
                )
            zip_outputs: list[_ResolvedOutput] = []
            for i, ref in enumerate(extend.configs):
                norm = normalize_extend_ref(ref)
                resolved_outputs = self._resolve_extend_source_outputs(norm, chain, trace)
                if resolved_outputs is None:
                    continue
                if len(resolved_outputs) != 1:
                    raise CannotResolveConfig(
                        f"extend mode 'zip' requires each config to resolve to exactly one output "
                        f"({norm.path!r} produced {len(resolved_outputs)})"
                    )
                b = resolved_outputs[0]
                zip_merged = deep_merge(b.raw_data, patch_value[i])
                output = _ResolvedOutput(
                    name_template=b.name_template,
                    name_owner=b.name_owner,
                    version=b.version,
                    format="yaml",
                    data_text=None,
                    raw_data=strip_omit(zip_merged),
                    trace=trace,
                )
                if not self.defer_output_naming:
                    self._finalize_output_name(output)
                zip_outputs.append(output)
            return zip_outputs

        # Resolve each entry — each may itself expand to multiple outputs.
        base_outputs: list[_ResolvedOutput] = []
        for ref in extend.configs:
            norm = normalize_extend_ref(ref)
            resolved_outputs = self._resolve_extend_source_outputs(norm, chain, trace)
            if resolved_outputs is None:
                continue
            base_outputs.extend(resolved_outputs)

        if mode == "stack":
            merged: Any = {}
            for b in base_outputs:
                merged = deep_merge(merged, b.raw_data)
            merged = deep_merge(merged, current_data)
            current.raw_data = strip_omit(merged)
            current.name_template = generating_name_template
            current.name_owner = generating_owner
            if not self.defer_output_naming:
                self._finalize_output_name(current)
            return [current]

        if mode == "broadcast":
            results: list[_ResolvedOutput] = []
            for b in base_outputs:
                merged = deep_merge(b.raw_data, patch_value)
                output = _ResolvedOutput(
                    name_template=b.name_template,
                    name_owner=b.name_owner,
                    version=b.version,
                    format="yaml",
                    data_text=None,
                    raw_data=strip_omit(merged),
                    trace=trace,
                )
                if not self.defer_output_naming:
                    self._finalize_output_name(output)
                results.append(output)
            return results

        if mode == "replicate":
            if len(base_outputs) != 1:
                raise CannotResolveConfig("extend mode 'replicate' requires exactly one config in configs")
            if not isinstance(patch_value, list):
                raise CannotResolveConfig(f"extend mode 'replicate' requires by={extend.by!r} to resolve to a list")
            base = base_outputs[0]
            results = []
            for patch in patch_value:
                merged = deep_merge(base.raw_data, patch)
                output = _ResolvedOutput(
                    name_template=base.name_template,
                    name_owner=base.name_owner,
                    version=base.version,
                    format="yaml",
                    data_text=None,
                    raw_data=strip_omit(merged),
                    trace=trace,
                )
                if not self.defer_output_naming:
                    self._finalize_output_name(output)
                results.append(output)
            return results

        raise CannotResolveConfig(f"Unsupported extend mode {mode!r}")

    @staticmethod
    def _collect_trace(items: list[dict[str, Any]]) -> dict[str, Any]:
        merged: dict[str, Any] = {}
        for item in items:
            merged.update(item.get("trace") or {})
        return merged

    # ----- render -----

    def _load_render_templates(
        self,
        render: ConfigRenderSchema,
        trace: dict[str, Any],
    ) -> list[tuple[str, str, int, str]]:
        """Load template bodies referenced by ``render.templates``."""
        templates: list[tuple[str, str, int, str]] = []
        for ref in render.templates:
            path, version = parse_ref(ref)
            resolved_path = resolve_relative_path(self.base_folder, path)
            version_obj = self.load_render_template(resolved_path, version)
            trace[f"{resolved_path}@{version_obj.version}"] = {}
            tmpl_item = TreeManager(self.namespace, resolved_path, auth=None).get_item("template")
            cr_stamp = ChangeRequestManager.cache_stamp_for(tmpl_item, version) if tmpl_item is not None else None
            self._participants.append(
                CacheParticipant(
                    kind="template",
                    path=resolved_path,
                    ref=version,
                    version=version_obj.version,
                    cr_stamp=cr_stamp,
                )
            )
            templates.append((ref, resolved_path, version_obj.version, version_obj.data))
        return templates

    def _render_one_output(
        self,
        render: ConfigRenderSchema,
        output: _ResolvedOutput,
        templates: list[tuple[str, str, int, str]],
        env,
        trace: dict[str, Any],
    ) -> list[_ResolvedOutput]:
        """Render ``templates`` against one resolved config output."""
        data = output.raw_data

        if render.mode == "broadcast":
            if render.by:
                bucket = json_path(data, render.by)
                if not isinstance(bucket, list):
                    raise CannotResolveConfig(f"render mode 'broadcast' with by={render.by!r} requires a list")
                merged_ctx: Any = {}
                for entry in bucket:
                    merged_ctx = deep_merge(merged_ctx, entry)
                contexts = [merged_ctx] * len(templates)
            else:
                contexts = [data] * len(templates)
            render_pairs = list(zip(templates, contexts))
        elif render.mode == "zip":
            if render.by is None:
                raise CannotResolveConfig("render mode 'zip' requires by")
            bucket = json_path(data, render.by)
            if not isinstance(bucket, list):
                raise CannotResolveConfig(f"render mode 'zip' requires by={render.by!r} to resolve to a list")
            if len(bucket) != len(templates):
                raise CannotResolveConfig(
                    f"render 'zip' length mismatch: {len(templates)} templates vs "
                    f"{len(bucket)} entries at {render.by!r}"
                )
            render_pairs = list(zip(templates, bucket))
        elif render.mode == "replicate":
            if len(templates) != 1:
                raise CannotResolveConfig("render mode 'replicate' requires exactly one template")
            if render.by is None:
                raise CannotResolveConfig("render mode 'replicate' requires by")
            bucket = json_path(data, render.by)
            if not isinstance(bucket, list):
                raise CannotResolveConfig(f"render mode 'replicate' requires by={render.by!r} to resolve to a list")
            render_pairs = [(templates[0], ctx) for ctx in bucket]
        else:
            raise CannotResolveConfig(f"Unsupported render mode {render.mode!r}")

        results: list[_ResolvedOutput] = []
        for (_orig_ref, tmpl_path, tmpl_version, body), ctx in render_pairs:
            try:
                rendered = env.from_string(body).render(**(ctx if isinstance(ctx, Mapping) else {"_": ctx}))
            except TemplateError as exc:
                raise TemplateRenderError(f"Template {tmpl_path}@{tmpl_version} render failed: {exc}") from exc

            name = tmpl_path.split("/")[-1]
            first_line, _, rest = rendered.partition("\n")
            m = self._OCMO_NAME_HEADER.match(first_line)
            if m:
                name = m.group(1).strip()
                rendered = rest
            elif output.name_template is not None:
                name = output.name

            results.append(
                _ResolvedOutput(
                    name=name,
                    version=output.version,
                    format="raw",
                    data_text=rendered,
                    raw_data=rendered,
                    trace=trace,
                    rendered=True,
                )
            )
        return results

    def _apply_render(
        self,
        render: ConfigRenderSchema,
        outputs: list[_ResolvedOutput],
        chain: list[str],
        trace: dict[str, Any],
    ) -> list[_ResolvedOutput]:
        """Render each resolved config output (e.g. from extend broadcast/zip/replicate)."""
        if not outputs:
            return []

        templates = self._load_render_templates(render, trace)
        env = make_template_environment()

        results: list[_ResolvedOutput] = []
        for output in outputs:
            results.extend(self._render_one_output(render, output, templates, env, trace))
        return results

    # ----- cast -----

    def _effective_cast(self, metadata_cast: ConfigCastSchema | None) -> tuple[str, dict[str, Any]]:
        meta_dict = (
            {
                "format": metadata_cast.format,
                "options": dict(metadata_cast.options or {}),
            }
            if metadata_cast is not None
            else None
        )
        return effective_cast(self.cast_override, self.cast_options_override, meta_dict)
