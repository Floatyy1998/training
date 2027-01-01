// 3D-Welt, Berghänge: zeichnet die Felsbrocken und Schneereste aus worldhangstreu.ts. Alles in einem Aufruf (BatchedMesh), drei Feinheiten je Form, gewählt nach der Größe im Bild.
// Formen und Fotos: sechs Fotoscans von Poly Haven (CC0), in Blender verkleinert und gebacken (public/world/hang/quellen.json). Die Farbe kommt vom Gestein der Gegend, wie am Hang selbst
import { BatchedMesh, BufferAttribute, BufferGeometry, Color, Matrix4, MeshLambertMaterial, MeshStandardMaterial, Quaternion, SRGBColorSpace, Vector2, Vector3, type Camera, type Object3D, type WebGLRenderer } from 'three';
import { Bildlader } from './bildlader';
import { weltdatei } from './weltquelle.ts';
import { entpacke } from './entpacken.ts';
import { BERGBODEN } from './worldbergboden.ts';
import { BROCKEN, SCHNEE } from './worldhangstreu.ts';
import type { Tier } from './worldtier';

/** Netze aus brocken.bin: je Form drei Feinheiten hintereinander */
export function brockenNetze(b: ArrayBuffer): { pos: Float32Array; norm: Float32Array; uv: Float32Array; idx: Uint16Array }[] {
  const kopf = new Uint32Array(b, 0, 37), aus: { pos: Float32Array; norm: Float32Array; uv: Float32Array; idx: Uint16Array }[] = []; let o = 148; const auf4 = (v: number) => v + 3 & ~3;
  for (let k = 0; k < kopf[0]; k++) { const V = kopf[1 + k * 2], I = kopf[2 + k * 2], p = new Int16Array(b, o, V * 3); o += auf4(V * 6); const n = new Int8Array(b, o, V * 4); o += V * 4; const u = new Uint16Array(b, o, V * 2); o += V * 4; const i = new Uint16Array(b, o, I); o += auf4(I * 2);
    aus.push({ pos: Float32Array.from(p, v => v / 16000), norm: Float32Array.from({ length: V * 3 }, (_, q) => n[(q / 3 | 0) * 4 + q % 3] / 127), uv: Float32Array.from(u, v => v / 65535), idx: i.slice() }); }
  return aus;
}
/** Schneerest: flacher Buckel mit unruhigem Rand. fein: Punkte im Kreis und Ringe */
export function schneeform(n: number, ringe: number): { pos: Float32Array; norm: Float32Array; uv: Float32Array; idx: Uint16Array } {
  const pos = [0, .13, 0], norm = [0, 1, 0], uv = [.88, .3], idx: number[] = [];
  for (let r = 1; r <= ringe; r++) for (let a = 0; a < n; a++) { const w = a / n * Math.PI * 2, q = r / ringe, weit = .5 * q * (1 + .22 * Math.sin(w * 2 + 1) + .14 * Math.sin(w * 3 + 4) + .1 * Math.sin(w * 5)), x = Math.cos(w) * weit, z = Math.sin(w) * weit * .62, h = r === ringe ? -.06 : .13 * (1 - q ** 2.4); pos.push(x, h, z); const k = q * .55, l = Math.hypot(k, 1); norm.push(Math.cos(w) * k / l, 1 / l, Math.sin(w) * k / l); uv.push(.88 + x * .06, .3 + z * .12); }
  for (let r = 0; r < ringe; r++) for (let a = 0; a < n; a++) { const b = (a + 1) % n, i = (k: number, q: number) => k ? 1 + (k - 1) * n + q : 0; idx.push(i(r, a), i(r + 1, b), i(r + 1, a)); if (r) idx.push(i(r, a), i(r, b), i(r + 1, b)); }
  return { pos: Float32Array.from(pos), norm: Float32Array.from(norm), uv: Float32Array.from(uv), idx: Uint16Array.from(idx) };
}

/** Anteil am Bild (Größe durch Entfernung), ab dem die feine, die mittlere und die grobe Form gilt. Darunter ist nichts zu sehen */
const FEIN: Record<Tier, [number, number, number]> = { 0: [.2, .05, .009], 1: [.1, .03, .006], 2: [.06, .018, .004], 3: [.04, .012, .003] };
export type Hangschau = { /** Brocken einer Kachel zeigen. Rückgabe nimmt sie wieder weg */ kachel: (b: Float32Array) => () => void; free: () => void };

