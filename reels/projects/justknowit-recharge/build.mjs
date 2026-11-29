#!/usr/bin/env node
/**
 * Just Know It — "₹10 scratch card" reel (70 s, 1080x1920, 30 fps).
 *
 *   hook.mp4      (10.03 s) -> 0–10 s      natural speed, sparkle watermark replaced by the brain logo
 *   explainer.mp4 (0–62.5 s) -> 10–65.6 s   sped up 1.12x, crimson "documentary" grade, old @handle removed
 *   end card                -> 65.6–70 s   "Follow Just Know It"
 *   voiceover (optional)    -> --vo voice.mp3 [--vo-offset 0.3]; music and SFX duck under it
 *   overlay.html            -> motion graphics + branding on every frame (rendered with Playwright)
 *
 * Usage (from this folder):
 *   node build.mjs <hook.mp4> <explainer.mp4> [--vo vo.mp3]   # full render -> ../../output/justknowit-recharge.mp4
 *   node build.mjs <hook.mp4> <explainer.mp4> --preview 1,4,7  # stills at those seconds -> ../../output/justknowit-recharge-contact.jpg
 */
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const HERE = path.dirname(fileURLToPath(import.meta.url));
const REELS = path.resolve(HERE, "../..");
const OUT = path.join(REELS, "output");
const BUILD = path.join(HERE, "build");
fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(BUILD, { recursive: true });

const args = process.argv.slice(2);
const [HOOK, EXPL] = args.filter((a, i) => !a.startsWith("--") && args[i - 1] !== "--vo" && /\.(mp4|mov|m4v)$/i.test(a)).map((p) => path.resolve(p));
if (!HOOK || !EXPL) { console.error("usage: node build.mjs <hook.mp4> <explainer.mp4> [--preview t1,t2,...]"); process.exit(1); }
const pi = args.indexOf("--preview");
const previewTimes = pi >= 0 ? String(args[pi + 1] || "").split(",").filter(Boolean).map(Number) : null;
const vi = args.indexOf("--vo");
const VO = vi >= 0 ? path.resolve(args[vi + 1]) : null;
const ei = args.indexOf("--edit");                    // e.g. --edit edit_short.json  (needs --vo)
const EDIT = ei >= 0 ? path.resolve(args[ei + 1]) : null;
const NAME = EDIT ? "justknowit-recharge-" + path.basename(EDIT, ".json").replace(/^edit_/, "") : "justknowit-recharge";

const HOOK_DUR = Number(probe(HOOK));
const FPS = 30, SUCCESS_HOOK = 8.3;
const SMS = path.join(HERE, "assets/nokia_sms.wav");
const SCRIPT = JSON.parse(fs.readFileSync(path.join(HERE, "script.json"), "utf8"));

// ---- timeline: where the hook ends, how explainer source time maps onto the reel, the voice lines
let TL, VO_TRACK = null;
if (VO) run("python3", [path.join(HERE, "tools/align_vo.py"), VO, "--report", "--reel=71"]);   // -> build/vo_timing.json
if (EDIT) {
  if (!VO) { console.error("--edit needs --vo"); process.exit(1); }
  run("python3", [path.join(HERE, "tools/make_edit.py"), VO, EDIT]);                         // -> build/edit.json
  TL = JSON.parse(fs.readFileSync(path.join(BUILD, "edit.json"), "utf8"));
  VO_TRACK = path.join(BUILD, "vo_edit.wav");
} else {
  const timing = VO ? JSON.parse(fs.readFileSync(path.join(BUILD, "vo_timing.json"), "utf8")) : null;
  const HOOK_END = 10.0, EXP_END = 65.6, SE = 62.5 / (EXP_END - HOOK_END);
  TL = {
    HOOK_END, EXP_END, DUR: VO ? 71 : 70, map: [[0, HOOK_END], [62.5, EXP_END]],
    // Nokia beeps: the hook's success screen, then the operator SMS bubble in step 7 (source 58.1 s)
    sms: timing ? timing.sms : [SUCCESS_HOOK, HOOK_END + 58.1 / SE],
    lines: SCRIPT.lines.map((l, i) => (timing
      ? { start: timing.lines[i].start, end: timing.lines[i].end, segs: timing.lines[i].segs, text: l.roman }
      : { start: l.start, end: l.end, text: l.roman })),
  };
  if (VO) VO_TRACK = path.join(BUILD, "vo_placed.wav");
}
const { HOOK_END, EXP_END, DUR } = TL;
const SMS_AT = TL.sms;
const SH = HOOK_DUR / HOOK_END;                                     // hook speed (1.0 = natural)
const EXP_SRC_END = TL.map[TL.map.length - 1][0];
const EXP_AUDIO_TEMPO = EDIT ? 1.0 : EXP_SRC_END / (EXP_END - HOOK_END);   // the short edit keeps the music bed at natural speed
const EXP_AUDIO_LEN = Math.min(probe(EXPL) / EXP_AUDIO_TEMPO, DUR - HOOK_END);

