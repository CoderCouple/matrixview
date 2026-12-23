# Contributing to MatrixView

Thanks for helping! The quickest way in is a **gotcha**: one YAML file, no frontend or video work, and the
tests tell you right away whether it's correct. Bigger changes (a new op, a new visual) are welcome too —
open an issue first so we can agree on the shape of it.

## Set up

Requirements: Python 3.11+ with [uv](https://docs.astral.sh/uv/), Node 20+.

```bash
git clone https://github.com/<you>/matrixview && cd matrixview
cd backend && uv sync && uv run flowviz          # API on http://127.0.0.1:8000
cd frontend && npm install && npm run dev        # UI on http://localhost:5173
```

## Add a gotcha

A gotcha is a snippet that doesn't do what most people expect, for one op: the trap, why it happens, and the fix.
Every op has one page of them (`/pytorch/gotchas`, `/numpy/gotchas`, …) and a ⚠ Gotchas tab.

1. **Pick an op and a surprise.** Good gotchas are real bugs people hit: a silent dtype change, a view that
   shares memory, a default axis, broadcasting where you didn't want it, NaN or overflow. Not trivia.
   Browse what's there first: `backend/flowviz/content/gotchas/<track>/`.
2. **Create the file** `backend/flowviz/content/gotchas/<track>/<op>.yaml`
   (`<track>` is `torch`, `numpy`, `pandas` or `mpl`; a second gotcha for the same op is `<op>-2.yaml`).
   Copy [`torch/arange.yaml`](backend/flowviz/content/gotchas/torch/arange.yaml) as a template.
   The fields are documented in [`backend/flowviz/gotchas.py`](backend/flowviz/gotchas.py).
3. **Get the real outputs** — never type them by hand. A snippet's last line is the value shown:

   ```bash
   cd backend
   uv run python -c "from flowviz.gotchas import run; print(run('torch.arange(0.1, 0.4, 0.1)', 'torch'))"
   ```

   Paste the result into `trap.get`, `steps[].out` and `fix.out`. If the trap raises, set `raises: true` and
   use `"<ErrorType>: <start of the message>"`.
4. **Run the tests**:

   ```bash
   uv run pytest tests/test_gotchas.py -k <op>
   ```

   They run every snippet against the real library and check the rules (code lines ≤ 40 characters so they
   fit on a phone, narration length, quiz answer, YouTube text).
5. **Open a pull request.** The `video` block is the narration for the gotcha's Short; we render and voice it
   after merging, so you don't need Manim or a voice key.

## Other contributions

- **Cheat sheet lines** live in `backend/flowviz/content/cheatsheets/<track>.yaml` (fields documented in
  `backend/flowviz/cheatsheets.py`) and are run by `tests/test_cheatsheets.py`.
- **Lessons** live in `backend/flowviz/content/<track>/<op>.yaml` and are checked by `tests/test_lessons.py`.
- **Bugs and ideas**: open an issue with the op, what you did, what you expected and what you saw.
- **Frontend**: `frontend/src` (React + TypeScript). Run `npm run typecheck` before you push.

Before a PR: `cd backend && uv run pytest` and `cd frontend && npm run typecheck`.

By contributing you agree that your work is released under the project's [MIT license](LICENSE).
