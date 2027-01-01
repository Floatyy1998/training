import test from 'node:test'; import assert from 'node:assert/strict';
import { vorausWeite } from '../../src/welt/voraus.ts';
/** Fährt eine gerade Strecke ab. Kacheln entstehen nacheinander, jede braucht bau Sekunden. Gibt zurück, wie viele Sekunden die knappste Kachel vor der Ankunft fertig war */
const luft = (kmh: number, bau: number, kante: number) => { const v = kmh / 3.6, fertig = new Map<number, number>(); let frei = 0, knapp = Infinity; for (let t = 0; t < 1800; t += .4) { const d = v * t; for (let s = 0; s <= vorausWeite(v, bau); s += 150) { const k = Math.floor((d + s) / kante); if (!fertig.has(k)) { frei = Math.max(frei, t) + bau; fertig.set(k, k ? frei : 0); } } const k = Math.floor(d / kante); if (k && Math.floor((d - v * .4) / kante) < k) knapp = Math.min(knapp, t - fertig.get(k)!); } return knapp; };
// Eine Kachel ist am Äquator 2446 m breit, in Oslo 1220 m. Schräg über eine Ecke folgen zwei Grenzen dicht aufeinander: deshalb auch 400 m
for (const [kmh, wer] of [[12, 'Laufen'], [25, 'Rad'], [45, 'Rad schnell'], [70, 'Rad bergab']] as const) for (const bau of [3, 8, 15]) test(`${wer} mit ${kmh} km/h, ${bau} s je Kachel: Sie steht, bevor man sie erreicht`, () => { for (const kante of [2446, 1600, 1220]) assert.ok(luft(kmh, bau, kante) > 5, `Kante ${kante}: ${luft(kmh, bau, kante).toFixed(1)} s Luft`); });
test('Auch wenn zwei Grenzen dicht aufeinander folgen', () => { for (const [kmh, bau] of [[12, 15], [45, 8]]) assert.ok(luft(kmh, bau, 400) > 0); });

test('Bei 45 km/h stehen die Häuser 150 m voraus: Die Kachel ist fertig, ehe die Figur auf 150 m heran ist', () => {
  // zeit: Sekunden von der Bestellung bis die Häuser am Weg stehen. Bestellt wird, sobald die Kachel weitvor Meter voraus liegt
  for (const kmh of [12, 25, 45, 60]) for (const zeit of [1, 3, 8, 15, 30, 60]) { const v = kmh / 3.6, weit = vorausWeite(v, zeit), luft = (weit - 150) / v - zeit; assert.ok(luft >= 0, `${kmh} km/h, ${zeit} s je Kachel: bestellt ${Math.round(weit)} m voraus, es fehlen ${(-luft).toFixed(1)} s`); }
});
