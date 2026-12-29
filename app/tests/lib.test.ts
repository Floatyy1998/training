import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { ascent, at, buildTrack, climbs, decode, encode, length } from '../src/lib/geo.ts';
import { cmdGrade, cmdIncline, cmdPower, cyclingPower, heartRate, indoorBike, treadmill } from '../src/lib/ftms.ts';
import { bestAvg, normalized, rideStep, tss } from '../src/lib/metrics.ts';
import { parseTime, STARTER, totalTime, unfold } from '../src/lib/workouts.ts';
import { tcx } from '../src/lib/tcx.ts';
import { clickPress, gearGrade, ownRatio, RATIOS, WHEEL } from '../src/lib/gears.ts';
const dv = (...b: number[]) => new DataView(Uint8Array.from(b).buffer);
const line = (n: number, g: (i: number) => number) => { let e = 100; return Array.from({ length: n }, (_, i) => { if (i) e += 111.195 * g(i) / 100; return [47 + i * .001, 8, e] as [number, number, number]; }); };

test('konstante 8 % kommen als 8 % heraus', () => { const t = buildTrack(line(60, () => 8)); assert.ok(Math.abs(at(t, 3000).g - 8) < .1); assert.ok(Math.abs(length(t) - 59 * 111.195) < 5); const c = climbs(t); assert.equal(c.length, 1); assert.ok(Math.abs(c[0].avg - 8) < .3); });
test('Kodierung ist umkehrbar', () => { const t = buildTrack(line(200, i => i % 40 < 20 ? 6 : -4)), u = decode(encode(t)); assert.equal(u.d.length, t.d.length); assert.ok(Math.abs(length(u) - length(t)) < 15); assert.ok(Math.abs(ascent(u.ele) - ascent(t.ele)) < 2); assert.ok(Math.abs(at(u, 5000).g - at(t, 5000).g) < 1); });
test('doppelte und kaputte Punkte stören nicht', () => { const p = line(30, () => 3); p.splice(5, 0, p[5], [NaN, 8, 0]); assert.ok(buildTrack(p).d.every(Number.isFinite)); assert.throws(() => buildTrack([[47, 8, 1]])); });
test('Höhenlücken werden gefüllt', () => { const p = line(40, () => 5).map((q, i) => [q[0], q[1], i % 3 ? null : q[2]] as [number, number, number | null]); assert.ok(Math.abs(at(buildTrack(p), 2000).g - 5) < .5); });
test('mitgelieferte Pässe sind plausibel', () => { for (const r of JSON.parse(readFileSync(new URL('../src/lib/classics.json', import.meta.url), 'utf8'))) { const t = decode(r.pts); assert.ok(Math.abs(length(t) - r.len) < r.len * .01, r.name); const most = ['Wandern und Trail', 'Lama-Wanderungen'].includes(r.group) ? 40 : 25; assert.ok(t.g.every(g => Math.abs(g) <= most), r.name); } });
test('Lama-Wanderungen: Zahl, Länder, Länge und Vorschlag fürs Tier', () => {
  const all = JSON.parse(readFileSync(new URL('../src/lib/classics.json', import.meta.url), 'utf8')) as { id: string; name: string; place: string; land: string; group: string; sport: string; len: number; up: number; top: number; pts: string; begleiter?: string }[], own = all.filter(r => r.group === 'Lama-Wanderungen');
  assert.ok(own.length >= 12 && own.length <= 16, String(own.length)); assert.equal(new Set(all.map(r => r.id)).size, all.length); assert.ok(all.every(r => (r.begleiter === 'lama') === own.includes(r) && (own.includes(r) || !('begleiter' in r))));
  const n = (...l: string[]) => own.filter(r => l.includes(r.land)).length; assert.ok(n('Peru') >= 5, 'Peru ' + n('Peru')); assert.ok(n('Peru', 'Bolivien', 'Ecuador', 'Chile', 'Argentinien') > own.length / 2);
  // Die Texte müssen auch mit einem anderen Tier oder ohne stimmen
  for (const r of own) { const t = decode(r.pts), step = t.d.slice(1).map((d, i) => d - t.d[i]); assert.equal(r.sport, 'run', r.id); assert.ok(r.len >= 3000 && r.len <= 8000, r.id + ' ' + r.len); assert.doesNotMatch(r.name + r.place, /lama|alpaka|tier/i, r.id); assert.ok(Math.max(...step) < 600, r.id + ' Lücke'); assert.ok(t.ele.every(e => e > 0 && e < 5100), r.id); }
});
test('Kein Stück der Lama-Wanderungen wird hin und zurück gelaufen', () => {
  for (const r of JSON.parse(readFileSync(new URL('../src/lib/classics.json', import.meta.url), 'utf8')).filter((r: { group: string }) => r.group === 'Lama-Wanderungen')) {
    const t = decode(r.pts), k = Math.cos(t.lat[0] * Math.PI / 180) * 111320, end = length(t), P: number[][] = []; for (let m = 0, i = 0; m <= end; m += 10) { while (i < t.d.length - 2 && t.d[i + 1] < m) i++; const f = (m - t.d[i]) / (t.d[i + 1] - t.d[i] || 1); P.push([(t.lon[i] + (t.lon[i + 1] - t.lon[i]) * f) * k, (t.lat[i] + (t.lat[i + 1] - t.lat[i]) * f) * 111320]); }
    // Start und Ziel dürfen sich treffen, Kehren am Hang auch. Mehr als 60 Meter am Stück dicht am eigenen Weg nicht
    let run = 0, worst = 0; for (let i = 0; i < P.length; i++) { let near = false; for (let j = i + 12; j < P.length - 3 && !near; j++) near = Math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < 4; run = near ? run + 10 : 0; worst = Math.max(worst, run); } assert.ok(worst <= 60, r.id + ' ' + worst + ' m doppelt');
  }
});
test('Physik: 250 W', () => { const run = (g: number, w = 250) => { let v = 0; for (let i = 0; i < 600; i++) v = rideStep(v, w, g, 84, 1); return v * 3.6; }; assert.ok(run(0) > 34 && run(0) < 40, String(run(0))); assert.ok(run(8) > 11 && run(8) < 13.5, String(run(8))); assert.ok(run(-6, 0) > 35); assert.equal(run(5, 0), 0); });
test('KICKR-Paket', () => { const r = indoorBike(dv(0x44, 0, 0x10, 0x0e, 0xb4, 0, 0xfa, 0)); assert.equal(r.w, 250); assert.equal(r.cad, 90); assert.equal(r.v, 10); });
test('Laufband-Paket mit Steigung und Energie', () => { const r = treadmill(dv(0x8c, 0x04, 0xe8, 0x03, 0xd0, 0x07, 0, 0x28, 0, 0, 0, 0x64, 0, 0, 0, 0, 0x2c, 1)); assert.ok(Math.abs(r.v! * 3.6 - 10) < 1e-9); assert.equal(r.dist, 2000); assert.equal(r.incline, 4); assert.equal(r.kcal, 100); assert.equal(r.time, 300); });
test('Trittfrequenz mit Zählerüberlauf', () => { const a = cyclingPower(dv(0x20, 0, 200, 0, 0xff, 0xff, 0, 0xfe), null, 0), b = cyclingPower(dv(0x20, 0, 200, 0, 0, 0, 0xab, 0), a.crank, 700); assert.equal(b.w, 200); assert.ok(b.cad! > 80 && b.cad! < 100, String(b.cad)); });
test('Puls 8 und 16 Bit', () => { assert.equal(heartRate(dv(0, 142)), 142); assert.equal(heartRate(dv(1, 142, 0)), 142); });
test('Steuerbefehle', () => { assert.deepEqual(cmdPower(300), [5, 44, 1]); assert.deepEqual(cmdGrade(8.5), [0x11, 0, 0, 82, 3, 40, 51]); assert.deepEqual(cmdGrade(-2), [0x11, 0, 0, 56, 255, 40, 51]); assert.deepEqual(cmdIncline(4.5), [3, 45, 0]); });
test('Leistungswerte', () => { const w = Array(3600).fill(200); assert.equal(Math.round(normalized(w)), 200); assert.equal(Math.round(tss(3600, 200, 200)), 100); assert.equal(bestAvg([...Array(60).fill(100), ...Array(60).fill(300)], 60), 300); });
test('Trainings', () => { assert.equal(totalTime(unfold(STARTER[0].b)), 600 + 5 * 300 + 300); assert.equal(parseTime('1:30'), 90); assert.equal(parseTime('5'), 300); assert.equal(parseTime('2,5'), 150); assert.equal(parseTime('x'), null); });
test('TCX maskiert Namen', () => assert.ok(tcx({ sport: 'bike', name: 'A<b>&', start: 0, dur: 1, dist: 1, kcal: 1 }, { t: [0], d: [0], v: [1], w: [1], c: [1], g: [0] }, null, null).includes('A&#60;b&#62;&#38;')));
test('Ersatzkachel ist wirklich durchsichtig', async () => {
  const { inflateSync } = await import('node:zlib'), { CLEAR } = await import('../src/lib/imagery.ts');
  const b = Buffer.from(CLEAR), i = b.indexOf('IDAT'); assert.deepEqual([...inflateSync(b.subarray(i + 4, i + 4 + b.readUInt32BE(i - 4)))], [0, 0, 0, 0, 0]);
});
test('Schritte für Apple Health', async () => {
  const { autoUrl, distUrl, handUrl, iso, missing, split } = await import('../src/lib/health.ts');
  assert.equal(missing(5234, 1200), 4034); assert.equal(missing(500, 900), 0); assert.equal(missing(500, NaN), 500); assert.equal(handUrl(4034), 'shortcuts://run-shortcut?name=Rampe%20Schritte&input=text&text=4034');
  const { moving } = await import('../src/lib/parts.ts'), a = Date.UTC(2026, 11, 24, 13, 5, 7); let parts: import('../src/lib/parts.ts').Part[] = [];
  // 5 min gehen, 20 s stehen, 5 min gehen, 15 min Pause, 5 min gehen
  let t = a; const walk = (s: number) => { for (let i = 0; i < s; i++) parts = moving(parts, t += 1000, 1); };
  walk(300); t += 20000; walk(300); const end1 = t; t += 9e5; const from2 = t + 1000; walk(300);
  assert.equal(parts.length, 2); assert.equal(parts[0].bis, end1); assert.equal(parts[1].von, from2);
  const q = JSON.parse(new URL(autoUrl(1000, parts)).searchParams.get('text')!).Abschnitte; assert.deepEqual(q.map((x: { Schritte: number }) => x.Schritte), [667, 333]);
  const w = JSON.parse(new URL(distUrl(2500, parts)).searchParams.get('text')!).Abschnitte; assert.deepEqual(w.map((x: { Schritte: number }) => x.Schritte), [1.667, .833]); assert.equal(w[1].Bis, q[1].Bis);
  assert.match(q[0].Von, /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$/); assert.equal(Date.parse(q[0].Bis), end1); assert.equal(iso(from2), q[1].Von); assert.equal(split(7, [1, 1, 1].map(m => ({ von: a, bis: a, m }))).reduce((s, p) => s + p.Schritte, 0), 7);
});
test('Laufband: Befehle und Tempo am Berg', async () => {
  const { cmdPause, cmdSpeed, cmdStart, cmdStop } = await import('../src/lib/ftms.ts'), { easing, paceStep } = await import('../src/lib/pace.ts');
  assert.deepEqual([cmdStart, cmdStop, cmdPause, cmdSpeed(3.5), cmdSpeed(12)], [[7], [8, 1], [8, 2], [2, 94, 1], [2, 176, 4]]);
  assert.equal(easing(5, 4), .8); assert.equal(easing(-8, 4), 1); assert.equal(easing(30, 6), .5); assert.equal(easing(10, 0), 1);
  // Beschleunigt in Stufen, schießt nie über das Ziel hinaus und kommt genau an
  for (const quick of [true, false]) for (const [from, goal] of [[1, 10], [5, 3.2], [3, 3.1]]) { let v = from; for (let i = 0; i < 60; i++) { const n = paceStep(v, goal, quick); assert.ok(n - v <= 1.001 && Math.max(from, goal) >= n && Math.min(from, goal) <= n); v = n; } assert.equal(v, goal); }
});
test('Kalorien für Apple Health ohne Ruheverbrauch', async () => {
  const { activeKcal, kcalUrl } = await import('../src/lib/health.ts');
  assert.equal(activeKcal(229, 3600, 75), 150); assert.equal(activeKcal(5, 3600, 75), 0); assert.equal(kcalUrl(150), 'shortcuts://run-shortcut?name=Rampe%20Kalorien&input=text&text=150');
});
test('Steile Rampen bleiben steil, Rauschen wird keine Rampe', () => {
  const max = (t: { g: number[] }) => t.g.reduce((m, g) => Math.max(m, g), 0), deg = 1 / 111195;
  // Alle 10 m ein Punkt: 1 km mit 5 %, dann 120 m mit 24 %, dann wieder 5 %
  const ramp = (every: number, noise: number) => { let e = 100; return Array.from({ length: Math.round(2000 / every) + 1 }, (_, i) => { const d = i * every; if (i) e += (d > 1000 && d <= 1120 ? .24 : .05) * every; return [47 + d * deg, 8, e + noise * Math.sin(i * 12.9898) * Math.cos(i * 78.233)] as [number, number, number]; }); };
  assert.ok(max(buildTrack(ramp(10, 0))) > 23, String(max(buildTrack(ramp(10, 0))))); assert.ok(max(buildTrack(ramp(20, .1))) > 21, String(max(buildTrack(ramp(20, .1)))));
  const flat = Array.from({ length: 401 }, (_, i) => [47 + i * 5 * deg, 8, 100 + 2 * Math.sin(i * 12.9898) * Math.cos(i * 78.233)] as [number, number, number]); assert.ok(max(buildTrack(flat)) < 6, String(max(buildTrack(flat))));
  // Lange Strecken behalten 10 m Abstand, auch nach dem Speichern
  const long = Array.from({ length: 4001 }, (_, i) => { const d = i * 20; return [47 + d * deg, 8, 100 + Math.max(0, Math.min(120, d - 40000)) * .24] as [number, number, number]; }), t = decode(encode(buildTrack(long))); assert.ok(max(t) > 20, String(max(t))); assert.ok(encode(buildTrack(long)).length < 90000);
});

