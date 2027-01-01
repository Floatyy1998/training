import { lazy, Suspense, useEffect, useMemo, useState, type CSSProperties, memo } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { belt, clicker, hasBluetooth, strap, trainer } from '../lib/ble';
import { RATIOS } from '../lib/gears';
import { account, classics, failText, GROUPS, petNow, toInfo, type RouteDoc } from '../lib/data';
import { at, interp, length } from '../lib/geo';
import { easing } from '../lib/pace';
import { km, num, pace, time } from '../lib/format';
import { gradeColor, zoneColor } from '../lib/metrics';
import { DEMO_SPEED, session, type Result, type Sport } from '../lib/session';
import { useStore } from '../lib/store';
import { totalTime } from '../lib/workouts';
import { zoneWorkout } from '../lib/zones';
import { CATS } from '../lib/library';
import { Load } from '../components/Load';
import { keepZone, ZoneSetup } from '../components/ZoneSetup';
import { RideProfile } from '../components/RideProfile';
import { Dark } from '../components/Dark';
import { DebugBox } from '../components/DebugBox';
import { Gear } from '../components/Gear';
import { Intensity } from '../components/Intensity';
import { Profile, type Runner } from '../components/Profile';
import { Plan } from '../components/Plan';
import { Confirm, Fig, Finish, Icon, Note, Seg, useLoad } from '../components/ui';
import type { Pin } from '../components/MapView';
import Scene from '../components/Scene';
import { Werte, type Hud } from '../components/WorldHud';
import type { Rider } from '../components/welt/World'; import { gastLook, lookVon } from '../lib/look';
import { Where } from '../components/Where';
import { PetPick } from '../components/PetPick';
import { PulseFigs, ZoneNow } from '../components/HrZones';

export function Ride() {
  const s = useStore(session);
  if (s.status !== 'idle') return <Cockpit />;
  return <>{s.result ? <Summary /> : s.held ? <Resume /> : <Setup />}<DebugBox /></>;
}

/** Was zwischen Seite und Gerät passiert ist, zum Weitergeben bei Problemen */
function Protocol({ log }: { log: string[] }) {
  const [copied, setCopied] = useState(false);
  return <details className="proto"><summary>Protokoll für die Fehlersuche</summary><pre>{log.join('\n')}</pre><button className="btn small" onClick={() => navigator.clipboard.writeText(log.join('\n')).then(() => setCopied(true), () => {})}>{copied ? 'Kopiert' : 'Protokoll kopieren'}</button></details>;
}
function DeviceRow({ d, name, hint, other }: { d: typeof trainer | typeof belt | typeof strap | typeof clicker; name: string; hint: string; other?: boolean }) {
  useStore(d as typeof trainer);
  // Beim Pulsgurt gleich den gemessenen Wert zeigen, daran sieht man, dass etwas Richtiges aufgezeichnet wird
  const beat = d === strap && d.state === 'on' ? strap.bpm : undefined;
  return <li className="device" data-state={d.state}><div className="devrow"><i /><div><b>{name}</b><small>{d.state === 'off' ? hint : d.text}</small></div>
    {beat !== undefined && <span className="beat" role="status" aria-label={beat ? `Puls ${beat}` : 'Kein Pulssignal'}>{beat ? <><strong>{beat}</strong><small>Schläge/min</small></> : <small>Kein Signal</small>}</span>}
    {d.state === 'off' ? <button className="btn main" disabled={!hasBluetooth()} onClick={() => d.connect()}>Verbinden</button> : <button className="btn" disabled={d.state === 'busy'} onClick={() => d.disconnect()}>Trennen</button>}</div>
    {d.state === 'off' && other && hasBluetooth() && <button className="link" onClick={() => d.connect(true)}>Nicht in der Liste? Alle Geräte zeigen</button>}
    <Note bad>{d.error}</Note>
    {d.error && d.log.length > 2 && <Protocol log={d.log} />}</li>;
}

/** Virtuelle Schaltung: einschalten und, wenn vorhanden, den Zwift Click verbinden */
function Gears() {
  const s = useStore(session); useStore(clicker);
  return <div className="gearset"><label className="check"><input type="checkbox" checked={s.gears} onChange={e => s.setGears(e.target.checked)} /><span><b>Virtuell schalten</b><small>{RATIOS.length} Gänge, die der Trainer nachbildet. Leg am Rad einen mittleren Gang mit gerader Kette ein und lass ihn so. Bei festen Watt ist die Schaltung aus.</small></span></label>
    {s.gears && <><ul className="devices"><DeviceRow d={clicker} name="Zwift Click" hint="Fernbedienung, geht auch ohne" other /></ul>
      {clicker.state === 'on' ? <p role="status">{clicker.last === null ? 'Drück zum Ausprobieren eine Taste am Click.' : clicker.last > 0 ? 'Schwerer kommt an.' : 'Leichter kommt an.'}</p> : <p className="dim">Ohne Click schaltest du auf dem Bildschirm oder mit den Pfeiltasten hoch und runter.</p>}
      <details><summary>Welcher Click funktioniert?</summary><p>Der erste Click mit Plus und Minus. Beim Click V2 der rechte: Plus schaltet schwerer, B leichter. Den linken sperrt Zwift für andere Apps.</p><p>Schließ Zwift und die Companion-App und drück eine Taste am Click, damit er aufwacht. Dann tippe auf „Verbinden“.</p></details></>}</div>;
}

