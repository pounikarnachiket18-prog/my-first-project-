import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import timeline from "../../timeline.json";
import metaJson from "./meta.json";
import { C, F, FontFaces, Plate, Caption, Chapter, Pill, Pin, Grade, useT, k, env, lerp, frameAt } from "./ui";

const META: any = metaJson;
const FPS = timeline.fps;
const S = Object.fromEntries(timeline.scenes.map((s) => [s.id, s]));
const sec = (x: number) => Math.round(x * FPS);
const PIN = "8413 2097 5562 3108";

/* a scene: its own Sequence with a soft dissolve in; captions in scene-relative time */
const Scene: React.FC<{ id: string; children: React.ReactNode; fadeIn?: number }> = ({ id, children, fadeIn = 0.4 }) => {
  const s = S[id];
  const caps = timeline.captions.filter((c) => c.scene === id);
  return (
    <Sequence from={sec(s.start)} durationInFrames={sec(s.end - s.start + 0.45)} name={`${id} ${s.title}`}>
      <Fade d={fadeIn}>
        {children}
        {caps.map((c, i) => <Caption key={i} text={c.text} start={c.start - s.start} end={c.end - s.start} />)}
      </Fade>
    </Sequence>
  );
};
const Fade: React.FC<{ d: number; children: React.ReactNode }> = ({ d, children }) => {
  const t = useT();
  return <AbsoluteFill style={{ opacity: d ? k(t, 0, d) : 1 }}>{children}</AbsoluteFill>;
};
const At: React.FC<{ from: number; dur: number; children: React.ReactNode; name?: string }> = ({ from, dur, children, name }) => (
  <Sequence from={sec(from)} durationInFrames={sec(dur)} name={name} layout="none">{children}</Sequence>
);
const Glass: React.FC<{ style: React.CSSProperties; children: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: "absolute", borderRadius: 26, background: "rgba(10,12,16,.74)", border: "2px solid rgba(255,255,255,.14)",
    boxShadow: "0 30px 70px rgba(0,0,0,.45)", backdropFilter: "blur(10px)", ...style }}>{children}</div>
);
const hash = (a: number, b: number) => { const h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); };

/* =========================================================================== S01 HOOK */
const S01: React.FC = () => {
  const t = useT();
  // digits revealed by the scratch (scratch runs over s01a frames 15..142 at 24 fps)
  const p = k(t, 14 / 24, 142 / 24, (x) => (x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2));
  const revealed = Math.floor(p * 16.6);
  const digits = PIN.replace(/ /g, "").split("");
  const word = "INDIA · 2000s";
  const typed = word.slice(0, Math.floor(k(t, 0.5, 1.4) * word.length));
  return (
    <>
      <At from={0} dur={7.6}><Plate shot="s01a" count={180} map={[[0, 1], [7.5, 180]]} zoom={[1, 1.03]} /></At>
      <At from={7.5} dur={4.6}><Plate shot="s01b" count={108} map={[[0, 1], [4.05, 108]]} zoom={[1, 1.06]} /></At>
      <div style={{ position: "absolute", left: 70, top: 1380, display: "flex", gap: 16, alignItems: "center", opacity: env(t, 0.4, 3.2),
        font: `600 30px ${F.mono}`, letterSpacing: ".3em", color: "#fff" }}>
        <span style={{ width: 6, height: 44, background: C.amber, display: "block" }} />{typed}
      </div>
      {/* PIN reveal tracker */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, display: "flex", flexDirection: "column", alignItems: "center", opacity: env(t, 1.0, 7.3) }}>
        <div style={{ font: `600 22px ${F.mono}`, letterSpacing: ".3em", color: C.amberSoft }}>
          SCRATCHING · {String(Math.min(16, revealed)).padStart(2, "0")}/16 DIGITS
        </div>
        <div style={{ marginTop: 14, display: "flex", gap: 22 }}>
          {[0, 1, 2, 3].map((g) => (
            <div key={g} style={{ display: "flex", gap: 6 }}>
              {[0, 1, 2, 3].map((d) => {
                const i = g * 4 + d, on = i < revealed;
                return <div key={d} style={{ width: 40, height: 58, borderRadius: 8, display: "grid", placeItems: "center",
                  background: on ? "rgba(245,165,36,.18)" : "rgba(255,255,255,.08)", border: `2px solid ${on ? C.amber : "rgba(255,255,255,.25)"}`,
                  font: `400 46px/1 ${F.bebas}`, color: on ? C.amberSoft : "rgba(255,255,255,.35)", paddingTop: 4 }}>{on ? digits[i] : "•"}</div>;
              })}
            </div>
          ))}
        </div>
      </div>
      {/* the digit becomes light: amber flash into the system world */}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #fff3d6, #f5a524 45%, transparent 75%)", opacity: k(t, 10.9, 11.5) * (1 - k(t, 11.5, 11.9)), mixBlendMode: "screen" }} />
    </>
  );
};