function probe(f) {
  return Number(spawnSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.toString().trim());
}
function run(cmd, a) {
  const r = spawnSync(cmd, a, { stdio: "inherit" });
  if (r.status !== 0) { console.error(`${cmd} failed`); process.exit(1); }
}

// ------------------------------------------------------------------ 1. color LUT
const LUT = path.join(BUILD, "doc_red.cube");
if (!fs.existsSync(LUT)) run("python3", [path.join(HERE, "make_lut.py"), LUT]);

// ------------------------------------------------------------------ 2. base picture (graded, sped up, concatenated)
const BASE = path.join(BUILD, `base-${NAME}.mp4`);
const baseGraph = [
  // hook: remove the sparkle watermark (bottom-right), upscale, light filmic grade, speed up
  `[0:v]delogo=x=570:y=1130:w=62:h=62,scale=1080:1920:flags=lanczos,setsar=1,` +
    `eq=contrast=1.08:saturation=0.9:brightness=-0.015,vignette=PI/4.6,` +
    `setpts=(PTS-STARTPTS)/${SH.toFixed(6)},fps=${FPS},trim=duration=${HOOK_END},setpts=PTS-STARTPTS,format=yuv420p[h]`,
  // explainer: cut before its old outro, remove the old @handle, crimson documentary grade
  `[1:v]trim=0:${EXP_SRC_END},setpts=PTS-STARTPTS,delogo=x=378:y=1808:w=326:h=58:enable='gte(t,11.9)',` +
    `lut3d=file='${LUT}':interp=tetrahedral,split[ea][eb]`,
  // erase the explainer's burned-in English sentences (strip y 1545-1825, from source 15 s on):
  // heavy blur + darken with feathered edges, so it reads as a soft dark lower fade
  `[eb]crop=1080:280:0:1545,boxblur=40:4,eq=brightness=-0.30:saturation=0.5,format=yuva444p,` +
    `geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1,Y/40)*min(1,(H-Y)/40)'[em]`,
  `[ea][em]overlay=0:1545:enable='gte(t,15.0)',vignette=PI/4.2,split=${TL.map.length - 1}${TL.map.slice(1).map((_, i) => `[sc${i}]`).join("")}`,
  // re-time each scene of the explainer onto the reel (one constant speed per scene)
  ...TL.map.slice(1).map(([s1, d1], i) => {
    const [s0, d0] = TL.map[i];
    return `[sc${i}]trim=start=${s0}:end=${s1},setpts=(PTS-STARTPTS)*${((d1 - d0) / (s1 - s0)).toFixed(6)}[sr${i}]`;
  }),
  `${TL.map.slice(1).map((_, i) => `[sr${i}]`).join("")}concat=n=${TL.map.length - 1}:v=1:a=0,fps=${FPS},trim=duration=${(EXP_END - HOOK_END).toFixed(3)},setpts=PTS-STARTPTS,format=yuv420p[e]`,
  `color=c=black:s=1080x1920:r=${FPS}:d=${(DUR - EXP_END).toFixed(3)},setsar=1,format=yuv420p[k]`,
  `[h][e][k]concat=n=3:v=1:a=0,noise=alls=7:allf=t,format=yuv420p[base]`,
].join(";");
const BASE_KEY = path.join(BUILD, `base-${NAME}.graph.txt`);
const baseKey = `${HOOK}\n${EXPL}\n${baseGraph}`;
if (args.includes("--mark-base")) { fs.writeFileSync(BASE_KEY, baseKey); console.log("marked base.mp4 as current"); process.exit(0); }
if (!fs.existsSync(BASE) || !fs.existsSync(BASE_KEY) || fs.readFileSync(BASE_KEY, "utf8") !== baseKey) {
  console.log(`[base] hook x${SH.toFixed(3)}, explainer ${HOOK_END}-${EXP_END} s in ${TL.map.length - 1} scene(s)`);
  run("ffmpeg", ["-v", "error", "-stats", "-y", "-i", HOOK, "-i", EXPL, "-filter_complex", baseGraph, "-map", "[base]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-r", String(FPS), BASE]);
  fs.writeFileSync(BASE_KEY, baseKey);
}

