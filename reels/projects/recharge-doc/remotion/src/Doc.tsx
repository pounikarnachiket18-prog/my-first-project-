import React from "react";
import { AbsoluteFill, Audio, Easing, Freeze, Img, OffthreadVideo, Sequence, staticFile } from "remotion";
import timeline from "../../timeline.json";
import metaJson from "./meta.json";
import { F, FontFaces, Pin, Grade, useT, k, env, lerp, frameAt, CamPlate, camAt, SpeedLines, HUD, shakeAt, Burst } from "./ui";

/* ===================================================================================
   Just Know It · "How a ₹10 scratch card really worked" (16:9, 1920x1080, 71 s)
   Netflix-documentary style, same branding and voiceover as the 9:16 Just Know It reel.
   The Hinglish voiceover is the master clock: ../../timeline.json holds its line timings
   (vo), the scenes, 3D plates (renders_wide), camera moves and events that land on its phrases.
   =================================================================================== */
const W = 1920, H = 1080;
const META: any = metaJson;
const TL: any = timeline;
const FPS = TL.fps;
const sec = (x: number) => Math.round(x * FPS);
const S: Record<string, any> = Object.fromEntries(TL.scenes.map((s: any) => [s.id, s]));
const EV: Record<string, any> = TL.events;
const PL = (sid: string) => TL.plates.filter((p: any) => p.scene === sid);
const HOOK_END: number = TL.hookEnd, EXP_END: number = TL.expEnd, DUR: number = TL.duration;
const PIN = "8413 2097 5562 3108";
const XF = 0.3;
const RED = "#e3122b", GOLD = "#ffc93c", DEEP = "#7a0010";
const JK = {
  display: "'Inter Display', 'Inter', sans-serif",
  inter: "'Inter', sans-serif",
  serif: "'Caladea', 'Playfair Display', Georgia, serif",
  mono: "'JetBrains Mono', monospace",
};
const hash = (a: number, b: number) => { const h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); };
const pop = (t: number, a: number) => k(t, a, a + 0.3, Easing.out(Easing.back(2)));
const eOut = (x: number) => 1 - Math.pow(1 - x, 3);
const eIn = (x: number) => x * x * x;
const eIO = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const prog = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const Brain: React.FC<{ red?: boolean; w: number; style?: React.CSSProperties }> = ({ red, w, style }) => (
  <Img src={staticFile(red ? "brand/brain_red.png" : "brand/brain.png")} style={{ width: w, height: w * 196 / 177, display: "block", ...style }} />
);

/* ------------------------------------------------------------ crimson documentary grade (explainer plates) */
const DocGrade: React.FC = () => (
  <>
    <AbsoluteFill style={{ background: DEEP, mixBlendMode: "soft-light", opacity: 0.55 }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(20,0,4,.55), transparent 30%, transparent 62%, rgba(10,0,2,.75))" }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 48%, transparent 45%, rgba(25,0,5,.7) 100%)" }} />
  </>
);

/* ------------------------------------------------------------ scene shell */
const Scene: React.FC<{ id: string; dir?: number; shake?: number[]; children?: React.ReactNode; speedFrom?: string; grade?: boolean; plateFilter?: string; noWhipIn?: boolean; noWhipOut?: boolean }> =
  ({ id, dir = 1, shake = [], children, speedFrom, grade = true, plateFilter, noWhipIn, noWhipOut }) => {
  const s = S[id];
  const dur = s.end - s.start;
  return (
    <Sequence from={sec(s.start)} durationInFrames={sec(dur + (noWhipOut ? 0.05 : XF))} name={`${id} ${s.title}`}>
      <Whip dur={dur} dir={dir} first={noWhipIn} last={noWhipOut} shake={shake}>
        <AbsoluteFill style={{ filter: plateFilter ?? "contrast(1.1) saturate(.82) brightness(.93)" }}>
          {PL(id).map((p: any, i: number) => (
            <Sequence key={i} from={sec(p.at)} durationInFrames={sec(p.dur + 0.1)} layout="none">
              <CamPlate shot={p.shot} count={p.count} map={p.map} cam={p.cam} half={p.half} />
            </Sequence>
          ))}
        </AbsoluteFill>
        {grade ? <DocGrade /> : null}
        {speedFrom ? <PlateSpeed id={id} shot={speedFrom} /> : null}
        {children}
      </Whip>
    </Sequence>
  );
};
const Whip: React.FC<{ dur: number; dir: number; first?: boolean; last?: boolean; shake: number[]; children: React.ReactNode }> = ({ dur, dir, first, last, shake, children }) => {
  const t = useT();
  const inn = first ? 1 : k(t, 0, XF, Easing.out(Easing.cubic));
  const out = last ? 0 : k(t, dur, dur + XF, Easing.in(Easing.cubic));
  const x = ((1 - inn) - out) * W * 0.55 * dir;
  const blur = (1 - inn) * 26 + out * 26;
  const sc = 1 + (1 - inn) * 0.08 + out * 0.08;
  return (
    <AbsoluteFill style={{ transform: `translateX(${x.toFixed(1)}px) scale(${sc.toFixed(4)}) ${shakeAt(t, shake)}`, filter: blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : undefined, overflow: "hidden", background: "#000" }}>
      {children}
    </AbsoluteFill>
  );
};
const PlateSpeed: React.FC<{ id: string; shot: string }> = ({ id, shot }) => {
  const t = useT();
  const p = PL(id).find((q: any) => q.shot === shot);
  const c = p ? camAt(p.cam, t - p.at) : { speed: 0 };
  const on = p && t >= p.at && t <= p.at + p.dur;
  return <SpeedLines amount={on ? Math.min(1, c.speed / 10) : 0} color="255,120,130" />;
};
/* red light streak on every whip cut inside the explainer */
const Streaks: React.FC = () => {
  const t = useT();
  return (
    <>
      {TL.scenes.slice(2, -1).map((s: any, i: number) => {
        const u = (t - s.start + 0.05) / 0.36;
        if (u < 0 || u > 1) return null;
        return <div key={i} style={{ position: "absolute", left: lerp(-900, W + 300, u), top: -100, width: 560, height: H + 200, transform: "skewX(-14deg)",
          background: "linear-gradient(90deg, transparent, rgba(227,18,43,.45), rgba(255,200,200,.75), rgba(227,18,43,.45), transparent)", mixBlendMode: "screen" }} />;
      })}
    </>
  );
};
const Glass: React.FC<{ style: React.CSSProperties; children: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: "absolute", borderRadius: 18, background: "rgba(8,2,4,.82)", border: "1px solid rgba(255,90,100,.28)", boxShadow: "0 30px 70px rgba(0,0,0,.6)", ...style }}>{children}</div>
);
const Tag: React.FC<{ children: React.ReactNode; color?: string; border?: string; size?: number; style?: React.CSSProperties }> = ({ children, color = "#fff", border = RED, size = 22, style }) => (
  <span style={{ display: "inline-flex", alignItems: "center", gap: 10, padding: "8px 18px", borderRadius: 8, background: "rgba(8,2,4,.82)", border: `2px solid ${border}`,
    font: `700 ${size}px ${JK.mono}`, letterSpacing: ".14em", color, whiteSpace: "nowrap", ...style }}>{children}</span>
);

