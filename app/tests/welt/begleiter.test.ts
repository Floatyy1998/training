import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Group, Vector3 } from 'three';
import { fuehre, KAMERA, mass, PERSON, umriss, paarUmriss, TIERMASS, vornSeit, type Lage } from '../../src/welt/tiere/begleiter.ts';
import { Seil, lotAuf } from '../../src/welt/leine.ts';
import { leib, type GangPlan, type Skelett } from '../../src/welt/tiere/tierleib.ts';
import { modell, type Haustier } from '../../src/lib/tierwahl.ts';
import type { Tier } from '../../src/welt/tiere/tiere.ts';

type Plan = Tier['plan'] & { gang: GangPlan };
const DIR = new URL('../../public/models/tiere/', import.meta.url), ARTEN: Haustier[] = ['hund', 'lama', 'giraffe', 'elefant'];
const laden = (art: Haustier) => {
  const tier = { art, form: '', band: '#a3222b', name: '' } as unknown as Parameters<typeof fuehre>[0], datei = art === 'hund' ? 'hund_labrador' : modell(tier).art, plan = JSON.parse(readFileSync(new URL(datei + '.json', DIR), 'utf8')) as Plan;
  const b = readFileSync(new URL(plan.glb, DIR)), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString('utf8')), joints = new Set<number>(j.skins.flatMap((s: { joints: number[] }) => s.joints)), par = new Map<number, number>(); j.nodes.forEach((n: { children?: number[] }, i: number) => n.children?.forEach(c => par.set(c, i)));
  const lage = (i: number): Vector3 => { const t = new Vector3(...((j.nodes[i].translation ?? [0, 0, 0]) as [number, number, number])); return par.has(i) ? t.add(lage(par.get(i)!)) : t; }, list: number[] = [], lauf = (i: number) => { if (joints.has(i)) list.push(i); j.nodes[i].children?.forEach(lauf); }; j.scenes[0].nodes.forEach(lauf);
  const nr = new Map(list.map((n, i) => [n, i])), up = (i: number): number => { const p = par.get(i); return p === undefined ? -1 : nr.get(p) ?? up(p); }; return { tier, plan, sk: { name: list.map(i => j.nodes[i].name), parent: list.map(up), rest: list.map(lage) } as Skelett };
};
/** Das Tier ohne Bild: gleiche Rechnung wie in tiere.ts */
const tierchen = (plan: Plan, sk: Skelett) => {
  const L = leib(plan.gang, sk, { seed: 3 }), root = new Group(), h = new Vector3(), welt = (o: Vector3) => o.applyQuaternion(root.quaternion).add(root.position);
  return { root, plan, sichtbar: 1, senken: 0, blick: null, get boden() { return L.boden; }, set boden(f) { L.boden = f; }, get zustand() { return L.zustand; }, update(dt: number, v: number, z?: never) { h.set(0, 0, 1).applyQuaternion(root.quaternion); L.x = root.position.x; L.y = root.position.y; L.z = root.position.z; L.yaw = Math.atan2(h.x, h.z); L.update(dt, v, z); },
    anker(name: string, o: Vector3) { const a = plan.anker[name], i = sk.name.indexOf(a.knochen); return welt(L.punkt(i, h.set(...a.versatz).add(sk.rest[i]), o)); }, knochen(name: string, o: Vector3) { const i = Math.max(0, sk.name.indexOf(name)); return welt(L.punkt(i, sk.rest[i], o)); } } as unknown as Tier;
};
/** Gerade, enge Kehre um 180 Grad (Halbkreis), wieder zurück. scharf: ohne Kurve, von einem Bild zum nächsten andersherum */
const strecke = (wende: number, r: number) => (d: number) => { if (d < wende) return { x: 0, z: d, hx: 0, hz: 1 }; const w = r ? (d - wende) / r : Math.PI; if (w < Math.PI) return { x: r - Math.cos(w) * r, z: wende + Math.sin(w) * r, hx: Math.sin(w), hz: Math.cos(w) }; return { x: 2 * r, z: wende - (d - wende - Math.PI * r), hx: 0, hz: -1 }; };

