# Wahrzeichen Paris, dritter Teil. notre_dame: Westfront mit drei Portalen, Königsgalerie, Rose, Stabwerkgalerie und zwei stumpfen Türmen; Langhaus mit Kapellen, Emporen
# und weiten Strebebögen, Querhaus mit Rosen und Fialen, runder Chor, Vierungsturm von Viollet-le-Duc. Maße aus den Umrissen der Karte (OpenStreetMap) und bekannten Höhen.
# sacre_coeur: weiße Basilika auf dem Montmartre mit Vorhalle, Giebel, vier kleinen und einer großen eiförmigen Kuppel, Chorrund und Glockenturm.
# Achsen wie bei typ_kirchen: x quer, y längs (Westfront = -y, Chor im Osten = +y), z oben, Boden z 0.
# Aufruf: blender -b --factory-startup -P mark_paris3.py -- <Texturensammlung> <Ausgabeordner> notre_dame
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import balustrade, docken, Figuren, welt  # noqa: E402
from typ_kathedrale import fiale, portal, schall, spitz, wimperg  # noqa: E402
from typ_kirchen import Bau, UNTEN, kreis, rund, stoffe  # noqa: E402

F0, TI, TA, TT = -64.8, 5.6, 19.9, 13.3  # Westfront; Türme innen, außen, Tiefe
KG, G1, G2, HT = 16.6, 36.2, 43.6, 69.  # Oberkante Königsgalerie, Beginn und Ende der Stabwerkgalerie, Türme
BM, BE, BK = 7.6, 13.6, 20.6  # halbe Breite Mittelschiff, Emporen, Kapellen
ZK, ZE0, ZE, ZM0, TR, FI = 10.4, 12.2, 19.6, 22.6, 32.6, 43.4  # Traufen: Kapellen, Emporen, Mittelschiff; First
Q0, Q1, QX = -4.6, 10.4, 23.6  # Querhaus
C = 43.8  # Mitte des Chorrunds
Y1 = F0 + TT


def bogenreihe(B, a, b, u0, u1, z0, z1, n, v, mat='stein', dick=.16, tief=.24, frei=False):
    """Stabwerk frei vor der Wand: schlanke Säulchen, darüber Spitzbögen und ein Gebälk. In der mittleren Stufe nur Säulchen und Gebälk. frei: auch von hinten zu sehen"""
    if B.st == 2:
        return
    P, f, w = B.lage(a, b), B.N.flaeche, (u1 - u0) / n
    zk = z1 - w * .95
    for i in range(n + 1):
        u = u0 + w * i
        B.kasten(a, b, u - dick / 2, u + dick / 2, z0, zk + .1, v - tief, v, mat, ohne='uo')
    if B.st:
        B.kasten(a, b, u0, u1, zk + w * .35, z1, v - tief, v, mat)
        return
    k = 4
    for i in range(n):  # Zwickel über jedem Spitzbogen, vorn und hinten gleich
        ua, ub, m = u0 + w * i + dick / 2, u0 + w * (i + 1) - dick / 2, u0 + w * (i + .5)
        li = [(ua + (m - ua) * (1 - math.cos(math.pi / 2 * j / k)) ** .8, zk + (z1 - .3 - zk) * math.sin(math.pi / 2 * j / k)) for j in range(k + 1)]
        for s in (0, 1):
            q = [(x if not s else 2 * m - x, z) for x, z in li]
            rand = ua if not s else ub
            p = [(rand, z1)] + [(rand, zk)] + q[1:] + [(m, z1)]
            p = p if not s else p[::-1]
            f([P(x, z, v) for x, z in p], mat)
            if frei:
                f([P(x, z, v - tief) for x, z in p[::-1]], mat)
            for (xa, za), (xb, zb) in zip(q, q[1:]):
                r = [P(xa, za, v), P(xa, za, v - tief), P(xb, zb, v - tief), P(xb, zb, v)]
                f(r if not s else r[::-1], mat)
    for u, o in ((u0, 1), (u1, -1)):  # Stirnseiten der Reihe
        u += o * dick / 2
        f([P(u, zk, v - tief), P(u, zk, v), P(u, z1, v), P(u, z1, v - tief)][::o], mat)


def suedturm(B, s):
    """Einer der beiden Türme (s: Seite), bis zur Stabwerkgalerie Teil der Westfront"""
    N, st = B.N, B.st
    x0, x1 = sorted((s * TI, s * TA))
    q = [(x0, F0), (x1, F0), (x1, Y1), (x0, Y1)]
    aussen = 1 if s > 0 else 3
    W = x1 - x0
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        L = math.dist(a, b)
        if i == 0:
            B.wand(a, b, KG, 'quader', [portal(L / 2, 3.6, 5.4)])
            B.wand(a, b, G1, 'quader', [spitz(L / 2 + m * 1.95, 24.6, 3.1, 7.6, masswerk=None) for m in (-1, 1)], z0=KG)
            wimperg(B, a, b, L / 2, 1.8, 5.7, 3.1, 5.6, .5)
        elif i == aussen:
            B.wand(a, b, KG, 'quader', [spitz(L / 2, 6.2, 2.4, 6.)])
            B.wand(a, b, G1, 'quader', [spitz(L / 2, 24.6, 3.0, 7.2)], z0=KG)
        else:
            B.wand(a, b, G1, 'quader', z0=9. if i == 2 else TR - 4.)
        B.wand(a, b, G2, 'quader', z0=G1, tief=.3)
        # Glockengeschoss: zwei hohe schmale Öffnungen mit schrägen Brettern, dazwischen und an den Ecken Bündelpfeiler
        B.wand(a, b, HT - 2.6, 'quader', [schall(L / 2 + m * 2.35, G2 + 3.2, 2.9, 12.6) for m in (-1, 1)], z0=G2)
        bogenreihe(B, a, b, .3, L - .3, G1 + .5, G2 - .35, 7, 1.05)
        if st < 2:
            for u in (.55, L / 2, L - .55):
                B.kasten(a, b, u - .5, u + .5, G2 + .4, HT - 3.2, 0., .55 if u == L / 2 else .9, 'stein', ohne='u', fase=.5)
                if st == 0:
                    for d in (-.36, .36):
                        B.kasten(a, b, u + d - .1, u + d + .1, G2 + .4, HT - 3.6, .5, .72 if u == L / 2 else 1.06, 'stein', ohne='uo')
        if st == 0:  # Blendstäbe zwischen den Geschossen, Fuß der Glockenfenster
            for u in (L / 2 - 4.3, L / 2 + 4.3):
                B.kasten(a, b, u - .12, u + .12, G2 + .6, HT - 4., 0., .2, 'stein', ohne='uo')
    for z, v in ((G1, .5), (G2, 1.1), (HT - 2.6, .75)):
        B.gesims(q, z - .35, 'stein', v, .7)
    # Eckstreben der Westfront: vier Pfeiler teilen die Front in drei Felder und stufen sich nach oben ab
    a, b = q[0], q[1]
    if st < 2:
        for u in (.7, W - .7):
            for z0, z1, v, w in ((UNTEN, KG - .6, 2.6, 1.25), (KG + 4.4, G1 - .5, 1.9, 1.1)):
                B.kasten(a, b, u - w, u + w, z0, z1, 0., v, 'quader', ohne='u' if z0 < 0 else '', fase=.5)
        a, b = q[aussen], q[(aussen + 1) % 4]
        for u in (1.2, TT - 1.2):
            for z0, z1, v, w in ((UNTEN, KG - .6, 2.4, 1.2), (KG - .1, G1 - .5, 1.6, 1.)):
                B.kasten(a, b, u - w, u + w, z0, z1, 0., v, 'quader', ohne='u' if z0 < 0 else '', fase=.7)
    # Brüstung und Dach
    e = [(x + (.45 if x == x1 else -.45), y + (.45 if y == Y1 else -.45)) for x, y in q]
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]
        L = math.dist(a, b)
        if st == 0:
            bogenreihe(B, a, b, .1, L - .1, HT - 1.9, HT - .2, 11, 0., dick=.14, tief=.2, frei=True)
        else:
            B.kasten(a, b, 0., L, HT - 1.9, HT - .2, -.25, 0., 'stein', ohne='u')
        B.kasten(a, b, -.1, L + .1, HT - .25, HT, -.32, .08, 'stein')
    u, v = (TA - .1, Y1), (BK, Y1)  # die Kapellen stehen seitlich etwas über den Turm hinaus
    B.wand(*((u, v) if s > 0 else ((-BK, Y1), (.1 - TA, Y1))), ZK, 'quader', ecke=0.)
    N.flaeche([(x, y, HT - 1.9) for x, y in e], 'stein')
    N.flaeche([(x, y, HT - 2.) for x, y in e[::-1]], 'stein')


