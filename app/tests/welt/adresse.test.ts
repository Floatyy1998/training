import test from 'node:test'; import assert from 'node:assert/strict';
(globalThis as { location?: unknown }).location = { href: 'https://seite.test/fahren?strecke=x' };
const { fest, hole, holeJson, kamNicht, setzeListe } = await import('../../src/welt/adresse.ts');

test('Ohne Liste bleiben Adressen, wie sie sind', () => assert.equal(fest('/models/bau/alpen_c.webp'), '/models/bau/alpen_c.webp'));
test('Mit Liste steht die Prüfsumme im Namen, alles andere bleibt unberührt', () => {
  setzeListe('models/bau/|alpen_c.webp:1a2b3c4d,alpen.json:aaaa-_bb\nworld/|gras_n.webp:99999999');
  assert.equal(fest('/models/bau/alpen_c.webp'), '/fest/models/bau/alpen_c.1a2b3c4d.webp');
  assert.equal(fest('https://seite.test/models/bau/alpen.json'), 'https://seite.test/fest/models/bau/alpen.aaaa-_bb.json');
  for (const u of ['/models/bau/gibtsnicht.webp', 'https://andere.test/models/bau/alpen_c.webp', 'blob:https://seite.test/123', 'data:image/png;base64,AA', '/fest/models/bau/alpen_c.1a2b3c4d.webp']) assert.equal(fest(u), u);
});
test('Fehlt die feste Datei, kommt die gewöhnliche, und zwar ab dann immer', async () => {
  const gefragt: string[] = [], echt = globalThis.fetch; globalThis.fetch = (async (u: string) => { gefragt.push(u); return new Response('x', { status: u.includes('/fest/') ? 404 : 200 }); }) as typeof fetch;
  try { assert.equal((await hole('/world/gras_n.webp')).status, 200); await hole('/world/gras_n.webp'); } finally { globalThis.fetch = echt; }
  assert.deepEqual(gefragt, ['/fest/world/gras_n.99999999.webp', '/world/gras_n.webp', '/world/gras_n.webp']);
  kamNicht('/fest/models/bau/alpen_c.1a2b3c4d.webp'); assert.equal(fest('/models/bau/alpen_c.webp'), '/models/bau/alpen_c.webp');
});
test('Eine Startseite statt der Datei zählt als fehlend, JSON wird neu versucht', async () => {
  const echt = globalThis.fetch; let mal = 0; globalThis.fetch = (async () => ++mal < 3 ? new Response('<!doctype html>', { headers: { 'content-type': 'text/html; charset=utf-8' } }) : new Response('{"a":1}', { headers: { 'content-type': 'application/json' } })) as typeof fetch;
  try { assert.equal((await hole('/models/typ/gibtsnicht.json')).status, 404); mal = 0; assert.deepEqual(await holeJson('/models/typ/x.json', [1, 1]), { a: 1 }); assert.equal(mal, 3); mal = -99; await assert.rejects(holeJson('/models/typ/y.json', [1, 1]), /404/); } finally { globalThis.fetch = echt; }
});
