import { useEffect, useState } from "react";

/** Brand mark: a matrix — square brackets around 9 square entries, the centre one highlighted. */
export function Logo() {
  const cells = [0, 1, 2].flatMap((r) => [0, 1, 2].map((c) => ({ r, c })));
  return (
    <svg className="logo" viewBox="0 0 28 28" aria-hidden>
      <rect width="28" height="28" rx="7" fill="var(--accent)" />
      <path d="M7 6 H5 V22 H7" stroke="#fff" strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M21 6 H23 V22 H21" stroke="#fff" strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {cells.map(({ r, c }) => {
        const center = r === 1 && c === 1;
        return (
          <rect
            key={`${r}${c}`}
            x={8 + c * 4.5}
            y={8 + r * 4.5}
            width={3}
            height={3}
            rx={0.6}
            fill={center ? "#fbbf24" : "#fff"}
            opacity={center ? 1 : 0.9}
          />
        );
      })}
    </svg>
  );
}

type Theme = "system" | "light" | "dark";
const THEME_KEY = "flowviz.theme";

function readTheme(): Theme {
  try {
    const v = localStorage.getItem(THEME_KEY);
    return v === "light" || v === "dark" ? v : "system";
  } catch {
    return "system";
  }
}

export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>(readTheme);
  useEffect(() => {
    const root = document.documentElement;
    if (theme === "system") delete root.dataset.theme;
    else root.dataset.theme = theme;
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch {
      /* storage unavailable: theme just isn't remembered */
    }
  }, [theme]);
  const next: Record<Theme, Theme> = { system: "light", light: "dark", dark: "system" };
  const icon = { system: "◐", light: "☀", dark: "☾" }[theme];
  return (
    <button className="icon-btn" onClick={() => setTheme(next[theme])} title={`Theme: ${theme} (click to change)`}>
      {icon}
    </button>
  );
}

/** useState that survives reloads (per browser); falls back silently without storage. */
export function usePersistentState<T>(key: string, initial: T): [T, (v: T | ((p: T) => T)) => void] {
  const [value, setValue] = useState<T>(() => {
    try {
      const raw = localStorage.getItem(key);
      return raw === null ? initial : (JSON.parse(raw) as T);
    } catch {
      return initial;
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* storage unavailable */
    }
  }, [key, value]);
  return [value, setValue];
}

export const isNarrow = () => window.matchMedia("(max-width: 720px)").matches;
