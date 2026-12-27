import { useRef, useState } from 'react';
export type Series = { name: string; color: string; pts: [number, number][]; /** Punkte statt Linie */ dots?: boolean; dash?: boolean; thin?: boolean };
export type Hit = { x: number; title: string; rows: { name: string; color?: string; v: string }[] };
/** Glatte Achsenwerte zwischen lo und hi */
export function ticks(lo: number, hi: number, n = 5) { const raw = Math.max(1e-6, hi - lo) / n, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map(k => k * p).find(s => s >= raw * .999)!, a = Math.floor(lo / step) * step; return Array.from({ length: Math.ceil((hi - a) / step - 1e-9) + 1 }, (_, i) => +(a + i * step).toFixed(6)); }
/** Linien und Punkte auf einer gemeinsamen Achse, mit Fadenkreuz und Werten zum Antippen */
export function Plot({ series, x, marks, hits, label, zero, fmt = String, tall }: { series: Series[]; x: [number, number]; marks: [number, string][]; hits: Hit[]; label: string; zero?: boolean; fmt?: (v: number) => string; tall?: boolean }) {
  const box = useRef<HTMLDivElement>(null), [at, setAt] = useState<Hit | null>(null), ys = series.flatMap(s => s.pts.map(p => p[1])), lo = zero ? 0 : Math.min(...ys), hi = Math.max(...ys), pad = zero ? 0 : (hi - lo) * .08 || 5, t = ticks(Math.max(0, lo - pad), hi + pad), y0 = t[0], y1 = t.at(-1)!;
  const px = (v: number) => (v - x[0]) / (x[1] - x[0] || 1) * 100, py = (v: number) => 100 - (v - y0) / (y1 - y0 || 1) * 100, lines = series.filter(s => !s.dots);
  const move = (e: React.PointerEvent) => { if (!hits.length) return; const r = box.current!.getBoundingClientRect(), v = (e.clientX - r.left) / r.width * 100; setAt(hits.reduce((a, b) => Math.abs(px(b.x) - v) < Math.abs(px(a.x) - v) ? b : a)); };
  return <figure className="trend">{series.length > 1 && <div className="keys">{series.map(s => <span key={s.name}><i className={s.dots ? 'dot' : ''} style={s.dots ? { background: s.color } : { borderColor: s.color, borderTopStyle: s.dash ? 'dashed' : 'solid' }} />{s.name}</span>)}</div>}
    <div className={'trendgrid wide' + (tall ? ' tall' : '')}><div className="yax" aria-hidden="true">{t.map(v => <span key={v} style={{ top: py(v) + '%' }}>{fmt(v)}</span>)}</div>
      <div ref={box} className="trendplot" role="img" aria-label={label} onPointerMove={move} onPointerDown={move} onPointerLeave={() => setAt(null)}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{t.map(v => <line key={v} x1="0" x2="100" y1={py(v)} y2={py(v)} />)}{lines.map(s => <polyline key={s.name} points={s.pts.map(p => `${px(p[0]).toFixed(2)},${py(p[1]).toFixed(2)}`).join(' ')} stroke={s.color} className={(s.dash ? 'dash ' : '') + (s.thin ? '' : 'thick')} />)}</svg>
        {series.filter(s => s.dots).flatMap(s => s.pts.map((p, i) => <i key={s.name + i} className="dotp" style={{ left: px(p[0]) + '%', top: py(p[1]) + '%', background: s.color }} />))}
        {at && <><i className="cross" style={{ left: px(at.x) + '%' }} /><div className="tip" style={px(at.x) > 55 ? { right: 100 - px(at.x) + 2 + '%' } : { left: px(at.x) + 2 + '%' }}><b>{at.title}</b>{at.rows.map(r => <span key={r.name}>{r.color && <i style={{ borderColor: r.color }} />}{r.name} <strong>{r.v}</strong></span>)}</div></>}
      </div><div className="xax" aria-hidden="true">{marks.map(([v, n]) => <span key={n + v} className={px(v) > 94 ? 'end' : px(v) < 2 ? '' : 'mid'} style={{ left: px(v) + '%' }}>{n}</span>)}</div></div></figure>;
}
