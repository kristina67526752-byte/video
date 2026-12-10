const pptxgen = require('pptxgenjs');
const fs = require('fs');
const notes = JSON.parse(fs.readFileSync('notes.json'));
const p = new pptxgen();
p.layout = 'LAYOUT_WIDE';
p.title = 'Две стадии — ЛР 3-4, ФБИТ, вариант 15';
p.author = 'Горбатко Вероника, Серова Марина';
notes.forEach((n, i) => {
  const s = p.addSlide();
  s.background = { color: '081130' };
  s.addImage({ path: `out/s${String(i + 1).padStart(2, '0')}.jpg`, x: 0, y: 0, w: 13.333, h: 7.5 });
  if (n) s.addNotes(n);
});
p.writeFile({ fileName: 'deck.pptx' }).then(f => console.log('wrote', f));
