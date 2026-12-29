# Bautyp kathedrale_gotisch: großer Dom Mitteleuropas und Frankreichs. Zwei Westtürme mit Maßwerkfenstern, Schallarkaden, Achteck und Steinhelm,
# dazwischen Hauptportal und Rose; hohes Mittelschiff mit Strebewerk, Querhaus mit Rosen, Chor mit Umgang (fünf Seiten eines Zehnecks), Dachreiter.
# Achsen wie bei typ_kirchen: x quer, y längs (Eingang im Westen = -y, Chor im Osten = +y), z oben, Boden z 0.
# Aufruf: blender -b --factory-startup -P typ_kathedrale.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from typ_kirchen import Bau, SCHIEFER, UNTEN, backe, kreis, stoffe  # noqa: E402

Y0, T, TX = -44., 5.3, 8.7  # Westfront, halbe Turmbreite, Turmmitte
BM, BA, TS, TO, TR, FI = 6.2, 13.5, 11., 15.4, 24., 36.  # halbe Breite Mittelschiff und mit Seitenschiffen; Traufe und Anschluss Seitenschiff; Traufe und First Mittelschiff
Q0, Q1, QX, C = 3., 15., 19.5, 27.  # Querhaus von/bis, halbe Länge, Mitte des Chorschlusses
Y1 = Y0 + 2 * T
RUND = [(math.cos(math.radians(36 * k)), math.sin(math.radians(36 * k))) for k in range(6)]


def spitz(u, z, b, h, **kw):
    """Maßwerkfenster mit zwei Bahnen"""
    return {**dict(u=u, z=z, b=b, h=h, bogen='spitz', fuell='glas', masswerk='stein', gewaende='stein', rahmen=.28, tief=.7), **kw}


def schall(u, z, b, h, **kw):
    """Schallöffnung mit schrägen Brettern"""
    return dict(u=u, z=z, b=b, h=h, bogen='spitz', fuell='laden', lamellen='holz', schritt=.62, tief=.6, steil=1.05, **kw)


def portal(u, b, h, **kw):
    return dict(u=u, z=.3, b=b, h=h, bogen='spitz', fuell='holz', sprosse='laden', gewaende='stein', rahmen=.5, tief=1.5, **kw)


def fiale(B, x, y, z0, b, h, st=0):
    """Türmchen: Schaft und steile vierseitige Spitze"""
    if B.st > st:
        return
    N, r, zs = B.N, b / 2, z0 + h * .42
    N.quader(x - r, y - r, z0, x + r, y + r, zs, 'stein', ohne='uo')
    e = r * 1.28
    q = [(x - e, y - e, zs), (x + e, y - e, zs), (x + e, y + e, zs), (x - e, y + e, zs)]
    for k in range(4):
        N.flaeche([q[k], q[(k + 1) % 4], (x, y, z0 + h)], 'stein')
    if B.st == 0:
        N.flaeche(q[::-1], 'stein')


def wimperg(B, a, b, u, wi, zs, w, h, v=.55):
    """Ziergiebel über einem Portal mit halber Öffnung wi, Bogenansatz zs; w halbe Breite, h Höhe über dem Ansatz"""
    if B.st:
        return
    P, f, n = B.lage(a, b), B.N.flaeche, 5
    st = .87 * 2 * wi
    r = (wi * wi + st * st) / (2 * wi)
    a1 = math.asin(min(1., st / r))
    li = [(u - wi + r - r * math.cos(a1 * k / n), zs + r * math.sin(a1 * k / n)) for k in range(n + 1)]
    f([P(x, z, v) for x, z in [(u - w, zs)] + li + [(u, zs + h)]], 'stein')
    f([P(2 * u - x, z, v) for x, z in ([(u - w, zs)] + li + [(u, zs + h)])[::-1]], 'stein')
    for (xa, za), (xb, zb) in zip(li, li[1:]):  # Unterseite des Bogens
        f([P(xa, za, v), P(xa, za, 0), P(xb, zb, 0), P(xb, zb, v)], 'stein')
        f([P(2 * u - xb, zb, v), P(2 * u - xb, zb, 0), P(2 * u - xa, za, 0), P(2 * u - xa, za, v)], 'stein')
    f([P(u - w, zs, v), P(u, zs + h, v), P(u, zs + h, 0), P(u - w, zs, 0)], 'stein')
    f([P(u, zs + h, v), P(u + w, zs, v), P(u + w, zs, 0), P(u, zs + h, 0)], 'stein')
    for s in (-1, 1):
        f([P(u + s * w, zs, 0), P(u + s * w, zs, v), P(u + s * wi, zs, v), P(u + s * wi, zs, 0)][::s], 'stein')


