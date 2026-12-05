// Illustrations as SVG strings
const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
const flake = (cx, cy, r, col = '#fff', op = .8, sw) => {
  let s = `<g stroke="${col}" stroke-opacity="${op}" stroke-width="${sw || Math.max(2, r / 6)}" stroke-linecap="round">`;
  for (let k = 0; k < 6; k++) { const a = Math.PI / 3 * k, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
    s += `<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}"/>`; const bx = cx + .6 * r * Math.cos(a), by = cy + .6 * r * Math.sin(a);
    for (const d of [-.6, .6]) s += `<line x1="${bx}" y1="${by}" x2="${bx + .32 * r * Math.cos(a + d)}" y2="${by + .32 * r * Math.sin(a + d)}"/>`; }
  return s + '</g>';
};
const leaf = (x, y, rot, len, col) => `<path transform="translate(${x},${y}) rotate(${rot})" d="M0,0 C${len*.25},${-len*.32} ${len*.75},${-len*.32} ${len},0 C${len*.75},${len*.32} ${len*.25},${len*.32} 0,0Z" fill="${col}"/>`;
const berry = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#C8374A"/><circle cx="${x-r*.35}" cy="${y-r*.35}" r="${r*.3}" fill="#fff" opacity=".55"/>`;
function sprig(tx, ty, rot, sc) {
  let s = `<g transform="translate(${tx},${ty}) rotate(${rot}) scale(${sc})"><path d="M0,0 C60,-10 120,-6 190,8" stroke="#2E4A6B" stroke-width="5" fill="none" stroke-linecap="round"/>`;
  for (const [x,y,r,l,c] of [[30,-4,-62,58,'#2E4A6B'],[48,-6,52,62,'#5C7FA3'],[82,-7,-58,64,'#5C7FA3'],[104,-6,50,66,'#2E4A6B'],[138,-2,-52,60,'#2E4A6B'],[160,2,46,56,'#5C7FA3']]) s += leaf(x,y,r,l,c);
  return s + berry(196,6,13) + berry(214,-12,11) + berry(212,22,10) + berry(228,6,8) + '</g>';
}
// fir tree with snow tips; base at (x,y), height h
function fir(x, y, h, c1 = '#1F6B4A', c2 = '#2E8A5E', snow = true) {
  const w = h * .62; let s = `<g><rect x="${x - h*.04}" y="${y - h*.1}" width="${h*.08}" height="${h*.12}" fill="#6B4630"/>`;
  const tiers = [[0, 1], [.28, .78], [.52, .55]];
  tiers.forEach(([o, k], i) => { const top = y - h * (.42 + o * 1.1), bw = w * k, by = y - h * .08 - o * h * .9;
    s += `<polygon points="${x},${top} ${x + bw / 2},${by} ${x - bw / 2},${by}" fill="${i % 2 ? c2 : c1}"/>`;
    if (snow) s += `<path d="M${x - bw * .5},${by} Q${x - bw * .25},${by - h * .05} ${x},${by - h*.01} Q${x + bw * .25},${by - h * .05} ${x + bw * .5},${by}" fill="#fff" opacity=".95"/>`; });
  return s + '</g>';
}
// lattice radio tower; base center (x,y) height h
function tower(x, y, h, light = '#F2545B', col = '#E9EEF5', glow = true) {
  const bw = h * .3, tw = h * .06, top = y - h * .82;
  let s = `<g stroke="${col}" stroke-width="${h * .018}" stroke-linecap="round" fill="none">`;
  s += `<line x1="${x - bw / 2}" y1="${y}" x2="${x - tw / 2}" y2="${top}"/><line x1="${x + bw / 2}" y1="${y}" x2="${x + tw / 2}" y2="${top}"/>`;
  const n = 6; for (let i = 0; i < n; i++) { const t0 = i / n, t1 = (i + 1) / n; const y0 = y - (y - top) * t0, y1 = y - (y - top) * t1;
    const w0 = bw / 2 - (bw / 2 - tw / 2) * t0, w1 = bw / 2 - (bw / 2 - tw / 2) * t1;
    s += `<line x1="${x - w0}" y1="${y0}" x2="${x + w1}" y2="${y1}" stroke-width="${h*.01}"/><line x1="${x + w0}" y1="${y0}" x2="${x - w1}" y2="${y1}" stroke-width="${h*.01}"/><line x1="${x - w1}" y1="${y1}" x2="${x + w1}" y2="${y1}" stroke-width="${h*.012}"/>`; }
  s += `<line x1="${x}" y1="${top}" x2="${x}" y2="${y - h}"/></g>`;
  s += `<rect x="${x - tw * 1.4}" y="${top - h * .02}" width="${tw * 2.8}" height="${h * .03}" rx="${h*.01}" fill="#fff"/>`; // snowy platform
  // dishes
  s += `<ellipse cx="${x + tw * 1.6}" cy="${top + h * .12}" rx="${h * .035}" ry="${h * .05}" fill="#fff" stroke="${col}" stroke-width="${h*.008}"/>`;
  s += `<ellipse cx="${x - tw * 1.5}" cy="${top + h * .24}" rx="${h * .03}" ry="${h * .045}" fill="#fff" stroke="${col}" stroke-width="${h*.008}"/>`;
  if (glow) s += `<circle cx="${x}" cy="${y - h}" r="${h * .06}" fill="${light}" opacity=".25"/>`;
  s += `<circle cx="${x}" cy="${y - h}" r="${h * .022}" fill="${light}"/>`;
  // signal arcs
  for (const k of [1, 2, 3]) { const r = h * (.06 + k * .05); s += `<path d="M${x + r * .6},${y - h - r * .8} A${r},${r} 0 0 1 ${x + r * .6},${y - h + r * .8}" stroke="#F2C14E" stroke-opacity="${1 - k * .22}" stroke-width="${h*.014}" fill="none" stroke-linecap="round"/><path d="M${x - r * .6},${y - h - r * .8} A${r},${r} 0 0 0 ${x - r * .6},${y - h + r * .8}" stroke="#F2C14E" stroke-opacity="${1 - k * .22}" stroke-width="${h*.014}" fill="none" stroke-linecap="round"/>`; }
  return s;
}
function house(x, y, w, lit = true) {
  const h = w * .62, rh = w * .42;
  let s = `<g>`;
  s += `<rect x="${x - w * .32}" y="${y - h - rh * .55}" width="${w * .1}" height="${rh * .6}" fill="#8A4B3A"/><rect x="${x - w * .335}" y="${y - h - rh * .6}" width="${w * .13}" height="${w*.035}" rx="${w*.015}" fill="#fff"/>`;
  s += `<circle cx="${x - w * .26}" cy="${y - h - rh * .75}" r="${w * .04}" fill="#fff" opacity=".5"/><circle cx="${x - w * .2}" cy="${y - h - rh * .95}" r="${w * .055}" fill="#fff" opacity=".35"/>`;
  s += `<rect x="${x - w * .42}" y="${y - h}" width="${w * .84}" height="${h}" fill="#B4473F"/><rect x="${x - w * .42}" y="${y - h}" width="${w * .84}" height="${h*.12}" fill="#000" opacity=".12"/>`;
  s += `<polygon points="${x},${y - h - rh} ${x + w * .52},${y - h + w * .02} ${x - w * .52},${y - h + w * .02}" fill="#5B3A2E"/>`;
  s += `<path d="M${x - w * .55},${y - h + w * .03} L${x},${y - h - rh - w * .03} L${x + w * .55},${y - h + w * .03} Q${x + w * .45},${y - h + w * .08} ${x + w * .36},${y - h + w * .03} Q${x + w * .27},${y - h + w * .1} ${x + w * .16},${y - h + w * .03} Q${x},${y - h + w*.09} ${x - w * .16},${y - h + w * .03} Q${x - w * .3},${y - h + w * .1} ${x - w * .4},${y - h + w * .03} Q${x - w*.48},${y - h + w*.08} ${x - w * .55},${y - h + w * .03}Z" fill="#fff"/>`;
  const win = (wx, wy) => `<rect x="${wx}" y="${wy}" width="${w * .16}" height="${w * .16}" rx="${w*.01}" fill="${lit ? '#FFD36E' : '#3A4E6E'}"/>${lit ? `<rect x="${wx - w*.03}" y="${wy - w*.03}" width="${w * .22}" height="${w * .22}" rx="${w*.04}" fill="#FFD36E" opacity=".25"/>` : ''}<line x1="${wx + w * .08}" y1="${wy}" x2="${wx + w * .08}" y2="${wy + w * .16}" stroke="#8A4B3A" stroke-width="${w*.012}"/><line x1="${wx}" y1="${wy + w * .08}" x2="${wx + w * .16}" y2="${wy + w * .08}" stroke="#8A4B3A" stroke-width="${w*.012}"/>`;
  s += win(x - w * .34, y - h * .72) + win(x + w * .18, y - h * .72);
  s += `<rect x="${x - w * .08}" y="${y - h * .62}" width="${w * .16}" height="${h * .62}" rx="${w*.02}" fill="#5B3A2E"/><circle cx="${x}" cy="${y - h * .45}" r="${w * .045}" fill="none" stroke="#2E8A5E" stroke-width="${w*.018}"/><circle cx="${x}" cy="${y - h * .41}" r="${w*.012}" fill="#E23A4F"/>`;
  return s + '</g>';
}
function envelope(x, y, w, rot = -8) {
  const h = w * .64;
  let s = `<g transform="translate(${x},${y}) rotate(${rot})">`;
  for (const [dy, l, o] of [[-h * .22, w * .5, .9], [0, w * .7, .7], [h * .22, w * .45, .9]]) s += `<line x1="${-w * .62 - l}" y1="${dy}" x2="${-w * .62}" y2="${dy}" stroke="#F2C14E" stroke-width="${w * .035}" stroke-linecap="round" opacity="${o}"/>`;
  s += `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${w * .05}" fill="#D93A4C"/>`;
  s += `<path d="M${-w / 2},${h / 2} L0,${h * .02} L${w / 2},${h / 2}" fill="none" stroke="#A8283A" stroke-width="${w*.025}"/>`;
  s += `<path d="M${-w / 2 + w*.02},${-h / 2 + w*.02} L0,${h * .12} L${w / 2 - w*.02},${-h / 2 + w*.02}" fill="#E8566A" stroke="#A8283A" stroke-width="${w*.025}" stroke-linejoin="round"/>`;
  s += `<circle cx="0" cy="${h * .1}" r="${w * .1}" fill="#F2C14E"/><path transform="translate(0,${h * .1}) scale(${w / 400})" d="M0,-24 L6,-7 L23,-7 L9,3 L14,20 L0,10 L-14,20 L-9,3 L-23,-7 L-6,-7Z" fill="#C8892A"/>`;
  return s + '</g>';
}
function hills(W, H, layers) { // layers: [yBase, amp, color, seedShift]
  return layers.map(([yb, amp, col, ph]) => { let d = `M0,${H} L0,${yb}`;
    for (let x = 0; x <= W; x += 40) d += ` L${x},${(yb - amp * Math.sin((x / W) * Math.PI * 2 + ph) - amp * .5 * Math.sin((x / W) * Math.PI * 5 + ph * 2)).toFixed(1)}`;
    return `<path d="${d} L${W},${H}Z" fill="${col}"/>`; }).join('');
}
function stars(W, H, n, maxY) { let s = ''; for (let i = 0; i < n; i++) { const x = rnd() * W, y = rnd() * maxY, r = rnd() * 2.2 + .6; s += `<circle cx="${x.toFixed(0)}" cy="${y.toFixed(0)}" r="${r.toFixed(1)}" fill="#fff" opacity="${(.3 + rnd() * .6).toFixed(2)}"/>`; }
  for (let i = 0; i < 6; i++) { const x = rnd() * W, y = rnd() * maxY * .8; s += `<path transform="translate(${x.toFixed(0)},${y.toFixed(0)})" d="M0,-9 L2,-2 L9,0 L2,2 L0,9 L-2,2 L-9,0 L-2,-2Z" fill="#FFF4C8" opacity=".85"/>`; }
  return s; }
