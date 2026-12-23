import { Suspense, lazy, useCallback, useEffect, useMemo, useRef, useState, type MouseEvent } from "react";
import { api, type BackendInfo, type InputRequest, type Lesson, type OpSpec, type Setup } from "./api";
import {
  InputEditor,
  OpSidebar,
  ParamForm,
  applySetup,
  initialInput,
  initialParam,
  parseShape,
  type InputState,
  type ParamValue,
} from "./components/Controls";
import { TensorView } from "./components/TensorView";
import { Logo, ThemeToggle, isNarrow, usePersistentState } from "./components/Chrome";
import { PrivacyView } from "./components/Privacy";
// dev server only: production builds drop the admin page entirely
const AdminReels = import.meta.env.DEV ? lazy(() => import("./components/AdminReels").then((m) => ({ default: m.AdminReels }))) : null;
import { TermsView } from "./components/Terms";
import { ReelsView, useReels } from "./components/Reels";
import { CheatSheetView } from "./components/CheatSheet";
import { GotchasView, OpGotchas, useGotchas } from "./components/Gotchas";
import { GitHubStar } from "./components/GitHubStar";
import { track } from "./analytics";
import { FlashcardsView, ReviewView, dueCount, useCardStates } from "./components/Flashcards";
import { ChallengesList, LearnView, PresetsBar, QuizView, TABS, WatchView, type Tab } from "./components/Lesson";
import { AnimateView, isBroadcastOp, BroadcastPanel, ParamVariants, StretchedView, broadcastPlan } from "./components/AnimateView";
import { MathCard } from "./components/MathCard";
import { ShapePanel } from "./components/ShapeDiagram";
import { Home } from "./components/Home";
import { PlaygroundView } from "./components/Playground";
import { ParamExplorer } from "./components/ParamExplorer";
import { TRACK_BACKEND, TRACK_LABEL, hasPlayground, namespaceOf, navigate, opPath, playgroundPath, useRoute, type Track } from "./routes";
import { SyntaxView } from "./components/Syntax";
import { Connectors, Player, TracePanel } from "./components/Trace";
import { refsIn, termsOf } from "./expr";
import { label, type RunResult } from "./tensor";
import { animationSteps, buildIndex, computeHighlight, linkedTo, type Detail, type ElementRef } from "./trace";

// three.js is loaded only when the 3D view is shown.
const Matmul3D = lazy(() => import("./components/Matmul3D"));
const RUN_DEBOUNCE_MS = 250;
const STEP_MS = 700; // per animation step at 1×

