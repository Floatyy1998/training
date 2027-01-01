// Zeichnet die kleinen Pflanzen an Häusern (hauspflanzen.ts): je Art und Stufe ein Aufruf über alle Hauszellen, ein gemeinsames Laubbild, Wind und Licht wie bei den Bäumen (flora.ts).
// Nah ein Netz mit 80 bis 230 Dreiecken, weiter weg eines mit 14 bis 60, danach nichts mehr. Geladen wird das Paket erst, wenn die erste Zelle Pflanzen bringt.
import { Color, DynamicDrawUsage, Group, InstancedMesh, Matrix4, Quaternion, Vector3, Vector4, type PerspectiveCamera } from 'three';
import type { Tier } from './worldtier';
import { kleinpaket } from './flora.ts';
import { HAUSPFLANZEN, HAUSPFLANZE_ZAHLEN as Z, kastenstuecke } from './hauspflanzen.ts';

/** nah und weit: Entfernungen in Metern. max: so viele Netze höchstens, die nächsten zuerst */
export const HAUSPFLANZEN_STUFEN: Record<Tier, { nah: number; weit: number; max: number }> = { 0: { nah: 0, weit: 25, max: 120 }, 1: { nah: 9, weit: 36, max: 260 }, 2: { nah: 15, weit: 50, max: 520 }, 3: { nah: 19, weit: 62, max: 900 } };
export type Hauspflanzen = { group: Group; /** Pflanzen einer Hauszelle, sechs Zahlen je Pflanze (Art, x, y, z, Größe, Drehung um die Hochachse; vorn ist +z) in Weltmetern */ setze(zelle: number | string, daten: Float32Array): void; weg(zelle: number | string): void; update(kamera: PerspectiveCamera): void; set(s: { tier: Tier }): void; dispose(): void; readonly stats: { stueck: number; dreiecke: number; aufrufe: number } };

