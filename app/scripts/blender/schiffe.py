# Schiffe an Flusskais (Paris): zwei bewohnte Lastkähne (Péniche, 38,5 m) und ein Ausflugsschiff (42 m), je in drei Feinheiten. Eigene Modelle, Texturen CC0.
# Werkzeuge (Boot, material, bake, unwrap) kommen aus leben_boote.py, hier stehen nur die Formen und die Aufteilung des Bildes.
# Ergebnis: schiffe.glb (Netze schiff_<name>_<0|1|2>, Bug nach +z, Wasserlinie auf 0, Landseite +x), schiffe_c.webp (2048), schiffe_c_k.webp (1024), schiffe.json
# Aufruf: blender -b --factory-startup -P schiffe.py -- <lib/tex> <Zielordner> [Zelle 1024] [Strahlen 48] [Ordner für Vorschaubilder]
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
SRC = open(os.path.join(HIER, 'leben_boote.py'), encoding='utf-8').read(); exec(SRC[:SRC.index('INFO = {}')]); exec(SRC[SRC.index('# ---------- Backen'):SRC.index('GROUPS = [')])
MATS.update({
    'rumpfschwarz': ('PaintedMetal012', 2.6, (.055, .055, .06), False), 'rumpfblau': ('PaintedMetal012', 2.6, (.05, .1, .19), False), 'rumpfweiss': ('PaintedMetal012', 3, (.86, .87, .86), False), 'weinrot': ('PaintedMetal012', 2.2, (.36, .05, .05), False),
    'haus': ('Plaster001', 1.8, (.78, .76, .69), False), 'hausgruen': ('Plaster001', 1.8, (.2, .3, .25), False), 'dachgrau': ('Concrete034', 1.6, (.3, .32, .33), False), 'dachhell': ('Concrete034', 1.6, (.62, .62, .58), False), 'decksgrau': ('Concrete034', 1.3, (.23, .25, .25), False),
    'holz': ('Wood051', .9, (.8, .62, .46), False), 'deckholz': ('weathered_planks', 1.4, (1.3, 1.15, .98), False), 'laub': (None, 1, (.055, .13, .035), False), 'laub2': (None, 1, (.1, .17, .05), False), 'topf': (None, 1, (.35, .14, .07), False), 'rahmen': (None, 1, (.82, .82, .79), False), 'reifen': (None, 1, (.022, .022, .022), False), 'schirm': ('Fabric062', .5, (.82, .76, .62), False), 'sitzorange': (None, 1, (.62, .12, .035), False), 'lampe': (None, 1, (.5, .5, .47), False),
})
rnd = np.random.default_rng(7)

def rumpf(b, n, Lh, W, H, m, streif, deck, tief=.12):
    """Schlanke Schale: Bordwand in drei Streifen, Scheuerleiste, Deck. n: Spanten"""
    ys = [Lh * math.sin(math.pi * (i / (n - 1) - .5)) * .25 + Lh * .75 * (2 * i / (n - 1) - 1) for i in range(n)]
    for y0, y1 in zip(ys, ys[1:]):
        for s in (-1, 1):
            p = lambda y, z, d=0: Vector((s * max(.03, W(y) + d), y, z)); e = lambda y, k: (-.55, .1, H(y) - .36, H(y))[k]; k0 = lambda y, k: (-.35, -.05, 0, .02)[k]
            for k, mm in enumerate(('unterwasser', m, streif)): b.face([p(y0, e(y0, k), k0(y0, k)), p(y1, e(y1, k), k0(y1, k)), p(y1, e(y1, k + 1), k0(y1, k + 1)), p(y0, e(y0, k + 1), k0(y0, k + 1))], mm, (s, 0, .1))
            if n > 12: b.face([p(y0, H(y0) - .42, .09), p(y1, H(y1) - .42, .09), p(y1, H(y1) - .3, .09), p(y0, H(y0) - .3, .09)], 'reifen', (s, 0, 0)); b.face([p(y0, H(y0) - .3, .09), p(y1, H(y1) - .3, .09), p(y1, H(y1) - .3, 0), p(y0, H(y0) - .3, 0)], 'reifen', (0, 0, 1))
            b.face([p(y0, H(y0), .02), p(y1, H(y1), .02), p(y1, H(y1), -.1), p(y0, H(y0), -.1)], streif, (0, 0, 1)); b.face([p(y0, H(y0), -.1), p(y1, H(y1), -.1), p(y1, H(y1) - tief, -.1), p(y0, H(y0) - tief, -.1)], streif, (-s, 0, 0))
        b.face([Vector((-max(.03, W(y0) - .1), y0, H(y0) - tief)), Vector((max(.03, W(y0) - .1), y0, H(y0) - tief)), Vector((max(.03, W(y1) - .1), y1, H(y1) - tief)), Vector((-max(.03, W(y1) - .1), y1, H(y1) - tief))], deck, (0, 0, 1))
    for y, w in ((ys[0], -1), (ys[-1], 1)): b.face([Vector((-W(y), y, H(y))), Vector((W(y), y, H(y))), Vector((W(y) * .9, y - w * .12, -.55)), Vector((-W(y) * .9, y - w * .12, -.55))], m, (0, w, 0))

