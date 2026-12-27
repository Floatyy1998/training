import { useMemo } from 'react';
import { climbs, curve, drift, ftpThen, powerZones } from '../lib/analysis';
import type { Activity, HrData } from '../lib/data';
import { km, num, pace, time } from '../lib/format';
import { session } from '../lib/session';
import type { Series } from '../lib/tcx';
import { useStore } from '../lib/store';
import { Fig } from './ui';

const span = (s: number) => s < 60 ? `${s} Sekunden` : s === 60 ? '1 Minute' : s < 3600 ? `${s / 60} Minuten` : '1 Stunde';
/** Auswertung nach dem Training: Kennzahlen, Zeit in Leistungszonen, beste Leistungen und Anstiege */
export function Analysis({ a, s, hr }: { a: Activity; s: Series; hr: HrData | null }) {
  const now = useStore(session).settings, bike = a.sport === 'bike', ftp = ftpThen(a.dur, a.np, a.tss) ?? now.ftp;
  const x = useMemo(() => ({ zones: bike ? powerZones(s.t, s.w, a.dur, ftp) : [], best: bike ? curve(s.t, s.w, a.best) : [], drift: hr ? drift(s.t, bike ? s.w : s.v, hr.hr) : null, hills: climbs(s.t, s.d, s.g, s.w) }), [a, s, hr, ftp]);
  const sum = x.zones.reduce((q, z) => q + z.sec, 0), top = Math.max(1, ...x.best.map(b => b.w)), d = x.drift;
  return <section className="analysis"><h2>Auswertung</h2>
    <dl className="figs wide">
      {bike && a.np > 0 && <><Fig k="Intensität" v={num(a.np / ftp * 100)} u="% der FTP" /><Fig k="Arbeit" v={num(a.avgW * a.dur / 1000)} u="kJ" />{a.avgW > 0 && <Fig k="Gleichmäßigkeit" v={num(a.np / a.avgW, 2)} />}{now.weight > 0 && <Fig k="Leistung pro kg" v={num(a.avgW / now.weight, 1)} u="W/kg" />}</>}
      {!bike && <>{a.steps > 0 && a.dur > 0 && <Fig k="Schritte pro Minute" v={num(a.steps / a.dur * 60)} />}<Fig k="Tempo im Schnitt" v={num(a.avgV * 3.6, 1)} u="km/h" /></>}
      {a.up > 20 && a.dur > 0 && <Fig k="Steigleistung" v={num(a.up / a.dur * 3600)} u="m pro Stunde" />}
      {d !== null && <Fig k="Puls-Drift" v={(d > 0 ? '+' : '') + num(d, 1)} u="%" />}
    </dl>
    {bike && a.np > 0 && <p className="dim">Intensität: gewichtete Leistung im Verhältnis zu deiner FTP von {ftp} Watt. Gleichmäßigkeit: 1,00 heißt völlig konstant gefahren, über 1,10 sehr wechselhaft.</p>}
    {d !== null && <p className="dim">Puls-Drift: So viel höher lag dein Puls in der zweiten Hälfte bei {bike ? 'gleicher Leistung' : 'gleichem Tempo'}. Unter 5 % spricht für eine gute Grundlage{d > 5 ? ', darüber war es für deine Ausdauer lang oder hart, oder dir fehlte Flüssigkeit' : ''}.</p>}
    {sum > 0 && <><h3>Zeit in Leistungszonen</h3><ul className="ztimes">{x.zones.map(z => <li key={z.n}><b>Zone {z.n}</b><small>{z.to === null ? `über ${z.from - 1} W` : `${z.from} bis ${z.to} W`}</small><div aria-hidden="true"><i style={{ background: z.color, width: z.sec / sum * 100 + '%' }} /></div><strong>{time(Math.round(z.sec))}</strong><small>{Math.round(z.sec / sum * 100)} %</small></li>)}</ul></>}
    {x.best.length > 1 && <><h3>Deine besten Leistungen in diesem Training</h3><ul className="ztimes best">{x.best.map(b => <li key={b.sec}><b>{span(b.sec)}</b><small>{now.weight > 0 ? `${num(b.w / now.weight, 1)} W/kg` : ''}</small><div aria-hidden="true"><i style={{ width: b.w / top * 100 + '%' }} /></div><strong>{num(b.w)} W</strong><small>{Math.round(b.w / ftp * 100)} %</small></li>)}</ul><p className="dim">Die höchste Leistung, die du über diese Dauer am Stück gehalten hast. Die Prozentzahl bezieht sich auf deine FTP.</p></>}
    {x.hills.length > 0 && <><h3>Anstiege</h3><div className="scrollx"><table><thead><tr><th>ab km</th><th>Länge</th><th>Höhe</th><th>Steigung</th><th>Zeit</th>{bike ? <th>Watt</th> : <th>pro km</th>}<th>m pro Stunde</th></tr></thead><tbody>{x.hills.map(c => <tr key={c.from}><td>{km(c.from, 1)}</td><td>{km(c.len, 2)} km</td><td>{num(c.up)} m</td><td>{num(c.pct, 1)} %</td><td>{time(c.sec)}</td><td>{bike ? num(c.w) : pace(c.len / c.sec)}</td><td>{num(c.vam)}</td></tr>)}</tbody></table></div></>}
  </section>;
}
