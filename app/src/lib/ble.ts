import { debug } from './debug';
import { easing, paceStep } from './pace';
import { clickPress, type Press } from './gears';
import { Store, load, save } from './store';
import { cmdGrade, cmdIncline, cmdPause, cmdPower, cmdSpeed, cmdStart, cmdStop, cyclingPower, heartRate, indoorBike, treadmill, wahooCalm, wahooGrade, wahooOpen, wahooPower, wahooSim, type Crank } from './ftms';

// Volle UUID und addEventListener: verstehen auch iOS-Browser wie Bluefy
const uuid = (n: number | string) => typeof n === 'number' ? '0000' + n.toString(16).padStart(4, '0') + '-0000-1000-8000-00805f9b34fb' : n;
type Listening = BluetoothRemoteGATTCharacteristic & { _fn?: (v: DataView) => void };
function listen(c: Listening, fn: (v: DataView) => void) {
  const fresh = !c._fn; c._fn = fn; // dasselbe Objekt nie doppelt anmelden
  if (fresh) c.addEventListener('characteristicvaluechanged', e => {
    const v = (e.target as Listening | null)?.value || c.value;
    if (v) debug.bytes('←', c.uuid, v);
    if (v) try { c._fn!(v); } catch { /* unvollständiges Paket überspringen */ }
  });
}
const FTMS = uuid(0x1826), CPS = uuid(0x1818), HRS = uuid(0x180D), INFO = uuid(0x180A), WAHOO = 'a026e005-0a7d-4ab3-97fa-f1500f9feb8b';
const OTHER = [0x180A, 0x1814, 0xFFF0, 0xFFE0, 0xFFE5, 0xFFB0, 0xFFC0, 0xFF00, 0xFEE0, 0xFEE7, 0xFAE7, 0xAE00, 0xAE30,
  '49535343-fe7d-4ae5-8fa9-9fafd205e455', '6e400001-b5a3-f393-e0a9-e50e24dcca9e'].map(uuid);
const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
export const hasBluetooth = () => typeof navigator !== 'undefined' && !!navigator.bluetooth;

export type State = 'off' | 'busy' | 'on';
const FRESH = 4000;
/** Der Puls gilt länger: Apps, die den Puls einer Uhr senden (HealthCast und ähnliche), melden ihn nur etwa alle 5 Sekunden. Mit 4 Sekunden fiel er dazwischen jedes Mal auf 0 */
const HR_FRESH = 15000;

abstract class Device extends Store {
  state: State = 'off'; text = 'Nicht verbunden'; error = ''; log: string[] = []; demo = false;
  device: BluetoothDevice | null = null;
  protected wanted = false; protected connecting = false; protected stage = ''; private stageAt = 0;
  protected vals: Record<string, { v: number; t: number }> = {};
  abstract label: string; abstract options(all: boolean): RequestDeviceOptions; protected abstract setup(g: BluetoothRemoteGATTServer): Promise<void>;
  protected tries = 6; /** So oft nach einem Abbruch neu verbinden */ protected rounds = 8;
  protected put(k: string, v: number | undefined) { if (v !== undefined && Number.isFinite(v)) this.vals[k] = { v, t: Date.now() }; }
  get(k: string, fresh = FRESH): number | null { const m = this.vals[k]; return m && Date.now() - m.t < fresh ? m.v : null; }
  protected set(state: State, text: string) { debug.add(`${this.label}: ${text}`); this.state = state; this.text = text; this.emit(); }
  protected lost() { /* für Unterklassen */ }
  protected retryText(n: number) { return `Verbindung verloren, Versuch ${n} von ${this.rounds}`; }

  async connect(all = false) {
    if (this.state !== 'off') return;
    this.error = ''; this.log = [];
    try {
      this.set('busy', 'Gerät auswählen');
      const d = await navigator.bluetooth.requestDevice(this.options(all));
      if (this.device !== d) { this.device = d; d.addEventListener('gattserverdisconnected', this.onDrop); }
      this.set('busy', 'Verbinde mit ' + (d.name || this.label));
      this.log = ['Gerät: ' + (d.name || 'ohne Namen'), 'Browser: ' + navigator.userAgent];
      await this.retry(); this.wanted = true;
      this.set('on', d.name || this.label);
    } catch (e) {
      this.device?.gatt?.disconnect();
      const err = e as Error;
      this.set('off', 'Nicht verbunden');
      if (/cancel/i.test(err.message) || (err.name === 'NotFoundError' && !this.log.length)) return;
      this.error = err instanceof Unsupported && this.label !== 'Laufband' ? err.message : `${this.label}: Die Verbindung hat nicht geklappt. Schalte das Gerät ein und schließ andere Apps, die damit verbunden sind (Zwift, Wahoo, Hersteller-App). Meldung: ${err.message}`;
      this.emit();
    }
  }
  // Manche Geräte brechen die erste Verbindung sofort ab (häufig unter Windows): mehrmals versuchen,
  // abwechselnd sofort wieder anklopfen oder sauber neu beginnen
  protected step(stage: string) { this.stage = stage; this.stageAt = Date.now(); }
  private async retry() {
    let last: unknown; this.connecting = true;
    try {
      for (let n = 1; n <= this.tries; n++) {
        if (n > 1) {
          this.set('busy', `Verbindung abgebrochen, Versuch ${n} von ${this.tries}`);
          if (n % 2) { this.device!.gatt!.disconnect(); await wait(2500); }
        }
        const start = Date.now(); let timer = 0, late = false; this.step('Verbindungsaufbau'); const open = this.open();
        try {
          // Ältere Rechner brauchen für alles zusammen schon mal 15 Sekunden: Es zählt nur die Zeit ohne Fortschritt
          await Promise.race([open, new Promise((_, no) => { timer = window.setInterval(() => { if (Date.now() - this.stageAt > 15000) { late = true; no(new Error('Das Gerät antwortet nicht.')); } }, 500); })]);
          if (!this.device!.gatt!.connected) throw new Error('Das Gerät hat die Verbindung wieder getrennt.');
          return;
        } catch (e) {
          last = e;
          const why = `Versuch ${n}: Abbruch nach ${Date.now() - start} ms bei ${this.stage}: ${(e as Error).name}: ${(e as Error).message}`; this.log.push(why); debug.add(why);
          if (e instanceof Unsupported) throw e;
          // Den hängenden Aufbau erst beenden, sonst laufen gleich zwei nebeneinander
          if (late) { this.device!.gatt!.disconnect(); await Promise.race([open.catch(() => {}), wait(3000)]); }
        } finally { clearInterval(timer); }
      }
      throw last;
    } finally { this.connecting = false; }
  }
  private async open() {
    const g = await this.device!.gatt!.connect();
    this.step('Dienstsuche');
    await this.setup(g);
    if (!g.connected) throw new Error('Verbindung abgebrochen.');
  }
  private onDrop = async () => {
    if (this.connecting) return;
    this.lost();
    if (!this.wanted) { if (!this.demo) this.set('off', 'Nicht verbunden'); return; }
    for (let n = 1; n <= this.rounds && this.wanted; n++) {
      this.set('busy', this.retryText(n));
      await wait(Math.min(1000 * n, 5000));
      if (!this.wanted) return;
      this.connecting = true;
      try { await this.open(); this.connecting = false; this.set('on', this.device!.name || this.label); return; }
      catch { this.device!.gatt!.disconnect(); } finally { this.connecting = false; }
    }
    if (!this.wanted) return;
    this.wanted = false; this.error = `${this.label} ist nicht mehr erreichbar. Prüf Strom und Bluetooth und verbinde neu.`;
    this.set('off', 'Nicht verbunden');
  };
  async disconnect() { this.wanted = false; this.demo = false; this.device?.gatt?.disconnect(); this.vals = {}; this.lost(); this.set('off', 'Nicht verbunden'); }
  protected async sub(s: BluetoothRemoteGATTService, id: number | string, fn: (v: DataView) => void) {
    const c = await s.getCharacteristic(uuid(id)); this.step('Anmeldung für Messwerte');
    listen(c, fn); await c.startNotifications(); this.step('Anmeldung für Messwerte'); return c;
  }
}
class Unsupported extends Error {}

