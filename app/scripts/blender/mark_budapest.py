# Budapest: Parlament an der Donau mit Kuppel (16 Rippen), zwei weißen Türmen, den beiden Sitzungsblöcken mit je vier Dachtürmen, Eckbauten und Arkaden.
# Grundriss aus der Karte, Höhen und Fensterreihen aus der Frontalaufnahme S/mark/europa/ref/budapest/p1.jpg (0,0526 m je Bildpunkt des Ausschnitts), Ostseite nach p2, p3. Achsen: +x Kossuth-Platz, -x Donau, +y Norden; z = 0 Terrasse.
# Aufruf: blender -b --factory-startup -P mark_budapest.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import boden, stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402

A = -2.45                                                        # Symmetrieachse in y
U = -5.6                                                         # Kai unter der Ufermauer


def halb(s, a, b):
    """Wand a -> b der Nordhälfte (y ab der Achse gemessen); s = -1: gespiegelt in der Südhälfte, wieder mit der Außenseite rechts"""
    p, q = (a[0], A + s * a[1]), (b[0], A + s * b[1])
    return (p, q) if s > 0 else (q, p)


def licht(B, P, u, z, b, h, v=.06, mat='glas', spitz=.62):
    """Bogenfenster als Scheibe; h bis zum Scheitel, spitz: Höhe des Bogens / Breite (0: Rechteck)"""
    w, k = b / 2, b * spitz
    p = [(-w, z), (w, z)] + ([(w, z + h - k), (w * .72, z + h - k * .38), (0, z + h), (-w * .72, z + h - k * .38), (-w, z + h - k)] if spitz and B.st == 0 and b > .6 else [(w, z + h - k), (0, z + h), (-w, z + h - k)] if spitz and (b > 1.3 or B.st == 0) else [(w, z + h), (-w, z + h)])
    B.q([P(u + x, y, v) for x, y in p], mat)


def bogenband(B, P, u, z, w, d=.28, v=.24, hoch=.62):
    """Vorstehender Bogen über einer Öffnung der halben Breite w, Kämpfer z"""
    if B.st:
        return
    h = 2 * w * hoch
    i = [(-w, z), (-w * .72, z + h * .62), (0, z + h), (w * .72, z + h * .62), (w, z)]
    e = 1 + d / w
    o = [(x * e, z + (y - z) * (h + d * 1.2) / h) for x, y in i]
    for k in range(4):
        B.q([P(u + i[k + 1][0], i[k + 1][1], v), P(u + o[k + 1][0], o[k + 1][1], v), P(u + o[k][0], o[k][1], v), P(u + i[k][0], i[k][1], v)], 'stein')
        if getattr(B, 'aussen', False):
            B.q([P(u + o[k][0], o[k][1], v), P(u + o[k + 1][0], o[k + 1][1], v), P(u + o[k + 1][0], o[k + 1][1], 0), P(u + o[k][0], o[k][1], 0)], 'stein')
        if d > .25:                                               # nur große Bögen zeigen ihre Dicke von unten
            B.q([P(u + i[k][0], i[k][1], v), P(u + i[k + 1][0], i[k + 1][1], v), P(u + i[k + 1][0], i[k + 1][1], 0), P(u + i[k][0], i[k][1], 0)][::-1], 'stein')


def gitter(B, P, u0, u1, z, h, v=.2, b=.9, mat='bruestung'):
    if B.st < 2:
        k = max(1, round((u1 - u0) / b / 4))
        B.q([P(u0, z, v), P(u1, z, v), P(u1, z + h, v), P(u0, z + h, v)], mat, [(0, 0), (k, 0), (k, 1), (0, 1)])


def strebe(B, P, u, zf, zo, t, b=1., spitze=5.2, stufen=((0, 1.), (.42, .72), (.72, .46))):
    """Abgetreppter Strebepfeiler vor der Wand mit Fiale; t: Tiefe am Fuß"""
    st, h = B.st, zo - zf
    if st == 2:
        return
    k = b / 2
    ls = ((0, .8),) if st else stufen if t > 1.2 or len(stufen) < 3 else (stufen[0], (.55, .55))
    for i, (a, f) in enumerate(ls):
        z0, z1, v = zf + h * a, zf + h * (ls[i + 1][0] if i + 1 < len(ls) else 1), t * f
        klotz(B, P, u - k, u + k, z0, z1, 0, v, 'quader', 'huo')
        n = t * ls[i + 1][1] if i + 1 < len(ls) else 0.
        B.q([P(u - k, z1, v), P(u + k, z1, v), P(u + k, z1 + (v - n) * 1.2, n), P(u - k, z1 + (v - n) * 1.2, n)], 'stein')
        if v - n > .15:
            for s in (-1, 1):
                B.q([P(u + s * k, z1, n), P(u + s * k, z1, v), P(u + s * k, z1 + (v - n) * 1.2, n)][::-s], 'stein')
    if spitze:
        x, y, _ = P(u, 0, .1)
        d = P(1, 0, 0), P(0, 0, 0)
        B.fiale(x, y, zo - .3, b * .86, spitze, ax=(d[0][0] - d[1][0], d[0][1] - d[1][1]), blume=False)


def giebel(B, P, u, w, z, h, tief=5., rose=.62, bahnen=5, mat='ziegel', v=.12):
    """Ziergiebel vor dem Dach mit Fensterband und Vierpass, dahinter ein kleines Satteldach"""
    p = lambda x, y, t=v: P(u + x, y, t)
    B.q([p(-w, z), p(w, z), p(0, z + h)], 'stein')
    B.q([p(w, z, -.4), p(-w, z, -.4), p(0, z + h, -.4)], 'stein')
    for s in (-1, 1):
        B.q([p(s * w, z), p(s * w, z, -.4), p(0, z + h, -.4), p(0, z + h)][::s], 'stein')
        B.N.schraeg([p(s * w * .86, z, -.3), p(s * w * .86, z, -tief), p(0, z + h * .84, -tief), p(0, z + h * .84, -.3)][::s], mat)
    if tief > 9:
        B.q([p(w * .86, z, -tief), p(-w * .86, z, -tief), p(0, z + h * .84, -tief)], mat)
    if B.st < 2:
        if rose:
            r = rose
            B.q([p(r * math.cos(a), z + h * .52 + r * math.sin(a), v + .04) for a in [math.pi / 4 * (i + .5) for i in range(8)]][::1 if B.st == 0 else 2], 'dunkel')
        for i in range(bahnen) if B.st == 0 else ():
            x = (i - (bahnen - 1) / 2) * w * 1.36 / bahnen
            licht(B, P, u + x, z + .1, w * .8 / bahnen, (h * .30 if rose else h * .72 * (1 - abs(x) / w)), v + .04, 'dunkel')
    if B.st == 0:
        l = math.hypot(w, h)
        for s in (-1, 1):
            B.krabben(p(s * w, z, 0), p(0, z + h, 0), (s * h / l, w / l), P, max(3, round(l / .9)), .42)
        B.kreuzblume(p(0, z + h, 0.), 1.4 if w > 2.3 else 1.2)


