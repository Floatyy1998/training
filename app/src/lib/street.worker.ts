// Kacheln in Städten sind mehrere MB groß. Sie werden hier gelesen, damit die Steuerung des Laufbands nicht stockt
import { VectorTile } from '@mapbox/vector-tile';
import { PbfReader } from 'pbf';
import type { Track } from './geo';
import { choose, gather } from './streetpick';
self.onmessage = async (e: MessageEvent<{ track: Track; token: string }>) => {
  try {
    const { track, token } = e.data;
    const found = await gather(track, async (x, y) => {
      for (let n = 0; ; n++) try {
        const r = await fetch(`https://tiles.mapillary.com/maps/vtp/mly1_public/2/14/${x}/${y}?access_token=${encodeURIComponent(token)}`);
        if (r.status === 404 || r.status === 204) return null;
        if (!r.ok) throw new Error('Mapillary ' + r.status);
        const b = await r.arrayBuffer(); return b.byteLength ? new VectorTile(new PbfReader(b)) : null;
      } catch (err) { if (n > 1) throw err; await new Promise(z => setTimeout(z, 1500)); }
    });
    self.postMessage({ shots: choose(found, track.d[track.d.length - 1]).map(p => ({ id: p.id, d: Math.round(p.d) })) });
  } catch (err) { self.postMessage({ error: String(err) }); }
};
