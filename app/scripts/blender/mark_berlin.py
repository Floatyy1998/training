# Wahrzeichen Berlin. brandenburger_tor: fünf Durchfahrten zwischen zwölf geriffelten dorischen Säulen, Gebälk mit Triglyphen, gestufte Attika mit Relief, Quadriga, zwei Torhäuser mit Giebeln.
# Eigene Achsen: +y = Osten (Pariser Platz, Kompass 84), +x = Süden, z oben, Meter; Grundriss aus der Karte (Säulen, Pfeiler, Mauern einzeln eingetragen)
# Aufruf: blender -b --factory-startup -P mark_berlin.py -- <Texturensammlung> <Ausgabeordner> [brandenburger_tor]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, R, argumente  # noqa: E402
from mark_figur import figur, kopf_an, leib, netzhaut, pferd, wagen  # noqa: E402
from typ_kirchen import UNTEN, Bau  # noqa: E402

LAT, LON, NORD = 52.516275, 13.377702, 84.
HK, HG, HA, HQ = 13.5, 16.6, 20.05, 20.35  # Oberkante Säulen, Gebälk, Attika, Sockel der Quadriga
PFEILER = ((-15.05, 2.1), (-9.32, 1.8), (-3.72, 1.8), (3.72, 1.8), (9.32, 1.8), (15.05, 2.1))  # Mitte und Breite der Mauern zwischen den Durchfahrten


def saeule(B, x, y, h, r, art, z0=0., mat='saeule'):
    """Dorische Säule mit Fuß. art: 'fein' (Urbild mit Hohlkehlen), 'grat' (Riffelung als Netz), 'rund' (glatt, Riffelung gebacken), 'fern'"""
    N = B.N
    if art == 'fern':
        N.dreh([(r, z0 + UNTEN if z0 == 0 else z0), (r * .84, z0 + h)], mat, n=5, mitte=(x, y), zu=False)
        return
    fuss, kopf = r * .52, r * .98
    zf, zk = z0 + fuss, z0 + h - kopf
    klein = r < .6 or B.st == 1  # kleine Säulen: Fuß und Kapitell einfacher, der Rest ist gebacken
    n = {'fein': 80, 'grat': 40, 'rund': 14 if B.st == 0 else 9 if r > .6 else 7}[art]
    lagen = (0., .3, .62, 1.) if art != 'rund' else (0., 1.)
    ringe = []
    for t in lagen:
        ra, ring = r * (1 - .16 * t ** 1.5), []
        for i in range(n):
            k = 1. if art == 'rund' else (1., .925)[i % 2] if art == 'grat' else (1., .945, .925, .945)[i % 4]
            w = 2 * math.pi * i / n
            ring.append(N.punkt((x + math.cos(w) * ra * k, y + math.sin(w) * ra * k, zf + (zk - zf) * t)))
        ringe.append(ring)
    for a, b in zip(ringe, ringe[1:]):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([a[i], a[j], b[j], b[i]], mat)
    m, ro = (20 if r > .6 else 16) if art == 'fein' else 20 if art == 'grat' else n, r * .84
    N.quader(x - r * 1.18, y - r * 1.18, z0 + (UNTEN if z0 == 0 else 0), x + r * 1.18, y + r * 1.18, z0 + r * .2, mat, ohne='u' if B.st == 0 else 'uo')
    N.dreh([(r * 1.16, z0 + r * .2), (r * 1.18, z0 + r * .31), (r * 1.10, z0 + r * .42), (r * .99, z0 + fuss + .01)] if not klein or art == 'fein' else [(r * 1.16, z0 + r * .2), (r * .99, z0 + fuss + .01)], mat, n=m, mitte=(x, y), zu=False)
    N.dreh([(ro * .99, zk), (ro * 1.03, zk + r * .10), (ro, zk + r * .14), (ro, zk + r * .34), (ro * 1.08, zk + r * .40), (ro * 1.26, zk + r * .58), (ro * 1.30, zk + r * .66)] if not klein or art == 'fein' else [(ro, zk), (ro, zk + r * .34), (ro * 1.3, zk + r * .66)] if B.st == 0 else [(ro * .96, zk), (ro * 1.3, zk + r * .66)], mat, n=m, mitte=(x, y), zu=False)
    N.quader(x - r * 1.16, y - r * 1.16, zk + r * .64, x + r * 1.16, y + r * 1.16, z0 + h, mat, ohne='o')


