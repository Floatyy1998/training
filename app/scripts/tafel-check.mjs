// Passen alle Werte in die Tafel, auch mit großen Zahlen und Puls? node scripts/tafel-check.mjs <Bilderordner> [Adresse]
import { chromium } from 'playwright-core';
import { mock } from './mock.mjs';
const out = process.argv[2], url = process.argv[3] ?? 'http://localhost:4179'; let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok    ' : 'FALSCH', n, x); if (!v) bad++; };
const b = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
const go = async (kind, route) => {
  const c = await b.newContext({ viewport: { width: 1600, height: 900 } }); await c.addInitScript(mock, kind); const p = await c.newPage(), n = kind + (route ? '' : ' ohne Strecke'); p.setDefaultTimeout(15000); p.on('pageerror', e => ok(n + ' Seitenfehler', false, e.message));
  await p.goto(url + '/fahren' + (route ? '?strecke=' + route : '')); if (!route && kind === 'run') await p.getByRole('button', { name: 'Laufen', exact: true }).click(); await p.getByRole('button', { name: 'Verbinden', exact: true }).first().click(); await p.getByText(/^(KICKR TEST|BAND-TEST|MRK-TEST)$/).waitFor(); await p.getByRole('button', { name: kind === 'run' ? 'Loslaufen' : 'Losfahren', exact: true }).click(); await p.locator('.trio').waitFor(); await p.waitForTimeout(5000);
  ok(n + ' kcal in der Tafel', /kcal\s*\d/.test(await p.locator('.trio').innerText()));
  await p.screenshot({ path: `${out}/tafel-${kind}${route ? '' : '-frei'}.png` });
  // Große Werte und Puls einsetzen und nachmessen
  for (const [w, h] of [[1600, 900], [1366, 700], [390, 844], [360, 640]]) for (const hr of [false, true]) {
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
await Promise.all([go('run', 'c.bastei'), go('bike', 'c.alpe-dhuez'), go('run'), go('bike')].map(x => x.catch(e => ok('Ablauf', false, e.message.slice(0, 300))))); await b.close(); process.exit(bad ? 1 : 0);
