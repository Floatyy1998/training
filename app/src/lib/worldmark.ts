// Wahrzeichen (einzelne Modelle an festen Orten: Pyramide, Dom, Brücke) und Bautypen (Dorfkirche, Torii ...: ein Modell, viele Standorte) der 3D-Welt.
// Die Modelle kommen aus scripts/blender/mark.py: je Detailstufe eine GLB nur mit Geometrie und ein Atlas (Farbton mal Schatten, dazu Relief);
// große Flächen bekommen zusätzlich ein gekacheltes Foto als Feinzeichnung (zweite UV-Lage). Eigenständig: kennt World.tsx nicht.
// Stufen der Geräte: 0 lädt nur kleine Texturen und Stufen bis 8.000 Dreiecke, 1 bis 40.000, 2 und 3 alles. Geladen wird erst, was nahe genug ist.
import { Group, InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, NoColorSpace, Quaternion, RepeatWrapping, SRGBColorSpace, TextureLoader, Vector3, type BufferGeometry, type Camera, type Texture } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { Tier } from './worldtier';

type MatInfo = { kachel?: string; breite: number; rau: number; nk: number; mittel?: number[]; /** die Kachel gibt nur Helligkeit, keine Farbe */ einfarbig?: boolean };
type Level = { i: number; glb: string; dreiecke: number; px: number; bytes: number; bytes_k: number; mats: string[] };
type Sheet = { id: string; name: string; art: 'mark' | 'typ'; masse: { b: number; t: number; h: number; unten: number }; r: number; mitte: [number, number]; stufen: Level[]; orm: boolean; mats: Record<string, MatInfo>; b?: number; t?: number; h?: number; dehnbar?: { b?: [number, number]; t?: [number, number]; h?: [number, number] }; gleich?: boolean };
/** Eintrag im Register models/mark/index.json */
export type MarkEntry = { id: string; name?: string; lat: number; lon: number; /** Kompassrichtung der Modell-Nordachse in Grad */ nord: number; /** Halbmesser des Modells um seinen Ursprung */ r: number; h: number; /** so weit ist es zu sehen (m) */ sicht: number;
  bytes: number[]; bytes_k: number[]; stufen: number[]; dreiecke: number[]; mitte?: [number, number]; /** Umriss [[lon, lat], ...]: hier keine erzeugten Häuser */ grund?: [number, number][]; /** Brückendeck für worldbridge: Halbmesser und Höhe über Wasser */ deck?: { r: number; h: number }; /** weitere Kennungen aus dem Verzeichnis, die dieses Modell mit abdeckt */ deckt?: string[]; /** Grube: Umriss und Tiefe, falls das Gelände dort tiefer liegen soll */ mulde?: { grund: [number, number][]; tiefe: number } };
/** Eintrag im Register models/typ/index.json */
export type TypEntry = { id: string; r: number; h: number; b?: number; t?: number; stufen: number[]; dreiecke: number[]; bytes: number[]; bytes_k: number[] };
export type Place = { typ: string; x: number; y: number; z: number; /** Drehung um die Hochachse wie Object3D.rotation.y (aus einer Kompassrichtung k in Grad: -k * PI / 180) */ yaw: number; /** gewünschte Breite, Tiefe, Höhe in Metern; fehlt eine, bleibt das Nennmaß */ w?: number; d?: number; h?: number };
type Part = { geo: BufferGeometry; mat: MeshStandardMaterial; local: Matrix4 };
/** onMaterial: wird für jedes neu gebaute Material einmal gerufen, bevor es gezeichnet wird, z. B. für den Sonnenschatten der Welt */
type Opts = { tier: Tier; base?: string; anisotropy?: number; onMaterial?: (m: MeshStandardMaterial) => void };

/** Dreiecke, die die feinste Stufe je Gerätestufe haben darf; darunter: nur kleine Texturen? */
const NAH = [8000, 40000, 1e9, 1e9], KLEIN = [true, true, false, false];
/** Abstand in Halbmessern des Modells, bis zu dem die feinste und die mittlere Stufe gezeigt werden */
const Q0 = [1.5, 2.5, 3, 4], Q1 = [5, 9, 14, 18];
/** Die feinste Stufe nie weiter weg als so viele Meter (vom Rand des Modells): dahinter flimmern feine Stufen und Fugen nur noch */
const FEIN = [300, 380, 460, 460];

