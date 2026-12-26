import { zoneColor } from '../lib/metrics';
import { totalTime, type Step } from '../lib/workouts';
/** Watt-Plan als Balken in Zonenfarben */
export function Plan({ steps, ftp, pos, line = true }: { steps: Step[]; ftp: number; pos?: number; line?: boolean }) {
  const sum = totalTime(steps) || 1, hi = Math.max(ftp * 1.2, ...steps.map(s => s.w * 1.05)); let x = 0;
  return <div className="plan" aria-hidden="true">{steps.map((s, i) => { const l = x; x += s.s; return <i key={i} style={{ left: l / sum * 100 + '%', width: `calc(${s.s / sum * 100}% - 1.5px)`, height: Math.max(4, s.w / hi * 100) + '%', background: zoneColor(s.w, ftp), opacity: pos !== undefined && pos > x ? .35 : 1 }} />; })}{line && <u style={{ bottom: ftp / hi * 100 + '%' }} />}{pos !== undefined && <b style={{ left: pos / sum * 100 + '%' }} />}</div>;
}
