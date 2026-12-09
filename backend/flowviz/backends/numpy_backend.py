from __future__ import annotations

from typing import Any

import numpy as np

from .. import explain as ex
from ..core import Backend, OpSpec, Param, TensorArg


def T(name: str, shape: tuple[int, ...], init: str = "arange", dtype: str = "float64", low: int = 0, high: int = 10) -> TensorArg:
    """NumPy's default float is float64 (torch's is float32)."""
    return TensorArg(name, shape, init, dtype, low, high)  # type: ignore[arg-type]


def axis(default: int | None = 1, optional: bool = False) -> Param:
    return Param("axis", "optional_int" if optional else "int", default, help="Axis to operate on")


def _quiet(fn):
    """NumPy warns (log(0), sqrt(-1)) where torch silently returns inf/nan; the UI shows those."""

    def run(*args, **kwargs):
        with np.errstate(all="ignore"):
            return fn(*args, **kwargs)

    return run


def _reduce(fn):
    return lambda x, axis, keepdims: fn(x, axis=axis, keepdims=keepdims)


class NumpyBackend(Backend):
    name = "numpy"
    label = "NumPy"

    @property
    def version(self) -> str:
        return np.__version__

    def from_numpy(self, arr: np.ndarray) -> np.ndarray:
        return arr.copy()

    def to_numpy(self, value: Any) -> np.ndarray:
        return np.asarray(value)

    def seed(self, seed: int) -> None:
        np.random.seed(seed)

    code_prefix = "np"
    array_ctor = "array"
    default_float = "float64"

    def api_ref(self, op_name: str) -> tuple[Any, str]:
        qualname = API_NAMES.get(op_name, f"numpy.{op_name}")
        obj: Any = np
        for part in qualname.split(".")[1:]:
            obj = getattr(obj, part, None)
        return obj, qualname

    def docs_url(self, qualname: str) -> str:
        return f"https://numpy.org/doc/stable/reference/generated/{qualname}.html"

    def format_value(self, arr: np.ndarray, dtype: str) -> str:
        arr = np.array(arr, copy=True)
        # What print() shows; a reduction to one value returns a NumPy scalar.
        return str(arr[()]) if arr.ndim == 0 else str(arr)

    def extra_examples(self, op_name: str) -> list[tuple[str, dict]]:
        return EXTRA_EXAMPLES.get(op_name, [])

    def code_header(self, spec: OpSpec, code: str) -> list[str]:
        return ["import numpy as np"]

    def build_ops(self) -> list[OpSpec]:
        x34 = [T("x", (3, 4))]
        ops = [
            # ---------------------------------------------------------- creation
            OpSpec("arange", "Creation", lambda start, stop, step: np.arange(start, stop, step),
                   params=[Param("start", "int", 0), Param("stop", "int", 10), Param("step", "int", 1)],
                   code="np.arange({start}, {stop}, {step})",
                   doc="Values from start (inclusive) to stop (exclusive) spaced by step. Integer arguments give an int64 array."),
            OpSpec("linspace", "Creation", lambda start, stop, num: np.linspace(start, stop, num),
                   params=[Param("start", "float", 0.0), Param("stop", "float", 1.0), Param("num", "int", 5)],
                   code="np.linspace({start}, {stop}, {num})",
                   doc="`num` evenly spaced values from start to stop, both inclusive."),
            OpSpec("zeros", "Creation", lambda shape: np.zeros(shape), params=[Param("shape", "int_list", [3, 4])],
                   code="np.zeros({shape})", doc="An array of the given shape filled with 0 (float64)."),
            OpSpec("ones", "Creation", lambda shape: np.ones(shape), params=[Param("shape", "int_list", [3, 4])],
                   code="np.ones({shape})", doc="An array of the given shape filled with 1 (float64)."),
            OpSpec("full", "Creation", lambda shape, fill_value: np.full(shape, fill_value),
                   params=[Param("shape", "int_list", [3, 4]), Param("fill_value", "float", 7.0)],
                   code="np.full({shape}, {fill_value})", doc="An array of the given shape filled with one value."),
            OpSpec("zeros_like", "Creation", np.zeros_like, [T("x", (2, 3), "randn")], code="np.zeros_like({x})",
                   doc="Zeros with the same shape and dtype as x (x's values are ignored)."),
            OpSpec("ones_like", "Creation", np.ones_like, [T("x", (2, 3), "randn")], code="np.ones_like({x})",
                   doc="Ones with the same shape and dtype as x (x's values are ignored)."),
            OpSpec("full_like", "Creation", lambda x, fill_value: np.full_like(x, fill_value), [T("x", (2, 3), "randn")],
                   [Param("fill_value", "float", 7.0)], "np.full_like({x}, {fill_value})",
                   "fill_value everywhere, with x's shape and dtype (an int x truncates the fill)."),
            OpSpec("eye", "Creation", lambda N: np.eye(N), params=[Param("N", "int", 4)],
                   code="np.eye({N})", doc="Identity matrix (float64)."),
            OpSpec("tril", "Creation", lambda x, k: np.tril(x, k), [T("x", (4, 4))],
                   [Param("k", "int", 0, help="Diagonal offset")], "np.tril({x}, k={k})",
                   "Keep the lower triangle (including diagonal `k`), zero the rest."),
            OpSpec("triu", "Creation", lambda x, k: np.triu(x, k), [T("x", (4, 4))],
                   [Param("k", "int", 0, help="Diagonal offset")], "np.triu({x}, k={k})",
                   "Keep the upper triangle, zero the rest."),
            OpSpec("diag", "Creation", lambda x, k: np.diag(x, k), [T("x", (4,))],
                   [Param("k", "int", 0, help="Diagonal offset")], "np.diag({x}, k={k})",
                   "1-D in: build a matrix with x on diagonal k. 2-D in: read diagonal k out."),
            OpSpec("meshgrid", "Creation", lambda x, y, indexing: tuple(np.meshgrid(x, y, indexing=indexing)),
                   [T("x", (4,)), T("y", (3,))],
                   [Param("indexing", "choice", "xy", ["xy", "ij"])],
                   "np.meshgrid({x}, {y}, indexing={indexing})",
                   "Coordinate grids: X repeats x along rows, Y repeats y along columns."),

            # ------------------------------------------------------- elementwise
            OpSpec("add", "Elementwise", np.add, [T("x", (3, 4)), T("y", (4,))], code="np.add({x}, {y})",
                   doc="Elementwise sum (same as x + y). Shapes (3,4)+(4,) broadcast: y is reused for every row."),
            OpSpec("multiply", "Elementwise", np.multiply, [T("x", (3, 1)), T("y", (1, 4))], code="np.multiply({x}, {y})",
                   doc="Elementwise product (x * y). (3,1)*(1,4) broadcasts to an outer product of shape (3,4)."),
            OpSpec("subtract", "Elementwise", np.subtract, [T("x", (3, 4)), T("y", (3, 4), "ones")],
                   code="np.subtract({x}, {y})", doc="Elementwise difference (x - y)."),
            OpSpec("divide", "Elementwise", np.divide, [T("x", (3, 4)), T("y", (3, 4), "randint", low=1, high=4)],
                   code="np.divide({x}, {y})", doc="Elementwise true division (x / y)."),
            OpSpec("power", "Elementwise", lambda x, p: np.power(x, p), x34, [Param("p", "float", 2.0, help="Exponent")],
                   "np.power({x}, {p})", "Raise each element to a power (x ** p)."),
            OpSpec("exp", "Elementwise", np.exp, [T("x", (3, 4), "randn")], code="np.exp({x})", doc="e^x elementwise."),
            OpSpec("log", "Elementwise", np.log, [T("x", (3, 4), "rand")], code="np.log({x})", doc="Natural log; log(0) = -inf."),
            OpSpec("sqrt", "Elementwise", np.sqrt, x34, code="np.sqrt({x})", doc="Square root elementwise."),
            OpSpec("abs", "Elementwise", np.abs, [T("x", (3, 4), "randn")], code="np.abs({x})", doc="Absolute value."),
            OpSpec("clip", "Elementwise", lambda x, a_min, a_max: np.clip(x, a_min, a_max), x34,
                   [Param("a_min", "float", 2.0), Param("a_max", "float", 8.0)],
                   "np.clip({x}, {a_min}, {a_max})", "Limit every element to [a_min, a_max]."),
            OpSpec("where", "Elementwise", np.where,
                   [T("cond", (3, 4), "bool", "bool"), T("x", (3, 4)), T("y", (3, 4), "zeros")],
                   code="np.where({cond}, {x}, {y})", doc="Pick x where cond is True, else y."),
            OpSpec("maximum", "Elementwise", np.maximum, [T("x", (3, 4), "randn"), T("y", (4,), "zeros")],
                   code="np.maximum({x}, {y})", doc="Elementwise larger of two arrays (broadcasts). Not np.max, which reduces."),
            OpSpec("minimum", "Elementwise", np.minimum, [T("x", (3, 4), "randn"), T("y", (4,), "zeros")],
                   code="np.minimum({x}, {y})", doc="Elementwise smaller of two arrays (broadcasts). Not np.min, which reduces."),
            OpSpec("square", "Elementwise", np.square, [T("x", (3, 4), "randn")], code="np.square({x})", doc="x² elementwise."),
            OpSpec("round", "Elementwise", lambda x, decimals: np.round(x, decimals), [T("x", (3, 4), "randn")],
                   [Param("decimals", "int", 0)], "np.round({x}, {decimals})",
                   "Round to `decimals` places. Halves go to the nearest even number: 0.5 → 0, 1.5 → 2."),
            OpSpec("floor", "Elementwise", np.floor, [T("x", (3, 4), "randn")], code="np.floor({x})",
                   doc="Largest integer ≤ x (still a float). −1.5 → −2."),
            OpSpec("sign", "Elementwise", np.sign, [T("x", (3, 4), "randn")], code="np.sign({x})", doc="−1, 0 or +1 by the sign of x."),
            OpSpec("mod", "Elementwise", np.mod, [T("x", (3, 4)), T("y", (4,), "randint", low=2, high=5)],
                   code="np.mod({x}, {y})", doc="Remainder of x / y (x % y); takes the sign of y."),
            OpSpec("sin", "Elementwise", np.sin, [T("x", (3, 4), "randn")], code="np.sin({x})", doc="Sine (radians) elementwise."),
            OpSpec("cos", "Elementwise", np.cos, [T("x", (3, 4), "randn")], code="np.cos({x})", doc="Cosine (radians) elementwise."),
            OpSpec("greater", "Elementwise", lambda x, other: np.greater(x, other), x34, [Param("other", "float", 5.0)],
                   "np.greater({x}, {other})", "Elementwise x > other → bool array."),

            # --------------------------------------------------------- reduction
            OpSpec("sum", "Reduction", _reduce(np.sum), x34, [axis(1, optional=True), Param("keepdims", "bool", False)],
                   "np.sum({x}, axis={axis}, keepdims={keepdims})", "Sum over `axis` (None = all elements)."),
            OpSpec("mean", "Reduction", _reduce(np.mean), x34, [axis(1, optional=True), Param("keepdims", "bool", False)],
                   "np.mean({x}, axis={axis}, keepdims={keepdims})", "Mean over `axis`."),
            OpSpec("max", "Reduction", _reduce(np.max), [T("x", (3, 4), "randint")],
                   [axis(1, optional=True), Param("keepdims", "bool", False)],
                   "np.max({x}, axis={axis}, keepdims={keepdims})",
                   "Largest value along `axis` — values only (np.argmax gives the positions)."),
            OpSpec("min", "Reduction", _reduce(np.min), [T("x", (3, 4), "randint")],
                   [axis(1, optional=True), Param("keepdims", "bool", False)],
                   "np.min({x}, axis={axis}, keepdims={keepdims})", "Smallest value along `axis`."),
            OpSpec("argmin", "Reduction", lambda x, axis: np.argmin(x, axis=axis), [T("x", (3, 4), "randint")],
                   [axis(1, optional=True)], "np.argmin({x}, axis={axis})", "Index of the min along `axis`."),
            OpSpec("argmax", "Reduction", lambda x, axis: np.argmax(x, axis=axis), [T("x", (3, 4), "randint")],
                   [axis(1, optional=True)], "np.argmax({x}, axis={axis})",
                   "Index of the max along `axis` (None = index into the flattened array)."),
            OpSpec("prod", "Reduction", lambda x, axis: np.prod(x, axis=axis), [T("x", (3, 4), "randint", low=1, high=4)],
                   [axis(1, optional=True)], "np.prod({x}, axis={axis})", "Product along `axis`."),
            OpSpec("cumsum", "Reduction", lambda x, axis: np.cumsum(x, axis=axis), x34, [axis(1)],
                   "np.cumsum({x}, axis={axis})", "Running sum along `axis`: out[i] reads x[0..i]."),
            OpSpec("std", "Reduction", lambda x, axis, ddof: np.std(x, axis=axis, ddof=ddof), [T("x", (3, 4), "randn")],
                   [axis(1, optional=True), Param("ddof", "int", 0, help="Divide by n - ddof")],
                   "np.std({x}, axis={axis}, ddof={ddof})",
                   "Standard deviation along `axis`. NumPy divides by n (ddof=0); torch.std divides by n − 1."),
            OpSpec("var", "Reduction", lambda x, axis, ddof: np.var(x, axis=axis, ddof=ddof), [T("x", (3, 4), "randn")],
                   [axis(1, optional=True), Param("ddof", "int", 0, help="Divide by n - ddof")],
                   "np.var({x}, axis={axis}, ddof={ddof})", "Variance along `axis`: mean squared distance from the mean."),
            OpSpec("median", "Reduction", lambda x, axis: np.median(x, axis=axis), [T("x", (3, 5), "randint")],
                   [axis(1, optional=True)], "np.median({x}, axis={axis})",
                   "Middle value of each sorted slice (mean of the two middle values for even lengths)."),
            OpSpec("cumprod", "Reduction", lambda x, axis: np.cumprod(x, axis=axis), [T("x", (3, 4), "randint", low=1, high=4)],
                   [axis(1)], "np.cumprod({x}, axis={axis})", "Running product along `axis`."),
            OpSpec("any", "Reduction", lambda x, axis: np.any(x, axis=axis), [T("x", (3, 4), "bool", "bool")],
                   [axis(1, optional=True)], "np.any({x}, axis={axis})", "True if any element along `axis` is True (or non-zero)."),
            OpSpec("all", "Reduction", lambda x, axis: np.all(x, axis=axis), [T("x", (3, 4), "bool", "bool")],
                   [axis(1, optional=True)], "np.all({x}, axis={axis})", "True if every element along `axis` is True (or non-zero)."),
            OpSpec("norm", "Reduction", lambda x, axis: np.linalg.norm(x, axis=axis), x34, [axis(1, optional=True)],
                   "np.linalg.norm({x}, axis={axis})", "L2 norm along `axis` (None = whole array, Frobenius)."),
            OpSpec("diff", "Reduction", lambda x, n, axis: np.diff(x, n=n, axis=axis), [T("x", (3, 5), "randint")],
                   [Param("n", "int", 1, help="How many times to difference"), axis(-1)],
                   "np.diff({x}, n={n}, axis={axis})", "Differences of neighbours: out[i] = x[i+1] − x[i]. The axis shrinks by n."),

            # ------------------------------------------------------------- shape
            OpSpec("reshape", "Shape", lambda x, shape: np.reshape(x, shape), x34, [Param("shape", "int_list", [2, 6])],
                   "np.reshape({x}, {shape})", "Same elements in row-major (C) order, new shape. -1 infers one axis."),
            OpSpec("transpose", "Shape", lambda x, axes: np.transpose(x, axes), [T("x", (2, 3, 4))],
                   [Param("axes", "int_list", [2, 0, 1])],
                   "np.transpose({x}, {axes})", "Reorder axes (without `axes`, reverse them: x.T)."),
            OpSpec("swapaxes", "Shape", lambda x, axis1, axis2: np.swapaxes(x, axis1, axis2), x34,
                   [Param("axis1", "int", 0), Param("axis2", "int", 1)],
                   "np.swapaxes({x}, {axis1}, {axis2})", "Swap two axes."),
            OpSpec("ravel", "Shape", np.ravel, [T("x", (2, 3, 2))], code="np.ravel({x})",
                   doc="Flatten to 1-D in row-major order (a view when possible)."),
            OpSpec("expand_dims", "Shape", lambda x, axis: np.expand_dims(x, axis), [T("x", (4,))], [axis(0)],
                   "np.expand_dims({x}, {axis})", "Insert a size-1 axis (same as x[np.newaxis] for axis 0)."),
            OpSpec("squeeze", "Shape", lambda x, axis: np.squeeze(x, axis), [T("x", (1, 4))], [axis(0, optional=True)],
                   "np.squeeze({x}, axis={axis})", "Remove size-1 axes (None = all of them)."),
            OpSpec("broadcast_to", "Shape", lambda x, shape: np.broadcast_to(x, shape), [T("x", (3, 1))],
                   [Param("shape", "int_list", [3, 4])],
                   "np.broadcast_to({x}, {shape})", "A read-only view with size-1 axes stretched, no copy."),
            OpSpec("tile", "Shape", lambda x, reps: np.tile(x, reps), [T("x", (2, 2))], [Param("reps", "int_list", [2, 3])],
                   "np.tile({x}, {reps})", "Repeat the whole array as blocks (like torch's x.repeat)."),
            OpSpec("repeat", "Shape", lambda x, repeats, axis: np.repeat(x, repeats, axis=axis), [T("x", (2, 3))],
                   [Param("repeats", "int", 2), axis(1, optional=True)],
                   "np.repeat({x}, {repeats}, axis={axis})",
                   "Repeat each element in place: [a, b] → [a, a, b, b]. Not the same as torch's x.repeat (that's np.tile)."),
            OpSpec("flip", "Shape", lambda x, axis: np.flip(x, axis), x34, [axis(1, optional=True)],
                   "np.flip({x}, axis={axis})", "Reverse order along `axis` (None = every axis)."),
            OpSpec("roll", "Shape", lambda x, shift, axis: np.roll(x, shift, axis), x34,
                   [Param("shift", "int", 1), axis(1, optional=True)],
                   "np.roll({x}, {shift}, axis={axis})", "Circularly shift elements along `axis`."),
            OpSpec("concatenate", "Shape", lambda a, b, axis: np.concatenate([a, b], axis=axis),
                   [T("a", (2, 3)), T("b", (2, 3), "ones")], [axis(0)],
                   "np.concatenate([{a}, {b}], axis={axis})", "Join along an existing axis."),
            OpSpec("stack", "Shape", lambda a, b, axis: np.stack([a, b], axis=axis), [T("a", (2, 3)), T("b", (2, 3), "ones")],
                   [axis(0)], "np.stack([{a}, {b}], axis={axis})", "Join along a new axis."),
            OpSpec("vstack", "Shape", lambda a, b: np.vstack([a, b]), [T("a", (2, 3)), T("b", (2, 3), "ones")],
                   code="np.vstack([{a}, {b}])", doc="Stack vertically: rows of a, then rows of b (1-D arrays become rows)."),
            OpSpec("hstack", "Shape", lambda a, b: np.hstack([a, b]), [T("a", (2, 3)), T("b", (2, 2), "ones")],
                   code="np.hstack([{a}, {b}])", doc="Stack horizontally: columns of a, then columns of b."),
            OpSpec("split", "Shape", lambda x, sections, axis: tuple(np.split(x, sections, axis=axis)), [T("x", (4, 4))],
                   [Param("sections", "int", 2), axis(1)], "np.split({x}, {sections}, axis={axis})",
                   "Split into equal pieces (the axis must divide evenly; np.array_split allows uneven)."),
            OpSpec("pad", "Shape", lambda x, pad_width, mode: np.pad(x, pad_width, mode=mode), [T("x", (3, 3))],
                   [Param("pad_width", "int", 1), Param("mode", "choice", "constant", ["constant", "edge", "reflect", "wrap"])],
                   "np.pad({x}, {pad_width}, mode={mode})", "Pad every side of every axis by pad_width."),

            # ---------------------------------------------------------- indexing
            OpSpec("take", "Indexing", lambda x, indices, axis: np.take(x, indices, axis=axis),
                   [T("x", (3, 4)), T("indices", (3,), "randint", "int64", 0, 3)], [axis(0)],
                   "np.take({x}, {indices}, axis={axis})", "Pick whole slices along `axis` (same as x[indices] for axis 0)."),
            OpSpec("take_along_axis", "Indexing", lambda x, indices, axis: np.take_along_axis(x, indices, axis=axis),
                   [T("x", (3, 4)), T("indices", (3, 2), "randint", "int64", 0, 4)], [axis(1)],
                   "np.take_along_axis({x}, {indices}, axis={axis})",
                   "out[i][j] = x[i][indices[i][j]] for axis=1. Pairs with argsort/argmax."),
            OpSpec("extract", "Indexing", lambda cond, x: np.extract(cond, x),
                   [T("cond", (3, 4), "bool", "bool"), T("x", (3, 4))],
                   code="np.extract({cond}, {x})", doc="The elements where cond is True, as 1-D (same as x[cond])."),
            OpSpec("nonzero", "Indexing", lambda x: tuple(np.nonzero(x)), [T("x", (3, 4), "randint", low=0, high=2)],
                   code="np.nonzero({x})", doc="Coordinates of the non-zero elements: one index array per axis."),
            OpSpec("argwhere", "Indexing", np.argwhere, [T("x", (3, 4), "randint", low=0, high=2)], code="np.argwhere({x})",
                   doc="One row of coordinates per non-zero element: shape (count, ndim)."),
            OpSpec("unique", "Indexing", np.unique, [T("x", (3, 4), "randint", low=0, high=5)], code="np.unique({x})",
                   doc="The distinct values, sorted, as 1-D."),
            OpSpec("sort", "Indexing", lambda x, axis: np.sort(x, axis=axis), [T("x", (3, 4), "randint")], [axis(-1)],
                   "np.sort({x}, axis={axis})", "Sorted copy along `axis` (ascending)."),
            OpSpec("argsort", "Indexing", lambda x, axis: np.argsort(x, axis=axis, kind="stable"), [T("x", (3, 4), "randint")],
                   [axis(-1)], "np.argsort({x}, axis={axis}, kind='stable')",
                   "The indices that would sort the array along `axis`."),
            OpSpec("searchsorted", "Indexing", lambda a, v: np.searchsorted(a, v),
                   [T("a", (6,)), T("v", (4,), "rand")],
                   code="np.searchsorted({a}, {v})",
                   doc="Where each v would be inserted into sorted a to keep it sorted."),

            # ---------------------------------------------------- linear algebra
            OpSpec("matmul", "Linear algebra", np.matmul, [T("a", (3, 4)), T("b", (4, 2))], code="np.matmul({a}, {b})",
                   doc="a @ b: out[i][j] = Σ_k a[i][k] · b[k][j]: row i of a meets column j of b."),
            OpSpec("dot", "Linear algebra", np.dot, [T("a", (4,)), T("b", (4,), "ones")], code="np.dot({a}, {b})",
                   doc="1-D: sum of products. 2-D: matrix product. Prefer @ for matrices."),
            OpSpec("outer", "Linear algebra", np.outer, [T("a", (3,)), T("b", (4,))], code="np.outer({a}, {b})",
                   doc="out[i][j] = a[i] · b[j]."),
            OpSpec("inner", "Linear algebra", np.inner, [T("a", (2, 3)), T("b", (4, 3))], code="np.inner({a}, {b})",
                   doc="Sum of products over the last axes: for 2-D, a @ b.T."),
            OpSpec("tensordot", "Linear algebra", lambda a, b, axes: np.tensordot(a, b, axes=axes),
                   [T("a", (3, 4)), T("b", (4, 2))], [Param("axes", "int", 1, help="How many trailing axes of a meet leading axes of b")],
                   "np.tensordot({a}, {b}, axes={axes})",
                   "Sum over the last `axes` axes of a and the first `axes` of b. axes=0 is the outer product."),
            OpSpec("trace", "Linear algebra", np.trace, [T("x", (3, 3))], code="np.trace({x})",
                   doc="Sum of the main diagonal."),
            OpSpec("inv", "Linear algebra", np.linalg.inv, [T("x", (3, 3), "randn")], code="np.linalg.inv({x})",
                   doc="Matrix inverse: x @ inv(x) = I. Fails for singular matrices."),
            OpSpec("det", "Linear algebra", np.linalg.det, [T("x", (3, 3), "randn")], code="np.linalg.det({x})",
                   doc="Determinant: how much x scales area/volume (0 = singular)."),
            OpSpec("einsum", "Linear algebra", lambda a, b, subscripts: np.einsum(subscripts, a, b),
                   [T("a", (3, 4)), T("b", (4, 2))], [Param("subscripts", "str", "ij,jk->ik")],
                   "np.einsum({subscripts}, {a}, {b})", "General tensor contraction by index notation."),
        ]
        for op in ops:
            op.rule, op.explain = MATH.get(op.name, ("", None))
            op.twin = TWINS.get(op.name)
            op.fn = _quiet(op.fn)
        return ops


