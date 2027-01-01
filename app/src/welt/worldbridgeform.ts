// 3D-Welt: Serienteile der Brücken als kleine Formen: Geländerfelder und Lampen. Jede Form gibt es in drei Feinheiten (0 nah, 2 fern), Lampen und Figuren dazu als Umriss für ganz weit weg (FERN). Nur Zahlen, ohne three
// Geländerfelder sind 1 breit (x von -.5 bis .5) und 1 hoch, die Welt zieht sie auf Maß. Lampen stehen in Metern bei 0, Vorderseite nach +z
import { rgb, type Flat, type V3 } from './worldmesh.ts';

type Zeichner = ReturnType<typeof zeichner>;
/** Sammelt Dreiecke mit weichen Kanten. sx, sy: Maß, durch das am Ende geteilt wird, damit das Feld 1 breit und 1 hoch ist */
function zeichner(sx = 1, sy = 1) {
  const pos: number[] = [], norm: number[] = [], col: number[] = [], idx: number[] = [];
  const punkt = (p: V3, n: V3, c: V3) => { pos.push(p[0] / sx, p[1] / sy, p[2]); /* Die Normale gilt nach dem Ziehen: three rechnet mit der umgekehrten Streckung zurück */ const q = [n[0] * sx, n[1] * sy, n[2]], l = Math.hypot(q[0], q[1], q[2]) || 1; norm.push(q[0] / l, q[1] / l, q[2] / l); col.push(c[0], c[1], c[2]); return pos.length / 3 - 1; };
  const Z = {
    /** Quader von a bis b. seiten: welche Seiten gebraucht werden, x X y Y z Z (klein: zur kleineren Koordinate) */
    kiste(a: V3, b: V3, c: V3, seiten = 'xXyYzZ') { for (const [s, n, e] of [['x', [-1, 0, 0], [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]]], ['X', [1, 0, 0], [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]]], ['y', [0, -1, 0], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]], ['Y', [0, 1, 0], [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]]], ['z', [0, 0, -1], [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]]], ['Z', [0, 0, 1], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]]] as [string, V3, V3[]][]) { if (!seiten.includes(s)) continue; const i = e.map(q => punkt(q.map((v, k) => v ? b[k] : a[k]) as V3, n, c)); idx.push(i[0], i[1], i[2], i[0], i[2], i[3]); } },
    /** Drehkörper um eine senkrechte Achse. profil: Radius, Höhe, von unten nach oben */
    dreh(profil: [number, number][], n: number, c: V3 | ((k: number) => V3), x = 0, z = 0) { const r0 = pos.length / 3; profil.forEach(([r, y], k) => { const a = profil[Math.max(0, k - 1)], b = profil[Math.min(profil.length - 1, k + 1)], dr = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dr, dy) || 1, f = typeof c === 'function' ? c(k) : c; for (let i = 0; i <= n; i++) { const g = i / n * Math.PI * 2, u = Math.cos(g), v = Math.sin(g); punkt([x + u * r, y, z + v * r], [u * dy / l, -dr / l, v * dy / l], f); } }); for (let k = 0; k + 1 < profil.length; k++) for (let i = 0; i < n; i++) { const a = r0 + k * (n + 1) + i, b = a + n + 1; idx.push(a, b, b + 1, a, b + 1, a + 1); } },
    /** Rohr entlang eines Linienzugs, der Halbmesser darf sich ändern. Die Enden laufen spitz oder stumpf offen aus */
    rohr(p: V3[], r: number | ((t: number) => number), n: number, c: V3) { const r0 = pos.length / 3; p.forEach((q, k) => { const a = p[Math.max(0, k - 1)], b = p[Math.min(p.length - 1, k + 1)]; let d: V3 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; const l = Math.hypot(...d) || 1; d = [d[0] / l, d[1] / l, d[2] / l]; const h: V3 = Math.abs(d[2]) < .8 ? [0, 0, 1] : [1, 0, 0], u: V3 = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]], ul = Math.hypot(...u) || 1; const e: V3 = [u[0] / ul, u[1] / ul, u[2] / ul], f: V3 = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]], m = typeof r === 'number' ? r : r(k / (p.length - 1)); for (let i = 0; i <= n; i++) { const g = (i + .5) / n * Math.PI * 2, s = Math.cos(g), t = Math.sin(g), v: V3 = [e[0] * s + f[0] * t, e[1] * s + f[1] * t, e[2] * s + f[2] * t]; punkt([q[0] + v[0] * m, q[1] + v[1] * m, q[2] + v[2] * m], v, c); } }); for (let k = 0; k + 1 < p.length; k++) for (let i = 0; i < n; i++) { const a = r0 + k * (n + 1) + i, b = a + n + 1; idx.push(a, b + 1, b, a, a + 1, b + 1); } },
    /** Ebenes Netz aus nx mal ny Feldern, Lage aus u und v von 0 bis 1 */
    netz(nx: number, ny: number, lage: (u: number, v: number) => V3, n: V3, c: V3) { const r0 = pos.length / 3; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) punkt(lage(i / nx, j / ny), n, c); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = r0 + j * (nx + 1) + i, b = a + nx + 1; idx.push(a, a + 1, b + 1, a, b + 1, b); } },
    /** Wie viele Ecken schon da sind */
    zahl: () => pos.length / 3,
    fertig: (): Flat => ({ pos: Float32Array.from(pos), norm: Float32Array.from(norm), uv: new Float32Array(pos.length / 3 * 2).fill(.01), col: Float32Array.from(col), idx: Uint32Array.from(idx) }),
  };
  return Z;
}
const kurve = (n: number, f: (t: number) => V3) => Array.from({ length: n + 1 }, (_, i) => f(i / n));

