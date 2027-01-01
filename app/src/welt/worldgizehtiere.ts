// 3D-Welt: Kamele und Pferde mit festem Platz auf dem Plateau von Gizeh, dazu eine Karawane am Aussichtspunkt. Plätze stehen in worldgizeh.ts,
// dort stellt der Faden der Kacheln die Leute daneben. Die Modelle sind die der Weidetiere (tiere.ts).
import { BufferAttribute, BufferGeometry, Group, InstancedMesh, Matrix4, MeshBasicMaterial, Vector3 } from 'three';
import type { Frame } from './worldgeo';
import { KARAWANE, ortVon, TIERE, tierPlatz } from './worldgizeh';
import { ladeTier, type Herde, type HerdenTier } from './tiere/tiere.ts';
import type { Zustand } from './tiere/tierleib';
import type { Tier as Stufe } from './worldtier';

const ZAHL: Record<Stufe, number> = { 0: 7, 1: 16, 2: 30, 3: 46 }, WEIT: Record<Stufe, number> = { 0: 110, 1: 190, 2: 280, 3: 400 };
type Platz = { art: 'dromedar' | 'pferd'; x: number; z: number; yaw: number; liegt: boolean; nr: number; /** Meter auf der Runde der Karawane, -1: steht */ zug: number };
type Los = { t: HerdenTier; p: Platz; weg: boolean; dauer: number; tun: Zustand };

/** Weicher Bodenschatten für die Stufen 0 und 1, in denen Tiere keinen eigenen werfen */
function fleck() {
  const n = 16, pos = [0, 0, 0], col = [0, 0, 0, 1], idx: number[] = []; [[.45, .8], [.75, .3], [1, 0]].forEach(([r, a], k) => { for (let i = 0; i < n; i++) { const w = i / n * Math.PI * 2, h = 1 + k * n + i, j = 1 + k * n + (i + 1) % n; pos.push(Math.sin(w) * r, 0, Math.cos(w) * r); col.push(0, 0, 0, a); if (!k) idx.push(0, h, j); else idx.push(h - n, h, j - n, h, j, j - n); } });
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('color', new BufferAttribute(new Float32Array(col), 4)); g.setIndex(idx); return g;
}

