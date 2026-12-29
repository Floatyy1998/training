import { useState, type CSSProperties } from 'react';
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom';
import { account, failText } from '../lib/data';
import { time } from '../lib/format';
import { CATS, toWorkout, unitByRef, unitsOf, type Cat } from '../lib/library';
import { avg, hrZones, normalized, tss } from '../lib/metrics';
import { session, type Sport } from '../lib/session';
import { useStore } from '../lib/store';
import { parse, perSecond, planSteps, totalTime, type Workout } from '../lib/workouts';
import { Load } from '../components/Load';
import { Intensity } from '../components/Intensity';
import { Num } from '../components/Num';
import { Plan } from '../components/Plan';
import { Structure } from '../components/Structure';
import { Fig, Icon, Note } from '../components/ui';

/** Training übernehmen und zu den Geräten. Läuft noch eins oder ist das letzte nicht gespeichert, kommt das zuerst */
export function Start({ w, sport = 'bike', off }: { w: () => Workout; sport?: Sport; off?: boolean }) {
  const s = useStore(session), nav = useNavigate(), busy = s.status !== 'idle' ? 'Beende zuerst dein laufendes Training' : s.held ? 'Setz zuerst dein unterbrochenes Training fort oder beende es' : s.result && !s.result.demo ? 'Speichere oder verwirf zuerst dein letztes Training' : null;
  return <div className="row"><button className="btn main big" disabled={off || !!busy} onClick={() => { if (s.result) s.clearResult(); s.choose(w(), sport); nav('/fahren'); }}>{sport === 'bike' ? 'Training fahren' : 'Training laufen'}</button>{busy && <Link to="/fahren">{busy}</Link>}</div>;
}
const Back = ({ to, children }: { to: string; children: string }) => <Link to={to} className="back">{children}</Link>;

const steps = CATS.filter(c => c.pct), more = (id: string) => CATS.find(c => c.id === id)!;
/** Übersicht: fünf Stufen nach Belastung, darunter alles, was nicht danach sortiert ist */
export function Workouts() {
  const max = useStore(session).settings.hrMax ?? 190, tile = (to: string, name: string, line: string, art: React.ReactNode) => <Link to={'/trainings/' + to} className="kind">{art}<h2>{name}</h2><p>{line}</p></Link>;
  return <main className="page trainings">
    <div className="climb"><h1>Trainings</h1><nav className="stairs" aria-label="Kategorien nach Belastung">{steps.map((c, i) => <Link key={c.id} to={'/trainings/' + c.id} style={{ '--c': c.color, '--n': i } as CSSProperties}><h2>{c.name}</h2><p>{c.line}</p></Link>)}</nav></div>
    <nav className="kinds" aria-label="Weitere Kategorien">
      {tile('zonen', 'Zonentraining', 'Dein Puls regelt mit, auf Rad und Laufband', <span className="zbars" aria-hidden="true">{hrZones(max).map(z => <i key={z.n} style={{ background: z.color }} />)}</span>)}
      {tile('kurz', more('kurz').name, more('kurz').line, <Icon n="clock" />)}
      {tile('tests', more('tests').name, more('tests').line, <Icon n="gauge" />)}
      {tile('eigenes', 'Eigenes Training erstellen', 'Bau dir deinen Plan aus einzelnen Blöcken', <Icon n="plus" />)}
    </nav></main>;
}
function Ftp({ cat }: { cat: Cat }) {
  const ftp = useStore(session).settings.ftp, [err, setErr] = useState('');
  return <div className="ftp"><Num label="Deine FTP" unit="W" v={ftp} lo={50} hi={600} set={v => account.saveSettings({ ftp: v }).catch(e => setErr(failText(e)))} />{cat.id !== 'tests' && <Link to="/trainings/tests">FTP messen</Link>}<Note bad>{err}</Note></div>;
}
/** Alle Einheiten einer Kategorie. Die Pläne haben denselben Maßstab: Ein doppelt so langer Balken dauert doppelt so lang */
export function Category() {
  const { cat = '' } = useParams(), ftp = useStore(session).settings.ftp, c = CATS.find(x => x.id === cat); if (!c) return <Navigate to="/trainings" replace />;
  const l = unitsOf(c.id).map(u => { const s = planSteps(u.plan, ftp); return { u, s, t: totalTime(s) }; }), most = Math.max(...l.map(x => x.t)), hi = Math.min(ftp * 1.6, Math.max(...l.flatMap(x => x.s.map(z => z.w))) * 1.05);
  return <main className="page"><div><Back to="/trainings">Alle Kategorien</Back><div className="titlerow cathead"><div><h1>{c.name}</h1><p>{c.text}</p>{c.pct && <p className="dim">{c.pct[0]} bis {c.pct[1]} % deiner FTP, bei dir {Math.round(ftp * c.pct[0] / 100)} bis {Math.round(ftp * c.pct[1] / 100)} Watt.</p>}</div><Ftp cat={c} /></div></div>
    <ul className="units">{l.map(({ u, s, t }) => <li key={u.id}><Link to={`/trainings/${c.id}/${u.id}`}><div><h2>{u.name}</h2><p>{u.text}</p></div><div className="scale"><div style={{ width: t / most * 100 + '%' }}><Plan steps={s} ftp={ftp} hi={hi} line={false} /></div></div><strong>{u.plan.includes('@') && <small>bis </small>}{Math.round(t / 60)}<small> Min.</small></strong></Link></li>)}</ul></main>;
}
/** Eine Einheit mit Ablauf in den eigenen Watt. Der Regler steht jedes Mal zuerst auf 100 % */
export function UnitPage() {
  const { cat = '', id = '' } = useParams(), ftp = useStore(session).settings.ftp, [scale, setScale] = useState(100), u = unitByRef(cat + '/' + id), c = CATS.find(x => x.id === cat); if (!u) return <Navigate to={c ? '/trainings/' + cat : '/trainings'} replace />;
  const s = planSteps(u.plan, ftp, scale), t = totalTime(s), sec = perSecond(s), open = u.plan.includes('@');
  return <main className="page unit"><div>{c ? <Back to={'/trainings/' + c.id}>{c.name}</Back> : <Back to="/plan">Trainingsplan</Back>}<h1>{u.name}</h1><p>{u.text}</p></div>
    <div className="split"><div className="rmain"><div className="bigplan"><Plan steps={s} ftp={ftp} /></div>
    <Intensity v={scale} set={setScale} free={s.some(z => z.free)} />
    <dl className="figs wide"><Fig k={open ? 'Dauer höchstens' : 'Dauer'} v={time(t)} />{!u.test && <><Fig k="Watt im Schnitt" v={Math.round(avg(sec))} /><Load v={Math.round(tss(t, normalized(sec), ftp))} /></>}<Fig k="Deine FTP" v={ftp} u="W" /></dl>
    {u.test && <p className="dim">{open ? 'Kannst du nicht mehr, drück „Ich kann nicht mehr“ oder hör einfach auf zu treten. ' : 'In den Testabschnitten hält der Trainer keine Watt, dort bestimmst du selbst mit Gang und Trittfrequenz. '}Fahr den Test ohne Strecke. Das Ergebnis siehst du direkt danach.</p>}
    <Start w={() => ({ ...toWorkout(u), scale })} /></div>
    <section><h2>Ablauf</h2><Structure items={parse(u.plan)} ftp={ftp} scale={scale} /></section></div></main>;
}
