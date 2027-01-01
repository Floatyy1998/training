// Welche Dateien unter public/models und public/world die App wirklich lädt (nach den Verzeichnissen und den Namensregeln der Lader in src/lib),
// welche übrig sind, und die Fassung darüber. Benutzt von vite.config.ts und scripts/bau/welt-paket.mjs.
// Allein gerufen: node scripts/welt/welt-dateien.mjs [Ausgabeordner]   schreibt inventar.md und inventar.json
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

export function welt(app = '.') {
  const pub = join(app, 'public'), lib = join(app, 'src/lib'), orte = [lib, join(app, 'src/welt'), join(app, 'src/welt/tiere')];
  const alle = new Map(); for (const w of ['models', 'world']) for (const e of readdirSync(join(pub, w), { recursive: true, withFileTypes: true })) if (e.isFile()) { const p = join(e.parentPath, e.name); alle.set(p.slice(pub.length + 1).replaceAll('\\', '/'), statSync(p).size); }
  const da = new Set(), fehlt = new Map();
  /** Nimmt eine Datei auf. muss: Ein Verzeichnis nennt sie, fehlt sie, wird das gemeldet */
  const nimm = (p, muss = '') => { if (alle.has(p)) da.add(p); else if (muss) fehlt.set(p, muss); };
  const json = p => JSON.parse(readFileSync(join(pub, p), 'utf8'));
  const quelle = f => readFileSync(orte.map(d => join(d, f)).find(existsSync) ?? join(lib, f), 'utf8');
  const unter = o => [...alle.keys()].filter(p => p.startsWith(o) && !p.slice(o.length).includes('/')).map(p => p.slice(o.length));

  // Bausätze (worldkit3.ts, world.worker.ts)
  const B = 'models/bau/'; nimm(B + 'index.json', 'fest');
  for (const name in json(B + 'index.json')) {
    nimm(B + name + '.json', 'index.json'); if (!alle.has(B + name + '.json')) continue;
    const i = json(B + name + '.json');
    nimm(B + (i.glb ? i.glb.replace(/\.glb$/, '') : name) + '.glb', name);
    for (const o of [i.tex, ...Object.values(i.kacheln ?? {})]) for (const v of Object.values(o ?? {})) if (typeof v === 'string' && v.endsWith('.webp')) nimm(B + v, name + '.json');
  }
  /* Japan: Zaun und Stein der Haine und Kanäle */ for (const f of unter('models/hain/').filter(f => f.endsWith('.webp'))) nimm('models/hain/' + f, 'worldhainbild.ts');
  /* Leuchtreklamen (worldreklamebild.ts) und Felsbrocken der Hänge (worldhangschau.ts) */ for (const n of ['reklame.webp', 'reklame_k.webp', 'reklame_west.webp', 'reklame_west_k.webp']) nimm('models/moebel/' + n, 'worldreklamebild.ts'); nimm('world/hang/brocken.bin', 'worldhangschau.ts');
  /* Bücher der Straßenmöbel (strassenmoebelbild.ts: lade und bilderVon), manche lädt holeBuch nur an manchen Orten */ for (const b of ['moebel', 'strasse', 'kutsche', 'verkehr', 'moped']) for (const e of ['.json', '.bin', '.webp', '.m.webp', '.k.webp', '.w.webp', '.wm.webp', '.wk.webp']) nimm('models/moebel/' + b + e, 'strassenmoebelbild.ts');
  /* Klein: */ for (const f of ['klein.json', 'klein.bin', 'klein_c.webp', 'klein_c_k.webp', 'klein_n.webp', 'klein_n_k.webp']) nimm('models/klein/' + f, 'worldklein.ts');
  // Wahrzeichen und Bautypen (worldmark.ts, worldtyp.ts), gemeinsame Kacheln (worldbauteile3.ts)
  for (const art of ['mark', 'typ']) {
    const O = `models/${art}/`; nimm(O + 'index.json', 'fest');
    const verz = json(O + 'index.json'), ids = new Map(verz.map(e => [e.id, e]));
    for (const { id, wie } of verz) {
      /* Zwilling (worldmark.ts lädt e.wie ?? e.id): kein eigenes Blatt, wenn das Urbild eins hat und selbst kein Zwilling ist */ if (wie && !alle.has(O + id + '.json') && ids.has(wie) && !ids.get(wie).wie && alle.has(O + wie + '.json')) continue;
      nimm(O + id + '.json', 'index.json'); if (!alle.has(O + id + '.json')) continue;
      const s = json(O + id + '.json');
      for (const L of s.stufen) {
        nimm(O + L.glb, id); const stem = O + L.glb.replace('.glb', '');
        for (const a of s.orm ? ['c', 'n', 'orm'] : ['c', 'n']) for (const k of ['', '_k']) nimm(`${stem}_${a}${k}.webp`, id);
        for (const m of L.mats) { const t = s.mats[m]?.kachel; if (t) for (const a of ['c', 'n']) for (const k of ['', '_k']) nimm(`models/mark/kachel/${t}_${a}${k}.webp`, a === 'c' ? id : ''); }
      }
    }
  }
  for (const [, t] of quelle('worldbauteile3.ts').matchAll(/bild: '([\w-]+)'/g)) for (const a of ['c', 'n']) for (const k of ['', '_k']) nimm(`models/mark/kachel/${t}_${a}${k}.webp`, a === 'c' ? 'worldbauteile3.ts' : '');
  for (const o of ['orte', 'stellen']) { const O = `models/typ/${o}/`; nimm(O + 'index.json', 'worldtyp.ts'); if (alle.has(O + 'index.json')) for (const k of json(O + 'index.json')) nimm(O + k + '.json', o + '/index.json'); }
  // Pflanzen (flora.ts): jedes Paket, dessen Name im Code steht
  const flora = quelle('flora.ts');
  for (const f of unter('models/flora/').filter(f => f.endsWith('.json'))) {
    const id = f.slice(0, -5), I = json('models/flora/' + f); if (!new RegExp(`\\b${id}\\b`).test(flora)) continue;
    const O = 'models/flora/', bild = (n, muss) => { if (!n) return; nimm(O + n + '.webp', muss); for (const e of ['_k', '_n']) nimm(O + n + e + '.webp'); };
    nimm(O + f, 'flora.ts'); nimm(O + id + '.glb', id); for (const g of [I.paket, I.nah]) if (g) nimm(O + g + '.glb', id);
    for (const n of [I.laub, I.ast, I.fern]) bild(n, id); for (const r of Object.values(I.rinden ?? {})) bild(r.bild, id);
  }
  /* Pflanzen an Häusern (hauspflanzenbild.ts ruft kleinpaket('haus') in flora.ts) */ for (const n of ['haus.json', 'haus.glb', 'haus_nah.glb', 'haus_ast.webp', 'haus_ast_k.webp', 'haus_ast_n.webp']) nimm('models/flora/' + n, 'hauspflanzenbild.ts');
  // Tiere (tiere.ts, tierwahl.ts, weidemauer.ts)
  const tierCode = quelle('tiere.ts') + quelle('tierwahl.ts') + quelle('worldtiere.ts');
  for (const f of unter('models/tiere/').filter(f => f.endsWith('.json'))) {
    const art = f.slice(0, -5), O = 'models/tiere/', P = json(O + f); if (!new RegExp(`\\b${art.replace('hund_', '')}\\b`).test(tierCode)) continue;
    nimm(O + f, 'tiere.ts'); nimm(O + P.glb, art);
    for (const n of [...P.varianten.map(v => v.farbe), ...Object.values(P.texturen ?? {})]) if (n) { nimm(O + n, art); if (P.halb) nimm(O + n.replace(/\.webp$/, '.h.webp'), art); }
    for (const b of unter('models/tiere/bild/')) if (b === art + '.webp' || b.startsWith(art + '-')) nimm('models/tiere/bild/' + b);
  }
  for (const n of ['pirca.glb', 'pirca.webp', 'pirca-normal.webp']) nimm('models/tiere/' + n, 'weidemauer.ts');
  // Leben: Passanten, Boote, Höfe (worldlife.ts, world.worker.ts)
  const L = 'models/leben/'; nimm(L + 'leute.json', 'worldlife.ts'); nimm(L + 'hoefe.json', 'world.worker.ts');
  for (const p of json(L + 'leute.json').leute) { for (const e of ['.bin', '.webp', '.h.webp']) nimm(L + p.id + e, 'leute.json'); if (p.tuch) nimm(L + p.id + '.t.webp'); /* Leben: ferne Menschen als Bild (worldlebenfern.ts), nicht jeder hat eins */ nimm(L + p.id + '.f.webp'); }
  for (const d of ['boote', 'vaporetto']) for (const e of ['.json', '.glb', '.webp', '.h.webp']) nimm(L + d + e, 'worldlife.ts');
  // Figuren der Fahrenden (human.ts, LookPicker.tsx)
  const M = 'models/people/', leute = json(M + 'people.json'); nimm(M + 'people.json', 'human.ts');
  for (const g of Object.keys(leute.body)) { for (const n of [`body_${g}.glb`, `body_${g}_far.glb`, `moves_${g}.json`, `extra_${g}_n.webp`]) nimm(M + n, 'human.ts'); for (const t of [`body_${g}_c`, `body_${g}_n`, `extra_${g}_c`]) for (const e of ['.webp', '.h.webp']) nimm(M + t + e, 'human.ts'); }
  for (const p of leute.people) { for (const n of ['.glb', '_far.glb', '.webp']) nimm(M + p.id + n, 'people.json'); if (p.nrm) nimm(M + p.id + '_n.webp', 'people.json'); for (const t of p.hair ? ['_c', '_h'] : ['_c']) for (const e of ['.webp', '.h.webp']) nimm(M + p.id + t + e, 'people.json'); }
  // Straßenmöbel, Brücken, einzelne Dateien
  for (const n of ['ware.json', 'ware.bin', 'ware.webp', 'ware.h.webp', 'ware.a.webp', 'ware.ah.webp', 'ware.n.webp', 'ware.nh.webp']) nimm('models/moebel/' + n, 'strassenmoebelbild.ts');
  for (const n of unter('models/bruecke/')) if (/\.(webp|glb)$/.test(n)) nimm('models/bruecke/' + n);
  nimm('models/rocketbox-LICENSE.txt', 'World.tsx');
  // Fotos der Welt (worldlook, worldsky, worldground, worldfels3, worldwater, worldroadlook): alle Bilder, keine Quellenlisten
  for (const p of alle.keys()) if (p.startsWith('world/') && p.endsWith('.webp')) nimm(p);

  const rest = [...alle.keys()].filter(p => !da.has(p));
  return { alle, dateien: [...da].sort(), rest, fehlt };
}

