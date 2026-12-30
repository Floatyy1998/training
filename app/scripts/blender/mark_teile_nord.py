# Gemeinsame Bausteine für Edinburgh, Heidelberg, Kopenhagen und Amsterdam (mark_edinburgh.py, mark_heidelberg.py, mark_kopenhagen.py, mark_amsterdam.py). Achsen wie überall: x quer, y längs, z oben.
import math

from mark import zufall
from typ_kirchen import UNTEN, Bau


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def seiten(ring):
    """Kanten eines Rings gegen den Uhrzeigersinn: außen rechts der Laufrichtung"""
    return list(zip(ring, ring[1:] + ring[:1]))


def kreisring(m, r, n, ab=0.):
    return [(m[0] + r * math.cos(ab + 2 * math.pi * i / n), m[1] + r * math.sin(ab + 2 * math.pi * i / n)) for i in range(n)]


def satt(B, p, q, halb, z0, z1, ue=.4, og=.2, mat='dach', unter='unter', walm=(0., 0.), hl=None):
    """Satteldach mit First von p nach q (x, y); halb: halbe Breite (hl: links andere), z0 Traufe, z1 First, ue Überstand, og am Ortgang, walm: Einzug des Firsts an beiden Enden (Walmdach)"""
    L = math.dist(p, q)
    dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    P = lambda u, v, z: (p[0] + dx * u + dy * v, p[1] + dy * u - dx * v, z)          # v > 0 rechts des Firsts
    a, b = -og, L + og
    wa, wb = max(walm[0], .0), max(walm[1], .0)
    for s in (1, -1):
        h = halb if s > 0 or hl is None else hl
        k = (z1 - z0) / h
        t = [P(a, s * (h + ue), z0 - k * ue), P(b, s * (h + ue), z0 - k * ue), P(b - wb - (og if wb else 0), 0, z1), P(a + wa + (og if wa else 0), 0, z1)]
        B.dach(t if s > 0 else t[::-1], (0, 1, 3) if s > 0 else (1, 2, 3), mat, unter)
    for w, u, um, f in ((wa, a, a + wa + og, 1), (wb, b, b - wb - og, -1)):
        if w:
            hr, h2 = halb + ue, (halb if hl is None else hl) + ue
            k = (z1 - z0) / halb * ue
            t = [P(u, -h2, z0 - k), P(u, hr, z0 - k), P(um, 0, z1)]
            B.dach(t if f > 0 else t[::-1], (0,) if f > 0 else (1,), mat, unter)


def spitze(B, x, y, z0, z1, r, mat, n=4, ab=math.pi / 4):
    """Pyramide mit n Seiten; r: Halbmesser der Ecken"""
    k = [(x + r * math.cos(ab + 2 * math.pi * i / n), y + r * math.sin(ab + 2 * math.pi * i / n), z0) for i in range(n)]
    for i in range(n):
        B.N.schraeg([k[i], k[(i + 1) % n], (x, y, z1)], mat) if n < 9 else B.N.flaeche([k[i], k[(i + 1) % n], (x, y, z1)], mat)


def fiale(B, x, y, z0, b, h, mat='stein', schaft=.45, knauf=True):
    """Gotisches Türmchen: Schaft, Kranz, steile Spitze, Knospe. Fern nur eine Spitze"""
    r = b / 2
    zs = z0 + h * schaft
    if B.st == 2:
        spitze(B, x, y, z0, z0 + h, r * 1.4, mat)
        return
    B.N.quader(x - r, y - r, z0, x + r, y + r, zs, mat, ohne='o' if B.st else '')
    if B.st == 0:
        B.N.quader(x - r * 1.3, y - r * 1.3, zs - b * .25, x + r * 1.3, y + r * 1.3, zs, mat)
    spitze(B, x, y, zs, z0 + h, r * 1.3, mat)
    if B.st == 0 and knauf:
        B.N.quader(x - r * .42, y - r * .42, z0 + h * .93, x + r * .42, y + r * .42, z0 + h * .93 + r * .7, mat)


