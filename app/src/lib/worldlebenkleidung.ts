// Wer in welcher Weltgegend auf der Straße unterwegs ist: je Gegend die erlaubten Figuren mit Anteilen. Was nicht in der Liste steht, kommt dort nie vor.
// Reine Rechnung ohne three.js. Die Figuren selbst stehen in public/models/leben/leute.json

/** Kleidung: Alltag, leicht (kurze Hose, Top), warm (Jacke, Kapuze), Büro, Kopftuch mit Mantel, schwarze Abaya, weißes Gewand mit Tuch, langes Hemd aus Südasien */
export type Kleidung = 'alltag' | 'leicht' | 'warm' | 'buero' | 'kopftuch' | 'abaya' | 'gewand' | 'kameez';
export type Gegend = 'anden' | 'lateinamerika' | 'karibik' | 'japan' | 'korea' | 'china' | 'suedostasien' | 'suedasien' | 'orient' | 'afrika' | 'europaNord' | 'europaSued' | 'tuerkei' | 'nordamerika' | 'ozeanien';
/** Kleidung einer Figur aus ihren Merkmalen in leute.json */
export const kleidung = (tags: readonly string[], sex = 'm'): Kleidung => tags.includes('arab') ? sex === 'f' ? 'abaya' : 'gewand' : tags.includes('kopftuch') ? 'kopftuch' : tags.includes('kameez') ? 'kameez' : tags.includes('buero') ? 'buero' : tags.includes('sommer') ? 'leicht' : tags.includes('warm') ? 'warm' : 'alltag';

/** Anteile in Prozent bei etwa 20 Grad. Fehlt eine Kleidung, gibt es sie dort nicht. Das Wetter verschiebt danach nur zwischen leicht, warm und Büro */
export const ANTEILE: Record<Gegend, Partial<Record<Kleidung, number>>> = {
  anden: { alltag: 70, warm: 30 },
  lateinamerika: { alltag: 65, leicht: 20, warm: 7, buero: 8 },
  karibik: { alltag: 55, leicht: 45 },
  japan: { alltag: 60, leicht: 5, warm: 10, buero: 25 },
  korea: { alltag: 60, leicht: 5, warm: 12, buero: 23 },
  china: { alltag: 68, leicht: 7, warm: 10, buero: 15 },
  suedostasien: { alltag: 45, leicht: 45, warm: 7, buero: 3 },
  suedasien: { alltag: 50, warm: 8, buero: 10, kameez: 32 },
  orient: { alltag: 50, warm: 8, buero: 6, kopftuch: 8, abaya: 10, gewand: 18 },
  afrika: { alltag: 75, leicht: 10, warm: 7, buero: 8 },
  europaNord: { alltag: 62, leicht: 10, warm: 18, buero: 10 },
  europaSued: { alltag: 65, leicht: 18, warm: 7, buero: 10 },
  tuerkei: { alltag: 72, leicht: 6, warm: 10, buero: 12 },
  nordamerika: { alltag: 60, leicht: 17, warm: 10, buero: 13 },
  ozeanien: { alltag: 58, leicht: 27, warm: 7, buero: 8 },
};
/** Helle Haare: außerhalb von Europa, Nordamerika und Ozeanien fast nie */
export const BLOND: readonly string[] = ['fa01', 'fa04', 'fa13', 'fa17', 'ek02'];
const HELL: Gegend[] = ['europaNord', 'europaSued', 'nordamerika', 'ozeanien'];
/** Europäer mit dunklem Haar: In der Türkei und in Lateinamerika fallen sie nicht auf */
const DUNKEL: readonly string[] = ['fa05', 'fa08', 'fb03', 'ma01', 'ma06', 'ma08'], DUNKEL_DA: Gegend[] = ['tuerkei', 'lateinamerika'];
/** Anteil der Menschen, die nicht wie die Einheimischen aussehen: Reisende und Zugezogene. In Nordamerika sind es keine Reisenden, sondern die gemischte Bevölkerung */
export const ANDERE: Record<Gegend, number> = { anden: .08, lateinamerika: .05, karibik: .1, japan: .05, korea: .04, china: .03, suedostasien: .06, suedasien: .03, orient: .05, afrika: .05, europaNord: .15, europaSued: .1, tuerkei: .05, nordamerika: .42, ozeanien: .22 };

