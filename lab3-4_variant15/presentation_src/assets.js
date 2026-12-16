// Renders all PNG assets for the Welcome Winter deck: formulas, memes, icons, charts (template palette)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const V3 = '/tmp/claude-0/s/154945938554/scratchpad/v3';
const OUT = path.join(__dirname, 'a');
fs.mkdirSync(OUT, { recursive: true });
const D = JSON.parse(fs.readFileSync('/home/user/video/lab3-4_variant15/code/sim.json'));
const P1 = 753.984, P2 = 448.8, ET = (P1 + P2) / 2;
const NAVY = '#212D35', SLATE = '#567185', SKY = '#8BB6C5', ICE = '#BDD5DC', RED = '#CD5E62', BEIGE = '#D1C4B0';
const AX = '#567185', GRID = 'rgba(86,113,133,.16)';
const f1 = v => (+v).toFixed(1);

// ---------------- formulas ----------------
const F = {
  model: 'X \\sim U(0,\\,P_1), \\qquad Y \\sim U(0,\\,P_2)',
  joint: 'f_{X,Y}(x,y) = \\dfrac{1}{P_1P_2}, \\quad (x,y)\\in[0,P_1]\\times[0,P_2]',
  et: '\\mathbb{E}\\,T = \\dfrac{P_1+P_2}{2} = 601{,}39\\ \\text{мс}',
  jac: '(X,Y)\\to(X,T):\\quad |J| = \\left|\\det\\begin{pmatrix}1&0\\\\-1&1\\end{pmatrix}\\right| = 1',
  cond: 'f_{X\\mid T}(x\\mid t) = \\dfrac{1}{\\min(t,P_1) - \\max(0,\\,t-P_2)}',
  p67: '\\mathbb{P}\\!\\left(X > \\tfrac{T}{2} \\,\\middle|\\, T = t\\right) = \\dfrac{t}{2P_2} = \\dfrac{601{,}392}{897{,}6} \\approx 0{,}67',
  conv: 'f_T(t) = \\displaystyle\\int_{-\\infty}^{\\infty} f_X(x)\\,f_Y(t-x)\\,dx',
  trap: 'f_T(t) = \\begin{cases} \\dfrac{t}{P_1P_2}, & 0 \\le t \\le P_2,\\\\[8pt] \\dfrac{1}{P_1}, & P_2 \\le t \\le P_1,\\\\[8pt] \\dfrac{P_1+P_2-t}{P_1P_2}, & P_1 \\le t \\le P_1+P_2. \\end{cases}',
  q: 'q = \\mathbb{P}(T>\\tau) = \\dfrac{(P_1+P_2-\\tau)^2}{2P_1P_2}',
  q0: 'q_0 = \\dfrac{270{,}63^2}{2\\cdot 753{,}984\\cdot 448{,}8} = 0{,}108',
  musig: '\\mu = 601{,}39, \\qquad \\sigma = \\sqrt{\\dfrac{P_1^2+P_2^2}{12}} = 253{,}30',
  clt: '\\overline{T}_{100} \\approx N\\!\\left(\\mu,\\ \\tfrac{\\sigma^2}{100}\\right), \\qquad \\tfrac{\\sigma}{10} = 25{,}33',
  phi: '\\mathbb{P}\\!\\left(\\overline{T}_{100} \\le 1{,}04\\mu\\right) \\approx \\Phi\\!\\left(\\dfrac{625{,}45-601{,}39}{25{,}33}\\right) = \\Phi(0{,}9497) = 0{,}829',
};

