import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import type { RunResult, TensorData } from "../tensor";

/**
 * Matmul as a 3-D "product cube" (three.js).
 *
 *   a (n×k)  is a wall on the left        cells at (x=-1, y=-i, z=k)
 *   b (k×m)  lies on top                  cells at (x=j,  y=+1, z=k)
 *   out(n×m) stands at the front          cells at (x=j,  y=-i, z=-1)
 *
 * The product a[i,k]·b[k,j] lives at (j, -i, k): a's value slides in from the
 * left wall, b's drops from the top, they meet and multiply. Summing over k
 * collapses the cube along its depth onto `out` — which is why k vanishes from
 * the output shape.
 */

type Vec = [number, number, number];

interface Key {
  t: number;
  pos?: Vec;
  scale?: number;
  opacity?: number;
}

interface Track {
  obj: THREE.Object3D;
  keys: Key[];
}

interface Caption {
  t: number;
  text: string;
}

const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

function cssVar(name: string, fallback: string): string {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

/** Text that always faces the camera. */
function label(text: string, color: string, height = 0.34): THREE.Sprite {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d")!;
  const font = "700 64px 'JetBrains Mono', ui-monospace, monospace";
  ctx.font = font;
  const w = Math.ceil(ctx.measureText(text).width) + 24;
  canvas.width = w;
  canvas.height = 88;
  ctx.font = font;
  ctx.fillStyle = color;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, w / 2, 46);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  sprite.scale.set((height * w) / 88, height, 1);
  sprite.renderOrder = 10;
  return sprite;
}

function fmt(v: number): string {
  return Number.isInteger(v) ? String(v) : String(Number(v.toPrecision(3)));
}

