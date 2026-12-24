import { Link } from 'react-router-dom';
import { account } from '../lib/data';
import { km, num, time } from '../lib/format';
import { useStore } from '../lib/store';
import { Avatar } from './ui';
export function LiveList({ full }: { full?: boolean }) {
  const a = useStore(account), l = a.liveNow; if (!l.length && !full) return null;
  return <section className="live"><h2>Gerade dabei</h2>{l.length === 0 && <p className="dim">Von deinen Freunden trainiert gerade niemand.</p>}
    <ul>{l.map(x => { const p = a.who(x.uid); return <li key={x.uid}><Avatar p={p} /><div><b>{p.name}</b><small>{x.routeName ?? (x.sport === 'bike' ? 'Freie Fahrt' : 'Freier Lauf')}, {time(x.elapsed)}</small></div><span><b>{x.sport === 'bike' ? `${x.w} W` : `${num(x.v * 3.6, 1)} km/h`}</b><small>{km(x.dist)} km</small></span>{x.routeKey && <Link className="btn small" to={'/fahren?strecke=' + x.routeKey}>Mitfahren</Link>}</li>; })}</ul>
    {!full && <Link to="/live">Auf der Karte ansehen</Link>}</section>;
}
