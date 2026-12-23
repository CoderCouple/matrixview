from __future__ import annotations

import os
import threading
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .backends import get_backends
from .core import Backend, OpError
from .flashcards import flashcards
from .cheatsheets import render_sheet
from .gotchas import load_gotchas
from .lessons import load_lessons
from .runner import Rejected, execute
from .syntax import syntax

@asynccontextmanager
async def lifespan(_app):
    # build the cheat sheets in the background, so the first visitor doesn't wait for ~400 renders
    threading.Thread(target=lambda: [render_sheet(b) for b in ("torch", "numpy", "pandas", "mpl")], daemon=True).start()
    yield


app = FastAPI(title="MatrixView", lifespan=lifespan)
# Comma-separated origins allowed to call the API, e.g. the Vercel frontend:
# FLOWVIZ_CORS_ORIGINS=https://flowviz.vercel.app,https://flowviz-git-main-me.vercel.app
CORS_ORIGINS = os.environ.get("FLOWVIZ_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in CORS_ORIGINS.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


from .stats import router as stats_router  # noqa: E402

app.include_router(stats_router)


if os.environ.get("FLOWVIZ_ADMIN") == "1":  # local-only reel admin (never set on the public server)
    from .admin import router as admin_router

    app.include_router(admin_router)


class ExecuteRequest(BaseModel):
    backend: str = "torch"
    code: str


class RunRequest(BaseModel):
    backend: str
    op: str
    inputs: dict[str, dict[str, Any]] = Field(default_factory=dict)
    params: dict[str, Any] = Field(default_factory=dict)
    seed: int = 0


def backend_or_404(name: str) -> Backend:
    backend = get_backends().get(name)
    if backend is None:
        raise HTTPException(404, f"Unknown backend '{name}'")
    return backend


@app.get("/api/backends")
def list_backends() -> list[dict]:
    return [b.describe() for b in get_backends().values()]


@app.get("/api/backends/{name}/ops")
def list_ops(name: str) -> list[dict]:
    backend = backend_or_404(name)
    lessons = load_lessons(name)
    return [
        {**op, "hasLesson": op["name"] in lessons, "docsUrl": backend.docs_url(backend.api_ref(op["name"])[1])}
        for op in backend.catalog()
    ]


@app.post("/api/execute")
def execute_code(req: ExecuteRequest) -> dict:
    """Run user code statement by statement in a sandbox (see runner.py)."""
    if req.backend not in ("torch", "numpy", "pandas", "mpl"):
        raise HTTPException(400, f"The code runner supports 'torch', 'numpy', 'pandas' and 'mpl', not '{req.backend}'")
    try:
        return execute(req.code, lib=req.backend)
    except Rejected as e:
        raise HTTPException(400, f"Not allowed: {e}") from e


@app.get("/api/backends/{name}/ops/{op}/syntax")
def get_syntax(name: str, op: str) -> dict:
    backend = backend_or_404(name)
    spec = backend.ops.get(op)
    if spec is None:
        raise HTTPException(404, f"Unknown op '{op}'")
    return syntax(backend, spec, load_lessons(name).get(op))


@app.get("/api/backends/{name}/cards")
def get_all_cards(name: str) -> dict[str, list[dict]]:
    """Every op's deck, for the cross-op review page."""
    backend = backend_or_404(name)
    return {op: flashcards(backend, op) for op in backend.ops}


@app.get("/api/backends/{name}/ops/{op}/cards")
def get_cards(name: str, op: str) -> list[dict]:
    backend = backend_or_404(name)
    if op not in backend.ops:
        raise HTTPException(404, f"Unknown op '{op}'")
    return flashcards(backend, op)


@app.get("/api/backends/{name}/ops/{op}/lesson")
def get_lesson(name: str, op: str) -> dict:
    backend_or_404(name)
    lesson = load_lessons(name).get(op)
    if lesson is None:
        raise HTTPException(404, f"No lesson for '{op}' yet")
    return lesson.public()


@app.get("/api/backends/{name}/gotchas")
def get_gotchas(name: str) -> list[dict]:
    backend_or_404(name)
    return [g.public() for g in load_gotchas(name).values()]


@app.get("/api/backends/{name}/cheatsheet")
def get_cheatsheet(name: str) -> dict:
    backend_or_404(name)
    sheet = render_sheet(name)
    if sheet is None:
        raise HTTPException(404, f"No cheat sheet for {name} yet.")
    return sheet


# Plain `def` (not async): ops are CPU-bound, so FastAPI runs them in a threadpool.
@app.post("/api/run")
def run(req: RunRequest) -> dict:
    backend = backend_or_404(req.backend)
    try:
        return backend.run(req.op, req.inputs, req.params, req.seed)
    except OpError as e:
        raise HTTPException(400, str(e)) from e


def main() -> None:
    import uvicorn

    # watch only the package: videos/ next to it gets thousands of files written while reels render
    uvicorn.run("flowviz.server:app", host="127.0.0.1", port=8000, reload=True,
                reload_dirs=[os.path.dirname(os.path.abspath(__file__))])


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True}