test('Zuschauen: Position läuft gleichmäßig weiter, nie rückwärts, und bleibt nah dran', async () => {
  const { glide } = await import('../src/lib/glide.ts');
  // Radfahrer beschleunigt von 5 auf 10 m/s, alle 5 s kommt eine Meldung an
  let real = 0, v = 5, msg = { d: 0, v: 5, t: 0 }, g: { d: number; v: number; t: number } | undefined, worst = 0, back = 0, jump = 0;
  for (let t = 0; t <= 60000; t += 250) {
    if (t) { v = Math.min(10, 5 + t / 8000); real += v * .25; }
    if (t % 5000 === 0) msg = { d: real, v, t };
    const was = g?.d ?? 0; g = glide(g, msg.d + msg.v * (t - msg.t) / 1000, msg.v, t);
    worst = Math.max(worst, Math.abs(g.d - real)); back = Math.min(back, g.d - was); jump = Math.max(jump, g.d - was);
  }
  assert.ok(back >= 0); assert.ok(worst < 8, String(worst)); assert.ok(jump < 5, String(jump));
  assert.equal(glide({ d: 100, v: 3, t: 0 }, 96, 0, 1000).d, 100); // steht: nicht zurückrutschen
  assert.equal(glide({ d: 100, v: 3, t: 0 }, 900, 3, 1000).d, 900); // weit weg: springen
});

