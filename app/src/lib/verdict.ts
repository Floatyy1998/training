// Kommt an der Bremse an, was die Seite will? Vergleicht Soll und Messung, damit niemand nach Gefühl urteilen muss. Ohne Browser testbar
export type Sample = { /** Sekunden */ t: number; /** Kanal */ way: string; kind: 'erg' | 'sim'; /** Watt oder Steigung in % */ want: number; w: number | null; cad: number | null; /** Rolle in m/s */ v: number | null; kg: number };
export type Finding = { way: string; level: 'ok' | 'bad' | 'open'; text: string };
type Run = { want: number; from: number; t: number[]; w: number[]; cad: number[] };
type Way = { sent: number; good: number; mute: number; refused: number; failed: number; ms: number[]; twice: number; lastPower: string; /** Kraft in N: berechnet, gemessen */ force: [number, number][]; runs: Run[] };
const G = 9.81, CRR = .004, AIR = .255; // dieselben Werte, die der Trainer bekommt
const avg = (a: number[]) => a.reduce((s, x) => s + x, 0) / a.length, at = (a: number[], q: number) => [...a].sort((x, y) => x - y)[Math.round((a.length - 1) * q)];
/** Halbe Breite, in der 90 % der Werte liegen */
export const swing = (a: number[]) => (at(a, .95) - at(a, .05)) / 2;
/** Takt einer Schwankung in Sekunden, null ohne erkennbare Wiederholung */
export function period(a: number[], dt: number) {
  const m = avg(a), x = a.map(v => v - m), all = avg(x.map(v => v * v)); if (!all) return null;
  const like = (k: number) => { let s = 0; for (let i = k; i < x.length; i++) s += x[i] * x[i - k]; return s / (x.length - k) / all; };
  for (let k = Math.max(2, Math.round(1.5 / dt)); k * dt <= 15 && k < x.length / 2; k++) { const r = like(k); if (r > .4 && r >= like(k - 1) && r > like(k + 1)) return k * dt; }
  return null;
}
const de = (v: number, n = 0) => v.toLocaleString('de-DE', { minimumFractionDigits: n, maximumFractionDigits: n });