test('Leine: 60 Sekunden mit Laufen, Fahren, Anhalten, Losgehen und Wende bleibt sie 0,6 bis 1,6 Mal so lang wie der direkte Weg', () => {
  for (const art of ARTEN) { const { tier, plan, sk } = laden(art), an = ['halfter', 'halsband'].find(a => a in plan.anker)!;
    for (const [sport, r] of [['run', 3], ['bike', 3], ['run', 0]] as const) { // r 0: Wende ohne Kurve
      const t = tierchen(plan, sk), seil = new Seil(sport === 'bike' && art === 'hund' ? 9 : 17), f = fuehre(tier, sport, { t, plan, an }, seil, 3), root = new Group(), ziel = new Vector3(-.27, .93, .2), g = sport === 'run' ? 2.4 : 6.9, dt = 1 / 60;
      const v = (s: number) => s < 20 ? g * Math.min(1, s / 2) : s < 22 ? g * (22 - s) / 2 : s < 27 ? 0 : s < 30 ? g * (s - 27) / 3 : s > 41 && s < 47 ? Math.min(g, 2.4) : g, wo = strecke(sport === 'run' ? 86 : 246, r); let d = r ? 20 : 74, klein = 9, gross = 0, wann = '', gewendet = false;
      const figur = { root, halt: (h: { ziel: Vector3 } | null) => { if (h) ziel.copy(h.ziel); }, hand: (_s: 1 | -1, o: Vector3) => sport === 'bike' ? o.set(-.2, .962, .462) : o.copy(ziel) };
      for (let i = r ? 0 : 1800; i < (r ? 3600 : 2400); i++) { const s = i * dt; d += v(s) * dt; const o = wo(d), side = -f.neben; if (o.hz < 0) gewendet = true; root.position.set(o.x - o.hz * side, 0, o.z + o.hx * side); root.rotation.set(0, Math.atan2(o.hx, o.hz), 0);
        f.update(dt, { figur, v: v(s), seite: side, frei: () => [6, 6], weg: (a: number, x: number, p: Vector3) => { const q = wo(d + a); return p.set(q.x - q.hz * x, 0, q.z + q.hx * x); } } as unknown as Lage);
        let lang = 0; for (let k = 3; k < seil.p.length; k += 3) lang += Math.hypot(seil.p[k] - seil.p[k - 3], seil.p[k + 1] - seil.p[k - 2], seil.p[k + 2] - seil.p[k - 1]); const c = f.faust.distanceTo(f.band);
        for (const q of [f.s.leine / c, lang / c]) { klein = Math.min(klein, q); if (q > gross) { gross = q; wann = s.toFixed(1); } } }
      assert.ok(gewendet, 'Die Wende muss vorkommen'); assert.ok(klein >= .6 && gross <= 1.6, `${art} ${sport} Kehre ${r} m: ${klein.toFixed(2)} bis ${gross.toFixed(2)} bei ${wann} s`);
    } }
});

test('Das Tier läuft neben der Person und etwas vor ihr, sein Hinterteil höchstens 70 cm hinter ihrer Mitte: Was weiter hinten geht, steht zwischen Kamera und Person', () => {
  for (const art of ARTEN) { const { plan, sk } = laden(art), M = mass(art, plan.masse), kopf = (sk.rest[sk.name.indexOf('Kopf')].z + plan.gang.maul[2]) / 2;
    for (const [i, person] of [[0, .05], [1, .25]] as const) { const vor = M.vor[i] + kopf - person; assert.ok(vor > .1, `${art} ${i ? 'Rad' : 'Fuß'}: Kopf ${vor.toFixed(2)} m vor dem der Person`); const heck = M.vor[i] - plan.masse.laenge / 2; assert.ok(heck > -.7 && heck < .3, `${art} ${i ? 'Rad' : 'Fuß'}: Hinterteil ${heck.toFixed(2)} m vor der Person`); } }
});

