// Begleittier: speichern, lesen, kaputte und alte Werte, Vorschlag der Strecke. Und: Auswahl, Modelle und Zugriffsregeln passen zusammen
import assert from 'node:assert/strict';
import test from 'node:test';
import { existsSync, readFileSync } from 'node:fs';
import { ARTEN, BAENDER, LAMAFARBEN, liesTier, modell, NAME_MAX, nameRein, RASSEN, schreibTier, standard, TIERFORM, TIER_MAX, tierbild, tierOk, tierwahl, varianteOk, type Begleittier } from '../src/lib/tierwahl.ts';

const T = (o: Partial<Begleittier> = {}): Begleittier => ({ ...standard('hund'), ...o }), lies = (f: string) => readFileSync(new URL('../' + f, import.meta.url), 'utf8'), DIR = 'public/models/tiere/';

test('Tierwahl: jedes Tier, jede Farbe und jede Leine kommen unverändert zurück', () => {
  const alle: Begleittier[] = [...RASSEN.flatMap(r => r.farben.map(f => T({ variante: `${r.id}-${f.id}` }))), ...LAMAFARBEN.map(f => ({ ...standard('lama'), variante: f.id })), standard('giraffe'), standard('elefant')];
  assert.equal(new Set(alle.map(schreibTier)).size, alle.length);
  for (const a of alle) for (const b of BAENDER) for (const name of ['', 'Bello', 'Jürgen von Öß', "D'Artagnan-2", 'Žofie Łuna', 'ßßßßßßßßßßßßßßßßßßßß']) { const t = { ...a, band: b.farbe, name }, s = schreibTier(t); assert.deepEqual(liesTier(s), t); assert.ok(s.length <= TIER_MAX); }
});
test('Tierwahl: Namen werden gekürzt und gesäubert, HTML und Steuerzeichen kommen nie durch', () => {
  assert.equal(nameRein('  Bello   der  Große '), 'Bello der Große'); assert.equal(nameRein('x'.repeat(50)).length, NAME_MAX); assert.equal(nameRein('Rex’ Freund'), "Rex' Freund"); assert.equal(nameRein('Bello ', true), 'Bello ');
  for (const s of ['<img src=x onerror=alert(1)>', '"><script>', 'a\u0000b\u202ec', '%00%3Cb%3E', '😀 Hund', 'a.b/c\\d&e;f']) { const n = nameRein(s); assert.doesNotMatch(n, /[<>"&%./\\;=()\u0000-\u001f\u202e]/); assert.ok(tierOk(schreibTier(T({ name: s })))); assert.equal(liesTier(schreibTier(T({ name: s })))!.name, n); }
});
test('Tierwahl: Unbekanntes und Kaputtes heißt kein Tier und wirft nie', () => {
  for (const s of [null, undefined, 0, 7, true, {}, [], '', 'hund', '1.katze..a3222b.', '1.drache..a3222b.Fuchur', '2.hund.labrador-gelb.a3222b.', '1.hund.labrador-gelb.A3222B.', '1.hund.labrador-gelb.rot.', '1.hund.LABRADOR.a3222b.', '1.hund.labrador-gelb.a3222b.<b>', '1.hund.labrador-gelb.a3222b.' + 'x'.repeat(21), '1.hund.labrador-gelb.a3222b.%C3', '1.hund.labrador-gelb.a3222b.%C3%28', '1.hund.labrador-gelb.a3222b.Rex\n', '1.hund.labrador-gelb.a3222b.Rex.2', ' 1.hund.labrador-gelb.a3222b.', '1.hund.labrador-gelb.a3222b.' + '%C3%BC'.repeat(30)]) assert.equal(liesTier(s), null, JSON.stringify(s));
});
test('Tierwahl: alte Rassen und Farben fallen auf das übliche Fell zurück, Name und Leine bleiben', () => {
  for (const v of ['golden-gold', 'schaefer', 'husky-grau', 'dackel-rot', '']) assert.deepEqual(liesTier(`1.hund.${v}.24508f.Bello`), { art: 'hund', variante: 'labrador-gelb', band: '#24508f', name: 'Bello' });
  assert.equal(liesTier('1.hund.labrador-lila.24508f.')!.variante, 'labrador'); assert.equal(modell(liesTier('1.hund.labrador-lila.24508f.')!).variante, 'gelb'); assert.equal(liesTier('1.lama.blau.24508f.')!.variante, LAMAFARBEN[0].id); assert.equal(liesTier('1.giraffe.netz.24508f.')!.variante, '');
  for (const [alt, neu] of [['gescheckt', 'vornweissbraun'], ['wildfarben', 'creme'], ['constructor', LAMAFARBEN[0].id], ['zukunft', LAMAFARBEN[0].id]]) { const t = liesTier(`1.lama.${alt}.24508f.Paco`)!; assert.deepEqual(t, { art: 'lama', variante: neu, band: '#24508f', name: 'Paco' }); assert.deepEqual(modell(t), { art: 'lama', variante: neu }); assert.deepEqual(liesTier(schreibTier(t)), t); }
  assert.equal(schreibTier(T({ band: 'javascript:1', variante: 'x' })), '1.hund.labrador-gelb.a3222b.'); assert.ok(!varianteOk('hund', 'constructor') && !varianteOk('lama', '__proto__'));
});
test('Tierwahl: Kästchen ist zuerst aus, die Wahl wird gemerkt, der Vorschlag der Strecke überschreibt sie nicht', () => {
  assert.deepEqual(tierwahl.wahl({}, null, null), { on: false, tier: standard('hund') }); assert.equal(tierwahl.jetzt({}, 'r1', null), null); assert.equal(tierwahl.wahl({ petOn: true, pet: 'kaputt' }, null, null).tier.art, 'hund');
  const merk = tierwahl.setze({ on: true, tier: T({ art: 'giraffe', variante: '', name: 'Gerda' }) }, 'r1', null)!; assert.equal(merk.petOn, true); assert.equal(tierwahl.wahl(merk, 'r1', null).tier.name, 'Gerda');
  const lama = tierwahl.wahl(merk, 'wanderung', 'lama'); assert.ok(lama.on && lama.tier.art === 'lama'); assert.equal(tierwahl.setze({ on: false, tier: lama.tier }, 'wanderung', 'lama'), null); assert.equal(tierwahl.jetzt(merk, 'wanderung', 'lama'), null); assert.ok(tierwahl.wahl(merk, 'andere', 'lama').on); assert.equal(tierwahl.wahl(merk, 'r1', null).tier.art, 'giraffe');
  assert.equal(tierwahl.wahl({}, 'r2', 'drache').on, false); // unbekannter Vorschlag zählt nicht
});
test('Tierwahl: Rassen, Farben und Zugriffsregeln passen zu Modellen und Code', () => {
  for (const r of RASSEN) { const p = JSON.parse(lies(`${DIR}hund_${r.id}.json`)) as { varianten: { id: string; name: string; farbe: string }[]; quellen: { autor?: string; lizenz?: string }[]; anker: object }; assert.deepEqual(p.varianten.map(v => v.id), r.farben.map(f => f.id)); assert.ok('halsband' in p.anker); assert.ok(p.quellen.length > 0); }
  const lama = JSON.parse(lies(DIR + 'lama.json')) as { varianten: { id: string }[] }; assert.deepEqual(LAMAFARBEN.map(f => f.id).sort(), lama.varianten.map(v => v.id).sort(), 'jedes Lamafell steht zur Wahl'); assert.equal(new Set(LAMAFARBEN.map(f => f.name)).size, LAMAFARBEN.length);
  for (const a of ARTEN) for (const v of a === 'hund' ? RASSEN.flatMap(r => r.farben.map(f => `${r.id}-${f.id}`)) : a === 'lama' ? LAMAFARBEN.map(f => f.id) : ['']) { const f = 'public/' + tierbild({ art: a, variante: v }); assert.ok(existsSync(new URL('../' + f, import.meta.url)), 'Bild fehlt: ' + f); }
  const regeln = lies('firestore.rules'); assert.ok(regeln.includes(`"${TIERFORM.source}"`), 'firestore.rules prüft eine andere Form als der Code'); assert.ok(regeln.includes(`v.size() <= ${TIER_MAX}`));
});
