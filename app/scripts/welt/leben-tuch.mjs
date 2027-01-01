// Welche Bildpunkte einer Figur Oberteil und welche Hose oder Rock sind, damit die Welt jedem Menschen eigene Farben geben kann.
// Aufruf: node scripts/welt/leben-tuch.mjs [Vorschauordner] [fa01,ma06]   schreibt public/models/leben/<id>.t.webp (Rot Oberteil, Grün Hose) und die mittlere Helligkeit beider in leute.json (tuch)
import { readFileSync, renameSync, writeFileSync } from 'node:fs';
import sharp from 'sharp';

const O = 'public/models/leben/', [schau, nur] = process.argv.slice(2), text = readFileSync(O + 'leute.json', 'utf8'), buch = JSON.parse(text);
const LIN = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
const hell = c => .2126 * c[0] + .7152 * c[1] + .0722 * c[2], srgb = c => Math.round(255 * (c <= .0031308 ? c * 12.92 : 1.055 * Math.min(1, c) ** (1 / 2.4) - .055));
const satt = c => { const m = Math.max(...c); return m < 1e-4 ? 0 : (m - Math.min(...c)) / m; };

/** Je Figur in Metern: Saum des Oberteils, bis hierhin hinab reicht die Hose. nicht: gehört trotz der Höhe nicht dazu (Hemd unter der Jacke). eins: Oben und Unten sind ein Anzug und bekommen eine Farbe. kopf: Kapuze zählt mit. hals: so weit unter dem Scheitel endet das Oberteil (Kinder). tuch: Mantel und Kopftuch statt Oberteil und Hose. lang: lange Ärmel, Haut gibt es nur an Händen und Hals. haut: so ähnlich muss die Farbe der Haut sein */
const WIE = {
  fa01: { saum: .92, bein: .07 }, fa04: { saum: 1.03, hose: .92, bein: .38, lang: true }, fa05: { saum: .95, bein: .08, lang: true, haut: .03, nicht: c => c[2] > c[0] * 1.15 && hell(c) > .2 }, fa08: { saum: .92, bein: .11 }, fa13: { saum: 1.01, hose: .93, bein: .07, nicht: (c, y) => y > .9 && y < 1.03 && hell(c) < .03 }, fa17: { saum: .93, bein: .06 },
  fb03: { saum: .92, bein: .42, eins: true, lang: true }, fa06: { tuch: true }, ma01: { saum: .91, bein: .46 }, ma03: { saum: .8, bein: .07, lang: true, nicht: c => c[0] > c[1] * 2.4 }, ma06: { saum: .89, bein: .08, lang: true }, ma08: { saum: .885, bein: .08, lang: true },
  ma12: { saum: .96, bein: .09, lang: true, nicht: c => hell(c) > .42 && satt(c) < .2 }, ma14: { saum: .99, hose: .94, bein: .08, lang: true }, ma15: { saum: .57, bein: .1, eins: true, lang: true }, ma18: { saum: .92, bein: .1, kopf: true, lang: true }, mb05: { saum: .8, bein: .07, eins: true, lang: true, nicht: c => c[2] > c[1] * 1.5 },
  mb02: { saum: .81, bein: .07, eins: true, lang: true, nicht: c => hell(c) > .25 }, mb06: { saum: .98, hose: .93, bein: .08, lang: true }, fb01: { saum: .84, bein: .08, eins: true, lang: true, nicht: c => hell(c) > .25 }, fa03: { saum: .81, bein: .05, nicht: (c, y) => y > .84 && c[2] < c[1] * 1.6 }, fa11: { saum: 1.1, bein: .6, eins: true, lang: true }, fp02: { saum: .87, bein: .72 }, fa02: { saum: .945, bein: .49, lang: true, nicht: (c, y) => y > 1.25 && c[2] > c[0] * 1.05 }, fa14: { saum: .89, bein: .21, lang: true },
  ma04: { saum: .9, bein: .14, lang: true, nicht: (c, y) => y > .95 && satt(c) > .45 && hell(c) > .05 || y > 1.47 && satt(c) > .25 }, ma07: { saum: .855, bein: .09, lang: true, nicht: (c, y) => y > .9 && c[0] > c[1] * 1.8 }, ma09: { saum: .875, bein: .09 }, ma10: { saum: .915, bein: .09, lang: true, nicht: c => hell(c) > .4 && satt(c) < .2 }, ma17: { saum: .88, bein: .09, lang: true },
  sf02: { saum: .97, bein: .07 }, ok01: { saum: .72, bein: .08, lang: true, hals: .215 }, ek01: { saum: .72, bein: .08, lang: true, hals: .215 }, ek02: { saum: .74, bein: .08, lang: true, nicht: (c, y) => y > .8 && satt(c) < .25 && hell(c) > .45, hals: .215 }, ak01: { saum: .67, bein: .33, hals: .215 }, ok03: { saum: .4, bein: .07, lang: true, eins: true, nicht: c => c[0] > c[1] * 1.8 },
};

