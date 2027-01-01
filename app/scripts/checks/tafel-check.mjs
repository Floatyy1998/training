// Passen alle Werte in die Tafel, auch mit großen Zahlen und Puls? node scripts/checks/tafel-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { bildplatz } from '../schlange.mjs'; import { tafel, wert } from '../leiste.mjs';
import { mock } from '../mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
await bildplatz(); const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
/** Große Werte in die Leiste schreiben und nachmessen: alles im Bild, nichts abgeschnitten oder übereinander, kein Knopf verdeckt */
const BREIT = [[1600, 900], [1366, 700], [1100, 700], [950, 600]], HOCH = [[360, 640], [360, 740], [390, 844], [430, 932]];
const leiste = async (p, kind, n, sel = '.whud', sizes = BREIT) => {
  const fest = sel === '.wfest';
  for (const [w, h] of sizes) for (const hr of [false, true]) {
    await p.setViewportSize({ width: w, height: h }); await p.waitForTimeout(300);
    const r = await p.evaluate(async ([kind, hr, sel]) => {
      const fest = sel === '.wfest', bar = document.querySelector(sel), spalten = bar.style.getPropertyValue('--sp'), eng = bar.classList.contains('eng'), cell = name => [...bar.querySelectorAll('.wv')].find(c => c.querySelector('span').textContent.startsWith(name));
      const extra = (name, label, before) => { let c = cell(name); if (!c) { c = document.createElement('div'); c.className = 'wv'; c.dataset.probe = ''; c.innerHTML = '<b></b><span></span>'; bar.insertBefore(c, before); } c.querySelector('span').textContent = label; return c; };
      bar.querySelectorAll('[data-probe]').forEach(e => e.remove());
      const put = () => {
        const set = (name, v) => { cell(name).querySelector('b').textContent = v; };
        bar.querySelector('.wmain strong').textContent = kind === 'run' ? '12,8' : '1088';
        if (kind === 'run') { set('pro km', '14:59'); set('Schritte', '12.345'); } else { set('km/h', '58,8'); set('Trittfrequenz', '105'); }
        cell('Steigung').querySelector('b').innerHTML = '<i style="background:#e5484d"></i>−28,6 %'; set('kcal', '1.234');
        if (hr) { extra('Puls', 'Puls, Zone 5', cell('Steigung')).querySelector('b').innerHTML = '<i style="background:#e5484d"></i>188'; if (kind === 'bike') extra('Gang', 'Gang', cell('kcal')).querySelector('b').textContent = '24'; }
        else if (kind === 'bike' && !fest) { let e = bar.querySelector('.wmain em'); if (!e) { e = document.createElement('em'); e.dataset.probe = ''; bar.querySelector('.wmain').insertBefore(e, bar.querySelector('.wpow')); } e.textContent = 'Ziel 1088'; }
        // Am Handy stehen die Zellen in zwei Reihen, die Spaltenzahl rechnet sonst die Seite aus
        if (fest) { const z = bar.querySelectorAll('.wv').length; bar.style.setProperty('--sp', Math.ceil(z / 2)); bar.classList.toggle('eng', z > 4); }
      };
      // Die Leiste misst sich selbst nach (ResizeObserver und alle 1,5 s), danach die Werte noch einmal setzen, falls die Seite sie überschrieben hat
      put(); await new Promise(r => setTimeout(r, 1800)); put();
      const q = e => e.getBoundingClientRect(), hit = (a, b, s = 1) => a.left < b.right - s && a.right > b.left + s && a.top < b.bottom - s && a.bottom > b.top + s, B = q(bar), S = q(bar.parentElement), name = c => c.querySelector('span').textContent;
      const inside = r => r.left >= Math.max(0, S.left) - 1 && r.right <= Math.min(innerWidth, S.right) + 1 && r.top >= Math.max(0, S.top) - 1 && r.bottom <= (fest ? S.bottom : Math.min(innerHeight, S.bottom)) + 1;
      const cells = [...bar.querySelectorAll('.wmain,.wv')], out = cells.filter(c => !inside(q(c))).map(name);
      const texts = cells.flatMap(c => [...c.querySelectorAll('strong,span,em,b')].map(e => { const g = document.createRange(); g.selectNodeContents(e); return { c, t: e.textContent, r: g.getBoundingClientRect() }; }));
      const clip = texts.filter(({ c, r }) => { const C = q(c); return r.left < C.left - 1 || r.right > C.right + 1 || r.top < C.top - 3 || r.bottom > C.bottom + 3; }).map(x => x.t);
      const clash = texts.flatMap((a, i) => texts.slice(i + 1).filter(b => Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left) > 1 && Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top) > .3 * Math.min(a.r.height, b.r.height)).map(b => a.t + '/' + b.t));
      const near = [...document.querySelectorAll('.viewctl,.wmenuknopf,.wcredit summary,.maplibregl-ctrl-attrib-button')].filter(e => q(e).width), over = near.filter(e => hit(B, q(e))).map(e => e.className || e.parentElement.className);
      if (fest && document.documentElement.scrollWidth > innerWidth) out.push('Seite zu breit');
      const zellen = cells.length - 1;
      return { eng, spalten, zellen, out, clip, clash, over, near: near.map(e => (e.className || e.tagName).toString().split(' ')[0]).join(' '), k: (+bar.style.getPropertyValue('--k')).toFixed(2) };
    }, [kind, hr, sel]);
    const fehler = ['out', 'clip', 'clash', 'over'].filter(k => r[k].length).map(k => `${{ out: 'ragt aus dem Bild', clip: 'abgeschnitten', clash: 'läuft ineinander', over: 'verdeckt' }[k]}: ${r[k].join(' ')}`);
    ok(`${n} Leiste ${w}x${h}${hr ? ' mit Puls' : ''}`, !fehler.length, `${fehler.join('; ') || 'passt'} (${fest ? r.zellen + ' Zellen' : `Größe ${r.k}; daneben ${r.near || 'nichts'}`})`);
    if (w === 950 || w === 360 && h === 740) await p.screenshot({ path: `${out}/leiste-${n.replace(/ /g, '-')}${hr ? '-puls' : ''}.png` });
    if (fest) await p.evaluate(([v, eng]) => { const e = document.querySelector('.wfest'); e.style.setProperty('--sp', v); e.classList.toggle('eng', eng); }, [r.spalten, r.eng]);
    await p.evaluate(() => document.querySelectorAll('[data-probe]').forEach(e => e.remove()));
  }
  await p.setViewportSize({ width: 1600, height: 900 });
};
/** In der 3D-Welt stehen rechts unten Menü und Quellen neben der Leiste, kleinste Grafikstufe genügt */
const welt = async () => {
  const c = await b.newContext({ viewport: { width: 1600, height: 900 } }); await c.addInitScript(mock, 'bike'); await c.addInitScript(() => { localStorage.ansicht = '"welt"'; localStorage.setItem('welt.grafik', '1'); }); const p = await c.newPage(); p.setDefaultTimeout(30000); p.on('pageerror', e => ok('Welt Seitenfehler', false, e.message));
  await p.goto(url + '/fahren?strecke=c.alpe-dhuez'); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText('KICKR TEST').waitFor(); await p.getByRole('button', { name: 'Losfahren', exact: true }).click(); await p.locator('.whud').waitFor(); await p.locator('.wcredit summary').waitFor({ timeout: 150000 }); await p.waitForTimeout(3000);
  await leiste(p, 'bike', 'bike Welt'); await c.close();
};
const go = async (kind, route) => {
  const c = await b.newContext({ viewport: { width: 1600, height: 900 } }); await c.addInitScript(mock, kind); const p = await c.newPage(), n = kind + (route ? '' : ' ohne Strecke'); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(n + ' Seitenfehler', false, e.message));
  await p.goto(url + '/fahren' + (route ? '?strecke=' + route : '')); if (!route && kind === 'run') await p.getByRole('button', { name: 'Laufen', exact: true }).click(); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/^(KICKR TEST|BAND-TEST|MRK-TEST)$/).waitFor(); await p.getByRole('button', { name: kind === 'run' ? 'Loslaufen' : 'Losfahren', exact: true }).click(); await tafel(p).waitFor(); await p.waitForTimeout(5000);
  ok(n + ' kcal in der Tafel', /^[\d.]+$/.test(await wert(p, 'kcal').innerText()));
  await p.screenshot({ path: `${out}/tafel-${kind}${route ? '' : '-frei'}.png` });
  // Große Werte und Puls einsetzen und nachmessen
  // Mit Strecke: breit die Leiste im Bild, hochkant die über dem Bild
  if (route) { await leiste(p, kind, n); await leiste(p, kind, n + ' hochkant', '.wfest', HOCH); await p.setViewportSize({ width: 1600, height: 900 }); }
  // Die Tafel: quer am Handy auch mit Strecke
  for (const [w, h] of route ? [[844, 390], [667, 375]] : [[1600, 900], [1366, 700], [390, 844], [360, 640]]) for (const hr of [false, true]) {
    await p.setViewportSize({ width: w, height: h }); await p.waitForTimeout(150);
    const r = await p.evaluate(([kind, hr]) => {
      const f = document.querySelector('.field-main'), keep = f.cloneNode(true), t = keep.querySelector('.trio'), v = kind === 'run' ? ['−28,6 %', '12.345', '1.234'] : ['−28,6 %', '105', '58,8', '1.234'];
      [...t.children].forEach((d, i) => { d.querySelector('b').textContent = v[i] ?? '188'; }); if (hr && t.children.length === v.length) { const d = t.lastElementChild.cloneNode(true); d.querySelector('h2').textContent = 'Puls'; d.querySelector('b').textContent = '188'; t.append(d); }
      keep.querySelector('.hz')?.remove(); if (hr) keep.querySelector('.lead').insertAdjacentHTML('beforeend', '<div class="hz"><span>Unter Zone 1</span><div>' + '<i></i>'.repeat(5) + '</div></div>');
      keep.querySelector('.lead strong').textContent = kind === 'run' ? '12,8' : '1088'; f.style.display = 'none'; f.after(keep);
      const spots = () => [...t.children].map(d => { const r = d.getBoundingClientRect(); return Math.round(r.top) + ',' + (t.matches('.nomap *') ? '' : Math.round(r.left / 40)); }).join(' '), big = spots(), wide = [...t.children].map(d => d.querySelector('b').textContent); [...t.children].forEach(d => { d.querySelector('b').textContent = '1'; }); const small = spots(); [...t.children].forEach((d, i) => { d.querySelector('b').textContent = wide[i]; });
      const text = [...t.children].flatMap(d => [...d.children].map(e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); })), clash = !t.matches('.nomap *') && text.some((a, i) => text.some((b, j) => j !== i && a.left <= b.left && b.left < a.right + 9 && a.top < b.bottom - .3 * b.height && b.top < a.bottom - .3 * a.height));
      const F = keep.getBoundingClientRect(), T = t.getBoundingClientRect(), L = keep.querySelector('.lead').getBoundingClientRect(), S = keep.querySelector('.lead strong'), cells = [...t.children].map(d => d.getBoundingClientRect());
      const grid = getComputedStyle(t).display === 'grid', res = { clash, jump: grid && big !== small, out: cells.some(c => c.bottom > F.bottom + 1 || c.right > F.right + 1 || c.top < F.top - 1), over: cells.some(c => c.top < L.bottom - 1 && c.left < S.getBoundingClientRect().left + S.scrollWidth - 1 && T.left < L.right - 1), rows: new Set(cells.map(c => Math.round(c.top))).size };
      keep.remove(); f.style.display = ''; return res;
    }, [kind, hr]); ok(`${n} ${w}x${h}${hr ? ' mit Puls' : ''}`, !r.out && !r.over && !r.clash && !r.jump, r.clash ? 'läuft ineinander' : r.jump ? 'springt' : r.out ? 'ragt heraus' : r.over ? 'überdeckt sich' : r.rows + ' Zeile(n)');
  }
  await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(400); await p.screenshot({ path: `${out}/tafel-${kind}${route ? '' : '-frei'}-handy.png` }); await c.close();
};
await Promise.all([go('run', 'c.bastei'), go('bike', 'c.alpe-dhuez'), go('run'), go('bike')].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await welt().catch(e => ok('Ablauf Welt', false, e.message.slice(0, 300))); await b.close(); process.exit(bad ? 1 : 0);