export function hangschau(gl: WebGLRenderer, tier: Tier, buehne: Object3D, base = weltdatei('world/hang/')): Hangschau {
  if (!BERGBODEN.an) return { kachel: () => () => { /* hier liegt nichts */ }, free: () => { /* nichts geladen */ } };
  const B = new Bildlader(), ani = Math.min(4, gl.capabilities.getMaxAnisotropy()), map = B.load(base + 'brocken_c.webp'); map.colorSpace = SRGBColorSpace; map.anisotropy = ani;
  const norm = tier > 1 ? B.load(base + 'brocken_n.webp') : null, mat = norm ? new MeshStandardMaterial({ map, normalMap: norm, normalScale: new Vector2(1, 1), roughness: .93 }) : new MeshLambertMaterial({ map }); mat.name = 'hang-brocken';
  // Der Atlas ist auf 0,36 gemittelt, das Gestein der Gegend gibt den Ton
  const f = BERGBODEN.U.uBergF.value, stein = new Color(f.x / .36, f.y / .36, f.z / .36), weiss = new Color(2.05, 2.15, 2.3), ton = new Color();
  let batch: BatchedMesh | null = null, tot = false, platz = 512; const gid: number[] = [], offen = new Set<{ b: Float32Array; ids: number[] | null }>(), ort = new Map<number, [number, number, number, number, number]>(), M = new Matrix4(), Q = new Quaternion(), D = new Quaternion(), AUF = new Vector3(0, 1, 0), N = new Vector3(), O = new Vector3(), G = new Vector3(), zuletzt = new Vector3(1e9, 0, 0), auge = new Vector3(); let frisch = true;
  const stufe = (c: Camera) => { auge.setFromMatrixPosition(c.matrixWorld); if (!frisch && auge.distanceToSquared(zuletzt) < 9) return; zuletzt.copy(auge); frisch = false; const [a, b, z] = FEIN[tier]; for (const [id, [x, y, w, s, art]] of ort) { const k = s / Math.max(1, Math.hypot(x - auge.x, y - auge.y, w - auge.z)), da = k > z; batch!.setVisibleAt(id, da); if (da) batch!.setGeometryIdAt(id, gid[art * 3 + (k > a ? 0 : k > b ? 1 : 2)]); } };
  const legen = (e: { b: Float32Array; ids: number[] | null }) => { const l = e.b, n = l.length / BROCKEN; e.ids = []; if (ort.size + n > platz) batch!.setInstanceCount(platz = Math.ceil((ort.size + n) * 1.5));
    for (let i = 0; i < l.length; i += BROCKEN) { const s = l[i + 3], art = l[i + 5], t = l[i + 9]; /* Schnee schmiegt sich ganz an den Hang, Blöcke nur halb */ N.set(l[i + 6], l[i + 7], l[i + 8]); if (art !== SCHNEE) N.lerp(AUF, .45).normalize(); Q.setFromUnitVectors(AUF, N).multiply(D.setFromAxisAngle(AUF, l[i + 4])); const id = batch!.addInstance(gid[art * 3 + 2]); batch!.setMatrixAt(id, M.compose(O.set(l[i], l[i + 1], l[i + 2]), Q, G.set(s, art === SCHNEE ? s * (.6 + .5 * t) : s * (.85 + .4 * t), s))); batch!.setColorAt(id, art === SCHNEE ? weiss : ton.copy(stein).multiplyScalar(.8 + .42 * t)); batch!.setVisibleAt(id, false); ort.set(id, [l[i], l[i + 1], l[i + 2], s, art]); e.ids.push(id); } frisch = true; };
  void fetch(base + 'brocken.bin').then(r => { if (!r.ok) throw new Error('brocken.bin ' + r.status); return r.arrayBuffer(); }).then(entpacke).then(b => { if (tot) return; const formen = [...brockenNetze(b), schneeform(18, 4), schneeform(12, 3), schneeform(8, 2)], V = formen.reduce((s, q) => s + q.pos.length / 3, 0), I = formen.reduce((s, q) => s + q.idx.length, 0);
    batch = new BatchedMesh(platz, V, I, mat); batch.name = 'Felsbrocken'; batch.sortObjects = false; batch.frustumCulled = false; batch.castShadow = tier > 0; batch.receiveShadow = tier > 0;
    for (const q of formen) { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(q.pos, 3)); g.setAttribute('normal', new BufferAttribute(q.norm, 3)); g.setAttribute('uv', new BufferAttribute(q.uv, 2)); g.setIndex(new BufferAttribute(q.idx, 1)); gid.push(batch.addGeometry(g)); g.dispose(); }
    const vor = batch.onBeforeRender; batch.onBeforeRender = function (r, s, c, g, m, x) { stufe(c); vor.call(this, r, s, c, g, m, x); };
    buehne.add(batch); for (const e of offen) legen(e); }).catch(e => console.warn('Felsbrocken', e));
  return { kachel: b => { if (!b.length) return () => { /* leer */ }; const e = { b, ids: null as number[] | null }; offen.add(e); if (batch) legen(e); return () => { offen.delete(e); if (batch && !tot && e.ids) for (const id of e.ids) { batch.deleteInstance(id); ort.delete(id); } e.ids = null; }; },
    free: () => { tot = true; offen.clear(); ort.clear(); batch?.removeFromParent(); batch?.dispose(); mat.dispose(); map.dispose(); norm?.dispose(); } };
}