def busch(b, x, y, z, r, f):
    """Kübel mit einem Busch aus ein paar flachen Lappen"""
    b.box(x - r * .55, x + r * .55, y - r * .55, y + r * .55, z, z + r * .8, 'topf'); o = Vector((x, y, z + r * 1.45)); m = 'laub' if rnd.random() < .6 else 'laub2'
    R = 9 if f == 0 else 5; rings = [(-.75, .5), (-.45, .82), (0, 1), (.4, .88), (.72, .6), (.92, .25)] if f == 0 else [(-.75, .45), (-.2, .95), (.35, .85), (.85, .35)]; P = [[o + Vector((math.cos(2 * math.pi * (i + .5 * k) / R) * q * r * rnd.uniform(.86, 1.14), math.sin(2 * math.pi * (i + .5 * k) / R) * q * r * rnd.uniform(.86, 1.14), h * r * rnd.uniform(.85, 1.2))) for i in range(R)] for k, (h, q) in enumerate(rings)]
    for A, C in zip(P, P[1:]):
        for i in range(R): b.face([A[i], A[(i + 1) % R], C[(i + 1) % R], C[i]], m, ((A[i] + C[i]) / 2 - o))
    b.face(P[-1], m, (0, 0, 1))

def peniche(name, f, art):
    """Lastkahn von 38,5 mal 5,05 m, ausgebaut zum Wohnen: langes flaches Deckshaus über dem alten Laderaum, hinten das Steuerhaus"""
    b = Boot(name, .014 if f == 0 else 0); Lh = 19.25; m, st, haus, dach = (('rumpfschwarz', 'weinrot', 'haus', 'dachgrau'), ('rumpfblau', 'rumpfweiss', 'hausgruen', 'dachhell'))[art]
    W = lambda y: 2.52 * max(.0, 1 - max(0, (-y / Lh - .8) / .2) ** 2.3 - .75 * max(0, (y / Lh - .84) / .16) ** 2.2) ** .5 + .05; H = lambda y: 1.22 + .85 * max(0, (-y / Lh - .62) / .38) ** 1.7 + .5 * max(0, (y / Lh - .72) / .28) ** 1.6
    rumpf(b, (35, 17, 9)[f], Lh, W, H, m, st, 'decksgrau'); D = 1.1
    # Deckshaus: Wände leicht eingezogen, Fenster mit Rahmen, gewölbtes Dach mit Überstand
    y0, y1, w, h = -11.2, 9.4, 2.02, 1.02
    for s in (-1, 1): b.face([Vector((s * w, y0, D)), Vector((s * w, y1, D)), Vector((s * (w - .08), y1, D + h)), Vector((s * (w - .08), y0, D + h))], haus, (s, 0, 0))
    for y, s in ((y0, -1), (y1, 1)): b.face([Vector((-w, y, D)), Vector((w, y, D)), Vector((w - .08, y, D + h)), Vector((0, y, D + h + .16)), Vector((-w + .08, y, D + h))], haus, (0, s, 0))
    k = 1 if f == 2 else 6; quer = (-1, 0, 1) if f == 2 else (-1, -.5, 0, .5, 1)
    for i in range(k):
        a, c = lerp(y0 - .12, y1 + .12, i / k), lerp(y0 - .12, y1 + .12, (i + 1) / k)
        for u, v in zip(quer, quer[1:]): z = lambda q: D + h + .2 - .16 * abs(q) ** 1.6; b.face([Vector((u * 2.08, a, z(u))), Vector((v * 2.08, a, z(v))), Vector((v * 2.08, c, z(v))), Vector((u * 2.08, c, z(u)))], dach, (0, 0, 1))
        for s in (-1, 1): b.face([Vector((s * 2.08, a, D + h + .04)), Vector((s * 2.08, c, D + h + .04)), Vector((s * 2.06, c, D + h - .06)), Vector((s * 2.06, a, D + h - .06))], dach, (s, 0, 0))
    n = 9
    for i in range(n):
        y = lerp(y0 + 1.2, y1 - 1.2, i / (n - 1))
        for s in (-1, 1):
            if f == 2: b.face([Vector((s * 2.0, y - .5, D + .3)), Vector((s * 2.0, y + .5, D + .3)), Vector((s * 1.98, y + .5, D + .78)), Vector((s * 1.98, y - .5, D + .78))], 'glas', (s, 0, 0)); continue
            x = s * 1.985; b.box(x - .03, x + .03, y - .56, y + .56, D + .25, D + .83, 'rahmen'); b.box(x + s * .02 - .02, x + s * .02 + .02, y - .5, y - .03, D + .31, D + .77, 'glas'); b.box(x + s * .02 - .02, x + s * .02 + .02, y + .03, y + .5, D + .31, D + .77, 'glas')
    R = D + h + .18
    if f < 2:
        for y in (-8.6, -4.4, .6, 5.2): b.box(-.55, .55, y - .7, y + .7, R - .05, R + .14, 'rahmen'); b.box(-.48, .48, y - .63, y + .63, R + .14, R + .17, 'glas')
        # Leben an Deck: Kübel, Tisch unter dem Schirm, Bank
        for x, y, r in ((-1.2, -10.4, .42), (1.25, -10.2, .36), (-1.35, -6.4, .34), (1.3, -2.1, .4), (-1.3, -1.6, .3), (1.35, 3.2, .36), (-1.25, 7.9, .42), (1.2, 8.3, .34))[::1 if f == 0 else 2]: busch(b, x, y, R - .1, r, f)
    # Steuerhaus: unten Holz, darüber Scheiben ringsum, helles Dach mit Überstand
    hy0, hy1, hw = 10.5, 13.3, 1.45; b.box(-hw, hw, hy0, hy1, D, D + 1.15, 'holz'); b.box(-hw + .05, hw - .05, hy0 + .05, hy1 - .05, D + 1.15, D + 1.95, 'glas'); b.box(-hw - .2, hw + .2, hy0 - .3, hy1 + .2, D + 1.95, D + 2.06, 'dachhell')
    if f < 2:
        for x in (-hw + .04, -.48, .48, hw - .04):
            for y in (hy0 + .04, hy1 - .04): b.box(x - .045, x + .045, y - .045, y + .045, D + 1.1, D + 1.97, 'holz')
        for x in (-hw + .04, hw - .04): b.box(x - .045, x + .045, 11.86, 11.95, D + 1.1, D + 1.97, 'holz')
        b.box(-hw - .02, -hw + .02, 12.05, 12.85, D + .08, D + 1.95, 'nuss')
        # Vorschiff: Ankerwinde, Poller, Luke, Mast. Achtern: Poller, Fahnenstock, Beiboot
        z = H(-15.6) - .12; b.box(-.5, .5, -15.9, -15.2, z, z + .3, 'eisen'); b.rod((-.62, -15.55, z + .5), (.62, -15.55, z + .5), .22, .22, 'reifen', 8 if f == 0 else 5); b.box(-.7, .7, -13.9, -12.6, D, D + .32, 'decksgrau')
        b.rod((0, -14.4, D), (0, -14.4, D + 3.4), .05, .035, 'rahmen', 5)
        for s in (-1, 1):
            for y in (-16.4, -12.2, 15.2): q = max(.3, W(y) - .35); zz = H(y) - .14; b.rod((s * q, y - .16, zz), (s * q, y - .16, zz + .42), .085, .1, 'eisen', 6); b.rod((s * q, y + .16, zz), (s * q, y + .16, zz + .42), .085, .1, 'eisen', 6)
        b.rod((0, 18.6, H(18.6) - .1), (0, 19.3, H(18.6) + 1.7), .025, .02, 'holz', 4)
        b.box(-.9, .9, 14.3, 14.9, D, D + .45, 'deckholz'); b.rod((0, 15.9, D + .1), (0, 15.9, D + 2.35), .03, .03, 'holz', 5)
        S = 8; o = Vector((0, 15.9, D + 2.5)); r = [Vector((math.cos(2 * math.pi * i / S) * 1.35, 15.9 + math.sin(2 * math.pi * i / S) * 1.35, D + 2.02)) for i in range(S)]
        for i in range(S): b.face([r[i], r[(i + 1) % S], o], 'schirm', (r[i] - Vector((0, 15.9, D)))); b.face([r[i], r[(i + 1) % S], o - Vector((0, 0, .03))], 'schirm', (0, 0, -1))
        b.box(-.55, .55, 15.4, 16.4, D + .72, D + .77, 'deckholz')
    if f == 0:
        # Reifen als Fender an der Landseite, Taue zu den Pollern, Laufsteg zum Kai
        for y in (-13.5, -7.5, -1.5, 4.5, 10.5): b.rod((W(y) + .06, y, .62), (W(y) + .24, y, .62), .33, .33, 'reifen', 10); b.rod((W(y) + .02, y, H(y) - .05), (W(y) + .14, y, .9), .015, .015, 'holz', 3, False)
        for y in (-16.4, 15.2): b.rod((W(y) - .35, y, H(y) + .1), (W(y) + 2.0, y - 2.4 * (1 if y < 0 else -1), 1.25), .02, .02, 'holz', 3, False)
        b.box(2.2, 3.75, 9.65, 10.35, 1.24, 1.3, 'deckholz')
        for y in (9.68, 10.32): b.rod((2.4, y, 1.3), (2.4, y, 2.2), .018, .018, 'stahl', 4, False); b.rod((3.6, y, 1.3), (3.6, y, 2.2), .018, .018, 'stahl', 4, False); b.rod((2.4, y, 2.2), (3.6, y, 2.2), .018, .018, 'stahl', 4, False)
        # Geländer längs des Gangbords
        for s in (-1, 1):
            Y = [lerp(-13.4, 9.6, i / 11) for i in range(12)]
            for y in Y: b.rod((s * (W(y) - .06), y, H(y)), (s * (W(y) - .06), y, H(y) + .82), .014, .014, 'rahmen', 3, False)
            for z in (.45, .82): b.rod((s * (W(Y[0]) - .06), Y[0], H(Y[0]) + z), (s * (W(Y[-1]) - .06), Y[-1], H(Y[-1]) + z), .012, .012, 'rahmen', 3, False)
    return b.finish()

