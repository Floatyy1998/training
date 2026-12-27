import type { CSSProperties } from 'react';
import { zoneColor } from '../lib/metrics';
import { totalTime, type Step } from '../lib/workouts';
/** Trainingsplan als Balken in Zonenfarben. Rampen sind schräg, freie Abschnitte schraffiert. hi: höchster Wert der Achse, damit mehrere Pläne vergleichbar sind */
export function Plan({ steps, ftp, pos, line = true, hi }: { steps: Step[]; ftp: number; pos?: number; line?: boolean; hi?: number }) {
  const sum = totalTime(steps) || 1, top = hi ?? Math.max(ftp * 1.2, ...steps.map(s => Math.max(s.w, s.to ?? 0) * 1.05)); let x = 0;
  return <div className="plan" aria-hidden="true">{steps.map((s, i) => {
    const l = x, p = s.s / sum * 100, most = Math.max(s.w, s.to ?? s.w), cut = (w: number) => `${100 - w / (most || 1) * 100}%`; x += s.s;
    const style: CSSProperties = { left: l / sum * 100 + '%', width: `calc(${p}% - min(1.5px, ${p / 4}%))`, height: Math.min(100, Math.max(4, most / top * 100)) + '%', background: s.pct ? zoneColor(s.pct, 100) : zoneColor(s.w, ftp), opacity: pos !== undefined && pos > x ? .35 : 1 };
    if (s.to !== undefined) style.clipPath = `polygon(0 ${cut(s.w)}, 100% ${cut(s.to)}, 100% 100%, 0 100%)`;
    return <i key={i} className={s.free ? 'free' : undefined} style={style} />;
  })}{line && <u style={{ bottom: ftp / top * 100 + '%' }} />}{pos !== undefined && <b style={{ left: pos / sum * 100 + '%' }} />}</div>;
}
