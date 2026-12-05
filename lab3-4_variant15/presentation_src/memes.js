const {chromium}=require('playwright');const fs=require('fs');
const F='file://'+process.cwd()+'/node_modules/@fontsource/';
const ff=(fam,pkg,w)=>['latin','cyrillic'].map(sub=>`@font-face{font-family:'${fam}';font-weight:${w};src:url('${F}${pkg}/files/${pkg}-${sub}-${w}-normal.woff2')}`).join('');
const CSS=`<style>${ff('Lobster','lobster',400)}${ff('Unbounded','unbounded',700)}${ff('Rubik','rubik',500)}${ff('Rubik','rubik',700)}${ff('Rubik','rubik',800)}
*{box-sizing:border-box;margin:0}body{background:transparent;font-family:Rubik;color:#1E3A5F}
.e{font-family:'Noto Color Emoji';line-height:1}
.meme{border-radius:28px;overflow:hidden;background:#fff;border:5px solid #1E3A5F;box-shadow:0 14px 0 rgba(30,58,95,.15)}
.cap{font-family:Unbounded;font-weight:700;letter-spacing:0;text-transform:uppercase}
</style>`;
const pages={
 m_expect:`<div class="meme" style="width:1200px;display:grid;grid-template-columns:1fr 1fr">
   <div style="background:#E3F0FA;padding:28px 28px 34px;text-align:center"><div class="cap" style="font-size:46px;color:#1E3A5F">Ожидание</div><div class="e" style="font-size:190px;margin:18px 0">🧐</div><div style="font-size:36px;font-weight:700;line-height:1.2">«по T сразу видно,<br>какой приёмник тормозит»</div></div>
   <div style="background:#FBE3E7;padding:28px 28px 34px;text-align:center;border-left:5px solid #1E3A5F"><div class="cap" style="font-size:46px;color:#C8374A">Реальность</div><div class="e" style="font-size:190px;margin:18px 0">🫠</div><div style="font-size:36px;font-weight:700;line-height:1.2">131,57 + 371,92 =<br>371,92 + 131,57</div></div></div>`,
 m_drake:`<div class="meme" style="width:1000px">
   ${[['🙅‍♀️','#FBE3E7','«Это же радиоприёмники — значит, независимы по определению»'],['💁‍♀️','#E2F2E8','«Независимы, потому что фазы окон разыгрываются заново и независимо перед каждым опытом»']].map(([e,bg,t],i)=>`<div style="display:grid;grid-template-columns:300px 1fr;${i?'border-top:5px solid #1E3A5F':''}"><div style="background:${bg};display:grid;place-items:center;padding:26px"><span class="e" style="font-size:190px">${e}</span></div><div style="padding:30px 40px;display:flex;align-items:center;font-size:40px;font-weight:700;line-height:1.25;border-left:5px solid #1E3A5F">${t}</div></div>`).join('')}</div>`,
 m_brain:`<div class="meme" style="width:1500px">
   ${[['Ускорить тот, что «кажется медленным» по журналу T',90,'#F3F6F9',0],['Подключить датчик B и сравнить средние стадий',115,'#E6EFF7',.25],['Посчитать свёрткой q₀, q₁, q₂ при общем пороге τ',140,'#D5E6F4',.55],['Проверить прогноз на одних и тех же 120 парах и не путать частоту с вероятностью',165,'#FFF1C9',1]].map(([t,s,bg,g],i)=>`<div style="display:grid;grid-template-columns:1fr 360px;${i?'border-top:5px solid #1E3A5F':''}"><div style="padding:30px 44px;display:flex;align-items:center;font-size:42px;font-weight:${i==3?800:700};line-height:1.2;background:#fff">${t}</div><div style="background:radial-gradient(circle, rgba(255,214,90,${g}) 0%, ${bg} 70%);display:grid;place-items:center;height:200px;border-left:5px solid #1E3A5F"><span class="e" style="font-size:${s}px;filter:drop-shadow(0 0 ${g*30}px rgba(255,200,60,${g}))">${i==3?'🌟':'🧠'}</span></div></div>`).join('')}</div>`,
 m_dice:`<div class="meme" style="width:900px">
   ${[['🎲','#FBE3E7','Один проход','от 0 до 1203 мс — как повезёт с окнами'],['🎄','#E2F2E8','Среднее 100 проходов','стоит ровно, как ёлка: ±25 мс']].map(([e,bg,h,t],i)=>`<div style="display:grid;grid-template-columns:240px 1fr;${i?'border-top:5px solid #1E3A5F':''}"><div style="background:${bg};display:grid;place-items:center;padding:22px"><span class="e" style="font-size:150px">${e}</span></div><div style="padding:24px 36px;border-left:5px solid #1E3A5F;display:flex;flex-direction:column;justify-content:center"><div style="font-size:44px;font-weight:800">${h}</div><div style="font-size:34px;font-weight:500;color:#5B6B7C;margin-top:6px">${t}</div></div></div>`).join('')}</div>`,
 m_nobody:`<div class="meme" style="width:1000px;padding:44px 52px;font-size:42px;line-height:1.45">
   <div style="display:flex;align-items:center;gap:22px;margin-bottom:22px"><span class="e" style="font-size:90px">🎁</span><div><div style="font-weight:800;font-size:40px">Условная плотность</div><div style="color:#7B8794;font-size:32px">@f_X|T · 31 дек.</div></div></div>
   <div style="font-weight:500">Никто:</div><div style="font-weight:500;color:#7B8794">Абсолютно никто:</div><div style="font-weight:500;margin-top:14px">Я при T = 601 мс:</div><div style="font-weight:800;color:#C8374A;margin-top:6px">«я просто равномерная на (152,6; 601,4), отстаньте» 🙃</div></div>`,
 m_final:`<div class="meme" style="width:1000px;background:linear-gradient(160deg,#FFF1C9,#FBE3E7);text-align:center;padding:30px 40px 40px">
   <div class="cap" style="font-size:40px;line-height:1.2;color:#1E3A5F">Когда стенд написал<br><span style="color:#C8374A">«Условная вероятность проверена»</span></div>
   <div class="e" style="font-size:230px;margin:26px 0 14px">🥂</div><div class="cap" style="font-size:40px;color:#1E3A5F">P = 0,67 с первой попытки</div></div>`,
 t_hero:`<div style="font-family:Lobster;font-size:190px;color:#fff;line-height:1;padding:10px 20px 30px;text-shadow:0 6px 0 #C8374A, 0 0 40px rgba(255,214,110,.45)">Две стадии</div>`,
 t_thanks:`<div style="font-family:Lobster;font-size:170px;color:#fff;line-height:1;padding:10px 20px 30px;text-shadow:0 6px 0 #C8374A, 0 0 40px rgba(255,214,110,.45)">Спасибо!</div>`,
};
for(const n of ['01','02','03','04']) pages['n_'+n]=`<div style="font-family:Lobster;font-size:300px;color:#F4C64E;line-height:1;padding:10px 30px 40px;text-shadow:0 8px 0 #9E2236">${n}</div>`;
(async()=>{const br=await chromium.launch();const p=await br.newPage({deviceScaleFactor:2});const meta={};
for(const [k,html] of Object.entries(pages)){fs.writeFileSync('tmp.html',`<html><head>${CSS}</head><body><div id="w" style="display:inline-block;padding:${k.startsWith('m_')?'4px 4px 18px':'0'}">${html}</div></body></html>`);
 await p.goto('file://'+process.cwd()+'/tmp.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
 const el=await p.$('#w');const bb=await el.boundingBox();await el.screenshot({path:`r/${k}.png`,omitBackground:true});meta[k]=[bb.width,bb.height];}
fs.writeFileSync('r/meta_m.json',JSON.stringify(meta));await br.close();console.log(meta)})();
