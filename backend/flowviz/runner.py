"""Code runner: execute user PyTorch code statement by statement.

After every top-level statement we snapshot the namespace, so the UI can show
each tensor's shape and values as the code runs.

This runs on a public server, so it is strict:
  1. The source is parsed and checked against an AST allowlist (no loops, defs,
     lambdas, with/try, private `_names`, file/system surfaces of torch, ...).
     Imports are not executed — the allowed modules are bound directly.
  2. Code runs in a separate process (forkserver with torch preloaded) under
     a wall-clock timeout, RLIMIT_CPU and, on Linux, RLIMIT_AS; builtins are
     a small allowlist; tensors larger than MAX_TENSOR_ELEMENTS abort the run.
"""

from __future__ import annotations

import ast
import io
import math
import multiprocessing as mp
import sys
from functools import cache
from typing import Any

MAX_CODE_CHARS = 4000
MAX_STATEMENTS = 80
MAX_VARS = 12
MAX_TENSOR_ELEMENTS = 2_000_000
SHOW_VALUES_UP_TO = 1024  # larger tensors are sent with shape only
TIMEOUT_S = 6.0
CPU_LIMIT_S = 8
MEMORY_LIMIT = 1_500_000_000  # Linux only


class Rejected(Exception):
    """Code that is not allowed to run (-> HTTP 400)."""


# ---- validation --------------------------------------------------------------------------

ALLOWED_NODES = (
    ast.Module, ast.Expr, ast.Assign, ast.AugAssign, ast.Import, ast.ImportFrom, ast.alias,
    ast.Call, ast.keyword, ast.Attribute, ast.Name, ast.Constant, ast.List, ast.Tuple, ast.Dict,
    ast.Set, ast.Subscript, ast.Slice, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.IfExp,
    ast.Starred, ast.JoinedStr, ast.FormattedValue, ast.Load, ast.Store,
    ast.operator, ast.unaryop, ast.cmpop, ast.boolop,
)

# name -> what the statement binds; nothing else can be imported
IMPORTABLE = {"torch", "torch.nn", "torch.nn.functional", "math"}

DENY_NAMES = {
    "open", "eval", "exec", "compile", "getattr", "setattr", "delattr", "globals", "locals", "vars",
    "dir", "input", "breakpoint", "help", "type", "object", "super", "memoryview", "exit", "quit",
    "os", "sys", "subprocess", "builtins", "importlib", "classmethod", "staticmethod", "property",
}

DENY_ATTRS = {
    # torch IO / system / compilation surfaces
    "load", "save", "hub", "utils", "ops", "jit", "compile", "compiler", "cuda", "mps", "xpu",
    "distributed", "multiprocessing", "backends", "classes", "library", "package", "onnx",
    "profiler", "export", "from_file", "serialization", "fx", "cpp", "testing", "overrides",
    # storage / memory / raw pointers
    "storage", "untyped_storage", "typed_storage", "data_ptr", "share_memory_", "pin_memory",
    # numpy escape hatches (x.numpy() is allowed)
    "tofile", "dump", "dumps", "ctypes", "fromfile", "memmap", "lib",
    # callable-taking hooks
    "register_hook", "register_post_accumulate_grad_hook", "apply_", "map_", "map2_",
}

ASSIGNABLE_ATTRS = {"requires_grad"}


def _deny_attr(attr: str) -> bool:
    return attr.startswith("_") or attr in DENY_ATTRS or attr.startswith("set_")


