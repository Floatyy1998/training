// Geschlossene Anlagen: Höfe zwischen Wahrzeichen, in denen nichts aus der Stadt steht. Die Karte zeichnet dort Wege und Plätze wie überall, deshalb kämen sonst Parkbänke, Roller und Laternenmasten in den Palasthof
import { MOEBEL } from './strassenmoebel.ts';
import { darin, flaeche } from './worldgrund.ts';
import type { Frame } from './worldgeo';

/** Umrisse der Höfe, Länge und Breite. Nur Anlagen mit eigener Mauer oder eigenen Flügeln rundum */
const ANLAGEN: { name: string; ring: [number, number][] }[] = [
  { name: 'Verbotene Stadt mit den Höfen von Tiananmen bis Shenwumen', ring: [[116.3902, 39.9066], [116.3923, 39.9067], [116.3927, 39.9116], [116.3952, 39.9117], [116.3946, 39.9214], [116.3861, 39.9211], [116.3868, 39.9114], [116.3891, 39.9115]] },
  { name: 'Louvre, Cour Napoléon und Cour Carrée', ring: [[2.3339, 48.8616], [2.3381, 48.8614], [2.3396, 48.8606], [2.3386, 48.8593], [2.3370, 48.8597], [2.3336, 48.8606]] },
];
/** Was auch neben einem einzelnen Wahrzeichen, auf dessen eigenem Grund, nichts verloren hat. Lampions, Töpfe und Laternen dürfen dort stehen */
const STADTKRAM = new Set((['bank', 'bank_stein', 'eimer', 'rad', 'auto_klein', 'auto_kombi', 'transporter', 'kei', 'roller', 'kasten', 'cafe', 'cafe_schirm', 'briefkasten', 'haltestelle', 'mast_beton', 'mast_holz', 'automat', 'stand', 'schaltkasten', 'hydrant', 'buegel', 'auto_stufe', 'auto_hoch', 'rad_frei', 'lastenrad', 'amsterdammer', 'hocker', 'auslage', 'mensch', 'taube'] as const).map(n => MOEBEL.indexOf(n)));

/** Gegenden, deren Gärten und Parkwege aus feinem gewalztem Kies sind: Paris mit Umland (Tuilerien, Luxembourg, Versailles) */
export const feinkies = (lat: number, lon: number) => lat > 48.75 && lat < 48.95 && lon > 2.05 && lon < 2.5 || /* Kern: Retiro */ lat > 40.4085 && lat < 40.42 && lon > -3.6885 && lon < -3.6775;

/** Was an einer Stelle der Kachel (x0 bis x1, z0 bis z1 in Metern) nicht stehen darf */
export function sperre(f: Frame, x0: number, z0: number, x1: number, z1: number, /** Grund der Wahrzeichen an dieser Stelle? */ grund: (x: number, z: number) => boolean) {
  const l = ANLAGEN.map(a => flaeche(a.ring, f)).filter(({ b }) => b[0] < x1 && b[1] > x0 && b[2] < z1 && b[3] > z0), hof = (x: number, z: number) => l.length > 0 && darin(l, x, z);
  return { hof, /** Steht dieses Möbel an der falschen Stelle? */ weg: (art: number, x: number, z: number) => hof(x, z) || STADTKRAM.has(art) && grund(x, z) };
}

