import { useId, useMemo, useRef } from 'react';
import { interp, length, type Track } from '../lib/geo';
import { gradeColor } from '../lib/metrics';

export type Runner = { d: number; color: string; name: string };
/** Höhenprofil in Steigungsfarben, das Leitmotiv der App */
export function Profile({ track, pos, others = [], onScrub, className = '', from = 0, to, minSpan = 60 }: { track: Track; pos?: number | null; others?: Runner[]; onScrub?: (d: number | null) => void; className?: string; from?: number; to?: number; minSpan?: number }) {
  const box = useRef<HTMLDivElement>(null), clip = useId(), end = to ?? length(track), span = Math.max(1, end - from);
  const { runs, line, y } = useMemo(() => {
    const n = 360, xs = Array.from({ length: n + 1 }, (_, i) => from + span * i / n), es = xs.map(x => interp(track.d, track.ele, x));
    const lo = Math.min(...es), hi = Math.max(...es), h = Math.max(minSpan, hi - lo), y = (e: number) => 96 - (e - lo) / h * 84;
    const win = Math.max(40, span / 110), total = length(track);
    // Übersicht: Farbe aus dem Mittel über ein sichtbares Stück, sonst wird das Profil zum Strichcode
    const cols = xs.map(x => { const a = Math.max(0, x - win), b = Math.min(total, x + win); return gradeColor((interp(track.d, track.ele, b) - interp(track.d, track.ele, a)) / (b - a) * 100); }), runs: { c: string; p: string }[] = [];
    for (let i = 0; i < n;) {
      let j = i + 1; while (j < n && cols[j] === cols[i]) j++;
      const top = Array.from({ length: j - i + 1 }, (_, k) => `${(i + k) / n * 100},${y(es[i + k]).toFixed(2)}`);
      runs.push({ c: cols[i], p: `${i / n * 100},100 ${top.join(' ')} ${j / n * 100 + (j < n ? .06 : 0)},100` }); i = j;
    }
    return { runs, line: xs.map((_, i) => `${i / n * 100},${y(es[i]).toFixed(2)}`).join(' '), y };
  }, [track, from, span, minSpan]);
  const x = (d: number) => (d - from) / span * 100, inside = (d: number) => d >= from && d <= end;
  const scrub = (e: React.PointerEvent) => { const r = box.current!.getBoundingClientRect(); onScrub?.(from + Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * span); };
  const dot = (d: number) => ({ left: x(d) + '%', top: y(interp(track.d, track.ele, d)) + '%' });
  return <div ref={box} className={'profile ' + className} onPointerMove={onScrub && scrub} onPointerDown={onScrub && scrub} onPointerLeave={onScrub && (() => onScrub(null))}>
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      {pos != null && <defs><clipPath id={clip}><rect x="0" y="0" width={Math.max(0, x(pos))} height="100" /></clipPath></defs>}
      {pos != null && <polygon points={`0,100 ${line} 100,100`} className="base" />}
      <g opacity={pos != null ? .5 : 1}>{runs.map((r, i) => <polygon key={i} points={r.p} fill={r.c} />)}</g>
      {pos != null && <g clipPath={`url(#${clip})`}>{runs.map((r, i) => <polygon key={i} points={r.p} fill={r.c} />)}</g>}
      <polyline points={line} className="ridge" />
    </svg>
    {others.filter(o => inside(o.d)).map((o, i) => <span key={i} className="rdot" style={{ ...dot(o.d), background: o.color }} title={o.name}><em>{o.name}</em></span>)}
    {pos != null && inside(pos) && <span className="rdot meDot" style={dot(pos)} />}
  </div>;
}
