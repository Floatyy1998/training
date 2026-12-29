# Wahrzeichen Paris, fünfter Teil: petit_palais (Säulenfront mit rundem Kuppelportal, rund 110 m neben der Strecke), chaillot (zwei Pavillons mit langen gebogenen Flügeln, gegenüber dem
# Eiffelturm). Umrisse aus der Karte (OpenStreetMap), Höhen nach Fotos.
# Aufruf: blender -b --factory-startup -P mark_paris5.py -- <Texturensammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import balustrade, docken, eckig, Figuren, front, gebaelk, halbkugel, kuppel, saeule, welt  # noqa: E402
from mark_paris4 import kalk, reihe, versetzt  # noqa: E402
from typ_kirchen import Bau, rund  # noqa: E402


def rundeck(x0, x1, y0, y1, r, n):
    """Rechteck mit runden Ecken, gegen den Uhrzeigersinn"""
    r = max(.01, min(r, (x1 - x0) / 2 - .01, (y1 - y0) / 2 - .01))
    return [(cx + r * math.cos(w), cy + r * math.sin(w)) for cx, cy, w0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)) for w in [math.pi / 2 * (w0 + i / n) for i in range(n + 1)]]


def haube(N, ringe, mat, deckel=None):
    """Haut über gleich langen Ringen [(Punkte, z), ...] von unten nach oben, oben zu"""
    for (p, z0), (q, z1) in zip(ringe, ringe[1:]):
        for i in range(len(p)):
            j = (i + 1) % len(p)
            N.flaeche([(*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1)], mat)
    p, z = ringe[-1]
    N.flaeche([(*c, z) for c in p], deckel or mat)


# ---------- Petit Palais ----------
PZ, PK, PG, PB = 4.7, 14.6, 17.4, 18.7  # Sockel, Oberkante der Säulen, Hauptgesims, Balustrade


