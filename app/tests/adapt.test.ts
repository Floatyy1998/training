import { test } from 'node:test';
import assert from 'node:assert/strict';
import { adapt, canUndo, clashes, effortOf, judgePulse, move, slots, undo, type Effort } from '../src/lib/adapt.ts';
import { info, makePlan, matchUp, noon, planOk, plus, type FormWord, type Ride, type TrainPlan } from '../src/lib/coach.ts';
import { unitByRef } from '../src/lib/library.ts';
import { sample } from '../src/lib/sample.ts';
const DAY = 864e5, START = '2027-01-04', word = (id: FormWord['id'] = 'gut') => ({ id, name: '', text: '' });
const plan = (days = [0, 60, 0, 60, 0, 90, 0], tests = false) => makePlan({ goal: 'ftp', weeks: 8, start: START, days, level: 1, tests }, noon('2027-01-01'));
const FTP = 200, MAX = 190, usual = (w: number) => (.35 + .55 * w / FTP) * MAX, eff = (d: string, off: number, w = 140): Effort => ({ at: noon(d), w, hr: Math.round(usual(w) + off), n: 20 });
const base: Record<string, Effort> = Object.fromEntries([1, 2, 3, 4].map(i => ['alt' + i, eff(plus(START, -i * 5), 3)]));
const ride = (d: string, ref: string, x: Partial<Ride> = {}): Ride => ({ id: d, start: noon(d), sport: 'bike', name: info(ref).unit.name, dur: info(ref).min * 60, tss: 50, np: 150, best: {}, workoutId: ref, ...x });
const run = (p: TrainPlan, rides: Ride[], e: Record<string, Effort>, today: string, w = word()) => { const m = matchUp(p, rides, today); return adapt(p, p.sessions.map((s, i) => ({ ...s, ...m[i] })), rides, { ...base, ...e }, w, today, FTP, MAX); };

