# Bautypen Kirchen, zweiter Teil: kirche_kolonial (Lateinamerika, Spanien, Portugal), kirche_england (Britische Inseln), kirche_nordamerika (weiße Holzkirche),
# kirche_backstein (Nordsee, Niederlande, Ostsee), kirche_modern (schlichte neue Kirche in Ostasien und Afrika). Baukasten, Achsen und Werkstoffe aus typ_kirchen.py
# Aufruf: blender -b --factory-startup -P typ_kirchen2.py -- <Texturensammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from typ_kirchen import MOENCH, SCHIEFER, UNTEN, Bau, backe, kreis, rund, schluss, stoffe, tuer  # noqa: E402
from typ_kathedrale import fiale, spitz  # noqa: E402


def recht(u, z, b, h, fuell='glas', gewaende='stein', rahmen=.16, **kw):
    """Rechteckige Öffnung"""
    return {**dict(u=u, z=z, b=b, h=h, bogen='recht', fuell=fuell, gewaende=gewaende, rahmen=rahmen, tief=.3), **kw}


def quadrat(cx, cy, r):
    return [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]


def saeule(B, x, y, z0, z1, r, mat='stein', n=10):
    """Säule mit Fuß und Kapitell"""
    if B.st == 2:
        return
    B.N.dreh([(r * 1.35, z0), (r * 1.35, z0 + r * .5), (r, z0 + r * .9), (r * .86, z1 - r * 1.3), (r * 1.3, z1 - r * .5), (r * 1.3, z1)], mat, n=n if B.st == 0 else 6, mitte=(x, y), zu=False)


