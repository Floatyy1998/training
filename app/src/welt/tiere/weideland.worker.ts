// Lädt die Karte für die Weidetiere und liest daraus, wo sie stehen dürfen (weideland.ts). Eigener Faden, damit das Bild nicht stockt. Die Kacheln hat die Welt meist schon geholt, sie kommen dann aus dem Speicher des Browsers
import { VectorTile } from '@mapbox/vector-tile';
import { PbfReader } from 'pbf';
import { landkarte, type Land } from './weideland';
let quelle: Promise<string> | null = null;
const vorlage = () => quelle ??= fetch('https://tiles.openfreemap.org/planet').then(r => { if (!r.ok) throw new Error('Karte ' + r.status); return r.json(); }).then(j => j.tiles[0] as string).catch(e => { quelle = null; throw e; });
self.onmessage = async (e: MessageEvent<string>) => {
  const k = e.data; let land: Land | null = null;
  try { const [z, x, y] = k.split('/'), r = await fetch((await vorlage()).replace('{z}', z).replace('{x}', x).replace('{y}', y)); if (r.ok) { const b = await r.arrayBuffer(); if (b.byteLength) land = landkarte(new VectorTile(new PbfReader(b))); } } catch { /* Netz weg: null, der Aufrufer fragt später noch einmal */ }
  self.postMessage({ k, land }, { transfer: land ? [land.haus.buffer, land.bau.buffer, land.art.buffer, land.punkte.buffer, land.ab.buffer] : [] });
};
