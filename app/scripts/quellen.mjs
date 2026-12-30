// Erzeugt src/lib/quellen.json (3D-Modelle und Schriften für die Seite /quellen) aus der Lizenzliste.
// Aufruf: node scripts/quellen.mjs <pfad/zu/roh.json>   (roh.json kommt aus scripts/lizenzen.mjs). Der Bau braucht das Skript nicht.
import { readFileSync, writeFileSync } from 'node:fs';

const file = process.argv[2];
if (!file) throw new Error('Aufruf: node scripts/quellen.mjs <roh.json>');
const roh = JSON.parse(readFileSync(file, 'utf8'));

// CC-BY-Modelle. Dienste zur Laufzeit (Luftbilder, Satellit) stehen in src/lib/aerial.ts und auf der Seite selbst
const ccby = roh.filter(e => e.lizenz === 'CC BY 4.0' && e.pfad.some(p => p.startsWith('models/'))).map(e => {
  const m = e.was.match(/„(.+?)“ von (.+?), (https?:\/\/[^\s,]+)/);
  if (!m) throw new Error('CC-BY-Eintrag nicht lesbar: ' + e.was);
  return { title: m[1], author: m[2], link: m[3], licence: 'CC BY 4.0', licenceLink: 'https://creativecommons.org/licenses/by/4.0/deed.de' };
});

// Schriftnamen aus Dateinamen und Sammelangaben lesen
const NAMES = { NotoSans: 'Noto Sans', NotoSansCJK: 'Noto Sans CJK', NotoSerifTibetan: 'Noto Serif Tibetan', NotoSansDevanagari: 'Noto Sans Devanagari', NotoSansArabic: 'Noto Sans Arabic',
  NotoSansKR: 'Noto Sans KR', NotoSerifKR: 'Noto Serif KR', NotoSansSC: 'Noto Sans SC', NotoSerifSC: 'Noto Serif SC', NotoSansTC: 'Noto Sans TC', NotoSerifTC: 'Noto Serif TC', 'Noto Sans JP/SC/KR': 'Noto Sans JP, Noto Sans SC, Noto Sans KR',
  PlayfairDisplaySC: 'Playfair Display SC', DelaGothicOne: 'Dela Gothic One', YuseiMagic: 'Yusei Magic', KaiseiDecol: 'Kaisei Decol', DoHyeon: 'Do Hyeon', BlackHanSans: 'Black Han Sans', MaShanZheng: 'Ma Shan Zheng',
  NanumBrush: 'Nanum Brush Script', LXGWWenKaiTC: 'LXGW WenKai TC', BeVietnamPro: 'Be Vietnam Pro', MPLUS1p: 'M PLUS 1p', YujiSyuku: 'Yuji Syuku', KosugiMaru: 'Kosugi Maru', Anton: 'Anton', Lobster: 'Lobster' };
const fonts = { ofl: new Set(), apache: new Set(), bitstream: new Set() };
for (const e of roh) {
  const l = e.lizenz || '';
  if (e.quelle === 'Schriftprojekt' || e.quelle === '@fontsource-variable') {
    const into = /Apache/.test(l) ? fonts.apache : /Bitstream/.test(l) ? fonts.bitstream : fonts.ofl;
    let s = e.was.replace(/^Schrift der Schilder: /, '').replace(/ \([^)]*\)$/, '').replace(/^tuerkei\/\w+-/, '').replace(/-(Regular|Bold|SemiBold|Black)$/, '');
    for (const n of (NAMES[s] ?? s).split(', ')) for (const m of (NAMES[n] ?? n).split(', ')) into.add(m);
  } else {
    const m = l.match(/Schrift(?:en)?: (.+?) \((?:SIL )?OFL/); if (m) for (const n of m[1].split(', ')) fonts.ofl.add(n);
  }
}
if (fonts.bitstream.delete('Bfont')) fonts.bitstream.add('Bfont (in Blender eingebaut, abgeleitet von Bitstream Vera Sans)');
const list = s => [...s].sort((a, b) => a.localeCompare(b, 'de'));
const out = { ccby, fonts: { ofl: list(fonts.ofl), apache: list(fonts.apache), bitstream: list(fonts.bitstream) } };
writeFileSync(new URL('../src/lib/quellen.json', import.meta.url), JSON.stringify(out, null, 1) + '\n');
console.log(JSON.stringify(out));
