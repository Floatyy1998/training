// Virtuelle Gänge: Der Trainer bekommt so viel Widerstand, als säße man mit dieser Übersetzung auf der Strecke. Ohne Browser testbar

/** Übersetzungen der 24 Gänge: Umdrehungen des Hinterrads pro Kurbelumdrehung */
export const RATIOS = [.75, .87, .99, 1.11, 1.23, 1.38, 1.53, 1.68, 1.86, 2.04, 2.22, 2.4, 2.61, 2.82, 3.03, 3.24, 3.49, 3.74, 3.99, 4.24, 4.54, 4.84, 5.14, 5.49];
export const START_GEAR = 12;
/** Radumfang in m */
export const WHEEL = 2.1;
/** Echte Übersetzung am Rad, solange noch nichts gemessen ist */
export const OWN = 2.4;
const G = 9.81, CRR = .004, AIR = .5 * 1.2 * .32;
/** Luftwiderstand, mit dem der Trainer selbst rechnet (kg/m). So sagt es ihm die App: wahooSim und cmdGrade in ftms.ts */
export const TRAINER_AIR = .51;

/**
 * Steigung in %, die der Trainer nachbilden muss.
 * Im virtuellen Gang wäre das Rad um r schneller, die Kraft am echten Hinterrad ist deshalb r-mal so groß.
 * Rollwiderstand und Luft rechnet der Trainer für sein eigenes Tempo schon selbst dazu, die Luft aber mit seinem Wert (TRAINER_AIR),
 * nicht mit dem des Rads auf der Karte. Beides wird hier ausgeglichen, sonst bremst er um so mehr zu stark, je schneller man tritt.
 */
export function gearGrade(grade: number, gear: number, own: number, speed: number, mass: number) {
  const r = RATIOS[gear - 1] / own, sin = Math.sin(Math.atan(grade / 100));
  const s = r * (sin + CRR) - CRR + (AIR * r ** 3 - TRAINER_AIR) * speed * speed / (mass * G);
  return Math.tan(Math.asin(Math.max(-.7, Math.min(.7, s)))) * 100;
}

/** Echte Übersetzung aus Tempo und Trittfrequenz des Trainers. null, wenn gerade nicht sauber getreten wird */
export function ownRatio(speed: number | null, cad: number | null, watts: number | null) {
  if (!speed || !cad || cad < 45 || (watts ?? 0) < 25) return null;
  const q = speed / (cad / 60 * WHEEL); return q >= .8 && q <= 6.5 ? q : null;
}
/** Merkt sich die letzten Sekunden und gibt die Übersetzung nur heraus, wenn Tempo und Trittfrequenz so lange ruhig waren.
 *  Der KICKR CORE schätzt die Trittfrequenz und hinkt beim Antreten und Abbremsen Sekunden hinterher */
export class Steady {
  private seen: { t: number; v: number; c: number }[] = [];
  add(t: number, speed: number | null, cad: number | null, watts: number | null) {
    const q = ownRatio(speed, cad, watts); if (q === null) { this.seen = []; return null; }
    this.seen.push({ t, v: speed!, c: cad! }); while (t - this.seen[0].t > 6) this.seen.shift();
    const calm = (a: number[]) => (Math.max(...a) - Math.min(...a)) / a[a.length - 1] < .07;
    return t - this.seen[0].t >= 5 && calm(this.seen.map(s => s.v)) && calm(this.seen.map(s => s.c)) ? q : null;
  }
  clear() { this.seen = []; }
}
export const median = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1];

export type Press = { up: boolean; down: boolean };
/** Tasten des Zwift Click. 0x37: erste Version mit Plus und Minus. 0x23: Click V2. Eine 0 heißt gedrückt. null: keine Tastenmeldung */
export function clickPress(d: DataView): Press | null {
  const type = d.byteLength ? d.getUint8(0) : 0; if (type !== 0x37 && type !== 0x23) return null;
  const f: Record<number, number> = {}; let i = 1;
  const varint = () => { let v = 0, m = 1; for (;;) { const b = d.getUint8(i++); v += (b & 127) * m; m *= 128; if (b < 128) return v; } };
  while (i < d.byteLength) {
    const tag = varint(), kind = tag & 7;
    if (kind === 0) f[tag >>> 3] = varint(); else if (kind === 2) { const n = varint(); i += n; } else break;
  }
  // Ein weggelassenes Feld bedeutet 0, also gedrückt
  if (type === 0x37) return { up: !f[1], down: !f[2] };
  if (!(1 in f)) return null;
  const on = (mask: number) => (~(f[1] >>> 0) & mask) !== 0;
  // Rechter Click V2: Plus schaltet schwerer, B darüber leichter. Linker: Minus
  return { up: on(0x3000), down: on(0x320) };
}
