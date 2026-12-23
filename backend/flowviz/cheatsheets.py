"""Cheat sheets, one per library: content/cheatsheets/<backend>.yaml, validated against this schema.

A sheet is sections of entries. Each entry is a line or two of code, a one-line description and a visual:
the values the code reads (`show`) and what it gives back, drawn the way the rest of the site draws them
(shape diagram + values for arrays, a table for pandas, the figure for matplotlib, a chip for anything else).

  code     what you'd type (the last line's value is the output, unless `result` names another expression)
  desc     what it does, one line (markdown)
  op       the MatrixView op page it links to, if there is one
  setup    hidden lines run first (the inputs), on top of the sheet's own setup
  show     expressions drawn as inputs, before the code runs (so in-place changes show as before → after)
  result   the expression drawn as the output, after the code runs (for statements like `opt.step()`)
  run      false for lines that can't run here (CUDA, files): they're only compiled, and `draw` (a CPU
           stand-in expression, evaluated after setup) is what's drawn, with `badge` (e.g. "on cuda:0")

Nothing is typed by hand: every visual is computed by running the real library (tests/test_cheatsheets.py
checks every entry runs).
"""

from __future__ import annotations

import ast
import re
import warnings
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from pydantic import BaseModel, ConfigDict, Field

from .gotchas import namespace

SHEET_DIR = Path(__file__).parent / "content" / "cheatsheets"
MAX_VALUES = 64  # arrays up to this many values show their values; bigger ones only their shape


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Entry(Strict):
    code: str
    desc: str
    op: str | None = None
    setup: str = ""
    show: list[str] = Field(default_factory=list)
    result: str | None = None
    run: bool = True
    draw: str | None = None
    badge: str | None = None


class Section(Strict):
    title: str
    blurb: str = ""
    entries: list[Entry] = Field(min_length=1)


class Sheet(Strict):
    title: str
    intro: str
    setup: str = ""
    sections: list[Section] = Field(min_length=1)


def load_sheet(backend: str) -> Sheet | None:
    path = SHEET_DIR / f"{backend}.yaml"
    if not path.exists():
        return None
    return Sheet.model_validate(yaml.safe_load(path.read_text()))


# ---- values as visuals ---------------------------------------------------------------------------


def _tensor(id: str, role: str, name: str, v: Any, backend: str) -> dict | None:
    """The wire-format TensorData of an array / tensor / DataFrame, or None if `v` isn't one."""
    from .core import TensorData

    if backend == "pandas":
        import pandas as pd

        if isinstance(v, (pd.DataFrame, pd.Series, pd.Index)):
            from .tables import table_data

            if v.size > 120:
                v = v.head(6)
            return table_data(id, role, name, v)
    try:
        import torch

        if isinstance(v, torch.Tensor):
            dtype = str(v.dtype).removeprefix("torch.")
            v = v.detach().cpu()
            if v.is_complex() or v.dtype in (torch.bfloat16,):
                v = v.real if v.is_complex() else v.float()
            arr = v.numpy()
        elif isinstance(v, np.ndarray):
            arr, dtype = v, str(v.dtype)
        else:
            return None
    except ImportError:
        if not isinstance(v, np.ndarray):
            return None
        arr, dtype = v, str(v.dtype)
    if arr.dtype.kind == "c":
        arr = arr.real
    if arr.dtype.kind not in "fiub":
        return {"kind": "value", "name": name, "repr": _short(v), "type": dtype}
    if arr.size > MAX_VALUES or arr.size == 0:
        return {"kind": "shape", "name": name, "shape": list(arr.shape), "type": dtype}
    if arr.dtype == np.float16:
        arr = arr.astype(np.float32)
    return TensorData.build(id, role, name, arr, dtype)


def _short(v: Any, n: int = 160) -> str:
    r = repr(v)
    return r if len(r) <= n else r[: n - 1] + "…"


def _visual(id: str, role: str, name: str, v: Any, backend: str) -> dict:
    if isinstance(v, np.generic):  # np.int64(15) reads as 15 (the dtype stays in `type`)
        return {"kind": "value", "name": name, "repr": repr(v.item()), "type": str(v.dtype)}
    if isinstance(v, tuple) and v and all(isinstance(x, np.generic) for x in v):
        return {"kind": "value", "name": name, "repr": repr(tuple(x.item() for x in v)), "type": "tuple"}
    if backend == "pandas":
        from pandas.api.extensions import ExtensionArray

        if isinstance(v, ExtensionArray):
            v = np.asarray(v)
            if v.dtype.kind == "O":
                return {"kind": "value", "name": name, "repr": _short(v.tolist()), "type": "array"}
    if hasattr(v, "_fields") and isinstance(v, tuple):  # torch.return_types / namedtuples: values, indices
        parts = [_visual(f"{id}_{k}", role, f"{name}.{f}" if name != "result" else f, x, backend) for k, (f, x) in enumerate(zip(v._fields, v))]
        return {"kind": "list", "name": name, "type": type(v).__name__, "items": parts[:4], "more": max(0, len(parts) - 4)}
    t = _tensor(id, role, name, v, backend)
    if t is not None:
        return t
    try:
        import torch

        if isinstance(v, torch.nn.Module):
            params = [{"name": k, "shape": list(p.shape)} for k, p in v.named_parameters()]
            return {"kind": "module", "name": name, "repr": _short(v, 300), "type": type(v).__name__, "params": params[:8]}
        if isinstance(v, torch.Size):
            return {"kind": "shape", "name": name, "shape": list(v), "type": "torch.Size"}
    except ImportError:
        pass
    if isinstance(v, tuple) and v and all(isinstance(x, int) for x in v) and name in ("shape", "result"):
        return {"kind": "value", "name": name, "repr": repr(v), "type": "tuple"}
    if isinstance(v, (list, tuple)) and v and all(_tensor("x", role, "x", x, backend) is not None for x in v[:4]):
        parts = [_tensor(f"{id}_{k}", role, f"{name}[{k}]", x, backend) for k, x in enumerate(v[:4])]
        return {"kind": "list", "name": name, "type": type(v).__name__, "items": parts, "more": max(0, len(v) - 4)}
    return {"kind": "value", "name": name, "repr": _short(v), "type": type(v).__name__}


