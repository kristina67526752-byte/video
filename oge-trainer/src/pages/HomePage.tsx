import { Link } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { countFor, pct } from '../lib/progress';
import { Legend, ProgressBar } from '../components/ProgressBar';
import { SUBJECTS, subjectOf } from '../lib/types';

export default function HomePage() {
  const { profile, index, states, attempts, subject } = useApp();
  if (!index) return null;
  const sections = index.sections.filter((s) => subjectOf(s.id) === subject);
  const all = [...index.tasksById.values()].filter((t) => subjectOf(t.section_id) === subject);
  const total = countFor(all, states);
  const mine = attempts.filter((a) => subjectOf(a.section_id) === subject);
  const last = mine.length ? index.tasksById.get(mine[mine.length - 1].task_id) : undefined;
  const lastPassage = last?.passage_id ? index.passageById.get(last.passage_id) : undefined;

  return (
    <div className="page">
      <div className="hello">
        <div>
          <h1>Здравствуйте, {profile?.display_name.split(' ')[0]}!</h1>
          <p className="muted">{SUBJECTS[subject].brand}: выберите раздел или продолжите с того места, где остановились.</p>
        </div>
        {lastPassage && <Link className="btn primary" to={`/p/${lastPassage.id}`}>Продолжить: {lastPassage.title}</Link>}
      </div>

      <div className="card summary">
        <div className="summary-nums">
          <div><b>{pct(total.correct, total.total)}%</b><span>выполнено</span></div>
          <div><b>{total.correct}</b><span>верно</span></div>
          <div><b className="bad-t">{total.wrong}</b><span>с ошибкой</span></div>
          <div><b>{pct(total.firstOk, total.attempted)}%</b><span>верно с 1-й попытки</span></div>
        </div>
        <ProgressBar c={total} />
        <Legend c={total} />
      </div>

      <div className="grid sections">
        {sections.map((s) => {
          const c = countFor(index.tasksBySection.get(s.id) || [], states);
          const n = index.passagesBySection.get(s.id)?.length || 0;
          return (
            <Link key={s.id} to={`/s/${s.id}`} className="card section-card">
              <div className="section-num">{s.title}</div>
              <h2>{s.subtitle}</h2>
              {s.kind === 'open' ? (
                <p className="muted small">{n} {subject === 'ru' ? 'текстов' : 'заданий'} · без автопроверки: выполненное отправляйте преподавателю в личные сообщения</p>
              ) : (
                <>
                  <p className="muted small">{n} {s.kind === 'matching' ? 'наборов текстов' : subject === 'ru' && s.id !== 'ru-text' ? 'вариантов' : 'текстов'} · {c.total} заданий</p>
                  <ProgressBar c={c} />
                  <Legend c={c} />
                </>
              )}
            </Link>
          );
        })}
      </div>
    </div>
  );
}
