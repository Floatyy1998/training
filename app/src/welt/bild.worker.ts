// Lädt ein Bild, entpackt es und packt es neu als BC7 für die Grafikkarte (bc7.ts). Eigener Faden, damit beim Laden nichts ruckelt
import { packe, packeAlles, packeStufe, type Stufen } from './bc7';

export type BildAuftrag = { nr: number; url: string; /** Farbbild, sonst Zahlen (Relief, Glanz) */ farbe: boolean; /** Zeilen umdrehen, wie three es bei normalen Bildern tut */ um: boolean; /** Ohne Verkleinerungen */ flach: boolean };
/** Stapel gleich großer Farbbilder, hintereinander in `px` */
export type StapelAuftrag = { nr: number; px: Uint8Array; seite: number; ebenen: number };
/** Fertig gerechnete Verkleinerungen eines Bilds, die größte zuerst. um: Zeilen umdrehen */
export type KettenAuftrag = { nr: number; kette: { data: Uint8ClampedArray | Uint8Array; width: number; height: number }[]; um: boolean; /** Kern: Nur das große Bild liegt bei, die Verkleinerungen entstehen hier (einfaches Mittel je Kanal, wie es die Grafikkarte rechnet) */ ganz?: boolean };
export type BildAntwort = { nr: number; stufen?: Stufen };
let c: OffscreenCanvasRenderingContext2D | null = null;
/** Bildpunkte mit Deckkraft unverändert auslesen, genau wie three sie ungepackt hochlädt. Eine Zeichenfläche rechnet die Farbe in die Deckkraft ein: Wo sie klein ist, geht die Farbe verloren (dunkle Säume an Haar und Laub, Stufen im Lack der Möbel) */
function genau(b: ImageBitmap, w: number, h: number): Uint8Array | null {
  const g = new OffscreenCanvas(1, 1).getContext('webgl2'); if (!g) return null;
  try { if (Math.max(w, h) > g.getParameter(g.MAX_TEXTURE_SIZE)) return null; g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, g.RGBA, g.UNSIGNED_BYTE, b); g.bindFramebuffer(g.FRAMEBUFFER, g.createFramebuffer()); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, g.getParameter(g.TEXTURE_BINDING_2D), 0); if (g.checkFramebufferStatus(g.FRAMEBUFFER) !== g.FRAMEBUFFER_COMPLETE) return null; const d = new Uint8Array(w * h * 4); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, d); return g.getError() || g.isContextLost() ? null : d; }
  finally { g.getExtension('WEBGL_lose_context')?.loseContext(); }
}
const mach = async ({ url, farbe, um, flach }: BildAuftrag): Promise<Stufen> => {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  const b = await createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: um ? 'flipY' : 'from-image' }), w = b.width, h = b.height;
  /* Die größte Stufe muss in ganze Blöcke aufgehen, Zweierpotenzen braucht es nicht */ if (w & 3 || h & 3) { b.close(); throw new Error('Maße'); }
  c ??= new OffscreenCanvas(4, 4).getContext('2d', { willReadFrequently: true })!; c.canvas.width = w; c.canvas.height = h; c.drawImage(b, 0, 0); let d: Uint8Array | Uint8ClampedArray = c.getImageData(0, 0, w, h, { colorSpace: 'srgb' }).data; c.canvas.width = c.canvas.height = 4; for (let i = 3; i < d.length; i += 4) if (d[i] < 255) { d = genau(b, w, h) ?? d; break; } b.close();
  return flach ? [{ data: packe(d, w, h), width: w, height: h }] : packeAlles(d, w, h, farbe);
};
/** Je Verkleinerung liegen alle Ebenen hintereinander, so will es die Grafikkarte */
const stapel = ({ px, seite, ebenen }: StapelAuftrag): Stufen => { const n = seite * seite * 4, l = Array.from({ length: ebenen }, (_, i) => packeAlles(px.subarray(i * n, i * n + n), seite, seite, true)); return l[0].map((q, k) => { const data = new Uint8Array(q.data.length * ebenen); l.forEach((e, i) => data.set(e[k].data, i * q.data.length)); return { data, width: q.width, height: q.height }; }); };
const gedreht = (d: Uint8ClampedArray | Uint8Array, w: number, h: number) => { const o = new Uint8Array(d.length), z = w * 4; for (let y = 0; y < h; y++) o.set(d.subarray((h - 1 - y) * z, (h - y) * z), y * z); return o; };
let kette = Promise.resolve();
self.onmessage = (e: MessageEvent<BildAuftrag | StapelAuftrag | KettenAuftrag>) => { const a = e.data; kette = kette.then(async () => { try { const stufen = 'px' in a ? stapel(a) : 'kette' in a ? a.ganz ? packeAlles(a.kette[0].data, a.kette[0].width, a.kette[0].height, false) : a.kette.map(q => packeStufe(a.um ? gedreht(q.data, q.width, q.height) : q.data, q.width, q.height)) : await mach(a); self.postMessage({ nr: a.nr, stufen } satisfies BildAntwort, { transfer: stufen.map(q => q.data.buffer as ArrayBuffer) }); } catch { self.postMessage({ nr: a.nr } satisfies BildAntwort); } }); };