def dachturm(B, x, y, w0, z0, w1, z1, oben, mat='ziegel', helm='kupfer'):
    """Steiler Dachturm über einer Gebäudeecke: Ziegelstumpf, offene Metalllaterne, dünne Spitze"""
    N, st, h = B.N, B.st, oben - z1
    e = lambda w, z: [(x + sx * w, y + sy * w, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a, b = e(w0, z0), e(w1, z1)
    for i in range(4):
        N.schraeg([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], mat)
    q = math.sqrt(2)
    dr = lambda pr, n, m=helm: N.dreh(pr, m, n=n, mitte=(x, y), zu=False)
    if st == 2:
        return dr([(w1, z1), (w1 * .7, z1 + h * .3), (0, oben)], 3)
    if st == 1:
        return dr([(w1 * 1.1, z1), (w1 * .8, z1 + h * .27), (.16, z1 + h * .75), (0, oben)], 4)
    dr([(w1 * q, z1 - .1), (w1 * 1.35, z1 + .25), (w1 * 1.35, z1 + .6), (w1 * .95, z1 + .8), (w1 * .85, z1 + h * .27), (w1 * .62, z1 + h * .33), (.24, z1 + h * .72), (.09, z1 + h * .86), (.09, oben)], 6)
    dr([(.02, z1 + h * .80), (.34, z1 + h * .82), (.02, z1 + h * .84)], 5)
    for k in range(4):
        c, s = math.cos(math.pi / 2 * k), math.sin(math.pi / 2 * k)
        P = lambda u, z, v: (x + c * v - s * u, y + s * v + c * u, z)
        licht(B, P, 0, z1 + 1., w1 * .55, h * .19, w1 * .93, 'dunkel')
        t = w1 * .92
        B.N.dreh([(.13, z1 + .3), (.13, z1 + h * .24), (0, z1 + h * .36)], helm, n=3, mitte=(x + (c - s) * t, y + (s + c) * t), zu=False)


# ---------- Fassaden ----------
HOCH = {'strasse': 22.4, 'eck': 22.6, 'ufer': 22.6}


def front(B, a, b, n, art='strasse', z0=-.6, enden=(True, True), tief=1.1, dach=True, fuss=True):
    """Fassade in n Achsen. strasse: Trakte (vier Fensterreihen, durchbrochene Attika, Pyramidendach je Achse), eck: Eckbauten (große Maßwerkfenster, Zwerggalerie), ufer: obere Hälfte über der Arkade"""
    st, P, l, H = B.st, B.lage(a, b), math.dist(a, b), HOCH[art]
    pl, t = B.M.plan((b[1] - a[1], a[0] - b[0], 0.)), l / n
    if art != 'ufer':
        B.N.wand(a, b, z0, H + (2.1 if art == 'eck' else 0), 'quader', plan=pl)
        if st == 0:
            klotz(B, P, 0, l, z0, 2.7, 0, .22, 'buckel', 'hsu')
    for i in range(n):
        m = t * (i + .5)
        if st < 2 and art != 'ufer':
            for s in (-1, 1):
                if st == 0:
                    licht(B, P, m + s * .62, 1.1, .72, 1.1, .26, 'dunkel', 0)
                    licht(B, P, m + s * .60, 4.8, .95, 3.2)
                    licht(B, P, m + s * .80, 10.3, 1.05, 2.0, .05, 'glas', 0)
            if st == 1:
                licht(B, P, m, 4.8, 2.1, 3.2, .05, 'glas', 0)
                licht(B, P, m, 10.3, 2.5, 2.0, .05, 'glas', 0)
            bogenband(B, P, m, 6.9, 1.42)
        if art == 'eck' and st < 2:
            for s in (-1, 1):
                licht(B, P, m + s * .72, 14.5, 1.12, 4.3)
            B.q([P(m + .52 * math.cos(math.tau * (k + .5) / 6), 19.4 + .52 * math.sin(math.tau * (k + .5) / 6), .06) for k in range(6)], 'glas')
            bogenband(B, P, m, 17.7, 1.72, .32, .30, .80)
        elif st < 2:
            for x in (-1.5, 0., 1.5) if art == 'ufer' else (-1.08, 1.08):
                licht(B, P, m + x, 14.3, 1.05 if art == 'ufer' else 1.35, 4.6)
                bogenband(B, P, m + x, 18.1 if art == 'ufer' else 18.05, .60 if art == 'ufer' else .78, .2, .2)
    if st < 2:
        gitter(B, P, 0, l, 13.2, 1.1, .3, .55, 'docke')
        gitter(B, P, 0, l, H + (.3 if art != 'eck' else 2.1), 1.1 if art != 'eck' else .9, .3)
    if st == 0:
        for z, h, v in ((3.3, .3, .3), (12.8, .4, .42), (H - .4, .7, .5)):
            if z > 5 or art != 'ufer':
                klotz(B, P, 0, l, z, z + h, 0, v, 'stein', 'hso')
        B.fries(P, 0, l, H - 2.1, H - .9, .05)
    if art == 'eck' and st < 2:                                   # Zwerggalerie vor dem Dach
        k = round(l / 1.12)
        for i in range(k) if st == 0 else ():
            licht(B, P, l * (i + .5) / k, H + .45, .59, 1.5, .05, 'dunkel', .5)
        if st == 1:
            licht(B, P, l / 2, H + .5, l * .94, 1.3, .05, 'dunkel', 0)
    for i in range(0 if enden[0] else 1, n + (1 if enden[1] else 0)):
        strebe(B, P, min(l - .5, max(.5, t * i)), z0 if fuss else 13., H, tief, 1. if art != 'ufer' else .8, 5.6 if art == 'eck' else 4.6)
    if dach and art != 'eck' and st < 2:                          # Pyramidendach über jeder Achse
        for i in range(n):
            m, w, z = t * (i + .5), t * .43, H + .2
            s = P(m, z + 4.9, -2.6)
            r = [P(m - w, z, -.5), P(m + w, z, -.5), P(m + w, z, -4.8), P(m - w, z, -4.8)]
            for k in (0, 1, 3):
                B.N.schraeg([r[k], r[(k + 1) % 4], s], 'ziegel')
    return P


def kasten(B, x0, x1, y0, y1, z0, z1, mat='quader', deckel=None):
    for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))):
        B.N.wand(a, b, z0, z1, mat)
    if deckel:
        B.q([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], deckel)


def first(B, x0, x1, y0, y1, z, h, mat='ziegel', walm=0.):
    """Satteldach über einem Rechteck, First längs der langen Seite; walm: Rückstand der Firstenden"""
    S = B.N.schraeg
    if y1 - y0 >= x1 - x0:
        m = (x0 + x1) / 2
        p, q = (m, y0 + walm, z + h), (m, y1 - walm, z + h)
        S([(x1, y0, z), (x1, y1, z), q, p], mat), S([(x0, y1, z), (x0, y0, z), p, q], mat)
        S([(x0, y0, z), (x1, y0, z), p], mat if walm else 'stein'), S([(x1, y1, z), (x0, y1, z), q], mat if walm else 'stein')
    else:
        m = (y0 + y1) / 2
        p, q = (x0 + walm, m, z + h), (x1 - walm, m, z + h)
        S([(x0, y0, z), (x1, y0, z), q, p], mat), S([(x1, y1, z), (x0, y1, z), p, q], mat)
        S([(x0, y1, z), (x0, y0, z), p], mat if walm else 'stein'), S([(x1, y0, z), (x1, y1, z), q], mat if walm else 'stein')


