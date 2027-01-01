// Prüft die kleine Verpackung der Häuser (src/welt/worldpack.ts) und die Teilung in ferne und nahe Hälfte: Ecken bleiben auf 2 mm genau, an gemeinsamen Ecken klafft nichts,
// Fensterbilder, Farben und Richtungen kommen heil an, und die nahe Hälfte passt genau zu dem Haus, dessen ferne Hälfte schon steht
import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { baue, baueFern, baueNah, NAHFELD, packeFern, plan, sammler, zellenVon, zufall, type Bauwerk, type Haus, type Netz, type Plan } from '../../src/welt/worldkitbau.ts';
import { BILD, FELD_AB, entpackeBild, entpackeEcke, entpackeNah } from '../../src/welt/worldpack.ts';

const lies = (k: string) => plan(JSON.parse(readFileSync(new URL('../../public/models/bau/' + k + '.json', import.meta.url), 'utf8')));
/** Häuserzeilen an schiefen Straßen, weit weg vom Ursprung der Welt, mit gemeinsamen Ecken von Haus zu Haus */
const zeile = (n: number, x0: number, z0: number, phi: number, hoch: number, saat = 1): Haus[] => { const r = zufall(saat), c = Math.cos(phi), s = Math.sin(phi), l: Haus[] = []; let u = 0; for (let i = 0; i < n; i++) { const w = 6 + r() * 14, P = [[u, 0], [u + w, 0], [u + w, 12], [u, 12]].map(([a, b]) => [x0 + a * c - b * s, z0 + a * s + b * c]); l.push({ ring: P.flat(), y: 83.4 + Math.sin(i) * 2, h: 4 + r() * hoch, saat: i * 31 + saat, stufe: ([0, 1, 2, 2] as const)[i % 4], vorn: [x0 + (u + w / 2) * c + 9 * s, z0 + (u + w / 2) * s - 9 * c] }); u += w; } return l; };
const KITS = ['venedig', 'machiya', 'gruenderzeit', 'paris', 'alpen', 'hochhaus'].filter(k => { try { lies(k); return true; } catch { return false; } });
const feste = (o: Bauwerk): [string, number, Netz][] => [...[o.wandFern, ...o.waende.map(w => w.fern)].map((n, m) => ['wand', m, n] as [string, number, Netz]), ...o.daecher.flatMap((d, m) => [['dach', m, d.immer], ['zutat', m, d.fern]] as [string, number, Netz][])];
const fern = (p: Plan, l: Haus[]) => { const o = sammler(p, [], 'fern'); for (const h of l) baue(p, h, o); return { o, b: packeFern(o, false).g! }; };

