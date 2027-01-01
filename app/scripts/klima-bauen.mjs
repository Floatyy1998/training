// Baut die Klimafelder in src/welt/klima.ts neu: node scripts/klima-bauen.mjs <CHELSA_kg0_1981-2010_V.2.1.tif>
// Quelle: https://os.zhdk.cloud.switch.ch/chelsav2/GLOBAL/climatologies/1981-2010/bio/CHELSA_kg0_1981-2010_V.2.1.tif (13 MB, CC0 1.0, https://www.envidat.ch/dataset/chelsa-climatologies). Köppen-Geiger-Klassen 1 bis 31, 120 Punkte je Grad ab 84 Grad Nord, 180 Grad West
import { readFileSync, writeFileSync } from 'node:fs'; import { createRequire } from 'node:module'; const sharp = createRequire(import.meta.url)('sharp');
const { data, info } = await sharp(process.argv[2], { limitInputPixels: false }).toColourspace('grey16').raw({ depth: 'ushort' }).toBuffer({ resolveWithObject: true }), kg = new Uint16Array(data.buffer, data.byteOffset, data.length / 2);
/** Af Am | As Aw | BWk BWh | BSk BSh | Cfa Cfb Cfc | Csa Csb Csc | Cwa Cwb Cwc | D und E */
const G = k => k < 1 || k > 31 ? -1 : k < 3 ? 1 : k < 5 ? 2 : k < 7 ? 3 : k < 9 ? 4 : k < 12 ? 0 : k < 15 ? 5 : k < 18 ? 0 : 6;
const W = 720, H = 280, px = 60; let q = new Int8Array(W * H).fill(-1);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = new Array(7).fill(0); let n = 0; for (let b = 1; b < px; b += 2) for (let a = 1; a < px; a += 2) { const k = G(kg[((y * px + b) + 480) * info.width + x * px + a]); if (k >= 0) { c[k]++; n++; } } if (n) q[y * W + x] = c.indexOf(Math.max(...c)); }
// Vier Felder weit übernimmt das Meer die nächste Küste, dahinter den letzten Wert der Zeile: So bleiben die Läufe lang
for (let r = 0; r < 4; r++) { const p = q.slice(); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (q[y * W + x] < 0) for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { const Y = y + b, X = (x + a + W) % W; if (Y >= 0 && Y < H && q[Y * W + X] >= 0) { p[y * W + x] = q[Y * W + X]; break; } } q = p; }
for (let y = 0; y < H; y++) { let l = 0; for (let x = 0; x < W; x++) if (q[y * W + x] >= 0) l = q[y * W + x]; else q[y * W + x] = l; }
let s = ''; for (let i = 0; i < q.length;) { let n = 1; while (i + n < q.length && q[i + n] === q[i]) n++; s += 'ABCDEFG'[q[i]] + (n > 1 ? n.toString(36) : ''); i += n; }
const ziel = new URL('../src/welt/klima.ts', import.meta.url), alt = readFileSync(ziel, 'utf8'), neu = alt.replace(/const FELD = [^;]*;/, () => `const FELD = ${s.match(/.{1,240}/g).map(z => `'${z}'`).join('\n  + ')};`); writeFileSync(ziel, neu); console.log(neu === alt ? 'unverändert' : 'neu geschrieben', s.length, 'Zeichen');