/** Material: Atlas (uv) trägt Farbton, Alter und Schatten, die Kachel (uv1) die Feinzeichnung; Farbe = Atlas * Kachel / mittlere Kachelfarbe */
function material(m: MatInfo, c: Texture, n: Texture, orm: Texture | null, kc: Texture | null, kn: Texture | null, k: number): MeshStandardMaterial {
  const mat = new MeshStandardMaterial({ roughness: orm ? 1 : m.rau, metalness: 0, normalMap: n, aoMap: c, aoMapIntensity: 0 }), inv = new Vector3(1, 1, 1);
  if (orm) mat.roughnessMap = orm;
  let kn2: Texture | null = null;
  if (kc && m.mittel) { const t = kc.clone(); t.channel = 1; t.repeat.set(k, k); t.needsUpdate = true; mat.map = t; inv.set(1 / m.mittel[0], 1 / m.mittel[1], 1 / m.mittel[2]); if (m.einfarbig) { const l = .2126 * m.mittel[0] + .7152 * m.mittel[1] + .0722 * m.mittel[2]; inv.set(.2126 / l, .7152 / l, .0722 / l); mat.defines = { MARK_MONO: '' }; } if (kn && m.nk > 0) { kn2 = kn; mat.defines = { ...mat.defines, MARK_KN: '' }; } }
  mat.onBeforeCompile = s => {
    s.uniforms.markInv = { value: inv }; s.uniforms.markKn = { value: kn2 }; s.uniforms.markNk = { value: m.nk };
    s.fragmentShader = s.fragmentShader.replace('#include <map_pars_fragment>', '#include <map_pars_fragment>\nuniform vec3 markInv;\n#ifdef MARK_KN\nuniform sampler2D markKn; uniform float markNk;\n#endif')
      .replace('#include <map_fragment>', '#ifdef USE_MAP\n#ifdef MARK_MONO\n\tdiffuseColor.rgb *= dot( texture2D( map, vMapUv ).rgb, markInv );\n#else\n\tdiffuseColor.rgb *= texture2D( map, vMapUv ).rgb * markInv;\n#endif\n#endif\n\tdiffuseColor.rgb *= texture2D( aoMap, vAoMapUv ).rgb;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n#ifdef MARK_KN\n\t{ vec3 kn = texture2D( markKn, vMapUv ).xyz * 2.0 - 1.0; kn.xy *= markNk; normal = normalize( getTangentFrame( - vViewPosition, normal, vMapUv ) * kn ); }\n#endif');
  };
  mat.customProgramCacheKey = () => 'mark' + (mat.map ? 1 : 0) + (kn2 ? 1 : 0) + (orm ? 1 : 0) + (m.einfarbig ? 1 : 0);
  mat.userData.eigen = mat.map;  // die Kopie der Kachel gehört diesem Material
  return mat;
}

