// SVG decorations: backgrounds, sprigs, garland, tree
const leaf = (x, y, rot, len, col) => `<path transform="translate(${x},${y}) rotate(${rot})" d="M0,0 C${len*.25},${-len*.32} ${len*.75},${-len*.32} ${len},0 C${len*.75},${len*.32} ${len*.25},${len*.32} 0,0Z" fill="${col}"/>`;
const berry = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#C8374A"/><circle cx="${x-r*.35}" cy="${y-r*.35}" r="${r*.3}" fill="#fff" opacity=".55"/>`;
const flake = (cx, cy, r, col, op) => {
  let s = `<g stroke="${col}" stroke-opacity="${op}" stroke-width="${Math.max(2, r/7)}" stroke-linecap="round">`;
  for (let k = 0; k < 6; k++) {
    const a = Math.PI/3*k, x = cx + r*Math.cos(a), y = cy + r*Math.sin(a);
    s += `<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}"/>`;
    const bx = cx + .6*r*Math.cos(a), by = cy + .6*r*Math.sin(a);
    for (const d of [-.6, .6]) s += `<line x1="${bx}" y1="${by}" x2="${bx + .3*r*Math.cos(a+d)}" y2="${by + .3*r*Math.sin(a+d)}"/>`;
  }
  return s + '</g>';
};
// a sprig: stem from (0,0) along +x, leaves alternating, berries cluster at the end
function sprig(tx, ty, rot, sc) {
  let s = `<g transform="translate(${tx},${ty}) rotate(${rot}) scale(${sc})">`;
  s += `<path d="M0,0 C60,-10 120,-6 190,8" stroke="#2E4A6B" stroke-width="5" fill="none" stroke-linecap="round"/>`;
  const L = [[30,-4,-62,58,'#2E4A6B'],[48,-6,52,62,'#5C7FA3'],[82,-7,-58,64,'#5C7FA3'],[104,-6,50,66,'#2E4A6B'],[138,-2,-52,60,'#2E4A6B'],[160,2,46,56,'#5C7FA3']];
  for (const [x,y,r,l,c] of L) s += leaf(x, y, r, l, c);
  s += berry(196, 6, 13) + berry(214, -12, 11) + berry(212, 22, 10) + berry(228, 6, 8);
  return s + '</g>';
}
function lightBg() {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F7FBFE"/><stop offset="1" stop-color="#E9F4FA"/></linearGradient></defs>
  <rect width="1920" height="1080" fill="url(#g)"/>
  ${sprig(1935, 30, 160, 0.9)}${sprig(1890, -30, 118, 0.62)}
  ${flake(1745, 150, 22, '#9CC6E2', .7)}${flake(1700, 62, 12, '#9CC6E2', .6)}
  ${sprig(-30, 1060, -28, 0.62)}
  ${flake(40, 960, 16, '#9CC6E2', .6)}
  </svg>`;
}
function darkBg(garland) {
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><defs>
   <radialGradient id="g" cx="72%" cy="35%" r="85%"><stop offset="0" stop-color="#2B5580"/><stop offset=".5" stop-color="#1A355A"/><stop offset="1" stop-color="#0E1F38"/></radialGradient></defs>
   <rect width="1920" height="1080" fill="url(#g)"/>`;
  const fl = [[150,240,22,.35],[1120,150,16,.3],[1850,520,20,.3],[860,980,18,.25],[260,900,14,.25],[1500,980,26,.3],[620,120,12,.3],[1780,880,12,.25]];
  for (const [x,y,r,o] of fl) s += flake(x, y, r, '#CFE6F5', o);
  for (let i = 0; i < 70; i++) { const x = (i*277)%1920, y = (i*131)%1080; s += `<circle cx="${x}" cy="${y}" r="${1.5+(i%3)}" fill="#fff" opacity="${.12+(i%4)*.06}"/>`; }
  if (garland) {
    const yf = x => 52 + 34*Math.sin(2*Math.PI*x/640);
    let pts=''; for (let x=-20; x<=1940; x+=10) pts += `${x},${yf(x).toFixed(1)} `;
    s += `<polyline points="${pts}" fill="none" stroke="#0A1626" stroke-width="4"/>`;
    const cols = ['#F4C64E','#E23A4F','#58C08A','#6FB2EF'];
    for (let i = 0; i < 25; i++) {
      const x = 20 + i*80, y = yf(x), c = cols[i%4];
      s += `<circle cx="${x}" cy="${y+24}" r="24" fill="${c}" opacity=".22"/><rect x="${x-5}" y="${y}" width="10" height="10" fill="#33475e"/><ellipse cx="${x}" cy="${y+24}" rx="10" ry="14" fill="${c}"/>`;
    }
  } else {
    s += sprig(1935, 30, 160, 0.9) + sprig(-30, 1060, -28, 0.62);
  }
  return s + '</svg>';
}
function treeSvg() {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 440" width="800" height="880">
  <defs><radialGradient id="gl" cx="50%" cy="45%" r="55%"><stop offset="0" stop-color="#F4C64E" stop-opacity=".28"/><stop offset="1" stop-color="#F4C64E" stop-opacity="0"/></radialGradient></defs>
  <circle cx="200" cy="200" r="200" fill="url(#gl)"/>
  <ellipse cx="200" cy="405" rx="170" ry="22" fill="#EAF4FA" opacity=".9"/>
  <polygon points="200,40 270,140 130,140" fill="#3C9A6B"/>
  <polygon points="200,90 300,215 100,215" fill="#2E8A5E"/>
  <polygon points="200,150 335,300 65,300" fill="#257A52"/>
  <polygon points="200,215 365,375 35,375" fill="#1E6B47"/>
  <rect x="180" y="375" width="40" height="30" fill="#7A4B2A"/>
  <path d="M150,125 Q200,150 252,120" stroke="#F4C64E" stroke-width="4" fill="none"/>
  <path d="M122,200 Q200,232 280,195" stroke="#F4C64E" stroke-width="4" fill="none"/>
  <path d="M95,282 Q200,318 308,276" stroke="#F4C64E" stroke-width="4" fill="none"/>
  <path d="M65,355 Q200,395 338,350" stroke="#F4C64E" stroke-width="4" fill="none"/>
  ${[[175,110,'#E23A4F'],[228,128,'#6FB2EF'],[150,190,'#6FB2EF'],[205,205,'#F4C64E'],[258,190,'#E23A4F'],[118,270,'#E23A4F'],[178,285,'#6FB2EF'],[240,288,'#F4C64E'],[290,268,'#E23A4F'],[85,345,'#F4C64E'],[150,362,'#E23A4F'],[215,368,'#6FB2EF'],[280,358,'#E23A4F'],[322,340,'#6FB2EF']].map(([x,y,c])=>`<circle cx="${x}" cy="${y}" r="9" fill="${c}"/><circle cx="${x-3}" cy="${y-3}" r="2.5" fill="#fff" opacity=".7"/>`).join('')}
  <path transform="translate(200,30)" d="M0,-28 L8,-9 L28,-9 L12,4 L18,24 L0,12 L-18,24 L-12,4 L-28,-9 L-8,-9Z" fill="#F4C64E"/>
  <g transform="translate(110,385)"><rect x="-26" y="-22" width="52" height="40" rx="4" fill="#C8374A"/><rect x="-5" y="-22" width="10" height="40" fill="#F4C64E"/><rect x="-26" y="-6" width="52" height="8" fill="#F4C64E"/></g>
  <g transform="translate(292,390)"><rect x="-20" y="-16" width="40" height="30" rx="4" fill="#3E8CC4"/><rect x="-4" y="-16" width="8" height="30" fill="#fff"/><rect x="-20" y="-4" width="40" height="7" fill="#fff"/></g>
  </svg>`;
}
module.exports = { lightBg, darkBg, treeSvg, flake };
