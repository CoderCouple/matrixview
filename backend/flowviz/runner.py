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
import time
from functools import cache
from typing import Any

MAX_CODE_CHARS = 4000
MAX_STATEMENTS = 80
MAX_VARS = 12
MAX_TENSOR_ELEMENTS = 2_000_000
SHOW_VALUES_UP_TO = 1024  # larger tensors are sent as a heatmap preview instead of values
PREVIEW_MAX = 256  # preview images are at most this many rows/cols (sampled beyond)


def _preview(td: Any) -> dict | None:
    """A big tensor as a heatmap image: one byte per (sampled) cell, 0..255 over min..max.

    The tensor is viewed as (all leading dims × last-but-one, last), so 3-D+
    tensors become their tiles stacked vertically; `tileRows` marks the seams.
    """
    import base64

    import torch

    try:
        if td.numel() == 0 or td.is_complex():
            return None
        t = td.detach().to("cpu", torch.float32)
        rank = t.dim()
        cols = t.shape[-1] if rank >= 1 else 1
        rows = t.numel() // max(cols, 1)
        t = t.reshape(rows, cols)
        finite = t[torch.isfinite(t)]  # colour range from the whole tensor, not just the sample
        lo = float(finite.min()) if finite.numel() else 0.0
        hi = float(finite.max()) if finite.numel() else 0.0
        rstep = -(-rows // PREVIEW_MAX)
        cstep = -(-cols // PREVIEW_MAX)
        t = t[::rstep, ::cstep]
        span = hi - lo or 1.0
        q = ((torch.nan_to_num(t, nan=lo, posinf=hi, neginf=lo) - lo) / span * 255).round().clamp(0, 255).to(torch.uint8)
        return {
            "rows": int(q.shape[0]),
            "cols": int(q.shape[1]),
            "data": base64.b64encode(q.contiguous().numpy().tobytes()).decode("ascii"),
            "min": lo,
            "max": hi,
            "rowStep": int(rstep),
            "colStep": int(cstep),
            "tileRows": int(td.shape[-2]) if rank >= 3 else None,
        }
    except Exception:  # a preview is a nicety; never fail the run over it
        return None
TIMEOUT_S = 6.0
CPU_LIMIT_S = 8
MEMORY_LIMIT = 1_500_000_000  # Linux only


class Rejected(Exception):
    """Code that is not allowed to run (-> HTTP 400)."""


# ---- validation --------------------------------------------------------------------------

ALLOWED_NODES = (
    ast.Module, ast.Expr, ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Import, ast.ImportFrom, ast.alias,
    ast.For, ast.While, ast.If, ast.Break, ast.Continue, ast.Pass, ast.FunctionDef, ast.Return,
    ast.arguments, ast.arg, ast.Lambda,
    ast.ListComp, ast.GeneratorExp, ast.DictComp, ast.SetComp, ast.comprehension,
    ast.Call, ast.keyword, ast.Attribute, ast.Name, ast.Constant, ast.List, ast.Tuple, ast.Dict,
    ast.Set, ast.Subscript, ast.Slice, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.IfExp,
    ast.Starred, ast.JoinedStr, ast.FormattedValue, ast.Load, ast.Store,
    ast.operator, ast.unaryop, ast.cmpop, ast.boolop,
)
MAX_TOTAL_STATEMENTS = 300
MAX_STEPS = 400
ANIMATION_MAX_ELEMENTS = 400  # total input elements for a step's op animation (the tracer's limit)
ANIMATION_BUDGET_S = 1.5  # total time a run may spend building op animations
RECURSION_LIMIT = 600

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
    if sum(isinstance(n, ast.stmt) for n in ast.walk(tree)) > MAX_TOTAL_STATEMENTS:
        raise Rejected(f"more than {MAX_TOTAL_STATEMENTS} statements in total")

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
        elif isinstance(node, ast.FunctionDef):
            if node.name.startswith("_") or node.name in DENY_NAMES:
                raise bad(node, f"function name '{node.name}'")
            if node.decorator_list:
                raise bad(node, "decorators")
            if getattr(node, "type_params", None):
                raise bad(node, "type parameters")
        elif isinstance(node, ast.arg):
            if node.arg.startswith("_") or node.arg in DENY_NAMES:
                raise bad(node, f"parameter name '{node.arg}'")
        elif isinstance(node, ast.For):
            _check_target(node.target, bad)
        elif isinstance(node, ast.comprehension):
            if node.is_async:
                raise bad(node, "async comprehensions")
            _check_target(node.target, bad)
        elif isinstance(node, ast.AnnAssign):
            if not isinstance(node.target, ast.Name):
                raise bad(node, "this kind of annotated assignment")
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


USER_FILE = "<user code>"
RESULT_NAME = "mv_result_"  # hidden: bare expression statements are assigned here so we can show them


def _child(conn, code: str) -> None:
    """Runs in the sandbox process; streams ("step", dict) then ("done", error, stdout)."""
    _limit_resources()
    import torch

    torch.set_num_threads(1)
    torch.manual_seed(0)
    sys.setrecursionlimit(RECURSION_LIMIT)
    stdout = io.StringIO()
    error = None
    try:
        _trace_run(code, stdout, lambda step: conn.send(("step", step)))
    except _StepError as e:
        error = {"line": e.line, "message": e.message}
    except Exception as e:  # anything unexpected in our own code
        error = {"line": None, "message": f"{type(e).__name__}: {e}"}
    finally:
        sys.settrace(None)
    conn.send(("done", error, stdout.getvalue()))
    conn.close()


class _StepError(Exception):
    def __init__(self, line: int | None, message: str):
        self.line, self.message = line, message


class _StepLimit(Exception):
    pass


SIMPLE_STMTS = (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.Return, ast.Pass, ast.Break, ast.Continue)
COMPREHENSIONS = (ast.ListComp, ast.GeneratorExp, ast.DictComp, ast.SetComp)


class _Lines:
    """Static facts about the user's source, by line number."""

    def __init__(self, tree: ast.Module, code: str):
        self.lines = code.splitlines()
        self.simple: dict[int, ast.stmt] = {}  # every line covered by a simple statement
        self.header: dict[int, ast.stmt] = {}  # first line of compound statements
        self.has_comp: set[int] = set()
        self.imports: set[int] = set()  # bound by us, never shown as steps
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                self.imports.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
            if isinstance(node, SIMPLE_STMTS):
                for ln in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                    self.simple.setdefault(ln, node)  # outermost-first walk; simple stmts don't nest
            elif isinstance(node, (ast.For, ast.While, ast.If, ast.FunctionDef)):
                self.header.setdefault(node.lineno, node)
            if isinstance(node, COMPREHENSIONS):
                for ln in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                    self.has_comp.add(ln)

    def stmt(self, line: int) -> ast.stmt | None:
        return self.simple.get(line) or self.header.get(line)

    def source(self, line: int) -> str:
        return self.lines[line - 1].strip() if 0 < line <= len(self.lines) else ""


def _read_names(stmt: ast.stmt | None) -> list[str]:
    """Names a line reads: the RHS of simple statements (+ targets updated in place),
    the iterable of a for-loop, the test of while/if, the value of return."""
    if stmt is None:
        return []
    roots: list[ast.AST] = []
    if isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.Expr, ast.Return)):
        if stmt.value is not None:
            roots.append(stmt.value)
        if isinstance(stmt, ast.Assign):
            roots += [t.value for t in stmt.targets if isinstance(t, ast.Subscript)]
    elif isinstance(stmt, ast.AugAssign):
        roots += [stmt.value, stmt.target]
    elif isinstance(stmt, ast.For):
        roots.append(stmt.iter)
    elif isinstance(stmt, (ast.While, ast.If)):
        roots.append(stmt.test)
    out: list[str] = []
    for root in roots:
        for n in ast.walk(root):
            if isinstance(n, ast.Name) and n.id not in out:
                out.append(n.id)
    return out


