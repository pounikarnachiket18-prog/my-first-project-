// node tools/stills.mjs out.jpg 1,4.5,9   contact sheet of chosen seconds (or shot:fraction)
import { execFileSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const R = process.env.EXPLAINER_ROOT || path.join(os.homedir(), ".cache/doorlessai/explainer-video"), P = path.resolve(import.meta.dirname, "..");
const { startStaticServer } = await import(R + "/core/render/server.mjs"), { launchHeadlessBrowser } = await import(R + "/core/render/browser.mjs");
const srv = await startStaticServer({ rootDir: R, extraMount: P }), b = await launchHeadlessBrowser(), pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on("console", m => /error|warn/i.test(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && console.log(m.text())); pg.on("pageerror", e => console.log("PAGEERR", e.message, e.stack));
await pg.goto(srv.baseUrl + "/external/index.html?aspect=9:16&capture=1"); await pg.waitForFunction(() => window.READY, null, { timeout: 30000 });
const d = fs.mkdtempSync(os.tmpdir() + "/st-"); const ts = process.argv[3].split(","); const t0 = Date.now();
for (const [i, q] of ts.entries()) { await pg.evaluate(q => { if (q.includes(":")) { const [a, f] = q.split(":"), c = EXPLAINER_META.chapters.find(c => c.title === a); seekTo(c.start + (c.end - c.start) * f); } else seekTo(+q); }, q); await pg.screenshot({ path: `${d}/${String(i).padStart(3, "0")}.jpg`, type: "jpeg", quality: 90 }); }
console.log("ms/frame", (Date.now() - t0) / ts.length); await b.close(); await srv.close();
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", d + "/%03d.jpg", "-vf", `scale=${process.argv[4] || 360}:-1,tile=${Math.min(6, ts.length)}x${Math.ceil(ts.length / 6)}`, "-frames:v", "1", path.resolve(process.argv[2])]);
