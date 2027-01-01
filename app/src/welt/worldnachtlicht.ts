// Tageszeit der 3D-Welt, Teil 2: Zeichnen mit three. Lichtkarte für alle beleuchteten Materialien, Lampenköpfe als leuchtende Punkte, Nachthimmel mit Mond und Sternen, Licht am Rad.
// Muss geladen sein, bevor das erste Material übersetzt wird (World.tsx bindet es oben ein): Es ergänzt zwei Programmstücke von three, damit Straße, Häuser, Bäume und Menschen dieselben Lampen sehen, ohne dass jedes Material davon wissen muss
import { BackSide, BufferAttribute, Color, CustomBlending, DataTexture, DynamicDrawUsage, EquirectangularReflectionMapping, HalfFloatType, InstancedBufferAttribute, InstancedBufferGeometry, LinearFilter, Group, Mesh, OneFactor, PMREMGenerator, RGBAFormat, ShaderChunk, ShaderLib, ShaderMaterial, SphereGeometry, Texture, Vector3, WebGLRenderTarget, type Material, type Object3D, type PerspectiveCamera, type WebGLRenderer } from 'three';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import { FAHRLICHT /* Leben: */, lampenkarte, KARTE_HOCH, koepfeNah, lampenlisten, lampenstand, NACHT_ENDE, NACHT_KOPF, SPIEGEL, tuerlampen, wegelampen, WERTE_ZAHL, zeitwerte, type Zeit } from './worldnacht';
import { reklamebild } from './worldreklamebild';
import { sky, type Sky, type SkyKind } from './worldsky';
import type { Tier } from './worldtier';

/** Gemeinsame Werte aller Materialien. three kopiert beim Anlegen eines Programms jeden Wert, ein Float32Array aber nur als Verweis: Eine Änderung hier gilt sofort überall */
const W = new Float32Array(WERTE_ZAHL * 4), SP = new Float32Array(SPIEGEL * 12);
/** Kantenlänge der Karte in Feldern und Metern */
const N: Record<Tier, number> = { 0: 128, 1: 160, 2: 256, 3: 256 }, LANG = 320;
class Karte extends DataTexture { /* Alle Materialien teilen sich dieses eine Bild */ clone() { return this; } }
const karte = new Karte(new Uint8Array(4), 1, 1, RGBAFormat); karte.minFilter = karte.magFilter = LinearFilter; karte.generateMipmaps = false; karte.needsUpdate = true;

if (!ShaderChunk.lights_pars_begin.includes('nachtW')) {
  ShaderChunk.lights_pars_begin += NACHT_KOPF; ShaderChunk.lights_fragment_end += NACHT_ENDE;
  ShaderChunk.uv_pars_vertex += '\n#ifdef NACHT_FLUT\nvarying float vNachtHoch;\n#endif'; ShaderChunk.project_vertex += '\n#ifdef NACHT_FLUT\nvNachtHoch = (modelMatrix * vec4(transformed, 1.0)).y - modelMatrix[3].y;\n#endif';
}
{ for (const k of ['standard', 'physical', 'lambert', 'phong'] as const) { const u = ShaderLib[k].uniforms as Record<string, { value: unknown }>; u.nachtW = { value: W }; u.nachtR = { value: SP }; u.nachtK = { value: karte }; }
}
/** Wahrzeichen, Kirchen, Bahnhöfe: werden nachts von unten warm angestrahlt */
export const angestrahlt = (m: Material) => { m.defines = { ...(m.defines ?? {}), NACHT_FLUT: '' }; };
/** Einfache Hausblöcke in der Ferne mit dem Fensterbild aus klotz.ts */
export const klotzfenster = <M extends Material>(m: M): M => { m.defines = { ...(m.defines ?? {}), NACHT_KLOTZ: '' }; return m; };