def triglyph(B, a, b, u, z0, z1, w, art, v=.09):
    """Triglyphe mit zwei Schlitzen auf der Wand a -> b, Mitte u"""
    if B.st:
        return
    if art == 'fein':
        for k in (-1, 0, 1):
            B.kasten(a, b, u + k * w / 3 - w * .115, u + k * w / 3 + w * .115, z0, z1 - .1, 0., v, 'stein', ohne='u')
        B.kasten(a, b, u - w / 2, u + w / 2, z0, z1 - .1, 0., v * .35, 'stein', ohne='u')
        B.kasten(a, b, u - w / 2 - .02, u + w / 2 + .02, z1 - .1, z1, 0., v + .015, 'stein')
    else:
        B.kasten(a, b, u - w / 2, u + w / 2, z0, z1, 0., v, 'stein', ohne='uo')


def gebaelk(B, ring, z0, z1, vor, art, teilung, w, metope=None):
    """Architrav, Triglyphenfries und Traufgesims rund um ring (außen rechts)"""
    h = z1 - z0
    za, zf = z0 + h * .32, z0 + h * .68
    if B.st == 2:
        B.profil(ring, [(0, z0), (0, zf), (vor, zf + h * .1), (vor, z1), (0, z1 + .02)], 'stein')
        return
    B.profil(ring, [(0, z0), (0, za - .1), (.07, za - .09), (.07, za), (0, za + .01), (0, zf), (.10, zf + .01), (.12, zf + h * .06), (vor * .82, zf + h * .10), (vor * .86, zf + h * .21), (vor * .94, zf + h * .23), (vor, z1 - .02), (0, z1 + .03)] if B.st == 0 else [(0, z0), (0, zf), (vor * .84, zf + h * .10), (vor, z1), (0, z1 + .03)], 'stein')
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L = math.dist(a, b)
        if L < 4:
            continue
        n = max(2, round((L - w) / teilung))
        for i in range(n + 1):
            u = w / 2 + .12 + (L - w - .24) * i / n
            triglyph(B, a, b, u, za + .01, zf, w, art)
            if B.st == 0 and art != 'fein' or art == 'fein':  # Tropfenplatten unter dem Gesims
                for q in (0, .5) if i < n else (0,):
                    c = u + (L - w - .24) / n * q
                    B.kasten(a, b, c - w * .42, c + w * .42, zf + h * .045, zf + h * .115, .1, vor * .78, 'stein', ohne='o')
            if art == 'fein' and metope and i < n:
                metope(a, b, u + (L - w - .24) / n / 2, za, zf, i)


def giebel(B, a, b, z, hoch, vor, mat='stein'):
    """Dreiecksgiebel auf dem Gesims: Feld etwas zurück, ringsum ein vorstehendes Schräggeison"""
    P, L, N = B.lage(a, b), math.dist(a, b), B.N
    N.flaeche([P(0, z, 0), P(L, z, 0), P(L / 2, z + hoch, 0)], mat)
    if B.st == 2:
        return
    e, d = vor, .34
    k = hoch / (L / 2)
    for s in (0, 1):
        f = (lambda u, h, v: P(u, h, v)) if not s else (lambda u, h, v: P(L - u, h, v))
        q = [f(-e, z - e * k + d * .1, e), f(L / 2, z + hoch + d * .1, e), f(L / 2, z + hoch + d, e), f(-e, z - e * k + d, e)]  # Stirn
        N.flaeche(q[::-1] if s else q, mat)
        q = [f(-e, z - e * k + d * .1, 0), f(L / 2, z + hoch + d * .1, 0), f(L / 2, z + hoch + d * .1, e), f(-e, z - e * k + d * .1, e)]  # Untersicht
        N.flaeche(q[::-1] if s else q, mat)
        q = [f(-e, z - e * k + d * .1, 0), f(-e, z - e * k + d * .1, e), f(-e, z - e * k + d, e), f(-e, z - e * k + d, 0)]  # Kopf an der Traufe
        N.flaeche(q[::-1] if s else q, mat)


def fenster(B, a, b, u, z, bb, h):
    return dict(u=u, z=z, b=bb, h=h, bogen='recht', fuell='glas', gewaende='stein', rahmen=.22, tief=.3, eisen='holz')


