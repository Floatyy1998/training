// Feste Adressen für Modelle und Bilder: /models/bau/alpen_c.webp wird zu /fest/models/bau/alpen_c.1a2b3c4d.webp. Die Prüfsumme steht im Namen,
// deshalb darf der Browser die Datei ein Jahr behalten, ohne nachzufragen. Ändert sie sich, heißt sie anders und wird sofort neu geholt. Ohne Liste (beim Entwickeln) bleibt jede Adresse, wie sie ist.

const WURZEL = import.meta.env?.BASE_URL ?? '/'; let tafel: Map<string, string> | undefined, ganz = ''; /** Gab es unter der festen Adresse nichts, etwa weil inzwischen eine neue Fassung online ist */ const fehlt = new Set<string>();
/** liste: je Ordner eine Zeile „ordner|datei:summe,datei:summe“ */
export function setzeListe(liste: string) { if (!liste || tafel) return; tafel = new Map(); ganz = new URL(WURZEL, location.href).href; for (const z of liste.split('\n')) { const [ordner, l] = z.split('|'); for (const e of l.split(',')) { const i = e.lastIndexOf(':'); tafel.set(ordner + e.slice(0, i), e.slice(i + 1)); } } }
const teil = (u: string): [string, string] | null => { const n = u.startsWith(ganz) ? ganz.length : u.startsWith(WURZEL) ? WURZEL.length : 0; return n ? [u.slice(0, n), u.slice(n)] : null; };
export function fest(u: string): string { if (!tafel) return u; const t = teil(u), s = t && tafel.get(t[1]); return s && !fehlt.has(t[1]) ? t[0] + 'fest/' + t[1].replace(/(\.\w+)$/, `.${s}$1`) : u; }
/** Wie fetch, aber mit fester Adresse */
export async function hole(u: string, o?: RequestInit): Promise<Response> { const f = fest(u); if (f !== u) { const r = await fetch(f, o); if (r.ok && !startseite(r)) return r; fehlt.add(teil(u)![1]); } const r = await fetch(u, o); return r.ok && startseite(r) ? new Response(null, { status: 404, statusText: 'fehlt' }) : r; }
/** Manche Server (auch unserer) antworten auf eine fehlende Datei mit der Startseite statt mit 404. Das zählt als fehlend */
const startseite = (r: Response) => !!r.headers.get('content-type')?.includes('text/html');
const warte = (ms: number) => new Promise<void>(r => setTimeout(r, ms)), gemeldet = new Set<string>();
/** Fehlt etwas, steht das genau einmal in der Konsole, egal wie oft es gebraucht wird */
export function einmal(was: string, e?: unknown) { if (gemeldet.has(was)) return; gemeldet.add(was); console.warn('Fehlt, es geht ohne weiter:', was, e instanceof Error ? e.message : e ?? ''); }
/** Wiederholt, was am Netz scheitert, nach je einer Pause. pausen: Millisekunden bis zum nächsten Versuch */
export async function nochmal<T>(tu: () => Promise<T>, pausen: readonly number[] = [400, 1500]): Promise<T> { for (let i = 0; ; i++) try { return await tu(); } catch (e) { if (i >= pausen.length) throw e; await warte(pausen[i]); } }
/** Das Netz oder der Server hakt gerade. Etwas anderes als eine Datei, die es nicht gibt: Hier lohnt es sich, später wieder zu fragen */
export class Netzfehler extends Error {}
const amNetz = <T>(u: string, p: Promise<T>): Promise<T> => p.catch(e => { throw new Netzfehler(u + ' ' + (e instanceof Error ? e.message : e)); });
/** Holt eine eigene JSON-Datei. Fehlt sie oder ist sie halb geschrieben, folgen zwei weitere Versuche, dann ein Fehler. Lag es am Netz, ist es ein Netzfehler */
export const holeJson = <T>(u: string, pausen?: readonly number[]): Promise<T> => nochmal(async () => { const r = await amNetz(u, hole(u)); if (!r.ok) throw new (r.status >= 500 || r.status === 429 || r.status === 408 ? Netzfehler : Error)(u + ' ' + r.status); return JSON.parse(await amNetz(u, r.text())) as T; }, pausen);
/** Versucht es bei einem Netzfehler immer wieder. Schluss ist erst, wenn die Datei wirklich fehlt oder kaputt ist, oder wenn sie weiter scheitert, obwohl probe längst wieder ankommt */
export async function beharrlich<T>(tu: () => Promise<T>, probe: () => Promise<boolean>, tot: () => boolean = () => false, pausen: readonly number[] = [2000, 5000, 10000, 20000]): Promise<T> { for (let i = 0; ; i++) try { return await tu(); } catch (e) { if (!(e instanceof Netzfehler) || tot() || i > 1 && await probe().catch(() => false)) throw e; await warte(pausen[Math.min(i, pausen.length - 1)]); if (tot()) throw e; } }
/** Unter dieser festen Adresse kam nichts: der nächste Versuch nimmt die gewöhnliche */
export function kamNicht(u: string) { const t = teil(u); if (t?.[1].startsWith('fest/')) fehlt.add(t[1].slice(5).replace(/\.[\w-]{8}(\.\w+)$/, '$1')); }
