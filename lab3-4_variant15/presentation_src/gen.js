const fs = require('fs');
const L = require('./lib');
const C = require('./charts');
const { bg, em, glow, orn, polaroid, meme, head, foot } = L;
const D = JSON.parse(fs.readFileSync('/home/user/video/lab3-4_variant15/code/sim.json'));
const P1 = 753.984, P2 = 448.8, ET = (P1 + P2) / 2;
const S = require('./slides')({ L, C, D, P1, P2, ET });
const TOTAL = S.length;

const fonts = ['playfair-display/700', 'playfair-display/800', 'playfair-display/700-italic', 'playfair-display/400-italic',
  'manrope/400', 'manrope/500', 'manrope/600', 'manrope/700', 'manrope/800', 'caveat/700', 'oswald/600', 'oswald/700', 'marck-script/400']
  .map(f => `<link rel="stylesheet" href="node_modules/@fontsource/${f}.css">`).join('\n');

const html = `<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">${fonts}
<link rel="stylesheet" href="style.css">
<style>mjx-assistive-mml{display:none!important}</style>
<script>window.MathJax={tex:{inlineMath:[['\\\\(','\\\\)']],displayMath:[['\\\\[','\\\\]']]},svg:{fontCache:'global'},
options:{enableAssistiveMml:false},startup:{pageReady:()=>MathJax.startup.defaultPageReady().then(()=>{window.MJREADY=true})}};</script>
<script src="tex-svg.js"></script></head><body>
${S.map((s, i) => `<section class="slide" id="s${i + 1}">${s.html}${s.nofoot ? '' : foot(i + 1, TOTAL)}</section>`).join('\n')}
</body></html>`;
fs.writeFileSync('deck.html', html);
fs.writeFileSync('notes.json', JSON.stringify(S.map(s => s.notes || ''), null, 1));
console.log('slides:', TOTAL);
