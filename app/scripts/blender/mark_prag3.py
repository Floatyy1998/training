# Prag: Kleinseitner Brückentürme. Der hohe gotische Turm (1464), der niedrige romanische Judithturm mit Renaissancegiebeln und dazwischen das Tor mit Zinnen, durch das die Strecke läuft.
# Grundriss aus der Karte, Höhen nach S/mark/europa/ref/klein/a.jpg und b.jpg (Blick von der Karlsbrücke). Achsen: +x Osten (Brücke), +y Norden; z = 0 Pflaster im Tor (201,6 m).
# Aufruf: blender -b --factory-startup -P mark_prag3.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS as Mal  # noqa: E402
from mark_teile_europa import Gotik, bogenlinie, stoffe_gotik, weltpunkt  # noqa: E402
from mark_dresden import stufe  # noqa: E402
from mark_schloss import klotz  # noqa: E402
from mark_budapest import licht  # noqa: E402
from mark_prag2 import SANDSTEIN, kranz, spitze, stoffe_prag, strang  # noqa: E402

F = -4.
A = (12.9, 12.6, 23.9, 23.5)                                      # hoher Turm: x0, y0, x1, y1
J = (13.1, -6.5, 22.7, 5.3)                                       # Judithturm


def ring(q, d=0.):
    return [(q[0] - d, q[1] - d), (q[2] + d, q[1] - d), (q[2] + d, q[3] + d), (q[0] - d, q[3] + d)]


def fenster(B, P, u, z, b, h, rahmen=.22, kreuz=True):
    """Rechteckfenster mit Steingewände"""
    if B.st == 2:
        return
    q = lambda x0, x1, z0, z1, v, m: B.q([P(u + x0, z0, v), P(u + x1, z0, v), P(u + x1, z1, v), P(u + x0, z1, v)], m)
    if B.st == 0:
        klotz(B, P, u - b / 2 - rahmen, u + b / 2 + rahmen, z - rahmen, z + h + rahmen, 0, .10, 'stein', 'h')
        klotz(B, P, u - b / 2 - rahmen - .1, u + b / 2 + rahmen + .1, z + h + rahmen, z + h + rahmen + .16, 0, .24, 'stein', 'h')
    q(-b / 2, b / 2, z, z + h, .13, 'scheibe')
    if B.st == 0 and kreuz:
        q(-.05, .05, z, z + h, .16, 'stein')
        q(-b / 2, b / 2, z + h * .62, z + h * .62 + .1, .16, 'stein')


def keil(B, unten, zu, oben, zo, mat='schiefer'):
    """Steiles Walmdach von einem Rechteckring auf einen kleineren"""
    for i in range(4):
        j = (i + 1) % 4
        B.N.schraeg([(*unten[i], zu), (*unten[j], zu), (*oben[j], zo), (*oben[i], zo)], mat)
    B.q([(*p, zo) for p in oben], 'kupfer')