for (const k of KITS) test(`Verpackung ${k}: Ecken, Bilder und Farben kommen genau an`, () => {
  const p = lies(k), { o, b } = fern(p, zeile(24, 1873.37, -2911.81, .73, k === 'hochhaus' ? 160 : 22)); let e = 0, weit = 0, zahl = 0;
  for (const [art, m, n] of feste(o)) {
    if (!n.idx.length) continue; const s = b.netze.find(q => q.art === art && q.m === m)!; assert.equal(s.n, n.idx.length);
    for (let t = 0; t < n.idx.length; t++) assert.equal(b.idx[s.ab + t], n.idx[t] + e);
    const versatz: number[] = [];
    for (let i = 0; i < n.pos.length / 3; i++, zahl++) { const q = entpackeEcke(b, e + i); weit = Math.max(weit, Math.hypot(q.pos[0] - n.pos[i * 3], q.pos[1] - n.pos[i * 3 + 1], q.pos[2] - n.pos[i * 3 + 2])); assert.ok(q.norm[0] * n.norm[i * 3] + q.norm[1] * n.norm[i * 3 + 1] + q.norm[2] * n.norm[i * 3 + 2] > .9999, 'Richtung'); for (let c = 0; c < 3; c++) assert.ok(Math.abs(Math.sqrt(q.col[c]) - Math.sqrt(n.col[i * 3 + c])) < .0035, 'Farbe');
      const grob = art !== 'wand' && q.wert > 7, m0 = grob ? 32 : 128, u = n.uv[i * 2] - (art === 'wand' ? q.uv[0] / 64 + 448 + 256 * q.nr : q.uv[0] / m0), v = n.uv[i * 2 + 1] - (art === 'wand' ? q.uv[1] / 64 + 384 : q.uv[1] / m0), tol = grob ? .017 : art === 'wand' ? .009 : .0045; versatz[i] = Math.round(u / 256) * 1000 + Math.round(v / 256); assert.ok(Math.abs(u - 256 * Math.round(u / 256)) < tol, 'Abwicklung ' + u); assert.ok(Math.abs(v - 256 * Math.round(v / 256)) < tol, 'Höhe ' + v);
      if (art === 'wand') assert.ok(Math.abs(q.wert / 8 - Math.min(63.875, n.aux[i * 4 + 3])) < .07); else assert.equal(q.wert % 8, n.aux[i * 4]); if (n.ort.length && n.ort[i * 3 + 2] < 3) { assert.equal(q.ring, n.ort[i * 3 + 2]); assert.deepEqual(q.ort, [n.ort[i * 3], n.ort[i * 3 + 1]]); } else assert.equal(q.ring, 3); }
    for (let t = 0; t < n.idx.length; t += 3) assert.ok(versatz[n.idx[t]] === versatz[n.idx[t + 1]] && versatz[n.idx[t]] === versatz[n.idx[t + 2]], 'eine Fläche reißt in der Abwicklung');
    const [x, y, z, r] = s.kugel; for (let i = 0; i < n.pos.length; i += 3) assert.ok(Math.hypot(n.pos[i] - b.u[0] - x, n.pos[i + 1] - b.u[1] - y, n.pos[i + 2] - b.u[2] - z) <= r + .001, 'Hüllkugel'); e += n.pos.length / 3; }
  const F = o.flach, B = b.netze.find(q => q.art === 'bild'); if (B) { assert.equal(B.n, F.pos.length / 12); for (let i = 0; i < B.n; i++) { const q = entpackeBild(b, i); for (let c = 0; c < 4; c++) weit = Math.max(weit, Math.hypot(...[0, 1, 2].map(a => q.ecken[c][a] - F.pos[(i * 4 + c) * 3 + a]))); [0, 1, 4, 5].forEach((v, a) => assert.ok(Math.abs(q.uv[a] - F.uv[i * 8 + v]) < 2e-5, 'Bildausschnitt')); } }
  assert.ok(zahl > 100 && weit < .002, `${zahl} Ecken, größte Abweichung ${(weit * 1000).toFixed(2)} mm`);
});

test('Verpackung: gemeinsame Ecken zweier Blöcke fallen auf denselben Punkt', () => {
  for (const k of KITS) { const p = lies(k), l = zeile(16, -733.13, 1204.77, 2.2, 14, 9), orte = new Map<string, number[]>(); let paare = 0;
    for (const z of zellenVon(l, 64, h => h)) { const { o, b } = fern(p, z); let e = 0; for (const [, , n] of feste(o)) { if (!n.idx.length) continue; for (let i = 0; i < n.pos.length / 3; i++) { const s = n.pos.slice(i * 3, i * 3 + 3).map(v => v.toFixed(7)).join(), q = entpackeEcke(b, e + i).pos, da = orte.get(s); if (da) { paare++; assert.ok(Math.hypot(q[0] - da[0], q[1] - da[1], q[2] - da[2]) < 1e-9, 'Spalt an ' + s); } else orte.set(s, q); } e += n.pos.length / 3; } }
    assert.ok(paare > 50); }
});

