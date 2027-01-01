// Prüft das Haussystem (src/welt/worldkitbau.ts) mit jedem Bausatz: viele Zufallsgrundrisse, Höhen von 2,5 bis 60 m, frei stehend und in der Zeile.
// Kein Straßenhaus ohne Tür oder Fenster, kein leeres Geschoss, kein Teil ragt über seine Wand hinaus, kein Loch im Dach, keine ungültigen Zahlen.
// Zum Suchen: BAUSATZ=venedig,alpen nur diese; BERICHT=1 schreibt je Bausatz eine Zeile; HAUSBAU=<Datei> prüft einen anderen Stand des Haussystems
import assert from 'node:assert/strict';
import test from 'node:test';
import { readdirSync, readFileSync } from 'node:fs';
import type * as Bau from '../../src/welt/worldkitbau.ts';

const B = await import(process.env.HAUSBAU ?? '../../src/welt/worldkitbau.ts') as typeof Bau, ORT = new URL('../../public/models/bau/', import.meta.url), nur = process.env.BAUSATZ?.split(',');
const KITS = readdirSync(ORT).filter(f => f.endsWith('.json') && f !== 'index.json').map(f => f.slice(0, -5)).filter(k => !nur || nur.includes(k));
/** So hoch ist das Haus wirklich gebaut: zwischen zwei Geschosszahlen darf das System es bis zu 70 cm niedriger machen, nie höher und nie mehr */
const gebaut = (o: Bau.Bauwerk, h: number) => { const y = o.nachbarn[o.nachbarn.length - 1]?.h ?? h; assert.ok(y <= h + 1e-9 && y > h - .701, `Haus ${y} m statt ${h} m`); return y; };
type Fall = { P: number[][]; partei: boolean[]; h: number; saat: number };
const JE = Number(process.env.JE ?? 2);
const HOEHEN = [2.5, 2.8, 3.2, 3.6, 4, 4.4, 4.8, 5.2, 5.6, 6, 6.4, 6.9, 7.4, 8, 8.7, 9.4, 10.2, 11, 12, 13.2, 14.5, 16, 18, 21, 25, 31, 40, 60];
/** Grundriss im Umlauf der Karte (außen links der Kante), Kante 0 zeigt zur Straße (nach -z), Kanten 1 und 3 sind in der Zeile Brandwände */
const faelle = (seed: number, jeHoehe: number): Fall[] => {
  const r = B.zufall(seed), aus: Fall[] = [];
  for (const h of HOEHEN) for (let q = 0; q < jeHoehe; q++) {
    const w = 4 + r() * 13, d = 6 + r() * 8, art = r(), s = (r() - .5) * 1.6; let P: number[][], partei: boolean[];
    if (art < .4) { P = [[0, 0], [0, d + s], [w, d], [w, 0]]; partei = [true, false, true, false]; }                                    // Haus in der Zeile
    else if (art < .75) { P = [[0, 0], [0, d], [w, d + s], [w + s * .3, 0]]; partei = [false, false, false, false]; }                     // frei stehend, leicht schief
    else if (art < .9) { P = [[0, 0], [0, d], [w * .55, d], [w * .55, d * .6], [w, d * .6], [w, 0]]; partei = P.map(() => false); }       // Winkel
    else { P = [[1.5, 0], [0, 1.6], [0, d], [w * .5, d + 1.2], [w, d], [w, 0]]; partei = P.map(() => false); }                            // Ecke abgeschrägt, Rückseite geknickt
    P = P.map(([x, z]) => [x, z]); if (flaeche(P) > 0) { P.reverse(); partei.reverse(); partei.push(partei.shift()!); }
    const i = P.findIndex((a, k) => { const b = P[(k + 1) % P.length]; return Math.abs(a[1]) < 1e-9 && Math.abs(b[1]) < 1e-9; }); P = [...P.slice(i), ...P.slice(0, i)]; partei = [...partei.slice(i), ...partei.slice(0, i)];
    aus.push({ P, partei, h, saat: Math.floor(r() * 1e6) });
  }
  return aus;
};
const flaeche = (p: number[][]) => p.reduce((a, q, i) => { const n = p[(i + 1) % p.length]; return a + q[0] * n[1] - n[0] * q[1]; }, 0) / 2;
const innen = (x: number, z: number, p: number[][]) => { let d = false; p.forEach((a, i) => { const b = p[(i + 1) % p.length]; if (a[1] > z !== b[1] > z && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) d = !d; }); return d; };
/** Trifft der Strahl eines der Dreiecke? (mit einem Hauch Toleranz, damit Strahlen durch gemeinsame Kanten nicht als Loch zählen) */
const trifft = (n: { pos: number[]; idx: number[] }[], o: number[], v: number[]) => {
  for (const { pos, idx } of n) for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3, e1x = pos[b] - pos[a], e1y = pos[b + 1] - pos[a + 1], e1z = pos[b + 2] - pos[a + 2], e2x = pos[c] - pos[a], e2y = pos[c + 1] - pos[a + 1], e2z = pos[c + 2] - pos[a + 2];
    const px = v[1] * e2z - v[2] * e2y, py = v[2] * e2x - v[0] * e2z, pz = v[0] * e2y - v[1] * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-10) continue;
    const tx = o[0] - pos[a], ty = o[1] - pos[a + 1], tz = o[2] - pos[a + 2], u = (tx * px + ty * py + tz * pz) / det; if (u < -.004 || u > 1.004) continue;
    const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, w = (v[0] * qx + v[1] * qy + v[2] * qz) / det; if (w < -.004 || u + w > 1.004) continue;
    if ((e2x * qx + e2y * qy + e2z * qz) / det > 1e-6) return true;
  }
  return false;
};
export type Zahlen = { haeuser: number; ohneTuer: number; ohneAlles: number; leeresGeschoss: number; ueber: number; loch: number; nan: number; bsp: string[] };
const OEFFNUNG = new Set(['eg', 'og', 'dg', 'erker', 'arkade']), BAND = new Set(['sockel', 'band', 'sims', 'lauf', 'kragband']);
function pruefe(kit: string, jeHoehe: number, seed = 5): Zahlen {
  const p = B.plan(JSON.parse(readFileSync(new URL(kit + '.json', ORT), 'utf8'))), T = p.T, R = p.R, z: Zahlen = { haeuser: 0, ohneTuer: 0, ohneAlles: 0, leeresGeschoss: 0, ueber: 0, loch: 0, nan: 0, bsp: [] }, rs = B.zufall(seed + 1);
  const tuerB = Math.min(...T.filter(t => t.rolle === 'eg' && t.art === 'tuer').map(t => t.kasten[3] - t.kasten[0])), hatOg = T.some(t => t.rolle === 'og'), sag = (f: Fall, s: string) => { if (z.bsp.length < 6) z.bsp.push(`${s}: ${f.partei[1] ? 'Zeile' : 'frei'} ${f.P.length} Ecken, h ${f.h}, Saat ${f.saat}`); };
  for (const f of faelle(seed, jeHoehe)) {
    const o = B.sammler(p), [a, b] = f.P, len = Math.hypot(b[0] - a[0], b[1] - a[1]), H = { ring: f.P.flat(), y: 0, h: f.h, saat: f.saat, stufe: 0 as const, vorn: [(a[0] + b[0]) / 2, -6] as [number, number] };
    B.haus1(p, f.P, f.partei, [], H, f.h, B.zufall(f.saat), o, true); z.haeuser++;
    let tuer = 0; const yL: number[][] = []; let ueber = ''; f.h = gebaut(o, f.h);
    o.teile.forEach((l, ti) => { const t = T[ti]; for (let k = 0; k < l.length; k += 25) {
      const x = l[k + 12], y = l[k + 13], zz = l[k + 14], sx = Math.hypot(l[k], l[k + 1], l[k + 2]), sy = Math.hypot(l[k + 4], l[k + 5], l[k + 6]);
      if (Math.abs(zz) < 2.6 + (R.arkade?.tiefe ?? 0) && l[k + 10] < -.5 && OEFFNUNG.has(t.rolle)) { yL.push([y + t.kasten[1] * sy, y + t.kasten[4] * sy]); if (['tuer', 'laden', 'tor'].includes(t.art ?? '') || t.tuer) tuer++; }
      // Teile auf der Straßenwand: bleiben sie zwischen den Hausecken? An der freien Ecke darf ein Band um seine eigene Tiefe um die Ecke laufen, an der Grenze zum Nachbarn nicht
      if (OEFFNUNG.has(t.rolle) || BAND.has(t.rolle)) { const dx = l[k] / sx, dz = l[k + 2] / sx, u = (x - a[0]) * (b[0] - a[0]) / len + (zz - a[1]) * (b[1] - a[1]) / len; if (Math.abs(dx * (b[0] - a[0]) / len - 1) < .01 && Math.abs(dz) < .05 && Math.abs(zz) < 2.6) {
        const u0 = u + t.kasten[0] * sx, u1 = u + t.kasten[3] * sx, band = BAND.has(t.rolle), vk = Math.max(0, R.vorkrag?.tiefe ?? 0) * (R.vorkrag?.max ?? 2), eigen = Math.max(0, -t.kasten[0], t.kasten[3] - (t.breite ?? 1e9)) * sx, frei = band ? Math.max(.06, t.kasten[5]) + vk + .03 + eigen : .06, tol = f.partei[1] ? .06 + (band ? eigen : 0) : frei;
        if (u0 < -tol || u1 > len + tol) ueber ||= `${t.name} ragt ${Math.max(-u0, u1 - len).toFixed(2)} m über die Wand`; if (!band && y + t.kasten[4] * sy > f.h + .06 + (t.rolle === 'arkade' ? .4 : 0)) { // Fenster im Giebel: beide oberen Ecken liegen unter der Dachschräge
          const [q2, q3] = [f.P[2], f.P[3]], hinten = f.P.length === 4 ? Math.hypot(q3[0] - q2[0], q3[1] - q2[1]) : len, vk0 = vk + .05, giebel = Math.min(7, (len + hinten) / 4 * Math.tan(R.dach.neigung * Math.PI / 180)), frei0 = giebel * Math.min(u0 + vk0, len - u1 + vk0) / (len / 2);
          if (y + t.kasten[1] * sy < f.h - .02 || y + t.kasten[4] * sy - f.h > frei0) ueber ||= `${t.name} höher als die Wand`; } } }
    } });
    { const F = o.flach; for (let k = 0; k + 3 < F.pos.length / 3; k += 4) { const y0 = F.pos[k * 3 + 1], y1 = F.pos[(k + 2) * 3 + 1]; if (y0 > 30 && y1 - y0 > .45 && F.norm[k * 3 + 2] < -.5 && Math.abs(F.pos[k * 3 + 2]) < 2.6) yL.push([y0, y1]); } }   // ab 34 m Höhe gibt es Fenster nur in der flachen Fassung
    if (ueber) { z.ueber++; sag(f, ueber); }
    if (!yL.length) { z.ohneAlles++; sag(f, 'ohne jede Öffnung'); }
    else if (len >= 3.5 && hatOg) { // senkrechte Lücke zwischen den Öffnungen: länger als ein Geschoss heißt, eines ist leer geblieben
      yL.sort((q, w) => q[0] - w[0]); let bis = 0, luecke = 0; for (const [y0, y1] of [...yL, [f.h, f.h]]) { luecke = Math.max(luecke, y0 - bis); bis = Math.max(bis, y1); } if (luecke > R.geschoss + .75) { z.leeresGeschoss++; sag(f, `leeres Geschoss (${luecke.toFixed(1)} m ohne Öffnung)`); } }
    if (!tuer && len >= tuerB * .66 + .4) { z.ohneTuer++; if (yL.length) sag(f, `ohne Tür (Front ${len.toFixed(2)} m, schmalste Tür ${tuerB.toFixed(2)} m)`); }
    const netze = [o.wandNah, o.wandFern, o.flach, ...o.daecher.flatMap(d => [d.immer, d.nah, d.fern]), ...o.waende.flatMap(w => [w.nah, w.fern])]; if (netze.some(n => [n.pos, n.norm, n.uv, n.col, n.aux].some(l => l.some(v => !Number.isFinite(v))) || n.idx.some(i => !(i >= 0 && i < n.pos.length / 3))) || o.teile.some(l => l.some(v => !Number.isFinite(v)))) { z.nan++; sag(f, 'ungültige Zahl'); }
    // Vom obersten Geschoss aus in alle Richtungen schräg nach oben schauen: überall muss Wand oder Dach sein
    const PW = B.eckschnitt(R, f.P, f.partei, H)?.P ?? f.P; const huelle = [o.wandFern, ...o.daecher.map(d => d.immer), ...o.waende.map(w => w.fern)], xs = PW.map(q => q[0]), zs = PW.map(q => q[1]); const mans = R.dach.form === 'mansarde' || !!R.dach.formen?.some(x => x[0] === 'mansarde'), rand = Math.max(mans ? 1.5 : .35, .35 - (R.vorkrag?.tiefe ?? 0) * (R.vorkrag?.max ?? 2), R.arkade && f.h < (R.erdgeschoss ?? R.geschoss) * 1.6 ? R.arkade.tiefe + .35 : 0); let offen = 0, wo = '';   // unter der Mansarde steht die Außenwand innen schräg: Abstand halten
    for (let q = 0, n = 0; q < 200 && n < 26; q++) { const x = Math.min(...xs) + rs() * (Math.max(...xs) - Math.min(...xs)), y = f.h - .25 * Math.min(2, f.h) + rs() * .3, zz = Math.min(...zs) + rs() * (Math.max(...zs) - Math.min(...zs)); if (!innen(x, zz, PW) || PW.some((u, i) => { const v = PW[(i + 1) % PW.length], ex = v[0] - u[0], ez = v[1] - u[1], l = Math.hypot(ex, ez); return Math.abs((x - u[0]) * ez - (zz - u[1]) * ex) / l < rand; })) continue; n++; const w = rs() * 6.283, e = .03 + rs() * 1.5; if (!trifft(huelle, [x, y, zz], [Math.cos(w) * Math.cos(e), Math.sin(e), Math.sin(w) * Math.cos(e)])) { offen++; wo = `von ${[x, y, zz].map(v => v.toFixed(2))} nach ${[Math.cos(w) * Math.cos(e), Math.sin(e), Math.sin(w) * Math.cos(e)].map(v => v.toFixed(3))}, Umriss ${PW.map(q => q.map(v => v.toFixed(1))).join(' ')}`; } }
    if (offen) { z.loch++; sag(f, `Loch im Dach (${offen} von 26 Blicken, ${wo})`); }
  }
  return z;
}
/** Grundrisse, wie sie in der Karte vorkommen: Rechteck, L, U, T, Z, Kreuz, spitze Ecke, geknickte Wände, mit und ohne Innenhof; gedreht und leicht schief */
const risse = (r: () => number): { P: number[][]; hof?: number[][] } => {
  const w = 6 + r() * 26, d = 6 + r() * 18, j = () => (r() - .5) * 1.4, art = Math.floor(r() * 9); let hof: number[][] | undefined;
  let P = [[[0, 0], [w, j()], [w + j(), d], [j(), d + j()]], [[0, 0], [w, j()], [w, d * .5], [w * .55, d * .5 + j()], [w * .55, d], [0, d]], [[0, 0], [w * .5, j()], [w, 0], [w + j(), d * .6], [w, d], [w * .4, d + j()], [0, d]], [[0, 0], [w, 0], [w, d], [w * .7, d], [w * .7, d * .4], [w * .3, d * .4], [w * .3, d], [0, d + j()]],
    [[0, 0], [w, 0], [w, d * .4], [w * .65, d * .4 + j() * .4], [w * .65, d], [w * .35, d], [w * .35, d * .4], [0, d * .4]], [[0, 0], [w * .6, 0], [w * .6, d * .45], [w, d * .45], [w, d], [w * .4, d + j() * .5], [w * .4, d * .55], [0, d * .55]], [[0, 0], [w, 0], [w * (.2 + r() * .5), d]], [[0, 0], [w, d * .28], [w * .96, d * .5], [0, d]],
    [[0, 0], [w + 10, 0], [w + 10, d + 10], [0, d + 10]]][art]; if (art === 8) hof = [[5, 5], [w + 5, 5], [w + 5, d + 5], [5, d + 5]].map(([x, z]) => [x + j() * .6, z + j() * .6]);
  const phi = r() * 6.28, c = Math.cos(phi), s = Math.sin(phi), dreh = ([x, z]: number[]) => [x * c - z * s, x * s + z * c]; return { P: P.map(dreh), hof: hof?.map(dreh) };
};
const abstand = (x: number, z: number, p: number[][]) => innen(x, z, p) ? 0 : Math.min(...p.map((a, i) => { const b = p[(i + 1) % p.length], ex = b[0] - a[0], ez = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * ex + (z - a[1]) * ez) / (ex * ex + ez * ez || 1))); return Math.hypot(x - a[0] - ex * t, z - a[1] - ez * t); }));
/** Das Dach bleibt über dem Haus: kein Punkt weiter draußen als der Überstand samt Gehrung an der Ecke, und kein geneigtes Dach endet oben als große Platte */
function dachUeberstand(kit: string, zahl: number): string[] {
  const p = B.plan(JSON.parse(readFileSync(new URL(kit + '.json', ORT), 'utf8'))); for (const t of p.T) t.korb = 0; /* Balkone gehören nicht zum Dach, sie liegen nur im selben Netz: eigener Test */ const D = p.R.dach, r = B.zufall(29), aus: string[] = [], vk = Math.max(0, p.R.vorkrag?.tiefe ?? 0) * (p.R.vorkrag?.max ?? 2), grenze = (Math.max(D.ueberstand, D.ortgang ?? 0) + vk) * 1.75 + .35;
  for (let q = 0; q < zahl; q++) { const { P, hof } = risse(r), h = 3 + r() * 14, o = B.sammler(p), saat = Math.floor(r() * 1e6); B.baue(p, { ring: P.flat(), loecher: hof ? [hof.flat()] : undefined, y: 0, h, saat, stufe: 0, vorn: [P[0][0] - 5, P[0][1] - 5] }, o); let weit = 0, platte = 0;
    for (const N of o.daecher.flatMap(d => [d.immer, d.nah, d.fern])) { for (let k = 0; k < N.pos.length; k += 3) if (N.pos[k + 1] > h * .5) weit = Math.max(weit, abstand(N.pos[k], N.pos[k + 2], P)); }   // darunter: Vordächer und Freitreppen für die Ferne
    for (const N of o.daecher.map(d => d.immer)) for (let t = 0; t < N.idx.length; t += 3) { const [a, b, c] = [0, 1, 2].map(m => N.idx[t + m] * 3); if (N.norm[a + 1] > .9995 && N.aux[N.idx[t] * 4] === 0) platte += Math.abs((N.pos[b] - N.pos[a]) * (N.pos[c + 2] - N.pos[a + 2]) - (N.pos[b + 2] - N.pos[a + 2]) * (N.pos[c] - N.pos[a])) / 2; }
    if (weit > grenze) aus.push(`Dach ragt ${weit.toFixed(1)} m hinaus (erlaubt ${grenze.toFixed(1)}), ${P.length} Ecken${hof ? ' mit Hof' : ''}, Saat ${saat}`);
    if (!hof && D.neigung > 12 && !D.formen?.some(f => f[0] === 'flach') && D.form !== 'flach' && !p.R.staffel && Math.abs(flaeche(P)) < 260 && platte > 6) aus.push(`flache Platte von ${platte.toFixed(0)} m² auf dem geneigten Dach, ${P.length} Ecken, Saat ${saat}`); }
  return aus;
}
/** Balkone in der fernen Fassung: Sie ändern sonst nichts am Haus und stehen nie weiter vor als die echten Teile desselben Hauses */
function ferneBalkone(kit: string, zahl: number): string[] {
  const lies = () => B.plan(JSON.parse(readFileSync(new URL(kit + '.json', ORT), 'utf8'))), p = lies(), ohne = lies(), r = B.zufall(29), aus: string[] = []; if (!p.T.some(t => t.korb)) return aus; for (const t of ohne.T) t.korb = 0;
  for (let q = 0; q < zahl; q++) { const { P, hof } = risse(r), h = 3 + r() * 14, saat = Math.floor(r() * 1e6), [o, l] = [p, ohne].map(x => { const o = B.sammler(x); B.baue(x, { ring: P.flat(), loecher: hof ? [hof.flat()] : undefined, y: 0, h, saat, stufe: 0, vorn: [P[0][0] - 5, P[0][1] - 5] }, o); return o; });
    o.daecher.forEach((d, m) => { if (String(d.immer.pos) !== String(l.daecher[m].immer.pos) || String(d.nah.pos) !== String(l.daecher[m].nah.pos)) aus.push(`Dach anders als ohne Balkone, Saat ${saat}`); }); if (String(o.wandFern.pos) !== String(l.wandFern.pos)) aus.push(`Wand anders als ohne Balkone, Saat ${saat}`);
    // jeder Punkt, der nur mit Balkonen da ist, liegt im Kasten eines echten Balkons desselben Hauses
    const art = (n: Bau.Netz, k: number) => [0, 1, 2].map(j => n.pos[k + j].toFixed(3)).join(), da = new Set<string>(), neu = new Map<string, number[]>(); for (const n of [l.flach, ...l.daecher.map(d => d.fern)]) for (let k = 0; k < n.pos.length; k += 3) da.add(art(n, k)); for (const n of [o.flach, ...o.daecher.map(d => d.fern)]) for (let k = 0; k < n.pos.length; k += 3) { const s = art(n, k); if (!da.has(s)) neu.set(s, [n.pos[k], n.pos[k + 1], n.pos[k + 2]]); }
    const echt = o.teile.flatMap((s, ti) => p.T[ti].korb ? Array.from({ length: s.length / 25 }, (_, i) => ({ s: s.slice(i * 25, i * 25 + 25), k: p.T[ti].kasten })) : []); let weit = 0;
    for (const [x, y, z] of neu.values()) { let nah = 9; for (const { s, k } of echt) { const u = x - s[12], v = z - s[14], sx = Math.hypot(s[0], s[2]), lx = (u * s[0] + v * s[2]) / sx / sx, lz = u * s[8] + v * s[10], ly = (y - s[13]) / s[5], g = Math.abs(s[24]) / 100 * Math.max(0, lz); nah = Math.min(nah, Math.max((k[0] - lx) * sx - g, (lx - k[3]) * sx - g, (k[1] - ly) * s[5], (ly - k[4]) * s[5], lz - k[5], 0)); if (nah === 0) break; } weit = Math.max(weit, nah); }
    if (weit > .1) aus.push(`ferner Balkon steht ${weit.toFixed(2)} m neben dem echten, Saat ${saat}`); }
  return aus;
}
for (const k of KITS) test(`Bausatz ${k}: ferne Balkone stehen nicht weiter vor als echte`, () => { const l = ferneBalkone(k, 12 * JE); assert.equal(l.length, 0, l.length + ' Fälle: ' + l.slice(0, 4).join('; ')); });
for (const k of KITS) test(`Bausatz ${k}: Dach bleibt über dem Haus`, () => { const l = dachUeberstand(k, 12 * JE); assert.equal(l.length, 0, l.length + ' Häuser: ' + l.slice(0, 4).join('; ')); });

