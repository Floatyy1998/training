import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { account, classics, toInfo } from '../lib/data';
import { load, save, useStore } from '../lib/store';
import scharf from '../lib/scharf.json';
import { session, type Sport } from '../lib/session';
import { dayOf, info, matchUp } from '../lib/coach';
import { km, num, weekStart } from '../lib/format';
import { Icon, Note, Seg, useLoad } from '../components/ui';
import { ActivityCard } from '../components/ActivityCard';
import { Aerial, Credits } from '../components/Aerial';
import { Board, Week, type Metric, type Which } from '../components/Week';
import { Profile } from '../components/Profile';
import { LiveList } from '../components/LiveList';

/** Vorschlag des Tages, für jede Sportart einer. Nur Strecken mit scharfem Luftbild, das Bild ist hier groß */
function Pick({ sport }: { sport: Sport }) {
  const r = useMemo(() => { const l = classics.filter(c => c.sport === sport && scharf.includes(c.id)); return l[Math.floor(Date.now() / 864e5) % l.length]; }, [sport]), t = toInfo(r).track;
  return <Link to={'/fahren?strecke=' + r.key} className={'sug ' + sport}><Aerial id={r.key} track={t} pad={[.12, .12, .32, .5]} />
    <div className="sugtext"><h2>{r.name}</h2><p>{r.place}</p><p><b>{km(r.len)}</b> km, <b>{num(r.up)}</b> Höhenmeter</p><span className="btn main big"><Icon n={sport} />{sport === 'run' ? 'Strecke laufen' : 'Strecke fahren'}</span></div><Profile track={t} /></Link>;
}
// Bleibt beim Zurückgehen erhalten, nach dem Neuladen ist wieder alles zu sehen
let last: Which = 'all';
export function Home() {
  const a = useStore(account), ids = a.friends.map(f => f.uid).join(), [which, setWhich] = useState<Which>(last), [metric, setMetric] = useState<Metric>(() => load<Metric>('startwert', 'dist'));
  const feed = useLoad(() => account.feed(), [ids, a.uid]);
  const weeks = useLoad(async () => { const since = weekStart(Date.now(), 7), all = await Promise.all([a.uid!, ...a.friends.map(f => f.uid)].map(async id => ({ id, list: await account.activities(id, 100, id === a.uid ? since : weekStart()).catch(() => []) }))); return all; }, [ids, a.uid]);
  const mine = weeks.v?.find(w => w.id === a.uid)?.list ?? [], news = feed.v?.filter(x => which === 'all' || x.sport === which), day = dayOf(Date.now());
  const due = useMemo(() => { if (!a.plan || !weeks.v) return null; const i = a.plan.sessions.findIndex(s => s.d === day); return i >= 0 && matchUp(a.plan, mine, day)[i].state === 'heute' ? a.plan.sessions[i] : null; }, [a.plan, weeks.v, day]);
  return <main className="page home"><h1 className="sr">Start</h1>
    {session.held && !session.result && <Note>Dein Training wurde unterbrochen. <Link to="/fahren">Weitermachen oder speichern</Link></Note>}
    {session.result && <Note>Dein letztes Training ist noch nicht gespeichert. <Link to="/fahren">Jetzt ansehen</Link></Note>}
    {due && <Note>Heute im Plan: {info(due.ref).unit.name}, {info(due.ref).min} Minuten. <Link to="/plan">Zum Trainingsplan</Link></Note>}
    <section className="today" aria-label="Vorschläge für heute"><Pick sport="run" /><Pick sport="bike" /></section>
    <div className="filters"><Seg<Which> label="Sportart" value={which} set={v => { setWhich(v); last = v; }} items={[['all', 'Alles'], ['run', <><Icon n="run" />Laufen</>], ['bike', <><Icon n="bike" />Rad</>]]} />
      <Seg<Metric> label="Wert" value={metric} set={v => { setMetric(v); save('startwert', v); }} items={[['dist', 'Strecke'], ['dur', 'Zeit'], ['up', 'Höhenmeter']]} /></div>
    <div className="homegrid">
      <Week list={mine} metric={metric} which={which} />
      <aside><LiveList />{a.friends.length > 0 && weeks.v && <Board people={weeks.v} metric={metric} which={which} />}</aside>
      <section className="feed" aria-label="Trainings von dir und deinen Freunden"><h2>Neues</h2>
        {feed.e && <Note bad>Die Trainings lassen sich gerade nicht laden. {feed.e.message}</Note>}
        {news?.map(x => <ActivityCard key={x.uid + x.id} a={x} />)}
        {feed.v && !feed.v.length && <div className="empty"><p>Noch keine Trainings. Fahr los oder such deine Freunde, dann füllt sich diese Seite.</p><Link to="/freunde" className="btn">Freunde suchen</Link></div>}
        {!!feed.v?.length && !news!.length && <div className="empty"><p>{which === 'bike' ? 'Noch keine Radtrainings.' : 'Noch keine Läufe.'}</p><button className="btn" onClick={() => { setWhich('all'); last = 'all'; }}>Alles zeigen</button></div>}
        {feed.busy && !feed.v && <p className="dim">Lädt</p>}
      </section>
    </div><Credits />
  </main>;
}
