import { useEffect, useRef, useState } from 'react';
import { at, type Track } from '../lib/geo';
import type { Spot } from '../lib/placepick';
let worker: Worker | null = null, count = 0; const waiting = new Map<number, (s: Spot | null) => void>();
function ask(key: string, lat: number, lon: number) {
  if (!worker) { worker = new Worker(new URL('../lib/place.worker.ts', import.meta.url), { type: 'module' }); worker.onmessage = (e: MessageEvent<{ id: number; spot: Spot | null }>) => { waiting.get(e.data.id)?.(e.data.spot); waiting.delete(e.data.id); }; worker.onerror = () => { waiting.forEach(f => f(null)); waiting.clear(); }; }
  const id = ++count; return new Promise<Spot | null>(ok => { waiting.set(id, ok); worker!.postMessage({ id, key, lat, lon }); });
}

/** Auf welcher Strecke und wo man gerade ist */
export function Where({ name, routeKey, track, d }: { name: string; routeKey: string; track: Track; d: number }) {
  const [spot, setSpot] = useState<Spot | null>(null), now = useRef(d); now.current = d;
  useEffect(() => {
    let live = true, busy = false, seen = -1e9, next = 0; setSpot(null);
    // Alle 15 m nachsehen. Klappt es nicht, erst nach einer Weile wieder
    const look = async () => { const m = now.current; if (busy || Date.now() < next || Math.abs(m - seen) < 15) return; busy = true; const p = at(track, m), s = await ask(routeKey, p.lat, p.lon); busy = false; if (!live) return; if (s) { seen = m; next = Date.now() + 2000; setSpot(s); } else next = Date.now() + 20000; };
    look(); const i = setInterval(look, 1000); return () => { live = false; clearInterval(i); };
  }, [routeKey, track]);
  const parts = [spot?.street, spot?.area].filter(Boolean);
  return <div className="where"><b>{name}</b>{!!parts.length && <span>{parts.map((p, i) => <span key={i}>{p}{i < parts.length - 1 && ', '}</span>)}</span>}</div>;
}
