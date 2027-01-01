// Bilder der 3D-Welt laden, gepackt für die Grafikkarte: ein Viertel des Speichers. Gleiche Bedienung wie TextureLoader von three.
// Gepackt wird im Browser (bild.worker.ts), die Dateien bleiben WebP und klein. Kann die Grafikkarte kein BC7 (die meisten Handys) oder klappt es nicht, lädt alles wie gewohnt.
// Nach dem Hochladen behält nur die Grafikkarte die Daten. Braucht sie jemand noch einmal, wird neu geladen (heile)
import { CanvasTexture, CompressedArrayTexture, CompressedTexture, LinearMipmapLinearFilter, RGBA_BPTC_Format, RGBAFormat, TextureSource, TextureLoader, type Texture, type WebGLRenderer } from 'three';
import { packe } from './bc7.ts';
import { fest, hole } from './adresse.ts';
import { flaeche, sicher } from './ersatzbild.ts';
import type { BildAntwort, BildAuftrag, KettenAuftrag, StapelAuftrag } from './bild.worker';
import type { Stufen } from './bc7';

const LEER = new Uint8Array(0);
/** Ein grauer Block oder glattes Relief, bis das Bild wieder da ist */
const block = (farbe: boolean): Stufen => [{ data: packe(Uint8Array.from({ length: 64 }, (_, i) => i % 4 === 3 ? 255 : farbe || i % 4 < 2 ? 128 : 255), 4, 4), width: 4, height: 4 }];
type Rest = { url: string; farbe: boolean; um: boolean; flach: boolean };
let an = false, faeden: Worker[] = [], zahl = 1, dran = 0, nr = 0, offen = 0, uhr: ReturnType<typeof setTimeout> | undefined; const warten = new Map<number, (s: Stufen | undefined) => void>();
/** Einmal nach dem Anlegen des Renderers. Gibt zurück, ob gepackt wird */
export function packenAn(gl: WebGLRenderer, wieViele: number, /** Kern: schwaches Gerät, in der Eile halbe Größe (kleinbild) */ sparsam = false): boolean { klein = sparsam; an = typeof OffscreenCanvas !== 'undefined' && gl.extensions.has('EXT_texture_compression_bptc'); try { if (localStorage.getItem('welt.packen') === '0') an = false; } catch { /* gesperrter Speicher: dann eben gepackt */ } zahl = wieViele; if (an && (import.meta.env?.DEV || pruefAn())) pruefeHochladen(gl); return an; }
/** Die Prüfung der Hochladegrößen läuft in der Werkstatt immer, im fertigen Bau nur mit localStorage welt.pruefe = 1 (für die Schlussprüfung am Bau) */
function pruefAn(): boolean { try { return localStorage.getItem('welt.pruefe') === '1'; } catch { return false; } }
/** Nur in der Werkstatt: Ein gepacktes Bild mit falscher Datenmenge (etwa schon weggelegten Daten) wird gemeldet statt hochgeladen, mit Maßen, damit man es findet */
function pruefeHochladen(gl: WebGLRenderer) { const g = gl.getContext() as unknown as Record<string, unknown>; if (g.__pruef) return; g.__pruef = true; for (const n of ['compressedTexSubImage2D', 'compressedTexSubImage3D']) { const alt = (g[n] as (...a: unknown[]) => void).bind(g), d3 = n.endsWith('3D'); g[n] = (...a: unknown[]) => { const w = a[d3 ? 5 : 4] as number, h = a[d3 ? 6 : 5] as number, t = d3 ? a[7] as number : 1, d = a[d3 ? 9 : 7] as ArrayBufferView | undefined, soll = Math.ceil(w / 4) * Math.ceil(h / 4) * 16 * t; if (d && d.byteLength !== undefined && d.byteLength !== soll) { console.error(`Packbild: Stufe ${a[1]} mit ${w}x${h}${d3 ? 'x' + t : ''} hat ${d.byteLength} statt ${soll} Bytes`); if (!g.__spur) { g.__spur = true; console.error('Packbild: Aufrufweg des ersten Fehlers', new Error().stack); } return; } alt(...a); }; } }
export const packtBilder = () => an;
/** Beim Start und nach einem Sprung zählt jede Sekunde: Dann laden die Bilder ungepackt, und erst wenn die Welt steht, werden sie der Reihe nach gegen gepackte getauscht */
let eile = false, klein = false, nachUhr: ReturnType<typeof setTimeout> | undefined, packtNach = false; const gruppen = new Map<unknown, Packbild[]>();
export function eilig(ja: boolean) { eile = ja && an; clearTimeout(nachUhr); nachUhr = undefined; if (!ja) bald(); }
/** Nachpacken anmelden. Auch für Bilder, die in der Eile angefordert wurden und erst danach ankommen: Der eine Durchgang am Ende der Eile war dann schon vorbei, und sie blieben für immer ungepackt */
function bald() { if (an && !eile && nachUhr === undefined) nachUhr = setTimeout(() => { nachUhr = undefined; void nachpacken(); }, 2500); }
async function nachpacken() { if (packtNach) return; packtNach = true; try { for (const [quelle, l] of gruppen) { if (eile || !an) break; const r = l.find(t => !t.weg)?.userData.rest as Rest | undefined, s = r && await packen(r); gruppen.delete(quelle); if (r && s) for (const t of l) if (!t.weg) t.fuelle(s, r); } } finally { packtNach = false; } if (gruppen.size) bald(); }
const ruhe = () => { for (const f of faeden) f.terminate(); faeden = []; };
/** Beim Verlassen der Welt */
export function packenAus() { an = false; /* andere Ansichten (Figurenauswahl) haben eine eigene Grafikfläche und teilen sich nichts mit der Welt */ eile = false; clearTimeout(nachUhr); nachUhr = undefined; gruppen.clear(); clearTimeout(uhr); ruhe(); for (const f of warten.values()) f(undefined); warten.clear(); offen = 0; }
const packen = (r: Rest | Omit<StapelAuftrag, 'nr'> | Omit<KettenAuftrag, 'nr'>) => new Promise<Stufen | undefined>(ok => {
  clearTimeout(uhr); if (faeden.length < zahl) { const f = new Worker(new URL('./bild.worker.ts', import.meta.url), { type: 'module' }); f.onmessage = (e: MessageEvent<BildAntwort>) => { const w = warten.get(e.data.nr); if (!w) return; warten.delete(e.data.nr); offen--; /* Ruht die Arbeit, endet der Faden und gibt seinen Speicher frei */ if (!offen) uhr = setTimeout(ruhe, 6000); w(e.data.stufen); }; f.onerror = () => { an = false; packenAus(); }; faeden.push(f); }
  const id = ++nr; offen++; warten.set(id, ok); const f = faeden[dran++ % faeden.length]; if ('px' in r) f.postMessage({ nr: id, ...r } satisfies StapelAuftrag, [r.px.buffer as ArrayBuffer]); else if ('kette' in r) f.postMessage({ nr: id, ...r } satisfies KettenAuftrag); else f.postMessage({ nr: id, ...r, url: new URL(fest(r.url), location.href).href } satisfies BildAuftrag);
});

