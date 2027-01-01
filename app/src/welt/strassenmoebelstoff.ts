// Der Farbteil im Material der Straßenmöbel, getrennt vom Zeichnen, damit tests/welt/leben.test.ts ihn auch ohne ein einziges Möbel prüfen kann
/** Feste Farbe plus Helligkeit mal eigene Farbe, siehe moebel.py. Ohne Farbtabelle (kein Möbel am Ort) gibt es vColor nicht: dann wird nichts gezeichnet */
export const FARBTEIL = `float mLack = 0.;
#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
if (vColor.a < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard; mLack = min(1., (1. - diffuseColor.a) / .66); diffuseColor = vec4(diffuseColor.rgb + (1. - diffuseColor.a) / .75 * vColor.rgb, 1.);
#else
discard;
#endif`;
/** Was sich in Scheiben und Lack spiegelt: unten die Straße, darüber eine Häuserzeile mit unruhiger Dachkante, oben der Himmel. Die Umgebung der Welt kennt nur Himmel und Boden, damit sahen Autos aus wie aus Ton.
 *  Glas ist im Bild sehr glatt und ohne eigene Farbe, Lack hat die eigene Farbe und etwas Metall */
export const SPIEGELTEIL = `#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
{ float glas = smoothstep(.2, .1, roughnessFactor) * (1. - mLack), lack = mLack * smoothstep(.62, .3, roughnessFactor) * step(.05, metalnessFactor);
if (glas + lack > .02) { vec3 zu = transformDirectionByInverseViewMatrix(reflect(-geometryViewDir, geometryNormal), viewMatrix), licht = getIBLIrradiance(geometryNormal) * RECIPROCAL_PI;
float az = atan(zu.z, zu.x) * 5.5 + dot(cameraPosition.xz, vec2(.021, .017)), nr = floor(az), stueck = smoothstep(.44, .56, az - nr); vec2 zwei = fract(sin(vec2(nr, nr + 1.) * 12.9898) * 43758.5453); float wer = mix(zwei.x, zwei.y, stueck);
vec3 bild = mix(licht * (.22 + .34 * fract(wer * 7.)) * vec3(1., .94, .86), getIBLRadiance(geometryViewDir, geometryNormal, .08), smoothstep(-.045, .045, zu.y - .16 - .34 * wer)); bild = mix(bild, licht * .3, smoothstep(.015, -.035, zu.y));
float rand = pow(1. - saturate(dot(geometryNormal, geometryViewDir)), 5.); radiance = mix(radiance, bild, glas); material.specularColor += .13 * glas; reflectedLight.indirectSpecular += bild * lack * (.08 + .85 * rand); } }
#endif`;
/** Eine Normale ohne Länge gibt beim Normieren keine Zahl, sondern einen schwarzen Punkt, den das Leuchten zu einem weißen Hof verschmiert. Sie kommt vor, wo sich Vorder- und Rückseite dünner Teile eine Ecke teilen. Dann gilt die Fläche selbst.
 *  dreh: Blätter und Stoffbahnen haben eine Normale für beide Seiten. Umgedreht wird sie nur, wenn sie wirklich vom Betrachter weg zeigt */
