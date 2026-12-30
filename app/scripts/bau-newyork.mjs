// Zwei Spielarten für New York aus fertigen Bausätzen, ohne neues Backen: node scripts/bau-newyork.mjs && node scripts/bau-index.mjs. Nach jedem Backen von hochhaus oder nordamerika_main noch einmal laufen lassen.
//   hochhaus_ny      Vorkriegsturm: nur Stein- und Art-déco-Fassaden in Kalkstein, hellem und rotem Ziegelton, Rücksprünge ab 40 m, Wassertanks (Teile und Bilder von hochhaus)
//   nordamerika_loft Gusseisen-Loft von SoHo und Tribeca: hell gestrichene Front, Fenster dicht an dicht, Ladenfronten, Feuerleitern, Konsolgesims (Teile und Bilder von nordamerika_main)
import { readFileSync, writeFileSync } from 'node:fs';
const D = new URL('../public/models/bau/', import.meta.url), lies = n => JSON.parse(readFileSync(new URL(n + '.json', D), 'utf8')), schreib = j => writeFileSync(new URL(j.name + '.json', D), JSON.stringify(j));
{
  const j = lies('hochhaus'), R = j.regeln, FAM = ['stein', 'deco'], stein = R.waende.find(w => w.name === 'stein');
  j.name = 'hochhaus_ny'; j.glb = 'hochhaus.glb';
  R.wand = { ...stein, farben: ['#d9cfba', '#cabfa9', '#bba68a', '#a98a6c', '#94664f', '#85523f', '#9c9184', '#c9b79a', '#75503f', '#b39a7c'] }; R.waende = [];
  R.geschoss = 3.6; R.erdgeschoss = 5.2; R.staffel = { ab: 40, anteil: .8, einzug: [2.5, 5], stufen: 3, hoehe: [.15, .4] }; R.technik = null; R.dach.jeQm = .009;
  j.teile = j.teile.filter(t => (!t.familie || FAM.includes(t.familie)) && (!t.familien || t.familien.some(f => FAM.includes(f))) && t.art !== 'technik').map(t => t.art === 'tank' ? { ...t, gewicht: 3.5 } : /nudel|sushi/.test(t.name) ? null : t).filter(Boolean); schreib(j); console.log(j.name, j.teile.map(t => t.name).join(' '));
}
{
  const j = lies('nordamerika_main'), R = j.regeln; j.name = 'nordamerika_loft'; j.glb = 'nordamerika_main.glb';
  R.feld = [2, 2.5]; R.geschoss = 3.7; R.erdgeschoss = 4.4; R.haus = { breite: [7.5, 15], traufsprung: .8 }; R.balkon = .22;
  R.farben.wand = ['#e6e1d3', '#d8d3c4', '#cfd2cf', '#b9bfb8', '#e9e4da', '#a9b4ae', '#c9c1ae', '#dcd6c6', '#8f8876', '#7a4036', '#663229']; R.farben.akzent = ['#27382c', '#2b2624', '#1f2a33', '#5a2620', '#3b3d3c', '#b5ad9c'];
  R.wand = { ...R.wand, feucht: .15, flecken: .2 }; schreib(j); console.log(j.name, j.teile.length);
}
