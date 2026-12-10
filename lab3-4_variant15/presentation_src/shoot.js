const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const dsf = +(process.env.DSF || 1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: dsf });
  await p.goto('file://' + __dirname + '/deck.html');
  await p.waitForFunction(() => window.MJREADY === true, null, { timeout: 90000 });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  fs.mkdirSync(__dirname + '/out', { recursive: true });
  const slides = await p.$$('.slide');
  const only = process.argv.slice(2).map(Number);
  for (let i = 0; i < slides.length; i++) {
    if (only.length && !only.includes(i + 1)) continue;
    await slides[i].screenshot({ path: `${__dirname}/out/s${String(i + 1).padStart(2, '0')}.jpg`, type: 'jpeg', quality: dsf > 1 ? 93 : 85 });
  }
  // report overflow: elements of .txt/.card exceeding slide bounds
  const issues = await p.evaluate(() => {
    const out = [];
    document.querySelectorAll('.slide').forEach((s, i) => {
      const sr = s.getBoundingClientRect();
      s.querySelectorAll('.txt,.card,.head,.pill,.pol,.num').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.right > sr.right + 1 || r.bottom > sr.bottom + 1 || r.left < sr.left - 1) out.push(`s${i + 1} ${el.className} ${Math.round(r.left - sr.left)},${Math.round(r.top - sr.top)} ${Math.round(r.width)}x${Math.round(r.height)}`);
        if (el.scrollHeight > el.clientHeight + 2 && getComputedStyle(el).overflow !== 'visible') out.push(`s${i + 1} clipped ${el.className}`);
      });
    });
    return out;
  });
  if (issues.length) console.log(issues.join('\n'));
  await b.close();
})();
