// 3D-Welt: stellt die überdachten Ladenstraßen und Gehwege aus worldueberdacht.ts als Bautypen auf (scripts/blender/typ_arkade.py). Ein Joch ist 5 m lang; gebogene Wege werden Joch für Joch nachgefahren
import type { Place } from './worldgrund.ts'; import type { Ueberdacht } from './worldueberdacht.ts';

type P2 = [number, number];
/** Maße der Modelle: lichte Weite, Weite mit Dachrand, Höhe */
const HALLE = { arkade_japan: { b: 7, voll: 7.9, h: 8.3 }, arkade_korea: { b: 5.5, voll: 6.3, h: 7.5 } }, GEHWEG = { b: 3.2, h: { arkade_gehweg: 5.7, arkade_gehweg_kyoto: 4.5 } }, JOCH = 5;
/** Welche Halle gehört in die Gegend? Sonst keine: Glaspassagen, Basare und Zeltdächer sehen anders aus. Miyajima hat Stoffbahnen, die man zusammenschiebt */
export function hallenart(lat: number, lon: number): keyof typeof HALLE | null {
  if (lat > 33.8 && lat < 38.7 && lon > 125.8 && lon < 129.7) return 'arkade_korea';
  return lat > 30 && lat < 46 && lon > 129.7 && lon < 146 && !(Math.abs(lat - 34.3) < .03 && Math.abs(lon - 132.32) < .03) ? 'arkade_japan' : null;
}
const laenge = (l: P2[]) => l.slice(1).reduce((a, q, i) => a + Math.hypot(q[0] - l[i][0], q[1] - l[i][1]), 0);
/** Kurze Haken an den Enden weg: dort biegt der Weg zur Ampel ab, das Dach nicht */
export function ohneHaken(l: P2[]): P2[] {
  const o = l.filter((q, i) => !i || Math.hypot(q[0] - l[i - 1][0], q[1] - l[i - 1][1]) > .3), knick = (a: P2, b: P2, c: P2) => { const u = Math.atan2(b[1] - a[1], b[0] - a[0]) - Math.atan2(c[1] - b[1], c[0] - b[0]); return Math.abs(Math.atan2(Math.sin(u), Math.cos(u))); };
  while (o.length > 2 && Math.hypot(o[1][0] - o[0][0], o[1][1] - o[0][1]) < 9 && knick(o[0], o[1], o[2]) > .3) o.shift();
  while (o.length > 2) { const n = o.length; if (Math.hypot(o[n - 1][0] - o[n - 2][0], o[n - 1][1] - o[n - 2][1]) < 9 && knick(o[n - 3], o[n - 2], o[n - 1]) > .3) o.pop(); else break; }
  return o;
}
const abstand = (l: P2[], x: number, z: number) => { let b = 1e9; for (let i = 1; i < l.length; i++) { const [ax, az] = l[i - 1], dx = l[i][0] - ax, dz = l[i][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); b = Math.min(b, Math.hypot(ax + dx * t - x, az + dz * t - z)); } return b; };

/** Alle Dächer einer Kachel. x0, z0: ihre Nordwestecke in der Welt; boden: Höhe des Geländes; strecke: seitlicher Abstand der Strecke vom Punkt (x, z) entlang (nx, nz), null wenn sie weiter als 12 m weg ist;
    half: halbe Breite des Laufwegs. So weit rücken die Stützen auseinander, dass niemand hindurchläuft */