/* ============================================================ Just Know It brand layers (global time) */
const Bug: React.FC = () => {
  const t = useT();
  const o = t < EXP_END - 0.1 ? env(t, 0.1, EXP_END, 0.4, 0.2) : 0;
  return (
    <div style={{ position: "absolute", left: 44, top: 30, display: "flex", alignItems: "center", gap: 12, opacity: o, filter: "drop-shadow(0 2px 8px rgba(0,0,0,.7))" }}>
      <Brain w={40} /><span style={{ font: `800 22px/1 ${JK.inter}`, letterSpacing: ".2em", color: "#fff" }}>JUST KNOW IT</span>
    </div>
  );
};
const Footer: React.FC = () => {
  const t = useT();
  const o = t >= HOOK_END + 0.5 && t < EXP_END ? env(t, HOOK_END + 0.5, EXP_END, 0.25, 0.15) : 0;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: H - 52, display: "flex", justifyContent: "center", alignItems: "center", gap: 12, opacity: o }}>
      <Brain w={22} style={{ opacity: 0.9 }} /><span style={{ font: `500 19px/1 ${JK.mono}`, letterSpacing: ".34em", color: "rgba(255,255,255,.62)" }}>JUST KNOW IT</span>
    </div>
  );
};
const RIB = ["#5c000c", "#b3001a", "#e3122b", "#8a0012", "#ff2d42", "#a00016", "#3d0008"], ORDER = [3, 1, 5, 0, 6, 2, 4];
const Ribbons: React.FC<{ mid: number }> = ({ mid }) => {
  const t = useT();
  if (t < mid - 0.45 || t > mid + 0.65) return null;
  const w = W / RIB.length;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {RIB.map((c, i) => {
        const kk = ORDER[i] * 0.028;
        const pin = prog(t, mid - 0.4 + kk, mid - 0.4 + kk + 0.24), pout = prog(t, mid + 0.02 + kk, mid + 0.02 + kk + 0.3);
        const y = H * (1 - eOut(pin)) - H * eIn(pout);
        return <div key={i} style={{ position: "absolute", left: i * w - 1, width: w + 2, top: 0, height: H, background: c, transform: `translateY(${y.toFixed(1)}px)` }} />;
      })}
    </AbsoluteFill>
  );
};
const FlashLogo: React.FC = () => {
  const t = useT();
  const fl = Math.min(prog(t, HOOK_END - 0.18, HOOK_END), 1 - prog(t, HOOK_END + 0.02, HOOK_END + 0.22));
  if (fl <= 0) return null;
  return <div style={{ position: "absolute", left: W / 2 - 100, top: H / 2 - 111, opacity: fl, transform: `scale(${(0.8 + 0.25 * prog(t, HOOK_END - 0.18, HOOK_END + 0.22)).toFixed(3)})` }}><Brain w={200} /></div>;
};
const Sweep: React.FC = () => {
  const t = useT();
  const st = TL.steps.find((s: any) => t > s.start - 0.35 && t < s.start + 0.35);
  if (!st) return null;
  const sw = prog(t, st.start - 0.35, st.start + 0.35);
  return <div style={{ position: "absolute", left: -700, top: -400, width: 560, height: H + 800, mixBlendMode: "screen", filter: "blur(18px)", opacity: Math.sin(Math.PI * sw),
    transform: `translateX(${(3300 * eIO(sw)).toFixed(1)}px) rotate(14deg)`,
    background: "linear-gradient(90deg, rgba(227,18,43,0), rgba(227,18,43,.55) 40%, rgba(255,190,190,.7) 50%, rgba(227,18,43,.55) 60%, rgba(227,18,43,0))" }} />;
};
/* STEP 0N heading, held for the whole step */
const StepTitle: React.FC = () => {
  const t = useT();
  const steps = TL.steps;
  const i = steps.findIndex((s: any, j: number) => t >= s.start && (j === steps.length - 1 ? t < S.s09.end : t < steps[j + 1].start));
  if (i < 0) return null;
  const s = steps[i], end = i === steps.length - 1 ? S.s09.end : steps[i + 1].start;
  const a = prog(t, s.start + 0.15, s.start + 0.6), o = 1 - prog(t, end - 0.25, end);
  const line = eOut(prog(t, s.start + 0.1, s.start + 0.5));
  return (
    <div style={{ position: "absolute", left: 90, top: 92, opacity: Math.min(eOut(a), o) }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14, font: `500 20px/1 ${JK.mono}`, letterSpacing: ".32em", color: "#ff4a5c" }}>
        STEP {s.n}<span style={{ width: 90 * line, height: 2, background: "#ff4a5c", display: "block" }} />
      </div>
      <div style={{ marginTop: 12, font: `700 60px/1.05 ${JK.serif}`, color: "#fff", textShadow: "0 4px 24px rgba(0,0,0,.8)", filter: `blur(${(8 * (1 - a)).toFixed(1)}px)`, transform: `translateY(${(18 * (1 - eOut(a))).toFixed(1)}px)` }}>
        {s.a} <i style={{ fontWeight: 700, color: "#ff8a95" }}>{s.b}</i>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------ Hinglish captions from the voiceover (word-by-word, current word gold) */
type TW = { w: string; t0: number; t1: number };
const CHUNKS: { words: TW[]; s: number; e: number }[] = (() => {
  const out: { words: TW[]; s: number; e: number }[] = [];
  const core = (w: string) => w.replace(/[^A-Za-z0-9']/g, "").length + 2;
  const pause = (w: string) => (/\.\.\.$/.test(w) ? 4 : /[.?!]$/.test(w) ? 2.5 : /,$/.test(w) ? 1.2 : 0);
  const spread = (ws: string[], a: number, b: number): TW[] => {
    const total = ws.reduce((s, w, i) => s + core(w) + (i < ws.length - 1 ? pause(w) : 0), 0);
    const kk = (b - a) / total; let t = a;
    return ws.map((w, i) => { const t0 = t; t += core(w) * kk; const t1 = t; if (i < ws.length - 1) t += pause(w) * kk; return { w, t0, t1 }; });
  };
  for (const line of TL.vo) {
    const words: string[] = line.text.split(/[ \t\n]+/).filter(Boolean);
    let timed: TW[] | null = null;
    if (line.segs && line.segs.length > 1) {
      const phrases: string[][] = []; let cur: string[] = [];
      words.forEach((w) => { cur.push(w); if (/(\.\.\.|…|[.?!,])$/.test(w)) { phrases.push(cur); cur = []; } });
      if (cur.length) phrases.push(cur);
      const SN = line.segs.length;
      if (phrases.length >= SN) {
        const lens = phrases.map((p) => p.reduce((s, w) => s + core(w), 0));
        const segTot = line.segs.reduce((s: number, [a, b]: number[]) => s + (b - a), 0), phTot = lens.reduce((a, b) => a + b, 0);
        const groups: string[][] = []; let pi = 0;
        for (let si = 0; si < SN; si++) {
          const g = [phrases[pi++]];
          const target = line.segs.slice(0, si + 1).reduce((s: number, [a, b]: number[]) => s + (b - a), 0) / segTot;
          const cum = () => lens.slice(0, pi).reduce((a, b) => a + b, 0) / phTot;
          while (pi < phrases.length - (SN - si - 1) && (si === SN - 1 || Math.abs(cum() + lens[pi] / phTot - target) < Math.abs(cum() - target))) g.push(phrases[pi++]);
          groups.push(g.flat());
        }
        timed = groups.flatMap((g, si) => spread(g, line.segs[si][0], line.segs[si][1]));
      }
    }
    if (!timed) timed = spread(words, line.start, line.end);
    let cur: TW[] = [];
    const flush = () => { if (cur.length) out.push({ words: cur, s: cur[0].t0 - 0.06, e: cur[cur.length - 1].t1 }); cur = []; };
    timed.forEach((tw) => {
      const chars = cur.reduce((a, x) => a + x.w.length + 1, 0);
      if (cur.length && (cur.length >= 5 || chars + tw.w.length > 32)) flush();
      cur.push(tw);
      if (/(\.\.\.|[.?!])$/.test(tw.w) || (/,$/.test(tw.w) && cur.length >= 2)) flush();
    });
    flush();
  }
  out.forEach((c, i) => { const n = out[i + 1]; c.e = Math.min(n ? n.s : Infinity, c.e + 0.7); });
  return out;
})();
const Captions: React.FC = () => {
  const t = useT();
  const c = CHUNKS.find((c) => t >= c.s && t < c.e);
  if (!c) return null;
  const p = eOut(prog(t, c.s, c.s + 0.12));
  const y = t >= EXP_END ? 935 : 838;
  return (
    <div style={{ position: "absolute", left: 160, right: 160, top: y, textAlign: "center", opacity: p, transform: `translateY(${(14 * (1 - p)).toFixed(1)}px) scale(${(0.94 + 0.06 * p).toFixed(3)})`,
      font: `800 52px/1.16 ${JK.display}`, letterSpacing: "-.005em",
      textShadow: "0 0 3px #000, 0 2px 4px rgba(0,0,0,.95), 0 0 22px rgba(0,0,0,.9), 0 0 44px rgba(0,0,0,.6)" }}>
      {c.words.map((w, i) => (
        <span key={i} style={{ display: "inline-block", margin: "0 .13em", color: t >= w.t0 && t < w.t1 + 0.04 ? GOLD : t < w.t0 ? "rgba(255,255,255,.78)" : "#fff" }}>{w.w}</span>
      ))}
    </div>
  );
};

/* =========================================================================== S01 HOOK (user's 16:9 clip, natural) */
const S01: React.FC = () => {
  const t = useT();
  const e = EV.s01;
  const v = <OffthreadVideo src={staticFile("hook/hook16x9.mp4")} muted style={{ position: "absolute", inset: 0, width: W, height: H, objectFit: "cover" }} />;
  const h1 = ["Remember", "this?"];
  const u = eIO(prog(t, e.remember + 1.0, e.remember + 1.5)) * (1 - prog(t, 4.0, 4.3));
  const a1 = prog(t, e.actually, e.actually + 0.4), a2 = prog(t, e.actually + 0.3, e.actually + 0.8), o2 = prog(t, e.actually_out - 0.35, e.actually_out);
  const dl = prog(t, 0.2, 1.3);
  return (
    <AbsoluteFill>
      {t < 9.95 ? v : <Freeze frame={Math.round(9.95 * FPS)}>{v}</Freeze>}
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,.78), rgba(0,0,0,.45) 32%, rgba(0,0,0,0) 55%)", opacity: env(t, 0, HOOK_END, 0.25, 0.3) * 0.95 }} />
      {/* the clip's AI sparkle watermark -> Just Know It brain */}
      <div style={{ position: "absolute", left: 1740 - 48, top: 900 - 48, width: 96, height: 96, borderRadius: 48, backdropFilter: "blur(14px)", WebkitBackdropFilter: "blur(14px)" }} />
      <div style={{ position: "absolute", left: 1740 - 34, top: 900 - 40, opacity: 0.92, filter: "drop-shadow(0 2px 6px rgba(0,0,0,.6))" }}><Brain w={68} /></div>
      {/* DOCUMENTARY label */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 58, display: "flex", justifyContent: "center", alignItems: "center", gap: 14, opacity: env(t, 0.2, HOOK_END - 0.25, 0.6, 0.3) }}>
        <Brain red w={34} /><span style={{ font: `700 22px/1 ${JK.inter}`, letterSpacing: `${(0.95 - 0.45 * eOut(dl)).toFixed(3)}em`, color: "#fff", whiteSpace: "nowrap" }}>DOCUMENTARY</span>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 104, textAlign: "center", font: `900 96px/1.02 ${JK.display}`, letterSpacing: "-.02em", color: "#fff", textShadow: "0 6px 30px rgba(0,0,0,.6)" }}>
        {h1.map((w, i) => {
          const p = prog(t, e.remember + i * 0.4, e.remember + i * 0.4 + 0.5), out = prog(t, 4.1, 4.5);
          return <span key={i} style={{ display: "inline-block", margin: "0 .14em", opacity: eOut(p) * (1 - out), filter: `blur(${(14 * (1 - p) + 16 * out).toFixed(1)}px)`,
            transform: `translateY(${(40 * (1 - eOut(p)) - 30 * eIn(out)).toFixed(1)}px) scale(${(0.85 + 0.15 * Math.min(1.08, 1 + 2.9 * Math.pow(p - 1, 3) + 1.9 * Math.pow(p - 1, 2))).toFixed(3)})` }}>{w}</span>;
        })}
      </div>
      <div style={{ position: "absolute", left: W / 2 - 230, top: 214, width: 460, height: 9, background: RED, boxShadow: "0 0 24px rgba(227,18,43,.8)", transformOrigin: "left center", transform: `scaleX(${u.toFixed(3)})`, opacity: u > 0 ? 1 : 0 }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 92, textAlign: "center", textShadow: "0 6px 30px rgba(0,0,0,.7)", color: "#fff" }}>
        <span style={{ display: "block", font: `800 66px/1.05 ${JK.display}`, opacity: eOut(a1) * (1 - o2), transform: `translateY(${(30 * (1 - eOut(a1))).toFixed(1)}px)`, filter: `blur(${(10 * (1 - a1)).toFixed(1)}px)` }}>But how did it</span>
        <span style={{ display: "block", font: `900 84px/1.05 ${JK.display}`, opacity: eOut(a2) * (1 - o2), transform: `translateY(${(40 * (1 - eOut(a2))).toFixed(1)}px) scale(${(0.9 + 0.1 * eOut(a2) + 0.03 * prog(t, e.actually + 0.8, e.actually_out)).toFixed(3)})`, filter: `blur(${(10 * (1 - a2)).toFixed(1)}px)` }}>
          <em style={{ fontFamily: JK.serif, fontStyle: "italic", fontWeight: 700, color: RED, paddingRight: 10 }}>actually</em>work?
        </span>
      </div>
    </AbsoluteFill>
  );
};