test('Geschätzte Zeit bis ins Ziel', async () => {
  const { rideTime, runTime } = await import('../src/lib/eta.ts'), { easing } = await import('../src/lib/pace.ts');
  const flat = buildTrack(line(100, () => 0)), hill = buildTrack(line(200, i => i > 100 ? 8 : 0)), L = length(flat);
  assert.ok(Math.abs(runTime(flat, 0, () => 1.5) - L / 1.5) < 1); assert.ok(Math.abs(runTime(flat, L / 2, () => 1.5) - L / 3) < 1);
  const ease = runTime(hill, 0, g => 1.5 * easing(g, 4)); assert.ok(ease > length(hill) / 1.5 * 1.15 && ease < length(hill) / 1.5 * 1.3, String(ease));
  // Rad: Vorhersage gegen die echte Simulation mit 200 W
  let v = 0, d = 0, s = 0; while (d < length(hill)) { const n = rideStep(v, 200, at(hill, d).g, 84, .25); d += (v + n) / 2 * .25; v = n; s += .25; }
  // Alle Strecken, auch mit wenig Watt am steilen Berg: endlich und schnell genug
  const t0 = Date.now(); let n = 0; for (const r of JSON.parse(readFileSync(new URL('../src/lib/classics.json', import.meta.url), 'utf8'))) { const t = decode(r.pts); for (const w of [25, 200, 400]) { const x = rideTime(t, 0, 0, w, 150); n++; assert.ok(Number.isFinite(x) && x > 0, r.id); } }
  assert.ok((Date.now() - t0) / n < 40, 'zu langsam: ' + (Date.now() - t0) / n + ' ms');
  const guess = rideTime(hill, 0, 0, 200, 84); assert.ok(Math.abs(guess - s) / s < .03, `${guess} statt ${s}`);
});

