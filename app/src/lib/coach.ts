import { lockerUnit, unitByRef, unitsOf, type CatId, type Unit } from './library.ts';
import { normalized, tss } from './metrics.ts';
import { perSecond, planSteps, totalTime, type TestKind } from './workouts.ts';

/** Trainingsplan: Aus Ziel, freier Zeit und Dauer werden Wochen mit fertigen Einheiten. Alles hier ist reine Rechnung, ohne Seite und ohne Datenbank */
export type GoalId = 'ftp' | 'vo2max' | 'grundlage' | 'kraft' | 'sprint' | 'fit';
type Pool = 'tempo' | 'sweetspot' | 'schwelle' | 'vo2max' | 'kraft' | 'sprint';
export type Goal = { id: GoalId; name: string; line: string; /** Tests, der erste passende zählt */ tests: string[]; /** Harte Einheiten in Aufbau, Steigerung und Zuspitzung */ mix: [Pool[], Pool[], Pool[]] };
export const GOALS: Goal[] = [
  { id: 'ftp', name: 'FTP verbessern', line: 'Mehr Watt über eine Stunde. Viel Sweetspot und Schwelle.', tests: ['tests/zwanzig-kurz', 'tests/stufentest'], mix: [['sweetspot', 'tempo'], ['schwelle', 'sweetspot'], ['schwelle', 'vo2max']] },
  { id: 'vo2max', name: 'VO₂max verbessern', line: 'Mehr Sauerstoff aufnehmen. Harte, kurze Intervalle.', tests: ['tests/fuenf'], mix: [['vo2max', 'sweetspot'], ['vo2max', 'schwelle'], ['vo2max', 'vo2max']] },
  { id: 'grundlage', name: 'Grundlagenausdauer verbessern', line: 'Länger durchhalten. Viel ruhiges Fahren, wenig Härte.', tests: ['tests/zwanzig-kurz', 'tests/stufentest'], mix: [['tempo'], ['tempo', 'sweetspot'], ['sweetspot', 'tempo']] },
  { id: 'kraft', name: 'Muskelkraft verbessern', line: 'Kräftiger treten, wie an einem steilen Berg. Schwere Gänge, wenig Umdrehungen.', tests: ['tests/eine'], mix: [['kraft'], ['kraft', 'sprint'], ['kraft', 'schwelle']] },
  { id: 'sprint', name: 'Sprint verbessern', line: 'Schneller antreten. Kurze Vollgas-Einheiten mit viel Pause.', tests: ['tests/sprint'], mix: [['sprint', 'tempo'], ['sprint', 'vo2max'], ['sprint', 'sprint']] },
  { id: 'fit', name: 'Allgemein fitter werden', line: 'Von allem etwas, ohne Schwerpunkt.', tests: ['tests/stufentest'], mix: [['tempo', 'sweetspot'], ['sweetspot', 'vo2max'], ['schwelle', 'vo2max']] },
];
export const goalOf = (id: GoalId) => GOALS.find(g => g.id === id) ?? GOALS[0];
export const WEEKS = [4, 6, 8, 12, 16];
export const MINUTES = [30, 45, 60, 75, 90, 120, 150, 180];
export type Level = 0 | 1 | 2;
export type Kind = 'test' | 'hart' | 'lang' | 'locker';
/** d: Tag als JJJJ-MM-TT. ref: Einheit der Sammlung, „locker/45“ ist eine lockere Fahrt mit dieser Dauer */
export type Planned = { d: string; ref: string; kind: Kind };
export type Wish = { goal: GoalId; weeks: number; /** Montag der ersten Woche */ start: string; /** Freie Minuten von Montag bis Sonntag */ days: number[]; level: Level; tests: boolean };
export type TrainPlan = Wish & { v: 1; made: number; /** Abschnitt jeder Woche */ phases: Phase[]; sessions: Planned[]; /** Bis zu diesem Training wurde schon angepasst */ seen?: number; changes?: Change[] };
/** Eine Anpassung mit Begründung. before und after reichen, um sie zurückzunehmen */
export type Change = { at: number; text: string; before: Planned[]; after: Planned[] };
export type Phase = 'Aufbau' | 'Steigerung' | 'Zuspitzung' | 'Erholung' | 'Abschluss' | 'Pause';

