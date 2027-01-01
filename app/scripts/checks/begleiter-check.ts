// Prüft das Führen der Begleittiere ohne Browser: node scripts/checks/begleiter-check.ts [hund|lama|giraffe|elefant …]. Für jedes Tier zu Fuß und am Rad: alle Tempi bis 60 km/h, Kurven, Hänge, Gasse, Pause, zu zweit.
// Misst: Leine im Körper, Leine zu lang oder gerissen, Abstand Tier zu Person, Tier in der Wand, Fußrutschen, Sprünge von Bild zu Bild
import { readFileSync } from 'node:fs';
import { Group, Vector3 } from 'three';
import { belegt, fuehre, wegAuf, type Lage } from '../../src/welt/tiere/begleiter.ts';
import { Seil } from '../../src/welt/leine.ts';
import { leib, type GangPlan, type Skelett } from '../../src/welt/tiere/tierleib.ts';
import { modell, type Haustier } from '../../src/lib/tierwahl.ts';
import type { Tier } from '../../src/welt/tiere/tiere.ts';

type Plan = Tier['plan'] & { gang: GangPlan }; type Ort = { x: number; y: number; z: number; hx: number; hz: number; slope: number };
const DIR = 'public/models/tiere/', LANG = 1600, SCHRITT = .5;
function skelett(glb: string): Skelett {
  const b = readFileSync(glb), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString('utf8')), joints = new Set<number>((j.skins ?? []).flatMap((s: { joints: number[] }) => s.joints)), par = new Map<number, number>(); j.nodes.forEach((n: { children?: number[] }, i: number) => n.children?.forEach(c => par.set(c, i)));
  const lage = (i: number): Vector3 => { const t = new Vector3(...((j.nodes[i].translation ?? [0, 0, 0]) as [number, number, number])); return par.has(i) ? t.add(lage(par.get(i)!)) : t; }, list: number[] = [], lauf = (i: number) => { if (joints.has(i)) list.push(i); j.nodes[i].children?.forEach(lauf); }; j.scenes[0].nodes.forEach(lauf);
  const nr = new Map(list.map((n, i) => [n, i])), up = (i: number): number => { const p = par.get(i); return p === undefined ? -1 : nr.get(p) ?? up(p); }; return { name: list.map(i => j.nodes[i].name), parent: list.map(up), rest: list.map(lage) };
}
/** Das Tier ohne Bild: gleiche Rechnung wie in tiere.ts */
function tierchen(plan: Plan, sk: Skelett, seed: number) {
  const L = leib(plan.gang, sk, { seed }), root = new Group(), fwd = new Vector3(), T = { root, plan, sichtbar: 1, get senken() { return L.senken; }, set senken(x) { L.senken = x; }, get blick() { return L.blick; }, set blick(x) { L.blick = x; }, get boden() { return L.boden; }, set boden(f) { L.boden = f; }, get zustand() { return L.zustand; },
    update(dt: number, v: number, z?: never) { fwd.set(0, 0, 1).applyQuaternion(root.quaternion); L.x = root.position.x; L.y = root.position.y; L.z = root.position.z; L.yaw = Math.atan2(fwd.x, fwd.z); L.update(dt, v, z); },
    anker(name: string, ziel: Vector3) { const a = plan.anker[name], i = Math.max(0, sk.name.indexOf(a.knochen)); return L.punkt(i, fwd.set(...a.versatz).add(sk.rest[i]), ziel).applyQuaternion(root.quaternion).add(root.position); },
    knochen(name: string, ziel: Vector3) { const i = Math.max(0, sk.name.indexOf(name)); return L.punkt(i, sk.rest[i], ziel).applyQuaternion(root.quaternion).add(root.position); }, set() { /* nichts zu zeichnen */ }, dispose() { /* nichts */ } }; return { T: T as unknown as Tier, L };
}
function strecke(art: string) { const n = LANG / SCHRITT + 1, P: Ort[] = []; let x = 0, y = 0, z = 0, w = 0; for (let i = 0; i < n; i++) { const d = i * SCHRITT, slope = art === 'bergauf' ? .14 : art === 'bergab' ? -.14 : art === 'wellig' ? .12 * Math.sin(d / 9) : 0; P.push({ x, y, z, hx: Math.sin(w), hz: Math.cos(w), slope }); if (art === 'kurven') w += Math.cos(d / 14) / 13 * SCHRITT; if (art === 'weit') w += Math.cos(d / 60) / 45 * SCHRITT; x += Math.sin(w) * SCHRITT; z += Math.cos(w) * SCHRITT; y += slope * SCHRITT; }
  return (d: number): Ort => { const u = Math.max(0, Math.min(n - 1.001, d / SCHRITT)), i = Math.floor(u), f = u - i, a = P[i], b = P[i + 1], m = (k: 'x' | 'y' | 'z' | 'hx' | 'hz') => a[k] + (b[k] - a[k]) * f; return { x: m('x'), y: m('y'), z: m('z'), hx: m('hx'), hz: m('hz'), slope: a.slope }; }; }

