// 3D-Welt: Wer zu Fuß unterwegs ist, läuft neben einer Fahrbahn auf dem Gehweg statt zwischen den Autos.
// Das Straßennetz meldet je Punkt der Strecke die beiden Kanten des Gehwegs (worldroads.ts, geh), quer zur Strecke in Metern, rechts positiv. 0, 0: kein Gehweg.

/** Spur auf dem Gehweg: in der Mitte, aber höchstens 1,6 m vom Bordstein. a: Kante am Bordstein, b: Kante am Haus */
export const laufspur = (a: number, b: number) => a || b ? a + Math.sign(b - a) * Math.min(Math.abs(b - a) / 2, 1.6) : 0;

/** Spur am Punkt i. An Einmündungen fehlt der Gehweg ein Stück: Geht er binnen `weit` Punkten auf derselben Seite weiter, bleibt die Spur gerade. geh: je Punkt zwei Werte, n Punkte */
export function spurAn(geh: ArrayLike<number>, i: number, n: number, weit: number): number {
  const s = (k: number) => k < 0 || k >= n ? 0 : laufspur(geh[k * 2], geh[k * 2 + 1]), h = s(i); if (h) return h;
  let v = 0, z = 0, kv = 0, kz = 0; for (let k = 1; k <= weit && !v; k++) { v = s(i - k); kv = k; } for (let k = 1; k <= weit && !z; k++) { z = s(i + k); kz = k; }
  return v && z && v * z > 0 ? (v * kz + z * kv) / (kv + kz) : 0;
}
