import { useState } from 'react';
import { account, failText } from '../lib/data';
import { num } from '../lib/format';
import { hrZones } from '../lib/metrics';
import { session } from '../lib/session';
import { load, save, useStore } from '../lib/store';
import { stepsOf, zone2, Z2_MAIN, Z2_MINUTES } from '../lib/zone2';
import { Num } from './Num';
import { Plan } from './Plan';
import { Note, Seg } from './ui';

export const z2Minutes = () => { const m = load('z2min', 60); return Z2_MINUTES.includes(m) ? m : 60; };
/** Dauer, FTP und Maximalpuls für True Zone 2, dazu was daraus wird */
export function Zone2Setup({ sport, minutes, set }: { sport: 'bike' | 'run' | null; minutes: number; set: (m: number) => void }) {
  const s = useStore(session), { ftp, hrMax, pace } = s.settings, [err, setErr] = useState(''), z = hrMax ? hrZones(hrMax)[1] : null, keep = (x: Parameters<typeof account.saveSettings>[0]) => account.saveSettings(x).catch(e => setErr(failText(e)));
  const plan = zone2(sport ?? 'bike', ftp, minutes), watts = zone2('bike', ftp, minutes).b[Z2_MAIN][2];
  return <div className="z2">
    <Seg label="Dauer" value={String(minutes)} set={v => { save('z2min', +v); set(+v); }} items={Z2_MINUTES.map(m => [String(m), `${m} Min.`])} />
    <div className="nums4">{sport !== 'run' && <Num label="Deine FTP" unit="W" v={ftp} lo={50} hi={600} set={v => keep({ ftp: v })} />}<Num label="Maximale Herzfrequenz" unit="Schläge/min" v={hrMax} lo={100} hi={240} set={v => keep({ hrMax: v })} /></div><Note bad>{err}</Note>
    {sport && <Plan steps={stepsOf(plan)} ftp={sport === 'bike' ? ftp : 150} line={sport === 'bike'} />}
    <p className="dim">10 Minuten Aufwärmen, {minutes - 15} Minuten Zone 2, 5 Minuten Ausklang. {sport !== 'run' && `Auf dem Rad startest du nach deiner FTP mit ${watts} Watt.`} {sport !== 'bike' && `Auf dem Laufband startest du mit deinem Tempo, gerade ${num(pace, 1)} km/h.`} {z ? `Deine Zone 2 geht von Puls ${z.lo} bis ${z.hi}.` : 'Trag deine maximale Herzfrequenz ein, daraus ergibt sich deine Zone 2.'}</p></div>;
}
