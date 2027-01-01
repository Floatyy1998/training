import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { length, type Track } from '../lib/geo';
import { google } from '../lib/google';
import { load, save, useStore } from '../lib/store';
import { hasStreet, shotsFor } from '../lib/street';
import { shotAt, type Shot } from '../lib/streetpick';
import { weltstandVon } from '../welt/weltfreigabe';
import type { GoogleState } from './GoogleView';
import type { Follow, Pin } from './MapView';
import type { Rider } from './welt/World';
import { WorldHud, type Hud } from './WorldHud';
import { Seg } from './ui';
import { Welthinweis } from './Weltmarke';
import { Where } from './Where';
const MapView = lazy(() => import('./MapView')), World = lazy(() => import('./welt/World')), StreetView = lazy(() => import('./StreetView')), GoogleView = lazy(() => import('./GoogleView'));
type Mode = 'karte' | 'welt' | 'strasse';
/** Nur in der Werkstatt: Prüfskripte öffnen die 3D-Welt auch auf gesperrten Strecken, sonst ließe sich dort nichts nachmessen */ const PRUEFT = import.meta.env.DEV && navigator.webdriver;

/** Karte, gebaute 3D-Welt oder Straßenbilder: zuerst Google, wo es nichts hat Mapillary, sonst die Karte */
export default function Scene({ name, routeKey, track, pins, follow, inset = 0, riders, sport = 'bike', hud }: { /** Werte für die 3D-Welt. Auf breiten Bildschirmen stehen sie dort direkt im Bild */ hud?: Hud; name?: string; routeKey: string | null | undefined; track: Track; pins: Pin[]; follow: Follow; inset?: number; /** Für die 3D-Welt: alle, die auf der Strecke unterwegs sind */ riders?: Rider[]; sport?: 'bike' | 'run' }) {
  useStore(google); const withGoogle = !google.off, known = hasStreet(routeKey), can = withGoogle || known, [g, setG] = useState<GoogleState>({ on: false, next: null }), [mode, setMode] = useState<Mode>(() => load<Mode>('ansicht', 'karte')), [got, setGot] = useState<{ key: string; shots: Shot[] | null } | null>(null), [ready, setReady] = useState(false), [broken, setBroken] = useState(false), [eng, setEng] = useState(false);
  const street1 = withGoogle && mode === 'strasse', gOn = street1 && g.on;
  // Die zweite Quelle erst laden, wenn Google hier oder gleich nichts hat
  const gap = !street1 || g.next === false || !g.on && g.next !== null, [late, setLate] = useState(gap), on = known && mode === 'strasse' && !broken && (gap || late);
  // Das zweite Bild bleibt stehen, bis Google ganz eingeblendet ist
  useEffect(() => { if (gap) { setLate(true); return; } const h = setTimeout(() => { setLate(false); setReady(false); }, 1500); return () => clearTimeout(h); }, [gap]);
  useEffect(() => { if (!on || got?.key === routeKey && got!.shots) return; let live = true; shotsFor(routeKey!, track).then(shots => live && setGot({ key: routeKey!, shots }), () => live && setGot({ key: routeKey!, shots: null })); return () => { live = false; }; }, [on, routeKey, track]);
  const shots = on && got?.key === routeKey ? got!.shots : null, d = follow.d, here = !!shots?.length && shotAt(shots, d) >= 0;
  // Die Karte schon vor einer Lücke laden, dann gibt es keinen leeren Moment
  const ahead = useMemo(() => !!shots?.length && shotAt(shots, Math.min(length(track), d + 60 + follow.v * 8)) >= 0, [shots, Math.floor(d / 10), follow.v > 0]);
  const second = here && ready, street = gOn || second, darf = !!riders && (PRUEFT || weltstandVon(routeKey) !== 'aus'), welt = mode === 'welt' && darf && !!riders?.length, /* Breit stehen die Werte in jeder Ansicht im Bild, überall gleich */ inPic = !!hud && inset > 0, map = !welt && !(gOn && g.next !== false) && !(street && ahead);
  return <div className={'map scene' + (street ? ' photo' : '') + (inPic ? ' hudon' : '')}>
    {map && <Suspense fallback={null}><MapView track={track} pins={pins} inset={inPic ? 0 : inset} follow={follow} /></Suspense>}
    {welt && <Suspense fallback={null}><World track={track} riders={riders!} inset={inPic ? 0 : inset} sport={sport} lift={false} onFail={() => { setEng(true); setMode('karte'); }} /></Suspense>}
    {!!shots?.length && <Suspense fallback={null}><StreetView track={track} shots={shots} follow={follow} inset={inPic ? 0 : inset} shown={second} onReady={setReady} onFail={() => { setBroken(true); setReady(false); }} /></Suspense>}
    {street1 && <Suspense fallback={null}><GoogleView track={track} follow={follow} inset={inPic ? 0 : inset} shown={gOn} onState={setG} /></Suspense>}
    {(street || welt) && <Mini track={track} pins={pins} d={d} />}
    {inPic && <WorldHud hud={hud!} track={track} d={d} riders={riders ?? []} hints={welt || street} />}
    {inset > 0 && name && routeKey && <Where name={name} routeKey={routeKey} track={track} d={d} />}
    {(can || darf) && <div className="viewctl"><Seg label="Ansicht" value={mode === 'welt' && !darf ? 'karte' : mode} set={v => { setMode(v); setBroken(false); setEng(false); if (v === 'karte') { setReady(false); setG({ on: false, next: null }); } save('ansicht', v); }} items={[['karte', 'Karte'], ...(darf ? [['welt', 'Welt']] : []), ...(can ? [['strasse', 'Straße']] : [])] as [Mode, string][]} />
      {welt && <Welthinweis key={routeKey} k={routeKey} name={name} />}
      {eng && <p role="status">Die 3D-Welt braucht mehr Grafikspeicher, als gerade frei ist. Du siehst die Karte.</p>}
      {mode === 'strasse' && !street && <p role="status">{street1 && !gap ? 'Sucht Straßenbilder.' : !known ? 'Hier gibt es keine Straßenbilder.' : broken || got?.key === routeKey && !got!.shots ? 'Die Straßenbilder laden gerade nicht.' : !got || got.key !== routeKey ? 'Sucht Straßenbilder.' : !got.shots!.length ? 'Für diese Strecke gibt es zu wenige Straßenbilder.' : here ? 'Bilder laden.' : pause(shots!, d)}</p>}</div>}
  </div>;
}

