// Orte 4: Hänge, die in Wirklichkeit bewaldet sind, im Bodenbild aber als hellgrüner Fleck stehen. In diesen Umrissen malt der Boden dunklen Wald, in den nahen Kacheln wie in den fernen.
// Nur für Hänge weit weg von der Strecke (ab etwa 350 m): aus der Nähe gehört dort ein echter Wald hin.

type Flaeche = { ring: [number, number][]; /** weicher Rand in Metern */ rand: number };
/** Umriss aus Metern (Ost, Nord) um einen Punkt */
const um = (lat: number, lon: number, rand: number, m: [number, number][]): Flaeche => ({ rand, ring: m.map(([o, n]) => [lat + n / 110950, lon + o / (111320 * Math.cos(lat * Math.PI / 180))]) });

export const HAENGE: Flaeche[] = [
  // Heidelberg, Hang unter und neben dem Schloss bis hinauf zum Königstuhl. Das Luftbild zeigt dort Gärten, Lichtungen und den Schlossgarten fast gelbgrün, von der Theodor-Heuss-Brücke aus ein greller Fleck
  um(49.410387, 8.715217, 50, [[-1300, -450], [-900, -400], [-650, -210], [-190, -110], [-130, 40], [-40, 105], [70, 290], [190, 400], [600, 415], [1300, 460], [2600, 560], [3000, -600], [2400, -2300], [-300, -2600], [-1300, -1500]]),
];

const drin = (r: [number, number][], x: number, y: number) => { let c = false; for (let i = 0, k = r.length - 1; i < r.length; k = i++) if (r[i][1] > y !== r[k][1] > y && x < (r[k][0] - r[i][0]) * (y - r[i][1]) / (r[k][1] - r[i][1]) + r[i][0]) c = !c; return c; };

type Bild = Pick<CanvasRenderingContext2D, 'fillStyle' | 'strokeStyle' | 'lineWidth' | 'lineJoin' | 'beginPath' | 'moveTo' | 'lineTo' | 'closePath' | 'fill' | 'stroke' | 'fillRect'>;
/** Malt die Hänge in das Bodenbild der Kachel x, y (N Kacheln rundum, Bild S mal S). Rückgabe: Zahl der gemalten Flächen */
export function hangwald(g: Bild, S: number, x: number, y: number, N: number): number {
  let zahl = 0; for (const h of HAENGE) {
    const r = h.ring.map(([la, lo]) => [((lo + 180) / 360 * N - x) * S, ((1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2 * N - y) * S] as [number, number]), xs = r.map(p => p[0]), ys = r.map(p => p[1]), meter = 40075016 * Math.cos(h.ring[0][0] * Math.PI / 180) / N / S, w = h.rand / meter;
    if (Math.max(...xs) < -w || Math.min(...xs) > S + w || Math.max(...ys) < -w || Math.min(...ys) > S + w) continue; zahl++;
    const weg = () => { g.beginPath(); r.forEach(([a, b], i) => i ? g.lineTo(a, b) : g.moveTo(a, b)); g.closePath(); }; g.lineJoin = 'round';
    // Der Rand läuft in zwei Stufen aus, sonst stünde die Fläche wie ausgeschnitten im Hang
    g.strokeStyle = 'rgba(46,60,32,.28)'; for (const k of [2, 1]) { g.lineWidth = w * k; weg(); g.stroke(); } g.fillStyle = 'rgba(46,60,32,.8)'; weg(); g.fill();
    // Kronen: helle und dunkle Tupfen, nur wo ein Bildpunkt klein genug ist, um sie zu zeigen
    if (meter > 8) continue; const n = Math.min(5000, Math.round((S * meter) ** 2 / 420)); for (let i = 0; i < n; i++) { const z = (k: number) => { const q = Math.imul(i * 374761393 + k * 668265263, 1274126177); return ((q ^ q >>> 15) >>> 0) / 4294967296; }, a = z(1) * S, b = z(2) * S; if (!drin(r, a, b)) continue; const d = Math.max(1.5, (7 + 9 * z(3)) / meter); g.fillStyle = z(4) > .5 ? 'rgba(70,88,46,.32)' : 'rgba(30,42,22,.38)'; g.fillRect(a - d / 2, b - d / 2, d, d); }
  } return zahl;
}
