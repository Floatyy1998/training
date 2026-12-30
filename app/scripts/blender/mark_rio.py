# Rio de Janeiro: Zuckerhut mit Morro da Urca und Seilbahn, Corcovado mit der Christusstatue, Dois Irmãos über Leblon.
# Die Höhendaten der Welt kappen diese Gipfel um 60 bis 160 m und runden sie. Hier stehen die Felsen als eigene Höhenfelder: Gipfel und Höhen aus der Karte, die Hänge als Profile je Himmelsrichtung,
# gemessen an Fotos (S/nyrio/ref, nur zum Vergleich). Farbe: eigene Zeichnung in Draufsicht (S/nyrio/fels.py: Fels mit Wasserstreifen, Wald), CC0.
# Alle Modelle genordet: x Ost, y Nord, z über dem Meer, Meter. Aufruf wie mark_newyork.py, Funktionen: dois, zucker, corcovado, cristo
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import argumente  # noqa: E402
from mark_teile_asien import MalA, arbeite, welt, nach_modell  # noqa: E402

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mark_rio.json'), encoding='utf-8'))
# Gipfel: Mitte (x, y) im Modell, dann Profil je Richtung N, O, S, W: (Abstand, Höhe). Dazwischen läuft es weich herum
BERGE = {
    'dois': [
        ((0., 0.), dict(N=[(0, 539), (25, 522), (50, 475), (75, 428), (130, 350), (250, 200), (420, 110)], O=[(0, 539), (30, 517), (70, 440), (130, 330), (220, 205), (330, 105), (470, 45)],
                        S=[(0, 539), (30, 525), (60, 490), (120, 378), (190, 325), (265, 290), (470, 250), (720, 195), (1010, 70)], W=[(0, 539), (40, 520), (90, 470), (170, 435), (270, 415), (400, 360), (520, 290), (700, 180)])),
        ((117., 172.), dict(N=[(0, 446), (20, 432), (40, 355), (55, 275), (75, 225), (230, 166), (400, 104), (560, 45)], O=[(0, 446), (25, 428), (60, 352), (110, 225), (170, 130), (260, 70), (380, 30)],
                            S=[(0, 446), (40, 439), (95, 420), (160, 370), (260, 235), (400, 90)], W=[(0, 446), (40, 428), (110, 400), (250, 330), (400, 230)])),
    ],
    'zucker': [
        ((311., 56.7), dict(N=[(0, 396), (40, 389), (85, 361), (128, 300), (170, 218), (212, 140), (290, 75), (400, 10)], O=[(0, 396), (40, 392), (92, 377), (152, 325), (218, 245), (285, 150), (340, 62), (390, 0)],
                          S=[(0, 396), (40, 389), (82, 360), (120, 298), (156, 218), (190, 138), (232, 62), (290, 5)], W=[(0, 396), (28, 387), (58, 346), (88, 270), (114, 200), (150, 172), (260, 150), (380, 125), (520, 90)])),
        ((-490., -91.), dict(N=[(0, 222), (70, 214), (130, 180), (175, 105), (230, 50), (300, 8)], O=[(0, 222), (80, 214), (160, 190), (240, 160), (330, 140), (480, 118)], S=[(0, 222), (80, 215), (150, 175), (210, 90), (270, 30), (330, 0)], W=[(0, 222), (90, 214), (170, 180), (240, 110), (300, 50), (380, 8)])),
    ],
    'corcovado': [
        ((0., 0.), dict(N=[(0, 706), (20, 700), (60, 655), (120, 600), (200, 552), (320, 520)], O=[(0, 706), (18, 702), (38, 640), (75, 540), (125, 450), (200, 370), (330, 300)], S=[(0, 706), (15, 702), (36, 635), (80, 510), (135, 405), (220, 335), (340, 285)],
                        W=[(0, 706), (30, 699), (80, 672), (150, 640), (260, 612), (420, 570)])),
    ],
}


def _wuerfel(n, saat):
    return np.random.RandomState(saat).rand(n, n)


def rauschen(x, y, weite, saat):
    """Weiches Rauschen -1 bis 1, Fleckengröße in Metern"""
    T = _wuerfel(64, saat)
    a, b = np.asarray(x) / weite + 1000., np.asarray(y) / weite + 1000.
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    s, t = a - i, b - j
    s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
    g = lambda p, q: T[(i + p) % 64, (j + q) % 64]
    return ((g(0, 0) * (1 - s) + g(1, 0) * s) * (1 - t) + (g(0, 1) * (1 - s) + g(1, 1) * s) * t) * 2 - 1


