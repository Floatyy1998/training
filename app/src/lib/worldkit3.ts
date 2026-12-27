// Bausätze der 3D-Welt, Teil 2: Zeichnen mit three. Nur auf der Seite; der Worker bindet worldkitbau.ts ein
import { BufferAttribute, BufferGeometry, DataTexture, DoubleSide, Group, InstancedBufferAttribute, InstancedInterleavedBuffer, InstancedMesh, InterleavedBufferAttribute, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshDepthMaterial, MeshLambertMaterial, MeshStandardMaterial, RGBADepthPacking, NoColorSpace, RepeatWrapping, RGBAFormat, SRGBColorSpace, TextureLoader, Vector4, type Material, type Texture } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { Tier } from './worldtier';
import { plan, STUFEN, zufall, type Flach, type Gepackt, type Info, type Plan } from './worldkitbau';

export type Kit = {
  name: string; info: Info; plan: Plan; readonly tier: Tier;
  /** Macht aus den Zellen des Workers zeichenbare Netze. Die Gruppe in die Szene hängen, zum Wegräumen `entferne` */
  stelle(zellen: Gepackt[]): Group; entferne(g: Group): void;
  /** Standort des Betrachters melden, am besten in jedem Bild (kostet fast nichts): plastisch wird nur gezeichnet, was näher ist als STUFEN[tier].weit. Ohne Aufruf bleibt alles plastisch */
  blick(x: number, z: number): void;
  /** Grafikstufe wechseln, ohne neu zu bauen. Fehlende Bilder werden nachgeladen, erst dann wird umgeschaltet */
  set(o: { tier: Tier }): Promise<void>; dispose(): void;
};
type Zelle = { g: Gepackt; group: Group; nah: Mesh; fern: Mesh; /** je Wandart ein Paar Netze; waende[0] sind nah und fern */ waende: { m: number; g: { nah: Flach; fern: Flach }; nah: Mesh; fern: Mesh }[]; flach: Mesh; dach: Mesh; teile: InstancedMesh[] | null; /** Umriss der Zelle: x0, z0, x1, z1 */ b: number[]; k: number };

/** Kachelbares Rauschen in vier Kanälen: Grundlage aller Flecken, Risse und Laufspuren */
export function rauschen(): DataTexture {
  const n = 256, d = new Uint8Array(n * n * 4), rnd = zufall(4711);
  for (let c = 0; c < 4; c++) {
    const f = new Float32Array(n * n);
    for (let o = 0, amp = 1, g = 4; o < 6; o++, amp *= .56, g *= 2) { const v = Float32Array.from({ length: g * g }, rnd); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const fx = x / n * g, fy = y / n * g, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = fx - x0, ty = fy - y0, sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty), a = v[y0 % g * g + x0 % g], b = v[y0 % g * g + (x0 + 1) % g], cc = v[(y0 + 1) % g * g + x0 % g], dd = v[(y0 + 1) % g * g + (x0 + 1) % g]; f[y * n + x] += amp * (a + (b - a) * sx + (cc - a) * sy + (a - b - cc + dd) * sx * sy); } }
    const s = Float32Array.from(f).sort(), lo = s[Math.floor(n * n * .01)], hi = s[Math.floor(n * n * .99)]; for (let i = 0; i < n * n; i++) d[i * 4 + c] = Math.max(0, Math.min(255, Math.round((f[i] - lo) / (hi - lo) * 255)));
  }
  const t = new DataTexture(d, n, n, RGBAFormat); t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

