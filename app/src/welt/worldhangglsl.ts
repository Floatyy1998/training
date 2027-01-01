// 3D-Welt, Berghänge im Bild: Das Luftbild sagt nur noch, wo Wiese, Stein und Schnee liegen. Was man sieht, sind Fotos von Fels, Geröll und Almwiese in echter Größe (public/world/hang/quellen.json),
// gemischt nach Neigung, Höhe über der Baumgrenze und Grün im Luftbild. Reiner Shadertext ohne three, damit ihn auch Tests lesen können.
// Warum nichts mehr zieht: Steile Wände werden von der Seite belegt, und mit der Entfernung wechselt das Foto in vier Größen (46, 180, 700 m), dazu nah ein feines. So trifft immer etwa ein Punkt des Fotos auf einen Bildpunkt.
// Warum der Fels nicht mehr in Zacken ausläuft: Die Fotos tragen eine Maske, in der der Stein gleich verteilt ist (Anteil der Punkte über 1 - F ist F). Neigung und Höhe geben nur den Anteil F vor, den Umriss macht das Foto.

/** Schichten im Stapel uHang: Rot und Grün Relief, Blau Maske, Alpha Wurzel der Helligkeit durch 3 */
export const HANG_SCHICHT = ['fels', 'platten', 'felswiese', 'blockschutt', 'matte', 'geroell'] as const;

