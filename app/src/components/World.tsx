import { useEffect, useRef, useState } from 'react';
import { BoxGeometry, BufferAttribute, BufferGeometry, CanvasTexture, Color, ConeGeometry, CylinderGeometry, DataTexture, DirectionalLight, DoubleSide, FogExp2, Group, HemisphereLight, InstancedMesh, LinearMipmapLinearFilter, Matrix4, Mesh, MeshBasicMaterial, MeshDepthMaterial, MeshLambertMaterial, MeshStandardMaterial, NoColorSpace, PCFShadowMap, PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, WebGLRenderTarget, RGBADepthPacking, Quaternion, RepeatWrapping, Scene as Stage, SphereGeometry, SRGBColorSpace, Texture, Vector2, Vector3, WebGLRenderer, type Material, type MeshLambertMaterialParameters, type MeshStandardMaterialParameters, type Object3D } from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { figure, type Figure } from '../lib/avatar';
import { flora, type Flora, type Plant } from '../lib/flora';
import type { Track } from '../lib/geo';
import { load, save } from '../lib/store';
import type { Done, Drop, Flat, Init, Job, Mask, Sharp } from '../lib/world.worker';
import { credits } from '../lib/aerial';
import { birds } from '../lib/birds';
import { CLOCK, earthy, glazed, look, tarmac, weathered } from '../lib/worldlook';
import { fogDensity, photoTone, post } from '../lib/worldpost';
import { groundLook, snowCover, snowLine, soilGrass } from '../lib/worldground';
import { GRASS as SORTS, grassField, type GroundProbe } from '../lib/worldgrass';
import { sky as loadSky, skyFor } from '../lib/worldsky';
import { MIRROR, mirror } from '../lib/mirror';
import { roadLook } from '../lib/worldroadlook';
import { rulesOf } from '../lib/worldroads';
import { water, waterMaps, type Water, type WaterKind } from '../lib/worldwater';
import { banksOf, bridge, relift, spansOf, take, type Span } from '../lib/worldbridge';
import { kit } from '../lib/worldmesh';
import { device, governor, guessTier, setTierChoice, tierChoice, TIERS, type Tier, type TierChoice } from '../lib/worldtier';
import { finder, frameOf, lanes, pathOf, pose, ribbon, roadOf, sideOf, tilesNear, toGeo, verge } from '../lib/worldgeo';
import { DRY, STYLES, styleOf } from '../lib/worldstyle';
import { partMaterials } from '../lib/worldmats';

/** Wer in der Welt unterwegs ist. d in Metern auf der Strecke, v in m/s. lead: dieser Figur folgt die Kamera */
export type Rider = { id: string; d: number; v?: number; color: string; name: string; sport: 'bike' | 'run'; me?: boolean; lead?: boolean; ghost?: boolean; cad?: number | null; /** Aussehen der Figur aus dem Profil, siehe look.ts */ look?: string | null };
/** Kameras. yaw: fest um die Figur gedreht, spin: kreist langsam, ego: aus den eigenen Augen. Die letzte wechselt von selbst */
type View = { name: string; back: number; high: number; fwd: number; yaw?: number; spin?: number; ego?: boolean };
const VIEWS: View[] = [{ name: 'Hinten', back: 4.6, high: 1.62, fwd: 20 }, { name: 'Ganz nah', back: 3, high: 1.45, fwd: 18 }, { name: 'Weit', back: 11, high: 5, fwd: 5 }, { name: 'Seite', back: 5.2, high: 1.35, fwd: 0, yaw: -1.25 }, { name: 'Von vorn', back: 5.5, high: 1.6, fwd: 0, yaw: Math.PI }, { name: 'Drohne', back: 34, high: 20, fwd: 0, yaw: 0, spin: .06 }, { name: 'Aus deinen Augen', back: 0, high: 0, fwd: 30, ego: true }, { name: 'Regie', back: 0, high: 0, fwd: 0 }];
/** Was jede Grafikstufe zeichnet, von 0 Sparsam bis 3 Ultra. n, farN: Raster des Geländes nah und fern. tex: Kantenlänge des Bodenbilds. nearR, farR: Sichtweite in Metern. grass, hero: einzelne Pflanzen an der Strecke, bis heroR Meter vor der Kamera als Modell. shadow: Kantenlänge der Schattenkarte, 0 für keine. pr: höchste Pixeldichte. mirror: Wasser spiegelt die Welt */
const QS = [
  { n: 96, tex: 512, nearR: 600, farR: 5000, farN: 48, treeCell: 10, treeMax: 1600, houseMax: 2000, grass: 0, hero: 0, heroR: 0, shadow: 0, pr: 1, mirror: false },
  { n: 96, tex: 512, nearR: 850, farR: 6500, farN: 64, treeCell: 9, treeMax: 3000, houseMax: 4000, grass: 16, hero: 16, heroR: 120, shadow: 1024, pr: 1, mirror: false },
  { n: 128, tex: 1024, nearR: 1300, farR: 9000, farN: 96, treeCell: 8, treeMax: 6000, houseMax: 9000, grass: 84, hero: 42, heroR: 170, shadow: 2048, pr: 1.5, mirror: false },
  { n: 128, tex: 1024, nearR: 1500, farR: 10000, farN: 96, treeCell: 8, treeMax: 7000, houseMax: 11000, grass: 84, hero: 48, heroR: 220, shadow: 4096, pr: 2, mirror: true },
];
const SHOW = [0, 3, 5, 4, 2, 1], CUT = 11000, SUN = new Vector3(-.58, .62, .5).normalize(), LOWER = 'transformed.y -= 90.0 * (1.0 - smoothstep(uRange.x, uRange.y, distance(position.xz, uLead.xz)));';
const lin = (hex: string) => { const c = new Color(hex); return [c.r, c.g, c.b] as [number, number, number]; };