# Where each op lives in numpy (default: numpy.<op>), for signatures and docs links.
API_NAMES = {"norm": "numpy.linalg.norm", "inv": "numpy.linalg.inv", "det": "numpy.linalg.det"}

# The equivalent PyTorch catalog op, for cross-links and for reusing the
# torch op's visual archetype (shape diagrams, animations, explorers).
TWINS = {
    "zeros": "zeros", "ones": "ones", "full": "full", "zeros_like": "zeros_like", "ones_like": "ones_like",
    "arange": "arange", "linspace": "linspace", "eye": "eye", "tril": "tril", "triu": "triu",
    "add": "add", "multiply": "mul", "subtract": "sub", "divide": "div", "power": "pow", "exp": "exp",
    "log": "log", "sqrt": "sqrt", "abs": "abs", "clip": "clamp", "where": "where", "greater": "gt",
    "sum": "sum", "mean": "mean", "max": "max", "argmax": "argmax", "prod": "prod", "cumsum": "cumsum",
    "std": "std", "norm": "norm",
    "reshape": "reshape", "transpose": "permute", "swapaxes": "transpose", "ravel": "flatten",
    "expand_dims": "unsqueeze", "squeeze": "squeeze", "broadcast_to": "expand", "tile": "repeat",
    "flip": "flip", "roll": "roll", "concatenate": "cat", "stack": "stack", "split": "chunk", "pad": "pad",
    "take": "index_select", "take_along_axis": "gather", "sort": "sort",
    "matmul": "matmul", "dot": "dot", "outer": "outer", "einsum": "einsum",
}


