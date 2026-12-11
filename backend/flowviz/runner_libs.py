"""What the code runner needs to know about each array library.

The runner (runner.py) is library-agnostic: it asks a `Lib` whether a value
is an array, how to read its shape/dtype/storage, which module calls and
operators map onto catalog ops, and how to replay a call safely.
"""

from __future__ import annotations

import ast
import functools
import math
import os
import sys
from typing import Any

import numpy as np


class TorchLib:
    name = "torch"
    importable = {"torch", "torch.nn", "torch.nn.functional", "math"}
    # operator -> catalog op
    binops = {ast.MatMult: "matmul", ast.Mult: "mul", ast.Add: "add", ast.Sub: "sub", ast.Div: "div", ast.Pow: "pow"}
    pow_param = "exponent"
    method_aliases = {"view": "reshape", "t": "transpose"}
    kw_aliases = {"axis": "dim", "keepdims": "keepdim"}
    noun = "tensor"

    def modules(self) -> dict[str, Any]:
        import torch
        import torch.nn.functional as F

        return {"torch": torch, "torch.nn": torch.nn, "torch.nn.functional": F, "math": math}

    def setup_child(self) -> None:
        import torch

        torch.set_num_threads(1)
        torch.manual_seed(0)

    def is_array(self, v: Any) -> bool:
        import torch

        return isinstance(v, torch.Tensor)

    def numel(self, t) -> int:
        return t.numel()

    def ndim(self, t) -> int:
        return t.dim()

    def dtype(self, t) -> str:
        return str(t.dtype).removeprefix("torch.")

    def is_float(self, t) -> bool:
        return t.is_floating_point() or t.is_complex()

    def to_numpy(self, t) -> np.ndarray:
        import torch

        t = t.detach().cpu()
        if t.dtype in (torch.float16, torch.bfloat16):
            t = t.float()
        return t.resolve_conj().resolve_neg().numpy()

    def clone(self, t):
        return t.detach().clone()

    def element_size(self, t) -> int:
        return t.element_size()

    def storage(self, t) -> tuple[Any, int]:
        """(identity key, bytes) of the memory block the array lives in."""
        st = t.untyped_storage()
        ptr = st.data_ptr()
        return (ptr if ptr else -id(st)), int(st.nbytes())

    def strides(self, t) -> list[int]:
        return list(t.stride())

    def offset(self, t) -> int:
        return int(t.storage_offset())

    def scalar_operand(self, v, ref):
        import torch

        return torch.tensor(v, dtype=ref.dtype if ref.is_floating_point() or isinstance(v, int) else torch.float32)

    def transpose_params(self, attr: str, t) -> dict | None:
        if attr == "T" and t.dim() == 2:
            return {"dim0": 0, "dim1": 1}
        if attr == "mT" and t.dim() >= 2:
            return {"dim0": -2, "dim1": -1}
        return None

    def is_module_base(self, base) -> bool:
        import torch
        import torch.nn.functional as F

        return base is torch or base is F

    def method_qualname(self, attr: str, base: Any = None) -> tuple[str, Any] | None:
        import torch

        if hasattr(torch.Tensor, attr):
            return f"torch.Tensor.{attr}", getattr(torch.Tensor, attr)
        return None

    def doc_object(self, qualname: str):
        import torch
        import torch.nn.functional as F

        if qualname.startswith("torch.Tensor."):
            return getattr(torch.Tensor, qualname.rsplit(".", 1)[1], None), f"torch.{qualname.rsplit('.', 1)[1]}"
        obj: Any = {"torch": torch, "torch.nn.functional": F}.get(qualname.rsplit(".", 1)[0])
        if obj is None:
            obj = torch
            for p in qualname.split(".")[1:-1]:
                obj = getattr(obj, p, None)
        return (getattr(obj, qualname.rsplit(".", 1)[1], None) if obj is not None else None), None

    def rng_state(self):
        import torch

        return torch.get_rng_state()

    def set_rng_state(self, s) -> None:
        import torch

        torch.set_rng_state(s)

    def as_outputs(self, actual) -> list | None:
        if self.is_array(actual):
            return [actual]
        if isinstance(actual, (tuple, list)) and all(self.is_array(e) for e in actual):
            return list(actual)
        return None


