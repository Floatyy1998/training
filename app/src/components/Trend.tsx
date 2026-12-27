import { useMemo, useRef, useState } from 'react';
import { noon, type FitDay } from '../lib/coach';
import { num } from '../lib/format';
const DAY = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'short' }), MONTH = new Intl.DateTimeFormat('de-DE', { month: 'short' }), FULL = new Intl.DateTimeFormat('de-DE', { weekday: 'long', day: 'numeric', month: 'long' });
/** Fitness und Müdigkeit über die Zeit. Ab heute gestrichelt: so geht es weiter, wenn man den Plan fährt */
export function Trend({ days, today }: { days: FitDay[]; today: string }) {
  const box = useRef<HTMLDivElement>(null), [at, setAt] = useState<number | null>(null), n = days.length, cut = Math.max(0, days.findIndex(d => d.d === today)), ahead = cut < n - 1;
  const g = useMemo(() => { const most = Math.max(20, ...days.map(d => Math.max(d.fit, d.tired))), step = [10, 20, 25, 50, 100, 200].find(s => most / s <= 5) ?? 500, hi = Math.ceil(most / step) * step; return { hi, ticks: Array.from({ length: hi / step + 1 }, (_, i) => i * step) }; }, [days]);
  const x = (i: number) => i / (n - 1) * 100, y = (v: number) => 100 - v / g.hi * 100, path = (k: 'fit' | 'tired', a: number, b: number) => days.slice(a, b).map((d, i) => `${x(a + i).toFixed(2)},${y(d[k]).toFixed(2)}`).join(' ');
  let last = -99; const marks = days.map((d, i) => ({ i, d: new Date(noon(d.d)) })).filter(m => n > 75 ? m.d.getDate() === 1 : m.d.getDay() === 1).filter(m => { if (x(m.i) - last < 12 || x(m.i) > 95) return false; last = x(m.i); return true; });
  const move = (e: React.PointerEvent) => { const r = box.current!.getBoundingClientRect(); setAt(Math.max(0, Math.min(n - 1, Math.round((e.clientX - r.left) / r.width * (n - 1))))); }, d = at === null ? null : days[at];
  return <figure className="trend"><div className="keys"><span><i className="fit" />Fitness</span><span><i className="tired" />Müdigkeit</span>{ahead && <span><i className="soon" />Vorschau, wenn du den Plan fährst</span>}</div>
    <div className="trendgrid"><div className="yax" aria-hidden="true">{g.ticks.map(t => <span key={t} style={{ top: y(t) + '%' }}>{t}</span>)}</div>
      <div ref={box} className="trendplot" role="img" aria-label={`Fitness heute ${num(days[cut].fit)}, Müdigkeit ${num(days[cut].tired)}. Alle Wochen stehen unten in der Tabelle.`} onPointerMove={move} onPointerDown={move} onPointerLeave={() => setAt(null)}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{g.ticks.map(t => <line key={t} x1="0" x2="100" y1={y(t)} y2={y(t)} />)}
          {(['tired', 'fit'] as const).map(k => <g key={k} className={k}><polyline points={path(k, 0, cut + 1)} />{ahead && <polyline className="dash" points={path(k, cut, n)} />}</g>)}</svg>
        {ahead && <u style={{ left: x(cut) + '%' }}><span>Heute</span></u>}
        {d && at !== null && <><i className="cross" style={{ left: x(at) + '%' }} />{(['tired', 'fit'] as const).map(k => <i key={k} className={'pt ' + k} style={{ left: x(at) + '%', top: y(d[k]) + '%' }} />)}
          <div className="tip" style={x(at) > 55 ? { right: 100 - x(at) + 2 + '%' } : { left: x(at) + 2 + '%' }}><b>{FULL.format(noon(d.d))}</b><span><i className="fit" />Fitness <strong>{num(d.fit)}</strong></span><span><i className="tired" />Müdigkeit <strong>{num(d.tired)}</strong></span><span>Belastung {d.d > today ? 'geplant' : 'an dem Tag'} <strong>{num(d.load)}</strong></span></div></>}
      </div><div className="xax" aria-hidden="true">{marks.map(m => <span key={m.i} style={{ left: x(m.i) + '%' }}>{n > 75 ? MONTH.format(m.d) : DAY.format(m.d)}</span>)}</div></div></figure>;
}