def validate(code: str) -> ast.Module:
    if len(code) > MAX_CODE_CHARS:
        raise Rejected(f"code is longer than {MAX_CODE_CHARS} characters")
    tree = ast.parse(code)  # SyntaxError is reported to the user as a normal error
    if len(tree.body) > MAX_STATEMENTS:
        raise Rejected(f"more than {MAX_STATEMENTS} statements")

    def bad(node: ast.AST, reason: str) -> Rejected:
        return Rejected(f"{reason} (line {getattr(node, 'lineno', '?')})")

    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            raise bad(node, f"{type(node).__name__.lower()} statements/expressions are not supported")
        if isinstance(node, ast.Name):
            if node.id.startswith("_") or node.id in DENY_NAMES:
                raise bad(node, f"name '{node.id}'")
        elif isinstance(node, ast.Attribute):
            if _deny_attr(node.attr):
                raise bad(node, f"attribute '.{node.attr}'")
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name not in IMPORTABLE:
                    raise bad(node, f"import of '{a.name}' (only torch, torch.nn, torch.nn.functional, math)")
        elif isinstance(node, ast.ImportFrom):
            if node.level or node.module not in IMPORTABLE:
                raise bad(node, f"import from '{node.module}'")
            for a in node.names:
                if a.name == "*" or _deny_attr(a.name):
                    raise bad(node, f"import of '{a.name}'")
        elif isinstance(node, (ast.Assign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                _check_target(t, bad)
        elif isinstance(node, ast.keyword) and node.arg and node.arg.startswith("_"):
            raise bad(node, f"keyword '{node.arg}'")
    return tree


def _check_target(t: ast.AST, bad) -> None:
    if isinstance(t, ast.Name):
        return
    if isinstance(t, (ast.Tuple, ast.List)):
        for e in t.elts:
            _check_target(e.value if isinstance(e, ast.Starred) else e, bad)
        return
    if isinstance(t, ast.Subscript):
        return
    if isinstance(t, ast.Attribute) and t.attr in ASSIGNABLE_ATTRS:
        return
    raise bad(t, "this kind of assignment target")


# ---- the sandboxed child ----------------------------------------------------------------

SAFE_BUILTINS = {
    n: __builtins__[n] if isinstance(__builtins__, dict) else getattr(__builtins__, n)
    for n in ("len", "range", "list", "tuple", "int", "float", "bool", "str", "abs", "min", "max",
              "sum", "round", "isinstance", "enumerate", "zip", "dict", "True", "False", "None")
    if (n in __builtins__ if isinstance(__builtins__, dict) else hasattr(__builtins__, n))
}


def _limit_resources() -> None:
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT_S, CPU_LIMIT_S + 1))
        if sys.platform.startswith("linux"):
            resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
    except (ImportError, ValueError, OSError):
        pass


def _child(conn, code: str) -> None:
    """Runs in the sandbox process; streams ("step", dict) then ("done", error, stdout)."""
    _limit_resources()
    import torch

    torch.set_num_threads(1)
    torch.manual_seed(0)
    stdout = io.StringIO()
    error = None
    try:
        tree = ast.parse(code)
        for step in _run(tree, code, stdout):
            conn.send(("step", step))
    except _StepError as e:
        error = {"line": e.line, "message": e.message}
    except Exception as e:  # anything unexpected in our own code
        error = {"line": None, "message": f"{type(e).__name__}: {e}"}
    conn.send(("done", error, stdout.getvalue()))
    conn.close()


class _StepError(Exception):
    def __init__(self, line: int | None, message: str):
        self.line, self.message = line, message