// ------------------------------------------------------------------ 3a. timeline for the overlay (incl. Hinglish captions)
const CAPJS = path.join(BUILD, "timeline.js");
const tl = args.includes("--no-captions") ? { ...TL, lines: [] } : TL;
const capSrc = `window.TIMELINE = ${JSON.stringify(tl, null, 1)};\n`;
if (!fs.existsSync(CAPJS) || fs.readFileSync(CAPJS, "utf8") !== capSrc) fs.writeFileSync(CAPJS, capSrc);

// ------------------------------------------------------------------ 3. overlay frames
const browser = await chromium.launch({ args: ["--force-color-profile=srgb", "--disable-lcd-text"] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on("pageerror", (e) => console.error("[page error]", e.message));
await page.goto(pathToFileURL(path.join(HERE, "overlay.html")).href);
await page.evaluate(() => window.REEL_READY);
const cues = await page.evaluate(() => window.REEL.cues);
const seek = (t) => page.evaluate((t) => window.REEL.seek(t), t);
const shot = () => page.screenshot({ type: "png", omitBackground: true, animations: "disabled" });

if (previewTimes) {
  const dir = path.join(BUILD, "preview");
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const outs = [];
  for (const [i, t] of previewTimes.entries()) {
    await seek(t);
    const ov = path.join(dir, `ov_${i}.png`);
    fs.writeFileSync(ov, await shot());
    const o = path.join(dir, `${String(i).padStart(2, "0")}.png`);
    run("ffmpeg", ["-v", "error", "-y", "-ss", String(Math.min(t, DUR - 0.3)), "-i", BASE, "-i", ov, "-filter_complex", "[0:v][1:v]overlay", "-frames:v", "1", o]);
    outs.push(o);
  }
  await browser.close();
  const cols = Math.min(4, outs.length);
  // xstack needs a full grid: pad with blank tiles
  while (outs.length % cols) {
    const blank = path.join(dir, `blank_${outs.length}.png`);
    run("ffmpeg", ["-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=1080x1920", "-frames:v", "1", blank]);
    outs.push(blank);
  }
  run("ffmpeg", ["-v", "error", "-y", ...outs.flatMap((o) => ["-i", o]), "-filter_complex",
    `${outs.map((_, i) => `[${i}:v]scale=360:640[s${i}]`).join(";")};${outs.map((_, i) => `[s${i}]`).join("")}xstack=inputs=${outs.length}:grid=${cols}x${Math.ceil(outs.length / cols)}:fill=gray`,
    "-frames:v", "1", path.join(OUT, `${NAME}-contact.jpg`)]);
  console.log(`preview -> output/${NAME}-contact.jpg  (full stills in build/preview)`);
  process.exit(0);
}

const OVL = path.join(BUILD, `overlay-${NAME}.mov`);
const total = DUR * FPS;
const mt = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);
const overlayFresh = mt(OVL) > Math.max(mt(path.join(HERE, "overlay.html")), mt(CAPJS));
if (!overlayFresh) {
const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(FPS), "-i", "-",
  "-c:v", "qtrle", "-pix_fmt", "argb", OVL], { stdio: ["pipe", "inherit", "inherit"] });
