// Bindet das Leben (Menschen und Boote) an die laufende Welt: nimmt die Streifen der Kacheln entgegen, sagt den Menschen, wo gleich ein Läufer oder Radfahrer kommt, und zeichnet
import { Group, Vector3, type Camera, type Object3D } from 'three';
import { finder, pose, roadOf, type Path } from './worldgeo';
import { life, type Fahrer } from './worldlife';
import { ABSTAND, type Lebensnetz } from './worldleben';
import { blicklinie, tierPlatz, verdeckung } from './worldlebengang';
import type { Moebelsatz } from './strassenmoebel';
import { farbe, moebelbild } from './strassenmoebelbild';
import { verkehrsbild } from './worldverkehrbild';
import type { Verkehrsnetz } from './worldverkehr';
import { zebrabild } from './worldverkehrzebra';
import type { Tier } from './worldtier';

/** Eine Kachel der Welt, soweit sie hier zählt. halt: neue Fassung, die noch auf den Tausch wartet und nicht zu sehen ist */
export type Lebenskachel = { state: string; halt?: unknown; gone?: boolean; /** so viele nahe Hausgruppen fehlen noch */ nah?: number; free: (() => void)[] };
export type Lebensfigur = { d: number; side: number; v: number; /** die eigene Figur, der die Kamera folgt */ ich?: boolean; /** Tier an der Leine, siehe begleiter.ts: platz ist, was es gerade auf dem Weg belegt */ pet?: { readonly tier: { art: string }; readonly platz: { voraus: number; seite: number; halb: number; lang: number } | null } | null };
/** Die weidenden und stehenden Tiere aus worldtiere.ts, soweit die Menschen sie beachten */
export type Herde = { orte(): readonly { x: number; y: number; z: number; r: number }[]; fuehrer(): readonly { x: number; z: number; yaw: number; station: number }[] };
export type Lebensweltwahl = { tier: Tier; /** Nummer aus worldstyle.ts */ style: number; lat: number; lon: number; /** Meter über dem Meer */ hoehe: number; /** Wetter aus worldsky.ts: bei Abendlicht ist weniger los */ wetter: string; path: Path; bike: boolean; aniso?: number; /** Übersetzt die Programme, ehe etwas zu sehen ist */ bauen?(o: Object3D): Promise<unknown> };

