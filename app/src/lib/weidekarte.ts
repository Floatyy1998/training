// Umfeld für die Weidetiere in der laufenden Welt: holt fehlende Kartenkacheln nach und merkt sich die Bebauung in Feldern von 40 m. Fehlt die Karte, stehen dort keine Tiere
import { dichte, flaeche, GROB, type Dichte, type Kacheln, type Land, type Umfeld } from './weideland.ts';

/** Fehlt eine Kachel, wird sie nach dieser Zeit noch einmal geholt (ms) */
const NOCHMAL = 20000;
export type Weidekarte = { umfeld(x: number, z: number): Umfeld | null | undefined; dispose(): void };
/** lat, lon: Mittelpunkt der Welt wie in worldgeo.ts. holen: lädt eine Kachel "z/x/y", null wenn sie fehlt */
export function weidekarte(lat: number, lon: number, holen: (k: string) => Promise<Land | null>, jetzt: () => number = () => performance.now()): Omit<Weidekarte, 'dispose'> {
  const kx = 111320 * Math.cos(lat * Math.PI / 180), kz = 110540, lager = new Map<string, Land | null | undefined>(), zeit = new Map<string, number>(), merk = new Map<number, Dichte>();
  const hol = (z: number): Kacheln => (x, y) => { const k = `${z}/${x}/${y}`, l = lager.get(k); if (l) return l; const t = zeit.get(k); if (t === undefined || l === null && jetzt() - t > NOCHMAL) { zeit.set(k, jetzt()); lager.set(k, undefined); holen(k).then(v => { lager.set(k, v); zeit.set(k, jetzt()); }, () => { lager.set(k, null); zeit.set(k, jetzt()); }); } return lager.get(k); };
  const nah = hol(14), fern = hol(GROB);
  return { umfeld(x, z) { const la = lat - z / kz, lo = lon + x / kx, k = Math.round(x / 40) * 1048576 + Math.round(z / 40); let d: Dichte | null | undefined = merk.get(k); if (!d) { d = dichte(nah, fern, la, lo); if (d) merk.set(k, d); if (merk.size > 6000) merk.clear(); } return d && { ...d, ...flaeche(nah, la, lo) }; } };
}
/** Dasselbe mit eigenem Faden im Browser */
export function weidekarteImBrowser(lat: number, lon: number): Weidekarte {
  let w: Worker | null = null; const offen = new Map<string, (l: Land | null) => void>();
  const K = weidekarte(lat, lon, k => new Promise(gut => { if (!w) { w = new Worker(new URL('./weideland.worker.ts', import.meta.url), { type: 'module' }); w.onmessage = (e: MessageEvent<{ k: string; land: Land | null }>) => { offen.get(e.data.k)?.(e.data.land); offen.delete(e.data.k); }; w.onerror = () => { for (const f of offen.values()) f(null); offen.clear(); }; } offen.set(k, gut); w.postMessage(k); }));
  return { umfeld: K.umfeld, dispose() { w?.terminate(); w = null; offen.clear(); } };
}
