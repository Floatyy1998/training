import { useMemo, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { account, classics, failText, GROUPS } from '../lib/data';
import { ascent, buildTrack, fillElevation, length, parseGpx, sketch, type Track } from '../lib/geo';
import { km, num } from '../lib/format';
import { session, type Sport } from '../lib/session';
import { useStore } from '../lib/store';
import { goodStreet } from '../lib/street';
import { hatGute, weltstandVon } from '../welt/weltfreigabe';
import { Profile } from '../components/Profile';
import { RouteCard } from '../components/RouteCard';
import { Icon, Note, Seg, useLoad } from '../components/ui';

function Upload() {
  const a = useStore(account), nav = useNavigate(), input = useRef<HTMLInputElement>(null), [over, setOver] = useState(false), [err, setErr] = useState(''), [busy, setBusy] = useState('');
  const [f, setF] = useState<{ track: Track; name: string; sport: Sport; vis: 'private' | 'friends' | 'public'; filled: boolean } | null>(null);
  const read = async (file?: File) => {
    if (!file) return; setErr(''); setF(null); setBusy('Liest die Datei');
    try {
      if (file.size > 40e6) throw new Error('Die Datei ist größer als 40 MB.');
      const g = parseGpx(await file.text()); let pts = g.pts; const filled = pts.filter(p => p[2] !== null).length < pts.length / 2;
      if (filled) { setBusy('Ergänzt die Höhen aus dem Geländemodell'); pts = await fillElevation(pts); }
      const track = buildTrack(pts, 10000, filled ? 60 : undefined); if (length(track) < 200) throw new Error('Die Strecke ist kürzer als 200 Meter.'); if (length(track) > 400000) throw new Error('Die Strecke ist länger als 400 Kilometer.');
      setF({ track, name: (g.name || file.name.replace(/\.[^.]+$/, '')).slice(0, 80), sport: session.sport, vis: 'private', filled });
    } catch (e) { setErr((e as Error).message); }
    setBusy(''); if (input.current) input.current.value = '';
  };
  const keep = async () => { if (!f) return; setBusy('Speichert'); try { nav('/strecken/' + await account.addRoute(f.name.trim() || 'Meine Strecke', f.sport, f.vis, f.track)); } catch (e) { setErr(failText(e)); setBusy(''); } };
  const once = () => { if (!f) return; session.setSport(f.sport); session.setRoute({ key: 'local', name: f.name || 'Meine Strecke', track: f.track, vis: 'private', poly: sketch(f.track) }); nav('/fahren'); };
  return <section className={'drop' + (over ? ' over' : '')} onDragOver={e => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)} onDrop={e => { e.preventDefault(); setOver(false); read(e.dataTransfer.files[0]); }}>
    {!f ? <><div><h2>Eigene Strecke fahren</h2><p>Zieh eine GPX-Datei hierher. Du bekommst sie bei Komoot, Strava, Garmin und den meisten Radcomputern. Fehlen die Höhen, ergänzt Rampe sie.</p></div><button className="btn main big" disabled={!!busy} onClick={() => input.current!.click()}>{busy || 'GPX-Datei wählen'}</button></>
      : <div className="form full"><Profile track={f.track} className="mid" /><p><b>{km(length(f.track))} km</b> mit <b>{num(ascent(f.track.ele))} Höhenmetern</b>, höchster Punkt {num(f.track.ele.reduce((m, e) => Math.max(m, e)))} m, steilste Stelle <b>{num(f.track.g.reduce((m, g) => Math.max(m, g)), 1)} %</b>.{f.filled && ' Die Höhen stammen aus dem Geländemodell.'}</p>
        <label>Name<input value={f.name} maxLength={80} onChange={e => setF({ ...f, name: e.target.value })} /></label>
        <Seg<Sport> label="Sportart" value={f.sport} set={sport => setF({ ...f, sport })} items={[['bike', <><Icon n="bike" />Rad</>], ['run', <><Icon n="run" />Laufen</>]]} />
        {a.user && <><Seg label="Wer sieht die Strecke?" value={f.vis} set={vis => setF({ ...f, vis })} items={[['private', 'Nur ich'], ['friends', 'Freunde'], ['public', 'Alle']]} />{f.vis !== 'private' && <Note>Beginnt die Strecke vor deiner Haustür? Dann sehen andere, wo du wohnst.</Note>}</>}
        <div className="row">{a.user ? <button className="btn main big" disabled={!!busy} onClick={keep}>{busy || 'Strecke speichern'}</button> : <Link className="btn main big" to="/anmelden">Anmelden zum Speichern</Link>}<button className="btn big" onClick={once}>Gleich fahren</button><button className="btn quiet big" onClick={() => setF(null)}>Verwerfen</button></div></div>}
    <Note bad>{err}</Note><input ref={input} type="file" accept=".gpx,.tcx,.xml,application/gpx+xml" hidden onChange={e => read(e.target.files?.[0])} /></section>;
}
type Size = 'any' | 's' | 'm' | 'l';
const SIZE: Record<Size, [number, number]> = { any: [0, Infinity], s: [0, 5000], m: [5000, 12000], l: [12000, Infinity] };
const CONTINENT: Record<string, string> = Object.fromEntries(Object.entries({
  Asien: 'China Indien Indonesien Japan Jordanien Kambodscha Nepal Singapur Südkorea Taiwan Thailand Türkei Vietnam', Afrika: 'Ägypten Kenia Marokko Simbabwe Südafrika Tansania Tunesien',
  Nordamerika: 'Kanada USA', Südamerika: 'Argentinien Bolivien Brasilien Chile Ecuador Kolumbien Peru Uruguay', Australien: 'Australien',
}).flatMap(([c, l]) => l.split(' ').map(x => [x, c])));
const continent = (l: string) => CONTINENT[l] ?? 'Europa', ORDER = ['Europa', 'Asien', 'Afrika', 'Nordamerika', 'Südamerika', 'Australien'];
type Filter = { sport: 'all' | Sport; size: Size; land: string; street: boolean; welt: boolean };
// Bleibt beim Hin und Her zwischen Übersicht und Strecke stehen
let kept: Filter = { sport: 'all', size: 'any', land: '', street: false, welt: false };
export function RoutesPage() {
  const a = useStore(account), [f, setF] = useState(kept), { sport, size, land, street, welt } = f, set = (x: Partial<Filter>) => { kept = { ...f, ...x }; setF(kept); };
  const mine = useLoad(() => a.uid ? account.myRoutes() : Promise.resolve([]), [a.uid]), theirs = useLoad(async () => { if (!a.uid) return []; const l = [...await account.friendRoutes(), ...await account.publicRoutes().catch(() => [])]; await Promise.all(l.map(r => account.person(r.uid!).catch(() => null))); return [...new Map(l.map(r => [r.key, r])).values()]; }, [a.uid, a.friends.length]);
  const fits = useMemo(() => (r: { key: string; sport: Sport; len: number }) => (!street || goodStreet(r.key)) && (!welt || weltstandVon(r.key) === 'gut') && (sport === 'all' || r.sport === sport) && r.len >= SIZE[size][0] && r.len < SIZE[size][1], [sport, size, street, welt]), ok = (r: { key: string; sport: Sport; len: number; land?: string }) => fits(r) && (!land || r.land === land), none = ![mine.v ?? [], theirs.v ?? [], classics].flat().some(ok);
  const lands = [...classics.reduce((m, r) => m.set(r.land!, (m.get(r.land!) ?? 0) + (fits(r) ? 1 : 0)), new Map<string, number>())].filter(([l, n]) => n || l === land).sort((x, y) => x[0].localeCompare(y[0], 'de'));
  return <main className="page"><div className="titlerow"><h1>Strecken</h1><div className="row filters"><select aria-label="Land" value={land} onChange={e => set({ land: e.target.value })}><option value="">Alle Länder</option>{ORDER.map(c => ({ c, l: lands.filter(([l]) => continent(l) === c) })).filter(x => x.l.length).map(x => <optgroup key={x.c} label={x.c}>{x.l.map(([l, n]) => <option key={l} value={l}>{l} ({n})</option>)}</optgroup>)}</select><div className="row"><button className="btn small toggle" type="button" aria-pressed={street} onClick={() => set({ street: !street })}>Mit Straßenansicht</button>{hatGute && <button className="btn small toggle" type="button" aria-pressed={welt} onClick={() => set({ welt: !welt })}>3D-Welt</button>}</div><Seg<Size> label="Länge" value={size} set={size => set({ size })} items={[['any', 'Alle'], ['s', 'bis 5 km'], ['m', '5–12 km'], ['l', 'ab 12 km']]} /><Seg<'all' | Sport> label="Sportart" value={sport} set={sport => set({ sport })} items={[['all', 'Alle'], ['bike', 'Rad'], ['run', 'Zu Fuß']]} /></div></div><Upload />
    {none && <p className="empty">Dazu passt noch keine Strecke. <button className="btn small" onClick={() => set({ sport: 'all', size: 'any', land: '', street: false, welt: false })}>Alle Strecken zeigen</button></p>}
    {!!mine.v?.filter(ok).length && <section><h2>Deine Strecken</h2><div className="rgrid">{mine.v.filter(ok).map(r => <RouteCard key={r.key} r={r} />)}</div></section>}
    {!!theirs.v?.filter(ok).length && <section><h2>Von anderen</h2><div className="rgrid">{theirs.v.filter(ok).map(r => <RouteCard key={r.key} r={r} />)}</div></section>}
    {GROUPS.map(g => ({ g, l: classics.filter(r => ok(r) && r.group === g) })).filter(x => x.l.length).map(x => <section key={x.g}><h2>{x.g}</h2><div className="rgrid">{x.l.map(r => <RouteCard key={r.key} r={r} />)}</div></section>)}</main>;
}
