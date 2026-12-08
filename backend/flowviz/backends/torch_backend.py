from __future__ import annotations

from typing import Any

import numpy as np
import torch
import torch.nn.functional as F

from .. import explain as ex
from ..core import Backend, OpSpec, Param, TensorArg

T = TensorArg


def dim(default: int | None = 1, optional: bool = False) -> Param:
    return Param("dim", "optional_int" if optional else "int", default, help="Axis to operate on")


class TorchBackend(Backend):
    name = "torch"
    label = "PyTorch"

    @property
    def version(self) -> str:
        return torch.__version__

    def from_numpy(self, arr: np.ndarray) -> torch.Tensor:
        return torch.tensor(arr)

    def to_numpy(self, value: Any) -> np.ndarray:
        if isinstance(value, torch.Tensor):
            if value.dtype in (torch.float16, torch.bfloat16):
                value = value.float()  # numpy has no bfloat16; widen for display
            return value.detach().cpu().numpy()
        return np.asarray(value)

    def dtype_name(self, value: Any, arr: np.ndarray) -> str:
        if isinstance(value, torch.Tensor):
            return str(value.dtype).removeprefix("torch.")
        return str(arr.dtype)

    def seed(self, seed: int) -> None:
        torch.manual_seed(seed)

    code_prefix = "torch"

    def api_ref(self, op_name: str) -> tuple[Any, str]:
        qualname = API_NAMES.get(op_name, f"torch.{op_name}")
        obj: Any = torch
        for part in qualname.split(".")[1:]:
            obj = getattr(obj, part, None)
        return obj, qualname

    def docs_url(self, qualname: str) -> str:
        return f"https://pytorch.org/docs/stable/generated/{qualname}.html"

    def format_value(self, arr: np.ndarray, dtype: str) -> str:
        t = torch.from_numpy(np.array(arr, copy=True))  # np.ascontiguousarray would turn 0-d into 1-d
        if dtype in ("float16", "bfloat16"):
            t = t.to(getattr(torch, dtype))
        return repr(t)

    def extra_examples(self, op_name: str) -> list[tuple[str, dict]]:
        return EXTRA_EXAMPLES.get(op_name, [])

    def code_header(self, spec: OpSpec, code: str) -> list[str]:
        lines = ["import torch"]
        if "F." in code:
            lines.append("import torch.nn.functional as F")
        if spec.name in RANDOM_OPS:
            lines.append("torch.manual_seed(0)  # random op: fix the seed to reproduce this output")
        return lines

    def split_outputs(self, result: Any) -> list[tuple[str, Any]]:
        # torch.return_types (max, sort, topk, ...) are structseqs, not namedtuples.
        fields = [f for f in ("values", "indices") if hasattr(result, f)]
        if isinstance(result, tuple) and len(fields) == len(result):
            return [(f, getattr(result, f)) for f in fields]
        return super().split_outputs(result)

    def build_ops(self) -> list[OpSpec]:
        x34 = [T("x", (3, 4))]
        ops = [
            # ---------------------------------------------------------- creation
            OpSpec("arange", "Creation", lambda start, end, step: torch.arange(start, end, step),
                   params=[Param("start", "int", 0), Param("end", "int", 10), Param("step", "int", 1)],
                   code="torch.arange({start}, {end}, {step})",
                   doc="Values from start (inclusive) to end (exclusive) spaced by step."),
            OpSpec("linspace", "Creation", lambda start, end, steps: torch.linspace(start, end, steps),
                   params=[Param("start", "float", 0.0), Param("end", "float", 1.0), Param("steps", "int", 5)],
                   code="torch.linspace({start}, {end}, {steps})",
                   doc="`steps` evenly spaced values from start to end, both inclusive."),
            OpSpec("zeros", "Creation", lambda size: torch.zeros(size), params=[Param("size", "int_list", [3, 4])],
                   code="torch.zeros({size})", doc="A tensor of the given shape filled with 0 (float32)."),
            OpSpec("ones", "Creation", lambda size: torch.ones(size), params=[Param("size", "int_list", [3, 4])],
                   code="torch.ones({size})", doc="A tensor of the given shape filled with 1 (float32)."),
            OpSpec("full", "Creation", lambda size, fill_value: torch.full(size, fill_value),
                   params=[Param("size", "int_list", [3, 4]), Param("fill_value", "float", 7.0)],
                   code="torch.full({size}, {fill_value})", doc="A tensor of the given shape filled with one value."),
            OpSpec("zeros_like", "Creation", torch.zeros_like, [T("x", (2, 3), "randn")], code="torch.zeros_like({x})",
                   doc="Zeros with the same shape and dtype as x (x's values are ignored)."),
            OpSpec("ones_like", "Creation", torch.ones_like, [T("x", (2, 3), "randn")], code="torch.ones_like({x})",
                   doc="Ones with the same shape and dtype as x (x's values are ignored)."),
            OpSpec("eye", "Creation", lambda n: torch.eye(n), params=[Param("n", "int", 4)],
                   code="torch.eye({n})", doc="Identity matrix."),
            OpSpec("tril", "Creation", lambda x, diagonal: torch.tril(x, diagonal), [T("x", (4, 4))],
                   [Param("diagonal", "int", 0)], "torch.tril({x}, diagonal={diagonal})",
                   "Keep the lower triangle (including `diagonal`), zero the rest."),
            OpSpec("triu", "Creation", lambda x, diagonal: torch.triu(x, diagonal), [T("x", (4, 4))],
                   [Param("diagonal", "int", 0)], "torch.triu({x}, diagonal={diagonal})",
                   "Keep the upper triangle, zero the rest."),

            # ------------------------------------------------------- elementwise
            OpSpec("add", "Elementwise", lambda x, y: torch.add(x, y), [T("x", (3, 4)), T("y", (4,))],
                   code="torch.add({x}, {y})",
                   doc="Elementwise sum. Default shapes (3,4)+(4,) show broadcasting: y is reused for every row."),
            OpSpec("mul", "Elementwise", lambda x, y: torch.mul(x, y), [T("x", (3, 1)), T("y", (1, 4))],
                   code="torch.mul({x}, {y})",
                   doc="Elementwise product. (3,1)*(1,4) broadcasts to an outer product of shape (3,4)."),
            OpSpec("sub", "Elementwise", lambda x, y: torch.sub(x, y), [T("x", (3, 4)), T("y", (3, 4), "ones")],
                   code="torch.sub({x}, {y})", doc="Elementwise difference."),
            OpSpec("div", "Elementwise", lambda x, y: torch.div(x, y), [T("x", (3, 4)), T("y", (3, 4), "randint", low=1, high=4)],
                   code="torch.div({x}, {y})", doc="Elementwise true division."),
            OpSpec("pow", "Elementwise", lambda x, exponent: torch.pow(x, exponent), x34,
                   [Param("exponent", "float", 2.0)], "torch.pow({x}, {exponent})", "Raise each element to a power."),
            OpSpec("exp", "Elementwise", torch.exp, [T("x", (3, 4), "randn")], code="torch.exp({x})", doc="e^x elementwise."),
            OpSpec("log", "Elementwise", torch.log, [T("x", (3, 4), "rand")], code="torch.log({x})", doc="Natural log; log(0) = -inf."),
            OpSpec("sqrt", "Elementwise", torch.sqrt, x34, code="torch.sqrt({x})", doc="Square root elementwise."),
            OpSpec("abs", "Elementwise", torch.abs, [T("x", (3, 4), "randn")], code="torch.abs({x})", doc="Absolute value."),
            OpSpec("clamp", "Elementwise", lambda x, min, max: torch.clamp(x, min, max), x34,
                   [Param("min", "float", 2.0), Param("max", "float", 8.0)],
                   "torch.clamp({x}, min={min}, max={max})", "Limit every element to [min, max]."),
            OpSpec("where", "Elementwise", lambda cond, x, y: torch.where(cond, x, y),
                   [T("cond", (3, 4), "bool", "bool"), T("x", (3, 4)), T("y", (3, 4), "zeros")],
                   code="torch.where({cond}, {x}, {y})", doc="Pick x where cond is True, else y."),
            OpSpec("gt", "Elementwise", lambda x, other: torch.gt(x, other), x34, [Param("other", "float", 5.0)],
                   "torch.gt({x}, {other})", "Elementwise x > other → bool tensor."),

            # -------------------------------------------------------- activation
            OpSpec("relu", "Activation", F.relu, [T("x", (3, 4), "randn")], code="F.relu({x})", doc="max(0, x)."),
            OpSpec("sigmoid", "Activation", torch.sigmoid, [T("x", (3, 4), "randn")], code="torch.sigmoid({x})", doc="1 / (1 + e^-x)."),
            OpSpec("tanh", "Activation", torch.tanh, [T("x", (3, 4), "randn")], code="torch.tanh({x})", doc="Hyperbolic tangent."),
            OpSpec("softmax", "Activation", lambda x, dim: F.softmax(x, dim=dim), [T("x", (3, 4), "randn")], [dim()],
                   "F.softmax({x}, dim={dim})", "Exponentiate and normalize along `dim` so each slice sums to 1."),
            OpSpec("dropout", "Activation", lambda x, p: F.dropout(x, p=p, training=True), [T("x", (3, 4), "ones")],
                   [Param("p", "float", 0.5)], "F.dropout({x}, p={p}, training=True)",
                   "Zero each element with probability p, scale survivors by 1/(1-p)."),

            # --------------------------------------------------------- reduction
            OpSpec("sum", "Reduction", lambda x, dim, keepdim: torch.sum(x) if dim is None else torch.sum(x, dim=dim, keepdim=keepdim),
                   x34, [dim(1, optional=True), Param("keepdim", "bool", False)],
                   "torch.sum({x}, dim={dim}, keepdim={keepdim})", "Sum over `dim` (None = all elements)."),
            OpSpec("mean", "Reduction", lambda x, dim, keepdim: torch.mean(x) if dim is None else torch.mean(x, dim=dim, keepdim=keepdim),
                   x34, [dim(1, optional=True), Param("keepdim", "bool", False)],
                   "torch.mean({x}, dim={dim}, keepdim={keepdim})", "Mean over `dim`."),
            OpSpec("max", "Reduction", lambda x, dim: torch.max(x, dim=dim), [T("x", (3, 4), "randint")], [dim()],
                   "torch.max({x}, dim={dim})", "Max along `dim`; returns (values, indices)."),
            OpSpec("argmax", "Reduction", lambda x, dim: torch.argmax(x, dim=dim), [T("x", (3, 4), "randint")], [dim()],
                   "torch.argmax({x}, dim={dim})", "Index of the max along `dim`."),
            OpSpec("prod", "Reduction", lambda x, dim: torch.prod(x, dim=dim), [T("x", (3, 4), "randint", low=1, high=4)], [dim()],
                   "torch.prod({x}, dim={dim})", "Product along `dim`."),
            OpSpec("cumsum", "Reduction", lambda x, dim: torch.cumsum(x, dim=dim), x34, [dim()],
                   "torch.cumsum({x}, dim={dim})", "Running sum along `dim`: out[i] reads x[0..i]."),
            OpSpec("std", "Reduction", lambda x, dim: torch.std(x, dim=dim), [T("x", (3, 4), "randn")], [dim()],
                   "torch.std({x}, dim={dim})", "Standard deviation along `dim` (unbiased)."),
            OpSpec("norm", "Reduction", lambda x, dim: torch.linalg.vector_norm(x, dim=dim), x34, [dim()],
                   "torch.linalg.vector_norm({x}, dim={dim})", "L2 norm along `dim`."),

            # ------------------------------------------------------------- shape
            OpSpec("reshape", "Shape", lambda x, shape: torch.reshape(x, shape), x34, [Param("shape", "int_list", [2, 6])],
                   "torch.reshape({x}, {shape})", "Same elements in row-major order, new shape. -1 infers one dim."),
            OpSpec("permute", "Shape", lambda x, dims: torch.permute(x, dims), [T("x", (2, 3, 4))], [Param("dims", "int_list", [2, 0, 1])],
                   "torch.permute({x}, {dims})", "Reorder dimensions."),
            OpSpec("transpose", "Shape", lambda x, dim0, dim1: torch.transpose(x, dim0, dim1), x34,
                   [Param("dim0", "int", 0), Param("dim1", "int", 1)],
                   "torch.transpose({x}, {dim0}, {dim1})", "Swap two dimensions."),
            OpSpec("flatten", "Shape", lambda x, start_dim: torch.flatten(x, start_dim), [T("x", (2, 3, 2))],
                   [Param("start_dim", "int", 0)], "torch.flatten({x}, start_dim={start_dim})", "Collapse dims from start_dim on into one."),
            OpSpec("unsqueeze", "Shape", lambda x, dim: torch.unsqueeze(x, dim), [T("x", (4,))], [dim(0)],
                   "torch.unsqueeze({x}, {dim})", "Insert a size-1 dimension."),
            OpSpec("squeeze", "Shape", lambda x, dim: torch.squeeze(x, dim), [T("x", (1, 4))], [dim(0)],
                   "torch.squeeze({x}, {dim})", "Remove a size-1 dimension."),
            OpSpec("expand", "Shape", lambda x, size: x.expand(*size), [T("x", (3, 1))], [Param("size", "int_list", [3, 4])],
                   "{x}.expand(*{size})", "Broadcast size-1 dims without copying."),
            OpSpec("repeat", "Shape", lambda x, repeats: x.repeat(*repeats), [T("x", (2, 2))], [Param("repeats", "int_list", [2, 3])],
                   "{x}.repeat(*{repeats})", "Tile the tensor along each dim."),
            OpSpec("flip", "Shape", lambda x, dims: torch.flip(x, dims), x34, [Param("dims", "int_list", [1])],
                   "torch.flip({x}, {dims})", "Reverse order along dims."),
            OpSpec("roll", "Shape", lambda x, shifts, dims: torch.roll(x, shifts, dims), x34,
                   [Param("shifts", "int", 1), Param("dims", "int", 1)],
                   "torch.roll({x}, {shifts}, {dims})", "Circularly shift elements along a dim."),
            OpSpec("cat", "Shape", lambda a, b, dim: torch.cat([a, b], dim=dim), [T("a", (2, 3)), T("b", (2, 3), "ones")], [dim(0)],
                   "torch.cat([{a}, {b}], dim={dim})", "Join along an existing dim."),
            OpSpec("stack", "Shape", lambda a, b, dim: torch.stack([a, b], dim=dim), [T("a", (2, 3)), T("b", (2, 3), "ones")], [dim(0)],
                   "torch.stack([{a}, {b}], dim={dim})", "Join along a new dim."),
            OpSpec("chunk", "Shape", lambda x, chunks, dim: torch.chunk(x, chunks, dim), [T("x", (4, 4))],
                   [Param("chunks", "int", 2), dim(1)], "torch.chunk({x}, {chunks}, dim={dim})", "Split into equal-ish pieces."),

            # ---------------------------------------------------------- indexing
            OpSpec("gather", "Indexing", lambda x, index, dim: torch.gather(x, dim, index),
                   [T("x", (3, 4)), T("index", (3, 2), "randint", "int64", 0, 4)], [dim()],
                   "torch.gather({x}, {dim}, {index})", "out[i][j] = x[i][index[i][j]] for dim=1."),
            OpSpec("index_select", "Indexing", lambda x, index, dim: torch.index_select(x, dim, index),
                   [T("x", (3, 4)), T("index", (3,), "randint", "int64", 0, 3)], [dim(0)],
                   "torch.index_select({x}, {dim}, {index})", "Pick whole slices along `dim`."),
            OpSpec("masked_fill", "Indexing", lambda x, mask, value: x.masked_fill(mask, value),
                   [T("x", (3, 4)), T("mask", (3, 4), "bool", "bool")], [Param("value", "float", -1.0)],
                   "{x}.masked_fill({mask}, {value})", "Replace elements where mask is True."),
            OpSpec("narrow", "Indexing", lambda x, dim, start, length: torch.narrow(x, dim, start, length), [T("x", (4, 5))],
                   [dim(1), Param("start", "int", 1), Param("length", "int", 3)],
                   "torch.narrow({x}, {dim}, {start}, {length})", "Contiguous slice along a dim."),
            OpSpec("topk", "Indexing", lambda x, k, dim: torch.topk(x, k, dim), [T("x", (3, 5), "randint")],
                   [Param("k", "int", 2), dim()], "torch.topk({x}, {k}, dim={dim})", "k largest values and their indices."),
            OpSpec("sort", "Indexing", lambda x, dim, descending: torch.sort(x, dim=dim, descending=descending), [T("x", (3, 4), "randint")],
                   [dim(), Param("descending", "bool", False)],
                   "torch.sort({x}, dim={dim}, descending={descending})", "Sorted values and their original indices."),

            # ---------------------------------------------------- linear algebra
            OpSpec("matmul", "Linear algebra", torch.matmul, [T("a", (3, 4)), T("b", (4, 2))], code="torch.matmul({a}, {b})",
                   doc="out[i][j] = Σ_k a[i][k] · b[k][j]: row i of a meets column j of b."),
            OpSpec("bmm", "Linear algebra", torch.bmm, [T("a", (2, 2, 3)), T("b", (2, 3, 2))], code="torch.bmm({a}, {b})",
                   doc="Batched matmul: an independent matmul per leading index."),
            OpSpec("outer", "Linear algebra", torch.outer, [T("a", (3,)), T("b", (4,))], code="torch.outer({a}, {b})",
                   doc="out[i][j] = a[i] · b[j]."),
            OpSpec("dot", "Linear algebra", torch.dot, [T("a", (4,)), T("b", (4,), "ones")], code="torch.dot({a}, {b})",
                   doc="Sum of elementwise products of two 1-D tensors."),
            OpSpec("einsum", "Linear algebra", lambda a, b, equation: torch.einsum(equation, a, b),
                   [T("a", (3, 4)), T("b", (4, 2))], [Param("equation", "str", "ij,jk->ik")],
                   "torch.einsum({equation}, {a}, {b})", "General tensor contraction by index notation."),

            # ---------------------------------------------------------------- nn
            OpSpec("linear", "Neural net", lambda x, weight, bias: F.linear(x, weight, bias),
                   [T("x", (2, 3)), T("weight", (4, 3), "randn"), T("bias", (4,), "zeros")],
                   code="F.linear({x}, {weight}, {bias})", doc="x @ weight.T + bias."),
            OpSpec("conv1d", "Neural net", lambda x, weight, stride, padding: F.conv1d(x, weight, stride=stride, padding=padding),
                   [T("x", (1, 1, 8)), T("weight", (1, 1, 3), "ones")], [Param("stride", "int", 1), Param("padding", "int", 0)],
                   "F.conv1d({x}, {weight}, stride={stride}, padding={padding})", "Slide a kernel along the last dim."),
            OpSpec("conv2d", "Neural net", lambda x, weight, stride, padding: F.conv2d(x, weight, stride=stride, padding=padding),
                   [T("x", (1, 1, 5, 5)), T("weight", (1, 1, 3, 3), "ones")], [Param("stride", "int", 1), Param("padding", "int", 0)],
                   "F.conv2d({x}, {weight}, stride={stride}, padding={padding})",
                   "Each output pixel reads a kernel-sized window of the input. Hover to see receptive fields."),
            OpSpec("max_pool2d", "Neural net", lambda x, kernel_size, stride: F.max_pool2d(x, kernel_size, stride),
                   [T("x", (1, 1, 4, 4), "randint")], [Param("kernel_size", "int", 2), Param("stride", "int", 2)],
                   "F.max_pool2d({x}, {kernel_size}, {stride})", "Max over each window."),
            OpSpec("avg_pool2d", "Neural net", lambda x, kernel_size, stride: F.avg_pool2d(x, kernel_size, stride),
                   [T("x", (1, 1, 4, 4))], [Param("kernel_size", "int", 2), Param("stride", "int", 2)],
                   "F.avg_pool2d({x}, {kernel_size}, {stride})", "Average over each window."),
            OpSpec("pad", "Neural net", lambda x, pad, mode: F.pad(x, pad, mode=mode), [T("x", (1, 3, 3))],
                   [Param("pad", "int_list", [1, 1, 1, 1]), Param("mode", "choice", "constant", ["constant", "reflect", "replicate", "circular"])],
                   "F.pad({x}, {pad}, mode={mode})", "Pad the last dims; pad lists (left, right, top, bottom, ...)."),
            OpSpec("layer_norm", "Neural net", lambda x, n: F.layer_norm(x, x.shape[-n:]), [T("x", (2, 4), "randn")],
                   [Param("n", "int", 1, help="Normalize over the last n dims")],
                   "F.layer_norm({x}, {x}.shape[-{n}:])", "Normalize over the last n dims to mean 0, std 1."),
                ]
        for op in ops:
            op.rule, op.explain = MATH.get(op.name, ("", None))
        return ops


