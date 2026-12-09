import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { api, type Flashcard, type OpSpec } from "../api";
import { highlightPython } from "./highlight";
import { Md } from "./Lesson";
import { SetupShape } from "./ShapeDiagram";

/**
 * Flash cards: flip with Space/click, grade yourself 1–4. Grades feed a small
 * Leitner scheduler kept in the browser: each "Good" moves a card up a box and
 * pushes its next review further out.
 */

export const KIND_LABEL: Record<Flashcard["kind"], string> = {
  concept: "Concept",
  shape: "Shape",
  output: "Output",
  rule: "Shape rule",
  param: "Argument",
  twin: "Translate",
  gotchas: "Gotchas",
  insight: "Insight",
};

const DAY = 86_400_000;
const INTERVALS = [0, 1, 3, 7, 14, 30, 60]; // days per Leitner box

export interface CardState {
  box: number;
  due: number; // epoch ms
}
export type CardStates = Record<string, CardState>;

export type Grade = 0 | 1 | 2 | 3; // again, hard, good, easy
export const GRADES: { g: Grade; label: string; key: string }[] = [
  { g: 0, label: "Again", key: "1" },
  { g: 1, label: "Hard", key: "2" },
  { g: 2, label: "Good", key: "3" },
  { g: 3, label: "Easy", key: "4" },
];

export function schedule(prev: CardState | undefined, g: Grade, now = Date.now()): CardState {
  const box = prev?.box ?? 0;
  const next = g === 0 ? 0 : g === 1 ? Math.max(1, box) : Math.min(INTERVALS.length - 1, box + g - 1);
  const days = g === 0 ? 0 : g === 1 ? Math.max(1, INTERVALS[next] / 2) : INTERVALS[next];
  return { box: next, due: now + days * DAY - (g === 0 ? 0 : DAY / 8) }; // a little slack so "tomorrow" means tomorrow
}

export const cardKey = (backend: string, op: string, id: string) => `${backend}/${op}/${id}`;
const STORE = "flowviz.cards";
const CHANGED = "mv:cards-changed";

function readStates(): CardStates {
  try {
    return JSON.parse(localStorage.getItem(STORE) ?? "{}") as CardStates;
  } catch {
    return {};
  }
}

/** Card schedule kept in localStorage; every component using it sees updates at once. */
export function useCardStates(): [CardStates, (f: (s: CardStates) => CardStates) => void] {
  const [states, setStates] = useState<CardStates>(readStates);
  useEffect(() => {
    const on = () => setStates(readStates());
    window.addEventListener(CHANGED, on);
    window.addEventListener("storage", on);
    return () => {
      window.removeEventListener(CHANGED, on);
      window.removeEventListener("storage", on);
    };
  }, []);
  const update = useCallback((f: (s: CardStates) => CardStates) => {
    const next = f(readStates());
    try {
      localStorage.setItem(STORE, JSON.stringify(next));
    } catch {
      /* storage unavailable: keep this session's state in memory only */
    }
    setStates(next);
    window.dispatchEvent(new Event(CHANGED));
  }, []);
  return [states, update];
}

export function CardFace({ card, backend, op, flipped }: { card: Flashcard; backend: string; op: string; flipped: boolean }) {
  return (
    <>
      <div className="fc-front">
        <Md>{card.front}</Md>
        {card.frontCode && <pre className="code-block">{highlightPython(card.frontCode)}</pre>}
      </div>
      {flipped ? (
        <div className="fc-back">
          {card.backCode && <pre className={`code-block${card.kind === "output" ? " fc-output" : ""}`}>{card.backCode}</pre>}
          {card.back && <Md>{card.back}</Md>}
          {card.kind === "shape" && card.setup && <SetupShape backend={backend} op={op} setup={card.setup} />}
        </div>
      ) : (
        <div className="fc-hint muted">Think of the answer, then flip (Space)</div>
      )}
    </>
  );
}

export interface DeckItem {
  op: string;
  card: Flashcard;
}

