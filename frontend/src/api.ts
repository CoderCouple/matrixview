import { track } from "./analytics";
import type { RunResult, TensorData } from "./tensor";

export interface BackendInfo {
  name: string;
  label: string;
  version: string;
}

export type InitKind = "arange" | "randn" | "rand" | "randint" | "ones" | "zeros" | "bool";
export type ParamKind = "int" | "float" | "bool" | "int_list" | "optional_int" | "choice" | "str";

export interface TensorArgSpec {
  name: string;
  shape: number[];
  init: InitKind;
  dtype: string;
  low: number;
  high: number;
  // pandas inputs: a sample dataset (rows adjustable) instead of a generated array
  kind?: "table" | "series";
  dataset?: string;
  about?: string;
  column?: string | null;
  rows?: number;
  maxRows?: number;
  columns?: string[];
}

export interface ParamSpec {
  name: string;
  kind: ParamKind;
  default: unknown;
  choices: string[] | null;
  help: string;
}

export interface OpSpec {
  name: string;
  category: string;
  inputs: TensorArgSpec[];
  params: ParamSpec[];
  code: string;
  doc: string;
  rule: string;
  hasLesson: boolean;
  docsUrl: string | null; // official library docs page for this op
  twin: string | null; // the same op in the other library's catalog (numpy multiply <-> torch mul)
}

// ---- code playground (backend/flowviz/runner.py) ---------------------------------

export interface ExecVar {
  name: string;
  status: "new" | "changed" | "same";
  kind: "tensor" | "value";
  tensor: import("./tensor").TensorData | null; // null when too large or not a tensor
  shape: number[] | null;
  dtype: string | null;
  repr: string;
}

/** A tensor object living in memory after a step (playground "RAM" view). */
export interface MemObject {
  oid: string; // stable across steps
  storage: string; // views share a storage id
  shape: number[];
  dtype: string;
  strides: number[];
  offset: number;
  bytes: number;
  storageBytes: number;
  isView: boolean;
  names: string[];
  tensor: import("./tensor").TensorData | null; // null when too large to show values
  preview: MemPreview | null; // heatmap image for tensors too large for values
  kind?: "tensor" | "table" | "series" | "index"; // pandas objects carry their table values in `tensor`
}

/** A big tensor as an image: one byte per (sampled) cell over min..max. */
export interface MemPreview {
  rows: number;
  cols: number;
  data: string; // base64 uint8, row-major
  min: number;
  max: number;
  rowStep: number;
  colStep: number;
  tileRows: number | null; // rank >= 3: tiles are stacked; a seam every tileRows rows
}

export interface MemoryState {
  objects: MemObject[];
  created: string[];
  freed: { oid: string; names: string[]; shape: number[]; bytes: number }[];
  mutated: string[];
  sources: Record<string, string[]>; // created/mutated object -> objects the statement read
  totalBytes: number;
  storages: number;
}

export interface ExecStep {
  memory?: MemoryState;
  /** Full op animation for this line (e.g. x @ w, x.T), computed with the actual tensors. */
  animation?: import("./tensor").RunResult | null;
  opCall?: { op: string; inputs: Record<string, string>; params: Record<string, unknown> } | null;
  index: number;
  line: number;
  endLine: number;
  source: string;
  explanation: string;
  op: string | null; // catalog op this statement uses, if any
  vars: ExecVar[];
  output: string;
  /** matplotlib: the open figures after this line ("same": unchanged since its last drawing). */
  figures?: { num: number; same: boolean; figure?: import("./tensor").FigureData }[];
}

export interface ExecResult {
  steps: ExecStep[];
  error: { line: number | null; message: string } | null;
  stdout: string;
}

// ---- syntax tab (backend/flowviz/syntax.py) ---------------------------------------

export interface SyntaxParam {
  name: string;
  type: string;
  desc: string; // markdown (may contain $math$)
  keyword: boolean;
}

export interface SyntaxExample {
  title: string;
  note: string;
  code: string;
  output: string; // exactly what the library prints
  setup: Setup;
}

export interface Flashcard {
  id: string;
  kind: "concept" | "shape" | "output" | "rule" | "param" | "twin" | "gotchas" | "insight";
  front: string; // markdown
  back: string; // markdown
  frontCode?: string;
  backCode?: string;
  setup?: Setup; // shape cards: drawn as a shape diagram on the back
}

export interface SyntaxInfo {
  signatures: string[];
  summary: string;
  params: SyntaxParam[];
  qualname: string;
  docsUrl: string | null;
  examples: SyntaxExample[];
}

// ---- lessons (backend/flowviz/lessons.py) ----------------------------------------

export interface Setup {
  inputs: Record<string, Partial<InputRequest> & { values?: unknown; rows?: number }>;
  params: Record<string, unknown>;
}

export interface Preset extends Setup {
  label: string;
  note: string;
}

export interface Challenge {
  prompt: string;
  hint: string;
  goal: { output: string; shape: number[] | null; values: unknown[] | null };
}

interface QuestionBase {
  prompt: string;
  explain: string;
}

export type Question =
  | (QuestionBase & { type: "mcq" | "code"; choices: string[]; answer: number })
  | (QuestionBase & { type: "shape"; setup: Setup; output: string; answer: number[] })
  | (QuestionBase & { type: "value"; setup: Setup; output: string; index: number[]; answer: number | string });

