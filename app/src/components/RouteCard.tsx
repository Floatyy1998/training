import { Link } from 'react-router-dom';
import { account, toInfo, type RouteDoc } from '../lib/data';
import { km, num } from '../lib/format';
import { Icon } from './ui';
import { Profile } from './Profile';
import { Weltmarke } from './Weltmarke';
const VIS = { private: 'Nur für dich', friends: 'Für Freunde', public: 'Für alle' };
export function RouteCard({ r }: { r: RouteDoc }) {
  return <Link to={'/strecken/' + r.key} className="rcard"><div><h3><Icon n={r.sport} />{r.name}</h3><p>{r.uid === null ? r.place : r.uid === account.uid ? VIS[r.vis] : 'von ' + account.who(r.uid).name}</p><p className="nums"><b>{km(r.len)}</b> km <b>{num(r.up)}</b> Hm</p><Weltmarke k={r.key} /></div><Profile track={toInfo(r).track} /></Link>;
}
