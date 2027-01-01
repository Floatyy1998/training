// Prüft src/welt/worldschirm.ts: Weg fällt nur, was wirklich ganz hinter Wänden liegt
import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { baueFern, packeFern, plan, sammler, zufall, type Haus } from '../../src/welt/worldkitbau.ts';
import { entpackeEcke } from '../../src/welt/worldpack.ts';
import { Schirm } from '../../src/welt/worldschirm.ts';

test('Wand verdeckt, was tiefer steht; Lücke, höheres Dach und Näheres bleiben sichtbar', () => {
  const s = new Schirm(), k = {}; s.dazu(k, Float32Array.of(-80, 20, 80, 20, 10)); s.rechne(0, 1.6, 0);
  assert.equal(s.verdeckt([-40, 0, 150, 40, 9, 190]), true); assert.equal(s.verdeckt([-40, 0, 150, 40, 80, 190]), false, 'Turm'); assert.equal(s.verdeckt([-40, 0, -190, 40, 9, -150]), false, 'im Rücken'); assert.equal(s.verdeckt([-40, 0, 30, 40, 5, 50]), false, 'zu nah'); assert.equal(s.verdeckt([-900, 0, 150, 40, 9, 190]), false, 'ragt seitlich hervor');
  s.weg(k); s.dazu(k, Float32Array.of(-80, 20, -2, 20, 10, 2, 20, 80, 20, 10)); s.rechne(0, 1.6, 0); assert.equal(s.verdeckt([-40, 0, 150, 40, 9, 190]), false, 'Lücke'); s.rechne(0, 30, 0); assert.equal(s.verdeckt([20, 0, 150, 40, 9, 190]), false, 'Drohne');
});
for (const k of ['amsterdam', 'japan_haus', 'venedig', 'paris']) test(`Häuserzeile ${k}: kein Strahl erreicht ein ausgeblendetes Haus`, () => {
  const p = plan(JSON.parse(readFileSync(new URL('../../public/models/bau/' + k + '.json', import.meta.url), 'utf8'))), r = zufall(11), o = sammler(p, [], 'fern'), l: Haus[] = []; for (let z = 0; z < 2; z++) { let x = 850; while (x < 1150) { const w = 6 + r() * 9, d = 9 + r() * 4, s = z ? 1 : -1, y0 = 1000 + s * (7 + r()), y1 = y0 + s * d; l.push({ ring: s > 0 ? [x, y1, x + w, y1, x + w, y0, x, y0] : [x, y0, x + w, y0, x + w, y1, x, y1], y: 0, h: 6 + r() * 9, saat: Math.floor(r() * 1e6), stufe: 1 }); x += w + (r() < .15 ? 4 : 0); } }
  o.stueck = 1e9; for (const h of l) baueFern(p, h, o); const g = packeFern(o).g!, W = g.netze.filter(n => n.art === 'wand'), s = new Schirm(); assert.ok(g.schirm!.length > 200); s.dazu(g, g.schirm!); const auge = [1003, 1.6, 1000.5]; s.rechne(auge[0], auge[1], auge[2]);
  const D: number[][][] = []; for (const n of W) for (let t = n.ab; t < n.ab + n.n; t += 3) D.push([0, 1, 2].map(c => entpackeEcke(g, g.idx[t + c]).pos));
  let zu = 0, durch = 0, strahlen = 0; for (let i = 0; i < 250; i++) { const a = r() * 6.283, d = 140 + r() * 700, x = 1000 + Math.cos(a) * d, z = 1000 + Math.sin(a) * d, b = [x - 12, 0, z - 12, x + 12, 5 + r() * 22, z + 12]; if (!s.verdeckt(b)) continue; zu++;
    for (let q = 0; q < 12; q++) { strahlen++; const dir = [b[0] + r() * 24 - auge[0], b[1] + (q < 4 ? 1 : r()) * (b[4] - b[1]) - auge[1], b[2] + r() * 24 - auge[2]]; if (!D.some(([A, B, C]) => { const e = B.map((v, m) => v - A[m]), f = C.map((v, m) => v - A[m]), h = [dir[1] * f[2] - dir[2] * f[1], dir[2] * f[0] - dir[0] * f[2], dir[0] * f[1] - dir[1] * f[0]], det = e[0] * h[0] + e[1] * h[1] + e[2] * h[2]; if (Math.abs(det) < 1e-9) return false; const w = auge.map((v, m) => v - A[m]), u = (w[0] * h[0] + w[1] * h[1] + w[2] * h[2]) / det; if (u < 0 || u > 1) return false; const c = [w[1] * e[2] - w[2] * e[1], w[2] * e[0] - w[0] * e[2], w[0] * e[1] - w[1] * e[0]], v = (dir[0] * c[0] + dir[1] * c[1] + dir[2] * c[2]) / det, t = (f[0] * c[0] + f[1] * c[1] + f[2] * c[2]) / det; return v >= 0 && u + v <= 1 && t > 0 && t < 1; })) durch++; } }
  assert.ok(zu > 60, `nur ${zu} von 250 Kästen verdeckt`); assert.ok(durch <= strahlen * .002, `${durch} von ${strahlen} Strahlen kommen durch`);
});
