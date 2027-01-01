import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { decode, defaultLook, encode, gastLook, lookOk, lookVon, merkeGastLook, PEOPLE, type Look } from '../../src/lib/look.ts';
import { deutlich, imWeg, SCHILD, verdeckt } from '../../src/welt/namensschild.ts';
import { ENG, reihen, schilder, type Rang } from '../../src/welt/worldlebenreihe.ts';

test('Aussehen: jede Einstellung überlebt Speichern und Lesen', () => {
  const b = defaultLook('#2f5fa8'), alle: Partial<Look>[] = [...PEOPLE.map(p => ({ person: p.id })), ...[0, 1, 2, 3, 4].map(tone => ({ tone })), ...[0, 1, 2, 3].map(pattern => ({ pattern })), { long: true }, { glasses: false }, { singlet: true }, { tights: true }, { cap: true }, { jersey: '#e8742c' }, { shorts: '#8a4fc0' }, { shoes: '#c8372d' }, { head: '#f0c038' }, { accent: '#d94f8a' }];
  const texte = new Set<string>(); for (const p of alle) { const l = { ...b, ...p }, s = encode(l); assert.ok(lookOk(s), s); assert.deepEqual(decode(s, '#000000'), l); texte.add(s); }
  assert.equal(texte.size, alle.length - 2); // drei davon sind die Vorgabe selbst, also derselbe Text
});

test('Aussehen: wer nichts gewählt hat, sieht in Welt und Vorschau gleich aus', () => {
  for (const uid of ['a', 'Bx7', 'freund-3']) assert.deepEqual(decode(lookVon({ uid, color: '#cbb27f' }), '#000000'), decode(null, '#cbb27f', uid));
  assert.equal(lookVon({ uid: 'a', color: '#cbb27f', look: encode(defaultLook('#2f5fa8')) }), encode(defaultLook('#2f5fa8')));
  assert.ok(new Set(Array.from({ length: 12 }, (_, i) => decode(lookVon({ uid: 'uid' + i, color: '#cbb27f' }), '').person)).size >= 6); // zwölf Freunde sind nicht zwölfmal derselbe Mensch
});

test('Aussehen: ohne Konto bleibt die Wahl auf dem Gerät, Unsinn wird verworfen', () => {
  const m = new Map<string, string>(); (globalThis as { localStorage?: unknown }).localStorage = { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => { m.set(k, v); } };
  assert.equal(gastLook(), null); const s = encode({ ...defaultLook('#2f5fa8'), person: 'f04', cap: true }); assert.ok(merkeGastLook(s)); assert.equal(gastLook(), s);
  for (const k of m.keys()) m.set(k, 'kaputt'); assert.equal(gastLook(), null);
});

test('Alle Menschen liegen mit Bild, Netz und einfachem Netz bereit', () => {
  const ix = JSON.parse(readFileSync('public/models/people/people.json', 'utf8')) as { body: Record<string, { tris: number; far: number }>; people: { id: string; g: string; tris: number; far: number }[] };
  for (const p of PEOPLE) { const e = ix.people.find(q => q.id === p.id); assert.ok(e && e.g === p.g, p.id); for (const f of ['.glb', '_far.glb', '.webp', '_c.webp', '_c.h.webp']) assert.ok(readFileSync(`public/models/people/${p.id}${f}`).length > 1000, p.id + f); assert.ok(ix.body[p.g].far + e.far < 2500, p.id + ' einfach'); }
});