const CODES: Record<number, string> = { 2: 'Befehl nicht unterstützt', 3: 'ungültiger Wert', 4: 'Befehl fehlgeschlagen', 5: 'Steuerung nicht erlaubt' };
type CtlError = Error & { code?: number };
class Superseded extends Error {}
/** Geschrieben, aber nicht beantwortet: Der Befehl ist angekommen, das Gerät sagt nur nichts dazu */
class Silent extends Error {}
/** Steuerpunkt: immer nur ein Befehl gleichzeitig, auf Antwort warten. Ein neuer Befehl löst den alten ab, damit ein Stopp nie warten muss */
abstract class Point {
  private pending: { op: number; ok: () => void; no: (e: Error) => void; timer: number } | null = null;
  protected granted = false; private io: Promise<unknown> = Promise.resolve();
  /** mark: erstes Byte jeder Antwort */
  constructor(private cp: BluetoothRemoteGATTCharacteristic, private mark = 0x80) {}
  answer = (d: DataView) => {
    if (d.getUint8(0) !== this.mark || !this.pending || this.pending.op !== d.getUint8(1)) return;
    const p = this.pending, code = d.getUint8(2); this.pending = null; clearTimeout(p.timer);
    code === 1 ? p.ok() : p.no(Object.assign(new Error((this.mark === 0x80 && CODES[code]) || 'Fehlercode ' + code), { code }));
  };
  revoke() { this.granted = false; }
  close() { const p = this.pending; this.pending = null; this.granted = false; if (p) { clearTimeout(p.timer); p.no(new Error('Verbindung getrennt')); } }
  /** after: so lange nach dem Schreiben noch auf die Antwort warten, sonst zählt ms für beides zusammen */
  protected write(bytes: number[], ms = 4000, after?: number) {
    const old = this.pending; if (old) { clearTimeout(old.timer); old.no(new Superseded('Abgelöst')); }
    return new Promise<void>((ok, no) => {
      const p = { op: bytes[0], ok, no, timer: 0 }; this.pending = p; let sent = false;
      const over = () => { if (this.pending === p) this.pending = null; debug.add(sent ? 'keine Antwort' : 'Schreiben hängt'); no(sent ? new Silent('Gerät antwortet nicht') : new Error('Gerät nimmt den Befehl nicht an')); };
      p.timer = window.setTimeout(over, ms);
      const data = Uint8Array.from(bytes);
      // Der Browser erlaubt nur einen Schreibvorgang gleichzeitig. Bleibt einer hängen, dürfen die nächsten trotzdem irgendwann los
      const io = this.io.then(() => { debug.bytes('→', this.cp.uuid, data); return this.cp.writeValueWithResponse ? this.cp.writeValueWithResponse(data) : this.cp.writeValue(data); }); this.io = Promise.race([io.catch(() => {}), wait(8000)]);
      io.then(() => { sent = true; if (after !== undefined && this.pending === p) { clearTimeout(p.timer); p.timer = window.setTimeout(over, after); } }, e => { debug.add('Schreiben fehlgeschlagen: ' + (e as Error).message); clearTimeout(p.timer); if (this.pending === p) this.pending = null; no(e); });
    });
  }
}
/** Steuerpunkt des Laufbands. Starten darf es allein durch Treadmill.go() */
class Control extends Point {
  private async claim(ms?: number) { if (this.granted) return; await this.write([0x00], ms); this.granted = true; }
  /** force: Befehl auch dann schicken, wenn das Gerät die Anmeldung nicht beantwortet */
  async send(bytes: number[], force = false) {
    try { await this.claim(force ? 800 : undefined); } catch (e) { if (!force || e instanceof Superseded) throw e; }
    try { await this.write(bytes); }
    catch (e) { if ((e as CtlError).code !== 5) throw e; this.granted = false; await this.claim(); await this.write(bytes); }
  }
}

