import type { CSSProperties } from 'react';
import { weekInfo, type TrainPlan } from '../lib/coach';
import { Icon } from './ui';
/** Der ganze Plan als Treppe: eine Stufe pro Woche, so hoch wie ihre Belastung. Der Umriss ist geplant, die Füllung gefahren */
export function PlanStairs({ plan, rode, now, sel, set }: { plan: TrainPlan; /** Gefahrene Belastung je Woche */ rode?: number[]; now?: number; sel?: number; set?: (w: number) => void }) {
  const l = plan.phases.map((phase, w) => ({ ...weekInfo(plan, w), phase, rode: Math.round(rode?.[w] ?? 0) })), hi = Math.max(...l.map(x => Math.max(x.tss, x.rode)), 1), groups: { name: string; n: number }[] = [];
  l.forEach(x => { const g = groups.at(-1); if (g?.name === x.phase) g.n++; else groups.push({ name: x.phase, n: 1 }); });
  return <div className="pstairs" style={{ '--weeks': plan.weeks } as CSSProperties}>
    {l.map((x, w) => { const test = x.l.some(s => s.kind === 'test'), body = <><span className="col">{test && <em style={{ bottom: Math.max(x.tss, x.rode) / hi * 100 + '%' }}><Icon n="gauge" /></em>}<i style={{ height: x.tss / hi * 100 + '%' }} />{x.rode > 0 && <b style={{ height: x.rode / hi * 100 + '%' }} />}</span><strong>{w + 1}</strong></>, say = `Woche ${w + 1}, ${x.phase}: Belastung ${x.tss} geplant${rode ? `, ${x.rode} gefahren` : ''}${test ? ', mit Test' : ''}`, cls = (w === now ? 'now ' : '') + x.phase.toLowerCase();
      return set ? <button key={w} type="button" className={cls} aria-pressed={w === sel} aria-label={say} title={say} onClick={() => set(w)}>{body}</button> : <div key={w} className={cls} title={say}><span className="sr">{say}</span>{body}</div>; })}
    <div className="phases" aria-hidden="true">{groups.map((g, i) => <span key={i} style={{ gridColumn: 'span ' + g.n }}>{g.name}</span>)}</div></div>;
}
