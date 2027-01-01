// Weidetiere der 3D-Welt: Herden auf Weiden und kleine Gruppen am Wegrand, je nach Gegend und Meereshöhe. Lamas und Alpakas nur dort, wo sie wirklich leben: in den Anden ab etwa 2.250 m, dort auch die Trockenmauern der Hirten.
// Gilt für jede Strecke, auch für hochgeladene, weil nur Lage und Höhe zählen. Die Welt liefert Funktionen (Boden, freie Stellen, Weide), mehr braucht es nicht.
// Dieselbe Stelle der Strecke bringt immer dieselben Tiere. Kein Tier steht auf der eigenen Strecke, einzelne queren sie nur, wenn niemand in der Nähe ist.
import { BufferAttribute, BufferGeometry, Group, InstancedMesh, Matrix4, MeshBasicMaterial, Vector3 } from 'three';
import { ladeTier, type Art, type Herde, type HerdenTier } from './tiere/tiere.ts';
import type { Zustand } from './tiere/tierleib';
import { anMauer, mauern, mauerPlan, type Stein } from './tiere/weidemauer.ts';
import type { Tier as Stufe } from './worldtier';
import { weidekarteImBrowser } from './tiere/weidekarte.ts';
import { festeLamas, type Fest } from './worldlama.ts';
import { HAUS_AB, istStadt, peruBolivien, weideErlaubt, type Umfeld } from './tiere/weideland.ts';

/** Westrand und Ostrand des Andenhochlands je Breitengrad (dazwischen wird gemittelt). Nur wo Lamas gehalten werden: Ecuador, Peru, Bolivien, Nordchile, Nordwest-Argentinien */
const ANDEN: [number, number, number][] = [[1, -78.9, -77.3], [-2, -79.4, -78.0], [-5, -80.0, -78.2], [-8, -78.9, -76.0], [-11, -77.0, -74.2], [-13, -76.2, -71.0], [-15, -74.6, -68.3], [-17, -72.2, -66.0], [-20, -69.9, -64.6], [-23, -69.3, -64.3], [-26, -69.4, -65.4], [-28.5, -70.0, -66.8]];
export function inAnden(lat: number, lon: number): boolean { if (lat > ANDEN[0][0] || lat < ANDEN[ANDEN.length - 1][0]) return false; let i = 1; while (ANDEN[i][0] > lat) i++; const [a, w0, e0] = ANDEN[i - 1], [b, w1, e1] = ANDEN[i], f = (a - lat) / (a - b); return lon >= w0 + (w1 - w0) * f && lon <= e0 + (e1 - e0) * f; }
/** Untergrenze für Lamas in m über dem Meer */
export const LAMA_AB = 2250, ALPAKA_AB = 3200;
const drin = (lat: number, lon: number, s: number, n: number, w: number, e: number) => lat >= s && lat <= n && lon >= w && lon <= e;
/** Welche Weidetiere an einem Ort leben, mit Gewicht. nn: Meter über dem Meer */
export function tiereDort(lat: number, lon: number, nn: number): { art: Art; w: number }[] {
  if (inAnden(lat, lon)) return nn < LAMA_AB ? [] : nn < ALPAKA_AB ? [{ art: 'lama', w: 1 }] : [{ art: 'lama', w: 1 }, { art: 'alpaka', w: .8 }];
  if (drin(lat, lon, 26, 38, 72, 104) && nn >= 3000) return [{ art: 'yak', w: 1 }, { art: 'ziege', w: .3 }];
  if (drin(lat, lon, 26, 38, 72, 104) && nn >= 1000) return [{ art: 'ziege', w: 1 }, { art: 'kuh', w: .4 }];
  if (drin(lat, lon, 12, 36, -17.5, 60) && !drin(lat, lon, 35, 36, -7, 0)) return [{ art: 'dromedar', w: 1 }, { art: 'ziege', w: .5 }, { art: 'esel', w: .2 }];
  if (drin(lat, lon, 63, 67, -25, -13)) return [{ art: 'pferd', w: 1 }, { art: 'schaf', w: .8 }];
  if (drin(lat, lon, 49.8, 61, -11, 2)) return [{ art: 'schaf', w: 1 }, { art: 'kuh', w: .4 }];
  if (drin(lat, lon, -48, -34, 166, 179)) return [{ art: 'schaf', w: 1 }, { art: 'kuh', w: .3 }];
  if (drin(lat, lon, 45.2, 48, 5.5, 16) && nn >= 550) return [{ art: 'kuh', w: 1 }, { art: 'ziege', w: .25 }, { art: 'schaf', w: .25 }];
  if (drin(lat, lon, 44, 45.2, 5.6, 8) && nn >= 900) return [{ art: 'kuh', w: 1 }, { art: 'schaf', w: .7 }, { art: 'ziege', w: .3 }]; // Westalpen südlich von Grenoble
  if ((drin(lat, lon, 42.3, 43.3, -2, 3) || drin(lat, lon, 42.7, 43.8, -9, -2)) && nn >= 400) return [{ art: 'kuh', w: 1 }, { art: 'schaf', w: .8 }, { art: 'pferd', w: .3 }]; // Pyrenäen und Kantabrien
  if (drin(lat, lon, 35, 45.2, -10, 30)) return [{ art: 'ziege', w: 1 }, { art: 'schaf', w: .8 }, { art: 'esel', w: .25 }];
  if (drin(lat, lon, 45.2, 62, -5, 32)) return [{ art: 'kuh', w: 1 }, { art: 'schaf', w: .5 }, { art: 'pferd', w: .4 }];
  if (drin(lat, lon, 25, 55, -125, -65) || drin(lat, lon, -40, -28, -65, -50)) return [{ art: 'kuh', w: 1 }, { art: 'pferd', w: .4 }];
  return [];
}