def torhaus(B, art, s):
    """Torhaus mit Säulenumgang (Giebel nach Osten) und Säulenhalle zum Tor (Giebel nach außen); s = 1 Süden, -1 Norden"""
    N, r, h, z1, fi = B.N, .47, 8., 9.6, 11.75
    m = lambda p: [(s * x, y) for x, y in (p if s > 0 else p[::-1])]
    sart = {0: 'rund', 1: 'rund', 2: 'fern'}[B.st] if art != 'fein' else 'fein'
    for x, y in [(x, y) for x in (17.85, 21.3, 24.9, 28.55, 32.1) for y in (-4.3, 4.95)] + [(32.1, -1.2), (32.1, 1.9), (21.3, -1.2), (21.3, 1.9), (28.55, -1.2), (28.55, 1.9)] + [(x, y) for x in (21.25, 30.7) for y in (8.35, 11.9, 15.5, 19.05, 22.6)] + [(24.4, 22.6), (27.5, 22.6)]:
        saeule(B, s * x, y, h, r, sart)
    ring = m([(16.12, -5.05), (32.85, -5.05), (32.85, 5.7), (31.45, 5.7), (31.45, 23.35), (20.5, 23.35), (20.5, 5.7), (16.12, 5.7)])
    gebaelk(B, ring, h, z1, .62, art, 1.78, .52)
    # Decke im Umgang mit Balken über den Säulen
    N.flaeche([(x, y, h + .02) for x, y in ring[::-1]], 'putz')
    # Zella: verputzte Wände mit Tür und Fenstern
    c = m([(22., 8.6), (29.9, 8.6), (29.9, 21.9), (22., 21.9)])
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        L, vorn = math.dist(a, b), abs(a[1] - b[1]) < 1 and a[1] > 20
        ls = [fenster(B, a, b, L / 2, .5, 1.7, 3.1), fenster(B, a, b, L / 2, 5.3, 1.35, 1.3)] if vorn else [fenster(B, a, b, L * q, 4.9, 1.1, 1.4) for q in (.2, .5, .8)] if L > 10 else [dict(u=L / 2, z=.12, b=1.4, h=2.6, bogen='recht', fuell='holz', sprosse='holz', gewaende='stein', rahmen=.2, tief=.35)]
        B.wand(a, b, h + .05, 'putz', ls)
    # Kupferdächer: zwei gleich hohe Sättel im Winkel, Giebel nach Osten und nach außen
    e, xm, k = .66, 25.975, (fi - z1) / 5.475
    D = lambda *p: B.dach([(s * x, y, z) for x, y, z in (p if s > 0 else p[::-1])], (0,) if s > 0 else (2,), d=.12)
    zt, ym = z1 - e * k + .34, .325
    D((31.45 + e, 5.7 + e, zt), (31.45 + e, 23.35 + e, zt), (xm, 23.35 + e, fi + .34), (xm, ym, fi + .34))
    D((20.5 - e, 23.35 + e, zt), (20.5 - e, 5.7 + e, zt), (xm, ym, fi + .34), (xm, 23.35 + e, fi + .34))
    D((16.12, -5.05 - e, zt), (32.85 + e, -5.05 - e, zt), (32.85 + e, ym, fi + .34), (16.12, ym, fi + .34))
    D((20.5 - e, 5.7 + e, zt), (16.12, 5.7 + e, zt), (16.12, ym, fi + .34), (xm, ym, fi + .34))
    D((32.85 + e, 5.7 + e, zt), (31.45 + e, 5.7 + e, zt), (xm, ym, fi + .34), (32.85 + e, ym, fi + .34))
    q = [(s * 16.12, y, z) for y, z in ((5.7 + e, zt), (-5.05 - e, zt), (ym, fi + .34))]  # Dachende am Tor
    N.flaeche(q if s > 0 else q[::-1], 'stein')
    for a, b in (((32.85, -5.05), (32.85, 5.7)), ((31.45, 23.35), (20.5, 23.35))):
        a, b = m([a, b])
        giebel(B, a, b, z1, fi - z1, e)
    if B.st < 2:  # Stufe unter dem Umgang
        for q in ((16.12, -5.3, 33.1, 5.95), (20.2, 5.95, 31.75, 23.7)):
            x0, x1 = sorted((s * q[0], s * q[2]))
            N.quader(x0, q[1], UNTEN, x1, q[3], .1, 'stein', ohne='u')


