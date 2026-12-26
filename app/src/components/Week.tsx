import { useState } from 'react';
import { Link } from 'react-router-dom';
import { account, type Activity } from '../lib/data';
import { hours, km, num, weekStart } from '../lib/format';
import type { Sport } from '../lib/session';
import { Avatar, Icon } from './ui';

export type Metric = 'dist' | 'dur' | 'up';
export type Which = 'all' | Sport;
type Sum = Record<Metric, number> & { n: number };
const NAMES: Record<Sport, string> = { run: 'Laufen', bike: 'Rad' }, SPORTS: Sport[] = ['run', 'bike'];
const UNIT: Record<Metric, string> = { dist: 'Kilometer', dur: 'Stunden', up: 'Höhenmeter' };
const plain = (m: Metric, v: number) => m === 'dist' ? km(v, v >= 1e5 ? 0 : 1) : m === 'dur' ? num(v / 3600, 1) : num(v);
const full = (m: Metric, v: number) => m === 'dist' ? plain(m, v) + ' km' : m === 'dur' ? hours(v) : num(v) + ' m';
const sum = (l: Activity[], s: Sport): Sum => l.filter(x => x.sport === s).reduce((a, x) => ({ dist: a.dist + x.dist, dur: a.dur + x.dur, up: a.up + x.up, n: a.n + 1 }), { dist: 0, dur: 0, up: 0, n: 0 });
const DAY = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'numeric' }), MONTH = new Intl.DateTimeFormat('de-DE', { month: 'short' });
/** Montag bis Sonntag. Unter dem Balken stehen nur die Tage, der Monat gehört zum Sonntag */
const span = (from: number) => { const a = new Date(from), b = new Date(a.getFullYear(), a.getMonth(), a.getDate() + 6); return { k: `${DAY.format(a)} bis ${DAY.format(b)}`, days: `${a.getDate()}.–${b.getDate()}.`, month: MONTH.format(b) }; };
const shown = (w: Which) => w === 'all' ? SPORTS : [w];

/** Eigene Woche, getrennt nach Laufen und Rad. Ein Tipp auf einen Balken zeigt die Werte dieser Woche */
export function Week({ list, metric, which }: { list: Activity[]; metric: Metric; which: Which }) {
  const [sel, setSel] = useState(7), sports = shown(which);
  const weeks = Array.from({ length: 8 }, (_, i) => { const from = weekStart(Date.now(), 7 - i), to = i === 7 ? Infinity : weekStart(Date.now(), 6 - i), l = list.filter(x => x.start >= from && x.start < to); return { ...span(from), run: sum(l, 'run'), bike: sum(l, 'bike') }; });
  const total = (w: typeof weeks[0]) => sports.reduce((s, x) => s + w[x][metric], 0), hi = Math.max(...weeks.map(total), 1e-6), w = weeks[sel];
  return <section className="week"><h2>{sel === 7 ? 'Deine Woche' : `Deine Woche vom ${w.k}`}</h2>
    <div className="weekgrid"><div className="sports">{sports.map(s => <div key={s} className={'sp ' + s}><span className="key"><Icon n={s} /></span><div><h3>{NAMES[s]}</h3><strong>{plain('dist', w[s].dist)} <small>km</small></strong><p>{w[s].n ? `${hours(w[s].dur)}, ${num(w[s].up)} m bergauf` : 'Noch nichts in dieser Woche'}</p></div></div>)}</div>
      <figure><figcaption>{UNIT[metric]} pro Woche</figcaption><div className="wbars">{weeks.map((x, i) => { const t = total(x); return <button key={i} type="button" aria-pressed={i === sel} aria-label={`Woche vom ${x.k}: ${sports.map(s => `${NAMES[s]} ${full(metric, x[s][metric])}`).join(', ')}`} title={sports.map(s => `${NAMES[s]}: ${full(metric, x[s][metric])}`).join('\n')} onClick={() => setSel(i)}>
        <span>{t > 0 && (i === sel || t === hi) ? plain(metric, t) : ''}</span><i>{t > 0 && [...sports].reverse().map(s => x[s][metric] > 0 && <b key={s} className={s} style={{ height: Math.max(2, x[s][metric] / hi * 100) + '%' }} />)}</i><em>{x.days}<small>{x.month !== weeks[i - 1]?.month && x.month}</small></em></button>; })}</div></figure></div></section>;
}
const ASK: Record<Metric, string> = { dist: 'Wer kommt am weitesten?', dur: 'Wer trainiert am längsten?', up: 'Wer klettert am höchsten?' };
export function Board({ people, metric, which }: { people: { id: string; list: Activity[] }[]; metric: Metric; which: Which }) {
  const now = weekStart(), sports = shown(which);
  const rows = people.map(p => { const l = p.list.filter(x => x.start >= now), v = { run: sum(l, 'run')[metric], bike: sum(l, 'bike')[metric] }; return { id: p.id, v, t: sports.reduce((s, x) => s + v[x], 0) }; }).sort((a, b) => b.t - a.t), hi = Math.max(...rows.map(r => r.t), 1e-6);
  return <section><h2>{ASK[metric]}</h2><p className="dim">{which === 'all' ? 'Laufen und Rad zusammen' : 'Nur ' + NAMES[which]}, seit Montag</p>
    <ol className="board">{rows.map(r => { const p = account.who(r.id); return <li key={r.id}><Link to={'/sportler/' + r.id} title={sports.map(s => `${NAMES[s]}: ${full(metric, r.v[s])}`).join('\n')}><Avatar p={p} /><div><span><b>{r.id === account.uid ? 'Du' : p.name}</b><strong>{full(metric, r.t)}</strong></span><i>{sports.map(s => r.v[s] > 0 && <u key={s} className={s} style={{ width: Math.max(1, r.v[s] / hi * 100) + '%' }} />)}</i></div></Link></li>; })}</ol></section>;
}