/** A study session over a fixed list of cards: flip, grade, repeat the misses. */
export function Deck({
  backend,
  items,
  showOp = false,
  onOpenOp,
  doneExtra,
}: {
  backend: string;
  items: DeckItem[];
  showOp?: boolean;
  onOpenOp?: (op: string) => void;
  doneExtra?: ReactNode;
}) {
  const [states, setStates] = useCardStates();
  const [queue, setQueue] = useState<number[]>(() => items.map((_, i) => i));
  const [flipped, setFlipped] = useState(false);
  const [done, setDone] = useState(0);
  const [missed, setMissed] = useState(0);

  const item = queue.length ? items[queue[0]] : null;

  const grade = useCallback(
    (g: Grade) => {
      if (!item) return;
      const key = cardKey(backend, item.op, item.card.id);
      setStates((s) => ({ ...s, [key]: schedule(s[key], g) }));
      // "Again" comes back later in this session; everything else is done for now.
      setQueue((q) => (g === 0 ? [...q.slice(1), q[0]] : q.slice(1)));
      if (g !== 0) setDone((d) => d + 1);
      else setMissed((m) => m + 1);
      setFlipped(false);
    },
    [backend, item, setStates],
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null;
      if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable)) return;
      if (e.key === " ") {
        e.preventDefault();
        setFlipped((f) => !f);
      } else if (flipped && ["1", "2", "3", "4"].includes(e.key)) {
        grade((Number(e.key) - 1) as Grade);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [flipped, grade]);

  const known = useMemo(
    () => items.filter((it) => (states[cardKey(backend, it.op, it.card.id)]?.box ?? 0) >= 2).length,
    [items, states, backend],
  );

  const restart = () => {
    setQueue(items.map((_, i) => i));
    setDone(0);
    setMissed(0);
    setFlipped(false);
  };
  const shuffle = () => {
    setQueue((q) => [...q].sort(() => Math.random() - 0.5));
    setFlipped(false);
  };

  return (
    <div className="flashcards">
      <div className="fc-head">
        {items.length <= 40 && (
          <div className="fc-progress" aria-label={`${done} of ${items.length} done`}>
            {items.map((it, i) => (
              <span key={`${it.op}/${it.card.id}`} className={`dot${queue.includes(i) ? "" : " ok"}${queue[0] === i ? " cur" : ""}`} />
            ))}
          </div>
        )}
        <span className="muted">
          {done}/{items.length} this round · {known} learned
        </span>
        <button className="ghost" onClick={shuffle} disabled={!item}>
          ⤮ Shuffle
        </button>
      </div>

      {item ? (
        <>
          <div
            key={`${item.op}/${item.card.id}/${queue.length}`}
            className={`fc-card${flipped ? " flipped" : ""}`}
            role="button"
            tabIndex={0}
            aria-label={flipped ? "Card answer" : "Card question — click to flip"}
            onClick={() => !flipped && setFlipped(true)}
          >
            <div className="fc-tags">
              <span className={`fc-kind k-${item.card.kind}`}>{KIND_LABEL[item.card.kind]}</span>
              {showOp && (
                <button
                  className="fc-op"
                  onClick={(e) => {
                    e.stopPropagation();
                    onOpenOp?.(item.op);
                  }}
                  title="Open this op"
                >
                  {item.op} ↗
                </button>
              )}
            </div>
            <CardFace card={item.card} backend={backend} op={item.op} flipped={flipped} />
          </div>
          {flipped ? (
            <div className="fc-grades">
              {GRADES.map(({ g, label, key }) => (
                <button key={g} className={`fc-grade g${g}`} onClick={() => grade(g)}>
                  {label} <kbd>{key}</kbd>
                </button>
              ))}
            </div>
          ) : (
            <div className="fc-grades">
              <button className="primary" onClick={() => setFlipped(true)}>
                Show answer <kbd>Space</kbd>
              </button>
            </div>
          )}
        </>
      ) : (
        <div className="fc-card fc-done">
          <div className="fc-done-big">🎉</div>
          <p>
            Round done — {items.length} cards{missed ? `, ${missed} miss${missed === 1 ? "" : "es"} repeated` : ""}. {known} of {items.length}{" "}
            learned. Cards come back for review as they fall due.
          </p>
          <div className="fc-grades">
            <button className="ghost" onClick={restart}>
              Go again
            </button>
            {doneExtra}
          </div>
        </div>
      )}
    </div>
  );
}

export function FlashcardsView({ backend, op, onReview }: { backend: string; op: string; onReview?: () => void }) {
  const [cards, setCards] = useState<Flashcard[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let live = true;
    setCards(null);
    setError(null);
    api
      .cards(backend, op)
      .then((c) => live && setCards(c))
      .catch((e) => live && setError(String(e.message ?? e)));
    return () => {
      live = false;
    };
  }, [backend, op]);

  if (error) return <div className="error">{error}</div>;
  if (!cards) return <div className="muted">Loading cards…</div>;
  return (
    <Deck
      key={`${backend}/${op}`}
      backend={backend}
      items={cards.map((card) => ({ op, card }))}
      doneExtra={
        onReview && (
          <button className="primary" onClick={onReview}>
            🃏 Review all ops
          </button>
        )
      }
    />
  );
}

// ---- review across ops ----------------------------------------------------------------

const SESSION = 20;
type Mode = "due" | "new" | "all";