function lade(id) {
  const b = readFileSync(O + id + '.bin'), n = b.readUInt32LE(0), kopf = JSON.parse(b.subarray(4, 4 + n).toString()), at = b.byteOffset + 4 + n, B = b.buffer.slice(at, b.byteOffset + b.length), l = kopf.lod.nah;
  return { l, pos: new Float32Array(B, l.pos[0], l.v * 3), uv: new Uint16Array(B, l.uv[0], l.v * 2), idx: new Uint16Array(B, l.idx[0], l.t * 3) };
}
/** Füllt ein Dreieck: ruft f(x, y, w0, w1, w2) für jeden Punkt darin */
function fuelle(b, h, [x0, y0, x1, y1, x2, y2], f, rand = .02) {
  const d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (Math.abs(d) < 1e-9) return;
  for (let y = Math.max(0, Math.floor(Math.min(y0, y1, y2))); y <= Math.min(h - 1, Math.ceil(Math.max(y0, y1, y2))); y++) for (let x = Math.max(0, Math.floor(Math.min(x0, x1, x2))); x <= Math.min(b - 1, Math.ceil(Math.max(x0, x1, x2))); x++) {
    const w1 = ((x + .5 - x0) * (y2 - y0) - (x2 - x0) * (y + .5 - y0)) / d, w2 = ((x1 - x0) * (y + .5 - y0) - (x + .5 - x0) * (y1 - y0)) / d; if (w1 >= -rand && w2 >= -rand && w1 + w2 <= 1 + rand) f(x, y, 1 - w1 - w2, w1, w2); }
}
const mitte = l => { const s = [...l].sort((a, b) => a - b); return s.length ? s[s.length >> 1] : 0; }, mitten = l => [0, 1, 2].map(k => mitte(l.map(q => q[k])));
const ton = c => { const s = c[0] + c[1] + c[2] + 1e-5; return [c[0] / s, c[1] / s, Math.log(hell(c) + .004) * .11]; }, weit = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** Farbe wie im Schatter von worldlife.ts */
const gefaerbt = (c, neu, h) => { const t = Math.min(1, Math.max(0, (hell(neu) - .08) / .5)), k = Math.min(1.9, (hell(c) / h) ** (.85 - .5 * t * t * (3 - 2 * t))) /* helle Stoffe zeigen weniger Zeichnung */; return neu.map(q => Math.min(.86, q * k)); };
const PROBE = [null, [[.62, .60, .54], [.035, .05, .10]], [[.03, .06, .16], [.42, .34, .22]], [[.36, .05, .06], [.03, .03, .034]], [[.13, .30, .36], [.60, .58, .52]]];

