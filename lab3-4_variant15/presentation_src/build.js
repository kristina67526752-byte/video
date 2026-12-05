const pptxgen = require('pptxgenjs');
const fs = require('fs');
const { applyTheme } = require('/root/.claude/skills/synced/e70e6ec1-fcaf-491d-b69d-21c5de7dcaed_ca48b7ba-a793-4688-8eb7-e5d893a84a53/pptx/scripts/apply_theme.js');

const OUT = process.argv[2] || 'deck.pptx';
const THEME = {
  name: 'Новогодняя ночь',
  headFontFace: 'Georgia', bodyFontFace: 'Calibri',
  colors: {
    dk1: '1E3A5F', lt1: 'FFFFFF', dk2: '0F2347', lt2: 'EEF6FC',
    accent1: 'C8374A', accent2: '2E8A5E', accent3: '2F6FA8', accent4: 'E0A526', accent5: 'A9C3DA', accent6: 'F4C64E',
    hlink: '2F6FA8', folHlink: '1E3A5F',
  },
};
const H = THEME.colors;
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: 'Georgia', bodyFontFace: 'Calibri' };
pres.title = 'ЛР 3-4. Две стадии: от скрытого времени к прогнозу. ФБИТ, вариант 15';
pres.author = 'Горбатко Вероника, Серова Марина';
const C = pres.SchemeColor;
const INK = C.text1, NIGHT = C.text2, WHITE = C.background1, SNOW = C.background2;
const RED = C.accent1, GREEN = C.accent2, BLUE = C.accent3, GOLD = C.accent4, FROST = C.accent5, LIGHTGOLD = C.accent6;
const BODY = '3A4F66', MUTED = '6B7C8F';

// ---------- data ----------
const D = JSON.parse(fs.readFileSync('sim.json'));
const m1 = D.m1, m2 = D.m2, P1 = 2 * m1, P2 = 2 * m2, mu = m1 + m2, tau = 1.55 * mu;
const sigma = Math.sqrt((m1 * m1 + m2 * m2) / 3);
const erf = x => { const t = 1 / (1 + .3275911 * Math.abs(x)); const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; };
const Phi = z => .5 * (1 + erf(z / Math.SQRT2));
const fT = (t, a, b) => { const lo = Math.min(a, b), hi = Math.max(a, b); if (t <= 0 || t >= a + b) return 0; if (t < lo) return t / (a * b); if (t < hi) return 1 / hi; return (a + b - t) / (a * b); };
const fmt = (v, d) => v.toFixed(d).replace('.', ',');
const meta = Object.assign({}, ...['meta_f', 'meta_w', 'meta_m'].map(f => JSON.parse(fs.readFileSync('r/' + f + '.json'))));
const png = f => 'image/png;base64,' + fs.readFileSync('r/' + f + '.png').toString('base64');
const dims = f => { if (meta[f]) return meta[f]; const b = fs.readFileSync('r/' + f + '.png'); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };

// ---------- layouts ----------
const titlePh = (o) => ({ placeholder: { options: Object.assign({ name: 'title', type: 'title', fontFace: 'Georgia', bold: true, valign: 'top', align: 'left', margin: 0 }, o), text: '' } });
const bodyPh = (o) => ({ placeholder: { options: Object.assign({ name: 'body', type: 'body', valign: 'top', align: 'left', margin: 0 }, o), text: '' } });
const num = (color) => ({ x: 12.15, y: 7.02, w: 0.6, h: 0.3, fontSize: 11, color, align: 'right' });
pres.defineSlideMaster({ title: 'Титул', background: { data: png('bg_hero') }, objects: [] });
pres.defineSlideMaster({
  title: 'Раздел', background: { data: png('bg_night') },
  objects: [titlePh({ x: 0.9, y: 3.9, w: 7.2, h: 1.45, fontSize: 40, color: WHITE, valign: 'top' }), bodyPh({ x: 0.9, y: 5.4, w: 6.6, h: 0.5, fontSize: 20, color: 'C9DAEA' })],
});
pres.defineSlideMaster({
  title: 'Светлый', background: { data: png('bg_light') },
  objects: [bodyPh({ x: 0.75, y: 0.45, w: 9, h: 0.32, fontSize: 13, bold: true, color: RED, charSpacing: 2 }), titlePh({ x: 0.75, y: 0.8, w: 10.8, h: 0.85, fontSize: 34, color: INK })],
  slideNumber: num(MUTED),
});
pres.defineSlideMaster({
  title: 'Красный', background: { data: png('bg_red') },
  objects: [bodyPh({ x: 0.75, y: 0.45, w: 9, h: 0.32, fontSize: 13, bold: true, color: 'FFD9DF', charSpacing: 2 }), titlePh({ x: 0.75, y: 0.8, w: 11.5, h: 0.85, fontSize: 34, color: WHITE })],
  slideNumber: num('FFD9DF'),
});
pres.defineSlideMaster({
  title: 'Тёмный', background: { data: png('bg_night2') },
  objects: [bodyPh({ x: 0.75, y: 0.45, w: 9, h: 0.32, fontSize: 13, bold: true, color: LIGHTGOLD, charSpacing: 2 }), titlePh({ x: 0.75, y: 0.8, w: 10.5, h: 0.85, fontSize: 34, color: WHITE })],
  slideNumber: num('A9C3DA'),
});

