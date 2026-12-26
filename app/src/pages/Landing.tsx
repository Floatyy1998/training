import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { Link } from 'react-router-dom';
import { at, length } from '../lib/geo';
import { classics, toInfo } from '../lib/data';
import { gradeColor } from '../lib/metrics';
import { km, num } from '../lib/format';
import { Profile } from '../components/Profile';

const HERO = ['c.alpe-dhuez', 'c.stelvio', 'c.ventoux', 'c.tourmalet', 'c.grossglockner'];
/** Bergkette im Hintergrund: die echten Profile der anderen Pässe */
function Range({ skip }: { skip: string }) {
  const rows = useMemo(() => HERO.filter(k => k !== skip).slice(0, 3).map((k, r) => {
    const t = toInfo(classics.find(c => c.key === k)!).track, L = length(t), lo = Math.min(...t.ele), hi = Math.max(...t.ele);
    // hin und wieder zurück ergibt einen Berg
    const pts = Array.from({ length: 121 }, (_, i) => { const f = i / 120, peak = [.72, .3, .55][r], u = f < peak ? f / peak : (1 - f) / (1 - peak); return `${f * 100},${100 - (at(t, L * u).ele - lo) / (hi - lo) * [92, 74, 52][r]}`; });
    return `0,100 ${pts.join(' ')} 100,100`;
  }), [skip]);
  return <svg className="range" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{rows.map((p, i) => <polygon key={i} points={p} className={'r' + i} />)}</svg>;
}
export function Landing() {
  const [key, setKey] = useState(HERO[0]), r = classics.find(c => c.key === key)!, info = useMemo(() => toInfo(r), [r]), L = length(info.track);
  const [d, setD] = useState(L * .18), hold = useRef(false);
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    let id = 0, last = performance.now();
    const step = (t: number) => { const dt = t - last; last = t; if (!hold.current) setD(x => (x + dt / 1000 * L / 70) % L); id = requestAnimationFrame(step); };
    id = requestAnimationFrame(step); return () => cancelAnimationFrame(id);
  }, [L]);
  const p = at(info.track, Math.min(d, L)), g = Math.max(0, p.g);
  return <main className="landing">
    <section className="hero">
      <Range skip={key} />
      <div className="herotext">
        <h1>Der Berg kommt zu dir ins Zimmer</h1>
        <p>Verbinde Radtrainer oder Laufband mit dem Browser. Lade deine GPX-Strecke hoch, und der Widerstand folgt jeder Rampe. Deine Freunde fahren live mit.</p>
        <div className="row"><Link to="/anmelden" state={{ neu: true }} className="btn main big">Konto anlegen</Link><Link to={'/fahren?strecke=' + key} className="btn big">Ohne Gerät ausprobieren</Link></div>
      </div>
      <div className="sign" style={{ '--c': gradeColor(p.g) } as CSSProperties}><b>{num(p.g, 1)} %</b><span>Kilometer {km(d)}</span><span>{num(p.ele)} m hoch</span><span>{num(84 * 9.81 * (g / 100 + .004) * 12 / 3.6 / .976 + 7)} W bei 12 km/h</span></div>
      <Profile track={info.track} pos={Math.min(d, L)} className="heroprofile" onScrub={x => { hold.current = x !== null; if (x !== null) setD(x); }} />
    </section>
    <div className="passes" role="group" aria-label="Pass wählen">{HERO.map(k => { const c = classics.find(x => x.key === k)!; return <button key={k} aria-pressed={k === key} onClick={() => { setKey(k); setD(0); }}><b>{c.name}</b><span>{km(c.len)} km, {num(c.up)} Hm</span></button>; })}</div>
    <section className="how">
      <div><h2>Jede Rampe spürbar</h2><p>Der Trainer bekommt laufend die Steigung deiner Position. Dein Tempo rechnet Rampe aus Watt, Gewicht und Hang. Auf dem Laufband führt die App die Neigung nach oder sagt dir, was du einstellen sollst, und bremst bergauf auf Wunsch das Tempo.</p></div>
      <div><h2>Gegen dich und deine Freunde</h2><p>Fahr gegen deine Bestzeit oder die eines Freundes. Der Geist fährt auf Karte und Profil mit, der Abstand steht in Sekunden daneben.</p></div>
      <div><h2>Watt nach Plan</h2><p>Bau Intervalle mit der Maus, der Trainer hält jede Stufe von allein. Am Ende siehst du Leistungskurve, Belastung und jeden Kilometer.</p></div>
    </section>
    <p className="needs">Läuft am Computer und auf Android in Chrome oder Edge. Am iPhone und iPad brauchst du die App Bluefy, weil Safari kein Bluetooth für Webseiten kann.</p>
  </main>;
}
