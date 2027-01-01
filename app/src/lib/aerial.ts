// Scharfe Luftbilder für die 3D-Welt: welche offenen Dienste es wo gibt, in welcher Reihenfolge sie versucht werden
// und wie daraus scharfe Bodenstücke entlang der Strecke werden. Braucht kein DOM und läuft so auch im Worker.
// Geprüft am 27.12.2026 mit echten Kachel-Anfragen (Status, CORS, Bildinhalt, Zeit), Prüfskript: scripts/checks/luftbild-check.mjs
import { inside, REGIONS, wms, type Box, type Region } from './imagery.ts';
import type { Tier } from '../welt/worldtier.ts';

/** Ein Dienst. res: Meter je Bildpunkt am Boden, slow: rechnet jedes Bild frisch, doubt: Nutzung nicht sicher erlaubt, bleibt deshalb aus */
export type Source = Region & { land: string; res: number; lic: string; link: string; slow?: boolean; doubt?: string };
export const TESTED = '2026-12-27';

const M = 20037508.342789244, R0 = 156543.03392804097, RAD = Math.PI / 180;
const edges = (z: number, x: number, y: number) => { const s = 2 * M / 2 ** z; return `${x * s - M},${M - (y + 1) * s},${(x + 1) * s - M},${M - y * s}`; };
const arc = (base: string, op = 'exportImage') => (z: number, x: number, y: number) => `${base}/${op}?f=image&format=jpg&bboxSR=3857&imageSR=3857&size=256,256&bbox=${edges(z, x, y)}`;
const wms13 = (base: string, layer: string, style = '') => (z: number, x: number, y: number) => `${base}?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&STYLES=${style}&CRS=EPSG:3857&WIDTH=256&HEIGHT=256&FORMAT=image/jpeg&LAYERS=${layer}&BBOX=${edges(z, x, y)}`;
const CC = 'https://creativecommons.org/licenses/by/4.0/', DL = 'https://www.govdata.de/dl-de/by-2-0', DL0 = 'https://www.govdata.de/dl-de/zero-2-0';

