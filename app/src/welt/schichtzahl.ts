import { Vector3, type BatchedMesh, type InstancedMesh, type Material, type Mesh, type Object3D, type WebGLRenderer } from 'three';
/** Prüfhilfe: Dreiecke und Aufrufe des Hauptbilds je Schicht. Hängt sich nur für ein Bild in den Zeichner und kostet sonst nichts (scripts/checks/dreiecke-check.mjs) */
export type Schichtzahl = Record<string, [dreiecke: number, aufrufe: number]>;
const SCHICHT: [RegExp, string][] = [[/^Häuser nah/, 'haus nah'], [/^Häuser fern/, 'haus fern'], [/^Blöcke/, 'bloecke'], [/^wahrzeichen$/, 'wahrzeichen'], [/^bautypen$/, 'bautypen'], [/^Brücke|^bruecke-/, 'bruecken'], [/^Möbel$|^Kabel$/, 'moebel'], [/^leben|^Leben$/, 'leben'], [/^weide|^tier-/, 'tiere'], [/^Pflanzen$/, 'pflanzen'], [/^Gras$/, 'gras'], [/^Straßen$|^Strecke$/, 'strassen'], [/^Wegboden$/, 'wegboden'], [/^Wasser$/, 'wasser'], [/^Boden fern$/, 'boden fern'], [/^Boden$|^Notboden$/, 'boden'], [/^Luftbild$/, 'luftbild'], [/^Fels$/, 'fels'], [/^Horizont$/, 'horizont'], [/^Berg$/, 'bergmoebel'], [/^Bauteile$/, 'bauteile']];
/** Die innerste bekannte Schicht über einem Netz und der Name des Stücks darin */
export function schichtVon(o: Object3D): [schicht: string, stueck: string] { const pfad: string[] = []; for (let q: Object3D | null = o; q; q = q.parent) { const n = q.name; if (!n) continue; const s = SCHICHT.find(([r]) => r.test(n)); if (s) return [s[1], pfad[pfad.length - 1] ?? n]; pfad.push(n); } return ['sonst', pfad[pfad.length - 1] ?? o.type]; }
export function schichtzaehler(gl: WebGLRenderer) {
  let summe: Schichtzahl | null = null, teile: Schichtzahl = {}; const echt = gl.renderBufferDirect, v = new Vector3(), w = new Vector3();
  const dazu = (z: Schichtzahl, k: string, n: number, a: number) => { const e = z[k] ??= [0, 0]; e[0] += n; e[1] += a; };
  return {
    an() { if (summe) return; summe = {}; teile = {}; gl.renderBufferDirect = function (this: unknown, cam, scene, geo, mat: Material, o: Object3D, gruppe) { const r = gl.info.render, n0 = r.triangles, a0 = r.calls; echt.call(gl, cam, scene, geo, mat, o, gruppe); const n = r.triangles - n0, a = r.calls - a0; if (!summe || !a) return; const [s, st] = schichtVon(o); dazu(summe, s, n, a);
        const viele = (o as InstancedMesh).isInstancedMesh || (o as BatchedMesh).isBatchedMesh, bs = (o as Mesh).geometry?.boundingSphere; let d = ''; if (!viele && bs) { const e = Math.max(0, v.copy(bs.center).applyMatrix4(o.matrixWorld).distanceTo(w.setFromMatrixPosition(cam.matrixWorld)) - bs.radius); d = e < 60 ? '<60' : e < 150 ? '<150' : e < 300 ? '<300' : e < 600 ? '<600' : e < 1200 ? '<1200' : '>1200'; } dazu(teile, [s, st, mat.name, d].join('|'), n, a); }; },
    /** Zurück zum eigenen Zeichner; die 60 größten Posten einzeln */
    aus() { if (!summe) return null; gl.renderBufferDirect = echt; const s = summe; summe = null; return { summe: s, teile: Object.fromEntries(Object.entries(teile).sort((a, b) => b[1][0] - a[1][0]).slice(0, 60)) }; },
  };
}
