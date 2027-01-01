// Modelle liegen auf dem Server zusammengepackt (gzip, siehe vite.config.ts), denn für .glb und .bin packt der Webserver nichts von selbst. In public/ bleiben sie, wie die Werkzeuge sie schreiben.
// Wer eine gepackte Datei lädt, erkennt sie an den ersten zwei Bytes; ungepackte gehen unverändert durch
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DefaultLoadingManager } from 'three';
import { fest, kamNicht, setzeListe } from './adresse.ts';

const gepackt = (b: ArrayBuffer) => { const k = new Uint8Array(b, 0, Math.min(2, b.byteLength)); return k[0] === 0x1f && k[1] === 0x8b; };
export const entpacke = (b: ArrayBuffer): Promise<ArrayBuffer> => gepackt(b) ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : Promise.resolve(b);

type Lesen = GLTFLoader['parse'];
let an = false;
/** Danach versteht jeder GLTFLoader der Seite auch gepackte Dateien, und alle Lader von three nehmen die festen Adressen aus der Liste (adresse.ts). Einmal vor dem ersten Laden rufen */
export function entpackenAn(liste = '') {
  if (liste) { setzeListe(liste); DefaultLoadingManager.setURLModifier(fest); DefaultLoadingManager.onError = kamNicht; } if (an) return; an = true; const lies: Lesen = GLTFLoader.prototype.parse;
  GLTFLoader.prototype.parse = function (this: GLTFLoader, ...[daten, pfad, gut, schlecht]: Parameters<Lesen>) {
    if (daten instanceof ArrayBuffer && gepackt(daten)) entpacke(daten).then(d => lies.call(this, d, pfad, gut, schlecht), e => schlecht?.(e as ErrorEvent)); else lies.call(this, daten, pfad, gut, schlecht);
  };
}