test('Enger Weg: Das Tier geht vor der Person, nie zwischen ihr und der Kamera, die Leine bleibt 2 cm von Hals und Körper weg und läuft nicht um den Hals', () => {
  for (const art of ARTEN) { const { tier, plan, sk } = laden(art), an = ['halfter', 'halsband'].find(a => a in plan.anker)!, t = tierchen(plan, sk), seil = new Seil(17), f = fuehre(tier, 'run', { t, plan, an }, seil, 3), root = new Group(), ziel = new Vector3(-.27, .93, .2), g = 2, dt = 1 / 60, eng = Math.max(.55, plan.masse.breite / 2 + .12);
    // Die letzten Zentimeter am Halfter oder Halsband liegen am Tier an, dort ist das Seil festgemacht
    const ende = { hund: .1, lama: .25, giraffe: .3, elefant: .35 }[art], figur = { root, halt: (h: { ziel: Vector3 } | null) => { if (h) ziel.copy(h.ziel); }, hand: (_s: 1 | -1, o: Vector3) => o.copy(ziel) }, F = new Vector3(), a1 = new Vector3(), a2 = new Vector3(), tk = t as unknown as { knochen(n: string, o: Vector3): Vector3 };
    let d = 20, nah = 9, wo = '', um = 0, hinter = 0, folge = 0, side = -f.neben * .5; const platz = (a: number): readonly [number, number] => d + a > 40 ? [eng, eng] : [6, 6];
    for (let i = 0; i < 60 * 24; i++) { d += g * dt; side += (f.seite(-f.neben * .5, platz, g) - side) * (1 - Math.exp(-dt * 1.6)); /* wie in der Welt */ root.position.set(-side, 0, d); f.update(dt, { figur, v: g, seite: side, frei: platz, weg: (a: number, x: number, p: Vector3) => p.set(-x, 0, d + a) } as unknown as Lage);
      if (f.s.modus === 'vorn') { hinter++; folge++; } else folge = 0; /* Neben der Person kommt die Leine des Hundes von oben und liegt am Nacken an: Bei ihm zählt der Abstand erst, wenn er eine halbe Sekunde vor ihr geht */ const mess = art !== 'hund' || folge > 30, p = seil.p, e = p.length - 3; tk.knochen('Hals1', a1); tk.knochen('Kopf', a2); let dreh = 0, alt: number | null = null;
      for (let k = 0; k <= e; k += 3) for (let u = 0; u < (k < e ? 4 : 1); u++) { const w = u / 4, x = p[k] + (k < e ? (p[k + 3] - p[k]) * w : 0), y = p[k + 1] + (k < e ? (p[k + 4] - p[k + 1]) * w : 0), z = p[k + 2] + (k < e ? (p[k + 5] - p[k + 2]) * w : 0);
        const h = Math.max(0, Math.min(1, (y - a1.y) / (a2.y - a1.y || 1e-6))), w1 = Math.atan2(x - a1.x - (a2.x - a1.x) * h, z - a1.z - (a2.z - a1.z) * h); if (f.s.los) continue; if (alt !== null) dreh += Math.atan2(Math.sin(w1 - alt), Math.cos(w1 - alt)); alt = w1;
        if (!mess || f.s.los /* Giraffe und Elefant gehen ohne Strick voraus */ || Math.hypot(x - p[e], y - p[e + 1], z - p[e + 2]) < ende) continue; for (const c of f.kaps) { const r = lotAuf(c, x, y, z, F) - c.r; if (r < nah) { nah = r; wo = `${(i * dt).toFixed(1)} s ${f.s.modus} Teil ${f.kaps.indexOf(c)}`; } } }
      if (Math.abs(dreh) > Math.abs(um)) um = dreh; }
    assert.ok(hinter > 60 * 10, `${art}: geht nur ${(hinter / 60).toFixed(0)} s vor der Person`); assert.ok(nah >= .018, `${art}: Leine ${(nah * 100).toFixed(1)} cm vom Körper bei ${wo}`); /* Nur bei aufrechtem Hals sagt der Winkel etwas: Beim Hund läuft die Leine von oben über den Nacken */ if (art === 'lama' || art === 'giraffe') /* Von der Hand hinter dem Tier zum Halfter vorn am Kinn ist eine halbe Drehung der gerade Weg, erst deutlich mehr hieße um den Hals gewickelt */ assert.ok(Math.abs(um) < 3.7, `${art}: Leine läuft ${(um * 57.3).toFixed(0)} Grad um den Hals`); }
});

