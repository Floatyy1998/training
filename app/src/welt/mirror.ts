// Spiegelbild für Wasser: die Welt noch einmal von unter der Wasserfläche gesehen, in kleinerer Auflösung. Der Boden mischt es dort ein, wo die Karte Wasser zeigt
import { HalfFloatType, Matrix4, PerspectiveCamera, Plane, Vector3, Vector4, WebGLRenderTarget, type Scene, type Texture, type WebGLRenderer } from 'three';

/** Was der Boden zum Spiegeln braucht: Bild, Abbildung von der Welt ins Bild, an oder aus, Richtung zur Sonne */
export const MIRROR = { tex: { value: null as Texture | null }, mat: { value: new Matrix4() }, on: { value: 0 }, sun: { value: new Vector3(0, 1, 0) }, /** Höhe der gespiegelten Wasserfläche */ y: { value: 0 } };

export function mirror(gl: WebGLRenderer, blank: Texture) {
  const target = new WebGLRenderTarget(1024, 512, { type: HalfFloatType }), cam = new PerspectiveCamera(), UP = new Vector3(0, 1, 0), at = new Vector3(), eye = new Vector3(), view = new Vector3(), aim = new Vector3(), rot = new Matrix4(), plane = new Plane(), clip = new Vector4(), q = new Vector4();
  MIRROR.tex.value = blank; MIRROR.on.value = 0;
  const off = () => { MIRROR.on.value = 0; MIRROR.tex.value = blank; };
  return {
    off,
    /** Spiegelung an der Wasserfläche auf Höhe y. stages: ferne und nahe Welt mit ihrer Sichtweite, in dieser Reihenfolge */
    render(main: PerspectiveCamera, y: number, stages: [Scene, number, number][], /** Wird vor der letzten Bühne mit der gespiegelten Kamera gerufen, um wegzulassen, was sie nicht sieht */ vor?: (c: PerspectiveCamera) => void) {
      main.updateMatrixWorld(); eye.setFromMatrixPosition(main.matrixWorld); off(); if (eye.y < y + .1) return;
      at.set(eye.x, y, eye.z); view.subVectors(at, eye).reflect(UP).negate().add(at);
      rot.extractRotation(main.matrixWorld); aim.set(0, 0, -1).applyMatrix4(rot).add(eye); aim.subVectors(at, aim).reflect(UP).negate().add(at);
      cam.position.copy(view); cam.up.set(0, 1, 0).applyMatrix4(rot).reflect(UP); cam.lookAt(aim); cam.updateMatrixWorld();
      const auto = gl.shadowMap.autoUpdate, was = gl.getRenderTarget(); gl.shadowMap.autoUpdate = false; gl.setRenderTarget(target); gl.clear();
      stages.forEach(([scene, near, far], i) => {
        main.near = near; main.far = far; main.updateProjectionMatrix(); cam.near = near; cam.far = far;
        const P = cam.projectionMatrix.copy(main.projectionMatrix), e = P.elements; e[8] *= -1; e[12] *= -1; // das Bild ist seitenverkehrt, also auch ein verschobener Ausschnitt
        if (!i) MIRROR.mat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(P).multiply(cam.matrixWorldInverse);
        if (i === stages.length - 1) vor?.(cam);
        // Alles unter der Wasserfläche wegschneiden: schräge Schnittebene statt der vorderen (Lengyel)
        plane.setFromNormalAndCoplanarPoint(UP, at).applyMatrix4(cam.matrixWorldInverse); clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
        q.set((Math.sign(clip.x) + e[8]) / e[0], (Math.sign(clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); clip.multiplyScalar(2 / clip.dot(q));
        e[2] = clip.x; e[6] = clip.y; e[10] = clip.z + 1 - .003; e[14] = clip.w; cam.projectionMatrixInverse.copy(P).invert();
        if (i) gl.clearDepth(); gl.render(scene, cam);
      });
      gl.setRenderTarget(was); gl.shadowMap.autoUpdate = auto; MIRROR.tex.value = target.texture; MIRROR.on.value = 1; MIRROR.y.value = y;
    },
    dispose() { off(); MIRROR.tex.value = null; target.dispose(); },
  };
}
