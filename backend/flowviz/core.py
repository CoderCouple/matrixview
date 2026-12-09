"""Library-agnostic core: op specs, the Backend interface, and dependency tracing.

A *backend* (torch, numpy, ...) only has to say how to convert numpy arrays to
and from its own tensor type and provide a catalog of ``OpSpec``s. Everything
else — input generation, running the op, serializing results and figuring out
which input elements each output element reads — lives here and is shared.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Literal

import numpy as np

# Visualizations are for small tensors; refuse anything bigger.
MAX_ELEMENTS = 1024
# Tracing costs 2 forward passes per input element; skip it beyond this.
MAX_TRACE_INPUT_ELEMENTS = 400
SCHEMA_VERSION = 1

ParamKind = Literal["int", "float", "bool", "int_list", "optional_int", "choice", "str"]
InitKind = Literal["arange", "randn", "rand", "randint", "ones", "zeros", "bool"]


@dataclass
class TensorArg:
    name: str
    shape: tuple[int, ...]
    init: InitKind = "arange"
    dtype: str = "float32"
    low: int = 0  # randint bounds
    high: int = 10

    def to_json(self) -> dict:
        return {
            "name": self.name,
            "shape": list(self.shape),
            "init": self.init,
            "dtype": self.dtype,
            "low": self.low,
            "high": self.high,
        }


@dataclass
class Param:
    name: str
    kind: ParamKind
    default: Any
    choices: list[Any] | None = None
    help: str = ""

    def to_json(self) -> dict:
        return {
            "name": self.name,
            "kind": self.kind,
            "default": self.default,
            "choices": self.choices,
            "help": self.help,
        }

    def coerce(self, value: Any) -> Any:
        if value is None or value == "":
            if self.kind == "optional_int":
                return None
            return self.default
        match self.kind:
            case "int":
                return int(value)
            case "optional_int":
                return None if str(value).lower() == "none" else int(value)
            case "float":
                return float(value)
            case "bool":
                return value if isinstance(value, bool) else str(value).lower() == "true"
            case "int_list":
                if isinstance(value, str):
                    value = [v for v in value.replace("(", "").replace(")", "").split(",") if v.strip()]
                return [int(v) for v in value]
            case "choice":
                if self.choices and value not in self.choices:
                    # The UI sends every choice as text ("0.1", "True", "None"): match by its text form.
                    text = str(value).lower()
                    match = [c for c in self.choices if str(c).lower() == text or repr(c).lower() == text]
                    if not match:
                        raise ValueError(f"{self.name} must be one of {self.choices}")
                    return match[0]
                return value
            case _:
                return str(value)


@dataclass
class OpSpec:
    name: str
    category: str
    fn: Callable[..., Any]
    inputs: list[TensorArg] = field(default_factory=list)
    params: list[Param] = field(default_factory=list)
    # Python template shown to the user, e.g. "torch.sum({x}, dim={dim})".
    code: str = ""
    doc: str = ""
    # General rule, e.g. "out[i, j] = Σₖ a[i, k] · b[k, j]", and the per-element
    # explainer (see explain.py) that expands it for one output element.
    rule: str = ""
    explain: Callable[..., Any] | None = None
    # The same op in the other library's catalog (numpy.multiply <-> torch mul), if any.
    twin: str | None = None

    def to_json(self) -> dict:
        return {
            "name": self.name,
            "category": self.category,
            "inputs": [a.to_json() for a in self.inputs],
            "params": [p.to_json() for p in self.params],
            "code": self.code,
            "doc": self.doc,
            "rule": self.rule,
            "twin": self.twin,
        }


class OpError(Exception):
    """A user-facing error (bad shape, bad param, op raised)."""


class Backend(ABC):
    name: str
    label: str

    def __init__(self) -> None:
        self.ops: dict[str, OpSpec] = {op.name: op for op in self.build_ops()}

    # --- what each library must provide -------------------------------------

    @property
    @abstractmethod
    def version(self) -> str: ...

    @abstractmethod
    def build_ops(self) -> list[OpSpec]: ...

    @abstractmethod
    def from_numpy(self, arr: np.ndarray) -> Any: ...

    @abstractmethod
    def to_numpy(self, value: Any) -> np.ndarray: ...

    @abstractmethod
    def seed(self, seed: int) -> None:
        """Seed the library's RNG so random ops (dropout, ...) are repeatable."""

    # --- syntax tab (see syntax.py) -------------------------------------------

    code_prefix = ""  # module name used in generated example code, e.g. "torch"
    array_ctor = "tensor"  # torch.tensor([...]) / np.array([...])
    default_float = "float32"

    def api_ref(self, op_name: str) -> tuple[Any, str]:
        """(the library callable behind an op, its qualified name) for docs/signature."""
        return None, op_name

    def code_header(self, spec: OpSpec, code: str) -> list[str]:
        """Import (and seeding) lines that make a generated example runnable."""
        return []

    def extra_examples(self, op_name: str) -> list[tuple[str, dict]]:
        """Hand-picked (title, setup) examples for the Syntax tab."""
        return []

    def docs_url(self, qualname: str) -> str | None:
        return None

    def format_value(self, arr: np.ndarray, dtype: str) -> str:
        """How the library itself prints a value (used for example output)."""
        return repr(arr)

    def split_outputs(self, result: Any) -> list[tuple[str, Any]]:
        """Turn whatever the op returned into named outputs (scalars become rank-0)."""
        fields = getattr(result, "_fields", None)
        if fields:
            return [(f, getattr(result, f)) for f in fields]
        if isinstance(result, (tuple, list)):
            return [(f"out{i}", r) for i, r in enumerate(result)]
        return [("out", result)]

    # --- shared machinery ----------------------------------------------------

    def describe(self) -> dict:
        return {"name": self.name, "label": self.label, "version": self.version}

    def catalog(self) -> list[dict]:
        return [op.to_json() for op in self.ops.values()]

    def dtype_name(self, value: Any, arr: np.ndarray) -> str:
        """Library-neutral dtype label. Override when to_numpy widens (e.g. bfloat16)."""
        return str(arr.dtype)

    def run(self, op_name: str, inputs: dict[str, dict], params: dict[str, Any], seed: int = 0) -> dict:
        """Run an op and return a RunResult (see docs/TENSOR_MODEL.md)."""
        spec = self.ops.get(op_name)
        if spec is None:
            raise OpError(f"Unknown op '{op_name}' for backend '{self.name}'")

        arrays = [make_input(arg, inputs.get(arg.name, {}), seed + i) for i, arg in enumerate(spec.inputs)]
        try:
            kwargs = {p.name: p.coerce(params.get(p.name, p.default)) for p in spec.params}
        except (TypeError, ValueError) as e:
            raise OpError(f"Bad parameter: {e}") from e

        outputs = self._forward(spec, arrays, kwargs, seed)
        for out in outputs:
            if out.arr.size > MAX_ELEMENTS:
                raise OpError(f"Output '{out.name}' has {out.arr.size} elements; limit is {MAX_ELEMENTS}")

        edges, trace_note = [], None
        n_in = sum(a.size for a in arrays)
        if not arrays:
            trace_note = "Op has no tensor inputs."
        elif n_in > MAX_TRACE_INPUT_ELEMENTS:
            trace_note = f"Dependency tracing skipped (> {MAX_TRACE_INPUT_ELEMENTS} input elements)."
        else:
            edges = self._trace(spec, arrays, kwargs, seed, outputs)

        explain = self._explain(spec, arrays, kwargs, outputs, edges)

        tensors = [
            TensorData.build(f"i{k}", "input", arg.name, a, str(a.dtype))
            for k, (arg, a) in enumerate(zip(spec.inputs, arrays))
        ] + [TensorData.build(f"o{k}", "output", o.name, o.arr, o.dtype) for k, o in enumerate(outputs)]

        return {
            "version": SCHEMA_VERSION,
            "backend": self.name,
            "op": spec.name,
            "code": render_code(spec, kwargs),
            "tensors": tensors,
            "edges": edges,
            "traceNote": trace_note,
            "explain": explain,
        }

    def _explain(self, spec, arrays, kwargs, outputs: list[Output], edges: list[list]) -> dict:
        from .explain import Ctx, explain_all

        result = {"rule": spec.rule, "items": None, "note": None}
        if spec.explain is None:
            result["note"] = "No step-by-step calculation for this op yet."
            return result
        deps: dict[tuple[int, int], list[tuple[int, int]]] = {}
        for oid, of, iid, inf in edges:
            deps.setdefault((int(oid[1:]), of), []).append((int(iid[1:]), inf))
        if edges or not arrays:
            # Elements with no traced reads still have an (empty) entry.
            for k, o in enumerate(outputs):
                for f in range(o.arr.size):
                    deps.setdefault((k, f), [])
        ctx = Ctx(arrays, kwargs, [o.arr for o in outputs], deps)
        result["items"], result["note"] = explain_all(spec.explain, ctx)
        return result

    def _forward(self, spec: OpSpec, arrays: list[np.ndarray], kwargs: dict, seed: int) -> list[Output]:
        self.seed(seed)
        try:
            result = spec.fn(*[self.from_numpy(a) for a in arrays], **kwargs)
        except Exception as e:  # the library's own error message is the useful part
            raise OpError(f"{type(e).__name__}: {e}") from e
        outs = []
        for name, value in self.split_outputs(result):
            arr = np.asarray(self.to_numpy(value))
            outs.append(Output(name, arr, self.dtype_name(value, arr)))
        return outs

    def _trace(self, spec, arrays, kwargs, seed, outputs: list[Output]) -> list[list]:
        """Which input elements does each output element read?

        Perturbation-based so it works for any library without autograd: nudge
        one input element and record which output elements change. Large nudges
        catch "reads but locally insensitive" cases (max, sort, relu) that a
        gradient would miss.

        A read can still hide behind the actual values (0 · y never changes when
        y moves), so we trace twice — on the real inputs and on a copy whose
        float tensors are random non-zero values — and take the union. Int/bool
        tensors are kept in both passes because they are usually indices/masks
        that define the structure.

        Returns edges [outId, outFlat, inId, inFlat], sorted.
        """
        found = self._trace_pass(spec, arrays, kwargs, seed, [o.arr for o in outputs])

        rng = np.random.default_rng(seed + 1_000)
        generic = [
            rng.uniform(1.0, 2.0, a.shape).astype(a.dtype) if a.dtype.kind == "f" else a for a in arrays
        ]
        if any(a.dtype.kind == "f" for a in arrays):
            try:
                generic_out = [o.arr for o in self._forward(spec, generic, kwargs, seed)]
                found |= self._trace_pass(spec, generic, kwargs, seed, generic_out)
            except OpError:
                pass  # op rejects the generic values (domain error etc.); real pass stands

        return [[f"o{k}", e, f"i{i}", j] for k, e, i, j in sorted(found)]

    def _trace_pass(self, spec, arrays, kwargs, seed, base: list[np.ndarray]) -> set[tuple[int, int, int, int]]:
        found: set[tuple[int, int, int, int]] = set()
        for i, arr in enumerate(arrays):
            flat = arr.reshape(-1)
            for j in range(flat.size):
                changed = [np.zeros(b.size, dtype=bool) for b in base]
                for group in perturbations(flat[j], arr.dtype):
                    ok = False
                    for variant in group:
                        probe = [a.copy() for a in arrays]
                        probe[i].reshape(-1)[j] = variant
                        try:
                            new = [o.arr for o in self._forward(spec, probe, kwargs, seed)]
                        except OpError:
                            continue  # e.g. perturbed index out of range
                        ok = True
                        for k, (b, n) in enumerate(zip(base, new)):
                            if b.shape != n.shape:
                                changed[k][:] = True  # data-dependent shape: everything depends
                            else:
                                changed[k] |= ~same(b, n).reshape(-1)
                    if ok:
                        break  # only fall back to gentler nudges if these were all rejected
                for k, mask in enumerate(changed):
                    found.update((k, int(e), i, j) for e in np.flatnonzero(mask))
        return found


