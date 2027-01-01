// Prüft das Register der Wahrzeichen (models/mark/index.json) und die Beiblätter. Reine Funktionen ohne three und ohne Dateizugriff.
// Zwei Stufen: die Form (brauchbar, beiblatt) gilt auch im Betrieb, dort wird ein kaputtes Feld weggelassen oder der Eintrag übersprungen;
// die strenge Prüfung (pruefeRegister) läuft nur im Test tests/welt/markpruefung.test.ts und kennt auch Grenzen, Querverweise und unbekannte Felder.
// Wer ein neues Feld ins Register schreibt, trägt es hier ein.

type O = Record<string, unknown>;
/** null: in Ordnung, sonst was falsch ist */
type Pruef = (v: unknown) => string | null;

const kurz = (v: unknown) => (JSON.stringify(v) ?? String(v)).slice(0, 60);
const falsch = (soll: string, v: unknown) => `${soll} erwartet, ist ${kurz(v)}`;
const istObjekt = (v: unknown): v is O => !!v && typeof v === 'object' && !Array.isArray(v);

const zahl = (min = -Infinity, max = Infinity): Pruef => v => typeof v === 'number' && Number.isFinite(v) && v >= min && v <= max ? null : falsch(`Zahl ${min} bis ${max}`, v);
const text: Pruef = v => typeof v === 'string' && v.length > 0 ? null : falsch('Text', v);
const ja: Pruef = v => typeof v === 'boolean' ? null : falsch('true oder false', v);
const reihe = (p: Pruef, min = 0, max = Infinity): Pruef => v => {
  if (!Array.isArray(v) || v.length < min || v.length > max) return falsch(min === 0 && max === Infinity ? "Liste" : `Liste mit ${min}${max === min ? "" : max === Infinity ? " oder mehr" : " bis " + max} Einträgen`, v);
  for (let i = 0; i < v.length; i++) { const f = p(v[i]); if (f) return `[${i}] ${f}`; }
  return null;
};
const tupel = (...p: Pruef[]): Pruef => v => {
  if (!Array.isArray(v) || v.length !== p.length) return falsch(`${p.length} Werte`, v);
  for (let i = 0; i < p.length; i++) { const f = p[i](v[i]); if (f) return `[${i}] ${f}`; }
  return null;
};
const objekt = (pflicht: Record<string, Pruef>, frei: Record<string, Pruef> = {}): Pruef => v => {
  if (!istObjekt(v)) return falsch('Objekt', v);
  for (const [k, p] of Object.entries(pflicht)) { const f = p(v[k]); if (f) return `.${k} ${f}`; }
  for (const [k, w] of Object.entries(v)) { if (k in pflicht) continue; const p = frei[k]; if (!p) return `.${k} unbekannt`; const f = w == null ? null : p(w); if (f) return `.${k} ${f}`; }
  return null;
};

const lon = zahl(-180, 180), lat = zahl(-90, 90), punkt = tupel(lon, lat), xy = tupel(zahl(), zahl());
/** Umriss [[Länge, Breite], ...]. Zu kurze Umrisse stören den Betrieb nicht, die strenge Prüfung meldet sie (kurzeRinge) */
const ring = reihe(punkt);
const ringe = reihe(ring);
const flaeche: Pruef = v => {
  const f = objekt({ ring, hoehe: h => Array.isArray(h) ? reihe(zahl(-500, 9000))(h) : zahl(-500, 9000)(h) }, { rand: /* darf negativ sein: dann beginnt der Übergang schon innen (Tower of London) */ zahl(-100), saum: zahl(0) })(v);
  if (f) return f;
  const q = v as { ring: unknown[]; hoehe: unknown };
  return Array.isArray(q.hoehe) && q.hoehe.length !== q.ring.length ? `.hoehe hat ${q.hoehe.length} Werte, ring ${q.ring.length} Ecken` : null;
};
/** Eine Fläche oder mehrere */
const eben: Pruef = v => Array.isArray(v) ? reihe(flaeche)(v) : flaeche(v);
const enge = reihe(objekt({ a: xy, b: xy, frei: zahl(0.01, 100) }, { hoch: zahl(0.01, 500) }));
const deck = objekt({ r: zahl(0.1, 5000), h: zahl(-100, 1000) }, { profil: reihe(xy, 2) });
const bahn = objekt({ linie: reihe(tupel(lon, lat, zahl(-500, 9000)), 2), breite: zahl(0.1, 100) }, { anlauf: zahl(0) });
const mulde = objekt({ grund: reihe(punkt, 3), tiefe: zahl(0, 500) });
const stufenListe: Pruef = v => reihe(zahl(0, 2), 1, 3)(v) ?? ((v as number[]).every((x, i, l) => Number.isInteger(x) && (!i || x > l[i - 1])) ? null : falsch('aufsteigende Stufen aus 0, 1, 2', v));

