// Strecken: GPX lesen, glätten, Steigung, Anstiege, Kodierung
export type Track = { lat: number[]; lon: number[]; ele: number[]; d: number[]; g: number[] };
export type Climb = { from: number; to: number; up: number; avg: number };

const R = 6371008.8, rad = Math.PI / 180;
export function haversine(aLat: number, aLon: number, bLat: number, bLon: number) {
  const s1 = Math.sin((bLat - aLat) * rad / 2), s2 = Math.sin((bLon - aLon) * rad / 2);
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(s1 * s1 + Math.cos(aLat * rad) * Math.cos(bLat * rad) * s2 * s2)));
}

/** Index i mit arr[i] <= x < arr[i+1] */
export function locate(arr: number[], x: number) {
  let lo = 0, hi = arr.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (arr[m] <= x) lo = m; else hi = m; }
  return lo;
}
export function interp(xs: number[], ys: number[], x: number) {
  if (!xs.length) return 0;
  if (x <= xs[0]) return ys[0];
  if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  const i = locate(xs, x), w = xs[i + 1] - xs[i];
  return w > 0 ? ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / w : ys[i];
}

/** Steiler als 40 % ist kein Weg, sondern ein Fehler in den Höhendaten */
const MAX_G = 40;
/** Wie weit in Metern muss man mitteln? Nur so viel, dass Rauschen die Steigung höchstens um etwa 2 % verfälscht. Saubere Daten behalten ihre steilen Rampen */
export function smoothing(x: number[], e: number[]) {
  let sum = 0, n = 0;
  for (let i = 1; i < x.length - 1; i++) { const w = (x[i] - x[i - 1]) / (x[i + 1] - x[i - 1]); sum += Math.min(5, Math.abs(e[i] - e[i - 1] - (e[i + 1] - e[i - 1]) * w)); n++; }
  if (!n) return 15;
  const noise = sum / n * 1.5, gap = (x[x.length - 1] - x[0]) / (x.length - 1);
  return [15, 20, 30, 40, 50].find(h => noise / Math.sqrt(Math.max(1, h / gap)) / h * 100 <= 2) ?? 60;
}
/** Rohpunkte in eine gleichmäßig abgetastete Strecke umrechnen. Geglättet wird nur, was die Höhendaten nötig machen */
export function buildTrack(pts: [number, number, number | null][], most = 10000, mean?: number): Track {
  const p: [number, number, number | null][] = [], raw: number[] = [];
  for (const q of pts) {
    if (!Number.isFinite(q[0]) || !Number.isFinite(q[1]) || Math.abs(q[0]) > 90 || Math.abs(q[1]) > 180) continue;
    const l = p[p.length - 1];
    if (!l) { p.push(q); raw.push(0); continue; }
    const s = haversine(l[0], l[1], q[0], q[1]);
    if (s < 0.5) continue;
    p.push(q); raw.push(raw[raw.length - 1] + s);
  }
  if (p.length < 2) throw new Error('Die Strecke enthält zu wenige Punkte.');
  const total = raw[raw.length - 1];
  // Höhenlücken auffüllen
  const known = p.map((q, i) => [raw[i], q[2]] as const).filter(k => k[1] !== null && Number.isFinite(k[1]));
  const kx = known.map(k => k[0]), ky = known.map(k => k[1] as number);
  const step = Math.max(10, total / most), n = Math.max(2, Math.round(total / step) + 1);
  const lat = p.map(q => q[0]), lon = p.map(q => q[1]);
  const t: Track = { lat: [], lon: [], ele: [], d: [], g: [] };
  const eraw: number[] = [];
  for (let i = 0; i < n; i++) {
    const x = total * i / (n - 1);
    t.d.push(x); t.lat.push(interp(raw, lat, x)); t.lon.push(interp(raw, lon, x)); eraw.push(interp(kx, ky, x));
  }
  const spacing = total / (n - 1);
  const half = mean ?? (kx.length > 2 ? smoothing(kx, ky) : 0);
  t.ele = smooth(smooth(eraw, half / spacing), half * 2 / 3 / spacing);
  t.g = grades(t.d, t.ele);
  return t;
}

