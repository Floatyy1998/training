# Kacheln für Angkor Thom (eigenes Werk, CC0): Seite eines Khmer-Gesichterturms und verwitterte Quadermauer. Aufruf: python -I tex_angkor.py <Ordner>, danach color/normal/disp/rough.raw (1024, RGB) in JPG wandeln.
# form(x, y) ist auch die Bauform der Gesichter in mark_angkor.py
import numpy as np, sys, json
N = 1024
def netz(n, m, saat):  # glattes Rauschen n x m Zellen, periodisch in x
    r = np.random.default_rng(saat).random((m + 1, n)); y = np.linspace(0, m, N, endpoint=False); x = np.linspace(0, n, N, endpoint=False)
    yi, xi = y.astype(int), x.astype(int); fy, fx = y - yi, x - xi; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b, c, d = r[yi][:, xi], r[yi][:, (xi + 1) % n], r[yi + 1][:, xi], r[yi + 1][:, (xi + 1) % n]
    return (a * (1 - fx) + b * fx) * (1 - fy[:, None]) + (c * (1 - fx) + d * fx) * fy[:, None]
def fbm(n, m, saat, o=5, p=.55):
    s = t = 0; a = 1
    for i in range(o): s = s + a * netz(n * 2 ** i, m * 2 ** i, saat + i); t += a; a *= p
    return s / t