const p2 = (n: number) => String(n).padStart(2, '0');
export const dayOf = (ms: number) => { const d = new Date(ms); return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`; };
/** Mittags, damit die Zeitumstellung keinen Tag verschiebt */
export const noon = (d: string) => new Date(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8), 12).getTime();
export const plus = (d: string, n: number) => dayOf(new Date(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8) + n, 12).getTime());
export const between = (a: string, b: string) => Math.round((noon(b) - noon(a)) / 864e5);
export const mondayOf = (d: string) => plus(d, -((new Date(noon(d)).getDay() + 6) % 7));

/** Dauer in Minuten und Belastung einer Einheit. Die Belastung hängt nicht von der FTP ab, weil alle Watt in Prozent der FTP stehen */
const known = new Map<string, { min: number; tss: number; unit: Unit }>();
export function info(ref: string) {
  const hit = known.get(ref); if (hit) return hit; const unit = unitByRef(ref) ?? lockerUnit(45);
  // Beim Stufentest hört man auf, wenn die beste Minute bei etwa 133 % der FTP liegt
  const s = planSteps(unit.plan, 200).filter(x => !x.ladder || x.w <= 270), t = totalTime(s), r = { min: Math.round(t / 60), tss: Math.round(tss(t, normalized(perSecond(s)), 200)), unit };
  known.set(ref, r); return r;
}
const KRAFT = ['kurz/kraft', 'tempo/kraft', 'tempo/kraft-lang', 'sweetspot/kraft', 'kurz/sprints'], SPRINT = ['kurz/sprints', 'kurz/tabata', 'kurz/minuten', 'kurz/spinning', 'vo2max/zwoelf-1', 'vo2max/sechs-2'];
const SHORT: Partial<Record<Pool, string[]>> = { tempo: ['kurz/tempo'], sweetspot: ['kurz/sweetspot'], schwelle: ['kurz/schwelle'], vo2max: ['kurz/zwei', 'kurz/minuten', 'kurz/pyramide', 'kurz/spinning', 'kurz/vierzig'] };
const pools = new Map<Pool, string[]>();
/** Ruhige Einheiten der Sammlung, kurze zuerst */
let calmUnits: string[] | null = null;
const calmPool = () => calmUnits ??= unitsOf('grundlage').map(u => `${u.cat}/${u.id}`).filter(r => r !== 'grundlage/kraft');
/** Harte Einheiten einer Art, leichte zuerst */
export const poolOf = (p: Pool) => { let l = pools.get(p); if (!l) { l = p === 'kraft' ? KRAFT : p === 'sprint' ? SPRINT : [...SHORT[p]!, ...unitsOf(p as CatId).map(u => `${u.cat}/${u.id}`)]; l = [...l].sort((a, b) => info(a).tss - info(b).tss); pools.set(p, l); } return l; };

const near = <T,>(l: T[], at: number, bad: (x: T) => boolean) => { const order = l.map((_, i) => i).sort((a, b) => Math.abs(a - at) - Math.abs(b - at) || b - a); return l[order.find(i => !bad(l[i])) ?? order[0]]; };
const isRest = (w: number, n: number) => w % 4 === 3 && w < n - 2;
export function phaseOf(w: number, weeks: number, tests = true): Phase {
  if (tests && w === weeks - 1) return 'Abschluss'; if (isRest(w, weeks)) return 'Erholung';
  const p = w / Math.max(1, weeks - 1); return p < .4 ? 'Aufbau' : p < .75 ? 'Steigerung' : 'Zuspitzung';
}
/** Alle Auswahlen von k aus n */
const choose = (l: number[], k: number): number[][] => k === 0 ? [[]] : l.flatMap((x, i) => choose(l.slice(i + 1), k - 1).map(r => [x, ...r]));

/** Höchste Belastung der ersten Woche je nach bisherigem Training. Viel freie Zeit allein macht noch niemanden belastbar */
const FIRST = [150, 300, 500];
/** Die Regeln: Das Ziel für die Belastung steigt um 8 % pro Woche, jede vierte Woche ist ruhig, nach einem harten Tag kommt nie direkt der nächste, ein Tag pro Woche bleibt frei */
export function makePlan(wish: Wish, now = Date.now()): TrainPlan {
  const { weeks, start, level, tests } = wish, goal = goalOf(wish.goal), today = dayOf(now), sessions: Planned[] = [];
  const days = [...wish.days]; if (days.every(x => x > 0)) days[days.lastIndexOf(Math.min(...days))] = 0;
  const phases = Array.from({ length: weeks }, (_, w) => phaseOf(w, weeks, tests)), open = days.map((m, i) => m > 0 ? i : -1).filter(i => i >= 0); if (!open.length) return { ...wish, v: 1, made: now, phases, sessions };
  const all = Array.from({ length: weeks * 7 }, (_, i) => i).filter(i => days[i % 7] && plus(start, i) >= today), first = all[0] ?? 0;
  // Anfang und Ende mit demselben Test, sonst lässt sich nichts vergleichen
  const test = goal.tests.find(r => info(r).min <= Math.max(...days)) ?? '', fit = all.filter(i => test && info(test).min <= days[i % 7]), lastIn = (w: number) => fit.findLast(i => Math.floor(i / 7) === w) ?? -1, middle = weeks >= 12 ? lastIn(Array.from({ length: weeks }, (_, w) => w).filter(w => isRest(w, weeks)).sort((a, b) => Math.abs(a - weeks / 2) - Math.abs(b - weeks / 2))[0]) : -1;
  const testDays = tests ? [fit[0] ?? -1, middle, lastIn(weeks - 1)] : [], full = open.length, most = full <= 2 ? level > 0 ? 2 : 1 : full >= 5 && level === 2 ? 3 : full >= 4 || level > 0 ? 2 : 1, hardMax = goal.id === 'grundlage' ? Math.min(most, full >= 5 ? 2 : 1) : most;
  const cap = open.reduce((s, i) => s + days[i], 0) * .72 + hardMax * 18, recent: string[] = [], seen = (r: string, n: number) => recent.slice(-n).includes(r);
  /** Tatsächliche Belastung der Wochen bisher */ const real: number[] = []; let build = 0, lastHard = -9, count = 0;
  for (let w = 0; w < weeks; w++) {
    const phase = phases[w], calm = phase === 'Erholung' || phase === 'Abschluss', at = open.map(i => w * 7 + i).filter(i => i >= first), check = at.find(i => testDays.includes(i)), p = weeks > 1 ? w / (weeks - 1) : 0;
    const grow = Math.min(1, [.6, .74, .88][level] * 1.08 ** build); if (!calm && at.length) build++; if (!at.length) { real.push(0); continue; }
    const goalLoad = calm && w ? Math.max(...real.slice(-3)) * (phase === 'Abschluss' ? .5 : .62) : Math.min(cap * grow, FIRST[level] * 1.08 ** Math.max(0, build - 1)), week: Planned[] = [], put = (i: number, ref: string, kind: Kind) => { week.push({ d: plus(start, i), ref, kind }); recent.push(ref); };
    if (check !== undefined) put(check, test, 'test');
    // Harte Tage: möglichst weit auseinander, der längste Tag bleibt für die lange Fahrt
    const free = at.filter(i => i !== check), longest = Math.max(...open.map(i => days[i])), long = open.length > 2 && longest >= 75 ? w * 7 + open.findLast(i => days[i] === longest)! : -1;
    let k = Math.min(free.length, calm ? (check !== undefined ? (phase === 'Abschluss' && at.length > 2 ? 1 : 0) : 1) : check !== undefined ? hardMax - 1 : hardMax), hard: number[] = [];
    for (; k > 0 && !hard.length; k--) {
      const fits = choose(free, k).map(c => { const all = [lastHard, ...c, ...(check !== undefined ? [check] : [])].sort((a, b) => a - b), gap = Math.min(...all.slice(1).map((x, i) => x - all[i])); return { c, gap, v: Math.min(gap, 3) * 10 - (c.includes(long) ? 15 : 0) + c.reduce((s, i) => s + Math.min(75, days[i % 7]), 0) / k / 10 }; }).filter(x => x.gap >= 2).sort((a, b) => b.v - a.v);
      if (fits.length) { hard = fits[0].c; break; }
    }
    // Ruhige Wochen bekommen nur dann etwas Hartes, wenn es ins Wochenziel passt
    if (calm) { const rest = goalLoad - week.reduce((s, x) => s + info(x.ref).tss, 0) - 19 * (free.length - hard.length); hard = hard.filter(i => poolOf(goal.mix[2][0]).concat(SHORT.sweetspot!).some(r => info(r).min <= days[i % 7] && info(r).tss <= rest)); }
    const mix = goal.mix[p < .4 ? 0 : p < .75 ? 1 : 2], step = calm ? .1 : [0, .15, .3][level] + .7 * p;
    for (const i of hard) {
      const avail = days[i % 7], all = poolOf(mix[count++ % mix.length]), top = calm ? goalLoad - week.reduce((s, x) => s + info(x.ref).tss, 0) - 19 * (free.length - hard.length) : Infinity, ok = (r: string) => info(r).min <= avail && info(r).tss <= top, l = all.filter(ok), from = l.length ? l : [...poolOf(goal.mix[2][0]), ...SHORT.sweetspot!].filter(ok);
      put(i, near(from.length ? from : ['kurz/tempo'], Math.round(step * (Math.max(1, from.length) - 1)), r => seen(r, Math.min(5, from.length >> 1))), 'hart');
    }
    if (hard.length || check !== undefined) lastHard = Math.max(...hard, check ?? -9);
    // Den Rest der Belastung bringen ruhige Fahrten, der längste Tag bekommt mehr davon
    let easy = free.filter(i => !hard.includes(i)); if (calm && easy.length > 1 && (at.length >= 4 || week.reduce((s, x) => s + info(x.ref).tss, 0) + 19 * easy.length > goalLoad * 1.1)) easy = easy.filter(i => i !== easy.reduce((a, b) => days[b % 7] < days[a % 7] ? b : a));
    const left = goalLoad - week.reduce((s, x) => s + info(x.ref).tss, 0), share = (i: number) => days[i % 7] * (i === long ? 1.4 : 1), sum = easy.reduce((s, i) => s + share(i), 0);
    for (const i of easy) {
      const avail = days[i % 7], min = Math.max(30, Math.min(avail, Math.round(left * share(i) / sum / .72 / 5) * 5)), kind: Kind = i === long && min >= 75 ? 'lang' : 'locker';
      const l = calmPool().filter(r => info(r).min <= Math.min(avail, min + 5) && info(r).min >= min - 12);
      put(i, l.length ? near(l, l.length - 1, r => seen(r, 6)) : `locker/${min}`, kind);
    }
    real.push(week.reduce((s, x) => s + info(x.ref).tss, 0)); sessions.push(...week.sort((a, b) => a.d < b.d ? -1 : 1));
  }
  return { ...wish, v: 1, made: now, phases, sessions };
}
/** Woche des Plans, in der ein Tag liegt. Unter 0: noch nicht begonnen */
export const weekAt = (p: TrainPlan, d: string) => Math.floor(between(p.start, d) / 7);
/** Alles Offene ab dieser Woche eine Woche später, zum Beispiel nach Krankheit oder Urlaub. Was schon gefahren ist, bleibt stehen */
export function delay(p: TrainPlan, today: string, done: boolean[]): TrainPlan {
  const w = weekAt(p, today), from = mondayOf(today), later = p.sessions.map((s, i) => s.d >= from && !done[i] ? { ...s, d: plus(s.d, 7) } : s).sort((a, b) => a.d < b.d ? -1 : a.d > b.d ? 1 : 0);
  if (w < 0) return { ...p, start: plus(p.start, 7), sessions: later }; if (w >= p.weeks) return p;
  return { ...p, weeks: p.weeks + 1, phases: [...p.phases.slice(0, w), 'Pause', ...p.phases.slice(w)], sessions: later };
}
export function weekInfo(p: TrainPlan, w: number) {
  const from = plus(p.start, w * 7), to = plus(from, 7), l = p.sessions.filter(s => s.d >= from && s.d < to);
  return { from, l, tss: l.reduce((s, x) => s + info(x.ref).tss, 0), min: l.reduce((s, x) => s + info(x.ref).min, 0), phase: p.phases[w] ?? 'Aufbau' };
}

/** Gefahrenes Training, so viel wie die Auswertung braucht */
export type Ride = { id: string; start: number; sport: 'bike' | 'run'; name: string; dur: number; tss: number; np: number; best: Record<string, number>; workoutId?: string | null; dist?: number; up?: number; route?: { key: string; name: string } | null; /** Strecke ganz geschafft */ done?: boolean; /** Sekunden je Leistungszone */ zones?: number[] | null; testResult?: { kind: TestKind; w: number } | null };
export type State = 'fertig' | 'anders' | 'heute' | 'offen' | 'verpasst';
/** Was ist erledigt? Die geplante Einheit zählt an jedem Tag ihrer Woche, eine andere Fahrt nur am geplanten Tag */
export function matchUp(p: TrainPlan, rides: Ride[], today: string): { state: State; ride: Ride | null }[] {
  const l = rides.filter(r => r.sport === 'bike' && r.dur >= 600).sort((a, b) => a.start - b.start), used = new Set<string>(), hit: (Ride | null)[] = p.sessions.map(() => null), same: boolean[] = [];
  const take = (i: number, r?: Ride) => { if (r) { used.add(r.id); hit[i] = r; } };
  p.sessions.forEach((s, i) => { const mo = mondayOf(s.d), fits = l.filter(r => !used.has(r.id) && r.workoutId === s.ref && mondayOf(dayOf(r.start)) === mo); take(i, fits.find(r => dayOf(r.start) === s.d) ?? fits[0]); same[i] = !!hit[i]; });
  p.sessions.forEach((s, i) => { if (!hit[i]) take(i, l.find(r => !used.has(r.id) && dayOf(r.start) === s.d)); });
  return p.sessions.map((s, i) => ({ ride: hit[i], state: hit[i] ? same[i] ? 'fertig' : 'anders' : s.d === today ? 'heute' : s.d > today ? 'offen' : 'verpasst' }));
}

export type FitDay = { d: string; load: number; /** Schnitt über etwa sechs Wochen */ fit: number; /** Schnitt über etwa eine Woche */ tired: number; /** Fitness minus Müdigkeit am Morgen */ form: number };
/** Fitness, Müdigkeit und Form für jeden Tag bis heute, nach dem üblichen Modell mit 42 und 7 Tagen */
export function fitness(rides: Ride[], today: string, days = 252): FitDay[] {
  const load = new Map<string, number>(); rides.forEach(r => { const d = dayOf(r.start); load.set(d, (load.get(d) ?? 0) + (r.tss || 0)); });
  let fit = 0, tired = 0; return Array.from({ length: days }, (_, i) => { const d = plus(today, i - days + 1), x = load.get(d) ?? 0, form = fit - tired; fit += (x - fit) / 42; tired += (x - tired) / 7; return { d, load: x, fit, tired, form }; });
}
export type FormWord = { id: 'neu' | 'frisch' | 'gut' | 'belastet' | 'muede'; name: string; text: string };
export function formWord(days: FitDay[]): FormWord {
  const form = days.at(-1)?.form ?? 0, from = days.findIndex(x => x.load > 0);
  if (from < 0 || days.length - from < 14) return { id: 'neu', name: 'Noch zu wenig Daten', text: 'Nach etwa zwei Wochen mit Training steht hier, wie erholt du bist.' };
  if (form < -30) return { id: 'muede', name: 'Sehr müde', text: 'Du hast zuletzt deutlich mehr trainiert als gewohnt. Ein, zwei ruhige Tage helfen jetzt mehr als Intervalle.' };
  if (form < -10) return { id: 'belastet', name: 'Im Aufbau', text: 'Du trainierst mehr, als du gewohnt bist. Genau das macht stärker, solange die ruhigen Tage ruhig bleiben.' };
  if (form <= 5) return { id: 'gut', name: 'Ausgeglichen', text: 'Belastung und Erholung passen zusammen.' };
  return { id: 'frisch', name: 'Erholt', text: 'Du bist ausgeruht. Gut für einen Test oder eine harte Einheit. Bleibt es lange so, sinkt die Fitness langsam.' };
}
/** Rat für eine Einheit heute. Bei großer Müdigkeit gibt es statt Härte eine lockere Fahrt */
export const ease = (s: Planned, word: FormWord): string | null => word.id === 'muede' && s.kind !== 'locker' ? `locker/${Math.min(45, info(s.ref).min)}` : null;

export type WeekSum = { from: string; tss: number; dur: number; n: number };
export const weekly = (rides: Ride[], today: string, n: number): WeekSum[] => { const mo = mondayOf(today); return Array.from({ length: n }, (_, i) => { const from = plus(mo, (i - n + 1) * 7), to = plus(from, 7), l = rides.filter(r => { const d = dayOf(r.start); return r.sport === 'bike' && d >= from && d < to; }); return { from, tss: l.reduce((s, r) => s + (r.tss || 0), 0), dur: l.reduce((s, r) => s + r.dur, 0), n: l.length }; }); };
/** Sekunden je Leistungszone. Ältere Trainings haben keine Zonen gespeichert, ihre Zeit zählt zur Zone der gewichteten Leistung */
export function zoneSeconds(r: Ride): { s: number[]; rough: boolean } {
  if (r.zones?.length === 7) return { s: r.zones, rough: false }; const s = Array(7).fill(0) as number[]; if (r.dur > 0) { const f = Math.sqrt((r.tss || 0) * 36 / r.dur); s[[.55, .75, .875, .945, 1.05, 1.2, Infinity].findIndex(z => f <= z)] = r.dur; } return { s, rough: r.dur > 0 };
}
export function spread(rides: Ride[], today: string, days = 28) {
  const s = Array(7).fill(0) as number[], from = plus(today, -days); let rough = false;
  for (const r of rides) if (r.sport === 'bike' && dayOf(r.start) > from) { const z = zoneSeconds(r); rough ||= z.rough; z.s.forEach((x, i) => { s[i] += x; }); }
  return { s, rough, sum: s.reduce((x, y) => x + y, 0) };
}
/** Vorauswahl für „Wie viel trainierst du gerade?“ aus den letzten vier Wochen */
export const levelFrom = (rides: Ride[], today: string): Level | null => { const w = weekly(rides, today, 5).slice(0, 4), h = w.reduce((s, x) => s + x.dur, 0) / 4 / 3600; return !w.some(x => x.n) ? null : h < 2 ? 0 : h < 5 ? 1 : 2; };
/** Wertet die Meldungen der Datenbank zum Plan aus. Ohne Verbindung meldet sie zuerst „gibt es nicht“, das zählt erst, wenn der Server es bestätigt. null heißt: nichts Neues */
export function planWatch() {
  let last: string | undefined;
  return (exists: boolean, fromCache: boolean, data: unknown): { plan: TrainPlan | null; none: boolean } | null => {
    if (!exists && fromCache) return null; const key = JSON.stringify(data ?? null); if (key === last) return null;
    last = key; return { plan: planOk(data) ? data : null, none: !data };
  };
}
export const planOk = (p: unknown): p is TrainPlan => { const x = p as TrainPlan | null; return !!x && x.v === 1 && Array.isArray(x.sessions) && Array.isArray(x.phases) && Array.isArray(x.days) && x.days.length === 7 && x.sessions.every(s => !!unitByRef(s.ref)) && GOALS.some(g => g.id === x.goal); };
