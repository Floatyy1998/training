// Bausätze der 3D-Welt, Teil 1 (reine Rechnung, ohne three: darf im Worker laufen): stellt aus einem Hausgrundriss und den Regeln
// eines Bausatzes ein Haus auf: durchgehende Wand mit ausgeschnittenen Öffnungen, Fenster und Türen als Teile aus dem Bausatz, Bänder, Dach.
// Teil 2 (ladeKit, zeichnet mit three auf der Seite) steht in worldkit3.ts; worldkit.ts reicht beide Teile unter dem alten Namen weiter.
// Der Worker bindet NUR diese Datei ein. Die Bausätze entstehen in Blender: scripts/blender/rampe.py
// Achsen: x Ost, y oben, z Süd, Meter. Ein Teil hat x an der Wand entlang, y nach oben, z aus der Wand heraus.
import earcut from 'earcut';

/** Ein Teil des Bausatzes, wie es in <bausatz>.json steht */
export type Teil = {
  name: string; /** eg, og, dg (Öffnungen je Geschoss), sockel, band, sims (laufen die Wand entlang), ecke, krone, dach, anbau; neu: lauf, arkade, erker, erkerdach, erkerfuss, treppe, keller, kragband */ rolle: string;
  /** kleinste und größte Ecke: x0, y0, z0, x1, y1, z1 */ kasten: number[]; dreiecke: number; /** Platz in der flachen Fernstufe: u0, v0, u1, v1 */ flach?: number[];
  /** Umriss der Öffnung in der Wand, um den Ursprung des Teils */ loch?: number[][]; /** Höhe des Ursprungs über dem Fußboden des Geschosses */ sitz?: number;
  gewicht?: number; /** Länge eines Stücks bei Bändern, Bezugsbreite bei Krone */ breite?: number; /** tuer, fenster, laden, tor, kamin … */ art?: string;
  /** Teile einer Familie sind Spielarten desselben Fensters (Läden offen, zu, halb); ein Haus nimmt eine Familie */ familie?: string;
  balkon?: number; edel?: number; breit?: number; /** füllt das ganze Feld von Fußboden bis Decke und wird darauf gedehnt (Glasfassade, Ladenfront); dahinter keine Wand */ voll?: number;
  /** Anbauten: Höhe über dem Fußboden, Anteil der Felder, die eins bekommen, und in welchen Geschossen (Vorgabe eg) */ hoehe?: number; anteil?: number; geschosse?: 'eg' | 'og' | 'alle';
  /** krone: die Höhe wächst mit der Breite mit (Giebel behalten ihre Form) */ gleich?: number;
  /** lauf: an welchen Geschossgrenzen das Band sitzt (1 = über dem Erdgeschoss, 2 = über dem ersten Obergeschoss, -1 = unter dem obersten Geschoss, 0 = am Fuß; die Zahl der Wandgeschosse = an der Traufe). Vorgabe [1] */ ebene?: number[];
  /** lauf und eg: nur an der Schauseite (Ladenfront nur zur Straße) */ vorn?: number; /** lauf: das Geschoss über dem Band nimmt die og-Teile dieser Familie (Fenstertüren hinter dem durchlaufenden Balkon) */ reihe?: string;
  /** anbau: grenze = zwischen zwei Feldern (wie ohne Angabe, aber aus der neuen Zufallsfolge), mitte = Feldmitte in `hoehe` über dem Fußboden, fenster = `hoehe` ab Unterkante der Öffnung (negativ: darunter), rand = am Anfang und Ende der Fassade am Boden */ platz?: 'grenze' | 'mitte' | 'fenster' | 'rand';
  /** anbau am Rand: auf die ganze Wandhöhe gedehnt (Fallrohr) */ dehnen?: number; /** anbau: auch in der flachen Fernstufe (Schilder, Markisen); das Teil muss mit fern=1 gebacken sein */ fern?: number; /** anbau: auch an Hofwänden */ hof?: number;
  /** dach: nur auf flachen bzw. nur auf geneigten Dächern */ nur?: 'flach' | 'schraeg';
  /** eg, og: wie `voll` auf das ganze Feld gedehnt (Feldbreite / `breite`, Geschosshöhe / Kastenhöhe), aber die Wand bleibt stehen und nur `loch` wird ausgeschnitten (mitgedehnt). `sitz` und Hochparterre zählen dabei nicht */ rahmen?: number;
  /** eg, sockel, band, sims, lauf, krone, ecke, anbau, dach: nur an Häusern, deren Wandart (Wandart.name) hier steht */ waende?: string[]; /** dieselben Rollen: nur an Häusern mit einer dieser Fensterfamilien */ familien?: string[];
  /** kleinste und größte Geschosszahl des Hauses, für die das Teil taugt (einschließlich). og: gilt für die ganze Fensterfamilie, es zählt ihr erstes Teil; passt keine Familie, stehen alle zur Wahl */ ab?: number; bis?: number;
  /** dach mit art 'liegend' (Dachfenster, Solartafel): für diese Dachneigung in Grad gebaut; auf einem flacheren oder steileren Dach wird das Teil passend gekippt */ neigung?: number;
  /** krone: gereiht wie sims (Stücke der Länge `breite`) statt auf die Wandbreite gedehnt */ reihen?: number; /** krone: an jeder freien Wand samt Hof statt nur an der Schauseite; einmal je Haus mit regeln.krone ausgewürfelt */ rundum?: number;
};
/** Eine Wandart: kachelbares Foto samt Verwitterung. Ein Bausatz hat immer regeln.wand und auf Wunsch weitere in regeln.waende */
export type Wandart = {
  /** Name, auf den sich `eg` und brandwand.art beziehen */ name?: string; kachel: string; mauer?: string; abplatzen?: number; feucht?: number; algen?: number; flecken?: number;
  /** Stärke der dunklen Laufspuren unter Fensterbänken und unter der Traufe, 0 = keine, 1 = voll. Vorgabe: .1 + .9 * flecken */ laufspuren?: number; /** Häufigkeit unter den Wandarten (Vorgabe 1) */ gewicht?: number; /** eigene Wandfarben statt regeln.farben.wand, z. B. ['#ffffff'] für Sichtziegel */ farben?: string[];
  /** Name der Wandart fürs Erdgeschoss (Steinsockelgeschoss unter Holz) und der Anteil der Häuser, bei denen das so ist (Vorgabe 1) */ eg?: string; egAnteil?: number;
  /** 'eg': wird nie als Hauptwand gewählt, nur als Erdgeschoss einer anderen */ nur?: 'eg'; /** nur zusammen mit diesen Fensterfamilien */ familien?: string[];
};
export type Kachel = { c: string; /** halbe Größe für schwache Geräte */ c_k?: string; n?: string; orm?: string; breite: number };
export type Regeln = {
  /** kleinste und größte Feldbreite (ein Fenster je Feld) */ feld: [number, number]; geschoss: number; erdgeschoss?: number; /** Abstand der äußersten Öffnung von der Hausecke */ rand?: number;
  wand: Wandart; /** weitere Wandarten: je Haus wird eine gewählt */ waende?: Wandart[];
  farben: { wand: string[]; akzent: string[] };
  dach: { /** fusswalm: unten Walm, oben Satteldach (ostasiatisches Fußwalmdach) */ form: 'walm' | 'sattel' | 'giebel' | 'flach' | 'mansarde' | 'fusswalm'; neigung: number; ueberstand: number; kachel: string; farbe?: string; /** mehrere Dachfarben: je Haus wird eine gewählt (neues Blech neben rostigem, rote neben blaugrauen Pfannen); ersetzt dann `farbe` */ farben?: string[]; /** mehrere Dachformen mit Gewicht, je Haus gewürfelt, z. B. [['sattel', 4], ['walm', 1]]; ersetzt dann `form` (Häuser in der Zeile bekommen wie bisher Satteldächer) */ formen?: ['walm' | 'sattel' | 'giebel' | 'flach' | 'mansarde' | 'fusswalm', number][]; /** Kamine oder andere Dachaufbauten je Haus */ kamine?: number; /** Brüstungshöhe beim Flachdach */ attika?: number;
    /** Überstand am Giebel in Metern; mit Angabe läuft die Traufe gerade bis vor den Giebel (Alpenhaus) */ ortgang?: number; /** 1: der Giebel steht zur Straße, auch in der Häuserzeile (Amsterdam, Lübeck) */ zurStrasse?: number;
    /** fusswalm: Anteil der Dachtiefe unter dem Walm (Vorgabe .5) */ walm?: number; /** geschwungene Traufe: um so viele Meter heben sich die Ecken; die Dachfläche wird zur Traufe hin flacher (nur walm und fusswalm) */ schwung?: number;
    /** Gauben (dach-Teile mit art 'gaube'): Anteil der Häuser, Abstand in Metern, Lage auf der Dachfläche von 0 (Traufe) bis 1 (First), Vorgabe .3 */ gauben?: { anteil: number; abstand: number; hoch?: number } };
  /** lange Blöcke in einzelne Häuser dieser Breite teilen; traufsprung: um so viele Meter schwankt die Höhe von Haus zu Haus */ haus?: { breite: [number, number]; traufsprung?: number };
  /** Anteil der Häuser mit einer Balkonachse in der Mitte, und in welchen Geschossen (Vorgabe 1 und 2) */ balkon?: number; balkonGeschosse?: number[];
  /** Anteil der Häuser mit edlen Fenstern (edel: 1) im ersten Obergeschoss */ edel?: number; /** Anteil der Häuser mit Gurtband; baender 'alle': an jeder Geschossgrenze statt nur über dem Erdgeschoss */ band?: number; baender?: 'eg' | 'alle';
  /** Anteil der Häuser, deren oberstes Geschoss die dg-Teile bekommt */ dg?: number; /** Anteil der Schauseiten mit Krone (Giebelaufsatz) */ krone?: number; /** Anteil der Häuser mit spiegelgleicher Fassade */ symmetrie?: number;
  /** Türen: eine je `abstand` Meter Schauseite, mit Wahrscheinlichkeit `mitte` in der Mitte; `wand`: kürzeste Wand, die eine Tür bekommt */ tueren?: { abstand: number; mitte: number; wand?: number };
  /** Laubengang: Anteil der Häuser; das Erdgeschoss der Schauseite (rundum: aller freien Seiten) springt um `tiefe` zurück, davor stehen die arkade-Teile */ arkade?: { anteil: number; tiefe: number; rundum?: number };
  /** Hochparterre: der Fußboden des Erdgeschosses liegt so viele Meter über der Straße (von, bis); vor Türen steht ein treppe-Teil, im Sockel sitzen keller-Teile */ hochparterre?: [number, number];
  /** Erker: Anteil der Häuser; eine Spalte der Schauseite bekommt von Geschoss `von` bis `bis` die erker-Teile */ erker?: { anteil: number; von: number; bis: number; spalte?: 'mitte' | 'seite' };
  /** Vorkragende Geschosse: ab Geschoss `ab` (Vorgabe 1) tritt jedes um `tiefe` Meter vor, höchstens `max` Mal (Vorgabe 2) */ vorkrag?: { anteil: number; tiefe: number; ab?: number; max?: number };
  /** Hofwände: Anteil der Felder mit Fenster (Vorgabe .75) */ hof?: { fenster?: number }; /** Brandwände: eigene Farbe und Wandart (Name aus waende) statt der Hausfarbe */ brandwand?: { farbe?: string; art?: string };
  /** Hohe Häuser ab `ab` Metern: Sockelbau, darauf `stufen` eingerückte Aufsätze (Vorgabe 1). einzug: Meter (von, bis); hoehe: Anteil der Resthöhe je Stufe (Vorgabe .5 bis .7) */ staffel?: { ab: number; anteil: number; einzug: [number, number]; stufen?: number; hoehe?: [number, number] };
  /** Technikgeschoss: jedes soundsovielte Geschoss und das oberste bekommen die og-Teile mit art 'technik' */ technik?: { jede: number }; /** Helligkeit der Akzentfarbe schwankt je Öffnung um diesen Anteil (Glasfassaden) */ streuung?: number;
  /** Glas: spiegel = wie stark Scheiben den Himmel spiegeln, 0 bis 1 (Vorgabe .3; Glasfassaden .8). Braucht scene.environment */ glas?: { spiegel?: number; /** wie stark die Spiegelung die Farbe des Glases annimmt, 0 bis 1 (Vorgabe 0; getönte Glasfassaden .7) */ ton?: number };
};
export type Info = { name: string; /** Spielarten: Name der GLB-Datei, wenn sie nicht <name>.glb heißt (mehrere Regelsätze teilen sich die Teile) */ glb?: string; fassung: number; punkte_je_meter: number; tex: Record<string, string>; kacheln: Record<string, Kachel>; regeln: Regeln; teile: Teil[]; quellen: { id: string; quelle: string | null; lizenz: string | null }[] };

