import { useCallback, useEffect, useMemo, useState } from "react";
import { api, type Flashcard } from "../api";
import { usePersistentState } from "./Chrome";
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
export const useCardStates = () => usePersistentState<CardStates>("flowviz.cards", {});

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

export function FlashcardsView({ backend, op }: { backend: string; op: string }) {
  const [cards, setCards] = useState<Flashcard[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [states, setStates] = useCardStates();
  const [queue, setQueue] = useState<number[]>([]);
  const [flipped, setFlipped] = useState(false);
  const [done, setDone] = useState(0);

  useEffect(() => {
    let live = true;
    setCards(null);
    setError(null);
    api
      .cards(backend, op)
      .then((c) => {
        if (!live) return;
        setCards(c);
        setQueue(c.map((_, i) => i));
        setDone(0);
        setFlipped(false);
      })
      .catch((e) => live && setError(String(e.message ?? e)));
    return () => {
      live = false;
    };
  }, [backend, op]);

  const card = cards && queue.length ? cards[queue[0]] : null;

  const grade = useCallback(
    (g: Grade) => {
      if (!card) return;
      const key = cardKey(backend, op, card.id);
      setStates((s) => ({ ...s, [key]: schedule(s[key], g) }));
      // "Again" comes back later in this session; everything else is done for now.
      setQueue((q) => (g === 0 ? [...q.slice(1), q[0]] : q.slice(1)));
      if (g !== 0) setDone((d) => d + 1);
      setFlipped(false);
    },
    [backend, op, card, setStates],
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
    () => (cards ?? []).filter((c) => (states[cardKey(backend, op, c.id)]?.box ?? 0) >= 2).length,
    [cards, states, backend, op],
  );

  if (error) return <div className="error">{error}</div>;
  if (!cards) return <div className="muted">Loading cards…</div>;

  const restart = () => {
    setQueue(cards.map((_, i) => i));
    setDone(0);
    setFlipped(false);
  };
  const shuffle = () => {
    setQueue((q) => [...q].sort(() => Math.random() - 0.5));
    setFlipped(false);
  };

  return (
    <div className="flashcards">
      <div className="fc-head">
        <div className="fc-progress" aria-label={`${done} of ${cards.length} done`}>
          {cards.map((c, i) => (
            <span key={c.id} className={`dot${queue.includes(i) ? "" : " ok"}${card && cards[queue[0]] === c ? " cur" : ""}`} />
          ))}
        </div>
        <span className="muted">
          {done}/{cards.length} this round · {known} learned
        </span>
        <button className="ghost" onClick={shuffle} disabled={!card}>
          ⤮ Shuffle
        </button>
      </div>

      {card ? (
        <>
          <div
            className={`fc-card${flipped ? " flipped" : ""}`}
            role="button"
            tabIndex={0}
            aria-label={flipped ? "Card answer" : "Card question — click to flip"}
            onClick={() => !flipped && setFlipped(true)}
          >
            <span className={`fc-kind k-${card.kind}`}>{KIND_LABEL[card.kind]}</span>
            <CardFace card={card} backend={backend} op={op} flipped={flipped} />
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
            Deck done — {known} of {cards.length} cards learned. Cards come back for review as they fall due.
          </p>
          <button className="primary" onClick={restart}>
            Go again
          </button>
        </div>
      )}
    </div>
  );
}