type Order = { kind: 'erg' | 'sim'; value: number };
export type Target = Order | null;
/** Bremse eines Radtrainers */
abstract class Brake extends Point {
  /** So oft hintereinander blieb die Antwort aus */ mute = 0; abstract name: string;
  constructor(cp: BluetoothRemoteGATTCharacteristic, mark: number, private note: (text: string) => void) { super(cp, mark); }
  /** kg: Gewicht von Fahrer und Rad */
  abstract set(t: Order, kg: number): Promise<void>;
  /** Eine fehlende Antwort hält nichts auf: Das Schreiben selbst ist bestätigt. Denselben Befehl noch einmal zu schicken, würde die Bremse nur neu anfahren lassen.
   *  Auf ein Gerät, das nie antwortet, wird nur noch kurz gewartet, sonst hinkt jeder Gang hinterher */
  protected async order(bytes: number[], soft = false) {
    const from = Date.now(), tell = (end: 'good' | 'mute' | 'refused' | 'failed') => { if (debug.on) debug.check.command(this.name, bytes, bytes[0] === 0x05 || bytes[0] === 0x42, end, Date.now() - from); }, log = (text: string) => this.note(`${this.name} ${bytes.map(b => b.toString(16).padStart(2, '0')).join(' ')}: ${text} (${Date.now() - from} ms)`);
    try { await this.write(bytes, 4000, this.mute > 1 ? 500 : 2000); this.mute = 0; tell('good'); log('bestätigt'); }
    catch (e) { if (!(e instanceof Silent)) { if (!(e instanceof Superseded)) tell(!(e as CtlError).code ? 'failed' : soft ? 'good' : 'refused'); log((e as Error).message); throw e; } this.mute++; tell('mute'); log('geschrieben, keine Antwort'); }
  }
  /** Wie order, aber eine Ablehnung ist egal */
  protected async offer(bytes: number[]) { try { await this.order(bytes, true); } catch (e) { if (!(e as CtlError).code) throw e; } }
}
class FtmsBrake extends Brake {
  name = 'FTMS';
  constructor(cp: BluetoothRemoteGATTCharacteristic, note: (text: string) => void, private start: boolean) { super(cp, 0x80, note); }
  private async claim() { if (this.granted) return; await this.order([0x00]); this.granted = true; if (this.start) await this.offer(cmdStart); }
  async set(t: Order) {
    const go = async () => { await this.claim(); await this.order(t.kind === 'erg' ? cmdPower(t.value) : cmdGrade(t.value)); };
    try { await go(); } catch (e) { if ((e as CtlError).code !== 5) throw e; this.granted = false; await go(); }
  }
}
/** KICKR und andere Trainer von Wahoo: über ihren eigenen Kanal, nicht über FTMS. Manche beantworten FTMS-Befehle nicht */
class WahooBrake extends Brake {
  name = 'Wahoo'; /** Gewicht, mit dem die Simulation läuft. 0: Sie muss erst eingeschaltet werden */ private sim = 0;
  constructor(cp: BluetoothRemoteGATTCharacteristic, note: (text: string) => void) { super(cp, 1, note); }
  async set(t: Order, kg: number) {
    try {
      const fresh = !this.granted; if (fresh) { this.sim = 0; await this.offer(wahooOpen); this.granted = true; }
      if (t.kind === 'erg') { this.sim = 0; await this.order(wahooPower(t.value)); return; }
      if (this.sim !== kg) { await this.order(wahooSim(kg)); if (fresh) await this.offer(wahooCalm); this.sim = kg; }
      await this.order(wahooGrade(t.value));
    } catch (e) { this.granted = false; throw e; } // beim nächsten Versuch ganz von vorn
  }
}
const same = (a: Target, b: Target) => a === b || (!!a && !!b && a.kind === b.kind && a.value === b.value);