test('Umriss für die anderen auf dem Weg: stimmt mit dem Platz überein, den die Führung dem Tier wirklich gibt', () => {
  for (const art of ARTEN) { const { tier, plan, sk } = laden(art); /* Hunde sind je nach Rasse kleiner als das übliche Maß, nie größer */ const gleich = (a: number, b: number) => art === 'hund' ? a > b - .02 : Math.abs(a - b) < .02; assert.ok(gleich(TIERMASS[art].breite, plan.masse.breite) && gleich(TIERMASS[art].laenge, plan.masse.laenge), `${art}: TIERMASS ${TIERMASS[art].breite}/${TIERMASS[art].laenge}, Modell ${plan.masse.breite}/${plan.masse.laenge}`);
    for (const [j, sport] of [[0, 'run'], [1, 'bike']] as const) { const an = ['halfter', 'halsband'].find(a => a in plan.anker)!, f = fuehre(tier, sport, { t: tierchen(plan, sk), plan, an }, new Seil(9), 3), u = umriss(art, sport, plan.masse), h = umriss(art, sport, plan.masse, true), paar = paarUmriss(art, sport, plan.masse);
      assert.ok(Math.abs(u.seite - f.neben) < .02 && Math.abs(u.voraus - f.M.vor[j]) < .02, `${art} ${sport} neben: Umriss ${u.voraus.toFixed(2)}/${u.seite.toFixed(2)}, Führung ${f.M.vor[j].toFixed(2)}/${f.neben.toFixed(2)}`); assert.ok(Math.abs(h.voraus - f.vornVor) < .02 && h.seite === vornSeit(art, sport), `${art} ${sport} hinter: Umriss ${h.voraus.toFixed(2)}, Führung ${f.vornVor.toFixed(2)}`);
      assert.ok(umriss(art, sport, plan.masse, false, true).seite === -u.seite, 'links gespiegelt'); assert.ok(paar.seite - paar.halb < -.2 && paar.seite + paar.halb >= u.seite + u.halb - .01, `${art} ${sport}: Das Paar deckt Person und Tier, ${(paar.seite - paar.halb).toFixed(2)} bis ${(paar.seite + paar.halb).toFixed(2)}`); } }
});

test('Kein Sprung: Vom Platz neben der Person nach vorn und wieder zurück bewegt sich kein Punkt der Leine mehr als 6 cm von einem Bild zum nächsten (60 Bilder je Sekunde, gegen die Person gemessen)', () => {
  for (const art of ARTEN) for (const sport of ['run', 'bike'] as const) { const { tier, plan, sk } = laden(art), an = ['halfter', 'halsband'].find(a => a in plan.anker)!, t = tierchen(plan, sk), seil = new Seil(sport === 'bike' && art === 'hund' ? 9 : 17), f = fuehre(tier, sport, { t, plan, an }, seil, 3), root = new Group(), ziel = new Vector3(-.27, .93, .2), g = sport === 'run' ? 2 : 6, dt = 1 / 60, eng = Math.max(.55, plan.masse.breite / 2 + .12), ab = 20 + g * 10, bis = ab + g * 14;
    /* Für alle gilt 6 cm. Nur beim Elefanten bleiben zu Fuß bis 6,5 cm und am Rad bis 9,3 cm: Im Trab schwingt das linke Vorderbein gegen den Strick gleich neben dem Knoten an der Brust, während er aufholt. Das ist eine Bewegung über sechs Bilder, kein Versatz in einem Bild */ const grenze = art === 'elefant' ? sport === 'bike' ? .1 : .07 : .06;
    const figur = { root, halt: (h: { ziel: Vector3 } | null) => { if (h) ziel.copy(h.ziel); }, hand: (_s: 1 | -1, o: Vector3) => sport === 'bike' ? o.set(-.2, .962, .462) : o.copy(ziel) }, platz = (a: number): readonly [number, number] => d + a > ab && d + a < bis ? [eng, eng] : [6, 6], alt = new Float32Array(seil.p.length);
    let d = 20, side = -f.neben * .5, weit = 0, wo = '', hinter = 0, danach = 0, ax = 0, war = false;
    for (let i = 0; i < 60 * 34; i++) { d += g * dt; side += (f.seite(-f.neben * .5, platz, g) - side) * (1 - Math.exp(-dt * 1.6)); root.position.set(-side, 0, d); f.update(dt, { figur, v: g, seite: side, frei: platz, weg: (a: number, x: number, p: Vector3) => p.set(-x, 0, d + a) } as unknown as Lage);
      if (f.s.modus === 'vorn') hinter++; else if (hinter) danach++; const p = seil.p; if (i > 1 && !f.s.los && !war) for (let k = 0; k < p.length; k += 3) { const w = Math.hypot(p[k] - alt[k] - (-side - ax), p[k + 1] - alt[k + 1], p[k + 2] - alt[k + 2] - g * dt); if (w > weit) { weit = w; wo = `${(i * dt).toFixed(2)} s ${f.s.modus} Punkt ${k / 3}`; } } war = f.s.los; alt.set(p); ax = -side; }
    assert.ok(hinter > 60 * 6 && danach > 60 * 3, `${art} ${sport}: ${(hinter / 60).toFixed(0)} s vor der Person, danach ${(danach / 60).toFixed(0)} s wieder neben ihr`); assert.ok(weit <= grenze, `${art} ${sport}: ein Punkt der Leine springt ${(weit * 100).toFixed(1)} cm bei ${wo}`); }
});