/** Welche Farben und Rassen einer Art in der Gegend üblich sind (Namen der Varianten im Modell). Leer: alle nach ihrer Häufigkeit */
export function sorteDort(art: Art, lat: number, lon: number): readonly string[] {
  const alpen = drin(lat, lon, 45.2, 48, 5.5, 16) || drin(lat, lon, 44, 45.2, 5.6, 8), nordspanien = drin(lat, lon, 42.3, 43.8, -9, 3), britisch = drin(lat, lon, 49.8, 61, -11, 2), sued = lat < 45.2 && drin(lat, lon, 26, 45.2, -10, 104);
  if (art === 'kuh') return alpen ? ['braunvieh', 'braunvieh', 'grauvieh', 'fleckvieh', 'fleckvieh'] : nordspanien ? ['braunvieh', 'rot', 'rot'] : drin(lat, lon, 48, 50.2, 5.5, 16) ? ['fleckvieh', 'fleckvieh', 'rotbunt', 'schwarzbunt'] : britisch ? ['schwarzbunt', 'rot', 'schwarz', 'schwarz'] : drin(lat, lon, 50.2, 62, -5, 32) ? ['schwarzbunt', 'schwarzbunt', 'rotbunt', 'rot'] : drin(lat, lon, 26, 38, 72, 104) ? ['schwarz', 'rot', 'grauvieh'] : drin(lat, lon, 25, 55, -125, -65) ? ['schwarz', 'rot', 'schwarzbunt'] : [];
  if (art === 'schaf') return britisch ? ['swaledale', 'swaledale', 'schwarzkopf', 'weiss'] : alpen ? ['bergschaf', 'bergschaf', 'weiss', 'braun'] : drin(lat, lon, 63, 67, -25, -13) ? ['weiss', 'weiss', 'braun'] : drin(lat, lon, -48, -34, 166, 179) ? ['weiss'] : sued ? ['weiss', 'bergschaf', 'braun'] : ['weiss', 'weiss', 'schwarzkopf', 'bergschaf'];
  return [];
}

/** Was jede Stufe zeigt: höchstens so viele Tiere, bis in diese Entfernung */
export const WEIDE: Record<Stufe, { tiere: number; weit: number }> = { 0: { tiere: 6, weit: 70 }, 1: { tiere: 12, weit: 120 }, 2: { tiere: 24, weit: 180 }, 3: { tiere: 38, weit: 260 } };
export type WeideOpts = {
  tier: Stufe; lat: number; lon: number; seed?: number;
  /** Ist das Gelände an dieser Stelle schon geladen? Vorher wird dort nichts entschieden */ bereit?: (x: number, z: number) => boolean;
  /** Geländehöhe in der Welt */ boden: (x: number, z: number) => number;
  /** Meter über dem Meer an dieser Stelle (Vorgabe: boden) */ nn?: (x: number, z: number) => number;
  /** Ist im Umkreis r alles frei: kein Haus, kein Wasser, keine Fahrbahn, keine Mauer, kein Baumstamm? */ frei: (x: number, z: number, r: number) => boolean;
  /** Wie sehr die Stelle Weide ist, 0 (Stadt, Wald) bis 1 (Wiese, Hochland). Vorgabe 1 */ weide?: (x: number, z: number) => number;
  /** Wie die Karte die Gegend zeigt: Stadt, Park, Flusswiese (weideland.ts). null: die Karte fehlt, dort stehen keine Tiere. undefined: noch nicht geladen, später noch einmal fragen. Vorgabe in weidetiere: die echte Karte. Mit eigener Auswahl (arten) entscheidet nur weide */ umfeld?: (x: number, z: number) => Umfeld | null | undefined;
  /** Darf ab und zu ein Tier langsam über den Weg gehen? Vorgabe nein: Tiere bleiben neben Straßen und Wegen */ queren?: boolean;
  /** Andere Auswahl als nach der Karte, z. B. zum Testen */ arten?: { art: Art; w: number }[];
};
type Tierchen = HerdenTier & { /** Hörner und Ohrmarken der Rasse, bleiben beim Tier */ eigen: string[]; art: Art; station: number; hx: number; hz: number; r: number; tx: number; tz: number; v: number; ziel: number; tun: Zustand; t: number; rand: boolean; /** steht in der Stadt: bleibt stehen, schaut nur */ still: boolean; quer: boolean; warte: number; dt: number; gr: number; weg: boolean; /** fester Platz auf einer Terrasse: Höhe in der Welt */ fest?: number };
/** Eine Stelle, an der Tiere stehen. fuehrer: hier steht in der Stadt ein Mensch dabei, mit Blick entlang yaw */
export type Platz = { fuehrer?: { x: number; z: number; yaw: number }; art: Art; rand: boolean; quer: boolean; /** Trockenmauer der Hirten bei dieser Herde */ mauer: Stein[]; tiere: { x: number; z: number; yaw: number; gr: number; seed: number; tun: Zustand; /** fester Platz: Höhe in der Welt */ fest?: number }[] };
const wurf = (s: number) => { let a = (s * 2654435761) >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const wrap = (a: number) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), LAENGE: Partial<Record<Art, number>> = { lama: 1.5, alpaka: 1.2, schaf: 1.2, ziege: 1.1, kuh: 2.4, yak: 2.4, dromedar: 3, pferd: 2.3, esel: 1.8 };
const STATION = 46, STADTRAND = .42;

