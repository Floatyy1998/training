// Kern: Die Kamera „Hinten“ hebt den Blick zu einem hohen Wahrzeichen dicht an der Strecke, damit seine Spitze ins Bild kommt, und schwenkt ein wenig zu ihm hin. Langsam hinein, langsam zurück.
// Hier steht nur, wohin sie will. Das weiche Nachführen macht folge(), die Bewegung selbst World.tsx. Ohne three, damit es sich prüfen lässt.
import type { Blickziel } from './worldmark';

/** Grad: so weit hebt und schwenkt sie höchstens. Mehr nähme die Figur aus dem Bild. Ab gut 8 Grad geht die Kamera dafür in die Knie (senke): so bleibt die Figur von den Knien aufwärts im Bild */
export const KIPP = 18, SCHWENK = 20;
/** Um so viele Meter sitzt die Kamera bei dieser Neigung tiefer */ export const senke = (kipp: number) => .55 * Math.max(0, Math.min(1, (kipp - 8) / 10)) ** 1.5;
const GRAD = 180 / Math.PI, weich = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
export type Blick = { id: string; kipp: number; dreh: number };
export type Lage = { x: number; z: number; /** Augenhöhe der Kamera */ y: number; /** Laufrichtung, atan2(x, z) */ turn: number; /** Neigung ohne Heben, Grad, aufwärts positiv */ neigung: number; /** halber Bildwinkel senkrecht und waagerecht, Grad */ halbV: number; halbH: number; /** Steigung (Grad) über die Dächer in dieser Richtung bis zu diesem Abstand, -90: nichts davor. boden: auch das Gelände zählt */ dach?: (dx: number, dz: number, weit: number, boden?: boolean) => number; /** Kern L: Richtung der Figur gegen die Laufrichtung, von der Kamera aus, Grad */ figur?: number };
/** Wohin der Blick soll. alt: das Ziel von eben, es bleibt, bis ein anderes deutlich mehr hergibt */
export function blickSoll(ziele: Iterable<Blickziel>, L: Lage, alt: string | null): Blick | null {
  let best: Blick | null = null, wert = 0; const oben = L.halbV + L.neigung;
  for (const q of ziele) {
    if (q.h < 15) continue; const dx = q.x - L.x, dz = q.z - L.z, d = Math.hypot(dx, dz), rand = d - q.r; if (rand > 150 || d < 4) continue;
    let rel = Math.atan2(dx, dz) - L.turn; rel = Math.atan2(Math.sin(rel), Math.cos(rel)) * GRAD; if (Math.abs(rel) > 80) continue;
    const e = Math.atan2(q.y + q.h - L.y, Math.max(6, d)) * GRAD, /* Ein breiter Bau steht dem Betrachter mit seinem nahen Teil steiler gegenüber als mit der Mitte */ vorn = Math.atan2(q.y + q.h - L.y, Math.max(6, d - .4 * Math.min(q.r, d * .6))) * GRAD, fehlt = vorn + 2.5 - oben; if (fehlt <= 0 && q.front === undefined) continue;
    /* Schaut die Schauseite her? front ist die Kompassrichtung, in die sie blickt */ const her = q.front === undefined ? .5 : Math.max(0, Math.cos(q.front / GRAD - Math.atan2(-dx, dz)));
    /* Weich hinein und hinaus: mit dem Abstand, zur Seite hin und wo es zu steil wird, um noch etwas zu zeigen */ const g = (1 - weich(100, 150, rand)) * (1 - weich(50, 80, Math.abs(rel))) * (1 - weich(48, 62, e)); if (g < .02) continue;
    const w = g * (q.h / (d + 20)) * (.6 + .4 * her) * (q.id === alt ? 1.35 : 1); if (w <= wert) continue;
    /* Wer hinter Häusern steht, zieht den Blick nicht an: erst wenn die Spitze gut über die Dächer schaut */ const frei = L.dach ? weich(1.5, 5, vorn - L.dach(dx / d, dz / d, d - .5 * Math.min(q.r, d))) : 1; if (frei * g < .02 || frei * w <= wert) continue; wert = frei * w;
    const S = Math.min(SCHWENK, L.halbH * .42), seite = Math.max(0, Math.abs(rel) - L.halbH * .35) * .8; best = { id: q.id, kipp: g * frei * Math.max(0, Math.min(KIPP, fehlt)), dreh: g * frei * Math.sign(rel) * Math.min(S, seite) };
  }
  return best;
}
/** Kern L: Niedrige Wahrzeichen neben dem Weg (Schildkrötenturm im Hoan-Kiem-See) ragen nie oben aus dem Bild, stehen aber ganz am Rand. Steht eins außerhalb der mittleren 55 % des Bildes (der Schildkrötenturm steht bei 79 bis 81 % der Breite, 60 % ließen ihn an und aus gehen), dreht sich der Blick sanft hin, bis es bei zwei Dritteln der Breite steht.
 *  Höchstens SEITE Grad und nie so weit, dass die Figur das mittlere Drittel verlässt. Was auch dann nicht ins Bild käme, was klein, flach oder verdeckt ist, zieht nicht */
