import type { MultiOptions, Task, TextOptions } from './types';
import { subjectOf } from './types';

// Нормализация как в функции normalize_answer на сервере: регистр и пробелы не важны, орфография важна.
export function normalizeAnswer(s: string): string {
  return (s || '').toLowerCase().replace(/[’‘`´]/g, "'").replace(/\s+/g, '');
}

export function loginToEmail(login: string): string {
  const v = login.trim();
  if (v.includes('@')) return v.toLowerCase();
  return `${v.toLowerCase()}@oge-trainer.local`;
}

export function isValidLogin(v: string): boolean {
  const s = v.trim();
  if (s.includes('@')) return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);
  return /^[a-zA-Z0-9._-]{3,32}$/.test(s);
}

export function isMulti(task: Task): boolean {
  return task.kind === 'choice' && !!task.options && !Array.isArray(task.options) && 'multi' in task.options;
}
export function multiItems(task: Task) {
  return isMulti(task) ? (task.options as MultiOptions).items : [];
}

/** Цифры без повторов по возрастанию: «3 1,4» → «134». */
export function sortDigits(s: string): string {
  return [...new Set(s.replace(/\D/g, '').split(''))].sort().join('');
}

/** Ответ в том виде, в котором его хранит база: для русского ё = е, для заданий «на цифры» порядок не важен. */
export function prepareAnswer(task: Task, value: string): string {
  let v = value.trim();
  if (subjectOf(task.section_id) !== 'ru') return v;
  v = v.replace(/ё/g, 'е').replace(/Ё/g, 'Е');
  const anyOrder = task.kind === 'text' && !!(task.options as TextOptions | null)?.anyOrder;
  if ((anyOrder || isMulti(task)) && /^[\d\s,.;]+$/.test(v)) v = sortDigits(v);
  return v;
}
