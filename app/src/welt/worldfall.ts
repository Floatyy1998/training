// Wasserfälle der 3D-Welt: fallendes Wasser, Gischt am Fuß und das schäumende Becken darunter. Wird von marks() in worldmark.ts mitgeführt, World.tsx weiß davon nichts.
// Zwei Bauarten: "kante" (freier Fall über eine Felskante, vom Rinnsal bis zum Vorhang von 1,7 km) und "lauf" (Kaskade, die am gezeichneten Hang herunterläuft).
// Das Muster läuft nicht einfach durch: Jeder Tropfen trägt die Zeit, zu der er die Kante verließ. Weil Wasser beim Fallen schneller wird, ziehen sich die Flocken nach unten von selbst in die Länge.
// Dritte Art: "lauf" mit "wand" (Lauterbrunnen): Vor den zu flachen Hang der Höhendaten kommt eine senkrechte Felswand, das Wasser fällt frei davor.
// Das Rauschen entsteht beim ersten Fall im Speicher (128 mal 128 Punkte). Nur die Felswand lädt zwei kleine Bilder (public/world/fels/dolomit_ck, kalk_nk).
import { BufferAttribute, BufferGeometry, Color, DataTexture, DoubleSide, Group, LinearFilter, LinearMipmapLinearFilter, Mesh, MeshStandardMaterial, RepeatWrapping, RGBAFormat, TextureLoader, type Camera, type Object3D, type Texture } from 'three';
import { FAELLE, type Fall } from './faelle.ts';
import { freieRinge, netzBecken, netzGischt, netzKante, netzLauf, netzSturz, netzWand, type Falle, type Fuss } from './fallnetz.ts';
import { weltdatei } from './weltquelle.ts';
import type { Blickziel } from './worldmark';
import type { Tier } from './worldtier';

/** Nach so vielen Sekunden wiederholt sich das Muster: alle Geschwindigkeiten sind ganze Vielfache davon */
const TAKT = 48;

/** Gekacheltes Rauschen: vier Kanäle, jeder feiner als der vorige */
function rauschen(): DataTexture {
  const N = 128, d = new Uint8Array(N * N * 4), h = (a: number, b: number, k: number) => { let v = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(k, 1442695041); v = Math.imul(v ^ v >>> 13, 1274126177); return ((v ^ v >>> 16) >>> 0) / 4294967295; };
  const lage = (x: number, y: number, n: number, k: number) => { const fx = x / N * n, fy = y / N * n, a = Math.floor(fx), b = Math.floor(fy), s = fx - a, t = fy - b, u = s * s * (3 - 2 * s), v = t * t * (3 - 2 * t), p = (i: number, j: number) => h((a + i) % n, (b + j) % n, k); return (p(0, 0) * (1 - u) + p(1, 0) * u) * (1 - v) + (p(0, 1) * (1 - u) + p(1, 1) * u) * v; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) for (let c = 0; c < 4; c++) { const n = [4, 8, 16, 32][c]; d[(y * N + x) * 4 + c] = Math.round(255 * Math.min(1, Math.max(0, .62 * lage(x, y, n, c) + .38 * lage(x, y, n * 2, c + 9)))); }
  const t = new DataTexture(d, N, N, RGBAFormat); t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}