test('Straßenbilder: eine verwackelte Fahrt fällt ganz weg, auch ihre besten Bilder', async () => {
  const { choose } = await import('../src/lib/streetpick.ts');
  const ride = (seq: string, from: number, q: (i: number) => number) => Array.from({ length: 20 }, (_, i) => ({ id: seq + i, d: from + i * 8, off: 2, dir: 0, pano: false, seq, day: 20000, way: 0, q: q(i) }));
  const got = choose([...ride('schlecht', 0, i => i % 5 ? .3 : .7), ...ride('gut', 160, () => .7)], 320, 20000);
  assert.ok(got.length > 10); assert.ok(got.every(p => p.seq === 'gut'));
});

test('Ort: nächste Straße, Viertel mit der richtigen Stadt, kein Springen an Kreuzungen', async () => {
  const { pick, label } = await import('../src/lib/placepick.ts');
  const dot = (x: number, y = 0): [number, number][][] => [[[x, y]]], place = (cls: string, name: string, m: number, rank = 9) => ({ kind: 'place' as const, cls, name, rank, lines: dot(m) }), street = (name: string, y: number) => ({ kind: 'street' as const, cls: 'minor', name, rank: 9, lines: [[[-500, y], [500, y]]] as [number, number][][] });
  assert.deepEqual(pick([street('A-Straße', 8), street('B-Straße', 14), place('neighbourhood', 'Yanaka', 130), place('city', 'Arakawa', 1700, 8), place('city', 'Tokio', 7000, 1)]), { street: 'A-Straße', area: 'Yanaka, Tokio' });
  assert.equal(pick([street('A-Straße', 8), street('B-Straße', 14)], 'B-Straße').street, 'B-Straße');
  assert.equal(pick([street('Weit weg', 60)]).street, null);
  assert.equal(pick([place('village', 'Trafoi', 1800)]).area, 'bei Trafoi');
  assert.equal(pick([place('city', 'Rom', 900, 1)]).area, 'Rom');
  assert.equal(pick([place('quarter', 'Berlin-Mitte', 300), place('city', 'Berlin', 900, 1)]).area, 'Berlin-Mitte');
  assert.deepEqual(pick([]), { street: null, area: null });
  assert.equal(label({ 'name:latin': 'Yanaka 3', name: '谷中三丁目' }, 'place'), 'Yanaka'); assert.equal(label({ name: '土古里' }, 'sight'), null);
});

