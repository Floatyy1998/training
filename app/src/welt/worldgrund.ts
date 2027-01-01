// Boden unter Wahrzeichen: Die Höhendaten kennen große Bauten nur als Hügel oder gar nicht. Hier steht, wo das Gelände auf eine feste Höhe kommt,
// wo es ausgeschnitten wird (Gruben) und was die Karte dort fälschlich als Haus führt. Läuft im Faden der Kacheln, ohne three.
import type { Frame, Path } from './worldgeo';
import type { Bahn } from './worldbahn';

/** So steht es im Register der Wahrzeichen. ring: Umriss [[Länge, Breite], ...]. hoehe: über dem Meer, eine Zahl oder eine je Ecke (dazwischen wird gemittelt).
    rand: so viele Meter um den Umriss gilt die Höhe noch ganz, bis saum läuft sie ins gewachsene Gelände aus */
export type Eben = { ring: [number, number][]; hoehe: number | number[]; rand?: number; saum?: number };
/** Was die Kacheln über die Wahrzeichen der Gegend wissen müssen: hier keine Häuser (aus), hier eben, hier ein Loch im Boden, hier Mauerreste statt Häuser (feld),
    hier liegt schon ein eigener Boden des Wahrzeichens, 10 cm über dem Gelände: kein Streckenband, keine Wege, kein Gras (eigen) */
export type Baugrund = { aus: [number, number][][]; eben: Eben[]; loch: [number, number][][]; feld: [number, number][][]; eigen?: [number, number][][]; /** vorgegebene Höhe der Strecke auf einem Wahrzeichen (Wehrgang, Rampe), siehe worldbahn.ts */ bahn?: Bahn[] };
/** Ein Bau aus einem Bautyp (models/typ) an seinem Platz. Setzt types() in worldmark.ts */
export type Place = { typ: string; x: number; y: number; z: number; /** Drehung um die Hochachse wie Object3D.rotation.y (aus einer Kompassrichtung k in Grad: -k * PI / 180) */ yaw: number; /** gewünschte Breite, Tiefe, Höhe in Metern; fehlt eine, bleibt das Nennmaß */ w?: number; d?: number; h?: number; /** Neigung des Geländes in x und z (m je m): der Bau wird senkrecht mitgeschert, damit sein Fuß überall aufliegt. Nur für Niedriges */ hang?: [number, number]; /** Der Boden ist hier zu uneben für lose Steine ringsum: sie würden schweben */ ohneLose?: boolean };
export type Flaeche = { /** x, z der Ecken in Metern */ r: [number, number][]; /** Kasten darum: x0, x1, z0, z1 */ b: [number, number, number, number]; y: number[]; rand: number; saum: number };

export function flaeche(ring: [number, number][], F: Frame, y: number | number[] = 0, rand = 0, saum = 0): Flaeche {
  const r = ring.map(([lon, lat]) => [(lon - F.lon0) * F.kx, -(lat - F.lat0) * F.kz] as [number, number]), X = r.map(p => p[0]), Z = r.map(p => p[1]);
  return { r, b: [Math.min(...X), Math.max(...X), Math.min(...Z), Math.max(...Z)], y: typeof y === 'number' ? r.map(() => y) : y, rand, saum };
}
export const ebenen = (l: Eben[], F: Frame) => l.map(e => flaeche(e.ring, F, e.hoehe, e.rand ?? 10, e.saum ?? 60));
/** Liegt der Punkt in einer der Flächen? */
export function darin(l: Flaeche[], x: number, z: number): boolean {
  for (const { r, b } of l) { if (x < b[0] || x > b[1] || z < b[2] || z > b[3]) continue; let on = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > z !== r[j][1] > z && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) on = !on; if (on) return true; }
  return false;
}
const weich = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Geländehöhe h an der Stelle x, z, auf die Höhen der Baugründe gebracht. frei: 0 bis 1, so weit darf das Gelände hier überhaupt verändert werden (an der Strecke 0) */
export function ebnen(l: Flaeche[], x: number, z: number, h: number, frei = 1): number {
  let sum = 0, ziel = 0;
  for (const f of l) {
    if (x < f.b[0] - f.saum || x > f.b[1] + f.saum || z < f.b[2] - f.saum || z > f.b[3] + f.saum) continue;
    let d = Infinity, ws = 0, ys = 0; for (let i = 0, n = f.r.length; i < n; i++) { const [ax, az] = f.r[i], [bx, bz] = f.r[(i + 1) % n], ex = bx - ax, ez = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); d = Math.min(d, Math.hypot(x - ax - ex * t, z - az - ez * t));
      const w = 1 / ((x - ax) ** 2 + (z - az) ** 2 + 9) ** 1.5; ws += w; ys += w * f.y[i]; }
    const w = darin([f], x, z) ? 1 : 1 - weich(f.rand, f.saum, d); sum += w; ziel += w * ys / ws; }
  return sum > 0 ? h + (ziel / sum - h) * Math.min(1, sum) * frei : h;
}