def nischen(B, P, m, z):
    """Schmuckfeld der Ostseite: drei Baldachinnischen mit Fialen, darüber eine Reihe schlanker Spitzen"""
    st = B.st
    if st == 2:
        return
    for d, h, w in ((-2.7, 3.2, .8), (0., 4.6, .95), (2.7, 3.2, .8)):
        licht(B, P, m + d, z, 2 * w * .8, h, .06, 'nische')
        if st == 0:
            k = [(x, z + h - 1.2 * w + y) for x, y in bogenlinie(w, .9, 4)]
            k += [(-x, y) for x, y in k[-2::-1]]
            strang(B, P, ([(m + d - w, z)] + [(m + d + x, y) for x, y in k] + [(m + d + w, z)])[::-1], .20, .26)
            klotz(B, P, m + d - .5, m + d + .5, z - .9, z - .2, 0, .55, 'eckstein')
            klotz(B, P, m + d - .28, m + d + .28, z - 1.7, z - .9, 0, .32, 'eckstein')
            B.kreuzblume(P(m + d, z + h + .5, .16), 1.1)
    if st == 0:
        for d in (-4.0, -1.45, 1.45, 4.0):                         # Fialen zwischen den Nischen
            klotz(B, P, m + d - .20, m + d + .20, z - .2, z + 4.2, 0, .30, 'eckstein')
            x, y, _ = P(m + d, 0, .22)
            B.N.dreh([(.26, z + 4.2), (.05, z + 6.3), (.14, z + 6.5), (0, z + 6.8)], 'eckstein', n=4, mitte=(x, y), zu=False)
        # Verbindungsbogen über der Mitte
        k = [(x, z + 2.9 + y) for x, y in bogenlinie(2.2, .75, 4)]
        k += [(-x, y) for x, y in k[-2::-1]]
        strang(B, P, [(m + x, y) for x, y in k][::-1], .22, .18)
        for i in range(7):                                        # kleine Spitzen im oberen Feld
            u = m - 3.6 + 1.2 * i
            klotz(B, P, u - .10, u + .10, z + 5.2 + (i % 2) * .4, z + 7.4, 0, .16, 'eckstein')
            B.q([P(u - .22, z + 7.4, .17), P(u + .22, z + 7.4, .17), P(u, z + 8.2, .17)], 'eckstein')


def hoher_turm(B):
    st, N = B.st, B.N
    r = ring(A)
    zg, zp = 26., 28.7
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, F, zg, 'quader')
        ost, sued, west = i == 1, i == 0, i == 3
        if st == 2:
            continue
        for z in (10.6, 16.6):
            klotz(B, P, 0, l, z, z + .32, 0, .20, 'stein', 'hs')
        if ost:
            fenster(B, P, l * .50, 11.6, 1.5, 2.6)
            nischen(B, P, l / 2, 18.1)
            for u, z in ((3.4, 7.8), (7.6, 4.4)):
                licht(B, P, u, z, .4, 1., .05, 'dunkel', 0)
            for u in (l / 2 - 1.5, l / 2 + 1.2):
                licht(B, P, u, 17.0, .35, 1.2, .05, 'dunkel', 0)
        elif west:
            fenster(B, P, l * .5, 12., 1.4, 2.4)
            fenster(B, P, l * .5, 19.2, 1.5, 2.8)
            fenster(B, P, l * .5, 4.6, 1.2, 1.8)
        else:
            fenster(B, P, l * .5, 19., 1.2, 2.4)
            if not sued:
                fenster(B, P, l * .5, 11.8, 1.2, 2.)
        if st == 0:                                               # vorspringende Ecksteine
            for u in (.0, l - .55):
                for k in range(13):
                    z = .4 + 2. * k
                    b_ = .55 if (k % 2 == 0) == (u == 0.) else .85
                    klotz(B, P, 0. if u == 0. else l - b_, b_ if u == 0. else l, z, z + .9, 0, .05, 'stein', 'hs')
    # Umgang auf Kragsteinen, durchbrochene Brüstung
    o, i_ = ring(A, .55), ring(A, .10)
    kranz(B, r, zg - .1, .55, .9)
    for i in range(4):
        a, b, c, d = o[i], o[(i + 1) % 4], i_[(i + 1) % 4], i_[i]
        l = math.dist(a, b)
        f = [dict(u=l * t, z=zg + 1.35, b=1.25, h=.75, bogen='recht', fuell=None, tief=.45) for t in (.18, .34, .5, .66, .82)] if st == 0 else ()
        N.wand(a, b, zg + .1, zp, 'eckstein', f)
        P = B.lage(a, b)
        if st < 2:
            g = [dict(e, u=math.dist(c, d) - (e['u'] - .45), tief=.02) for e in f][::-1] if f else ()
            N.wand(c, d, zg + .1, zp, 'eckstein', g)
            B.q([(*a, zp), (*b, zp), (*c, zp), (*d, zp)], 'stein')
        if st == 1:
            for t in (.18, .34, .5, .66, .82):
                licht(B, P, l * t, zg + 1.35, 1.25, .75, .04, 'dunkel', 0)
        if st == 0:
            for k in range(9):
                u = l * (k + .5) / 9
                klotz(B, P, u - .2, u + .2, zg - 1.1, zg + .1, -.5, -.02, 'eckstein', 'ho')
    B.q([(*p, zg + .12) for p in i_], 'platte')
    for x, y in ring(A, .15):                                     # Eckerker mit spitzen Helmen
        N.dreh([(.10, zg - 2.6), (.75, zg - 1.0), (1.05, zg - .4), (1.05, zp + .1), (1.2, zp + .3)] if st == 0 else [(.1, zg - 2.4), (1.05, zg - .4), (1.05, zp + .3)], 'eckstein', n=(8, 6, 4)[st], mitte=(x, y), zu=False)
        spitze(B, (x, y), zp + .3, 1.12, zp + 8., zp + 9.1, zp + 10.4, .30, 'fahne')
    # Keildach
    u = ring(A, -1.5)
    m = ((A[0] + A[2]) / 2, (A[1] + A[3]) / 2)
    zf = 42.
    F0 = [(m[0] - .8, m[1] - 2.1), (m[0] + .8, m[1] - 2.1), (m[0] + .8, m[1] + 2.1), (m[0] - .8, m[1] + 2.1)]
    keil(B, u, zg + .2, F0, zf)
    for s in (-1, 1):
        c = (m[0], m[1] + s * 1.75)
        N.dreh([(.10, zf), (.05, zf + 2.6)], 'kupfer', n=4 if st == 0 else 3, mitte=c, zu=False)
        for z, k in ((zf + 1.6, .34), (zf + 2.7, .26)) if st < 2 else ((zf + 1.8, .35),):
            N.dreh([(0, z - k), (k * .8, z - k * .6), (k, z), (k * .8, z + k * .6), (0, z + k)] if st == 0 else [(0, z - k), (k, z), (0, z + k)], 'gold', n=7 if st == 0 else 4, mitte=c, zu=False)
    if st == 0:                                                   # Dachluke zur Brücke
        x = A[2] - 1.5
        N.quader(x - 3.2, m[1] - .4, 38.4, x - 2.15, m[1] + .4, 39.1, 'kupfer', ohne='uw')