// ---------- Geländer ----------
/** Gusseisen der Berliner Schlossbrücke: schwerer Rahmen mit Sockel und Abdeckung, in der Öffnung Ranken um eine Rosette. 2,55 m breit, 1,16 m hoch */
function guss(fein: number): Flat {
  const B = 2.55, H = 1.16, Z = zeichner(B, H), C = rgb('#5d7a60'), D = rgb('#4c6650'), HELL = rgb('#6d8b6f'), h = B / 2, T = .06;
  if (fein > 1) { Z.kiste([-h, 0, -T], [h, .34, T], D, 'zZ'); Z.kiste([-h, .86, -T], [h, H, T], C, 'zZYy'); for (const x of [-h, h - .2, -.1]) Z.kiste([x, .34, -T], [x + .2, .86, T], C, 'zZxX'); return Z.fertig(); }
  // Sockel in zwei Stufen, Rahmen, Abdeckung
  Z.kiste([-h, 0, -.09], [h, .14, .09], D, 'zZY'); Z.kiste([-h, .14, -.07], [h, .34, .07], C, 'zZY'); Z.kiste([-h, .9, -T], [h, 1.08, T], C, 'zZy'); Z.kiste([-h, 1.08, -.1], [h, H, .1], HELL, 'zZYy');
  for (const s of [-1, 1]) { const a = s < 0 ? -h : h - .24; Z.kiste([a, .34, -T], [a + .24, .9, T], C, 'zZxX'); /* Füllung im Pfosten */ if (!fein) for (const z of [-1, 1]) Z.kiste([a + .06, .42, z > 0 ? T : -T - .02], [a + .18, .82, z > 0 ? T + .02 : -T], HELL, z > 0 ? 'ZxXyY' : 'zxXyY'); }
  /* zwei Felder mit einem schmalen Steg */ Z.kiste([-.07, .34, -T], [.07, .9, T], C, 'zZxX'); const w = h - .24, n = fein ? 5 : 8, k = fein ? 3 : 4;
  for (const s of [-1, 1]) { const m = s * (.07 + w) / 2, b = (w - .07) / 2;
    /* Leiste um die Öffnung */ if (!fein) for (const z of [-1, 1]) { const q = z * (T + .012); for (const [x0, y0, x1, y1] of [[m - b, .34, m + b, .37], [m - b, .87, m + b, .9], [m - b, .37, m - b + .03, .87], [m + b - .03, .37, m + b, .87]]) Z.kiste([x0, y0, Math.min(q, z * T * .4)], [x1, y1, Math.max(q, z * T * .4)], HELL, z > 0 ? 'ZxXyY' : 'zxXyY'); }
    // Rosette in der Mitte, zu beiden Seiten ein Delphin aus einem dicken, geschwungenen Leib, darüber Ranken
    Z.rohr(kurve(fein ? 6 : 10, t => [m + Math.cos(t * Math.PI * 2) * .13, .62 + Math.sin(t * Math.PI * 2) * .17, 0]), .03, k, C); if (!fein) Z.rohr(kurve(5, t => [m, .5 + t * .24, 0]), t => .055 * Math.sin(Math.PI * (.12 + t * .76)), 5, HELL);
    for (const r of [-1, 1]) { Z.rohr(kurve(n, t => [m + r * (.18 + t * .24), .42 + Math.sin(t * Math.PI * 1.6) * .17 + t * .22, Math.sin(t * 6) * .012]), t => .062 * (1 - t) ** .7 + .012, k, C); if (!fein) Z.rohr(kurve(n, t => { const g = t * Math.PI * 2.1; return [m + r * (b - .1 - Math.cos(g) * .085 * (1 - t * .6)), .52 - Math.sin(g) * .11 * (1 - t * .6), 0]; }), t => .024 - t * .012, k, C);
      if (!fein) { Z.rohr(kurve(5, t => [m + r * (.14 + t * .3), .8 + Math.sin(t * Math.PI) * .05, 0]), t => .02 - t * .01, 3, HELL); Z.rohr(kurve(4, t => [m + r * (.2 + t * .1), .4 - Math.sin(t * Math.PI) * .02 + t * .12, .02]), t => .035 * (1 - t) + .006, 3, HELL); } } }
  return Z.fertig();
}
/** Schlankes Stahlgeländer: Pfosten, Handlauf, zwei Zentimeter dünne Stäbe. 2 m breit, 1 m hoch */
function stahl(fein: number, ton = '#3a4145'): Flat {
  const B = 2, H = 1, Z = zeichner(B, H), C = rgb(ton), h = B / 2; Z.kiste([-h, H - .05, -.03], [h, H, .03], C, fein > 1 ? 'zZY' : 'zZYy'); Z.kiste([-h, .1, -.015], [h, .13, .015], C, fein > 1 ? 'zZ' : 'zZYy'); Z.kiste([-h, 0, -.03], [-h + .05, H - .05, .03], C, 'xXzZ');
  const n = [17, 8, 0][fein], d = [.01, .012, 0][fein]; for (let i = 0; i < n; i++) { const x = -h + .05 + (B - .05) * (i + 1) / (n + 1); Z.kiste([x - d, .13, -d], [x + d, H - .05, d], C, 'xXzZ'); } return Z.fertig();
}
/** Brüstung der Engelsbrücke in Rom: gedrungene Pfosten und schwere Deckplatte aus Travertin, in den Öffnungen ein geschmiedetes Rautengitter. 2,1 m breit, 1,04 m hoch */
function travertin(fein: number): Flat {
  const B = 2.1, H = 1.04, Z = zeichner(B, H), C = rgb('#d2c5aa'), D = rgb('#b9ab8f'), HELL = rgb('#ddd2ba'), E = rgb('#2f3230'), h = B / 2, p = .4, T = .2, u = .17, o = H - .2, S = fein > 1 ? 'zZ' : 'zZY';
  Z.kiste([-h, 0, -T - .02], [h, u, T + .02], D, 'zZY'); Z.kiste([-h, o, -T - .07], [h, H, T + .07], HELL, 'zZYy');
  for (const [a, b] of [[-h, -h + p], [h - p, h]]) { Z.kiste([a, u, -T], [b, o, T], C, 'xXzZ'); if (fein < 2) { Z.kiste([a, u, -T - .05], [b + (a < 0 ? .05 : 0), u + .12, T + .05], C, S + 'xX'); Z.kiste([a - (a < 0 ? 0 : .05), o - .1, -T - .04], [b + (a < 0 ? .05 : 0), o, T + .04], C, 'zZyxX'); } }
  const w = h - p, n = [7, 4, 0][fein], d = o - u; if (!n) { Z.kiste([-w, u + d * .46, -.02], [w, u + d * .54, .02], E, 'zZ'); for (const x of [-.36, 0, .36]) Z.kiste([x - .02, u, -.02], [x + .02, o, .02], E, 'zZ'); return Z.fertig(); }
  for (let i = 0; i <= n; i++) for (const s of [-1, 1]) { /* schräge Stäbe, an den Rändern der Öffnung gekappt */ const m = -w + 2 * w * i / n, x0 = m - s * d / 2, x1 = m + s * d / 2, a = Math.max(-w, Math.min(w, x0)), b = Math.max(-w, Math.min(w, x1)); if (Math.abs(a - b) < .02) continue; Z.rohr([[a, u + (a - x0) * s, 0], [b, u + (b - x0) * s, 0]], .014, fein ? 3 : 4, E); }
  return Z.fertig();
}
/** Brüstung der Tower Bridge: blauer Rahmen, weiße Platte mit zwei Vierpässen, daneben ein schmaler Pfosten mit roter Nische. 2,2 m breit, 1,12 m hoch */
function tower(fein: number): Flat {
  const B = 2.2, H = 1.12, Z = zeichner(B, H), BL = rgb('#2f5e92'), DU = rgb('#234b78'), WE = rgb('#dcdcd8'), GR = rgb('#a9adb0'), RO = rgb('#c01812'), h = B / 2, p = -h + .46, T = .07;
  Z.kiste([-h, 0, -.12], [h, .14, .12], DU, 'zZY'); Z.kiste([-h, H - .16, -.17], [h, H - .03, .17], BL, 'zZy'); Z.kiste([-h, H - .03, -.12], [h, H, .12], BL, 'zZY'); if (fein < 2) for (const z of [-1, 1]) Z.kiste([-h, H - .03, z > 0 ? .12 : -.17], [h, H - .029, z > 0 ? .17 : -.12], BL, 'Y');
  Z.kiste([-h, .14, -T], [h, H - .16, T], BL, 'zZ'); for (const z of [-1, 1]) { const vor = (x0: number, y0: number, x1: number, y1: number, a: number, b: number, c: V3, s = 'xXyY') => Z.kiste([x0, y0, z > 0 ? a : -b], [x1, y1, z > 0 ? b : -a], c, (z > 0 ? 'Z' : 'z') + (fein ? '' : s));
    vor(-h, .14, -h + .07, H - .16, T, T + .05, DU); vor(p - .07, .14, p, H - .16, T, T + .05, DU); vor(-h + .15, .26, p - .15, H - .3, T, T + .012, RO); vor(p + .05, .21, h - .05, H - .23, T, T + .03, WE); if (fein > 1) continue;
    // zwei Kreise mit je vier Blättern, erhaben auf der Platte, dahinter ein grauer Grund
    const m0 = (p + .05 + h - .05) / 2, w = (h - p - .1) / 2, my = .55, R = .285, g = z * (T + .034); vor(p + .11, .27, h - .11, H - .29, T + .03, T + .031, GR, ''); for (const k of [-1, 1]) { const mx = m0 + k * w * .47; Z.rohr(kurve(fein ? 8 : 16, t => [mx + Math.cos(t * Math.PI * 2) * R, my + Math.sin(t * Math.PI * 2) * R, g]), .028, fein ? 3 : 4, WE);
      for (let i = 0; i < 4; i++) { const a = (i + .5) * Math.PI / 2, u = Math.cos(a), v = Math.sin(a); if (fein) Z.kiste([mx + u * .13 - .05, my + v * .13 - .05, z > 0 ? g : g - .012], [mx + u * .13 + .05, my + v * .13 + .05, z > 0 ? g + .012 : g], WE, z > 0 ? 'Z' : 'z'); else Z.rohr(kurve(6, t => [mx + u * .135 + Math.cos(t * Math.PI * 2) * .085, my + v * .135 + Math.sin(t * Math.PI * 2) * .085, g]), .02, 3, WE); } }
    if (!fein) for (const [x, y] of [[m0, H - .33], [m0, .31], [p + .13, H - .33], [p + .13, .31], [h - .13, H - .33], [h - .13, .31]]) Z.kiste([x - .04, y - .04, z > 0 ? g - .01 : g - .012], [x + .04, y + .04, z > 0 ? g + .012 : g + .01], WE, z > 0 ? 'Z' : 'z'); }
  return Z.fertig();
}
/** Anteil des Schlösserbilds (scripts/bruecke-schloesser.mjs), der unten grau bleibt: auf ihn zeigt der Rahmen */
const SCHLOSSRAND = .048;
/** Gitter zwischen Gleis und Gehweg der Hohenzollernbrücke, voll mit Vorhängeschlössern. 2 m breit, 1,3 m hoch. Die Schlösser sind ein Bild in echter Größe auf einer Fläche je Seite; nah ist sie ein Netz aus 7-cm-Feldern, das die Welt nach dem Bild wölbt */
function schloesser(fein: number): Flat {
  const B = 2, H = 1.3, Z = zeichner(B, H), C = rgb('#7d877a'), h = B / 2, W: V3 = [1, 1, 1]; Z.kiste([-h, H - .06, -.05], [h, H, .05], C, 'zZYy'); Z.kiste([-h, 0, -.055], [-h + .06, H, .055], C, 'xXzZ'); Z.kiste([-h, .06, -.02], [h, .12, .02], C, 'zZY');
  const n0 = Z.zahl(), nx = fein ? 1 : 28, ny = fein ? 1 : 16; for (const s of [1, -1]) Z.netz(nx, ny, (u, v) => [s * (u - .5) * B, .115 + v * (H - .17), s * .012], [0, 0, s], W);
  const f = Z.fertig(); for (let i = 0; i < f.uv.length / 2; i++) { const q = i - n0, je = (nx + 1) * (ny + 1); f.uv[i * 2] = q < 0 ? .5 : (q % je) % (nx + 1) / nx; f.uv[i * 2 + 1] = q < 0 ? .02 : SCHLOSSRAND + Math.floor((q % je) / (nx + 1)) / ny * (1 - SCHLOSSRAND - .004); }
  return f;
}
/** Bahnschwelle aus Beton: 1 breit und 1 hoch, 26 cm tief */
const schwelle = (fein: number): Flat => { const Z = zeichner(); Z.kiste([-.5, 0, -.13], [.5, 1, .13], rgb('#8d877c'), fein > 1 ? 'Y' : 'YzZxX'); return Z.fertig(); };

