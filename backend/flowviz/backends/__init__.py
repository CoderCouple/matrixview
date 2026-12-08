"""Registry of library backends. Add new libraries (numpy, jax, ...) here."""

from __future__ import annotations

from functools import cache

from ..core import Backend


@cache
def get_backends() -> dict[str, Backend]:
    from .torch_backend import TorchBackend

    backends: list[Backend] = [TorchBackend()]
    return {b.name: b for b in backends}
