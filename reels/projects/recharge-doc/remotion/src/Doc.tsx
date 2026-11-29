import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, Easing } from "remotion";
import timeline from "../../timeline.json";
import metaJson from "./meta.json";
import {
  C, F, FontFaces, Pill, Pin, Grade, useT, k, env, lerp, frameAt,
  CamPlate, camAt, SpeedLines, ChapterSlam, KCaption, HUD, shakeAt, Burst,
} from "./ui";

/* ===================================================================================
   70-second cut. Everything is timed from ../../timeline.json (scenes, narration,
   plates with speed ramps, 2D camera moves, events) so picture and sound stay in sync.
   =================================================================================== */
const META: any = metaJson;
const TL: any = timeline;
const FPS = TL.fps;
const sec = (x: number) => Math.round(x * FPS);
const S: Record<string, any> = Object.fromEntries(TL.scenes.map((s: any) => [s.id, s]));
const EV: Record<string, any> = TL.events;
const PL = (sid: string) => TL.plates.filter((p: any) => p.scene === sid);
const PIN = "8413 2097 5562 3108";
const XF = 0.3; // whip transition overlap (s)
const hash = (a: number, b: number) => { const h = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return h - Math.floor(h); };
const pop = (t: number, a: number) => k(t, a, a + 0.3, Easing.out(Easing.back(2)));

/* ------------------------------------------------------------ scene shell: whip in/out + plates + captions */
const Scene: React.FC<{ id: string; dir?: number; shake?: number[]; children?: React.ReactNode; speedFrom?: string }> = ({ id, dir = 1, shake = [], children, speedFrom }) => {
  const s = S[id];
  const dur = s.end - s.start;
  const caps = TL.captions.filter((c: any) => c.scene === id);
  const last = id === "s07";
  return (
    <Sequence from={sec(s.start)} durationInFrames={sec(dur + (last ? 0 : XF))} name={`${id} ${s.title}`}>
      <Whip dur={dur} dir={dir} first={id === "s01"} last={last} shake={shake}>
        {PL(id).map((p: any, i: number) => (
          <Sequence key={i} from={sec(p.at)} durationInFrames={sec(p.dur + 0.1)} layout="none">
            <CamPlate shot={p.shot} count={p.count} map={p.map} cam={p.cam} half={p.half} />
          </Sequence>
        ))}
        {speedFrom ? <PlateSpeed id={id} shot={speedFrom} /> : null}
        {children}
      </Whip>
      {caps.map((c: any, i: number) => <KCaption key={i} text={c.text} start={c.start - s.start} end={c.end - s.start} />)}
    </Sequence>
  );
};

const Whip: React.FC<{ dur: number; dir: number; first?: boolean; last?: boolean; shake: number[]; children: React.ReactNode }> = ({ dur, dir, first, last, shake, children }) => {
  const t = useT();
  const inn = first ? 1 : k(t, 0, XF, Easing.out(Easing.cubic));
  const out = last ? 0 : k(t, dur, dur + XF, Easing.in(Easing.cubic));
  const x = (1 - inn) * 760 * dir - out * 760 * dir;
  const blur = (1 - inn) * 26 + out * 26;
  const sc = 1 + (1 - inn) * 0.08 + out * 0.08;
  return (
    <AbsoluteFill style={{ transform: `translateX(${x.toFixed(1)}px) scale(${sc.toFixed(4)}) ${shakeAt(t, shake)}`, filter: blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : undefined, overflow: "hidden", background: "#000" }}>
      {children}
    </AbsoluteFill>
  );
};

/* speed lines driven by a plate's 2D camera speed */
const PlateSpeed: React.FC<{ id: string; shot: string }> = ({ id, shot }) => {
  const t = useT();
  const p = PL(id).find((q: any) => q.shot === shot);
  const c = p ? camAt(p.cam, t - p.at) : { speed: 0 };
  const on = p && t >= p.at && t <= p.at + p.dur;
  return <SpeedLines amount={on ? Math.min(1, c.speed / 10) : 0} />;
};

