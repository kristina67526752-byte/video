// Hand-made SVG charts styled for the dark deck
const { f1 } = require('./lib');
const AX = 'rgba(200,214,245,.55)', GRID = 'rgba(200,214,245,.13)';
const ru = (v, d = 0) => v.toFixed(d).replace('.', ',');

function frame(W, H, inner, defs = '') {
  return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="position:absolute;left:0;top:0;overflow:visible" font-family="Manrope">
  <defs>
   <linearGradient id="cGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE7A3"/><stop offset="1" stop-color="#D79A33"/></linearGradient>
   <linearGradient id="cIce" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9D4FF" stop-opacity=".9"/><stop offset="1" stop-color="#4C7FD0" stop-opacity=".55"/></linearGradient>
   <linearGradient id="cRed" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C21F3A"/><stop offset="1" stop-color="#FF6378"/></linearGradient>
   <linearGradient id="cGreen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#18885A"/><stop offset="1" stop-color="#4FE3A0"/></linearGradient>
   <linearGradient id="cGreenV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7DF0B9"/><stop offset="1" stop-color="#16875A"/></linearGradient>
   <linearGradient id="cRedV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF8A9A"/><stop offset="1" stop-color="#B5172F"/></linearGradient>
   <linearGradient id="cTrap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7FB8FF" stop-opacity=".55"/><stop offset="1" stop-color="#7FB8FF" stop-opacity=".03"/></linearGradient>
   <linearGradient id="cHist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8CC3FF" stop-opacity=".95"/><stop offset="1" stop-color="#3D6FC4" stop-opacity=".55"/></linearGradient>
   <filter id="cGlow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
   ${defs}
  </defs>${inner}</svg>`;
}

// Stage 1: 13 values of T with a 600 ms line
function stage1(pre, W = 960, H = 470) {
  const L = 78, R = 20, T = 30, B = 52, pw = W - L - R, ph = H - T - B, ymax = 1200;
  const Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const v of [0, 300, 600, 900, 1200]) {
    g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${GRID}"/>`;
    g += `<text x="${L - 14}" y="${Y(v) + 7}" fill="${AX}" font-size="19" text-anchor="end">${v}</text>`;
  }
  const n = pre.length, bw = pw / n;
  pre.forEach((v, i) => {
    const x = L + i * bw + bw * .2, w = bw * .6, fast = v < 600;
    g += `<rect x="${f1(x)}" y="${f1(Y(v))}" width="${f1(w)}" height="${f1(Y(0) - Y(v))}" rx="9" fill="url(#${fast ? 'cGold' : 'cIce'})" ${fast ? 'filter="url(#cGlow)"' : ''}/>`;
    g += `<text x="${f1(x + w / 2)}" y="${Y(0) + 32}" fill="${AX}" font-size="18" text-anchor="middle">${i + 1}</text>`;
  });
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(600)}" y2="${Y(600)}" stroke="#FF6B7D" stroke-width="3" stroke-dasharray="12 9"/>`;
  g += `<rect x="${L + 8}" y="${Y(1200) - 2}" width="0" height="0"/>`;
  return frame(W, H, g);
}

// Sensor B: 12 records, stacked horizontal X (red) + Y (green)
function sensor(post, W = 1000, H = 560) {
  const L = 92, R = 30, T = 10, B = 50, pw = W - L - R, ph = H - T - B, xmax = 1000;
  const X = v => L + pw * v / xmax;
  let g = '';
  for (const v of [0, 250, 500, 750, 1000]) {
    g += `<line x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${H - B}" stroke="${GRID}"/>`;
    g += `<text x="${X(v)}" y="${H - B + 34}" fill="${AX}" font-size="18" text-anchor="middle">${v}</text>`;
  }
  const n = post.length, bh = ph / n;
  post.forEach((p, i) => {
    const y = T + i * bh + bh * .18, h = bh * .64;
    g += `<text x="${L - 16}" y="${f1(y + h / 2 + 7)}" fill="${AX}" font-size="18" text-anchor="end">№ ${14 + i}</text>`;
    g += `<rect x="${X(0)}" y="${f1(y)}" width="${f1(X(p.x) - X(0))}" height="${f1(h)}" rx="7" fill="url(#cRed)"/>`;
    g += `<rect x="${f1(X(p.x) + 3)}" y="${f1(y)}" width="${f1(Math.max(4, X(p.y) - X(0) - 3))}" height="${f1(h)}" rx="7" fill="url(#cGreen)"/>`;
    if (p.x > p.y) g += `<circle cx="${f1(X(p.t) + 22)}" cy="${f1(y + h / 2)}" r="6" fill="#FFD27A"/>`;
  });
  return frame(W, H, g);
}

