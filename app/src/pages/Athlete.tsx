import { Link, useParams } from 'react-router-dom';
import { account } from '../lib/data';
import { hrZones } from '../lib/metrics';
import { session } from '../lib/session';
import { useStore } from '../lib/store';
import { hours, km, num, time } from '../lib/format';
import { ActivityCard } from '../components/ActivityCard';
import { Credits } from '../components/Aerial';
import { Avatar, Fig, Note, useLoad } from '../components/ui';
import { Relation } from './Friends';
const PEAKS: [string, number][] = [['Brocken', 1141], ['Feldberg', 1493], ['Zugspitze', 2962], ['Großglockner', 3798], ['Mont Blanc', 4806], ['Kilimandscharo', 5895], ['Aconcagua', 6961], ['Mount Everest', 8849]];
export function Athlete() {
  const { uid = '' } = useParams(), a = useStore(account), hrMax = useStore(session).settings.hrMax, mine = uid === a.uid, rel = a.relation(uid), can = mine || !!rel?.ok;
  const p = useLoad(() => account.person(uid), [uid]), acts = useLoad(() => can ? account.activities(uid, 500) : Promise.resolve([]), [uid, can]);
  const who = mine ? a.profile : p.v; if (!who) return <main className="page">{p.busy ? <p className="dim">Lädt</p> : <h1>Dieses Profil gibt es nicht.</h1>}</main>;
  const l = acts.v ?? [], up = l.reduce((s, x) => s + x.up, 0), next = PEAKS.find(k => k[1] > up);
  const best = (s: string) => l.filter(x => x.best?.[s]).sort((x, y) => y.best[s] - x.best[s])[0];
  const curve = ([['5', '5 Sekunden'], ['60', '1 Minute'], ['300', '5 Minuten'], ['1200', '20 Minuten']] as const).map(([k, n]) => ({ k, n, a: best(k) })).filter(x => x.a), top = Math.max(...curve.map(c => c.a.best[c.k]), 1);
  return <main className="page"><header className="athlete"><Avatar p={who} big /><div><h1>{who.name}</h1><p className="dim">@{who.handle}</p>{who.bio && <p>{who.bio}</p>}</div>{mine ? <Link to="/einstellungen" className="btn">Einstellungen</Link> : <Relation p={who} />}</header>
    {!can ? <Note>Trainings siehst du, sobald ihr befreundet seid.</Note> : <>
      <dl className="figs wide"><Fig k="Trainings" v={l.length} /><Fig k="Zeit" v={hours(l.reduce((s, x) => s + x.dur, 0))} /><Fig k="Strecke" v={km(l.reduce((s, x) => s + x.dist, 0), 0)} u="km" /><Fig k="Bergauf" v={num(up)} u="m" /></dl>
      {mine && hrMax !== null && <section><h2>Herzfrequenzzonen</h2><p className="dim">Berechnet aus deiner maximalen Herzfrequenz von {hrMax} Schlägen pro Minute. Das sind Richtwerte, nur du siehst sie.</p>
        <ol className="hrzones">{hrZones(hrMax).map(z => <li key={z.n}><i style={{ background: z.color }} /><h3>Zone {z.n}</h3><p><b>{z.lo} bis {z.hi}</b> <small>{z.pct[0]} bis {z.pct[1]} %</small></p><p className="dim">{z.use}</p></li>)}</ol></section>}
      <section><h2>Gipfelsammlung</h2><p className="dim">{next ? `Nächster Gipfel: ${next[0]}, noch ${num(next[1] - up)} Höhenmeter. Alle Anstiege zählen zusammen.` : `${num(up / 8849, 1)} Mal auf den Mount Everest geklettert.`}</p>
        <ul className="peaks">{PEAKS.map(([n, h]) => <li key={n} className={up >= h ? 'got' : ''}><svg viewBox="0 0 60 60" aria-hidden="true"><defs><clipPath id={'pk' + h}><rect x="0" width="60" y={58 - (12 + h / 200) * Math.min(1, up / h)} height="60" /></clipPath></defs><path d={`M2 58 L${30 - h / 900} ${60 - 14 - h / 200} L58 58Z`} className="bg" /><path d={`M2 58 L${30 - h / 900} ${60 - 14 - h / 200} L58 58Z`} className="fg" clipPath={`url(#pk${h})`} /></svg><b>{n}</b><span>{num(h)} m</span></li>)}</ul></section>
      <div className="cols"><section className="feed"><h2>Trainings</h2>{l.slice(0, 40).map(x => <ActivityCard key={x.id} a={x} hideWho />)}{acts.v && !l.length && <div className="empty"><p>{mine ? 'Hier landen deine Trainings.' : 'Noch keine Trainings.'}</p>{mine && <Link to="/fahren" className="btn main">Losfahren</Link>}</div>}<Note bad>{acts.e?.message}</Note></section>
        {curve.length > 0 && <aside><section><h2>Beste Leistung</h2><ul className="curve">{curve.map(c => <li key={c.k}><Link to={`/sportler/${uid}/${c.a.id}`}><span>{c.n}</span><i style={{ width: c.a.best[c.k] / top * 100 + '%' }} /><b>{c.a.best[c.k]} W</b></Link></li>)}</ul>
          {mine && best('1200') && <p className="dim">Deine besten 20 Minuten sprechen für eine FTP von etwa {Math.round(best('1200').best['1200'] * .95)} Watt.</p>}</section>
          {l.length > 0 && <section><h2>Längstes Training</h2><p>{(() => { const x = l.reduce((m, y) => y.dur > m.dur ? y : m); return <Link to={`/sportler/${uid}/${x.id}`}>{x.name}, {time(x.dur)}</Link>; })()}</p></section>}</aside>}</div><Credits /></>}
  </main>;
}