/** Baugrund und Zubehör: steht im Beiblatt und wird so ins Register übernommen */
const ZUBEHOER: Record<string, Pruef> = {
  deck, deckt: reihe(text), mulde, hoehe: zahl(-500, 9000), eben, loch: ring, feld: ring, weg: ringe, eigen: ringe, bahn, enge,
  front: zahl(-360, 360), grund: ring,
};
/** Ohne diese Felder lässt sich ein Eintrag nicht aufstellen */
const PFLICHT: Record<string, Pruef> = { id: text, lat, lon, nord: zahl(-360, 360), r: zahl(0.01, 5000), h: /* höchster Punkt über z 0. Negativ bei Schluchten, die ganz darunter liegen (Victoriafälle) */ zahl(-500, 2000), sicht: zahl(1, 100000), stufen: stufenListe, dreiecke: reihe(zahl(0), 1, 3) };
const FREI: Record<string, Pruef> = { wie: text, name: text, mitte: xy, bytes: reihe(zahl(1), 1, 3), bytes_k: reihe(zahl(1), 1, 3), ...ZUBEHOER };
/** Bautypen (models/typ) */
const TYP_PFLICHT: Record<string, Pruef> = { id: text, r: zahl(0.01, 5000), h: zahl(0, 2000), stufen: stufenListe, dreiecke: reihe(zahl(0), 1, 3) };
const TYP_FREI: Record<string, Pruef> = { b: zahl(0), t: zahl(0), enge, bytes: reihe(zahl(1), 1, 3), bytes_k: reihe(zahl(1), 1, 3) };

const STUFE = objekt({ i: zahl(0, 2), glb: v => typeof v === 'string' && /^[\w.-]+\.glb$/.test(v) ? null : falsch('Name einer .glb', v), mats: reihe(text) }, { dreiecke: zahl(0), px: zahl(1), ecken: zahl(0), bytes: zahl(1), bytes_k: zahl(1) });
/** Die Arten von Gittern, die der Shader kennt (GITTER in worldmark.ts). Eine andere Art macht das Teil unsichtbar */
export const GITTERARTEN = [1, 2, 3, 4, 5];
/** Jedes Feld hier landet im Shader oder im Material (worldmark.ts, material) */
const STOFF = objekt({ breite: zahl(0.001), rau: zahl(0, 1), nk: zahl(0, 20) }, {
  glas: zahl(0, 1), gitter: tupel(zahl(1, 99), zahl(), zahl(), zahl()), kachel: text, mittel: tupel(zahl(1e-4), zahl(1e-4), zahl(1e-4)),
  einfarbig: ja, bild: ja, reihen: reihe(zahl(0, 1), 2), steine: reihe(tupel(zahl(), zahl(), zahl(), zahl()), 1), saum: tupel(zahl(), zahl()), streu: ja, lose: v => v === 1 || v === 2 ? null : falsch('1 oder 2', v),
});
const stoffe: Pruef = v => { if (!istObjekt(v)) return falsch('Objekt', v); for (const [k, m] of Object.entries(v)) { const f = STOFF(m); if (f) return `.${k}${f}`; } return null; };
const BLATT_PFLICHT: Record<string, Pruef> = { stufen: reihe(STUFE, 1), mats: stoffe };
const BLATT_FREI: Record<string, Pruef> = { licht: tupel(zahl(0, 20), zahl(0, 20), zahl(0, 20)), orm: ja };