# Wülste: Breite bei halber Höhe, Rippen und Rinnen in Falllinie (groß, klein), Simse (Meter). Dois Irmãos bleibt, wie er ist
WUCHS = {'zucker': (.04, .10, .05, 4.5), 'corcovado': (.04, .10, .05, 4.)}


def form(name, x, y):
    """Höhe des Felsens über dem Meer"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    voll, gross, klein, sims = WUCHS.get(name, (0., 0., 0., 0.))
    # Rinnen und Rippen: der Grundriss ist nicht rund, die Wand springt vor und zurück
    X = x + rauschen(x, y, 95., 3) * 11 + rauschen(x, y, 38., 5) * 4.5
    Y = y + rauschen(x, y, 95., 4) * 11 + rauschen(x, y, 38., 6) * 4.5
    z = np.full(x.shape, -50.)
    for (px, py), P in BERGE[name]:
        ox, oy = float(rauschen(px, py, 95., 3) * 11 + rauschen(px, py, 38., 5) * 4.5), float(rauschen(px, py, 95., 4) * 11 + rauschen(px, py, 38., 6) * 4.5)
        dx, dy = X - px - ox, Y - py - oy
        r = np.hypot(dx, dy) + 1e-6
        r0 = r
        if name in WUCHS:  # gleicher Wert entlang einer Falllinie: senkrechte Rippen, zum Gipfel hin glatt
            c, s, t = dx / r, dy / r, np.clip((r - 25) / 90., 0, 1)
            r = r / (1 + voll * np.clip(r / 160., 0, 1) ** 2) * (1 + t * (gross * rauschen(c * 170, s * 170, 85., 41) + klein * rauschen(c * 170 + r * .12, s * 170, 24., 42)) + .035 * t * rauschen(x, y, 60., 43))
        w = {'O': np.clip(dx / r0, 0, 1) ** 2, 'W': np.clip(-dx / r0, 0, 1) ** 2, 'N': np.clip(dy / r0, 0, 1) ** 2, 'S': np.clip(-dy / r0, 0, 1) ** 2}
        h = 0.
        for k, l in P.items():
            a, b = np.array([q[0] for q in l], float), np.array([q[1] for q in l], float)
            a, b = np.append(a, a[-1] + 200), np.append(b, b[-1] - 160)
            if name in WUCHS:  # Knicke der Profile rund
                h = h + w[k] * sum(np.interp(np.abs(r + q), a, b) for q in (-18., -9., 0., 9., 18.)) / 5
            else:
                h = h + w[k] * np.interp(r, a, b)
        if sims:  # Simse und Bänder quer zum Hang, unterbrochen
            h = h + sims * np.clip((r0 - 45) / 60., 0, 1) * np.sin(h / 11. + 3.5 * rauschen(x, y, 110., 44)) * np.clip(.35 + rauschen(x, y, 75., 45), 0, 1)
        d = np.abs(z - h)
        z = np.maximum(z, h) + np.clip(18 - d, 0, 18) ** 2 / 72.
    return z


def grund(name, x, y):
    """Gelände der Welt an dieser Stelle"""
    g = D[name]
    n = int(2 * g['r'] / 40) + 1
    Z = np.array(g['z'], float).reshape(n, n)
    a, b = np.clip((np.asarray(x) + g['r']) / 40, 0, n - 1.001), np.clip((g['r'] - np.asarray(y)) / 40, 0, n - 1.001)
    i, j = a.astype(int), b.astype(int)
    s, t = a - i, b - j
    return (Z[j, i] * (1 - s) + Z[j, i + 1] * s) * (1 - t) + (Z[j + 1, i] * (1 - s) + Z[j + 1, i + 1] * s) * t


TIEF = 40.  # das ferne Gelände hat alle 280 m einen Punkt und schneidet Kuppen ab: so weit reicht der Fels darunter weiter


def _berg(N, name, schritt, mat):
    """Netz über dem Gelände. Zellen, die ganz unter dem Gelände der Welt liegen, fallen weg; der Rand taucht tief ein"""
    r = D[name]['r']
    n = int(round(2 * r / schritt))
    k = np.linspace(-r, r, n + 1)
    x, y = np.meshgrid(k, k)
    z, g = form(name, x, y), grund(name, x, y)
    ueber = z > np.maximum(g - TIEF, .5) - 1.
    nah = ueber.copy()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        nah |= np.roll(np.roll(ueber, a, 0), b, 1)
    z = np.where(ueber, z, np.minimum(z, g - TIEF - 25.))
    z = np.maximum(z, np.where(ueber, z, -14.))
    P = lambda i, j: (float(x[j, i]), float(y[j, i]), float(z[j, i]))
    U = lambda i, j: (float(x[j, i] / (2 * r) + .5), float(y[j, i] / (2 * r) + .5))
    for j in range(n):
        for i in range(n):
            if not (nah[j, i] and nah[j, i + 1] and nah[j + 1, i] and nah[j + 1, i + 1]) or not (ueber[j, i] or ueber[j, i + 1] or ueber[j + 1, i] or ueber[j + 1, i + 1]):
                continue
            e = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            q = abs(z[j, i] - z[j + 1, i + 1]) > abs(z[j, i + 1] - z[j + 1, i])  # kürzere Diagonale: glattere Wände
            for t in ((e[1], e[2], e[3]), (e[1], e[3], e[0])) if q else ((e[0], e[1], e[2]), (e[0], e[2], e[3])):
                N.flaeche([P(*c) for c in t], mat, uv=[U(*c) for c in t])


def _fein(M, name, schritt):
    """Feines Netz des Felsens als ein Blender-Objekt: Urbild zum Backen und Vorlage zum Vereinfachen"""
    import bpy
    N = M.netz('fein')
    _berg(N, name, schritt, 'fels')
    P = np.array([c for c in N.v], float)
    Q, wo = np.unique(np.round(P * 100).astype(np.int64), axis=0, return_inverse=True)
    F = np.asarray(wo).ravel()[np.array([f[0] for f in N.f])]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    me = bpy.data.meshes.new('fein_' + name)
    me.from_pydata((Q / 100.).tolist(), [], F.tolist())
    me.update()
    ob = bpy.data.objects.new('fein_' + name, me)
    M.sc.collection.objects.link(ob)
    return ob


def _grob(M, N, ob, name, dreiecke):
    """Vereinfachte Fassung ins Netz N, Farbe weiter aus der Draufsicht"""
    r = D[name]['r']
    k = M.dezimiere(ob, dreiecke, 'grob')
    v = [tuple(q.co) for q in k.data.vertices]
    for f in k.data.polygons:
        e = [v[i] for i in f.vertices]
        N.flaeche(e, 'fels', uv=[(a / (2 * r) + .5, b / (2 * r) + .5) for a, b, _ in e])


def _felsstoff(M, name):
    M.foto('fels', 'rio_' + name, 2. * D[name]['r'], rau=1., schmutz=0., var=.03, streifen=0., kante=0., bild=True, dichte=.02)


def _seil(N, a, b, durch, st):
    """Tragseile zwischen zwei Stationen mit Durchhang, dazu eine Kabine"""
    n = (12, 8, 4)[st]
    L = math.dist(a[:2], b[:2])
    nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
    p = lambda f, q: (a[0] + (b[0] - a[0]) * f + nx * q, a[1] + (b[1] - a[1]) * f + ny * q, a[2] + (b[2] - a[2]) * f - 4 * durch * f * (1 - f))
    for q in (-3.2, 3.2):
        for i in range(n):
            u, v = p(i / n, q), p((i + 1) / n, q)
            for w in ((.11, 0.), (-.11, 0.)):
                F = [(u[0] + nx * w[0], u[1] + ny * w[0], u[2] - .11), (v[0] + nx * w[0], v[1] + ny * w[0], v[2] - .11), (v[0] + nx * w[0], v[1] + ny * w[0], v[2] + .11), (u[0] + nx * w[0], u[1] + ny * w[0], u[2] + .11)]
                N.flaeche(F if w[0] > 0 else F[::-1], 'stahl')
    if st < 2:
        for f, q in ((.42, -3.2), (.58, 3.2)):
            x, y, z = p(f, q)
            w = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            N.quader(x - 2.8, y - 1.5, z - 6.2, x + 2.8, y + 1.5, z - 3.4, 'kabine', ohne='', dreh=w, um=(x, y))
            N.quader(x - .15, y - .15, z - 3.4, x + .15, y + .15, z, 'stahl', ohne='uo', dreh=w, um=(x, y))


def _station(N, x, y, z, b, t, h, w, st):
    N.quader(x - b / 2, y - t / 2, z - 14, x + b / 2, y + t / 2, z + h, 'beton', ohne='u', dreh=w, um=(x, y))
    if st < 2:
        N.quader(x - b / 2 - 1.2, y - t / 2 - 1.2, z + h, x + b / 2 + 1.2, y + t / 2 + 1.2, z + h + .7, 'beton', ohne='', dreh=w, um=(x, y))
        N.quader(x - b / 2 - .06, y - t / 2 - .06, z + h - 3.2, x + b / 2 + .06, y + t / 2 + .06, z + h - .9, 'fenster', ohne='uo', dreh=w, um=(x, y))


def _zucker(M, st, fein=None):
    N = M.netz('zucker%d' % st)
    if fein:
        _grob(M, N, fein, 'zucker', (17000, 7500, 1500)[st])
    else:
        _berg(N, 'zucker', (17., 24., 50.)[st], 'fels')
    g = nach_modell(*D['zucker']['mitte'], 0.)
    auf = lambda x, y: float(form('zucker', x, y))
    o, u2, u1, pv = g(-22.94953, -43.15660), g(-22.95112, -43.16358), g(-22.95168, -43.16503), g(-22.95570, -43.16694)
    zo, z2, z1 = auf(*o), auf(*u2), auf(*u1)
    _station(N, *o, zo, 24, 13, 7, -14, st)
    _station(N, *u2, z2, 22, 14, 6, -14, st)
    _station(N, *u1, z1, 20, 12, 6, 65, st)
    _station(N, *pv, 9., 22, 14, 9, 65, st)
    _seil(N, (*u2, z2 + 4), (*o, zo + 4), 26., st)
    _seil(N, (*pv, 15.), (*u1, z1 + 4), 14., st)
    return N


def _baustoffe(M):
    M.farbton('beton', (.55, .53, .49), rau=.85, schmutz=.3, var=.08, streifen=.2, kante=0., dichte=.1)
    M.farbton('fenster', (.05, .07, .09), rau=.2, schmutz=.1, var=.05, streifen=0., kante=0., dichte=.05)
    M.farbton('stahl', (.05, .05, .05), rau=.6, schmutz=.1, var=.05, streifen=0., kante=0., dichte=.02)
    M.farbton('kabine', (.42, .45, .47), rau=.25, schmutz=.05, var=.04, streifen=0., kante=0., dichte=.2)


def _umriss(name, r):
    g = welt(*D[name]['mitte'], 0.)
    aus = []
    for k in range(16):
        a = k * math.pi / 8
        for d in np.arange(r, 20., -10.):
            x, y = d * math.cos(a), d * math.sin(a)
            if form(name, x, y) > max(grund(name, x, y), 1.) + 12:
                break
        aus.append(g(x, y))
    return aus


def zucker(lib, aus):
    M = MalA('zuckerhut', lib, aus, name='Pão de Açúcar', gross=30., atlas=(2048, 1024, 512))
    M.winkel = 60.
    _felsstoff(M, 'zucker')
    _baustoffe(M)
    fein = None if getattr(M, 'probe', False) else _fein(M, 'zucker', 8.)
    for st in (0, 1, 2):
        M.stufe(st, _zucker(M, st, fein), kaefig=(.5, 2., 8.)[st])
    M.fertig(*D['zucker']['mitte'], 0., wikidata='Q180275', sicht=14000, hoehe=0., grund=_umriss('zucker', 800.))


def dois(lib, aus):
    M = MalA('dois-irmaos', lib, aus, name='Morro Dois Irmãos', gross=30., atlas=(2048, 1024, 512))
    M.winkel = 60.
    _felsstoff(M, 'dois')
    for st in (0, 1, 2):
        N = M.netz('dois%d' % st)
        _berg(N, 'dois', (18., 26., 56.)[st], 'fels')
        M.stufe(st, N, kaefig=(.5, 1., 4.)[st])
    M.fertig(*D['dois']['mitte'], 0., wikidata='Q10333185', sicht=14000, hoehe=0., grund=_umriss('dois', 1000.))


# ================================================================ Christus auf dem Corcovado
SOCKEL = 709.


def christus(h=.1, dick=0.):
    """Die Statue als geschlossene Haut: 30 m hoch, Arme 28 m, blickt nach +x, seine Linke ist +y. Untergewand mit senkrechten Falten, Umhang schräg über der Hüfte, weite hängende Ärmel, Haar bis auf die Schultern.
    dick: so viele Meter rundum dicker, für die Fernstufe: am Strand sind es nur fünf bis sieben Bildpunkte, die Arme gingen sonst im Himmel unter.
    Maße aus Fotos (S/nyrio/ref/cristo_*.jpg, nur zum Vergleich)"""
    from mark_ruine import haut
    X, Y, Z = np.meshgrid(np.arange(-3.4, 3.5, h, dtype=np.float32), np.arange(-14.4, 14.5, h, dtype=np.float32), np.arange(-.6, 30.7, h, dtype=np.float32), indexing='ij')
    q = np.abs(Y)
    glatt = lambda a, b, k: np.minimum(a, b) - np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)     # weiche Vereinigung
    stufe = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
    ei = lambda m, r: (lambda k: (k - 1) * min(r))(np.sqrt(((X - m[0]) / r[0]) ** 2 + ((Y - m[1]) / r[1]) ** 2 + ((Z - m[2]) / r[2]) ** 2))

    def glied(a, b, ra, rb):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        u = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1)
        return np.sqrt((X - a[0] - u * d[0]) ** 2 + (Y - a[1] - u * d[1]) ** 2 + (Z - a[2] - u * d[2]) ** 2) - (ra + (rb - ra) * u)
    # Leib: abgerundete Schnitte
    zs = [-1., 0., 1.5, 6., 10., 14., 18., 21., 23., 24.4, 25.4]
    rx = np.interp(Z, zs, [2.35, 2.3, 2.1, 2.0, 2.05, 2.15, 2.15, 2.05, 1.8, 1.4, .8])
    ry = np.interp(Z, zs, [3.05, 3.0, 2.9, 2.9, 3.0, 3.2, 3.3, 3.35, 3.2, 2.6, 1.6])
    e = ((np.abs(X) / rx) ** 2.5 + (q / ry) ** 2.5) ** (1 / 2.5)
    w = np.arctan2(Y / ry, X / rx)
    leib = (e - 1) * np.minimum(rx, ry) * .9
    falte = np.abs(np.sin(w * 13)) ** .7                                                         # 26 runde Falten mit schmalen Rinnen
    saum = 8.6 - .62 * Y + .25 * np.sin(Y * 2.1)                                                 # Umhang: rechts hoch, zur Linken tief
    unten = leib - (.20 * falte - .06) * stufe(-.2, 1., Z)
    # Umhang mit Zugfalten von der rechten Hüfte zur linken Schulter und nach unten
    lauf = Z * .80 + Y * (.95 + .02 * (Z - 12)) + .05 * Y * Y
    zug = np.sin(lauf * 1.75 + .5 * np.sin(Z * .55)) * .5 + .5
    vorn = stufe(-.6, .5, X)
    mantel = leib - .30 - (.17 * zug ** 1.5) * vorn * (1 - .55 * stufe(17, 21, Z)) - (1 - vorn) * .15 * np.abs(np.sin(w * 7 + Z * .12))
    bahn = leib - .52 - .10 * np.abs(np.sin(Y * 3.4))                                            # Bahn, die vorn von der linken Schulter fällt
    bahn = np.maximum.reduce([bahn, np.abs(Y - 2.25) - .85, 7.2 + .5 * np.abs(Y - 2.25) - Z, -X])
    zipfel = np.maximum.reduce([leib - .55 - .12 * np.sin(X * 5), Y + 2.0, 12.6 + .8 * np.sin(X * 1.7) - Z, Z - 21.])  # Überschlag an der rechten Hüfte
    d = np.minimum(np.maximum(unten, Z - 13), np.maximum.reduce([mantel, saum - Z, Z - 24.9]))
    d = np.minimum(np.minimum(d, bahn), zipfel)
    d = np.maximum(d, np.maximum(-.5 - Z, Z - 25.2))
    # Ärmel: oben fast waagrecht, unten hängend, offen
    hoch, tief = np.interp(q, [1.5, 3., 6., 9., 11.6], [25.0, 24.95, 24.75, 24.5, 24.25]), np.interp(q, [2.5, 3.6, 5., 7.5, 9.4, 11.6], [18.2, 19.6, 20.5, 20.8, 20.75, 21.2])
    c, H = (hoch + tief) / 2, (hoch - tief) / 2
    f = np.clip((hoch - Z) / (hoch - tief), 0, 1)
    tuch = 1.0 - .38 * f
    wurf = np.sin(6.283 * (3.2 * f ** .85 + .10 * q)) * .5 + .5
    ar = (((np.abs(X) / tuch) ** 2.2 + (np.abs(Z - c) / H) ** 2.8) ** (1 / 2.4) - 1) * tuch * .85 - .17 * wurf * stufe(3., 5., q)
    ende = 9.3 + 1.75 * (1 - f) + .12 * np.sin(Z * 4)
    ar = np.maximum(ar, q - ende)
    hohl = np.maximum((((np.abs(X) / np.maximum(tuch - .22, .1)) ** 2 + (np.abs(Z - c) / np.maximum(H - .28, .1)) ** 2.6) ** (1 / 2.3) - 1) * .7, ende - 1.6 - q)
    ar = np.maximum(ar, -hohl)
    d = glatt(d, np.maximum(ar, 1.2 - q), .55)
    # Schultern
    for s in (1, -1):
        d = glatt(d, glied((0, s * .6, 24.0), (0, s * 3.4, 24.0), 1.25, .95), .5)
    # Arme und Hände: Handflächen nach vorn, Daumen oben
    for s in (1, -1):
        d = glatt(d, glied((0, s * 8.6, 23.45), (.05, s * 11.7, 23.6), .52, .36), .05)
        hand = ei((.12, s * 12.25, 23.62), (.24, .72, .48))
        for k, (dz, l) in enumerate(((.30, 1.0), (.10, 1.16), (-.10, 1.08), (-.30, .84))):
            hand = glatt(hand, glied((.14, s * 12.6, 23.62 + dz * .9), (.26, s * (12.75 + l), 23.66 + dz * 1.15), .125, .085), .06)
        hand = glatt(hand, glied((.2, s * 12.0, 23.9), (.42, s * 12.65, 24.38), .14, .09), .08)
        d = glatt(d, hand, .15)
    # Kopf, leicht geneigt: Gesicht, Haar, Bart
    neig = .10 * (Z - 25.5)
    X0 = X
    X = X - neig
    kopf = glatt(ei((.42, 0, 27.75), (1.0, .92, 1.62)), glied((0, 0, 24.5), (.2, 0, 26.6), .95, .85), .3)
    straehne = .055 * np.sin(np.arctan2(Y, X + .3) * 22 + .8 * np.sin(Z * 1.6))
    haar = ei((-.12, 0, 28.05), (1.26, 1.24, 1.86))
    for s in (1, -1):
        haar = glatt(haar, glied((-.05, s * .98, 28.0), (-.02, s * 1.32, 25.1), .52, .62), .35)
    haar = glatt(haar, glied((-.65, 0, 28.0), (-.95, 0, 24.3), .95, 1.05), .4) + straehne
    haar = np.maximum(haar, -np.maximum.reduce([(np.sqrt((Y / .80) ** 2 + ((Z - 27.55) / 1.45) ** 2) - 1) * .8, .35 - X]))        # Gesicht bleibt frei
    kopf = glatt(kopf, haar, .06)
    kopf = glatt(kopf, ei((1.02, 0, 26.35), (.52, .60, .82)) + .04 * np.sin(Y * 16), .16)                                  # Bart
    kopf = glatt(kopf, glied((1.36, 0, 28.2), (1.55, 0, 27.55), .12, .15), .14)                                          # Nase
    kopf = glatt(kopf, glied((1.24, -.55, 28.32), (1.24, .55, 28.32), .14, .14), .12)                                     # Brauen
    for s in (1, -1):
        kopf = np.maximum(kopf, -ei((1.46, s * .38, 27.98), (.22, .25, .17)))                                             # Augen im Schatten
        kopf = glatt(kopf, ei((1.08, s * .48, 27.45), (.26, .26, .32)), .25)
    kopf = np.maximum(kopf, -ei((1.55, 0, 26.86), (.16, .36, .06)))
    X = X0
    d = glatt(d, kopf, .12)
    return haut((dick - d).astype(np.float32), np.array([-3.4, -14.4, -.6]), h)


def _figur(M, N, st, fein):
    if fein is None:
        return
    N.aus(M.dezimiere(fein, (26000, 5200, 1000)[st], 'c%d' % st, wichtig=((lambda p: p[:, 2] > SOCKEL + 8 + 25.2), (.24, .16, .12)[st])), 'stein')


def cristo(lib, aus):
    M = MalA('cristo-redentor', lib, aus, name='Cristo Redentor', gross=3., atlas=(1024, 512, 256))
    M.winkel = 50.
    M.farbton('stein', (.74, .73, .69), rau=.8, schmutz=.35, var=.05, streifen=.25, kante=0., dichte=1.)  # Speckstein aus kleinen Plättchen: von weitem eine ruhige helle Fläche
    M.foto('sockel', 'Granite002B', 4., hell=.05, einfarbig=True, schmutz=.2, var=.08, streifen=.1, kante=0., dichte=.4)
    M.foto('beton', 'Concrete034', 4., hell=.36, einfarbig=True, schmutz=.35, var=.08, streifen=.25, kante=0., dichte=.3)
    def sockel(N, st):
        s = SOCKEL
        N.quader(-4., -4., s - .5, 4., 4., s + 1.2, 'sockel', ohne='u')
        N.quader(-3.3, -3.3, s + 1.2, 3.3, 3.3, s + 7.2, 'sockel', ohne='u')
        N.quader(-3.6, -3.6, s + 7.2, 3.6, 3.6, s + 8., 'sockel', ohne='')
        N.dreh([(15., s - 34.), (14., s - .45), (14., s + .7), (13.6, s + .7), (13.6, s - .4), (0., s - .4)], 'beton', n=(32, 20, 10)[st], zu=False)  # Aussichtsplattform
        return N
    fein = quelle = None
    if not getattr(M, 'probe', False):
        from mark_figur import figur
        P, Q = christus(.09)
        fein = M.material(figur(np.array(P, float) + [0, 0, SOCKEL + 8.], Q, 'christus'), 'stein')
        P, Q = christus(.18, .45)
        fern = M.material(figur(np.array(P, float) + [0, 0, SOCKEL + 8.], Q, 'fern'), 'stein')
        quelle = [fein, M.objekt(sockel(M.netz('fuss'), 0), 'fuss')]
    for st in (0, 1, 2):
        N = sockel(M.netz('cristo%d' % st), st)
        _figur(M, N, st, fern if fein and st == 2 else fein)
        M.stufe(st, N, quelle=quelle, kaefig=(.12, .3, .8)[st])
    g = welt(*D['corcovado']['mitte'], 0.)
    M.fertig(*D['corcovado']['mitte'], 0., wikidata='Q79961', sicht=9000, hoehe=0., front=90, grund=[g(17 * math.cos(k * math.pi / 6), 17 * math.sin(k * math.pi / 6)) for k in range(12)])


def corcovado(lib, aus):
    M = MalA('corcovado', lib, aus, name='Corcovado', gross=30., atlas=(2048, 1024, 512))
    M.winkel = 60.
    _felsstoff(M, 'corcovado')
    fein = None if getattr(M, 'probe', False) else _fein(M, 'corcovado', 6.)
    for st in (0, 1, 2):
        N = M.netz('corcovado%d' % st)
        if fein:
            _grob(M, N, fein, 'corcovado', (15000, 7000, 1500)[st])
        else:
            _berg(N, 'corcovado', (13., 18., 38.)[st], 'fels')
        M.stufe(st, N, kaefig=(.5, 2., 8.)[st])
    M.fertig(*D['corcovado']['mitte'], 0., wikidata='Q506938', sicht=14000, hoehe=0., grund=_umriss('corcovado', 480.))


FUNKTIONEN = dict(dois=dois, zucker=zucker, corcovado=corcovado, cristo=cristo)
if __name__ == '__main__':
    arbeite(FUNKTIONEN, argumente())
