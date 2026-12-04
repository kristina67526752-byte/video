const pptxgen = require('pptxgenjs');
const fs = require('fs');
const React = require('react');
const RDS = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa6');
const { applyTheme } = require('/root/.claude/skills/synced/e70e6ec1-fcaf-491d-b69d-21c5de7dcaed_ca48b7ba-a793-4688-8eb7-e5d893a84a53/pptx/scripts/apply_theme.js');

const OUT = process.argv[2] || 'deck.pptx';
const THEME = {
  name: 'Зимняя лаба',
  headFontFace: 'Calibri', bodyFontFace: 'Calibri',
  colors: {
    dk1: '1E3A5F', lt1: 'FFFFFF', dk2: '2E4A6B', lt2: 'EAF4FA',
    accent1: 'C8374A', accent2: '2E7D5B', accent3: '3E8CC4', accent4: 'D99A1E', accent5: '9FB7CC', accent6: '6D8BA6',
    hlink: '3E8CC4', folHlink: '2E4A6B',
  },
};
const H = THEME.colors;
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: 'Calibri', bodyFontFace: 'Calibri' };
pres.title = 'ЛР 3-4. Две стадии: от скрытого времени к прогнозу. ФБИТ, вариант 15';
pres.author = 'Горбатко Вероника, Серова Марина';
const C = pres.SchemeColor;
const INK = C.text1, NAVY2 = C.text2, WHITE = C.background1, ICEBG = C.background2;
const RED = C.accent1, GREEN = C.accent2, BLUE = C.accent3, GOLD = C.accent4, FROST = C.accent5, SLATE = C.accent6;
const BODY = '33485F', MUTED = '6B7C8F';

// ---------- data ----------
const D = JSON.parse(fs.readFileSync('sim.json'));
const m1 = D.m1, m2 = D.m2, P1 = 2 * m1, P2 = 2 * m2, mu = m1 + m2, tau = 1.55 * mu;
const sigma = Math.sqrt((m1 * m1 + m2 * m2) / 3);
const erf = x => { const t = 1 / (1 + .3275911 * Math.abs(x)); const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; };
const Phi = z => .5 * (1 + erf(z / Math.SQRT2));
const fT = (t, a, b) => { const lo = Math.min(a, b), hi = Math.max(a, b); if (t <= 0 || t >= a + b) return 0; if (t < lo) return t / (a * b); if (t < hi) return 1 / hi; return (a + b - t) / (a * b); };
const meta = JSON.parse(fs.readFileSync('r/meta.json'));
const png = f => 'image/png;base64,' + fs.readFileSync('r/' + f + '.png').toString('base64');
const fmt = (v, d) => v.toFixed(d).replace('.', ',');

async function icon(name, hex, size = 256) {
  const svg = RDS.renderToStaticMarkup(React.createElement(fa[name], { color: '#' + hex, size }));
  return 'image/png;base64,' + (await sharp(Buffer.from(svg)).png().toBuffer()).toString('base64');
}

