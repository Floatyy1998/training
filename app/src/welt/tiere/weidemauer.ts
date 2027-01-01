// Trockenmauern der Andenhirten (Pircas): lose geschichtete Feldsteine als runder Pferch oder als Feldmauer hinter der Herde. Gebaut aus kurzen Stücken, die dem Gelände folgen.
// Das Modell kommt aus scripts/blender/hirtenmauer.py. Die Rechnung (mauerPlan) ist ohne Bild prüfbar, dieselbe Stelle bringt immer dieselbe Mauer
import { weltdatei } from '../weltquelle.ts';
import { BufferGeometry, Color, Group, InstancedMesh, LinearFilter, LinearMipmapLinearFilter, Matrix4, Mesh, MeshLambertMaterial, MeshStandardMaterial, SRGBColorSpace, Texture, Vector2, Vector3 } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { Tier as Stufe } from '../worldtier';
import { hole } from '../adresse.ts';

/** Ein Mauerstück: Mitte am Boden, Richtung, Steigung entlang der Mauer. Das Ende fällt in Laufrichtung ab */
export type Stein = { x: number; y: number; z: number; yaw: number; steig: number; art: 'a' | 'b' | 'ende'; ton: number };
export type Ort = { boden: (x: number, z: number) => number; frei: (x: number, z: number, r: number) => boolean; /** Abstand zur eigenen Strecke */ abstand: (x: number, z: number) => number; /** halbe Breite der eigenen Strecke */ half: number };
/** Abstand der Stücke, halbe Länge und halbe Dicke in m */
export const SCHRITT = 2.3, HALB = 1.25, DICK = .36;
const FREI = 3.2;

/** Mauer um eine Stelle legen. pferch: Rund mit Eingang, sonst eine sanft geschwungene Feldmauer entlang (rx, rz). Stücke, die im Weg stünden, fallen weg, daneben ist die Mauer verfallen */
export function mauerPlan(o: Ort, cx: number, cz: number, rx: number, rz: number, pferch: boolean, rnd: () => number): Stein[] {
  const p: { x: number; z: number; yaw: number }[] = [];
  if (pferch) { const r = 5.5 + rnd() * 3, n = Math.round(Math.PI * 2 * r / SCHRITT), a0 = rnd() * 6.283, offen = 2 + (rnd() < .4 ? 1 : 0), ei = .82 + rnd() * .3; for (let i = 0; i < n; i++) { const w = a0 + i / n * Math.PI * 2, x = cx + Math.cos(w) * r, z = cz + Math.sin(w) * r * ei; p.push({ x, z, yaw: Math.atan2(-Math.cos(w) * ei, -Math.sin(w)) }); } for (let i = 0; i < offen; i++) p.pop(); }
  else { const n = 7 + Math.floor(rnd() * 7), krumm = (rnd() - .5) * .05, l = Math.hypot(rx, rz) || 1; let w = Math.atan2(rz, rx) - krumm * n / 2, x = cx - rx / l * n * SCHRITT / 2, z = cz - rz / l * n * SCHRITT / 2; for (let i = 0; i < n; i++) { w += krumm + Math.sin(i * 1.7 + cx) * .035; x += Math.cos(w) * SCHRITT / 2; z += Math.sin(w) * SCHRITT / 2; p.push({ x, z, yaw: Math.atan2(-Math.sin(w), Math.cos(w)) }); x += Math.cos(w) * SCHRITT / 2; z += Math.sin(w) * SCHRITT / 2; } }
  // yaw dreht um die Hochachse: Laufrichtung der Mauer ist (cos yaw, -sin yaw)
  const roh = p.map(q => { const c = Math.cos(q.yaw), s = -Math.sin(q.yaw), a = o.boden(q.x + c * 1.15, q.z + s * 1.15), b = o.boden(q.x - c * 1.15, q.z - s * 1.15), li = o.boden(q.x - s * DICK, q.z + c * DICK), re = o.boden(q.x + s * DICK, q.z - c * DICK), steig = (a - b) / 2.3;
    const gut = Math.abs(steig) < .42 && Math.abs(li - re) / (2 * DICK) < .6 && [-1.25, 0, 1.25].every(d => o.abstand(q.x + c * d, q.z + s * d) > o.half + FREI && o.frei(q.x + c * d, q.z + s * d, .7)); return { ...q, steig, y: Math.min((a + b) / 2, li, re), gut }; });
  const n = roh.length, da = (i: number) => roh[i]?.gut ?? false, out: Stein[] = [];
  for (let i = 0; i < n; i++) { const q = roh[i], vor = da(i - 1), nach = da(i + 1); if (!q.gut || !vor && !nach) continue; const ende = !vor || !nach, um = ende && !vor; out.push({ x: q.x, y: q.y, z: q.z, yaw: um ? q.yaw + Math.PI : q.yaw + (ende ? 0 : rnd() < .5 ? 0 : Math.PI), steig: q.steig, art: ende ? 'ende' : rnd() < .5 ? 'a' : 'b', ton: rnd() }); const e = out[out.length - 1]; if (Math.abs(e.yaw - q.yaw) > 1) e.steig = -q.steig; }
  return out.length < 4 ? [] : out;
}
/** Steht (x, z) näher als r an einer der Mauern? */
export function anMauer(m: readonly Stein[], x: number, z: number, r: number): boolean { for (const s of m) { const dx = x - s.x, dz = z - s.z; if (dx * dx + dz * dz > (HALB + r + .5) ** 2) continue; const c = Math.cos(s.yaw), n = -Math.sin(s.yaw), l = Math.max(-HALB, Math.min(HALB, dx * c + dz * n)); if (Math.hypot(dx - c * l, dz - n * l) < DICK + r) return true; } return false; }

