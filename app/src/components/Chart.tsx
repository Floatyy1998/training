import { useMemo, useRef } from 'react';
/** Eine Messreihe über die Zeit, mit gemeinsamem Fadenkreuz */
export function Line({ title, unit, xs, ys, color, fmt, hover, setHover, xfmt, zero = true }: { title: string; unit: string; xs: number[]; ys: number[]; color: string; fmt: (v: number) => string; hover: number | null; setHover: (i: number | null) => void; xfmt: (x: number) => string; zero?: boolean }) {
  const box = useRef<HTMLDivElement>(null);
  const g = useMemo(() => {
    const w = Math.max(1, Math.round(ys.length / 220)), sm = ys.map((_, i) => { const a = ys.slice(Math.max(0, i - w), i + w + 1); return a.reduce((x, y) => x + y, 0) / a.length; });
    const hi = Math.max(...sm, 1e-6), min = Math.min(...sm), lo = zero ? 0 : min - (hi - min) * .15, x1 = xs[xs.length - 1] || 1, y = (v: number) => 98 - (v - lo) / Math.max(1e-6, hi - lo) * 92;
    return { p: sm.map((v, i) => `${(xs[i] / x1 * 100).toFixed(2)},${y(v).toFixed(2)}`).join(' '), hi, lo, y, sm, x1 };
  }, [xs, ys, zero]);
  const move = (e: React.PointerEvent) => { const r = box.current!.getBoundingClientRect(), t = (e.clientX - r.left) / r.width * g.x1; let i = xs.findIndex(x => x >= t); if (i < 0) i = xs.length - 1; setHover(i); };
  return <figure className="chart"><figcaption>{title}<b>{hover != null && ys[hover] !== undefined ? `${fmt(ys[hover])} ${unit}` : `max. ${fmt(Math.max(...ys))} ${unit}`}</b>{hover != null && <span>bei {xfmt(xs[hover] ?? 0)}</span>}</figcaption>
    <div ref={box} className="plot" onPointerMove={move} onPointerDown={move} onPointerLeave={() => setHover(null)}>
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><line x1="0" x2="100" y1="98" y2="98" className="axis" /><polyline points={g.p} stroke={color} /></svg>
      {hover != null && xs[hover] !== undefined && <><i className="cross" style={{ left: xs[hover] / g.x1 * 100 + '%' }} /><i className="pt" style={{ left: xs[hover] / g.x1 * 100 + '%', top: g.y(g.sm[hover]) + '%', background: color }} /></>}
    </div></figure>;
}
export function Bars({ items, fmt, label }: { items: { k: string; v: number; now?: boolean }[]; fmt: (v: number) => string; label: string }) {
  const hi = Math.max(...items.map(i => i.v), 1e-6);
  return <div className="bars" role="img" aria-label={`${label}: ${items.map(i => `${i.k} ${fmt(i.v)}`).join(', ')}`}>
    {items.map((i, n) => <div key={n} className={i.now ? 'now' : ''} title={`${i.k}: ${fmt(i.v)}`}><span>{(i.now || i.v === hi) && i.v > 0 ? fmt(i.v) : ''}</span><i style={{ height: Math.max(i.v > 0 ? 3 : 1, i.v / hi * 100) + '%' }} /><em>{i.k}</em></div>)}
  </div>;
}