/** Tiere an einer Station der Strecke aussuchen: reine Rechnung, immer gleich für gleiche Eingaben */
export function platz(o: WeideOpts, i: number, s: { x: number; z: number; tx: number; tz: number }, half: number, abstand: (x: number, z: number) => number): Platz | null {
  const rnd = wurf(i * 7919 + (o.seed ?? 1) * 104729 + 13), nnAt = o.nn ?? o.boden, hochland = peruBolivien(o.lat, o.lon), da = (x: number, z: number, art: string) => !o.umfeld || weideErlaubt(o.umfeld(x, z) ?? null, art, hochland), liste = (o.arten ?? tiereDort(o.lat, o.lon, nnAt(s.x, s.z))).filter(a => hochland || a.art === 'schaf' || da(s.x, s.z, a.art)); if (!liste.length) return null; // Am Stadtrand in Peru und Bolivien stehen Tiere nur an einem Teil der Stellen
  if (hochland && o.umfeld && wurf(i * 5231 + 7)() > STADTRAND) { const u = o.umfeld(s.x, s.z); if (u && istStadt(u)) return null; } const anden = liste.some(a => a.art === 'lama');
  let sum = 0; for (const a of liste) sum += a.w; let r = rnd() * sum, k = 0; while (k < liste.length - 1 && (r -= liste[k].w) > 0) k++; const art = liste[k].art, L = LAENGE[art] ?? 1.6, wahl = rnd();
  const rand = wahl < (anden ? .50 : .14), herde = !rand && wahl < (anden ? .88 : .46); if (!rand && !herde) return null; const quer = rand && rnd() < .22 && !!o.queren, n = rand ? 1 + Math.floor(rnd() * 3) : 5 + Math.floor(rnd() * 13), out: Platz = { art, rand, quer, mauer: [], tiere: [] }, mitMauer = herde && anden && i % 2 === 0 && rnd() < .62;
  for (let versuch = 0; versuch < 7 && out.tiere.length < (rand ? 1 : 4); versuch++) { out.tiere.length = 0; const seite = rnd() < .5 ? -1 : 1, ab = rand ? half + L * .5 + .7 + rnd() * 2.6 : half + 7 + rnd() ** 1.7 * 46, vor = (rnd() - .5) * STATION * .8, cx = s.x + s.tz * seite * ab + s.tx * vor, cz = s.z - s.tx * seite * ab + s.tz * vor;
    if (herde && (o.weide?.(cx, cz) ?? 1) < .5 || !da(cx, cz, art)) continue; const spanne = rand ? 2.4 : 3 + Math.sqrt(n) * L * 1.15, blick = rnd() * 6.283;
    // Hirtenmauer: ein Pferch neben der Herde oder eine Feldmauer dahinter, auf der vom Weg abgewandten Seite
    if (mitMauer) { const pferch = rnd() < .45, weg = pferch ? spanne * .55 + 6 : spanne * .8 + 3 + rnd() * 4, laengs = pferch ? (rnd() - .5) * 14 : (rnd() - .5) * 6; out.mauer = mauerPlan({ boden: o.boden, frei: o.frei, abstand, half }, cx + s.tz * seite * weg + s.tx * laengs, cz - s.tx * seite * weg + s.tz * laengs, s.tx, s.tz, pferch, rnd); }
    for (let q = 0; q < n * 5 && out.tiere.length < n; q++) { const w = rnd() * 6.283, d = Math.sqrt(rnd()) * spanne, x = cx + Math.cos(w) * d * (rand ? .4 : 1.3), z = cz + Math.sin(w) * d, gr = .9 + rnd() * .16, junges = !rand && rnd() < .12;
      if (abstand(x, z) < half + L * .5 + .45 || out.tiere.some(t => Math.hypot(t.x - x, t.z - z) < L * 1.25) || !o.frei(x, z, L * .55) || anMauer(out.mauer, x, z, L * .55) || (herde && (o.weide?.(x, z) ?? 1) < .35) || !da(x, z, art)) continue;
      if (nnAt(x, z) < (art === 'lama' ? LAMA_AB : art === 'alpaka' ? ALPAKA_AB : -500) && !o.arten) continue; const h = L * .5, gx = (o.boden(x + h, z) - o.boden(x - h, z)) / (2 * h), gz = (o.boden(x, z + h) - o.boden(x, z - h)) / (2 * h), steil = Math.hypot(gx, gz); if (steil > .55) continue;
      const u = rnd(), yaw = steil > .15 ? Math.atan2(gz, -gx) + (rnd() < .5 ? Math.PI : 0) + (rnd() - .5) * .8 : rand ? Math.atan2(s.tx, s.tz) + (rnd() < .5 ? 0 : Math.PI) + (rnd() - .5) * 1.6 : blick + (rnd() - .5) * 2.4; // am Hang stehen Tiere quer
      out.tiere.push({ x, z, yaw, gr: junges ? gr * .66 : gr, seed: i * 31 + q, tun: u < .56 ? 'Grasen' : u < .74 && steil < .14 && !rand ? 'Liegen' : u < .88 ? 'Umsehen' : 'Stehen' }); } }
  return out.tiere.length ? out : null;
}