// ---------- helpers ----------
const shadow = () => ({ type: 'outer', color: '1E3A5F', opacity: 0.14, blur: 14, offset: 4, angle: 90 });
const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 18, color: INK, valign: 'top' }, o));
const card = (s, x, y, w, h, fill, name, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h, rectRadius: 0.2, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name }, o));
// place an image by width (or height), keep aspect
const img = (s, key, x, y, o) => {
  const [pw, ph] = dims(key); let w, h;
  if (o.w && o.h) { const k = Math.min(o.w / pw, o.h / ph); w = pw * k; h = ph * k; } else if (o.w) { w = o.w; h = ph * w / pw; } else { h = o.h; w = pw * h / ph; }
  const xx = o.align === 'center' ? x + ((o.w || w) - w) / 2 : o.align === 'right' ? x + (o.w - w) : x;
  s.addImage({ data: png(key), x: xx, y, w, h, objectName: o.name || key, altText: o.alt || o.name || key });
  return { x: xx, y, w, h };
};
const slide = (layout, sec, eyebrow, title) => {
  const s = pres.addSlide({ masterName: layout, sectionTitle: sec });
  if (eyebrow !== undefined) s.addText(eyebrow.toUpperCase(), { placeholder: 'body' });
  if (title !== undefined) s.addText(title, { placeholder: 'title' });
  return s;
};
const divider = (sec, n, title, sub, art, artW, notes) => {
  const s = slide('Раздел', sec);
  img(s, 'n_' + n, 0.85, 1.25, { h: 2.55, name: 'Номер раздела ' + n, alt: 'Раздел ' + n });
  s.addText(title, { placeholder: 'title' });
  s.addText(sub, { placeholder: 'body' });
  const [pw, ph] = dims(art); const h = artW * ph / pw;
  img(s, art, 8.4 + (4.2 - artW) / 2, 5.95 - h, { w: artW, name: 'Иллюстрация раздела' });
  s.addNotes(notes);
  return s;
};
const chartBase = () => ({
  catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 13, valAxisLabelFontSize: 12, catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt',
  valGridLine: { color: 'DCE6EE', size: 0.75 }, catGridLine: { style: 'none' }, catAxisLineColor: 'B9C6D3', valAxisLineShow: false,
  legendFontFace: '+mn-lt', legendFontSize: 13, legendColor: H.dk1, titleFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', titleColor: H.dk1, titleFontSize: 15,
});
const panel = (s, x, y, w, h, name) => card(s, x, y, w, h, WHITE, name, { shadow: shadow() });
// ornament with text in the ball
const ornament = (s, key, x, y, w, text, fs, name) => {
  const r = img(s, key, x, y, { w, name });
  const cx = x + w * 0.5, cy = y + r.h * (225 / 380), rr = w * (140 / 300);
  T(s, text, { x: cx - rr, y: cy - rr * 0.55, w: rr * 2, h: rr * 1.1, fontSize: fs, bold: true, color: WHITE, align: 'center', valign: 'middle', fontFace: 'Georgia' });
  return r;
};