# ---------- Lateinamerika, Spanien, Portugal: Fassade mit zwei Glockentürmen, Kuppel über der Vierung ----------
def kolonial(M, name, st):
    B = Bau(M, name, st, hoch=.8)
    N = B.N
    Y0, Y1, BA, BM, TS, TO, TR, FI = -19., 9., 7.4, 4.9, 7.4, 8.9, 11.6, 13.9
    T, TX, ty = 2.35, 6.1, Y0 + 2.35
    # Mitte der Fassade: Portal zwischen Säulen, Fenster, geschweifter Giebel
    xi = TX - T
    a, b = (-xi, Y0 + .35), (xi, Y0 + .35)
    B.wand(a, b, 13.2, 'putz', [tuer(xi, 2.3, 2.9, rahmen=.4, tief=.7), recht(xi, 7.6, 1.5, 2.2, rahmen=.28, eisen='blei')], lai='stein')
    if st < 2:
        P = B.lage(a, b)
        for v0, v1, z0, z1 in ((0., .62, 5.35, 5.85), (0., .72, 5.85, 6.1), (0., .3, 10.5, 10.75), (0., .5, 12.9, 13.2)):  # Gebälk und Gurte
            B.kasten(a, b, .25 if v1 > .55 else 0, 2 * xi - (.25 if v1 > .55 else 0), z0, z1, v0, v1, 'stein')
        for s in (-1, 1):
            for u in (1.95, 2.75):
                B.kasten(a, b, xi + s * u - .34, xi + s * u + .34, .0, 1.1, 0., .66, 'stein', ohne='u')
                saeule(B, s * u, Y0 + .02, 1.1, 5.35, .24)
            saeule(B, s * 1.75, Y0 + .1, 6.1, 10.5, .19)
        # geschweifter Giebel: Bogen in der Mitte, Voluten zu den Türmen
        k = [(-xi, 13.2), (-xi, 13.7), (-2.5, 13.9), (-1.9, 14.5), (-1.55, 15.3)] + [(-1.55 * math.cos(math.pi * i / 6), 15.3 + 1.35 * math.sin(math.pi * i / 6)) for i in range(1, 6)] + [(1.55, 15.3), (1.9, 14.5), (2.5, 13.9), (xi, 13.7), (xi, 13.2)]
        N.flaeche([P(xi + u, z, 0) for u, z in k[::-1]], 'putz')
        N.flaeche([P(xi + u, z, -.6) for u, z in k], 'putz')
        for (ua, za), (ub, zb) in zip(k[1:], k[2:-1]):  # Abdeckung aus Stein, steht etwas vor
            N.flaeche([P(xi + ua, za, .16), P(xi + ub, zb, .16), P(xi + ub, zb + .22, .16), P(xi + ua, za + .22, .16)], 'stein')
            N.flaeche([P(xi + ua, za + .22, .16), P(xi + ub, zb + .22, .16), P(xi + ub, zb + .22, -.7), P(xi + ua, za + .22, -.7)], 'stein')
            N.flaeche([P(xi + ub, zb, -.7), P(xi + ua, za, -.7), P(xi + ua, za + .22, -.7), P(xi + ub, zb + .22, -.7)], 'stein')
            N.flaeche([P(xi + ub, zb, .16), P(xi + ua, za, .16), P(xi + ua, za, 0), P(xi + ub, zb, 0)], 'stein')
        B.kreuz(0, Y0 + .65, 16.8, 1.5, 'blei', .14)
    # Türme: glatter Schaft, Glockengeschoss mit Bögen, Kuppel mit Laterne
    for s in (-1, 1):
        q = quadrat(s * TX, ty, T)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            vorn, aussen = i == 0, i == (1 if s > 0 else 3)
            B.wand(a, b, 13.2, 'putz', [recht(T, 3.6, .8, 1.3, rahmen=.18), recht(T, 8.6, .8, 1.2, rahmen=.18)] if vorn or aussen else [], z0=None if vorn or aussen else 6.5 if i == 2 else 11., ecke=.05)
            B.wand(a, b, 18.2, 'putz', [rund(T, 14.2, 1.45, 1.75, fuell='dunkel', rahmen=.2, tief=.7)], z0=13.2, lai='putz')
            for u in (.34, 2 * T - .34) if st < 2 else ():
                if vorn or aussen:
                    B.kasten(a, b, u - .34, u + .34, B.hoch, 12.85, 0., .14, 'stein', ohne='uo')
                B.kasten(a, b, u - .3, u + .3, 13.6, 17.8, 0., .16, 'stein', ohne='uo')
            if st == 0:  # Glocke im Bogen, davor die Brüstung
                m = B.lage(a, b)(T, 0, -.3)
                N.dreh([(.42, 14.75), (.36, 14.9), (.26, 15.4), (.2, 15.7), (0, 15.8)], 'blei', n=8, mitte=m[:2], zu=False)
                B.kasten(a, b, T - .72, T + .72, 14.2, 14.75, -.2, .05, 'stein', ohne='ulr')
        for z, v, h in ((12.95, .38, .5), (17.95, .42, .55)):
            B.gesims(q, z, 'stein', v, h)
        N.flaeche([(x, y, 18.35) for x, y in q], 'putz')
        k = [(2.05, 18.3), (2.05, 18.75), (1.98, 19.3), (1.7, 20.05), (1.2, 20.7), (.6, 21.05), (.5, 21.1)]
        N.dreh(k if st < 2 else [(2.05, 18.3), (2., 19.3), (1.2, 20.7), (0, 22.6)], 'kuppel', n=(16, 12, 8)[st], mitte=(s * TX, ty), zu=False)
        if st < 2:
            N.dreh([(.5, 21.), (.5, 21.9), (.68, 21.95), (.6, 22.15), (.25, 22.6), (0, 22.75)], 'stein', n=8, mitte=(s * TX, ty), zu=False)
            for x, y in quadrat(s * TX, ty, T - .3):  # Vasen auf den Ecken
                N.dreh([(.17, 18.4), (.11, 18.65), (.24, 18.95), (.18, 19.25), (0, 19.5)], 'stein', n=6, mitte=(x, y), zu=False)
        B.kreuz(s * TX, ty, 22.8, 1.2, 'blei', .1)
        N.flaeche([(s * xi, Y0, UNTEN), (s * xi, Y0 + .37, UNTEN), (s * xi, Y0 + .37, 11.), (s * xi, Y0, 11.)][::-s], 'putz')  # Innenseite neben der Fassade
        N.flaeche([(s * (BA - .05), Y0 + 2 * T, UNTEN), (s * (TX + T), Y0 + 2 * T, UNTEN), (s * (TX + T), Y0 + 2 * T, 6.5), (s * (BA - .05), Y0 + 2 * T, 6.5)][::-s], 'putz')  # Rückseite neben den Kapellen
    # Schiff mit Kapellenreihen
    ya, ys = Y0 + 2 * T, [-11.4, -7., -2.6, 1.8]
    for s in (1, -1):
        W = lambda x, y0, y1: ((s * x, y0), (s * x, y1)) if s > 0 else ((s * x, y1), (s * x, y0))
        U = lambda y, y0, y1: y - y0 if s > 0 else y1 - y
        w = W(BA, ya, 4.)
        B.wand(*w, TS, 'putz', [tuer(U(y, ya, 4.), 1.4, 1.9, rahmen=.24, tief=.4) if y == ys[1] else recht(U(y, ya, 4.), 3.6, 1.0, 1.7, rahmen=.18) for y in ys], lai='stein', stufen=True)
        for y in (-13.6, -9.2, -4.8, -.4, 3.65) if st < 2 else ():  # breite Wandpfeiler
            B.kasten(*w, U(y, ya, 4.) - .35, U(y, ya, 4.) + .35, UNTEN, TS - .7, 0., .5, 'putz', ohne='u', fase=.5)
        B.gesims(w, TS - .32, 'stein', .2, .3, zu=False)
        w = W(BM, ya, 4.)
        B.wand(*w, TR, 'putz', [recht(U(y, ya, 4.), 9.5, 1.1, 1.1, rahmen=.15) for y in ys], z0=TO - .3, lai='putz')
        B.gesims(w, TR - .32, 'stein', .2, .3, zu=False)
        k = (TO - TS) / (BA - BM)
        p = [(s * (BA + .35), ya, TS - .35 * k), (s * (BA + .35), 4., TS - .35 * k), (s * BM, 4., TO), (s * BM, ya, TO)]
        B.dach(p[::s], (0,) if s > 0 else (2,), d=.14)
    B.sattel(BM, Y0 + .9, 4.2, TR, FI, .35, 0.)
    # Querhaus, Kuppel auf achteckigem Tambour, gerader Chor
    ym, bq, QX = 8.3, 4.3, 8.3
    for s in (1, -1):
        a, b = ((s * QX, ym - bq), (s * QX, ym + bq)) if s > 0 else ((s * QX, ym + bq), (s * QX, ym - bq))
        B.wand(a, b, TR, 'putz', [recht(bq, 7.2, 1.4, 2.1, rahmen=.22)], lai='stein', giebel=FI - TR)
        for u in (.35, 2 * bq - .35) if st < 2 else ():
            B.kasten(a, b, u - .35, u + .35, B.hoch, TR - .1, 0., .12, 'stein', ohne='uo')
        for y, o in ((ym - bq, -1), (ym + bq, 1)):
            e, f = ((s * BM, y), (s * QX, y)) if s * o < 0 else ((s * QX, y), (s * BM, y))
            B.wand(e, f, TR, 'putz')
            dz = .35 * (FI - TR) / bq
            d = [(s * (QX + .3), y + o * .35, TR - dz), (0, y + o * .35, TR - dz), (0, ym, FI), (s * (QX + .3), ym, FI)]
            B.dach(d if s * o > 0 else d[::-1], (0, 3) if s * o > 0 else (2, 3), d=.14)
    Y2 = ym + bq + 5.4
    for a, b, l in (((BM, ym + bq), (BM, Y2), [recht(2.7, 7.2, 1.1, 1.6)]), ((BM, Y2), (-BM, Y2), []), ((-BM, Y2), (-BM, ym + bq), [recht(2.7, 7.2, 1.1, 1.6)])):
        B.wand(a, b, TR, 'putz', l, **({} if l else {'giebel': FI - TR}))
    B.sattel(BM, ym + bq - .5, Y2, TR, FI, .35, .25)
    c, r8 = (0., ym), 3.95
    o8 = B.ringn(r8, c)
    for i in range(8):
        a, b = o8[i], o8[(i + 1) % 8]
        B.wand(a, b, 16.6, 'putz', [rund(math.dist(a, b) / 2, 14.3, 1.0, 1.0, rahmen=.17)], z0=11., lai='putz')
        if st < 2:
            B.kasten(a, b, -.16, .26, 13.6, 16.3, 0., .13, 'stein', ohne='uo')
            B.kasten(a, b, math.dist(a, b) - .26, math.dist(a, b) + .16, 13.6, 16.3, 0., .13, 'stein', ohne='uo')
    B.gesims(o8, 16.4, 'stein', .35, .5)
    k = [(3.95, 16.8), (3.98, 17.5), (3.75, 18.6), (3.2, 19.7), (2.3, 20.7), (1.2, 21.35), (.8, 21.5)]
    N.dreh(k if st < 2 else [(3.95, 16.8), (3.75, 18.6), (2.3, 20.7), (0, 23.6)], 'kuppel', n=(24, 16, 8)[st], mitte=c, zu=False)
    if st < 2:
        N.dreh([(.75, 21.3), (.75, 23.), (1.0, 23.1), (.85, 23.4), (.4, 24.), (0, 24.2)], 'stein', n=8, mitte=c, zu=False)
        for i in range(8) if st == 0 else ():
            a, b = B.ringn(.75, c)[i], B.ringn(.75, c)[(i + 1) % 8]
            B.kasten(a, b, .18, math.dist(a, b) - .18, 21.75, 22.8, 0., .03, 'dunkel', ohne='oulr')
    B.kreuz(0, ym, 24.2, 1.6, 'blei', .14)
    N.quader(-6.8, Y0 - 1.3, UNTEN, 6.8, Y0 + .4, .1, 'stein', ohne='un')
    N.schiebe(0., -(Y0 + Y2) / 2)
    return N


