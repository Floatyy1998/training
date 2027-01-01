// Freigabe der 3D-Welt je Strecke (weltfreigabe.ts, weltfreigabe.json)
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { hatGute, weltstand, weltstandVon } from '../../src/welt/weltfreigabe.ts';
const lies = (f: string) => JSON.parse(readFileSync(new URL('../../src/' + f, import.meta.url), 'utf8')), tafel: Record<string, string> = lies('welt/weltfreigabe.json'), ids = new Set<string>(lies('lib/classics.json').map((r: { id: string }) => r.id));
test('Jede id der Tafel ist eine mitgelieferte Strecke mit gültigem Stand', () => { for (const [id, s] of Object.entries(tafel)) { assert.ok(ids.has(id), 'unbekannte Strecke: ' + id); assert.ok(['gut', 'vorschau', 'aus'].includes(s), `${id}: ${s}`); } });
test('Was nicht in der Tafel steht, ist Vorschau', () => { assert.equal(weltstand('gibt-es-nicht', false), 'vorschau'); assert.equal(weltstand('constructor', false), 'vorschau'); for (const id of ids) assert.equal(weltstand(id, false), tafel[id] ?? 'vorschau'); });
test('Eigene Strecken sind immer Vorschau, auch wenn sie wie eine mitgelieferte heißen', () => { for (const id of [...Object.keys(tafel), 'florenz']) assert.equal(weltstand(id, true), 'vorschau'); });
test('Schlüssel der App: c.<id> ist mitgeliefert, alles andere hochgeladen', () => { for (const id of ids) assert.equal(weltstandVon('c.' + id), weltstand(id, false)); for (const k of ['local', 'florenz', '', null, undefined]) assert.equal(weltstandVon(k), 'vorschau'); assert.equal(hatGute, Object.values(tafel).includes('gut')); });