test('Puls bei gleichmäßiger Leistung: nur ruhige Stellen zählen', () => {
  const w = Array(2400).fill(150), h = Array(2400).fill(140); assert.deepEqual(effortOf(w, h, 5), { at: 5, w: 150, hr: 140, n: 69 });
  assert.equal(effortOf(w, Array(2400).fill(0), 1), null, 'ohne Pulsgurt'); assert.equal(effortOf(w.map((_, i) => i % 60 < 30 ? 80 : 250), h, 1), null, 'nur kurze Intervalle'); assert.equal(effortOf(w.slice(0, 400), h.slice(0, 400), 1), null, 'zu kurz');
  // Hoher Puls direkt nach dem Intervall zählt nicht zur Erholung
  const mix = [...Array(900).fill(130), ...Array(600).fill(200), ...Array(900).fill(100)], pulse = mix.map((_, i) => i < 900 ? 130 : i < 1500 ? 170 : i < 1560 ? 165 : 115), e = effortOf(mix, pulse, 1)!; assert.ok(e.w > 125 && e.w < 160 && e.hr < 148, JSON.stringify(e));
  assert.equal(effortOf([...w, ...w, ...w], [...h, ...h, ...Array(2400).fill(175)], 1)!.hr, 140, 'nach 75 Minuten zählt nichts mehr');
});
test('Puls einordnen: am eigenen üblichen Wert, sonst nur grobe Ausreißer', () => {
  const all = Object.values(base), j = (off: number, w = 140) => judgePulse(eff('2027-01-05', off, w), all, FTP, MAX)!; assert.deepEqual([j(3).word, j(8).word, j(12).word, j(19).word, j(-6).word], ['normal', 'normal', 'hoch', 'sehr hoch', 'niedrig']); assert.equal(j(3).by, 0); assert.equal(j(12, 180).word, 'hoch', 'andere Leistung, gleiche Abweichung');
  const one = eff('2027-01-05', 12); assert.equal(judgePulse(one, [one], FTP, MAX)!.word, 'normal'); assert.equal(judgePulse(eff('2027-01-05', 20), [], FTP, MAX)!.word, 'hoch'); assert.equal(judgePulse(one, [one], FTP, null), null, 'ohne Maximalpuls und ohne Vergleich kein Urteil'); assert.equal(judgePulse(eff('2027-01-05', 12), all, FTP, null)!.word, 'hoch', 'der eigene Vergleich reicht');
  assert.equal(judgePulse(eff('2027-06-05', 20), all, FTP, null), null, 'zu alte Werte zählen nicht');
});
test('Verschieben: freie Tage, Tausch und Warnung', () => {
  const p = plan(), [a, b, c] = p.sessions, l = slots(p, a, '2027-01-05', () => false); assert.deepEqual([a.d, b.d, c.d], ['2027-01-05', '2027-01-07', '2027-01-09']);
  assert.deepEqual(l.map(x => x.d), ['2027-01-06', '2027-01-07', '2027-01-08', '2027-01-09', '2027-01-10']); assert.equal(l.filter(x => x.best).length, 1); assert.equal(l[1].swap?.d, b.d); assert.equal(l[0].tight, b.kind === 'hart' && a.kind === 'hart');
  const q = move(p, a, b.d); assert.equal(q.sessions[0].ref, b.ref); assert.equal(q.sessions[1].ref, a.ref); assert.ok(planOk(q)); assert.equal(q.sessions.length, p.sessions.length);
  const late = slots(p, a, '2027-01-08', () => false); assert.ok(late.every(x => x.d >= '2027-01-08' && !x.swap), 'Verpasstes schiebt nichts in die Vergangenheit'); assert.ok(slots(p, c, '2027-01-09', () => false).some(x => x.d === '2027-01-11'), 'am Wochenende auch in die nächste Woche');
  assert.ok(slots(p, a, '2027-01-05', x => x.d === b.d).every(x => x.d !== b.d), 'Gefahrenes bleibt'); const end = p.sessions.at(-1)!; assert.ok(slots(p, end, end.d, () => false).every(x => x.d < plus(START, 56)), 'nicht über das Ende hinaus');
});
test('Verschieben: der beste Tag macht nie zwei harte Tage, wenn es anders geht', () => {
  for (const days of [[0, 60, 0, 60, 0, 90, 0], [60, 60, 0, 60, 60, 120, 0], [45, 0, 45, 0, 45, 0, 90], [60, 60, 60, 60, 60, 60, 60]]) { const p = plan(days, true); for (const s of p.sessions) { const l = slots(p, s, s.d, () => false), best = l.find(x => x.best); if (!l.length) continue; assert.ok(best); if (l.some(x => !x.tight)) assert.equal(best!.tight, false, s.d); for (const x of l) { const q = move(p, s, x.d); assert.equal(new Set(q.sessions.map(y => y.d)).size, p.sessions.length); assert.equal(clashes(q.sessions).length > clashes(p.sessions).length, x.tight); } } }
});
test('Anpassen: hoher Puls macht die nächste harte Einheit locker', () => {
  const p = plan([0, 60, 0, 60, 0, 90, 0]), [a, b] = p.sessions; assert.ok(a.kind === 'hart' && b.kind === 'hart'); const q = run(p, [ride(a.d, a.ref)], { [a.d]: eff(a.d, 13) }, plus(a.d, 1));
  assert.equal(q.changes!.length, 1); assert.equal(q.sessions[1].kind, 'locker'); assert.match(q.changes![0].text, /10 Schläge höher als sonst/); assert.equal(q.sessions.length, p.sessions.length); assert.ok(planOk(q));
  assert.equal(run(q, [ride(a.d, a.ref)], { [a.d]: eff(a.d, 13) }, plus(a.d, 1)), q, 'jedes Training zählt nur einmal'); const back = undo(q, q.changes![0]); assert.deepEqual(back.sessions, p.sessions); assert.ok(canUndo(q, q.changes![0], plus(a.d, 1), () => false)); assert.ok(!canUndo(q, q.changes![0], plus(b.d, 1), () => false));
});
test('Anpassen: sehr hoher Puls gibt einen Ruhetag dazu', () => {
  const p = plan([60, 60, 0, 60, 60, 120, 0]), i = p.sessions.findIndex(s => s.kind === 'hart'), a = p.sessions[i], q = run(p, [ride(a.d, a.ref)], { [a.d]: eff(a.d, 25) }, plus(a.d, 1)); assert.equal(q.sessions.length, p.sessions.length - 1); assert.match(q.changes![0].text, /ganz frei/); assert.deepEqual(undo(q, q.changes![0]).sessions, p.sessions);
});
test('Anpassen: normaler Puls und kein Pulsgurt ändern nichts, Tests bleiben stehen', () => {
  const p = plan(), a = p.sessions[0]; for (const e of [{ [a.d]: eff(a.d, 4) }, {}] as Record<string, Effort>[]) { const q = run(p, [ride(a.d, a.ref)], e, plus(a.d, 1)); assert.deepEqual(q.sessions, p.sessions); assert.equal(q.changes!.length, 0); assert.equal(q.seen, noon(a.d)); }
  const t = plan(undefined, true); for (const s of t.sessions) { const q = run(t, [ride(s.d, s.ref)], { [s.d]: eff(s.d, 30) }, plus(s.d, 1)); assert.deepEqual(q.sessions.filter(x => x.kind === 'test'), t.sessions.filter(x => x.kind === 'test')); assert.ok(q.sessions.every(x => unitByRef(x.ref))); }
});
test('Anpassen: abgebrochene harte Einheit macht die nächste leichter', () => {
  const p = plan(), i = p.sessions.findIndex((s, i) => i > 6 && s.kind === 'hart' && s.ref.startsWith('schwelle')), a = p.sessions[i], next = p.sessions.slice(i + 1).find(s => s.kind === 'hart')!, q = run(p, [ride(a.d, a.ref, { dur: info(a.ref).min * 25 })], {}, plus(a.d, 1)), n = q.sessions.find(s => s.d === next.d)!; assert.ok(info(n.ref).tss < info(next.ref).tss, `${next.ref} ${n.ref}`); assert.equal(n.kind, 'hart'); assert.match(q.changes![0].text, /früher beendet/);
});
test('Anpassen: niedriger Puls macht es härter, aber nur zweimal hintereinander und erholt', () => {
  const p = plan(), [a, b] = p.sessions, rides = [ride(a.d, a.ref), ride(b.d, b.ref)], low = { [a.d]: eff(a.d, -9), [b.d]: eff(b.d, -9) }, today = plus(b.d, 1), next = p.sessions.slice(2).find(s => s.kind === 'hart')!;
  const q = run(p, rides, low, today), n = q.sessions.find(s => s.d === next.d)!; assert.ok(info(n.ref).tss > info(next.ref).tss); assert.ok(info(n.ref).min <= 60); assert.match(q.changes!.at(-1)!.text, /FTP-Test/);
  assert.deepEqual(run(p, rides, low, today, word('muede')).sessions, p.sessions, 'nicht bei Müdigkeit'); assert.deepEqual(run(p, [ride(a.d, a.ref)], { [a.d]: low[a.d] }, plus(a.d, 1)).sessions, p.sessions, 'einmal reicht nicht');
});
test('Anpassen: Altes und Gefahrenes bleibt unberührt', () => {
  const p = plan(), [a, b] = p.sessions, q = run(p, [ride(a.d, a.ref), ride(b.d, b.ref)], { [a.d]: eff(a.d, 25) }, plus(b.d, 1)); assert.deepEqual(q.sessions.slice(0, 2), p.sessions.slice(0, 2)); assert.deepEqual(run(p, [ride(a.d, a.ref)], { [a.d]: eff(a.d, 25) }, plus(a.d, 20)).sessions, p.sessions, 'nach drei Wochen nicht mehr'); assert.equal(run(p, [], {}, a.d), p);
  const s = Array.from({ length: 7 }, (_, i) => sample(noon(plus('2027-03-22', i)))); assert.ok(s.some(x => x.plan.changes?.length), 'das Beispiel zeigt eine Anpassung'); assert.ok(s.every(x => planOk(x.plan))); assert.ok(DAY > 0);
});
