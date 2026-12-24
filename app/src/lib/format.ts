const p2 = (n: number) => String(n).padStart(2, '0');
export function time(s: number) { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return (h ? h + ':' + p2(m) : m) + ':' + p2(s % 60); }
export const num = (v: number, n = 0) => v.toLocaleString('de-DE', { minimumFractionDigits: n, maximumFractionDigits: n }).replace(/^-/, '−').replace(/^−(0(,0+)?)$/, '$1');
export const km = (m: number, n = 1) => num(m / 1000, n);
export const pace = (v: number) => v > .3 ? time(1000 / v) : '–';
export function hours(s: number) { const h = Math.floor(s / 3600), m = Math.round(s % 3600 / 60); return h ? `${h} Std. ${m} Min.` : `${m} Min.`; }
export function when(ms: number) {
  const d = new Date(ms), now = new Date(), day = (x: Date) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((day(now) - day(d)) / 864e5), t = d.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
  if (diff === 0) return `Heute um ${t}`; if (diff === 1) return `Gestern um ${t}`;
  return d.toLocaleDateString('de-DE', { day: 'numeric', month: 'long', ...(d.getFullYear() !== now.getFullYear() && { year: 'numeric' }) }) + ` um ${t}`;
}
/** Montag 0 Uhr */
export function weekStart(ms = Date.now(), back = 0) { const d = new Date(ms); return new Date(d.getFullYear(), d.getMonth(), d.getDate() - (d.getDay() + 6) % 7 - back * 7).getTime(); }
