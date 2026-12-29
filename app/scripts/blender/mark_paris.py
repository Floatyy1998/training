# Wahrzeichen Paris. eiffelturm: vier Pfeiler aus echten Fachwerkträgern, Bögen mit Zierkranz, Galerien, Namensfries, Spitze mit Antenne.
# Eigene Achsen: -y = Nordwest (Seine, Trocadéro), +y = Südost (Champ de Mars, Kompass 134,3), z oben, Meter. Maße aus der Karte (Ebenen 57, 115, 276 m), dem Originalplan von 1900 und Fotos
# Aufruf: blender -b --factory-startup -P mark_paris.py -- <Texturensammlung> <Ausgabeordner> [eiffelturm]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import Mal, R, argumente  # noqa: E402

LAT, LON, NORD = 48.858262, 2.294494, 134.3
UNTEN = -1.6
AUSSEN = ((0, 62.3), (57.6, 31.6), (63, 28.6), (77.5, 24.5), (96, 20.4), (108, 18.), (116, 15.9), (119, 15.1), (143, 11.4), (170, 9.2), (196, 7.7), (225, 6.6), (250, 5.9), (270, 5.4))
INNEN = ((0, 37.3), (57.6, 15.6), (63, 13.9), (98, 7.4), (108, 6.4), (116, 5.7), (168, .5))
o = lambda z: float(np.interp(z, *zip(*AUSSEN)))
i = lambda z: float(np.interp(z, *zip(*INNEN)))
BZ, B1, B2 = 2.3, 36.6, 39.9  # Bogen: Höhe der Mitte, innerer und äußerer Halbmesser


def stab(N, a, b, n, w, d, mat, st=0, voll=False):
    """Träger von a nach b, w breit in der Fachwerkebene mit der Normalen n, d tief. Durchbrochene Stäbe liegen in Stufe 1 flach (von beiden Seiten sichtbar)"""
    a, b, n = (np.array(q, float) for q in (a, b, n))
    L = float(np.linalg.norm(b - a))
    e = (b - a) / L
    q = np.cross(e, n)
    q /= np.linalg.norm(q)
    n = np.cross(q, e)
    P = lambda p, s, t: tuple(p + q * s * w / 2 + n * t * d / 2)
    if st and not voll:
        N.flaeche([P(a, -1, 0), P(a, 1, 0), P(b, 1, 0), P(b, -1, 0)], mat, uv=[(0, 0), (0, 1), (L / w, 1), (L / w, 0)])
        return
    for pkt, br in ((((-1, 1), (1, 1)), w), (((1, -1), (-1, -1)), w), (((1, 1), (1, -1)), d), (((-1, -1), (-1, 1)), d)):
        (s0, t0), (s1, t1) = pkt
        N.flaeche([P(a, s0, t0), P(a, s1, t1), P(b, s1, t1), P(b, s0, t0)], mat, uv=None if voll else [(0, 0), (0, 1), (L / br, 1), (L / br, 0)])


def gurt(N, f, zs, w, st):
    """Eckstiel als Kastenträger durch die Punkte f(z)"""
    for z0, z1 in zip(zs, zs[1:]):
        a, b = f(z0), f(z1)
        stab(N, a, b, (0, -1, 0) if abs(b[1] - a[1]) < 40 else (1, 0, 0), w, w, 'eisen', st, True)


def feld(N, P, n, z0, z1, w, st, fein=True, quer=True):
    """Ein Fachwerkfeld: Kreuz, Querträger oben, in Stufe 0 dazu dünne Stäbe durch die Mitte. P(t, z): Punkt auf der Wand, t 0 bis 1"""
    stab(N, P(0, z0), P(1, z1), n, w, w * .7, 'kreuz', st)
    stab(N, P(1, z0), P(0, z1), n, w, w * .7, 'kreuz', st)
    if quer:
        stab(N, P(0, z1), P(1, z1), n, w, w * .8, 'kreuz', st)
    if fein and st == 0:
        zm = (z0 + z1) / 2
        stab(N, P(0, zm), P(1, zm), n, w * .5, w * .5, 'kreuz', 1)
        stab(N, P(.5, z0), P(.5, z1), n, w * .5, w * .5, 'kreuz', 1)


