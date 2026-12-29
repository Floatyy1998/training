// Elefantenhaut: dunklere Falten und heller Staubton, gerechnet aus Normal- und ORM-Karte (keine neue Blender-Runde).
// node haut.cjs <S> <Quellordner> <Zielordner> [nur-messen]
const sharp = require(process.argv[2] + '/flora/tools/node_modules/sharp'), fs = require('fs'), [, , , QUELLE, ZIEL, nurMessen] = process.argv, N = 2048;
const roh = async (f, n, k) => (await sharp(f).resize(n, n, { kernel: 'cubic' }).removeAlpha().raw().toBuffer({ resolveWithObject: true })).data;
const weich = async (a, sigma) => { const b = Buffer.alloc(N * N); for (let i = 0; i < N * N; i++) b[i] = Math.max(0, Math.min(255, 128 + a[i] * 127)); const o = await sharp(b, { raw: { width: N, height: N, channels: 1 } }).blur(sigma).extractChannel(0).raw().toBuffer(); if (o.length !== N * N) throw new Error("weich: " + o.length); const r = new Float32Array(N * N); for (let i = 0; i < N * N; i++) r[i] = (o[i] - 128) / 127; return r; };
(async () => {
  const nm = await roh(QUELLE + '/elefant-normal.webp', N), orm = await roh(QUELLE + '/elefant-orm.webp', N), nx = new Float32Array(N * N), ny = new Float32Array(N * N), ao = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) { nx[i] = (nm[i * 3] - 128) / 127; ny[i] = (nm[i * 3 + 1] - 128) / 127; ao[i] = orm[i * 3] / 255; }
  // Tal oder Rücken: Ableitung der Normalen. Für das Vorzeichen der grünen Achse beide Fälle gegen die Verschattung prüfen
  const div = s => { const d = new Float32Array(N * N); for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) { const i = y * N + x; d[i] = (nx[i + 1] - nx[i - 1]) + s * (ny[i + N] - ny[i - N]); } return d; };
  const korr = (a, b) => { let sa = 0, sb = 0, n = 0; for (let i = 0; i < N * N; i += 7) { sa += a[i]; sb += b[i]; n++; } sa /= n; sb /= n; let ab = 0, aa = 0, bb = 0; for (let i = 0; i < N * N; i += 7) { const x = a[i] - sa, y = b[i] - sb; ab += x * y; aa += x * x; bb += y * y; } return ab / Math.sqrt(aa * bb); };
  const dA = await weich(div(-1), 3), dB = await weich(div(1), 3), kA = korr(dA, ao), kB = korr(dB, ao), /* Blender backt mit Grün nach oben: Tal = +Laplace der Höhe = -(dnx/dx - dny/dy im Bild). Die Verschattung taugt nicht zur Probe, sie hängt an der groben Form */ s = -1, vz = 1;
  console.log('Zusammenhang Tal↔Verschattung: grün unten', kA.toFixed(3), 'grün oben', kB.toFixed(3), '→ gewählt', s, 'Vorzeichen', vz);
  const d0 = div(s), fein = await weich(d0, 1.2), grob = await weich(d0, 5), breit = await weich(d0, 14), tal = new Float32Array(N * N); let st = 0;
  for (let i = 0; i < N * N; i++) { tal[i] = -vz * (fein[i] * 0.45 + grob[i] * 2.2 + breit[i] * 2.5); st += tal[i] * tal[i]; } st = Math.sqrt(st / (N * N)); console.log('Streuung Tal', st.toFixed(4));
  if (nurMessen) return;
  const GRENZE = { staub: 34, schiefer: 30, ocker: 78 }; const STAUB = { staub: [196, 180, 156], schiefer: [158, 150, 140], ocker: [201, 150, 112] };
  for (const v of ['staub', 'schiefer', 'ocker']) {
    const c = await roh(`${QUELLE}/elefant-${v}.webp`, N), o = Buffer.alloc(N * N * 3), D = STAUB[v]; let vor = 0, nach = 0;
    for (let i = 0; i < N * N; i++) { const R = c[i * 3], Gn = c[i * 3 + 1], Bl = c[i * 3 + 2], hell = (R + Gn + Bl) / 3, bunt = Math.max(R, Gn, Bl) - Math.min(R, Gn, Bl), haut = Math.max(0, Math.min(1, (hell - 62) / 20)) * Math.max(0, Math.min(1, (182 - hell) / 16)) * Math.max(0, Math.min(1, (GRENZE[v] - bunt) / 8)); /* Stoßzähne, Augen, Maul und Nägel bleiben, wie sie sind */ const t = Math.max(-2.5, Math.min(2.5, tal[i] / st)) * haut, a = 1 - (1 - ao[i]) * haut;
      // Falten: Täler dunkler und etwas satter, Rücken eine Spur heller. Verschattung vertieft die breiten Falten
      const f = (t > 0 ? 1 - .07 * Math.min(t, 1.8) : 1 - .035 * t) * (.74 + .26 * Math.min(1, a * 1.12));
      // Staub: liegt auf den freien, erhabenen Flächen, nicht in den Falten
      const frei = haut * Math.max(0, Math.min(1, (a - .72) / .22)) * Math.max(0, Math.min(1, .55 - t * .7)), k = .26 * frei;
      for (let j = 0; j < 3; j++) { const x = c[i * 3 + j]; vor += x; let y = x * (1 + (f * 1.07 - 1) * haut); y += (D[j] - y) * k; if (t > .6) y *= j === 2 ? 1 - .02 * Math.min(t, 2) : 1; y = Math.max(0, Math.min(255, y)); o[i * 3 + j] = y; nach += y; } }
    console.log(v, 'mittlere Helligkeit', (vor / (N * N * 3)).toFixed(1), '→', (nach / (N * N * 3)).toFixed(1));
    const bild = sharp(o, { raw: { width: N, height: N, channels: 3 } }); await bild.clone().webp({ quality: +(process.env.Q ?? 70), effort: 6 }).toFile(`${ZIEL}/elefant-${v}.webp`); await bild.clone().resize(512, 512, { kernel: 'lanczos3' }).webp({ quality: 76, effort: 6 }).toFile(`${ZIEL}/elefant-${v}.h.webp`);
    const s2 = await sharp(`${ZIEL}/elefant-${v}.webp`).stats(); console.log('  ', v, s2.channels.map(q => Math.round(q.mean) + '±' + Math.round(q.stdev)).join(' '), fs.statSync(`${ZIEL}/elefant-${v}.webp`).size, fs.statSync(`${ZIEL}/elefant-${v}.h.webp`).size);
  }
})();
