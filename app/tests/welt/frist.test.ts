import test from 'node:test'; import assert from 'node:assert/strict'; import { readFile } from 'node:fs/promises';
import { inFrist } from '../../src/welt/frist.ts';
/** Eine Antwort in drei Schritten, wie Kopf, Inhalt und Auspacken einer Kartenkachel. Jeder Schritt kommt über die Ein- und Ausgabe des Fadens */
const antwort = async () => { for (let i = 0; i < 3; i++) await readFile(new URL(import.meta.url)); return 'Karte'; };
const rechne = (ms: number) => { const bis = performance.now() + ms; while (performance.now() < bis) { /* der Faden baut gerade eine andere Kachel */ } };
const alt = <T>(p: Promise<T>, ms: number) => Promise.race([p, new Promise<false>(ok => setTimeout(() => ok(false), ms))]);
test('So ging die Karte verloren: Die Antwort ist längst da, aber die gewöhnliche Uhr läuft ab, während der Faden rechnet', async () => { const p = alt(antwort(), 600); rechne(1500); assert.equal(await p, false); });
test('Die neue Frist zählt die Rechenzeit nicht mit: Dieselbe Antwort kommt an', async () => { const p = inFrist(antwort(), 600); rechne(1500); assert.equal(await p, 'Karte'); });
test('Auch nach mehreren Rechenpausen hintereinander', async () => { const p = inFrist((async () => { await new Promise(r => setTimeout(r, 100)); return antwort(); })(), 900); for (let i = 0; i < 3; i++) { rechne(700); await new Promise(r => setTimeout(r, 0)); } assert.equal(await p, 'Karte'); });
test('Bleibt die Antwort wirklich aus, läuft die Frist ab', async () => { const t = performance.now(), r = await inFrist(new Promise(() => { /* kommt nie */ }), 400), ms = performance.now() - t; assert.equal(r, false); assert.ok(ms > 380 && ms < 1200, ms + ' ms'); });
test('Ein Fehler zählt als ausgeblieben', async () => assert.equal(await inFrist(Promise.reject(new Error('Netz')), 400), false));
