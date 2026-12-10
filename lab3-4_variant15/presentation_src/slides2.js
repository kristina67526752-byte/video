module.exports = ({ L, C, D, P1, P2, ET, S, add, card, txt, pos, svgAt, divider }) => {
  const { bg, em, glow, orn, polaroid, meme, head } = L;
  const mj = (x, y, tex, fs = 34, css = '') => `<div class="mj" style="position:absolute;left:${x}px;top:${y}px;font-size:${fs}px;z-index:4;${css}">\\(${tex}\\)</div>`;
  const label = (t, col = '#F3C96E') => `<div style="font-size:18px;font-weight:800;letter-spacing:.22em;text-transform:uppercase;color:${col};margin-bottom:10px">${t}</div>`;

  // ---------- 5. Sensor B ----------
  {
    const xgt = D.post.filter(p => p.x > p.y).length;
    let h = bg({ seed: 51, bokeh: 18, firs: [['tr', 9, .85]] })
      + head('Этап 1 · подключили датчик B', 'Датчик B разделил T на X и Y')
      + card(120, 290, 1110, 660,
        `<div style="position:absolute;left:44px;top:32px;font-size:24px;font-weight:800;color:#fff">12 новых проходов, мс</div>
         <div class="legend" style="position:absolute;right:40px;top:36px"><span><i style="background:#F0475E"></i>X — ждали R1</span><span><i style="background:#2FC384"></i>Y — ждали R2</span><span><i style="background:#FFD27A;border-radius:50%"></i>X &gt; Y</span></div>`
        + svgAt(40, 92, 1030, 550, C.sensor(D.post, 1030, 550)))
      + orn(1395, 360, 300, 'red', `${xgt}<span style="font-size:.6em;opacity:.85">/12</span>`, 104).replace('<i class="thread"></i>', '<i class="thread" style="--th:140px"></i>')
      + txt(1300, 700, 500, `<div class="pf" style="font-size:36px;color:#fff;line-height:1.2">X&nbsp;&gt;&nbsp;Y в ${xgt} проходах из 12</div><div style="font-size:24px;color:#9FB0D6;margin-top:12px">R1 с длинным периодом задерживает чаще</div>`, 'text-align:center')
      + txt(1300, 885, 500, `<span style="font-size:22px;color:#B8C6E6">запись № 14: <b style="color:#FF7D8E">131,57</b> + <b style="color:#5BE3A0">371,92</b> = <b>503,49</b> мс</span>`, 'text-align:center');
    add(h, `Подключили датчик B — теперь каждое T раскладывается на X и Y. Красное — ожидание на первом приёмнике, зелёное — на втором. В 9 проходах из 12 X больше Y: у R1 период длиннее, поэтому он чаще задерживает сильнее. Например, запись 14: 131,57 плюс 371,92 даёт 503,49 мс.`);
  }

  // ---------- 6. Divider 02 + Drake ----------
  divider('02', 'Закон каждой <span class="gold gi">стадии</span>', 'Модель, свёртка и условное распределение',
    meme('30b1gx.jpg', 600, 1, [
      { x: .515, y: .03, w: .46, h: .44, t: 'Думать, что задержки на R1 и R2 связаны', fs: .052, st: 'plain' },
      { x: .515, y: .53, w: .46, h: .44, t: 'Фаза каждого окна разыгрывается заново, X и Y независимы', fs: .052, st: 'plain' },
    ]), 'основа модели', ['1f52e', 1000, 640, 180],
    'Второй блок — законы распределения. Ключевое допущение — независимость X и Y: на каждом приёмнике фаза расписания своя.', 61);

  // ---------- 7. Model ----------
  {
    let h = bg({ seed: 71, bokeh: 16, firs: [['tr', 12, .8]] })
      + head('Этап 2 · вероятностная модель', 'Две независимые равномерные задержки')
      + card(120, 290, 820, 660)
      + txt(170, 330, 720, `Сообщение попадает в случайную фазу расписания и ждёт ближайшего окна, поэтому ожидание <b>равномерно</b>.`, 'font-size:25px;color:#C9D5F0')
      + mj(170, 470, 'X \\sim U(0,\\,P_1), \\qquad Y \\sim U(0,\\,P_2)', 38)
      + pos(170, 555, `<span class="tag" style="background:rgba(240,71,94,.18);color:#FF8D9C;border:1.5px solid rgba(240,71,94,.5)">P₁ = 753,984 мс</span>&nbsp;&nbsp;<span class="tag" style="background:rgba(47,195,132,.16);color:#6BE8AE;border:1.5px solid rgba(47,195,132,.5)">P₂ = 448,8 мс</span>`)
      + mj(170, 640, 'f_{X,Y}(x,y) = \\dfrac{1}{P_1P_2}, \\quad (x,y)\\in[0,P_1]\\times[0,P_2]', 30)
      + mj(170, 790, '\\mathbb{E}\\,T = \\dfrac{P_1+P_2}{2} = 601{,}39\\ \\text{мс}', 36, 'color:#FFE3A1')
      + card(990, 290, 810, 660,
        `<div style="position:absolute;left:44px;top:32px;font-size:24px;font-weight:800;color:#fff">Совместная плотность — ровный «сугроб»</div>`
        + svgAt(25, 110, 760, 520, C.joint(P1, P2, ET, 760, 520, false)));
    add(h, `Модель: X равномерна на [0; P1], Y — на [0; P2], они независимы, значит совместная плотность постоянна и равна 1/(P1·P2) на прямоугольнике. Среднее полного времени — (P1 + P2)/2 = 601,39 мс.`);
  }

  // ---------- 8. Conditional ----------
  {
    let h = bg({ seed: 81, bokeh: 18, tone: 'wine', firs: [['tr', 15, .8]] })
      + head('Этап 3 · условное распределение', 'Что скрывает известное полное время')
      + card(120, 290, 790, 660,
        `<div style="position:absolute;left:44px;top:32px;font-size:24px;font-weight:800;color:#fff">Знаем T = t: точка лежит на отрезке</div>`
        + svgAt(20, 110, 760, 520, C.joint(P1, P2, ET, 760, 520, true)))
      + pos(970, 300, `<div class="step"><div class="n">1</div><div style="font-size:25px;color:#E6ECFA;padding-top:10px">Замена (X, Y) → (X, T): якобиан равен 1</div></div>`, 'width:820px')
      + pos(970, 385, `<div class="step"><div class="n">2</div><div style="font-size:25px;color:#E6ECFA;padding-top:10px">При T = t величина X равномерна:</div></div>`, 'width:820px')
      + mj(1044, 448, 'f_{X\\mid T}(x\\mid t) = \\dfrac{1}{\\min(t,P_1) - \\max(0,\\,t-P_2)}', 30)
      + pos(970, 560, `<div class="step"><div class="n">3</div><div style="font-size:25px;color:#E6ECFA;padding-top:10px">Доля отрезка правее середины:</div></div>`, 'width:820px')
      + mj(1044, 625, '\\mathbb{P}\\!\\left(X > \\tfrac{T}{2} \\,\\middle|\\, T = t\\right) = \\dfrac{t}{2P_2}', 32)
      + `<div class="num gold" style="left:1010px;top:740px;font-size:190px;filter:drop-shadow(0 0 30px rgba(243,201,110,.35))">0,67</div>`
      + txt(1440, 770, 380, `<div class="hand" style="font-size:36px;line-height:1.1">при T = E T = 601,4 мс</div><div style="font-size:22px;color:#E3C9CF;margin-top:10px">R1 занял от 152,6 до 601,4 мс, и ⅔ этого отрезка правее середины</div>`);
    add(h, `Самое интересное: что знает центр, если известно только T. Делаем замену (X, Y) → (X, T), якобиан равен 1. Делим совместную плотность на плотность T и получаем: при известном t величина X равномерна на отрезке от max(0, t − P2) до min(t, P1). На рисунке это отрезок прямой x + y = t внутри прямоугольника. Для t = 601,39 мс отрезок от 152,6 до 601,4, и вероятность того, что первая стадия заняла больше половины времени, равна t/(2·P2) = 0,67.`);
  }

  // ---------- 9. Convolution ----------
  {
    let h = bg({ seed: 91, bokeh: 16, firs: [['tr', 18, .8]] })
      + head('Этап 3 · свёртка', 'Плотность суммы — трапеция')
      + card(120, 290, 760, 660)
      + mj(160, 330, 'f_T(t) = \\displaystyle\\int f_X(x)\\,f_Y(t-x)\\,dx', 32)
      + mj(160, 470, 'f_T(t) = \\begin{cases} \\dfrac{t}{P_1P_2}, & 0 \\le t \\le P_2,\\\\[10pt] \\dfrac{1}{P_1}, & P_2 \\le t \\le P_1,\\\\[10pt] \\dfrac{P_1+P_2-t}{P_1P_2}, & P_1 \\le t \\le P_1+P_2. \\end{cases}', 30)
      + txt(160, 830, 680, `Пределы интегрирования — пересечение [0; P₁] и [t − P₂; t]`, 'font-size:22px;color:#9FB0D6')
      + card(930, 290, 870, 660,
        `<div style="position:absolute;left:44px;top:32px;font-size:24px;font-weight:800;color:#fff">Плотность T, ×10⁻³ 1/мс</div>`
        + svgAt(10, 120, 850, 500, C.trap([{ P1, P2, color: '#8CC3FF', width: 5 }], {
          W: 850, H: 500, ymax: 0.00165,
          vlines: [[P2, '#6BE8AE'], [P1, '#FF8D9C']],
          marks: [[P2, 1 / P1, 'P₂ = 448,8', -22, '#6BE8AE', 21], [P1, 1 / P1, 'P₁ = 753,98', -22, '#FF8D9C', 21], [(P1 + P2) / 2 - 10, 1 / P1, 'плато ≈ 1,33', 44, '#fff', 21]],
        })));
    add(h, `Плотность суммы находим свёрткой. Пределы интегрирования — пересечение отрезков, поэтому получается трапеция: растёт линейно до P2, затем плато высотой 1/P1, затем линейно убывает до P1 + P2. Именно её хвост понадобится для оценки риска.`);
  }

  // ---------- 10. Divider 03 + This is fine ----------
  divider('03', 'Как снизить <span class="gold gi">риск</span>?', 'Порог опоздания τ и два способа ускорения',
    meme('wxica.jpg', 720, 282 / 580, [
      { x: .02, y: .035, w: .47, h: .2, t: 'Риск опоздания&nbsp;10,8&nbsp;%', fs: .036 },
      { x: .638, y: .065, w: .29, h: .15, t: 'Всё нормально.', fs: .04, st: 'comic', css: 'background:#fff;border-radius:30px' },
    ]), 'каждое девятое сообщение — после порога', ['23f0', 1010, 610, 170],
    'Третий блок — риск опоздания и как его снизить.', 101);

  // ---------- 11. Risk ----------
  {
    const tau = 1.55 * ET;
    let h = bg({ seed: 111, bokeh: 16, firs: [['tr', 21, .8]] })
      + head('Этап 4 · порог опоздания', 'Риск — площадь хвоста трапеции')
      + card(120, 290, 1000, 660,
        `<div class="legend" style="position:absolute;left:44px;top:36px"><span><i style="background:#8CC3FF"></i>плотность T</span><span><i style="background:#FF6B7D"></i>P(T &gt; τ)</span></div>`
        + svgAt(20, 130, 960, 500, C.trap([{ P1, P2, color: '#8CC3FF', width: 5 }], { W: 960, H: 500, ymax: 0.00165, tau })))
      + mj(1180, 310, '\\tau = 1{,}55\\cdot \\mathbb{E}\\,T = 932{,}16\\ \\text{мс}', 32)
      + mj(1180, 400, 'q = \\mathbb{P}(T>\\tau) = \\dfrac{(P_1+P_2-\\tau)^2}{2P_1P_2}', 32)
      + orn(1330, 600, 250, 'red', '0,108', 64).replace('<i class="thread"></i>', '<i class="thread" style="--th:60px"></i>')
      + txt(1180, 870, 620, `хвост — треугольник с катетом <b>270,6 мс</b>`, 'font-size:24px;color:#C9D5F0;text-align:center');
    add(h, `Порог опоздания τ = 1,55·E T = 932,16 мс. Вероятность опоздания — площадь хвоста трапеции правее τ. Хвост — треугольник с катетом P1 + P2 − τ = 270,6 мс, отсюда q = (P1 + P2 − τ)² / (2·P1·P2) = 0,108: примерно каждое девятое сообщение опаздывает.`);
  }

  // ---------- 12. Two buttons + answer ----------
  {
    let h = bg({ seed: 121, bokeh: 16 })
      + head('Этап 4 · ускорение на 25 %', 'Какой приёмник ускорять?')
      + polaroid(130, 300, 400, meme('1g8my4.jpg', 400, 908 / 600, [
        { x: .07, y: .125, w: .4, h: .08, t: 'Ускорить R1', fs: .06, css: 'transform:rotate(-11deg)' },
        { x: .43, y: .085, w: .38, h: .08, t: 'Ускорить R2', fs: .06, css: 'transform:rotate(-11deg)' },
        { x: .03, y: .86, w: .94, h: .12, t: 'мы до свёртки', fs: .085 },
      ]), 'спойлер: ответ справа', -3)
      + orn(700, 380, 240, 'navy', '0,108', 62)
      + orn(1080, 380, 240, 'green', '0,013', 62)
      + orn(1460, 380, 240, 'red', '0,049', 62)
      + txt(640, 650, 360, `<div class="pf" style="font-size:30px;color:#fff">исходно</div><div style="font-size:22px;color:#9FB0D6;margin-top:6px">q₀</div>`, 'text-align:center')
      + txt(1020, 650, 360, `<div class="pf" style="font-size:30px;color:#6BE8AE">R1: период × 0,75</div><div class="pf" style="font-size:34px;color:#fff;margin-top:6px">−9,49 п.п.</div>`, 'text-align:center')
      + txt(1400, 650, 360, `<div class="pf" style="font-size:30px;color:#FF8D9C">R2: период × 0,75</div><div class="pf" style="font-size:34px;color:#fff;margin-top:6px">−5,88 п.п.</div>`, 'text-align:center')
      + card(660, 815, 1140, 140, `<div style="position:absolute;left:40px;top:28px;right:40px;font-size:24px;line-height:1.45;color:#DCE5FA">Сжатие R1 укорачивает катет хвоста на <b style="color:#6BE8AE">188,5 мс</b>, R2 — только на <b style="color:#FF8D9C">112,2 мс</b>. Площадь падает как квадрат катета, поэтому выгоднее ускорять <b class="gold">R1</b>.</div>`);
    add(h, `Можно на 25 % сократить период одного из приёмников. Пересчитали риск: при ускорении R1 он падает до 0,013, то есть на 9,49 процентного пункта, при ускорении R2 — до 0,049, на 5,88 п.п. Причина: R1 длиннее, его сжатие сильнее укорачивает треугольный хвост, а площадь зависит от катета квадратично.`);
  }

  // ---------- 13. Control ----------
  {
    const [c0, c1, c2] = D.control.counts;
    let h = bg({ seed: 131, bokeh: 16, firs: [['tr', 24, .8]] })
      + head('Этап 4 · контрольная серия', '120 проходов подтвердили порядок')
      + card(120, 290, 1060, 660,
        `<div class="legend" style="position:absolute;left:44px;top:36px"><span><i style="background:#8CC3FF"></i>расчёт q</span><span><i style="background:#F2C46D"></i>частота в 120 проходах</span></div>`
        + svgAt(40, 110, 980, 520, C.control(980, 520)))
      + pos(1270, 310, `<div class="pf" style="font-size:92px;color:#fff;line-height:1">${c0}<span style="font-size:48px;color:#9FB0D6">/120</span></div><div style="font-size:23px;color:#B8C6E6;margin-top:4px">исходный режим</div>`)
      + pos(1270, 500, `<div class="pf" style="font-size:92px;color:#6BE8AE;line-height:1">${c1}<span style="font-size:48px;color:#9FB0D6">/120</span></div><div style="font-size:23px;color:#B8C6E6;margin-top:4px">R1 ускорен</div>`)
      + pos(1270, 690, `<div class="pf" style="font-size:92px;color:#FF8D9C;line-height:1">${c2}<span style="font-size:48px;color:#9FB0D6">/120</span></div><div style="font-size:23px;color:#B8C6E6;margin-top:4px">R2 ускорен</div>`)
      + txt(1270, 875, 560, `<span class="hand" style="font-size:32px">одни и те же 120 пар (X, Y) во всех режимах</span>`);
    add(h, `Проверили расчёт контрольной серией: одни и те же 120 пар (X, Y) прогнали через три режима. Опозданий: 12 в исходном, 1 при ускорении R1 и 7 при ускорении R2. Частоты 0,100, 0,008 и 0,058 близки к расчётным 0,108, 0,013 и 0,049, и порядок режимов совпал.`);
  }

  // ---------- 14. Divider 04 + Pigeon ----------
  divider('04', 'Когда проходов <span class="gold gi">много</span>', 'ЗБЧ и ЦПТ на партиях по 5, 20 и 100 проходов',
    meme('1o00in.jpg', 640, 1425 / 1587, [
      { x: .52, y: .02, w: .46, h: .17, t: 'среднее 100 равномерных', fs: .05, st: 'label' },
      { x: .05, y: .2, w: .42, h: .12, t: 'мы', fs: .07, st: 'label' },
      { x: .02, y: .83, w: .96, h: .15, t: 'Это нормальное распределение?', fs: .062 },
    ]), 'спойлер: да, почти', ['26c4', 975, 600, 190],
    'Четвёртый блок — что происходит, когда проходов много: закон больших чисел и центральная предельная теорема.', 141);

  // ---------- 15. CLT ----------
  {
    const v = D.batches['100'], hits = v.filter(x => x <= 625.448).length;
    let h = bg({ seed: 151, bokeh: 16, firs: [['tr', 27, .8]] })
      + head('Этап 5 · центральная предельная теорема', 'ЦПТ: прогноз 0,829 — стенд 0,837')
      + card(120, 290, 800, 660)
      + mj(160, 330, '\\mu = 601{,}39, \\quad \\sigma = \\sqrt{\\dfrac{P_1^2+P_2^2}{12}} = 253{,}30', 30)
      + mj(160, 470, '\\overline{T}_{100} \\approx N\\!\\left(\\mu,\\ \\tfrac{\\sigma^2}{100}\\right), \\quad \\tfrac{\\sigma}{10} = 25{,}33', 30)
      + mj(160, 580, '\\mathbb{P}\\!\\left(\\overline{T}_{100} \\le 1{,}04\\mu\\right) \\approx \\Phi(0{,}9497)', 30)
      + orn(200, 720, 190, 'ice', '0,829', 50).replace('<i class="thread"></i>', '<i class="thread" style="--th:30px"></i>')
      + orn(560, 720, 190, 'green', '0,837', 50).replace('<i class="thread"></i>', '<i class="thread" style="--th:30px"></i>')
      + txt(400, 770, 150, `<div style="font-size:22px;color:#B8C6E6;line-height:1.3">прогноз<br>ЦПТ</div>`)
      + txt(760, 770, 150, `<div style="font-size:22px;color:#B8C6E6;line-height:1.3">стенд<br>${hits}/300</div>`)
      + card(970, 290, 830, 660,
        `<div class="legend" style="position:absolute;left:44px;top:36px"><span><i style="background:#8CC3FF"></i>средние 300 партий</span><span><i style="background:#FF6B7D;height:4px;vertical-align:5px"></i>нормальное приближение</span></div>`
        + svgAt(20, 130, 790, 500, C.hist(v, ET, 253.297 / 10, { W: 790, H: 500, lo: 520, hi: 690, bins: 17, ticks: [520, 560, 600, 640, 680], b: 625.448, bLabel: 'b = 625,45' })));
    add(h, `ЦПТ: средняя по партии из 100 проходов примерно нормальна со средним 601,39 и стандартным отклонением σ/10 = 25,33 мс. Вероятность того, что среднее не превысит 1,04μ = 625,45 мс, — Φ(0,9497) = 0,829. На стенде из 300 партий так вышло в ${hits}, то есть 0,837. Гистограмма средних хорошо ложится на нормальную кривую.`);
  }

  // ---------- 16. LLN + Buff doge ----------
  {
    const sets = [['5', 113.28, '181/300 = 0,603', '0,584'], ['20', 56.64, '186/300 = 0,620', '0,665'], ['100', 25.33, '251/300 = 0,837', '0,829']];
    let h = bg({ seed: 161, bokeh: 16 })
      + head('Этап 5 · закон больших чисел', 'Чем больше партия, тем уже разброс');
    sets.forEach(([n, sd, st, clt], i) => {
      const x = 120 + i * 375;
      h += card(x, 290, 350, 560,
        `<div style="position:absolute;left:30px;top:24px" class="pf"><span style="font-size:40px;color:#fff">n = ${n}</span></div>
         <div style="position:absolute;left:30px;top:84px;font-size:21px;color:#FFD98A;font-weight:700">σ/√n ≈ ${Math.round(sd)} мс</div>`
        + svgAt(4, 140, 340, 260, C.hist(D.batches[n], ET, sd, { W: 340, H: 260, L: 14, lo: 250, hi: 950, bins: 28, ticks: [300, 600, 900], ymax: 0.0175, fs: 16, b: 625.448 }))
        + `<div style="position:absolute;left:30px;top:430px;font-size:19px;line-height:1.5;color:#B8C6E6">стенд <b style="color:#fff">${st}</b><br>ЦПТ <b style="color:#fff">${clt}</b></div>`);
    });
    h += txt(120, 880, 1100, `Средние партий стягиваются к <b>μ = 601,4 мс</b>, а их форма всё ближе к нормальной, хотя сам T — трапеция.`, 'font-size:23px;color:#C9D5F0');
    h += polaroid(1300, 300, 500, meme('43a45p.png', 500, 720 / 937, [
      { x: .01, y: .72, w: .48, h: .27, t: 'Среднее 100 проходов: разброс 25 мс', fs: .05, st: 'plain' },
      { x: .51, y: .72, w: .48, h: .27, t: 'Один проход: разброс 253 мс', fs: .05, st: 'plain' },
    ]), 'ЗБЧ в одной картинке', 3);
    add(h, `Закон больших чисел: чем больше партия, тем уже разброс средних — σ/√n равно 113, 57 и 25 мс для партий из 5, 20 и 100 проходов. На маленьких партиях нормальное приближение ещё грубое: 0,603 на стенде против 0,584 по ЦПТ при n = 5, 0,620 против 0,665 при n = 20; при n = 100 расхождение уже меньше процентного пункта.`);
  }

  // ---------- 17. Summary ----------
  {
    const items = [
      ['1f50d', 'По T стадии не разделить', 'одна сумма — бесконечно много пар (X, Y); помог датчик B: X > Y в 9 из 12'],
      ['1f52e', 'Условие делает X равномерной', 'при T = E T вероятность X > T/2 равна 0,67'],
      ['1f3af', 'Ускорять нужно R1', 'риск 0,108 → 0,013 против 0,049 у R2; контроль: 12, 1 и 7 опозданий из 120'],
      ['1f4c8', 'ЦПТ работает', 'прогноз 0,829, стенд 251/300 = 0,837; разброс средних падает как 1/√n'],
    ];
    let h = bg({ seed: 171, bokeh: 22, garland: true, sag: 50 })
      + head('Итоги', 'Что мы выяснили', { y: 150 });
    items.forEach(([e, t, s], i) => {
      const x = 120 + (i % 2) * 850, y = 330 + Math.floor(i / 2) * 310;
      h += card(x, y, 820, 280, `<div class="pf" style="position:absolute;left:200px;top:46px;font-size:36px;color:#fff;line-height:1.15;right:36px">${t}</div>
        <div style="position:absolute;left:200px;top:110px;right:40px;font-size:23px;line-height:1.45;color:#B8C6E6">${s}</div>
        <div class="pf gold" style="position:absolute;left:40px;top:186px;font-size:60px;opacity:.55">0${i + 1}</div>`);
      h += em(e, x + 34, y + 36, 140);
    });
    add(h, `Итоги. Первое: по одному T вклад стадий не определить, нужен датчик B. Второе: при известном T первая задержка равномерна, и при T = E T вероятность, что она больше половины, равна 0,67. Третье: ускорять выгоднее R1 — риск падает с 0,108 до 0,013, контрольная серия подтвердила порядок. Четвёртое: ЦПТ даёт 0,829, стенд — 0,837.`);
  }

  // ---------- 18. Thanks ----------
  add(bg({ seed: 181, garland: true, drift: 150, bokeh: 34, flakes: [[1000, 170, 20, .28], [90, 520, 22, .25]] })
    + `<div class="head" style="left:130px;top:250px;width:900px">
        <div class="eyebrow">Защита лабораторной № 3–4</div>
        <div class="pf gold gi" style="font-size:190px;line-height:1;filter:drop-shadow(0 6px 30px rgba(243,201,110,.35))">Спасибо!</div>
        <div style="font-size:33px;line-height:1.4;color:#DDE6FB;margin-top:26px;max-width:780px">С наступающим 2027 годом! Пусть все сообщения приходят раньше порога τ</div>
        <div class="hand" style="font-size:42px;margin-top:40px">Готовы ответить на вопросы</div>
      </div>`
    + polaroid(1110, 200, 640, meme('39t1o.jpg', 640, 400 / 600, [
      { x: .03, y: .02, w: .94, h: .2, t: 'Когда стенд выдал 0,837', fs: .068 },
      { x: .03, y: .78, w: .94, h: .2, t: 'а ЦПТ обещала 0,829', fs: .068 },
    ]), 'за удачную защиту!', 3)
    + em('1f942', 1000, 640, 190) + em('1f381', 1640, 700, 170) + em('1f384', 1500, 760, 150),
    'Спасибо за внимание! С наступающим Новым годом. Готовы ответить на вопросы.', { nofoot: true });
};