def strebe(B, a, b, u, z1, t=1.2, w=.9, mat='stein', turm=0., z0=UNTEN):
    """Strebepfeiler vor der Wand a -> b mit zwei Absätzen; turm: Höhe der Fiale darüber"""
    zm = z0 + (z1 - z0) * .55
    if B.st == 2:
        return
    B.kasten(a, b, u - w / 2, u + w / 2, z0, zm, 0, t, mat, ohne='u', fase=t * .35)
    B.kasten(a, b, u - w / 2 * .85, u + w / 2 * .85, zm, z1, 0, t * .62, mat, ohne='u', fase=0 if turm else t * .5)
    if turm:
        x, y, _ = B.lage(a, b)(u, 0, t * .31)
        fiale(B, x, y, z1, min(w * .8, t * .6), turm, mat)


def spitzfenster(u, z, b, h, masswerk='stein', **kw):
    """Gotisches Fenster mit Mittelpfosten, Kreis und Bleifeldern"""
    return {**dict(u=u, z=z, b=b, h=h, bogen='spitz', fuell='glas', gewaende='stein', rahmen=.22, masswerk=masswerk, eisen='blei', tief=.45), **kw}


def eck8(B, mitte, r, z0, z1, mat, n=8, deckel=False):
    B.eck([(r, z0), (r, z1)], mat, mitte, n=n)
    if deckel:
        B.N.flaeche([(x, y, z1) for x, y in B.ringn(r, mitte, n)], mat)


def brustwehr(B, ring, z, h=1.1, d=.45, mat='stein', zinne=0., zu=True):
    """Geschlossene Brüstung innen und außen, auf Wunsch mit Zinnen der Höhe zinne"""
    k = seiten(ring) if zu else list(zip(ring, ring[1:]))
    for a, b in k:
        L = math.dist(a, b)
        P, f = B.lage(a, b), B.N.flaeche
        hh = h + (zinne * .5 if B.st else 0)
        f([P(0, z), P(L, z), P(L, z + hh), P(0, z + hh)], mat)
        f([P(L, z, -d), P(0, z, -d), P(0, z + hh, -d), P(L, z + hh, -d)], mat)
        f([P(0, z + hh), P(L, z + hh), P(L, z + hh, -d), P(0, z + hh, -d)], mat)
        if zinne and B.st == 0:
            n = max(1, round(L / 1.9))
            w = L / n
            for i in range(n):
                B.kasten(a, b, (i + .2) * w, (i + .8) * w, z + h, z + h + zinne, -d, 0, mat, ohne='u')
                f([P((i + .8) * w, z + h, -d), P((i + .2) * w, z + h, -d), P((i + .2) * w, z + h + zinne, -d), P((i + .8) * w, z + h + zinne, -d)], mat)


def huelle(M, name, st, **kw):
    return Bau(M, name + str(st), st, **kw)


def abschluss(M, netze, kaefig=(.1, .4, 1.4)):
    for st in (0, 1, 2):
        M.stufe(st, netze(st), kaefig=kaefig[st])


def flaechig(B, ring, z, mat):
    B.N.flaeche([(x, y, z) for x, y in ring], mat)


def gauben(B, p, q, halb, z0, z1, n, hoch=1.9, breit=1.2, wo=.35, mat='putz', dach='dach', beide=True, rand=2.):
    """Kleine Gauben mit Fenster auf einem Satteldach p -> q: wo: Lage zwischen Traufe und First"""
    if B.st == 2 or n < 1:
        return
    L = math.dist(p, q)
    dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    for s in (1, -1) if beide else (1,):
        for i in range(n):
            u = rand + (L - 2 * rand) * (i + .5) / n
            v0 = halb * (1 - wo)                                 # Abstand vom First, an der die Stirn steht
            z = z0 + (z1 - z0) * wo - .1
            t = min(v0, hoch / ((z1 - z0) / halb) + .3)
            c = (p[0] + dx * u + s * dy * v0, p[1] + dy * u - s * dx * v0)
            a, b = (c[0] - s * dx * breit / 2, c[1] - s * dy * breit / 2), (c[0] + s * dx * breit / 2, c[1] + s * dy * breit / 2)
            P, f = B.lage(a, b), B.N.flaeche
            f([P(0, z), P(breit, z), P(breit, z + hoch), P(0, z + hoch)], mat)
            f([P(.16, z + .25, .03), P(breit - .16, z + .25, .03), P(breit - .16, z + hoch - .2, .03), P(.16, z + hoch - .2, .03)], 'glas')
            f([P(0, z, -t), P(0, z), P(0, z + hoch), P(0, z + hoch, -t)], mat)
            f([P(breit, z), P(breit, z, -t), P(breit, z + hoch, -t), P(breit, z + hoch)], mat)
            m = breit / 2
            sp = z + hoch + breit * .45
            f([P(0, z + hoch), P(breit, z + hoch), P(m, sp)], mat)
            tt = t + breit * .5
            B.dach([P(breit + .12, z + hoch - .1, .12), P(breit + .12, z + hoch - .1, -tt), P(m, sp, -tt), P(m, sp, .12)], (0, 3), dach)
            B.dach([P(-.12, z + hoch - .1, -tt), P(-.12, z + hoch - .1, .12), P(m, sp, .12), P(m, sp, -tt)], (0, 1), dach)


