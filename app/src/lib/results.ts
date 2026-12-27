import { avg, bestAvg } from './metrics.ts';
import type { TestKind } from './workouts.ts';

/** Testabschnitt: von, bis in Sekunden, dazu ein Kennzeichen für den Abschnitt */
export type Span = [number, number, number];
export type Found = { figs: { k: string; v: string; u: string }[]; ftp?: number; hrMax?: number; text: string };
const de = (v: number, n = 0) => v.toLocaleString('de-DE', { minimumFractionDigits: n, maximumFractionDigits: n });
/** Der eine Wert, an dem man zwei Tests vergleicht. Puls, Profil und Critical Power taugen dafür nicht */
export const headline = (kind: TestKind, f: Found) => f.ftp ?? (['min5', 'min1', 'sprint'].includes(kind) && f.figs[0] ? +f.figs[0].v.replace(/\D/g, '') : null);
/** Leistungstest auswerten. w und h: Watt und Puls für jede Sekunde, kg: Körpergewicht */
export function judge(kind: TestKind, w: number[], h: number[], spans: Span[], kg: number): Found {
  const parts = spans.map(([a, b]) => w.slice(Math.round(a), Math.round(b))), watt = (k: string, v: number) => ({ k, v: de(Math.round(v)), u: 'W' }), perKg = (v: number) => ({ k: 'Pro Kilogramm', v: de(v / kg, 2), u: 'W/kg' });
  /** Schnitt eines Abschnitts, nur wenn er ganz gefahren wurde */
  const full = (i: number, s: number) => (parts[i]?.length ?? 0) >= s * .98 ? avg(parts[i]) : null;
  const none = (text = 'Der Testabschnitt wurde nicht zu Ende gefahren, deshalb gibt es kein Ergebnis.'): Found => ({ figs: [], text });
  const ftp = (raw: number, shown: ReturnType<typeof watt>, share: number, of = 'dieses Schnitts'): Found => { const v = Math.round(raw * share); return v < 50 || v > 600 ? none('Mit diesen Werten lässt sich keine sinnvolle FTP berechnen.') : { ftp: v, figs: [watt('Deine FTP', v), shown, perKg(v)], text: share === 1 ? 'Der Schnitt über eine Stunde ist deine FTP.' : `Als FTP gelten ${de(share * 100)} % ${of}.` }; };
  if (kind === 'ramp') { const l = parts.flat(); return l.length < 180 ? none('Für eine Auswertung waren es zu wenige Stufen. Probier den sanften Stufentest.') : ftp(bestAvg(l, 60), watt('Beste Minute', bestAvg(l, 60)), .75, 'der besten Minute'); }
  if (kind === 'min20') { const a = full(0, 1200); return a === null ? none() : ftp(a, watt('Schnitt über 20 Minuten', a), .95); }
  if (kind === 'min8') { const l = [full(0, 480), full(1, 480)].filter(x => x !== null), a = Math.max(...l); return !l.length ? none() : ftp(a, watt('Bester Versuch über acht Minuten', a), .9, 'des besseren Versuchs'); }
  if (kind === 'min60') { const a = full(0, 3600); return a === null ? none() : ftp(a, watt('Schnitt über 60 Minuten', a), 1); }
  if (kind === 'cp') {
    const a = full(0, 180), b = full(1, 720); if (a === null || b === null) return none('Dafür braucht es beide Abschnitte bis zum Ende.');
    const cp = (12 * b - 3 * a) / 9; return a <= b || cp <= 0 ? none('Die drei Minuten müssen stärker sein als die zwölf, sonst lässt sich nichts berechnen.') : { figs: [watt('Critical Power', cp), watt('Drei Minuten', a), watt('Zwölf Minuten', b), perKg(cp)], text: 'Critical Power ist die Grenze, unter der du sehr lange durchhältst. Sie liegt meist etwas über der FTP.' };
  }
  if (kind === 'puls') {
    const l = spans.flatMap(([a, b]) => h.slice(Math.round(a), Math.round(b))).filter(x => x > 0); if (l.length < 60) return none('In diesem Abschnitt kam kein Puls an.');
    // Drei Schläge hintereinander, damit ein einzelner Messfehler nicht zählt
    const top = l.reduce((m, _, i) => i < 2 ? m : Math.max(m, Math.min(l[i], l[i - 1], l[i - 2])), 0); return top < 100 || top > 240 ? none('Der gemessene Puls ist nicht glaubwürdig.') : { hrMax: top, figs: [{ k: 'Höchster Puls', v: de(top), u: 'Schläge/min' }], text: 'Drinnen kommt man selten ganz ans Maximum. War es draußen schon einmal mehr, gilt der höhere Wert.' };
  }
  const best = (i: number | null, s: number) => bestAvg(i === null ? parts.reduce((a, p) => bestAvg(p, s) > bestAvg(a, s) ? p : a, []) : parts[i] ?? [], s);
  if (kind === 'sprint') { const v = best(null, 5); return !v ? none() : { figs: [watt('Beste fünf Sekunden', v), perKg(v)], text: 'Der stärkste der drei Sprints zählt.' }; }
  if (kind === 'min5' || kind === 'min1') { const a = full(0, kind === 'min5' ? 300 : 60); return a === null ? none() : { figs: [watt(kind === 'min5' ? 'Schnitt über fünf Minuten' : 'Schnitt über eine Minute', a), perKg(a)], text: 'Wiederhol den Test in ein paar Wochen, dann siehst du, was sich getan hat.' }; }
  const l: [string, number | null][] = [['Fünf Sekunden', best(0, 5) || null], ['Eine Minute', full(1, 60)], ['Fünf Minuten', full(2, 300)], ['20 Minuten', full(3, 1200)]];
  return l.every(x => x[1] === null) ? none() : { figs: l.filter(x => x[1] !== null).map(([k, v]) => watt(k, v!)), text: `Pro Kilogramm sind das ${l.filter(x => x[1] !== null).map(x => de(x[1]! / kg, 1)).join(', ')} Watt.` };
}
