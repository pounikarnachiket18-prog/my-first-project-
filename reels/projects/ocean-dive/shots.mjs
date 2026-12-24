// Contact sheet for checking the look: node shots.mjs out.png
import { createRequire } from "node:module";
const E=process.env.HOME+"/.cache/doorlessai/explainer-video";
const {launchHeadlessBrowser,resolveTargetUrl}=await import(E+"/core/render/browser.mjs");
const {startStaticServer,REPO_ROOT}=await import(E+"/core/render/server.mjs");
const dir=new URL(".",import.meta.url).pathname, out=process.argv[2];
const ts=(process.argv[3]||"0,0.5,1.4,2.3,3,4,4.8,5.4,6.1,7,7.7,8.5,9.15,9.8").split(",").map(Number);
const r=resolveTargetUrl(dir,"",REPO_ROOT), s=await startStaticServer({rootDir:REPO_ROOT,extraMount:r.extraMount}), b=await launchHeadlessBrowser();
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on("pageerror",e=>console.log("ERR",e.message));
await p.goto(`${s.baseUrl}${r.urlPath}?aspect=9:16&capture=1`);await p.waitForFunction(()=>window.READY===true,null,{timeout:15000});
let i=0;for(const t of ts){await p.evaluate(t=>window.seekTo(t),t);await p.screenshot({path:`${out}/s${String(i++).padStart(2,"0")}.png`});}
await b.close();await s.close();
