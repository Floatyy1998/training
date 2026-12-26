import { Link } from 'react-router-dom';
import { time } from '../lib/format';
import { hrZones, zoneAt, zoneTimes } from '../lib/metrics';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { Fig } from './ui';

/** Durchschnitt und Höchstwert eines Trainings, für beide Zusammenfassungen */
export const PulseFigs = ({ avg, max }: { avg: number; max: number }) => avg > 0 ? <><Fig k="Puls im Schnitt" v={avg} u="Schläge/min" /><Fig k="Höchster Puls" v={max} u="Schläge/min" /></> : null;

/** In welcher Herzfrequenzzone man gerade ist. Ohne Puls oder ohne maximale Herzfrequenz erscheint nichts */
export function ZoneNow({ hr }: { hr: number | null }) {
  const max = useStore(session).settings.hrMax; if (hr === null || max === null) return null;
  const n = zoneAt(hr, max), all = hrZones(max);
  return <div className="hz"><span>{n ? `Zone ${n}` : 'Unter Zone 1'}</span><div aria-hidden="true">{all.map(z => <i key={z.n} style={z.n === n ? { background: z.color } : undefined} />)}</div></div>;
}

/** Wie lange ein Training in jeder Zone war */
export function ZoneTimes({ t, hr, dur }: { t: number[]; hr: number[]; dur: number }) {
  const max = useStore(session).settings.hrMax;
  if (max === null) return <section><h2>Herzfrequenzzonen</h2><p>Trag in den <Link to="/einstellungen">Einstellungen</Link> deine maximale Herzfrequenz ein, dann siehst du hier deine Zeit in jeder Zone.</p></section>;
  const s = zoneTimes(t, hr, dur, max), sum = s.reduce((a, b) => a + b, 0); if (!sum) return null;
  const rows = [...(s[0] >= .5 ? [{ n: 0, name: 'Unter Zone 1', color: 'var(--dunst)', range: `unter ${hrZones(max)[0].lo}` }] : []), ...hrZones(max).map(z => ({ n: z.n, name: `Zone ${z.n}`, color: z.color, range: `${z.lo} bis ${z.hi}` }))];
  return <section><h2>Herzfrequenzzonen</h2><p className="dim">So lange warst du in jeder Zone. Nur du siehst das.</p>
    <ul className="ztimes">{rows.map(z => <li key={z.n}><b>{z.name}</b><small>{z.range}</small><div aria-hidden="true"><i style={{ background: z.color, width: s[z.n] / sum * 100 + '%' }} /></div><strong>{time(Math.round(s[z.n]))}</strong><small>{Math.round(s[z.n] / sum * 100)} %</small></li>)}</ul></section>;
}