# ---------- Britische Inseln: Dorfkirche mit zinnengekröntem Westturm ----------
def zinnen(B, x0, y0, x1, y1, z, h=.75, mat='stein'):
    """Zinnenkranz über einem Rechteck, z Oberkante der Mauer"""
    if B.st:
        return
    N, d = B.N, .32
    for c0, c1, quer in ((x0, x1, True), (y0, y1, False)):
        n = max(2, round((c1 - c0) / 1.7))
        w = (c1 - c0) / (2 * n - 1)
        for i in range(n):
            a, b = c0 + 2 * i * w, c0 + (2 * i + 1) * w
            for e, f in ((y0, y0 + d), (y1 - d, y1)) if quer else ((x0, x0 + d), (x1 - d, x1)):
                N.quader(*((a, e, z, b, f, z + h) if quer else (e, a, z, f, b, z + h)), mat, ohne='u')


def england(M, name, st):
    B = Bau(M, name, st, hoch=.7)
    N = B.N
    BM, BA, Y0, Y1, TS, TO, TR, FI = 3.8, 7.4, -10., 8., 4.4, 5.6, 7.6, 11.4
    fe = lambda u, z=1.7, b=1.6, h=.95, **k: spitz(u, z, b, h, rahmen=.18, tief=.42, **k)
    ys = [-7.75, -3.25, 1.25, 5.75]
    for s in (1, -1):
        W = lambda x: ((s * x, Y0), (s * x, Y1)) if s > 0 else ((s * x, Y1), (s * x, Y0))
        U = lambda y: y - Y0 if s > 0 else Y1 - y
        w = W(BA)
        B.wand(*w, TS, 'mauer', [fe(U(y)) for y in ys if not (s > 0 and y == ys[0])])
        for y in (Y0 + .4, -5.5, -1., 3.5, Y1 - .4) if st < 2 else ():
            for z0, z1, v, f in ((UNTEN, 2.2, .85, .4), (2.2, 3.6, .5, .4)):
                B.kasten(*w, U(y) - .28, U(y) + .28, z0, z1, 0., v, 'stein', ohne='u', fase=f)
        B.wand(*W(BM), TR, 'mauer', [recht(U(y), 6.05, 1.3, .75, rahmen=.13) for y in ys], z0=TO - .3)
        k = (TO - TS) / (BA - BM)
        p = [(s * (BA + .3), Y0 - .1, TS - .3 * k), (s * (BA + .3), Y1 + .1, TS - .3 * k), (s * BM, Y1 + .1, TO), (s * BM, Y0 - .1, TO)]
        B.dach(p[::s], (0, 1, 3) if s > 0 else (1, 2, 3), d=.12)
        for y, o in ((Y0, -1), (Y1, 1)):
            e, f = ((s * BM, y), (s * BA, y)) if s * o < 0 else ((s * BA, y), (s * BM, y))
            B.wand(e, f, TS, 'mauer', [fe((BA - BM) / 2, 1.7, 1.3, 1.1)])
            N.flaeche([(*e, TS), (*f, TS), (s * BM, y, TO)], 'mauer')
    B.sattel(BM, Y0, Y1, TR, FI, .3, .1)
    B.wand((-BM, Y0), (BM, Y0), TR, 'mauer', z0=2., giebel=FI - TR - .08)
    B.wand((BM, Y1), (-BM, Y1), TR, 'mauer', z0=4., giebel=FI - TR - .08)
    for s in (1, -1):  # Streifen neben Turm und Chor bis zum Boden
        for y, o, x, z in ((Y0, -1, 2.8, 2.), (Y1, 1, 3.05, 4.)):
            N.flaeche([(s * x, y, UNTEN), (s * BM, y, UNTEN), (s * BM, y, z), (s * x, y, z)][::-s * o], 'mauer')
    # Chor: niedriger, mit großem Ostfenster
    BC, Y2, TC, FC = 3.1, Y1 + 9., 5.2, 8.7
    for a, b, l in (((BC, Y1), (BC, Y2), [fe(2.4, 1.8, 1.2, 1.5), fe(6.4, 1.8, 1.2, 1.5)]), ((BC, Y2), (-BC, Y2), [spitz(BC, 2.1, 2.8, 2.1, rahmen=.24, tief=.45, eisen='blei')]), ((-BC, Y2), (-BC, Y1), [fe(2.6, 1.8, 1.2, 1.5), fe(6.6, 1.8, 1.2, 1.5)])):
        B.wand(a, b, TC, 'mauer', l, **({'giebel': FC - TC - .08} if a[1] == b[1] else {}))
    B.sattel(BC, Y1, Y2, TC, FC, .3, .1)
    if st == 0:
        B.kreuz(0, Y2 + .05, FC + .1, 1., 'stein', 0)
    # Turm mit Eckstreben, Schallfenstern, Zinnen und Ecktürmchen
    T, cy, HT = 2.9, Y0 - 2.9, 19.5
    q = quadrat(0, cy, T)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        ls = [] if i == 2 else [dict(u=T, z=.1, b=1.7, h=2., bogen='spitz', fuell='holz', sprosse='laden', gewaende='stein', rahmen=.32, tief=.6), fe(T, 6.2, 1.7, 1.9)] if i == 0 else [dict(u=T, z=7.2, b=.5, h=1.1, bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.14, tief=.4)]
        B.wand(a, b, 12.4, 'mauer', ls, z0=5. if i == 2 else None, stufen=True)
        B.wand(a, b, HT, 'mauer', [dict(u=T, z=13.6, b=1.6, h=2.5, bogen='spitz', fuell='laden', lamellen='holz', schritt=.4, masswerk='stein', gewaende='stein', rahmen=.2, tief=.5)], z0=12.4)
        for u in (.45, 2 * T - .45) if st < 2 else ():
            for z0, z1, v, f in ((UNTEN, 5., 1.05, .6), (5., 11.6, .72, .5), (12.55, 17., .4, .4)):
                if i != 2 or z0 > 11:
                    B.kasten(a, b, u - .36, u + .36, z0, z1, 0., v, 'stein', ohne='u', fase=f)
    for z in (12.2, HT - .45):
        B.gesims(q, z, 'stein', .18, .4)
    N.flaeche([(x, y, HT - .1) for x, y in q], 'blei')
    if st == 0:  # Brüstung hinter dem Zinnenkranz geschlossen
        for x0, y0, x1, y1 in ((-T, cy - T, T, cy - T + .32), (-T, cy + T - .32, T, cy + T), (-T, cy - T, -T + .32, cy + T), (T - .32, cy - T, T, cy + T)):
            N.quader(x0, y0, HT - .1, x1, y1, HT + .55, 'stein', ohne='u')
    zinnen(B, -T, cy - T, T, cy + T, HT + .55)
    for x, y in q:
        fiale(B, x * .93, cy + (y - cy) * .93, HT, .55, 3.1)
    N.dreh([(.05, HT), (.04, HT + 4.4)], 'laden', n=5, mitte=(0, cy), zu=False)  # Fahnenmast
    # Vorhalle im Süden
    y, x0, x1 = ys[0], BA, BA + 3.1
    B.wand((x1, y - 1.7), (x1, y + 1.7), 2.5, 'mauer', [dict(u=1.7, z=.05, b=1.5, h=1.5, bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.24, tief=.9)], giebel=1.9)
    B.wand((x0, y - 1.7), (x1, y - 1.7), 2.5, 'mauer')
    B.wand((x1, y + 1.7), (x0, y + 1.7), 2.5, 'mauer')
    for o in (-1, 1):
        d = [(x1 + .25, y + o * 2., 2.2), (x0 - .2, y + o * 2., 2.2), (x0 - .2, y, 4.45), (x1 + .25, y, 4.45)]
        B.dach(d[::o], (0, 3) if o > 0 else (2, 3), d=.1)
    N.schiebe(0., -(cy - T + Y2) / 2)
    return N


