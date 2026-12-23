<div align="center">

# MatrixView

**See what every PyTorch, NumPy, pandas and Matplotlib call actually does.**

Interactive, step-by-step visualizations computed by the real libraries: shapes and sizes at a glance,
values that move and morph, which input element every output element reads, voiced 60-second Shorts,
lessons and quizzes.

[![Live demo](https://img.shields.io/badge/live%20demo-matrixview--puce.vercel.app-5046e5?style=for-the-badge&logo=vercel&logoColor=white)](https://matrixview-puce.vercel.app)
[![YouTube](https://img.shields.io/badge/YouTube-ContextZeroAI-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@contextzeroai)

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![React 19 + TypeScript](https://img.shields.io/badge/React%2019-TypeScript-3178C6?logo=react&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
[![CI](https://github.com/CoderCouple/matrixview/actions/workflows/ci.yml/badge.svg)](https://github.com/CoderCouple/matrixview/actions/workflows/ci.yml)

![PyTorch](https://img.shields.io/badge/PyTorch-66%20ops-EE4C2C?logo=pytorch&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-85%20ops-013243?logo=numpy&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-83%20ops-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-52%20ops-11557C)

</div>

<p align="center">
  <img src="docs/playground-demo.gif" width="100%" alt="MatrixView code playground: typing x @ w, running it, and stepping through the matmul animation">
</p>

<p align="center">
  <img src="frontend/public/videos/torch/matmul.jpg" width="49%" alt="torch.matmul: each output entry is a row times a column">
  <img src="frontend/public/videos/pandas/groupby_agg.jpg" width="49%" alt="pandas groupby: rows split into groups, each group summed">
</p>

## What it is

Pick an operation — `torch.matmul`, `np.sum`, `df.groupby`, `ax.hist` — and MatrixView runs it with the real
library on small inputs, then shows you:

- **the shape story**: inputs → op → output as diagrams sized like the data, with every dimension labelled;
- **where every value comes from**: hover any output cell (or bar, or point) and the input cells it read light up;
- **the arithmetic**: the exact expression for that element, symbols → numbers → result;
- **an animation** that builds the output one element at a time;
- **a voiced 60-second Short**, a lesson, a 5-question quiz, challenges and flash cards;
- **a gotcha**: the trap most people fall into with that op, why it happens and the fix, with its own Short.

Plus a **cheat sheet** per library, about 100 everyday idioms each, every line with its syntax, a one-line
description and a drawing of what it really returns:
[PyTorch](https://matrixview-puce.vercel.app/pytorch/cheatsheet) ·
[NumPy](https://matrixview-puce.vercel.app/numpy/cheatsheet) ·
[pandas](https://matrixview-puce.vercel.app/pandas/cheatsheet) ·
[Matplotlib](https://matrixview-puce.vercel.app/matplotlib/cheatsheet).

Nothing is hand-drawn or hard-coded: every visual, trace and quiz answer comes from actually calling the library,
and the test suite re-checks the lesson content against it.

| Track | Ops | Visual |
|---|---|---|
| **PyTorch** | 66 | tensors as grids and cubes, broadcasting, matmul and convolutions term by term |
| **NumPy** | 85 | the same engine for arrays, plus NumPy-only ops (`unique`, `where`, `linalg`, …) |
| **pandas** | 83 | tables with index labels and dtypes; groupby, merge and pivot traced by row and column labels |
| **Matplotlib** | 52 | matplotlib's own figure, every bar, point, line vertex and image cell traced to its data |

## Code playground

Write real PyTorch, NumPy, pandas or Matplotlib, press **Run**, and step through it line by line: every
variable's shape, values and memory after each line, and an animation of the op on that line (the GIF at the top).


## Every op page

| Tab | What you get |
|---|---|
| **Learn** | intuition, formula, shape rule, a worked example, pitfalls, presets and self-checking challenges |
| **Syntax** | the real signature and docs, with runnable examples whose printed output is verified |
| **Animate** | the output built step by step, with the shape diagram and the calculation for each element |
| **Watch** | the op's voiced 60-second Short |
| **Play** | edit inputs and parameters, hover to trace, pin, scrub the player |
| **Quiz** | 2 concept questions, predict the shape, predict a value, spot the right code |
| **Cards** | spaced-repetition flash cards (plus a cross-op Review page) |

There's also a **code playground** per track that runs your code statement by statement and shows every
variable's shape, values and memory sharing as it goes, and a **Reels** feed of all the Shorts.

## How it works

```
frontend/  React + Vite + TypeScript          backend/  FastAPI + the real libraries
  schema-driven op pages, diagrams,   ──/api──▶  run op → serialize → trace → explain
  hover tracing, animation, quizzes             torch · numpy · pandas · matplotlib backends
```

- **One wire format** for every value — scalars, tensors, tables and figures share one addressing scheme
  ([docs/TENSOR_MODEL.md](docs/TENSOR_MODEL.md)), so tracing, highlighting and animation work everywhere.
- **Tracing by perturbation**: nudge each input element, re-run, record which outputs change. It needs no
  autograd and catches matmul rows × columns, convolution windows, gather indices, groupby members and
  the cells behind each bar of a plot.
- **Explanations** are expression trees built from the real inputs; tests evaluate each one and compare it
  with the library's own output.
- **Verified content**: lesson YAML (`backend/flowviz/content/<track>/<op>.yaml`) is schema-checked, and
  `tests/test_lessons.py` runs every example, preset, challenge solution and quiz answer against the library.
- **Shorts** are rendered with [Manim](https://www.manim.community/) from the same run results and voiced
  with ElevenLabs; reel scripts have their own fact tests (`tests/test_reel_scripts.py`).
- **Sandboxed playground**: an AST allowlist, a separate process with CPU/memory/time limits, and no file,
  network or subprocess access.

## Contributing

The easiest first PR is a **gotcha**: one YAML file, checked against the real library by the tests.
See [CONTRIBUTING.md](CONTRIBUTING.md) — and if MatrixView helped you, a ⭐ helps others find it.

## Run it locally

Requirements: Python 3.11+ with [uv](https://docs.astral.sh/uv/), Node 20+.

```bash
# backend — API on http://127.0.0.1:8000 (OpenAPI docs at /docs)
cd backend
uv sync
uv run flowviz

# frontend — UI on http://localhost:5173 (proxies /api to :8000)
cd frontend
npm install
npm run dev
```

Checks:

```bash
cd backend && uv run pytest          # backend: engines, tracing, explanations, lessons, syntax examples, reel scripts
cd frontend && npm run typecheck     # frontend
```

### Shorts (optional)

Rendering needs Manim's system libraries (cairo, pango, ffmpeg, a LaTeX install) and the `video` dependency group:

```bash
cd backend
uv run --group video python videos/reels.py --backend torch --ops matmul --silent   # a silent preview
uv run --group video python videos/reels_batch.py --backend pandas                 # voiced, one at a time
```

Voiced renders need `ELEVENLABS_API_KEY` (environment or `backend/.env`). Narration is cached by text in
`backend/videos/reels/voice_cache/`, so re-renders never pay twice — run voiced renders one at a time.

## Project layout

```
backend/
  flowviz/
    core.py               op specs, the Backend interface, perturbation tracing
    backends/             torch, numpy, pandas (+ pandas_ops/), matplotlib (mpl_backend, mpl_ops)
    explain.py            per-element expression trees
    lessons.py, content/  lesson schema and YAML content per track
    syntax.py, flashcards.py, runner.py (playground sandbox), server.py
  videos/                 Manim scenes (render.py, pandas_scenes.py), reels, YouTube scheduler
  tests/
frontend/
  src/                    App, routes, tensor model, tracing, components (views, diagrams, tabs)
  public/                 Shorts and their feed index
docs/TENSOR_MODEL.md      the shared wire format
PLAN.md                   design decisions and roadmap
```

## Contributing

Issues and pull requests are welcome. Good first contributions: a missing op, a clearer lesson, a better
pitfall or quiz question. New lesson content must pass `uv run pytest tests/test_lessons.py`, which checks
it against the real library.

## License

[MIT](LICENSE) © 2026 Sunil Tiwari
