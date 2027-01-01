// Figuren der 3D-Welt: das Rennrad und der Mensch darauf. Bis er geladen ist oder falls er nicht lädt, wirft ein unsichtbarer einfacher Körper nur seinen Schatten. Vorn ist +z, oben +y, links +x
import { BoxGeometry, BufferAttribute, CanvasTexture, Color, CatmullRomCurve3, CircleGeometry, CylinderGeometry, DoubleSide, Group, LatheGeometry, Mesh, MeshBasicMaterial, MeshLambertMaterial, MeshStandardMaterial, Quaternion, RingGeometry, SRGBColorSpace, SphereGeometry, TorusGeometry, TubeGeometry, Vector2, Vector3, type BufferGeometry, type Material } from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { FIT, human, type Body, type Halt } from './human';
import { decode, type Look } from '../lib/look';
import type { Tier } from './worldtier';

/** ready meldet, ob die Menschenfigur beim ersten Versuch geladen wurde (false: es folgen drei weitere, so lange sieht man Schatten und Markierung) */
export type Figure = { root: Group; top: number; update: (dt: number, v: number, cad?: number | null) => void; dispose: () => void; ready: Promise<boolean>; /** Leine halten: ein Arm wird zur Leine geführt, siehe human.ts */ halt: (h: Halt | null) => void; /** Mitte der Faust im Raum von root */ hand: (seite: 1 | -1, out: Vector3) => Vector3 };
let G: { tube: BufferGeometry; ball: BufferGeometry; box: BufferGeometry; blob: BufferGeometry } | null = null;
const geo = () => G ??= { tube: new CylinderGeometry(1, 1, 1, 7), ball: new SphereGeometry(1, 12, 9), box: new BoxGeometry(1, 1, 1), blob: new CircleGeometry(1, 24) };
/** Weicher dunkler Fleck unter der Figur, damit sie auf dem Boden steht */
let SOFT: CanvasTexture | null = null;
const soft = () => { if (SOFT) return SOFT; const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 2, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.55, '#808080'); r.addColorStop(1, '#000'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return SOFT = new CanvasTexture(c); };
const UP = new Vector3(0, 1, 0), t1 = new Vector3(), t2 = new Vector3(), V = (x: number, y: number, z: number) => new Vector3(x, y, z);
/** Stab zwischen zwei Punkten legen */
function span(m: Mesh, a: Vector3, b: Vector3) { t1.subVectors(b, a); const l = t1.length() || 1e-3; m.position.addVectors(a, b).multiplyScalar(.5); m.quaternion.setFromUnitVectors(UP, t1.divideScalar(l)); m.scale.y = l; }
/** Gelenk zwischen a und b bei zwei Gliedern der Längen l1 und l2. bend sagt, wohin es knickt */
function joint(a: Vector3, b: Vector3, l1: number, l2: number, bend: Vector3, out: Vector3) {
  t1.subVectors(b, a); const L = Math.max(1e-3, Math.min(t1.length(), l1 + l2 - 1e-3)), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); t1.normalize();
  t2.copy(bend).addScaledVector(t1, -bend.dot(t1)).normalize(); return out.copy(a).addScaledVector(t1, x).addScaledVector(t2, h);
}

