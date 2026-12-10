module.exports = ({ L, C, D, P1, P2, ET }) => {
  const { bg, em, glow, orn, polaroid, meme, head } = L;
  const S = [];
  const add = (html, notes, o = {}) => S.push({ html, notes, ...o });
  const card = (x, y, w, h, inner = '', cls = '') => `<div class="card ${cls}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${inner}</div>`;
  const txt = (x, y, w, inner, css = '') => `<div class="txt" style="left:${x}px;top:${y}px;width:${w}px;${css}">${inner}</div>`;
  const pos = (x, y, inner, css = '') => `<div style="position:absolute;left:${x}px;top:${y}px;z-index:4;${css}">${inner}</div>`;
  const svgAt = (x, y, w, h, svg) => `<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px">${svg}</div>`;

  // ---------- 1. Title ----------
  add(bg({ seed: 11, garland: true, drift: 175, bokeh: 34, flakes: [[90, 760, 24, .3], [1010, 150, 18, .28], [1820, 420, 22, .3], [640, 900, 16, .25]] })
    + glow(1440, 600, 700, '150,190,255', .22) + glow(1440, 360, 260, '255,220,140', .35)
    + em('1f384', 1170, 345, 540) + em('1f381', 1050, 705, 220) + em('26c4', 1630, 700, 225)
    + em('1f4e8', 1110, 120, 140, 'transform:rotate(-12deg)') + em('2728', 1690, 250, 100) + em('1f31f', 1590, 175, 70)
    + `<div class="head" style="left:130px;top:240px;width:1000px">
        <div class="eyebrow">Теория вероятностей · Лабораторная № 3–4</div>
        <div class="pf gold gi" style="font-size:178px;line-height:1.02;letter-spacing:-.01em;filter:drop-shadow(0 6px 30px rgba(243,201,110,.35))">Две стадии</div>
        <div style="font-size:34px;line-height:1.38;color:#DDE6FB;margin-top:18px;max-width:840px">Что полное время сообщения говорит о&nbsp;каждой из&nbsp;двух задержек</div>
        <div style="margin-top:40px"><span class="chip">ФБИТ</span><span class="chip">Вариант 15</span></div>
        <div style="margin-top:44px;font-size:30px;font-weight:700;color:#fff">Горбатко Вероника · Серова Марина</div>
        <div style="margin-top:8px;font-size:22px;color:#9FB0D6;font-weight:600">Декабрь 2026</div>
      </div>`,
    'Здравствуйте! Мы — Вероника Горбатко и Марина Серова, вариант 15 направления ФБИТ. Лабораторная «Две стадии»: сообщение проходит два приёмника, а мы видим только суммарное время. Расскажем, что из него можно выжать.',
    { nofoot: true });

  // ---------- 2. Story ----------
  {
    const nodes = [
      ['1f4e8', 250, 'A · датчик', 'отправляет тревогу'],
      ['1f4e1', 730, 'R1 · приёмник 1', '<span style="color:#FF7D8E;font-weight:800">X</span> ~ U(0; 753,984) мс'],
      ['1f4e1', 1190, 'R2 · приёмник 2', '<span style="color:#5BE3A0;font-weight:800">Y</span> ~ U(0; 448,8) мс'],
      ['1f3e1', 1670, 'C · центр', 'тревога принята'],
    ];
    let h = bg({ seed: 21, bokeh: 22, firs: [['tr', 4, .9]], flakes: [[150, 900, 20, .25], [1700, 930, 18, .25]] })
      + head('Сюжет варианта 15', 'Путь тревожного сообщения');
    let path = '';
    const pts = nodes.map(n => [n[1], 500]);
    let d = `M${pts[0][0]} ${pts[0][1]}`;
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
      d += ` C${x0 + 160} ${y0 - 110} ${x1 - 160} ${y1 - 110} ${x1} ${y1}`;
    }
    path = `<svg class="layer" viewBox="0 0 1920 1080"><defs><filter id="pg"><feGaussianBlur stdDeviation="6"/></filter></defs>
      <path d="${d}" stroke="#F3C96E" stroke-width="10" fill="none" opacity=".35" filter="url(#pg)"/>
      <path d="${d}" stroke="#F3C96E" stroke-width="3.5" fill="none" stroke-dasharray="2 16" stroke-linecap="round"/></svg>`;
    h += path;
    for (const [c, x, t, s] of nodes) {
      h += `<div style="position:absolute;left:${x - 125}px;top:${545}px;width:250px;height:40px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.45),rgba(0,0,0,0));z-index:3"></div>`;
      h += glow(x, 470, 330, '120,170,255', .30);
      h += em(c, x - 100, 365, 200, c === '1f4e1' && x > 1000 ? 'transform:scaleX(-1)' : '');
      h += `<div class="txt" style="left:${x - 190}px;top:612px;width:380px;text-align:center"><div class="pf" style="font-size:34px;color:#fff">${t}</div><div style="font-size:24px;color:#B8C6E6;margin-top:6px">${s}</div></div>`;
    }
    h += `<div class="pill" style="left:50%;top:812px;transform:translateX(-50%);white-space:nowrap">Прибор видит только полное время &nbsp;<span class="pf gi gold" style="font-size:40px">T = X + Y</span></div>`;
    h += txt(1310, 905, 520, `<span class="hand" style="font-size:36px">в среднем E T = 601,39 мс</span>`, 'text-align:right');
    add(h, 'Датчик A отправляет тревогу. На каждом приёмнике сообщение ждёт ближайшего окна передачи: на R1 ожидание X равномерно от 0 до 753,984 мс, на R2 ожидание Y — от 0 до 448,8 мс. Центр C видит только полное время T = X + Y, в среднем 601,39 мс. Вопрос лабораторной — что по T можно сказать о каждой стадии.');
  }

  // ---------- divider helper ----------
  const divider = (n, title, sub, memeHtml, cap, emo, notes, seed) => add(
    bg({ seed, garland: true, drift: 120, bokeh: 28, flakes: [[880, 260, 22, .25], [120, 120, 18, .2]] })
    + `<div class="num outline" style="left:118px;top:190px;font-size:330px">${n}</div>`
    + `<div class="head" style="left:128px;top:560px;width:900px"><h1 class="t" style="font-size:86px;line-height:1.05">${title}</h1>
       <div style="font-size:31px;color:#B8C6E6;margin-top:26px;line-height:1.4;max-width:760px">${sub}</div></div>`
    + polaroid(1070, 215, 700, memeHtml, cap, 3)
    + (emo ? em(emo[0], emo[1], emo[2], emo[3]) : ''),
    notes, { nofoot: true });

  // ---------- 3. Divider 01 ----------
  divider('01', 'Что видно по&nbsp;<span class="gold gi">T</span>?', '13 замеров полного времени, потом — датчик B',
    L.meme('1bij.jpg', 700, 335 / 568, [
      { x: .03, y: .02, w: .94, h: .2, t: 'Нельзя просто так взять', fs: .07 },
      { x: .03, y: .76, w: .94, h: .22, t: 'и разделить T на X и Y', fs: .074 },
    ]), 'главный вывод этапа 1', ['1f50d', 990, 640, 190],
    'Первый блок — что видно по одному полному времени и что меняется, когда подключён датчик B.', 31);

  // ---------- 4. Stage 1 ----------
  {
    const fast = D.pre.filter(v => v < 600).length;
    let h = bg({ seed: 41, bokeh: 18, firs: [['tr', 7, .85]] })
      + head('Этап 1 · только полное время', 'По одному T вклад стадий не узнать')
      + card(120, 300, 1080, 640,
        `<div style="position:absolute;left:44px;top:34px;font-size:24px;font-weight:800;color:#fff">13 замеров T, мс</div>
         <div class="legend" style="position:absolute;right:44px;top:38px"><span><i style="background:#F2C46D"></i>быстрее 600 мс</span><span><i style="background:#7FA8E8"></i>медленнее</span></div>`
        + svgAt(40, 110, 1000, 490, C.stage1(D.pre, 1000, 490)))
      + `<div class="num gold" style="left:1290px;top:300px;font-size:200px">${fast}<span style="font-size:120px;opacity:.9"> / 13</span></div>`
      + txt(1296, 530, 540, `проходов быстрее 600 мс,<br>выборочная доля <b class="gold" style="font-size:40px">0,46</b>`, 'font-size:31px')
      + txt(1296, 640, 510, `Модель даёт F(600) ≈ 0,50: тринадцать замеров — лишь оценка вероятности.`, 'font-size:24px;color:#9FB0D6')
      + txt(1296, 790, 520, `<div class="hand" style="font-size:40px;line-height:1.15">600 = 500 + 100<br>= 300 + 300 = 152 + 448…</div><div style="font-size:22px;color:#B8C6E6;margin-top:10px">одно и то же T даёт бесконечно много пар (X, Y)</div>`);
    add(h, `На первом этапе мы записали 13 значений полного времени. Шесть из них меньше 600 мс — доля 0,46, теоретическая вероятность F(600) около 0,50, расхождение в пределах случайности для 13 замеров. Главное: по одному T нельзя понять, какая стадия задержала сообщение — одну и ту же сумму дают разные пары (X, Y).`);
  }
  require('./slides2')({ L, C, D, P1, P2, ET, S, add, card, txt, pos, svgAt, divider });
  return S;
};