/** Cards due now for a backend (seen before, review time reached). */
export function dueCount(states: CardStates, backend: string, now = Date.now()): number {
  const prefix = `${backend}/`;
  return Object.entries(states).filter(([k, s]) => k.startsWith(prefix) && s.due <= now).length;
}

export function ReviewView({
  backend,
  ops,
  label,
  onOpenOp,
}: {
  backend: string;
  ops: OpSpec[];
  label: string;
  onOpenOp: (op: string) => void;
}) {
  const [decks, setDecks] = useState<Record<string, Flashcard[]> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [states] = useCardStates();
  const [category, setCategory] = useState<string | null>(null);
  const [mode, setMode] = useState<Mode | null>(null);
  const [session, setSession] = useState<{ items: DeckItem[]; n: number } | null>(null);

  useEffect(() => {
    let live = true;
    setDecks(null);
    setSession(null);
    api
      .allCards(backend)
      .then((d) => live && setDecks(d))
      .catch((e) => live && setError(String(e.message ?? e)));
    return () => {
      live = false;
    };
  }, [backend]);

  const categories = useMemo(() => [...new Set(ops.map((o) => o.category))], [ops]);

  const pools = useMemo(() => {
    const now = Date.now();
    const due: (DeckItem & { at: number })[] = [];
    const fresh: DeckItem[] = [];
    const all: DeckItem[] = [];
    for (const o of ops) {
      if (category && o.category !== category) continue;
      for (const card of decks?.[o.name] ?? []) {
        const st = states[cardKey(backend, o.name, card.id)];
        const it = { op: o.name, card };
        all.push(it);
        if (!st) fresh.push(it);
        else if (st.due <= now) due.push({ ...it, at: st.due });
      }
    }
    due.sort((a, b) => a.at - b.at);
    return { due, new: fresh, all };
  }, [decks, ops, category, states, backend]);

  if (error) return <div className="error">{error}</div>;

  const start = (m: Mode) => {
    let items: DeckItem[];
    if (m === "due") items = pools.due.slice(0, SESSION);
    else if (m === "new") {
      // A few whole ops at a time, in catalog order, so related cards stay together.
      items = pools.new.slice(0, SESSION);
    } else items = [...pools.all].sort(() => Math.random() - 0.5).slice(0, SESSION);
    setMode(m);
    setSession((s) => ({ items, n: (s?.n ?? 0) + 1 }));
  };

  const learned = pools.all.filter((it) => (states[cardKey(backend, it.op, it.card.id)]?.box ?? 0) >= 2).length;

  return (
    <div className="review">
      <section className="op-header">
        <div className="crumbs">{label} › Review</div>
        <h1 className="op-name">🃏 Flash card review</h1>
        <p className="muted">
          Spaced repetition across every op: cards you get right come back later and later, misses come back tomorrow.
        </p>
      </section>

      <div className="review-filters" role="group" aria-label="Category">
        <button className={`chip${category === null ? " on" : ""}`} onClick={() => setCategory(null)}>
          All
        </button>
        {categories.map((c) => (
          <button key={c} className={`chip${category === c ? " on" : ""}`} onClick={() => setCategory(c)}>
            {c}
          </button>
        ))}
      </div>

      {!decks ? (
        <div className="muted">Loading every deck…</div>
      ) : (
        <>
          <div className="review-stats">
            <button className={`review-mode${mode === "due" ? " on" : ""}`} onClick={() => start("due")} disabled={!pools.due.length}>
              <b>{pools.due.length}</b>
              <span>due now</span>
            </button>
            <button className={`review-mode${mode === "new" ? " on" : ""}`} onClick={() => start("new")} disabled={!pools.new.length}>
              <b>{pools.new.length}</b>
              <span>new</span>
            </button>
            <button className={`review-mode${mode === "all" ? " on" : ""}`} onClick={() => start("all")}>
              <b>{pools.all.length}</b>
              <span>mixed practice</span>
            </button>
            <div className="review-learned">
              <div className="bar">
                <i style={{ width: `${pools.all.length ? (100 * learned) / pools.all.length : 0}%` }} />
              </div>
              <span className="muted">
                {learned} / {pools.all.length} learned
              </span>
            </div>
          </div>

          {session && session.items.length > 0 ? (
            <Deck
              key={session.n}
              backend={backend}
              items={session.items}
              showOp
              onOpenOp={onOpenOp}
              doneExtra={
                <button className="primary" onClick={() => mode && start(mode)}>
                  Next {SESSION}
                </button>
              }
            />
          ) : (
            <p className="muted review-empty">
              {session ? "Nothing left in this pile." : `Pick a pile to study — up to ${SESSION} cards per round.`}
            </p>
          )}
        </>
      )}
    </div>
  );
}
