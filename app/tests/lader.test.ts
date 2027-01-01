// Der fertige Bau packt jede .glb und .bin unter models/ mit gzip (vite.config.ts, "modelle-packen"), der Entwicklungsserver nicht. Ein Lader, der nicht entpackt, fällt deshalb nur im Bau auf:
// Dort fehlten einmal alle Straßenmöbel. Diese Prüfung liest den Quelltext und findet jeden Lader, der den gemeinsamen Weg (src/welt/entpacken.ts) auslässt
import test from 'node:test'; import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs'; import { dirname, join, resolve } from 'node:path';

const SRC = resolve(import.meta.dirname, '../src'), eigen = (n: string) => /\.tsx?$/.test(n) && !/^_|\.zz|\.d\.ts$/.test(n.replace(/.*[\\/]/, ''));
const alle = readdirSync(SRC, { recursive: true, encoding: 'utf8' }).filter(eigen).map(f => join(SRC, f)), text = new Map(alle.map(f => [f, readFileSync(f, 'utf8')]));
const kurz = (f: string) => f.slice(SRC.length + 1).replaceAll('\\', '/');
/** Was eine Datei aus dem eigenen Quelltext einbindet, auch nachgeladen mit import() */
const bindetEin = (f: string) => [...text.get(f)!.matchAll(/(?:from|import\()\s*['"](\.[^'"]+)['"]/g)].map(m => { const p = resolve(dirname(f), m[1]); return [p, p + '.ts', p + '.tsx'].find(q => text.has(q)); }).filter((q): q is string => !!q);

test('Wer eine .bin oder .glb von Hand holt, entpackt sie', () => {
  const ohne = alle.filter(f => { const s = text.get(f)!; return /\.(bin|glb)['"`]/.test(s) && /\.arrayBuffer\(\)/.test(s) && !/\bentpacke\b/.test(s); }).map(kurz);
  assert.deepEqual(ohne, [], 'holt Modelldateien als Bytes, ohne entpacke() aus src/welt/entpacken.ts zu rufen');
});

test('Jede Oberfläche, die Modelle über GLTFLoader lädt, schaltet vorher das Entpacken ein', () => {
  const lader = new Set(alle.filter(f => /new GLTFLoader\b/.test(text.get(f)!)));
  assert.ok(lader.size > 5, 'Lader gefunden');
  const fehlt: string[] = [];
  for (const f of alle) { if (!f.endsWith('.tsx')) continue; const gesehen = new Set<string>(), offen = bindetEin(f).filter(q => !q.endsWith('.tsx')); let trifft = '';
    while (offen.length && !trifft) { const q = offen.pop()!; if (gesehen.has(q)) continue; gesehen.add(q); if (lader.has(q)) trifft = q; offen.push(...bindetEin(q).filter(p => !p.endsWith('.tsx'))); }
    if (trifft && !/\bentpackenAn\(/.test(text.get(f)!)) fehlt.push(`${kurz(f)} (über ${kurz(trifft)})`); }
  assert.deepEqual(fehlt, [], 'ruft entpackenAn() nicht, lädt aber Modelle');
});

test('Gepackt werden nur die Endungen, die die Lader kennen', () => {
  const m = /\\\.\(([a-z|]+)\)\$/.exec(readFileSync(resolve(SRC, '../vite.config.ts'), 'utf8').split("name: 'modelle-packen'")[1] ?? '');
  assert.equal(m?.[1], 'glb|bin', 'vite.config.ts packt andere Dateien als .glb und .bin: dann muss ihr Lader entpacken und diese Prüfung sie kennen');
});
