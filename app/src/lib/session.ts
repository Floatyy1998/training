import { Store, load, save } from './store';
import { debug } from './debug';
import { moving, type Part } from './parts';
import { rideTime, runTime } from './eta';
import { MOVING, belt, strap, trainer, clicker } from './ble';
import { gearGrade, median, OWN, RATIOS, START_GEAR, Steady, WHEEL } from './gears';
import { Calm } from './calm';
import { ascent, at, climbs, decode, encode, interp, length, type Climb, type Track } from './geo';
import { effortOf, type Effort } from './adapt';
import { avg, bestAvg, fillHr, hrZones, normalized, powerZones, rideStep, runKcalMin, tss } from './metrics';
import { headline, judge, type Found, type Span } from './results';
import { totalTime, wattsAt, type Step, type TestKind, type Workout } from './workouts';
import { floor, guard, stepsOf, watch, zoneWorkout, ZONE_PLANS, type Guard } from './zones';
import type { Series } from './tcx';

export type Sport = 'bike' | 'run';
export type RouteInfo = { key: string; name: string; track: Track; vis: 'private' | 'friends' | 'public'; poly: string };
export type Ghost = { name: string; color: string; t: number[]; d: number[]; dur: number };
export type Settings = { ftp: number; weight: number; bikeWeight: number; /** Maximale Herzfrequenz, null solange nichts eingetragen ist */ hrMax: number | null; stride: number; feel: number; live: boolean; shareHr: boolean; vis: 'friends' | 'private'; sound: boolean; pace: number; ease: number; /** Höchste Neigung des Laufbands in %, falls es sie nicht selbst meldet */ maxInc: number; /** Mit Tier unterwegs, siehe tierwahl.ts */ petOn: boolean; pet: string };
export const DEFAULTS: Settings = { ftp: 200, weight: 75, bikeWeight: 9, hrMax: null, stride: 80, feel: 100, live: true, shareHr: false, vis: 'friends', sound: true, pace: 3, ease: 4, maxInc: 12, petOn: false, pet: '' };
export type Result = {
  sport: Sport; name: string; start: number; parts?: Part[]; dur: number; dist: number; up: number; kcal: number;
  avgW: number; np: number; maxW: number; avgCad: number; avgV: number; tss: number; best: Record<string, number>;
  avgHr: number; maxHr: number; hr: number[] | null; series: Series; done: boolean; /** Strecke von vorn: so viele ganze Runden vor der letzten */ laps?: number; demo: boolean; steps: number;
  route: { key: string; name: string; vis: RouteInfo['vis']; poly: string } | null; workoutName: string | null; /** Einheit der Sammlung, daran erkennt der Trainingsplan sie wieder */ workoutId?: string | null; /** Sekunden je Leistungszone */ zones?: number[] | null; /** Ergebnis eines Leistungstests */ test?: Found | null; /** Puls bei gleichmäßiger Leistung, nur für einen selbst */ effort?: Effort | null; /** Der Wert zum Vergleichen */ testResult?: { kind: TestKind; w: number } | null;
};
type Status = 'idle' | 'running' | 'paused' | 'done';
type Raw = Series & { h: number[]; e: number[] };
/** Laufendes Training, wie es alle paar Sekunden gesichert wird. Ältere Fassungen kannten die letzten Felder noch nicht */
type Meta = Pick<Result, 'sport' | 'start' | 'demo' | 'route' | 'workoutName' | 'done'> & { elapsed: number; dist: number; laps?: number; up: number; kcal: number; parts?: Part[]; workoutId?: string | null; at?: number; step?: number; rest?: number; mode?: 'grade' | 'erg'; manual?: number; base?: number | null; /** Pulsgeregelt: Anteil und Startwert des Abschnitts */ k?: number; w?: number; /** Leistungstest und seine Abschnitte bisher */ test?: TestKind | null; spans?: Span[] };
/** Was sich unterwegs nicht ändert, wird nur beim Start gesichert */
type Fixed = { start: number; pts: string | null; ghost: Ghost | null; workout: Workout | null; steps?: Step[] };
export type Held = { raw: Raw; meta: Meta; at: number; track: Track | null; ghost: Ghost | null; workout: Workout | null; steps: Step[] };
/** So lange lässt sich ein unterbrochenes Training fortsetzen, danach nur noch speichern */
const RESUME = 12 * 3600000;
const emptyRaw = (): Raw => ({ t: [], d: [], v: [], w: [], c: [], g: [], h: [], e: [] });

