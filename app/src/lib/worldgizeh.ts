// 3D-Welt: das Plateau von Gizeh. Was dort außer den großen Bauten steht und lebt: Mauern, Busse, Stände, Kasse, Wache, Lampen, Fels, Schutt,
// Kutschen, Besuchergruppen. Läuft im Faden der Kacheln, ohne three. Lagen in Metern ab ORT: x nach Osten, z nach Süden.
// Mauern © OpenStreetMap-Mitwirkende (ODbL), aus der Karte vom 29.12.2026 gerechnet; die übrigen Lagen sind an Plan und Fotos gesetzt.
import type { Frame } from './worldgeo';
import type { Place } from './worldgrund';

const ORT = [29.976, 31.1335], KX = 111320 * Math.cos(29.977 * Math.PI / 180), KZ = 110950;
export const inGizeh = (lat: number, lon: number) => lat > 29.9635 && lat < 29.987 && lon > 31.119 && lon < 31.1435;
export const inLuxor = (lat: number, lon: number) => lat > 25.66 && lat < 25.76 && lon > 32.6 && lon < 32.7;
/** Die Strecke läuft auf der Nord- und Ostseite der Pyramiden. Mit der üblichen Sonne im Südwesten lägen genau diese Flanken im Schatten, nur vom blauen Himmel beleuchtet: dunkelgrau.
    Am Vormittag steht sie im Ostsüdosten, dann haben Ost- und Südflanke volle und die Nordflanke streifende Sonne */
export function sonneDort<V extends { clone(): V; set(x: number, y: number, z: number): V; normalize(): V }>(lat: number, lon: number, zeit: string, sonst: V): V { return zeit === 'tag' && inGizeh(lat, lon) ? sonst.clone().set(.71, .62, .287).normalize() : /* Luxor: Die Allee läuft nach Südwesten auf die Nordostseite des Tempels zu. Mit der Sonne im Südwesten war alles Gegenlicht. Hier steht sie an einem Sommermorgen gegen acht im Osten (Azimut 78 Grad, 38 Grad hoch) */ zeit === 'tag' && inLuxor(lat, lon) ? sonst.clone().set(.771, .616, -.164).normalize() : sonst; }
/** Über Kairo liegt fast immer Dunst: Die Stadt unter dem Plateau verblasst schon nach ein, zwei Kilometern (Sicht in km) */
export const dunstDort = (lat: number, lon: number, sicht: number) => inGizeh(lat, lon) ? Math.min(sicht, 1.9) : sicht;
/** Boden an Fotos vom Plateau gemessen: Farbton 37 bis 39, Sättigung 32 bis 45 %, Helligkeit 176 bis 191 */
export const GIZEH_SAND: readonly number[] = [201, 170, 126, .86];

