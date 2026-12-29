// Zeichnet, was worldbauteile.ts aufstellt: Kirchen, Moscheen, Schlösser aus ihren Teilen und kleine Bauten wie Kioske. Je Stoff ein Material für die ganze Welt.
// Die Fotos kommen aus der gemeinsamen Sammlung der Wahrzeichen (models/mark/kachel, alle CC0). Geladen wird ein Foto erst, wenn ein Netz es braucht.
import { weltdatei } from './weltquelle.ts';
import { BufferAttribute, BufferGeometry, Color, Mesh, MeshLambertMaterial, MeshStandardMaterial, NoColorSpace, RepeatWrapping, SRGBColorSpace, Vector2, type Texture } from 'three';
import { Bildlader } from './bildlader';
import type { Bauteilnetz, Stoff } from './worldbauteile';

/** Foto, mittlere Farbe des Fotos (linear), Rauheit. Geteilt durch die mittlere Farbe bleibt nur die Zeichnung: den Ton geben die Ecken vor */
const FOTO: Record<Exclude<Stoff, 'glatt'>, { bild: string; mittel?: [number, number, number]; rau: number; relief: number }> = {
  stein: { bild: 'white_sandstone_blocks_02', mittel: [.4544, .3755, .2848], rau: .95, relief: 1 }, quader: { bild: 'sandstone_blocks_08', mittel: [.3786, .2902, .1767], rau: .92, relief: 1 }, ziegel: { bild: 'Bricks094', mittel: [.2541, .1586, .098], rau: .95, relief: 1 }, putz: { bild: 'plastered_wall', mittel: [.4331, .3938, .3378], rau: .95, relief: .6 },
  schiefer: { bild: 'grey_roof_tiles_02', mittel: [.1903, .1974, .1938], rau: .7, relief: 1 }, dachziegel: { bild: 'clay_roof_tiles_03', mittel: [.2724, .0928, .0389], rau: .9, relief: 1 }, hohlziegel: { bild: 'clay_roof_tiles_02', mittel: [.2991, .083, .0251], rau: .9, relief: 1 }, blech: { bild: 'eu_schar', mittel: [.3855, .3958, .4042], rau: .62, relief: 1 }, fenster: { bild: 'eu_fenster', rau: .35, relief: 1 } };
export type Bauteile = ReturnType<typeof bauteile>;
/** fein: Licht wie in echt und volle Fotos, sonst halbe Größe und einfaches Licht */
export function bauteile(o: { fein: boolean; klein: boolean; aniso: number; base?: string }) {
  const wurzel = (o.base ?? weltdatei('models/')) + 'mark/kachel/', lader = new Bildlader(), fertig = new Map<Stoff, { mat: MeshStandardMaterial | MeshLambertMaterial; da: Promise<unknown> }>(), alle: Texture[] = []; let tot = false;
  const bild = (name: string, art: 'c' | 'n') => lader.loadAsync(`${wurzel}${name}_${art}${o.klein ? '_k' : ''}.webp`).then(t => { t.wrapS = t.wrapT = RepeatWrapping; t.colorSpace = art === 'c' ? SRGBColorSpace : NoColorSpace; t.anisotropy = o.aniso; if (tot) t.dispose(); else alle.push(t); return t; });
  const stoff = (s: Stoff) => { let e = fertig.get(s); if (e) return e; const mat = o.fein ? new MeshStandardMaterial({ vertexColors: true, metalness: 0, roughness: .85 }) : new MeshLambertMaterial({ vertexColors: true }); let da: Promise<unknown> = Promise.resolve(); mat.name = 'Bauteil ' + s;
    if (s !== 'glatt') { const f = FOTO[s]; if (f.mittel) mat.color = new Color(1 / f.mittel[0], 1 / f.mittel[1], 1 / f.mittel[2]); if (mat instanceof MeshStandardMaterial) mat.roughness = f.rau;
      da = Promise.all([bild(f.bild, 'c'), mat instanceof MeshStandardMaterial ? bild(f.bild, 'n').catch(() => null) : null]).then(([c, n]) => { mat.map = c; if (n && mat instanceof MeshStandardMaterial) { mat.normalMap = n; mat.normalScale = new Vector2(f.relief, f.relief); } mat.needsUpdate = true; });
      /* Große Flecken des Fotos wiederholen sich sichtbar: durch die stark verkleinerte Fassung geteilt, bleibt nur die feine Zeichnung */ if (f.mittel) { mat.onBeforeCompile = q => { q.fragmentShader = q.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef USE_MAP\n\t{ vec3 gr = textureLod( map, vMapUv, log2( float( textureSize( map, 0 ).x ) ) - 2.0 ).rgb, mi = 1.0 / diffuse; diffuseColor.rgb *= mix( vec3( 1.0 ), mi / max( gr, vec3( .02 ) ), .7 ); }\n#endif'); }; mat.customProgramCacheKey = () => 'bauteil' + (o.fein ? 'f' : 'k'); } }
    e = { mat, da }; fertig.set(s, e); return e; };
  return {
    /** Netze einer Kachel. Sichtbar werden sie, sobald das Foto da ist */
    netze(l: Bauteilnetz[], frei?: (g: BufferGeometry) => void): { list: Mesh[]; free: () => void; da: Promise<unknown> } {
      const list: Mesh[] = [], warte: Promise<unknown>[] = []; for (const n of l) { const g = new BufferGeometry(), { mat, da } = stoff(n.stoff); g.setAttribute('position', new BufferAttribute(n.pos, 3)); g.setAttribute('normal', new BufferAttribute(n.norm, 3)); g.setAttribute('uv', new BufferAttribute(n.uv, 2)); g.setAttribute('color', new BufferAttribute(n.col, 3)); g.setIndex(new BufferAttribute(n.idx, 1)); frei?.(g); const m = new Mesh(g, mat); m.name = 'Bauteile'; m.castShadow = m.receiveShadow = true; m.visible = false; const an = () => { m.visible = true; }; warte.push(da.then(an, an)); list.push(m); }
      return { list, free: () => list.forEach(m => m.geometry.dispose()), da: Promise.all(warte) }; },
    dispose() { tot = true; for (const e of fertig.values()) e.mat.dispose(); alle.forEach(t => t.dispose()); fertig.clear(); },
  };
}
