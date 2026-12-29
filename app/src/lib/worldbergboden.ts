// 3D-Welt, Boden im Gebirge: Wo es steil ist, steht Fels an, darunter und über der Baumgrenze liegt Schutt, Gras wächst nur, wo es flacher ist, und wird nach oben olivfarben. Ganz oben bleiben Schneeflecken in Mulden.
// Reine Rechnung im Boden-Shader (worldground.ts), keine eigenen Bilder: auf der Stufe 0 zwei, sonst drei Rauschwerte je Bildpunkt.
import { Vector3, Vector4 } from 'three';
import type { Art } from './worldfels.ts';

/** an: gilt für diese Welt. u: x Baumgrenze in Metern, y Stärke, z ab hier Schneeflecken, w kahler Karst: so viel Schutt liegt über der Baumgrenze auch auf flachem Boden. f: Farbe des Gesteins, linear */
export const BERGBODEN = { an: false, U: { uBerg: { value: new Vector4(2100, 1, 2500, 0) }, uBergF: { value: new Vector3(.2, .2, .19) } } };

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
bool bergWand(vec3 wp, vec3 wn) { return wn.y + (soilHash(ivec2(floor(wp.xz * 1.7 + wp.y * 1.3))) - 0.5) * 0.1 < 0.74; }
vec2 bergAuf(vec3 v, vec3 wn, bool wand) { return !wand ? v.xz : abs(wn.x) > abs(wn.z) ? v.zy : v.xy; }
#ifdef BERG
uniform vec4 uBerg; uniform vec3 uBergF;
void bergGrund(inout vec3 c, vec3 wp, vec3 wn, float up, float nz, float dist, inout float lum, inout float steep, inout float green, inout float white, inout float rest, inout float wG, inout float schnee) {
  // Die Höhe darf hier nicht einfach dazugezählt werden: Auf Hängen einer Richtung hebt sie sonst den Weg auf und zieht die Flecken zu langen Streifen
  float n1 = soilNoise(wp.xz * 0.011), n2 = soilNoise(wp.xz * 0.083);
#if defined(SOIL_LEVEL) && SOIL_LEVEL == 0 && !defined(SOIL_PLAIN)
  float n3 = n2;
#else
  float n3 = soilNoise(bergAuf(wp, wn, bergWand(wp, wn)) * 0.57);
#endif
  float alp = smoothstep(-0.45, 1.05, (wp.y - uBerg.x) / 600.0 + (n1 - 0.5) * 0.9), s = 1.0 - up, r = (n2 - 0.5) * 0.17 + (n3 - 0.5) * 0.1;
  // Fels: unten erst ab etwa 45 Grad, über der Baumgrenze ab 36. Schutt: über der Baumgrenze auf allem, was nicht flach ist, und in Flecken überall, je höher desto mehr
  float g0 = mix(0.33, 0.2, alp), fels = smoothstep(g0 - 0.045, g0 + 0.05, s + r), ger = alp * smoothstep(0.03, 0.15, s + r * 0.8 + (alp - 0.55) * 0.16); ger = max(ger, uBerg.w * smoothstep(-0.12, 0.2, alp + (n2 - 0.5) * 0.5)); ger = max(ger, smoothstep(0.55, 0.62, n2 * 0.5 + n3 * 0.5) * smoothstep(0.35, 0.95, alp) * 0.8);
  /* Unter der Baumgrenze liegt Schutt nur am Fuß der Felsen */ ger = max(ger, smoothstep(g0 - 0.13, g0 - 0.05, s + r) * 0.45) * (1.0 - fels);
  vec3 stein = uBergF * (0.62 + 0.5 * n3 + 0.3 * n2) * clamp(0.55 + lum * 3.2, 0.75, 1.5);
  // Almwiese: nach oben olivfarben und strohig, überall in großen Flecken heller und dunkler statt ein einziges Grün
  c = mix(c, vec3(1.12, 1.0, 0.42) * lum, green * (0.22 + 0.55 * alp)); c *= 1.0 + green * ((n1 - 0.5) * 0.34 + (n2 - 0.5) * 0.36);
  c = mix(c, stein, max(ger, fels) * uBerg.y);
  // Steiler Hang fast von der Kante gesehen: Flecken ziehen sich dort zu langen Strichen. Je flacher der Blick, desto ruhiger die Farbe
  float blick = abs(dot(wn, normalize(cameraPosition - wp))), ruhe = smoothstep(0.1, 0.24, s) * (1.0 - smoothstep(0.12, 0.62, blick)) * 0.8; c = mix(c, mix(mix(vec3(0.098, 0.102, 0.045), vec3(0.115, 0.105, 0.052), alp), uBergF * 0.78, clamp(max(alp * 0.75, smoothstep(g0 - 0.1, g0 + 0.05, s)), 0.0, 1.0)), ruhe); steep = max(steep * smoothstep(0.12, 0.3, s), fels); ger *= uBerg.y;
  lum = dot(c, vec3(0.3, 0.59, 0.11)); green *= 1.0 - max(ger, fels); white *= 1.0 - max(ger, fels); rest = 1.0 - steep; wG = green * rest;
  // Letzter Schnee in Mulden und an Nordhängen
  schnee = smoothstep(0.66, 0.7, n1 * 0.62 + n2 * 0.3 + n3 * 0.08 + clamp((wp.y - uBerg.z) / 1400.0, 0.0, 0.3) - nz * 0.07 * uSoilA.w) * smoothstep(uBerg.z - 80.0, uBerg.z + 180.0, wp.y) * smoothstep(0.7, 0.82, up);
}
#endif
`;
