# MatrixView — Tensor Function Visualizer: Plan

## Goal
Pick a library function (e.g. `torch.matmul`, `F.conv2d`, `torch.gather`), set input shapes/values and
params, and see input + output tensors as grids, **which input elements every output element reads**
(hover tracing), a step-by-step animation of how the output is built, the exact Python call, and docs.
PyTorch first; NumPy (then JAX/TF/…) plug in through the same backend interface.

## Decisions
| Topic | Decision |
|---|---|
| Input mode | Curated op catalog only (no arbitrary code execution) |
| Frontend | React + Vite + TypeScript |
| Backend | Python + FastAPI, runs the real library |
| Deployment | Frontend → Vercel, backend → Railway (Docker). Deferred until milestones are done |
| Animation | In v1 |

## Tensor model
One wire format, addressing scheme and set of display rules for every scalar/vector/matrix/tensor —
see [docs/TENSOR_MODEL.md](docs/TENSOR_MODEL.md). Frontend types and rendering must follow it.

## Architecture
```
frontend/ (React+Vite+TS)  ──/api (vite proxy)──▶  backend/ (FastAPI)
  OpSidebar                                       GET  /api/backends
  InputEditor / ParamForm                         GET  /api/backends/{b}/ops
  TensorView (N-d grids, heatmap)                 POST /api/run
  TracePanel / CodePanel / DocPanel                 core: make inputs → run op → trace deps → serialize
  Player (step-by-step animation)                 backends/torch_backend.py, numpy_backend.py (M5)
```
The frontend is fully schema-driven: it renders whatever op specs the backend returns, so adding a
library needs no frontend changes.

## Backend
- `core.py` (library-agnostic)
  - `TensorArg(name, shape, init, dtype, low, high)`; `Param(name, kind, default, choices, help)`;
    `OpSpec(name, category, fn, inputs, params, code, doc)`
  - `Backend` ABC — a library implements only `from_numpy`, `to_numpy`, `seed`, `build_ops`, `version`
  - Run pipeline: seeded numpy inputs → library tensors → call → split outputs (structseq/tuple) →
    JSON (NaN/Inf as strings) → dependency trace
  - **Dependency tracing by perturbation**: nudge each input element ±large, re-run, record which
    outputs changed. Library-agnostic (no autograd), captures matmul rows×cols, conv receptive
    fields, gather indices, softmax rows, max/sort (all elements read). Capped at 400 input elements.
  - Limits: 1024 elements per tensor. Only registered ops execute.
- API
  - `GET /api/backends` → `[{name, label, version}]`
  - `GET /api/backends/{b}/ops` → op catalog
  - `POST /api/run` `{backend, op, inputs:{x:{shape,init,dtype,values?}}, params, seed}` →
    `{code, inputs, outputs, deps, traceNote}` | `400 {detail}`

## Frontend
- Layout: left op sidebar (search + categories) · centre: inputs → op card (code + params) → outputs ·
  right: docs + trace list (`out[1,2] ← x[1,0], x[1,1], …`)
- TensorView: 0-d cell, 1-d row, 2-d grid, ≥3-d nested grids alternating direction with `[i]` labels;
  heatmap colours (diverging if negatives, two-tone for bool); shape/dtype header
- Interaction: hover = highlight connections in all tensors; click = pin; editing shapes/params
  re-runs (debounced); seed / re-roll; custom values editor
- **Animation (v1, generic)**: Player with play/pause/step/scrub/speed. Step k reveals output element
  k (row-major), highlights the input elements it reads, and draws connector lines from them to the
  output cell. Built from `deps`, so it works for every op with no per-op code.
  Op-specific narration (e.g. matmul showing `a[i,k]·b[k,j]` terms) is a later layer.
- URL state (`?b=torch&op=conv2d&…`) for shareable links; dark/light theme

## Initial PyTorch catalog (~60 ops)
Creation (arange, linspace, eye, tril, triu) · Elementwise (add/mul with broadcasting, sub, div, pow, exp,
log, sqrt, abs, clamp, where, gt) · Activation (relu, sigmoid, tanh, softmax, dropout) · Reduction (sum,
mean, max, argmax, prod, cumsum, std, norm) · Shape (reshape, permute, transpose, flatten, (un)squeeze,
expand, repeat, flip, roll, cat, stack, chunk) · Indexing (gather, index_select, masked_fill, narrow, topk,
sort) · Linear algebra (matmul, bmm, outer, dot, einsum) · Neural net (linear, conv1d/2d, max/avg_pool2d,
pad, layer_norm)

## Milestones
1. ✅ **M1 Backend** — core, torch backend, FastAPI, pytest (tracing correct for matmul, conv2d, gather,
   reshape, broadcast add; param coercion; error paths)
2. ✅ **M2 Frontend skeleton** — Vite/React/TS, API client, op sidebar, input/param forms, static grids
3. ✅ **M3 Tracing UI** — hover/pin highlight, trace panel, heatmaps, ≥3-d layout
4. ✅ **M4 Animation** — Player + connector lines driven by `deps`
5. **M5 Polish** — URL state, errors, custom values, theme, README, `make dev` (runs both servers)
6. **M6 NumPy backend** — `numpy_backend.py` + library switcher
7. **Later** — op-specific narration, torch↔numpy compare mode, more libraries, hosting

## Testing
Backend: pytest unit + httpx API tests. Frontend: `tsc` type-check + manual browser pass on key ops.

## Deployment (prepared, not yet deployed)
- Backend: `backend/Dockerfile` (CPU torch, ~1.4 GB) + `backend/railway.json` (health check `/healthz`).
  Set `FLOWVIZ_CORS_ORIGINS` to the Vercel origin(s). Railway provides `PORT`.
