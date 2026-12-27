import { between, dayOf, goalOf, info, mondayOf, noon, plus, poolOf, type Change, type FormWord, type Planned, type Ride, type State, type TrainPlan } from './coach.ts';

/** Der Plan passt sich an: Tage verschieben, und auf Puls und Abbrüche reagieren. Reine Rechnung */

/** Puls und Leistung in ruhigen Phasen eines Radtrainings. Liegt nur im privaten Bereich, nie im Training, das Freunde sehen */
export type Effort = { at: number; w: number; hr: number; n: number };
const mean = (l: number[]) => l.reduce((a, b) => a + b, 0) / (l.length || 1), median = (l: number[]) => { const s = [...l].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
/** Der Puls hinkt der Leistung hinterher. Deshalb zählen nur Stellen, an denen die Watt seit zwei Minuten gleich sind, und nur die ersten 75 Minuten, weil der Puls danach auch ohne mehr Leistung steigt */
export function effortOf(w: number[], h: number[], at: number): Effort | null {
  const l: [number, number][] = [];
  for (let i = 360; i <= Math.min(w.length, 4500); i += 30) {
    const p = [0, 1, 2, 3].map(k => mean(w.slice(i - 120 + k * 30, i - 90 + k * 30))), a = mean(p), b = h.slice(i - 30, i).filter(x => x > 0);
    if (a >= 60 && b.length > 20 && p.every(x => Math.abs(x - a) <= a * .08)) l.push([a, mean(b)]);
  }
  return l.length < 6 ? null : { at, w: Math.round(mean(l.map(x => x[0]))), hr: Math.round(mean(l.map(x => x[1]))), n: l.length };
}
/** Üblicher Zusammenhang: 65 % der FTP fahren sich mit etwa 71 % des Maximalpulses, 100 % mit etwa 90 % */
const line = (w: number, ftp: number) => .35 + .55 * Math.min(1.2, w / ftp);
export type Pulse = { /** Schläge über oder unter dem Üblichen */ by: number; /** Woran gemessen wird */ own: boolean; word: 'hoch' | 'sehr hoch' | 'niedrig' | 'normal' };
/** Puls eines Trainings gegen den eigenen der letzten acht Wochen. Erst ab drei Trainings ist das verlässlich, davor braucht es den Maximalpuls und eine große Abweichung */
export function judgePulse(e: Effort, all: Effort[], ftp: number, hrMax: number | null): Pulse | null {
  const max = hrMax ?? 190, off = (x: Effort) => x.hr / max - line(x.w, ftp), before = all.filter(x => x.at < e.at && x.at > e.at - 56 * 864e5), own = before.length >= 3; if (!own && !hrMax) return null;
  const d = off(e) - (own ? median(before.map(off)) : 0), hi = own ? .04 : .09;
  return { by: Math.round(d * max), own, word: d >= hi + .04 ? 'sehr hoch' : d >= hi ? 'hoch' : d <= -hi ? 'niedrig' : 'normal' };
}

const isHard = (s: Planned) => s.kind === 'hart' || s.kind === 'test';
/** Tage, an denen zwei harte Einheiten direkt aufeinander folgen */
export const clashes = (l: Planned[]) => { const d = new Set(l.filter(isHard).map(s => s.d)); return [...d].filter(x => d.has(plus(x, 1))); };
const byDay = (l: Planned[]) => [...l].sort((a, b) => a.d < b.d ? -1 : 1);
export type Slot = { d: string; /** Einheit, die dafür den Tag wechselt */ swap: Planned | null; /** Danach folgen zwei harte Tage aufeinander */ tight: boolean; best: boolean };
/** Wohin eine Einheit kann: jeder Tag bis Wochenende, dazu bis zu drei freie Tage danach. Der beste Tag steht dabei fest */
export function slots(p: TrainPlan, s: Planned, today: string, done: (s: Planned) => boolean): Slot[] {
  const mo = mondayOf(s.d), week = plus(mo, 6), end = plus(p.start, p.weeks * 7 - 1), last = [week, plus(s.d, 3)].sort().at(-1)!, l: (Slot & { cost: number })[] = [], now = clashes(p.sessions).length;
  for (let d = today > mo ? today : mo; d <= last && d <= end; d = plus(d, 1)) {
    if (d === s.d) continue; const there = p.sessions.find(x => x.d === d) ?? null; if (there && (d > week || done(there) || s.d < today)) continue;
    const tight = clashes(move(p, s, d).sessions).length > now, free = p.days[(new Date(noon(d)).getDay() + 6) % 7];
    // Am liebsten ein freier Tag in der Nähe, der genug Zeit hat und keine zwei harten Tage hintereinander macht
    l.push({ d, swap: there, tight, best: false, cost: (tight ? 20 : 0) + (there ? 3 : 0) + (d > week ? 4 : 0) + (free && free < info(s.ref).min ? 5 : 0) + Math.abs(between(s.d, d)) });
  }
  const top = [...l].sort((a, b) => a.cost - b.cost)[0]; return l.map(({ cost, ...x }) => ({ ...x, best: cost === top.cost && x.d === top.d }));
}
/** Einheit auf einen anderen Tag legen. Ist dort schon eine, tauschen beide */
export const move = (p: TrainPlan, s: Planned, to: string): TrainPlan => ({ ...p, sessions: byDay(p.sessions.map(x => x.d === s.d ? { ...x, d: to } : x.d === to ? { ...x, d: s.d } : x)) });

/** Nächstleichtere oder nächsthärtere Einheit derselben Art, die nicht länger dauert als die freie Zeit */
function step(p: TrainPlan, s: Planned, up: boolean): string | null {
  const pool = [...new Set(goalOf(p.goal).mix.flat())].map(poolOf).find(l => l.includes(s.ref)); if (!pool) return null; const me = info(s.ref), room = Math.max(me.min, p.days[(new Date(noon(s.d)).getDay() + 6) % 7]);
  const l = pool.filter(r => r !== s.ref && info(r).min <= room); return (up ? l.find(r => info(r).tss >= me.tss * 1.06 && info(r).tss <= me.tss * 1.35) : l.findLast(r => info(r).tss <= me.tss * .9)) ?? null;
}
const DAY = new Intl.DateTimeFormat('de-DE', { weekday: 'long', day: 'numeric', month: 'long' }), name = (s: Planned) => info(s.ref).unit.name, on = (s: Planned) => DAY.format(noon(s.d));
type Item = Planned & { state: State; ride: Ride | null };
/** Neue Trainings auswerten und kommende Einheiten anpassen. Jedes Training zählt genau einmal. Tests bleiben immer stehen, sonst wären sie nicht vergleichbar */
export function adapt(p: TrainPlan, items: Item[], rides: Ride[], efforts: Record<string, Effort>, word: FormWord, today: string, ftp: number, hrMax: number | null): TrainPlan {
  const seen = p.seen ?? p.made, all = Object.values(efforts), fresh = rides.filter(r => r.sport === 'bike' && r.dur >= 600 && r.start > seen && dayOf(r.start) >= p.start).sort((a, b) => a.start - b.start); if (!fresh.length) return p;
  let q: TrainPlan = { ...p, seen: fresh.at(-1)!.start }; const changes: Change[] = [...(p.changes ?? [])], hr = (r: Ride) => efforts[r.id] ? judgePulse(efforts[r.id], all, ftp, hrMax) : null;
  const put = (at: number, text: string, pairs: [Planned, Planned | null][]) => { if (!pairs.length) return; const out = new Set(pairs.map(x => x[0].d)), after = pairs.map(x => x[1]).filter(x => x !== null); q = { ...q, sessions: byDay([...q.sessions.filter(s => !out.has(s.d)), ...after]) }; changes.push({ at, text, before: pairs.map(x => x[0]), after }); };
  for (const r of fresh) {
    const day = dayOf(r.start); if (between(day, today) > 6) continue; const ridden = new Set(items.filter(i => i.ride).map(i => i.d)), ahead = q.sessions.filter(s => s.d >= today && s.d > day && !ridden.has(s.d)), hard = ahead.filter(s => s.kind === 'hart'), within = (s: Planned, n: number) => between(day, s.d) <= n;
    const past = rides.filter(x => x.sport === 'bike' && x.start < r.start && x.start > r.start - 14 * 864e5).sort((a, b) => b.start - a.start), v = hr(r), item = items.find(i => i.ride?.id === r.id), mine = item?.state === 'fertig' && item.kind === 'hart' ? item : null, soft = (s: Planned): Planned => ({ d: s.d, ref: `locker/${Math.max(30, Math.min(45, info(s.ref).min))}`, kind: 'locker' });
    if (v && (v.word === 'hoch' || v.word === 'sehr hoch')) {
      const again = v.word === 'sehr hoch' || past.slice(0, 2).some(x => ['hoch', 'sehr hoch'].includes(hr(x)?.word ?? '')), a = hard.find(s => within(s, again ? 5 : 3)), pairs: [Planned, Planned | null][] = a ? [[a, soft(a)]] : [], say: string[] = a ? [`Statt „${name(a)}“ fährst du am ${on(a)} locker`] : [];
      if (again) {
        const b = ahead.find(s => s.kind === 'locker' && within(s, 4)); if (b) { pairs.push([b, null]); say.push(`der ${on(b)} ist jetzt ganz frei`); }
        const c = hard.find(s => s !== a && within(s, 10)), ref = c && step(q, c, false); if (c && ref) { pairs.push([c, { ...c, ref }]); say.push(`am ${on(c)} kommt mit „${info(ref).unit.name}“ etwas Leichteres`); }
      }
      if (pairs.length) put(r.start, `Dein Puls lag bei „${r.name}“ etwa ${v.by} Schläge höher als ${v.own ? 'sonst bei gleicher Leistung' : 'bei dieser Leistung üblich'}${again && v.word === 'hoch' ? ', und das nicht zum ersten Mal' : ''}. Das spricht für Müdigkeit, zu wenig Schlaf, Hitze oder einen beginnenden Infekt. ${say.join(', ')}.`, pairs);
    } else if (mine && r.dur < info(mine.ref).min * 45) {
      const a = hard.find(s => within(s, 9)), ref = a && step(q, a, false); if (a && ref) put(r.start, `Du hast „${name(mine)}“ früher beendet. Am ${on(a)} kommt deshalb „${info(ref).unit.name}“ statt „${name(a)}“, das ist etwas leichter.`, [[a, { ...a, ref }]]);
    } else if (mine && v?.own && v.word === 'niedrig') {
      // Ein niedriger Puls kann auch von großer Erschöpfung kommen. Härter wird es nur, wer erholt ist und das zweimal hintereinander zeigt
      const before = past.map(x => ({ x, i: items.find(i => i.ride?.id === x.id) })).find(y => y.i?.kind === 'hart' && y.i.state === 'fertig'), a = hard.find(s => within(s, 9)), ref = a && step(q, a, true);
      if (before && hr(before.x)?.word === 'niedrig' && before.x.dur >= info(before.i!.ref).min * 54 && (word.id === 'gut' || word.id === 'frisch') && a && ref) put(r.start, `Zwei harte Einheiten hintereinander lag dein Puls deutlich niedriger als sonst, zuletzt etwa ${-v.by} Schläge. Du bist wohl stärker geworden. Am ${on(a)} kommt deshalb „${info(ref).unit.name}“ statt „${name(a)}“. Ein neuer FTP-Test lohnt sich.`, [[a, { ...a, ref }]]);
    }
  }
  return { ...q, changes: changes.slice(-12) };
}
/** Lässt sich eine Anpassung noch zurücknehmen? Nur solange alles davon in der Zukunft liegt und unverändert ist */
export const canUndo = (p: TrainPlan, c: Change, today: string, done: (d: string) => boolean) => c.before.every(s => s.d >= today && !done(s.d)) && c.after.every(s => p.sessions.some(x => x.d === s.d && x.ref === s.ref)) && c.before.every(s => c.after.some(x => x.d === s.d) || !p.sessions.some(x => x.d === s.d));
export const undo = (p: TrainPlan, c: Change): TrainPlan => { const out = new Set(c.after.map(s => s.d)); return { ...p, sessions: byDay([...p.sessions.filter(s => !out.has(s.d)), ...c.before]), changes: (p.changes ?? []).filter(x => x !== c) }; };
