import assert from 'node:assert/strict';
import { test } from 'node:test';
import { weltadresse, weltdatei } from '../../src/welt/weltquelle.ts';

test('ohne eigenen Server bleibt die Adresse wie bisher', () => {
  assert.equal(weltdatei('models/bau/index.json'), '/models/bau/index.json');
  assert.equal(weltdatei('world/strasse/'), '/world/strasse/');
  assert.equal(weltadresse(undefined, 'abc', 'models/typ/', '/'), '/models/typ/');
  assert.equal(weltadresse('', 'abc', 'models/typ/', '/'), '/models/typ/');
});

test('mit eigenem Server: Fassung davor, keine doppelten Schrägstriche, Schrägstrich am Ende bleibt', () => {
  for (const basis of ['https://example.invalid/rampe', 'https://example.invalid/rampe/']) {
    assert.equal(weltadresse(basis, '0123456789', 'models/bau/', '/'), 'https://example.invalid/rampe/0123456789/models/bau/');
    assert.equal(weltadresse(basis, '0123456789', '/world/env/klar', '/'), 'https://example.invalid/rampe/0123456789/world/env/klar');
  }
});

test('Faden: die mitgegebene Wurzel der App zählt nur ohne eigenen Server', () => {
  const app = 'https://app.invalid/';
  assert.equal(weltdatei('models/bau/alpen.json', app), app + 'models/bau/alpen.json');
  assert.equal(weltadresse('https://example.invalid/rampe', 'f', 'models/bau/alpen.json', app), 'https://example.invalid/rampe/f/models/bau/alpen.json');
});
