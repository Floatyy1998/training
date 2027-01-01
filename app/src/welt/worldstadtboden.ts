// Boden in Städten: Das Luftbild (10 m je Bildpunkt vom Satelliten, 0,2 m vom Flugzeug) zeigt zwischen Häusern Dächer, Autos und Markisen. Auf den Boden gelegt,
// lag dort orange und braun verschmierte Erde. Hier wird daraus, was dort wirklich liegt: befestigter Boden in der Farbe der Gegend oder gemähter Rasen.
// Reine Rechnung ohne Bildschirm, läuft im Worker und in tests/welt/stadtboden.test.ts

const klemm = (v: number) => v < 0 ? 0 : v > 1 ? 1 : v, weich = (a: number, b: number, x: number) => { const t = klemm((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** Was die Karte an einer Stelle sagt: 0 nichts Besonderes (bebaut oder ohne Angabe), 1 Wiese oder Park, 2 bleibt, wie es ist (Wald, Acker, Sand, Fels, Wasser, Eis) */
export type Kartenart = 0 | 1 | 2;
/** Kartenart aus dem Klassenbild der Kachel (Farben siehe world.worker.ts: rot Wald, grün Wiese, gelb Acker, blau und magenta bebaut, schwarz Sand, Fels, Wasser) */
export function kartenart(r: number, g: number, b: number): Kartenart { if (b > 90) return 0; return g > 200 && r < 90 ? 1 : 2; }

/** Wie sehr der Boden befestigt ist, 0 bis 1. stadt: wie dicht bebaut (0 bis 1). rasenstadt: Gegenden mit Rasen zwischen den Häusern, dort bleibt lockere Bebauung grün (stadtrasen in bewuchs.ts hört zwischen .4 und .6 auf, genau dort fängt das Pflaster an) */
export const befestigt = (stadt: number, rasenstadt: boolean) => rasenstadt ? weich(.38, .6, stadt) : weich(.06, .28, stadt);
/** Wie grün ein Bildpunkt ist (0 bis 1). Olivbraun zählt nicht */
export const gruenheit = (r: number, g: number, b: number) => weich(.98, 1.1, g / Math.max(r, 1)) * weich(1.02, 1.16, g / Math.max(b, 1));

export type Stadtboden = {
  /** Wie dicht bebaut, 0 bis 1, für Stellen im Bild (0 bis 1) */ stadt: (u: number, v: number) => number; /** Was die Karte dort sagt */ art: (u: number, v: number) => Kartenart;
  /** Farbe des befestigten Bodens der Gegend (sRGB) */ boden: readonly number[]; rasenstadt: boolean; /** Trockene Gegend: der Rasen ist eher strohgrün */ trocken?: boolean;
};
const NF = 96;
/** Malt den Stadtboden in ein Luftbild (RGBA, Kantenlänge w). Von der Zeichnung bleibt nur ein Hauch heller und dunkler Flecken, die Farbe kommt aus der Gegend. Rückgabe: wie viele Bildpunkte sich geändert haben */
export function stadtboden(d: Uint8ClampedArray, w: number, o: Stadtboden): number {
  const K = new Float32Array(NF * NF), S = new Float32Array(NF * NF), A = new Uint8Array(NF * NF); let voll = 0;
  for (let i = 0; i < NF * NF; i++) { const u = (i % NF + .5) / NF, v = (Math.floor(i / NF) + .5) / NF, s = o.stadt(u, v); A[i] = o.art(u, v); S[i] = weich(.06, .2, s); K[i] = befestigt(s, o.rasenstadt); if (A[i] < 2) voll = Math.max(voll, S[i]); }
  if (voll < .05) return 0;
  const [br, bg, bb] = o.boden, bl = .3 * br + .59 * bg + .11 * bb, RASEN = o.trocken ? [114, 118, 78] : [104, 122, 72], rl = .3 * RASEN[0] + .59 * RASEN[1] + .11 * RASEN[2]; let n = 0;
  // Weich von Feld zu Feld, sonst stünden Kästen im Boden
  const an = (F: Float32Array, x: number, y: number) => { const fx = Math.max(0, Math.min(NF - 1.001, (x + .5) / w * NF - .5)), fy = Math.max(0, Math.min(NF - 1.001, (y + .5) / w * NF - .5)), a = Math.floor(fx), b = Math.floor(fy), q = fx - a, t = fy - b, i = b * NF + a; return (F[i] * (1 - q) + F[i + 1] * q) * (1 - t) + (F[i + NF] * (1 - q) + F[i + NF + 1] * q) * t; };
  for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
    const art = A[Math.min(NF - 1, Math.floor((y + .5) / w * NF)) * NF + Math.min(NF - 1, Math.floor((x + .5) / w * NF))]; if (art === 2) continue;
    const s = an(S, x, y); if (s < .03) continue; const p = (y * w + x) * 4, r = d[p], g = d[p + 1], b = d[p + 2], l = .3 * r + .59 * g + .11 * b;
    const gr = art === 1 ? 1 : gruenheit(r, g, b), /* Ziegelrot und Orange sind nie Boden, sondern Dach oder Markise: auch in lockerer Bebauung weg damit */ dach = weich(1.22, 1.42, r / Math.max(g, 1)) * weich(1.5, 1.9, r / Math.max(b, 1)), k = art === 1 ? s * .85 : Math.max(an(K, x, y), dach * s) * (1 - gr) + s * gr * .7;
    if (k < .02) continue; const hell = Math.pow(Math.max(l, 12) / 120, .22), h = Math.max(.82, Math.min(1.14, hell)), f = (bl * h) / bl, q = (rl * h) / rl;
    d[p] = r + ((br * f) * (1 - gr) + RASEN[0] * q * gr - r) * k; d[p + 1] = g + ((bg * f) * (1 - gr) + RASEN[1] * q * gr - g) * k; d[p + 2] = b + ((bb * f) * (1 - gr) + RASEN[2] * q * gr - b) * k; n++;
  }
  return n;
}
/** Anteil Pflaster für die Maske der Kachel, 0 bis 1: überall, wo stadtboden keinen Rasen malt. gruen: wie grün das Satellitenbild dort ist */
export const pflasteranteil = (stadt: number, rasenstadt: boolean, gruen: number) => befestigt(stadt, rasenstadt) * (1 - .8 * klemm(gruen));

/** Meer und große Seen: Türkis ist das Wasser nur in den Tropen, am Mittelmeer und an wenigen klaren Küsten. Sonst ist es graugrün bis graublau und man sieht kaum einen Meter hinein.
 *  Rückgabe: was am Aussehen anders ist als in worldwater.ts, oder null */
export function kuestenwasser(art: string, lat: number, lon: number): { shallow: string; deep: string; bed: string; clarity: number; slope: number; spiegel: number } | null {
  if (art !== 'meer' && art !== 'hafen') return null; const a = Math.abs(lat);
  if (a < 30 || lat > 30 && lat < 46 && lon > -6 && lon < 37 /* Mittelmeer */ || lat < 0 && a < 40 && lon > 110 /* Australien */) return null;
  return { shallow: art === 'hafen' ? '#4c6460' : '#5b7770', deep: art === 'hafen' ? '#1f353d' : '#1d3a48', bed: '#8d8672', clarity: 1.1, slope: art === 'hafen' ? 3 : .5, spiegel: .7 };
}

/** Welche Bodenfotos geladen werden, als Nummern der Schichten (LAYERS in worldground.ts), in der Reihenfolge der Textur. Schnee (6) fehlt, wo keiner liegen kann. Asphalt (7) liegt immer dabei und immer zuletzt:
 *  Der Stadtwert uSoilA.z wechselt unterwegs (World.tsx). Fehlte das Foto, nahm die Grafikkarte die letzte vorhandene Schicht, also Sand oder Schnee, ohne deren mittlere Farbe herauszurechnen: Der Boden in Städten wurde orange oder weiß.
 *  Fragt der Shader nach Schicht 7 und es gibt nur 7 Schichten (0 bis 6), klemmt die Grafikkarte auf die letzte, und das ist dann der Asphalt */
export const bodenschichten = (schnee: boolean): number[] => schnee ? [0, 1, 2, 3, 4, 5, 6, 7] : [0, 1, 2, 3, 4, 5, 7];