def _ex(title: str, inputs: dict | None = None, **params: Any) -> tuple[str, dict]:
    return title, {"inputs": inputs or {}, "params": params}


EXTRA_EXAMPLES: dict[str, list[tuple[str, dict]]] = {
    "arange": [_ex("Custom step", start=2, stop=20, step=3), _ex("Negative start", start=-5, stop=5, step=2)],
    "linspace": [_ex("Symmetric range", start=-1.0, stop=1.0, num=9)],
    "eye": [_ex("3×3 identity", N=3)],
    "zeros": [_ex("A vector", shape=[5]), _ex("3-D", shape=[2, 3, 4])],
    "ones": [_ex("A vector", shape=[5]), _ex("A column", shape=[3, 1])],
    "full": [_ex("Fill with -1", shape=[2, 2], fill_value=-1.0)],
    "zeros_like": [_ex("Integer input keeps int64", {"x": {"shape": [2, 3], "init": "randint", "dtype": "int64"}})],
    "ones_like": [_ex("A vector", {"x": {"shape": [4]}})],
    "full_like": [_ex("Integer input truncates the fill", {"x": {"shape": [2, 3], "init": "randint", "dtype": "int64"}}, fill_value=2.7)],
    "maximum": [_ex("ReLU by hand", {"x": {"shape": [2, 4], "init": "randn"}, "y": {"shape": [1], "init": "zeros"}})],
    "minimum": [_ex("Same shapes", {"x": {"shape": [2, 3], "init": "randn"}, "y": {"shape": [2, 3], "init": "randn"}})],
    "square": [_ex("On a vector", {"x": {"shape": [5]}})],
    "round": [_ex("One decimal", decimals=1), _ex("Ties go to even", {"x": {"values": [0.5, 1.5, 2.5, -0.5], "shape": [4]}})],
    "floor": [_ex("On a vector", {"x": {"values": [-1.5, -0.2, 0.0, 0.7, 2.0], "shape": [5]}})],
    "sign": [_ex("With a zero", {"x": {"values": [-2.0, 0.0, 3.0], "shape": [3]}})],
    "mod": [_ex("Negative numbers", {"x": {"values": [-7.0, -1.0, 7.0], "shape": [3]}, "y": {"values": [3.0], "shape": [1]}})],
    "sin": [_ex("Multiples of π/2", {"x": {"values": [0.0, 1.5707963, 3.1415927, 4.712389], "shape": [4]}})],
    "cos": [_ex("Multiples of π/2", {"x": {"values": [0.0, 1.5707963, 3.1415927, 4.712389], "shape": [4]}})],
    "min": [_ex("Down the columns", axis=0)],
    "argmin": [_ex("Flattened index", axis=None)],
    "var": [_ex("Sample variance", ddof=1)],
    "median": [_ex("Even length", {"x": {"shape": [2, 4], "init": "randint"}})],
    "cumprod": [_ex("Down the rows", axis=0)],
    "any": [_ex("Whole array", axis=None)],
    "all": [_ex("Down the columns", axis=0)],
    "vstack": [_ex("Two 1-D arrays become rows", {"a": {"shape": [3]}, "b": {"shape": [3], "init": "ones"}})],
    "hstack": [_ex("Two 1-D arrays join end to end", {"a": {"shape": [3]}, "b": {"shape": [2], "init": "ones"}})],
    "argwhere": [_ex("A 1-D input", {"x": {"values": [0, 3, 0, 5], "shape": [4]}})],
    "unique": [_ex("A short list", {"x": {"values": [3, 1, 3, 2, 1], "shape": [5]}})],
    "trace": [_ex("A 4×4 matrix", {"x": {"shape": [4, 4]}})],
    "inv": [_ex("A 2×2 matrix", {"x": {"values": [[4.0, 7.0], [2.0, 6.0]], "shape": [2, 2]}})],
    "det": [_ex("A 2×2 matrix", {"x": {"values": [[4.0, 7.0], [2.0, 6.0]], "shape": [2, 2]}})],
    "diag": [_ex("Above the main diagonal", k=1), _ex("Read a diagonal out", {"x": {"shape": [3, 3]}})],
    "meshgrid": [_ex("Matrix indexing", indexing="ij")],
    "add": [
        _ex("Broadcast a column", {"x": {"shape": [3, 4]}, "y": {"shape": [3, 1]}}),
        _ex("Same shapes", {"x": {"shape": [2, 3]}, "y": {"shape": [2, 3], "init": "ones"}}),
    ],
    "multiply": [_ex("Same shapes (elementwise)", {"x": {"shape": [2, 3]}, "y": {"shape": [2, 3], "init": "randn"}})],
    "subtract": [_ex("Broadcast a row", {"x": {"shape": [3, 4]}, "y": {"shape": [4]}})],
    "power": [_ex("Square root via exponent", p=0.5), _ex("Cube", p=3.0)],
    "divide": [_ex("Broadcast a row", {"x": {"shape": [3, 4]}, "y": {"shape": [4], "init": "randint", "low": 1, "high": 4}})],
    "log": [_ex("On a vector", {"x": {"shape": [5], "init": "rand"}})],
    "sqrt": [_ex("On a vector", {"x": {"shape": [6]}})],
    "where": [_ex("Broadcast the fallback", {"cond": {"shape": [2, 3], "init": "bool", "dtype": "bool"}, "x": {"shape": [2, 3]}, "y": {"shape": [1], "init": "zeros"}})],
    "ravel": [_ex("Already 2-D", {"x": {"shape": [3, 4]}})],
    "extract": [_ex("Keep the large values", {"cond": {"values": [[False, True, True], [False, False, True]], "shape": [2, 3], "dtype": "bool"}, "x": {"shape": [2, 3]}})],
    "nonzero": [_ex("A 1-D mask", {"x": {"values": [0, 3, 0, 5, 7], "shape": [5]}})],
    "searchsorted": [_ex("Values outside the range", {"a": {"shape": [4]}, "v": {"values": [-1.0, 1.5, 9.0], "shape": [3]}})],
    "exp": [_ex("On a vector", {"x": {"shape": [5], "init": "randn"}})],
    "abs": [_ex("On a vector", {"x": {"shape": [6], "init": "randn"}})],
    "clip": [_ex("Clip noise to [-0.5, 0.5]", {"x": {"shape": [2, 4], "init": "randn"}}, a_min=-0.5, a_max=0.5)],
    "greater": [_ex("Positive entries", {"x": {"shape": [2, 4], "init": "randn"}}, other=0.0)],
    "sum": [_ex("Everything", axis=None), _ex("Down the columns, keep dims", axis=0, keepdims=True)],
    "mean": [_ex("Everything", axis=None)],
    "max": [_ex("Down the columns", axis=0)],
    "argmax": [_ex("Flattened index", axis=None)],
    "std": [_ex("Sample std (like torch)", ddof=1)],
    "diff": [_ex("Second difference", n=2), _ex("Down the rows", axis=0)],
    "reshape": [_ex("Flatten with -1", shape=[-1]), _ex("Infer one axis", shape=[4, -1])],
    "transpose": [_ex("Swap the first two axes", axes=[1, 0, 2])],
    "swapaxes": [_ex("3-D: swap axes 0 and 2", {"x": {"shape": [2, 3, 4]}}, axis1=0, axis2=2)],
    "expand_dims": [_ex("Make a column", axis=1)],
    "squeeze": [_ex("Every size-1 axis", {"x": {"shape": [1, 4, 1]}}, axis=None)],
    "broadcast_to": [_ex("Stretch a row", {"x": {"shape": [1, 3]}}, shape=[4, 3])],
    "tile": [_ex("Columns only", reps=[1, 3])],
    "repeat": [_ex("Repeat rows", axis=0), _ex("Flatten first (axis=None)", axis=None)],
    "flip": [_ex("Flip both axes", axis=None)],
    "roll": [_ex("Shift rows down", axis=0)],
    "concatenate": [_ex("Along columns", axis=1)],
    "stack": [_ex("Along a new last axis", axis=2)],
    "split": [_ex("Split the rows", axis=0)],
    "pad": [_ex("Mirror the edges", mode="reflect")],
    "take": [_ex("Select columns", {"indices": {"shape": [2], "init": "randint", "dtype": "int64", "low": 0, "high": 4}}, axis=1)],
    "take_along_axis": [_ex("Along axis 0", {"indices": {"shape": [2, 4], "init": "randint", "dtype": "int64", "low": 0, "high": 3}}, axis=0)],
    "sort": [_ex("Down the columns", axis=0)],
    "argsort": [_ex("Down the columns", axis=0)],
    "matmul": [
        _ex("Vector @ matrix", {"a": {"shape": [4]}, "b": {"shape": [4, 2]}}),
        _ex("Batched (broadcast b)", {"a": {"shape": [2, 3, 4]}, "b": {"shape": [4, 2]}}),
    ],
    "dot": [_ex("Matrices (= matmul)", {"a": {"shape": [2, 3]}, "b": {"shape": [3, 2]}})],
    "outer": [_ex("Different lengths", {"a": {"shape": [2]}, "b": {"shape": [3]}})],
    "inner": [_ex("Two vectors", {"a": {"shape": [4]}, "b": {"shape": [4], "init": "ones"}})],
    "tensordot": [_ex("axes=0: outer product", {"a": {"shape": [2]}, "b": {"shape": [3]}}, axes=0),
                  _ex("axes=2: full contraction", {"a": {"shape": [2, 3]}, "b": {"shape": [2, 3]}}, axes=2)],
    "einsum": [
        _ex("Elementwise product", {"a": {"shape": [2, 3]}, "b": {"shape": [2, 3]}}, subscripts="ij,ij->ij"),
        _ex("a @ bᵀ", {"a": {"shape": [2, 3]}, "b": {"shape": [4, 3]}}, subscripts="ij,kj->ik"),
    ],
}