def strebe(B, p, d, stufen, w=1.1, bogen=None):
    """Strebepfeiler am Punkt p der Wand, d nach außen. stufen: [(Oberkante, Tiefe, Anstieg der Abdeckung), ...]; bogen: Abstand bis zur Hochwand, dann freier Pfeiler mit Strebebogen und Türmchen"""
    if B.st == 2:
        return
    t = (-d[1], d[0])
    a, b = (p[0] - t[0] * 5, p[1] - t[1] * 5), (p[0] + t[0] * 5, p[1] + t[1] * 5)
    z0 = UNTEN
    for z1, v, f in stufen:
        B.kasten(a, b, 5 - w / 2, 5 + w / 2, z0, z1, -.05, v, 'quader', ohne='u', fase=f)
        z0 = z1
    if not bogen:
        return
    P, f, k = B.lage(a, b), B.N.flaeche, w / 2 - .06
    v0, v1, za, zo = -.75, stufen[-1][1] - .25, TS - .6, 18.4  # freier Pfeiler über dem Seitenschiffdach
    for (ua, va), (ub, vb) in (((-k, v1), (k, v1)), ((k, v1), (k, v0)), ((k, v0), (-k, v0)), ((-k, v0), (-k, v1))):
        f([P(5 + ua, za, va), P(5 + ub, za, vb), P(5 + ub, zo, vb), P(5 + ua, zo, va)], 'quader')
    vm, e, sp = (v0 + v1) / 2, .12, zo + 4.4
    q = [P(5 + u, zo, v) for u, v in ((-k - e, v1 + e), (k + e, v1 + e), (k + e, v0 - e), (-k - e, v0 - e))]
    for i in range(4):
        f([q[i], q[(i + 1) % 4], P(5, sp, vm)], 'stein')
    if B.st == 0:
        f(q[::-1], 'stein')
    n, zb, k = (5, 2)[B.st], 12.9, .34  # Bogen: Unterseite Viertelkreis, Oberseite schräg zur Wand hinauf
    un = [(-bogen + (bogen + v0) * math.cos(math.pi / 2 * i / n), zb + (19.9 - zb) * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    seite = un + [(-bogen, 21.9), (v0, 17.4)]
    f([P(5 + k, z, v) for v, z in seite], 'quader')
    f([P(5 - k, z, v) for v, z in seite[::-1]], 'quader')
    f([P(5 - k, 17.4, v0), P(5 + k, 17.4, v0), P(5 + k, 21.9, -bogen), P(5 - k, 21.9, -bogen)], 'stein')
    for (va, z1), (vb, z2) in zip(un, un[1:]):
        f([P(5 + k, z1, va), P(5 - k, z1, va), P(5 - k, z2, vb), P(5 + k, z2, vb)], 'quader')


def turm(B, s):
    N, st, cx, cy, S, HO = B.N, B.st, s * TX, Y0 + T, (0., 14.6, 27., 44.), 55.
    q = [(cx - T, cy - T), (cx + T, cy - T), (cx + T, cy + T), (cx - T, cy + T)]
    aussen, innen = (1, 3) if s > 0 else (3, 1)
    paar = lambda: [schall(T + m * 1.42, 29.6, 1.75, 8.6) for m in (-1, 1)]
    for i in range(4):  # West, Süd, Ost, Nord
        a, b = q[i], q[(i + 1) % 4]
        unten = [portal(T, 2.6, 3.4)] if i == 0 else [spitz(T, 3.4, 2.8, 5.2)]
        if i in (0, aussen):
            B.wand(a, b, S[1], 'quader', unten, ecke=.08)
            B.wand(a, b, S[2], 'quader', [spitz(T, 16.6, 3.3, 5.6)], z0=S[1])
        elif i == 2:
            B.wand(a, b, S[2], 'quader', z0=TS - .5)
            x = cx + s * T  # der Turm steht einen halben Meter vor dem Seitenschiff
            B.wand(*(((x, cy + T), (s * (BA - .1), cy + T)) if s > 0 else ((s * (BA - .1), cy + T), (x, cy + T))), TS, 'quader', ecke=0.)
        else:
            B.wand(a, b, S[2], 'quader', z0=22.)
            x, y = cx - s * T, Y0 + 1.  # Ecke neben der zurückliegenden Mitte
            B.wand(*(((x, y), (x, Y0)) if s > 0 else ((x, Y0), (x, y))), 22., 'quader', ecke=0.)
        B.wand(a, b, S[3], 'quader', paar(), z0=S[2])
        if i == 0:
            wimperg(B, a, b, T, 1.3, 3.7, 2.35, 5.6)
        for u, m in ((.62, 1), (2 * T - .62, -1)) if st < 2 else ():  # Eckstreben, nach oben schmaler
            hinten = i == innen or i == 2
            for z0, z1, v, w, f in ((UNTEN, 8., 1.5, .62, 1.), (8., S[1] - .3, 1.2, .62, .8), (S[1] + .4, S[2] - .3, .95, .56, .8), (S[2] + .4, 37., .7, .5, .7), (37., S[3] - .4, .45, .44, .4)):
                if not hinten or z0 > S[2]:
                    B.kasten(a, b, u - w, u + w, z0, z1, 0., v, 'quader', ohne='u', fase=f)
        if st == 0 and i in (0, aussen):  # schlanke Stäbe neben den Fenstern, wie Blendmaßwerk
            for u in (T - 2.55, T + 2.55):
                B.kasten(a, b, u - .13, u + .13, S[1] + .5, S[2] - .6, 0., .16, 'stein', ohne='uo')
    for z, v in ((S[1], .3), (S[2], .3), (S[3], .45)):
        B.gesims(q, z - .3, 'stein', v, .7)
    # Brüstung, Ecktürmchen, Achteck mit hohen Öffnungen, steinerner Helm mit Ringen
    N.flaeche([(x, y, S[3] + .3) for x, y in q], 'stein')
    for x, y in q:
        fiale(B, cx + (x - cx) * .83, cy + (y - cy) * .83, S[3] + .25, 1.5, 11.5, 1)
    o8 = B.ringn(3.95, (cx, cy))
    for k in range(8):
        a, b = o8[k], o8[(k + 1) % 8]
        l = math.dist(a, b)
        B.wand(a, b, HO, 'quader', [schall(l / 2, S[3] + 2.2, 1.7, 5.2)], z0=S[3] + .2)
        if st == 0:  # Wimperge über den Öffnungen des Achtecks
            P = B.lage(a, b)
            N.flaeche([P(l / 2 - 1.25, HO + .2, .18), P(l / 2 + 1.25, HO + .2, .18), P(l / 2, HO + 3.1, .0)], 'stein')
            N.flaeche([P(l / 2 + 1.25, HO + .2, .18), P(l / 2 + 1.25, HO + .2, -.4), P(l / 2, HO + 3.1, -.4), P(l / 2, HO + 3.1, 0)], 'stein')
            N.flaeche([P(l / 2 - 1.25, HO + .2, -.4), P(l / 2 - 1.25, HO + .2, .18), P(l / 2, HO + 3.1, 0), P(l / 2, HO + 3.1, -.4)], 'stein')
    B.gesims(o8, HO - .3, 'stein', .3, .6)
    r = lambda z: 3.85 * (84. - z) / (84. - HO - .2) + .12
    prof = [(r(HO + .2), HO + .2)]
    for z in (61., 67., 73., 78.) if st == 0 else ():
        prof += [(r(z - .22), z - .22), (r(z) + .2, z), (r(z + .22), z + .22)]
    B.eck(prof + [(.12, 84.)], 'quader', (cx, cy))
    if st == 0:  # Kreuzblume
        N.dreh([(.12, 83.), (.62, 83.5), (.2, 83.9), (.42, 84.5), (0., 85.3)], 'stein', n=6, mitte=(cx, cy), zu=False)


def kathedrale(M, name, st):
    B = Bau(M, name, st, hoch=1.1)
    N, B.fein = B.N, (4, 3, 2)[st]
    for s in (-1, 1):
        turm(B, s)
    # Westfront zwischen den Türmen: Hauptportal, Rose, Giebel in der Dachneigung
    xi, yf, k = TX - T, Y0 + .9, (FI - TR) / BM
    zi = FI - k * xi
    a, b = (-xi, yf), (xi, yf)
    B.wand(a, b, 14.6, 'quader', [portal(xi, 3.5, 4.9)])
    B.wand(a, b, zi, 'quader', [kreis(xi, 17.3, 5.3, rahmen=.4, masswerk='stein', speichen=12, tief=.9)], z0=14.6, giebel=FI - zi)
    wimperg(B, a, b, xi, 1.75, 5.2, 2.9, 7.6, .7)
    for z in (14.6, 24.6) if st < 2 else ():
        B.kasten(a, b, 0, 2 * xi, z - .35, z + .2, 0., .35, 'stein', ohne='lr', fase=.3)
    if st == 0:  # Galerie über dem Portal: schlanke Pfeiler vor der Wand
        for i in range(9):
            u = 2 * xi * (i + .5) / 9
            B.kasten(a, b, u - .1, u + .1, 24.95, 27.7, .05, .3, 'stein', ohne='uo')
        B.kasten(a, b, 0, 2 * xi, 27.6, 27.95, 0., .36, 'stein', ohne='lr')
    B.sattel(xi, yf + .3, Y1, zi, FI, 0., 0., first=None)
    if st == 0:
        B.kreuz(0, yf + .3, FI + .3, 2.2, 'stein', 0)
    # Langhaus und Chorjoche: Seitenschiffwand, Hochwand, Pultdach, Strebewerk
    felder = [(Y1, Q0, 6), (Q1, C, 2)]
    for s in (1, -1):
        W = lambda x, ya, yb: ((s * x, ya), (s * x, yb)) if s > 0 else ((s * x, yb), (s * x, ya))
        for ya, yb, n in felder:
            j = (yb - ya) / n
            us = [j * (i + .5) for i in range(n)]
            B.wand(*W(BA, ya, yb), TS, 'quader', [spitz(u, 2.7, 3.0, 4.3) for u in us], ecke=0.)
            B.wand(*W(BM, ya, yb), TR, 'quader', [spitz(u, TO + 1.2, 3.1, 3.7, gewaende=None) for u in us], z0=TO - .4)
            for w, z in ((W(BA, ya, yb), TS), (W(BM, ya, yb), TR)):
                B.gesims(w, z - .5, 'stein', .35, .5, zu=False)
            m = (TO - TS) / (BA - BM)
            p = [(s * (BA + .35), ya, TS - .35 * m), (s * (BA + .35), yb, TS - .35 * m), (s * BM, yb, TO), (s * BM, ya, TO)]
            B.dach(p[::s], (0,) if s > 0 else (2,), d=.14)
            for i in range(n + 1):
                y = ya + j * i
                if (ya == Y1 and i in (0, n)) or (ya == Q1 and i == 0):
                    continue  # dort stehen Turm und Querhaus
                strebe(B, (s * BA, y), (s, 0.), [(5.6, 2.2, .9), (TS + .4, 1.7, .5)], bogen=BA - BM)
    # Chorschluss: Umgang und Hochchor, je fünf Seiten
    for i in range(5):
        (c0, s0), (c1, s1) = RUND[i], RUND[i + 1]
        a, b, e, f = (BA * c0, C + BA * s0), (BA * c1, C + BA * s1), (BM * c0, C + BM * s0), (BM * c1, C + BM * s1)
        l, li = math.dist(a, b), math.dist(e, f)
        B.wand(a, b, TS, 'quader', [spitz(l / 2, 2.7, 3.0, 4.3)], ecke=.02)
        B.wand(e, f, TR, 'quader', [spitz(li / 2, TO + 1.2, 2.2, 4.4, gewaende=None)], z0=TO - .4)
        g = lambda p, r, z: (p[0] * (r + .35) / r, C + (p[1] - C) * (r + .35) / r, z)
        B.dach([g(a, BA, TS - .2), g(b, BA, TS - .2), (*f, TO), (*e, TO)], (0,), d=.14)
        B.dach([g(e, BM, TR - .5), g(f, BM, TR - .5), (0, C, FI)], (0,), d=.14)
    B.gesims([(BA * c, C + BA * s) for c, s in RUND], TS - .5, 'stein', .35, .5, zu=False)
    B.gesims([(BM * c, C + BM * s) for c, s in RUND], TR - .5, 'stein', .35, .5, zu=False)
    for c, s in RUND[1:-1]:
        strebe(B, (BA * c, C + BA * s), (c, s), [(5.6, 2.2, .9), (TS + .4, 1.7, .5)], bogen=BA - BM)
    B.sattel(BM, Y1, C, TR, FI, .4, 0., first=None)
    # Querhaus
    ym, bq = (Q0 + Q1) / 2, (Q1 - Q0) / 2
    for s in (1, -1):
        a, b = ((s * QX, Q0), (s * QX, Q1)) if s > 0 else ((s * QX, Q1), (s * QX, Q0))
        B.wand(a, b, 12.6, 'quader', [spitz(1.95, 3.2, 1.3, 5.2, masswerk=None, rahmen=.2), portal(bq, 2.8, 3.8), spitz(2 * bq - 1.95, 3.2, 1.3, 5.2, masswerk=None, rahmen=.2)], ecke=.08)
        B.wand(a, b, TR, 'quader', [kreis(bq, 14.2, 7.4, rahmen=.45, masswerk='stein', speichen=12, tief=.9), kreis(bq, 26.4, 2.0, rahmen=.25, eisen='blei')], z0=12.6, giebel=FI - TR + .3)
        wimperg(B, a, b, bq, 1.4, 4.1, 2.4, 6.)
        if st < 2:
            B.kasten(a, b, 0, 2 * bq, 12.3, 12.8, 0., .35, 'stein', ohne='lr', fase=.3)
            B.kasten(a, b, 0, 2 * bq, TR - .3, TR + .2, 0., .3, 'stein', ohne='lr', fase=.3)
        for y, o in ((Q0, -1), (Q1, 1)):  # West- und Ostwand des Arms: außen bis zum Boden, innen über dem Seitenschiffdach
            n = lambda x0, x1: ((s * x0, y), (s * x1, y)) if s * o < 0 else ((s * x1, y), (s * x0, y))
            B.wand(*n(BA, QX), TR, 'quader', [spitz((QX - BA) / 2 + (.3 if s * o < 0 else -.3), 3.0, 2.4, 5.0), spitz((QX - BA) / 2 + (.3 if s * o < 0 else -.3), 14.4, 2.4, 5.6, gewaende=None)], ecke=0.)
            B.wand(*n(BM, BA), TR, 'quader', [spitz((BA - BM) / 2, TO + 1.2, 2.6, 4.0, gewaende=None)], z0=TS - .5)
            B.gesims(n(BM, QX), TR - .5, 'stein', .35, .5, zu=False)
            for p, d in (((s * QX, y - o * .6), (s, 0.)), ((s * (QX - .6), y), (0., o))):  # Eckstreben
                strebe(B, p, d, [(6.2, 2.0, 1.), (13., 1.6, .9), (TR - 1.6, 1.0, .9)])
            fiale(B, s * (QX - .3), y - o * .3, TR - .4, 1.5, 8.5, 1)
            dz = .4 * (FI - TR) / bq
            d = [(s * (QX - .35), y + o * .4, TR - dz), (0, y + o * .4, TR - dz), (0, ym, FI), (s * (QX - .35), ym, FI)]
            B.dach(d if s * o > 0 else d[::-1], (0,) if s * o > 0 else (2,), d=.14)
        if st < 2:  # Abdeckung des Giebels, darauf ein Kreuz
            for o in (-1, 1):
                f, x0, x1 = N.flaeche, s * (QX - .5), s * (QX + .2)
                y, zu, zo = ym + o * (bq + .2), TR - .15, FI + .3
                f([(x1, y, zu), (x1, ym, zo), (x1, ym, zo + .45), (x1, y, zu + .45)][::-s * o], 'stein')
                f([(x1, y, zu + .45), (x1, ym, zo + .45), (x0, ym, zo + .45), (x0, y, zu + .45)][::-s * o], 'stein')
                f([(x0, y, zu), (x0, y, zu + .45), (x0, ym, zo + .45), (x0, ym, zo)][::-s * o], 'stein')
                f([(x1, y, zu), (x0, y, zu), (x0, ym, zo), (x1, ym, zo)][::-s * o], 'stein')
            B.kreuz(s * QX, ym, FI + .7, 2., 'stein', 0)
    # Dachreiter über der Vierung
    B.eck([(1.25, FI - 1.4), (1.25, FI + 5.)], 'blei', (0, ym))
    o8 = B.ringn(1.25, (0, ym))
    for i in range(8) if st == 0 else ():
        a, b = o8[i], o8[(i + 1) % 8]
        l = math.dist(a, b)
        B.kasten(a, b, l * .24, l * .76, FI + .9, FI + 4.2, 0., .015, 'dunkel', ohne='oulr')
    B.eck([(1.25, FI + 4.9), (1.6, FI + 5.05), (1.2, FI + 5.5), (.1, FI + 19.)] if st < 2 else [(1.5, FI + 5.), (.1, FI + 19.)], 'blei', (0, ym))
    B.kreuz(0, ym, FI + 19.1, 2.2, 'gold', .3)
    N.quader(-TX - T + 1.5, Y0 - 2.4, UNTEN, TX + T - 1.5, Y0 + 1., .28, 'stein', ohne='un')  # Stufen vor der Westfront
    N.quader(-TX - T + 2.2, Y0 - 1.8, .2, TX + T - 2.2, Y0 + 1., .42, 'stein', ohne='un')
    N.schiebe(0., -(Y0 + C + BA) / 2)
    return N


def kathedrale_gotisch(lib, aus):
    def werk(M):
        stoffe(M, 'quader', 'stein', 'dach', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', 'gold', dach=SCHIEFER(M),
               quader=lambda n: M.foto(n, 'large_sandstone_blocks_01', 3.0, hell=.27, farbe=(1.08, 1., .87), schmutz=.6, var=.13, streifen=.55, moos=.08, patina=.3, kante=.015, dreck=(.085, .078, .066)),
               stein=lambda n: M.foto(n, 'sandstone_blocks_05', 2.4, hell=.30, farbe=(1.08, 1., .87), schmutz=.6, var=.1, streifen=.5, moos=.08, patina=.25, kante=.02, dreck=(.085, .078, .066)))
    backe('kathedrale_gotisch', 'Gotische Kathedrale', lib, aus, kathedrale, werk, gross=2.6, kaefig=(.1, .3, 1.), b=39., t=84.5, h=85.3, hinweis='zwei Westtürme, Chor mit Umgang im Osten (+y)')


if __name__ == '__main__':
    a = argumente()
    kathedrale_gotisch(a[0], a[1])