/* =========================================================================== S02 INDIA, 2008 (shop, then the desk) */
const S02: React.FC = () => {
  const t = useT();
  const e = EV.s02;
  const lt = env(t, e.episode, e.episode + 3.6, 0.5, 0.4), lin = prog(t, e.episode, e.episode + 0.55);
  const q = env(t, e.digits_q, S.s02.end - S.s02.start + 0.2, 0.5, 0.2);
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,.7), rgba(0,0,0,.4) 30%, rgba(0,0,0,0) 50%)", opacity: lt }} />
      <div style={{ position: "absolute", left: 90, top: 110, paddingLeft: 30, opacity: lt, transform: `translateX(${(-40 * (1 - eOut(lin))).toFixed(1)}px)` }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 7, height: "100%", background: RED, transformOrigin: "top", transform: `scaleY(${eOut(prog(t, e.episode, e.episode + 0.4)).toFixed(3)})`, boxShadow: "0 0 18px rgba(227,18,43,.7)" }} />
        <div style={{ font: `500 22px/1 ${JK.mono}`, letterSpacing: ".32em", color: "#ff4a5c" }}>EPISODE 01</div>
        <div style={{ font: `800 58px/1.05 ${JK.display}`, marginTop: 12, color: "#fff", textShadow: "0 4px 20px rgba(0,0,0,.7)", whiteSpace: "nowrap" }}>The ₹10 Scratch Card</div>
        <div style={{ font: `400 27px/1.2 ${JK.inter}`, color: "rgba(255,255,255,.75)", marginTop: 8 }}>16 digits that put money in your phone</div>
      </div>
      <div style={{ position: "absolute", right: 110, top: 300, width: 560, textAlign: "right", font: `italic 700 58px/1.12 ${JK.serif}`, color: "#fff", opacity: q, transform: `translateY(${(20 * (1 - eOut(prog(t, e.digits_q, e.digits_q + 0.5)))).toFixed(1)}px)`, textShadow: "0 4px 24px rgba(0,0,0,.85)" }}>
        But how did <span style={{ color: GOLD }}>16 digits</span> put money in your phone?
      </div>
    </>
  );
};