/** Ein Haus aus der Karte. stufe: Entfernungsring 0 (direkt am Weg) bis 3 (fern, nur flach); Häuser in aufsteigender Stufe übergeben */
export type Haus = { ring: ArrayLike<number>; loecher?: ArrayLike<number>[]; /** Fußhöhe */ y: number; /** Wandhöhe */ h: number; saat: number; stufe: 0 | 1 | 2 | 3; /** Wandfarbe aus der Karte, linear */ farbe?: number[]; /** Punkt auf der Straße: die Wand dorthin bekommt die Tür */ vorn?: [number, number]; /** so tief reicht die Wand unter den Fuß (Hang) */ tief?: number };

export class Netz {
  pos: number[] = []; norm: number[] = []; uv: number[] = []; col: number[] = []; aux: number[] = []; idx: number[] = []; marken: number[] = [0];
  /** Bezugspunkt der gerade gebauten Fassade (x, z, Ring): damit blendet die Grafikkarte je Abschnitt zwischen plastisch und flach um */
  ort: number[] = []; h: number[] = [0, 0, 0]; readonly mitOrt: boolean;
  /** mitAux: je Ecke vier Zahlen für die Verwitterung: Abstand von der Fenstermitte, Anteil des Wegs von der Fensterbank zum Fußboden (negativ: keine Bank darüber), halbe Bankbreite in cm plus Zufallszahl, Abstand vom Dachrand */
  readonly mitAux: boolean;
  constructor(mitAux = false, mitOrt = true) { this.mitAux = mitAux; this.mitOrt = mitOrt; }
  p(x: number, y: number, z: number, nx: number, ny: number, nz: number, u: number, v: number, c: number[], a?: number[]) { this.pos.push(x, y, z); this.norm.push(nx, ny, nz); this.uv.push(u, v); this.col.push(c[0], c[1], c[2]); if (this.mitAux) this.aux.push(a ? a[0] : 0, a ? a[1] : -1, a ? a[2] : 0, a ? a[3] : 9); if (this.mitOrt) this.ort.push(this.h[0], this.h[1], this.h[2]); return this.pos.length / 3 - 1; }
}
export type Bauwerk = { plan: Plan; wandNah: Netz; wandFern: Netz; /** Wände in den weiteren Wandarten: waende[m - 1] gehört zu Wandart m */ waende: { nah: Netz; fern: Netz }[]; flach: Netz; dach: Netz; /** je Teil: 25 Zahlen je Stück (Lage als 4x4, Wandfarbe, Akzentfarbe, Bezugspunkt) */ teile: number[][]; teilMarken: number[][]; stufe: number; ort: number[] };
export type Flach = { pos: Float32Array; norm: Float32Array; uv: Float32Array; col: Float32Array; aux?: Float32Array; ort?: Float32Array; idx: Uint32Array; marken: number[] };
/** Fertig gepackt für den Weg vom Worker zur Seite. flach.aux = Wandfarbe des Hauses je Ecke. marken[s] = Anfang von Stufe s, marken[4] = Ende. farbe: je Stück 9 Zahlen (Wandfarbe, Akzentfarbe, Bezugspunkt) */
export type Gepackt = { wandNah: Flach; wandFern: Flach; /** Wände in weiteren Wandarten (m = Nummer in Plan.arten), nur wenn es welche gibt */ waende?: { m: number; nah: Flach; fern: Flach }[]; flach: Flach; dach: Flach; teile: { i: number; lage: Float32Array; farbe: Float32Array; marken: number[] }[] };
export type Plan = { info: Info; R: Regeln; T: Teil[]; nach: Record<string, number[]>; fam: [string, number, number[]][]; edel: [string, number, number[]][]; wandF: number[][]; akzF: number[][]; dachF: number[]; schmal: number; /** alle Wandarten, 0 = regeln.wand; artF: ihre eigenen Farben */ arten: Wandart[]; artF: (number[][] | null)[] };

const hex = (s: string) => [1, 3, 5].map(i => { const c = parseInt(s.slice(i, i + 2), 16) / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
export const zufall = (a: number) => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const breiteVon = (t: Teil) => t.kasten[3] - t.kasten[0];

/** Bereitet einen Bausatz zum Aufstellen vor */
export function plan(info: Info): Plan {
  const T = info.teile, nach: Record<string, number[]> = {}; T.forEach((t, i) => (nach[t.rolle] ??= []).push(i));
  const gruppen = (edel: boolean) => { const m = new Map<string, number[]>(); for (const i of nach.og ?? []) { const t = T[i]; if (t.balkon || !!t.edel !== edel || t.art === 'technik') continue; const k = t.familie ?? t.name; m.set(k, [...(m.get(k) ?? []), i]); } return [...m].map(([k, l]) => [k, l.reduce((s, i) => s + (T[i].gewicht ?? 1), 0), l] as [string, number, number[]]); };
  const oeff = [...(nach.eg ?? []), ...(nach.og ?? [])].map(i => breiteVon(T[i]));
  const arten = [info.regeln.wand, ...(info.regeln.waende ?? [])];
  return { arten, artF: arten.map(x => x.farben ? x.farben.map(hex) : null), info, R: info.regeln, T, nach, fam: gruppen(false), edel: gruppen(true), wandF: info.regeln.farben.wand.map(hex), akzF: info.regeln.farben.akzent.map(hex), dachF: hex(info.regeln.dach.farbe ?? '#ffffff'), schmal: oeff.length ? Math.min(...oeff) : 1e9 };
}
export function sammler(p: Plan): Bauwerk { return { plan: p, wandNah: new Netz(true), wandFern: new Netz(true), waende: p.arten.slice(1).map(() => ({ nah: new Netz(true), fern: new Netz(true) })), flach: new Netz(true), dach: new Netz(false, false), teile: p.T.map(() => []), teilMarken: p.T.map(() => [0]), stufe: 0, ort: [0, 0, 0] }; }
function stufe(o: Bauwerk, s: number) { while (o.stufe < s) { o.stufe++; for (const n of [o.wandNah, o.wandFern, o.flach, o.dach, ...o.waende.flatMap(w => [w.nah, w.fern])]) n.marken.push(n.idx.length); o.teile.forEach((t, i) => o.teilMarken[i].push(t.length / 25)); } }
/** Schließt die Sammlung ab und packt sie in feste Felder; `transfer` enthält alle Puffer für postMessage */
export function packe(o: Bauwerk): { g: Gepackt; transfer: ArrayBuffer[] } {
  stufe(o, 4); const transfer: ArrayBuffer[] = [];
  const f = (n: Netz): Flach => { const r: Flach = { pos: new Float32Array(n.pos), norm: new Float32Array(n.norm), uv: new Float32Array(n.uv), col: new Float32Array(n.col), idx: new Uint32Array(n.idx), marken: n.marken.slice(0, 5) }; if (n.mitAux) r.aux = new Float32Array(n.aux); if (n.mitOrt) { r.ort = new Float32Array(n.ort); transfer.push(r.ort.buffer as ArrayBuffer); } transfer.push(r.pos.buffer as ArrayBuffer, r.norm.buffer as ArrayBuffer, r.uv.buffer as ArrayBuffer, r.col.buffer as ArrayBuffer, r.idx.buffer as ArrayBuffer); if (r.aux) transfer.push(r.aux.buffer as ArrayBuffer); return r; };
  const teile = o.teile.map((t, i) => { const n = t.length / 25, lage = new Float32Array(n * 16), farbe = new Float32Array(n * 9); for (let k = 0; k < n; k++) { for (let q = 0; q < 16; q++) lage[k * 16 + q] = t[k * 25 + q]; for (let q = 0; q < 9; q++) farbe[k * 9 + q] = t[k * 25 + 16 + q]; } transfer.push(lage.buffer as ArrayBuffer, farbe.buffer as ArrayBuffer); return { i, lage, farbe, marken: o.teilMarken[i].slice(0, 5) }; }).filter(t => t.lage.length);
  const waende = o.waende.map((w, i) => ({ m: i + 1, w })).filter(x => x.w.nah.idx.length || x.w.fern.idx.length).map(x => ({ m: x.m, nah: f(x.w.nah), fern: f(x.w.fern) }));
  return { g: { wandNah: f(o.wandNah), wandFern: f(o.wandFern), flach: f(o.flach), dach: f(o.dach), teile, ...(waende.length ? { waende } : {}) }, transfer };
}

// ---------- Grundriss ----------
function saeubern(r: ArrayLike<number>): number[][] {
  const p: number[][] = []; for (let i = 0; i + 1 < r.length; i += 2) { const q = [r[i], r[i + 1]], l = p[p.length - 1]; if (!l || Math.hypot(q[0] - l[0], q[1] - l[1]) > .3) p.push(q); }
  while (p.length > 3 && Math.hypot(p[0][0] - p[p.length - 1][0], p[0][1] - p[p.length - 1][1]) < .3) p.pop();
  for (let i = 0; i < p.length && p.length > 3;) { const a = p[(i + p.length - 1) % p.length], b = p[i], c = p[(i + 1) % p.length], x1 = b[0] - a[0], z1 = b[1] - a[1], x2 = c[0] - b[0], z2 = c[1] - b[1]; if (Math.abs(x1 * z2 - z1 * x2) < .035 * Math.hypot(x1, z1) * Math.hypot(x2, z2) && x1 * x2 + z1 * z2 > 0) p.splice(i, 1); else i++; }
  return p;
}
const inhalt = (p: number[][]) => { let a = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; a += p[i][0] * q[1] - q[0] * p[i][1]; } return a / 2; };
/** Behält von einem Vieleck die Seite, auf der (p·a - c)·s >= 0 ist */
function schneide(p: number[][], ax: number, az: number, c: number, s: number): number[][] {
  const out: number[][] = []; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], da = (a[0] * ax + a[1] * az - c) * s, db = (b[0] * ax + b[1] * az - c) * s; if (da >= 0) out.push(a); if (da * db < 0) { const t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } }
  return out;
}
/** Geschwindigkeit jeder Ecke, wenn alle Kanten gleichmäßig nach innen wandern (Umlauf so, dass außen links der Kante liegt) */
function einwaerts(p: number[][]): number[][] {
  const n = p.length; return p.map((b, i) => { const a = p[(i + n - 1) % n], c = p[(i + 1) % n], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, l2 = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1, n1 = [(b[1] - a[1]) / l1, -(b[0] - a[0]) / l1], n2 = [(c[1] - b[1]) / l2, -(c[0] - b[0]) / l2], k = Math.max(.3, 1 + n1[0] * n2[0] + n1[1] * n2[1]); return [(n1[0] + n2[0]) / k, (n1[1] + n2[1]) / k]; });
}
/** So weit kann der Umriss nach innen wandern, bis die erste Kante verschwindet */
function tiefe(p: number[][], v: number[][]): number {
  let d = 1e9; const n = p.length; for (let i = 0; i < n; i++) { const j = (i + 1) % n, ex = p[j][0] - p[i][0], ez = p[j][1] - p[i][1], l = Math.hypot(ex, ez) || 1, rate = ((v[j][0] - v[i][0]) * ex + (v[j][1] - v[i][1]) * ez) / l; if (rate < -1e-6) d = Math.min(d, l / -rate); }
  return d;
}

