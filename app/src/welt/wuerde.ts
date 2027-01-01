// Öffentliche Bauten (Museum, Rathaus, Schule, Krankenhaus, Bahnhof, Schloss): derselbe Bausatz, aber ruhig zusammengesetzt.
// Aus dem Plan fällt heraus, was zu einem Wohn- oder Geschäftshaus gehört; die Nummern der Teile bleiben gleich, darum passen die Häuser in dieselbe Zelle wie alle anderen
import type { Plan, Teil } from './worldkitbau.ts';
import type { Art } from './worldkitwahl.ts';

const OEFFENTLICH = new Set<Art>(['sakral', 'kultur', 'amt', 'bildung', 'krankenhaus', 'bahn', 'burg']);
export const istOeffentlich = (art?: Art) => !!art && OEFFENTLICH.has(art);

/** Wäsche, Käfige, Kübel: an einem Museum hat das nichts verloren */ const WOHNEN = /waesche|kaefig|klima|galerie|blumen|topf|schild|wort|plane/i, /** halb offene und geschlossene Läden sind nur zweite Wahl */ ZU = /halb|offen|_zu|zu\d*$|luke/i;
/** Schmale Gliederung darf bleiben, alles andere an der Wand nicht */ const GLIED = /gurt|konsole|putzrand|traufe|streifen|klinker|band/i;
const breite = (t: Teil) => t.kasten[3] - t.kasten[0];

/** Von gleichwertigen Teilen bleibt eines, je Seite des Hauses und Wandart */
function eines(T: Teil[], l: number[], note: (t: Teil) => number): number[] {
  const g = new Map<string, number>(); for (const i of l) { const t = T[i], k = [t.vorn ?? 0, t.wasser ?? 0, t.waende, t.familien, t.ab, t.bis].join('|'), a = g.get(k); if (a === undefined || note(t) > note(T[a])) g.set(k, i); }
  return l.filter(i => [...g.values()].includes(i));
}

const fertig = new WeakMap<Plan, Plan>();
/** Der Plan für ein Haus dieser Nutzung. Wohnhäuser und Läden bekommen den Bausatz, wie er ist */
export function wuerde(p: Plan, art?: Art): Plan {
  if (!istOeffentlich(art) || p.R.wuerde) return p; const da = fertig.get(p); if (da) return da;
  const { T, nach, R } = p, flach = R.dach.form === 'flach', fenster = (t: Teil) => (t.gewicht ?? 1) * (ZU.test(t.name) ? .1 : 1) * (t.breit ? .5 : 1), tuer = (t: Teil) => (/portal|eingang/.test(t.name) ? 10 : 1) * Math.min(2.6, breite(t)) * (/garage|stall|scheun|falt|roll|halb/.test(t.name) || Math.abs(t.kasten[0] + t.kasten[3]) > .12 /* ein Flügel steht offen */ ? .1 : 1);
  const ruhig = (l: number[]) => { const gut = l.filter(i => !T[i].balkon && T[i].art !== 'balkontuer' && T[i].art !== 'technik' && !WOHNEN.test(T[i].name)); return eines(T, gut.length ? gut : l, fenster); };
  const familien = (f: Plan['fam']) => f.filter(x => x[2].some(i => !WOHNEN.test(T[i].name))).map(x => [x[0], x[1], ruhig(x[2])] as Plan['fam'][number]), fam0 = familien(p.fam), fam = fam0.length ? fam0 : p.fam, edel = familien(p.edel);
  // Das schmalste ruhige Fenster bleibt als Ersatz für enge Felder
  const og0 = (nach.og ?? []).filter(i => !T[i].balkon && T[i].art !== 'technik' && T[i].art !== 'balkontuer' && !WOHNEN.test(T[i].name)), schmal = og0.length ? [og0.reduce((a, b) => breite(T[b]) < breite(T[a]) ? b : a)] : [], og = [...new Set([...fam.flatMap(f => f[2]), ...edel.flatMap(f => f[2]), ...schmal])].sort((a, b) => a - b);
  const eg = nach.eg ?? [], egF = eg.filter(i => ['fenster', 'halle'].includes(T[i].art ?? 'fenster') && !WOHNEN.test(T[i].name)), egT = eg.filter(i => T[i].art === 'tuer' && !WOHNEN.test(T[i].name)), unten = [...eines(T, egF, fenster), ...(egF.some(i => T[i].vorn !== -1) ? [] : fam[0]?.[2] ?? []) /* hat die Schauseite sonst nur Läden, bekommt sie die Fenster von oben */, ...eines(T, egT.length ? egT : eg.filter(i => T[i].art === 'tuer'), tuer)];
  const n: Plan['nach'] = { ...nach, og, eg: unten.length ? unten : eg, dg: ruhig(nach.dg ?? []),
    lauf: (nach.lauf ?? []).filter(i => GLIED.test(T[i].name) && T[i].kasten[5] <= .45 && !T[i].an && !T[i].reihe && !T[i].mit),
    anbau: (nach.anbau ?? []).filter(i => T[i].platz === 'rand' && T[i].dehnen),
    dach: (nach.dach ?? []).filter(i => { const t = T[i]; return t.art === 'gaube' ? /gaube|giebelchen/.test(t.name) : t.art === 'kuppel' || (t.art === 'liegend' ? /fenster/.test(t.name) : !flach && t.nur !== 'flach' && /kamin|pipe|skorstein|schlot/.test(t.name)); }),
    krone: (nach.krone ?? []).filter(i => !/reisig|shed/.test(T[i].name)) };
  for (const k of ['lauf', 'anbau', 'dach', 'krone', 'dg']) if (!n[k].length) delete n[k];
  const neu: Plan = { ...p, nach: n, fam, edel, laden: false, R: { ...R, wuerde: 1, haus: undefined, balkon: 0, erker: undefined, arkade: undefined, vorkrag: undefined, eckschnitt: undefined, technik: undefined, streuung: 0, doppel: 0, symmetrie: 1, band: 1, tueren: { abstand: 1e9, mitte: 1, wand: R.tueren?.wand, anteil: 1 }, dach: { ...R.dach, kamine: flach ? 0 : Math.min(1, R.dach.kamine ?? 0), jeQm: undefined } } };
  fertig.set(p, neu); return neu;
}
