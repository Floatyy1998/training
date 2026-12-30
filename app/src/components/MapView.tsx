import 'maplibre-gl/dist/maplibre-gl.css';
import { addProtocol, LngLatBounds, Map as Gl, Marker, NavigationControl, setWorkerUrl, type ExpressionSpecification, type SkySpecification } from 'maplibre-gl';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import { useEffect, useRef, useState } from 'react';
import { at, length, type Track } from '../lib/geo';
import { pick, REGIONS, SATELLITE, satellite, tile, type Region } from '../lib/imagery';
import { creditHtml } from '../lib/aerial';
import { gradeColor } from '../lib/metrics';
import { load, save } from '../lib/store';
import { PATHS } from './ui';

setWorkerUrl(workerUrl);
addProtocol('luft', async (q, abort) => { const [id, z, x, y] = q.url.slice(7).split('/'); if (id === 'sat') { const r = await fetch(satellite(+z, +x, +y), { signal: abort.signal }); if (!r.ok) throw new Error('Satellitenbild ' + r.status); return { data: await r.arrayBuffer() }; } return { data: (await tile(REGIONS.find(r => r.id === id)!, +z, +x, +y, abort.signal)).data }; });

export type Pin = { id: string; lat: number; lon: number; color: string; name: string; me?: boolean; /** Diesem Punkt folgt die Kamera */ lead?: boolean; ghost?: boolean; icon?: 'bike' | 'run' };
/** Position auf der Strecke in m und Tempo in m/s, damit die Kamera zwischen zwei Messwerten weitergleitet */
export type Follow = { d: number; v: number };
type Look = 'luft' | 'fiord' | 'liberty';
const LOOKS: [Look, string][] = [['luft', 'Luftbild'], ['fiord', 'Nacht'], ['liberty', 'Hell']];
const SKY: Record<Look, SkySpecification> = {
  luft: { 'sky-color': '#3f86d8', 'horizon-color': '#d3e4f4', 'fog-color': '#c2d3e6', 'sky-horizon-blend': .7, 'horizon-fog-blend': .7, 'fog-ground-blend': .72, 'atmosphere-blend': 0 },
  fiord: { 'sky-color': '#0b1220', 'horizon-color': '#46587a', 'fog-color': '#2c3b58', 'sky-horizon-blend': .8, 'horizon-fog-blend': .7, 'fog-ground-blend': .6, 'atmosphere-blend': 0 },
  liberty: { 'sky-color': '#7db6ee', 'horizon-color': '#eef5fb', 'fog-color': '#e6eef5', 'sky-horizon-blend': .7, 'horizon-fog-blend': .7, 'fog-ground-blend': .7, 'atmosphere-blend': 0 },
};
const styleOf = (l: Look) => `https://tiles.openfreemap.org/styles/${l === 'luft' ? 'fiord' : l}`;
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
function gradient(t: Track): ExpressionSpecification {
  const total = length(t), out: (string | number)[] = [], n = 160; let last = '';
  for (let i = 0; i <= n; i++) { const c = gradeColor(at(t, total * i / n).g); if (c !== last) { if (last) out.push(Math.max(1e-6, i / n)); out.push(c); last = c; } }
  return ['step', ['line-progress'], ...(out.length === 1 ? [out[0], .999, out[0]] : out)] as unknown as ExpressionSpecification;
}
const width = (f: number) => ['interpolate', ['exponential', 1.6], ['zoom'], 9, 3 * f, 14, 5.5 * f, 18, 22 * f] as unknown as ExpressionSpecification;
/** Blickrichtung ein Stück voraus, damit die Kamera in Kehren ruhig schwenkt */
function heading(t: Track, d: number, ahead: number) {
  const L = length(t), a = at(t, Math.max(0, Math.min(d, L - ahead))), b = at(t, Math.min(L, d + ahead));
  return Math.atan2((b.lon - a.lon) * Math.cos(a.lat * Math.PI / 180), b.lat - a.lat) * 180 / Math.PI;
}
/** Wie flach darf die Kamera liegen, ohne dass ein Hang zwischen ihr und der Position steht? */
function clearPitch(m: Gl, p: { lat: number; lon: number }, bearing: number, zoom: number) {
  const h0 = m.queryTerrainElevation([p.lon, p.lat]); if (h0 === null) return 73;
  const flat = Math.cos(p.lat * Math.PI / 180), back = 1.5 * m.getContainer().clientHeight * 40075016 * flat / (512 * 2 ** zoom), b = (bearing + 180) * Math.PI / 180; let best = 73;
  for (let i = 1; i <= 14; i++) { const x = back * i / 14, h = m.queryTerrainElevation([p.lon + Math.sin(b) * x / (111320 * flat), p.lat + Math.cos(b) * x / 111320]); if (h !== null) best = Math.min(best, Math.atan2(x, Math.max(0, h - h0) + back * .02) * 180 / Math.PI - 3); }
  return Math.max(25, 73 - (73 - best) * 1.4);
}
const turn = (from: number, to: number) => ((to - from) % 360 + 540) % 360 - 180;