// Angaben zu den Diensten, die die 2D-Karte schon nutzt: Land, Meter je Bildpunkt, Lizenz, Lizenztext
const KNOWN: Record<string, [string, number, string, string]> = {
  fr: ['Frankreich', .2, 'Licence Ouverte 2.0', 'https://www.etalab.gouv.fr/licence-ouverte-open-licence/'], at: ['Österreich', .3, 'CC BY 4.0', CC],
  ch: ['Schweiz', .1, 'Open Government Data swisstopo', 'https://www.swisstopo.admin.ch/de/nutzungsbedingungen-kostenlose-geodaten-und-geodienste'], es: ['Spanien', .25, 'CC BY 4.0', CC],
  us: ['USA', 1.2, 'gemeinfrei (USGS)', 'https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits'], bz: ['Italien, Südtirol', .2, 'CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'],
  by: ['Deutschland, Bayern', .4, 'CC BY 4.0', CC], bw: ['Deutschland, Baden-Württemberg', .2, 'dl-de/by-2-0', DL], he: ['Deutschland, Hessen', .2, 'dl-de/zero-2-0', DL0], nw: ['Deutschland, Nordrhein-Westfalen', .1, 'dl-de/zero-2-0', DL0],
  rp: ['Deutschland, Rheinland-Pfalz', .2, 'dl-de/by-2-0', DL], st: ['Deutschland, Sachsen-Anhalt', .2, 'dl-de/by-2-0', DL], be: ['Deutschland, Berlin', .1, 'dl-de/zero-2-0', DL0], sn: ['Deutschland, Sachsen', .2, 'dl-de/by-2-0', DL],
  ni: ['Deutschland, Niedersachsen', .2, 'CC BY 4.0', CC], hh: ['Deutschland, Hamburg', .2, 'dl-de/by-2-0', DL], nl: ['Niederlande', .08, 'CC BY 4.0', CC], cz: ['Tschechien', .2, 'CC BY 4.0', CC],
  jp: ['Japan', .6, 'Nutzungsbedingungen GSI (wie CC BY 4.0)', 'https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html'], tw: ['Taiwan', .25, 'Open Government Data License Taiwan 1.0', 'https://data.gov.tw/license'],
  hk: ['Hongkong', .25, 'Nutzungsbedingungen data.gov.hk', 'https://data.gov.hk/en/terms-and-conditions'], au: ['Australien, New South Wales', .3, 'CC BY 4.0', CC], vl: ['Belgien, Flandern', .15, 'Modellicentie Gratis Hergebruik', 'https://www.vlaanderen.be/digitaal-vlaanderen/onze-oplossingen/open-data/voorwaarden-voor-het-hergebruik-van-overheidsinformatie/modellicentie-gratis-hergebruik'],
};
/** Weitere Dienste nur für die Welt, alle ohne Schlüssel und mit CORS. Gleiche Form wie REGIONS, damit die 2D-Karte sie später übernehmen kann */
export const EXTRA: Source[] = [
  { id: 'th', box: [9.87, 50.2, 12.66, 51.65], max: 19, credit: '© GDI-Th', url: wms('https://www.geoproxy.geoportal-th.de/geoproxy/services/DOP', 'th_dop'), land: 'Deutschland, Thüringen', res: .2, lic: 'CC BY 4.0', link: CC },
  { id: 'bb', box: [11.26, 51.35, 14.77, 53.56], max: 19, credit: '© GeoBasis-DE/LGB, dl-de/by-2-0', url: wms('https://isk.geobasis-bb.de/mapproxy/dop20c/service/wms', 'bebb_dop20c'), land: 'Deutschland, Brandenburg', res: .2, lic: 'dl-de/by-2-0', link: DL },
  { id: 'sh', box: [7.86, 53.35, 11.32, 55.06], max: 19, credit: '© GeoBasis-DE/LVermGeo SH/CC BY 4.0', url: wms('https://dienste.gdi-sh.de/WMS_SH_DOP20col_OpenGBD', 'sh_dop20_rgb'), land: 'Deutschland, Schleswig-Holstein', res: .2, lic: 'CC BY 4.0', link: CC },
  { id: 'mv', box: [10.59, 53.1, 14.42, 54.69], max: 19, credit: '© GeoBasis-DE/M-V', url: wms('https://www.geodaten-mv.de/dienste/adv_dop', 'mv_dop'), land: 'Deutschland, Mecklenburg-Vorpommern', res: .2, lic: 'CC BY 4.0', link: CC },
  { id: 'sl', box: [6.35, 49.11, 7.41, 49.64], max: 19, credit: '© GeoBasis DE/LVGL-SL', url: wms('https://geoportal.saarland.de/freewms/dop', 'sl_dop'), land: 'Deutschland, Saarland', res: .2, lic: 'dl-de/by-2-0', link: DL },
  { id: 'hb', box: [8.47, 53.01, 8.99, 53.61], max: 19, credit: '© Landesamt GeoInformation Bremen', url: wms('https://geodienste.bremen.de/wms_dop20_2023', 'DOP20_2023_HB,DOP20_2023_BHV'), land: 'Deutschland, Bremen', res: .2, lic: 'CC BY 4.0', link: CC },
  { id: 'wal', box: [2.84, 49.49, 6.41, 50.82], max: 19, credit: '© Service public de Wallonie', url: wms('https://geoservices.wallonie.be/arcgis/services/IMAGERIE/ORTHO_LAST/MapServer/WMSServer', '0'), land: 'Belgien, Wallonien', res: .25, lic: 'CC BY 4.0', link: CC },
  { id: 'ee', box: [21.76, 57.5, 28.21, 59.69], max: 18, credit: '© Maa- ja Ruumiamet', url: (z, x, y) => `https://tiles.maaamet.ee/tm/tms/1.0.0/foto@GMC/${z}/${x}/${2 ** z - 1 - y}.jpg`, land: 'Estland', res: .25, lic: 'Lizenz für offene Geodaten des Landesamts', link: 'https://geoportaal.maaamet.ee/eng/Spatial-Data/Open-Data-Licence-p477.html' },
  { id: 'pl', box: [14.12, 49, 24.15, 54.84], max: 19, credit: '© GUGiK', url: wms('https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/StandardResolution', 'Raster'), land: 'Polen', res: .25, lic: 'frei nutzbar (Geodäsiegesetz Art. 40a)', link: 'https://www.geoportal.gov.pl/pl/dane/ortofotomapa-orto/' },
  { id: 'pt', box: [-9.52, 36.95, -6.18, 42.16], max: 19, credit: '© Direção-Geral do Território', url: wms('https://cartografia.dgterritorio.gov.pt/wms/ortos2025', 'Ortos2025-RGB'), land: 'Portugal', res: .25, lic: 'CC BY 4.0', link: CC },
  { id: 'pt18', box: [-9.52, 36.95, -6.18, 42.16], max: 19, credit: '© Direção-Geral do Território', url: wms('https://cartografia.dgterritorio.gov.pt/wms/ortos2018', 'Ortos2018-RGB'), land: 'Portugal (Flug 2018)', res: .26, lic: 'CC BY 4.0', link: CC },
  { id: 'er', box: [9.19, 43.73, 12.76, 45.14], max: 19, credit: '© Regione Emilia-Romagna, AGEA 2020', url: wms('https://servizigis.regione.emilia-romagna.it/wms/agea2020_rgb', 'Agea2020_RGB'), land: 'Italien, Emilia-Romagna', res: .2, lic: 'CC BY 4.0', link: CC },
  { id: 'gbg', box: [11.62, 57.53, 12.2, 57.87], max: 19, credit: '© Göteborgs Stad', url: wms13('https://opengeodata.goteborg.se/services/ortofoto/wms/v1', 'orto', 'raster'), land: 'Schweden, Göteborg', res: .1, lic: 'CC0 1.0', link: 'https://creativecommons.org/publicdomain/zero/1.0/' },
  { id: 'sf', box: [-122.52, 37.7, -122.35, 37.84], max: 19, credit: '© City and County of San Francisco', url: (z, x, y) => `https://tile.sf.gov/api/tiles/p2025_rgb8cm/${z}/${x}/${y}`, land: 'USA, San Francisco', res: .08, lic: 'Public Domain Dedication and License', link: 'https://opendatacommons.org/licenses/pddl/1-0/' },
  { id: 'ny', box: [-79.77, 40.48, -71.85, 45.02], max: 19, credit: '© NYS ITS Geospatial Services', url: wms('https://orthos.its.ny.gov/arcgis/services/wms/Latest/MapServer/WmsServer', '0,1,2,3'), land: 'USA, Staat New York', res: .3, lic: 'gemeinfrei (NYS GIS)', link: 'https://gis.ny.gov/orthoimagery', slow: true },
  { id: 'naip', box: [-124.8, 24.4, -66.9, 49.4], max: 18, credit: 'USDA NAIP', url: arc('https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP_plus/ImageServer'), land: 'USA', res: .6, lic: 'gemeinfrei (USDA)', link: 'https://naip-usdaonline.hub.arcgis.com/', slow: true },
  { id: 'naiphi', box: [-160.3, 18.8, -154.7, 22.3], max: 18, credit: 'USDA NAIP', url: arc('https://imagery.geoplatform.gov/iipp/rest/services/NAIP/NAIP2021_Hawaii/ImageServer'), land: 'USA, Hawaii', res: .6, lic: 'gemeinfrei (USDA)', link: 'https://naip-usdaonline.hub.arcgis.com/', slow: true },
  { id: 'tor', box: [-79.64, 43.58, -79.11, 43.86], max: 19, credit: '© City of Toronto', url: (z, x, y) => `https://gis.toronto.ca/arcgis/rest/services/basemap/cot_ortho/MapServer/tile/${z}/${y}/${x}`, land: 'Kanada, Toronto', res: .1, lic: 'Open Government Licence – Toronto', link: 'https://open.toronto.ca/open-data-licence/' },
  { id: 'uy', box: [-58.5, -35, -53.07, -30.08], max: 19, credit: '© IDE Uruguay', url: wms('https://mapas.ide.uy/geoserver-raster/ortofotos/ows', 'ORTOFOTOS_2019'), land: 'Uruguay', res: .32, lic: 'Licencia de Datos Abiertos – Uruguay', link: 'https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/sites/agencia-gobierno-electronico-sociedad-informacion-conocimiento/files/documentos/publicaciones/licencia_de_datos_abiertos_0.pdf', slow: true },
  { id: 'rio', box: [-43.8, -23.09, -43.09, -22.74], max: 19, credit: '© Prefeitura do Rio de Janeiro, IPP', url: wms('https://pgeo3.rio.rj.gov.br/arcgis/services/Imagens/Mosaico_2024/ImageServer/WMSServer', 'Mosaico_2024'), land: 'Brasilien, Rio de Janeiro', res: .15, lic: 'CC BY 4.0', link: CC, slow: true },
  { id: 'qld', box: [137.9, -29.2, 153.6, -9.9], max: 19, credit: '© State of Queensland', url: (z, x, y) => `https://spatial-img.information.qld.gov.au/arcgis/rest/services/Basemaps/LatestStateProgram_AllUsers/ImageServer/tile/${z}/${y}/${x}`, land: 'Australien, Queensland', res: .3, lic: 'CC BY 4.0', link: CC },
  { id: 'ecan', box: [169.8, -44.95, 174.1, -41.9], max: 19, credit: '© Environment Canterbury', url: arc('https://gisbasemap.ecan.govt.nz/arcgis/rest/services/Imagery/MapServer', 'export'), land: 'Neuseeland, Canterbury', res: .3, lic: 'CC BY 4.0', link: CC, slow: true },
];
/** Technisch erreichbar, aber die Erlaubnis ist nicht gesichert. Nur mit { unsure: true } dabei, sonst nie */
export const UNSURE: Source[] = [
  { id: 'tos', box: [9.68, 42.23, 12.38, 44.48], max: 19, credit: '© Regione Toscana', url: (z, x, y) => `https://www502.regione.toscana.it/ows_ofc/com.rt.wms.RTmap/wms?map=owsofc&SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&STYLES=&SRS=EPSG:3857&WIDTH=256&HEIGHT=256&FORMAT=image/jpeg&LAYERS=rt_ofc.5k19.32bit&BBOX=${edges(z, x, y)}`, land: 'Italien, Toskana', res: .2, lic: 'unklar', link: 'https://www.regione.toscana.it/-/ortofoto_wms', doubt: 'Seite der Region nennt eine Lizenz ohne Bearbeitung und ohne kommerzielle Nutzung' },
  { id: 'lazio', box: [11.44, 40.78, 14.03, 42.84], max: 19, credit: '© Regione Lazio, AGEA 2023', url: wms('https://geoportale.regione.lazio.it/geoserver/ows', 'geonode:2023_AGEA_25833_COG'), land: 'Italien, Latium', res: .2, lic: 'unklar', link: 'https://geoportale.regione.lazio.it/about/', slow: true, doubt: 'Portal nennt allgemein CC BY 4.0, AGEA-Bilder unterliegen aber einer eigenen Vereinbarung' },
  { id: 'piem', box: [6.62, 44.06, 9.22, 46.47], max: 19, credit: '© Regione Piemonte, AGEA 2018', url: wms('https://opengis.csi.it/mp/regp_agea_2018', 'regp_agea_2018'), land: 'Italien, Piemont', res: .2, lic: 'unklar', link: 'https://www.geoportale.piemonte.it/', doubt: 'AGEA-Bilder, Vereinbarung AGEA/CISIS' },
  { id: 'lomb', box: [8.49, 44.67, 11.43, 46.64], max: 19, credit: '© Regione Lombardia, AGEA 2015', url: wms('https://www.cartografia.servizirl.it/arcgis2/services/BaseMap/ortofoto2015UTM32N/ImageServer/WMSServer', 'ortofoto2015UTM32N'), land: 'Italien, Lombardei', res: .2, lic: 'unklar', link: 'https://www.geoportale.regione.lombardia.it/en/note-legali', doubt: 'AGEA-Bilder, Vereinbarung AGEA/CISIS' },
  { id: 'ven', box: [10.62, 44.79, 13.1, 46.68], max: 19, credit: '© Regione del Veneto, AGEA 2024', url: wms('https://idt2-geoserver.regione.veneto.it/geoserver/ows', 'rv:ortofoto_agea_2024'), land: 'Italien, Venetien', res: .2, lic: 'unklar', link: 'https://www.regione.veneto.it/web/ambiente-e-territorio/ortofoto', doubt: 'Region verweist für AGEA-Bilder auf Nutzungsgrenzen der Vereinbarung AGEA/CISIS' },
  { id: 'ba', box: [-58.54, -34.71, -58.33, -34.52], max: 18, credit: '© Gobierno de la Ciudad de Buenos Aires', url: (z, x, y) => `https://servicios.usig.buenosaires.gob.ar/mapcache/tms/1.0.0/fotografias_aereas_2021_caba_3857@GoogleMapsCompatible/${z}/${x}/${2 ** z - 1 - y}.png`, land: 'Argentinien, Buenos Aires', res: .2, lic: 'unklar', link: 'https://buenosaires.gob.ar/terminos-y-condiciones', doubt: 'Stadt nennt allgemein CC BY 2.5 AR, beim Bilddatensatz steht keine Lizenz' },
  { id: 'cpt', box: [18.3, -34.36, 19.01, -33.47], max: 19, credit: '© City of Cape Town', url: wms('https://cityimg.capetown.gov.za/erdas-iws/ogc/wms/GeoSpatial%20Datasets', 'Aerial%20Imagery_Aerial%20Imagery%202025Jan'), land: 'Südafrika, Kapstadt', res: .08, lic: 'unklar', link: 'https://resource.capetown.gov.za/documentcentre/Documents/Bylaws%20and%20policies/Open_Data_Policy.pdf', slow: true, doubt: 'Nutzungsbedingungen der Bilder nicht eindeutig, frühere Freigabe galt nur für OpenStreetMap' },
];
const area = (b: Box) => (b[2] - b[0]) * (b[3] - b[1]), order = (a: Source, b: Source) => a.res * (a.slow ? 1.5 : 1) - b.res * (b.slow ? 1.5 : 1) || area(a.box) - area(b.box);
/** Alle freigegebenen Dienste, die schärfsten zuerst */
export const SOURCES: Source[] = [...REGIONS.map(r => { const k = KNOWN[r.id] ?? ['', .3, '', '']; return { ...r, land: k[0], res: k[1], lic: k[2], link: k[3] }; }), ...EXTRA].sort(order);