// Joint density rectangle, optionally with the line x+y=t and highlighted segment
function joint(P1, P2, t, W = 760, H = 520, showLine = true) {
  const L = 80, R = 40, T = 40, B = 70, pw = W - L - R, ph = H - T - B;
  const sx = pw / 800, sy = ph / 800 * (pw / ph) ; // keep equal scale in ms
  const s = Math.min(pw / 800, ph / 480);
  const X = v => L + v * s, Y = v => H - B - v * s;
  let g = '';
  g += `<rect x="${X(0)}" y="${Y(P2)}" width="${P1 * s}" height="${P2 * s}" fill="rgba(127,184,255,.16)" stroke="#8CC3FF" stroke-width="2.5" rx="4"/>`;
  // light hatching
  for (let k = -P2; k < P1; k += 40) {
    const x1 = Math.max(0, k), y1 = Math.max(0, -k), x2 = Math.min(P1, k + P2), y2 = x2 - k;
    g += `<line x1="${X(x1)}" y1="${Y(y1)}" x2="${X(x2)}" y2="${Y(y2)}" stroke="rgba(140,195,255,.10)" stroke-width="2"/>`;
  }
  // axes
  g += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(800)}" y2="${Y(0)}" stroke="${AX}" stroke-width="2"/>`;
  g += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(0)}" y2="${Y(500)}" stroke="${AX}" stroke-width="2"/>`;
  g += `<text x="${X(800) + 12}" y="${Y(0) + 8}" fill="#fff" font-size="24" font-style="italic" font-family="Playfair Display">x</text>`;
  g += `<text x="${X(0) - 20}" y="${Y(500) + 8}" fill="#fff" font-size="24" font-style="italic" font-family="Playfair Display" text-anchor="end">y</text>`;
  g += `<text x="${X(P1)}" y="${Y(0) + (showLine ? 58 : 34)}" fill="${AX}" font-size="19" text-anchor="middle">P₁ = 753,98</text>`;
  g += `<text x="${X(0) - 12}" y="${Y(P2) + 6}" fill="${AX}" font-size="19" text-anchor="end">P₂</text>`;
  g += `<text x="${X(0) - 12}" y="${Y(P2) + 28}" fill="${AX}" font-size="15" text-anchor="end">448,8</text>`;
  if (showLine) {
    const xa = Math.max(0, t - P2), xb = Math.min(t, P1), xm = t / 2;
    g += `<line x1="${X(t - 520)}" y1="${Y(520)}" x2="${X(t)}" y2="${Y(0)}" stroke="rgba(255,255,255,.35)" stroke-width="2" stroke-dasharray="8 8"/>`;
    g += `<line x1="${X(xa)}" y1="${Y(t - xa)}" x2="${X(xm)}" y2="${Y(t - xm)}" stroke="#8CC3FF" stroke-width="9" stroke-linecap="round"/>`;
    g += `<line x1="${X(xm)}" y1="${Y(t - xm)}" x2="${X(xb)}" y2="${Y(t - xb)}" stroke="#FFD27A" stroke-width="9" stroke-linecap="round" filter="url(#cGlow)"/>`;
    g += `<circle cx="${X(xm)}" cy="${Y(t - xm)}" r="9" fill="#fff"/>`;
    // projections
    g += `<line x1="${X(xa)}" y1="${Y(t - xa)}" x2="${X(xa)}" y2="${Y(0)}" stroke="#8CC3FF" stroke-dasharray="5 6" stroke-width="2"/>`;
    g += `<line x1="${X(xm)}" y1="${Y(t - xm)}" x2="${X(xm)}" y2="${Y(0)}" stroke="#fff" stroke-dasharray="5 6" stroke-width="2"/>`;
    g += `<line x1="${X(xb)}" y1="${Y(t - xb)}" x2="${X(xb)}" y2="${Y(0)}" stroke="#FFD27A" stroke-dasharray="5 6" stroke-width="2"/>`;
    g += `<text x="${X(xa)}" y="${Y(0) + 30}" fill="#8CC3FF" font-size="17" text-anchor="middle" font-weight="700">152,6</text>`;
    g += `<text x="${X(xm)}" y="${Y(0) + 30}" fill="#fff" font-size="17" text-anchor="middle" font-weight="700">t/2</text>`;
    g += `<text x="${X(xb)}" y="${Y(0) + 30}" fill="#FFD27A" font-size="17" text-anchor="middle" font-weight="700">601,4</text>`;
    g += `<text x="${X(t - 520) + 14}" y="${Y(520) + 34}" fill="#fff" font-size="22" font-family="Playfair Display" font-style="italic">x + y = t</text>`;
  } else {
    g += `<text x="${X(P1 / 2)}" y="${Y(P2 / 2) + 10}" fill="#fff" font-size="30" font-family="Playfair Display" font-style="italic" text-anchor="middle">f = 1 / (P₁P₂)</text>`;
  }
  return frame(W, H, g);
}