/* light streak across the frame at every scene change */
const Streaks: React.FC = () => {
  const t = useT();
  return (
    <>
      {TL.scenes.slice(1).map((s: any, i: number) => {
        const u = (t - s.start + 0.05) / 0.36;
        if (u < 0 || u > 1) return null;
        const x = lerp(-700, 1300, u);
        return <div key={i} style={{ position: "absolute", left: x, top: -100, width: 420, height: 2120, transform: "skewX(-14deg)",
          background: "linear-gradient(90deg, transparent, rgba(255,214,150,.45), rgba(255,255,255,.75), rgba(255,214,150,.45), transparent)", mixBlendMode: "screen" }} />;
      })}
    </>
  );
};

const Glass: React.FC<{ style: React.CSSProperties; children: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: "absolute", borderRadius: 26, background: "rgba(10,12,16,.8)", border: "2px solid rgba(255,255,255,.14)",
    boxShadow: "0 30px 70px rgba(0,0,0,.5)", ...style }}>{children}</div>
);

/* =========================================================================== S01 HOOK */
const S01: React.FC = () => {
  const t = useT();
  const e = EV.s01;
  const p1 = PL("s01")[0];
  const n = frameAt(p1.map, t, p1.count);
  const q = Math.min(1, Math.max(0, (n - 15) / 127));
  const prog = q < 0.5 ? 2 * q * q : 1 - (-2 * q + 2) ** 2 / 2;
  const revealed = t < e.lift ? Math.floor(prog * 16.6) : 16;
  const digits = PIN.replace(/ /g, "").split("");
  const word = "INDIA · 2000s";
  return (
    <>
      <div style={{ position: "absolute", left: 64, top: 1330, display: "flex", gap: 16, alignItems: "center", opacity: env(t, 0.2, 2.5), font: `700 30px ${F.mono}`, letterSpacing: ".3em", color: "#fff" }}>
        <span style={{ width: 6, height: 44, background: C.amber, display: "block" }} />{word.slice(0, Math.floor(k(t, 0.25, 1.0) * word.length))}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, display: "flex", flexDirection: "column", alignItems: "center", opacity: env(t, 0.5, 5.2), transform: `scale(${0.9 + 0.1 * pop(t, 0.5)})` }}>
        <div style={{ font: `700 22px ${F.mono}`, letterSpacing: ".3em", color: C.amberSoft }}>SCRATCHING · {String(Math.min(16, revealed)).padStart(2, "0")}/16</div>
        <div style={{ marginTop: 14, display: "flex", gap: 20 }}>
          {[0, 1, 2, 3].map((g) => (
            <div key={g} style={{ display: "flex", gap: 6 }}>
              {[0, 1, 2, 3].map((d) => {
                const i = g * 4 + d, on = i < revealed;
                return <div key={d} style={{ width: 42, height: 60, borderRadius: 8, display: "grid", placeItems: "center",
                  background: on ? "rgba(245,165,36,.22)" : "rgba(255,255,255,.08)", border: `2px solid ${on ? C.amber : "rgba(255,255,255,.25)"}`,
                  boxShadow: on ? `0 0 16px ${C.amber}88` : "none", font: `400 48px/1 ${F.bebas}`, color: on ? C.amberSoft : "rgba(255,255,255,.35)", paddingTop: 4 }}>{on ? digits[i] : "•"}</div>;
              })}
            </div>
          ))}
        </div>
      </div>
      <Burst t0={e.burst} cx={540} cy={900} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #fff6dc, #f5a524 45%, transparent 75%)", mixBlendMode: "screen",
        opacity: k(t, e.flash - 0.25, e.flash) * (1 - k(t, e.flash + 0.1, e.flash + 0.45)) + 0.5 * k(t, e.burst, e.burst + 0.08) * (1 - k(t, e.burst + 0.08, e.burst + 0.5)) }} />
    </>
  );
};

