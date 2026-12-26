import { Store, load, save } from './store';
import { moving, type Part } from './parts';
import { rideTime, runTime } from './eta';
import { MOVING, belt, strap, trainer } from './ble';
import { ascent, at, climbs, decode, encode, interp, length, type Climb, type Track } from './geo';
import { avg, bestAvg, normalized, rideStep, runKcalMin, tss } from './metrics';
import { totalTime, unfold, type Step, type Workout } from './workouts';
import type { Series } from './tcx';

export type Sport = 'bike' | 'run';
export type RouteInfo = { key: string; name: string; track: Track; vis: 'private' | 'friends' | 'public'; poly: string };
export type Ghost = { name: string; color: string; t: number[]; d: number[]; dur: number };
export type Settings = { ftp: number; weight: number; bikeWeight: number; /** Maximale Herzfrequenz, null solange nichts eingetragen ist */ hrMax: number | null; stride: number; feel: number; live: boolean; shareHr: boolean; vis: 'friends' | 'private'; sound: boolean; pace: number; ease: number; /** Höchste Neigung des Laufbands in %, falls es sie nicht selbst meldet */ maxInc: number };
export const DEFAULTS: Settings = { ftp: 200, weight: 75, bikeWeight: 9, hrMax: null, stride: 80, feel: 100, live: true, shareHr: false, vis: 'friends', sound: true, pace: 3, ease: 4, maxInc: 12 };
export type Result = {
  sport: Sport; name: string; start: number; parts?: Part[]; dur: number; dist: number; up: number; kcal: number;
  avgW: number; np: number; maxW: number; avgCad: number; avgV: number; tss: number; best: Record<string, number>;
  avgHr: number; maxHr: number; hr: number[] | null; series: Series; done: boolean; demo: boolean; steps: number;
  route: { key: string; name: string; vis: RouteInfo['vis']; poly: string } | null; workoutName: string | null;
};
type Status = 'idle' | 'running' | 'paused' | 'done';
type Raw = Series & { h: number[]; e: number[] };
/** Laufendes Training, wie es alle paar Sekunden gesichert wird. Ältere Fassungen kannten die letzten Felder noch nicht */
type Meta = Pick<Result, 'sport' | 'start' | 'demo' | 'route' | 'workoutName' | 'done'> & { elapsed: number; dist: number; up: number; kcal: number; parts?: Part[]; at?: number; step?: number; rest?: number; mode?: 'grade' | 'erg'; manual?: number; base?: number | null };
/** Was sich unterwegs nicht ändert, wird nur beim Start gesichert */
type Fixed = { start: number; pts: string | null; ghost: Ghost | null; workout: Workout | null };
export type Held = { raw: Raw; meta: Meta; at: number; track: Track | null; ghost: Ghost | null; workout: Workout | null };
/** So lange lässt sich ein unterbrochenes Training fortsetzen, danach nur noch speichern */
const RESUME = 12 * 3600000;
const emptyRaw = (): Raw => ({ t: [], d: [], v: [], w: [], c: [], g: [], h: [], e: [] });

class Session extends Store {
  status: Status = 'idle'; sport: Sport = load('sport', 'bike'); route: RouteInfo | null = null; workout: Workout | null = null; ghost: Ghost | null = null;
  settings: Settings = { ...DEFAULTS, ...load<Partial<Settings>>('settings', {}) };
  elapsed = 0; dist = 0; up = 0; kcal = 0; v = 0; grade = 0; ele = 0; start = 0; autoPaused = false; finished = false; demo = false;
  mode: 'grade' | 'erg' = 'grade'; manual = 0; erg = load('erg', 150);
  steps: Step[] = []; step = 0; rest = 0; climbs: Climb[] = [];
  result: Result | null = load<Result | null>('result', null);
  /** Durch Neuladen oder Absturz unterbrochenes Training, bis man es fortsetzt, speichert oder verwirft */
  held: Held | null = null; private tabs: BroadcastChannel | null = null;
  /** Sekunden, bis das Laufband startet. 0: es wird nicht gezählt */
  count = 0; private timer = 0;
  strideFrom: number | null = null; private parts: Part[] = [];
  private goalLeft: number | null = null; private goalAt = -99; private meanV = 0; private meanW = 0;
  private raw = emptyRaw(); private last = 0; private still = 0; private savedAt = 0; private audio: AudioContext | null = null; private lock: WakeLockSentinel | null = null;