/** Rohr von a nach b, an den Enden r1 und r2 dick. wide macht es quer zur Fahrtrichtung breiter oder schmaler */
function pipe(a: Vector3, b: Vector3, r1: number, r2 = r1, wide = 1, seg = 14) { const d = new Vector3().subVectors(b, a), l = d.length(), g = new CylinderGeometry(r2, r1, l, seg, 1); g.scale(wide, 1, 1); g.applyQuaternion(new Quaternion().setFromUnitVectors(UP, d.normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); return g; }
/** Scheibe oder Walze quer zur Fahrtrichtung, also auf einer Achse */
const disc = (x: number, y: number, z: number, r: number, w: number, seg = 28, r2 = r) => new CylinderGeometry(r2, r, w, seg).rotateZ(Math.PI / 2).translate(x, y, z);
const block = (x: number, y: number, z: number, w: number, h: number, d: number, tilt = 0) => new BoxGeometry(w, h, d).rotateX(tilt).translate(x, y, z);
const both = (f: (s: number) => BufferGeometry[]) => [...f(1), ...f(-1)];

type Bike = { frame: BufferGeometry; trim: BufferGeometry; metal: BufferGeometry; bottle: BufferGeometry; tyre: BufferGeometry; hub: BufferGeometry; cogs: BufferGeometry; spokes: BufferGeometry; crank: BufferGeometry; pedal: BufferGeometry; spokeMap: CanvasTexture; /** Fassung für die Ferne: alles Starre in einem Netz, Kurbel mit Pedalen und beide Speichenscheiben je eins */ fern: { starr: BufferGeometry; kurbel: BufferGeometry; speichen: BufferGeometry } };
let BIKE: Bike | null = null;
/** Das Rennrad, einmal gebaut und von allen Fahrern geteilt. Rahmen, Anbauteile und Metall sind je ein Netz */
function bike(): Bike {
  if (BIKE) return BIKE;
  const R = V(0, FIT.wheel, FIT.rear), F = V(0, FIT.wheel, FIT.front), BB = V(0, FIT.bbY, FIT.bbZ), seat = V(0, .9588, -.284), at = (k: number) => BB.clone().addScaledVector(seat, k), ST = at(.5);
  const HT = V(0, .855, .292), HB = V(0, .72, .333), steer = V(0, .957, -.29), SC = HT.clone().addScaledVector(steer, .036), BC = V(0, .915, .385), down = V(0, .735, .326), drive = -.047;
  const frame = [
    pipe(BB, ST, .0178, .0165), pipe(at(.47), at(.512), .021), pipe(V(0, .748, -.232), V(0, .832, .297), .019, .021, 1.1), pipe(V(0, BB.y + .012, BB.z + .014), down, .031, .026, 1.12), pipe(HB, HT, .027, .0235), disc(0, BB.y, BB.z, .0245, .072),
    ...both(s => [pipe(V(.036 * s, BB.y, BB.z - .012), V(.066 * s, R.y, R.z + .008), .0135, .009), pipe(V(.014 * s, .726, -.229), V(.066 * s, R.y + .006, R.z + .008), .0088, .007), block(.066 * s, R.y, R.z, .008, .034, .04)]),
    // Gabel: Krone und zwei Scheiden, quer schmaler als in Fahrtrichtung
    pipe(HB, V(0, .694, .341), .028, .03), ...both(s => [pipe(V(.043 * s, .701, .339), V(.052 * s, F.y + .004, F.z - .002), .0185, .0095, .72), block(.052 * s, F.y, F.z, .007, .03, .03)]),
  ];
  // Rennlenker: Oberlenker, Bogen nach vorn zu den Griffen und Unterlenker
  const half = [V(.205, .772, .385), V(.205, .774, .44), V(.205, .803, .492), V(.204, .858, .505), V(.201, .902, .482), V(.198, .917, .44), V(.186, .916, .396), V(.12, .915, .385)], bar = new TubeGeometry(new CatmullRomCurve3([...half, V(0, .915, .385), ...half.map(p => V(-p.x, p.y, p.z)).reverse()]), 96, .0128, 9);
  const saddle = new SphereGeometry(1, 22, 12); { const p = saddle.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i), y = p.getY(i), nose = Math.max(0, z); p.setX(i, p.getX(i) * (1 - .74 * Math.pow(nose, 1.15)) * (z < -.6 ? 1 - (-z - .6) * .5 : 1)); p.setY(i, (y < 0 ? y * .45 : y) + .12 * z * z * (z < 0 ? 1 : .35)); } saddle.scale(.068, .02, .135); saddle.computeVertexNormals(); saddle.translate(0, FIT.saddleY - .021, -.285); }
  const trim = [
    saddle, pipe(at(.43), at(.648), .0136), block(0, .9, -.283, .03, .016, .05), bar, pipe(HT, SC, .0172), pipe(V(0, .88, .285), BC, .0158, .0158, 1.15), block(0, .915, .39, .04, .034, .016, -.3),
    // Brems- und Schaltgriffe mit Hebel
    ...both(s => [pipe(V(.2 * s, .908, .478), V(.2 * s, .94, .536), .0165, .0135, .85), new SphereGeometry(.0135, 10, 8).translate(.2 * s, .94, .536), pipe(V(.203 * s, .932, .546), V(.204 * s, .838, .548), .006, .0045, 1.6, 8)]),
    // Bremssättel und Flaschenhalter
    block(.045, F.y + .085, F.z - .018, .02, .05, .03, -.25), block(.05, R.y + .01, R.z + .09, .02, .03, .05), ...both(s => [pipe(V(.022 * s, .436, .008), V(.022 * s, .595, .153), .0032, .0032, 1, 6)]),
  ];
  const cass = V(drive, R.y, R.z), ring = V(drive, BB.y, BB.z), jockey = V(drive, R.y - .1, R.z + .025);
  const metal = [
    // Kette: oben vom Kettenblatt zum Ritzel, unten über das Schaltwerk zurück
    pipe(V(drive, ring.y + .096, ring.z), V(drive, cass.y + .04, cass.z), .0032, .0032, 1.5, 6), pipe(V(drive, ring.y - .096, ring.z), V(drive, jockey.y - .016, jockey.z), .0032, .0032, 1.5, 6), pipe(V(drive, jockey.y + .016, jockey.z - .012), V(drive, cass.y - .03, cass.z - .028), .0032, .0032, 1.5, 6),
    disc(drive, jockey.y, jockey.z, .017, .006, 12), disc(drive, jockey.y + .052, jockey.z - .03, .017, .006, 12), block(drive - .012, R.y - .045, R.z + .005, .014, .09, .03, .4), ...both(s => [disc(.066 * s, R.y, R.z, .009, .014, 10), disc(.052 * s, F.y, F.z, .008, .014, 10)]),
  ];
  // Trinkflasche am Unterrohr
  const bd = V(0, .74, .673).normalize(), b0 = V(0, .459, -.017), bottle = [pipe(b0, b0.clone().addScaledVector(bd, .15), .036, .036, 1, 18), pipe(b0.clone().addScaledVector(bd, .15), b0.clone().addScaledVector(bd, .185), .036, .02, 1, 18), pipe(b0.clone().addScaledVector(bd, .185), b0.clone().addScaledVector(bd, .215), .016, .013, 1, 12)];
  // Laufrad: Reifen und hohe Felge in einem Netz, die Nabe mit Bremsscheibe als zweites
  const rim = new LatheGeometry([[.274, -.0035], [.3, -.0105], [.318, -.0125], [.3215, 0], [.318, .0125], [.3, .0105], [.274, .0035], [.274, -.0035]].map(([r, x]) => new Vector2(r, x)), 56).rotateZ(Math.PI / 2);
  const tyre = [new TorusGeometry(FIT.wheel - .0128, .0128, 10, 56).rotateY(Math.PI / 2), rim], hub = [disc(0, 0, 0, .0125, .1, 14), disc(.034, 0, 0, .021, .012, 16), disc(-.034, 0, 0, .021, .012, 16), disc(.04, 0, 0, .08, .002, 36), disc(.04, 0, 0, .024, .004, 16)];
  const cogs = [disc(drive + .012, 0, 0, .056, .004, 30), disc(drive + .006, 0, 0, .047, .004, 28), disc(drive, 0, 0, .038, .004, 24), disc(drive - .006, 0, 0, .03, .004, 20), disc(drive - .012, 0, 0, .024, .004, 18)];
  // Kurbel: Kettenblatt rechts, zwei Arme und die Pedalachsen. Bei Winkel 0 steht der linke Arm oben
  const arm = (s: number) => [new BoxGeometry(.013, FIT.crank + .03, .03).translate(.07 * s, s * FIT.crank / 2, 0), disc(.07 * s, 0, 0, .019, .016, 14), disc((.07 + (FIT.pedalX - .07) / 2) * s, s * FIT.crank, 0, .0065, FIT.pedalX - .058, 8)];
  const crank = [disc(drive, 0, 0, .098, .0035, 44), disc(drive, 0, 0, .1, .0015, 44), disc(drive + .004, 0, 0, .05, .006, 5), ...arm(1), ...arm(-1)], pedal = [block(0, 0, .004, .058, .014, .07), block(0, -.004, .004, .07, .006, .05)];
  // Speichen als Bild auf einer Scheibe: dünne Linien werden so glatt gezeichnet
  const c = document.createElement('canvas'); c.width = c.height = 512; const g2 = c.getContext('2d')!; g2.strokeStyle = '#e4e7ec'; g2.lineWidth = 3.4; g2.translate(256, 256);
  for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, o = (i % 2 ? 1 : -1) * .16; g2.beginPath(); g2.moveTo(Math.cos(a + o) * 22, Math.sin(a + o) * 22); g2.lineTo(Math.cos(a) * 252, Math.sin(a) * 252); g2.stroke(); }
  const spokeMap = new CanvasTexture(c); spokeMap.colorSpace = SRGBColorSpace; spokeMap.anisotropy = 8;
  const join = (l: BufferGeometry[]) => { const m = mergeGeometries(l, false)!; l.forEach(x => x.dispose()); return m; };
  // Ferne: dieselben Maße mit wenigen Flächen, die Farbe steckt in den Ecken. So kostet das Rad drei Zeichenbefehle statt fünfzehn
  const WEISS = '#e6e9ee', DUNKEL = '#15171c', STAHL = '#c3c8d0', GUMMI = '#101114', bunt = (c: string, l: BufferGeometry[]) => l.map(x => { const f = new Color(c), n = x.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) f.toArray(a, i * 3); x.setAttribute('color', new BufferAttribute(a, 3)); return x; });
  const starr = [
    ...bunt(WEISS, [pipe(BB, ST, .0178, .0165, 1, 6), pipe(V(0, .748, -.232), V(0, .832, .297), .019, .021, 1.1, 6), pipe(V(0, BB.y + .012, BB.z + .014), down, .031, .026, 1.12, 6), pipe(HB, HT, .027, .0235, 1, 6), ...both(s => [pipe(V(.036 * s, BB.y, BB.z - .012), V(.066 * s, R.y, R.z + .008), .0135, .009, 1, 5), pipe(V(.014 * s, .726, -.229), V(.066 * s, R.y + .006, R.z + .008), .0088, .007, 1, 5), pipe(V(.03 * s, .701, .339), V(.052 * s, F.y, F.z), .0185, .0095, .72, 5)])]),
    ...bunt(DUNKEL, [new SphereGeometry(1, 8, 5).scale(.055, .02, .135).translate(0, FIT.saddleY - .021, -.285), pipe(at(.43), at(.648), .0136, .0136, 1, 5), new TubeGeometry(new CatmullRomCurve3([...half, V(0, .915, .385), ...half.map(p => V(-p.x, p.y, p.z)).reverse()]), 26, .0135, 4), pipe(HT, BC, .0165, .0165, 1, 5), ...both(s => [pipe(V(.2 * s, .908, .478), V(.2 * s, .945, .54), .0165, .0135, .85, 5), pipe(V(.203 * s, .932, .546), V(.204 * s, .838, .548), .006, .005, 1.6, 4)])]),
    ...bunt(GUMMI, [R, F].flatMap(c => [new TorusGeometry(FIT.wheel - .0128, .0132, 5, 28).rotateY(Math.PI / 2).translate(c.x, c.y, c.z), new TorusGeometry(.296, .0135, 4, 28).rotateY(Math.PI / 2).translate(c.x, c.y, c.z)])),
    ...bunt(STAHL, [...[R, F].map(c => disc(0, c.y, c.z, .017, .1, 7)), disc(drive, R.y, R.z, .05, .012, 12), block(drive - .012, R.y - .06, R.z + .012, .014, .11, .03, .3)]),
  ];
  const kurbel = bunt(DUNKEL, [disc(drive, 0, 0, .1, .005, 18), ...[1, -1].flatMap(s => [new BoxGeometry(.013, FIT.crank + .03, .03).translate(.07 * s, s * FIT.crank / 2, 0), new BoxGeometry(.075, .016, .06).translate(FIT.pedalX * s, s * FIT.crank, 0)])]);
  const speichen = [R, F].map(c => new CircleGeometry(.283, 20).rotateY(Math.PI / 2).translate(c.x, c.y, c.z));
  return BIKE = { fern: { starr: join(starr), kurbel: join(kurbel), speichen: join(speichen) }, frame: join(frame), trim: join(trim), metal: join(metal), bottle: join(bottle), tyre: join(tyre), hub: join(hub), cogs: join(cogs), spokes: new CircleGeometry(.278, 40).rotateY(Math.PI / 2), crank: join(crank), pedal: join(pedal), spokeMap };
}

