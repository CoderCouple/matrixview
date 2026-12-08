import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { CSS2DObject, CSS2DRenderer } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import type { RunResult, TensorData } from "../tensor";

/**
 * Matmul in 3-D, kept deliberately simple.
 *
 *   a   (n×k) stands on the LEFT    tile (i,k) at x = −G,      y = −i, z = k
 *   b   (k×m) lies on TOP           tile (k,j) at x = j,       y = +G, z = k
 *   out (n×m) faces you at the FRONT tile (i,j) at x = j, y = −i, z = K−1+G
 *
 * a[i,k]·b[k,j] is a cube at (j, −i, k) inside an n×m×k box. Summing over k
 * slides a column of cubes forward into out[i,j] — so k disappears.
 */

const G = 1.25; // gap between the box and the matrices around it
const S = 0.86; // tile size
const T = 0.12; // tile thickness

interface Target {
  pos: THREE.Vector3;
  scale: number;
  opacity: number;
}

interface Thing {
  obj: THREE.Object3D;
  mat: THREE.MeshLambertMaterial;
  edge: THREE.LineBasicMaterial;
  label?: HTMLElement;
  target: Target;
  baseOpacity: number;
}

interface Step {
  caption: string;
  focus: [number, number] | null; // highlighted (i, j)
  products: "none" | "focus" | "all"; // which product cubes exist
  collapsed: Set<string>; // "i,j" columns already summed into out
}

function cssVar(name: string, fallback: string) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
}

const fmt = (v: number) => (Number.isInteger(v) ? String(v) : String(Number(v.toPrecision(3))));

