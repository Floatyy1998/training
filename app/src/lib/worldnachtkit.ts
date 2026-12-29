// Tageszeit der 3D-Welt, Teil 3: leuchtende Fenster, Schilder und Hauslampen der Bausätze. Hängt sich von außen an einen geladenen Bausatz (worldkit3.ts bleibt, wie es ist):
// Die fertigen Materialien bekommen je einen Zusatz im Programm, und jedes plastische Hausstück meldet seine Laternen und Schilder an
import { BufferAttribute, InstancedBufferAttribute, Vector4, type Group, type InstancedMesh, type Material, type Mesh } from 'three';
import type { Kit } from './worldkit3';
import type { Nahteil } from './worldkitbau';
import { fensterart, hauslampen, hausteil, lampenDazu, lampenWeg, NACHT_FENSTER } from './worldnacht.ts';

type Programm = Parameters<Material['onBeforeCompile']>[0];
const GLATT = '(1.0 - smoothstep(.09, .2, texelRoughness.g))', GLATT0 = '(1.0 - smoothstep(.09, .2, texture2D(kitForm, vMapUv).g))';
/** Zusatz je Programm: [Kopf und Rumpf im Vertex-Programm, Kopf und Rumpf im Fragment-Programm]. Dasselbe Fenster hat nah, flach und als Raster in der Weite denselben Ort, also brennt dort dasselbe Licht */
const BILD_V = ['varying vec3 vNachtO; varying vec2 vNachtQ;', 'vNachtQ = kitEcke; vNachtO = (modelMatrix * vec4(kitLage(kitA) + vec3(kitB.x, 0.0, kitB.z) * 15.9995, 1.0)).xyz;'], BILD_F = 'varying vec3 vNachtO; varying vec2 vNachtQ;', bild = (g: string) => NACHT_FENSTER(g, 'vNachtO', 'vNachtQ');
const RASTER_V = ['varying vec3 vNachtO; varying vec3 vNachtE;', 'vNachtO = (modelMatrix * vec4(kitLage(kitA), 1.0)).xyz; { vec2 nZ = max(vec2(mod(kitN(kitB.w), 64.0), floor((kitN(kitB.w) + .5) / 64.0)), vec2(1.0)); vNachtE = vec3(kitB.x / nZ.x, kitB.y / nZ.y, kitB.z / nZ.x) * 31.999; }'], RASTER_F = 'varying vec3 vNachtO; varying vec3 vNachtE;', raster = (g: string) => NACHT_FENSTER(g, '(vNachtO + vNachtE * vec3(floor(vKitZ.x) + .5 * vKitT.x, floor(vKitZ.y), floor(vKitZ.x) + .5 * vKitT.x))', 'clamp(fract(vKitZ) / vKitT, 0.0, 1.0)');
const ZUSATZ: Record<string, [string, string, string, (glas: string) => string]> = {
  'kit-flach': [BILD_V[0], BILD_V[1], BILD_F, bild], 'kit-flach0': [BILD_V[0], BILD_V[1], BILD_F, bild], 'kit-raster': [RASTER_V[0], RASTER_V[1], RASTER_F, raster], 'kit-raster0': [RASTER_V[0], RASTER_V[1], RASTER_F, raster],
  'kit-teile': ['attribute float kitNacht; varying vec4 vNachtT;', 'vNachtT = vec4((modelMatrix * vec4(instanceMatrix[3].xyz, 1.0)).xyz, kitNacht);', 'varying vec4 vNachtT;',
    g => `\n if (nachtW[0].y > 0.0 && vNachtT.w > 2.5) { /* Laden und Gitterfront: Was hinter der Wandflucht liegt, bekommt Licht von innen */ float nT = smoothstep(-.02, -.1, vKitL.z), nO = nachtZahl(floor(vNachtT.xyz) + 3.0); if (vNachtT.w < 3.5) { /* davor: rote Papierlaterne neben der Tür und das Brett über dem Laden */ vec3 nD = diffuseColor.rgb; float nR = smoothstep(.2, .3, vKitL.z) * step(1.2, vKitL.y) * smoothstep(1.7, 2.4, nD.r / max(nD.g, .01)), nS = smoothstep(.0, .06, vKitL.z) * smoothstep(1.9, 2.05, vKitL.y) * (1.0 - nR); totalEmissiveRadiance += step(nO, .5 + .35 * nachtW[0].y) * nachtW[0].z * (nT * vec3(1.0, .7, .42) * (nD * (1.1 + .5 * smoothstep(.8, 2.4, vKitL.y)) + ${g} * .5) + nR * (nD * 2.6 + vec3(.22, .03, .0)) + nS * nD * .6); } else totalEmissiveRadiance += nT * step(nO, .62 * nachtW[0].y) * nachtW[0].z * vec3(1.0, .56, .24) * (.05 + 1.1 * diffuseColor.rgb) * (.4 + .6 * fract(nO * 9.7)) * smoothstep(3.2, .4, abs(vKitL.y - 1.2)); }
 else if (nachtW[0].y > 0.0 && vNachtT.w > 1.5) totalEmissiveRadiance += ${g} * vec3(1.0, .62, .3) * 2.2 * nachtW[0].z; else if (nachtW[0].y > 0.0 && vNachtT.w > .5) totalEmissiveRadiance += diffuseColor.rgb * 1.7 * nachtW[0].z * step(vKitF.x, .35 + .5 * nachtKit.w); else {` + NACHT_FENSTER(g, 'vNachtT.xyz', 'clamp(vec2(vKitL.x / 1.3 + .5, vKitL.y / 1.7), 0.0, 1.0)') + ' }'],
};
const nach = (t: string, stelle: string, neu: string) => t.replace(stelle, () => stelle + '\n' + neu), vor = (t: string, stelle: string, neu: string) => t.replace(stelle, () => neu + '\n' + stelle);
/** Der Zusatz für ein Programm, erst nach den eigenen Zeilen des Bausatzes gerufen */
export function fensterlicht(name: string, s: Pick<Programm, 'vertexShader' | 'fragmentShader' | 'uniforms'>, art: { value: unknown }): void {
  const Z = ZUSATZ[name]; if (!Z) return; s.uniforms.nachtKit = art; s.vertexShader = nach(vor(s.vertexShader, 'void main() {', Z[0]), '#include <begin_vertex>', Z[1]);
  s.fragmentShader = vor(vor(s.fragmentShader, 'void main() {', 'uniform vec4 nachtKit; ' + Z[2]), '#include <lights_fragment_begin>', Z[3](s.fragmentShader.includes('float kitGlas') ? 'kitGlas' : name.endsWith('0') ? GLATT0 : GLATT));
}
/** Rüstet einen Bausatz nach. Vor dem ersten Haus rufen */
export function nachtkit(K: Kit): Kit {
  const art = { value: new Vector4(...fensterart(K.name)) }, fertig = new WeakSet<Material>(), gruppen = new Set<Group>(), roh = { stelle: K.stelle, nahe: K.nahe, entferne: K.entferne, set: K.set };
  const stoff = (m: Material) => { if (fertig.has(m)) return; fertig.add(m); const name = m.customProgramCacheKey(); if (!ZUSATZ[name]) return; const war = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { war.call(m, s, r); fensterlicht(name, s, art); }; m.customProgramCacheKey = () => name + '|n'; };
  const alle = (g: Group) => g.traverse(o => { const m = (o as Mesh).material; if (m && !Array.isArray(m)) stoff(m); });
  /** Was an diesem Stück leuchtet: Lampen anmelden, und jedes Netz weiß danach, welche seiner Teile Schild oder Lampe sind */
  const lampen = (t: Nahteil, g: Group) => {
    const l: number[] = [], L: { art: number; k: readonly number[]; lage: Float32Array }[] = []; for (const q of t.teile) { const T = K.info.teile[q.i], H = hausteil(T.name, K.name), art = H?.art ?? (T.art === 'laden' ? 3 : /^machiya/.test(K.name) && T.loch ? 4 : 0); if (!art) continue; if (H) hauslampen(H, T.kasten, q.lage, l); L.push({ art, k: T.kasten, lage: q.lage as Float32Array }); } if (!L.length) return; lampenDazu(g, l);
    const ganz = new Map(L.map(q => [q.lage, q])), orte = new Map<string, typeof L>(), ort = (a: ArrayLike<number>, i: number) => `${a[i + 12]},${a[i + 13]},${a[i + 14]}`; for (const q of L) for (let i = 0; i < q.lage.length; i += 16) { const k = ort(q.lage, i); orte.set(k, [...orte.get(k) ?? [], q]); }
    for (const m of g.children as InstancedMesh[]) { if (!m.isInstancedMesh) continue; const b = m.geometry; if (!b.userData.eigen) { const q = ganz.get(m.instanceMatrix.array as Float32Array); if (q) b.setAttribute('kitNacht', new InstancedBufferAttribute(new Float32Array(q.lage.length / 16).fill(q.art), 1)); continue; }
      /* Zusammengelegte Einzelstücke: Dort steht die Lage je Ecke. Dazu gehört, was am selben Ort sitzt und in den Umriss des Teils passt */
      const M = b.getAttribute('instanceMatrix')?.array, P = b.getAttribute('position'); if (!M) continue; let da = false; const w = new Float32Array(P.count); for (let i = 0; i < P.count; i++) for (const { art, k } of orte.get(ort(M, i * 16)) ?? []) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), e = .012; if (x > k[0] - e && x < k[3] + e && y > k[1] - e && y < k[4] + e && z > k[2] - e && z < k[5] + e) { w[i] = art; da = true; } } if (da) b.setAttribute('kitNacht', new BufferAttribute(w, 1)); }
  };
  K.stelle = z => { const g = roh.stelle(z); gruppen.add(g); alle(g); return g; };
  K.nahe = t => { const g = roh.nahe(t); gruppen.add(g); alle(g); lampen(t, g); return g; };
  K.entferne = g => { gruppen.delete(g); g.traverse(o => { lampenWeg(o); gruppen.delete(o as Group); }); roh.entferne(g); };
  /* Beim Wechsel der Grafikstufe entstehen neue Materialien: nachrüsten, ehe das nächste Bild sie übersetzt */ K.set = o => roh.set(o).then(() => { for (const g of gruppen) alle(g); });
  const weg = K.dispose; K.dispose = () => { for (const g of gruppen) g.traverse(o => lampenWeg(o)); gruppen.clear(); weg(); };
  return K;
}
