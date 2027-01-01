import test from 'node:test'; import assert from 'node:assert/strict';
import { buendel, klotzstand, ohne, ordne, type Block } from '../../src/welt/klotzpaket.ts';

/** Ein Netz aus n Blöcken zu je `je` Dreiecken. Block b hat die Indizes b * 100 + 1 … (nie 0: So ist ein geleertes Dreieck zu erkennen) */
const netz = (pakete: number[], je = 4) => { const idx: number[] = [], bloecke: Block[] = []; pakete.forEach((nr, b) => { const von = idx.length; for (let i = 0; i < je * 3; i++) idx.push(b * 100 + 1 + i); bloecke.push({ von, bis: idx.length, nr }); }); return { idx, bloecke }; };
/** Welche Blöcke (nach ihrer Hunderterstelle) im Index noch Dreiecke haben */
const stehen = (idx: Uint32Array) => [...new Set([...idx].filter(v => v > 0).map(v => Math.floor((v - 1) / 100)))].sort((a, b) => a - b);

test('ordne: Die Dreiecke jedes Pakets liegen am Stück, nichts geht verloren', () => {
  const { idx, bloecke } = netz([2, 1, 0, 2, 3]), o = ordne(idx, bloecke);
  assert.equal(o.idx.length, idx.length); assert.deepEqual([...o.idx].sort((a, b) => a - b), [...idx].sort((a, b) => a - b));
  assert.deepEqual([...o.gruppen], [0, 0, 12, 1, 12, 12, 2, 24, 24, 3, 48, 12]);
  // Paket 2 hat die Blöcke 0 und 3
  assert.deepEqual(stehen(o.idx.slice(24, 48)), [0, 3]);
});
test('ordne: Was zu keinem Block gehört, kommt in Paket 0; leere Blöcke zählen nicht', () => {
  const idx = [1, 2, 3, 4, 5, 6, 7, 8, 9], o = ordne(idx, [{ von: 3, bis: 6, nr: 5 }, { von: 6, bis: 6, nr: 9 }]);
  assert.deepEqual([...o.gruppen], [0, 0, 6, 5, 6, 3]); assert.deepEqual([...o.idx], [1, 2, 3, 7, 8, 9, 4, 5, 6]);
});