/* =========================================================================== S03 TITLE CARD */
const S03: React.FC = () => {
  const t = useT();
  const e = EV.s03;
  const D = S.s03.end - S.s03.start;
  const ls = ["How a ₹10", "scratch card", "really worked"];
  return (
    <>
      <AbsoluteFill style={{ background: "rgba(5,1,2,.72)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 55% 60% at 50% 45%, rgba(150,0,18,.55), rgba(40,0,6,.2) 60%, transparent 80%)" }} />
      <div style={{ position: "absolute", left: 0, top: 620, width: W, height: 460, opacity: 0.35, backgroundImage: "linear-gradient(rgba(227,18,43,.6) 2px, transparent 2px), linear-gradient(90deg, rgba(227,18,43,.6) 2px, transparent 2px)",
        backgroundSize: "90px 90px", backgroundPosition: `0 ${(t * 50).toFixed(1)}px`, transform: "perspective(600px) rotateX(62deg)", transformOrigin: "top", WebkitMaskImage: "linear-gradient(to bottom, transparent, #000 40%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 210, textAlign: "center", opacity: 1 - prog(t, D - 0.3, D) }}>
        {ls.map((l, i) => {
          const p = prog(t, e.title + i * 0.25, e.title + i * 0.25 + 0.55);
          return <div key={i} style={{ font: `${i === 2 ? "italic " : ""}700 ${i === 2 ? 96 : 100}px/1.08 ${JK.serif}`, color: "#fff", opacity: eOut(p), filter: `blur(${(12 * (1 - p)).toFixed(1)}px)`,
            transform: `translateY(${(30 * (1 - eOut(p))).toFixed(1)}px)`, textShadow: "0 6px 40px rgba(0,0,0,.8)" }}>
            {i === 0 ? <>How a <span style={{ color: RED }}>₹10</span></> : l}
          </div>;
        })}
        <div style={{ marginTop: 26, font: `500 24px/1 ${JK.mono}`, letterSpacing: ".42em", color: "#ff4a5c", opacity: eOut(prog(t, e.title + 1.1, e.title + 1.6)) }}>THE HIDDEN JOURNEY OF 16 DIGITS</div>
      </div>
    </>
  );
};

/* =========================================================================== S04 STEP 01 · Born in a computer */
const Roll: React.FC<{ t: number; a: number; b: number; final: string; seed: number }> = ({ t, a, b, final, seed }) => {
  const f = Math.floor(t * 30);
  return <>{final.split("").map((ch, i) => (ch === " " ? " " : t >= a + (b - a) * (i / final.length) ? ch : String(Math.floor(hash(f + i, seed) * 10)))).join("")}</>;
};
const S04: React.FC = () => {
  const t = useT();
  const e = EV.s04;
  const D = S.s04.end - S.s04.start;
  return (
    <>
      <HUD label="PIN-GEN" opacity={env(t, 1.5, D + 0.2)} />
      <Glass style={{ left: 1440, right: 60, top: 230, padding: "18px 22px", opacity: env(t, e.gen1 - 0.3, D + 0.2), transform: `translateX(${(1 - pop(t, e.gen1 - 0.3)) * 120}px)` }}>
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <div style={{ font: `700 18px ${JK.mono}`, letterSpacing: ".2em", color: "#ff4a5c" }}>PIN GENERATOR</div>
          <div style={{ font: `500 15px ${JK.mono}`, color: "rgba(255,255,255,.55)" }}>illustrative</div>
        </div>
        {[{ a: e.gen1, b: e.gen1_v - 0.1, pin: "4166 4065 9389 6794", ok: false, seed: 3 }, { a: e.gen2, b: e.gen2_v - 0.1, pin: PIN, ok: true, seed: 9 }].map((r, i) => {
          const verdict = pop(t, r.b + 0.1);
          const strike = !r.ok ? k(t, r.b + 0.35, r.b + 0.6) : 0;
          return (
            <div key={i} style={{ marginTop: 12, display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 6, opacity: k(t, r.a - 0.15, r.a + 0.05) * (r.ok ? 1 : 1 - 0.5 * strike) }}>
              <span style={{ font: `700 28px ${JK.mono}`, whiteSpace: "nowrap", color: r.ok && verdict > 0.5 ? GOLD : "#fff", textDecoration: strike > 0.5 ? "line-through" : "none" }}>
                <Roll t={t} a={r.a} b={r.b} final={r.pin} seed={r.seed} />
              </span>
              <span style={{ opacity: Math.min(1, verdict), transform: `scale(${verdict})`, transformOrigin: "0 50%", display: "inline-block" }}>
                {r.ok ? <Tag color="#9be26b" border="#3ecf8e" size={16}>✓ UNIQUE</Tag> : <Tag color="#ff8a95" size={16}>✕ ALREADY USED</Tag>}
              </span>
            </div>
          );
        })}
        <div style={{ marginTop: 16, paddingTop: 12, borderTop: "2px dashed rgba(255,255,255,.16)", opacity: k(t, e.record, e.record + 0.3),
          display: "grid", gridTemplateColumns: "auto 1fr", columnGap: 16, rowGap: 6, alignItems: "center", font: `600 18px ${JK.mono}`, color: "rgba(255,255,255,.55)" }}>
          <span>SERIAL</span><span style={{ color: "#fff" }}>SR0049217</span>
          <span>VALUE</span><span style={{ color: "#fff" }}>₹10</span>
          <span>STATUS</span><span style={{ transform: `scale(${pop(t, e.record + 0.1)})`, transformOrigin: "0 50%", display: "inline-block" }}><Tag color={GOLD} border={GOLD} size={15}>UNUSED</Tag></span>
        </div>
      </Glass>
    </>
  );
};

/* =========================================================================== S05 STEP 02 · Printed & hidden */
const S05: React.FC = () => {
  const t = useT();
  const e = EV.s05;
  const L = META.s03e?.points ?? {};
  const legend = [["1", "Silver scratch ink", "opaque latex"], ["2", "Clear varnish", "lets the silver peel"], ["3", "Your unique PIN", "printed ink"], ["4", "Card + design", "base paper"]];
  return (
    <>
      <div style={{ position: "absolute", left: 90, top: 300, display: "flex", flexDirection: "column", gap: 16 }}>
        {legend.map(([n, a, b], i) => {
          const v = k(t, e.layers + 0.3 + i * 0.15, e.layers + 0.6 + i * 0.15);
          return <div key={n} style={{ display: "flex", alignItems: "center", gap: 16, opacity: v, transform: `translateX(${(1 - v) * -40}px)` }}>
            <span style={{ width: 40, height: 40, borderRadius: 20, background: GOLD, color: "#1a1206", display: "grid", placeItems: "center", font: `800 22px ${JK.inter}` }}>{n}</span>
            <span style={{ font: `700 30px ${JK.inter}`, color: "#fff", textShadow: "0 3px 16px rgba(0,0,0,.7)" }}>{a} <span style={{ fontWeight: 400, color: "rgba(255,255,255,.65)" }}>· {b}</span></span>
          </div>;
        })}
      </div>
      {["L3", "L2", "L1", "L0"].map((key, i) => {
        const p = L[key];
        if (!p) return null;
        const v = pop(t, e.separate + 0.2 + i * 0.1) * (1 - k(t, e.rejoin - 0.2, e.rejoin + 0.1));
        return <div key={key} style={{ position: "absolute", left: Math.min(W - 80, Math.max(80, p[0])) - 24, top: p[1] - 24, width: 48, height: 48, borderRadius: 24, background: GOLD,
          display: "grid", placeItems: "center", font: `800 24px ${JK.inter}`, color: "#1a1206", opacity: Math.max(0, Math.min(1, v)), transform: `scale(${Math.max(0, v)})`, boxShadow: "0 0 0 8px rgba(255,201,60,.25)" }}>{i + 1}</div>;
      })}
    </>
  );
};

/* =========================================================================== S06 STEP 03 · Switched on in transit */
const S06: React.FC = () => {
  const t = useT();
  const e = EV.s06;
  const D = S.s06.end - S.s06.start;
  const pa = PL("s06")[0];
  const f = frameAt(pa.map, t, pa.count);
  const track = META.s04a?.track ?? {};
  const keys = Object.keys(track).map(Number).sort((a, b) => a - b);
  const kf = keys.length ? keys.reduce((p, c) => (c <= f ? c : p), keys[0]) : 0;
  const nxt = keys.find((x) => x > kf) ?? kf;
  const mix = nxt === kf ? 0 : (f - kf) / (nxt - kf);
  const pos = (name: string) => { const a = track[kf]?.[name], b = track[nxt]?.[name]; return a && b ? [lerp(a[0], b[0], mix), lerp(a[1], b[1], mix)] : null; };
  const labels: [string, string, string, number, number][] = [
    ["op", "OPERATOR", "cards are made here", e.op, e.op + 1.0], ["dist", "DISTRIBUTOR", "buys in bulk", e.dist, e.dist + 1.2],
    ["shop", "CORNER SHOP", "mobile recharge yahan", e.shop, e.shop + 1.2], ["cust", "YOU", "the customer", e.shop + 0.9, 3.4],
  ];
  return (
    <>
      {t < 3.6 && labels.map(([key, a, b, t0, t1]) => {
        const p = pos(key);
        if (!p || t < t0 || t > t1 + 0.3) return null;
        return <div key={key} style={{ position: "absolute", inset: 0, opacity: env(t, t0, t1 + 0.3) }}><Pin x={p[0]} y={p[1]} t0={t0} label={a} sub={b} len={70} accent={RED} /></div>;
      })}
      <Glass style={{ left: W - 820 - 70, width: 820, top: 470, padding: "22px 28px", opacity: env(t, e.inactive - 0.3, D + 0.2), transform: `translateY(${(1 - pop(t, e.inactive - 0.3)) * -50}px)` }}>
        <div style={{ font: `700 19px ${JK.mono}`, letterSpacing: ".2em", color: "#ff4a5c" }}>CARD ACTIVATION · IN SOME SYSTEMS</div>
        <div style={{ marginTop: 16, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          {([["BEFORE THE DISTRIBUTOR BUYS", "INACTIVE", "#ff5a66", e.inactive], ["AFTER", "SWITCHED ON ✓", "#3ecf8e", e.active]] as [string, string, string, number][]).map(([a, b, col, t0], i) => (
            <React.Fragment key={i}>
              {i === 1 && <div style={{ flex: 1, height: 5, margin: "0 18px", background: `linear-gradient(90deg, #ff5a66, #3ecf8e)`, transform: `scaleX(${k(t, e.inactive + 0.4, e.active)})`, transformOrigin: "0 50%" }} />}
              <div style={{ textAlign: "center", opacity: k(t, t0, t0 + 0.25), transform: `scale(${pop(t, t0)})` }}>
                <div style={{ width: 200, height: 90, borderRadius: 12, background: "linear-gradient(100deg,#e2392e 0 32%, #f3efe6 32%)", position: "relative", margin: "0 auto",
                  filter: i === 0 ? "grayscale(.7) brightness(.7)" : "none", boxShadow: i === 1 ? `0 0 0 4px #3ecf8e, 0 0 30px #3ecf8e88` : "none" }}>
                  <span style={{ position: "absolute", left: 14, top: 20, font: `400 50px/1 ${F.bebas}`, color: "#fff" }}>₹10</span>
                  <span style={{ position: "absolute", right: 14, top: 24, fontSize: 38 }}>{i === 0 ? "🔒" : "🔓"}</span>
                </div>
                <div style={{ marginTop: 8, font: `600 15px ${JK.mono}`, color: "rgba(255,255,255,.55)" }}>{a}</div>
                <div style={{ font: `800 24px ${JK.mono}`, color: col }}>{b}</div>
              </div>
            </React.Fragment>
          ))}
        </div>
      </Glass>
    </>
  );
};

/* =========================================================================== S07 STEPS 04-05 · The dial, the check (split) */
const S07: React.FC = () => {
  const t = useT();
  const e = EV.s07;
  const D = S.s07.end - S.s07.start;
  const pn = META.s05b?.points_norm ?? {};
  const P = (key: string, fb: [number, number]) => { const p = pn[key] ?? fb; return [W / 2 + p[0] * W / 2, p[1] * H]; };
  const tw = P("tower", [0.3, 0.45]);
  const checks: [string, string][] = [["PIN exists", "c1"], ["Batch is active", "c2"], ["Never used before", "c3"], ["Not expired", "c4"]];
  return (
    <>
      <HUD label="RECHARGE-SYS" left={W / 2} width={W / 2} opacity={env(t, 0.5, D + 0.2)} />
      <div style={{ position: "absolute", left: W / 2 - 3, top: 0, width: 6, height: H, background: RED, boxShadow: `0 0 30px ${RED}`, transform: `scaleY(${k(t, 0.05, 0.45)})` }} />
      <div style={{ position: "absolute", left: 60, top: 700, opacity: env(t, 1.0, D + 0.2) }}><Tag size={18}>YOUR PHONE</Tag></div>
      <div style={{ position: "absolute", left: W / 2 + 60, top: 700, opacity: env(t, 1.1, D + 0.2) }}><Tag size={18} color="#ff8a95">OPERATOR'S SYSTEM · ILLUSTRATIVE</Tag></div>
      {/* the dialled code */}
      <div style={{ position: "absolute", left: 60, top: 250, opacity: env(t, e.dial, e.call + 0.6), transform: `translateY(${(1 - pop(t, e.dial)) * 30}px)` }}>
        <Tag size={30} color={GOLD} border={GOLD}>*121*PIN#</Tag>
      </div>
      {t > e.request && t < e.db + 1.0 && [0, 0.35].map((o, i) => {
        const r = ((t - e.request + o) % 0.7) / 0.7;
        return <div key={i} style={{ position: "absolute", left: tw[0] - 20 - r * 140, top: tw[1] - 20 - r * 140, width: 40 + r * 280, height: 40 + r * 280, borderRadius: "50%", border: `4px solid rgba(227,18,43,${(1 - r).toFixed(2)})` }} />;
      })}
      <Glass style={{ left: W / 2 + 60, right: 60, top: 250, padding: "16px 22px", opacity: env(t, e.call + 0.1, e.step05 + 0.1), transform: `translateX(${(1 - pop(t, e.call + 0.1)) * 300}px)` }}>
        <div style={{ font: `700 17px ${JK.mono}`, letterSpacing: ".2em", color: "#ff4a5c" }}>USSD REQUEST ➜ OPERATOR</div>
        <div style={{ marginTop: 6, font: `700 26px ${JK.mono}`, color: "#fff" }}>PIN {PIN}</div>
        <div style={{ font: `700 26px ${JK.mono}`, color: "#fff" }}>MOBILE 98XXX XXX10</div>
      </Glass>
      {/* step 05: under a second, four checks */}
      <div style={{ position: "absolute", left: W / 2 + 60, top: 250, opacity: env(t, e.timer, D + 0.2), transform: `scale(${pop(t, e.timer)})`, transformOrigin: "0 50%" }}>
        <Tag size={26} color={GOLD} border={GOLD}>⏱ &lt; 1 SEC</Tag>
      </div>
      <Glass style={{ left: W / 2 + 60, right: 60, top: 330, padding: "16px 24px", opacity: env(t, e.db, D + 0.2), transform: `translateY(${(1 - pop(t, e.db)) * 40}px)` }}>
        <div style={{ font: `700 17px ${JK.mono}`, letterSpacing: ".2em", color: "#ff4a5c" }}>RECHARGE SERVER · {PIN}</div>
        {checks.map(([a, key], i) => {
          const on = pop(t, e[key]);
          return <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 7, font: `700 25px ${JK.inter}`, color: on > 0.5 ? "#fff" : "rgba(255,255,255,.4)" }}>
            <span style={{ width: 32, height: 32, borderRadius: 16, display: "grid", placeItems: "center", background: on > 0.3 ? "#3ecf8e" : "transparent", border: `2px solid ${on > 0.3 ? "#3ecf8e" : "rgba(255,255,255,.3)"}`, color: "#05150c", font: `800 18px ${JK.inter}`, transform: `scale(${0.6 + 0.4 * Math.min(1.2, on)})` }}>{on > 0.5 ? "✓" : ""}</span>{a}
          </div>;
        })}
        <div style={{ marginTop: 12, transform: `scale(${pop(t, e.verified)})`, transformOrigin: "0 50%", opacity: Math.min(1, pop(t, e.verified)) }}><Tag size={18} color="#9be26b" border="#3ecf8e">✓ VERIFIED → CREDIT</Tag></div>
      </Glass>
    </>
  );
};

/* =========================================================================== S08 STEP 06 · Talktime or data? */
const S08: React.FC = () => {
  const t = useT();
  const e = EV.s08;
  const D = S.s08.end - S.s08.start;
  const P = META.s06a?.points ?? {};
  const j0 = P.jar0 ?? [640, 600], j1r = P.jar1 ?? [1190, 600], j1 = [Math.min(W - 220, j1r[0]), j1r[1]];
  const tt = 7.8 * k(t, e.counters, e.counters + 1.8), mb = Math.round(50 * k(t, e.counters + 0.2, e.counters + 2.0));
  const cnt = env(t, e.counters, e.bar + 0.2);
  const bar = k(t, e.bar, e.bar + 0.9, Easing.out(Easing.cubic)), tax = k(t, e.tax, e.tax + 0.6, Easing.out(Easing.cubic));
  return (
    <>
      <div style={{ position: "absolute", left: j0[0], top: Math.max(250, j0[1] - 300), transform: `translateX(-50%) scale(${pop(t, e.counters)})`, textAlign: "center", opacity: cnt }}>
        <div style={{ font: `700 20px ${JK.mono}`, letterSpacing: ".2em", color: GOLD }}>TALKTIME</div>
        <div style={{ font: `400 92px/1 ${F.bebas}`, color: "#fff", textShadow: `0 0 30px rgba(255,201,60,.6), 0 4px 20px rgba(0,0,0,.5)` }}>+₹{tt.toFixed(2)}</div>
      </div>
      <div style={{ position: "absolute", left: j1[0], top: Math.max(250, j1[1] - 300), transform: `translateX(-50%) scale(${pop(t, e.counters + 0.15)})`, textAlign: "center", opacity: cnt }}>
        <div style={{ font: `700 20px ${JK.mono}`, letterSpacing: ".2em", color: "#ff8a95" }}>DATA</div>
        <div style={{ whiteSpace: "nowrap", font: `400 92px/1 ${F.bebas}`, color: "#fff", textShadow: "0 0 30px rgba(227,18,43,.6), 0 4px 20px rgba(0,0,0,.5)" }}>+{mb} MB</div>
      </div>
      <Glass style={{ left: (W - 900) / 2, width: 900, top: 250, padding: "20px 26px", opacity: env(t, e.bar - 0.1, D + 0.2), transform: `translateY(${(1 - pop(t, e.bar - 0.1)) * -40}px)` }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <div style={{ font: `700 30px ${JK.inter}`, color: "#fff" }}>So where did your <span style={{ color: GOLD }}>₹10</span> go?</div>
          <div style={{ font: `500 15px ${JK.mono}`, color: "rgba(255,255,255,.5)" }}>illustrative</div>
        </div>
        <div style={{ marginTop: 16, height: 54, borderRadius: 10, overflow: "hidden", display: "flex", background: "rgba(255,255,255,.08)" }}>
          <div style={{ width: `${78 * bar}%`, background: GOLD, display: "flex", alignItems: "center", paddingLeft: 16, font: `800 22px ${JK.mono}`, color: "#1a1206", whiteSpace: "nowrap", overflow: "hidden" }}>TALKTIME · ₹7.80</div>
          <div style={{ width: `${22 * tax}%`, background: RED, display: "flex", alignItems: "center", justifyContent: "center", font: `800 18px ${JK.mono}`, color: "#fff", whiteSpace: "nowrap", overflow: "hidden" }}>TAX + FEES</div>
        </div>
      </Glass>
    </>
  );
};

/* =========================================================================== S09 STEP 07 · The reply */
const S09: React.FC = () => {
  const t = useT();
  const e = EV.s09;
  const D = S.s09.end - S.s09.start;
  const ws: [string, string][] = [["SCRATCH", "w1"], ["DIAL", "w2"], ["CHECK", "w3"], ["CREDIT", "w4"]];
  return (
    <>
      <div style={{ position: "absolute", left: 0, right: 0, top: 250, display: "flex", justifyContent: "center", gap: 34, opacity: 1 - prog(t, e.success - 0.3, e.success) }}>
        {ws.map(([w, key], i) => {
          const p = pop(t, e[key]);
          const lit = t >= e[key] && (i === 3 || t < e[ws[i + 1][1]]);
          return <span key={w} style={{ font: `400 96px/1 ${F.bebas}`, letterSpacing: ".04em", color: lit ? GOLD : "rgba(255,255,255,.85)", opacity: Math.min(1, p), transform: `scale(${(0.7 + 0.3 * p).toFixed(3)})`,
            textShadow: lit ? "0 0 30px rgba(255,201,60,.7)" : "0 4px 20px rgba(0,0,0,.7)" }}>{w}{i < 3 ? <span style={{ color: RED }}> ·</span> : ""}</span>;
        })}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 160, display: "flex", justifyContent: "center", opacity: env(t, e.success - 0.15, D, 0.15, 0.25), transform: `translateY(${(1 - pop(t, e.success - 0.15)) * -60}px)` }}>
        <Tag size={26} color="#d8ffb0" border="#9be26b">✉ 1 NEW MESSAGE</Tag>
      </div>
      <Burst t0={e.success} cx={W / 2} cy={H * 0.45} />
      <div style={{ position: "absolute", right: 220, top: 260, transform: `rotate(-12deg) scale(${pop(t, e.success + 0.15)})`, opacity: Math.min(1, pop(t, e.success + 0.15)),
        padding: "10px 26px", border: "6px solid #3ecf8e", borderRadius: 14, color: "#3ecf8e", font: `400 86px/1 ${F.bebas}`, letterSpacing: ".06em", background: "rgba(10,30,15,.55)" }}>✓ CREDITED</div>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(214,255,150,.5), transparent 55%)", mixBlendMode: "screen", opacity: k(t, e.success - 0.05, e.success + 0.1) * (1 - k(t, e.success + 0.25, e.success + 1.0)) }} />
    </>
  );
};