def weich(a, r):  # schneller Kasten, dreimal
    for _ in range(3):
        for ax in (0, 1):
            q = np.pad(a, [(r + 1, r)] * 1 + [(0, 0)] if ax == 0 else [(0, 0), (r + 1, r)], mode='edge'); c = np.cumsum(q, ax)
            a = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1) if ax == 0 else (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
    return a
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
W, H = 2.75, 8.4
def quader(X, Y, lage, saat, breit=(.55, 1.15)):
    X0, Y0, Ym = X, Y, Y.max(); X = np.clip(X + .10 * (fbm(9, 9, saat + 200) - .5), X0.min(), X0.max()); Y = np.clip(Y + .13 * (fbm(7, 9, saat + 210) - .5), 0, Ym)
      # Lagen, Fugen, je Block Versatz und Ton; X in Metern
    n = int(round(Y.max() / lage)); lg = np.clip((Y / Y.max() * n).astype(int), 0, n - 1); f = Y / Y.max() * n - lg
    r = np.random.default_rng(saat); L = X.max() - X.min(); ver, ton, fuge = np.zeros_like(X), np.zeros_like(X), np.ones_like(X)
    for i in range(n):
        k = [0.]
        while k[-1] < L: k.append(k[-1] + r.uniform(*breit))
        k = np.array(k) * L / k[-1]; z = lg == i; x = X[z] - X.min(); j = np.clip(np.searchsorted(k, x, 'right') - 1, 0, len(k) - 2)
        ver[z] = r.normal(0, 1, len(k))[j]; ton[z] = r.normal(0, 1, len(k))[j]
        ab = np.minimum(np.minimum(x - k[j], k[j + 1] - x), np.minimum(f[z], 1 - f[z]) * lage); fuge[z] = ab
    return ver, ton, fuge
def form(x, y):  # Gesicht und Krone: Höhe in Metern über der Turmseite
    ax = np.abs(x); G = lambda d, s: np.exp(-(d / s) ** 2)
    q = np.clip(1 - np.abs(x / 1.62) ** 2.6 - np.abs((y - 1.85) / 1.75) ** 2.6, 0, 1); d = .62 * q ** .45 * (y < 3.0)
    ge = st(0, .25, q)
    nb = .13 + .22 * st(2.35, 1.42, y); d += ge * (st(1.30, 1.44, y) * st(2.75, 2.2, y) * (.13 + .24 * st(2.45, 1.45, y))) * np.exp(-(ax / nb) ** 3)            # Nase
    d += ge * .15 * G(ax - .25, .13) * G(y - 1.50, .12) - ge * .10 * G(ax - .13, .06) * G(y - 1.40, .05)                                                       # Nasenflügel, Löcher
    ex = (ax - .66) / .44; d -= ge * .13 * np.exp(-np.abs(ex) ** 3 - ((y - 2.10) / .24) ** 2)                                                                   # Augenhöhle
    d += ge * .15 * np.sqrt(np.clip(1 - ex ** 2 - ((y - 2.10) / .17) ** 2, 0, 1)); lid = 2.045 - .035 * (1 - ex ** 2)                                           # gesenktes Lid
    d -= ge * .075 * G(y - lid, .022) * (np.abs(ex) < 1.05); d -= ge * .05 * G(y - (2.235 + .04 * (1 - ex ** 2)), .02) * (np.abs(ex) < 1)
    br = 2.50 - .16 * np.abs((ax - .52) / .62) ** 2.2; d += ge * .085 * G(y - br, .05) * (ax < 1.25) * (ax > .05)                                                # Brauenbogen
    mu = np.clip(1 - (ax / .86) ** 2, 0, 1); ml = 1.03 + .10 * (ax / .86) ** 2                                                                                  # Mund: lächelnd, breit
    d += ge * .19 * mu ** .6 * (G(y - ml - .085, .085) + 1.05 * G(y - ml + .10, .10)); d -= ge * .13 * G(y - ml, .022) * (ax < .90); d -= ge * .09 * G(ax - .92, .08) * G(y - 1.14, .09)
    d += ge * .10 * G(x, .34) * G(y - .55, .20) + ge * .07 * G(ax - .95, .32) * G(y - 1.45, .35); d -= ge * .05 * G(x, .5) * G(y - .80, .06)
    oh = np.exp(-((ax - 1.80) / .17) ** 4) * st(.55, .75, y) * st(2.75, 2.6, y); d += .30 * oh - .16 * G(ax - 1.80, .07) * st(1.4, 1.55, y) * st(2.6, 2.4, y) - .1 * G(ax - 1.8, .05) * st(.75, .85, y) * st(1.35, 1.25, y)
    b = st(2.93, 2.99, y) * st(3.62, 3.56, y) * (ax < 2.1); d = np.maximum(d, b * .52) ; d += b * (.05 * G(y - 3.03, .05) + .05 * G(y - 3.52, .05) + .05 * (np.cos(2 * np.pi * x / .36) > 0) * G(y - 3.27, .13))
    d += .12 * G(ax, .30) * st(3.5, 3.6, y) * st(4.25, 3.9, y)                                                                                                    # Diademspitze
    for a, c, p, h in ((3.62, 4.85, .62, .16), (4.85, 5.95, .56, .16), (5.95, 6.95, .5, .15), (6.95, 7.7, .44, .12)):                                            # Lotuskränze
        z = (y - a) / (c - a); s = np.abs(2 * ((x / p + (.5 if a > 4 and a < 5.5 else 0)) % 1) - 1); bl = (z > .16) & (z < .92)
        d += bl * h * st(0, .18, .95 - z - .75 * s ** 2.2) * (1 - .3 * s) + .13 * (z >= 0) * (z < .13) + .15 * (z > .93) * (z < 1)
    d += .10 * (y < .16) + .12 * (y > .24) * (y < .36)
    return d
u = (np.arange(N) + .5) / N * 2 - 1; v = 1 - (np.arange(N) + .5) / N
def schreib(name, h, ton, fuge, X, Y, flecken, mx, my, titel):
    ao = np.clip((weich(h, 26) - h) * 2.6 + (weich(h, 7) - h) * 4., 0, 1.); hoch = np.clip((h - weich(h, 40)) * 2.4 + .5, 0, 1)
    grund = np.array([.335, .285, .215]); braun = np.array([.25, .195, .140]); hell = np.array([.56, .54, .47]); dunkel = np.array([.055, .048, .040]); gruen = np.array([.22, .22, .145])
    a = np.clip(.5 + .28 * ton + 1.2 * (fbm(4, 4, 31) - .5), 0, 1)[..., None]; c = grund * a + braun * (1 - a); c = c * (1 + .16 * ton[..., None] * .5)
    g = st(.56, .68, fbm(5, 6, 41))[..., None] * .5; c = c * (1 - g) + gruen * g
    f = st(.50, .70, fbm(9, 11, 51, 7, .72) * .8 + flecken * .2 + (hoch - .5) * .22)[..., None] * .78; c = c * (1 - f) + hell * f * (.85 + .3 * fbm(40, 40, 61))[..., None]   # Flechten
    bahn = st(.52, .72, fbm(26, 3, 71, 4) + .25 * (1 - hoch) - .10)[..., None] * .62; c = c * (1 - bahn) + dunkel * 1.4 * bahn; dk = st(.50, .66, fbm(6, 7, 77, 6, .65))[..., None] * .5; c = c * (1 - dk) + np.array([.12, .098, .072]) * dk
    r = np.clip(ao * 1.6, 0, .9)[..., None]; c = c * (1 - r) + dunkel * r
    fg = np.exp(-(fuge / (.010 + .035 * fbm(14, 14, 95))) ** 2)[..., None] * .8; c = c * (1 - fg) + dunkel * fg; c *= (.86 + .28 * fbm(90, 90, 81, 3))[..., None]
    gl = weich(h, 3); ny = np.gradient(gl, axis=0) / my; c *= np.clip(1 + .55 * np.clip(ny * -1, -1.2, .8), .32, 1.4)[..., None]
    c = np.clip(c, .02, .9); s = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    gx = np.gradient(h, axis=1) / mx; gy = -np.gradient(h, axis=0) / my; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    import os; D = os.path.join(aus, name); os.makedirs(D, exist_ok=True)
    (s * 255).astype(np.uint8).tofile(D + '/color.raw'); ((n * .5 + .5) * 255).astype(np.uint8).tofile(D + '/normal.raw')
    hh = (h - h.min()) / (h.max() - h.min()); (np.repeat(hh[..., None], 3, 2) * 255).astype(np.uint8).tofile(D + '/disp.raw'); np.full((N, N, 3), 225, np.uint8).tofile(D + '/rough.raw')
    json.dump({'id': name, 'titel': titel, 'quelle': 'eigene Rechnung (scripts/blender/tex_angkor.py)', 'lizenz': 'CC0 1.0 (eigenes Werk)'}, open(D + '/meta.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(name, 'mittel', c.mean((0, 1)).round(3))
if __name__ == '__main__':
    aus = sys.argv[1]
    X, Y = np.meshgrid(u * W, v * H); ver, ton, fuge = quader(X, Y, .40, 3)
    grus = fbm(24, 36, 11, 5) - .5; h = form(X, Y) + ver * .022 * st(3.0, 3.8, Y) + ver * .009 + grus * .07 - .05 * np.exp(-(fuge / .018) ** 2) - .12 * st(.60, .70, fbm(10, 14, 91, 6, .65)) * (.35 + .65 * st(2.9, 3.6, Y))
    schreib('angkor_gesicht', h, ton, fuge, X, Y, netz(7, 9, 5), 2 * W / N, H / N, 'Seite eines Khmer-Gesichterturms')
    X, Y = np.meshgrid((u + 1) * 2.4, v * 4.8); ver, ton, fuge = quader(X, Y, .40, 13, (.6, 1.3))
    h = ver * .028 + (fbm(24, 24, 111, 5) - .5) * .07 - .055 * np.exp(-(fuge / .02) ** 2) - .10 * st(.58, .7, fbm(9, 9, 121, 6, .65))
    schreib('angkor_mauer', h, ton, fuge, X, Y, netz(6, 6, 15), 4.8 / N, 4.8 / N, 'Verwitterter Khmer-Sandstein in Lagen')
