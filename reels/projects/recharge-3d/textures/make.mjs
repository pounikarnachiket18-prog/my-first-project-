#!/usr/bin/env node
// Renders every texture the Blender scenes need into textures/out/.
//   node projects/recharge-3d/textures/make.mjs     (from reels/)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");

const DIR = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(DIR, "out");
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1000, height: 600 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.join(DIR, "textures.html")).href);
await page.evaluate(() => window.TEX_READY);

async function shot(name, fn, arg, transparent = false) {
  await page.evaluate(([f, a]) => { window.TEX[f](...a); }, [fn, arg]);
  const el = await page.$("#host > *");
  await el.screenshot({ path: path.join(OUT, name), omitBackground: transparent });
}

// voucher faces
await shot("card_blank.png", "card", [{ digits: false }]);
await shot("card_sealed.png", "card", [{ silver: 0 }]);
await shot("card_scratched.png", "card", [{ silver: 1 }]);
await shot("card_pinonly.png", "card", [{ variant: "pinonly" }], true);
await shot("card_data.png", "card", [{ variant: "data", silver: 1, mrp: "₹22", brand: "DATA<b>CARD</b>", pr: "2G / GPRS<br>INTERNET<br>VOUCHER" }]);
// scratch sequence (60 frames, eased)
fs.mkdirSync(path.join(OUT, "scratch"), { recursive: true });
const N = 60;
for (let i = 0; i < N; i++) {
  const p = await page.evaluate((x) => window.TEX.easeIO(x), i / (N - 1));
  await shot(`scratch/${String(i + 1).padStart(4, "0")}.png`, "card", [{ silver: p }]);
}
// phone LCD screens
fs.mkdirSync(path.join(OUT, "lcd"), { recursive: true });
const PIN = "8413209755623108";
await shot("lcd/idle.png", "lcd", [`<div class="c" style="margin-top:40px">12:45</div><div class="c" style="font-size:44px">Mon 14 Jul</div><div class="ok"><span>Menu</span><span>Names</span></div>`]);
for (let n = 0; n <= 16; n++) {
  const typed = PIN.slice(0, n).replace(/(.{4})/g, "$1 ").trim();
  const [l1, l2] = [typed.slice(0, 9), typed.slice(10)];
  await shot(`lcd/type_${String(n).padStart(2, "0")}.png`, "lcd",
    [`<div>Enter Recharge<br>PIN:</div><div style="font-size:58px;margin-top:6px">${l1 || "&nbsp;"}${n <= 8 ? "_" : ""}<br>${l2}${n > 8 && n < 16 ? "_" : ""}</div><div class="ok"><span>OK</span><span>Clear</span></div>`]);
}
for (let k = 0; k < 4; k++) {
  await shot(`lcd/wait_${k}.png`, "lcd", [`<div class="c" style="margin-top:30px">Please wait<br>${"|/-\\"[k]}</div><div class="prog"><i style="width:${25 + k * 25}%"></i></div>`]);
}
await shot("lcd/success.png", "lcd", [`<div class="c" style="margin-top:4px;font-size:60px">✓<br>RECHARGE<br>SUCCESSFUL<br><span style="font-size:52px">Rs.10.00</span></div>`]);
await browser.close();
console.log("textures ->", OUT);
