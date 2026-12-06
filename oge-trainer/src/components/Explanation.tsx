import type { Task } from '../lib/types';
import { formatAnswer } from '../lib/progress';
import { subjectOf } from '../lib/types';

// В разборах по русскому вставленная буква выделена заглавной внутри слова (стЕной) — показываем её жирной.
function markLetters(text: string, key: string) {
  const parts = text.split(/(?<=[а-яё])([А-ЯЁ]{1,2})(?=[а-яё]|\b|[^А-ЯЁа-яё])/u);
  return parts.map((p, i) => (i % 2 ? <b key={key + i} className="ins">{p}</b> : <span key={key + i}>{p}</span>));
}

function renderRu(line: string) {
  const parts = line.split(/(«[^»]*»)/g);
  return parts.map((p, i) => (p.startsWith('«') ? <q key={i}>{p.slice(1, -1)}</q> : <span key={i}>{markLetters(p, String(i))}</span>));
}

function renderLine(line: string) {
  const parts = line.split(/(«[^»]*»)/g);
  return parts.map((p, i) => (p.startsWith('«') ? <q key={i}>{p.slice(1, -1)}</q> : <span key={i}>{p}</span>));
}

export default function Explanation({ task, answers, explanation }: { task: Task; answers: string[]; explanation: string }) {
  const main = answers[0] ?? '';
  const extra = answers.slice(1);
  const steps = explanation.split('\n').filter(Boolean);
  const ru = subjectOf(task.section_id) === 'ru';
  return (
    <div className="explain">
      <div className="explain-answer">
        Правильный ответ: <b>{formatAnswer(task, main)}</b>
        {extra.length > 0 && <span className="muted small"> · также засчитывается: {extra.join(', ')}</span>}
      </div>
      {steps.length > 0 && ru && (
        <ul className="steps ru-steps">
          {steps.map((s, i) => <li key={i} className={/^(Ответ|Буква|Помните)/.test(s) ? 'final' : ''}>{renderRu(s)}</li>)}
        </ul>
      )}
      {steps.length > 0 && !ru && (
        <ol className="steps">
          {steps.map((s, i) => <li key={i} className={/^(Ответ|Помните)/.test(s) ? 'final' : ''}>{renderLine(s)}</li>)}
        </ol>
      )}
    </div>
  );
}
