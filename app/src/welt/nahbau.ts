// Plastische Häuser auf Abruf. Fern stehen alle Häuser flach da (worldpack.ts); Wände mit echten Laibungen, Fenster und Gesimse gibt es nur rund um den Betrachter.
// Diese Datei bestellt sie beim Worker, bevor man sie sehen könnte, lädt sie in kleinen Happen auf die Grafikkarte und räumt sie hinter einem wieder weg.
// Kommt eine Zelle zu spät, zieht sich die Reichweite des Plastischen für diesen Bausatz zusammen und wächst dann weich zurück: nie ein Loch, nie ein Sprung
import { Box3, Frustum, Matrix4, type Camera, type Group, type InstancedMesh, type Mesh, type Object3D, type Scene } from 'three';
import { Schirm } from './worldschirm';
import type { Kit, Nahe } from './worldkit3';
import { STUFEN, type Nahteil, type Offen } from './worldkitbau';
import type { Tier } from './worldtier';

/** Bestellung an den Worker und seine Antwort */
export type Nahruf = { type: 'nah'; nr: number; /** nur Häuser aus so vielen Ringen um den Weg */ ringe: number };
export type Nahbau = { nahbau: number; teil: Nahteil | null };
type Zelle = { nr: number; b: number[]; k: Kit; faden: Worker; /** 0 fehlt, 1 bestellt, 2 kommt auf die Grafikkarte, 3 steht */ stand: 0 | 1 | 2 | 3; ringe: number; g?: Group; netze?: Mesh[]; weg?: boolean; /** kleine Pflanzen der Zelle und ihr Schlüssel: Zellnummern gelten nur je Faden */ gruen?: Float32Array; topf?: number; /** Kern: Dreiecke je Feld, mit dem Rechteck seiner Wände */ last?: { b: ArrayLike<number>; n: number }[] };
/** Kern: So viele Dreiecke dürfen die plastischen Häuser rund um den Betrachter höchstens haben (Stufe 0 hat keine). In sehr engen Gassen (Venedig) reicht das Plastische dann ein paar Meter weniger weit */
const LAST = [1e12, 290000, 1e12, 1e12], ENGSTENS = 14;

/** So viele Bytes gehen höchstens je Bild auf die Grafikkarte, so weit vor der Reichweite wird bestellt, so weit dahinter weggeräumt (Meter), so schnell wächst die Reichweite (m/s) */
const HAPPEN = 1.2e6, VOR = 25, NACH = 30, WACHS = 70, JE_FADEN = 2;
const abstand = (x: number, z: number, b: number[]) => Math.hypot(Math.max(b[0] - x, 0, x - b[2]), Math.max(b[1] - z, 0, z - b[3]));
/** Was ein Netz auf die Grafikkarte bringt. Netze einer Zelle teilen sich Felder: jedes zählt nur beim ersten Mal */
const gezaehlt = new WeakSet<object>(), bytes = (m: Mesh) => { const i = m as InstancedMesh; if (i.isInstancedMesh && !m.geometry.userData.eigen) return i.count * 100; let s = 0; for (const a of [m.geometry.index, ...Object.values(m.geometry.attributes)]) if (a?.array && !gezaehlt.has(a.array)) { gezaehlt.add(a.array); s += a.array.byteLength; } return s; };