def strebewerk(B, p, d, hoch=True, weit=BK):
    """Strebepfeiler zwischen den Kapellen und ein weiter Bogen in einem Zug bis zur Hochwand; p Punkt auf der Hochwand, d nach außen"""
    st = B.st
    if st == 2:
        return
    t = (-d[1], d[0])
    a, b = (p[0] - t[0] * 5, p[1] - t[1] * 5), (p[0] + t[0] * 5, p[1] + t[1] * 5)
    P, f = B.lage(a, b), B.N.flaeche
    va, vp = weit - BM + .9, weit - BM - 1.6  # Außen- und Innenkante des freien Pfeilers
    B.kasten(a, b, 5 - .75, 5 + .75, UNTEN, ZK + .4, va - 1.6, va + .7, 'quader', ohne='u', fase=.5)
    zo = 24.2
    for (u0, v0), (u1, v1) in (((-.62, va), (.62, va)), ((.62, va), (.62, vp)), ((.62, vp), (-.62, vp)), ((-.62, vp), (-.62, va))):
        f([P(5 + u0, ZK - .8, v0), P(5 + u1, ZK - .8, v1), P(5 + u1, zo, v1), P(5 + u0, zo, v0)], 'quader')
    vm, e = (va + vp) / 2, .16
    q, q2 = [[P(5 + u, z, v) for u, v in ((-.62 - e, va + e), (.62 + e, va + e), (.62 + e, vp - e), (-.62 - e, vp - e))] for z in (zo, zo + .3)]
    for i in range(4):
        f([q[i], q[(i + 1) % 4], q2[(i + 1) % 4], q2[i]], 'stein')
    if st == 0:  # Fialenaufsatz mit steiler Spitze
        f(q[::-1], 'stein')
        c = P(5, 0, vm)
        fiale(B, c[0], c[1], zo + .25, 1.2, 7.4)
    f(q2, 'stein')
    n, k, zb = (7, 3)[st], .42, 17.6
    un = [(vp * (1 - i / n), zb + (28.2 - zb) * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]  # Unterseite
    ob = [(0., 30.4), (vp, 21.6)]
    seite = un + ob
    f([P(5 + k, z, v) for v, z in seite], 'quader')
    f([P(5 - k, z, v) for v, z in seite][::-1], 'quader')
    f([P(5 - k - .1, 21.6, vp), P(5 + k + .1, 21.6, vp), P(5 + k + .1, 30.4, 0.), P(5 - k - .1, 30.4, 0.)], 'stein')
    for (v0, z0), (v1, z1) in zip(un, un[1:]):
        f([P(5 + k, z0, v0), P(5 - k, z0, v0), P(5 - k, z1, v1), P(5 + k, z1, v1)], 'quader')


def form(M, name, st):
    B = Bau(M, name, st, hoch=1.2)
    N, B.fein = B.N, (4, 3, 2)[st]
    for s in (-1, 1):
        suedturm(B, s)
    # Mitte der Westfront: Hauptportal, Rose, Galerie, dahinter der Giebel des Langhauses
    a, b, L = (-TI, F0), (TI, F0), 2 * TI
    B.wand(a, b, KG, 'quader', [portal(TI, 4.6, 6.4)], ecke=0.)
    B.wand(a, b, G1, 'quader', [kreis(TI, 22.8, 9.7, rahmen=.5, masswerk='stein', speichen=16, tief=1.)], z0=KG)
    B.wand(a, b, G2, 'quader', z0=G1, tief=.3)
    wimperg(B, a, b, TI, 2.3, 6.7, 3.7, 5.2, .55)
    bogenreihe(B, a, b, .2, L - .2, G1 + .5, G2 - .35, 6, 1.05)
    ga, gb = (-TA, F0), (TA, F0)
    B.kasten(ga, gb, 0., 2 * TA, G2 - .35, G2 + .35, 0., 1.4, 'stein')
    B.kasten(ga, gb, 0., 2 * TA, G1 - .1, G1 + .5, 0., 1.3, 'stein')
    B.kasten(ga, gb, 0., 2 * TA, KG - .5, KG, 0., 1.5, 'stein')
    B.kasten(ga, gb, 0., 2 * TA, KG + 4.2, KG + 4.7, 0., 1.5, 'stein')
    if st < 2:  # Königsgalerie: 28 Bögen zwischen den vier Pfeilern, dahinter die Könige
        for u0, u1, n in ((1.4, TA - TI - 1.2, 8), (TA - TI + 1.2, TA + TI - 1.2, 8), (TA + TI + 1.2, 2 * TA - 1.4, 8)):
            bogenreihe(B, ga, gb, u0, u1, KG, KG + 4.2, n, 1.25, dick=.2)
            if st == 0:  # Maßwerkbrüstung darüber
                bogenreihe(B, ga, gb, u0, u1, KG + 4.7, KG + 5.9, n * 2, 1.4, dick=.1, tief=.14)
    # Brücke zwischen den Türmen mit Blick auf den Giebel
    N.flaeche([(-TI, F0, G2), (TI, F0, G2), (TI, Y1, G2), (-TI, Y1, G2)], 'dach')
    B.wand((TI, Y1), (-TI, Y1), G2, 'quader', z0=FI - 9.)
    # Langhaus und Chor: Kapellen, Emporen, Hochwand, darüber das steile Bleidach
    for s in (1, -1):
        W = lambda x, ya, yb: ((s * x, ya), (s * x, yb)) if s > 0 else ((s * x, yb), (s * x, ya))
        for ya, yb, n in ((Y1, Q0, 7), (Q1, C, 5)):
            j = (yb - ya) / n
            us = [j * (i + .5) for i in range(n)]
            B.wand(*W(BK, ya, yb), ZK, 'quader', [spitz(u, 3., 3.7, 3.4) for u in us], ecke=0.)
            B.wand(*W(BE, ya, yb), ZE, 'quader', [spitz(u, ZE0 + 1.2, 3.2, 2.6, gewaende=None) for u in us], z0=ZK - .5)
            B.wand(*W(BM, ya, yb), TR, 'quader', [spitz(u, ZM0 + .6, 3.6, 5.6, gewaende=None) for u in us], z0=ZE)
            for w, z in ((W(BK, ya, yb), ZK), (W(BE, ya, yb), ZE), (W(BM, ya, yb), TR)):
                B.gesims(w, z - .5, 'stein', .4, .55, zu=False)
                if st == 0:
                    bogenreihe(B, *w, .2, (yb - ya) - .2, z + .05, z + 1.15, n * 4, .3, dick=.12, tief=.16)
                elif st == 1:
                    B.kasten(*w, 0., yb - ya, z + .05, z + 1.1, .12, .3, 'stein', ohne='u')
            for (r0, z0), (r1, z1) in (((BK, ZK), (BE - .1, ZE0)), ((BE, ZE), (BM - .1, ZM0))):
                p = [(s * r0, ya, z0), (s * r0, yb, z0), (s * r1, yb, z1), (s * r1, ya, z1)]
                N.flaeche(p[::s], 'dach')
            if st == 0:  # Wimperge über den Kapellenfenstern
                for u in us:
                    wimperg(B, *W(BK, ya, yb), u, 1.85, 4.7, 2.3, 5.2, .22)
            for i in range(n + 1):
                y = ya + j * i
                if i == 0 or (i == n and ya == Y1):
                    continue
                strebewerk(B, (s * BM, y), (s, 0.))
    # Chorschluss: halbrund, sieben Seiten
    m = 7
    R = [(math.cos(math.pi * k / m), math.sin(math.pi * k / m)) for k in range(m + 1)]
    r_ = lambda r, z: [(r * c, C + r * s_, z) for c, s_ in R]
    for i in range(m):
        for r, z0, z1, ls in ((BK, None, ZK, lambda l: [spitz(l / 2 + q * l / 4, 3., 2.7, 3.6) for q in (-1, 1)]), (BE, ZK - .5, ZE, lambda l: [spitz(l / 2, ZE0 + 1.2, 2.8, 2.6, gewaende=None)]),
                              (BM, ZE, TR, lambda l: [spitz(l / 2, ZM0 + .4, 1.9, 6.4, gewaende=None)])):
            a, b = [(r * c, C + r * s_) for c, s_ in (R[i], R[i + 1])]
            B.wand(a, b, z1, 'quader', ls(math.dist(a, b)), z0=z0, ecke=.02)
            if st < 2 and r > BM:
                B.kasten(a, b, 0., math.dist(a, b), z1 + .05, z1 + 1.1, .12, .3, 'stein', ohne='u')
        for (r0, z0), (r1, z1) in (((BK, ZK), (BE - .1, ZE0)), ((BE, ZE), (BM - .1, ZM0))):
            A, D = r_(r0, z0), r_(r1, z1)
            N.flaeche([A[i], A[i + 1], D[i + 1], D[i]], 'dach')
        A = r_(BM + .5, TR + .1)
        B.dach([A[i], A[i + 1], (0, C, FI)], (0,), d=.16)
    for r, z in ((BK, ZK), (BE, ZE), (BM, TR)):
        B.gesims([(r * c, C + r * s_) for c, s_ in R], z - .5, 'stein', .4, .55, zu=False)
    for c, s_ in R[1:-1]:
        strebewerk(B, (BM * c, C + BM * s_), (c, s_), weit=BK + .6)
    B.sattel(BM, Y1 - .4, C, TR, FI, .5, 0., first=None)
    if st == 0:  # Firstkamm
        B.kasten((-.05, Y1), (-.05, C), 0., C - Y1, FI + .1, FI + .75, 0., .1, 'blei', ohne='u')
    # Querhaus: Rose mit 13 m, darunter Fensterband und Portal, Giebel mit kleiner Rose zwischen zwei Fialentürmen
    ym, bq = (Q0 + Q1) / 2, (Q1 - Q0) / 2
    for s in (1, -1):
        a, b = ((s * QX, Q0), (s * QX, Q1)) if s > 0 else ((s * QX, Q1), (s * QX, Q0))
        B.wand(a, b, 11.4, 'quader', [portal(bq, 3.4, 4.6)], ecke=.05)
        wimperg(B, a, b, bq, 1.7, 4.9, 3., 6.2, .45)
        B.wand(a, b, 17.2, 'quader', [spitz(2 * bq * (i + .5) / 8, 12.2, 1.35, 3.4, gewaende=None, masswerk=None, rahmen=.14) for i in range(8)], z0=11.4)
        B.wand(a, b, TR, 'quader', [kreis(bq, 18., 13.1, rahmen=.45, masswerk='stein', speichen=24, tief=.7)], z0=17.2)
        B.wand(a, b, TR + .1, 'quader', [], z0=TR, giebel=FI + 1.6 - TR)
        if st < 2:
            P = B.lage(a, b)
            for z, v in ((11.4, .5), (17.2, .3), (TR, .7)):
                B.kasten(a, b, 0, 2 * bq, z - .35, z + .1, 0., v, 'stein', ohne='lr', fase=.2)
            B.kasten(a, b, bq - 1.6, bq + 1.6, TR + 2.6, TR + 5.8, 0., .05, 'glas', ohne='')
            if st == 0:
                bogenreihe(B, a, b, 1., 2 * bq - 1., TR + .1, TR + 1.3, 18, .7, dick=.12, tief=.16)
        for y, o in ((Q0, -1), (Q1, 1)):
            n_ = lambda x0, x1: ((s * x0, y), (s * x1, y)) if s * o < 0 else ((s * x1, y), (s * x0, y))
            B.wand(*n_(BK, QX), TR, 'quader', ecke=0.)
            B.wand(*n_(BM, BK), TR, 'quader', [spitz((BK - BM) / 2 + g * 3.1, ZM0 + .4, 2.7, 5.6, gewaende=None) for g in (-1, 1)], z0=ZK)
            B.gesims(n_(BM, QX), TR - .5, 'stein', .4, .55, zu=False)
            # Eckpfeiler mit Türmchen
            cx, cy = s * (QX - .5), y + o * .2
            r = 1.45
            N.quader(cx - r, cy - r, UNTEN, cx + r, cy + r, TR + 1.6, 'quader', ohne='uo')
            fiale(B, cx, cy, TR + 1.5, 2.5, 13.5, 2)
            dz = .5 * (FI - TR) / bq
            d = [(s * (QX - .3), y + o * .5, TR - dz + .4), (0, y + o * .5, TR - dz + .4), (0, ym, FI), (s * (QX - .3), ym, FI)]
            B.dach(d if s * o > 0 else d[::-1], (0,) if s * o > 0 else (2,), d=.16)
    # Vierungsturm: Achteck in zwei offenen Geschossen, darüber die schlanke Nadel mit Krabben, Hahn auf 96 m
    m8 = (0, ym)
    B.eck([(2.6, FI - 2.4), (2.6, FI + 1.2)], 'blei', m8)
    for z0, z1, r in ((FI + 1.2, FI + 8.4, 2.2), (FI + 8.9, FI + 15.6, 1.85)):
        o8 = B.ringn(r, m8)
        B.eck([(r + .35, z0 - .1), (r + .35, z0 + .25), (r, z0 + .35)], 'blei', m8)
        for i in range(8):
            a, b = o8[i], o8[(i + 1) % 8]
            l = math.dist(a, b)
            if st == 2:
                N.wand(a, b, z0, z1, 'blei')
                continue
            B.kasten(a, b, -.16, .16, z0, z1, -.32, .1, 'blei', ohne='uo')
            B.kasten(a, b, 0., l, z1 - 1.1, z1, -.2, .04, 'blei', ohne='lr')
            B.kasten(a, b, 0., l, z0 + .3, z0 + 1.3, -.12, 0., 'blei', ohne='lr')
        if st < 2:
            B.eck([(r * .42, z0), (r * .42, z1)], 'holz', m8)
        B.eck([(r + .05, z1 - .05), (r + .3, z1 + .1), (r + .3, z1 + .35), (r - .1, z1 + .5)], 'blei', m8)
    zs = FI + 16.
    prof = [(1.75, zs)]
    for i in range(1, 9) if st == 0 else ():
        z = zs + i * 3.9
        r = 1.75 * (95. - z) / (95. - zs)
        prof += [(r, z - .2), (r + .16, z - .02), (r, z + .16)]
    B.eck(prof + [(.09, 95.)], 'blei', m8)
    if st < 2:
        for i, (c, s_) in enumerate((math.cos(math.pi / 4 * k + math.pi / 8), math.sin(math.pi / 4 * k + math.pi / 8)) for k in range(8)):
            fiale(Bleifiale(B), 2.45 * c, ym + 2.45 * s_, FI + 8., .5, 5.6, 1)
    B.kreuz(0, ym, 95., 1.6, 'gold', .25)
    # flache Stufen vor den Portalen, Sakristei im Süden (+x)
    N.quader(-TA - .4, F0 - 3.4, UNTEN, TA + .4, F0 + 1., .16, 'stein', ohne='un')
    return N


class Bleifiale:
    """Dieselben Türmchen in Blei statt Stein"""

    def __init__(self, B):
        self.st, n = B.st, B.N
        self.N = type('N', (), {'quader': staticmethod(lambda *a, **k: n.quader(*a[:6], 'blei', **k)), 'flaeche': staticmethod(lambda p, m: n.flaeche(p, 'blei'))})


def notre_dame(lib, aus):
    LAT, LON, NORD, X0 = 48.852973, 2.34991, 115.6, 3.2  # Bezugspunkt der Karte liegt 3,2 m neben der Längsachse
    c, s = math.cos(math.radians(295.6)), math.sin(math.radians(295.6))
    lat, lon = LAT - X0 * s / 110950, LON + X0 * c / (111320 * math.cos(math.radians(LAT)))
    M = Mal('notre-dame', lib, aus, name='Notre-Dame', gross=2.8, atlas=(2048, 1024, 512), orm=True, glatt=30.)
    alt = dict(einfarbig=True, streu=True, schmutz=.45, var=.12, streifen=.45, patina=.12, kante=.015, dreck=(.13, .115, .09))
    stoffe(M, 'quader', 'stein', 'dach', 'unter', 'blei', 'glas', 'holz', 'laden', 'dunkel', 'gold',
           quader=lambda n: M.foto(n, 'large_sandstone_blocks_01', 3.4, hell=.42, farbe=(1.10, 1., .80), **alt),
           stein=lambda n: M.foto(n, 'sandstone_blocks_05', 2.6, hell=.44, farbe=(1.10, 1., .81), **alt),
           dach=lambda n: M.farbton(n, (.27, .285, .30), rau=.5, schmutz=.4, var=.14, streifen=.55, kante=0, dichte=.5, dreck=(.12, .13, .135)),
           blei=lambda n: M.farbton(n, (.115, .115, .11), rau=.6, schmutz=.4, var=.16, streifen=.45, kante=0, dreck=(.05, .05, .048)))
    for st in (0, 1, 2):
        N = form(M, 'notredame%d' % st, st)
        F = Figuren(M, 'stein', (120, 40, 0))
        for i in range(28 if st < 2 else 0):  # die Könige
            g, k = divmod(i, 28 / 3)
            u0, u1 = ((1.4, TA - TI - 1.2), (TA - TI + 1.2, TA + TI - 1.2), (TA + TI + 1.2, 2 * TA - 1.4))[int(g)]
            F.figur(-TA + u0 + (u1 - u0) * (k + .5) / (28 / 3), F0 - .75, KG + .05, 3.5, 0.)
        for x in (-1.5, 0., 1.5):  # Maria und zwei Engel vor der Rose
            F.figur(x, F0 - 1.3, KG + 4.8, 3.1 if x else 3.6, 0.)
        M.stufe(st, [N, F.netz(st)])
    w = welt(lat, lon, NORD)
    um = [(-22.4, F0 - 3), (22.4, F0 - 3), (22.4, Q0 - 1), (25.5, Q0 - 1), (25.5, Q1 + 1), (22.4, Q1 + 1), (22.4, C)] + [(22.6 * math.cos(math.pi * k / 8), C + 22.6 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-22.4, C), (-22.4, Q1 + 1), (-25.5, Q1 + 1), (-25.5, Q0 - 1), (-22.4, Q0 - 1)]
    M.fertig(lat, lon, NORD, front=295.6, wikidata='Q2981', name_lokal='Cathédrale Notre-Dame de Paris', deckt=['cathedrale-notre-dame-de-paris', 'notre-dame-de-paris', 'notre-dame'], sicht=5000, hoehe=35.0, eben={'ring': [w(*p) for p in um], 'hoehe': 35.0, 'rand': 4.0, 'saum': 20.0}, grund=[w(*p) for p in um])



# ---------- Sacré-Cœur ----------
def eikuppel(B, m, r, z, h, oben, n, ringe):
    """Eiförmige Kuppel aus Steinschuppen: Ringe, deren Unterkante jeweils etwas vorsteht; oben: Halbmesser am Laternenfuß"""
    g = lambda t: oben + (r - oben) * (1 - t ** 1.8) ** .8
    k = (ringe, 7, 3)[B.st]
    p = []
    for i in range(k):
        a, b = i / k, (i + 1) / k
        p += [(g(a) + (.13 if B.st == 0 else 0), z + h * a)] + ([(g(b), z + h * b)] if B.st == 0 else [])
    B.N.dreh([(r - .5, z)] + p + ([] if B.st == 0 else [(oben, z + h)]), 'schuppe', n=n, mitte=m, zu=False)


def laterne(B, m, r, z, h, kappe):
    """Säulenrund auf der Kuppel mit spitzer Schuppenhaube und Kreuz"""
    N, st, n = B.N, B.st, (10, 8, 6)[B.st]
    N.dreh([(r * .9, z - .5), (r * 1.35, z - .5), (r * 1.2, z + .3), (r * 1.2, z + .7)], 'stein', n=n, mitte=m, zu=False)
    if st == 2:
        N.dreh([(r, z + .7), (r, z + h)], 'stein', n=n, mitte=m, zu=False)
    else:
        N.dreh([(r * 1.2, z + .7), (r * .62, z + .75), (r * .62, z + h)], 'dunkel', n=n, mitte=m, zu=False)
        for i in range(n):
            w = 2 * math.pi * i / n
            x, y, d = m[0] + r * math.cos(w), m[1] + r * math.sin(w), r * .15
            N.dreh([(d * 1.35, z + .7), (d, z + 1.), (d, z + h - .5), (d * 1.5, z + h)] if st == 0 else [(d, z + .7), (d, z + h)], 'stein', n=6 if st == 0 else 4, mitte=(x, y), zu=False)
    q = [(r * .6, z + h - .02), (r * 1.25, z + h), (r * 1.3, z + h + .5), (r * 1.08, z + h + .55)]
    g = lambda t: r * 1.08 * (1 - t ** 1.7) ** .8
    k = (7, 3, 2)[st]
    for i in range(1, k + 1):
        t = i / k
        q += [(g(t), z + h + .55 + kappe * t)] + ([(g(t) + .07, z + h + .56 + kappe * t)] if st == 0 and i < k else [])
    N.dreh(q, 'schuppe', n=n * 2 if st == 0 else n, mitte=m, zu=False)
    B.kreuz(*m, z + h + .5 + kappe, r * 1.7, 'stein', r * .22)


def trommel(B, m, r, z0, z1, n, oeffnung, mat='quader'):
    """Vieleck mit Rundbogenfenstern je Seite; oeffnung(l) gibt die Öffnungen einer Seite der Länge l"""
    o = B.ringn(r, m, n)
    for i in range(n):
        a, b = o[i], o[(i + 1) % n]
        B.wand(a, b, z1, mat, oeffnung(math.dist(a, b)) if B.st < 2 else [], z0=z0, ecke=.02)
    return o


def reiter(M):
    """Reiterstandbild (Jeanne d'Arc, Ludwig der Heilige): Pferd und Figur in grünem Kupfer, Blick nach -y, Boden z 0"""
    from mark_figur import figur, kopf_an, netzhaut, pferd
    import bpy
    teile, gurte = pferd(1, .28)
    p, k, g = figur(*netzhaut(teile, .035, gurte=gurte), name='pferd'), M.scan('kas1133', 20000), M.scan('kas252', 12000)
    kopf_an(M, k, 4.)
    bpy.context.view_layer.update()
    ys = [v.co.y for v in p.data.vertices]
    g.data.transform(__import__('mathutils').Matrix.Translation((0, (min(ys) + max(ys)) / 2 + .25, 1.15)) @ __import__('mathutils').Matrix.Scale(2.3 / 125, 4) @ __import__('mathutils').Matrix.Translation((-32, -18, -5)))
    for ob in (p, k, g):
        if ob is not g:
            ob.data.transform(ob.matrix_basis)
            ob.matrix_basis.identity()
        M.material(ob, 'gruen')
    return [(p, (900, 200, 0)), (k, (420, 90, 0)), (g, (700, 160, 0))]


SV, SX, GX, DM = -36., 20.5, 10.4, (0., -11.)  # Westwand (Front), halbe Breite vorn, halbe Breite des Giebelfelds, Mitte der großen Kuppel


def herzform(M, name, st):
    B = Bau(M, name, st, hoch=1.1)
    N, B.fein = B.N, (6, 2, 2)[st]
    R_ = lambda u, z, b, h, **k: rund(u, z, b, h, **{'rahmen': .24, 'gewaende': 'stein', **k})
    dk = lambda u, z, b, h, **k: R_(u, z, b, h, fuell='dunkel', **k)
    # Front: Giebelfeld in der Mitte mit drei hohen Bögen, seitlich je eine Rosette
    a, b = (-GX, SV - .9), (GX, SV - .9)
    B.wand(a, b, 18.2, 'quader', [R_(GX, 9.6, 2.3, 4.6, rahmen=.5, tief=.9), dk(GX - 5.3, 9.6, 1.2, 2.8, rahmen=.3), dk(GX + 5.3, 9.6, 1.2, 2.8, rahmen=.3)], ecke=0.)
    B.wand(a, b, 18.3, 'quader', [], z0=18.2, giebel=8.9)
    for s in (-1, 1):
        x = sorted((s * GX, s * SX))
        um = 5.05 + s * .6
        B.wand((x[0], SV), (x[1], SV), 5.8, 'quader', [dk(um - 1.4, 1.8, .9, 2.), dk(um + 1.4, 1.8, .9, 2.)], ecke=0.)
        B.wand((x[0], SV), (x[1], SV), 17.57, 'quader', [kreis(um, 7.6, 3.9, rahmen=.6, masswerk='stein', speichen=8, tief=.8)], z0=5.8, ecke=0.)
        if st < 2:
            for z, v in ((5.6, .3), (13., .3)):
                B.kasten((x[0], SV), (x[1], SV), 0., SX - GX, z, z + .5, 0., v, 'stein', fase=.15)
            for u in (.7, SX - GX - .7) if st == 0 else ():
                B.kasten((x[0], SV), (x[1], SV), u - .7, u + .7, 6.1, 16.6, 0., .35, 'quader', ohne='uo')
        N.flaeche([(s * GX, SV - .9, UNTEN), (s * GX, SV, UNTEN), (s * GX, SV, 18.2), (s * GX, SV - .9, 18.2)][::s], 'quader')
        # Türmchen neben dem Giebel
        t = (s * (GX + .2), SV - .4)
        B.eck([(1.5, UNTEN), (1.5, 21.6)], 'quader', t)
        if st < 2:
            o = B.ringn(1.5, t)
            for z, v in ((16.2, .3), (18.4, .22), (21.4, .4)):
                B.gesims(o, z, 'stein', v, .5)
            for i in range(8) if st == 0 else ():
                p, q = o[i], o[(i + 1) % 8]
                l = math.dist(p, q)
                B.kasten(p, q, l * .26, l * .74, 18.9, 21., 0., .02, 'dunkel', ohne='oulr')
        eikuppel(B, t, 1.62, 21.9, 3.4, .16, (12, 8, 6)[st], 7)
    if st < 2:
        P = B.lage(a, b)
        for z, v in ((8.6, .45), (17.4, .55)):
            B.kasten(a, b, 0., 2 * GX, z, z + .55, 0., v, 'stein', fase=.15)
        for u in (2.2, GX - 2.7, GX + 2.7, 2 * GX - 2.2):  # hohe Halbsäulen zwischen den Bögen
            B.kasten(a, b, u - .36, u + .36, 9.15, 17.4, 0., .42, 'stein', ohne='uo')
        for s in (-1, 1):  # blinde Bögen um die kleinen Fenster, Giebelschräge mit vorstehendem Rand
            u, h, x = GX + s * 5.3, 9., s
            if st == 0:
                n = 7
                for i in range(n):
                    w0, w1 = math.pi * i / n, math.pi * (i + 1) / n
                    k = lambda r, w, v: P(u + r * math.cos(w), 13.9 + r * math.sin(w), v)
                    N.flaeche([k(1.5, w0, .3), k(1.95, w0, .3), k(1.95, w1, .3), k(1.5, w1, .3)], 'stein')
                    N.flaeche([k(1.95, w0, .3), k(1.95, w0, 0), k(1.95, w1, 0), k(1.95, w1, .3)], 'stein')
                    N.flaeche([k(1.5, w0, 0), k(1.5, w0, .3), k(1.5, w1, .3), k(1.5, w1, 0)], 'stein')
                for e in (-1.72, 1.72):
                    B.kasten(a, b, u + e - .22, u + e + .22, 9.2, 13.9, 0., .3, 'stein', ohne='u')
            z0, z1, uo, um = 18.2, 18.3 + 8.9, GX + s * (GX + .3), GX
            for lo, hi, v0, v1 in ((-.1, .55, 0., .7),):
                q = [P(uo, z0 + lo, v1), P(um, z1 + lo, v1), P(um, z1 + hi, v1), P(uo, z0 + hi, v1)]
                N.flaeche(q if s < 0 else q[::-1], 'stein')
                q = [P(uo, z0 + hi, v1), P(um, z1 + hi, v1), P(um, z1 + hi, v0 - .6), P(uo, z0 + hi, v0 - .6)]
                N.flaeche(q if s < 0 else q[::-1], 'stein')
                q = [P(uo, z0 + lo, v0), P(um, z1 + lo, v0), P(um, z1 + lo, v1), P(uo, z0 + lo, v1)]
                N.flaeche(q if s < 0 else q[::-1], 'stein')
        # Nische mit der Christusfigur, sie durchstößt den Giebel
        N.quader(-2.3, SV - 1.9, 18., 2.3, SV + .6, 19., 'stein')
        for x in (-1, 1):
            N.quader(x * 1.75 - .5, SV - 1.75, 19., x * 1.75 + .5, SV + .6, 25.2, 'stein', ohne='uo')
        N.quader(-1.3, SV - .92, 19., 1.3, SV - .9, 25.8, 'schatten', ohne='uonew')
        ga, gb = (-2.45, SV - 1.8), (2.45, SV - 1.8)
        B.wand(ga, gb, 26.4, 'stein', [rund(2.45, 25.0, 2.5, .1, fuell=None, gewaende=None, tief=.85)], z0=25.1, ecke=0., giebel=2.4)
        for s in (-1, 1):
            N.flaeche([(s * 2.45, SV - 1.8, 25.1), (s * 2.45, SV + .6, 25.1), (s * 2.45, SV + .6, 26.4), (s * 2.45, SV - 1.8, 26.4)][::s], 'stein')
            p = [(s * 2.7, SV - 2., 26.2), (s * 2.7, SV + 3., 26.2), (0, SV + 3., 28.95), (0, SV - 2., 28.95)]
            B.dach(p if s > 0 else p[::-1], (0, 3) if s > 0 else (2, 3), 'schuppe', 'stein')
    # Vorhalle: drei weite Bögen, Brüstung, davor Stufen
    VY, VX = -45.2, 10.
    bo = lambda u: rund(u, .32, 3.9, 3.5, fuell='schatten', gewaende='stein', rahmen=.5, tief=1.6)
    B.wand((-VX, VY), (VX, VY), 8., 'quader', [bo(VX + d) for d in (-5.7, 0., 5.7)], ecke=0.)
    for s in (-1, 1):
        w = ((s * VX, VY), (s * VX, SV - .9))
        B.wand(*(w if s > 0 else w[::-1]), 8., 'quader', [bo(4.15)], ecke=0.)
    N.flaeche([(-VX, VY, 8.), (VX, VY, 8.), (VX, SV - .9, 8.), (-VX, SV - .9, 8.)], 'stein')
    ring = [(-VX, SV - .9), (-VX, VY), (VX, VY), (VX, SV - .9)]
    B.gesims(ring, 7.5, 'stein', .5, .6, zu=False)
    if st < 2:
        if st == 0:
            balustrade(B, ring, 8.1, 1.1, zu=False)
        for p, q in zip(ring, ring[1:]) if st else ():
            B.kasten(p, q, 0., math.dist(p, q), 8., 9.2, -.3, .05, 'stein', ohne='u')
        for u in (2.55, 7.15, 12.85, 17.45):
            B.kasten((-VX, VY), (VX, VY), u - .4, u + .4, 1.1, 7.3, 0., .4, 'stein', ohne='uo')
        for s in (-1, 1):  # Sockel der Reiter
            N.quader(s * 8.2 - 1.15, VY + .1, 8., s * 8.2 + 1.15, VY + 4.6, 10.2, 'stein', ohne='u')
    for i in range(3 if st == 0 else 1):
        N.quader(-VX - .5 - .4 * i, VY - .8 - .4 * i, UNTEN, VX + .5 + .4 * i, VY + .3, (.3 - .14 * i) if st == 0 else .3, 'stein', ohne='un')
    # Baukörper: vorderer Riegel, breiter Mittelteil mit Querhausgiebeln, darüber flache Steindächer
    XW, YA, YB = 25., -30., 8.
    XU = XW + (.4 if st < 2 else 0.)  # Dachüberstand am Querhausgiebel
    for s in (-1, 1):
        w = lambda p, q: (p, q) if s > 0 else (q, p)
        B.wand(*w((s * SX, SV), (s * SX, YA)), 17.57, 'quader', [dk(3., 9., 1.1, 2.6)], ecke=0.)
        B.wand(*w((s * SX, YA), (s * XW, YA)), 17.4, 'quader', [dk(2.25, 8.6, 1., 3.)], ecke=0.)
        L = YB - YA
        U = lambda y: y - YA if s > 0 else YB - y
        B.wand(*w((s * XW, YA), (s * XW, YB)), 17.4, 'quader', [R_(U(y), 3.2, 1.7, 4.4) for y in (-26., -21.8, -.6, 3.8)] + [R_(U(-11.), 8., 2.6, 5.4, rahmen=.45)] + [dk(U(y), 2., 1.2, 3.) for y in (-15., -7.)] + [dk(U(y), 12., .8, 1.8) for y in (-26., -21.8, -.6, 3.8)], ecke=0.)
        ga, gb = w((s * XW, -18.6), (s * XW, -3.4))
        B.wand(ga, gb, 19.4, 'quader', [], z0=17.4, giebel=6.4, ecke=0.)
        for y0, y1 in ((-18.6, -11.), (-3.4, -11.)):  # Dach des Querhauses
            p = [(s * XU, y0, 19.4), (s * 9., y0, 19.4), (s * 9., y1, 25.85), (s * XU, y1, 25.85)]
            B.dach(p if (y0 < y1) != (s > 0) else p[::-1], (3,) if (y0 < y1) != (s > 0) else (3,), 'schuppe', 'stein')
            q = [(s * XW, y0, 17.4), (s * 9., y0, 17.4), (s * 9., y0, 19.4), (s * XW, y0, 19.4)]
            N.flaeche(q if (y0 < y1) != (s > 0) else q[::-1], 'quader')
        B.wand(*w((s * XW, YB), (s * 21.5, YB)), 17.4, 'quader', [], ecke=0.)
        N.flaeche([(s * XW, YA, 17.4), (s * XW, YB, 17.4), (s * 9., YB, 18.), (s * 9., YA, 18.)][::s], 'dach')
        N.flaeche([(s * SX, SV, 17.57), (s * SX, YA, 17.57), (s * 9., YA, 18.), (s * 9., SV, 18.)][::s], 'dach')
        for ls, z in (([(s * SX, SV), (s * SX, YA), (s * XW, YA), (s * XW, YB)], 16.7),):
            ls = ls if s > 0 else ls[::-1]
            B.gesims(ls, z, 'stein', .5, .7, zu=False)
        B.gesims([(s * GX, SV), (s * SX, SV)] if s > 0 else [(s * SX, SV), (s * GX, SV)], 16.7, 'stein', .5, .7, zu=False)
        if st < 2:  # Strebepfeiler der Langseiten
            for y in (-29.2, -23.9, -19.4, -2.6, 1.6, 7.2):
                B.kasten(*w((s * XW, YA), (s * XW, YB)), U(y) - .6, U(y) + .6, UNTEN, 15.6, 0., .9, 'quader', ohne='u', fase=.8)
        # kleine Kuppeln
        for y in (-25., 3.):
            m = (s * 14.9, y)
            o = trommel(B, m, 5.5, 16.6, 26.4, 8, lambda l: [dk(l / 2 + d * .85, 20.2, 1.15, 2.9, gewaende=None, tief=.8) for d in (-1, 1)])
            B.gesims(o, 18.6, 'stein', .35, .5)
            B.gesims(o, 25.6, 'stein', .5, .8)
            if st < 2:
                for i in range(8):
                    p, q = o[i], o[(i + 1) % 8]
                    l = math.dist(p, q)
                    B.kasten(p, q, -.32, .32, 19., 25.6, -.1, .34, 'stein', ohne='uo')
                    B.kasten(p, q, l / 2 - .16, l / 2 + .16, 20.2, 23.2, -.4, .12, 'stein', ohne='uo')
            eikuppel(B, m, 5.75, 26.4, 10.2, 1.25, (28, 16, 8)[st], 13)
            laterne(B, m, .95, 36.9, 5.4, 3.6)
    # Langhaus und Chorarm unter Satteldächern, Vierung, große Kuppel
    for y0, y1 in ((SV - .7, -20.), (-2., 17.)):
        for s in (-1, 1):
            q = [(s * GX, y0, 13.), (s * GX, y1, 13.), (s * GX, y1, 18.4), (s * GX, y0, 18.4)]
            N.flaeche(q[::s], 'quader')
        B.sattel(GX, y0, y1, 18.4, 26.9, .3, 0., 'schuppe', 'stein', first=None)
    N.quader(-11.4, DM[1] - 11.4, 17., 11.4, DM[1] + 11.4, 27.4, 'quader', ohne='u')
    o = trommel(B, DM, 10.6, 27.2, 42.2, 16, lambda l: [dk(l / 2, 31.4, 2., 5.6, rahmen=.3, tief=1.)])
    B.gesims(o, 29.6, 'stein', .5, .6)
    B.gesims(o, 40.9, 'stein', .95, 1.3)
    if st < 2:
        for i in range(16):
            p, q = o[i], o[(i + 1) % 16]
            B.kasten(p, q, -.42, .42, 30.2, 40.6, -.1, .5, 'stein', ohne='uo')
    g = trommel(B, DM, 10.1, 42.2, 46.6, 16, lambda l: [dk(l / 2 + d * 1.12, 43.2, .78, 1.7, gewaende=None, tief=.9) for d in (-1, 0, 1)], 'stein')
    B.gesims(g, 46.2, 'stein', .55, .7)
    eikuppel(B, DM, 10.35, 46.8, 18.6, 2.5, (48, 24, 12)[st], 24)
    laterne(B, DM, 1.85, 66., 8.2, 5.6)
    # Chorrund: niedriger Umgang mit Kapellenfenstern, darüber die Apsis mit Zwerggalerie und Steinkegel
    n, CY = (14, 14, 8)[st], 16.
    K = lambda r, z=None: [(r * math.cos(math.pi * i / n), CY + r * math.sin(math.pi * i / n)) + (() if z is None else (z,)) for i in range(n + 1)]
    for r, z0, z1, ls in ((23.2, None, 11.6, lambda l: [R_(l / 2, 3.4, 2., 4.2, rahmen=.35)]), (12.6, 12., 21.6, lambda l: [dk(l / 2 + d * .95, 18.2, .62, 1.5, gewaende=None, tief=.7) for d in (-1, 0, 1)] + [R_(l / 2, 14.4, 1.1, 1.6)])):
        for i, (a, b) in enumerate(zip(K(r), K(r)[1:])):
            B.wand(a, b, z1, 'quader', ls(math.dist(a, b)) if st < 2 else [], z0=z0, ecke=.02)
            if st < 2 and r > 20 and i:
                B.kasten(a, b, -.6, .6, UNTEN, 10.4, -.2, .8, 'quader', ohne='u', fase=.8)
        B.gesims(K(r), z1 - .7, 'stein', .5, .7, zu=False)
    for s in (-1, 1):
        w = [(s * 21.5, YB), (s * 23.2, CY)]
        B.wand(*(w if s > 0 else w[::-1]), 11.6, 'quader', [], ecke=0.)
        N.flaeche([(s * 21.5, YB, UNTEN), (s * 21.5, YB, 17.4), (s * 9., YB, 17.4), (s * 9., YB, UNTEN)][::-s], 'quader')
        N.flaeche([(s * 21.5, YB, 11.6), (s * 23.2, CY, 11.6), (s * 12.6, CY, 15.4), (s * 12.6, YB, 15.4)][::s], 'dach')
    A, D, E = K(23.7, 11.5), K(12.6, 15.4), K(13.1, 21.6)
    for i in range(n):
        N.schraeg([A[i], A[i + 1], D[i + 1], D[i]], 'dach')
        N.schraeg([E[i], E[i + 1], (0, CY, 27.4)], 'schuppe')
    N.flaeche([(-13.1, CY, 21.6), (13.1, CY, 21.6), (0, CY, 27.4)], 'quader')
    N.quader(-12.6, CY - .3, 13., 12.6, CY, 21.6, 'quader', ohne='un')
    # Glockenturm hinter dem Chor, 84 m
    cy, T = 43.4, 6.2
    q = lambda t: [(-t, cy - t), (t, cy - t), (t, cy + t), (-t, cy + t)]
    o, u = q(T), q(4.7)
    for i in range(4):
        a, b = o[i], o[(i + 1) % 4]
        for z0, z1, ls in ((None, 20., [dk(T, 8., 1.2, 3.4)]), (20., 46., [dk(T + d * 2.1, z, 1., 3.6) for z in (25., 36.) for d in (-1, 1)]), (46., 65., [dk(T + d * 3.1, 49.4, 2.2, 10.4, gewaende='stein', rahmen=.3, tief=1.3) for d in (-1, 0, 1)])):
            B.wand(a, b, z1, 'quader', ls, z0=z0, ecke=0.)
        if st < 2:
            for x in (.75, 2 * T - .75):
                B.kasten(a, b, x - .75, x + .75, UNTEN, 62.6, 0., .5, 'quader', ohne='uo')
        a, b = u[i], u[(i + 1) % 4]
        B.wand(a, b, 73.4, 'stein', [dk(4.7 + d * 1.75, 67.2, .95, 3.4, gewaende=None, tief=.45) for d in (-2, -1, 0, 1, 2)], z0=65., ecke=0.)
    for r_, z, v, h in ((o, 19.4, .35, .8), (o, 45.4, .5, .9), (o, 63.6, .95, 1.5), (u, 72.4, .6, 1.)):
        B.gesims(r_, z, 'stein', v, h)
    N.flaeche([(x, y, 65.) for x, y in o], 'stein')
    N.flaeche([(x, y, 73.4) for x, y in u], 'stein')
    if st < 2:
        for x, y in q(5.4):
            N.dreh([(.7, 65.), (.7, 68.), (.95, 68.2), (.5, 69.6), (0, 70.6)], 'stein', n=8, mitte=(x, y), zu=False)
    eikuppel(B, (0, cy), 4.5, 73.4, 6.2, .5, (20, 12, 8)[st], 9)
    B.kreuz(0, cy, 79.8, 3.4, 'stein', .5)
    return N


def sacre_coeur(lib, aus):
    LAT, LON, NORD = 48.886772, 2.343019, 355.5
    M = Mal('sacre-coeur', lib, aus, name='Sacré-Cœur', gross=2.8, atlas=(2048, 1024, 512), orm=True, glatt=30.)
    alt = dict(einfarbig=True, streu=True, schmutz=.35, var=.09, streifen=.4, patina=.06, kante=.012, dreck=(.26, .25, .225))
    stoffe(M, 'quader', 'stein', 'schuppe', 'dach', 'unter', 'blei', 'glas', 'dunkel', 'schatten', 'gruen',
           quader=lambda n: M.foto(n, 'large_sandstone_blocks_01', 3.0, hell=.60, farbe=(1.03, 1., .93), **alt),
           stein=lambda n: M.foto(n, 'Rock019', 2.6, hell=.62, farbe=(1.03, 1., .93), **alt),
           schuppe=lambda n: M.foto(n, 'sandstone_blocks_05', 2.2, hell=.56, farbe=(1.03, 1., .93), **alt),
           dach=lambda n: M.farbton(n, (.46, .45, .42), rau=.85, schmutz=.4, var=.12, streifen=.3, kante=0, dichte=.5),
           schatten=lambda n: M.farbton(n, (.10, .092, .08), rau=.95, schmutz=0, var=.1, streifen=0, kante=0, dichte=.3),
           gruen=lambda n: M.farbton(n, (.20, .37, .30), rau=.6, schmutz=.5, var=.16, streifen=.6, kante=0, dichte=2.))
    docken(M, hell=.6, farbe=(1.03, 1., .93))
    pferde = [] if getattr(M, 'probe', False) else reiter(M)
    for st in (0, 1, 2):
        N, F, Q = herzform(M, 'herz%d' % st, st), Figuren(M, 'stein', (900, 160, 0)), M.netz('reiter%d' % st)
        F.figur(0., SV - 1.35, 19., 5.2, 0.)
        for i, s in enumerate((-1, 1)):
            for j, (ob, n) in enumerate(pferde):
                if n[st]:
                    m = Q.marke()
                    Q.aus(M.dezimiere(ob, n[st], 'r%d_%d_%d' % (st, i, j)), 'gruen')
                    Q.v[m:] = [(x * 1.25 + s * 8.2, y * 1.25 - 43.1, z * 1.25 + 10.2) for x, y, z in Q.v[m:]]
        M.stufe(st, [N, F.netz(st), Q])
    w = welt(LAT, LON, NORD)
    um = [(-10.6, -46.6), (10.6, -46.6), (10.6, -37), (20.8, -36.4), (20.8, -30.4), (25.9, -30.4), (25.9, 8.2), (23.6, 16)] + [(24. * math.cos(math.pi * k / 8), 16 + 24. * math.sin(math.pi * k / 8)) for k in range(1, 4)] + [(6.8, 40.), (6.8, 50.2)]
    um += [(-x, y) for x, y in um[2:][::-1]]
    M.fertig(LAT, LON, NORD, front=175.5, wikidata='Q28785', name_lokal='Basilique du Sacré-Cœur', deckt=['basilique-du-sacre-coeur', 'sacre-coeur'], sicht=7000, grund=[w(*p) for p in um])


ALLE = {'notre_dame': notre_dame, 'sacre_coeur': sacre_coeur}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2:] or ALLE:
        ALLE[w_](a[0], a[1])