/** Ein Park in der Stadt: Umrisse (Außenring und Löcher) in Metern in der Kachel */
export type Stadtpark = { ringe: [number, number][][]; k: [number, number, number, number]; /** Seine Wege sind überwiegend Kies oder Sand */ kies: boolean; /** Formaler Garten: Rasen und Beete sind einzeln eingetragen, der Rest sind Baumfelder auf Kies */ formal: boolean; /** Kern: festgetretener Sand zwischen sehr vielen einzeln eingetragenen Rasenbeeten (Retiro in Madrid) */ sandig?: boolean; /** Richtung der Achsen, Kosinus und Sinus */ achse: [number, number] };
type Pt = [number, number]; type Teil = { /** Umrisse, der erste außen */ r: Pt[][]; unter: string };
const inhalt = (r: Pt[]) => { let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += r[j][0] * r[i][1] - r[i][0] * r[j][1]; return Math.abs(a) / 2; }, imRing = (r: Pt[], x: number, z: number) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > z !== r[j][1] > z && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
export const imPark = (p: Stadtpark, x: number, z: number) => x > p.k[0] && x < p.k[2] && z > p.k[1] && z < p.k[3] && p.ringe.reduce((c, r) => c !== imRing(r, x, z), false);
/** Ab dieser Größe in m² ist eine Grünfläche ein Park und kein Garten am Haus */ export const PARK_AB = 8000;
/** So viel seiner Fläche darf bebaut sein. Darüber ist es ein Schulhof, ein Klinikgelände oder eine Siedlung im Grünen */ export const PARK_BEBAUT = .06;
/** Parks der Kachel aus der Karte. gruen: Flächen der Ebene landcover mit Unterklasse. haeuser: Mitte und Grundfläche. wege: Linien und Flächen des Fußwegnetzes. stadt: wie dicht rundum gebaut ist, 0 bis 1. Alles in Metern in der Kachel */
export function stadtparks(gruen: Teil[], haeuser: { x: number; z: number; f: number }[], wege: { p: ArrayLike<number>; flaeche: boolean; lose: boolean; fest: boolean }[], seite: number, stadt: (x: number, z: number) => number): Stadtpark[] {
  const out: Stadtpark[] = [];
  for (const g of gruen) { if (!/^(park|garden)$/.test(g.unter)) continue; const k: Stadtpark['k'] = [Infinity, Infinity, -Infinity, -Infinity]; for (const [x, z] of g.r[0]) { k[0] = Math.min(k[0], x); k[1] = Math.min(k[1], z); k[2] = Math.max(k[2], x); k[3] = Math.max(k[3], z); }
    const F = inhalt(g.r[0]) - g.r.slice(1).reduce((s, r) => s + inhalt(r), 0), /** Am Rand der Kachel ist es nur ein Stück eines größeren Parks */ rand = k[0] < 1 || k[1] < 1 || k[2] > seite - 1 || k[3] > seite - 1; if (F < (rand ? 1500 : PARK_AB)) continue;
    const p: Stadtpark = { ringe: g.r, k, kies: false, formal: false, achse: [1, 0] }; let bau = 0; for (const h of haeuser) if (imPark(p, h.x, h.z)) bau += h.f; if (bau > F * PARK_BEBAUT) continue;
    let dicht = 0; for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) dicht = Math.max(dicht, stadt(k[0] - 130 + (k[2] - k[0] + 260) * a / 4, k[1] - 130 + (k[3] - k[1] + 260) * b / 4)); if (dicht < .3) continue;
    // Belag der Wege, soweit die Karte ihn nennt, und ihre Richtung (auf 90 Grad gefaltet, vierfacher Winkel)
    let lose = 0, fest = 0, c4 = 0, s4 = 0, lang = 0, platz = 0; for (const w of wege) { const q = w.p, n = q.length; if (w.flaeche) { let mx = 0, mz = 0; for (let i = 0; i < n; i += 2) { mx += q[i] / n * 2; mz += q[i + 1] / n * 2; } if (imPark(p, mx, mz) || imPark(p, q[0], q[1])) platz++; }
      for (let i = 0; i + 3 < n; i += 2) { const ex = q[i + 2] - q[i], ez = q[i + 3] - q[i + 1], l = Math.hypot(ex, ez); if (l < .5 || !imPark(p, q[i] + ex / 2, q[i + 1] + ez / 2)) continue; if (!w.flaeche) { if (w.lose) lose += l; else if (w.fest) fest += l; } const t = Math.atan2(ez, ex) * 4; c4 += Math.cos(t) * l; s4 += Math.sin(t) * l; lang += l; } }
    p.kies = lose > (rand ? 40 : 150) && lose > fest; const t = Math.atan2(s4, c4) / 4; p.achse = [Math.cos(t), Math.sin(t)];
    /* Formal: Die Wege folgen zwei Richtungen, und Rasen oder Beete liegen als eigene Flächen darin */ let beete = 0, zahl = 0; for (const q of gruen) if (/^(grass|flowerbed)$/.test(q.unter)) { let mx = 0, mz = 0; for (const [x, z] of q.r[0]) { mx += x / q.r[0].length; mz += z / q.r[0].length; } if (imPark(p, mx, mz)) { beete += inhalt(q.r[0]); zahl++; } }
    p.formal = p.kies && platz > 1 && zahl > 3 && beete > F * .06 && beete < F * .6 && Math.hypot(c4, s4) > lang * .45; p.sandig = p.kies && !p.formal && zahl > 40 && beete > F * .2; out.push(p); }
  return out;
}
/** Größter Umriss in m², der im Park ein Pavillon oder Kiosk ist, wenn die Karte weder Höhe noch Zweck kennt */ export const PAVILLON_BIS = 260;