export function gizehTiere(o: { tier: Stufe; F: Frame; /** Höhe, auf der ein Tier steht */ boden: (x: number, z: number) => number; /** Steht der Boden dort schon? */ bereit: (x: number, z: number) => boolean; /** Abstand zur Strecke, null: weiter als r */ strecke: (x: number, z: number, r: number) => number | null; halb: number; im: (x: number, z: number) => boolean }) {
  const group = new Group(); group.name = 'gizehtiere'; let tier = o.tier, tot = false, bild = 0, takt = 0; const plaetze: Platz[] = [], herden = new Map<string, Herde | null>(), los: Los[] = [], frei = new Map<string, HerdenTier[]>(), auge = new Vector3();
  TIERE.forEach((g, k) => { for (let i = 0; i < g[2]; i++) { const p = tierPlatz(g, i), [x, z] = ortVon(o.F, p.x, p.z), d = o.strecke(x, z, o.halb + 3); if (d !== null && d < o.halb + 2) continue; plaetze.push({ art: g[5] ? 'pferd' : 'dromedar', x, z, yaw: p.yaw, liegt: p.liegt && !g[5], nr: k * 16 + i, zug: -1 }); } });
  // Die Runde der Karawane als gleichmäßige Punkte
  const R = KARAWANE.map(([a, b]) => ortVon(o.F, a, b)), rund: [number, number][] = [], cat = (a: number, b: number, c: number, d: number, t: number) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  for (let i = 0; i < R.length; i++) for (let k = 0; k < 40; k++) { const q = [-1, 0, 1, 2].map(e => R[(i + e + R.length) % R.length]), t = k / 40; rund.push([cat(q[0][0], q[1][0], q[2][0], q[3][0], t), cat(q[0][1], q[1][1], q[2][1], q[3][1], t)]); }
  const weg = [0]; for (let i = 1; i <= rund.length; i++) { const a = rund[i - 1], b = rund[i % rund.length]; weg.push(weg[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1])); } const runde = weg[rund.length]; let gang = 0;
  const auf = (s: number) => { s = ((s % runde) + runde) % runde; let a = 0, b = rund.length; while (b - a > 1) { const m = a + b >> 1; if (weg[m] <= s) a = m; else b = m; } const f = (s - weg[a]) / Math.max(.01, weg[a + 1] - weg[a]), p = rund[a], q = rund[(a + 1) % rund.length]; return { x: p[0] + (q[0] - p[0]) * f, z: p[1] + (q[1] - p[1]) * f, yaw: Math.atan2(q[0] - p[0], q[1] - p[1]) }; };
  if (tier) for (let i = 0; i < 5; i++) { const p = auf(-i * 4.4); plaetze.push({ art: 'dromedar', ...p, liegt: false, nr: 400 + i, zug: i * 4.4 }); }
  const CAP = 50, schatten = new InstancedMesh(fleck(), new MeshBasicMaterial({ color: '#000000', vertexColors: true, transparent: true, opacity: .36, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), CAP), M = new Matrix4(), quer = new Vector3(), hoch = new Vector3(), laengs = new Vector3(); schatten.frustumCulled = false; schatten.renderOrder = 1; schatten.count = 0; group.add(schatten);
  const hole = (art: 'dromedar' | 'pferd') => { if (herden.has(art)) return herden.get(art); herden.set(art, null); ladeTier(art, tier).then(a => { if (tot) return; const h = a.herde(ZAHL[3], tier); herden.set(art, h); group.add(h.group); }, e => { console.warn('Tier', art, e); }); return null; };
  function wahl(ich: Vector3) {
    const nah = plaetze.map(p => ({ p, d: Math.hypot(p.x - ich.x, p.z - ich.z) })).filter(q => q.d < WEIT[tier]).sort((a, b) => a.d - b.d).slice(0, ZAHL[tier]);
    for (const l of los) l.weg = !nah.some(q => q.p === l.p);
    for (const { p } of nah) { if (los.some(l => l.p === p) || !o.bereit(p.x, p.z) || !o.im(p.x, p.z)) continue; const h = hole(p.art); if (!h) continue; const alt = frei.get(p.art)?.pop(), t = alt ?? h.neu({ seed: p.nr * 7 + 3, groesse: p.art === 'pferd' ? 1 : .95 + (p.nr * .37 % 1) * .13, zubehoer: p.art === 'pferd' ? ['halfter'] : ['halfter', 'decke'] }); if (!t) continue;
      const L = t.leib; L.x = p.x; L.z = p.z; L.yaw = p.yaw; L.boden = o.boden; L.y = o.boden(p.x, p.z); L.neu(); t.an = true; t.fade = 0; los.push({ t, p, weg: false, dauer: 3 + p.nr % 7, tun: p.liegt ? 'Liegen' : 'Stehen' }); }
  }
  return {
    group,
    update(dt: number, ich: Vector3, kamera: Vector3) {
      bild++; auge.copy(ich); if ((takt -= dt) <= 0) { takt = .7; wahl(ich); } gang += Math.min(dt, .1) * .95; let n = 0;
      for (let i = los.length - 1; i >= 0; i--) { const l = los[i], { t, p } = l, L = t.leib; t.fade = l.weg ? t.fade - dt * 1.5 : Math.min(1, t.fade + dt * 1.2); if (l.weg && t.fade <= 0) { t.an = false; los.splice(i, 1); const f = frei.get(p.art); if (f) f.push(t); else frei.set(p.art, [t]); continue; }
        if (p.zug >= 0) { const q = auf(gang - p.zug); p.x = L.x = q.x; p.z = L.z = q.z; p.yaw = L.yaw = q.yaw; L.y = o.boden(q.x, q.z); L.update(dt, .95, undefined); }
        else { if (!p.liegt && (l.dauer -= dt) < 0) { l.dauer = 4 + (bild * 7 + p.nr * 13) % 9; l.tun = l.tun === 'Stehen' ? 'Umsehen' : 'Stehen'; } const d = Math.hypot(L.x - kamera.x, L.z - kamera.z), jedes = d < 40 ? 1 : d < 100 ? 2 : 4; if ((bild + p.nr) % jedes === 0 || t.fade < .2) L.update(Math.min(dt * jedes, .12), 0, l.tun); }
        if (tier < 2 && n < CAP) { const k = Math.max(.05, t.fade), a = (p.art === 'pferd' ? 1.35 : 1.75) * k, b = a * (l.tun === 'Liegen' ? .62 : .46), s = Math.sin(L.yaw), c = Math.cos(L.yaw), v = o.boden(L.x + s * a, L.z + c * a), h = o.boden(L.x - s * a, L.z - c * a), li = o.boden(L.x + c * b, L.z - s * b), re = o.boden(L.x - c * b, L.z + s * b); quer.set(c * b, (li - re) / 2, -s * b); laengs.set(s * a, (v - h) / 2, c * a); hoch.crossVectors(laengs, quer).normalize(); schatten.setMatrixAt(n++, M.makeBasis(quer, hoch, laengs).setPosition(L.x, (v + h + li + re) / 4 + .03, L.z)); } }
      schatten.count = n; schatten.visible = n > 0; if (n) schatten.instanceMatrix.needsUpdate = true; for (const h of herden.values()) h?.zeichnen(kamera);
    },
    set(q: { tier: Stufe }) { tier = q.tier; for (const h of herden.values()) h?.set({ tier }); },
    stats: () => ({ tiere: los.length, dreiecke: [...herden.values()].reduce((s, h) => s + (h?.stats().dreiecke ?? 0), 0) }),
    dispose() { tot = true; schatten.geometry.dispose(); (schatten.material as MeshBasicMaterial).dispose(); schatten.dispose(); for (const h of herden.values()) h?.dispose(); herden.clear(); los.length = 0; group.removeFromParent(); },
  };
}
