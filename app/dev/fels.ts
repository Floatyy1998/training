// Werkstatt Fels: die echte Welt auf echten Höhendaten an Orten, die von ihrem Gestein leben. Adresse: dev/fels.html?ort=guilin&stufe=3&m=200&nackt=1
// Orte mit einer eingebauten Strecke nehmen diese, die übrigen haben hier einen eigenen Weg aus wenigen Punkten; die Höhe kommt aus den Höhenkacheln.
// Bilder daraus macht S/fels/skript/ort.mjs mit WERK=1. Ein Ort mehr: eine Zeile in ORTE
import '../src/styles.css';
import { createElement as h } from 'react';
import { createRoot } from 'react-dom/client';
import World from '../src/components/welt/World';
import classics from '../src/lib/classics.json';
import { decode, haversine, type Track } from '../src/lib/geo';
import { ENGEN, felsArt } from '../src/welt/worldfels';

type Ort = { name: string; strecke?: string; /** Breite, Länge */ weg?: [number, number][] };
const ORTE: Record<string, Ort> = {
  petra: { name: 'Petra, Schatzhaus und Siq', strecke: 'petra' }, dreizinnen: { name: 'Drei Zinnen', strecke: 'dreizinnenrunde' },
  zhangjiajie: { name: 'Zhangjiajie, Bach der Goldenen Peitsche', weg: [[29.3209, 110.4303], [29.3246, 110.4336], [29.3253, 110.4354], [29.3279, 110.43585], [29.3305, 110.4374], [29.3348, 110.4404], [29.3371, 110.4403], [29.3392, 110.44156], [29.3414, 110.4447], [29.3412, 110.4476]] },
  guilin: { name: 'Yangshuo bei Guilin, Yulong-Fluss', weg: [[24.74389, 110.46964], [24.7456, 110.46561], [24.74745, 110.46304], [24.75001, 110.45897], [24.75187, 110.45748], [24.75207, 110.45586], [24.75341, 110.45287], [24.7548, 110.45081], [24.75641, 110.44851], [24.75876, 110.44671]] },
  palccoyo: { name: 'Palccoyo', strecke: 'palccoyo' }, tafelberg: { name: 'Tafelberg', strecke: 'tafelberg' }, alpe: { name: 'Alpe d’Huez', strecke: 'alpe-dhuez' }, gizeh: { name: 'Hochfläche von Gizeh', strecke: 'gizeh' },
  island: { name: 'Island, unter dem Eyjafjallajökull', weg: [[63.5262, -19.5205], [63.5283, -19.5113], [63.5296, -19.5012], [63.5301, -19.4906], [63.5307, -19.4801]] },
  wadirum: { name: 'Wadi Rum, Khazali', weg: [[29.5757, 35.4198], [29.5698, 35.4179], [29.5636, 35.4158], [29.5571, 35.4131], [29.5507, 35.4099]] },
  kappadokien: { name: 'Kappadokien, Liebestal bei Göreme', weg: [[38.6541, 34.8216], [38.6574, 34.8207], [38.6608, 34.8193], [38.6643, 34.8181], [38.6679, 34.8172]] },
  halong: { name: 'Ninh Binh, trockene Halong-Bucht', weg: [[20.2178, 105.9291], [20.2149, 105.9243], [20.2117, 105.9197], [20.2081, 105.9158], [20.2046, 105.9121]] },
  grandcanyon: { name: 'Grand Canyon, South Kaibab', weg: [[36.0534, -112.0838], [36.0562, -112.0851], [36.0591, -112.0877], [36.0626, -112.0893], [36.0661, -112.0897], [36.0699, -112.0903]] },
  monumentvalley: { name: 'Monument Valley', weg: [[36.9823, -110.1118], [36.9792, -110.1053], [36.9757, -110.0996], [36.9717, -110.0951], [36.9671, -110.0913]] },
  uluru: { name: 'Uluru, Rundweg', weg: [[-25.3414, 131.0214], [-25.3387, 131.0243], [-25.3366, 131.0286], [-25.3351, 131.0333], [-25.3349, 131.0384]] },
  stelvio: { name: 'Stilfser Joch', strecke: 'stelvio' }, preikestolen: { name: 'Preikestolen', strecke: 'preikestolen' }, bastei: { name: 'Bastei', strecke: 'bastei' },
  partnachklamm: { name: 'Partnachklamm', strecke: 'partnachklamm' }, klamm: { name: 'Partnachklamm, Steig im Fels', weg: ENGEN.find(e => e.name === 'Partnachklamm')!.linie.map(p => [p[0], p[1]] as [number, number]) }, dreizinnenrunde: { name: 'Drei Zinnen, Rundweg', strecke: 'dreizinnenrunde' }, lionshead: { name: 'Lion’s Head', strecke: 'lionshead' }, machupicchu: { name: 'Machu Picchu', strecke: 'machupicchu' }, lauterbrunnen: { name: 'Lauterbrunnen, Eiger und Jungfrau', strecke: 'lauterbrunnen' }, eibsee: { name: 'Eibsee, Zugspitze', strecke: 'eibsee' }, kawaguchiko: { name: 'Kawaguchi-See, Fuji', strecke: 'kawaguchiko' }, rio: { name: 'Rio, Zuckerhut', strecke: 'rio' }, seapoint: { name: 'Sea Point, Tafelberg', strecke: 'seapoint' }, fitzroy: { name: 'Fitz Roy', strecke: 'fitzroy' },
};
const q = new URLSearchParams(location.search), $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, info = $('info'), W = window as unknown as { __ready?: boolean; __error?: string };
const wahl = $<HTMLSelectElement>('ort'), stufe = $<HTMLSelectElement>('stufe'), meter = $<HTMLInputElement>('meter'), dreh = $<HTMLInputElement>('dreh'), id = ORTE[q.get('ort') ?? ''] ? q.get('ort')! : 'petra', T = q.get('stufe') ?? '3';
for (const [k, o] of Object.entries(ORTE)) wahl.add(new Option(o.name, k, false, k === id)); stufe.value = T; if (q.get('nackt')) document.body.classList.add('nackt');
const neu = () => { location.search = new URLSearchParams({ ort: wahl.value, stufe: stufe.value }).toString(); }; wahl.onchange = stufe.onchange = neu;

