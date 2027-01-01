import { useMemo, type CSSProperties, type Ref, useEffect, useRef } from 'react';
import { num, pace, time } from '../lib/format';
import type { Track } from '../lib/geo';
import { gradeColor, hrZones, zoneAt, zoneColor } from '../lib/metrics';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { aheadOf, frameOf, pathOf } from '../welt/worldgeo';
import type { Rider } from './welt/World';

/** Was in der 3D-Welt direkt im Bild steht. v in m/s */
export type Hud = { sport: 'bike' | 'run'; w: number | null; target: number | null; v: number; cad?: number | null; hr: number | null; grade: number; gear: number | null; steps?: number; kcal?: number; /** kurzer Zusatz unter der großen Zahl, beim Zuschauen etwa Pause */ note?: string; plan?: { name: string; rest: number; left: number; note: string } | null };
const far = (m: number) => m < 950 ? `${Math.max(10, Math.round(m / 10) * 10)} m` : `${num(m / 1000, 1)} km`;

/** Die Werte selbst: vorn groß Leistung oder Tempo mit Farbstreifen, dahinter die übrigen. Im Bild als Leiste (WorldHud), am Handy fest über dem Bild (fest) in zwei Reihen */
export function Werte({ hud, fest, ref }: { hud: Hud; fest?: boolean; ref?: Ref<HTMLDivElement> }) {
  const set = useStore(session).settings, bike = hud.sport === 'bike', kmh = hud.v * 3.6, top = set.ftp * 1.5, part = Math.max(0, Math.min(1, bike ? (hud.w ?? 0) / top : kmh / 16)), color = bike ? zoneColor(hud.target ?? hud.w ?? 0, set.ftp) : gradeColor(hud.grade);
  const zone = hud.hr !== null && set.hrMax ? zoneAt(hud.hr, set.hrMax) : 0, zcol = zone > 0 ? hrZones(set.hrMax!).find(z => z.n === zone)?.color : undefined;
  const dot = (col?: string) => col ? <i style={{ background: col }} aria-hidden="true" /> : null, n = 2 + ((bike ? hud.cad : hud.steps) !== undefined ? 1 : 0) + (hud.hr !== null ? 1 : 0) + (bike && hud.gear !== null ? 1 : 0) + (hud.kcal !== undefined ? 1 : 0);
  return <div className={fest ? 'wfest' + (n > 4 ? ' eng' : '') : 'whud'} ref={ref} style={{ '--c': color, '--sp': Math.ceil(n / 2) } as CSSProperties}>
      <div className="wmain"><strong>{bike ? hud.w ?? '–' : num(kmh, 1)}</strong><span>{bike ? 'Watt' : 'km/h'}</span>{bike && hud.target !== null && <em>Ziel {hud.target}</em>}{hud.note && <em>{hud.note}</em>}
        <i className="wpow" aria-hidden="true"><u style={{ width: part * 100 + '%' }} />{bike && hud.target !== null && <s style={{ left: Math.min(1, hud.target / top) * 100 + '%' }} />}</i></div>
      {bike ? <div className="wv"><b>{num(kmh, 1)}</b><span>km/h</span></div> : <div className="wv"><b>{pace(hud.v)}</b><span>pro km</span></div>}
      {bike ? hud.cad !== undefined && <div className="wv"><b>{hud.cad === null ? '–' : Math.round(hud.cad)}</b><span>Trittfrequenz</span></div> : hud.steps !== undefined && <div className="wv"><b>{num(hud.steps)}</b><span>Schritte ca.</span></div>}
      {hud.hr !== null && <div className="wv"><b>{dot(zcol)}{hud.hr}</b><span>{zone > 0 ? `Puls, Zone ${zone}` : 'Puls'}</span></div>}
      <div className="wv"><b>{dot(gradeColor(hud.grade))}{num(hud.grade, 1)} %</b><span>Steigung</span></div>
      {bike && hud.gear !== null && <div className="wv"><b>{hud.gear}</b><span>Gang</span></div>}
      {hud.kcal !== undefined && <div className="wv"><b>{num(hud.kcal)}</b><span>kcal</span></div>}
    </div>;
}