/** Lässt n Leute mit eigenem Tempo laufen und liefert die engste Begegnung */
function lauf(n: number, sport: 'bike' | 'run', v: (i: number) => number, s = 60) {
  const dt = .1, d = Array.from({ length: n }, (_, i) => -i * 1.2), seite = new Map<string, number>(), zur = new Map<string, number>(); let rang: Map<string, Rang> | undefined, eng = 0, sprung = 0;
  for (let t = 0; t < s; t += dt) {
    const rs = d.map((x, i) => { d[i] = x + v(i) * dt; return { id: 'u' + i, d: d[i], v: v(i), links: 3, rechts: 2 }; }); rang = reihen(rs, sport, rang);
    const pos = rs.map(r => { const g = rang!.get(r.id)!, a = seite.get(r.id) ?? g.seite, z = zur.get(r.id) ?? g.zurueck, a2 = a + (g.seite - a) * (1 - Math.exp(-dt * 1.6)), z2 = z + (g.zurueck - z) * (1 - Math.exp(-dt * 2)); sprung = Math.max(sprung, Math.abs(a2 - a)); seite.set(r.id, a2); zur.set(r.id, z2); return { q: a2, l: r.d - z2 }; });
    if (t > 5) for (let i = 0; i < n; i++) for (let k = i + 1; k < n; k++) { const q = Math.abs(pos[i].q - pos[k].q), l = Math.abs(pos[i].l - pos[k].l); if (q < .42 && l < (sport === 'bike' ? 1.6 : .4)) eng++; }
  }
  return { eng, sprung };
}
for (const sport of ['run', 'bike'] as const) for (const n of [2, 5, 12]) test(`Freunde: ${n + 1} zusammen (${sport}) stehen nie ineinander, und niemand springt zur Seite`, () => { const r = lauf(n + 1, sport, () => sport === 'bike' ? 8 : 3); assert.equal(r.eng, 0); assert.ok(r.sprung < .6, String(r.sprung)); });

for (const sport of ['run', 'bike'] as const) test(`Freunde: wer eine Fünfergruppe überholt (${sport}), kommt vorbei und streift höchstens einen Augenblick jemanden`, () => { const v = sport === 'bike' ? 8 : 3, r = lauf(6, sport, i => i === 5 ? v * 1.35 : v, 40); assert.ok(r.eng <= 4, r.eng * .1 + ' s'); /* bekannt: 0,2 bis 0,3 s, wenn alle Plätze belegt sind (worldlebenreihe.ts) */ assert.ok(r.sprung < .6, String(r.sprung)); });

test('Schilder: zwölf auf einem Fleck verdecken sich nicht', () => {
  const l = Array.from({ length: 12 }, (_, i) => ({ x: 400 + i % 4 * 30, y: 300, b: 110, h: 24, fern: 5 + i })), h = schilder(l);
  for (let i = 0; i < 12; i++) for (let k = i + 1; k < 12; k++) assert.ok(Math.abs(l[i].x - l[k].x) >= 110 || Math.abs(l[i].y - h[i] - l[k].y + h[k]) >= 24, `${i} auf ${k}`);
  assert.ok(ENG.run.quer > .5);
});

test('Schilder: weit weg blass, hinter Haus und Hügel verborgen', () => {
  assert.equal(deutlich(5), 1); assert.equal(deutlich(SCHILD.weit), 0); assert.ok(deutlich(150) > deutlich(200));
  const auge = { x: 0, y: 3, z: 0 }, kopf = { x: 0, y: 2, z: 100 }, flach = () => 0;
  assert.equal(verdeckt(auge, kopf, () => 0, flach), false); assert.equal(verdeckt(auge, kopf, (x, z) => z > 40 && z < 55 ? 9 : 0, flach), true); assert.equal(verdeckt(auge, kopf, (x, z) => x > 3 ? 9 : 0, flach), false);
  assert.equal(verdeckt(auge, kopf, () => 0, (x, z) => z > 40 && z < 60 ? 6 : 0), true); assert.equal(verdeckt(auge, { x: 0, y: 2, z: 5 }, (x, z) => z > 4 ? 9 : 0, flach), false);
});

test('Wer zwischen Kamera und eigener Figur steht, wird ausgeblendet, sonst niemand', () => {
  const auge = { x: 0, y: 1.6, z: 0 }, ich = { x: 0, y: 0, z: 4.6 }, er = (x: number, z: number) => ({ x, y: 0, z });
  assert.equal(imWeg(auge, ich, er(0, 2.5)), true); assert.equal(imWeg(auge, ich, er(0, 0)), true); assert.equal(imWeg(auge, ich, er(1.2, .6)), true); // auch wer in oder dicht neben der Kamera steht
  for (const p of [er(.95, 4.6), er(1.2, 2.5), er(0, 6), er(0, 4.3), er(0, -3)]) assert.equal(imWeg(auge, ich, p), false, JSON.stringify(p));
  assert.equal(imWeg(auge, ich, er(.72, 4), true), false);
});