export interface Lesson {
  op: string;
  summary: string;
  intuition: string;
  formula: string;
  shape_rule: string;
  worked: string;
  pitfalls: string[];
  related: string[];
  example: Setup & { note: string };
  presets: Preset[];
  challenges: Challenge[];
  quiz: Question[];
}

export interface InputRequest {
  shape: number[];
  init: InitKind;
  dtype: string;
  low: number;
  high: number;
  values?: unknown; // explicit values (lesson setups); overrides init
}

export interface RunRequest {
  backend: string;
  op: string;
  inputs: Record<string, InputRequest>;
  params: Record<string, unknown>;
  seed: number;
}

// Empty in dev (Vite proxies /api to :8000); set VITE_API_URL to the hosted
// backend's origin for deployed builds, e.g. https://flowviz-api.example.com
export const API_BASE = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(API_BASE + path, init);
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* non-JSON error body */
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

/** One reel's state on the local admin page (backend/flowviz/admin.py). */
export interface AdminReel {
  key: string;
  backend: string;
  op: string;
  category: string;
  script: boolean;
  video: boolean;
  height: number | null;
  seconds: number | null;
  voiced: boolean;
  /** voiced: audible narration · silent: a preview rendered without voice · none: no video yet */
  voice: "voiced" | "silent" | "none";
  loudness: number | null;
  /** ready to upload: script, voiced 1080×1920 video, title, description and tags all present */
  complete: boolean;
  missing: string[];
  title: string | null;
  description: string | null;
  slot: string | null;
  slotPassed: boolean;
  videoId: string | null;
  publishAt: string | null;
}

/** A cheat-sheet visual: an array / table / figure (TensorData), or a chip for anything else. */
export type CheatVisual =
  | TensorData
  | { kind: "value"; name: string; repr: string; type: string }
  | { kind: "shape"; name: string; shape: number[]; type: string }
  | { kind: "module"; name: string; repr: string; type: string; params: { name: string; shape: number[] }[] }
  | { kind: "list"; name: string; type: string; items: CheatVisual[]; more: number };

export interface CheatEntry {
  code: string;
  desc: string;
  op: string | null;
  run: boolean;
  badge: string | null;
  inputs: CheatVisual[];
  output: CheatVisual | null;
  printed: string | null;
  try: string | null; // a runnable snippet for the playground
  error?: string;
}

export interface CheatSheet {
  title: string;
  intro: string;
  sections: { title: string; blurb: string; entries: CheatEntry[] }[];
}

export interface Gotcha {
  slug: string;
  backend: string;
  title: string;
  summary: string;
  op: string;
  ops: string[];
  tags: string[];
  setup: string;
  trap: { code: string; expect: string; get: string; highlight: string[]; raises: boolean };
  why: string;
  formula: string;
  steps: { code: string; out: string; note: string }[];
  fix: { code: string; out: string; note: string };
  rule: string;
  quiz: { question: string; choices: string[]; answer: number };
}

export const api = {
  /** Local admin only (FLOWVIZ_ADMIN=1 on this machine). */
  adminReels: () => request<{ rows: AdminReel[]; now: string; channel: string }>("/api/admin/reels"),
  uploadReel: (backend: string, op: string) =>
    request<{ key: string; video_id: string; publish_at: string }>(`/api/admin/reels/${backend}/${op}/upload`, { method: "POST" }),
  backends: () => request<BackendInfo[]>("/api/backends"),
  ops: (backend: string) => request<OpSpec[]>(`/api/backends/${backend}/ops`),
  /** Ops with a Short (vertical voiced reel), from the feed index reels.py writes. */
  videos: (backend: string) =>
    fetch("/reels/index.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status}`))))
      .then((m: { reels: { backend: string; op: string }[] }) => m.reels.filter((r) => r.backend === backend).map((r) => r.op)),
  execute: (backend: string, code: string) =>
    (track("run"), request<ExecResult>("/api/execute", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ backend, code }),
    })),
  syntax: (backend: string, op: string) => request<SyntaxInfo>(`/api/backends/${backend}/ops/${op}/syntax`),
  allCards: (backend: string) => request<Record<string, Flashcard[]>>(`/api/backends/${backend}/cards`),
  cards: (backend: string, op: string) => request<Flashcard[]>(`/api/backends/${backend}/ops/${op}/cards`),
  gotchas: (backend: string) => request<Gotcha[]>(`/api/backends/${backend}/gotchas`),
  cheatsheet: (backend: string) => request<CheatSheet>(`/api/backends/${backend}/cheatsheet`),
  /** Gotchas with a voiced Short, from the index videos/gotchas.py writes. */
  gotchaVideos: () =>
    fetch("/gotchas/index.json")
      .then((r) => (r.ok ? r.json() : { gotchas: [] }))
      .then((m: { gotchas: { backend: string; slug: string; duration: number }[] }) => m.gotchas)
      .catch(() => [] as { backend: string; slug: string; duration: number }[]),
  lesson: (backend: string, op: string) => request<Lesson>(`/api/backends/${backend}/ops/${op}/lesson`),
  run: (req: RunRequest, signal?: AbortSignal) =>
    request<RunResult>("/api/run", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(req),
      signal,
    }),
};