# ---- numpy-specific explainers -----------------------------------------------------------

LETTERS = "ijklmnopqrstuvwxyz"


def tensordot_equation(c: ex.Ctx) -> str | None:
    n = c.kw["axes"]
    ra, rb = c.ins[0].ndim, c.ins[1].ndim
    if n > min(ra, rb):
        return None
    a = LETTERS[:ra]
    shared = a[ra - n:]
    b = shared + LETTERS[ra:ra + rb - n]
    return f"{a},{b}->{a[:ra - n]}{b[n:]}"


def inner_equation(c: ex.Ctx) -> str | None:
    ra, rb = c.ins[0].ndim, c.ins[1].ndim
    if not ra or not rb:
        return None
    a = LETTERS[:ra - 1] + "z"
    b = LETTERS[ra - 1:ra + rb - 2] + "z"
    return f"{a},{b}->{a[:-1]}{b[:-1]}"


def dot_equation(c: ex.Ctx) -> str | None:
    return {(1, 1): "i,i->", (2, 2): "ij,jk->ik", (2, 1): "ij,j->i", (1, 2): "j,jk->k"}.get((c.ins[0].ndim, c.ins[1].ndim))


def minmax(fn: str) -> ex.Explainer:
    return lambda c, k, o: ex.call(fn, [c.ref(0, c.bcast(0, o)), c.ref(1, c.bcast(1, o))])


