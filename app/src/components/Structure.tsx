import { zoneColor } from '../lib/metrics';
import { bitName, rungs, watts, type Bit, type Item } from '../lib/workouts';
const dur = (s: number) => s < 60 ? `${s} Sek.` : s % 60 ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')} Min.` : `${s / 60} Min.`;
const power = (b: Bit, ftp: number) => b.free ? `frei, etwa ${watts(b.a, ftp)} W` : b.to === undefined ? `${watts(b.a, ftp)} W` : `${watts(b.a, ftp)} bis ${watts(b.to, ftp)} W`;
/** Ablauf eines Trainings zum Lesen: Wiederholungen bleiben zusammen, statt jeden Abschnitt einzeln aufzuzählen */
export function Structure({ items, ftp, top = true }: { items: Item[]; ftp: number; top?: boolean }) {
  return <ol className={'flow' + (top ? '' : ' in')}>{items.map((x, i) => {
    if ('of' in x) return <li key={i} className="rep"><b>{x.n} ×</b><Structure items={x.of} ftp={ftp} top={false} /></li>;
    if ('from' in x) { const l = rungs(x.from, x.by, ftp); return <li key={i}><i style={{ background: zoneColor(ftp, ftp) }} /><b>1 Min. je Stufe</b><span>Ab {x.from} Watt, jede Minute {x.by} Watt mehr</span><em>{l[0]} bis {l[l.length - 1]} W</em></li>; }
    return <li key={i}><i style={{ background: zoneColor((x.a + (x.to ?? x.a)) / 2, 100) }} /><b>{dur(x.s)}</b><span>{bitName(x, top && !i, top && i === items.length - 1)}</span><em>{power(x, ftp)}</em></li>;
  })}</ol>;
}