export function lebenswelt(o: Lebensweltwahl) {
  let haus: ((x: number, z: number) => number) | null = null; const zu = verdeckung((x, z) => haus!(x, z) > 2.5);
  const find = finder(o.path), P = o.path, L = life({ verdeckt: (a, b, c, d, g) => !!haus && zu(a, b, c, d, g), tier: o.tier, style: o.style, lat: o.lat, lon: o.lon, hoehe: o.hoehe, /* Die Welt zeigt immer Tageslicht, also ist auch so viel los wie am Tag */ time: o.wetter === 'gold' ? 18.5 : 14, seed: Math.round(o.lat * 997 + o.lon * 499) >>> 0, anisotropy: o.aniso, strecke: (x, z) => find(x, z, 9)?.dist ?? 99, band: roadOf(o.bike ? 'bike' : 'run').half + ABSTAND });
  /** So weit neben der Wegmitte reicht das breiteste Tier: dort steht kein Möbel */ let tierRand = 0;
  const MB = moebelbild({ tier: o.tier, stil: o.style, aniso: o.aniso, strecke: (x, z) => find(x, z, 7)?.dist ?? 9 }), group = new Group(), sitze: Lebenskachel[] = []; group.name = 'Leben'; group.add(L.group, MB.group);
  /** Fahrende Autos, Busse, Mopeds */ const VB = verkehrsbild({ tier: o.tier, stil: o.style, lat: o.lat, lon: o.lon, stueck: n => MB.stueck(n), lack: (n, u) => farbe((/^(auto_|transporter|kei)/.test(n) ? n : 'auto_kombi') as Parameters<typeof farbe>[0], o.style, u), parkende: MB.parkende }), wartetV: [Lebenskachel, Verkehrsnetz][] = []; let buecher = -1; const blickt = new Vector3(); group.add(VB.schein, VB.schatten); L.wagen(VB.fluss.da); const ZB = zebrabild(); group.add(ZB.mesh); const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion:reduce)').matches;
  const wartet: [Lebenskachel, Lebensnetz][] = [], fahrer: Fahrer[] = [], /* mindestens 1,2 m bleiben zwischen der Linie der Figur und jedem Menschen */ platz = o.bike ? 1.25 : 1.2; let herde: Herde | null = null, tritt: (x: number, z: number) => number = () => 0, herdetakt = 0, tier = o.tier, ax = NaN, az = NaN, takt = 0, laedt = true, tot = false;
  L.group.visible = false; L.group.matrixAutoUpdate = false;
  void L.ready.then(() => tot ? undefined : o.bauen?.(L.group)).catch(() => { /* dann übersetzt das erste Bild */ }).then(() => { laedt = false; L.group.visible = true; });
  MB.group.visible = false; let bauteMoebel = false; void MB.ready.then(() => tot ? undefined : o.bauen?.(MB.group)).catch(() => { /* dann übersetzt das erste Bild */ }).then(() => { bauteMoebel = true; MB.group.visible = true; });
  /** Die Linie, die eine Figur nimmt: ab der Kamera hinter ihr bis einige Sekunden voraus */
  const linie = (f: Lebensfigur, n: number): Fahrer => { const spur: number[] = [], bis = Math.min(o.bike ? 46 : 28, 10 + f.v * 6), h = o.bike ? 2 : 1, an = (d: number) => { const q = pose(P, Math.max(0, Math.min(P.total, d))); return [q.x - q.hz * f.side, q.z + q.hx * f.side]; }; for (let k = -6; k <= bis; k += h) spur.push(...an(f.d + k)); const [x, z] = an(f.d); return { spur, platz, x, z, v: f.v, dicht: o.bike ? 25 : 13.5 }; };
  /** Dasselbe für das Tier an der Leine: von hinter dem Schwanz bis einige Sekunden voraus */
  const tierlinie = (f: Lebensfigur, t: NonNullable<Lebensfigur['pet']>, b: { voraus: number; seite: number; halb: number; lang: number }): Fahrer => { const spur: number[] = [], bis = Math.min(o.bike ? 46 : 18, 7 + f.v * 4), an = (d: number) => { const q = pose(P, Math.max(0, Math.min(P.total, d))); return [q.x - q.hz * b.seite, q.z + q.hx * b.seite]; }; for (let k = b.voraus - b.lang - .8; k <= Math.max(bis, b.voraus + b.lang + 1); k += 1) spur.push(...an(f.d + k)); const [x, z] = an(f.d + b.voraus); return { spur, platz: tierPlatz(t.tier.art, b.halb), x, z, dicht: o.bike ? 25 : 13.5, tier: true }; };
  return {
    group,
    /** Kachel ist da: ihre Streifen gelten, sobald sie zu sehen ist, und verschwinden mit ihr */
    kachel(c: Lebenskachel, n?: Lebensnetz | null, m?: Moebelsatz | null, v?: Verkehrsnetz | null) { MB.kachel(c, m); if (v && (v.spuren.length || v.straenge.length || v.ueberwege.length)) { wartetV.push([c, v]); c.free.push(() => { const i = wartetV.findIndex(q => q[0] === c); if (i >= 0) wartetV.splice(i, 1); else { VB.fort(c); ZB.fort(c); L.wegeFort(c); } }); } if (!n || !(n.streifen.length || n.wasserlinien.length || n.boote.length)) return; wartet.push([c, n]); c.free.push(() => { const i = wartet.findIndex(q => q[0] === c); if (i >= 0) wartet.splice(i, 1); else L.fort(c); const k = sitze.indexOf(c); if (k >= 0) sitze.splice(k, 1); }); },
    /** Türen eben gebauter Häuser, siehe strassenmoebelbild.ts */ tueren(l?: Float32Array | null) { MB.tueren(l); if (!l) return; const t: number[] = []; for (let i = 0; i + 7 < l.length; i += 8) if (l[i + 4]) t.push(l[i], l[i + 1]); L.tueren(t); },
    /** Tiere, um die man herumgeht, und wer neben ihnen steht. boden: Höhe unter den Füßen */ tiere(h: Herde, boden: (x: number, z: number) => number, /** Höhe des Hauses an einer Stelle, 0 ohne Haus */ haeuser?: (x: number, z: number) => number) { herde = h; tritt = boden; haus = haeuser ?? null; },
    /** Menschen an festen Stellen einer schon sichtbaren Kachel, etwa neben einem Tier: je fünf Zahlen x, y, z, Blickrichtung, Art (0 steht, 1 sitzt, 2 redet) */ fest(c: Lebenskachel, l: Float32Array) { if (!laedt) L.fest(c, l); },
    /** Jedes Bild, nach Figuren und Kamera */
    update(dt: number, cam: Camera, figuren: Iterable<Lebensfigur>, hoehePx = 900, /** Tageszeit, siehe worldnacht.ts */ zeit: { nacht: number; lampen: number } = { nacht: 0, lampen: 0 }) {
      if (MB.group.visible) MB.update(dt, cam, hoehePx, tierRand);
      if (laedt || !L.group.visible /* Prüfhilfe data-ohne="leben" */) return; for (let i = wartet.length - 1; i >= 0; i--) { const [c, n] = wartet[i]; if (c.halt || c.state !== 'ok') continue; wartet.splice(i, 1); L.dazu(c, n); sitze.push(c); }
      for (let i = sitze.length - 1; i >= 0; i--) if (!MB.laedt() && !((sitze[i].nah ?? 0) > 0)) { const [c] = sitze.splice(i, 1), l = MB.sitze(c); if (l.length && tier > 0 /* Sitzende gibt es nur als Figur, nicht als Bild */) L.fest(c, Float32Array.from(l)); }
      const e = cam.position; if (!(Math.hypot(e.x - ax, e.z - az) < 8)) takt = 0; /* Sprung an eine andere Stelle: Die freien Linien gelten sofort dort */ ax = e.x; az = e.z;
      if ((takt -= dt) <= 0) { takt = .08; fahrer.length = 0; let ich: Lebensfigur | null = null; /* Die Welt gibt figs.values() her, und das lässt sich nur einmal durchlaufen. Ohne die Liste kam die Linie des Läufers nie bei Menschen und Mopeds an */ const wir = [...figuren]; for (const f of wir) if (!ich || f.ich) ich = f; if (ich) { const q = pose(P, Math.max(0, Math.min(P.total, ich.d))), b = blicklinie(e.x, e.y, e.z, q.x - q.hz * ich.side, q.y, q.z + q.hx * ich.side); if (b) fahrer.push(b); } for (const f of wir) { const q = pose(P, Math.min(P.total, f.d)); if (Math.hypot(q.x - e.x, q.z - e.z) < 160 && fahrer.length < 13) { fahrer.push(linie(f, f === ich ? 0 : 1)); const b = f.pet?.platz; if (f.pet && b) { fahrer.push(tierlinie(f, f.pet, b)); tierRand = Math.max(tierRand, Math.abs(b.seite) + b.halb + .3); } } } }
      if (herde && (herdetakt -= dt) <= 0) { herdetakt = .5; L.herde(herde.orte(), herde.fuehrer().map(f => ({ x: f.x, y: tritt(f.x, f.z), z: f.z, yaw: f.yaw, nr: f.station }))); }
      for (let i = wartetV.length - 1; i >= 0; i--) { const [c, v] = wartetV[i]; if (c.halt || c.state !== 'ok') continue; wartetV.splice(i, 1); VB.dazu(c, v); ZB.dazu(c, v); L.wege(c, v); } ZB.update(tier < 2);
      /* dieselbe Uhr wie die Ampeln in worldreklamebild.ts */ const uhr = still ? 3 : performance.now() / 1000 % 79200; L.update(dt, cam, fahrer, uhr, zeit.nacht);
      if (bauteMoebel && MB.group.visible) { /* Mopeds liegen in einem eigenen, großen Buch: sparsam nur dort, wo sie das Straßenbild ausmachen */ if (buecher !== tier) { buecher = tier; MB.fremde(VB.mopeds || tier > 0 && VB.braucht().some(n => n.startsWith('mo_')) ? ['verkehr', 'moped'] : ['verkehr'], VB.nutzt); }
        cam.getWorldDirection(blickt); const bl = Math.hypot(blickt.x, blickt.z) || 1; VB.update(dt, e, { x: blickt.x / bl, z: blickt.z / bl }, { uhr, sichtbar: (x, z) => { const dx = x - e.x, dz = z - e.z, d = Math.hypot(dx, dz); return d < 6 || (dx * blickt.x + dz * blickt.z) / (d * bl) > .5 && !(haus && zu(e.x, e.z, x, z, 2)); }, laeufer: fahrer, menschen: L.orte.d, menschenzahl: L.orte.n, belegt: L.belegt }, zeit.lampen, 1 - .25 * zeit.nacht); }
    },
    set(p: { tier: Tier }) { tier = p.tier; L.set(p); MB.set(p); VB.set(p); }, laedt: () => laedt || !bauteMoebel, stats: () => ({ ...L.stats(), moebel: MB.stats(), verkehr: VB.stats() }), dispose() { tot = true; VB.dispose(); ZB.dispose(); L.dispose(); MB.dispose(); },
    /** Prüfhilfe: data-ohne="leben" oder "möbel" */ zeige(ohne: string) { L.group.visible = !laedt && !ohne.includes('leben'); MB.group.visible = bauteMoebel && !ohne.includes('möbel'); if (!MB.group.visible) VB.schein.visible = VB.schatten.visible = ZB.mesh.visible = false; },
  };
}
