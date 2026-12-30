// Speicher freigeben, sobald etwas auf der Grafikkarte liegt. three behält sonst jedes Netz und jedes Bild ein zweites Mal in der Seite.
// Nur für das, was sich nach dem Hochladen nicht mehr ändert und das niemand mehr liest. Geht die Grafikkarte verloren (webglcontextlost), ist auch die Kopie weg: World.tsx baut die Welt dann neu auf.
// Wer nach dem Hochladen noch liest und deshalb NICHT hier durchgeht: Boden (pos und norm: Höhe unter den Füßen, scharfe Luftbilder), Wegband und Rand der Strecke (wird beim Laden von Kacheln umgeschrieben), Pflanzen, Gras, Figuren und Tiere
// (schreiben jedes Bild), Wahrzeichen (werden auf neues Gelände nachgesetzt), Teile der Bausätze (jede neue Zelle liest ihre Maße)
import type { BufferAttribute, BufferGeometry, DataArrayTexture, DataTexture, InterleavedBuffer, InterleavedBufferAttribute, Object3D, Mesh, Texture } from 'three';

type Feld = { array: ArrayLike<number> & { constructor: Function }; onUploadCallback: () => void };
const leeren = function (this: Feld) { this.array = new (this.array.constructor as new (n: number) => Feld['array'])(0); };
/** Kern: Ein großes leeres Feld bringt den Browser dazu, Abfall zu räumen. Es wird sofort wieder abgegeben (transfer): Sonst zählten bis zu zwei davon, 320 MB je Faden, bis zum übernächsten Räumen als belegt, auch wenn niemand hineinschreibt */
export const leeresFeld = () => { const b = new ArrayBuffer(1.6e8) as ArrayBuffer & { transfer?: (n: number) => ArrayBuffer }; if (b.transfer) b.transfer(0); };
/** Diese Felder behält nach dem Hochladen nur die Grafikkarte */
export const nurKarte = (...l: (BufferAttribute | InterleavedBuffer | null | undefined)[]) => { for (const a of l) if (a) (a as unknown as Feld).onUploadCallback = leeren; };
/** Alle Felder einer Form. Die umschließende Kugel wird vorher gerechnet, später geht das nicht mehr */
export function formFrei(g: BufferGeometry) { if (!g.boundingSphere) g.computeBoundingSphere(); nurKarte(g.index, ...Object.values(g.attributes).map(a => (a as InterleavedBufferAttribute).isInterleavedBufferAttribute ? (a as InterleavedBufferAttribute).data : a as BufferAttribute)); }
/** Alle Formen unter `o` */
export const netzeFrei = (o: Object3D) => o.traverse(q => { const g = (q as Mesh).geometry; if (g) formFrei(g); });
/** Ein ImageBitmap nach dem Hochladen schließen. Das Bild darf danach nur noch als Ganzes ersetzt werden */
export function bildFrei<T extends Texture>(t: T): T { t.onUpdate = () => { const b = t.image as ImageBitmap | null; if (typeof ImageBitmap !== 'undefined' && b instanceof ImageBitmap) b.close(); }; return t; }
/** Bild aus Zahlen (DataTexture, DataArrayTexture): die Zahlen nach dem Hochladen weglegen, die Maße bleiben */
export function zahlenFrei<T extends DataTexture | DataArrayTexture>(t: T): T { t.onUpdate = () => { const { width, height, depth } = t.image as { width: number; height: number; depth?: number }; (t as Texture).image = { data: null, width, height, depth }; }; return t; }