/** Baugründe aus dem Register, an denen die Strecke vorbeiführt. Vor dem Bau der Welt gefragt, damit auch der Weg auf ihrer Höhe liegt */
export async function gruendeAn(p: Path, F: Frame, holen: () => Promise<{ eben?: Eben | Eben[] }[]>): Promise<Flaeche[]> {
  const l = ebenen((await holen()).flatMap(e => e.eben ?? []).filter(q => Array.isArray(q?.ring) && q.ring.length > 2), F);
  return l.filter(f => { for (let i = 0; i < p.n; i++) if (p.x[i] > f.b[0] - f.saum && p.x[i] < f.b[1] + f.saum && p.z[i] > f.b[2] - f.saum && p.z[i] < f.b[3] + f.saum) return true; return false; });
}
/** Geländehöhen entlang der Strecke, wie sie unter und neben den Bauten wirklich gelten: Die Höhendaten kennen dort oft den Bau selbst als Hügel */
export const grundHoehen = (l: Flaeche[], p: Path, h: Float64Array) => l.length ? h.map((v, i) => Number.isFinite(v) ? ebnen(l, p.x[i], p.z[i], v) : v) : h;
/** Nach dem Glätten: So weit das Gelände geebnet ist, liegt der Weg darauf, in einem Bau genau auf dessen Boden. Steiler als 9 % (oder 3 % mehr als vorher) wird er am Rand nicht, dann bleibt daneben eine Böschung.
 *  h: Höhen aus grundHoehen, fehlen sie, zählt der Weg selbst */
export function wegEbnen(l: Flaeche[], p: Path, h: Float64Array | null) {
  const { n, x, y, z, step } = p; if (!l.length || n < 3) return; const vor = Float64Array.from(y), neu = vor.slice(), fest = new Uint8Array(n); let da = false;
  for (let i = 0; i < n; i++) { const nix = ebnen(l, x[i], z[i], 0), w = /* Anteil des Baugrunds an dieser Stelle */ 1 - (ebnen(l, x[i], z[i], 1) - nix); if (w > 1e-9) { da = true; neu[i] += (ebnen(l, x[i], z[i], h && Number.isFinite(h[i]) ? h[i] : vor[i]) - vor[i]) * w; fest[i] = w > .999 && darin(l, x[i], z[i]) ? 1 : 0; } }
  if (!da) return;
  const K = Math.max(1, Math.round(9 / step)), darf = Float64Array.from(vor, (_, i) => { const a = Math.max(0, i - K), b = Math.min(n - 1, i + K); return Math.max(.09, Math.abs(vor[b] - vor[a]) / ((b - a) * step) + .03) * step; }), stuf = (i: number) => Math.max(darf[i], darf[i + 1]);
  /** Tiefste Linie über v (oder höchste darunter), die nirgends steiler ist als erlaubt */ const huelle = (v: Float64Array, k: 1 | -1) => { const o = v.map(q => q * k); for (let i = 1; i < n; i++) o[i] = Math.max(o[i], o[i - 1] - stuf(i - 1)); for (let i = n - 2; i >= 0; i--) o[i] = Math.max(o[i], o[i + 1] - stuf(i)); return o.map(q => q * k); };
  const ob = huelle(neu, 1), un = huelle(neu, -1), von = huelle(neu.map((v, i) => fest[i] ? v : -1e6), 1), bis = huelle(neu.map((v, i) => fest[i] ? v : 1e6), -1);
  for (let i = 0; i < n; i++) y[i] = fest[i] ? neu[i] : von[i] > bis[i] ? (von[i] + bis[i]) / 2 : Math.max(von[i], Math.min(bis[i], (ob[i] + un[i]) / 2));
}
