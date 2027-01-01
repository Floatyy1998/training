import { google } from '../lib/google';
import { lazy, Suspense, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { account, failText, toInfo } from '../lib/data';
import { useStore } from '../lib/store';
import { goodStreet, hasStreet } from '../lib/street';
import { at, climbs } from '../lib/geo';
import { km, num, time } from '../lib/format';
import { Profile } from '../components/Profile';
import { Weltmarke } from '../components/Weltmarke';
import { Avatar, Confirm, Fig, Note, Seg, useLoad } from '../components/ui';
const MapView = lazy(() => import('../components/MapView'));
export function RoutePage() {
  const { key = '' } = useParams(), a = useStore(account), nav = useNavigate(), [d, setD] = useState<number | null>(null), [err, setErr] = useState('');
  const r = useLoad(() => account.route(key), [key, a.uid]), times = useLoad(async () => { const x = await account.route(key); return x && a.uid ? account.times(key, x.sport) : []; }, [key, a.uid, a.friends.length]);
  if (!r.v) return <main className="page">{r.busy ? <p className="dim">Lädt</p> : <><h1>Diese Strecke ist nicht verfügbar.</h1><p>Sie wurde gelöscht oder ist privat. <Link to="/strecken">Alle Strecken</Link></p></>}</main>;
  const x = r.v, t = toInfo(x).track, p = d === null ? null : at(t, d), mine = x.uid !== null && x.uid === a.uid, cl = climbs(t), run = (f: () => Promise<unknown>) => f().then(() => r.reload(), e => setErr(failText(e)));
  return <main className="page"><div className="titlerow"><div><h1>{x.name}</h1><p className="dim">{x.uid === null ? x.place : 'von ' + a.who(x.uid).name}</p><Weltmarke k={key} /></div><div className="row"><Link className="btn main big" to={'/fahren?strecke=' + key + '&sport=' + x.sport}>{x.sport === 'bike' ? 'Strecke fahren' : 'Strecke laufen'}</Link><Link className="btn big" to={'/fahren?strecke=' + key + '&sport=' + (x.sport === 'bike' ? 'run' : 'bike')}>{x.sport === 'bike' ? 'Zu Fuß gehen' : 'Mit dem Rad fahren'}</Link></div></div>
    <dl className="figs wide"><Fig k="Länge" v={km(x.len)} u="km" /><Fig k="Bergauf" v={num(x.up)} u="m" /><Fig k="Höchster Punkt" v={num(x.top)} u="m" /><Fig k="Steilste Stelle" v={num(t.g.reduce((m, g) => Math.max(m, g), 0), 1)} u="%" /></dl>
    <div className="split"><div className="rmain"><Suspense fallback={<div className="map tall" />}><MapView track={t} className="tall" onFly={setD} icon={x.sport} pins={p ? [{ id: 'me', ...p, color: '#d5dce8', name: '', me: true }] : []} /></Suspense>
    <Profile track={t} pos={d} className="tall" onScrub={setD} /><p className="dim readout">{p && d !== null ? `Kilometer ${km(d)}: ${num(p.g, 1)} % Steigung auf ${num(p.ele)} m` : 'Fahr mit dem Zeiger über das Profil, um Steigung und Höhe zu sehen.'}</p>
    {goodStreet(key) ? <p><b>Mit Straßenansicht:</b> Tippe beim Training auf der Karte auf „Straße“.</p> : (!google.off || hasStreet(key)) && <p><b>Straßenansicht:</b> Tippe beim Training auf der Karte auf „Straße“. Auf dieser Strecke {key.startsWith('c.') ? 'gibt es nur wenige Fotos' : 'kann es Lücken geben'}, dazwischen siehst du die Karte.</p>}
    </div><div className="cols"><section><h2>Bestzeiten</h2>{times.v?.length ? <ol className="rank">{times.v.map(z => { const w = a.who(z.uid); return <li key={z.id}><Link to={`/sportler/${z.uid}/${z.id}`}><Avatar p={w} /><b>{z.uid === a.uid ? 'Du' : w.name}</b><span>{time(z.dur)}</span></Link></li>; })}</ol> : <p className="dim">{a.user ? 'Von dir und deinen Freunden ist hier noch niemand durchgekommen.' : 'Melde dich an, um Bestzeiten zu sehen.'}</p>}
      {mine && <><h2>Verwalten</h2><Seg label="Wer sieht die Strecke?" value={x.vis} set={vis => run(() => account.updateRoute(x, { vis }))} items={[['private', 'Nur ich'], ['friends', 'Freunde'], ['public', 'Alle']]} /><div className="row"><Confirm ask="Endgültig löschen?" run={() => { account.deleteRoute(x).then(() => nav('/strecken'), e => setErr(failText(e))); }}>Strecke löschen</Confirm></div></>}<Note bad>{err}</Note></section>
      {cl.length > 0 && <aside><h2>Anstiege</h2><table><thead><tr><th>Ab km</th><th>Länge</th><th>Hm</th><th>Schnitt</th></tr></thead><tbody>{cl.map(c => <tr key={c.from}><td>{km(c.from)}</td><td>{km(c.to - c.from)} km</td><td>{num(c.up)}</td><td>{num(c.avg, 1)} %</td></tr>)}</tbody></table></aside>}</div></div></main>;
}