(async () => {
  const BG_LIGHT = png('bg_light'), BG_TITLE = png('bg_title'), BG_DARK = png('bg_dark'), TREE = png('tree');
  const I = {};
  for (const [n, c] of [['FaTowerBroadcast', 'FFFFFF'], ['FaCircleCheck', H.accent2], ['FaCircleXmark', H.accent1], ['FaWaveSquare', H.accent3], ['FaLightbulb', H.accent4],
    ['FaArrowRight', H.accent5], ['FaRuler', H.accent3], ['FaClock', H.accent3], ['FaSnowflake', H.accent3], ['FaSnowflake', 'FFFFFF'], ['FaCodeBranch', H.accent3], ['FaScaleBalanced', H.accent3],
    ['FaShuffle', H.accent3], ['FaLayerGroup', H.accent3], ['FaBolt', 'FFFFFF'], ['FaGift', 'FFFFFF'], ['FaStar', H.accent4]]) I[n + c] = await icon(n, c);
  const ic = (n, c) => I[n + c];

  // ---------- layouts ----------
  pres.defineSlideMaster({
    title: 'Титул', background: { data: BG_TITLE },
    objects: [
      { placeholder: { options: { name: 'title', type: 'title', x: 0.75, y: 2.05, w: 7.3, h: 2.0, fontSize: 48, bold: true, color: WHITE, valign: 'bottom', align: 'left', margin: 0 }, text: '' } },
      { placeholder: { options: { name: 'body', type: 'body', x: 0.75, y: 4.2, w: 7.0, h: 0.9, fontSize: 20, color: 'CFE3F3', valign: 'top', align: 'left', margin: 0 }, text: '' } },
    ],
  });
  pres.defineSlideMaster({
    title: 'Контент светлый', background: { data: BG_LIGHT },
    objects: [
      { placeholder: { options: { name: 'body', type: 'body', x: 0.6, y: 0.42, w: 9, h: 0.32, fontSize: 13, bold: true, color: RED, charSpacing: 2, margin: 0 }, text: '' } },
      { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.76, w: 10.9, h: 0.8, fontSize: 34, bold: true, color: INK, valign: 'top', align: 'left', margin: 0 }, text: '' } },
    ],
    slideNumber: { x: 12.15, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: MUTED, align: 'right' },
  });
  pres.defineSlideMaster({
    title: 'Контент тёмный', background: { data: BG_DARK },
    objects: [
      { placeholder: { options: { name: 'body', type: 'body', x: 0.6, y: 0.42, w: 9, h: 0.32, fontSize: 13, bold: true, color: 'F4C64E', charSpacing: 2, margin: 0 }, text: '' } },
      { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.76, w: 10.9, h: 0.8, fontSize: 34, bold: true, color: WHITE, valign: 'top', align: 'left', margin: 0 }, text: '' } },
    ],
    slideNumber: { x: 12.15, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: 'A9C3D8', align: 'right' },
  });

  // ---------- helpers ----------
  const shadow = () => ({ type: 'outer', color: '1E3A5F', opacity: 0.12, blur: 12, offset: 3, angle: 90 });
  const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 16, color: INK, valign: 'top' }, o));
  const card = (s, x, y, w, h, fill, name, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h, rectRadius: 0.14, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name }, o));
  const wcard = (s, x, y, w, h, name) => card(s, x, y, w, h, WHITE, name, { shadow: shadow() });
  // formula image: fit into box (w,h) keeping aspect; align left/center
  const formula = (s, key, x, y, maxW, maxH, align = 'left', name) => {
    const [pw, ph] = meta[key]; const k = Math.min(maxW / pw, maxH / ph); const w = pw * k, h = ph * k;
    const xx = align === 'center' ? x + (maxW - w) / 2 : x;
    s.addImage({ data: png(key), x: xx, y, w, h, objectName: name || 'Формула ' + key, altText: name || 'Формула' });
    return { w, h };
  };
  const emoji = (s, key, x, y, d, name) => { const [pw, ph] = meta[key]; const k = d / Math.max(pw, ph); s.addImage({ data: png(key), x: x + (d - pw * k) / 2, y: y + (d - ph * k) / 2, w: pw * k, h: ph * k, objectName: name || 'Эмодзи', altText: name || 'Эмодзи' }); };
  const content = (sec, eyebrow, title, dark) => {
    const s = pres.addSlide({ masterName: dark ? 'Контент тёмный' : 'Контент светлый', sectionTitle: sec });
    s.addText(eyebrow.toUpperCase(), { placeholder: 'body' });
    s.addText(title, { placeholder: 'title' });
    return s;
  };
  // meme card: caption + rows [emojiKey, text, sub]
  const meme = (s, x, y, w, caption, rows, rowH = 0.95, name = 'Мем') => {
    const h = 0.5 + rows.length * rowH;
    card(s, x, y, w, h, WHITE, name + ' — рамка', { line: { color: INK, width: 1.5 }, shadow: shadow(), rectRadius: 0.12 });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.5, rectRadius: 0.12, fill: { color: INK }, line: { color: INK, width: 0 }, objectName: name + ' — шапка' });
    s.addShape(pres.shapes.RECTANGLE, { x, y: 0.3 + y, w, h: 0.2, fill: { color: INK }, line: { color: INK, width: 0 }, objectName: name + ' — шапка низ' });
    T(s, caption, { x: x + 0.15, y, w: w - 0.3, h: 0.5, fontSize: 14, bold: true, color: WHITE, align: 'center', valign: 'middle', charSpacing: 1 });
    rows.forEach(([ek, txt, sub, tint], i) => {
      const yy = y + 0.5 + i * rowH;
      if (i > 0) s.addShape(pres.shapes.LINE, { x, y: yy, w, h: 0, line: { color: 'C9D3DD', width: 1 }, objectName: name + ' — разделитель' });
      if (tint) s.addShape(pres.shapes.RECTANGLE, { x: x + 0.02, y: yy + 0.02, w: 1.05, h: rowH - (i === rows.length - 1 ? 0.12 : 0.04), fill: { color: tint }, line: { color: tint, width: 0 }, objectName: name + ' — фон эмодзи' });
      emoji(s, ek, x + 0.17, yy + (rowH - 0.72) / 2, 0.72, name + ' — эмодзи');
      const runs = [{ text: txt, options: { bold: true, color: INK, fontSize: 15 } }];
      if (sub) runs.push({ text: '\n' + sub, options: { color: MUTED, fontSize: 13 } });
      T(s, runs, { x: x + 1.25, y: yy + 0.05, w: w - 1.4, h: rowH - 0.1, valign: 'middle' });
    });
    return h;
  };
  const chartBase = () => ({
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt',
    valGridLine: { color: 'DCE6EE', size: 0.75 }, catGridLine: { style: 'none' }, catAxisLineColor: 'B9C6D3', valAxisLineShow: false,
    legendFontFace: '+mn-lt', legendFontSize: 12, legendColor: H.dk1, titleFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt',
  });

  // ================= 1. Title =================
  pres.addSection({ title: 'Вступление' });
  let s = pres.addSlide({ masterName: 'Титул', sectionTitle: 'Вступление' });
  T(s, 'ТЕОРИЯ ВЕРОЯТНОСТЕЙ · ЛАБОРАТОРНАЯ РАБОТА № 3-4', { x: 0.75, y: 1.55, w: 7.5, h: 0.4, fontSize: 14, bold: true, color: 'F4C64E', charSpacing: 2 });
  s.addText('Две стадии: от скрытого времени к прогнозу', { placeholder: 'title' });
  s.addText('ФБИТ · вариант 15 · доставка тревожного сообщения через два спящих радиоузла', { placeholder: 'body' });
  card(s, 0.75, 5.45, 5.6, 0.95, '2B4C72', 'Плашка авторов', { transparency: 25 });
  T(s, [{ text: 'Выполнили: ', options: { color: 'A9C3D8' } }, { text: 'Горбатко Вероника, Серова Марина', options: { bold: true, color: WHITE } }], { x: 1.0, y: 5.45, w: 5.2, h: 0.95, fontSize: 17, valign: 'middle' });
  s.addImage({ data: TREE, x: 8.35, y: 1.05, w: 4.5, h: 4.95, objectName: 'Ёлка', altText: 'Новогодняя ёлка с подарками' });
  card(s, 9.55, 6.15, 2.1, 0.55, RED, 'Плашка формулы', { line: { color: 'F4C64E', width: 1.5 }, rectRadius: 0.27 });
  formula(s, 'f_tt', 9.55, 6.22, 2.1, 0.42, 'center', 'Формула T = X + Y');
  s.addNotes('Здравствуйте! Мы — Вероника Горбатко и Марина Серова, вариант 15, направление ФБИТ. Исследуем время доставки тревожного сообщения через два радиоприёмника с периодическими окнами связи: от первых измерений полного времени до модели, прогноза риска задержки и проверки ЦПТ.');

  // ================= 2. Setup =================
  s = content('Вступление', 'Постановка', 'Сообщение ждёт два окна связи');
  const nodes = [['e_siren', 'Датчик', 'событие A'], ['e_antenna', 'Приёмник R1', 'событие B'], ['e_antenna', 'Приёмник R2', ''], ['e_office', 'Центр', 'событие C']];
  nodes.forEach(([ek, n, ev], i) => {
    const x = 0.75 + i * 3.2;
    s.addShape(pres.shapes.OVAL, { x, y: 1.95, w: 1.35, h: 1.35, fill: { color: WHITE }, line: { color: i === 1 ? RED : i === 2 ? GREEN : SLATE, width: 3 }, shadow: shadow(), objectName: 'Узел ' + n });
    emoji(s, ek, x + 0.3, 2.25, 0.75, n);
    T(s, n, { x: x - 0.4, y: 3.42, w: 2.15, h: 0.4, fontSize: 18, bold: true, align: 'center' });
    if (ev) T(s, ev, { x: x - 0.4, y: 3.8, w: 2.15, h: 0.35, fontSize: 14, color: MUTED, align: 'center' });
    if (i < 3) {
      const ax = x + 1.5;
      s.addShape(pres.shapes.LINE, { x: ax, y: 2.62, w: 1.55, h: 0, line: { color: i === 0 ? RED : i === 1 ? GREEN : FROST, width: 3, endArrowType: 'triangle' }, objectName: 'Стрелка ' + (i + 1) });
      const lab = i === 0 ? 'ждёт окна R1: X' : i === 1 ? 'ждёт окна R2: Y' : 'мгновенно';
      T(s, lab, { x: ax - 0.1, y: 2.12, w: 1.75, h: 0.4, fontSize: 14, bold: i < 2, color: i === 0 ? RED : i === 1 ? GREEN : MUTED, align: 'center' });
    }
  });
  const par = [['Период окон R1', 'P₁ = 753,984 мс', RED], ['Период окон R2', 'P₂ = 448,8 мс', GREEN], ['Среднее время доставки', 'E T = 601,392 мс', BLUE]];
  par.forEach(([k, v, c], i) => {
    const x = 0.6 + i * 4.1;
    wcard(s, x, 4.5, 3.8, 1.25, 'Параметр ' + (i + 1));
    T(s, k, { x: x + 0.3, y: 4.65, w: 3.3, h: 0.35, fontSize: 14, color: MUTED });
    T(s, v, { x: x + 0.3, y: 5.0, w: 3.4, h: 0.6, fontSize: 26, bold: true, color: c });
  });
  s.addImage({ data: ic('FaShuffle', H.accent3), x: 0.65, y: 6.12, w: 0.34, h: 0.34, objectName: 'Иконка фаз' });
  T(s, 'Фазы обоих расписаний заново и независимо разыгрываются перед каждым опытом; журнал видит только T = X + Y', { x: 1.15, y: 6.02, w: 11.5, h: 0.55, fontSize: 15, color: BODY, valign: 'middle' });
  s.addNotes('Охранный датчик отправляет сообщение через два ретранслятора. Каждый открывает короткое окно приёма с периодом P1 или P2. Сообщение ждёт ближайшего окна сначала у R1 — это X, потом у R2 — это Y. Сначала прибор показывает только полное время T = X + Y. Периоды нашего варианта: 753,984 и 448,8 мс.');

  // ================= 3. Stage 1 =================
  pres.addSection({ title: 'Наблюдения' });
  s = content('Наблюдения', 'Этап 1 · только полное время', 'По одному T вклад стадий не узнать');
  wcard(s, 0.6, 1.9, 7.0, 4.85, 'Панель журнала T');
  const preCols = D.pre.map(t => t < 600 ? H.accent2 : H.accent5);
  s.addChart(pres.charts.BAR, [{ name: 'T, мс', labels: D.pre.map((_, i) => '№' + (i + 1)), values: D.pre.map(v => Math.round(v * 10) / 10) }], Object.assign(chartBase(), {
    x: 0.75, y: 2.0, w: 6.7, h: 3.3, barDir: 'col', chartColors: preCols, barGapWidthPct: 35, showLegend: false,
    showTitle: true, title: '13 полных времён T, мс (зелёные — меньше 600 мс)', titleFontSize: 14, titleColor: H.dk1,
    valAxisMinVal: 0, valAxisMaxVal: 1200, valAxisMajorUnit: 300, valAxisLabelFormatCode: '0', objectName: 'Диаграмма T до датчика',
  }));
  formula(s, 'f_frac', 0.95, 5.45, 6.3, 0.85, 'center', 'Эмпирическая доля 6/13');
  T(s, 'выборочная доля, а не вероятность: по модели F(600) ≈ 0,498', { x: 0.95, y: 6.3, w: 6.3, h: 0.35, fontSize: 13, color: MUTED, align: 'center' });
  meme(s, 8.0, 1.9, 4.75, 'ОЖИДАНИЕ И РЕАЛЬНОСТЬ', [
    ['e_monocle', 'Ожидание: «по T сразу видно, какой приёмник тормозит»', '', 'FBE9EC'],
    ['e_melt', 'Реальность: 131,57 + 371,92 = 371,92 + 131,57', 'обе пары дают T = 503,49 мс', 'E6F3EC'],
  ], 1.2, 'Мем ожидание-реальность');
  wcard(s, 8.0, 5.2, 4.75, 1.55, 'Вывод этапа 1');
  T(s, [{ text: 'Чего не хватает: ', options: { bold: true, color: RED } }, { text: 'момента B. По сумме известен только закон T, но не то, как T делится между X и Y.' }], { x: 8.25, y: 5.32, w: 4.3, h: 1.35, fontSize: 15, color: BODY, valign: 'middle' });
  s.addNotes('Сначала 13 опытов, видно только T. Двигаем границу 600 мс: раньше неё закончились 6 проходов из 13, доля 0,4615 — это эмпирическая функция распределения, а не точная вероятность. Определить, какой приёмник задерживает, нельзя: одна и та же запись T = 503,49 получается и при X = 131,57, Y = 371,92, и наоборот. Нужна промежуточная метка.');

  // ================= 4. Sensor B =================
  s = content('Наблюдения', 'Этап 1 · датчик B', 'Датчик B разделил T на X и Y');
  wcard(s, 0.6, 1.9, 7.6, 4.85, 'Панель трасс');
  const labs = D.post.map((_, i) => '№' + (14 + i));
  s.addChart(pres.charts.BAR, [
    { name: 'X — ожидание R1', labels: labs, values: D.post.map(r => Math.round(r.x * 10) / 10) },
    { name: 'Y — ожидание R2', labels: labs, values: D.post.map(r => Math.round(r.y * 10) / 10) },
  ], Object.assign(chartBase(), {
    x: 0.75, y: 2.0, w: 7.3, h: 4.65, barDir: 'bar', barGrouping: 'stacked', chartColors: [H.accent1, H.accent2], barGapWidthPct: 40,
    catAxisOrientation: 'maxMin', valAxisMinVal: 0, valAxisMaxVal: 1000, valAxisMajorUnit: 200, valAxisLabelFormatCode: '0',
    showLegend: true, legendPos: 'b', showTitle: true, title: '12 трасс после подключения B, мс', titleFontSize: 14, titleColor: H.dk1, objectName: 'Диаграмма трасс X+Y',
  }));
  const r14 = D.post[0];
  wcard(s, 8.6, 1.9, 4.15, 1.6, 'Карточка 9 из 12');
  T(s, '9 из 12', { x: 8.9, y: 2.0, w: 3.7, h: 0.75, fontSize: 40, bold: true, color: RED });
  T(s, 'проходов: X > Y — метка B чаще во второй половине трассы', { x: 8.9, y: 2.75, w: 3.7, h: 0.7, fontSize: 14, color: BODY });
  wcard(s, 8.6, 3.7, 4.15, 1.35, 'Карточка записи 14');
  T(s, 'Запись № 14', { x: 8.9, y: 3.8, w: 3.6, h: 0.35, fontSize: 14, bold: true, color: MUTED });
  T(s, [{ text: 'X = ' + fmt(r14.x, 2), options: { color: RED, bold: true } }, { text: '  +  ' }, { text: 'Y = ' + fmt(r14.y, 2), options: { color: GREEN, bold: true } }, { text: '\nT = ' + fmt(r14.t, 2) + ' мс', options: { bold: true } }], { x: 8.9, y: 4.15, w: 3.7, h: 0.8, fontSize: 18 });
  card(s, 8.6, 5.25, 4.15, 1.5, 'FBE9EC', 'Задним числом нельзя');
  s.addImage({ data: ic('FaCircleXmark', H.accent1), x: 8.85, y: 5.45, w: 0.38, h: 0.38, objectName: 'Крестик' });
  T(s, 'Старые записи не дополнить: B не был зафиксирован, а x + y = Tᵢ имеет бесконечно много решений', { x: 9.4, y: 5.35, w: 3.2, h: 1.3, fontSize: 14, color: BODY, valign: 'middle' });
  s.addNotes('Прогноз до подключения: метка B окажется между A и C; ближе к C, если X > Y. После подключения 12 новых проходов: в 9 из 12 X больше Y — ожидаемо, ведь период R1 больше. Пример — запись № 14: X = 131,57, Y = 371,92, T = 503,49. Старые записи дополнить нельзя: момент B не измерялся.');

  // ================= 5. Model =================
  pres.addSection({ title: 'Модель' });
  s = content('Модель', 'Этап 2 · вероятностная модель', 'Две независимые равномерные задержки');
  wcard(s, 0.6, 1.9, 6.6, 2.55, 'Панель законов');
  s.addImage({ data: ic('FaClock', H.accent3), x: 0.9, y: 2.1, w: 0.36, h: 0.36, objectName: 'Иконка часов' });
  T(s, 'Сообщение приходит в случайную фазу расписания — ожидание ближайшего окна равномерно на периоде', { x: 1.4, y: 2.02, w: 5.6, h: 0.75, fontSize: 15, color: BODY });
  formula(s, 'f_laws', 0.9, 2.85, 5.9, 0.42, 'left', 'X и Y равномерны');
  formula(s, 'f_joint', 0.9, 3.35, 5.9, 0.95, 'left', 'Совместная плотность');
  card(s, 0.6, 4.65, 3.2, 2.1, 'E6F3EC', 'Независимость да');
  s.addImage({ data: ic('FaCircleCheck', H.accent2), x: 0.85, y: 4.85, w: 0.36, h: 0.36, objectName: 'Галочка' });
  T(s, 'Независимы', { x: 1.3, y: 4.83, w: 2.4, h: 0.4, fontSize: 17, bold: true, color: GREEN });
  T(s, 'фазы разыгрываются заново и независимо в каждом опыте', { x: 0.85, y: 5.35, w: 2.8, h: 1.3, fontSize: 14, color: BODY });
  card(s, 4.0, 4.65, 3.2, 2.1, 'FBE9EC', 'Независимость нет');
  s.addImage({ data: ic('FaCircleXmark', H.accent1), x: 4.25, y: 4.85, w: 0.36, h: 0.36, objectName: 'Крестик' });
  T(s, 'Где нарушится', { x: 4.7, y: 4.83, w: 2.4, h: 0.4, fontSize: 17, bold: true, color: RED });
  T(s, 'реальная сеть с фиксированными фазами: Y задан сдвигом между расписаниями', { x: 4.25, y: 5.35, w: 2.8, h: 1.3, fontSize: 14, color: BODY });
  wcard(s, 7.5, 1.9, 5.25, 4.85, 'Панель точек');
  const pts = D.control.pairs.map(p => [p[0], p[1]]);
  const st = D.post.map(r => [r.x, r.y]);
  const xs = pts.map(p => p[0]).concat(st.map(p => p[0]));
  s.addChart(pres.charts.SCATTER, [
    { name: 'X', values: xs.map(v => Math.round(v)) },
    { name: '120 контрольных пар', values: pts.map(p => Math.round(p[1])).concat(st.map(() => null)) },
    { name: '12 пар этапа 1', values: pts.map(() => null).concat(st.map(p => Math.round(p[1]))) },
  ], Object.assign(chartBase(), {
    x: 7.6, y: 2.0, w: 5.05, h: 4.65, chartColors: [H.accent3, H.accent1], lineSize: 0, lineDataSymbol: 'circle', lineDataSymbolSize: 6,
    valAxisMinVal: 0, valAxisMaxVal: 450, valAxisMajorUnit: 150, catAxisMinVal: 0, catAxisMaxVal: 760, catAxisMajorUnit: 250, valAxisLabelFormatCode: '0', catAxisLabelFormatCode: '0',
    showValAxisTitle: true, valAxisTitle: 'Y, мс', showCatAxisTitle: true, catAxisTitle: 'X, мс', valAxisTitleFontSize: 12, catAxisTitleFontSize: 12, valAxisTitleColor: MUTED, catAxisTitleColor: MUTED,
    showLegend: true, legendPos: 'b', showTitle: true, title: 'Точки заполняют прямоугольник [0; P₁] × [0; P₂]', titleFontSize: 14, titleColor: H.dk1, objectName: 'Диаграмма пар X, Y',
  }));
  s.addNotes('Почему равномерно: сообщение приходит в случайный момент относительно расписания окон, и время до ближайшего окна равномерно на периоде. X ~ U(0, P1), Y ~ U(0, P2). Стадии независимы, потому что фазы на стенде разыгрываются заново и независимо в каждом опыте. Совместная плотность — произведение, константа 1/(P1·P2) на прямоугольнике. В реальной сети с фиксированными фазами независимость нарушится: Y будет определяться сдвигом между расписаниями.');

  // ================= 6. Conditional =================
  s = content('Модель', 'Этап 3 · условное распределение', 'Что скрывает известное полное время');
  wcard(s, 0.6, 1.9, 6.9, 4.85, 'Панель вывода');
  T(s, '1. Замена (X, Y) → (X, T), T = X + Y', { x: 0.9, y: 2.05, w: 6.3, h: 0.35, fontSize: 15, bold: true, color: BLUE });
  formula(s, 'f_jac', 0.9, 2.45, 6.2, 0.75, 'left', 'Якобиан');
  T(s, '2. Совместная плотность на параллелограмме', { x: 0.9, y: 3.35, w: 6.3, h: 0.35, fontSize: 15, bold: true, color: BLUE });
  formula(s, 'f_xt', 0.9, 3.75, 6.3, 0.55, 'left', 'Плотность X, T');
  T(s, '3. Делим на f_T(t): X при известном T равномерна', { x: 0.9, y: 4.5, w: 6.3, h: 0.35, fontSize: 15, bold: true, color: BLUE });
  formula(s, 'f_cond', 0.9, 4.95, 6.0, 0.75, 'left', 'Условная плотность');
  T(s, 'При t = E T = 601,392 мс: X | T=t ~ U(152,59; 601,39)', { x: 0.9, y: 6.0, w: 6.3, h: 0.5, fontSize: 15, color: BODY });
  card(s, 7.8, 1.9, 4.95, 4.85, RED, 'Карточка 0,67');
  T(s, 'P(X > T/2 | T = E T)', { x: 8.1, y: 2.1, w: 4.4, h: 0.4, fontSize: 17, bold: true, color: 'FFE3E7' });
  T(s, '0,67', { x: 8.1, y: 2.45, w: 4.4, h: 1.35, fontSize: 80, bold: true, color: WHITE });
  card(s, 8.1, 3.9, 4.35, 0.95, WHITE, 'Подложка формулы 0,67');
  formula(s, 'f_p67', 8.2, 3.97, 4.15, 0.8, 'center', 'Вычисление вероятности 0,67');
  T(s, 'Если сообщение шло ровно 601 мс, то R2 «съел» не больше 448,8 мс — значит, у R1 ушло минимум 152,6 мс. Две трети возможных значений X правее середины.', { x: 8.1, y: 5.0, w: 4.4, h: 1.25, fontSize: 14, color: WHITE });
  T(s, '✓ проверено на стенде', { x: 8.1, y: 6.3, w: 4.4, h: 0.35, fontSize: 14, bold: true, color: 'F4C64E' });
  s.addNotes('Переходим к (X, T): обратное преобразование y = t − x, якобиан 1. Совместная плотность (X, T) — та же константа на параллелограмме max(0, t−P2) ≤ x ≤ min(t, P1). Делим на плотность суммы — условное распределение X при известном T равномерно на этом отрезке. При t = 601,392 отрезок от 152,59 до 601,39 длиной P2. Вероятность, что первая стадия заняла больше половины, равна t/(2·P2) = 0,67. Стенд ответ подтвердил.');

  // ================= 7. Convolution =================
  s = content('Модель', 'Этап 4 · свёртка', 'Плотность суммы — трапеция-ёлка');
  wcard(s, 0.6, 1.9, 5.9, 4.85, 'Панель свёртки');
  formula(s, 'f_conv', 0.85, 2.1, 5.4, 0.85, 'left', 'Свёртка');
  T(s, 'Пределы — пересечение [0; P₁] и [t − P₂; t]:', { x: 0.85, y: 3.1, w: 5.4, h: 0.35, fontSize: 15, color: BODY });
  formula(s, 'f_trap', 0.85, 3.55, 5.2, 2.15, 'left', 'Трапеция');
  T(s, 'T ∈ [0; 1202,78] мс. При P₁ = P₂ — треугольник (закон Симпсона)', { x: 0.85, y: 5.9, w: 5.4, h: 0.7, fontSize: 14, color: MUTED });
  wcard(s, 6.8, 1.9, 5.95, 4.85, 'Панель графика плотности');
  const br = [0, 0.75 * P2, P2, 0.75 * P1, P1, 0.75 * P1 + P2, P1 + 0.75 * P2, P1 + P2].sort((a, b) => a - b);
  const xsT = br.concat([tau, tau]);
  const ser = (a, b) => br.map(t => +(fT(t, a, b) * 10000).toFixed(3)).concat([null, null]);
  s.addChart(pres.charts.SCATTER, [
    { name: 't', values: xsT.map(v => Math.round(v)) },
    { name: 'исходный режим', values: ser(P1, P2) },
    { name: 'R1 ускорен (0,75·P₁)', values: ser(0.75 * P1, P2) },
    { name: 'R2 ускорен (0,75·P₂)', values: ser(P1, 0.75 * P2) },
    { name: 'порог τ = 932,16', values: br.map(() => null).concat([0, 20]) },
  ], Object.assign(chartBase(), {
    x: 6.9, y: 2.0, w: 5.75, h: 4.65, chartColors: [H.dk1, H.accent1, H.accent2, H.accent4], lineSize: 2.5, lineDataSymbol: 'none', displayBlanksAs: 'span',
    valAxisMinVal: 0, valAxisMaxVal: 20, valAxisMajorUnit: 5, catAxisMinVal: 0, catAxisMaxVal: 1250, catAxisMajorUnit: 250, valAxisLabelFormatCode: '0',
    showValAxisTitle: true, valAxisTitle: 'f_T(t), 10⁻⁴ мс⁻¹', showCatAxisTitle: true, catAxisTitle: 't, мс', valAxisTitleFontSize: 12, catAxisTitleFontSize: 12, valAxisTitleColor: MUTED, catAxisTitleColor: MUTED,
    showLegend: true, legendPos: 'b', showTitle: false, objectName: 'Диаграмма плотности суммы',
  }));
  s.addNotes('Плотность суммы — свёртка: интеграл f_X(x)·f_Y(t − x). Подынтегральное выражение равно константе там, где x попадает и в [0, P1], и в [t − P2, t], поэтому плотность — длина пересечения, делённая на P1·P2. Получается трапеция: рост до P2, полка до P1, спад до P1 + P2. На графике видно, как сдвигается правый «хвост» при ускорении каждого приёмника.');

  // ================= 8. Risks =================
  pres.addSection({ title: 'Прогноз' });
  s = content('Прогноз', 'Этап 4 · прогноз риска', 'Ускорять выгоднее первый приёмник');
  wcard(s, 0.6, 1.9, 12.15, 1.1, 'Панель формулы риска');
  formula(s, 'f_q', 0.9, 2.02, 11.5, 0.86, 'center', 'Формула риска');
  const risk = [['Исходный режим', '0,1082', 'q₀ = P(T > τ)', '', INK, 'EEF3F8'], ['R1: период × 0,75', '0,0133', 'q₁', '−9,49 п.п.  (−87,7%)', RED, 'FBE9EC'], ['R2: период × 0,75', '0,0494', 'q₂', '−5,88 п.п.  (−54,3%)', GREEN, 'E6F3EC']];
  risk.forEach(([h, v, q, d, c, tint], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 3.25, 3.8, 2.05, tint, 'Риск ' + q);
    T(s, h, { x: x + 0.3, y: 3.4, w: 3.3, h: 0.35, fontSize: 15, bold: true, color: MUTED });
    T(s, [{ text: v, options: { fontSize: 46, bold: true, color: c } }, { text: '  ' + q, options: { fontSize: 18, color: MUTED } }], { x: x + 0.3, y: 3.75, w: 3.4, h: 0.95 });
    if (d) T(s, d, { x: x + 0.3, y: 4.75, w: 3.4, h: 0.4, fontSize: 17, bold: true, color: c });
    else T(s, 'τ = 1,55·E T = 932,16 мс', { x: x + 0.3, y: 4.75, w: 3.4, h: 0.4, fontSize: 15, color: BODY });
  });
  card(s, 0.6, 5.55, 12.15, 1.2, 'FDF3DE', 'Почему R1');
  s.addImage({ data: ic('FaLightbulb', H.accent4), x: 0.85, y: 5.85, w: 0.5, h: 0.5, objectName: 'Лампочка' });
  T(s, [{ text: 'Почему: ', options: { bold: true } }, { text: 'риск — площадь треугольного «хвоста» с катетом P₁ + P₂ − τ. Сжатие R1 укорачивает его на 188,5 мс, R2 — только на 112,2 мс, а риск зависит от катета квадратично.' }], { x: 1.55, y: 5.6, w: 11.0, h: 1.1, fontSize: 16, color: BODY, valign: 'middle' });
  s.addNotes('Порог фиксирован по исходной модели: τ = 1,55·E T = 932,16 мс. Он попадает на правый скат трапеции, поэтому риск — площадь треугольника (P1 + P2 − τ)²/(2·P1·P2). Исходно 0,1082. Если сжать период R1 до 75% — 0,0133, снижение на 9,49 процентного пункта. Если R2 — 0,0494, снижение на 5,88 п.п. Первый эффективнее: он сильнее укорачивает правый край трапеции, а риск зависит от этого квадратично.');

  // ================= 9. Control =================
  s = content('Прогноз', 'Этап 4 · проверка', 'Контрольная серия подтвердила порядок');
  wcard(s, 0.6, 1.9, 7.4, 4.85, 'Панель контроля');
  const cnt = D.control.counts;
  s.addChart(pres.charts.BAR, [
    { name: 'расчёт q', labels: ['исходный', 'R1 × 0,75', 'R2 × 0,75'], values: [0.1082, 0.0133, 0.0494] },
    { name: 'частота в 120 проходах', labels: ['исходный', 'R1 × 0,75', 'R2 × 0,75'], values: cnt.map(c => +(c / 120).toFixed(4)) },
  ], Object.assign(chartBase(), {
    x: 0.75, y: 2.0, w: 7.1, h: 4.65, barDir: 'col', barGrouping: 'clustered', chartColors: [H.dk1, H.accent5], barGapWidthPct: 60,
    showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.000', dataLabelFontSize: 12, dataLabelColor: H.dk1,
    valAxisMinVal: 0, valAxisMaxVal: 0.14, valAxisMajorUnit: 0.02, valAxisLabelFormatCode: '0.00', catAxisLabelFontSize: 14,
    showLegend: true, legendPos: 'b', showTitle: true, title: 'P(T > τ): расчёт и частота', titleFontSize: 14, titleColor: H.dk1, objectName: 'Диаграмма контроля',
  }));
  const ctl = [['Исходный', `${cnt[0]}/120 = 0,100`, 'расчёт 0,108', INK], ['R1 ускорен', `${cnt[1]}/120 ≈ 0,008`, 'расчёт 0,013', RED], ['R2 ускорен', `${cnt[2]}/120 ≈ 0,058`, 'расчёт 0,049', GREEN]];
  ctl.forEach(([h, v, t, c], i) => {
    const y = 1.9 + i * 0.95;
    wcard(s, 8.3, y, 4.45, 0.8, 'Итог ' + h);
    T(s, h, { x: 8.55, y, w: 1.6, h: 0.8, fontSize: 15, bold: true, color: c, valign: 'middle' });
    T(s, [{ text: v, options: { bold: true } }, { text: '\n' + t, options: { color: MUTED, fontSize: 13 } }], { x: 10.15, y, w: 2.5, h: 0.8, fontSize: 16, valign: 'middle' });
  });
  card(s, 8.3, 4.85, 4.45, 1.9, ICEBG, 'Пояснение контроля');
  T(s, [{ text: 'Одни и те же 120 пар (X, Y) ', options: { bold: true } }, { text: 'во всех режимах — разница только от вмешательства. Расхождения с расчётом в пределах шума: σ частоты ≈ 0,028.' }], { x: 8.55, y: 4.95, w: 4.0, h: 1.7, fontSize: 14, color: BODY, valign: 'middle' });
  s.addNotes('Проверили на 120 новых проходах, сравнивая X + Y, 0,75X + Y и X + 0,75Y на одних и тех же парах. Превышений порога: 12, 1 и 7 из 120. Порядок совпал с теорией: R1 лучше. Частоты отличаются от расчёта из-за конечной серии: стандартная ошибка около 0,028. При малом числе превышений в другой серии порядок частот мог бы даже поменяться.');

  // ================= 10. Meme break =================
  s = content('Прогноз', 'Минутка юмора', 'Эволюция решения «какой приёмник ускорять»');
  const lv = [['e_brain', 'Ускорить тот, что «кажется медленным» по журналу T', 'EEF3F8'], ['e_brain', 'Подключить датчик B и сравнить средние стадий', 'E3EEF7'], ['e_brain', 'Посчитать свёрткой q₀, q₁, q₂ при общем пороге τ', 'D6E7F4'], ['e_star', 'Проверить прогноз на одних и тех же 120 парах и не путать частоту с вероятностью', 'FDF0CF']];
  lv.forEach(([ek, t, tint], i) => {
    const y = 1.95 + i * 1.2, sz = 0.6 + i * 0.12;
    card(s, 0.6, y, 12.15, 1.05, tint, 'Уровень ' + (i + 1), { shadow: shadow() });
    emoji(s, ek, 0.95 + (0.96 - sz) / 2, y + (1.05 - sz) / 2, sz, 'Мозг уровень ' + (i + 1));
    T(s, 'УРОВЕНЬ ' + (i + 1), { x: 2.2, y: y + 0.1, w: 3, h: 0.3, fontSize: 12, bold: true, color: i === 3 ? GOLD : BLUE, charSpacing: 2 });
    T(s, t, { x: 2.2, y: y + 0.38, w: 10.3, h: 0.6, fontSize: 20, bold: i === 3, color: INK });
  });
  s.addNotes('Небольшая пауза: как менялся наш ответ на вопрос «что ускорять» по ходу работы — от угадывания по полному времени до проверки количественного прогноза.');

  // ================= 11. CLT =================
  pres.addSection({ title: 'ЗБЧ и ЦПТ' });
  s = content('ЗБЧ и ЦПТ', 'Этап 5 · большая партия', 'ЦПТ: среднее 100 проходов почти нормально');
  wcard(s, 0.6, 1.9, 6.2, 2.55, 'Панель ЦПТ');
  formula(s, 'f_musig', 0.85, 2.08, 5.7, 0.95, 'left', 'Мю и сигма');
  formula(s, 'f_clt', 0.85, 3.2, 5.7, 1.0, 'left', 'Прогноз ЦПТ');
  card(s, 0.6, 4.7, 2.95, 2.05, BLUE, 'Прогноз ЦПТ');
  T(s, 'Прогноз ЦПТ', { x: 0.85, y: 4.85, w: 2.5, h: 0.35, fontSize: 15, bold: true, color: 'D8EAF7' });
  T(s, '0,8289', { x: 0.85, y: 5.2, w: 2.6, h: 0.85, fontSize: 40, bold: true, color: WHITE });
  T(s, 'до моделирования', { x: 0.85, y: 6.1, w: 2.5, h: 0.4, fontSize: 14, color: 'D8EAF7' });
  card(s, 3.85, 4.7, 2.95, 2.05, GREEN, 'Результат стенда');
  T(s, '300 партий', { x: 4.1, y: 4.85, w: 2.5, h: 0.35, fontSize: 15, bold: true, color: 'D5EFE2' });
  T(s, '0,8367', { x: 4.1, y: 5.2, w: 2.6, h: 0.85, fontSize: 40, bold: true, color: WHITE });
  T(s, '251/300, разница 0,008', { x: 4.1, y: 6.1, w: 2.6, h: 0.4, fontSize: 14, color: 'D5EFE2' });
  wcard(s, 7.1, 1.9, 5.65, 4.85, 'Панель гистограммы');
  const M = D.batches['100']; const lo = 520, wd = 10, nb = 16;
  const counts = Array(nb).fill(0); M.forEach(v => { const k = Math.floor((v - lo) / wd); if (k >= 0 && k < nb) counts[k]++; });
  const sm = sigma / 10; const hl = []; const expv = [];
  for (let k = 0; k < nb; k++) { const a = lo + k * wd; hl.push(String(a + wd / 2)); expv.push(+(300 * (Phi((a + wd - mu) / sm) - Phi((a - mu) / sm))).toFixed(2)); }
  s.addChart([
    { type: pres.charts.BAR, data: [{ name: 'частота среди 300 партий', labels: hl, values: counts }], options: { chartColors: [H.accent3], barGapWidthPct: 15 } },
    { type: pres.charts.LINE, data: [{ name: 'нормальное приближение', labels: hl, values: expv }], options: { chartColors: [H.accent1], lineSize: 2.5, lineDataSymbol: 'none', lineSmooth: true } },
  ], Object.assign(chartBase(), {
    x: 7.2, y: 2.0, w: 5.45, h: 4.65, valAxisMinVal: 0, valAxisLabelFormatCode: '0', catAxisLabelFontSize: 11, catAxisLabelRotate: -45,
    showLegend: true, legendPos: 'b', showTitle: true, title: 'Средние 300 партий, n = 100 (мс)', titleFontSize: 14, titleColor: H.dk1,
    showCatAxisTitle: false, objectName: 'Гистограмма средних',
  }));
  s.addNotes('Для одного прохода μ = 601,39 мс, дисперсия — сумма дисперсий стадий, σ ≈ 253,3 мс. Для среднего 100 независимых проходов стандартное отклонение в 10 раз меньше — 25,33 мс. Порог 1,04μ = 625,45 мс. По ЦПТ вероятность Φ(0,9497) ≈ 0,8289. Прогноз зафиксировали до моделирования. На 300 партиях вышло 251 — частота 0,8367, отличие 0,008 меньше стандартной ошибки 0,022. Гистограмма хорошо ложится на колокол.');

  // ================= 12. LLN =================
  s = content('ЗБЧ и ЦПТ', 'Этап 5 · ЗБЧ', 'Чем больше партия, тем уже разброс');
  const lln = [['n = 5', 113.3, '0,603', '0,584'], ['n = 20', 56.6, '0,620', '0,664'], ['n = 100', 25.3, '0,837', '0,829']];
  lln.forEach(([n, sd, f, th], i) => {
    const x = 0.6 + i * 2.75;
    wcard(s, x, 1.9, 2.5, 3.0, 'Партия ' + n);
    T(s, n, { x: x + 0.25, y: 2.05, w: 2.0, h: 0.45, fontSize: 20, bold: true, color: i === 2 ? RED : INK });
    T(s, 'σ / √n', { x: x + 0.25, y: 2.6, w: 2.0, h: 0.3, fontSize: 13, color: MUTED });
    T(s, fmt(sd, 1) + ' мс', { x: x + 0.25, y: 2.9, w: 2.1, h: 0.6, fontSize: 28, bold: true, color: BLUE });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.25, y: 3.65, w: 2.0 * sd / 113.3, h: 0.16, rectRadius: 0.08, fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: 'Шкала разброса ' + n });
    T(s, [{ text: 'стенд ' + f, options: { bold: true } }, { text: '\nЦПТ ' + th, options: { color: MUTED } }], { x: x + 0.25, y: 4.0, w: 2.1, h: 0.75, fontSize: 14 });
  });
  card(s, 0.6, 5.15, 8.0, 1.6, ICEBG, 'Пояснение ЗБЧ');
  T(s, [{ text: 'ЗБЧ: ', options: { bold: true, color: BLUE } }, { text: 'среднее партии концентрируется около μ = 601,4 мс.  ' }, { text: 'ЦПТ: ', options: { bold: true, color: RED } }, { text: 'его форма близка к нормальной, хотя сам T — трапеция. Среднее ≠ время завершения всей партии: это был бы max Tᵢ.' }], { x: 0.85, y: 5.2, w: 7.5, h: 1.5, fontSize: 15, color: BODY, valign: 'middle' });
  meme(s, 8.95, 1.9, 3.8, 'НОВОГОДНЯЯ СТАТИСТИКА', [
    ['e_dice', 'Один проход', 'от 0 до 1203 мс, как повезёт с окнами', 'FBE9EC'],
    ['e_tree', 'Среднее 100 проходов', 'стоит ровно, как ёлка: ±25 мс', 'E6F3EC'],
  ], 1.35, 'Мем статистика');
  s.addNotes('Режимы n = 5 и n = 20 дополнительные. Видно ЗБЧ: разброс среднего падает как σ/√n — со 113 до 25 мс. При малых n нормальное приближение грубее, при n = 100 частота и прогноз почти совпали. Важно: среднее индивидуальное время партии — не время завершения всей параллельной партии, для него нужен максимум.');

  // ================= 13. Conclusions =================
  pres.addSection({ title: 'Итоги' });
  s = content('Итоги', 'Итоги', 'Выводы', true);
  const cc = [['Датчик B необходим', 'по одному T вклад стадий не определить: одна сумма — много разбиений', 'FaLayerGroup'], ['Модель и условие', 'X ~ U(0; 754), Y ~ U(0; 449) независимы;  P(X > T/2 | T = E T) = 0,67', 'FaWaveSquare'],
    ['Ускорять R1', 'риск 0,108 → 0,013 (−9,49 п.п.) против 0,049 у R2; контроль 12 / 1 / 7 из 120', 'FaBolt'], ['ЦПТ работает', 'прогноз 0,829 против 251/300 = 0,837 на 300 партиях по 100 проходов', 'FaScaleBalanced']];
  cc.forEach(([h, t, ico], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.95 + Math.floor(i / 2) * 2.45;
    card(s, x, y, 5.95, 2.2, '2B4C72', 'Вывод ' + (i + 1), { transparency: 20 });
    s.addShape(pres.shapes.OVAL, { x: x + 0.35, y: y + 0.35, w: 0.8, h: 0.8, fill: { color: [RED, BLUE, GREEN, GOLD][i] }, line: { color: WHITE, width: 1.5 }, objectName: 'Номер вывода ' + (i + 1) });
    T(s, String(i + 1), { x: x + 0.35, y: y + 0.35, w: 0.8, h: 0.8, fontSize: 24, bold: true, color: WHITE, align: 'center', valign: 'middle' });
    T(s, h, { x: x + 1.4, y: y + 0.38, w: 4.3, h: 0.5, fontSize: 22, bold: true, color: WHITE });
    T(s, t, { x: x + 1.4, y: y + 0.95, w: 4.35, h: 1.1, fontSize: 15, color: 'D6E6F3' });
  });
  s.addNotes('Итог: датчик B был необходим; построили модель из двух независимых равномерных задержек; условная вероятность 0,67; свёртка дала трапецию; ускорение первого приёмника снижает риск сильнее; ЦПТ для n = 100 подтвердилась на 300 партиях.');

  // ================= 14. Thanks =================
  s = pres.addSlide({ masterName: 'Титул', sectionTitle: 'Итоги' });
  s.addText('Спасибо за внимание!', { placeholder: 'title' });
  s.addText('С наступающим 2027 годом! Пусть все сообщения доставляются раньше порога τ', { placeholder: 'body' });
  meme(s, 0.75, 5.25, 6.6, 'КОГДА СТЕНД НАПИСАЛ «УСЛОВНАЯ ВЕРОЯТНОСТЬ ПРОВЕРЕНА»', [['e_clink', 'Мы, впервые с первой попытки:', 'P(X > T/2 | T = t) = 0,67 ✓', 'FDF0CF']], 1.15, 'Мем финал');
  s.addImage({ data: TREE, x: 8.35, y: 1.05, w: 4.5, h: 4.95, objectName: 'Ёлка', altText: 'Новогодняя ёлка с подарками' });
  card(s, 9.55, 6.15, 2.1, 0.55, RED, 'Плашка формулы', { line: { color: 'F4C64E', width: 1.5 }, rectRadius: 0.27 });
  formula(s, 'f_tt', 9.55, 6.22, 2.1, 0.42, 'center', 'Формула T = X + Y');
  s.addNotes('Спасибо! Готовы ответить на вопросы: о необходимости датчика B, границах условной плотности и свёртки, общем пороге τ и применении ЦПТ к среднему времени.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('ok', OUT);
})();
