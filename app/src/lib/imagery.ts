// Luftbilder: amtliche, offen nutzbare Dienste je Region. Wo keiner abdeckt, liegt ein Satellitenbild darunter
import { at, length, type Track } from './geo.ts';
export type Box = [number, number, number, number]; // West, Süd, Ost, Nord
export type Region = { id: string; box: Box; max: number; credit: string; url: (z: number, x: number, y: number) => string };
const M = 20037508.342789244;
export const wmts = (base: string, layer: string, set: string, style = 'default', format = 'image/jpeg') => (z: number, x: number, y: number) => `${base}?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=${layer}&STYLE=${style}&FORMAT=${format}&TILEMATRIXSET=${set}&TILEMATRIX=${z}&TILEROW=${y}&TILECOL=${x}`;
export const wms = (base: string, layer: string, px = 256) => (z: number, x: number, y: number) => { const s = 2 * M / 2 ** z; return `${base}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&SRS=EPSG:3857&WIDTH=${px}&HEIGHT=${px}&FORMAT=image/jpeg&LAYERS=${layer}&BBOX=${x * s - M},${M - (y + 1) * s},${(x + 1) * s - M},${M - y * s}`; };
export const REGIONS: Region[] = [
  { id: 'fr', box: [-5.2, 41.3, 9.6, 51.1], max: 19, credit: '© IGN France', url: wmts('https://data.geopf.fr/wmts', 'ORTHOIMAGERY.ORTHOPHOTOS', 'PM', 'normal') },
  { id: 'at', box: [9.5, 46.35, 17.2, 49.05], max: 19, credit: '© basemap.at', url: (z, x, y) => `https://mapsneu.wien.gv.at/basemap/bmaporthofoto30cm/normal/google3857/${z}/${y}/${x}.jpeg` },
  { id: 'ch', box: [5.9, 45.8, 10.5, 47.85], max: 19, credit: '© swisstopo', url: (z, x, y) => `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissimage/default/current/3857/${z}/${x}/${y}.jpeg` },
  { id: 'es', box: [-9.4, 35.9, 4.4, 43.9], max: 19, credit: '© IGN España, PNOA', url: wmts('https://www.ign.es/wmts/pnoa-ma', 'OI.OrthoimageCoverage', 'GoogleMapsCompatible') },
  { id: 'us', box: [-160.3, 18.8, -66.9, 49.4], max: 16, credit: 'USGS', url: (z, x, y) => `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/${z}/${y}/${x}` },
  { id: 'bz', box: [10.38, 46.2, 12.5, 47.1], max: 19, credit: '© Provinz Bozen', url: wms('https://geoservices.buergernetz.bz.it/mapproxy/ows', 'p_bz-Orthoimagery:Aerial-2020-RGB') },
  { id: 'by', box: [8.95, 47.25, 13.85, 50.57], max: 19, credit: '© Bayerische Vermessungsverwaltung', url: wms('https://geoservices.bayern.de/od/wms/dop/v1/dop40', 'by_dop40c') },
  { id: 'bw', box: [7.5, 47.5, 10.5, 49.8], max: 19, credit: '© LGL Baden-Württemberg', url: wms('https://owsproxy.lgl-bw.de/owsproxy/ows/WMS_LGL-BW_ATKIS_DOP_20_C', 'IMAGES_DOP_20_RGB') },
  // Hessen zeigt grobe Maßstäbe nicht, doppelt so viele Bildpunkte helfen eine Stufe weiter
  { id: 'he', box: [7.75, 49.38, 10.25, 51.67], max: 19, credit: '© HVBG Hessen', url: wms('https://www.gds-srv.hessen.de/cgi-bin/lika-services/ogc-free-images.ows', 'he_dop20_rgb', 512) },
  { id: 'nw', box: [5.85, 50.3, 9.5, 52.55], max: 19, credit: '© Geobasis NRW', url: wms('https://www.wms.nrw.de/geobasis/wms_nw_dop', 'nw_dop_rgb') },
  { id: 'rp', box: [6.1, 48.95, 8.52, 50.95], max: 19, credit: '© GeoBasis-DE / LVermGeoRP', url: wms('https://geo4.service24.rlp.de/wms/rp_dop20.fcgi', 'rp_dop20') },
  { id: 'st', box: [10.55, 50.93, 13.2, 53.05], max: 19, credit: '© GeoBasis-DE / LVermGeo ST', url: wms('https://www.geodatenportal.sachsen-anhalt.de/wss/service/ST_LVermGeo_DOP_WMS_OpenData/guest', 'lsa_lvermgeo_dop20_2') },
  { id: 'be', box: [13.08, 52.33, 13.77, 52.68], max: 19, credit: '© Geoportal Berlin', url: wms('https://gdi.berlin.de/services/wms/truedop_2024', 'truedop_2024') },
  { id: 'sn', box: [11.85, 50.15, 15.05, 51.7], max: 19, credit: '© GeoSN', url: wms('https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest', 'sn_dop_020') },
  { id: 'ni', box: [6.6, 51.28, 11.6, 53.95], max: 19, credit: '© LGLN', url: wms('https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms', 'ni_dop20') },
  { id: 'hh', box: [9.7, 53.38, 10.34, 53.75], max: 19, credit: '© LGV Hamburg', url: wms('https://geodienste.hamburg.de/wms_dop_zeitreihe_belaubt', 'dop_zeitreihe_belaubt') },
  { id: 'nl', box: [3.3, 50.74, 7.23, 53.6], max: 19, credit: '© Beeldmateriaal.nl, PDOK', url: (z, x, y) => `https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_orthoHR/EPSG:3857/${z}/${x}/${y}.jpeg` },
  { id: 'cz', box: [12.09, 48.55, 18.86, 51.06], max: 19, credit: '© ČÚZK', url: (z, x, y) => `https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer/tile/${z}/${y}/${x}` },
  { id: 'jp', box: [128.5, 30.9, 146, 45.6], max: 18, credit: '© GSI Japan', url: (z, x, y) => `https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/${z}/${x}/${y}.jpg` },
  { id: 'tw', box: [119.95, 21.85, 122.05, 25.35], max: 19, credit: '© NLSC Taiwan', url: (z, x, y) => `https://wmts.nlsc.gov.tw/wmts/PHOTO2/default/GoogleMapsCompatible/${z}/${y}/${x}` },
  { id: 'hk', box: [113.83, 22.15, 114.44, 22.56], max: 19, credit: '© Lands Department, Hongkong', url: (z, x, y) => `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/imagery/WGS84/${z}/${x}/${y}.png` },
  { id: 'au', box: [140.9, -37.6, 153.7, -28.1], max: 19, credit: '© Spatial Services NSW', url: (z, x, y) => `https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/tile/${z}/${y}/${x}` },
  { id: 'vl', box: [2.5, 50.68, 5.95, 51.52], max: 18, credit: '© Digitaal Vlaanderen', url: wmts('https://geo.api.vlaanderen.be/OMWRGBMRVL/wmts', 'omwrgbmrvl', 'GoogleMapsVL', '', 'image/png') },
];
// 2017 ist schärfer, hat aber außerhalb Europas weiße Lücken. Dort hilft 2016
const EUROPE: Box = [-24, 34.5, 32, 71];
export const satellite = (z: number, x: number, y: number) => { const n = 2 ** z, lon = (x + .5) / n * 360 - 180, lat = Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / n))) * 180 / Math.PI; return `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless${z > 6 && inside(EUROPE, lat, lon) ? '-2017' : ''}_3857/default/g/${z}/${y}/${x}.jpg`; };
export const SATELLITE = { tiles: ['luft://sat/{z}/{x}/{y}'], max: 14, credit: 'EOxCloudless <a href="https://cloudless.eox.at" target="_blank" rel="noreferrer">https://cloudless.eox.at</a> by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 &amp; 2017), <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>' };

