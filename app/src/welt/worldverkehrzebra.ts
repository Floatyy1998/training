// Verkehr, Teil 5: gemalte Zebrastreifen an den Ampelüberwegen auf Stufe 0 und 1. Ab Stufe 2 malt worldroads.ts eigene, und die von Hand gesetzten Überwege (voll über 1) haben immer welche. Ein Zeichenaufruf für alle
import { BufferAttribute, BufferGeometry, DataTexture, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshLambertMaterial, RepeatWrapping } from 'three';
import { UEBERWEG, type Verkehrsnetz } from './worldverkehr.ts';

const HOCH = .035;
/** Ecken der Streifen (x, y, z), vier je Streifen. Sie liegen längs zur Fahrt, 45 cm breit, zwischen den Bordsteinen */
export function zebra(N: Verkehrsnetz): number[] {
  const aus: number[] = [], B = N.balken; for (let i = 0; i < N.ueberwege.length; i += UEBERWEG) { const [a, n, , takt, , voll] = N.ueberwege.subarray(i, i + UEBERWEG); if (voll > 1 || takt < 0 || n < 3) continue; let lang = 0; const o = (k: number, s: number, c: number) => B[(a + k) * 6 + s * 3 + c]; const l = Math.hypot((o(n - 1, 0, 0) + o(n - 1, 1, 0) - o(0, 0, 0) - o(0, 1, 0)) / 2, (o(n - 1, 0, 2) + o(n - 1, 1, 2) - o(0, 0, 2) - o(0, 1, 2)) / 2); lang = l;
    // Die Enden stehen schon auf dem Bordstein: dort gilt die Höhe des Nachbarn auf der Fahrbahn
    const ort = (s: number, seite: number) => { const u = Math.max(0, Math.min(1, s / lang)) * (n - 1), k = Math.min(n - 2, Math.floor(u)), t = u - k, h = (j: number) => o(Math.max(1, Math.min(n - 2, j)), seite, 1); return [o(k, seite, 0) * (1 - t) + o(k + 1, seite, 0) * t, h(k) * (1 - t) + h(k + 1) * t + HOCH, o(k, seite, 2) * (1 - t) + o(k + 1, seite, 2) * t]; };
    const m = Math.floor((lang - 1.1) / .95), rest = (lang - m * .95 + .5) / 2; for (let k = 0; k < m; k++) { const s = rest + k * .95; aus.push(...ort(s, 0), ...ort(s + .45, 0), ...ort(s + .45, 1), ...ort(s, 1)); } } return aus;
}
export function zebrabild() {
  const g = new BufferGeometry(), da = new Map<object, number[]>(); /* Abrieb: kleine Lücken in der Farbe */ const n = 64, d = new Uint8Array(n * n * 4); let r = 7; const z = () => (r = r * 16807 % 2147483647) / 2147483647, G = Array.from({ length: 17 * 17 }, z); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / 4, v = y / 4, i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j, w = (a: number, b: number) => G[a % 16 + b % 16 * 17], q = (w(i, j) * (1 - s) + w(i + 1, j) * s) * (1 - t) + (w(i, j + 1) * (1 - s) + w(i + 1, j + 1) * s) * t; const a = Math.min(1, Math.max(.25, (q + z() * .35 - .22) * 4)); d.set([205, 205, 200, Math.round(a * 235)], (y * n + x) * 4); }
  const map = new DataTexture(d, n, n); map.wrapS = map.wrapT = RepeatWrapping; map.magFilter = LinearFilter; map.minFilter = LinearMipmapLinearFilter; map.generateMipmaps = true; map.needsUpdate = true;
  const m = new MeshLambertMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), mesh = new Mesh(g, m); mesh.name = 'Verkehr-Zebra'; mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.visible = false; mesh.renderOrder = 1; let an = true, neu = false;
  return { mesh, dazu(id: object, N: Verkehrsnetz) { const l = zebra(N); if (l.length) { da.set(id, l); neu = true; } }, fort(id: object) { if (da.delete(id)) neu = true; },
    update(zeigen: boolean) { an = zeigen; if (neu) { neu = false; const P = Float32Array.from([...da.values()].flat()), k = P.length / 12, uv = new Float32Array(k * 8), nn = new Float32Array(k * 12), ix = new Uint32Array(k * 6); for (let i = 0; i < k; i++) { for (let e = 0; e < 4; e++) { nn[i * 12 + e * 3 + 1] = 1; uv[i * 8 + e * 2] = P[i * 12 + e * 3] / 2.6; uv[i * 8 + e * 2 + 1] = P[i * 12 + e * 3 + 2] / 2.6; }
          /* Vorderseite nach oben, egal wie herum der Überweg läuft */ const o = i * 12, ob = (P[o + 5] - P[o + 2]) * (P[o + 6] - P[o]) - (P[o + 3] - P[o]) * (P[o + 8] - P[o + 2]) > 0, v = i * 4; ix.set(ob ? [v, v + 1, v + 2, v, v + 2, v + 3] : [v, v + 2, v + 1, v, v + 3, v + 2], i * 6); }
        g.dispose(); g.setAttribute('position', new BufferAttribute(P, 3)); g.setAttribute('normal', new BufferAttribute(nn, 3)); g.setAttribute('uv', new BufferAttribute(uv, 2)); g.setIndex(new BufferAttribute(ix, 1)); } mesh.visible = an && da.size > 0; },
    dispose() { g.dispose(); m.dispose(); map.dispose(); } };
}