/* =========================================================================== S02 BIRTH OF THE PIN */
const Roll: React.FC<{ t: number; a: number; b: number; final: string; seed: number }> = ({ t, a, b, final, seed }) => {
  const f = Math.floor(t * 30);
  return <>{final.split("").map((ch, i) => (ch === " " ? " " : t >= a + (b - a) * (i / final.length) ? ch : String(Math.floor(hash(f + i, seed) * 10)))).join("")}</>;
};
const S02: React.FC = () => {
  const t = useT();
  const e = EV.s02;
  const cnt = Math.round(k(t, e.pin_lock, e.pin_lock + 1.1) * 1e7) * 1e9;
  return (
    <>
      <HUD label="PIN-GEN" opacity={env(t, 2.1, 9.2)} />
      <ChapterSlam n="01" title="The Birth of the PIN" sub="PIN ka janm" t0={0.25} out={2.1} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 330, textAlign: "center", opacity: env(t, e.pin_lock, 5.0), transform: `scale(${pop(t, e.pin_lock)})` }}>
        <Pill bg="rgba(10,12,16,.8)" color={C.amberSoft} style={{ border: `2px solid ${C.amber}`, fontSize: 26 }}>
          {cnt.toLocaleString("en-IN")} POSSIBLE PINs
        </Pill>
      </div>
      <Glass style={{ left: 60, right: 60, top: 1110, padding: "22px 28px", opacity: env(t, e.gen1 - 0.3, 9.2), transform: `translateY(${(1 - pop(t, e.gen1 - 0.3)) * 60}px)` }}>
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <div style={{ font: `700 22px ${F.mono}`, letterSpacing: ".22em", color: C.teal }}>PIN GENERATOR</div>
          <div style={{ font: `600 18px ${F.mono}`, color: C.mute }}>illustrative</div>
        </div>
        {[{ a: e.gen1, b: e.gen1_v - 0.1, pin: "4166 4065 9389 6794", ok: false, seed: 3 }, { a: e.gen2, b: e.gen2_v - 0.1, pin: PIN, ok: true, seed: 9 }].map((r, i) => {
          const verdict = pop(t, r.b + 0.1);
          const strike = !r.ok ? k(t, r.b + 0.45, r.b + 0.8) : 0;
          return (
            <div key={i} style={{ marginTop: 14, display: "flex", alignItems: "center", justifyContent: "space-between", opacity: k(t, r.a - 0.15, r.a + 0.05) * (r.ok ? 1 : 1 - 0.5 * strike) }}>
              <span style={{ font: `700 40px ${F.mono}`, color: r.ok && verdict > 0.5 ? C.amberSoft : "#fff", textDecoration: strike > 0.5 ? "line-through" : "none" }}>
                <Roll t={t} a={r.a} b={r.b} final={r.pin} seed={r.seed} />
              </span>
              <span style={{ opacity: Math.min(1, verdict), transform: `scale(${verdict})`, display: "inline-block" }}>
                {r.ok ? <Pill bg={C.green}>✓ UNIQUE</Pill> : <Pill bg={C.red} color="#fff">✕ ALREADY USED</Pill>}
              </span>
            </div>
          );
        })}
        <div style={{ marginTop: 18, paddingTop: 14, borderTop: "2px dashed rgba(255,255,255,.18)", opacity: k(t, e.record, e.record + 0.3),
          display: "grid", gridTemplateColumns: "1.1fr 1.6fr .7fr 1fr", gap: 10, alignItems: "center", font: `600 22px ${F.mono}`, color: C.mute }}>
          <span>SERIAL</span><span>PIN</span><span>VALUE</span><span>STATUS</span>
          <span style={{ color: "#fff" }}>SR0049217</span><span style={{ color: "#fff" }}>{PIN}</span><span style={{ color: "#fff" }}>₹10</span>
          <span style={{ transform: `scale(${pop(t, e.record + 0.2)})`, display: "inline-block" }}><Pill bg="rgba(63,193,201,.22)" color={C.teal} style={{ fontSize: 20 }}>UNUSED</Pill></span>
        </div>
      </Glass>
    </>
  );
};