/** Lädt Beiblätter, Texturen und Stufen aus einem Modellordner und merkt sie sich */
function lager(base: string, kachelBase: string, aniso: number, onMaterial?: (m: MeshStandardMaterial) => void) {
  const sheets = new Map<string, Promise<Sheet>>(), tex = new Map<string, Promise<Texture>>(), loader = new TextureLoader(), glb = new GLTFLoader();
  const pic = (url: string, color: boolean, repeat = false) => { let p = tex.get(url); if (!p) tex.set(url, p = loader.loadAsync(url).then(t => { t.colorSpace = color ? SRGBColorSpace : NoColorSpace; t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = RepeatWrapping; return t; })); return p; };
  const sheet = (id: string) => { let p = sheets.get(id); if (!p) sheets.set(id, p = fetch(base + id + '.json').then(r => { if (!r.ok) throw new Error('Beiblatt fehlt: ' + id); return r.json() as Promise<Sheet>; })); return p; };
  /** Eine Detailstufe als Teile (Geometrie, Material, Lage im Modell) */
  async function level(id: string, i: number, small: boolean): Promise<Part[]> {
    const s = await sheet(id), L = s.stufen.find(l => l.i === i)!, k = small ? '_k' : '', stem = base + L.glb.replace('.glb', '');
    const names = [...new Set(L.mats.map(n => s.mats[n]?.kachel).filter((x): x is string => !!x))];
    const [g, c, n, orm, ...kach] = await Promise.all([glb.loadAsync(base + L.glb), pic(`${stem}_c${k}.webp`, true), pic(`${stem}_n${k}.webp`, false), s.orm ? pic(`${stem}_orm${k}.webp`, false) : null,
      ...names.flatMap(t => [pic(`${kachelBase}${t}_c${k}.webp`, true, true), pic(`${kachelBase}${t}_n${k}.webp`, false, true).catch(() => null)])]);
    const parts: Part[] = []; g.scene.updateMatrixWorld(true);
    g.scene.traverse(o => { const me = o as Mesh; if (!me.isMesh) return; const mi = s.mats[me.name.replace(/_\d+$/, '')] ?? s.mats[me.name] ?? { breite: 1, rau: .8, nk: 0 }, j = mi.kachel ? names.indexOf(mi.kachel) : -1, kk = Number(me.userData.k) || 1;
      const kn = j < 0 ? null : kach[j * 2 + 1] as Texture | null; let knc: Texture | null = null; if (kn) { knc = kn.clone(); knc.channel = 1; knc.repeat.set(kk, kk); knc.needsUpdate = true; }
      const mat = material(mi, c!, n!, orm, j < 0 ? null : kach[j * 2] as Texture, knc, kk); onMaterial?.(mat);
      parts.push({ geo: me.geometry, mat, local: me.matrixWorld.clone() }); });
    return parts;
  }
  return { sheet, level, dispose() { for (const p of tex.values()) void p.then(t => t.dispose(), () => {}); tex.clear(); sheets.clear(); } };
}
const freePart = (p: Part) => { p.geo.dispose(); (p.mat.userData.eigen as Texture | undefined)?.dispose(); p.mat.dispose(); };
/** Welche Stufe bei Abstand q (in Halbmessern)? Die gröbste ist immer erlaubt */
function pick(levels: number[], tris: number[], tier: Tier, q: number, d: number) {
  const ok = levels.filter((_, j) => tris[j] <= NAH[tier] || j === levels.length - 1), far = levels[levels.length - 1];
  return q < Q0[tier] && d < FEIN[tier] ? ok[0] : q < Q1[tier] ? (ok.find(i => i >= 1) ?? far) : far;
}

