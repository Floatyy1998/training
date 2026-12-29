import { test } from 'node:test';
import assert from 'node:assert/strict';
import { between, dayOf, delay, ease, fitness, formWord, GOALS, info, levelFrom, makePlan, matchUp, mondayOf, noon, planOk, planWatch, plus, spread, weekInfo, weekly, WEEKS, type GoalId, type Level, type Ride, type Wish } from '../src/lib/coach.ts';
import { unitByRef } from '../src/lib/library.ts';
import { powerZones } from '../src/lib/metrics.ts';
import { headline, judge } from '../src/lib/results.ts';
import { sample } from '../src/lib/sample.ts';

const START = '2027-01-04', NOW = noon('2027-01-01'), WEEKS7 = Array.from({ length: 127 }, (_, i) => i + 1), TIMES = [[30, 30, 30, 30, 30, 30, 30], [45, 45, 45, 45, 45, 45, 45], [60, 60, 60, 60, 60, 60, 60], [60, 45, 60, 45, 60, 120, 90], [180, 180, 180, 180, 180, 180, 180], [30, 75, 30, 90, 30, 180, 150]];
/** Alle Ziele, Dauern und Tagekombinationen, Zeiten und Stufen wechseln durch. Jeder Plan wird nur einmal gerechnet */
function* wishes() { let k = 0; for (const g of GOALS) for (const weeks of WEEKS) for (const mask of WEEKS7) for (let j = 0; j < 2; j++) { const n = k++ % TIMES.length, t = TIMES[n], level = (Math.floor(k / 7) % 3) as Level, days = t.map((m, i) => mask >> i & 1 ? m : 0); yield { goal: g.id, weeks, start: START, days, level, tests: true } as Wish; } }
const ALL = [...wishes()].map(w => ({ w, p: makePlan(w, NOW) }));
const say = (w: Wish) => `${w.goal} ${w.weeks} ${w.days} ${w.level}`;
const ride = (d: string, x: Partial<Ride> = {}): Ride => ({ id: d + (x.workoutId ?? ''), start: noon(d), sport: 'bike', name: 'x', dur: 3600, tss: 50, np: 150, best: {}, ...x });

