// Block: [Anzahl, Dauer in s, Watt, Erholung in s, Watt in der Erholung]. Gleiches Format wie in der alten KICKR-Seite
export type Block = [number, number, number, number, number];
export type TestKind = 'ramp' | 'min20' | 'min8' | 'min60' | 'cp' | 'min5' | 'min1' | 'sprint' | 'profil' | 'puls';
/** Genau eins davon: b selbst gebaut, plan aus der Sammlung in Prozent der FTP, pulse nach Herzfrequenzzone geregelt */
export type Workout = { id: string; name: string; b?: Block[]; plan?: string; pulse?: { zone: number; min: number }; test?: TestKind; /** Vor dem Start gewählt: alle Watt in Prozent der vorgesehenen */ scale?: number };
/** w: Watt, auf dem Laufband Prozent des Tempos. to: gleichmäßig bis zu diesem Wert. free: Der Trainer hält keine Watt, w ist nur ein Richtwert.
 *  test: zählt für die Auswertung. ladder: Stufe eines Stufentests. hr: Hier regelt der Puls. pct: gewollte Prozent der FTP, ungerundet */
export type Step = { s: number; w: number; to?: number; j: number; part: 1 | 3; name: string; free?: true; test?: true; ladder?: true; hr?: true; pct?: number };

/** Lagen früher in jedem Konto. Nur noch da, um sie von selbst gebauten Plänen zu unterscheiden */
const STARTER: Block[][] = [[[1, 600, 120, 0, 100], [5, 180, 220, 120, 110], [1, 300, 100, 0, 100]], [[1, 300, 100, 0, 100], [1, 2100, 140, 0, 100], [1, 300, 100, 0, 100]], [[1, 600, 120, 0, 100], [2, 900, 190, 300, 100], [1, 300, 100, 0, 100]]];
export const ownPlan = (b: Block[]) => b.length > 0 && !STARTER.some(s => JSON.stringify(s) === JSON.stringify(b));
export const PARTS: [string, number, number, number, number][] = [['Einfahren', 1, 600, .55, 0], ['Dauerfahrt', 1, 1200, .7, 0], ['Sweetspot', 3, 600, .9, 300], ['Schwelle', 2, 600, .98, 300], ['Intervalle', 5, 180, 1.1, 180], ['Sprints', 8, 30, 1.5, 60], ['Ausfahren', 1, 300, .45, 0]];

export function unfold(b: Block[]): Step[] {
  const r: Step[] = [];
  b.forEach(([n, d, w, p, pw], j) => {
    for (let k = 1; k <= n; k++) {
      r.push({ s: d, w, j, part: 1, name: n > 1 ? `Intervall ${k} von ${n}` : 'Fahren' });
      if (p) r.push({ s: p, w: pw, j, part: 3, name: 'Erholung' });
    }
  });
  return r;
}
export const totalTime = (s: Step[]) => s.reduce((a, z) => a + z.s, 0);
const int = (v: unknown, a: number, b: number) => Number.isInteger(v) && (v as number) >= a && (v as number) <= b;
export const blockOk = (z: unknown): z is Block => Array.isArray(z) && z.length === 5 && int(z[0], 1, 99) && int(z[1], 5, 35999) && int(z[2], 0, 2000) && int(z[3], 0, 35999) && int(z[4], 0, 2000);
export function parseTime(t: string) {
  t = t.trim().replace(',', '.');
  const m = /^(?:(\d):)?(\d{1,3}):([0-5]?\d)$/.exec(t);
  if (m) return +(m[1] || 0) * 3600 + +m[2] * 60 + +m[3];
  return /^\d{1,3}(\.\d+)?$/.test(t) ? Math.round(+t * 60) : null;
}

/** Ein Abschnitt in Prozent der FTP */
export type Bit = { s: number; a: number; to?: number; free?: true; test?: true; name?: string };
export type Item = Bit | { n: number; of: Item[] } | { from: number; by: number };
/** Pläne der Sammlung als Text, zum Beispiel „10m 45>70, 3x(8m 90, 4m 50), 5m 45“.
 *  45>70 steigt gleichmäßig, ~ fährt man frei, ! zählt für den Test, danach darf ein Name stehen. @100+20 ist ein Stufentest ab 100 Watt, jede Minute 20 mehr */