def petitform(M, name, st):
    B = Bau(M, name, st, hoch=1.)
    N, U = B.N, -3.
    seg = lambda p, q, s: (p, q) if s > 0 else ((q[0], -q[1]), (p[0], -p[1]))  # Nordhälfte gegen den Uhrzeigersinn angegeben, Süden gespiegelt
    fe = lambda u, z, b, h, **k: rund(u, z, b, h, rahmen=.26, **k)

    def oben(a, b, vasen=0., zahn=True):
        L, P = math.dist(a, b), B.lage(a, b)
        gebaelk(B, [a, b], PK, PG - PK, .9, zu=False, zahn=zahn)
        N.flaeche([P(0, PG, 0), P(L, PG, 0), P(L, PG + .3, -4.), P(0, PG + .3, -4.)], 'dach')
        balustrade(B, [P(0, 0, -.25)[:2], P(L, 0, -.25)[:2]], PG, PB - PG, zu=False, feld=vasen or 3.9)
        if vasen and st < 2:
            n = max(1, round(L / vasen))
            for i in range(n + 1):  # Vasen auf den Pfosten
                x, y, _ = P(min(max(L * i / n, .4), L - .4), 0, -.42)
                N.dreh([(.3, PB), (.14, PB + .22), (.42, PB + .75), (.34, PB + 1.1), (.12, PB + 1.3), (0, PB + 1.6)] if st == 0 else [(.2, PB), (.42, PB + .75), (0, PB + 1.6)], 'stein', n=8 if st == 0 else 5, mitte=(x, y), zu=False)

    def sockel(a, b, n):
        """Sockelgeschoss mit kleinen Fenstern und vorstehender Kante"""
        L = math.dist(a, b)
        B.wand(a, b, PZ, 'quader', [eckig(L * (i + .5) / n, 1.5, 1.25, 1.5, rahmen=.16) for i in range(n)] if st < 2 else [], ecke=0.)
        if st < 2:
            B.kasten(a, b, 0, L, PZ - .45, PZ, 0., .28, 'stein', ohne='lr')

    def seite(a, b, n):
        """Flanke: Rechteckfenster unten, hohe Bogenfenster zwischen flachen Wandpfeilern"""
        sockel(a, b, n)
        front(B, a, b, PZ, PK, 'quader', n, lambda i, u: fe(u, PZ + 1.2, 2.2, 5.6), pfeiler=.95, vor=.32, pmat='stein', offen=True)
        oben(a, b, 0., zahn=False)

    for s in (-1, 1):
        # Säulenreihe: Wand liegt 2,6 m zurück, hohe Fenster dahinter
        a, b = seg((-12.1, 47.5), (-12.1, 10.4), s)
        L, P, n = math.dist(a, b), B.lage(a, b), 9
        sockel(a, b, n)
        ia, ib = P(0, 0, -2.6)[:2], P(L, 0, -2.6)[:2]
        N.flaeche([P(0, PZ, 0), P(L, PZ, 0), P(L, PZ, -2.6), P(0, PZ, -2.6)], 'stein')
        B.wand(ia, ib, PK, 'quader', [eckig(L * (i + .5) / n, PZ + 1., 2.1, 7.2, rahmen=.24, sprosse='blei') for i in range(n)] if st < 2 else [], z0=PZ, ecke=0.)
        N.flaeche([P(L, PK, 0), P(0, PK, 0), P(0, PK, -2.6), P(L, PK, -2.6)], 'stein')
        for u in (0, L):  # Wangen der Säulenhalle
            N.flaeche([P(u, PZ, 0), P(u, PZ, -2.6), P(u, PK, -2.6), P(u, PK, 0)][::1 if u == 0 else -1], 'quader')
        for i in range(n + 1):
            x, y, _ = P(min(max(L * i / n, .8), L - .8), 0, -.75)
            saeule(B, x, y, PZ, PK - PZ, .58, art='korinth', schlicht=True)
        if st < 2:  # Gitter zwischen den Säulenfüßen
            N.flaeche([P(0, PZ, -.7), P(L, PZ, -.7), P(L, PZ + 1., -.7), P(0, PZ + 1., -.7)], 'gitter', uv=[(0, 0), (L, 0), (L, 1), (0, 1)])
        oben(a, b, 3.99)
        # Eckpavillon: großes Bogenfenster zwischen Doppelsäulen, Giebel, geschweiftes Dach
        a, b = seg((-14.8, 60.15), (-14.8, 49.25), s)
        L, P = math.dist(a, b), B.lage(a, b)
        sockel(a, b, 1)
        B.wand(a, b, PK, 'quader', [fe(L / 2, PZ + .6, 4.2, 5.4, tief=.7)] if st < 2 else [], z0=PZ, ecke=0.)
        for u in (1.1, 2.5, L - 2.5, L - 1.1):
            x, y, _ = P(u, 0, .62)
            saeule(B, x, y, PZ, PK - PZ, .5, schlicht=True)
        for u in (1.8, L - 1.8):
            B.kasten(a, b, u - 1.5, u + 1.5, U, PZ, 0., 1.25, 'quader', ohne='u')
            B.kasten(a, b, u - 1.4, u + 1.4, PK, PG, 0., 1.2, 'stein')
        gebaelk(B, [a, b], PK, PG - PK, 1.3, zu=False)
        for v, m, d in ((1.3, 'stein', 0.), (.9, 'quader', .5)) if st < 2 else ((1.3, 'stein', 0.),):  # Giebel
            N.flaeche([P(d * 2, PG + d * .3, v), P(L - d * 2, PG + d * .3, v), P(L / 2, PG + 2.7 - d, v)], m)
        for (u0, z0), (u1, z1) in (((0, PG), (L / 2, PG + 2.7)), ((L / 2, PG + 2.7), (L, PG))):
            N.flaeche([P(u0, z0, 1.4), P(u1, z1, 1.4), P(u1, z1 + .02, -6.), P(u0, z0 + .02, -6.)], 'stein')
        for p, q in (((-12.1, 49.25), (-12.1, 47.5)), ((-14.8, 49.25), (-12.1, 49.25))):  # Rücksprünge zur Säulenreihe
            c, d = seg(p, q, s)
            B.wand(c, d, PK, 'quader', [], ecke=0., sockel=False)
            oben(c, d, 0., zahn=False)
        # gebogene Stirnseite nach Norden und Süden
        rand = [(8.3, 61.5), (3.4, 64.2), (-1.7, 65.), (-6.6, 64.4), (-12.2, 61.95), (-14.8, 60.15)]
        for i, (p, q) in enumerate(zip(rand, rand[1:])):
            c, d = seg(p, q, s)
            l = math.dist(c, d)
            sockel(c, d, 1 if l > 4 else 0) if l > 4 else B.wand(c, d, PZ, 'quader', [], ecke=0.)
            B.wand(c, d, PK, 'quader', [fe(l / 2, PZ + 1.2, 2.4, 5.6)] if l > 4 and st < 2 else [], z0=PZ, ecke=0.)
            if st < 2:
                for u in (.45, l - .45):
                    B.kasten(c, d, u - .45, u + .45, PZ, PK, 0., .32, 'stein', ohne='uo')
            oben(c, d, 4.8)
        k = (4, 2, 1)[st]
        y0, y1 = sorted((s * 50.2, s * 63.2))
        hr = lambda e, r: rundeck(-13.2 + e, 7.2 - e, y0 + e * .82, y1 - e * .82, r, k)
        haube(N, [(hr(0., 3.), PG + .3), (hr(0., 3.), PB + .8), (hr(.5, 2.8), PB + 3.2), (hr(1.7, 2.4), PB + 5.6), (hr(3.4, 1.8), PB + 7.3), (hr(4.9, 1.), PB + 8.)] if st < 2 else [(hr(0., 3.), PG + .3), (hr(.8, 2.8), PB + 3.2), (hr(4.9, 1.), PB + 8.)], 'schiefer', 'zink')
        if st < 2:
            haube(N, [(hr(4.5, 1.), PB + 7.8), (hr(4.5, 1.), PB + 8.4), (hr(5.1, .8), PB + 8.4)], 'zink')
            for x in (-6.8, .8):
                N.dreh([(.5, PB + 8.3), (.2, PB + 9.), (.45, PB + 9.6), (.12, PB + 10.4), (.3, PB + 10.9), (0, PB + 13.)], 'zink', n=8 if st == 0 else 4, mitte=(x, s * 56.7), zu=False)
        # schräge Flanke, runder Eckturm, halbe Rückseite
        c, d = seg((57.2, 41.05), (8.3, 61.5), s)
        seite(c, d, 9)
        m, r, nt = (63.9, s * 34.2), 7.3, (20, 12, 8)[st]
        t = [(m[0] + r * math.cos(2 * math.pi * i / nt), m[1] + r * math.sin(2 * math.pi * i / nt)) for i in range(nt)]
        for i in range(nt):
            c, d = t[i], t[(i + 1) % nt]
            l = math.dist(c, d)
            B.wand(c, d, PK, 'quader', [fe(l / 2, PZ + 1.4, 1.25, 5.2)] if st == 0 and i % 2 == 0 else [], ecke=0., sockel=False)
        N.dreh([(r, PZ - .4), (r + .28, PZ - .35), (r + .28, PZ), (r, PZ)], 'stein', n=nt, mitte=m, zu=False)
        N.dreh([(r, PK), (r + .1, PK + .8), (r + .9, PG - .7), (r + .9, PG), (r - .2, PG + .05), (r - .2, PB), (r - .6, PB)], 'stein', n=nt, mitte=m, zu=False)
        N.dreh([(r - .5, PG), (r - .5, PB + .6), (r - 1.1, PB + 2.6), (r - 2.8, PB + 4.6), (r - 5., PB + 5.7), (.5, PB + 6.2), (.3, PB + 7.4), (0, PB + 8.8)] if st < 2 else [(r - .5, PG), (r - 1., PB + 2.6), (0, PB + 6.5)], 'schiefer', n=nt, mitte=m, zu=False)
        c, d = seg((68.2, 0.), (68.2, 27.6), s)
        seite(c, d, 6)
        # flache Dächer mit gläsernem First über den vier Flügeln
        for ring in ([(-9.4, 12.4), (5., 12.4), (5., 49.), (-9.4, 49.)], [(6., 45.), (53., 26.5), (58., 38.), (9., 58.5)], [(50., 0.), (66.8, 0.), (66.8, 28.), (50., 28.)]):
            p = [(x, s * y) for x, y in ring][::s]
            cx, cy = sum(x for x, _ in p) / 4, sum(y for _, y in p) / 4
            zu = lambda f, g: [(cx + (x - cx) * (g if abs(x - cx) < 8 or len(ring) and ring[1][0] < 6 else f), cy + (y - cy) * f) for x, y in p]
            haube(N, [(p, PG + .3), (zu(.9, .6), PG + 2.6), (zu(.86, .5), PG + 3.4)], 'zink', 'glasdach')
        # Hofseite: einfache Wände, damit man von oben und von innen kein Loch sieht
        for p in ([(-9.4, 0.), (5., 0.), (5., 60.), (-9.4, 60.)], [(5., 26.), (36., 14.), (57., 41.), (5., 60.)], [(36., 14.), (49., 0.), (66.8, 0.), (66.8, 28.), (57., 41.)]):
            N.flaeche([(x, s * y, PG - .1) for x, y in p][::s], 'dach')
        for p, q in (((5., 26.), (5., 0.)), ((36., 14.), (5., 26.)), ((49., 0.), (36., 14.))):
            c, d = seg(p, q, s)
            B.wand(*((d, c)), PG, 'stein', [], ecke=0., sockel=False)
    N.flaeche([(5., -26., .1), (36., -14., .1), (49., 0., .1), (36., 14., .1), (5., 26., .1)], 'dach')
    # Portal: zwei Türme mit Doppelsäulen, dazwischen der große Bogen mit vertiefter Halbkuppel und goldenem Tor
    F, X, R, RI, ZB = -18.2, -15.2, 9., 6.5, 18.6
    for s in (-1, 1):
        y0, y1 = sorted((s * 6., s * 10.6))
        N.quader(F - .85, y0, U, -8., y1, PZ, 'quader', ohne='u')
        N.quader(F + .8, y0, PZ, -8., y1, PG, 'quader', ohne='uo')
        gebaelk(B, [(-8., y1), (F - .35, y1), (F - .35, y0), (-8., y0)], PG - 2.2, 2.6, .8, zu=False, zahn=False)
        N.flaeche([(F - .35, y0, PG + .4), (-8., y0, PG + .4), (-8., y1, PG + .4), (F - .35, y1, PG + .4)], 'stein')
        for y in (6.9, 9.6):
            saeule(B, F + .1, s * y, PZ, PG - 2.2 - PZ, .55, schlicht=st > 0)
        if st < 2:
            N.quader(F - .9, y0 + .1, PG + .4, F + 2.4, y1 - .1, PG + 1.5, 'stein', ohne='u')
            N.quader(F - 3.6, s * 8.4 - 1.5, U, F - .2, s * 8.4 + 1.5, 2.2, 'quader', ohne='u')  # Sockel der Gruppen neben der Treppe
    k = (28, 16, 10)[st]
    q = lambda r, i, x: (x, -r * math.cos(math.pi * i / k), ZB + r * math.sin(math.pi * i / k))
    for i in range(k):  # Bogenstirn in drei Stufen, Laibung, Rücken
        for r0, r1, x in ((RI, 7.3, F + .7), (7.3, 8.2, F + .35), (8.2, R, F)) if st == 0 else ((RI, R, F),):
            N.flaeche([q(r0, i + 1, x), q(r0, i, x), q(r1, i, x), q(r1, i + 1, x)], 'stein')
        for r, x0, x1 in ((7.3, F + .35, F + .7), (8.2, F, F + .35)) if st == 0 else ():
            N.flaeche([q(r, i, x0), q(r, i, x1), q(r, i + 1, x1), q(r, i + 1, x0)][::-1], 'stein')
        N.flaeche([q(RI, i, F + (.7 if st == 0 else 0)), q(RI, i, X), q(RI, i + 1, X), q(RI, i + 1, F + (.7 if st == 0 else 0))][::-1], 'stein')
        N.flaeche([q(R, i, F), q(R, i + 1, F), q(R, i + 1, -6.), q(R, i, -6.)][::-1], 'zink')
        N.flaeche([(X, 0., ZB), q(RI, i + 1, X), q(RI, i, X)][::-1], 'quader')
    for s in (-1, 1):  # unter dem Bogen: Seitenwände der Nische und Pfeiler unter der Bogenstirn
        N.flaeche([(F, s * RI, PG), (F, s * R, PG), (F, s * R, ZB), (F, s * RI, ZB)][::-s], 'stein')
        N.flaeche([(F + .8, s * 6.02, 3.9), (X, s * 6.02, 3.9), (X, s * 6.02, ZB), (F + .8, s * 6.02, ZB)][::s], 'quader')
    a, b = (X, 6.5), (X, -6.5)
    B.wand(a, b, ZB, 'quader', [rund(6.5, 4., 5.2, 7.4, fuell='dunkel', gewaende='stein', rahmen=.9, tief=.9)], z0=3.9, ecke=0.)
    if st < 2:  # vergoldetes Gitter im Tor, runder Aufsatz
        N.flaeche([(X + .3, 2.5, 4.), (X + .3, -2.5, 4.), (X + .3, -2.5, 11.4), (X + .3, 2.5, 11.4)], 'goldgitter', uv=[(0, 0), (5., 0), (5., 1), (0, 1)])
        for y0, y1, z0, z1 in ((-2.55, 2.55, 8.4, 8.8), (-2.55, 2.55, 11.2, 11.7), (-2.55, -2.2, 4., 11.4), (2.2, 2.55, 4., 11.4), (-.12, .12, 4., 8.4)):
            N.quader(X + .05, y0, z0, X + .3, y1, z1, 'gold', ohne='e')
    n = (14, 5, 2)[st]
    for i in range(n):  # Freitreppe, nach unten breiter
        t = i / n
        N.quader(-27.6 + 9.4 * t, -7.6 + 1.6 * t, U, X, 7.6 - 1.6 * t, 3.98 * (i + 1) / n, 'stein', ohne='ue')
    # Kuppel mit Rundfenstern, Rippen und Laterne
    m = (-4.6, 0.)
    N.dreh([(10.2, PG), (10.2, 21.6), (10.6, 21.8), (10.6, 22.4), (9.9, 22.5)], 'stein', n=(32, 18, 10)[st], mitte=m, zu=False)
    kuppel(B, m, halbkugel(9.8, 22.2, 11.4, 2.5, 10), 'schiefer', (32, 18, 10), rippen=12, breit=.8, dick=.3, rmat='zink')
    if st < 2:
        for i in range(12):  # Gauben
            w = 2 * math.pi * (i + .5) / 12
            x, y = m[0] + 9.1 * math.cos(w), m[1] + 9.1 * math.sin(w)
            j = N.marke()
            N.quader(x - .5, y - .75, 24.2, x + .8, y + .75, 26.2, 'zink', ohne='uw')
            N.flaeche([(x + .82, y - .45, 24.6), (x + .82, y + .45, 24.6), (x + .82, y + .45, 25.8), (x + .82, y - .45, 25.8)], 'dunkel')
            N.drehe(math.degrees(w), um=(x, y), ab=j)
    N.dreh([(2.7, 33.), (3., 33.4), (3., 34.), (1.4, 34.05), (1.4, 36.8), (2.3, 37.), (2.3, 37.5), (1.5, 38.3), (1.1, 39.2), (.4, 39.6), (.5, 40.2), (.12, 40.6), (0, 42.6)] if st < 2 else [(2.6, 33.), (2.2, 37.5), (0, 42.)], 'zink', n=(16, 10, 6)[st], mitte=m, zu=False)
    if st == 0:
        for i in range(8):
            w = 2 * math.pi * i / 8
            N.dreh([(.22, 34.), (.16, 34.4), (.16, 36.6), (.26, 37.)], 'zink', n=5, mitte=(m[0] + 2.05 * math.cos(w), m[1] + 2.05 * math.sin(w)), zu=False)
    return N