/** Höchstens eine Gruppe je so vielen Metern Strecke in den Orten von Peru und Bolivien */
export const STADT_AB = 400;
/** In der Altstadt von Cusco und in den Dörfern der Anden stehen einzelne Lamas und Alpakas mit Halfter und bunten Quasten am Rand von Plätzen und breiten Gassen, neben ihrem Menschen. Vom Laufweg bis zur Wand müssen es über 5 m sein, enge Gassen fallen damit weg */
export function stadtgruppe(o: WeideOpts, i: number, s: { x: number; z: number; tx: number; tz: number }, half: number, abstand: (x: number, z: number) => number): Platz | null {
  const u = o.umfeld?.(s.x, s.z), nn = (o.nn ?? o.boden)(s.x, s.z); if (!u || !peruBolivien(o.lat, o.lon) || !inAnden(o.lat, o.lon) || nn < LAMA_AB || !istStadt(u) && !u.imOrt || u.hochland && !u.imOrt && u.haus >= HAUS_AB) return null;
  const rnd = wurf(i * 6971 + (o.seed ?? 1) * 130363 + 29), art: Art = nn >= ALPAKA_AB && rnd() < .45 ? 'alpaka' : 'lama', L = LAENGE[art]!, n = rnd() < .5 ? 1 : 2, tiere: Platz['tiere'] = [];
  for (let versuch = 0; versuch < 14; versuch++) { tiere.length = 0; const seite = rnd() < .5 ? -1 : 1, ab = half + L * .5 + .6 + rnd() * 2.4, vor = (rnd() - .5) * STATION * .9, x0 = s.x + s.tz * seite * ab + s.tx * vor, z0 = s.z - s.tx * seite * ab + s.tz * vor;
    // schräg zum Weg, der Kopf eher den Leuten zugewandt; das zweite Tier neben dem ersten, der Mensch am Kopf
    const yaw = Math.atan2(-s.tz * seite, s.tx * seite) + (rnd() - .5) * 1.5, qx = Math.cos(yaw), qz = -Math.sin(yaw), frei = (x: number, z: number, r: number) => { const w = o.umfeld!(x, z); return !!w && !w.tabu && !w.wasser && abstand(x, z) >= half + r + .2 && o.frei(x, z, r); };
    for (let q = 0; q < n; q++) { const x = x0 + qx * q * 1.15, z = z0 + qz * q * 1.15; if (!frei(x, z, 1.3)) break; tiere.push({ x, z, yaw: yaw + (rnd() - .5) * .3, gr: .94 + rnd() * .1, seed: i * 31 + q, tun: rnd() < .6 ? 'Stehen' : 'Umsehen' }); }
    if (!tiere.length) continue; const wx = x0 - qx * .75 + Math.sin(yaw) * L * .38, wz = z0 - qz * .75 + Math.cos(yaw) * L * .38; if (!frei(wx, wz, .35)) continue; return { art, rand: true, quer: false, mauer: [], tiere, fuehrer: { x: wx, z: wz, yaw } }; }
  return null;
}

/** Weicher Bodenschatten für die Stufen 0 und 1, in denen die Tiere selbst keinen werfen: flache Scheibe mit Radius 1, nach außen durchsichtig */
function fleck() {
  const n = 18, ringe = [[.4, .82], [.72, .34], [1, 0]], pos = [0, 0, 0], col = [0, 0, 0, 1], idx: number[] = [];
  ringe.forEach(([r, a], k) => { for (let i = 0; i < n; i++) { const w = i / n * Math.PI * 2, h = 1 + k * n + i, j = 1 + k * n + (i + 1) % n; pos.push(Math.sin(w) * r, 0, Math.cos(w) * r); col.push(0, 0, 0, a); if (!k) idx.push(0, h, j); else idx.push(h - n, h, j - n, h, j, j - n); } });
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('color', new BufferAttribute(new Float32Array(col), 4)); g.setIndex(idx); return g;
}