/** Erst nach so vielen Sekunden zählen feste Watt: so lange darf der Trainer brauchen, um sie zu erreichen */
const SETTLE = 8, ENOUGH = 20, SPAN = 2;
export class Verdict {
  private ways: Record<string, Way> = {}; private win: Sample[] = []; private last: Sample | null = null; private skip = 0;
  private way(n: string) { return this.ways[n] ??= { sent: 0, good: 0, mute: 0, refused: 0, failed: 0, ms: [], twice: 0, lastPower: '', force: [], runs: [] }; }
  /** Ein Befehl und was daraus wurde. power: setzt feste Watt */
  command(way: string, bytes: number[], power: boolean, end: 'good' | 'mute' | 'refused' | 'failed', ms: number) {
    const w = this.way(way), key = power ? bytes.join() : ''; w.sent++; w[end]++; if (end === 'good') { w.ms.push(ms); if (w.ms.length > 500) w.ms.shift(); }
    if (power && key === w.lastPower && end !== 'failed') w.twice++; w.lastPower = key;
  }
  sample(s: Sample) {
    if (s.w === null || s.cad === null || s.cad < 40) { this.win = []; return; }
    const w = this.way(s.way);
    if (s.kind === 'erg') {
      this.win = []; let r = w.runs.at(-1); if (!r || r.want !== s.want || s.t - (r.t.at(-1) ?? r.from) > 15) { r = { want: s.want, from: s.t, t: [], w: [], cad: [] }; w.runs.push(r); if (w.runs.length > 40) w.runs.shift(); }
      if (s.t - r.from < SETTLE) return; r.t.push(s.t); r.w.push(s.w); r.cad.push(s.cad); if (r.t.length > 1200) { r.t.shift(); r.w.shift(); r.cad.shift(); } return;
    }
    if (s.v === null || s.v < 2) { this.win = []; return; }
    // Kleine Änderungen gehören dazu, der virtuelle Gang rechnet ständig nach. Nach einem Sprung muss die Bremse erst nachkommen, der KICKR CORE braucht 3 bis 4 Sekunden
    if (this.last && (this.last.way !== s.way || Math.abs(this.last.want - s.want) > .8)) { this.win = []; this.skip = s.t + 4; } this.last = s;
    if (s.t < this.skip) return; this.win.push(s); if (s.t - this.win[0].t < SPAN) return;
    // Nur gleichmäßiges Treten: Beim Beschleunigen steckt die Kraft im Schwungrad
    const v = this.win.map(x => x.v!), mean = avg(v); if ((Math.max(...v) - Math.min(...v)) / mean < .05) { w.force.push([avg(this.win.map(x => x.kg * G * (Math.sin(Math.atan(x.want / 100)) + CRR) + AIR * x.v! ** 2)), avg(this.win.map(x => x.w!)) / mean]); if (w.force.length > 400) w.force.shift(); }
    this.win = [];
  }
  private hills(way: string, w: Way): Finding {
    const f = w.force.filter(([x]) => x > 0), xs = f.map(p => p[0]), range = f.length ? Math.max(...xs) - Math.min(...xs) : 0;
    if (f.length < 5 || range < 20) return { way, level: 'open', text: 'Steigung und Gänge: noch zu wenig Daten. Fahr die Strecke und schalte ein paar Gänge hoch und runter, jeden etwa 10 Sekunden lang.' };
    const mx = avg(xs), my = avg(f.map(p => p[1])), k = avg(f.map(([x, y]) => (x - mx) * (y - my))) / avg(xs.map(x => (x - mx) ** 2)), base = `berechnet ${de(mx)} N, gemessen ${de(my)} N, ${f.length} Messungen`;
    if (k < .35) return { way, level: 'bad', text: `Steigung und Gänge kommen nicht an: Soll der Widerstand steigen, kommen davon nur ${de(Math.max(0, k * 100))} % am Pedal an (${base}).` };
    if (k < .65 || k > 1.5) return { way, level: 'bad', text: `Steigung und Gänge kommen ${k < 1 ? 'zu schwach' : 'zu stark'} an: ${de(k * 100)} % der gewollten Änderung (${base}).` };
    return { way, level: 'ok', text: `Steigung und Gänge kommen an: ${de(k * 100)} % der gewollten Änderung (${base}).` };
  }
  private watts(way: string, w: Way): Finding[] {
    const runs = w.runs.filter(r => r.t.length > 20 && r.t.at(-1)! - r.t[0] >= ENOUGH); if (!runs.length) return [{ way, level: 'open', text: 'Feste Watt: noch zu wenig Daten. Stell feste Watt ein und tritt eine halbe Minute gleichmäßig.' }];
    return runs.map(r => {
      const mean = avg(r.w), off = mean - r.want, wave = swing(r.w), cad = swing(r.cad), beat = period(r.w, (r.t.at(-1)! - r.t[0]) / (r.t.length - 1)), wrong = Math.abs(off) > Math.max(8, r.want * .06), rough = wave > Math.max(12, r.want * .08);
      return { way, level: wrong || rough ? 'bad' : 'ok', text: `Feste ${de(r.want)} Watt ${wrong ? `werden nicht getroffen: im Schnitt ${de(mean)}` : `getroffen: im Schnitt ${de(mean)}`}, ${rough ? 'schwankt um' : 'ruhig mit'} ±${de(wave)} Watt${rough && beat ? `, etwa alle ${de(beat, 1)} s` : ''}, Trittfrequenz ±${de(cad)}${rough && cad > avg(r.cad) * .08 ? ', kann also auch am ungleichmäßigen Treten liegen' : ''} (${de(r.t.at(-1)! - r.t[0])} s).` };
    });
  }
  private orders(way: string, w: Way): Finding {
    const bad = w.refused + w.failed > w.sent * .1 || w.twice > 0, some = (n: number, t: string) => n ? `, ${n} ${t}` : '';
    return { way, level: bad ? 'bad' : 'ok', text: `${w.sent} Befehle: ${w.good} bestätigt${some(w.mute, 'ohne Antwort')}${some(w.refused, 'abgelehnt')}${some(w.failed, 'nicht geschrieben')}${w.twice ? `, ${w.twice}-mal dieselben Watt erneut geschickt` : ''}${w.ms.length ? `, Antwort nach ${de(at(w.ms, .5))} ms, höchstens ${de(Math.max(...w.ms))} ms` : ''}.` };
  }
  findings(): Finding[] { return Object.entries(this.ways).flatMap(([n, w]) => [this.orders(n, w), this.hills(n, w), ...this.watts(n, w)]); }
}
