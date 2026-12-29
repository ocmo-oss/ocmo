"""What transformator code may use. Shared by the save-time validator (host) and the guest.

The WASI sandbox is the security boundary; these rules give early, readable feedback and keep
one transformator from tampering with the interpreter shared by the others in the same job.
"""

from __future__ import annotations

import ast
from types import CodeType

PARAMETERS = ("config", "context")
HEADER = f"def transform({', '.join(PARAMETERS)}):"
MAX_BODY_BYTES = 64 * 1024
# print() output kept by a test run; during a resolve it is discarded.
MAX_PRINT_BYTES = 64 * 1024

ALLOWED_MODULES = frozenset(
    {
        # text
        "re",
        "string",
        "textwrap",
        "difflib",
        "fnmatch",
        "shlex",
        "unicodedata",
        "html",
        # data formats
        "json",
        "csv",
        "tomllib",
        "configparser",
        "base64",
        "binascii",
        # numbers and dates
        "math",
        "decimal",
        "fractions",
        "statistics",
        "datetime",
        "calendar",
        # collections and functions
        "copy",
        "collections",
        "itertools",
        "functools",
        "operator",
        # network values, no I/O
        "urllib.parse",
        "ipaddress",
        # hashes and ids
        "hashlib",
        "hmac",
        "uuid",
        # partial (see ONLY_MEMBERS)
        "io",
        "os",
        "os.path",
    }
)

# Modules exposing just these members.
ONLY_MEMBERS: dict[str, frozenset[str]] = {
    "io": frozenset({"StringIO", "BytesIO"}),
    # Path string handling only: nothing that reads the environment, the file system or processes.
    "os": frozenset({"path", "sep", "extsep", "curdir", "pardir", "linesep"}),
    "os.path": frozenset(
        {"join", "split", "splitext", "basename", "dirname", "normpath", "commonpath", "isabs", "relpath"}
    ),
    "shlex": frozenset({"split", "quote", "join"}),
    # uuid1/uuid4 are random; resolve results are cached, so they would be misleading.
    "uuid": frozenset({"UUID", "uuid3", "uuid5", "NAMESPACE_DNS", "NAMESPACE_URL", "NAMESPACE_OID", "NAMESPACE_X500"}),
}

# Members that reach attributes by string, touch files, or change state shared between transformators.
HIDDEN_MEMBERS: dict[str, frozenset[str]] = {
    "calendar": frozenset({"main"}),
    "csv": frozenset({"register_dialect", "unregister_dialect", "field_size_limit"}),
    "decimal": frozenset({"setcontext"}),
    "functools": frozenset({"update_wrapper", "wraps"}),
    "hashlib": frozenset({"file_digest"}),
    "operator": frozenset({"attrgetter", "methodcaller"}),
    "string": frozenset({"Formatter"}),
}

SAFE_BUILTINS = (
    "abs all any ascii bin bool bytearray bytes callable chr complex dict divmod enumerate filter float "
    "format frozenset hex int isinstance issubclass iter len list map max min next oct ord pow range repr "
    "reversed round set slice sorted str sum tuple zip "
    "ArithmeticError AssertionError AttributeError Exception ImportError IndexError KeyError LookupError "
    "NotImplementedError OverflowError RecursionError RuntimeError StopIteration TypeError UnicodeError "
    "ValueError ZeroDivisionError"
).split()

_UNAVAILABLE_NAMES = frozenset(
    "breakpoint compile delattr eval exec getattr globals input locals open setattr vars".split()
)
# Frame, code and traceback attributes lead to the interpreter internals without any underscore.
_BLOCKED_ATTR_PREFIXES = ("_", "gi_", "cr_", "ag_", "f_", "tb_", "co_")
_BLOCKED_ATTRS = frozenset({"mro"})
_ASSIGNABLE_ATTRS = frozenset({"optionxform"})
_FORBIDDEN_NODES: dict[type, str] = {
    ast.ClassDef: "Classes are not allowed",
    ast.AsyncFunctionDef: "async is not allowed",
    ast.AsyncFor: "async is not allowed",
    ast.AsyncWith: "async is not allowed",
    ast.Await: "async is not allowed",
    ast.Yield: "yield is not allowed",
    ast.YieldFrom: "yield is not allowed",
    ast.Global: "global is not allowed",
}