function snowfall(W, H, n, op = .8) { let s = ''; for (let i = 0; i < n; i++) s += `<circle cx="${(rnd() * W).toFixed(0)}" cy="${(rnd() * H).toFixed(0)}" r="${(1.5 + rnd() * 3.5).toFixed(1)}" fill="#fff" opacity="${(op * (.35 + rnd() * .65)).toFixed(2)}"/>`; return s; }
function garland(W, y0 = 52, amp = 34, period = 640) {
  const yf = x => y0 + amp * Math.sin(2 * Math.PI * x / period); let pts = ''; for (let x = -20; x <= W + 20; x += 10) pts += `${x},${yf(x).toFixed(1)} `;
  let s = `<polyline points="${pts}" fill="none" stroke="#07101F" stroke-width="4"/>`; const cols = ['#F4C64E', '#E23A4F', '#58C08A', '#6FB2EF'];
  for (let i = 0; i < Math.ceil(W / 80) + 1; i++) { const x = 20 + i * 80, y = yf(x), c = cols[i % 4];
    s += `<circle cx="${x}" cy="${y + 24}" r="26" fill="${c}" opacity=".2"/><rect x="${x - 5}" y="${y}" width="10" height="10" fill="#33475e"/><ellipse cx="${x}" cy="${y + 24}" rx="10" ry="14" fill="${c}"/><ellipse cx="${x - 3}" cy="${y + 19}" rx="3" ry="4" fill="#fff" opacity=".5"/>`; }
  return s; }
