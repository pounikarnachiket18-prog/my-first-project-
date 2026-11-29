// Bundles ../renders/*.json (Blender camera projections, key timings) into src/meta.json.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const R = path.join(here, "..", process.env.RENDERS || "renders_wide")   // 16:9 plates (RENDERS=renders for the vertical set);
const meta = {};
for (const f of fs.existsSync(R) ? fs.readdirSync(R).filter((f) => f.endsWith(".json")) : []) meta[f.replace(".json", "")] = JSON.parse(fs.readFileSync(path.join(R, f), "utf8"));
fs.writeFileSync(path.join(here, "src", "meta.json"), JSON.stringify(meta));
console.log("meta:", Object.keys(meta).join(", ") || "(none yet)");
