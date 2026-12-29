import { adapt, type Effort } from './adapt.ts';
import { dayOf, fitness, formWord, info, makePlan, matchUp, mondayOf, noon, plus, type Ride, type TrainPlan } from './coach.ts';
import { powerZones } from './metrics.ts';
import { perSecond, planSteps } from './workouts.ts';
/** Ein erfundenes Trainingsjahr für die Beispielansicht. Immer gleich, damit sich beim Neuladen nichts ändert */
export function sample(now = Date.now()): { plan: TrainPlan; rides: Ride[]; efforts: Record<string, Effort> } {
  const today = dayOf(now), monday = mondayOf(today), start = plus(monday, -28), days = [0, 60, 0, 60, 0, 120, 60], efforts: Record<string, Effort> = {}; let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, swing = (x: number) => (rnd() - .5) * 2 * x;
  const plan = makePlan({ goal: 'ftp', weeks: 8, start, days, level: 1, tests: true }, noon(start)), rides: Ride[] = [], zones = new Map<string, number[]>();
  /** Echte FTP im Lauf des Jahres: erst langsam, nach einer Pause im Sommer schneller */
  const real = (w: number) => w < 20 ? 186 + w * .7 : w < 23 ? 193 : 193 + (w - 23) * .95;
  const push = (d: string, w: number, name: string, min: number, tss: number, hard: number, x: Partial<Ride> = {}) => {
    const f = real(w), id = d + name, shape = { 5: 3.1, 15: 2.6, 30: 2.1, 60: 1.62, 120: 1.32, 300: 1.13, 600: 1.05, 1200: 1.0, 3600: .93 }, best = Object.fromEntries(Object.entries(shape).filter(([s]) => +s <= min * 60).map(([s, k]) => [s, Math.round(f * (.62 + (k - .62) * Math.min(1, hard + rnd() * .3)))]));
    rides.push({ id, start: noon(d) + 6 * 36e5, sport: 'bike', name, dur: min * 60 + Math.round(swing(40)), dist: Math.round(min * 60 * (8.2 + w * .012 + swing(.5))), up: Math.round(min * (3 + rnd() * 3)), tss: Math.round(tss * (1 + swing(.05))), np: Math.round(f * Math.sqrt(tss * .6 / min)), best, ...x });
    if (rnd() < .85) { const at = 115 + Math.round(rnd() * 45); efforts[id] = { at: noon(d) + 6 * 36e5, w: at, hr: Math.round((.35 + .55 * at / f) * 188 + swing(4)), n: 20 }; } return id;
  };
  const unit = (d: string, w: number, ref: string, known = true) => { const i = info(ref), z = zones.get(ref) ?? powerZones(perSecond(planSteps(i.unit.plan, 200)).slice(0, i.min * 60), 200); zones.set(ref, z); return push(d, w, i.unit.name, i.min, i.tss, i.unit.test ? 1 : /^(locker|grundlage)/.test(ref) ? .1 : .6, { workoutId: known ? ref : null, zones: z, testResult: i.unit.test ? { kind: i.unit.test, w: Math.round(real(w)) } : null }); };
  for (let i = 0; i < 48 * 7; i++) {
    const w = Math.floor(i / 7), wd = i % 7, d = plus(monday, i - 52 * 7), r = rnd(), keen = w >= 20 && w < 23 ? .05 : .5 + w / 110;
    if (wd === 1 && r < keen) unit(d, w, w % 9 === 8 ? 'tests/zwanzig-kurz' : ['kurz/sweetspot', 'sweetspot/zwei-15', 'schwelle/fuenf-5', 'vo2max/fuenf-4'][w % 4]); else if (wd === 3 && r < keen) unit(d, w, ['tempo/dreissig', 'grundlage/stunde'][w % 2]); else if (wd === 5 && r < keen + .1) w % 3 === 1 ? push(d, w, 'Beispielberg', Math.round(74 - (real(w) - 186) * .32 + swing(1.5)), 78, .8, { zones: [300, 500, 800, 1100, 1300, 300, 0], done: true, up: 980, dist: 13800, route: { key: 'x.berg', name: 'Beispielberg' } }) : unit(d, w, 'locker/90', false); else if (wd === 6 && r < .35) rides.push({ id: d + 'lauf', start: noon(d), sport: 'run', name: 'Lauf', dur: 2400 + Math.round(rnd() * 900), dist: 6200 + Math.round(rnd() * 2500), up: 40, tss: 0, np: 0, best: {} });
  }
  plan.sessions.filter(s => s.d < today).forEach((s, i) => { const w = 48 + Math.floor(i / 4); if (i !== 6) unit(s.d, w, i === 9 ? 'locker/50' : s.ref, i !== 9); });
  // Beim letzten Training ist der Puls zu hoch, damit man sieht, wie der Plan darauf reagiert
  const last = rides.at(-1)!, m = matchUp(plan, rides, today); efforts[last.id] = { at: last.start, w: 150, hr: Math.round((.35 + .55 * 150 / real(52)) * 188 + 19), n: 20 };
  return { plan: adapt({ ...plan, seen: last.start - 1 }, plan.sessions.map((s, i) => ({ ...s, ...m[i] })), rides, efforts, formWord(fitness(rides, today)), today, 210, 188), rides, efforts };
}