test('Felder einer Zelle am Weg: dieselben Dreiecke und Bilder, nur sortiert, und jedes Feld umschließt seine Häuser', () => {
  for (const k of KITS) { const p = lies(k), o = sammler(p, [], 'fern'); for (const h of zeile(60, 1873.37, -2911.81, .73, 14)) baue(p, h, o); const A = packeFern(o, false).g!, B = packeFern(o).g!; assert.deepEqual(B.ecken, A.ecken); let geteilt = 0;
    const dreiecke = (b: typeof A, ab: number, n: number) => Array.from({ length: n / 3 }, (_, t) => [...b.idx.slice(ab + t * 3, ab + t * 3 + 3)].join()).sort(), bilder = (b: typeof A, ab: number, n: number) => Array.from({ length: n }, (_, i) => [...b.bilder.slice((ab + i) * BILD, (ab + i + 1) * BILD)].join()).sort();
    A.netze.forEach((a, i) => { const b = B.netze[i], F = b.felder ?? [], je = a.art === 'bild' ? bilder : dreiecke; assert.deepEqual([b.art, b.m, b.ab, b.n, b.kugel], [a.art, a.m, a.ab, a.n, a.kugel]); assert.deepEqual(je(B, b.ab, b.n), je(A, a.ab, a.n)); let ab = b.ab; for (const f of F) { assert.equal(f.ab, ab, 'lückenlos'); ab += f.n; } assert.equal(F.length > 0, a.n / (a.art === 'bild' ? .5 : 3) >= FELD_AB, 'nur schwere Netze'); if (F.length) assert.equal(ab, b.ab + b.n); geteilt = Math.max(geteilt, F.length);
      for (const f of F) for (let t = f.ab; t < f.ab + f.n; t++) { const q = a.art === 'bild' ? entpackeBild(B, t) : null, e = q ? null : entpackeEcke(B, B.idx[t]); for (const s of q ? q.ecken : [e!.pos]) assert.ok(Math.hypot(...[0, 1, 2].map(c => s[c] - B.u[c] - f.kugel[c])) <= f.kugel[3] + .002, 'Hüllkugel'); if (e) { assert.ok(e.ring <= f.ring); if (e.ring < 3) assert.ok(e.ort[0] >= f.wand[0] - .04 && e.ort[0] <= f.wand[2] + .04 && e.ort[1] >= f.wand[1] - .04 && e.ort[1] <= f.wand[3] + .04, 'Fassade'); } } });
    assert.ok(geteilt > 3, k + ': ' + geteilt + ' Felder'); }
});