# ---------- Nordamerika: weiße Holzkirche mit Säulenvorhalle und Spitzturm ----------
def nordamerika(M, name, st):
    B = Bau(M, name, st, sockel='sockel', hoch=.6)
    N, wand = B.N, B.wand
    B.wand = lambda *a, **k: wand(*a, **{'lai': 'weiss', **k})  # Fensterbänke aus Holz statt Stein
    BS, Y0, Y1, TR, FI = 6.4, -9., 12., 7.2, 11.6
    fe = lambda u: recht(u, 1.7, 1.2, 3.6, gewaende='weiss', rahmen=.14, tief=.14, eisen='weiss')
    ys = [-6.4, -2.2, 2., 6.2, 10.]
    for a, b, us in (((BS, Y0), (BS, Y1), [y - Y0 for y in ys]), ((-BS, Y1), (-BS, Y0), [Y1 - y for y in ys])):
        B.wand(a, b, TR, 'bretter', [fe(u) for u in us])
        for u in us if st < 2 else ():  # grüne Klappläden
            for s in (-1, 1):
                B.kasten(a, b, u + s * 1.02 - .28, u + s * 1.02 + .28, 1.7, 5.3, 0., .07, 'laden', ohne='u')
        for u in (.16, Y1 - Y0 - .16) if st < 2 else ():
            B.kasten(a, b, u - .16, u + .16, B.hoch, TR - .3, 0., .06, 'weiss', ohne='uo')
        if st < 2:
            B.kasten(a, b, 0, Y1 - Y0, TR - .5, TR - .12, 0., .1, 'weiss', ohne='olr')
    a, b = (-BS, Y0), (BS, Y0)
    B.wand(a, b, TR, 'bretter', [recht(BS + s * 3.9, 2., 1.1, 2.6, gewaende='weiss', rahmen=.14, tief=.14, eisen='weiss') for s in (-1, 1)] + [recht(BS, .3, 1.9, 3.1, fuell='holz', sprosse='laden', gewaende='weiss', rahmen=.3, tief=.2)], giebel=FI - TR)
    B.wand((BS, Y1), (-BS, Y1), TR, 'bretter', giebel=FI - TR)
    B.sattel(BS, Y0 - .1, Y1, TR, FI, .4, .3)
    # Vorhalle: vier Säulen, Gebälk, Dreiecksgiebel
    w, V, H = 4.1, Y0 - 2.7, 5.1
    N.quader(-w - .3, V - .4, UNTEN, w + .3, Y0 + .02, .28, 'sockel', ohne='un')
    N.quader(-w + 1., V - .9, UNTEN, w - 1., V - .3, .14, 'sockel', ohne='un')
    for x in (-w + .3, -w * .36, w * .36, w - .3):
        saeule(B, x, V + .1, .28, H, .27, 'weiss', 12)
    ring = [(-w, Y0), (-w, V - .2), (w, V - .2), (w, Y0)]
    for p, r in zip(ring, ring[1:]):
        B.wand(p, r, H + .75, 'weiss', z0=H)
    N.flaeche([(-w, V - .2, H), (-w, Y0, H), (w, Y0, H), (w, V - .2, H)], 'weiss')
    if st < 2:
        B.profil(ring, [(0, H + .5), (.18, H + .62), (.24, H + .8), (0, H + .84)], 'weiss', zu=False)
    N.flaeche([(-w, V - .1, H + .75), (w, V - .1, H + .75), (0, V - .1, H + 2.5)], 'bretter')
    B.sattel(w, V - .1, Y0, H + .75, H + 2.55, .32, .25)
    # Turm: Viereck, Glockengeschoss, Achteck, schlanker Helm
    cy = Y0 + 2.2
    for r, z0, z1, m in ((1.95, 8.2, 14.2, 'bretter'), (1.55, 14.2, 18.4, 'weiss')):
        q = quadrat(0, cy, r)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            l = [kreis(r, 11.9, 1.05, 'weiss', .12, tief=.1)] if m == 'bretter' and i != 2 else [rund(r, 15.1, 1.1, 1.6, fuell='laden', lamellen='laden', gewaende='weiss', rahmen=.12, tief=.25)] if m == 'weiss' else []
            B.wand(a, b, z1, m, l, z0=z0)
            for u in (.15, 2 * r - .15) if st < 2 else ():
                B.kasten(a, b, u - .15, u + .15, z0, z1 - .2, 0., .06, 'weiss', ohne='uo')
        B.gesims(q, z1 - .3, 'weiss', .3, .4)
        N.flaeche([(x, y, z1 + .05) for x, y in q], 'dach')
    o8 = B.ringn(1.15, (0, cy))
    for i in range(8):
        B.wand(o8[i], o8[(i + 1) % 8], 20.6, 'weiss', [rund(math.dist(o8[0], o8[1]) / 2, 18.8, .5, .85, fuell='laden', gewaende=None, tief=.12)] if i % 2 == 0 else [], z0=18.4)
    B.gesims(o8, 20.4, 'weiss', .22, .32)
    B.eck([(1.3, 20.68), (.95, 21.1), (.06, 30.2)], 'dach', (0, cy))
    B.kreuz(0, cy, 30.3, 1.3, 'gold', .16)
    N.schiebe(0., -(V - .4 + Y1) / 2)
    return N


