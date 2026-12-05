const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'beginner_guide.html'), { waitUntil: 'networkidle' });
  await p.pdf({ path: path.join(__dirname, 'RBI_GradeA_Beginners_Guide_Ombudsman_HDR2026.pdf'), format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;font-size:8px;color:#868e96;font-family:Inter,sans-serif;padding:0 12mm;display:flex;justify-content:space-between"><span>Beginner\'s Guide · RBI Ombudsman 2025-26 + UNDP HDR 2026</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
    margin: { top: '12mm', bottom: '14mm', left: '11mm', right: '11mm' } });
  await b.close(); console.log('PDF written');
})();