def tor(M, name, st, art=''):
    B = Bau(M, name, st)
    N = B.N
    # Mauern zwischen den Durchfahrten, davor und dahinter je eine Säule
    for x, b in PFEILER:
        q = [(x - b / 2, -3.35), (x + b / 2, -3.35), (x + b / 2, 3.35), (x - b / 2, 3.35)]
        for i in range(4):
            B.wand(q[i], q[(i + 1) % 4], HK, 'stein', hoch_relief(B, i, art), sockel=st < 2)
        for y in (-4.3, 4.3):
            saeule(B, x * 1.012 if abs(x) > 12 else x, y, HK, .87, art or ('grat', 'rund', 'fern')[st])
    # Gebälk, Untersicht mit vertieften Feldern über den Durchfahrten
    X, Y = 16.1, 5.2
    ring = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    gebaelk(B, ring, HK, HG, .92, art, 1.862, .74, M.metope if art == 'fein' else None)
    for y0, y1 in ((-Y, -3.3), (3.3, Y)):
        N.flaeche([(-X, y1, HK), (X, y1, HK), (X, y0, HK), (-X, y0, HK)], 'stein')
    kanten = [-X] + [v for x, b in PFEILER for v in (x - b / 2, x + b / 2)] + [X]
    for x0, x1 in zip(kanten[2:-2:2], kanten[3:-1:2]):
        t = .75 if st < 2 else 0.
        N.flaeche([(x0, 3.3, HK + t), (x1, 3.3, HK + t), (x1, -3.3, HK + t), (x0, -3.3, HK + t)], 'putz')
        if t:
            for a, b in (((x0, 3.3), (x1, 3.3)), ((x1, 3.3), (x1, -3.3)), ((x1, -3.3), (x0, -3.3)), ((x0, -3.3), (x0, 3.3))):
                N.flaeche([(*a, HK), (*b, HK), (*b, HK + t), (*a, HK + t)], 'stein')
    for x0, y0, x1, y1 in ((-X, 3.25, X, Y), (-X, -Y, X, -3.25), (-X, -3.25, -15.9, 3.25), (15.9, -3.25, X, 3.25)):  # Abdeckung des Gebälks
        N.flaeche([(x0, y0, HG + .025), (x1, y0, HG + .025), (x1, y1, HG + .025), (x0, y1, HG + .025)], 'dach')
    # Attika: zurückgesetzte Seiten mit Stufen zur Mitte, vorspringender Mittelblock mit Relief
    ya, xm, ym = 3.3, 4.6, 5.0
    for s in (-1, 1):
        q = [(xm, -ya), (15.95, -ya), (15.95, ya), (xm, ya)]
        q = [(s * x, y) for x, y in (q if s > 0 else q[::-1])]
        for a, b in zip(q, q[1:]) if s > 0 else zip(q, q[1:]):
            B.wand(a, b, HA - .45 if st < 2 else HA, 'stein', z0=HG - .1)
            if st < 2:
                B.kasten(a, b, 0, math.dist(a, b), HA - .45, HA, -.1, .42, 'stein')
                n = round(math.dist(a, b) / 1.45)
                for i in range(n) if st == 0 or art == 'fein' else ():
                    for d in (-.22, .22):
                        u = math.dist(a, b) * (i + .5) / n + d
                        B.kasten(a, b, u - .15, u + .15, HA - .72, HA - .45, 0., .34, 'stein', ohne='o')
        for y in (-1, 1) if st < 2 else ():  # sieben Stufen, nach oben kürzer und schmaler, mit Kupferblech abgedeckt
            for i in range(7):
                x1, v = 14.4 - 1.12 * i, 1.72 - .23 * i
                x0, x1 = sorted((s * xm, s * x1))
                y0, y1 = sorted((y * ya, y * (ya + v)))
                N.quader(x0, y0, HG - .05 if i == 0 else HG + .28 * i, x1, y1, HG + .28 * (i + 1), 'stein', ohne='uo' + ('w' if s > 0 else 'e') + ('s' if y > 0 else 'n'))
                N.quader(x0 - (.05 if s < 0 else 0), y0 - (.05 if y < 0 else 0), HG + .28 * (i + 1), x1 + (.05 if s > 0 else 0), y1 + (.05 if y > 0 else 0), HG + .28 * (i + 1) + .035, 'dach', ohne=('u' if st else '') + ('w' if s > 0 else 'e') + ('s' if y > 0 else 'n'))
        x0, x1 = sorted((s * xm, s * 16.3))
        N.flaeche([(x0, -ya - .4, HA + .01), (x1, -ya - .4, HA + .01), (x1, ya + .4, HA + .01), (x0, ya + .4, HA + .01)], 'dach')
    q = [(-xm, -ym), (xm, -ym), (xm, ym), (-xm, ym)]
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        L = math.dist(a, b)
        B.wand(a, b, HQ - .4, 'stein', z0=HG - .1)
        if st < 2:
            B.kasten(a, b, -.4, L + .4, HQ - .85, HQ - .4, -.1, .42, 'stein')
            for k in range(7) if (st == 0 or art == 'fein') and i % 2 == 0 else ():
                for d in (-.21, .21):
                    u = .45 + (L - .9) * k / 6 + d
                    B.kasten(a, b, u - .15, u + .15, HQ - 1.12, HQ - .85, 0., .34, 'stein', ohne='o')
        if st < 2 and i % 2 == 0:  # Rahmen um das Relief
            for u0, u1, z0, z1 in ((.62, L - .62, HG + .55, HG + .67), (.62, L - .62, HG + 2.2, HG + 2.32), (.62, .74, HG + .67, HG + 2.2), (L - .74, L - .62, HG + .67, HG + 2.2)):
                B.kasten(a, b, u0, u1, z0, z1, 0., .07, 'stein')
    N.quader(-xm, -ym, HQ - .4, xm, ym, HQ, 'stein', ohne='u')
    for s in (-1, 1):
        torhaus(B, art, s)
    return N