/* =========================================================================== S03 PRINTED & HIDDEN */
const S03: React.FC = () => {
  const t = useT();
  const e = EV.s03;
  const steps = ["DESIGN", "PIN PRINT", "SILVER COAT", "CUT & STACK"];
  const active = t < e.cut1 ? 1 : t < e.cut2 ? 2 : t < e.cut3 ? 3 : 4;
  const L = META.s03e?.points ?? {};
  const legend = [["1", "Silver latex coating", "scratchable"], ["2", "Clear varnish", "lets silver peel"], ["3", "Your unique PIN", "printed ink"], ["4", "Card + design", "base paper"]];
  return (
    <>
      <ChapterSlam n="02" title="Printed & Hidden" sub="Print hua, phir chhupa" t0={0.15} out={1.5} />
      <div style={{ position: "absolute", left: 60, right: 60, top: 120, display: "flex", gap: 10, opacity: env(t, 1.75, e.layers) }}>
        {steps.map((s, i) => {
          const on = i + 1 <= active, cur = i + 1 === active;
          return (
            <div key={s} style={{ flex: 1 }}>
              <div style={{ height: 8, borderRadius: 4, background: on ? C.amber : "rgba(255,255,255,.22)", boxShadow: cur ? `0 0 16px ${C.amber}` : "none" }} />
              <div style={{ marginTop: 10, font: `800 20px ${F.mono}`, letterSpacing: ".06em", color: cur ? "#fff" : on ? C.amberSoft : "rgba(255,255,255,.5)", transform: `scale(${cur ? 1.06 : 1})`, transformOrigin: "0 50%" }}>
                {String(i + 1).padStart(2, "0")} {s}
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 64, top: 140, display: "flex", flexDirection: "column", gap: 12 }}>
        {legend.map(([n, a, b], i) => {
          const v = k(t, e.layers + 0.5 + i * 0.16, e.layers + 0.8 + i * 0.16);
          return <div key={n} style={{ display: "flex", alignItems: "center", gap: 16, opacity: v * env(t, e.layers, 10.3), transform: `translateX(${(1 - v) * -40}px)` }}>
            <span style={{ width: 44, height: 44, borderRadius: 22, background: C.amber, color: C.ink, display: "grid", placeItems: "center", font: `800 24px ${F.ui}` }}>{n}</span>
            <span style={{ font: `700 32px ${F.ui}`, color: "#fff", textShadow: "0 3px 16px rgba(0,0,0,.6)" }}>{a} <span style={{ fontWeight: 400, color: C.mute }}>· {b}</span></span>
          </div>;
        })}
      </div>
      {["L3", "L2", "L1", "L0"].map((key, i) => {
        const p = L[key];
        if (!p) return null;
        const v = pop(t, e.separate + 0.3 + i * 0.12) * (1 - k(t, e.rejoin - 0.2, e.rejoin + 0.1));
        return <div key={key} style={{ position: "absolute", left: Math.min(1000, Math.max(80, p[0])) - 26, top: p[1] - 26, width: 52, height: 52, borderRadius: 26, background: C.amber,
          display: "grid", placeItems: "center", font: `800 26px ${F.ui}`, color: C.ink, opacity: Math.max(0, Math.min(1, v)), transform: `scale(${Math.max(0, v)})`, boxShadow: "0 0 0 8px rgba(245,165,36,.25)" }}>{i + 1}</div>;
      })}
    </>
  );
};

/* =========================================================================== S04 THE JOURNEY */
const S04: React.FC = () => {
  const t = useT();
  const e = EV.s04;
  const pa = PL("s04")[0];
  const f = frameAt(pa.map, t, pa.count);
  const track = META.s04a?.track ?? {};
  const keys = Object.keys(track).map(Number).sort((a, b) => a - b);
  const kf = keys.length ? keys.reduce((p, c) => (c <= f ? c : p), keys[0]) : 0;
  const nxt = keys.find((x) => x > kf) ?? kf;
  const mix = nxt === kf ? 0 : (f - kf) / (nxt - kf);
  const pos = (name: string) => { const a = track[kf]?.[name], b = track[nxt]?.[name]; return a && b ? [lerp(a[0], b[0], mix), lerp(a[1], b[1], mix)] : null; };
  const labels: [string, string, string, number, number][] = [
    ["op", "TELECOM OPERATOR", "cards are made here", 0.5, 1.8], ["dist", "DISTRIBUTOR", "buys in bulk", 1.45, 3.1],
    ["shop", "CORNER SHOP", "mobile recharge yahan", 2.95, 4.8], ["cust", "CUSTOMER", "that's you", 4.5, 5.7],
  ];
  return (
    <>
      <ChapterSlam n="03" title="The Journey" sub="Company se dukaan tak" t0={0.2} out={1.35} />
      {t < 5.9 && labels.map(([key, a, b, t0, t1]) => {
        const p = pos(key);
        if (!p || t < t0 || t > t1 + 0.3) return null;
        return <div key={key} style={{ position: "absolute", inset: 0, opacity: env(t, t0, t1 + 0.3) }}><Pin x={p[0]} y={p[1]} t0={t0} label={a} sub={b} len={70} /></div>;
      })}
      <Glass style={{ left: 60, right: 60, top: 150, padding: "24px 28px", opacity: env(t, e.inactive - 0.4, 10.6), transform: `translateY(${(1 - pop(t, e.inactive - 0.4)) * -50}px)` }}>
        <div style={{ font: `700 21px ${F.mono}`, letterSpacing: ".2em", color: C.teal }}>CARD ACTIVATION · IN SOME SYSTEMS</div>
        <div style={{ marginTop: 16, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          {([["BEFORE SALE", "INACTIVE", C.red, e.inactive], ["AFTER SALE", "ACTIVE ✓", C.green, e.active]] as [string, string, string, number][]).map(([a, b, col, t0], i) => (
            <React.Fragment key={i}>
              {i === 1 && <div style={{ flex: 1, height: 5, margin: "0 18px", background: `linear-gradient(90deg, ${C.red}, ${C.green})`, transform: `scaleX(${k(t, e.inactive + 0.4, e.active)})`, transformOrigin: "0 50%" }} />}
              <div style={{ textAlign: "center", opacity: k(t, t0, t0 + 0.25), transform: `scale(${pop(t, t0)})` }}>
                <div style={{ width: 200, height: 90, borderRadius: 12, background: "linear-gradient(100deg,#e2392e 0 32%, #f3efe6 32%)", position: "relative",
                  filter: i === 0 ? "grayscale(.7) brightness(.75)" : "none", boxShadow: i === 1 ? `0 0 0 4px ${C.green}, 0 0 30px ${C.green}88` : "none" }}>
                  <span style={{ position: "absolute", left: 14, top: 20, font: `400 50px/1 ${F.bebas}`, color: "#fff" }}>₹10</span>
                  <span style={{ position: "absolute", right: 14, top: 24, fontSize: 38 }}>{i === 0 ? "🔒" : "🔓"}</span>
                </div>
                <div style={{ marginTop: 8, font: `600 18px ${F.mono}`, color: C.mute }}>{a}</div>
                <div style={{ font: `800 26px ${F.mono}`, color: col }}>{b}</div>
              </div>
            </React.Fragment>
          ))}
        </div>
      </Glass>
    </>
  );
};

/* =========================================================================== S05 THE RECHARGE (split) */
const S05: React.FC = () => {
  const t = useT();
  const e = EV.s05;
  const pn = META.s05b?.points_norm ?? {};
  const P = (key: string, fb: [number, number]) => { const p = pn[key] ?? fb; return [p[0] * 1080, 960 + p[1] * 960]; };
  const tw = P("tower", [0.3, 0.3]);
  return (
    <>
      <HUD label="RECHARGE-SYS" top={960} height={960} opacity={env(t, 0.5, 11.3)} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 956, height: 8, background: C.amber, boxShadow: `0 0 30px ${C.amber}`, transform: `scaleX(${k(t, 0.05, 0.45)})` }} />
      <div style={{ position: "absolute", left: 60, top: 880, opacity: env(t, 0.6, 11.3) }}><Pill bg="rgba(10,12,16,.82)" color="#fff">TUMHARA PHONE</Pill></div>
      <div style={{ position: "absolute", left: 60, top: 990, opacity: env(t, 0.8, 11.3) }}><Pill bg="rgba(10,12,16,.82)" color={C.teal}>OPERATOR KA SYSTEM · ILLUSTRATIVE</Pill></div>
      <ChapterSlam n="04" title="The Recharge" sub="Number dial karo" t0={0.15} out={1.6} />
      {t > e.request && t < e.db + 1.5 && (
        [0, 0.35].map((o, i) => {
          const r = ((t - e.request + o) % 0.7) / 0.7;
          return <div key={i} style={{ position: "absolute", left: tw[0] - 20 - r * 140, top: tw[1] - 20 - r * 140, width: 40 + r * 280, height: 40 + r * 280, borderRadius: "50%",
            border: `4px solid rgba(245,165,36,${(1 - r).toFixed(2)})` }} />;
        })
      )}
      <Glass style={{ left: 60, right: 60, top: 1100, padding: "16px 22px", opacity: env(t, e.call + 0.05, e.db + 0.1), transform: `translateX(${(1 - pop(t, e.call + 0.05)) * 300}px)` }}>
        <div style={{ font: `700 19px ${F.mono}`, letterSpacing: ".2em", color: C.amberSoft }}>REQUEST · USSD ➜</div>
        <div style={{ marginTop: 6, font: `700 28px ${F.mono}`, color: "#fff" }}>PIN {PIN}</div>
        <div style={{ font: `700 28px ${F.mono}`, color: "#fff" }}>MOBILE 98XXX XXX10</div>
      </Glass>
      <Glass style={{ left: 60, right: 60, top: 1080, padding: "18px 24px", opacity: env(t, e.db, 11.3), transform: `translateY(${(1 - pop(t, e.db)) * 40}px)` }}>
        <div style={{ font: `700 19px ${F.mono}`, letterSpacing: ".2em", color: C.teal }}>RECHARGE SERVER · CHECKING</div>
        {[["PIN exists in database", 0.25], ["Batch is active", 0.55], ["Never used before", 0.85], ["Mobile number valid", 1.15]].map(([a, d], i) => {
          const on = pop(t, e.db + (d as number));
          return <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 8, font: `700 28px ${F.ui}`, color: on > 0.5 ? "#fff" : "rgba(255,255,255,.4)" }}>
            <span style={{ width: 34, height: 34, borderRadius: 17, display: "grid", placeItems: "center", background: on > 0.3 ? C.green : "transparent", border: `2px solid ${on > 0.3 ? C.green : "rgba(255,255,255,.3)"}`, color: C.ink, font: `800 20px ${F.ui}`, transform: `scale(${0.6 + 0.4 * Math.min(1.2, on)})` }}>{on > 0.5 ? "✓" : ""}</span>{a as string}
          </div>;
        })}
        <div style={{ marginTop: 12, transform: `scale(${pop(t, e.verified)})`, transformOrigin: "0 50%", opacity: Math.min(1, pop(t, e.verified)) }}><Pill bg={C.green}>✓ VERIFIED → CREDIT ₹ / MB</Pill></div>
      </Glass>
    </>
  );
};