def judithturm(B):
    st, N = B.st, B.N
    r = ring(J)
    zt = 17.4
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, F, zt, 'alt')
        if st == 2:
            continue
        for u in (.30, .72) if l > 10 else (.32, .68):
            fenster(B, P, l * u, 12.6, 1.2, 1.7)
        fenster(B, P, l * .3, 8.2, 1.2, 1.7)
        klotz(B, P, -.35, l + .35, zt - .5, zt, 0, .36, 'stein', 'h')
        # Renaissancegiebel mit Pilastern, Fensterpaar und Muschelbekrönung
        m, v = l / 2, -.1
        G = lambda u, z, vv, P=P, m=m, v=v: P(m + u, z, v + vv)
        klotz(B, G, -1.9, 1.9, zt - .1, zt + 3.4, -.9, 0, 'alt', 'u')
        klotz(B, G, -2.1, 2.1, zt + 3.4, zt + 3.75, -.9, .16, 'stein')
        klotz(B, G, -1.15, 1.15, zt + 3.75, zt + 5.6, -.8, 0, 'alt', 'u')
        klotz(B, G, -1.35, 1.35, zt + 5.6, zt + 5.85, -.8, .14, 'stein')
        B.q([G(-1.2, zt + 5.85, 0), G(1.2, zt + 5.85, 0), G(.8, zt + 6.7, 0), G(0, zt + 7.1, 0), G(-.8, zt + 6.7, 0)], 'stein')
        B.q([G(1.2, zt + 5.85, -.5), G(-1.2, zt + 5.85, -.5), G(-.8, zt + 6.7, -.5), G(0, zt + 7.1, -.5), G(.8, zt + 6.7, -.5)], 'stein')
        kr = [(1.2, 5.85), (.8, 6.7), (0, 7.1), (-.8, 6.7), (-1.2, 5.85)]
        for (xa, za), (xb, zb) in zip(kr, kr[1:]):
            B.q([G(xa, zt + za, 0), G(xa, zt + za, -.5), G(xb, zt + zb, -.5), G(xb, zt + zb, 0)], 'stein')
        for s in (-1, 1):
            f = [G(s * 1.15, zt + 3.75, 0), G(s * 2.1, zt + 3.75, 0), G(s * 1.5, zt + 4.4, 0), G(s * 1.15, zt + 5.4, 0)]
            B.q(f if s > 0 else f[::-1], 'stein')
            if st == 0:
                klotz(B, G, s * 1.7 - .2, s * 1.7 + .2, zt, zt + 3.4, 0, .16, 'stein', 'h')
                klotz(B, G, s * .95 - .15, s * .95 + .15, zt + 3.75, zt + 5.6, 0, .14, 'stein', 'h')
                fenster(B, lambda u, z, vv, G=G: G(u, z, vv), s * .72, zt + 1.1, .75, 1.4, .12, False)
            else:
                licht(B, G, s * .72, zt + 1.1, .8, 1.4, .05, 'dunkel', 0)
        if st == 0:
            licht(B, G, 0, zt + 4.1, .7, 1.1, .05, 'dunkel')
            x, y, _ = G(0, 0, -.25)
            N.dreh([(.2, zt + 7.0), (.3, zt + 7.3), (.08, zt + 7.6), (.2, zt + 7.8), (0, zt + 8.1)], 'stein', n=5, mitte=(x, y), zu=False)
    # Fußdach, steiler Walm, zwei Spieße
    q = (J[0] + 1.35, J[1] + 1.7, J[2] - 1.35, J[3] - 1.7)
    for i in range(4):
        a, b, c, d = ring(J, .36)[i], ring(J, .36)[(i + 1) % 4], ring(q)[(i + 1) % 4], ring(q)[i]
        N.schraeg([(*a, zt), (*b, zt), (*c, zt + 2.4), (*d, zt + 2.4)], 'altdach')
    m = ((J[0] + J[2]) / 2, (J[1] + J[3]) / 2)
    F0 = [(m[0] - .5, m[1] - 2.7), (m[0] + .5, m[1] - 2.7), (m[0] + .5, m[1] + 2.7), (m[0] - .5, m[1] + 2.7)]
    keil(B, ring(q), zt + 2.4, F0, 31.6, 'altdach')
    for s in (-1, 1):
        N.dreh([(.12, 31.5), (.10, 32.4), (.03, 34.6)], 'kupfer', n=5 if st == 0 else 3, mitte=(m[0], m[1] + s * 2.6), zu=False)
    for x, y in ring(J, -.35) if st < 2 else ():                  # Ecktürmchen auf der Traufe
        N.dreh([(.55, zt - .1), (.55, zt + 1.9), (.70, zt + 2.), (.70, zt + 2.2), (.42, zt + 2.7), (.22, zt + 3.3), (.32, zt + 3.6), (0, zt + 4.3)] if st == 0 else [(.6, zt - .1), (.65, zt + 2.1), (0, zt + 4.2)], 'stein', n=6 if st == 0 else 4, mitte=(x, y), zu=False)