class Session extends Store {
  status: Status = 'idle'; sport: Sport = load('sport', 'bike'); route: RouteInfo | null = null; workout: Workout | null = null; ghost: Ghost | null = null;
  settings: Settings = { ...DEFAULTS, ...load<Partial<Settings>>('settings', {}) };
  elapsed = 0; dist = 0; up = 0; kcal = 0; v = 0; grade = 0; ele = 0; start = 0; autoPaused = false; finished = false; /** Strecke von vorn: So oft ist die Strecke in diesem Training schon ganz geschafft. Läuft am Ziel noch ein Plan, geht es am Start weiter, und das Training endet erst mit dem Plan */ laps = 0; demo = false; /** Bis zu diesem Zeitpunkt wartet die Vorführung, weil die 3D-Welt noch lädt. Achtmal so schnell liefe sie der Gegend sonst davon */ wartetBis = 0;
  /** Virtuell schalten, gemerkt pro Gerät */ gears = load('gears', false); gear = load('gear', START_GEAR); /** Steigung, die der Trainer nachbilden soll, vor seiner Grenze */ load = 0;
  private own = load('eigengang2', OWN); private owns: number[] = []; private steady = new Steady(); /** Zuletzt feste Watt, in ms */ private heldAt = 0; private roll = 0;
  mode: 'grade' | 'erg' = 'grade'; manual = 0; erg = load('erg', 150);
  /** Name des Trainings, bleibt auch nach dessen Ende */ private did: string | null = null; private didId: string | null = null; private pulse: Guard = guard(); private hands = 0; private demoHr = 0;
  /** Leistungstest, der gerade läuft, und seine Abschnitte */ private test: TestKind | null = null; private spans: Span[] = []; private weak = 0; private freeGrade = 2;
  steps: Step[] = []; step = 0; rest = 0; climbs: Climb[] = [];
  result: Result | null = load<Result | null>('result', null);
  /** Durch Neuladen oder Absturz unterbrochenes Training, bis man es fortsetzt, speichert oder verwirft */
  held: Held | null = null; private tabs: BroadcastChannel | null = null;
  /** Sekunden, bis das Laufband startet. 0: es wird nicht gezählt */
  count = 0; private timer = 0;
  strideFrom: number | null = null; private parts: Part[] = [];
  private goalLeft: number | null = null; private goalAt = -99; private meanV = 0; private meanW = 0;
  private raw = emptyRaw(); private last = 0; private still = 0; private savedAt = 0; private tracedAt = 0; private audio: AudioContext | null = null; private lock: WakeLockSentinel | null = null;

