// Denkmäler, Grabungen und Schutzgebiete aus der Karte: Dort stehen keine Strommasten, Straßenlaternen, Stadtbänke oder parkenden Autos. Reine Rechnung, läuft im Worker.
// Die Zeichen kommen aus der Kachel selbst (Ebenen park und poi), darum gilt es auch für hochgeladene Strecken
import { magnete, type Magnete } from './worldlebenplatz.ts';
type Punkt = { x: number; y: number }; export type Ebene = (name: string, je: (f: { type: number; loadGeometry(): Punkt[][] }, p: Record<string, unknown>, l: { extent: number }) => void) => void;
/** 0 nichts, 1 Natur, 2 geschützte Stadt oder Welterbe, 3 Grabung oder Denkmal */ export type Schutzart = 0 | 1 | 2 | 3;
export type Schutz = { art(x: number, z: number): Schutzart; /** Ruinen im Umkreis */ ruinen(x: number, z: number, r: number): number; /** Burg oder Schloss im Umkreis? */ burg(x: number, z: number, r: number): boolean; /** was Menschen anzieht: Märkte, Sehenswürdigkeiten, Denkmäler */ magnet?: Magnete };
export const schutzart = (klasse: string): Schutzart => /histor|h[ií]st[oó]r|arch|arqueol|monument|ruin/i.test(klasse) ? 3 : /protected|old.?town|altstadt|heritage|welterbe/i.test(klasse) ? 2 : 1;

export function schutzgebiete(ebene: Ebene, welt: (u: number, v: number) => [number, number]): Schutz {
  const G: { a: Schutzart; ringe: number[][]; k: [number, number, number, number] }[] = [], R: number[] = [], B: number[] = [], magnet = magnete();
  ebene('park', (f, p, l) => { if (f.type !== 3) return; const ringe = f.loadGeometry().map(r => r.flatMap(q => welt(q.x / l.extent, q.y / l.extent))), k: [number, number, number, number] = [1e9, 1e9, -1e9, -1e9]; for (const r of ringe) for (let i = 0; i < r.length; i += 2) { k[0] = Math.min(k[0], r[i]); k[1] = Math.min(k[1], r[i + 1]); k[2] = Math.max(k[2], r[i]); k[3] = Math.max(k[3], r[i + 1]); } G.push({ a: schutzart(String(p.class ?? '')), ringe, k }); });
  ebene('poi', (f, p, l) => { if (f.type !== 1) return; const q = f.loadGeometry()[0]?.[0]; if (!q) return; magnet.dazu(p, ...welt(q.x / l.extent, q.y / l.extent)); if (p.class === 'castle') (/^(ruins|archaeological_site)$/.test(String(p.subclass)) ? R : B).push(...welt(q.x / l.extent, q.y / l.extent)); });
  const zahl = (l: number[], x: number, z: number, r: number) => { let n = 0; for (let i = 0; i < l.length; i += 2) if (Math.hypot(l[i] - x, l[i + 1] - z) < r) n++; return n; };
  return { art(x, z) { let a: Schutzart = 0; for (const g of G) { if (g.a <= a || x < g.k[0] || x > g.k[2] || z < g.k[1] || z > g.k[3]) continue; let drin = false; for (const r of g.ringe) for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > z !== r[j + 1] > z && x < (r[j] - r[i]) * (z - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) drin = !drin; if (drin) a = g.a; } return a; }, ruinen: (x, z, r) => zahl(R, x, z, r), burg: (x, z, r) => zahl(B, x, z, r) > 0, magnet };
}

/** mast: hier steht kein Strommast. alles: hier steht gar nichts aus der Stadt. Häuser zählen im Umkreis von 150 m; wueste: Sand- und Wüstengegend */
export function verboten(S: Schutz | undefined, haeuser: readonly ArrayLike<number>[], wueste: boolean): (x: number, z: number) => { mast: boolean; alles: boolean } {
  const mitte = new Float32Array(haeuser.length * 2); haeuser.forEach((h, i) => { let a = 0, b = 0; for (let k = 0; k < h.length; k += 2) { a += h[k]; b += h[k + 1]; } mitte[i * 2] = a / (h.length / 2); mitte[i * 2 + 1] = b / (h.length / 2); }); const merk = new Map<number, { mast: boolean; alles: boolean }>();
  return (x, z) => { const a = Math.round(x / 20), b = Math.round(z / 20), key = (a + 40000) * 80001 + b, da = merk.get(key); if (da) return da; const X = a * 20, Z = b * 20; let n = 0; for (let i = 0; i < mitte.length && n < 13; i += 2) if (Math.abs(mitte[i] - X) < 150 && Math.hypot(mitte[i] - X, mitte[i + 1] - Z) < 150) n++;
    const art = S?.art(X, Z) ?? 0, alles = !!S && (S.ruinen(X, Z, 150) >= 3 || art === 3 && (n <= 12 || S.ruinen(X, Z, 400) >= 3) || art > 0 && n <= 12 && S.ruinen(X, Z, 400) > 0), e = { alles, mast: alles || art >= 2 || art === 1 && n <= 12 || !!S?.burg(X, Z, 120) || wueste && n < 4 }; merk.set(key, e); return e; };
}