/** Je Mauer die Höhe in dm, dann x z je Ecke */
const MAUERN = '7 -558 234 -558 182,7 -330 247 -263 246,7 -247 247 -247 241 -249 241 -249 240 -105 238,7 -557 249 -669 248 -668 604 -640 609,7 -475 233 -475 93 -472 -174,5 553 113 596 120,9 518 198 552 199 596 200 596 158,7 -276 349 -276 247,10 615 105 627 105 641 83 644 77 642 62 632 46 623 42 606 38 589 36 509 35 487 34 487 40,9 205 -100 185 -102 176 -104 151 -114 121 -128 91 -139 70 -145 49 -149 -7 -153 -22 -155 -35 -160 -44 -165 -51 -173,9 235 -61 261 -45 291 -28 325 -12 330 -5,9 522 60 501 46 466 32 383 8 330 -5,7 -828 325 -826 491 -728 491,7 -718 249 -828 249 -828 275,50 -403 -164 -401 -97 -402 108 -400 225,50 -227 -166 -403 -164,9 439 175 482 176 482 173,9 343 92 344 71 343 33 341 16 339 16 337 -3,7 -340 -430 -271 -434 -271 -435 -267 -435 -267 -444 -226 -447,24 614 122 611 122 611 124 596 124,9 292 277 294 292 305 291 304 276 292 277,9 296 288 299 288 298 281,9 301 284 302 291,9 189 84 239 88 239 93 240 93 240 96 242 97 242 98 285 105,20 566 277 567 269 569 269 573 263 595 266 595 258,9 280 -60 286 -125 278 -125 276 -90,9 418 185 411 173 399 172 399 154 402 153 403 150 396 144 395 142 393 142 393 138 390 138 390 142 384 142,9 -67 203 -48 201 -47 206 -41 203 -36 198 -37 191 -37 184 -18 184,9 -37 160 -33 159 -32 156 -27 153 -22 154 -21 157 -18 157 -15 159 -12 159 -3 154 0 150 7 147 9 146 9 143 16 140 22 136 23 131 23 127 16 116 10 107 6 104 7 102 19 91 11 78,9 -22 275 -13 273 -12 275 -3 272 -7 257 -8 257 -12 248 -11 247 -19 239 -23 239 -27 241 -27 243 -43 247,9 -21 203 -24 202 -47 213 -41 242 -23 235 -9 226 -21 203,9 367 134 366 152,9 175 250 174 261 172 264 213 258 214 261 247 259 249 267 244 268,9 376 -382 379 -372,9 372 -403 374 -393,24 504 128 504 134,9 389 274 498 177 498 172,9 641 119 642 236 678 233,5 621 135 629 135 629 152,9 629 160 621 160 621 188 629 188,9 534 442 669 426 718 421,5 582 265 582 219 580 214 575 211 572 210 539 209,5 592 200 592 241 594 241 595 258,9 344 111 343 140,5 -402 101 -393 101,5 -401 -97 -392 -97,20 594 241 594 239 629 239,10 627 140 627 151 621 151 621 132,9 226 273 225 266 215 266 215 272 216 272 218 294,24 596 128 596 151,9 302 10 280 10 199 16 198 54,7 -435 248 -333 247,7 -513 249 -438 248,9 295 277 296 288,9 304 281 296 281,7 -558 172 -555 -160,24 509 35 504 48,9 3 -141 42 -139 60 -136 93 -127 129 -112 155 -100 179 -92 207 -80 220 -73 230 -64,24 541 20 521 22 496 21 489 18,7 -841 38 -840 22 -832 22 -833 38 -841 38,7 -779 -223 -806 -239 -822 -238 -822 -241 -863 -240 -866 -282 -867 -282 -867 -289 -874 -288 -875 -295 -903 -294 -903 -298 -899 -300 -888 -301 -884 -303 -870 -313 -788 -319 -785 -316 -780 -253 -779 -223,9 621 191 629 191,9 598 191 608 191 608 199 610 199 611 211 592 212,24 712 71 707 70 704 73 703 70 701 70,24 641 119 647 119 667 108 682 96 699 78 703 60 696 59 694 50 671 49 660 57 657 63 641 104 640 114 641 119,9 230 -106 216 -100 209 -100,9 479 20 469 20 442 13 361 -11 340 -19 279 -49 257 -61 251 -65 246 -69 240 -80 236 -107,7 -489 630 -290 654,7 -619 613 -600 616 -493 629,9 344 111 381 120 388 122 396 123 396 127 397 127 397 130 395 130 395 133 384 133 384 136';
export type Umfeld = {
  F: Frame; /** x0, z0, x1, z1 der Kachel */ kasten: readonly number[]; stufe: number; halb: number; hoch: (x: number, z: number) => number;
  /** 0 frei, 1 Weg oder Platz, 2 Gehweg, 3 Fahrbahn, 4 Kreuzung */ weg: (x: number, z: number, abstand: number) => number;
  /** nächster Punkt der Strecke im Umkreis */ strecke: (x: number, z: number, r: number) => { dist: number; i: number; x: number; z: number } | null;
  bahn: { x: ArrayLike<number>; y: ArrayLike<number>; z: ArrayLike<number>; n: number; step: number }; /** Grund eines Wahrzeichens */ tabu: (x: number, z: number) => boolean; /** schon belegte Kreise: x, z, r */ da?: number[][];
};
const rausch = (a: number, b: number, s = 0) => { const v = Math.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
const wolke = (x: number, z: number) => { const a = Math.floor(x), b = Math.floor(z), s = (t: number) => t * t * (3 - 2 * t), u = s(x - a), v = s(z - b); return (rausch(a, b) * (1 - u) + rausch(a + 1, b) * u) * (1 - v) + (rausch(a, b + 1) * (1 - u) + rausch(a + 1, b + 1) * u) * v; };
export const ortVon = (F: Frame, x: number, z: number): [number, number] => [(ORT[1] - F.lon0) * F.kx + x * F.kx / KX, -(ORT[0] - F.lat0) * F.kz + z * F.kz / KZ];

/** Busse der Reisegruppen, Heck an Heck auf den Parkplätzen: x, z, Drehung (vorn zeigt nach cos, -sin) */
const BUSSE: readonly number[][] = [[-66, -82, 1.55], [-61.4, -82, 1.59], [-56.9, -81, 1.57], [-27, -83, 1.6], [-22.4, -82, 1.56], [-624, 160, 0], [-624, 165, .03], [-606, 176, .02], ...Array.from({ length: 14 }, (_, i) => [574 + i * 5.1 + (i > 6 ? 9 : 0), 268 + i * 1.1, 1.68 + (i % 3) * .02]), ...Array.from({ length: 8 }, (_, i) => [584 + i * 5, 318 + i, -1.5])];
/** x, z, Blickrichtung (vorn zeigt nach sin, cos); ohne Richtung schaut der Bau zur Strecke */
const KASSEN: readonly number[][] = [[612, 214, 0], [-100, -62, Math.PI]], WACHEN: readonly number[][] = [[-78, -131], [590, 286], [-598, 152], [330, 262], [-214, 486]];
const STAENDE: readonly number[][] = [[-116, -140], [-121, -140.5], [-126, -141], [-131.4, -141], [-250, -121], [-255, -121], [-262, -122], [470, 236], [475.5, 236], [481, 235.5], [487, 235.5], [492.4, 235], [-246, 604], [-240, 606], [-233, 607.5], [-226, 609], [-219, 610], [-596, 214], [-596, 220], [-596, 226]];
/** Gruppen: x, z, Köpfe. Der erste ist der Führer und redet */
const GRUPPEN: readonly number[][] = [[-52, -128, 9], [-30, -122, 6], [-88, -134, 7], [-8, -136, 5], [30, -150, 8], [48, -158, 4], [-140, -148, 6], [-190, -140, 5], [-240, -132, 7], [-300, -110, 4], [-255, 598, 8], [-232, 592, 6], [-205, 600, 5], [-280, 585, 7], [-608, 505, 5], [-642, 470, 4], [-616, 560, 6], [330, 312, 8], [352, 288, 6], [372, 318, 5], [398, 290, 9], [420, 306, 6], [440, 288, 5], [462, 252, 7], [500, 244, 6], [300, 316, 4], [540, 252, 6], [568, 250, 5]];
/** Kutschen am Rand der Vorfahrt und unten am Tor: x, z, Blickrichtung */
const KUTSCHEN: readonly number[][] = [[-90, -120, 1.3], [-96.5, -121.5, 1.3], [-103, -123, 1.35], [548, 262, .4], [553, 266, .4], [558, 270, .4], [-270, 612, 1.8], [-276, 616, 1.8]];
/** Kamele und Pferde mit ihren Leuten: x, z, Zahl, Blickrichtung, Abstand quer, Art (0 Kamel, 1 Pferd), wie viele davon liegen */
export const TIERE: readonly number[][] = [[-60, -131, 4, 2.6, 2.6, 0, 1], [-14, -156, 2, .4, 2.8, 0, 1], [12, -140, 3, 2.9, 2.7, 0, 2], [-150, -134, 4, 2.9, 2.6, 0, 1], [-230, -142, 3, .3, 2.7, 1, 0], [-262, 592, 6, 2.7, 2.7, 0, 3], [-196, 590, 4, 2.8, 2.7, 0, 1], [-612, 488, 3, -1.4, 2.7, 0, 1], [-645, 528, 3, 1.5, 2.8, 0, 2], [-618, 620, 3, -1.2, 2.6, 1, 0], [362, 312, 3, 2.8, 2.7, 0, 2], [404, 312, 3, 2.9, 2.6, 0, 1], [440, 304, 3, 2.7, 2.2, 1, 0], [512, 252, 4, .3, 2.2, 1, 0]];
/** Karawane am Aussichtspunkt: Punkte, die sie abläuft */
export const KARAWANE: readonly [number, number][] = [[-330, 560], [-210, 545], [-90, 556], [-40, 590], [-110, 632], [-230, 640], [-330, 612]];
/** Wo ein Kopf jeder Tiergruppe steht. Dieselbe Rechnung im Faden (für den Mann daneben) und im Hauptfaden */
export const tierPlatz = (g: readonly number[], i: number): { x: number; z: number; yaw: number; liegt: boolean } => { const q = (i - (g[2] - 1) / 2) * g[4], c = Math.cos(g[3]), s = Math.sin(g[3]), v = (rausch(g[0], i, 3) - .5) * .9; return { x: g[0] + c * q + s * v, z: g[1] - s * q + c * v, yaw: g[3] + (rausch(i, g[1], 5) - .5) * .5, liegt: rausch(g[0] + i, g[1], 7) < g[6] / g[2] }; };

function platzwart(u: Umfeld) {
  const kreise: number[][] = [...(u.da ?? [])], [x0, z0, x1, z1] = u.kasten;
  return { kreise, drin: (x: number, z: number) => x >= x0 && x < x1 && z >= z0 && z < z1,
    /** Platz für einen Kreis mit Radius r? strasse: ab dieser Art Weg ist es zu viel */
    frei: (x: number, z: number, r: number, strasse = 1, tabu = true) => { const f = u.strecke(x, z, r + u.halb + 2); if (f && f.dist < u.halb + .7 + r) return false; if (tabu && u.tabu(x, z)) return false; if (strasse < 9 && u.weg(x, z, Math.min(4, r)) >= strasse) return false; return !kreise.some(k => Math.hypot(k[0] - x, k[1] - z) < k[2] + r); } };
}
/** Neigung des Bodens unter einem Bau und die Höhe seiner Mitte */
function lage(u: Umfeld, x: number, z: number, r: number): { y: number; hang: [number, number] } { const a = u.hoch(x + r, z), b = u.hoch(x - r, z), c = u.hoch(x, z + r), d = u.hoch(x, z - r); return { y: Math.min(u.hoch(x, z), (a + b) / 2, (c + d) / 2), hang: [(a - b) / 2 / r, (c - d) / 2 / r] }; }

/** Bauten dieser Kachel als Bautypen (scripts/blender/typ_gizeh.py) */
export function gizehBauten(roh: Umfeld): Place[] {
  /* Neben dem Weg liegt der Randstreifen über dem Gelände (verge in worldgeo.ts: bündig am Weg, 4,5 m weiter 25 cm tiefer) */
  const u: Umfeld = { ...roh, hoch: (x, z) => { const y = roh.hoch(x, z), f = roh.strecke(x, z, roh.halb + 4.5); return f ? Math.max(y, roh.bahn.y[f.i] - .02 - .23 * Math.max(0, f.dist - roh.halb) / 4.5) : y; } };
  const out: Place[] = [], W = platzwart(u), P = (l: readonly number[]): [number, number] => ortVon(u.F, l[0], l[1]), nah = [75, 160, 420, 1200][u.stufe] ?? 1200;
  const zurStrecke = (x: number, z: number, sonst = 0) => { const f = u.strecke(x, z, 60); return f ? Math.atan2(f.x - x, f.z - z) : sonst; };
  const setze = (typ: string, x: number, z: number, yaw: number, r: number, strasse: number, eben = false) => { if (!W.drin(x, z) || !W.frei(x, z, r, strasse)) return; const L = lage(u, x, z, r * .7); if (Math.hypot(...L.hang) > .16) return; W.kreise.push([x, z, r]); out.push({ typ, x, y: L.y, z, yaw, ...(eben ? {} : { hang: L.hang }) }); };
  for (const b of BUSSE) { const [x, z] = P(b); if (!W.drin(x, z)) continue; /* lang und schmal: zwei Kreise statt eines großen */ const c = Math.cos(b[2]) * 3.8, s = -Math.sin(b[2]) * 3.8; if (![-1, 0, 1].every(k => W.frei(x + c * k, z + s * k, 1.6, 9))) continue; const L = lage(u, x, z, 3); for (const k of [-1, 0, 1]) W.kreise.push([x + c * k, z + s * k, 1.6]); out.push({ typ: 'gizeh_bus', x, y: L.y, z, yaw: b[2], hang: L.hang }); }
  for (const k of KASSEN) { const [x, z] = P(k); setze('gizeh_kasse', x, z, k[2], 9, 3); }
  for (const k of WACHEN) { const [x, z] = P(k); setze('gizeh_wache', x, z, zurStrecke(x, z), 1.7, 3); }
  for (const k of STAENDE) { const [x, z] = P(k); setze('gizeh_stand', x, z, zurStrecke(x, z), 2, 3); }
  // Mauern: Stücke von rund 4 m, an Wegen und an der Strecke offen
  for (const zeile of MAUERN.split(',')) { const q = zeile.split(' ').map(Number), h = q[0] / 10;
    for (let i = 3; i + 1 < q.length; i += 2) { const [ax, az] = P([q[i - 2], q[i - 1]]), [bx, bz] = P([q[i], q[i + 1]]), l = Math.hypot(bx - ax, bz - az); if (l < 1.3) continue; const n = Math.max(1, Math.round(l / 4)), w = l / n, yaw = Math.atan2(-(bz - az), bx - ax);
      for (let k = 0; k < n; k++) { const f = (k + .5) / n, x = ax + (bx - ax) * f, z = az + (bz - az) * f; if (!W.drin(x, z)) continue; if (u.stufe < 3 && !u.strecke(x, z, nah)) continue; if (![-.5, 0, .5].every(e => { const px = x + (bx - ax) / n * e, pz = z + (bz - az) / n * e, s = u.strecke(px, pz, u.halb + 3); return (!s || s.dist > u.halb + .9) && u.weg(px, pz, .3) < 1; })) continue;
        const L = lage(u, x, z, w * .5); if (Math.hypot(...L.hang) > .5) continue; out.push({ typ: 'gizeh_mauer', x, y: L.y, z, yaw: yaw + (rausch(x, z) < .5 ? Math.PI : 0), w: w * 1.03, h: h * (.88 + .24 * rausch(x, z, 2)), hang: L.hang }); if (k % 2 === 0) W.kreise.push([x, z, 1.4]); } } }
  // Randsteine und Lampen an der Strecke. Zwischen den Reihen bleiben Lücken, wo Sand darüber liegt
  const B = u.bahn, schritt = 6.3; let seit = 3;
  for (let i = 1; i < B.n - 1; i++) { seit += B.step; const px = B.x[i], pz = B.z[i], tx = B.x[i + 1] - B.x[i - 1], tz = B.z[i + 1] - B.z[i - 1], tl = Math.hypot(tx, tz) || 1, nr = Math.floor(i * B.step / schritt); if (seit < schritt) continue; seit = 0; if (!W.drin(px, pz)) continue;
    for (const s of [-1, 1]) { if (wolke(nr * .23 + s * 40, s * 7) < .4) continue; const ab = u.halb + 1.5, x = px - tz / tl * ab * s, z = pz + tx / tl * ab * s; if (u.tabu(x, z) || (u.strecke(x, z, 9)?.dist ?? 9) < u.halb + 1 || u.weg(x, z, .1) > 1) continue; const L = lage(u, x, z, 2.4); out.push({ typ: 'gizeh_rand', x, y: L.y - .05, z, w: 5, yaw: Math.atan2(-tz, tx) + (rausch(nr, s) - .5) * .09 + (s > 0 ? Math.PI : 0), hang: L.hang }); }
    if (nr % 7 === 0) { const s = nr % 14 ? 1 : -1, ab = u.halb + 2.9, x = px - tz / tl * ab * s, z = pz + tx / tl * ab * s, d = i * B.step; if ((d < 760 || d > 3250) && W.frei(x, z, .5, 3)) { out.push({ typ: 'gizeh_lampe', x, y: u.hoch(x, z) - .04, z, yaw: Math.atan2(px - x, pz - z) }); W.kreise.push([x, z, .6]); } } }
  // Anstehender Fels und Schutt: in Flecken, nicht gleichmäßig verstreut. Am Fuß der Pyramiden liegt mehr
  const Z = 24, [ox, oz] = ortVon(u.F, 0, 0), a0 = Math.floor((u.kasten[0] - ox) / Z), a1 = Math.ceil((u.kasten[2] - ox) / Z), b0 = Math.floor((u.kasten[1] - oz) / Z), b1 = Math.ceil((u.kasten[3] - oz) / Z), weit = [110, 230, 600, 2000][u.stufe] ?? 2000;
  for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) { const lx = (a + rausch(a, b, 11)) * Z, lz = (b + rausch(a, b, 12)) * Z; if (lx > 520 && lz < 150 || lx < -1500 || lx > 640 || lz < -560 || lz > 1500) continue; const x = ox + lx, z = oz + lz; if (!W.drin(x, z)) continue;
    const dicht = wolke(lx / 95 + 9, lz / 95 - 4), fuss = [[60, 0], [-60, 0], [0, 60], [0, -60]].some(([p, q]) => u.tabu(x + p, z + q)) ? .22 : 0, wurf = rausch(a, b, 13); if (wurf > dicht * .95 + fuss - .12) continue; if (u.stufe < 3 && !u.strecke(x, z, weit)) continue;
    const fels = rausch(a, b, 14) < .5 - fuss, g = .45 + rausch(a, b, 15) * .9, w = (fels ? 13 : 7) * g, r = w * .5; if (!W.frei(x, z, Math.min(5, r), 1)) continue; const L = lage(u, x, z, r * .6); if (Math.hypot(...L.hang) > .45) continue;
    W.kreise.push([x, z, r * .8]); out.push({ typ: fels ? 'gizeh_fels' : 'gizeh_schutt', x, y: L.y - (fels ? .12 + .25 * rausch(a, b, 16) : .02), z, yaw: rausch(a, b, 17) * 6.283, w, d: w * (.55 + .4 * rausch(a, b, 18)), h: fels ? (.7 + 1.3 * rausch(a, b, 19)) * (.6 + g * .4) : undefined, hang: L.hang }); }
  return out;
}

