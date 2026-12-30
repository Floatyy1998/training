// Leuchtreklame der großen Vergnügungsviertel (Shibuya, Dotonbori, Times Square …), Teil 1: reine Rechnung ohne three, läuft im Faden. Gezeichnet wird in worldreklamebild.ts.
// Jede Tafel hängt an einer echten Hauswand der Karte, die zu einer Straße schaut: Bildschirme und Tafeln vor der Wand, Ausleger quer dazu, Schilder auf dem Dach. Was darauf steht, ist erfunden
import { REKLAMEFELDER, type Reklameart } from './worldreklamefelder.ts';

/** Viertel, in denen abends die Wände leuchten: Breite, Länge, Umkreis in Metern, Dichte 0 bis 1 */
const VIERTEL: readonly (readonly [number, number, number, number])[] = [
  [35.6597, 139.7003, 260, 1] /* Shibuya, Kreuzung */, [35.6612, 139.6985, 260, .7] /* Center-gai */, [35.6943, 139.7022, 380, .95] /* Kabukicho */, [35.6985, 139.7715, 360, .8] /* Akihabara */, [35.7296, 139.7130, 260, .7] /* Ikebukuro */, [35.6717, 139.7640, 340, .45] /* Ginza */,
  [34.6687, 135.5013, 330, 1] /* Dotonbori */, [43.0555, 141.3530, 330, .8] /* Susukino */, [40.7580, -73.9855, 330, 1] /* Times Square */, [51.5100, -.1347, 90, .7] /* Piccadilly Circus */, [22.3193, 114.1694, 420, .6] /* Mong Kok */, [22.2800, 114.1840, 320, .6] /* Causeway Bay */,
  [37.5636, 126.9850, 330, .7] /* Myeong-dong */, [25.0422, 121.5070, 280, .8] /* Ximending */, [31.2350, 121.4745, 380, .6] /* Nanjing-Straße */, [13.7460, 100.5340, 300, .5] /* Siam */,
];
/** Wie dicht hier die Leuchtreklame hängt: 0 fast überall, 1 mitten in Shibuya. Zum Rand des Viertels nimmt sie ab */
export function leuchtviertel(lat: number, lon: number, rand = 0): number {
  let k = 0; for (const [a, o, r, d] of VIERTEL) { const q = Math.hypot((lat - a) * 111320, (lon - o) * 111320 * Math.cos(a * Math.PI / 180)) - rand; if (q < r) k = Math.max(k, d * Math.min(1, (r - q) / (r * .35))); } return k;
}
/** Plätze, auf die alle Wände ringsum schauen: Breite, Länge, Umkreis. Dort hängen Tafeln an jeder Wand zum Platz, auch über eine breite Kreuzung hinweg */
const PLATZ: readonly (readonly [number, number, number])[] = [[35.65952, 139.70052, 130], [40.7580, -73.9855, 130], [51.5100, -.1347, 70], [34.6687, 135.5013, 70]];
export const leuchtplatz = (lat: number, lon: number): readonly [number, number, number] | null => PLATZ.find(([a, o]) => Math.hypot((lat - a) * 111320, (lon - o) * 111320 * Math.cos(a * Math.PI / 180)) < 2500) ?? null;
/** Zahlen je Tafel: Mitte x, y, z, Richtung nach vorn x, z, Breite, Höhe, Tiefe, Feld im Bogen, Boden vor dem Haus */
export const REKLAME = 10;
const nach = (a: Reklameart) => REKLAMEFELDER.flatMap((f, i) => f[0] === a ? [i] : []), SCHIRM = nach('schirm'), TAFEL = nach('tafel'), HOCH = nach('hoch'), BAND = nach('band'), BLECH = nach('blech')[0], form = (i: number) => REKLAMEFELDER[i][3] / REKLAMEFELDER[i][4];
/** Shibuya: Ein Bild kann in n senkrechte Streifen geteilt sein (gewölbter Bildschirm): Der Bruchteil der Feldnummer trägt Nummer und Zahl der Streifen */ export const streifen = (feld: number, i: number, n: number) => feld + (i * 32 + n) / 1024, streifenVon = (l: number): [feld: number, i: number, n: number] => { const f = Math.floor(l), q = Math.round((l - f) * 1024); return q ? [f, q >> 5, q & 31] : [f, 0, 1]; };
export const istSchirm = (feld: number) => REKLAMEFELDER[Math.floor(feld)]?.[0] === 'schirm', istAusleger = (feld: number) => REKLAMEFELDER[Math.floor(feld)]?.[0] === 'hoch', leuchtetFeld = (feld: number) => feld !== BLECH;
export const SCHIRME: readonly number[] = SCHIRM;
type Haus = { ring: ArrayLike<number>; y: number; h: number; saat: number; vorn?: [number, number]; schau?: ArrayLike<number> };
/** haeuser: die Häuser einer Kachel, kraft: siehe leuchtviertel am Ort des Hauses, zu: steht dort etwas im Weg (ein anderes Haus)? */
export function reklamen(haeuser: readonly Haus[], kraft: (x: number, z: number) => number, platz: readonly [number, number, number] | null = null, hoechstens = 420): Float32Array {
  const aus: number[] = [], da = haeuser.map(h => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let i = 0; i < h.ring.length; i += 2) { a = Math.min(a, h.ring[i]); c = Math.max(c, h.ring[i]); b = Math.min(b, h.ring[i + 1]); d = Math.max(d, h.ring[i + 1]); } return { h, a, b, c, d, k: kraft((a + c) / 2, (b + d) / 2) }; });
  const drin = (r: ArrayLike<number>, x: number, z: number) => { let q = false; for (let i = 0, n = r.length >> 1, j = n - 1; i < n; j = i++) { const zi = r[i * 2 + 1], zj = r[j * 2 + 1]; if (zi > z !== zj > z && x < (r[j * 2] - r[i * 2]) * (z - zi) / (zj - zi) + r[i * 2]) q = !q; } return q; };
  const verbaut = (selbst: Haus, x: number, z: number, y: number) => da.some(q => q.h !== selbst && x > q.a && x < q.c && z > q.b && z < q.d && q.h.y + q.h.h > y && drin(q.h.ring, x, z));
  for (const { h, k } of /* Shibuya: Was am Platz steht, kommt zuerst dran, ehe die Höchstzahl erreicht ist */ da.filter(q => q.k > .02).map(q => ({ ...q, r: q.k + (platz ? Math.max(0, 2 - 2 * Math.hypot((q.a + q.c) / 2 - platz[0], (q.b + q.d) / 2 - platz[1]) / platz[2]) : 0) })).sort((a, b) => b.r - a.r)) {
    if (h.h < 6 || aus.length >= hoechstens * REKLAME) continue; let s = (h.saat ^ 0x5bd1e995) >>> 0; const w = () => { s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 >>> 0; return ((s ^ s >>> 13) >>> 0) / 4294967296; }, eins = (l: readonly number[]) => l[Math.floor(w() * l.length)];
    const R = h.ring, n = R.length >> 1; let F = 0; for (let i = 0, j = n - 1; i < n; j = i++) F += R[j * 2] * R[i * 2 + 1] - R[i * 2] * R[j * 2 + 1]; let dach = false;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, X0 = R[i * 2], Z0 = R[i * 2 + 1], DX = R[j * 2] - X0, DZ = R[j * 2 + 1] - Z0, lang = Math.hypot(DX, DZ); if (lang < 4.2) continue; const ux = DX / lang, uz = DZ / lang, stuecke = Math.min(6, Math.ceil(lang / 24));
      /* Lange Wände in Stücken: Jedes trägt eigene Tafeln */ for (let st = 0; st < stuecke; st++) { const L = lang / stuecke, dx = ux * L, dz = uz * L, x0 = X0 + dx * st, z0 = Z0 + dz * st, r = F > 0 ? 1 : -1, nx = uz * r, nz = -ux * r, mx = x0 + dx / 2, mz = z0 + dz / 2;
      let schau = false; if (h.vorn && stuecke < 3) { const a = h.vorn[0] - mx, b = h.vorn[1] - mz, q = Math.hypot(a, b); schau = q < 45 && a * nx + b * nz > .45 * q; } for (let e = 0; !schau && h.schau && e + 4 < h.schau.length; e += 5) schau = Math.hypot(h.schau[e] - X0, h.schau[e + 1] - Z0) < .3 && Math.hypot(h.schau[e + 2] - X0 - DX, h.schau[e + 3] - Z0 - DZ) < .3 || Math.hypot(h.schau[e + 2] - X0, h.schau[e + 3] - Z0) < .3 && Math.hypot(h.schau[e] - X0 - DX, h.schau[e + 1] - Z0 - DZ) < .3;
      const amPlatz = !!platz && (() => { const a = platz[0] - mx, b = platz[1] - mz, q = Math.hypot(a, b); return q < platz[2] && a * nx + b * nz > .3 * q && [9, 16, 24].every(v => v > q || !verbaut(h, mx + nx * v, mz + nz * v, h.y + 7)); })(); if (amPlatz) schau = true; const unten = h.y + 4.7, oben = h.y + h.h - .5, hoch = oben - unten; if (!schau || hoch < 1.4 || verbaut(h, mx + nx * 3.5, mz + nz * 3.5, unten + 1)) continue;
      const setz = (q: number, y: number, b: number, hh: number, t: number, feld: number, vor = 0) => aus.push(mx + ux * q + nx * (t / 2 + .12 + vor), y, mz + uz * q + nz * (t / 2 + .12 + vor), nx, nz, b, hh, t, feld, h.y); let links = -L / 2 + .5, rechts = L / 2 - .5;
      // Ausleger an einem Ende der Wand: schmal und hoch, von beiden Seiten zu lesen. Mindestens 4,7 m über dem Gehweg
      if (hoch > 4.5 && w() < .35 + .5 * k) { const f = eins(HOCH), hh = Math.min(hoch * .85, 5 + 4.5 * w()), b = hh * form(f), seite = w() < .5 ? -1 : 1, q = seite * (L / 2 - .35), y = unten + hh / 2 + (hoch - hh) * .35 * w(); aus.push(mx + ux * q + nx * (b / 2 + .3), y, mz + uz * q + nz * (b / 2 + .3), ux, uz, b, hh, .3, f, h.y); if (seite < 0) links += .5; else rechts -= .5; }
      const breit = rechts - links, mitte = (links + rechts) / 2; /** bis hierhin hinunter reichen die Reihen der Tafeln */ let fuss = unten;
      if (amPlatz && hoch > 6.5 && breit > 7.5 && w() < .75) {
        // Am Platz sitzt der Bildschirm tief genug, dass man ihn von der Straße sieht; die Wand darüber gehört den Tafeln
        const f = eins(SCHIRM), g = eins(BAND), b = Math.min(breit * .92, 19, (hoch - 1.4) * form(f)), hh = b / form(f), bh = b * .8 / form(g), y0 = unten + (hoch - hh > bh + .4 ? bh + .3 : 0); if (y0 > unten) setz(mitte, unten + bh / 2, b * .8, bh, .26, g); setz(mitte, y0 + hh / 2, b, hh, .42, f); fuss = y0 + hh + .5;
      } else if (hoch > 6.5 && breit > 7.5 && w() < .3 + .45 * k) {
        // Ein großer Bildschirm in der oberen Hälfte, darunter ein Band mit Schrift
        const f = eins(SCHIRM), b = Math.min(breit * .86, 16, hoch * .72 * form(f)), hh = b / form(f), y = Math.max(unten + 1.8 + hh / 2, oben - hh / 2 - Math.min(3, (hoch - hh) * .3)); setz(mitte, y, b, hh, .42, f);
        fuss = oben; const g = eins(BAND), bb = Math.min(breit * .86, 11), bh = bb / form(g); if (y - hh / 2 - bh - .3 > unten) setz(mitte, y - hh / 2 - .3 - bh / 2, bb, bh, .26, g);
      }
      if (oben - fuss > 1.4) {
        // Tafeln in Reihen und Spalten, wie sie die Mieter übereinander hängen
        const sp = Math.max(1, Math.min(3, Math.round(breit / 5.4))), jeb = breit / sp; let y = oben; const voll = amPlatz ? .95 : .42 + .5 * k;
        for (let z = 0; z < 7; z++) { const schmal = w() < .3, f0 = eins(schmal ? BAND : TAFEL), bb = Math.min(jeb - .3, 6.4), hh = bb / form(f0); if (y - hh < fuss) break; for (let c = 0; c < sp; c++) if (w() < voll) { const f = c ? eins(schmal ? BAND : TAFEL) : f0; setz(links + jeb * (c + .5), y - hh / 2, bb, hh, .24, f); } y -= hh + .35; }
      }
      // Auf dem Flachdach mittelhoher Häuser: eine Tafel auf Stützen, höchstens eine je Haus
      if (!dach && h.h > 9 && h.h < 48 && breit > 6 && w() < (amPlatz ? .85 : .55 * k)) { dach = true; const f = eins(w() < .45 ? SCHIRM : TAFEL), b = Math.min(breit * .8, 11), hh = b / form(f), y = h.y + h.h + 1.3 + hh / 2; setz(mitte, y, b, hh, .35, f, -1.1); for (const q of [-.42, 0, .42]) setz(mitte + q * b, h.y + h.h + hh * .4, .16, hh * .8 + 1.4, .16, BLECH, -1.3); }
    } }
  }
  return Float32Array.from(aus);
}
/** Bildschirme wechseln ihr Bild, ihr Licht auf der Straße bleibt im Mittel gleich */ const SCHIRMTON = [5, 6, 7].map(k => SCHIRM.reduce((s, i) => s + (REKLAMEFELDER[i][k] as number), 0) / SCHIRM.length);
/** Das Licht der Tafeln auf der Straße, als Lampen für die Lichtkarte (worldnacht.ts): kräftige Farbe, weicher Fleck ein paar Meter vor der Wand */
export function reklamelampen(l: ArrayLike<number>): number[] {
  const aus: number[] = []; for (let i = 0; i + REKLAME <= l.length; i += REKLAME) { const f = REKLAMEFELDER[Math.floor(l[i + 8])]; if (!f || f[0] === 'blech') continue; const boden = l[i + 9], hoch = l[i + 1] - boden, F = l[i + 5] * l[i + 6]; if (hoch > 26) continue;
    const ton = f[0] === 'schirm' ? SCHIRMTON : [f[5], f[6], f[7]], m = Math.max(...ton, .05), c = ton.map(v => (f[0] === 'schirm' ? .5 : .24) + (f[0] === 'schirm' ? .5 : .76) * v / m), quer = f[0] === 'hoch', vor = quer ? 0 : 3.2 + Math.min(5, F / 14), y = Math.min(6.5, hoch); /* Die Lichtkarte kennt je Feld nur eine Höhe: alle Tafeln auf der Höhe der Ladenlampen, sonst schneiden sich an der Wand schräge Kanten */ aus.push(l[i] + l[i + 3] * vor, boden + Math.min(3, y), l[i + 2] + l[i + 4] * vor, c[0], c[1], c[2], 0, Math.min(4.6, .5 + F / 17) * Math.min(1, .35 + m) * Math.min(1, 14 / Math.max(6, hoch)), 17 + Math.min(22, F * .3), Math.max(4, y, Math.min(14, hoch * .8)));
    /* Große Wände erhellen die ganze Kreuzung davor: ein zweiter, breiter und schwacher Fleck */ if (F > 38 && !quer) aus.push(l[i] + l[i + 3] * 21, boden + 3, l[i + 2] + l[i + 4] * 21, c[0], c[1], c[2], 0, Math.min(1.5, F / 75), 36, 16); }
  return aus;
}