// ---- Kachelrechnung
/** Meter je Bildpunkt einer 256er Kachel */
export const metres = (lat: number, z: number) => R0 * Math.cos(lat * RAD) / 2 ** z;
/** Ort als Kachelkoordinate mit Nachkommastellen */
export const frac = (lat: number, lon: number, z: number): [number, number] => { const n = 2 ** z; return [(lon + 180) / 360 * n, (1 - Math.asinh(Math.tan(lat * RAD)) / Math.PI) / 2 * n]; };
/** Mitte einer Kachel als [Breite, Länge] */
export const centre = (z: number, x: number, y: number): [number, number] => { const n = 2 ** z; return [Math.atan(Math.sinh(Math.PI * (1 - 2 * (y + .5) / n))) / RAD, (x + .5) / n * 360 - 180]; };
/** Sinnvolle Zoomstufe für einen Dienst: so fein wie seine Bilder, höchstens cap */
export const zoomFor = (s: Source, lat: number, cap = 18) => Math.max(14, Math.min(s.max, cap, Math.round(Math.log2(R0 * Math.cos(lat * RAD) / s.res))));
/** Alle Kacheln der Stufe z, die näher als reach Meter an der Strecke liegen. path: Breite, Länge, Breite, Länge … */
export function cover(path: ArrayLike<number>, z: number, reach: number): Set<string> {
  const out = new Set<string>(); if (path.length < 2) return out;
  const mark = (lat: number, lon: number) => { const [fx, fy] = frac(lat, lon, z), r = reach / (256 * metres(lat, z));
    for (let x = Math.floor(fx - r); x <= Math.floor(fx + r); x++) for (let y = Math.floor(fy - r); y <= Math.floor(fy + r); y++) { const dx = fx - Math.max(x, Math.min(x + 1, fx)), dy = fy - Math.max(y, Math.min(y + 1, fy)); if (dx * dx + dy * dy <= r * r) out.add(x + '/' + y); } };
  mark(path[0], path[1]);
  for (let i = 2; i + 1 < path.length; i += 2) { const [ax, ay] = frac(path[i - 2], path[i - 1], z), [bx, by] = frac(path[i], path[i + 1], z), n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) * 3)); for (let k = 1; k <= n; k++) mark(path[i - 2] + (path[i] - path[i - 2]) * k / n, path[i - 1] + (path[i + 1] - path[i - 1]) * k / n); }
  return out;
}
/** Ein scharfes Bodenstück: eine Zelle der Weltkachel (Stufe z, x, y), zusammengesetzt aus Bildkacheln der Stufe zoom. u0, v0, span: Lage in der Weltkachel (0 bis 1) */
export type Patch = { z: number; x: number; y: number; zoom: number; size: number; tiles: [number, number][]; u0: number; v0: number; span: number };
/** Teilt die Umgebung der Strecke in einer Weltkachel in Stücke. cell: wie oft die Weltkachel je Achse halbiert wird (2 = 4 × 4 Zellen) */
export function patches(world: { z: number; x: number; y: number }, path: ArrayLike<number>, o: { zoom: number; reach?: number; cell?: number }): Patch[] {
  const up = o.zoom - world.z; if (up < 1) return [];
  const c = Math.max(0, Math.min(o.cell ?? 2, up)), d = up - c, G = 2 ** c, by = new Map<string, Patch>();
  for (const k of cover(path, o.zoom, o.reach ?? 150)) { const [tx, ty] = k.split('/').map(Number); if (tx >> up !== world.x || ty >> up !== world.y) continue;
    const cx = tx >> d, cy = ty >> d, id = cx + '/' + cy; let p = by.get(id);
    if (!p) by.set(id, p = { z: world.z + c, x: cx, y: cy, zoom: o.zoom, size: 256 * 2 ** d, tiles: [], u0: (cx - world.x * G) / G, v0: (cy - world.y * G) / G, span: 1 / G });
    p.tiles.push([tx, ty]); }
  return [...by.values()];
}