type Foto = { c: Texture; n: Texture; da: boolean };
type Art = 'wasser' | 'gischt' | 'becken' | 'fels' | 'wand';
/** Fallendes Wasser. vFall: Meter quer, Sekunden seit der Kante, Anteil der Fallhöhe, Rand (0 am Saum, 1 innen) */
const FARBE: Record<Art, string> = {
  wasser: `
	float q = vFall.x, t = vFall.y - uZeit, s = vFall.z;
	float grob = texture2D( tFall, vec2( q / 71.0, t / 24.0 ) ).r, bahn = texture2D( tFall, vec2( q / 23.0 + .37, t / 12.0 ) ).g;
	float str = texture2D( tFall, vec2( q / 7.3, t / 6.0 + bahn * .3 ) ).b, fein = texture2D( tFall, vec2( q / 2.9 + .19, t / 3.0 ) ).a;
	float voll = uMenge + ( grob - .5 ) * .8 + ( bahn - .5 ) * 1.15;
	float dicht = voll + ( str - .5 ) * ( .75 + .5 * s ) + ( fein - .5 ) * ( .25 + .45 * s );
	float a = smoothstep( .16, .62, dicht ) * smoothstep( 0.0, .55, vFall.w + ( str - .5 ) * .5 );
	/* vor der Kante liegt das Wasser glatt und geschlossen, erst im Fall reißt es auf */
	float glatt = 1.0 - smoothstep( -.6, .12, vFall.y ); a = mix( a, vFall.w * ( .80 + .20 * bahn ), glatt );
	float hell = .50 + .52 * smoothstep( .20, 1.05, dicht ) + .20 * ( fein - .5 ) + .14 * ( str - .5 );
	/* an der Kante noch grünes, glattes Wasser, danach weiß zerrissen */
	vec3 f = mix( uTon, vec3( hell * .97, hell, hell * 1.02 ), smoothstep( .02, .55, vFall.y ) );
	/* unten löst sich der Vorhang in Dunst auf */
	a *= mix( 1.0, .80, s ); f = mix( f, vec3( .86, .89, .91 ), .35 * s * s );
	diffuseColor = vec4( f, a * vDa );`,
  gischt: `
	vec2 p = vFall.xy; float r = length( p ), n = texture2D( tFall, p * .19 + vec2( vFall.z, vFall.z * .7 - uZeit / 16.0 ) ).g * .6 + texture2D( tFall, p * .43 + vec2( vFall.z * 3.1, vFall.z - uZeit / 12.0 ) ).b * .4;
	float a = smoothstep( 1.0, .1, r + ( .5 - n ) * .9 );
	diffuseColor = vec4( vec3( .90, .925, .94 ), a * a * vFall.w * vDa );`,
  becken: `
	vec2 p = vFall.xy; float s1 = texture2D( tFall, vec2( p.x / 34.0 - uZeit / 12.0, p.y / 21.0 ) ).g, s2 = texture2D( tFall, vec2( p.x / 13.0 - uZeit / 8.0, p.y / 9.0 + s1 * .5 ) ).b, s3 = texture2D( tFall, vec2( p.x / 4.1 - uZeit / 4.0, p.y / 3.3 + s2 * .4 ) ).a;
	float schaum = smoothstep( .42, .80, vFall.z * .75 + ( s1 - .5 ) * .7 + ( s2 - .5 ) * .6 + ( s3 - .5 ) * .4 + .18 );
	diffuseColor = vec4( mix( uTon * ( .8 + .5 * s2 ), vec3( .82, .86, .87 ), schaum ), vDa );`,
  /* nasser, dunkler Fels: Bänke quer, Streifen längs, am Rand unregelmäßig ausgefranst, auf flachem Boden moosig */
  fels: `
	vec2 p = vFall.xy; float n1 = texture2D( tFall, p / vec2( 31.0, 43.0 ) ).g, n2 = texture2D( tFall, p / vec2( 9.0, 5.0 ) + n1 ).b, n3 = texture2D( tFall, p / vec2( 3.1, 2.3 ) ).a, zug = texture2D( tFall, p / vec2( 4.0, 37.0 ) + .3 ).b;
	float a = smoothstep( .10, .42, vFall.w + ( n2 - .5 ) * .55 + ( n3 - .5 ) * .25 );
	vec3 f = vec3( .062, .058, .052 ) * ( .45 + .9 * n2 + .6 * n3 ) * ( .7 + .6 * zug ); f = mix( vec3( .045, .062, .024 ) * ( .6 + n3 ), f, clamp( vFall.z + ( n1 - .4 ) * .9, 0.0, 1.0 ) );
	diffuseColor = vec4( f, a * .94 );`,
  /* Kalkwand: grau, ockerfarbene Flecken, dunkle Wasserstreifen von oben, waagrechte Bänke, Grün auf Absätzen, hinter dem Fall nass und dunkel */
  wand: `
	vec2 p = vFall.xy; float g1 = texture2D( uFoto, p / vec2( 71.0, 88.0 ) ).g * 2.0, g2 = texture2D( uFoto, p / 19.0 + .3 ).g * 2.0;
	/* Relief ohne Normalen: In diesen Bildern steht die Neigung in Rot und Grün und die Höhe in Blau. Licht von oben links */
	vec3 r1 = texture2D( uRelief, p / 53.0 ).rgb, r2 = texture2D( uRelief, p / 17.0 + .6 ).rgb; float relief = clamp( 1.0 + ( r1.g - .5 ) * 1.1 - ( r1.r - .5 ) * .7 + ( r2.g - .5 ) * .6 - ( r2.r - .5 ) * .4, .45, 1.5 );
	float gross = texture2D( tFall, p / vec2( 310.0, 190.0 ) ).r, mittel = texture2D( tFall, p / vec2( 97.0, 71.0 ) + .4 ).g, zug = texture2D( tFall, p / vec2( 63.0, 900.0 ) ).b, zug2 = texture2D( tFall, p / vec2( 24.0, 520.0 ) + .6 ).b, bank = texture2D( tFall, vec2( p.x / 900.0, p.y / 96.0 + mittel * .12 ) ).b;
	vec3 f = mix( vec3( .335, .322, .295 ), vec3( .445, .355, .235 ), smoothstep( .50, .78, gross * .6 + mittel * .4 ) * .75 );
	f *= mix( 1.0, g1, .85 ) * mix( 1.0, g2, .45 ) * relief * ( .76 + .48 * bank );
	f *= 1.0 - .46 * smoothstep( .54, .76, zug * .65 + mittel * .35 ) - .24 * smoothstep( .55, .80, zug2 );
	f = mix( f, vec3( .040, .062, .018 ) * ( .7 + .6 * g2 ), smoothstep( .42, .72, vFall.z + ( mittel - .5 ) * .9 + ( g1 - 1.0 ) * .25 ) );
	f *= 1.0 - .55 * vFall.w;
	diffuseColor = vec4( f, 1.0 );`,
};