const t0 = Date.now();
for (let f = 0; f < total; f++) {
  await seek(f / FPS);
  const buf = await shot();
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
  if (f % 60 === 0) process.stdout.write(`\r[overlay] frame ${f}/${total} (${((f / (Date.now() - t0)) * 1000).toFixed(1)} fps)   `);
}
ff.stdin.end();
await new Promise((r) => ff.on("close", r));
console.log(`\n[overlay] done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
} else console.log("[overlay] up to date, reusing build/overlay.mov");
await browser.close();

// ------------------------------------------------------------------ 4. sound effects
const CUES = path.join(BUILD, "cues.json"), SFX = path.join(BUILD, "sfx.wav");
fs.writeFileSync(CUES, JSON.stringify(cues, null, 1));
run("python3", [path.join(REELS, "tools/sfx.py"), "mix", CUES, SFX, String(DUR)]);

// ------------------------------------------------------------------ 5. final mux
const FINAL = path.join(OUT, `${NAME}.mp4`);
const expFadeStart = Math.min(EXP_AUDIO_LEN, DUR - HOOK_END) - 2.4;
const audio = [
  // hook audio dips under the Nokia beep (its own success chime would clash)
  `[0:a]atempo=${SH.toFixed(6)},atrim=0:${HOOK_END},asetpts=PTS-STARTPTS,volume=0.2:enable='gte(t,${SUCCESS_HOOK - 0.1})',afade=t=out:st=${HOOK_END - 0.35}:d=0.35,aresample=48000[ha]`,
  `[6:a]aresample=48000,asplit=${SMS_AT.length}${SMS_AT.map((_, i) => `[sm${i}]`).join("")}`,
  ...SMS_AT.map((t, i) => `[sm${i}]volume=1.1,adelay=${Math.round(t * 1000)}:all=1[smd${i}]`),
  `${SMS_AT.map((_, i) => `[smd${i}]`).join("")}amix=inputs=${SMS_AT.length}:normalize=0:duration=longest[sms]`,
  `[1:a]atempo=${EXP_AUDIO_TEMPO.toFixed(6)},atrim=0:${EXP_AUDIO_LEN.toFixed(3)},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.12,` +
    `afade=t=out:st=${expFadeStart.toFixed(3)}:d=2.2,aresample=48000,adelay=${HOOK_END * 1000}:all=1[ea]`,
  `[4:a]volume=0.55,aresample=48000[sa]`,
  ...(VO
    ? [`[5:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,asplit=2[vo][key]`,
       `[ha][ea][sa][sms]amix=inputs=4:normalize=0:duration=longest,atrim=0:${DUR}[bed0]`,
       `[bed0][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400:makeup=1[bed]`,
       `[bed][vo]amix=inputs=2:normalize=0:weights=1 1.6:duration=first,atrim=0:${DUR},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]`]
    : [`[ha][ea][sa][sms]amix=inputs=4:normalize=0:duration=longest,atrim=0:${DUR},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]`]),
].join(";");
run("ffmpeg", ["-v", "error", "-stats", "-y", "-i", HOOK, "-i", EXPL, "-i", BASE, "-i", OVL, "-i", SFX, "-i", VO_TRACK || SMS, "-i", SMS,
  "-filter_complex", `[2:v][3:v]overlay=format=auto,format=yuv420p[v];${audio}`,
  "-map", "[v]", "-map", "[a]", "-t", String(DUR),
  "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M", "-tune", "grain", "-profile:v", "high", "-pix_fmt", "yuv420p",
  "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
  "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", FINAL]);
console.log(`done -> ${FINAL}`);
