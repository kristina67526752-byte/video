const {chromium}=require('playwright');const fs=require('fs');
const N='#1E3A5F', W='#FFFFFF';
const F={
 f_jac_w:[String.raw`J=\det\begin{pmatrix}1&0\\-1&1\end{pmatrix}=1`,W],
 f_xt_w:[String.raw`f_{X,T}(x,t)=\frac{1}{P_1P_2},\quad \max(0,\,t-P_2)\le x\le\min(t,\,P_1)`,W],
 f_cond_w:[String.raw`f_{X\mid T}(x\mid t)=\frac{1}{\min(t,P_1)-\max(0,\,t-P_2)}`,W],
 f_p67_w:[String.raw`\mathbb P\Big(X>\tfrac{T}{2}\ \Big|\ T=t\Big)=\frac{t}{2P_2}=\frac{601{,}392}{897{,}6}`,W],
 f_q_big:[String.raw`q=\mathbb P(T>\tau)=\frac{(P_1+P_2-\tau)^2}{2P_1P_2}`,N],
};
const E={};
(async()=>{
 const br=await chromium.launch();const p=await br.newPage({deviceScaleFactor:3});
 require('fs').writeFileSync('mj.html',`<html><head><script>window.MathJax={svg:{fontCache:'local'},startup:{typeset:false},options:{enableAssistiveMml:false}}</script><script src="tex-svg.js"></script></head><body style="margin:0;background:transparent"><style>mjx-assistive-mml{display:none!important}</style><div id="box" style="display:inline-block;padding:6px;font-size:44px;font-family:Calibri,Carlito"></div></body></html>`);await p.goto('file://'+process.cwd()+'/mj.html');
 await p.waitForFunction(()=>window.MathJax&&MathJax.tex2svg);
 const meta={};
 for(const [k,[tex,col]] of Object.entries(F)){
  await p.evaluate(([tex,col])=>{const b=document.getElementById('box');b.innerHTML='';b.style.color=col;b.appendChild(MathJax.tex2svg(tex,{display:true}));b.querySelector('mjx-container').style.margin='0'},[tex,col]);
  const el=await p.$('#box');const bb=await el.boundingBox();await el.screenshot({path:`r/${k}.png`,omitBackground:true});meta[k]=[bb.width,bb.height];
 }
 for(const [k,e] of Object.entries(E)){
  await p.evaluate(e=>{const b=document.getElementById('box');b.style.color='#000';b.innerHTML=`<span style="font-family:'Noto Color Emoji';font-size:120px;line-height:1">${e}</span>`},e);
  const el=await p.$('#box span');const bb=await el.boundingBox();await el.screenshot({path:`r/${k}.png`,omitBackground:true});meta[k]=[bb.width,bb.height];
 }
 fs.writeFileSync('r/meta_w.json',JSON.stringify(meta));await br.close();console.log(Object.keys(meta).length)})();