/** Hinweis, wenn das Band nicht gehorcht, und ein Knopf zum Anhalten, solange es ohne Training läuft */
function BeltStop() {
  useStore(belt);
  return <>{belt.warn && <Note bad>{belt.warn}</Note>}{belt.state === 'on' && belt.canDrive && belt.rolling && <button className="btn big danger" onClick={() => belt.halt()}>Laufband anhalten</button>}</>;
}
const EASE = [['0', 'Aus'], ['2', 'Leicht'], ['4', 'Mittel'], ['6', 'Stark']] as [string, string][];
function BeltSetup() {
  const s = useStore(session), p = s.settings.pace, set = (v: number) => s.setSettings({ pace: Math.round(Math.min(belt.maxV, Math.max(belt.minV, v)) * 10) / 10 }); useStore(belt);
  return <div className="beltset">
    {belt.canSpeed && <><div className="field">Tempo nach dem Start<Stepper v={`${num(p, 1)} km/h`} name="km/h" steps={[-.5, -.1, .1, .5]} go={x => set(p + x)} /></div>
      <div className="field">Bergauf langsamer<Seg label="Bergauf langsamer" value={String(s.settings.ease)} set={v => s.setSettings({ ease: +v })} items={EASE} /><small>{s.settings.ease && s.maxSlope <= 0 ? 'Dein Band bleibt laut Einstellungen flach, also bleibt auch das Tempo gleich.' : s.settings.ease ? `Bei ${num(Math.min(5, s.maxSlope))} % Steigung werden aus ${num(p, 1)} dann ${num(Math.max(belt.minV, p * easing(Math.min(5, s.maxSlope), s.settings.ease)), 1)} km/h. Steiler als dein Band kann, also über ${num(s.maxSlope, s.maxSlope % 1 ? 1 : 0)} %, wird es nicht noch langsamer. Danach geht es zurück auf dein Tempo.` : 'Das Tempo bleibt am Berg gleich.'}</small></div></>}
    <p className="dim">{belt.canDrive ? (belt.ownTimer ? 'Beim Loslaufen startet Rampe das Band, es zählt selbst herunter.' : 'Beim Loslaufen zählt Rampe von drei herunter und startet das Band.') + ' Pause und Beenden halten es an. Trag den Sicherheitsclip.' : 'Starten und anhalten musst du dieses Laufband am Gerät.'}</p>
    <BeltStop /></div>;
}

/** Jeden Tag vier andere Strecken. Nur auf breiten Bildschirmen und nur einmal gezeichnet, sonst bremst jede Meldung vom Gerät */
const Ideas = memo(({ sport }: { sport: Sport }) => {
  const l = classics.filter(c => c.sport === sport), n = Math.floor(Date.now() / 864e5) * 4;
  return <div className="quick"><h3>Vorschläge für heute</h3>{[0, 1, 2, 3].map(i => l[(n + i) % l.length]).map(r => <button key={r.key} type="button" onClick={() => session.setRoute(toInfo(r))}><span><b>{r.name}</b><small>{km(r.len)} km, {num(r.up)} Hm</small></span><Profile track={toInfo(r).track} /></button>)}</div>;
});