def hoch_relief(B, i, art):
    return ()


def standbilder(M):
    """Quadriga in voller Feinheit: Liste (Objekt, Dreiecke je Stufe). Vier Pferde fächern auseinander, dahinter Wagen und Siegesgöttin"""
    kopf = M.scan('kas1133', 60000)
    aus = []
    for x, dreh, blick, hebt in ((-3.05, 13., 16., -1), (-1.12, 3., -5., 1), (1.12, -3., 6., -1), (3.05, -13., -14., 1)):
        teile, gurte = pferd(hebt, .26 if x < 0 else .32)
        leibp = figur(*netzhaut(teile, .03, gurte=gurte), name='pferd')
        k = kopf.copy()
        k.data = kopf.data.copy()
        M.sc.collection.objects.link(k)
        kopf_an(M, k, blick)
        for ob, n in ((leibp, (1250, 280, 50)), (k, (950, 200, 36))):
            ob.rotation_euler, ob.location = (0, 0, R(dreh)), (x, 1.75, HQ)
            aus.append((ob, n))
    w = figur(*netzhaut(wagen(), .025), name='wagen')
    g = leib(M, M.scan('kas252', 90000))
    for ob, n in ((w, (3700, 850, 140)), (g, (1200, 260, 50))):
        ob.location = (0, -2.35, HQ)
        aus.append((ob, n))
    import bpy
    bpy.data.objects.remove(kopf)
    for ob, _ in aus:  # Lage fest einrechnen, sonst rechnen Bake und Vereinfachung in verschiedenen Achsen
        ob.data.transform(ob.matrix_basis)
        ob.matrix_basis.identity()
        M.material(ob, 'kupfer')
    return aus