class NumpyLib:
    name = "numpy"
    importable = {"numpy", "math"}
    binops = {
        ast.MatMult: "matmul", ast.Mult: "multiply", ast.Add: "add", ast.Sub: "subtract",
        ast.Div: "divide", ast.Pow: "power", ast.Mod: "mod",
    }
    pow_param = "p"
    method_aliases = {"flatten": "ravel"}
    kw_aliases: dict[str, str] = {}
    noun = "array"

    def modules(self) -> dict[str, Any]:
        return {"numpy": np, "math": math}

    def setup_child(self) -> None:
        np.random.seed(0)

    def is_array(self, v: Any) -> bool:
        return isinstance(v, np.ndarray)

    def numel(self, t) -> int:
        return int(t.size)

    def ndim(self, t) -> int:
        return t.ndim

    def dtype(self, t) -> str:
        return str(t.dtype)

    def is_float(self, t) -> bool:
        return t.dtype.kind in "fc"

    def to_numpy(self, t) -> np.ndarray:
        return np.asarray(t)

    def clone(self, t):
        return t.copy()

    def element_size(self, t) -> int:
        return t.itemsize

    @staticmethod
    def _root(t) -> np.ndarray:
        """The array that owns the memory (views chain through .base)."""
        while isinstance(t.base, np.ndarray):
            t = t.base
        return t

    def storage(self, t) -> tuple[Any, int]:
        root = self._root(t)
        if root.base is not None:  # memory owned by a non-array (bytes, ...): key on the pointer
            return root.__array_interface__["data"][0], int(root.nbytes)
        return id(root), int(root.nbytes)

    def strides(self, t) -> list[int]:
        return [s // t.itemsize for s in t.strides] if t.itemsize else list(t.strides)

    def offset(self, t) -> int:
        root = self._root(t)
        start = t.__array_interface__["data"][0] - root.__array_interface__["data"][0]
        return start // t.itemsize if t.itemsize else 0

    def scalar_operand(self, v, ref):
        return np.array(v, dtype=ref.dtype if ref.dtype.kind == "f" or isinstance(v, int) else np.float64)

    def transpose_params(self, attr: str, t) -> dict | None:
        if attr == "T" and t.ndim == 2:
            return {"axes": [1, 0]}
        if attr == "mT" and t.ndim >= 2:
            axes = list(range(t.ndim))
            axes[-2], axes[-1] = axes[-1], axes[-2]
            return {"axes": axes}
        return None

    def is_module_base(self, base) -> bool:
        return base is np

    def method_qualname(self, attr: str, base: Any = None) -> tuple[str, Any] | None:
        if hasattr(np.ndarray, attr):
            return f"numpy.ndarray.{attr}", getattr(np.ndarray, attr)
        return None

    def doc_object(self, qualname: str):
        name = qualname.rsplit(".", 1)[1]
        if qualname.startswith("numpy.ndarray."):
            # ndarray method docs say "Refer to numpy.<name>"; prefer the function's summary.
            return getattr(np.ndarray, name, None), (f"numpy.{name}" if hasattr(np, name) else None)
        obj: Any = np
        for p in qualname.split(".")[1:]:
            obj = getattr(obj, p, None)
        return obj, None

    def rng_state(self):
        return np.random.get_state()

    def set_rng_state(self, s) -> None:
        np.random.set_state(s)

    def as_outputs(self, actual) -> list | None:
        if isinstance(actual, np.generic):  # reductions to one value return a NumPy scalar
            return [np.asarray(actual)]
        if self.is_array(actual):
            return [actual]
        if isinstance(actual, (tuple, list)) and all(self.is_array(e) for e in actual):
            return list(actual)
        return None


# ---- pandas ---------------------------------------------------------------------------------
#
# Arrays are DataFrames, Series and Index objects; their values travel as tables
# (tables.table_data). pandas has many file / network / serialization / eval
# surfaces, so the pandas track is locked down in three layers:
#   1. validation (runner.validate): attribute names in PD_DENY, `read_*`, and
#      `to_*` outside PD_SAFE_TO are rejected before anything runs;
#   2. the sandbox child (PandasLib.setup_child -> _harden_pandas): those methods are
#      replaced by stubs that raise, and string function names handed to
#      apply/agg/transform/filter (which pandas resolves with getattr, e.g.
#      df.agg("to_csv", path)) must be public, allowed names;
#   3. an audit hook in the child refuses writes, reads outside the Python
#      installation, sockets, subprocesses, ctypes and unpickling.

# `to_*` methods that only convert in memory.
PD_SAFE_TO = {
    "to_numpy", "to_list", "to_dict", "to_frame", "to_string", "to_series", "to_flat_index",
    "to_records", "to_period", "to_timestamp", "to_datetime", "to_numeric", "to_timedelta", "to_pydatetime",
}
PD_DENY = {
    "eval", "query", "io", "api", "options", "get_option", "option_context", "describe_option",
    "reset_option", "ExcelWriter", "ExcelFile", "HDFStore", "plot", "plotting", "hist", "boxplot",
    "style", "util", "compat", "show_versions", "test", "tests", "conftest", "interchange",
}


def pandas_denied(attr: str) -> bool:
    return (
        attr in PD_DENY
        or attr.startswith("read_")
        or (attr.startswith("to_") and attr not in PD_SAFE_TO)
    )


# numpy module functions that touch files (reachable from pandas' getattr(np, name) fallback).
NP_RUNTIME_BLOCK = (
    "save", "savez", "savez_compressed", "savetxt", "load", "loadtxt", "genfromtxt", "fromfile",
    "fromregex", "memmap", "DataSource", "test", "info", "lookfor", "show_config", "show_runtime",
)
PD_RUNTIME_BLOCK = ("eval", "test", "show_versions", "ExcelWriter", "ExcelFile", "HDFStore")
# Methods that resolve a string argument with getattr: guard the names they are given.
PD_FUNC_METHODS = ("apply", "agg", "aggregate", "transform", "filter", "map", "pipe")
FUNC_KWARGS = ("func", "arg", "aggfunc", "f", "how")


def _bad_func_name(name: str) -> bool:
    from .runner import _deny_attr  # runner imports this module; resolve lazily

    return _deny_attr(name) or pandas_denied(name) or name.startswith("_")


def _check_funcs(v: Any, depth: int = 0) -> None:
    """Refuse string function names that pandas would resolve to a private or blocked attribute."""
    if depth > 4:
        return
    if isinstance(v, str):
        if _bad_func_name(v):
            raise PermissionError(f"'{v}' is not allowed as a function name in the playground")
    elif isinstance(v, (list, tuple)):
        for x in v:
            _check_funcs(x, depth + 1)
    elif isinstance(v, dict):
        for x in v.values():
            _check_funcs(x, depth + 1)


def _guard_method(cls: type, name: str) -> None:
    fn = cls.__dict__.get(name)
    if fn is None or not callable(fn) or getattr(fn, "_mv_guarded", False):
        return

    @functools.wraps(fn)
    def guarded(*args, **kwargs):
        if len(args) > 1:  # args[0] is self
            _check_funcs(args[1])
        for k in FUNC_KWARGS:
            if k in kwargs:
                _check_funcs(kwargs[k])
        if name in ("agg", "aggregate"):  # named aggregation: total=("units", "sum")
            for v in kwargs.values():
                if isinstance(v, tuple) and len(v) == 2:
                    _check_funcs(v[1])
        return fn(*args, **kwargs)

    guarded._mv_guarded = True  # type: ignore[attr-defined]
    setattr(cls, name, guarded)


def _blocked(name: str):
    def stub(*args, **kwargs):
        raise PermissionError(f"'{name}' is not available in the playground (no files, network or eval)")

    stub.__name__ = name
    return stub


def _harden_pandas() -> None:
    """Runs once in the sandbox child, before user code: see the comment above PD_SAFE_TO."""
    import pandas as pd
    from pandas.core import apply as pd_apply
    from pandas.core import resample as pd_resample
    from pandas.core.generic import NDFrame
    from pandas.core.groupby import generic as gb_generic
    from pandas.core.groupby import groupby as gb_groupby
    from pandas.core.window import ewm, expanding, rolling

    def subclasses(c: type) -> list[type]:
        out, todo = [], [c]
        while todo:
            k = todo.pop()
            out.append(k)
            todo += k.__subclasses__()
        return out

    frames = subclasses(NDFrame) + subclasses(pd.Index)
    others = (subclasses(gb_groupby.BaseGroupBy) + subclasses(pd_resample.Resampler)
              + subclasses(rolling.BaseWindow))
    _ = (gb_generic, ewm, expanding)  # imported so their classes are registered as subclasses

    # 1. file / serialization / eval / plotting methods become stubs.
    for cls in frames + others:
        for name in list(vars(cls)):
            if not name.startswith("_") and pandas_denied(name):
                try:
                    setattr(cls, name, _blocked(name))
                except (AttributeError, TypeError):
                    pass
    for cls in (pd.DataFrame, pd.Series):  # repr uses to_string; writing to a file does not
        orig = cls.__dict__["to_string"]

        def to_string(self, buf=None, *args, _orig=orig, **kwargs):
            if buf is not None:
                raise PermissionError("to_string(buf=...) is not available in the playground")
            return _orig(self, None, *args, **kwargs)

        cls.to_string = to_string
    for name in list(vars(pd)):  # readers/writers and eval; submodules and options stay (pandas uses them)
        if (name.startswith(("read_", "to_")) and pandas_denied(name)) or name in PD_RUNTIME_BLOCK:
            setattr(pd, name, _blocked(name))
    for name in NP_RUNTIME_BLOCK:
        if hasattr(np, name):
            setattr(np, name, _blocked(name))

    # 2. string function names passed to apply/agg/transform/filter.
    for cls in frames:
        for name in ("apply", "agg", "aggregate", "transform"):
            _guard_method(cls, name)
    for cls in others:
        for name in PD_FUNC_METHODS:
            _guard_method(cls, name)

    orig_apply_str = pd_apply.Apply._apply_str

    def _apply_str(self, obj, func, *args, **kwargs):
        _check_funcs(func)
        return orig_apply_str(self, obj, func, *args, **kwargs)

    pd_apply.Apply._apply_str = _apply_str
    orig_apply_str2 = pd_apply.Apply.apply_str

    def apply_str(self):
        _check_funcs(self.func)
        return orig_apply_str2(self)

    pd_apply.Apply.apply_str = apply_str


# Audit events refused outright in the pandas sandbox child.
BLOCKED_EVENTS = (
    "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.fork", "os.forkpty", "os.kill",
    "os.killpg", "os.remove", "os.unlink", "os.rename", "os.replace", "os.rmdir", "os.mkdir",
    "os.chmod", "os.chown", "os.lchown", "os.chflags", "os.lchflags", "os.truncate", "os.symlink",
    "os.link", "os.utime", "os.putenv", "os.unsetenv", "os.setxattr", "os.removexattr", "os.startfile",
    "subprocess.", "socket.", "shutil.", "ctypes.", "urllib.", "http.", "ftplib.", "smtplib.",
    "imaplib.", "poplib.", "nntplib.", "telnetlib.", "webbrowser.", "pty.", "sqlite3.",
    "pickle.find_class", "glob.", "tempfile.", "winreg.", "msvcrt.",
)
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND


def _install_audit_hook() -> None:
    """Refuse file writes, file reads outside the Python installation (imports still
    work), and process / network / native-code events for the rest of the child's life."""
    import site

    here = os.path.dirname(os.path.abspath(__file__))  # flowviz package (no .env up here)
    dirs = [sys.prefix, sys.base_prefix, sys.exec_prefix, sys.base_exec_prefix, here,
            "/usr/share/zoneinfo", "/usr/lib/locale", "/usr/share/locale"]
    try:
        dirs += site.getsitepackages() + [site.getusersitepackages()]
    except Exception:
        pass
    dirs += [p for p in sys.path if p and "site-packages" in p]
    roots = tuple({os.path.join(os.path.realpath(d), "") for d in dirs if d})

    def hook(event: str, args: tuple) -> None:
        if event == "open":
            path, mode, flags = (tuple(args) + (None, None, None))[:3]
            if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (isinstance(flags, int) and flags & WRITE_FLAGS):
                raise PermissionError("writing files is not available in the playground")
            if path is None or isinstance(path, int):
                return
            try:
                real = os.path.realpath(os.fsdecode(path))
            except Exception:
                raise PermissionError("reading files is not available in the playground") from None
            if not real.startswith(roots):
                raise PermissionError("reading files is not available in the playground")
        elif event.startswith(BLOCKED_EVENTS):
            raise PermissionError(f"'{event}' is not available in the playground")

    sys.addaudithook(hook)


GROUPBY_AGGS = ("sum", "mean", "count", "min", "max")
ANIM_MAX_CELLS = 240  # input cells for a playground op animation (the pandas tracer's limit)


class PandasLib:
    name = "pandas"
    importable = {"pandas", "numpy", "math"}
    binops: dict = {}  # no elementwise catalog ops: the pandas catalog is table ops
    pow_param = "p"
    method_aliases: dict[str, str] = {}
    kw_aliases: dict[str, str] = {}
    noun = "table"
    max_elements = 200_000  # cells: tables are heavier than arrays
    # Exceptions to the runner's set_* rule (meant for torch.set_default_dtype & co): in-memory relabelling.
    allow_attrs = {"set_index", "set_axis", "set_names", "set_levels", "set_codes"}

    def __init__(self) -> None:
        self._seen: dict[Any, int] = {}  # buffer key -> first-seen order (stable storage ids)
        self._keep: dict[int, Any] = {}  # buffers kept alive so their ids are never reused

    # -- sandbox --------------------------------------------------------------------------

    def deny_attr(self, attr: str) -> bool:
        return pandas_denied(attr)

    def modules(self) -> dict[str, Any]:
        import pandas as pd

        return {"pandas": pd, "numpy": np, "math": math}

    def setup_child(self) -> None:
        import pandas as pd  # noqa: F401  (imported before the audit hook goes up)
        import pandas.io.formats.format  # noqa: F401  (used by repr)

        np.random.seed(0)
        _harden_pandas()
        _install_audit_hook()

    # -- values -----------------------------------------------------------------------------

    def is_array(self, v: Any) -> bool:
        import pandas as pd

        return isinstance(v, (pd.DataFrame, pd.Series, pd.Index))

    def kind(self, t) -> str:
        import pandas as pd

        return "table" if isinstance(t, pd.DataFrame) else "index" if isinstance(t, pd.Index) else "series"

    def numel(self, t) -> int:
        return int(t.size)

    def ndim(self, t) -> int:
        return t.ndim

    def dtype(self, t) -> str:
        import pandas as pd

        if isinstance(t, pd.DataFrame):
            return "DataFrame"
        return str(t.dtype)

    def is_float(self, t) -> bool:
        return False

    def to_numpy(self, t) -> np.ndarray:
        return np.asarray(t.to_numpy())

    def clone(self, t):
        return t.copy(deep=True)

    def values_data(self, id: str, name: str, t) -> dict:
        from .tables import table_data

        return table_data(id, "output", name, t)

    def fingerprint(self, t):
        if t.size <= 100_000:
            return ("p", tuple(t.shape), self.dtype(t), t.copy(deep=True))
        try:
            import pandas as pd

            h = int(pd.util.hash_pandas_object(t, index=True).sum())
        except Exception:
            h = None
        return ("p", tuple(t.shape), self.dtype(t), h)

    def element_size(self, t) -> int:
        return 8

    def nbytes(self, t) -> int:
        """Bytes of the data this object presents (its column blocks; not the index)."""
        return sum(b for _, b, _ in self._buffers(t, own=True))

    def storage(self, t) -> tuple[Any, int]:
        return ("obj", id(t)), self.nbytes(t)

    def strides(self, t) -> list[int]:
        return []

    def offset(self, t) -> int:
        return 0

    def _buffers(self, t, own: bool = False) -> list[tuple[Any, int, Any]]:
        """(key, bytes, buffer) per column block. Blocks of different objects that live in
        the same NumPy memory (copy-on-write has not copied them yet) get the same key."""
        import pandas as pd

        try:
            arrays = [t.array] if isinstance(t, pd.Index) else [b.values for b in t._mgr.blocks]
        except Exception:
            return []
        out = []
        for v in arrays:
            nd = v if isinstance(v, np.ndarray) else getattr(v, "_ndarray", None)
            if not isinstance(nd, np.ndarray):
                self._keep[id(v)] = v
                out.append((("ea", id(v)), int(getattr(v, "nbytes", 0) or 0), v))
                continue
            if own:
                out.append((None, int(nd.nbytes), nd))
                continue
            root = NumpyLib._root(nd)
            key = ("buf", root.__array_interface__["data"][0]) if root.base is not None else ("buf", id(root))
            self._keep[id(root)] = root
            out.append((key, int(root.nbytes), root))
        return out

    def storage_groups(self, objs: dict[str, Any]) -> dict[str, tuple[Any, int]]:
        """oid -> (storage key, storage bytes): objects that share any column buffer are one
        storage (like NumPy views of one block); everything else is its own."""
        parent: dict[Any, Any] = {}

        def find(k):
            while parent.setdefault(k, k) != k:
                parent[k] = parent[parent[k]]
                k = parent[k]
            return k

        bufs: dict[str, list[tuple[Any, int]]] = {}
        for oid, t in objs.items():
            try:
                b = [(k, n) for k, n, _ in self._buffers(t)]
            except Exception:
                b = []
            if not b:
                b = [(("obj", oid), 0)]
            bufs[oid] = b
            for k, _ in b:
                self._seen.setdefault(k, len(self._seen))
                find(k)
            for k, _ in b[1:]:
                ra, rb = find(b[0][0]), find(k)
                if ra != rb:
                    parent[max(ra, rb, key=self._seen.__getitem__)] = min(ra, rb, key=self._seen.__getitem__)
        sizes: dict[Any, dict[Any, int]] = {}
        for b in bufs.values():
            for k, n in b:
                sizes.setdefault(find(k), {})[k] = n
        return {oid: (find(b[0][0]), sum(sizes[find(b[0][0])].values())) for oid, b in bufs.items()}

    def scalar_operand(self, v, ref):
        return v

    def transpose_params(self, attr: str, t) -> dict | None:
        return None

    def is_module_base(self, base) -> bool:
        import pandas as pd

        return base is pd or base is np

    def rng_state(self):
        return np.random.get_state()

    def set_rng_state(self, s) -> None:
        np.random.set_state(s)

    def as_outputs(self, actual) -> list | None:
        return [actual] if self.is_array(actual) else None

    # -- names and docs -------------------------------------------------------------------

    def method_qualname(self, attr: str, base: Any = None) -> tuple[str, Any] | None:
        import pandas as pd

        owner = type(base).__name__ if self.is_array(base) else None
        for cls_name in ([owner] if owner in ("DataFrame", "Series") else []) + ["DataFrame", "Series"]:
            cls = getattr(pd, cls_name)
            if hasattr(cls, attr):
                return f"pandas.{cls_name}.{attr}", getattr(cls, attr)
        return None

    def _recv_kind(self, node: ast.AST, ns_get) -> str | None:
        """What a receiver expression evaluates to, read from the code (nothing is called)."""
        import pandas as pd

        if isinstance(node, ast.Name):
            v = ns_get(node.id)
            if isinstance(v, pd.DataFrame):
                return "DataFrame"
            if isinstance(v, pd.Series):
                return "Series"
            if isinstance(v, pd.Index):
                return "Index"
            return None
        if isinstance(node, ast.Subscript):
            base = self._recv_kind(node.value, ns_get)
            key_is_str = isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str)
            if base == "DataFrame":
                return "Series" if key_is_str else "DataFrame"
            if base == "DataFrameGroupBy":
                return "SeriesGroupBy" if key_is_str else "DataFrameGroupBy"
            if base in ("loc", "iloc"):
                return "DataFrame"
            return base
        if isinstance(node, ast.Attribute):
            base = self._recv_kind(node.value, ns_get)
            if base == "Series" and node.attr in ("str", "dt", "cat"):
                return f"Series.{node.attr}"
            if base in ("DataFrame", "Series") and node.attr in ("loc", "iloc", "at", "iat"):
                return "loc"
            if base == "DataFrame" and node.attr == "T":
                return "DataFrame"
            if base == "DataFrame":
                return "Series"  # df.column
            return None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            m = node.func.attr
            if isinstance(node.func.value, ast.Name) and ns_get(node.func.value.id) is pd:
                return {"Series": "Series", "Index": "Index", "cut": "Series", "to_datetime": "Series",
                        "to_numeric": "Series"}.get(m, "DataFrame")
            base = self._recv_kind(node.func.value, ns_get)
            if base in ("DataFrame", "Series"):
                return {"groupby": f"{base}GroupBy", "rolling": "Rolling", "expanding": "Expanding",
                        "resample": "Resampler", "ewm": "ExponentialMovingWindow"}.get(m, base)
            if base in ("DataFrameGroupBy", "Rolling", "Expanding", "Resampler", "ExponentialMovingWindow"):
                return "DataFrame"
            if base == "SeriesGroupBy" or (base or "").startswith("Series."):
                return "Series"
            return None
        return None

    def call_qualname(self, call: ast.Call, ns_get) -> tuple[str, Any] | None:
        """'pandas.DataFrame.sort_values' / 'pandas.api.typing.DataFrameGroupBy.sum' /
        'pandas.Series.str.upper' for a method call, from what its receiver is."""
        if not isinstance(call.func, ast.Attribute):
            return None
        kind = self._recv_kind(call.func.value, ns_get)
        if kind is None or kind in ("loc",):
            return None
        prefix = "pandas" if kind in ("DataFrame", "Series", "Index") or kind.startswith("Series.") else "pandas.api.typing"
        qual = f"{prefix}.{kind}.{call.func.attr}"
        obj, _ = self.doc_object(qual)
        return (qual, obj) if obj is not None else None

    def doc_object(self, qualname: str):
        import pandas as pd

        parts = qualname.split(".")
        obj: Any = {"pandas": pd, "numpy": np}.get(parts[0])
        for p in parts[1:]:
            if obj is None:
                break
            try:
                obj = getattr(obj, p, None)
            except Exception:
                obj = None
        return obj, None

    # -- op animations ("Animate this") -------------------------------------------------

    def _match(self, value: ast.AST, lookup, backend) -> tuple[str, list[tuple[str, Any]], dict] | None:
        """A line's expression as a catalog op call: (op, [(source, table)], params).
        Only exact, simple shapes are matched; run_plan then checks the op reproduces the line."""
        import pandas as pd

        ops = backend.ops

        def table(node):  # a name, or one column of a named DataFrame: df["units"]
            v = None
            if isinstance(node, ast.Name):
                v = lookup(node.id)
            elif isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                base = lookup(node.value.id)
                if isinstance(base, pd.DataFrame) and node.slice.value in base.columns:
                    v = base[node.slice.value]
            return v if self.is_array(v) and not isinstance(v, pd.Index) else None

        def lit(node):
            try:
                v = ast.literal_eval(node)
            except (ValueError, SyntaxError, TypeError):
                if not isinstance(node, ast.Name):
                    raise ValueError("not a literal") from None
                v = lookup(node.id)
            if isinstance(v, tuple):
                v = list(v)
            if isinstance(v, (bool, int, float, str)) or v is None:
                return v
            if isinstance(v, list) and all(isinstance(x, (bool, int, float, str)) for x in v):
                return v
            raise ValueError("unsupported value")

        def col_of(node):  # X["col"] -> (X node, "col")
            if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                return node.value, node.slice.value
            return None

        src = ast.unparse

        def generic(op, frames_nodes, args, kws):
            spec = ops.get(op)
            if spec is None or len(spec.inputs) != len(frames_nodes):
                return None
            frames = [(src(n), table(n)) for n in frames_nodes]
            if any(f is None for _, f in frames):
                return None
            names = [p.name for p in spec.params]
            if len(args) > len(names) or any(k not in names for k in kws):
                return None
            params = {p.name: p.default for p in spec.params}
            params.update({n: lit(a) for n, a in zip(names, args)})
            params.update({k: lit(v) for k, v in kws.items()})
            return op, frames, params

        if isinstance(value, ast.Attribute) and value.attr == "T":
            f = table(value.value)
            return ("transpose", [(src(value.value), f)], {}) if isinstance(f, pd.DataFrame) else None

        if isinstance(value, ast.Subscript) and isinstance(value.value, ast.Name):
            f = table(value.value)
            if not isinstance(f, pd.DataFrame):
                return None
            sl = value.slice
            if isinstance(sl, ast.List) and len(sl.elts) == 2 and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in sl.elts):
                return "select_columns", [(value.value.id, f)], {"first": sl.elts[0].value, "second": sl.elts[1].value}
            if isinstance(sl, ast.Compare) and len(sl.ops) == 1 and isinstance(sl.ops[0], ast.Gt):
                c = col_of(sl.left)
                if c and c[0].id == value.value.id:
                    t = lit(sl.comparators[0])
                    if isinstance(t, (int, float)) and not isinstance(t, bool):
                        return "filter_rows", [(value.value.id, f)], {"column": c[1], "threshold": float(t)}
            return None

        if not (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)):
            return None
        if any(isinstance(a, ast.Starred) for a in value.args) or any(k.arg is None for k in value.keywords):
            return None
        m, recv = value.func.attr, value.func.value
        args, kws = list(value.args), {k.arg: k.value for k in value.keywords}

        if isinstance(recv, ast.Name) and lookup(recv.id) is pd:  # pd.merge / pd.concat / pd.cut ...
            if m == "merge" and len(args) == 2 and set(kws) <= {"on", "how"}:
                return generic("merge", args, [], kws)
            if m == "concat" and len(args) == 1 and isinstance(args[0], ast.List) and len(args[0].elts) == 2:
                axis = lit(kws.pop("axis")) if "axis" in kws else 0
                if axis in (1, "columns"):
                    return generic("concat_columns", args[0].elts, [], kws)
                if axis in (0, "index"):
                    return generic("concat_rows", args[0].elts, [], kws)
                return None
            if m in ops and args:
                return generic(m, args[:1], args[1:], kws)
            return None

        # X.groupby(by)[col].agg(f) / .sum() / .transform(f); X.groupby(by).size()
        gb_col = None
        gb = recv
        if isinstance(gb, ast.Subscript) and isinstance(gb.slice, ast.Constant) and isinstance(gb.slice.value, str):
            gb_col, gb = gb.slice.value, gb.value
        if isinstance(gb, ast.Call) and isinstance(gb.func, ast.Attribute) and gb.func.attr == "groupby" and len(gb.args) == 1 and not gb.keywords:
            base = gb.func.value
            if not isinstance(table(base), pd.DataFrame):
                return None
            by = lit(gb.args[0])
            if not isinstance(by, str):
                return None
            if gb_col is None:
                return ("groupby_size", [(src(base), table(base))], {"by": by}) if m == "size" and not args and not kws else None
            if kws:
                return None
            if m in GROUPBY_AGGS and not args:
                agg = m
            elif m in ("agg", "aggregate", "transform") and len(args) == 1:
                agg = lit(args[0])
            else:
                return None
            op = "groupby_transform" if m == "transform" else "groupby_agg"
            return op, [(src(base), table(base))], {"by": by, "value": gb_col, "agg": agg}

        # X.rolling(w).mean() / X.expanding(min_periods=k).sum()
        if isinstance(recv, ast.Call) and isinstance(recv.func, ast.Attribute) and not args and not kws:
            inner = recv.func.attr
            if inner == "rolling" and m == "mean" and len(recv.args) == 1 and not recv.keywords:
                return generic("rolling_mean", [recv.func.value], recv.args, {})
            if inner == "expanding" and m == "sum" and not recv.args:
                return generic("expanding_sum", [recv.func.value], [], {k.arg: k.value for k in recv.keywords})
            return None

        # s.str.upper() / s.str.contains(p) / s.dt.day_name()
        if isinstance(recv, ast.Attribute) and recv.attr in ("str", "dt"):
            return generic(f"{recv.attr}_{m}", [recv.value], args, kws)

        # X["col"].cumsum() / X["col"].unique()
        c = col_of(recv)
        if c and m in ("cumsum", "unique") and not args and not kws:
            return generic(m, [c[0]], [ast.Constant(c[1])], {})

        f = table(recv)
        if f is None:
            return None
        if m == "merge" and len(args) == 1 and set(kws) <= {"on", "how"}:
            return generic("merge", [recv, args[0]], [], kws)
        if m == "join" and len(args) == 1 and set(kws) <= {"how"}:
            return generic("join", [recv, args[0]], [], kws)
        if m == "transpose" and not args and not kws:
            return generic("transpose", [recv], [], {})
        if m == "drop" and not args and set(kws) == {"index"} and isinstance(kws["index"], ast.List) and len(kws["index"].elts) == 2:
            return generic("drop_rows", [recv], kws["index"].elts, {})
        if m in ("agg", "aggregate") and len(args) == 1 and not kws and isinstance(args[0], ast.List) and len(args[0].elts) == 2:
            return generic("agg", [recv], args[0].elts, {})
        if m in ("groupby", "rolling", "expanding", "resample", "agg", "aggregate", "drop", "apply", "map", "assign"):
            return None
        return generic(m, [recv], args, kws)

    def op_of(self, value: ast.AST | None, lookup, backend) -> str | None:
        """The catalog op a line uses (for the "Animate" link), if it reads as one."""
        if value is None:
            return None
        try:
            hit = self._match(value, lookup, backend)
        except Exception:
            hit = None
        if hit:
            return hit[0]
        if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
            m = value.func.attr
            if m in backend.ops and isinstance(value.func.value, ast.Name) and (self.is_array(lookup(value.func.value.id)) or lookup(value.func.value.id) is self.modules()["pandas"]):
                return m
        return None

    def plan_value(self, value: ast.AST, lookup, backend) -> dict | None:
        hit = self._match(value, lookup, backend)
        if hit is None:
            return None
        op, frames, params = hit
        spec = backend.ops[op]
        if sum(int(f.size) for _, f in frames) > ANIM_MAX_CELLS:
            return None
        return {
            "op": op,
            "inputs": [(arg.name, s, f.copy(deep=True)) for arg, (s, f) in zip(spec.inputs, frames)],
            "params": params,
        }

    def run_plan(self, plan: dict, actual: Any, backend) -> tuple[dict | None, dict | None]:
        """Run the planned catalog op on copies of the user's tables; keep it only if it
        reproduces what the line produced."""
        from .tables import same_cell

        rng = self.rng_state()
        try:
            result, outputs = backend.run_frames(plan["op"], [f for _, _, f in plan["inputs"]], plan["params"], 0)
        except Exception:
            return None, None
        finally:
            self.set_rng_state(rng)
        if len(outputs) != 1:
            return None, None
        out = outputs[0][1]
        if self.is_array(out) or self.is_array(actual):
            if type(out) is not type(actual):
                return None, None
            try:
                same = out.equals(actual) and out.index.equals(actual.index) and (
                    not hasattr(out, "columns") or out.columns.equals(actual.columns))
            except Exception:
                same = False
        else:
            same = same_cell(out, actual)
        if not same:
            return None, None
        op_call = {"op": plan["op"], "inputs": {name: s for name, s, _ in plan["inputs"]}, "params": plan["params"]}
        return result, op_call


