// The visual layer (animations, shape diagrams, parameter explorers) is keyed by
// PyTorch op and parameter names. NumPy ops map onto the torch op that looks the
// same, and NumPy parameter names onto torch's (axis -> dim, keepdims -> keepdim).
import { currentTrack, type Track } from "./routes";

const NP_OPS: Record<string, string> = {
  multiply: "mul",
  subtract: "sub",
  divide: "div",
  power: "pow",
  clip: "clamp",
  greater: "gt",
  transpose: "permute",
  swapaxes: "transpose",
  ravel: "flatten",
  expand_dims: "unsqueeze",
  broadcast_to: "expand",
  tile: "repeat",
  repeat: "np_repeat", // element-wise repeat: NOT torch's x.repeat (that is np.tile)
  concatenate: "cat",
  split: "chunk",
  take: "index_select",
  take_along_axis: "gather",
};

const NP_PARAMS: Record<string, string> = {
  axis: "dim",
  keepdims: "keepdim",
  axis1: "dim0",
  axis2: "dim1",
  k: "diagonal",
  shift: "shifts",
  a_min: "min",
  a_max: "max",
  p: "exponent",
  num: "steps",
  stop: "end",
  N: "n",
  reps: "repeats",
  sections: "chunks",
  subscripts: "equation",
  axes: "dims",
};

/** The torch op whose visuals an op uses (identity on the PyTorch track). */
export const visualOp = (name: string, track: Track = currentTrack()) => (track === "numpy" ? NP_OPS[name] ?? name : name);

/** The torch name of a parameter (identity on the PyTorch track). */
export const canonParam = (name: string, track: Track = currentTrack()) => (track === "numpy" ? NP_PARAMS[name] ?? name : name);

/** What the library calls a dimension. */
export const dimWord = (track: Track = currentTrack()) => (track === "numpy" ? "axis" : "dim");
