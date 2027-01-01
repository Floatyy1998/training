// Spielt den eigenen Welt-Server auf diesem PC: liefert einen Paket-Ordner mit denselben Kopfzeilen wie die nginx-Einrichtung (einrichten.sh) und schreibt jede Anfrage mit.
// node scripts/welt/welt-quelle-test.mjs <Paket-Ordner> [Port 4177] [Protokolldatei] [Vorsilbe wie /rampe]   Bauen dazu mit VITE_WELT_BASIS=http://localhost:4177
import { appendFileSync, readFileSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, resolve, sep } from 'node:path';
import { gzipSync } from 'node:zlib';

const [ordner, port = '4177', protokoll, davor = ''] = process.argv.slice(2), wurzel = resolve(ordner);
const ART = { '.glb': 'model/gltf-binary', '.webp': 'image/webp', '.ktx2': 'image/ktx2', '.json': 'application/json', '.bin': 'application/octet-stream', '.txt': 'text/plain' };
const PACKT = new Set(['application/json', 'model/gltf-binary', 'application/octet-stream', 'text/plain']);

createServer((q, r) => {
  const fertig = (code, kopf = {}, inhalt) => { if (protokoll) appendFileSync(protokoll, JSON.stringify([Date.now(), q.method, q.url, code, inhalt?.length ?? 0, q.headers.origin ?? '']) + '\n'); r.writeHead(code, kopf); r.end(q.method === 'HEAD' ? undefined : inhalt); };
  if (q.method === 'OPTIONS') return fertig(204, { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS', 'Access-Control-Max-Age': '86400' });
  if (q.method !== 'GET' && q.method !== 'HEAD') return fertig(405);
  const weg = q.url.split('?')[0], p = join(wurzel, decodeURIComponent(davor && weg.startsWith(davor) ? weg.slice(davor.length) : weg));
  let s; try { s = statSync(p); } catch { /* fehlt */ }
  if (!p.startsWith(wurzel + sep) || !s?.isFile() || /[\\/]\./.test(p.slice(wurzel.length))) return fertig(404);
  const art = ART[extname(p)] ?? 'application/octet-stream', packen = s.size >= 1024 && PACKT.has(art) && /\bgzip\b/.test(q.headers['accept-encoding'] ?? '');
  const inhalt = packen ? gzipSync(readFileSync(p), { level: 5 }) : readFileSync(p);
  fertig(200, { 'Content-Type': art, 'Content-Length': inhalt.length, ...(packen ? { 'Content-Encoding': 'gzip', Vary: 'Accept-Encoding' } : {}), 'Cache-Control': 'public, max-age=31536000, immutable', 'Access-Control-Allow-Origin': '*', 'Cross-Origin-Resource-Policy': 'cross-origin', 'X-Content-Type-Options': 'nosniff' }, inhalt);
}).listen(+port, () => console.log(`Welt-Server zum Proben: http://localhost:${port} aus ${wurzel}, pid ${process.pid}`));
