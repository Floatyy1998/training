import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { credited, licensed, SOURCES } from '../src/lib/aerial.ts';

test('jeder Luftbild-Dienst hat Lizenzname und Link', () => {
  for (const s of SOURCES) { assert.ok(s.lic, s.id + ': Lizenzname fehlt'); assert.match(s.link, /^https:\/\//, s.id + ': Link fehlt'); assert.ok(s.land, s.id + ': Land fehlt'); }
});
test('Vermerk und Lizenz ergeben zusammen den vorgeschriebenen Wortlaut, ohne die Lizenz doppelt zu nennen', () => {
  for (const s of SOURCES) { const c = credited(s); assert.ok((c.before + c.lic).startsWith(s.credit), s.id); assert.equal((c.before + c.lic).split(s.lic).length, 2, s.id); }
  assert.deepEqual(licensed(['© basemap.at', '© basemap.at', 'gibt es nicht']).map(c => c.lic), ['CC BY 4.0']);
});
test('jeder CC-BY-Eintrag hat Urheber, Titel, Link und Lizenz', () => {
  const { ccby } = JSON.parse(readFileSync(new URL('../src/lib/quellen.json', import.meta.url), 'utf8'));
  assert.ok(ccby.length);
  for (const e of ccby) for (const k of ['author', 'title', 'link', 'licence', 'licenceLink']) assert.ok(e[k], `${e.title}: ${k} fehlt`);
});
