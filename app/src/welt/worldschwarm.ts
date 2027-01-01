// Der Strom der Mopeds in Süd- und Südostasien, Teil 1: welcher Teil der Fahrbahn frei ist. Reine Rechnung ohne three, läuft im Faden, einmal je naher Kachel (gerufen aus worldverkehr.ts).
// Anders als Autos halten Mopeds keine Spur: Sie dürfen auf der ganzen freien Breite fahren und weichen einander, Autos, Menschen und dem Nutzer selbst aus (worldschwarmfluss.ts). Prüfung: tests/welt/schwarm.test.ts

/** Zahlen je Querschnitt: Mitte x und z, Richtung nach rechts x und z, freier Rand links (negativ) und rechts in Metern ab der Mitte, Höhe an beiden Rändern */
export const SCHNITT = 8;
/** Zahlen je Strang: erster Querschnitt, Anzahl, Tempo in m/s, Merkmale (1 Einbahn, 2 Hauptstraße, 4 Linksverkehr), halbe Breite der Fahrbahn, Nummer der Straße */
export const STRANG = 6;
/** Zahlen je Halt: Strang, Richtung (1 oder −1), Meter ab Anfang, Takt (−1 ohne Ampel), Versatz, Überweg (−1 keiner) */
export const SHALT = 6;
export type Schwarmnetz = { schnitte: Float32Array; straenge: Float32Array; shalte: Float32Array };

type P = { x: number; z: number; h: number; tx: number; tz: number };
export type Schwarmstrasse = { /** Punkte alle 3 m */ Z: readonly P[]; nah: readonly boolean[]; einbahn: boolean; haupt: boolean; tempo: number; bruecke: boolean; nr: number };
export type Schwarmwelt = {
  links: boolean; steht(x: number, z: number, abstand: number): boolean; nass(x: number, z: number): boolean; hoch(x: number, z: number): number; deck?(x: number, z: number): number;
  /** Haltelinien auf einer Fahrlinie: Meter, Takt, Versatz, Überweg */ halte(Q: number[][], ab: number[]): [number, number, number, number][];
};
/** Halbe Breite eines Mopeds samt Lenker */ export const HALB = .37;
const SCHRITT = 3, ENG = 1.3;

export function schwarmnetz(strassen: readonly Schwarmstrasse[], W: Schwarmwelt): Schwarmnetz {
  const schnitte: number[] = [], straenge: number[] = [], shalte: number[] = [];
  for (const S of strassen) { const Z = S.Z, n = Z.length, A = new Float32Array(n).fill(NaN), B = new Float32Array(n).fill(NaN);
    for (let i = 0; i < n; i++) { const p = Z[i]; if (!S.nah[i] || p.h < 1.35) continue; const grenze = p.h - HALB - .06, frei = (q: number) => { const x = p.x - p.tz * q, z = p.z + p.tx * q; return W.steht(x, z, HALB) && !W.nass(x, z); };
      let m = NaN; for (let k = 0; k <= grenze && Number.isNaN(m); k += .3) for (const q of k ? [k, -k] : [0]) if (frei(q)) { m = q; break; } if (Number.isNaN(m)) continue; let a = m, b = m; while (a - .2 >= -grenze && frei(a - .2)) a -= .2; while (b + .2 <= grenze && frei(b + .2)) b += .2; if (b - a >= ENG - .3) { A[i] = a; B[i] = b; } }
    // Enger wird es allmählich: höchstens 50 cm je 3 m, damit niemand an einem Hindernis hart zur Seite muss
    for (const r of [1, -1]) for (let k = 1; k < n; k++) { const i = r > 0 ? k : n - 1 - k, v = i - r; if (Number.isNaN(A[i]) || Number.isNaN(A[v])) continue; const a = Math.max(A[i], A[v] - .5), b = Math.min(B[i], B[v] + .5); if (b - a > .5) { A[i] = a; B[i] = b; } else A[i] = B[i] = NaN; }
    let von = -1; const fertig = (bis: number) => { const i0 = von; von = -1; if (i0 < 0 || bis - i0 < 5) return; const zeilen: number[][] = []; const setz = () => { const l = zeilen.splice(0); if (l.length < 5) return; const nr = straenge.length / STRANG, erst = schnitte.length / SCHNITT; for (const q of l) for (const v of q) schnitte.push(v); straenge.push(erst, l.length, S.tempo, (S.einbahn ? 1 : 0) + (S.haupt ? 2 : 0) + (W.links ? 4 : 0), S.Z[i0].h, S.nr);
        const lang = l.reduce((s, q, i) => i ? s + Math.hypot(q[0] - l[i - 1][0], q[1] - l[i - 1][1]) : 0, 0); for (const r of S.einbahn ? [1] : [1, -1]) { const seite = r * (W.links ? -1 : 1), Q = l.map(q => { const o = S.einbahn ? (q[4] + q[5]) / 2 : seite > 0 ? q[5] * .55 : q[4] * .55; return [q[0] + q[2] * o, q[1] + q[3] * o]; }); if (r < 0) Q.reverse(); const ab = [0]; for (let i = 1; i < Q.length; i++) ab.push(ab[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])); const g = lang / (ab[ab.length - 1] || 1); for (const [s, t, v, w] of W.halte(Q, ab)) shalte.push(nr, r, r > 0 ? s * g : lang - s * g, t, v, w); } };
      for (let i = i0; i < bis; i++) { const p = Z[i], nx = -p.tz, nz = p.tx, xa = p.x + nx * A[i], za = p.z + nz * A[i], xb = p.x + nx * B[i], zb = p.z + nz * B[i], ya = W.hoch(xa, za), yb = W.hoch(xb, zb), v = zeilen[zeilen.length - 1];
        if (!Number.isFinite(ya) || !Number.isFinite(yb) || S.bruecke && !(Math.abs((W.deck?.(p.x, p.z) ?? NaN) - (ya + yb) / 2) < .6) || v && Math.max(Math.abs(ya - v[6]), Math.abs(yb - v[7])) > 1.1) { setz(); continue; } /* Knick in der Straße: Hier endet der Strang, die Mopeds nehmen den Bogen. Sonst spränge, wer außen fährt */ if (zeilen.slice(-3).some(q => Math.hypot(q[0] - p.x, q[1] - p.z) < 4.5 && q[2] * nx + q[3] * nz < .8)) { setz(); continue; } zeilen.push([p.x, p.z, nx, nz, A[i], B[i], ya, yb]); } setz(); };
    for (let i = 0; i <= n; i++) { if (i < n && !Number.isNaN(A[i])) { if (von < 0) von = i; } else fertig(i); } }
  return { schnitte: Float32Array.from(schnitte), straenge: Float32Array.from(straenge), shalte: Float32Array.from(shalte) };
}
export const SCHWARMSCHRITT = SCHRITT;
