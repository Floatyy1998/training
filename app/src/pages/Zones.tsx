import { useState, type CSSProperties } from 'react';
import { Link } from 'react-router-dom';
import { hrZones } from '../lib/metrics';
import { session, type Sport } from '../lib/session';
import { useStore } from '../lib/store';
import { fitMinutes, zoneWorkout } from '../lib/zones';
import { keepZone, lastZone, ZoneSetup } from '../components/ZoneSetup';
import { Icon, Seg } from '../components/ui';
import { Start } from './Workouts';

/** Zonentraining: erst die Zone, dann die Dauer. Der Puls regelt im Training mit */
export function Zones() {
  const s = useStore(session), max = s.settings.hrMax, [sport, setSport] = useState<Sport>(s.sport), [{ zone, min }, put] = useState(lastZone), [scale, setScale] = useState(100), all = hrZones(max ?? 190), pick = (zone: number, m: number) => { const min = fitMinutes(zone, m); keepZone(zone, min); put({ zone, min }); };
  return <main className="page unit"><div><Link to="/trainings" className="back">Alle Kategorien</Link><h1>Zonentraining</h1><p>Dein Puls hält dich in der Zone, die du wählst. Kommt er in die Nähe der nächsten, sinken auf dem Rad die Watt, auf dem Laufband das Tempo. Danach geht es wieder zurück, nie über deinen Startwert.</p></div>
    <Seg<Sport> label="Sportart" value={sport} set={setSport} items={[['bike', <><Icon n="bike" />Rad</>], ['run', <><Icon n="run" />Laufband</>]]} />
    <div className="split even"><section><h2>Welche Zone?</h2><div className="stairs pick" role="group" aria-label="Zone">{all.map((z, i) => <button key={z.n} type="button" aria-pressed={z.n === zone} onClick={() => pick(z.n, min)} style={{ '--c': z.color, '--n': i } as CSSProperties}><b>Zone {z.n}</b><span>{max ? `${z.lo}–${z.hi}` : `${z.pct[0]}–${z.pct[1]} %`}</span></button>)}</div><p>{all[zone - 1].use}</p></section>
    <div className="rmain"><section><h2>Wie lange?</h2><ZoneSetup sport={sport} zone={zone} min={min} set={m => pick(zone, m)} scale={scale} setScale={setScale} /></section>
    <p className="dim">Du brauchst einen Pulsgurt oder eine Uhr, die den Puls sendet.</p>
    <Start w={() => ({ ...zoneWorkout(zone, min), scale })} sport={sport} /></div></div></main>;
}
