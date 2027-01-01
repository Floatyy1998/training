// Messfehler in den Höhendaten: Über Hochhäusern und Flüssen stehen in den groben Kacheln einzelne Nadeln, in Kairo bis zu 440 m hoch. In der Ferne sehen sie aus wie Kegelstümpfe.
// Eine Nadel fällt nur weg, wenn die Karte keinen Gipfel kennt und dort bebautes Gebiet oder offenes Wasser zeigt, oder wenn direkt daneben ein ebenso falsches Loch klafft. Echte Felsen wie der Zuckerhut haben einen und bleiben

/** x, y in Bildpunkten der Kachel, hoch: Meter über dem höchsten Punkt im Kreis ringsum */
export type Spitze = { x: number; y: number; hoch: number; /** direkt daneben ein Loch, tief unter allem ringsum */ loch: boolean };
const KREIS = 24, WINKEL = Array.from({ length: KREIS }, (_, i) => [Math.cos(i * Math.PI * 2 / KREIS), Math.sin(i * Math.PI * 2 / KREIS)]);
/** Radius des Kreises in Bildpunkten, mindestens drei */
const radius = (m: number) => Math.max(3, Math.round(350 / m));
const rein = (v: number) => Math.max(0, Math.min(255, Math.round(v)));
/** d: 256 x 256 Höhen, m: Meter je Bildpunkt. tief: Bildpunkte, die in den Daten weit unter dem Meer liegen (in d schon abgeschnitten). Am Rand der Kachel wird nicht gesucht, dort fehlt die halbe Umgebung */
export function spitzen(d: Float32Array, m: number, tief?: Set<number>, ab = 25): Spitze[] {
  const r = radius(m), l: Spitze[] = [];
  for (let y = r + 2; y < 254 - r; y++) for (let x = r + 2; x < 254 - r; x++) { const v = d[y * 256 + x]; if (v - d[y * 256 + x - r] < ab || v - d[y * 256 + x + r] < ab || v - d[(y - r) * 256 + x] < ab || v - d[(y + r) * 256 + x] < ab) continue;
    let hoch = true; for (let b = -1; b <= 1 && hoch; b++) for (let a = -1; a <= 1; a++) if (d[(y + b) * 256 + x + a] > v) { hoch = false; break; } if (!hoch) continue;
    let o = -Infinity, u = Infinity, nah = 0, weit = 0; for (const [c, s] of WINKEL) { const h = d[Math.round(y + s * r) * 256 + Math.round(x + c * r)]; o = Math.max(o, h); u = Math.min(u, h); nah += h / KREIS; weit += d[rein(y + s * 2 * r) * 256 + rein(x + c * 2 * r)] / KREIS; }
    /* Ringsum muss es deutlich ruhiger sein: im Gebirge steht keine Nadel allein */ if (v - o >= ab && o - u < (v - o) * .5 + 15 && /* Ein Berg fällt weiter draußen noch weiter ab */ nah - weit < (v - o) * .3 + 5) { let loch = false; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { const i = (y + b) * 256 + x + a; if (d[i] < u - 25 || tief?.has(i)) loch = true; } l.push({ x, y, hoch: v - o, loch }); } }
  return l;
}
/** Nimmt die Nadel weg: innen gilt, was im Kreis ringsum steht, nach außen läuft es weich in die Daten zurück. Ändert d */
export function stutze(d: Float32Array, q: Spitze, m: number) {
  const r = radius(m) + 1, rand = WINKEL.map(([c, s]) => [q.x + c * r, q.y + s * r, d[Math.round(q.y + s * r) * 256 + Math.round(q.x + c * r)]]);
  for (let y = q.y - r + 1; y < q.y + r; y++) for (let x = q.x - r + 1; x < q.x + r; x++) { const e = Math.hypot(x - q.x, y - q.y) / r; if (e >= 1) continue; let w = 0, h = 0; for (const [a, b, v] of rand) { const g = 1 / ((x - a) ** 2 + (y - b) ** 2 + .3); w += g; h += g * v; } const t = Math.max(0, Math.min(1, (1 - e) / .3)); d[y * 256 + x] += (h / w - d[y * 256 + x]) * t * t * (3 - 2 * t); }
}
/** Bebaut laut Karte (Klassen der Ebene landuse) */
export const BEBAUT = new Set(['neighbourhood', 'residential', 'suburb', 'quarter', 'commercial', 'industrial', 'retail', 'railway', 'garages']);