def tafel(N, a, b, c, d, mat, m, v0=0.):
    """Durchbrochene Fläche a b c d (gegen den Uhrzeigersinn, a-b unten): uv in Zellen der Größe m, waagrecht von der Mitte aus"""
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d))
    e = (b - a) / np.linalg.norm(b - a)
    mi = (a + b) / 2
    h = np.linalg.norm((d + c) / 2 - mi)
    uv = lambda p, v: (float((p - mi) @ e) / m, v0 + v)
    N.flaeche([tuple(q) for q in (a, b, c, d)], mat, uv=[uv(a, 0), uv(b, 0), uv(c, h / m), uv(d, h / m)])


def balken(N, h, z0, z1, vor, mat='eisen', innen=None, ohne=''):
    """Waagrechter Riegel an der Vorderseite y = -h über die ganze Breite; auf Gehrung, damit vier Seiten einen Ring ergeben"""
    a, q = h + vor, innen if innen is not None else h
    N.flaeche([(-a, -a, z0), (a, -a, z0), (a, -a, z1), (-a, -a, z1)], mat)
    if 'o' not in ohne:
        N.flaeche([(-a, -a, z1), (a, -a, z1), (q, -q, z1), (-q, -q, z1)], mat)
    if 'u' not in ohne:
        N.flaeche([(-a, -a, z0), (-q, -q, z0), (q, -q, z0), (a, -a, z0)], mat)
    if q > 0:
        N.flaeche([(q, -q, z0), (-q, -q, z0), (-q, -q, z1), (q, -q, z1)], mat)