/** Hauswand: eine Zelle ist 3,4 m breit und ein Stockwerk von 3,1 m hoch. Putz vom Foto, darin ein Fenster mit Laibung, Rahmen, Läden und Fensterbank. Die Wandfarbe kommt vom Haus. orm sagt, wo Glas ist: dort spiegelt sich der Himmel */
/** Fenster einer Gegend fürs gemalte Wandbild: Maße in Metern, Farbe der Läden oder keine, Rahmenfarbe, Steinrahmen */
type Pane = { win: [number, number, number, number]; shutter: string | null; frame: string; surround: boolean };
function windowTexture(plaster: HTMLImageElement, ani: number, arid = false, pane: Pane = { win: [1.25, 1.45, .95, 3.4], shutter: '#6f8478', frame: '#f6f5f1', surround: false }) {
  const N = 512, c = document.createElement('canvas'), o = document.createElement('canvas'); c.width = c.height = o.width = o.height = N; const g = c.getContext('2d')!, r = o.getContext('2d')!;
  g.fillStyle = '#e6e6e6'; g.fillRect(0, 0, N, N); g.globalCompositeOperation = 'overlay'; g.drawImage(plaster, 0, 0, N, N); g.drawImage(plaster, 0, 0, N, N); g.globalCompositeOperation = 'source-over'; r.fillStyle = 'rgb(0,238,0)'; r.fillRect(0, 0, N, N);
  const dirt = g.createLinearGradient(0, N, 0, N - 76); dirt.addColorStop(0, 'rgba(60,50,40,.22)'); dirt.addColorStop(1, 'rgba(60,50,40,0)'); g.fillStyle = dirt; g.fillRect(0, N - 76, N, 76); g.fillStyle = 'rgba(0,0,0,.06)'; g.fillRect(0, 0, N, 5);
  if (arid) {
    // Heiße Gegend: Betonrahmen mit ausgemauerten Feldern, kleine Fenster ohne Läden
    g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(0, 0, N, 26); g.fillRect(0, 0, 16, N); g.fillRect(N - 16, 0, 16, N); g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(16, 26, N - 32, 5); g.fillStyle = 'rgba(0,0,0,.05)'; for (let yy = 40; yy < N; yy += 18) g.fillRect(16, yy, N - 32, 2);
    const x = 196, w = 120, y = 170, h = 170; g.save(); g.shadowColor = 'rgba(0,0,0,.4)'; g.shadowBlur = 10; g.shadowOffsetY = 4; g.fillStyle = '#5b4636'; g.fillRect(x - 7, y - 7, w + 14, h + 14); g.restore();
    const glass = g.createLinearGradient(0, y, 0, y + h); glass.addColorStop(0, '#5d6c7c'); glass.addColorStop(1, '#232b35'); g.fillStyle = glass; g.fillRect(x, y, w, h); r.fillStyle = 'rgb(0,30,120)'; r.fillRect(x, y, w, h); g.fillStyle = '#5b4636'; g.fillRect(x + w / 2 - 3, y, 6, h); g.fillStyle = 'rgba(0,0,0,.32)'; g.fillRect(x, y, w, 12);
    g.fillStyle = 'rgba(255,255,255,.3)'; g.fillRect(x - 12, y + h + 7, w + 24, 9); g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(x - 10, y + h + 16, w + 20, 6);
  } else {
  // Ein Bild ist ein Fensterfeld: so breit wie der Abstand der Fenster und ein Geschoss hoch
  const wh = Math.min(pane.win[1], 2.75 - pane.win[2]), w = Math.round(pane.win[0] / pane.win[3] * N), h = Math.round(wh / 3.1 * N), x = Math.round((N - w) / 2), y = Math.round(N - (pane.win[2] + wh) / 3.1 * N), sw = Math.min(Math.round(w / 2), x - 14), bar = pane.win[1] > 1.3 ? 8 : 0, by = y + Math.round(h * .32);
  // Läden links und rechts mit Lamellen
  if (pane.shutter && sw > 16) for (const sx of [x - sw - 8, x + w + 8]) { g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(sx + 3, y - 2, sw + 2, h + 12); g.fillStyle = pane.shutter; g.fillRect(sx, y - 6, sw, h + 12); g.fillStyle = 'rgba(0,0,0,.2)'; for (let yy = y + 2; yy < y + h; yy += 11) g.fillRect(sx + 5, yy, sw - 10, 4); g.fillStyle = 'rgba(255,255,255,.12)'; for (let yy = y + 6; yy < y + h; yy += 11) g.fillRect(sx + 5, yy, sw - 10, 2); }
  if (pane.surround) { g.fillStyle = 'rgba(0,0,0,.14)'; g.fillRect(x - 28, y - 28, w + 60, h + 46); g.fillStyle = '#ece7da'; g.fillRect(x - 30, y - 32, w + 60, h + 46); }
  // Laibung mit Schatten, Rahmen, Glas mit Spiegelung, Sprossen, Fensterbank
  g.save(); g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 14; g.shadowOffsetY = 6; g.fillStyle = pane.frame; g.fillRect(x - 12, y - 12, w + 24, h + 24); g.restore();
  const glass = g.createLinearGradient(0, y, 0, y + h); glass.addColorStop(0, '#8296ac'); glass.addColorStop(.5, '#4b5b6e'); glass.addColorStop(1, '#313d4b'); g.fillStyle = glass; g.fillRect(x, y, w, h); r.fillStyle = 'rgb(0,18,150)'; r.fillRect(x, y, w, h);
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = 'rgba(255,255,255,.16)'; g.beginPath(); g.moveTo(x - 20, y + 150); g.lineTo(x + 120, y); g.lineTo(x + 176, y); g.lineTo(x + 16, y + 190); g.fill(); g.fillStyle = 'rgba(0,0,0,.34)'; g.fillRect(x, y, w, 14); g.fillRect(x, y, 6, h); g.restore();
  g.fillStyle = pane.frame; g.fillRect(x + w / 2 - 5, y, 10, h); g.fillRect(x, by, w, bar); r.fillStyle = 'rgb(0,238,0)'; r.fillRect(x + w / 2 - 5, y, 10, h); r.fillRect(x, by, w, bar);
  g.fillStyle = '#fbfaf6'; g.fillRect(x - 24, y + h + 12, w + 48, 16); g.fillStyle = 'rgba(0,0,0,.26)'; g.fillRect(x - 20, y + h + 28, w + 40, 9);
  }
  g.fillStyle = '#dedede'; g.fillRect(0, N - 8, 8, 8);
  const map = new CanvasTexture(c); map.colorSpace = SRGBColorSpace; const orm = new CanvasTexture(o); orm.colorSpace = NoColorSpace; for (const t of [map, orm]) { t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = ani; } return { map, orm };
}
function bannerTexture() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 64; const g = c.getContext('2d')!; g.fillStyle = '#0b1220'; g.fillRect(0, 0, 512, 64); g.fillStyle = '#f2f5fa'; g.font = '700 44px "Sofia Sans Condensed Variable", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Ziel', 256, 34);
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; return t;
}
/** Färbt eine Form von unten dunkel nach oben hell */
const shade = (g: BufferGeometry, low: string, high: string, uv?: [number, number]) => { g.computeBoundingBox(); const p = g.getAttribute('position'), a = new Float32Array(p.count * 3), lo = new Color(low), hi = new Color(high), m = new Color(), y0 = g.boundingBox!.min.y, h = g.boundingBox!.max.y - y0 || 1; for (let i = 0; i < p.count; i++) { m.copy(lo).lerp(hi, (p.getY(i) - y0) / h); a.set([m.r, m.g, m.b], i * 3); } g.setAttribute('color', new BufferAttribute(a, 3)); if (uv) { const t = g.getAttribute('uv'); for (let i = 0; i < t.count; i++) t.setXY(i, uv[0], uv[1]); } return g; };
const seeded = (seed: number) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
/** Laub: viele kleine Blätter auf durchsichtigem Grund. Die Ecke oben links ist deckend weiß, für den Stamm */
function leafTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!, rnd = seeded(5);
  for (let i = 0; i < 620; i++) { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * 116 * (.84 + .16 * Math.sin(a * 5 + 1)), l = 8 + rnd() * 9; g.save(); g.translate(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); g.rotate(rnd() * 3.14); g.fillStyle = `hsl(${86 + rnd() * 34} ${36 + rnd() * 24}% ${20 + rnd() * 30}%)`; g.beginPath(); g.ellipse(0, 0, l, l * .45, 0, 0, 7); g.fill(); g.restore(); }
  g.fillStyle = '#fff'; g.fillRect(0, 0, 12, 12); const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 4; return t;
}
/** Nadeln einer Tanne, unten ausgefranst */
function firTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!, rnd = seeded(9); g.fillStyle = '#35553c'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 1500; i++) { g.strokeStyle = `hsl(${125 + rnd() * 30} ${22 + rnd() * 22}% ${16 + rnd() * 26}%)`; g.lineWidth = 1 + rnd() * 1.6; const x = rnd() * 128, y = rnd() * 128; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - .5) * 9, y + 5 + rnd() * 12); g.stroke(); }
  g.globalCompositeOperation = 'destination-out'; g.beginPath(); for (let x = 0; x < 128; x += 8) { g.moveTo(x, 128); g.lineTo(x + 4, 128 - 22 - rnd() * 16); g.lineTo(x + 8, 128); } g.fill();
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.wrapS = RepeatWrapping; t.anisotropy = 4; return t;
}
/** Tanne aus gefransten Kegeln, Laubbaum aus vielen Blattflächen. So wirken sie aus der Nähe nicht kantig */
function treeShapes() {
  const fir = mergeGeometries([shade(new CylinderGeometry(.14, .26, 2.6, 6, 1, true).translate(0, 1.3, 0), '#4a3b30', '#5e4c3e', [.5, .92]), ...[[2.6, 3.4, 3.1], [2.2, 3.2, 4.6], [1.8, 3, 6.1], [1.4, 2.7, 7.5], [1, 2.4, 8.8], [.6, 2, 10]].map(([r, h, y], i) => { const g = shade(new ConeGeometry(r, h, 10, 1, true).rotateY(i * .7).translate(0, y, 0), '#5d7a5c', i % 2 ? '#d5efcf' : '#c3e0bd'), t = g.getAttribute('uv'); for (let k = 0; k < t.count; k++) t.setX(k, t.getX(k) * 4); return g; })])!;
  const rnd = seeded(3), cards: BufferGeometry[] = [];
  for (const [r, x, y, z] of [[2.5, 0, 5.3, 0], [2, 1.5, 5.9, .5], [1.9, -1.3, 6.1, -.7], [1.8, .2, 7.3, 1.1], [1.7, -.2, 6.7, -1.4], [1.5, .5, 8, -.2]]) for (let j = 0; j < 4; j++) cards.push(new PlaneGeometry(r * 2.5, r * 2.3).rotateX((rnd() - .5) * 1.5).rotateY(rnd() * 6.283).translate(x + (rnd() - .5) * .6, y + (rnd() - .5) * .5, z + (rnd() - .5) * .6));
  const crown = shade(mergeGeometries(cards)!, '#7f9a72', '#f2ffe6'), cp = crown.getAttribute('position'), cn = crown.getAttribute('normal'), v = new Vector3();
  for (let i = 0; i < cp.count; i++) { v.set(cp.getX(i), cp.getY(i) - 5.2, cp.getZ(i)).normalize(); v.y = Math.max(.15, v.y + .35); v.normalize(); cn.setXYZ(i, v.x, v.y, v.z); }
  const leafy = mergeGeometries([shade(new CylinderGeometry(.18, .34, 4.6, 6, 1, true).translate(0, 2.3, 0), '#4d3f33', '#62503f', [.02, .98]), crown])!;
  return [fir, leafy];
}



