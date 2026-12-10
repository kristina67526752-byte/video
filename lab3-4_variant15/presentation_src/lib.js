// Design system: backgrounds, decor, components. All output is HTML/SVG strings for a 1920x1080 slide.
const EM = c => `node_modules/@lobehub/fluent-emoji-3d/assets/${c}.webp`;
const MEME = f => `memes_raw/${f}`;

function rng(seed) {
  return () => {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const f1 = v => v.toFixed(1);

// ---------- gradients shared by decor SVGs ----------
const DEFS = `
<radialGradient id="gRed" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#FF9AA4"/><stop offset=".35" stop-color="#E3344B"/><stop offset=".8" stop-color="#8E0F24"/><stop offset="1" stop-color="#5A0614"/></radialGradient>
<radialGradient id="gGold" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#FFF4C8"/><stop offset=".35" stop-color="#F0BE57"/><stop offset=".8" stop-color="#A86F1C"/><stop offset="1" stop-color="#6B430B"/></radialGradient>
<radialGradient id="gIce" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#F2FAFF"/><stop offset=".35" stop-color="#7EC3FF"/><stop offset=".8" stop-color="#2A64B8"/><stop offset="1" stop-color="#143A78"/></radialGradient>
<radialGradient id="gGreen" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#C9FFE2"/><stop offset=".35" stop-color="#36B878"/><stop offset=".8" stop-color="#136243"/><stop offset="1" stop-color="#0A3A27"/></radialGradient>
<linearGradient id="gCap" x1="0" x2="1"><stop offset="0" stop-color="#8A6420"/><stop offset=".5" stop-color="#FFE7A3"/><stop offset="1" stop-color="#8A6420"/></linearGradient>
<radialGradient id="gGlowWarm"><stop offset="0" stop-color="#FFD98A" stop-opacity=".85"/><stop offset="1" stop-color="#FFD98A" stop-opacity="0"/></radialGradient>
<filter id="fBlur2"><feGaussianBlur stdDeviation="2"/></filter>
<filter id="fShadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000" flood-opacity=".45"/></filter>
`;

// glossy bauble (SVG) hanging from (x, y0) down to centre (x, y)
function bauble(x, y0, y, r, grad) {
  return `<line x1="${x}" y1="${y0}" x2="${x}" y2="${y - r - 8}" stroke="#E9C46A" stroke-width="1.6" opacity=".85"/>
  <circle cx="${x}" cy="${y}" r="${r}" fill="url(#${grad})"/>
  <ellipse cx="${x - r * .35}" cy="${y - r * .42}" rx="${r * .32}" ry="${r * .2}" fill="#fff" opacity=".55" transform="rotate(-30 ${x - r * .35} ${y - r * .42})"/>
  <rect x="${x - r * .28}" y="${y - r - 9}" width="${r * .56}" height="11" rx="3" fill="url(#gCap)"/>
  <circle cx="${x}" cy="${y - r - 11}" r="4" fill="none" stroke="#E9C46A" stroke-width="1.6"/>`;
}

// procedural fir branch, stem along +x from (0,0)
function branch(r, L, opts = {}) {
  const bend = opts.bend ?? L * 0.1;
  const nl = opts.nl ?? 46;
  const pt = t => [L * t, bend * t * t];
  const dir = t => { const dx = L, dy = 2 * bend * t; const n = Math.hypot(dx, dy); return [dx / n, dy / n]; };
  const darks = ['#0F3B28', '#134731', '#17553A', '#0C3021'];
  const lights = ['#1F6B47', '#25794F', '#2C8A5A', '#1B5E3F', '#348F60'];
  let back = '', front = '', snow = '';
  const N = Math.floor(L / 4.6);
  for (let i = 0; i < N; i++) {
    const t = 0.02 + 0.98 * i / N;
    const [x, y] = pt(t); const [dx, dy] = dir(t);
    for (const layer of [0, 1]) {
      for (const side of [-1, 1]) {
        const base = layer === 0 ? 78 : 52;
        const ang = (base + 14 * r()) * Math.PI / 180 * side;
        const len = nl * (1 - 0.6 * t) * (0.8 + 0.35 * r()) * (layer === 0 ? 1.08 : 0.92);
        const cx = dx * Math.cos(ang) - dy * Math.sin(ang), cy = dx * Math.sin(ang) + dy * Math.cos(ang);
        const x2 = x + cx * len, y2 = y + cy * len;
        const mx = x + cx * len * .5 + dx * len * .12, my = y + cy * len * .5 + dy * len * .12;
        const col = layer === 0 ? darks[Math.floor(r() * darks.length)] : lights[Math.floor(r() * lights.length)];
        const w = (layer === 0 ? 4.2 : 3.4) * (1 - 0.35 * t);
        const p = `<path d="M${f1(x)} ${f1(y)}Q${f1(mx)} ${f1(my)} ${f1(x2)} ${f1(y2)}" stroke="${col}" stroke-width="${w.toFixed(2)}" stroke-linecap="round" fill="none"/>`;
        if (layer === 0) back += p; else front += p;
        if (opts.snow && side === (opts.snowSide ?? -1) && layer === 1 && r() < 0.35) {
          snow += `<circle cx="${f1(x2)}" cy="${f1(y2)}" r="${(2 + 2.5 * r()).toFixed(1)}" fill="#fff" opacity="${(0.65 + 0.3 * r()).toFixed(2)}"/>`;
        }
      }
    }
  }
  const stem = `<path d="M0 0Q${L / 2} 0 ${L} ${bend}" stroke="#4A2E1A" stroke-width="4" fill="none" stroke-linecap="round"/>`;
  return back + stem + front + snow;
}

// a corner cluster of branches + baubles + berries. corner: tl, tr, bl, br
function firCorner(corner, seed = 1, scale = 1, extras = {}) {
  const r = rng(seed);
  const specs = extras.specs || [
    { a: 18, L: 430, b: 40 }, { a: 42, L: 360, b: 30 }, { a: 66, L: 300, b: 24 }, { a: 2, L: 330, b: 26 },
  ];
  let g = '';
  for (const s of specs) {
    g += `<g transform="rotate(${s.a})">${branch(r, s.L, { bend: s.b, snow: true, snowSide: -1 })}</g>`;
  }
  // ornaments hanging from the cluster (in local coords, before flip)
  const orn = extras.orn ?? [[250, 90, 150, 34, 'gRed'], [150, 150, 250, 26, 'gGold'], [330, 40, 95, 20, 'gIce']];
  let o = '';
  for (const [x, y0, y, rr, gr] of orn) o += bauble(x, y0, y, rr, gr);
  // berries
  let b = '';
  const berryAt = extras.berries ?? [[120, 70], [200, 40]];
  for (const [bx, by] of berryAt) {
    for (let k = 0; k < 4; k++) {
      const x = bx + (r() - .5) * 26, y = by + (r() - .5) * 22, rr = 7 + r() * 3;
      b += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(rr)}" fill="url(#gRed)"/><circle cx="${f1(x - rr * .3)}" cy="${f1(y - rr * .35)}" r="${f1(rr * .25)}" fill="#fff" opacity=".7"/>`;
    }
  }
  const sx = (corner === 'tr' || corner === 'br') ? -1 : 1;
  const sy = (corner === 'bl' || corner === 'br') ? -1 : 1;
  const tx = sx === 1 ? -40 : 1960, ty = sy === 1 ? -40 : 1120;
  // baubles must hang downwards even when the cluster is flipped vertically: keep them out of the flipped group
  const flipOrn = sy === -1 ? '' : `<g filter="url(#fShadow)">${o}</g>`;
  return `<g transform="translate(${tx} ${ty}) scale(${sx * scale} ${sy * scale})"><g filter="url(#fShadow)">${g}</g>${b}${flipOrn}</g>`;
}

function snowflake(x, y, s, op, rot = 0) {
  let arms = '';
  for (let i = 0; i < 6; i++) {
    arms += `<g transform="rotate(${i * 60})"><line x1="0" y1="0" x2="0" y2="${-s}"/><line x1="0" y1="${-s * .55}" x2="${s * .22}" y2="${-s * .75}"/><line x1="0" y1="${-s * .55}" x2="${-s * .22}" y2="${-s * .75}"/><line x1="0" y1="${-s * .3}" x2="${s * .15}" y2="${-s * .42}"/><line x1="0" y1="${-s * .3}" x2="${-s * .15}" y2="${-s * .42}"/></g>`;
  }
  return `<g transform="translate(${f1(x)} ${f1(y)}) rotate(${rot})" stroke="#fff" stroke-width="${Math.max(1.4, s / 14).toFixed(1)}" stroke-linecap="round" opacity="${op}">${arms}</g>`;
}

function garland(seed = 3, y0 = 0, sag = 70) {
  const r = rng(seed);
  const cols = ['#FFD27A', '#FF5C6E', '#62E3A0', '#8FD3FF', '#FFF0C9'];
  const swags = [[-60, 980], [980, 1990]];
  let wire = '', glow = '', bulbs = '';
  let ci = 0;
  for (const [a, b] of swags) {
    const yy = x => y0 + 18 + sag * Math.sin(Math.PI * (x - a) / (b - a));
    let d = '';
    for (let x = a; x <= b; x += 10) d += (x === a ? 'M' : 'L') + f1(x) + ' ' + f1(yy(x));
    wire += `<path d="${d}" stroke="#1D2A1F" stroke-width="2.6" fill="none"/>`;
    for (let x = a + 40; x < b - 20; x += 66) {
      const y = yy(x), c = cols[ci++ % cols.length];
      const slope = (yy(x + 1) - yy(x - 1)) / 2, ang = Math.atan(slope) * 180 / Math.PI;
      glow += `<circle cx="${f1(x)}" cy="${f1(y + 16)}" r="${30 + r() * 8}" fill="${c}" opacity=".32"/>`;
      bulbs += `<g transform="translate(${f1(x)} ${f1(y)}) rotate(${ang.toFixed(1)})"><rect x="-4.5" y="-2" width="9" height="9" rx="2" fill="#2E3B2F"/><ellipse cx="0" cy="17" rx="8" ry="12" fill="${c}"/><ellipse cx="-2.6" cy="13" rx="2.4" ry="4.5" fill="#fff" opacity=".75"/></g>`;
    }
  }
  return `<g filter="url(#fBlur12)">${glow}</g>${wire}${bulbs}`;
}

function drift(seed = 5, h = 150) {
  const r = rng(seed);
  const W = 1920, H = 1080;
  const hill = (base, amp, n, ph) => {
    let d = `M0 ${H}`;
    for (let x = 0; x <= W; x += 20) d += `L${x} ${f1(H - base - amp * Math.sin(x / W * Math.PI * n + ph) - amp * .4 * Math.sin(x / W * Math.PI * n * 2.3 + ph * 2))}`;
    return d + `L${W} ${H}Z`;
  };
  let sp = '';
  for (let i = 0; i < 70; i++) sp += `<circle cx="${f1(r() * W)}" cy="${f1(H - r() * h * .7)}" r="${(0.8 + r() * 1.8).toFixed(1)}" fill="#fff" opacity="${(0.5 + r() * .5).toFixed(2)}"/>`;
  return `<defs><linearGradient id="gSnowA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B5CCF0"/><stop offset="1" stop-color="#5E7FB8"/></linearGradient>
  <linearGradient id="gSnowB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#CFDDF3"/></linearGradient></defs>
  <path d="${hill(h * .95, h * .22, 3, .6)}" fill="url(#gSnowA)" opacity=".8"/>
  <path d="${hill(h * .6, h * .18, 2, 2.1)}" fill="url(#gSnowB)"/>${sp}`;
}

// Background: base gradient, aurora glows, bokeh, snow particles, snowflakes, optional garland/firs/drift
function bg(o = {}) {
  const r = rng(o.seed || 7);
  const W = 1920, H = 1080;
  let bokeh = '';
  const nb = o.bokeh ?? 26;
  for (let i = 0; i < nb; i++) {
    const s = 10 + Math.pow(r(), 2) * 90;
    const warm = r() < .65;
    const x = r() * W, y = (o.bokehTop ? r() * H * .55 : r() * H);
    const c = warm ? '255,214,140' : '170,210,255';
    bokeh += `<div class="bk" style="left:${f1(x)}px;top:${f1(y)}px;width:${f1(s)}px;height:${f1(s)}px;background:radial-gradient(circle,rgba(${c},${(0.25 + r() * .35).toFixed(2)}) 0%,rgba(${c},${(0.08 + r() * .12).toFixed(2)}) 60%,rgba(${c},0) 72%);filter:blur(${f1(1 + r() * 5)}px)"></div>`;
  }
  let snow = '';
  const ns = o.snow ?? 150;
  for (let i = 0; i < ns; i++) {
    const rr = Math.pow(r(), 3) * 3.4 + 0.7;
    snow += `<circle cx="${f1(r() * W)}" cy="${f1(r() * H)}" r="${rr.toFixed(2)}" fill="#fff" opacity="${(0.25 + r() * .6).toFixed(2)}"${rr > 2.6 ? ' filter="url(#fBlur2)"' : ''}/>`;
  }
  let flakes = '';
  for (const [x, y, s, op] of (o.flakes || [])) flakes += snowflake(x, y, s, op, r() * 30);
  const firs = (o.firs || []).map(([c, seed, sc, ex]) => firCorner(c, seed, sc, ex)).join('');
  return `<div class="bg ${o.tone || ''}"></div>
  <div class="aur" style="left:${o.aurX ?? 1150}px;top:${o.aurY ?? -260}px;width:900px;height:620px;background:radial-gradient(closest-side,rgba(64,140,255,.30),rgba(64,140,255,0));"></div>
  <div class="aur" style="left:${o.aur2X ?? -300}px;top:${o.aur2Y ?? 620}px;width:900px;height:640px;background:radial-gradient(closest-side,rgba(40,190,160,.16),rgba(40,190,160,0));"></div>
  <div class="aur" style="left:${o.aur3X ?? 600}px;top:${o.aur3Y ?? 300}px;width:900px;height:600px;background:radial-gradient(closest-side,rgba(130,90,255,.12),rgba(130,90,255,0));"></div>
  ${bokeh}
  <svg class="layer" viewBox="0 0 1920 1080"><defs>${DEFS}<filter id="fBlur12" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter></defs>
    ${snow}${flakes}
    ${o.drift ? drift(o.seed || 5, o.drift) : ''}
    ${firs}
    ${o.garland ? garland(o.seed || 3, o.garlandY || 0, o.sag || 60) : ''}
  </svg>`;
}

// 3D emoji image
function em(code, x, y, s, extra = '') {
  return `<img class="em" src="${EM(code)}" style="left:${x}px;top:${y}px;width:${s}px;height:${s}px;${extra}">`;
}
function glow(x, y, s, col = '255,206,120', a = .5) {
  return `<div class="glow" style="left:${x - s / 2}px;top:${y - s / 2}px;width:${s}px;height:${s}px;background:radial-gradient(closest-side,rgba(${col},${a}),rgba(${col},0))"></div>`;
}

// Ornament ball with a number
function orn(x, y, d, kind, text, fs) {
  const k = {
    red: ['#FF9AA6', '#D92B45', '#5E0818', '255,80,100'],
    green: ['#B8F5D3', '#22A36A', '#083F29', '60,220,150'],
    gold: ['#FFF3C2', '#E9B04A', '#6D460C', '255,200,100'],
    ice: ['#E9F6FF', '#4D97E8', '#0F2F66', '110,170,255'],
    navy: ['#9FB4E6', '#29468C', '#0B1736', '120,150,230'],
  }[kind];
  return `<div class="orn" style="left:${x}px;top:${y}px;width:${d}px;height:${d}px;--c1:${k[0]};--c2:${k[1]};--c3:${k[2]};--gl:${k[3]}">
    <i class="thread"></i><i class="cap"></i><b style="font-size:${fs || d * .27}px">${text}</b></div>`;
}

// Polaroid frame with candy-cane tape; inner is meme HTML of given width
function polaroid(x, y, w, inner, cap, rot = -3, tape = true) {
  return `<div class="pol" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${rot}deg)">
    ${tape ? '<i class="tape"></i>' : ''}<div class="pin">${inner}</div>${cap ? `<div class="pcap">${cap}</div>` : ''}</div>`;
}

// meme base: image with absolutely positioned captions in % coordinates
// caps: [{x,y,w,h, t, fs, st:'impact'|'plain'|'label', al}]
function meme(file, w, ratio, caps) {
  const h = w * ratio;
  let s = `<div class="meme" style="width:${w}px;height:${h}px"><img src="${MEME(file)}">`;
  for (const c of caps) {
    const style = `left:${c.x * 100}%;top:${c.y * 100}%;width:${c.w * 100}%;height:${c.h * 100}%;font-size:${(c.fs * w).toFixed(1)}px;${c.css || ''}`;
    s += `<div class="mt ${c.st || 'impact'}" style="${style}"><span>${c.t}</span></div>`;
  }
  return s + '</div>';
}

function head(eyebrow, title, o = {}) {
  return `<div class="head" style="left:${o.x ?? 120}px;top:${o.y ?? 92}px;width:${o.w ?? 1500}px">
    <div class="eyebrow">${eyebrow}</div><h1 class="t" style="${o.fs ? `font-size:${o.fs}px` : ''}">${title}</h1></div>`;
}
function foot(n, total, dark = true) {
  return `<div class="foot"><span>Две стадии · ФБИТ · вариант 15</span><span class="pg">${String(n).padStart(2, '0')}<em> / ${total}</em></span></div>`;
}

module.exports = { EM, MEME, rng, bg, em, glow, orn, polaroid, meme, head, foot, firCorner, snowflake, DEFS, f1 };