/** Abstand eines Punktes von einer Strecke */
const zurStrecke = (q: number[], a: number[], b: number[]) => { const ex = b[0] - a[0], ez = b[1] - a[1], t = Math.max(0, Math.min(1, ((q[0] - a[0]) * ex + (q[1] - a[1]) * ez) / (ex * ex + ez * ez || 1))); return Math.hypot(q[0] - a[0] - ex * t, q[1] - a[1] - ez * t); };
/** Halber kleinster Abstand zwischen Ringen (Innenhof zur Außenwand) und von einspringenden Ecken zu fremden Kanten: weiter darf kein Dach nach innen laufen */
function luft(ringe: number[][][]): number {
  let d = 1e9; ringe.forEach((r, a) => r.forEach((q, i) => { const n = r.length, v = r[(i + n - 1) % n], w = r[(i + 1) % n], spitz = (q[0] - v[0]) * (w[1] - q[1]) - (q[1] - v[1]) * (w[0] - q[0]) > 1e-6; ringe.forEach((o, b) => { if (a === b && !spitz) return; o.forEach((s, j) => { const k = (j + 1) % o.length; if (a === b && (j === i || k === i || j === (i + 1) % n || k === (i + n - 1) % n)) return; d = Math.min(d, zurStrecke(q, s, o[k]) / 2); }); }); }));
  return d;
}

type Stil = { wand: number[]; akz: number[]; fam: number[]; edel: number[] | null; band: boolean; dg: boolean; balkon: boolean; sym: boolean; /** Wandart der Obergeschosse und des Erdgeschosses (0 = regeln.wand) und die Farbe des Erdgeschosses */ mat: number; matE: number; wandE: number[] };
function neuerStil(p: Plan, rnd: () => number, farbe?: number[], ng?: number): Stil {
  const taugt = (g: [string, number, number[]][], alle: boolean) => { if (ng === undefined) return g; const ok = g.filter(e => { const t = p.T[e[2][0]]; return !t || ((t.ab ?? 0) <= ng && ng <= (t.bis ?? 99)); }); return ok.length || !alle ? ok : g; }, edelG = taugt(p.edel, false);
  const R = p.R, k = .9 + rnd() * .2, w = farbe ?? p.wandF[Math.floor(rnd() * p.wandF.length)], a = p.akzF[Math.floor(rnd() * p.akzF.length)] ?? [.2, .2, .2];
  const wahl = (g: [string, number, number[]][]) => { let s = rnd() * g.reduce((x, y) => x + y[1], 0); for (const e of g) if ((s -= e[1]) <= 0) return e[2]; return g[g.length - 1]?.[2] ?? []; };
  const s: Stil = { wand: [w[0] * k, w[1] * k, w[2] * k], akz: a, fam: wahl(taugt(p.fam, true)), edel: p.edel.length && rnd() < (R.edel ?? 0) && edelG.length ? wahl(edelG) : null, band: rnd() < (R.band ?? 0), dg: rnd() < (R.dg ?? .6), balkon: rnd() < (R.balkon ?? 0), sym: rnd() < (R.symmetrie ?? 0), mat: 0, matE: 0, wandE: [] };
  if (p.arten.length > 1) { // mehrere Wandarten: eine je Haus, passend zur Fensterfamilie; auf Wunsch eine andere fürs Erdgeschoss
    const name = p.fam.find(f => f[2] === s.fam)?.[0], ok = p.arten.map((x, i) => x.nur !== 'eg' && (!x.familien || (name !== undefined && x.familien.includes(name))) ? i : -1).filter(i => i >= 0), ton = (c: number[]) => [c[0] * k, c[1] * k, c[2] * k];
    if (ok.length) { let z = rnd() * ok.reduce((x, i) => x + (p.arten[i].gewicht ?? 1), 0); s.mat = ok[ok.length - 1]; for (const i of ok) if ((z -= p.arten[i].gewicht ?? 1) <= 0) { s.mat = i; break; } }
    const A = p.arten[s.mat], F = p.artF[s.mat]; if (F) s.wand = ton(F[Math.floor(rnd() * F.length)]);
    s.matE = s.mat;
    if (A.eg !== undefined && rnd() < (A.egAnteil ?? 1)) { const e = p.arten.findIndex(x => x.name === A.eg); if (e >= 0) { s.matE = e; const G = p.artF[e]; if (G) s.wandE = ton(G[Math.floor(rnd() * G.length)]); } }
  }
  if (!s.wandE.length) s.wandE = s.wand;
  return s;
}