type Uni = Record<string, { value: unknown }>;
/** Hängt eigene Zeilen in ein three-Material: Kopf und Rumpf im Vertex-Programm, Kopf im Fragment-Programm, und ersetzt dort die Stelle, an der die Eckenfarbe eingerechnet wird */
function flicke(m: Material, name: string, u: Uni, vKopf: string, vRumpf: string, fKopf: string, farbe: string, mehr?: (f: string) => string, vEnde = '') {
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + vKopf).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vRumpf).replace('#include <project_vertex>', '#include <project_vertex>\n' + vEnde); const f = s.fragmentShader.replace('#include <common>', '#include <common>\n' + fKopf).replace('#include <color_fragment>', farbe); s.fragmentShader = mehr ? mehr(f) : f; };
  m.customProgramCacheKey = () => 'kit-' + name;
}
/** Verwitterung der Putzwand. Meter an der Wand entlang und über dem Fuß stehen in vKitM, die Lage zu Fensterbank und Dachrand in vKitAux */
const WETTER = (voll: boolean) => `
  vec2 kM = vKitM; float kH = kM.y;
  vec4 kA = texture2D(kitRausch, kM / 23.0), kB = texture2D(kitRausch, kM / 6.1 + vec2(.31, .17)), kC = texture2D(kitRausch, kM / 1.3 + vec2(.11, .53));
  float kFein = (texture2D(kitRausch, kM / 3.1 + vec2(.7, .2)).a - texture2D(kitRausch, kM / 3.1 + vec2(.7, .2), 3.0).a) * 5.0;   // nur das Feine aus dem Rauschen: Poren und Sprenkel ohne sichtbares Raster
  vec3 kF = vColor.rgb * 1.2;
  vec3 kBleich = mix(kF, vec3(.84, .78, .68), .52);                    // ausgewaschen: blass und kalkig
  kF = mix(kF, kBleich, smoothstep(.34, .8, kA.r * .6 + kB.g * .4) * .8 * kitS.w);                        // große ausgeblichene Wolken
  kF *= mix(1.0, .7 + .62 * (kA.g * .5 + kB.r * .5), kitS.w);                                             // nachgedunkelte und helle Felder
  kF = mix(kF, kBleich * 1.1, smoothstep(.63, .69, kB.b * .5 + kA.a * .5) * .6 * kitS.w);                // ausgebesserte Stellen mit frischerem Putz
  kF *= 1.0 - .3 * kitS.w * smoothstep(.2, .8, kFein) * (.4 + kC.g);                                      // Sprenkel, Poren, kleine Schäden
  float kN = smoothstep(2.3 + 2.4 * kB.r, .1, kH) * kitS.y;                                               // aufsteigende Nässe
  kF *= 1.0 - .52 * kN * (.5 + .75 * kC.r);
  kF = mix(kF, vec3(.8, .78, .72), .4 * kitS.y * smoothstep(.02, .3, kN) * smoothstep(.62, .3, kN) * smoothstep(.35, .7, kC.b));   // Salzrand über der feuchten Zone
  float kAl = smoothstep(.8 + 1.2 * kB.a, -.1, kH) * kitS.z;                                              // Algen und Schmutz am Fuß
  kF = mix(kF, vec3(.045, .06, .03), kAl * (.5 + .45 * kC.g));
  float kBank = floor(vKitAux.z) * .01, kFen = fract(vKitAux.z), kX = abs(vKitAux.x) / max(kBank, .05), kU = step(0.0, vKitAux.y) * step(.5, vKitAux.z);
  float kL = texture2D(kitRausch, vec2(kM.x * 2.3 + kFen, kM.y * .03)).g * texture2D(kitRausch, vec2(kM.x * 6.7, kM.y * .08 + kFen)).r * 2.6;
  float kSt = kU * smoothstep(1.3, .9, kX) * smoothstep(1.0, .15 * kFen, vKitAux.y) * smoothstep(.2, .8, kL) * (.3 + .7 * kFen);   // Laufspuren unter der Fensterbank, je Fenster anders
  kSt = max(kSt, kU * smoothstep(.17, 0.0, abs(kX - 1.0)) * smoothstep(1.0, 0.0, vKitAux.y) * (.45 + .55 * fract(kFen * 7.3)));   // am stärksten an den Enden der Bank
  kF *= 1.0 - .58 * kitL * kSt;
  float kT = texture2D(kitRausch, vec2(kM.x * .9, kM.y * .02 + .4)).b;                                    // lange senkrechte Schlieren vom Dachrand herab
  kF *= 1.0 - .5 * kitL * smoothstep(.9 + 3.2 * kT * kT, 0.0, vKitAux.w) * (.55 + .45 * kB.g);
  kF *= 1.0 - .26 * kitS.w * smoothstep(.45, .85, kT) * smoothstep(.3, .7, kB.a);
  float kP0 = kB.a * .5 + kC.b * .18 + kA.b * .32 + .36 * smoothstep(3.2, .2, kH) * kitS.y + .1 * kSt;
  float kS0 = 1.02 - .46 * kitS.x, kP = smoothstep(kS0, kS0 + .01, kP0);                                  // abgeplatzter Putz, am Fuß am meisten
  float kRand = smoothstep(kS0 - .05, kS0, kP0) * (1.0 - kP);
  ${voll ? 'vec3 kZ = texture2D(kitMauer, kM * kitMauerB).rgb * 1.15;' : 'vec3 kZ = vec3(.36, .13, .075) * (.7 + .6 * kC.a);'}
  kZ *= (.6 + .32 * smoothstep(kS0, kS0 + .09, kP0)) * (1.0 - .45 * kN) * (1.0 - .6 * kAl);              // Schattenkante unter dem Putzrand, unten feucht und grün
  diffuseColor.rgb = mix(diffuseColor.rgb * kF * (1.0 + .32 * kRand), kZ, kP);`;