test('Herzfrequenzzonen: fünf Stück, lückenlos bis zum Maximum', async () => {
  const { hrZones } = await import('../src/lib/metrics.ts');
  assert.deepEqual(hrZones(190).map(z => [z.lo, z.hi]), [[95, 113], [114, 132], [133, 151], [152, 170], [171, 190]]);
  for (let m = 100; m <= 240; m++) { const z = hrZones(m); assert.equal(z.length, 5); assert.equal(z[4].hi, m); z.forEach((x, i) => { assert.ok(x.lo < x.hi); if (i) assert.equal(x.lo, z[i - 1].hi + 1); }); }
});

test('Zone jetzt und Zeit in jeder Zone', async () => {
  const { zoneAt, zoneTimes } = await import('../src/lib/metrics.ts');
  assert.deepEqual([80, 95, 113, 114, 152, 190, 200].map(h => zoneAt(h, 190)), [0, 1, 1, 2, 4, 5, 5]);
  assert.deepEqual(zoneTimes([0, 10, 20, 30], [80, 120, 0, 175], 45, 190), [10, 0, 10, 0, 0, 15]);
});

test('True Zone 2: Watt aus der FTP, Puls bleibt unter Zone 3', async () => {
  const { floor, guard, stepsOf, watch, zone2, Z2_MAIN } = await import('../src/lib/zone2.ts');
  const st = stepsOf(zone2('bike', 200, 60)); assert.equal(totalTime(st), 3600); assert.equal(st[Z2_MAIN].w, 130); assert.equal(st[Z2_MAIN].name, 'Zone 2');
  const run = (at: (t: number) => number | null, secs: number, k = 1) => { let g = guard(k); for (let t = 0; t < secs; t += .25) g = watch(g, at(t), .25, 132, floor('bike'), true); return g.k; };
  assert.equal(run(() => 120, 1200), 1); // mitten in Zone 2: nichts tun
  assert.ok(run(() => 131, 60) < 1); // nah an Zone 3: leichter
  assert.equal(run(() => 150, 3600), floor('bike')); // nie unter die Grenze
  assert.equal(run(() => 115, 3600, .8), 1); // wieder zurück, nie über den Startwert
  assert.equal(run(() => null, 3600, .8), .8); // ohne Puls bleibt es
  let g = guard(), hr = 95, over = 0; for (let t = 0; t < 3600; t += .25) { hr += (70 + 68 * g.k + 8 * t / 3600 - hr) * .25 / 45; g = watch(g, Math.round(hr), .25, 132, floor('bike'), true); if (t > 600 && hr > 132.5) over++; }
  assert.ok(over === 0 && g.k > .65 && g.k < .85, `${over} ${g.k}`);
});