function Setup() {
  const wide = useWide(1500);
  const s = useStore(session), a = useStore(account), [params, setParams] = useSearchParams(), bike = s.sport === 'bike', dev = bike ? trainer : belt;
  useStore(dev as typeof trainer); useStore(strap); const wk = s.workout, zone = wk?.pulse, lack = [zone && !s.settings.hrMax && 'deine maximale Herzfrequenz', (zone || wk?.test === 'puls') && strap.state !== 'on' && 'der Pulsgurt'].filter(Boolean);
  const wanted = params.get('strecke'), plan = params.get('training'), [err, setErr] = useState('');
  const own = useLoad(async () => a.uid ? [...await account.myRoutes(), ...await account.friendRoutes()] : [], [a.uid, a.friends.length]);
  useEffect(() => {
    if (!wanted) return; let on = true;
    account.route(wanted).then(r => { if (!on) return; if (r) { /* Ohne Wunsch gilt die Sportart, für die die Strecke gedacht ist. Die Streckenseite gibt den Wunsch mit (&sport=run), dann geht auch ein Pass zu Fuß */ const w = params.get('sport'), sp: Sport = w === 'bike' || w === 'run' ? w : r.sport; if (sp !== session.sport) session.setSport(sp); session.setRoute(toInfo(r)); } else setErr(a.uid ? 'Diese Strecke gibt es nicht mehr.' : 'Melde dich an, um diese Strecke zu öffnen.'); setParams({}, { replace: true }); }, e => on && setErr(failText(e)));
    return () => { on = false; };
  }, [wanted]);
  useEffect(() => { if (!plan) return; const w = a.workouts.find(x => x.id === plan); if (w) { session.choose(w, 'bike'); setParams({}, { replace: true }); } }, [plan, a.workouts]);
  const all: RouteDoc[] = [...(own.v ?? []), ...classics], key = s.route?.key, gedacht = all.find(r => r.key === key)?.sport, andere: Sport = s.sport === 'bike' ? 'run' : 'bike';
  const pick = (k: string) => { const r = all.find(x => x.key === k); s.setRoute(r ? toInfo(r) : null); };
  const times = useLoad(() => a.uid && key ? account.times(key, s.sport) : Promise.resolve([]), [a.uid, key, s.sport, a.friends.length]);
  const [ghostId, setGhostId] = useState(''); useEffect(() => setGhostId(''), [key, s.sport]);
  const ghost = async (id: string) => {
    setGhostId(id); const t = times.v?.find(x => x.id === id); if (!t) return s.setGhost(null);
    const d = await account.activity(t.uid, t.id).catch(() => null), p = a.who(t.uid);
    if (d?.series) s.setGhost({ name: t.uid === a.uid ? 'Deine Bestzeit' : p.name, color: p.color, t: d.series.t, d: d.series.d, dur: t.dur });
  };
  return <main className="page setup"><h1>Losfahren</h1>
    <Seg<Sport> label="Sportart" value={s.sport} set={v => s.setSport(v)} items={[['bike', <><Icon n="bike" />Rad</>], ['run', <><Icon n="run" />Laufen</>]]} />
    <div className="setupgrid">
      <section><h2>Geräte</h2>
        {!hasBluetooth() && <Note>Dieser Browser kann kein Bluetooth. Öffne die Seite am Computer oder auf Android in Chrome oder Edge, am iPhone in der App Bluefy. Die Vorführung funktioniert überall.</Note>}
        <Link to="/bildschirm" className="bridge"><b>PC ohne Bluetooth?</b> Das Handy verbindet die Geräte, der PC zeigt die Karte.</Link>
        <ul className="devices">{bike ? <DeviceRow key="t" d={trainer} name="Radtrainer" hint="KICKR und andere mit FTMS" other /> : <DeviceRow key="b" d={belt} name="Laufband" hint="Merach und andere mit FTMS" other />}<DeviceRow key="h" d={strap} name="Pulsgurt" hint="Gurt, Armband oder Apple Watch" other /></ul>
        <details><summary>Apple Watch als Pulsgurt nutzen</summary><ol><li>Lade auf iPhone und Watch eine App, die den Puls weitersendet, zum Beispiel HeartCast.</li><li>Starte sie auf beiden und beginne dort das Senden.</li><li>Tippe am Computer oder an einem anderen Handy bei „Pulsgurt“ auf „Verbinden“ und wähle dein iPhone aus.</li></ol><p className="dim">Auf demselben iPhone geht das nicht, denn es kann sich nicht mit sich selbst verbinden. Dort brauchst du einen Pulsgurt oder ein Armband mit Bluetooth.</p></details>
        {bike && <Gears />}
        {!bike && belt.state === 'on' && <label className="check"><input type="checkbox" checked={belt.following} disabled={!belt.canIncline || belt.demo} onChange={e => belt.setAuto(e.target.checked)} /><span><b>Neigung automatisch nachführen</b><small>{belt.canIncline ? `Das Band hebt und senkt sich von ${num(belt.minInc)} bis ${num(belt.maxInc)} %. ` : 'Die Neigung lässt sich bei deinem Laufband nicht steuern. Stell sie am Gerät nach, die Steigung steht groß auf dem Bildschirm.'}{!belt.canIncline && ` Kalorien rechnet Rampe mit höchstens ${num(s.settings.maxInc)} %. Das änderst du in den Einstellungen.`}</small></span></label>}
        {!bike && belt.state === 'on' && !belt.demo && <BeltSetup />}
        <p className="dim">Schließ vorher Zwift, die Wahoo-App und andere Tabs. Ein Gerät kann nur mit einer App verbunden sein.</p>
      </section>
      <section><h2>Strecke</h2>
        <label className="field">Strecke wählen<select value={key ?? ''} onChange={e => pick(e.target.value)}><option value="">Ohne Strecke</option>
          {key && !all.some(r => r.key === key) && <option value={key}>{s.route!.name}</option>}
          {!!own.v?.length && <optgroup label="Von dir und deinen Freunden">{own.v.map(r => <option key={r.key} value={r.key}>{r.name}, {km(r.len)} km</option>)}</optgroup>}
          {GROUPS.map(g => ({ g, l: classics.filter(c => c.sport === s.sport && c.group === g) })).filter(x => x.l.length).map(x => <optgroup key={x.g} label={x.g}>{x.l.map(r => <option key={r.key} value={r.key}>{r.name}, {km(r.len)} km</option>)}</optgroup>)}
          {GROUPS.map(g => ({ g, l: classics.filter(c => c.sport === andere && c.group === g) })).filter(x => x.l.length).map(x => <optgroup key={'a' + x.g} label={(andere === 'bike' ? 'Radstrecken: ' : 'Laufstrecken: ') + x.g}>{x.l.map(r => <option key={r.key} value={r.key}>{r.name}, {km(r.len)} km</option>)}</optgroup>)}</select></label>
        {gedacht && gedacht !== s.sport && <p className="dim fremdsport">{gedacht === 'bike' ? 'Diese Strecke ist fürs Rad gedacht. Zu Fuß bist du oft auf der Fahrbahn unterwegs.' : 'Diese Strecke ist fürs Laufen gedacht. Mit dem Rad geht es auch über Fußwege und Treppen.'}</p>}
        <Note bad>{err}</Note>
        {s.route && <Profile track={s.route.track} className="mid" />}
        <Link to="/strecken">GPX hochladen oder Strecken ansehen</Link>
        {!s.route && wide && <Ideas sport={s.sport} />}
        {s.route && !!times.v?.length && <label className="field">Gegen wen?<select value={ghostId} onChange={e => ghost(e.target.value)}><option value="">Ohne Gegner</option>{times.v.map(t => <option key={t.id} value={t.id}>{t.uid === a.uid ? 'Deine Bestzeit' : a.who(t.uid).name}, {time(t.dur)}</option>)}</select></label>}
        {s.route && bike && <label className="field">Steigung am Trainer: {s.settings.feel} %<input type="range" min="0" max="100" step="10" value={s.settings.feel} onChange={e => s.setSettings({ feel: +e.target.value })} /><small>Weniger heißt leichter treten. Dein Tempo auf der Strecke bleibt echt.</small></label>}
      </section>
      <section><h2>Training</h2>
        {!wk ? <><p className="dim">Ohne Training fährst du frei{s.route && ' auf deiner Strecke'}.</p><Link className="btn" to={bike ? '/trainings' : '/trainings/zonen'}>{bike ? 'Training aussuchen' : 'Zonentraining aussuchen'}</Link>{bike && <div className="quick"><h3>Direkt zu einer Kategorie</h3>{CATS.filter(c => c.pct).map(c => <Link key={c.id} to={'/trainings/' + c.id}><i style={{ background: c.color }} /><span><b>{c.name}</b><small>{c.line}</small></span></Link>)}</div>}</> : <div className="chosen"><h3>{wk.name}<small>{time(totalTime(s.plan))}</small></h3>
          {zone ? <><ZoneSetup sport={s.sport} zone={zone.zone} min={zone.min} set={m => { keepZone(zone.zone, m); s.setWorkout({ ...zoneWorkout(zone.zone, m), scale: wk.scale }); }} scale={wk.scale ?? 100} setScale={scale => s.setWorkout({ ...wk, scale })} />{(!bike && belt.state === 'on' && !belt.canSpeed || s.route) && <p className="dim">{!bike && belt.state === 'on' && !belt.canSpeed && 'Dein Band lässt sich nicht steuern, deshalb sagt dir Rampe, wann du langsamer werden sollst. '}{s.route && 'Ist die Strecke vorher zu Ende, endet auch das Training.'}</p>}</>
            : <><Plan steps={s.plan} ftp={s.settings.ftp} /><Intensity v={wk.scale ?? 100} set={scale => s.setWorkout({ ...wk, scale })} free={s.plan.some(z => z.free)} /><p className="dim">{wk.test ? s.route ? 'Fahr den Test besser ohne Strecke, sonst stört die Steigung.' : 'Nach dem Test siehst du gleich dein Ergebnis.' : `Der Trainer hält die Watt des Plans. ${s.route ? 'Die Steigung bestimmt dann nur dein Tempo, nicht den Widerstand.' : ''}`}</p></>}
          <div className="row"><Link className="btn small" to="/trainings">Anderes Training</Link><button className="btn small" onClick={() => s.setWorkout(null)}>Ohne Training</button></div></div>}</section>
    </div>
    <PetPick />
    <div className="startbar"><button className="btn main huge" disabled={dev.state !== 'on' || !!wanted || lack.length > 0} onClick={() => s.begin()}>{bike ? 'Losfahren' : 'Loslaufen'}</button>
      <button className="btn huge" onClick={() => s.begin(true)} disabled={dev.state === 'on' || !!wanted || !!zone && !s.settings.hrMax}>Vorführung starten</button>
      <p className="dim">{wanted ? 'Die Strecke lädt noch.' : dev.state === 'on' ? lack.length ? `Für dieses Training fehlt noch ${lack.join(' und ')}.` : 'Alles bereit.' : `Zum Start fehlt noch ${bike ? 'der Radtrainer' : 'das Laufband'}. Die Vorführung zeigt alles ohne Gerät, ${DEMO_SPEED}-mal so schnell.`}</p></div>
  </main>;
}