/** Höhe aus den Höhenkacheln (Terrarium, Stufe 13) */
const kacheln = new Map<string, Promise<Uint8ClampedArray>>(), bild = (x: number, y: number) => { const k = x + '/' + y; let p = kacheln.get(k); if (!p) kacheln.set(k, p = fetch(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/${k}.png`).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none' })).then(b => { const g = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0); return g.getImageData(0, 0, 256, 256).data; })); return p; };
const hoehe = async (lat: number, lon: number) => { const r = lat * Math.PI / 180, x = (lon + 180) / 360 * 8192, y = (1 - Math.asinh(Math.tan(r)) / Math.PI) / 2 * 8192, d = await bild(Math.floor(x), Math.floor(y)), i = (Math.floor(y % 1 * 256) * 256 + Math.floor(x % 1 * 256)) * 4; return d[i] * 256 + d[i + 1] + d[i + 2] / 256 - 32768; };
/** Weicher Weg durch die Punkte, alle 10 m eine Stelle, Höhe über gut 100 m gemittelt */
async function strecke(p: [number, number][]): Promise<Track> {
  const at = (i: number) => p[Math.max(0, Math.min(p.length - 1, i))], fein: [number, number][] = []; for (let i = 0; i < p.length - 1; i++) for (let k = 0; k < 60; k++) { const t = k / 60, [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], f = (n: 0 | 1) => .5 * (2 * b[n] + (c[n] - a[n]) * t + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * t ** 3); fein.push([f(0), f(1)]); } fein.push(at(p.length - 1));
  const t: Track = { lat: [], lon: [], ele: [], d: [], g: [] }; for (const [la, lo] of fein) { const n = t.d.length, s = n ? haversine(t.lat[n - 1], t.lon[n - 1], la, lo) : 0; if (n && s < 10) continue; t.lat.push(la); t.lon.push(lo); t.d.push(n ? t.d[n - 1] + s : 0); }
  const roh = await Promise.all(t.lat.map((la, i) => hoehe(la, t.lon[i]))); t.ele = roh.map((_, i) => { let s = 0, m = 0; for (let k = -6; k <= 6; k++) if (roh[i + k] !== undefined) { const w = 7 - Math.abs(k); s += roh[i + k] * w; m += w; } return s / m; });
  t.g = t.d.map((d, i) => { const a = Math.max(0, i - 1), b = Math.min(t.d.length - 1, i + 1); return b > a ? (t.ele[b] - t.ele[a]) / (t.d[b] - t.d[a]) * 100 : d * 0; }); return t;
}
(async () => {
  try { localStorage.setItem('welt.grafik', T); } catch { /* gesperrt */ }
  const o = ORTE[id], c = o.strecke ? (classics as unknown as { id: string; pts: string; sport: 'bike' | 'run' }[]).find(k => k.id === o.strecke) : null, track = c ? decode(c.pts) : await strecke(o.weg!), lang = track.d[track.d.length - 1], sport = c?.sport ?? 'run';
  const mittel = track.ele.reduce((s, v) => s + v, 0) / track.ele.length, art = felsArt(track.lat[0], track.lon[0], mittel); meter.max = String(Math.round(lang)); meter.value = q.get('m') ?? String(Math.round(lang / 3));
  const wurzel = createRoot($('welt')), male = () => wurzel.render(h(World, { track, sport, riders: [{ id: 'ich', d: +meter.value, color: '#7ea6d8', name: '', sport, me: true, lead: true }] }));
  const stell = () => { male(); const e = document.querySelector<HTMLElement>('.world'); if (!e) return; e.dataset.at = meter.value; if (+dreh.value) e.dataset.cam = `${dreh.value}/9/2.6`; else delete e.dataset.cam; }; meter.oninput = dreh.oninput = stell; stell();
  setInterval(() => { const e = document.querySelector<HTMLElement>('.world'); if (!e) return; if (e.dataset.at === undefined) stell(); if ('ready' in e.dataset) W.__ready = true; info.textContent = `Gestein ${art.name}, ${meter.value} von ${lang.toFixed(0)} m, ${e.dataset.fps ?? '-'} Bilder/s, ${e.dataset.busy ?? '-'} ms Rechnen, Fels ${(+(e.dataset.felsen ?? 0) / 1e3).toFixed(0)} Tsd. Dreiecke`; }, 500);
})().catch(e => { W.__error = String(e?.stack ?? e); info.textContent = W.__error; });