test('Virtuelle Gänge: gleicher Gang ändert nichts, schwerer Gang braucht mehr Kraft', () => {
  for (const g of [-5, 0, 6, 15]) assert.ok(Math.abs(gearGrade(g, 12, 2.4, 8, 84) - g) < 1e-9);
  const all = RATIOS.map((_, i) => gearGrade(5, i + 1, 2.4, 6, 84)); assert.ok(all.every((x, i) => !i || x > all[i - 1]), all.join());
  assert.ok(gearGrade(10, 1, 2.4, 3, 84) < 4); // leichtester Gang am steilen Berg
  assert.ok(Math.abs(gearGrade(0, 1, 2.4, 0, 84)) < .5);
});
test('Virtuelle Gänge: Leistung am Trainer passt zum Tempo auf der Karte', () => {
  // Mit 80 Umdrehungen im Gang fährt das virtuelle Rad v. Dafür nötige Watt müssen auf der Karte wieder v ergeben, egal welcher Gang echt eingelegt ist
  for (const [grade, gear] of [[0, 14], [4, 9], [10, 3], [-2, 18]]) for (const own of [1.9, 2.4, 3.1]) {
    const v = 80 / 60 * WHEEL * RATIOS[gear - 1], roll = 80 / 60 * WHEEL * own, m = 84, th = Math.atan(gearGrade(grade, gear, own, roll, m) / 100);
    const w = (m * 9.81 * (Math.sin(th) + .004) + .192 * roll * roll) * roll; let x = v; for (let i = 0; i < 900; i++) x = rideStep(x, w / .976, grade, m, 1);
    assert.ok(Math.abs(x - v) < .03 * v, `${grade} % Gang ${gear} echt ${own}: ${x} statt ${v}`);
  }
});
test('Echte Übersetzung und Tasten des Click', () => {
  assert.ok(Math.abs(ownRatio(80 / 60 * WHEEL * 2.4, 80, 150)! - 2.4) < 1e-9); assert.equal(ownRatio(8, 20, 150), null); assert.equal(ownRatio(8, 80, 0), null); assert.equal(ownRatio(null, 80, 150), null);
  const p = (...b: number[]) => clickPress(new DataView(Uint8Array.from(b).buffer));
  assert.deepEqual(p(0x37, 8, 1, 16, 1), { up: false, down: false }); assert.deepEqual(p(0x37, 8, 0, 16, 1), { up: true, down: false }); assert.deepEqual(p(0x37, 8, 1, 16, 0), { up: false, down: true });
  const v2 = (mask: number) => { let n = (~mask) >>> 0; const b: number[] = []; while (n > 127) { b.push(n % 128 + 128); n = Math.floor(n / 128); } return p(0x23, 8, ...b, n); };
  assert.deepEqual(v2(0), { up: false, down: false }); assert.deepEqual(v2(0x1000), { up: true, down: false }); assert.deepEqual(v2(0x20), { up: false, down: true }); assert.deepEqual(v2(0x40), { up: false, down: false });
  assert.equal(p(0x19, 16, 90), null); assert.equal(p(), null);
});