export function nahbau(o: { buehne: Object3D; tier: () => Tier; /** rechnet die Lage eines unbeweglichen Netzes ein für alle Mal */ fest: (o: Object3D) => void; /** übersetzt die Programme der Netze, ohne das Bild anzuhalten */ uebersetze: (g: Group) => Promise<unknown>; /** bekommt die Pflanzen einer Zelle, solange sie steht (hauspflanzenbild.ts) */ pflanzen?: { setze(k: number, d: Float32Array): void; weg(k: number): void } }) {
  let topf = 0;
  /* Kern: Kommt eine ganze Kachel Häuser an, wurden alle ihre Netze im selben Bild einmal gezeichnet, auch die hinter dem Betrachter: bis zu 0,5 Mio Dreiecke zu viel (venedig 1763, yanaka 3100). Jetzt der Reihe nach, höchstens so viele Dreiecke je Bild. Vor dem Start weiterhin alles auf einmal */
  const JE_BILD = 60000, vorrat: Mesh[] = []; let eilig = true; const dreiecke = (m: Mesh) => (m.geometry.index?.count ?? m.geometry.attributes.position?.count ?? 0) / 3 * ((m as InstancedMesh).isInstancedMesh ? (m as InstancedMesh).count : 1);
  const alle = new Map<Worker, Map<number, Zelle>>(), post: { z: Zelle; teil: Nahteil }[] = [], laden: Zelle[] = [], fertig: Zelle[] = [], frisch: Mesh[] = [], zeigen: Object3D[] = [], warm = new Set<string>(), reich = new Map<Kit, number>(), zahl = { zellen: 0, stehen: 0, bestellt: 0, spaet: 0, engste: 1e9, last: 0, eng: 1e9 }; let voll = false, eng = 1e9;
  const raus = (z: Zelle) => { if (z.g) z.k.entferne(z.g); z.g = z.netze = z.gruen = z.last = undefined; if (z.topf) { o.pflanzen?.weg(z.topf); z.topf = 0; } z.stand = 0; for (const l of [laden, fertig]) { const i = l.indexOf(z); if (i >= 0) l.splice(i, 1); } };
  // Ferne Häuser aussieben, mit der Kamera, die gerade zeichnet
  const schirm = new Schirm(), mitSchirm = new Set<Object3D>(), alleKits = new Set<Kit>(), kegel = new Frustum(), m4 = new Matrix4(), kasten = new Box3(), haengt = (g: Object3D | null): boolean => { while (g && g !== o.buehne) g = g.parent; return !!g; }, imBild = (b: number[]) => { kasten.min.set(b[0] - 3, b[1] - 3, b[2] - 3); kasten.max.set(b[3] + 3, b[4] + 3, b[5] + 3); return kegel.intersectsBox(kasten); }, bild = (o.buehne as Scene), vorher = bild.onBeforeRender; /* Prüfhilfe */ bild.userData.schirm = schirm;
  bild.onBeforeRender = function (this: Scene, ...a) { vorher.apply(this, a); const c = a[2] as Camera, e = c.matrixWorld.elements; for (const g of mitSchirm) if (!haengt(g)) { mitSchirm.delete(g); schirm.weg(g); } kegel.setFromProjectionMatrix(m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); schirm.rechne(e[12], e[13], e[14]); for (const k of alleKits) k.sieb(imBild, schirm); };
  return {
    zahl,
    /** Meldet Zellen an, deren plastische Hälfte der Worker `faden` bauen kann. Zurück kommt das Abmelden */
    zellen(k: Kit, faden: Worker, l: Offen[]): () => void {
      let m = alle.get(faden); if (!m) alle.set(faden, m = new Map()); voll = false; const neu = l.map((q): Zelle => ({ nr: q.nr, b: q.b, k, faden, stand: 0, ringe: 0 })); for (const z of neu) m.set(z.nr, z);
      return () => { for (const z of neu) { raus(z); z.weg = true; m.delete(z.nr); } };
    },
    antwort(faden: Worker, a: Nahbau) { const z = alle.get(faden)?.get(a.nahbau); if (!z || z.weg || z.stand !== 1) return; if (a.teil) { z.stand = 2; post.push({ z, teil: a.teil }); } else z.stand = 3; },
    /** Einmal je Bild vor dem Zeichnen: Reichweiten setzen, bestellen, laden, wegräumen. voraus: wo der Betrachter gleich sein wird. sofort: noch vor dem Start, alles auf einmal */
    pflege(kits: Iterable<Kit>, x: number, z: number, voraus: number[][], dt: number, sofort: boolean) {
      const s = STUFEN[o.tier()], ziel = new Map<Kit, number>(), wunsch: { q: Zelle; d: number }[] = []; zahl.zellen = zahl.stehen = zahl.bestellt = 0; voll = true; eilig = sofort;
      for (const m of alle.values()) { let unterwegs = 0; wunsch.length = 0;
        for (const q of m.values()) {
          zahl.zellen++; const d0 = abstand(x, z, q.b); let d = d0; for (const p of voraus) d = Math.min(d, abstand(p[0], p[1], q.b));
          if (q.stand > 1 && (!s.nah || d > s.weit + NACH || q.stand === 3 && q.ringe < s.nah)) raus(q); if (q.stand === 1) unterwegs++; if (!s.nah) continue;
          if (q.stand === 3) { zahl.stehen++; continue; } if (d0 < s.weit) { voll = false; ziel.set(q.k, Math.min(ziel.get(q.k) ?? s.weit, d0 - .5)); } if (q.stand === 0 && d < s.weit + VOR) wunsch.push({ q, d: d0 }); }
        wunsch.sort((a, b) => a.d - b.d); for (const { q } of wunsch) { if (unterwegs >= (sofort ? 99 : JE_FADEN)) break; unterwegs++; q.stand = 1; q.ringe = s.nah; q.faden.postMessage({ type: 'nah', nr: q.nr, ringe: s.nah } satisfies Nahruf); } zahl.bestellt += unterwegs; }
      // Ausgepackt wird höchstens eine Zelle je Bild; die Programme eines Bausatzes übersetzt der Browser vorher im Hintergrund
      for (let n = sofort ? 1e9 : 1; n > 0 && post.length; n--) { const { z: q, teil } = post.shift()!; if (q.weg || q.stand !== 2) continue; const g = q.g = q.k.nahe(teil), netze = q.netze = [...g.children] as Mesh[]; g.name = 'Häuser nah'; q.last = (g.userData.nahe as Nahe | undefined)?.felder.map(f => ({ b: f.f.wand, n: f.netze.reduce((s, m) => s + dreiecke(m), 0) })); o.fest(g); q.gruen = teil.pflanzen; const los = () => { if (q.g !== g) return; g.remove(...netze); o.buehne.add(g); laden.push(q); }, art = q.k.name + o.tier(); if (warm.has(art)) los(); else o.uebersetze(g).then(() => { warm.add(art); los(); }, los); }
      let rest = sofort ? 1e12 : HAPPEN; while (laden.length && rest > 0) { const q = laden[0]; while (q.netze!.length && rest > 0) { const m = q.netze!.pop()!; /* Kern: Viele Exemplare eines Fensters sind wenig Bytes, aber oft 100000 Dreiecke, und beim Hochladen wird jedes Netz einmal ganz gezeichnet */ rest -= Math.max(bytes(m), dreiecke(m) * 12); q.g!.add(m); o.fest(m); m.frustumCulled = false; frisch.push(m); } if (!q.netze!.length) { laden.shift(); fertig.push(q); } }
      { const l: { d: number; n: number }[] = []; let s0 = 0, ab: number = s.weit; for (const m of alle.values()) for (const q of m.values()) for (const f of q.last ?? []) { const d = abstand(x, z, f.b as number[]); if (d < s.weit) { l.push({ d, n: f.n }); s0 += f.n; } } zahl.last = s0; if (s0 > LAST[o.tier()]) { l.sort((a, b) => a.d - b.d); let n = 0; for (const f of l) if ((n += f.n) > LAST[o.tier()]) { ab = Math.max(ENGSTENS, f.d); break; } } eng = sofort ? ab : Math.min(eng, s.weit) + Math.max(-12 * dt, Math.min(12 * dt, ab - Math.min(eng, s.weit))); zahl.eng = eng; }
      for (const k of kits) { alleKits.add(k); const will = Math.max(0, ziel.get(k) ?? s.weit), war = reich.get(k) ?? 0, r = Math.min(eng, sofort ? will : Math.min(will, war + dt * WACHS)); reich.set(k, r); if (!sofort && s.nah && will < s.weit - 1 && will < war) { zahl.spaet++; zahl.engste = Math.min(zahl.engste, will); } k.blick(x, z, r); }
    },
    /** Neues muss einmal gezeichnet werden, damit es auf der Grafikkarte liegt, auch wenn es gerade hinter dem Betrachter steht: sonst hakt es beim Umdrehen. Nach dem Aussieben aufrufen */
    vor() { for (let r = eilig ? 1e12 : JE_BILD; vorrat.length && r > 0;) { const m = vorrat.shift()!; if (!m.parent) continue; r -= dreiecke(m); m.frustumCulled = false; frisch.push(m); } for (const m of frisch) if (m.parent) m.parent.visible = true; for (const g of zeigen) g.visible = true; },
    zeige(g: Object3D) { zeigen.push(g); g.traverse(q => { const w = q.userData.schirm as Float32Array | undefined; if (w?.length) { mitSchirm.add(q); schirm.dazu(q, w); } }); /* Die volle Fassung einer Zelle, die noch weit weg ist, wartet im Hauptspeicher: Die meisten Zellen der Sichtweite brauchen sie nie */ g.traverse(q => { if ((q as Mesh).isMesh && !q.parent?.userData.stueck?.fern) vorrat.push(q as Mesh); }); },
    /** Nach dem Zeichnen: was geladen ist, gilt als da */
    nach() { for (const m of frisch) m.frustumCulled = true; frisch.length = zeigen.length = 0; for (const q of fertig) { q.stand = 3; if (q.gruen && o.pflanzen) o.pflanzen.setze(q.topf = ++topf, q.gruen); q.gruen = undefined; } fertig.length = 0; },
    /** Steht alles Plastische rund um den Betrachter? */
    bereit: () => voll,
  };
}
