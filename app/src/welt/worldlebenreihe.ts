// Mehrere Läufer oder Radfahrer an derselben Stelle: Wer hat welchen Platz, und wo steht sein Namensschild? Reine Rechnung, ohne three.js
import { roadOf } from './worldgeo.ts';

export type Mitfahrer = { id: string; d: number; v: number; /** freier Platz links und rechts der Wegmitte in Metern */ links: number; rechts: number };
export type Rang = { /** seitlich in Metern, rechts positiv */ seite: number; /** so weit wird er nach hinten versetzt gezeichnet, wenn der Weg für alle nebeneinander zu schmal ist */ zurueck: number; spur: number };
/** So nah dürfen zwei nebeneinander sein, und so lang ist eine Reihe */
export const ENG = { run: { quer: .7, reihe: 1.5 }, bike: { quer: .85, reihe: 2.5 } } as const;

/** Verteilt die Plätze. vorher: das Ergebnis vom letzten Bild, damit niemand grundlos die Spur wechselt. Langsame bleiben rechts, wer überholt, zieht links vorbei, gleich Schnelle fahren nebeneinander */
export function reihen(rs: Mitfahrer[], sport: 'bike' | 'run', vorher?: Map<string, Rang>, /** Kennung der eigenen Figur, hinter der die Kamera steht */ ich?: string): Map<string, Rang> {
  const R = roadOf(sport), E = ENG[sport], out = new Map<string, Rang>(), alt = (r: Mitfahrer) => vorher?.get(r.id)?.spur ?? 99, spur = new Map<string, number>();
  const nah = (a: Mitfahrer, b: Mitfahrer) => { const hinten = a.d < b.d ? a : b, vorn = hinten === a ? b : a; return Math.abs(a.d - b.d) < (sport === 'bike' ? 7 : 5) + Math.min(10, Math.max(0, hinten.v - vorn.v) * 2.5); };
  const ordnung = [...rs].sort((a, b) => alt(a) - alt(b) || (Math.abs(a.v - b.v) > .3 ? a.v - b.v : 0) || (a.id < b.id ? -1 : 1));
  for (const a of ordnung) { const belegt = new Set<number>(); for (const b of rs) if (b !== a && spur.has(b.id) && nah(a, b)) belegt.add(spur.get(b.id)!); let k = 0; while (belegt.has(k)) k++; spur.set(a.id, k); }
  // Gruppe: alle, die über Nachbarn zusammenhängen. Sie teilen sich die schmalste Breite
  const offen = new Set(rs); for (const a of rs) { if (!offen.has(a)) continue; const g = [a]; offen.delete(a); for (let i = 0; i < g.length; i++) for (const b of [...offen]) if (nah(g[i], b)) { offen.delete(b); g.push(b); }
    const n = Math.max(...g.map(r => spur.get(r.id)!)) + 1, rand = sport === 'bike' ? .5 : .45, re = Math.max(0, Math.min(R.right, ...g.map(r => r.rechts - rand))), li = Math.max(0, Math.min(R.half - .6, ...g.map(r => r.links - rand))), breit = re + li, je = Math.max(1, Math.min(n, Math.floor(breit / E.quer + 1e-6) + 1)), abstand = je > 1 ? Math.min(R.lane, breit / (je - 1)) : 0;
    // Reicht die Breite nicht für alle, bleibt die eigene Figur, wo sie ist. Je Spur stehen die anderen in ihrer wirklichen Reihenfolge davor und dahinter, jeder so nah an seinem Meter, wie es der Abstand zulässt. Sonst stünde die ganze Schlange zwischen Kamera und Figur
    if (n > je && ich !== undefined && g.some(r => r.id === ich)) { for (let c = 0; c < je; c++) { const wo = (r: Mitfahrer) => r.d - .5 * (vorher?.get(r.id)?.zurueck ?? 0), l = g.filter(r => spur.get(r.id)! % je === c).sort((a, b) => wo(a) - wo(b)); if (!l.length) continue; const mitte = g.find(r => r.id === ich)!.d; let a = l.findIndex(r => r.id === ich); if (a < 0) a = l.reduce((m, r, i) => Math.abs(r.d - mitte) < Math.abs(l[m].d - mitte) ? i : m, 0);
      const setz = (i: number, p: number) => { const r = l[i]; out.set(r.id, { spur: spur.get(r.id)!, seite: re - c * abstand, zurueck: r.d - p }); return p; }; let p = setz(a, l[a].d); for (let i = a + 1; i < l.length; i++) p = setz(i, Math.max(l[i].d, p + E.reihe)); p = l[a].d; for (let i = a - 1; i >= 0; i--) p = setz(i, Math.min(l[i].d, p - E.reihe)); } continue; }
    for (const r of g) { const k = spur.get(r.id)!, reihe = Math.floor(k / je); out.set(r.id, { spur: k, seite: re - k % je * abstand, zurueck: reihe * E.reihe }); } }
  // Versetzt gezeichnet darf niemand in jemanden geraten, der wirklich dort ist
  for (let go = 0; go < 6; go++) { let gut = true; for (const a of rs) for (const b of rs) { const p = out.get(a.id)!, q = out.get(b.id)!; if (a === b || a.id === ich || p.zurueck <= 0 && q.zurueck <= 0 || p.zurueck < q.zurueck || p.zurueck === q.zurueck && (p.zurueck === 0 || p.spur < q.spur) || Math.abs(p.seite - q.seite) >= E.quer - .02) continue; const l = a.d - p.zurueck - (b.d - q.zurueck); if (Math.abs(l) < E.reihe - .02) { p.zurueck += E.reihe + l; gut = false; } } if (gut) break; }
  return out;
}

/** Namensschilder: x, y ist die Mitte unten, b und h die Größe in Pixeln, fern die Entfernung. Liefert je Schild, wie weit es nach oben rückt, damit keines ein anderes verdeckt; das nächste bleibt, wo es ist */
export function schilder(l: { x: number; y: number; b: number; h: number; fern: number }[]): number[] {
  const hoch = l.map(() => 0), fertig: number[] = []; for (const i of l.map((_, i) => i).sort((a, b) => l[a].fern - l[b].fern)) { const s = l[i]; for (let go = 0; go < l.length; go++) { const j = fertig.find(k => Math.abs(l[k].x - s.x) < (l[k].b + s.b) / 2 + 4 && Math.abs(l[k].y - hoch[k] - (s.y - hoch[i])) < (l[k].h + s.h) / 2 + 3); if (j === undefined) break; hoch[i] = s.y - (l[j].y - hoch[j]) + (l[j].h + s.h) / 2 + 4; } fertig.push(i); } return hoch;
}