/* =========================================================================== S10 THEN & NOW */
const S10: React.FC = () => {
  const t = useT();
  const e = EV.s10;
  const D = S.s10.end - S.s10.start;
  return (
    <>
      <div style={{ position: "absolute", left: 770, top: 130, transform: `translateX(-50%) scale(${pop(t, e.tags)})`, opacity: env(t, e.tags, D + 0.2) }}>
        <Tag size={24} color={GOLD} border={GOLD}>THEN · 2008</Tag>
      </div>
      <div style={{ position: "absolute", left: 1140, top: 70, transform: `translateX(-50%) scale(${pop(t, e.tags - 0.9)})`, opacity: env(t, e.tags - 0.9, D + 0.2) }}>
        <Tag size={24} color="#9fe3c8" border="#3ecf8e">NOW · UPI TAP</Tag>
      </div>
    </>
  );
};

/* =========================================================================== S11 END CARD */
const S11: React.FC = () => {
  const t = useT();
  const b = prog(t, 0.25, 0.75), wv = eIO(prog(t, 0.6, 1.15));
  const q = prog(t, 1.3, 1.8), bt = prog(t, 1.7, 2.2), sh = prog(t, 2.6, 3.3);
  return (
    <AbsoluteFill style={{ background: "#050102", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 160, top: -260, width: 1600, height: 1400, background: "radial-gradient(closest-side, rgba(150,0,18,.85), rgba(80,0,10,.45) 45%, rgba(0,0,0,0) 75%)", opacity: 0.75 + 0.25 * Math.sin(t * 2.2) }} />
      <div style={{ position: "absolute", left: W / 2 - 1000, top: 300 - 1000, width: 2000, height: 2000, opacity: 0.22, transform: `rotate(${(t * 6).toFixed(2)}deg)`,
        background: "repeating-conic-gradient(from 0deg at 50% 50%, rgba(227,18,43,.9) 0deg 3deg, rgba(0,0,0,0) 3deg 16deg)",
        WebkitMaskImage: "radial-gradient(closest-side, #000 10%, transparent 70%)" }} />
      <div style={{ position: "absolute", left: 0, top: 690, width: W, height: 420, opacity: 0.35, backgroundImage: "linear-gradient(rgba(227,18,43,.5) 2px, transparent 2px), linear-gradient(90deg, rgba(227,18,43,.5) 2px, transparent 2px)",
        backgroundSize: "90px 90px", backgroundPosition: `0 ${(t * 60).toFixed(1)}px`, transform: "perspective(600px) rotateX(62deg)", transformOrigin: "top", WebkitMaskImage: "linear-gradient(to bottom, transparent, #000 40%)" }} />
      <div style={{ position: "absolute", left: W / 2 - 95, top: 120, opacity: eOut(b), transform: `scale(${(1.45 - 0.45 * eOut(b)).toFixed(3)})`, filter: `blur(${(18 * (1 - b)).toFixed(1)}px) drop-shadow(0 0 ${(30 + 20 * Math.sin(t * 3)).toFixed(1)}px rgba(227,18,43,.9))` }}><Brain w={190} /></div>
      <Img src={staticFile("brand/wordmark.png")} style={{ position: "absolute", left: W / 2 - 290, top: 360, width: 580, height: 67, objectFit: "contain", clipPath: `inset(0 ${(100 - 100 * wv).toFixed(2)}% 0 0)` }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 458, textAlign: "center", font: `500 24px/1 ${JK.mono}`, letterSpacing: ".28em", color: "rgba(255,255,255,.65)", opacity: eOut(prog(t, 1.0, 1.5)) }}>STORIES BEHIND EVERYDAY THINGS</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", font: `700 50px/1.15 ${JK.display}`, color: "#fff", opacity: eOut(q), transform: `translateY(${(20 * (1 - eOut(q))).toFixed(1)}px)` }}>
        Coin or nail? Tell me below 👇
      </div>
      <div style={{ position: "absolute", left: W / 2 - 330, top: 660, width: 660, height: 96, borderRadius: 48, background: RED, display: "flex", alignItems: "center", justifyContent: "center", gap: 18, overflow: "hidden",
        boxShadow: "0 10px 50px rgba(227,18,43,.55)", opacity: eOut(bt), transform: `scale(${(0.85 + 0.15 * eOut(bt) + 0.02 * Math.sin(t * 4) * bt).toFixed(3)})` }}>
        <b style={{ font: `300 54px/1 ${JK.inter}`, color: "#fff", marginTop: -6 }}>+</b><span style={{ font: `800 34px/1 ${JK.inter}`, letterSpacing: ".1em", color: "#fff", whiteSpace: "nowrap" }}>FOLLOW JUST KNOW IT</span>
        <div style={{ position: "absolute", top: -20, left: lerp(-200, 760, sh), width: 120, height: 140, transform: "skewX(-20deg)", background: "linear-gradient(90deg, transparent, rgba(255,255,255,.55), transparent)" }} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 785, textAlign: "center", font: `400 26px/1 ${JK.inter}`, color: "rgba(255,255,255,.6)", opacity: eOut(prog(t, 2.0, 2.5)) }}>New explainer every week</div>
      <AbsoluteFill style={{ background: "#000", opacity: k(t, DUR - EXP_END - 0.25, DUR - EXP_END) }} />
    </AbsoluteFill>
  );
};