# Where each op lives in torch (default: torch.<op>), for signatures and docs links.
API_NAMES = {
    **{n: f"torch.nn.functional.{n}" for n in (
        "relu", "softmax", "dropout", "linear", "conv1d", "conv2d", "max_pool2d", "avg_pool2d", "pad", "layer_norm",
    )},
    **{n: f"torch.Tensor.{n}" for n in ("expand", "repeat", "masked_fill")},
    "norm": "torch.linalg.vector_norm",
}


RANDOM_OPS = {"dropout"}  # examples run these right after torch.manual_seed(0)


def _ex(title: str, inputs: dict | None = None, **params: Any) -> tuple[str, dict]:
    return title, {"inputs": inputs or {}, "params": params}


# Hand-picked Syntax-tab examples beyond "Basic usage": each shows one more idea.
EXTRA_EXAMPLES: dict[str, list[tuple[str, dict]]] = {
    "arange": [_ex("Custom step", start=2, end=20, step=3), _ex("Negative start", start=-5, end=5, step=2)],
    "linspace": [_ex("Symmetric range", start=-1.0, end=1.0, steps=9)],
    "eye": [_ex("3×3 identity", n=3)],
    "zeros": [_ex("A vector", size=[5]), _ex("3-D", size=[2, 3, 4])],
    "ones": [_ex("A vector", size=[5]), _ex("A column", size=[3, 1])],
    "full": [_ex("Fill with -1", size=[2, 2], fill_value=-1.0)],
    "zeros_like": [_ex("Integer input keeps int64", {"x": {"shape": [2, 3], "init": "randint", "dtype": "int64"}})],
    "ones_like": [_ex("A vector", {"x": {"shape": [4]}})],
    "add": [
        _ex("Broadcast a column", {"x": {"shape": [3, 4]}, "y": {"shape": [3, 1]}}),
        _ex("Same shapes", {"x": {"shape": [2, 3]}, "y": {"shape": [2, 3], "init": "ones"}}),
    ],
    "mul": [_ex("Same shapes (elementwise)", {"x": {"shape": [2, 3]}, "y": {"shape": [2, 3], "init": "randn"}})],
    "sub": [_ex("Broadcast a row", {"x": {"shape": [3, 4]}, "y": {"shape": [4]}})],
    "div": [_ex("Random numerator", {"x": {"shape": [2, 3], "init": "randn"}, "y": {"shape": [2, 3], "init": "randint", "low": 1, "high": 4}})],
    "pow": [_ex("Square root via exponent", exponent=0.5), _ex("Cube", exponent=3.0)],
    "exp": [_ex("On a vector", {"x": {"shape": [5], "init": "randn"}})],
    "log": [_ex("On a vector", {"x": {"shape": [5], "init": "rand"}})],
    "sqrt": [_ex("On a vector", {"x": {"shape": [6]}})],
    "abs": [_ex("On a vector", {"x": {"shape": [6], "init": "randn"}})],
    "clamp": [_ex("Clip noise to [-0.5, 0.5]", {"x": {"shape": [2, 4], "init": "randn"}}, min=-0.5, max=0.5)],
    "where": [_ex("Broadcast the fallback", {"cond": {"shape": [2, 3], "init": "bool", "dtype": "bool"}, "x": {"shape": [2, 3]}, "y": {"shape": [1], "init": "zeros"}})],
    "gt": [_ex("Positive entries", {"x": {"shape": [2, 4], "init": "randn"}}, other=0.0)],
    "relu": [_ex("On a vector", {"x": {"shape": [6], "init": "randn"}})],
    "sigmoid": [_ex("On a vector", {"x": {"shape": [6], "init": "randn"}})],
    "tanh": [_ex("On a vector", {"x": {"shape": [6], "init": "randn"}})],
    "dropout": [_ex("Lower drop rate", p=0.2)],
    "reshape": [_ex("Flatten with -1", shape=[-1]), _ex("Infer one dim", shape=[4, -1])],
    "permute": [_ex("Swap the first two dims", dims=[1, 0, 2])],
    "transpose": [_ex("3-D: swap dims 0 and 2", {"x": {"shape": [2, 3, 4]}}, dim0=0, dim1=2)],
    "expand": [_ex("Expand a row", {"x": {"shape": [1, 3]}}, size=[4, 3]), _ex("Keep a dim with -1", {"x": {"shape": [3, 1]}}, size=[-1, 2])],
    "repeat": [_ex("Repeat columns only", repeats=[1, 3])],
    "flip": [_ex("Flip both dims", dims=[0, 1])],
    "gather": [_ex("Gather along dim 0", {"index": {"shape": [2, 4], "init": "randint", "dtype": "int64", "low": 0, "high": 3}}, dim=0)],
    "masked_fill": [_ex("Fill with zero", value=0.0)],
    "matmul": [
        _ex("Vector @ matrix", {"a": {"shape": [4]}, "b": {"shape": [4, 2]}}),
        _ex("Batched (broadcast b)", {"a": {"shape": [2, 3, 4]}, "b": {"shape": [4, 2]}}),
    ],
    "bmm": [_ex("Batch of row × column", {"a": {"shape": [3, 1, 2]}, "b": {"shape": [3, 2, 1]}})],
    "outer": [_ex("Different lengths", {"a": {"shape": [2]}, "b": {"shape": [3]}})],
    "dot": [_ex("Random vectors", {"a": {"shape": [4], "init": "randn"}, "b": {"shape": [4], "init": "randn"}})],
    "einsum": [
        _ex("Elementwise product", {"a": {"shape": [2, 3]}, "b": {"shape": [2, 3]}}, equation="ij,ij->ij"),
        _ex("a @ bᵀ", {"a": {"shape": [2, 3]}, "b": {"shape": [4, 3]}}, equation="ij,kj->ik"),
    ],
    "linear": [_ex("One sample", {"x": {"shape": [1, 3]}, "weight": {"shape": [2, 3], "init": "randn"}, "bias": {"shape": [2], "init": "ones"}})],
    "layer_norm": [_ex("Normalize over last 2 dims", {"x": {"shape": [2, 2, 3], "init": "randn"}}, n=2)],
    "sum": [_ex("Everything", dim=None)],
    "mean": [_ex("Everything", dim=None)],
    "conv1d": [_ex("Same-length output", padding=1)],
    "max_pool2d": [_ex("Overlapping windows", {"x": {"shape": [1, 1, 4, 4], "init": "randint"}}, kernel_size=2, stride=1)],
    "avg_pool2d": [_ex("Overlapping windows", kernel_size=2, stride=1)],
    "cat": [_ex("Along columns", dim=1)],
    "stack": [_ex("Along a new last dim", dim=2)],
    "unsqueeze": [_ex("Make a column", dim=1)],
    "squeeze": [_ex("Squeeze the last dim", {"x": {"shape": [4, 1]}}, dim=1)],
    "flatten": [_ex("Keep the first dim", start_dim=1)],
    "narrow": [_ex("Rows instead of columns", dim=0, start=1, length=2)],
    "index_select": [_ex("Select columns", {"index": {"shape": [2], "init": "randint", "dtype": "int64", "low": 0, "high": 4}}, dim=1)],
}