// ---------- Lampen ----------
const EISEN = rgb('#262b2a'), GLAS = rgb('#e6e1cf');
/** Laterne mit Glas, Dach und Knauf, Boden bei y, Höhe h */
function laterne(Z: Zeichner, x: number, y: number, z: number, h: number, r: number, n: number, fein: number) {
  Z.dreh([[r * .3, y - h * .05], [r * .62, y], [r * .62, y + h * .03]], n, EISEN, x, z); Z.dreh([[r * .58, y + h * .03], [r * .95, y + h * .6]], n, GLAS, x, z); Z.dreh([[r * 1.12, y + h * .58], [r * 1.14, y + h * .63], [r * .5, y + h * .84], [r * .16, y + h * .88], [r * .14, y + h * .94], [.005, y + h]], n, EISEN, x, z);
  if (!fein) for (let i = 0; i < n; i++) { const g = i / n * Math.PI * 2, u = Math.cos(g), v = Math.sin(g); Z.rohr([[x + u * r * .6, y + h * .03, z + v * r * .6], [x + u * r * .97, y + h * .6, z + v * r * .97]], .012, 3, EISEN); }
}
/** Schinkels Kandelaber: geriefter Schaft, vier Arme mit Laternen und eine in der Mitte, 5,2 m */
function schinkel(fein: number): Flat {
  const Z = zeichner(), n = [12, 8, 4][fein]; Z.dreh([[.34, 0], [.34, .12], [.26, .18], [.24, .5], [.15, .62], [.17, .72], [.1, .86], [.085, 2], [.07, 3.4], [.11, 3.48], [.06, 3.58], [.045, 4.3]], n, EISEN); laterne(Z, 0, 4.3, 0, .85, .24, n > 8 ? 8 : 6, fein);
  if (fein > 1) { for (const s of [-1, 1]) laterne(Z, s * .72, 3.75, 0, .72, .2, 4, 2); return Z.fertig(); }
  for (let i = 0; i < 4; i++) { const g = (i + .5) * Math.PI / 2, u = Math.cos(g), v = Math.sin(g); Z.rohr(kurve(fein ? 4 : 8, t => { const a = .72 * Math.sin(t * Math.PI / 2), y = 3.4 - .14 * Math.sin(t * Math.PI) + t * t * .34; return [u * a, y, v * a]; }), .024, fein ? 3 : 5, EISEN); laterne(Z, u * .72, 3.75, v * .72, .72, .2, 6, fein); } return Z.fertig();
}
/** Dresden, Augustusbrücke: heller Mast auf der Brüstung, zwei hängende Laternen unter einem Ring, 4,1 m */
function doppel(fein: number): Flat {
  const Z = zeichner(), n = [12, 8, 4][fein], M = rgb('#8f8a7c'); Z.dreh([[.26, 0], [.26, .14], [.17, .2], [.15, .55], [.1, .62], [.085, 3.1], [.1, 3.16], [.07, 3.24]], n, k => k < 5 ? EISEN : M); Z.dreh([[.07, 3.24], [.2, 3.5], [.22, 3.62], [.06, 3.72], [.05, 3.95], [.09, 4], [.005, 4.12]], n, EISEN);
  if (fein < 2) Z.rohr(kurve(fein ? 8 : 16, t => [Math.cos(t * Math.PI * 2) * .24, 3.66, Math.sin(t * Math.PI * 2) * .24]), .025, 4, EISEN);
  for (const s of [-1, 1]) { if (fein < 2) Z.rohr(kurve(fein ? 4 : 8, t => [s * (.1 + t * .42), 3.62 + Math.sin(t * Math.PI * .8) * .16, 0]), .022, fein ? 3 : 5, EISEN); Z.dreh([[.03, 3.7], [.09, 3.62], [.2, 3.42], [.21, 3.38]], n > 8 ? 10 : 6, EISEN, s * .52); Z.dreh([[.19, 3.38], [.17, 3.24], [.1, 3.14], [.005, 3.1]].reverse() as [number, number][], n > 8 ? 10 : 6, GLAS, s * .52); } return Z.fertig();
}
/** Prag, Karlsbrücke: Gaslaterne mit achteckigem Glas auf kurzem Mast über der Brüstung, 3,1 m */
function gas(fein: number): Flat { const Z = zeichner(), n = [12, 8, 4][fein]; Z.dreh([[.2, 0], [.2, .08], [.12, .14], [.13, .4], [.07, .5], [.05, .62], [.045, 1.7], [.085, 1.76], [.05, 1.84], [.05, 2.12]], n, EISEN); if (!fein) for (const s of [-1, 1]) Z.rohr([[0, 1.8, 0], [s * .28, 1.8, 0]], .014, 4, EISEN); laterne(Z, 0, 2.14, 0, .95, .26, n > 4 ? 8 : 4, fein); return Z.fertig(); }

