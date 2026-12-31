// Verkehr, Teil 4: zeichnet die Fahrzeuge aus worldverkehrfluss.ts. Sie liegen in den Zeichenaufrufen der Straßenmöbel (BatchedMesh, drei Fassungen je Entfernung) und kosten deshalb keinen eigenen.
// Nachts kommen Scheinwerfer, Rücklichter und Bremslichter dazu (Leuchtpunkte aus worldnachtlicht.ts) und ihr Schein auf der Straße (ein Zeichenaufruf für alle)
import { AdditiveBlending, type BatchedMesh, Color, DataTexture, DynamicDrawUsage, InstancedMesh, LinearFilter, Matrix4, MeshBasicMaterial, PlaneGeometry, Vector3, Vector4 } from 'three';
import { fahrzeugschatten, SCHATTENWEIT } from './fahrzeugschatten';
import { radfarbe } from './strassenmoebelstoff';
import { FAHRLICHT } from './worldnacht';
import { ERSATZ, fuhrpark, MOPEDLACK, schwarmgegend, waehle, type Fuhre } from './worldverkehrart';
import { schwarm, type Moped } from './worldschwarmfluss';
import { fluss, type Fahrzeug, type Fahrzeugart, type Umwelt } from './worldverkehrfluss';
import { wegnamen, type Verkehrsnetz } from './worldverkehr';
import type { Tier } from './worldtier';

/** Fahrzeuge höchstens, bis in diese Entfernung, ab hier mittlere und ferne Fassung */
export const VERKEHR: Record<Tier, { max: number; weit: number; mittel: number; fern: number; schein: number }> = { 0: { max: 16, weit: 120, mittel: 0, fern: 14, schein: 30 }, 1: { max: 46, weit: 165, mittel: 7, fern: 26, schein: 60 }, 2: { max: 56, weit: 200, mittel: 13, fern: 45, schein: 90 }, 3: { max: 80, weit: 240, mittel: 20, fern: 70, schein: 120 } };
/** Dasselbe für den Strom der Mopeds, wo es ihn gibt */
export const SCHWARM: typeof VERKEHR = { 0: { max: 44, weit: 90, mittel: 0, fern: 11, schein: 24 }, 1: { max: 80, weit: 130, mittel: 4.5, fern: 17, schein: 45 }, 2: { max: 110, weit: 160, mittel: 9, fern: 34, schein: 60 }, 3: { max: 150, weit: 200, mittel: 15, fern: 55, schein: 80 } };
/** Was die Straßenmöbel hergeben: das gemeinsame Netz und die drei Fassungen eines Stücks */
export type Fremdstueck = { netz: BatchedMesh; ids: number[]; dreiecke: number[]; lang: number; halb: number; hoch: number; rueck: number; vorn: number; /** je Achse Höhe, Länge und Halbmesser des Rads */ achsen?: readonly (readonly [number, number, number])[] };
/** So viel mehr ist auf den Straßen dieser Städte los als üblich (METERJEWAGEN in worldverkehrfluss.ts) */ const STADTVERKEHR: Record<string, number> = { newyork: 1.6, london: 1.3, thailand: 1.5, indien: 1.5, japan: 1.3, ostasien: 1.4, suedostasien: 1.3 };
type Art = Fahrzeugart & { S: Fremdstueck; F: Fuhre; name0: string };
type Bild = { nr: number; S: Fremdstueck; lod: number; fade: number; c: Color; /** so weit sind die Räder gedreht */ rad: number };
export type Verkehrswahl = { tier: Tier; stil: number; lat: number; lon: number; stueck(name: string): Fremdstueck | null; lack(name: string, u: number): Color; /** parkende Autos: Auch sie bekommen einen Schatten */ parkende?(x: number, z: number, weit: number, an: (M: Matrix4, halb: number, vorn: number, rueck: number, fade: number) => void): void };

