import { useEffect, useState, type CSSProperties } from 'react';
import { Werte, type Hud } from '../components/WorldHud';
import { useSearchParams } from 'react-router-dom';
import { LiveList } from '../components/LiveList';
import MapView from '../components/MapView';
import Scene from '../components/Scene'; import { lookVon } from '../lib/look';
import { Where } from '../components/Where';
import { RideProfile } from '../components/RideProfile';
import { Fig, Finish } from '../components/ui';
import { account, toInfo, type Live } from '../lib/data';
import { km, num, pace, time } from '../lib/format';
import { at, length, type Track } from '../lib/geo';
import { gradeColor } from '../lib/metrics';
import { useStore } from '../lib/store';

export function LivePage() {
  const a = useStore(account), live = a.liveNow, [q, setQ] = useSearchParams(), wer = q.get('wer');
  // Ohne Auswahl dem Ersten zuschauen, der auf einer sichtbaren Strecke unterwegs ist
  const l = wer === 'alle' ? undefined : live.find(x => x.uid === wer && x.routeKey) ?? live.find(x => x.routeKey), key = l?.routeKey ?? null;
  const [got, setGot] = useState<{ key: string; name: string; track: Track | null } | null>(null);
  useEffect(() => { if (!key) return; let on = true; a.route(key).then(r => on && setGot({ key, name: r?.name ?? '', track: r ? toInfo(r).track : null }), () => on && setGot({ key, name: '', track: null })); return () => { on = false; }; }, [key]);
  const track = got && got.key === key ? got.track : null, pins = live.filter(x => x.lat !== null && x.lon !== null).map(x => { const p = a.who(x.uid); return { id: x.uid, lat: x.lat!, lon: x.lon!, color: p.color, name: p.name, icon: x.sport }; });
  return <main className="livepage">{l && track ? <Watch l={l} name={got!.name} track={track} /> : <MapView pins={pins} />}
    <aside><h1>Livekarte</h1><LiveList full watch={l && track ? l.uid : null} onWatch={uid => setQ({ wer: uid }, { replace: true })} />
      {l && live.length > 1 && <button className="btn small" onClick={() => setQ({ wer: 'alle' }, { replace: true })}>Alle auf einer Karte</button>}
      <p className="dim">Du siehst Freunde, die gerade trainieren. Wer eine private Strecke fährt, erscheint nur in der Liste. Wem du zuschaust, der sieht beim Training deinen Namen. Ob du selbst live sichtbar bist, stellst du in den Einstellungen ein.</p></aside></main>;
}

/** Zuschauen: dieselbe Ansicht wie beim eigenen Training */
function Watch({ l, name, track }: { l: Live; name: string; track: Track }) {
  const a = useStore(account), [, tick] = useState(0), who = a.who(l.uid), bike = l.sport === 'bike', total = length(track);
  useEffect(() => { const i = setInterval(() => tick(x => x + 1), 250); return () => clearInterval(i); }, []);
  /* Wer zuschaut, wird dem anderen angezeigt */ useEffect(() => a.watch(l.uid), [l.uid]);
  const [wide, setWide] = useState(() => innerWidth > 900); useEffect(() => { const f = () => setWide(innerWidth > 900); addEventListener('resize', f); return () => removeEventListener('resize', f); }, []);
  const g = a.where(l, total), d = g.d, p = at(track, d), age = (Date.now() - l.got) / 1000;
  // Andere auf derselben Strecke fahren im Bild mit
  const mates = a.liveNow.filter(x => x.uid !== l.uid && x.routeKey === l.routeKey).map(x => { const w = a.where(x, total); return { x, p: a.who(x.uid), d: w.d, v: x.still ? 0 : w.v }; });
  const hud: Hud = { sport: l.sport, w: bike ? l.w : null, target: null, v: l.still ? 0 : l.v, hr: null, grade: p.g, gear: null, steps: bike ? undefined : l.steps, note: l.still ? 'Pause' : undefined };
  return <div className="cockpit watch">
    <section className="field-main" style={{ '--c': gradeColor(p.g) } as CSSProperties}><div className="wedge" style={{ height: Math.min(60, Math.max(0, p.g) * 4) + '%' }} aria-hidden="true" />
      <Werte hud={hud} fest /><div className="lead"><h2>{bike ? 'Watt' : 'Tempo'}</h2><strong>{bike ? l.w : num(l.v * 3.6, 1)}</strong><p>{l.still ? 'Macht gerade Pause' : bike ? `${num(l.v * 3.6, 1)} km/h` : `${pace(l.v)} pro Kilometer`}</p></div>
      <div className="trio"><div><h2>Steigung</h2><b>{num(p.g, 1)} %</b></div>{!bike && l.steps !== undefined && <div><h2>Schritte ca.</h2><b>{num(l.steps)}</b></div>}</div></section>
    <Scene name={name} routeKey={l.routeKey} track={track} inset={wide ? 380 : 0} hud={hud} follow={{ d, v: g.v }} sport={l.sport} riders={[...mates.map(m => ({ id: m.x.uid, d: m.d, v: m.v, color: m.p.color, name: m.p.name, sport: m.x.sport, look: m.x.look ?? lookVon(m.p), pet: m.x.pet })), { id: l.uid, ...(l.pet ? { pet: l.pet } : {}), d, v: l.still ? 0 : g.v, color: who.color, name: who.name, sport: l.sport, lead: true, look: l.look ?? lookVon(who) }]} pins={[...mates.map(m => ({ id: m.x.uid, ...at(track, m.d), color: m.p.color, name: m.p.name, icon: m.x.sport })), { id: l.uid, lat: p.lat, lon: p.lon, color: who.color, name: who.name, lead: true, icon: l.sport }]} />
    <section className="under">{!wide && <Where name={name} routeKey={l.routeKey!} track={track} d={d} />}<RideProfile track={track} pos={d} others={mates.map(m => ({ d: m.d, color: m.p.color, name: m.p.name }))} />
      <div className="bottom"><dl className="figs"><Fig k="Zeit" v={time(l.elapsed + (l.still ? 0 : Math.min(20, age)))} /><Fig k="Strecke" v={km(d, 2)} u={`von ${km(total)} km`} /><Finish left={l.left == null ? null : Math.max(1, l.left - (l.still ? 0 : Math.min(20, age)))} />{l.up !== undefined && <Fig k="Bergauf" v={num(l.up)} u="m" />}</dl></div></section>
  </div>;
}
