import { useState } from 'react';
import { account, type Activity, type Comment } from '../lib/data';
import { when } from '../lib/format';
import { Avatar } from './ui';

type Do = (f: () => Promise<unknown>) => void;
/** Antwortfeld direkt unter einem Kommentar */
function Reply({ a, c, run, close }: { a: Activity; c: Comment; run: Do; close: () => void }) {
  const [text, setText] = useState('');
  return <form className="reply" onSubmit={e => { e.preventDefault(); const t = text.trim(); if (t) { run(() => account.comment(a, t, c)); close(); } }} onKeyDown={e => { if (e.key === 'Escape') close(); }}>
    <label>{`Antwort an ${account.who(c.uid).name}`}<input autoFocus value={text} maxLength={500} onChange={e => setText(e.target.value)} /></label><div className="row"><button className="btn main">Antworten</button><button type="button" className="btn quiet" onClick={close}>Abbrechen</button></div></form>;
}
/** Kommentare, Antworten eingerückt unter dem Kommentar, mit dem das Gespräch anfing */
export function Talk({ a, list, run }: { a: Activity; list: Comment[]; run: Do }) {
  const [open, setOpen] = useState(''), me = account.uid, by = new Map(list.map(c => [c.id, c]));
  const root = (c: Comment) => { for (let i = 0; i < 100 && c.re && by.has(c.re); i++) c = by.get(c.re)!; return c.id; };
  const one = (c: Comment) => { const w = account.who(c.uid); return <><Avatar p={w} /><div><b>{w.name}</b><small>{when(c.at)}</small>{c.to && <small className="to">Antwort an {c.to === me ? 'dich' : account.who(c.to).name}</small>}<p>{c.text}</p>
    <div className="cacts">{c.uid !== me && open !== c.id && <button className="link" onClick={() => setOpen(c.id)}>Antworten</button>}{(a.uid === me || c.uid === me) && <button className="link" onClick={() => run(() => account.uncomment(a, c))}>Löschen</button>}</div>
    {open === c.id && <Reply a={a} c={c} run={run} close={() => setOpen('')} />}</div></>; };
  return <ul className="comments">{list.filter(c => root(c) === c.id).map(c => { const under = list.filter(x => x !== c && root(x) === c.id);
    return <li key={c.id}><div className="cmt">{one(c)}</div>{under.length > 0 && <ul className="replies">{under.map(x => <li key={x.id} className="cmt">{one(x)}</li>)}</ul>}</li>; })}</ul>;
}