/** So nah am Halsband oder Halfter liegt die Leine auf dem Fell auf */
const ENDE = { hund: .1, lama: .25, giraffe: .3, elefant: .6 }; // Elefant: Am Halsband ist er schmaler als seine Kapsel dort, der Strick liegt bis 60 cm vor dem Knoten an
const FIT = { hoodX: .2, hoodY: .962, hoodZ: .462 }; // rechter Bremsgriff, wie in human.ts
const FAUST = new Vector3(.01, .015, .045); // so weit liegt die geschlossene Faust der Figur neben dem Ziel des Arms
let schlecht = 0; const nurSchlecht = process.argv.includes('kurz'), arten = process.argv.slice(2).filter(x => x !== 'kurz') as Haustier[];
for (const art of arten.length ? arten : ['hund', 'lama', 'giraffe', 'elefant'] as Haustier[]) {
  const tier = { art, form: '', band: '#a3222b', name: '' } as unknown as Parameters<typeof fuehre>[0], datei = art === 'hund' ? 'hund_labrador' : modell(tier).art, plan = JSON.parse(readFileSync(DIR + datei + '.json', 'utf8')) as Plan, sk = skelett(DIR + plan.glb), an = ['halfter', 'halsband'].find(a => a in plan.anker) ?? Object.keys(plan.anker)[0]; console.log(`${art} (${datei})`);
  const lauf = (name: string, sport: 'run' | 'bike', tempo: (t: number) => number, weg = 'gerade', sek = 24, paar = false, gasse?: number) => {
    const pose = strecke(weg), dt = 1 / 60, leute = [0, ...(paar ? [1] : [])].map(nr => { const { T, L } = tierchen(plan, sk, 3 + nr), seil = new Seil(sport === 'bike' && art === 'hund' ? 9 : 17), root = new Group(), griff = { z: new Vector3(-.27, .93, .2) }, f = fuehre(tier, sport, { t: T, plan, an }, seil, 3 + nr); return { nr, T, L, seil, root, f, side: paar ? nr ? 1.2 + f.neben * .5 : -f.neben : 0, soll: paar ? nr ? 1.2 + f.neben * .5 : -f.neben : 0, alt: new Vector3(), fuss: [null, null, null, null] as (Vector3 | null)[], ruhe: 0, figur: { root, halt: (h: { ziel: Vector3 } | null) => { if (h) griff.z.copy(h.ziel); }, hand: (_s: 1 | -1, o: Vector3) => sport === 'bike' ? o.set(-FIT.hoodX, FIT.hoodY, FIT.hoodZ) : o.copy(griff.z).add(FAUST) } }; });
    const m = { tief: 0, wo: '', eng: '', ort: '', fuss: '', zuLang: 0, riss: 0, nah: 9, wand: 0, rutsch: 0, sprung: 0, hinten: 0, weg: 0, n: 0 }; let d = 30, steh = 0; const w = new Vector3(), k1 = new Vector3();
    for (let i = 0; i < sek * 60; i++) {
      const t = i * dt, v = tempo(t), enge = (x: number): readonly [number, number] => gasse && x > 70 && x < 110 ? [gasse, gasse] : [6, 6]; d += v * dt; steh = v < .1 ? steh + dt : 0; const o = pose(d), pl = leute.map(l => ({ d, seite: l.side, sport, nr: l.nr, platz: i ? l.f.platz : null }));
      for (const l of leute) {
        { let li = 9, re = 9; for (let a = Math.min(0, l.f.platz.voraus - l.f.platz.lang); a <= Math.max(4, v * 2.5) + Math.max(0, l.f.platz.voraus + l.f.platz.lang); a++) { const e = enge(d + a); li = Math.min(li, e[0]); re = Math.min(re, e[1]); } const lo = -Math.max(0, li - .45), hi = Math.max(lo, re - .45), ziel = Math.max(lo, Math.min(Math.max(lo, Math.min(hi, re - (l.f.neben + plan.masse.breite / 2 + .08))), l.soll)); l.side += (ziel - l.side) * (1 - Math.exp(-dt * 1.6)); } l.root.position.set(o.x - o.hz * l.side, o.y, o.z + o.hx * l.side); l.root.rotation.set(sport === 'bike' ? -Math.atan(o.slope) : 0, Math.atan2(o.hx, o.hz), 0, 'YXZ');
        const lage: Lage = { figur: l.figur as unknown as Lage['figur'], v, weg: wegAuf(pose, d, LANG, 0), seite: l.side, frei: a => enge(d + a), andere: belegt({ d, nr: l.nr }, pl) }; l.f.update(dt, lage); const s = l.f.s, B = plan.masse.breite, p = l.T.root.position; if (t < 2) { l.alt.copy(p); continue; } m.n++;
        if (s.modus === 'vorn') m.hinten++; if (s.sicht < .5) { m.weg++; l.alt.copy(p); l.fuss.fill(null); continue; }
        const tief = s.los ? 0 : l.seil.tiefe(l.f.alle, .06, ENDE[art]); if (tief > m.tief) { m.tief = tief; m.wo = `${t.toFixed(1)} s ${s.modus} ${s.zustand}: ` + l.f.alle.map((k, q) => [q, l.seil.tiefe([k], .06, ENDE[art])] as const).filter(x => x[1] > .005).map(x => `${x[0]}=${(x[1] * 100).toFixed(1)}`).join(' '); } const c = l.f.faust.distanceTo(l.f.band); m.riss = Math.max(m.riss, c - s.leine); m.zuLang = Math.max(m.zuLang, c - (s.los || s.vor > l.f.M.vor[sport === 'bike' ? 1 : 0] + .25 ? l.f.leineVorn : l.f.M.leine[sport === 'bike' ? 1 : 0]));
        // Abstand der Tierkapseln zu Bein, Rumpf und (am Rad) zu den Rädern der Person
        for (const kap of l.f.kaps) for (let u = 0; u <= 1; u += .25) { w.lerpVectors(kap.a, kap.b, u); k1.copy(w).sub(l.root.position); const vor = k1.x * o.hx + k1.z * o.hz, quer = -k1.x * o.hz + k1.z * o.hx, ab = sport === 'bike' ? Math.hypot(Math.max(0, Math.abs(vor) - .85), Math.max(0, Math.abs(quer) - (Math.abs(vor) < .3 ? .16 : .04))) : Math.hypot(vor, quer) - .14; if (k1.y < 1.6 && ab - kap.r < m.nah) { m.nah = ab - kap.r; m.eng = `Teil ${l.f.kaps.indexOf(kap)} bei ${t.toFixed(1)} s ${l.T.zustand}`; } }
        const [li, re] = enge(d + s.vor), x = l.side + s.rel; if (li < 3 && s.sicht >= 1) { const w0 = Math.abs(l.f.platz.seite) + B / 2 - li; if (w0 > m.wand) { m.wand = w0; m.ort = `Strecke ${(d + s.vor).toFixed(1)} ${s.modus} seite ${s.seite.toFixed(2)} rel ${s.rel.toFixed(2)} vor ${s.vor.toFixed(2)}`; } } void re; void x;
        l.ruhe = l.T.zustand === 'Liegen' ? 2.1 : l.T.zustand === 'Sitzen' ? 1.2 : l.ruhe - dt; m.sprung = Math.max(m.sprung, p.distanceTo(l.alt) - (v + 3.2) * dt); l.alt.copy(p);
        l.L.beine.forEach((b, k) => { // Beim Hinsetzen und Aufstehen setzt das Tier die Pfoten um, das zählt nicht
          const F = l.L.fuesse[k]; l.L.punkt(b.b[3], b.spitze, w); w.applyQuaternion(l.T.root.quaternion).add(p); if (F.steht) { if (!l.fuss[k]) l.fuss[k] = w.clone(); const r = Math.hypot(w.x - l.fuss[k]!.x, w.z - l.fuss[k]!.z); if (r > m.rutsch) { m.rutsch = r; m.fuss = `Fuß ${k} bei ${t.toFixed(1)} s ${l.T.zustand}`; } } else l.fuss[k] = null; if (l.ruhe > 0) l.fuss[k] = null; });
      } }
    const gut = m.tief < .012 && m.riss < .001 && m.zuLang < .02 && m.nah > .02 && m.wand < .02 && m.sprung < .02 && m.rutsch < .03; if (!gut) schlecht++;
    if (!gut || !nurSchlecht) console.log(`${gut ? '  ok     ' : '  FALSCH '}${sport === 'bike' ? 'Rad ' : 'Fuß '}${name.padEnd(17)} Leine im Körper ${(m.tief * 100).toFixed(1)} cm, zu lang ${(Math.max(0, m.zuLang) * 100).toFixed(0)} cm, Luft Tier–Person ${(m.nah * 100).toFixed(0)} cm, Wand ${(Math.max(0, m.wand) * 100).toFixed(0)} cm, Fuß rutscht ${(m.rutsch * 100).toFixed(1)} cm, Sprung ${(Math.max(0, m.sprung) * 100).toFixed(1)} cm, hinten ${(m.hinten / m.n * 100).toFixed(0)} %, ausgeblendet ${(m.weg / m.n * 100).toFixed(0)} %${m.tief >= .012 ? '   ' + m.wo : ''}${m.nah <= .02 ? '   ' + m.eng : ''}${m.wand > .02 ? '   ' + m.ort : ''}${m.rutsch >= .03 ? '   ' + m.fuss : ''}`);
  };
  for (const sport of ['run', 'bike'] as const) {
    for (const v of sport === 'run' ? [.6, 1.4, 3, 5] : [1.5, 4, 8, 60 / 3.6]) lauf(`${(v * 3.6).toFixed(0)} km/h`, sport, () => v); const g = sport === 'run' ? 1.4 : 6;
    lauf('Kurven', sport, () => g, sport === 'run' ? 'kurven' : 'weit', 40); lauf('enge Kurven', sport, () => sport === 'run' ? 3 : 4, 'kurven', 40); lauf('bergauf 14 %', sport, () => g * .8, 'bergauf'); lauf('bergab 14 %', sport, () => g * 1.3, 'bergab'); lauf('wellig', sport, () => g, 'wellig', 40);
    lauf('Pausen', sport, t => { const u = t % 14; return u < 7 ? g * Math.min(1, u / (sport === 'run' ? .6 : 3)) : g * Math.max(0, 1 - (u - 7) / (sport === 'run' ? .5 : 1.5)); }, 'gerade', 60); lauf('lange Pause', sport, t => t < 6 ? g : t < 90 ? 0 : g * Math.min(1, (t - 90) / 2), 'gerade', 100); lauf('Tempo wechselt', sport, t => g * (1.2 + Math.sin(t * .8)), 'weit', 60); lauf('Gasse 2 m breit', sport, () => g, 'gerade', sport === 'run' ? 75 : 24, false, 1); lauf('zu zweit', sport, () => g, 'weit', 30, true);
  }
}
console.log(schlecht ? `${schlecht} Fälle falsch` : 'alles ok'); process.exit(schlecht ? 1 : 0);
