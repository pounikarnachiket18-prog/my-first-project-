// Renders visual_recall_notes.html to a PDF (and optional PNG previews for checking).
// Usage: node render.js [--png]
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.join(dir, 'visual_recall_notes.html'), { waitUntil: 'networkidle' });
  await page.pdf({
    path: path.join(dir, 'RBI_GradeA_Visual_Recall_Notes_Ombudsman_HDR2026.pdf'),
    format: 'A4',
    printBackground: true,
    displayHeaderFooter: true,
    headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;font-size:8px;color:#868e96;font-family:Inter,sans-serif;padding:0 12mm;display:flex;justify-content:space-between"><span>Visual Recall Notes · RBI Ombudsman 2025-26 + UNDP HDR 2026</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
    margin: { top: '12mm', bottom: '14mm', left: '11mm', right: '11mm' },
  });
  await browser.close();
  console.log('PDF written');
})();
