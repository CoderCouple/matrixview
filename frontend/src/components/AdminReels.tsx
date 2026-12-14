import { AdminVisitors } from "./AdminVisitors";
import { useEffect, useMemo, useState } from "react";
import { api, type AdminReel } from "../api";

/**
 * Local-only reel admin (dev server + FLOWVIZ_ADMIN=1 backend): every op's reel — script, video,
 * voice, finished, YouTube slot — with an Upload button that schedules a finished reel into its slot.
 */

const TRACK_NAME: Record<string, string> = { torch: "PyTorch", numpy: "NumPy", pandas: "pandas", mpl: "Matplotlib" };
type Filter = "all" | "complete" | "ready" | "uploaded" | "missing" | "voiced" | "novoice";

const fmtSlot = (iso: string | null) =>
  iso
    ? new Date(iso).toLocaleString(undefined, { weekday: "short", day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" })
    : "—";

function Mark({ ok, label }: { ok: boolean; label?: string }) {
  return <span className={`adm-mark ${ok ? "yes" : "no"}`}>{ok ? "✓" : "·"}{label ? ` ${label}` : ""}</span>;
}

export function AdminReels() {
  const [rows, setRows] = useState<AdminReel[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [track, setTrack] = useState("all");
  const [filter, setFilter] = useState<Filter>("all");
  const [confirm, setConfirm] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [notes, setNotes] = useState<Record<string, string>>({});

  const load = () =>
    api
      .adminReels()
      .then((d) => {
        setRows(d.rows);
        setError(null);
      })
      .catch((e) => setError(String(e.message ?? e)));
  useEffect(() => {
    load();
  }, []);

  const upload = async (r: AdminReel) => {
    setConfirm(null);
    setBusy(r.key);
    try {
      const res = await api.uploadReel(r.backend, r.op);
      setNotes((n) => ({ ...n, [r.key]: `Uploaded · publishes ${fmtSlot(res.publish_at)}` }));
      await load();
    } catch (e) {
      setNotes((n) => ({ ...n, [r.key]: `Failed: ${(e as Error).message}` }));
    } finally {
      setBusy(null);
    }
  };

  const counts = useMemo(() => {
    const rs = (rows ?? []).filter((r) => track === "all" || r.backend === track);
    return {
      total: rs.length,
      script: rs.filter((r) => r.script).length,
      voiced: rs.filter((r) => r.voice === "voiced").length,
      silent: rs.filter((r) => r.voice !== "voiced").length,
      complete: rs.filter((r) => r.complete).length,
      uploaded: rs.filter((r) => r.videoId).length,
    };
  }, [rows, track]);

  const shown = (rows ?? []).filter(
    (r) =>
      (track === "all" || r.backend === track) &&
      (filter === "all" ||
        (filter === "complete" && r.complete) ||
        (filter === "ready" && r.complete && !r.videoId) ||
        (filter === "uploaded" && !!r.videoId) ||
        (filter === "missing" && !r.complete) ||
        (filter === "voiced" && r.voice === "voiced") ||
        (filter === "novoice" && r.voice !== "voiced")),
  );

  if (error)
    return (
      <div className="admin-reels">
        <h1 className="op-name">Reels admin</h1>
        <div className="error">
          {error}. Start the backend with <code>FLOWVIZ_ADMIN=1 uv run flowviz</code> (this page works only locally).
        </div>
      </div>
    );

  return (
    <div className="admin-reels">
      <h1 className="op-name">Admin</h1>
      <AdminVisitors />
      <h2>Reels</h2>
      <p className="muted">
        Local only. <b>Complete</b> means ready to upload: script, a voiced 1080×1920 video (audio measured, not just
        present), and a YouTube title, description and tags. Upload schedules it as private on <b>ContextZeroAI</b>,
        published at its planned slot (or the next free one).
      </p>

      <div className="adm-stats">
        {[
          ["Reels", counts.total],
          ["Scripts", counts.script],
          ["Voiced", counts.voiced],
          ["No voice", counts.silent],
          ["Complete", counts.complete],
          ["Uploaded", counts.uploaded],
        ].map(([k, v]) => (
          <div key={k} className="adm-stat">
            <div className="adm-stat-n">{v}</div>
            <div className="adm-stat-k">{k}</div>
          </div>
        ))}
      </div>

      <div className="adm-filters">
        <select value={track} onChange={(e) => setTrack(e.target.value)} aria-label="Track">
          <option value="all">All tracks</option>
          {Object.entries(TRACK_NAME).map(([k, v]) => (
            <option key={k} value={k}>
              {v}
            </option>
          ))}
        </select>
        {(["all", "voiced", "novoice", "complete", "ready", "uploaded", "missing"] as Filter[]).map((f) => (
          <button key={f} className={`adm-chip${filter === f ? " on" : ""}`} onClick={() => setFilter(f)}>
            {{ all: "All", voiced: "Has voice", novoice: "No voice", complete: "Complete", ready: "Ready to upload",
               uploaded: "Uploaded", missing: "Not complete" }[f]}
          </button>
        ))}
        <button className="adm-chip" onClick={load} disabled={!rows}>
          Refresh
        </button>
      </div>

      {!rows ? (
        <p className="muted">Checking every reel…</p>
      ) : (
        <div className="adm-table-wrap">
          <table className="adm-table">
            <thead>
              <tr>
                <th>Track</th>
                <th>Op</th>
                <th>Script</th>
                <th>Video</th>
                <th>Voice</th>
                <th>YouTube title</th>
                <th>Complete</th>
                <th>Slot</th>
                <th>YouTube</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {shown.map((r) => (
                <tr key={r.key} className={r.videoId ? "done" : r.complete ? "ready" : ""}>
                  <td>{TRACK_NAME[r.backend]}</td>
                  <td>
                    <code>{r.op}</code>
                    <div className="muted small">{r.category}</div>
                  </td>
                  <td><Mark ok={r.script} /></td>
                  <td>
                    {r.video ? (
                      <a href={`/reels/${r.backend}/${r.op}.mp4`} target="_blank" rel="noreferrer">
                        {r.height}p · {r.seconds}s
                      </a>
                    ) : (
                      <Mark ok={false} />
                    )}
                  </td>
                  <td>
                    {r.voice === "voiced" ? (
                      <span className="adm-mark yes">✓ Voiced</span>
                    ) : r.voice === "silent" ? (
                      <span className="adm-late">No voice (silent preview)</span>
                    ) : (
                      <span className="muted">No video</span>
                    )}
                  </td>
                  <td className="adm-title" title={r.description ?? undefined}>
                    {r.title ?? <span className="muted">—</span>}
                  </td>
                  <td>
                    {r.complete ? (
                      <span className="adm-mark yes">✓ Ready</span>
                    ) : (
                      <span className="adm-late small">missing: {r.missing.join(", ")}</span>
                    )}
                  </td>
                  <td className={r.slotPassed && !r.videoId ? "adm-late" : ""}>
                    {fmtSlot(r.publishAt ?? r.slot)}
                    {r.slotPassed && !r.videoId && <div className="small">slot passed</div>}
                  </td>
                  <td>
                    {r.videoId ? (
                      <a href={`https://youtu.be/${r.videoId}`} target="_blank" rel="noreferrer">
                        Uploaded
                      </a>
                    ) : (
                      <span className="muted">—</span>
                    )}
                  </td>
                  <td className="adm-action">
                    {!r.videoId && r.complete && confirm !== r.key && (
                      <button className="adm-btn" disabled={!!busy} onClick={() => setConfirm(r.key)}>
                        {busy === r.key ? "Uploading…" : "Upload"}
                      </button>
                    )}
                    {confirm === r.key && (
                      <span className="adm-confirm">
                        <button className="adm-btn primary" onClick={() => upload(r)}>
                          Confirm
                        </button>
                        <button className="adm-btn" onClick={() => setConfirm(null)}>
                          Cancel
                        </button>
                      </span>
                    )}
                    {notes[r.key] && <div className="small">{notes[r.key]}</div>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
