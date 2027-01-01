import { lazy, Suspense, useEffect, useState, type CSSProperties } from 'react';
import { Link } from 'react-router-dom';
import { account, toInfo, type Mirror } from '../lib/data';
import { at, length, type Track } from '../lib/geo';
import { km, num, pace, time } from '../lib/format';
import { gradeColor, zoneColor } from '../lib/metrics';
import { DEMO_SPEED, session } from '../lib/session';
import { useStore } from '../lib/store';
import { RideProfile } from '../components/RideProfile';
import { Fig, Finish } from '../components/ui';
import Scene from '../components/Scene'; import { Werte } from '../components/WorldHud'; import { lookVon } from '../lib/look';
import { Where } from '../components/Where';
import { ZoneNow } from '../components/HrZones';
import { Gear } from '../components/Gear';

/** Zweiter Bildschirm: zeigt das Training, das auf einem anderen Gerät mit demselben Konto läuft */
export function Screen() {
  const a = useStore(account);
  const [got, setGot] = useState<{ m: Mirror; t: number } | null>(null), [ended, setEnded] = useState(false), [, tick] = useState(0), [track, setTrack] = useState<{ key: string; name: string; track: Track | null } | null>(null);
  useEffect(() => account.watchMirror(m => { setGot(was => { if (was && !m) setEnded(true); return m && { m, t: performance.now() }; }); if (m) setEnded(false); }), []);
  const key = got?.m.routeKey ?? null, on = !!got;
  useEffect(() => { if (!key) return; let go = true; account.route(key).then(r => go && setTrack({ key, name: r?.name ?? '', track: r ? toInfo(r).track : null }), () => go && setTrack({ key, name: '', track: null })); return () => { go = false; }; }, [key]);
  useEffect(() => { if (!on) return; const i = setInterval(() => tick(x => x + 1), 250); return () => clearInterval(i); }, [on]);
  // Der Bildschirm soll beim Training nicht ausgehen
  useEffect(() => { if (!on) return; let lock: WakeLockSentinel | null = null, live = true; const get = () => { if (!document.hidden) navigator.wakeLock?.request('screen').then(l => { if (live) lock = l; else l.release(); }, () => {}); }; get(); document.addEventListener('visibilitychange', get); return () => { live = false; document.removeEventListener('visibilitychange', get); lock?.release().catch(() => {}); }; }, [on]);
  const [wide, setWide] = useState(() => innerWidth > 900); useEffect(() => { const f = () => setWide(innerWidth > 900); addEventListener('resize', f); return () => removeEventListener('resize', f); }, []);
  if (!got) return <main className="page mid"><h1>{ended ? 'Training beendet' : 'Zweiter Bildschirm'}</h1>
    {ended && <p>Speichere es auf dem Handy. Startest du dort ein neues, erscheint es hier von selbst.</p>}
    <p>Das Handy verbindet sich mit Laufband, Trainer und Pulsgurt. Dieser Bildschirm zeigt Karte und Werte.</p>
    <ol className="steps"><li>Öffne auf dem Handy <b>{location.host}</b>, am iPhone in der App Bluefy, unter Android in Chrome.</li><li>Melde dich dort mit demselben Konto an wie hier.</li><li>Wähl auf dem Handy die Strecke, verbinde die Geräte und starte.</li><li>Sperr das Handy nicht. Tippe stattdessen beim Training auf <b>Abdunkeln</b>, dann wird es schwarz und läuft weiter.</li></ol>
    <p role="status"><b>Wartet auf dein Handy.</b> Sobald du startest, erscheint hier die Karte.</p><Link to="/fahren">Doch an diesem Gerät starten</Link></main>;
  const { m, t: since } = got, age = (performance.now() - since) / 1000, bike = m.sport === 'bike', moving = m.status === 'running' && m.rolling && m.linked, lost = age > 15;
  const v = moving && !lost ? m.v * (m.demo ? DEMO_SPEED : 1) : 0, t = track && track.key === key ? track.track : null, total = t ? length(t) : 0, d = Math.min(t ? total : Infinity, m.dist - (m.lap ?? 0) * total + v * Math.min(6, age));
  // Freunde, die gerade dieselbe Strecke fahren oder laufen
  const mates = t ? a.liveNow.filter(l => l.routeKey === key && l.sport === m.sport).map(l => { const g = a.where(l, total); return { d: g.d, v: l.still ? 0 : g.v, p: a.who(l.uid), pet: l.pet, look: l.look }; }) : [];
  const color = m.target !== null ? zoneColor(m.target, session.settings.ftp) : gradeColor(m.grade);
  return <main className={'cockpit mirror' + (t ? '' : ' nomap')}>
    <section className="field-main" style={{ '--c': color } as CSSProperties}><div className="wedge" style={{ height: Math.min(60, Math.max(0, m.grade) * 4) + '%' }} aria-hidden="true" />
      {t && <Werte hud={{ sport: m.sport, w: m.w, target: m.target, v: m.v, cad: m.cad, hr: m.hr, grade: m.grade, gear: m.gear ?? null, steps: m.steps, kcal: m.kcal, plan: m.plan }} fest />}
      <div className="lead"><h2>{bike ? 'Watt' : 'Tempo'}</h2><strong>{bike ? m.w ?? '–' : num(m.v * 3.6, 1)}</strong>{bike ? m.target !== null ? <p>Ziel {m.target} Watt</p> : m.gear && <Gear gear={m.gear} /> : <p>{pace(m.v)} pro Kilometer</p>}<ZoneNow hr={m.hr} /></div>
      <div className="trio"><div><h2>Steigung</h2><b>{num(m.grade, 1)} %</b></div>{bike ? <><div><h2>Trittfrequenz</h2><b>{m.cad ?? '–'}</b></div><div><h2>km/h</h2><b>{num(m.v * 3.6, 1)}</b></div></> : <div><h2>Schritte ca.</h2><b>{num(m.steps)}</b></div>}<div><h2>kcal</h2><b>{num(m.kcal)}</b></div>{m.hr !== null && <div><h2>Puls</h2><b>{m.hr}</b></div>}</div></section>
    {t && <Scene name={track!.name} routeKey={key} track={t} pins={[...mates.map(x => ({ id: x.p.uid, ...at(t, x.d), color: x.p.color, name: x.p.name })), { id: 'me', ...at(t, d), color: '#d5dce8', name: 'Du', me: true, icon: m.sport }]} inset={wide ? 380 : 0} follow={{ d, v }} sport={m.sport} hud={{ sport: m.sport, w: m.w, target: m.target, v: m.v, cad: m.cad, hr: m.hr, grade: m.grade, gear: m.gear ?? null, steps: m.steps, kcal: m.kcal, plan: m.plan }}
      riders={[...mates.map(x => ({ id: x.p.uid, d: x.d, v: x.v, color: x.p.color, name: x.p.name, sport: m.sport, look: x.look ?? lookVon(x.p), pet: x.pet })), { id: 'me', ...(m.pet ? { pet: m.pet } : {}), d, v, color: a.profile?.color ?? '#d5dce8', name: 'Du', sport: m.sport, me: true, look: a.profile ? lookVon(a.profile) : null, cad: bike && v ? m.cad : null }]} />}
    <section className="under">
      {t && !wide && <Where name={track!.name} routeKey={key!} track={t} d={d} />}
      {(lost || !m.linked || m.status === 'paused' || !m.rolling || m.demo || (key && track?.key === key && !t)) && <div className="notes">
        {lost && <span className="bad">Vom Handy kommt nichts mehr an. Sperr es nicht, sondern tippe dort auf „Abdunkeln“.</span>}
        {!lost && !m.linked && <span className="bad">Das Handy hat die Verbindung zum Gerät verloren.</span>}
        {m.status === 'paused' ? <span>Pause</span> : !m.rolling && <span>{bike ? 'Tritt los, dann läuft die Zeit.' : 'Sobald das Band läuft, läuft die Zeit.'}</span>}
        {m.demo && <span>Vorführung, {DEMO_SPEED}-mal so schnell. Wird nicht gespeichert.</span>}
        {key && track?.key === key && !t && <span>Diese Strecke liegt nur auf dem Handy. Speichere sie dort unter Strecken, dann erscheint hier die Karte.</span>}</div>}
      {m.plan && <div className="step"><b>{m.plan.name}{m.target !== null && `, ${m.target} Watt`}</b><strong>{time(Math.max(0, m.plan.rest - (moving ? Math.min(6, age) : 0)))}</strong><span>{m.plan.note} Noch {time(m.plan.left)} insgesamt.</span></div>}
      {t && <RideProfile track={t} pos={d} others={mates.map(x => ({ d: x.d, color: x.p.color, name: x.p.name }))} />}
      <div className="bottom"><dl className="figs"><Fig k="Zeit" v={time(m.elapsed + (moving ? Math.min(6, age) * (m.demo ? DEMO_SPEED : 1) : 0))} /><Fig k="Strecke" v={km(d, 2)} u={t ? `von ${km(total)} km` : 'km'} /><Finish left={m.left == null ? null : Math.max(1, m.left - (moving ? Math.min(6, age) : 0))} demo={m.demo} /><Fig k="Bergauf" v={num(m.up)} u="m" /></dl>
        <p className="dim">Pause und Beenden drückst du am Handy.</p><Link className="btn big" to="/">Schließen</Link></div>
    </section></main>;
}
