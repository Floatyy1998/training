// Materialien für alles Gebaute in der 3D-Welt, an einer Stelle: die Welt und die Vorschau der Bauwerke nutzen dieselben
import { Color, DoubleSide, MeshLambertMaterial, MeshStandardMaterial, Vector2, type Material, type MeshLambertMaterialParameters, type MeshStandardMaterialParameters, type Texture } from 'three';
import { glazed, weathered, type Look } from './worldlook';

export type Mats = { plaster: Material; trim: Material; glass: Material; concrete: Material; brick: Material; facades: Material[]; metal: Material; stone: Material; roof: Material; dispose: () => void };
/** strong: Licht wie in echt (Rauheit, Spiegelung, Relief), sonst einfacher */
export function partMaterials(L: Look, strong: boolean): Mats {
  const all: Material[] = [], keep = <T extends Material>(m: T) => { all.push(m); return m; };
  const mk = (p: MeshLambertMaterialParameters, s: MeshStandardMaterialParameters = {}) => strong ? new MeshStandardMaterial({ roughness: 1, metalness: 0, ...(p as MeshStandardMaterialParameters), ...s }) : new MeshLambertMaterial(p);
  /** Kern: Netz gegen schwarze Bauten: Wer so ein Material zeichnet, ohne vorher L.lade zu rufen, löst das Laden hier aus. Ein leeres Bild ist auf der Grafikkarte schwarz */ const holt = <T extends Material>(m: T, foto: Parameters<Look['lade']>[0]) => { m.onBeforeRender = () => { m.onBeforeRender = () => {}; L.lade(foto).catch(() => {}); }; return m; };
  const plain = (map: Texture, n: Texture | undefined, k: number) => keep(weathered(mk({ vertexColors: true, map, color: new Color(k, k, k), side: DoubleSide }, n ? { normalMap: n, roughness: .9 } : {}), L));
  return {
    plaster: holt(plain(L.map.wall, L.normal?.wall_n, 1.5), 'wall'),
    trim: keep(mk({ vertexColors: true, side: DoubleSide }, { roughness: .6 })),
    glass: keep(strong ? new MeshStandardMaterial({ vertexColors: true, color: '#b4c0cc', roughness: .05, metalness: 1, envMapIntensity: 1.25, side: DoubleSide }) : new MeshLambertMaterial({ vertexColors: true, color: '#5d6b7a', side: DoubleSide })),
    concrete: holt(plain(L.map.concrete, L.normal?.concrete_n, 2), 'concrete'),
    brick: holt(plain(L.map.brick, L.normal?.brick_n, 1.5), 'brick'),
    facades: L.facade.map(f => keep(glazed(mk({ vertexColors: true, map: f.map, color: new Color(1.45, 1.45, 1.45), side: DoubleSide }, f.normal && f.orm ? { normalMap: f.normal, roughnessMap: f.orm, metalnessMap: f.orm, metalness: 1, roughness: 1, envMapIntensity: 1.5 } : {})))),
    metal: keep(strong ? new MeshStandardMaterial({ vertexColors: true, roughness: .38, metalness: 1, envMapIntensity: 1.2, side: DoubleSide }) : new MeshLambertMaterial({ vertexColors: true, side: DoubleSide })),
    stone: holt(keep(mk({ vertexColors: true, map: L.map.stone, color: new Color(1.3, 1.2, 1.02), side: DoubleSide }, L.normal ? { normalMap: L.normal.stone_n, normalScale: new Vector2(1.5, 1.5) } : {})), 'stone'),
    roof: holt(keep(mk({ vertexColors: true, map: L.map.roof, color: new Color(4.3, 4.3, 4.3), side: DoubleSide }, L.normal ? { normalMap: L.normal.roof_n, roughness: .86 } : {})), 'roof'),
    dispose: () => all.forEach(m => m.dispose()),
  };
}