/** Nach Neuladen oder Absturz: an derselben Stelle weitermachen, speichern oder verwerfen */
function Resume() {
  const s = useStore(session), a = useStore(account), h = s.held!, m = h.meta, bike = m.sport === 'bike', dev = bike ? trainer : belt; useStore(dev as typeof trainer);
  const [err, setErr] = useState(''), go = bike ? 'Weiterfahren' : 'Weiterlaufen', key = m.route?.key, need = !!key && !h.track, fresh = s.heldFresh;
  useEffect(() => {
    if (!need) return; let on = true; setErr('');
    account.route(key!).then(r => { if (!on) return; if (r) session.setHeldTrack(toInfo(r).track); else setErr(a.uid ? 'Die Strecke gibt es nicht mehr. Du kannst das Training noch speichern.' : 'Melde dich an, damit die Strecke wieder geladen wird.'); }, e => on && setErr(failText(e)));
    return () => { on = false; };
  }, [key, need, a.uid]);
  const pace = m.base ?? s.settings.pace;
  return <main className="page mid setup resume"><h1>{fresh ? go + '?' : 'Unterbrochenes Training'}</h1>
    <p>{m.route ? <>Dein Training auf <b>{m.route.name}</b> wurde unterbrochen.</> : 'Dein Training wurde unterbrochen.'} {fresh ? 'Mach an derselben Stelle weiter, es bleibt ein einziges Training.' : 'Es ist zu lange her, um weiterzumachen. Speichern kannst du es noch.'}</p>
    {h.track && <Profile track={h.track} pos={m.dist - (m.laps ?? 0) * length(h.track)} className="mid" />}
    <dl className="figs wide"><Fig k="Zeit" v={time(m.elapsed)} /><Fig k="Strecke" v={km(m.dist, 2)} u={h.track ? `von ${km(length(h.track))} km` : 'km'} /><Fig k="Bergauf" v={num(m.up)} u="m" /><Fig k="Energie" v={num(m.kcal)} u="kcal" /></dl>
    <Note bad>{err}</Note>
    {fresh && <><ul className="devices">{bike ? <DeviceRow key="t" d={trainer} name="Radtrainer" hint="Nach dem Neuladen neu verbinden" other /> : <DeviceRow key="b" d={belt} name="Laufband" hint="Nach dem Neuladen neu verbinden" other />}<DeviceRow key="h" d={strap} name="Pulsgurt" hint="Nur wenn du einen trägst" other /></ul>
      {!bike && <><p className="dim">{belt.state !== 'on' ? 'Läuft das Band noch, halte es am Gerät an oder verbinde es wieder.' : belt.rolling ? 'Dein Band läuft noch. Die Zeit zählt weiter, sobald du auf „Weiterlaufen“ tippst.' : belt.canDrive ? `Beim Weiterlaufen startet das Band wieder${belt.canSpeed ? ` und geht langsam auf ${num(pace, 1)} km/h` : ''}. Trag den Sicherheitsclip.` : 'Starte das Band am Gerät, dann läuft die Zeit weiter.'}</p><BeltStop /></>}</>}
    {fresh && <div className="startbar"><button className="btn main huge" disabled={dev.state !== 'on' || !s.heldReady} onClick={() => s.continueHeld()}>{go}</button></div>}
    <div className="row"><button className={'btn big' + (fresh ? '' : ' main')} onClick={() => s.keepHeld()}>Beenden und speichern</button><Confirm className="btn big" ask="Wirklich verwerfen?" run={() => s.dropHeld()}>Verwerfen</Confirm></div>
  </main>;
}