// ---------------- memes ----------------
const M = (f) => `file://${V3}/memes_raw/${f}`;
function meme(file, w, ratio, caps) {
  const h = w * ratio;
  let s = `<div class="meme" style="width:${w}px;height:${h}px"><img src="${M(file)}">`;
  for (const c of caps) s += `<div class="mt ${c.st || 'impact'}" style="left:${c.x * 100}%;top:${c.y * 100}%;width:${c.w * 100}%;height:${c.h * 100}%;font-size:${(c.fs * w).toFixed(1)}px;${c.css || ''}"><span>${c.t}</span></div>`;
  return s + '</div>';
}
const MEMES = {
  odns: meme('1bij.jpg', 560, 335 / 568, [
    { x: .03, y: .02, w: .94, h: .2, t: 'Нельзя просто так взять', fs: .07 },
    { x: .03, y: .76, w: .94, h: .22, t: 'и разделить T на X и Y', fs: .074 }]),
  drake: meme('30b1gx.jpg', 480, 1, [
    { x: .515, y: .03, w: .46, h: .44, t: 'Думать, что задержки на R1 и R2 связаны', fs: .054, st: 'plain' },
    { x: .515, y: .53, w: .46, h: .44, t: 'Фаза каждого окна разыгрывается заново: X и Y независимы', fs: .054, st: 'plain' }]),
  fine: meme('wxica.jpg', 600, 282 / 580, [
    { x: .02, y: .035, w: .47, h: .2, t: 'Риск опоздания&nbsp;10,8&nbsp;%', fs: .036 },
    { x: .638, y: .065, w: .29, h: .15, t: 'Всё нормально.', fs: .042, st: 'comic', css: 'background:#fff;border-radius:30px' }]),
  buttons: meme('1g8my4.jpg', 360, 908 / 600, [
    { x: .07, y: .125, w: .4, h: .08, t: 'Ускорить R1', fs: .06, css: 'transform:rotate(-11deg)' },
    { x: .43, y: .085, w: .38, h: .08, t: 'Ускорить R2', fs: .06, css: 'transform:rotate(-11deg)' },
    { x: .03, y: .86, w: .94, h: .12, t: 'мы до свёртки', fs: .085 }]),
  pigeon: meme('1o00in.jpg', 480, 1425 / 1587, [
    { x: .52, y: .02, w: .46, h: .17, t: 'среднее 100 проходов', fs: .052, st: 'label' },
    { x: .05, y: .2, w: .42, h: .12, t: 'мы', fs: .07, st: 'label' },
    { x: .02, y: .83, w: .96, h: .15, t: 'Это нормальное распределение?', fs: .062 }]),
  doge: meme('43a45p.png', 520, 720 / 937, [
    { x: .01, y: .72, w: .48, h: .27, t: 'Среднее 100 проходов: разброс 25 мс', fs: .048, st: 'plain' },
    { x: .51, y: .72, w: .48, h: .27, t: 'Один проход: разброс 253 мс', fs: .048, st: 'plain' }]),
  leo: meme('39t1o.jpg', 540, 400 / 600, [
    { x: .03, y: .02, w: .94, h: .2, t: 'Когда стенд выдал 0,837', fs: .068 },
    { x: .03, y: .78, w: .94, h: .2, t: 'а ЦПТ обещала 0,829', fs: .068 }]),
};
const MEMECAP = {
  odns: 'главный вывод этапа 1', drake: 'основа модели', fine: 'каждое девятое сообщение — после порога',
  buttons: 'спойлер: ответ справа', pigeon: 'спойлер: да, почти', doge: 'ЗБЧ в одной картинке', leo: 'за удачную защиту!',
};
const MEMEROT = { odns: -2, drake: 2, fine: -2, buttons: 2, pigeon: -2, doge: 2, leo: -2 };

