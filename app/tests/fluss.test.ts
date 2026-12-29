import { test } from 'node:test'; import assert from 'node:assert/strict';
import { flussart, gewaesserart, type Gewaesser } from '../src/lib/worldfluss.ts';

// Zahlen aus den Kartenkacheln der Strecken, gelesen am 28.12.
const g = (o: Partial<Gewaesser>): Gewaesser => ({ klasse: 'river', m2: 4e5, flussM2: o.klasse && o.klasse !== 'river' ? 0 : o.m2 ?? 4e5, nass: 1500, rand: true, stadt: .5, gebirge: false, stil: 0, lat: 50, lon: 8, hoehe: 100, ...o });
const FAELLE: [string, Partial<Gewaesser>, string][] = [
  ['Rhein in Köln neben einem Hafenbecken: mehr Meter Kanal als Fluss, aber breit', { m2: 248948, nass: 412, lat: 50.94, lon: 6.96, hoehe: 43 }, 'fluss'],
  ['Elbe in Dresden', { m2: 182210, nass: 1289, lat: 51.06, lon: 13.74, hoehe: 111 }, 'fluss'],
  ['Donau in Wien, laut Karte ein See', { klasse: 'lake', m2: 3.2e5, lat: 48.23, lon: 16.42, hoehe: 160 }, 'fluss'],
  ['Themse', { lat: 51.51, lon: -.1, hoehe: 5 }, 'lehmfluss'], ['Tiber', { m2: 1.2e5, lat: 41.9, lon: 12.47, hoehe: 15 }, 'lehmfluss'], ['Nil in Luxor', { m2: 7.5e5, lat: 25.7, lon: 32.64, hoehe: 75 }, 'lehmfluss'],
  ['Salzach', { m2: 1.3e5, lat: 47.8, lon: 13.04, hoehe: 425 }, 'bergfluss'], ['Seine: tief unten in Paris', { lat: 48.86, lon: 2.34, hoehe: 35 }, 'fluss'],
  ['Vierwaldstättersee', { klasse: 'lake', m2: 1177234, nass: 308, lat: 47.05, lon: 8.31, hoehe: 436 }, 'see'],
  ['Phönixsee: die Emscher läuft daneben', { klasse: 'lake', m2: 2.4e5, nass: 0, lat: 51.49, lon: 7.5, hoehe: 120 }, 'flachsee'],
  ['Bergsee', { klasse: 'lake', m2: 4e4, nass: 0, gebirge: true, lat: 46.6, lon: 8.4, hoehe: 2100 }, 'see'], ['Kleiner Teich', { klasse: 'lake', m2: 3000, nass: 0, rand: false }, 'teich'],
  ['Schmaler Kanal in Paris: das Jadegrün gibt es nur in Venedig', { m2: 3e4, nass: 0, lat: 48.87, lon: 2.36 }, 'fluss'], ['Gracht in Amsterdam', { m2: 3e4, nass: 0, stil: 5, lat: 52.37, lon: 4.89, hoehe: 0 }, 'fluss'],
  ['Hafenbecken größer als der Fluss daneben', { klasse: 'dock', m2: 5e5, flussM2: 2e5, nass: 412, lat: 50.94, lon: 6.96, hoehe: 43 }, 'fluss'], ['Flussmündung am offenen Meer', { klasse: 'ocean', m2: 2e6, flussM2: 5e4, nass: 300, stadt: .1 }, 'meer'],
  ['Venedig', { klasse: 'ocean', stil: 2 }, 'kanal'], ['Meer am Dorf', { klasse: 'ocean', stadt: .1 }, 'meer'],
];
for (const [name, o, soll] of FAELLE) test('Gewässer: ' + name, () => assert.equal(gewaesserart(g(o)), soll));
test('Flüsse im Tiefland sind nie türkis: 10 große Flüsse', () => { for (const [la, lo, h] of [[50.94, 6.96, 43], [51.06, 13.74, 111], [51.51, -.1, 5], [48.86, 2.34, 35], [48.23, 16.42, 160], [41.9, 12.47, 15], [25.7, 32.64, 75], [50.09, 14.41, 185], [52.52, 13.4, 34], [47.5, 19.04, 100]]) assert.notEqual(flussart(la, lo, h), 'bergfluss'); });