export type Faelle = ReturnType<typeof faelle>;
type Opts = { tier: Tier; /** wird für jedes neue Material einmal gerufen (Nacht, Schatten) */ onMaterial?: (m: MeshStandardMaterial) => void; fern?: { group: Group; ab: () => number; nah?: (x: number, z: number) => boolean } };

/** Alle Wasserfälle einer Strecke. load() stellt sie auf, update() jedes Bild */
export function faelle(o: Opts) {
  let tier = o.tier, tex: DataTexture | null = null, start = 0; /** Bilder der Felswand: Farbe und Relief. null: noch nicht bestellt */ let foto = null as Foto | null; const group = new Group(); group.name = 'wasserfaelle'; const uZeit = { value: 0 };
  type F = { e: Fall; node: Group; x: number; z: number; nach: (lat: number, lon: number) => [number, number]; /** für welches Gelände gebaut, 0: noch nicht */ stand: number; versuch: number; /** aus der Ferne gebaut: mit Abstand vor dem groben Gelände */ fern?: boolean; /** hoher Fall vor einer Wand: dorthin hebt die Kamera den Blick, und davor steht kein Baum */ ziel?: Blickziel };
  const all: F[] = []; let stand = 1, strecke: [number, number][] = [];
  const mat = (art: Art, e: Fall): MeshStandardMaterial => {
    const m = new MeshStandardMaterial({ color: 0xffffff, roughness: art === 'fels' ? .42 : art === 'wand' ? .95 : 1, metalness: 0, transparent: art !== 'becken' && art !== 'wand', depthWrite: art === 'becken' || art === 'wand', side: DoubleSide, polygonOffset: art === 'fels' || art === 'wasser' && !!e.lauf, polygonOffsetFactor: art === 'fels' ? -2 : -4, polygonOffsetUnits: art === 'fels' ? -2 : -4 }), t = tex ??= rauschen(), ton = { value: new Color(...e.ton ?? [.10, .15, .12]) }, menge = { value: e.menge };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, { uZeit, uTon: ton, uMenge: menge, tFall: { value: t }, ...(art === 'wand' ? { uFoto: { value: foto!.c }, uRelief: { value: foto!.n } } : {}) });
      s.vertexShader = 'attribute vec4 fall;\nvarying vec4 vFall; varying float vDa;\n' + (art === 'gischt' ? 'attribute vec4 karte;\nuniform float uZeit;\n' : '') + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n\tvFall = fall; vDa = 1.0;')
        // Gischt: jede Karte steigt, wächst und vergeht. Sie dreht sich zur Kamera, dicht davor wird sie durchsichtig, sonst liefe man gegen eine weiße Wand
        .replace('#include <project_vertex>', art === 'gischt' ? `float alter = fract( uZeit * karte.w + fall.z ), gr = karte.z * ( .55 + .75 * alter ); transformed.y += karte.y * alter; transformed.x += karte.x * alter;
	vec4 mvPosition = modelViewMatrix * vec4( transformed, 1.0 ); vDa = smoothstep( 0.0, .22, alter ) * ( 1.0 - smoothstep( .45, 1.0, alter ) ) * smoothstep( karte.z * .35, karte.z * 1.3, - mvPosition.z );
	mvPosition.xy += fall.xy * gr; gl_Position = projectionMatrix * mvPosition;` : '#include <project_vertex>\n\tvDa = 1.0;');
      s.fragmentShader = 'varying vec4 vFall; varying float vDa;\nuniform float uZeit, uMenge; uniform vec3 uTon; uniform sampler2D tFall;\n' + (art === 'wand' ? 'uniform sampler2D uFoto, uRelief;\n' : '') + s.fragmentShader.replace('#include <color_fragment>', FARBE[art])
        // Wasser leuchtet von allen Seiten gleich: Die Rückseite eines Vorhangs ist nicht dunkler als die Vorderseite
        .replace('#include <normal_fragment_begin>', art === 'fels' || art === 'wand' ? '#include <normal_fragment_begin>' : '#include <normal_fragment_begin>\n\tnormal = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz * .8 + vec3( 0.0, 0.0, .6 ) );'); };
    m.customProgramCacheKey = () => 'fall-' + art; o.onMaterial?.(m); return m;
  };
  const netz = (f: Falle, art: Art, e: Fall, ordnung: number): Mesh => { const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('fall', new BufferAttribute(f.fall, 4)); if (f.karte) g.setAttribute('karte', new BufferAttribute(f.karte, 4)); g.setIndex(new BufferAttribute(f.idx, 1)); if (art === 'wand') g.computeVertexNormals();
    if (art === 'fels') { g.computeVertexNormals(); const n = g.getAttribute('normal'); for (let i = 0; i < n.count; i++) if (n.getY(i) < 0) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); } g.computeBoundingSphere();
    if (f.karte && g.boundingSphere) g.boundingSphere.radius += f.weit ?? 0; const m = new Mesh(g, mat(art, e)); m.receiveShadow = art === 'becken' || art === 'fels' || art === 'wand'; m.castShadow = false; m.renderOrder = ordnung; return m; };
  const leeren = (n: Object3D) => { for (const c of [...n.children]) { const m = c as Mesh; m.geometry.dispose(); (m.material as MeshStandardMaterial).dispose(); n.remove(c); } };
  /** Baut die Netze eines Falls. false: Das Gelände darunter ist noch nicht da */
  function baue(f: F, height?: (x: number, z: number) => number | null | undefined): boolean {
    const e = f.e, ort = (la: number, lo: number): [number, number] => { const [x, z] = f.nach(la, lo); return [x - f.x, z - f.z]; }, boden = (x: number, z: number) => height?.(x + f.x, z + f.z) ?? null;
    if (e.wand && e.lauf) { // Steht auf eigenen Höhen und wartet nicht auf das Gelände, nur auf seine zwei Bilder
      if (!foto) { const T = new TextureLoader(), q: Foto = foto = { c: T.load(weltdatei('world/fels/dolomit_ck.webp'), fertig, undefined, fertig), n: T.load(weltdatei('world/fels/kalk_nk.webp'), fertig, undefined, fertig), da: false }; let n = 0; function fertig() { if (++n > 1) q.da = true; } for (const t of [q.c, q.n]) { t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = 4; } }
      if (!foto.da || f.fern && boden(0, 0) == null) return false; const w = netzWand(e, ort, tier, f.fern ? boden : undefined); if (e.trocken) { leeren(f.node); f.node.add(netz(w.fels, 'wand', e, 0)); return true; } const s = netzSturz(e, ort, tier, w.vor); leeren(f.node); f.node.add(netz(w.fels, 'wand', e, 0), netz(s.wasser, 'wasser', e, 2)); const g = netzGischt(e, s.fuss, tier); if (g) f.node.add(netz(g, 'gischt', e, 3)); f.ziel = { id: e.id, name: e.name, x: s.unten[0] + f.x, y: s.unten[1], z: s.unten[2] + f.z, h: s.oben[1] - s.unten[1], r: 145 }; return true; }
    const w: { wasser: Falle; fuss: Fuss; fels?: Falle } | null = e.kante ? netzKante(e, ort, tier, boden) : e.lauf ? netzLauf(e, ort, tier, boden, f.fern ? 3.5 : .55) : null; if (!w) return false;
    leeren(f.node); if (e.becken) f.node.add(netz(netzBecken(e, ort, tier), 'becken', e, 0)); if (w.fels) f.node.add(netz(w.fels, 'fels', e, 1)); f.node.add(netz(w.wasser, 'wasser', e, 2)); const g = netzGischt(e, w.fuss, tier); if (g) f.node.add(netz(g, 'gischt', e, 3)); return true;
  }
  return {
    group,
    /** Stellt alle Fälle auf, die von der Strecke aus zu sehen sind. pts: Punkte der Strecke [lat, lon]; nach: von lat, lon nach x, z der Welt */
    load(pts: [number, number][], nach: (lat: number, lon: number) => [number, number]) {
      strecke = pts; for (const e of FAELLE) { if (all.some(f => f.e === e)) continue; const kx = 111320 * Math.cos(e.lat * Math.PI / 180); if (!pts.some(p => Math.hypot((p[0] - e.lat) * 110950, (p[1] - e.lon) * kx) < e.sicht)) continue;
        const [x, z] = nach(e.lat, e.lon), node = new Group(); node.name = e.id; node.position.set(x, 0, z); node.visible = false; group.add(node); all.push({ e, node, x, z, nach, stand: 0, versuch: 0 }); }
    },
    /** Hier wächst kein Wald: Streifen am Wasser und Schneise zur Strecke. Für boden() in worldmark.ts */
    ringe: () => all.flatMap(f => freieRinge(f.e, strecke)),
    /** Hohe Fälle für ziele() in worldmark.ts. Die Lage steht von Anfang an fest, damit auch die ersten Bäume den Blick frei lassen */
    ziele: (): Blickziel[] => all.flatMap(f => { if (!f.e.wand || f.e.trocken) return []; if (!f.ziel) { const s = netzSturz(f.e, (la, lo) => { const [x, z] = f.nach(la, lo); return [x - f.x, z - f.z]; }, 0); f.ziel = { id: f.e.id, name: f.e.name, x: s.unten[0] + f.x, y: s.unten[1], z: s.unten[2] + f.z, h: s.oben[1] - s.unten[1], r: 145 }; } return [f.ziel]; }),
    /** height: Geländehöhe oder null, solange dort noch nichts geladen ist */
    update(camera: Camera, height?: (x: number, z: number) => number | null | undefined) {
      if (!all.length) return; const jetzt = performance.now() / 1000; start ||= jetzt; uZeit.value = (jetzt - start) % TAKT; const c = camera.position;
      for (const f of all) {
        const d = Math.hypot(c.x - f.x, c.z - f.z); if (d > f.e.sicht) { f.node.visible = false; continue; }
        const nah = d - f.e.r < [450, 700, 1100, 1300][tier]; if (!f.stand || f.stand !== stand || f.fern && nah || f.e.wand && !f.fern && !nah) { if (f.fern && nah || f.e.wand && !f.fern && !nah) f.stand = 0; f.fern = !nah; }
        if ((f.e.lauf && !(f.e.wand && !f.fern) ? f.stand !== stand : !f.stand) && jetzt > f.versuch) { f.versuch = jetzt + 1.5; if (baue(f, height)) f.stand = stand; }
        f.node.visible = f.node.children.length > 0;
        if (o.fern) { const weit = d - (f.e.r ?? 0) > o.fern.ab() * (f.node.parent === o.fern.group ? .92 : 1) && !o.fern.nah?.(f.x, f.z), heim = weit ? o.fern.group : group; if (f.node.parent !== heim) heim.add(f.node); }
      }
    },
    /** Nach neuem Gelände: Kaskaden legen sich neu auf den Hang */
    reseat() { stand++; },
    set(p: { tier?: Tier }) { if (p.tier != null && p.tier !== tier) { tier = p.tier; stand++; for (const f of all) f.stand = 0; } },
    stats: () => ({ faelle: all.length, sichtbar: all.filter(f => f.node.visible).length, tris: all.reduce((s, f) => s + (f.node.visible ? f.node.children.reduce((q, c) => q + ((c as Mesh).geometry.index?.count ?? 0) / 3, 0) : 0), 0) }),
    dispose() { for (const f of all) { leeren(f.node); f.node.removeFromParent(); } all.length = 0; tex?.dispose(); tex = null; foto?.c.dispose(); foto?.n.dispose(); foto = null; group.clear(); },
  };
}