/* =========================================================================== S06 TALKTIME & DATA */
const S06: React.FC = () => {
  const t = useT();
  const e = EV.s06;
  const P = META.s06a?.points ?? {};
  const j0 = P.jar0 ?? [300, 900], j1r = P.jar1 ?? [780, 900], j1 = [Math.min(900, j1r[0]), j1r[1]];
  const tt = 7.8 * k(t, 0.6, 3.2), mb = Math.round(50 * k(t, 0.8, 3.4));
  const sms = e.success - 0.55; // Nokia SMS tone lands here
  return (
    <>
      <ChapterSlam n="05" title="Talktime & Data" sub="Balance credit" t0={0.15} out={1.5} />
      {t < 4.2 && (
        <>
          <div style={{ position: "absolute", left: j0[0], top: j0[1] - 330, transform: `translateX(-50%) scale(${pop(t, 0.5)})`, textAlign: "center" }}>
            <div style={{ font: `700 22px ${F.mono}`, letterSpacing: ".2em", color: C.amberSoft }}>TALKTIME</div>
            <div style={{ font: `400 96px/1 ${F.bebas}`, color: "#fff", textShadow: `0 0 30px ${C.amber}aa, 0 4px 20px rgba(0,0,0,.5)` }}>+₹{tt.toFixed(2)}</div>
          </div>
          <div style={{ position: "absolute", left: j1[0], top: j1[1] - 330, transform: `translateX(-50%) scale(${pop(t, 0.7)})`, textAlign: "center" }}>
            <div style={{ font: `700 22px ${F.mono}`, letterSpacing: ".2em", color: "#8fd3ff" }}>DATA</div>
            <div style={{ whiteSpace: "nowrap", font: `400 96px/1 ${F.bebas}`, color: "#fff", textShadow: "0 0 30px #3aa0ffaa, 0 4px 20px rgba(0,0,0,.5)" }}>+{mb} MB</div>
          </div>
        </>
      )}
      {/* incoming SMS chip, timed with the Nokia tone */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, display: "flex", justifyContent: "center", opacity: env(t, sms, e.success + 0.25, 0.15, 0.25),
        transform: `translateY(${(1 - pop(t, sms)) * -80}px) rotate(${Math.sin(t * 60) * 2 * (1 - k(t, sms, sms + 0.6))}deg)` }}>
        <Pill bg="rgba(10,12,16,.85)" color="#d8ffb0" style={{ border: "2px solid #9be26b", fontSize: 30 }}>✉ 1 NEW MESSAGE</Pill>
      </div>
      <Burst t0={e.success} cx={540} cy={820} />
      <div style={{ position: "absolute", right: 80, top: 300, transform: `rotate(-12deg) scale(${pop(t, e.success + 0.15)})`, opacity: Math.min(1, pop(t, e.success + 0.15)) * env(t, e.success, 9.3),
        padding: "10px 26px", border: `6px solid ${C.green}`, borderRadius: 14, color: C.green, font: `400 86px/1 ${F.bebas}`, letterSpacing: ".06em", background: "rgba(10,30,15,.55)" }}>✓ DONE</div>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(214,255,150,.6), transparent 55%)", mixBlendMode: "screen", opacity: k(t, e.success - 0.05, e.success + 0.1) * (1 - k(t, e.success + 0.25, e.success + 1.2)) }} />
    </>
  );
};

