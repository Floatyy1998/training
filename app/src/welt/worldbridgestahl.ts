// 3D-Welt: Stahlfachwerk über einer Eisenbahnbrücke, als Bogen (Köln, Hohenzollernbrücke) oder mit geradem Obergurt. Rechnet nur in Metern längs, quer und über der Fahrbahn, ohne three
import type { V3 } from './worldmesh.ts';

export type Fachwerk = {
  /** Obergurt gebogen oder gerade */ gurt: 'bogen' | 'gerade'; /** Höhe des Obergurts in der Mitte zur Weite */ pfeil: number; /** Abstand der Gurte in der Mitte. Höhe des Obergurts am Auflager */ tief: number; tor: number;
  /** Abstand der Hänger */ feld: number; ton: V3; /** Die Endfelder sind so lang wie dieser Anteil des Felds daneben */ rand: number; /** echte Weiten von West nach Ost, wenn bekannt */ felder?: number[];
};
/** Gerader Kastenträger: Anfang und Ende je längs, quer, hoch. breit quer dazu, hoch in der Ebene des Fachwerks */
export type Stab = { a: V3; e: V3; breit: number; hoch: number; hell: number };

/** Wo die Fachwerkwände stehen: je zwei Gleise zwischen zwei Wänden. gleise: Lage der Gleismitten quer. Kommen sich zwei Paare zu nah, rücken die Wände zusammen */
export function waende(gleise: number[]): [number, number][] {
  const g = [...gleise].sort((a, b) => a - b), paare: number[][] = [];
  for (let i = 0; i < g.length; i++) { const p = paare[paare.length - 1]; if (p && p.length < 2 && g[i] - p[0] < 5.6) p.push(g[i]); else paare.push([g[i]]); }
  const w = paare.map(p => [p[0] - 2.5, p[p.length - 1] + 2.5] as [number, number]);
  for (let i = 0; i + 1 < w.length; i++) if (w[i + 1][0] - w[i][1] < .9) { const m = (w[i][1] + w[i + 1][0]) / 2; w[i][1] = m - .45; w[i + 1][0] = m + .45; }
  return w;
}

/** Höhe von Ober- und Untergurt über der Fahrbahn, u von -1 bis 1 */
export function gurte(f: Fachwerk, weit: number, u: number): [oben: number, unten: number] {
  if (f.gurt === 'gerade') { const h = Math.max(6.6, weit * f.pfeil); return [Math.abs(u) > .999 ? 0 : h, 0]; }
  const H = weit * f.pfeil, tor = Math.min(f.tor, H * .5), v = 1 - u * u; return [tor + (H - tor) * v, Math.max(0, H - f.tief) * v];
}

/** Alle Stäbe eines Felds von a bis e zwischen zwei Wänden. stufe: Grafikstufe, 0 am gröbsten */
export function staebe(f: Fachwerk, a: number, e: number, wand: [number, number], stufe: number): Stab[] {
  const weit = e - a, n = Math.max(4, 2 * Math.round(weit / f.feld / 2)), s = (i: number) => a + weit * i / n, G = Array.from({ length: n + 1 }, (_, i) => gurte(f, weit, i / n * 2 - 1)), out: Stab[] = [], bogen = f.gurt === 'bogen';
  const stab = (s0: number, q0: number, y0: number, s1: number, q1: number, y1: number, breit: number, hoch: number, hell = 1) => { if (Math.hypot(s1 - s0, q1 - q0, y1 - y0) > .3) out.push({ a: [s0, q0, y0], e: [s1, q1, y1], breit, hoch, hell }); };
  for (const q of wand) {
    for (let i = 0; i < n; i++) {
      stab(s(i), q, G[i][0], s(i + 1), q, G[i + 1][0], .85, .8); if (bogen) stab(s(i), q, G[i][1], s(i + 1), q, G[i + 1][1], .8, .95, 1.04);
      // Schräge vom oberen Knoten nach außen unten, in der Mitte gespiegelt
      if (bogen || i && i < n - 1) { const links = i < n / 2, o = links ? i + 1 : i, u = links ? i : i + 1; stab(s(o), q, G[o][0], s(u), q, G[u][1], .4, .5, .95); } }
    for (let i = bogen ? 0 : 1; i <= (bogen ? n : n - 1); i++) { const [o, u] = G[i], ende = i === 0 || i === n; stab(s(i), q, u, s(i), q, o, ende ? .8 : .42, ende ? .9 : .5); if (bogen && u > 1.2 && !ende) stab(s(i), q, 0, s(i), q, u, .32, .55, .97); }
  }
  // Querverband oben: Riegel an jedem Knoten, dazwischen Kreuze, am Auflager ein hoher Rahmen über den Gleisen
  const [l, r] = wand; for (let i = bogen ? 0 : 1; i <= (bogen ? n : n - 1); i++) { const [o, u] = G[i], ende = i === 0 || i === n;
    if (ende) stab(s(i), l, o - .7, s(i), r, o - .7, .5, 1.5); else if (stufe || i % 2 === 0) { stab(s(i), l, o, s(i), r, o, .35, .45, .9); if (stufe && bogen && u > 6.4) stab(s(i), l, u, s(i), r, u, .3, .4, .85); }
    if (stufe && i + 1 <= (bogen ? n : n - 1)) { const p = G[i + 1][0]; stab(s(i), l, o, s(i + 1), r, p, .2, .2, .85); stab(s(i), r, o, s(i + 1), l, p, .2, .2, .85); } }
  return out;
}