/** Regeln, die der Blick auf die Straße verlangt: ein Haus hat einen Stil, nichts steckt ineinander, keine kahlen Streifen, nirgends sieht man durch die Wand */
function strasse(kit: string, zahl: number): string[] {
  const p = B.plan(JSON.parse(readFileSync(new URL(kit + '.json', ORT), 'utf8'))), T = p.T, R = p.R, r = B.zufall(77), aus: string[] = [], laeden = T.filter(t => t.rolle === 'eg' && t.art === 'laden' && !t.neutral).length, rand = R.rand ?? .45;
  for (let q = 0; q < zahl; q++) {
    const w = 7 + r() * 26, d = 7 + r() * 9, h = 3 + r() * 15, winkel = r() < .4, saat = Math.floor(r() * 1e6), o = B.sammler(p), P = winkel ? [[0, 0], [0, d + 7], [w * .45, d + 7], [w * .45, d], [w, d], [w, 0]] : [[0, 0], [0, d], [w, d], [w, 0]], sag = (s: string) => aus.push(`${s}: ${winkel ? 'Winkel' : 'Rechteck'} ${w.toFixed(1)} x ${d.toFixed(1)}, h ${h.toFixed(1)}, Saat ${saat}`);
    if (flaeche(P) > 0) P.reverse(); const st = B.haus1(p, P, P.map(() => false), [], { ring: P.flat(), y: 0, h, saat, stufe: 0, vorn: [w / 2, -7] }, h, B.zufall(saat), o, true);
    // Ein Haus: höchstens zwei Wandarten (Obergeschosse, Erdgeschoss), jede Wandfarbe ist eine der beiden Hausfarben, nur heller oder dunkler
    const netze = [o.wandFern, ...o.waende.map(x => x.fern)], arten = netze.map((n, m) => n.idx.length ? m : -1).filter(m => m >= 0); if (arten.some(m => m !== st.mat && m !== st.matE)) sag('fremde Wandart am selben Haus');
    const passtZu = (c: number[], f: number[]) => { const k = (c[0] + c[1] + c[2]) / (f[0] + f[1] + f[2] || 1); return c.every((v, i) => Math.abs(v - f[i] * k) < .012); }; for (const n of netze) for (let k = 0; k < n.col.length; k += 12) { if (n.norm[k + 1] < -.5) continue; /* Untersicht der Vorkragung ist aus Holz */ const c = n.col.slice(k, k + 3); if (!passtZu(c, st.wand) && !passtZu(c, st.wandE)) { sag('fremde Wandfarbe am selben Haus'); break; } }
    const A = p.arten[st.mat], ng = Math.max(1, Math.round((h - (R.erdgeschoss ?? R.geschoss)) / R.geschoss) + 1); if (A.bis !== undefined && ng > A.bis + 1 && p.arten.some(x => x.nur !== 'eg' && (x.bis ?? 99) >= ng && !x.familien)) sag(`Wandart ${A.name} mit ${ng} Geschossen, erlaubt ${A.bis}`);
    // Teile an der Straßenwand als Kästen: x, y, Tiefe
    const K: { t: Bau.Teil; b: number[] }[] = []; o.teile.forEach((l, ti) => { const t = T[ti]; for (let k = 0; k < l.length; k += 25) if (Math.abs(l[k + 14]) < 2.6 && l[k + 10] < -.99) { const s = Math.abs(l[k]), hh = Math.hypot(l[k + 4], l[k + 5], l[k + 6]), x = l[k + 12], y = l[k + 13]; K.push({ t, b: [x - t.kasten[3] * s, y + t.kasten[1] * hh, x - t.kasten[0] * s, y + t.kasten[4] * hh] }); } });
    const tief = (t: Bau.Teil) => t.kasten[5] > .45, deckt = (a: number[], b: number[], m: number) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > m && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > m;
    const laeufe = K.filter(x => x.t.rolle === 'lauf' && tief(x.t)); for (const l of laeufe) for (const x of K) { if (x.t === l.t || x.t.mit || l.t.mit || ((l.t.ende ?? []) as string[]).includes(x.t.name) || !(x.t.rolle === 'lauf' ? tief(x.t) : x.t.rolle === 'eg' ? tief(x.t) : x.t.rolle === 'anbau')) continue; if (deckt(l.b, x.b, x.t.rolle === 'lauf' ? .42 : .2)) { sag(`${l.t.name} steckt in ${x.t.name}`); break; } }
    // Satellitenschüsseln gehören nicht an die Straßenfront, Schilder nicht an Häuser ohne Laden (außer der Bausatz verlangt es ausdrücklich)
    const amHaus = K.filter(x => x.t.rolle === 'eg'), hatLaden = T.some(t => t.rolle === 'eg' && t.art === 'laden'); for (const x of K) if (x.t.rolle === 'anbau') { const roh = p.info.teile.find(t => t.name === x.t.name)!; if (x.t.name.includes('schuessel') && roh.platz !== 'mitte' && !roh.vorn && roh.vorn !== 0) { sag(`${x.t.name} an der Straßenfront`); break; }
      if (hatLaden && !R.arkade && /schild|ausleger|_nase|tafel/.test(x.t.name) && roh.beiLaden !== 0 && !amHaus.some(q => q.t.art === 'laden')) { sag(`${x.t.name} ohne Laden`); break; } }
    // Pfetten und Zierbretter vor der Giebelwand hängen unter dem Dachüberstand, nie frei in der Luft
    if (R.dach.form !== 'flach') for (const x of K) if (x.t.rolle === 'krone' && x.t.nur === 'giebel' && !x.t.reihen && x.t.kasten[2] > -.05 && x.t.kasten[5] > .25) { let z0 = 0; for (const n of o.daecher) for (let k = 2; k < n.immer.pos.length; k += 3) z0 = Math.min(z0, n.immer.pos[k]); if (-z0 < Math.min(x.t.kasten[5], R.dach.ortgang ?? .15) - .06) { sag(`${x.t.name} ohne Dach darüber (Überstand ${(-z0).toFixed(2)} m)`); break; } }
    const eg = K.filter(x => x.t.rolle === 'eg').sort((a, b) => a.b[0] - b.b[0]); if (laeden > 2) for (let i = 1; i < eg.length; i++) if (eg[i].t === eg[i - 1].t && eg[i].t.art === 'laden' && !eg[i].t.neutral) sag(`zweimal ${eg[i].t.name} nebeneinander`);
    // Kahler Streifen: so breit wie ein Feld samt Rändern darf eine Lücke zwischen Öffnungen sein, mehr nicht
    if (!R.arkade) { const oe = K.filter(x => ['eg', 'og', 'dg', 'erker'].includes(x.t.rolle)).sort((a, b) => a.b[0] - b.b[0]); let x = 0, luecke = 0; for (const { b } of [...oe, { b: [w, 0, w, 0] }]) { luecke = Math.max(luecke, b[0] - x); x = Math.max(x, b[2]); } if (luecke > Math.max(3.2, R.feld[1] * 1.12 + rand * 2)) sag(`kahler Streifen von ${luecke.toFixed(1)} m`); }
    // Durchblick: jeder Strahl von der Straße ins Haus trifft die nahe Wand samt Rückwänden, auch an Hausecken und neben Ladenfronten
    const PB = B.eckschnitt(R, P, P.map(() => false), { ring: P.flat(), y: 0, h, saat, stufe: 0, vorn: [w / 2, -7] })?.P ?? P; const nahe = [o.wandNah, ...o.waende.map(x => x.nah)]; const hWand = R.dach.form === 'mansarde' || R.dach.formen?.some(f => f[0] === 'mansarde') ? h - R.geschoss * 1.3 : gebaut(o, h);   // darüber steht die Mansarde
    if (!R.arkade && !R.vorkrag && hWand > 2) for (let k = 0; k < 14; k++) { const zx = .5 + r() * (w - 1), ziel = [zx, .3 + r() * (hWand - .9), .9 + r() * 2], von = [zx + (r() - .5) * 11, ziel[1] + (r() - .5) * .3, -2.4 - r() * 3], v = ziel.map((a, i) => a - von[i]); if (!innen(ziel[0], ziel[2], PB)) continue; if (!trifft(nahe, von, v)) { sag(`Durchblick bei x ${zx.toFixed(1)}, Höhe ${ziel[1].toFixed(1)}`); break; } }
  }
  return aus;
}
for (const k of KITS) test(`Bausatz ${k}: Straßenseite`, () => { const l = strasse(k, 20 * JE); assert.equal(l.length, 0, l.length + ' Fälle: ' + l.slice(0, 5).join('; ')); });
/** Niedrige Häuser zwischen einem und drei Geschossen: über der obersten Öffnung der Straßenfront bleibt nie eine hohe kahle Fläche. Gemessen bis zur Oberkante der gebauten Wand */
function kahlOben(kit: string): string[] {
  const p = B.plan(JSON.parse(readFileSync(new URL(kit + '.json', ORT), 'utf8'))), T = p.T, r = B.zufall(41), aus: string[] = []; if (!T.some(t => t.rolle === 'og')) return [];   // Hofmauern
  for (let h = 3; h < 8.1; h += .3) for (let q = 0; q < JE; q++) { const w = 7 + r() * 11, saat = Math.floor(r() * 1e6), o = B.sammler(p), P = [[0, 0], [0, 10], [w, 10], [w, 0]]; B.haus1(p, P, P.map(() => false), [], { ring: P.flat(), y: 0, h, saat, stufe: 0, vorn: [w / 2, -7] }, h, B.zufall(saat), o, true);
    let wand = gebaut(o, h), oben = 0;
    o.teile.forEach((l, ti) => { const t = T[ti]; if (OEFFNUNG.has(t.rolle)) for (let k = 0; k < l.length; k += 25) if (l[k + 10] < -.9 && Math.abs(l[k + 14]) < 3) { const y = l[k + 13] + t.kasten[4] * Math.hypot(l[k + 4], l[k + 5], l[k + 6]); if (y < wand + .1) oben = Math.max(oben, y); } });
    o.teile.forEach((l, ti) => { if (T[ti].rolle === 'sims') for (let k = 0; k < l.length; k += 25) if (l[k + 10] < -.9 && Math.abs(l[k + 14]) < 1) wand = Math.min(wand, l[k + 13] + T[ti].kasten[1]); });   // Fries und Gesims sind keine kahle Wand
    if (wand - oben > Math.max(2.15, p.R.geschoss * .75)) aus.push(`${(wand - oben).toFixed(1)} m kahl über der obersten Öffnung: Front ${w.toFixed(1)} m, h ${h.toFixed(1)}, Saat ${saat}`); }
  return aus;
}
for (const k of KITS) test(`Bausatz ${k}: kein kahles Obergeschoss`, () => { const l = kahlOben(k); assert.equal(l.length, 0, l.length + ' Fälle: ' + l.slice(0, 5).join('; ')); });
/** Lange Zeile: auch die äußersten Häuser wenden ihre Schauseite (Ladenfront, Schild) der Straße zu, nicht der Stirnwand */
for (const k of KITS) test(`Bausatz ${k}: Zeile schaut zur Straße`, () => {
  const p = B.plan(JSON.parse(readFileSync(new URL(k + '.json', ORT), 'utf8'))), vorn = p.T.map(t => t.rolle === 'eg' && t.vorn! > 0); if (!p.R.haus || !vorn.some(Boolean)) return; let falsch = 0, gut = 0;
  for (let s = 0; s < 6 * JE; s++) { const o = B.sammler(p), d = 14 + s % 5 * 2; B.baue(p, { ring: [0, 0, 0, d, 120, d, 120, 0], y: 0, h: 5 + s % 4 * 2, saat: 900 + s, stufe: 0, vorn: [60, -7] }, o); o.teile.forEach((l, ti) => { if (vorn[ti]) for (let q = 0; q < l.length; q += 25) if (l[q + 10] < -.9) gut++; else falsch++; }); }
  assert.ok(!falsch, `${falsch} Schauseitenteile an falschen Wänden, ${gut} richtig`);
});
test('Wandart mit Geschossgrenze: höhere Häuser bekommen eine andere', () => {
  const info = JSON.parse(readFileSync(new URL('mitteleuropa.json', ORT), 'utf8')) as Bau.Info; info.regeln.wand = { ...info.regeln.wand, name: 'niedrig', bis: 2, familien: undefined }; info.regeln.waende = [{ ...info.regeln.wand, name: 'hoch', bis: undefined, gewicht: .05 }]; const p = B.plan(info), P = [[0, 0], [0, 10], [12, 10], [12, 0]]; if (flaeche(P) > 0) P.reverse(); let unten = 0;
  for (let s = 0; s < 40; s++) for (const h of [5.5, 17]) { const st = B.haus1(p, P, P.map(() => false), [], { ring: P.flat(), y: 0, h, saat: s, stufe: 0 }, h, B.zufall(s), B.sammler(p), true); if (h > 10) assert.equal(st.mat, 1); else if (st.mat === 0) unten++; } assert.ok(unten > 25);
});

const alle = new Map<string, Zahlen>();
for (const k of KITS) test(`Bausatz ${k}: Häuser von 2,5 bis 60 m`, () => {
  const z = pruefe(k, JE); alle.set(k, z); if (process.env.BERICHT) { console.log(`${k.padEnd(24)} ${z.haeuser} Häuser | ohne Tür ${z.ohneTuer} | ohne alles ${z.ohneAlles} | leeres Geschoss ${z.leeresGeschoss} | über die Wand ${z.ueber} | Loch ${z.loch} | ungültig ${z.nan}`); if (process.env.BERICHT === '2') console.log('    ' + z.bsp.join('\n    ')); }
  assert.equal(z.nan, 0, 'ungültige Zahlen: ' + z.bsp); assert.equal(z.ohneAlles + z.ohneTuer, 0, 'ohne Tür oder Fenster: ' + z.bsp); assert.equal(z.leeresGeschoss, 0, z.bsp.join('; ')); assert.equal(z.ueber, 0, z.bsp.join('; ')); assert.equal(z.loch, 0, z.bsp.join('; '));
});