export function verkehrsbild(o: Verkehrswahl) {
  let tier = o.tier; const G = fuhrpark(o.lat, o.lon), arten = new Map<string, Art>(), bilder = new Map<number, Bild>(), M = new Matrix4(), X = new Vector3(), Y = new Vector3(), Z = new Vector3(), v4 = new Vector4(), zahl = { fahrzeuge: 0, mopeds: 0, stehen: 0, dreiecke: 0, ms: 0 };
  const art = (F: Fuhre): Art | null => { const S = o.stueck(F.name) ?? (ERSATZ[F.name] ? o.stueck(ERSATZ[F.name]) : null); if (!S) return null; const k = F.name + S.ids[0]; let a = arten.get(k); if (!a) { const moped = F.name.startsWith('mo_'); arten.set(k, a = { name: F.name, name0: F.name, F, S, lang: S.lang, halb: moped ? .42 : S.halb, zug: F.zug ?? 1.5, eile: F.eile ?? 1, schmal: moped, achse: S.achsen && [S.achsen[0][1], S.achsen[S.achsen.length - 1][1]] }); } return a; };
  /** Wo der Strom der Mopeds fährt, gehören die Spuren den Autos */ const SG = schwarmgegend(o.lat, o.lon), autos = SG ? G.fuhren.filter(f => !f.name.startsWith('mo_')) : G.fuhren, saat = Math.round(o.lat * 811 + o.lon * 317) >>> 0;
  const FL = fluss({ seed: saat, dichte: STADTVERKEHR[G.name] ?? 1, art: (platz, u) => { const F = waehle(autos, u, platz >= 1.27, !SG && platz < .9); return F && art(F); } }), SW = SG ? schwarm({ seed: saat ^ 77, dichte: SG.dichte, gegen: SG.gegen, art: u => { const F = waehle(SG.fuhren, u, false, true); return F && art(F); } }) : null, NIEMAND: Moped[] = [];
  // Schein der Lampen auf dem Asphalt: vorn ein heller Kegel, hinten ein roter Fleck
  const tex = (() => { const n = 64, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = (x + .5) / n * 2 - 1, v = (y + .5) / n, breit = .34 + .62 * v, q = Math.max(0, 1 - Math.abs(u) / breit), a = q * q * Math.min(1, v * 7) * Math.max(0, 1 - v) ** 2.1 * 1.7; const w = Math.round(255 * Math.min(1, a)); d.set([w, w, w, 255], (y * n + x) * 4); } const t = new DataTexture(d, n, n); t.magFilter = t.minFilter = LinearFilter; t.needsUpdate = true; return t; })();
  const flaeche = new PlaneGeometry(1, 1); flaeche.rotateX(-Math.PI / 2); flaeche.rotateY(Math.PI); flaeche.translate(0, 0, .5); const mat = new MeshBasicMaterial({ map: tex, blending: AdditiveBlending, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), schein = new InstancedMesh(flaeche, mat, 260); schein.name = 'Verkehr-Schein'; schein.frustumCulled = false; schein.count = 0; schein.visible = false; schein.renderOrder = 3; schein.instanceMatrix.setUsage(DynamicDrawUsage); schein.setColorAt(0, new Color(1, 1, 1));
  const SCH = fahrzeugschatten();
  const WEISS = new Color('#fff0d8'), ROT = new Color('#ff1407'), c2 = new Color();
  type Zeichenbar = Pick<Fahrzeug, 'nr' | 'art' | 'x' | 'y' | 'z' | 'hx' | 'hy' | 'hz' | 'fade' | 'd' | 'kipp' | 'v' | 'quer' | 'bremst' | 'w' | 'u'>; const farbe = (f: Zeichenbar): Color => { const a = f.art as Art; return a.schmal ? new Color(MOPEDLACK[Math.floor(f.w * 7.3 % 1 * MOPEDLACK.length)]) : a.F.farben ? new Color(a.F.farben[Math.floor(f.w * 9.7 % 1 * a.F.farben.length)]) : o.lack(a.name, f.w * 5.1 % 1); };
  function licht(f: Zeichenbar, staerke: number) { const a = f.art as Art, S = a.S, L = FAHRLICHT, moped = a.schmal, q = moped ? 0 : S.halb * .72, h = moped ? .86 : Math.min(.95, S.hoch * .42), rx = f.hz, rz = -f.hx, kraft = staerke * f.fade * (moped ? 2.6 : 3.2);
    const an = (s: number, vor: number, hoch: number, r: number, R: number, G2: number, B: number, k: number, dir: number) => { if (L.n >= L.max) return; const i = L.n++ * 10; L.d[i] = f.x + rx * s + f.hx * vor; L.d[i + 1] = f.y + f.hy * vor + hoch; L.d[i + 2] = f.z + rz * s + f.hz * vor; L.d[i + 3] = r; L.d[i + 4] = R; L.d[i + 5] = G2; L.d[i + 6] = B; L.d[i + 7] = k; L.d[i + 8] = f.hx * dir; L.d[i + 9] = f.hz * dir; };
    for (const s of moped ? [0] : [-q, q]) { an(s, S.vorn + .02, h, moped ? .045 : .062, 1, .95, .84, kraft, 1); an(s, -S.rueck - .02, h + (moped ? -.05 : .12), .05, 1, .035, .012, kraft * (f.v < .4 || f.bremst ? 1.5 : .75), -1); } }
  return {
    schein, schatten: SCH.mesh, mopeds: !!SG && SG.dichte > .04, gegend: G.name, fluss: FL, dazu: (id: object, N: Verkehrsnetz) => { FL.dazu(id, N); SW?.dazu(id, N, wegnamen(N)); }, fort: (id: object) => { FL.fort(id); SW?.fort(id); },
    /** Netze, die hier gebraucht werden */ braucht: () => [...autos, ...SG?.fuhren ?? []].map(f => f.name),
    /** nacht: Stärke der Lampen, 0 am Tag */
    update(dt: number, e: Vector3, blick: { x: number; z: number }, U: Omit<Umwelt, 'max' | 'weit'>, nacht: number, dichte: number) {
      const t0 = performance.now(), V = VERKEHR[tier]; FL.schritt(dt, { x: e.x, z: e.z, hx: blick.x, hz: blick.z }, { ...U, andere: SW?.da, max: Math.round(V.max * dichte * (SG && SG.dichte > .2 ? .6 : 1)), weit: V.weit }); const V2 = SCHWARM[tier]; SW?.schritt(dt, { x: e.x, z: e.z, hx: blick.x, hz: blick.z }, { ...U, wagen: FL.da, max: Math.round(V2.max * dichte), weit: V2.weit }); FAHRLICHT.n = 0; let n = 0; zahl.stehen = zahl.dreiecke = 0; const da = new Set<number>(); SCH.leer();
      for (const strom of [FL.da, SW?.da ?? NIEMAND] as readonly (readonly Zeichenbar[])[]) for (const f of strom) { da.add(f.nr); const a = f.art as Art; let b = bilder.get(f.nr); const T = strom === FL.da ? V : V2, g = a.lang > 6 ? 1.5 : 1, l = f.d < T.mittel * g ? 0 : f.d < T.fern * g ? 1 : 2; if (!b) { b = { nr: a.S.netz.addInstance(a.S.ids[l]), S: a.S, lod: l, fade: -1, c: farbe(f), rad: f.u * 6 }; bilder.set(f.nr, b); }
        if (l !== b.lod) { b.lod = l; b.S.netz.setGeometryIdAt(b.nr, b.S.ids[l]); } const nah = f.d < 2.6 + a.halb ? 0 : 1, fade = f.fade * nah;
        Z.set(f.hx, f.hy, f.hz); X.set(f.hz, -(f.kipp ?? 0), -f.hx).normalize(); /* zur Seite geneigt wie die Fahrbahn */ if (a.schmal) { /* in der Kurve lehnt sich das Moped hinein, im Stand steht es gerade */ X.y = Math.max(-.2, Math.min(.2, f.quer * .02)); X.normalize(); } Y.crossVectors(Z, X).normalize(); M.makeBasis(X, Y, Z).setPosition(f.x, f.y, f.z); b.S.netz.setMatrixAt(b.nr, M); if (f.d < SCHATTENWEIT && (!a.schmal || f.d < 30)) SCH.dazu(M, a.halb, a.S.vorn, a.S.rueck, fade);
        /* Die Räder rollen mit dem Tempo. Mehr als ein Sechzehntel je Bild sähe aus, als drehten sie rückwärts; in der Ferne sieht man es nicht */ const A = a.S.achsen, rollt = !!A && f.v > .02 && f.d < 60; if (rollt) b.rad = (b.rad + Math.min(.4, f.v * dt / A[0][2])) % (Math.PI * 2); if (rollt || fade !== b.fade) { b.fade = fade; b.S.netz.setColorAt(b.nr, v4.set(b.c.r, b.c.g, b.c.b, A ? radfarbe(fade, b.rad) : fade) as unknown as Color); } zahl.dreiecke += b.S.dreiecke[b.lod]; if (f.v < .2) zahl.stehen++;
        if (nacht > .02 && fade > .1) { licht(f, nacht * nah); if (f.d < T.schein && n < 258) { const w = a.schmal ? 2 : a.halb * 3.8, l2 = a.schmal ? 6 : 11; for (const vor of [1, -1]) { const s = vor > 0 ? a.S.vorn + .2 : -a.S.rueck - .1, lang = vor > 0 ? l2 : 2; M.makeBasis(X.set(f.hz * vor * w, 0, -f.hx * vor * w), Y.set(0, 1, 0), Z.set(f.hx * vor * lang, f.hy * vor * lang, f.hz * vor * lang)).setPosition(f.x + f.hx * s, f.y + f.hy * s + .05, f.z + f.hz * s); schein.setMatrixAt(n, M); schein.setColorAt(n, c2.copy(vor > 0 ? WEISS : ROT).multiplyScalar((vor > 0 ? .3 : f.v < .4 ? .2 : .1) * nacht * fade * Math.min(1, (T.schein - f.d) / 12))); n++; } } } }
      for (const [nr, b] of bilder) if (!da.has(nr)) { b.S.netz.deleteInstance(b.nr); bilder.delete(nr); }
      o.parkende?.(e.x, e.z, SCHATTENWEIT, SCH.dazu); SCH.fertig();
      schein.count = n; schein.visible = n > 0; if (n) { schein.instanceMatrix.needsUpdate = true; schein.instanceColor!.needsUpdate = true; } zahl.fahrzeuge = FL.da.length; zahl.mopeds = SW?.da.length ?? 0; zahl.ms += (performance.now() - t0 - zahl.ms) * .05;
    },
    /** Zeichnet dieses Netz gerade Fahrzeuge? */ nutzt(netz: BatchedMesh) { for (const b of bilder.values()) if (b.S.netz === netz) return true; return false; },
    set(p: { tier: Tier }) { tier = p.tier; }, stats: () => ({ ...zahl, ms: +zahl.ms.toFixed(2), gegend: G.name, bahnen: FL.bahnen().length }), leer() { FL.leer(); SW?.leer(); for (const b of bilder.values()) b.S.netz.deleteInstance(b.nr); bilder.clear(); FAHRLICHT.n = 0; schein.visible = SCH.mesh.visible = false; },
    dispose() { FAHRLICHT.n = 0; bilder.clear(); flaeche.dispose(); mat.dispose(); tex.dispose(); schein.dispose(); SCH.dispose(); },
  };
}
export type Verkehrsbild = ReturnType<typeof verkehrsbild>;
