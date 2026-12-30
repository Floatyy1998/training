# Kachel für Machu Picchu (eigenes Werk, CC0): fugenloses Vieleckmauerwerk der Inka aus hellem Granit, jeder Stein leicht bauchig, Fugen haarfein.
# Aufruf: python -I tex_inka.py <Ordner>, danach color/normal/disp/rough.raw (1024, RGB) in JPG wandeln
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex_angkor import fbm, st, weich  # noqa: E402
N, B = 1024, 4.
r = np.random.default_rng(5); reihen = 9; P = []
for i in range(reihen):
    n = int(r.integers(6, 9)); x = (np.arange(n) + r.uniform(0, 1) + r.uniform(-.24, .24, n)) / n
    for q in x: P.append((q % 1, (i + .5 + r.uniform(-.17, .17)) / reihen))
P = np.array(P); T = np.arange(len(P)); alle = np.concatenate([P + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]); nr = np.tile(T, 9)
q = np.linalg.norm(alle - .5, axis=1) < 1.; alle, nr = alle[q] * (B, B * 1.55), nr[q]
u = (np.arange(N) + .5) / N; X, Y = np.meshgrid(u, u); w = .012
X2, Y2 = (X + w * (fbm(8, 8, 3) - .5)) * B, (Y + w * (fbm(8, 8, 9) - .5)) * B * 1.55
d1 = np.full((N, N), 9.); d2 = d1.copy(); i1 = np.zeros((N, N), int); i2 = i1.copy()
for k, (a, b) in enumerate(alle):
    d = np.hypot(X2 - a, Y2 - b); neu = d < d1; zwei = ~neu & (d < d2)
    d2 = np.where(neu, d1, np.where(zwei, d, d2)); i2 = np.where(neu, i1, np.where(zwei, k, i2)); d1 = np.where(neu, d, d1); i1 = np.where(neu, k, i1)
rand = (d2 ** 2 - d1 ** 2) / (2 * np.linalg.norm(alle[i1] - alle[i2], axis=-1) + 1e-6); stein = nr[i1]
z = r.normal(0, 1, (len(P), 4)); bauch = 1 - np.exp(-rand / .055); fuge = np.exp(-(rand / .010) ** 2)
h = .045 * bauch + .006 * z[stein, 0] - .02 * fuge + .010 * (fbm(48, 48, 21, 5) - .5) + .012 * (fbm(12, 12, 25, 4) - .5)
c = np.array([.40, .385, .355]) * (1 + .11 * z[stein, 1])[..., None] * (1 + .035 * z[stein, 2:3] * .6 * np.array([1.2, 0, -1.2]))
c = c * (.80 + .40 * fbm(120, 120, 31, 3, .8))[..., None]                                                            # Körner im Granit
f = (st(.54, .72, fbm(9, 9, 41, 6, .7)) * .55)[..., None]; c = c * (1 - f) + np.array([.17, .16, .145]) * f            # dunkle Krusten
f = (st(.60, .72, fbm(14, 14, 51, 6, .7)) * .6)[..., None]; c = c * (1 - f) + np.array([.58, .575, .50]) * f           # helle Flechten
f = (st(.66, .76, fbm(18, 18, 61, 5, .7)) * .5)[..., None]; c = c * (1 - f) + np.array([.42, .33, .13]) * f            # rostgelbe Flechten
f = (np.exp(-(rand / .011) ** 2) * .85 + .25 * np.exp(-rand / .05))[..., None]; c = c * (1 - np.clip(f, 0, .92)) + np.array([.05, .047, .04]) * np.clip(f, 0, .92)
c = np.clip(c, .02, .9); s = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); m = B / N
n = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / m, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / m, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
D = os.path.join(sys.argv[1], 'inka_mauer'); os.makedirs(D, exist_ok=True); hh = (h - h.min()) / (h.max() - h.min())
for name, a in (('color', s), ('normal', n * .5 + .5), ('disp', np.repeat(hh[..., None], 3, 2)), ('rough', np.full((N, N, 3), .86))): (np.clip(a, 0, 1) * 255).astype(np.uint8).tofile(D + '/' + name + '.raw')
json.dump({'id': 'inka_mauer', 'titel': 'Vieleckmauerwerk der Inka', 'quelle': 'eigene Rechnung (scripts/blender/tex_inka.py)', 'lizenz': 'CC0 1.0 (eigenes Werk)'}, open(D + '/meta.json', 'w', encoding='utf-8'), ensure_ascii=False)