/** Im Betrieb: Fehlt ein Pflichtfeld oder ist es kaputt, kommt null zurück. Ein kaputtes anderes Feld wird weggelassen. Unbekannte Felder stören nicht */
function sieb<T>(o: unknown, pflicht: Record<string, Pruef>, frei: Record<string, Pruef>, was: string, melde: (s: string) => void): T | null {
  const wer = istObjekt(o) && typeof o.id === 'string' ? o.id : kurz(o);
  if (!istObjekt(o)) { melde(`${was} ${wer} übersprungen: kein Objekt`); return null; }
  for (const [k, p] of Object.entries(pflicht)) { const f = p(o[k]); if (f) { melde(`${was} ${wer} übersprungen: ${k} ${f}`); return null; } }
  if ('dreiecke' in pflicht && (o.dreiecke as unknown[]).length !== (o.stufen as unknown[]).length) { melde(`${was} ${wer} übersprungen: dreiecke und stufen sind verschieden lang`); return null; }
  const r: O = { ...o };
  for (const [k, p] of Object.entries(frei)) { if (r[k] == null) { delete r[k]; continue; } const f = p(r[k]); if (f) { melde(`${was} ${wer}: ${k} weggelassen, ${f}`); delete r[k]; } }
  return r as T;
}
const siebeListe = <T>(l: unknown, pflicht: Record<string, Pruef>, frei: Record<string, Pruef>, was: string, melde: (s: string) => void): T[] => {
  if (!Array.isArray(l)) { melde(`${was}: Das Verzeichnis ist keine Liste`); return []; }
  return l.flatMap(e => { const q = sieb<T>(e, pflicht, frei, was, melde); return q ? [q] : []; });
};
const warnen = (s: string) => console.warn(s);
export const brauchbar = <T>(l: unknown, melde = warnen) => siebeListe<T>(l, PFLICHT, FREI, 'Wahrzeichen', melde);
export const brauchbareTypen = <T>(l: unknown, melde = warnen) => siebeListe<T>(l, TYP_PFLICHT, TYP_FREI, 'Bautyp', melde);
/** Beiblatt im Betrieb. Wirft, wenn Stufen oder Stoffe kaputt sind: dann fällt nur dieses Modell aus */
export function beiblatt<T>(s: unknown, id: string, melde = warnen): T {
  if (!istObjekt(s)) throw new Error('Beiblatt kaputt: ' + id);
  for (const [k, p] of Object.entries(BLATT_PFLICHT)) { const f = p(s[k]); if (f) throw new Error(`Beiblatt ${id}: ${k} ${f}`); }
  const r: O = { ...s };
  for (const [k, p] of Object.entries(BLATT_FREI)) if (r[k] != null) { const f = p(r[k]); if (f) { melde(`Beiblatt ${id}: ${k} weggelassen, ${f}`); delete r[k]; } }
  return r as T;
}

// ---------- strenge Prüfung ----------

export type Fehler = { eintrag: string; feld: string; grund: string };
export type Umgebung = {
  /** gelesenes Beiblatt je Kennung; undefined: fehlt, null: kein gültiges JSON */
  blaetter: Map<string, unknown>;
  /** gibt es die Datei? Pfad relativ zum Ordner models/mark/ */
  da: (datei: string) => boolean;
};