(async () => {
  // ================= 1. Title =================
  pres.addSection({ title: 'Вступление' });
  let s = pres.addSlide({ masterName: 'Титул', sectionTitle: 'Вступление' });
  T(s, 'ТЕОРИЯ ВЕРОЯТНОСТЕЙ · ЛАБОРАТОРНАЯ РАБОТА № 3-4', { x: 0.8, y: 1.2, w: 7.5, h: 0.35, fontSize: 14, bold: true, color: LIGHTGOLD, charSpacing: 2 });
  img(s, 't_hero', 0.6, 1.55, { w: 6.4, name: 'Заголовок «Две стадии»', alt: 'Две стадии' });
  T(s, 'от скрытого времени к прогнозу', { x: 0.8, y: 3.15, w: 7.2, h: 0.55, fontSize: 26, italic: true, color: 'F6E7BE', fontFace: 'Georgia' });
  [['ФБИТ', 1.2], ['Вариант 15', 1.85]].reduce((x, [t, w]) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.05, w, h: 0.5, rectRadius: 0.25, fill: { color: WHITE, transparency: 82 }, line: { color: WHITE, width: 1, transparency: 40 }, objectName: 'Плашка ' + t });
    T(s, t, { x, y: 4.05, w, h: 0.5, fontSize: 16, bold: true, color: WHITE, align: 'center', valign: 'middle' });
    return x + w + 0.18;
  }, 0.8);
  T(s, [{ text: 'Горбатко Вероника · Серова Марина', options: { bold: true, color: WHITE, fontSize: 20, breakLine: true } }, { text: 'декабрь 2026', options: { color: 'A9C3DA', fontSize: 15 } }], { x: 0.8, y: 4.95, w: 6, h: 0.9 });
  s.addNotes('Здравствуйте! Мы — Вероника Горбатко и Марина Серова, вариант 15, направление ФБИТ. Наш сюжет: тревожное сообщение (на картинке — красный конверт) летит через две радиовышки к центру. Исследуем, сколько оно идёт и как уменьшить риск опоздания.');

  // ================= 2. Story =================
  s = slide('Светлый', 'Вступление', 'Сюжет варианта 15', 'Путь тревожного сообщения');
  const row = [['s_env', 0.85, 2.45, 2.4, 'A · отправка', 'датчик шлёт тревогу', INK], ['s_tower_r', 4.35, 1.95, 1.55, 'R1 · ждём окно', 'раз в 753,984 мс', RED], ['s_tower_g', 7.25, 1.95, 1.55, 'R2 · ждём окно', 'раз в 448,8 мс', GREEN], ['s_house', 9.55, 2.35, 2.6, 'C · центр', 'тревога принята', INK]];
  row.forEach(([k, x, y, w, h1, h2, c]) => {
    const r = img(s, k, x, y, { w, name: h1 });
    const cx = x + w / 2;
    T(s, h1, { x: cx - 1.4, y: 4.75, w: 2.8, h: 0.45, fontSize: 20, bold: true, color: c, align: 'center' });
    T(s, h2, { x: cx - 1.4, y: 5.2, w: 2.8, h: 0.4, fontSize: 16, color: BODY, align: 'center' });
  });
  [[3.3, 4.25, 'X', RED], [6.05, 7.15, 'Y', GREEN], [8.95, 9.55, '', FROST]].forEach(([x1, x2, lab, c]) => {
    s.addShape(pres.shapes.LINE, { x: x1, y: 3.6, w: x2 - x1, h: 0, line: { color: c, width: 3.5, dashType: 'dash', endArrowType: 'triangle' }, objectName: 'Путь ' + (lab || 'C') });
    if (lab) T(s, lab, { x: x1, y: 2.95, w: x2 - x1, h: 0.6, fontSize: 30, bold: true, italic: true, color: c, align: 'center', fontFace: 'Georgia' });
  });
  card(s, 3.15, 5.85, 7.0, 0.75, NIGHT, 'Плашка T = X + Y', { rectRadius: 0.37 });
  T(s, [{ text: 'Прибор видит только ', options: { color: 'C9DAEA' } }, { text: 'T = X + Y', options: { bold: true, color: WHITE, fontFace: 'Georgia', italic: true } }], { x: 3.15, y: 5.85, w: 7.0, h: 0.75, fontSize: 24, align: 'center', valign: 'middle' });
  s.addNotes('Охранный датчик отправляет тревожное сообщение. Ретранслятор R1 открывает окно приёма раз в 753,984 мс, R2 — раз в 448,8 мс. Сообщение ждёт ближайшего окна у R1 — это X, потом у R2 — это Y. Передача мгновенная. Сначала прибор показывает только полное время T = X + Y.');

  // ================= 3. Divider 1 =================
  pres.addSection({ title: 'Наблюдения' });
  divider('Наблюдения', '01', 'Что видно по T?', 'Наблюдения и датчик B', 's_env', 4.2, 'Первый этап: смотрим, что можно сказать, когда известно только полное время, и зачем понадобился датчик B.');

  // ================= 4. Only T =================
  s = slide('Светлый', 'Наблюдения', 'Этап 1 · только полное время', 'По одному T вклад стадий не узнать');
  img(s, 'm_expect', 0.75, 1.95, { w: 6.7, name: 'Мем «Ожидание и реальность»', alt: 'Мем: ожидание — по T видно, какой приёмник тормозит; реальность — 131,57 + 371,92 = 371,92 + 131,57' });
  T(s, 'Одна и та же сумма T = 503,49 мс получается при разных (X, Y): по журналу T вклад стадий не различить', { x: 0.85, y: 4.85, w: 6.5, h: 0.95, fontSize: 17, color: BODY });
  T(s, '6 / 13', { x: 8.1, y: 1.85, w: 4.2, h: 1.05, fontSize: 60, bold: true, color: RED, fontFace: 'Georgia' });
  T(s, [{ text: 'проходов быстрее 600 мс ≈ 0,46', options: { bold: true, breakLine: true } }, { text: 'выборочная доля, а не вероятность: по модели F(600) ≈ 0,50', options: { color: MUTED, fontSize: 14 } }], { x: 8.1, y: 2.9, w: 4.2, h: 0.95, fontSize: 18 });
  const preCols = D.pre.map(t => t < 600 ? H.accent2 : H.accent5);
  s.addChart(pres.charts.BAR, [{ name: 'T, мс', labels: D.pre.map((_, i) => String(i + 1)), values: D.pre.map(v => Math.round(v)) }], Object.assign(chartBase(), {
    x: 7.95, y: 3.95, w: 4.3, h: 2.3, barDir: 'col', chartColors: preCols, barGapWidthPct: 30, showLegend: false, catAxisLabelFontSize: 10,
    showTitle: true, title: '13 значений T, мс', titleFontSize: 13, valAxisMinVal: 0, valAxisMaxVal: 1200, valAxisMajorUnit: 600, valAxisLabelFormatCode: '0', objectName: 'Диаграмма 13 значений T',
  }));
  s.addNotes('Сначала 13 опытов без датчика B. Граница 600 мс: раньше неё закончились 6 из 13 — доля 0,46, это эмпирическая функция распределения, а не вероятность. По одному T нельзя понять, какой приёмник задерживает: 503,49 = 131,57 + 371,92 = 371,92 + 131,57. Нужна промежуточная метка.');

  // ================= 5. Sensor B =================
  s = slide('Светлый', 'Наблюдения', 'Этап 1 · датчик B', 'Датчик B разделил T на X и Y');
  panel(s, 0.75, 1.9, 7.3, 4.75, 'Панель трасс');
  const labs = D.post.map((_, i) => '№' + (14 + i));
  s.addChart(pres.charts.BAR, [
    { name: 'X — ждём окно R1', labels: labs, values: D.post.map(r => Math.round(r.x)) },
    { name: 'Y — ждём окно R2', labels: labs, values: D.post.map(r => Math.round(r.y)) },
  ], Object.assign(chartBase(), {
    x: 0.9, y: 2.0, w: 7.0, h: 4.55, barDir: 'bar', barGrouping: 'stacked', chartColors: [H.accent1, H.accent2], barGapWidthPct: 35, catAxisLabelFontSize: 11,
    catAxisOrientation: 'maxMin', valAxisMinVal: 0, valAxisMaxVal: 1000, valAxisMajorUnit: 250, valAxisLabelFormatCode: '0',
    showLegend: true, legendPos: 'b', showTitle: true, title: '12 новых проходов, мс', objectName: 'Диаграмма трасс X+Y',
  }));
  ornament(s, 'o_red', 8.55, 1.55, 1.75, '9/12', 30, 'Шар 9 из 12');
  T(s, [{ text: 'X > Y', options: { bold: true, color: RED, fontSize: 26, fontFace: 'Georgia', breakLine: true } }, { text: 'в 9 проходах из 12: R1 с длинным периодом задерживает чаще', options: { fontSize: 16, color: BODY } }], { x: 10.45, y: 2.45, w: 2.0, h: 1.9 });
  const r14 = D.post[0];
  T(s, [{ text: 'Запись № 14:  ', options: { color: MUTED } }, { text: fmt(r14.x, 2), options: { bold: true, color: RED } }, { text: ' + ' }, { text: fmt(r14.y, 2), options: { bold: true, color: GREEN } }, { text: ' = ' + fmt(r14.t, 2) + ' мс', options: { bold: true } }], { x: 8.55, y: 4.6, w: 4.2, h: 0.5, fontSize: 17 });
  T(s, 'Старые записи задним числом не дополнить: момент B не был зафиксирован', { x: 8.55, y: 5.35, w: 3.8, h: 0.9, fontSize: 15, color: MUTED, italic: true });
  s.addNotes('Прогноз до подключения: метка B окажется между A и C, ближе к C, если X > Y. После подключения — 12 новых проходов, в 9 из них X > Y: период R1 больше. Пример — № 14: 131,57 + 371,92 = 503,49 мс. Старые записи не дополнить: из одной суммы два слагаемых не восстановить.');

  // ================= 6. Divider 2 =================
  pres.addSection({ title: 'Модель' });
  divider('Модель', '02', 'Закон каждой стадии', 'Модель, совместное и условное распределения', 's_globe', 3.4, 'Второй этап: строим вероятностную модель стадий и смотрим, что скрывает известное полное время.');

  // ================= 7. Model =================
  s = slide('Светлый', 'Модель', 'Этап 2 · вероятностная модель', 'Две равномерные задержки');
  T(s, 'Сообщение приходит в случайную фазу расписания и ждёт ближайшего окна — ожидание равномерно на периоде', { x: 0.75, y: 1.9, w: 6.2, h: 0.95, fontSize: 18, color: BODY });
  img(s, 'f_laws', 0.75, 3.0, { w: 5.2, name: 'Законы X и Y' });
  img(s, 'f_joint', 0.75, 3.85, { w: 6.0, name: 'Совместная плотность' });
  T(s, [{ text: 'P₁ = 753,984 мс', options: { color: RED, bold: true } }, { text: '     ' }, { text: 'P₂ = 448,8 мс', options: { color: GREEN, bold: true } }], { x: 0.75, y: 5.65, w: 6.2, h: 0.5, fontSize: 22, fontFace: 'Georgia' });
  img(s, 'm_drake', 7.45, 1.9, { w: 5.05, name: 'Мем про независимость', alt: 'Мем: независимы не потому что приёмники, а потому что фазы разыгрываются заново' });
  T(s, 'В реальной сети с фиксированными фазами независимость нарушится: Y задан сдвигом между расписаниями', { x: 7.55, y: 4.85, w: 4.85, h: 0.9, fontSize: 15, color: MUTED, italic: true });
  s.addNotes('Почему равномерно: сообщение приходит в случайный момент относительно расписания окон, время до ближайшего окна равномерно на периоде. X ~ U(0, P1), Y ~ U(0, P2). Стадии независимы, потому что фазы на стенде разыгрываются заново и независимо в каждом опыте. Совместная плотность — константа 1/(P1·P2) на прямоугольнике. В реальной сети с фиксированными фазами независимость нарушится.');

  // ================= 8. Conditional (red) =================
  s = slide('Красный', 'Модель', 'Этап 3 · условное распределение', 'Что скрывает известное полное время');
  card(s, 0.6, 1.8, 6.75, 4.85, '7E1A2B', 'Подложка шагов', { transparency: 45 });
  const steps = [['1', 'Замена (X, Y) → (X, T), обратная y = t − x', 'f_jac_w', 0.8], ['2', 'Совместная плотность — на параллелограмме', 'f_xt_w', 0.62], ['3', 'Делим на f_T(t): X | T равномерна', 'f_cond_w', 0.85]];
  steps.forEach(([n, t, f, fh], i) => {
    const y = 1.95 + i * 1.5;
    s.addShape(pres.shapes.OVAL, { x: 0.85, y, w: 0.5, h: 0.5, fill: { color: WHITE }, line: { color: WHITE, width: 0 }, objectName: 'Шаг ' + n });
    T(s, n, { x: 0.85, y, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: RED, align: 'center', valign: 'middle' });
    T(s, t, { x: 1.45, y: y + 0.05, w: 5.6, h: 0.4, fontSize: 17, bold: true, color: WHITE });
    img(s, f, 1.45, y + 0.52, { h: fh, w: 5.8, name: 'Формула шага ' + n });
  });
  T(s, 'P(X > T/2 | T = E T)', { x: 7.7, y: 1.9, w: 5, h: 0.4, fontSize: 20, bold: true, color: 'FFD9DF' });
  T(s, '0,67', { x: 7.6, y: 2.2, w: 5, h: 1.8, fontSize: 120, bold: true, color: WHITE, fontFace: 'Georgia' });
  img(s, 'f_p67_w', 7.7, 4.2, { w: 4.7, name: 'Вычисление 0,67' });
  T(s, 'Если письмо шло ровно 601 мс, у R1 ушло не меньше 152,6 мс, а дальше любое разбиение равновероятно: ⅔ отрезка — правее середины', { x: 7.7, y: 5.05, w: 4.8, h: 1.1, fontSize: 16, color: WHITE });
  T(s, '✓ подтверждено стендом', { x: 7.7, y: 6.15, w: 4.8, h: 0.4, fontSize: 16, bold: true, color: LIGHTGOLD });
  s.addNotes('Переходим к (X, T): y = t − x, якобиан 1. Совместная плотность (X, T) — константа на параллелограмме max(0, t − P2) ≤ x ≤ min(t, P1). Делим на плотность суммы: при известном T первая стадия равномерна на этом отрезке. При t = 601,392 это отрезок от 152,59 до 601,39, длина P2. Вероятность, что первая стадия заняла больше половины, равна t/(2·P2) = 0,67. Стенд подтвердил.');

  // ================= 9. Convolution =================
  s = slide('Светлый', 'Модель', 'Этап 4 · свёртка', 'Плотность суммы — трапеция-ёлка');
  img(s, 'f_conv', 0.75, 1.95, { w: 5.7, name: 'Свёртка' });
  img(s, 'f_trap', 0.75, 3.05, { h: 2.35, name: 'Трапеция' });
  T(s, 'Пределы — пересечение [0; P₁] и [t − P₂; t]. При P₁ = P₂ получился бы треугольник Симпсона', { x: 0.75, y: 5.6, w: 5.7, h: 0.8, fontSize: 15, color: MUTED });
  panel(s, 6.85, 1.9, 5.65, 4.75, 'Панель плотности');
  const br = [0, 0.75 * P2, P2, 0.75 * P1, P1, 0.75 * P1 + P2, P1 + 0.75 * P2, P1 + P2].sort((a, b) => a - b);
  const ser = (a, b) => br.map(t => +(fT(t, a, b) * 10000).toFixed(3)).concat([null, null]);
  s.addChart(pres.charts.SCATTER, [
    { name: 't', values: br.concat([tau, tau]).map(v => Math.round(v)) },
    { name: 'исходный', values: ser(P1, P2) },
    { name: 'R1 × 0,75', values: ser(0.75 * P1, P2) },
    { name: 'R2 × 0,75', values: ser(P1, 0.75 * P2) },
    { name: 'порог τ', values: br.map(() => null).concat([0, 20]) },
  ], Object.assign(chartBase(), {
    x: 6.95, y: 2.0, w: 5.45, h: 4.55, chartColors: [H.dk1, H.accent1, H.accent2, H.accent4], lineSize: 3, lineDataSymbol: 'none', displayBlanksAs: 'span',
    valAxisMinVal: 0, valAxisMaxVal: 20, valAxisMajorUnit: 5, catAxisMinVal: 0, catAxisMaxVal: 1250, catAxisMajorUnit: 250, valAxisLabelFormatCode: '0',
    showValAxisTitle: true, valAxisTitle: 'f_T(t), 10⁻⁴ мс⁻¹', showCatAxisTitle: true, catAxisTitle: 't, мс', valAxisTitleFontSize: 12, catAxisTitleFontSize: 12, valAxisTitleColor: MUTED, catAxisTitleColor: MUTED,
    showLegend: true, legendPos: 'b', showTitle: true, title: 'Плотность T и порог τ = 932 мс', objectName: 'Диаграмма плотности суммы',
  }));
  s.addNotes('Плотность суммы — свёртка. Подынтегральное выражение постоянно там, где x лежит и в [0, P1], и в [t − P2, t], поэтому f_T — длина пересечения, делённая на P1·P2. Получается трапеция: рост до P2, полка до P1, спад до P1 + P2. На графике видно, как сжимается правый хвост за порогом при ускорении каждого приёмника.');

  // ================= 10. Divider 3 =================
  pres.addSection({ title: 'Прогноз' });
  divider('Прогноз', '03', 'Как снизить риск?', 'Порог, два вмешательства и контрольная серия', 's_gift', 3.6, 'Третий этап: считаем риск превышения порога и сравниваем два вмешательства.');

  // ================= 11. Risks =================
  s = slide('Светлый', 'Прогноз', 'Этап 4 · прогноз риска', 'Ускорять выгоднее первый приёмник');
  img(s, 'f_q_big', 0.75, 1.75, { h: 0.95, name: 'Формула риска' });
  T(s, [{ text: 'τ = 1,55 · E T = ', options: { color: BODY } }, { text: '932,16 мс', options: { bold: true, color: GOLD } }], { x: 7.3, y: 1.95, w: 4.8, h: 0.55, fontSize: 22, fontFace: 'Georgia' });
  const balls = [['o_navy', '0,108', 'исходно', 'q₀', INK], ['o_red', '0,013', 'R1: период × 0,75', '−9,49 п.п.', RED], ['o_green', '0,049', 'R2: период × 0,75', '−5,88 п.п.', GREEN]];
  balls.forEach(([k, v, lab, d, c], i) => {
    const x = 1.25 + i * 3.85;
    ornament(s, k, x, 2.6, 2.0, v, 30, 'Шар ' + lab);
    T(s, lab, { x: x - 0.4, y: 5.2, w: 2.8, h: 0.4, fontSize: 17, bold: true, color: c, align: 'center' });
    T(s, d, { x: x - 0.4, y: 5.58, w: 2.8, h: 0.4, fontSize: i ? 20 : 17, bold: i > 0, color: i ? c : MUTED, align: 'center', fontFace: i ? 'Georgia' : undefined });
  });
  T(s, [{ text: 'Почему R1: ', options: { bold: true, color: INK } }, { text: 'риск — площадь треугольного хвоста трапеции. Сжатие R1 укорачивает хвост на 188,5 мс, R2 — на 112,2 мс, а площадь растёт как квадрат' }], { x: 1.2, y: 6.1, w: 10.9, h: 0.6, fontSize: 15, color: BODY, align: 'center', valign: 'middle' });
  s.addNotes('Порог фиксирован: τ = 1,55·E T = 932,16 мс. Он на правом скате трапеции, поэтому риск — площадь треугольника (P1 + P2 − τ)²/(2·P1·P2). Исходно 0,108. Сжать период R1 до 75% — риск 0,013, снижение на 9,49 п.п. R2 — 0,049, снижение на 5,88 п.п. Первый эффективнее.');

  // ================= 12. Control =================
  s = slide('Светлый', 'Прогноз', 'Этап 4 · проверка', 'Контроль подтвердил порядок');
  panel(s, 0.75, 1.9, 7.3, 4.75, 'Панель контроля');
  const cnt = D.control.counts;
  s.addChart(pres.charts.BAR, [
    { name: 'расчёт q', labels: ['исходный', 'R1 × 0,75', 'R2 × 0,75'], values: [0.1082, 0.0133, 0.0494] },
    { name: 'частота в 120 проходах', labels: ['исходный', 'R1 × 0,75', 'R2 × 0,75'], values: cnt.map(c => +(c / 120).toFixed(4)) },
  ], Object.assign(chartBase(), {
    x: 0.9, y: 2.0, w: 7.0, h: 4.55, barDir: 'col', barGrouping: 'clustered', chartColors: [H.dk1, H.accent4], barGapWidthPct: 55,
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.000', dataLabelFontSize: 13, dataLabelColor: H.dk1,
    valAxisMinVal: 0, valAxisMaxVal: 0.14, valAxisMajorUnit: 0.02, valAxisLabelFormatCode: '0.00', catAxisLabelFontSize: 14,
    showLegend: true, legendPos: 'b', showTitle: true, title: 'P(T > τ): расчёт и частота', objectName: 'Диаграмма контроля',
  }));
  [['12/120', 'исходный режим', INK], ['1/120', 'R1 ускорен', RED], ['7/120', 'R2 ускорен', GREEN]].forEach(([v, l, c], i) => {
    const y = 1.95 + i * 1.0;
    T(s, v, { x: 8.55, y, w: 1.9, h: 0.7, fontSize: 32, bold: true, color: c, fontFace: 'Georgia', valign: 'middle' });
    T(s, l, { x: 10.5, y, w: 2.0, h: 0.7, fontSize: 17, color: BODY, valign: 'middle' });
  });
  T(s, 'Одни и те же 120 пар (X, Y) во всех режимах — разница только от вмешательства. Отличия от расчёта в пределах шума: σ частоты ≈ 0,028', { x: 8.55, y: 5.1, w: 3.95, h: 1.4, fontSize: 15, color: MUTED, italic: true });
  s.addNotes('Проверка на 120 новых проходах: сравниваем X + Y, 0,75X + Y и X + 0,75Y на одних и тех же парах. Превышений порога: 12, 1 и 7 из 120. Порядок совпал: R1 лучше. Частоты отличаются от расчёта из-за конечной серии, стандартная ошибка около 0,028.');

  // ================= 13. Meme =================
  s = slide('Светлый', 'Прогноз', 'Минутка юмора', 'Эволюция решения «что ускорять»');
  img(s, 'm_brain', 1.6, 1.85, { w: 10.1, h: 4.85, align: 'center', name: 'Мем «Эволюция решения»', alt: 'Мем: четыре уровня — от угадывания по T до проверки прогноза на одних и тех же 120 парах' });
  s.addNotes('Пауза: как менялся наш ответ на вопрос «что ускорять» — от угадывания по полному времени до проверки количественного прогноза.');

  // ================= 14. Divider 4 =================
  pres.addSection({ title: 'ЗБЧ и ЦПТ' });
  divider('ЗБЧ и ЦПТ', '04', 'Когда проходов много', 'Большая партия: ЗБЧ и ЦПТ', 's_snowman', 2.75, 'Четвёртый этап: переходим от одного прохода к среднему по партии.');

  // ================= 15. CLT =================
  s = slide('Светлый', 'ЗБЧ и ЦПТ', 'Этап 5 · большая партия', 'ЦПТ: прогноз 0,829 — стенд 0,837');
  img(s, 'f_musig', 0.75, 1.95, { w: 5.9, name: 'Мю и сигма' });
  img(s, 'f_clt', 0.75, 2.95, { w: 5.9, name: 'Прогноз ЦПТ' });
  ornament(s, 'o_blue', 1.0, 4.05, 1.65, '0,829', 22, 'Шар прогноз ЦПТ');
  T(s, [{ text: 'прогноз ЦПТ', options: { bold: true, color: BLUE, breakLine: true } }, { text: 'до моделирования', options: { color: MUTED, fontSize: 14 } }], { x: 2.75, y: 5.1, w: 1.6, h: 0.8, fontSize: 16 });
  ornament(s, 'o_green', 4.35, 4.05, 1.65, '0,837', 22, 'Шар результат стенда');
  T(s, [{ text: 'стенд', options: { bold: true, color: GREEN, breakLine: true } }, { text: '251 из 300', options: { color: MUTED, fontSize: 14 } }], { x: 6.1, y: 5.1, w: 1.2, h: 0.8, fontSize: 16 });
  panel(s, 7.25, 1.9, 5.25, 4.75, 'Панель гистограммы');
  const M = D.batches['100']; const lo = 520, wd = 10, nb = 16;
  const counts = Array(nb).fill(0); M.forEach(v => { const k = Math.floor((v - lo) / wd); if (k >= 0 && k < nb) counts[k]++; });
  const sm = sigma / 10, hl = [], expv = [];
  for (let k = 0; k < nb; k++) { const a = lo + k * wd; hl.push(String(a + wd / 2)); expv.push(+(300 * (Phi((a + wd - mu) / sm) - Phi((a - mu) / sm))).toFixed(2)); }
  s.addChart([
    { type: pres.charts.BAR, data: [{ name: 'частота среди 300 партий', labels: hl, values: counts }], options: { chartColors: [H.accent3], barGapWidthPct: 12 } },
    { type: pres.charts.LINE, data: [{ name: 'нормальное приближение', labels: hl, values: expv }], options: { chartColors: [H.accent1], lineSize: 3, lineDataSymbol: 'none', lineSmooth: true } },
  ], Object.assign(chartBase(), {
    x: 7.35, y: 2.0, w: 5.05, h: 4.55, valAxisMinVal: 0, valAxisLabelFormatCode: '0', catAxisLabelFontSize: 10, catAxisLabelRotate: -45,
    showLegend: true, legendPos: 'b', showTitle: true, title: 'Средние 300 партий, n = 100 (мс)', objectName: 'Гистограмма средних',
  }));
  s.addNotes('Для одного прохода μ = 601,39 мс, σ ≈ 253,3 мс. Для среднего 100 независимых проходов стандартное отклонение в 10 раз меньше — 25,3 мс. Порог 1,04μ = 625,45 мс. По ЦПТ Φ(0,9497) ≈ 0,829 — прогноз зафиксировали до моделирования. На 300 партиях — 251, частота 0,837; отличие 0,008 меньше стандартной ошибки 0,022.');

  // ================= 16. LLN =================
  s = slide('Светлый', 'ЗБЧ и ЦПТ', 'Этап 5 · ЗБЧ', 'Снежок разброса тает');
  const sn = [['n = 5', 113.3, '0,603', '0,584'], ['n = 20', 56.6, '0,620', '0,664'], ['n = 100', 25.3, '0,837', '0,829']];
  const base = 4.3;
  sn.forEach(([n, sd, f, th], i) => {
    const d = 2.3 * sd / 113.3, cx = 1.75 + i * 2.35;
    s.addShape(pres.shapes.OVAL, { x: cx - d / 2, y: base - d, w: d, h: d, fill: { color: WHITE }, line: { color: 'B9D3EA', width: 2.5 }, shadow: shadow(), objectName: 'Снежок ' + n });
    T(s, n, { x: cx - 1.1, y: base + 0.15, w: 2.2, h: 0.45, fontSize: 20, bold: true, color: i === 2 ? RED : INK, align: 'center', fontFace: 'Georgia' });
    T(s, 'σ/√n ≈ ' + fmt(sd, 0) + ' мс', { x: cx - 1.1, y: base + 0.6, w: 2.2, h: 0.4, fontSize: 16, bold: true, color: BLUE, align: 'center' });
    T(s, 'стенд ' + f + ' · ЦПТ ' + th, { x: cx - 1.15, y: base + 1.0, w: 2.3, h: 0.4, fontSize: 13, color: MUTED, align: 'center' });
  });
  img(s, 'm_dice', 7.95, 1.95, { w: 4.5, name: 'Мем «Новогодняя статистика»', alt: 'Мем: один проход — кубик, среднее 100 проходов — ёлка' });
  T(s, [{ text: 'ЗБЧ: ', options: { bold: true, color: BLUE } }, { text: 'среднее партии стягивается к μ = 601,4 мс.  ' }, { text: 'ЦПТ: ', options: { bold: true, color: RED } }, { text: 'его форма близка к нормальной, хотя сам T — трапеция' }], { x: 7.95, y: 4.25, w: 4.5, h: 1.25, fontSize: 16, color: BODY });
  T(s, 'Среднее партии ≠ время завершения всей партии: то был бы max Tᵢ', { x: 7.95, y: 5.6, w: 4.5, h: 0.7, fontSize: 14, color: MUTED, italic: true });
  s.addNotes('Режимы n = 5 и n = 20 дополнительные. Разброс среднего падает как σ/√n: 113, 57, 25 мс — снежки всё меньше. При малых n нормальное приближение грубее, при n = 100 частота и прогноз почти совпали. Среднее индивидуальное время партии — не время завершения всей параллельной партии, для того нужен максимум.');

  // ================= 17. Conclusions =================
  pres.addSection({ title: 'Итоги' });
  s = slide('Тёмный', 'Итоги', 'Итоги', 'Что мы выяснили');
  const cc = [['o_red', 'Датчик B необходим', 'по одному T вклад стадий не определить: одна сумма — много разбиений'], ['o_blue', 'Условие T = t', 'X | T равномерна; при T = E T вероятность X > T/2 равна 0,67'],
    ['o_green', 'Ускорять R1', 'риск 0,108 → 0,013 (−9,49 п.п.) против 0,049 у R2; контроль: 12 / 1 / 7 из 120'], ['o_gold', 'ЦПТ работает', 'прогноз 0,829 против 251/300 = 0,837 на 300 партиях по 100 проходов']];
  cc.forEach(([k, h, t], i) => {
    const x = 0.75 + (i % 2) * 6.0, y = 2.0 + Math.floor(i / 2) * 2.0;
    ornament(s, k, x, y - 0.25, 1.15, String(i + 1), 24, 'Шар ' + (i + 1));
    T(s, h, { x: x + 1.4, y: y + 0.15, w: 4.3, h: 0.5, fontSize: 24, bold: true, color: WHITE, fontFace: 'Georgia' });
    T(s, t, { x: x + 1.4, y: y + 0.7, w: 4.3, h: 1.0, fontSize: 17, color: 'D2E1EE' });
  });
  s.addNotes('Итог: датчик B был необходим; построили модель из двух независимых равномерных задержек; условная вероятность 0,67; свёртка дала трапецию; ускорение первого приёмника снижает риск сильнее; ЦПТ для n = 100 подтвердилась на 300 партиях.');

  // ================= 18. Thanks =================
  s = pres.addSlide({ masterName: 'Раздел', sectionTitle: 'Итоги' });
  img(s, 't_thanks', 0.7, 1.25, { w: 5.2, name: 'Спасибо!', alt: 'Спасибо!' });
  T(s, 'С наступающим 2027 годом! Пусть все сообщения приходят раньше порога τ', { x: 0.85, y: 2.85, w: 6.3, h: 1.0, fontSize: 19, color: 'E3ECF5', italic: true, fontFace: 'Georgia' });
  T(s, 'Готовы ответить на вопросы', { x: 0.85, y: 4.0, w: 5, h: 0.45, fontSize: 18, bold: true, color: LIGHTGOLD });
  img(s, 's_mug', 1.1, 4.45, { w: 2.0, name: 'Кружка какао' });
  img(s, 'm_final', 7.3, 1.35, { w: 5.25, name: 'Мем «Проверено»', alt: 'Мем: когда стенд написал «условная вероятность проверена» — P = 0,67 с первой попытки' });
  s.addNotes('Спасибо! Готовы ответить на вопросы: зачем нужен датчик B, откуда границы условной плотности и свёртки, почему порог общий и как ЦПТ применяется к среднему времени.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('ok', OUT);
})();