// ---- Auswahl mit Gedächtnis: was hier leer war oder gerade nicht antwortet, wird eine Weile übersprungen
const hold = new Map<string, number>(), count = new Map<string, number>();
const spot = (id: string, lat: number, lon: number) => { const [x, y] = frac(lat, lon, 13); return `${id}@${Math.floor(x)}/${Math.floor(y)}`; };
/** Merkt sich einen Fehlschlag. blank: hier gibt es keine Bilder (gilt für die Gegend), error: Dienst antwortet nicht (gilt überall) */
export function fail(s: Source, lat: number, lon: number, kind: 'blank' | 'error', now = Date.now()) {
  const k = kind === 'blank' ? spot(s.id, lat, lon) : s.id, n = (count.get(k) ?? 0) + 1; count.set(k, n);
  if (kind === 'blank' ? n >= 2 : n >= 3) hold.set(k, now + (kind === 'blank' ? 20 * 60e3 : Math.min(10 * 60e3, 30e3 * 2 ** (n - 3))));
}
/** Dienst hat geliefert: Fehlerzähler zurück */
export const fine = (s: Source) => { count.delete(s.id); };
export const forget = () => { hold.clear(); count.clear(); looks.clear(); };
const skipped = (s: Source, lat: number, lon: number, now: number) => (hold.get(s.id) ?? 0) > now || (hold.get(spot(s.id, lat, lon)) ?? 0) > now;
/** Die Dienste für einen Ort, der beste zuerst, danach die Ausweichdienste. Leer heißt: nur das Satellitenbild */
export function aerialFor(lat: number, lon: number, o: { unsure?: boolean; now?: number } = {}): Source[] {
  const now = o.now ?? Date.now(), all = o.unsure ? [...SOURCES, ...UNSURE].sort(order) : SOURCES;
  return all.filter(s => inside(s.box, lat, lon) && !skipped(s, lat, lon, now));
}
/** Quellenangaben für den Bildschirm, ohne Doppelte. ids: was compose als used meldet */
export const credits = (ids: Iterable<string>) => [...new Set([...ids].map(id => [...SOURCES, ...UNSURE].find(s => s.id === id)?.credit).filter((c): c is string => !!c))];

