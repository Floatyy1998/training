// 3D-Welt, Berghänge: lädt die Fotos von Fels, Geröll und Almwiese als einen Stapel. Ein Stapel belegt einen der 16 Bildplätze, den im Gebirge der Fels aus worldfels3.ts am Gelände freimacht.
// Quellen: Poly Haven, alle CC0 (public/world/hang/quellen.json). Der Shader dazu steht in worldhangglsl.ts
import { DataArrayTexture, LinearFilter, LinearMipmapLinearFilter, RepeatWrapping, RGBAFormat, type Texture, type WebGLRenderer } from 'three';
import { stapelbild } from './bildlader';
import { rohbild } from './ersatzbild.ts';
import { weltdatei } from './weltquelle.ts';
import { zahlenFrei } from './worldfrei';
import { BERGBODEN } from './worldbergboden.ts';
import { HANG_SCHICHT } from './worldhangglsl.ts';
import type { Tier } from './worldtier';

const E = HANG_SCHICHT.length, art = (t: Texture, ani: number) => { t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.anisotropy = ani; return t; };
/** Nach setzeBergboden rufen, bevor Bodenmaterialien entstehen. Bis die Fotos da sind, liegt ein graues Feld bereit; der Shader ändert sich dabei nicht. Ohne Gebirge lädt nichts */
export function ladeHang(gl: WebGLRenderer, tier: Tier, base = weltdatei('world/hang/')): { fertig: Promise<void>; free: () => void } {
  if (!BERGBODEN.an) return { fertig: Promise.resolve(), free: () => { /* nichts geladen */ } };
  const U = BERGBODEN.U.uHang, leer = new DataArrayTexture(new Uint8Array(Array.from({ length: E }, () => [128, 128, 128, 147]).flat()), 1, 1, E); leer.format = RGBAFormat; leer.needsUpdate = true; U.value = leer; let tot = false, neu: Texture | null = null;
  const S = tier > 2 ? 1024 : 512, k = tier > 2 ? '' : '_k', ani = Math.min([2, 4, 8, 8][tier], gl.capabilities.getMaxAnisotropy());
  const lade = async () => {
    const [n, c] = await Promise.all(['hang_n', 'hang_c'].map(async f => { const b = await rohbild(base + f + k + '.webp', { colorSpaceConversion: 'none' }), g = new OffscreenCanvas(S, S * E).getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0, S, S * E); b.close(); return g.getImageData(0, 0, S, S * E).data; }));
    const px = new Uint8Array(n.buffer); for (let i = 3; i < px.length; i += 4) px[i] = c[i - 2]; if (tot) return;
    const fest = await stapelbild(px, S, E); if (tot) { fest?.dispose(); return; }
    if (fest) neu = art(fest, ani); else { const t = new DataArrayTexture(px, S, S, E); t.format = RGBAFormat; t.generateMipmaps = true; art(t, ani); t.needsUpdate = true; neu = zahlenFrei(t); }
    U.value = neu; leer.dispose(); };
  return { fertig: lade().catch(e => console.warn('Hangbilder', e)), free: () => { tot = true; neu?.dispose(); leer.dispose(); if (U.value === neu || U.value === leer) U.value = null; } };
}