import { climbs as hills, curve, drift, ftpThen, powerZones, splits as kmSplits } from '../src/lib/analysis.ts';
import { aheadOf, frameOf, lanes, pathOf, pose } from '../src/lib/worldgeo.ts';
test('Auswertung: Zonen, beste Leistungen, Drift, Anstiege und Kilometer', () => {
  const t = Array.from({ length: 1500 }, (_, i) => i * 2), w = t.map(x => x < 1500 ? 100 : 250), z = powerZones(t, w, 3000, 200);
  assert.equal(Math.round(z[0].sec), 1500); assert.equal(Math.round(z[5].sec), 1500); assert.equal(z.reduce((a, b) => a + b.sec, 0), 3000);
  const c = curve(t, w, { 5: 260 }); assert.equal(c[0].w, 260); assert.equal(c.find(x => x.sec === 300)!.w, 250); assert.ok(!c.some(x => x.sec === 3600));
  assert.equal(ftpThen(3600, 200, 100), 200); assert.equal(ftpThen(3600, 0, 0), null);
  const hr = t.map(x => x < 1500 ? 120 : 132), flat = t.map(() => 200); assert.ok(Math.abs(drift(t, flat, hr)! - 10) < .2); assert.equal(drift(t.slice(0, 100), flat.slice(0, 100), hr.slice(0, 100)), null);
  const d = t.map(x => x * 5), g = d.map(m => m >= 2000 && m < 4000 ? 6 : 0), h = hills(t, d, g, w); assert.equal(h.length, 1); assert.ok(Math.abs(h[0].pct - 6) < .4 && Math.abs(h[0].len - 2000) < 60 && Math.abs(h[0].vam - 1080) < 60);
  const k = kmSplits(t, d, g, w, hr, 15000); assert.equal(k.length, 15); assert.ok(Math.abs(k[0].sec - 200) < 1); assert.equal(k.filter(x => x.best).length, 1); assert.equal(Math.round(k[14].hr), 132);
});
test('3D-Welt: Strecke, Kurven, Anstiege und Spuren', () => {
  const n = 400, lat: number[] = [], lon: number[] = [], ele: number[] = [], d: number[] = [];
  for (let i = 0; i < n; i++) { const m = i * 5; d.push(m); ele.push(m < 1000 ? 100 : 100 + (m - 1000) * .08); if (m <= 500) { lat.push(50); lon.push(8 + m / 71500); } else { lat.push(50 + (m - 500) / 111320); lon.push(8 + 500 / 71500); } }
  const track = { lat, lon, ele, d } as never, f = frameOf(track), p = pathOf(track, f), q = pose(p, 250);
  assert.ok(Math.abs(p.total - 1995) < 25); assert.ok(q.hx > .95 && Math.abs(q.hz) < .2, 'fährt nach Osten');
  const a = aheadOf(p, 200); assert.ok(a.bend && a.bend.left && a.bend.m > 200 && a.bend.m < 320, JSON.stringify(a.bend)); assert.ok(a.climb && Math.abs(a.climb.in - 800) < 90 && Math.abs(a.climb.pct - 8) < 1, JSON.stringify(a.climb));
  assert.equal(aheadOf(p, 1200).climb!.in, 0);
  const l = lanes([{ id: 'a', d: 100, v: 5 }, { id: 'b', d: 97, v: 9 }, { id: 'c', d: 500, v: 5 }]); assert.equal(l.get('a'), 0); assert.equal(l.get('c'), 0); assert.ok(l.get('b')! > 0, 'der Schnellere schert aus');
});