type Modell = { netze: Map<string, BufferGeometry>; farbe: Texture; normal: Texture | null };
const DIR = weltdatei('models/tiere/'); const lager = new Map<boolean, Promise<Modell>>();
async function bild(name: string, srgb: boolean, halb: boolean): Promise<Texture> { const b = await (await hole(DIR + name)).blob(), i = await createImageBitmap(b, { colorSpaceConversion: 'none', ...(halb ? { resizeWidth: 512, resizeHeight: 512, resizeQuality: 'high' as const } : {}) }), t = new Texture(i); t.flipY = false; t.generateMipmaps = true; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.anisotropy = halb ? 2 : 8; if (srgb) t.colorSpace = SRGBColorSpace; t.needsUpdate = true; return t; }
const lade = (halb: boolean) => { let m = lager.get(halb); if (!m) lager.set(halb, m = Promise.all([new GLTFLoader().loadAsync(DIR + 'pirca.glb'), bild('pirca.webp', true, halb), halb ? null : bild('pirca-normal.webp', false, false)]).then(([g, farbe, normal]) => { const netze = new Map<string, BufferGeometry>(); g.scene.traverse(o => { const q = o as Mesh; if (q.isMesh) netze.set(q.name, q.geometry); }); return { netze, farbe, normal }; })); return m; };

/** Zeichnet alle gerade sichtbaren Mauern mit wenigen Aufrufen */
export function mauern(stufe: Stufe) {
  const group = new Group(), teile = new Map<string, InstancedMesh>(), M = new Matrix4(), X = new Vector3(), Y = new Vector3(), Z = new Vector3(), F = new Color(); group.name = 'hirtenmauern'; let tier = stufe, tot = false, modell: Modell | null = null, stoff: MeshStandardMaterial | MeshLambertMaterial | null = null, liste: readonly Stein[] = [], holt = false, tris = 0; const CAP = 64;
  function machStoff() { stoff?.dispose(); const m = modell!; stoff = tier > 0 && m.normal ? new MeshStandardMaterial({ map: m.farbe, normalMap: m.normal, normalScale: new Vector2(1.1, 1.1), roughness: .96, metalness: 0 }) : new MeshLambertMaterial({ map: m.farbe }); for (const t of teile.values()) t.material = stoff; }
  function teil(k: string): InstancedMesh | null { let t = teile.get(k); if (!t) { const g = modell!.netze.get(k); if (!g || !stoff) return null; t = new InstancedMesh(g, stoff, CAP); t.frustumCulled = false; t.count = 0; t.receiveShadow = true; t.setColorAt(0, F.set('#fff')); teile.set(k, t); group.add(t); } return t; }
  return {
    group,
    set(neu: readonly Stein[]) { liste = neu; if (liste.length && !modell && !holt) { holt = true; lade(tier === 0).then(m => { if (tot) return; modell = m; machStoff(); }).catch(() => { /* ohne Modell eben ohne Mauern */ }); } },
    zeichnen(kamera: Vector3) {
      if (!modell) return; const n = new Map<string, number>(); tris = 0; const nah = tier === 3 ? 26 : tier === 2 ? 16 : 0, mittel = tier === 3 ? 90 : tier === 2 ? 60 : tier === 1 ? 32 : 14;
      for (const s of liste) { const d = Math.hypot(s.x - kamera.x, s.z - kamera.z), k = `${s.art}_${d < nah ? 'nah' : d < mittel ? 'mittel' : 'fern'}`, t = teil(k), i = n.get(k) ?? 0; if (!t || i >= CAP) continue; const c = Math.cos(s.yaw), q = -Math.sin(s.yaw); X.set(c, s.steig, q); Y.set(0, 1, 0); Z.set(-q, 0, c); t.setMatrixAt(i, M.makeBasis(X, Y, Z).setPosition(s.x, s.y, s.z)); t.setColorAt(i, F.setRGB(.86 + s.ton * .2, .86 + s.ton * .17, .85 + s.ton * .13)); n.set(k, i + 1); }
      for (const [k, t] of teile) { const i = n.get(k) ?? 0; t.count = i; t.visible = i > 0; t.castShadow = tier > 1 && !k.endsWith('fern'); if (i) { t.instanceMatrix.needsUpdate = true; if (t.instanceColor) t.instanceColor.needsUpdate = true; tris += i * (t.geometry.index?.count ?? 0) / 3; } }
    },
    setTier(t: Stufe) { const neu = (t === 0) !== (tier === 0); tier = t; if (modell && neu) lade(t === 0).then(m => { if (tot || tier !== t) return; modell = m; machStoff(); }).catch(() => { /* bleibt beim alten Bild */ }); },
    stats: () => ({ stuecke: liste.length, dreiecke: tris, aufrufe: [...teile.values()].filter(t => t.visible).length }),
    dispose() { tot = true; for (const t of teile.values()) t.dispose(); stoff?.dispose(); teile.clear(); group.removeFromParent(); },
  };
}