def _run(tree: ast.Module, code: str, stdout: io.StringIO):
    import torch
    import torch.nn.functional as F

    from .backends import get_backends

    backend = get_backends()["torch"]
    modules = {"torch": torch, "torch.nn": torch.nn, "torch.nn.functional": F, "math": math}
    step_out = io.StringIO()

    def safe_print(*args, sep=" ", end="\n", **_ignored):
        text = sep.join(str(a) for a in args) + end
        step_out.write(text)
        stdout.write(text)

    import builtins

    # torch's C code imports lazily through the *calling* frame's builtins, so the
    # real __import__ must be present. User code can never reach it: validate()
    # rejects every `_`-prefixed name/attribute, and user imports are bound by us.
    ns: dict[str, Any] = {"__builtins__": {**SAFE_BUILTINS, "print": safe_print, "__import__": builtins.__import__}}
    prev: dict[str, Any] = {}
    lines = code.splitlines()
    index = 0

    for stmt in tree.body:
        if isinstance(stmt, ast.Import):
            for a in stmt.names:
                if a.asname:
                    ns[a.asname] = modules[a.name]
                else:
                    ns[a.name.split(".")[0]] = modules[a.name.split(".")[0]]
            continue
        if isinstance(stmt, ast.ImportFrom):
            mod = modules[stmt.module]
            for a in stmt.names:
                ns[a.asname or a.name] = getattr(mod, a.name)
            continue

        before = {k: (tuple(v.shape) if isinstance(v, torch.Tensor) else None) for k, v in ns.items() if k != "__builtins__"}
        step_out.seek(0)
        step_out.truncate()
        result_value = _MISSING
        try:
            if isinstance(stmt, ast.Expr) and not _is_print(stmt.value):
                result_value = eval(compile(ast.Expression(stmt.value), "<code>", "eval"), ns)
            else:
                exec(compile(ast.Module([stmt], type_ignores=[]), "<code>", "exec"), ns)
        except Exception as e:
            raise _StepError(stmt.lineno, f"{type(e).__name__}: {e}") from None

        for name, v in list(ns.items()):
            if isinstance(v, torch.Tensor) and v.numel() > MAX_TENSOR_ELEMENTS:
                raise _StepError(stmt.lineno, f"Tensor '{name}' has {v.numel():,} elements; the limit is {MAX_TENSOR_ELEMENTS:,}.")
        if isinstance(result_value, torch.Tensor) and result_value.numel() > MAX_TENSOR_ELEMENTS:
            raise _StepError(stmt.lineno, f"Result has {result_value.numel():,} elements; the limit is {MAX_TENSOR_ELEMENTS:,}.")

        vars_, prev = _snapshot(ns, prev, backend, result_value)
        yield {
            "index": index,
            "line": stmt.lineno,
            "endLine": getattr(stmt, "end_lineno", stmt.lineno) or stmt.lineno,
            "source": "\n".join(lines[stmt.lineno - 1 : (stmt.end_lineno or stmt.lineno)]).strip(),
            "explanation": _explain(stmt, ns, before, backend, result_value, step_out.getvalue()),
            "op": _op_of(stmt, ns, backend),
            "vars": vars_,
            "output": step_out.getvalue(),
        }
        index += 1


_MISSING = object()


