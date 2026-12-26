import { useEffect, useRef, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { account } from '../lib/data';
import { when } from '../lib/format';
import { notices, type Notice } from '../lib/notices';
import { useStore } from '../lib/store';
import { Avatar, Icon } from './ui';

const Row = ({ n, isNew, go }: { n: Notice; isNew?: boolean; go: () => void }) => {
  const p = account.who(n.from);
  return <Link to={`/sportler/${n.owner ?? account.uid}/${n.aid}${n.kind === 'kudos' ? '' : '#kommentare'}`} className={'notice' + (isNew ? ' new' : '')} onClick={go}><span className="nwho"><Avatar p={p} /><i className={n.kind}><Icon n={n.kind === 'kudos' ? 'heart' : 'chat'} /></i></span>
    <span><b>{p.name}</b> {n.kind === 'kudos' ? 'gibt dir Respekt' : n.kind === 'reply' ? 'hat dir geantwortet' : 'hat kommentiert'}{n.text && <q>{n.text}</q>}<small>{n.name}, {when(n.at)}</small></span></Link>;
};
/** Glocke neben dem Profilbild: Respekt und Kommentare zu deinen Trainings, dazu Antworten auf deine Kommentare */
export function Bell() {
  const s = useStore(notices), loc = useLocation(), box = useRef<HTMLDivElement>(null), [open, setOpen] = useState(false), [since, setSince] = useState(0);
  useEffect(() => setOpen(false), [loc.key]);
  useEffect(() => { if (open) s.read(); }, [open, s.list]);
  useEffect(() => {
    if (!open) return; const out = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false); }, esc = (e: KeyboardEvent) => { if (e.key === 'Escape') { setOpen(false); box.current?.querySelector('button')?.focus(); } };
    addEventListener('pointerdown', out); addEventListener('keydown', esc); return () => { removeEventListener('pointerdown', out); removeEventListener('keydown', esc); };
  }, [open]);
  return <div className="bell" ref={box}>
    <button type="button" aria-expanded={open} aria-label={'Benachrichtigungen' + (s.unread ? `, ${s.unread} neu` : '')} onClick={() => { if (!open) setSince(s.seen); setOpen(!open); }}><Icon n="bell" />{s.unread > 0 && <b className="badge">{s.unread}</b>}</button>
    {open && <div className="bellbox"><h2>Benachrichtigungen</h2>{s.list.length ? <ul>{s.list.map(n => <li key={n.id}><Row n={n} isNew={n.at > since} go={() => setOpen(false)} /></li>)}</ul> : <p className="dim">Noch nichts Neues. Hier siehst du, wenn Freunde dir Respekt geben, etwas kommentieren oder dir antworten.</p>}</div>}
    <div className="toast" role="status">{s.fresh && !open && <Row key={s.fresh.id} n={s.fresh} go={() => s.dismiss()} />}</div>
  </div>;
}