# ---------- Nordsee, Niederlande, Ostsee: Backsteingotik ----------
def backstein(M, name, st):
    B = Bau(M, name, st, hoch=.9)
    N = B.N
    BS, Y0, Y1, TR, FI = 7.2, -12., 11., 11.5, 21.5
    fe = lambda u, z=2.6, b=1.9, h=4.9: spitz(u, z, b, h, rahmen=.2, gewaende='formstein', tief=.55, eisen='blei')
    ys = [-9.1, -3.4, 2.3, 8.1]
    for a, b, us in (((BS, Y0), (BS, Y1), [y - Y0 for y in ys]), ((-BS, Y1), (-BS, Y0), [Y1 - y for y in ys])):
        L = Y1 - Y0
        B.wand(a, b, TR, 'ziegel', [fe(u) for u in us], lai='formstein')
        for i in range(5) if st < 2 else ():
            u = .45 + (L - .9) * i / 4
            for z0, z1, v, f in ((UNTEN, 4.2, 1.35, .7), (4.2, 9.3, .9, .8)):
                B.kasten(a, b, u - .42, u + .42, z0, z1, 0., v, 'ziegel', ohne='u', fase=f)
        B.gesims((a, b), TR - .34, 'formstein', .2, .34, zu=False)
        if st < 2:
            B.kasten(a, b, 0, L, 2.0, 2.18, 0., .06, 'formstein', ohne='lr')
    B.sattel(BS, Y0, Y1, TR, FI, .35, 0.)
    # Treppengiebel im Westen und Osten
    for y, o in ((Y0, -1), (Y1, 1)):
        a, b = ((-BS, y), (BS, y)) if o < 0 else ((BS, y), (-BS, y))
        B.wand(a, b, TR, 'ziegel', [] if o > 0 else [fe(1.9, 2.6, 1.3, 3.2), fe(2 * BS - 1.9, 2.6, 1.3, 3.2)], lai='formstein')
        P, n = B.lage(a, b), 5
        for i in range(n) if st < 2 else ():
            z0, z1, u = TR + (FI - TR + .8) * i / n, TR + (FI - TR + .8) * (i + 1) / n, BS * i / n - (.12 if i == 0 else 0)
            for v, k in ((.02, 1), (-.45, -1)):
                N.flaeche([P(u, z0, v), P(2 * BS - u, z0, v), P(2 * BS - u, z1, v), P(u, z1, v)][::k], 'ziegel')
            for s in (0, 1):
                e, d = (2 * BS - u if s else u), BS / n * (-1 if s else 1)
                N.flaeche([P(e, z0, -.45), P(e, z0, .02), P(e, z1, .02), P(e, z1, -.45)][::-1 if s else 1], 'ziegel')
                w0, w1 = sorted((e - d * .12, e + d * 1.02 if i < n - 1 else BS))
                B.kasten(a, b, w0, w1, z1, z1 + .16, -.52, .1, 'formstein', ohne='')
                N.flaeche([P(w1, z1, -.52), P(w0, z1, -.52), P(w0, z1 + .16, -.52), P(w1, z1 + .16, -.52)], 'formstein')
            if st == 0 and i < n - 1:  # weiße Blenden im Giebel
                m = max(1, n - i)
                for k in range(m):
                    c = BS + (k - (m - 1) / 2) * 1.5
                    B.kasten(a, b, c - .3, c + .3, z0 + .35, z1 - .3, .02, .035, 'putz', ohne='oulr')
        if st == 2:
            N.flaeche([(*a, TR), (*b, TR), (0, y, FI)], 'ziegel')
    # Chor
    BC, TC, FC = 5., 9.6, 16.8
    ec = [(BC, Y1), (BC, Y1 + 5.), (BC * .42, Y1 + 8.8), (-BC * .42, Y1 + 8.8), (-BC, Y1 + 5.), (-BC, Y1)]
    for i, (a, b) in enumerate(zip(ec, ec[1:])):
        l = math.dist(a, b)
        B.wand(a, b, TC, 'ziegel', [fe(l / 2, 2.6, 1.5, 3.9)], lai='formstein', ecke=.03)
        if st < 2 and i:
            B.kasten(a, b, -.35, .35, UNTEN, 7.6, 0., .7, 'ziegel', ohne='u', fase=.7)
    B.gesims(ec, TC - .34, 'formstein', .2, .34, zu=False)
    schluss(B, ec, Y1, Y1 + 4.6, FC, TC, .4, .55)
    # Westturm mit Blendnischen, Uhr, Giebelkranz und Kupferhelm
    T, cy, HT = 3.7, Y0 - 3.7, 30.
    q = quadrat(0, cy, T)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        ls = [dict(u=T, z=.15, b=2.3, h=2.7, bogen='spitz', fuell='holz', sprosse='laden', gewaende='formstein', rahmen=.45, tief=.9), fe(T, 7.4, 1.7, 3.4)] if i == 0 else [dict(u=T, z=8.4, b=.9, h=1.9, bogen='spitz', fuell='dunkel', gewaende='formstein', rahmen=.16, tief=.5)] if i != 2 else []
        B.wand(a, b, 15.2, 'ziegel', ls, z0=9. if i == 2 else None, lai='formstein', stufen=True)
        B.wand(a, b, HT, 'ziegel', [dict(u=T + s * 1.35, z=23., b=1.3, h=3.9, bogen='spitz', fuell='laden', lamellen='holz', schritt=.5, gewaende='formstein', rahmen=.18, tief=.5) for s in (-1, 1)], z0=15.2, lai='formstein', giebel=3.4)
        for s in (-1, 1) if st == 0 else ():  # Blendnischen, weiß geputzt
            c = T + s * 1.7
            B.kasten(a, b, c - .42, c + .42, 16.4, 20.6, 0., .02, 'putz', ohne='oulr')
        for u in (.42, 2 * T - .42) if st < 2 else ():
            for z0, z1, v, f in ((UNTEN, 7., 1.3, .8), (7., 14.4, .85, .7), (15.6, 28.6, .22, .3)):
                if i != 2 or z0 > 14:
                    B.kasten(a, b, u - .42, u + .42, z0, z1, 0., v, 'ziegel', ohne='u', fase=f)
        B.uhr(a, b, T, 21.4, .95)
    for z in (15., 22.2, HT - .6):
        B.gesims(q, z, 'formstein', .16, .34)
    # achtseitiger Helm, wächst zwischen den vier Giebeln heraus
    e, sp = T + .03, (0, cy, 56.)
    ek = [(-e, cy - e, HT - .1), (e, cy - e, HT - .1), (e, cy + e, HT - .1), (-e, cy + e, HT - .1)]
    gi = [(0, cy - e, HT + 3.4), (e, cy, HT + 3.4), (0, cy + e, HT + 3.4), (-e, cy, HT + 3.4)]
    for k in range(4):
        N.schraeg([gi[k - 1], ek[k], sp], 'kupfer')
        N.schraeg([ek[k], gi[k], sp], 'kupfer')
    B.kreuz(0, cy, 56.1, 2.2, 'gold', .3)
    N.schiebe(0., -(cy - T + Y1 + 8.8) / 2)
    return N