/** Werte im Bild, in Karte, Welt und Straße gleich: eine schmale Leiste unten in der Mitte. Vorn groß Leistung oder Tempo mit Farbstreifen, dahinter die übrigen Werte. Oben links Trainingsplan und Abstände, oben rechts (hints) die nächste Kurve und der nächste Anstieg */
export function WorldHud({ hud, track, d, riders, hints = true }: { hud: Hud; track: Track; d: number; riders: Rider[]; /** Kurve und Anstieg ansagen: nur wo man die Straße vor sich sieht, auf der Karte sieht man sie ohnehin */ hints?: boolean }) {
  const path = useMemo(() => pathOf(track, frameOf(track)), [track]), next = useMemo(() => aheadOf(path, d), [path, Math.round(d / 10)]);
  const others = riders.filter(r => !r.me && !r.lead).map(r => ({ ...r, gap: r.d - d })).sort((a, b) => Math.abs(a.gap) - Math.abs(b.gap)).slice(0, 4).sort((a, b) => b.gap - a.gap) /* bei vielen die vier nächsten */, b = hints ? next.bend : null, c = hints ? next.climb : null;
  // Die Leiste wird kleiner, wenn das Bild niedrig ist oder links und rechts die Knöpfe stehen. Reicht auch das nicht, rückt sie über die Knöpfe
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => { const el = box.current, host = el?.parentElement; if (!el || !host) return;
    const fit = () => { const R = host.getBoundingClientRect(), W = R.width, ctl = host.querySelector<HTMLElement>('.viewctl'), nat = Math.max(1, el.offsetWidth), unten = (e: Element) => { const q = e.getBoundingClientRect(); return q.width > 0 && q.bottom > R.bottom - 90 ? q : null; };
      /* frei ist der Streifen zwischen den Knöpfen links und dem Menü oder der Quellenangabe rechts */ const cq = ctl && unten(ctl), l = cq ? cq.right - R.left + 12 : 12; let r = W - 12; for (const e of host.querySelectorAll('.wmenuknopf,.wcredit summary,.maplibregl-ctrl-attrib-button')) { const q = unten(e); if (q) r = Math.min(r, q.left - R.left - 12); }
      /* niedriges Bild: kleiner, aber nie unlesbar */ const hoch = Math.max(.62, Math.min(1.25, R.height / 470)), k = Math.min(hoch, (r - l) / nat);
      if (k >= .62) { const halb = nat * k / 2, x = Math.max(l + halb, Math.min(r - halb, W / 2)); el.style.setProperty('--k', String(k)); el.style.setProperty('--x', x + 'px'); el.style.setProperty('--b', '10px'); }
      else { el.style.setProperty('--k', String(Math.max(.5, Math.min(hoch, (W - 24) / nat)))); el.style.setProperty('--x', W / 2 + 'px'); el.style.setProperty('--b', (cq ? cq.height + 18 : 10) + 'px'); } };
    fit(); const ro = new ResizeObserver(fit); ro.observe(host); ro.observe(el); /* Menü und Knöpfe kommen später dazu */ const uhr = window.setInterval(fit, 1500); return () => { clearInterval(uhr); ro.disconnect(); }; }, []);
  return <>
    <Werte hud={hud} ref={box} />
    {(b || c) && <div className="wnext">
      {b && <p><b>{b.sharp ? `Kehre nach ${b.left ? 'links' : 'rechts'}` : b.left ? 'Linkskurve' : 'Rechtskurve'}</b><span>{b.m < 15 ? 'jetzt' : `in ${far(b.m)}`}</span></p>}
      {c && <p><b>{c.in < 15 ? 'Anstieg' : `Anstieg in ${far(c.in)}`}</b><span>{c.in < 15 ? 'noch ' : ''}{far(c.m)} mit {num(c.pct, 1)} %</span></p>}</div>}
    {(hud.plan || others.length > 0) && <div className="wleft">
      {hud.plan && <div className="wplan"><b>{hud.plan.name}{hud.target !== null && `, ${hud.target} Watt`}</b><strong>{time(hud.plan.rest)}</strong><span>{hud.plan.note} Noch {time(hud.plan.left)} insgesamt.</span></div>}
      {others.length > 0 && <ol className="wgaps">{others.map(o => <li key={o.id} style={{ '--c': o.color } as CSSProperties}><span>{o.name}</span><b>{Math.abs(o.gap) < 3 ? 'neben dir' : `${Math.abs(o.gap) < 50 ? Math.round(Math.abs(o.gap)) + ' m' : far(Math.abs(o.gap))} ${o.gap > 0 ? 'vor dir' : 'hinter dir'}`}</b></li>)}</ol>}</div>}
  </>;
}