export const WAYS = ['auto', 'Wahoo', 'FTMS'] as const; export type Way = typeof WAYS[number];
export class Trainer extends Device {
  label = 'Radtrainer'; min = 0; max = 1800; maxG = 20; confirmed: Target = null; taken = false; /** Gewicht von Fahrer und Rad in kg */ mass = 84;
  private desired: Target = null; private ctl: Brake | null = null; /** Zweiter Weg, falls der erste nur ablehnt. Nie beide zugleich, sonst springt der Widerstand */ private spare: Brake | null = null;
  private crank: Crank = null; private busy = false; private lastTry = 0; private fails = 0; private seenAt = 0; private brakes: Brake[] = [];
  /** Welcher Kanal steuert. Ändern lässt sich das nur im Debug-Modus */ way: Way = load<Way>('kanal', 'auto');
  options(all: boolean): RequestDeviceOptions {
    const optionalServices = [FTMS, CPS, INFO];
    return all ? { acceptAllDevices: true, optionalServices } : { filters: [{ services: [FTMS] }, { namePrefix: 'KICKR' }, { namePrefix: 'Wahoo' }], optionalServices };
  }
  protected async setup(g: BluetoothRemoteGATTServer) {
    const s = await g.getPrimaryService(FTMS);
    await this.sub(s, 0x2AD2, d => { const r = indoorBike(d); this.put('w', r.w); this.put('cadF', r.cad); this.put('v', r.v); });
    let ftms: FtmsBrake | null = null, wahoo: WahooBrake | null = null; const note = (text: string) => this.note(text);
    const cp = await this.sub(s, 0x2AD9, d => ftms?.answer(d));
    try { await this.sub(s, 0x2ADA, d => { if (d.getUint8(0) === 0xFF && ftms && this.ctl === ftms) { ftms.revoke(); this.confirmed = null; if (this.desired) { this.taken = true; this.desired = null; } this.emit(); } }); } catch { /* optional */ }
    try {
      const b = await (await s.getCharacteristic(uuid(0x2AD8))).readValue(), lo = b.getInt16(0, true), hi = b.getInt16(2, true);
      if (hi > lo && hi > 0) { this.min = Math.max(0, lo); this.max = hi; }
    } catch { /* optional */ }
    // Die meisten Trainer, auch der KICKR, bilden höchstens 20 % nach. Nennt einer mehr, bekommt er es
    this.maxG = 20; try { const hi = (await (await s.getCharacteristic(uuid(0x2AD5))).readValue()).getInt16(2, true) / 10; if (hi > 20 && hi <= 60) this.maxG = hi; } catch { /* optional */ }
    this.crank = null;
    let power: BluetoothRemoteGATTService | null = null; try { power = await g.getPrimaryService(CPS); } catch { /* optional */ }
    if (power) {
      try { await this.sub(power, 0x2A63, d => { const r = cyclingPower(d, this.crank, Date.now()); this.crank = r.crank; this.put('wC', r.w); this.put('cadC', r.cad); }); } catch { /* optional */ }
      try { const c = await this.sub(power, WAHOO, d => wahoo?.answer(d)); wahoo = new WahooBrake(c, note); } catch { /* kein Trainer von Wahoo */ }
    }
    ftms = new FtmsBrake(cp, note, !wahoo);
    // Hilft bei der Fehlersuche, darf den Aufbau aber nicht aufhalten
    const info = async (name: string, id: number) => { const v = await (await (await g.getPrimaryService(INFO)).getCharacteristic(uuid(id))).readValue(); note(name + ' ' + new TextDecoder().decode(v).replace(/\0/g, '')); };
    for (const [name, id] of [['Modell', 0x2A24], ['Firmware', 0x2A26]] as const) try { await Promise.race([info(name, id), wait(1500)]); } catch { /* optional */ }
    if (debug.on) await Promise.race([this.describe(g), wait(4000)]);
    if (!g.connected) throw new Error('Verbindung abgebrochen.');
    this.brakes = wahoo ? [wahoo, ftms] : [ftms]; this.choose();
  }
  private choose() {
    const own = debug.on ? this.brakes.find(b => b.name === this.way) : undefined; this.ctl = own ?? this.brakes[0]; this.spare = own ? null : this.brakes[1] ?? null;
    this.ctl.revoke(); this.fails = 0; this.confirmed = null; this.error = ''; this.note('Steuerung über ' + this.ctl.name); this.pump();
  }
  setWay(w: Way) { this.way = w; save('kanal', w === 'auto' ? null : w); if (this.brakes.length) this.choose(); this.emit(); }
  get wayNow() { return this.ctl?.name ?? null; }
  /** Was der Trainer gerade tun soll */ get wish() { return this.desired; }
  /** Für den Debug-Modus: alles, was der Trainer anbietet */
  private async describe(g: BluetoothRemoteGATTServer) {
    try {
      for (const s of await g.getPrimaryServices()) { debug.add('Dienst ' + s.uuid); for (const c of await s.getCharacteristics()) debug.add('  ' + c.uuid + ' ' + (['read', 'write', 'writeWithoutResponse', 'notify', 'indicate'] as const).filter(k => c.properties[k]).join(', ')); }
      const s = await g.getPrimaryService(FTMS); for (const id of [0x2ACC, 0x2AD8, 0x2AD5, 0x2AD6]) try { const v = await (await s.getCharacteristic(uuid(id))).readValue(); debug.bytes('←', uuid(id), v); } catch (e) { debug.add(id.toString(16) + ' nicht lesbar: ' + (e as Error).message); }
    } catch (e) { debug.add('Dienste nicht lesbar: ' + (e as Error).message); }
  }
  protected lost() { this.brakes.forEach(b => b.close()); this.brakes = []; this.ctl = this.spare = null; this.confirmed = null; }
  /** Der Anfang bleibt stehen, danach die letzten paar Minuten */
  private note(text: string) { debug.add(text); this.log.push(new Date().toLocaleTimeString('de-DE') + ' ' + text); if (this.log.length > 300) this.log.splice(30, 1); }
  get power() { return this.get('w') ?? this.get('wC'); }
  /** Tempo der Rolle in m/s, im echten Gang */
  get speed() { return this.get('v'); }
  get cadence() { const f = this.get('cadF'); return f ? f : this.get('cadC') ?? f; }
  /** Gewünschten Widerstand setzen. Gesendet wird immer nur der neueste Wert */
  want(t: Target) {
    if (t?.kind === 'erg') t = { kind: 'erg', value: Math.round(Math.min(this.max, Math.max(this.min, t.value))) };
    if (t) this.taken = false;
    if (t && this.desired?.kind === 'sim' && t.kind === 'sim' && Math.abs(t.value - this.desired.value) < .1 && t.value !== 0) return;
    this.desired = t; if (this.demo) this.confirmed = t; this.pump();
  }
  release() { this.want({ kind: 'sim', value: 0 }); }
  /** Regelmäßig aufrufen: wiederholt, was nicht angekommen ist */
  pump() {
    if (this.ctl && this.desired && Date.now() - this.seenAt > 10000) { this.seenAt = Date.now(); this.note(`Soll ${num(this.desired.value)} ${this.desired.kind === 'erg' ? 'Watt' : '%'}, gemessen ${this.power ?? '–'} Watt, ${num(this.cadence ?? 0)} U/min, ${num((this.speed ?? 0) * 3.6)} km/h`); }
    if (this.busy || !this.ctl || !this.desired || same(this.desired, this.confirmed)) return;
    const pause = Math.max(0, 400 * (1 + Math.min(4, this.fails)) - (Date.now() - this.lastTry)); this.busy = true;
    setTimeout(async () => {
      const t = this.desired, ctl = this.ctl; this.lastTry = Date.now();
      let again = false;
      try { if (t && ctl) { await ctl.set(t, this.mass); if (ctl === this.ctl) { this.confirmed = t; again = true; this.fails = 0; this.error = ''; } } }
      catch (e) { if (ctl && ctl === this.ctl && !(e instanceof Superseded)) again = this.failed(e as Error); }
      this.busy = false; this.emit();
      if (again) this.pump();
    }, pause);
  }
  /** Einzelne Fehler kommen beim KICKR vor: erst wiederholen, dann den anderen Weg nehmen, erst danach melden. Gibt zurück, ob es gleich weitergeht */
  private failed(e: Error) {
    if (++this.fails < 3) return true;
    if (this.spare) { this.ctl = this.spare; this.spare = null; this.fails = 0; this.confirmed = null; this.note('Steuerung ab jetzt über ' + this.ctl.name); return true; }
    this.error = 'Der Widerstand wurde nicht übernommen: ' + e.message; return false;
  }
  // Vorführung ohne Gerät
  startDemo() { this.demo = true; this.error = ''; this.set('on', 'Vorführgerät'); }
  feed(w: number, cad: number) { this.put('w', w); this.put('cadF', cad); }
  async disconnect() { if (this.ctl && this.desired) { try { await this.ctl.set({ kind: 'sim', value: 0 }, this.mass); } catch { /* trennt ohnehin */ } } this.desired = null; await super.disconnect(); }
}