/** Wo eine Figur mit Gesicht und Haut zu den Einheimischen gehört. Wer hier nicht steht, passt nach Europa, Nordamerika und Ozeanien und ist anderswo ein Reisender */
const OST: Gegend[] = ['japan', 'korea', 'china', 'suedostasien'], SUBSAHARA: Gegend[] = ['afrika', 'karibik'], LATEIN: Gegend[] = ['lateinamerika', 'anden', 'karibik'], MORGEN: Gegend[] = ['orient', 'tuerkei'];
export const HEIMAT: Record<string, readonly Gegend[]> = {
  mb02: OST, fa03: OST, ma09: OST, ma10: OST, mb06: [...LATEIN, ...MORGEN, 'suedasien'], fa11: [...LATEIN, ...MORGEN, 'suedasien', ...OST],
  fb01: SUBSAHARA, ma04: SUBSAHARA, ma12: SUBSAHARA, fp02: [...SUBSAHARA, 'lateinamerika'], ma07: LATEIN, ma17: [...LATEIN, ...MORGEN, 'suedasien'], mb05: [...LATEIN, 'afrika', 'suedasien'], ma18: ['afrika', 'karibik', 'lateinamerika'],
  ma15: ['suedasien', 'orient'], fa06: MORGEN, fa10: MORGEN, ma19: MORGEN, ma21: MORGEN,
  // Dieselben Körper mit anderen Köpfen und Haaren, dazu Ältere und Kinder (scripts/blender/leben_leute.py)
  sf02: [...OST, 'anden'], oa01: OST, oa02: OST, oa04: [...OST, 'anden'], oa05: OST, ok01: [...OST, 'anden', 'lateinamerika'], oa03: [...LATEIN, 'tuerkei'], sd01: SUBSAHARA, sd02: ['suedasien', ...LATEIN], sd03: ['suedasien', ...LATEIN], or01: MORGEN, ok03: MORGEN,
  af01: SUBSAHARA, af02: SUBSAHARA, af03: SUBSAHARA, ak01: SUBSAHARA, la02: [...LATEIN, 'suedasien'],
};

/** Weltgegend aus Breite, Länge und Höhe über dem Meer */
export function gegend(lat: number, lon: number, hoehe = 0): Gegend {
  const in_ = (a0: number, a1: number, o0: number, o1: number) => lat >= a0 && lat < a1 && lon >= o0 && lon < o1;
  if (lon < -30) { // Amerika und der östliche Pazifik
    if (in_(18, 23, -161, -154)) return 'nordamerika'; if (lon < -125 && lat < 20) return 'ozeanien';
    if (hoehe > 2000 && in_(-35, 12, -82, -62)) return 'anden';
    if (in_(17, 27, -85, -59) && !(lon < -79.9 && lat > 24.3) || in_(10, 17, -72.5, -59) && lat > 11.9) return 'karibik';
    return lat >= 32.5 || lat >= 25.8 && lon > -99.5 ? 'nordamerika' : lat >= 30 && lon > -106.4 ? 'nordamerika' : 'lateinamerika'; }
  if (in_(36, 42.1, 26, 45)) return 'tuerkei';
  if (in_(12, 34.6, -18, 36) && lat > (lon < 11.6 ? 15 : 12) || in_(34, 37.4, -6, 11.6) && !(lat > 35.95 && lon < 0) || in_(12, 38.5, 36, 61)) return 'orient';
  if (lat < 12.1 && lon < 52 || lat < 15.1 && lon < 11.6) return 'afrika';
  if (lat >= 34 && lon < 45 || lat >= 50 || lat >= 44 && lon < 60) return lat < 44.7 || in_(44.7, 46.2, 7, 14) && hoehe < 700 ? 'europaSued' : 'europaNord';
  if (in_(30, 46, 129.7, 150) || in_(24, 30, 122.9, 131.5)) return 'japan'; if (in_(33, 39, 124.5, 129.7)) return 'korea';
  if (lat < 0 && lon > 110 && !in_(-11, 0, 110, 141)) return 'ozeanien'; if (in_(-11, 21.3, 92, 141) || in_(18, 23.4, 92, 107.5)) return 'suedostasien';
  if (in_(5, 37, 61, 97) && !(lat > 28.5 && lon > 88)) return 'suedasien'; return lon > 73 ? 'china' : 'orient'; }