def petit_palais(lib, aus):
    NORD = 4.35
    LAT, LON = versetzt(48.86606, 2.3146, NORD, 0., -1.95)
    M = Mal('petit-palais', lib, aus, name='Petit Palais', gross=2.8, atlas=(2048, 1024, 512), orm=True, glatt=32.)
    kalk(M)
    docken(M, hell=.52, farbe=(1.13, 1., .79))
    M.foto('schiefer', 'roof_slates_02', 2.4, einfarbig=True, streu=True, hell=.16, farbe=(.93, 1., 1.12), schmutz=.35, var=.12, streifen=.3, kante=0)
    M.farbton('zink', (.255, .285, .30), rau=.5, schmutz=.4, var=.14, streifen=.4, kante=0, dichte=.6)
    M.farbton('glasdach', (.16, .19, .21), rau=.2, schmutz=.3, var=.14, streifen=.2, kante=0, dichte=.4)
    M.farbton('gold', (.62, .40, .105), rau=.35, schmutz=.3, var=.1, streifen=.15, kante=0, glanz=1., dichte=1.)
    M.farbton('goldgitter', (.60, .39, .10), rau=.35, schmutz=.25, var=.1, streifen=0, kante=0, glanz=1., dichte=.6)
    M.farbton('gitter', (.02, .022, .022), rau=.6, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.4)
    for n, g in (('goldgitter', (3, .42, .10, 0.)), ('gitter', (3, .3, .07, 0.))):
        M.mats[n]['gitter'] = list(g)
    for st in (0, 1, 2):
        N, F = petitform(M, 'petit%d' % st, st), Figuren(M, 'stein', (420, 90, 0))
        for s in (-1, 1):
            for x, y, z, h, b in ((-18.4, 8.4, PG + 1.4, 5.4, 1.6), (-17.6, 7.2, PG + 1.4, 4., 1.2), (-17.6, 9.6, PG + 1.4, 4., 1.2), (-20.3, 8., 2.2, 3.6, 1.4), (-20., 9.2, 2.2, 3., 1.3)):
                F.figur(x, s * y, z, h, -90. + s * 12, b)
        for i, y in enumerate((-3.6, -2.2, -.8, .8, 2.2, 3.6)):  # Giebelgruppe über dem Tor
            F.figur(-15.6, y, 13.2 + 2.2 * (1 - (y / 4.2) ** 2), 3., -90. + y * 6, 1.4)
        M.stufe(st, [N, F.netz(st)])
    w = welt(LAT, LON, NORD)
    um = [(-19.5, -11.), (-19.5, 11.), (-13., 12.), (-13., 48.), (-16., 49.), (-16., 61.), (-7., 65.5), (4., 65.), (9., 62.5), (58., 42.), (66., 42.), (72., 35.), (69., 27.), (69., -27.), (72., -35.), (66., -42.), (58., -42.), (9., -62.5), (4., -65.), (-7., -65.5), (-16., -61.), (-16., -49.), (-13., -48.), (-13., -12.)]
    M.fertig(LAT, LON, NORD, wikidata='Q820892', name_lokal='Petit Palais', deckt=['petit-palais'], sicht=2200, hoehe=38.7, grund=[w(*p) for p in um], eben=dict(ring=[w(*p) for p in um], hoehe=38.6, rand=6., saum=25.))