/** So steil können es die meisten Bänder. Lehnt eins mehr ab, gilt dieser Wert */
const SAFE_INC = 12;
const NO_INC = 'Das Laufband meldet, dass die Neigung stehen bleibt. Rampe versucht es weiter. Stell sie so lange am Gerät ein.';
const num = (v: number) => v.toLocaleString('de-DE', { maximumFractionDigits: 1 });
/** Ab diesem Tempo in m/s läuft ein Laufband */
export const MOVING = .15;
export class Treadmill extends Device {
  label = 'Laufband'; protected tries = 8;
  canIncline = false; canDrive = false; starting = false; warn = ''; auto = load('neigung', true); minInc = 0; maxInc = 15; confirmedInc: number | null = null;
  private ctl: Control | null = null; private busy = false; private wantInc: number | null = null; private fails = 0; private lastTry = 0;
  private reached = false; private still = 0; private seenInc: number | null = null; private seenIncAt = 0;
  private turn = 0; private order = 0; private halted = false; private warnFor: 'start' | 'stop' = 'start'; private rolled = false;
  /** Tempo in km/h: base ist das eingestellte, goal das am Berg gerade gewollte */
  canSpeed = false; minV = 1; maxV = 6; base: number | null = null; goal: number | null = null; tilt: number | null = null;
  /** cap: Höchsttempo aus einem pulsgeregelten Training. hands: so oft hat jemand das Tempo am Gerät verstellt */
  cap: number | null = null; hands = 0;
  private stepV = .1; private own = false; private ref = 1; private sentV: number | null = null; private sentAt = 0; private arrived = false; private quick = false; private seenV = 0; private seenAt = 0; private vFails = 0; private ignored = 0; /** Tempo beim letzten Befehl und das beim Abriss der Verbindung */ private fromV = 0; private heldV: number | null = null;
  options(all: boolean): RequestDeviceOptions {
    const optionalServices = [FTMS, ...OTHER];
    return all ? { acceptAllDevices: true, optionalServices } : { filters: [{ namePrefix: 'MRK' }, { namePrefix: 'MERACH' }, { namePrefix: 'Merach' }, { services: [FTMS] }], optionalServices };
  }
  protected async setup(g: BluetoothRemoteGATTServer) {
    let s: BluetoothRemoteGATTService;
    try { s = await g.getPrimaryService(FTMS); await s.getCharacteristic(uuid(0x2ACD)); }
    catch (e) { if (!g.connected) throw e; await this.inspect(g); throw new Unsupported('Dieses Gerät sendet keine Laufbanddaten im Standardformat.'); }
    await this.sub(s, 0x2ACD, d => { const r = treadmill(d); this.put('v', r.v); this.put('inc', r.incline); this.put('kcal', r.kcal); this.moved(); });
    // Steuern lässt sich nicht jedes Band. Fehlt der Steuerpunkt, zeigt die App nur an
    this.canIncline = this.canDrive = this.canSpeed = false; this.ctl = null;
    try { let ctl: Control | null = null; const cp = await this.sub(s, 0x2AD9, d => ctl?.answer(d)); this.ctl = ctl = new Control(cp); this.canDrive = true; }
    catch { if (!g.connected) throw new Error('Verbindung abgebrochen.'); }
    if (this.ctl) {
      this.canSpeed = true; this.minV = 1; this.maxV = 6; this.stepV = .1; // vorsichtig, falls das Band keinen Bereich nennt
      try {
        const r = await (await s.getCharacteristic(uuid(0x2AD4))).readValue(), lo = r.getUint16(0, true) / 100, hi = r.getUint16(2, true) / 100, st = r.getUint16(4, true) / 100;
        if (hi > lo) { this.minV = Math.max(.5, lo); this.maxV = hi; this.stepV = Math.max(.1, st); }
      } catch { if (!g.connected) throw new Error('Verbindung abgebrochen.'); }
    }
    if (this.ctl)
    try {
      const r = await (await s.getCharacteristic(uuid(0x2AD5))).readValue(), lo = r.getInt16(0, true) / 10, hi = r.getInt16(2, true) / 10;
      if (hi > lo) { this.minInc = Math.max(0, lo); this.maxInc = hi; this.canIncline = true; }
    } catch { if (!g.connected) throw new Error('Verbindung abgebrochen.'); }
    this.freshInc(); this.wantInc = null; this.vFails = this.ignored = 0; if (this.canIncline) this.note(`laut Band ${num(this.minInc)} bis ${num(this.maxInc)} %`);
  }
  // Kein Standardprotokoll: festhalten, was das Gerät stattdessen anbietet
  private async inspect(g: BluetoothRemoteGATTServer) {
    const short = (u: string) => u.toLowerCase().replace(/^0000(....)-0000-1000-8000-00805f9b34fb$/, '0x$1');
    let list: BluetoothRemoteGATTService[] = []; try { list = await g.getPrimaryServices(); } catch { /* keine bekannten */ }
    if (!list.length) this.log.push('Keine bekannten Dienste gefunden');
    for (const s of list) {
      this.log.push('Dienst ' + short(s.uuid));
      try { for (const c of await s.getCharacteristics()) this.log.push('  ' + short(c.uuid) + ' ' + (['read', 'write', 'writeWithoutResponse', 'notify', 'indicate'] as const).filter(k => c.properties[k]).join(', ')); } catch { /* weiter */ }
    }
  }
  protected lost() { if (this.own && this.rolling) this.heldV = this.sentV ?? this.speed! * 3.6; this.ctl?.close(); this.ctl = null; this.canIncline = this.canDrive = this.canSpeed = false; this.confirmedInc = this.sentV = this.goal = null; this.own = false; }
  get speed() { return this.get('v'); }
  get incline() { return this.get('inc'); }
  // Viele Bänder laufen mit 1 km/h an, das sind nur 0,28 m/s
  get rolling() { return (this.speed ?? 0) > MOVING; }
  /** Muss die App das Band erst starten? Nicht, wenn es schon läuft und nicht gerade ausläuft */
  get needsStart() { return this.canDrive && !this.demo && (this.halted || !this.rolling); }
  /** Zählt das Band vor dem Anlaufen selbst herunter? Bei jedem Start gemessen und je Gerät gemerkt. Merach tut es */
  get ownTimer() { const n = this.device?.name ?? ''; return load<Record<string, boolean>>('bandTimer', {})[n] ?? /^(MRK|MERACH)/i.test(n); }
  private moved() {
    const on = this.rolling; if (!on) { this.halted = this.own = false; this.sentV = this.goal = this.heldV = null; if (this.rolled) this.freshInc(); }
    const clear = !!this.warn && (this.warnFor === 'start') === on; if (clear) this.warn = '';
    if (clear || on !== this.rolled) { this.rolled = on; this.emit(); }
  }
  private alarm(kind: 'start' | 'stop', text: string) { this.warnFor = kind; this.warn = text; this.emit(); }
  /** Band starten. Nur nach einem Klick und dem Herunterzählen aufrufen */
  async go() {
    const me = ++this.turn, ctl = this.ctl; this.warn = ''; if (!ctl || !this.needsStart) return;
    const slowing = this.halted, sent = Date.now(); this.halted = false; this.sentV = null; this.own = false; this.starting = true; this.order = me; this.emit();
    const no = (why = '') => this.alarm('start', `Das Laufband startet nicht von selbst${why}. Starte es am Gerät.`);
    try {
      try { await ctl.send(cmdStart, true); }
      catch (e) { if (me !== this.turn) return; const c = (e as CtlError).code; if (c || ctl !== this.ctl) return no(c ? ' (' + (e as Error).message + ')' : ''); }
      if (this.order === me) this.order = 0;
      // Viele Bänder zählen selbst noch einmal herunter
      for (let i = 0; i < 30; i++) { if (me !== this.turn || ctl !== this.ctl) return; if (this.rolling && (!slowing || i > 5)) { this.own = this.quick = true; this.ref = 1; if (!slowing) save('bandTimer', { ...load<Record<string, boolean>>('bandTimer', {}), [this.device?.name ?? '']: Date.now() - sent > 2000 }); return; } await wait(500); }
      if (me === this.turn) no();
    } finally { if (this.order === me) this.order = 0; if (me === this.turn) this.starting = false; this.emit(); }
  }
  /** Band sofort anhalten. soft: Pause statt Stopp, falls das Band beides kennt */
  async halt(soft = false) {
    const me = ++this.turn, was = this.speed ?? 0, began = this.starting; this.starting = false; this.sentV = this.goal = null; if (this.demo) return;
    const no = (why: string) => this.alarm('stop', why + ' Halt es bitte am Gerät an.');
    if (!this.ctl) { if (was > MOVING || this.state !== 'on') no(this.state === 'on' ? 'Dieses Laufband lässt sich nicht von hier anhalten.' : 'Das Laufband ist gerade nicht verbunden.'); return; }
    this.halted = this.speed === null || was > MOVING; this.warn = ''; this.order = me; this.emit();
    const stop = async (list: number[][]) => {
      for (const c of list) { try { if (!this.ctl) return false; await this.ctl.send(c, true); return true; } catch { if (me !== this.turn) return false; } }
      return false;
    };
    try {
      const ok = await stop(soft && !began ? [cmdPause, cmdStop] : [cmdStop, cmdPause]); if (me !== this.turn) return;
      if (!ok && (this.rolling || this.speed === null)) no('Das Laufband nimmt den Stopp nicht an.');
      // Auslaufen beobachten. Wird es nach 4 Sekunden nicht langsamer, noch einmal stoppen und warnen
      for (let i = 0; i < 40; i++) {
        await wait(500); if (me !== this.turn) return;
        // Mitten im Countdown des Bandes: es könnte den Stopp überhören und doch noch anlaufen
        if (!this.rolling) { if (!began || i > 13) return; continue; }
        if (began && i % 4 === 0) await stop([cmdStop]);
        if (me !== this.turn) return;
        if (i === 7 && this.speed! > was * .9) { no('Das Laufband läuft weiter.'); await stop([cmdStop]); }
      }
      if (me === this.turn) no('Das Laufband läuft weiter.');
    } finally { if (this.order === me) this.order = 0; }
  }
  /** Eingestelltes Tempo ändern. Wirkt sofort, wenn das Band läuft, sonst beim nächsten Start */
  setBase(kmh: number) {
    this.base = Math.round(Math.min(this.maxV, Math.max(this.minV, kmh)) * 10) / 10;
    if (this.rolling) { this.own = this.quick = true; this.heldV = null; }
    this.emit();
  }
  /** Tempo in m/s, das die Seite bei Steigung g einstellen wird. null: das Band wird von Hand bedient */
  speedAt(g: number, k: number) { return this.demo || !this.canSpeed || this.base === null ? null : Math.min(this.base, this.maxV, Math.max(this.minV, this.base * Math.min(1, easing(g, k) / Math.max(this.ref, easing(g, k)))), this.capped) / 3.6; }
  private get capped() { return this.cap === null ? Infinity : Math.max(this.minV, this.cap); }
  /** Nach dem Neuladen: Läuft das Band noch so schnell, wie die Seite es zuletzt eingestellt hat, gilt das alte Tempo weiter.
   *  Hat es inzwischen jemand am Gerät verstellt, übernimmt steer() dessen Wert */
  takeOver(base: number, g: number, k: number) {
    this.base = Math.min(this.maxV, Math.max(this.minV, base)); this.own = false; if (!this.rolling) return;
    const v = this.speed! * 3.6; if (Math.abs(v - Math.min(this.base * easing(g, k), this.capped)) > .35) return;
    this.own = this.arrived = true; this.quick = false; this.ref = 1; this.sentV = this.fromV = v; this.sentAt = Date.now();
  }
  /** Tempo nachführen, regelmäßig aufrufen. Von selbst nie schneller als das eingestellte Tempo, nie bei stehendem Band.
   *  Drückt jemand am Gerät, gilt dessen Wert */
  steer(g: number, k: number) {
    if (this.demo || !this.ctl || !this.canSpeed || this.order || this.busy || !this.rolling) return;
    const now = Date.now(), v = this.speed! * 3.6, f = easing(g, k);
    if (Math.abs(v - this.seenV) > .1) { this.seenV = v; this.seenAt = now; }
    const calm = now - this.seenAt, hold = () => { this.sentV = this.fromV = v; this.sentAt = now; this.arrived = this.own = true; this.quick = false; this.heldV = null; };
    const adopt = () => {
      this.hands++;
      // Am Berg schneller gedrückt, aber nicht über das eingestellte Tempo: nur hier weniger bremsen, danach geht es zum alten Tempo zurück
      if (this.own && this.base !== null && f < 1 && v < this.base - .05 && v > this.base * Math.min(1, f / this.ref) + .15) this.ref = f * this.base / v;
      else { this.base = Math.round(v * 10) / 10; this.ref = f; }
      hold(); this.goal = Math.round(v * 10) / 10; this.emit();
    };
    // Nach einem Verbindungsabriss mit unverändertem Tempo weiterlaufen: das war das Bergtempo der Seite, kein neuer Wunsch
    if (!this.own || this.base === null) { if (calm > 3000) { if (this.base !== null && this.heldV !== null && Math.abs(v - this.heldV) <= .35) { hold(); this.emit(); } else adopt(); } return; }
    if (this.sentV !== null && Math.abs(v - this.sentV) <= .2) { this.arrived = true; this.ignored = 0; this.fromV = this.sentV; }
    else if (this.sentV !== null) {
      // Außerhalb des Wegs vom alten zum neuen Tempo: da hat jemand am Gerät gedrückt
      if (v < Math.min(this.fromV, this.sentV) - .2 || v > Math.max(this.fromV, this.sentV) + .2) { if (calm > 1500 && now - this.sentAt > 1500) adopt(); return; }
      // Den Befehl überhört, zum Beispiel während sich die Neigung verstellt. Dann noch einmal, das eingestellte Tempo bleibt
      if (calm > 5000 && now - this.sentAt > 6000) { if (Math.abs(v - this.fromV) > .2) this.ignored = 0; else if (++this.ignored >= 3) return this.noSpeed(); this.sentV = this.fromV = v; this.arrived = true; }
    }
    const near = this.sentV === null || Math.abs(v - this.sentV) <= .2;
    this.ref = Math.max(this.ref, f);
    const raw = Math.min(this.maxV, this.capped, Math.max(this.minV, this.base * Math.min(1, f / this.ref))), goal = Math.min(this.base, Math.round(raw / this.stepV) * this.stepV), cur = this.sentV ?? v;
    this.goal = Math.round(goal * 100) / 100;
    if (Math.abs(this.goal - cur) < .05) { this.quick = false; return; }
    // Kleine Wellen im Gelände nicht mitmachen, aber genau zum eingestellten Tempo zurückkehren
    if (!this.quick && Math.abs(this.goal - cur) < .19 && this.goal !== this.base) { /* Die Anzeige nennt das Tempo, das wirklich eingestellt ist, nicht das knapp daneben gerechnete */ this.goal = Math.round(cur * 100) / 100; return; }
    const up = this.goal > cur; if (up && !near) return;
    if (now - this.sentAt < (this.quick ? up ? 2000 : 800 : 4000)) return;
    const next = paceStep(cur, this.goal, this.quick);
    this.busy = true; this.sentV = next; this.fromV = v; this.sentAt = now; this.arrived = false;
    this.ctl.send(cmdSpeed(next), true).then(() => { this.vFails = 0; }, e => {
      // Ohne Antwort zeigt das gemessene Tempo, ob es geklappt hat
      if (e instanceof Superseded || !(e as CtlError).code) return;
      this.sentV = null; if (++this.vFails >= 3) this.noSpeed();
    }).finally(() => { this.busy = false; this.emit(); });
  }
  private noSpeed() { this.canSpeed = false; this.goal = null; this.error = 'Das Laufband nimmt das Tempo nicht an. Stell es bitte am Gerät ein.'; }
  setTilt(g: number) { this.tilt = Math.min(this.maxInc, Math.max(this.minInc, g)); this.freshInc(); this.emit(); }
  /** Fährt die Neigung gerade von selbst mit? */
  get following() { return this.auto && this.canIncline && this.error !== NO_INC; }
  setAuto(on: boolean) { this.auto = on; save('neigung', on); this.freshInc(); this.emit(); }
  /** Neigung neu schicken, auch wenn der Wert derselbe ist: nach einer Pause stehen viele Bänder wieder flach */
  freshInc() { this.confirmedInc = null; this.reached = false; this.still = this.fails = 0; this.lastTry = 0; if (this.error === NO_INC) this.error = ''; }
  private note(text: string) { this.log.push(new Date().toLocaleTimeString('de-DE') + ' Neigung ' + text); if (this.log.length > 80) this.log.splice(2, 1); }
  /** Neigung nachführen: abschaltbar, nur bei laufendem Band, höchstens alle 5 s. Eine Bestätigung allein reicht nicht, die gemeldete Neigung muss stimmen */
  follow(route: number | null) {
    const g = this.auto && route !== null ? route : this.tilt; if (g === null || !this.ctl || !this.canIncline || this.busy || this.order || !this.rolling) return;
    const v = Math.round(Math.min(this.maxInc, Math.max(this.minInc, g)) * 2) / 2, now = Date.now(), cur = this.incline;
    if (cur !== this.seenInc) { this.seenInc = cur; this.seenIncAt = now; }
    // Manche Bänder kennen nur ganze Prozent
    if (v === this.wantInc && cur !== null && Math.abs(cur - v) < .6) {
      if (!this.reached) this.note(num(cur) + ' % erreicht');
      this.reached = true; this.confirmedInc = v; this.still = this.fails = 0; if (this.error === NO_INC) { this.error = ''; this.emit(); } return;
    }
    // Einmal erreicht und danach am Gerät verstellt: gilt, bis die Strecke etwas anderes will
    if (v === this.confirmedInc && (this.reached || cur === null)) return;
    if (v === this.confirmedInc) {
      if (now - Math.max(this.seenIncAt, this.lastTry) < (this.still < 3 ? 7000 : 30000)) return;
      this.still++; this.note(`bleibt bei ${num(cur!)} % statt ${num(v)} %`);
      if (this.still >= 2 && v > SAFE_INC) { this.limitInc(cur!); return; }
      if (this.still === 3) this.error = NO_INC;
    } else if (now - this.lastTry < (this.fails < 3 ? 5000 : 30000)) return;
    if (v !== this.wantInc) this.still = 0;
    this.wantInc = v; this.busy = true; this.reached = false; this.lastTry = now; this.note(num(v) + ' % geschickt');
    this.ctl.send(cmdIncline(v)).then(() => { this.confirmedInc = v; this.fails = 0; }, e => {
      if (e instanceof Superseded) return;
      this.note('abgelehnt: ' + (e as Error).message);
      if ((e as CtlError).code && v > SAFE_INC) { this.limitInc(0); return; }
      if (++this.fails === 3) this.error = NO_INC;
    }).finally(() => { this.busy = false; this.emit(); });
  }
  /** Das Band kann weniger, als es meldet */
  private limitInc(cur: number) { this.maxInc = Math.min(this.maxInc - .5, Math.max(SAFE_INC, Math.round(cur * 2) / 2)); this.confirmedInc = null; this.still = 0; this.lastTry = 0; this.note('ab jetzt höchstens ' + num(this.maxInc) + ' %'); this.emit(); }
  startDemo() { this.demo = true; this.error = ''; this.set('on', 'Vorführgerät'); }
  feed(v: number, inc: number) { this.put('v', v); this.put('inc', inc); }
}