// Trapezoid density of T. variants: [{P1,P2,color,width,label}], tau line, shade tail of first
function trap(vars, o = {}) {
  const W = o.W || 900, H = o.H || 500, L = 80, R = 30, T = 30, B = 64, pw = W - L - R, ph = H - T - B;
  const xmax = 1300, ymax = o.ymax || 0.0019;
  const X = v => L + pw * v / xmax, Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const v of [0, 250, 500, 750, 1000, 1250]) {
    g += `<line x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${H - B}" stroke="${GRID}"/>`;
    g += `<text x="${X(v)}" y="${H - B + 34}" fill="${AX}" font-size="18" text-anchor="middle">${v}</text>`;
  }
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="${AX}" stroke-width="2"/>`;
  g += `<text x="${W - R}" y="${H - 6}" fill="${AX}" font-size="18" text-anchor="end">t, мс</text>`;
  vars.forEach((v, idx) => {
    const a = Math.min(v.P1, v.P2), b = Math.max(v.P1, v.P2), hgt = 1 / b, e = v.P1 + v.P2;
    const pts = [[0, 0], [a, hgt], [b, hgt], [e, 0]];
    const d = pts.map((p, i) => (i ? 'L' : 'M') + f1(X(p[0])) + ' ' + f1(Y(p[1]))).join('');
    if (idx === 0 && o.fill !== false) g += `<path d="${d}Z" fill="url(#cTrap)"/>`;
    if (idx === 0 && o.tau) {
      const tau = o.tau, ft = (e - tau) / (v.P1 * v.P2);
      g += `<path d="M${X(tau)} ${Y(0)}L${X(tau)} ${Y(ft)}L${X(e)} ${Y(0)}Z" fill="rgba(255,90,110,.55)" stroke="#FF6B7D" stroke-width="2"/>`;
    }
    g += `<path d="${d}" fill="none" stroke="${v.color}" stroke-width="${v.width || 4}" stroke-linejoin="round" ${idx === 0 ? 'filter="url(#cGlow)"' : ''} ${v.dash ? `stroke-dasharray="${v.dash}"` : ''}/>`;
  });
  if (o.tau) {
    g += `<line x1="${X(o.tau)}" x2="${X(o.tau)}" y1="${T - 6}" y2="${Y(0)}" stroke="#FFD27A" stroke-width="3" stroke-dasharray="10 8"/>`;
    g += `<rect x="${X(o.tau) - 78}" y="${T - 40}" width="156" height="36" rx="18" fill="#FFD27A"/><text x="${X(o.tau)}" y="${T - 15}" fill="#3A2405" font-size="19" font-weight="800" text-anchor="middle">τ = 932,16</text>`;
  }
  for (const [vx, vc] of (o.vlines || [])) { const v0 = vars[0], hh = Math.min(vx, v0.P1 + v0.P2 - vx, Math.min(v0.P1, v0.P2)) / (v0.P1 * v0.P2); g += `<line x1="${X(vx)}" x2="${X(vx)}" y1="${Y(0)}" y2="${Y(hh)}" stroke="${vc}" stroke-width="2.5" stroke-dasharray="6 7"/>`; }
  for (const m of (o.marks || [])) g += `<text x="${X(m[0])}" y="${Y(m[1]) + (m[3] || 0)}" fill="${m[4] || '#fff'}" font-size="${m[5] || 20}" font-weight="700" text-anchor="middle">${m[2]}</text>`;
  return frame(W, H, g);
}

// Grouped bars: theory vs frequency
function control(W = 900, H = 520) {
  const data = [['исходный', 0.1082, 12 / 120], ['R1 × 0,75', 0.0133, 1 / 120], ['R2 × 0,75', 0.0494, 7 / 120]];
  const L = 80, R = 20, T = 40, B = 70, pw = W - L - R, ph = H - T - B, ymax = 0.12;
  const Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const v of [0, .03, .06, .09, .12]) {
    g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${GRID}"/>`;
    g += `<text x="${L - 14}" y="${Y(v) + 7}" fill="${AX}" font-size="18" text-anchor="end">${ru(v, 2)}</text>`;
  }
  const gw = pw / 3;
  data.forEach(([lab, th, fr], i) => {
    const x0 = L + i * gw + gw * .16, bw = gw * .3;
    g += `<rect x="${x0}" y="${Y(th)}" width="${bw}" height="${Y(0) - Y(th)}" rx="10" fill="url(#cIce)"/>`;
    g += `<rect x="${x0 + bw + 10}" y="${Y(fr)}" width="${bw}" height="${Y(0) - Y(fr)}" rx="10" fill="url(#cGold)" filter="url(#cGlow)"/>`;
    g += `<text x="${x0 + bw / 2}" y="${Y(th) - 12}" fill="#A9D4FF" font-size="20" font-weight="800" text-anchor="middle">${ru(th, 3)}</text>`;
    g += `<text x="${x0 + bw * 1.5 + 10}" y="${Y(fr) - 12}" fill="#FFD98A" font-size="20" font-weight="800" text-anchor="middle">${ru(fr, 3)}</text>`;
    g += `<text x="${x0 + bw + 5}" y="${Y(0) + 38}" fill="#fff" font-size="21" font-weight="700" text-anchor="middle">${lab}</text>`;
  });
  return frame(W, H, g);
}

