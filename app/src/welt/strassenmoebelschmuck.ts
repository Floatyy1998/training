// Schmuck über einer Ladenstraße: Laternenreihen unter den Ladenschildern, Zweige der Jahreszeit an den Traufen, Tafeln an Drähten quer über die Straße.
// Bisher nur die Nakamise in Asakusa. Ihre Buden baut scripts/blender/mark_asien_nakamise.py, von dort stammen Lage und Maße (Achsen: x nach Osten, y nach Norden, gedreht um nord)
export type Schmuckart = 'lampions' | 'zweige' | 'tafel';
/** Budenreihe: x vorn und y am Südende, x vorn und y am Nordende */ type Reihe = readonly [number, number, number, number];
const NAKAMISE = { lat: 35.7125, lon: 139.7965, nord: 5.2, /** Breite einer Bude */ bude: 2.7, /** Unterkante der Schilder, Traufe, First; First so weit hinter der Front */ schild: 2.62, traufe: 3.6, first: 4.8, tief: 2.3,
  ost: [[6.1, -139, 5.8, -112.6], [6, -110.9, 5.8, -77], [5.7, -72.5, 5.5, -41.6], [5.4, -39.6, 5.1, -10.6], [5.9, -4.6, 5.6, 32.6], [4.9, 43.8, 4.6, 70.6], [4.4, 72.4, 4.4, 89], [4.2, 90.8, 4.2, 117.4]] as Reihe[],
  west: [[-2.7, -139, -2.7, -111.4], [-3.4, -107.6, -3.4, -75.3], [-3.2, -71.5, -3.4, -41.8], [-3.4, -37.9, -3.4, -11.3], [-3.4, -4.2, -3.6, 32]] as Reihe[] };
const vorn = (l: Reihe[], y: number) => { const r = l.find(q => y > q[1] + 1 && y < q[3] - 1); return r ? r[0] + (r[2] - r[0]) * (y - r[1]) / (r[3] - r[1]) : NaN; };
export type Schmuckbau = { /** Weltkoordinaten einer Stelle */ ort(lat: number, lon: number): [number, number]; hoch(x: number, z: number): number; stelle(t: Schmuckart, x: number, y: number, z: number, /** vorn = (sin, cos) */ yaw: number): void; draht(a: [number, number, number], b: [number, number, number]): void };

export function schmuck(B: Schmuckbau): void {
  const N = NAKAMISE, [X, Z] = B.ort(N.lat, N.lon), a = N.nord * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), welt = (x: number, y: number): [number, number] => [X + x * c + y * s, Z - y * c + x * s], richtung = (x: number, y: number) => Math.atan2(x * c + y * s, -y * c + x * s);
  for (const [seite, l] of [[1, N.ost], [-1, N.west]] as const) for (const [xa, ya, xb, yb] of l) { const lang = Math.hypot(xb - xa, yb - ya), n = Math.max(1, Math.round(lang / N.bude)), zurStrasse = richtung(-seite, 0);
    for (let i = 0; i < n; i++) { const t = (i + .5) / n, x = xa + (xb - xa) * t, y = ya + (yb - ya) * t, [px, pz] = welt(x - seite * .5, y), h = B.hoch(px, pz); if ((i * 7 + (seite > 0 ? 3 : 0)) % 9 !== 4) B.stelle('lampions', px, h + N.schild, pz, zurStrasse);
      if (i % 2 === (seite > 0 ? 0 : 1)) { const [qx, qz] = welt(x - seite * .42, y + .6); B.stelle('zweige', qx, h + N.traufe, qz, zurStrasse); } } }
  for (const y of [-126, -94, -57, -25, 14]) { const o = vorn(N.ost, y), w = vorn(N.west, y); if (!(o === o && w === w)) continue; const p = welt(w - N.tief, y), q = welt(o + N.tief, y), m = welt((o + w) / 2, y), h = B.hoch(...m) + N.first; B.draht([p[0], h, p[1]], [q[0], h, q[1]]); B.stelle('tafel', m[0], h - (o - w + 2 * N.tief) * .025, m[1], richtung(0, -1)); }
}