/* =========================================================================== S02 BIRTH OF THE PIN */
const Roll: React.FC<{ t: number; a: number; b: number; final: string; seed: number }> = ({ t, a, b, final, seed }) => {
  const f = Math.floor(t * 30);
  const s = final.split("").map((ch, i) => {
    if (ch === " ") return " ";
    const lock = a + (b - a) * (i / final.length);
    return t >= lock ? ch : String(Math.floor(hash(f + i, seed) * 10));
  }).join("");
  return <>{s}</>;
};
const S02: React.FC = () => {
  const t = useT();
  const pinP = META.s02b?.points?.pin ?? [540, 820];
  return (
    <>
      <At from={0} dur={3.6}><Plate shot="s02a" count={53} map={[[0, 1], [3.5, 53]]} zoom={[1, 1.04]} /></At>
      <At from={3.5} dur={8.7}><Plate shot="s02b" count={60} map={[[0, 1], [4.0, 60], [8.7, 60]]} zoom={[1, 1]} pan={[0, 0, 0, -30]} /></At>
      <Chapter n="01" title="The Birth of the PIN" hindi="PIN ka janm" />
      {/* generator logic: duplicates are rejected, only unique PINs are saved */}
      <Glass style={{ left: 60, right: 60, top: 1060, padding: "26px 30px", opacity: env(t, 5.0, 12.1) }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ font: `700 22px ${F.mono}`, letterSpacing: ".22em", color: C.teal }}>PIN GENERATOR</div>
          <div style={{ font: `600 18px ${F.mono}`, color: C.mute }}>illustrative</div>
        </div>
        {[
          { a: 5.2, b: 6.0, pin: "4166 4065 9389 6794", ok: false, seed: 3 },
          { a: 6.7, b: 7.6, pin: PIN, ok: true, seed: 9 },
        ].map((r, i) => {
          const vis = k(t, r.a - 0.2, r.a + 0.1);
          const verdict = k(t, r.b + 0.1, r.b + 0.4);
          const strike = !r.ok ? k(t, r.b + 0.5, r.b + 0.9) : 0;
          return (
            <div key={i} style={{ marginTop: 16, display: "flex", alignItems: "center", justifyContent: "space-between", opacity: vis * (r.ok ? 1 : 1 - 0.55 * strike) }}>
              <span style={{ font: `700 40px ${F.mono}`, color: r.ok && verdict ? C.amberSoft : "#fff", textDecoration: strike > 0.5 ? "line-through" : "none" }}>
                <Roll t={t} a={r.a} b={r.b} final={r.pin} seed={r.seed} />
              </span>
              <span style={{ opacity: verdict, transform: `scale(${0.8 + 0.2 * verdict})` }}>
                {r.ok ? <Pill bg={C.green}>✓ UNIQUE</Pill> : <Pill bg={C.red} color="#fff">✕ ALREADY USED</Pill>}
              </span>
            </div>
          );
        })}
        <div style={{ marginTop: 22, paddingTop: 18, borderTop: "2px dashed rgba(255,255,255,.18)", opacity: k(t, 8.4, 8.9),
          display: "grid", gridTemplateColumns: "1.1fr 1.6fr .7fr 1fr", gap: 10, alignItems: "center", font: `600 22px ${F.mono}`, color: C.mute }}>
          <span>SERIAL</span><span>PIN</span><span>VALUE</span><span>STATUS</span>
          <span style={{ color: "#fff" }}>SR0049217</span><span style={{ color: "#fff" }}>{PIN}</span><span style={{ color: "#fff" }}>₹10</span>
          <span><Pill bg="rgba(63,193,201,.2)" color={C.teal} style={{ fontSize: 20 }}>UNUSED</Pill></span>
        </div>
      </Glass>
      <div style={{ position: "absolute", left: 0, right: 0, top: Math.max(380, pinP[1] - 330), textAlign: "center", opacity: env(t, 4.2, 6.6) }}>
        <Pill bg="rgba(10,12,16,.75)" color={C.amberSoft} style={{ border: `2px solid ${C.amber}` }}>1,00,00,00,00,00,00,000 POSSIBLE PINs</Pill>
      </div>
    </>
  );
};

