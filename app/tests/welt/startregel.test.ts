import test from 'node:test'; import assert from 'node:assert/strict';
import { FIGUR, NOT, PROGRAMME, kachelSteht, start, type Lage } from '../../src/welt/startregel.ts';
/** Spielt den Start in Schritten von 80 ms durch. ab: ab wann etwas da ist, in ms (Infinity: nie) */
function spiele(ab: { alles?: number; nah?: number; boden: number; figur?: number; dauer?: number }) {
  let seitProg = Infinity; for (let t = 0; t < 120000; t += 80) { const l: Lage = { seit: t, alles: t >= (ab.alles ?? Infinity), nah: t >= (ab.nah ?? 0), boden: t >= ab.boden, figur: t >= (ab.figur ?? 0), programme: t >= seitProg + (ab.dauer ?? 2000) ? 2 : seitProg < Infinity ? 1 : 0 }, s = start(l); if (s.uebersetzen && seitProg === Infinity) seitProg = t; if (s.zeigen) return t; } return Infinity;
}
test('Normaler Start: sobald alles steht und übersetzt ist', () => assert.ok(spiele({ alles: 4000, boden: 3000 }) <= 6100));
test('Häuser, Ferne oder Fenster kommen nie: nach 20 s geht es trotzdem los', () => { for (const ab of [{ boden: 5000 }, { boden: 5000, alles: 6000, nah: Infinity }]) assert.ok(spiele(ab) <= NOT + 100, JSON.stringify(ab)); });
test('Figur lädt nie: nach 23 s mit der einfachen Figur und Rad', () => { const t = spiele({ alles: 4000, boden: 3000, figur: Infinity }); assert.ok(t > NOT && t <= FIGUR + 100); });
test('Programme werden nie fertig: spätestens nach 25 s', () => assert.ok(spiele({ boden: 3000, dauer: Infinity }) <= PROGRAMME + 100));
test('Ohne Boden wird nie gezeigt, aber die einfache Fassung bestellt', () => { assert.equal(spiele({ boden: Infinity }), Infinity); assert.equal(start({ seit: 12000, alles: false, nah: false, boden: false, figur: true, programme: 0 }).einfach, true); });
test('Liefert kein Faden Boden, legt die Seite ab 20 s selbst eine Fläche: mit ihr steht die Welt spätestens nach 25 s', () => {
  const l = { alles: false, nah: false, boden: false, figur: false, programme: 0 as const }; assert.equal(start({ ...l, seit: 19000 }).notboden, false); assert.equal(start({ ...l, seit: 20100 }).notboden, true); assert.equal(start({ ...l, seit: 20100, boden: true }).notboden, false);
  /* Boden ab der Notfläche, Figur und Programme kommen nie */ const t = spiele({ boden: NOT + 100, figur: Infinity, dauer: Infinity }); assert.ok(t <= PROGRAMME + 100 && t <= 25100, String(t));
});

test('Eine Kachel zählt nie als fertig, solange Häuser oder Straßen ausstehen', () => {
  assert.equal(kachelSteht({ state: 'ok' }, true), true); assert.equal(kachelSteht(undefined, true), false); assert.equal(kachelSteht({ state: 'wait' }, true), false); assert.equal(kachelSteht({ state: 'fail' }, false), false);
  assert.equal(kachelSteht({ state: 'ok', nah: 3 }, true), false, 'Hauslieferungen rund um die Figur stehen aus'); assert.equal(kachelSteht({ state: 'ok', late: 21 }, false), false, '21 Hauslieferungen stehen aus');
  assert.equal(kachelSteht({ state: 'ok', left: 2 }, false), false, 'Teile sind noch nicht eingebaut'); assert.equal(kachelSteht({ state: 'ok', leer: true }, true), false, 'das Verzeichnis der Bausätze kam nicht');
  assert.equal(kachelSteht({ state: 'ok', wege: true }, true), false, 'Straßen stehen aus'); assert.equal(kachelSteht({ state: 'ok', late: 5, nah: 0 }, true), true, 'ferne Häuser dürfen beim Start noch kommen');
});