def _user_items(d: dict) -> dict:
    """Names worth showing: no private/dunder names, modules or functions."""
    import types

    return {
        k: v
        for k, v in d.items()
        if not k.startswith("_") and k != RESULT_NAME
        and not isinstance(v, (types.ModuleType, types.FunctionType, types.BuiltinFunctionType, type))
    }


def _short(v: Any) -> str:
    import torch

    if isinstance(v, torch.Tensor):
        return f"tensor {_shape_text(v.shape)}"
    r = repr(v)
    return r if len(r) <= 40 else r[:37] + "..."


def _in_range(line: int | None, stmts: list[ast.stmt]) -> bool:
    if line is None or not stmts:
        return False
    return min(s.lineno for s in stmts) <= line <= max((s.end_lineno or s.lineno) for s in stmts)


def _trace_run(code: str, stdout: io.StringIO, emit) -> None:
    import builtins

    import torch
    import torch.nn.functional as F

    from .backends import get_backends

    backend = get_backends()["torch"]
    modules = {"torch": torch, "torch.nn": torch.nn, "torch.nn.functional": F, "math": math}
    tree = ast.parse(code)
    info = _Lines(tree, code)

    def safe_print(*args, sep=" ", end="\n", **_ignored):
        stdout.write(sep.join(str(a) for a in args) + end)

    ns: dict[str, Any] = {
        "__builtins__": {**SAFE_BUILTINS, "print": safe_print, "__import__": builtins.__import__},
        "__name__": "usercode",
    }

    class Prepare(ast.NodeTransformer):
        """Bind imports ourselves (never executed) and capture bare expression values."""

        def visit_Import(self, node):
            for a in node.names:
                if a.asname:
                    ns[a.asname] = modules[a.name]
                else:
                    ns[a.name.split(".")[0]] = modules[a.name.split(".")[0]]
            return ast.copy_location(ast.Pass(), node)

        def visit_ImportFrom(self, node):
            mod = modules[node.module]
            for a in node.names:
                ns[a.asname or a.name] = getattr(mod, a.name)
            return ast.copy_location(ast.Pass(), node)

        def visit_Expr(self, node):
            if _is_print(node.value):
                return node
            return ast.copy_location(ast.Assign(targets=[ast.Name(RESULT_NAME, ast.Store())], value=node.value), node)

    prepared = ast.fix_missing_locations(Prepare().visit(tree))
    code_obj = compile(prepared, USER_FILE, "exec")

    memory = MemoryTracker(backend)
    pending: dict[int, dict] = {}  # id(frame) -> the line it is executing
    prev_vars: dict[int, dict] = {}  # id(frame) -> fingerprints for new/changed/same
    state = {"steps": 0, "out": 0, "dead": False, "anim_time": 0.0}

    def is_user(f) -> bool:
        return f.f_code.co_filename == USER_FILE and (f.f_code.co_name == "<module>" or not f.f_code.co_name.startswith("<"))

    def user_stack(f) -> list:
        stack = []
        while f is not None:
            if is_user(f):
                stack.append(f)
            f = f.f_back
        return stack[::-1]

    def frame_ns(f) -> dict:
        return f.f_globals if f.f_code.co_name == "<module>" else f.f_locals

    def lookup(f, name):
        loc = frame_ns(f)
        if name in loc:
            return loc[name]
        return f.f_globals.get(name)

    def new_pending(f, line: int) -> dict:
        stmt = info.stmt(line)
        names = _read_names(stmt)
        values = {n: lookup(f, n) for n in names}
        before = {n: tuple(v.shape) for n, v in values.items() if isinstance(v, torch.Tensor)}
        plan = None
        if state["anim_time"] < ANIMATION_BUDGET_S:
            try:
                plan = _plan_op_call(stmt, lambda n: lookup(f, n), backend)
            except Exception:  # planning is best-effort; never break the run
                plan = None
        return {"frame": f, "line": line, "stmt": stmt, "reads": memory.reads(list(values.values())), "before": before, "plan": plan}

    def snapshot(kind: str, p: dict, current, next_line: int | None = None, ret: Any = _MISSING) -> None:
        if state["steps"] >= MAX_STEPS:
            raise _StepLimit()
        stack = user_stack(current)
        frames_out, mem_frames = [], []
        for fr in stack:
            items = _user_items(frame_ns(fr))
            is_mod = fr.f_code.co_name == "<module>"
            result, rname = _MISSING, "_"
            if fr is p["frame"] and kind == "line" and isinstance(p["stmt"], ast.Expr) and not _is_print(p["stmt"].value):
                result = frame_ns(fr).get(RESULT_NAME, _MISSING)
            if kind == "return" and fr is current:
                result, rname = ret, "return"
            for name, v in list(items.items()) + ([(rname, result)] if result is not _MISSING else []):
                if isinstance(v, torch.Tensor) and v.numel() > MAX_TENSOR_ELEMENTS:
                    raise _StepError(p["line"], f"Tensor '{name}' has {v.numel():,} elements; the limit is {MAX_TENSOR_ELEMENTS:,}.")
            vars_, prev_vars[id(fr)] = _snapshot(items, prev_vars.get(id(fr), {}), backend, result, rname)
            name = "<module>" if is_mod else fr.f_code.co_name
            frames_out.append({"name": name, "line": p["line"] if fr is p["frame"] else fr.f_lineno, "vars": vars_})
            extra = [(rname, result)] if result is not _MISSING else []
            mem_frames.append(("" if is_mod else name, items, extra))

        printed = stdout.getvalue()[state["out"]:]
        state["out"] = len(stdout.getvalue())
        stmt, line, f = p["stmt"], p["line"], p["frame"]
        merged = {**f.f_globals, **frame_ns(f)}
        if kind == "call":
            callee = current
            argn = callee.f_code.co_argcount + callee.f_code.co_kwonlyargcount
            args = ", ".join(f"{n}={_short(callee.f_locals.get(n))}" for n in callee.f_code.co_varnames[:argn])
            explanation = f"Call {callee.f_code.co_name}({args}) — step into the function."
            op = None
        elif kind == "return":
            explanation = f"Return {_short(ret)} from {current.f_code.co_name}()."
            op = None
        else:
            explanation = _explain_line(stmt, merged, p["before"], backend, printed, next_line)
            op = _op_of(_as_simple(stmt), merged, backend) if isinstance(stmt, SIMPLE_STMTS) else None
        animation = op_call = None
        if kind == "line" and p.get("plan") and state["anim_time"] < ANIMATION_BUDGET_S:
            t0 = time.perf_counter()
            animation, op_call = _run_plan(p["plan"], _line_result(stmt, f, frame_ns), backend)
            state["anim_time"] += time.perf_counter() - t0
        end = (stmt.end_lineno or line) if isinstance(stmt, SIMPLE_STMTS) and stmt.lineno == line else line
        emit({
            "index": state["steps"],
            "line": line,
            "endLine": end,
            "source": "\n".join(info.source(ln) for ln in range(line, end + 1)),
            "explanation": explanation,
            "op": op,
            "vars": frames_out[-1]["vars"] if frames_out else [],
            "output": printed,
            "frames": frames_out,
            "memory": memory.step(mem_frames, p["reads"]),
            "animation": animation,
            "opCall": op_call,
        })
        state["steps"] += 1

    def global_trace(frame, event, arg):
        if state["dead"] or event != "call" or not is_user(frame):
            return None
        # Leaving a line for a call: show the call, keep the caller's line pending.
        caller = next((f for f in reversed(user_stack(frame.f_back)) if id(f) in pending), None) if frame.f_back else None
        if caller is not None and frame.f_code.co_name != "<module>":
            snapshot("call", pending[id(caller)], frame)
        return local_trace

    def local_trace(frame, event, arg):
        if state["dead"]:
            return None
        if event == "line":
            line = frame.f_lineno
            p = pending.get(id(frame))
            if line in info.imports:
                if p is not None:
                    snapshot("line", pending.pop(id(frame)), frame, next_line=line)
                return local_trace
            stmt = info.stmt(line)
            # Still inside the same simple statement (multi-line, or an inlined comprehension looping).
            if p is not None and stmt is p["stmt"] and isinstance(stmt, SIMPLE_STMTS) and (line != p["line"] or line in info.has_comp):
                return local_trace
            if p is not None:
                snapshot("line", p, frame, next_line=line)
            pending[id(frame)] = new_pending(frame, line)
        elif event == "exception":
            state["dead"] = True  # no try/except in user code: the error ends the run
            return None
        elif event == "return":
            p = pending.pop(id(frame), None)
            if p is not None:
                snapshot("line", p, frame, next_line=None)
            if frame.f_code.co_name != "<module>":
                snapshot("return", {"frame": frame, "line": frame.f_lineno, "stmt": info.stmt(frame.f_lineno), "reads": []}, frame, ret=arg)
            prev_vars.pop(id(frame), None)
        return local_trace

    sys.settrace(global_trace)
    try:
        exec(code_obj, ns)
    except _StepLimit:
        raise _StepError(None, f"Stopped after {MAX_STEPS} steps — reduce loop sizes.") from None
    except _StepError:
        raise
    except Exception as e:
        tb, line = e.__traceback__, None
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == USER_FILE:
                line = tb.tb_lineno
            tb = tb.tb_next
        if isinstance(e, RecursionError):
            raise _StepError(line, "RecursionError: too many nested calls.") from None
        raise _StepError(line, f"{type(e).__name__}: {e}") from None
    finally:
        sys.settrace(None)