/* =========================================================================== S03 PRINTED & HIDDEN */
const S03: React.FC = () => {
  const t = useT();
  const steps = ["DESIGN", "PIN PRINT", "SILVER COAT", "CUT & STACK"];
  const active = t < 3.0 ? 1 : t < 5.6 ? 1 : t < 7.6 ? 2 : t < 9.4 ? 3 : 4;
  const L = META.s03e?.points ?? {};
  const legend = [["4", "Card + design", "base paper"], ["3", "Your unique PIN", "printed ink"], ["2", "Clear varnish", "lets the silver peel"], ["1", "Silver latex coating", "opaque · scratchable"]];
  return (
    <>
      <At from={0} dur={3.1}><Plate shot="s03a" count={45} map={[[0, 1], [3.0, 45]]} zoom={[1, 1.03]} /></At>
      <At from={3.0} dur={2.7}><Plate shot="s03b" count={60} map={[[0, 1], [2.6, 60]]} zoom={[1, 1.03]} /></At>
      <At from={5.6} dur={2.1}><Plate shot="s03c" count={48} map={[[0, 1], [2.0, 48]]} zoom={[1, 1.03]} /></At>
      <At from={7.6} dur={1.9}><Plate shot="s03d" count={30} map={[[0, 1], [1.8, 30]]} zoom={[1, 1.03]} /></At>
      <At from={9.4} dur={3.9}><Plate shot="s03e" count={45} map={[[0, 1], [3.45, 45]]} zoom={[1, 1]} /></At>
      <Chapter n="02" title="Printed & Hidden" hindi="Print hua, phir chhupa" />
      {/* process tracker */}
      <div style={{ position: "absolute", left: 64, right: 64, top: 330, display: "flex", gap: 10, opacity: env(t, 1.0, 9.3) }}>
        {steps.map((s, i) => {
          const on = i + 1 <= active, cur = i + 1 === active;
          return (
            <div key={s} style={{ flex: 1 }}>
              <div style={{ height: 6, borderRadius: 3, background: on ? C.amber : "rgba(255,255,255,.22)" }} />
              <div style={{ marginTop: 10, font: `700 19px ${F.mono}`, letterSpacing: ".08em", color: cur ? "#fff" : on ? C.amberSoft : "rgba(255,255,255,.5)" }}>
                {String(i + 1).padStart(2, "0")} {s}
              </div>
            </div>
          );
        })}
      </div>
      {/* exploded-view legend + numbered badges on the real 3D layers */}
      <Sequence from={sec(9.4)} layout="none">
        <LayerCallouts L={L} legend={legend} />
      </Sequence>
    </>
  );
};
const LayerCallouts: React.FC<{ L: any; legend: string[][] }> = ({ L, legend }) => {
  const t = useT();
  return (
    <>
      <div style={{ position: "absolute", left: 64, top: 340, display: "flex", flexDirection: "column", gap: 12 }}>
        {legend.slice().reverse().map(([n, a, b], i) => (
          <div key={n} style={{ display: "flex", alignItems: "center", gap: 18, opacity: k(t, 0.9 + i * 0.25, 1.3 + i * 0.25), transform: `translateX(${(1 - k(t, 0.9 + i * 0.25, 1.3 + i * 0.25)) * -30}px)` }}>
            <span style={{ width: 46, height: 46, borderRadius: 23, background: C.amber, color: C.ink, display: "grid", placeItems: "center", font: `800 24px ${F.ui}` }}>{n}</span>
            <span style={{ font: `700 32px ${F.ui}`, color: "#fff", textShadow: "0 3px 16px rgba(0,0,0,.6)" }}>{a} <span style={{ fontWeight: 400, color: C.mute }}>· {b}</span></span>
          </div>
        ))}
      </div>
      {["L3", "L2", "L1", "L0"].map((key, i) => {
        const p = L[key];
        if (!p) return null;
        const a = k(t, 1.0 + i * 0.25, 1.4 + i * 0.25) * (1 - k(t, 2.0, 2.4)) ;
        return <div key={key} style={{ position: "absolute", left: Math.min(1000, Math.max(80, p[0])) - 26, top: p[1] - 26, width: 52, height: 52, borderRadius: 26, background: C.amber,
          display: "grid", placeItems: "center", font: `800 26px ${F.ui}`, color: C.ink, opacity: a, transform: `scale(${0.6 + 0.4 * a})`, boxShadow: "0 0 0 8px rgba(245,165,36,.25)" }}>{4 - i}</div>;
      })}
    </>
  );
};