# ---------- Palais de Chaillot ----------
# Gemessen in den Achsen des Modells, y zeigt vom Fluss weg (Nordwest), x = 0 ist die Achse zum Eiffelturm. Beide Hälften sind gespiegelt gebaut, z 0 ist die Aussichtsplatte
CB, CV, CA, CU = 15.4, 21.4, 24.2, -11.5  # Flügel und Seiten, Vorbau, Aufsatz, Unterkante
C_INNEN = [(69.7, 17.9), (78.7, 18.4), (91.4, 17.5), (107., 15.5), (122.2, 12.2), (139.2, 6.6), (152.5, .6), (162.6, -6.2), (169.6, -13.4), (174.7, -21.5), (177.3, -29.2), (178.9, -38.4), (179.2, -47.6), (178.8, -52.3)]
C_AUSSEN = [(207., -32.7), (204.3, -19.3), (199.2, -6.9), (192., 4.3), (182.9, 13.6), (172.4, 21.5), (157.4, 29.6), (138.2, 37.1), (121.1, 41.5), (100., 44.3), (70., 47.)]


def chaillotform(M, name, st):
    B = Bau(M, name, st, hoch=1.)
    N = B.N
    seg = lambda p, q, s: (p, q) if s > 0 else ((-q[0], q[1]), (-p[0], p[1]))
    fen = lambda u, z, b, h: eckig(u, z, b, h, rahmen=.1, tief=.6, sprosse='bronze')

    def zug(a, b, z0, z1, n, fz=2.2, fh=None, breit=.62):
        """Wandstück mit n schmalen hohen Fenstern zwischen glatten Pfeilern, darüber glatter Fries und Deckplatte"""
        L = math.dist(a, b)
        w, h = L / max(1, n), fh or z1 - fz - 3.4
        if n and st < 2:
            front(B, a, b, z0, z1, 'quader', n, lambda i, u: fen(u, fz, w * breit, h), pfeiler=w * .26, vor=.75, ez=fz + h + .7, pmat='stein', offen=True, sockel=False)
        else:
            B.wand(a, b, z1, 'quader', [], z0=z0, ecke=0., sockel=False)
            for i in range(n):  # ferne Stufe: dunkle Felder statt Öffnungen
                P, u = B.lage(a, b), (i + .5) * w
                N.flaeche([P(u - w * breit / 2, fz, .06), P(u + w * breit / 2, fz, .06), P(u + w * breit / 2, fz + h, .06), P(u - w * breit / 2, fz + h, .06)], 'glas')
        if st < 2:
            B.kasten(a, b, 0, L, z1 - 1.0, z1 - .1, 0., .45, 'stein')
            if n:
                B.kasten(a, b, 0, L, fz + h + .7, fz + h + 1.2, 0., .85, 'stein')

    for s in (-1, 1):
        m = lambda pts: [(s * x, y) for x, y in pts][::s]
        # geschwungener Flügel: zum Garten hin Pfeiler und hohe Fenster, hinten glatt
        for a, b in zip(C_INNEN, C_INNEN[1:]):
            zug(*seg(a, b, s), CU, CB, max(1, round(math.dist(a, b) / 4.6)))
        for a, b in zip(C_AUSSEN, C_AUSSEN[1:]):
            zug(*seg(a, b, s), -4., CB, max(1, round(math.dist(a, b) / 4.6)) if st < 2 else 0, 5., 6.5, .45)
        k = len(C_INNEN)
        for i in range(k - 1):  # Dach mit Oberlicht in der Mitte
            t = lambda j: C_AUSSEN[::-1][min(len(C_AUSSEN) - 1, round(j * (len(C_AUSSEN) - 1) / (k - 1)))]
            p, q, r, o = C_INNEN[i], C_INNEN[i + 1], t(i + 1), t(i)
            f = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            N.flaeche([(s * x, y, CB - .1) for x, y in ([p, q, r, o] if r != o else [p, q, r])][::s], 'dach')
            if st < 2:
                g = [f(p, o, .35), f(q, r, .35), f(q, r, .62), f(p, o, .62)]
                h = [f(p, o, .44), f(q, r, .44), f(q, r, .53), f(p, o, .53)]
                for u, v in ((0, 1), (2, 3)):
                    N.flaeche([(s * x, y, z) for (x, y), z in ((g[u], CB - .1), (g[v], CB - .1), (h[v], CB + 1.5), (h[u], CB + 1.5))][::s], 'glas')
                N.flaeche([(s * x, y, CB + 1.5) for x, y in h][::s], 'dach')
        # Kopfbau am Ende
        kopf = [(178.8, -52.3), (178.8, -59.7), (214., -59.7), (214., -32.7), (207., -32.7)]
        for (a, b), n in zip(zip(kopf, kopf[1:]), (1, 7, 5, 1)):
            zug(*seg(a, b, s), CU, 17.6, n, 2.2, 10.8)
        for a, b in (((207., -32.7), (178.8, -32.7)), ((178.8, -32.7), (178.8, -52.3))):
            B.wand(*seg(a, b, s), 17.6, 'quader', [], z0=CB - .5, ecke=0., sockel=False)
        N.flaeche([(x, y, 17.5) for x, y in m([(178.8, -59.7), (214., -59.7), (214., -32.7), (178.8, -32.7)])], 'dach')
        N.quader(min(s * 185., s * 208.), -55., 17.4, max(s * 185., s * 208.), -37.5, 20.4, 'quader', ohne='u')
        # Seitenbau am Platz: Pfeilerreihe zur Aussichtsplatte
        for a, b, n in (((28., 62.), (28., 17.4), 9), ((28., 17.4), (35.2, 17.4), 1), ((35.2, 17.4), (35.2, 11.7), 0), ((35.2, 11.7), (39., 11.7), 0), ((59.4, 12.), (63.2, 12.), 0), ((63.2, 12.), (63.2, 17.7), 0), ((63.2, 17.7), (69.7, 17.9), 1)):
            zug(*seg(a, b, s), CU if b[1] < 17 else -3., CB, n, 2.2, 9.6)
        rueck = [(70., 47.), (70., 62.5), (62.6, 62.5), (62.6, 69.), (38.3, 69.), (34.4, 62.), (28., 62.)]
        for a, b in zip(rueck, rueck[1:]):
            zug(*seg(a, b, s), -4., CB, 0)
        N.flaeche([(x, y, CB - .1) for x, y in m([(28., 17.4), (35.2, 11.7), (63.2, 12.), (69.7, 17.9), (70., 62.5), (62.6, 69.), (38.3, 69.), (28., 62.)])], 'dach')
        # Vorbau mit eingeschwungener Stirn und großem Fenster, dahinter der erhöhte Mittelteil mit Oberlicht
        nb = (9, 5, 3)[st]
        bogen = [(41.3 + 16. * i / nb, 9.7 + 4.1 * math.sin(math.pi * i / nb)) for i in range(nb + 1)]
        stirn = [(39., 64.), (39., 12.), (39., 9.6), *bogen, (59.4, 9.7), (59.4, 12.), (59.4, 64.)]
        for a, b in zip(stirn, stirn[1:] + stirn[:1]):
            B.wand(*seg(a, b, s), CV, 'stein', [], z0=CU if a[1] < 20 and b[1] < 20 else CB - .4, ecke=0., sockel=False)
        N.flaeche([(x, y, CV - .1) for x, y in m(stirn)], 'dach')
        if st < 2:
            B.profil([(x, y) for x, y in m(stirn)], [(0, CV - .9), (.4, CV - .75), (.4, CV), (-.4, CV + .02)], 'stein', False)
        for a, b, z in ((-4.1, 4.1, 0),):  # Fenster liegt vor der Rundung: Rahmen und dunkles Glas mit Stäben
            x0, x1, y = 49.3 + a, 49.3 + b, 13.1
            p, q = seg((x0, y), (x1, y), s)
            P = B.lage(p, q)
            L = math.dist(p, q)
            N.flaeche([P(0, .4, .35), P(L, .4, .35), P(L, 16.4, .35), P(0, 16.4, .35)], 'glas')
            if st < 2:
                for i in range(6):
                    B.kasten(p, q, L * i / 5 - .11, L * i / 5 + .11, .4, 16.4, .3, .62, 'bronze', ohne='uo')
                for z0 in (4.4, 8.4, 12.4):
                    B.kasten(p, q, 0, L, z0 - .12, z0 + .12, .3, .55, 'bronze', ohne='lr')
            for u in (-1.3, L + .1):
                B.kasten(p, q, u, u + 1.2, CU, 17.6, -1., 1.1, 'stein', ohne='u')
            B.kasten(p, q, -1.3, L + 1.3, 16.4, 17.6, -1., 1.1, 'stein', ohne='')
        N.quader(min(s * 41.5, s * 57.), 15.5, CV - .2, max(s * 41.5, s * 57.), 60., CA, 'quader', ohne='u')
        N.quader(min(s * 44., s * 54.5), 20., CA - .1, max(s * 44., s * 54.5), 56., CA + .9, 'glas', ohne='u')
        # Seitliche Freitreppen neben der Platte
        for i in range((12, 6, 3)[st]):
            k = (12, 6, 3)[st]
            N.quader(min(s * 43., s * 52.), -31. - 24. * (i + 1) / k, CU, max(s * 43., s * 52.), -31. - 24. * i / k, -10.4 * (i + .5) / k, 'stein', ohne='un')
        N.quader(min(s * 52., s * 53.2), -55., CU, max(s * 52., s * 53.2), -31., .9, 'quader', ohne='u')
    # Aussichtsplatte mit Theaterfront zum Garten
    N.flaeche([(-28., 62., .12), (-28., -31., .12), (28., -31., .12), (28., 62., .12)], 'platte')
    for s in (-1, 1):
        N.flaeche([(x, y, .12) for x, y in ([(28., -31.), (52., -31.), (52., 12.), (28., 17.4)] if s > 0 else [(-28., 17.4), (-52., 12.), (-52., -31.), (-28., -31.)])], 'platte')
    front(B, (-43., -31.), (43., -31.), CU, 1.1, 'quader', 17, lambda i, u: eckig(u, -9.8, 3.1, 6.4, rahmen=.3, tief=1.1, sprosse='gold') if 2 <= i <= 14 and st < 2 else None, pfeiler=1.1, vor=.4, ez=-2.6, pmat='stein', offen=True, sockel=False)
    if st < 2:
        B.kasten((-43., -31.), (43., -31.), 0, 86., -.3, 1.1, -.5, .5, 'stein', ohne='')
    N.quader(-43., -56., CU, 43., -31., -10.2, 'platte', ohne='un')
    return N


