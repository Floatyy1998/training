// 3D-Welt, Boden im Gebirge: Baumgrenze, Farbe des Gesteins und Schneehöhe der Gegend. Das Bild der Hänge selbst (Fels, Geröll, Almwiese, Schneereste) steht in worldhangglsl.ts, die Fotos lädt worldhangfoto.ts.
import { Vector3, Vector4, type Texture } from 'three';
import { MIRROR } from './mirror.ts';
import { HANG_GLSL } from './worldhangglsl.ts';
import type { Art } from './worldfels.ts';

/** an: gilt für diese Welt. u: x Baumgrenze in Metern, y Stärke, z ab hier Schneeflecken, w kahler Karst: so viel Schutt liegt über der Baumgrenze auch auf flachem Boden. f: Farbe des Gesteins, linear */
export const BERGBODEN = { an: false, U: { uBerg: { value: new Vector4(2100, 1, 2500, 0) }, uBergF: { value: new Vector3(.2, .2, .19) }, /** Fotos der Hänge, lädt worldhangfoto.ts */ uHang: { value: null as Texture | null }, /** Richtung zur Sonne */ uHangS: MIRROR.sun } };

/** Baumgrenze in Metern nach Lage. Mitte der Alpen am höchsten, am Rand und am Meer tiefer. Der Gipfel des Ventoux ist durch Wind und alte Rodung ab etwa 1500 m kahl */
export function baumgrenze(lat: number, lon: number): number {
  if (lat > 44.1 && lat < 44.25 && lon > 5.1 && lon < 5.45) return 1450; if (lat < 44 && lon < -3) return 1450; /* Asturien */ if (lat < 43.5 && lon < 3.5) return 2100; /* Pyrenäen */
  if (lat < 43.5) return 1950; if (lat < 48) { /* Alpen: im Kern 2200 m, zum Rand 1750 m */ const mitte = Math.abs(lat - (lon < 7.5 ? 45.2 : 46.6)) / 1.3, w = Math.max(0, 1 - mitte * mitte); return 1750 + 450 * w; } if (lat < 52.5) return Math.max(1050, 1450 - (lat - 48) * 85); return Math.max(500, 1050 - (lat - 56) * 65);
}
/** Vor dem Bau der Materialien rufen. lage null: kein Gebirge, der Boden bleibt, wie er ist */
export function setzeBergboden(lage: { lat: number; lon: number } | null, art?: Art): void {
  BERGBODEN.an = !!lage; if (!lage) return; const b = baumgrenze(lage.lat, lage.lon); const karst = lage.lat > 44.1 && lage.lat < 44.25 && lage.lon > 5.1 && lage.lon < 5.45; /* Ventoux: weißes Kalkgeröll bis an die Straße, kein Schnee im Sommer */ BERGBODEN.U.uBerg.value.set(b, 1, karst ? 9000 : b + 330, karst ? .92 : 0);
  if (art) { const s = [0, 0, 0]; let g = 0; for (const [h, w] of art.farben) { [1, 3, 5].forEach((o, i) => { const v = parseInt(h.slice(o, o + 2), 16) / 255; s[i] += w * (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); }); g += w; } BERGBODEN.U.uBergF.value.set(s[0] / g, s[1] / g, s[2] / g); }
  if (karst) BERGBODEN.U.uBergF.value.set(.33, .32, .295);
}

/** Vor soil() */
export const BERG_GLSL = /* glsl */`
// Steile Flächen von der Seite belegen statt von oben: sonst zieht sich jedes Foto dort in die Länge. Ein Zugriff wie sonst auch, nur auf eine andere Ebene
// Der Übergang ist gewürfelt, in Würfeln von 0,6 m. Die Höhe darf dabei nicht zu x und z addiert werden: Auf Hängen um 45 Grad hob sie sich weg, und die Würfel wurden zu Streifen über den ganzen Hang
bool bergWand(vec3 wp, vec3 wn) { return wn.y + (soilHash(ivec2(floor(wp.xz * 1.7)) + ivec2(37, 17) * int(floor(wp.y * 1.7))) - 0.5) * 0.1 < 0.74; }
vec2 bergAuf(vec3 v, vec3 wn, bool wand) { return !wand ? v.xz : abs(wn.x) > abs(wn.z) ? v.zy : v.xy; }
#ifdef BERG
${HANG_GLSL}
#endif
`;
