"""Code runner: execute user PyTorch or NumPy code statement by statement.

After every top-level statement we snapshot the namespace, so the UI can show
each tensor's shape and values as the code runs.

This runs on a public server, so it is strict:
  1. The source is parsed and checked against an AST allowlist (no loops, defs,
     with/try, private `_names`, file/system surfaces of torch and numpy, ...).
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
import os
import sys
import time
from functools import cache
from typing import Any

from .runner_libs import LIBS

# The library of the run in progress (the sandbox child runs one; tests default to torch).
LIB = LIBS["torch"]

MAX_CODE_CHARS = 4000
MAX_STATEMENTS = 80
MAX_VARS = 12
MAX_TENSOR_ELEMENTS = 2_000_000
SHOW_VALUES_UP_TO = 1024  # larger tensors are sent as a heatmap preview instead of values
PREVIEW_MAX = 256  # preview images are at most this many rows/cols (sampled beyond)


def _preview(td: Any) -> dict | None:
    """A big array as a heatmap image: one byte per (sampled) cell, 0..255 over min..max.

    The array is viewed as (all leading dims × last-but-one, last), so 3-D+
    arrays become their tiles stacked vertically; `tileRows` marks the seams.
    """
    import base64

    import numpy as np

    try:
        if LIB.numel(td) == 0:
            return None
        a = LIB.to_numpy(td)
        if a.dtype.kind == "c":
            return None
        a = a.astype(np.float32)
        rank = a.ndim
        cols = a.shape[-1] if rank >= 1 else 1
        rows = a.size // max(cols, 1)
        a = a.reshape(rows, cols)
        finite = a[np.isfinite(a)]  # colour range from the whole array, not just the sample
        lo = float(finite.min()) if finite.size else 0.0
        hi = float(finite.max()) if finite.size else 0.0
        rstep = -(-rows // PREVIEW_MAX)
        cstep = -(-cols // PREVIEW_MAX)
        a = a[::rstep, ::cstep]
        span = hi - lo or 1.0
        q = np.clip(np.round((np.nan_to_num(a, nan=lo, posinf=hi, neginf=lo) - lo) / span * 255), 0, 255).astype(np.uint8)
        return {
            "rows": int(q.shape[0]),
            "cols": int(q.shape[1]),
            "data": base64.b64encode(np.ascontiguousarray(q).tobytes()).decode("ascii"),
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
MEMORY_LIMIT = 1_500_000_000  # Linux only: address space the child may add on top of what it already maps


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

# Importable modules come from the run's library (runner_libs.py); nothing else can be imported.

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
    # numpy file / pickle / native surfaces (x.numpy() is allowed)
    "tofile", "dump", "dumps", "ctypes", "fromfile", "memmap", "lib", "core", "ctypeslib", "f2py",
    "loads", "savetxt", "savez", "savez_compressed", "loadtxt", "genfromtxt", "fromregex", "DataSource",
    "ma", "rec", "char", "typing", "info", "source", "lookfor", "show_config", "show_runtime", "get_include",
    # callable-taking hooks
    "register_hook", "register_post_accumulate_grad_hook", "apply_", "map_", "map2_",
    # str.format walks attributes and keys ("{0.f.__globals__[os]}"), past the dunder rule
    "format", "format_map",
    # library self-tests (np.test() runs pytest)
    "test",
}
# The pandas track denies more (read_*/to_* IO, eval/query, options, plotting): runner_libs.PandasLib.deny_attr.

ASSIGNABLE_ATTRS = {"requires_grad", "columns", "index", "name"}


def _deny_attr(attr: str) -> bool:
    return attr.startswith("_") or attr in DENY_ATTRS or attr.startswith("set_")


def validate(code: str, lib: str = "torch") -> ast.Module:
    importable = LIBS[lib].importable
    extra_deny = getattr(LIBS[lib], "deny_attr", None)
    allowed = getattr(LIBS[lib], "allow_attrs", set())  # e.g. pandas' set_index despite the set_ rule

    def denied(attr: str) -> bool:
        return attr not in allowed and (_deny_attr(attr) or bool(extra_deny and extra_deny(attr)))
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
            if denied(node.attr):
                raise bad(node, f"attribute '.{node.attr}'")
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name not in importable:
                    raise bad(node, f"import of '{a.name}' (only {', '.join(sorted(importable))})")
        elif isinstance(node, ast.ImportFrom):
            if node.level or node.module not in importable:
                raise bad(node, f"import from '{node.module}'")
            for a in node.names:
                if a.name == "*" or denied(a.name):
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
            # Relative to what's already mapped (torch alone maps a lot): a fixed cap left children with no
            # room to load a library (pandas, matplotlib) once the preloaded baseline grew.
            with open("/proc/self/statm") as f:
                mapped = int(f.read().split()[0]) * resource.getpagesize()
            limit = mapped + MEMORY_LIMIT
            resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    except (ImportError, ValueError, OSError):
        pass


USER_FILE = "<user code>"
RESULT_NAME = "mv_result_"  # hidden: bare expression statements are assigned here so we can show them


def _child(conn, code: str, lib: str = "torch") -> None:
    """Runs in the sandbox process; streams ("step", dict) then ("done", error, stdout)."""
    global LIB
    _limit_resources()
    LIB = LIBS[lib]
    LIB.setup_child()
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
    if LIB.is_array(v):
        return f"{LIB.noun} {_shape_text(v.shape)}"
    r = repr(v)
    return r if len(r) <= 40 else r[:37] + "..."


def _in_range(line: int | None, stmts: list[ast.stmt]) -> bool:
    if line is None or not stmts:
        return False
    return min(s.lineno for s in stmts) <= line <= max((s.end_lineno or s.lineno) for s in stmts)


def _trace_run(code: str, stdout: io.StringIO, emit) -> None:
    import builtins

    from .backends import get_backends

    backend = get_backends()[LIB.name]
    modules = LIB.modules()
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
        before = {n: tuple(v.shape) for n, v in values.items() if LIB.is_array(v)}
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
            limit = getattr(LIB, "max_elements", MAX_TENSOR_ELEMENTS)
            for name, v in list(items.items()) + ([(rname, result)] if result is not _MISSING else []):
                if LIB.is_array(v) and LIB.numel(v) > limit:
                    raise _StepError(p["line"], f"{LIB.noun.capitalize()} '{name}' has {LIB.numel(v):,} elements; the limit is {limit:,}.")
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
        figures = None
        if hasattr(LIB, "figures"):  # matplotlib: the open figures after this step
            try:
                figures = LIB.figures()
            except RuntimeError as e:
                raise _StepError(line, str(e)) from None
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
            **({"figures": figures} if figures is not None else {}),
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
            if p is not None and stmt is p["stmt"] and isinstance(stmt, SIMPLE_STMTS) and (line != p["line"] or line in info.has_comp or p.get("moved")):
                p["moved"] = True  # back on the first line of a multi-line call is still the same step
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
    is_t = LIB.is_array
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
    if hasattr(LIB, "plan_value"):  # pandas maps method chains onto table ops itself
        return LIB.plan_value(value, lookup, backend)

    tensors: list[tuple[str, Any]] = []  # (source, tensor) in input order
    params: dict[str, Any] = {}
    op = None

    if isinstance(value, ast.BinOp) and type(value.op) in LIB.binops:
        op = LIB.binops[type(value.op)]
        left, right = _eval_operand(value.left, lookup), _eval_operand(value.right, lookup)
        if op in ("pow", "power"):
            if not is_t(left) or not isinstance(right, (int, float)) or isinstance(right, bool):
                return None
            tensors = [(ast.unparse(value.left), left)]
            params = {LIB.pow_param: float(right)}
        else:
            if not any(is_t(v) for v in (left, right)):
                return None
            ref = left if is_t(left) else right
            for node, v in ((value.left, left), (value.right, right)):
                if is_t(v):
                    tensors.append((ast.unparse(node), v))
                elif isinstance(v, (int, float)) and not isinstance(v, bool) and op != "matmul":
                    tensors.append((ast.unparse(node), LIB.scalar_operand(v, ref)))
                else:
                    return None
    elif isinstance(value, ast.Attribute) and value.attr in ("T", "mT"):
        base = _eval_operand(value.value, lookup)
        params = LIB.transpose_params(value.attr, base) if is_t(base) else None
        if params is None:
            return None
        op = "transpose"
        tensors = [(ast.unparse(value.value), base)]
    elif isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
        attr = value.func.attr
        base_node = value.func.value
        base = lookup(base_node.id) if isinstance(base_node, ast.Name) else None
        if LIB.is_module_base(base):
            op = LIB.method_aliases.get(attr, attr) if attr == "t" else attr
        else:
            receiver = _eval_operand(base_node, lookup)
            if not is_t(receiver):
                return None
            op = LIB.method_aliases.get(attr, attr)
            tensors.append((ast.unparse(base_node), receiver))
        if op not in backend.ops:
            return None
        positional: list[Any] = []
        for arg in value.args:
            if isinstance(arg, ast.Starred):
                return None
            if isinstance(arg, (ast.List, ast.Tuple)):
                items = [_eval_operand(e, lookup) for e in arg.elts]
                if items and all(is_t(t) for t in items):
                    tensors += [(ast.unparse(e), t) for e, t in zip(arg.elts, items)]
                    continue
            v = _eval_operand(arg, lookup)
            if is_t(v):
                tensors.append((ast.unparse(arg), v))
            else:
                positional.append(_param_value(arg, lookup))
        for kw in value.keywords:
            if kw.arg is None:
                return None
            if is_t(_eval_operand(kw.value, lookup)):
                return None
            params[LIB.kw_aliases.get(kw.arg, kw.arg)] = _param_value(kw.value, lookup)
        spec = backend.ops[op]
        if attr == "t" and LIB.name == "torch":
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
        for prm in spec.params:  # the default for an omitted optional dim/axis is "all of them"
            if prm.name not in params and prm.kind == "optional_int":
                params[prm.name] = None
        if any(name not in {prm.name for prm in spec.params} for name in params):
            return None
    else:
        return None

    spec = backend.ops.get(op)
    if spec is None or len(tensors) != len(spec.inputs):
        return None
    if sum(LIB.numel(t) for _, t in tensors) > ANIMATION_MAX_ELEMENTS:
        return None
    clones = []
    for (src, t), arg in zip(tensors, spec.inputs):
        if LIB.dtype(t) not in ANIM_DTYPES:
            return None
        clones.append((arg.name, src, LIB.clone(t)))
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

    if hasattr(LIB, "run_plan"):
        return LIB.run_plan(plan, actual, backend)
    rng = LIB.rng_state()  # the catalog run seeds the library; the user's random stream must not move
    try:
        inputs = {
            name: {"values": t.tolist(), "shape": list(t.shape), "dtype": LIB.dtype(t)}
            for name, _, t in plan["inputs"]
        }
        result = backend.run(plan["op"], inputs, plan["params"], 0)
    except Exception:
        return None, None
    finally:
        LIB.set_rng_state(rng)

    expected = LIB.as_outputs(actual) if actual is not _MISSING else None
    outs = [t for t in result["tensors"] if t["role"] == "output"]
    if not expected or len(expected) != len(outs):
        return None, None
    for t, e in zip(outs, expected):
        if list(e.shape) != t["shape"]:
            return None, None
        got = np.array([np.nan if v is None else v for v in t["data"]], dtype=np.float64)
        for k, sp in t["special"].items():
            got[int(k)] = float(sp)
        want = LIB.to_numpy(e).astype(np.float64).reshape(-1)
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
    import numpy as np

    if isinstance(v, np.generic) and v.dtype.kind in "biuf":  # NumPy scalars, e.g. np.sum(x)
        return True
    if isinstance(v, (bool, int, float, str)):
        return not isinstance(v, str) or len(v) <= 300
    if isinstance(v, (list, tuple)) and depth < 3 and len(v) <= 100:
        return all(_is_plain(x, depth + 1) for x in v)
    return False


def _values_data(id: str, name: str, v: Any) -> dict | None:
    """TensorData for an array's values (a table for pandas), or None if it can't be shown."""
    from .core import TensorData

    try:
        if hasattr(LIB, "values_data"):
            return LIB.values_data(id, name, v)
        return TensorData.build(id, "output", name, LIB.to_numpy(v), LIB.dtype(v))
    except Exception:  # odd dtypes, too many cells, ...: show the shape without values
        return None


def _fingerprint(v: Any):
    import numpy as np

    if LIB.is_array(v) and hasattr(LIB, "fingerprint"):
        return LIB.fingerprint(v)
    if LIB.is_array(v):
        a = LIB.to_numpy(v)
        if a.size <= 100_000:
            return ("t", tuple(a.shape), LIB.dtype(v), np.array(a, copy=True))
        return ("t", tuple(a.shape), LIB.dtype(v), float(a.astype(np.float64).sum()))
    return ("v", repr(v))


def _same(a, b) -> bool:
    """Same kind, shape, dtype and values (NaN equals NaN)."""
    import numpy as np

    if a[0] != b[0]:
        return False
    if a[0] == "v":
        return a[1] == b[1]
    if a[1] != b[1] or a[2] != b[2]:
        return False
    x, y = a[3], b[3]
    if a[0] == "p":  # pandas: a deep copy (compared with .equals: values, labels, dtypes) or a hash
        if x is None or y is None or isinstance(x, int) or isinstance(y, int):
            return x == y
        try:
            return type(x) is type(y) and bool(x.equals(y))
        except Exception:
            return False
    if isinstance(x, np.ndarray) and isinstance(y, np.ndarray):
        return bool(np.array_equal(x, y, equal_nan=x.dtype.kind in "fc"))
    return x == y


def _snapshot(ns: dict, prev: dict, backend, result_value, result_name: str = "_") -> tuple[list[dict], dict]:
    entries: list[tuple[str, Any]] = [(k, v) for k, v in ns.items() if k != "__builtins__"]
    if result_value is not _MISSING:
        entries.append((result_name, result_value))
    now: dict[str, Any] = {}
    new_or_changed, same = [], []
    k = 0
    for name, v in entries:
        if LIB.is_array(v):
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
            entry["shape"] = list(v.shape)
            entry["dtype"] = LIB.dtype(v)
            if LIB.numel(v) <= SHOW_VALUES_UP_TO:
                entry["tensor"] = _values_data(f"v{k}", name, v)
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

    def _sid(self, t, oid: str, key: Any = None) -> str:
        if key is None:
            key, _ = LIB.storage(t)
        if key not in self.sid_of:
            self.sid_of[key] = f"s{len(self.sid_of) + 1}"
        sid = self.sid_of[key]
        self.first_oid_of_sid.setdefault(sid, oid)
        return sid

    def _tensors_by_name(self, frames: list[tuple[str, dict, list]]) -> list[tuple[str, Any]]:
        """(qualified name, tensor) for every tensor reachable from any frame's names.
        Non-module frames qualify names as "f:x"; lists/tuples are looked into one level."""
        found: list[tuple[str, Any]] = []
        for qual, items, extra in frames:
            for name, v in list(items.items()) + list(extra):
                q = f"{qual}:{name}" if qual else name
                if LIB.is_array(v):
                    found.append((q, v))
                elif isinstance(v, (list, tuple)) and len(v) <= self.MAX_LIST:
                    for i, x in enumerate(v):
                        if LIB.is_array(x):
                            found.append((f"{q}[{i}]", x))
        return found

    def reads(self, values: list[Any]) -> list[str]:
        """Object ids for the tensors a line reads (given the values of its names)."""
        out: list[str] = []
        for v in values:
            tensors = [v] if LIB.is_array(v) else (
                [x for x in v if LIB.is_array(x)] if isinstance(v, (list, tuple)) and len(v) <= self.MAX_LIST else []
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
        groups: dict[str, tuple[Any, int]] = {}
        if hasattr(LIB, "storage_groups"):  # pandas: objects sharing column buffers form one storage
            try:
                groups = LIB.storage_groups(objs)
            except Exception:
                groups = {}
        for oid, td in objs.items():
            key, sbytes = groups[oid] if oid in groups else LIB.storage(td)
            sid = self._sid(td, oid, key)
            storages_bytes[sid] = sbytes
            nbytes = int(LIB.nbytes(td)) if hasattr(LIB, "nbytes") else int(LIB.numel(td) * LIB.element_size(td))
            fp = _fingerprint(td)
            fps[oid] = fp
            if oid not in known_before or (oid not in self.prev_live and oid not in self.prev_fp):
                created.append(oid)
            elif oid in self.prev_fp and not _same(self.prev_fp[oid], fp):
                mutated.append(oid)
            names = live[oid]["names"]
            tensor = _values_data(oid, names[0], td) if LIB.numel(td) <= SHOW_VALUES_UP_TO else None
            preview = _preview(td) if tensor is None else None
            objects.append({
                "kind": LIB.kind(td) if hasattr(LIB, "kind") else "tensor",
                "oid": oid,
                "storage": sid,
                "shape": list(td.shape),
                "dtype": LIB.dtype(td),
                "strides": LIB.strides(td),
                "offset": LIB.offset(td),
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
    """('torch.matmul' | 'torch.nn.functional.relu' | 'torch.Tensor.reshape' | 'numpy.sum' |
    'numpy.ndarray.reshape', callable) or (None, None)."""
    import types

    if hasattr(LIB, "call_qualname"):  # pandas: method chains (df.groupby(...)[c].sum(), s.str.upper())
        parts = _dotted(call.func)
        if not (parts and isinstance(ns.get(parts[0]), types.ModuleType)):
            try:
                hit = LIB.call_qualname(call, ns.get)
            except Exception:
                hit = None
            if hit:
                return hit
    parts = _dotted(call.func)
    if not parts:
        # A method on an expression, e.g. torch.arange(6.).reshape(2, 3).
        if isinstance(call.func, ast.Attribute):
            return LIB.method_qualname(call.func.attr) or (None, None)
        return None, None
    base = ns.get(parts[0])
    if isinstance(base, types.ModuleType):  # a module: torch, F, np, math
        mod_name = base.__name__
        obj: Any = base
        for p in parts[1:]:
            obj = getattr(obj, p, None)
        return ".".join([mod_name, *parts[1:]]), obj
    if LIB.is_array(base) and len(parts) == 2:
        return LIB.method_qualname(parts[1], base) or (None, None)
    return None, None


@cache
def _summary(qualname: str) -> str:
    from .syntax import parse_docstring

    if not qualname.startswith(f"{LIB.name}."):
        return ""
    fn, fallback = LIB.doc_object(qualname)
    if fn is None:
        return ""
    try:
        text = parse_docstring(fn, qualname)["summary"]
    except Exception:
        return ""
    first = text.split(". ")[0].strip().rstrip(".")
    if fallback and (not first or first.lower().startswith(("see ", "refer to "))):
        return _summary(fallback)  # "See `torch.sum`" / "Refer to `numpy.sum`" -> use that
    return first + "." if first else ""


def _tensor_names_shapes(nodes: list[ast.AST], ns_before_shapes: dict) -> list[str]:
    out = []
    for n in nodes:
        if isinstance(n, ast.Name) and ns_before_shapes.get(n.id) is not None:
            out.append(f"{n.id} {_shape_text(ns_before_shapes[n.id])}")
    return out


def _targets_text(stmt: ast.stmt, ns: dict, result_value) -> str:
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
        if LIB.is_array(v):
            n_el = LIB.numel(v)
            parts.append(f"{n} {_shape_text(v.shape)}, {n_el} value{'s' if n_el != 1 else ''}")
        elif v is not None and _is_plain(v):
            r = repr(v)
            parts.append(f"{n} = {r if len(r) <= 60 else r[:57] + '...'}")
    if not names and LIB.is_array(result_value):
        parts.append(f"result {_shape_text(result_value.shape)}, {LIB.numel(result_value)} values")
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
        name = base[0] if base else f"the {LIB.noun}"
        if LIB.name == "pandas":
            return (f"Sets {ast.unparse(t)} — {name} is now{_shape_suffix(ns.get(name))}. Copy-on-write: only {name} "
                    "changes, even if it shared data with another table (pandas copies the shared part first).")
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
            if qual.startswith(("torch.Tensor.", "numpy.ndarray.", "pandas.DataFrame.", "pandas.Series.")) and isinstance(value.func, ast.Attribute):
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
    return f" {_shape_text(v.shape)}" if LIB.is_array(v) else ""


def _op_of(stmt: ast.stmt, ns: dict, backend) -> str | None:
    value = stmt.value if isinstance(stmt, (ast.Assign, ast.Expr, ast.AugAssign)) else None
    if hasattr(LIB, "op_of"):
        return None if isinstance(stmt, ast.AugAssign) else LIB.op_of(value, ns.get, backend)
    if isinstance(stmt, ast.AugAssign) or isinstance(value, ast.BinOp):
        op = stmt.op if isinstance(stmt, ast.AugAssign) else value.op
        name = LIB.binops.get(type(op))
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
        os.environ.setdefault("MPLBACKEND", "Agg")  # matplotlib (imported by the mpl child) must never open a window
        ctx.set_forkserver_preload(["torch", "flowviz.runner", "flowviz.backends"])
        return ctx
    return mp.get_context("spawn")


def execute(code: str, timeout: float = TIMEOUT_S, lib: str = "torch") -> dict:
    """Validate and run `code` with `lib` ("torch" | "numpy" | "pandas" | "mpl"); raises Rejected for unsafe code."""
    if lib not in LIBS:
        raise Rejected(f"unknown library '{lib}'")
    try:
        validate(code, lib)
    except SyntaxError as e:
        return {"steps": [], "error": {"line": e.lineno, "message": f"SyntaxError: {e.msg}"}, "stdout": ""}

    ctx = _context()
    parent, child = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(child, code, lib), daemon=True)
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