let summe = 0, gemacht = 0;
for (const p of buch.leute) {
  const w = WIE[p.wie ?? p.id]; if (nur && !nur.split(',').includes(p.id)) continue;
  const F = lade(p.id), { data: T, info } = await sharp(O + p.id + '.webp').ensureAlpha().raw().toBuffer({ resolveWithObject: true }), W = info.width, H = info.height, punkt = i => [LIN[T[i * 4]], LIN[T[i * 4 + 1]], LIN[T[i * 4 + 2]]], h = [1, 1]; let zone = new Uint8Array(W * H);
  if (w) {
    // Wo am Körper sitzt jeder Bildpunkt? Abstand zur Mitte und Höhe
    const ort = new Float32Array(W * H * 2).fill(NaN), vor = new Float32Array(W * H), P = F.pos;
    for (let t = 0; t < F.l.t; t++) { const v = [0, 1, 2].map(k => F.idx[t * 3 + k]); fuelle(W, H, v.flatMap(i => [F.uv[i * 2] / 65535 * W, F.uv[i * 2 + 1] / 65535 * H]), (x, y, a, b, c) => { const i = y * W + x; ort[i * 2] = Math.abs(a * P[v[0] * 3] + b * P[v[1] * 3] + c * P[v[2] * 3]); vor[i] = a * P[v[0] * 3 + 2] + b * P[v[1] * 3 + 2] + c * P[v[2] * 3 + 2]; ort[i * 2 + 1] = a * P[v[0] * 3 + 1] + b * P[v[1] * 3 + 1] + c * P[v[2] * 3 + 1]; }, .06); }
    const da = []; for (let i = 0; i < W * H; i++) if (ort[i * 2] === ort[i * 2] && T[i * 4 + 3] > 127) da.push(i);
    const arm = Math.max(...P.filter((_, i) => i % 3 === 0)), haut = mitten(da.filter(i => ort[i * 2] > arm - .1).map(i => ton(punkt(i)))), kopf = Math.max(...P.filter((_, i) => i % 3 === 1)), hals = kopf - (w.hals ?? .27), nase = Math.max(...da.filter(i => ort[i * 2 + 1] > kopf - .22 && ort[i * 2] < .05).map(i => vor[i])), gesicht = i => ort[i * 2 + 1] > kopf - .25 && ort[i * 2] < .078 && vor[i] > nase - .1, wange = mitten(da.filter(i => gesicht(i) && ort[i * 2 + 1] < kopf - .1).map(i => ton(punkt(i)))), oben = [], unten = [];
    for (const i of da) { const y = ort[i * 2 + 1], c = punkt(i); const nackt = !w.lang || ort[i * 2] > arm - .19 || y > kopf - .42 && ort[i * 2] < .1; if (gesicht(i) || nackt && Math.min(weit(ton(c), haut), weit(ton(c), wange)) < (w.haut ?? (w.lang ? .07 : .055)) || w.nicht?.(c, y)) continue; if (w.tuch) { if (y > .1) (satt(c) < .32 && hell(c) > .16 ? unten : oben).push(i); continue; } if (y > hals && !w.kopf) continue; if (y > w.saum) oben.push(i); else if (y > w.bein && y < (w.hose ?? w.saum)) unten.push(i); }
    if (w.tuch) { for (const i of oben) if (ort[i * 2 + 1] < 1.52 || satt(punkt(i)) > .4) zone[i] = 1; for (const i of unten) if (ort[i * 2 + 1] > .95) zone[i] = 2; }
    else { // Am Saum entscheidet die Farbe, denn er verläuft nie ganz gerade
      const a = mitten(oben.map(i => ton(punkt(i)))), b = mitten(unten.map(i => ton(punkt(i)))); for (const [l, z] of [[oben, 1], [unten, 2]]) for (const i of l) { const t = ton(punkt(i)), nah = !w.eins && Math.abs(ort[i * 2 + 1] - w.saum) < .07 && ort[i * 2] < .3; zone[i] = nah ? weit(t, a) < weit(t, b) ? 1 : 2 : z; } }
    for (const z of [1, 2]) h[z - 1] = mitte(da.filter(i => zone[i] === z).map(i => hell(punkt(i)))); if (w.eins) h[0] = h[1] = mitte(da.filter(i => zone[i]).map(i => hell(punkt(i))));
    // Einzelne Ausreißer glätten, dann über die Ränder der Bildteile hinaus, damit verkleinerte Fassungen keinen Saum zeigen
    for (let n = 0; n < 2; n++) { const neu = zone.slice(); for (const i of da) { const x = i % W, y = i / W | 0; if (!x || !y || x > W - 2 || y > H - 2) continue; const z = [0, 0, 0]; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) z[zone[i + u + v * W]]++; if (z[zone[i]] < 4) neu[i] = z.indexOf(Math.max(...z)); } zone = neu; }
    const frei = new Uint8Array(W * H).fill(1); for (const i of da) frei[i] = 0;
    for (let n = 0; n < 5; n++) { const neu = []; for (let i = W; i < W * H - W; i++) if (frei[i]) for (const q of [i - 1, i + 1, i - W, i + W]) if (!frei[q]) { neu.push([i, zone[q]]); break; } for (const [i, z] of neu) { zone[i] = z; frei[i] = 0; } }
    const aus = Buffer.alloc(W * H * 3); for (let i = 0; i < W * H; i++) if (zone[i]) aus[i * 3 + zone[i] - 1] = 255;
    const anteil = z => Math.round(100 * da.filter(i => zone[i] === z).length / da.length); if (anteil(1) < 3 || anteil(2) < 1) throw new Error(p.id + ': kaum Stoff gefunden');
    const datei = await sharp(aus, { raw: { width: W, height: H, channels: 3 } }).resize(W / 2, H / 2).webp({ quality: 70 }).toBuffer(); summe += datei.length; writeFileSync(O + p.id + '.t.webp', datei); p.tuch = [+h[0].toFixed(4), +h[1].toFixed(4), ...(w.eins ? [1] : [])]; gemacht++;
    console.log(p.id, 'oben', anteil(1) + ' %', 'unten', anteil(2) + ' %', 'hell', h.map(q => q.toFixed(3)).join(' '), datei.length, 'Byte');
  } else delete p.tuch;
  if (schau) { // links wie gebaut, daneben vier Farbpaare
    const mw = 260, mh = 560, s = 540 / 1.95, n = w ? 5 : 1, bild = Buffer.alloc(mw * 5 * mh * 3, 200);
    for (let q = 0; q < n; q++) { const tief = new Float32Array(mw * mh).fill(-1e9); for (let t = 0; t < F.l.t; t++) { const v = [0, 1, 2].map(k => F.idx[t * 3 + k]); fuelle(mw, mh, v.flatMap(i => [mw / 2 + F.pos[i * 3] * s, mh - 8 - F.pos[i * 3 + 1] * s]), (x, y, ...g) => {
      const z = g.reduce((r, e, k) => r + e * F.pos[v[k] * 3 + 2], 0), i = y * mw + x; if (z <= tief[i]) return; const u = Math.min(W - 1, Math.max(0, g.reduce((r, e, k) => r + e * F.uv[v[k] * 2], 0) / 65535 * W | 0)), o = Math.min(H - 1, Math.max(0, g.reduce((r, e, k) => r + e * F.uv[v[k] * 2 + 1], 0) / 65535 * H | 0)), e = o * W + u; if (T[e * 4 + 3] < 128) return;
      tief[i] = z; let f = punkt(e); if (q && zone[e]) f = gefaerbt(f, PROBE[q][w.eins ? 0 : zone[e] - 1], h[zone[e] - 1]); for (let k = 0; k < 3; k++) bild[(y * mw * 5 + x + q * mw) * 3 + k] = srgb(f[k]); }); } }
    await sharp(bild, { raw: { width: mw * 5, height: mh, channels: 3 } }).png().toFile(`${schau}/${p.id}.png`); }
}
if (!gemacht) throw new Error('keine Figur gefunden');
writeFileSync(O + 'leute.json.neu', JSON.stringify(buch, null, 1) + (text.endsWith('\n') ? '\n' : '')); renameSync(O + 'leute.json.neu', O + 'leute.json');
console.log(gemacht, 'Figuren,', Math.round(summe / 1024), 'KB');