def chaillot(lib, aus):
    NORD, Z0 = 315., 64.5
    LAT, LON = versetzt(48.8622, 2.2886, NORD, -12.8, 0.)
    M = Mal('palais-de-chaillot', lib, aus, name='Palais de Chaillot', gross=5., atlas=(2048, 1024, 512), orm=False, glatt=32.)
    kalk(M)
    M.farbton('platte', (.50, .47, .42), rau=.8, schmutz=.4, var=.14, streifen=0, kante=0, dichte=.3)
    M.farbton('gold', (.46, .31, .10), rau=.45, schmutz=.35, var=.1, streifen=.15, kante=0, glanz=.8, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, [chaillotform(M, 'chaillot%d' % st, st)])
    w = welt(LAT, LON, NORD)
    r = lambda pts: [w(*p) for p in pts]
    halb = lambda s: [(s * x, y) for x, y in C_INNEN + [(178.8, -59.7), (214., -59.7), (214., -32.7)] + C_AUSSEN][::s]
    platz = [(-70., -31.), (70., -31.), (70., 70.), (-70., 70.)]
    M.fertig(LAT, LON, NORD, wikidata='Q13360213', name_lokal='Palais de Chaillot', deckt=['palais-de-chaillot', 'theatre-national-de-chaillot'], sicht=2600, hoehe=Z0,
             grund=r([(-216., -61.), (-178., -61.), (-178., -40.), (-120., 10.), (-53., 8.), (-53., -56.), (53., -56.), (53., 8.), (120., 10.), (178., -40.), (178., -61.), (216., -61.), (214., -30.), (190., 10.), (150., 36.), (72., 50.), (72., 71.), (-72., 71.), (-72., 50.), (-150., 36.), (-190., 10.), (-214., -30.)]),
             eben=[dict(ring=r(platz), hoehe=Z0, rand=.5, saum=20.), dict(ring=r(halb(1)), hoehe=Z0 - .3, rand=2., saum=24.), dict(ring=r(halb(-1)), hoehe=Z0 - .3, rand=2., saum=24.),
                   dict(ring=r([(-53., -56.), (53., -56.), (53., -31.5), (-53., -31.5)]), hoehe=Z0 - 10.4, rand=.5, saum=26.)])


ALLE = {'petit_palais': petit_palais, 'chaillot': chaillot}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2:] or ALLE:
        ALLE[w_](a[0], a[1])
