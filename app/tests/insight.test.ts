import { test } from 'node:test';
import assert from 'node:assert/strict';
import type { Effort } from '../src/lib/adapt.ts';
import { dayOf, noon, plus, type Ride } from '../src/lib/coach.ts';
import { calendar, curve, efficiency, findings, ftpTests, ftpTrend, proven, repeats, spell, streaks, totals, weekdays, weeks, within } from '../src/lib/insight.ts';
import { sample } from '../src/lib/sample.ts';
const T = '2027-01-31', ride = (back: number, x: Partial<Ride> = {}): Ride => ({ id: 'r' + back + (x.name ?? ''), start: noon(plus(T, -back)), sport: 'bike', name: 'x', dur: 3600, tss: 50, np: 150, best: {}, dist: 30000, up: 100, ...x }), many = (n: number, gap: number, x: Partial<Ride> = {}, off = 0) => Array.from({ length: n }, (_, i) => ride(off + i * gap, x));
const ids = (l: Ride[], e: Record<string, Effort> = {}, ftp = 200, days = 91) => findings(l, e, T, days, ftp, 190).map(f => f.id);

test('Zeitraum: heute zählt mit, der Zeitraum davor schließt lückenlos an', () => {
  const l = many(60, 1); assert.equal(within(l, T, 28).length, 28); assert.equal(within(l, T, 28, 28).length, 28); assert.equal(new Set([...within(l, T, 28), ...within(l, T, 28, 28)]).size, 56);
});
test('Leistungskurve und belegte FTP', () => {
  const l = [ride(1, { best: { 5: 700, 1200: 210 } }), ride(5, { best: { 5: 650, 300: 260, 1200: 220 } }), ride(2, { sport: 'run', best: { 5: 999 } })]; assert.deepEqual(curve(l).map(p => [p.s, p.w]), [[5, 700], [300, 260], [1200, 220]]); assert.equal(curve(l)[1].ride.id, 'r5');
  assert.equal(proven(ride(0, { best: { 1200: 200 } })), 190); assert.equal(proven(ride(0, { best: { 1200: 200, 3600: 195 } })), 195); assert.equal(proven(ride(0, { testResult: { kind: 'ramp', w: 230 } })), 230); assert.equal(proven(ride(0, { testResult: { kind: 'min5', w: 400 } })), 0);
  const t = ftpTrend([ride(60, { best: { 1200: 200 } }), ride(3, { best: { 1200: 240 } })], T, 91); assert.equal(t.at(-1)!.w, 228); assert.equal(t.at(-1)!.d, T); assert.equal(t.find(x => x.d === plus(T, -49))!.w, 190); assert.ok(!t.some(x => x.d === plus(T, -14)), 'nach sechs Wochen ohne Beleg eine Lücke'); assert.equal(ftpTests([ride(3, { testResult: { kind: 'min20', w: 210 } }), ride(9, { testResult: { kind: 'sprint', w: 900 } })]).length, 1);
});
test('Watt bei gleichem Puls: unabhängig davon, wie hart gefahren wurde', () => {
  const l = many(18, 5), hr = (w: number, f: number) => (.35 + .55 * w / f) * 190, same = Object.fromEntries(l.map((r, i) => { const w = 110 + i % 6 * 12; return [r.id, { at: r.start, w, hr: Math.round(hr(w, 200)), n: 20 }]; })), e = efficiency(l, same, T, 91, 200, 190)!; assert.ok(Math.abs(e.gain!) <= 2, String(e.gain)); assert.equal(e.pts.length, 18); assert.ok(e.pts.every((p, i) => !i || p.d > e.pts[i - 1].d));
  const up = Object.fromEntries(l.map((r, i) => [r.id, { at: r.start, w: 140, hr: Math.round(hr(140, 230 - i * 2.5)), n: 20 }])); assert.ok(efficiency(l, up, T, 91, 200, 190)!.gain! >= 8); assert.ok(ids(l, up).includes('puls')); assert.equal(efficiency(l, {}, T, 91, 200, 190), null); assert.equal(efficiency(l.slice(0, 5), same, T, 91, 200, 190)!.gain, null, 'fünf Werte sind zu wenig für eine Aussage');
});
test('Wochen, Kalender, Serie und Wochentage', () => {
  const l = [ride(0), ride(1, { sport: 'run', dist: 8000, tss: 0 }), ride(8, { zones: [600, 600, 600, 0, 600, 600, 600] })], w = weeks(l, T, 3); assert.deepEqual(w.map(x => x.from), ['2027-01-11', '2027-01-18', '2027-01-25']); assert.deepEqual([w[2].bike.n, w[2].run.dist, w[1].bike.n], [1, 8000, 1]); assert.deepEqual(w[1].mix, [1200, 1200, 1200]); assert.equal(totals(l).dist, 68000);
  const c = calendar(l, '2027-01-28'); assert.equal(c.length, 371); assert.equal(c.at(-1)!.d, T); assert.equal(c.at(-1)!.level, -1, 'Zukunft'); assert.equal(calendar(l, T).at(-1)!.level, 3); assert.equal(calendar(l, T).at(-3)!.level, 0);
  assert.deepEqual(streaks(many(5, 7, {}, 7), T), { now: 5, best: 5 }, 'die laufende Woche bricht nichts'); assert.deepEqual(streaks([...many(2, 7), ...many(6, 7, {}, 35)], T), { now: 2, best: 6 }); assert.deepEqual(streaks([], T), { now: 0, best: 0 }); assert.deepEqual(weekdays([ride(0), ride(6), ride(7)]), [1, 0, 0, 0, 0, 0, 2]);
});
test('Vergleich: ganze Strecken nach Zeit, Einheiten nach Watt bei gleichem Puls', () => {
  const route = { key: 'c.berg', name: 'Berg' }, l = [ride(30, { name: 'a', route, done: true, dur: 4000 }), ride(20, { name: 'b', route, done: false, dur: 500 }), ride(10, { name: 'c', route, done: true, dur: 3800 }), ...[40, 25, 5].map(b => ride(b, { workoutId: 'schwelle/fuenf-5' })), ride(3, { workoutId: 'gibts/nicht' })], e = Object.fromEntries(l.map(r => [r.id, { at: r.start, w: 150, hr: Math.round(150 - (r.start - noon(plus(T, -40))) / 864e5 / 5), n: 9 }])), eff = efficiency(l, e, T, 91, 200, 190), x = repeats(l, eff);
  assert.equal(x.length, 2); assert.deepEqual([x[0].kind, x[0].list.length, x[0].gain], ['zeit', 2, 200], 'Abbrüche zählen nicht'); assert.equal(x[1].kind, 'watt'); assert.ok(x[1].gain > 0); assert.equal(repeats(l, null).length, 1);
});
test('Erkenntnisse: nur was die Daten hergeben, Warnungen zuerst', () => {
  assert.deepEqual(ids([]), []); assert.deepEqual(ids([ride(1)]), []); assert.ok(ids([...many(6, 1, { tss: 90 }), ...many(12, 3, {}, 8)]).includes('sprung')); assert.ok(!ids(many(30, 3)).includes('sprung')); assert.ok(ids([ride(4, { best: { 1200: 230 } })]).includes('ftp')); assert.ok(!ids([ride(4, { best: { 1200: 150 } })]).includes('ftp'), 'ruhiges Fahren sagt nichts über zu hohe FTP'); assert.ok(ids(many(3, 1, {}, 20)).includes('pause'));
  const l = [...many(6, 7, { best: { 300: 260 } }), ...many(6, 7, { best: { 300: 240 }, name: 'alt' }, 95)], f = findings(l, {}, T, 91, 300, 190); assert.match(f.find(x => x.id === 'kurve')!.text, /20 mehr/); assert.ok(ids(many(12, 7, { zones: [0, 600, 1500, 1500, 0, 0, 0] })).includes('mitte')); const o = findings([...many(6, 1, { tss: 90, best: { 1200: 250 } }), ...many(12, 3, {}, 8)], {}, T, 91, 200, 190).map(x => x.mood); assert.deepEqual(o, [...o].sort((a, b) => ['achtung', 'gut', 'info'].indexOf(a) - ['achtung', 'gut', 'info'].indexOf(b)));
  assert.deepEqual([5, 60, 120, 1200, 3600].map(spell), ['5 Sekunden', '1 Minute', '2 Minuten', '20 Minuten', '1 Stunde']);
});
test('Beispieljahr füllt jede Auswertung', () => {
  for (let i = 0; i < 7; i++) { const now = noon(plus('2027-01-11', i)), { rides, efforts } = sample(now), t = dayOf(now), e = efficiency(rides, efforts, t, 182, 210, 188)!; assert.ok(rides.length > 120); assert.ok(e.gain! > 0, String(e.gain)); assert.ok(repeats(rides, efficiency(rides, efforts, t, 371, 210, 188)).length >= 5); assert.ok(ftpTrend(rides, t, 182).length > 20); assert.ok(findings(rides, efforts, t, 91, 210, 188).length >= 2); assert.equal(curve(rides).length, 9); assert.ok(new Set(rides.map(r => r.id)).size === rides.length); }
});