// ---------- ganz weit weg ----------
/** Ein paar Pixel hoch: nur der Umriss */
const figurFern = (paar: boolean) => (): Flat => { const Z = zeichner(), c: V3 = [.8, .8, .8], f = (x: number, k: number) => Z.dreh([[.4 * k, 0], [.3 * k, 1.5], [.36 * k, 2.1], [.13, 2.32], [.12, 2.62], [.005, 2.7]], 4, c, x); if (paar) { f(-.5, .8); f(.45, .8); } else f(0, 1); return Z.fertig(); };
const lampeFern = (hoch: number, glas: [x: number, y: number, r: number, h: number][]) => (): Flat => { const Z = zeichner(); Z.dreh([[.15, 0], [.07, 1], [.06, hoch]], 3, EISEN); for (const [x, y, r, h] of glas) Z.dreh([[r * .5, y], [r, y + h * .6], [.005, y + h]], 4, k => k > 1 ? EISEN : GLAS, x); return Z.fertig(); };
/** Stahlgeländer ab 50 m: nur Handlauf und Fußleiste, von beiden Seiten zu sehen */
const stahlFern = (ton: string) => (): Flat => { const Z = zeichner(2, 1), C = rgb(ton); Z.kiste([-1, .92, -.03], [1, 1, .03], C, 'zZ'); Z.kiste([-1, .08, -.015], [1, .14, .015], C, 'zZ'); return Z.fertig(); };
const FERN: Partial<Record<string, () => Flat>> = { stahl: stahlFern('#3a4145'), stahl_hell: stahlFern('#8d978a'), gitter_tuerkis: stahlFern('#4a95ab'), figur: figurFern(false), gruppe: figurFern(true), lampe_schinkel: lampeFern(4.3, [[0, 4.3, .24, .85], [-.72, 3.75, .2, .72], [.72, 3.75, .2, .72]]), lampe_doppel: lampeFern(4.1, [[-.52, 3.1, .2, .6], [.52, 3.1, .2, .6]]), lampe_gas: lampeFern(2.14, [[0, 2.14, .26, .95]]) };
/** Umriss einer Form, null: von ihr gibt es keinen (Geländer) */
export const umrissVon = (n: string): (() => Flat) | null => FERN[n] ?? (n.startsWith('gruppe') ? FERN.gruppe : n in FORMEN ? null : FERN.figur) ?? null;