@dataclass
class Output:
    name: str
    arr: np.ndarray
    dtype: str


def perturbations(x: Any, dtype: np.dtype) -> list[list[Any]]:
    """Groups of nudges to try, strongest first; later groups are fallbacks."""
    if dtype == np.bool_:
        return [[not x]]
    big = 100 * (abs(x) + 1)
    if np.issubdtype(dtype, np.integer):
        # Big nudges for value tensors; ±1 for index tensors that reject big ones.
        return [[x + big, x - big], [x + 1, x - 1]]
    return [[x + big, x - big]]


def same(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    eq = a == b
    if np.issubdtype(a.dtype, np.floating):
        eq |= np.isnan(a) & np.isnan(b)
    return eq


def make_input(arg: TensorArg, req: dict, seed: int) -> np.ndarray:
    shape = tuple(int(s) for s in req.get("shape", arg.shape))
    if any(s < 0 for s in shape):
        raise OpError(f"Input '{arg.name}': negative dimension in {shape}")
    size = math.prod(shape)
    if size > MAX_ELEMENTS:
        raise OpError(f"Input '{arg.name}' has {size} elements; limit is {MAX_ELEMENTS}")

    dtype = np.dtype(req.get("dtype", arg.dtype))
    if "values" in req and req["values"] is not None:
        try:
            arr = np.array(req["values"], dtype=dtype)
        except (TypeError, ValueError) as e:
            raise OpError(f"Input '{arg.name}': cannot parse values ({e})") from e
        if arr.shape != shape:
            arr = arr.reshape(shape) if arr.size == size else _shape_error(arg.name, arr.shape, shape)
        return arr

    rng = np.random.default_rng(seed)
    init = req.get("init", arg.init)
    low, high = int(req.get("low", arg.low)), int(req.get("high", arg.high))
    match init:
        case "arange":
            arr = np.arange(size).reshape(shape)
        case "randn":
            arr = np.round(rng.standard_normal(shape), 2)
        case "rand":
            arr = np.round(rng.random(shape), 2)
        case "randint":
            arr = rng.integers(low, max(high, low + 1), size=shape)
        case "ones":
            arr = np.ones(shape)
        case "zeros":
            arr = np.zeros(shape)
        case "bool":
            arr = rng.random(shape) < 0.5
        case _:
            raise OpError(f"Unknown init '{init}'")
    return arr.astype(dtype)


def _shape_error(name, got, want):
    raise OpError(f"Input '{name}': values have shape {tuple(got)}, expected {tuple(want)}")


KINDS = ("scalar", "vector", "matrix")


class TensorData:
    """The one wire format for every tensor (docs/TENSOR_MODEL.md §1)."""

    @staticmethod
    def build(id: str, role: str, name: str, arr: np.ndarray, dtype: str) -> dict:
        arr = np.asarray(arr)
        kind_char = arr.dtype.kind
        if kind_char not in "fiub":
            raise OpError(f"'{name}' has dtype {dtype}, which can't be displayed yet")
        dtype_kind = {"f": "float", "i": "int", "u": "uint", "b": "bool"}[kind_char]

        flat = arr.reshape(-1)
        special: dict[str, str] = {}
        if dtype_kind == "float":
            # str() of a numpy float is its shortest round-trip repr for that dtype.
            data = []
            for idx, v in enumerate(flat):
                if np.isfinite(v):
                    data.append(float(str(v)))
                else:
                    data.append(None)
                    special[str(idx)] = "nan" if np.isnan(v) else ("inf" if v > 0 else "-inf")
        else:
            data = flat.tolist()

        return {
            "id": id,
            "role": role,
            "name": name,
            "shape": list(arr.shape),
            "rank": arr.ndim,
            "kind": KINDS[arr.ndim] if arr.ndim < 3 else "tensor",
            "dtype": dtype,
            "dtypeKind": dtype_kind,
            "size": int(arr.size),
            "strides": row_major_strides(arr.shape),
            "data": data,
            "special": special,
            "stats": tensor_stats(arr, dtype_kind),
        }


def row_major_strides(shape: tuple[int, ...]) -> list[int]:
    strides, acc = [], 1
    for dim in reversed(shape):
        strides.append(acc)
        acc *= dim
    return strides[::-1]


def tensor_stats(arr: np.ndarray, dtype_kind: str) -> dict:
    if dtype_kind == "bool" or arr.size == 0:
        return {"min": None, "max": None, "hasNegative": False, "nonFinite": 0}
    vals = arr.astype(np.float64).reshape(-1)
    finite = vals[np.isfinite(vals)]
    if finite.size == 0:
        return {"min": None, "max": None, "hasNegative": False, "nonFinite": int(vals.size)}
    return {
        "min": float(finite.min()),
        "max": float(finite.max()),
        "hasNegative": bool(finite.min() < 0),
        "nonFinite": int(vals.size - finite.size),
    }


def render_code(spec: OpSpec, kwargs: dict) -> str:
    fmt = {a.name: a.name for a in spec.inputs}
    fmt.update({k: repr(tuple(v)) if isinstance(v, list) else repr(v) for k, v in kwargs.items()})
    try:
        return spec.code.format(**fmt)
    except (KeyError, IndexError):
        return spec.code