const HIMMEL = /* glsl */`
  uniform vec3 mond; uniform float stadt; uniform float sterne;
  float hz(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float rau(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hz(vec3(i, 1.)), hz(vec3(i + vec2(1., 0.), 1.)), f.x), mix(hz(vec3(i + vec2(0., 1.), 1.)), hz(vec3(i + 1., 1.)), f.x), f.y); }
  vec3 nachthimmel(vec3 d, float voll) {
    float y = max(d.y, 0.), az = atan(d.z, d.x); vec3 c = mix(vec3(.013, .018, .033), vec3(.0035, .0062, .016), pow(y, .42));
    float dunst = exp(-y * 5.5) * (.62 + .38 * sin(az * 2. + 1.3) * sin(az * 3. + .4)), wo = 0.; c += vec3(.105, .06, .028) * stadt * dunst;
    if (voll > 0.) {
      vec2 w = d.xz / (y + .16); float n = rau(w * 1.1) * .5 + rau(w * 2.7 + 7.) * .3 + rau(w * 6.1 + 3.) * .2; /* über der Stadt mehr Wolken, im Gebirge fast klar */ float kl = .15 * (1. - stadt); wo = smoothstep(.5 + kl, .82 + kl, n) * smoothstep(.0, .12, y);
      float m = dot(d, mond), hof = exp((m - 1.) * 900.) * .045 + exp((m - 1.) * 60.) * .022;
      if (sterne > 0.) { vec3 q = d * 150., z = floor(q), f = fract(q) - .5; float h = hz(z), hell = step(.98 - .012 * (1. - stadt), h) * (.42 + 5. * pow(fract(h * 733.), 7.)); vec2 v = vec2(fract(h * 91.), fract(h * 57.)) - .5; c += mix(vec3(1., .82, .62), vec3(.7, .82, 1.), fract(h * 311.)) * hell * smoothstep(.2, .02, length(f - vec3(v.x, v.y, 0.) * .5)) * smoothstep(.02, .2, y) * (1. - .85 * stadt) * (1. - wo) * 1.25; }
      if (sterne > 0. && m > .9995) { vec3 r = normalize(cross(mond, vec3(0., 1., 0.))), o = cross(r, mond); vec2 p = vec2(dot(d, r), dot(d, o)) / .0092; float a = dot(p, p); if (a < 1.) c = mix(c, vec3(1.5, 1.42, 1.25) * (.72 + .28 * smoothstep(.35, .6, rau(p * 2.3 + 4.))) * sqrt(1. - .5 * a), smoothstep(1., .86, a) * (1. - .6 * wo)); }
      c = mix(c, vec3(.012, .015, .024) + vec3(.07, .042, .022) * stadt * exp(-y * 2.2) + vec3(.35, .4, .5) * hof, wo * .75) + vec3(.8, .88, 1.) * hof * sterne;
    }
    return c; }`;
