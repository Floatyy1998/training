import type { Part } from './parts.ts';
// Eine Website darf Apple Health weder lesen noch schreiben. Ein Kurzbefehl auf dem iPhone übernimmt das.
// Fremde Schritte löschen darf auch er nicht. Er zieht ab, was iPhone und Watch schon gezählt haben, und zwar je Abschnitt: Schritte aus Pausen zählen nicht mit
export const AUTO = 'Rampe Abgleich', HAND = 'Rampe Schritte', KCAL = 'Rampe Kalorien', DIST = 'Rampe Strecke';
export const missing = (steps: number, counted: number) => Math.max(0, Math.round(steps) - Math.max(0, Math.round(counted) || 0));
const run = (name: string, text: string) => `shortcuts://run-shortcut?name=${encodeURIComponent(name)}&input=text&text=${encodeURIComponent(text)}`;
export const handUrl = (steps: number) => run(HAND, String(steps));
export const kcalUrl = (kcal: number) => run(KCAL, String(kcal));
/** Aktivitätsenergie: Energie ohne den Ruheverbrauch (3,5 ml Sauerstoff je kg und Minute), den Health und Yazio getrennt zählen */
export const activeKcal = (kcal: number, sec: number, kg: number) => Math.max(0, Math.round(kcal - .0175 * kg * sec / 60));
/** Ortszeit mit Abstand zu UTC, zum Beispiel 2026-12-24T14:05:00+01:00 */
export function iso(ms: number) { const d = new Date(ms), o = -d.getTimezoneOffset(), p = (n: number) => String(Math.floor(Math.abs(n))).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}${o < 0 ? '-' : '+'}${p(o / 60)}:${p(o % 60)}`; }
/** Schritte nach Strecke auf die Abschnitte verteilen, die Summe bleibt genau */
export function split(steps: number, parts: Part[]) { const all = parts.reduce((s, p) => s + p.m, 0) || 1; let m = 0, done = 0; return parts.map(p => { m += p.m; const upto = Math.round(steps * m / all), n = upto - done; done = upto; return { Schritte: n, Von: iso(p.von), Bis: iso(p.bis) }; }).filter(p => p.Schritte > 0); }
export const autoUrl = (steps: number, parts: Part[]) => run(AUTO, JSON.stringify({ Abschnitte: split(steps, parts) }));
/** Strecke in km. Das Feld heißt trotzdem „Schritte“: So ist „Rampe Strecke“ eine Kopie von „Rampe Abgleich“, in der man nur die Art ändert */
export const distUrl = (m: number, parts: Part[]) => run(DIST, JSON.stringify({ Abschnitte: split(m, parts).map(p => ({ ...p, Schritte: p.Schritte / 1000 })) }));
export const isIphone = () => /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