/** Ein Bildpunkt, ganz durchsichtig */
export const CLEAR = Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGNgAAIAAAUAAXpeqz8AAAAASUVORK5CYII='), c => c.charCodeAt(0));
/** Kachel holen. Weiße Fläche hinter der Landesgrenze wird durchsichtig */
export async function tile(r: Region, z: number, x: number, y: number, signal?: AbortSignal): Promise<{ data: ArrayBuffer; empty: boolean }> {
  const none = { data: CLEAR.slice().buffer, empty: true };
  const res = await fetch(r.url(z, x, y), { signal });
  if (!res.ok || !/image/.test(res.headers.get('content-type') ?? '')) return none;
  const data = await res.arrayBuffer(), img = await createImageBitmap(new Blob([data]));
  const white = (d: Uint8ClampedArray, i: number) => d[i] > 249 && d[i + 1] > 249 && d[i + 2] > 249;
  const small = new OffscreenCanvas(16, 16).getContext('2d', { willReadFrequently: true })!; small.drawImage(img, 0, 0, 16, 16);
  const s = small.getImageData(0, 0, 16, 16).data; let n = 0; for (let i = 0; i < s.length; i += 4) if (white(s, i)) n++;
  if (n < 3) return { data, empty: false };
  if (n > 250) return none;
  const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(img, 0, 0);
  const p = g.getImageData(0, 0, c.width, c.height); for (let i = 0; i < p.data.length; i += 4) if (white(p.data, i)) p.data[i + 3] = 0;
  g.putImageData(p, 0, 0); return { data: await (await c.convertToBlob({ type: 'image/png' })).arrayBuffer(), empty: false };
}
export const tileAt = (lat: number, lon: number, z: number) => { const n = 2 ** z; return [Math.floor((lon + 180) / 360 * n), Math.floor((1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * n)]; };
export const inside = (b: Box, lat: number, lon: number) => lon >= b[0] && lon <= b[2] && lat >= b[1] && lat <= b[3];
/** Welche Dienste zeigen diese Strecke wirklich? sharp: der Großteil hat scharfe Bilder */
export async function pick(t: Track): Promise<{ regions: Region[]; sharp: boolean }> {
  const spots = [.02, .25, .5, .75, .98].map(f => at(t, length(t) * f)), hit = spots.map(() => false);
  const ok = await Promise.all(REGIONS.map(async r => (await Promise.all(spots.map(async (p, i) => {
    if (!inside(r.box, p.lat, p.lon)) return false;
    const [x, y] = tileAt(p.lat, p.lon, 15); const got = await tile(r, 15, x, y, AbortSignal.timeout(8000)).then(v => !v.empty, () => false); if (got) hit[i] = true; return got;
  }))).some(Boolean)));
  return { regions: REGIONS.filter((_, i) => ok[i]), sharp: hit.filter(Boolean).length >= 3 };
}
