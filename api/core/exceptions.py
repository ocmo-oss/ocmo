class NamespaceConflict(Exception):
    pass


class FolderCannotBeExplicitlyCreated(Exception):
    pass


class ConflictPathsDetected(Exception):
    pass


class WrongMoveTargetException(Exception):
    pass


class WrongCopyTargetException(Exception):
    pass


class TreeItemConflict(Exception):
    pass


class VersionNotFound(Exception):
    pass


class ConfigTagAlreadyPointsToDesiredVersion(Exception):
    pass


class ConfigTagDoesntExists(Exception):
    pass


class ReservedTagsCantBeSet(Exception):
    pass


class ActiveTagCannotBeDeleted(Exception):
    pass


class NamespaceActiveTagNotFound(Exception):
    pass


class InvalidResolverToken(Exception):
    pass


class ResolverNamespaceMismatch(Exception):
    """Resolver token is valid but belongs to a different namespace."""

    pass


class ResolverDisabled(Exception):
    """Resolver is disabled; only whoami is permitted."""

    pass


class UnknownCastFormat(Exception):
    pass


class CannotCast(Exception):
    pass


class CannotResolveConfig(Exception):
    pass


class ConfigExtendNotPossible(Exception):
    pass


class UnknownCastOption(Exception):
    pass


class InvalidCastOption(Exception):
    pass


class ParameterError(Exception):
    """Invalid declared parameter, missing reference, or substitution failure."""

    pass


class SecretParameterError(Exception):
    """Failure to resolve a secret parameter (missing secret, field, multi-line value)."""

    pass


class TemplateRenderError(Exception):
    """Runtime Jinja2 rendering failure."""

    pass


class InvalidResolveToken(Exception):
    """Signed artifact download token is missing/invalid/expired."""

    pass


class UploadTooLarge(Exception):
    """Uploaded document exceeds the configured byte limit for its item type."""

    pass


class LockAlreadyExists(Exception):
    """An active lock already exists at this path."""

    pass


class Unauthenticated(Exception):
    """Request carries no valid authentication credential."""

    pass


class PermissionDenied(Exception):
    """Caller lacks the required permission for the requested operation."""

    pass


class CapabilityDenied(Exception):
    """Internal signal that a tree-item capability check failed.

    Not raised to HTTP clients directly. Caught by require_permissions
    (or explicit helpers) and converted to PermissionDenied (403).
    """

    pass


class NotFound(Exception):
    """Resource not found (used to mask auth errors as 404)."""

    pass


class BrokenNamespace(Exception):
    """Namespace is in an inconsistent state (e.g. missing _permissions config or version)."""

    pass


class PathLocked(Exception):
    """A tree mutation was blocked by an active lock on an ancestor path."""

    def __init__(self, lock_path: str, reason: str):
        self.lock_path = lock_path
        self.reason = reason
        super().__init__(f"Path is locked by freeze at '{lock_path}': {reason}")


class PropagationNotConfigured(Exception):
    """Propagation is not configured, disabled, or trigger does not match."""

    pass


class ChangeRequestNotFound(Exception):
    """Change request does not exist or feature is disabled."""

    pass


class ChangeRequestNotApplicable(Exception):
    """Change request cannot be approved, applied, or updated in current state."""

    pass


class ChangeRequestConflict(Exception):
    """Change request policy limit or validation conflict."""

    pass


class TaskError(Exception):
    """Base error for the internal task subsystem."""

    pass


class TaskInspectionUnavailable(TaskError):
    """Valkey-backed inspection is not available (e.g. Django TESTING=1)."""

    def __init__(self) -> None:
        super().__init__("Background task inspection requires Valkey and is unavailable in synchronous test mode")


class TaskNotFound(TaskError):
    def __init__(self, task_id: str):
        self.task_id = task_id
        super().__init__(f"Task not found: {task_id}")


class TaskNotCancellable(TaskError):
    def __init__(self, task_id: str, reason: str):
        self.task_id = task_id
        self.reason = reason
        super().__init__(f"Cannot cancel task {task_id}: {reason}")


class TaskNotRetriable(TaskError):
    def __init__(self, task_id: str, reason: str):
        self.task_id = task_id
        self.reason = reason
        super().__init__(f"Cannot retry task {task_id}: {reason}")


class TaskFailed(TaskError):
    def __init__(self, task_id: str, detail: str):
        self.task_id = task_id
        self.detail = detail
        super().__init__(f"Task {task_id} failed: {detail}")


class WebhookDeliveryError(Exception):
    """Outbound webhook HTTP delivery failed (worker task should fail)."""

    def __init__(self, webhook_id: str, url: str, detail: str) -> None:
        self.webhook_id = webhook_id
        self.url = url
        self.detail = detail
        super().__init__(f"Webhook {webhook_id!r} delivery to {url} failed: {detail}")


class SandboxError(Exception):
    """User transformation or sandbox runtime error."""

    pass


class SandboxTimeout(SandboxError):
    pass


class SandboxLimitExceeded(SandboxError):
    pass


class SandboxUnavailable(SandboxError):
    """The runtime itself is missing or broken; not the author's fault."""

    pass


class TransformatorAlreadyExists(Exception):
    """A transformator with this name already exists in the namespace (409)."""


class TransformatorInvalid(Exception):
    """A transformator body failed validation on save (422)."""

    def __init__(self, messages: list[str]):
        super().__init__("; ".join(messages))
        self.messages = messages


class TransformatorFailed(CannotResolveConfig):
    """A transformator stopped a resolve (422).

    ``messages`` goes to the caller. ``str()`` stays generic because it is stored in the
    audit log and the message raised by the code can contain config values.
    """

    def __init__(self, summary: str, detail: str | None = None):
        super().__init__(summary)
        self.messages = [f"{summary}: {detail}" if detail else summary]


class TransformatorNotEnabled(Exception):
    """Transformators are not enabled for this namespace (404)."""


class TransformatorUnavailable(Exception):
    """Transformators cannot run now: no broker, worker or sandbox runtime (503)."""