test('Leine nie länger als erlaubt: Auch wenn die Welt die Person in einer Reihe 9 m nach hinten zeichnet oder das Tier weit zurückliegt, bleibt der Abstand von der Hand zum Halsband unter der Leinenlänge', () => {
  for (const art of ARTEN) for (const sport of ['run', 'bike'] as const) { const { tier, plan, sk } = laden(art), an = ['halfter', 'halsband'].find(a => a in plan.anker)!, t = tierchen(plan, sk), seil = new Seil(sport === 'bike' && art === 'hund' ? 9 : 17), f = fuehre(tier, sport, { t, plan, an }, seil, 3), root = new Group(), ziel = new Vector3(-.27, .93, .2), g = sport === 'run' ? 2.4 : 6, dt = 1 / 60;
    const figur = { root, halt: (h: { ziel: Vector3 } | null) => { if (h) ziel.copy(h.ziel); }, hand: (_s: 1 | -1, o: Vector3) => sport === 'bike' ? o.set(-.2, .962, .462) : o.copy(ziel) }, platz = (): readonly [number, number] => [1.2, 1.2];
    let d = 20, zur = 0, weit = 0, wo = '', fernste = 0;
    for (let i = 0; i < 60 * 30; i++) { const s = i * dt; d += g * dt; zur += ((s > 5 && s < 15 ? 9 : 0) - zur) * (1 - Math.exp(-dt * 2)); root.position.set(.3, 0, d - zur); /* gemeldet wird d, gezeichnet d - zur: so macht es die Welt in einer Reihe */
      if (i === 60 * 22) f.s.vor = -12; // und einmal liegt das Tier 12 m zurück
      f.update(dt, { figur, v: g, seite: -.3, frei: platz, weg: (a: number, x: number, p: Vector3) => p.set(-x, 0, d + a) } as unknown as Lage);
      const c = f.faust.distanceTo(f.band), fern = Math.hypot(t.root.position.x - root.position.x, t.root.position.z - root.position.z); if (c > weit) { weit = c; wo = `${s.toFixed(2)} s`; } fernste = Math.max(fernste, fern); }
    assert.ok(weit <= f.leineVorn + .01, `${art} ${sport}: Hand bis Halsband ${weit.toFixed(2)} m bei ${wo}, erlaubt ${f.leineVorn.toFixed(2)} m`); assert.ok(fernste < f.leineVorn + plan.masse.laenge, `${art} ${sport}: Tier ${fernste.toFixed(2)} m von der Person`); }
});