/** Nachthimmel aus der Formel: kein Bild zu laden. Der Mond steht als "Sonne" am Himmel und wirft weiche, schwache Schatten */
export function nachthimmel(gl: WebGLRenderer, o: { tier: Tier; toward: Vector3; ground: Color; stadt?: number }): Sky {
  const az = Math.atan2(o.toward.z, o.toward.x), /* so tief, dass man ihn beim Fahren sieht: Die Kamera reicht rund 25 Grad über den Horizont */ el = 17 * Math.PI / 180, dir = new Vector3(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)), stadt = { value: o.stadt ?? .5 }, uni = { mond: { value: dir }, stadt, sterne: { value: o.tier > 0 ? 1 : 0 } }, fog = new Color(.026, .025, .032);
  const mat = new ShaderMaterial({ side: BackSide, fog: false, depthWrite: false, uniforms: { ...uni, dunst: { value: fog } }, vertexShader: 'varying vec3 vDir; void main() { vDir = mat3(modelMatrix) * position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: HIMMEL + 'uniform vec3 dunst; varying vec3 vDir; void main() { vec3 d = normalize(vDir); gl_FragColor = vec4(mix(dunst, nachthimmel(d, 1.), smoothstep(-.02, .03, d.y)), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const dome = new Mesh(new SphereGeometry(1, 48, 24), mat); dome.frustumCulled = false; dome.renderOrder = -1000; dome.scale.setScalar(60000);
  const rt = new WebGLRenderTarget(256, 128, { type: HalfFloatType, depthBuffer: false }); rt.texture.mapping = EquirectangularReflectionMapping;
  /* Das Umgebungslicht: der Himmel selbst wäre fast schwarz, in echt helfen Straßenlicht und Dunst über der Stadt mit */
  const quad = new FullScreenQuad(new ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: { ...uni, ground: { value: o.ground } }, vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: HIMMEL + 'uniform vec3 ground; varying vec2 vUv; void main() { float lon = (vUv.x - .5) * 6.2831853, lat = (vUv.y - .5) * 3.1415927; vec3 d = vec3(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon)); gl_FragColor = vec4(mix(nachthimmel(d, 0.) + vec3(.024, .026, .035), vec3(.034, .03, .027) + ground * .05, step(lat, 0.)), 1.); }' }));
  const was = gl.getRenderTarget(); gl.setRenderTarget(rt); quad.render(gl); gl.setRenderTarget(was); const pm = new PMREMGenerator(gl), environment = pm.fromEquirectangular(rt.texture).texture; pm.dispose(); rt.dispose(); quad.material.dispose(); quad.dispose();
  return { kind: 'nacht', background: new Texture(), dome, environment, sun: { dir, colour: new Color(.62, .76, 1), intensity: .24, soft: 1.6, shade: .9 }, ambient: { sky: new Color(.82, .95, 1.5), ground: new Color(.5, .45, .4), intensity: .13 }, fog, visibility: 40, dispose() { environment.dispose(); mat.dispose(); dome.geometry.dispose(); } };
}
/** Der Himmel zu einer Tageszeit. wetter: was der Ort am Tag hat */
export const himmelZu = (gl: WebGLRenderer, zeit: Zeit, wetter: SkyKind, o: { tier: Tier; toward: Vector3 }): Promise<Sky> => zeit === 'nacht' ? Promise.resolve(nachthimmel(gl, { ...o, ground: new Color(.16, .15, .11) })) : sky(gl, zeit === 'abend' ? 'abend' : zeit === 'daemmerung' ? 'daemmerung' : wetter, o);

export type Nachtfigur = { wurzel: Object3D; rad: boolean; ich: boolean };
const KOEPFE: Record<Tier, number> = { 0: 90, 1: 180, 2: 360, 3: 560 }, SPRUNG = 28, FIG = 96 + FAHRLICHT.max /* Leben: Autolampen */, AMPELFARBE = [[1, .08, .03], [1, .5, .04], [.04, .95, .55]];

export function nachtwelt(o: { tier: Tier; /** Kühle und Leuchtschilder der Gegend, siehe fensterart */ neon: number; /** Stellen entlang der Strecke, siehe wegelampen */ strecke?(): ArrayLike<number>; lat?: number; lon?: number; /** Linksverkehr */ links?: boolean }) {
  const RB = reklamebild({ tier: o.tier, lat: o.lat ?? 0, lon: o.lon ?? 0, links: !!o.links, still: typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion:reduce)').matches }); let spiegelt = 0;
  let tier = o.tier, zeit: Zeit = 'tag', w = zeitwerte('tag'), cx = Infinity, cz = Infinity, war = -1, takt = 0, fest = 0, da: { b: Uint8Array<ArrayBuffer>; a: Float32Array<ArrayBuffer>; n: number } | null = null; const laeden: Float32Array[] = [], MAX = KOEPFE[3] + FIG;
  // Lampenköpfe: ein Viereck je Lampe, immer zur Kamera gedreht, das Licht addiert sich. Ein Zeichenaufruf für alle
  const ort = new InstancedBufferAttribute(new Float32Array(MAX * 4), 4), farbe = new InstancedBufferAttribute(new Float32Array(MAX * 4), 4), wohin = new InstancedBufferAttribute(new Float32Array(MAX * 2), 2); for (const a of [ort, farbe, wohin]) a.setUsage(DynamicDrawUsage);
  const g = new InstancedBufferGeometry(); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setAttribute('aOrt', ort); g.setAttribute('aFarbe', farbe); g.setAttribute('aWohin', wohin); g.instanceCount = 0;
  const U = { uPix: { value: .0012 }, uHell: { value: 1 }, uHof: { value: 1 } };
  const m = new ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: CustomBlending, blendSrc: OneFactor, blendDst: OneFactor,
    vertexShader: `attribute vec4 aOrt; attribute vec4 aFarbe; attribute vec2 aWohin; uniform float uPix; varying vec2 vQ; varying vec3 vF; varying float vK;
      void main() { vec3 zu = cameraPosition - aOrt.xyz; float weit = max(length(zu), .1), klein = weit * uPix * 1.1, kern = max(aOrt.w, klein); vec3 v = (viewMatrix * vec4(aOrt.xyz + zu / weit * min(.3 + aOrt.w, weit * .3), 1.)).xyz;
        float r = aOrt.w > klein ? aOrt.w * 5. : klein * 3.2; vQ = position.xy; vK = kern / r; float duenn = min(1., aOrt.w / klein);
        vF = aFarbe.rgb * aFarbe.w * mix(1., duenn, .55) * smoothstep(430., 330., weit); if (dot(aWohin, aWohin) > .1) vF *= smoothstep(-.05, .75, dot(normalize(aWohin), zu.xz / weit)); v.xy += position.xy * r; gl_Position = projectionMatrix * vec4(v, 1.); }`,
    fragmentShader: `uniform float uHell; uniform float uHof; varying vec2 vQ; varying vec3 vF; varying float vK; void main() { float d = length(vQ); if (d > 1.) discard; float kern = smoothstep(vK * 1.05, vK * .6, d), hof = pow(1. - d, 3.2) * uHof / (1. + 9. * d); gl_FragColor = vec4(vF * uHell * (kern * 2.6 + hof * .42), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
  const punkte = new Mesh(g, m); punkte.name = 'Lampenköpfe'; punkte.frustumCulled = false; punkte.renderOrder = 5; punkte.visible = false; punkte.castShadow = punkte.receiveShadow = false; const gruppe = new Group(); gruppe.name = 'Nacht'; gruppe.add(punkte, RB.gruppe);
  const V = new Vector3(), setz = (i: number, x: number, y: number, z: number, r: number, f: ArrayLike<number>, kraft: number, hx = 0, hz = 0) => { ort.setXYZW(i, x, y, z, r); farbe.setXYZW(i, f[0], f[1], f[2], kraft); wohin.setXY(i, hx, hz); };
  const malen = (x: number, y: number, z: number) => {
    const n = N[tier]; if (!da || da.n !== n) { da = { b: new Uint8Array(n * n * 4), a: new Float32Array(n * n * 4), n }; karte.dispose(); karte.image = { data: da.b, width: n, height: n }; }
    const feld = LANG / n, x0 = Math.round((x - LANG / 2) / feld) * feld, z0 = Math.round((z - LANG / 2) / feld) * feld; for (let i = laeden.length - 1; i >= 0; i--) if (Math.hypot(laeden[i][0] - x, laeden[i][2] - z) > 1500) laeden.splice(i, 1);
    const alle: ArrayLike<number>[] = [...lampenlisten(), ...laeden]; if (o.strecke) alle.push(wegelampen(o.strecke(), x, z, LANG * .6, koepfeNah(alle, x, z, LANG * .6, 400))); lampenkarte(alle, n, x0, z0, feld, y, da.b, da.a); karte.needsUpdate = true; W[4] = x0; W[5] = z0; W[6] = 1 / LANG; W[7] = y; cx = x; cz = z; war = lampenstand() + laeden.length;
    const l = koepfeNah(alle, x, z, 430, KOEPFE[tier]); fest = l.length; l.forEach((q, i) => setz(i, q[0], q[1], q[2], q[6], [q[3], q[4], q[5]], 1.5)); for (const a of [ort, farbe, wohin]) a.needsUpdate = true;
  };
  const N0 = {
    gruppe, /** Leuchtreklame und Ampeln einer Kachel aufstellen, siehe worldreklamebild.ts */ kachel: RB.kachel, schilderzahl: RB.zahl, get zeit() { return zeit; }, get werte() { return w; },
    /** Türen und Läden eben gebauter Häuser: Ihr Licht fällt auf den Gehweg */
    tueren(l?: Float32Array | null) { if (!l?.length) return; const q = tuerlampen(l, o.neon); if (q.length) laeden.push(Float32Array.from(q)); },
    setze(z: Zeit) { zeit = z; w = zeitwerte(z); W[0] = w.lampen; W[1] = w.fenster; W[2] = w.scheiben; W[3] = w.nacht; W[19] = w.flut * 1.1; U.uHell.value = w.koepfe; RB.setze(w); SP.fill(0); punkte.visible = w.nacht > 0; if (!w.nacht) W[11] = W[15] = 0; cx = Infinity; },
    set(p: { tier: Tier }) { tier = p.tier; RB.set(p); SP.fill(0); cx = Infinity; },
    /** Jedes Bild, nach Figuren und Kamera. leuchten: die Nachbearbeitung macht selbst einen Schein, dann genügt ein kleiner Hof */
    update(dt: number, cam: PerspectiveCamera, figuren: Iterable<Nachtfigur>, hoehePx: number, leuchten: boolean) {
      if (!w.nacht) return; const e = cam.position; takt -= dt; U.uPix.value = 2 * Math.tan(cam.fov * Math.PI / 360) / Math.max(200, hoehePx); U.uHof.value = leuchten ? .7 : 1.25;
      if (Math.hypot(e.x - cx, e.z - cz) > SPRUNG || takt <= 0 && war !== lampenstand() + laeden.length) { takt = .5; malen(e.x, e.y, e.z); }
      if ((spiegelt -= dt) <= 0) { spiegelt = .12; RB.spiegeln(SP, cam, w.lampen); }
      let i = fest; const bis = fest + FIG - FAHRLICHT.max - 2; W[11] = W[15] = 0; RB.lichter(e, 28, (x, y, z, f, hx, hz) => setz(i++, x, y, z, .1, AMPELFARBE[f], 1.1, hx, hz));
      for (const f of figuren) { const p = f.wurzel.position; V.set(0, 0, 1).applyQuaternion(f.wurzel.quaternion); const { x: hx, y: hy, z: hz } = V;
        if (f.ich) { W[8] = p.x - hx * .9; W[9] = p.y + 2.7; W[10] = p.z - hz * .9; W[11] = 1.5 * w.nacht * (f.rad ? .75 : 1); if (f.rad) { W[12] = p.x + hx * .62; W[13] = p.y + .98; W[14] = p.z + hz * .62; W[15] = 7 * w.lampen; const l = Math.hypot(hx, hy - .1, hz); W[16] = hx / l; W[17] = (hy - .1) / l; W[18] = hz / l; } }
        if (f.rad && i < bis) { setz(i++, p.x + hx * .5, p.y + .95, p.z + hz * .5, .019, [.95, .97, 1], 4, hx, hz); setz(i++, p.x - hx * .36, p.y + .8, p.z - hz * .36, .016, [1, .03, .01], 3.4, -hx, -hz); } }
      /* Leben: */ for (let k = 0; k < FAHRLICHT.n; k++) { const L = FAHRLICHT.d, q = k * 10; V.set(L[q + 4], L[q + 5], L[q + 6]); setz(i++, L[q], L[q + 1], L[q + 2], L[q + 3], [V.x, V.y, V.z], L[q + 7], L[q + 8], L[q + 9]); }
      for (const a of [ort, farbe, wohin]) { a.clearUpdateRanges(); a.addUpdateRange(fest * a.itemSize, (i - fest) * a.itemSize); if (i > fest || a.version === 0) a.needsUpdate = true; } if (takt === .5) for (const a of [ort, farbe, wohin]) { a.clearUpdateRanges(); a.needsUpdate = true; } g.instanceCount = i;
    },
    stats: () => ({ koepfe: fest, quellen: [...lampenlisten()].reduce((s, l) => s + l.length / 10, 0), laeden: laeden.reduce((s, l) => s + l.length / 10, 0), hoch: KARTE_HOCH }),
    dispose() { N0.setze('tag'); RB.dispose(); laeden.length = 0; g.dispose(); m.dispose(); gruppe.removeFromParent(); },
  };
  return N0;
}
