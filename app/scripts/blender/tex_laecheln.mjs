// Kachel bayon_laecheln: Seite eines Gesichterturms wie angkor_gesicht (eigenes Werk), das Gesicht aber so kräftig gezeichnet, dass man es noch bei 25 Bildpunkten Breite erkennt (Bayon von der Straße, 140 bis 200 m).
// Am Bau machen das die tiefen Schatten unter Brauen, Nase und Unterlippe. Aufruf: node tex_laecheln.mjs <Texturensammlung> <sharp-Ordner>
import { createRequire } from 'node:module'; import { copyFileSync, mkdirSync, writeFileSync } from 'node:fs';
const [, , lib, sh] = process.argv, sharp = createRequire(import.meta.url)(sh), Q = lib + '/tex/angkor_gesicht/', Z = lib + '/tex/bayon_laecheln/'; mkdirSync(Z, { recursive: true });
const { width: W } = await sharp(Q + 'color.jpg').metadata(), k = W / 1000;
const svg = (inhalt, grund) => Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${W}" viewBox="0 0 1000 1000"><defs>${[4, 7, 9, 18, 30].map(b => `<filter id="w${b}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${b}"/></filter>`).join('')}</defs><rect width="1000" height="1000" fill="${grund}"/>${inhalt}</svg>`);
const s = (d, b, w, a, c = '#0b0907') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-opacity="${a}" filter="url(#w${b})"/>`, f = (d, b, a, c) => `<path d="${d}" fill="${c ?? '#0b0907'}" fill-opacity="${a}" filter="url(#w${b})"/>`;
// Weiß bleibt, Dunkles drückt ab (multiply)
const dunkel = [
  s('M222 668 C205 760 212 880 300 950 C380 1000 620 1000 700 950 C788 880 795 760 778 668', 18, 46, .62), // Rand des Gesichts
  s('M225 652 L775 652', 9, 26, .65), // Schatten unter dem Stirnband
  s('M282 722 C330 690 430 694 474 730', 9, 34, .60), s('M526 730 C570 694 670 690 718 722', 9, 34, .60), // Höhlen unter den Brauen
  s('M292 742 C340 766 420 766 468 744', 7, 17, .72), s('M532 744 C580 766 660 766 708 742', 7, 17, .72), // geschlossene Lider
  s('M462 742 C458 790 436 806 430 822', 9, 20, .6), s('M538 742 C542 790 564 806 570 822', 9, 20, .6), // Flanken der Nase
  s('M430 834 C470 850 530 850 570 834', 9, 24, .75), // unter der Nase
  s('M326 862 C380 882 440 892 500 884 C560 892 620 882 674 862', 7, 21, .85), // Mund: Winkel hochgezogen
  s('M385 928 C440 944 560 944 615 928', 9, 20, .7), // unter der Unterlippe
  s('M318 846 C306 838 300 824 302 812', 9, 16, .55), s('M682 846 C694 838 700 824 698 812', 9, 16, .55), // Lachfalten
].join('');
const hell = [f('M300 690 C360 664 640 664 700 690 L690 700 C600 676 400 676 310 700Z', 9, .55, '#fff'), s('M500 700 L500 815', 9, 26, .75, '#fff'), f('M455 812 C470 800 530 800 545 812 C540 830 460 830 455 812Z', 9, .7, '#fff'),
  f('M270 790 C290 770 400 772 418 800 C400 840 300 846 270 790Z', 18, .75, '#fff'), f('M730 790 C710 770 600 772 582 800 C600 840 700 846 730 790Z', 18, .75, '#fff'),
  s('M365 868 C420 884 580 884 635 868', 4, 12, .5, '#fff'), s('M400 912 C450 922 550 922 600 912', 4, 14, .75, '#fff'), f('M430 950 C460 940 540 940 570 950 C550 972 450 972 430 950Z', 9, .6, '#fff'), s('M225 610 L775 610', 9, 40, .45, '#fff')].join('');
// Fugen im Gesicht weicher: leicht weichgezeichnete Fassung nur dort
const maske = await sharp(svg(f('M235 660 L765 660 C785 760 780 870 690 935 C620 980 380 980 310 935 C220 870 215 760 235 660Z', 9, .8, '#fff'), '#000')).extractChannel(0).toBuffer(), weich = await sharp(Q + 'color.jpg').blur(9 * k).removeAlpha().joinChannel(maske).png().toBuffer();
const lage = await sharp(svg(hell, '#000')).removeAlpha().linear(.42, 0).png().toBuffer();
let b = await sharp(Q + 'color.jpg').composite([{ input: weich }]).png().toBuffer();
b = await sharp(b).composite([{ input: svg(dunkel, '#fff'), blend: 'multiply' }]).png().toBuffer();
await sharp(b).composite([{ input: lage, blend: 'screen' }]).removeAlpha().jpeg({ quality: 93 }).toFile(Z + 'color.jpg');
for (const n of ['normal', 'rough', 'disp']) copyFileSync(Q + n + '.jpg', Z + n + '.jpg');
writeFileSync(Z + 'meta.json', JSON.stringify({ id: 'bayon_laecheln', titel: 'Seite eines Gesichterturms, kräftig gezeichnet', quelle: 'eigene Rechnung (scripts/blender/tex_laecheln.mjs auf angkor_gesicht)', lizenz: 'CC0 1.0 (eigenes Werk)' }));
