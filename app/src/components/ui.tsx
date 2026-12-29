import { useEffect, useRef, useState, type ReactNode } from 'react';
import type { Profile } from '../lib/data';
import { hours } from '../lib/format';

export const Mark = () => <svg className="mark" viewBox="0 0 40 28" aria-hidden="true"><path d="M1 27 L39 27 L39 2 Z" fill="currentColor" /></svg>;
export const PATHS: Record<string, string> = {
  home: 'M3 11.5 12 4l9 7.5M6 10v10h12V10', route: 'M6 20a2 2 0 1 0 0-4 2 2 0 0 0 0 4Zm12-12a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM8 18h7a3.5 3.5 0 0 0 0-7H9a3.5 3.5 0 0 1 0-7h7',
  go: 'M3 20h18V6Z', bars: 'M4 20v-6M9 20V8M14 20v-9M19 20V4', friends: 'M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Zm-6 9c0-3.5 2.500-6 6-6s6 2.500 6 6M16 4.500a3.500 3.500 0 0 1 0 6.500M18 14.500c2 .8 3 2.800 3 5.500',
  heart: 'M12 20s-8-4.800-8-10.500A4.500 4.500 0 0 1 12 7a4.500 4.500 0 0 1 8 2.500C20 15.200 12 20 12 20Z', up: 'M12 19V5M6 11l6-6 6 6', chat: 'M4 5h16v11H9l-5 4Z',
  move: 'M4 8h15M15 4l4 4-4 4M20 16H5M9 12l-4 4 4 4', plan: 'M4 6h16v14H4ZM4 10.500h16M8.500 3.500V7M15.500 3.500V7M8 15.500l2.500 2.500 5-5',
  clock: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 7v5l3 2', gauge: 'M4.500 18a9 9 0 1 1 15 0M12 14l4-5', plus: 'M12 5v14M5 12h14',
  bell: 'M6 16.500V11a6 6 0 0 1 12 0v5.500l1.500 2h-15ZM10 21h4',
  bike: 'M6 19a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7Zm12 0a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7ZM6 15.500 9.500 8.500h6l2.500 7M9.500 8.500l3.500 7h-7M15.500 8.500 14.500 5.500h3', run: 'M14.500 5.500a1.500 1.500 0 1 0 0-3 1.500 1.500 0 0 0 0 3ZM6 11l3-3.500 4.500 1L11 14l4 2.500V22M11 14l-2.500 4H4M13.500 8.500 16 12h3.500',
};
export const Icon = ({ n }: { n: string }) => <svg className="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={PATHS[n]} /></svg>;
export function Avatar({ p, big }: { p: Pick<Profile, 'name' | 'color'>; big?: boolean }) {
  const i = p.name.trim().split(/\s+/).map(w => w[0]).slice(0, 2).join('').toUpperCase();
  return <span className={'avatar' + (big ? ' big' : '')} style={{ background: p.color }} aria-hidden="true">{i}</span>;
}
export const Fig = ({ k, v, u }: { k: string; v: ReactNode; u?: string }) => <div className="fig"><dt>{k}</dt><dd>{v}{u && <small> {u}</small>}</dd></div>;
/** Geschätzte Ankunft. In der Pause rückt sie mit der Uhr weiter */
export function Finish({ left, demo }: { left?: number | null; demo?: boolean }) {
  const [, tick] = useState(0); useEffect(() => { const i = setInterval(() => tick(x => x + 1), 5000); return () => clearInterval(i); }, []);
  if (left == null) return null;
  const rest = left < 60 ? 'unter 1 Min.' : hours(left); if (demo) return <Fig k="Noch ca." v={rest} />;
  return <Fig k="Fertig ca." v={new Date(Date.now() + left * 1000).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' })} u={`Uhr, noch ${rest}`} />;
}
export function Note({ children, bad }: { children: ReactNode; bad?: boolean }) { return children ? <p className={'note' + (bad ? ' bad' : '')} role={bad ? 'alert' : 'status'}>{children}</p> : null; }
export function Seg<T extends string>({ value, set, items, label }: { value: T; set: (v: T) => void; items: [T, ReactNode][]; label: string }) {
  return <div className="seg" role="group" aria-label={label}>{items.map(([v, t]) => <button key={v} type="button" aria-pressed={v === value} onClick={() => set(v)}>{t}</button>)}</div>;
}
/** Zweistufiger Knopf: erst fragen, dann ausführen */
export function Confirm({ children, ask, run, first, className = 'btn quiet' }: { children: ReactNode; ask: string; run: () => void; first?: () => void; className?: string }) {
  const [on, set] = useState(false);
  useEffect(() => { if (!on) return; const t = setTimeout(() => set(false), 5000); return () => clearTimeout(t); }, [on]);
  return <button type="button" className={className + (on ? ' danger' : '')} onClick={() => { if (on) { set(false); run(); } else { first?.(); set(true); } }}>{on ? ask : children}</button>;
}
export const Sketch = ({ poly }: { poly: string }) => <svg className="sketch" viewBox="-6 -6 112 112" aria-hidden="true"><polyline points={poly} /></svg>;
/** Daten laden mit Lade- und Fehlerzustand */
export function useLoad<T>(fn: () => Promise<T>, deps: unknown[]) {
  const [s, set] = useState<{ v: T | null; e: Error | null; busy: boolean }>({ v: null, e: null, busy: true }), [n, again] = useState(0), id = useRef(0);
  useEffect(() => { const me = ++id.current; set(o => ({ ...o, busy: true })); fn().then(v => { if (me === id.current) set({ v, e: null, busy: false }); }, e => { if (me === id.current) set({ v: null, e, busy: false }); }); }, [...deps, n]);
  return { ...s, reload: () => again(x => x + 1), put: (v: T) => set({ v, e: null, busy: false }) };
}
