import { useEffect, useRef } from 'react';
import { at, length, type Track } from '../lib/geo';
import { findPano, google, view, type View } from '../lib/google';
import { headingAt } from '../lib/streetpick';
import type { Follow } from './MapView';

type Hit = { id: string; d: number };
type Side = View & { hit: Hit | null; since: number };
/** next: Geht es gleich mit Bildern weiter? null, solange gesucht wird */
export type GoogleState = { on: boolean; next: boolean | null };
const STEP = 10, REACH = 32;

/** Street View entlang der Strecke. Ein zweiter, verdeckter Betrachter lädt das nächste Bild vor. Mit nur einem wäre das Bild bei jedem Wechsel kurz schwarz */
export default function GoogleView({ track, follow, inset = 0, shown, onState }: { track: Track; follow: Follow; inset?: number; shown: boolean; onState: (s: GoogleState) => void }) {
  const box = useRef<HTMLDivElement>(null), now = useRef({ track, inset, follow: { ...follow, t: 0 }, onState }), s = now.current;
  s.track = track; s.inset = inset; s.follow = { ...follow, t: performance.now() }; s.onState = onState;
  useEffect(() => {
    const el = box.current!, total = length(track), sides: Side[] = [], asked = new Map<number, boolean>(), hits: Hit[] = [], still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let live = true, raf = 0, last = performance.now(), pos = -1, vel = 0, face = NaN, cur = -1, busy = 0, fails = 0, checked = 0, turned = 0, told = '', wait = 0; const pov: number[] = [], zoom: number[] = [];
    const ask = async (k: number) => {
      const p = at(track, Math.min(total, k * STEP)); asked.set(k, false); busy++;
      try {
        const g = await findPano(p.lat, p.lon); fails = 0; asked.set(k, true); if (!g || hits.some(h => h.id === g.id)) return;
        // Stelle auf der Strecke, die dem Bild am nächsten ist
        const flat = Math.cos(g.lat * Math.PI / 180); let d = -1, best = 1e9; for (let x = Math.max(0, k * STEP - 24); x <= Math.min(total, k * STEP + 24); x += 2) { const q = at(track, x), off = Math.hypot((q.lat - g.lat) * 111195, (q.lon - g.lon) * 111195 * flat); if (off < best) { best = off; d = x; } }
        if (best <= 20) { hits.push({ id: g.id, d }); hits.sort((a, b) => a.d - b.d); }
      } catch { asked.delete(k); wait = performance.now() + 2000; if (++fails > 5) google.stop(); }
      finally { busy--; }
    };
    const show = (x: Side, hit: Hit) => { x.hit = hit; x.since = performance.now(); x.pano.setPano(hit.id); };
    (async () => { for (let i = 0; i < 2; i++) { const v = await view(i); if (!live) return; el.append(v.el); v.el.classList.remove('top'); sides.push({ ...v, hit: null, since: 0 }); } })().catch(() => { if (live) google.stop(); });
    const turn = (i: number, t: number) => { cur = i; turned = t; sides.forEach((x, k) => x.el.classList.toggle('top', k === i)); };
    /** Passt ein Bild an der Stelle d zur jetzigen Position? */
    const fits = (d: number) => pos - d <= Math.max(REACH, vel * 2.5) && d - pos <= Math.max(15, vel * 2);
    const plan = (t: number) => {
      const far = Math.min(total, pos + Math.max(60, vel * 10)); let open = false;
      for (let k = Math.max(0, Math.floor((pos - 20) / STEP)); k <= Math.ceil(far / STEP); k++) { if (asked.get(k)) continue; open = true; if (!asked.has(k) && busy < 4 && t > wait) ask(k); }
      const c = sides[cur]?.hit ?? null, good = !!c && fits(c.d);
      const o = 1 - Math.max(0, cur), side = sides[o];
      // Laden dauert knapp eine Sekunde: das Bild nehmen, an dem man dann ist, und dabei bleiben, solange kein näheres dazukommt
      const later = c ? hits.filter(h => h.d >= c.d + Math.max(6, vel * 1.3)) : [], want = later.find(h => h.d >= pos + vel * .9) ?? later.at(-1) ?? null;
      const keep = !!c && !!side?.hit && side.hit.d > c.d && (!want || side.hit.d <= want.d) && pos - side.hit.d <= Math.max(REACH, vel * 2.5);
      // Ohne passendes Bild eins nehmen, an dem man beim Erscheinen gerade ist, und dabei bleiben, bis es geladen hat
      const next = good ? keep ? side.hit : want : side?.hit && side.hit.id !== c?.id && fits(side.hit.d) ? side.hit : hits.find(h => h.d >= pos + vel * 1.2 - 8 && fits(h.d)) ?? hits.filter(h => fits(h.d)).pop() ?? null;
      if (side && next && next.id !== c?.id) {
        if (side.hit?.id === next.id) { if ((!good || next.d <= pos + 1) && t - side.since > 900) turn(o, t); }
        // Während der Überblendung gehört das verdeckte Bild noch dazu
        else if (t - turned > 700) show(side, next);
      }
      const shownHit = sides[cur]?.hit, on = !!shownHit && fits(shownHit.d);
      const more = hits.some(h => h.d > pos + 12 + vel * 3) || far >= total && on, state = { on, next: more ? true : open ? null : false }, key = JSON.stringify(state); if (key !== told) { told = key; s.onState(state); }
    };
    const frame = (t: number) => {
      raf = requestAnimationFrame(frame); const dt = Math.min(.1, (t - last) / 1000); last = t;
      const f = s.follow, est = Math.min(total, f.d + f.v * Math.min(1.5, (t - f.t) / 1000)); vel += (f.v - vel) * (1 - Math.exp(-dt * 2)); pos = pos < 0 || Math.abs(est - pos) > 200 ? est : pos + (est - pos) * (1 - Math.exp(-dt * 5));
      const to = headingAt(track, pos); face = Number.isNaN(face) ? to : face + (((to - face) % 360 + 540) % 360 - 180) * (1 - Math.exp(-dt * (vel > 4 ? 4 : 1.8)));
      if (t - checked > 100) { checked = t; plan(t); }
      // Der Weg gehört in die Mitte neben der Tafel
      const dir = face - s.inset / 2 / Math.max(1, el.clientWidth) * 100;
      sides.forEach((x, i) => {
        if (!x.hit) return; if (!(Math.abs(dir - pov[i]) < .1)) { pov[i] = dir; x.pano.setPov({ heading: dir, pitch: 0 }); }
        const z = still ? .3 : .3 + Math.max(0, Math.min(.45, (pos - x.hit.d) * .03)); if (!(Math.abs(z - zoom[i]) < .003)) { zoom[i] = z; x.pano.setZoom(z); }
      });
    };
    raf = requestAnimationFrame(frame);
    return () => { live = false; cancelAnimationFrame(raf); sides.forEach(x => x.el.remove()); };
  }, [track]);
  return <div ref={box} className={'street google' + (shown ? ' on' : '')} aria-label="Straßenbild an deiner Position" role="img" />;
}