export const HANG_GLSL = /* glsl */`
uniform highp sampler2DArray uHang; uniform vec3 uHangS; uniform vec4 uBerg; uniform vec3 uBergF;
// Wie sehr hier Gebirge ist: alles Steile und alles über der Baumgrenze. Im flachen Tal bleibt der übliche Boden
float hangStark(vec3 wp, float up) { return max(smoothstep(0.035, 0.085, 1.0 - up), smoothstep(-260.0, -60.0, wp.y - uBerg.x)) * uBerg.y; }
// Ein Blick in den Stapel, gedreht um w (Kosinus, Sinus) und gekachelt auf 1/s Meter. Relief zurück in die Ebene q
vec4 hangFoto(float L, vec2 q, vec2 gx, vec2 gy, float s, vec2 w) {
  mat2 M = mat2(w.x, -w.y, w.y, w.x) * s; vec4 t = textureGrad(uHang, vec3(M * q + w.yx * 0.37, L), M * gx, M * gy); vec2 e = t.xy * 2.0 - 1.0; return vec4(e.x * vec2(w.x, w.y) - e.y * vec2(-w.y, w.x), t.z, t.w * t.w * 3.0); }
void hangBoden(vec3 c, vec3 wp, vec3 wn, float dist, vec3 dx, vec3 dy, out vec3 farbe, out vec3 normale, out float rau, out float schnee) {
  float s = 1.0 - wn.y, lum = dot(c, vec3(0.3, 0.59, 0.11)), hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b));
  float n1 = soilNoise(wp.xz * 0.011);
  // Ebene, auf der die Fotos liegen: von oben, ab 45 Grad von der Seite: Dort zieht es auf beiden Wegen gleich wenig, 1,4fach
  // Der Wechsel läuft unregelmäßig, sonst sähe man die Kanten der Dreiecke
  float zu = soilNoise(vec2(wp.x + wp.z, wp.y * 1.3 + wp.x) * 0.31) - 0.5; bool wand = wn.y + (n1 - 0.5) * 0.06 + zu * 0.12 < 0.7, ost = abs(wn.x) * (1.0 + zu * 0.7) > abs(wn.z); vec2 q = wp.xz, gx = dx.xz, gy = dy.xz;
  if (wand) { if (ost) { q = vec2(wp.z, -wp.y); gx = vec2(dx.z, -dx.y); gy = vec2(dy.z, -dy.y); } else { q = vec2(wp.x, -wp.y); gx = vec2(dx.x, -dx.y); gy = vec2(dy.x, -dy.y); } }
  // Flecken von 14 und 3 m, in derselben Ebene wie die Fotos: Höhe und Lage zu addieren zieht sie an Hängen einer Richtung zu Strichen
  float n2 = soilNoise(q * 0.071), n3 = soilNoise(q.yx * 0.31 + 19.7), n = (n2 - 0.5) * 0.65 + (n3 - 0.5) * 0.35;
  // Was das Luftbild sagt: grün, hell, weiß
  float gruen = smoothstep(0.93, 1.16, c.g / max(c.r, 0.001)) * smoothstep(1.0, 1.35, c.g / max(c.b, 0.001)), weiss = smoothstep(0.42, 0.62, lum) * (1.0 - smoothstep(0.12, 0.32, (hi - lo) / max(hi, 0.001)));
  float alp = clamp((wp.y - uBerg.x) / 600.0 + (n1 - 0.5) * 0.5, -0.6, 1.2), hoch = smoothstep(-0.35, 0.5, alp);
  // Rinnen laufen den Hang hinunter. In ihnen liegt Geröll, zwischen ihnen steht der Fels vor
  vec2 wq = wn.xz * wn.xz; wq /= wq.x + wq.y + 0.0001; float quer = mix(wp.x, wp.z, wq.x), rinne = soilNoise(vec2(quer * 0.031 + (n2 - 0.5) * 0.9, wp.y * 0.016 + n1 * 2.0));
  // Anteil Fels: ab etwa 32 Grad erste Rippen, ab 50 fast nur noch. Oben mehr, im Grünen weniger. Nie ganz ohne Steine
  float F = smoothstep(0.13, 0.44, s + n * 0.2 + (rinne - 0.5) * 0.12 + 0.05 * hoch) + hoch * (1.0 - gruen) * 0.3 - gruen * 0.14; F = clamp(max(F, 0.02 + 0.13 * hoch + 0.1 * smoothstep(0.05, 0.16, s)), 0.0, 1.0);
  // Geröll: Halden zwischen 25 und 42 Grad, kahle Böden, Rinnen
  float G = smoothstep(0.05, 0.13, s) * (1.0 - smoothstep(0.24, 0.36, s)) * (0.25 + 0.75 * hoch) * (1.0 - 0.6 * gruen) + (rinne - 0.5) * 0.9 + n * 0.8 - 0.1; G = max(G, hoch * (1.0 - gruen) * 0.75 + n * 0.9 - 0.08); G = max(G, uBerg.w * smoothstep(-0.4, 0.1, alp + n)); bool halde = G > 0.5;
  // Größe des Fotos nach Entfernung. ok: 0 bei 46 m Kachel, 1 bei 180, 2 bei 700
  float o = clamp(log2(max(dist, 1.0) / 105.0) * 0.5 + (n2 - 0.5) * 0.25, 0.0, 2.0), i0 = floor(o), t = smoothstep(0.3, 0.7, o - i0); if (t > 0.999) { i0 += 1.0; t = 0.0; }
  bool felsig = F > 0.8 + n * 0.3; float LA = halde ? 5.0 : felsig ? 0.0 : i0 == 1.0 ? 2.0 : 1.0, LB = halde ? 5.0 : felsig ? 0.0 : i0 == 0.0 ? 2.0 : 1.0, m = halde ? 0.11 : felsig ? 0.038 : 0.0217, sA = m * (i0 == 0.0 ? 1.0 : i0 == 1.0 ? 0.256 : 0.066);
  // Die Kachel verschiebt sich nach grobem Rauschen, sonst sähe man sie sich wiederholen
  vec2 v = q + (vec2(n1, soilNoise(wp.zx * 0.013 + 7.0)) - 0.5) * 16.0;
  vec4 a = hangFoto(LA, v, gx, gy, sA, i0 == 1.0 ? vec2(0.819, 0.574) : vec2(0.966, -0.259)); if (t > 0.001) a = mix(a, hangFoto(LB, v, gx, gy, sA * 0.256, i0 == 0.0 ? vec2(0.819, 0.574) : vec2(0.966, -0.259)), t);
  // Stein oder Gras. Der Rand ist so scharf, wie ein Bildpunkt es erlaubt
  float stein = halde ? 1.0 - (1.0 - smoothstep(0.5, 0.75, G)) * smoothstep(0.55, 0.45, a.z) * (0.3 + 0.7 * gruen) : smoothstep(1.0 - F - 0.05, 1.0 - F + 0.05, a.z);
  // Nah dazu das feine Foto: Fels, Blockschutt oder Matte
  float nah = 1.0 - smoothstep(18.0, 75.0, dist); vec4 d = vec4(0.0, 0.0, 0.5, 1.0); bool st = stein > 0.5;
#ifndef SOIL_PLAIN
  // Gras hat aus der Nähe Halme (das Wiesenfoto des Bodens, 1,7 m) und Büschel, so fein ein Bildpunkt sie noch auflöst
  if (!st && dist < 480.0) { if (nah > 0.01) d.w = dot(soilRatio(textureGrad(uSoilC, vec3(q * 0.588, 0.0), gx * 0.588, gy * 0.588).rgb, uSoilAvg[0]), vec3(0.3, 0.59, 0.11)); float px = sqrt(length(gx) * length(gy)) * 1.25; d.w = mix(1.0, d.w, nah) * (1.0 + (soilNoise(q * 2.9) - 0.5) * 0.55 * (1.0 - smoothstep(0.1, 0.4, px * 2.9)) + (soilNoise(q.yx * 0.83 + 31.0) - 0.5) * 0.7 * (1.0 - smoothstep(0.1, 0.4, px * 0.83)) + (soilNoise(q * 0.21 + 5.0) - 0.5) * 0.45 * smoothstep(40.0, 110.0, dist) * (1.0 - smoothstep(300.0, 480.0, dist))); } else
#endif
  if (nah > 0.01) { d = hangFoto(st ? halde ? 3.0 : 0.0 : 4.0, v, gx, gy, st ? halde ? 0.42 : 0.17 : 0.21, vec2(0.574, 0.819)); d.w = mix(1.0, d.w, nah * 0.85); }
  // Farben. Stein: das Gestein der Gegend, in Bahnen heller und dunkler, hier und da rostig oder voller Flechten
  vec3 fels = uBergF * (halde ? 1.12 : 0.92) * (0.74 + 0.3 * n1 + 0.34 * rinne) * clamp(0.6 + lum * 2.6, 0.78, 1.35); fels *= mix(vec3(1.0), vec3(1.16, 1.0, 0.8), smoothstep(0.55, 0.8, n2) * 0.7); fels *= mix(vec3(1.0), vec3(0.78, 0.82, 0.74), smoothstep(0.6, 0.85, n3 * 0.5 + n1 * 0.5));
  // Wiese: unten grün, nach oben oliv und strohig. Der Ton kommt zu einem Teil aus dem Luftbild, in Mulden wachsen Zwergsträucher
  vec3 wiese = mix(vec3(0.090, 0.124, 0.038), vec3(0.128, 0.126, 0.052), smoothstep(-0.5, 0.35, alp)); wiese = mix(wiese, vec3(0.150, 0.126, 0.064), smoothstep(0.5, 0.85, n2 * 0.55 + n1 * 0.45 + (1.0 - gruen) * 0.22) * (0.35 + 0.35 * hoch)); wiese *= clamp(0.72 + lum * 2.8, 0.75, 1.3) * (0.82 + 0.36 * n3);
  wiese = mix(wiese, c * (dot(wiese, vec3(0.3, 0.59, 0.11)) / max(lum, 0.004)), (0.62 - 0.3 * hoch) * gruen); float strauch = smoothstep(0.44, 0.3, a.z) * smoothstep(0.42, 0.62, n2 * 0.6 + rinne * 0.4) * (1.0 - smoothstep(0.35, 0.8, alp)); wiese *= mix(vec3(1.0), vec3(0.52, 0.56, 0.5), strauch * 0.55);
  farbe = mix(wiese, fels, stein);
  // In der Ferne zeigt das Luftbild die echten Bänder und Rinnen selbst, die Fotos geben nur noch das Korn
  farbe = mix(farbe, mix(c, uBergF * (0.5 + 2.2 * lum), 0.35 * stein), smoothstep(500.0, 2600.0, dist) * 0.72);
  farbe *= mix(1.0, a.w, st ? 0.9 : 0.8 - 0.45 * nah) * d.w;
  vec2 e = a.xy * (halde ? 0.7 : st ? 0.95 : 0.8 - 0.4 * nah) + d.xy * nah * 0.8;
  // Schnee: Reste in Mulden und Rinnen, eher auf der Nordseite, mit dem Rand, den das Foto vorgibt. Wo das Luftbild weiß ist, liegt er sicher
  float k = (wp.y - uBerg.z) / 700.0; schnee = smoothstep(-0.12, 0.25, k) * (smoothstep(0.35, 0.7, rinne) * 0.5 + n1 * 0.55 - wn.z * 0.35 * uSoilA.w + clamp(k, 0.0, 1.0) * 0.35) * smoothstep(0.42, 0.24, s); schnee = max(schnee, weiss * smoothstep(-500.0, 0.0, wp.y - uBerg.x));
  schnee = smoothstep(0.6, 0.68, schnee + (0.5 - a.z) * 0.3); farbe = mix(farbe, vec3(0.78, 0.82, 0.88) * (0.94 + 0.06 * a.w), schnee); e *= 1.0 - 0.85 * schnee;
  vec3 b = wand ? ost ? vec3(0.0, -e.y, e.x) : vec3(e.x, -e.y, 0.0) : vec3(e.x, 0.0, e.y); normale = normalize(wn + b); rau = mix(0.93, 0.6, schnee);
#ifdef SOIL_PLAIN
  // Ferne Kacheln rechnen kein Relief: Licht und Schatten der Fotos gleich in die Farbe
  float l0 = max(dot(wn, uHangS), 0.0), l1 = max(dot(normale, uHangS), 0.0); farbe *= clamp((0.42 + l1) / (0.42 + l0), 0.45, 1.7); normale = wn;
#endif
}
`;
