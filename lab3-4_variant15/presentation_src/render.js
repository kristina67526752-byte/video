const {chromium}=require('playwright');const fs=require('fs');
const N='#1E3A5F', W='#FFFFFF';
const F={
 f_frac:[String.raw`\widehat F_T(600)=\frac{\#\{T_i<600\}}{13}=\frac{6}{13}\approx 0{,}4615`,N],
 f_amb:[String.raw`503{,}49=131{,}57+371{,}92=371{,}92+131{,}57`,N],
 f_laws:[String.raw`X\sim U(0,P_1),\qquad Y\sim U(0,P_2)`,N],
 f_joint:[String.raw`f_{X,Y}(x,y)=\begin{cases}\dfrac{1}{P_1P_2}, & 0\le x\le P_1,\ \ 0\le y\le P_2,\\[2mm] 0, & \text{иначе}\end{cases}`,N],
 f_jac:[String.raw`x=x,\ \ y=t-x,\qquad J=\det\begin{pmatrix}1&0\\-1&1\end{pmatrix}=1`,N],
 f_xt:[String.raw`f_{X,T}(x,t)=\frac{1}{P_1P_2},\qquad \max(0,\,t-P_2)\le x\le\min(t,\,P_1)`,N],
 f_cond:[String.raw`f_{X\mid T}(x\mid t)=\frac{1}{\min(t,P_1)-\max(0,\,t-P_2)}`,N],
 f_p67:[String.raw`\mathbb P\Big(X>\tfrac{T}{2}\ \Big|\ T=t\Big)=\frac{t-t/2}{P_2}=\frac{601{,}392}{897{,}6}`,N],
 f_conv:[String.raw`f_T(t)=\int f_X(x)\,f_Y(t-x)\,dx=\frac{1}{P_1P_2}\int_{\max(0,\,t-P_2)}^{\min(t,\,P_1)}dx`,N],
 f_trap:[String.raw`f_T(t)=\begin{cases}\dfrac{t}{P_1P_2}, & 0\le t\le P_2\\[2mm] \dfrac{1}{P_1}, & P_2\le t\le P_1\\[2mm] \dfrac{P_1+P_2-t}{P_1P_2}, & P_1\le t\le P_1+P_2\end{cases}`,N],
 f_q:[String.raw`q=\mathbb P(T>\tau)=\frac{(P_1+P_2-\tau)^2}{2P_1P_2},\qquad \tau=1{,}55\,\mathbb ET=932{,}16\ \text{мс}`,N],
 f_musig:[String.raw`\mu=\frac{P_1+P_2}{2}=601{,}39,\qquad \sigma=\sqrt{\frac{P_1^2+P_2^2}{12}}\approx 253{,}30\ \text{мс}`,N],
 f_clt:[String.raw`\mathbb P\big(\overline T_{100}\le 1{,}04\mu\big)\approx\Phi\!\left(\frac{625{,}45-601{,}39}{253{,}30/\sqrt{100}}\right)=\Phi(0{,}9497)`,N],
 f_tt:[String.raw`T=X+Y`,W],
};
const E={e_monocle:'🧐',e_melt:'🫠',e_no:'🙅‍♀️',e_yes:'💁‍♀️',e_gift:'🎁',e_brain:'🧠',e_star:'🌟',e_dice:'🎲',e_tree:'🎄',e_clink:'🥂',e_santa:'🎅',e_siren:'🚨',e_antenna:'📡',e_office:'🏢',e_snow:'⛄',e_party:'🎉',e_eyes:'👀',e_clock:'⏳'};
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
 fs.writeFileSync('r/meta.json',JSON.stringify(meta));await br.close();console.log(Object.keys(meta).length)})();