def _figure(id: str) -> dict | None:
    import matplotlib.pyplot as plt

    from .backends.mpl_backend import extract_marks, render_figure

    if not plt.get_fignums():
        return None
    fig = plt.gcf()
    figure = render_figure(fig, extract_marks(fig), frame=False)
    values = [m["value"] for m in figure["marks"]]
    return {
        "id": id, "role": "output", "name": "figure", "shape": [len(values)], "rank": 1, "kind": "figure",
        "dtype": "float64", "dtypeKind": "float", "size": len(values), "strides": [1], "data": values, "special": {},
        "stats": {"min": None, "max": None, "hasNegative": False, "nonFinite": 0}, "figure": figure,
    }


MODULES = {"torch", "np", "pd", "plt", "nn", "F", "math"}


def _name_of(expr: str, fallback: str = "result") -> str:
    """`x` / `x.T` / `df["a"]` name themselves; `w.detach().clone()` is drawn as `w`; calls on modules aren't named."""
    if re.fullmatch(r"[A-Za-z_][\w.]*(\[[^\]]*\])?", expr) and expr.split(".")[0] not in MODULES:
        return expr
    m = re.match(r"[A-Za-z_]\w*", expr)
    return m.group(0) if m and m.group(0) not in MODULES else fallback


def _seed(ns: dict) -> None:
    np.random.seed(0)
    if "torch" in ns:
        ns["torch"].manual_seed(0)


IMPORTS = {
    "torch": "import torch\nimport torch.nn as nn\nimport torch.nn.functional as F",
    "numpy": "import numpy as np",
    "pandas": "import numpy as np\nimport pandas as pd",
    "mpl": "import matplotlib.pyplot as plt\nimport numpy as np",
}


def try_code(e: Entry, backend: str, sheet_setup: str = "") -> str | None:
    """The entry as a runnable snippet for the playground (imports + setup + code)."""
    if not e.run:
        return None
    parts = [IMPORTS[backend], sheet_setup.strip(), e.setup.strip(), e.code.strip()]
    return "\n".join(p for p in parts if p) + "\n"


def render_entry(e: Entry, backend: str, sheet_setup: str = "") -> dict:
    """The entry as the page shows it: code, description and the computed visual (inputs → output)."""
    out: dict[str, Any] = {"code": e.code, "desc": e.desc, "op": e.op, "run": e.run, "badge": e.badge,
                           "inputs": [], "output": None, "printed": None,
                           "try": try_code(e, backend, sheet_setup)}
    import contextlib
    import io

    rc = contextlib.nullcontext()
    if backend == "mpl":
        import matplotlib

        rc = matplotlib.rc_context({"figure.figsize": (3.2, 2.2), "figure.dpi": 100, "font.size": 8})
    with rc, np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ns = namespace(backend)
        _seed(ns)
        try:
            exec(sheet_setup + "\n" + e.setup, ns)  # noqa: S102
            out["inputs"] = [_visual(f"i{k}", "input", _name_of(s, "input"), eval(s, ns), backend) for k, s in enumerate(e.show)]  # noqa: S307
            if not e.run:
                compile(e.code, "<cheatsheet>", "exec")
                if e.draw:
                    out["output"] = _visual("o0", "output", "result", eval(e.draw, ns), backend)  # noqa: S307
                return out
            tree = ast.parse(e.code)
            last = tree.body[-1] if tree.body and isinstance(tree.body[-1], ast.Expr) else None
            body = tree.body[:-1] if last is not None else tree.body
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                exec(compile(ast.Module(body, []), "<cheatsheet>", "exec"), ns)  # noqa: S102
                value = eval(compile(ast.Expression(last.value), "<cheatsheet>", "eval"), ns) if last is not None else None  # noqa: S307
            if printed.getvalue().strip():
                out["printed"] = printed.getvalue().rstrip()[:400]
            if backend == "mpl":
                out["output"] = _figure("o0")
            if out["output"] is None:
                if e.result is not None:
                    value = eval(e.result, ns)  # noqa: S307
                    out["output"] = _visual("o0", "output", _name_of(e.result), value, backend)
                elif last is not None and value is not None:
                    out["output"] = _visual("o0", "output", "result", value, backend)
        except Exception as ex:  # noqa: BLE001 - the test reports it; the page shows the line without a visual
            out["error"] = f"{type(ex).__name__}: {ex}"
        finally:
            if backend == "mpl":
                ns["plt"].close("all")
    return out


@cache
def render_sheet(backend: str) -> dict | None:
    sheet = load_sheet(backend)
    if sheet is None:
        return None
    return {
        "title": sheet.title,
        "intro": sheet.intro,
        "sections": [{"title": s.title, "blurb": s.blurb, "entries": [render_entry(e, backend, sheet.setup) for e in s.entries]}
                     for s in sheet.sections],
    }