// ---------------- flat icons (template palette) ----------------
const ICONS = {
  envelope: `<svg viewBox="0 0 300 300" width="300" height="300"><g transform="translate(150 160) rotate(-8)">
    <rect x="-110" y="-72" width="220" height="144" rx="14" fill="${SKY}"/>
    <path d="M-110 -58 L0 22 L110 -58 L110 -72 L-110 -72Z" fill="${SLATE}"/>
    <path d="M-110 72 L-30 0 M110 72 L30 0" stroke="${ICE}" stroke-width="8" fill="none"/>
    <circle cx="0" cy="20" r="26" fill="${RED}"/><path d="M-9 16 a7 7 0 0 1 9 -6 a7 7 0 0 1 9 6 q0 9 -9 17 q-9 -8 -9 -17z" fill="#fff"/></g>
    <path d="M18 92 h48 M6 116 h52 M24 140 h36" stroke="${SLATE}" stroke-width="9" stroke-linecap="round"/></svg>`,
  tower: (c) => `<svg viewBox="0 0 300 300" width="300" height="300">
    <path d="M150 70 L98 270 M150 70 L202 270 M118 190 L182 190 M108 230 L192 230 M128 140 L172 140 M118 190 L172 140 M182 190 L128 140 M108 230 L182 190 M192 230 L118 190" stroke="${SLATE}" stroke-width="10" stroke-linecap="round" fill="none"/>
    <rect x="80" y="262" width="140" height="16" rx="8" fill="${SLATE}"/>
    <circle cx="150" cy="62" r="17" fill="${c}"/>
    <path d="M112 38 a50 50 0 0 1 76 0 M96 16 a74 74 0 0 1 108 0" stroke="${c}" stroke-width="10" stroke-linecap="round" fill="none"/></svg>`,
  house: `<svg viewBox="0 0 300 300" width="300" height="300">
    <rect x="186" y="58" width="30" height="70" fill="${SLATE}"/><rect x="180" y="50" width="42" height="16" rx="6" fill="#fff"/>
    <rect x="62" y="140" width="176" height="128" fill="${BEIGE}"/>
    <path d="M40 150 L150 56 L260 150 Z" fill="${SLATE}"/>
    <path d="M40 150 L150 56 L260 150 L246 158 Q226 140 210 156 Q190 138 172 154 Q154 136 136 154 Q116 138 98 156 Q80 140 62 158 Z" fill="#fff" opacity=".95"/>
    <rect x="128" y="196" width="44" height="72" rx="6" fill="${RED}"/><circle cx="162" cy="234" r="4" fill="#fff"/>
    <rect x="80" y="176" width="34" height="34" rx="4" fill="${SKY}"/><rect x="186" y="176" width="34" height="34" rx="4" fill="${SKY}"/>
    <path d="M97 176 v34 M80 193 h34 M203 176 v34 M186 193 h34" stroke="#fff" stroke-width="4"/>
    <rect x="30" y="266" width="240" height="14" rx="7" fill="${ICE}"/></svg>`,
};

