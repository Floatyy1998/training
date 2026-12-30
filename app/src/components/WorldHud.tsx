import { useMemo, type CSSProperties, useEffect, useRef } from 'react';
import { num, pace, time } from '../lib/format';
import type { Track } from '../lib/geo';
import { gradeColor, hrZones, zoneAt, zoneColor } from '../lib/metrics';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { aheadOf, frameOf, pathOf } from '../lib/worldgeo';
import type { Rider } from './World';

/** Was in der 3D-Welt direkt im Bild steht. v in m/s */
export type Hud = { sport: 'bike' | 'run'; w: number | null; target: number | null; v: number; cad: number | null; hr: number | null; grade: number; gear: number | null; steps: number; plan?: { name: string; rest: number; left: number; note: string } | null };
const far = (m: number) => m < 950 ? `${Math.max(10, Math.round(m / 10) * 10)} m` : `${num(m / 1000, 1)} km`;

/** Werte im Bild: Leistung oder Tempo als Ring, Puls und Trittfrequenz daneben, dazu die nächste Kurve, der nächste Anstieg und die Abstände zu den anderen */
export function WorldHud({ hud, track, d, riders }: { hud: Hud; track: Track; d: number; riders: Rider[] }) {
  const set = useStore(session).settings, path = useMemo(() => pathOf(track, frameOf(track)), [track]), next = useMemo(() => aheadOf(path, d), [path, Math.round(d / 10)]);
  const bike = hud.sport === 'bike', kmh = hud.v * 3.6, part = Math.max(0, Math.min(1, bike ? (hud.w ?? 0) / (set.ftp * 1.5) : kmh / 16)), color = bike ? zoneColor(hud.target ?? hud.w ?? 0, set.ftp) : gradeColor(hud.grade), C = 2 * Math.PI * 54 * .75;
  const zone = hud.hr !== null && set.hrMax ? zoneAt(hud.hr, set.hrMax) : 0, zones = set.hrMax ? hrZones(set.hrMax) : [];
  const others = riders.filter(r => !r.me && !r.lead).map(r => ({ ...r, gap: r.d - d })).sort((a, b) => Math.abs(a.gap) - Math.abs(b.gap)).slice(0, 4).sort((a, b) => b.gap - a.gap) /* bei vielen die vier nächsten */, b = next.bend, c = next.climb;
  // In niedrigen Bildern werden die Werte kleiner, damit die Figur darüber frei bleibt
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => { const el = box.current, host = el?.parentElement; if (!el || !host) return; const fit = () => el.style.setProperty('--k', String(Math.max(.6, Math.min(1, host.clientHeight / 640)))); fit(); const ro = new ResizeObserver(fit); ro.observe(host); return () => ro.disconnect(); }, []);
  return <>
    <div className="whud" ref={box}>
      {hud.hr !== null && <div className="wtile"><b>{hud.hr}</b><span>Puls</span>{zone > 0 && <><i className="wzone" aria-hidden="true">{zones.map(z => <u key={z.n} style={z.n === zone ? { background: z.color, opacity: 1 } : undefined} />)}</i><small>Zone {zone}</small></>}</div>}
      <div className="wring" style={{ '--c': color } as CSSProperties}><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="54" strokeDasharray={`${C} 400`} /><circle cx="60" cy="60" r="54" className="on" strokeDasharray={`${C * part} 400`} />{bike && hud.target !== null && <circle cx="60" cy="60" r="54" className="aim" strokeDasharray={`2.5 400`} strokeDashoffset={-C * Math.min(1, hud.target / (set.ftp * 1.5))} />}</svg>
        <small>{bike ? `${num(kmh, 1)} km/h` : `${pace(hud.v)} pro km`}</small><strong>{bike ? hud.w ?? '–' : num(kmh, 1)}</strong><span>{bike ? 'Watt' : 'km/h'}</span>{bike && hud.target !== null && <em>Ziel {hud.target}</em>}</div>
      <div className="wtile">{bike ? <><b>{hud.cad === null ? '–' : Math.round(hud.cad)}</b><span>Tritte pro Minute</span>{hud.gear !== null && <small>Gang {hud.gear}</small>}</> : <><b>{num(hud.steps)}</b><span>Schritte ca.</span></>}</div>
    </div>
    <div className="wnext"><p className="wgrade"><i style={{ background: gradeColor(hud.grade) }} aria-hidden="true" /><b>{num(hud.grade, 1)} %</b><span>{hud.grade > 1 ? 'bergauf' : hud.grade < -1 ? 'bergab' : 'flach'}</span></p>
      {b && <p><b>{b.sharp ? `Kehre nach ${b.left ? 'links' : 'rechts'}` : b.left ? 'Linkskurve' : 'Rechtskurve'}</b><span>{b.m < 15 ? 'jetzt' : `in ${far(b.m)}`}</span></p>}
      {c && <p><b>{c.in < 15 ? 'Anstieg' : `Anstieg in ${far(c.in)}`}</b><span>{c.in < 15 ? 'noch ' : ''}{far(c.m)} mit {num(c.pct, 1)} %</span></p>}</div>
    {(hud.plan || others.length > 0) && <div className="wleft">
      {hud.plan && <div className="wplan"><b>{hud.plan.name}{hud.target !== null && `, ${hud.target} Watt`}</b><strong>{time(hud.plan.rest)}</strong><span>{hud.plan.note} Noch {time(hud.plan.left)} insgesamt.</span></div>}
      {others.length > 0 && <ol className="wgaps">{others.map(o => <li key={o.id} style={{ '--c': o.color } as CSSProperties}><span>{o.name}</span><b>{Math.abs(o.gap) < 3 ? 'neben dir' : `${Math.abs(o.gap) < 50 ? Math.round(Math.abs(o.gap)) + ' m' : far(Math.abs(o.gap))} ${o.gap > 0 ? 'vor dir' : 'hinter dir'}`}</b></li>)}</ol>}</div>}
  </>;
}