const nightSky = (W, H) => `<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1530"/><stop offset=".55" stop-color="#1A3563"/><stop offset="1" stop-color="#2D5A8C"/></linearGradient>
 <radialGradient id="moon" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFF6D8" stop-opacity=".55"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient></defs>
 <rect width="${W}" height="${H}" fill="url(#sky)"/>`;
const moon = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r * 2.6}" fill="url(#moon)"/><circle cx="${x}" cy="${y}" r="${r}" fill="#FFF3D1"/><circle cx="${x - r*.3}" cy="${y - r*.2}" r="${r*.16}" fill="#EFE0B4"/><circle cx="${x + r*.25}" cy="${y + r*.3}" r="${r*.11}" fill="#EFE0B4"/>`;

function hero() { const W = 1920, H = 1080;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${nightSky(W, H)}${stars(W, H, 160, 700)}${moon(1640, 250, 62)}`;
  s += hills(W, H, [[820, 40, '#24477A', .4]]);
  for (const [x, h] of [[90, 120], [170, 90], [1840, 130], [1770, 95], [700, 70], [760, 90]]) s += fir(x, 800 + (x % 30), h, '#173F3A', '#1D4D45', false);
  s += hills(W, H, [[905, 32, '#BFD8EE', 1.6]]);
  // towers on mid hill
  s += tower(1180, 880, 330) + tower(1520, 870, 290, '#58C08A');
  s += house(1790, 935, 190);
  for (const [x, h] of [[1010, 140], [1330, 110], [1650, 120], [1900, 150]]) s += fir(x, 925, h);
  s += hills(W, H, [[985, 28, '#FFFFFF', 3.1]]);
  // dashed delivery path
  s += `<path d="M960,560 C1040,470 1120,520 1170,560 S1340,600 1500,590 S1700,700 1770,780" fill="none" stroke="#F2C14E" stroke-width="5" stroke-dasharray="14 14" opacity=".9"/>`;
  s += envelope(905, 590, 120, -14);
  s += snowfall(W, H, 140, .7) + garland(W);
  return s + '</svg>'; }

function night(withGarland = true, trees = true) { const W = 1920, H = 1080;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">${nightSky(W, H)}${stars(W, H, 150, 760)}${moon(1700, 230, 50)}`;
  s += hills(W, H, [[900, 34, '#24477A', .9]]);
  if (trees) for (const [x, h] of [[70, 150], [160, 110], [1860, 160], [1760, 120]]) s += fir(x, 905, h, '#173F3A', '#1D4D45', false);
  s += hills(W, H, [[975, 24, '#BFD8EE', 2.2], [1030, 20, '#FFFFFF', 4.0]]);
  if (trees) for (const [x, h] of [[40, 130], [1880, 140]]) s += fir(x, 1000, h);
  s += snowfall(W, H, 110, .6) + (withGarland ? garland(W) : '');
  return s + '</svg>'; }

function light() { const W = 1920, H = 1080;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF6FC"/><stop offset="1" stop-color="#DDEBF6"/></linearGradient></defs>
  <rect width="${W}" height="${H}" fill="url(#g)"/>`;
  for (let i = 0; i < 18; i++) s += flake(rnd() * W, rnd() * 900, 6 + rnd() * 12, '#B9D6EC', .5);
  s += hills(W, H, [[1010, 14, '#CFE2F1', .5]]);
  for (const [x, h] of [[60, 120], [140, 85], [1860, 125], [1790, 90]]) s += fir(x, 1030, h);
  s += hills(W, H, [[1048, 10, '#FFFFFF', 2.1]]);
  s += sprig(1935, 30, 160, .9) + sprig(1890, -30, 118, .62) + flake(1745, 150, 20, '#9CC6E2', .7);
  return s + '</svg>'; }

function red() { const W = 1920, H = 1080;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs><radialGradient id="g" cx="30%" cy="30%" r="90%"><stop offset="0" stop-color="#D84358"/><stop offset="1" stop-color="#9E2236"/></radialGradient></defs><rect width="${W}" height="${H}" fill="url(#g)"/>`;
  for (let i = 0; i < 26; i++) s += flake(rnd() * W, rnd() * 950, 10 + rnd() * 28, '#FFFFFF', .12);
  s += hills(W, H, [[1010, 14, '#F3C9D0', 1.2], [1048, 10, '#FFFFFF', 2.6]]);
  for (const [x, h] of [[70, 120], [1860, 125]]) s += fir(x, 1040, h);
  return s + '</svg>'; }

// ---- spot illustrations (transparent) ----
const wrap = (w, h, inner) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${inner}</svg>`;
const spotTower = (light) => wrap(400, 560, `<ellipse cx="200" cy="530" rx="170" ry="26" fill="#fff"/>` + tower(200, 528, 470, light, '#2E4A6B', true));
const spotHouse = () => wrap(460, 400, `<ellipse cx="230" cy="372" rx="215" ry="26" fill="#fff"/>` + house(230, 372, 300) + fir(410, 380, 130) + fir(60, 380, 110));
const spotEnvelope = () => wrap(520, 360, envelope(300, 180, 300, -10) + flake(470, 60, 22, '#9CC6E2', .9) + flake(110, 300, 16, '#9CC6E2', .8));
function spotGlobe() {
  return wrap(520, 600, `<defs><radialGradient id="gl" cx="40%" cy="35%" r="65%"><stop offset="0" stop-color="#E8F5FF" stop-opacity=".9"/><stop offset=".7" stop-color="#A9D3F0" stop-opacity=".55"/><stop offset="1" stop-color="#6FA8D6" stop-opacity=".75"/></radialGradient>
  <clipPath id="c"><circle cx="260" cy="250" r="205"/></clipPath></defs>
  <circle cx="260" cy="250" r="205" fill="#1A3563"/>
  <g clip-path="url(#c)">${stars(520, 400, 30, 300)}<path d="M40,360 Q160,300 260,340 T480,330 L480,520 L40,520Z" fill="#fff"/>${tower(200, 360, 210, '#F2545B', '#E9EEF5', false)}${tower(330, 352, 170, '#58C08A', '#E9EEF5', false)}${fir(110, 370, 90)}${fir(420, 368, 80)}${snowfall(520, 450, 40, .9)}</g>
  <circle cx="260" cy="250" r="205" fill="url(#gl)"/><path d="M130,120 A170,170 0 0 1 300,70" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" opacity=".8"/>
  <path d="M120,430 L400,430 L440,560 L80,560Z" fill="#B4473F"/><rect x="70" y="545" width="380" height="35" rx="10" fill="#8A3530"/><rect x="100" y="470" width="320" height="18" fill="#F2C14E"/>`);
}
function spotGift() {
  return wrap(460, 480, `<ellipse cx="220" cy="455" rx="190" ry="22" fill="#fff"/>
  <rect x="60" y="210" width="320" height="240" rx="14" fill="#C8374A"/><rect x="40" y="160" width="360" height="70" rx="14" fill="#D94A5C"/>
  <rect x="195" y="160" width="50" height="290" fill="#F2C14E"/><rect x="40" y="185" width="360" height="22" fill="#000" opacity=".08"/>
  <path d="M220,160 C150,60 90,120 150,160Z" fill="#F2C14E"/><path d="M220,160 C290,60 350,120 290,160Z" fill="#F2C14E"/><circle cx="220" cy="158" r="20" fill="#D9A52A"/>
  <path d="M300,165 Q360,190 380,250" stroke="#8A97A6" stroke-width="3" fill="none"/>
  <g transform="translate(385,300) rotate(10)"><rect x="-55" y="-50" width="110" height="110" rx="16" fill="#fff" stroke="#2E4A6B" stroke-width="5"/><circle cx="0" cy="5" r="36" fill="none" stroke="#2E4A6B" stroke-width="6"/><line x1="0" y1="5" x2="0" y2="-20" stroke="#C8374A" stroke-width="6" stroke-linecap="round"/><line x1="0" y1="5" x2="20" y2="15" stroke="#2E4A6B" stroke-width="6" stroke-linecap="round"/></g>`);
}
function spotSnowman() {
  return wrap(420, 600, `<ellipse cx="210" cy="575" rx="180" ry="24" fill="#fff"/>
  <circle cx="210" cy="470" r="105" fill="#fff" stroke="#CFE2F1" stroke-width="6"/><circle cx="210" cy="310" r="78" fill="#fff" stroke="#CFE2F1" stroke-width="6"/><circle cx="210" cy="185" r="60" fill="#fff" stroke="#CFE2F1" stroke-width="6"/>
  <path d="M150,240 Q210,270 270,240 L272,262 Q210,292 148,262Z" fill="#C8374A"/><rect x="240" y="250" width="30" height="80" rx="8" fill="#C8374A" transform="rotate(12 255 290)"/><rect x="242" y="285" width="30" height="10" fill="#2E8A5E" transform="rotate(12 255 290)"/><rect x="242" y="305" width="30" height="10" fill="#2E8A5E" transform="rotate(12 255 290)"/>
  <rect x="160" y="96" width="100" height="70" rx="8" fill="#1E3A5F"/><rect x="140" y="158" width="140" height="16" rx="8" fill="#1E3A5F"/><rect x="160" y="140" width="100" height="14" fill="#C8374A"/>
  <circle cx="190" cy="180" r="8" fill="#1E3A5F"/><circle cx="232" cy="180" r="8" fill="#1E3A5F"/><path d="M210,195 L262,207 L210,210Z" fill="#F08A24"/>
  <path d="M185,220 Q210,232 238,220" stroke="#1E3A5F" stroke-width="5" fill="none" stroke-linecap="round"/>
  <circle cx="210" cy="300" r="8" fill="#1E3A5F"/><circle cx="210" cy="335" r="8" fill="#1E3A5F"/><circle cx="210" cy="440" r="9" fill="#1E3A5F"/>
  <path d="M140,300 L50,240 M80,260 L60,225 M80,260 L45,262" stroke="#6B4630" stroke-width="8" stroke-linecap="round"/><path d="M280,300 L370,230 M340,252 L350,215 M340,252 L380,255" stroke="#6B4630" stroke-width="8" stroke-linecap="round"/>`);
}
function spotMug() {
  return wrap(480, 460, `<ellipse cx="230" cy="440" rx="200" ry="20" fill="#fff" opacity=".9"/>
  <path d="M150,110 C130,70 175,55 160,20" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".7"/><path d="M220,100 C200,60 245,45 230,10" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".6"/><path d="M290,110 C270,70 315,55 300,20" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".5"/>
  <path d="M340,200 C430,200 430,330 330,330" stroke="#B4303F" stroke-width="30" fill="none"/>
  <path d="M90,150 L370,150 L350,410 Q345,430 325,430 L135,430 Q115,430 110,410Z" fill="#C8374A"/>
  <ellipse cx="230" cy="150" rx="140" ry="28" fill="#6B3E2A"/><ellipse cx="230" cy="150" rx="140" ry="28" fill="none" stroke="#B4303F" stroke-width="10"/>
  <rect x="160" y="128" width="34" height="30" rx="8" fill="#fff"/><rect x="205" y="122" width="34" height="30" rx="8" fill="#FBE9EC"/><rect x="250" y="130" width="34" height="30" rx="8" fill="#fff"/>
  ${flake(230, 290, 46, '#FFFFFF', .9, 7)}<path d="M120,230 L340,230" stroke="#fff" stroke-width="8" stroke-dasharray="6 14" opacity=".6"/>
  <path d="M400,80 L400,330" stroke="#fff" stroke-width="22" stroke-linecap="round"/><path d="M400,80 L400,330" stroke="#E23A4F" stroke-width="22" stroke-dasharray="20 20" stroke-linecap="round"/><path d="M400,80 Q400,40 440,40 Q470,40 470,75" stroke="#fff" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M400,80 Q400,40 440,40 Q470,40 470,75" stroke="#E23A4F" stroke-width="22" fill="none" stroke-dasharray="18 18" stroke-linecap="round"/>`);
}
function ornament(col, hi = '#fff') { // Christmas ball 300x380
  return wrap(300, 380, `<line x1="150" y1="0" x2="150" y2="60" stroke="#9FB7CC" stroke-width="4"/><rect x="122" y="56" width="56" height="34" rx="6" fill="#D9A52A"/><rect x="122" y="80" width="56" height="8" fill="#B88A1F"/>
  <circle cx="150" cy="225" r="140" fill="${col}"/><path d="M48,190 Q150,240 252,190" stroke="${hi}" stroke-width="7" fill="none" opacity=".35"/><path d="M30,250 Q150,305 270,250" stroke="${hi}" stroke-width="7" fill="none" opacity=".35"/>
  <ellipse cx="100" cy="160" rx="30" ry="18" fill="#fff" opacity=".35" transform="rotate(-35 100 160)"/>`);
}
module.exports = { hero, night, light, red, spotTower, spotHouse, spotEnvelope, spotGlobe, spotGift, spotSnowman, spotMug, ornament, flake };
