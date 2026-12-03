(async () => {
  const KEY = {"174796": [26, "c", ["15"]], "210764": [31, "t", ["2345679"]], "216989": [68, "c", ["345"]], "413155": [76, "c", ["24"]], "475568": [31, "t", ["1246"]], "595071": [7, "c", ["4"]], "598055": [55, "c", ["45"]], "687531": [35, "c", ["145"]], "907542": [84, "c", ["345"]], "49E9FF": [1, "t", ["3789"]], "27A1F7": [2, "t", ["134689"]], "DA2800": [5, "c", ["45"]], "6D8605": [6, "c", ["145"]], "EE1A7D": [8, "s", ["243"]], "2D39BB": [10, "t", ["46"]], "6408BF": [11, "t", ["1278"]], "1AD315": [12, "t", ["12578"]], "E974DF": [17, "c", ["34"]], "76D2A4": [20, "t", ["1346789"]], "2F44AC": [21, "c", ["25"]], "A33EA4": [21, "c", ["135"]], "BF11C4": [23, "s", ["534"]], "150DC8": [23, "c", ["1345"]], "740E9C": [25, "t", ["36"]], "32A8EA": [30, "c", ["145"]], "475D65": [30, "c", ["145"]], "B28A6B": [31, "s", ["254"]], "86686D": [33, "c", ["245"]], "E86334": [35, "c", ["124"]], "57F117": [43, "t", ["13489"]], "B3D195": [49, "t", ["19"]], "697CC3": [55, "c", ["125"]], "B91583": [59, "c", ["15"]], "B45EEB": [59, "c", ["25"]], "D8AAB6": [60, "c", ["145"]], "0A9E3C": [61, "c", ["124"]], "31F9EE": [63, "c", ["34"]], "3420E4": [63, "c", ["145"]], "C8F7F7": [64, "c", ["245"]], "73435E": [64, "c", ["145"]], "45C7CD": [69, "c", ["35"]], "6A29A3": [69, "c", ["35"]], "245FD8": [71, "c", ["34"]], "1778C1": [78, "c", ["35"]], "A8C763": [78, "c", ["24"]], "C8FEE5": [85, "c", ["15"]], "2AFA36": [87, "c", ["125"]], "A6CE50": [87, "c", ["125"]], "E9994F": [98, "c", ["14"]], "E91CDE": [105, "c", ["2"]], "B2E7E9": [107, "c", ["15"]]};
  const LS = 'fipiOgeRusCheck2';
  let res = {};
  try { res = JSON.parse(localStorage.getItem(LS) || '{}'); } catch (e) {}
  const save = () => { try { localStorage.setItem(LS, JSON.stringify(res)); } catch (e) {} };
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  window.fipiStop = () => { window.__fipiStop = true; console.log('Остановлюсь после текущего задания.'); };
  window.fipiExport = () => {
    const lines = ['id;status;answer;tries'];
    for (const id of Object.keys(KEY)) {
      const r = res[id] || {};
      lines.push([id, r.s || 'not_checked', (r.a || '').replace(/;/g, ','), r.n || 0].join(';'));
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([lines.join('\n')], { type: 'text/csv' }));
    a.download = 'fipi_proverka_russkiy_2.csv';
    document.body.appendChild(a); a.click();
  };
  window.__fipiStop = false;
  const fr = [...document.querySelectorAll('iframe')].find(f => /questions\.php/.test(f.src));
  if (!fr) { console.error('Не нашёл список заданий. Откройте страницу банка ОГЭ по русскому языку.'); return; }
  const base = new URL(fr.src);
  const loadPage = p => new Promise(ok => {
    const u = new URL(base); u.searchParams.set('page', p); u.searchParams.set('pagesize', 10);
    const t = setTimeout(ok, 20000);
    fr.onload = () => { clearTimeout(t); ok(); };
    fr.src = u.href;
  });
  const D = () => fr.contentDocument;
  const statusText = id => {
    const el = D().querySelector('#i' + id + ' .task-status');
    return el ? (el.textContent || '').trim() : '';
  };
  const classify = t => {
    const u = t.toUpperCase();
    if (!u || u === '…') return null;
    if (/НЕ\s*ВЕРН|ОШИБ|НЕПРАВ/.test(u)) return 'no';
    if (/ВЕРН|ПРАВИЛ/.test(u) || u === 'РЕШЕНО') return 'ok';
    if (u === 'НЕ РЕШЕНО') return 'no';
    return 'other';
  };
  let logged = 0;
  async function attempt(id, kind, val) {
    const d = D(); const form = d.getElementById('checkform' + id);
    const btn = d.querySelector('#i' + id + ' .answer-button');
    if (!form || !btn) return 'nf';
    if (kind === 't') {
      const inp = form.querySelector('input[type=text][name=answer]');
      inp.value = val;
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
    } else if (kind === 'c') {
      form.querySelectorAll('input[type=checkbox]').forEach(cb => {
        const want = val.includes(cb.value);
        if (cb.checked !== want) cb.click();
        cb.checked = want;
      });
    } else {
      const sels = [...form.querySelectorAll('select[name^=ans]')];
      [...val].forEach((c, i) => { if (sels[i]) { sels[i].value = c; sels[i].dispatchEvent(new Event('change', { bubbles: true })); } });
    }
    const el = d.querySelector('#i' + id + ' .task-status'); if (el) el.textContent = '…';
    btn.click();
    for (let i = 0; i < 60; i++) {
      await sleep(250);
      const t = statusText(id); const c = classify(t);
      if (c) {
        if (logged < 3) { logged++; console.log('Пример ответа сайта:', id, JSON.stringify(t), '→', c); }
        return c === 'other' ? 'other:' + t : c;
      }
    }
    return 'timeout';
  }
  const variants = (kind, list) => {
    let v = [];
    if (kind === 't') list.forEach(a => { v.push(a); if (/\s/.test(a)) v.push(a.replace(/\s+/g, '')); });
    else v = [list[0]];
    return [...new Set(v)];
  };
  const pages = {};
  for (const [id, [p]] of Object.entries(KEY)) (pages[p] = pages[p] || []).push(id);
  const todo = Object.keys(pages).map(Number).sort((a, b) => a - b);
  let done = Object.keys(res).length, total = Object.keys(KEY).length;
  console.log(`Сверка: ${total} заданий, уже проверено ${done}. Остановить: fipiStop()`);
  for (const p of todo) {
    const ids = pages[p].filter(id => !res[id] || res[id].s === 'nf' || res[id].s === 'timeout');
    if (!ids.length) continue;
    await loadPage(p); await sleep(800);
    try { fr.contentWindow.alert = () => {}; fr.contentWindow.confirm = () => true; } catch (e) {}
    for (const id of ids) {
      if (window.__fipiStop) { save(); console.log('Остановлено. Запустите скрипт снова, чтобы продолжить.'); return; }
      const [, kind, list] = KEY[id];
      let out = { s: 'wrong', a: '', n: 0 };
      for (const v of variants(kind, list)) {
        out.n++;
        const r = await attempt(id, kind, v);
        await sleep(300);
        if (r === 'ok') { out = { s: v === list[0] ? 'ok' : 'ok_alt', a: v, n: out.n }; break; }
        if (r !== 'no') { out = { s: r, a: '', n: out.n }; break; }
      }
      res[id] = out; save();
    }
    done = Object.values(res).filter(r => r.s !== 'nf').length;
    const ok = Object.values(res).filter(r => r.s.startsWith('ok')).length;
    console.log(`Страница ${p + 1}: проверено ${done}/${total}, верно ${ok}`);
  }
  const c = {}; Object.values(res).forEach(r => { const k = r.s.split(':')[0]; c[k] = (c[k] || 0) + 1; });
  console.log('Готово!', c);
  window.fipiExport();
})();