// ---------- Farben: dieselbe Figur trägt jedes Mal etwas anderes ----------
type Farben = readonly (readonly [string, number])[];
const RUHIG: Farben = [['#efede6', 22], ['#22262f', 14], ['#c8c2b3', 12], ['#8d9298', 10], ['#2a2c2f', 11], ['#a8bbca', 9], ['#3b4a63', 8], ['#e0d0c1', 6], ['#7b6a5c', 5], ['#a85750', 3], ['#6f7f63', 3], ['#d3b2b6', 4]];
const SOMMER: Farben = [['#f0eee7', 24], ['#a9c3d8', 10], ['#d9c9a8', 10], ['#c2574a', 8], ['#2b3a58', 9], ['#d8b24a', 5], ['#7d8a5c', 6], ['#d99a94', 7], ['#4f8f95', 6], ['#2a2c2f', 6], ['#b9b6ae', 6], ['#8f2f35', 4]];
const KUEHL: Farben = [['#2b3a55', 15], ['#6b7076', 13], ['#2f4438', 8], ['#b58a35', 5], ['#6d2630', 8], ['#e6e3da', 12], ['#232527', 12], ['#8fa8bd', 9], ['#b9aa8d', 9], ['#8a4a30', 5], ['#4e6a78', 6]];
const BUNT: Farben = [['#efece2', 17], ['#b3262a', 11], ['#d9a429', 9], ['#2a7f86', 9], ['#2f6a3c', 8], ['#b03a72', 7], ['#cf6a2a', 8], ['#2a4f9a', 10], ['#26282b', 8], ['#8fbcd0', 7], ['#7a3f8c', 3]];
const ERDE: Farben = [['#7a2a2a', 13], ['#6b4a34', 13], ['#2a3850', 13], ['#5f6266', 11], ['#c6b594', 11], ['#33573f', 9], ['#a8482c', 8], ['#26272a', 9], ['#e2dccd', 8], ['#8a3a66', 5]];
const SAND: Farben = [['#ece7db', 24], ['#c9b797', 14], ['#a9b8c4', 13], ['#84868a', 12], ['#6a5442', 9], ['#2f3b52', 11], ['#6f7452', 7], ['#2a2b2d', 6], ['#8a4238', 4]];
const ANZUG: Farben = [['#1f2636', 30], ['#2c2e32', 26], ['#17181a', 14], ['#5c6066', 14], ['#7d776c', 8], ['#4a3d33', 8]], JACKE: Farben = [['#1d1f22', 20], ['#26324a', 18], ['#4a5038', 12], ['#5b4030', 12], ['#6d7176', 12], ['#5e2229', 7], ['#b3a487', 11], ['#33505a', 8]];
const HOSE: Farben = [['#3d5470', 20], ['#24324a', 18], ['#6d8aa6', 8], ['#1f2022', 20], ['#55585c', 11], ['#b09a72', 12], ['#5a5a42', 5], ['#5b4433', 6]], HELLHOSE: Farben = [['#7f9cb6', 18], ['#3d5470', 14], ['#c9b88f', 22], ['#e6e1d4', 14], ['#26282b', 12], ['#8b8c88', 11], ['#6f7452', 9]];
const TUCH: Farben = [['#e9e4d9', 26], ['#c9b8a0', 16], ['#26272b', 16], ['#7d8fa0', 12], ['#b08f8f', 12], ['#54402f', 8], ['#5c6b52', 10]], MANTEL: Farben = [['#6b5a45', 16], ['#3a3f4a', 22], ['#26272a', 18], ['#8a7f6d', 16], ['#5a2f36', 8], ['#4f5a44', 10], ['#5f7284', 10]], HEMD: Farben = [['#ece8dc', 34], ['#d3c6a9', 18], ['#a9b9c2', 14], ['#7f8488', 12], ['#5f5142', 10], ['#58695a', 12]];
const OBEN: Record<Gegend, Farben> = { japan: RUHIG, korea: RUHIG, china: RUHIG, europaNord: KUEHL, europaSued: SOMMER, tuerkei: SAND, orient: SAND, anden: ERDE, lateinamerika: BUNT, karibik: BUNT, afrika: BUNT, suedostasien: BUNT, suedasien: BUNT, nordamerika: KUEHL, ozeanien: SOMMER };
const zieh = (l: Farben, u: number) => { let r = u * l.reduce((a, q) => a + q[1], 0); for (const [f, g] of l) if ((r -= g) <= 0) return f; return l[0][0]; };
/** Farbe von Oberteil und Hose eines Menschen als Zahl 0xRRGGBB, -1: bleibt wie im Bild der Figur. u, v: Zufall 0 bis 1 */
export function stoff(k: Kleidung, g: Gegend, grad: number, u: number, v: number): [number, number] {
  if (k === 'abaya' || k === 'gewand') return [-1, -1]; const z = (f: string) => parseInt(f.slice(1), 16);
  if (k === 'kopftuch') return [z(zieh(MANTEL, u)), z(zieh(TUCH, v))]; if (k === 'kameez') { const f = z(zieh(HEMD, u)); return [f, f]; } if (k === 'buero') { const f = z(zieh(ANZUG, u)); return [f, f]; }
  const warm = grad > 21, oben = k === 'warm' ? JACKE : warm && OBEN[g] === KUEHL ? SOMMER : OBEN[g]; return [z(zieh(oben, u)), z(zieh(warm || k === 'leicht' ? HELLHOSE : HOSE, v))];
}

