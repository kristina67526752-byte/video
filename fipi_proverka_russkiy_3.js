(async () => {
  const KEY = {"595071": [7, "c", ["14", "1", "13"]], "6408BF": [11, "t", ["12578", "1257", "1258"]], "150DC8": [23, "c", ["135", "13", "35", "15"]], "86686D": [33, "c", ["345", "35", "34", "25", "23"]], "0A9E3C": [61, "c", ["12", "14", "24", "125", "145", "1234", "1235"]], "E91CDE": [105, "c", ["3", "24", "34", "234", "4", "25"]], "D54F2D": [101, "t", ["ктонибудьникто", "никтоктонибудь", "кто-нибудь,никто"]]};
  const LS = 'fipiOgeRusCheck3';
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
    a.download = 'fipi_proverka_russkiy_3.csv';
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
    else v = list;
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