def pfeiler(N, st):
    """Der Pfeiler vorn rechts (x > 0, y < 0) bis zur zweiten Ebene, mit gemauertem Fuß"""
    ecken = ((o, o), (i, o), (o, i), (i, i))
    unten, mitte = (3.8, 17.2, 30.2, 42.2), (57.6, 67.5, 78.5, 88.8, 98.4)
    for fx, fy in ecken:
        gurt(N, lambda z: (fx(z), -fy(z), z), (3.3, 57.6) if st == 2 else (3.3, 30.2, 57.6), 1.15 if st < 2 else 1.5, st)
        gurt(N, lambda z: (fx(z), -fy(z), z), (57.6, 77.5, 116) if st == 2 else (57.6, 63, 77.5, 96, 108, 116), .95 if st < 2 else 1.3, st)
    seiten = ((lambda t, z: (i(z) + (o(z) - i(z)) * t, -o(z), z), (0, -1, .53)), (lambda t, z: (o(z), -o(z) + (o(z) - i(z)) * t, z), (1, 0, .53)),
              (lambda t, z: (o(z) - (o(z) - i(z)) * t, -i(z), z), (0, 1, -.38)), (lambda t, z: (i(z), -i(z) - (o(z) - i(z)) * t, z), (-1, 0, -.38)))
    for P, n in seiten:
        for zs, w in ((unten + (52.2,), 1.25), (mitte + (108.,), 1.0)):
            for z0, z1 in zip(zs, zs[1:]):
                if st < 2:
                    feld(N, P, n, z0, z1, w, st, fein=z1 < 100)
                else:  # fern: ein Feld als eine Fläche, das Kreuz rechnet die Seite
                    N.flaeche([P(0, z0), P(1, z0), P(1, z1), P(0, z1)], 'feld', uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Schrägaufzug und Treppen im Pfeiler
    m = lambda z: (o(z) + i(z)) / 2
    for z0, z1, h in ((2., 57.4, 2.), (57.6, 110., 1.5)):
        if st == 2:
            continue
        p = [[(m(z) + dx * h, -m(z) + dy * h, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (z0, z1)]
        for k in range(4):
            j = (k + 1) % 4
            tafel(N, p[0][k], p[0][j], p[1][j], p[1][k], 'raute', 2 * h)
        if st == 0:  # Zwischenstege, wo Treppe und Aufzug halten
            for z in (12., 23.5, 36.) if z0 < 50 else (68., 79., 89.):
                a, b = m(z) - h * 1.9, m(z) + h * 1.9
                N.quader(a, -b, z, b, -a, z + .25, 'unter')
                for q in (((a, -b), (b, -b)), ((b, -b), (b, -a)), ((b, -a), (a, -a)), ((a, -a), (a, -b))):
                    tafel(N, (*q[0], z + .25), (*q[1], z + .25), (*q[1], z + 1.45), (*q[0], z + 1.45), 'gelaender', 1.2)
    # Sockel aus hellem Kalkstein: vier abgeschrägte Blöcke, dazwischen die Eingänge
    I, A = (35., 42.3), (56., 63.2)
    for x0, x1 in (I, A):
        for y0, y1 in (I, A):
            prof = ((0., UNTEN), (0., .9), (-.35, 1.05), (.05, 1.35), (.05, 1.75), (-.55, 2.1), (-1.5, 3.6), (-1.5, 4.1)) if st == 0 else ((0., UNTEN), (0., 1.7), (-1.5, 3.7), (-1.5, 4.1)) if st == 1 else ((0., UNTEN), (-1.2, 4.1))
            for (d0, z0), (d1, z1) in zip(prof, prof[1:]):
                r = [[(x0 - d, -y1 - d), (x1 + d, -y1 - d), (x1 + d, -y0 + d), (x0 - d, -y0 + d)] for d in (d0, d1)]
                for k in range(4):
                    j = (k + 1) % 4
                    N.schraeg([(*r[0][k], z0), (*r[0][j], z0), (*r[1][j], z1), (*r[1][k], z1)], 'stein')
            d = prof[-1][0]
            N.flaeche([(x0 - d, -y1 - d, 4.1), (x1 + d, -y1 - d, 4.1), (x1 + d, -y0 + d, 4.1), (x0 - d, -y0 + d, 4.1)], 'stein')
    if st == 2:
        N.quader(37., -61.5, UNTEN, 61.5, -37., 3.2, 'scheibe', ohne='u')
        return
    for x0, x1, y0, y1 in ((42., 56.3, -61.9, -57.), (42., 56.3, -41., -36.2), (36.2, 41., -56.3, -42.), (57., 61.9, -56.3, -42.)):
        N.quader(x0, y0, UNTEN, x1, y1, .45, 'stein', ohne='u')
        N.quader(x0, y0, .45, x1, y1, 2.9, 'scheibe', ohne='uo')
        N.quader(x0 - .3, y0 - .3, 2.9, x1 + .3, y1 + .3, 3.35, 'eisen')
        if st == 0:
            lang = x1 - x0 > y1 - y0
            for k in range(8):
                t = (k + .5) / 8
                for s in (0, 1):
                    x, y = (x0 + (x1 - x0) * t, (y0, y1)[s]) if lang else ((x0, x1)[s], y0 + (y1 - y0) * t)
                    N.quader(x - .09, y - .09, .45, x + .09, y + .09, 2.9, 'eisen', ohne='uo')


def bogen(N, st):
    """Zierbogen der Vorderseite: liegt in der geneigten Wand, Kranz vorn und hinten, durchbrochene Untersicht, darüber die Bogenreihe"""
    n = (26, 14, 8)[st]
    w = [R(36 + 108 * k / n) for k in range(n + 1)]
    f = lambda a, r, t: (math.cos(a) * r, -o(BZ + math.sin(a) * r) - .3 + t, BZ + math.sin(a) * r)
    br = B2 - B1
    for a, b in zip(w, w[1:]):
        u0, u1 = (a - w[n // 2]) * 38.2 / br, (b - w[n // 2]) * 38.2 / br
        for t in (0., 3.4) if st < 2 else (0.,):
            q = [f(b, B1, t), f(a, B1, t), f(a, B2, t), f(b, B2, t)]
            N.flaeche(q, 'kranz', uv=[(-u1, 0), (-u0, 0), (-u0, 1), (-u1, 1)])
        if st < 2:
            N.flaeche([f(a, B1, 0), f(b, B1, 0), f(b, B1, 3.4), f(a, B1, 3.4)], 'raute', uv=[(u0 * br / 3.4, 0), (u1 * br / 3.4, 0), (u1 * br / 3.4, 1), (u0 * br / 3.4, 1)])
            for r in (B1, B2) if st == 0 else (B1,):  # Gurte des Bogens
                p = [[f(c, r + dr, dt) for dr, dt in ((-.28, -.22), (.28, -.22), (.28, .5), (-.28, .5))] for c in (a, b)]
                for k in range(4):
                    j = (k + 1) % 4
                    N.flaeche([p[1][k], p[0][k], p[0][j], p[1][j]], 'eisen')
    # Bogenreihe zwischen Kranz und Träger
    m, ob = (9, 5, 3)[st], 42.4
    xs = [21.5 * (k / m) for k in range(m + 1)]
    zr = lambda x: min(ob, BZ + math.sqrt(B2 ** 2 - x * x))
    for s in (-1, 1):
        for x0, x1 in zip(xs, xs[1:]):
            q = [(s * x, -o(z) - .05, z) for x, z in ((x0, zr(x0)), (x1, zr(x1)), (x1, ob), (x0, ob))]
            uv = [(x / 2.9, (ob - z) / 2.9) for x, _, z in q]
            N.flaeche(q if s > 0 else q[::-1], 'arkade', uv=uv if s > 0 else uv[::-1])


def ebene1(N, st, k):
    """Träger, Namensfries, Galerie und Boden der ersten Ebene an einer Seite"""
    for t, h in ((0, o), (1, i)):  # äußerer und innerer Träger
        d = (0., .9) if st == 0 and not t else (0.,)
        for e in d:
            y = lambda z: -h(z) + e
            x = lambda z: o(z) if not t else i(z)
            tafel(N, (-x(45.6), y(45.6), 45.6), (x(45.6), y(45.6), 45.6), (x(52.2), y(52.2), 52.2), (-x(52.2), y(52.2), 52.2), 'raute', 4.1)
            tafel(N, (-x(42.4), y(42.4), 42.4), (x(42.4), y(42.4), 42.4), (x(45.6), y(45.6), 45.6), (-x(45.6), y(45.6), 45.6), 'raute', 1.6)
        if st < 2:
            for z in (42.4, 45.6, 52.2):
                balken(N, h(z), z - .3, z + .3, .28 if not t else .1, innen=h(z) - .5)
    hf = 34.3
    N.flaeche([(-hf, -hf, 52.4), (hf, -hf, 52.4), (hf, -hf, 54.), (-hf, -hf, 54.)], 'namen', uv=[(0, 1 - (k + 1) / 4), (1, 1 - (k + 1) / 4), (1, 1 - k / 4), (0, 1 - k / 4)])
    for (h0, z0), (h1, z1) in zip(((hf - 1.2, 52.4), (hf, 52.4), (hf, 54.), (hf + .15, 55.6), (hf + 1.1, 57.1)), ((hf, 52.4), (hf, 54.), (hf + .15, 55.6), (hf + 1.1, 57.1), (hf + 1.1, 57.75))):
        if (h0, h1) != (hf, hf):
            N.flaeche([(-h0, -h0, z0), (h0, -h0, z0), (h1, -h1, z1), (-h1, -h1, z1)], 'eisen')
    H, hi = hf + 1.1, hf - 1.2
    N.flaeche([(hi, -hi, 52.4), (-hi, -hi, 52.4), (-hi, -hi, 57.1), (hi, -hi, 57.1)], 'unter')
    if st < 2:
        for j in range(19):  # Konsolen unter der Galerie
            x = -hf + .25 + (2 * hf - .5) * j / 18
            for a, b in (((x - .2, x + .2), None),):
                p = [(-hf - .02, 52.5), (-hf - .32, 52.6), (-hf - .32, 54.), (-hf - .5, 55.6), (-H - .1, 56.5), (-H - .1, 57.1)] if st == 0 else [(-hf - .02, 52.5), (-hf - .32, 54.), (-H - .1, 57.1)]
                for (y0, z0), (y1, z1) in zip(p, p[1:]):
                    N.flaeche([(a[0], y0, z0), (a[1], y0, z0), (a[1], y1, z1), (a[0], y1, z1)], 'eisen')
                if st == 0:
                    N.flaeche(([(a[1], y, z) for y, z in p] + [(a[1], -hf, 57.1)])[::-1], 'eisen')
                    N.flaeche([(a[0], y, z) for y, z in p] + [(a[0], -hf, 57.1)], 'eisen')
        for j in range(19 if st == 0 else 10):  # Stützen der Galerie
            x = -H + .3 + (2 * H - .6) * j / (18 if st == 0 else 9)
            for y in (-H + .3, -H + 4.2) if st == 0 else (-H + .3,):
                if abs(x) < H - 3.9 or y < -H + 1 or st:
                    N.quader(x - .1, y - .1, 57.7, x + .1, y + .1, 62.6, 'eisen', ohne='uo')
    tafel(N, (-H, -H, 57.75), (H, -H, 57.75), (H, -H, 58.95), (-H, -H, 58.95), 'gelaender', 1.2)
    balken(N, H, 62.5, 62.95, .25, innen=H - 5.4)
    # Boden mit offener Mitte
    g = [(-H, -H), (H, -H), (12.25, -12.25), (9., -15.5), (-9., -15.5), (-12.25, -12.25)]
    N.flaeche([(x, y, 57.7) for x, y in g], 'boden')
    N.flaeche([(x, y, 57.1) for x, y in g[::-1]], 'unter')
    for a, b in ((g[2], g[3]), (g[3], g[4]), (g[4], g[5])):
        N.flaeche([(*b, 57.1), (*a, 57.1), (*a, 57.7), (*b, 57.7)][::-1], 'eisen')
        tafel(N, (*a, 57.7), (*b, 57.7), (*b, 59.2), (*a, 59.2), 'gelaender', 1.2)
    if st == 0:  # Unterzüge
        for j in range(-4, 5):
            N.quader(j * 6.4 - .18, -H + 1.4, 56.1, j * 6.4 + .18, -15.6, 57.1, 'unter', ohne='o')
        for y in (-29.5, -23., -16.4):
            N.quader(y, y - .2, 55.9, -y, y + .2, 57.1, 'unter', ohne='o')
    if k != 2:  # verglaste Säle zwischen den Pfeilern, nach Südosten offen
        N.quader(-12.8, -30.6, 57.7, 12.8, -18.6, 61.9, 'scheibe', ohne='uo')
        N.quader(-13.4, -31.2, 61.9, 13.4, -18., 62.4, 'eisen')
        if st == 0:
            for j in range(9):
                x = -12.8 + 25.6 * j / 8
                for y in (-30.6, -18.6):
                    N.quader(x - .08, y - .1, 57.7, x + .08, y + .1, 61.9, 'eisen', ohne='uo')


def ebene2(N, st):
    for t, h in ((0, o), (1, i)):
        for e in (0., .7) if st == 0 and not t else (0.,):
            y = lambda z: -h(z) + e
            tafel(N, (-h(98.4), y(98.4), 98.4), (h(98.4), y(98.4), 98.4), (h(102.4), y(102.4), 102.4), (-h(102.4), y(102.4), 102.4), 'raute', 2.)
            tafel(N, (-h(102.4), y(102.4), 102.4), (h(102.4), y(102.4), 102.4), (h(108.), y(108.), 108.), (-h(108.), y(108.), 108.), 'raute', 5.6)
        if st < 2:
            for z in (98.4, 102.4):
                balken(N, h(z), z - .22, z + .22, .22 if not t else .08, innen=h(z) - .4)
    prof = ((0., 108.), (18.1, 108.), (18.1, 110.4), (18.8, 112.6), (20.4, 114.5), (20.4, 115.75))
    for (h0, z0), (h1, z1) in zip(prof, prof[1:]):
        q = [(-h0, -h0, z0), (h0, -h0, z0), (h1, -h1, z1), (-h1, -h1, z1)]
        N.flaeche(q if h0 else [(0, 0, z0), (h1, -h1, z1), (-h1, -h1, z1)], 'eisen' if h0 else 'unter')
    if st == 0:
        for j in range(13):
            x = -17.9 + 35.8 * j / 12
            p = [(-18.4, 108.), (-18.4, 110.4), (-19.1, 112.6), (-20.65, 114.5)]
            for (y0, z0), (y1, z1) in zip(p, p[1:]):
                N.flaeche([(x - .14, y0, z0), (x + .14, y0, z0), (x + .14, y1, z1), (x - .14, y1, z1)], 'eisen')
            for s in (-1, 1):
                q = [(x + s * .14, y, z) for y, z in p] + [(x + s * .14, -18.1, 114.5)]
                N.flaeche(q[::-1] if s > 0 else q, 'eisen')
    N.flaeche([(-20.4, -20.4, 115.75), (20.4, -20.4, 115.75), (0, 0, 115.75)], 'boden')
    tafel(N, (-20.3, -20.3, 115.75), (20.3, -20.3, 115.75), (20.3, -20.3, 117.35), (-20.3, -20.3, 117.35), 'gelaender', 1.6)
    # Obergeschoss der zweiten Ebene
    N.flaeche([(-13.4, -13.4, 115.75), (13.4, -13.4, 115.75), (13.4, -13.4, 119.5), (-13.4, -13.4, 119.5)], 'scheibe')
    balken(N, 16.6, 119.4, 119.9, .2, innen=0.)
    if st < 2:
        tafel(N, (-16.7, -16.7, 119.9), (16.7, -16.7, 119.9), (16.7, -16.7, 121.3), (-16.7, -16.7, 121.3), 'gelaender', 1.4)


def schaft(N, st):
    """Eine Seite des oberen Turms: Eckstiele, zusammenlaufende Mittelstiele, achtzehn Felder"""
    zs, h = [116.], 11.75
    while len(zs) < 19:
        zs.append(zs[-1] + h * 153 / 149.)
        h *= .9566
    zs = [116 + (z - 116) * 156.4 / (zs[-1] - 116) for z in zs]
    n = (0, -1, .1)
    gz = (116, 168, 272.4) if st == 2 else (116, 119, 143, 170, 196, 225, 250, 272.4)
    gurt(N, lambda z: (o(z), -o(z), z), gz, (.95, .95, 1.2)[st], st)
    for s in (-1, 1):
        gurt(N, lambda z: (s * i(z), -o(z), z), (116, 143, 168), (.7, .7, .9)[st], st)
    gurt(N, lambda z: (0., -o(z), z), (168, 196, 225, 250, 272.4) if st < 2 else (168, 272.4), .8, st)
    for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
        w = .62 + .3 * (269 - z1) / 153
        teile = [(lambda t, z: (-o(z) + (o(z) - i(z)) * t, -o(z), z)), (lambda t, z: (i(z) + (o(z) - i(z)) * t, -o(z), z))] if z1 < 170 else [(lambda t, z: (-o(z) * (1 - t), -o(z), z)), (lambda t, z: (o(z) * t, -o(z), z))]
        if z1 < 160:
            teile.append(lambda t, z: (-i(z) + 2 * i(z) * t, -o(z), z))
        if st == 2:
            if j % 3 == 0:
                z1 = zs[j + 3]
                N.flaeche([(-o(z0), -o(z0), z0), (o(z0), -o(z0), z0), (o(z1), -o(z1), z1), (-o(z1), -o(z1), z1)], 'feld', uv=[(-1, 0), (1, 0), (1, 3), (-1, 3)])
            continue
        for P in teile:
            stab(N, P(0, z0), P(1, z1), n, w, w * .6, 'kreuz', st)
            stab(N, P(1, z0), P(0, z1), n, w, w * .6, 'kreuz', st)
        stab(N, (-o(z1), -o(z1), z1), (o(z1), -o(z1), z1), n, w, w * .8, 'kreuz', st)
    # Aufzugschacht in der Mitte, Zwischenebene
    a = 1.7
    if st < 2:
        tafel(N, (-a, -a, 116), (a, -a, 116), (a, -a, 272), (-a, -a, 272), 'raute', 2 * a)
        balken(N, 8.4, 195.6, 196.1, .25, innen=4.)
        tafel(N, (-8.6, -8.6, 196.1), (8.6, -8.6, 196.1), (8.6, -8.6, 197.4), (-8.6, -8.6, 197.4), 'gelaender', 1.3)


def achteck(h, f):
    """Quadrat mit abgeschrägten Ecken: halbe Breite h, Schräge f; gegen den Uhrzeigersinn"""
    g = h - f
    return [(-g, -h), (g, -h), (h, -g), (h, g), (g, h), (-g, h), (-h, g), (-h, -g)]


def mantel(N, a, z0, b, z1, mat, m=0.):
    for k in range(len(a)):
        j = (k + 1) % len(a)
        if m:
            tafel(N, (*a[k], z0), (*a[j], z0), (*b[j], z1), (*b[k], z1), mat, m)
        else:
            N.flaeche([(*a[k], z0), (*a[j], z0), (*b[j], z1), (*b[k], z1)], mat)


def spitze(N, st):
    """Dritte Ebene, Aufbauten, Mast"""
    O = lambda h, f=2.7: achteck(h, f)
    if st < 2:
        for k in range(4):  # ausschwingende Streben unter der Plattform
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
            dreh = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])
            for x in (-5.3, 5.3):
                p = [(x, -5.5, 262.), (x, -5.9, 266.5), (x, -6.9, 270.2), (x, -8.4, 272.6)]
                for a, b in zip(p, p[1:]):
                    stab(N, dreh(a), dreh(b), dreh((1, 0, 0)), .45, .5, 'eisen', st, True)
                N.flaeche([dreh((x, -5.4, 262.)), dreh((x, -5.9, 266.5)), dreh((x, -8.4, 272.6)), dreh((x, -5.4, 272.6))], 'raute', uv=[(0, 0), (.2, 1.5), (1., 3.5), (0, 3.5)])
    N.flaeche([(*p, 272.4) for p in O(8.4)[::-1]], 'unter')
    mantel(N, O(8.4), 272.4, O(8.4), 274.1, 'eisen')
    mantel(N, O(8.3), 274.1, O(8.3), 275.1, 'scheibe')
    mantel(N, O(8.45), 275.1, O(8.45), 276.1, 'eisen')
    N.flaeche([(*p, 276.1) for p in O(8.45)], 'boden')
    if st < 2:
        mantel(N, O(8.3), 276.1, O(8.2), 278.6, 'raute', .55)
        if st == 0:
            for k, (x, y) in enumerate(O(8.35)):
                N.quader(x - .1, y - .1, 276.1, x + .1, y + .1, 278.7, 'eisen', ohne='u')
            for h, z in ((8.45, 272.5), (8.45, 273.9), (8.5, 276.)):
                mantel(N, O(h + .1), z, O(h + .1), z + .2, 'eisen')
    mantel(N, O(6.1, 2.), 276.1, O(5.9, 2.), 280., 'eisen')
    mantel(N, O(7., 2.3), 280., O(7., 2.3), 280.5, 'eisen')
    N.flaeche([(*p, 280.) for p in O(7., 2.3)[::-1]], 'unter')
    N.flaeche([(*p, 280.5) for p in O(7., 2.3)], 'boden')
    if st < 2:
        mantel(N, O(6.9, 2.3), 280.5, O(6.9, 2.3), 281.8, 'gelaender', 1.3)
    mantel(N, O(4.6, 1.6), 280.5, O(4., 1.5), 283.6, 'eisen')
    N.flaeche([(*p, 283.6) for p in O(4., 1.5)], 'boden')
    # vier Halbbögen tragen die Laterne
    if st < 2:
        for k in range(8 if st == 0 else 4):
            w = 2 * math.pi * k / (8 if st == 0 else 4) + math.pi / 4
            c, s = math.cos(w), math.sin(w)
            p = [(c * r, s * r, z) for r, z in ((6.4, 280.5), (5.9, 285.), (4.3, 289.3), (1.7, 292.6))]
            for a, b in zip(p, p[1:]):
                stab(N, a, b, (-s, c, 0), .55, .4, 'kreuz' if st == 0 else 'eisen', st, st == 1)
    K = lambda r, n=8: [(math.cos(2 * math.pi * (k + .5) / n) * r, math.sin(2 * math.pi * (k + .5) / n) * r) for k in range(n)]
    n = (10, 6, 4)[st]
    for r0, z0, r1, z1, mat in ((3.4, 283.6, 1.9, 291.8, 'raute'), (2.1, 291.8, 2.1, 292.4, 'eisen'), (1.5, 292.4, 1.5, 295.8, 'raute'), (1.8, 295.8, 1.2, 296.6, 'eisen')):
        if st == 2:
            mat = 'eisen'
        mantel(N, K(r0, n), z0, K(r1, n), z1, mat, 1.1 if mat == 'raute' else 0.)
    N.dreh([(.75, 283.6), (.6, 312.4)], 'eisen', n=(8, 5, 4)[st], zu=False)
    Q = lambda h: [(-h, -h), (h, -h), (h, h), (-h, h)]
    if st < 2:
        mantel(N, Q(1.35), 296.6, Q(1.1), 312.4, 'raute', .9)
        if st == 0:
            for j in range(6):  # Antennenfelder an den vier Seiten des Mastes
                for x, y in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6)):
                    z = 298.2 + 2.35 * j
                    N.quader(x - (.12 if x else .5), y - (.12 if y else .5), z, x + (.12 if x else .5), y + (.12 if y else .5), z + 1.5, 'eisen')
            for w in range(10):  # Funkantennen auf der dritten Ebene
                c, s = math.cos(w * .63 + .2), math.sin(w * .63 + .2)
                N.quader(c * 6.8 - .06, s * 6.8 - .06, 280.5, c * 6.8 + .06, s * 6.8 + .06, 284.5 + (w * 7 % 4), 'eisen', ohne='u')
                if w % 3 == 0:
                    N.quader(c * 7.1 - .22, s * 7.1 - .22, 281.4, c * 7.1 + .22, s * 7.1 + .22, 284.2, 'weiss')
    N.dreh([(.28, 312.4), (.25, 327.6)], 'eisen', n=(6, 4, 3)[st], zu=False)
    if st < 2:
        m = 12 if st == 0 else 1
        for j in range(m):
            z0, z1 = 312.6 + 14.6 * j / m, 312.6 + 14.6 * (j + 1) / m - (.12 if st == 0 else 0)
            for x, y in ((.42, .42), (-.42, .42), (-.42, -.42), (.42, -.42)):
                N.quader(x - .24, y - .24, z0, x + .24, y + .24, z1, 'weiss')
    else:
        N.quader(-.55, -.55, 312.4, .55, .55, 327.4, 'weiss', ohne='u')
    N.dreh([(.5, 327.4), (1.5, 327.9), (1.5, 328.4), (.4, 328.8)], 'eisen', n=(10, 6, 4)[st])
    if st == 0:
        for k in range(8):
            c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            stab(N, (c * 1.2, s * 1.2, 328.2), (c * 3.1, s * 3.1, 328.), (0, 0, 1), .16, .16, 'eisen', 0, True)
            N.quader(c * 3.1 - .05, s * 3.1 - .05, 327.1, c * 3.1 + .05, s * 3.1 + .05, 329.2, 'eisen')
    N.dreh([(.09, 328.6), (.05, 330.)], 'eisen', n=4)


def turm(M, name, st):
    N = M.netz(name)
    for k in range(4):
        ab = N.marke()
        pfeiler(N, st)
        bogen(N, st)
        ebene1(N, st, k)
        ebene2(N, st)
        schaft(N, st)
        N.drehe(90 * k, ab=ab)
    spitze(N, st)
    return N


def eiffelturm(lib, aus):
    M = Mal('eiffel-tower', lib, aus, name='Eiffelturm', gross=2.2, atlas=(2048, 1024, 512), ao_weite=1.6, orm=False)
    M.winkel = 40.
    lack = dict(einfarbig=True, hell=.165, farbe=(1.33, .96, .66), schmutz=.35, var=.10, streifen=.22, kante=.004, dreck=(.07, .05, .035))
    gitter = {**lack, 'schmutz': .25, 'streifen': 0, 'dichte': .8}
    M.foto('eisen', 'PaintedMetal012', 2.4, **lack)
    M.foto('kreuz', 'PaintedMetal012', 1., gitter=(1, 1.15, .13, .13), **gitter)
    M.foto('raute', 'PaintedMetal012', 1., gitter=(2, 1., .10, .05), **gitter)
    M.foto('feld', 'PaintedMetal012', 1., gitter=(1, 2., .10, .05), **gitter)
    M.foto('kranz', 'PaintedMetal012', 1., gitter=(4, .72, .10, .11), **gitter)
    M.foto('arkade', 'PaintedMetal012', 1., gitter=(5, 1., .16, .10), **gitter)
    M.foto('gelaender', 'PaintedMetal012', 1., gitter=(3, .13, .035, .05), **{**gitter, 'dichte': .3})

    def schrift(k, farbe):
        """Die 72 Namen als goldene Buchstaben, aus einem selbst gesetzten Bild (S/mark/namen.cjs)"""
        import bpy
        uv = k.n('ShaderNodeUVMap')
        uv.uv_map = 'kachel'
        t = k.n('ShaderNodeTexImage')
        t.image = bpy.data.images.load(os.path.join(lib, 'scan', 'eiffelnamen', 'namen.png'), check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        k.t.links.new(uv.outputs[0], t.inputs[0])
        return k.mix(k.grau(t.outputs[0]), farbe, (.62, .43, .17))
    M.foto('namen', 'PaintedMetal012', 2.4, dichte=5., mehr=schrift, **lack)
    M.farbton('unter', (.075, .055, .04), rau=.85, schmutz=.3, var=.15, streifen=0, kante=0, dichte=.4)
    M.farbton('boden', (.17, .155, .14), rau=.9, schmutz=.3, var=.12, streifen=0, kante=0, dichte=.4)
    M.farbton('scheibe', (.045, .055, .06), rau=.15, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('weiss', (.62, .62, .60), rau=.6, schmutz=.3, var=.05, streifen=.2, kante=0, dichte=.8)
    M.foto('stein', 'white_sandstone_blocks_02', 3.2, einfarbig=True, hell=.42, farbe=(1.16, 1., .76), schmutz=.4, var=.1, streifen=.35, patina=.1, kante=.02, dreck=(.14, .12, .09))
    for st in (0, 1, 2):
        M.stufe(st, turm(M, 'turm%d' % st, st), quelle=None, kaefig=(.12, .8, 2.)[st])
    c, s = math.cos(R(NORD)), math.sin(R(NORD))
    welt = lambda x, y: [LON + (x * c + y * s) / (111320 * math.cos(R(LAT))), LAT + (y * c - x * s) / 110950]
    M.fertig(LAT, LON, NORD, ao=.6, wikidata='Q243', name_lokal='Tour Eiffel', deckt=['eiffel-tower'], sicht=9000, grund=[welt(x, y) for x, y in ((-64, -64), (64, -64), (64, 64), (-64, 64))])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['eiffelturm']):
        globals()[w](a[0], a[1])