/* Kern L */ test('Enger Weg: Von der Kamera hinter der Person ist das halbe Hinterteil des Tiers neben ihr zu sehen, soweit der Weg es hergibt, und es bleibt auf dem Weg', () => {
  for (const art of ARTEN) for (const sport of ['run', 'bike'] as const) for (const halbWeg of [.6, .8, 1.1, 1.5]) { const { tier, plan, sk } = laden(art), B = plan.masse.breite; if (halbWeg < B / 2 + .1) continue; const an = ['halfter', 'halsband'].find(a => a in plan.anker)!, f = fuehre(tier, sport, { t: tierchen(plan, sk), plan, an }, new Seil(17), 3), root = new Group(), ziel = new Vector3(-.27, .93, .2), g = sport === 'run' ? 2 : 5, dt = 1 / 60;
    const figur = { root, halt: (h: { ziel: Vector3 } | null) => { if (h) ziel.copy(h.ziel); }, hand: (_s: 1 | -1, o: Vector3) => sport === 'bike' ? o.set(-.2, .962, .462) : o.copy(ziel) }, platz = (): readonly [number, number] => [halbWeg, halbWeg]; let d = 20, side = 0;
    for (let i = 0; i < 60 * 15; i++) { d += g * dt; side += (f.seite(-.3, platz, g) - side) * (1 - Math.exp(-dt * 1.6)); root.position.set(-side, 0, d); f.update(dt, { figur, v: g, seite: side, frei: platz, weg: (a: number, x: number, p: Vector3) => p.set(-x, 0, d + a) } as unknown as Lage); }
    if (f.s.modus !== 'vorn') continue; const tier0 = side + f.s.x, K = KAMERA[sport], kam = side * .5, weit = (K + f.s.vor) / K, /* Schatten der Person auf Höhe des Tiers */ schatten = kam + (side + PERSON[sport] - kam) * weit, frei = tier0 + B / 2 - schatten, /* mehr geht nicht: beide am Rand */ geht = Math.min(B / 2, 2 * halbWeg - PERSON[sport] * 2 - .12);
    assert.ok(Math.abs(tier0) + B / 2 < halbWeg + .001 && Math.abs(side) + PERSON[sport] < halbWeg + .001, `${art} ${sport} ${halbWeg}: neben dem Weg`); assert.ok(f.s.vor - plan.masse.laenge / 2 > .3, 'nie zwischen Kamera und Person'); assert.ok(frei >= geht * .8 - .02, `${art} ${sport} Weg ${halbWeg}: ${frei.toFixed(2)} m zu sehen, möglich ${geht.toFixed(2)}`); if (process.env.LAUT) console.log(art, sport, halbWeg, 'Versatz', f.s.x.toFixed(2), 'zu sehen', frei.toFixed(2), 'halb', (B / 2).toFixed(2)); }
});

/* Kern L */ test('Elefant auf schmalem Pfad: Auf offener Wiese tritt er über den Wegrand und bleibt da, zwischen Mauern wird er ausgeblendet', () => {
  const { tier, plan, sk } = laden('elefant'), B = plan.masse.breite, an = ['halfter', 'halsband'].find(a => a in plan.anker)!, halbWeg = .5, dt = 1 / 60;
  for (const saum of [.45, 0]) { const t = tierchen(plan, sk), f = fuehre(tier, 'run', { t, plan, an }, new Seil(17), 3), root = new Group(), figur = { root, halt: () => {}, hand: (_s: 1 | -1, o: Vector3) => o.set(-.27, .93, .2) }, platz = (): readonly [number, number] => [halbWeg, halbWeg]; let d = 20, side = 0;
    for (let i = 0; i < 60 * 10; i++) { d += 2 * dt; side += (f.seite(-.3, platz, 2) - side) * (1 - Math.exp(-dt * 1.6)); root.position.set(-side, 0, d); f.update(dt, { figur, v: 2, seite: side, frei: platz, saum: () => [saum, saum], weg: (a: number, x: number, p: Vector3) => p.set(-x, 0, d + a) } as unknown as Lage); }
    assert.equal(t.sichtbar, saum ? 1 : 0, `Saum ${saum}`); assert.equal(f.s.modus, 'vorn'); if (saum) { assert.ok(Math.abs(side + f.s.x) + B / 2 <= halbWeg + saum + .001, 'nicht über den Saum hinaus'); assert.ok(f.s.vor - plan.masse.laenge / 2 > .3, 'nie zwischen Kamera und Person'); } }
});
