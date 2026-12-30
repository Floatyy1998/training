# Kachel für die Bastei (eigenes Werk, CC0): Elbsandstein, waagrechte Lagen mit Kehlen und Wabenlöchern, hellgrau bis ocker, dunkle Krusten.
# Aufruf: python -I tex_elbsand.py <Ordner>, danach color/normal/disp/rough.raw (1024, RGB) in JPG wandeln
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex_angkor import fbm, st, weich  # noqa: E402
N, B = 1024, 7.
r = np.random.default_rng(8); u = (np.arange(N) + .5) / N; X, Y = np.meshgrid(u, u)
rund = lambda n, m, s, o=5, p=.55: (lambda a: a * (1 - st(.86, 1., Y)) + np.roll(a, N // 2, 0) * st(.86, 1., Y))(fbm(n, m, s, o, p))  # auch senkrecht nahtlos
k = [0.]
while k[-1] < 1: k.append(k[-1] + r.uniform(.035, .13))
k = np.array(k) / k[-1]; y = (Y + .10 * (rund(3, 3, 5, 3) - .5) + .022 * (rund(14, 5, 6, 4) - .5)) % 1; i = np.clip(np.searchsorted(k, y, 'right') - 1, 0, len(k) - 2); d = (k[i + 1] - k[i]); t = (y - k[i]) / d
a = r.normal(0, 1, (len(k), 4)); rand = np.minimum(t, 1 - t) * d * B
da = st(.40, .60, rund(5, 16, 7, 4)); h = .035 * a[i, 0] * da + .13 * da * (1 - np.abs(2 * t - 1) ** 3.) - .07 * da * np.exp(-(rand / (.03 + .05 * rund(20, 20, 9, 3))) ** 2)
fein = rund(5, 60, 15, 4, .7); h += .11 * (fein - .5) * st(.3, .6, rund(4, 6, 17, 3))                                                                       # dünne Schrägschichten
w = rund(34, 44, 25, 3, .5); loch = st(.60, .74, w) * st(.50, .62, rund(4, 6, 35, 4)); h -= .10 * loch                  # Waben
h += .24 * (rund(7, 7, 45, 6, .6) - .5) + .03 * (rund(60, 60, 55, 3) - .5)
ton = st(.38, .66, rund(4, 7, 85, 5) + .05 * a[i, 1])[..., None]; c = np.array([.44, .41, .345]) * (1 - ton) + np.array([.50, .425, .29]) * ton * .9 + np.array([.03, .03, .03])
c = c * (1 + .09 * a[i, 2] + .10 * (fein - .5) * 2)[..., None]; hoch = np.clip((h - weich(h, 30)) * 3 + .5, 0, 1)
f = (st(.41, .62, rund(8, 5, 95, 7, .70) + .10 * a[i, 3] * .5 + .12 * (hoch - .5)) * .80)[..., None]; c = c * (1 - f) + np.array([.145, .138, .122]) * f   # schwarzgraue Kruste
f = (st(.62, .74, rund(12, 12, 105, 6, .7)) * .5)[..., None]; c = c * (1 - f) + np.array([.60, .585, .52]) * f          # helle Flechten
bahn = (st(.54, .72, rund(30, 3, 107, 4)) * .45)[..., None]; c = c * (1 - bahn) + np.array([.12, .115, .10]) * bahn       # Wasserstreifen
ao = np.clip((weich(h, 14) - h) * 5 + (weich(h, 4) - h) * 7, 0, 1)[..., None]; c = c * (1 - .72 * ao) * (.86 + .28 * rund(110, 110, 115, 3))[..., None]
c = np.clip(c, .02, .9); s = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); m = B / N
n = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / m, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / m, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
D = os.path.join(sys.argv[1], 'elbsandstein'); os.makedirs(D, exist_ok=True); hh = (h - h.min()) / (h.max() - h.min())
for name, q in (('color', s), ('normal', n * .5 + .5), ('disp', np.repeat(hh[..., None], 3, 2)), ('rough', np.full((N, N, 3), .93))): (np.clip(q, 0, 1) * 255).astype(np.uint8).tofile(D + '/' + name + '.raw')
json.dump({'id': 'elbsandstein', 'titel': 'Verwitterter Elbsandstein', 'quelle': 'eigene Rechnung (scripts/blender/tex_elbsand.py)', 'lizenz': 'CC0 1.0 (eigenes Werk)'}, open(D + '/meta.json', 'w', encoding='utf-8'), ensure_ascii=False)