/** Gehört diese Figur mit Gesicht, Haut und Haar hierher? */
export const heimisch = (id: string, g: Gegend) => { const da = HEIMAT[id]; return HELL.includes(g) ? !da : da ? da.includes(g) : DUNKEL.includes(id) && DUNKEL_DA.includes(g); };
export type Figur = { id: string; tags: readonly string[]; sex?: string };
/** Wie oft eine Figur hier vorkommt, ohne Rücksicht auf die anderen. 0: gar nicht. gleiche: so viele Figuren teilen sich ihren Anteil, grad: Temperatur am Tag */
export function passt(p: { id?: string; tags: readonly string[]; sex?: string }, g: Gegend, grad = 20, gleiche = 1): number {
  const k = kleidung(p.tags, p.sex); let w = (ANTEILE[g][k] ?? 0) / Math.max(1, gleiche); if (!w) return 0;
  // Wo es nur wenige Einheimische gibt, zählt das Gesicht mehr als die Jacke: Sie fehlen bei keinem Wetter ganz
  let f = 1; if (k === 'leicht') f = grad < 14 ? 0 : grad < 19 ? .3 : grad > 26 ? 1.8 : 1;
  if (k === 'warm') f = grad > 27 ? 0 : grad > 21 ? .3 : grad < 12 ? 3 : 1;
  if (k === 'buero' && grad > 26 && g !== 'japan' && g !== 'korea' && g !== 'suedostasien') f = .3;
  if (p.id && !HELL.includes(g) && heimisch(p.id, g)) f = Math.max(f, .25); w *= f;
  if (p.tags.includes('kind')) w *= .5; // allein unterwegs sind Kinder seltener
  if (p.id && BLOND.includes(p.id)) w *= HELL.includes(g) ? g === 'europaSued' ? .45 : 1 : .15;
  return w;
}
/** Anteile aller Figuren an den Passanten einer Gegend, zusammen 1: zuerst Einheimische und andere im festen Verhältnis, darin nach Kleidung und Wetter, Frauen und Männer möglichst ausgeglichen */
export function mischung(leute: readonly Figur[], g: Gegend, grad = 20): number[] {
  const w = leute.map(() => 0); for (const da of [true, false]) { const nr = leute.map((_, i) => i).filter(i => heimisch(leute[i].id, g) === da), art = (i: number) => kleidung(leute[i].tags, leute[i].sex), an = da ? 1 - ANDERE[g] : ANDERE[g];
    /* Gruppen, die in der Kleidung stark überwiegen, werden gedämpft: sonst trüge halb Hanoi dasselbe Gesicht */ for (const i of nr) w[i] = Math.sqrt(passt(leute[i], g, grad, nr.filter(k => art(k) === art(i)).length));
    const summe = (f: (i: number) => boolean) => nr.reduce((a, i) => a + (f(i) ? w[i] : 0), 0), frau = summe(i => leute[i].sex === 'f'), mann = summe(i => leute[i].sex !== 'f'); if (frau && mann) for (const i of nr) w[i] *= Math.min(1.8, Math.sqrt((frau + mann) / 2 / (leute[i].sex === 'f' ? frau : mann)));
    const s = summe(() => true); if (s) for (const i of nr) w[i] *= an / s; } const s = w.reduce((a, b) => a + b, 0) || 1; return w.map(q => q / s); }