/** Wer sich die Daten eines Bilds teilt (Kopien, vor dem Laden gemachte Kopien, mit gleich() übertragene Bilder). Schlüssel ist die größte Stufe */
const teiler = new WeakMap<object, Set<Packbild>>();
const teile = (m0: object | undefined, t: Packbild) => { if (!m0) return; let l = teiler.get(m0); if (!l) teiler.set(m0, l = new Set()); l.add(t); };
/** Dieselben Angaben, nach denen three entscheidet, ob ein Bild auf der Grafikkarte neu angelegt und noch einmal hochgeladen wird (WebGLTextures: getTextureCacheKey) */
export const schluessel = (t: Texture): string => [t.wrapS, t.wrapT, (t as unknown as { wrapR?: number }).wrapR || 0, t.magFilter, t.minFilter, t.anisotropy, t.internalFormat, t.format, t.type, t.generateMipmaps, (t as unknown as { mipmapsAutoUpdate?: boolean }).mipmapsAutoUpdate, t.premultiplyAlpha, t.flipY, t.unpackAlignment, t.colorSpace].join();
/** Kann ohne eigenes Hochladen an einem fertigen Bild hängen: gleiche Quelle, gleiche Angaben, und die Quelle ist seit dessen Hochladen nicht neu gemeldet. Sonst lädt three für dieses Bild noch einmal hoch (clone() mit needsUpdate = true meldet die geteilte Quelle neu) */
const haengt = (t: Packbild, fertig: Packbild[]) => fertig.some(v => v.source === t.source && v.oben === schluessel(t) && v.quelle === t.source.version);
/** Ein fertiges Bild ist freigegeben und die Daten sind schon weg: three löscht das Bild auf der Grafikkarte mit dem letzten, der es benutzt. Wer daran hing und an keinem fertigen mehr hängen kann, bekommt den Platzhalter und lädt sich beim Zeichnen selbst neu */
function verwaist(m0: Stufen[number]) { const alle = [...(teiler.get(m0) ?? [])].filter(t => !t.weg && (t.mipmaps as unknown as Stufen)[0] === m0), fertig = alle.filter(t => t.oben !== undefined); for (const t of alle) if (t.oben === undefined && !haengt(t, fertig)) t.vertage(); }
/** Nach dem Hochladen die Daten weglegen, aber erst, wenn kein Teilhaber sie noch braucht. Wer nach fünf Versuchen noch nicht hochgeladen hat, bekommt einen Platzhalter und lädt bei Bedarf selbst neu. Früher wurden die Daten 4 s nach dem ersten Hochladen blind weggelegt: Eine Kopie mit anderem Rand oder Filter lud danach leere Daten hoch */
function ablegen(m0: Stufen[number], mal: number) {
  if (!m0.data.length) return; const alle = [...(teiler.get(m0) ?? [])].filter(t => (t.mipmaps as unknown as Stufen)[0] === m0); if (!alle.length) return;
  const stufen = alle[0].mipmaps as unknown as Stufen, fertig = alle.filter(t => !t.weg && t.oben !== undefined);
  /* Braucht die Daten noch: lebt, ist selbst nicht hochgeladen und kann sich auch nicht an ein fertiges Bild derselben Quelle mit denselben Angaben hängen */
  const offen = alle.filter(t => !t.weg && t.oben === undefined && !haengt(t, fertig));
  if (offen.length && mal < 5) { setTimeout(() => ablegen(m0, mal + 1), 4000); return; }
  /* Ohne Angabe, woher das Bild kommt, kann niemand neu laden: dann bleiben die Daten liegen */
  for (const t of [...offen, ...alle.filter(t => t.weg)]) if (!t.vertage()) return;
  for (const m of stufen) m.data = LEER;
}
/** Kern: Auf den Stufen 0 und 1 wartet ein gepacktes Bild, das noch niemand gezeichnet hat (Rückseiten, Bausätze außer Sicht), nur mit seinen kleinen Verkleinerungen im Speicher, in Shibuya zusammen 50 MB weniger. Kommt es doch ins Bild, steht es erst weich da und lädt sich sofort scharf (heile) */
function schrumpfe(s: Stufen) { const m0 = s[0], i = s.findIndex(m => Math.max(m.width, m.height) <= 128 && !(m.width & 3) && !(m.height & 3)); if (i < 1 || !m0.data.length) return; const alle = [...(teiler.get(m0) ?? [])].filter(t => !t.weg && (t.mipmaps as unknown as Stufen)[0] === m0); if (!alle.length || alle.some(t => t.oben !== undefined || !t.userData.rest)) return; const l = s.slice(i).map(m => ({ ...m, data: m.data.slice() })); for (const t of alle) t.vertage(l); }
/** Während eine Kopie entsteht. three meldet beim Kopieren auch die geteilte Quelle als geändert (Texture.copy setzt needsUpdate); dann lädt die nächste Textur dieser Quelle die Daten noch einmal hoch, und die sind nach dem ersten Hochladen weggelegt */
let kopiert = false;
/** Bild, das gepackt sein kann. Kopien (clone) teilen sich die Daten und auf der Grafikkarte dasselbe Bild */
export class Packbild extends CompressedTexture {
  constructor() { super([], 0, 0, RGBA_BPTC_Format as never); this.onUpdate = () => { if (!this.isCompressedTexture) return; if (this.platz) { this.platz = false; void this.heile(); return; } if (this.leer) { if (import.meta.env?.DEV) console.warn('Packbild: leer hochgeladen', (this.userData.rest as Rest | undefined)?.url, 'Bild', this.version, 'Quelle', this.source.version, 'zuletzt', this.quelle); void this.heile(); return; } this.oben = schluessel(this); this.quelle = this.source.version; const m0 = (this.mipmaps as unknown as Stufen)[0]; teile(m0, this); setTimeout(() => ablegen(m0, 0), 4000); }; }
  declare isCompressedTexture: true;
  /** Freigegeben: braucht nicht mehr gepackt zu werden */ weg = false;
  /** Nach dem Freigeben liegt nur ein Platzhalter bereit */ platz = false;
  /** Mit diesen Angaben hochgeladen (schluessel), sonst undefined */ oben: string | undefined = undefined;
  /** Stand der Quelle beim eigenen Hochladen */ quelle: number | undefined = undefined;
  /** Statt der Daten einen Platzhalter bereitlegen; wird das Bild doch gezeichnet, lädt es sich selbst neu. Falsch, wenn das nicht geht */
  vertage(/** Kern: statt des grauen Blocks */ s?: Stufen): boolean { const r = this.userData.rest as Rest | undefined; if (!r) return false; this.source = new TextureSource(null as never) as never; const l = s ?? block(r.farbe); this.mipmaps = l as never; this.image = { width: l[0].width, height: l[0].height } as never; this.platz = true; this.oben = undefined; return true; }
  dispose() { const m0 = (this.mipmaps as unknown as Stufen)[0], war = this.oben !== undefined; this.weg = true; this.oben = undefined; super.dispose(); if (war && m0 && m0.data && !m0.data.length) verwaist(m0); const r = this.userData.rest as Rest | undefined; if (this.isCompressedTexture && this.leer && r) { /* wird es doch wieder gezeichnet, lädt three sonst leere Daten hoch */ this.source = new TextureSource(null as never) as never; this.mipmaps = block(r.farbe) as never; this.image = { width: 4, height: 4 } as never; this.platz = true; } }
  /** Noch nichts geladen: Hochladen bräche ab, deshalb wartet es bis zum Füllen */
  get roh() { return this.isCompressedTexture && !(this.mipmaps as Stufen).length; }
  set needsUpdate(ja: boolean) { if (ja && this.roh) return; /* Eine Kopie meldet nur sich selbst an, nicht die Quelle */ if (ja && kopiert) { (this as unknown as { version: number }).version++; return; } /* Daten schon weggelegt: erst neu laden, so lange zeigt die Grafikkarte das alte Bild */ if (ja && this.isCompressedTexture && this.leer && this.userData.rest) { void this.heile(); return; } super.needsUpdate = ja; }
  /** Kopien, die vor dem Laden entstanden sind: Sie werden mitgefüllt */ folger: Packbild[] = [];
  /** Die Daten sind schon weggelegt */
  get leer() { const m = (this.mipmaps as Stufen)[0]; return !!m && !m.data.length; }
  copy(q: this): this { super.copy(q); this.isCompressedTexture = q.isCompressedTexture; return this; }
  /** Kopie. Sind die Daten schon weggelegt, bekommt sie einen Platzhalter und lädt das Bild selbst noch einmal */
  clone(): this { let t: this; kopiert = true; try { t = super.clone(); } finally { kopiert = false; } /* Kopie eines ungepackten Bilds: Sie gilt wie das Vorbild als bereit, ihr Bild liegt schon auf der Grafikkarte */ if (!t.version && this.version && !this.roh) (t as unknown as { version: number }).version = 1; const r = this.userData.rest as Rest | undefined; if (this.roh) this.folger.push(t); else if (!this.isCompressedTexture) gruppen.get(this.source)?.push(t); else if (!this.leer) teile((this.mipmaps as unknown as Stufen)[0], t); else if (r) { t.source = new TextureSource(null as never) as never; t.mipmaps = block(r.farbe) as never; t.image = { width: 4, height: 4 } as never; void t.heile(); } return t; }
  fuelle(s: Stufen, r: Rest) { /* Der Platz auf der Grafikkarte ist fest: bei anderer Größe erst freigeben */ const alt = this.image as { width: number } | null; if (this.version && alt && alt.width !== s[0].width) this.dispose(); /* Das ungepackte Bild sofort von der Grafikkarte nehmen: three tauscht es erst beim nächsten Zeichnen, und was dann nicht mehr im Bild ist (Bausatz außer Sicht), blieb für immer in voller Größe liegen */ else if (this.version && !this.isCompressedTexture) super.dispose(); const m0 = (this.mipmaps as unknown as Stufen)[0], q = this.source; this.weg = false; this.platz = false; this.isCompressedTexture = true; this.format = RGBA_BPTC_Format as never; this.flipY = false; this.generateMipmaps = false; this.mipmaps = s as never; this.image = { width: s[0].width, height: s[0].height } as never; this.userData.rest = r; this.oben = undefined; teile(s[0], this); /* Wer sich Quelle und die alten, schon weggelegten Daten mit diesem Bild teilt, bekommt die neuen mit: three lädt für das Bild hoch, das zuerst gezeichnet wird */ if (m0 && m0 !== s[0] && m0.data && !m0.data.length) for (const t of teiler.get(m0) ?? []) if (t !== this && !t.weg && t.source === q && (t.mipmaps as unknown as Stufen)[0] === m0) { t.mipmaps = s as never; teile(s[0], t); } this.needsUpdate = true; if (klein) setTimeout(() => schrumpfe(s), 15000); for (const t of this.folger.splice(0)) if (!t.weg) t.fuelle(s, r); }
  /** Auf dem gewohnten Weg geladen */
  offenes(q: Texture) { this.isCompressedTexture = false as unknown as true; this.format = RGBAFormat as never; this.mipmaps = []; this.flipY = true; this.generateMipmaps = this.minFilter === LinearMipmapLinearFilter; this.image = q.image as never; this.needsUpdate = true; const r = q.userData.rest as Rest | undefined; if (r) this.spaeter(r); for (const t of this.folger.splice(0)) if (!t.weg) t.offenes(q); }
  /** Vormerken zum Packen, sobald die Welt steht */
  spaeter(r: Rest) { this.flipY = r.um; this.userData.rest = r; const l = gruppen.get(this.source); if (!l) gruppen.set(this.source, [this]); else if (!l.includes(this)) l.push(this); bald(); }
  async heile() { const r = this.userData.rest as Rest | undefined; if (!r) return; const s = await packen(r); if (s) this.fuelle(s, r); else if (an) console.warn('Bild fehlt', r.url); }
}
/** Überträgt ein geladenes Bild auf eines, das schon verwendet wird */
export function gleich(t: Texture, q: Texture) { if (t instanceof Packbild) { if (q instanceof Packbild && q.isCompressedTexture) t.fuelle(q.mipmaps as unknown as Stufen, q.userData.rest as Rest); else /* hier wird nicht gepackt */ t.offenes(q); } else { t.image = q.image; t.needsUpdate = true; } }