test('Nahe Hälfte auf Abruf gleicht dem Haus aus einem Guss', () => {
  for (const k of KITS) { const p = lies(k), l = zeile(20, 400, 90, .4, 15, 3), ganz = sammler(p, []); for (const h of l) baue(p, h, ganz);
    const nach: Parameters<typeof baueNah>[2] = [], o = Object.assign(sammler(p, nach, 'fern'), { stueck: 1e9 }), merk = l.map(h => baueFern(p, h, o)); for (const [a, b] of [[ganz.wandFern, o.wandFern], [ganz.flach, o.flach], [ganz.dach, o.dach]] as [Netz, Netz][]) assert.deepEqual(b.pos, a.pos);
    // in umgekehrter Reihenfolge und einzeln abgerufen: das Ergebnis hängt nur vom Haus ab
    let ecken = 0, stuecke = 0; for (const m of [...merk].reverse()) { const { g } = baueNah(p, [m], nach); ecken += (g!.fest?.ecken.length ?? 0) / 16 * 3; for (const t of g!.teile) stuecke += t.lage.length / 16; }
    assert.equal(ecken, [ganz.wandNah, ...ganz.waende.map(w => w.nah), ...ganz.daecher.map(d => d.nah)].reduce((s, n) => s + n.pos.length, 0), k); assert.equal(stuecke, ganz.teile.reduce((s, t) => s + t.length / 25, 0), k);
    const alle = baueNah(p, merk, nach).g!; let e = 0; for (const [art, m, n] of [...[ganz.wandNah, ...ganz.waende.map(w => w.nah)].map((n, m) => ['wand', m, n] as const), ...ganz.daecher.map((d, m) => ['dach', m, d.nah] as const)]) { if (!n.idx.length) continue; const s = alle.fest!.netze.find(q => q.art === art && q.m === m)!; assert.equal(s.n, n.idx.length); for (let t = 0; t < n.idx.length; t++) assert.equal(alle.fest!.idx[s.ab + t], n.idx[t] + e);
      for (let i = 0; i < n.pos.length / 3; i++) { const q = entpackeNah(alle.fest!, e + i), A = n.aux.slice(i * 4, i * 4 + 4); assert.ok(Math.hypot(...[0, 1, 2].map(c => q.pos[c] - n.pos[i * 3 + c])) < .002, 'Ecke'); /* ein halber Schritt von 1/1024 m, genau auf der Grenze zweier Felder ein ganzer */ assert.ok(Math.abs(q.uv[0] - n.uv[i * 2]) < .0016 && Math.abs(q.uv[1] - n.uv[i * 2 + 1]) < .0016, `Abwicklung ${q.uv} statt ${n.uv.slice(i * 2, i * 2 + 2)}`); assert.equal(q.ring, Math.min(3, n.ort[i * 3 + 2])); if (q.ring < 3) assert.deepEqual(q.ort, [n.ort[i * 3], n.ort[i * 3 + 1]]);
        assert.ok(Math.abs(q.aux[0] - A[0]) < .003 && Math.abs(q.aux[1] - Math.max(-4, Math.min(4, A[1]))) < .001 && Math.abs(q.aux[3] - A[3]) < .01, `Verwitterung ${q.aux} statt ${A}`); if (art === 'wand') assert.ok(Math.floor(q.aux[2]) === Math.floor(A[2]) && Math.abs(q.aux[2] - A[2]) < .017, 'Fensterbank'); } e += n.pos.length / 3; }
    // Jedes Stück steht in genau einem Feld, und das Feld umschließt es: Ausblenden und Vereinfachen darf nie etwas treffen, das noch gebraucht wird
    const reihe = (l: ArrayLike<number>) => Array.from({ length: l.length / 16 }, (_, s) => Array.from(l).slice(s * 16, s * 16 + 16).join()).sort(); ganz.teile.forEach((t, i) => assert.deepEqual(alle.teile.filter(q => q.i === i).flatMap(q => reihe(q.lage)).sort(), reihe(new Float32Array(t.filter((_, n) => n % 25 < 16))), p.T[i].name));
    for (const t of alle.teile) { const F = alle.felder[t.feld], c = p.T[t.i].kasten; assert.ok(t.lage.length / 16 * (p.T[t.i].dreiecke ?? 60) < 1500 || F.wand[2] - F.wand[0] <= NAHFELD && F.wand[3] - F.wand[1] <= NAHFELD); for (let s = 0; s < t.lage.length / 16; s++) { const M = t.lage.subarray(s * 16, s * 16 + 16), a = t.farbe.subarray(s * 9 + 6, s * 9 + 8); assert.ok(a[0] >= F.wand[0] - .01 && a[0] <= F.wand[2] + .01 && a[1] >= F.wand[1] - .01 && a[1] <= F.wand[3] + .01 && M[12] >= F.orte[0] - .01 && M[12] <= F.orte[2] + .01 && M[14] >= F.orte[1] - .01 && M[14] <= F.orte[3] + .01);
      for (const x of [c[0], c[3]]) for (const y of [c[1], c[4]]) for (const v of [c[2], c[5]]) assert.ok(Math.hypot(...[0, 1, 2].map(r => M[r] * x + M[4 + r] * y + M[8 + r] * v + M[12 + r] - F.kugel[r])) <= F.kugel[3] + .01, p.T[t.i].name + ' ragt aus der Hüllkugel'); } } }
});
