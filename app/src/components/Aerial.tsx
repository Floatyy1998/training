import { Fragment, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { licensed } from '../lib/aerial';
import type { Track } from '../lib/geo';
import { pick, satellite, tile, type Region } from '../lib/imagery';
import { Store, useStore } from '../lib/store';

/** Wessen Bilder gerade zu sehen sind, für den Quellenhinweis */
class Sources extends Store { set = new Set<string>(); add(c: string) { if (!this.set.has(c)) { this.set.add(c); this.emit(); } } }
const sources = new Sources();
export function Credits() {
  const s = useStore(sources); if (!s.set.size) return null;
  const list = licensed(s.set), many = list.length > 2;
  // Eine Zeile: bei vielen Diensten nur die Namen, die Lizenzen stehen dann auf der Quellenseite
  return <p className="credits">Luftbilder: EOxCloudless <a href="https://cloudless.eox.at" target="_blank" rel="noreferrer">https://cloudless.eox.at</a> by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 &amp; 2017), <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>
    {many ? <>; {[...s.set].filter(Boolean).join(', ')}, bearbeitet. <Link to="/quellen#luftbilder">Lizenzen</Link></> : list.map(c => <Fragment key={c.before}>; {c.before}<a href={c.link} target="_blank" rel="noreferrer">{c.lic}</a>, bearbeitet</Fragment>)}</p>;
}

const known = new Map<string, Promise<Region[]>>();
const regions = (id: string, t: Track) => { let r = known.get(id); if (!r) { r = pick(t).then(x => x.regions, () => []); known.set(id, r); } return r; };
const X = (lon: number) => (lon + 180) / 360, Y = (lat: number) => (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2;

/** Standbild: Luftbild mit eingezeichneter Strecke. Viel leichter als die 3D-Karte. pad: freier Rand oben, rechts, unten, links als Anteil */
export function Aerial({ id, track, pad = [.14, .14, .14, .14], className = '' }: { id: string; track: Track; pad?: [number, number, number, number]; className?: string }) {
  const box = useRef<HTMLDivElement>(null), canvas = useRef<HTMLCanvasElement>(null), [size, setSize] = useState<[number, number] | null>(null), [near, setNear] = useState(false), [ready, setReady] = useState(false);
  useEffect(() => {
    const el = box.current!, ro = new ResizeObserver(() => { const w = Math.round(el.clientWidth), h = Math.round(el.clientHeight); if (w && h) setSize(s => s && s[0] === w && s[1] === h ? s : [w, h]); });
    const io = new IntersectionObserver(e => { if (e.some(x => x.isIntersecting)) { setNear(true); io.disconnect(); } }, { rootMargin: '250px' });
    ro.observe(el); io.observe(el); return () => { ro.disconnect(); io.disconnect(); };
  }, []);
  const [top, right, bottom, left] = pad;
  const view = useMemo(() => {
    if (!size) return null; const [w, h] = size, n = track.lat.length, step = Math.max(1, Math.floor(n / 300)), ix = Array.from({ length: Math.ceil(n / step) }, (_, i) => i * step); ix.push(n - 1);
    const xs = ix.map(i => X(track.lon[i])), ys = ix.map(i => Y(track.lat[i])), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), iw = w * (1 - left - right), ih = h * (1 - top - bottom);
    const s = Math.min(iw / Math.max(x1 - x0, 1e-9), ih / Math.max(y1 - y0, 1e-9), 256 * 2 ** 17), ox = (x0 + x1) / 2 * s - (w * left + iw / 2), oy = (y0 + y1) / 2 * s - (h * top + ih / 2);
    const pts = xs.map((x, i) => [x * s - ox, ys[i] * s - oy]); return { w, h, s, ox, oy, line: pts.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' '), a: pts[0] };
  }, [size, track, top, right, bottom, left]);
  useEffect(() => {
    if (!view || !near) return; const stop = new AbortController(), { w, h, s, ox, oy } = view, dpr = Math.min(1.5, devicePixelRatio || 1), want = Math.round(Math.log2(s * dpr / 256));
    // Erst fertig malen, dann zeigen: beim Ändern der Größe flackert nichts
    const c = document.createElement('canvas'); c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); const g = c.getContext('2d')!;
    const show = () => { const t = canvas.current; if (!t || stop.signal.aborted) return; t.width = c.width; t.height = c.height; t.getContext('2d')!.drawImage(c, 0, 0); setReady(true); };
    const layer = (z: number, get: (x: number, y: number) => Promise<ArrayBuffer | null>) => {
      const n = 2 ** z, px = s / n, jobs: Promise<void>[] = [];
      for (let x = Math.floor(ox / px); x * px < ox + w; x++) for (let y = Math.max(0, Math.floor(oy / px)); y < n && y * px < oy + h; y++) jobs.push(get((x % n + n) % n, y).then(async d => {
        if (!d || stop.signal.aborted) return; const img = await createImageBitmap(new Blob([d])), l = Math.round((x * px - ox) * dpr), t = Math.round((y * px - oy) * dpr);
        g.drawImage(img, l, t, Math.round(((x + 1) * px - ox) * dpr) - l, Math.round(((y + 1) * px - oy) * dpr) - t);
      }).catch(() => {}));
      return Promise.all(jobs);
    };
    (async () => {
      const zs = Math.max(1, Math.min(14, want)); await layer(zs, async (x, y) => { const r = await fetch(satellite(zs, x, y), { signal: stop.signal }); return r.ok ? r.arrayBuffer() : null; }); if (stop.signal.aborted) return; sources.add(''); show();
      if (want < 12) return;
      for (const r of await regions(id, track)) { if (stop.signal.aborted) return; await layer(Math.min(r.max, want), (x, y) => tile(r, Math.min(r.max, want), x, y, stop.signal).then(v => v.empty ? null : v.data)); if (stop.signal.aborted) return; sources.add(r.credit); show(); }
    })();
    return () => stop.abort();
  }, [view, near, id]);
  return <div ref={box} className={'aerial ' + className + (ready ? ' ready' : '')} aria-hidden="true"><canvas ref={canvas} />
    {view && near && <svg viewBox={`0 0 ${view.w} ${view.h}`}><polyline points={view.line} className="under-line" /><polyline points={view.line} className="over-line" pathLength={1} /><circle cx={view.a[0]} cy={view.a[1]} r="5" /></svg>}</div>;
}