# ---- matplotlib ------------------------------------------------------------------------------------

# Surfaces that read or write files, change global state, load fonts/styles, or open windows/backends.
MPL_DENY = {
    "savefig", "imsave", "imread", "print_figure", "print_png", "print_svg", "print_pdf", "print_jpg",
    "canvas", "use", "switch_backend", "get_backend", "new_figure_manager", "rcParams", "rcParamsDefault",
    "rcParamsOrig", "rc", "rc_file", "rc_file_defaults", "rcdefaults", "rc_context", "rc_params",
    "rc_params_from_file", "style", "font_manager", "ft2font", "get_cachedir", "get_configdir",
    "get_data_path", "matplotlib_fname", "interactive", "ion", "ioff", "isinteractive", "pause", "ginput",
    "waitforbuttonpress", "connect", "disconnect", "mpl_connect", "mpl_disconnect", "animation", "widgets",
    "backends", "backend_bases", "testing", "cbook", "texmanager", "dviread", "set_loglevel",
    "install_repl_displayhook", "uninstall_repl_displayhook", "draw_if_interactive", "register", "unregister",
    "colormaps", "sankey", "xkcd", "manager", "get_window_title", "figimage", "image",
}
# The runner refuses set_* in general (torch.set_default_dtype & co); matplotlib's own setters are fine.
MPL_SETTERS = {
    "set_title", "set_xlabel", "set_ylabel", "set_xlim", "set_ylim", "set_xscale", "set_yscale",
    "set_xticks", "set_yticks", "set_xticklabels", "set_yticklabels", "set_aspect", "set_facecolor",
    "set_size_inches", "set_figwidth", "set_figheight", "set_dpi", "set_color", "set_linewidth", "set_alpha",
    "set_label", "set_visible", "set_data", "set_xdata", "set_ydata", "set_height", "set_width", "set_x",
    "set_y", "set_cmap", "set_clim", "set_norm", "set_array", "set_offsets", "set_sizes", "set_text",
    "set_position", "set_fontsize", "set_zorder", "set_linestyle", "set_marker", "set_markersize",
    "set_edgecolor", "set_axis_off", "set_axis_on", "set_frame_on", "set_box_aspect", "set_xmargin",
    "set_ymargin", "set_ticks", "set_ticklabels", "set_rotation", "set_ha", "set_va", "set_prop_cycle",
    "set_xbound", "set_ybound", "set_axisbelow", "set_anchor", "set_hatch", "set_fill", "set_bounds",
}
MAX_FIGURES = 4
MAX_FIGURE_MARKS = 2000
MAX_FIGURE_PIXELS = 3000


