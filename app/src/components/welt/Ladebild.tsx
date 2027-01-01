import { useEffect, useMemo, useRef } from 'react';
import { satellite } from '../../lib/imagery';
import type { Track } from '../../lib/geo';

const Z = 14, N = 2 ** Z, K = 256;
/** Kachelkoordinaten in Bildpunkten */
const px = (lat: number, lon: number) => [(lon + 180) / 360 * N * K, (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * N * K] as const;

/** Solange die 3D-Welt entsteht: die Gegend von oben mit der Strecke und dem eigenen Punkt darauf. Er wandert mit, so geht auch beim Warten nichts verloren */
export default function Ladebild({ track, d }: { track: Track; d: number }) {
  const ref = useRef<HTMLCanvasElement>(null), bilder = useRef(new Map<string, HTMLImageElement>()), jetzt = useRef(d); jetzt.current = d;
  const weg = useMemo(() => track.lat.map((la, i) => px(la, track.lon[i])), [track]);
  const male = useRef(() => { });
  useEffect(() => {
    const c = ref.current!, g = c.getContext('2d'); if (!g) return; let raf = 0; const lager = bilder.current;
    male.current = () => { if (raf) return; raf = requestAnimationFrame(() => {
      raf = 0; const dpr = Math.min(2, devicePixelRatio), w = c.clientWidth, h = c.clientHeight; if (!w || !h) return; if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) { c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); }
      let i = 0; const m = jetzt.current; while (i < track.d.length - 2 && track.d[i + 1] < m) i++; const t = Math.max(0, Math.min(1, (m - track.d[i]) / (track.d[i + 1] - track.d[i] || 1))), a = weg[i], b = weg[Math.min(weg.length - 1, i + 1)], x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
      const ox = x - w / 2, oy = y - h / 2; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = '#2a3448'; g.fillRect(0, 0, w, h);
      for (let ty = Math.floor(oy / K); ty * K < oy + h; ty++) for (let tx = Math.floor(ox / K); tx * K < ox + w; tx++) {
        if (ty < 0 || ty >= N) continue; const q = ((tx % N) + N) % N, k = q + '/' + ty; let im = lager.get(k); if (!im) { im = new Image(); im.crossOrigin = 'anonymous'; im.decoding = 'async'; im.onload = () => male.current(); im.src = satellite(Z, q, ty); lager.set(k, im); }
        if (im.complete && im.naturalWidth) g.drawImage(im, tx * K - ox, ty * K - oy, K + .5, K + .5); }
      g.fillStyle = 'rgba(11,18,32,.28)'; g.fillRect(0, 0, w, h);
      g.lineJoin = g.lineCap = 'round'; g.beginPath(); weg.forEach((q, n) => n ? g.lineTo(q[0] - ox, q[1] - oy) : g.moveTo(q[0] - ox, q[1] - oy)); g.lineWidth = 8; g.strokeStyle = 'rgba(11,18,32,.7)'; g.stroke(); g.lineWidth = 4; g.strokeStyle = '#e6ebf3'; g.stroke();
      g.beginPath(); g.arc(w / 2, h / 2, 9, 0, 7); g.fillStyle = '#fff'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#0b1220'; g.stroke();
    }); };
    male.current(); const ro = new ResizeObserver(() => male.current()); ro.observe(c);
    return () => { ro.disconnect(); cancelAnimationFrame(raf); male.current = () => { }; for (const im of lager.values()) { im.onload = null; im.src = ''; } lager.clear(); c.width = c.height = 0; };
  }, [track, weg]);
  useEffect(() => { male.current(); }, [d]);
  return <canvas ref={ref} className="wluft" aria-hidden="true" />;
}
