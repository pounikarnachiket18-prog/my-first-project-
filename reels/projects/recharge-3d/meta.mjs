// Bundles renders/*.json (Blender camera projections, timings) into renders/meta.js for the compositor.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), "renders");
const meta = {};
for (const f of fs.readdirSync(R).filter((f) => f.endsWith(".json"))) meta[f.replace(".json", "")] = JSON.parse(fs.readFileSync(path.join(R, f), "utf8"));
fs.writeFileSync(path.join(R, "meta.js"), "window.META = " + JSON.stringify(meta) + ";\n");
console.log("meta.js:", Object.keys(meta).join(", "));