export default function Matmul3D({ result }: { result: RunResult }) {
  const hostRef = useRef<HTMLDivElement>(null);
  const [steps, setSteps] = useState<Step[]>([]);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const applyRef = useRef<(s: Step) => void>(() => {});

  // ---- build the scene once per result ------------------------------------------------
  useEffect(() => {
    const host = hostRef.current;
    const [a, b] = result.tensors.filter((t) => t.role === "input");
    const out = result.tensors.find((t) => t.role === "output");
    if (!host || !a || !b || !out || a.rank !== 2 || b.rank !== 2) return;
    const n = a.shape[0];
    const K = a.shape[1];
    const m = b.shape[1];
    const val = (t: TensorData, r: number, c: number) => Number(t.data[r * t.shape[1] + c]);

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    host.appendChild(renderer.domElement);
    const labels = new CSS2DRenderer();
    labels.domElement.className = "three-labels";
    host.appendChild(labels.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
    const center = new THREE.Vector3((m - 1) / 2, -(n - 1) / 2, (K - 1) / 2);
    const span = Math.max(n, m, K) + 2 * G;
    // Front-left-top: a on the left, b on top, out facing the viewer.
    camera.position.set(center.x - span * 0.72, center.y + span * 0.6, center.z + span * 1.42);
    const controls = new OrbitControls(camera, labels.domElement);
    controls.target.copy(center);
    controls.enableDamping = true;
    controls.enablePan = false;
    controls.minDistance = span * 0.9;
    controls.maxDistance = span * 4;

    scene.add(new THREE.AmbientLight(0xffffff, 2.2));
    const sun = new THREE.DirectionalLight(0xffffff, 1.4);
    sun.position.set(-4, 9, 7);
    scene.add(sun);

    const ink = new THREE.Color(cssVar("--text", "#161a23"));
    const colA = new THREE.Color(cssVar("--t0", "#2563eb"));
    const colB = new THREE.Color(cssVar("--t1", "#059669"));
    const colOut = new THREE.Color(cssVar("--tout", "#b45309"));
    const colP = new THREE.Color(cssVar("--term", "#e11d74"));
    const white = new THREE.Color(0xffffff);
    const soft = (c: THREE.Color, k = 0.55) => white.clone().lerp(c, k);

    const disposables: { dispose: () => void }[] = [];
    const things: Thing[] = [];
    const make = (size: [number, number, number], color: THREE.Color, text: string | null, cls: string, opacity = 1) => {
      const geo = new THREE.BoxGeometry(...size);
      const mat = new THREE.MeshLambertMaterial({ color, transparent: true, opacity });
      const mesh = new THREE.Mesh(geo, mat);
      const edge = new THREE.LineBasicMaterial({ color: ink, transparent: true, opacity: 0.45 * opacity });
      const lines = new THREE.LineSegments(new THREE.EdgesGeometry(geo), edge);
      mesh.add(lines);
      disposables.push(geo, mat, edge, lines.geometry);
      const thing: Thing = { obj: mesh, mat, edge, target: { pos: new THREE.Vector3(), scale: 1, opacity }, baseOpacity: opacity };
      if (text !== null) {
        const el = document.createElement("div");
        el.className = `t3-val ${cls}`;
        el.textContent = text;
        mesh.add(new CSS2DObject(el));
        thing.label = el;
      }
      scene.add(mesh);
      things.push(thing);
      return thing;
    };
    const at = (t: Thing, x: number, y: number, z: number, scale = 1) => {
      t.target.pos.set(x, y, z);
      t.obj.position.set(x, y, z);
      t.target.scale = scale;
      t.obj.scale.setScalar(Math.max(scale, 1e-4));
    };
    const caption = (text: string, cls: string, x: number, y: number, z: number) => {
      const el = document.createElement("div");
      el.className = `t3-name ${cls}`;
      el.innerHTML = text;
      const o = new CSS2DObject(el);
      o.position.set(x, y, z);
      scene.add(o);
    };

    const zOut = K - 1 + G;
    const aT = [...Array(n)].map((_, i) => [...Array(K)].map((_, k) => {
      const t = make([T, S, S], soft(colA, 0.45), fmt(val(a, i, k)), "va");
      at(t, -G, -i, k);
      return t;
    }));
    const bT = [...Array(K)].map((_, k) => [...Array(m)].map((_, j) => {
      const t = make([S, T, S], soft(colB, 0.45), fmt(val(b, k, j)), "vb");
      at(t, j, G, k);
      return t;
    }));
    const cT = [...Array(n)].map((_, i) => [...Array(m)].map((_, j) => {
      const t = make([S, S, T], soft(colOut, 0.5), fmt(Number(out.data[i * m + j])), "vo", 0.15);
      at(t, j, -i, zOut);
      return t;
    }));
    const pT = [...Array(n)].map((_, i) => [...Array(m)].map((_, j) => [...Array(K)].map((_, k) => {
      const t = make([0.5, 0.5, 0.5], soft(colP, 0.7), fmt(val(a, i, k) * val(b, k, j)), "vp");
      at(t, j, -i, k, 0);
      return t;
    })));

    // The n×m×k box the products live in, with its edges measured like the shape diagrams.
    const boxGeo = new THREE.BoxGeometry(m, n, K);
    const boxLines = new THREE.LineSegments(
      new THREE.EdgesGeometry(boxGeo),
      new THREE.LineDashedMaterial({ color: ink, dashSize: 0.18, gapSize: 0.12, transparent: true, opacity: 0.35 }),
    );
    boxLines.computeLineDistances();
    boxLines.position.copy(center);
    scene.add(boxLines);
    disposables.push(boxGeo, boxLines.geometry, boxLines.material as THREE.Material);

    caption(`<b>a</b> (${n}×${K})`, "na", -G, 0.95, (K - 1) / 2);
    caption(`<b>b</b> (${K}×${m})`, "nb", (m - 1) / 2, G + 0.6, (K - 1) / 2);
    caption(`<b>out</b> (${n}×${m})`, "no", (m - 1) / 2, -n + 0.25, zOut);
    caption(`k = ${K}`, "nk", -0.5, -n + 0.35, (K - 1) / 2);
    caption(`m = ${m}`, "nm", (m - 1) / 2, -n + 0.45, -0.6);
    caption(`n = ${n}`, "nn", m - 0.4, -(n - 1) / 2, -0.6);

    // ---- steps ------------------------------------------------------------------------
    const all: Step[] = [];
    const done = new Set<string>();
    all.push({
      caption: `a (${n}×${K}) stands on the left, b (${K}×${m}) lies on top. Their products live in the ${n}×${m}×${K} box.`,
      focus: null,
      products: "none",
      collapsed: new Set(),
    });
    const detailed: [number, number][] = [[0, 0]];
    if (n * m > 1) detailed.push(m > 1 ? [0, 1] : [1, 0]);
    for (const [i, j] of detailed) {
      all.push({ caption: `out[${i}, ${j}]: row ${i} of a meets column ${j} of b.`, focus: [i, j], products: "none", collapsed: new Set(done) });
      all.push({
        caption: `Multiply each pair: a[${i}, k] · b[k, ${j}] gives one cube for every k (${K} cubes).`,
        focus: [i, j],
        products: "focus",
        collapsed: new Set(done),
      });
      done.add(`${i},${j}`);
      all.push({
        caption: `Add along k: the column slides forward into out[${i}, ${j}] = ${fmt(Number(out.data[i * m + j]))}.`,
        focus: [i, j],
        products: "none",
        collapsed: new Set(done),
      });
    }
    if (n * m > detailed.length) {
      all.push({ caption: `Every other (i, j) at once: the whole box fills with products…`, focus: null, products: "all", collapsed: new Set(done) });
      const everything = new Set<string>();
      for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) everything.add(`${i},${j}`);
      all.push({
        caption: `…and collapses along k. k disappears: (${n}×${K}) @ (${K}×${m}) → (${n}×${m}).`,
        focus: null,
        products: "none",
        collapsed: everything,
      });
    }
    setSteps(all);
    setStep(0);

    // Set each object's target for a step; the render loop eases toward it.
    applyRef.current = (s: Step) => {
      const [fi, fj] = s.focus ?? [-1, -1];
      for (let i = 0; i < n; i++)
        for (let k = 0; k < K; k++) {
          const lit = !s.focus || i === fi;
          aT[i][k].target.opacity = lit ? 1 : 0.22;
          aT[i][k].target.scale = s.focus && lit ? 1.08 : 1;
        }
      for (let k = 0; k < K; k++)
        for (let j = 0; j < m; j++) {
          const lit = !s.focus || j === fj;
          bT[k][j].target.opacity = lit ? 1 : 0.22;
          bT[k][j].target.scale = s.focus && lit ? 1.08 : 1;
        }
      for (let i = 0; i < n; i++)
        for (let j = 0; j < m; j++) {
          const isDone = s.collapsed.has(`${i},${j}`);
          cT[i][j].target.opacity = isDone ? 1 : i === fi && j === fj ? 0.45 : 0.15;
          cT[i][j].target.scale = i === fi && j === fj ? 1.06 : 1;
          for (let k = 0; k < K; k++) {
            const p = pT[i][j][k];
            const show = s.products === "all" ? !isDone : s.products === "focus" && i === fi && j === fj;
            if (show) {
              p.target.pos.set(j, -i, k);
              p.target.scale = 1;
            } else if (isDone) {
              p.target.pos.set(j, -i, zOut); // slid forward into out
              p.target.scale = 0;
            } else {
              p.target.pos.set(j, -i, k);
              p.target.scale = 0;
            }
            p.target.opacity = 1;
          }
        }
    };
    applyRef.current(all[0]);

    // ---- render loop ------------------------------------------------------------------
    let raf = 0;
    let last = performance.now();
    const loop = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      const f = 1 - Math.exp(-dt * 6);
      for (const t of things) {
        t.obj.position.lerp(t.target.pos, f);
        const sc = t.obj.scale.x + (t.target.scale - t.obj.scale.x) * f;
        t.obj.scale.setScalar(Math.max(sc, 1e-4));
        t.obj.visible = sc > 0.02;
        t.mat.opacity += (t.target.opacity - t.mat.opacity) * f;
        t.edge.opacity = 0.45 * t.mat.opacity;
        if (t.label) {
          t.label.style.opacity = String(t.obj.visible ? Math.min(1, t.mat.opacity * 1.2) : 0);
          t.label.style.display = t.obj.visible ? "" : "none";
        }
      }
      controls.update();
      renderer.render(scene, camera);
      labels.render(scene, camera);
      raf = requestAnimationFrame(loop);
    };
    const resize = () => {
      const w = host.clientWidth;
      const h = host.clientHeight;
      renderer.setSize(w, h);
      labels.setSize(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(host);
    resize();
    raf = requestAnimationFrame(loop);

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      controls.dispose();
      disposables.forEach((d) => d.dispose());
      renderer.dispose();
      host.removeChild(renderer.domElement);
      host.removeChild(labels.domElement);
    };
  }, [result]);

  // ---- step playback ------------------------------------------------------------------
  useEffect(() => {
    if (steps[step]) applyRef.current(steps[step]);
  }, [step, steps]);

  useEffect(() => {
    if (!playing) return;
    if (step >= steps.length - 1) {
      setPlaying(false);
      return;
    }
    const t = setTimeout(() => setStep((s) => s + 1), 2200);
    return () => clearTimeout(t);
  }, [playing, step, steps.length]);

  const go = (s: number) => {
    setPlaying(false);
    setStep(Math.max(0, Math.min(steps.length - 1, s)));
  };

  return (
    <section className="three-panel">
      <div className="three-head">
        <h3>
          3D view <span className="beta">experimental</span>
        </h3>
        <span className="muted three-hint">drag to look around</span>
      </div>
      <div className="three-host" ref={hostRef} />
      <div className="three-caption">{steps[step]?.caption}</div>
      <div className="three-controls">
        <button className="ac-btn" onClick={() => go(0)} disabled={step === 0} aria-label="Restart">
          ↺
        </button>
        <button className="ac-btn" onClick={() => go(step - 1)} disabled={step === 0} aria-label="Previous step">
          ‹
        </button>
        <button
          className="ac-play"
          onClick={() => {
            if (step >= steps.length - 1) setStep(0);
            setPlaying((p) => !p);
          }}
          aria-label={playing ? "Pause" : "Play"}
        >
          {playing ? "❚❚" : "▶"}
        </button>
        <button className="ac-btn" onClick={() => go(step + 1)} disabled={step >= steps.length - 1} aria-label="Next step">
          ›
        </button>
        <span className="three-step">
          step {step + 1} / {steps.length}
        </span>
      </div>
    </section>
  );
}