export function arkaden(liste: Ueberdacht[], o: { x0: number; z0: number; seite: number; lat: number; lon: number; half: number; boden: (x: number, z: number) => number; strecke?: (x: number, z: number, nx: number, nz: number) => number | null }): Place[] {
  const out: Place[] = [], art = hallenart(o.lat, o.lon), alle = liste.map(u => ({ u, l: ohneHaken(u.linie) })), hallen: { l: P2[]; b: number }[] = [], amRand = (q: P2) => q.some(v => v < .2 || v > o.seite - .2);
  const setz = (typ: string, x: number, z: number, dx: number, dz: number, w: number, d: number, h: number) => { const X = o.x0 + x, Z = o.z0 + z, m = 3, s = (o.boden(X + dx * m, Z + dz * m) - o.boden(X - dx * m, Z - dz * m)) / (2 * m); out.push({ typ, x: X, y: o.boden(X, Z), z: Z, yaw: Math.atan2(-dx, -dz), w, d, h, ...(Math.abs(s) > .01 ? { hang: [s * dx, s * dz] as [number, number] } : {}) }); };
  for (const { u, l } of alle.sort((a, b) => laenge(b.l) - laenge(a.l))) {
    const lang = laenge(l), halle = u.art === 'dach'; if (!art || lang < 4 || (!halle && art !== 'arkade_japan')) continue;
    const n = Math.max(1, Math.round(lang / JOCH)), S = [0]; for (let i = 1; i < l.length; i++) S.push(S[i - 1] + Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]));
    const bei = (s: number): P2 => { let i = 1; while (i < l.length - 1 && S[i] < s) i++; const t = (s - S[i - 1]) / (S[i] - S[i - 1] || 1); return [l[i - 1][0] + (l[i][0] - l[i - 1][0]) * t, l[i - 1][1] + (l[i][1] - l[i - 1][1]) * t]; };
    const Q = Array.from({ length: n + 1 }, (_, k) => bei(lang * k / n)), stand: ({ x: number; z: number; dx: number; dz: number; w: number } | null)[] = []; if (!halle && Math.abs(o.lat - 34.3) < .03) continue;
    // Gehwegdach: die Straße liegt auf der Seite des Dachs gegenüber
    let zur = 1, allein = false; if (!halle) { const m = bei(lang / 2), a = Q[0], b = Q[n], ex = (b[0] - a[0]) / (lang || 1), ez = (b[1] - a[1]) / (lang || 1), wert = [1, -1].map(s => Math.min(...alle.filter(q => q.l !== l && q.u.art === 'gehweg').map(q => abstand(q.l, m[0] - ez * s * 12, m[1] + ex * s * 12)))); zur = wert[0] <= wert[1] ? 1 : -1; if (Math.min(...wert) > 25) { const r = o.strecke?.(o.x0 + m[0], o.z0 + m[1], -ez, ex); if (r != null && Math.abs(r) > 1.2) { zur = r > 0 ? 1 : -1; allein = true; } } }
    // Liegt der Gehweg der Karte als Ganzes ein paar Meter neben der Strecke, kommt das Dach zu ihr: Die Welt baut den Gehweg dort, wo man läuft, sonst stünde es auf der Fahrbahn
    let zurStrecke = false; if (!halle && o.strecke) { const r = Q.slice(1).map((b, k) => { const a = Q[k], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return o.strecke!(o.x0 + (a[0] + b[0]) / 2, o.z0 + (a[1] + b[1]) / 2, -(b[1] - a[1]) / d, (b[0] - a[0]) / d) ?? 99; }), m = [...r].sort((a, b) => a - b)[r.length >> 1]; zurStrecke = Math.abs(m) > 2.5 && Math.abs(m) < 8 && r.every(q => Math.abs(q - m) < 2); if (zurStrecke && allein) zur = m > 0 ? -1 : 1; /* die Häuser stehen dann auf der Seite der Strecke, die Fahrbahn drüben */ }
    for (let k = 0; k < n; k++) {
      const a = Q[k], b = Q[k + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; let dx = (b[0] - a[0]) / d, dz = (b[1] - a[1]) / d, x = (a[0] + b[0]) / 2, z = (a[1] + b[1]) / 2;
      // Wo zwei Hallen sich kreuzen, bleibt nur das Dach der längeren
      if (halle && hallen.some(q => abstand(q.l, x, z) < q.b / 2 + 1.2)) { stand.push(null); continue; }
      let q = o.strecke?.(o.x0 + x, o.z0 + z, -dz, dx) ?? null; if (zurStrecke && q !== null) { x -= dz * q; z += dx * q; q = 0; } const frei = q === null ? 0 : q; let w: number, tief = d + .02;
      if (halle) { const M = HALLE[art]; w = u.breite * M.b / M.voll; if (q !== null) w = Math.max(w, Math.min(2 * (Math.abs(frei) + o.half + .35), w + 2.6)); /* jedes zweite Joch umgedreht, dann hängen nicht überall dieselben Schilder */ const um = k % 2 ? -1 : 1; setz(art === 'arkade_japan' && k % 4 === 2 ? 'arkade_japan_laterne' : art, x, z, dx * um, dz * um, w, tief, M.h); stand.push({ x, z, dx, dz, w }); continue; }
      // +x des Modells zeigt zur Straße, das ist bei Blick entlang (dx, dz) rechts, also (-dz, dx)
      if (zur < 0) { dx = -dx; dz = -dz; } w = u.breite; const r = q === null ? null : frei * zur, stuetze = u.breite * .44; if (r !== null && Math.abs(r) < 6) { const mehr = Math.min(1.6, Math.max(0, r + o.half + .35 - stuetze)); w += mehr; x += -dz * mehr / 2; z += dx * mehr / 2; }
      const typ = Math.abs(o.lat - 35.005) < .02 ? 'arkade_gehweg_kyoto' : 'arkade_gehweg'; setz(typ, x, z, dx, dz, w, tief, GEHWEG.h[typ]); stand.push(null);
    }
    if (!halle) continue; hallen.push({ l, b: u.breite });
    // Tore an beide Enden, außer an der Kachelkante und dort, wo eine andere Halle anschließt
    for (const [e, k] of [[l[0], 0], [l[l.length - 1], n - 1]] as [P2, number][]) { const j = stand[k]; if (!j || amRand(e) || alle.some(q => q.l !== l && q.u.art === 'dach' && abstand(q.l, e[0], e[1]) < q.u.breite / 2 + 2)) continue; const s = k || n === 1 && e === l[l.length - 1] ? 1 : -1, miyuki = Math.abs(o.lat - 34.831) < .02 && Math.abs(o.lon - 134.692) < .02 && Math.abs(j.dz) > .8, typ = art === 'arkade_korea' ? 'arkade_korea_tor' : miyuki ? 'arkade_miyuki_tor' : 'arkade_japan_tor', M = HALLE[art];
      setz(typ, e[0] + j.dx * s * (miyuki ? 1.6 : .3), e[1] + j.dz * s * (miyuki ? 1.6 : .3), j.dx * s, j.dz * s, miyuki ? j.w * 7.4 / 7 : j.w * (art === 'arkade_korea' ? 5.1 / 5.5 : 6.7 / 7), miyuki ? 4.7 : .6, typ === 'arkade_miyuki_tor' ? 8.45 : art === 'arkade_korea' ? 9.9 : 11.1); }
  }
  return out;
}