export default function Matmul3D({ result }: { result: RunResult }) {
  const hostRef = useRef<HTMLDivElement>(null);
  const [caption, setCaption] = useState("");
  const [playing, setPlaying] = useState(true);
  const [autoRotate, setAutoRotate] = useState(true);
  const api = useRef<{ restart: () => void; setPlaying: (p: boolean) => void; setRotate: (r: boolean) => void } | null>(null);

  useEffect(() => {
    const host = hostRef.current;
    const [a, b] = result.tensors.filter((t) => t.role === "input");
    const out = result.tensors.find((t) => t.role === "output");
    if (!host || !a || !b || !out || a.rank !== 2 || b.rank !== 2) return;

    const n = a.shape[0];
    const K = a.shape[1];
    const m = b.shape[1];
    const val = (t: TensorData, r: number, c: number) => Number(t.data[r * t.shape[1] + c]);

    // ---- scene ---------------------------------------------------------------------
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    host.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
    const center = new THREE.Vector3((m - 1) / 2, -(n - 1) / 2, (K - 1) / 2);
    const span = Math.max(n, m, K) + 2;
    // Front-left-top: a's wall (left), b (top) and out (front) are all in view.
    camera.position.set(center.x - span * 0.95, center.y + span * 0.85, center.z - span * 1.25);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.copy(center);
    controls.enableDamping = true;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.5;
    controls.minDistance = span * 0.8;
    controls.maxDistance = span * 4;

    scene.add(new THREE.AmbientLight(0xffffff, 1.6));
    const sun = new THREE.DirectionalLight(0xffffff, 1.6);
    sun.position.set(6, 10, -8);
    scene.add(sun);

    const text = cssVar("--text", "#161a23");
    const colA = new THREE.Color(cssVar("--t0", "#2563eb"));
    const colB = new THREE.Color(cssVar("--t1", "#059669"));
    const colOut = new THREE.Color(cssVar("--tout", "#b45309"));
    const colProd = new THREE.Color(cssVar("--term", "#e11d74"));
    const white = new THREE.Color(0xffffff);

    const disposables: { dispose: () => void }[] = [];
    const box = (sx: number, sy: number, sz: number, color: THREE.Color, opacity = 1) => {
      const geo = new THREE.BoxGeometry(sx, sy, sz);
      const mat = new THREE.MeshStandardMaterial({ color, transparent: true, opacity, roughness: 0.55, metalness: 0.05 });
      const mesh = new THREE.Mesh(geo, mat);
      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(geo),
        new THREE.LineBasicMaterial({ color: new THREE.Color(text), transparent: true, opacity: 0.55 }),
      );
      mesh.add(edges);
      disposables.push(geo, mat, edges.geometry, edges.material as THREE.Material);
      return mesh;
    };
    const tint = (base: THREE.Color, v: number, lo: number, hi: number) =>
      white.clone().lerp(base, 0.25 + 0.6 * (hi === lo ? 0.5 : (v - lo) / (hi - lo)));
    const range = (t: TensorData) => [Number(t.stats.min ?? 0), Number(t.stats.max ?? 1)] as const;

    const S = 0.9; // cell size
    const T = 0.14; // tile thickness
    const posA = (i: number, k: number): Vec => [-1.15, -i, k];
    const posB = (k: number, j: number): Vec => [j, 1.15, k];
    const posC = (i: number, j: number): Vec => [j, -i, -1.15];
    const posP = (i: number, j: number, k: number): Vec => [j, -i, k];

    const group = new THREE.Group();
    scene.add(group);
    const place = (obj: THREE.Object3D, p: Vec) => obj.position.set(...p);

    // a: wall on the left
    const [aLo, aHi] = range(a);
    const aTiles: THREE.Mesh[][] = [];
    for (let i = 0; i < n; i++) {
      aTiles.push([]);
      for (let k = 0; k < K; k++) {
        const tile = box(T, S, S, tint(colA, val(a, i, k), aLo, aHi));
        place(tile, posA(i, k));
        const l = label(fmt(val(a, i, k)), text);
        l.position.set(-0.12, 0, 0);
        tile.add(l);
        group.add(tile);
        aTiles[i].push(tile);
      }
    }
    // b: lying on top
    const [bLo, bHi] = range(b);
    const bTiles: THREE.Mesh[][] = [];
    for (let k = 0; k < K; k++) {
      bTiles.push([]);
      for (let j = 0; j < m; j++) {
        const tile = box(S, T, S, tint(colB, val(b, k, j), bLo, bHi));
        place(tile, posB(k, j));
        const l = label(fmt(val(b, k, j)), text);
        l.position.set(0, 0.12, 0);
        tile.add(l);
        group.add(tile);
        bTiles[k].push(tile);
      }
    }
    // out: standing at the front; filled in as sums arrive
    const [oLo, oHi] = range(out);
    const cTiles: THREE.Mesh[][] = [];
    const cLabels: THREE.Sprite[][] = [];
    for (let i = 0; i < n; i++) {
      cTiles.push([]);
      cLabels.push([]);
      for (let j = 0; j < m; j++) {
        const v = Number(out.data[i * m + j]);
        const tile = box(S, S, T, tint(colOut, v, oLo, oHi), 0.12);
        place(tile, posC(i, j));
        const l = label(fmt(v), text, 0.4);
        l.position.set(0, 0, -0.12);
        (l.material as THREE.SpriteMaterial).opacity = 0;
        tile.add(l);
        group.add(tile);
        cTiles[i].push(tile);
        cLabels[i].push(l);
      }
    }

    // Axis captions.
    const nameA = label(`a  (${n}×${K})`, `#${colA.getHexString()}`, 0.42);
    nameA.position.set(-1.15, 0.9, (K - 1) / 2);
    const nameB = label(`b  (${K}×${m})`, `#${colB.getHexString()}`, 0.42);
    nameB.position.set((m - 1) / 2, 2.0, K - 0.2);
    const nameC = label(`out  (${n}×${m})`, `#${colOut.getHexString()}`, 0.42);
    nameC.position.set((m - 1) / 2, -n + 0.15, -1.15);
    const nameK = label(`k: shared, summed away`, `#${colProd.getHexString()}`, 0.3);
    nameK.position.set(m + 0.2, -n + 0.2, (K - 1) / 2);
    group.add(nameA, nameB, nameC, nameK);

    // ---- timeline ------------------------------------------------------------------
    const tracks: Track[] = [];
    const captions: Caption[] = [];
    const addTrack = (obj: THREE.Object3D, keys: Key[]) => {
      tracks.push({ obj, keys });
      group.add(obj);
    };
    const productCube = (v: number) => {
      const cube = box(0.5, 0.5, 0.5, colProd.clone().lerp(white, 0.25));
      const l = label(fmt(v), text, 0.3);
      l.position.set(0, 0.42, 0);
      cube.add(l);
      return cube;
    };
    const fillOut = (i: number, j: number, at: number) => {
      tracks.push({ obj: cTiles[i][j], keys: [{ t: 0, opacity: 0.12 }, { t: at, opacity: 0.12 }, { t: at + 0.4, opacity: 1 }] });
      tracks.push({ obj: cLabels[i][j], keys: [{ t: 0, opacity: 0 }, { t: at, opacity: 0 }, { t: at + 0.4, opacity: 1 }] });
    };
    const glow = (tile: THREE.Mesh, from: number, to: number) =>
      tracks.push({ obj: tile, keys: [{ t: 0, scale: 1 }, { t: from, scale: 1 }, { t: from + 0.3, scale: 1.12 }, { t: to, scale: 1.12 }, { t: to + 0.3, scale: 1 }] });

    let t = 0.8;
    captions.push({ t: 0, text: `a is a wall on the left, b lies on top, out stands at the front.` });

    const cells: [number, number][] = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) cells.push([i, j]);
    const detailed = Math.min(2, cells.length);

    cells.slice(0, detailed).forEach(([i, j], idx) => {
      const speed = idx === 0 ? 1 : 0.6;
      const start = t;
      captions.push({ t: start, text: `out[${i}, ${j}]: row ${i} of a meets column ${j} of b.` });
      for (let k = 0; k < K; k++) glow(aTiles[i][k], start, start + (0.6 + K * 0.65 + 2.4) * speed);
      for (let k = 0; k < K; k++) glow(bTiles[k][j], start, start + (0.6 + K * 0.65 + 2.4) * speed);
      const products: THREE.Mesh[] = [];
      for (let k = 0; k < K; k++) {
        const t0 = start + (0.6 + k * 0.65) * speed;
        const p = posP(i, j, k);
        // a[i,k] slides right along x, b[k,j] drops down along y — they meet at (i, j, k).
        const ghostA = box(0.46, 0.46, 0.46, colA);
        const ghostB = box(0.46, 0.46, 0.46, colB);
        addTrack(ghostA, [
          { t: 0, pos: posA(i, k), scale: 0, opacity: 0 },
          { t: t0, pos: posA(i, k), scale: 1, opacity: 1 },
          { t: t0 + 0.8 * speed, pos: p, scale: 1, opacity: 1 },
          { t: t0 + 0.9 * speed, pos: p, scale: 0, opacity: 0 },
        ]);
        addTrack(ghostB, [
          { t: 0, pos: posB(k, j), scale: 0, opacity: 0 },
          { t: t0, pos: posB(k, j), scale: 1, opacity: 1 },
          { t: t0 + 0.8 * speed, pos: p, scale: 1, opacity: 1 },
          { t: t0 + 0.9 * speed, pos: p, scale: 0, opacity: 0 },
        ]);
        const prod = productCube(val(a, i, k) * val(b, k, j));
        addTrack(prod, [
          { t: 0, pos: p, scale: 0 },
          { t: t0 + 0.8 * speed, pos: p, scale: 0 },
          { t: t0 + 1.05 * speed, pos: p, scale: 1.15 },
          { t: t0 + 1.2 * speed, pos: p, scale: 1 },
        ]);
        products.push(prod);
      }
      const tSum = start + (0.6 + K * 0.65 + 1.0) * speed;
      if (idx === 0) {
        captions.push({ t: start + 0.6 * speed, text: `Each pair meets at depth k and multiplies: a[${i},k] · b[k,${j}].` });
        captions.push({ t: tSum, text: `Sum along k: the products slide forward and merge into out[${i}, ${j}].` });
      }
      products.forEach((prod, k) => {
        const tr = tracks.find((x) => x.obj === prod)!;
        tr.keys.push(
          { t: tSum + k * 0.08, pos: posP(i, j, k), scale: 1 },
          { t: tSum + 1.0 * speed + k * 0.08, pos: posC(i, j), scale: 0.5 },
          { t: tSum + 1.1 * speed + k * 0.08, pos: posC(i, j), scale: 0 },
        );
      });
      fillOut(i, j, tSum + 1.0 * speed);
      t = tSum + 1.8 * speed;
    });

    if (cells.length > detailed) {
      const rest = cells.slice(detailed);
      captions.push({ t, text: `Every other (i, j) does the same — all at once: the whole cube fills…` });
      rest.forEach(([i, j], r) => {
        for (let k = 0; k < K; k++) {
          const p = posP(i, j, k);
          const prod = productCube(val(a, i, k) * val(b, k, j));
          const t0 = t + 0.15 * r + 0.1 * k;
          addTrack(prod, [
            { t: 0, pos: p, scale: 0 },
            { t: t0, pos: p, scale: 0 },
            { t: t0 + 0.4, pos: p, scale: 1 },
            { t: t + 2.2, pos: p, scale: 1 },
            { t: t + 3.2, pos: posC(i, j), scale: 0.5 },
            { t: t + 3.3, pos: posC(i, j), scale: 0 },
          ]);
        }
        fillOut(i, j, t + 3.2);
      });
      captions.push({ t: t + 2.2, text: `…and collapses along k onto out. The shared dimension k disappears.` });
      t += 4;
    }
    captions.push({ t, text: `(${n}×${K}) @ (${K}×${m}) → (${n}×${m}): k is summed away. Drag to orbit, scroll to zoom.` });
    const total = t + 2.5;

    // ---- render loop ---------------------------------------------------------------
    const apply = (time: number) => {
      for (const tr of tracks) {
        const ks = tr.keys;
        let i = 0;
        while (i < ks.length - 1 && ks[i + 1].t <= time) i++;
        const k0 = ks[i];
        const k1 = ks[Math.min(i + 1, ks.length - 1)];
        const f = k1.t > k0.t ? ease(Math.min(1, Math.max(0, (time - k0.t) / (k1.t - k0.t)))) : 1;
        const lerp = (x?: number, y?: number) => (x === undefined ? y : y === undefined ? x : x + (y - x) * f);
        const from = k0.pos ?? k1.pos;
        const to = k1.pos ?? k0.pos;
        if (from && to) tr.obj.position.set(lerp(from[0], to[0])!, lerp(from[1], to[1])!, lerp(from[2], to[2])!);
        const sc = lerp(k0.scale, k1.scale);
        if (sc !== undefined) {
          tr.obj.scale.setScalar(Math.max(sc, 0.0001));
          tr.obj.visible = sc > 0.001;
        }
        const op = lerp(k0.opacity, k1.opacity);
        if (op !== undefined) {
          const mat = (tr.obj as THREE.Mesh | THREE.Sprite).material as THREE.Material | undefined;
          if (mat) mat.opacity = op;
        }
      }
      let cap = captions[0]?.text ?? "";
      for (const c of captions) if (c.t <= time) cap = c.text;
      return cap;
    };

    let time = 0;
    let last = performance.now();
    let running = true;
    let raf = 0;
    let shownCaption = "";
    const frame = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (running) time = Math.min(total, time + dt);
      const cap = apply(time);
      if (cap !== shownCaption) {
        shownCaption = cap;
        setCaption(cap);
      }
      controls.update();
      renderer.render(scene, camera);
      raf = requestAnimationFrame(frame);
    };

    const resize = () => {
      const w = host.clientWidth;
      const h = host.clientHeight;
      renderer.setSize(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize);
    ro.observe(host);
    resize();
    raf = requestAnimationFrame(frame);

    api.current = {
      restart: () => {
        time = 0;
        running = true;
        setPlaying(true);
      },
      setPlaying: (p) => {
        if (p && time >= total) time = 0;
        running = p;
      },
      setRotate: (r) => {
        controls.autoRotate = r;
      },
    };

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      controls.dispose();
      scene.traverse((o) => {
        if (o instanceof THREE.Sprite) {
          o.material.map?.dispose();
          o.material.dispose();
        }
      });
      disposables.forEach((d) => d.dispose());
      renderer.dispose();
      host.removeChild(renderer.domElement);
      api.current = null;
    };
  }, [result]);

  return (
    <section className="three-panel">
      <div className="three-head">
        <h3>
          3D view <span className="beta">experimental</span>
        </h3>
        <div className="three-actions">
          <label className="lines-toggle">
            <input
              type="checkbox"
              checked={autoRotate}
              onChange={(e) => {
                setAutoRotate(e.target.checked);
                api.current?.setRotate(e.target.checked);
              }}
            />
            Auto-rotate
          </label>
          <button
            className="ac-btn"
            onClick={() => {
              const next = !playing;
              setPlaying(next);
              api.current?.setPlaying(next);
            }}
            aria-label={playing ? "Pause" : "Play"}
          >
            {playing ? "❚❚" : "▶"}
          </button>
          <button className="ac-btn" onClick={() => api.current?.restart()} aria-label="Restart">
            ↺
          </button>
        </div>
      </div>
      <div className="three-host" ref={hostRef} />
      <div className="three-caption">{caption}</div>
    </section>
  );
}