test('Ein Paket geliefert: genau seine Blöcke gehen, die übrigen stehen', () => {
  const { idx, bloecke } = netz([1, 2, 3, 2, 1, 0]), o = ordne(idx, bloecke), st = klotzstand(o.idx, o.gruppen);
  assert.deepEqual(stehen(o.idx), [0, 1, 2, 3, 4, 5]);
  const r = st.weg(2); assert.deepEqual(r, [36, 24]); assert.deepEqual(stehen(o.idx), [0, 2, 4, 5]); assert.deepEqual(st.offen(), [0, 1, 3]); assert.equal(st.dreiecke(), 16);
  assert.equal(st.weg(2), null, 'zweimal dasselbe Paket ändert nichts'); assert.equal(st.weg(7), null, 'ein Paket ohne Blöcke ändert nichts'); assert.deepEqual(stehen(o.idx), [0, 2, 4, 5]);
});
test('Lieferung in beliebiger Reihenfolge: Nach jeder stehen genau die Blöcke der fehlenden Pakete', () => {
  const pakete = [3, 1, 4, 1, 5, 2, 2, 4, 3, 5, 1];
  for (const folge of [[1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [3, 5, 1, 4, 2], [2, 2, 4, 1, 9, 5, 3]]) {
    const { idx, bloecke } = netz(pakete), o = ordne(idx, bloecke), st = klotzstand(o.idx, o.gruppen), da = new Set<number>();
    for (const nr of folge) { st.weg(nr); da.add(nr); assert.deepEqual(stehen(o.idx), pakete.map((p, b) => da.has(p) ? -1 : b).filter(b => b >= 0), `nach Paket ${nr} in ${folge}`); }
    assert.ok(st.leer());
  }
});
test('Ausgefallene Pakete: Ihre Blöcke bleiben als Ersatz, alle anderen gehen mit dem Schluss', () => {
  // Paket 2: Der Bausatz fehlt. Paket 4: Das GLB lädt nicht. Paket 5: Der Faden wirft und schickt eine leere Lieferung. Paket 0: Häuser ohne Bausatz
  const pakete = [1, 2, 0, 4, 5, 3, 2, 1], { idx, bloecke } = netz(pakete), o = ordne(idx, bloecke), st = klotzstand(o.idx, o.gruppen);
  st.weg(1); for (const nr of [2, 4, 5]) st.bleibt(nr); st.bleibt(8);
  assert.deepEqual(stehen(o.idx), [1, 2, 3, 4, 5, 6]);
  const r = st.schluss(); assert.equal(r.length, 2, 'Paket 0 und das Paket 3, dessen Lieferung nie gezählt wurde');
  assert.deepEqual(stehen(o.idx), [1, 3, 4, 6]); assert.deepEqual(st.offen(), [2, 4, 5]); assert.equal(st.leer(), false);
  // Kommt das Haus doch noch (neuer Versuch), geht auch der Ersatz
  st.weg(4); assert.deepEqual(stehen(o.idx), [1, 4, 6]); assert.deepEqual(st.schluss(), []);
});

/** Die Bühne wie in World.tsx: je Bild ein Kontingent, aber ein Paket bleibt zusammen. Prüft nach jedem Bild jede Zelle */
const buehne = (zellenJe: number[], folge: number[], kontingent: number, ohneBund = false) => {
  const pakete = zellenJe.map((_, i) => i + 1), { idx, bloecke } = netz(pakete), o = ordne(idx, bloecke), st = klotzstand(o.idx, o.gruppen), B = buendel<{ nr: number }>();
  const reihe: { nr: number }[] = [], zuSehen = new Map<number, number>(); let beides = 0, loch = 0, bilder = 0;
  const liefere = (nr: number) => { const l = Array.from({ length: zellenJe[nr - 1] }, () => ({ nr })); if (!l.length) { st.bleibt(nr); return; } if (ohneBund) for (const z of l) B.packe([z], () => { }); else B.packe(l, () => st.weg(nr)); reihe.push(...l); };
  const bild = () => { for (let k = kontingent; k > 0 && reihe.length; k--) { const z = reihe.shift()!; zuSehen.set(z.nr, (zuSehen.get(z.nr) ?? 0) + 1); if (B.steht(z)) k = Math.max(k, 1.5); }
    bilder++; for (const nr of pakete) { const h = zuSehen.get(nr) ?? 0, klotz = st.offen().includes(nr); if (h && klotz) beides += h; if (!klotz && h < zellenJe[nr - 1]) loch += zellenJe[nr - 1] - h; } };
  // Lieferungen kommen verteilt: je Bild höchstens eine neue
  const offen = [...folge]; while (offen.length || reihe.length) { if (offen.length) liefere(offen.shift()!); bild(); if (bilder > 500) break; }
  return { beides, loch, bilder, offen: st.offen(), stehen: stehen(o.idx) };
};
test('Auf der Bühne: nie Haus und Block zugleich, nie ein Loch, auch wenn das Kontingent mitten im Paket endet', () => {
  for (const kontingent of [1, 2, 3, 7]) for (const folge of [[1, 2, 3, 4, 5, 6], [6, 5, 4, 3, 2, 1], [4, 1, 6, 2, 5, 3]]) {
    const r = buehne([1, 4, 2, 9, 3, 5], folge, kontingent);
    assert.equal(r.beides, 0, `Zellen mit Haus und Block, Kontingent ${kontingent}, Folge ${folge}`); assert.equal(r.loch, 0, `Löcher, Kontingent ${kontingent}, Folge ${folge}`); assert.deepEqual(r.offen, []); assert.deepEqual(r.stehen, []);
  }
});
test('Gegenprobe: Ohne das Zusammenhalten stünden Haus und Block zugleich im Bild', () => {
  const r = buehne([1, 4, 2, 9, 3, 5], [1, 2, 3, 4, 5, 6], 2, true); assert.ok(r.beides > 0); assert.deepEqual(r.offen, [1, 2, 3, 4, 5, 6]);
});
test('Paket ohne Häuser: Sein Block bleibt, die anderen gehen', () => {
  const r = buehne([2, 0, 3], [2, 1, 3], 2); assert.equal(r.beides, 0); assert.equal(r.loch, 0); assert.deepEqual(r.offen, [2]); assert.deepEqual(r.stehen, [1]);
});
test('buendel: fertig läuft genau einmal, nach der letzten Zelle; gleich() erkennt das Paket', () => {
  const B = buendel<{ n: number }>(), a = { n: 1 }, b = { n: 2 }, c = { n: 3 }, fremd = { n: 4 }; let fertig = 0; B.packe([a, b, c], () => fertig++);
  assert.ok(B.gleich(a, b)); assert.equal(B.gleich(a, fremd), false); assert.equal(B.gleich(fremd, fremd), false); assert.equal(B.gleich(undefined, a), false);
  assert.equal(B.steht(a), true); assert.equal(fertig, 0); assert.equal(B.steht(a), false, 'dieselbe Zelle zählt nicht doppelt'); assert.equal(B.steht(c), true); assert.equal(B.steht(fremd), false); assert.equal(fertig, 0); assert.equal(B.steht(b), false); assert.equal(fertig, 1);
  let leer = 0; B.packe([], () => leer++); assert.equal(leer, 1);
});

test('Blöcke von Paketen jenseits der Sichtweite fallen weg, die übrigen behalten ihre Dreiecke', () => {
  const k = ordne([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], [{ von: 0, bis: 3, nr: 2 }, { von: 3, bis: 6, nr: 1 }, { von: 6, bis: 9, nr: 2 }, { von: 9, bis: 12, nr: 3 }]), o = ohne(k, new Set([2]));
  assert.deepEqual([...o.idx], [3, 4, 5, 9, 10, 11]); assert.deepEqual([...o.gruppen], [1, 0, 3, 3, 3, 3]); assert.equal(ohne(k, new Set()), k);
});