function normPdf(x, m, s) { return Math.exp(-((x - m) ** 2) / (2 * s * s)) / (s * Math.sqrt(2 * Math.PI)); }

// Histogram of batch means with normal curve
function hist(vals, mu, sd, o = {}) {
  const W = o.W || 900, H = o.H || 500, L = o.L ?? 70, R = 20, T = 30, B = 60, pw = W - L - R, ph = H - T - B;
  const lo = o.lo, hi = o.hi, bins = o.bins || 18, bw = (hi - lo) / bins;
  const cnt = new Array(bins).fill(0);
  for (const v of vals) { const k = Math.floor((v - lo) / bw); if (k >= 0 && k < bins) cnt[k]++; }
  const n = vals.length, dens = cnt.map(c => c / (n * bw));
  const ymax = o.ymax || Math.max(...dens, normPdf(mu, mu, sd)) * 1.12;
  const X = v => L + pw * (v - lo) / (hi - lo), Y = v => T + ph * (1 - v / ymax);
  let g = '';
  for (const t of (o.ticks || [])) {
    g += `<line x1="${X(t)}" x2="${X(t)}" y1="${T}" y2="${H - B}" stroke="${GRID}"/>`;
    g += `<text x="${X(t)}" y="${H - B + 32}" fill="${AX}" font-size="${o.fs || 18}" text-anchor="middle">${t}</text>`;
  }
  if (o.b) {
    g += `<rect x="${X(lo)}" y="${T}" width="${X(o.b) - X(lo)}" height="${ph}" fill="rgba(255,210,122,.07)"/>`;
  }
  dens.forEach((d, i) => {
    const x = X(lo + i * bw), w = X(lo + (i + 1) * bw) - x;
    const inB = o.b && (lo + (i + 1) * bw) <= o.b + 1e-9;
    g += `<rect x="${f1(x + 2)}" y="${f1(Y(d))}" width="${f1(w - 4)}" height="${f1(Y(0) - Y(d))}" rx="4" fill="${o.b ? (inB ? 'url(#cGold)' : 'url(#cHist)') : 'url(#cHist)'}"/>`;
  });
  let d = '';
  for (let k = 0; k <= 200; k++) { const x = lo + (hi - lo) * k / 200; d += (k ? 'L' : 'M') + f1(X(x)) + ' ' + f1(Y(normPdf(x, mu, sd))); }
  g += `<path d="${d}" fill="none" stroke="#FF6B7D" stroke-width="4" filter="url(#cGlow)"/>`;
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="${AX}" stroke-width="2"/>`;
  if (o.b) {
    g += `<line x1="${X(o.b)}" x2="${X(o.b)}" y1="${T - 4}" y2="${Y(0)}" stroke="#FFD27A" stroke-width="3" stroke-dasharray="10 8"/>`;
    if (o.bLabel) g += `<rect x="${X(o.b) - 88}" y="${T - 40}" width="176" height="36" rx="18" fill="#FFD27A"/><text x="${X(o.b)}" y="${T - 15}" fill="#3A2405" font-size="19" font-weight="800" text-anchor="middle">${o.bLabel}</text>`;
  }
  return frame(W, H, g);
}

module.exports = { stage1, sensor, joint, trap, control, hist, ru };
