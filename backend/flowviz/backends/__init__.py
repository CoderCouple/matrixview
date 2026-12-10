"""Registry of library backends. Add new libraries (numpy, jax, ...) here."""

from __future__ import annotations

from functools import cache

from ..core import Backend


@cache
def get_backends() -> dict[str, Backend]:
    from .mpl_backend import MplBackend
    from .numpy_backend import NumpyBackend
    from .pandas_backend import PandasBackend
    from .torch_backend import TorchBackend

    backends: list[Backend] = [TorchBackend(), NumpyBackend()]
    # Twins are declared on the numpy side; mirror them so torch pages link back.
    torch_ops = backends[0].ops
    for op in backends[1].ops.values():
        if op.twin in torch_ops:
            torch_ops[op.twin].twin = op.name
    backends.append(PandasBackend())
    backends.append(MplBackend())
    return {b.name: b for b in backends}