# ---- per-step op animation ------------------------------------------------------------------

BINOP_OPS = {ast.MatMult: "matmul", ast.Mult: "mul", ast.Add: "add", ast.Sub: "sub", ast.Div: "div", ast.Pow: "pow"}
METHOD_ALIASES = {"view": "reshape", "t": "transpose"}
KW_ALIASES = {"axis": "dim", "keepdims": "keepdim"}
OPERAND_NODES = (ast.Name, ast.Constant, ast.Subscript, ast.Slice, ast.Tuple, ast.UnaryOp, ast.USub, ast.UAdd, ast.Attribute, ast.Load)
ANIM_DTYPES = {"float32", "float64", "int64", "int32", "bool"}


def _eval_operand(node: ast.AST, lookup) -> Any:
    """Value of a side-effect-free operand (names, constants, subscripts, .T/.mT), or None."""
    for n in ast.walk(node):
        if not isinstance(n, OPERAND_NODES):
            return None
        if isinstance(n, ast.Attribute) and n.attr not in ("T", "mT"):
            return None
    names = {n.id: lookup(n.id) for n in ast.walk(node) if isinstance(n, ast.Name)}
    try:
        expr = ast.fix_missing_locations(ast.Expression(body=node))
        return eval(compile(expr, "<operand>", "eval"), {"__builtins__": {}}, names)
    except Exception:
        return None