def tor(B):
    """Torbau zwischen den Türmen: Spitzbogentonne, Wappenband, Zinnen"""
    st, N = B.st, B.N
    x0, x1, y0, y1 = 13.0, 22.8, J[3] - .1, A[1] + .1
    m, w = (y0 + y1) / 2, 3.5
    zk, zo, steil, n = 2.3, 9.6, .60, (6, 4, 3)[st]
    for a, b in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        P, l = B.lage(a, b), math.dist(a, b)
        N.wand(a, b, F, zo, 'quader', [dict(u=l / 2, z=F + .5, b=2 * w, h=zk - F - .5, bogen='spitz', steil=steil, fuell=None, tief=.05, fein=n)])
        if st == 2:
            continue
        k = [(x, zk + y) for x, y in bogenlinie(w, steil, n)]
        k += [(-x, y) for x, y in k[-2::-1]]
        if st == 0:
            strang(B, P, [(l / 2 + x * 1.03, y + .10) for x, y in k][::-1], .42, .30, 'eckstein')
            strang(B, P, [(l / 2 + 1.6, 6.9), (l / 2, 8.1), (l / 2 - 1.6, 6.9)], .28, .28, 'eckstein')
            B.kreuzblume(P(l / 2, 8.0, .2), 1.5)
        klotz(B, P, 0, l, zo - .4, zo - .05, 0, .24, 'stein', 'hs')
        for i in range(5):                                        # Zinnen
            u = l * (i + .5) / 5
            klotz(B, P, u - .46, u + .46, zo + .7, zo + 1.7, -.6, .02, 'quader', 'u')
        klotz(B, P, 0, l, zo - .05, zo + .72, -.6, .02, 'quader', 'us')
        klotz(B, P, 0, l, zo + .66, zo + .74, -.62, .06, 'stein', 'us')
    k = [(-w, F)] + [(x, zk + y) for x, y in bogenlinie(w, steil, n)]
    k += [(-x, y) for x, y in k[-2::-1]]
    for (ya, za), (yb, zb) in zip(k, k[1:]):
        B.q([(x0, m + ya, za), (x1, m + ya, za), (x1, m + yb, zb), (x0, m + yb, zb)][::-1], 'quader' if max(za, zb) < 2.5 else 'gewoelbe')
    B.q([(x0, y0, zo), (x1, y0, zo), (x1, y1, zo), (x0, y1, zo)], 'platte')