/* =========================================================================== S04 THE JOURNEY */
const S04: React.FC = () => {
  const t = useT();
  const map04: [number, number][] = [[0, 1], [8.2, 105]];
  const f = frameAt(map04, t, 105);
  const track = META.s04a?.track ?? {};
  const keys = Object.keys(track).map(Number).sort((a, b) => a - b);
  const kf = keys.length ? keys.reduce((p, c) => (c <= f ? c : p), keys[0]) : 0;
  const nxt = keys.find((x) => x > kf) ?? kf;
  const mix = nxt === kf ? 0 : (f - kf) / (nxt - kf);
  const pos = (name: string) => {
    const a = track[kf]?.[name], b = track[nxt]?.[name];
    return a && b ? [lerp(a[0], b[0], mix), lerp(a[1], b[1], mix)] : null;
  };
  const labels: [string, string, string, number, number][] = [
    ["op", "TELECOM OPERATOR", "cards are made here", 0.4, 2.8],
    ["dist", "DISTRIBUTOR", "buys in bulk", 2.4, 4.9],
    ["shop", "CORNER SHOP", "mobile recharge yahan", 4.7, 7.1],
    ["cust", "CUSTOMER", "that's you", 6.7, 8.3],
  ];
  return (
    <>
      <At from={0} dur={8.3}><Plate shot="s04a" count={105} map={map04} zoom={[1, 1]} /></At>
      <At from={8.2} dur={5.9}><Plate shot="s04b" count={60} map={[[0, 1], [3.5, 60], [5.9, 60]]} zoom={[1, 1.06]} /></At>
      <Chapter n="03" title="The Journey" hindi="Company se dukaan tak" />
      {t < 8.3 && labels.map(([key, a, b, t0, t1]) => {
        const p = pos(key);
        if (!p || t < t0 || t > t1 + 0.3) return null;
        return <div key={key} style={{ opacity: env(t, t0, t1 + 0.3) }}><Pin x={p[0]} y={p[1]} t0={t0} label={a} sub={b} len={70} /></div>;
      })}
      {/* activation explainer — explicitly "in some systems" */}
      <Glass style={{ left: 60, right: 60, top: 330, padding: "26px 30px", opacity: env(t, 9.4, 14.0) }}>
        <div style={{ font: `700 21px ${F.mono}`, letterSpacing: ".2em", color: C.teal }}>CARD ACTIVATION · IN SOME SYSTEMS</div>
        <div style={{ marginTop: 18, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          {[["BEFORE SALE", "INACTIVE", C.red, 9.8], ["AFTER SALE", "ACTIVE ✓", C.green, 11.0]].map(([a, b, col, t0], i) => (
            <React.Fragment key={i}>
              {i === 1 && <div style={{ flex: 1, height: 4, margin: "0 18px", background: `linear-gradient(90deg, ${C.red}, ${C.green})`, transform: `scaleX(${k(t, 10.4, 11.0)})`, transformOrigin: "0 50%" }} />}
              <div style={{ textAlign: "center", opacity: k(t, t0 as number, (t0 as number) + 0.4) }}>
                <div style={{ width: 210, height: 94, borderRadius: 12, background: "linear-gradient(100deg,#e2392e 0 32%, #f3efe6 32%)", position: "relative",
                  filter: i === 0 ? "grayscale(.7) brightness(.75)" : "none", boxShadow: i === 1 ? `0 0 0 4px ${C.green}, 0 0 30px ${C.green}88` : "none" }}>
                  <span style={{ position: "absolute", left: 14, top: 22, font: `400 50px/1 ${F.bebas}`, color: "#fff" }}>₹10</span>
                  <span style={{ position: "absolute", right: 14, top: 26, fontSize: 40 }}>{i === 0 ? "🔒" : "🔓"}</span>
                </div>
                <div style={{ marginTop: 10, font: `600 18px ${F.mono}`, color: C.mute }}>{a as string}</div>
                <div style={{ font: `800 26px ${F.mono}`, color: col as string }}>{b as string}</div>
              </div>
            </React.Fragment>
          ))}
        </div>
        <div style={{ marginTop: 16, font: `600 21px ${F.ui}`, color: C.mute }}>Without valid activation, a stolen card was useless. Procedures varied by operator.</div>
      </Glass>
    </>
  );
};

/* =========================================================================== S05 THE RECHARGE (split) */
const S05: React.FC = () => {
  const t = useT();
  const press0 = 2.1;                                   // dialling starts (scene seconds)
  const call = press0 + ((META.s05a?.call ?? 128) - 1) / 24;
  const b0 = call - 11 / 15;                            // request packet leaves right after "call"
  const bMap: [number, number][] = [[0, 1], [b0, 1], [b0 + 69 / 15, 70], [Math.min(12.9, b0 + 69 / 15 + 2.0), 120]];
  const pn = META.s05b?.points_norm ?? {};
  const P = (key: string, fb: [number, number]) => { const p = pn[key] ?? fb; return [p[0] * 1080, 960 + p[1] * 960]; };
  const dbT = b0 + (58 - 12) / 15 + 11 / 15;
  const okT = bMap[2][0] + 1.0;
  return (
    <>
      <Plate shot="s05a" count={144} map={[[0, 1], [press0, 1], [press0 + 143 / 24, 144]]} zoom={[1, 1.03]} height={960} />
      <Plate shot="s05b" count={120} map={bMap} zoom={[1, 1.02]} top={960} height={960} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 958, height: 4, background: C.amber, boxShadow: `0 0 24px ${C.amber}` }} />
      <div style={{ position: "absolute", left: 64, top: 890, opacity: env(t, 0.6, 13.2) }}><Pill bg="rgba(10,12,16,.78)" color="#fff">TUMHARA PHONE</Pill></div>
      <div style={{ position: "absolute", left: 64, top: 985, opacity: env(t, 0.9, 13.2) }}><Pill bg="rgba(10,12,16,.78)" color={C.teal}>OPERATOR KA SYSTEM · ILLUSTRATIVE</Pill></div>
      <Chapter n="04" title="The Recharge" hindi="Number dial karo" />
      {/* what is being sent */}
      <Glass style={{ left: 60, right: 60, top: 600, padding: "18px 24px", opacity: env(t, call + 0.1, dbT + 0.2) }}>
        <div style={{ font: `700 19px ${F.mono}`, letterSpacing: ".2em", color: C.amberSoft }}>REQUEST · USSD</div>
        <div style={{ marginTop: 8, font: `700 28px ${F.mono}`, color: "#fff" }}>PIN {PIN}</div>
        <div style={{ font: `700 28px ${F.mono}`, color: "#fff" }}>MOBILE 98XXX XXX10</div>
      </Glass>
      {/* verification */}
      <Glass style={{ left: 60, right: 60, top: 560, padding: "20px 26px", opacity: env(t, dbT, 13.2) }}>
        <div style={{ font: `700 19px ${F.mono}`, letterSpacing: ".2em", color: C.teal }}>RECHARGE SERVER · CHECKING</div>
        {[["PIN exists in database", 0.3], ["Batch is active", 0.7], ["Never used before", 1.1], ["Mobile number valid", 1.5]].map(([a, d], i) => {
          const on = k(t, dbT + (d as number), dbT + (d as number) + 0.25);
          return <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 8, font: `700 28px ${F.ui}`, color: on ? "#fff" : "rgba(255,255,255,.4)" }}>
            <span style={{ width: 34, height: 34, borderRadius: 17, display: "grid", placeItems: "center", background: on ? C.green : "transparent", border: `2px solid ${on ? C.green : "rgba(255,255,255,.3)"}`, color: C.ink, font: `800 20px ${F.ui}`, transform: `scale(${0.7 + 0.3 * on})` }}>{on > 0.5 ? "✓" : ""}</span>{a as string}
          </div>;
        })}
        <div style={{ marginTop: 12, opacity: k(t, okT, okT + 0.3) }}><Pill bg={C.green}>✓ VERIFIED → CREDIT ₹ / MB</Pill></div>
      </Glass>
      {[["phone", "PHONE", [0.12, 0.45]], ["tower", "CELL TOWER", [0.3, 0.3]], ["gw", "OPERATOR GATEWAY", [0.5, 0.5]], ["srv", "RECHARGE SERVER", [0.68, 0.3]], ["db", "PIN DATABASE", [0.86, 0.45]]].map(([key, lb, fb], i) => {
        const [x, y] = P(key as string, fb as [number, number]);
        return <div key={key as string} style={{ position: "absolute", left: Math.max(90, Math.min(990, x)), top: y + (i % 2 ? -70 : 52), transform: "translateX(-50%)", opacity: env(t, 1.4 + i * 0.15, 13.2),
          padding: "6px 12px", borderRadius: 10, background: "rgba(10,12,16,.72)", font: `400 30px/1 ${F.bebas}`, letterSpacing: ".05em", color: "#fff", whiteSpace: "nowrap" }}>{lb as string}</div>;
      })}
    </>
  );
};

