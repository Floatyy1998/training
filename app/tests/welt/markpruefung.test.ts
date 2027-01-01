// Register der Wahrzeichen: Ein falscher Wert in einem einzigen Eintrag hat schon einmal eine ganze Stadt nicht starten lassen (eigen: true)
import test from 'node:test'; import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { beiblatt, brauchbar, pruefeRegister, type Fehler } from '../../src/welt/markpruefung.ts';

const D = 'public/models/mark/', lies = (f: string) => { try { return JSON.parse(readFileSync(D + f, 'utf8')) as unknown; } catch { return null; } };
/* Für Gegenproben: eine veränderte Kopie des Registers prüfen, ohne das echte anzufassen */ const REGISTER = process.env.MARK_REGISTER;
const zeilen = (l: Fehler[]) => l.map(f => `${f.eintrag} | ${f.feld} | ${f.grund}`);
/** Am 29.12. gefunden und noch offen (Eintrag | Feld), siehe Befund der Prüfung. Keiner davon hält die Welt an. Wer einen behebt, streicht seine Zeile; neue kommen nicht dazu */
const OFFEN: string[] = [];

test('Register und Beiblätter der Wahrzeichen sind in Ordnung (Eintrag | Feld | Grund)', () => {
  const blaetter = new Map(readdirSync(D).filter(f => f.endsWith('.json') && f !== 'index.json').map(f => [f.slice(0, -5), lies(f)]));
  const f = zeilen(pruefeRegister(REGISTER ? JSON.parse(readFileSync(REGISTER, 'utf8')) : lies('index.json'), { blaetter, da: d => existsSync(D + d) })).filter(z => !OFFEN.some(o => z.startsWith(o + ' |')));
  assert.equal(f.length, 0, `${f.length} Fehler im Register:\n${f.slice(0, 40).join('\n')}`);
});

const gut = { id: 'a', lat: 55.68, lon: 12.59, nord: 0, r: 20, h: 10, sicht: 2000, bytes: [1], bytes_k: [1], stufen: [0], dreiecke: [100] };
const blatt = { id: 'a', stufen: [{ i: 0, glb: 'a_0.glb', dreiecke: 100, mats: ['stein'] }], mats: { stein: { breite: 1, rau: .8, nk: 0 } } };
const streng = (e: object, b: object = blatt) => zeilen(pruefeRegister([{ ...gut, ...e }], { blaetter: new Map([['a', b]]), da: () => true }));

test('Falsche Werte werden mit Eintrag und Feld gemeldet', () => {
  assert.deepEqual(streng({}), []);
  for (const eigen of [true, 1, 'ja', {}, [[1, 2]], [[[12.59, 55.68]]]]) assert.match(streng({ eigen }).join(), /a \| eigen \|/, JSON.stringify(eigen));
  assert.match(streng({}, { ...blatt, eigen: true }).join(), /a\.json \| eigen \|/);
  assert.match(streng({ lat: 12.59, lon: 55.68, grund: [[12.59, 55.68], [12.591, 55.68], [12.591, 55.681]] }).join(), /grund \| Punkt/);
  assert.match(streng({ dreiecke: [100, 5] }).join(), /dreiecke/);
  assert.match(streng({ wie: 'gibtsnicht' }).join(), /wie \| Urbild/);
  assert.match(streng({ weg: [[[12.59, 55.68], [12.59, 55.681]]] }).join(), /weg \| Umriss/);
  assert.match(streng({}, { ...blatt, mats: { stein: { breite: 1, rau: .8, nk: 0, gitter: [6, 1, 1, 0] } } }).join(), /gitter \| Art 6/);
  assert.match(streng({ Eigen: [] }).join(), /Eigen \| unbekannt/);
  assert.match(streng({ eben: { ring: [[12.59, 55.68], [12.591, 55.68], [12.591, 55.681]], hoehe: [1, 2] } }).join(), /eben/);
});

test('Im Betrieb fällt nur das kaputte Feld oder der kaputte Eintrag weg', () => {
  const gemeldet: string[] = [], l = brauchbar<Record<string, unknown>>([{ ...gut, id: 'b', eigen: true }, { ...gut, id: 'c', lat: 'x' }, null, { ...gut, id: 'd' }], s => gemeldet.push(s));
  assert.deepEqual(l.map(e => e.id), ['b', 'd']); assert.ok(!('eigen' in l[0])); assert.equal(gemeldet.length, 3); assert.match(gemeldet[0], /b.*eigen/);
  assert.deepEqual(brauchbar({}, () => {}), []);
  assert.throws(() => beiblatt({ ...blatt, mats: { stein: { breite: 1, rau: .8, nk: 0, steine: true } } }, 'a'), /a: mats/);
  // Das echte Register verliert im Betrieb nichts
  const echt: string[] = []; brauchbar(lies('index.json'), s => echt.push(s)); assert.deepEqual(echt, []);
});