export const SEITE = 15;
export function seitenblick(ziele: Iterable<Blickziel>, L: Lage, alt: string | null): Blick | null {
  const T = Math.tan(L.halbH / GRAD), drittel = Math.atan(T / 3) * GRAD, F = L.figur ?? 0; let best: Blick | null = null, wert = 0;
  for (const q of ziele) {
    if (q.h < 6 || q.h >= 15 || q.h < q.r * .1 || q.weg) continue; const dx = q.x - L.x, dz = q.z - L.z, d = Math.hypot(dx, dz); if (d < q.r + 5 || d > 240) continue;
    let rel = Math.atan2(dx, dz) - L.turn; rel = Math.atan2(Math.sin(rel), Math.cos(rel)) * GRAD; const weit = Math.abs(rel), S = Math.sign(rel), dabei = q.id === alt, /* so weit darf es, ohne dass die Figur aus dem mittleren Drittel rückt */ darf = Math.min(SEITE, drittel + S * F); if (darf < 3 || weit > 75) continue;
    if (Math.tan(weit / GRAD) < T * (dabei ? .45 : .55) || weit - darf > L.halbH * (dabei ? 1 : .9)) continue;
    const hoch = Math.atan2(q.y + q.h - L.y, d) * GRAD, gross = Math.atan2(q.h, d) * GRAD; /* breite Anlagen wirken auch flacher */ if (gross < (dabei ? 2.2 : 2.6) - .6 * weich(15, 30, 2 * Math.atan2(q.r, d) * GRAD) || hoch < -4) continue; /* Am Hoan-Kiem-See liegt der Weg 8 m über dem Fuß des Turms: Seine Spitze steht dann auf Augenhöhe, davor ist nur Wasser */
    const w = gross * (dabei ? 1.35 : 1); if (w <= wert) continue; if (L.dach && hoch - L.dach(dx / d, dz / d, d - Math.min(q.r, d * .5), true) < (dabei ? .3 : 1)) continue;
    wert = w; best = { id: q.id, kipp: 0, dreh: S * Math.min(darf, weit - Math.atan(T * .32) * GRAD) };
  }
  return best;
}
/** Kern L: Der Weg schlängelt sich, und ein Ziel am Rand der Bedingungen ginge ständig an und aus. Ein Seitenblick beginnt erst, wenn er AN Sekunden lang gilt, und endet erst, wenn er AUS Sekunden lang nicht mehr gilt */
export class Ruhe { private ist: Blick | null = null; private neu: string | null = null; private t = 0; private weg = 0; static AN = .9; static AUS = 1.5;
  nimm(dt: number, b: Blick | null): Blick | null {
    if (b && b.id === this.ist?.id) { this.ist = b; this.weg = 0; this.neu = null; return b; }
    if (this.ist && (this.weg += dt) >= Ruhe.AUS) this.ist = null;
    if (b) { if (this.neu === b.id) this.t += dt; else { this.neu = b.id; this.t = 0; } if (!this.ist && this.t >= Ruhe.AN) { this.ist = b; this.weg = 0; } } else this.neu = null;
    return this.ist; }
  /** ohne Warten, für den ersten Blick nach einem Sprung */ sofort(b: Blick | null) { this.ist = b; this.weg = this.t = 0; this.neu = null; return b; } }
/** Träger Nachlauf in zwei Stufen: fährt sanft an und kommt sanft an, höchstens rund 4 Grad je Sekunde */
export class Folge {
  kipp = 0; dreh = 0; private a = 0; private b = 0;
  folge(dt: number, soll: Blick | null, sofort = false) { const x = soll?.kipp ?? 0, y = soll?.dreh ?? 0; if (sofort) { this.a = this.kipp = x; this.b = this.dreh = y; return; } const k = 1 - Math.exp(-dt * .8); this.a += (x - this.a) * k; this.b += (y - this.b) * k; this.kipp += (this.a - this.kipp) * k; this.dreh += (this.b - this.dreh) * k; }
}