/** Vermerk und Lizenz eines Dienstes, getrennt, damit die Lizenz ein Link sein kann: before + lic. Steht die Lizenz schon im Vermerk, nicht doppelt */
export type Credit = { before: string; lic: string; link: string };
export const credited = (s: Source): Credit => ({ before: s.credit.endsWith(s.lic) ? s.credit.slice(0, -s.lic.length) : s.credit + ', ', lic: s.lic, link: s.link });
/** Dasselbe zu Quellenangaben, wie sie die 2D-Karten sammeln (Region.credit), ohne Doppelte */
export const licensed = (names: Iterable<string>) => [...new Set(names)].flatMap(n => { const s = SOURCES.find(x => x.credit === n); return s ? [credited(s)] : []; });
/** Für die Quellenzeile der Karte (MapLibre will HTML) */
export const creditHtml = (name: string) => licensed([name]).map(c => `${c.before}<a href="${c.link}" target="_blank" rel="noreferrer">${c.lic}</a>, bearbeitet`)[0] ?? name;

// ---- Holen und Zusammensetzen
type Ctx = OffscreenCanvasRenderingContext2D | CanvasRenderingContext2D;
type Pic = CanvasImageSource & { width: number; height: number; close?: () => void };
/** Was die Umgebung beisteuert: make baut eine Zeichenfläche (im Worker OffscreenCanvas), grab holt ein Bild (sonst fetch + createImageBitmap) */
export type Kit = { make: (w: number, h: number) => OffscreenCanvas | HTMLCanvasElement; grab?: (url: string, signal: AbortSignal) => Promise<Pic | null> };
const ctx = (c: OffscreenCanvas | HTMLCanvasElement) => (c as OffscreenCanvas).getContext('2d', { willReadFrequently: true }) as unknown as Ctx;
const grab = async (url: string, signal: AbortSignal): Promise<Pic | null> => { const r = await fetch(url, { signal, credentials: 'omit' }); if (!r.ok || !/image/.test(r.headers.get('content-type') ?? '')) return null; return createImageBitmap(await r.blob()); };
/** Höchstens n Aufgaben gleichzeitig */
export function limit(n: number) { let run = 0; const wait: (() => void)[] = []; return async <T>(job: () => Promise<T>): Promise<T> => { if (run >= n) await new Promise<void>(r => wait.push(r)); run++; try { return await job(); } finally { run--; wait.shift()?.(); } }; }
const gate = limit(6);
/** Leer, teils leer oder Bild? Geprüft an 16 × 16 Punkten: reines Weiß oder Schwarz, durchsichtig oder eine einzige Farbe gelten als leer. Manche Dienste füllen Gegenden ohne Bild mit einer Farbe, zum Beispiel Oliv, darum zählt jeder Farbkanal für sich */
export function blank(d: ArrayLike<number>): 'ok' | 'part' | 'blank' {
  let none = 0; const n = d.length / 4, lo = [255, 255, 255], hi = [0, 0, 0];
  for (let i = 0; i < d.length; i += 4) { const a = d[i], b = d[i + 1], c = d[i + 2]; if (d[i + 3] < 8 || a > 252 && b > 252 && c > 252 || a < 3 && b < 3 && c < 3) none++; else for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], d[i + k]); hi[k] = Math.max(hi[k], d[i + k]); } }
  return none === n || none > n * .97 || Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) <= 3 ? 'blank' : none > n * .1 ? 'part' : 'ok';
}
/** Mittelwert und Streuung je Farbkanal */
export type Tone = { m: [number, number, number]; s: [number, number, number] };
/** Farbton eines Bildausschnitts, gemessen an einer kleinen Fassung. Durchsichtiges zählt nicht. null: nichts zu messen */
export function tone(kit: Kit, pic: CanvasImageSource, sx: number, sy: number, sw: number, sh: number): Tone | null {
  const c = kit.make(48, 48), g = ctx(c); g.imageSmoothingEnabled = true; g.drawImage(pic, sx, sy, sw, sh, 0, 0, 48, 48);
  const d = g.getImageData(0, 0, 48, 48).data, m = [0, 0, 0], q = [0, 0, 0]; let n = 0;
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { n++; for (let k = 0; k < 3; k++) { m[k] += d[i + k]; q[k] += d[i + k] ** 2; } }
  if (n < 40) return null;
  return { m: m.map(v => v / n) as Tone['m'], s: m.map((v, k) => Math.sqrt(Math.max(1, q[k] / n - (v / n) ** 2))) as Tone['s'] };
}
/** Gleicht ein Bild im Ton an ein anderes an. k: 0 gar nicht, 1 ganz. Der Kontrast wird nur halb und in engen Grenzen angepasst, sonst würde das scharfe Bild so flau wie das unscharfe */
export function grade(g: Ctx, w: number, h: number, from: Tone, to: Tone, k = .6) {
  const lut = [0, 1, 2].map(c => { const gain = 1 + (Math.max(.8, Math.min(1.25, to.s[c] / from.s[c])) - 1) * k * .5, mid = from.m[c] + (to.m[c] - from.m[c]) * k, t = new Uint8ClampedArray(256); for (let v = 0; v < 256; v++) t[v] = (v - from.m[c]) * gain + mid; return t; });
  const im = g.getImageData(0, 0, w, h), d = im.data; for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { d[i] = lut[0][d[i]]; d[i + 1] = lut[1][d[i + 1]]; d[i + 2] = lut[2][d[i + 2]]; }
  g.putImageData(im, 0, 0);
}
/** Lässt das Stück zum Rand des Streifens hin weich auslaufen: voll deckend bis reach × (1 − soft) Meter neben der Strecke, bei reach durchsichtig */
export function feather(kit: Kit, g: Ctx, p: Patch, path: ArrayLike<number>, reach = 150, soft = .45) {
  const n = 2 ** (p.zoom - p.z), x0 = p.x * n, y0 = p.y * n, [lat] = centre(p.z, p.x, p.y), px = reach / metres(lat, p.zoom), pad = px / 256 + 1;
  const mc = kit.make(p.size, p.size), m = ctx(mc), STEPS = 16; m.lineCap = m.lineJoin = 'round';
  // Nur die Streckenteile in der Nähe zeichnen, lange Strecken haben viele tausend Punkte
  const runs: number[][] = []; let cur: number[] | null = null;
  for (let i = 0; i + 1 < path.length; i += 2) { const [fx, fy] = frac(path[i], path[i + 1], p.zoom), near = fx > x0 - pad && fx < x0 + n + pad && fy > y0 - pad && fy < y0 + n + pad; if (near) { if (!cur) { runs.push(cur = []); if (i) { const [ax, ay] = frac(path[i - 2], path[i - 1], p.zoom); cur.push((ax - x0) * 256, (ay - y0) * 256); } } cur.push((fx - x0) * 256, (fy - y0) * 256); } else if (cur) { cur.push((fx - x0) * 256, (fy - y0) * 256); cur = null; } }
  for (let s = 1; s <= STEPS; s++) { m.strokeStyle = `rgba(0,0,0,${(1 / STEPS) / (1 - (s - 1) / STEPS)})`; m.lineWidth = 2 * px * (1 - soft * (s - 1) / (STEPS - 1));
    for (const r of runs) { m.beginPath(); m.moveTo(r[0], r[1]); if (r.length === 2) m.lineTo(r[0] + .01, r[1]); for (let i = 2; i < r.length; i += 2) m.lineTo(r[i], r[i + 1]); m.stroke(); } }
  g.globalCompositeOperation = 'destination-in'; g.drawImage(mc, 0, 0); g.globalCompositeOperation = 'source-over';
}
export type Made = { canvas: OffscreenCanvas | HTMLCanvasElement; got: number; miss: number; used: string[] };
export type Options = { signal?: AbortSignal; /** Strecke für den weichen Rand */ path?: ArrayLike<number>; reach?: number; soft?: number; /** Ton des unscharfen Bodens an dieser Stelle und wie stark angeglichen wird */ base?: Tone | null; match?: number; /** Zeichnet den unscharfen Boden unter das Stück, dann ist es überall deckend */ under?: (g: Ctx, size: number, p: Patch) => void; timeout?: number; now?: number };
/** Holt die Kacheln eines Stücks vom ersten Dienst der Kette, der hier wirklich Bilder hat, und setzt sie zusammen. null: nichts bekommen oder abgebrochen */
export async function compose(p: Patch, chain: Source[], kit: Kit, o: Options = {}): Promise<Made | null> {
  const c = kit.make(p.size, p.size), g = ctx(c), probe = ctx(kit.make(16, 16)), used = new Set<string>(), load = kit.grab ?? grab, parents = new Map<string, Promise<Pic | null>>(), n = 2 ** (p.zoom - p.z);
  const fetchOne = (s: Source, z: number, x: number, y: number) => { const k = `${s.id}/${z}/${x}/${y}`; let pr = parents.get(k);
    if (!pr) parents.set(k, pr = gate(async () => { if (o.signal?.aborted) return null; const ac = new AbortController(), stop = () => ac.abort(), timer = setTimeout(stop, o.timeout ?? 10000); o.signal?.addEventListener('abort', stop, { once: true });
      try { return await load(s.url(z, x, y), ac.signal); } finally { clearTimeout(timer); o.signal?.removeEventListener('abort', stop); } }));
    return pr; };
  let got = 0, miss = 0;
  await Promise.all(p.tiles.map(async ([tx, ty]) => { const [lat, lon] = centre(p.zoom, tx, ty), dx = (tx - p.x * n) * 256, dy = (ty - p.y * n) * 256;
    for (const s of chain) { if (o.signal?.aborted) return; if (skipped(s, lat, lon, o.now ?? Date.now())) continue;
      // Dienst geht nicht so tief: Ausschnitt der gröberen Kachel vergrößern
      const dz = Math.max(0, p.zoom - s.max), sub = 256 / 2 ** dz; let pic: Pic | null = null;
      try { pic = await fetchOne(s, p.zoom - dz, tx >> dz, ty >> dz); } catch { pic = null; }
      if (o.signal?.aborted) return;
      if (!pic) { fail(s, lat, lon, 'error', o.now); continue; }
      const k = pic.width / 256, sx = (tx & (2 ** dz - 1)) * sub * k, sy = (ty & (2 ** dz - 1)) * sub * k;
      probe.clearRect(0, 0, 16, 16); probe.drawImage(pic, sx, sy, sub * k, sub * k, 0, 0, 16, 16); const kind = blank(probe.getImageData(0, 0, 16, 16).data);
      if (kind === 'blank') { fail(s, lat, lon, 'blank', o.now); continue; }
      fine(s); g.drawImage(pic, sx, sy, sub * k, sub * k, dx, dy, 256, 256);
      // Bild endet mitten in der Kachel (Landesgrenze): weiße Fläche durchsichtig machen
      if (kind === 'part') { const im = g.getImageData(dx, dy, 256, 256), d = im.data; for (let i = 0; i < d.length; i += 4) if (d[i] > 250 && d[i + 1] > 250 && d[i + 2] > 250 || d[i] < 3 && d[i + 1] < 3 && d[i + 2] < 3) d[i + 3] = 0; g.putImageData(im, dx, dy); }
      used.add(s.id); got++; return; }
    miss++; }));
  for (const pr of parents.values()) pr.then(b => b?.close?.(), () => {});
  if (!got || o.signal?.aborted) return null;
  finish(kit, g, p, o, o.base ? tone(kit, c, 0, 0, p.size, p.size) : null, o.base ?? null);
  return { canvas: c, got, miss, used: [...used] };
}
/** Letzte Schritte eines Stücks: Farbe angleichen, Rand weich machen, unscharfen Boden darunter legen */
function finish(kit: Kit, g: Ctx, p: Patch, o: Options, from: Tone | null, to: Tone | null) {
  if (from && to && (o.match ?? .6) > 0) grade(g, p.size, p.size, from, to, o.match ?? .6);
  if (o.path) feather(kit, g, p, o.path, o.reach ?? 150, o.soft ?? .45);
  if (o.under) { g.globalCompositeOperation = 'destination-over'; o.under(g, p.size, p); g.globalCompositeOperation = 'source-over'; }
}
// Farbangleich je Dienst, über die Sitzung gemittelt: m Mittelwert der scharfen Bilder, d Abstand zum unscharfen Boden, r Verhältnis der Kontraste
const looks = new Map<string, { n: number; m: number[]; d: number[]; r: number[] }>();
function look(id: string, own: Tone, base: Tone) {
  const cur = { m: [...own.m], d: base.m.map((v, k) => v - own.m[k]), r: base.s.map((v, k) => v / own.s[k]) }, l = looks.get(id); if (!l) { const first = { n: 1, ...cur }; looks.set(id, first); return first; }
  const w = 1 / Math.min(++l.n, 8); for (let k = 0; k < 3; k++) { l.m[k] += (cur.m[k] - l.m[k]) * w; l.d[k] += (cur.d[k] - l.d[k]) * w; l.r[k] += (cur.r[k] - l.r[k]) * w; } return l;
}
/** Alle Stücke einer Weltkachel auf einmal, mit EINEM gemeinsamen Farbangleich je Dienst. Gleicht man jedes Stück für sich an, sieht man zwischen zwei Stücken eine Kante. base: Ton des unscharfen Bodens der ganzen Weltkachel. Die Liste passt zu pl.list, null heißt nichts bekommen */
export async function composeAll(pl: { chain: Source[]; list: Patch[]; reach?: number }, kit: Kit, o: Options = {}): Promise<(Made | null)[]> {
  if (o.reach === undefined && pl.reach) o = { ...o, reach: pl.reach };
  const made = await Promise.all(pl.list.map(p => compose(p, pl.chain, kit, { signal: o.signal, timeout: o.timeout, now: o.now })));
  if (o.signal?.aborted) return made.map(() => null);
  const by = new Map<string, Tone[]>(); for (const m of made) { const t = m && o.base ? tone(kit, m.canvas, 0, 0, m.canvas.width, m.canvas.height) : null; if (m && t) by.set(m.used[0], [...by.get(m.used[0]) ?? [], t]); }
  const pair = new Map<string, [Tone, Tone]>(); for (const [id, ts] of by) { const avg = (f: (t: Tone) => number[]) => [0, 1, 2].map(k => ts.reduce((a, t) => a + f(t)[k], 0) / ts.length) as [number, number, number];
    const l = look(id, { m: avg(t => t.m), s: avg(t => t.s) }, o.base!); pair.set(id, [{ m: l.m as Tone['m'], s: [1, 1, 1] }, { m: l.m.map((v, k) => v + l.d[k]) as Tone['m'], s: l.r as Tone['s'] }]); }
  made.forEach((m, i) => { if (!m) return; const pr = pair.get(m.used[0]); finish(kit, ctx(m.canvas), pl.list[i], o, pr?.[0] ?? null, pr?.[1] ?? null); });
  return made;
}
/** Bodenschärfe je Grafikstufe. cap: tiefste Zoomstufe, reach: Breite des scharfen Streifens in Metern beidseits der Strecke, px: Kantenlänge eines Stücks in Bildpunkten.
 *  0 Sparsam: nur das Satellitenbild. 1 Mittel: Zoom 17 (rund 80 cm) in einem schmalen Streifen. 2 Hoch: Zoom 18 (rund 40 cm). 3 Ultra: Zoom 19 (rund 20 cm), breiter Streifen */
