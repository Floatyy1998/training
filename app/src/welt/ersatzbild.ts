// Fehlt ein eigenes Bild oder kommt es kaputt an, darf die Welt nicht stehen bleiben: Erst folgt ein zweiter Versuch, dann die andere Größe derselben Datei,
// zuletzt ein einfarbiges Bild, das zur Art des Bildes passt. Gemeldet wird jede Datei genau einmal.
import { einmal, hole } from './adresse.ts';

/** Dieselbe Datei in anderer Größe: alpen_c.webp und alpen_c_k.webp, klar-8k.webp und klar-4k.webp */
export function ersatzNamen(u: string): string[] {
  const m = /^(.*?)(\.\w+)$/.exec(u); if (!m) return []; const [, a, e] = m;
  if (/-\dk$/.test(a)) return ['4k', '2k'].map(k => a.replace(/\dk$/, k) + e).filter(q => q !== u);
  return [/_k$/.test(a) ? a.slice(0, -2) + e : a + '_k' + e];
}
/** Neutrale Farbe je Art: Relief eben, Glanz matt, Wellen glatt, Gischt keine, sonst ein stumpfer Steinton */
export function ersatzFarbe(u: string): [number, number, number] {
  const n = u.replace(/^.*\//, '').replace(/\.\w+$/, '').replace(/_k$/, '');
  if (/(_n|_fn|_nk|normal)$/.test(n) || n.startsWith('wellen')) return [128, 128, 255];
  if (/(_orm|_ork|_o|_form)$/.test(n)) return [255, 230, 0];
  if (/^(boe|schaum)/.test(n) || /-g$/.test(n)) return [0, 0, 0];
  return /-\dk$/.test(n) ? [186, 206, 226] : [150, 145, 134];
}
/** Ruft lade mit der Adresse, dann mit ihren Ersatznamen. Klappt nichts, entsteht das einfarbige Bild */
export async function sicher<T>(u: string, lade: (u: string) => Promise<T>, leer: (farbe: [number, number, number]) => T | Promise<T>, pause = 300): Promise<T> {
  let grund: unknown; for (const [i, q] of [u, u, ...ersatzNamen(u)].entries()) { if (i === 1) await new Promise(r => setTimeout(r, pause)); try { const t = await lade(q); if (i > 1) einmal(u, 'andere Größe'); return t; } catch (e) { grund = e; } }
  einmal(u, grund); return leer(ersatzFarbe(u));
}
/** Einfarbige Fläche, 4 mal 4 Bildpunkte */
export function flaeche([r, g, b]: [number, number, number]): OffscreenCanvas { const c = new OffscreenCanvas(4, 4), x = c.getContext('2d')!; x.fillStyle = `rgb(${r},${g},${b})`; x.fillRect(0, 0, 4, 4); return c; }
/** Eigenes Bild als ImageBitmap, nie mit Fehler */
export const rohbild = (u: string, o: ImageBitmapOptions = {}): Promise<ImageBitmap> => sicher(u, async q => { const r = await hole(q); if (!r.ok) throw new Error(q + ' ' + r.status); return createImageBitmap(await r.blob(), o); }, f => createImageBitmap(flaeche(f)));