def stat(fn: str) -> ex.Explainer:
    """Reductions whose value is easier to take from NumPy than to rebuild (var, median, any, all)."""

    def explain(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
        refs = c.along(0, o, c.kw["axis"])
        label = fn if fn != "var" or c.kw["ddof"] == 0 else f"var (ddof={c.kw['ddof']})"
        return ex.call(label, refs, v=c.out(k, o))

    return explain


def std(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
    refs = c.along(0, o, c.kw["axis"])
    ddof = c.kw["ddof"]
    vals = [float(r.v) for r in refs]
    label = "std" if ddof == 0 else f"std (ddof={ddof})"
    return ex.call(label, refs, v=float(np.std(vals, ddof=ddof)))


def diff(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
    axis = c.kw["axis"] % c.ins[0].ndim

    def d(n: int, pos: int) -> ex.Node:
        if n == 0:
            src = list(o)
            src[axis] = pos
            return c.ref(0, tuple(src))
        return ex.sub(d(n - 1, pos + 1), d(n - 1, pos))

    return d(c.kw["n"], o[axis])


def argsort(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
    axis = c.kw["axis"] % c.ins[0].ndim
    refs = c.along(0, o, axis, keepdim=True)
    return ex.call(f"position of {ex.ordinal(o[axis] + 1)} smallest", refs, v=c.out(k, o))


def searchsorted(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
    a = [c.ref_flat(0, f) for f in range(c.ins[0].size)]
    v = c.ref(1, o)
    return ex.call("count of a < v", [v, *a], v=c.out(k, o))


def take(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
    axis = c.kw["axis"] % c.ins[0].ndim
    n_idx = c.ins[1].ndim
    idx = c.ref(1, o[axis:axis + n_idx])
    src = (*o[:axis], int(idx.v), *o[axis + n_idx:])
    return ex.pick(axis, idx, c.ref(0, src))


def linspace(c: ex.Ctx, k: int, o: tuple) -> ex.Node:
    return ex.linspace(ex.Ctx(c.ins, {"start": c.kw["start"], "end": c.kw["stop"], "steps": c.kw["num"]}, c.outs, c.deps), k, o)


def renamed(explainer: ex.Explainer, **names: str) -> ex.Explainer:
    """Reuse a torch-named explainer: renamed(cumsum, dim="axis") reads kw["axis"] as dim."""

    def explain(c: ex.Ctx, k: int, o: tuple) -> ex.Node | None:
        kw = {**c.kw, **{new: c.kw[old] for new, old in names.items()}}
        return explainer(ex.Ctx(c.ins, kw, c.outs, c.deps), k, o)

    return explain


AX = {"dim": "axis"}
AXK = {"dim": "axis", "keepdim": "keepdims"}

MATH: dict[str, tuple[str, ex.Explainer | None]] = {
    # creation
    "arange": ("out[i] = start + i · step", ex.arange),
    "linspace": ("out[i] = start + i · (stop − start) / (num − 1)", linspace),
    "zeros": ("out[…] = 0  (every element)", ex.fill),
    "ones": ("out[…] = 1  (every element)", ex.fill),
    "full": ("out[…] = fill_value  (every element)", ex.fill),
    "zeros_like": ("out[…] = 0, with x's shape and dtype", ex.fill),
    "ones_like": ("out[…] = 1, with x's shape and dtype", ex.fill),
    "full_like": ("out[…] = fill_value, with x's shape and dtype", ex.fill),
    "eye": ("out[i, j] = 1 if i = j else 0", ex.eye),
    "tril": ("out[i, j] = x[i, j] if j ≤ i + k else 0", renamed(ex.triangle(upper=False), diagonal="k")),
    "triu": ("out[i, j] = x[i, j] if j ≥ i + k else 0", renamed(ex.triangle(upper=True), diagonal="k")),
    "diag": ("out[i, i + k] = x[i], every other element is 0  (values move, no math)", ex.copy),
    "meshgrid": ("X[i, j] = x[j],  Y[i, j] = y[i]  (values copied, no math)", ex.copy),
    # elementwise
    "add": ("out[i, j] = x[i, j] + y[j]   (y is reused for every row i: broadcasting)", ex.binary("add")),
    "multiply": ("out[i, j] = x[i, 0] · y[0, j]   (both broadcast to (3, 4))", ex.binary("mul")),
    "subtract": ("out[i, j] = x[i, j] − y[i, j]", ex.binary("sub")),
    "divide": ("out[i, j] = x[i, j] / y[i, j]", ex.binary("div")),
    "power": ("out[i, j] = x[i, j] ^ p", renamed(ex.power, exponent="p")),
    "exp": ("out[i, j] = e ^ x[i, j]", ex.unary("exp")),
    "log": ("out[i, j] = ln(x[i, j])", ex.unary("log")),
    "sqrt": ("out[i, j] = √x[i, j]", ex.unary("sqrt")),
    "abs": ("out[i, j] = |x[i, j]|", ex.unary("abs")),
    "clip": ("out[i, j] = min(max(x[i, j], a_min), a_max)", renamed(ex.clamp, min="a_min", max="a_max")),
    "where": ("out[i, j] = x[i, j] if cond[i, j] else y[i, j]", ex.where_op),
    "greater": ("out[i, j] = x[i, j] > other", ex.greater),
    "maximum": ("out[i, j] = max(x[i, j], y[j])", minmax("max")),
    "minimum": ("out[i, j] = min(x[i, j], y[j])", minmax("min")),
    "square": ("out[i, j] = x[i, j]²", lambda c, k, o: ex.pow_(c.ref(0, o), ex.const(2))),
    "round": ("out[i, j] = x[i, j] rounded to `decimals` places (ties to even)",
              lambda c, k, o: ex.call("round", [c.ref(0, o)], v=c.out(k, o))),
    "floor": ("out[i, j] = ⌊x[i, j]⌋", ex.unary("floor")),
    "sign": ("out[i, j] = −1, 0 or 1", ex.unary("sign")),
    "mod": ("out[i, j] = x[i, j] mod y[j]", lambda c, k, o: ex.call("mod", [c.ref(0, c.bcast(0, o)), c.ref(1, c.bcast(1, o))], v=c.out(k, o))),
    "sin": ("out[i, j] = sin(x[i, j])", ex.unary("sin")),
    "cos": ("out[i, j] = cos(x[i, j])", ex.unary("cos")),
    # reduction
    "sum": ("out[i] = Σⱼ x[i, j]", renamed(ex.reduce("sum"), **AXK)),
    "mean": ("out[i] = (Σⱼ x[i, j]) / n", renamed(ex.reduce("mean"), **AXK)),
    "max": ("out[i] = maxⱼ x[i, j]", renamed(ex.reduce("max"), **AXK)),
    "argmax": ("out[i] = argmaxⱼ x[i, j]  (position of the largest)", renamed(ex.reduce("argmax"), **AX)),
    "min": ("out[i] = minⱼ x[i, j]", renamed(ex.reduce("min"), **AXK)),
    "argmin": ("out[i] = argminⱼ x[i, j]  (position of the smallest)", renamed(ex.reduce("argmin"), **AX)),
    "var": ("out[i] = Σⱼ (x[i, j] − mean)² / (n − ddof)", stat("var")),
    "median": ("out[i] = middle value of sorted x[i, :]", stat("median")),
    "cumprod": ("out[i, j] = x[i, 0] · x[i, 1] · … · x[i, j]", renamed(ex.cumprod, **AX)),
    "any": ("out[i] = x[i, 0] or x[i, 1] or …", stat("any")),
    "all": ("out[i] = x[i, 0] and x[i, 1] and …", stat("all")),
    "prod": ("out[i] = Πⱼ x[i, j]", renamed(ex.reduce("prod"), **AX)),
    "cumsum": ("out[i, j] = x[i, 0] + x[i, 1] + … + x[i, j]", renamed(ex.cumsum, **AX)),
    "std": ("out[i] = √( Σⱼ (x[i, j] − mean)² / (n − ddof) )", std),
    "norm": ("out[i] = √( Σⱼ x[i, j]² )", renamed(ex.reduce("norm"), **AX)),
    "diff": ("out[i, j] = x[i, j + 1] − x[i, j]   (applied n times)", diff),
    # shape: values move, no arithmetic
    "reshape": ("out[…] = x[same position in row-major order]  (values move, no math)", ex.copy),
    "transpose": ("out[i, j, k] = x[j, k, i]  for axes (2, 0, 1)  (values move, no math)", ex.copy),
    "swapaxes": ("out[i, j] = x[j, i]  (values move, no math)", ex.copy),
    "ravel": ("out[n] = x[n-th element in row-major order]  (values move, no math)", ex.copy),
    "expand_dims": ("same values, a size-1 axis inserted at axis  (no math)", ex.copy),
    "squeeze": ("same values, size-1 axes removed  (no math)", ex.copy),
    "broadcast_to": ("out[i, j] = x[i, 0]  (size-1 axis reused, no copy, no math)", ex.copy),
    "tile": ("out[i, j] = x[i mod rows, j mod cols]  (tiled, no math)", ex.copy),
    "repeat": ("out[i, j] = x[i, j // repeats]  (each element repeated in place, no math)", ex.copy),
    "flip": ("out[i, j] = x[i, cols − 1 − j]  (values move, no math)", ex.copy),
    "roll": ("out[i, j] = x[i, (j − shift) mod cols]  (values move, no math)", ex.copy),
    "concatenate": ("out = a's rows, then b's rows  (values move, no math)", ex.copy),
    "stack": ("out[0] = a, out[1] = b  (new leading axis, no math)", ex.copy),
    "vstack": ("out = a's rows, then b's rows  (values move, no math)", ex.copy),
    "hstack": ("out = a's columns, then b's columns  (values move, no math)", ex.copy),
    "split": ("out0 / out1 = consecutive slices of x along axis  (no math)", ex.copy),
    "pad": ("out = x surrounded by pad values (constant) or edge/mirrored/wrapped copies", ex.copy),
    # indexing
    "take": ("out[i, j] = x[indices[i], j]", take),
    "take_along_axis": ("out[i, j] = x[i, indices[i, j]]", renamed(ex.gather, **AX)),
    "extract": ("out = the x[i, j] where cond[i, j] is True, in row-major order", ex.copy),
    "sort": ("out[i, r] = r-th smallest of x[i, :]", renamed(ex.ranked(None, False), **AX)),
    "argsort": ("out[i, r] = position of the r-th smallest of x[i, :]", argsort),
    "searchsorted": ("out[n] = number of elements of a that are < v[n]", searchsorted),
    # linear algebra
    "matmul": ("out[i, j] = Σₖ a[i, k] · b[k, j]   (row i of a · column j of b)", ex.einsum_eq(ex.matmul_equation)),
    "dot": ("out = Σᵢ a[i] · b[i]", ex.einsum_eq(dot_equation)),
    "outer": ("out[i, j] = a[i] · b[j]", ex.einsum_eq("i,j->ij")),
    "inner": ("out[i, j] = Σₖ a[i, k] · b[j, k]   (last axes meet)", ex.einsum_eq(inner_equation)),
    "tensordot": ("sum over the last `axes` axes of a and the first `axes` axes of b", ex.einsum_eq(tensordot_equation)),
    "trace": ("out = Σᵢ x[i, i]", lambda c, k, o: ex.add([c.ref(0, (i, i)) for i in range(min(c.ins[0].shape))])),
    "inv": ("x @ out = I   (every output element depends on every input element)", None),
    "det": ("out = Σ over permutations σ of sign(σ) · Πᵢ x[i, σ(i)]", None),
    "einsum": ("letters in the output are kept; every other letter is summed over",
               ex.einsum_eq(lambda c: c.kw["subscripts"])),
}