function smooth(v: number[], half: number) {
  const h = Math.round(half); if (h < 1) return v.slice();
  const sum = [0]; for (const x of v) sum.push(sum[sum.length - 1] + x);
  return v.map((_, i) => { const r = Math.min(h, i, v.length - 1 - i); return (sum[i + r + 1] - sum[i - r]) / (2 * r + 1); });
}

/** Steigung in Prozent über 40 m, bei weiter auseinanderliegenden Punkten über den Abstand zum nächsten */
export function grades(d: number[], ele: number[], half = 20) {
  const total = d[d.length - 1];
  return d.map(x => {
    const a = Math.max(0, x - half), b = Math.min(total, x + half);
    const g = b > a ? (interp(d, ele, b) - interp(d, ele, a)) / (b - a) * 100 : 0;
    return Math.max(-MAX_G, Math.min(MAX_G, g));
  });
}

export const length = (t: Track) => t.d[t.d.length - 1];
export function ascent(ele: number[], threshold = 2) {
  let up = 0, ref = ele[0];
  for (const e of ele) { if (e - ref >= threshold) { up += e - ref; ref = e; } else if (e < ref) ref = e; }
  return up;
}
export function at(t: Track, d: number) {
  return { lat: interp(t.d, t.lat, d), lon: interp(t.d, t.lon, d), ele: interp(t.d, t.ele, d), g: interp(t.d, t.g, d) };
}

/** Anstiege: mindestens 500 m lang, 3 % steil und 30 Höhenmeter; kurze Flachstücke zählen mit */
export function climbs(t: Track): Climb[] {
  const out: Climb[] = [], n = t.d.length;
  let i = 0;
  while (i < n - 1) {
    if (t.g[i] < 2.5) { i++; continue; }
    let top = i, j = i;
    while (j < n - 1) {
      j++;
      if (t.ele[j] > t.ele[top]) top = j;
      if (t.d[j] - t.d[top] > 400 || t.ele[top] - t.ele[j] > 15) break;
    }
    const len = t.d[top] - t.d[i], up = t.ele[top] - t.ele[i];
    if (len >= 500 && up >= 30 && up / len >= .03) out.push({ from: t.d[i], to: t.d[top], up, avg: up / len * 100 });
    i = Math.max(top, i) + 1;
  }
  return out;
}

const first = (el: Element, name: string) => el.getElementsByTagNameNS('*', name)[0]?.textContent ?? null;
/** Liest GPX (Track oder Route) und TCX */
export function parseGpx(text: string): { name: string; pts: [number, number, number | null][] } {
  const doc = new DOMParser().parseFromString(text, 'application/xml');
  if (doc.getElementsByTagName('parsererror').length) throw new Error('Die Datei ist kein gültiges GPX.');
  const num = (s: string | null) => s === null || s.trim() === '' || !Number.isFinite(+s) ? null : +s;
  const all = (n: string) => Array.from(doc.getElementsByTagNameNS('*', n));
  let els = all('trkpt'); if (els.length < 2) els = all('rtept');
  let pts = els.map(e => [+(e.getAttribute('lat') ?? NaN), +(e.getAttribute('lon') ?? NaN), num(first(e, 'ele'))] as [number, number, number | null]);
  if (!pts.length) pts = all('Trackpoint').filter(e => first(e, 'LatitudeDegrees'))
    .map(e => [+first(e, 'LatitudeDegrees')!, +first(e, 'LongitudeDegrees')!, num(first(e, 'AltitudeMeters'))]);
  if (pts.length < 2) throw new Error('In der Datei steckt keine Strecke. Exportiere sie als GPX-Track oder GPX-Route.');
  const holder = all('trk')[0] ?? all('rte')[0] ?? all('metadata')[0];
  const direct = holder && Array.from(holder.children).find(c => c.localName === 'name')?.textContent?.trim();
  return { name: direct || '', pts };
}