/** Breiter Bildschirm: Werte liegen als Tafel über der Karte */
function useWide(from = 901) { const q = `(min-width: ${from}px)`, [on, set] = useState(() => matchMedia(q).matches); useEffect(() => { const m = matchMedia(q), f = () => set(m.matches); m.addEventListener('change', f); return () => m.removeEventListener('change', f); }, []); return on; }
function Cockpit() {
  const s = useStore(session), a = useStore(account), nav = useNavigate(); useStore(trainer); useStore(belt); useStore(clicker);
  const [msg, setMsg] = useState('');
  const bike = s.sport === 'bike', dev = bike ? trainer : belt, w = s.shownPower, c = s.cadence, target = s.target, t = s.route?.track;
  const color = target !== null ? zoneColor(target, s.settings.ftp) : gradeColor(s.grade), gap = s.ghostGap, climb = t ? s.climb : null;
  const mates = a.liveNow.filter(l => s.route && l.routeKey === s.route.key && l.sport === s.sport).map(l => { const g = a.where(l, s.total); return { d: g.d, v: l.still ? 0 : g.v, p: a.who(l.uid), pet: l.pet, look: l.look }; });
  const runners: Runner[] = [...(s.ghost ? [{ d: s.ghostDist, color: s.ghost.color, name: s.ghost.name }] : []), ...mates.map(m => ({ d: m.d, color: m.p.color, name: m.p.name }))];
  const pins: Pin[] = t ? [...(s.ghost ? [{ id: 'ghost', ...at(t, s.ghostDist), color: s.ghost.color, name: s.ghost.name, ghost: true }] : []), ...mates.map(m => ({ id: m.p.uid, ...at(t, m.d), color: m.p.color, name: m.p.name })), { id: 'me', ...at(t, s.pos), color: '#d5dce8', name: 'Du', me: true, icon: s.sport }] : [];
  const moving = s.status === 'running' && !(s.demo && Date.now() < s.wartetBis) && !s.autoPaused && dev.state === 'on' ? s.v * (s.demo ? DEMO_SPEED : 1) : 0;
  const riders: Rider[] = [...(s.ghost ? [{ id: 'ghost', d: s.ghostDist, color: s.ghost.color, name: s.ghost.name, sport: s.sport, ghost: true, look: s.ghost.name === 'Deine Bestzeit' ? a.profile?.look : a.friends.find(f => f.name === s.ghost!.name && f.color === s.ghost!.color)?.look }] : []), ...mates.map(m => ({ id: m.p.uid, d: m.d, v: m.v, color: m.p.color, name: m.p.name, sport: s.sport, pet: m.pet, look: m.look ?? lookVon(m.p) })), { id: 'me', ...(petNow() ? { pet: petNow() } : {}), d: s.pos, v: moving, color: a.profile?.color ?? '#d5dce8', name: 'Du', sport: s.sport, me: true, look: a.profile ? lookVon(a.profile) : gastLook(), cad: bike && moving ? c : null }];
  const wide = useWide(), [dark, setDark] = useState(false); useEffect(() => { scrollTo(0, 0); }, []);
  const st = s.now;
  const most = bike ? trainer.maxG : s.maxSlope, over = !!t && (bike || most > 0) && !s.demo && dev.state === 'on' && (bike ? s.load : s.grade) > most + .5 && !(bike && target !== null), wantInc = !bike && t ? Math.round(Math.max(0, Math.min(most, s.grade)) * 2) / 2 : null, setInc = belt.incline;
  useEffect(() => { const f = (e: KeyboardEvent) => { if ((e.target as HTMLElement).closest('input,select,textarea,button')) return; if (e.key === ' ') { e.preventDefault(); s.status === 'paused' ? s.resume() : s.pause(); } if (bike && s.shifted !== null && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); s.shift(e.key === 'ArrowUp' ? 1 : -1); } else if (bike && s.mode === 'erg' && !s.steps.length && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) { e.preventDefault(); s.setErg(s.erg + (e.key === 'ArrowUp' ? 5 : -5)); } }; addEventListener('keydown', f); return () => removeEventListener('keydown', f); }, [bike]);
  const shifter = s.shifted !== null && <div className="manual"><div className="shifter"><button className="btn big" disabled={s.gear <= 1} onClick={() => s.shift(-1)}>Leichter</button><output>Gang {s.gear}</output><button className="btn big" disabled={s.gear >= RATIOS.length} onClick={() => s.shift(1)}>Schwerer</button></div></div> || bike && s.gears && <div className="manual"><span className="dim">Schaltung aus, dein Trainer hält die Watt.</span></div>;
  const manual = <>
      {bike && st && s.workout?.pulse && <div className="manual"><Stepper v={`${st.w} W`} name="Watt" steps={[-10, -5, 5, 10]} go={x => s.addWatts(x)} /><span className="dim">Startwert, der Puls regelt darunter</span></div>}
      {bike && !t && st?.free && <div className="manual"><Stepper v={`${num(s.manual, 1)} %`} name="Prozent" steps={[-1, -.5, .5, 1]} go={x => s.setManual(s.manual + x)} /><span className="dim">Mehr Steigung heißt mehr Widerstand</span></div>}
      {bike && !st && <div className="manual">{(!t || s.mode === 'erg') && <Seg label="Widerstand" value={s.mode} set={v => s.setMode(v)} items={[['grade', t ? 'Strecke' : 'Steigung'], ['erg', 'Feste Watt']]} />}{t && s.mode === 'grade' && <button className="btn small" onClick={() => s.setMode('erg')}>Feste Watt halten</button>}
        {s.mode === 'erg' ? <Stepper v={`${s.erg} W`} name="Watt" steps={[-10, -5, 5, 10]} go={x => s.setErg(s.erg + x)} /> : !t && <Stepper v={`${num(s.manual, 1)} %`} name="Prozent" steps={[-1, -.5, .5, 1]} go={x => s.setManual(s.manual + x)} />}</div>}
      {!bike && belt.canSpeed && !s.demo && <div className="manual"><Stepper v={`${num(belt.base ?? s.settings.pace, 1)} km/h`} name="km/h" steps={[-.5, -.1, .1, .5]} go={x => belt.setBase((belt.base ?? s.settings.pace) + x)} /><button className="btn small" aria-pressed={s.settings.ease > 0} onClick={() => s.setSettings({ ease: s.settings.ease ? 0 : 4 })}>Bergauf langsamer: {s.settings.ease ? 'an' : 'aus'}</button>
        {belt.goal !== null && belt.base !== null && belt.goal < belt.base - .05 && <span className="dim">{s.zoneNote ? 'Gerade' : 'Am Berg gerade'} {num(belt.goal, 1)} km/h</span>}</div>}
      {!bike && belt.canIncline && !s.demo && !(t && belt.following) && <div className="manual"><Stepper v={`${num(belt.tilt ?? belt.incline ?? 0, 1)} %`} name="Prozent Neigung" steps={[-1, -.5, .5, 1]} go={x => belt.setTilt((belt.tilt ?? belt.incline ?? 0) + x)} /><span className="dim">Neigung</span></div>}
      {!bike && <div className="manual"><button className="btn small" onClick={() => setMsg(s.measureStride())}>{s.strideFrom === null ? 'Schrittlänge mit 100 Schritten messen' : '100 Schritte geschafft'}</button><span className="dim" role="status">{msg || `Schrittlänge ${s.settings.stride} cm`}</span></div>}
  </>;
  const hud: Hud = { sport: s.sport, w, target, v: s.v, cad: c, hr: s.hr, grade: s.grade, gear: s.shifted, steps: s.stepCount, kcal: s.kcal, plan: s.planNow };
  const eyes = a.eyes;