export default function MapView({ track, pins = [], follow, className = '', inset = 0, onFly, icon = 'bike' }: { icon?: 'bike' | 'run'; track?: Track | null; pins?: Pin[]; follow?: Follow; className?: string; inset?: number; onFly?: (d: number | null) => void }) {
  const box = useRef<HTMLDivElement>(null), map = useRef<Gl | null>(null), marks = useRef(new Map<string, { k: Marker; lat: number; lon: number; to: Pin }>());
  const [look, setLook] = useState<Look>(() => load<Look>('karte', 'luft')), [tilt, setTilt] = useState(() => load('raum', !calm())), [ready, setReady] = useState(0), [fail, setFail] = useState(false), [flying, setFlying] = useState(false), [eased, setEased] = useState(false);
  const [sharp, setSharp] = useState<{ track: Track; regions: Region[]; sharp: boolean } | null>(null);
  // Alles, was die Bildschleife braucht, liegt außerhalb von React
  const now = useRef({ look, tilt, track, inset, sharp: true, follow: null as (Follow & { t: number }) | null, fly: null as { d: number; speed: number } | null, shown: -1, hold: 0, zoom: null as number | null, zooming: false, cam: null as { lon: number; lat: number; zoom: number; bearing: number; pitch: number } | null, onFly, told: 0, fitted: '', swap: true, clear: 73, looked: 0, slow: 0, save: 0 });
  const s = now.current; s.look = look; s.tilt = tilt; s.track = track; s.inset = inset; s.onFly = onFly; s.follow = follow ? { ...follow, t: performance.now() } : null;
  s.sharp = sharp && sharp.track === track ? sharp.sharp : true;

  const overview = (m: Gl, ms: number) => { if (!s.track) return; const b = new LngLatBounds(); s.track.lat.forEach((la, i) => b.extend([s.track!.lon[i], la])); m.fitBounds(b, { padding: { top: 60, bottom: 50, left: 50 + s.inset, right: 60 }, pitch: s.tilt ? 48 : 0, bearing: 0, duration: ms }); if (s.tilt) m.once('idle', () => settle(m)); };
  // fitBounds kennt die Berge nicht: Liegt die Strecke hoch, rutscht sie aus dem Bild. Sobald das Gelände da ist, nach den echten Bildpunkten nachrücken
  const settle = (m: Gl) => {
    const t = s.track, w = m.getCanvas().clientWidth, h = m.getCanvas().clientHeight; if (!t || s.follow || s.fly || performance.now() < s.hold || !w || !h) return;
    const l = 30 + s.inset, r = w - 50, o = 60, u = h - 48, step = Math.max(1, Math.floor(t.lat.length / 160)); if (r - l < 80 || u - o < 80) return;
    const box = () => { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < t.lat.length; i += step) { const p = m.project([t.lon[i], t.lat[i]]); x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); } return [x0, x1, y0, y1]; };
    const drin = ([x0, x1, y0, y1]: number[]) => x0 >= l - 4 && x1 <= r + 4 && y0 >= o - 4 && y1 <= u + 4; if (drin(box())) return;
    const von = { center: m.getCenter(), zoom: m.getZoom() };
    for (let k = 0; k < 6; k++) { const [x0, x1, y0, y1] = box(); if (drin([x0, x1, y0, y1])) break; const f = Math.min((r - l) / Math.max(1, x1 - x0), (u - o) / Math.max(1, y1 - y0)); m.panBy([(x0 + x1) / 2 - (l + r) / 2, (y0 + y1) / 2 - (o + u) / 2], { duration: 0 }); if (f < 1) m.jumpTo({ zoom: m.getZoom() + Math.max(-1.5, Math.log2(f) - .04) }); }
    const nach = { center: m.getCenter(), zoom: m.getZoom() }; m.jumpTo(von); m.easeTo({ ...nach, duration: 500 });
  };
  const stopFly = () => { if (!s.fly) return; s.fly = null; s.cam = null; s.shown = -1; setFlying(false); s.onFly?.(null); if (map.current) overview(map.current, 1600); };

  useEffect(() => {
    let m: Gl, raf = 0, last = performance.now();
    try { m = new Gl({ container: box.current!, style: styleOf(look), center: [10, 50], zoom: 3.5, maxPitch: 80, attributionControl: { compact: true } }); }
    catch { setFail(true); return; }
    map.current = m; m.addControl(new NavigationControl({ visualizePitch: true }), 'top-right');
    // Greift jemand ein, lässt die Kamera kurz los
    const user = (e: unknown) => !!(e as { originalEvent?: unknown }).originalEvent;
    for (const ev of ['dragstart', 'rotatestart', 'pitchstart'] as const) m.on(ev, e => { if (user(e)) s.hold = performance.now() + 8000; });
    m.on('zoomstart', e => { if (user(e)) { s.zooming = true; s.hold = Math.max(s.hold, performance.now() + 1500); } });
    m.on('zoomend', () => { if (s.zooming) { s.zooming = false; s.zoom = m.getZoom(); } });
    m.on('styleimagemissing', e => { if (!m.hasImage(e.id)) m.addImage(e.id, { width: 1, height: 1, data: new Uint8Array(4) }); });
    m.on('style.load', () => {
      s.swap = false;
      m.addSource('dem', { type: 'raster-dem', tiles: ['https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'], encoding: 'terrarium', tileSize: 256, maxzoom: 14, attribution: '<a href="/quellen#gelaende" target="_blank">Gelände: Mapzen u. a.</a>' });
      const layers = m.getStyle().layers, symbol = layers.find(l => l.type === 'symbol')?.id;
      if (s.look === 'luft') {
        for (const l of layers) {
          if (l.type === 'background') m.setPaintProperty(l.id, 'background-color', '#111a2c');
          else if (l.type !== 'symbol') m.setLayoutProperty(l.id, 'visibility', 'none');
          else { m.setPaintProperty(l.id, 'text-color', '#ffffff'); m.setPaintProperty(l.id, 'text-halo-color', 'rgba(6,11,20,.8)'); m.setPaintProperty(l.id, 'text-halo-width', 1.4); }
        }
        m.addSource('sat', { type: 'raster', tiles: SATELLITE.tiles, tileSize: 256, maxzoom: SATELLITE.max, attribution: SATELLITE.credit });
        m.addLayer({ id: 'sat', type: 'raster', source: 'sat', paint: { 'raster-saturation': .1, 'raster-brightness-min': .04 } }, symbol);
      }
      if (s.look === 'fiord') for (const l of layers) { if (l.type === 'background') m.setPaintProperty(l.id, 'background-color', '#1d2a42'); else if (l.type === 'fill' && /water/.test(l.id)) m.setPaintProperty(l.id, 'fill-color', '#0b1220'); }
      m.addLayer({ id: 'shade', type: 'hillshade', source: 'dem', paint: { 'hillshade-exaggeration': s.look === 'luft' ? .18 : .35, 'hillshade-shadow-color': s.look === 'liberty' ? '#5f6f66' : '#060b14' } }, symbol);
      m.setSky(SKY[s.look]);
      setReady(x => x + 1);
    });
    // Quellen erst zeigen, dann auf das i einklappen
    const fold = window.setTimeout(() => { const c = m.getContainer().querySelector('.maplibregl-ctrl-attrib'); c?.classList.remove('maplibregl-compact-show'); c?.removeAttribute('open'); }, 7000);
    const list = marks.current;
    const frame = (t: number) => {
      raf = requestAnimationFrame(frame); const gap = t - last, dt = Math.min(.1, gap / 1000); last = t;
      // Schafft das Gerät die Karte nicht, erst gröber zeichnen, dann flach. Die Steuerung des Trainers geht vor
      if (s.save < 2 && !s.swap && !document.hidden && (s.fly || s.follow) && gap < 10000) {
        s.slow = Math.max(0, s.slow + (gap > 70 ? Math.min(gap, 1500) : -gap * 2));
        if (s.slow > 3000) { s.slow = 0; if (++s.save === 1) m.setPixelRatio(.75); else if (s.tilt) { setTilt(false); setEased(true); } }
      }
      const tr = s.track, soft = 1 - Math.exp(-dt * 5); let me: { lat: number; lon: number } | null = null;
      if (tr && (s.fly || s.follow)) {
        const L = length(tr); let d: number;
        if (s.fly) { s.fly.d += dt * s.fly.speed; d = s.fly.d; if (d >= L) { stopFly(); return; } if (t - s.told > 120) { s.told = t; s.onFly?.(d); } }
        else { const f = s.follow!, est = Math.min(L, f.d + f.v * Math.min(1.5, (t - f.t) / 1000)); s.shown = s.shown < 0 || Math.abs(est - s.shown) > 400 ? est : s.shown + (est - s.shown) * soft; d = s.shown; }
        const p = me = at(tr, d);
        if (s.swap || t < s.hold) s.cam = null;
        else {
          const c = s.cam ??= { lon: m.getCenter().lng, lat: m.getCenter().lat, zoom: m.getZoom(), bearing: m.getBearing(), pitch: m.getPitch() };
          const fast = !!s.fly, base = s.tilt ? (s.sharp ? 15.7 : 13.8) - (fast ? 1.1 : 0) : 14.6, k = 1 - Math.exp(-dt * (fast ? 6 : 3.5)), slow = 1 - Math.exp(-dt * (fast ? .9 : .7));
          c.lon += (p.lon - c.lon) * k; c.lat += (p.lat - c.lat) * k; c.zoom += ((s.zoom ?? base) - c.zoom) * (1 - Math.exp(-dt * 1.6));
          if (s.tilt && t - s.looked > 100) { s.looked = t; s.clear = clearPitch(m, p, c.bearing, c.zoom); }
          const up = s.tilt ? s.clear : 0; c.pitch += (up - c.pitch) * (1 - Math.exp(-dt * (up < c.pitch ? 4 : 1))); c.bearing += turn(c.bearing, s.tilt ? heading(tr, d, fast ? 450 : s.sharp ? 130 : 260) : 0) * slow;
          const h = m.getContainer().clientHeight;
          m.jumpTo({ center: [c.lon, c.lat], zoom: c.zoom, bearing: c.bearing, pitch: c.pitch, padding: { top: s.tilt ? h * .36 : 0, bottom: 0, left: s.inset, right: 0 } });
        }
      }
      for (const x of list.values()) {
        const on = x.to.me || x.to.lead, to = on && me ? me : x.to; if (to.lat === x.lat && to.lon === x.lon) continue;
        const near = Math.abs(to.lat - x.lat) + Math.abs(to.lon - x.lon) < 1e-7, k = on || near ? 1 : soft; x.lat += (to.lat - x.lat) * k; x.lon += (to.lon - x.lon) * k; if (k === 1) { x.lat = to.lat; x.lon = to.lon; } x.k.setLngLat([x.lon, x.lat]);
      }
    };
    raf = requestAnimationFrame(frame);
    return () => { clearTimeout(fold); cancelAnimationFrame(raf); list.forEach(x => x.k.remove()); list.clear(); m.remove(); map.current = null; };
  }, []);

  const first = useRef(true);
  useEffect(() => { if (first.current) { first.current = false; return; } save('karte', look); const m = map.current; if (!m) return; if (!s.swap) m.setTerrain(null); s.swap = true; m.setStyle(styleOf(look), { diff: false }); }, [look]);
  useEffect(() => { if (!track || look !== 'luft' || sharp?.track === track) return; let on = true; pick(track).then(r => { if (on) setSharp({ track, ...r }); }, () => {}); return () => { on = false; }; }, [track, look]);
  // Scharfe Luftbilder der Region über das Satellitenbild legen
  useEffect(() => {
    const m = map.current; if (!m || !ready || s.swap || look !== 'luft' || !m.getLayer('sat') || !sharp || sharp.track !== track) return;
    for (const r of sharp.regions) if (!m.getSource('luft-' + r.id)) {
      m.addSource('luft-' + r.id, { type: 'raster', tiles: [`luft://${r.id}/{z}/{x}/{y}`], tileSize: 256, minzoom: 11, maxzoom: r.max, bounds: r.box, attribution: creditHtml(r.credit) });
      m.addLayer({ id: 'luft-' + r.id, type: 'raster', source: 'luft-' + r.id, minzoom: 11, paint: { 'raster-fade-duration': 250, 'raster-saturation': .08 } }, 'shade');
    }
  }, [sharp, ready, look, track]);
  useEffect(() => {
    const m = map.current; if (!m || !ready || s.swap) return;
    for (const l of ['r-line', 'r-case']) if (m.getLayer(l)) m.removeLayer(l);
    if (m.getSource('route')) m.removeSource('route');
    if (!track) return;
    m.addSource('route', { type: 'geojson', lineMetrics: true, data: { type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: track.lat.map((la, i) => [track.lon[i], la]) } } });
    const lay = { 'line-cap': 'round', 'line-join': 'round' } as const;
    m.addLayer({ id: 'r-case', type: 'line', source: 'route', layout: lay, paint: { 'line-color': '#060b14', 'line-width': width(1.55), 'line-opacity': .75 } });
    m.addLayer({ id: 'r-line', type: 'line', source: 'route', layout: lay, paint: { 'line-width': width(1), 'line-gradient': gradient(track) } });
    const key = track.lat[0] + ',' + track.d.length; if (s.fitted !== key) { s.fitted = key; s.cam = null; s.shown = -1; overview(m, 0); }
  }, [track, ready]);
  useEffect(() => { const m = map.current; if (!m || !ready || s.swap) return; m.setTerrain(tilt ? { source: 'dem', exaggeration: 1.15 } : null); if (!eased) save('raum', tilt); s.zoom = null; if (!s.follow && !s.fly) m.easeTo({ pitch: tilt ? 48 : 0, bearing: tilt ? m.getBearing() : 0, duration: 900 }); }, [tilt, ready]);
  useEffect(() => {
    const m = map.current, list = marks.current; if (!m) return; const seen = new Set<string>();
    const all = flying && track && !pins.some(p => p.me) ? [...pins, { id: 'me', ...at(track, 0), color: '#d5dce8', name: '', me: true, icon }] : pins;
    for (const p of all) {
      seen.add(p.id); const x = list.get(p.id); if (x) { x.to = p; continue; }
      const el = document.createElement('div'); el.className = 'pin' + (p.me ? ' me' : '') + (p.lead ? ' lead' : '') + (p.ghost ? ' ghost' : ''); el.style.setProperty('--c', p.color);
      if (p.icon) { const g = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), d = document.createElementNS('http://www.w3.org/2000/svg', 'path'); g.setAttribute('viewBox', '0 0 24 24'); d.setAttribute('d', PATHS[p.icon]); g.append(d); el.append(g); el.classList.add('withicon'); }
      if (!p.me && p.name) { const n = document.createElement('span'); n.textContent = p.name; el.append(n); }
      list.set(p.id, { k: new Marker({ element: el }).setLngLat([p.lon, p.lat]).addTo(m), lat: p.lat, lon: p.lon, to: p });
    }
    for (const [id, x] of list) if (!seen.has(id)) { x.k.remove(); list.delete(id); }
    if (!follow && !track && ready && pins.length) { const key = pins.map(p => p.id).sort().join(); if (s.fitted !== key) { s.fitted = key; const b = new LngLatBounds(); pins.forEach(p => b.extend([p.lon, p.lat])); m.setPadding({ top: 0, bottom: 0, left: 0, right: 0 }); s.cam = null; m.fitBounds(b, { padding: 90, maxZoom: 12, pitch: s.tilt ? 48 : 0, bearing: 0, duration: 800 }); } }
  });
  const fly = () => { if (s.fly) return stopFly(); if (!track) return; const L = length(track); s.zoom = null; s.cam = null; s.hold = 0; s.fly = { d: 0, speed: L / Math.max(25, Math.min(90, L / 260)) }; setFlying(true); };
  return <div className={'map ' + className}>{fail ? <p className="empty">Die Karte braucht WebGL. Schalte im Browser die Hardwarebeschleunigung ein.</p> : <div ref={box} className="mapbox" style={ready && tilt ? { background: SKY[look]['horizon-color'] as string } : undefined} />}
    {!fail && <div className="mapctl"><button type="button" aria-pressed={tilt} onClick={() => { setEased(false); setTilt(!tilt); }}>3D</button><select aria-label="Kartenbild" value={look} onChange={e => setLook(e.target.value as Look)}>{LOOKS.map(([v, t]) => <option key={v} value={v}>{t}</option>)}</select>{onFly && track && <button type="button" className="flybtn" onClick={fly}>{flying ? 'Flug beenden' : 'Strecke abfliegen'}</button>}</div>}
    {eased && !tilt && <p className="mapnote" role="status">3D ist aus, damit es auf diesem Gerät flüssig läuft.</p>}
  </div>;
}