/* =========================================================================== S07 THEN & NOW */
const S07: React.FC = () => {
  const t = useT();
  const e = EV.s07;
  const D = S.s07.end - S.s07.start;
  return (
    <>
      <ChapterSlam n="06" title="Then & Now" sub="Tab aur ab" t0={0.2} out={1.8} />
      <div style={{ position: "absolute", left: 300, top: 560, transform: `translateX(-50%) scale(${pop(t, e.tags)})`, opacity: env(t, e.tags, e.endcard) }}>
        <Pill bg="rgba(10,12,16,.78)" color={C.amberSoft} style={{ border: `2px solid ${C.amber}`, fontSize: 30 }}>THEN · 2008</Pill>
      </div>
      <div style={{ position: "absolute", left: 760, top: 520, transform: `translateX(-50%) scale(${pop(t, e.tags + 0.25)})`, opacity: env(t, e.tags + 0.25, e.endcard) }}>
        <Pill bg="rgba(10,12,16,.78)" color="#9fe3c8" style={{ border: "2px solid #3ecf8e", fontSize: 30 }}>NOW · UPI</Pill>
      </div>
      <AbsoluteFill style={{ background: "rgba(6,6,8,.74)", opacity: k(t, e.endcard, e.endcard + 0.6) }} />
      <div style={{ position: "absolute", left: 50, right: 50, top: 740, textAlign: "center" }}>
        <div style={{ font: `900 90px/1.04 ${F.serif}`, color: "#fff", opacity: k(t, e.endcard + 0.15, e.endcard + 0.5), transform: `scale(${1.25 - 0.25 * k(t, e.endcard + 0.15, e.endcard + 0.5, Easing.out(Easing.cubic))})`,
          filter: `blur(${((1 - k(t, e.endcard + 0.15, e.endcard + 0.5)) * 8).toFixed(1)}px)` }}>Technology changed.</div>
        <div style={{ marginTop: 24, font: `italic 400 78px/1.1 ${F.serif}`, color: C.amberSoft, opacity: k(t, e.memories, e.memories + 0.4), transform: `translateY(${(1 - k(t, e.memories, e.memories + 0.4)) * 30}px)` }}>But some memories remain.</div>
        <div style={{ margin: "36px auto 0", width: 260 * k(t, e.memories + 0.4, e.memories + 0.9), height: 4, background: C.amber }} />
        {/* the user's meme clip: "Matlab... wo alag hi level ka banda tha" */}
        <div style={{ marginTop: 40, font: `700 44px/1.25 ${F.ui}`, color: "#fff", textShadow: "0 3px 18px rgba(0,0,0,.7)" }}>
          {[["Matlab…", 0.27], ["woh", 1.28], ["alag", 1.45], ["hi", 1.62], ["level", 1.75], ["ka", 1.98], ["banda", 2.1], ["tha.", 2.35]].map(([w, d], i) => {
            const a = k(t, e.meme + (d as number), e.meme + (d as number) + 0.14, Easing.out(Easing.back(2)));
            const hl = i >= 2 && i <= 4;
            return <span key={i} style={{ display: "inline-block", margin: "4px 6px", padding: hl ? "0 10px 2px" : 0, borderRadius: 8, opacity: a,
              background: hl ? `rgba(245,165,36,${0.95 * a})` : "transparent", color: hl ? "#1a1206" : "#fff", transform: `translateY(${(1 - a) * 20}px) scale(${0.85 + 0.15 * a})` }}>{w as string}</span>;
          })}
        </div>
      </div>
      <AbsoluteFill style={{ background: "#000", opacity: k(t, D - 0.2, D) }} />
    </>
  );
};

/* =========================================================================== DOC */
export const Doc: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <FontFaces />
    <Scene id="s01" shake={[EV.s01.burst]} speedFrom="s01b"><S01 /></Scene>
    <Scene id="s02" dir={1} speedFrom="s02a"><S02 /></Scene>
    <Scene id="s03" dir={-1} shake={[EV.s03.chop]} speedFrom="s03a"><S03 /></Scene>
    <Scene id="s04" dir={1} speedFrom="s04a"><S04 /></Scene>
    <Scene id="s05" dir={-1}><S05 /></Scene>
    <Scene id="s06" dir={1} shake={[EV.s06.success]} speedFrom="s06b"><S06 /></Scene>
    <Scene id="s07" dir={-1}><S07 /></Scene>
    <Streaks />
    <Grade />
    <Audio src={staticFile("audio/mix.wav")} />
  </AbsoluteFill>
);