return <main className={'cockpit' + (t ? '' : ' nomap')}>{eyes.length > 0 && <p className="eyes" role="status"><i aria-hidden="true" />{eyes.length === 1 ? `${eyes[0].name} schaut zu` : eyes.length === 2 ? `${eyes[0].name} und ${eyes[1].name} schauen zu` : `${eyes.length} schauen zu`}</p>}
    {s.count > 0 && <div className="count" role="alert"><p>Das Laufband startet gleich</p><strong key={s.count}>{s.count}</strong>{belt.canSpeed && <p>Es geht langsam auf {num(belt.base ?? s.settings.pace, 1)} km/h.</p>}<button className="btn big" autoFocus onClick={() => s.pause()}>Abbrechen</button></div>}
    <section className="field-main" style={{ '--c': color } as CSSProperties}>
      <div className="wedge" style={{ height: Math.min(60, Math.max(0, s.grade) * 4) + '%' }} aria-hidden="true" />
      {t && <Werte hud={hud} fest />}
      <div className="lead"><h2>{bike ? 'Watt' : 'Tempo'}</h2><strong>{bike ? w ?? '–' : belt.speed !== null ? num(s.v * 3.6, 1) : '–'}</strong>{bike ? target !== null ? <p>Ziel {target} Watt</p> : s.shifted !== null && <Gear gear={s.shifted} /> : <p>{pace(s.v)} pro Kilometer</p>}<ZoneNow hr={s.hr} /></div>
      <div className="trio"><div><h2>Steigung</h2><b>{num(s.grade, 1)} %</b></div>{bike ? <><div><h2>Trittfrequenz</h2><b>{c === null ? '–' : Math.round(c)}</b></div><div><h2>km/h</h2><b>{num(s.v * 3.6, 1)}</b></div></> : <div><h2>Schritte ca.</h2><b>{num(s.stepCount)}</b></div>}<div><h2>kcal</h2><b>{num(s.kcal)}</b></div>{s.hr !== null && <div><h2>Puls</h2><b>{s.hr}</b></div>}</div>
      {wantInc !== null && !belt.following && dev.state === 'on' && setInc !== null && Math.abs(wantInc - setInc) >= .5 && <p className="todo">Stell das Band auf <b>{num(wantInc, 1)} %</b></p>}
      {over && <p className="todo">{s.shifted !== null ? 'Mehr Widerstand schafft dein Trainer nicht. Schalte leichter.' : `${bike ? 'Dein Trainer' : 'Dein Band'} schafft höchstens ${num(most)} %`}</p>}
    </section>
    {dark && <Dark close={() => setDark(false)} />}
    {t && dark && <div className="map" />}{t && !dark && <Scene name={s.route!.name} routeKey={s.route!.key} track={t} pins={pins} inset={wide ? 380 : 0} follow={{ d: s.pos, v: moving }} riders={riders} sport={s.sport} hud={hud} />}
    <section className="under">
      <DebugBox small />
      {!wide && shifter}
      {t && !wide && !dark && <Where name={s.route!.name} routeKey={s.route!.key} track={t} d={s.pos} />}
      {(dev.state !== 'on' || bike && s.gears && clicker.state === 'busy' || s.autoPaused || s.status === 'paused' || trainer.error || trainer.taken || belt.error || belt.warn || s.demo) && <div className="notes">
        {s.demo && <span>Vorführung, {DEMO_SPEED}-mal so schnell. Wird nicht gespeichert.</span>}
        {dev.state !== 'on' && <span className="bad">{dev.text}. Die Zeit steht, bis die Verbindung wieder da ist.</span>}
        {s.status === 'paused' ? <span>Pause</span> : s.autoPaused && dev.state === 'on' && <span>{bike ? 'Tritt los, dann läuft die Zeit.' : belt.starting ? belt.ownTimer ? 'Das Band zählt herunter und läuft gleich los.' : 'Das Band läuft gleich los.' : 'Sobald das Band läuft, läuft die Zeit.'}</span>}
        {!bike && s.status === 'running' && s.autoPaused && !s.count && !belt.starting && belt.needsStart && <button className="btn small main" onClick={() => s.launch()}>Band starten</button>}
        {!bike && belt.warn && <span className="bad">{belt.warn}</span>}
        {bike && trainer.taken && <span className="bad">Eine andere App steuert den Trainer. Schließ sie, dann übernimmt Rampe wieder.</span>}
        {s.shifted !== null && clicker.state === 'busy' && <span>Der Click schläft. Drück eine Taste daran, dann verbindet er sich wieder.</span>}
        {bike && trainer.error && <><span className="bad">{trainer.error}</span>{trainer.log.length > 2 && <Protocol log={trainer.log} />}</>}{!bike && belt.error && <span className="bad">{belt.error}</span>}{!bike && belt.error && belt.log.length > 2 && <details className="proto"><summary>Protokoll</summary><pre>{belt.log.join('\n')}</pre></details>}</div>}
      {st && <div className="step"><b>{st.name}{bike && target !== null && `, ${target} Watt`}</b><strong>{time(Math.ceil(s.rest))}</strong><span>{s.hint}{!st.ladder && ` Noch ${time(s.workoutLeft)} insgesamt.`}</span><button className="btn small" onClick={() => s.skip()}>{st.ladder ? 'Ich kann nicht mehr' : 'Überspringen'}</button><Plan steps={s.steps} ftp={bike ? s.settings.ftp : 150} line={bike} pos={totalTime(s.steps.slice(0, s.step)) + st.s - s.rest} /></div>}
      {t && <RideProfile track={t} pos={s.pos} others={runners}>{climb && (s.pos >= climb.from ? <span><b>Anstieg:</b> noch {km(climb.to - s.pos)} km und {num(interp(t.d, t.ele, climb.to) - s.ele)} Höhenmeter, im Schnitt {num(climb.avg, 1)} %</span> : <span><b>Nächster Anstieg</b> in {km(climb.from - s.pos)} km: {km(climb.to - climb.from)} km mit {num(climb.avg, 1)} %</span>)}
          {gap !== null && s.ghost && <span className="gap"><b>{gap >= 0 ? '−' : '+'}{time(Math.abs(gap))}</b> {gap >= 0 ? 'vor' : 'hinter'} {s.ghost.name}</span>}</RideProfile>}
      {!wide && manual}
      <div className="bottom"><dl className="figs"><Fig k="Zeit" v={time(s.elapsed)} /><Fig k="Strecke" v={km(s.dist, 2)} u={t ? s.laps ? `km, Runde ${s.laps + 1}` : `von ${km(s.total)} km` : 'km'} /><Finish left={s.left} demo={s.demo} /><Fig k="Bergauf" v={num(s.up)} u="m" /></dl>
        {wide && shifter}{wide && manual}<div className="row acts">{!wide && <button className="btn big" onClick={() => setDark(true)}>Abdunkeln</button>}{s.status === 'paused' ? <button className="btn main big" onClick={() => s.resume()}>Weiter</button> : <button className="btn big" onClick={() => s.pause()}>Pause</button>}<Confirm className="btn big" ask="Wirklich beenden?" first={bike ? undefined : () => s.pause()} run={() => { s.finish(); nav('/fahren'); }}>Beenden</Confirm></div></div>
    </section>
  </main>;
}
const Stepper = ({ v, name, steps, go }: { v: string; name: string; steps: number[]; go: (d: number) => void }) => <div className="stepper">{steps.slice(0, 2).map(x => <button key={x} className="btn" aria-label={`${num(-x, 1)} ${name} weniger`} onClick={() => go(x)}>−{num(-x, x % 1 ? 1 : 0)}</button>)}<output>{v}</output>{steps.slice(2).map(x => <button key={x} className="btn" aria-label={`${num(x, 1)} ${name} mehr`} onClick={() => go(x)}>+{num(x, x % 1 ? 1 : 0)}</button>)}</div>;