export class HeartRate extends Device {
  label = 'Pulsgurt';
  // Uhren melden sich oft nur mit Namen, nicht als Pulsgurt: dann hilft die Liste aller Geräte
  options(all = false): RequestDeviceOptions { return all ? { acceptAllDevices: true, optionalServices: [HRS] } : { filters: [{ services: [HRS] }] }; }
  protected async setup(g: BluetoothRemoteGATTServer) {
    const hrs = await g.getPrimaryService(HRS).catch((e: Error) => { throw e.name === 'NotFoundError' ? new Unsupported('Dieses Gerät sendet keinen Puls. Bei einer Uhr muss zuerst eine App laufen, die den Puls per Bluetooth sendet.') : e; });
    await this.sub(hrs, 0x2A37, d => { const h = heartRate(d); if (h > 25) { this.put('hr', h); this.shown(); } });
  }
  /** Die Anzeige soll jeden Messwert zeigen, und auch merken, wenn keiner mehr kommt */
  private shown() { this.emit(); clearTimeout(this.quiet); this.quiet = window.setTimeout(() => this.emit(), HR_FRESH + 100); }
  private quiet = 0;
  protected lost() { clearTimeout(this.quiet); }
  get bpm() { return this.get('hr', HR_FRESH); }
}

const ZWIFT = (n: number) => `0000000${n}-19ca-4651-86e5-fa29dcdd09d1`, ZWIFT2 = uuid(0xFC82);
/** Zwift Click als Fernbedienung zum Schalten. Nach "RideOn" ohne Schlüssel schickt er seine Tasten unverschlüsselt */
export class Clicker extends Device {
  label = 'Zwift Click'; onShift: (d: 1 | -1) => void = () => {}; onReady: () => void = () => {}; /** Zuletzt gedrückt, zum Ausprobieren vor dem Start */ last: 1 | -1 | null = null;
  private was: Press = { up: false, down: false }; protected rounds = 200;
  options(all: boolean): RequestDeviceOptions { const optionalServices = [ZWIFT(1), ZWIFT2]; return all ? { acceptAllDevices: true, optionalServices } : { filters: [{ namePrefix: 'Zwift Click' }, { services: [ZWIFT(1)] }, { services: [ZWIFT2] }], optionalServices }; }
  protected async setup(g: BluetoothRemoteGATTServer) {
    let s: BluetoothRemoteGATTService | null = null, gone: Error | null = null;
    for (const id of [ZWIFT2, ZWIFT(1)]) if (!s) try { s = await g.getPrimaryService(id); } catch (e) { gone = e as Error; }
    if (!s) { if (!g.connected || gone!.name !== 'NotFoundError') throw gone; throw new Unsupported('Dieser Click gibt seine Tasten nicht frei. Aktualisiere ihn in der App „Zwift Companion“. Beim Click V2 brauchst du den rechten mit der Plus-Taste, den linken sperrt Zwift.'); }
    this.was = { up: false, down: false };
    await this.sub(s, ZWIFT(2), d => this.press(clickPress(d))); await this.sub(s, ZWIFT(4), () => {});
    const rx = await s.getCharacteristic(ZWIFT(3)), hi = Uint8Array.from([0x52, 0x69, 0x64, 0x65, 0x4f, 0x6e]);
    await (rx.writeValueWithoutResponse ? rx.writeValueWithoutResponse(hi) : rx.writeValue(hi));
    this.onReady();
  }
  private press(p: Press | null) {
    if (!p) return; const { up, down } = this.was; this.was = p;
    const go = (d: 1 | -1) => { debug.add('Click: ' + (d > 0 ? 'schwerer' : 'leichter')); this.last = d; this.onShift(d); this.emit(); };
    if (p.up && !up) go(1); if (p.down && !down) go(-1);
  }
  protected lost() { this.was = { up: false, down: false }; }
  protected retryText() { return 'Schläft. Drück eine Taste am Click, dann verbindet er sich wieder'; }
}

export const trainer = new Trainer(), belt = new Treadmill(), strap = new HeartRate(), clicker = new Clicker();
