import { useSyncExternalStore } from 'react';
/** Winziger Speicher außerhalb von React: Bluetooth und Training laufen über Seitenwechsel hinweg weiter */
export class Store {
  private n = 0; private subs = new Set<() => void>();
  subscribe = (f: () => void) => { this.subs.add(f); return () => { this.subs.delete(f); }; };
  snapshot = () => this.n;
  emit() { this.n++; this.subs.forEach(f => f()); }
}
export function useStore<T extends Store>(s: T): T { useSyncExternalStore(s.subscribe, s.snapshot); return s; }
export function load<T>(k: string, fallback: T): T { try { const v = localStorage.getItem(k); return v === null ? fallback : JSON.parse(v); } catch { return fallback; } }
export function save(k: string, v: unknown) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch { /* Speicher voll oder gesperrt */ } }