/** 10 Zeichen aus den Inhalten aller geladenen Dateien. packung: hochzählen, wenn sich das Packen oder Verkleinern beim Bauen ändert */
export function fassung(app, dateien, packung) {
  const s = createHash('sha256').update('packung:' + packung + '\n');
  for (const p of dateien) s.update(p + ':' + createHash('sha256').update(readFileSync(join(app, 'public', p))).digest('hex') + '\n');
  return s.digest('hex').slice(0, 10);
}

const art = p => { const n = p.split('/').pop(); return /(^|\/)probe\//.test(p) || /probe/i.test(n) ? 'Probe-Ordner/-Dateien' : /(^|\/)_roh_|^_roh/.test(p) ? '_roh_' : /(^|\/)_/.test(p) ? 'mit _ beginnend' : /(^|\/)zz/i.test(p) ? 'zz' : /quellen\.json|klein\.json|LIZENZEN/.test(n) ? 'Quellenlisten (Absicht)' : 'kein Verzeichnis/Code nennt sie'; };
const ordner = p => p.split('/').slice(0, p.split('/').length > 3 ? 3 : Math.min(2, p.split('/').length - 1)).join('/');

if (process.argv[1]?.replaceAll('\\', '/').endsWith('scripts/welt/welt-dateien.mjs')) {
  const aus = process.argv[2] ?? '.', { alle, dateien, rest, fehlt } = welt('.'), MB = n => (n / 1e6).toFixed(1);
  const summe = l => l.reduce((s, p) => s + alle.get(p), 0), je = new Map();
  for (const [liste, k] of [[dateien, 0], [rest, 1]]) for (const p of liste) { const o = ordner(p); if (!je.has(o)) je.set(o, [[], []]); je.get(o)[k].push(p); }
  const uebrig = new Map(); for (const p of rest) { const a = art(p); if (!uebrig.has(a)) uebrig.set(a, []); uebrig.get(a).push(p); }
  const md = [`# Inventar public/models + public/world (scripts/welt/welt-dateien.mjs)`, ``, `Geladen: ${dateien.length} Dateien, ${MB(summe(dateien))} MB. Übrig: ${rest.length} Dateien, ${MB(summe(rest))} MB. Genannt, aber nicht da: ${fehlt.size}. (MB = 10^6 Bytes, Rohgröße in public/, vor dem Packen beim Bau. Nichts gelöscht.)`, ``,
    `| Ordner | geladen MB | Dateien | übrig MB | Dateien |`, `|---|---|---|---|---|`, ...[...je].sort().map(([o, [a, b]]) => `| ${o} | ${MB(summe(a))} | ${a.length} | ${MB(summe(b))} | ${b.length} |`), ``,
    `## Übrig nach Art`, ...[...uebrig].map(([a, l]) => `- ${a}: ${l.length} Dateien, ${MB(summe(l))} MB, z. B. ${l.slice(0, 6).join(', ')}`), ``,
    `## Genannt, aber nicht da`, ...(fehlt.size ? [...fehlt].slice(0, 40).map(([p, w]) => `- ${p} (${w})`) : ['- nichts'])].join('\n');
  writeFileSync(join(aus, 'inventar.md'), md + '\n');
  writeFileSync(join(aus, 'inventar.json'), JSON.stringify({ geladen: dateien.map(p => [p, alle.get(p)]), uebrig: rest.map(p => [p, alle.get(p), art(p)]), fehlt: [...fehlt] }));
  console.log(md);
}
