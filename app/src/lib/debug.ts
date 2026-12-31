import { Store, load, save } from './store';
import { Verdict } from './verdict';

const MOST = 6000, HEAD = 400, hex = (n: number) => n.toString(16).padStart(2, '0');
const short = (uuid: string) => uuid.toLowerCase().replace(/^0000(....)-0000-1000-8000-00805f9b34fb$/, '$1').replace(/^([0-9a-f]{8})-.*$/, '$1');
/** Messwerte kommen mehrmals pro Sekunde: davon genügt alle paar Sekunden einer */
const OFTEN = new Set(['2ad2', '2a63', '2acd']);
/** Debug-Modus: schreibt mit, was zwischen Seite und Geräten passiert. Nur an, solange ?debug in der Adresse steht (wird bei jedem Laden neu geprüft).
 *  Der Mitschnitt liegt nur in diesem Browser, bis man ihn selbst weitergibt. Puls kommt nicht hinein */
class Debug extends Store {
  on = false; lines: string[] = []; /** Selbstständiger Vergleich von Soll und Messung */ check = new Verdict(); private told = ''; private savedAt = 0; private drawnAt = 0; private often: Record<string, { n: number; t: number }> = {};
  constructor() {
    super(); if (typeof location === 'undefined') return;
    /* Nur mit ?debug in der Adresse, bei jedem Laden neu: Früher blieb der Modus nach einem Besuch für immer an. Der alte Merker wird entfernt, der Mitschnitt bleibt für den nächsten Besuch mit ?debug liegen */
    save('debug', null); if (new URLSearchParams(location.search).has('debug')) { this.lines = load<string[]>('debugLog', []); this.start(); }
  }
  private start() {
    this.on = true; this.add('=== Seite geöffnet, ' + new Date().toLocaleString('de-DE')); this.add('Fassung ' + (document.querySelector<HTMLScriptElement>('script[type=module]')?.src.split('/').pop() ?? '?')); this.add('Browser ' + navigator.userAgent);
    addEventListener('error', e => this.add('Fehler ' + e.message)); addEventListener('unhandledrejection', e => this.add('Fehler ' + String((e.reason as Error)?.message ?? e.reason)));
    document.addEventListener('visibilitychange', () => { this.add(document.hidden ? 'Seite im Hintergrund' : 'Seite wieder sichtbar'); this.keep(); }); addEventListener('pagehide', () => this.keep());
  }
  add(text: string) {
    if (!this.on) return; const d = new Date(), now = +d;
    this.lines.push(d.toLocaleTimeString('de-DE') + '.' + String(d.getMilliseconds()).padStart(3, '0') + ' ' + text); if (this.lines.length > MOST) this.lines.splice(HEAD, this.lines.length - MOST);
    if (now - this.savedAt > 15000) this.keep(); if (now - this.drawnAt > 2000) { this.drawnAt = now; this.watch(); this.emit(); }
  }
  /** Neue Auffälligkeiten an der Stelle festhalten, an der sie auftreten */
  private watch() { const bad = this.check.findings().filter(f => f.level === 'bad'), key = bad.map(f => f.way + f.text.replace(/[\d.,±]+/g, '')).join(); if (key === this.told) return; this.told = key; bad.forEach(f => this.add(`!!! ${f.way}: ${f.text}`)); }
  /** Ergebnis in Worten, steht am Anfang der Datei */
  get report() { const sign = { ok: 'OK       ', bad: 'AUFFÄLLIG', open: 'OFFEN    ' }; return this.check.findings().map(f => `${sign[f.level]} ${f.way}: ${f.text}`); }
  /** Am Ende eines Trainings auch in den Mitschnitt, falls die Seite danach neu geladen wird */
  conclude() { if (!this.on) return; this.report.forEach(r => this.add('Befund: ' + r)); this.keep(); this.emit(); }
  /** Mitschreiben darf nie stören: Ein Fehler hier darf keinen Befehl aufhalten */
  bytes(way: '→' | '←', uuid: string, d: DataView | Uint8Array) { if (this.on) try { this.dump(way, uuid, d); } catch { /* dann fehlt die Zeile */ } }
  private dump(way: string, uuid: string, d: DataView | Uint8Array) {
    const id = short(uuid); if (id === '2a37') return; let more = '';
    if (OFTEN.has(id)) { const o = this.often[id] ??= { n: 0, t: 0 }; o.n++; if (Date.now() - o.t < 5000) return; more = ` (${o.n} seit dem letzten)`; this.often[id] = { n: 0, t: Date.now() }; }
    this.add(`${way} ${id} ${[...new Uint8Array(d.buffer, d.byteOffset, d.byteLength)].map(hex).join(' ')}${more}`);
  }
  private keep() { if (!this.on) return; this.savedAt = Date.now(); save('debugLog', this.lines); }
  clear() { this.lines = []; this.check = new Verdict(); this.told = ''; this.add('=== Neu begonnen, ' + new Date().toLocaleString('de-DE')); this.keep(); this.emit(); }
  stop() { this.on = false; this.lines = []; this.check = new Verdict(); this.told = ''; save('debug', null); save('debugLog', null); this.emit(); }
  get text() { const r = this.report; return [...(r.length ? ['=== Befund seit dem letzten Laden der Seite', ...r, 'Ist in der Wahoo-App die ERG-Glättung an, meldet der Trainer ruhigere Watt, als er wirklich bremst.', '', '=== Mitschnitt'] : []), ...this.lines].join('\n'); }
  download() { const a = document.createElement('a'), d = new Date(), two = (n: number) => String(n).padStart(2, '0'); a.href = URL.createObjectURL(new Blob([this.text], { type: 'text/plain' })); a.download = `rampe-debug-${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}-${two(d.getHours())}${two(d.getMinutes())}.txt`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); }
}
export const debug = new Debug();