test('Plan: Zeit, Ruhetage und harte Tage stimmen bei jeder Auswahl', () => {
  for (const { w, p } of ALL) {
    const at = p.sessions.map(s => between(START, s.d)), hard = at.filter((_, i) => ['hart', 'test'].includes(p.sessions[i].kind));
    assert.ok(planOk(p) && p.phases.length === w.weeks, say(w)); assert.equal(new Set(at).size, at.length, 'ein Training pro Tag ' + say(w));
    assert.ok(at.every((x, i) => !i || x > at[i - 1]), 'der Reihe nach ' + say(w));
    p.sessions.forEach((s, i) => { assert.ok(info(s.ref).min <= w.days[at[i] % 7], `${s.ref} dauert ${info(s.ref).min} Min. ${say(w)}`); assert.ok(unitByRef(s.ref)); });
    assert.ok(hard.every((x, i) => !i || x - hard[i - 1] >= 2), 'nie zwei harte Tage hintereinander ' + say(w));
    for (let i = 0; i < w.weeks; i++) { const l = weekInfo(p, i).l; assert.ok(l.length <= 6, 'ein Ruhetag ' + say(w)); assert.ok(l.length > 0, 'keine leere Woche ' + say(w)); assert.ok(l.filter(s => s.kind === 'hart').length <= 3); }
  } assert.ok(ALL.length > 7000);
});
test('Plan: Belastung steigt mit Maß, Erholungswochen sind leichter', () => {
  for (const { w, p } of ALL) {
    const load = p.phases.map((_, i) => weekInfo(p, i).tss), first = [150, 300, 500][w.level]; assert.ok(load[0] <= first * 1.35 + 20, `erste Woche ${load[0]} ${say(w)}`);
    let top = Math.max(load[0], load[1] ?? 0); p.phases.forEach((f, i) => { if (i < 2) return; if (f === 'Erholung' || f === 'Abschluss') { const b = Math.max(...load.slice(Math.max(0, i - 3), i)); if (w.days.filter(Boolean).length > 2) assert.ok(f === 'Abschluss' ? load[i] < b : load[i] <= b * .95, `${f} ${load[i]} nach ${b} ${say(w)}`); } else { assert.ok(load[i] <= Math.max(top * 1.35, top + 45, /* weit unter dem, was diese Stufe gewohnt ist */ first * .6), `${load} ${say(w)}`); top = Math.max(top, load[i]); } });
  }
});
test('Plan: gleicher Test am Anfang und am Ende, bei langen Plänen auch dazwischen', () => {
  for (const { w, p } of ALL) {
    const t = p.sessions.filter(s => s.kind === 'test'), most = Math.max(...w.days), can = GOALS.find(g => g.id === w.goal)!.tests.some(r => info(r).min <= most);
    if (!can) { assert.equal(t.length, 0); continue; } assert.equal(new Set(t.map(s => s.ref)).size, 1, say(w)); assert.equal(t.length, w.weeks >= 12 ? 3 : 2, say(w)); assert.ok(between(START, t[0].d) < 7 && between(START, t.at(-1)!.d) >= (w.weeks - 1) * 7, say(w));
  }
  assert.ok(makePlan({ goal: 'ftp', weeks: 8, start: START, days: [60, 0, 60, 0, 60, 0, 0], level: 1, tests: false }, NOW).sessions.every(s => s.kind !== 'test'));
});
test('Plan: harte Einheiten passen zum Ziel', () => {
  const cats: Record<GoalId, RegExp> = { ftp: /^(sweetspot|tempo|schwelle|vo2max|kurz)\//, vo2max: /^(vo2max|sweetspot|schwelle|kurz)\//, grundlage: /^(tempo|sweetspot|kurz)\//, kraft: /kraft|^kurz\/|^vo2max\/(zwoelf-1|sechs-2)|^schwelle\//, sprint: /^(kurz|vo2max|tempo)\//, fit: /^(tempo|sweetspot|schwelle|vo2max|kurz)\// };
  for (const { w, p } of ALL) for (const s of p.sessions) if (s.kind === 'hart') assert.match(s.ref, cats[w.goal], say(w)); else if (s.kind !== 'test') assert.match(s.ref, /^(grundlage|locker)\//);
});
test('Plan: beginnt nie in der Vergangenheit, Zeitumstellung verschiebt nichts', () => {
  const p = makePlan({ goal: 'fit', weeks: 4, start: START, days: [60, 0, 60, 0, 60, 0, 0], level: 1, tests: true }, noon('2027-01-06')); assert.equal(p.sessions[0].d, '2027-01-06');
  assert.equal(plus('2027-03-27', 2), '2027-03-29'); assert.equal(between('2027-03-01', '2027-04-01'), 31); assert.equal(plus('2026-10-24', 2), '2026-10-26'); assert.equal(mondayOf('2027-03-28'), '2027-03-22'); assert.equal(mondayOf('2027-01-04'), '2027-01-04'); assert.equal(dayOf(noon('2026-12-31')), '2026-12-31');
});
test('Plan abgleichen: gleiche Einheit zählt in der ganzen Woche, andere nur am Tag', () => {
  const p = makePlan({ goal: 'ftp', weeks: 4, start: START, days: [0, 60, 0, 60, 0, 90, 0], level: 1, tests: true }, NOW), [a, b, c] = p.sessions;
  const m = matchUp(p, [ride(plus(a.d, 1), { workoutId: a.ref }), ride(b.d), ride('2027-01-10', { sport: 'run' })], '2027-01-12');
  assert.deepEqual(m.slice(0, 4).map(x => x.state), ['fertig', 'anders', 'verpasst', 'heute']); assert.equal(c.d, '2027-01-09'); assert.equal(m[4].state, 'offen');
  assert.equal(matchUp(p, [ride(b.d, { dur: 300 })], b.d)[1].state, 'heute', 'fünf Minuten zählen nicht');
  const twice = matchUp(p, [ride(a.d, { workoutId: a.ref })], '2027-01-12'); assert.equal(twice.filter(x => x.ride).length, 1);
});
test('Plan verschieben: Gefahrenes bleibt, alles andere rückt eine Woche', () => {
  const p = makePlan({ goal: 'ftp', weeks: 8, start: START, days: [0, 60, 0, 60, 0, 90, 0], level: 1, tests: true }, NOW), done = p.sessions.map((_, i) => i < 4), q = delay(p, '2027-01-13', done);
  assert.equal(q.weeks, 9); assert.equal(q.phases[1], 'Pause'); assert.equal(q.sessions.length, p.sessions.length); assert.equal(q.sessions[3].d, p.sessions[3].d); assert.equal(q.sessions[4].d, plus(p.sessions[4].d, 7)); assert.ok(planOk(q)); assert.equal(weekInfo(q, 8).phase, 'Abschluss');
  const early = delay(p, '2026-12-30', []); assert.equal(early.start, '2027-01-11'); assert.equal(early.weeks, 8); assert.equal(delay(p, '2028-01-01', []), p);
});
test('Fitness, Müdigkeit und Form', () => {
  const today = '2027-01-31', l = Array.from({ length: 200 }, (_, i) => ride(plus(today, -i), { tss: 60 })), f = fitness(l, today); assert.equal(f.length, 252); assert.ok(Math.abs(f.at(-1)!.fit - 60) < 1.5 && Math.abs(f.at(-1)!.tired - 60) < .1); assert.equal(formWord(f).id, 'gut');
  assert.equal(formWord(fitness([ride(today)], today)).id, 'neu'); assert.equal(formWord(fitness([], today)).id, 'neu');
  const heavy = fitness([...l, ...Array.from({ length: 5 }, (_, i) => ride(plus(today, -1 - i), { tss: 120 }))], today); assert.equal(formWord(heavy).id, 'muede'); assert.equal(ease({ d: today, ref: 'schwelle/zwei-15', kind: 'hart' }, formWord(heavy)), 'locker/45'); assert.equal(ease({ d: today, ref: 'locker/60', kind: 'locker' }, formWord(heavy)), null);
  assert.equal(formWord(fitness(l.slice(9), today)).id, 'frisch');
});
test('Auswertung: Wochen, Bestwerte, Zonen und Vorauswahl', () => {
  const today = '2027-01-31', l = [ride('2027-01-26', { best: { 300: 250 }, zones: [600, 1200, 0, 0, 1800, 0, 0] }), ride('2026-12-10', { best: { 300: 230 } }), ride('2027-01-30', { dur: 1800, tss: 12 })];
  assert.deepEqual(weekly(l, today, 2).map(w => [w.from, w.n, w.tss]), [['2027-01-18', 0, 0], ['2027-01-25', 2, 62]]);
  const z = spread(l, today); assert.equal(z.rough, true); assert.equal(z.sum, 5400); assert.equal(z.s[0], 600 + 1800); assert.equal(spread([], today).sum, 0);
  assert.equal(levelFrom([], today), null); assert.equal(levelFrom([ride('2027-01-20')], today), 0); assert.equal(levelFrom(Array.from({ length: 12 }, (_, i) => ride(plus('2027-01-24', -i * 2), { id: 'r' + i })), today), 1);
  const p = powerZones([...Array(300).fill(100), ...Array(300).fill(0), ...Array(300).fill(210)], 200); assert.ok(p[0] > 250 && p[4] > 260); assert.ok(p.reduce((x, y) => x + y, 0) <= 600);
});
test('Testwert zum Vergleichen', () => {
  const w = Array(1200).fill(240); assert.equal(headline('min20', judge('min20', w, [], [[0, 1200, 0]], 75)), 228); assert.equal(headline('sprint', judge('sprint', Array(20).fill(1234), [], [[0, 20, 0]], 75)), 1234); assert.equal(headline('min5', judge('min5', w, [], [[0, 300, 0]], 75)), 240);
  assert.equal(headline('min5', judge('min5', w, [], [[0, 100, 0]], 75)), null); assert.equal(headline('puls', judge('puls', w, Array(100).fill(180), [[0, 100, 0]], 75)), null);
});
test('Beispieldaten sind vollständig und liegen nie in der Zukunft', () => {
  for (let i = 0; i < 14; i++) { const now = noon(plus('2027-03-20', i)), { plan, rides } = sample(now), today = dayOf(now); assert.ok(planOk(plan)); assert.ok(rides.length > 40 && rides.every(r => dayOf(r.start) < today && (r.sport === 'run' || r.zones!.length === 7))); const m = matchUp(plan, rides, today); assert.ok(['fertig', 'anders', 'verpasst'].every(s => m.some(x => x.state === s))); assert.notEqual(formWord(fitness(rides, today)).id, 'neu'); }
});

test('Kein Plan im Konto: erst der Server entscheidet, danach lädt die Seite nicht mehr', () => {
  const w = planWatch(); assert.equal(w(false, true, undefined), null); assert.deepEqual(w(false, false, undefined), { plan: null, none: true }); assert.equal(w(false, false, undefined), null);
  const p = ALL[0].p, v = planWatch(); assert.equal(v(true, true, p)?.plan, p); assert.equal(v(true, false, structuredClone(p)), null, 'Bestätigung ändert nichts'); assert.equal(v(false, true, undefined), null, 'ohne Verbindung bleibt der Plan');
  assert.deepEqual(v(true, false, { v: 2 }), { plan: null, none: false });
});
