// Fristen für alles, was aus dem Netz kommt. Sie zählen nur die Zeit, in der der eigene Faden wach war.
// Rechnet ein Faden zwölf Sekunden an einer Kachel, kann er in dieser Zeit keine Antwort annehmen. Eine gewöhnliche Uhr liefe trotzdem ab, und die Karte gälte als
// ausgeblieben, obwohl sie nach einer halben Sekunde da war: So entstanden Kacheln ohne Straßen und Häuser mitten in der Stadt.

/** Löst nach ms Millisekunden wacher Zeit mit false auf. Ein Stück, in dem der Faden blockiert war, zählt höchstens als ein Schritt. aus(): nicht mehr gebraucht */
export function wach(ms: number, schritt = 200): { p: Promise<false>; aus: () => void } {
  let uhr: ReturnType<typeof setTimeout> | undefined, rest = ms, zuletzt = performance.now();
  const p = new Promise<false>(ok => { const tick = () => { const t = performance.now(); rest -= Math.min(t - zuletzt, schritt * 1.25); zuletzt = t; if (rest <= 0) ok(false); else uhr = setTimeout(tick, Math.min(rest, schritt)); }; uhr = setTimeout(tick, Math.min(ms, schritt)); });
  return { p, aus: () => clearTimeout(uhr) };
}
/** Wartet höchstens ms Millisekunden wacher Zeit auf p. Kommt p nicht oder scheitert es, ist das Ergebnis false */
export async function inFrist<T>(p: Promise<T>, ms: number): Promise<T | false> { const w = wach(ms); try { return await Promise.race([p.catch(() => false as const), w.p]); } finally { w.aus(); } }