def _param_value(node: ast.AST, lookup) -> Any:
    try:
        v = ast.literal_eval(node)
    except (ValueError, SyntaxError, TypeError):
        if not isinstance(node, ast.Name):
            raise ValueError("not a literal")
        v = lookup(node.id)
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    if isinstance(v, (tuple, list)) and all(isinstance(x, (int, float, bool)) for x in v):
        return list(v)
    raise ValueError("unsupported parameter value")


def _plan_op_call(stmt: ast.stmt | None, lookup, backend) -> dict | None:
    """Map a line to a catalog op call: {"op", "inputs": {name: (source, tensor clone)}, "params"}."""
    import torch
    import torch.nn.functional as F

    value = None
    if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
        value = stmt.value
    elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name) and stmt.value is not None:
        value = stmt.value
    elif isinstance(stmt, ast.Expr) and not _is_print(stmt.value):
        value = stmt.value
    elif isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
        value = ast.BinOp(left=ast.Name(stmt.target.id, ast.Load()), op=stmt.op, right=stmt.value)
    if value is None:
        return None

    tensors: list[tuple[str, Any]] = []  # (source, tensor) in input order
    params: dict[str, Any] = {}
    op = None

    if isinstance(value, ast.BinOp) and type(value.op) in BINOP_OPS:
        op = BINOP_OPS[type(value.op)]
        left, right = _eval_operand(value.left, lookup), _eval_operand(value.right, lookup)
        if op == "pow":
            if not isinstance(left, torch.Tensor) or not isinstance(right, (int, float)) or isinstance(right, bool):
                return None
            tensors = [(ast.unparse(value.left), left)]
            params = {"exponent": float(right)}
        else:
            if not any(isinstance(v, torch.Tensor) for v in (left, right)):
                return None
            ref = left if isinstance(left, torch.Tensor) else right
            for node, v in ((value.left, left), (value.right, right)):
                if isinstance(v, torch.Tensor):
                    tensors.append((ast.unparse(node), v))
                elif isinstance(v, (int, float)) and not isinstance(v, bool) and op != "matmul":
                    tensors.append((ast.unparse(node), torch.tensor(v, dtype=ref.dtype if ref.is_floating_point() or isinstance(v, int) else torch.float32)))
                else:
                    return None
    elif isinstance(value, ast.Attribute) and value.attr in ("T", "mT"):
        base = _eval_operand(value.value, lookup)
        if not isinstance(base, torch.Tensor) or (value.attr == "T" and base.dim() != 2) or base.dim() < 2:
            return None
        op = "transpose"
        tensors = [(ast.unparse(value.value), base)]
        params = {"dim0": 0, "dim1": 1} if value.attr == "T" else {"dim0": -2, "dim1": -1}
    elif isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
        attr = value.func.attr
        base_node = value.func.value
        base = lookup(base_node.id) if isinstance(base_node, ast.Name) else None
        if base is torch or base is F:
            op = METHOD_ALIASES.get(attr, attr) if attr == "t" else attr
        else:
            receiver = _eval_operand(base_node, lookup)
            if not isinstance(receiver, torch.Tensor):
                return None
            op = METHOD_ALIASES.get(attr, attr)
            tensors.append((ast.unparse(base_node), receiver))
        if op not in backend.ops:
            return None
        positional: list[Any] = []
        for arg in value.args:
            if isinstance(arg, ast.Starred):
                return None
            if isinstance(arg, (ast.List, ast.Tuple)):
                items = [_eval_operand(e, lookup) for e in arg.elts]
                if items and all(isinstance(t, torch.Tensor) for t in items):
                    tensors += [(ast.unparse(e), t) for e, t in zip(arg.elts, items)]
                    continue
            v = _eval_operand(arg, lookup)
            if isinstance(v, torch.Tensor):
                tensors.append((ast.unparse(arg), v))
            else:
                positional.append(_param_value(arg, lookup))
        for kw in value.keywords:
            if kw.arg is None:
                return None
            if isinstance(_eval_operand(kw.value, lookup), torch.Tensor):
                return None
            params[KW_ALIASES.get(kw.arg, kw.arg)] = _param_value(kw.value, lookup)
        spec = backend.ops[op]
        if attr == "t":
            if positional or tensors[0][1].dim() != 2:
                return None
            params = {"dim0": 0, "dim1": 1}
        remaining = [prm for prm in spec.params if prm.name not in params]
        if positional:
            if len(remaining) == 1 and remaining[0].kind == "int_list":
                params[remaining[0].name] = positional[0] if len(positional) == 1 and isinstance(positional[0], list) else positional
            elif len(positional) <= len(remaining):
                params.update({prm.name: v for prm, v in zip(remaining, positional)})
            else:
                return None
        for prm in spec.params:  # torch's default for an omitted optional dim is "all dims"
            if prm.name not in params and prm.kind == "optional_int":
                params[prm.name] = None
        if any(name not in {prm.name for prm in spec.params} for name in params):
            return None
    else:
        return None

    spec = backend.ops.get(op)
    if spec is None or len(tensors) != len(spec.inputs):
        return None
    if sum(t.numel() for _, t in tensors) > ANIMATION_MAX_ELEMENTS:
        return None
    clones = []
    for (src, t), arg in zip(tensors, spec.inputs):
        dt = str(t.dtype).removeprefix("torch.")
        if dt not in ANIM_DTYPES:
            return None
        clones.append((arg.name, src, t.detach().clone()))
    return {"op": op, "inputs": clones, "params": params}


