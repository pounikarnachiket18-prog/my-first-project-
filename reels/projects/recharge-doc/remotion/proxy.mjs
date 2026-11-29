// Fills public/plates/<shot>/NNNN.png for Remotion (which does not follow symlinks):
//   final frames from ../renders are HARD-linked (no extra disk); missing frames fall back to the
//   nearest low-res preview frame (copied) so layout can be checked before the 3D render finishes.
//   node proxy.mjs          (rebuild)      node proxy.mjs --final  (fail if any final frame is missing)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
// 16:9 plates come from ../renders_wide (RENDERS=renders for the vertical set)
const R = path.join(here, "..", process.env.RENDERS || "renders_wide"), OUT = path.join(here, "public", "plates");
export const COUNTS = { s02a: 53, s02b: 60, s03a: 45, s03b: 60, s03c: 48, s03d: 30, s03e: 45, s04a: 105, s04b: 60, s05a: 144, s05b: 120, s06a: 75, s06b: 72, s07a: 90 };
const strict = process.argv.includes("--final");
fs.rmSync(OUT, { recursive: true, force: true });
let finals = 0, proxies = 0, missing = [];
for (const [shot, n] of Object.entries(COUNTS)) {
  const d = path.join(OUT, shot); fs.mkdirSync(d, { recursive: true });
  const prev = path.join(R, shot + "_preview");
  const pf = fs.existsSync(prev) ? fs.readdirSync(prev).filter((f) => f.endsWith(".png")).map((f) => parseInt(f)) : [];
  for (let f = 1; f <= n; f++) {
    const name = String(f).padStart(4, "0") + ".png";
    const fin = path.join(R, shot, name);
    if (fs.existsSync(fin)) { fs.linkSync(fin, path.join(d, name)); finals++; continue; }
    const prevFin = path.join(R, shot, String(f - 1).padStart(4, "0") + ".png");   // fast mode: alternate frames
    if (fs.existsSync(prevFin)) { fs.linkSync(prevFin, path.join(d, name)); finals++; continue; }
    const have = fs.existsSync(path.join(R, shot)) ? fs.readdirSync(path.join(R, shot)).filter((x) => x.endsWith(".png")).map((x) => parseInt(x)) : [];
    if (!strict && have.length) {   // layout checks while the 3D is still rendering: nearest finished frame
      const near = have.reduce((a, b) => (Math.abs(b - f) < Math.abs(a - f) ? b : a));
      fs.linkSync(path.join(R, shot, String(near).padStart(4, "0") + ".png"), path.join(d, name)); proxies++; continue;
    }
    if (strict || !pf.length) { missing.push(`${shot}/${name}`); continue; }
    const near = pf.reduce((a, b) => (Math.abs(b - f) < Math.abs(a - f) ? b : a));
    fs.copyFileSync(path.join(prev, String(near).padStart(4, "0") + ".png"), path.join(d, name)); proxies++;
  }
}
console.log(`plates: ${finals} final, ${proxies} preview stand-ins, ${missing.length} missing`);
if (strict && missing.length) { console.error("missing:", missing.slice(0, 10).join(" "), "..."); process.exit(1); }
