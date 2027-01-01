import test from 'node:test'; import assert from 'node:assert/strict';
(globalThis as { location?: unknown }).location = { href: 'https://seite.test/' };
const { ersatzFarbe, ersatzNamen, sicher } = await import('../../src/welt/ersatzbild.ts');

test('Ersatznamen: kleine und große Fassung, Himmel in Stufen', () => {
  assert.deepEqual(ersatzNamen('/b/alpen_c.webp'), ['/b/alpen_c_k.webp']); assert.deepEqual(ersatzNamen('/b/alpen_c_k.webp'), ['/b/alpen_c.webp']);
  assert.deepEqual(ersatzNamen('/h/klar-8k.webp'), ['/h/klar-4k.webp', '/h/klar-2k.webp']); assert.deepEqual(ersatzNamen('/h/klar-4k.webp'), ['/h/klar-2k.webp']);
});
test('Neutrale Farben passen zur Art', () => { assert.deepEqual(ersatzFarbe('/b/alpen_n_k.webp'), [128, 128, 255]); assert.deepEqual(ersatzFarbe('/b/alpen_orm.webp'), [255, 230, 0]); assert.deepEqual(ersatzFarbe('/h/klar-g.webp'), [0, 0, 0]); });
test('Zweiter Versuch, dann andere Größe, dann einfarbig, nie ein Fehler', async () => {
  const war = console.warn, meldungen: unknown[][] = []; console.warn = (...a: unknown[]) => { meldungen.push(a); };
  try {
    let mal = 0; assert.equal(await sicher('/b/a_c.webp', async u => { if (!mal++) throw new Error('weg'); return u; }, () => 'leer', 1), '/b/a_c.webp'); assert.equal(meldungen.length, 0);
    assert.equal(await sicher('/b/b_c.webp', async u => { if (!u.includes('_k')) throw new Error('weg'); return u; }, () => 'leer', 1), '/b/b_c_k.webp');
    for (let i = 0; i < 3; i++) assert.equal(await sicher('/b/c_n.webp', async () => { throw new Error('weg'); }, f => f.join() as string, 1), '128,128,255');
    assert.equal(meldungen.length, 2);
  } finally { console.warn = war; }
});