def _line_result(stmt: ast.stmt | None, f, frame_ns) -> Any:
    """The value a line produced: its assigned name, or a bare expression's value."""
    ns = frame_ns(f)
    if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
        name = stmt.targets[0].id
    elif isinstance(stmt, (ast.AnnAssign, ast.AugAssign)) and isinstance(stmt.target, ast.Name):
        name = stmt.target.id
    elif isinstance(stmt, ast.Expr):
        name = RESULT_NAME
    else:
        return _MISSING
    return ns[name] if name in ns else f.f_globals.get(name, _MISSING)


def _run_plan(plan: dict, actual: Any, backend) -> tuple[dict | None, dict | None]:
    """Replay the planned call through the catalog and keep it only if it reproduces the line."""
    import numpy as np
    import torch

    rng = torch.get_rng_state()
    try:
        inputs = {
            name: {"values": t.tolist(), "shape": list(t.shape), "dtype": str(t.dtype).removeprefix("torch.")}
            for name, _, t in plan["inputs"]
        }
        result = backend.run(plan["op"], inputs, plan["params"], 0)
    except Exception:
        return None, None
    finally:
        torch.set_rng_state(rng)

    expected = [actual] if isinstance(actual, torch.Tensor) else list(actual) if isinstance(actual, (tuple, list)) else None
    outs = [t for t in result["tensors"] if t["role"] == "output"]
    if not expected or len(expected) != len(outs) or not all(isinstance(e, torch.Tensor) for e in expected):
        return None, None
    for t, e in zip(outs, expected):
        e = e.detach()
        if list(e.shape) != t["shape"]:
            return None, None
        got = np.array([np.nan if v is None else v for v in t["data"]], dtype=np.float64)
        for k, sp in t["special"].items():
            got[int(k)] = float(sp)
        want = e.to(torch.float64).reshape(-1).numpy() if e.dtype != torch.bool else e.reshape(-1).numpy().astype(np.float64)
        if not np.allclose(got, want, rtol=1e-4, atol=1e-5, equal_nan=True):
            return None, None
    op_call = {"op": plan["op"], "inputs": {name: src for name, src, _ in plan["inputs"]}, "params": plan["params"]}
    return result, op_call