def ausflug(name, f):
    """Ausflugsschiff: flacher weißer Rumpf, verglaster Saal, darüber das offene Deck mit Sitzreihen und eine Reihe Scheinwerfer an der Bordwand"""
    b = Boot(name, .014 if f == 0 else 0); Lh = 21.
    W = lambda y: 3.95 * max(0, 1 - max(0, (-y / Lh - .72) / .28) ** 2.2 - .5 * max(0, (y / Lh - .9) / .1) ** 2) ** .5 + .06; H = lambda y: .95 + .55 * max(0, (-y / Lh - .7) / .3) ** 1.6
    rumpf(b, (31, 15, 9)[f], Lh, W, H, 'rumpfweiss', 'rumpfblau', 'decksgrau'); D = .83; y0, y1, w, T = -13.2, 14.6, 3.45, 3.15
    n = 14; b.box(-w, w, y0, y1, D, D + .55, 'rumpfweiss')
    for s in (-1, 1): b.face([Vector((s * w, y0, D + .55)), Vector((s * w, y1, D + .55)), Vector((s * (w - .3), y1, T)), Vector((s * (w - .3), y0 + .8, T))], 'glas', (s, 0, 0))
    b.face([Vector((-w, y0, D + .55)), Vector((w, y0, D + .55)), Vector((w - .3, y0 + .8, T)), Vector((-w + .3, y0 + .8, T))], 'glas', (0, -1, .2)); b.face([Vector((-w, y1, D + .55)), Vector((w, y1, D + .55)), Vector((w - .3, y1, T)), Vector((-w + .3, y1, T))], 'glas', (0, 1, 0))
    if f < 2:
        for i in range(n + 1):
            y = lerp(y0, y1, i / n); o = .8 * (1 - i / n) ** 8
            for s in (-1, 1): b.rod((s * (w + .01), y, D + .5), (s * (w - .29), y + o, T), .055, .055, 'rumpfweiss', 4, False)
        for x in (-1.7, 0, 1.7): b.rod((x, y0 - .01, D + .5), (x, y0 + .79, T), .055, .055, 'rumpfweiss', 4, False)
    b.box(-w + .1, w - .1, y0 + .5, y1 + 2.6, T, T + .14, 'rumpfweiss'); O = T + .14
    b.face([Vector((-w + .2, y0 + .6, O + .012)), Vector((w - .2, y0 + .6, O + .012)), Vector((w - .2, y1 + 2.5, O + .012)), Vector((-w + .2, y1 + 2.5, O + .012))], 'decksgrau', (0, 0, 1))
    for s in (-1, 1):
        x = s * (w - .14)
        if f == 2: b.face([Vector((x, y0 + .6, O)), Vector((x, y1 + 2.5, O)), Vector((x, y1 + 2.5, O + .5)), Vector((x, y0 + .6, O + .5))], 'rumpfweiss', (s, 0, 0)); b.face([Vector((x, y0 + .6, O)), Vector((x, y1 + 2.5, O)), Vector((x, y1 + 2.5, O + .5)), Vector((x, y0 + .6, O + .5))], 'rumpfweiss', (-s, 0, 0)); continue
        m = 15 if f == 0 else 8
        for i in range(m + 1): y = lerp(y0 + .6, y1 + 2.5, i / m); b.rod((x, y, O), (x, y, O + 1.), .022, .022, 'rahmen', 4 if f == 0 else 3, False)
        for z in (.35, .68, 1.) if f == 0 else (.5, 1.): b.rod((x, y0 + .6, O + z), (x, y1 + 2.5, O + z), .02, .02, 'rahmen', 4 if f == 0 else 3, False)
        for y in (y1 + 1.2, y1 + 2.4): b.rod((x, y, D), (x, y, T), .06, .06, 'rumpfweiss', 5, False)
    # Sitzreihen, in der Mitte der Gang
    N = 19 if f == 0 else 10
    for i in range(N if f < 2 else 0):
        y = lerp(y0 + 4.4, y1 + 1.4, i / (N - 1))
        for s in (-1, 1): a, c = sorted((s * .45, s * 2.9)); b.box(a, c, y - .2, y + .22, O + .38, O + .45, 'sitzorange'); b.box(a, c, y + .2, y + .26, O + .42, O + .86, 'sitzorange')
    if f == 2:
        b.box(-2.9, 2.9, y0 + 4.2, y1 + 1.6, O + .1, O + .6, 'sitzorange')
    # Steuerstand vorn oben, Mast, Scheinwerfer
    b.box(-1.15, 1.15, y0 + 1.1, y0 + 3.1, O, O + .95, 'rumpfweiss'); b.box(-1.1, 1.1, y0 + 1.15, y0 + 3.05, O + .95, O + 1.75, 'glas'); b.box(-1.3, 1.3, y0 + .9, y0 + 3.3, O + 1.75, O + 1.86, 'rumpfweiss')
    if f < 2:
        for x in (-1.1, 1.1):
            for y in (y0 + 1.15, y0 + 3.05): b.rod((x, y, O + .9), (x, y, O + 1.78), .05, .05, 'rumpfweiss', 4, False)
        b.rod((0, y0 + 2.4, O + 1.8), (0, y0 + 2.4, O + 3.), .04, .025, 'rahmen', 5)
        for s in (-1, 1):
            for i in range(9 if f == 0 else 5): y = lerp(-9, 12, i / (8 if f == 0 else 4)); b.box(s * (w + .18) - .16, s * (w + .18) + .16, y - .3, y + .3, D + .02, D + .36, 'lampe')
        for s in (-1, 1):
            for y in (-16.2, 18.2): q = max(.3, W(y) - .4); b.rod((s * q, y, H(y) - .12), (s * q, y, H(y) + .3), .1, .12, 'eisen', 6)
        b.rod((0, 20.6, H(20) - .1), (0, 21.1, 2.6), .025, .02, 'rahmen', 4); b.box(-1.6, 1.6, 16.2, 17.6, D, D + .5, 'rumpfweiss')
    if f == 0:
        for y in (-10, -3, 4, 11): b.capsule((W(y) + .16, y, .1), (W(y) + .16, y, .85), .13, 'gummi', 8)
        for k in range(10): a, c = k * math.pi / 5, (k + 1) * math.pi / 5; o = Vector((w - .1, 9.3, O + .55)); q = lambda t: o + Vector((.05, math.cos(t) * .3, math.sin(t) * .3)); b.rod(q(a), q(c), .06, .06, 'orange' if k % 3 else 'rumpf', 5, False)
    return b.finish()