class MplLib(NumpyLib):
    """matplotlib on top of NumPy arrays: after every step the open pyplot figures are rendered (when they
    changed) with their marks, so the playground shows the figure line by line."""

    name = "mpl"
    importable = {"matplotlib", "matplotlib.pyplot", "numpy", "math"}
    allow_attrs = MPL_SETTERS

    def __init__(self) -> None:
        self._rendered: dict[int, int] = {}  # figure number -> step it was last rendered at

    def deny_attr(self, attr: str) -> bool:
        return attr in MPL_DENY

    def modules(self) -> dict[str, Any]:
        import matplotlib
        import matplotlib.pyplot as plt

        return {"matplotlib": matplotlib, "matplotlib.pyplot": plt, "numpy": np, "math": math}

    def setup_child(self) -> None:
        os.environ["MPLBACKEND"] = "Agg"
        import matplotlib

        matplotlib.use("Agg")  # never a window
        import matplotlib.pyplot as plt

        from .backends.mpl_backend import render_figure

        # Warm up while files can still be read: fonts, the font cache, the SVG and text machinery.
        fig, ax = plt.subplots()
        ax.plot([0, 1], [0, 1], marker="o")
        ax.bar([0], [1])
        ax.set_title("warm-up")
        render_figure(fig, frame=False)
        plt.close("all")
        np.random.seed(0)
        _install_audit_hook()

    def is_module_base(self, base) -> bool:
        return base is np

    # -- figures, step by step ------------------------------------------------------------------

    def figures(self) -> list[dict]:
        """Every open pyplot figure: rendered (svg, marks, size) when new or changed since its last render,
        else {"num", "same": True} so the page keeps showing the previous drawing."""
        from matplotlib._pylab_helpers import Gcf

        from .backends.mpl_backend import extract_marks, render_figure

        managers = sorted(Gcf.get_all_fig_managers(), key=lambda m: m.num)
        if len(managers) > MAX_FIGURES:
            raise RuntimeError(f"The playground shows at most {MAX_FIGURES} figures; close some with plt.close().")
        out = []
        for m in managers:
            fig = m.canvas.figure
            w, h = fig.get_size_inches() * fig.dpi
            if max(w, h) > MAX_FIGURE_PIXELS:
                raise RuntimeError(f"Figure {m.num} is {w:.0f} × {h:.0f} px; keep figsize × dpi under {MAX_FIGURE_PIXELS} px a side.")
            if m.num in self._rendered and not fig.stale:
                out.append({"num": m.num, "same": True})
                continue
            marks = extract_marks(fig)
            if len(marks) > MAX_FIGURE_MARKS:
                raise RuntimeError(f"Figure {m.num} has {len(marks):,} marks; the playground's limit is {MAX_FIGURE_MARKS:,}.")
            out.append({"num": m.num, "same": False, "figure": render_figure(fig, marks, frame=False)})
            # savefig leaves the figure flagged stale; clear it so only the user's next change re-renders it
            fig.stale = False
            self._rendered[m.num] = 1
        return out

    # -- "Animate this": ax.<op>(arrays...) onto the catalog op ------------------------------------

    # ax method -> catalog op whose inputs are the call's positional arrays, in order
    AX_OPS = {
        "hist": "hist", "imshow": "imshow", "pcolormesh": "pcolormesh", "matshow": "matshow", "contour": "contour",
        "contourf": "contourf", "scatter": "scatter", "plot": "plot", "step": "step", "stem": "stem",
        "ecdf": "ecdf", "boxplot": "boxplot", "violinplot": "violinplot", "hist2d": "hist2d", "hexbin": "hexbin",
        "pie": "pie", "bar": "bar",
    }

    def plan_value(self, value: ast.AST, lookup, backend) -> dict | None:
        from matplotlib.axes import Axes

        if not (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) and isinstance(value.func.value, ast.Name)):
            return None
        op = self.AX_OPS.get(value.func.attr)
        if op is None or op not in backend.ops or not isinstance(lookup(value.func.value.id), Axes):
            return None
        spec = backend.ops[op]
        arrays: list[tuple[str, np.ndarray]] = []
        for arg in value.args:
            if not isinstance(arg, ast.Name):
                return None
            v = lookup(arg.id)
            if not isinstance(v, np.ndarray) or v.dtype.kind not in "biuf":
                return None
            arrays.append((arg.id, v))
        if op == "bar":  # ax.bar(x, height): the catalog's bar stands bar i at x = i
            if len(arrays) != 2 or not np.array_equal(arrays[0][1], np.arange(len(arrays[1][1]))):
                return None
            arrays = arrays[1:]
        if len(arrays) != len(spec.inputs):
            return None
        names = {p.name for p in spec.params}
        params = {}
        for kw in value.keywords:
            if kw.arg not in names:
                return None
            try:
                params[kw.arg] = ast.literal_eval(kw.value)
            except ValueError:
                return None
        return {"op": op, "inputs": [(arg.name, src, a.copy()) for arg, (src, a) in zip(spec.inputs, arrays)], "params": params}

    def run_plan(self, plan: dict, actual: Any, backend) -> tuple[dict | None, dict | None]:
        """The catalog op draws the same call on a fresh figure (the same matplotlib function), so its
        traced figure stands in for the line; the user's own figure is never touched."""
        rng = self.rng_state()
        try:
            inputs = {name: {"values": a.tolist(), "shape": list(a.shape), "dtype": str(a.dtype)} for name, _, a in plan["inputs"]}
            result = backend.run(plan["op"], inputs, plan["params"], 0)
        except Exception:
            return None, None
        finally:
            self.set_rng_state(rng)
        op_call = {"op": plan["op"], "inputs": {name: src for name, src, _ in plan["inputs"]}, "params": plan["params"]}
        return result, op_call


LIBS = {"torch": TorchLib(), "numpy": NumpyLib(), "pandas": PandasLib(), "mpl": MplLib()}