def _as_simple(stmt: ast.stmt) -> ast.stmt:
    """AnnAssign -> Assign so the statement helpers handle it."""
    if isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
        return ast.Assign(targets=[stmt.target], value=stmt.value, lineno=stmt.lineno)
    return stmt


def _explain_line(stmt: ast.stmt | None, ns: dict, before: dict, backend, printed: str, next_line: int | None) -> str:
    if stmt is None:
        return "Runs this line."
    if isinstance(stmt, ast.For):
        if _in_range(next_line, stmt.body):
            names = [n.id for n in ast.walk(stmt.target) if isinstance(n, ast.Name)]
            values = ", ".join(f"{n} = {_short(ns.get(n))}" for n in names)
            return f"Loop: {values}."
        return "Loop finished — no more items."
    if isinstance(stmt, ast.While):
        return "Condition is True — run the loop body." if _in_range(next_line, stmt.body) else "Condition is False — leave the loop."
    if isinstance(stmt, ast.If):
        if _in_range(next_line, stmt.body):
            return "Condition is True."
        return "Condition is False — take the else branch." if _in_range(next_line, stmt.orelse) else "Condition is False."
    if isinstance(stmt, ast.FunctionDef):
        return f"Define function {stmt.name}({ast.unparse(stmt.args)})."
    if isinstance(stmt, ast.Return):
        return "Evaluate the return value."
    if isinstance(stmt, ast.Break):
        return "Break out of the loop."
    if isinstance(stmt, ast.Continue):
        return "Continue with the next iteration."
    if isinstance(stmt, ast.Pass):
        return "Nothing to do (pass)."
    simple = _as_simple(stmt)
    result = ns.get(RESULT_NAME, _MISSING) if isinstance(stmt, ast.Expr) else _MISSING
    return _explain(simple, ns, before, backend, result, printed)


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


