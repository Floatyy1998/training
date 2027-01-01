// 3D-Welt: Häuser, die in die Strecke ragen, werden an ihr entlang beschnitten. In engen Gassen stehen die Fronten so direkt am Weg, statt dass das ganze Haus fehlt
export type Ecke = [number, number];
const flaeche = (r: Ecke[]) => { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; } return a / 2; };
const drin = (r: Ecke[], x: number, z: number) => { let k = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > z !== r[j][1] > z && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) k = !k; return k; };
/** Fast gerade Züge zu geraden: behält nur Punkte, die mehr als tol neben der Verbindung liegen */
function straff(p: Ecke[], tol: number): Ecke[] {
  if (p.length < 3) return p; const keep = new Uint8Array(p.length); keep[0] = keep[p.length - 1] = 1; const todo = [[0, p.length - 1]];
  while (todo.length) { const [a, b] = todo.pop()!, dx = p[b][0] - p[a][0], dz = p[b][1] - p[a][1], l = Math.hypot(dx, dz) || 1e-9; let m = tol, at = -1; for (let i = a + 1; i < b; i++) { const t = Math.max(0, Math.min(1, ((p[i][0] - p[a][0]) * dx + (p[i][1] - p[a][1]) * dz) / l / l)), d = Math.hypot(p[i][0] - p[a][0] - dx * t, p[i][1] - p[a][1] - dz * t); if (d > m) { m = d; at = i; } } if (at > 0) { keep[at] = 1; todo.push([a, at], [at, b]); } }
  return p.filter((_, i) => keep[i]);
}
/** Dasselbe für einen geschlossenen Umriss */
function glatt(r: Ecke[], tol: number): Ecke[] {
  const q = r.filter((p, i) => Math.hypot(p[0] - r[(i + 1) % r.length][0], p[1] - r[(i + 1) % r.length][1]) > .04); if (q.length < 4) return q;
  let far = 1, m = 0; for (let i = 1; i < q.length; i++) { const d = Math.hypot(q[i][0] - q[0][0], q[i][1] - q[0][1]); if (d > m) { m = d; far = i; } }
  return [...straff(q.slice(0, far + 1), tol).slice(0, -1), ...straff([...q.slice(far), q[0]], tol).slice(0, -1)];
}
/** Streifen mit halber Breite d entlang eines Linienzugs, als Umriss. Die winzigen Versätze verhindern, dass Ecken genau aufeinander fallen */
function streifen(l: Ecke[], d: number): Ecke[] {
  const n = l.length, weit = (x: number, z: number) => { let m = Infinity; for (let i = 0; i < n - 1; i++) { const dx = l[i + 1][0] - l[i][0], dz = l[i + 1][1] - l[i][1], t = Math.max(0, Math.min(1, ((x - l[i][0]) * dx + (z - l[i][1]) * dz) / (dx * dx + dz * dz || 1e-9))); m = Math.min(m, Math.hypot(x - l[i][0] - dx * t, z - l[i][1] - dz * t)); } return m; };
  const seite = (s: number) => { const o: Ecke[] = []; for (let i = 0; i < n; i++) { const a = l[Math.max(0, i - 1)], b = l[i], c = l[Math.min(n - 1, i + 1)], n1 = [b[0] - a[0], b[1] - a[1]], n2 = [c[0] - b[0], c[1] - b[1]], l1 = Math.hypot(n1[0], n1[1]), l2 = Math.hypot(n2[0], n2[1]), u = l1 ? n1.map(v => v / l1) : n2.map(v => v / l2), w = l2 ? n2.map(v => v / l2) : u, k = Math.max(.25, 1 + u[0] * w[0] + u[1] * w[1]), end = i === 0 ? -d : i === n - 1 ? d : 0;
      const x = b[0] - (u[1] + w[1]) / k * d * s + u[0] * end + Math.sin(i * 7.3 + s) * .003, z = b[1] + (u[0] + w[0]) / k * d * s + u[1] * end + Math.cos(i * 5.1 + s) * .003; if (end || weit(x, z) > d * .96) o.push([x, z]); } return o; };
  return [...seite(1), ...seite(-1).reverse()];
}
/** Umriss A ohne die Fläche B. Beide ohne Selbstüberschneidung */
function ohne(A: Ecke[], B: Ecke[]): Ecke[][] {
  if (flaeche(A) < 0) A = [...A].reverse(); if (flaeche(B) < 0) B = [...B].reverse();
  type Schnitt = { i: number; t: number; j: number; u: number; p: Ecke; rein: boolean; a: number; b: number; weg: boolean }; const s: Schnitt[] = [];
  for (let i = 0; i < A.length; i++) { const p = A[i], q = A[(i + 1) % A.length], ax = q[0] - p[0], az = q[1] - p[1]; for (let j = 0; j < B.length; j++) { const r = B[j], o = B[(j + 1) % B.length], bx = o[0] - r[0], bz = o[1] - r[1], det = ax * bz - az * bx; if (Math.abs(det) < 1e-12) continue; const t = ((r[0] - p[0]) * bz - (r[1] - p[1]) * bx) / det, u = ((r[0] - p[0]) * az - (r[1] - p[1]) * ax) / det; if (t < 0 || t >= 1 || u < 0 || u >= 1) continue; s.push({ i, t, j, u, p: [p[0] + ax * t, p[1] + az * t], rein: det < 0, a: 0, b: 0, weg: false }); } }
  if (!s.length) return drin(B, A[0][0], A[0][1]) || drin(A, B[0][0], B[0][1]) ? [] : [A];
  // Beide Umrisse mit eingereihten Schnittpunkten. Außen herum folgt der Weg A, innen B rückwärts
  type Knoten = Ecke | Schnitt; const la: Knoten[] = [], lb: Knoten[] = [];
  A.forEach((p, i) => { la.push(p); for (const q of s.filter(k => k.i === i).sort((x, y) => x.t - y.t)) { q.a = la.length; la.push(q); } }); B.forEach((p, j) => { lb.push(p); for (const q of s.filter(k => k.j === j).sort((x, y) => x.u - y.u)) { q.b = lb.length; lb.push(q); } });
  const out: Ecke[][] = [], max = (la.length + lb.length) * 2;
  for (const start of s) { if (start.rein || start.weg) continue; const ring: Ecke[] = []; let cur = start, n = 0, ok = false;
    while (n < max) { cur.weg = true; ring.push(cur.p); let i = cur.a, q: Knoten; do { i = (i + 1) % la.length; q = la[i]; if (Array.isArray(q)) ring.push(q); n++; } while (Array.isArray(q) && n < max); if (Array.isArray(q) || !q.rein) break;
      ring.push(q.p); i = q.b; do { i = (i - 1 + lb.length) % lb.length; q = lb[i]; if (Array.isArray(q)) ring.push(q); n++; } while (Array.isArray(q) && n < max); if (Array.isArray(q) || q.rein) break; if (q === start) { ok = true; break; } if (q.weg) break; cur = q; }
    if (ok) out.push(ring); }
  return out;
}
/** Beschneidet einen Umriss an der Strecke. knoten: Punktnummern der Strecke, die in Frage kommen, aufsteigend. d: so viel Platz bleibt links und rechts der Mitte. Antwort: null, wenn die Strecke das Haus nicht berührt, sonst die Teile, die groß genug für ein Haus sind */
export function schneide(ring: Ecke[], p: { x: Float32Array; z: Float32Array; n: number }, knoten: ArrayLike<number>, d: number): Ecke[][] | null {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const q of ring) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); } const r = d + 1; x0 -= r; x1 += r; z0 -= r; z1 += r;
  let teile = [ring], beruehrt = false;
  for (let k = 0; k < knoten.length; k++) { const i = knoten[k]; if (p.x[i] < x0 || p.x[i] > x1 || p.z[i] < z0 || p.z[i] > z1) continue;
    let e = k; while (e + 1 < knoten.length && knoten[e + 1] === knoten[e] + 1 && p.x[knoten[e + 1]] >= x0 && p.x[knoten[e + 1]] <= x1 && p.z[knoten[e + 1]] >= z0 && p.z[knoten[e + 1]] <= z1) e++;
    const von = Math.max(0, i - 2), bis = Math.min(p.n - 1, knoten[e] + 2), zug: Ecke[] = []; for (let q = von; q <= bis; q++) zug.push([p.x[q], p.z[q]]); k = e; if (zug.length < 2) continue;
    const b = streifen(straff(zug, .22), d), neu: Ecke[][] = []; if (b.length < 3) continue; for (const t of teile) { const q = ohne(t, b); if (q.length !== 1 || q[0] !== t && Math.abs(Math.abs(flaeche(q[0])) - Math.abs(flaeche(t))) > .01) beruehrt = true; neu.push(...q); } teile = neu; }
  if (!beruehrt) return null;
  const s = Math.sign(flaeche(ring));
  return teile.map(t => glatt(Math.sign(flaeche(t)) === s ? t : [...t].reverse(), .2)).filter(t => { if (t.length < 3) return false; const a = Math.abs(flaeche(t)); let u = 0; for (let i = 0; i < t.length; i++) u += Math.hypot(t[i][0] - t[(i + 1) % t.length][0], t[i][1] - t[(i + 1) % t.length][1]); return a > 9 && 2 * a / u > 1.3; });
}