/** Wo in einer Kachel Felsen aus dem Gelände ragen, in Feldern von 2 m. Die Netze selbst gibt die Welt nach dem Hochladen frei, danach kann sie niemand mehr fragen */
const FELSEN = new WeakMap<object, Set<number>>(), felsFeld = (x: number, z: number) => Math.floor(x / 2) * 1048576 + Math.floor(z / 2);
export function felsMerken(kachel: object, netze: readonly { pos: ArrayLike<number>; idx: ArrayLike<number>; zelle: number }[]) {
  const o = FELSEN.get(kachel) ?? new Set<number>(); FELSEN.set(kachel, o);
  for (const { pos: p, idx, zelle } of netze) { for (let i = 0; i < p.length; i += 3) o.add(felsFeld(p[i], p[i + 2]));
    if (zelle > 2) for (let t = 0; t < idx.length; t += 3) { const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3, n = Math.min(8, Math.ceil(Math.max(Math.hypot(p[b] - p[a], p[b + 2] - p[a + 2]), Math.hypot(p[c] - p[a], p[c + 2] - p[a + 2])) / 2)); for (let u = 0; u <= n; u++) for (let v = 0; u + v <= n; v++) o.add(felsFeld(p[a] + ((p[b] - p[a]) * u + (p[c] - p[a]) * v) / n, p[a + 2] + ((p[b + 2] - p[a + 2]) * u + (p[c + 2] - p[a + 2]) * v) / n)); } }
}
export function imFels(kachel: object, x: number, z: number, r: number): boolean { const o = FELSEN.get(kachel); if (!o?.size) return false; for (let a = Math.floor((x - r) / 2); a <= Math.floor((x + r) / 2); a++) for (let b = Math.floor((z - r) / 2); b <= Math.floor((z + r) / 2); b++) if (o.has(a * 1048576 + b)) return true; return false; }

