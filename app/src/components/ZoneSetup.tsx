import { useState } from 'react';
import { account, failText } from '../lib/data';
import { num } from '../lib/format';
import { hrZones } from '../lib/metrics';
import { session } from '../lib/session';
import { load, save, useStore } from '../lib/store';
import { totalTime } from '../lib/workouts';
import { fitMinutes, minutesOf, zoneSteps, ZONE_PLANS } from '../lib/zones';
import { Intensity } from './Intensity';
import { Num } from './Num';
import { Plan } from './Plan';
import { Note, Seg } from './ui';

/** Zuletzt gewählte Zone und Dauer */
export const lastZone = () => { const l = load<{ zone: number; min: number }>('zone', { zone: 2, min: 60 }), zone = [1, 2, 3, 4, 5].includes(l.zone) ? l.zone : 2; return { zone, min: fitMinutes(zone, l.min) }; };
export const keepZone = (zone: number, min: number) => save('zone', { zone, min });
/** Dauer und Werte fürs Zonentraining, dazu was daraus wird */
export function ZoneSetup({ sport, zone, min, set, scale, setScale }: { sport: 'bike' | 'run'; zone: number; min: number; set: (min: number) => void; scale: number; setScale: (v: number) => void }) {
  const s = useStore(session), { ftp, hrMax, pace } = s.settings, [err, setErr] = useState(''), bike = sport === 'bike', z = hrMax ? hrZones(hrMax)[zone - 1] : null, keep = (x: Parameters<typeof account.saveSettings>[0]) => account.saveSettings(x).catch(e => setErr(failText(e)));
  const steps = zoneSteps(sport, ftp, zone, min, scale), [n, sec] = ZONE_PLANS[zone - 1].plans[min], main = steps.find(x => x.hr)!, warm = steps.findIndex(x => x.hr) * 5;
  return <div className="zsetup">
    <Seg label="Dauer" value={String(min)} set={v => set(+v)} items={minutesOf(zone).map(m => [String(m), `${m} Min.`])} />
    <div className="nums4"><Num label="Maximale Herzfrequenz" unit="Schläge/min" v={hrMax} lo={100} hi={240} set={v => keep({ hrMax: v })} />{bike ? <Num label="Deine FTP" unit="W" v={ftp} lo={50} hi={600} set={v => keep({ ftp: v })} /> : <Num label="Dein Tempo" unit="km/h" v={pace} lo={.5} hi={20} set={v => keep({ pace: Math.round(v * 10) / 10 })} />}</div><Note bad>{err}</Note>
    <Plan steps={steps} ftp={bike ? ftp : 150} line={bike} />
    {bike && <Intensity v={scale} set={setScale} />}
    <p className="dim">{warm} Minuten Aufwärmen, {n > 1 ? `${n} Blöcke mit je ${sec / 60} Minuten` : `${sec / 60} Minuten`} in Zone {zone}, 5 Minuten Ausklang, zusammen {totalTime(steps) / 60} Minuten. {bike ? `Du startest mit ${main.w} Watt.` : `Du startest mit ${num(pace, 1)} km/h. Wähl ein Tempo, das zu Zone ${zone} passt.`} {z ? `Deine Zone ${zone} geht von Puls ${z.lo} bis ${z.hi}.` : 'Trag deine maximale Herzfrequenz ein, daraus ergeben sich deine Zonen.'}</p></div>;
}