def bau(B):
    hoher_turm(B)
    judithturm(B)
    tor(B)


def kleinseite(lib, aus):
    lat, lon, nord = 50.08715, 14.40660, 0.
    M = Mal('mala-strana-bridge-tower', lib, aus, name='Kleinseitner Brückentürme', gross=2., atlas=(2048, 1024, 512))
    stein = {**SANDSTEIN, 'hell': .34, 'farbe': (1.20, 1., .72), 'schmutz': .42, 'streifen': .36}
    stoffe_gotik(M, stein)
    M.foto('quader', 'eu_quader', 4.8, einfarbig=True, **{**stein, 'hell': .36})
    M.foto('stein', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .30})
    M.foto('eckstein', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .15})
    M.foto('alt', 'eu_elbfleck', 9.6, einfarbig=True, **{**stein, 'hell': .24, 'farbe': (1.14, 1., .80), 'schmutz': .5})
    M.foto('gewoelbe', 'eu_glatt', 4.8, einfarbig=True, **{**stein, 'hell': .26})
    stoffe_prag(M)
    M.foto('altdach', 'roof_slates_02', 2., einfarbig=True, hell=.17, farbe=(.98, 1., .98), schmutz=.35, var=.16, streifen=.3, patina=.05, kante=0)
    M.farbton('scheibe', (.030, .032, .036), rau=.4, schmutz=.1, var=.2, streifen=0, kante=0, dichte=1.)
    M.farbton('nische', (.075, .055, .036), rau=.9, schmutz=.3, var=.2, streifen=.1, kante=0, dichte=.8)
    for st in (0, 1, 2):
        B = Gotik(M, 'klein%d' % st, st)
        bau(B)
        stufe(M, st, B.N, (.08, .4, 1.4))
    w = weltpunkt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q1509185', name_lokal='Malostranské mostecké věže', sicht=5000, hoehe=201.6, grund=[w(*p) for p in ((12.4, -7.), (23.2, -7.), (23.4, 12.), (24.6, 12.2), (24.6, 24.2), (12.3, 24.2))])


if __name__ == '__main__':
    a = argumente()
    kleinseite(a[0], a[1])
