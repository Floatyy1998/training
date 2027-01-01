// Prüfung: wie viele Bildplätze (Textureinheiten) jedes Material der 3D-Welt im Shader wirklich belegt. Ein Fragment-Shader hat nur 16, darüber wird das Material gar nicht gezeichnet.
// Übersetzt je Grafikstufe Boden, Rand, Ferne, Fels, scharfe Luftbilder, Fahrbahn, Straßennetz, Bauteile, Bausätze und Wasser unter denselben Bedingungen wie World.tsx (Schatten, Rundumlicht, Dunst)
// und zählt die benutzten Sampler mit gl.getActiveUniform. Ergebnis in window.__plaetze. Aufruf über scripts/bildplaetze.mjs
import { BufferAttribute, BufferGeometry, DataTexture, DirectionalLight, FogExp2, HemisphereLight, InstancedMesh, Matrix4, Mesh, MeshLambertMaterial, MeshStandardMaterial, PCFShadowMap, PCFSoftShadowMap, PerspectiveCamera, RedFormat, Scene, Texture, Vector3, WebGLRenderer, type Material, type MeshLambertMaterialParameters, type MeshStandardMaterialParameters, type Object3D } from 'three';
import { MIRROR } from '../src/welt/mirror';
import { felsArt } from '../src/welt/worldfels';
import { felsLook } from '../src/welt/worldfels3';
import { groundLook } from '../src/welt/worldground';
import { baueAlle } from '../src/welt/worldkitbau';
import { ladeKit } from '../src/welt/worldkit3';
import { earthy, look, tarmac } from '../src/welt/worldlook';
import { partMaterials } from '../src/welt/worldmats';
import { roadLook } from '../src/welt/worldroadlook';
import { BILD } from '../src/welt/worldroads';
import { water, waterMaps } from '../src/welt/worldwater';
import type { Tier } from '../src/welt/worldtier';

export type Zeile = { stufe: number; art: string; name: string; plaetze: number; liste: string; fehler: string };
const info = document.getElementById('info')!, W = window as unknown as { __ready?: boolean; __error?: string; __plaetze?: Zeile[] }, zeilen: Zeile[] = [], KITS = (new URLSearchParams(location.search).get('k') ?? 'mitteleuropa,hochhaus,amsterdam,japan').split(',').filter(Boolean);
const gl = new WebGLRenderer({ antialias: true }); gl.setSize(320, 200); document.body.append(gl.domElement); const G = gl.getContext() as WebGL2RenderingContext, SAMPLER = new Set<number>([G.SAMPLER_2D, G.SAMPLER_3D, G.SAMPLER_CUBE, G.SAMPLER_2D_SHADOW, G.SAMPLER_2D_ARRAY, G.SAMPLER_2D_ARRAY_SHADOW, G.SAMPLER_CUBE_SHADOW, G.INT_SAMPLER_2D, G.UNSIGNED_INT_SAMPLER_2D]);
gl.debug.onShaderError = (g, p) => { fehler = [...(g.getAttachedShaders(p) ?? []).map(q => g.getShaderInfoLog(q) ?? ''), g.getProgramInfoLog(p) ?? ''].join(' ').trim().slice(0, 400) || 'unbekannt'; }; let fehler = '';
const cam = new PerspectiveCamera(50, 1.6, .1, 100); cam.position.set(0, 1, 3);
const bild = () => { const t = new DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); t.needsUpdate = true; return t; }, eins = () => { const t = new DataTexture(new Uint8Array([0]), 1, 1, RedFormat); t.needsUpdate = true; return t; };
const form = () => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0]), 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0]), 3)); for (const [n, k] of [['uv', 2], ['color', 3], ['tone', 3], ['surf', 4], ['mark', 2], ['stein', 1], ['road', 4], ['fels', 4], ['drop', 1]] as const) g.setAttribute(n, new BufferAttribute(new Float32Array(3 * k).fill(.5), k)); return g; };