/* =========================================================================== DOC */
export const Doc: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <FontFaces />
    <Scene id="s01" grade={false} plateFilter="none" noWhipIn noWhipOut><S01 /></Scene>
    <Scene id="s02" noWhipIn><S02 /></Scene>
    <Scene id="s03" dir={-1}><S03 /></Scene>
    <Scene id="s04" dir={1} speedFrom="s02a"><S04 /></Scene>
    <Scene id="s05" dir={-1}><S05 /></Scene>
    <Scene id="s06" dir={1} speedFrom="s04a"><S06 /></Scene>
    <Scene id="s07" dir={-1}><S07 /></Scene>
    <Scene id="s08" dir={1}><S08 /></Scene>
    <Scene id="s09" dir={-1} shake={[EV.s09.success]}><S09 /></Scene>
    <Scene id="s10" dir={1} noWhipOut><S10 /></Scene>
    <Sequence from={sec(EXP_END)} durationInFrames={sec(DUR - EXP_END)} name="s11 End card"><S11 /></Sequence>
    <Streaks />
    <Sweep />
    <StepTitle />
    <Grade />
    <Captions />
    <Footer />
    <Bug />
    <Ribbons mid={HOOK_END} />
    <Ribbons mid={EXP_END} />
    <FlashLogo />
    <Audio src={staticFile("audio/mix.wav")} />
  </AbsoluteFill>
);