  constructor() {
    super();
    const d = load<{ raw: Raw; meta: Meta } | null>('draft', null), n = d?.raw?.t?.length ?? 0;
    if (d && n > 20 && !d.meta.demo) {
      const f = load<Fixed | null>('draftFix', null), fix = f?.start === d.meta.start ? f : null;
      this.held = { ...d, at: d.meta.at ?? d.meta.parts?.at(-1)?.bis ?? d.meta.start + d.meta.elapsed * 1000, track: fix?.pts ? decode(fix.pts) : null, ghost: fix?.ghost ?? null, workout: fix?.workout ?? null };
      this.sport = d.meta.sport; if (d.meta.done && !this.result) this.keepHeld();
    }
    // Läuft das Training noch in einem anderen Tab, gehört es dorthin
    try {
      this.tabs = new BroadcastChannel('rampe'); this.tabs.postMessage('frage');
      this.tabs.onmessage = e => { if (e.data === 'frage') { if (this.status !== 'idle') this.tabs!.postMessage('meins'); } else if (this.held) { this.held = null; this.emit(); } };
    } catch { /* nicht unterstützt */ }
    setInterval(() => this.tick(), 250);
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.store(); else if (this.status === 'running') this.wake(); });
    addEventListener('pagehide', () => this.store());
  }
  setSettings(s: Partial<Settings>) { this.settings = { ...this.settings, ...s }; save('settings', this.settings); this.emit(); }
  setSport(s: Sport) { if (this.status !== 'idle') return; this.sport = s; save('sport', s); if (s === 'run') this.workout = null; this.ghost = null; this.emit(); }
  setRoute(r: RouteInfo | null) { if (this.status !== 'idle') return; this.route = r; this.ghost = null; this.emit(); }
  setWorkout(w: Workout | null) { if (this.status !== 'idle') return; this.workout = w; this.emit(); }
  setGhost(g: Ghost | null) { if (this.status !== 'idle') return; this.ghost = g; this.emit(); }

  get device() { return this.sport === 'bike' ? trainer : belt; }
  get power() { return this.sport === 'bike' ? trainer.power : null; }
  get cadence() { return this.sport === 'bike' ? trainer.cadence : null; }
  get hr() { return strap.bpm; }
  get total() { return this.route ? length(this.route.track) : 0; }
  get target() { return this.workout && this.steps[this.step] ? this.steps[this.step].w : this.mode === 'erg' ? this.erg : null; }
  get stepCount() { return Math.round(this.dist * 100 / this.settings.stride); }
  get ghostDist() { return this.ghost ? interp(this.ghost.t, this.ghost.d, this.elapsed) : 0; }
  /** Sekunden Vorsprung (positiv) oder Rückstand auf den Geist */
  get ghostGap() { return this.ghost && this.dist > 20 ? interp(this.ghost.d, this.ghost.t, this.dist) - this.elapsed : null; }
  get climb() { return this.climbs.find(c => this.dist < c.to) ?? null; }
  /** Geschätzte Sekunden bis ins Ziel, null ohne Strecke oder in den ersten Sekunden */
  get left() { return this.goalLeft === null ? null : Math.max(1, Math.round(this.goalLeft - (this.elapsed - this.goalAt))); }
  /** Mit dem Schnitt der letzten Minuten und den Steigungen, die noch kommen */
  private guess(dt: number) {
    const r = this.route, s = this.settings, k = 1 - Math.exp(-dt / Math.min(this.sport === 'run' ? 30 : 150, Math.max(dt, this.elapsed)));
    this.meanV += (this.v - this.meanV) * k; this.meanW += ((this.power ?? 0) - this.meanW) * k;
    if (!r || this.elapsed < 10) { this.goalLeft = null; this.goalAt = -99; return; }
    if (this.elapsed - this.goalAt < 5) return;
    this.goalAt = this.elapsed;
    if (this.sport === 'bike') this.goalLeft = this.meanW < 20 ? null : rideTime(r.track, this.dist, this.v, this.meanW, s.weight + s.bikeWeight);
    else this.goalLeft = this.meanV < MOVING ? null : runTime(r.track, this.dist, g => belt.speedAt(Math.min(g, this.maxSlope), s.ease) ?? this.meanV);
  }
  /** Steiler geht das Laufband nicht */
  get maxSlope() { return belt.canIncline ? belt.maxInc : this.settings.maxInc; }
  /** Steigung, nach der das Band langsamer wird: die der Strecke, höchstens so steil wie das Band kann */
  get easeGrade() { return Math.min(this.grade, this.maxSlope); }
  /** Neigung, auf der man wirklich läuft: gemeldet vom Band, sonst die der Strecke, höchstens so steil wie das Band kann */
  get slope() { return belt.incline ?? Math.min(this.grade, this.maxSlope); }
  get trail() { return this.raw; }

  begin(demo = false) {
    if (this.status !== 'idle') return;
    if (demo) this.device.startDemo();
    if (this.device.state !== 'on') return;
    this.demo = this.device.demo; this.raw = emptyRaw();
    Object.assign(this, { elapsed: 0, dist: 0, up: 0, kcal: 0, v: 0, step: 0, start: Date.now(), parts: [], last: Date.now(), still: 0, finished: false, goalLeft: null, goalAt: -99, meanV: 0, meanW: 0, autoPaused: false, strideFrom: null, manual: 0, mode: 'grade' });
    this.steps = this.workout && this.sport === 'bike' ? unfold(this.workout.b) : []; this.rest = this.steps[0]?.s ?? 0;
    if (this.sport === 'run' && !this.demo) { belt.base = this.settings.pace; belt.tilt = null; belt.freshInc(); }
    this.go();
  }
  private go() {
    this.climbs = this.route ? climbs(this.route.track) : [];
    try { this.audio ??= new AudioContext(); this.audio.resume(); } catch { /* ohne Ton */ }
    if (!this.demo) { const r = this.route; save('draftFix', { start: this.start, pts: r && encode(r.track), ghost: this.ghost, workout: this.steps.length ? this.workout : null } satisfies Fixed); this.tabs?.postMessage('meins'); }
    this.status = 'running'; this.locate(); this.drive(); this.wake(); this.launch(); this.emit();
  }
  /** Zwischenstand sichern, damit nach Neuladen oder Absturz nichts fehlt */
  private store() {
    if ((this.status !== 'running' && this.status !== 'paused') || this.demo || !this.raw.t.length) return;
    this.savedAt = Date.now(); const r = this.route;
    save('draft', { raw: this.raw, meta: { sport: this.sport, start: this.start, demo: false, elapsed: this.elapsed, dist: this.dist, up: this.up, kcal: this.kcal, parts: this.parts, done: this.finished, route: r && { key: r.key, name: r.name, vis: r.vis, poly: r.poly }, workoutName: this.workout?.name ?? null,
      at: this.savedAt, step: this.steps.length ? this.step : -1, rest: this.rest, mode: this.mode, manual: this.manual, base: this.sport === 'run' ? belt.base : null } satisfies Meta });
  }
  /** Fehlt die Strecke, muss sie erst nachgeladen werden */
  get heldReady() { const h = this.held; return !!h && (!h.meta.route || !!h.track); }
  get heldFresh() { return !!this.held && Date.now() - this.held.at < RESUME; }
  setHeldTrack(t: Track) { if (this.held) { this.held = { ...this.held, track: t }; this.emit(); } }
  /** Gesicherte Werte übernehmen. Start, Zeit, Strecke und Abschnitte bleiben: Es ist weiter dasselbe Training */
  private restore(h: Held) {
    const m = h.meta;
    this.route = m.route && h.track ? { ...m.route, track: h.track } : null; this.ghost = h.ghost; this.raw = h.raw;
    Object.assign(this, { sport: m.sport, demo: false, start: m.start, elapsed: m.elapsed, dist: m.dist, up: m.up, kcal: m.kcal, parts: m.parts ?? [], finished: m.done });
    this.held = null;
  }
  /** An derselben Stelle weitermachen */
  continueHeld() {
    const h = this.held; if (!h || this.status !== 'idle' || !this.heldReady || !this.heldFresh || this.device.state !== 'on') return;
    this.restore(h); const m = h.meta, plan = h.workout && (m.step ?? -1) >= 0 ? unfold(h.workout.b) : [];
    this.workout = plan.length ? h.workout : null; this.steps = plan; this.step = plan.length ? Math.min(m.step!, plan.length - 1) : 0; this.rest = plan.length ? m.rest ?? plan[this.step].s : 0;
    Object.assign(this, { v: 0, last: Date.now(), still: 0, goalLeft: null, goalAt: -99, meanV: m.elapsed ? m.dist / m.elapsed : 0, meanW: avg(h.raw.w.slice(-300)), autoPaused: false, strideFrom: null, manual: m.manual ?? 0, mode: m.mode ?? 'grade' });
    if (this.sport === 'run') { belt.tilt = null; belt.freshInc(); this.locate(); belt.takeOver(m.base ?? this.settings.pace, this.easeGrade, this.settings.ease); }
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
  pause() { if (this.status === 'running') { this.status = 'paused'; this.halt(true); this.store(); this.emit(); } }
  resume() { if (this.status === 'paused') { this.status = 'running'; this.last = Date.now(); this.still = 0; this.drive(); this.wake(); this.launch(); this.emit(); } }
  /** stop: Laufband anhalten. Am Ende der Strecke nicht, damit es nicht unerwartet unter den Füßen bremst */
  finish(stop = true) {
    if (this.status !== 'running' && this.status !== 'paused') return;
    if (stop || this.sport === 'bike') this.halt(false);
    this.lock?.release().catch(() => {}); this.lock = null;
    if (this.device.demo) this.device.disconnect();
    const r = this.route, res = this.raw.t.length > 5 ? this.summarize(r && { key: r.key, name: r.name, vis: r.vis, poly: r.poly }, this.workout?.name ?? null) : null;
    this.result = res; save('result', res); this.forget(); this.reset(); this.emit();
  }
  clearResult() { this.result = null; save('result', null); this.emit(); }
  private reset() { this.status = 'idle'; this.steps = []; this.elapsed = this.dist = this.up = this.kcal = this.v = 0; this.finished = false; this.raw = emptyRaw(); }

  skip() { if (this.steps.length) this.nextStep(0); }
  private nextStep(over: number) {
    if (++this.step >= this.steps.length) { this.beep(1320, 900); this.steps = []; this.workout = null; this.mode = 'grade'; this.drive(); return; }
    this.rest = this.steps[this.step].s + over; this.beep(1320, 400); this.drive();
  }
  setMode(m: 'grade' | 'erg') { this.mode = m; this.drive(); this.emit(); }
  setErg(w: number) { this.erg = Math.min(trainer.max, Math.max(trainer.min, Math.round(w))); save('erg', this.erg); this.drive(); this.emit(); }
  setManual(g: number) { this.manual = Math.max(-10, Math.min(20, g)); this.locate(); this.drive(); this.emit(); }
  /** 100 Schritte zählen und daraus die Schrittlänge bestimmen */
  measureStride(): string {
    if (this.strideFrom === null) { if (this.v < .3) return 'Geh oder lauf erst mit gleichmäßigem Tempo los.'; this.strideFrom = this.dist; this.emit(); return 'Zähl jetzt jeden Schritt, links und rechts. Drück beim hundertsten.'; }
    const cm = Math.round(this.dist - this.strideFrom); this.strideFrom = null;
    if (cm < 20 || cm > 200) { this.emit(); return 'Das Ergebnis passt nicht. Miss bitte noch einmal.'; }
    this.setSettings({ stride: cm }); return `Gemessen und gespeichert: ${cm} cm pro Schritt.`;
  }

  private locate() {
    if (this.route) { const p = at(this.route.track, this.dist); this.grade = p.g; this.ele = p.ele; }
    else this.grade = this.sport === 'run' ? belt.incline ?? 0 : this.manual;
  }
  private drive() {
    if (this.status !== 'running') return;
    if (this.sport === 'run') { belt.follow(this.route ? this.grade : null); belt.steer(this.easeGrade, this.settings.ease); return; }
    const w = this.target;
    // Bergab nur halb weitergeben, sonst tritt man auf der Rolle ins Leere
    if (w !== null) trainer.want({ kind: 'erg', value: w });
    else { const g = Math.max(-6, Math.min(trainer.maxG, (this.grade < 0 ? this.grade / 2 : this.grade) * (this.route ? this.settings.feel / 100 : 1))); trainer.want({ kind: 'sim', value: Math.round(g * 10) / 10 }); }
  }

  private tick() {
    const now = Date.now(); if (this.status !== 'running') { if (this.status === 'paused') trainer.pump(); return; }
    let dt = Math.min(5, (now - this.last) / 1000); this.last = now;
    if (this.demo) { this.simulate(); dt *= DEMO_SPEED; }
    if (this.device.state !== 'on') { this.emit(); return; } // Zeit läuft nur mit Verbindung
    trainer.pump();
    const w = this.power ?? 0, before = this.v, s = this.settings;
    this.v = this.sport === 'bike' ? rideStep(this.v, w, this.grade, s.weight + s.bikeWeight, dt) : belt.speed ?? 0;
    // Bergab nicht von allein aus dem Stand losrollen
    if (this.sport === 'bike' && before < .3 && w < 5 && !(this.cadence ?? 0)) this.v = 0;
    this.still = this.v < (this.sport === 'run' ? MOVING : .3) && w < 5 ? this.still + dt : 0;
    this.autoPaused = this.still > 3 && !this.steps.length;
    if (this.autoPaused) { this.emit(); return; }
    const move = (before + this.v) / 2 * dt, oldEle = this.ele, oldGrade = this.grade;
    this.elapsed += dt; this.dist += move; this.parts = moving(this.parts, Date.now(), move);
    if (this.route && this.dist >= this.total) { this.dist = this.total; this.finished = true; }
    this.locate(); this.guess(dt);
    this.up += this.route ? Math.max(0, this.ele - oldEle) : move * Math.max(0, oldGrade) / 100;
    this.kcal += this.sport === 'bike' ? w * dt / 1000 : runKcalMin(this.v, this.slope, s.weight) / 60 * dt;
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
    const t = this.elapsed;
    if (this.sport === 'bike') {
      const base = this.target ?? this.settings.ftp * (.72 + Math.max(-.5, Math.min(.35, this.grade * .035)));
      const w = Math.max(0, base + 9 * Math.sin(t / 7) + 6 * Math.sin(t / 2.3)); trainer.feed(Math.round(w), w ? 86 - Math.max(0, this.grade) * 1.4 + 3 * Math.sin(t / 5) : 0);
    } else belt.feed(Math.max(1.4, 2.9 - Math.max(0, this.grade) * .11 + .1 * Math.sin(t / 9)), this.route ? Math.max(0, Math.round(this.grade * 2) / 2) : 1);
  }
  private summarize(route: Result['route'], workoutName: string | null): Result {
    const r = this.raw, w = r.w, bike = this.sport === 'bike', np = bike ? normalized(w) : 0, hrs = r.h.filter(h => h > 0);
    const n = r.t.length, k = Math.max(1, Math.ceil(n / 900)), pick = Array.from({ length: Math.ceil(n / k) }, (_, i) => Math.min(n - 1, i * k));
    if (pick[pick.length - 1] !== n - 1) pick.push(n - 1);
    const mean = (a: number[], i: number) => Math.round(avg(a.slice(i, i + k)));
    const series: Series = { t: pick.map(i => r.t[i]), d: pick.map(i => r.d[i]), v: pick.map(i => r.v[i]), g: pick.map(i => r.g[i]), w: bike ? pick.map(i => mean(w, i)) : [], c: bike ? pick.map(i => mean(r.c, i)) : [] };
    if (!bike) { series.w = pick.map(() => 0); series.c = pick.map(() => 0); }
    const word = this.sport === 'bike' ? 'Radtraining' : 'Lauf';
    return {
      sport: this.sport, name: route?.name ?? workoutName ?? word, start: this.start, parts: this.parts.map(p => ({ ...p, m: Math.round(p.m) })), dur: Math.round(this.elapsed), dist: Math.round(this.dist), up: Math.round(this.up), kcal: Math.round(this.kcal),
      avgW: Math.round(bike ? avg(w) : 0), np: Math.round(np), maxW: bike ? w.reduce((a, b) => Math.max(a, b), 0) : 0, avgCad: Math.round(avg(r.c.filter(c => c > 0))), avgV: this.elapsed ? this.dist / this.elapsed : 0,
      tss: bike ? Math.round(tss(this.elapsed, np, this.settings.ftp)) : 0,
      best: bike ? Object.fromEntries([5, 60, 300, 1200].filter(s => n >= s).map(s => [s, Math.round(bestAvg(w, s))])) : {},
      avgHr: Math.round(avg(hrs)), maxHr: hrs.reduce((a, b) => Math.max(a, b), 0), hr: hrs.length > 10 ? pick.map(i => r.h[i]) : null,
      series, done: this.finished, demo: this.demo, steps: this.sport === 'run' ? this.stepCount : 0, route, workoutName,
    };
  }
  private beep(hz: number, ms: number) {
    if (!this.audio || !this.settings.sound) return;
    const o = this.audio.createOscillator(), g = this.audio.createGain(); o.frequency.value = hz; g.gain.value = .2;
    o.connect(g); g.connect(this.audio.destination); o.start(); o.stop(this.audio.currentTime + ms / 1000);
  }
  /** Hält die Seite den Bildschirm gerade wach? */
  get awake() { return !!this.lock && !this.lock.released; }
  private async wake() { if (this.awake) return; try { this.lock = await navigator.wakeLock.request('screen'); } catch { /* nicht unterstützt */ } this.emit(); }
  get workoutLeft() { return this.steps.length ? totalTime(this.steps.slice(this.step + 1)) + this.rest : 0; }
}
/** Die Vorführung läuft im Zeitraffer, damit man in Sekunden etwas sieht */
export const DEMO_SPEED = 8;
export const session = new Session();
export { ascent };
