# Tensor Model — one representation everywhere

Every value the app touches (scalar, vector, matrix, N-d tensor; input or output; torch or numpy)
uses **one** wire format, **one** addressing scheme and **one** set of display rules. Backends convert
to this format at the boundary; the UI only ever sees this format.

## 1. Wire format (`TensorData`, schema version 1)

```jsonc
{
  "id": "o0",              // unique within a run: i<k> = k-th input, o<k> = k-th output
  "role": "input",         // "input" | "output"
  "name": "x",             // argument / output name (x, weight, values, indices, out, ...)
  "shape": [3, 4],         // [] for a scalar
  "rank": 2,               // == shape.length
  "kind": "matrix",        // scalar (0) | vector (1) | matrix (2) | tensor (>=3)
  "dtype": "float32",      // library-neutral numpy-style name
  "dtypeKind": "float",    // float | int | uint | bool  -> drives formatting + colouring
  "size": 12,              // number of elements (product of shape; 0 if any dim is 0)
  "strides": [4, 1],       // row-major element strides (NOT the library's memory strides)
  "data": [0, 1, 2, ...],  // flat, row-major (C order). Non-finite floats are null here...
  "special": {"5": "nan"}, // ...and listed here by flat index: "nan" | "inf" | "-inf"
  "stats": {"min": 0, "max": 11, "hasNegative": false, "nonFinite": 0}
}
```

Why flat + row-major instead of nested lists:
- 0-d, empty (`shape` containing 0) and high-rank tensors need no special cases.
- Every element has exactly one address — its **flat index** — used by data, highlighting,
  dependency edges and animation alike.
- `coords(flat) = [floor(flat / strides[d]) % shape[d] for d]`, `flat(coords) = Σ coords[d]·strides[d]`.

Floats are sent at their shortest round-trip representation for their dtype (float32 `0.1` → `0.1`,
not `0.10000000149`). Rounding for display is a UI concern (§4).

## 2. Run result (`RunResult`)

```jsonc
{
  "version": 1,
  "backend": "torch", "op": "matmul",
  "code": "torch.matmul(a, b)",
  "tensors": [TensorData, ...],      // inputs first (i0, i1, ...), then outputs (o0, ...)
  "edges": [["o0", 5, "i0", 4], ...],// output element READS input element: [outId, outFlat, inId, inFlat]
  "traceNote": null                   // why edges are missing/partial, if they are
}
```

- An **operation** is always: named input tensors + typed params → named output tensors.
  Multi-output ops (`max` → values, indices; `chunk` → out0, out1, …) are just several outputs.
  Python scalars returned by an op become rank-0 tensors.
- **Edges** are the single source of truth for "where did this value come from". The UI derives
  both directions (output→inputs for hover/animation, input→outputs for reverse hover) from them.
  Edges are computed by perturbation tracing, which is library-agnostic (see `core.py`).

## 3. Layout rules (how rank maps to screen)

Same rules for every tensor, matching how PyTorch/NumPy print arrays:

| rank | kind   | layout |
|------|--------|--------|
| 0    | scalar | a single cell |
| 1    | vector | one row of cells (axis 0 → columns) |
| 2    | matrix | grid: axis 0 → rows, axis 1 → columns |
| ≥3   | tensor | last two axes form a matrix "tile"; leading axes nest tiles, the innermost leading axis (−3) laid out **horizontally**, the next (−4) **vertically**, alternating outward. Each tile is labelled with its leading index, e.g. `[1, 0, :, :]` |

- Axis legend shows `dim k (size n)` with a consistent colour per axis index, used on tile labels,
  row/column headers and the shape badge so `shape (2, 3, 4)` visibly lines up with the layout.
- Row/column index headers are shown on every matrix tile.
- Empty tensors render their shape badge and an "empty" placeholder; nothing else changes.

## 4. Cell display rules

- **Formatting is per tensor** (all cells of one tensor use the same format so columns align):
  - bool → `T` / `F`
  - int/uint → integer
  - float → if every finite value is an integer, show with no decimals; else a fixed number of
    decimals (2–4) chosen so the tensor's magnitude range fits; scientific notation if
    `max|x| ≥ 1e4` or the smallest non-zero `|x| < 1e-3`.
  - non-finite → `NaN`, `∞`, `−∞` with a hatched background.
- Full-precision value, coordinates (`x[1, 2]`) and flat index appear in the tooltip/trace panel.
- **Colour scale is per tensor** from `stats`:
  - `hasNegative` → diverging scale centred at 0 (symmetric by `max|x|`)
  - otherwise → sequential scale from `min` to `max`
  - bool → two-tone; constant tensors → neutral fill
  - (later option: one shared scale across all tensors of a run)
- **Highlight states** are identical everywhere: `focus` (the hovered/current element),
  `source` (elements it reads / is read by), `dim` (everything else, faded). The animation player
  uses the same states — step k = focus on output element k, sources from edges.

## 5. Backend responsibilities

A library backend only converts between its tensor type and numpy (`from_numpy` / `to_numpy`),
seeds its RNG, and declares its op catalog. `core.TensorData.from_numpy` is the **only** place that
produces the wire format, so torch, numpy and future libraries are guaranteed to look identical.
Unsupported dtypes (complex, object) fail with a clear error; reduced-precision floats
(float16/bfloat16) are widened to float32 for display but keep their original `dtype` label.