/** Bis zu diesem Abstand in Metern gilt die feine, die mittlere und die grobe Form, je Grafikstufe, dahinter der Umriss. Vom Geländer gibt es keinen, dort bleibt die grobe Form */
export const WEIT: Record<'figur' | 'lampe' | 'reihe', readonly (readonly [number, number, number])[]> = { figur: [[0, 0, 18], [0, 0, 60], [0, 38, 110], [26, 80, 170]], lampe: [[0, 0, 20], [0, 18, 60], [0, 45, 120], [26, 90, 180]], reihe: [[0, 0, 0], [0, 14, 50], [0, 40, 110], [20, 60, 170]] };
/** Grüner Parkstuhl aus Rundstahl mit Latten (Tuilerien, Luxembourg), Blick nach +z. tief: die Liege mit schräger Lehne */
function parkstuhl(fein: number, tief: boolean): Flat {
  const Z = zeichner(), C = rgb('#5b7a63'), D = rgb('#486250'), n = fein ? 3 : 5, s = tief ? .34 : .44, h = tief ? .84 : .86, B = .24, vz = .24, hz = -.2, lz = tief ? -.52 : -.34; if (fein > 1) { Z.kiste([-B, s - .02, hz], [B, s, vz], C, 'yYzZ'); Z.netz(1, 1, (u, v) => [(u - .5) * 2 * B, s + (h - s) * v, hz + (lz - hz) * v], [0, 0, 1], C); Z.netz(1, 1, (u, v) => [(.5 - u) * 2 * B, s + (h - s) * v, hz + (lz - hz) * v - .01], [0, 0, -1], C); return Z.fertig(); }
  for (const x of [-B, B]) { Z.rohr([[x, 0, vz + .03], [x, s, vz], [x, s, hz], [x, h, lz]], .014, n, D); Z.rohr([[x, 0, hz - .16], [x, s, hz + .04]], .014, n, D); /* Armlehne */ Z.rohr([[x, s, vz - .03], [x * 1.12, s + .2, vz - .05], [x * 1.12, s + .22, hz + (lz - hz) * .45]], .013, n, D); }
  const L = fein ? 4 : 8; for (let i = 0; i < L; i++) { const z = hz + (vz - hz) * (i + .5) / L, d = (vz - hz) / L * .38; Z.kiste([-B, s - .008, z - d], [B, s + .008, z + d], C, fein ? 'Yz' : 'yYzZ'); } const K = fein ? 3 : 6; for (let i = 0; i < K; i++) { const t = (i + 1) / (K + .2), y = s + (h - s) * t, z = hz + (lz - hz) * t, d = (h - s) / K * .34; Z.kiste([-B, y - d, z - .008], [B, y + d, z + .008], C, 'zZ'); }
  return Z.fertig();
}
export const FORMEN: Record<string, (fein: number) => Flat> = { travertin, parkstuhl: f => parkstuhl(f, false), parkliege: f => parkstuhl(f, true), guss, stahl, stahl_hell: f => stahl(f, '#8d978a'), tower, gitter_tuerkis: f => stahl(f, '#4a95ab'), schloesser, schwelle, lampe_schinkel: schinkel, lampe_doppel: doppel, lampe_gas: gas };
