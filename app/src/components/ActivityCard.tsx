import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { account, classics, toInfo, type Activity } from '../lib/data';
import { km, num, pace, time, when } from '../lib/format';
import { Aerial } from './Aerial';
import { Avatar, Icon, Sketch } from './ui';

export function Kudos({ a }: { a: Activity }) {
  const me = account.uid!, [list, set] = useState(a.kudos), on = list.includes(me), own = a.uid === me;
  const names = list.map(u => u === me ? 'du' : account.who(u).name).join(', ');
  const go = () => { const n = on ? list.filter(x => x !== me) : [...list, me]; set(n); account.kudos(a, !on).then(() => { a.kudos = n; }, () => set(list)); };
  return <button type="button" className={'kudos' + (on ? ' on' : '')} disabled={own} aria-pressed={on} title={names || undefined} onClick={go}><Icon n="heart" />{list.length > 0 && <b>{list.length}</b>}<span>{own ? 'Respekt' : on ? 'Respekt gegeben' : 'Respekt geben'}</span></button>;
}
/** Zahl der Kommentare, führt direkt dorthin */
function Comments({ a, to }: { a: Activity; to: string }) {
  const [n, set] = useState(account.counts.get(a.id) ?? 0);
  useEffect(() => { let on = true; account.commentCount(a).then(x => { if (on) set(x); }, () => {}); return () => { on = false; }; }, [a.id]);
  return <Link to={to + '#kommentare'} className="kudos"><Icon n="chat" />{n > 0 && <b>{n}</b>}<span>{n === 0 ? 'Kommentieren' : n === 1 ? 'Kommentar' : 'Kommentare'}</span></Link>;
}
export function ActivityCard({ a, hideWho }: { a: Activity; hideWho?: boolean }) {
  const p = account.who(a.uid), to = `/sportler/${a.uid}/${a.id}`, r = classics.find(c => c.key === a.route?.key);
  return <article className="act">
    {!hideWho && <Link to={'/sportler/' + a.uid} className="who"><Avatar p={p} /><span><b>{p.name}</b><small>{when(a.start)}</small></span></Link>}
    <Link to={to} className="body">
      <div><h3><Icon n={a.sport} />{a.name}</h3>{hideWho && <small>{when(a.start)}</small>}
        <dl><div><dt>Strecke</dt><dd>{km(a.dist)} km</dd></div><div><dt>Zeit</dt><dd>{time(a.dur)}</dd></div>{a.up > 5 && <div><dt>Bergauf</dt><dd>{num(a.up)} m</dd></div>}
          {a.sport === 'bike' ? <div><dt>Leistung</dt><dd>{a.avgW} W</dd></div> : <div><dt>Pro km</dt><dd>{pace(a.avgV)}</dd></div>}</dl></div>
      {r ? <Aerial id={r.key} track={toInfo(r).track} className="thumb" /> : a.route && <span className="thumb"><Sketch poly={a.route.poly} /></span>}
    </Link>
    <div className="actfoot"><Kudos a={a} /><Comments a={a} to={to} />{a.vis === 'private' && <span className="dim">Nur für dich</span>}</div>
  </article>;
}
