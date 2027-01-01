// Kern: Was sieht die Kamera, und welcher Schatten fällt noch in ihr Bild? Nur im Grundriss gerechnet, mit Rand, damit nichts am Bildrand aufblitzt.
// Bautypen (worldmark.ts) sind ein Netz mit vielen Plätzen, three siebt sie nicht aus; nahe Häuser (worldkit3.ts) warfen Schatten, auch wenn er hinter der Kamera landet.
/** Rand in Grad auf jeder Seite; solange sich die Kamera weniger als DREH dreht, gilt eine Auswahl weiter */
const RAND = 10; export const DREH = 4;
let cx = 0, cz = 0, blick = 0, halb = Math.PI, sx = 0, sz = 0, alles = true;
/** Jedes Bild vor dem Zeichnen. dx, dy, dz: Blickrichtung; halbH: halber Bildwinkel waagerecht (Bogenmaß); sonne: Richtung zum Licht */
export function setzeBlick(x: number, z: number, dx: number, dy: number, dz: number, halbH: number, sonne: { x: number; y: number; z: number }) {
  cx = x; cz = z; blick = Math.atan2(dx, dz); /* Steil nach unten oder oben reicht der Grundriss nicht: dann gilt alles als sichtbar */ alles = Math.abs(dy) > .5; halb = Math.min(Math.PI, halbH / Math.max(.6, Math.sqrt(1 - Math.min(.99, dy * dy))) + RAND * Math.PI / 180);
  const y = Math.max(.12, sonne.y); sx = -sonne.x / y; sz = -sonne.z / y;
}
/** Blickrichtung im Grundriss, Bogenmaß */
export const blickWinkel = () => blick;
/** Liegt ein Kreis vom Radius r ganz oder teilweise im Bild? */
export function imBild(x: number, z: number, r: number): boolean {
  if (alles) return true; const dx = x - cx, dz = z - cz, d = Math.hypot(dx, dz); if (d < r + 12) return true;
  const w = Math.atan2(dx, dz) - blick; return Math.abs(Math.atan2(Math.sin(w), Math.cos(w))) < halb + Math.asin(Math.min(1, r / d));
}
/** Ist der Bau selbst oder der Schatten, den er wirft, im Bild? h: Höhe über dem tiefsten Boden, auf den er fallen kann */
export function schattenImBild(x: number, z: number, r: number, h: number): boolean {
  const lang = Math.hypot(sx, sz) * h, n = Math.max(1, Math.ceil(lang / Math.max(4, r))); for (let i = 0; i <= n; i++) { const t = h * i / n; if (imBild(x + sx * t, z + sz * t, r + 2)) return true; } return false;
}