def schornstein(B, x, y, z0, z1, b=.9, t=.6, mat='ziegel', n=2):
    if B.st == 2:
        return
    B.N.quader(x - b / 2, y - t / 2, z0, x + b / 2, y + t / 2, z1, mat, ohne='u')
    if B.st == 0:
        for i in range(n):
            u = x - b / 2 + b * (i + .5) / n
            B.N.dreh([(.14, z1), (.11, z1 + .45)], 'unter', n=6, mitte=(u, y))


def fels(B, ring, oben, unten, mat='fels', saat=5, weit=.35, rand=6., lagen=7, rau=1., mitte=None):
    """Felssockel unter einem Bauwerk: ring Oberkante gegen den Uhrzeigersinn, oben(x, y) und unten(x, y) Höhen; steile Wände mit Bändern, Rippen und Schrofen"""
    r = zufall(saat)
    n = len(ring)
    nr = []
    for i in range(n):
        a, b = ring[i - 1], ring[(i + 1) % n]
        l = math.dist(a, b) or 1.
        nr.append(((b[1] - a[1]) / l, (a[0] - b[0]) / l))
    ph = [float(r.uniform(0, 6.28)) for _ in range(6)]
    ripp = [math.sin(i * .9 + ph[0]) * .5 + math.sin(i * 2.1 + ph[1]) * .35 + float(r.uniform(-.35, .35)) for i in range(n)]
    ringe = []
    for k in range(lagen + 1):
        f, zeile = k / lagen, []
        for i in range(n):
            (x, y), (nx, ny) = ring[i], nr[i]
            z1 = oben(x, y)
            tief = max(0., z1 - unten(x + nx * rand, y + ny * rand))
            d = (f ** 1.6) * (rand + weit * tief)
            band = (math.sin(k * 2.4 + i * .35 + ph[2]) * .9 + ripp[i] * 1.5 * math.sin(math.pi * min(1., f * 1.1))) * rau * min(1., tief / 12.)
            d = max(d + (band if 0 < k < lagen else 0), .02 * k)
            px, py = x + nx * d, y + ny * d
            zu = unten(px, py) - 3.
            z = z1 + (zu - z1) * (f ** .8) + ((float(r.uniform(-.9, .9)) * rau) if 0 < k < lagen and tief > 5 else 0)
            zeile.append(B.N.punkt((px, py, min(z, z1 - .01 * k))))
        ringe.append(zeile)
    for a, b in zip(ringe, ringe[1:]):
        for i in range(n):
            j = (i + 1) % n
            if (i + ringe.index(a)) % 2:
                B.N.flaeche([a[i], b[i], b[j]], mat)
                B.N.flaeche([a[i], b[j], a[j]], mat)
            else:
                B.N.flaeche([a[i], b[i], a[j]], mat)
                B.N.flaeche([b[i], b[j], a[j]], mat)
    B.N.flaeche(ringe[0], mat if mitte is None else mitte)


def raster(xs, ys, werte):
    """Geländehöhen aus S/mark/gelaende.mjs, dazwischen gemittelt"""
    def f(x, y):
        x, y = min(max(x, xs[0]), xs[-1] - 1e-6), min(max(y, min(ys)), max(ys))
        i = min(int((x - xs[0]) / (xs[1] - xs[0])), len(xs) - 2)
        s = ys[1] - ys[0]
        j = min(int((y - ys[0]) / s), len(ys) - 2)
        u, v = (x - xs[i]) / (xs[1] - xs[0]), (y - ys[j]) / s
        return (werte[j][i] * (1 - u) + werte[j][i + 1] * u) * (1 - v) + (werte[j + 1][i] * (1 - u) + werte[j + 1][i + 1] * u) * v
    return f