- Frontend: `frontend/vercel.json`; set `VITE_API_URL` to the Railway backend origin at build time.

## UI polish (done 2026-12-07)
Inter/JetBrains Mono, logo, library switch, status light, theme toggle (system/light/dark), collapsible
sidebar + categories + player/trace panel (remembered), numbered flow Inputs → Math → Output.
Term-by-term animation mode with running total.

## Mobile (done 2026-12-07)
≤720px: op drawer, sticky top bar, bottom-sheet player/trace, tap = pin, 16px inputs, no page-level
horizontal scroll (wide tensors scroll inside their box). TODO: collapsible trace sheet.

## Math card (done 2026-12-07)
Replace the code box between inputs and outputs with the op's rule plus, for the focused element,
the symbolic expansion → numbers substituted → partial results → value (✓ matches library).
Backend builds per-op expression trees (Ref/Const/Add/Sum/Mul/Div/Call/Max/Copy/Index) from the
real inputs; tests evaluate every expression and assert it equals the library output. Terms are
hoverable (highlight their cells). Same expressions drive animation narration and Manim captions.

## Lessons (pilot done 2026-12-07: matmul, add, sum, reshape, conv2d — awaiting content review)
Every op page gets 5 tabs: **Learn · Animate · Watch · Play · Quiz**.

| # | Piece | Approach |
|---|---|---|
| 1 | Explanation | `content/torch/<op>.yaml`: summary, intuition, formula, shape rule, worked example, pitfalls, related ops |
| 2 | UI animation | Existing generic player + per-step narration template from the lesson file |
| 3 | Manim video | Renderer consumes the same RunResult (tensors + edges) + narration → mp4; hand-built scenes for flagship ops |
| 4 | Interactive widget | Playground + curated presets + self-checking "try this" challenges |
| 5 | Quiz (5 Qs) | 2 concept MCQ, 1 predict-shape, 1 predict-value, 1 spot-the-bug; shape/value answers verified by tests against the real library |

- API: `GET /api/backends/{b}/ops/{op}/lesson`; schema-validated content.
- Videos: `backend/videos/render.py` → `frontend/public/videos/torch/<op>.mp4` (720p, 30–60 s).
- Rollout: M5a schema + tabs + quiz engine + pilot (matmul, add, sum, reshape, conv2d) → review →
  M5b remaining ops' lessons → M5c videos → polish (URL state, theme, custom values) → M6 NumPy.
- Decisions: generated videos + hand-built flagship scenes; captions only (no voiceover); Claude drafts
  content, user reviews; quiz progress in localStorage.

### Lesson pipeline (built)
- Content: `backend/flowviz/content/torch/<op>.yaml`, schema `backend/flowviz/lessons.py`, verified by
  `tests/test_lessons.py` (examples/presets run, quiz shape/value answers + challenge solutions vs torch).
- API: `GET /api/backends/{b}/ops/{op}/lesson`; catalog has `hasLesson`.
- Videos: `cd backend && uv run --group video python videos/render.py <op>… [--quality high]` →
  `frontend/public/videos/torch/<op>.mp4` (captions from `flowviz/exprtext.py`, same text as the UI).
- UI: tabs Learn · Syntax · Animate · Watch · Play · Quiz; quiz best scores in localStorage (`flowviz.progress`).
- Next: user review of pilot → lessons for remaining ~55 ops in category batches → videos for each →
  tiled layout for rank ≥ 3 in videos (bmm etc.).

### Syntax tab (done 2026-12-07)
- `backend/flowviz/syntax.py`: signature + params parsed from the installed library's docstrings (reST →
  markdown/KaTeX), docs link per op (all 60 verified 200 on pytorch.org), 2–4 examples per op from
  defaults + lesson example/presets + `EXTRA_EXAMPLES` + automatic param variants.
- `tests/test_syntax.py` execs every example and asserts the printed output equals what the UI shows.
- API: `GET /api/backends/{b}/ops/{op}/syntax`; catalog has `docsUrl` (header link on every tab).
- Videos: 3Blue1Brown style (done 2026-12-07): LaTeX (Computer Modern), bracketed matrices, per-tensor colours,
  morphing equations (sym → numbers flying from entries → partials → value → into out), op-specific moves
  for matmul/add/sum/reshape/conv2d; `flowviz/exprtex.py` builds the TeX. TODO: tiled layout for rank ≥ 3.

## Matplotlib track (agreed 2026-12-10)
Data → **marks** instead of data → data: "which data cell became this mark, and where did it land?"
- Backend `mpl`: OO API (no pyplot state). Output kind `figure` = matplotlib's own SVG + a mark list
  (bar / point / vertex / image cell / tick, data and pixel coords, SVG gid) + the Figure → Axes → Axis →
  Artist tree with figsize × dpi = pixels. Edges `[o0, markIndex, i0, flat]`, traced by nudging input cells
  and comparing artist data (no redraw). Inputs: small arrays + the pandas sample tables.
- ~60 ops: basic plots, distributions, grids/images, figure & layout, axes setup, text/annotation,
  colour, pandas `df.plot`. Shape diagram: data shape → mark count, axes grid, figsize → pixels.
- Waves (deploy after each): (1) engine + figure view + Animate/Syntax for all ops — pilot plot,
  scatter, bar, hist, subplots, imshow first and review; (2) lessons/quizzes/cards; (3) playground with
  the figure after every statement; (4) voiced Shorts only (no landscape videos), scheduled after pandas (~2 Jun 2027).
