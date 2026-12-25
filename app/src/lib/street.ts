// Straßenbilder von Mapillary. Der Schlüssel ist ein öffentlicher Lesezugang und steht nur in .env.local
import index from './street.json';
import yes from './street-google.json';
import { google } from './google';
import type { Track } from './geo';
import { load, save } from './store';
import { coverage, lookup, type Shot } from './streetpick';

const TOKEN = import.meta.env.VITE_MAPILLARY as string | undefined, known = index as Record<string, number>;
/** Weniger lohnt sich nicht: dann wäre fast nur die Karte zu sehen */
export const ENOUGH = .3;
const own = (key: string) => !key.startsWith('c.');
/** Anteil mit Bildern in Prozent bei mitgelieferten Strecken */
export const streetShare = (key: string) => known[key.slice(2)] ?? 0;
const byGoogle = new Set(yes as string[]);
/** Lohnt sich die Straßenansicht auf einer mitgelieferten Strecke? */
export const goodStreet = (key: string) => !google.off && byGoogle.has(key.slice(2)) || streetShare(key) >= 50;
/** Gibt es eine Straßenansicht? Bei eigenen Strecken zeigt das erst die Suche */
export const hasStreet = (key: string | null | undefined): key is string => !!TOKEN && !!key && (own(key) || streetShare(key) >= ENOUGH * 100);

save('strassen', null); // alte Auswahl ohne Bildqualität
const cache = new Map<string, Promise<Shot[]>>();
/** Bilder entlang der Strecke, leer wenn es zu wenige gibt */
export function shotsFor(key: string, track: Track): Promise<Shot[]> {
  // Nicht gespeicherte Strecken heißen alle gleich, deshalb gehört die Form zur Kennung
  if (own(key)) key += `.${track.d.length}.${track.lat[0].toFixed(4)}.${track.lon[track.lon.length - 1].toFixed(4)}`;
  let p = cache.get(key);
  if (!p) { p = own(key) ? search(key, track) : fetch(`/strasse/${key.slice(2)}.json`).then(r => r.json()).then(unpack); cache.set(key, p); p.catch(() => cache.delete(key)); }
  return p;
}
/** Kurzform: Nummern und Abstände abwechselnd */
export const unpack = (v: [string, number][]): Shot[] => { let d = 0; return v.map(([id, gap]) => ({ id, d: d += gap })); };
function search(key: string, track: Track) {
  const saved = load<Record<string, Shot[]>>('strassenbilder', {}); if (saved[key]) return Promise.resolve(saved[key]);
  return new Promise<Shot[]>((ok, no) => {
    const w = new Worker(new URL('./street.worker.ts', import.meta.url), { type: 'module' }), end = () => w.terminate();
    w.onerror = () => { end(); no(new Error('Suche abgebrochen')); };
    w.onmessage = (e: MessageEvent<{ shots?: Shot[]; error?: string }>) => {
      end(); if (!e.data.shots) return no(new Error(e.data.error));
      const s = coverage(e.data.shots, track.d[track.d.length - 1]) >= ENOUGH ? e.data.shots : [];
      // Nur die letzten Strecken behalten, der Speicher im Browser ist klein
      save('strassenbilder', Object.fromEntries([...Object.entries(load<Record<string, Shot[]>>('strassenbilder', {})).slice(-3), [key, s]])); ok(s);
    };
    w.postMessage({ track: { lat: track.lat, lon: track.lon, d: track.d, ele: [], g: [] }, token: TOKEN });
  });
}

export type Info = { id: string; width: number; height: number; /** Himmelsrichtung nach Kamera, Spalten hintereinander */ rot: number[]; dir: number; pano: boolean; at: number; small: string; big: string; by: string };
type Raw = { id: string; width?: number; height?: number; computed_rotation?: number[]; computed_compass_angle?: number; compass_angle?: number; is_pano?: boolean; captured_at: number; thumb_1024_url?: string; thumb_2048_url?: string; creator?: { username?: string } };
export async function details(ids: string[]): Promise<Info[]> {
  const got = await lookup<Raw>(ids, 'id,width,height,computed_rotation,computed_compass_angle,compass_angle,is_pano,captured_at,thumb_1024_url,thumb_2048_url,creator', TOKEN!);
  return Object.values(got).filter(x => x.thumb_2048_url || x.thumb_1024_url).map(x => ({ id: x.id, width: x.width ?? 0, height: x.height ?? 0, rot: rotation(x.computed_rotation, x.computed_compass_angle ?? x.compass_angle ?? 0), dir: x.computed_compass_angle ?? x.compass_angle ?? 0, pano: !!x.is_pano, at: x.captured_at, small: x.thumb_1024_url ?? x.thumb_2048_url!, big: x.thumb_2048_url ?? x.thumb_1024_url!, by: x.creator?.username ?? '' }));
}
/** Lage der Kamera aus Drehachse mal Winkel. Fehlt sie, steht die Kamera gerade und schaut zum Kompasswert */
export function rotation(r: number[] | undefined, compass: number): number[] {
  if (r?.length !== 3) { const s = Math.sin(compass * Math.PI / 180), c = Math.cos(compass * Math.PI / 180); return [c, 0, s, -s, 0, c, 0, -1, 0]; }
  const a = Math.hypot(...r) || 1e-9, [x, y, z] = r.map(v => v / a), c = Math.cos(a), s = Math.sin(a), k = 1 - c;
  return [c + x * x * k, y * x * k + z * s, z * x * k - y * s, x * y * k - z * s, c + y * y * k, z * y * k + x * s, x * z * k + y * s, y * z * k - x * s, c + z * z * k];
}
/** Schärfere Fassung eines Rundum-Bilds in Kacheln, bis 4096 Pixel breit. null, wenn es keine gibt */
export async function sharpTiles(i: Info) {
  const f = 2 ** (Math.ceil(Math.log2(Math.max(i.width, i.height, 1))) - 12); if (f < 1) return null;
  try {
    const r = await fetch(`https://graph.mapillary.com/${i.id}/tiles?z=12&fields=url,x,y&access_token=${encodeURIComponent(TOKEN!)}`, { signal: AbortSignal.timeout(8000) }), tiles = ((await r.json()).data ?? []) as { url: string; x: number; y: number }[];
    const width = Math.ceil(i.width / f), height = Math.ceil(i.height / f); return tiles.length === Math.ceil(width / 1024) * Math.ceil(height / 1024) && tiles.every(t => t.url) ? { width, height, tiles } : null;
  } catch { return null; }
}