// ---------------- charts (light) ----------------
function frame(W, H, inner) {
  return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="Montserrat" style="display:block">
  <defs>
   <linearGradient id="gTrap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${SKY}" stop-opacity=".75"/><stop offset="1" stop-color="${SKY}" stop-opacity=".15"/></linearGradient>
  </defs>${inner}</svg>`;
}
function stage1(W = 560, H = 330) {
  const L = 46, R = 10, T = 16, B = 30, pw = W - L - R, ph = H - T - B, ymax = 1200;
  const Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const v of [0, 300, 600, 900, 1200]) {
    g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${GRID}"/>`;
    g += `<text x="${L - 8}" y="${Y(v) + 4}" fill="${AX}" font-size="11" text-anchor="end">${v}</text>`;
  }
  const n = D.pre.length, bw = pw / n;
  D.pre.forEach((v, i) => {
    const x = L + i * bw + bw * .18, w = bw * .64, fast = v < 600;
    g += `<rect x="${f1(x)}" y="${f1(Y(v))}" width="${f1(w)}" height="${f1(Y(0) - Y(v))}" rx="4" fill="${fast ? RED : SKY}"/>`;
    g += `<text x="${f1(x + w / 2)}" y="${Y(0) + 18}" fill="${AX}" font-size="11" text-anchor="middle">${i + 1}</text>`;
  });
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(600)}" y2="${Y(600)}" stroke="${NAVY}" stroke-width="2" stroke-dasharray="7 5"/>`;
  g += `<rect x="${L + 4}" y="${Y(600) - 24}" width="62" height="19" rx="9.5" fill="${NAVY}"/><text x="${L + 35}" y="${Y(600) - 10.5}" fill="#fff" font-size="11" font-weight="700" text-anchor="middle">600 мс</text>`;
  return frame(W, H, g);
}
function sensor(W = 560, H = 330) {
  const L = 52, R = 18, T = 6, B = 28, pw = W - L - R, ph = H - T - B, xmax = 1000;
  const X = v => L + pw * v / xmax;
  let g = '';
  for (const v of [0, 250, 500, 750, 1000]) {
    g += `<line x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${H - B}" stroke="${GRID}"/>`;
    g += `<text x="${X(v)}" y="${H - B + 18}" fill="${AX}" font-size="11" text-anchor="middle">${v}</text>`;
  }
  const n = D.post.length, bh = ph / n;
  D.post.forEach((p, i) => {
    const y = T + i * bh + bh * .17, h = bh * .66;
    g += `<text x="${L - 8}" y="${f1(y + h / 2 + 4)}" fill="${AX}" font-size="11" text-anchor="end">№ ${14 + i}</text>`;
    g += `<rect x="${X(0)}" y="${f1(y)}" width="${f1(X(p.x) - X(0))}" height="${f1(h)}" rx="4" fill="${RED}"/>`;
    g += `<rect x="${f1(X(p.x) + 2)}" y="${f1(y)}" width="${f1(Math.max(3, X(p.y) - X(0) - 2))}" height="${f1(h)}" rx="4" fill="${SLATE}"/>`;
    if (p.x > p.y) g += `<text x="${f1(X(p.t) + 8)}" y="${f1(y + h / 2 + 4)}" fill="${RED}" font-size="11" font-weight="800">X&gt;Y</text>`;
  });
  return frame(W, H, g);
}
function joint(W = 430, H = 300, showLine = true) {
  const L = 50, R = 26, T = 24, B = 44, t = ET;
  const s = Math.min((W - L - R) / 800, (H - T - B) / 480);
  const X = v => L + v * s, Y = v => H - B - v * s;
  let g = `<rect x="${X(0)}" y="${Y(P2)}" width="${P1 * s}" height="${P2 * s}" fill="${ICE}" fill-opacity=".45" stroke="${SLATE}" stroke-width="2"/>`;
  g += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(800)}" y2="${Y(0)}" stroke="${AX}" stroke-width="1.5"/><line x1="${X(0)}" y1="${Y(0)}" x2="${X(0)}" y2="${Y(500)}" stroke="${AX}" stroke-width="1.5"/>`;
  g += `<text x="${X(800) + 6}" y="${Y(0) + 5}" fill="${NAVY}" font-size="15" font-style="italic">x</text><text x="${X(0) - 8}" y="${Y(500) + 4}" fill="${NAVY}" font-size="15" font-style="italic" text-anchor="end">y</text>`;
  g += `<text x="${X(P1)}" y="${Y(0) + (showLine ? 34 : 17)}" fill="${AX}" font-size="11" text-anchor="middle">P₁ = 753,98</text>`;
  g += `<text x="${X(0) - 6}" y="${Y(P2) + 4}" fill="${AX}" font-size="11" text-anchor="end">P₂</text>`;
  if (showLine) {
    const xa = t - P2, xb = t, xm = t / 2;
    g += `<line x1="${X(t - 500)}" y1="${Y(500)}" x2="${X(t)}" y2="${Y(0)}" stroke="${NAVY}" stroke-width="1" stroke-dasharray="4 4" opacity=".5"/>`;
    g += `<line x1="${X(xa)}" y1="${Y(t - xa)}" x2="${X(xm)}" y2="${Y(t - xm)}" stroke="${SLATE}" stroke-width="6" stroke-linecap="round"/>`;
    g += `<line x1="${X(xm)}" y1="${Y(t - xm)}" x2="${X(xb)}" y2="${Y(0)}" stroke="${RED}" stroke-width="6" stroke-linecap="round"/>`;
    g += `<circle cx="${X(xm)}" cy="${Y(t - xm)}" r="5.5" fill="#fff" stroke="${NAVY}" stroke-width="2"/>`;
    for (const [v, c, lab] of [[xa, SLATE, '152,6'], [xm, NAVY, 't/2'], [xb, RED, '601,4']]) {
      g += `<line x1="${X(v)}" y1="${Y(t - v)}" x2="${X(v)}" y2="${Y(0)}" stroke="${c}" stroke-dasharray="3 4" stroke-width="1.3"/>`;
      g += `<text x="${X(v)}" y="${Y(0) + 17}" fill="${c}" font-size="11" font-weight="700" text-anchor="middle">${lab}</text>`;
    }
    g += `<text x="${X(t - 500) + 10}" y="${Y(500) + 20}" fill="${NAVY}" font-size="13" font-style="italic">x + y = t</text>`;
  } else {
    g += `<text x="${X(P1 / 2)}" y="${Y(P2 / 2) + 6}" fill="${NAVY}" font-size="16" font-weight="600" text-anchor="middle">f = 1 / (P₁P₂)</text>`;
  }
  return frame(W, H, g);
}
function trap(o = {}) {
  const W = o.W || 520, H = o.H || 300, L = 30, R = 14, T = o.tau ? 34 : 26, B = 36, pw = W - L - R, ph = H - T - B;
  const xmax = 1300, ymax = 0.0016, e = P1 + P2;
  const X = v => L + pw * v / xmax, Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const v of [0, 250, 500, 750, 1000, 1250]) {
    g += `<line x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${H - B}" stroke="${GRID}"/>`;
    g += `<text x="${X(v)}" y="${H - B + 17}" fill="${AX}" font-size="11" text-anchor="middle">${v}</text>`;
  }
  g += `<text x="${W - R}" y="${H - 3}" fill="${AX}" font-size="10" text-anchor="end">t, мс</text>`;
  const pts = [[0, 0], [P2, 1 / P1], [P1, 1 / P1], [e, 0]];
  const d = pts.map((p, i) => (i ? 'L' : 'M') + f1(X(p[0])) + ' ' + f1(Y(p[1]))).join('');
  g += `<path d="${d}Z" fill="url(#gTrap)"/>`;
  if (o.tau) {
    const ft = (e - o.tau) / (P1 * P2);
    g += `<path d="M${X(o.tau)} ${Y(0)}L${X(o.tau)} ${Y(ft)}L${X(e)} ${Y(0)}Z" fill="${RED}" fill-opacity=".75"/>`;
  }
  g += `<path d="${d}" fill="none" stroke="${SLATE}" stroke-width="3" stroke-linejoin="round"/>`;
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="${AX}" stroke-width="1.5"/>`;
  if (o.labels) {
    for (const [v, lab, c] of [[P2, 'P₂ = 448,8', SLATE], [P1, 'P₁ = 753,98', RED]]) {
      g += `<line x1="${X(v)}" x2="${X(v)}" y1="${Y(0)}" y2="${Y(1 / P1)}" stroke="${c}" stroke-dasharray="4 4" stroke-width="1.5"/>`;
      g += `<text x="${X(v)}" y="${Y(1 / P1) - 9}" fill="${c}" font-size="12" font-weight="700" text-anchor="middle">${lab}</text>`;
    }
    g += `<text x="${X((P1 + P2) / 2 - 5)}" y="${Y(1 / P1) + 22}" fill="${NAVY}" font-size="12" font-weight="600" text-anchor="middle">плато 1/P₁</text>`;
  }
  if (o.tau) {
    g += `<line x1="${X(o.tau)}" x2="${X(o.tau)}" y1="${T - 4}" y2="${Y(0)}" stroke="${NAVY}" stroke-width="2" stroke-dasharray="6 4"/>`;
    g += `<rect x="${X(o.tau) - 48}" y="${T - 28}" width="96" height="21" rx="10.5" fill="${NAVY}"/><text x="${X(o.tau)}" y="${T - 13.5}" fill="#fff" font-size="11.5" font-weight="700" text-anchor="middle">τ = 932,16</text>`;
    g += `<text x="${X(1110)}" y="${Y(0.00026)}" fill="${RED}" font-size="13" font-weight="800" text-anchor="middle">q₀</text>`;
  }
  return frame(W, H, g);
}
const npdf = (x, m, s) => Math.exp(-((x - m) ** 2) / (2 * s * s)) / (s * Math.sqrt(2 * Math.PI));
function hist(vals, sd, o = {}) {
  const W = o.W || 520, H = o.H || 300, L = o.L ?? 16, R = 10, T = o.bLabel ? 32 : 12, B = 28, pw = W - L - R, ph = H - T - B;
  const lo = o.lo, hi = o.hi, bins = o.bins, bw = (hi - lo) / bins, mu = ET, b = 625.448;
  const cnt = new Array(bins).fill(0);
  for (const v of vals) { const k = Math.floor((v - lo) / bw); if (k >= 0 && k < bins) cnt[k]++; }
  const dens = cnt.map(c => c / (vals.length * bw));
  const ymax = o.ymax || Math.max(...dens, npdf(mu, mu, sd)) * 1.1;
  const X = v => L + pw * (v - lo) / (hi - lo), Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const t of o.ticks) {
    g += `<line x1="${X(t)}" x2="${X(t)}" y1="${T}" y2="${H - B}" stroke="${GRID}"/>`;
    g += `<text x="${X(t)}" y="${H - B + 17}" fill="${AX}" font-size="${o.fs || 11}" text-anchor="middle">${t}</text>`;
  }
  dens.forEach((d, i) => {
    const x = X(lo + i * bw), w = X(lo + (i + 1) * bw) - x, inB = lo + (i + 1) * bw <= b + 1e-9;
    g += `<rect x="${f1(x + 1)}" y="${f1(Y(d))}" width="${f1(Math.max(1, w - 2))}" height="${f1(Y(0) - Y(d))}" rx="2" fill="${inB ? SLATE : SKY}"/>`;
  });
  let d = '';
  for (let k = 0; k <= 200; k++) { const x = lo + (hi - lo) * k / 200; d += (k ? 'L' : 'M') + f1(X(x)) + ' ' + f1(Y(npdf(x, mu, sd))); }
  g += `<path d="${d}" fill="none" stroke="${RED}" stroke-width="${o.lw || 3}"/>`;
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="${AX}" stroke-width="1.5"/>`;
  g += `<line x1="${X(b)}" x2="${X(b)}" y1="${T - 2}" y2="${Y(0)}" stroke="${NAVY}" stroke-width="1.8" stroke-dasharray="6 4"/>`;
  if (o.bLabel) g += `<rect x="${X(b) - 50}" y="${T - 27}" width="100" height="21" rx="10.5" fill="${NAVY}"/><text x="${X(b)}" y="${T - 12.5}" fill="#fff" font-size="11.5" font-weight="700" text-anchor="middle">b = 625,45</text>`;
  return frame(W, H, g);
}