const normalteil = (dreh: boolean) => `vec3 mNormal = vNormal; if (!(dot(mNormal, mNormal) > .05)) { mNormal = cross(dFdx(vViewPosition), dFdy(vViewPosition)); if (!(dot(mNormal, mNormal) > 1e-24)) mNormal = vViewPosition; mNormal = normalize(mNormal); }
${dreh ? 'if (dot(mNormal, normalize(vViewPosition)) < -.15) mNormal = -mNormal; if (!gl_FrontFacing) mNormal = -mNormal;\n' : ''}#define vNormal mNormal
#include <normal_fragment_begin>
#undef vNormal`;
export const NORMALTEIL = normalteil(false);
/** Waren, Pflanzen und Cafétische (ware.webp): Die Deckung schneidet Blätter aus, der Blauwert im Schattenbild sagt, wie stark das Stück seine eigene Farbe annimmt */
export const WARENTEIL = `#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
if (vColor.a < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard;
{ /* in kleinen Fassungen des Bildes verschwimmt die Deckung: dann reicht weniger */ float klein = max(0., log2(max(length(dFdx(vMapUv)), length(dFdy(vMapUv))) * 2048.)); if (diffuseColor.a * (1. + .22 * klein) < .42) discard; }
diffuseColor = vec4(diffuseColor.rgb * mix(vec3(1.), min(vec3(1.1), vColor.rgb * 1.12), texture2D(aoMap, vAoMapUv).b), 1.);
#else
discard;
#endif`;
/** Räder drehen sich: aRad ist Höhe und Länge der Achse in Millimetern (0, 0: kein Rad), gerechnet wird in der Grafikkarte. Der Winkel steckt mit der Deckkraft in der vierten Farbzahl des Wagens, siehe radfarbe() */
export const raddreh = (vertex: string): string => vertex.replace('#include <common>', '#include <common>\nattribute vec2 aRad;')
  .replace('#include <color_vertex>', `#include <color_vertex>
float radC = 1., radS = 0.;
#ifdef USE_BATCHING_COLOR
if (vColor.a > 1.5) { float q = vColor.a - 2., f = floor(q / 8.); if (aRad.x > 0.) { radC = cos(q - f * 8.); radS = sin(q - f * 8.); } vColor.a = f / 63.; }
#endif`)
  .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal.yz = mat2(radC, radS, -radS, radC) * objectNormal.yz;')
  .replace('#include <begin_vertex>', '#include <begin_vertex>\n{ vec2 achse = aRad * .001; transformed.yz = achse + mat2(radC, radS, -radS, radC) * (transformed.yz - achse); }');
/** Deckkraft 0 bis 1 und Radwinkel 0 bis 2π in einer Zahl. Werte bis 1 sind nur Deckkraft */
export const radfarbe = (fade: number, winkel: number): number => 2 + 8 * Math.round(Math.max(0, Math.min(1, fade)) * 63) + winkel;
export const warenfarben = (fragment: string): string => fragment.replace('#include <color_fragment>', WARENTEIL).replace('#include <normal_fragment_begin>', normalteil(true));
export const moebelfarben = (fragment: string): string => fragment.replace('#include <normal_fragment_begin>', NORMALTEIL).replace('#include <color_fragment>', FARBTEIL).replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n' + SPIEGELTEIL);
/** Beim Vereinfachen heben sich an dünnen Teilen (Speichen, Schirmkanten, Griffe) die Normalen beider Seiten auf und werden null. Solche Ecken bekommen die Richtung ihrer Flächen. Gibt zurück, wie viele es waren */
export function heileNormalen(pos: Float32Array, nor: Int8Array, idx: Uint16Array): number {
  const n = new Map<number, [number, number, number]>(); for (let i = 0; i < nor.length; i += 3) if (nor[i] ** 2 + nor[i + 1] ** 2 + nor[i + 2] ** 2 < 1600) n.set(i / 3, [0, 0, 0]); if (!n.size) return 0;
  for (let t = 0; t + 2 < idx.length; t += 3) { const e = [idx[t], idx[t + 1], idx[t + 2]]; if (!e.some(k => n.has(k))) continue; const [a, b, c] = e.map(k => k * 3), u = [0, 1, 2].map(k => pos[b + k] - pos[a + k]), v = [0, 1, 2].map(k => pos[c + k] - pos[a + k]), q = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(q[0], q[1], q[2]); if (l < 1e-12) continue; for (const k of e) { const s = n.get(k); /* die größte Fläche entscheidet, zusammengezählt höben sie sich wieder auf */ if (s && l > Math.hypot(s[0], s[1], s[2])) for (let i = 0; i < 3; i++) s[i] = q[i]; } }
  for (const [k, s] of n) { const l = Math.hypot(s[0], s[1], s[2]); for (let i = 0; i < 3; i++) nor[k * 3 + i] = l ? Math.round(s[i] / l * 127) : i === 1 ? 127 : 0; } return n.size;
}