/* =========================================================================== S06 TALKTIME & DATA */
const S06: React.FC = () => {
  const t = useT();
  const sMap: [number, number][] = [[0, 1], [3.8, 25], [3.8 + 47 / 24, 72]];
  const succ = 6.5 + 3.8;
  const P = META.s06a?.points ?? {};
  const j0 = P.jar0 ?? [300, 900], j1 = P.jar1 ?? [780, 900];
  const tt = 7.8 * k(t, 1.5, 4.5), mb = Math.round(50 * k(t, 1.8, 4.8));
  return (
    <>
      <At from={0} dur={6.6}><Plate shot="s06a" count={75} map={[[0, 1], [5.2, 75], [6.6, 75]]} zoom={[1, 1.06]} /></At>
      <At from={6.5} dur={5.7}><Plate shot="s06b" count={72} map={sMap} zoom={[1, 1.08]} /></At>
      <Chapter n="05" title="Talktime & Data" hindi="Balance credit" />
      {t < 6.6 && (
        <>
          <div style={{ position: "absolute", left: j0[0], top: j0[1] - 300, transform: "translateX(-50%)", textAlign: "center", opacity: env(t, 1.2, 6.6) }}>
            <div style={{ font: `700 20px ${F.mono}`, letterSpacing: ".2em", color: C.amberSoft }}>TALKTIME</div>
            <div style={{ font: `400 84px/1 ${F.bebas}`, color: "#fff", textShadow: "0 4px 20px rgba(0,0,0,.5)" }}>+₹{tt.toFixed(2)}</div>
          </div>
          <div style={{ position: "absolute", left: j1[0], top: j1[1] - 300, transform: "translateX(-50%)", textAlign: "center", opacity: env(t, 1.6, 6.6) }}>
            <div style={{ font: `700 20px ${F.mono}`, letterSpacing: ".2em", color: "#8fd3ff" }}>DATA</div>
            <div style={{ font: `400 84px/1 ${F.bebas}`, color: "#fff", textShadow: "0 4px 20px rgba(0,0,0,.5)" }}>+{mb} MB</div>
          </div>
        </>
      )}
      {/* success bloom */}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(214,255,150,.55), transparent 55%)", mixBlendMode: "screen", opacity: k(t, succ - 0.05, succ + 0.15) * (1 - k(t, succ + 0.3, succ + 1.4)) }} />
    </>
  );
};