const KOPF_V = 'attribute vec4 kitAux; varying vec4 vKitAux; varying vec2 vKitM;', RUMPF_V = 'vKitAux = kitAux; vKitM = uv;';
// Umblenden je Fassadenabschnitt auf der Grafikkarte: kitBlick = Standort x und z, Reichweite der plastischen Fassung, Zahl der plastischen Ringe.
// Plastisches verschwindet jenseits der Reichweite, das flache Gegenstück diesseits; so kostet ein dichtes Viertel nur, was wirklich nah ist
const KOPF_ORT = 'attribute vec3 kitHaus; uniform vec4 kitBlick;', WEG = 'gl_Position = vec4(2.0, 2.0, 2.0, 1.0);';
// Der Wechsel selbst ist ein Überblenden im Punktraster über die letzten 16 % der Reichweite: jeder Bildpunkt zeigt genau eine der beiden Fassungen, es gibt weder Loch noch Sprung
const NUR_NAH = 'float kD = distance(kitHaus.xy, kitBlick.xy); vKitWeg = smoothstep(kitBlick.z * .84, kitBlick.z, kD); if (kD > kitBlick.z) ' + WEG;
const NUR_FERN = 'float kD = distance(kitHaus.xy, kitBlick.xy); vKitWeg = kitHaus.z < kitBlick.w ? smoothstep(kitBlick.z * .84, kitBlick.z, kD) : 1.0; if (vKitWeg <= 0.0) ' + WEG;
const KOPF_WEG = 'varying float vKitWeg;', RASTER = 'fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))', RASTER_NAH = 'if (' + RASTER + ' < vKitWeg) discard;\n', RASTER_FERN = 'if (' + RASTER + ' >= vKitWeg) discard;\n';
const KOPF_F = 'varying vec4 vKitAux; varying vec2 vKitM; uniform sampler2D kitRausch; uniform sampler2D kitMauer; uniform sampler2D kitMauerN; uniform vec4 kitS; uniform float kitMauerB; uniform float kitL;';
/** Dachziegel: helle und dunkle Bahnen, einzelne nachgedunkelte Ziegel, Flechten */
const DACH = `
  vec4 kA = texture2D(kitRausch, vKitM / 11.0), kB = texture2D(kitRausch, vKitM / 2.3 + vec2(.2, .6)), kC = texture2D(kitRausch, floor(vKitM / vec2(.2, .4)) / 256.0 * 7.0);
  vec3 kF = vColor.rgb * (.62 + .6 * kA.r) * (.8 + .4 * kC.r);
  kF = mix(kF, kF * vec3(.55, .5, .45), smoothstep(.55, .8, kB.g) * .7);
  kF = mix(kF, vec3(.5, .5, .38) * (.5 + kB.r), smoothstep(.7, .9, kB.b * .6 + kA.a * .4) * .5);
  diffuseColor.rgb *= kF * 1.15;`;