# Rule shown on the math card + explainer that expands it per output element.
# Notation: Σ sum, Π product, · multiply; indices i, j, k as in the code's shapes.
MATH: dict[str, tuple[str, ex.Explainer | None]] = {
    # creation
    "arange": ("out[i] = start + i · step", ex.arange),
    "linspace": ("out[i] = start + i · (end − start) / (steps − 1)", ex.linspace),
    "eye": ("out[i, j] = 1 if i = j else 0", ex.eye),
    "zeros": ("out[…] = 0  (every element)", ex.fill),
    "ones": ("out[…] = 1  (every element)", ex.fill),
    "full": ("out[…] = fill_value  (every element)", ex.fill),
    "zeros_like": ("out[…] = 0, with x's shape and dtype", ex.fill),
    "ones_like": ("out[…] = 1, with x's shape and dtype", ex.fill),
    "tril": ("out[i, j] = x[i, j] if j ≤ i + diagonal else 0", ex.triangle(upper=False)),
    "triu": ("out[i, j] = x[i, j] if j ≥ i + diagonal else 0", ex.triangle(upper=True)),
    # elementwise (with broadcasting: size-1 / missing dims are reused)
    "add": ("out[i, j] = x[i, j] + y[j]   (y is reused for every row i: broadcasting)", ex.binary("add")),
    "mul": ("out[i, j] = x[i, 0] · y[0, j]   (both broadcast to (3, 4))", ex.binary("mul")),
    "sub": ("out[i, j] = x[i, j] − y[i, j]", ex.binary("sub")),
    "div": ("out[i, j] = x[i, j] / y[i, j]", ex.binary("div")),
    "pow": ("out[i, j] = x[i, j] ^ exponent", ex.power),
    "exp": ("out[i, j] = e ^ x[i, j]", ex.unary("exp")),
    "log": ("out[i, j] = ln(x[i, j])", ex.unary("log")),
    "sqrt": ("out[i, j] = √x[i, j]", ex.unary("sqrt")),
    "abs": ("out[i, j] = |x[i, j]|", ex.unary("abs")),
    "clamp": ("out[i, j] = min(max(x[i, j], min), max)", ex.clamp),
    "where": ("out[i, j] = x[i, j] if cond[i, j] else y[i, j]", ex.where_op),
    "gt": ("out[i, j] = x[i, j] > other", ex.greater),
    # activation
    "relu": ("out[i, j] = max(0, x[i, j])", ex.relu),
    "sigmoid": ("out[i, j] = 1 / (1 + e ^ −x[i, j])", ex.sigmoid),
    "tanh": ("out[i, j] = tanh(x[i, j])", ex.unary("tanh")),
    "softmax": ("out[i, j] = e ^ x[i, j] / Σₖ e ^ x[i, k]", ex.softmax),
    "dropout": ("out[i, j] = 0 with probability p, else x[i, j] / (1 − p)", ex.dropout),
    # reduction (dim=1 shown; the reduced index runs over the whole dim)
    "sum": ("out[i] = Σⱼ x[i, j]", ex.reduce("sum")),
    "mean": ("out[i] = (Σⱼ x[i, j]) / n", ex.reduce("mean")),
    "max": ("values[i] = maxⱼ x[i, j],  indices[i] = argmaxⱼ x[i, j]", ex.reduce("max")),
    "argmax": ("out[i] = argmaxⱼ x[i, j]  (position of the largest)", ex.reduce("argmax")),
    "prod": ("out[i] = Πⱼ x[i, j]", ex.reduce("prod")),
    "cumsum": ("out[i, j] = x[i, 0] + x[i, 1] + … + x[i, j]", ex.cumsum),
    "std": ("out[i] = √( Σⱼ (x[i, j] − mean)² / (n − 1) )", ex.reduce("std")),
    "norm": ("out[i] = √( Σⱼ x[i, j]² )", ex.reduce("norm")),
    # shape: no arithmetic, values move
    "reshape": ("out[…] = x[same position in row-major order]  (values move, no math)", ex.copy),
    "permute": ("out[i, j, k] = x[j, k, i]  for dims (2, 0, 1)  (values move, no math)", ex.copy),
    "transpose": ("out[i, j] = x[j, i]  (values move, no math)", ex.copy),
    "flatten": ("out[n] = x[n-th element in row-major order]  (values move, no math)", ex.copy),
    "unsqueeze": ("out[0, j] = x[j]  (adds a size-1 dim, no math)", ex.copy),
    "squeeze": ("out[j] = x[0, j]  (removes a size-1 dim, no math)", ex.copy),
    "expand": ("out[i, j] = x[i, 0]  (size-1 dim reused, no copy, no math)", ex.copy),
    "repeat": ("out[i, j] = x[i mod rows, j mod cols]  (tiled, no math)", ex.copy),
    "flip": ("out[i, j] = x[i, cols − 1 − j]  (values move, no math)", ex.copy),
    "roll": ("out[i, j] = x[i, (j − shifts) mod cols]  (values move, no math)", ex.copy),
    "cat": ("out = a's rows, then b's rows  (values move, no math)", ex.copy),
    "stack": ("out[0] = a, out[1] = b  (new leading dim, no math)", ex.copy),
    "chunk": ("out0 / out1 = consecutive slices of x along dim  (no math)", ex.copy),
    # indexing
    "gather": ("out[i, j] = x[i, index[i, j]]", ex.gather),
    "index_select": ("out[i, j] = x[index[i], j]", ex.index_select),
    "masked_fill": ("out[i, j] = value if mask[i, j] else x[i, j]", ex.masked_fill),
    "narrow": ("out[i, j] = x[i, start + j]  (a slice, no math)", ex.copy),
    "topk": ("values[i, r] = r-th largest of x[i, :],  indices = where it was", ex.ranked(None, True)),
    "sort": ("values[i, r] = r-th smallest of x[i, :],  indices = where it was", ex.ranked("descending", False)),
    # linear algebra
    "matmul": ("out[i, j] = Σₖ a[i, k] · b[k, j]   (row i of a · column j of b)", ex.einsum_eq(ex.matmul_equation)),
    "bmm": ("out[b, i, j] = Σₖ a[b, i, k] · b[b, k, j]   (one matmul per batch b)", ex.einsum_eq("bij,bjk->bik")),
    "outer": ("out[i, j] = a[i] · b[j]", ex.einsum_eq("i,j->ij")),
    "dot": ("out = Σᵢ a[i] · b[i]", ex.einsum_eq("i,i->")),
    "einsum": ("letters in the output are kept; every other letter is summed over", ex.einsum_eq(lambda c: c.kw["equation"])),
    # neural net
    "linear": ("out[n, o] = Σᵢ x[n, i] · weight[o, i] + bias[o]", ex.einsum_eq("ni,oi->no", bias=2)),
    "conv1d": ("out[n, o, t] = Σ_c Σₖ x[n, c, t·stride + k − pad] · w[o, c, k]", ex.conv),
    "conv2d": ("out[n, o, i, j] = Σ_c Σ_p Σ_q x[n, c, i·s + p − pad, j·s + q − pad] · w[o, c, p, q]", ex.conv),
    "max_pool2d": ("out[…, i, j] = max of the k×k window starting at (i·stride, j·stride)", ex.pool("max")),
    "avg_pool2d": ("out[…, i, j] = mean of the k×k window starting at (i·stride, j·stride)", ex.pool("avg")),
    "pad": ("out = x surrounded by pad values (constant) or mirrored/edge/wrapped copies", ex.copy),
    "layer_norm": ("out[i, j] = (x[i, j] − mean(x[i, :])) / √(var(x[i, :]) + ε)", ex.layer_norm),
}