/** Kutschen, Autos, Besuchergruppen und die Leute bei den Tieren, als Straßenmöbel (strassenmoebel.ts, STUECK Zahlen je Stück) */
export function gizehStuecke(u: Umfeld, nummer: (art: string) => number, bauten: readonly Place[]): number[] {
  const out: number[] = [], W = platzwart(u); for (const b of bauten) if (b.typ.startsWith('gizeh_')) W.kreise.push([b.x, b.z, b.typ === 'gizeh_kasse' ? 9 : b.typ === 'gizeh_bus' ? 4 : b.typ === 'gizeh_mauer' ? 1.2 : b.typ === 'gizeh_rand' ? .3 : b.typ === 'gizeh_fels' ? (b.w ?? 10) * .4 : 1.8]);
  const setze = (art: string, x: number, z: number, yaw: number, r: number, merkmal = 0, strasse = 3) => { const n = nummer(art); if (n < 0 || !W.drin(x, z) || !W.frei(x, z, r, strasse)) return false; const L = lage(u, x, z, Math.max(.5, r * .6)), s = Math.sin(yaw), c = Math.cos(yaw); W.kreise.push([x, z, r]); out.push(n, x, u.hoch(x, z), z, yaw, rausch(x, z, 21), art === 'mensch' ? 0 : L.hang[0] * s + L.hang[1] * c, art === 'mensch' ? 0 : L.hang[0] * c - L.hang[1] * s, merkmal); return true; };
  if (!u.stufe) return out;
  for (const k of KUTSCHEN) { const [x, z] = ortVon(u.F, k[0], k[1]); setze('kutsche', x, z, k[2], 2.6); }
  for (const g of TIERE) for (let i = 0; i < g[2]; i++) { const p = tierPlatz(g, i), [x, z] = ortVon(u.F, p.x, p.z); W.kreise.push([x, z, 1.15]); if (i % 2 || g[2] < 3 && i) continue; const s = Math.sin(p.yaw), c = Math.cos(p.yaw), q = 1.35; setze('mensch', x + s * 1.75 + c * q * .5, z + c * 1.75 - s * q * .5, p.yaw + 2.6 + rausch(x, z) * 1.2, .3, i ? 0 : 4); }
  for (const g of GRUPPEN) { const [x, z] = ortVon(u.F, g[0], g[1]), w0 = rausch(g[0], g[1]) * 6.283; setze('mensch', x, z, w0, .3, 4); for (let i = 1; i < g[2]; i++) { const reihe = i < 6 ? 0 : 1, w = w0 + (reihe ? (i - 8) * .5 : (i - 3) * .6) + (rausch(g[0], i, 2) - .5) * .3, r = (reihe ? 2.6 : 1.7) + (rausch(i, g[1], 4) - .5) * .5, px = x + Math.sin(w) * r, pz = z + Math.cos(w) * r; setze('mensch', px, pz, w + Math.PI + (rausch(px, pz) - .5) * .7, .28, rausch(px, pz, 8) < .2 ? 4 : 0); } }
  const AUTOS = ['auto_klein', 'auto_stufe', 'auto_hoch', 'transporter', 'auto_kombi']; for (let i = 0; i < 40; i++) { const [x, z] = ortVon(u.F, 580 + (i % 20) * 3.1, (i < 20 ? 340 : 362) + (i % 20) * .55); if (rausch(i, 3) < .72) setze(AUTOS[Math.floor(rausch(i, 5) * 5)], x, z, i < 20 ? .1 : 3.24, 1.45, 0, 9); }
  return out;
}
