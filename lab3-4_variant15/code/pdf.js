const {chromium}=require('playwright');
(async()=>{const br=await chromium.launch();const p=await br.newPage();
p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});
await p.goto('file:///home/user/video/lab3-4_variant15/report.html');
await p.waitForFunction(()=>document.body.dataset.mathReady==='1',null,{timeout:60000});
await p.waitForTimeout(500);
await p.pdf({path:'/home/user/video/lab3-4_variant15/LR3-4_FBIT_var15_Gorbatko_Serova.pdf',format:'A4',printBackground:true,preferCSSPageSize:true,
 displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#9aa3ad;font-family:Inter">❄ ЛР 3-4 · ФБИТ · вариант 15 · <span class="pageNumber"></span> ❄</div>'});
await br.close();})();
