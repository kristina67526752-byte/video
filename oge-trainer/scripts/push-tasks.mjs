// Загрузка/обновление заданий из data/tasks.json в Supabase.
//   npm run check-tasks   — только проверить файл (ничего не отправляет)
//   npm run push-tasks    — проверить и загрузить (нужны VITE_SUPABASE_URL и SUPABASE_SERVICE_ROLE_KEY в .env.local)
// Повторный запуск безопасен: существующие записи обновляются по id, попытки учеников не трогаются.
import { readFileSync, existsSync } from 'node:fs';
import { createClient } from '@supabase/supabase-js';
import { applySettings } from './settings.mjs';

const dryRun = process.argv.includes('--dry-run');
const file = new URL('../data/tasks.json', import.meta.url);


function validate(data) {
  const errors = [];
  const sectionIds = new Set(); const passageIds = new Set(); const taskIds = new Set();
  for (const s of data.sections || []) {
    if (!s.id || !s.title) errors.push(`Раздел без id/title: ${JSON.stringify(s).slice(0, 80)}`);
    if (!['matching', 'tfn', 'gap', 'open'].includes(s.kind)) errors.push(`Раздел ${s.id}: kind должен быть matching | tfn | gap`);
    if (sectionIds.has(s.id)) errors.push(`Повтор id раздела ${s.id}`); sectionIds.add(s.id);
  }
  for (const p of data.passages || []) {
    if (!p.id) errors.push('Текст без id');
    if (!sectionIds.has(p.section_id)) errors.push(`Текст ${p.id}: нет раздела ${p.section_id}`);
    if (passageIds.has(p.id)) errors.push(`Повтор id текста ${p.id}`); passageIds.add(p.id);
  }
  for (const t of data.tasks || []) {
    const where = `Задание ${t.id}`;
    if (!t.id) errors.push('Задание без id');
    if (taskIds.has(t.id)) errors.push(`Повтор id задания ${t.id}`); taskIds.add(t.id);
    if (!sectionIds.has(t.section_id)) errors.push(`${where}: нет раздела ${t.section_id}`);
    if (t.passage_id && !passageIds.has(t.passage_id)) errors.push(`${where}: нет текста ${t.passage_id}`);
    if (!['text', 'choice', 'matching', 'open'].includes(t.kind)) errors.push(`${where}: kind должен быть text | choice | matching | open`);
    if (t.kind === 'open') { if (!t.prompt) errors.push(`${where}: пустой prompt`); continue; }
    if (!t.prompt) errors.push(`${where}: пустой prompt`);
    if (!Array.isArray(t.answers) || !t.answers.length || t.answers.some((a) => typeof a !== 'string' || !a.trim())) errors.push(`${where}: answers должен быть непустым списком строк`);
    const ru = String(t.section_id).startsWith('ru-');
    if (t.kind === 'text' && !ru && !String(t.prompt).includes('_____')) errors.push(`${where}: в prompt нет пропуска «_____» (5 подчёркиваний)`);
    const multi = t.kind === 'choice' && t.options && t.options.multi === true;
    if (multi) {
      const values = new Set((t.options.items || []).map((o) => o.value));
      if (!values.size) errors.push(`${where}: для выбора нескольких вариантов нужен options.items`);
      else if (t.answers.some((a) => !/^\d+$/.test(a) || [...a].some((c) => !values.has(c)) || [...a].sort().join('') !== a)) errors.push(`${where}: ответ должен состоять из номеров вариантов по возрастанию`);
    } else {
      if (t.kind === 'choice' && (!Array.isArray(t.options) || !t.options.length)) errors.push(`${where}: для choice нужен список options [{value,label}]`);
      if (t.kind === 'choice' && Array.isArray(t.options) && !t.options.some((o) => o.value === t.answers[0])) errors.push(`${where}: ответ ${t.answers[0]} не совпадает ни с одним value в options`);
    }
    if (t.kind === 'text' && t.options && t.options.anyOrder && t.answers.some((a) => !/^\d+$/.test(a) || [...a].sort().join('') !== a)) errors.push(`${where}: ответ из цифр должен быть записан по возрастанию`);
    if (ru && /ё/i.test(t.answers.join(''))) {
      const plain = new Set(t.answers.map((a) => a.replace(/ё/g, 'е').replace(/Ё/g, 'Е')));
      if ([...plain].some((a) => !t.answers.includes(a))) errors.push(`${where}: для ответа с «ё» добавьте вариант с «е»`);
    }
    if (t.kind === 'matching') {
      const o = t.options || {};
      if (!Array.isArray(o.letters) || !Array.isArray(o.questions)) errors.push(`${where}: для matching нужны options.letters и options.questions`);
      else if (t.answers[0].length !== o.letters.length || /[^1-9]/.test(t.answers[0])) errors.push(`${where}: ответ должен состоять из ${o.letters.length} цифр (по одной на каждый текст)`);
    }
  }
  return errors;
}

// Порции поменьше и повтор при обрыве: у части сетей крупные запросы к supabase.co обрываются («fetch failed»).
const MAX_ROWS = 40;
const MAX_BYTES = 150_000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function batches(rows) {
  const out = []; let cur = []; let size = 0;
  for (const r of rows) {
    const n = Buffer.byteLength(JSON.stringify(r));
    if (cur.length && (cur.length >= MAX_ROWS || size + n > MAX_BYTES)) { out.push(cur); cur = []; size = 0; }
    cur.push(r); size += n;
  }
  if (cur.length) out.push(cur);
  return out;
}