FORMEN = [('schiff_peniche1', lambda n, f: peniche(n, f, 0)), ('schiff_peniche2', lambda n, f: peniche(n, f, 1)), ('schiff_ausflug', ausflug)]
VOLL = CELL * 2; atlas = np.full((VOLL, VOLL, 3), .3, np.float32); done = []; INFO = {}
# Bild: drei große Zellen für die feinen Fassungen, im vierten Viertel drei halbe für die mittleren und drei Viertelzellen für die groben
platz = {(0, 0): (0, 0, 2), (1, 0): (1, 0, 2), (2, 0): (0, 1, 2), (0, 1): (2, 2, 4), (1, 1): (3, 2, 4), (2, 1): (2, 3, 4), (0, 2): (6, 6, 8), (1, 2): (7, 6, 8), (2, 2): (6, 7, 8)}
GROSS = CELL
for i, (name, bau) in enumerate(FORMEN):
    for f in (0, 1, 2):
        ob = bau(f'{name}_{f}', f); bpy.context.view_layer.update()
        if not ob.data.uv_layers: ob.data.uv_layers.new(name='UVMap')
        c0, r0, teil = platz[(i, f)]; CELL = VOLL // teil; unwrap([ob]); col = bake([ob], 'DIFFUSE'); ao = bake([ob], 'AO'); atlas[r0 * CELL:(r0 + 1) * CELL, c0 * CELL:(c0 + 1) * CELL] = np.clip(col * (.34 + .66 * np.clip(ao, 0, 1) ** 1.1), 0, 1)
        uv = ob.data.uv_layers.active.data; a = np.empty(len(uv) * 2, np.float32); uv.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 0] = (c0 + a[:, 0]) / teil; a[:, 1] = 1 - (r0 + 1 - a[:, 1]) / teil; uv.foreach_set('uv', a.ravel())
        ob.data.materials.clear(); tris = sum(len(p.vertices) - 2 for p in ob.data.polygons); INFO.setdefault(name, []).append(tris); print('SCHIFF', ob.name, 'Dreiecke', tris, flush=True); ob.hide_render = True; ob.hide_set(True); done.append(ob)