def reliefs(M):
    """Figuren für Relief und Metopen: flach gedrückte, abgewandelte Kopien der Muse; nur im Urbild, wird gebacken"""
    muse = M.scan('kas252', 2600)
    aus = []

    def setze(P, u, z, hoehe, spiegel=1, neig=0., dick=.10, breit=1.):
        ob = muse.copy()
        ob.data = muse.data.copy()
        M.sc.collection.objects.link(ob)
        s, c, n = hoehe / 125., math.cos(R(neig)), math.sin(R(neig))

        def f(co, _):
            import numpy as np
            x, y, h = (co[:, 0] - 32) * s * spiegel * breit, (18 - co[:, 1]) / 18. * dick, (co[:, 2] - 5) * s
            uu, hh = x * c + h * n, h * c - x * n
            a, b, d = np.array(P(0, 0, 0)), np.array(P(1, 0, 0)), np.array(P(0, 0, 1))
            return a + (u + uu)[:, None] * (b - a) + np.stack([0 * hh, 0 * hh, z + hh], 1) + y[:, None] * (d - a)
        M.forme(ob, f)
        if spiegel < 0:
            ob.data.flip_normals()
        M.material(ob, 'stein')
        aus.append(ob)
    B = Bau(M, 'hilfe', 0)
    for y in (-1, 1):
        a, b = ((-4.6, y * 5.0), (4.6, y * 5.0)) if y < 0 else ((4.6, y * 5.0), (-4.6, y * 5.0))
        for i in range(15):
            setze(B.lage(a, b), 1.05 + 7.1 * i / 14, HG + .69, (1.38, 1.22, 1.44, .92, 1.32)[i % 5], 1 if i % 3 else -1, (0, 8, -6, 14, -10, 4)[i % 6], .13)

    def metope(a, b, u, z0, z1, i):
        P = B.lage(a, b)
        setze(P, u - .24, z0 + .06, (z1 - z0) * .9, 1 if i % 2 else -1, (10, -16, 22)[i % 3], .09, 1.2)
        setze(P, u + .24, z0 + .06, (z1 - z0) * (.8, .92, .7)[i % 3], -1 if i % 2 else 1, (-14, 20, 6)[i % 3], .08, 1.2)
    M.metope = metope
    return aus


def brandenburger_tor(lib, aus):
    M = Mal('brandenburg-gate', lib, aus, name='Brandenburger Tor', gross=2.6, atlas=(2048, 1024, 512))
    M.winkel = 60.
    stein = dict(einfarbig=True, hell=.40, farbe=(1.225, 1., .60), schmutz=.42, var=.10, streifen=.35, patina=.12, kante=.012, dreck=(.13, .11, .08))
    M.foto('stein', 'sandstone_blocks_05', 3.2, **stein)
    M.foto('saeule', 'Rock019', 3.4, streu=True, dichte=1.1, **{**stein, 'streifen': .5, 'var': .14, 'hell': .37})
    M.foto('putz', 'plastered_wall', 2.6, einfarbig=True, hell=.52, farbe=(1.19, 1., .66), schmutz=.3, var=.06, streifen=.25, patina=.05, kante=.006, dreck=(.24, .20, .14))
    M.farbton('kupfer', (.155, .285, .222), rau=.55, schmutz=.65, var=.16, streifen=.75, kante=.0, dichte=2.4)
    M.farbton('dach', (.40, .57, .49), rau=.6, schmutz=.35, var=.10, streifen=.4, kante=0, dichte=.5)
    M.farbton('unter', (.36, .29, .19), rau=.9, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('glas', (.02, .026, .034), rau=.12, glanz=1.)
    M.farbton('holz', (.16, .13, .09), rau=.6, schmutz=.3, var=.1, streifen=.2, kante=0)
    probe = getattr(M, 'probe', False)  # Formprobe ohne Blender (S/mark/form.py)
    feig, rel = ([], []) if probe else (standbilder(M), reliefs(M))
    urbild = None if probe else [M.objekt(tor(M, 'fein', 0, 'fein'), 'fein')] + [o for o, _ in feig] + rel
    for st in (0, 1, 2):
        N = M.netz('quadriga%d' % st)
        for i, (ob, n) in enumerate(feig):
            N.aus(M.dezimiere(ob, n[st], 'q%d_%d' % (st, i)), 'kupfer')
        M.stufe(st, [tor(M, 'tor%d' % st, st), N], quelle=urbild, kaefig=(.12, .35, 1.)[st])
    c, s = math.cos(R(NORD)), math.sin(R(NORD))
    welt = lambda x, y: [LON + (x * c + y * s) / (111320 * math.cos(R(LAT))), LAT + (y * c - x * s) / 110950]
    U = [(-17.1, -6.5), (17.1, -6.5), (33.6, -5.8), (33.6, 6.4), (32.2, 6.4), (32.2, 24.2), (19.8, 24.2), (19.8, 6.5), (-19.8, 6.5), (-19.8, 24.2), (-32.2, 24.2), (-32.2, 6.4), (-33.6, 6.4), (-33.6, -5.8)]
    M.fertig(LAT, LON, NORD, front=84., wikidata='Q82425', name_lokal='Brandenburger Tor', deckt=['brandenburg-gate'], sicht=3500, enge=[{'a': [0., -5.5], 'b': [0., 5.5], 'frei': 2.7, 'hoch': 13.}], grund=[welt(x, y) for x, y in U])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['brandenburger_tor']):
        globals()[w](a[0], a[1])