const roh = new TextureLoader();
/** Kern: Maße einer WebP-Datei aus ihrem Kopf */
export function webpMasse(b: Uint8Array): [number, number] | null { const t = (i: number) => String.fromCharCode(...b.subarray(i, i + 4)); if (b.length < 30 || t(0) !== 'RIFF' || t(8) !== 'WEBP') return null; const a = t(12), u = (i: number, n: number) => { let s = 0; for (let k = n; k--;) s = s * 256 + b[i + k]; return s; }; if (a === 'VP8X') return [1 + u(24, 3), 1 + u(27, 3)]; if (a === 'VP8 ') return [u(26, 2) & 16383, u(28, 2) & 16383]; if (a === 'VP8L') { const v = u(21, 4); return [v % 16384 + 1, Math.floor(v / 16384) % 16384 + 1]; } return null; }
/** Kern: Auf den Stufen 0 und 1 kommen große Bilder in der Eile erst in halber Größe: ungepackt so groß wie später gepackt in voller. Sonst lagen beim Start 600 statt 150 MB auf der Grafikkarte, bei Laptops ohne eigene Karte im Arbeitsspeicher. Scharf werden sie beim Nachpacken. undefined: lohnt nicht, wie gewohnt laden */
async function kleinbild(r: Rest): Promise<Texture | undefined> { if (typeof createImageBitmap !== 'function') return; try { const a = await hole(r.url); if (!a.ok) return; const b = await a.blob(), m = webpMasse(new Uint8Array(await b.slice(0, 32).arrayBuffer())); if (!m || Math.min(...m) < 512) return; const t = new Packbild(); t.offenes({ image: await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: r.um ? 'flipY' : 'from-image', resizeWidth: m[0] >> 1, resizeHeight: m[1] >> 1, resizeQuality: 'medium' }), userData: {} } as unknown as Texture); t.spaeter(r); return t; } catch { return; } }
export type BildArt = { /** Farbbild (Vorgabe) oder Zahlen wie Relief und Glanz */ farbe?: boolean; /** Vorgabe true, wie bei three */ flipY?: boolean; flach?: boolean };
export class Bildlader {
  /** Leeres Bild, das später mit `gleich` gefüllt wird */
  leer(): Texture { return new Packbild(); }
  async loadAsync(url: string, { farbe = !/_(n|nk|orm|ork|orm_k|n_k|form|form_k|fn|o)\.webp$/.test(url), flipY = true, flach = false }: BildArt = {}): Promise<Texture> {
    if (an) { const r = { url, farbe, um: flipY, flach }; if (eile) { const k = klein && await kleinbild(r); if (k) return k; const t = new Packbild(); t.offenes(await roh.loadAsync(url)); t.spaeter(r); return t; } const s = await packen(r); if (s) { const t = new Packbild(); t.fuelle(s, r); return t; } }
    const t = await roh.loadAsync(url); t.flipY = flipY; return t;
  }
  /** Wie loadAsync, aber nie mit Fehler: Fehlt das Bild, kommt die andere Größe oder ein einfarbiges (ersatzbild.ts) */
  sicher(url: string, art: BildArt = {}): Promise<Texture> { return sicher(url, u => this.loadAsync(u, art), f => { const t = new CanvasTexture(flaeche(f)); t.flipY = art.flipY ?? true; return t; }); }
  load(url: string, fertig?: (t: Texture) => void): Texture { const t = new Packbild(); void this.loadAsync(url).then(q => { gleich(t, q); q.dispose(); fertig?.(t); }, e => console.warn('Bild fehlt', url, e)); return t; }
}
/** Stapel von Farbbildern (RGBA, alle Ebenen hintereinander) als gepacktes Stapelbild. null: hier wird nicht gepackt, dann gilt px weiter */
/** Nach dem ersten Hochladen die Daten weglegen. Ein zweites Hochladen gäbe leere Daten: Es wird übergangen, die Grafikkarte behält das Bild */
function weglegen(t: Texture, s: Stufen) { t.onUpdate = () => { for (const m of s) m.data = LEER; Object.defineProperty(t, 'needsUpdate', { configurable: true, set(ja: boolean) { if (ja && import.meta.env?.DEV) console.warn('Packbild: erneutes Hochladen ohne Daten übergangen'); } }); }; }
export async function stapelbild(px: Uint8Array, seite: number, ebenen: number): Promise<CompressedArrayTexture | null> { if (!an) return null; const s = await packen({ px: px.slice(), seite, ebenen }); if (!s) return null; const t = new CompressedArrayTexture(s as never, seite, seite, ebenen, RGBA_BPTC_Format as never); t.minFilter = LinearMipmapLinearFilter; t.needsUpdate = true; weglegen(t, s); return t; }
/** Bild, dessen Verkleinerungen schon gerechnet sind (größte zuerst, bis 1 × 1). um: wie flipY bei three. null: hier wird nicht gepackt, dann gelten die eigenen Bilder weiter. Farbraum, Wiederholung und Schärfe setzt der Aufrufer */
export async function kettenbild(kette: { data: Uint8ClampedArray | Uint8Array; width: number; height: number }[], um = true): Promise<CompressedTexture | null> { const a = kette[0]; if (!an || !a || a.width & 3 || a.height & 3) return null; const s = await packen({ kette: kette.map(q => ({ data: q.data, width: q.width, height: q.height })), um }); if (!s) return null; const t = new CompressedTexture(s as never, a.width, a.height, RGBA_BPTC_Format as never); t.minFilter = LinearMipmapLinearFilter; t.needsUpdate = true; weglegen(t, s); return t; }
/** Kern: Fertige Bildpunkte (RGBA) gepackt, samt Verkleinerungen: ein Viertel des Speichers. Farben schon mit der Deckung malgenommen, wenn der Shader das erwartet. null: hier wird nicht gepackt */
export async function blattbild(px: Uint8Array, width: number, height: number): Promise<CompressedTexture | null> { if (!an || width & 3 || height & 3) return null; const s = await packen({ kette: [{ data: px, width, height }], um: false, ganz: true }); if (!s) return null; const t = new CompressedTexture(s as never, width, height, RGBA_BPTC_Format as never); t.minFilter = LinearMipmapLinearFilter; t.needsUpdate = true; weglegen(t, s); return t; }
/** Eigene Kopie eines geteilten Bilds. Sind seine Daten schon weggelegt, wird es neu geladen */
export async function kopie(q: Texture): Promise<Texture> { if (q instanceof Packbild && q.isCompressedTexture && q.leer) { const r = q.userData.rest as Rest, s = await packen(r); if (s) { const t = new Packbild(); t.fuelle(s, r); return t; } } const t = q.clone(); t.needsUpdate = true; return t; }