CELL = GROSS; os.makedirs(OUT, exist_ok=True); L.write_webp(atlas, os.path.join(OUT, 'schiffe_c.webp'), 86); L.write_webp(L.resize(atlas, VOLL // 2, VOLL // 2), os.path.join(OUT, 'schiffe_c_k.webp'), 82)
for ob in done: ob.hide_set(False); ob.hide_render = False
bpy.ops.object.select_all(action='DESELECT')
for ob in done: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'schiffe.glb'), export_format='GLB', use_selection=True, export_materials='NONE', export_yup=True, export_apply=True, export_normals=True, export_texcoords=True, export_animations=False)
json.dump(dict(gebaut='scripts/blender/schiffe.py', lizenz='eigene Modelle; Texturen CC0 1.0', texturen=QUELLEN, dreiecke=INFO), open(os.path.join(OUT, 'schiffe.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('FERTIG', INFO)
if len(L.args()) > 4:
    shots = L.args()[4]; os.makedirs(shots, exist_ok=True); img = bpy.data.images.load(os.path.join(OUT, 'schiffe_c.webp')); pm = bpy.data.materials.new('v'); pm.use_nodes = True; t = pm.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; pb = pm.node_tree.nodes['Principled BSDF']; pm.node_tree.links.new(t.outputs['Color'], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = .6
    for ob in done: ob.data.materials.append(pm); ob.location.x = 14 * [n for n, _ in FORMEN].index(ob.name[:-2]); ob.location.y = 60 * int(ob.name[-1])
    world.node_tree.nodes['Background'].inputs[0].default_value = (.75, .82, .95, 1); sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), 0, math.radians(35)); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=600); sea = bpy.context.object; sm = bpy.data.materials.new('w'); sm.use_nodes = True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.03, .08, .07, 1); sm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .15; sea.data.materials.append(sm)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = 1400; sc.render.resolution_y = 700; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
    def look(name, eye, aim, lens): cam.location = eye; cam.data.lens = lens; cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(shots, name + '.png'); bpy.ops.render.render(write_still=True)
    look('schiffe-schraeg', (48, -34, 14), (14, 0, 1), 42); look('schiffe-land', (12, -12, 5), (-1, 4, 1.5), 30); look('schiffe-ausflug', (48, -18, 8), (28, 1, 2), 36); look('schiffe-stufen', (75, 60, 45), (14, 60, 0), 34)