export const GROUND: Record<Tier, { cap: number; reach: number; px: number } | null> = { 0: null, 1: { cap: 17, reach: 80, px: 512 }, 2: { cap: 18, reach: 150, px: 1024 }, 3: { cap: 19, reach: 200, px: 1024 } };
/** Plan für eine Weltkachel: Dienste, Zoomstufe und die Stücke entlang der Strecke. null: hier gibt es nichts Scharfes */
export function plan(world: { z: number; x: number; y: number }, path: ArrayLike<number>, tier: Tier = 2, o: { reach?: number; unsure?: boolean; now?: number } = {}): { chain: Source[]; zoom: number; reach: number; list: Patch[] } | null {
  const q = GROUND[tier]; if (!q) return null; const cap = q.cap, reach = o.reach ?? q.reach;
  // Dienste der Mitte und der vier Ecken: Kacheln an Landesgrenzen bekommen so beide Seiten
  const [lat] = centre(world.z, world.x, world.y), seen = new Set<Source>(); for (const [dx, dy] of [[.5, .5], [0, 0], [1, 0], [0, 1], [1, 1]]) { const [la, lo] = centre(world.z, world.x + dx - .5, world.y + dy - .5); aerialFor(la, lo, o).forEach(s => seen.add(s)); }
  const chain = [...seen].sort(order); if (!chain.length) return null;
  const zoom = zoomFor(chain[0], lat, cap); if (zoom <= world.z + 1) return null;
  // so viele Zellen, dass ein Stück höchstens q.px Bildpunkte breit ist
  const list = patches(world, path, { zoom, reach, cell: Math.max(1, zoom - world.z - Math.log2(q.px / 256)) }); return list.length ? { chain, zoom, reach, list } : null;
}