/** Kompakte Kodierung (wie Google Polyline), Höhe als dritte Spalte in Dezimetern */
export function encode(t: Track) {
  let out = '', a = 0, b = 0, c = 0;
  const put = (v: number) => { let x = v < 0 ? ~(v << 1) : v << 1; while (x >= 32) { out += String.fromCharCode((32 | (x & 31)) + 63); x >>>= 5; } out += String.fromCharCode(x + 63); };
  for (let i = 0; i < t.d.length; i++) {
    const la = Math.round(t.lat[i] * 1e5), lo = Math.round(t.lon[i] * 1e5), e = Math.round(t.ele[i] * 10);
    put(la - a); put(lo - b); put(e - c); a = la; b = lo; c = e;
  }
  return out;
}
export function decode(s: string): Track {
  const t: Track = { lat: [], lon: [], ele: [], d: [], g: [] };
  let i = 0; const cur = [0, 0, 0];
  const next = () => { let r = 0, sh = 0, b; do { b = s.charCodeAt(i++) - 63; r |= (b & 31) << sh; sh += 5; } while (b >= 32); return r & 1 ? ~(r >> 1) : r >> 1; };
  while (i < s.length) {
    for (let k = 0; k < 3; k++) cur[k] += next();
    const la = cur[0] / 1e5, lo = cur[1] / 1e5, n = t.lat.length;
    t.d.push(n ? t.d[n - 1] + Math.max(.01, haversine(t.lat[n - 1], t.lon[n - 1], la, lo)) : 0);
    t.lat.push(la); t.lon.push(lo); t.ele.push(cur[2] / 10);
  }
  t.g = grades(t.d, t.ele);
  return t;
}

/** Kleine Vorschau: höchstens n Punkte, auf 0..100 normiert */
export function sketch(t: Track, n = 60) {
  const k = Math.cos(t.lat[0] * rad), idx = Array.from({ length: n }, (_, i) => Math.round(i * (t.d.length - 1) / (n - 1)));
  const xs = idx.map(i => t.lon[i] * k), ys = idx.map(i => -t.lat[i]);
  const x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0, s = 100 / Math.max(w, h, 1e-9);
  return xs.map((x, i) => `${((x - x0) * s + (100 - w * s) / 2).toFixed(1)},${((ys[i] - y0) * s + (100 - h * s) / 2).toFixed(1)}`).join(' ');
}

/** Fehlende Höhen aus freien Geländekacheln (Terrarium) */
export async function fillElevation(pts: [number, number, number | null][]) {
  const step = Math.max(1, Math.floor(pts.length / 8000)), picked = pts.filter((_, i) => i % step === 0 || i === pts.length - 1);
  // So genau wie möglich: erst bei langen Strecken gröbere Kacheln
  let z = 14, n = 2 ** z; const tiles = new Map<string, Promise<ImageData>>(), count = () => new Set(picked.map(p => pos(p).key)).size;
  while (z > 12 && count() > 120) n = 2 ** --z;
  const load = (x: number, y: number) => {
    const key = x + '/' + y;
    if (!tiles.has(key)) tiles.set(key, (async () => {
      const r = await fetch(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${key}.png`);
      if (!r.ok) throw new Error('Höhendaten sind gerade nicht erreichbar.');
      const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!;
      c.drawImage(b, 0, 0); return c.getImageData(0, 0, 256, 256);
    })());
    return tiles.get(key)!;
  };
  if (count() > 150) throw new Error('Die Strecke ist zu lang, um Höhen zu ergänzen. Exportiere sie bitte mit Höhendaten.');
  function pos(p: [number, number, number | null]) {
    const fx = (p[1] + 180) / 360 * n, fy = (1 - Math.asinh(Math.tan(p[0] * rad)) / Math.PI) / 2 * n, x = Math.floor(fx), y = Math.floor(fy);
    return { x, y, px: Math.max(0, Math.min(255, (fx - x) * 256 - .5)), py: Math.max(0, Math.min(255, (fy - y) * 256 - .5)), key: x + '/' + y };
  }
  return Promise.all(picked.map(async p => {
    const q = pos(p), d = (await load(q.x, q.y)).data, x = Math.floor(q.px), y = Math.floor(q.py), u = q.px - x, w = q.py - y;
    const e = (x: number, y: number) => { const i = (Math.min(255, y) * 256 + Math.min(255, x)) * 4; return d[i] * 256 + d[i + 1] + d[i + 2] / 256 - 32768; };
    // Zwischen den vier Nachbarpunkten mitteln, sonst entstehen Treppen
    return [p[0], p[1], (e(x, y) * (1 - u) + e(x + 1, y) * u) * (1 - w) + (e(x, y + 1) * (1 - u) + e(x + 1, y + 1) * u) * w] as [number, number, number];
  }));
}