def _snapshot(ns: dict, prev: dict, backend, result_value, result_name: str = "_") -> tuple[list[dict], dict]:
    import torch

    from .core import OpError, TensorData

    entries: list[tuple[str, Any]] = [(k, v) for k, v in ns.items() if k != "__builtins__"]
    if result_value is not _MISSING:
        entries.append((result_name, result_value))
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
        pseudo = result_value is not _MISSING and name == result_name
        if not pseudo:
            now[name] = fp
        status = "new" if pseudo or name not in prev else ("same" if _same(prev[name], fp) else "changed")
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


# ---- memory ("watching RAM") -------------------------------------------------------------------


class MemoryTracker:
    """Tensor objects and storages reachable from user names, diffed step to step.

    Object ids ("t<k>") and storage ids ("s<k>") are assigned in first-seen
    order and stay stable for the whole run. Every tensor ever seen is kept
    alive here, so neither id() nor storage data pointers can be reused.
    """

    MAX_LIST = 64  # look this far into lists/tuples bound to names

    def __init__(self, backend):
        self.backend = backend
        self.keep: list[Any] = []  # strong refs: no id()/pointer reuse
        self.oid_of: dict[int, str] = {}
        self.sid_of: dict[int, str] = {}
        self.first_oid_of_sid: dict[str, str] = {}
        self.prev_live: dict[str, dict] = {}  # oid -> {"names", "shape", "bytes"}
        self.unborn: set[str] = set()  # ids handed out by reads() before the object was ever reachable
        self.prev_fp: dict[str, Any] = {}  # oid -> fingerprint, for in-place mutation

    def _oid(self, t) -> str:
        key = id(t)
        if key not in self.oid_of:
            self.keep.append(t)
            self.oid_of[key] = f"t{len(self.oid_of) + 1}"
        return self.oid_of[key]

    def _sid(self, t, oid: str) -> str:
        st = t.untyped_storage()
        ptr = st.data_ptr()
        key = ptr if ptr else -id(st)  # empty storages have no pointer
        if key not in self.sid_of:
            self.sid_of[key] = f"s{len(self.sid_of) + 1}"
        sid = self.sid_of[key]
        self.first_oid_of_sid.setdefault(sid, oid)
        return sid

    def _tensors_by_name(self, frames: list[tuple[str, dict, list]]) -> list[tuple[str, Any]]:
        """(qualified name, tensor) for every tensor reachable from any frame's names.
        Non-module frames qualify names as "f:x"; lists/tuples are looked into one level."""
        import torch

        found: list[tuple[str, Any]] = []
        for qual, items, extra in frames:
            for name, v in list(items.items()) + list(extra):
                q = f"{qual}:{name}" if qual else name
                if isinstance(v, torch.Tensor):
                    found.append((q, v))
                elif isinstance(v, (list, tuple)) and len(v) <= self.MAX_LIST:
                    for i, x in enumerate(v):
                        if isinstance(x, torch.Tensor):
                            found.append((f"{q}[{i}]", x))
        return found

    def reads(self, values: list[Any]) -> list[str]:
        """Object ids for the tensors a line reads (given the values of its names)."""
        import torch

        out: list[str] = []
        for v in values:
            tensors = [v] if isinstance(v, torch.Tensor) else (
                [x for x in v if isinstance(x, torch.Tensor)] if isinstance(v, (list, tuple)) and len(v) <= self.MAX_LIST else []
            )
            for t in tensors:
                fresh = id(t) not in self.oid_of
                oid = self._oid(t)
                if fresh:
                    self.unborn.add(oid)
                if oid not in out:
                    out.append(oid)
        return out

    def step(self, frames: list[tuple[str, dict, list]], reads: list[str]) -> dict:
        from .core import OpError, TensorData

        known_before = set(self.oid_of.values()) - self.unborn
        self.unborn = set()
        live: dict[str, dict] = {}
        objs: dict[str, Any] = {}
        for name, t in self._tensors_by_name(frames):
            oid = self._oid(t)
            if oid in live:
                live[oid]["names"].append(name)
                continue
            objs[oid] = t
            live[oid] = {"names": [name]}

        objects, storages_bytes = [], {}
        created, mutated = [], []
        fps: dict[str, Any] = {}
        for oid, t in objs.items():
            td = t.detach()
            sid = self._sid(td, oid)
            sbytes = int(td.untyped_storage().nbytes())
            storages_bytes[sid] = sbytes
            nbytes = int(td.numel() * td.element_size())
            fp = _fingerprint(td)
            fps[oid] = fp
            if oid not in known_before or (oid not in self.prev_live and oid not in self.prev_fp):
                created.append(oid)
            elif oid in self.prev_fp and not _same(self.prev_fp[oid], fp):
                mutated.append(oid)
            names = live[oid]["names"]
            tensor = None
            if td.numel() <= SHOW_VALUES_UP_TO:
                try:
                    arr = self.backend.to_numpy(td)
                    tensor = TensorData.build(oid, "output", names[0], arr, self.backend.dtype_name(td, arr))
                except (OpError, TypeError, ValueError):
                    pass
            preview = _preview(td) if tensor is None else None
            objects.append({
                "oid": oid,
                "storage": sid,
                "shape": list(td.shape),
                "dtype": str(td.dtype).removeprefix("torch."),
                "strides": list(td.stride()),
                "offset": int(td.storage_offset()),
                "bytes": nbytes,
                "storageBytes": sbytes,
                "isView": self.first_oid_of_sid.get(sid) != oid,
                "names": names,
                "tensor": tensor,
                "preview": preview,
            })
            live[oid].update({"shape": list(td.shape), "bytes": nbytes})

        freed = [
            {"oid": oid, "names": info["names"], "shape": info["shape"], "bytes": info["bytes"]}
            for oid, info in self.prev_live.items()
            if oid not in live
        ]
        order = {oid: int(oid[1:]) for oid in live}
        objects.sort(key=lambda o: order[o["oid"]])
        created.sort(key=lambda o: order[o])
        mutated.sort(key=lambda o: order[o])
        sources = {oid: [r for r in reads if r != oid or oid in mutated] for oid in created + mutated}
        sources = {k: v for k, v in sources.items() if v}

        self.prev_live = {oid: info for oid, info in live.items()}
        self.prev_fp = fps
        return {
            "objects": objects,
            "created": created,
            "freed": freed,
            "mutated": mutated,
            "sources": sources,
            "totalBytes": sum(storages_bytes.values()),
            "storages": len(storages_bytes),
        }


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