import { decode as lookDecode, defaultLook, encode as lookEncode, LOOK_MAX, lookOk, PEOPLE, type Look } from '../src/lib/look.ts';
test('Aussehen der Figur: speichern, lesen und Unsinn abweisen', () => {
  const d = defaultLook('#2f5fa8'); assert.equal(d.jersey, '#2f5fa8', 'das Oberteil hat die Profilfarbe'); assert.equal(defaultLook('kaputt').jersey, '#c3cad6');
  assert.equal(defaultLook('#2f5fa8', 'abc').person, defaultLook('#2f5fa8', 'abc').person); assert.ok(new Set(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'].map(s => defaultLook('#2f5fa8', s).person)).size > 2, 'verschiedene Konten bekommen verschiedene Menschen');
  // Jede Kombination übersteht Speichern und Lesen, und der Text passt in die Regel der Datenbank
  const rule = /^1[.][mf][0-9]{2}[.][0-4][0-3][0-9a-f]{2}([.][0-9a-f]{6}){5}$/;
  for (const p of PEOPLE) for (let i = 0; i < 32; i++) {
    const l: Look = { person: p.id, tone: i % 5, pattern: i % 4, long: !!(i & 1), glasses: !!(i & 2), singlet: !!(i & 4), tights: !!(i & 8), cap: !!(i & 16), jersey: '#c8372d', shorts: '#14161b', shoes: '#f4f6f9', head: '#f0c038', accent: '#00ff7f' }, s = lookEncode(l);
    assert.ok(s.length <= LOOK_MAX && rule.test(s) && lookOk(s), s); assert.deepEqual(lookDecode(s, '#2f5fa8'), l);
  }
  // Alles, was nicht genau passt, ergibt die Figur für Unentschlossene
  const good = lookEncode(d);
  for (const bad of [null, undefined, '', 'x', good + '.', good.replace('1.', '2.'), good.replace('m01', 'm99'), good.replace('m01', 'x01'), good.toUpperCase(), good.slice(0, -1), good.replace('.2', '.7'), 'a'.repeat(200)]) { assert.deepEqual(lookDecode(bad, '#2f5fa8'), d, String(bad)); assert.equal(lookOk(bad), false, String(bad)); }
});
