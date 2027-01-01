// Haus.laden, die Auskunft der Karte über Läden (S. ladenKarte in worldnutzung.ts), an allen Bausätzen: 1 = Laden an der Straße, 0 = keiner, Anteil = so oft, leer = der Bausatz würfelt
import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { baue, plan, sammler, zufall, type Haus } from '../../src/welt/worldkitbau.ts';

const D = new URL('../../public/models/bau/', import.meta.url), lies = (k: string) => plan(JSON.parse(readFileSync(new URL(k + '.json', D), 'utf8')));
const KITS = Object.keys(JSON.parse(readFileSync(new URL('index.json', D), 'utf8')) as object).filter(k => !process.env.BAUSATZ || process.env.BAUSATZ.split(',').includes(k)), N = 40, r = zufall(17);
const HAEUSER: Haus[] = Array.from({ length: N }, (_, i) => { const w = 7 + r() * 11, d = 8 + r() * 5; return { ring: [0, 0, w, 0, w, -d, 0, -d], y: 0, h: 5 + r() * 11, saat: Math.floor(r() * 1e9), stufe: 0, vorn: [w / 2, 5], tief: .3 } as Haus; });
/** Häuser mit Laden, und wie viele davon ihn an der Straßenseite (z nahe 0) haben */
const zaehle = (p: ReturnType<typeof plan>, laden?: number) => { let da = 0, vorn = 0; for (const h of HAEUSER) { const o = sammler(p, [], 'nah'); baue(p, laden === undefined ? h : { ...h, laden }, o); let l = false, v = false; o.teile.forEach((t, i) => { if (p.T[i].rolle !== 'eg' || p.T[i].art !== 'laden' && !/^eg_markt_glas/.test(p.T[i].name) /* Glastür des Supermarkts */) return; for (let k = 0; k < t.length; k += 25) { l = true; if (t[k + 14] > -5) v = true; } }); if (l) da++; if (v) vorn++; } return { da, vorn }; };
for (const k of KITS) test(`Läden ${k}`, () => { const p = lies(k), wuerfelt = zaehle(p), kein = zaehle(p, 0), sicher = zaehle(p, 1), halb = zaehle(p, .5);
  if (!p.laden) { assert.deepEqual([wuerfelt.da, kein.da, sicher.da, halb.da], [0, 0, 0, 0]); return; }
  const zwang = kein.da; /* Bausätze, deren Erdgeschoss nur aus Läden besteht, behalten sie */ console.log(`${k}: leer ${wuerfelt.da}, 0 ${kein.da}, 1 ${sicher.vorn}, 0,5 ${halb.da} von ${N}`);
  const nurLaeden = k === 'gewerbe_markt' /* ein Supermarkt ist im Ganzen ein Laden */ || (p.nach.eg ?? []).every(i => ['laden', 'tuer'].includes(p.T[i].art ?? '')); assert.ok(nurLaeden || zwang === 0, `laden 0: ${zwang} Häuser mit Laden`);
  assert.ok(sicher.vorn >= N * .9, `laden 1: nur ${sicher.vorn} von ${N}`); assert.ok(sicher.vorn >= wuerfelt.vorn); if (!nurLaeden) assert.ok(halb.da >= N * .25 && halb.da <= N * .85, `laden 0,5: ${halb.da} von ${N}`); });
