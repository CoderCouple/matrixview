// Admin: who visits the public site (anonymous counts; your own browsers excluded). The local backend fetches
// the numbers from the live API with the stats token (backend/.secrets/stats_token), so the token never
// reaches a browser.

import { useEffect, useState } from "react";

interface Stats {
  enabled: boolean;
  days: number;
  visitors: number;
  views: number;
  returning: number;
  daily: { day: string; visitors: number; views: number }[];
  pages: { path: string; views: number; visitors: number }[];
  tracks: { track: string; visitors: number }[];
  referrers: { site: string; visitors: number }[];
  events: Record<string, number>;
}

const SITE = "https://matrixview-puce.vercel.app";

function Bars({ rows, label, value }: { rows: { k: string; n: number }[]; label: string; value: string }) {
  const max = Math.max(1, ...rows.map((r) => r.n));
  return (
    <div className="vis-card">
      <h3>{label}</h3>
      {rows.length === 0 && <p className="muted">None yet.</p>}
      {rows.map((r) => (
        <div key={r.k} className="vis-bar" title={`${r.n} ${value}`}>
          <span className="vis-bar-k">{r.k}</span>
          <span className="vis-bar-track">
            <i style={{ width: `${(100 * r.n) / max}%` }} />
          </span>
          <b>{r.n}</b>
        </div>
      ))}
    </div>
  );
}

export function AdminVisitors() {
  const [days, setDays] = useState(30);
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    setStats(null);
    setError(null);
    fetch(`/api/admin/visitors?days=${days}`)
      .then(async (r) => (r.ok ? r.json() : Promise.reject(new Error((await r.json().catch(() => ({}))).detail ?? `${r.status}`))))
      .then(setStats)
      .catch((e: Error) => setError(e.message));
  }, [days]);

  const today = stats?.daily.at(-1);
  const yesterday = stats?.daily.at(-2);
  const maxDay = Math.max(1, ...(stats?.daily.map((d) => d.visitors) ?? [1]));

  return (
    <section className="vis">
      <div className="vis-head">
        <h2>Visitors</h2>
        <div className="adm-filters">
          {[1, 7, 30, 90].map((d) => (
            <button key={d} className={`adm-chip${days === d ? " on" : ""}`} onClick={() => setDays(d)}>
              {d === 1 ? "Today" : `${d} days`}
            </button>
          ))}
        </div>
      </div>
      <p className="muted">
        Anonymous counts from the live site, without your visits. Mark each of your browsers once by opening{" "}
        <a href={`${SITE}/?me=1`} target="_blank" rel="noreferrer">
          {SITE.replace("https://", "")}/?me=1
        </a>{" "}
        in it (phone too); <code>?me=0</code> undoes it.
      </p>
      {error && <div className="error">Couldn't load visitor stats: {error}</div>}
      {!error && !stats && <p className="muted">Loading…</p>}
      {stats && !stats.enabled && <div className="error">The live API has no stats storage (Railway volume at /data).</div>}
      {stats?.enabled && (
        <>
          <div className="adm-stats">
            {[
              ["Visitors", stats.visitors],
              ["Page views", stats.views],
              ["Returning", stats.returning],
              ["Today", today?.visitors ?? 0],
              ["Yesterday", yesterday?.visitors ?? 0],
              ["Watched a Short", stats.events.short ?? 0],
              ["Ran the Playground", stats.events.run ?? 0],
            ].map(([k, v]) => (
              <div key={k} className="adm-stat">
                <div className="adm-stat-n">{v}</div>
                <div className="adm-stat-k">{k}</div>
              </div>
            ))}
          </div>
          {stats.daily.length > 1 && (
            <div className="vis-card">
              <h3>Visitors per day</h3>
              <div className="vis-daily">
                {stats.daily.map((d) => (
                  <div key={d.day} className="vis-day" title={`${d.day}: ${d.visitors} visitors, ${d.views} views`}>
                    <i style={{ height: `${(100 * d.visitors) / maxDay}%` }} />
                    <span>{d.day.slice(5)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
          <div className="vis-grid">
            <Bars label="Where they come from" value="visitors" rows={stats.referrers.map((r) => ({ k: r.site, n: r.visitors }))} />
            <Bars label="Tracks" value="visitors" rows={stats.tracks.map((t) => ({ k: t.track, n: t.visitors }))} />
            <Bars label="Top pages" value="visitors" rows={stats.pages.slice(0, 12).map((p) => ({ k: p.path, n: p.visitors }))} />
          </div>
        </>
      )}
    </section>
  );
}
