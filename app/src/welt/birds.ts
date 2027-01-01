// Vögel über der Strecke: zwei kleine Schwärme, die in weiten Kreisen ziehen und mit den Flügeln schlagen
import { BufferAttribute, BufferGeometry, DoubleSide, InstancedMesh, Matrix4, MeshBasicMaterial, Quaternion, Vector3 } from 'three';
import { CLOCK } from './worldlook';

export type Birds = { mesh: InstancedMesh; /** x, y, z: um diesen Punkt kreisen sie */ update: (t: number, x: number, y: number, z: number) => void; dispose: () => void };
const FLOCKS = [{ n: 7, r: 95, high: 46, speed: .075, ahead: 120 }, { n: 5, r: 150, high: 78, speed: -.05, ahead: 60 }];

export function birds(): Birds {
  // Ein Vogel: schmaler Rumpf und zwei Flügel. tip sagt dem Shader, wie stark ein Punkt beim Flügelschlag mitgeht
  const P = [0, 0, .28, 0, 0, -.3, .05, 0, 0, -.05, 0, 0, .62, 0, -.1, .3, 0, .13, -.62, 0, -.1, -.3, 0, .13, .05, 0, -.14, -.05, 0, -.14], tip = [0, 0, 0, 0, 1, .45, 1, .45, 0, 0];
  const geo = new BufferGeometry(); geo.setAttribute('position', new BufferAttribute(new Float32Array(P), 3)); geo.setAttribute('tip', new BufferAttribute(new Float32Array(tip), 1)); geo.setIndex([0, 2, 3, 1, 3, 2, 2, 5, 4, 2, 4, 8, 3, 6, 7, 3, 9, 6]);
  const mat = new MeshBasicMaterial({ color: '#20242a', side: DoubleSide });
  mat.onBeforeCompile = sh => { sh.uniforms.uTime = CLOCK; sh.vertexShader = 'attribute float tip; uniform float uTime;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n{ float ph = instanceMatrix[3].x * 0.13 + instanceMatrix[3].z * 0.07; transformed.y += tip * (sin(uTime * 7.5 + ph) * 0.3 + 0.06); }'); };
  mat.customProgramCacheKey = () => 'vogel';
  const count = FLOCKS.reduce((s, f) => s + f.n, 0), mesh = new InstancedMesh(geo, mat, count); mesh.frustumCulled = false;
  const M = new Matrix4(), p = new Vector3(), q = new Quaternion(), s = new Vector3(1, 1, 1), UP = new Vector3(0, 1, 0), c = [new Vector3(), new Vector3()]; let first = true;
  return { mesh, dispose: () => { geo.dispose(); mat.dispose(); mesh.dispose(); }, update(t, x, y, z) {
    let i = 0;
    FLOCKS.forEach((f, k) => {
      // Der Mittelpunkt folgt der Strecke gemächlich, damit der Schwarm nicht an der Kamera klebt
      const m = c[k]; if (first) m.set(x + f.ahead, y, z); else { m.x += (x + f.ahead * Math.cos(t * .011 + k) - m.x) * .004; m.y += (y - m.y) * .01; m.z += (z + f.ahead * Math.sin(t * .011 + k) - m.z) * .004; }
      for (let b = 0; b < f.n; b++, i++) {
        // Keilform: jeder Vogel etwas hinter und neben dem vorderen
        const row = Math.ceil(b / 2), side = b % 2 ? 1 : -1, a = t * f.speed + k * 2.1 - row * 4.2 / f.r * Math.sign(f.speed), r = f.r + side * row * 3.4 + Math.sin(t * .4 + b) * 1.2;
        p.set(m.x + Math.cos(a) * r, m.y + f.high + Math.sin(t * .23 + b * 1.7) * 2.2 + row * .5, m.z + Math.sin(a) * r); q.setFromAxisAngle(UP, -a + (f.speed > 0 ? 0 : Math.PI)); const size = 1 + (b * 37 % 10) * .03; s.set(size, size, size); M.compose(p, q, s); mesh.setMatrixAt(i, M);
      }
    });
    first = false; mesh.instanceMatrix.needsUpdate = true;
  } };
}
