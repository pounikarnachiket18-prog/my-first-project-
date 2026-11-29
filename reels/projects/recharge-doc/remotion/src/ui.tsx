import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";

/* ------------------------------------------------------------------ design tokens */
export const C = {
  ink: "#0b0d10",
  paper: "#f3efe6",
  amber: "#f5a524",
  amberSoft: "#ffd58a",
  teal: "#3fc1c9",
  green: "#3ecf8e",
  red: "#ff5a4c",
  mute: "rgba(240,236,228,.72)",
  glass: "rgba(12,14,18,.62)",
};
export const F = {
  serif: "'Playfair Display', Georgia, serif",
  ui: "'Inter', system-ui, sans-serif",
  mono: "'JetBrains Mono', 'DejaVu Sans Mono', monospace",
  lcd: "'VT323', monospace",
  deva: "'Noto Deva', 'Inter', sans-serif",
  bebas: "'Bebas Neue', 'Inter', sans-serif",
  hand: "'Caveat', cursive",
};

export const FontFaces: React.FC = () => (
  <style>{`
    @font-face { font-family: "Playfair Display"; font-weight: 400; src: url(${staticFile("fonts/playfair-display-latin-400-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Playfair Display"; font-weight: 400; font-style: italic; src: url(${staticFile("fonts/playfair-display-latin-400-italic.woff2")}) format("woff2"); }
    @font-face { font-family: "Playfair Display"; font-weight: 700; src: url(${staticFile("fonts/playfair-display-latin-700-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Playfair Display"; font-weight: 900; src: url(${staticFile("fonts/playfair-display-latin-900-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Inter"; font-weight: 400; src: url(${staticFile("fonts/inter-latin-400-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Inter"; font-weight: 600; src: url(${staticFile("fonts/inter-latin-600-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Inter"; font-weight: 800; src: url(${staticFile("fonts/inter-latin-800-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "VT323"; src: url(${staticFile("fonts/vt323-latin-400-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Bebas Neue"; src: url(${staticFile("fonts/bebas-neue-latin-400-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Caveat"; font-weight: 700; src: url(${staticFile("fonts/caveat-latin-700-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Noto Deva"; font-weight: 700; src: url(${staticFile("fonts/noto-sans-devanagari-devanagari-700-normal.woff2")}) format("woff2"); }
    @font-face { font-family: "Noto Deva"; font-weight: 800; src: url(${staticFile("fonts/noto-sans-devanagari-devanagari-800-normal.woff2")}) format("woff2"); }
  `}</style>
);

/* ------------------------------------------------------------------ time helpers */
export const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps; // seconds since the enclosing Sequence started
};
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const k = (t: number, a: number, b: number, e = ease) =>
  interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;

/** fade-in / fade-out envelope for an element that lives between a and b (seconds) */
export const env = (t: number, a: number, b: number, fin = 0.35, fout = 0.3) => Math.min(k(t, a, a + fin), 1 - k(t, b - fout, b));

/* ------------------------------------------------------------------ 3D plate (Blender frames) */
type PlateProps = {
  shot: string;
  count: number;
  /** piecewise-linear time remap: [[sceneSeconds, frameNumber], ...] */
  map: [number, number][];
  zoom?: [number, number];
  z0?: number; z1?: number;
  pan?: [number, number, number, number]; // x0,y0,x1,y1 px
  style?: React.CSSProperties;
  height?: number; top?: number;
};
export const frameAt = (map: [number, number][], t: number, count: number) => {
  let f = map[0][1];
  for (let i = 0; i < map.length - 1; i++) {
    const [ta, fa] = map[i], [tb, fb] = map[i + 1];
    if (t >= ta && t <= tb) { f = fa + (fb - fa) * ((t - ta) / (tb - ta)); break; }
    if (t > tb) f = fb;
  }
  return Math.max(1, Math.min(count, Math.round(f)));
};
/* shots rendered at 24 fps exist only on odd frames (+ the last frame) in fast mode */
const STEP2 = new Set(["s01a", "s01b", "s03b", "s03c", "s05a", "s06b"]);
export const Plate: React.FC<PlateProps> = ({ shot, count, map, zoom = [1, 1.04], pan = [0, 0, 0, 0], style, height = 1920, top = 0 }) => {
  const t = useT();
  const dur = Math.max(0.1, map[map.length - 1][0]);   // push runs over the plate's own timeline (not the whole film)
  let n = frameAt(map, t, count);
  if (STEP2.has(shot) && n % 2 === 0 && n !== count) n -= 1;
  const p = Math.min(1, t / dur);
  const z = lerp(zoom[0], zoom[1], p);
  const x = lerp(pan[0], pan[2], p), y = lerp(pan[1], pan[3], p);
  return (
    <div style={{ position: "absolute", left: 0, top, width: 1080, height, overflow: "hidden", ...style }}>
      <Img
        src={staticFile(`plates/${shot}/${String(n).padStart(4, "0")}.png`)}
        style={{ width: "100%", height: "100%", objectFit: "cover", transform: `translate(${x}px, ${y}px) scale(${z})`, transformOrigin: "50% 50%",
          filter: "contrast(1.06) saturate(1.04)" }}
      />
    </div>
  );
};

