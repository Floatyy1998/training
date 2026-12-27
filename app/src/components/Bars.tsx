import { useState } from 'react';
import { ticks } from './Plot';
export type Bar = { key: string; title: string; mark?: string; parts: { name: string; color: string; v: number }[] };
/** Gestapelte Balken über die Zeit. Antippen zeigt die Werte, sonst steht dort der Durchschnitt */
export function Bars({ bars, fmt, axis, label, mean }: { bars: Bar[]; fmt: (v: number) => string; axis: (v: number) => string; label: string; /** Durchschnitt als Linie */ mean?: number }) {
  const [at, setAt] = useState<number | null>(null), sum = (b: Bar) => b.parts.reduce((s, p) => s + p.v, 0), t = ticks(0, Math.max(...bars.map(sum), 1e-6), 4), hi = t.at(-1)!, names = bars[0]?.parts ?? [], b = at === null ? null : bars[at];
  return <figure className="trend bars"><div className="keys">{names.length > 1 && names.map(p => <span key={p.name}><i className="box" style={{ background: p.color }} />{p.name}</span>)}{mean !== undefined && <span><i className="soon" />Durchschnitt {fmt(mean)}</span>}</div>
    <div className="trendgrid wide"><div className="yax" aria-hidden="true">{t.map(v => <span key={v} style={{ top: 100 - v / hi * 100 + '%' }}>{axis(v)}</span>)}</div>
      <div className="barplot" role="group" aria-label={label} onPointerLeave={() => setAt(null)}>{t.map(v => <hr key={v} style={{ bottom: v / hi * 100 + '%' }} />)}{bars.map((x, i) => <button key={x.key} type="button" aria-label={`${x.title}: ${x.parts.map(p => `${p.name} ${fmt(p.v)}`).join(', ')}`} className={i === at ? 'on' : ''} onPointerEnter={() => setAt(i)} onFocus={() => setAt(i)} onBlur={() => setAt(null)} onClick={() => setAt(i)}>{[...x.parts].reverse().map(p => p.v > 0 && <i key={p.name} style={{ height: p.v / hi * 100 + '%', background: p.color }} />)}</button>)}
        {mean !== undefined && <u style={{ bottom: mean / hi * 100 + '%' }} />}
        {b && at !== null && <div className="tip" style={at > bars.length * .55 ? { right: (bars.length - at) / bars.length * 100 + 1 + '%' } : { left: (at + 1) / bars.length * 100 + 1 + '%' }}><b>{b.title}</b>{b.parts.map(p => <span key={p.name}><i style={{ borderColor: p.color }} />{p.name} <strong>{fmt(p.v)}</strong></span>)}{b.parts.length > 1 && <span>Zusammen <strong>{fmt(sum(b))}</strong></span>}</div>}</div>
      <div className="xax" aria-hidden="true">{bars.map((x, i) => x.mark && <span key={x.key} className={i / bars.length > .94 ? 'end' : ''} style={{ left: (i / bars.length > .94 ? 1 : i / bars.length) * 100 + '%' }}>{x.mark}</span>)}</div></div></figure>;
}