export function parse(plan: string): Item[] {
  let i = 0; const take = (r: RegExp) => { r.lastIndex = i; const m = r.exec(plan); if (m) i = r.lastIndex; return m; };
  const list = (): Item[] => { const l = [item()]; while (take(/\s*,\s*/y)) l.push(item()); return l; };
  const item = (): Item => {
    let m = take(/(\d+)x\(/y); if (m) { const of = list(); if (plan[i++] !== ')') throw new Error('Klammer fehlt: ' + plan); return { n: +m[1], of }; }
    if (m = take(/@(\d+)\+(\d+)/y)) return { from: +m[1], by: +m[2] };
    m = take(/(?:(\d+)m)?(?:(\d+)s)? ([!~]*)(\d+)(?:>(\d+))?(?: ([^,()]+))?/y); if (!m || !m[1] && !m[2]) throw new Error(`Nicht lesbar ab ${i}: ${plan}`);
    return { s: +(m[1] ?? 0) * 60 + +(m[2] ?? 0), a: +m[4], ...(m[5] && { to: +m[5] }), ...(m[3].includes('~') && { free: true as const }), ...(m[3].includes('!') && { test: true as const }), ...(m[6] && { name: m[6].trim() }) };
  };
  const l = list(); if (i < plan.length) throw new Error(`Nicht lesbar ab ${i}: ${plan}`); return l;
}
/** Prozent der FTP in Watt, auf 5 gerundet */
export const watts = (pct: number, ftp: number) => Math.round(ftp * pct / 500) * 5;
/** Grenzen für die Anpassung vor dem Start */
export const SCALE = [50, 150] as const;
export const scaled = (w: number, scale: number) => Math.round(w * scale / 100);
/** Alle Watt anpassen. Stufentests haben ihre Stufen schon angepasst, damit sie gleich hoch bleiben */
export const sized = (l: Step[], scale = 100): Step[] => scale === 100 ? l : l.map(z => z.ladder ? z : { ...z, w: scaled(z.w, scale), ...(z.to !== undefined && { to: scaled(z.to, scale) }), ...(z.pct !== undefined && { pct: z.pct * scale / 100 }) });
const EASY = 60, WORDS: [number, string][] = [[75, 'Grundlage'], [87, 'Tempo'], [94, 'Sweetspot'], [105, 'Schwelle'], [120, 'VO₂max'], [Infinity, 'Antritt']];
/** Stufen eines Stufentests: hoch genug, dass niemand oben ankommt */
export const rungs = (first: number, more: number, ftp: number, scale = 100) => { const from = scaled(first, scale), by = Math.max(1, scaled(more, scale)); return Array.from({ length: Math.max(10, Math.ceil((ftp * 1.9 - from) / by) + 1) }, (_, k) => from + k * by); };
export const bitName = (b: Bit, first: boolean, last: boolean) => b.name ?? (first ? 'Einfahren' : last && b.a <= 65 ? 'Ausfahren' : b.a <= EASY ? 'Erholung' : WORDS.find(z => Math.max(b.a, b.to ?? 0) <= z[0])![1]);
export function planSteps(plan: string, ftp: number, scale = 100): Step[] {
  const out: Step[] = [], top = parse(plan);
  const bit = (b: Bit, j: number, count: string, first = false, last = false) => {
    const name = bitName(b, first, last), part = !first && !last && !b.name && b.a <= EASY ? 3 : 1;
    out.push({ s: b.s, w: watts(b.a, ftp), ...(b.to && { to: watts(b.to, ftp) }), j, part, name: name + (part === 1 && count ? (b.name ? ',' : '') + count : ''), pct: b.to === undefined ? b.a : (b.a + b.to) / 2, ...(b.free && { free: b.free }), ...(b.test && { test: b.test }) });
  };
  const walk = (l: Item[], j: number, k: number, n: number, set: string) => l.forEach(x => {
    if ('of' in x) for (let q = 1; q <= x.n; q++) walk(x.of, j, q, x.n, `, Serie ${k}`); else if ('a' in x) bit(x, j, ` ${k} von ${n}${set}`);
  });
  top.forEach((x, j) => {
    if ('of' in x) for (let k = 1; k <= x.n; k++) walk(x.of, j, k, x.n, '');
    else if ('from' in x) rungs(x.from, x.by, ftp, scale).forEach((w, k) => out.push({ s: 60, w, j, part: 1, name: `Stufe ${k + 1}`, test: true, ladder: true }));
    else bit(x, j, '', !j, j === top.length - 1);
  });
  return sized(out, scale);
}
/** Watt eines Abschnitts, wenn er noch rest Sekunden dauert. In Schritten von 5, damit der Trainer nicht ständig nachregelt */
export const wattsAt = (z: Step, rest: number) => z.to === undefined ? z.w : z.w + Math.round((z.to - z.w) * Math.min(1, Math.max(0, 1 - rest / z.s)) / 5) * 5;
/** Watt für jede Sekunde, für Schnitt und Belastung */
export const perSecond = (l: Step[]) => l.flatMap(z => Array.from({ length: Math.min(z.s, 36000) }, (_, i) => z.to === undefined ? z.w : z.w + (z.to - z.w) * i / z.s));
