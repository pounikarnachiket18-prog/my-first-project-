#!/usr/bin/env node
// Texture generator for the upgraded documentary. Renders into textures/out/.
//   node projects/recharge-doc/textures/make.mjs [job ...]      jobs: base scratch24 coin lcd
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");

const DIR = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(DIR, "out");
const jobs = process.argv.slice(2).length ? process.argv.slice(2) : ["base", "scratch24", "coin", "lcd"];
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1100, height: 1100 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.join(DIR, "textures.html")).href);
await page.evaluate(() => window.TEX_READY);
await page.evaluate(() => Promise.all([document.fonts.load("800 74px 'Noto Deva'"), document.fonts.load("800 74px Inter")]));
const shot = async (name, fn, arg, transparent = false, scale = 2) => {
  await page.evaluate(([f, a]) => { window.TEX[f](...a); }, [fn, arg]);
  const el = await page.$("#host > *");
  fs.mkdirSync(path.dirname(path.join(OUT, name)), { recursive: true });
  await el.screenshot({ path: path.join(OUT, name), omitBackground: transparent, scale: scale === 2 ? "device" : "css" });
};
const N24 = 128; // scratch frames at 24 fps (~5.3 s)
for (const job of jobs) {
  if (job === "base") {
    await shot("card_blank.png", "card", [{ digits: false }]);
    await shot("card_sealed.png", "card", [{ silver: 0 }]);
    await shot("card_scratched.png", "card", [{ silver: 1 }]);
    await shot("card_pinonly.png", "card", [{ variant: "pinonly" }], true);
    await shot("mask_sealed.png", "card", [{ silver: 0, mask: true }]);
    await shot("mask_scratched.png", "card", [{ silver: 1, mask: true }]);
    await shot("card_data.png", "card", [{ variant: "data", silver: 1, mrp: "₹22", brand: "DATA<b>CARD</b>", pr: "2G / GPRS<br>INTERNET<br>VOUCHER" }]);
  }
  if (job === "scratch24") {
    for (let i = 0; i < N24; i++) {
      const p = await page.evaluate((x) => window.TEX.easeIO(x), i / (N24 - 1));
      const n = String(i + 1).padStart(4, "0");
      await shot(`scratch24/${n}.png`, "card", [{ silver: p }]);
      await shot(`mask24/${n}.png`, "card", [{ silver: p, mask: true }]);
    }
  }
  if (job === "coin") await shot("coin_height.png", "coin", [], false, 1);
  if (job === "shop") {
    await page.setViewportSize({ width: 1900, height: 2200 });
    for (const k of ["shop", "poster", "rate"]) await shot(`board_${k}.png`, "board", [k], false, 1);
    for (const k of ["pay", "done"]) await shot(`upi_${k}.png`, "upi", [k], false, 1);
    await page.setViewportSize({ width: 1100, height: 1100 });
  }
  if (job === "sheets") {
    await page.setViewportSize({ width: 2900, height: 2200 });
    for (const k of ["design", "pin", "coat"]) await shot(`sheet_${k}.png`, "sheet", [k], false, 1);
    await page.setViewportSize({ width: 1100, height: 1100 });
  }
  if (job === "lcd" || job === "tft") {
    const L = job === "tft" ? "lcd_tft" : "lcd";
    await page.evaluate((on) => document.body.classList.toggle("tft", on), job === "tft");
    const PIN = "8413209755623108";
    await shot(`${L}/idle.png`, "lcd", [`<div class="c" style="margin-top:40px">12:45</div><div class="c" style="font-size:44px">Mon 14 Jul</div><div class="ok"><span>Menu</span><span>Names</span></div>`]);
    const code = "*1XX*" + PIN + "#";
    for (let n = 0; n <= code.length; n++) {
      const t = code.slice(0, n);
      await shot(`${L}/dial_${String(n).padStart(2, "0")}.png`, "lcd", [`<div style="font-size:52px;margin-top:6px;word-break:break-all;line-height:1.08">${t || "&nbsp;"}${n < code.length ? "_" : ""}</div><div class="ok"><span>Call</span><span>Clear</span></div>`]);
    }
    for (let k = 0; k < 4; k++) await shot(`${L}/wait_${k}.png`, "lcd", [`<div class="c" style="margin-top:30px">Please wait<br>${"|/-\\\\"[k]}</div><div class="prog"><i style="width:${25 + k * 25}%"></i></div>`]);
    await shot(`${L}/success.png`, "lcd", [`<div class="c" style="margin-top:4px;font-size:60px">✓<br>RECHARGE<br>SUCCESSFUL<br><span style="font-size:52px">Rs.10.00</span></div>`]);
    await shot(`${L}/balance.png`, "lcd", [`<div style="font-size:50px;line-height:1.15">Main Bal:<br>Rs 12.34<br>Data: 50 MB<br>Val: 31-12-08</div>`]);
  }
  console.log("done:", job);
}
await browser.close();