  constructor() {
    super();
    const d = load<{ raw: Raw; meta: Meta } | null>('draft', null), n = d?.raw?.t?.length ?? 0;
    if (d && n > 20 && !d.meta.demo) {
      const f = load<Fixed | null>('draftFix', null), fix = f?.start === d.meta.start ? f : null, w = fix?.workout as (Workout & { z2?: number }) | null | undefined;
      this.held = { ...d, at: d.meta.at ?? d.meta.parts?.at(-1)?.bis ?? d.meta.start + d.meta.elapsed * 1000, track: fix?.pts ? decode(fix.pts) : null, ghost: fix?.ghost ?? null, workout: w?.z2 ? zoneWorkout(2, w.z2) : w ?? null, steps: fix?.steps ?? [] };
      this.sport = d.meta.sport; if (d.meta.done && !this.result) this.keepHeld();
    }
    // Läuft das Training noch in einem anderen Tab, gehört es dorthin
    try {
      this.tabs = new BroadcastChannel('rampe'); this.tabs.postMessage('frage');
      this.tabs.onmessage = e => { if (e.data === 'frage') { if (this.status !== 'idle') this.tabs!.postMessage('meins'); } else if (this.held) { this.held = null; this.emit(); } };
    } catch { /* nicht unterstützt */ }
    clicker.onShift = d => this.shift(d); clicker.onReady = () => this.setGears(true);
    setInterval(() => this.tick(), 250);
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.store(); else if (this.status === 'running') this.wake(); });
    addEventListener('pagehide', () => this.store());
  }
  setSettings(s: Partial<Settings>) { this.settings = { ...this.settings, ...s }; save('settings', this.settings); this.emit(); }
  setSport(s: Sport) { if (this.status !== 'idle') return; this.sport = s; save('sport', s); if (s === 'run' && !this.workout?.pulse) this.workout = null; this.ghost = null; this.emit(); }
  setRoute(r: RouteInfo | null) { if (this.status !== 'idle') return; this.route = r; this.ghost = null; this.emit(); }
  setWorkout(w: Workout | null) { if (this.status !== 'idle') return; this.workout = w; this.emit(); }
  /** Training aussuchen und die Sportart dazu. Eine Strecke der anderen Sportart passt dann nicht mehr */
  choose(w: Workout, sport: Sport) { if (this.status !== 'idle') return; if (this.sport !== sport) this.setSport(sport); this.setWorkout(w); }
  /** Abschnitte des gewählten Trainings mit den aktuellen Einstellungen */
  get plan() { return this.workout ? stepsOf(this.workout, this.sport, this.settings.ftp) : []; }
  setGhost(g: Ghost | null) { if (this.status !== 'idle') return; this.ghost = g; this.emit(); }

  get device() { return this.sport === 'bike' ? trainer : belt; }
  get power() { return this.sport === 'bike' ? trainer.power : null; }
  private calm = new Calm();
  /** Watt für die Anzeige: bei festen Watt das Mittel der letzten zwei Sekunden, sonst der echte Wert. Der Trainer schwankt beim Halten um ein paar Watt, die Anzeige soll dabei ruhig bleiben */
  get shownPower() { const w = this.power; return w === null || this.target === null || this.status !== 'running' ? w : this.calm.value ?? w; }
  get cadence() { return this.sport === 'bike' ? trainer.cadence : null; }
  get hr() { return this.demo && this.demoHr ? Math.round(this.demoHr) : strap.bpm; }
  get total() { return this.route ? length(this.route.track) : 0; }
  /** Ort auf der Strecke. Über mehrere Runden zählt dist weiter, pos beginnt wieder vorn */
  get pos() { return this.dist - this.laps * this.total; }
  get target() { return this.sport === 'run' ? null : this.now ? this.now.free ? null : Math.round(wattsAt(this.now, this.rest) * this.share) : this.mode === 'erg' ? this.erg : null; }
  /** Aktueller Abschnitt */
  get now(): Step | undefined { return this.steps[this.step]; }
  private get guarded() { return !!this.now?.hr; }
  private get share() { return this.guarded ? this.pulse.k : 1; }
  /** Gewählte Herzfrequenzzone beim Zonentraining */
  get zone() { const z = this.workout?.pulse?.zone, max = this.settings.hrMax; return z && max ? hrZones(max)[z - 1] : null; }
  /** Tempo in km/h, das der Plan auf dem Laufband höchstens erlaubt */
  private get cap() { const st = this.now; return this.sport === 'run' && this.workout?.pulse && st ? (belt.base ?? this.settings.pace) * st.w / 100 * this.share : null; }
  /** Was der Puls gerade macht, für Handy und zweiten Bildschirm */
  get zoneNote() {
    const st = this.now, plan = this.workout?.pulse; if (!plan || !st) return null; const bike = this.sport === 'bike', p = this.pulse, n = plan.zone, top = this.zone?.hi ?? 0, low = this.zone?.lo ?? 0, end = n < 5 ? `an der Grenze zu Zone ${n + 1}` : 'an deinem Maximum', de = (v: number) => v.toLocaleString('de-DE', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    if (!st.hr) return st.part === 3 ? 'Erhol dich, der Puls regelt wieder im nächsten Block.' : this.steps.slice(this.step).some(x => x.hr) ? 'Der Puls regelt erst im Hauptteil.' : 'Lass es locker ausklingen.';
    if (!this.hr) return `Kein Pulssignal. ${bike ? 'Die Watt bleiben' : 'Das Tempo bleibt'}, bis es wieder da ist.`;
    if (!bike && !this.demo && !belt.canSpeed) return p.mean > top - 3 ? `Dein Puls ist ${end}. Stell das Band etwas langsamer.` : `Zone ${n} geht bei dir bis Puls ${top}.`;
    if (p.k <= floor(this.sport) && p.mean > top) return bike ? `Dein Puls bleibt auch mit wenig Watt über Zone ${n}. Mach eine kurze Pause.` : `Dein Puls bleibt auch bei langsamem Tempo über Zone ${n}. Mach eine kurze Pause oder nimm eine flachere Strecke.`;
    if (p.k < 1) { const base = belt.base ?? this.settings.pace; return bike ? `Wegen deines Pulses gerade ${st.w - this.target!} Watt weniger. Zone ${n} geht bis ${top}.` : `Wegen deines Pulses höchstens ${de(base * p.k)} statt ${de(base)} km/h. Zone ${n} geht bis ${top}.`; }
    // Hoch regelt der Puls nie, das entscheidet man selbst. Er braucht aber ein paar Minuten, bis er oben ist
    if (p.mean && p.mean < low - 2 && st.s - this.rest > Math.min(300, st.s * .6)) return `Dein Puls ist noch unter Zone ${n}, die beginnt bei ${low}. Wenn es sich gut anfühlt, ${bike ? 'nimm ein paar Watt mehr' : 'lauf etwas schneller'}.`;
    return `Zone ${n} geht bei dir bis Puls ${top}. Kommst du nah heran, wird es leichter.`;
  }
  /** Was im aktuellen Abschnitt zu tun ist, für Handy und zweiten Bildschirm */
  get hint() {
    const st = this.now, nx = this.steps[this.step + 1]; if (!st) return null; const z = this.zoneNote; if (z) return z;
    if (st.ladder) return 'Fahr weiter, bis du die Watt nicht mehr halten kannst. Dann drück den Knopf.';
    if (st.free) { const l = this.spans.at(-1), w = st.test && l?.[2] === this.step ? this.raw.w.slice(Math.round(l[0])) : []; return `Der Trainer hält hier keine Watt, du bestimmst selbst. ${w.length > 9 ? `Bisher ${Math.round(avg(w))} Watt im Schnitt` : `Richtwert etwa ${st.w} Watt`}.`; }
    const s = nx?.s ?? 0; return nx ? `Danach ${nx.name}, ${nx.free ? 'frei' : nx.to === undefined ? nx.w + ' Watt' : `${nx.w} bis ${nx.to} Watt`} für ${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}.` : 'Danach ist das Training zu Ende.';
  }
  /** Startwert ändern, der Puls regelt von dort weiter */
  addWatts(d: number) { const st = this.now; if (!st) return; const w = Math.max(trainer.min, Math.min(trainer.max, st.w + d)); this.steps = this.steps.map((x, i) => i === this.step || st.hr && x.hr ? { ...x, w } : x); this.drive(); this.emit(); }
  get stepCount() { return Math.round(this.dist * 100 / this.settings.stride); }
  get ghostDist() { return this.ghost ? interp(this.ghost.t, this.ghost.d, this.elapsed) : 0; }
  /** Sekunden Vorsprung (positiv) oder Rückstand auf den Geist */
  get ghostGap() { return this.ghost && !this.laps && this.dist > 20 ? interp(this.ghost.d, this.ghost.t, this.dist) - this.elapsed : null; }
  get climb() { return this.climbs.find(c => this.pos < c.to) ?? null; }
  /** Geschätzte Sekunden bis ins Ziel, null ohne Strecke oder in den ersten Sekunden */
  get left() { return this.goalLeft === null ? null : Math.max(1, Math.round(this.goalLeft - (this.elapsed - this.goalAt))); }
  /** Mit dem Schnitt der letzten Minuten und den Steigungen, die noch kommen */
  private guess(dt: number) {
    const r = this.route, s = this.settings, k = 1 - Math.exp(-dt / Math.min(this.sport === 'run' ? 30 : 150, Math.max(dt, this.elapsed)));
    this.meanV += (this.v - this.meanV) * k; this.meanW += ((this.power ?? 0) - this.meanW) * k;
    if (!r || this.elapsed < 10) { this.goalLeft = null; this.goalAt = -99; return; }
    if (this.elapsed - this.goalAt < 5) return;
    this.goalAt = this.elapsed;
    if (this.sport === 'bike') this.goalLeft = this.meanW < 20 ? null : rideTime(r.track, this.pos, this.v, this.meanW, s.weight + s.bikeWeight);
    else this.goalLeft = this.meanV < MOVING ? null : runTime(r.track, this.pos, g => belt.speedAt(Math.min(g, this.maxSlope), s.ease) ?? this.meanV);
  }
  /** Steiler geht das Laufband nicht */
  get maxSlope() { return belt.canIncline ? belt.maxInc : this.settings.maxInc; }
  /** Steigung, nach der das Band langsamer wird: die der Strecke, höchstens so steil wie das Band kann */
  get easeGrade() { return Math.min(this.grade, this.maxSlope); }
  /** Neigung, auf der man wirklich läuft: gemeldet vom Band, sonst die der Strecke, höchstens so steil wie das Band kann */
  get slope() { return belt.incline ?? Math.min(this.grade, this.maxSlope); }
  private slopeOf(g: number) { return Math.min(g, this.settings.maxInc); }
  get trail() { return this.raw; }

  begin(demo = false) {
    if (this.status !== 'idle') return;
    if (demo) this.device.startDemo();
    if (this.device.state !== 'on') return;
    this.demo = this.device.demo; this.raw = emptyRaw();
    Object.assign(this, { elapsed: 0, dist: 0, laps: 0, up: 0, kcal: 0, v: 0, step: 0, start: Date.now(), parts: [], last: Date.now(), still: 0, finished: false, goalLeft: null, goalAt: -99, meanV: 0, meanW: 0, autoPaused: false, strideFrom: null, manual: 0, mode: 'grade', gear: START_GEAR, roll: 0, owns: [], heldAt: 0, spans: [], weak: 0, freeGrade: 2 }); this.steady.clear();
    this.steps = this.plan; this.rest = this.steps[0]?.s ?? 0; this.test = this.steps.length ? this.workout!.test ?? null : null;
    this.did = this.steps.length ? this.workout!.name : null; this.didId = this.steps.length ? this.workout!.id : null; this.pulse = guard(); this.hands = belt.hands; this.demoHr = this.workout?.pulse && demo ? 88 : 0; belt.cap = null; this.tilt();
    if (this.sport === 'run' && !this.demo) { belt.base = this.settings.pace; belt.tilt = null; belt.freshInc(); }
    this.go();
  }
  private go() {
    this.climbs = this.route ? climbs(this.route.track) : [];
    try { this.audio ??= new AudioContext(); this.audio.resume(); } catch { /* ohne Ton */ }
    if (!this.demo) { const r = this.route; save('draftFix', { start: this.start, pts: r && encode(r.track), ghost: this.ghost, workout: this.steps.length ? this.workout : null, steps: this.steps } satisfies Fixed); this.tabs?.postMessage('meins'); }
    debug.add(`Training: los, ${this.sport}, ${this.route?.name ?? 'ohne Strecke'}, ${this.steps.length ? `Plan ${this.did} mit ${this.workout?.scale ?? 100} %` : 'ohne Plan'}, Schaltung ${this.gears ? 'an' : 'aus'}, Gewicht ${this.settings.weight}+${this.settings.bikeWeight} kg, Gefühl ${this.settings.feel} %`);
    this.status = 'running'; this.locate(); this.drive(); this.wake(); this.launch(); this.emit();
  }
  /** Zwischenstand sichern, damit nach Neuladen oder Absturz nichts fehlt */
  private store() {
    if ((this.status !== 'running' && this.status !== 'paused') || this.demo || !this.raw.t.length) return;
    this.savedAt = Date.now(); const r = this.route;
    save('draft', { raw: this.raw, meta: { sport: this.sport, start: this.start, demo: false, elapsed: this.elapsed, dist: this.dist, up: this.up, kcal: this.kcal, parts: this.parts, done: this.finished, laps: this.laps, route: r && { key: r.key, name: r.name, vis: r.vis, poly: r.poly }, workoutName: this.did, workoutId: this.didId,
      at: this.savedAt, step: this.steps.length ? this.step : -1, rest: this.rest, mode: this.mode, manual: this.manual, base: this.sport === 'run' ? belt.base : null, ...(this.workout?.pulse && this.now ? { k: this.pulse.k, w: this.now.w } : {}), test: this.test, spans: this.spans } satisfies Meta });
  }
  /** Fehlt die Strecke, muss sie erst nachgeladen werden */
  get heldReady() { const h = this.held; return !!h && (!h.meta.route || !!h.track); }
  get heldFresh() { return !!this.held && Date.now() - this.held.at < RESUME; }
  setHeldTrack(t: Track) { if (this.held) { this.held = { ...this.held, track: t }; this.emit(); } }
  /** Gesicherte Werte übernehmen. Start, Zeit, Strecke und Abschnitte bleiben: Es ist weiter dasselbe Training */
  private restore(h: Held) {
    const m = h.meta;
    this.route = m.route && h.track ? { ...m.route, track: h.track } : null; this.ghost = h.ghost; this.raw = h.raw;
    Object.assign(this, { sport: m.sport, demo: false, start: m.start, elapsed: m.elapsed, dist: m.dist, up: m.up, kcal: m.kcal, parts: m.parts ?? [], finished: m.done, laps: m.laps ?? 0, did: m.workoutName, didId: m.workoutId ?? null, test: m.test ?? null, spans: m.spans ?? [] });
    this.held = null;
  }
  /** An derselben Stelle weitermachen */
  continueHeld() {
    const h = this.held; if (!h || this.status !== 'idle' || !this.heldReady || !this.heldFresh || this.device.state !== 'on') return;
    this.restore(h); const m = h.meta; let plan = h.workout && (m.step ?? -1) >= 0 ? h.steps.length ? h.steps : stepsOf(h.workout, m.sport, this.settings.ftp) : [];
    const st = plan[m.step ?? -1]; if (m.w !== undefined && st) plan = plan.map(x => x === st || st.hr && x.hr ? { ...x, w: m.w! } : x);
    this.workout = plan.length ? h.workout : null; this.steps = plan; this.step = plan.length ? Math.min(m.step!, plan.length - 1) : 0; this.rest = plan.length ? m.rest ?? plan[this.step].s : 0;
    Object.assign(this, { v: 0, last: Date.now(), still: 0, goalLeft: null, goalAt: -99, meanV: m.elapsed ? m.dist / m.elapsed : 0, meanW: avg(h.raw.w.slice(-300)), autoPaused: false, strideFrom: null, manual: m.manual ?? 0, mode: m.mode ?? 'grade', weak: 0 });
    this.pulse = guard(m.k); this.hands = belt.hands;
    if (this.sport === 'run') { belt.tilt = null; belt.freshInc(); this.locate(); belt.base = m.base ?? this.settings.pace; belt.cap = this.cap; belt.takeOver(m.base ?? this.settings.pace, this.easeGrade, this.settings.ease); }
    this.go(); this.store();
  }
  /** Nicht weitermachen, nur das Bisherige behalten */
  keepHeld() {
    const h = this.held; if (!h) return; this.restore(h);
    this.result = this.summarize(h.meta.route, h.meta.workoutName); save('result', this.result); this.forget(); this.reset(); this.emit();
  }
  dropHeld() { this.held = null; this.forget(); this.emit(); }
  private forget() { save('draft', null); save('draftFix', null); this.tabs?.postMessage('meins'); }
  /** Laufband hörbar ankündigen, dann starten. Die Zeit läuft erst, wenn es sich bewegt */
  launch() {
    clearTimeout(this.timer); this.count = 0;
    if (this.status !== 'running' || this.sport !== 'run' || this.demo) return;
    this.still = 9; this.autoPaused = !belt.rolling; belt.base ??= this.settings.pace; if (!belt.needsStart) return;
    if (belt.ownTimer) { belt.go(); return; } // zählt selbst, nicht doppelt warten
    const step = () => {
      if (belt.state !== 'on') this.count = 0;
      else if (--this.count) { this.beep(880, 150); this.timer = window.setTimeout(step, 1000); }
      else { this.beep(1320, 500); belt.go(); }
      this.emit();
    };
    this.count = 3; this.beep(880, 150); this.timer = window.setTimeout(step, 1000); this.emit();
  }
  /** Radtrainer freigeben oder Laufband anhalten. Wurde nur gezählt, steht das Band noch */
  private halt(soft: boolean) {
    const counting = this.count > 0; clearTimeout(this.timer); this.count = 0;
    if (this.sport === 'bike') trainer.release(); else if (!this.demo && !(counting && !belt.rolling)) belt.halt(soft);
  }
  pause() { if (this.status === 'running') { debug.add('Training: Pause'); this.status = 'paused'; this.halt(true); this.store(); this.emit(); } }
  resume() { if (this.status === 'paused') { debug.add('Training: weiter'); this.status = 'running'; this.last = Date.now(); this.still = 0; this.drive(); this.wake(); this.launch(); this.emit(); } }
  /** stop: Laufband anhalten. Am Ende der Strecke nicht, damit es nicht unerwartet unter den Füßen bremst */
  finish(stop = true) {
    if (this.status !== 'running' && this.status !== 'paused') return; debug.add('Training: Ende'); debug.conclude();
    if (stop || this.sport === 'bike') this.halt(false);
    this.lock?.release().catch(() => {}); this.lock = null;
    if (this.device.demo) this.device.disconnect();
    const r = this.route, res = this.raw.t.length > 5 ? this.summarize(r && { key: r.key, name: r.name, vis: r.vis, poly: r.poly }, this.did) : null;
    this.result = res; save('result', res); this.forget(); this.reset(); this.emit();
  }
  clearResult() { this.result = null; save('result', null); this.emit(); }
  private reset() { this.status = 'idle'; this.steps = []; this.elapsed = this.dist = this.up = this.kcal = this.v = 0; this.finished = false; this.laps = 0; this.raw = emptyRaw(); this.test = null; this.spans = []; belt.cap = null; }

  /** Weiter zum nächsten Abschnitt. Beim Stufentest heißt das: Es geht nicht mehr, ab zum Ausfahren */
  skip() { if (!this.steps.length) return; if (this.now?.ladder) while (this.steps[this.step + 1]?.ladder) this.step++; this.nextStep(0); }
  /** Ohne Strecke braucht man in freien Abschnitten etwas Steigung, sonst tritt man ins Leere */
  private tilt() { if (this.sport === 'bike' && !this.route && this.steps.length) this.manual = this.now?.free ? this.freeGrade : 0; }
  private nextStep(over: number) {
    // Nach dem Ausklang nicht wieder schneller werden
    const slow = this.cap; if (slow !== null && this.step + 1 >= this.steps.length) { belt.cap = null; belt.setBase(slow); }
    if (++this.step >= this.steps.length) { /* Nach der ersten Runde endet das Training mit dem Plan */ if (this.laps) this.finished = true; else this.beep(1320, 900); this.steps = []; this.workout = null; this.mode = 'grade'; this.locate(); this.drive(); return; }
    // Nach einer Pause steigt der Puls erst wieder, bevor er etwas aussagt
    if (this.now!.hr && this.steps[this.step - 1].part === 3) this.pulse = { ...this.pulse, wait: Math.max(45, this.pulse.wait) };
    this.weak = 0; this.tilt(); this.locate(); this.rest = this.steps[this.step].s + over; this.beep(1320, 400); this.drive();
  }
  setGears(on: boolean) { this.gears = on; save('gears', on); this.drive(); this.emit(); }
  /** Gang, der gerade wirkt. null ohne virtuelle Schaltung und bei festen Watt */
  get shifted() { return this.sport === 'bike' && this.gears && this.target === null ? this.gear : null; }
  /** Schalten. Hält der Trainer feste Watt, ob von Hand oder nach Plan, ist die Schaltung aus */
  shift(d: 1 | -1) {
    if (this.shifted === null || this.status === 'idle') return;
    const to = Math.max(1, Math.min(RATIOS.length, this.gear + d)); if (to === this.gear) return;
    debug.add(`Gang ${this.gear} auf ${to}`); this.gear = to; save('gear', to); this.drive(); this.emit();
  }
  /** Tempo der Rolle glätten und die echte Übersetzung messen, damit der Gang am Rad egal ist */
  private measure(dt: number) {
    // Bei festen Watt meldet der KICKR kein Tempo der Rolle, sondern eins, das er aus der Leistung errechnet. Dann zählt nur die Trittfrequenz, auch noch kurz danach
    const ms = Date.now(); if (this.target !== null) this.heldAt = ms; const real = ms - this.heldAt > 6000, speed = real ? trainer.speed : null;
    const cad = this.cadence, now = speed || (cad ?? 0) / 60 * WHEEL * this.own; this.roll += (now - this.roll) * (1 - Math.exp(-dt / 1.5));
    if (!real) this.steady.clear(); const q = this.demo || !real ? null : this.steady.add(ms / 1000, speed, cad, this.power); if (q === null) return;
    this.owns.push(q); if (this.owns.length > 32) this.owns.shift();
    if (this.owns.length >= 16) { const m = median(this.owns); if (Math.abs(m - this.own) > .08) { this.own = m; save('eigengang2', m); } }
  }
  setMode(m: 'grade' | 'erg') { debug.add(m === 'erg' ? `Feste Watt: ${this.erg}` : 'Nach Strecke'); this.mode = m; this.drive(); this.emit(); }
  setErg(w: number) { this.erg = Math.min(trainer.max, Math.max(trainer.min, Math.round(w))); debug.add(`Feste Watt: ${this.erg}`); save('erg', this.erg); this.drive(); this.emit(); }
  setManual(g: number) { this.manual = Math.max(-10, Math.min(20, g)); if (this.now?.free) this.freeGrade = this.manual; this.locate(); this.drive(); this.emit(); }
  /** 100 Schritte zählen und daraus die Schrittlänge bestimmen */
  measureStride(): string {
    if (this.strideFrom === null) { if (this.v < .3) return 'Geh oder lauf erst mit gleichmäßigem Tempo los.'; this.strideFrom = this.dist; this.emit(); return 'Zähl jetzt jeden Schritt, links und rechts. Drück beim hundertsten.'; }
    const cm = Math.round(this.dist - this.strideFrom); this.strideFrom = null;
    if (cm < 20 || cm > 200) { this.emit(); return 'Das Ergebnis passt nicht. Miss bitte noch einmal.'; }
    this.setSettings({ stride: cm }); return `Gemessen und gespeichert: ${cm} cm pro Schritt.`;
  }

  private locate() {
    if (this.route) { const p = at(this.route.track, this.pos); this.grade = p.g; this.ele = p.ele; }
    else this.grade = this.sport === 'run' ? belt.incline ?? 0 : this.manual;
  }
  private drive() {
    if (this.status !== 'running') return;
    if (this.sport === 'run') { belt.follow(this.route ? this.grade : null); belt.cap = this.cap; belt.steer(this.easeGrade, this.settings.ease); return; }
    const w = this.target; trainer.mass = this.settings.weight + this.settings.bikeWeight;
    // Bergab nur halb weitergeben, sonst tritt man auf der Rolle ins Leere
    if (w !== null) trainer.want({ kind: 'erg', value: w });
    else {
      const feel = this.route ? this.settings.feel / 100 : 1, s = this.settings;
      this.load = this.gears ? gearGrade(this.grade * feel, this.gear, this.own, this.roll, s.weight + s.bikeWeight) : (this.grade < 0 ? this.grade / 2 : this.grade) * feel;
      trainer.want({ kind: 'sim', value: Math.round(Math.max(-6, Math.min(trainer.maxG, this.load)) * 10) / 10 });
    }
  }

  private tick() {
    const now = Date.now(); if (this.status !== 'running') { if (this.status === 'paused') trainer.pump(); return; }
    if (now - this.last > 1500) debug.add(`Der Browser hat ${((now - this.last) / 1000).toFixed(1)} s ausgesetzt`);
    let dt = Math.min(5, (now - this.last) / 1000); this.last = now;
    const wish = debug.on && this.sport === 'bike' ? trainer.wish : null; if (wish && trainer.wayNow) debug.check.sample({ t: now / 1000, way: trainer.wayNow, kind: wish.kind, want: wish.value, w: this.power, cad: this.cadence, v: trainer.speed, kg: trainer.mass });
    if (debug.on && this.sport === 'bike' && now - this.tracedAt >= 2000) { this.tracedAt = now; const f = (v: number | null, n = 1) => v === null ? '–' : v.toFixed(n); debug.add(`Fahrt ${f(this.elapsed, 0)} s: ${this.target === null ? `Steigung ${f(this.grade)} %, ${this.gears ? `Gang ${this.gear}, echte Übersetzung ${f(this.own, 2)}, ` : ''}soll ${f(this.load)} %` : `soll ${this.target} Watt`}, ist ${f(this.power, 0)} Watt, ${f(this.cadence, 0)} U/min, Rolle ${f(trainer.speed === null ? null : trainer.speed * 3.6)} km/h, Seite ${f(this.v * 3.6)} km/h`); }
    if (this.demo) { if (now < this.wartetBis) { this.emit(); return; } this.simulate(); dt *= DEMO_SPEED; }
    if (this.device.state !== 'on') { this.emit(); return; } // Zeit läuft nur mit Verbindung
    trainer.pump(); if (this.sport === 'bike' && this.gears) this.measure(dt);
    const w = this.power ?? 0, before = this.v, s = this.settings; this.calm.add(now / 1000, this.target === null ? null : this.power);
    this.v = this.sport === 'bike' ? rideStep(this.v, w, this.grade, s.weight + s.bikeWeight, dt) : belt.speed ?? 0;
    // Bergab nicht von allein aus dem Stand losrollen
    if (this.sport === 'bike' && before < .3 && w < 5 && !(this.cadence ?? 0)) this.v = 0;
    // Die Zeit läuft nur, solange man tritt oder das Band läuft. Auf dem Rad zählt das Treten, nicht das errechnete Tempo: Das rollt nach dem Aufhören noch lange aus
    const idle = this.sport === 'run' ? this.v < MOVING : (this.cadence ?? 0) < 1;
    this.still = idle && w < 5 ? this.still + dt : 0;
    // Nur beim Stufentest bleibt es dabei: Dort erkennt der Test am Aufhören, dass es nicht mehr geht
    this.autoPaused = this.still > 3 && !this.now?.ladder;
    if (this.autoPaused) { if (this.sport === 'bike') this.v = 0; this.emit(); return; }
    const move = (before + this.v) / 2 * dt, oldEle = this.ele, oldGrade = this.grade;
    this.elapsed += dt; this.dist += move; this.parts = moving(this.parts, Date.now(), move);
    /* Am Ziel: Läuft noch ein Plan, beginnt die Strecke von vorn. Kilometer und Höhenmeter zählen weiter */ let wrap = false;
    if (this.route && this.total > 0 && this.pos >= this.total) { if (this.steps.length) { this.laps++; wrap = true; this.goalAt = -99; } else { this.dist = (this.laps + 1) * this.total; this.finished = true; } }
    this.locate(); this.guess(dt);
    /* Der Sprung vom Ziel zurück an den Start ist kein Anstieg */ this.up += this.route ? wrap ? 0 : Math.max(0, this.ele - oldEle) : move * Math.max(0, oldGrade) / 100;
    this.kcal += this.sport === 'bike' ? w * dt / 1000 : runKcalMin(this.v, this.slope, s.weight) / 60 * dt;
    if (this.workout?.pulse && this.steps.length) this.regulate(dt);
    if (this.now?.test) { const key = this.now.ladder ? -1 : this.step, l = this.spans.at(-1); if (l?.[2] === key) l[1] = this.elapsed; else this.spans.push([this.elapsed - dt, this.elapsed, key]); }
    // Stufentest: Wer zehn Sekunden kaum noch tritt, ist fertig
    if (this.now?.ladder) { this.weak = w < this.target! * .5 && this.rest < 55 ? this.weak + dt : 0; if (this.weak > 10) this.skip(); }
    if (this.steps.length) {
      const b = Math.ceil(this.rest); this.rest -= dt; const n = Math.ceil(this.rest);
      if (n !== b && n >= 1 && n <= 3) this.beep(880, 120);
      if (this.rest <= 0) this.nextStep(this.rest);
    }
    this.record(w); this.drive();
    if (now - this.savedAt > 10000) this.store();
    if (this.finished) { this.beep(1320, 900); this.finish(false); return; }
    this.emit();
  }
  /** Pulsgeregelt: Anteil anpassen. Drückt jemand am Laufband selbst, gilt dessen Tempo als neuer Startwert */
  private regulate(dt: number) {
    if (this.sport === 'run' && belt.hands !== this.hands) { this.hands = belt.hands; this.pulse = { ...this.pulse, k: 1, wait: 45 }; this.steps = this.steps.map((x, i) => i === this.step ? { ...x, w: 100 } : x); }
    const top = this.zone?.hi; if (top) this.pulse = watch(this.pulse, this.hr, dt, top, floor(this.sport), this.guarded && (this.sport === 'bike' || this.demo || belt.canSpeed));
  }
  private record(w: number) {
    const r = this.raw, sec = Math.floor(this.elapsed);
    // Eine Zeile pro Sekunde, Lücken mit dem aktuellen Wert füllen
    for (let t = r.t.length; t <= sec; t++) {
      const prev = r.d[r.d.length - 1] ?? 0, d = prev + (this.dist - prev) / (sec - t + 1);
      r.t.push(t); r.d.push(Math.round(d * 10) / 10); r.v.push(Math.round(this.v * 100) / 100); r.w.push(Math.round(w)); r.c.push(Math.round(this.cadence ?? 0));
      r.g.push(Math.round(this.grade * 10) / 10); r.h.push(this.hr ?? 0); r.e.push(Math.round(this.ele));
    }
  }
  private simulate() {
    const t = this.elapsed, st = this.now, zone = this.steps.length ? this.workout?.pulse?.zone : undefined;
    if (this.demoHr) { const e = !zone ? .6 : this.sport === 'bike' ? this.target! / (this.settings.ftp * .65) : st!.w / 100 * this.share * ZONE_PLANS[zone - 1].watt / .65, want = (this.settings.hrMax ?? 190) * (.43 + .275 * e + .02 * Math.min(1, t / 3600)); this.demoHr += (want - this.demoHr) * (1 - Math.exp(-.25 * DEMO_SPEED / 45)); }
    if (this.sport === 'bike') {
      const base = st?.free ? st.w : st?.ladder && this.target! > this.settings.ftp * 1.35 ? 40 : this.target ?? this.settings.ftp * (.72 + Math.max(-.5, Math.min(.35, this.grade * .035)));
      const w = Math.max(0, base + 9 * Math.sin(t / 7) + 6 * Math.sin(t / 2.3)); trainer.feed(Math.round(w), this.shifted ? Math.max(35, Math.min(125, this.v / WHEEL / RATIOS[this.gear - 1] * 60)) : w ? 86 - Math.max(0, this.grade) * 1.4 + 3 * Math.sin(t / 5) : 0);
    } else if (zone) belt.feed(this.cap! / 3.6, this.route ? Math.max(0, Math.round(this.slopeOf(this.grade) * 2) / 2) : 1);
    else belt.feed(Math.max(1.4, 2.9 - Math.max(0, this.grade) * .11 + .1 * Math.sin(t / 9)), this.route ? Math.max(0, Math.round(this.grade * 2) / 2) : 1);
  }
  private summarize(route: Result['route'], workoutName: string | null): Result {
    const r = this.raw, w = r.w, bike = this.sport === 'bike', np = bike ? normalized(w) : 0, hf = fillHr(r.h, 15), hrs = hf.filter(h => h > 0);
    const n = r.t.length, k = Math.max(1, Math.ceil(n / 900)), pick = Array.from({ length: Math.ceil(n / k) }, (_, i) => Math.min(n - 1, i * k));
    if (pick[pick.length - 1] !== n - 1) pick.push(n - 1);
    const mean = (a: number[], i: number) => Math.round(avg(a.slice(i, i + k)));
    const series: Series = { t: pick.map(i => r.t[i]), d: pick.map(i => r.d[i]), v: pick.map(i => r.v[i]), g: pick.map(i => r.g[i]), w: bike ? pick.map(i => mean(w, i)) : [], c: bike ? pick.map(i => mean(r.c, i)) : [] };
    if (!bike) { series.w = pick.map(() => 0); series.c = pick.map(() => 0); }
    const test = this.test && judge(this.test, w, hf, this.spans, this.settings.weight), mark = this.test && test && headline(this.test, test);
    const word = this.sport === 'bike' ? 'Radtraining' : 'Lauf';
    return {
      sport: this.sport, name: route?.name ?? workoutName ?? word, start: this.start, parts: this.parts.map(p => ({ ...p, m: Math.round(p.m) })), dur: Math.round(this.elapsed), dist: Math.round(this.dist), up: Math.round(this.up), kcal: Math.round(this.kcal),
      avgW: Math.round(bike ? avg(w) : 0), np: Math.round(np), maxW: bike ? w.reduce((a, b) => Math.max(a, b), 0) : 0, avgCad: Math.round(avg(r.c.filter(c => c > 0))), avgV: this.elapsed ? this.dist / this.elapsed : 0,
      tss: bike ? Math.round(tss(this.elapsed, np, this.settings.ftp)) : 0,
      best: bike ? Object.fromEntries([5, 15, 30, 60, 120, 300, 600, 1200, 3600].filter(s => n >= s).map(s => [s, Math.round(bestAvg(w, s))])) : {},
      avgHr: Math.round(avg(hrs)), maxHr: hrs.reduce((a, b) => Math.max(a, b), 0), hr: hrs.length > 10 ? pick.map(i => hf[i]) : null,
      series, done: this.finished || this.laps > 0, laps: this.laps, demo: this.demo, steps: this.sport === 'run' ? this.stepCount : 0, route, workoutName, workoutId: this.didId, zones: bike ? powerZones(w, this.settings.ftp) : null, effort: bike ? effortOf(w, hf, this.start) : null, test, testResult: this.test && mark ? { kind: this.test, w: mark } : null,
    };
  }
  private beep(hz: number, ms: number) {
    if (!this.audio || !this.settings.sound) return;
    const o = this.audio.createOscillator(), g = this.audio.createGain(); /* Sanft: eine Oktave tiefer, leise, weich an- und ausklingend statt hart ein- und ausgeschaltet, höchstens eine halbe Sekunde */ const t = this.audio.currentTime, d = Math.min(ms, 500) / 1000; o.frequency.value = hz / 2; g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.09, t + .02); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g); g.connect(this.audio.destination); o.start(t); o.stop(t + d + .02);
  }
  /** Hält die Seite den Bildschirm gerade wach? */
  get awake() { return !!this.lock && !this.lock.released; }
  private async wake() { if (this.awake) return; try { this.lock = await navigator.wakeLock.request('screen'); } catch { /* nicht unterstützt */ } this.emit(); }
  /** Aktueller Abschnitt für den zweiten Bildschirm */
  get planNow() { const st = this.now; return st ? { name: st.name, rest: Math.ceil(this.rest), left: Math.ceil(this.workoutLeft), note: this.hint! } : null; }
  get workoutLeft() { return this.steps.length ? totalTime(this.steps.slice(this.step + 1)) + this.rest : 0; }
}
/** Die Vorführung läuft im Zeitraffer, damit man in Sekunden etwas sieht */
export const DEMO_SPEED = 8;
export const session = new Session();
export { ascent };