const CHARTS = {
  ch_stage1: stage1(),
  ch_sensor: sensor(),
  ch_joint: joint(430, 300, false),
  ch_cond: joint(430, 320, true),
  ch_trap: trap({ W: 500, H: 300, labels: true }),
  ch_tail: trap({ W: 500, H: 300, tau: 1.55 * ET }),
  ch_clt: hist(D.batches['100'], 25.33, { W: 470, H: 300, lo: 520, hi: 690, bins: 17, ticks: [520, 560, 600, 640, 680], bLabel: true }),
  ch_n5: hist(D.batches['5'], 113.28, { W: 250, H: 150, lo: 250, hi: 950, bins: 28, ticks: [300, 600, 900], ymax: 0.0175, fs: 10, lw: 2.2 }),
  ch_n20: hist(D.batches['20'], 56.64, { W: 250, H: 150, lo: 250, hi: 950, bins: 28, ticks: [300, 600, 900], ymax: 0.0175, fs: 10, lw: 2.2 }),
  ch_n100: hist(D.batches['100'], 25.33, { W: 250, H: 150, lo: 250, hi: 950, bins: 28, ticks: [300, 600, 900], ymax: 0.0175, fs: 10, lw: 2.2 }),
};

const css = `
@import url('file://${V3}/node_modules/@fontsource/montserrat/400.css');
@import url('file://${V3}/node_modules/@fontsource/montserrat/500.css');
@import url('file://${V3}/node_modules/@fontsource/montserrat/600.css');
@import url('file://${V3}/node_modules/@fontsource/montserrat/700.css');
@import url('file://${V3}/node_modules/@fontsource/montserrat/800.css');
@import url('file://${V3}/node_modules/@fontsource/oswald/700.css');
@import url('file://${V3}/node_modules/@fontsource/oswald/600.css');
@import url('file://${V3}/node_modules/@fontsource/caveat/700.css');
body{margin:0;background:transparent;font-family:Montserrat}
.item{display:inline-block;padding:30px;vertical-align:top}
.f{color:${NAVY};font-size:40px}
.f mjx-container{margin:0!important}
mjx-assistive-mml{display:none!important}
.meme{position:relative}
.meme img{position:absolute;left:0;top:0;width:100%;height:100%}
.mt{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;line-height:1.06}
.mt.impact{font-family:Oswald;font-weight:700;text-transform:uppercase;color:#fff;text-shadow:0 0 3px #000,2.5px 2.5px 0 #000,-2.5px 2.5px 0 #000,2.5px -2.5px 0 #000,-2.5px -2.5px 0 #000,0 2.5px 0 #000,0 -2.5px 0 #000,2.5px 0 0 #000,-2.5px 0 0 #000}
.mt.plain{font-family:Montserrat;font-weight:700;color:#141414;line-height:1.2}
.mt.comic{font-family:Caveat;font-weight:700;color:#111;text-transform:uppercase;line-height:1}
.mt.label{font-family:Oswald;font-weight:600;color:#fff;text-shadow:0 0 3px #000,2px 2px 0 #000,-2px 2px 0 #000,2px -2px 0 #000,-2px -2px 0 #000}
.pol{background:#fff;padding:12px 12px 0;border-radius:4px;box-shadow:0 14px 30px rgba(33,45,53,.22),0 3px 8px rgba(33,45,53,.12);position:relative}
.pol .tape{position:absolute;top:-15px;left:50%;width:130px;height:30px;margin-left:-65px;transform:rotate(-3deg);background:repeating-linear-gradient(-45deg,${RED} 0 11px,#fff 11px 22px);opacity:.92;box-shadow:0 2px 5px rgba(0,0,0,.15)}
.pcap{font-family:Montserrat;font-weight:600;font-size:17px;color:${SLATE};text-align:center;padding:9px 8px 11px}
`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 3 });
  const items = [];
  for (const [k, tex] of Object.entries(F)) items.push(`<div class="item"><div class="f" data-a id="${k}">\\(${tex}\\)</div></div>`);
  for (const [k, m] of Object.entries(MEMES)) items.push(`<div class="item" style="padding:50px"><div class="pol" data-a id="m_${k}" style="transform:rotate(${MEMEROT[k]}deg)"><i class="tape"></i>${m}<div class="pcap">${MEMECAP[k]}</div></div></div>`);
  items.push(`<div class="item"><div data-a id="i_env">${ICONS.envelope}</div></div>`);
  items.push(`<div class="item"><div data-a id="i_tw1">${ICONS.tower(RED)}</div></div>`);
  items.push(`<div class="item"><div data-a id="i_tw2">${ICONS.tower(SKY)}</div></div>`);
  items.push(`<div class="item"><div data-a id="i_house">${ICONS.house}</div></div>`);
  for (const [k, svg] of Object.entries(CHARTS)) items.push(`<div class="item"><div data-a id="${k}">${svg}</div></div>`);
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style>
  <script>window.MathJax={tex:{inlineMath:[['\\\\(','\\\\)']]},svg:{fontCache:'global'},options:{enableAssistiveMml:false},startup:{pageReady:()=>MathJax.startup.defaultPageReady().then(()=>{window.MJREADY=true})}};</script>
  <script src="file://${V3}/tex-svg.js"></script></head><body>${items.join('\n')}</body></html>`;
  fs.writeFileSync(path.join(__dirname, 'assets.html'), html);
  await p.goto('file://' + path.join(__dirname, 'assets.html'));
  await p.waitForFunction(() => window.MJREADY === true, null, { timeout: 90000 });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  const meta = {};
  const ids = await p.$$eval('[data-a]', els => els.map(e => e.id));
  for (const id of ids) {
    const el = await p.$('#' + id);
    // memes are rotated: screenshot the padded wrapper so the rotation and shadow are not cut
    const target = id.startsWith('m_') ? await el.evaluateHandle(e => e.parentElement) : el;
    const box = await target.boundingBox();
    await target.screenshot({ path: path.join(OUT, id + '.png'), omitBackground: true });
    meta[id] = { w: box.width, h: box.height };
  }
  fs.writeFileSync(path.join(OUT, 'meta.json'), JSON.stringify(meta, null, 1));
  console.log(Object.keys(meta).length, 'assets');
  await b.close();
})();