/** look: das Aussehen aus dem Profil (Text oder fertig gelesen), ohne Angabe die Figur für Unentschlossene in der Farbe des Sportlers.
 *  tier: Grafikstufe aus worldtier.ts, ohne Angabe schätzt die Figur sie selbst */
export function figure(sport: 'bike' | 'run', color: string, ghost = false, look?: Look | string | null, tier?: Tier): Figure {
  const g = geo(), root = new Group(), doll = new Group(), mats: Material[] = [], L = look && typeof look === 'object' ? look : decode(look, color); root.add(doll); let body: Body | null = null, dead = false;
  // Der Mensch. Lädt er nicht, folgen drei weitere Versuche mit wachsender Pause. So lange zeigt ein Ring am Boden in der Farbe des Sportlers, wo er ist
  let ring: Mesh<RingGeometry, MeshBasicMaterial> | null = null; const ohneRing = () => { if (!ring) return; ring.removeFromParent(); ring.geometry.dispose(); ring.material.dispose(); ring = null; };
  const lade = () => human(sport, color, ghost, L, tier).then(b => { if (!b) return false; if (dead) { b.dispose(); return false; } body = b; b.halt(griff); doll.visible = false; ohneRing(); root.add(b.root); b.update(0, 0, 0); return true; }).catch(() => false);
  const ready = lade(); void ready.then(async da => { if (da || dead) return; ring = new Mesh(new RingGeometry(.5, .62, 40), new MeshBasicMaterial({ color, transparent: true, opacity: .85, depthWrite: false })); ring.rotation.x = -Math.PI / 2; ring.position.y = .05; ring.renderOrder = 2; root.add(ring); for (const p of [2000, 6000, 18000]) { await new Promise(r => setTimeout(r, p)); if (dead || await lade()) return; } });
  const end = () => { dead = true; ohneRing(); body?.dispose(); mats.forEach(m => m.dispose()); };
  let griff: Halt | null = null; const halt = (h: Halt | null) => { griff = h; body?.halt(h); }, faust = (s: 1 | -1, out: Vector3) => body ? body.hand(s, out) : griff ? out.copy(griff.ziel) : out.set(.26 * s, .95, .16);
  const see = ghost ? { transparent: true, opacity: .42, depthWrite: false } : {};
  const mat = (c: string) => { const m = new MeshLambertMaterial({ color: ghost ? color : c, ...see }); mats.push(m); return m; };
  /** Glänzende Oberfläche fürs Rad. Der Geist bekommt alles in seiner Farbe und durchscheinend */
  const gloss = (c: string, roughness: number, metalness = 0) => { const m = new MeshStandardMaterial({ color: ghost ? color : c, roughness, metalness: ghost ? 0 : metalness, ...see }); mats.push(m); return m; };
  /* Der einfache Körper selbst ist nie zu sehen, nur sein Schatten */ const schatten = new MeshBasicMaterial({ colorWrite: false, depthWrite: false }); mats.push(schatten); const shirt = schatten, dark = schatten, skin = schatten;
  const add = (geom: BufferGeometry, m: Material, parent: Group = root) => { const x = new Mesh(geom, m); parent.add(x); return x; };
  const rod = (m: Material, r: number, a?: Vector3, b?: Vector3, parent: Group = root, rz = r) => { const x = add(g.tube, m, parent); x.scale.set(r, 1, rz); if (a && b) span(x, a, b); return x; };
  const shadow = new Mesh(g.blob, new MeshBasicMaterial({ color: '#000000', alphaMap: soft(), transparent: true, opacity: ghost ? .07 : .13, depthWrite: false })); mats.push(shadow.material as Material); shadow.rotation.x = -Math.PI / 2; shadow.position.y = .03; shadow.renderOrder = 1; root.add(shadow);
  const hipJ = [V(.085, 0, 0), V(-.085, 0, 0)], knee = V(0, 0, 0), foot = V(0, 0, 0), fwd = V(0, .35, 1);
  const legs = [0, 1].map(() => ({ thigh: rod(dark, .068, undefined, undefined, doll), shin: rod(skin, .05, undefined, undefined, doll), shoe: add(g.box, dark, doll) })); legs.forEach(l => l.shoe.scale.set(.09, .07, .25));
  const leg = (i: number, hip: Vector3, to: Vector3) => { joint(hip, to, .42, .44, fwd, knee); span(legs[i].thigh, hip, knee); span(legs[i].shin, knee, to); legs[i].shoe.position.set(to.x, to.y - .02, to.z + .05); };

  if (sport === 'bike') {
    shadow.scale.set(.36, 1.05, 1);
    const K = bike(), paint = gloss('#e6e9ee', .26, .12), black = gloss('#15171c', .52, .1), steel = gloss('#c3c8d0', .34, .55), rubber = gloss('#101114', .78), flask = gloss(L.jersey, .4);
    const wire = new MeshStandardMaterial({ map: ghost ? null : K.spokeMap, alphaMap: ghost ? K.spokeMap : null, color: ghost ? color : '#ffffff', roughness: .4, metalness: .3, side: DoubleSide, transparent: true, opacity: ghost ? .42 : 1, depthWrite: false }); mats.push(wire);
    add(K.frame, paint); add(K.trim, black); add(K.metal, steel); const flasche = add(K.bottle, flask);
    const wheels = [FIT.rear, FIT.front].map((z, i) => { const w = new Group(); w.position.set(0, FIT.wheel, z); root.add(w); add(K.tyre, rubber, w); add(K.hub, steel, w); add(K.spokes, wire, w); if (!i) add(K.cogs, steel, w); return w; });
    const crank = new Group(); crank.position.set(0, FIT.bbY, FIT.bbZ); root.add(crank); add(K.crank, black, crank); const pedals = [1, -1].map(s => { const p = add(K.pedal, black); p.position.x = FIT.pedalX * s; return p; });
    // Weit weg (die Grenze steht in human.ts) tritt die einfache Fassung an die Stelle des Rads
    const naheTeile = root.children.filter(o => o !== doll && o !== shadow && o !== flasche), einfach = new MeshStandardMaterial({ color: ghost ? color : '#ffffff', vertexColors: !ghost, roughness: .45, metalness: .1, ...see }); mats.push(einfach);
    const ferneTeile = [add(K.fern.starr, einfach), add(K.fern.kurbel, einfach), add(K.fern.speichen, wire)]; ferneTeile[1].position.copy(crank.position); let fern = false;
    const stufe = (f: boolean) => { fern = f; for (const o of naheTeile) o.visible = !f; for (const o of ferneTeile) o.visible = f; }; stufe(false);
    // Einfacher Körper als Platzhalter: Oberkörper nach vorn gebeugt, Hände am Lenker
    const hip = V(0, FIT.saddleY + .08, FIT.saddleZ + .02), neck = V(0, 1.4, .13), head = add(g.ball, skin, doll); head.scale.setScalar(.1); head.position.set(0, 1.56, .22);
    rod(shirt, .15, hip, neck, doll, .11);
    for (const s of [1, -1]) { const sh = V(.17 * s, 1.37, .1), hand = V(FIT.hoodX * s, FIT.hoodY, FIT.hoodZ), el = joint(sh, hand, .3, .27, V(.3 * s, -.6, -.5), V(0, 0, 0)); rod(shirt, .045, sh, el, doll); rod(skin, .038, el, hand, doll); }
    hipJ.forEach(h => { h.y = FIT.saddleY + .09; h.z = FIT.saddleZ; });
    let wheel = 0, turn = 0;
    const set = () => {
      if (!!body?.far !== fern) stufe(!fern); if (fern) { ferneTeile[1].rotation.x = turn; return; }
      wheels.forEach(w => { w.rotation.x = wheel; }); crank.rotation.x = turn;
      for (let i = 0; i < 2; i++) { const a = turn + (i ? Math.PI : 0), y = FIT.bbY + FIT.crank * Math.cos(a), z = FIT.bbZ + FIT.crank * Math.sin(a); pedals[i].position.y = y; pedals[i].position.z = z; pedals[i].rotation.x = .2 - .15 * Math.sin(a); if (!body) { foot.set(i ? -FIT.pedalX : FIT.pedalX, y + .1, z - .1); leg(i, hipJ[i], foot); } }
    };
    set();
    return { root, top: 1.76, update(dt, v, cad) { wheel += v * dt / FIT.wheel; turn += (cad ?? (v > .6 ? 58 + Math.min(34, v * 2.6) : 0)) / 60 * Math.PI * 2 * dt; set(); body?.update(dt, v, turn); }, dispose: end, ready, halt, hand: faust };
  }

  shadow.scale.set(.42, .5, 1);
  const trunk = new Group(); doll.add(trunk); rod(shirt, .16, V(0, .9, 0), V(0, 1.42, .05), trunk, .1);
  const head = add(g.ball, skin, trunk); head.scale.setScalar(.108); head.position.set(0, 1.6, .08);
  const arms = [1, -1].map(s => ({ s, up: rod(shirt, .046, undefined, undefined, trunk), low: rod(skin, .038, undefined, undefined, trunk) }));
  hipJ.forEach(h => { h.y = .9; });
  const sh = V(0, 0, 0), el = V(0, 0, 0), hand = V(0, 0, 0); let phase = 0, amp = 0;
  const set = (v: number) => {
    const run = v > 2.2, lift = (run ? .27 : .1) * Math.min(1, amp / .2), bob = .025 * Math.abs(Math.sin(phase * Math.PI * 4)) * Math.min(1, amp / .2); trunk.position.y = bob; trunk.rotation.x = run ? .16 : .05;
    for (let i = 0; i < 2; i++) {
      const p = (phase + i * .5) % 1, a = p * Math.PI * 2; foot.set(i ? -.085 : .085, .05 + lift * Math.max(0, -Math.sin(a)), amp * Math.cos(a)); hipJ[i].y = .9 + bob; leg(i, hipJ[i], foot);
      const swing = -Math.cos(a) * Math.min(.75, amp * 2.2), bend = run ? 1.45 : .35, s = arms[i].s; sh.set(.2 * s, 1.4, .04); el.set(.2 * s, 1.4 - .28 * Math.cos(swing), .04 + .28 * Math.sin(swing)); hand.set(.19 * s, el.y - .26 * Math.cos(swing + bend), el.z + .26 * Math.sin(swing + bend)); span(arms[i].up, sh, el); span(arms[i].low, el, hand);
    }
  };
  set(0);
  return { root, top: 1.9, update(dt, v) { const f = v < .2 ? 0 : v < 2.2 ? .75 + .18 * v : 1.25 + .06 * v, want = f ? Math.min(.45, v / (4 * f)) : 0; phase = (phase + f * dt) % 1; amp += (want - amp) * Math.min(1, dt * 6); if (body) body.update(dt, v, 0); else set(v); }, dispose: end, ready, halt, hand: faust };
}
