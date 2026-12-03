import { Fragment } from 'react';

// Минимальная разметка из банка ФИПИ: **жирный** и переносы строк.
export function Inline({ text }: { text: string }) {
  const parts = text.split('**');
  return <>{parts.map((p, i) => (i % 2 ? <b key={i}>{p}</b> : <Fragment key={i}>{p}</Fragment>))}</>;
}

export default function Md({ text, className }: { text: string; className?: string }) {
  // Жирный может переходить через перенос строки — считаем звёздочки по всему тексту, а не по строкам.
  const lines = text.split('\n');
  let bold = false;
  return (
    <div className={'md ' + (className || '')}>
      {lines.map((line, li) => {
        const parts = line.split('**');
        const out = parts.map((p, i) => {
          if (i > 0) bold = !bold;
          return p ? (bold ? <b key={i}>{p}</b> : <Fragment key={i}>{p}</Fragment>) : null;
        });
        return <p key={li}>{out}</p>;
      })}
    </div>
  );
}
