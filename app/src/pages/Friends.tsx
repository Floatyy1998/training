import { useState } from 'react';
import { Link } from 'react-router-dom';
import { account, failText, type Profile } from '../lib/data';
import { useStore } from '../lib/store';
import { Avatar, Confirm, Note } from '../components/ui';
export function Relation({ p }: { p: Profile }) {
  const a = useStore(account), r = a.relation(p.uid), [err, setErr] = useState(''), run = (f: () => Promise<unknown>) => () => { setErr(''); f().catch(e => setErr(failText(e))); };
  if (p.uid === a.uid) return null;
  return <div className="rel">{!r ? <button className="btn main" onClick={run(() => a.befriend(p.uid))}>Anfrage senden</button> : r.ok ? <Confirm ask="Wirklich entfernen?" run={run(() => a.unfriend(r))}>Freund entfernen</Confirm>
    : r.incoming ? <><button className="btn main" onClick={run(() => a.accept(r))}>Annehmen</button><button className="btn quiet" onClick={run(() => a.unfriend(r))}>Ablehnen</button></> : <button className="btn quiet" onClick={run(() => a.unfriend(r))}>Anfrage zurückziehen</button>}<Note bad>{err}</Note></div>;
}
const Row = ({ p }: { p: Profile }) => <li><Link to={'/sportler/' + p.uid}><Avatar p={p} /><span><b>{p.name}</b><small>@{p.handle}</small></span></Link><Relation p={p} /></li>;
export function Friends() {
  const a = useStore(account), [q, setQ] = useState(''), [hits, setHits] = useState<Profile[] | null>(null), [err, setErr] = useState(''), [copied, setCopied] = useState(false);
  const go = async (e: React.FormEvent) => { e.preventDefault(); setErr(''); try { setHits(await a.search(q)); } catch (x) { setErr(failText(x)); } };
  const open = a.friendships.filter(f => !f.ok);
  return <main className="page mid friends"><h1>Freunde</h1>
    <form className="search" onSubmit={go}><label>Benutzername<input value={q} onChange={e => setQ(e.target.value)} autoCapitalize="none" autoComplete="off" placeholder="zum Beispiel bergziege" /></label><button className="btn main big">Suchen</button></form>
    <Note bad>{err}</Note>
    {hits && (hits.length ? <ul className="people">{hits.map(p => <Row key={p.uid} p={p} />)}</ul> : <Note>Niemand gefunden. Der Anfang des Benutzernamens muss stimmen, mindestens 2 Zeichen.</Note>)}
    {open.length > 0 && <section><h2>Offene Anfragen</h2><ul className="people">{open.map(f => <Row key={f.id} p={a.who(f.other)} />)}</ul></section>}
    <section><h2>Deine Freunde</h2>{a.friends.length ? <ul className="people">{a.friends.map(p => <Row key={p.uid} p={p} />)}</ul> : <div className="empty"><p>Noch niemand. Schick deinen Freunden die Adresse und deinen Benutzernamen <b>@{a.profile!.handle}</b>.</p><button className="btn" onClick={() => navigator.clipboard.writeText(`Trainier mit mir auf Rampe: ${location.origin} Mein Benutzername: ${a.profile!.handle}`).then(() => setCopied(true), () => setErr('Kopieren hat nicht geklappt.'))}>{copied ? 'Einladung kopiert' : 'Einladung kopieren'}</button></div>}</section>
  </main>;
}
