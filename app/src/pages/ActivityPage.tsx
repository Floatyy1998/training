import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { account, failText, toInfo, type Comment } from '../lib/data';
import { Load } from '../components/Load';
import { PulseFigs, ZoneTimes } from '../components/HrZones';
import { useStore } from '../lib/store';
import { at, interp } from '../lib/geo';
import { km, num, pace, time, when } from '../lib/format';
import { tcx } from '../lib/tcx';
import { Line } from '../components/Chart';
import { Profile } from '../components/Profile';
import { Kudos } from '../components/ActivityCard';
import { Distance, Health, Kcal } from '../components/Health';
import { Talk } from '../components/Talk';
import { Avatar, Confirm, Fig, Note, Sketch, useLoad } from '../components/ui';
const MapView = lazy(() => import('../components/MapView'));
export function ActivityPage() {
  const { uid = '', id = '' } = useParams(), acc = useStore(account), nav = useNavigate(), rel = acc.relation(uid)?.ok;
  const d = useLoad(async () => { const x = await account.activity(uid, id); if (!x) return null; const r = x.a.route ? await account.route(x.a.route.key).catch(() => null) : null; return { ...x, track: r ? toInfo(r).track : null }; }, [uid, id, rel]);
  const [hover, setHover] = useState<number | null>(null), [cs, setCs] = useState<Comment[]>([]), [text, setText] = useState(''), [err, setErr] = useState(''), loaded = !!d.v;
  useEffect(() => loaded ? account.comments({ uid, id }, setCs) : undefined, [loaded, uid, id]);
  // Aus der Benachrichtigung oder der Sprechblase direkt zu den Kommentaren
  const { hash, key } = useLocation(), talk = useRef<HTMLElement>(null);
  useEffect(() => { if (!loaded || hash !== '#kommentare') return; const t = setTimeout(() => talk.current?.scrollIntoView({ block: 'center' }), 60); return () => clearTimeout(t); }, [loaded, hash, key]);
  const splits = useMemo(() => { const s = d.v?.series, a = d.v?.a; if (!s || !a) return []; const n = Math.floor(a.dist / 1000); return Array.from({ length: Math.min(n, 200) }, (_, i) => { const t0 = interp(s.d, s.t, i * 1000), t1 = interp(s.d, s.t, (i + 1) * 1000), ix = s.t.map((t, k) => t >= t0 && t < t1 ? k : -1).filter(k => k >= 0), m = (v: number[]) => ix.length ? ix.reduce((q, k) => q + v[k], 0) / ix.length : 0; return { n: i + 1, t: t1 - t0, w: m(s.w), g: m(s.g) }; }); }, [d.v]);
  if (!d.v) return <main className="page">{d.busy ? <p className="dim">Lädt</p> : <><h1>Dieses Training ist nicht verfügbar.</h1><p>Es wurde gelöscht oder ist privat.</p></>}</main>;
  const { a, series: s, hr, track } = d.v, p = acc.who(uid), mine = uid === acc.uid, bike = a.sport === 'bike', pos = s && hover != null ? s.d[hover] : null, spot = track && pos != null ? at(track, pos) : null;
  const run = (f: () => Promise<unknown>) => f().catch(e => setErr(failText(e)));
  const download = () => { const url = URL.createObjectURL(new Blob([tcx(a, s!, hr?.hr ?? null, track)], { type: 'application/vnd.garmin.tcx+xml' })), l = document.createElement('a'); l.href = url; l.download = `${a.name.replace(/[^\wäöüß -]/gi, '')}.tcx`; l.click(); setTimeout(() => URL.revokeObjectURL(url), 5000); };
  const cp = { xs: s?.t ?? [], hover, setHover, xfmt: time };
  const parts = a.parts?.length ? a.parts : [{ von: a.start, bis: a.start + a.dur * 1000, m: a.dist }];
  return <main className="page"><header className="athlete"><Link to={'/sportler/' + uid}><Avatar p={p} big /></Link><div><h1>{a.name}</h1><p className="dim">{p.name}, {when(a.start)}{a.workoutName && a.workoutName !== a.name ? `, Training „${a.workoutName}“` : ''}</p></div><Kudos a={a} /></header>
    <dl className="figs wide"><Fig k="Strecke" v={km(a.dist, 2)} u="km" /><Fig k="Zeit" v={time(a.dur)} /><Fig k="Bergauf" v={num(a.up)} u="m" />{bike ? <><Fig k="Leistung" v={a.avgW} u="W" /><Fig k="Gewichtet" v={a.np} u="W" /><Fig k="Tempo" v={num(a.avgV * 3.6, 1)} u="km/h" /><Load v={a.tss} /></> : <><Fig k="Pro Kilometer" v={pace(a.avgV)} /><Fig k="Schritte ca." v={num(a.steps)} /></>}<Fig k="Energie" v={num(a.kcal)} u="kcal" />{hr && <PulseFigs avg={hr.avg} max={hr.max} />}</dl>
    <div className="split"><div className="rmain">{track ? <><Suspense fallback={<div className="map" />}><MapView track={track} pins={spot ? [{ id: 'me', ...spot, color: p.color, name: p.name, me: true }] : []} /></Suspense><Profile track={track} pos={pos} className="tall" onScrub={x => setHover(x === null || !s ? null : Math.max(0, s.d.findIndex(v => v >= x)))} /></> : a.route && <Sketch poly={a.route.poly} />}
    {s && s.t.length > 1 && <div className="charts">{bike && <Line title="Leistung" avg={a.avgW} unit="W" ys={s.w} color="#d5dce8" fmt={v => num(v)} {...cp} />}<Line title="Tempo" avg={a.avgV * 3.6} unit="km/h" ys={s.v.map(v => v * 3.6)} color="#8296b5" fmt={v => num(v, 1)} {...cp} />{bike && <Line title="Trittfrequenz" avg={a.avgCad} unit="U/min" ys={s.c} color="#a9a1c0" fmt={v => num(v)} {...cp} />}{hr && <Line title="Puls" avg={hr.avg} unit="Schläge/min" ys={hr.hr} color="#d06a58" fmt={v => num(v)} zero={false} {...cp} />}</div>}
    {mine && s && hr && <ZoneTimes t={s.t} hr={hr.hr} dur={a.dur} />}
    {mine && a.kcal > 0 && <Kcal key={'k' + id} id={id} kcal={a.kcal} dur={a.dur} start={a.start} />}
    {mine && !bike && a.steps > 0 && <Health key={id} id={id} steps={a.steps} parts={parts} />}
    {mine && !bike && a.dist >= 10 && <Distance key={'d' + id} id={id} dist={a.dist} parts={parts} />}
    </div><div className="cols"><section id="kommentare" ref={talk}><h2>Kommentare</h2><Talk a={a} list={cs} run={run} />
      <form className="search" onSubmit={e => { e.preventDefault(); const t = text.trim(); if (t) { setText(''); run(() => acc.comment(a, t)); } }}><label>Dein Kommentar<input value={text} maxLength={500} onChange={e => setText(e.target.value)} /></label><button className="btn main big">Senden</button></form><Note bad>{err}</Note>
      <div className="row">{s && <button className="btn" onClick={download}>Als TCX laden (Strava, Garmin)</button>}{mine && <><button className="btn quiet" onClick={() => run(() => acc.setVis(a, a.vis === 'private' ? 'friends' : 'private').then(d.reload))}>{a.vis === 'private' ? 'Für Freunde freigeben' : 'Vor Freunden verbergen'}</button><Confirm ask="Endgültig löschen?" run={() => run(() => acc.deleteActivity(a).then(() => nav('/')))}>Löschen</Confirm></>}</div></section>
      {splits.length > 0 && <aside><h2>Kilometer</h2><table><thead><tr><th>km</th><th>Zeit</th><th>Steigung</th>{bike && <th>Watt</th>}</tr></thead><tbody>{splits.map(x => <tr key={x.n}><td>{x.n}</td><td>{time(x.t)}</td><td>{num(x.g, 1)} %</td>{bike && <td>{num(x.w)}</td>}</tr>)}</tbody></table></aside>}</div></div>
  </main>;
}