async function stufe(T: Tier) {
  const fine = T >= 2, szene = new Scene(); szene.fog = new FogExp2('#aabbcc', .0001); const sonne = new DirectionalLight('#fff', 3); sonne.position.set(-5, 6, 5); sonne.castShadow = T > 0; szene.add(sonne, sonne.target, new HemisphereLight('#fff', '#888', 0)); gl.shadowMap.enabled = true; gl.shadowMap.type = fine ? PCFSoftShadowMap : PCFShadowMap; sonne.shadow.mapSize.set(64, 64);
  // Rundumlicht wie in der Welt: ein kleines Himmelsbild genügt, die Zahl der Plätze ist dieselbe
  const { PMREMGenerator } = await import('three'), pm = new PMREMGenerator(gl), leer = new Scene(); szene.environment = pm.fromScene(leer).texture; pm.dispose();
  const L = await look(gl, null, fine), boden = await groundLook(gl, T, {}), WM = await waterMaps(T, 4), FE = await felsLook(gl, T, felsArt(30.3, 35.45, 950)); L.soil = boden; const mk = (p: MeshLambertMaterialParameters, s: MeshStandardMaterialParameters = {}): Material => fine ? new MeshStandardMaterial({ roughness: 1, metalness: 0, ...(p as MeshStandardMaterialParameters), ...s }) : new MeshLambertMaterial(p);
  /** Übersetzt ein Teil und liest die Sampler seines Programms */
  const miss = (art: string, o: Object3D) => { szene.add(o); o.traverse(q => { const m = q as Mesh; if (!m.isMesh || Array.isArray(m.material) || !m.material) return; m.visible = true; m.receiveShadow = true; m.frustumCulled = false; });
    const gesehen = new Set<Material>(); o.traverse(q => { const m = q as Mesh, mat = m.material as Material; if (!m.isMesh || gesehen.has(mat)) return; gesehen.add(mat); fehler = ''; const inst = (m as InstancedMesh).isInstancedMesh, nur = inst ? new InstancedMesh(m.geometry, mat, 1) : new Mesh(m.geometry, mat); if (inst) (nur as InstancedMesh).setMatrixAt(0, new Matrix4()); nur.receiveShadow = true; nur.frustumCulled = false; o.visible = false; szene.add(nur); gl.compile(nur, cam, szene); gl.render(szene, cam); szene.remove(nur); o.visible = true;
      const p = (gl.properties.get(mat) as { currentProgram?: { program: WebGLProgram } }).currentProgram?.program, namen: string[] = []; if (p) { const n = G.getProgramParameter(p, G.ACTIVE_UNIFORMS) as number; for (let i = 0; i < n; i++) { const u = G.getActiveUniform(p, i)!; if (SAMPLER.has(u.type)) for (let k = 0; k < u.size; k++) namen.push(u.name.replace('[0]', '')); } if (!G.getProgramParameter(p, G.LINK_STATUS)) fehler ||= (G.getAttachedShaders(p) ?? []).map(q => G.getShaderInfoLog(q) ?? '').join(' ').trim().slice(0, 300) || (G.getProgramInfoLog(p) ?? 'nicht verbunden').trim().slice(0, 160); } else fehler ||= 'kein Programm: wurde nicht gezeichnet';
      zeilen.push({ stufe: T, art, name: mat.name || mat.type + ' ' + (mat.customProgramCacheKey?.() ?? '').slice(0, 40), plaetze: namen.length, liste: namen.sort().join(' '), fehler }); }); szene.remove(o); };
  MIRROR.on.value = 1; const maske = bild(), eigen = (m: Material) => new Mesh(form(), m), pflaster = eins();
  for (const fels of [false, true]) { L.fels = fels ? FE : null; const mit = fels ? ' mit Fels' : ''; miss('Boden' + mit, eigen(earthy(mk({ map: bild(), alphaMap: maske, alphaTest: .5 }), L, fine, 'nah', '', {}, pflaster, false, fels))); miss('Luftbild scharf' + mit, eigen(earthy(mk({ map: bild(), alphaMap: maske, transparent: true, depthWrite: false }), L, fine, 'nah', '', {}, pflaster, true, fels))); if (!fels) miss('Rand', eigen(earthy(mk({ vertexColors: true }), L, fine, 'rand'))); miss('Ferne' + mit, eigen(earthy(mk({ map: bild() }), L, false, 'fern', '', { uLead: { value: new Vector3() }, uRange: { value: new Vector3() } }, null, false, fels))); }
  L.fels = null; miss('Fahrbahn', eigen(tarmac(mk({ map: L.map.asphalt }, L.normal ? { normalMap: L.normal.asphalt_n } : {}), L, fine, 7)));
  const RL = roadLook({ tier: T, yellow: false, base: import.meta.env.BASE_URL + 'world/strasse/', anisotropy: 4 }); for (let i = 0; i < BILD.length; i++) for (const k of [0, 1, 2] as const) miss('Straßennetz', eigen(RL.mat(i, k)));
  const PM = partMaterials(L, fine); for (const [k, v] of Object.entries(PM)) for (const m of [v].flat() as unknown[]) if (m && typeof m === 'object' && 'isMaterial' in m) { const q = m as Material; q.name ||= 'teil-' + k; miss(k === 'facades' ? 'Fotofassade' : 'Bauteile', eigen(q)); }
  for (const name of KITS) try { const kit = await ladeKit(name, T, { aniso: 4 }), r = baueAlle(kit.plan, [{ ring: [0, 0, 12, 0, 12, 9, 0, 9], y: 0, h: name === 'hochhaus' ? 60 : 10, saat: 7, stufe: T ? 0 : 3 /* Entfernungsring wie im Worker: 0 = direkt am Weg mit allen Zutaten, 3 = flach */, vorn: [6, 20] }]), g = kit.stelle(r.zellen); kit.blick(6, 14); miss('Bausatz ' + name, g); kit.blick(5000, 5000); miss('Bausatz ' + name + ' fern', g); kit.dispose(); } catch (e) { zeilen.push({ stufe: T, art: 'Bausatz ' + name, name: 'bricht ab', plaetze: 0, liste: '', fehler: String((e as Error)?.stack ?? e).slice(0, 500) }); }
  for (const kind of ['kanal', 'meer'] as const) { const w = water({ tier: T, maps: WM, kind, sun: new Vector3(-.6, .6, .5), mirror: fine ? MIRROR : null }); miss('Wasser ' + kind, eigen(w.make({ mask: maske, drop: true, shoreTex: 'wMask.r' }))); w.dispose(); }
  RL.dispose(); PM.dispose(); FE.free(); boden.free(); WM.dispose(); L.free();
}
(async () => { MIRROR.tex.value = bild() as Texture; for (const T of [0, 1, 2, 3] as Tier[]) { info.textContent = 'Stufe ' + T; await stufe(T); } W.__plaetze = zeilen; info.textContent = zeilen.length + ' Materialien geprüft'; W.__ready = true; })().catch(e => { W.__plaetze = zeilen; W.__error = String(e?.stack ?? e); info.textContent = W.__error; });