/** Lädt einen Bausatz aus public/models/bau: erst nur, was die Grafikstufe braucht. Sparsam lädt weder Modelle noch Relief */
export async function ladeKit(name: string, tier: Tier, opt: { /** Ordner mit Schrägstrich am Ende */ pfad?: string; /** Schärfe schräg gesehener Flächen, 1 bis 16 */ aniso?: number } = {}): Promise<Kit> {
  const pfad = opt.pfad ?? import.meta.env.BASE_URL + 'models/bau/', info = await (await fetch(pfad + name + '.json')).json() as Info, P = plan(info), R = info.regeln, lader = new TextureLoader();
  const arten = P.arten, kach = arten.map(a => ({ w: info.kacheln[a.kachel], m: a.mauer ? info.kacheln[a.mauer] : undefined })), dk = info.kacheln[R.dach.kachel], noise = rauschen(), fa = (i: number) => i ? String(i) : '';
  const B: Record<string, { t: Texture; gross: boolean }> = {}, geo: Record<string, BufferGeometry> = {}; let geladen = false, tot = false;
  /** Sorgt dafür, dass im Fach `fach` ein Bild liegt; ein kleines wird nur ersetzt, wenn das große verlangt ist */
  const bild = async (fach: string, klein: string | undefined, gross: string | undefined, willGross: boolean, farbe: boolean, breite = 0) => {
    const datei = willGross ? gross ?? klein : klein ?? gross; if (!datei || (B[fach] && (B[fach].gross || !willGross))) return;
    const t = await lader.loadAsync(pfad + datei); t.colorSpace = farbe ? SRGBColorSpace : NoColorSpace; t.anisotropy = opt.aniso ?? 4; if (breite) { t.wrapS = t.wrapT = RepeatWrapping; t.repeat.set(1 / breite, 1 / breite); }
    B[fach]?.t.dispose(); B[fach] = { t, gross: willGross || !klein };
  };
  const brauche = async (t: Tier) => {
    const s = STUFEN[t], x = info.tex, auf: Promise<unknown>[] = [bild('fc', x.fc_k, x.fc, s.voll, true), bild('form', x.form_k, x.form, s.voll, false), bild('dachC', dk.c_k, dk.c, s.voll, true, dk.breite)];
    kach.forEach((k, i) => { auf.push(bild('wandC' + fa(i), k.w.c_k, k.w.c, s.voll, true, k.w.breite)); if (s.voll) { auf.push(bild('wandN' + fa(i), undefined, k.w.n, true, false, k.w.breite)); if (k.m) auf.push(bild('mauerC' + fa(i), undefined, k.m.c, true, true), bild('mauerN' + fa(i), undefined, k.m.n, true, false)); } });
    if (s.voll) {
      auf.push(bild('c', x.c_k, x.c, s.gross, true), bild('n', x.n_k, x.n, s.gross, false), bild('orm', x.orm_k, x.orm, s.gross, false), bild('fn', undefined, x.fn, true, false), bild('dachN', undefined, dk.n, true, false, dk.breite), bild('dachOrm', undefined, dk.orm, true, false, dk.breite));
      if (!geladen) auf.push(new GLTFLoader().loadAsync(pfad + (info.glb ? info.glb.replace(/\.glb$/, '') : name) + '.glb')   /* Spielarten teilen sich über info.glb die Teile eines anderen Bausatzes; Teile, die dort fehlen, werden ausgelassen */.then(g => { g.scene.traverse(o => { const m = o as Mesh; if (m.isMesh) { m.geometry.computeBoundingSphere(); geo[m.name] = m.geometry; } }); geladen = true; }));
    }
    await Promise.all(auf);
    for (const k of Object.keys(B)) if (k.startsWith('mauer')) B[k].t.wrapS = B[k].t.wrapT = RepeatWrapping;
  };
  await brauche(tier);
  // Materialien: je ein voller und ein sparsamer Satz, erst gebaut, wenn gebraucht. Jede Wandart hat ihr eigenes Wandmaterial
  const uBlick = { value: new Vector4(0, 0, 1e9, STUFEN[tier].nah) }, uArt: Uni[] = arten.map((a, i) => ({ kitRausch: { value: noise }, kitMauer: { value: null }, kitMauerN: { value: null }, kitS: { value: new Vector4(a.abplatzen ?? 0, a.feucht ?? 0, a.algen ?? 0, a.flecken ?? 0) }, kitMauerB: { value: 1 / (kach[i].m?.breite ?? 1.8) }, /* Laufspuren: je Wandart einstellbar, sonst so stark wie die Wand fleckig ist */ kitL: { value: Math.max(0, Math.min(1, a.laufspuren ?? .1 + .9 * Math.min(1, a.flecken ?? 0))) }, kitBlick: uBlick })), uForm: Uni = { kitForm: { value: null }, kitBlick: uBlick }, uDach: Uni = { kitRausch: { value: noise } };
  const ersatz = new DataTexture(new Uint8Array([160, 100, 76, 255]), 1, 1, RGBAFormat); ersatz.colorSpace = SRGBColorSpace; ersatz.needsUpdate = true;   // Mauerwerk unter abgeplatztem Putz, wenn die Wandart kein eigenes Bild hat
  let V: { teile: MeshStandardMaterial; wand: MeshStandardMaterial[]; wandF: MeshStandardMaterial[]; flach: MeshStandardMaterial; dach: MeshStandardMaterial } | null = null, L: { wand: MeshLambertMaterial[]; flach: MeshLambertMaterial; dach: MeshLambertMaterial } | null = null;
  // Maske im Blaukanal des flachen Bildes: 1 = Akzentfarbe; ab Fassung 2 des Bausatzes heißt .5 Wandfarbe des Hauses
  const FORM = info.fassung >= 2 ? 'float kB = texture2D(kitForm, vMapUv).b; diffuseColor.rgb *= mix(mix(vec3(1.0), vKitFW, clamp(1.0 - abs(kB - .5) * 4.0, 0.0, 1.0)), vColor.rgb, smoothstep(.7, .9, kB));' : 'diffuseColor.rgb *= mix(vec3(1.0), vColor.rgb, texture2D(kitForm, vMapUv).b);', FW_V = 'attribute vec4 kitAux; varying vec3 vKitFW;', FW_R = 'vKitFW = kitAux.xyz;', FW_F = 'varying vec3 vKitFW; uniform sampler2D kitForm;';
  /** Schattenbild: nur zeichnen, was auch im Bild zu sehen ist (plastisch nah, flach fern), nicht beides */
  const tiefe = (ende: string) => { const m = new MeshDepthMaterial({ depthPacking: RGBADepthPacking }); m.onBeforeCompile = s => { s.uniforms.kitBlick = uBlick; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + KOPF_ORT + 'varying float vKitWeg;').replace('#include <project_vertex>', '#include <project_vertex>\n' + ende); }; m.customProgramCacheKey = () => 'kit-tiefe' + ende.length; return m; };
  const TN = tiefe(NUR_NAH), TF = tiefe(NUR_FERN);
  // Glas: wie stark es den Himmel spiegelt (Regel glas.spiegel, Vorgabe .3; Glastürme .8) und wie viel eigene Farbe dabei bleibt
  const spiegel = Math.max(.04, Math.min(1, P.R.glas?.spiegel ?? .3)), SPIEGEL = spiegel.toFixed(3), MATT = Math.min(.92, .45 + Math.max(0, spiegel - .3) * .7).toFixed(3), TON = Math.max(0, Math.min(1, P.R.glas?.ton ?? 0)).toFixed(3);
  const mats = () => {
    const s = STUFEN[K.tier]; uForm.kitForm.value = B.form?.t ?? null; uArt.forEach((u, i) => { u.kitMauer.value = B['mauerC' + fa(i)]?.t ?? ersatz; u.kitMauerN.value = B['mauerN' + fa(i)]?.t ?? null; });
    if (!s.voll) {
      if (!L) { L = { wand: uArt.map((u, i) => { const m = new MeshLambertMaterial({ vertexColors: true }); flicke(m, 'wand0' + fa(i), u, KOPF_V, RUMPF_V, KOPF_F, WETTER(false)); return m; }), flach: new MeshLambertMaterial({ vertexColors: true, alphaTest: .5 }), dach: new MeshLambertMaterial({ vertexColors: true, side: DoubleSide }) }; flicke(L.flach, 'flach0', uForm, FW_V, FW_R, FW_F, FORM); flicke(L.dach, 'dach0', uDach, 'varying vec2 vKitM;', 'vKitM = uv;', 'varying vec2 vKitM; uniform sampler2D kitRausch;', DACH); }
      L.wand.forEach((m, i) => { m.map = B['wandC' + fa(i)].t; }); L.flach.map = B.fc.t; L.dach.map = B.dachC.t; return;
    }
    if (!V) {
      const std = () => new MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0 }), ziegel = (f: string) => f.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = mix(texture2D( normalMap, vNormalMapUv ).xyz, texture2D( kitMauerN, vKitM * kitMauerB ).xyz, kP) * 2.0 - 1.0;');
      V = { teile: new MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0 }), wand: uArt.map((u, i) => { const m = std(); flicke(m, 'wand' + fa(i), u, KOPF_V + KOPF_ORT + KOPF_WEG, RUMPF_V, KOPF_F + KOPF_WEG, RASTER_NAH + WETTER(true), B['mauerN' + fa(i)] ? ziegel : undefined, NUR_NAH); return m; }), wandF: uArt.map((u, i) => { const m = std(); flicke(m, 'wandF' + fa(i), u, KOPF_V + KOPF_ORT + KOPF_WEG, RUMPF_V, KOPF_F + KOPF_WEG, RASTER_FERN + WETTER(true), B['mauerN' + fa(i)] ? ziegel : undefined, NUR_FERN); return m; }), flach: new MeshStandardMaterial({ vertexColors: true, alphaTest: .5, roughness: 1, metalness: 0 }), dach: new MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, side: DoubleSide }) };
      flicke(V.teile, 'teile', { kitBlick: uBlick }, KOPF_ORT + KOPF_WEG + 'attribute vec3 kitWand; attribute vec3 kitAkzent; varying vec3 vKitWand; varying vec3 vKitAkzent;', 'vKitWand = kitWand; vKitAkzent = kitAkzent;', KOPF_WEG + 'varying vec3 vKitWand; varying vec3 vKitAkzent;', RASTER_NAH + 'diffuseColor.rgb *= mix(mix(vec3(1.0), vKitWand, vColor.r), vKitAkzent, vColor.g);',
        f => f.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n float kitGlas = texelRoughness.b; material.roughness = mix(material.roughness, .05, kitGlas); vec3 kitSp = vec3(' + SPIEGEL + ') * mix(vec3(1.0), diffuseColor.rgb / max(max(diffuseColor.r, diffuseColor.g), max(diffuseColor.b, .004)), ' + TON + '); material.specularColor = mix(material.specularColor, kitSp, kitGlas); material.specularColorBlended = mix(material.specularColorBlended, kitSp, kitGlas); material.diffuseContribution *= 1.0 - ' + MATT + ' * kitGlas;'), NUR_NAH);
      // Glas in der flachen Fassung (ab Fassung 2): die Maske ist dort belegt, Glas verrät sich durch seine Glätte und spiegelt dann wie im plastischen Teil
      flicke(V.flach, 'flach', uForm, KOPF_ORT + KOPF_WEG + FW_V, FW_R, KOPF_WEG + FW_F, RASTER_FERN + FORM, (info.fassung ?? 1) >= 2 ? f => f.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n float kitGlas = 1.0 - smoothstep(.09, .2, texelRoughness.g); material.roughness = mix(material.roughness, .05, kitGlas); vec3 kitSp = vec3(' + SPIEGEL + ') * mix(vec3(1.0), diffuseColor.rgb / max(max(diffuseColor.r, diffuseColor.g), max(diffuseColor.b, .004)), ' + TON + '); material.specularColor = mix(material.specularColor, kitSp, kitGlas); material.specularColorBlended = mix(material.specularColorBlended, kitSp, kitGlas); material.diffuseContribution *= 1.0 - ' + MATT + ' * kitGlas;') : undefined, NUR_FERN);
      flicke(V.dach, 'dach', uDach, 'varying vec2 vKitM;', 'vKitM = uv;', 'varying vec2 vKitM; uniform sampler2D kitRausch;', DACH);
    }
    V.teile.map = B.c.t; V.teile.normalMap = B.n.t; V.teile.roughnessMap = V.teile.aoMap = B.orm.t;
    V.wand.forEach((m, i) => { m.map = V!.wandF[i].map = B['wandC' + fa(i)].t; m.normalMap = V!.wandF[i].normalMap = B['wandN' + fa(i)]?.t ?? null; }); V.flach.map = B.fc.t; V.flach.normalMap = B.fn?.t ?? null; V.flach.roughnessMap = V.flach.aoMap = B.form.t;
    V.dach.map = B.dachC.t; V.dach.normalMap = B.dachN?.t ?? null; V.dach.roughnessMap = V.dach.aoMap = B.dachOrm?.t ?? null;
  };
  const lebend = new Set<Zelle>();
  const netz = (f: Flach) => { const b = new BufferGeometry(); b.setAttribute('position', new BufferAttribute(f.pos, 3)); b.setAttribute('normal', new BufferAttribute(f.norm, 3)); b.setAttribute('uv', new BufferAttribute(f.uv, 2)); b.setAttribute('color', new BufferAttribute(f.col, 3)); if (f.aux) b.setAttribute('kitAux', new BufferAttribute(f.aux, 4)); if (f.ort) b.setAttribute('kitHaus', new BufferAttribute(f.ort, 3)); b.setIndex(new BufferAttribute(f.idx, 1)); return b; };
  /** Stellt eine Zelle auf k plastische Ringe um; den Rest zeichnet sie flach */
  const schalte = (z: Zelle, k: number) => {
    const s = STUFEN[K.tier], g = z.g, m = s.voll ? V! : L!; z.k = k;
    if (k > 0 && !z.teile && geladen) { // Fenster, Türen, Gesimse: je Teil ein Aufruf für alle Stücke der Zelle
      z.teile = g.teile.flatMap(t => { const src = geo[info.teile[t.i].name]; if (!src) return []; const b = new BufferGeometry(); for (const a of ['position', 'normal', 'uv', 'color']) b.setAttribute(a, src.getAttribute(a)); b.setIndex(src.index); const ib = new InstancedInterleavedBuffer(t.farbe, 9); b.setAttribute('kitWand', new InterleavedBufferAttribute(ib, 3, 0)); b.setAttribute('kitAkzent', new InterleavedBufferAttribute(ib, 3, 3)); b.setAttribute('kitHaus', new InterleavedBufferAttribute(ib, 3, 6)); const im = new InstancedMesh(b, V!.teile, t.lage.length / 16); im.instanceMatrix = new InstancedBufferAttribute(t.lage, 16); im.computeBoundingSphere(); im.userData.marken = t.marken; im.receiveShadow = true; im.customDepthMaterial = TN; z.group.add(im); return [im]; });
    }
    const kk = z.teile ? k : 0;   // die flache Fassung bleibt ganz im Aufruf: was plastisch zu sehen ist, blendet ihr Programm aus
    for (const w of z.waende) { const a = w.g.nah.marken; w.nah.geometry.setDrawRange(0, a[kk]); w.nah.visible = a[kk] > 0; w.fern.visible = w.g.fern.idx.length > 0; w.nah.material = m.wand[w.m] ?? m.wand[0]; w.fern.material = s.voll ? V!.wandF[w.m] ?? V!.wandF[0] : m.wand[w.m] ?? m.wand[0]; }
    z.flach.visible = g.flach.idx.length > 0; z.flach.material = m.flach; z.dach.material = m.dach;
    for (const t of z.teile ?? []) { t.count = (t.userData.marken as number[])[kk]; t.visible = t.count > 0; t.castShadow = s.schatten; }
  };
  const K: Kit & { tier: Tier } = {
    name, info, plan: P, tier,
    stelle(zellen) {
      const G = new Group(); G.userData.zellen = [];
      for (const g of zellen) {
        const group = new Group(), waende = [{ m: 0, nah: g.wandNah, fern: g.wandFern }, ...(g.waende ?? [])].map(w => { const nah = new Mesh(netz(w.nah)), fern = new Mesh(netz(w.fern)); nah.customDepthMaterial = TN; fern.customDepthMaterial = TF; fern.userData.kitFern = true; return { m: w.m, g: w, nah, fern }; }), flach = new Mesh(netz(g.flach)), dach = new Mesh(netz(g.dach)); flach.userData.kitFern = true;
        const b = [1e9, 1e9, -1e9, -1e9]; for (const w of waende) { if (!w.g.fern.idx.length) continue; w.fern.geometry.computeBoundingBox(); const bb = w.fern.geometry.boundingBox!; b[0] = Math.min(b[0], bb.min.x); b[1] = Math.min(b[1], bb.min.z); b[2] = Math.max(b[2], bb.max.x); b[3] = Math.max(b[3], bb.max.z); }
        for (const m of [...waende.flatMap(w => [w.nah, w.fern]), dach]) m.castShadow = m.receiveShadow = true; flach.receiveShadow = true; group.add(...waende.flatMap(w => [w.nah, w.fern]), flach, dach);
        const z: Zelle = { g, group, nah: waende[0].nah, fern: waende[0].fern, waende, flach, dach, teile: null, b, k: 0 }; lebend.add(z); (G.userData.zellen as Zelle[]).push(z); G.add(group); schalte(z, STUFEN[K.tier].nah);
      }
      return G;
    },
    entferne(G) { for (const z of (G.userData.zellen ?? []) as Zelle[]) { lebend.delete(z); for (const m of netze(z)) m.geometry.dispose(); } G.removeFromParent(); },
    blick(x, z) { const s = STUFEN[K.tier]; ich = [x, z]; uBlick.value.set(x, z, s.weit, s.nah); for (const c of lebend) { const d = Math.hypot(Math.max(c.b[0] - x, 0, x - c.b[2]), Math.max(c.b[1] - z, 0, z - c.b[3])), k = d < s.weit * (c.k ? 1.1 : 1) ? s.nah : 0; if (k !== c.k) schalte(c, k); } },
    async set({ tier: t }) { if (t === K.tier || tot) return; const ziel = wunsch = t; await brauche(t); if (ziel !== wunsch || tot) return; K.tier = t; mats(); uBlick.value.w = STUFEN[t].nah; for (const z of lebend) schalte(z, STUFEN[t].nah); if (ich) K.blick(ich[0], ich[1]); },
    dispose() { tot = true; for (const z of [...lebend]) for (const m of netze(z)) m.geometry.dispose(); lebend.clear(); for (const b of Object.values(B)) b.t.dispose(); noise.dispose(); ersatz.dispose(); TN.dispose(); TF.dispose(); for (const g of Object.values(geo)) g.dispose(); for (const m of [...Object.values(V ?? {}), ...Object.values(L ?? {})].flat()) (m as Material).dispose(); },
  };
  const netze = (z: Zelle) => [...z.waende.flatMap(w => [w.nah, w.fern]), z.flach, z.dach, ...(z.teile ?? [])];
  let wunsch: Tier = tier, ich: number[] | null = null; mats();
  return K;
}
