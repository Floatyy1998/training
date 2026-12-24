import { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { account, classics, toInfo } from '../lib/data';
import { useStore } from '../lib/store';
import { session } from '../lib/session';
import { hours, km, num, weekStart } from '../lib/format';
import { Avatar, Note, useLoad } from '../components/ui';
import { ActivityCard } from '../components/ActivityCard';
import { Bars } from '../components/Chart';
import { Profile } from '../components/Profile';
import { LiveList } from '../components/LiveList';

export function Home() {
  const a = useStore(account), ids = a.friends.map(f => f.uid).join();
  const feed = useLoad(() => account.feed(), [ids, a.uid]);
  const weeks = useLoad(async () => { const since = weekStart(Date.now(), 7), all = await Promise.all([a.uid!, ...a.friends.map(f => f.uid)].map(async id => ({ id, list: await account.activities(id, 100, id === a.uid ? since : weekStart()).catch(() => []) }))); return all; }, [ids, a.uid]);
  const mine = weeks.v?.find(w => w.id === a.uid)?.list ?? [], now = weekStart(), week = mine.filter(x => x.start >= now);
  const bars = Array.from({ length: 8 }, (_, i) => { const from = weekStart(Date.now(), 7 - i), to = i === 7 ? Infinity : weekStart(Date.now(), 6 - i); return { k: new Date(from).toLocaleDateString('de-DE', { day: 'numeric', month: 'numeric' }), v: mine.filter(x => x.start >= from && x.start < to).reduce((s, x) => s + x.dur, 0) / 3600, now: i === 7 }; });
  const rank = (weeks.v ?? []).map(w => ({ id: w.id, up: w.list.filter(x => x.start >= now).reduce((s, x) => s + x.up, 0), dist: w.list.filter(x => x.start >= now).reduce((s, x) => s + x.dist, 0) })).sort((x, y) => y.up - x.up || y.dist - x.dist);
  // Vorschlag des Tages: wechselt täglich, passend zur zuletzt gewählten Sportart
  const pick = useMemo(() => { const l = classics.filter(c => c.sport === session.sport); return l[Math.floor(Date.now() / 864e5) % l.length]; }, []);
  return <main className="page home">
    {session.held && !session.result && <Note>Dein Training wurde unterbrochen. <Link to="/fahren">Weitermachen oder speichern</Link></Note>}
    {session.result && <Note>Dein letztes Training ist noch nicht gespeichert. <Link to="/fahren">Jetzt ansehen</Link></Note>}
    <Link to={'/fahren?strecke=' + pick.key} className="today"><div><h1>{pick.name}</h1><p>{km(pick.len)} Kilometer, {num(pick.up)} Höhenmeter. Dein Vorschlag für heute.</p><span className="btn main big">Strecke fahren</span></div><Profile track={toInfo(pick).track} /></Link>
    <div className="cols">
      <section aria-label="Trainings von dir und deinen Freunden"><h2>Neues</h2>
        {feed.e && <Note bad>Die Trainings lassen sich gerade nicht laden. {feed.e.message}</Note>}
        {feed.v?.map(x => <ActivityCard key={x.uid + x.id} a={x} />)}
        {feed.v && !feed.v.length && <div className="empty"><p>Noch keine Trainings. Fahr los oder such deine Freunde, dann füllt sich diese Seite.</p><Link to="/freunde" className="btn">Freunde suchen</Link></div>}
        {feed.busy && !feed.v && <p className="dim">Lädt</p>}
      </section>
      <aside>
        <LiveList />
        <section><h2>Deine Woche</h2><dl className="figs"><div className="fig"><dt>Zeit</dt><dd>{hours(week.reduce((s, x) => s + x.dur, 0))}</dd></div><div className="fig"><dt>Strecke</dt><dd>{km(week.reduce((s, x) => s + x.dist, 0), 0)} <small>km</small></dd></div><div className="fig"><dt>Bergauf</dt><dd>{num(week.reduce((s, x) => s + x.up, 0))} <small>m</small></dd></div></dl>
          <h3>Stunden pro Woche</h3><Bars items={bars} fmt={v => num(v, 1)} label="Stunden pro Woche" /></section>
        {a.friends.length > 0 && <section><h2>Wer klettert am höchsten?</h2><p className="dim">Höhenmeter seit Montag</p><ol className="rank">{rank.map(r => { const p = a.who(r.id); return <li key={r.id}><Link to={'/sportler/' + r.id}><Avatar p={p} /><b>{r.id === a.uid ? 'Du' : p.name}</b><span>{num(r.up)} m</span></Link></li>; })}</ol></section>}
      </aside>
    </div>
  </main>;
}
