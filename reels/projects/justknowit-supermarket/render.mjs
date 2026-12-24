// node render.mjs out.mp4 [voice.wav] [--fps 30]   renders 4 parts in parallel, then mixes music + SFX (+ voice)
import { execFileSync, spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const R = process.env.EXPLAINER_ROOT || path.join(os.homedir(), ".cache/doorlessai/explainer-video"), P = import.meta.dirname, a = process.argv.slice(2);
const fps = a.includes("--fps") ? +a[a.indexOf("--fps") + 1] : 30, out = path.resolve(a[0]), voice = a[1] && !a[1].startsWith("--") ? path.resolve(a[1]) : null;
if (a[0] === "--part") { const { renderExplainer } = await import(R + "/core/render/render-video.mjs"); await renderExplainer({ target: path.join(P, "index.html"), aspect: "9:16", fps: +a[1], startTime: +a[2], duration: +a[3], outMp4: a[4] }); process.exit(0); }
const dur = JSON.parse(fs.readFileSync(path.join(P, "timing.json"))).duration, N = Math.round(dur * fps), K = 4, d = fs.mkdtempSync(os.tmpdir() + "/jki-");
await Promise.all(Array.from({ length: K }, (_, i) => new Promise((ok, no) => { const f0 = Math.floor(N * i / K), f1 = Math.floor(N * (i + 1) / K); spawn("node", [import.meta.filename, "--part", fps, f0 / fps, (f1 - f0) / fps, `${d}/${i}.mp4`], { stdio: "inherit" }).on("close", c => c ? no(new Error("part " + i)) : ok()); })));
fs.writeFileSync(d + "/l.txt", Array.from({ length: K }, (_, i) => `file '${d}/${i}.mp4'`).join("\n"));
const { startStaticServer } = await import(R + "/core/render/server.mjs"), { launchHeadlessBrowser } = await import(R + "/core/render/browser.mjs");
const srv = await startStaticServer({ rootDir: R, extraMount: P }), b = await launchHeadlessBrowser(), pg = await b.newPage(); await pg.goto(srv.baseUrl + "/external/index.html?aspect=9:16&capture=1"); await pg.waitForFunction(() => window.READY, null, { timeout: 60000 });
fs.writeFileSync(d + "/ev.json", JSON.stringify(await pg.evaluate(() => EXPLAINER_META.events))); await b.close(); await srv.close();
execFileSync("python3", [R + "/core/audio/mix_master.py", "--duration", dur, "--bgm", "docu_drone", "--events-json", d + "/ev.json", "--out", d + "/mix.wav", ...(voice ? ["--voice", voice] : [])], { stdio: "inherit" });
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", d + "/mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", String(dur), "-movflags", "+faststart", out]); fs.rmSync(d, { recursive: true }); console.log("done", out);
