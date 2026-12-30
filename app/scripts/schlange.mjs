// Warteschlange für Prüf-Browser: der erste ab 8 GB freiem Speicher (nach 15 Minuten Warten ab 6), ein zweiter ab 11, ein dritter ab 14. Dem Nutzer bleiben so rund 6 GB. Je Browser sind es inzwischen gut 1 bis 2,4 GB (Wunsch des Nutzers). import { bildplatz } from './schlange.mjs'; await bildplatz(); vor chromium.launch. Grafik-Unterbau ist Direct3D; der Grafiktreiber bindet auf diesem PC rund 5,5 GB je Browser, auf jedem Unterbau (29.12. gemessen: OpenGL spart nichts). ANGLE=gl ist nur eine gelegentliche Gegenprobe für Handys und Linux und braucht zusätzlich --ui-disable-partial-swap, sonst stirbt Chromes Grafikprozess beim Anzeigen (siehe S/glwelt/patch.md). Der Platz wird beim Ende des Programms von selbst frei
import { appendFileSync, mkdirSync, writeFileSync, readFileSync, readdirSync, rmSync, statSync, utimesSync } from 'node:fs'; import { tmpdir, freemem, setPriority, constants } from 'node:os'; import { join } from 'node:path';
const PLAETZE = 2, RESERVE = [15, 30].map(g => g * 2 ** 30), dir = i => join(tmpdir(), 'rampe-bildplatz-' + i), lebt = pid => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === 'EPERM'; } };
// Niedrige Priorität, die der Browser erbt: Die Programme des Nutzers gehen vor
try { setPriority(constants.priority.PRIORITY_BELOW_NORMAL); } catch { /* dann eben normal */ }
// Länger als GRENZE Sekunden belegt kein Lauf einen Platz, sonst warten alle anderen. BILD_LANG=1 hebt das auf, nur nach Absprache
const GRENZE = +(process.env.BILD_GRENZE ?? 400);
// BILD_VORRANG=1 stellt einen Lauf eine Stunde nach vorn, nur nach Absprache.
// Reihenfolge nach Ankunft: Jeder Wartende hat eine Nummer im Ordner, nur der vorderste darf einen Platz nehmen. Nummern toter Programme verfallen
// Lebenszeichen: Wer wartet oder einen Platz hält, fasst seine Datei regelmäßig an. Windows vergibt Prozessnummern neu; ohne das hielt die Nummer eines längst beendeten Laufs die ganze Schlange auf (28.12., 16:08)
const frisch = (datei, ms) => { try { return Date.now() - statSync(datei).mtimeMs < ms; } catch { return false; } }, puls = datei => { try { const t = new Date(); utimesSync(datei, t, t); } catch { /* gerade gelöscht, wird neu angelegt */ } };
const REIHE = join(tmpdir(), 'rampe-bildschlange'), vorn = z => { for (const f of readdirSync(REIHE).sort()) { if (f === z) return true; const pid = +f.split('-')[1]; if (pid && lebt(pid) && frisch(join(REIHE, f), 90000)) return false; rmSync(join(REIHE, f), { force: true }); } writeFileSync(join(REIHE, z), ''); return false; };
export async function bildplatz(max = 3600000) {
  const start0 = Date.now(); let gebucht = false;
  const bis = Date.now() + max; mkdirSync(REIHE, { recursive: true });
  // Je Helfer höchstens 2 wartende Läufe: Am 29.12. warteten 80 Läufe, die allein den Speicher füllten, und der Wächter schloss darum laufende Browser. Der Helfer ergibt sich aus seinem Arbeitsordner
  const wer = (process.argv.slice(1).join(' ').match(/scratchpad[\\/]([a-z0-9]+)[\\/]/) ?? [])[1] ?? '';
  if (wer && !process.env.BILD_MEHR && readdirSync(REIHE).filter(f => f.endsWith('-' + wer) && lebt(+f.split('-')[1]) && frisch(join(REIHE, f), 90000)).length >= 2) { console.error('SCHLANGE VOLL: Von dir warten schon 2 Bildläufe. Dieser Lauf wurde NICHT angestellt. Stell keinen weiteren an: Warte im selben Zug auf die Ergebnisse der zwei wartenden Läufe (Ausgabe lesen, nicht den Zug beenden) und stell erst danach den nächsten an.'); process.exit(4); }
  const z = `${Date.now() - (process.env.BILD_VORRANG ? 3600000 : 0)}-${process.pid}-${(process.argv[1] ?? '').split(/[\\/]/).pop()}${wer ? '-' + wer : ''}`, weg = () => rmSync(join(REIHE, z), { force: true }); writeFileSync(join(REIHE, z), ''); process.once('exit', weg);
  for (;;) {
    puls(join(REIHE, z)); if (!vorn(z)) { if (Date.now() > bis) { weg(); throw new Error('Kein freier Bildplatz nach ' + max / 1000 + ' s'); } await new Promise(r => setTimeout(r, 700 + Math.random() * 300)); continue; }
    for (let i = 1; i <= PLAETZE; i++) { const d = dir(i); if (freemem() < (i === 1 && Date.now() > bis - max + 900000 ? 14 * 2 ** 30 : RESERVE[i - 1])) break;
      try { mkdirSync(d); writeFileSync(join(d, 'pid'), String(process.pid)); weg(); const an = Date.now(), frei = () => { try { if (!gebucht) { gebucht = true; appendFileSync(join(tmpdir(), 'rampe-bildlaeufe.log'), `${new Date().toTimeString().slice(0, 8)} gewartet ${Math.round((an - start0) / 1000)} s, gelaufen ${Math.round((Date.now() - an) / 1000)} s, ${process.argv.slice(1).join(' ').slice(-220)}\n`); } } catch { /* nur zur Übersicht */ } try { if (readFileSync(join(d, 'pid'), 'utf8') === String(process.pid)) rmSync(d, { recursive: true, force: true }); } catch { /* schon weg */ } };
        const herz = setInterval(() => puls(join(d, 'pid')), 20000); herz.unref(); process.once('exit', frei); for (const s of ['SIGINT', 'SIGTERM', 'SIGBREAK']) process.once(s, () => { frei(); process.exit(1); });
        if (!process.env.BILD_LANG) setTimeout(() => { console.error(`ZEITGRENZE: ${GRENZE} s am Bildplatz sind um. Dieser Lauf endet hier, fertige Bilder bleiben. Den Rest als neuen, kleineren Lauf anstellen.`); process.exit(3); }, GRENZE * 1000).unref();
        return frei; }
      catch { try { let pid = 0; try { pid = +readFileSync(join(d, 'pid'), 'utf8'); } catch { /* wird gerade angelegt */ } if (pid ? !lebt(pid) || !frisch(join(d, 'pid'), (GRENZE + 80) * 1000) : Date.now() - statSync(d).mtimeMs > 5000) rmSync(d, { recursive: true, force: true }); } catch { /* ein anderer war schneller */ } } }
    if (Date.now() > bis) { weg(); throw new Error('Kein freier Bildplatz nach ' + max / 1000 + ' s'); } await new Promise(r => setTimeout(r, 300 + Math.random() * 400));
  }
}
// SPARTAKT: Ein Prüf-Browser zeichnet sonst bis zu 240 Bilder je Sekunde und belegt damit mehrere Kerne. Sobald die Szene steht, reichen rund 30. Gilt für jedes Skript, das diese Datei einbindet.
// Skripte, die Bildraten oder Ruckler messen, laufen ungebremst, ebenso alles mit FREI=1 davor. Ohne eigene Angabe gilt gebremst die Grafikstufe 3
if (!process.env.FREI && !/ruckel|sprung|tier-last|tempo/.test(process.argv[1] ?? '')) try {
  const { chromium } = await import('playwright-core'), start = chromium.launch.bind(chromium);
  const bremse = () => { try { if (!localStorage.getItem('welt.grafik')) localStorage.setItem('welt.grafik', '3'); } catch { /* leere Seite ohne Speicher */ } // Gebremst hielte die Automatik den PC für schwach und schaltete herunter
    const raf = window.requestAnimationFrame.bind(window), caf = window.cancelAnimationFrame.bind(window), offen = new Map(); let steht = false, n = 0;
    const fertig = () => steht ||= !!window.__ready || (++n % 10 === 0 && !!document.querySelector('.world[data-ready]'));
    window.requestAnimationFrame = f => { if (!fertig()) return raf(f); const id = 1e9 + ++n, z = { t: 0, r: 0 }; offen.set(id, z); z.t = setTimeout(() => { z.r = raf(t => { offen.delete(id); f(t); }); }, 26); return id; };
    window.cancelAnimationFrame = id => { const z = offen.get(id); if (!z) return caf(id); clearTimeout(z.t); if (z.r) caf(z.r); offen.delete(id); }; };
  chromium.launch = async o => { const angle = '--use-angle=' + (process.env.ANGLE || 'd3d11'); o = { ...o, args: [...(o?.args ?? []).filter(x => !x.startsWith('--use-angle=')), angle, ...(process.env.ANGLE === 'gl' ? ['--ui-disable-partial-swap'] : [])] }; const b = await start(o), neu = b.newContext.bind(b), seite = b.newPage.bind(b); b.newContext = async q => { const c = await neu(q); await c.addInitScript(bremse); return c; }; b.newPage = async q => { const p = await seite(q); await p.addInitScript(bremse); return p; }; return b; };
} catch { /* ohne Playwright gibt es nichts zu bremsen */ }
