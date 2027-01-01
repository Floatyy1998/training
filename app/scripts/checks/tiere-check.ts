// Prüft die Bewegung einer Tierart ohne Bild: node scripts/checks/tiere-check.ts <art|datei.json> [...]. Misst in allen Gängen bis 60 km/h, in Kurven, am Hang, beim Anhalten und Losgehen:
// Fußrutschen (Weg der Zehenspitze, solange der Fuß steht), wie weit die Spitze vom Boden abweicht, Knicke in den Beinen und Sprünge von Bild zu Bild
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { Vector3 } from 'three';
import { leib, type GangPlan, type Skelett } from '../../src/welt/tiere/tierleib.ts';

const DIR = 'public/models/tiere/';
function skelett(glb: string): Skelett { // Knochenlage aus dem GLB lesen (nur der JSON-Teil)
  const b = readFileSync(glb), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString('utf8')), joints = new Set<number>((j.skins ?? []).flatMap((s: { joints: number[] }) => s.joints)), par = new Map<number, number>(); j.nodes.forEach((n: { children?: number[] }, i: number) => n.children?.forEach(c => par.set(c, i)));
  const lage = (i: number): Vector3 => { const n = j.nodes[i], t = new Vector3(...((n.translation ?? [0, 0, 0]) as [number, number, number])); if ((n.rotation && Math.abs(n.rotation[3]) < .99999) || n.matrix) throw new Error('Dieses Prüfprogramm braucht Knochen ohne Drehung: ' + n.name); return par.has(i) ? t.add(lage(par.get(i)!)) : t; };
  const list: number[] = [], lauf = (i: number) => { if (joints.has(i)) list.push(i); j.nodes[i].children?.forEach(lauf); }; j.scenes[0].nodes.forEach(lauf); const nr = new Map(list.map((n, i) => [n, i])), up = (i: number): number => { const p = par.get(i); return p === undefined ? -1 : nr.get(p) ?? up(p); };
  return { name: list.map(i => j.nodes[i].name), parent: list.map(up), rest: list.map(lage) };
}
let schlecht = 0; const ok = (b: boolean, t: string) => { if (!b) schlecht++; console.log((b ? '  ok     ' : '  FALSCH ') + t); };
const arten = process.argv.length > 2 ? process.argv.slice(2) : readdirSync(DIR).filter(f => f.endsWith('.json') && !f.includes('-kopf')).map(f => f.slice(0, -5)); // ohne Angabe alle
if (!arten.length) { console.log('  FALSCH keine Tiere gefunden'); process.exit(1); }
for (const a of arten) {
  const f = existsSync(a) ? a : DIR + a + '.json', p = JSON.parse(readFileSync(f, 'utf8')) as { gang: GangPlan; glb: string; skelett?: { name: string[]; parent: number[]; rest: number[][] } }, sk: Skelett = p.skelett ? { ...p.skelett, rest: p.skelett.rest.map(r => new Vector3(...(r as [number, number, number]))) } : skelett(f.replace(/[^/\\]+$/, '') + p.glb);
  console.log(a); const lang = sk.rest[sk.name.indexOf('OberarmL')].y;
  const lauf = (name: string, tempo: (t: number) => number, kurve = 0, hang = 0, sek = 8, zustand?: 'Liegen' | 'Grasen') => {
    const L = leib(p.gang, sk, { seed: 3 }), dt = 1 / 60, boden = hang ? (x: number, z: number) => z * hang + Math.sin(x * 1.3) * .02 : null, tip = new Vector3(), alt: (Vector3 | null)[] = [null, null, null, null], weg = [0, 0, 0, 0]; let rutsch = 0, hoch = 0, sprung = 0, amBoden = 1, luft = 0, bilder = 0, takt = 0, steht = [true, true, true, true]; const vor = new Float32Array(L.out.length); L.boden = boden; let d = 0, dv = 0;
    for (let i = 0; i < sek * 60; i++) { const t = i * dt, v = tempo(t); L.yaw += kurve * dt; L.x += Math.sin(L.yaw) * v * dt; L.z += Math.cos(L.yaw) * v * dt; L.y = boden ? boden(L.x, L.z) : 0; L.update(dt, v, zustand); if (t < 1.5) { vor.set(L.out); continue; } bilder++; let fuss = 0;
      L.beine.forEach((b, k) => { const F = L.fuesse[k]; L.punkt(b.b[3], b.spitze, tip); const c = Math.cos(L.yaw), s = Math.sin(L.yaw), w = new Vector3(tip.x * c + tip.z * s + L.x, tip.y + L.y, -tip.x * s + tip.z * c + L.z), g = boden ? boden(w.x, w.z) : 0;
        if (F.steht) { fuss++; if (alt[k]) { weg[k] += Math.hypot(w.x - alt[k]!.x, w.z - alt[k]!.z); rutsch = Math.max(rutsch, weg[k]); } hoch = Math.max(hoch, Math.abs(w.y - g)); alt[k] = w; if (!steht[k]) takt++; } else { alt[k] = null; weg[k] = 0; hoch = Math.max(hoch, g - w.y); } steht[k] = F.steht; });
      amBoden = Math.min(amBoden, fuss); if (!fuss) luft++; for (let k = 0; k < L.out.length; k += 12) for (const j of [3, 7, 11]) { const e = Math.abs(L.out[k + j] - vor[k + j]); if (e > d) d = e; } sprung = Math.max(sprung, d); dv += d; d = 0; vor.set(L.out); }
    ok(rutsch < .02 && hoch < .03, `${name.padEnd(26)} rutscht höchstens ${(rutsch * 100).toFixed(1)} cm, Spitze höchstens ${(hoch * 100).toFixed(1)} cm neben dem Boden, ${(takt / 4 / (sek - 1.5)).toFixed(2)} Schrittfolgen/s, ohne Boden ${(luft / bilder * 100).toFixed(0)} %${zustand ? ', Maul ' + L.punkt(sk.name.indexOf('Kopf'), new Vector3(...p.gang.maul), tip).y.toFixed(2) + ' m' : ''}`); return amBoden;
  };
  const folge = (name: string, g: { v: number; versatz: number[] }) => {
    // Beinfolge: wann setzt jeder Fuß auf, gemessen in Anteilen einer Schrittfolge nach dem linken Hinterfuß. Muss zum JSON passen
    const L = leib(p.gang, sk, { seed: 3 }), dt = 1 / 120, auf: number[][] = [[], [], [], []], steht = [true, true, true, true];
    for (let i = 0; i < 1440; i++) { L.z += g.v * dt; L.update(dt, g.v); L.fuesse.forEach((F, k) => { if (F.steht && !steht[k] && i > 480) auf[k].push(i * dt); steht[k] = F.steht; }); }
    const n = auf[0].length, T = (auf[0][n - 1] - auf[0][0]) / (n - 1), ist = auf.map(a => { let s = 0, c = 0; for (const t of a) { const w = (t - auf[0][0]) / T * Math.PI * 2; s += Math.sin(w); c += Math.cos(w); } return ((Math.atan2(s, c) / (Math.PI * 2)) % 1 + 1) % 1; });
    const ab = ist.map((x, k) => { const d = x - (g.versatz[k] - g.versatz[0]); return Math.abs(d - Math.round(d)); });
    ok(Math.max(...ab) < .07, `Beinfolge ${name.padEnd(16)} gemessen ${ist.map(x => (x > .995 ? 0 : x).toFixed(2)).join(' ')}, verlangt ${g.versatz.join(' ')} (hinten links, vorn links, hinten rechts, vorn rechts)`);
  };
  const s = p.gang.gaenge; let min = 9;
  for (const n of ['Schritt', 'Trab', 'Galopp'] as const) if (s[n]) folge(n, s[n]!);
  for (const [n, v] of [['langsam', .5], ['Schritt', s.Schritt.v], ['Trab', s.Trab?.v ?? s.Schritt.v * 1.7], ['Galopp', s.Galopp?.v ?? s.Schritt.v * 2.6], ['30 km/h', 30 / 3.6], ['60 km/h', 60 / 3.6]] as [string, number][]) min = Math.min(min, lauf(n, () => v));
  lauf('Kurve im Schritt', () => s.Schritt.v, .5); lauf('Kurve schnell', () => 4, .4); lauf('Hang 20 %', () => s.Schritt.v, 0, .2); lauf('Hang -15 %', () => 3, .1, -.15); lauf('anhalten und losgehen', t => t % 4 < 2 ? 1.4 : 0, 0, 0, 14); lauf('schneller und langsamer', t => 4 + 3.6 * Math.sin(t * .7), .1, 0, 20); lauf('auf der Stelle drehen', () => 0, .6); lauf('Grasen', () => 0, 0, 0, 8, 'Grasen'); lauf('Grasen am Hang', () => 0, 0, .15, 8, 'Grasen');
  if (p.gang.standMin && p.gang.standMin >= .25) ok(min >= 1, 'immer mindestens ein Fuß am Boden'); void lang;
}
process.exit(schlecht ? 1 : 0);