/* ------------------------------------------------------------------ narration captions */
export const Caption: React.FC<{ text: string; start: number; end: number; y?: number }> = ({ text, start, end, y = 1520 }) => {
  const t = useT();
  if (t < start - 0.05 || t > end + 0.35) return null;
  const words = markWords(text).split(" ");
  const reveal = Math.max(0.6, (end - start) * 0.45);
  const out = 1 - k(t, end, end + 0.3);
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: y, textAlign: "center", opacity: out }}>
      <div style={{ display: "inline", font: `700 50px/1.3 ${F.ui}`, letterSpacing: "-0.01em", color: "#fff",
        textShadow: "0 2px 3px rgba(0,0,0,.7), 0 6px 30px rgba(0,0,0,.65)" }}>
        {words.map((w, i) => {
          const hl = w.startsWith("*");
          const clean = w.replace(/\*/g, "");
          const a = k(t, start + (i / words.length) * reveal, start + (i / words.length) * reveal + 0.25);
          return (
            <span key={i} style={{ opacity: a, display: "inline-block", transform: `translateY(${(1 - a) * 12}px)`, color: hl ? C.amberSoft : "#fff", marginRight: 13 }}>
              {clean}
            </span>
          );
        })}
      </div>
    </div>
  );
};
/* highlight state needs to span "*two words*": pre-process into per-word flags */
export const markWords = (text: string) => {
  let on = false;
  return text.split(" ").map((w) => {
    const starts = w.startsWith("*");
    const ends = /\*[.,!?…]*$/.test(w);
    const hl = on || starts;
    if (starts && !ends) on = true;
    if (ends) on = false;
    return (hl ? "*" : "") + w.replace(/\*/g, "") + (hl ? "*" : "");
  }).join(" ");
};

/* ------------------------------------------------------------------ chapter marker */
export const Chapter: React.FC<{ n: string; title: string; hindi?: string }> = ({ n, title, hindi }) => {
  const t = useT();
  const a = env(t, 0.2, 2.9, 0.5, 0.5);
  return (
    <div style={{ position: "absolute", left: 64, top: 120, opacity: a }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, font: `600 26px ${F.mono}`, letterSpacing: ".3em", color: C.amberSoft }}>
        <span>{n}</span><span style={{ width: 70 * k(t, 0.3, 1.0), height: 3, background: C.amber, display: "block" }} />
      </div>
      <div style={{ marginTop: 10, font: `900 70px/1.02 ${F.serif}`, color: "#fff", textShadow: "0 4px 30px rgba(0,0,0,.6)",
        clipPath: `inset(0 ${100 - 100 * k(t, 0.35, 1.2)}% 0 0)` }}>{title}</div>
      {hindi ? <div style={{ marginTop: 6, font: `700 34px ${F.deva}`, color: C.mute }}>{hindi}</div> : null}
    </div>
  );
};

/* ------------------------------------------------------------------ chips, labels */
export const Pill: React.FC<{ children: React.ReactNode; color?: string; bg?: string; style?: React.CSSProperties }> = ({ children, color = C.ink, bg = C.amber, style }) => (
  <span style={{ display: "inline-block", padding: "8px 18px", borderRadius: 40, background: bg, color, font: `800 24px ${F.mono}`, letterSpacing: ".08em", ...style }}>{children}</span>
);

/** label pinned to a point with a leader line; dir = side the text sits on */
export const Pin: React.FC<{ x: number; y: number; t0: number; label: string; sub?: string; dir?: "up" | "down" | "left" | "right"; len?: number; accent?: string }> = ({ x, y, t0, label, sub, dir = "up", len = 90, accent = C.amber }) => {
  const t = useT();
  const a = k(t, t0, t0 + 0.5);
  if (a <= 0) return null;
  const vertical = dir === "up" || dir === "down";
  const L = len * k(t, t0 + 0.05, t0 + 0.45);
  const sign = dir === "up" || dir === "left" ? -1 : 1;
  const tx = vertical ? x : x + sign * (len + 12);
  const ty = vertical ? y + sign * (len + 12) : y;
  const tf = vertical ? `translate(-50%, ${dir === "up" ? "-100%" : "0"})` : `translate(${dir === "left" ? "-100%" : "0"}, -50%)`;
  return (
    <>
      <div style={{ position: "absolute", left: x - 9, top: y - 9, width: 18, height: 18, borderRadius: 9, background: accent, boxShadow: `0 0 0 6px ${accent}44, 0 0 18px ${accent}`, transform: `scale(${a})` }} />
      <div style={{ position: "absolute", left: vertical ? x - 1.5 : (sign < 0 ? x - L : x), top: vertical ? (sign < 0 ? y - L : y) : y - 1.5, width: vertical ? 3 : L, height: vertical ? L : 3, background: accent }} />
      <div style={{ position: "absolute", left: Math.max(150, Math.min(930, tx)), top: ty, transform: tf, opacity: k(t, t0 + 0.25, t0 + 0.6), whiteSpace: "nowrap",
        padding: "12px 20px", borderRadius: 16, background: "rgba(10,12,16,.78)", border: `2px solid ${accent}99`, textAlign: vertical ? "center" : "left" }}>
        <div style={{ font: `400 46px/1 ${F.bebas}`, letterSpacing: ".04em", color: "#fff" }}>{label}</div>
        {sub ? <div style={{ marginTop: 6, font: `600 20px ${F.mono}`, color: C.mute, letterSpacing: ".04em" }}>{sub}</div> : null}
      </div>
    </>
  );
};

/* ------------------------------------------------------------------ finishing layers */
export const Grade: React.FC = () => {
  const f = useCurrentFrame();
  const n = (a: number, b: number) => { const h = Math.sin(f * 12.9898 + a * 78.233 + b) * 43758.5453; return h - Math.floor(h); };
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 65% at 50% 46%, transparent 55%, rgba(0,0,0,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(transparent 62%, rgba(0,0,0,.55) 100%)" }} />
      <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: "overlay", transform: `translate(${n(1, 2) * 120 - 60}px, ${n(3, 4) * 120 - 60}px)`,
        backgroundImage: "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 1.5 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>\")",
        inset: -100 }} />
    </AbsoluteFill>
  );
};