/** Ergebnis eines Leistungstests, mit einem Tipp in die Einstellungen übernommen */
function TestResult({ r }: { r: Result }) {
  const s = useStore(session), t = r.test!, [err, setErr] = useState(''), was = t.ftp ? s.settings.ftp : s.settings.hrMax, now = t.ftp ?? t.hrMax, keep = () => account.saveSettings(t.ftp ? { ftp: t.ftp } : { hrMax: t.hrMax! }).catch(e => setErr(failText(e)));
  return <section className="found"><h2>Dein Ergebnis</h2>{t.figs.length > 0 && <dl className="figs wide">{t.figs.map(f => <Fig key={f.k} k={f.k} v={f.v} u={f.u} />)}</dl>}<p>{t.text}</p><Note bad>{err}</Note>
    {now !== undefined && !r.demo && (was === now ? <p className="dim">{t.ftp ? 'Als FTP übernommen. Alle Trainings rechnen jetzt damit.' : 'Als maximale Herzfrequenz übernommen.'}</p> : <div className="row"><button className="btn main big" onClick={keep}>{t.ftp ? `${now} Watt als FTP übernehmen` : `${now} als Maximalpuls übernehmen`}</button><span className="dim">{was ? `Bisher ${was}${t.ftp ? ' Watt' : ''}` : 'Bisher ist nichts eingetragen'}</span></div>)}</section>;
}
function Summary() {
  const s = useStore(session), a = useStore(account), nav = useNavigate(), r = s.result!, bike = r.sport === 'bike';
  const [name, setName] = useState(r.name), [vis, setVis] = useState(s.settings.vis), [err, setErr] = useState(''), [busy, setBusy] = useState(false);
  const track = useMemo(() => s.route && r.route?.key === s.route.key ? s.route.track : null, []);
  const store = async () => { setBusy(true); setErr(''); try { const id = await account.saveActivity(r, name.trim() || r.name, vis); s.clearResult(); nav(`/sportler/${a.uid}/${id}`); } catch (e) { setErr('Speichern hat nicht geklappt: ' + failText(e) + ' Dein Training bleibt auf diesem Gerät, versuch es gleich noch einmal.'); setBusy(false); } };
  return <main className="page unit"><h1>{r.done ? 'Geschafft!' : 'Training beendet'}</h1>{r.route && <p>{r.done ? `Du hast ${r.route.name} komplett ${bike ? 'gefahren' : 'gelaufen'}.` : `${r.route.name}, ${km(r.dist)} Kilometer weit.`}</p>}
    <div className="split"><div className="rmain">{!bike && !r.demo && <BeltStop />}
    {track && <Profile track={track} pos={r.dist} className="mid" />}
    <dl className="figs wide"><Fig k="Zeit" v={time(r.dur)} /><Fig k="Strecke" v={km(r.dist, 2)} u="km" /><Fig k="Bergauf" v={num(r.up)} u="m" />{bike ? <><Fig k="Leistung" v={r.avgW} u="W" /><Fig k="Gewichtet" v={r.np} u="W" /><Load v={r.tss} /></> : <Fig k="Pro Kilometer" v={pace(r.avgV)} />}<Fig k="Energie" v={num(r.kcal)} u="kcal" /><PulseFigs avg={r.avgHr} max={r.maxHr} /></dl>
    {r.test && <TestResult r={r} />}</div><div className="rmain">
    {r.demo ? <><Note>Das war die Vorführung. Sie wird nicht gespeichert, damit Bestzeiten echt bleiben.</Note><div className="row"><button className="btn main big" onClick={() => { s.clearResult(); }}>Zurück zur Auswahl</button>{!a.user && <Link to="/anmelden" state={{ neu: true }} className="btn big">Konto anlegen</Link>}</div></>
      : !a.user ? <><Note>Melde dich an, um das Training zu speichern. Es bleibt so lange auf diesem Gerät.</Note><div className="row"><Link to="/anmelden" state={{ to: '/fahren' }} className="btn main big">Anmelden und speichern</Link><Confirm className="btn big" ask="Wirklich verwerfen?" run={() => s.clearResult()}>Verwerfen</Confirm></div></>
      : <div className="form"><label>Name<input value={name} maxLength={80} onChange={e => setName(e.target.value)} /></label><Seg label="Sichtbarkeit" value={vis} set={setVis} items={[['friends', 'Freunde sehen es'], ['private', 'Nur ich']]} />
        {r.route?.vis === 'private' && vis === 'friends' && <Note>Deine Strecke ist privat. Freunde sehen Zeit und Werte, aber weder Karte noch Streckenname.</Note>}<Note bad>{err}</Note>
        <div className="row"><button className="btn main big" disabled={busy} onClick={store}>{busy ? 'Speichert' : 'Training speichern'}</button><Confirm className="btn big" ask="Wirklich verwerfen?" run={() => s.clearResult()}>Verwerfen</Confirm></div></div>}</div></div>
  </main>;
}
