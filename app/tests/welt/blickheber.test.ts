import test from 'node:test'; import assert from 'node:assert/strict'; import { blickSoll, Folge, KIPP, Ruhe, SCHWENK, SEITE, seitenblick, senke, type Lage } from '../../src/welt/blickheber.ts';
const L: Lage = { x: 0, z: 0, y: 2.6, turn: 0, neigung: -3, halbV: 24, halbH: 45 }, turm = (x: number, z: number, h = 70, mehr = {}) => ({ id: `t${x}/${z}`, x, y: 0, z, h, r: 15, ...mehr });
test('Blick: Hohes voraus hebt ihn, Niedriges, Fernes und was hinter dem Rücken steht nicht', () => {
  const a = blickSoll([turm(10, 100)], L, null)!; assert.ok(a.kipp > 8 && a.kipp <= KIPP, String(a.kipp)); assert.ok(Math.abs(a.dreh) < 1, 'steht schon im Bild');
  assert.equal(blickSoll([turm(0, 100, 20)], L, null), null); assert.equal(blickSoll([turm(0, 260)], L, null), null); assert.equal(blickSoll([turm(0, -60)], L, null), null);
});
test('Blick: zur Seite schwenkt er begrenzt, im Hochformat weniger, mit richtigem Vorzeichen', () => {
  const r = blickSoll([turm(70, 80)], L, null)!, l = blickSoll([turm(-70, 80)], L, null)!; assert.ok(r.dreh > 3 && r.dreh <= SCHWENK, String(r.dreh)); assert.ok(Math.abs(r.dreh + l.dreh) < 1e-9);
  assert.ok(blickSoll([turm(70, 80)], { ...L, halbH: 16 }, null)!.dreh <= 16 * .42 + 1e-9);
});
test('Blick: er springt nie. Beim Vorbeilaufen ändert er sich je Bild höchstens um einen Bruchteil eines Grads', () => {
  const f = new Folge(), Z = [turm(25, 200)]; let k = 0, d = 0, hoch = 0, id: string | null = null, soll = null as ReturnType<typeof blickSoll>; for (let i = 0; i < 60 * 80; i++) { if (i % 18 === 0) { soll = blickSoll(Z, { ...L, z: i / 60 * 3 }, id); id = soll?.id ?? null; } f.folge(1 / 60, soll); assert.ok(Math.abs(f.kipp - k) < .09 && Math.abs(f.dreh - d) < .14, `Bild ${i}: ${f.kipp - k} ${f.dreh - d}`); k = f.kipp; d = f.dreh; hoch = Math.max(hoch, k); }
  assert.ok(hoch > 6, String(hoch)); assert.ok(Math.abs(k) < .05 && Math.abs(d) < .05, 'zurück in der Ruhelage');
});
test('Blick: wer hinter Dächern steht, zieht ihn nicht an, wer weit darüber schaut schon', () => {
  const t = [turm(10, 100)]; assert.equal(blickSoll(t, { ...L, dach: () => 40 }, null), null); const a = blickSoll(t, { ...L, dach: () => 12 }, null)!, b = blickSoll(t, L, null)!; assert.equal(a.kipp, b.kipp);
  const nah = blickSoll([turm(5, 70, 90)], L, null)!; assert.ok(nah.kipp > 12 && senke(nah.kipp) > .1 && senke(8) === 0, String(nah.kipp));
});
/* Kern L: niedrige Wahrzeichen neben dem Weg */
const klein = (x: number, z: number, mehr = {}) => ({ id: `k${x}/${z}`, x, y: 0, z, h: 9.3, r: 20, ...mehr }), bild = (rel: number, halbH: number) => .5 + .5 * Math.tan(rel / 180 * Math.PI) / Math.tan(halbH / 180 * Math.PI), seitlich = (grad: number, d = 150, mehr = {}) => klein(Math.sin(grad / 180 * Math.PI) * d, Math.cos(grad / 180 * Math.PI) * d, mehr);
test('Seitenblick: ein niedriges Wahrzeichen am Bildrand rückt zu zwei Dritteln der Breite, eins in der Mitte bleibt, wo es ist', () => {
  const N = { ...L, halbH: 51 }, a = seitenblick([seitlich(38)], N, null)!; assert.ok(bild(38, 51) > .8 && Math.abs(bild(38 - a.dreh, 51) - .66) < .03, `${a.dreh}`); assert.equal(a.kipp, 0); assert.ok(Math.abs(seitenblick([seitlich(-38)], N, null)!.dreh + a.dreh) < 1e-9);
  assert.equal(seitenblick([seitlich(10)], N, null), null); assert.equal(blickSoll([seitlich(38)], N, null), null, 'der Heber lässt Niedriges liegen');
});
test('Seitenblick: nie weiter als SEITE, und die Figur bleibt im mittleren Drittel, auch im Hochformat und wenn sie schon versetzt steht', () => {
  for (const halbH of [14.9, 25, 38.4, 51]) for (const figur of [-6, 0, 6]) for (let g = -74; g < 75; g += 2) { const b = seitenblick([seitlich(g)], { ...L, halbH, figur }, null); if (!b) continue; assert.ok(Math.abs(b.dreh) <= SEITE && Math.sign(b.dreh) === Math.sign(g)); const x = bild(figur - b.dreh, halbH); assert.ok(Math.abs(figur) > 1 && halbH < 20 || x > 1 / 3 - .001 && x < 2 / 3 + .001, `${halbH} ${figur} ${g}: Figur bei ${x.toFixed(2)}`); assert.ok(Math.abs(bild(g - b.dreh, halbH) - .5) < .5, 'danach im Bild'); }
});
test('Seitenblick: Fernes, Flaches, Verdecktes, Hohes und Bauten, auf denen man läuft, ziehen nicht', () => {
  const N = { ...L, halbH: 51 }, q = seitlich(38); assert.equal(seitenblick([seitlich(38, 239)], N, null), null); assert.equal(seitenblick([{ ...q, r: 120 }], N, null), null); assert.equal(seitenblick([{ ...q, h: 40 }], N, null), null); assert.equal(seitenblick([{ ...q, weg: true }], N, null), null);
  assert.equal(seitenblick([q], { ...N, dach: () => 8 }, null), null); assert.ok(seitenblick([q], { ...N, dach: () => -1 }, null)); assert.equal(seitenblick([seitlich(74)], { ...L, halbH: 38 }, null), null, 'käme auch gedreht nicht ins Bild');
});
test('Seitenblick: er wartet, übersteht kurze Aussetzer, dreht höchstens gut 4 Grad je Sekunde und kehrt ganz zurück', () => {
  const R = new Ruhe(), f = new Folge(), N = { ...L, halbH: 51 }, Z = [klein(60, 200)]; let id: string | null = null, soll = null as ReturnType<typeof seitenblick>, vor = 0, max = 0, tempo = 0; assert.equal(R.nimm(.3, seitenblick([seitlich(38)], N, null)), null); R.sofort(null);
  for (let i = 0; i < 60 * 100; i++) { if (i % 18 === 0) { const b = i % 180 === 0 ? null : seitenblick(Z, { ...N, z: i / 60 * 3 }, id), war = soll; soll = R.nimm(.3, b); id = soll?.id ?? null; if (war && !soll && i % 180 === 0) assert.fail('ein kurzer Aussetzer beendet den Blick nicht'); } f.folge(1 / 60, soll); tempo = Math.max(tempo, Math.abs(f.dreh - vor) * 60); vor = f.dreh; max = Math.max(max, vor); }
  assert.ok(max > 10 && max <= SEITE, String(max)); assert.ok(tempo < 4.6, String(tempo)); assert.ok(Math.abs(f.dreh) < .05, 'zurück in der Ruhelage');
});
test('Seitenblick: ein Turm im See unterhalb des Wegs zählt, solange kein Gelände davor steht', () => {
  const q = { ...seitlich(38), y: -8 }, N = { ...L, halbH: 51 }; assert.ok(seitenblick([q], { ...N, dach: () => -2 }, null)); assert.equal(seitenblick([q], { ...N, dach: () => .5 }, null), null);
});