def mansarde(B, x0, x1, y0, y1, z, h, e, mat='ziegel', kamm=True):
    """Steiles Walmdach mit flacher Kupferfläche und eisernem Firstkamm; e: Rücksprung"""
    a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    b = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]
    for i in range(4):
        j = (i + 1) % 4
        B.N.schraeg([(*a[i], z), (*a[j], z), (*b[j], z + h), (*b[i], z + h)], mat)
        if B.st < 2:
            B.q([(*b[i], z + h), (*b[j], z + h), (*b[j], z + h + .5), (*b[i], z + h + .5)], 'kupfer')
        if B.st == 0 and kamm:
            k = round(math.dist(b[i], b[j]) / 2.4)
            B.q([(*b[i], z + h + .5), (*b[j], z + h + .5), (*b[j], z + h + 1.5), (*b[i], z + h + 1.5)], 'kamm', [(0, 0), (k, 0), (k, 1), (0, 1)])
    t = z + h + (.5 if B.st < 2 else 0)
    B.q([(*p, t) for p in b], 'kupfer')


# ---------- Kuppel ----------
def ring16(r, k, dreh=0.):
    w = math.tau * (k + dreh) / 16
    return (r * math.cos(w), A + r * math.sin(w))


KUPPEL = [(12.15, 54.6), (12.1, 57.5), (11.65, 61.), (10.8, 64.), (9.6, 66.7), (8.1, 69.), (6.4, 70.9), (4.7, 72.2), (3.1, 72.9)]


def kuppel(B):
    st, N = B.st, B.N
    n = 16 if st < 2 else 8
    pt = lambda r, k: ring16(r, k * 16 / n, .5)
    # Unterbau und Umgang
    for k in range(n):
        a, b = pt(18.8, k), pt(18.8, k + 1)
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, 22., 37.2, 'quader')
        if st < 2:
            licht(B, P, l / 2, 31.2, 2.6, 5.2, .06, 'glas')
            bogenband(B, P, l / 2, 34.6, 1.5, .3, .25)
        N.schraeg([(*a, 37.2), (*b, 37.2), (*pt(13., k + 1), 39.4), (*pt(13., k), 39.4)], 'ziegel')
        a, b = pt(13., k), pt(13., k + 1)
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, 32.5 if st == 0 else 38., 54.8, 'quader')
        if st < 2:
            licht(B, P, l / 2, 38.6, 2.5, 5.6, .06, 'fensterg')
            bogenband(B, P, l / 2, 42.4, 1.5, .3, .28)
            B.q([P(l / 2 + 1.25 * math.cos(math.tau * (i + .5) / 10), 47.7 + 1.25 * math.sin(math.tau * (i + .5) / 10), .08) for i in range(0, 10, 1 if st == 0 else 2)], 'dunkel')
            if st == 0:
                for i in range(10):                               # Rosenring
                    w0, w1 = math.tau * (i + .5) / 10, math.tau * (i + 1.5) / 10
                    c = lambda r, w, v: P(l / 2 + r * math.cos(w), 47.7 + r * math.sin(w), v)
                    B.q([c(1.25, w0, .22), c(1.62, w0, .22), c(1.62, w1, .22), c(1.25, w1, .22)], 'stein')
                for i in range(6):
                    w = math.pi * i / 3
                    B.q([P(l / 2 + x, 47.7 + y, .12) for x, y in ((-.09 * math.sin(w), .09 * math.cos(w)), (1.2 * math.cos(w) - .09 * math.sin(w), 1.2 * math.sin(w) + .09 * math.cos(w)), (1.2 * math.cos(w) + .09 * math.sin(w), 1.2 * math.sin(w) - .09 * math.cos(w)), (.09 * math.sin(w), -.09 * math.cos(w)))][::-1], 'stein')
                for z, h, v in ((44.6, .35, .3), (50.4, .5, .45), (54.3, .5, .5)):
                    klotz(B, P, 0, l, z, z + h, 0, v, 'stein', 'hso')
                for i in range(5):
                    licht(B, P, l / 2 + (i - 2) * .78, 51.2, .52, 2.6, .07, 'dunkel')
            else:
                licht(B, P, l / 2, 51.2, 3.7, 2.4, .07, 'dunkel', 0)
            gitter(B, P, 0, l, 54.8, 1.1, .3, .5)
    # Strebepfeiler und Bögen
    for k in range(16) if st < 2 else ():
        x, y = ring16(1., k, .5)
        d = (x, y - A)
        o = (0., A)
        q = (-d[1], d[0])
        F = lambda u, z, v: (o[0] + d[0] * (13. + v) + q[0] * u, o[1] + d[1] * (13. + v) + q[1] * u, z)
        klotz(B, F, -.62, .62, 38. if st else 34., 54.6, -.2, 1.25, 'stein', 'hu')
        B.fiale(*F(0, 0, .75)[:2], 54.6, 1.05, 5.8, ax=q, blume=False)
        if st == 0:
            G = lambda u, z, v: F(u, z, v + 5.2)
            klotz(B, G, -.6, .6, 26., 41., 0., 1.5, 'stein', 'hu')
            B.fiale(*G(0, 0, .75)[:2], 41., 1.05, 5.6, ax=q, blume=False)
            B.strebebogen(0., A, d, 18.4, 36.2, 14., 43.2, b=.8, hoch=1.6)
        elif k % 2 == 0:
            B.fiale(*F(0, 0, 6.)[:2], 37., 1.1, 9., ax=q, blume=False)
    # Schale mit Rippen
    pr = KUPPEL if st == 0 else KUPPEL[::2] if st == 1 else [KUPPEL[0], KUPPEL[3], KUPPEL[6], KUPPEL[8]]
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        for k in range(n):
            N.schraeg([(*pt(r0, k), z0), (*pt(r0, k + 1), z0), (*pt(r1, k + 1), z1), (*pt(r1, k), z1)], 'schale' if z1 < 71. or st else 'blei')
    if st < 2:
        for k in range(16):
            w = math.tau * (k + .5) / 16
            c, s = math.cos(w), math.sin(w)
            R = lambda r, u, z: (c * r - s * u, A + s * r + c * u, z)
            for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
                b0, b1, e = .30 + .012 * r0, .30 + .012 * r1, .20
                B.q([R(r0 + e, -b0, z0), R(r0 + e, b0, z0), R(r1 + e, b1, z1 + .1), R(r1 + e, -b1, z1 + .1)], 'blei')
                if st == 0:
                    for t in (-1, 1):
                        B.q([R(r0 - .1, t * b0, z0), R(r0 + e, t * b0, z0), R(r1 + e, t * b1, z1 + .1), R(r1 - .1, t * b1, z1)][::-t], 'blei')
            if st == 0:                                           # Gauben und Zierspitzen am dunklen Kranz
                w2 = math.tau * k / 16
                c2, s2 = math.cos(w2), math.sin(w2)
                Q = lambda r, u, z: (c2 * r - s2 * u, A + s2 * r + c2 * u, z)
                B.q([Q(7.9, -.75, 69.), Q(7.9, .75, 69.), Q(7.5, 0, 71.)], 'blei')
                for t in (-1, 1):
                    B.q([Q(7.9, t * .75, 69.), Q(6., 0, 71.), Q(7.5, 0, 71.)][::t], 'blei')
                N.dreh([(.16, 69.), (.14, 71.), (.3, 71.3), (0, 72.6)], 'blei', n=3, mitte=R(7.2, 0, 0)[:2], zu=False)
    c = (0., A)
    if st == 2:
        return N.dreh([(3.1, 72.9), (1.8, 75.), (2., 80.), (0, 94.)], 'blei', n=5, mitte=c, zu=False)
    N.dreh([(3.2, 72.8), (3.3, 73.3), (2., 73.9), (1.75, 75.2), (2.2, 76.2), (2.2, 76.9), (1.45, 77.), (1.35, 81.4), (1.7, 81.8), (1.15, 82.8), (.62, 87.4), (.2, 92.), (.34, 92.4), (.08, 92.8), (.08, 96.4)] if st == 0 else [(3.1, 72.9), (1.8, 75.2), (2.2, 76.4), (1.5, 77.), (1.5, 82.), (.2, 92.), (0, 96.4)], 'blei', n=8 if st == 0 else 6, mitte=c, zu=False)
    if st == 0:
        N.dreh([(0, 94.), (.32, 94.4), (0, 94.8)], 'blei', n=5, mitte=c, zu=False)
        for k in range(8):
            w = math.pi / 4 * k
            P = lambda u, z, v: (math.cos(w) * v - math.sin(w) * u, A + math.sin(w) * v + math.cos(w) * u, z)
            licht(B, P, 0, 77.6, .62, 3.3, 1.36, 'dunkel')
            N.dreh([(.15, 76.8), (.15, 80.6), (0, 83.)], 'blei', n=3, mitte=P(0, 0, 2.05)[:2], zu=False)


