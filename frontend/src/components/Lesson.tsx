import { useState } from "react";
import ReactMarkdown from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkMath from "remark-math";
import "katex/dist/katex.min.css";
import type { Challenge, Lesson, OpSpec, Preset, Question, Setup } from "../api";
import type { RunResult } from "../tensor";
import { parseShape } from "./Controls";
import { useReels } from "./Reels";
import { SetupShape } from "./ShapeDiagram";

export function Md({ children }: { children: string }) {
  return (
    <div className="md">
      <ReactMarkdown remarkPlugins={[remarkMath]} rehypePlugins={[rehypeKatex]}>
        {children}
      </ReactMarkdown>
    </div>
  );
}

// ---- 1. Learn -----------------------------------------------------------------------

export function LearnView({
  op,
  lesson,
  onRelated,
  onTab,
}: {
  op: OpSpec;
  lesson: Lesson | null;
  onRelated: (name: string) => void;
  onTab: (tab: Tab) => void;
}) {
  if (!lesson) {
    return (
      <div className="lesson">
        <p className="lead">{op.doc}</p>
        {op.rule && (
          <section className="lesson-sec">
            <h3>The rule</h3>
            <div className="rule">
              <span>{op.rule}</span>
            </div>
          </section>
        )}
        <div className="soon">
          A full lesson for <code>{op.name}</code> is coming soon. Meanwhile, <a onClick={() => onTab("animate")}>watch it animate</a>{" "}
          or <a onClick={() => onTab("play")}>play with it</a>.
        </div>
      </div>
    );
  }
  return (
    <article className="lesson">
      <div className="lead">
        <Md>{lesson.summary}</Md>
      </div>
      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">💡</span> Intuition
        </h3>
        <Md>{lesson.intuition}</Md>
      </section>
      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">∑</span> The math
        </h3>
        <Md>{lesson.formula}</Md>
      </section>
      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">⬚</span> Shapes
        </h3>
        <Md>{lesson.shape_rule}</Md>
      </section>
      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">✎</span> Worked example
        </h3>
        <Md>{lesson.worked}</Md>
        <button className="link-btn" onClick={() => onTab("animate")}>
          ▶ See this example animate
        </button>
      </section>
      <section className="lesson-sec">
        <h3>
          <span className="sec-icon">⚠</span> Common mistakes
        </h3>
        <ul className="pitfalls">
          {lesson.pitfalls.map((p, i) => (
            <li key={i}>
              <Md>{p}</Md>
            </li>
          ))}
        </ul>
      </section>
      {lesson.related.length > 0 && (
        <section className="lesson-sec">
          <h3>
            <span className="sec-icon">↗</span> Related
          </h3>
          <div className="related">
            {lesson.related.map((r) => (
              <button key={r} className="pill pill-btn" onClick={() => onRelated(r)}>
                {r}
              </button>
            ))}
          </div>
        </section>
      )}
      <div className="next-cta">
        <span>Ready?</span>
        <button className="primary" onClick={() => onTab("quiz")}>
          Take the 5-question quiz →
        </button>
      </div>
    </article>
  );
}

// ---- 3. Watch -----------------------------------------------------------------------

export function WatchView({
  backend,
  op,
  withVideo,
  onTab,
  onSelect,
}: {
  backend: string;
  op: string;
  withVideo: string[]; // ops that have a rendered video
  onTab: (tab: Tab) => void;
  onSelect: (op: string) => void;
}) {
  // The vertical voiced Short (the same reel as on YouTube) is the Watch video; ops without one fall
  // back to the landscape explainer.
  const reels = useReels();
  const hasShort = !!reels?.some((r) => r.backend === backend && r.op === op);
  const short = `/reels/${backend}/${op}.mp4`;
  const src = `/videos/${backend}/${op}.mp4`;
  // Track which src failed, so switching ops never inherits another op's "missing" state.
  const [failedSrc, setFailedSrc] = useState<string | null>(null);
  const missing = failedSrc === src || !withVideo.includes(op);
  if (reels === null) return <div className="watch" />;  // wait for the reel list, so the player doesn't flicker
  if (hasShort && failedSrc !== short)
    return (
      <div className="watch watch-short">
        <video
          key={short}
          className="video video-short"
          src={short}
          poster={short.replace(/\.mp4$/, ".jpg")}
          controls
          playsInline
          preload="metadata"
          onError={() => setFailedSrc(short)}
        />
        <p className="muted watch-note">
          The 60-second Short for <code>{op}</code>, with sound. Switch to Animate to explore any step yourself.
        </p>
      </div>
    );
  return (
    <div className="watch">
      {missing ? (
        <div className="video-missing">
          <div className="video-missing-icon">🎬</div>
          <p>
            The video for <code>{op}</code> hasn't been rendered yet.
          </p>
          <button onClick={() => onTab("animate")}>Open the interactive animation instead</button>
          {withVideo.length > 0 && (
            <div className="video-list">
              <span className="muted">Videos available for:</span>
              {withVideo.map((o) => (
                <button key={o} className="pill pill-btn" onClick={() => onSelect(o)}>
                  {o}
                </button>
              ))}
            </div>
          )}
        </div>
      ) : (
        <video
          key={src}
          className="video"
          src={src}
          poster={src.replace(/\.mp4$/, ".jpg")}
          controls
          playsInline
          preload="metadata"
          onError={() => setFailedSrc(src)}
        />
      )}
      <p className="muted watch-note">
        Same grids, colours and steps as the Animate tab — pause it and switch to Animate to explore any step yourself.
      </p>
    </div>
  );
}