# ---------- Ostasien, Afrika: schlichte neuere Kirche ----------
def modern(M, name, st):
    B = Bau(M, name, st, sockel='sockel', hoch=.45)
    N, wand = B.N, B.wand
    B.wand = lambda *a, **k: wand(*a, **{'lai': 'weiss', **k})  # Fensterbänke aus Holz statt Stein
    BS, Y0, Y1, TR, FI = 5.2, -9.5, 9.5, 4.8, 11.2
    lang = lambda u: recht(u, 1.2, .8, 2.7, gewaende='weiss', rahmen=.1, tief=.22, eisen='weiss')
    ys = [-7.4, -4.6, -1.8, 1., 3.8, 6.6]
    for a, b, us in (((BS, Y0), (BS, Y1), [y - Y0 for y in ys]), ((-BS, Y1), (-BS, Y0), [Y1 - y for y in ys])):
        B.wand(a, b, TR, 'putz', [lang(u) for u in us])
        for i in range(7) if st < 2 else ():
            u = .2 + (Y1 - Y0 - .4) * i / 6
            B.kasten(a, b, u - .16, u + .16, B.hoch, TR - .4, 0., .24, 'putz', ohne='u', fase=.3)
    a, b = (-BS, Y0), (BS, Y0)
    B.wand(a, b, TR, 'putz', [recht(BS, .2, 2.1, 2.5, fuell='holz', sprosse='laden', gewaende='weiss', rahmen=.16, tief=.3)], giebel=FI - TR)
    B.wand((BS, Y1), (-BS, Y1), TR, 'putz', [], giebel=FI - TR)
    if st < 2:  # hohes Kreuzfenster im Westgiebel
        for u0, u1, z0, z1 in ((BS - .32, BS + .32, 4.4, 9.2), (BS - 1.25, BS + 1.25, 7.1, 7.7)):
            B.kasten(a, b, u0, u1, z0, z1, 0., .03, 'glas', ohne='oulr')
        for u0, u1, z0, z1 in ((BS - .42, BS - .32, 4.3, 7.0), (BS + .32, BS + .42, 4.3, 7.0), (BS - .42, BS - .32, 7.8, 9.3), (BS + .32, BS + .42, 7.8, 9.3), (BS - .42, BS + .42, 4.3, 4.4), (BS - .42, BS + .42, 9.2, 9.3), (BS - 1.35, BS - .32, 7., 7.1), (BS + .32, BS + 1.35, 7., 7.1), (BS - 1.35, BS - .32, 7.7, 7.8), (BS + .32, BS + 1.35, 7.7, 7.8)):
            B.kasten(a, b, u0, u1, z0, z1, 0., .09, 'weiss')
    B.sattel(BS, Y0, Y1, TR, FI, .55, .6)
    # Vordach und Glockenturm neben dem Eingang
    N.quader(-1.9, Y0 - 1.9, 3.1, 1.9, Y0 + .02, 3.32, 'weiss', ohne='n')
    for x in (-1.7, 1.7):
        N.quader(x - .09, Y0 - 1.75, .1, x + .09, Y0 - 1.57, 3.1, 'weiss', ohne='uo')
    N.quader(-2.1, Y0 - 2.1, UNTEN, 2.1, Y0 + .02, .16, 'sockel', ohne='un')
    T, cx, cy, HT = 1.35, BS + 1.3, Y0 + 1.7, 14.6
    q = quadrat(cx, cy, T)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        B.wand(a, b, HT, 'beton', [recht(T, 10.9, 1.5, 2.4, fuell='dunkel', gewaende=None, tief=.3)] + ([recht(T, 2.4, .35, 4.6, gewaende=None, tief=.18)] if i < 2 else []), z0=None if i != 3 else 3.)
        if st == 0:
            for k in range(5):
                B.kasten(a, b, T - .75, T + .75, 11.1 + k * .46, 11.22 + k * .46, -.2, .0, 'weiss', ohne='lr')
    if st < 2:
        B.profil(q, [(0, HT - .3), (.14, HT - .3), (.14, HT), (0, HT + .02)], 'weiss')
    e = T + .16
    ek = [(cx + sx * e, cy + sy * e, HT) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        N.schraeg([ek[k], ek[(k + 1) % 4], (cx, cy, HT + 3.4)], 'dach')
    B.kreuz(cx, cy, HT + 3.4, 1.9, 'weiss', 0)
    N.schiebe(-1.2, -(Y0 - 2.1 + Y1) / 2)
    return N


# ---------- Backen ----------
def kirche_kolonial(lib, aus):
    def werk(M):
        stoffe(M, 'putz', 'stein', 'dach', 'first', 'unter', 'kuppel', 'blei', 'glas', 'holz', 'laden', 'dunkel', dach=MOENCH(M),
               stein=lambda n: M.foto(n, 'sandstone_blocks_05', 2.0, hell=.36, farbe=(1.15, 1., .80), schmutz=.5, var=.1, streifen=.4, moos=.1, kante=.015),
               kuppel=lambda n: M.farbton(n, (.62, .56, .46), rau=.8, schmutz=.55, var=.1, streifen=.5, kante=.01, dichte=1.2))
    backe('kirche_kolonial', 'Kolonialkirche mit zwei Türmen', lib, aus, kolonial, werk, b=17.2, t=37.2, h=25.8, hinweis='Doppelturmfassade im Westen (-y), Kuppel über der Vierung')


def kirche_england(lib, aus):
    def werk(M):
        stoffe(M, 'mauer', 'stein', 'dach', 'first', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', dach=SCHIEFER(M),
               mauer=lambda n: M.foto(n, 'medieval_blocks_02', 2.2, einfarbig=True, hell=.27, farbe=(1.18, 1., .70), schmutz=.5, var=.13, streifen=.35, moos=.25, patina=.3, kante=.012, dreck=(.12, .11, .085)),
               first=lambda n: M.farbton(n, (.13, .14, .15), rau=.6, schmutz=.4, var=.15, streifen=.3, kante=0))
    backe('kirche_england', 'Englische Dorfkirche', lib, aus, england, werk, gross=1.4, b=18., t=32.8, h=24., hinweis='Westturm mit Zinnen, Vorhalle im Süden (+x)')


def kirche_nordamerika(lib, aus):
    def werk(M):
        stoffe(M, 'bretter', 'weiss', 'sockel', 'dach', 'first', 'unter', 'glas', 'holz', 'laden', 'gold',
               bretter=lambda n: M.foto(n, 'weathered_planks', 1.5, einfarbig=True, hell=.68, farbe=(1.03, 1., .95), schmutz=.25, var=.05, streifen=.3, patina=.06, kante=.006, dreck=(.32, .31, .27)),
               weiss=lambda n: M.farbton(n, (.72, .71, .67), rau=.6, schmutz=.3, var=.05, streifen=.3, kante=.006, dichte=.9),
               sockel=lambda n: M.foto(n, 'medieval_blocks_02', 2.0, einfarbig=True, hell=.24, farbe=(1.05, 1., .92), schmutz=.5, var=.12, streifen=.2, moos=.15, kante=.01),
               dach=lambda n: M.foto(n, 'grey_roof_tiles_02', 2.0, einfarbig=True, hell=.13, farbe=(1.02, 1., .97), schmutz=.35, var=.2, streifen=.4, patina=.2, kante=.01),
               first=lambda n: M.farbton(n, (.10, .10, .10), rau=.9, schmutz=.3, var=.1, streifen=.2, kante=0),
               laden=lambda n: M.farbton(n, (.022, .042, .032), rau=.6, schmutz=.2, var=.12, streifen=.2, kante=0, dichte=1.1))
    backe('kirche_nordamerika', 'Weiße Holzkirche', lib, aus, nordamerika, werk, gross=1.3, b=13.6, t=24.2, h=31.6, hinweis='Säulenvorhalle und Turm im Westen (-y)')


def kirche_backstein(lib, aus):
    def werk(M):
        stoffe(M, 'ziegel', 'formstein', 'putz', 'stein', 'dach', 'first', 'unter', 'kupfer', 'blei', 'glas', 'holz', 'laden', 'dunkel', 'uhr', 'gold',
               ziegel=lambda n: M.foto(n, 'Bricks094', 1.8, hell=.15, farbe=(1.66, .90, .52), schmutz=.4, var=.13, streifen=.35, moos=.08, patina=.22, kante=.012, dreck=(.075, .055, .045)),
               formstein=lambda n: M.farbton(n, (.20, .088, .055), rau=.75, schmutz=.45, var=.14, streifen=.3, kante=.01, dichte=.8))
    backe('kirche_backstein', 'Backsteinkirche', lib, aus, backstein, werk, gross=1.7, b=16.2, t=39.2, h=58.3, hinweis='Westturm mit Kupferhelm, Treppengiebel')


def kirche_modern(lib, aus):
    def werk(M):
        stoffe(M, 'putz', 'beton', 'weiss', 'sockel', 'dach', 'first', 'unter', 'glas', 'holz', 'laden', 'dunkel',
               beton=lambda n: M.foto(n, 'concrete_layers_02', 2.4, einfarbig=True, hell=.42, farbe=(1.03, 1., .95), schmutz=.4, var=.08, streifen=.5, patina=.1, kante=.01, dreck=(.2, .19, .17)),  # Turm aus Sichtbeton mit Schalungsfugen
               weiss=lambda n: M.farbton(n, (.70, .69, .66), rau=.55, schmutz=.3, var=.04, streifen=.3, kante=.006, dichte=.9),
               sockel=lambda n: M.farbton(n, (.34, .33, .31), rau=.85, schmutz=.5, var=.12, streifen=.3, kante=.01),
               dach=lambda n: M.foto(n, 'grey_roof_tiles_02', 2.2, einfarbig=True, hell=.12, farbe=(1.25, .96, .84), schmutz=.35, var=.16, streifen=.4, patina=.25, kante=.01),
               first=lambda n: M.farbton(n, (.13, .10, .09), rau=.8, schmutz=.3, var=.1, streifen=.2, kante=0))
    backe('kirche_modern', 'Schlichte Kirche', lib, aus, modern, werk, gross=1.2, b=13.2, t=21.6, h=19.9, hinweis='Glockenturm neben dem Eingang')


ALLE = {'kirche_kolonial': kirche_kolonial, 'kirche_england': kirche_england, 'kirche_nordamerika': kirche_nordamerika, 'kirche_backstein': kirche_backstein, 'kirche_modern': kirche_modern}

if __name__ == '__main__':
    a = argumente()
    for n in a[2:] or ALLE:
        ALLE[n](a[0], a[1])