/** Welche Figuren geladen werden, in fester Reihenfolge: Höhere Stufen nehmen nur weitere dazu. Der erste ist ein Mann (Ruderer), die zweite eine Frau. Unter den Geladenen bleibt das Verhältnis zu den anderen gewahrt, Reisende kommen frühestens an fünfter Stelle dazu */
export function auswahl(leute: readonly Figur[], g: Gegend, grad: number, rnd: () => number): number[] {
  const w = mischung(leute, g, grad), pool = w.map((_, i) => i).filter(i => w[i] > 0), out: number[] = [], zieh = (l: number[]) => { let r = rnd() * l.reduce((a, i) => a + w[i], 0), k = 0; while (k < l.length - 1 && (r -= w[l[k]]) > 0) k++; const i = l[k]; if (i !== undefined) { pool.splice(pool.indexOf(i), 1); out.push(i); } };
  const da = (i: number) => heimisch(leute[i].id, g), an = ANDERE[g]; const gross = (i: number) => da(i) && !leute[i].tags.includes('kind'); zieh(pool.filter(i => gross(i) && leute[i].sex === 'm')); zieh(pool.filter(i => gross(i) && leute[i].sex === 'f'));
  while (pool.length) { const andere = out.filter(i => !da(i)).length, hier = pool.filter(da), fremd = pool.filter(i => !da(i)), dran = fremd.length > 0 && (!hier.length || out.length >= 4 && andere < Math.max(1, an * 1.15 * (out.length + 1)) && (andere + 1) / (out.length + 1) < Math.max(.21, an * 1.4)); zieh(dran ? fremd : hier); }
  // Mehr als zwei Reisende lohnen das Laden nicht: Sie machen nur wenige Prozent aus
  if (an >= .1) return out; let n = 0; return out.filter(i => da(i) || ++n <= 2); }
/** Welche geladene Figur an einer Stelle erscheint. nah: Gewicht der gleichen Figuren ringsum (Zwillinge), gesperrt: eben erst gewählt. Zuerst fällt die Wahl zwischen Einheimischen und anderen, damit das Meiden von Zwillingen das Verhältnis nicht verschiebt */
export function figurwahl(ids: readonly string[], gewicht: readonly number[], nah: readonly number[], gesperrt: readonly number[], g: Gegend, u: number, v: number): number {
  const alle = ids.map((_, i) => i), da = alle.filter(i => heimisch(ids[i], g)), andere = alle.filter(i => !heimisch(ids[i], g)); let l = da.length && andere.length ? u < ANDERE[g] ? andere : da : alle; const frei = l.filter(i => !gesperrt.includes(i)); if (frei.length > 1 || frei.length && l.length < 3) l = frei;
  const w = l.map(i => Math.max(1e-6, gewicht[i]) / (1 + nah[i])); let r = v * w.reduce((a, b) => a + b, 0), k = 0; while (k < l.length - 1 && (r -= w[k]) > 0) k++; return l[k] ?? 0; }