const BLATT_WEITER: Record<string, Pruef> = {
  id: text, name: text, art: v => v === 'mark' ? null : falsch('"mark"', v), masse: objekt({ b: zahl(0), t: zahl(0), h: /* wie h im Register */ zahl(-500), unten: zahl() }), r: zahl(0.01, 5000), mitte: xy,
  lat, lon, nord: zahl(-360, 360), sicht: zahl(1, 100000), kacheln: v => istObjekt(v) ? null : falsch('Objekt', v), quellen: v => Array.isArray(v) ? null : falsch('Liste', v),
  wikidata: text, name_lokal: text, quelle_daten: text, ...ZUBEHOER,
  /* Dasselbe Modell an anderen Stellen */ auch: reihe(objekt({ id: text, lat, lon }, { nord: zahl(-360, 360), name: text, sicht: zahl(1, 100000), ...ZUBEHOER })),
};

const meter = (la: number, lo: number, p: number[]) => Math.hypot((p[1] - la) * 110950, (p[0] - lo) * 111320 * Math.cos(la * Math.PI / 180));
/** Alle Punkte [Länge, Breite] eines Felds, egal wie tief sie stecken */
function punkte(v: unknown, o: number[][] = []): number[][] {
  if (Array.isArray(v)) { if (typeof v[0] === 'number') o.push(v as number[]); else for (const q of v) punkte(q, o); }
  else if (istObjekt(v)) punkte(v.ring ?? v.linie ?? v.grund, o);
  return o;
}

/** Umrisse mit nur einem oder zwei Punkten umschließen nichts */
function kurzeRinge(o: O, melde: (feld: string, grund: string) => void) {
  const eines = (feld: string, r: unknown) => { if (Array.isArray(r) && r.length > 0 && r.length < 3) melde(feld, `Umriss mit nur ${r.length} Punkten`); };
  for (const k of ['grund', 'loch', 'feld']) eines(k, o[k]);
  for (const k of ['weg', 'eigen']) if (Array.isArray(o[k])) for (const r of o[k] as unknown[]) eines(k, r);
  for (const q of [o.eben ?? []].flat() as O[]) eines('eben', q?.ring);
}