export default function World({ track, riders, inset = 0, sport, lift = false }: { track: Track; riders: Rider[]; inset?: number; sport: 'bike' | 'run'; /** Die Figur etwas höher ins Bild, weil unten Werte stehen */ lift?: boolean }) {
  const box = useRef<HTMLDivElement>(null), names = useRef<HTMLDivElement>(null), now = useRef({ riders, inset, view: 0, lift });
  const [state, setState] = useState<'load' | 'ok' | 'fail' | 'net'>('load'), [view, setView] = useState(() => Math.max(0, Math.min(VIEWS.length - 1, load('kamera2', 0)))), [eased, setEased] = useState(false), [sources, setSources] = useState<string[]>([]), [grade, setGrade] = useState<TierChoice>(tierChoice), [auto, setAuto] = useState<Tier | null>(null);
  now.current.riders = riders; now.current.inset = inset; now.current.view = view; now.current.lift = lift;

  useEffect(() => {
    const el = box.current!, tags = names.current!; let gl: WebGLRenderer;
    try { gl = new WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); } catch { setState('fail'); return; }
    photoTone(gl); gl.toneMappingExposure = 1;
    setState('load'); setEased(false);
    // Grafikstufe: gewählt oder aus dem Gerät geschätzt. Die Art der Oberflächen (Fotomaterial mit Relief und Spiegelwasser ab Hoch) steht mit dem Start fest, alles andere regelt der Regler im Betrieb nach
    const guess = guessTier(device(gl.getContext())), start: Tier = grade === 'auto' ? guess : grade, fine = start >= 2;
    let T: Tier = start, Q = QS[T], pr = Math.min(devicePixelRatio, Q.pr); gl.setPixelRatio(pr); el.dataset.tier = String(T); setAuto(T); gl.autoClear = false; el.append(gl.domElement);
    let dead = false, stop = () => { gl.dispose(); gl.forceContextLoss(); gl.domElement.remove(); };
    const frame = frameOf(track), path = pathOf(track, frame), road = roadOf(sport), bike = sport === 'bike';
    // Himmel und Licht je Gegend: Hochgebirge und Wüste mit harter Sonne, der Norden öfter bedeckt. Dieselbe Strecke hat immer dasselbe Wetter
    let top = -1e9, mean = 0; for (let i = 0; i < path.n; i++) { top = Math.max(top, path.y[i]); mean += path.y[i] / path.n; }
    const weather = skyFor(styleOf(frame.lat0, frame.lon0, mean), frame.lat0, (top + mean) / 2, Math.round(frame.lat0 * 997 + frame.lon0 * 499));
    const south = frame.lat0 < 0, snowFrom = snowLine(frame.lat0, frame.lon0), perm = snowLine(frame.lat0, frame.lon0, 0);
    Promise.all([look(gl, null, fine), loadSky(gl, weather, { tier: T, toward: SUN }), groundLook(gl, T, { snowLine: snowFrom, south }), waterMaps(T, Math.min(8, gl.capabilities.getMaxAnisotropy()))]).then(([L, SK, G, WM0]) => {
    if (dead) { L.free(); SK.dispose(); G.free(); WM0.dispose(); return; } L.soil = G; gl.setClearColor(SK.fog); el.dataset.sky = SK.kind; const SUNDIR = SK.sun.dir;
    const far = new Stage(), near = new Stage(), cam = new PerspectiveCamera(55, 1, .4, 9000), trash: { dispose: () => void }[] = [];
    const keep = <T extends { dispose: () => void }>(x: T) => { trash.push(x); return x; };
    const STAGES: [Stage, number, number][] = [[far, 40, 90000], [near, .4, 9000]];
    // Sonne und Himmelslicht kommen aus dem Himmelsbild. Einfache Oberflächen (Sparsam, Mittel) kennen kein Rundumlicht, sie bekommen dasselbe Licht von oben und unten
    const suns = [far, near].map(s => { s.fog = new FogExp2(SK.fog, fogDensity(SK.visibility)); const sun = new DirectionalLight(SK.sun.colour, SK.sun.intensity); sun.position.copy(SUNDIR); s.add(sun); if (fine) { s.environment = SK.environment; s.environmentIntensity = 1; } else s.add(new HemisphereLight(SK.ambient.sky, SK.ambient.ground, SK.ambient.intensity)); return sun; }), sun = suns[1];
    // Auf kräftigen Geräten rechnet das Licht wie in echt und der Himmel leuchtet mit, sonst einfacher
    const mk = (p: MeshLambertMaterialParameters, s: MeshStandardMaterialParameters = {}) => fine ? new MeshStandardMaterial({ roughness: 1, metalness: 0, ...(p as MeshStandardMaterialParameters), ...s }) : new MeshLambertMaterial(p), ani = Math.min(16, gl.capabilities.getMaxAnisotropy()), tile = (t: Texture, u: number, v: number) => { const c = keep(t.clone()); c.repeat.set(u, v); return c; };
    // Schatten von Bäumen, Häusern und Figuren, nur auf kräftigen Geräten und nur rund um die Figur
    let shadows = Q.shadow > 0; { gl.shadowMap.enabled = true; gl.shadowMap.type = fine ? PCFSoftShadowMap : PCFShadowMap; sun.castShadow = shadows; sun.shadow.mapSize.set(Q.shadow || 1024, Q.shadow || 1024); sun.shadow.radius = 2.2 * SK.sun.soft; sun.shadow.intensity = SK.sun.shade; const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 1; sc.far = 700; sc.updateProjectionMatrix(); sun.shadow.bias = -.0005; sun.shadow.normalBias = .5; near.add(sun.target); }
    far.add(SK.dome);

    // Straße samt Randstreifen, in Stücken, damit nur das Sichtbare gezeichnet wird
    const across = road.half * 2 / 3.2, ST0 = STYLES[styleOf(frame.lat0, frame.lon0)], roadMat = keep(tarmac(mk({ map: tile(L.map.asphalt, across, 1 / 3.2), color: bike ? '#a9aeb7' : '#b4b3af', polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, L.normal ? { normalMap: tile(L.normal.asphalt_n, across, 1 / 3.2), normalScale: new Vector2(.75, .75), roughness: .9 } : {}), L, fine, road.half * 2)), vergeMat = keep(earthy(mk({ vertexColors: true }), L, fine, 'rand'));
    const geom = (m: Flat) => { const g = keep(new BufferGeometry()); g.setAttribute('position', new BufferAttribute(m.pos, 3)); g.setAttribute('normal', new BufferAttribute(m.norm, 3)); if (m.uv.length) g.setAttribute('uv', new BufferAttribute(m.uv, 2)); if (m.col.length) g.setAttribute('color', new BufferAttribute(m.col, 3)); g.setIndex(new BufferAttribute(m.idx, 1)); g.computeBoundingSphere(); return g; };
    // Rand und Weg bekommen ihre Farbe von der Umgebung, sobald die Kachel dazu geladen ist
    const verges: Mesh[] = [], bands: Mesh[] = []; let hid = '';
    const strips: [BufferGeometry, BufferGeometry][] = [], GRASS = lin('#75895a'), tones = new Float32Array(path.n * 3); for (let i = 0; i < tones.length; i += 3) tones.set(GRASS, i);
    const paint = (e: Float32Array) => { const hit = new Set<number>(); for (let q = 0; q < e.length; q += 4) { const i = e[q], m = Math.min(strips.length - 1, Math.floor(i / 150)); if (i >= 0 && i < path.n) tones.set(e.subarray(q + 1, q + 4), i * 3);
      for (const s of i % 150 === 0 && m > 0 ? [m, m - 1] : [m]) { const k = i - s * 150, [rg, vg] = strips[s], vc = vg.getAttribute('color'), rc = rg.getAttribute('tone'); if (k < 0 || k * 8 + 7 >= vc.count) continue; for (let o = 0; o < 8; o++) vc.setXYZ(k * 8 + o, e[q + 1], e[q + 2], e[q + 3]); for (const o of [0, 1]) rc.setXYZ(k * 2 + o, e[q + 1], e[q + 2], e[q + 3]); hit.add(s); } }
      for (const s of hit) { strips[s][0].getAttribute('tone').needsUpdate = true; strips[s][1].getAttribute('color').needsUpdate = true; } };
    for (let a = 0; a < path.n - 1; a += 150) { const b = Math.min(path.n - 1, a + 150); const rg = geom(ribbon(path, a, b, road.half)), vg = geom(verge(path, a, b, road.half, 4.5, 9, GRASS, GRASS)), tn = new Float32Array((b - a + 1) * 6); for (let i = 0; i < tn.length; i += 3) tn.set(GRASS, i); rg.setAttribute('tone', new BufferAttribute(tn, 3)); rg.setAttribute('surf', new BufferAttribute(new Float32Array((b - a + 1) * 8), 4)); rg.setAttribute('mark', new BufferAttribute(new Float32Array((b - a + 1) * 4), 2)); strips.push([rg, vg]); const r = new Mesh(rg, roadMat), v = new Mesh(vg, vergeMat); r.receiveShadow = v.receiveShadow = true; near.add(r, v); verges.push(v); bands.push(r); }
    // Wasser, Brücken und Belag: die Kacheln melden je Punkt der Strecke, was dort ist. Daraus hebt sich die Fahrbahn über Brücken, der Rand endet am Wasser, und der Belag passt zum Ort
    const baseY = path.y.slice(), B = banksOf(path.n), deck = new Uint8Array(path.n), over = new Uint8Array(path.n), built = new Map<string, { sp: Span; things: Mesh[]; free: () => void }>(); let spans: Span[] = [], dirty: [number, number] | null = null;
    // Straßennetz der Umgebung: die Kacheln liefern fertige Flächen. mouths: dort mündet eine Straße in die Strecke, also kein Grasrand und kein überwachsener Fahrbahnrand
    const RL = keep(roadLook({ tier: T, yellow: rulesOf(styleOf(frame.lat0, frame.lon0), frame.lat0, frame.lon0).yellow, base: import.meta.env.BASE_URL + 'world/strasse/', anisotropy: ani })), mouths = new Set<number>();
    /** Belag an einem Punkt: 0 Asphalt mit Linien, 1 Asphalt, 2 Steinplatten, 3 Kies, 4 Erde, 5 Holzbohlen. Es gilt die Mehrheit der Nachbarn, damit er nicht alle paar Meter wechselt. Ehe die Kachel da ist, der übliche Belag der Gegend */
    const surfOf = (i: number) => { if (deck[i]) return deck[i] - 1; if (!B.known[i]) return bike ? 0 : ST0.stone ? 2 : 1; const n = [0, 0, 0, 0, 0, 0]; for (let k = Math.max(0, i - 5); k <= Math.min(path.n - 1, i + 5); k++) if (B.known[k]) n[B.surf[k]]++; return n.indexOf(Math.max(...n)); };
    const dress = (s: number) => { const a = s * 150, b = Math.min(path.n - 1, a + 150), [rg, vg] = strips[s], r = ribbon(path, a, b, road.half), v = verge(path, a, b, road.half, 4.5, 9, GRASS, GRASS, { lim: (i, side) => { const d = side ? B.dr[i] : B.dl[i]; return d > 90 ? 99 : d - road.half - .3; }, y: i => over[i] ? null : baseY[i], flat: i => B.city[i] > .3, skip: (i, side) => mouths.has(i * 2 + side) });
      for (const [g, m] of [[rg, r], [vg, v]] as const) { const p = g.getAttribute('position') as BufferAttribute, n = g.getAttribute('normal') as BufferAttribute; p.set(m.pos); n.set(m.norm); p.needsUpdate = n.needsUpdate = true; g.computeBoundingSphere(); }
      const ix = vg.index!; (ix.array as Uint32Array).fill(0); (ix.array as Uint32Array).set(v.idx); ix.needsUpdate = true;
      const sf = rg.getAttribute('surf') as BufferAttribute, mk2 = rg.getAttribute('mark') as BufferAttribute;
      for (let i = a; i <= b; i++) { const c = surfOf(i), hard = deck[i] || B.known[i] && B.city[i] > .35 && c < 2 ? 1 : 0; for (const o of [0, 1]) { sf.setXYZW((i - a) * 2 + o, c === 2 ? 1 : 0, c === 3 ? 1 : 0, c === 4 ? 1 : 0, c === 5 ? 1 : 0); mk2.setXY((i - a) * 2 + o, c === 0 ? 1 : 0, hard || mouths.has(i * 2 + o) ? 1 : 0); } }
      sf.needsUpdate = mk2.needsUpdate = true; };
    for (let s = 0; s < strips.length; s++) dress(s);
    const raise = (sp: Span) => { const K = kit(); bridge(K, path, baseY, sp, road.half, bike, { detail: T, tone: i => [tones[i * 3], tones[i * 3 + 1], tones[i * 3 + 2]] }); const things: Mesh[] = [];
      for (const [b, m] of [[K.plaster, PM.plaster], [K.trim, PM.trim], [K.glass, PM.glass], [K.concrete, PM.concrete], [K.brick, PM.brick], [K.stone, PM.stone], [K.roof, PM.roof], [K.metal, PM.metal]] as const) if (b.idx.length) { const f = b.flat(), g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(f.pos, 3)); g.setAttribute('normal', new BufferAttribute(f.norm, 3)); g.setAttribute('uv', new BufferAttribute(f.uv, 2)); g.setAttribute('color', new BufferAttribute(f.col, 3)); g.setIndex(new BufferAttribute(f.idx, 1)); g.computeBoundingSphere(); const mesh = new Mesh(g, m); mesh.castShadow = mesh.receiveShadow = true; near.add(mesh); things.push(mesh); }
      built.set(sp.key, { sp, things, free: () => things.forEach(t => { t.removeFromParent(); t.geometry.dispose(); }) }); };
    /** Neue Meldungen einarbeiten: Brücken suchen, Strecke heben, betroffene Stücke und Bauwerke neu bauen */
    const relay = () => { let [a, b] = dirty!; dirty = null; const next = spansOf(path, baseY, B, bike, (lat, lon) => STYLES[styleOf(lat, lon)], i => toGeo(frame, path.x[i], path.z[i])), keys = new Set(next.map(s => s.key)), reach = (sp: Span) => { let lo = sp.a - 2, hi = sp.b + 2; if (sp.open & 1) while (lo > 0 && !B.known[lo]) lo--; if (sp.open & 2) while (hi < path.n - 1 && !B.known[hi]) hi++; a = Math.min(a, lo); b = Math.max(b, hi); };
      for (const [k, o] of built) if (!keys.has(k)) { o.free(); built.delete(k); reach(o.sp); }
      relift(path, baseY, next, B.known); spans = next; deck.fill(0); over.fill(0);
      for (const sp of next) { const code = 1 + (sp.family === 'wood' ? 5 : sp.kind === 'bogen' && !bike ? 2 : bike ? 0 : 1), m0 = Math.min(...sp.w0) - .5, m1 = Math.max(...sp.w1) + .5;
        for (let k = sp.a; k <= sp.b; k++) if (path.y[k] - baseY[k] > .12 || k > sp.r0 && k < sp.r1) deck[k] = code;
        for (let k = Math.max(0, Math.ceil(m0 / path.step)); k <= Math.min(path.n - 1, Math.floor(m1 / path.step)); k++) over[k] = 1;
        if (!built.has(sp.key)) { raise(sp); reach(sp); } }
      for (let s = Math.max(0, Math.floor((a - 6) / 150)); s <= Math.min(strips.length - 1, Math.floor((b + 6) / 150)); s++) dress(s);
      el.dataset.bridges = next.map(s => `${s.kind} ${Math.round(s.len)} m bei ${Math.round(s.w0[0])} m, +${s.lift.toFixed(1)}${s.open ? ' offen' : ''}`).join('; '); };
    // Zielbogen
    { const q = pose(path, path.total - 1.5), arch = new Group(), post = keep(new CylinderGeometry(.13, .13, 5.2, 8)), beam = keep(new BoxGeometry(road.half * 2 + 1.4, .9, .22)), grey = keep(mk({ color: '#d5dce8' }, { roughness: .5, metalness: .6 })), sign = keep(mk({ map: keep(bannerTexture()) }));
      for (const s of [-1, 1]) { const p = new Mesh(post, grey); p.castShadow = true; p.position.set(s * (road.half + .6), 2.6, 0); arch.add(p); } const top = new Mesh(beam, sign); top.position.y = 4.9; arch.add(top); arch.position.set(q.x, q.y, q.z); arch.lookAt(q.x + q.hx, q.y, q.z + q.hz); near.add(arch); }

    // Kacheln: Gelände, Häuser und Bäume baut ein eigener Faden
    const worker = new Worker(new URL('../lib/world.worker.ts', import.meta.url), { type: 'module' });
    worker.postMessage({ type: 'init', frame, path, half: road.half } satisfies Init);
    type Chunk = { kind: 'near' | 'far'; state: 'wait' | 'ok' | 'fail'; at: number; things: Object3D[]; free: (() => void)[]; /** Flächen des Straßennetzes, um sie auf eine andere Grafikstufe umzustellen */ roads?: Mesh[]; /** Maske der Kachel: wo der Boden ausgeschnitten ist (Wasser, Fahrbahn) */ mask?: Texture; /** Häuser mit Höhe in Metern, quadratisches Raster über die Kachel, für die Kamera */ block?: Uint8Array; /** Scharfe Luftbilder dieser Kachel */ sharp?: Mesh[]; /** Wie viel für diese Kachel gerade noch nachkommt: Wasser und Straßennetz, berichtigte Maske */ late?: number; /** Wie viele Teile noch nicht im Bild sind; gone: die Kachel wurde schon wieder verworfen */ left?: number; gone?: boolean; /** Ebene Wasserflächen: x, z, Höhe, Radius */ pools?: Float32Array; /** Baumgruppen nah an der Strecke: aus der Nähe Modelle, von weitem einfache Flächen */ lods?: { x: number; z: number; r: number; near: Object3D[]; far: Object3D[]; on: boolean }[]; /** Höhen und Neigung dieser Kachel, damit die Kamera nicht im Boden landet und das Gras weiß, wo es steht */ h?: { pos: Float32Array; norm: Float32Array; n: number; x0: number; x1: number; z0: number; z1: number }; /** Auskunft für die Wiese, siehe Done.cover */ cover?: Uint8Array };
    const chunks = new Map<string, Chunk>(), jobs = new Map<number, string>(), grids = new Map<number, { uv: BufferAttribute; idx: BufferAttribute }>(), sink = { value: new Vector3() }, range = { value: new Vector3(Q.nearR * .45, Q.nearR * .85, 0) }; let jobId = 0;
    const grid = (n: number) => { let g = grids.get(n); if (g) return g; const uv = new Float32Array((n + 1) ** 2 * 2), idx = new Uint32Array(n * n * 6); for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) uv.set([a / n, b / n], (b * (n + 1) + a) * 2); for (let b = 0, k = 0; b < n; b++) for (let a = 0; a < n; a++) { const i = b * (n + 1) + a; idx.set([i, i + n + 1, i + 1, i + 1, i + n + 1, i + n + 2], k); k += 6; } grids.set(n, g = { uv: new BufferAttribute(uv, 2), idx: new BufferAttribute(idx, 1) }); return g; };
    const picture = (b: ImageBitmap, color: boolean, free: (() => void)[]) => { const t = new Texture(b); t.flipY = false; if (color) { t.colorSpace = SRGBColorSpace; t.anisotropy = 8; } t.minFilter = LinearMipmapLinearFilter; t.needsUpdate = true; free.push(() => { t.dispose(); b.close(); }); return t; };
    const houseMats = new Map<number, Material>(), houseMatOf = (style: number) => { let m = houseMats.get(style); if (!m) { const q = STYLES[style] ?? STYLES[0], t = windowTexture(L.map.plaster.image as HTMLImageElement, ani, style === DRY, { win: q.win, shutter: q.shut >= .5 ? q.shutters[0] : null, frame: q.frames[0], surround: q.surround }); m = keep(mk({ vertexColors: true, map: keep(t.map), side: DoubleSide }, { roughnessMap: keep(t.orm), metalnessMap: t.orm, metalness: 1, envMapIntensity: style === DRY ? 1.2 : 1.3 })); houseMats.set(style, m); } return m; }, PM = keep(partMaterials(L, fine)), roofMat = PM.roof, markMat = PM.stone, partMats: Material[] = [PM.plaster, PM.trim, PM.glass, PM.concrete, PM.brick, ...PM.facades, PM.metal], treeTex = [firTexture(), leafTexture()].map(keep), treeMats = treeTex.map(map => keep(mk({ vertexColors: true, map, alphaTest: .4, side: DoubleSide }))), treeDepth = treeTex.map(map => keep(new MeshDepthMaterial({ depthPacking: RGBADepthPacking, map, alphaTest: .4, side: DoubleSide }))), shapes = treeShapes().map(keep);
    // Häuser aus der Nähe: Putz, Rahmen und Läden, Glas, flache Dächer, Ziegel, dann die Fotofassaden. Reihenfolge wie im Faden, der sie baut
    /** Steht hier ein Haus? Antwort: seine Höhe über dem Boden in Metern, sonst 0 */
    const houseAt = (x: number, z: number) => { for (const c of chunks.values()) { const g = c.h; if (!g || !c.block || x < g.x0 || x > g.x1 || z < g.z0 || z > g.z1) continue; const B = Math.round(Math.sqrt(c.block.length)); return c.block[Math.min(B - 1, Math.floor((z - g.z0) / (g.z1 - g.z0) * B)) * B + Math.min(B - 1, Math.floor((x - g.x0) / (g.x1 - g.x0) * B))]; } return 0; };
    const ground = (x: number, z: number) => { for (const c of chunks.values()) { const g = c.h; if (!g || x < g.x0 || x > g.x1 || z < g.z0 || z > g.z1) continue; const fx = (x - g.x0) / (g.x1 - g.x0) * g.n, fz = (z - g.z0) / (g.z1 - g.z0) * g.n, a = Math.min(g.n - 1, Math.floor(fx)), b = Math.min(g.n - 1, Math.floor(fz)), s = fx - a, u = fz - b, i = (b * (g.n + 1) + a) * 3 + 1, row = (g.n + 1) * 3; return (g.pos[i] * (1 - s) + g.pos[i + 3] * s) * (1 - u) + (g.pos[i + row] * (1 - s) + g.pos[i + row + 3] * s) * u; } return null; };
    // Auskunft über den Boden für die Wiese: Höhe, Neigung, Farbe und wie viel Gras wo wächst. Am Straßenrand gilt der Randstreifen, sonst Gelände und Bodenbild der Kachel
    const nearBy = finder(path, 16), tint3 = [0, 0, 0], rgb3 = [0, 0, 0], LIN = Float32Array.from({ length: 256 }, (_, i) => { const v = i / 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }), rise = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }; let hit: Chunk | null = null;
    const probe: GroundProbe = (x, z, spread, out) => {
      let c = hit; if (!c?.h || x < c.h.x0 || x > c.h.x1 || z < c.h.z0 || z > c.h.z1) { c = null; for (const k of chunks.values()) { const g = k.h; if (g && x >= g.x0 && x <= g.x1 && z >= g.z0 && z <= g.z1) { c = k; break; } } if (!c) return false; hit = c; }
      const g = c.h!, fx = (x - g.x0) / (g.x1 - g.x0) * g.n, fz = (z - g.z0) / (g.z1 - g.z0) * g.n, a = Math.min(g.n - 1, Math.floor(fx)), b = Math.min(g.n - 1, Math.floor(fz)), s = fx - a, u = fz - b, i = (b * (g.n + 1) + a) * 3, row = (g.n + 1) * 3, at = (v: Float32Array, o: number) => (v[i + o] * (1 - s) + v[i + 3 + o] * s) * (1 - u) + (v[i + row + o] * (1 - s) + v[i + row + 3 + o] * s) * u;
      let y = at(g.pos, 1), nx = at(g.norm, 0), ny = at(g.norm, 1), nz = at(g.norm, 2); const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      out[0] = y; out[1] = 0; out[2] = out[3] = out[4] = .1; out[5] = 0; out[6] = nx; out[7] = nz;
      const hitP = nearBy(x, z, road.half + 5 + spread), off = hitP ? hitP.dist : 99, pi = hitP ? hitP.i : 0;
      // Auf der Fahrbahn wächst nichts, auf Brücken auch daneben nicht
      if (hitP && (off < road.half + .1 + spread * .5 || over[pi] && off < road.half + 5)) return true;
      let kind = 0, allow = 1, cu = 0, cv = 0, ca = 0, cb = 0; const C = c.cover, CS = 512;
      let bare = false; if (C) { cu = Math.max(0, Math.min(CS - 1.001, (x - g.x0) / (g.x1 - g.x0) * CS - .5)); cv = Math.max(0, Math.min(CS - 1.001, (z - g.z0) / (g.z1 - g.z0) * CS - .5)); ca = Math.floor(cu); cb = Math.floor(cv); kind = C[(Math.round(cv) * CS + Math.round(cu)) * 4 + 3] & 15; }
      // Wüste: kahler Sand, nur hier und da ein Büschel trockenes Gras
      if (kind === 7) { kind = 3; bare = true; const q = Math.sin(Math.floor(x / 2.6) * 127.1 + Math.floor(z / 2.6) * 311.7) * 43758.5453; if (q - Math.floor(q) < .955) return true; }
      if (hitP && off < road.half + 4.5) {
        // Randstreifen: liegt auf Höhe der Straße und hat die Farbe, die der Boden daneben zeigt. Wo Wasser ihn kürzt, endet auch das Gras
        const i0 = Math.max(0, pi - 1), i1 = Math.min(path.n - 1, pi + 1), dx = path.x[i1] - path.x[i0], dz = path.z[i1] - path.z[i0], dl = Math.hypot(dx, dz) || 1, px = x - path.x[pi], pz = z - path.z[pi], along = (px * dx + pz * dz) / dl, right = px * -dz + pz * dx > 0, lim = right ? B.dr[pi] : B.dl[pi];
        if (lim <= 90 && off > road.half + Math.max(.15, Math.min(4.5, lim - road.half - .3)) - .2) return true;
        y = baseY[pi] + along * (baseY[i1] - baseY[i0]) / dl - .02 - (B.city[pi] > .3 ? .23 : .16) * (off - road.half) / 4.5; nx = nz = 0; ny = 1; rgb3[0] = tones[pi * 3]; rgb3[1] = tones[pi * 3 + 1]; rgb3[2] = tones[pi * 3 + 2];
      } else {
        if (!C) return true; const p = cu - ca, q = cv - cb, k0 = (cb * CS + ca) * 4, k1 = k0 + 4, k2 = k0 + CS * 4, k3 = k2 + 4, w0 = (1 - p) * (1 - q), w1 = p * (1 - q), w2 = (1 - p) * q, w3 = p * q;
        for (let k = 0; k < 3; k++) rgb3[k] = LIN[C[k0 + k]] * w0 + LIN[C[k1 + k]] * w1 + LIN[C[k2 + k]] * w2 + LIN[C[k3 + k]] * w3;
        allow = ((C[k0 + 3] >> 4) * w0 + (C[k1 + 3] >> 4) * w1 + (C[k2 + 3] >> 4) * w2 + (C[k3 + 3] >> 4) * w3) / 15; if (allow < .02) return true;
      }
      let amount = Math.min(1, soilGrass(rgb3, ny, tint3, kind === 3 ? 1 : 0) * 1.6) * allow; if (amount < .02) return true;
      const A = G.U.uSoilA.value; if (y > A.x - A.y * 2.5) amount *= 1 - snowCover(x, y, z, ny, nz, A.x, A.y, south);
      if (bare) amount *= .55; if (hitP) amount *= rise(road.half + spread * .5, road.half + .9 + spread * .5, off);
      out[0] = y; out[1] = amount; out[2] = tint3[0]; out[3] = tint3[1]; out[4] = tint3[2]; out[5] = kind; out[6] = nx; out[7] = nz; return true;
    };
    // Die Wiese: Halme rund um die Figur, je Stufe dichter. Sie wächst über mehrere Bilder, damit nichts ruckelt
    const field = grassField({ tier: T, kinds: [SORTS.wiese, SORTS.alm, SORTS.rasen, SORTS.steppe, SORTS.tundra, SORTS.schilf, SORTS.reis], probe, time: CLOCK, burst: false }), meadow = new Vector3(); near.add(field.group);
    // Vögel nur auf starken Geräten
    const flock = fine ? birds() : null; if (flock) near.add(flock.mesh);
    // Wasser spiegelt die Welt, auf kräftigen Geräten und nur wenn Wasser in der Nähe ist
    // Kacheln ohne Ausschnitt bekommen eine weiße Maske: so braucht der nahe Boden nur ein einziges Programm und nichts stockt, wenn die erste solche Kachel ins Bild kommt
    const whole = keep(new DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1)); whole.needsUpdate = true;
    const blank = keep(new Texture()), mir = fine ? keep(mirror(gl, blank)) : null; MIRROR.sun.value.copy(SUNDIR); let pool: number | null = null, mirOk = Q.mirror;
    // Wasser: je Art des Gewässers ein Aussehen (Kanal, See, Fluss, Meer, Hafen, Teich), alle teilen sich die Wellenbilder. Gespiegelt wird nur auf Ultra
    let WM = WM0, wmAsk = 0; const waters = new Map<WaterKind, Water>(), waterOf = (k: WaterKind) => { let wt = waters.get(k); if (!wt) { wt = water({ tier: T, maps: WM, kind: k, sun: SUNDIR, sunColor: SK.sun.colour.clone().multiplyScalar(SK.sun.intensity), ambient: SK.ambient.sky.clone().multiplyScalar(fine ? 0 : SK.ambient.intensity), skyLow: SK.fog, skyHigh: SK.ambient.sky, mirror: mir ? MIRROR : null }); waters.set(k, wt); el.dataset.water = [...waters.keys()].join(','); } return wt; };
    trash.push({ dispose: () => { waters.forEach(wt => wt.dispose()); WM.dispose(); } });
    // Die Kacheln werden schon gerechnet, während die Pflanzen laden. Was vorher fertig ist, wartet in held
    let plants: Flora | null = null, plantsDone = false; const held: MessageEvent<Done | Sharp | Mask>[] = []; flora().then(f => { plants = f; plantsDone = true; for (const e of held.splice(0)) got(e); });
    const pickOf = (l: Plant[], x: number, z: number) => l[Math.abs(Math.round(x * 7.3 + z * 3.1)) % l.length];
    /** Viele Pflanzen einer Sorte auf einmal. list: Nummern in data, je Pflanze sieben Werte, size: Höhe in Metern bei Größe 1 */
    const plant = (p: Plant, data: ArrayLike<number>, stride: number, list: number[], size: (s: number) => number, shadow: boolean, c: Chunk, wide = 1) => p.parts.map(part => { const m = new InstancedMesh(part.geo, part.mat, list.length); if (part.depth) m.customDepthMaterial = part.depth;
      list.forEach((i, k) => { const o = i * stride, s = size(data[o + 3]) / p.high; M.compose(v3.set(data[o], data[o + 1], data[o + 2]), q4.setFromAxisAngle(UP, data[o + 4]), s3.set(s * wide, s, s * wide)); m.setMatrixAt(k, M); m.setColorAt(k, tint.setScalar(Math.min(1.25, data[o + 5]))); });
      m.castShadow = shadow; m.computeBoundingSphere(); c.free.push(() => m.dispose()); return m; });
    const M = new Matrix4(), q4 = new Quaternion(), v3 = new Vector3(), s3 = new Vector3(), tint = new Color(), UP = new Vector3(0, 1, 0);
    // Neue Teile kommen erst ins Bild, wenn ihre Programme fertig übersetzt sind. Das läuft nebenher und hält kein Bild auf. Wo Wasser spiegelt, braucht jedes Material ein zweites Programm mit Nebel
    let wet = false, wetReady = false;
    // Ob ins Zwischenbild oder direkt auf den Bildschirm gezeichnet wird, entscheidet mit über das Programm: beim Übersetzen muss dasselbe gelten wie später beim Zeichnen
    const canPost = gl.extensions.has('EXT_color_buffer_float') || gl.extensions.has('EXT_color_buffer_half_float'), dummy = keep(new WebGLRenderTarget(1, 1)), build = (o: Object3D, stage: Stage) => { if (!canPost || T === 0) return gl.compileAsync(o, cam, stage); const was = gl.getRenderTarget(); gl.setRenderTarget(dummy); try { return gl.compileAsync(o, cam, stage); } finally { gl.setRenderTarget(was); } };
    const ready = (o: Object3D, stage: Stage): Promise<unknown> => { const a = build(o, stage); return wet ? a.then(() => { let b: Promise<unknown> = a; P.withFog(() => { b = build(o, stage); }); return b; }) : a; };
    // Fertige Teile kommen nach und nach ins Bild, wenige je Bild: so verteilt sich das Hochladen von Formen und Bildern auf die Grafikkarte
    // Wasser und Straßennetz kommen nach dem Boden: so steht die Kachel sofort, und ihre Programme halten den Start nicht auf. heavy: Teile mit großem Bild, davon kommt nur eines je Bild dazu. chores: Arbeit für die Grafikkarte, ein Stück je Bild
    const heavy = new WeakSet<Object3D>(), chores: (() => void)[] = [], follow = (c: Chunk, list: Object3D[]) => { if (!list.length) return; const crate = new Group(), go = () => { c.late!--; if (c.gone) return; c.left = (c.left ?? 0) + list.length; c.things.push(...list); for (const o of list) incoming.push([near, o, c]); }; crate.add(...list); ready(crate, near).then(go, go); };
    const incoming: [Stage, Object3D, Chunk][] = [], arrive = (c: Chunk, stage: Stage) => { c.left = c.things.length; for (const o of c.things) incoming.push([stage, o, c]); if (!c.left) c.state = 'ok'; };
    // Scharfe Luftbilder entlang der Strecke kommen nach der Kachel: je Stück eine Fläche genau auf dem Gelände, mit demselben Bodenmaterial, zum Rand des Streifens hin durchsichtig. So gelten Schnee, Wolkenschatten und Nässe auch dort
    const sharps = new Map<number, Chunk>(), srcIds = new Set<string>();
    const sharpen = (m: Sharp) => { const c = sharps.get(m.sharp); if (!c || c.gone || !c.h) { m.list.forEach(q => q.tex.close()); return; } const { pos, norm, n } = c.h, made: Mesh[] = []; let fresh = false; for (const u of m.used) if (!srcIds.has(u)) { srcIds.add(u); fresh = true; } if (fresh) setSources(credits(srcIds));
      for (const q of m.list) { const k = Math.max(1, Math.round(n * q.span)), a0 = Math.min(n - k, Math.round(q.u0 * n)), b0 = Math.min(n - k, Math.round(q.v0 * n)), cnt = (k + 1) ** 2, p = new Float32Array(cnt * 3), nn = new Float32Array(cnt * 3), uv = new Float32Array(cnt * 2), ix = new Uint32Array(k * k * 6);
        for (let b = 0; b <= k; b++) for (let a = 0; a <= k; a++) { const o = b * (k + 1) + a, i = ((b0 + b) * (n + 1) + a0 + a) * 3; p.set(pos.subarray(i, i + 3), o * 3); nn.set(norm.subarray(i, i + 3), o * 3); uv[o * 2] = (a0 + a) / n; uv[o * 2 + 1] = (b0 + b) / n; }
        for (let b = 0, o = 0; b < k; b++) for (let a = 0; a < k; a++) { const i = b * (k + 1) + a; ix.set([i, i + k + 1, i + 1, i + 1, i + k + 1, i + k + 2], o); o += 6; }
        const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(p, 3)); g.setAttribute('normal', new BufferAttribute(nn, 3)); g.setAttribute('uv', new BufferAttribute(uv, 2)); g.setIndex(new BufferAttribute(ix, 1)); g.computeBoundingSphere();
        const map = picture(q.tex, true, c.free); map.repeat.set(1 / q.span, 1 / q.span); map.offset.set(-q.u0 / q.span, -q.v0 / q.span);
        const mat = earthy(mk({ map, alphaMap: c.mask ?? whole, transparent: true, depthWrite: false }), L, fine, 'nah'), mesh = new Mesh(g, mat); mesh.receiveShadow = true; mesh.renderOrder = -20; c.free.push(() => { g.dispose(); mat.dispose(); }); made.push(mesh); }
      if (!made.length) return; (c.sharp ??= []).push(...made); for (const o of made) heavy.add(o); el.dataset.sharp = String(+(el.dataset.sharp ?? 0) + made.length); const crate = new Group(), go = () => { if (c.gone) return; c.left = (c.left ?? 0) + made.length; c.things.push(...made); for (const o of made) incoming.push([near, o, c]); if (m.edge.length) paint(m.edge); }; crate.add(...made); ready(crate, near).then(go, go); };
    const got = (e: MessageEvent<Done | Sharp | Mask>) => {
      if (!plantsDone) { held.push(e); return; }
      if ('sharp' in e.data && typeof e.data.sharp === 'number') { sharpen(e.data); return; }
      if ('mask' in e.data) { const m = e.data as Mask, c = sharps.get(m.mask); if (!c || c.gone || !c.mask) { m.hole.close(); return; } c.late = (c.late ?? 0) + 1; chores.push(() => { c.late!--; if (c.gone) { m.hole.close(); return; } const t = c.mask!; (t.image as ImageBitmap).close(); t.image = m.hole; t.needsUpdate = true; c.free.push(() => m.hole.close()); }); return; }
      const d = e.data as Done, late: Object3D[] = [], key = jobs.get(d.id), c = key ? chunks.get(key) : undefined; jobs.delete(d.id);
      if (!c) { if (d.ok) { d.tex?.close(); d.hole?.close(); } return; } c.at = performance.now();
      if (!d.ok) { c.state = 'fail'; return; }
      const g = new BufferGeometry(), { uv, idx } = grid(d.n); g.setAttribute('position', new BufferAttribute(d.pos, 3)); g.setAttribute('normal', new BufferAttribute(d.norm, 3)); g.setAttribute('uv', uv); g.setIndex(idx); g.computeBoundingSphere(); c.free.push(() => g.dispose());
      const mat = mk({ map: d.tex ? picture(d.tex, true, c.free) : null, alphaMap: d.hole ? picture(d.hole, false, c.free) : c.kind === 'near' ? whole : null, alphaTest: d.hole || c.kind === 'near' ? .5 : 0 }); c.free.push(() => mat.dispose());
      const land = new Mesh(g, c.kind === 'far' ? earthy(mat, L, false, 'fern', LOWER, { uLead: sink, uRange: range }) : earthy(mat, L, fine, 'nah')); c.things.push(land);
      if (c.kind === 'near' && d.sharp) { sharps.set(d.id, c); c.free.push(() => { sharps.delete(d.id); worker.postMessage({ type: 'drop', id: d.id } satisfies Drop); }); }
      if (c.kind === 'near') { land.receiveShadow = true; c.mask = mat.alphaMap ?? undefined; if (d.block) c.block = d.block; c.h = { pos: d.pos, norm: d.norm, n: d.n, x0: d.pos[0], x1: d.pos[d.n * 3], z0: d.pos[2], z1: d.pos[(d.n + 1) * d.n * 3 + 2] }; }
      // Die Wasserfläche: dieselbe Form wie der Boden, aber tiefer, und nur dort zu sehen, wo die Karte Wasser zeigt
      if (c.kind === 'near' && d.drop && d.water && mat.alphaMap) { g.setAttribute('drop', new BufferAttribute(d.drop, 1)); const wm = waterOf(d.water).make({ mask: mat.alphaMap, drop: true, shoreTex: 'wMask.r' }); c.free.push(() => wm.dispose()); const sea = new Mesh(g, wm); sea.receiveShadow = true; late.push(sea); }
      if (d.net) { if (d.net.sheets.length) { const made = RL.meshes(d.net); c.free.push(made.free); c.roads = made.list; late.push(...made.list); el.dataset.roads = String(+(el.dataset.roads ?? 0) + made.list.length); } let lo = Infinity, hi = -1; for (const k of d.net.mouths) if (!mouths.has(k)) { mouths.add(k); lo = Math.min(lo, k >> 1); hi = Math.max(hi, k >> 1); } if (hi >= 0) dirty = dirty ? [Math.min(dirty[0], lo), Math.max(dirty[1], hi)] : [lo, hi]; }
      if (d.edge.length) paint(d.edge); if (d.pools.length) c.pools = d.pools;
      if (d.banks.length) { const r = take(B, d.banks); if (r) dirty = dirty ? [Math.min(dirty[0], r[0]), Math.max(dirty[1], r[1])] : r; }
      for (const [flat, mat] of [[d.houses, houseMatOf(d.style)], [d.roofs, roofMat], [d.marks, markMat], ...d.parts.map((f, i) => [f, partMats[i]])] as [Flat | null, Material][]) if (flat) { const h = new BufferGeometry(); h.setAttribute('position', new BufferAttribute(flat.pos, 3)); h.setAttribute('normal', new BufferAttribute(flat.norm, 3)); h.setAttribute('uv', new BufferAttribute(flat.uv, 2)); h.setAttribute('color', new BufferAttribute(flat.col, 3)); h.setIndex(new BufferAttribute(flat.idx, 1)); h.computeBoundingSphere(); c.free.push(() => h.dispose()); const hm = new Mesh(h, mat); hm.castShadow = hm.receiveShadow = true; c.things.push(hm); }
      // Bäume in Feldern statt einer Menge je Kachel: gezeichnet und beschattet wird nur, was im Bild oder nahe der Figur steht
      d.trees.forEach((t, k) => { const n = t.length / 6, wide = T >= 2 ? 300 : 600, fields = new Map<number, number[]>(); for (let i = 0; i < n; i++) { const key = Math.floor(t[i * 6] / wide) * 8192 + Math.floor(t[i * 6 + 2] / wide); let l = fields.get(key); if (!l) fields.set(key, l = []); l.push(i); }
        for (const l of fields.values()) { const m = new InstancedMesh(shapes[k], treeMats[k], l.length); m.customDepthMaterial = treeDepth[k];
          l.forEach((i, at) => { const s = t[i * 6 + 3]; M.compose(v3.set(t[i * 6], t[i * 6 + 1], t[i * 6 + 2]), q4.setFromAxisAngle(UP, t[i * 6 + 4]), s3.set(s, s * (.85 + (t[i * 6 + 5] - .82)), s)); m.setMatrixAt(at, M); m.setColorAt(at, tint.setScalar(t[i * 6 + 5])); });
          m.castShadow = true; m.computeBoundingSphere(); c.free.push(() => m.dispose()); c.things.push(m); } });
      if (d.hero.length) { const H = d.hero, cells = new Map<string, number[]>(); for (let i = 0; i < H.length / 7; i++) { const k = Math.floor(H[i * 7] / 96) + '/' + Math.floor(H[i * 7 + 2] / 96); let l = cells.get(k); if (!l) cells.set(k, l = []); l.push(i); }
        c.lods = []; for (const list of cells.values()) { let cx = 0, cz = 0; for (const i of list) { cx += H[i * 7] / list.length; cz += H[i * 7 + 2] / list.length; } const lod = { x: cx, z: cz, r: Q.heroR, near: [] as Object3D[], far: [] as Object3D[], on: false };
          for (const k of [0, 1]) { const l = list.filter(i => (H[i * 7 + 6] === 0) === (k === 0)); if (!l.length) continue; const m = new InstancedMesh(shapes[k], treeMats[k], l.length); m.customDepthMaterial = treeDepth[k]; l.forEach((i, n) => { const s = H[i * 7 + 3]; M.compose(v3.set(H[i * 7], H[i * 7 + 1] - .15, H[i * 7 + 2]), q4.setFromAxisAngle(UP, H[i * 7 + 4]), s3.set(s, s, s)); m.setMatrixAt(n, M); m.setColorAt(n, tint.setScalar(H[i * 7 + 5] - .06)); }); m.castShadow = true; m.computeBoundingSphere(); c.free.push(() => m.dispose()); lod.far.push(m); }
          if (plants) { const P = plants, sorts = new Map<Plant, number[]>(); for (const i of list) { const kind = H[i * 7 + 6], x = H[i * 7], z = H[i * 7 + 2], birch = P.birch.length && Math.abs(Math.round(x * 1.7 + z * 2.3)) % 6 === 0, p = pickOf(kind === 0 ? P.pine : kind === 2 && P.palm.length ? P.palm : birch ? P.birch : P.leafy, x, z); let l = sorts.get(p); if (!l) sorts.set(p, l = []); l.push(i); }
            for (const [p, l] of sorts) lod.near.push(...plant(p, H, 7, l, s => 5.4 + (s - .85) * 5.2, true, c)); for (const m of lod.near) m.visible = false; }
          c.lods.push(lod); c.things.push(...lod.far, ...lod.near); } }
      // Büsche am Straßenrand, in Gruppen, die erst aus der Nähe erscheinen
      if (d.bushes.length && plants?.bush[0]) { const T = d.bushes, bush = plants.bush[0], cells = new Map<string, number[]>(); for (let i = 0; i < T.length / 6; i++) { const key = Math.floor(T[i * 6] / 80) + '/' + Math.floor(T[i * 6 + 2] / 80); let l = cells.get(key); if (!l) cells.set(key, l = []); l.push(i); }
        c.lods ??= []; for (const l of cells.values()) { const lod = { x: 0, z: 0, r: 230, near: [] as Object3D[], far: [] as Object3D[], on: false }; for (const i of l) { lod.x += T[i * 6] / l.length; lod.z += T[i * 6 + 2] / l.length; }
          lod.near.push(...plant(bush, T, 6, l, s => .8 + s * .5, false, c)); for (const m of lod.near) m.visible = false; c.lods.push(lod); c.things.push(...lod.near); } }
      if (c.kind === 'near' && c.h) { if (d.cover) c.cover = d.cover; hit = null; field.refresh(c.h.x0 - 60, c.h.z0 - 60, c.h.x1 + 60, c.h.z1 + 60); }
      const stage = c.kind === 'far' ? far : near, crate = new Group(); crate.add(...c.things);
      if (late.length) c.late = (c.late ?? 0) + 1; const on = () => { if (chunks.get(key!) !== c) return; arrive(c, stage); follow(c, late); };
      ready(crate, stage).then(on, on);
    };
    worker.onmessage = got;
    const drop = (key: string) => { const c = chunks.get(key); if (!c) return; c.gone = true; c.things.forEach(t => t.removeFromParent()); c.free.forEach(f => f()); chunks.delete(key); };
    let lastPlan = 0, started = performance.now(), shown = false, shownAt = 0, loading = true;
    const plan = (t: number, d: number) => {
      lastPlan = t; const here = pose(path, d), ahead = pose(path, Math.min(path.total, d + 350)), want = new Map<string, [string, number, number, number, number]>(), hold = new Set<string>();
      for (const [p, w] of [[here, 1], [ahead, 1.3]] as const) { const [lat, lon] = toGeo(frame, p.x, p.z);
        for (const [kind, z, r] of [['near', 14, Q.nearR], ['far', 11, Q.farR]] as const) { for (const [x, y, dist] of tilesNear(lat, lon, z, r)) { const k = `${kind}/${z}/${x}/${y}`; if (!want.has(k) || want.get(k)![4] > dist * w) want.set(k, [kind, z, x, y, dist * w]); } for (const [x, y] of tilesNear(lat, lon, z, r * 1.7)) hold.add(`${kind}/${z}/${x}/${y}`); } }
      // Führt eine Brücke in eine Kachel, die noch fehlt, wird die mitgeladen. So steht das Bauwerk ganz, ehe man es betritt
      for (const sp of spans) for (const i of sp.probe) { const gap = Math.abs(i * path.step - d); if (gap > 3000) continue; const [lat, lon] = toGeo(frame, path.x[i], path.z[i]); for (const [x, y] of tilesNear(lat, lon, 14, 1)) { const k = `near/14/${x}/${y}`; hold.add(k); if (!want.has(k)) want.set(k, ['near', 14, x, y, gap]); } }
      for (const k of [...chunks.keys()]) if (!hold.has(k) && chunks.get(k)!.state !== 'wait') drop(k);
      // Bis die Welt steht, rechnet der Helfer nur eine nahe Kachel auf einmal, die unter der Figur zuerst: so steht sie am schnellsten
      const busy = { near: 0, far: 0 }; for (const k of jobs.values()) busy[chunks.get(k)?.kind ?? 'near']++;
      for (const [k, [kind, z, x, y]] of [...want].sort((a, b) => a[1][4] - b[1][4])) {
        const c = chunks.get(k); if (c && (c.state !== 'fail' || t - c.at < 20000)) continue; if (busy[kind as 'near' | 'far'] >= (kind === 'near' && shown ? 3 : 1)) continue; if (c) drop(k);
        busy[kind as 'near' | 'far']++; const id = ++jobId; jobs.set(id, k); chunks.set(k, { kind: kind as 'near' | 'far', state: 'wait', at: t, things: [], free: [] });
        worker.postMessage({ type: 'tile', id, kind: kind as 'near' | 'far', z, x, y, n: kind === 'near' ? Q.n : Q.farN, tex: Q.tex, treeCell: Q.treeCell, treeMax: Q.treeMax, houseMax: Q.houseMax, grass: Q.grass, alm: perm - 1500, tundra: perm - 550, hero: Q.hero, tier: T } satisfies Job);
      }
      // Für die Prüfungen: solange rundum noch Kacheln fehlen oder gerechnet werden, gilt die Welt als nicht fertig (data-tiles ist dann 0)
      loading = false; for (const k of want.keys()) { const c = chunks.get(k); if (!c || c.state === 'wait') { loading = true; break; } }
      // Fertig, sobald der Boden unter der Figur steht, spätestens nach einer Weile
      if (!shown) { const [lat, lon] = toGeo(frame, here.x, here.z), [x, y] = tilesNear(lat, lon, 14, 1)[0] ?? [], c = chunks.get(`near/14/${x}/${y}`); if (c?.state === 'ok' || t - started > 15000) { shown = true; shownAt = t; setState('ok'); } }
    };

    // Figuren
    type Rd = { fig: Figure; key: string; d: number; side: number; srcD: number; srcV: number; t: number; v: number; tag: HTMLSpanElement | null; name: string; said: string };
    const figs = new Map<string, Rd>(), pos = new Vector3(), look = new Vector3(), eye = new Vector3(), aim = new Vector3(), eyeO = new Vector3(), aimO = new Vector3(); let camSet = false, shotWas = -1, orbit = { yaw: 0, pitch: 0, zoom: 1, hold: 0 };
    const gone = (id: string) => { const f = figs.get(id); if (!f) return; f.fig.root.removeFromParent(); f.fig.dispose(); f.tag?.remove(); figs.delete(id); };

    let raf = 0, last = performance.now(), winT = 0, winN = 0, w = 0, h = 0, frames = 0, since = last;
    // Nachbearbeitung je Stufe: Eckenschatten, Dunst, Leuchten und Kantenglättung. Sparsam zeichnet direkt
    const P = post(gl, STAGES, cam, { tier: T, haze: SK.visibility, hazeColor: SK.fog, sun: SUNDIR, sunColor: SK.sun.colour });
    const size = () => { w = el.clientWidth; h = el.clientHeight; gl.setSize(w, h, false); P.resize(w, h, pr); };
    const ro = new ResizeObserver(size); ro.observe(el); size();
    // Stufe im Betrieb wechseln: nur was nichts neu bauen muss. Neue Kacheln und Brücken kommen danach in der neuen Dichte, Material und Spiegel bleiben wie beim Start
    const tune = (t: Tier) => { T = t; Q = QS[t]; pr = Math.min(devicePixelRatio, Q.pr); gl.setPixelRatio(pr); gl.setSize(w, h, false); P.set({ tier: t }); P.resize(w, h, pr); void G.set({ tier: t }).catch(() => { }); field.set({ tier: t }); shadows = Q.shadow > 0; sun.castShadow = shadows; if (shadows && sun.shadow.mapSize.x !== Q.shadow) { sun.shadow.mapSize.set(Q.shadow, Q.shadow); sun.shadow.map?.dispose(); sun.shadow.map = null; } mirOk = Q.mirror; RL.set({ tier: t }); for (const c of chunks.values()) if (c.roads) RL.refresh(c.roads); waters.forEach(wt => wt.set({ tier: t })); { const ask = ++wmAsk; void waterMaps(t, Math.min(8, gl.capabilities.getMaxAnisotropy())).then(m => { if (dead || ask !== wmAsk) { m.dispose(); return; } const old = WM; WM = m; waters.forEach(wt => wt.set({ tier: T, maps: m })); old.dispose(); }, () => { }); } range.value.set(Q.nearR * .45, Q.nearR * .85, 0); el.dataset.tier = String(t); setAuto(t); setEased(t < start); };
    const gov = governor(start, Math.min(3, guess + 1) as Tier, tune, grade === 'auto'); let busy = 0;
    // Mit der Maus umsehen und heranholen. Nach ein paar Sekunden folgt die Kamera wieder
    const cv = gl.domElement; let drag: { x: number; y: number } | null = null;
    const down = (e: PointerEvent) => { if (e.pointerType !== 'mouse') return; drag = { x: e.clientX, y: e.clientY }; cv.setPointerCapture(e.pointerId); }, move = (e: PointerEvent) => { if (!drag) return; orbit.yaw -= (e.clientX - drag.x) * .006; orbit.pitch = Math.max(-.5, Math.min(1.1, orbit.pitch + (e.clientY - drag.y) * .005)); drag = { x: e.clientX, y: e.clientY }; orbit.hold = performance.now() + 6000; }, up = () => { drag = null; };
    const wheel = (e: WheelEvent) => { e.preventDefault(); orbit.zoom = Math.max(.5, Math.min(4, orbit.zoom * Math.exp(e.deltaY * .001))); };
    cv.addEventListener('pointerdown', down); cv.addEventListener('pointermove', move); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('wheel', wheel, { passive: false });

    // Einmal je Sekunde zählen, was das Hauptbild kostet: ferne und nahe Bühne, ohne Schatten, Spiegel und Nachbearbeitung
    let statAt = performance.now(), snap = false, mainTris = 0, mainCalls = 0; near.onAfterRender = () => { if (snap) { snap = false; mainTris = gl.info.render.triangles; mainCalls = gl.info.render.calls; } };
    const tick = (t: number) => {
      raf = requestAnimationFrame(tick); const t0 = performance.now(), gap = t - last, dt = Math.min(.1, gap / 1000), soft = 1 - Math.exp(-dt * 5); last = t; if (!w || !h) return; CLOCK.value = t / 1000;
      // Schafft das Gerät die Welt nicht flüssig, geht der Regler eine Stufe herunter (nur bei "Automatisch"). Reicht das nicht oder ist die Stufe fest gewählt, sinkt die Pixeldichte. Die Steuerung der Geräte geht vor
      if (!document.hidden && gap < 2000 && shown && t - shownAt > 4000) { gov.frame(gap); winT += gap; winN++; if (winT > 4000) { const slow = winT / winN > 45; winT = winN = 0; if (slow && (T === 0 || grade !== 'auto') && pr > .55) { pr = Math.max(.5, pr * .72); gl.setPixelRatio(pr); gl.setSize(w, h, false); P.resize(w, h, pr); setEased(true); } } }
      if (dirty) relay();
      for (let k = shown ? 3 : 1e9; k > 0 && incoming.length; k--) { const [stage, o, c] = incoming.shift()!; if (c.gone) { k++; continue; } stage.add(o); if (heavy.has(o)) k -= 2; if (--c.left! === 0) { c.state = 'ok'; c.at = performance.now(); } }
      if (shown) chores.shift()?.(); else while (chores.length) chores.shift()!();
      const list = now.current.riders, seen = new Set<string>();
      for (const r of list) {
        seen.add(r.id); const key = `${r.sport} ${r.color} ${!!r.ghost} ${r.look ?? ''}`; let f = figs.get(r.id); if (f && f.key !== key) { gone(r.id); f = undefined; }
        if (!f) { const fig = figure(r.sport, r.color, r.ghost, r.look); fig.root.traverse(o => { const m = o as Mesh; if (m.isMesh && !(m.material as Material).transparent) m.castShadow = true; }); near.add(fig.root); let tag: HTMLSpanElement | null = null; if (!r.me) { tag = document.createElement('span'); tag.textContent = r.name; tag.style.setProperty('--c', r.color); tags.append(tag); } figs.set(r.id, f = { fig, key, d: r.d, side: sideOf(0, sport), srcD: r.d, srcV: r.v ?? 0, t, v: r.v ?? 0, tag, name: r.name, said: '' }); }
        if (f.srcD !== r.d || r.v !== undefined && f.srcV !== r.v) { if (r.v === undefined && t > f.t) f.srcV = Math.max(0, (r.d - f.srcD) / (t - f.t) * 1000); else if (r.v !== undefined) f.srcV = r.v; f.srcD = r.d; f.t = t; }
        const est = Math.min(path.total, f.srcD + f.srcV * Math.min(1.5, (t - f.t) / 1000)), was = f.d; f.d = Math.abs(est - f.d) > 300 ? est : f.d + (est - f.d) * soft; f.v += ((dt > 0 ? Math.max(0, f.d - was) / dt : 0) - f.v) * Math.min(1, dt * 4);
      }
      for (const id of [...figs.keys()]) if (!seen.has(id)) gone(id);
      if (el.dataset.at) for (const f of figs.values()) f.d = Math.min(path.total, +el.dataset.at); // zum Ansehen einer Stelle
      const lane = lanes([...figs].map(([id, f]) => ({ id, d: f.d, v: f.srcV }))), leadR = list.find(r => r.lead) ?? list.find(r => r.me) ?? list[0], lead = leadR && figs.get(leadR.id);
      for (const [id, f] of figs) { const q = pose(path, f.d); f.side += (sideOf(lane.get(id) ?? 0, sport) - f.side) * (1 - Math.exp(-dt * 1.6)); const o = f.fig.root; o.position.set(q.x - q.hz * f.side, q.y + .07, q.z + q.hx * f.side); o.lookAt(o.position.x + q.hx, o.position.y + q.slope, o.position.z + q.hz); f.fig.update(dt, f.v, list.find(r => r.id === id)?.cad); }
      if (lead) {
        flock?.update(t / 1000, lead.fig.root.position.x, lead.fig.root.position.y, lead.fig.root.position.z);
        // Regie: alle paar Sekunden eine andere Kamera, mit hartem Schnitt. data-cam: fester Blick zum Ansehen einer Stelle (Drehung/Abstand/Höhe)
        const chosen = now.current.view, shot = chosen === VIEWS.length - 1 ? SHOW[Math.floor(t / CUT) % SHOW.length] : chosen, free = el.dataset.cam?.split('/').map(Number), V: View = free ? { name: 'Frei', yaw: free[0], back: free[1], high: free[2], fwd: 0 } : VIEWS[shot], k = (bike ? 1 : .86) * orbit.zoom, q = pose(path, lead.d), me = lead.fig.root.position, turn = Math.atan2(q.hx, q.hz);
        if (shot !== shotWas) { shotWas = shot; camSet = false; el.dataset.view = V.name; }
        if (t > orbit.hold && !drag) { orbit.yaw += -orbit.yaw * Math.min(1, dt * 2.5); orbit.pitch += -orbit.pitch * Math.min(1, dt * 2.5); }
        lead.fig.root.visible = !V.ego;
        if (V.ego) {
          // Aus den eigenen Augen, mit der Maus kann man sich umsehen
          const a = turn + orbit.yaw, top = lead.fig.top - .14; pos.set(me.x + q.hx * .3, me.y + top, me.z + q.hz * .3); look.set(pos.x + Math.sin(a) * V.fwd, pos.y + (q.slope - orbit.pitch * .8) * V.fwd - 1.2, pos.z + Math.cos(a) * V.fwd);
        } else if (V.yaw !== undefined || Math.abs(orbit.yaw) > .02 || Math.abs(orbit.pitch) > .02) {
          // Frei um die Figur herum: von der Seite, von vorn, von oben oder mit der Maus gedreht
          const a = turn + Math.PI + (V.yaw ?? 0) + orbit.yaw + (V.spin ? t / 1000 * V.spin : 0), r = V.back * k; pos.set(me.x + Math.sin(a) * r, me.y + V.high * k * (1 + orbit.pitch * 1.6), me.z + Math.cos(a) * r); look.set(me.x, me.y + 1.05, me.z);
        } else {
          // Sonst hinter der Figur auf der Straße, dann steht nie ein Hang im Weg
          const dB = lead.d - V.back * k, p = pose(path, Math.max(0, dB)), ex = Math.min(0, dB); pos.set(p.x + p.hx * ex - p.hz * lead.side * .5, p.y + V.high * k, p.z + p.hz * ex + p.hx * lead.side * .5); look.set(me.x + q.hx * V.fwd, me.y + 1.5 + q.slope * V.fwd, me.z + q.hz * V.fwd);
        }
        if (!V.ego) { const gy = ground(pos.x, pos.z); if (gy !== null && pos.y < gy + 1.3) pos.y = gy + 1.3; }
        // Steht ein Haus zwischen Figur und Kamera oder säße die Kamera in einem, rückt sie näher an die Figur heran, bis der Blick frei ist
        if (!V.ego && !houseAt(me.x, me.z)) { const hx = me.x, hy = me.y + 1.5, hz = me.z, N = 16; let free = 1; for (let i = 2; i <= N; i++) { const f = i / N, x = hx + (pos.x - hx) * f, y = hy + (pos.y - hy) * f, z = hz + (pos.z - hz) * f, hh = houseAt(x, z); if (hh > 0) { const gy = ground(x, z); if (gy !== null && y < gy + hh + .5) { free = Math.max(.14, (i - 1.5) / N); break; } } } if (free < 1) pos.set(hx + (pos.x - hx) * free, hy + (pos.y - hy) * free + (1 - free) * .5, hz + (pos.z - hz) * free); }
        // Die Kamera hängt fest an der Figur und schwenkt nur weich um sie herum. So bleibt sie bei jedem Tempo gleich nah
        pos.sub(me); look.sub(me); if (!camSet) { eyeO.copy(pos); aimO.copy(look); camSet = true; } else { eyeO.lerp(pos, 1 - Math.exp(-dt * (V.ego ? 14 : 3.2))); aimO.lerp(look, 1 - Math.exp(-dt * 5)); } eye.copy(me).add(eyeO); aim.copy(me).add(aimO);
        cam.position.copy(eye); cam.lookAt(aim); sink.value.copy(me); SK.dome.position.copy(eye);
        if (shadows) { sun.target.position.set(Math.round(me.x / 2) * 2, me.y, Math.round(me.z / 2) * 2); sun.position.copy(sun.target.position).addScaledVector(SUNDIR, 320); }
        if (t - lastPlan > 400) plan(t, lead.d);
        // Wie weit die anderen vor oder hinter einem sind
        if (frames === 0) for (const f of figs.values()) if (f.tag && f !== lead) { const gap = f.d - lead.d, m = Math.abs(gap), say = `${f.name} ${gap >= 0 ? '+' : '−'}${m < 1000 ? Math.round(m) + ' m' : (m / 1000).toFixed(1).replace('.', ',') + ' km'}`; if (say !== f.said) f.tag.textContent = f.said = say; }
      }
      const off = now.current.inset; cam.aspect = w / h; cam.fov = w < h ? 60 : 48; const up = now.current.lift ? h * .13 : 0; if (off || up) cam.setViewOffset(w, h, -off / 2, up, w, h); else cam.clearViewOffset();
      if (mir && frames % 10 === 0) { let best = 420; pool = null; for (const c of chunks.values()) if (c.pools) for (let i = 0; i < c.pools.length; i += 4) { const r = c.pools[i + 3], gap = Math.hypot(cam.position.x - c.pools[i], cam.position.z - c.pools[i + 1]) - Math.abs(r) - (r < 0 ? 300 : 0); if (gap < best) { best = gap; pool = c.pools[i + 2]; } } }
      // Gras rund um den Punkt, auf den man schaut: etwas vor der Kamera, bei der Figur
      if (lead) { const me = lead.fig.root.position; meadow.set(me.x + (cam.position.x - me.x) * .3, me.y, me.z + (cam.position.z - me.z) * .3); field.update(meadow, cam, gl.domElement.height); G.U.uSoilG.value.copy(field.shade); }
      for (const wt of waters.values()) wt.update(CLOCK.value, cam);
      if (mir && mirOk && pool !== null && !wet) { wet = true; let jobs: Promise<unknown>[] = []; P.withFog(() => { jobs = [build(far, far), build(near, near)]; }); Promise.all(jobs).then(() => { wetReady = true; }, () => { wetReady = true; }); }
      if (mir && mirOk && pool !== null && wetReady) { const y = pool; field.group.visible = false; P.withFog(() => mir.render(cam, y, STAGES)); field.group.visible = true; } else mir?.off();
      const count = t - statAt > 1000; if (count) { statAt = t; snap = true; gl.shadowMap.autoUpdate = false; }
      P.render(dt);
      if (count) { gl.shadowMap.autoUpdate = true; el.dataset.tris = String(mainTris); el.dataset.calls = String(mainCalls); el.dataset.blades = String(field.blades()); }
      for (const f of figs.values()) if (f.tag) { v3.copy(f.fig.root.position); v3.y += f.fig.top + .25; const far2 = v3.distanceTo(eye); v3.project(cam); const on = v3.z < 1 && far2 < 450 && Math.abs(v3.x) < 1.1 && Math.abs(v3.y) < 1.1; f.tag.style.display = on ? '' : 'none'; if (on) f.tag.style.transform = `translate(${((v3.x + 1) / 2 * w).toFixed(1)}px,${((1 - v3.y) / 2 * h).toFixed(1)}px) translate(-50%,-100%)`; }
      if (frames % 10 === 0) for (const c of chunks.values()) if (c.lods) for (const l of c.lods) { const q = (cam.position.x - l.x) ** 2 + (cam.position.z - l.z) ** 2, on = l.near.length > 0 && q < (l.on ? l.r + 40 : l.r) ** 2; if (on !== l.on) { l.on = on; for (const m of l.near) m.visible = on; for (const m of l.far) m.visible = !on; } }
      busy += performance.now() - t0;
      if (++frames >= 30) { el.dataset.fps = (frames * 1000 / (t - since)).toFixed(0); el.dataset.ms = ((t - since) / frames).toFixed(1); el.dataset.busy = (busy / frames).toFixed(1); busy = 0; { const ask = el.dataset.stufe; if (ask) { delete el.dataset.stufe; if (+ask !== T && +ask >= 0 && +ask <= 3) tune(+ask as Tier); } } /* Prüfhilfe: Stufe im Betrieb wechseln */ { const o = el.dataset.ohne ?? ''; if (o || hid) { hid = o; for (const v of verges) v.visible = !o.includes('rand'); for (const v of bands) v.visible = !o.includes('band'); for (const c of chunks.values()) { for (const m of c.roads ?? []) m.visible = !o.includes('netz'); } for (const c of sharps.values()) for (const m of c.sharp ?? []) m.visible = !o.includes('scharf'); } } /* Prüfhilfe: Randstreifen (rand), Fahrbahn der Strecke (band), Straßennetz (netz) oder scharfe Luftbilder (scharf) ausblenden, etwa data-ohne="netz,rand" */ { const ask = el.dataset.winter; if (ask) { delete el.dataset.winter; void G.set({ snowLine: snowLine(frame.lat0, frame.lon0, Math.max(0, Math.min(1, +ask))) }); field.refresh(); } } /* Prüfhilfe: Jahreszeit von 0 Hochsommer bis 1 tiefer Winter */
        // In der Stadt sind graue Flächen Asphalt, auf dem Land Schotter: der Boden folgt dem, wie dicht es an der Strecke gerade bebaut ist
        if (lead) { const A = G.U.uSoilA.value; A.z += (Math.min(1, B.city[Math.max(0, Math.min(path.n - 1, Math.round(lead.d / path.step)))] * 1.5) - A.z) * .2; } { let n = 0, open = loading; for (const c of chunks.values()) { if (c.state === 'ok') n++; if (c.late || c.left) open = true; } el.dataset.tiles = String(open ? 0 : n); } el.dataset.d = lead ? lead.d.toFixed(0) : ''; frames = 0; since = t; }
    };
    raf = requestAnimationFrame(tick);
    stop = () => {
      cancelAnimationFrame(raf); ro.disconnect(); worker.terminate(); cv.removeEventListener('pointerdown', down); cv.removeEventListener('pointermove', move); cv.removeEventListener('pointerup', up); cv.removeEventListener('pointercancel', up); cv.removeEventListener('wheel', wheel);
      for (const k of [...chunks.keys()]) drop(k); for (const o of built.values()) o.free(); for (const id of [...figs.keys()]) gone(id); flock?.dispose(); for (const g of grids.values()) void g; trash.forEach(x => x.dispose()); field.dispose(); P.dispose(); SK.dispose(); G.free(); L.free(); gl.dispose(); gl.forceContextLoss(); cv.remove();
    };
    }).catch(e => { console.error(e); if (!dead) setState('net'); });
    return () => { dead = true; stop(); };
  }, [track, sport, grade]);

  const pick = (i: number) => { setView(i); save('kamera2', i); };
  return <div className="map world" data-ready={state === 'ok' || undefined}>
    {state === 'fail' ? <p className="empty">Die 3D-Welt braucht WebGL. Schalte im Browser die Hardwarebeschleunigung ein.</p> : state === 'net' ? <p className="empty">Die 3D-Welt konnte nicht geladen werden. Prüfe deine Verbindung und lade die Seite neu.</p> : <div ref={box} className="mapbox" />}
    <div ref={names} className="wnames" aria-hidden="true" />
    {state !== 'fail' && state !== 'net' && <label className="wcam">Kamera<select value={view} onChange={e => pick(+e.target.value)}>{VIEWS.map((v, i) => <option key={v.name} value={i}>{v.name}</option>)}</select></label>}
    {state !== 'fail' && state !== 'net' && <label className="wcam wgfx">Grafik<select value={grade} onChange={e => { const c: TierChoice = e.target.value === 'auto' ? 'auto' : +e.target.value as Tier; setTierChoice(c); setGrade(c); }}><option value="auto">Automatisch{grade === 'auto' && auto !== null ? ` (${TIERS[auto]})` : ''}</option>{TIERS.map((n, i) => <option key={n} value={i}>{n}</option>)}</select></label>}
    {state === 'load' && <p className="wload" role="status">Die Welt wird gebaut.</p>}
    {eased && <p className="mapnote" role="status">Die Welt ist gröber gezeichnet, damit sie auf diesem Gerät flüssig läuft.</p>}
    <details className="wcredit"><summary aria-label="Quellen der 3D-Welt">i</summary><p>Karte: © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap</a>, <a href="https://openfreemap.org" target="_blank" rel="noreferrer">OpenFreeMap</a> © OpenMapTiles. Farben: <a href="https://s2maps.eu" target="_blank" rel="noreferrer">Sentinel-2 cloudless</a> von EOX (Copernicus-Daten 2016 und 2017).{sources.length > 0 && <> Luftbilder an der Strecke: {sources.join(', ')}.</>} Gelände: Mapzen, SRTM, EU-DEM. Himmel und Oberflächen: <a href="https://polyhaven.com" target="_blank" rel="noreferrer">Poly Haven</a> und <a href="https://ambientcg.com" target="_blank" rel="noreferrer">ambientCG</a> (beide CC0). Pflanzen: <a href="https://quaternius.com" target="_blank" rel="noreferrer">Quaternius</a> (CC0). Figur und Bewegungen: Microsoft Rocketbox, Copyright (c) 2020 Microsoft, <a href={import.meta.env.BASE_URL + 'models/rocketbox-LICENSE.txt'} target="_blank" rel="noreferrer">MIT-Lizenz</a>.</p></details>
  </div>;
}
