import { useState, type ReactNode } from 'react';
import { km } from '../lib/format';
import { length, type Track } from '../lib/geo';
import { load, save } from '../lib/store';
import { Profile, type Runner } from './Profile';
import { Seg } from './ui';

const SPAN = 3000;
/** Höhenprofil beim Training. Bis 10 km zeigt es von sich aus die ganze Strecke, sonst die nächsten 3 km */
export function RideProfile({ track, pos, others, children }: { track: Track; pos: number; others?: Runner[]; children?: ReactNode }) {
  const total = length(track), [win, setWin] = useState<'all' | 'near' | null>(() => load('ausschnitt', null)), long = total > SPAN, show = win ?? (total > 10000 ? 'near' : 'all'), near = long && show === 'near';
  const from = near ? Math.max(0, Math.min(total - SPAN, pos - 700)) : 0, to = near ? from + SPAN : total;
  return <div className="profwrap"><Profile track={track} pos={pos} others={others} from={from} to={near ? to : undefined} className="ride" minSpan={near ? 80 : 60} />
    <div className="profends"><span>{km(from)} km</span>{near && <span>Ausschnitt</span>}<span>{km(to)} km</span></div>
    {(long || children) && <div className="profbar">{children}{long && <Seg label="Ausschnitt" value={show} set={v => { setWin(v); save('ausschnitt', v); }} items={[['near', 'Nächste 3 km'], ['all', 'Ganze Strecke']]} />}</div>}</div>;
}