# ---------- Türme und Mittelbau an der Donau ----------
def stock(B, c, w, z0, z1, z2=None, licht_=(1.3, 1., 5.), eck=None, mat='quader', umgang=True):
    """Quadratisches Turmgeschoss mit je einem Maßwerkfenster, Umgang und Eckfialen. eck: (Abstand der Fiale, Breite, Fuß, Höhe)"""
    for k in range(4):
        dx, dy = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
        P = lambda u, z, v=0.: (c[0] + dx * (w + v) - dy * (u - w), c[1] + dy * (w + v) + dx * (u - w), z)
        B.q([P(0, z0), P(2 * w, z0), P(2 * w, z1), P(0, z1)], mat)
        if B.st == 2:
            continue
        b, u, h = licht_
        licht(B, P, w, z0 + u, b, h, .06, 'fensterg' if b > 1 else 'dunkel')
        bogenband(B, P, w, z0 + u + h - b * .62, b / 2 + .12, .22, .2)
        if B.st == 0:
            for s in (-1, 1):                                     # Blenden neben dem Fenster
                g = w - b / 2 - .5
                if g > .5:
                    m = w + s * (w + b / 2 + .3) / 2
                    B.blende(P, m - g / 2, m + g / 2, z0 + u, z1 - .9, .04, .9)
            klotz(B, P, -.3, 2 * w + .3, z1 - .5, z1, 0, .3, 'stein', 'hso')
        if umgang:
            gitter(B, P, -.3, 2 * w + .3, z1, 1., .3, .7)
    B.q([(c[0] + x * w, c[1] + y * w, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'stein')
    if eck and B.st < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                e, b, z, h = eck
                B.fiale(c[0] + sx * e, c[1] + sy * e, z, b, h, blume=False)


def flussturm(B, s):
    """Weißer Turm neben der Loggia: Schaft mit Balkonfenster, vier sich verjüngende Geschosse, durchbrochener Helm mit Standbild"""
    st, N, q = B.st, B.N, B.q
    c, w = (-33.1, A + s * 21.9), 4.
    for k in range(4):
        dx, dy = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
        P = lambda u, z, v=0.: (c[0] + dx * (w + v) - dy * (u - w), c[1] + dy * (w + v) + dx * (u - w), z)
        q([P(0, U if k != 1 else 18., 0), P(2 * w, U if k != 1 else 18., 0), P(2 * w, 27.6, 0), P(0, 27.6, 0)], 'quader')
        if st < 2 and k != 1:
            for x in (-.62, .62):
                licht(B, P, w + x, 5.3, 1., 3.2)
                licht(B, P, w + x, 10.6, .95, 2., .05, 'glas', 0)
            licht(B, P, w, 14.9, 2.1, 5.4)
            bogenband(B, P, w, 7.4, 1.4)
            bogenband(B, P, w, 18.9, 1.25, .5, .5, .9)
        if st == 0:
            if k != 1:
                klotz(B, P, w - 2., w + 2., 13.1, 13.5, 0, .95, 'stein', 'h')
                gitter(B, P, w - 2., w + 2., 13.5, 1.1, .9, .55, 'docke')
                licht(B, P, w, 1.3, 1.2, 1.1, .05, 'dunkel', 0)
            for z in (3.3, 9.3, 24.4):
                klotz(B, P, 0, 2 * w, z, z + .4, 0, .35, 'stein', 'hso')
            for i in range(7):
                licht(B, P, w + (i - 3) * .95, 25.2, .55, 2., .06, 'dunkel')
        if st < 2:
            gitter(B, P, -.2, 2 * w + .2, 27.6, 1.2, .35, .7)
            for x in (.1, 2 * w - .1):                            # Eckstreben
                strebe(B, P, x, U if k != 1 else 20., 24.6, 1.5, 1.3, 0)
    q([(c[0] + x * w, c[1] + y * w, 27.6) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'stein')
    for sx in (-1, 1) if st < 2 else ():
        for sy in (-1, 1):
            B.fiale(c[0] + sx * 4.1, c[1] + sy * 4.1, 24.6, 1.25, 11.2, blume=False)
            if st == 0:                                           # Strebebögen über Eck
                d = (sx * .7071, sy * .7071)
                B.strebebogen(c[0], c[1], d, 5.4, 28.4, 3.9, 32.6, b=.5, hoch=.9)
    stock(B, c, 3.05, 27.6, 37.5, licht_=(1.7, 1.3, 6.4), eck=(3.0, .95, 32.5, 9.2))
    stock(B, c, 2.6, 37.5, 44., licht_=(1.3, 1.2, 4.), eck=(2.6, .85, 41., 8.))
    stock(B, c, 2.15, 44., 49.8, licht_=(.95, 1.2, 3.9), eck=(2.15, .75, 47.4, 6.4))
    stock(B, c, 1.75, 49.8, 52.6, licht_=(.8, .8, 1.8), umgang=False, eck=(1.7, .6, 50.6, 4.6))
    N.dreh([(1.95, 52.6), (.22, 64.2)], 'stein', n=8 if st == 0 else 4, mitte=c, zu=False)
    if st == 0:
        for k in range(8):
            w = math.pi / 4 * k
            d = (math.cos(w), math.sin(w))
            P = lambda u, z, v: (c[0] + d[0] * v - d[1] * u, c[1] + d[1] * v + d[0] * u, z)
            q([P(0, 52.6, 1.9), P(0, 52.6, 2.25), P(0, 64.2, .5), P(0, 64.2, .2)], 'krabbe', [(0, .3), (0, .7), (12, .7), (12, .3)])
    N.dreh([(.5, 64.), (.55, 64.4), (.22, 64.6), (.42, 65.6), (.5, 66.1), (.2, 66.5), (.24, 66.9), (0, 67.3)] if st == 0 else [(.4, 64.2), (.4, 66.), (0, 67.3)], 'blei', n=6 if st == 0 else 3, mitte=c, zu=False)


def mittelbau(B):
    """Donaufront zwischen den Türmen: sieben Achsen mit offener Loggia und sieben Giebeln"""
    st, q = B.st, B.q
    a, b = (-36.4, A + 17.7), (-36.4, A - 17.7)
    P, l = B.lage(a, b), math.dist(a, b)
    n, t = 7, l / 7
    B.N.wand(a, b, U, 13.6, 'quader')
    bo = [dict(u=t * (i + .5), z=15.2, b=4.2, h=6.4, bogen='spitz', fuell=None, tief=1.1, fein=4, steil=.55) for i in range(n)]
    B.N.wand(a, b, 13.6, 24.9, 'quader', bo if st == 0 else ())
    if st == 0:
        B.N.wand((-32.6, a[1]), (-32.6, b[1]), 15.2, 24.5, 'warm')
        q([P(0, 15.2, 0), P(l, 15.2, 0), P(l, 15.2, -3.8), P(0, 15.2, -3.8)], 'stein')
        q([P(0, 24.4, 0), P(0, 24.4, -3.8), P(l, 24.4, -3.8), P(l, 24.4, 0)], 'warm')
    R = B.lage((-32.6, a[1]), (-32.6, b[1]))
    for i in range(n):
        m = t * (i + .5)
        if st < 2:
            for x in (-1., 1.) if st else (-1.05, 0., 1.05):
                licht(B, P, m + x, 10.6, .8, 2., .05, 'glas', 0)
            for x in (-.6, .6):
                licht(B, P, m + x, 5.3, 1., 3.2)
            bogenband(B, P, m, 7.4, 1.4)
        if st == 1:
            licht(B, P, m, 15.2, 4.2, 8.6, .04, 'tief')
        if st == 0:
            for x in (-1.1, 0., 1.1):
                licht(B, R, m + x, 17.6, .95, 3.6, .05, 'glas')
            q([R(m + .55 * math.cos(math.tau * k / 8), 22.3 + .55 * math.sin(math.tau * k / 8), .05) for k in range(8)], 'glas')
            for x in (-.62, .62):
                licht(B, P, m + x, 1.4, .8, 1.1, .26, 'dunkel', 0)
            bogenband(B, P, m, 21.6, 2.12, .34, .3, .55)
            gitter(B, P, m - 2.1, m + 2.1, 13.9, 1.1, .1, .55, 'docke')
        giebel(B, P, m, 2.25, 27.4, 4.2, 6., .55, 0)
        if st < 2:
            for j in range(5) if st == 0 else ():
                licht(B, P, m + (j - 2) * .88, 25.3, .5, 2., .16, 'dunkel')
    q([P(0, 24.9, .1), P(l, 24.9, .1), P(l, 27.5, .1), P(0, 27.5, .1)], 'stein')
    if st == 0:
        klotz(B, P, 0, l, U, 2.7, 0, .22, 'buckel', 'hsu')
        for z, h in ((3.3, .3), (9.3, .3), (13.2, .5), (24.6, .5)):
            klotz(B, P, 0, l, z, z + h, 0, .4, 'stein', 'hso')
        for i in range(1, n):                                     # Säulen der Loggia und Statuen davor
            x, y, _ = P(t * i, 0, .12)
            B.N.dreh([(.62, 15.2), (.42, 15.7), (.40, 21.), (.66, 21.7)], 'stein', n=6, mitte=(x, y), zu=False)
            strebe(B, P, t * i, 23., 27., .55, .7, 4.2, ((0, 1.),))
    first(B, -36., -20., A - 17.9, A + 17.9, 27.2, 4.6)
    for s in (1, -1):                                             # Flanken hinter den Türmen
        B.N.wand(*halb(s, (-20., 25.7), (-30., 25.7)), 0., 27., 'quader')
    q([(-30., A - 25.7, 27.), (-20., A - 25.7, 27.), (-20., A + 25.7, 27.), (-30., A + 25.7, 27.)], 'kupfer')
    B.N.wand((-20., A - 25.7), (-20., A + 25.7), 22., 27., 'quader')


def sitzung(B, s):
    """Block über dem Sitzungssaal: Fenster und Giebel an allen Seiten, steiles Dach, vier Ecktürme mit hohen grünen Spitzen"""
    st = B.st
    X, Y, cy = 15.6, 14.3, A + s * 61.15
    e = [(-X, cy - Y), (X, cy - Y), (X, cy + Y), (-X, cy + Y)]
    for k in range(4):
        a, b = e[k], e[(k + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        pl = B.M.plan((b[1] - a[1], a[0] - b[0], 0.))
        B.N.wand(a, b, 19., 36.6, 'quader', plan=pl)
        t = (l - 12.4) / 3
        for i in range(3):
            m = 6.2 + t * (i + .5)
            if st < 2:
                licht(B, P, m, 25.4, 3., 6.2, .06, 'fensterg')
                bogenband(B, P, m, 29.7, 1.75, .35, .35, .66)
                for x in (-1.05, 0, 1.05) if st == 0 else (0,):
                    licht(B, P, m + x, 33.2, .62 if st == 0 else 2.8, 1.8, .06, 'dunkel', .5 if st == 0 else 0)
            if st == 0:
                giebel(B, P, m, 1.95, 36.6, 3.4, 3.2, .5, 0)
                for x in (-t / 2 + .25, t / 2 - .25):
                    licht(B, P, m + x, 33.2, .5, 1.8, .06, 'dunkel')
            if i:
                strebe(B, P, 6.2 + t * i, 20., 36.6, .7, .8, 4., ((0, 1.),))
        if st == 0:
            klotz(B, P, 5., l - 5., 32.3, 32.7, 0, .3, 'stein', 'hso')
            klotz(B, P, 5., l - 5., 35.6, 36.6, 0, .4, 'stein', 'hso')
        gitter(B, P, 5., l - 5., 36.6, 1.3, .3)
    mansarde(B, -X + 1.2, X - 1.2, cy - Y + 1.2, cy + Y - 1.2, 36.4, 10.8, 5.2)
    for x, y in e:
        c = (x - math.copysign(2.4, x), y - math.copysign(2.4, y - cy))
        w = 2.95
        for k in range(4):
            dx, dy = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
            P = lambda u, z, v=0.: (c[0] + dx * (w + v) - dy * (u - w), c[1] + dy * (w + v) + dx * (u - w), z)
            aussen = (dx * x > 0 or dy * (y - cy) > 0)
            B.q([P(0, 19. if aussen else 36., 0), P(2 * w, 19. if aussen else 36., 0), P(2 * w, 40.4, 0), P(0, 40.4, 0)], 'quader')
            if st == 0:
                if aussen:
                    for u in (-.85, 0., .85):
                        licht(B, P, w + u, 33.2, .5, 2.)
                    klotz(B, P, 0, 2 * w, 36.4, 37., 0, .4, 'stein', 'hso')
                for u in (-.32, .32):
                    licht(B, P, w + u, 38., .46, 2.1, .06, 'dunkel')
                for u in (-1.6, 1.6):
                    licht(B, P, w + u, 38., .8, 1.2, .06, 'dunkel')
                klotz(B, P, 0, 2 * w, 40., 40.5, 0, .25, 'stein', 'hso')
            if st < 2:
                giebel(B, P, w, 1.5, 40.4, 2.6, .8, .34 if st == 0 else 0, 0, 'stein')
        for sx in (-1, 1) if st < 2 else ():
            for sy in (-1, 1):
                B.fiale(c[0] + sx * w * .92, c[1] + sy * w * .92, 39.6, .7, 3.8, blume=False)
        dachturm(B, *c, 2.35, 40.2, 1.05, 49.4, 62.4)
    B.N.dreh([(.09, 47.5), (.07, 58.)], 'blei', n=3, mitte=(0., cy), zu=False) if st < 2 else None


def eckbau(B, s):
    """Eckbau am Nord- oder Südende: fünf Achsen zu Donau und Platz, in der Mitte der Stirn ein vorspringender Giebelbau"""
    st = B.st
    y0, y1, X = 102.6, 126.3, 32.3
    front(B, *halb(s, (-X, y1), (-X, y0)), 5, 'eck', z0=U, tief=2.3)
    front(B, *halb(s, (X, y0), (X, y1)), 5, 'eck', tief=1.5)
    front(B, *halb(s, (X, y1), (7.5, y1)), 5, 'eck', enden=(True, False) if s > 0 else (False, True), tief=1.5)
    front(B, *halb(s, (-7.5, y1), (-X, y1)), 5, 'eck', enden=(False, True) if s > 0 else (True, False), tief=1.5)
    front(B, *halb(s, (-X, y0), (-22.6, y0)), 2, 'eck', enden=(False, False), tief=1.)
    front(B, *halb(s, (22.6, y0), (X, y0)), 2, 'eck', enden=(False, False), tief=1.)
    for x in (-7.5, 7.5):
        B.N.wand(*(halb(s, (x, y1), (x, y1 + 6.1)) if x > 0 else halb(s, (x, y1 + 6.1), (x, y1))), -.6, 26., 'quader')
    a, b = halb(s, (7.5, y1 + 6.1), (-7.5, y1 + 6.1))
    P, l = B.lage(a, b), 15.
    tore = [dict(u=u, z=-.5, b=w, h=h, bogen='spitz', fuell=None, tief=1.4, fein=4, steil=.55) for u, w, h in ((7.5, 4.6, 5.6), (2.4, 2.6, 5.2), (12.6, 2.6, 5.2))]
    B.N.wand(a, b, -.6, 26., 'quader', tore if st == 0 else ())
    q = (-1 if b[0] < a[0] else 1)
    if st == 0:
        R = lambda u, z, v=0.: P(u, z, v - 3.4)
        B.q([R(0, -.4), R(l, -.4), R(l, 10.), R(0, 10.)], 'warm')
        B.q([P(0, 9.8, 0), P(0, 9.8, -3.4), P(l, 9.8, -3.4), P(l, 9.8, 0)], 'warm')
        B.q([P(0, .1, 0), P(l, .1, 0), P(l, .1, -3.4), P(0, .1, -3.4)], 'stein')
        licht(B, R, 7.5, 0.1, 2.4, 4.6, .06, 'holz')
        for u, w, h in ((7.5, 2.3, 5.1), (2.4, 1.3, 4.7), (12.6, 1.3, 4.7)):
            bogenband(B, P, u, h, w, .4, .35, .55)
        for z, h, v in ((9.6, .4, .4), (12.8, .4, .42), (22.2, .7, .5)):
            klotz(B, P, 0, l, z, z + h, 0, v, 'stein', 'hso')
        for u in (4.9, 10.1):
            strebe(B, P, u, -.5, 23., 1.3, 1., 6.)
    elif st == 1:
        for u, w, h in ((7.5, 4.6, 8.), (2.4, 2.6, 6.6), (12.6, 2.6, 6.6)):
            licht(B, P, u, -.5, w, h, .05, 'tief')
    if st < 2:
        for u, k in ((7.5, 3), (2.4, 1), (12.6, 1)):
            for i in range(k):
                licht(B, P, u + (i - (k - 1) / 2) * 1.35, 14.4, 1.1, 5.6)
            bogenband(B, P, u, 19.2, .75 * k + .1, .35, .35, .8 if k == 1 else .5)
        gitter(B, P, 0, l, 13.2, 1.1, .3, .55, 'docke')
        for u in (.2, l - .2):
            strebe(B, P, u, -.5, 24., 1.4, 1.2, 9.)
    giebel(B, P, 7.5, 6.6, 26., 10.4, 14., 1.5, 4)
    if st == 0:                                                   # Rosenring im Giebel
        for i in range(8):
            w0, w1 = math.pi / 4 * i, math.pi / 4 * (i + 1)
            c = lambda r, w: P(7.5 + r * math.cos(w), 26. + 10.4 * .52 + r * math.sin(w), .3)
            B.q([c(1.5, w0), c(1.95, w0), c(1.95, w1), c(1.5, w1)], 'stein')
    ya, yb = sorted((A + s * y0, A + s * y1))
    B.q([(-X, ya, 24.4), (X, ya, 24.4), (X, yb, 24.4), (-X, yb, 24.4)], 'kupfer')
    mansarde(B, -X + .8, -8.6, ya + .8, yb - .8, 24.4, 7.6, 4.2)
    mansarde(B, 8.6, X - .8, ya + .8, yb - .8, 24.4, 7.6, 4.2)
    m = (ya + yb) / 2
    first(B, -10., 10., m - 6.5, m + 6.5, 24.4, 6.5)
    for x in (-X, X):
        for y in (ya, yb):
            c = (x - math.copysign(2.3, x), y - math.copysign(2.3, y - m))
            dachturm(B, *c, 2.05, 24.6, 1.15, 33.4, 42.4, helm='eisen')
            for k in range(4) if st < 2 else ():                  # Giebel der Eckachsen
                dx, dy = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
                if dx * x > 0 or dy * (y - m) > 0:
                    P = lambda u, z, v=0.: (c[0] + dx * (2.3 + v) - dy * u, c[1] + dy * (2.3 + v) + dx * u, z)
                    giebel(B, P, 0, 2.1, 24.7, 4.3, 1.6, .45, 0)


def arkade(B, s):
    """Donauseite zwischen Mittelbau und Eckbau: fünf, drei, fünf Bogenöffnungen, dazwischen zwei Giebelachsen; dahinter die Wand des Umgangs"""
    st, q = B.st, B.q
    y0, y1 = 25.4, 102.6
    a, b = halb(s, (-22.8, y1), (-22.8, y0))
    P, l = B.lage(a, b), y1 - y0
    t, g = 5.05, (l - 13 * 5.05) / 2
    us, u = [], 0.
    for i in range(15):
        w = g if i in (5, 9) else t
        us.append((u + w / 2, w, i in (5, 9)))
        u += w
    B.N.wand(a, b, U if st == 2 else 0., 2.9, 'quader')
    bo = [dict(u=m, z=2.9, b=3.9, h=6.2, bogen='spitz', fuell=None, tief=1., fein=5, steil=.62) for m, _, _ in us]
    B.N.wand(a, b, 2.9, HOCH['ufer'], 'quader', bo if st == 0 else ())
    R = lambda u, z, v=0.: P(u, z, v - 4.6)
    if st == 0:
        q([R(0, 2.9), R(l, 2.9), R(l, 12.7), R(0, 12.7)], 'warm')
        q([P(0, 2.9, 0), P(l, 2.9, 0), P(l, 2.9, -4.6), P(0, 2.9, -4.6)], 'stein')
        q([P(0, 12.6, 0), P(0, 12.6, -4.6), P(l, 12.6, -4.6), P(l, 12.6, 0)], 'warm')
    if st == 0:                                                   # Stirnwände des Umgangs
        q([P(0, 2.9, -4.6), P(0, 2.9, 0), P(0, 12.7, 0), P(0, 12.7, -4.6)][::-1], 'warm')
        q([P(l, 2.9, 0), P(l, 2.9, -4.6), P(l, 12.7, -4.6), P(l, 12.7, 0)][::-1], 'warm')
    for i, (m, w, gross) in enumerate(us):
        if st == 1:
            licht(B, P, m, 2.9, 3.9, 8.7, .04, 'tief')
        if st == 0:
            bogenband(B, P, m, 9.1, 1.98, .32, .28, .62)
            for x in (-.75, .75):                                 # gekuppelte Fenster in jeder Achse, darüber das runde Vierpassfenster
                licht(B, R, m + x, 4.2, 1.1, 4.4, .06, 'glas' if i != 7 else 'holz')
            q([R(m + .62 * math.cos(math.pi * (k + .5) / 3), 10.2 + .62 * math.sin(math.pi * (k + .5) / 3), .06) for k in range(6)], 'glas')
            if i:
                x, y, _ = P(m - w / 2, 0, .05)
                B.N.dreh([(.78, 2.9), (.74, 3.8), (.60, 8.5), (.84, 9.2)], 'stein', n=6, mitte=(x, y), zu=False)
        if st < 2 and not gross:
            for x in (-1.5, 0., 1.5):
                licht(B, P, m + x, 14.3, 1.05, 4.5)
                bogenband(B, P, m + x, 18.05, .6, .2, .2)
        elif st < 2:
            licht(B, P, m, 14.3, 1.7, 4.8)
            bogenband(B, P, m, 18., 1., .5, .5, .9)
        z = HOCH['ufer']
        if gross:
            giebel(B, P, m, 2.7, z + .3, 6.2, 5., 0, 5)
            for x in (-w / 2, w / 2):
                strebe(B, P, m + x, 0., z, 1.5, 1., 5.6)
        elif st < 2:
            r = [P(m - 2.1, z + .2, -.5), P(m + 2.1, z + .2, -.5), P(m + 2.1, z + .2, -4.8), P(m - 2.1, z + .2, -4.8)]
            for k in (0, 1, 3):
                B.N.schraeg([r[k], r[(k + 1) % 4], P(m, z + 5.1, -2.7)], 'ziegel')
        if i and i not in (5, 6, 9, 10):
            strebe(B, P, m - w / 2, 12.9, z, .7, .8, 4.4, ((0, 1.),))
    if st < 2:
        gitter(B, P, 0, l, 13.2, 1.1, .3, .55, 'docke')
        gitter(B, P, 0, l, HOCH['ufer'] + .3, 1.1, .3)
    if st == 0:
        for z, h, v in ((12.8, .4, .42), (HOCH['ufer'] - .4, .7, .5)):
            klotz(B, P, 0, l, z, z + h, 0, v, 'stein', 'hso')
        B.fries(P, 0, l, 20.5, 21.7, .05)
    # Terrasse mit Freitreppe vor den drei mittleren Bögen
    if st < 2:
        m = us[7][0]
        T = -13.2                                                 # Abstand der Ufermauer von der Arkade (nach außen: +)
        F = lambda u, z, v: P(u, z, v)
        v1 = -T
        for u0, u1 in ((0, m - 7.6), (m + 7.6, l)):
            q([F(u0, U, v1), F(u1, U, v1), F(u1, 0, v1), F(u0, 0, v1)], 'quader')
            q([F(u0, 0, 0), F(u0, 0, v1), F(u1, 0, v1), F(u1, 0, 0)], 'pflaster')
            gitter(B, P, u0, u1, 0., 1.1, v1, .55, 'docke')
        n = 12 if st == 0 else 1
        for i in range(n):                                        # untere Treppe im Einschnitt
            va, vb = v1 - 9. * i / n, v1 - 9. * (i + 1) / n
            za, zb = U + (0 - U) * i / n, U + (0 - U) * (i + 1) / n
            if n > 1:
                q([F(m - 7.6, za, va), F(m + 7.6, za, va), F(m + 7.6, zb, va), F(m - 7.6, zb, va)], 'stein')
                q([F(m - 7.6, zb, va), F(m + 7.6, zb, va), F(m + 7.6, zb, vb), F(m - 7.6, zb, vb)], 'stein')
            else:
                q([F(m - 7.6, za, va), F(m + 7.6, za, va), F(m + 7.6, zb, vb), F(m - 7.6, zb, vb)], 'stein')
        q([F(m - 7.6, 0, v1 - 9.), F(m + 7.6, 0, v1 - 9.), F(m + 7.6, 0, 0), F(m - 7.6, 0, 0)], 'pflaster')
        q([F(m - 7.6, 0, 3.8), F(m + 7.6, 0, 3.8), F(m + 7.6, 2.9, 0), F(m - 7.6, 2.9, 0)], 'stein')
        for x, z in ((m - 7.6, 1), (m + 7.6, -1)):
            q([F(x, U, v1), F(x, 0, v1), F(x, 0, v1 - 9.)][::-z], 'quader')


def ostseite(B):
    """Platzseite: Hoftrakte, vorspringender Ostbau mit dem Haupteingang (drei Bogentore, Giebel, Walmdach)"""
    st, q = B.st, B.q
    for s in (1, -1):
        front(B, *halb(s, (22.7, 36.), (22.7, 102.6)), 14, enden=(False, False) if st else (True, True))
        # Eckturm im Winkel
        front(B, *halb(s, (27.1, 32.1), (27.1, 36.)), 1, dach=False)
        front(B, *halb(s, (27.1, 36.), (22.7, 36.)), 1, dach=False, enden=(False, False))
        c = (24.4, A + s * 33.4)
        kasten(B, 22.2, 27., c[1] - 2.7, c[1] + 2.7, 20., 24.6, deckel='kupfer')
        for k in range(4) if st < 2 else ():
            dx, dy = ((0, -1), (1, 0), (0, 1), (-1, 0))[k]
            P = lambda u, z, v=0.: (c[0] + dx * (2.5 + v) - dy * u, c[1] + dy * (2.8 + v) + dx * u, z)
            giebel(B, P, 0, 2.1, 24.6, 4.2, 1.4, .45, 0)
        dachturm(B, *c, 2.2, 24.6, 1.2, 36.5, 47., helm='eisen')
        front(B, *halb(s, (60.4, 32.1), (27.1, 32.1)), 7, enden=(False, False))
        front(B, *halb(s, (60.4, 38.6), (60.4, 32.1)), 1, enden=(False, False), dach=False)
        front(B, *halb(s, (75.7, 38.6), (60.4, 38.6)), 3, enden=(True, True))
        front(B, *halb(s, (75.7, 14.4), (75.7, 38.6)), 5, enden=(False, False))
        ya, yb = sorted((A + s * 14.4, A + s * 38.6))
        first(B, 62.4, 74., ya, yb, 22.5, 6.2, walm=4.)
        ya, yb = sorted((A + s * 20., A + s * 32.1))
        first(B, 26., 62.5, ya + .2, yb - .2, 22.5, 5.4)
        # Trakte: Dächer an Donau und Platz, dazwischen flach
        ya, yb = sorted((A + s * 25., A + s * 102.6))
        first(B, -22.4, -11., ya, yb, 22.5, 5.2)
        first(B, 11., 22.4, ya, yb, 22.5, 5.2)
        q([(-11., ya, 22.55), (11., ya, 22.55), (11., yb, 22.55), (-11., yb, 22.55)], 'kupfer')
        ya, yb = sorted((A + s * 18., A + s * 48.))
        first(B, -8., 8., ya, yb, 22.2, 9.5)
    # Mittelstück mit Vorhalle
    X, w = 81.2, 14.4
    a, b = (X, A - w), (X, A + w)
    P, l = B.lage(a, b), 2 * w
    tor = [dict(u=l / 2 + x, z=0., b=5.2, h=5.4, bogen='spitz', fuell=None, tief=1.6, fein=5, steil=.55) for x in (-7.4, 0., 7.4)]
    B.N.wand(a, b, -.6, 25.2, 'quader', tor if st == 0 else ())
    B.N.wand((X, A + w), (75.7, A + w), -.6, 25.2, 'quader')
    B.N.wand((75.7, A - w), (X, A - w), -.6, 25.2, 'quader')
    if st == 0:
        R = lambda u, z, v=0.: P(u, z, v - 5.)
        q([R(0, 0), R(l, 0), R(l, 9.6), R(0, 9.6)], 'warm')
        q([P(0, 9.4, 0), P(0, 9.4, -5.), P(l, 9.4, -5.), P(l, 9.4, 0)], 'warm')
        for x in (-7.4, 0., 7.4):
            licht(B, R, l / 2 + x, 0.1, 2.6, 5., .06, 'holz')
            bogenband(B, P, l / 2 + x, 5.4, 2.65, .5, .4, .55)
        for i in range(6):                                        # Freitreppe
            klotz(B, P, 2.5, l - 2.5, -.6, .02 - .1 * i, .3 + .45 * i, .75 + .45 * i, 'stein', 'hu')
        for z, h, v in ((10., .4, .4), (12.8, .4, .42), (22.2, .7, .5)):
            klotz(B, P, 0, l, z, z + h, 0, v, 'stein', 'hso')
        k = 28
        for i in range(k):
            licht(B, P, l * (i + .5) / k, 23.3, .5, 1.6, .06, 'dunkel')
    elif st == 1:
        for x in (-7.4, 0., 7.4):
            licht(B, P, l / 2 + x, 0., 5.2, 8.2, .05, 'tief')
    for i in range(7) if st < 2 else ():
        m = l * (i + .5) / 7
        for x in (-.72, .72):
            licht(B, P, m + x, 14.4, 1.1, 5.2)
        bogenband(B, P, m, 18.8, 1.6, .3, .3, .72)
    for u in (.3, l / 2 - 3.7, l / 2 + 3.7, l - .3):
        strebe(B, P, u, -.5, 25., 1.5, 1.1, 6.)
    if st < 2:
        gitter(B, P, 0, l, 13.2, 1.1, .3, .55, 'docke')
        gitter(B, P, 0, l, 25.2, 1.1, .3)
        for u in (2.2, l - 2.2):
            giebel(B, P, u, 2., 25.2, 4., 4., .45, 0)
    mansarde(B, 61., X - .8, A - w + .8, A + w - .8, 25., 7.4, 4.4)
    first(B, 16., 64., A - 9., A + 9., 24., 8.)
    q([(16., A - 32., 22.55), (76., A - 32., 22.55), (76., A + 32., 22.55), (16., A + 32., 22.55)], 'kupfer')
    q([(-22.6, A - 26., 22.55), (22.7, A - 26., 22.55), (22.7, A + 26., 22.55), (-22.6, A + 26., 22.55)], 'kupfer')


def bau(B):
    kuppel(B)
    mittelbau(B)
    for s in (1, -1):
        flussturm(B, s)
        sitzung(B, s)
        eckbau(B, s)
        arkade(B, s)
    ostseite(B)


def parlament(lib, aus):
    lat, lon, nord = 47.507116, 19.045635, 6.45
    M = Mal('hungarian-parliament-building', lib, aus, name='Hungarian Parliament Building', gross=3., atlas=(2048, 1536, 512))  # mittlere Stufe größer: Sie allein trägt Gerätestufe 0 und den Blick von Buda
    stein = dict(hell=.86, farbe=(1.05, 1., .94), schmutz=.30, var=.08, streifen=.30, patina=.05, kante=0, dreck=(.10, .085, .070))
    stoffe_gotik(M, stein, gitterhell=.92)
    M.foto('quader', 'eu_hell', 4.8, einfarbig=True, **stein)
    M.foto('fensterg', 'eu_fenster', 4.5, hell=.075, farbe=(1.08, 1., .92), schmutz=.25, var=.12, streifen=.2, kante=0, rau=.75)
    M.foto('buckel', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .50, 'schmutz': .45})
    M.foto('warm', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .29, 'farbe': (1.17, 1., .76), 'schmutz': .4})  # Rückwand der Arkaden: im Foto deutlich dunkler und wärmer als die Front
    M.foto('pflaster', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .40, 'streifen': 0, 'dichte': .3})
    M.foto('docke', 'eu_glatt', 4.8, einfarbig=True, gitter=(4, 1., .13, .16), dichte=.5, **{**stein, 'hell': .60})
    M.foto('ziegel', 'clay_roof_tiles_03', 2.4, einfarbig=True, hell=.105, farbe=(1.70, .82, .68), schmutz=.30, var=.14, streifen=.25, patina=.05, kante=0, dreck=(.05, .04, .04))
    M.foto('schale', 'clay_roof_tiles_03', 2.4, einfarbig=True, hell=.110, farbe=(1.74, .78, .70), schmutz=.20, var=.10, streifen=.20, patina=0, kante=0, dreck=(.05, .04, .04))
    M.foto('kupfer', 'eu_schar', 2.6, einfarbig=True, hell=.22, farbe=(.86, 1.06, .92), schmutz=.4, var=.2, streifen=.3, patina=.1, kante=0)
    M.foto('blei', 'eu_schar', 2.6, einfarbig=True, hell=.065, farbe=(1., 1., 1.02), schmutz=.3, var=.15, streifen=.3, patina=.05, kante=0)
    M.farbton('eisen', (.075, .085, .078), rau=.7, schmutz=.4, var=.2, streifen=.3, kante=0, dichte=1.)
    M.foto('kamm', 'eu_glatt', 4.8, einfarbig=True, gitter=(4, 1., .12, .06), hell=.10, farbe=(.95, 1., .92), dichte=.4, kante=0)
    M.farbton('glas', (.040, .030, .026), rau=.55, schmutz=.2, var=.25, streifen=.1, kante=0, dichte=1.)
    M.farbton('tief', (.10, .085, .062), rau=.9, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('dunkel', (.028, .024, .022), rau=.95, schmutz=.3, var=.15, streifen=.1, kante=0, dichte=.6)
    M.farbton('holz', (.13, .055, .028), rau=.6, schmutz=.3, var=.15, streifen=.2, kante=0, dichte=1.)
    for st in (0, 1, 2):
        B = Gotik(M, 'parlament%d' % st, st)
        bau(B)
        stufe(M, st, B.N, (.08, .5, 2.))
    w = weltpunkt(lat, lon, nord)
    ring = [(-42., -106.), (-37., -134.), (-9., -134.), (-9., -139.), (9., -139.), (9., -134.), (36., -134.), (36., -101.), (28., -101.), (28., -44.), (78., -44.), (78., -20.), (84., -20.), (84., 15.), (78., 15.), (78., 39.), (28., 39.), (28., 96.), (36., 96.), (36., 129.), (9., 129.), (9., 134.), (-9., 134.), (-9., 129.), (-37., 129.), (-42., 101.)]
    M.fertig(lat, lon, nord, wikidata='Q11282', name_lokal='Országház', sicht=6000, **boden([w(*p) for p in ring], 104., rand=3., saum=6.))


if __name__ == '__main__':
    a = argumente()
    parlament(a[0], a[1])
