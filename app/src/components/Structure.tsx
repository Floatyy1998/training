import { zoneColor } from '../lib/metrics';
import { bitName, rungs, scaled, watts, type Bit, type Item } from '../lib/workouts';
const dur = (s: number) => s < 60 ? `${s} Sek.` : s % 60 ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')} Min.` : `${s / 60} Min.`;
const power = (b: Bit, ftp: number, scale: number) => { const w = (pct: number) => scaled(watts(pct, ftp), scale); return b.free ? `frei, etwa ${w(b.a)} W` : b.to === undefined ? `${w(b.a)} W` : `${w(b.a)} bis ${w(b.to)} W`; };
/** Ablauf eines Trainings zum Lesen: Wiederholungen bleiben zusammen, statt jeden Abschnitt einzeln aufzuzählen */
export function Structure({ items, ftp, scale = 100, top = true }: { items: Item[]; ftp: number; scale?: number; top?: boolean }) {
  return <ol className={'flow' + (top ? '' : ' in')}>{items.map((x, i) => {
    if ('of' in x) return <li key={i} className="rep"><b>{x.n} ×</b><Structure items={x.of} ftp={ftp} scale={scale} top={false} /></li>;
    if ('from' in x) { const l = rungs(x.from, x.by, ftp, scale); return <li key={i}><i style={{ background: zoneColor(ftp, ftp) }} /><b>1 Min. je Stufe</b><span>Ab {l[0]} Watt, jede Minute {l[1] - l[0]} Watt mehr</span><em>{l[0]} bis {l[l.length - 1]} W</em></li>; }
    return <li key={i}><i style={{ background: zoneColor((x.a + (x.to ?? x.a)) / 2 * scale / 100, 100) }} /><b>{dur(x.s)}</b><span>{bitName(x, top && !i, top && i === items.length - 1)}</span><em>{power(x, ftp, scale)}</em></li>;
  })}</ol>;
}