def build(body: str, filename: str) -> CodeType:
    """Compile ``body`` as the body of ``transform``; line numbers stay the author's."""
    user = ast.parse(body, filename)
    module = ast.parse(f"{HEADER}\n    pass", filename)
    function = module.body[0]
    assert isinstance(function, ast.FunctionDef)
    function.body = user.body or function.body
    return compile(module, filename, "exec")


def check_body(body: str) -> list[tuple[int | None, str]]:
    """Return ``(line, message)`` problems; an empty list means the body is acceptable."""
    if len(body.encode("utf-8")) > MAX_BODY_BYTES:
        return [(None, f"Body is larger than {MAX_BODY_BYTES} bytes")]
    try:
        tree = ast.parse(body)
        build(body, "<transformator>")
    except SyntaxError as exc:
        return [(exc.lineno, f"Syntax error: {exc.msg}")]
    except (ValueError, RecursionError, MemoryError) as exc:
        return [(None, f"Body cannot be compiled: {type(exc).__name__}")]

    problems: list[tuple[int | None, str]] = []
    bound = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)}
    bound |= {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    for node in ast.walk(tree):
        line = getattr(node, "lineno", None)
        forbidden = _FORBIDDEN_NODES.get(type(node))
        if forbidden:
            problems.append((line, forbidden))
        for name in _identifiers(node):
            if name.startswith("_") and name != "_":
                problems.append((line, f"Names starting with '_' are not allowed: {name}"))
        if isinstance(node, ast.Name):
            if node.id in _UNAVAILABLE_NAMES and node.id not in bound:
                problems.append((line, f"{node.id}() is not available"))
        elif isinstance(node, ast.Attribute):
            problems.extend((line, message) for message in _check_attribute(node.attr))
            if not isinstance(node.ctx, ast.Load) and node.attr not in _ASSIGNABLE_ATTRS:
                problems.append((line, f"Assigning or deleting attributes is not allowed: {node.attr}"))
        elif isinstance(node, ast.MatchClass):
            for attr in node.kwd_attrs:
                problems.extend((line, message) for message in _check_attribute(attr))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            problems.extend((line, message) for message in _check_import(node))
    if not _returns_or_raises(tree):
        problems.append((None, "Write only the function body; it must 'return <config>' or 'raise'"))
    return sorted(set(problems), key=lambda p: (p[0] or 0, p[1]))


def _identifiers(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Name):
        return [node.id]
    if isinstance(node, ast.FunctionDef):
        return [node.name]
    if isinstance(node, ast.arg):
        return [node.arg]
    if isinstance(node, ast.alias):
        return [node.asname] if node.asname else []
    if isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
        return [node.name] if node.name else []
    if isinstance(node, ast.MatchMapping):
        return [node.rest] if node.rest else []
    return []


def _check_attribute(name: str) -> list[str]:
    if name.startswith(_BLOCKED_ATTR_PREFIXES) or name in _BLOCKED_ATTRS:
        return [f"Attribute is not allowed: {name}"]
    return []


def _check_import(node: ast.Import | ast.ImportFrom) -> list[str]:
    if getattr(node, "is_lazy", 0):
        return ["lazy imports are not allowed"]
    if isinstance(node, ast.Import):
        return [f"Import is not allowed: {a.name}" for a in node.names if a.name not in ALLOWED_MODULES]
    module = "." * node.level + (node.module or "")
    names = [a.name for a in node.names]
    if module == "urllib" and set(names) <= {"parse"}:
        return []
    if module not in ALLOWED_MODULES:
        return [f"Import is not allowed: {module}"]
    only = ONLY_MEMBERS.get(module)
    hidden = HIDDEN_MEMBERS.get(module, frozenset())
    return [
        f"Import is not allowed: {module}.{name}"
        for name in names
        if name == "*" or name.startswith("_") or name in hidden or (only is not None and name not in only)
    ]


def _returns_or_raises(tree: ast.Module) -> bool:
    pending: list[ast.AST] = list(tree.body)
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Raise) or (isinstance(node, ast.Return) and node.value is not None):
            return True
        if not isinstance(node, (ast.FunctionDef, ast.Lambda)):
            pending.extend(ast.iter_child_nodes(node))
    return False
