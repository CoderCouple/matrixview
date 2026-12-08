# MatrixView — tensor function visualizer

See what PyTorch (and soon NumPy) functions do to vectors, matrices and tensors: values, shapes,
and which input elements every output element reads.

- Plan & milestones: [PLAN.md](PLAN.md)
- Tensor representation contract: [docs/TENSOR_MODEL.md](docs/TENSOR_MODEL.md)

## Backend
```bash
cd backend
uv sync
uv run flowviz          # API on http://127.0.0.1:8000  (docs at /docs)
uv run pytest           # tests
```

## Frontend
```bash
cd frontend
npm install
npm run dev             # UI on http://localhost:5173 (proxies /api to :8000)
npm run typecheck
```
Run the backend first; the UI talks to it through the Vite proxy.

## Lessons & videos
- Lesson content lives in `backend/flowviz/content/torch/<op>.yaml` (schema: `backend/flowviz/lessons.py`).
  `uv run pytest tests/test_lessons.py` checks every quiz answer and challenge against real PyTorch.
- Render videos (needs Manim; cairo/pango/ffmpeg via Homebrew):
  ```bash
  cd backend
  uv run --group video python videos/render.py matmul        # or --all-pilot
  ```
  Output goes to `frontend/public/videos/torch/<op>.mp4`.
