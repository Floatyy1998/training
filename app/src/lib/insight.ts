import type { Effort } from './adapt.ts';
import { between, dayOf, mondayOf, plus, zoneSeconds, type Ride } from './coach.ts';
import { unitByRef } from './library.ts';
import type { TestKind } from './workouts.ts';
/** Auswertung vieler Trainings. Jede Funktion beantwortet eine Frage, alles ist reine Rechnung */

const median = (l: number[]) => { const s = [...l].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
/** Trainings in den letzten n Tagen, mit back um so viele Tage zurückgesetzt */
export const within = (rides: Ride[], today: string, n: number, back = 0) => { const to = plus(today, -back), from = plus(to, -n); return rides.filter(r => { const d = dayOf(r.start); return d > from && d <= to; }); };
const bikes = (l: Ride[]) => l.filter(r => r.sport === 'bike');

/** Leistungskurve: höchste Watt für jede Dauer in Sekunden, mit dem Training dazu */
export type Peak = { s: number; w: number; ride: Ride };
export const curve = (rides: Ride[]): Peak[] => { const m = new Map<number, Peak>(); for (const r of bikes(rides)) for (const [k, w] of Object.entries(r.best ?? {})) if (w > (m.get(+k)?.w ?? 0)) m.set(+k, { s: +k, w, ride: r }); return [...m.values()].sort((a, b) => a.s - b.s); };

const FTP_TESTS: TestKind[] = ['ramp', 'min20', 'min8', 'min60'];
/** Welche FTP belegt ein Training? 95 % der besten 20 Minuten, die beste Stunde oder ein FTP-Test. Wer nie voll fährt, belegt weniger, als er kann */
export const proven = (r: Ride) => r.sport === 'bike' ? Math.round(Math.max((r.best?.[1200] ?? 0) * .95, r.best?.[3600] ?? 0, r.testResult && FTP_TESTS.includes(r.testResult.kind) ? r.testResult.w : 0)) : 0;
/** Belegte FTP für jede Woche: das Beste der sechs Wochen davor */
export function ftpTrend(rides: Ride[], today: string, days: number) {
  const l = bikes(rides).map(r => ({ d: dayOf(r.start), w: proven(r) })).filter(x => x.w > 0), n = Math.ceil(days / 7);
  return Array.from({ length: n + 1 }, (_, i) => { const d = plus(today, (i - n) * 7), from = plus(d, -42); return { d, w: l.reduce((m, x) => x.d > from && x.d <= d ? Math.max(m, x.w) : m, 0) }; }).filter(x => x.w > 0);
}
export const ftpTests = (rides: Ride[]) => bikes(rides).filter(r => r.testResult && FTP_TESTS.includes(r.testResult.kind)).map(r => ({ d: dayOf(r.start), w: r.testResult!.w })).sort((a, b) => a.d < b.d ? -1 : 1);

export type Eff = { ref: number; pts: { d: string; w: number; ride: Ride }[]; trend: { d: string; w: number }[]; /** Watt mehr als am Anfang des Zeitraums */ gain: number | null };
/** Wie viel Watt schaffst du bei gleichem Puls? Rechnet jedes Training auf denselben Puls um. Steigt der Wert, wird die Ausdauer besser */
export function efficiency(rides: Ride[], efforts: Record<string, Effort>, today: string, days: number, ftp: number, hrMax: number | null): Eff | null {
  const l = within(bikes(rides), today, days).filter(r => efforts[r.id]).sort((a, b) => a.start - b.start); if (l.length < 3) return null;
  const ref = Math.round(median(l.map(r => efforts[r.id].hr)) / 5) * 5, per = ftp / (.55 * (hrMax ?? 190)), pts = l.map(r => ({ d: dayOf(r.start), w: Math.round(efforts[r.id].w + (ref - efforts[r.id].hr) * per), ride: r }));
  // Ein einzelner Tag schwankt stark, deshalb zählt der mittlere von sieben Werten
  const trend = pts.map((p, i) => ({ d: p.d, w: Math.round(median(pts.slice(Math.max(0, i - 3), i + 4).map(x => x.w))) })), third = Math.floor(pts.length / 3), a = pts.slice(0, third), b = pts.slice(-third);
  return { ref, pts, trend, gain: third >= 3 ? Math.round(median(b.map(x => x.w)) - median(a.map(x => x.w))) : null };
}

export type Mix = { from: string; /** Sekunden ruhig, mittel, hart */ s: [number, number, number] };
export const MIX = ['Ruhig', 'Mittel', 'Hart'];
const three = (z: number[]): [number, number, number] => [z[0] + z[1], z[2] + z[3] + z[4], z[5] + z[6]];
export type Week = { from: string; bike: Totals; run: Totals; mix: [number, number, number] };
export type Totals = { n: number; dur: number; tss: number; dist: number; up: number };
export const totals = (l: Ride[]): Totals => l.reduce((a, r) => ({ n: a.n + 1, dur: a.dur + r.dur, tss: a.tss + (r.tss || 0), dist: a.dist + (r.dist ?? 0), up: a.up + (r.up ?? 0) }), { n: 0, dur: 0, tss: 0, dist: 0, up: 0 });
export function weeks(rides: Ride[], today: string, n: number): Week[] {
  const mo = mondayOf(today), by = new Map<string, Ride[]>(); rides.forEach(r => { const k = mondayOf(dayOf(r.start)); by.set(k, [...by.get(k) ?? [], r]); });
  return Array.from({ length: n }, (_, i) => { const from = plus(mo, (i - n + 1) * 7), l = by.get(from) ?? [], b = bikes(l); return { from, bike: totals(b), run: totals(l.filter(r => r.sport === 'run')), mix: b.reduce((s, r) => { const z = three(zoneSeconds(r).s); return [s[0] + z[0], s[1] + z[1], s[2] + z[2]] as Mix['s']; }, [0, 0, 0] as Mix['s']) }; });
}
/** Ein Jahr als Kalender: Minuten je Tag, spaltenweise Wochen von Montag bis Sonntag */
export function calendar(rides: Ride[], today: string, n = 53) {
  const min = new Map<string, number>(); rides.forEach(r => { const d = dayOf(r.start); min.set(d, (min.get(d) ?? 0) + r.dur / 60); }); const from = plus(mondayOf(today), (1 - n) * 7);
  return Array.from({ length: n * 7 }, (_, i) => { const d = plus(from, i), m = Math.round(min.get(d) ?? 0); return { d, m, level: d > today ? -1 : m <= 0 ? 0 : m < 30 ? 1 : m < 60 ? 2 : m < 90 ? 3 : 4 }; });
}
/** Wochen in Folge mit mindestens einem Training. Die laufende Woche zählt mit, bricht die Serie aber noch nicht */
export function streaks(rides: Ride[], today: string) {
  const has = new Set(rides.map(r => mondayOf(dayOf(r.start)))), mo = mondayOf(today); let now = 0; for (let d = has.has(mo) ? mo : plus(mo, -7); has.has(d); d = plus(d, -7)) now++;
  let best = 0; for (const d of has) if (!has.has(plus(d, -7))) { let k = 1; while (has.has(plus(d, k * 7))) k++; best = Math.max(best, k); } return { now, best };
}
/** Trainings je Wochentag, Montag zuerst */
export const weekdays = (rides: Ride[]) => rides.reduce((a, r) => { a[(new Date(r.start).getDay() + 6) % 7]++; return a; }, Array(7).fill(0) as number[]);

export type Repeat = { key: string; name: string; /** zeit: Sekunden für die ganze Strecke. watt: Watt bei gleichem Puls */ kind: 'zeit' | 'watt'; ref?: number; list: { d: string; v: number }[]; /** Verbesserung vom ersten zum letzten Mal, positiv ist besser */ gain: number };
/** Was hast du mehrmals gefahren? Ganze Strecken nach Zeit, Einheiten nach Watt bei gleichem Puls */
export function repeats(rides: Ride[], eff: Eff | null): Repeat[] {
  const m = new Map<string, Repeat>(), add = (key: string, name: string, kind: Repeat['kind'], d: string, v: number) => { const x = m.get(key) ?? { key, name, kind, ref: kind === 'watt' ? eff?.ref : undefined, list: [], gain: 0 }; x.name = name; x.list.push({ d, v }); m.set(key, x); }, at = new Map(eff?.pts.map(p => [p.ride.id, p.w]));
  for (const r of [...rides].sort((a, b) => a.start - b.start)) { const d = dayOf(r.start); if (r.route && r.done) add(`${r.sport}:${r.route.key}`, r.route.name + (r.sport === 'run' ? ' (Lauf)' : ''), 'zeit', d, r.dur); const u = r.workoutId ? unitByRef(r.workoutId) : null, w = at.get(r.id); if (u && !u.test && w !== undefined) add('u:' + r.workoutId, u.name, 'watt', d, w); }
  return [...m.values()].filter(x => x.list.length > 1).map(x => ({ ...x, gain: x.kind === 'zeit' ? x.list[0].v - x.list.at(-1)!.v : x.list.at(-1)!.v - x.list[0].v })).sort((a, b) => (a.kind === b.kind ? 0 : a.kind === 'zeit' ? -1 : 1) || b.list.length - a.list.length);
}

const de = (v: number, n = 0) => v.toLocaleString('de-DE', { maximumFractionDigits: n });
export const spell = (s: number) => s < 60 ? `${s} Sekunden` : s === 60 ? '1 Minute' : s < 3600 ? `${s / 60} Minuten` : '1 Stunde';
export type Found = { id: string; mood: 'achtung' | 'gut' | 'info'; title: string; text: string; tab: 'ueberblick' | 'leistung' | 'ausdauer' | 'umfang' | 'vergleich' };
/** Das Wichtigste in Worten. Warnungen zuerst, höchstens fünf, und nur, was die Daten hergeben */
export function findings(rides: Ride[], efforts: Record<string, Effort>, today: string, days: number, ftp: number, hrMax: number | null): Found[] {
  const out: Found[] = [], b = bikes(rides), now = within(b, today, days), was = within(b, today, days, days), week = totals(within(b, today, 7)).tss, usual = totals(within(b, today, 28, 7)).tss / 4;
  if (usual >= 60 && week > usual * 1.5) out.push({ id: 'sprung', mood: 'achtung', tab: 'umfang', title: 'Sprung in der Belastung', text: `In den letzten sieben Tagen kamst du auf ${de(week)}, in den vier Wochen davor im Schnitt auf ${de(usual)}. Plan jetzt ein paar ruhige Tage ein.` });
  const can = Math.max(0, ...within(b, today, 42).map(proven)); if (can > ftp * 1.03) out.push({ id: 'ftp', mood: 'achtung', tab: 'leistung', title: 'Deine FTP ist zu niedrig eingestellt', text: `Deine Trainings der letzten sechs Wochen belegen etwa ${de(can)} Watt, eingestellt sind ${de(ftp)}. Deshalb sind deine Einheiten zu leicht und die Belastung wird zu hoch gerechnet.` });
  if (now.length >= 5 && was.length >= 5) { const old = new Map(curve(was).map(p => [p.s, p.w])), d = curve(now).filter(p => old.has(p.s)).map(p => ({ ...p, by: p.w / old.get(p.s)! - 1 })).sort((x, y) => y.by - x.by), t = d[0]; if (t && t.by >= .03) out.push({ id: 'kurve', mood: 'gut', tab: 'leistung', title: `Stärker über ${spell(t.s)}`, text: `${de(t.w)} Watt sind ${de(t.w - old.get(t.s)!)} mehr als im Zeitraum davor, das sind ${de(t.by * 100)} %.` }); else if (d.length > 2 && d.every(x => x.by <= -.03)) out.push({ id: 'kurve', mood: 'info', tab: 'leistung', title: 'Weniger Spitzenleistung als davor', text: 'Alle Bestwerte liegen unter denen des Zeitraums davor. In einer ruhigen Phase ist das normal, sonst fehlen dir harte Einheiten.' }); }
  const e = efficiency(rides, efforts, today, days, ftp, hrMax); if (e?.gain != null && Math.abs(e.gain) >= 5) out.push(e.gain > 0 ? { id: 'puls', mood: 'gut', tab: 'ausdauer', title: 'Mehr Watt bei gleichem Puls', text: `Bei Puls ${e.ref} schaffst du etwa ${e.gain} Watt mehr als zu Beginn des Zeitraums. Deine Ausdauer wird besser.` } : { id: 'puls', mood: 'achtung', tab: 'ausdauer', title: 'Weniger Watt bei gleichem Puls', text: `Bei Puls ${e.ref} sind es etwa ${-e.gain} Watt weniger als zu Beginn des Zeitraums. Das kann von Müdigkeit, Hitze oder einer Pause kommen.` });
  const z = now.reduce((s, r) => { const x = three(zoneSeconds(r).s); return [s[0] + x[0], s[1] + x[1], s[2] + x[2]]; }, [0, 0, 0]), sum = z[0] + z[1] + z[2]; if (sum >= 5 * 3600 && z[1] / sum > .45) out.push({ id: 'mitte', mood: 'info', tab: 'umfang', title: 'Viel Zeit im mittleren Bereich', text: `${de(z[1] / sum * 100)} % deiner Zeit lagen zwischen Tempo und Schwelle. Das macht müde. Fahr die ruhigen Tage ruhiger, dann hast du für die harten mehr Kraft.` });
  const last = rides.length ? between(dayOf(Math.max(...rides.map(r => r.start))), today) : 0, s = streaks(rides, today); if (last >= 14) out.push({ id: 'pause', mood: 'info', tab: 'umfang', title: `${last} Tage ohne Training`, text: 'Steig mit zwei, drei lockeren Einheiten wieder ein, bevor du hart fährst.' }); else if (s.now >= 4) out.push({ id: 'serie', mood: 'gut', tab: 'umfang', title: `${s.now} Wochen in Folge trainiert`, text: s.now >= s.best ? 'Das ist deine längste Serie der letzten zwölf Monate. Regelmäßigkeit bringt am meisten.' : `Deine längste Serie der letzten zwölf Monate waren ${s.best} Wochen.` });
  const rank = { achtung: 0, gut: 1, info: 2 }; return out.sort((x, y) => rank[x.mood] - rank[y.mood]).slice(0, 5);
}