export function weidetiere(wunsch: WeideOpts) {
  const karte = wunsch.umfeld || wunsch.arten ? null : weidekarteImBrowser(wunsch.lat, wunsch.lon), o: WeideOpts = karte ? { ...wunsch, umfeld: karte.umfeld } : wunsch;
  const group = new Group(); group.name = 'weidetiere'; let tier = o.tier, B = WEIDE[tier], tot = false, bild = 0, scan = 0; const herden = new Map<Art, Herde | null>(), alle: Tierchen[] = [], belegt = new Map<number, Platz | null>();
  let pts = new Float32Array(0), cum = new Float32Array(0), half = 1.6; const zelle = 16, netz = new Map<number, number[]>(), key = (a: number, b: number) => (a + 32768) * 65536 + b + 32768, stationen: { x: number; z: number; tx: number; tz: number }[] = [], auge = new Vector3(), S = o.seed ?? 1, rnd = wurf(S + 99);
  let feste = new Map<number, Fest[]>(); const pirca = mauern(tier); let steine: Stein[] = []; group.add(pirca.group);
  const schatten = new InstancedMesh(fleck(), new MeshBasicMaterial({ color: '#000000', vertexColors: true, transparent: true, opacity: .34, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), WEIDE[1].tiere), lage = new Matrix4(), quer = new Vector3(), hoch = new Vector3(), laengs = new Vector3();
  schatten.name = 'weide-schatten'; schatten.frustumCulled = false; schatten.renderOrder = 1; schatten.count = 0; schatten.visible = false; group.add(schatten);
  /** Legt je Tier einen Fleck auf den Boden, der Neigung nach */
  function flecken() {
    let n = 0; if (tier < 2) for (const a of alle) { if (!a.an || n >= WEIDE[1].tiere) continue; const L = a.leib, k = a.gr * Math.max(.05, a.fade), l = (LAENGE[a.art] ?? 1.6) * .62 * k, b = l * .46, s = Math.sin(L.yaw), c = Math.cos(L.yaw), B0 = a.fest === undefined ? o.boden : () => a.fest!, v = B0(L.x + s * l, L.z + c * l), z = B0(L.x - s * l, L.z - c * l), li = B0(L.x + c * b, L.z - s * b), re = B0(L.x - c * b, L.z + s * b);
      quer.set(c * b, (li - re) / 2, -s * b); laengs.set(s * l, (v - z) / 2, c * l); hoch.crossVectors(laengs, quer).normalize(); schatten.setMatrixAt(n++, lage.makeBasis(quer, hoch, laengs).setPosition(L.x, (v + z + li + re) / 4 + .025, L.z)); }
    schatten.count = n; schatten.visible = n > 0; if (n) schatten.instanceMatrix.needsUpdate = true;
  }
  /** Eigene Strecke: x, z in Metern. half: halbe Breite, die frei bleiben muss */
  function setRoute(p: ArrayLike<number>, breite = 1.6) {
    raeumen(); pts = Float32Array.from(p); half = breite; const n = pts.length >> 1; cum = new Float32Array(n); netz.clear(); stationen.length = 0; let next = STATION * .5;
    for (let i = 1; i < n; i++) { const x0 = pts[i * 2 - 2], z0 = pts[i * 2 - 1], x1 = pts[i * 2], z1 = pts[i * 2 + 1], l = Math.hypot(x1 - x0, z1 - z0); cum[i] = cum[i - 1] + l; if (l < 1e-4) continue; while (next <= cum[i]) { const f = (next - cum[i - 1]) / l; stationen.push({ x: x0 + (x1 - x0) * f, z: z0 + (z1 - z0) * f, tx: (x1 - x0) / l, tz: (z1 - z0) / l }); next += STATION; }
      for (let a = Math.floor((Math.min(x0, x1) - 8) / zelle); a <= Math.floor((Math.max(x0, x1) + 8) / zelle); a++) for (let b = Math.floor((Math.min(z0, z1) - 8) / zelle); b <= Math.floor((Math.max(z0, z1) + 8) / zelle); b++) { const k = key(a, b); let e = netz.get(k); if (!e) netz.set(k, e = []); e.push(i); } }
    feste = festeLamas(o.lat, o.lon, stationen);
  }
  /** Machu Picchu: feste Lamas auf den Terrassen. Auf dem Gelände stehen sie nur, wo gerade frei ist; auf Terrassen gilt ihre eigene Höhe */
  function festerPlatz(l: Fest[]): Platz { const nn = o.nn ?? o.boden; return { art: 'lama', rand: false, quer: false, mauer: [], tiere: l.filter(f => f.nn || o.frei(f.x, f.z, .8)).map(f => ({ x: f.x, z: f.z, yaw: f.yaw, gr: .92 + (f.seed % 7) * .02, seed: f.seed, tun: f.tun, ...(f.nn ? { fest: f.nn + o.boden(f.x, f.z) - nn(f.x, f.z) } : {}) })) }; }
  /** Abstand zur eigenen Strecke, 99 wenn weit weg */
  function abstand(x: number, z: number) { let d = 99; for (const i of netz.get(key(Math.floor(x / zelle), Math.floor(z / zelle))) ?? []) { const x0 = pts[i * 2 - 2], z0 = pts[i * 2 - 1], dx = pts[i * 2] - x0, dz = pts[i * 2 + 1] - z0, t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz || 1))); d = Math.min(d, Math.hypot(x - x0 - dx * t, z - z0 - dz * t)); } return d; }
  /** Steht im Umkreis schon eine Gruppe in der Stadt? */ const stadtNah = (i: number) => { for (const [k, p] of belegt) if (p?.fuehrer && (Math.abs(k - i) * STATION < STADT_AB || Math.hypot(stationen[k].x - stationen[i].x, stationen[k].z - stationen[i].z) < STADT_AB * .5)) return true; return false; };
  function raeumen() { for (const t of alle) { t.an = false; t.fade = 0; } belegt.clear(); }
  function herde(art: Art): Herde | null { const h = herden.get(art); if (h !== undefined) return h; herden.set(art, null); ladeTier(art, tier).then(a => { if (tot) return; const n = a.herde(WEIDE[3].tiere, tier); herden.set(art, n); group.add(n.group); belegt.clear(); }).catch(() => { /* Art gibt es noch nicht: dann eben ohne */ }); return null; }
  function stellen(i: number, p: Platz) { const h = herden.get(p.art); if (!h) return; for (const t of p.tiere) { if (alle.filter(a => a.an).length >= B.tiere) return; let a = alle.find(x => !x.an && x.art === p.art && x.fade <= 0); const zub = p.fuehrer ? ['halfter', 'quasten', ...(t.seed % 2 ? ['halsband'] : [])] : p.art === 'lama' || p.art === 'alpaka' ? (t.seed % 100 < (p.rand ? 72 : 34) ? ['quasten', ...(t.seed % 5 < 2 ? ['halsband'] : [])] : []) : p.art === 'kuh' && t.seed % 3 === 0 && o.lat > 45 && o.lat < 48.2 ? ['glocke'] : p.art === 'dromedar' && (p.rand || t.seed % 4 === 0) ? ['halfter', ...(p.rand && t.seed % 4 ? ['decke'] : [])] : []; /* Dromedare am Weg sind Reittiere, in der Herde tragen nur einzelne ein Halfter */
      if (!a) { const sorten = sorteDort(p.art, o.lat, o.lon), neu = h.neu({ seed: t.seed + S, groesse: t.gr, zubehoer: zub, variante: sorten.length ? sorten[(t.seed * 7 + S) % sorten.length | 0] : undefined }); if (!neu) return; a = Object.assign(neu, { art: p.art, eigen: neu.zubehoer.filter(z => !zub.includes(z)) }) as Tierchen; alle.push(a); } else a.zubehoer = [...a.eigen, ...zub];
      Object.assign(a, { an: true, fade: 0, station: i, hx: t.x, hz: t.z, r: p.rand ? 1.2 : 4.5, tx: t.x, tz: t.z, v: 0, ziel: 0, tun: t.tun, t: 2 + rnd() * 14, rand: p.rand, still: !!p.fuehrer || t.fest !== undefined, fest: t.fest, quer: p.quer, warte: 0, dt: 0, gr: t.gr, weg: false }); const L = a.leib; L.x = t.x; L.z = t.z; const steht = t.fest === undefined ? o.boden : () => t.fest!; L.y = steht(t.x, t.z); L.yaw = t.yaw; L.boden = steht; L.neu(); } }
  const frei = (a: Tierchen, x: number, z: number) => { const l = LAENGE[a.art] ?? 1.6; if (!o.frei(x, z, l * .5) || anMauer(steine, x, z, l * .5)) return false; for (const b of alle) if (b !== a && b.an && Math.hypot(b.leib.x - x, b.leib.z - z) < l * .95) return false; return true; };
  /** Am Hang liegt der Wegrand nicht bündig im Gelände. Dort quert niemand, sonst schwebt oder versinkt das Tier auf dem Weg hinüber */
  const ebenQuer = (x0: number, z0: number, x1: number, z1: number) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / .5); let v = o.boden(x0, z0); for (let i = 1; i <= n; i++) { const y = o.boden(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n); if (Math.abs(y - v) > .07) return false; v = y; } return true; };
  /** Ein Tier: grast, ruht, schaut, geht ein paar Schritte. Wer nah vorbeikommt, wird angeschaut, und wer im Weg stünde, weicht aus */
  function denken(a: Tierchen, dt: number, ich: { x: number; z: number }, tempo: number) {
    const L = a.leib, l = LAENGE[a.art] ?? 1.6, dx = ich.x - L.x, dz = ich.z - L.z, d = Math.hypot(dx, dz); a.t -= dt; L.blick = null;
    if (d < 13 && a.tun !== 'Liegen' ? a.tun !== 'Grasen' || d < 7 : d < 9) L.blick = auge.set(ich.x, o.boden(ich.x, ich.z) + 1.5, ich.z);
    if (a.t <= 0) { const u = rnd(); a.t = 5 + rnd() * 16; if (a.still) a.tun = a.fest !== undefined && u < .6 ? 'Grasen' : u < .55 ? 'Stehen' : 'Umsehen'; else if (a.tun === 'Liegen' && u < .7) a.t += 20; else if (a.quer && u < .5 && !a.ziel && d > 32) { const ab = abstand(L.x, L.z), st = stationen[a.station]; if (st && ab < 9) { const s = Math.sign((L.x - st.x) * st.tz - (L.z - st.z) * st.tx) || 1, w = ab + half + l * .5 + 1.6, x = L.x - st.tz * s * w, z = L.z + st.tx * s * w; if (frei(a, x, z) && ebenQuer(L.x, L.z, x, z)) { a.tx = x; a.tz = z; a.ziel = 2; a.tun = 'Schritt'; a.t = 60; } } }
      else if (u < .36) { const w = rnd() * 6.283, r = 1 + rnd() * a.r, x = a.hx + Math.cos(w) * r, z = a.hz + Math.sin(w) * r; if (abstand(x, z) > half + l * .5 + .45 && frei(a, x, z)) { a.tx = x; a.tz = z; a.ziel = 1; a.tun = 'Schritt'; a.t = 30; } } else a.tun = u < .78 ? 'Grasen' : u < .92 ? 'Umsehen' : 'Stehen'; }
    let soll = 0, ty = L.yaw; if (a.ziel) { const gx = a.tx - L.x, gz = a.tz - L.z, g = Math.hypot(gx, gz); ty = Math.atan2(gx, gz); soll = a.ziel === 2 ? .95 : .55; if (Math.abs(wrap(ty - L.yaw)) > 1) soll *= .35; if (g < .35) { if (a.ziel === 2) { a.hx = a.tx; a.hz = a.tz; } a.ziel = 0; a.tun = 'Umsehen'; a.t = 3 + rnd() * 5; soll = 0; }
      const vorn = abstand(L.x + Math.sin(L.yaw) * (l * .5 + .5), L.z + Math.cos(L.yaw) * (l * .5 + .5)), hier = abstand(L.x, L.z); // vor der Strecke warten, wenn jemand kommt; mitten darauf zügig weiter
      if (a.ziel === 2 && vorn < half + .3 && hier >= half + .2 && d < Math.max(16, tempo * 6)) { soll = 0; ty = L.yaw; } else if (a.ziel === 2 && hier < half + l * .5) soll = d < 20 ? 2.4 : 1.1; }
    a.v += (soll - a.v) * Math.min(1, dt * 2.2); if (a.v < .03) a.v = 0; const dreh = wrap(ty - L.yaw); if (a.ziel) L.yaw += Math.sign(dreh) * Math.min(Math.abs(dreh), dt * 1.1); const x = L.x + Math.sin(L.yaw) * a.v * dt, z = L.z + Math.cos(L.yaw) * a.v * dt;
    if (a.v > 0 && a.ziel === 1 && (!o.frei(x, z, l * .4) || anMauer(steine, x, z, l * .4) || abstand(x, z) < half + l * .4)) { a.ziel = 0; a.v = 0; a.tun = 'Stehen'; a.t = 2; } else { L.x = x; L.z = z; } L.y = a.fest ?? o.boden(L.x, L.z); L.update(dt, a.v, a.v > 0 ? undefined : a.tun === 'Schritt' ? 'Stehen' : a.tun);
  }
  return {
    group, setRoute, abstand,
    /** Einmal je Bild. ich: Lage der eigenen Figur, tempo in m/s, kamera: Lage der Kamera */
    update(dt: number, ich: { x: number; z: number }, kamera: Vector3, tempo = 3) {
      if (tot || !stationen.length) return; bild++; scan -= dt;
      if (scan <= 0) { scan = .5; const nah: { i: number; d: number }[] = []; stationen.forEach((s, i) => { const d = Math.hypot(s.x - ich.x, s.z - ich.z); if (d < B.weit) nah.push({ i, d }); }); nah.sort((a, b) => a.d - b.d); const da = new Set(alle.filter(a => a.an).map(a => a.station));
        for (const { i } of nah) { if (da.has(i)) continue; let p = belegt.get(i); if (p === undefined && o.bereit && !o.bereit(stationen[i].x, stationen[i].z)) continue; if (p === undefined && o.umfeld && !o.umfeld(stationen[i].x, stationen[i].z)) continue; if (p === undefined) { p = feste.has(i) ? festerPlatz(feste.get(i)!) : platz(o, i, stationen[i], half, abstand); if (!p && !stadtNah(i)) p = stadtgruppe(o, i, stationen[i], half, abstand); belegt.set(i, p); } if (!p) continue; if (!herde(p.art)) continue; stellen(i, p); }
        steine = []; for (const { i } of nah) { const m = belegt.get(i)?.mauer; if (m?.length) steine = steine.concat(m); } pirca.set(steine);
        for (const a of alle) if (a.an) a.weg = Math.hypot(a.leib.x - ich.x, a.leib.z - ich.z) > B.weit * 1.25; }
      for (const a of alle) { if (!a.an) continue; const L = a.leib, d = Math.hypot(L.x - kamera.x, L.z - kamera.z), jedes = d < 35 ? 1 : d < 90 ? 2 : 4; a.fade = a.weg ? a.fade - dt * 1.5 : Math.min(1, a.fade + dt * 1.2); if (a.weg && a.fade <= 0) { a.an = false; continue; } a.dt += dt; if ((bild + a.station) % jedes === 0) { denken(a, Math.min(a.dt, .1), ich, tempo); a.dt = 0; } }
      for (const h of herden.values()) h?.zeichnen(kamera);
      flecken(); pirca.zeichnen(kamera);
    },
    setTier(t: Stufe) { tier = t; B = WEIDE[t]; let n = 0; for (const a of alle) if (a.an && ++n > B.tiere) a.weg = true; for (const h of herden.values()) h?.set({ tier: t }); pirca.setTier(t); },
    /** Mauerstücke in der Nähe und was sie kosten */ mauer: () => ({ ...pirca.stats(), steine }),
    stats() { const s = { tiere: 0, dreiecke: 0, aufrufe: 0 }; for (const h of herden.values()) if (h) { const t = h.stats(); s.tiere += t.tiere; s.dreiecke += t.dreiecke; s.aufrufe += t.aufrufe; } return s; },
    /** Wo in der Stadt gerade ein Mensch neben seinem Lama oder Alpaka stehen soll: Lage und Blickrichtung. Leer, solange dort kein Tier zu sehen ist */ fuehrer: () => { const o: { x: number; z: number; yaw: number; station: number; art: Art }[] = []; for (const [i, p] of belegt) if (p?.fuehrer && alle.some(a => a.an && !a.weg && a.station === i)) o.push({ ...p.fuehrer, station: i, art: p.art }); return o; },
    /** Lage aller sichtbaren Tiere, z. B. damit Begleiter ausweichen */ orte: () => alle.filter(a => a.an).map(a => ({ art: a.art, x: a.leib.x, y: a.leib.y, z: a.leib.z, r: (LAENGE[a.art] ?? 1.6) * .5 })),
    dispose() { tot = true; karte?.dispose(); pirca.dispose(); schatten.geometry.dispose(); (schatten.material as MeshBasicMaterial).dispose(); schatten.dispose(); for (const h of herden.values()) h?.dispose(); herden.clear(); alle.length = 0; group.removeFromParent(); },
  };
}