export type Marks = ReturnType<typeof marks>;
/** Wahrzeichen. base: Ordner models/ (mit Schrägstrich am Ende). Erst ready abwarten, dann near/along fragen und load rufen; update jedes Bild. */
export function marks(o: Opts) {
  let tier = o.tier, dead = false; const group = new Group(); group.name = 'wahrzeichen';
  const root = o.base ?? import.meta.env.BASE_URL + 'models/', L = lager(root + 'mark/', root + 'mark/kachel/', o.anisotropy ?? 4, o.onMaterial);
  type M = { e: MarkEntry; node: Group; x: number; z: number; seated: boolean; lv: Map<number, Group | 'wait' | 'fail'>; on: number; tris: number };
  const all = new Map<string, M>(); let index: MarkEntry[] = [];
  const ready: Promise<MarkEntry[]> = fetch(root + 'mark/index.json').then(r => r.ok ? r.json() as Promise<MarkEntry[]> : []).then(l => index = l, () => []);
  const kLat = 110950, flat = (e: MarkEntry, lat: number, lon: number) => Math.hypot((e.lat - lat) * kLat, (e.lon - lon) * 111320 * Math.cos(lat * Math.PI / 180));
  /** Wahrzeichen, deren Rand höchstens radius Meter entfernt ist */
  const near = (lat: number, lon: number, radius: number) => index.filter(e => flat(e, lat, lon) - e.r <= radius);
  /** Wahrzeichen entlang einer Strecke aus [lat, lon]: alle, die von irgendeinem Punkt aus zu sehen sind (oder näher als radius) */
  const along = (pts: [number, number][], radius?: number) => index.filter(e => { const lim = (radius ?? e.sicht) + e.r, step = Math.max(1, Math.floor(pts.length / 400)); for (let i = 0; i < pts.length; i += step) if (flat(e, pts[i][0], pts[i][1]) <= lim) return true; return false; });
  function want(m: M, i: number) {
    if (m.lv.has(i)) return; m.lv.set(i, 'wait');
    L.level(m.e.id, i, KLEIN[tier]).then(parts => { if (dead || !all.has(m.e.id) || m.lv.get(i) !== 'wait') { parts.forEach(freePart); return; }
      const g = new Group(); g.visible = false; for (const p of parts) { const me = new Mesh(p.geo, p.mat); me.applyMatrix4(p.local); me.castShadow = me.receiveShadow = true; g.add(me); } g.userData.parts = parts; m.node.add(g); m.lv.set(i, g); }, () => m.lv.set(i, 'fail'));
  }
  /** Stellt Wahrzeichen auf. toLocal: von (lat, lon) nach [x, z] der Welt, wie worldgeo.toLocal */
  function load(entries: MarkEntry[], toLocal: (lat: number, lon: number) => [number, number]) {
    for (const e of entries) { if (all.has(e.id)) continue; const [x, z] = toLocal(e.lat, e.lon), node = new Group(); node.name = e.id; node.position.set(x, 0, z); node.rotation.y = -e.nord * Math.PI / 180; node.visible = false; group.add(node);
      const m: M = { e, node, x, z, seated: false, lv: new Map(), on: -1, tris: 0 }; all.set(e.id, m); want(m, e.stufen[e.stufen.length - 1]); }
  }
  const drop = (m: M) => { for (const g of m.lv.values()) if (typeof g !== 'string') { (g.userData.parts as Part[]).forEach(freePart); m.node.remove(g); } m.lv.clear(); m.on = -1; };
  /** Jedes Bild: wählt die Detailstufe nach Abstand, lädt nach, setzt die Modelle auf den Boden. height(x, z): Geländehöhe oder null, solange dort noch nichts geladen ist */
  function update(camera: Camera, height?: (x: number, z: number) => number | null | undefined) {
    const c = camera.position;
    for (const m of all.values()) {
      const e = m.e;
      if (!m.seated && height) { let y = Infinity, okay = true; const s = e.r * .55; for (const [dx, dz] of [[0, 0], [s, 0], [-s, 0], [0, s], [0, -s]]) { const h = height(m.x + dx, m.z + dz); if (h == null) { okay = false; break; } y = Math.min(y, h); } if (okay) { m.node.position.y = y; m.seated = true; } }
      const d = Math.max(0, Math.hypot(c.x - m.x, c.y - m.node.position.y - e.h / 2, c.z - m.z) - e.r);
      if (d > e.sicht || (height && !m.seated)) { m.node.visible = false; continue; }
      const hy = m.on >= 0 && m.on <= 1 ? .87 : 1, i = pick(e.stufen, e.dreiecke, tier, d / e.r * hy, d * hy); want(m, i);
      // zeigen, was da ist: die gewünschte Stufe, sonst die nächstgröbere geladene, sonst die nächstfeinere
      let show = -1; for (const j of [i, ...e.stufen.filter(j => j > i), ...e.stufen.filter(j => j < i).reverse()]) if (typeof m.lv.get(j) === 'object') { show = j; break; }
      m.node.visible = show >= 0; if (show !== m.on) { for (const [j, g] of m.lv) if (typeof g !== 'string') g.visible = j === show; m.on = show; m.tris = show < 0 ? 0 : e.dreiecke[e.stufen.indexOf(show)]; }
      // feinere Stufen wieder freigeben, wenn man weit weg ist
      if (d / e.r > Q1[tier] * 2) for (const [j, g] of m.lv) if (typeof g !== 'string' && j !== show && j < e.stufen[e.stufen.length - 1]) { (g.userData.parts as Part[]).forEach(freePart); m.node.remove(g); m.lv.delete(j); }
    }
  }
  return {
    group, ready, near, along, load, update,
    /** Umrisse [[lon, lat], ...] der aufgestellten Wahrzeichen: dort soll der Kachelbau keine Häuser erzeugen */
    suppress: () => [...all.values()].map(m => m.e.grund).filter((g): g is [number, number][] => !!g),
    /** Brückendecks der aufgestellten Wahrzeichen, passend für worldbridge.DECKS */
    decks: () => [...all.values()].filter(m => m.e.deck).map(m => ({ lat: m.e.lat, lon: m.e.lon, r: m.e.deck!.r, deck: m.e.deck!.h })),
    /** Gruben und Senken, die das Gelände an aufgestellten Wahrzeichen bekommen sollte */
    pits: () => [...all.values()].map(m => m.e.mulde).filter((g): g is NonNullable<MarkEntry['mulde']> => !!g),
    /** Nach neuem Gelände noch einmal auf den Boden setzen */
    reseat() { for (const m of all.values()) m.seated = false; },
    remove(ids: string[]) { for (const id of ids) { const m = all.get(id); if (m) { drop(m); group.remove(m.node); all.delete(id); } } },
    set(p: { tier?: Tier }) { if (p.tier != null && p.tier !== tier) { const small = KLEIN[tier] !== KLEIN[p.tier]; tier = p.tier; if (small) for (const m of all.values()) { drop(m); want(m, m.e.stufen[m.e.stufen.length - 1]); } } },
    stats: () => { let shown = 0, tris = 0, wait = 0; for (const m of all.values()) { if (m.node.visible) { shown++; tris += m.tris; } for (const g of m.lv.values()) if (g === 'wait') wait++; } return { tier, marks: all.size, shown, tris, loading: wait }; },
    dispose() { dead = true; for (const m of all.values()) drop(m); all.clear(); group.clear(); L.dispose(); },
  };
}

