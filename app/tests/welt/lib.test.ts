import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { ascent, at, buildTrack, climbs, decode, encode, length } from '../../src/lib/geo.ts';
import { cmdGrade, cmdIncline, cmdPower, cyclingPower, heartRate, indoorBike, treadmill, wahooCalm, wahooGrade, wahooOpen, wahooPower, wahooSim } from '../../src/lib/ftms.ts';
import { bestAvg, normalized, rideStep, tss } from '../../src/lib/metrics.ts';
import { ownPlan, parse, parseTime, perSecond, planSteps, totalTime, unfold, wattsAt, type Block, type Step } from '../../src/lib/workouts.ts';
import { tcx } from '../../src/lib/tcx.ts';
import { clickPress, gearGrade, ownRatio, RATIOS, Steady, TRAINER_AIR, WHEEL } from '../../src/lib/gears.ts';
const dv = (...b: number[]) => new DataView(Uint8Array.from(b).buffer);
const line = (n: number, g: (i: number) => number) => { let e = 100; return Array.from({ length: n }, (_, i) => { if (i) e += 111.195 * g(i) / 100; return [47 + i * .001, 8, e] as [number, number, number]; }); };

test('konstante 8 % kommen als 8 % heraus', () => { const t = buildTrack(line(60, () => 8)); assert.ok(Math.abs(at(t, 3000).g - 8) < .1); assert.ok(Math.abs(length(t) - 59 * 111.195) < 5); const c = climbs(t); assert.equal(c.length, 1); assert.ok(Math.abs(c[0].avg - 8) < .3); });
test('Kodierung ist umkehrbar', () => { const t = buildTrack(line(200, i => i % 40 < 20 ? 6 : -4)), u = decode(encode(t)); assert.equal(u.d.length, t.d.length); assert.ok(Math.abs(length(u) - length(t)) < 15); assert.ok(Math.abs(ascent(u.ele) - ascent(t.ele)) < 2); assert.ok(Math.abs(at(u, 5000).g - at(t, 5000).g) < 1); });
test('doppelte und kaputte Punkte stören nicht', () => { const p = line(30, () => 3); p.splice(5, 0, p[5], [NaN, 8, 0]); assert.ok(buildTrack(p).d.every(Number.isFinite)); assert.throws(() => buildTrack([[47, 8, 1]])); });
test('Höhenlücken werden gefüllt', () => { const p = line(40, () => 5).map((q, i) => [q[0], q[1], i % 3 ? null : q[2]] as [number, number, number | null]); assert.ok(Math.abs(at(buildTrack(p), 2000).g - 5) < .5); });
test('mitgelieferte Pässe sind plausibel', () => { for (const r of JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8'))) { const t = decode(r.pts); assert.ok(Math.abs(length(t) - r.len) < r.len * .01, r.name); const most = ['Wandern und Trail', 'Lama-Wanderungen'].includes(r.group) ? 40 : 25; assert.ok(t.g.every(g => Math.abs(g) <= most), r.name); } });
test('Lama-Wanderungen: Zahl, Länder, Länge und Vorschlag fürs Tier', () => {
  const all = JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')) as { id: string; name: string; place: string; land: string; group: string; sport: string; len: number; up: number; top: number; pts: string; begleiter?: string }[], own = all.filter(r => r.group === 'Lama-Wanderungen');
  assert.ok(own.length >= 12 && own.length <= 16, String(own.length)); assert.equal(new Set(all.map(r => r.id)).size, all.length); assert.ok(all.every(r => (r.begleiter === 'lama') === own.includes(r) && (own.includes(r) || !('begleiter' in r))));
  const n = (...l: string[]) => own.filter(r => l.includes(r.land)).length; assert.ok(n('Peru') >= 5, 'Peru ' + n('Peru')); assert.ok(n('Peru', 'Bolivien', 'Ecuador', 'Chile', 'Argentinien') > own.length / 2);
  // Die Texte müssen auch mit einem anderen Tier oder ohne stimmen
  for (const r of own) { const t = decode(r.pts), step = t.d.slice(1).map((d, i) => d - t.d[i]); assert.equal(r.sport, 'run', r.id); assert.ok(r.len >= 3000 && r.len <= 8000, r.id + ' ' + r.len); assert.doesNotMatch(r.name + r.place, /lama|alpaka|tier/i, r.id); assert.ok(Math.max(...step) < 600, r.id + ' Lücke'); assert.ok(t.ele.every(e => e > 0 && e < 5100), r.id); }
});
test('Kein Stück der Lama-Wanderungen wird hin und zurück gelaufen', () => {
  for (const r of JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8')).filter((r: { group: string }) => r.group === 'Lama-Wanderungen')) {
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
test('Trainings', () => { const old: Block[] = [[1, 600, 120, 0, 100], [5, 180, 220, 120, 110], [1, 300, 100, 0, 100]]; assert.equal(totalTime(unfold(old)), 600 + 5 * 300 + 300); assert.ok(!ownPlan(old) && !ownPlan([]) && ownPlan([[1, 600, 125, 0, 100]])); assert.equal(parseTime('1:30'), 90); assert.equal(parseTime('5'), 300); assert.equal(parseTime('2,5'), 150); assert.equal(parseTime('x'), null); });
test('TCX maskiert Namen', () => assert.ok(tcx({ sport: 'bike', name: 'A<b>&', start: 0, dur: 1, dist: 1, kcal: 1 }, { t: [0], d: [0], v: [1], w: [1], c: [1], g: [0] }, null, null).includes('A&#60;b&#62;&#38;')));
test('Ersatzkachel ist wirklich durchsichtig', async () => {
  const { inflateSync } = await import('node:zlib'), { CLEAR } = await import('../../src/lib/imagery.ts');
  const b = Buffer.from(CLEAR), i = b.indexOf('IDAT'); assert.deepEqual([...inflateSync(b.subarray(i + 4, i + 4 + b.readUInt32BE(i - 4)))], [0, 0, 0, 0, 0]);
});
test('Schritte für Apple Health', async () => {
  const { autoUrl, distUrl, handUrl, iso, missing, split } = await import('../../src/lib/health.ts');
  assert.equal(missing(5234, 1200), 4034); assert.equal(missing(500, 900), 0); assert.equal(missing(500, NaN), 500); assert.equal(handUrl(4034), 'shortcuts://run-shortcut?name=Rampe%20Schritte&input=text&text=4034');
  const { moving } = await import('../../src/lib/parts.ts'), a = Date.UTC(2026, 11, 24, 13, 5, 7); let parts: import('../../src/lib/parts.ts').Part[] = [];
  // 5 min gehen, 20 s stehen, 5 min gehen, 15 min Pause, 5 min gehen
  let t = a; const walk = (s: number) => { for (let i = 0; i < s; i++) parts = moving(parts, t += 1000, 1); };
  walk(300); t += 20000; walk(300); const end1 = t; t += 9e5; const from2 = t + 1000; walk(300);
  assert.equal(parts.length, 2); assert.equal(parts[0].bis, end1); assert.equal(parts[1].von, from2);
  const q = JSON.parse(new URL(autoUrl(1000, parts)).searchParams.get('text')!).Abschnitte; assert.deepEqual(q.map((x: { Schritte: number }) => x.Schritte), [667, 333]);
  const w = JSON.parse(new URL(distUrl(2500, parts)).searchParams.get('text')!).Abschnitte; assert.deepEqual(w.map((x: { Schritte: number }) => x.Schritte), [1.667, .833]); assert.equal(w[1].Bis, q[1].Bis); assert.deepEqual(q.map((x: { Dauer: number; Von: string; Bis: string }) => x.Dauer - Math.round((Date.parse(x.Bis) - Date.parse(x.Von)) / 1000)), [0, 0]); assert.ok(q.every((x: { Dauer: number }) => x.Dauer >= 1));
  assert.match(q[0].Von, /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$/); assert.equal(Date.parse(q[0].Bis), end1); assert.equal(iso(from2), q[1].Von); assert.equal(split(7, [1, 1, 1].map(m => ({ von: a, bis: a, m }))).reduce((s, p) => s + p.Schritte, 0), 7);
});
test('Laufband: Befehle und Tempo am Berg', async () => {
  const { cmdPause, cmdSpeed, cmdStart, cmdStop } = await import('../../src/lib/ftms.ts'), { easing, paceStep } = await import('../../src/lib/pace.ts');
  assert.deepEqual([cmdStart, cmdStop, cmdPause, cmdSpeed(3.5), cmdSpeed(12)], [[7], [8, 1], [8, 2], [2, 94, 1], [2, 176, 4]]);
  assert.equal(easing(5, 4), .8); assert.equal(easing(-8, 4), 1); assert.equal(easing(30, 6), .5); assert.equal(easing(10, 0), 1);
  // Beschleunigt in Stufen, schießt nie über das Ziel hinaus und kommt genau an
  for (const quick of [true, false]) for (const [from, goal] of [[1, 10], [5, 3.2], [3, 3.1]]) { let v = from; for (let i = 0; i < 60; i++) { const n = paceStep(v, goal, quick); assert.ok(n - v <= 1.001 && Math.max(from, goal) >= n && Math.min(from, goal) <= n); v = n; } assert.equal(v, goal); }
});
test('Kalorien für Apple Health ohne Ruheverbrauch', async () => {
  const { activeKcal, kcalUrl, kcalAutoUrl } = await import('../../src/lib/health.ts');
  // Mit Abgleich: nach Dauer auf die Abschnitte verteilt, die Summe bleibt genau, Pausen bekommen nichts
  const ab = new URL(kcalAutoUrl(100, [{ von: 0, bis: 600000, m: 5 }, { von: 900000, bis: 1200000, m: 900 }])); assert.equal(ab.searchParams.get('name'), 'Rampe Kalorien Abgleich'); assert.deepEqual(JSON.parse(ab.searchParams.get('text')!).Abschnitte.map((x: { Schritte: number }) => x.Schritte), [67, 33]);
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
  const { glide } = await import('../../src/lib/glide.ts');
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
  const { rideTime, runTime } = await import('../../src/lib/eta.ts'), { easing } = await import('../../src/lib/pace.ts');
  const flat = buildTrack(line(100, () => 0)), hill = buildTrack(line(200, i => i > 100 ? 8 : 0)), L = length(flat);
  assert.ok(Math.abs(runTime(flat, 0, () => 1.5) - L / 1.5) < 1); assert.ok(Math.abs(runTime(flat, L / 2, () => 1.5) - L / 3) < 1);
  const ease = runTime(hill, 0, g => 1.5 * easing(g, 4)); assert.ok(ease > length(hill) / 1.5 * 1.15 && ease < length(hill) / 1.5 * 1.3, String(ease));
  // Rad: Vorhersage gegen die echte Simulation mit 200 W
  let v = 0, d = 0, s = 0; while (d < length(hill)) { const n = rideStep(v, 200, at(hill, d).g, 84, .25); d += (v + n) / 2 * .25; v = n; s += .25; }
  // Alle Strecken, auch mit wenig Watt am steilen Berg: endlich und schnell genug
  const t0 = Date.now(); let n = 0; for (const r of JSON.parse(readFileSync(new URL('../../src/lib/classics.json', import.meta.url), 'utf8'))) { const t = decode(r.pts); for (const w of [25, 200, 400]) { const x = rideTime(t, 0, 0, w, 150); n++; assert.ok(Number.isFinite(x) && x > 0, r.id); } }
  assert.ok((Date.now() - t0) / n < 40, 'zu langsam: ' + (Date.now() - t0) / n + ' ms');
  const guess = rideTime(hill, 0, 0, 200, 84); assert.ok(Math.abs(guess - s) / s < .03, `${guess} statt ${s}`);
});

test('Straßenbilder: eine verwackelte Fahrt fällt ganz weg, auch ihre besten Bilder', async () => {
  const { choose } = await import('../../src/lib/streetpick.ts');
  const ride = (seq: string, from: number, q: (i: number) => number) => Array.from({ length: 20 }, (_, i) => ({ id: seq + i, d: from + i * 8, off: 2, dir: 0, pano: false, seq, day: 20000, way: 0, q: q(i) }));
  const got = choose([...ride('schlecht', 0, i => i % 5 ? .3 : .7), ...ride('gut', 160, () => .7)], 320, 20000);
  assert.ok(got.length > 10); assert.ok(got.every(p => p.seq === 'gut'));
});

test('Ort: nächste Straße, Viertel mit der richtigen Stadt, kein Springen an Kreuzungen', async () => {
  const { pick, label } = await import('../../src/lib/placepick.ts');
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
  const { hrZones } = await import('../../src/lib/metrics.ts');
  assert.deepEqual(hrZones(190).map(z => [z.lo, z.hi]), [[95, 113], [114, 132], [133, 151], [152, 170], [171, 190]]);
  for (let m = 100; m <= 240; m++) { const z = hrZones(m); assert.equal(z.length, 5); assert.equal(z[4].hi, m); z.forEach((x, i) => { assert.ok(x.lo < x.hi); if (i) assert.equal(x.lo, z[i - 1].hi + 1); }); }
});

test('Zone jetzt und Zeit in jeder Zone', async () => {
  const { zoneAt, zoneTimes } = await import('../../src/lib/metrics.ts');
  assert.deepEqual([80, 95, 113, 114, 152, 190, 200].map(h => zoneAt(h, 190)), [0, 1, 1, 2, 4, 5, 5]);
  assert.deepEqual(zoneTimes([0, 10, 20, 30], [80, 120, 0, 175], 45, 190), [10, 0, 10, 0, 0, 15]);
});

test('Zonentraining: Watt aus der FTP, Puls bleibt unter der nächsten Zone', async () => {
  const { fitMinutes, floor, guard, minutesOf, stepsOf, watch, zoneSteps, zoneWorkout } = await import('../../src/lib/zones.ts');
  const st = stepsOf(zoneWorkout(2, 60), 'bike', 200), main = st.find(x => x.hr)!; assert.equal(totalTime(st), 3600); assert.equal(main.w, 130); assert.equal(main.name, 'Zone 2'); assert.equal(main.s, 2700);
  // Jede Zone in jeder Dauer: geht auf, wird mit jeder Zone härter, der Puls regelt nur in der Zone selbst
  let before = 0; for (let n = 1; n <= 5; n++) {
    for (const m of minutesOf(n)) for (const sport of ['bike', 'run'] as const) { const l = zoneSteps(sport, 200, n, m); assert.equal(totalTime(l), m * 60, `Zone ${n}, ${m} Min.`); assert.ok(l.every(x => x.s > 0 && x.w > 0 && !!x.hr === x.name.startsWith('Zone'))); assert.ok(!l[0].hr && !l.at(-1)!.hr); assert.ok(l.filter(x => x.hr).reduce((a, x) => a + x.s, 0) >= m * 60 * .28, `Zone ${n}, ${m} Min.`); }
    const w = zoneSteps('bike', 200, n, minutesOf(n)[0]).find(x => x.hr)!.w; assert.ok(w > before); before = w; assert.equal(zoneSteps('run', 200, n, minutesOf(n)[0]).find(x => x.hr)!.w, 100);
  }
  assert.equal(fitMinutes(5, 120), 45); assert.equal(fitMinutes(2, 40), 45); assert.equal(zoneWorkout(4, 90).pulse!.min, 60);
  for (const hi of [113, 132, 151, 170, 190]) {
    const run = (at: (t: number) => number | null, secs: number, k = 1) => { let g = guard(k); for (let t = 0; t < secs; t += .25) g = watch(g, at(t), .25, hi, floor('bike'), true); return g.k; };
    assert.equal(run(() => hi - 12, 1200), 1); // mitten in der Zone: nichts tun
    assert.ok(run(() => hi - 1, 60) < 1); // nah an der Grenze: leichter
    assert.equal(run(() => hi + 18, 3600), floor('bike')); // nie unter die Grenze
    assert.equal(run(() => hi - 17, 3600, .8), 1); // wieder zurück, nie über den Startwert
    assert.equal(run(() => null, 3600, .8), .8); // ohne Puls bleibt es
  }
  let g = guard(), hr = 95, over = 0; for (let t = 0; t < 3600; t += .25) { hr += (70 + 68 * g.k + 8 * t / 3600 - hr) * .25 / 45; g = watch(g, Math.round(hr), .25, 132, floor('bike'), true); if (t > 600 && hr > 132.5) over++; }
  assert.ok(over === 0 && g.k > .65 && g.k < .85, `${over} ${g.k}`);
});

test('Pläne als Text: Rampen, Serien, freie Abschnitte, Stufentest', () => {
  const l = planSteps('10m 45>70, 2x(2x(40s 115, 20s 50), 3m 50), 5m ~112 Alles, 5m 50>40', 200);
  assert.deepEqual(l.map(x => x.s), [600, 40, 20, 40, 20, 180, 40, 20, 40, 20, 180, 300, 300]); assert.deepEqual([l[0].w, l[0].to, l[0].name], [90, 140, 'Einfahren']); assert.equal(l[1].name, 'VO₂max 1 von 2, Serie 1'); assert.equal(l[8].name, 'VO₂max 2 von 2, Serie 2');
  assert.deepEqual([l[2].name, l[2].part], ['Erholung', 3]); assert.deepEqual([l[11].free, l[11].name, l[11].w], [true, 'Alles', 225]); assert.equal(l[12].name, 'Ausfahren');
  // Rampe: beginnt unten, endet oben, nur Fünferschritte
  assert.equal(wattsAt(l[0], 600), 90); assert.equal(wattsAt(l[0], 0), 140); assert.equal(wattsAt(l[0], -3), 140); let was = 90; for (let r = 600; r >= 0; r--) { const w = wattsAt(l[0], r); assert.ok(w === was || w === was + 5); was = w; }
  const sec = perSecond(l); assert.equal(sec.length, totalTime(l)); assert.ok(sec.every(Number.isFinite));
  const r = planSteps('5m 45 Einfahren, @100+20, 5m 40', 200), s = r.filter(x => x.ladder); assert.deepEqual(s.slice(0, 3).map(x => x.w), [100, 120, 140]); assert.ok(s.at(-1)!.w >= 380 && s.every(x => x.s === 60 && x.test));
  for (const bad of ['', '10m', '10 90', '3x(5m 90', '5m 90,', '5m 90 foo)', 'x']) assert.throws(() => parse(bad), bad);
});

test('Sammlung: 10 bis 15 Einheiten je Kategorie, und jede passt hinein', async () => {
  const { CATS, LIBRARY, unitsOf } = await import('../../src/lib/library.ts'); assert.equal(CATS.length, 7); // dazu kommt das Zonentraining
  assert.equal(new Set(LIBRARY.map(u => u.cat + '/' + u.id)).size, LIBRARY.length); assert.equal(new Set(LIBRARY.map(u => u.cat + u.plan)).size, LIBRARY.length);
  const sum = (l: Step[]) => totalTime(l);
  for (const c of CATS) {
    const units = unitsOf(c.id); assert.ok(units.length >= 10 && units.length <= 15, `${c.name}: ${units.length}`); assert.equal(new Set(units.map(u => u.name)).size, units.length, c.name);
    for (const u of units) {
      const n = `${c.name}, ${u.name}`, l = planSteps(u.plan, 200), t = sum(l), pct = (x: Step) => x.pct ?? 0; assert.ok(u.text.length > 20 && l.every(x => x.s > 0 && x.w > 0 && x.w <= 450), n); assert.equal(!!u.test, c.id === 'tests', n);
      if (c.id === 'tests') { assert.ok(l.some(x => x.test), n); assert.ok(l.every(x => !x.test || x.free || x.ladder), n); continue; }
      assert.ok(pct(l[0]) <= 65 && pct(l.at(-1)!) <= 55, n + ': locker anfangen und aufhören');
      if (c.id === 'kurz') { assert.ok(t < 35 * 60, `${n}: ${t / 60}`); continue; }
      // Alles außer Ein- und Ausfahren und Erholung liegt im Bereich der Kategorie. Kurze Spitzen bis 30 Sekunden dürfen darüber
      const core = l.slice(1, -1).filter(x => x.part === 1 && x.s > 30 || x.part === 1 && c.id === 'vo2max'), inside = core.filter(x => pct(x) >= c.pct![0] && pct(x) <= c.pct![1]); assert.deepEqual(core.filter(x => !inside.includes(x)), [], n);
      const need = { grundlage: 45, tempo: 20, sweetspot: 18, schwelle: 18, vo2max: 10 }[c.id as 'tempo'] * 60; assert.ok(sum(inside) >= need, `${n}: ${sum(inside) / 60} Min. im Bereich`); if (c.id === 'grundlage') assert.ok(t >= 3600, n);
    }
  }
});

test('Regler vor dem Start: 100 % ist genau der Plan, sonst ändern sich alle Watt gemeinsam', async () => {
  const { LIBRARY, toWorkout } = await import('../../src/lib/library.ts'), { stepsOf, zoneWorkout } = await import('../../src/lib/zones.ts');
  for (const u of LIBRARY) for (const ftp of [120, 200, 287]) {
    const base = stepsOf(toWorkout(u), 'bike', ftp); assert.deepEqual(stepsOf({ ...toWorkout(u), scale: 100 }, 'bike', ftp), base, u.name);
    for (const scale of [50, 73, 110, 150]) {
      const l = stepsOf({ ...toWorkout(u), scale }, 'bike', ftp), n = `${u.name}, ${scale} %`, rung = l.filter(x => x.ladder);
      if (rung.length) { const by = rung[1].w - rung[0].w; assert.ok(by > 0 && rung.every((x, i) => !i || x.w - rung[i - 1].w === by), n); assert.ok(rung.at(-1)!.w >= ftp * 1.9 - by, n + ': reicht bis ganz oben'); assert.ok(Math.abs(rung[0].w - base.find(x => x.ladder)!.w * scale / 100) <= .5, n); continue; }
      assert.deepEqual(l.map(x => [x.s, x.name, x.part, x.free, x.test]), base.map(x => [x.s, x.name, x.part, x.free, x.test]), n);
      l.forEach((x, i) => { assert.ok(Math.abs(x.w - base[i].w * scale / 100) <= .5 && Number.isInteger(x.w), n); if (x.to !== undefined) { assert.ok(Math.abs(x.to - base[i].to! * scale / 100) <= .5, n); for (const [r, w] of [[x.s, x.w], [0, x.to]]) assert.ok(Math.abs(wattsAt(x, r) - w) <= 2.5, n); } });
    }
  }
  const z = (scale: number | undefined, sport: 'bike' | 'run') => stepsOf({ ...zoneWorkout(2, 60), scale }, sport, 200).map(x => x.w); assert.deepEqual(z(undefined, 'bike'), [90, 110, 130, 90]); assert.deepEqual(z(110, 'bike'), [99, 121, 143, 99]); assert.deepEqual(z(110, 'run'), z(100, 'run'));
  assert.deepEqual(stepsOf({ id: 'x', name: 'x', b: [[2, 60, 205, 60, 100]], scale: 90 }, 'bike', 200).map(x => x.w), [185, 90, 185, 90]);
});

test('Leistungstests auswerten', async () => {
  const { judge } = await import('../../src/lib/results.ts'), flat = (...p: [number, number][]) => p.flatMap(([s, w]) => Array(s).fill(w)), none: number[] = [];
  const ramp = judge('ramp', flat([300, 90], [60, 100], [60, 120], [60, 140], [60, 160], [30, 180], [300, 80]), none, [[300, 570, -1]], 80); assert.equal(ramp.ftp, Math.round((160 * 30 + 180 * 30) / 60 * .75)); assert.equal(ramp.figs[2].v, '1,60');
  assert.equal(judge('ramp', flat([400, 90]), none, [[300, 400, -1]], 80).ftp, undefined);
  assert.equal(judge('min20', flat([600, 100], [1200, 260], [300, 80]), none, [[600, 1800, 3]], 75).ftp, 247); assert.equal(judge('min20', flat([600, 100], [900, 260]), none, [[600, 1500, 3]], 75).ftp, undefined, 'nicht zu Ende gefahren');
  assert.equal(judge('min8', flat([480, 250], [600, 100], [480, 270]), none, [[0, 480, 2], [1080, 1560, 4]], 75).ftp, 243); assert.equal(judge('min8', flat([480, 250], [600, 100]), none, [[0, 480, 2]], 75).ftp, 225);
  assert.equal(judge('min60', flat([3600, 231]), none, [[0, 3600, 2]], 75).ftp, 231); assert.equal(judge('min60', flat([3600, 900]), none, [[0, 3600, 2]], 75).ftp, undefined, 'unsinnig');
  const cp = judge('cp', flat([180, 330], [1800, 90], [720, 270]), none, [[0, 180, 2], [1980, 2700, 4]], 75); assert.equal(cp.figs[0].v, '250'); assert.equal(cp.ftp, undefined); assert.deepEqual(judge('cp', flat([180, 200], [720, 270]), none, [[0, 180, 2], [180, 900, 4]], 75).figs, []);
  assert.equal(judge('min5', flat([300, 300]), none, [[0, 300, 2]], 75).figs[0].v, '300'); assert.equal(judge('min1', flat([60, 480]), none, [[0, 60, 2]], 75).figs[1].v, '6,40'); assert.equal(judge('sprint', flat([5, 700], [285, 90], [3, 100], [5, 812], [7, 300]), none, [[0, 5, 2], [290, 305, 4]], 75).figs[0].v, '812');
  assert.deepEqual(judge('profil', flat([15, 700], [60, 420], [300, 300]), none, [[0, 15, 2], [15, 75, 4], [75, 375, 6]], 75).figs.map(f => f.v), ['700', '420', '300']);
  const beats = [...Array(200).fill(170), 250, ...Array(100).fill(186)]; assert.equal(judge('puls', none, beats, [[0, 301, 2]], 75).hrMax, 186, 'ein einzelner Ausreißer zählt nicht'); assert.equal(judge('puls', none, Array(300).fill(0), [[0, 300, 2]], 75).hrMax, undefined);
});

test('Befehle für den Kanal von Wahoo', () => {
  assert.deepEqual(wahooOpen, [0x20, 0xee, 0xfc]); assert.deepEqual(wahooPower(50), [66, 50, 0]); assert.deepEqual(wahooPower(300), [0x42, 0x2c, 1]);
  assert.deepEqual(wahooGrade(0), [0x46, 0, 0x80]); assert.deepEqual(wahooCalm, [0x47, 0, 0x80]); assert.deepEqual(wahooSim(84), [0x43, 0xd0, 0x20, 40, 0, 0xfe, 1]);
  for (const g of [-6, -.5, 3.4, 12, 20]) { const [, lo, hi] = wahooGrade(g); assert.ok(Math.abs(((lo | hi << 8) / 32768 - 1) * 100 - g) < .01, String(g)); }
});
test('Virtuelle Gänge: gleicher Gang ändert im Stand nichts, schwerer Gang braucht mehr Kraft', () => {
  for (const g of [-5, 0, 6, 15]) assert.ok(Math.abs(gearGrade(g, 12, 2.4, 0, 84) - g) < 1e-9);
  // In Fahrt nimmt der gleiche Gang dem Trainer die Luft ab, die er zu viel rechnet (0,51 statt 0,192)
  assert.ok(Math.abs(Math.sin(Math.atan(gearGrade(0, 12, 2.4, 8, 84) / 100)) + (TRAINER_AIR - .192) * 64 / (84 * 9.81)) < 1e-9);
  const all = RATIOS.map((_, i) => gearGrade(5, i + 1, 2.4, 6, 84)); assert.ok(all.every((x, i) => !i || x > all[i - 1]), all.join());
  assert.ok(gearGrade(10, 1, 2.4, 3, 84) < 4); // leichtester Gang am steilen Berg
  assert.ok(Math.abs(gearGrade(0, 1, 2.4, 0, 84)) < .5);
});
test('Virtuelle Gänge: Leistung am Trainer passt zum Tempo auf der Karte', () => {
  // Mit 80 Umdrehungen im Gang fährt das virtuelle Rad v. Dafür nötige Watt müssen auf der Karte wieder v ergeben, egal welcher Gang echt eingelegt ist
  for (const [grade, gear] of [[0, 14], [4, 9], [10, 3], [-2, 18]]) for (const own of [1.9, 2.4, 3.1]) {
    const v = 80 / 60 * WHEEL * RATIOS[gear - 1], roll = 80 / 60 * WHEEL * own, m = 84, th = Math.atan(gearGrade(grade, gear, own, roll, m) / 100);
    const w = (m * 9.81 * (Math.sin(th) + .004) + TRAINER_AIR * roll * roll) * roll; let x = v; for (let i = 0; i < 900; i++) x = rideStep(x, w / .976, grade, m, 1);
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

import { climbs as hills, curve, drift, ftpThen, powerZones, splits as kmSplits } from '../../src/lib/analysis.ts';
import { aheadOf, frameOf, lanes, pathOf, pose } from '../../src/welt/worldgeo.ts';
test('Auswertung: Zonen, beste Leistungen, Drift, Anstiege und Kilometer', () => {
  const t = Array.from({ length: 1500 }, (_, i) => i * 2), w = t.map(x => x < 1500 ? 100 : 250), z = powerZones(t, w, 3000, 200);
  assert.equal(Math.round(z[0].sec), 1500); assert.equal(Math.round(z.at(-1)!.sec), 1500); assert.equal(z.reduce((a, b) => a + b.sec, 0), 3000);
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

import { decode as lookDecode, defaultLook, encode as lookEncode, LOOK_MAX, lookOk, PEOPLE, type Look } from '../../src/lib/look.ts';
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
test('Debug-Modus erkennt selbst, ob ankommt, was ankommen soll', async () => {
  const { Verdict, period } = await import('../../src/lib/verdict.ts');
  type Ride = { art: 'erg' | 'sim'; want: (t: number) => number; w: (t: number, want: number, v: number) => number; cad?: (t: number) => number; secs?: number };
  const noise = (t: number) => 4 * Math.sin(t * 9.7) + 3 * Math.sin(t * 5.3), ride = (r: Ride) => { const c = new Verdict(); for (let t = 0; t < (r.secs ?? 90); t += .25) { const cad = r.cad?.(t) ?? 88 + Math.sin(t), v = cad / 60 * 2.1 * 2.4; c.sample({ t, way: 'X', kind: r.art, want: r.want(t), w: r.w(t, r.want(t), v) + noise(t), cad, v, kg: 84 }); } return c.findings(); };
  const pick = (f: ReturnType<typeof ride>, r: RegExp) => f.find(x => r.test(x.text))!, steps = (t: number) => [1, 4, 7, 2, 5][Math.floor(t / 15) % 5], real = (_: number, g: number, v: number) => v * (84 * 9.81 * (Math.sin(Math.atan(g / 100)) + .004) + .255 * v * v);
  assert.equal(pick(ride({ art: 'sim', want: steps, w: real }), /Steigung/).level, 'ok');
  assert.equal(pick(ride({ art: 'sim', want: steps, w: (t, g, v) => real(t, g, v) * .9 }), /Steigung/).level, 'ok'); // leicht andere Rechnung im Trainer ist kein Fehler
  const drift = (t: number) => steps(t) + .4 * Math.sin(t / 2), uneven = (t: number) => 86 + 2.5 * Math.sin(t / 1.6) + Math.sin(t * 2.1);
  const human = pick(ride({ art: 'sim', want: drift, w: real, cad: uneven }), /Steigung/); assert.equal(human.level, 'ok', human.text); assert.equal(pick(ride({ art: 'sim', want: drift, w: () => 150, cad: uneven }), /Steigung/).level, 'bad');
  const dead = pick(ride({ art: 'sim', want: steps, w: () => 150 }), /Steigung/); assert.equal(dead.level, 'bad'); assert.match(dead.text, /kommen nicht an/);
  assert.match(pick(ride({ art: 'sim', want: steps, w: (t, g, v) => real(t, g / 2, v) }), /Steigung/).text, /zu schwach/);
  assert.equal(pick(ride({ art: 'sim', want: () => 1, w: real }), /Steigung/).level, 'open'); assert.equal(pick(ride({ art: 'sim', want: steps, w: real, cad: () => 0 }), /./)?.level, undefined);
  const calm = pick(ride({ art: 'erg', want: () => 240, w: () => 241 }), /Feste 240/); assert.equal(calm.level, 'ok', calm.text);
  const wave = pick(ride({ art: 'erg', want: () => 240, w: t => 235 + 70 * Math.exp(-(t % 4.2) / 1.2) }), /Feste 240/); assert.equal(wave.level, 'bad'); assert.match(wave.text, /etwa alle 4,[0-5] s/);
  const heavy = pick(ride({ art: 'erg', want: () => 240, w: () => 290 }), /Feste 240/); assert.match(heavy.text, /nicht getroffen: im Schnitt 290/); assert.doesNotMatch(heavy.text, /Treten/);
  assert.match(pick(ride({ art: 'erg', want: () => 240, w: t => 240 + 40 * Math.sin(t), cad: t => 85 + 14 * Math.sin(t) }), /Feste 240/).text, /ungleichmäßigen Treten/);
  assert.equal(pick(ride({ art: 'erg', want: () => 240, w: () => 240, secs: 15 }), /Feste/).level, 'open'); let z = 7; assert.equal(period(Array.from({ length: 400 }, () => (z = z * 48271 % 2147483647) / 2147483647), .25), null);
  const c = new Verdict(); for (let i = 0; i < 3; i++) c.command('X', [5, 240, 0], true, 'mute', 2000); assert.match(c.findings()[0].text, /3 ohne Antwort, 2-mal dieselben Watt erneut/); assert.equal(c.findings()[0].level, 'bad');
});
test('Echte Fahrt auf einem KICKR CORE: Befund und gemessene Übersetzung stimmen', async () => {
  // Sekunden, Soll in % oder Watt, gemessene Watt, U/min, gemeldete km/h. Aus dem Debug-Modus, alle 2 Sekunden ein Wert
  const hill = [[23.2,0.3,1,0,4],[25.2,0.3,19,1,8.8],[27.4,0.7,49,1,12],[29.5,1.1,38,51,13],[31.7,1.2,39,67,12.5],[33.7,1.1,110,72,14.5],[35.7,1.7,114,75,15.5],[37.7,8.2,89,78,14.9],[39.9,16.1,143,74,11.7],[41.9,4,165,63,9.1],[43.9,0.9,139,47,6.6],[46.2,-0.2,98,41,7.3],[48.2,-0.3,105,47,11],[50.2,-0.3,115,52,13.2],[52.2,-0.4,88,61,14.3],[54.4,0.2,67,71,15.2],[56.4,0.5,72,75,15.7],[58.4,0.7,74,78,16.1],[60.4,0.7,79,81,16.3],[62.7,0.7,79,85,16.9],[64.9,1,79,87,16.7],[67.2,0.9,79,86,16.8],[69.2,0.9,77,85,16.3],[71.2,1.2,75,84,16.2],[73.2,1.1,77,84,16],[75.2,2.8,91,84,16.1],[77.4,4.3,116,83,15.6],[79.7,4,155,78,14.7],[81.9,3.7,158,75,14.2],[83.9,3.5,147,73,13.2],[85.9,3.1,122,69,13.4],[87.9,2.3,57,65,7.1],[90.2,1.3,21,32,6.4]];
  const held = [[92.2,150,0,32,5.8],[94.4,150,0,0,5.1],[96.4,150,0,0,0],[98.7,150,0,0,0],[100.9,150,70,83,17.8],[102.9,150,117,88,26.2],[104.9,150,146,83,28.1],[107.2,150,151,84,28.3],[109.2,150,147,80,28.1],[111.2,150,148,78,28.2],[113.4,150,148,77,28.2],[115.4,150,151,77,28.4],[117.4,150,147,77,28.1],[119.4,150,151,75,28.3],[121.7,150,151,78,28.3],[123.7,150,153,80,28.4],[125.7,150,154,95,28.6],[127.7,150,149,103,28.2],[129.7,150,146,96,28],[131.7,150,148,90,28.1],[133.7,150,105,85,25.4],[135.7,230,69,85,17.5],[137.7,230,45,42,11.3],[139.9,230,57,68,14.5],[141.9,230,138,91,27.5],[144.2,230,222,92,32.9],[146.4,230,228,92,33.4],[148.4,230,230,92,33.5],[150.4,230,224,87,33.1],[152.4,230,224,82,33.1],[154.4,230,228,80,33.4],[156.7,230,157,38,28.8]];
  const { Verdict } = await import('../../src/lib/verdict.ts'), c = new Verdict();
  const play = (a: number[][], go: (t: number, r: number[]) => void) => { for (let i = 1; i < a.length; i++) for (let t = a[i - 1][0]; t < a[i][0]; t += .25) { const k = (t - a[i - 1][0]) / (a[i][0] - a[i - 1][0]); go(t, a[i].map((x, j) => j === 1 ? a[i - 1][1] : a[i - 1][j] + (x - a[i - 1][j]) * k)); } };
  play(hill, (t, r) => c.sample({ t, way: 'Wahoo', kind: 'sim', want: r[1], w: r[2], cad: r[3], v: r[4] / 3.6, kg: 84 })); 
  // Laut Mitschnitt kamen die 230 Watt nach 134,4 s. Bei festen Watt meldet er sich nur einmal je Sekunde, die Seite sieht also Stufen
  for (let t = held[0][0]; t < held.at(-1)![0]; t += .25) { const r = held.filter(x => x[0] <= t).at(-1)!; c.sample({ t, way: 'Wahoo', kind: 'erg', want: t < 134.4 ? 150 : 230, w: r[2], cad: r[3], v: r[4] / 3.6, kg: 84 }); }
  const f = c.findings(); for (const x of f) assert.equal(x.level, 'ok', x.text); assert.ok(f.some(x => /Steigung und Gänge kommen an/.test(x.text)) && f.some(x => /Feste 150 Watt getroffen/.test(x.text)), f.map(x => x.text).join('\n'));
  // Früher sprang die gemessene Übersetzung zwischen 1,25 und 1,79. Im eingeschwungenen Teil sind es 1,5 bis 1,6
  const s = new Steady(), q: number[] = []; play(hill, (t, r) => { const x = s.add(t, r[4] / 3.6, r[3], r[2]); if (x !== null) q.push(x); }); assert.ok(q.length > 16 && Math.min(...q) > 1.45 && Math.max(...q) < 1.7, `${q.length}: ${Math.min(...q)} bis ${Math.max(...q)}`);
});