async function upsert(sb, table, rows) {
  let done = 0;
  for (const part of batches(rows)) {
    for (let attempt = 1; ; attempt++) {
      let msg = null;
      try {
        const { error } = await sb.from(table).upsert(part, { onConflict: 'id' });
        if (error) msg = error.message;
      } catch (e) { msg = String(e.message || e); }
      if (!msg) break;
      const network = /fetch failed|network|ECONNRESET|ETIMEDOUT|socket|terminated|timeout/i.test(msg);
      if (!network || attempt >= 6) throw new Error(`${table}: ${msg}`);
      process.stdout.write(`\n  связь оборвалась, повторяю (${attempt} из 5)…`);
      await sleep(2000 * attempt);
    }
    done += part.length;
    process.stdout.write(`\r  ${table}: ${done} / ${rows.length}        `);
  }
  process.stdout.write('\n');
}

const data = JSON.parse(readFileSync(file, 'utf8'));
const errors = validate(data);
console.log(`Разделов: ${data.sections.length}, текстов: ${data.passages.length}, заданий: ${data.tasks.length}`);
if (errors.length) {
  console.error(`\nНайдено ошибок: ${errors.length}\n- ` + errors.slice(0, 50).join('\n- '));
  process.exit(1);
}
console.log('Файл заданий в порядке.');
if (dryRun) process.exit(0);

applySettings();
const url = process.env.VITE_SUPABASE_URL; const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
if (!url || !key || key.startsWith('eyJhbGciOi...')) {
  console.error('\nОткройте файл НАСТРОЙКИ.txt в папке проекта и вставьте адрес проекта и ключ service_role (см. инструкцию внутри файла).');
  process.exit(1);
}
let role = null;
try { role = JSON.parse(Buffer.from(key.split('.')[1], 'base64url').toString()).role; } catch { /* не JWT */ }
if (role && role !== 'service_role') {
  console.error(`\n✗ В строке SUPABASE_SERVICE_ROLE_KEY стоит ключ «${role}», а нужен «service_role».\n  Supabase → Project Settings → API Keys → View legacy API keys → service_role → Reveal → скопировать.`);
  process.exit(1);
}
if (key.startsWith('sb_')) {
  console.error('\n✗ В строке SUPABASE_SERVICE_ROLE_KEY стоит ключ нового формата (sb_...). Нужен legacy-ключ service_role (начинается с eyJ).');
  process.exit(1);
}
let sb;
try {
  sb = createClient(url, key, { auth: { persistSession: false } });
} catch {
  console.error(`\n✗ Неверный адрес проекта: «${url}». В файле НАСТРОЙКИ.txt строка должна выглядеть так:\n  VITE_SUPABASE_URL=https://abcd1234.supabase.co\nБез лишних слов перед https.`);
  process.exit(1);
}
// Письма и устная часть (kind = open) не проверяются на сервере — в базу их не загружаем, сайт берёт их из catalog.json.
const openSections = new Set(data.sections.filter((s) => s.kind === 'open').map((s) => s.id));
data.sections = data.sections.filter((s) => !openSections.has(s.id));
data.passages = data.passages.filter((p) => !openSections.has(p.section_id));
data.tasks = data.tasks.filter((t) => t.kind !== 'open');
const pick = (o, keys) => Object.fromEntries(keys.map((k) => [k, o[k] ?? null]));
try {
  await upsert(sb, 'sections', data.sections.map((s) => pick(s, ['id', 'title', 'subtitle', 'kind', 'instruction', 'sort'])));
  await upsert(sb, 'passages', data.passages.map((p) => ({ ...pick(p, ['id', 'section_id', 'title', 'sort']), body: p.body ?? '' })));
  await upsert(sb, 'tasks', data.tasks.map((t) => ({ ...pick(t, ['id', 'section_id', 'passage_id', 'sort', 'number', 'kind', 'prompt', 'word', 'options', 'topic', 'answers']), explanation: t.explanation ?? '' })));
  console.log('Готово! Задания загружены в Supabase.');
} catch (e) {
  const m = String(e.message || e);
  console.error('\n✗ Не удалось загрузить задания: ' + m);
  if (/fetch failed|ENOTFOUND|getaddrinfo/i.test(m)) console.error('  Проверьте адрес проекта в НАСТРОЙКИ.txt (вида https://abcd1234.supabase.co) и интернет.');
  else if (/permission denied/i.test(m)) console.error('  У служебного ключа нет прав на таблицы. Выполните в Supabase → SQL Editor:\n    grant usage on schema public to service_role;\n    grant all on all tables in schema public to service_role;\n    grant all on all sequences in schema public to service_role;\n  и запустите npm run push-tasks ещё раз.');
  else if (/Invalid API key|JWT|401|403/i.test(m)) console.error('  Проверьте ключ service_role в НАСТРОЙКИ.txt: скопируйте его заново целиком (legacy-ключ, начинается с eyJ).');
  else if (/relation|does not exist|schema cache/i.test(m)) console.error('  В базе нет таблиц: выполните файл supabase/schema.sql в Supabase → SQL Editor.');
  process.exit(1);
}