/** Schiebt jede Kante eines Umrisses um ihr Maß nach außen (Dach über vorkragenden Geschossen) */
function aussen(P: number[][], d: number[]): number[][] {
  const n = P.length, N = P.map((a, i) => { const b = P[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; });
  return P.map((q, i) => { const h = (i + n - 1) % n, n1 = N[h], n2 = N[i], det = n1[0] * n2[1] - n1[1] * n2[0]; if (Math.abs(det) < .05) return [q[0] + n2[0] * d[i], q[1] + n2[1] * d[i]]; return [q[0] + (d[h] * n2[1] - d[i] * n1[1]) / det, q[1] + (n1[0] * d[i] - n2[0] * d[h]) / det]; });
}

/** Stellt ein Haus aus der Karte auf und legt alles in die Sammlung. Lange Blöcke werden in einzelne Häuser geteilt */
export function baue(p: Plan, H: Haus, out: Bauwerk) {
  stufe(out, H.stufe); const rnd = zufall(H.saat * 7919 + 13), R = p.R; let P = saeubern(H.ring); if (P.length < 3) return; if (inhalt(P) > 0) P.reverse();
  const L = (H.loecher ?? []).map(saeubern).filter(q => q.length >= 3).map(q => inhalt(q) < 0 ? q.reverse() : q), hb = R.haus;
  if (hb && !L.length) { // Häuserzeile? Dann quer zur längsten Kante in Häuser schneiden, jedes mit eigener Farbe, Höhe und eigenem Dach
    let li = 0, ll = 0; P.forEach((a, i) => { const b = P[(i + 1) % P.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l > ll) { ll = l; li = i; } });
    const a = P[li], b = P[(li + 1) % P.length], ax = (b[0] - a[0]) / ll, az = (b[1] - a[1]) / ll, s = P.map(q => q[0] * ax + q[1] * az), t = P.map(q => -q[0] * az + q[1] * ax), s0 = Math.min(...s), s1 = Math.max(...s), quer = Math.max(...t) - Math.min(...t);
    if (s1 - s0 > hb.breite[1] * 1.35 && -inhalt(P) > .78 * (s1 - s0) * quer) {
      const schnitte = [s0]; for (;;) { const w = hb.breite[0] + rnd() * (hb.breite[1] - hb.breite[0]), x = schnitte[schnitte.length - 1] + w; if (s1 - x < hb.breite[0]) break; schnitte.push(x); } schnitte.push(s1);
      for (let k = 0; k + 1 < schnitte.length; k++) {
        const c0 = schnitte[k], c1 = schnitte[k + 1], Q = saeubern(schneide(schneide(P, ax, az, c0, 1), ax, az, c1, -1).flat()); if (Q.length < 3) continue;
        const an = (q: number[], c: number) => Math.abs(q[0] * ax + q[1] * az - c) < .02, partei = Q.map((q, i) => { const r = Q[(i + 1) % Q.length]; return (k > 0 && an(q, c0) && an(r, c0)) || (k + 2 < schnitte.length && an(q, c1) && an(r, c1)); });
        haus1(p, Q, partei, [], H, Math.max(2.6, H.h + (rnd() - .5) * 2 * (hb.traufsprung ?? 0)), zufall(H.saat * 31 + k * 977 + 5), out, false);
      }
      return;
    }
  }
  const sf = R.staffel;
  if (sf && !L.length && H.h >= sf.ab) { // Staffelung: Sockelbau oder breiter Fuß, darauf ein oder mehrere eingerückte Aufsätze mit derselben Fassade
    const r3 = zufall(H.saat * 271 + 9);
    if (r3() < sf.anteil) {
      let Q = P, y = H.y, rest = H.h, stil: Stil | undefined; const [e0, e1] = sf.einzug, [h0, h1] = sf.hoehe ?? [.5, .7], frei = () => Q.map(() => false);
      for (let s = 0; ; s++) {
        const v = einwaerts(Q), d = s < (sf.stufen ?? 1) ? Math.min(e0 + r3() * (e1 - e0), tiefe(Q, v) * .3) : 0, letzte = d < .8 || rest < 3 * R.geschoss, hh = letzte ? rest : Math.max(R.erdgeschoss ?? R.geschoss, rest * (h0 + r3() * (h1 - h0)));
        stil = haus1(p, Q, frei(), [], H, hh, s ? zufall(H.saat * 31 + s * 977 + 5) : rnd, out, s === 0, { aufsatz: s > 0, stil, dach: letzte ? undefined : 'flach', y });
        if (letzte) return; Q = Q.map((q, i) => [q[0] + v[i][0] * d, q[1] + v[i][1] * d]); y += hh; rest -= hh;
      }
    }
  }
  haus1(p, P, P.map(() => false), L, H, H.h, rnd, out, true);
}

type Kante = { a: number[]; l: number; dx: number; dz: number; /** Wand zum Innenhof */ hof: boolean; /** Brandwand */ pt: boolean; vorn: boolean; /** freie Ecke links und rechts */ kL: boolean; kR: boolean; /** die Nachbarwand ist keine Brandwand */ freiL: boolean; freiR: boolean };

function haus1(p: Plan, P: number[][], partei: boolean[], L: number[][][], H: Haus, h: number, rnd: () => number, out: Bauwerk, erst: boolean, zus: { /** steht auf einem anderen Bau: kein Erdgeschoss, keine Tür, kein Sockel */ aufsatz?: boolean; stil?: Stil; dach?: Regeln['dach']['form']; y?: number } = {}): Stil {
  const R = p.R, T = p.T, n = P.length, nah = H.stufe < 3, auf = !!zus.aufsatz, y0 = zus.y ?? H.y, tief = auf ? 0 : H.tief ?? 0, formen = R.dach.formen;
  // Dachform: vom Aufrufer vorgegeben (Staffelgeschosse), aus `formen` gewürfelt (eigene Zufallsfolge) oder die eine Form des Bausatzes
  const formH: Regeln['dach']['form'] = zus.dach ?? (formen?.length ? (() => { const rf = zufall(H.saat * 389 + Math.round((P[0][0] * 3 + P[0][1] * 7 + h) * 10) + 3); let s = rf() * formen.reduce((x, f) => x + f[1], 0); for (const f of formen) if ((s -= f[1]) <= 0) return f[0]; return formen[0][0]; })() : R.dach.form), mans = formH === 'mansarde' && !zus.dach;
  const r2 = zufall(H.saat * 613 + Math.round((P[0][0] * 3 + P[0][1] * 7 + h) * 10) + 7), rl = zufall(H.saat * 151 + Math.round((P[0][0] * 3 + P[0][1] * 7 + h) * 10) + 11);   // eigene Zufallsfolge für alles, was nach dem ersten Bausatz dazukam: so stehen alte Bausätze wie zuvor
  const hp0 = !auf && R.hochparterre ? R.hochparterre[0] + r2() * (R.hochparterre[1] - R.hochparterre[0]) : 0, e0 = auf ? R.geschoss : (R.erdgeschoss ?? R.geschoss) + hp0;
  let ng = Math.max(1, Math.round((h - e0) / R.geschoss) + 1), k = h / (e0 + (ng - 1) * R.geschoss); if (k > 1.2) ng++; else if (k < .8 && ng > 1) ng--; k = h / (e0 + (ng - 1) * R.geschoss);
  const hE = e0 * k, hG = R.geschoss * k, hp = hp0 * k, yG = (j: number) => j === 0 ? 0 : hE + (j - 1) * hG, hJ = (j: number) => j === 0 ? hE : hG, nw = mans && ng > 1 ? ng - 1 : ng, hW = mans && ng > 1 ? yG(ng - 1) : h;
  const stil = zus.stil ?? neuerStil(p, rnd, erst ? H.farbe : undefined, ng), kanten = P.map((a, i) => { const b = P[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6; return { a, l, dx: (b[0] - a[0]) / l, dz: (b[1] - a[1]) / l }; });
  const konvex = kanten.map((e, i) => { const v = kanten[(i + n - 1) % n]; return v.dx * e.dz - v.dz * e.dx < -.2; });
  // Schauseite: die Wand zur Straße, sonst die längste freie Wand
  let vorn = -1, best = -1; kanten.forEach((e, i) => { if (partei[i]) return; let s = e.l; if (H.vorn) { const mx = e.a[0] + e.dx * e.l / 2, mz = e.a[1] + e.dz * e.l / 2, vx = H.vorn[0] - mx, vz = H.vorn[1] - mz, d = Math.hypot(vx, vz) || 1; s *= .15 + Math.max(0, (-e.dz * vx + e.dx * vz) / d); } if (s > best) { best = s; vorn = i; } });
  const wahl2 = (l: number[]) => { let s = r2() * l.reduce((x, i) => x + (T[i].gewicht ?? 1), 0); for (const i of l) if ((s -= T[i].gewicht ?? 1) <= 0) return i; return l[l.length - 1] ?? -1; };
  const istVoll = (t: Teil) => !!t.voll || t.rolle === 'erker' || t.rolle === 'arkade';
  // Teile, die an Wandart oder Fensterfamilie gebunden sind; Kronen rundum. Ohne solche Teile im Bausatz ändert sich nichts, auch keine Zufallszahl
  const gebunden = T.some(t => t.waende || t.familien || t.ab !== undefined || t.bis !== undefined), fuer = (l: number[] | undefined, st: Stil): number[] => { if (!l) return []; if (!gebunden) return l; const wn = p.arten[st.mat]?.name ?? '', fn = p.fam.find(f => f[2] === st.fam)?.[0] ?? ''; return l.filter(i => (!T[i].waende || T[i].waende!.includes(wn)) && (!T[i].familien || T[i].familien!.includes(fn)) && (T[i].ab ?? 0) <= ng && ng <= (T[i].bis ?? 99)); };
  const kronen = p.nach.krone ?? [], kRund = kronen.filter(i => T[i].rundum), kVorn = kRund.length ? kronen.filter(i => !T[i].rundum) : kronen, rundHaus = kRund.length > 0 && r2() < (R.krone ?? 0);
  const passt = (i: number, w: number, hoch: number) => i >= 0 && (istVoll(T[i]) || !!T[i].rahmen || (breiteVon(T[i]) <= w - .06 && (T[i].sitz ?? 0) + T[i].kasten[4] <= hoch - .06));
  const spiegle = (r: number[]) => { for (let i = 0; i < r.length >> 1; i++) r[r.length - 1 - i] = r[i]; return r; };
  const ort = (x: number, z: number) => { const o = [x, z, H.stufe]; out.ort = o; out.wandNah.h = out.wandFern.h = out.flach.h = o; for (const w of out.waende) w.nah.h = w.fern.h = o; };
  const NN = (m: number) => m ? out.waende[m - 1].nah : out.wandNah, NF = (m: number) => m ? out.waende[m - 1].fern : out.wandFern, dunkel = (c: number[], f: number) => [c[0] * f, c[1] * f, c[2] * f];
  // Vorkragende Geschosse (Fachwerk), Laubengang, Erker: einmal je Haus entschieden
  const vk = !auf && R.vorkrag && nw > 1 && r2() < R.vorkrag.anteil ? R.vorkrag : null, zJ = (j: number) => vk ? vk.tiefe * Math.max(0, Math.min(vk.max ?? 2, Math.min(j, nw - 1) - (vk.ab ?? 1) + 1)) : 0, zTop = zJ(nw - 1);
  const arkHaus = !auf && !!R.arkade && !!p.nach.arkade?.length && r2() < R.arkade.anteil, erkHaus = !auf && !!R.erker && !!p.nach.erker?.length && r2() < R.erker.anteil, sv = R.streuung ?? 0;
  const tech = R.technik ? (p.nach.og ?? []).filter(i => T[i].art === 'technik') : [], bw = R.brandwand, bwArt = bw?.art !== undefined ? Math.max(0, p.arten.findIndex(x => x.name === bw.art)) : -1;
  let U = 0;
  const seite = (e: Kante, rnd: () => number) => {
    const { a, l: len, dx, dz, hof } = e, nx = -dz, nz = dx, U0 = U; U += len; if (len < .08) return;
    const wahl = (l: number[], f: (t: Teil) => number = () => 1) => { let s = rnd() * l.reduce((x, i) => x + (T[i].gewicht ?? 1) * f(T[i]), 0); for (const i of l) if ((s -= (T[i].gewicht ?? 1) * f(T[i])) <= 0) return i; return l[l.length - 1] ?? -1; };
    const W = (x: number, y: number, z: number): [number, number, number] => [a[0] + dx * x + nx * z, y0 + y, a[1] + dz * x + nz * z];
    const viereck = (net: Netz, xa: number, ya: number, xb: number, yb: number, c: number[], z = 0, uv?: number[], nn?: number[], ax?: number[]) => { const q = [[xa, ya], [xb, ya], [xb, yb], [xa, yb]].map(([x, y], m) => net.p(...W(x, y, z), nn ? nn[0] : nx, nn ? nn[1] : 0, nn ? nn[2] : nz, uv ? uv[m * 2] : U0 + x, uv ? uv[m * 2 + 1] : y, c, ax ?? [0, -1, 0, hW - y])); net.idx.push(q[0], q[1], q[2], q[0], q[2], q[3]); };
    /** Viereck aus vier Punkten in Wandkoordinaten (x entlang, y hoch, z heraus), gegen den Uhrzeigersinn von der sichtbaren Seite */
    const platte = (net: Netz, A: number[], B: number[], C: number[], D: number[], c: number[]) => { const w = [A, B, C, D].map(q => W(q[0], q[1], q[2])), ux = w[1][0] - w[0][0], uy = w[1][1] - w[0][1], uz = w[1][2] - w[0][2], vx = w[2][0] - w[0][0], vy = w[2][1] - w[0][1], vz = w[2][2] - w[0][2]; let ax = uy * vz - uz * vy, ay = uz * vx - ux * vz, az = ux * vy - uy * vx; const l = Math.hypot(ax, ay, az) || 1; ax /= l; ay /= l; az /= l; const q = [A, B, C, D].map((s, m) => net.p(w[m][0], w[m][1], w[m][2], ax, ay, az, U0 + s[0] + s[2], s[1] + s[2] * .5, c, [0, -1, 0, 9])); net.idx.push(q[0], q[1], q[2], q[0], q[2], q[3]); };
    const stueck = (ti: number, x: number, y: number, st: Stil, sx = 1, sy = 1, z = 0, akz = st.akz) => { const w = W(x, y, z); out.teile[ti].push(dx * sx, 0, dz * sx, 0, 0, sy, 0, 0, nx, 0, nz, 0, w[0], w[1], w[2], 1, st.wand[0], st.wand[1], st.wand[2], akz[0], akz[1], akz[2], out.ort[0], out.ort[1], out.ort[2]); };
    const flachTeil = (ti: number, x: number, y: number, st: Stil, sx = 1, sy = 1, z = 0, akz = st.akz) => { const t = T[ti], f = t.flach; if (!f) return; const kx = t.kasten; viereck(out.flach, x + kx[0] * sx, y + kx[1] * sy, x + kx[3] * sx, y + kx[4] * sy, akz, z + .035, [f[0], f[1], f[2], f[1], f[2], f[3], f[0], f[3]], undefined, [st.wand[0], st.wand[1], st.wand[2], 0]); };   // die Wandfarbe reist in den Zusatzzahlen mit: ab Fassung 2 färbt sie auch im flachen Bild, was im Bausatz die Wandfarbe trägt
    const setze = (ti: number, x: number, y: number, st: Stil, sx = 1, sy = 1, z = 0, akz = st.akz) => { if (nah) stueck(ti, x, y, st, sx, sy, z, akz); flachTeil(ti, x, y, st, sx, sy, z, akz); };
    /** Band aus aneinandergereihten Stücken von xa bis xb */
    const lauf = (ti: number, xa: number, xb: number, y: number, st: Stil, z = 0) => { const b = T[ti].breite ?? breiteVon(T[ti]); if (xb - xa < .15) return; const m = Math.max(1, Math.round((xb - xa) / b)), sx = (xb - xa) / (m * b); for (let q = 0; q < m; q++) setze(ti, xa + q * b * sx, y, st, sx, 1, z); };
    ort(a[0] + dx * len / 2, a[1] + dz * len / 2);
    if (tief) { if (nah) viereck(NN(stil.matE), 0, -tief, len, 0, stil.wandE); viereck(NF(stil.matE), 0, -tief, len, 0, stil.wandE); }
    if (e.pt) { // Brandwand: ohne Öffnungen, auf Wunsch in eigener Farbe und Wandart
      const m = bwArt >= 0 ? bwArt : stil.mat, c = bw?.farbe ? dunkel(hex(bw.farbe), .85 + r2() * .3) : stil.wand;
      if (nah) viereck(NN(m), 0, 0, len, h, c); viereck(NF(m), 0, 0, len, h, c); return;
    }
    const hb = R.haus, grenzen = [0]; if (!hof && hb && len > hb.breite[1] * 1.3) { const m = Math.max(2, Math.round(len / (hb.breite[0] + rnd() * (hb.breite[1] - hb.breite[0])))); for (let q = 1; q < m; q++) grenzen.push(len * (q + (rnd() - .5) * .24) / m); } grenzen.push(len);
    for (let q = 0; q + 1 < grenzen.length; q++) {
      const s0 = grenzen[q], s1 = grenzen[q + 1], st = q === 0 || hof ? stil : neuerStil(p, rnd, undefined, ng), rand = R.rand ?? .45, m0 = q === 0 ? rand : rand * .55, m1 = q + 2 === grenzen.length ? rand : rand * .55, frei = s1 - s0 - m0 - m1, [f0, f1] = R.feld; ort(a[0] + dx * (s0 + s1) / 2, a[1] + dz * (s0 + s1) / 2);
      let nb = frei >= p.schmal + .1 ? Math.max(1, Math.round(frei / ((f0 + f1) / 2))) : 0; while (nb > 1 && frei / nb < f0) nb--; const w = nb ? frei / nb : 0;
      const links = q === 0 && e.kL, rechts = q + 2 === grenzen.length && e.kR, exL = (j: number) => links && e.freiL ? zJ(j) : 0, exR = (j: number) => rechts && e.freiR ? zJ(j) : 0;
      const ark = arkHaus && !hof && nb > 0 && (e.vorn || !!R.arkade!.rundum) ? R.arkade!.tiefe : 0, zS = (j: number) => j === 0 && ark ? -ark : zJ(j), mJ = (j: number) => j === 0 ? st.matE : st.mat, cJ = (j: number) => j === 0 ? st.wandE : st.wand;
      const akzV = () => sv ? dunkel(st.akz, 1 + (r2() - .5) * 2 * sv) : st.akz;
      // Fernfassung der Wand: ein Viereck je Folge von Geschossen in derselben Ebene, Wandart und Farbe
      for (let j0 = 0, j = 1; j <= nw; j++) if (j === nw || zJ(j) !== zJ(j0) || mJ(j) !== mJ(j0) || cJ(j) !== cJ(j0) || (j0 === 0 && !!ark)) {
        const ya = yG(j0), yb = j === nw ? hW : yG(j), F = NF(mJ(j0)), c = cJ(j0);
        if (j0 === 0 && ark) { viereck(F, s0, ya, s0 + m0, yb, c); viereck(F, s1 - m1, ya, s1, yb, c); viereck(F, s0 + m0, ya, s1 - m1, yb, dunkel(c, .5), -ark); }
        else viereck(F, s0 - exL(j0), ya, s1 + exR(j0), yb, c, zJ(j0));
        j0 = j;
      }
      if (ark) for (const F of nah ? [NN(st.matE), NF(st.matE)] : [NF(st.matE)]) { // Laubengang: Decke und die beiden Wangen, im Schatten
        const xa = s0 + m0, xb = s1 - m1, c = st.wandE;
        platte(F, [xa, hE, 0], [xa, hE, -ark], [xb, hE, -ark], [xb, hE, 0], dunkel(c, .38)); platte(F, [xa, 0, 0], [xa, 0, -ark], [xa, hE, -ark], [xa, hE, 0], dunkel(c, .5)); platte(F, [xb, 0, -ark], [xb, 0, 0], [xb, hE, 0], [xb, hE, -ark], dunkel(c, .5));
      }
      // Spalten planen
      const eg: number[] = Array(nb).fill(-1), tuerHier = !hof && !auf && (e.vorn || grenzen.length > 2) && nb > 0 && s1 - s0 >= (R.tueren?.wand ?? 2.4), egTeile = fuer(p.nach.eg, st).filter(i => !T[i].vorn || e.vorn), tueren = egTeile.filter(i => T[i].art === 'tuer'), sonst = hof ? egTeile.filter(i => T[i].art === 'fenster') : egTeile.filter(i => T[i].art !== 'tuer');
      if (!auf && (!hof || sonst.length)) for (let i = 0; i < nb; i++) { let t = wahl(sonst.length ? sonst : egTeile); for (let v = 0; v < 4 && !passt(t, w, hE - hp); v++) t = wahl(sonst, x => x.breit ? 0 : 1); eg[i] = passt(t, w, hE - hp) ? t : -1;
        if (i > 0 && eg[i] >= 0 && eg[i] === eg[i - 1] && T[eg[i]].art === 'laden') { const and = sonst.filter(x => x !== eg[i] && T[x].art === 'laden' && passt(x, w, hE - hp)); if (and.length) { let z = rl() * and.reduce((x, k) => x + (T[k].gewicht ?? 1), 0); for (const k of and) if ((z -= T[k].gewicht ?? 1) <= 0) { eg[i] = k; break; } } }   // zwei gleiche Läden nebeneinander: der zweite wird ein anderer Laden, wenn der Bausatz einen hat
      }
      if (st.sym) spiegle(eg);
      if (tuerHier && tueren.length) { const ab = R.tueren?.abstand ?? 1e9, anz = Math.max(1, Math.round(frei / ab)); for (let d = 0; d < anz; d++) { const i = anz === 1 && rnd() < (R.tueren?.mitte ?? .5) ? Math.floor(nb / 2) : Math.min(nb - 1, Math.floor((d + rnd()) * nb / anz)), t = wahl(tueren); if (passt(t, w, hE - hp)) eg[i] = t; } }
      // Läufe (Vordach, Balkonband, Schilderband): je Abschnitt ausgewürfelt; `reihe` bestimmt die Fensterfamilie des Geschosses darüber
      const laeufe = (p.nach.lauf ?? []).filter(ti => !hof && (!T[ti].vorn || e.vorn) && (!gebunden || fuer([ti], st).length > 0) && r2() < (T[ti].anteil ?? 1)).map(ti => ({ ti, js: (T[ti].ebene ?? [1]).map(v => v < 0 ? nw + v : v).filter(j => j >= 0 && j <= nw && (j < nw || !T[ti].reihe)) }));   // ein Lauf mit eigener Fensterreihe braucht ein Geschoss darüber
      const reiheFam = (j: number) => { for (const l of laeufe) if (T[l.ti].reihe && l.js.includes(j)) { const f = (p.nach.og ?? []).filter(i => T[i].familie === T[l.ti].reihe); if (f.length) return f; } return null; };
      const balkonSpalte = st.balkon && nb && !hof ? Math.floor(nb / 2) : -1, balkone = (p.nach.og ?? []).filter(i => T[i].balkon);
      const ogReihe = (j: number): number[] => {
        if (tech.length && (j % R.technik!.jede === 0 || j === ng - 1)) { const t = wahl2(tech); return Array(nb).fill(t); }
        const dgs = p.nach.dg ?? [], oben = j === ng - 1 && ((ng >= 3 && st.dg) || mans) && dgs.length > 0, lf = reiheFam(j), fam = lf ?? (oben ? dgs : j === 1 && st.edel && !hof ? st.edel : st.fam);
        const r = Array.from({ length: nb }, () => { let t = wahl(fam); if (!passt(t, w, hJ(j))) t = wahl(fam); return passt(t, w, hJ(j)) ? t : -1; }); if (st.sym) spiegle(r);
        if (balkonSpalte >= 0 && !oben && !lf && (R.balkonGeschosse ?? [1, 2]).includes(j) && balkone.length) { const t = wahl(balkone); if (passt(t, w, hJ(j))) r[balkonSpalte] = t; }
        return r;
      };
      // Erker: eine Spalte über mehrere Geschosse
      const erk = erkHaus && !hof && e.vorn && nb > 0 ? R.erker! : null, eSp = erk ? (erk.spalte === 'mitte' || nb < 2 ? Math.floor(nb / 2) : r2() < .5 ? 0 : nb - 1) : -1, eBis = erk ? Math.min(erk.bis, nw - 1) : -1;
      if (erk && erk.von === 0 && eg[eSp] >= 0 && T[eg[eSp]].art === 'tuer' && nb > 1) { const o = eSp === 0 ? nb - 1 : 0; [eg[eSp], eg[o]] = [eg[o], eg[eSp]]; }
      const hf = hof ? R.hof?.fenster ?? .75 : 1, keller = !auf && !hof && hp > .5 && !ark ? p.nach.keller ?? [] : [], kLuecken: number[][] = [], reihen: number[][] = [];
      for (let j = 0; j < ng; j++) {
        const reihe = j === 0 && !auf ? eg : ogReihe(j), ya = yG(j), yb = ya + hJ(j), dach = j >= nw, zj = zJ(j), zs = zS(j), net = NN(mJ(j)), c = cJ(j), hpj = j === 0 ? hp : 0; reihen.push(reihe);
        if (hof) for (let i = 0; i < nb; i++) if (rnd() >= hf) reihe[i] = -1;
        if (erk && j >= erk.von && j <= eBis && !dach) { const l = p.nach.erker!.filter(i => !T[i].art || T[i].art === (j === 0 ? 'eg' : 'og')); if (l.length) reihe[eSp] = wahl2(l); }
        if (nah && !dach) { viereck(net, s0 - exL(j), ya, s0 + m0, yb, c, zj); viereck(net, s1 - m1, ya, s1 + exR(j), yb, c, zj); if (!nb) viereck(net, s0 + m0, ya, s1 - m1, yb, c, zj); }
        for (let i = 0; i < nb; i++) {
          const ti = reihe[i], xa = s0 + m0 + i * w, cx = xa + w / 2, t = ti >= 0 ? T[ti] : null, rm = !!t && !!t.rahmen && !istVoll(t), rsx = rm ? w / (t!.breite ?? breiteVon(t!)) : 1, rsy = rm ? hJ(j) / (t!.kasten[4] - t!.kasten[1] || 1) : 1, ys = rm ? ya - t!.kasten[1] * rsy : ya + hpj + (t?.sitz ?? 0);
          if (j === 0 && ark) { const ai = wahl2(p.nach.arkade!), at = T[ai]; setze(ai, cx, ya - at.kasten[1] * (hJ(0) / (at.kasten[4] - at.kasten[1] || 1)), st, w / (at.breite ?? breiteVon(at)), hJ(0) / (at.kasten[4] - at.kasten[1] || 1)); }
          if (t && istVoll(t)) { const sy = hJ(j) / (t.kasten[4] - t.kasten[1] || 1); setze(ti, cx, ya - t.kasten[1] * sy, st, w / (t.breite ?? breiteVon(t)), sy, zs, akzV()); continue; }
          if (t) setze(ti, cx, ys, st, rsx, rsy, zs, akzV());
          if (t && t.art === 'tuer' && hp > .25 && p.nach.treppe?.length) { const si = wahl2(p.nach.treppe), s = T[si]; setze(si, cx, ya, st, 1, (hp + (t.sitz ?? 0)) / (s.kasten[4] || 1), zs); }
          let kt: Teil | null = null; if (keller.length && j === 0 && t?.art !== 'tuer' && r2() < .7) { const ki = wahl2(keller), kk = T[ki]; if ((kk.sitz ?? 0) + kk.kasten[4] < hp - .08 && breiteVon(kk) <= w - .06) { kt = kk; setze(ki, cx, ya + (kk.sitz ?? 0), st, 1, 1, zs); kLuecken.push([cx + kk.kasten[0] - .02, cx + kk.kasten[3] + .02]); } }
          if (!nah || dach) continue;
          const cw = j === 0 && ark ? dunkel(c, .55) : c;
          if (!t?.loch && !kt?.loch) { viereck(net, xa, ya, xa + w, yb, cw, zs); continue; }
          const pts = [xa, ya, xa + w, ya, xa + w, yb, xa, yb], cut: number[] = []; for (const [lt, ly0] of [[t, ys], [kt, ya + (kt?.sitz ?? 0)]] as [Teil | null, number][]) if (lt?.loch) { cut.push(pts.length / 2); const fx = lt === t ? rsx : 1, fy = lt === t ? rsy : 1; for (const [lx, ly] of lt.loch) pts.push(cx + lx * fx, ly0 + ly * fy); }
          const tri = earcut(pts, cut), i0 = net.pos.length / 3, hb2 = t?.loch ? Math.floor((Math.max(...t.loch.map(q => Math.abs(q[0]))) * rsx + .14) * 100) + rnd() * .98 : 0, bank = rm && t?.loch ? ys + Math.min(...t.loch.map(q => q[1])) * rsy : ys, unter = rm ? Math.max(.35, bank - ya) : Math.max(.35, t?.sitz ?? 0);
          for (let v = 0; v < pts.length; v += 2) net.p(...W(pts[v], pts[v + 1], zs), nx, 0, nz, U0 + pts[v], pts[v + 1], cw, t?.loch ? [pts[v] - cx, (bank - pts[v + 1]) / unter, hb2, hW - pts[v + 1]] : [0, -1, 0, hW - pts[v + 1]]);
          for (let v = 0; v < tri.length; v += 3) { const A = tri[v], B = tri[v + 1], C = tri[v + 2], fl = (pts[B * 2] - pts[A * 2]) * (pts[C * 2 + 1] - pts[A * 2 + 1]) - (pts[C * 2] - pts[A * 2]) * (pts[B * 2 + 1] - pts[A * 2 + 1]); if (fl > 0) net.idx.push(i0 + A, i0 + B, i0 + C); else net.idx.push(i0 + A, i0 + C, i0 + B); }
        }
        // Vorkragung: Untersicht, Balkenlage und geschlossene Wangen zur Brandwand
        if (j > 0 && j < nw && zj > zJ(j - 1)) {
          const z0 = zJ(j - 1), xa = s0 - exL(j), xb = s1 + exR(j); for (const F of nah ? [net, NF(mJ(j))] : [NF(mJ(j))]) platte(F, [xa, ya, zj], [xa, ya, z0], [xb, ya, z0], [xb, ya, zj], dunkel(c, .45));
          for (const ti of (p.nach.kragband ?? []).slice(0, 1)) lauf(ti, xa, xb, ya, st, z0);
        }
        if (zj > 0 && !dach) for (const F of nah ? [net, NF(mJ(j))] : [NF(mJ(j))]) { if (q === 0 && !e.freiL) platte(F, [s0, ya, 0], [s0, ya, zj], [s0, yb, zj], [s0, yb, 0], c); if (q + 2 === grenzen.length && !e.freiR) platte(F, [s1, ya, zj], [s1, ya, 0], [s1, yb, 0], [s1, yb, zj], c); }
      }
      // Bänder: Sockel (an Türen und Läden unterbrochen), Gurt, Traufgesims
      const vor = (ti: number) => T[ti].kasten[5];
      if (!ark && !auf && !hof) for (const ti of fuer(p.nach.sockel, st).slice(0, 1)) { const hs = T[ti].kasten[4]; let x = s0 - (links ? vor(ti) : 0); const luecken = (eg.map((t, i) => t >= 0 && (T[t].sitz ?? 0) + hp < hs ? [s0 + m0 + (i + .5) * w + T[t].kasten[0] - .02, s0 + m0 + (i + .5) * w + T[t].kasten[3] + .02] : null).filter(Boolean) as number[][]).concat(kLuecken).sort((u, v) => u[0] - v[0]); for (const [la, lb] of luecken) { lauf(ti, x, la, 0, st); x = lb; } lauf(ti, x, s1 + (rechts ? vor(ti) : 0), 0, st); }
      if (st.band && !hof) for (const ti of fuer(p.nach.band, st).slice(0, 1)) for (let j = 1; j < (R.baender === 'alle' ? nw : Math.min(2, nw)); j++) lauf(ti, s0 - (links ? vor(ti) : 0) - exL(j), s1 + (rechts ? vor(ti) : 0) + exR(j), yG(j), st, zJ(j));
      for (const l of laeufe) for (const j of l.js) lauf(l.ti, s0 - (links ? vor(l.ti) : 0) - exL(j), s1 + (rechts ? vor(l.ti) : 0) + exR(j), j === nw ? hW : yG(j), st, zJ(Math.min(j, nw - 1)));
      for (const ti of fuer(p.nach.sims, st).slice(0, 1)) lauf(ti, s0 - (links ? vor(ti) : 0) - exL(nw - 1), s1 + (rechts ? vor(ti) : 0) + exR(nw - 1), hW, st, zTop);
      const krone = (ti: number) => { if (T[ti].reihen) lauf(ti, s0 - exL(nw - 1), s1 + exR(nw - 1), hW, st, zTop); else { const sx = (s1 - s0) / (T[ti].breite ?? breiteVon(T[ti])); setze(ti, s0, hW, st, sx, T[ti].gleich ? sx : 1, zTop); } };
      if (e.vorn && p.nach.krone && rnd() < (R.krone ?? 0)) { const l = fuer(kVorn, st); if (l.length) krone(wahl(l)); }
      if (rundHaus) { const l = fuer(kRund, st); if (l.length) krone(wahl2(l)); }
      if (!hof) for (const ti of fuer(p.nach.ecke, st)) { const b = breiteVon(T[ti]), he = T[ti].kasten[4] - T[ti].kasten[1] || 1; for (let j = 0; j < nw; j++) { if (links) setze(ti, s0 + b / 2 - exL(j), yG(j), st, 1, hJ(j) / he, zJ(j)); if (rechts) setze(ti, s1 - b / 2 + exR(j), yG(j), st, 1, hJ(j) / he, zJ(j)); } break; }
      if (erk && eBis >= erk.von) { const sxE = (ti: number) => w / (T[ti].breite ?? breiteVon(T[ti])), cx = s0 + m0 + (eSp + .5) * w; for (const ti of (p.nach.erkerdach ?? []).slice(0, 1)) setze(ti, cx, eBis + 1 >= nw ? hW : yG(eBis + 1), st, sxE(ti), 1, zJ(eBis)); if (erk.von > 0) for (const ti of (p.nach.erkerfuss ?? []).slice(0, 1)) setze(ti, cx, yG(erk.von), st, sxE(ti), 1, zJ(erk.von)); }
      // Anbauten: Laternen, Klimageräte, Schilder, Markisen, Wäsche, Fallrohre
      for (const ti of fuer(p.nach.anbau, st)) {
        const t = T[ti], wo = t.geschosse ?? 'eg', ha = t.hoehe ?? 2.8, an = t.anteil ?? .05, platz = t.platz, stell = (x: number, y: number, z: number, sy = 1) => { if (nah) stueck(ti, x, y, st, 1, sy, z); if (t.fern) flachTeil(ti, x, y, st, 1, sy, z); };
        if (!platz) { if (nah && !hof) for (let j = 0; j < nw; j++) { if ((wo === 'eg' && j > 0) || (wo === 'og' && j === 0) || ha > hJ(j) - .2) continue; for (let i = 1; i < nb; i++) if (rnd() < an) stueck(ti, s0 + m0 + i * w, yG(j) + ha, st, 1, 1, zS(j)); } continue; }
        if (hof && !t.hof) continue;
        if (platz === 'rand') { for (const [x, da] of [[s0 + .16, true], [s1 - .16, q + 2 === grenzen.length]] as [number, boolean][]) if (da && r2() < an) stell(x, 0, zJ(0), t.dehnen ? hW / (t.kasten[4] - t.kasten[1] || 1) : 1); continue; }
        for (let j = 0; j < nw; j++) {
          if ((wo === 'eg' && j > 0) || (wo === 'og' && j === 0) || (j === 0 && ark)) continue;
          if (platz === 'grenze') { for (let i = 1; i < nb; i++) if (r2() < an) stell(s0 + m0 + i * w, yG(j) + ha, zS(j)); continue; }
          for (let i = 0; i < nb; i++) { const o = reihen[j]?.[i] ?? -1, ot = o >= 0 ? T[o] : null, cx = s0 + m0 + (i + .5) * w; if (i === eSp && erk && j >= erk.von && j <= eBis) continue; if (platz === 'fenster' && (!ot || !ot.loch || istVoll(ot) || ot.rahmen || ot.balkon)) continue; if (r2() < an) stell(cx, platz === 'fenster' ? yG(j) + (j === 0 ? hp : 0) + (ot!.sitz ?? 0) + ha : yG(j) + ha, zS(j)); }
        }
      }
    }
  };
  kanten.forEach((e, i) => seite({ ...e, hof: false, pt: partei[i], vorn: i === vorn, kL: konvex[i], kR: konvex[(i + 1) % n], freiL: !partei[(i + n - 1) % n], freiR: !partei[(i + 1) % n] }, rnd));
  // Innenhöfe: schlichte Wände mit einfachen Fenstern, aus eigener Zufallsfolge
  const rh = zufall(H.saat * 53 + 11);
  for (const ring of L) ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l >= .1) seite({ a, l, dx: (b[0] - a[0]) / l, dz: (b[1] - a[1]) / l, hof: true, pt: false, vorn: false, kL: false, kR: false, freiL: true, freiR: true }, rh); });
  ort(P.reduce((s, q) => s + q[0], 0) / n, P.reduce((s, q) => s + q[1], 0) / n);
  dach(p, zTop ? aussen(P, partei.map(x => x ? 0 : zTop)) : P, partei, L, y0 + hW, mans && ng > 1 ? hJ(ng - 1) : 0, rnd, out, nah, stil, vorn, formH, r2, ng);
  return stil;
}

