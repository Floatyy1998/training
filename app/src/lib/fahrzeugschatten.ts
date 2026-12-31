// Dunkler, weicher Fleck unter jedem Auto, ob es fährt oder parkt: ein Zeichenaufruf für alle. Bei bedecktem Himmel und auf den sparsamen Stufen gibt es keinen gerechneten Schatten, ohne den Fleck schweben die Wagen
import { DataTexture, DynamicDrawUsage, InstancedMesh, LinearFilter, Matrix4, MeshBasicMaterial, PlaneGeometry } from 'three';

/** Bis hierhin lohnt er sich, danach sieht man ihn nicht mehr */ export const SCHATTENWEIT = 75;
export function fahrzeugschatten(platz = 120) {
  const n = 48, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = Math.abs((x + .5) / n * 2 - 1), v = Math.abs((y + .5) / n * 2 - 1), rand = (q: number, a: number) => { const t = Math.max(0, Math.min(1, (1 - q) / a)); return t * t * (3 - 2 * t); }; d[(y * n + x) * 4 + 3] = Math.round(255 * rand(u, .42) * rand(v, .2)); }
  const tex = new DataTexture(d, n, n); tex.magFilter = tex.minFilter = LinearFilter; tex.needsUpdate = true;
  const flaeche = new PlaneGeometry(1, 1); flaeche.rotateX(-Math.PI / 2); const mat = new MeshBasicMaterial({ color: 0, map: tex, transparent: true, opacity: .62, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), mesh = new InstancedMesh(flaeche, mat, platz), M = new Matrix4(), G = new Matrix4(); mesh.name = 'Fahrzeug-Schatten'; mesh.frustumCulled = false; mesh.count = 0; mesh.visible = false; mesh.renderOrder = 1; mesh.instanceMatrix.setUsage(DynamicDrawUsage);
  return {
    mesh, /** Neues Bild: alle Flecken weg */ leer() { mesh.count = 0; },
    /** M: Lage des Wagens, Mitte am Boden. fade: Wer noch auftaucht, hat einen kleineren Fleck */
    dazu(W: Matrix4, halb: number, vorn: number, rueck: number, fade: number) { if (mesh.count >= platz || fade < .15) return; const l = vorn + rueck; M.multiplyMatrices(W, G.makeTranslation(0, .025, (vorn - rueck) / 2)); const e = M.elements, b = (halb * 2 + .5) * fade, t = (l + .5) * fade; for (let i = 0; i < 3; i++) { e[i] *= b; e[8 + i] *= t; } mesh.setMatrixAt(mesh.count++, M); },
    fertig() { mesh.visible = mesh.count > 0; if (mesh.count) mesh.instanceMatrix.needsUpdate = true; },
    dispose() { flaeche.dispose(); mat.dispose(); tex.dispose(); mesh.dispose(); },
  };
}
