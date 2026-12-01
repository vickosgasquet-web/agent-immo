const { chromium } = require('playwright');
(async () => {
  const [src,out]=process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://'+src); await p.pdf({path:out, format:'A4', printBackground:true, preferCSSPageSize:true,
    displayHeaderFooter:true, headerTemplate:'<span></span>', footerTemplate:'<div style="font-size:7pt;color:#888;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});
  await b.close();
})();