export function pruefeRegister(register: unknown, U: Umgebung): Fehler[] {
  const F: Fehler[] = [];
  if (!Array.isArray(register)) return [{ eintrag: 'Register', feld: '-', grund: 'keine Liste' }];
  const ids = new Map<string, O>();
  register.forEach((e, i) => {
    if (!istObjekt(e) || typeof e.id !== 'string') { F.push({ eintrag: 'Nummer ' + i, feld: 'id', grund: 'Eintrag ohne Kennung' }); return; }
    if (ids.has(e.id)) F.push({ eintrag: e.id, feld: 'id', grund: 'doppelt' });
    ids.set(e.id, e);
  });
  for (const [id, e] of ids) {
    const melde = (feld: string, grund: string) => F.push({ eintrag: id, feld, grund });
    const gut = new Set<string>();
    for (const [k, p] of Object.entries(PFLICHT)) { const f = p(e[k]); if (f) melde(k, f); else gut.add(k); }
    for (const k of ['bytes', 'bytes_k']) if (e[k] == null) melde(k, 'fehlt');
    for (const [k, v] of Object.entries(e)) {
      if (k in PFLICHT) continue;
      const p = FREI[k]; if (!p) { melde(k, 'unbekanntes Feld'); continue; }
      if (v == null) continue;
      const f = p(v); if (f) melde(k, f); else gut.add(k);
    }
    if (gut.has('stufen')) for (const k of ['dreiecke', 'bytes', 'bytes_k']) if (gut.has(k) && (e[k] as unknown[]).length !== (e.stufen as unknown[]).length) melde(k, `${(e[k] as unknown[]).length} Werte für ${(e.stufen as unknown[]).length} Stufen`);
    kurzeRinge(e, melde);
    // Umrisse liegen beim Eintrag: fängt vertauschte oder fremde Koordinaten
    if (gut.has('lat') && gut.has('lon') && gut.has('r')) for (const k of ['grund', 'weg', 'eigen', 'loch', 'feld', 'eben', 'mulde', 'bahn']) if (gut.has(k)) {
      const weit = /* lange Ketten von Baugrund entlang der Strecke sind gewollt (Kolosseum: 3 km) */ Math.max(10000, 4 * (e.r as number)), p = punkte(e[k]).find(q => meter(e.lat as number, e.lon as number, q) > weit);
      if (p) melde(k, `Punkt ${kurz(p)} liegt ${Math.round(meter(e.lat as number, e.lon as number, p))} m vom Eintrag`);
    }
    // Querverweise
    let urbild = id;
    if (gut.has('wie')) {
      urbild = e.wie as string; const u = ids.get(urbild);
      if (!u) melde('wie', `Urbild ${urbild} steht nicht im Register`); else if (u.wie != null) melde('wie', `Urbild ${urbild} ist selbst ein Zwilling`);
    }
    const blatt = U.blaetter.get(urbild);
    if (blatt === undefined) { melde(gut.has('wie') ? 'wie' : 'id', `Beiblatt ${urbild}.json fehlt`); continue; }
    if (!istObjekt(blatt) || !Array.isArray(blatt.stufen) || !istObjekt(blatt.mats) || !gut.has('stufen')) continue;  // meldet die Prüfung der Beiblätter
    (e.stufen as number[]).forEach((i, j) => {
      const L = (blatt.stufen as O[]).find(q => q?.i === i);
      if (!L) { melde('stufen', `Stufe ${i} fehlt im Beiblatt ${urbild}.json`); return; }
      if (gut.has('dreiecke') && L.dreiecke != null && L.dreiecke !== (e.dreiecke as number[])[j]) melde('dreiecke', `Stufe ${i}: Register ${(e.dreiecke as number[])[j]}, Beiblatt ${L.dreiecke}`);
    });
  }
  // Beiblätter: jedes, das im Register gebraucht wird
  for (const id of new Set([...ids.values()].map(e => typeof e.wie === 'string' ? e.wie : e.id as string))) {
    const b = U.blaetter.get(id); if (b === undefined) continue;
    const melde = (feld: string, grund: string) => F.push({ eintrag: id + '.json', feld, grund });
    if (!istObjekt(b)) { melde('-', 'kein gültiges JSON-Objekt'); continue; }
    const gut = new Set<string>();
    for (const [k, p] of Object.entries(BLATT_PFLICHT)) { const f = p(b[k]); if (f) melde(k, f); else gut.add(k); }
    for (const [k, v] of Object.entries(b)) {
      if (k in BLATT_PFLICHT) continue;
      const p = BLATT_FREI[k] ?? BLATT_WEITER[k]; if (!p) { melde(k, 'unbekanntes Feld'); continue; }
      const f = v == null ? null : p(v); if (f) melde(k, f);
    }
    kurzeRinge(b, melde);
    if (gut.has('mats')) for (const [n, m] of Object.entries(b.mats as Record<string, { gitter?: number[] }>)) if (m.gitter && !GITTERARTEN.includes(m.gitter[0])) melde(`mats.${n}.gitter`, `Art ${m.gitter[0]} kennt der Shader nicht, das Teil wäre unsichtbar`);
    if (b.id !== id) melde('id', `steht ${kurz(b.id)}, die Datei heißt ${id}.json`);
    if (!gut.has('stufen') || !gut.has('mats')) continue;
    const mats = b.mats as Record<string, { kachel?: string; mittel?: unknown }>;
    for (const L of b.stufen as { glb: string; mats: string[] }[]) {
      const stamm = L.glb.replace('.glb', '');
      for (const d of [L.glb, ...['_c', '_c_k', '_n', '_n_k', ...(b.orm ? ['_orm', '_orm_k'] : [])].map(k => stamm + k + '.webp')]) if (!U.da(d)) melde('stufen', `Datei ${d} fehlt`);
      for (const n of L.mats) { const k = mats[n]?.kachel; if (k) for (const q of ['_c', '_c_k', '_n', '_n_k']) if (!U.da('kachel/' + k + q + '.webp')) melde(`mats.${n}.kachel`, `kachel/${k}${q}.webp fehlt`); }
    }
  }
  return F;
}