/** Dach über einem Hausumriss. yT = Wandkrone. mansHoehe > 0: erst eine steile Dachfläche dieser Höhe, darauf das flache Dach */
function dach(p: Plan, P: number[][], partei: boolean[], L: number[][][], yT: number, mansHoehe: number, rnd: () => number, out: Bauwerk, nah: boolean, st: Stil, vorn = -1, form: Regeln['dach']['form'] = p.R.dach.form, r2: () => number = rnd, ng = 0) {
  const R = p.R.dach, N = out.dach, c = R.farben?.length ? hex(R.farben[Math.floor(r2() * R.farben.length) % R.farben.length]) : p.dachF, tan = Math.tan(R.neigung * Math.PI / 180), ue = R.ueberstand, n = P.length, flachD = form === 'flach';
  const wnD = p.arten[st.mat]?.name ?? '', fnD = p.fam.find(f => f[2] === st.fam)?.[0] ?? '', alle = (p.nach.dach ?? []).filter(i => (!p.T[i].waende || p.T[i].waende!.includes(wnD)) && (!p.T[i].familien || p.T[i].familien!.includes(fnD)) && (!ng || ((p.T[i].ab ?? 0) <= ng && ng <= (p.T[i].bis ?? 99)))), kamine = alle.filter(i => p.T[i].art !== 'gaube' && (!p.T[i].nur || (p.T[i].nur === 'flach') === flachD)), gauben = nah && R.gauben && !flachD ? alle.filter(i => p.T[i].art === 'gaube') : [];
  const WN = st.mat ? out.waende[st.mat - 1].nah : out.wandNah, WF = st.mat ? out.waende[st.mat - 1].fern : out.wandFern;
  const drei = (A: number[], B: number[], C: number[], uv: number[], net = N, farbe = c) => { const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const i = [A, B, C].map((q, m) => net.p(q[0], q[1], q[2], nx, ny, nz, uv[m * 2], uv[m * 2 + 1], farbe, [0, -1, 0, 9])); net.idx.push(i[0], i[1], i[2]); };
  /** Schräge Fläche über der Traufkante A-B hinauf zu D-C, Ziegelreihen parallel zur Traufe */
  const schraege = (A: number[], B: number[], C: number[], D: number[]) => { const l = Math.hypot(B[0] - A[0], B[2] - A[2]) || 1, ex = (B[0] - A[0]) / l, ez = (B[2] - A[2]) / l, uv = (q: number[]) => [(q[0] - A[0]) * ex + (q[2] - A[2]) * ez, Math.hypot((q[0] - A[0]) * -ez + (q[2] - A[2]) * ex, q[1] - A[1])]; drei(A, B, C, [...uv(A), ...uv(B), ...uv(C)]); drei(A, C, D, [...uv(A), ...uv(C), ...uv(D)]); };
  const deckel = (ring: number[][], loecher: number[][][], y: number, farbe = c) => { const fl = ring.flat(), cut: number[] = []; for (const l of loecher) { cut.push(fl.length / 2); fl.push(...l.flat()); } const t = earcut(fl, cut), i0 = N.pos.length / 3; for (let i = 0; i < fl.length; i += 2) N.p(fl[i], y, fl[i + 1], 0, 1, 0, fl[i], fl[i + 1], farbe); for (let i = 0; i < t.length; i += 3) { const A = t[i], B = t[i + 1], C = t[i + 2], o = (fl[B * 2] - fl[A * 2]) * (fl[C * 2 + 1] - fl[A * 2 + 1]) - (fl[C * 2] - fl[A * 2]) * (fl[B * 2 + 1] - fl[A * 2 + 1]); if (o < 0) N.idx.push(i0 + A, i0 + B, i0 + C); else N.idx.push(i0 + A, i0 + C, i0 + B); } };
  const stelle = (ti: number, x: number, y: number, z: number, dx: number, dz: number) => { out.teile[ti].push(dx, 0, dz, 0, 0, 1, 0, 0, -dz, 0, dx, 0, x, y, z, 1, st.wand[0], st.wand[1], st.wand[2], st.akz[0], st.akz[1], st.akz[2], out.ort[0], out.ort[1], out.ort[2]); };
  const aufbau = (x: number, y: number, z: number, dx: number, dz: number, steig = tan) => { if (!nah || !kamine.length) return; let s = rnd() * kamine.reduce((a, i) => a + (p.T[i].gewicht ?? 1), 0), ti = kamine[0]; for (const i of kamine) if ((s -= p.T[i].gewicht ?? 1) <= 0) { ti = i; break; }
    const lt = p.T[ti]; if (lt.art === 'liegend' && lt.neigung !== undefined) { const th = Math.atan(steig) - lt.neigung * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th); out.teile[ti].push(dx, 0, dz, 0, -dz * sn, cs, dx * sn, 0, -dz * cs, -sn, dx * cs, 0, x, y, z, 1, st.wand[0], st.wand[1], st.wand[2], st.akz[0], st.akz[1], st.akz[2], out.ort[0], out.ort[1], out.ort[2]); return; }   // um die Traufrichtung auf die wirkliche Neigung gekippt
    stelle(ti, x, y, z, dx, dz); };
  const mitGauben = gauben.length > 0 && r2() < R.gauben!.anteil && !mansHoehe; // Mansarde: das Mansardgeschoss trägt die dg-Teile, darüber keine Gauben
  /** Gauben entlang der Traufkante a→b, um `rein` Meter nach innen versetzt, Fuß auf Höhe y; sie schauen nach außen */
  const gaubenAn = (a: number[], b: number[], rein: number, y: number, grat = false) => { if (!mitGauben) return; const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l;
    // an Kanten, die in Graten enden (Walm), bleibt an beiden Enden Platz: sonst ragt der Gaubenkörper hinter dem Grat aus der Nachbarfläche
    const M = grat ? rein + .2 + Math.max(...gauben.map(i => Math.max(0, -p.T[i].kasten[2]) + (p.T[i].kasten[3] - p.T[i].kasten[0]) / 2)) : 0, frei = l - 2 * M, m = grat ? (frei < 0 ? 0 : Math.max(1, Math.round(frei / R.gauben!.abstand))) : Math.max(0, Math.round((l - 1.2) / R.gauben!.abstand));
    for (let q = 0; q < m; q++) { const t = grat ? (M + (q + .5) / m * frei) / l : (q + .5) / m; let s = r2() * gauben.reduce((x, i) => x + (p.T[i].gewicht ?? 1), 0), gi = gauben[0]; for (const i of gauben) if ((s -= p.T[i].gewicht ?? 1) <= 0) { gi = i; break; } stelle(gi, a[0] + (b[0] - a[0]) * t + dz * rein, y, a[1] + (b[1] - a[1]) * t - dx * rein, dx, dz); } };
  const anzahl = Math.min(3, Math.floor((R.kamine ?? 0) + rnd()));
  if (flachD) { // Flachdach hinter einer Brüstung
    const att = R.attika ?? .6, v = einwaerts(P), d = Math.min(.25, tiefe(P, v) * .4), I = P.map((q, i) => [q[0] + v[i][0] * d, q[1] + v[i][1] * d]), IL = L.map(l => { const w = einwaerts(l); return l.map((q, i) => [q[0] + w[i][0] * d, q[1] + w[i][1] * d]); });
    [P, ...L].forEach((ring, ri) => { const inn = ri ? IL[ri - 1] : I; ring.forEach((a, i) => { const j = (i + 1) % ring.length, b = ring[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; for (const net of nah ? [WN, WF] : [WF]) { const q = [[a, yT], [b, yT], [b, yT + att], [a, yT + att]].map(([pt, y], m) => net.p((pt as number[])[0], y as number, (pt as number[])[1], -(b[1] - a[1]) / l, 0, (b[0] - a[0]) / l, m === 1 || m === 2 ? l : 0, (y as number) - yT + 30, st.wand, [0, -1, 0, 9])); net.idx.push(q[0], q[1], q[2], q[0], q[2], q[3]); } const A = [a[0], yT + att, a[1]], B = [b[0], yT + att, b[1]], C = [inn[j][0], yT + att, inn[j][1]], D = [inn[i][0], yT + att, inn[i][1]]; drei(A, B, C, [0, 0, l, 0, l, d], N, [.62, .62, .6]); drei(A, C, D, [0, 0, l, d, 0, d], N, [.62, .62, .6]); schraege([inn[j][0], yT + .12, inn[j][1]], [inn[i][0], yT + .12, inn[i][1]], D, C); }); });
    deckel(I, IL, yT + .12);
    for (let k = 0; k < anzahl; k++) { const a = I[Math.floor(rnd() * I.length)], m = I.reduce((s, q) => [s[0] + q[0] / I.length, s[1] + q[1] / I.length], [0, 0]), t = .25 + rnd() * .5; aufbau(a[0] + (m[0] - a[0]) * t, yT + .12, a[1] + (m[1] - a[1]) * t, 1, 0, 0); }
    return;
  }
  let B = P, yB = yT; const soffit = (ring: number[][], v: number[][]) => ring.forEach((a, i) => { const j = (i + 1) % ring.length, b = ring[j], ya = yB + .04 - ue * tan; schraege([b[0], yB, b[1]], [a[0], yB, a[1]], [a[0] - v[i][0] * ue, ya, a[1] - v[i][1] * ue], [b[0] - v[j][0] * ue, ya, b[1] - v[j][1] * ue]); });
  if (mansHoehe > 0) { // Mansarde: steile Fläche bis zur Kante, darüber flach geneigt weiter
    const v = einwaerts(P), d = Math.min(mansHoehe * .32, tiefe(P, v) * .5), M = P.map((q, i) => [q[0] + v[i][0] * d, q[1] + v[i][1] * d]);
    P.forEach((a, i) => { const j = (i + 1) % n, b = P[j]; if (!partei[i]) schraege([a[0], yT, a[1]], [b[0], yT, b[1]], [M[j][0], yT + mansHoehe, M[j][1]], [M[i][0], yT + mansHoehe, M[i][1]]); });
    B = M; yB = yT + mansHoehe;
  }
  /** Satteldach über einem Viereck, Giebel an den Kanten g und g + 2. og: Überstand am Giebel; ohne Angabe die alte Form (Traufüberstand läuft am Giebel schräg aus) */
  const sattel = (B: number[][], yB: number, g: number, ue: number, og: number | undefined, pt: boolean[], kamin: boolean) => {
    const len = (i: number) => Math.hypot(B[(i + 1) % 4][0] - B[i % 4][0], B[(i + 1) % 4][1] - B[i % 4][1]);
    const mitte = (i: number) => [(B[i % 4][0] + B[(i + 1) % 4][0]) / 2, (B[i % 4][1] + B[(i + 1) % 4][1]) / 2], hoch = Math.min(7, (len(g) + len(g + 2)) / 4 * tan), v = einwaerts(B);
    const F = [mitte(g), mitte(g + 2)].map(m => [m[0], yB + .04 + hoch, m[1]]);
    if (og === undefined) for (const e of [g + 1, g + 3]) { const i = e % 4, j = (i + 1) % 4, ya = yB + .04 - ue * tan, A = [B[i][0] - v[i][0] * ue, ya, B[i][1] - v[i][1] * ue], Bq = [B[j][0] - v[j][0] * ue, ya, B[j][1] - v[j][1] * ue]; schraege(A, Bq, e === g + 1 ? F[1] : F[0], e === g + 1 ? F[0] : F[1]); schraege([B[j][0], yB, B[j][1]], [B[i][0], yB, B[i][1]], A, Bq); }
    else {
      const aus = (i: number) => { const a = B[i % 4], b = B[(i + 1) % 4], l = len(i) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; }, o = [pt[g % 4] ? 0 : og, pt[(g + 2) % 4] ? 0 : og], ng = [aus(g), aus(g + 2)], G = F.map((f, m) => [f[0] + ng[m][0] * o[m], f[1], f[2] + ng[m][1] * o[m]]);
      for (const e of [g + 1, g + 3]) {
        const i = e % 4, j = (i + 1) % 4, nn = aus(i), u = pt[i] ? .02 : ue, ya = yB + .04 - u * tan, mi = e === g + 1 ? 0 : 1, mj = 1 - mi;   // Ecke i gehört zum Giebel mi, Ecke j zum Giebel mj
        const A0 = [B[i][0] + nn[0] * u, ya, B[i][1] + nn[1] * u], B0 = [B[j][0] + nn[0] * u, ya, B[j][1] + nn[1] * u], A = [A0[0] + ng[mi][0] * o[mi], ya, A0[2] + ng[mi][1] * o[mi]], Bq = [B0[0] + ng[mj][0] * o[mj], ya, B0[2] + ng[mj][1] * o[mj]];
        schraege(A, Bq, G[mj], G[mi]); if (u > .05) schraege([B[j][0], yB, B[j][1]], [B[i][0], yB, B[i][1]], A0, B0);
      }
    }
    for (const [e, f] of [[g, F[0]], [g + 2, F[1]]] as [number, number[]][]) { const i = e % 4, j = (i + 1) % 4, l = len(i); for (const net of nah ? [WN, WF] : [WF]) drei([B[i][0], yB, B[i][1]], [B[j][0], yB, B[j][1]], f, [0, 40, l, 40, l / 2, 40 + hoch], net, st.wand); }
    if (kamin) for (let k = 0; k < anzahl; k++) { const e = (g + 1 + 2 * Math.floor(rnd() * 2)) % 4, a = B[e], b = B[(e + 1) % 4], t = .2 + rnd() * .6, s = .45 + rnd() * .35, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t, m = [(F[0][0] + F[1][0]) / 2, (F[0][2] + F[1][2]) / 2], l = len(e) || 1; aufbau(x + (m[0] - x) * s * .9, yB + hoch * s * .9, z + (m[1] - z) * s * .9, (b[0] - a[0]) / l, (b[1] - a[1]) / l, hoch / ((len(g) + len(g + 2)) / 4 || 1)); }
    if (kamin) for (const e of [g + 1, g + 3]) { const i = e % 4, j = (i + 1) % 4; if (!pt[i]) { const rein = len(g) / 2 * (R.gauben?.hoch ?? .3); gaubenAn(B[i], B[j], rein, yB + .04 + rein * tan); } }
  };
  const giebel = partei.some(Boolean) || form === 'sattel' || form === 'giebel';
  if (giebel && B.length === 4 && !L.length) { // Satteldach über einem Viereck: Giebel an den Brandwänden bzw. an den kurzen Seiten
    const len = (i: number) => Math.hypot(B[(i + 1) % 4][0] - B[i][0], B[(i + 1) % 4][1] - B[i][1]);
    let g = partei[0] || partei[2] ? 0 : partei[1] || partei[3] ? 1 : len(0) + len(2) < len(1) + len(3) ? 0 : 1; if (form === 'giebel' && !partei.some(Boolean)) g = 1 - g;
    const strasse = !!R.zurStrasse && vorn >= 0; if (strasse) g = vorn % 2;
    sattel(B, yB, g, ue, R.ortgang ?? (strasse ? 0 : undefined), strasse || R.ortgang !== undefined ? partei : [false, false, false, false], true);
    return;
  }
  // Walmdach über beliebigem Umriss: alle Kanten wandern nach innen, bis die erste verschwindet
  const ringe = [B, ...L], vs = ringe.map(einwaerts), dVoll = Math.min(Math.min(luft(ringe), ...ringe.map((r, i) => tiefe(r, vs[i]))) * .96, 7 / Math.max(tan, .05)), fw = form === 'fusswalm' && B.length === 4 && !L.length, d = fw ? dVoll * (R.walm ?? .5) : dVoll, yt = yB + .04 + d * tan, ya = yB + .04 - ue * tan;
  const oben = ringe.map((r, k) => r.map((q, i) => [q[0] + vs[k][i][0] * d, q[1] + vs[k][i][1] * d]));
  if (R.schwung) ringe.forEach((r, k) => r.forEach((a, i) => { // geschwungenes Dach Ostasiens: zur Traufe hin flacher, die Ecken heben sich
    const j = (i + 1) % r.length, b = r[j], v = vs[k], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, zone = Math.min(l * .38, 3.4) / l, S = nah ? [0, zone * .35, zone, 1 - zone, 1 - zone * .35, 1] : [0, zone, 1 - zone, 1], K = nah ? 4 : 2, schief = Math.hypot(d + ue, d * tan);
    const pt = (s: number, q: number): number[] => { const u = q / K, off = -ue + (d + ue) * u, ax = a[0] + v[i][0] * off, az = a[1] + v[i][1] * off, bx = b[0] + v[j][0] * off, bz = b[1] + v[j][1] * off, m = Math.min(s, 1 - s) / zone, y = off >= 0 ? d * tan * (off / d) ** 1.5 : off * tan * .3; return [ax + (bx - ax) * s, yB + .04 + y + R.schwung! * (1 - u) ** 2 * (m < 1 ? (1 - m) ** 2 : 0), az + (bz - az) * s]; };
    for (let q = 0; q < K; q++) for (let m = 0; m + 1 < S.length; m++) { const A = pt(S[m], q), Bq = pt(S[m + 1], q), C = pt(S[m + 1], q + 1), D = pt(S[m], q + 1), u0 = S[m] * l, u1 = S[m + 1] * l, v0 = q / K * schief, v1 = (q + 1) / K * schief; drei(A, Bq, C, [u0, v0, u1, v0, u1, v1]); drei(A, C, D, [u0, v0, u1, v1, u0, v1]); }
  }));
  else ringe.forEach((r, k) => { r.forEach((a, i) => { const j = (i + 1) % r.length, b = r[j], v = vs[k]; schraege([a[0] - v[i][0] * ue, ya, a[1] - v[i][1] * ue], [b[0] - v[j][0] * ue, ya, b[1] - v[j][1] * ue], [oben[k][j][0], yt, oben[k][j][1]], [oben[k][i][0], yt, oben[k][i][1]]); }); if (ue > .02) soffit(r, vs[k]); });
  if (fw) { const O = oben[0], l0 = Math.hypot(O[1][0] - O[0][0], O[1][1] - O[0][1]), l1 = Math.hypot(O[2][0] - O[1][0], O[2][1] - O[1][1]); sattel(O, yt - .04, l0 < l1 ? 0 : 1, .1, R.ortgang ?? .15, [false, false, false, false], false); }
  else deckel(oben[0], oben.slice(1), yt);
  for (let k = 0; k < anzahl; k++) { const i = Math.floor(rnd() * B.length), j = (i + 1) % B.length, a = B[i], b = B[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, t = .25 + rnd() * .5, s = .35 + rnd() * .4, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t, ox = oben[0][i][0] + (oben[0][j][0] - oben[0][i][0]) * t, oz = oben[0][i][1] + (oben[0][j][1] - oben[0][i][1]) * t; if (l > 2.5) aufbau(x + (ox - x) * s, yB + d * tan * s, z + (oz - z) * s, (b[0] - a[0]) / l, (b[1] - a[1]) / l); }
  if (mitGauben) B.forEach((a, i) => { const b = B[(i + 1) % B.length]; if (!partei[i] && Math.hypot(b[0] - a[0], b[1] - a[1]) > 3) { const rein = d * (R.gauben!.hoch ?? .3); gaubenAn(a, b, rein, yB + .04 + rein * tan, true); } });
}

/** Baut viele Häuser auf einmal und teilt sie in Zellen von `zelle` Metern, damit die Seite ferne Zellen flach zeichnen kann. Für den Worker */
export function baueAlle(p: Plan, haeuser: Haus[], zelle = 48): { zellen: Gepackt[]; transfer: ArrayBuffer[] } {
  const m = new Map<string, Haus[]>(); for (const h of haeuser) { let x = 0, z = 0; const n = h.ring.length / 2; for (let i = 0; i < h.ring.length; i += 2) { x += h.ring[i] / n; z += h.ring[i + 1] / n; } const k = Math.floor(x / zelle) + ':' + Math.floor(z / zelle); m.set(k, [...(m.get(k) ?? []), h]); }
  const zellen: Gepackt[] = [], transfer: ArrayBuffer[] = [];
  for (const l of m.values()) { const o = sammler(p); for (const h of l.sort((a, b) => a.stufe - b.stufe)) baue(p, h, o); const r = packe(o); zellen.push(r.g); transfer.push(...r.transfer); }
  return { zellen, transfer };
}

/** Entfernung eines Hauses vom Weg in Metern: bis hier Ring 0, 1, 2; dahinter Ring 3 (immer flach) */
export const RINGE = [20, 45, 90];
export const stufeFuer = (abstand: number): 0 | 1 | 2 | 3 => abstand < RINGE[0] ? 0 : abstand < RINGE[1] ? 1 : abstand < RINGE[2] ? 2 : 3;
/** Was jede Grafikstufe bekommt. nah: so viele Ringe werden plastisch gezeichnet, aber nur in Zellen näher als `weit` Meter am Betrachter.
 *  gross: Teile-Bild mit 2048 statt 1024 Punkten. voll: Relief, Glanz und Glas; sonst nur Farbe. schatten: Fenster und Balkone werfen Schatten */
export const STUFEN = [
  { nah: 0, weit: 0, gross: false, voll: false, schatten: false },
  { nah: 1, weit: 36, gross: false, voll: true, schatten: false },
  { nah: 2, weit: 70, gross: true, voll: true, schatten: false },
  { nah: 3, weit: 110, gross: true, voll: true, schatten: true },
] as const;
