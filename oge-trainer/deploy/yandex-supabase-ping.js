// Yandex Cloud Function «будильник» для Supabase.
// Раз в день (по таймеру) делает маленький запрос к базе, чтобы бесплатный проект не уходил на паузу.
// Переменные окружения функции: SUPABASE_URL (https://….supabase.co) и ANON_KEY (ключ anon).
module.exports.handler = async function () {
  const url = process.env.SUPABASE_URL.replace(/\/+$/, '') + '/rest/v1/rpc/is_teacher';
  const key = process.env.ANON_KEY;
  const r = await fetch(url, {
    method: 'POST',
    headers: { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
    body: '{}',
  });
  const text = await r.text();
  console.log('Supabase ответил:', r.status, text.slice(0, 200));
  return { statusCode: 200, body: `Supabase: ${r.status} ${text.slice(0, 200)}` };
};