export default function App() {
  const [backends, setBackends] = useState<BackendInfo[]>([]);
  const route = useRoute();
  const backend = backends.length ? TRACK_BACKEND[route.track] : null; // the URL's track picks the library
  const [loaded, setLoaded] = useState<{ backend: string; ops: OpSpec[] } | null>(null);
  const ops = useMemo(() => (loaded && loaded.backend === backend ? loaded.ops : []), [loaded, backend]);
  // The other track's ops, for the "same op in NumPy/PyTorch" switch.
  const [twinOps, setTwinOps] = useState<{ backend: string; ops: OpSpec[] } | null>(null);
  const [opName, setOpName] = useState<string | null>(null);
  const [inputs, setInputs] = useState<Record<string, InputState>>({});
  const [params, setParams] = useState<Record<string, ParamValue>>({});
  const [seed, setSeed] = useState(0);
  const [result, setResult] = useState<RunResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // Tracing + animation. Focus precedence: animation step > pinned > hover.
  const [hover, setHover] = useState<ElementRef | null>(null);
  const [pinned, setPinned] = useState<ElementRef | null>(null);
  const [step, setStep] = useState<number | null>(null);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [detail, setDetail] = useState<Detail>("element");
  const [termHover, setTermHover] = useState<ElementRef[]>([]);
  const [navOpen, setNavOpen] = useState(false); // op drawer on small screens
  const [navCollapsed, setNavCollapsed] = usePersistentState("flowviz.navCollapsed", false); // desktop
  const [asideCollapsed, setAsideCollapsed] = usePersistentState("flowviz.asideCollapsed", false);
  const [showLines, setShowLines] = usePersistentState("flowviz.showLines", false); // connector lines across steps
  const [split, setSplit] = usePersistentState("flowviz.split", false); // docs + docked playground side by side
  const lastPage = useRef<string | null>(null); // last docs page, to return to when split view opens
  const stageRef = useRef<HTMLDivElement>(null);
  const stageTabRef = useRef(false); // keyboard shortcuts only on Animate / Play

  // Lessons: tab per lesson piece; quiz best scores per "backend/op".
  const [tab, setTab] = useState<Tab>("learn");
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [videoOps, setVideoOps] = useState<string[] | null>(null); // from the video manifest
  const [playBcast, setPlayBcast] = useState<string | null>(null); // Play tab: input expanded to its broadcast shape
  const [progress, setProgress] = usePersistentState<Record<string, number>>("flowviz.progress", {});

  const op = useMemo(() => ops.find((o) => o.name === opName) ?? null, [ops, opName]);

  useEffect(() => {
    api
      .backends()
      .then(setBackends)
      .catch((e) => setError(`Can't reach the backend (${e.message}). Is it running on :8000?`));
  }, []);

  useEffect(() => {
    if (!backend) return;
    api
      .ops(backend)
      .then((list) => setLoaded({ backend, ops: list })) // the route effect below selects the op named in the URL
      .catch((e) => setError(e.message));
    const other = Object.values(TRACK_BACKEND).find((b) => b !== backend);
    if (other && backends.some((b) => b.name === other))
      api.ops(other).then((list) => setTwinOps({ backend: other, ops: list })).catch(() => setTwinOps(null));
  }, [backend]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!backend) return;
    api
      .videos(backend)
      .then(setVideoOps)
      .catch(() => setVideoOps(null)); // no manifest yet: fall back to "ops with lessons"
  }, [backend]);

  // The URL decides which op (and tab) is open; same name in another track is a different op.
  const selectedFor = useRef<string | null>(null);
  useEffect(() => {
    if (route.kind !== "op" || ops.length === 0) return;
    if (route.op !== opName || selectedFor.current !== backend) {
      if (!ops.some((o) => o.name === route.op)) {
        navigate(`/${route.track}`, true); // unknown op in the URL
        return;
      }
      selectedFor.current = backend;
      selectOp(ops, route.op);
    }
    if (route.tab) setTab(route.tab);
  }, [route, ops]); // eslint-disable-line react-hooks/exhaustive-deps

  /** Same page in the other track: the twin op if there is one, else that track's home. */
  function switchTrack(t: Track) {
    if (t === route.track) return;
    const twinName = route.kind === "op" ? op?.twin : null;
    const twin = twinOps?.backend === TRACK_BACKEND[t] ? twinOps.ops.find((o) => o.name === twinName) : undefined;
    if (twin) navigate(opPath(twin, route.kind === "op" ? tab : null, t));
    else navigate(route.kind === "playground" ? playgroundPath(t) : `/${t}`);
  }

  useEffect(() => {
    document.title =
      route.kind === "op" && opName ? `${opName} · MatrixView` : route.kind === "playground" ? "Playground · MatrixView" : route.kind === "review" ? "Review · MatrixView" : route.kind === "reels" ? "Reels · MatrixView" : route.kind === "gotchas" ? "Gotchas · MatrixView" : route.kind === "cheatsheet" ? `${TRACK_LABEL[route.track]} cheat sheet · MatrixView` : route.kind === "privacy" ? "Privacy · MatrixView" : route.kind === "terms" ? "Terms · MatrixView" : route.kind === "admin" ? "Reels admin · MatrixView" : `MatrixView — Visual ${TRACK_LABEL[route.track]}`;
  }, [route, opName]);

  useEffect(() => {
    track("view", location.pathname);
  }, [route]);
  const reels = useReels();
  const gotchas = useGotchas(backend ?? undefined);
  const hasReel = (name: string) => !!reels?.some((r) => r.backend === backend && r.op === name);
  const [cardStates] = useCardStates();
  const due = backend ? dueCount(cardStates, backend) : 0;

  const splitOn = split && route.kind !== "playground" && route.kind !== "reels" && hasPlayground(route.track);
  useEffect(() => {
    if (route.kind !== "playground") lastPage.current = location.pathname + location.search;
  }, [route]);
  function toggleSplit() {
    if (split && route.kind !== "playground") return setSplit(false);
    setSplit(true);
    // From the playground page: put the docs back on the left, the playground (and its code) on the right.
    if (route.kind === "playground") navigate(lastPage.current?.startsWith(`/${route.track}`) ? lastPage.current : `/${route.track}`);
  }

  const goOp = (name: string, t?: Tab) => {
    const spec = ops.find((o) => o.name === name);
    if (spec) navigate(opPath(spec, t));
  };
  const changeTab = (t: Tab) => {
    setTab(t);
    if (op) navigate(opPath(op, t), true);
  };

  function selectOp(list: OpSpec[], name: string | undefined) {
    const spec = list.find((o) => o.name === name);
    if (!spec) return;
    setOpName(spec.name);
    setInputs(Object.fromEntries(spec.inputs.map((a) => [a.name, initialInput(a)])));
    setParams(Object.fromEntries(spec.params.map((p) => [p.name, initialParam(p)])));
    setResult(null);
    setLesson(null);
    setTab(spec.hasLesson ? "learn" : "animate");
    resetTrace();
  }

  function applyLessonSetup(setup: Setup) {
    if (!op) return;
    const applied = applySetup(op, setup);
    setInputs(applied.inputs);
    setParams(applied.params);
    resetTrace();
  }

  // Load the lesson and start from its example.
  useEffect(() => {
    if (!backend || !op?.hasLesson) return;
    let live = true;
    api
      .lesson(backend, op.name)
      .then((l) => {
        if (!live) return;
        setLesson(l);
        const applied = applySetup(op, l.example);
        setInputs(applied.inputs);
        setParams(applied.params);
      })
      .catch(() => live && setLesson(null));
    return () => {
      live = false;
    };
  }, [backend, op]);

  function resetTrace() {
    setHover(null);
    setPinned(null);
    setStep(null);
    setPlaying(false);
    setTermHover([]);
  }

  // Re-run whenever anything changes; abort stale requests.
  useEffect(() => {
    if (!backend || !op) return;
    const req: Record<string, InputRequest> = {};
    for (const arg of op.inputs) {
      const s = inputs[arg.name];
      if (!s) return; // state not initialised for this op yet
      const shape = parseShape(s.shape);
      if (!shape) {
        setError(`Input '${arg.name}': shape must be comma-separated non-negative integers`);
        return;
      }
      req[arg.name] = { shape, init: s.init, dtype: s.dtype, low: s.low, high: s.high, values: s.values };
    }

    const ctrl = new AbortController();
    const timer = setTimeout(() => {
      setLoading(true);
      api
        .run({ backend, op: op.name, inputs: req, params, seed }, ctrl.signal)
        .then((r) => {
          setResult(r);
          setError(null);
        })
        .catch((e) => {
          if (e.name !== "AbortError") setError(e.message);
        })
        .finally(() => setLoading(false));
    }, RUN_DEBOUNCE_MS);
    return () => {
      clearTimeout(timer);
      ctrl.abort();
    };
  }, [backend, op, inputs, params, seed]);

  const inputsReq = useMemo(() => {
    if (!op) return null;
    const req: Record<string, InputRequest> = {};
    for (const arg of op.inputs) {
      const s = inputs[arg.name];
      const shape = s && parseShape(s.shape);
      if (!s || !shape) return null;
      req[arg.name] = { shape, init: s.init, dtype: s.dtype, low: s.low, high: s.high, values: s.values };
    }
    return req;
  }, [op, inputs]);

  const index = useMemo(() => (result ? buildIndex(result.edges) : null), [result]);
  const steps = useMemo(() => (result ? animationSteps(result, detail) : []), [result, detail]);

  // A new result can make the pinned element or animation step out of range.
  useEffect(() => {
    if (!result) return;
    const exists = (r: ElementRef | null) => r && result.tensors.some((t) => t.id === r.tid && r.flat < t.size);
    setPinned((p) => (exists(p) ? p : null));
    setHover(null);
    setStep((s) => (s !== null && s < steps.length ? s : null));
  }, [result, steps.length]);

  // Animation clock.
  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => setStep((s) => (s === null ? 0 : Math.min(s + 1, steps.length - 1))), STEP_MS / speed);
    return () => clearInterval(id);
  }, [playing, speed, steps.length]);
  useEffect(() => {
    if (playing && step === steps.length - 1) setPlaying(false);
  }, [playing, step, steps.length]);

  const play = useCallback(
    (p: boolean) => {
      if (p && (step === null || step >= steps.length - 1)) setStep(0);
      setPlaying(p);
    },
    [step, steps.length],
  );

  const current = step !== null ? (steps[step] ?? null) : null;
  const focus = useMemo<ElementRef | null>(
    () => (current ? { tid: current.tid, flat: current.flat } : (pinned ?? hover)),
    [current?.tid, current?.flat, pinned, hover],
  );
  const term = current?.term ?? null;
  const linked = useMemo(() => (index && focus ? linkedTo(index, focus) : []), [index, focus]);
  const node = focus ? (result?.explain.items?.[focus.tid]?.[focus.flat] ?? null) : null;

  // Term-by-term animation: earlier terms are "source", the current one "term".
  const { sources, termRefs } = useMemo(() => {
    if (term !== null && node) {
      const terms = termsOf(node);
      return { sources: terms.slice(0, term).flatMap((t) => refsIn(t)), termRefs: refsIn(terms[term]) };
    }
    return { sources: linked, termRefs: termHover };
  }, [term, node, linked, termHover]);
  const highlight = useMemo(
    () => computeHighlight(focus, sources, termRefs, steps, step),
    [focus, sources, termRefs, steps, step],
  );

  // Keyboard: Esc clears pin/animation, Space plays, arrows step.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement;
      if (el.closest("input, select, textarea") || !stageTabRef.current) return;
      if (e.key === "Escape") resetTrace();
      else if (e.key === " " && steps.length) {
        e.preventDefault();
        play(!playing);
      } else if (e.key === "ArrowRight" && steps.length) {
        setPlaying(false);
        setStep((s) => Math.min((s ?? -1) + 1, steps.length - 1));
      } else if (e.key === "ArrowLeft" && step !== null) {
        setPlaying(false);
        setStep((s) => Math.max((s ?? 0) - 1, 0));
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [play, playing, step, steps.length]);

  const cellAt = (e: MouseEvent): ElementRef | null => {
    const el = (e.target as HTMLElement).closest<HTMLElement>(".cell[data-tid]");
    return el ? { tid: el.dataset.tid!, flat: Number(el.dataset.flat) } : null;
  };
  const onStageOver = (e: MouseEvent) => {
    const ref = cellAt(e);
    setHover((h) => (h?.tid === ref?.tid && h?.flat === ref?.flat ? h : ref));
  };
  const onStageClick = (e: MouseEvent) => {
    const ref = cellAt(e);
    if (!ref) return;
    setStep(null);
    setPlaying(false);
    setPinned((p) => (p && p.tid === ref.tid && p.flat === ref.flat ? null : ref));
  };

  const inTensors = result?.tensors.filter((t) => t.role === "input") ?? [];
  const outTensors = result?.tensors.filter((t) => t.role === "output") ?? [];
  const info = backends.find((b) => b.name === backend);
  const stageTab = tab === "play"; // hover/pin stage + player panel
  stageTabRef.current = stageTab;
  const stepTensor = step !== null && result ? result.tensors.find((t) => t.id === steps[step]?.tid) : undefined;

  return (
    <div className={`app${navCollapsed ? " nav-collapsed" : ""}${asideCollapsed || !stageTab || splitOn ? " aside-collapsed" : ""}`}>
      <header className="topbar">
        <button
          className="icon-btn nav-toggle"
          onClick={() => (isNarrow() ? setNavOpen((o) => !o) : setNavCollapsed((c) => !c))}
          aria-label="Toggle op list"
          title="Toggle op list"
        >
          ☰
        </button>
        <div
          className="brand"
          role="link"
          tabIndex={0}
          onClick={() => navigate(`/${route.track}`)}
          onKeyDown={(e) => e.key === "Enter" && navigate(`/${route.track}`)}
          title="Home"
        >
          <Logo />
          <h1>
            Matrix<span>View</span>
          </h1>
        </div>
        <div className="lib-switch" role="group" aria-label="Library">
          {(Object.keys(TRACK_BACKEND) as Track[]).map((t) => (
            <button key={t} className={t === route.track ? "on" : ""} onClick={() => switchTrack(t)}>
              {TRACK_LABEL[t]}
            </button>
          ))}
        </div>
        {info && <span className="version">v{info.version}</span>}
        <nav className="top-links" aria-label="Sections">
          <a
            href={`/${route.track}`}
            className={`top-link${route.kind === "home" ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(`/${route.track}`);
            }}
          >
            Home
          </a>
          {hasPlayground(route.track) && (
          <a
            href={playgroundPath(route.track)}
            className={`top-link${route.kind === "playground" ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(playgroundPath(route.track));
            }}
          >
            ⌨ Playground
          </a>
          )}
          <a
            href={`/${route.track}/review`}
            className={`top-link${route.kind === "review" ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(`/${route.track}/review`);
            }}
            title={due ? `${due} flash card${due === 1 ? "" : "s"} due for review` : "Flash card review across all ops"}
          >
            🃏 Review{due > 0 && <span className="due-badge">{due}</span>}
          </a>
          {reels?.some((r) => r.backend === backend) && (
          <a
            href={`/${route.track}/reels`}
            className={`top-link${route.kind === "reels" ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(`/${route.track}/reels`);
            }}
            title="60-second vertical explainers"
          >
            ▶ Reels
          </a>
          )}
          {gotchas && gotchas.length > 0 && (
          <a
            href={`/${route.track}/gotchas`}
            className={`top-link${route.kind === "gotchas" ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(`/${route.track}/gotchas`);
            }}
            title="Code that doesn't do what you'd expect"
          >
            ⚠ Gotchas
          </a>
          )}
          <a
            href={`/${route.track}/cheatsheet`}
            className={`top-link${route.kind === "cheatsheet" ? " on" : ""}`}
            onClick={(e) => {
              e.preventDefault();
              navigate(`/${route.track}/cheatsheet`);
            }}
            title="Every everyday idiom on one page, with what it gives back"
          >
            ☰ Cheat sheet
          </a>
          {hasPlayground(route.track) && (
          <button
            className={`top-link split-toggle${splitOn ? " on" : ""}`}
            onClick={toggleSplit}
            aria-pressed={splitOn}
            title={splitOn ? "Close the docked playground" : "Practice side by side: docs on the left, code playground on the right"}
          >
            ◧ Split
          </button>
          )}
        </nav>
        <div className="topbar-right">
          <GitHubStar />
          <span className={`status ${loading ? "busy" : error ? "err" : "ok"}`}>
            <i />
            {loading ? "running" : error ? "error" : "ready"}
          </span>
          <ThemeToggle />
          <button
            className={`icon-btn${asideCollapsed ? "" : " on"}`}
            onClick={() => setAsideCollapsed((c) => !c)}
            title={asideCollapsed ? "Show player & trace" : "Hide player & trace"}
            aria-label="Toggle player and trace panel"
          >
            ◫
          </button>
        </div>
      </header>

      <OpSidebar
        ops={ops}
        selected={route.kind === "op" ? opName : null}
        open={navOpen}
        progress={Object.fromEntries(
          Object.entries(progress)
            .filter(([k]) => k.startsWith(`${backend}/`))
            .map(([k, v]) => [k.slice(k.indexOf("/") + 1), v]),
        )}
        onSelect={(n) => {
          goOp(n);
          setNavOpen(false);
        }}
      />
      {navOpen && <div className="backdrop" onClick={() => setNavOpen(false)} />}

      <div className={`work${splitOn ? " split" : ""}`}>
      <main className="main">
        {route.kind === "home" && <Home track={route.track} ops={ops} videoOps={videoOps} progress={Object.fromEntries(Object.entries(progress).filter(([k]) => k.startsWith(`${backend}/`)).map(([k, v]) => [k.slice(k.indexOf("/") + 1), v]))} />}
        {route.kind === "privacy" && <PrivacyView />}
        {route.kind === "terms" && <TermsView />}
        {route.kind === "admin" && AdminReels && (
          <Suspense fallback={null}>
            <AdminReels />
          </Suspense>
        )}
        {route.kind === "reels" && backend && (
          <ReelsView backend={backend} label={TRACK_LABEL[route.track]} start={route.op} onOpenOp={(n) => goOp(n)} onOpenGotcha={(g) => navigate(`/${route.track}/gotchas/${g}`)} />
        )}
        {route.kind === "gotchas" && backend && (
          <GotchasView backend={backend} track={route.track} label={TRACK_LABEL[route.track]} slug={route.slug} ops={ops} onOpenOp={(n) => goOp(n)} />
        )}
        {route.kind === "cheatsheet" && backend && (
          <CheatSheetView backend={backend} track={route.track} ops={ops} onOpenOp={(n) => goOp(n)} />
        )}
        {route.kind === "review" && backend && (
          <ReviewView backend={backend} ops={ops} label={TRACK_LABEL[route.track]} onOpenOp={(n) => goOp(n, "cards")} />
        )}
        {route.kind === "playground" && !hasPlayground(route.track) && (
          <p className="muted review-empty">The {TRACK_LABEL[route.track]} code playground is coming soon.</p>
        )}
        {route.kind === "playground" && backend && hasPlayground(route.track) && <PlaygroundView backend={backend} ops={ops} onOpenOp={goOp} />}
        {route.kind === "op" && op && (
          <>
            <section className="op-header">
              <div className="crumbs">
                {info?.label} <span>›</span> {op.category}
              </div>
              <h2 className="op-name">
                <span className="ns">{namespaceOf(op.code, op.name)}</span>
                {op.name}
              </h2>
              <p className="doc">{op.doc}</p>
              <div className="op-meta">
                <span className="pill">
                  {op.inputs.length} input{op.inputs.length === 1 ? "" : "s"}
                </span>
                {op.params.length > 0 && (
                  <span className="pill">
                    {op.params.length} param{op.params.length === 1 ? "" : "s"}
                  </span>
                )}
                {result && (
                  <span className="pill">
                    {outTensors.length} output{outTensors.length === 1 ? "" : "s"}
                  </span>
                )}
                {op.docsUrl && (
                  <a className="pill pill-link" href={op.docsUrl} target="_blank" rel="noreferrer" title={op.docsUrl}>
                    {info?.label ?? "Official"} docs ↗
                  </a>
                )}
                {op.twin && (
                  <button
                    className="pill pill-link pill-twin"
                    onClick={() => switchTrack(route.track === "numpy" ? "pytorch" : "numpy")}
                    title={`Open the same operation in the ${route.track === "numpy" ? "PyTorch" : "NumPy"} track`}
                  >
                    ⇄ {route.track === "numpy" ? `torch ${op.twin}` : `np.${op.twin}`}
                  </button>
                )}
                {hasReel(op.name) && (
                  <button
                    className="pill pill-link"
                    onClick={() => navigate(`/${route.track}/reels?op=${op.name}`)}
                    title="Watch the 60-second vertical explainer"
                  >
                    ▶ 60s reel
                  </button>
                )}
              </div>
            </section>

            <nav className="tabs" role="tablist">
              {TABS.filter((t) => t.id !== "gotchas" || gotchas?.some((g) => g.op === op.name || g.ops.includes(op.name))).map((t) => (
                <button
                  key={t.id}
                  role="tab"
                  aria-selected={tab === t.id}
                  className={tab === t.id ? "on" : ""}
                  onClick={() => changeTab(t.id)}
                >
                  <span className="tab-icon">{t.icon}</span>
                  {t.label}
                  {t.id === "quiz" && progress[`${backend}/${op.name}`] !== undefined && (
                    <span className="tab-badge">{progress[`${backend}/${op.name}`]}/5</span>
                  )}
                </button>
              ))}
            </nav>

            {(tab === "learn" || tab === "animate") && result && result.op === op.name && backend && (
              <ShapePanel
                result={result}
                op={op}
                backend={backend}
                inputs={inputsReq}
                params={params}
                seed={seed}
                onApply={(name, v) => setParams((prev) => ({ ...prev, [name]: v }))}
              />
            )}

            {(tab === "learn" || tab === "animate") && result && result.op === op.name && backend && (
              <div style={{ order: tab === "animate" ? 10 : 0 }}>
                <ParamExplorer
                  op={op}
                  backend={backend}
                  inputs={inputsReq}
                  params={params}
                  shape={(result.tensors.find((t) => t.role === "input") ?? result.tensors.find((t) => t.role === "output"))?.shape ?? []}
                  onApply={(name, v) => {
                    setParams((prev) => ({ ...prev, [name]: v }));
                    changeTab("animate");
                  }}
                />
              </div>
            )}

            {tab === "learn" && (
              <LearnView op={op} lesson={lesson} onTab={changeTab} onRelated={(n) => goOp(n)} />
            )}
            {tab === "syntax" && backend && (
              <SyntaxView
                backend={backend}
                op={op.name}
                onTry={(setup) => {
                  applyLessonSetup(setup);
                  changeTab("play");
                }}
              />
            )}
            {tab === "watch" && backend && (
              <WatchView
                backend={backend}
                op={op.name}
                withVideo={videoOps ?? ops.filter((o) => o.hasLesson).map((o) => o.name)}
                onTab={changeTab}
                onSelect={(n) => goOp(n, "watch")}
              />
            )}
            {tab === "gotchas" && backend && (
              <OpGotchas backend={backend} track={route.track} op={op.name} onOpenOp={(n) => goOp(n, "gotchas")} />
            )}
            {tab === "cards" && backend && (
              <FlashcardsView backend={backend} op={op.name} onReview={() => navigate(`/${route.track}/review`)} />
            )}
            {tab === "quiz" && (
              <QuizView
                backend={backend ?? ""}
                key={op.name + (lesson ? ":l" : "")}
                lesson={lesson}
                best={progress[`${backend}/${op.name}`]}
                onScore={(score) =>
                  setProgress((p) => {
                    const key = `${backend}/${op.name}`;
                    return { ...p, [key]: Math.max(score, p[key] ?? 0) };
                  })
                }
                onTry={(setup) => {
                  applyLessonSetup(setup);
                  changeTab("play");
                }}
              />
            )}

            {tab === "animate" && lesson && (
              <div className="example-bar">
                <span>
                  <b>Example:</b> {lesson.example.note || "the lesson's worked example"}
                </span>
                <button className="link-btn" onClick={() => applyLessonSetup(lesson.example)}>
                  reset to example
                </button>
              </div>
            )}

            {tab === "animate" && (
              <ParamVariants
                op={op}
                params={params}
                rank={inTensors[0]?.rank ?? 1}
                onSet={(name, v) => setParams((prev) => ({ ...prev, [name]: v }))}
              />
            )}
            {tab === "animate" && error && <div className="error">{error}</div>}
            {tab === "animate" && result && result.op === op.name && <AnimateView key={op.name} result={result} opName={op.name} />}
            {tab === "animate" &&
              op.name === "matmul" &&
              result?.op === "matmul" &&
              result.tensors.filter((t) => t.role === "input").every((t) => t.rank === 2) && (
                <Suspense fallback={<div className="three-panel muted">Loading 3D…</div>}>
                  <Matmul3D result={result} />
                </Suspense>
              )}

            {tab === "play" && lesson && <PresetsBar presets={lesson.presets} onApply={applyLessonSetup} />}

            {tab === "play" && op.inputs.length > 0 && (
              <section className="panel controls-panel">
                <div className="panel-head">
                  <h3>Setup</h3>
                  <div className="seed">
                    seed <input type="number" className="num" value={seed} onChange={(e) => setSeed(+e.target.value)} />
                    <button onClick={() => setSeed((s) => s + 1)} title="New random values">
                      ⟳ re-roll
                    </button>
                  </div>
                </div>
                {op.inputs.map((arg) =>
                  inputs[arg.name] ? (
                    <InputEditor
                      key={arg.name}
                      name={arg.name}
                      value={inputs[arg.name]}
                      spec={arg}
                      onChange={(v) => setInputs((prev) => ({ ...prev, [arg.name]: v }))}
                    />
                  ) : null,
                )}
              </section>
            )}

            {stageTab && error && <div className="error">{error}</div>}

            {stageTab && (
            <div
              className={`stage${error ? " stale" : ""}`}
              ref={stageRef}
              onMouseOver={onStageOver}
              onMouseLeave={() => setHover(null)}
              onClick={onStageClick}
            >
              {inTensors.length > 0 && (
                <section className="panel">
                  <h3>
                    <span className="step-num">1</span> Input{inTensors.length > 1 ? "s" : ""}
                  </h3>
                  <div className="tensor-row">
                    {inTensors.map((t) => {
                      const out0 = outTensors.length === 1 ? outTensors[0] : null;
                      const plan = out0 && isBroadcastOp(op.name) ? broadcastPlan(t.shape, out0.shape) : null;
                      const open = plan && playBcast === t.id;
                      return (
                        <div key={t.id} className="anim-tensor-wrap">
                          {plan && (
                            <button
                              className={`bc-toggle${open ? " open" : ""}`}
                              onClick={(e) => {
                                e.stopPropagation(); // don't pin a cell
                                setPlayBcast((o) => (o === t.id ? null : t.id));
                              }}
                              title={open ? "Collapse" : `Show ${t.name} broadcast to (${out0!.shape.join(", ")})`}
                              aria-expanded={!!open}
                              aria-label={`Broadcasting of ${t.name}`}
                            >
                              {open ? "−" : "+"}
                            </button>
                          )}
                          {open && out0 ? (
                            <StretchedView t={t} out={out0} highlight={highlight} color="var(--t1)" />
                          ) : (
                            <TensorView tensor={t} highlight={highlight} />
                          )}
                        </div>
                      );
                    })}
                  </div>
                  {(() => {
                    const t = inTensors.find((x) => x.id === playBcast);
                    const out0 = outTensors.length === 1 ? outTensors[0] : null;
                    return t && out0 && isBroadcastOp(op.name) && broadcastPlan(t.shape, out0.shape) ? (
                      <BroadcastPanel
                        input={t}
                        inputs={inTensors}
                        out={out0}
                        color="var(--t1)"
                        colorOf={(id) => (id.startsWith("o") ? "var(--tout)" : `var(--t${Number(id.slice(1)) % 4})`)}
                        onClose={() => setPlayBcast(null)}
                      />
                    ) : null;
                  })()}
                </section>
              )}

              {inTensors.length > 0 && <div className="flow-arrow" aria-hidden />}
              <MathCard
                code={result?.code ?? op.code}
                params={
                  <ParamForm
                    params={op.params}
                    values={params}
                    onChange={(name, v) => setParams((prev) => ({ ...prev, [name]: v }))}
                  />
                }
                explain={result?.explain ?? null}
                tensors={result?.tensors ?? []}
                focus={focus}
                linkedCount={linked.length}
                term={term}
                onTermHover={setTermHover}
              />

              <div className="flow-arrow" aria-hidden />
              <section className="panel panel-output">
                <h3>
                  <span className="step-num">3</span> Output{outTensors.length > 1 ? "s" : ""}
                </h3>
                <div className="tensor-row">
                  {outTensors.map((t) => (
                    <TensorView key={t.id} tensor={t} highlight={highlight} />
                  ))}
                </div>
              </section>

              {showLines && (
                <Connectors stageRef={stageRef} focus={focus} linked={termRefs.length ? termRefs : sources} layoutKey={result} />
              )}
            </div>
            )}

            {tab === "play" && lesson && <ChallengesList challenges={lesson.challenges} result={result} />}
          </>
        )}
        {route.kind === "op" && !op && error && <div className="error">{error}</div>}
      </main>
      {splitOn && backend && (
        <section className="dock" aria-label="Code playground">
          <button className="icon-btn dock-close" onClick={() => setSplit(false)} title="Close split view" aria-label="Close split view">
            ✕
          </button>
          <PlaygroundView backend={backend} ops={ops} onOpenOp={goOp} docked />
        </section>
      )}
      </div>

      <aside className="aside">
        <Player
          total={steps.length}
          step={step}
          playing={playing}
          speed={speed}
          onStep={(s) => {
            setPlaying(false);
            setStep(s);
          }}
          onPlay={play}
          onSpeed={setSpeed}
          detail={detail}
          onDetail={(d) => {
            setPlaying(false);
            setStep(null);
            setDetail(d);
          }}
          current={stepTensor && step !== null ? label(stepTensor, steps[step].flat) : null}
        />
        <TracePanel
          tensors={result?.tensors ?? []}
          focus={focus}
          linked={linked}
          pinned={step === null && pinned !== null}
          traceNote={result?.traceNote ?? null}
          showLines={showLines}
          onShowLines={setShowLines}
        />
      </aside>
    </div>
  );
}