/* =========================================================================== S07 THEN & NOW */
const S07: React.FC = () => {
  const t = useT();
  const { durationInFrames, fps } = useVideoConfig();
  const D = durationInFrames / fps - 0.45;
  const end0 = D - 3.6;
  return (
    <>
      <Plate shot="s07a" count={90} map={[[0, 1], [7.0, 90]]} zoom={[1, 1.08]} />
      <Chapter n="06" title="Then & Now" hindi="Tab aur ab" />
      <div style={{ position: "absolute", left: 300, top: 560, transform: "translateX(-50%)", opacity: env(t, 7.2, end0) }}>
        <Pill bg="rgba(10,12,16,.75)" color={C.amberSoft} style={{ border: `2px solid ${C.amber}`, fontSize: 28 }}>THEN · 2008</Pill>
      </div>
      <div style={{ position: "absolute", left: 760, top: 520, transform: "translateX(-50%)", opacity: env(t, 7.6, end0) }}>
        <Pill bg="rgba(10,12,16,.75)" color="#9fe3c8" style={{ border: "2px solid #3ecf8e", fontSize: 28 }}>NOW · UPI</Pill>
      </div>
      {/* end card */}
      <AbsoluteFill style={{ background: "rgba(6,6,8,.72)", opacity: k(t, end0, end0 + 0.8) }} />
      <div style={{ position: "absolute", left: 60, right: 60, top: 760, textAlign: "center" }}>
        <div style={{ font: `900 84px/1.05 ${F.serif}`, color: "#fff", opacity: k(t, end0 + 0.4, end0 + 1.2), transform: `translateY(${(1 - k(t, end0 + 0.4, end0 + 1.2)) * 24}px)` }}>Technology changed.</div>
        <div style={{ marginTop: 26, font: `italic 400 76px/1.1 ${F.serif}`, color: C.amberSoft, opacity: k(t, end0 + 1.3, end0 + 2.1), transform: `translateY(${(1 - k(t, end0 + 1.3, end0 + 2.1)) * 24}px)` }}>But some memories remain.</div>
        <div style={{ marginTop: 60, font: `600 28px ${F.mono}`, letterSpacing: ".18em", color: "rgba(255,255,255,.55)", opacity: k(t, end0 + 2.2, end0 + 2.8) }}>@NACHIIIIIIIKET</div>
      </div>
      <AbsoluteFill style={{ background: "#000", opacity: k(t, D - 0.5, D) }} />
    </>
  );
};

/* =========================================================================== DOC */
export const Doc: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <FontFaces />
    <Scene id="s01" fadeIn={0}><S01 /></Scene>
    <Scene id="s02" fadeIn={0.25}><S02 /></Scene>
    <Scene id="s03"><S03 /></Scene>
    <Scene id="s04"><S04 /></Scene>
    <Scene id="s05"><S05 /></Scene>
    <Scene id="s06"><S06 /></Scene>
    <Scene id="s07"><S07 /></Scene>
    <Grade />
    <Audio src={staticFile("audio/mix.wav")} />
  </AbsoluteFill>
);