const hash = (x: number, z: number) => ((Math.imul(Math.round(x * 20), 73856093) ^ Math.imul(Math.round(z * 20), 19349663)) >>> 8 & 1023) / 1023;
export function hauspflanzen(o: { tier: Tier }): Hauspflanzen {
  let tier = o.tier, paket: Awaited<ReturnType<typeof kleinpaket>> | null = null, laedt = 0, tot = false, neu = true; const group = new Group(), zellen = new Map<number | string, { d: Float32Array; x: number; z: number; r: number }>(), netze = new Map<string, InstancedMesh>(), wo = new Vector3(1e9, 0, 0);
  const weiter: [Vector4, Vector4] = [new Vector4(-2, -1, 1e9, 2e9), new Vector4(-2, -1, 1e9, 2e9)], stats = { stueck: 0, dreiecke: 0, aufrufe: 0 }, M = new Matrix4(), P = new Vector3(), Q = new Quaternion(), G = new Vector3(), HOCH = new Vector3(0, 1, 0), farbe = new Color(); group.name = 'Hauspflanzen';
  const lade = () => { const nr = ++laedt, B = HAUSPFLANZEN_STUFEN[tier], u = B.nah ? 2.5 : 0; weiter[0].set(-2, -1, B.nah - u, B.nah || .001); weiter[1].set(B.nah ? B.nah - u : -2, B.nah || -1, B.weit - 5, B.weit);
    kleinpaket('haus', tier, weiter).then(p => { if (tot || nr !== laedt) return p.dispose(); leeren(); paket?.dispose(); paket = p; neu = true; }, e => { console.warn('Hauspflanzen fehlen', e); }); };
  const leeren = () => { for (const m of netze.values()) { group.remove(m); m.dispose(); } netze.clear(); };
  /** Netz einer Art und Stufe mit Platz für n Stück */
  const netz = (art: string, s: 0 | 1, n: number): InstancedMesh | null => { const k = art + s, alt = netze.get(k); if (alt && alt.instanceMatrix.count >= n) return alt; const p = paket!.arten.get(art)?.[s ? 'weit' : 'nah']; if (!p) return null; if (alt) { group.remove(alt); alt.dispose(); }
    const m = new InstancedMesh(p.geo, paket!.stoff[s], Math.ceil(n * 1.4) + 4); m.instanceMatrix.setUsage(DynamicDrawUsage); m.setColorAt(0, farbe.set('#fff')); m.frustumCulled = false; m.name = 'Hauspflanzen'; m.receiveShadow = tier >= 2; m.castShadow = tier >= 2 && !s; m.customDepthMaterial = paket!.tief; m.userData.tris = p.tris; group.add(m); netze.set(k, m); return m; };
  const fuelle = () => {
    const B = HAUSPFLANZEN_STUFEN[tier], da: { d: number; i: number; q: Float32Array }[] = []; for (const c of zellen.values()) { if (Math.hypot(c.x - wo.x, c.z - wo.z) > c.r + B.weit + 3) continue; for (let i = 0; i < c.d.length; i += Z) { const e = Math.hypot(c.d[i + 1] - wo.x, c.d[i + 3] - wo.z); if (e < B.weit + 3) da.push({ d: e, i, q: c.d }); } }
    if (da.length > B.max) { da.sort((a, b) => a.d - b.d); da.length = B.max; }
    const korb = new Map<string, number[]>(); for (const { d, i, q } of da) { const art = HAUSPFLANZEN[q[i]]; if (!art) continue; for (const s of [0, 1] as const) { if (s ? d < B.nah - 4.5 : d > B.nah + 2) continue; const k = art + s; let l = korb.get(k); if (!l) korb.set(k, l = []); const g = q[i + 4], w = q[i + 5], h = hash(q[i + 1], q[i + 3]);
        if (art.startsWith('kasten')) { const [n, st] = kastenstuecke(g); for (let j = 0; j < n; j++) { const v = (j - (n - 1) / 2) * .5 * st; l.push(q[i + 1] + Math.cos(w) * v, q[i + 2], q[i + 3] - Math.sin(w) * v, st * ((j + (h > .5 ? 1 : 0)) % 2 ? -1 : 1), 1, w, h); } } // jedes zweite Stück gespiegelt, sonst sieht man die Wiederholung
        else l.push(q[i + 1], q[i + 2], q[i + 3], g, g, art === 'bougainvillea' ? w : art.startsWith('ampel') ? w + (h - .5) * 1.2 : w + h * 6.283, h); } }
    stats.stueck = stats.dreiecke = stats.aufrufe = 0; for (const m of netze.values()) m.count = 0;
    for (const [k, l] of korb) { const n = l.length / 7, m = netz(k.slice(0, -1), +k.slice(-1) as 0 | 1, n); if (!m) continue;
      for (let i = 0; i < n; i++) { const j = i * 7, h = l[j + 6]; m.setMatrixAt(i, M.compose(P.set(l[j], l[j + 1], l[j + 2]), Q.setFromAxisAngle(HOCH, l[j + 5]), G.set(l[j + 3], l[j + 4], l[j + 4]))); m.setColorAt(i, farbe.setRGB(.93 + .12 * h, .95 + .08 * (h * 7 % 1), .92 + .1 * (h * 3 % 1))); }
      m.count = n; m.instanceMatrix.needsUpdate = true; m.instanceColor!.needsUpdate = true; stats.stueck += n; stats.dreiecke += n * m.userData.tris; stats.aufrufe++; }
    for (const m of netze.values()) m.visible = m.count > 0;
  };
  return { group, stats,
    setze(k, d) { if (!d.length) { if (zellen.delete(k)) neu = true; return; } let a = 1e9, b = -1e9, e = 1e9, f = -1e9; for (let i = 0; i < d.length; i += Z) { a = Math.min(a, d[i + 1]); b = Math.max(b, d[i + 1]); e = Math.min(e, d[i + 3]); f = Math.max(f, d[i + 3]); } zellen.set(k, { d, x: (a + b) / 2, z: (e + f) / 2, r: Math.hypot(b - a, f - e) / 2 }); neu = true; if (!laedt) lade(); },
    weg(k) { if (zellen.delete(k)) neu = true; },
    update(c) { if (!paket) return; const x = c.matrixWorld.elements[12], z = c.matrixWorld.elements[14]; paket.auge.value.setFromMatrixPosition(c.matrixWorld); if (!neu && Math.hypot(x - wo.x, z - wo.z) < 1.2) return; neu = false; wo.set(x, 0, z); fuelle(); },
    set(s) { if (s.tier === tier) return; tier = s.tier; if (laedt) lade(); },
    dispose() { tot = true; leeren(); paket?.dispose(); paket = null; zellen.clear(); } };
}
