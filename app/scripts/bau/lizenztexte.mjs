// Schreibt public/lizenzen.txt: Name, Version, Lizenz und Lizenztext aller Laufzeit-Pakete (dependencies samt Unterpaketen laut package-lock.json). Läuft ohne Netz, vor vite build
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';

const root = new URL('../../', import.meta.url), dir = path => new URL(`${path}/`, root);
const json = url => JSON.parse(readFileSync(url, 'utf8'));
const own = path => readdirSync(dir(path), { withFileTypes: true }).filter(f => f.isFile() && /^(licen[cs]e|copying|notice)/i.test(f.name)).map(f => f.name).sort().map(f => readFileSync(new URL(f, dir(path)), 'utf8').trim()).join('\n\n');
/** Manche Pakete (firebase) liefern keinen Lizenztext mit. Die Apache-Lizenz ist für alle dieselbe: Wortlaut aus einem Paket, das ihn mitbringt */
function apache() {
  for (const p of ['@grpc/grpc-js', 'typescript', 'playwright-core']) for (const f of ['LICENSE', 'LICENSE.txt']) {
    const u = new URL(f, dir(`node_modules/${p}`)); if (!existsSync(u)) continue;
    const t = readFileSync(u, 'utf8'), end = t.indexOf('END OF TERMS AND CONDITIONS');
    if (t.includes('Apache License') && end > 0) return t.slice(t.lastIndexOf('\n', t.indexOf('Apache License')) + 1, end + 'END OF TERMS AND CONDITIONS'.length);
  }
  throw new Error('Wortlaut der Apache-Lizenz nicht gefunden');
}

const lock = json(new URL('package-lock.json', root)).packages;
/** Sucht ein Paket wie Node: erst unter dem Paket, das es braucht, dann Ebene für Ebene darüber */
function find(from, name) {
  for (let p = from; ; p = p.slice(0, Math.max(p.lastIndexOf('/node_modules/'), 0))) {
    const key = `${p ? p + '/' : ''}node_modules/${name}`;
    if (lock[key]) return key;
    if (!p) return null;
  }
}
const seen = new Set(), todo = [''];
while (todo.length) {
  const from = todo.pop(), e = lock[from];
  for (const name of Object.keys({ ...e.dependencies, ...e.optionalDependencies, ...e.peerDependencies })) {
    if (e.peerDependenciesMeta?.[name]?.optional && !e.dependencies?.[name]) continue;
    const key = find(from, name), optional = !!e.optionalDependencies?.[name];
    if (!key || !existsSync(dir(key))) { if (optional) continue; throw new Error(`Paket nicht installiert: ${name}`); }
    if (!seen.has(key)) { seen.add(key); todo.push(key); }
  }
}

const parts = new Map();
for (const path of seen) {
  const p = json(new URL('package.json', dir(path))), name = path.slice(path.lastIndexOf('node_modules/') + 'node_modules/'.length);
  const licence = typeof p.license === 'string' ? p.license : p.license?.type;
  let text = own(path);
  if (!text) {
    if (!licence) throw new Error('Weder Lizenztext noch Lizenzangabe für ' + name);
    const author = typeof p.author === 'string' ? p.author.replace(/ <.*/, '') : p.author?.name;
    text = `Das Paket bringt keine Lizenzdatei mit. Angabe in seiner package.json: ${licence}`
      + (author ? `\nCopyright ${author}` : '') + (licence === 'Apache-2.0' ? `\n\n${apache()}` : '');
  }
  parts.set(`${name}@${p.version}`, { head: `${name} ${p.version} (${licence})`, text });
}
// Pakete mit demselben Wortlaut teilen sich einen Abschnitt, sonst steht die Apache-Lizenz dutzendfach da
const texts = new Map();
for (const k of [...parts.keys()].sort()) { const { head, text } = parts.get(k); texts.set(text, [...texts.get(text) ?? [], head]); }
const sections = [...texts].map(([text, heads]) => `${'='.repeat(72)}\n${heads.join('\n')}\n${'='.repeat(72)}\n\n${text}\n`);
writeFileSync(new URL('public/lizenzen.txt', root), `Lizenzen der Programm-Bibliotheken, die Rampe verwendet\n\n${sections.join('\n\n')}`.replace(/\r\n/g, '\n'));
console.log(`lizenzen.txt: ${parts.size} Pakete`);