// ---- 4. Play: presets + challenges -------------------------------------------------

export function PresetsBar({ presets, onApply }: { presets: Preset[]; onApply: (s: Setup) => void }) {
  if (presets.length === 0) return null;
  return (
    <div className="presets">
      <span className="presets-label">Try</span>
      {presets.map((p) => (
        <button key={p.label} className="pill pill-btn" title={p.note} onClick={() => onApply(p)}>
          {p.label}
        </button>
      ))}
    </div>
  );
}

export function goalMet(ch: Challenge, result: RunResult | null): boolean {
  const t = result?.tensors.find((x) => x.id === ch.goal.output);
  if (!t) return false;
  if (ch.goal.shape && JSON.stringify(t.shape) !== JSON.stringify(ch.goal.shape)) return false;
  if (ch.goal.values) {
    if (t.data.length !== ch.goal.values.length) return false;
    return ch.goal.values.every((v, i) => Math.abs(Number(t.data[i]) - Number(v)) < 1e-4);
  }
  return true;
}

export function ChallengesList({ challenges, result }: { challenges: Challenge[]; result: RunResult | null }) {
  const [hints, setHints] = useState<Set<number>>(new Set());
  if (challenges.length === 0) return null;
  return (
    <div className="challenges">
      <h3>
        <span className="sec-icon">🎯</span> Challenges
        <span className="muted challenges-sub">edit the setup above until it turns green</span>
      </h3>
      {challenges.map((ch, i) => {
        const done = goalMet(ch, result);
        return (
          <div key={i} className={`challenge${done ? " done" : ""}`}>
            <span className="challenge-check">{done ? "✓" : i + 1}</span>
            <div className="challenge-body">
              <Md>{ch.prompt}</Md>
              {ch.hint &&
                (hints.has(i) ? (
                  <div className="hint">
                    <Md>{ch.hint}</Md>
                  </div>
                ) : (
                  <button className="link-btn" onClick={() => setHints((h) => new Set(h).add(i))}>
                    Show hint
                  </button>
                ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}

// ---- 5. Quiz ------------------------------------------------------------------------

const KIND_LABEL: Record<Question["type"], string> = {
  mcq: "Concept",
  code: "Spot the code",
  shape: "Predict the shape",
  value: "Predict the value",
};

interface Answer {
  response: string;
  checked: boolean;
  correct: boolean;
}

function isCorrect(q: Question, response: string): boolean {
  switch (q.type) {
    case "mcq":
    case "code":
      return Number(response) === q.answer;
    case "shape": {
      const dims = parseShape(response);
      return dims !== null && JSON.stringify(dims) === JSON.stringify(q.answer);
    }
    case "value": {
      if (typeof q.answer === "string") {
        // Text cell (pandas): case- and quote-insensitive.
        const norm = (s: string) => s.trim().replace(/^['"]|['"]$/g, "").toLowerCase();
        return response.trim() !== "" && norm(response) === norm(q.answer);
      }
      const v = Number(response.replace("−", "-"));
      return response.trim() !== "" && Math.abs(v - q.answer) <= Math.max(0.01, Math.abs(q.answer) * 0.005);
    }
  }
}

export function QuizView({
  backend,
  lesson,
  best,
  onScore,
  onTry,
}: {
  backend: string;
  lesson: Lesson | null;
  best: number | undefined;
  onScore: (score: number) => void;
  onTry: (setup: Setup) => void;
}) {
  const [answers, setAnswers] = useState<Answer[]>(() => blank(lesson));
  if (!lesson) return <div className="soon">No quiz for this op yet.</div>;

  const checkedCount = answers.filter((a) => a.checked).length;
  const score = answers.filter((a) => a.correct).length;
  const finished = checkedCount === lesson.quiz.length;

  const check = (i: number) => {
    const next = answers.map((a, j) => (j === i ? { ...a, checked: true, correct: isCorrect(lesson.quiz[i], a.response) } : a));
    setAnswers(next);
    if (next.every((a) => a.checked)) onScore(next.filter((a) => a.correct).length);
  };

  return (
    <div className="quiz">
      <div className="quiz-head">
        <div className="quiz-progress">
          {answers.map((a, i) => (
            <span key={i} className={`dot${a.checked ? (a.correct ? " ok" : " bad") : ""}`} />
          ))}
        </div>
        <span className="muted">
          {checkedCount}/{lesson.quiz.length} answered{best !== undefined && ` · best ${best}/5`}
        </span>
      </div>

      {lesson.quiz.map((q, i) => {
        const a = answers[i];
        const set = (response: string) => setAnswers((prev) => prev.map((x, j) => (j === i ? { ...x, response } : x)));
        return (
          <section key={i} className={`question${a.checked ? (a.correct ? " ok" : " bad") : ""}`}>
            <div className="q-head">
              <span className="q-num">{i + 1}</span>
              <span className="q-kind">{KIND_LABEL[q.type]}</span>
            </div>
            <Md>{q.prompt}</Md>

            {(q.type === "shape" || q.type === "value") && (
              <div className="q-shape">
                <div className="q-shape-label">
                  {q.type === "shape" && !a.checked ? "Shape & size — what goes in the ? box" : "Shape & size"}
                </div>
                <SetupShape backend={backend} op={lesson.op} setup={q.setup} mystery={q.type === "shape" && !a.checked} />
              </div>
            )}

            {(q.type === "mcq" || q.type === "code") && (
              <div className="choices">
                {q.choices.map((c, ci) => {
                  const state = a.checked ? (ci === q.answer ? " right" : String(ci) === a.response ? " wrong" : "") : "";
                  return (
                    <label key={ci} className={`choice${String(ci) === a.response ? " picked" : ""}${state}`}>
                      <input
                        type="radio"
                        name={`q${i}`}
                        disabled={a.checked}
                        checked={String(ci) === a.response}
                        onChange={() => set(String(ci))}
                      />
                      <Md>{c}</Md>
                    </label>
                  );
                })}
              </div>
            )}
            {(q.type === "shape" || q.type === "value") && (
              <div className="free-answer">
                <span className="muted">{q.type === "shape" ? "shape =" : "value ="}</span>
                <input
                  className="answer-input"
                  value={a.response}
                  disabled={a.checked}
                  placeholder={q.type === "shape" ? "e.g. 2, 3" : "e.g. 4.5"}
                  onChange={(e) => set(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && a.response && !a.checked && check(i)}
                />
              </div>
            )}

            {!a.checked ? (
              <button className="primary" disabled={!a.response} onClick={() => check(i)}>
                Check
              </button>
            ) : (
              <div className="feedback">
                <div className="verdict">
                  {a.correct ? "✓ Correct" : `✗ Not quite — answer: ${answerText(q)}`}
                </div>
                <Md>{q.explain}</Md>
                {(q.type === "shape" || q.type === "value") && (
                  <button className="link-btn" onClick={() => onTry(q.setup)}>
                    ▶ Run it in Play
                  </button>
                )}
              </div>
            )}
          </section>
        );
      })}

      {finished && (
        <div className={`quiz-result${score === 5 ? " perfect" : ""}`}>
          <div className="quiz-score">
            {score}/5 {score === 5 ? "🎉" : ""}
          </div>
          <p>{score === 5 ? "Perfect — you've got this op." : "Review the explanations above, then try again."}</p>
          <button onClick={() => setAnswers(blank(lesson))}>Retry quiz</button>
        </div>
      )}
    </div>
  );
}

function blank(lesson: Lesson | null): Answer[] {
  return (lesson?.quiz ?? []).map(() => ({ response: "", checked: false, correct: false }));
}

function answerText(q: Question): string {
  switch (q.type) {
    case "mcq":
    case "code":
      return `option ${q.answer + 1}`;
    case "shape":
      return `(${q.answer.join(", ")}${q.answer.length === 1 ? "," : ""})`;
    case "value":
      return String(q.answer);
  }
}

// ---- tabs ---------------------------------------------------------------------------

export type Tab = "learn" | "syntax" | "animate" | "watch" | "play" | "quiz" | "cards";

export const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: "learn", label: "Learn", icon: "📖" },
  { id: "syntax", label: "Syntax", icon: "{ }" },
  { id: "animate", label: "Animate", icon: "▶" },
  { id: "watch", label: "Watch", icon: "🎬" },
  { id: "play", label: "Play", icon: "🧪" },
  { id: "quiz", label: "Quiz", icon: "✔" },
  { id: "cards", label: "Cards", icon: "🃏" },
];