def _is_print(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print"


def _is_plain(v: Any, depth: int = 0) -> bool:
    if isinstance(v, (bool, int, float, str)):
        return not isinstance(v, str) or len(v) <= 300
    if isinstance(v, (list, tuple)) and depth < 3 and len(v) <= 100:
        return all(_is_plain(x, depth + 1) for x in v)
    return False


def _fingerprint(v: Any):
    import torch

    if isinstance(v, torch.Tensor):
        t = v.detach()
        if t.numel() <= 100_000:
            return ("t", tuple(t.shape), str(t.dtype), t.cpu().clone())
        return ("t", tuple(t.shape), str(t.dtype), float(t.float().sum()))
    return ("v", repr(v))


def _same(a, b) -> bool:
    """Same kind, shape, dtype and values (NaN equals NaN)."""
    import torch

    if a[0] != b[0]:
        return False
    if a[0] == "v":
        return a[1] == b[1]
    if a[1] != b[1] or a[2] != b[2]:
        return False
    x, y = a[3], b[3]
    if isinstance(x, torch.Tensor) and isinstance(y, torch.Tensor):
        if x.is_floating_point() or x.is_complex():
            return bool(torch.allclose(x, y, rtol=0, atol=0, equal_nan=True))
        return bool(torch.equal(x, y))
    return x == y


def _snapshot(ns: dict, prev: dict, backend, result_value) -> tuple[list[dict], dict]:
    import torch

    from .core import OpError, TensorData

    entries: list[tuple[str, Any]] = [(k, v) for k, v in ns.items() if k != "__builtins__"]
    if result_value is not _MISSING:
        entries.append(("_", result_value))
    now: dict[str, Any] = {}
    new_or_changed, same = [], []
    k = 0
    for name, v in entries:
        if isinstance(v, torch.Tensor):
            kind = "tensor"
        elif _is_plain(v):
            kind = "value"
        else:
            continue
        fp = _fingerprint(v)
        if name != "_":
            now[name] = fp
        status = "new" if name == "_" or name not in prev else ("same" if _same(prev[name], fp) else "changed")
        entry: dict[str, Any] = {"name": name, "status": status, "kind": kind, "tensor": None, "shape": None, "dtype": None}
        if kind == "tensor":
            t = v.detach()
            entry["shape"] = list(t.shape)
            entry["dtype"] = str(t.dtype).removeprefix("torch.")
            if t.numel() <= SHOW_VALUES_UP_TO:
                try:
                    arr = backend.to_numpy(t)
                    entry["tensor"] = TensorData.build(f"v{k}", "output", name, arr, backend.dtype_name(t, arr))
                except (OpError, TypeError, ValueError):
                    pass
            k += 1
        r = repr(v)
        entry["repr"] = r if len(r) <= 300 else r[:297] + "..."
        (same if status == "same" else new_or_changed).append(entry)
    return (new_or_changed + same)[:MAX_VARS], now


# ---- explanations ------------------------------------------------------------------------

BINOP_WORDS = {
    ast.Add: ("add", "+", "Elementwise addition"),
    ast.Sub: ("sub", "−", "Elementwise subtraction"),
    ast.Mult: ("mul", "×", "Elementwise multiplication"),
    ast.Div: ("div", "÷", "Elementwise division"),
    ast.Pow: ("pow", "**", "Elementwise power"),
    ast.MatMult: ("matmul", "@", "Matrix product"),
    ast.FloorDiv: (None, "//", "Elementwise floor division"),
    ast.Mod: (None, "%", "Elementwise remainder"),
}


def _shape_text(shape) -> str:
    shape = tuple(shape)
    return f"({', '.join(map(str, shape))}{',' if len(shape) == 1 else ''})"


def _dotted(node: ast.AST) -> list[str] | None:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return parts[::-1]
    return None


def _qualname(call: ast.Call, ns: dict) -> tuple[str | None, Any]:
    """('torch.matmul' | 'torch.nn.functional.relu' | 'torch.Tensor.reshape', callable) or (None, None)."""
    import torch

    parts = _dotted(call.func)
    if not parts:
        # A method on an expression, e.g. torch.arange(6.).reshape(2, 3).
        if isinstance(call.func, ast.Attribute) and hasattr(torch.Tensor, call.func.attr):
            return f"torch.Tensor.{call.func.attr}", getattr(torch.Tensor, call.func.attr)
        return None, None
    base = ns.get(parts[0])
    if isinstance(base, type(torch)):  # a module: torch, F, math
        mod_name = base.__name__
        obj: Any = base
        for p in parts[1:]:
            obj = getattr(obj, p, None)
        return ".".join([mod_name, *parts[1:]]), obj
    if isinstance(base, torch.Tensor) and len(parts) == 2:
        return f"torch.Tensor.{parts[1]}", getattr(torch.Tensor, parts[1], None)
    return None, None


@cache
def _summary(qualname: str) -> str:
    from .syntax import parse_docstring

    if not qualname.startswith("torch."):
        return ""
    import torch
    import torch.nn.functional as F

    obj: Any = {"torch": torch, "torch.nn.functional": F}.get(qualname.rsplit(".", 1)[0])
    if qualname.startswith("torch.Tensor."):
        obj = torch.Tensor
    elif obj is None:
        obj = torch
        for p in qualname.split(".")[1:-1]:
            obj = getattr(obj, p, None)
    fn = getattr(obj, qualname.rsplit(".", 1)[1], None) if obj is not None else None
    if fn is None:
        return ""
    try:
        text = parse_docstring(fn, qualname)["summary"]
    except Exception:
        return ""
    first = text.split(". ")[0].strip().rstrip(".")
    if first.lower().startswith("see ") and qualname.startswith("torch.Tensor."):
        return _summary(f"torch.{qualname.rsplit('.', 1)[1]}")  # "See `torch.sum`" -> use that
    return first + "." if first else ""


def _tensor_names_shapes(nodes: list[ast.AST], ns_before_shapes: dict) -> list[str]:
    out = []
    for n in nodes:
        if isinstance(n, ast.Name) and ns_before_shapes.get(n.id) is not None:
            out.append(f"{n.id} {_shape_text(ns_before_shapes[n.id])}")
    return out


def _targets_text(stmt: ast.stmt, ns: dict, result_value) -> str:
    import torch

    names: list[str] = []
    if isinstance(stmt, ast.Assign):
        for t in stmt.targets:
            if isinstance(t, ast.Name):
                names.append(t.id)
            elif isinstance(t, (ast.Tuple, ast.List)):
                names += [e.id for e in t.elts if isinstance(e, ast.Name)]
    elif isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
        names.append(stmt.target.id)
    parts = []
    for n in names:
        v = ns.get(n)
        if isinstance(v, torch.Tensor):
            parts.append(f"{n} {_shape_text(v.shape)}, {v.numel()} value{'s' if v.numel() != 1 else ''}")
        elif v is not None and _is_plain(v):
            r = repr(v)
            parts.append(f"{n} = {r if len(r) <= 60 else r[:57] + '...'}")
    if not names and isinstance(result_value, torch.Tensor):
        parts.append(f"result {_shape_text(result_value.shape)}, {result_value.numel()} values")
    elif not names and result_value is not _MISSING and _is_plain(result_value):
        r = repr(result_value)
        parts.append(f"result = {r if len(r) <= 60 else r[:57] + '...'}")
    return "; ".join(parts)


def _explain(stmt: ast.stmt, ns: dict, before: dict, backend, result_value, printed: str) -> str:
    value = stmt.value if isinstance(stmt, (ast.Assign, ast.Expr, ast.AugAssign)) else None
    out = _targets_text(stmt, ns, result_value)
    arrow = f" → {out}." if out else "."

    if isinstance(stmt, ast.Expr) and _is_print(stmt.value):
        shown = printed.strip().splitlines()[0] if printed.strip() else ""
        return f"Prints {shown!r}." if shown else "Prints a blank line."

    if isinstance(stmt, ast.Assign) and any(isinstance(t, ast.Subscript) for t in stmt.targets):
        t = next(t for t in stmt.targets if isinstance(t, ast.Subscript))
        base = _dotted(t.value)
        name = base[0] if base else "the tensor"
        return f"Writes into {ast.unparse(t)} in place — {name} keeps its shape{_shape_suffix(ns.get(name))}."

    if isinstance(stmt, ast.AugAssign):
        word = BINOP_WORDS.get(type(stmt.op), (None, "?", "Update"))[2]
        return f"{word} in place ({ast.unparse(stmt)}){arrow}"

    if isinstance(value, ast.BinOp) and type(value.op) in BINOP_WORDS:
        _, sym, word = BINOP_WORDS[type(value.op)]
        ins = _tensor_names_shapes([value.left, value.right], before)
        shapes = [before.get(n.id) for n in (value.left, value.right) if isinstance(n, ast.Name) and before.get(n.id) is not None]
        bc = " (shapes differ, so the smaller one is broadcast)" if len(shapes) == 2 and shapes[0] != shapes[1] and sym != "@" else ""
        lhs = f": {f' {sym} '.join(ins)}" if ins else ""
        return f"{word}{lhs}{bc}{arrow}"

    if isinstance(value, ast.Subscript):
        base = _dotted(value.value)
        src = f"{base[0]} {_shape_text(before[base[0]])}" if base and before.get(base[0]) is not None else ast.unparse(value.value)
        return f"Indexing {src} with [{ast.unparse(value.slice)}] selects part of it{arrow}"

    if isinstance(value, ast.Call):
        qual, _ = _qualname(value, ns)
        if qual:
            summary = _summary(qual)
            recv = []
            if qual.startswith("torch.Tensor.") and isinstance(value.func, ast.Attribute):
                recv = _tensor_names_shapes([value.func.value], before)
            ins = recv + _tensor_names_shapes(list(value.args), before)
            inputs = f" Input{'s' if len(ins) > 1 else ''}: {', '.join(ins)}." if ins else ""
            output = f" Output: {out}." if out else ""
            return f"{qual} — {summary or 'called.'}{inputs}{output}".strip()
        if isinstance(value.func, ast.Name):
            return f"Calls {value.func.id}(){arrow}"

    if isinstance(stmt, ast.Expr) and isinstance(value, ast.Name):
        return f"Shows {value.id}{arrow}"
    if isinstance(value, (ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Set)):
        return f"Sets a plain Python value{arrow}"
    return f"Runs `{ast.unparse(stmt)}`{arrow}"


def _shape_suffix(v) -> str:
    import torch

    return f" {_shape_text(v.shape)}" if isinstance(v, torch.Tensor) else ""


def _op_of(stmt: ast.stmt, ns: dict, backend) -> str | None:
    value = stmt.value if isinstance(stmt, (ast.Assign, ast.Expr, ast.AugAssign)) else None
    if isinstance(stmt, ast.AugAssign) or isinstance(value, ast.BinOp):
        op = stmt.op if isinstance(stmt, ast.AugAssign) else value.op
        name = BINOP_WORDS.get(type(op), (None,))[0]
        return name if name in backend.ops else None
    if isinstance(value, ast.Call):
        qual, _ = _qualname(value, ns)
        if qual:
            last = qual.rsplit(".", 1)[1]
            return last if last in backend.ops else None
    return None


# ---- entry point -----------------------------------------------------------------------------


@cache
def _context():
    """forkserver with torch preloaded: each run forks a fresh, cheap child."""
    methods = mp.get_all_start_methods()
    if "forkserver" in methods:
        ctx = mp.get_context("forkserver")
        ctx.set_forkserver_preload(["torch", "flowviz.runner", "flowviz.backends"])
        return ctx
    return mp.get_context("spawn")


def execute(code: str, timeout: float = TIMEOUT_S) -> dict:
    """Validate and run `code`; raises Rejected for unsafe code."""
    try:
        validate(code)
    except SyntaxError as e:
        return {"steps": [], "error": {"line": e.lineno, "message": f"SyntaxError: {e.msg}"}, "stdout": ""}

    ctx = _context()
    parent, child = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(child, code), daemon=True)
    proc.start()
    child.close()

    import time

    steps: list[dict] = []
    error = None
    stdout = ""
    deadline = time.monotonic() + timeout
    finished = False
    try:
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or not parent.poll(left):
                error = {"line": None, "message": f"Timed out after {timeout:g} s — the code took too long to run."}
                break
            try:
                msg = parent.recv()
            except EOFError:
                error = error or {"line": None, "message": "The code stopped unexpectedly (it may have used too much memory or CPU)."}
                break
            if msg[0] == "step":
                steps.append(msg[1])
            else:
                _, error, stdout = msg
                finished = True
                break
    finally:
        if not finished and proc.is_alive():
            proc.kill()
        proc.join(timeout=1)
        parent.close()
    return {"steps": steps, "error": error, "stdout": stdout}
