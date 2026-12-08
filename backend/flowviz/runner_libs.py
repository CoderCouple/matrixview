"""What the code runner needs to know about each array library.

The runner (runner.py) is library-agnostic: it asks a `Lib` whether a value
is an array, how to read its shape/dtype/storage, which module calls and
operators map onto catalog ops, and how to replay a call safely.
"""

from __future__ import annotations

import ast
import math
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

    def method_qualname(self, attr: str) -> tuple[str, Any] | None:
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

    def method_qualname(self, attr: str) -> tuple[str, Any] | None:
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


LIBS = {"torch": TorchLib(), "numpy": NumpyLib()}