/** Wann nach einer Lücke wieder Bilder kommen */
function pause(shots: Shot[], d: number) {
  const next = shots.find(s => s.d > d), m = next ? next.d - 12 - d : 0;
  if (!next) return 'Bis zum Ziel gibt es keine Bilder mehr.';
  return 'Hier gibt es keine Bilder. ' + (m < 15 ? 'Sie kommen gleich wieder.' : m < 1000 ? `Spätestens in ${Math.ceil(m / 10) * 10} m kommen wieder welche.` : `Spätestens in ${(m / 1000).toFixed(1).replace('.', ',')} km kommen wieder welche.`);
}

/** Kleine Übersicht: wo auf der Strecke man gerade ist */
function Mini({ track, pins, d }: { track: Track; pins: Pin[]; d: number }) {
  const m = useMemo(() => {
    const flat = Math.cos(track.lat[0] * Math.PI / 180), xs = track.lon.map(l => l * flat), ys = track.lat.map(l => -l), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0, k = 100 / Math.max(w, h, 1e-6), dx = (100 - w * k) / 2, dy = (100 - h * k) / 2;
    const put = (lat: number, lon: number) => [(lon * flat - x0) * k + dx, (-lat - y0) * k + dy] as const, n = Math.max(1, Math.floor(track.d.length / 300));
    return { put, line: track.lat.map((la, i) => i % n && i < track.lat.length - 1 ? '' : put(la, track.lon[i]).map(v => v.toFixed(1)).join()).filter(Boolean).join(' ') };
  }, [track]);
  return <svg className="mini" viewBox="-8 -8 116 116" aria-hidden="true" data-d={Math.round(d)}><polyline points={m.line} />{pins.map(p => { const [x, y] = m.put(p.lat, p.lon); return <circle key={p.id} cx={x} cy={y} r={p.me || p.lead ? 6 : 4.5} style={{ fill: p.color }} />; })}</svg>;
}