export type Types = ReturnType<typeof types>;
/** Bautypen: ein Modell je Typ, an vielen Stellen vervielfältigt. place() darf mehrmals gerufen werden (z. B. je Kachel); update jedes Bild. */
export function types(o: Opts) {
  let tier = o.tier, dead = false, stamp = 0; const group = new Group(); group.name = 'bautypen';
  const root = o.base ?? import.meta.env.BASE_URL + 'models/', L = lager(root + 'typ/', root + 'mark/kachel/', o.anisotropy ?? 4, o.onMaterial);
  let index: TypEntry[] = []; const ready: Promise<TypEntry[]> = fetch(root + 'typ/index.json').then(r => r.ok ? r.json() as Promise<TypEntry[]> : []).then(l => index = l, () => []);
  type Satz = { parts: Part[]; meshes: InstancedMesh[] };
  type T = { e: TypEntry; sheet: Sheet; at: Matrix4[]; pos: Vector3[]; near?: Satz; far?: Satz; cap: number; dirty: boolean; key: string[] };
  const all = new Map<string, T>(), M = new Matrix4(), V = new Vector3(), Qn = new Quaternion(), S = new Vector3(), UP = new Vector3(0, 1, 0), last = new Vector3(1e9, 0, 0);
  const lim = (v: number, r?: [number, number]) => Math.max(r?.[0] ?? .6, Math.min(r?.[1] ?? 1.7, v));
  const build = (t: T, parts: Part[], shadow: boolean): Satz => ({ parts, meshes: parts.map(p => { const me = new InstancedMesh(p.geo, p.mat, t.cap); me.count = 0; me.frustumCulled = false; me.castShadow = shadow; me.receiveShadow = true; group.add(me); return me; }) });
  const free = (s?: Satz) => { if (!s) return; for (const me of s.meshes) { group.remove(me); me.dispose(); } s.parts.forEach(freePart); };
  async function levels(t: T) {
    const e = t.e, fine = pick(e.stufen, e.dreiecke, tier, 0, 0), far = e.stufen[e.stufen.length - 1], cap = t.cap;
    const [a, b] = await Promise.all([L.level(e.id, fine, KLEIN[tier]), fine === far ? null : L.level(e.id, far, KLEIN[tier])]);
    if (dead || all.get(e.id) !== t || t.cap !== cap) { a.forEach(freePart); b?.forEach(freePart); if (!dead && all.get(e.id) === t) void levels(t); return; }
    free(t.near); free(t.far); t.near = build(t, a, true); t.far = b ? build(t, b, false) : undefined; t.dirty = true;
  }
  /** Stellt Bauten auf. key: Name der Gruppe (z. B. Kachel), um sie mit clear(key) wieder wegzunehmen */
  async function place(list: Place[], key = '') {
    await ready; const touched = new Set<T>();
    for (const p of list) { const e = index.find(x => x.id === p.typ); if (!e) continue; let t = all.get(p.typ);
      if (!t) { const sheet = await L.sheet(p.typ); if (dead) return; t = all.get(p.typ) ?? { e, sheet, at: [], pos: [], cap: 0, dirty: true, key: [] }; all.set(p.typ, t); }
      const s = t.sheet, b = s.b ?? s.masse.b, d = s.t ?? s.masse.t, h = s.h ?? s.masse.h; let sx = p.w ? lim(p.w / b, s.dehnbar?.b) : 0, sz = p.d ? lim(p.d / d, s.dehnbar?.t) : 0, sy = p.h ? lim(p.h / h, s.dehnbar?.h ?? (s.gleich ? s.dehnbar?.b : undefined)) : 0;
      if (s.gleich) sx = sy = sz = sx || sz || sy || 1; else { sx ||= sz || 1; sz ||= sx; sy ||= lim(Math.sqrt(sx * sz), s.dehnbar?.h); }
      t.at.push(new Matrix4().compose(V.set(p.x, p.y, p.z), Qn.setFromAxisAngle(UP, p.yaw), S.set(sx, sy, sz))); t.pos.push(new Vector3(p.x, p.y, p.z)); t.key.push(key); touched.add(t); }
    for (const t of touched) { t.dirty = true; if (t.at.length > t.cap) { t.cap = Math.max(8, t.at.length * 2); void levels(t); } }
  }
  /** Jedes Bild: verteilt die Standorte auf feine und grobe Stufe (nur wenn sich die Kamera 4 m bewegt hat oder etwas neu ist) */
  function update(camera: Camera) {
    const c = camera.position, moved = last.distanceToSquared(c) > 16; if (!moved && ![...all.values()].some(t => t.dirty)) return; last.copy(c); stamp++;
    for (const t of all.values()) { if (!t.near) continue; t.dirty = false; const r = t.e.r, dn = r * Q0[tier] * 2 + 40, dmax = Math.max(900, t.e.h * 90); let a = 0, b = 0;
      for (let i = 0; i < t.at.length; i++) { const d = t.pos[i].distanceTo(c), set: Satz | null | undefined = d < dn || !t.far ? t.near : d < dmax ? t.far : null; if (!set) continue; const k = set === t.near ? a++ : b++;
        for (let j = 0; j < set.parts.length; j++) set.meshes[j].setMatrixAt(k, M.multiplyMatrices(t.at[i], set.parts[j].local)); }
      for (const [set, n] of [[t.near, a], [t.far, b]] as const) if (set) for (const me of set.meshes) { me.count = n; me.instanceMatrix.needsUpdate = true; } }
  }
  return {
    group, ready, place, update,
    /** Gibt es diesen Bautyp als Modell? (erst nach ready) */
    has: (typ: string) => index.some(e => e.id === typ),
    /** Nimmt die Bauten einer Gruppe (oder alle) wieder weg */
    clear(key?: string) { for (const t of all.values()) { if (key == null) { t.at = []; t.pos = []; t.key = []; } else for (let i = t.at.length - 1; i >= 0; i--) if (t.key[i] === key) { t.at.splice(i, 1); t.pos.splice(i, 1); t.key.splice(i, 1); } t.dirty = true; } },
    set(p: { tier?: Tier }) { if (p.tier != null && p.tier !== tier) { tier = p.tier; for (const t of all.values()) { t.cap++; void levels(t); } } },
    stats: () => { let n = 0, tris = 0; for (const t of all.values()) { n += t.at.length; for (const s of [t.near, t.far]) if (s) s.meshes.forEach((me, j) => { tris += me.count * (s.parts[j].geo.index?.count ?? 0) / 3; }); } return { tier, types: all.size, placed: n, tris: Math.round(tris), stamp }; },
    dispose() { dead = true; for (const t of all.values()) { free(t.near); free(t.far); } all.clear(); group.clear(); L.dispose(); },
  };
}
