# Wahrzeichen Rom, neunter Teil: altare (Vittoriano, „Altar des Vaterlandes“: Freitreppe, Altarwand mit Relief, Reiterstandbild, geschwungener Säulengang mit 16 Säulen, zwei Torbauten mit Viergespannen).
# Achsen: Blick von der Piazza Venezia; x nach rechts (Westen), y in den Bau hinein, z hoch; 0 = Straße. Maße: Umriss der Karte und Foto von der Mitte des Platzes. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom9.py -- <Texturensammlung> <Ausgabeordner> [altare]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import Reliefs, welt  # noqa: E402
from mark_rom2 import deckel, rechteck  # noqa: E402
from mark_rom4 import korinth, zeig  # noqa: E402
from mark_rom8 import treppe  # noqa: E402
from mark_teile_sued import MalS, Teile, feld, figur_scan, friesband  # noqa: E402
from mark_venedig import SCAN, bronzepferd, pferd_klein  # noqa: E402

TIEF = -3.
ZT, ZA, ZM, ZP, ZS, ZK, ZG, ZO = 9.5, 22., 27.5, 33., 37.5, 53., 57.4, 63.  # Fuß der Altarwand, ihre Krone, Mittelterrasse, Vorbauten, Säulenfuß, Säulenkopf, Gebälk, Attika
XB, YB = 34., lambda x: -11. - 13. * (x / 34.) ** 2  # Säulengang: halbe Länge, Schwung
TX = 42.  # Mitte der Torbauten


def kranz(B, ring, z, h, v, zu=True, mat='marmor', deck=False):
    """Kranzgesims über z .. z+h, v Meter ausladend"""
    st = B.st
    p = [(0, 0), (.25, .12), (.28, .45), (.9, .55), (.95, .9), (1., 1.)] if st == 0 else [(0, 0), (.3, .4), (1., .6), (1., 1.)] if st == 1 else [(0, .2), (1., 1.)]
    B.profil(ring, [(v * a, z + h * b) for a, b in p] + [(0, z + h + .02)], mat, zu=zu)
    if deck:
        deckel(B.N, ring, z + h + .01, mat)


def klotz(B, x0, y0, z0, x1, y1, z1, mat='marmor', ohne='u', sims=0., v=.8):
    """Baukörper mit Kranzgesims oben"""
    B.N.quader(x0, y0, z0, x1, y1, z1, mat, ohne=ohne)
    if sims:
        kranz(B, rechteck(x0, y0, x1, y1), z1 - sims, sims, v)


def saeule(B, x, y, z0, z1, r, n=(16, 7, 4)):
    N, st = B.N, B.st
    hk = r * 2.4
    N.dreh([(r * 1.4, z0), (r * 1.4, z0 + r * .5), (r, z0 + r * .95), (r * .86, z1 - hk)] if st == 0 else [(r * 1.2, z0), (r * .88, z1 - hk)], 'marmor', n=n[st], mitte=(x, y), zu=False)
    if st == 2:
        N.dreh([(r * .88, z1 - hk), (r * 1.4, z1)], 'marmor', n=4, mitte=(x, y), zu=False)
        return
    N.dreh([(r * .86, z1 - hk), (r * 1.15, z1 - hk * .72), (r * .98, z1 - hk * .66), (r * 1.35, z1 - hk * .32), (r * 1.15, z1 - hk * .28), (r * 1.5, z1 - hk * .12)] if st == 0 else [(r * .86, z1 - hk), (r * 1.4, z1 - hk * .12)], 'marmor', n=(12, 6)[st], mitte=(x, y), zu=False)
    o = r * 1.42
    N.quader(x - o, y - o, z1 - hk * .13, x + o, y + o, z1, 'marmor', ohne='o')


def fenster(B, a, b, u, z0, z1, br, rahmen=.45, schlicht=False):
    """Dunkles Fenster mit Steinrahmen und Verdachung"""
    P = B.lage(a, b)
    B.N.flaeche([P(u - br / 2, z0, .03), P(u + br / 2, z0, .03), P(u + br / 2, z1, .03), P(u - br / 2, z1, .03)], 'dunkel')
    if B.st == 0:
        for u0, u1, za, zb, v in ((u - br / 2 - rahmen, u + br / 2 + rahmen, z1, z1 + rahmen, .4),) if schlicht else ((u - br / 2 - rahmen, u - br / 2, z0 - .3, z1, .22), (u + br / 2, u + br / 2 + rahmen, z0 - .3, z1, .22), (u - br / 2 - rahmen, u + br / 2 + rahmen, z1, z1 + rahmen, .25), (u - br / 2 - rahmen * 1.6, u + br / 2 + rahmen * 1.6, z1 + rahmen, z1 + rahmen * 1.7, .55), (u - br / 2 - rahmen * 1.3, u + br / 2 + rahmen * 1.3, z0 - .6, z0 - .3, .35)):
            B.kasten(a, b, u0, u1, za, zb, 0, v, 'marmor')


def gelaender(B, p, z, h):
    """Durchbrochene Marmorbrüstung: Platte mit gerechneten Löchern, Handlauf, Pfosten"""
    a, b = p
    P, L, N = B.lage(a, b), math.dist(a, b), B.N
    N.flaeche([P(0, z, 0), P(L, z, 0), P(L, z + h, 0), P(0, z + h, 0)], 'gelaender', uv=[(0, 0), (L / h, 0), (L / h, 1), (0, 1)])
    if B.st == 0:
        B.kasten(a, b, 0, L, z + h - .15, z + h + .08, -.2, .25, 'marmor')
        n = max(1, round(L / 6.5))
        for i in range(n + 1):
            B.kasten(a, b, L * i / n - .3, L * i / n + .3, z, z + h + .14, -.3, .32, 'marmor', ohne='u')


def giebelfeld(B, x0, x1, y, z, h, tief, rel=None):
    """Dreiecksgiebel vor der Wand"""
    N, xm, v = B.N, (x0 + x1) / 2, .7
    N.flaeche([(x0, y, z), (x1, y, z), (xm, y, z + h)], 'marmor')
    for (xa, za), (xb, zb) in (((x1, z), (xm, z + h)), ((xm, z + h), (x0, z))):
        q = [(xa, za), (xb, zb)]
        o = [(p[0], p[1] + .75) for p in q]
        N.flaeche([(q[0][0], y - v, q[0][1]), (o[0][0], y - v, o[0][1]), (o[1][0], y - v, o[1][1]), (q[1][0], y - v, q[1][1])], 'marmor')
        N.flaeche([(o[0][0], y - v, o[0][1]), (o[0][0], y + tief, o[0][1]), (o[1][0], y + tief, o[1][1]), (o[1][0], y - v, o[1][1])], 'marmor')
        zeig(N, [(q[0][0], y - v, q[0][1]), (q[1][0], y - v, q[1][1]), (q[1][0], y, q[1][1]), (q[0][0], y, q[0][1])], (0, 0, -1), 'marmor')
    for x, s in ((x0, -1), (x1, 1)):
        zeig(N, [(x, y - v, z), (x, y - v, z + .75), (x, y + tief, z + .75), (x, y + tief, z)], (s, 0, 0), 'marmor')
    if B.st == 0:  # Stirnziegel an First und Ecken
        for x, zz in ((x0, z + .75), (x1, z + .75), (xm, z + h + .75)):
            N.dreh([(.35, zz - .1), (.45, zz + .5), (0, zz + 1.3)], 'marmor', n=5, mitte=(x, y - .3), zu=False)


def altar(B, rel):
    """Freitreppe, seitliche Terrassen mit Brunnen, Altarwand mit Relief und Göttin Roma"""
    N, st = B.N, B.st
    treppe(B, (-21., -66.), (21., -66.), ZT, 40, 20., 'marmor')
    N.flaeche([(-21, -66, ZT), (21, -66, ZT), (21, -50, ZT), (-21, -50, ZT)], 'marmor')
    for s in (-1, 1):
        x = lambda a, b: sorted((s * a, s * b))
        a, b = x(21., 24.5)
        klotz(B, a, -83., TIEF, b, -77., 4.2, sims=.5, v=.35)
        klotz(B, a, -77., TIEF, b, -70., 6.8, sims=.5, v=.35)
        klotz(B, a, -70., TIEF, b, -56., ZT + .6, sims=.6, v=.4)
        a, b = x(24.5, 65.)
        klotz(B, a, -56., TIEF, b, -20., 9.6, sims=.8, v=.5)
        if st < 2:
            gelaender(B, [(a + .5, -55.6), (b - .5, -55.6)], 9.6, 1.6)
        for c, w in ((43.5, 2.6), (63.5, 2.9)):  # Eckpostamente mit Marmorgruppen
            klotz(B, s * c - w, -59., TIEF, s * c + w, -53., 13.2, sims=.9, v=.5)
        a, b = x(47., 60.)
        klotz(B, a, -60., TIEF, b, -56., 2.2, sims=.5, v=.4)
        N.flaeche([(a + .6, -59.4, 2.25), (b - .6, -59.4, 2.25), (b - .6, -56., 2.25), (a + .6, -56., 2.25)], 'wasser')
        # schräg ansteigende Seitentreppen neben der Altarwand
        q = [(s * 34., -49.6, 9.6), (s * 21., -49.6, 9.6), (s * 21., -49.6, 23.), (s * 34., -49.6, 12.5)]
        zeig(N, q, (0, -1, 0), 'marmor')
        zeig(N, [(s * 34., -49.6, 12.5), (s * 21., -49.6, 23.), (s * 21., -47.2, 23.), (s * 34., -47.2, 12.5)], (0, 0, 1), 'marmor')
        zeig(N, [(s * 34., -49.6, 9.6), (s * 34., -49.6, 12.5), (s * 34., -47.2, 12.5), (s * 34., -47.2, 9.6)], (s, 0, 0), 'marmor')
        # hohe Sockel der Fahnenmasten und der Bronzegruppen
        klotz(B, s * 21.5 - 1.8, -66., ZT - 3, s * 21.5 + 1.8, -62.4, ZT + 5., sims=.7, v=.4)
        klotz(B, s * 34. - 3.1, -73., TIEF, s * 34. + 3.1, -66.8, 10.4, sims=1.2, v=.7)
        klotz(B, s * 34. - 3.6, -73.5, TIEF, s * 34. + 3.6, -66.3, 1.6)
    p = [(-31., -47.), (-30., -50.5), (-27., -53.8), (-23., -56.), (-18.5, -57.3), (-9., -57.8), (0, -58.), (9., -57.8), (18.5, -57.3), (23., -56.), (27., -53.8), (30., -50.5), (31., -47.)]
    if st == 2:
        p = p[::3]
    for a, b in zip(p, p[1:]):
        N.flaeche([(*a, ZT), (*b, ZT), (*b, ZA), (*a, ZA)], 'marmor')
    B.profil(p, [(1.1, ZT), (1.1, 11.6), (.7, 12.), (.2, 12.9), (0, 13.)] if st < 2 else [(1., ZT), (0, 13.)], 'marmor', zu=False)
    kranz(B, p, 20.2, 1.8, 1.1, False)
    N.flaeche([(x, y, ZA) for x, y in p], 'marmor')
    if st < 2:  # Triumphzüge der Arbeit und der Vaterlandsliebe
        lauf = 0.
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b)
            friesband(N, B.lage(a, b), 0, L, 13.1, 20.1, .03, 1 if a[0] < -.1 else 3, lauf / 7. * .25)
            lauf += L
    N.quader(-3.1, -59.2, ZT, 3.1, -57., 20.6, 'marmor', ohne='un')
    giebelfeld(B, -3.6, 3.6, -59.2, 20.6, 1.7, 2.4)
    N.flaeche([(-2.1, -59.23, 12.6), (2.1, -59.23, 12.6), (2.1, -59.23, 19.8), (-2.1, -59.23, 19.8)], 'gold')
    N.quader(-3.2, -61., ZT, 3.2, -59., 11.4, 'marmor', ohne='u')  # Grab des Unbekannten Soldaten
    if st < 2:
        for x in (-8.5, 8.5):  # Feuerschalen
            N.dreh([(.9, ZT), (.7, ZT + .4), (.35, ZT + .8), (.4, ZT + 1.3), (1., ZT + 1.9)], 'marmor', n=(12, 6)[st], mitte=(x, -61.5))


def reiter_sockel(B, rel):
    N, st = B.N, B.st
    n = (24, 12, 6)[st]
    klotz(B, -34., -50., ZT, 34., -20., ZM, sims=1.2, v=.6)
    if st < 2:
        for s in (-1, 1):
            for x in (9., 17., 25.):
                N.quader(s * x - .9, -50.4, ZM, s * x + .9, -48.8, ZM + 1.4, 'marmor', ohne='u')
            gelaender(B, [(min(s * 5., s * 33.), -49.6), (max(s * 5., s * 33.), -49.6)], ZM, 1.1)
    klotz(B, -6., -48., ZM - 3.5, 6., -36., 29.6, sims=.8, v=.5)
    m = N.marke()
    N.dreh([(5., 29.6), (5., 30.6), (4.4, 31.), (4.2, 31.4), (4.2, 35.6), (4.6, 36.), (4.9, 36.6), (4.9, 37.2), (3.8, 37.3), (3.8, 38.4)] if st == 0 else [(5., 29.6), (4.2, 31.), (4.2, 35.6), (4.9, 36.8), (3.8, 38.4)], 'marmor', n=n)
    N.strecke(.86, 1.18, 1, ab=m), N.schiebe(0, -42., 0, ab=m)
    if st < 2:  # die Edlen Städte Italiens rings um den Sockel
        lauf, k = 0., [(4.24 * .86 * math.cos(2 * math.pi * i / n), -42. + 4.24 * 1.18 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
        for a, b in zip(k, k[1:]):
            friesband(N, B.lage(a, b), 0, math.dist(a, b), 31.45, 35.55, .02, 2, lauf / 4.1 * .25)
            lauf += math.dist(a, b)


def vorbauten(B, rel):
    """Die beiden Seitenbauten mit Fenstern, dahinter zurückgesetzte Flügel und der Rumpf"""
    N, st = B.N, B.st
    for s in (-1, 1):
        x0, x1 = sorted((s * 34., s * 57.))
        klotz(B, x0, -49., TIEF, x1, -18., ZP, sims=2.2, v=1.2)
        a, b = (x0, -49.), (x1, -49.)
        L = x1 - x0
        if st < 2:
            B.kasten(a, b, 0, L, 19.8, 20.5, 0, .4, 'marmor')
            B.kasten(a, b, 0, L, 28.4, 28.8, 0, .25, 'marmor')
            for u in (.9, 5.2, L - 5.2, L - .9):  # flache Pfeiler
                B.kasten(a, b, u - .8, u + .8, 9.6, 30.8, 0, .35, 'marmor')
            for k in range(3):
                fenster(B, a, b, L / 2 - 1.7 + 1.7 * k, 22.4, 26., 1.2, .25)
            fenster(B, a, b, L / 2, 10., 17.6, 2.6, .7)
            gelaender(B, [(x0 + .6, -48.6), (x1 - .6, -48.6)], ZP, 1.2)
        c, d = ((x1, -49.), (x1, -18.)) if s > 0 else ((x0, -18.), (x0, -49.))
        for u in (8., 16., 24.):
            fenster(B, c, d, u, 12., 17., 2., .5)
            fenster(B, c, d, u, 22.4, 26., 1.6, .4)
        x0, x1 = sorted((s * 57., s * 65.))
        klotz(B, x0, -16., TIEF, x1, 60., 29., sims=1.8, v=1.)
        a, b = (x0, -16.), (x1, -16.)
        fenster(B, a, b, 4., 12., 16.5, 1.8, .5)
        c, d = ((x1, -16.), (x1, 60.)) if s > 0 else ((x0, 60.), (x0, -16.))
        for k in range(9):
            for z0, z1 in ((4., 8.), (12., 17.), (21., 25.)):
                fenster(B, c, d, 5. + 8.2 * k, z0, z1, 1.8, .45, True)
        x0, x1 = sorted((s * 32.6, s * 57.))
        klotz(B, x0, -18., TIEF, x1, 68., ZP + .02, sims=1.6, v=.9)
    klotz(B, -50., 0., ZP - 6, 50., 66., ZK + 1., sims=1.6, v=.9)
    for s in (-1, 1):  # Anschluss hinter den Torbauten
        x0, x1 = sorted((s * 33.5, s * 50.))
        N.quader(x0, -15.5, ZP - 1, x1, .5, ZK + 1., 'marmor', ohne='un')
    klotz(B, -57., 60., TIEF, 57., 70., 30., sims=1.6, v=.9)
    a, b = (57., 70.), (-57., 70.)
    for k in range(13):
        for z0, z1 in ((5., 10.), (15., 20.), (23., 27.)):
            fenster(B, a, b, 6. + 8.5 * k, z0, z1, 2., .45, True)


def saeulengang(B, rel):
    """Geschwungener Säulengang: 16 korinthische Säulen, dahinter Wand mit Mosaikfries, darüber Attika mit den 16 Regionen"""
    N, st = B.N, B.st
    n = (24, 9, 4)[st]
    bogen = lambda v: [(-XB + 2 * XB * i / n, YB(-XB + 2 * XB * i / n) + v) for i in range(n + 1)]
    v0, w0 = bogen(-1.8), bogen(7.)
    # Unterbau mit Gesims, Boden
    for a, b in zip(v0, v0[1:]):
        N.flaeche([(*a, ZM - .5), (*b, ZM - .5), (*b, ZS), (*a, ZS)], 'marmor')
    kranz(B, v0, ZS - 1.4, 1.4, .7, False)
    for (a, b), (c, d) in zip(zip(v0, v0[1:]), zip(w0, w0[1:])):
        N.flaeche([(*a, ZS), (*b, ZS), (*d, ZS), (*c, ZS)], 'marmor')
        N.flaeche([(*c, ZS), (*d, ZS), (*d, ZK - 4.2), (*c, ZK - 4.2)], 'wand')
        N.flaeche([(*c, ZK - 4.2), (*d, ZK - 4.2), (*d, ZK), (*c, ZK)], 'mosaik')
    if st < 2:
        B.profil(w0, [(0, ZK - 4.6), (.3, ZK - 4.4), (.3, ZK - 4.1), (0, ZK - 4.)], 'marmor', zu=False)
    for i in range(16):
        x = -XB + 2 * XB * (i + 1) / 17
        saeule(B, x, YB(x), ZS, ZK, .84)
    # Gebälk, Unterseite, Attika
    f, h = bogen(-.95), bogen(.95)
    for a, b, c, d, e, g in zip(f, f[1:], h, h[1:], w0, w0[1:]):
        N.flaeche([(*b, ZK), (*a, ZK), (*c, ZK), (*d, ZK)], 'marmor')
        N.flaeche([(*d, ZK), (*c, ZK), (*c, ZK + 1.2), (*d, ZK + 1.2)], 'marmor')
        N.flaeche([(*d, ZK + 1.2), (*c, ZK + 1.2), (*e, ZK + 1.2), (*g, ZK + 1.2)], 'wand')
        N.flaeche([(*e, ZK - .01), (*g, ZK - .01), (*g, ZK + 1.2), (*e, ZK + 1.2)], 'mosaik')
    B.profil(f, [(0, ZK), (0, ZK + .5), (.06, ZK + .52), (.06, ZK + 1.05), (.12, ZK + 1.08), (.22, ZK + 1.6), (.02, ZK + 1.65), (.02, ZK + 2.9), (.25, ZK + 3.1), (.35, ZK + 3.5), (1.2, ZK + 3.6), (1.35, ZG), (0, ZG + .05)] if st == 0 else [(0, ZK), (.2, ZK + 1.6), (.02, ZK + 1.65), (.3, ZK + 3.3), (1.3, ZK + 3.7), (1.3, ZG), (0, ZG)], 'marmor', zu=False)
    if st == 0:
        for a, b in zip(f, f[1:]):
            L = math.dist(a, b)
            for k in range(3):
                u = L * (k + .5) / 3
                B.kasten(a, b, u - .2, u + .2, ZK + 3.15, ZK + 3.58, .2, 1.05, 'marmor', ohne='o')
    att = bogen(-.4)
    hin = bogen(12.)
    for a, b, c, d in zip(att, att[1:], hin, hin[1:]):
        N.flaeche([(*a, ZG), (*b, ZG), (*b, ZO), (*a, ZO)], 'marmor')
        N.flaeche([(*a, ZO), (*b, ZO), (*d, ZO), (*c, ZO)], 'marmor')
        N.flaeche([(*d, ZG - 6), (*c, ZG - 6), (*c, ZO), (*d, ZO)], 'marmor')
    kranz(B, att, ZO - 1.1, 1.1, .8, False)
    if st == 0:
        for a, b, i in zip(att, att[1:], range(n)):  # Stirnziegel auf der Kante, Felder mit Schilden
            L = math.dist(a, b)
            P = B.lage(a, b)
            for k in range((3, 1)[st]):
                x, y, _ = P(L * (k + .5) / (3, 1)[st], 0, .45)
                N.dreh([(.32, ZO), (.42, ZO + .45), (0, ZO + 1.05)], 'marmor', n=4, mitte=(x, y), zu=False)
            if st == 0 and i % 3 != 1:
                B.bogenring(P, L / 2, ZG + 2.6, .62, .95, 0, .2, 'marmor', n=12, innen=False, aussen=True, w0=0, w1=360)


def torbau(B, rel):
    """Torbauten mit Säulen, Giebel und Attika; darauf stehen die Viergespanne"""
    N, st = B.N, B.st
    for s in (-1, 1):
        xm, hw = s * TX, 8.6
        x0, x1, y0, y1 = xm - hw, xm + hw, -43., -23.
        klotz(B, x0 - 1., y0 - 1., ZP - .5, x1 + 1., -15., ZS, sims=1., v=.4)
        for x in (x0 + 1.3, x1 - 1.3):
            for y in (y0 + 1.3, y1 - 1.3):
                N.quader(x - 1.3, y - 1.3, ZS, x + 1.3, y + 1.3, ZK, 'marmor', ohne='uo')
                if st == 0:
                    B.profil(rechteck(x - 1.3, y - 1.3, x + 1.3, y + 1.3), [(0, ZK - 1.9), (.12, ZK - 1.8), (.05, ZK - 1.7), (.1, ZK - .4), (.3, ZK - .3), (.3, ZK)], 'marmor')
        for x in (xm - 2.2, xm + 2.2):
            saeule(B, x, y0 + 1.3, ZS, ZK, .84)
        for x in (x0 + 1.3, x1 - 1.3):
            for y in (-36., -30.):
                saeule(B, x, y, ZS, ZK, .84)
        N.quader(x0 + 1.2, y1 - .6, ZS, x1 - 1.2, y1 + 8., ZK, 'wand', ohne='uo')  # Rückwand der Halle
        r = rechteck(x0, y0, x1, y1 + 8.)
        deckel(N, r, ZK, 'marmor', True)
        B.profil(r, [(0, ZK), (.06, ZK + .55), (.12, ZK + 1.1), (.22, ZK + 1.6), (.02, ZK + 1.65), (.02, ZK + 2.9), (.3, ZK + 3.3), (1.2, ZK + 3.6), (1.35, ZG), (0, ZG + .05)] if st == 0 else [(0, ZK), (.2, ZK + 1.6), (.02, ZK + 1.65), (.3, ZK + 3.3), (1.3, ZK + 3.7), (1.3, ZG), (0, ZG)], 'marmor')
        if st == 0:
            for a, b in (r[:2], r[1:3] if s < 0 else (r[3], r[0])):
                L = math.dist(a, b)
                m = round(L / 1.1)
                for k in range(m):
                    B.kasten(a, b, L * (k + .5) / m - .2, L * (k + .5) / m + .2, ZK + 3.15, ZK + 3.58, .2, 1.05, 'marmor', ohne='o')
        t = feld(0 if s < 0 else 512, 480, 512, 40)
        if st < 2:
            N.flaeche([(x0 + 1., y0 - .06, ZK + 1.7), (x1 - 1., y0 - .06, ZK + 1.7), (x1 - 1., y0 - .06, ZK + 2.85), (x0 + 1., y0 - .06, ZK + 2.85)], 'schrift', uv=[t(0, 0), t(1, 0), t(1, 1), t(0, 1)])
        giebelfeld(B, x0 - .8, x1 + .8, y0 - .6, ZG, 3.1, 3.4, rel)
        q = rechteck(x0 - .4, y0 + 2.4, x1 + .4, y1 + 9.)
        klotz(B, *q[0], ZG, *q[2], ZO + 1.6, ohne='u')
        kranz(B, q, ZO - 1.2, 2.8, 1.5)
        if st == 0:
            for a, b in (q[:2], q[1:3] if s < 0 else (q[3], q[0])):
                L = math.dist(a, b)
                m = round(L / 1.2)
                for k in range(m):
                    B.kasten(a, b, L * (k + .5) / m - .22, L * (k + .5) / m + .22, ZO - .2, ZO + .4, .3, 1.3, 'marmor', ohne='o')
        for i in range(3):
            N.quader(x0 + .8 + i * .9, y0 + 3.6 + i * .9, ZO + 1.6 + .7 * i, x1 - .8 - i * .9, y1 + 7.6 - i * .9, ZO + 2.3 + .7 * i, 'marmor', ohne='u')


def masten(B):
    """Fahnenmasten mit Bronzefuß, Siegessäulen"""
    N, st = B.N, B.st
    for s in (-1, 1):
        x, y, z = s * 21.5, -64.2, ZT + 5.
        N.dreh([(1.3, z), (1.1, z + .8), (.7, z + 1.4), (1., z + 3.), (.55, z + 4.2), (.7, z + 6.), (.3, z + 8.), (.17, z + 9.)] if st == 0 else [(1.1, z), (.7, z + 5.), (.17, z + 9.)], 'bronze', n=(12, 6, 4)[st], mitte=(x, y), zu=False)
        N.dreh([(.17, z + 9.), (.11, z + 30.)], 'mast', n=(8, 4, 3)[st], mitte=(x, y), zu=False)
        N.dreh([(0, z + 29.9), (.4, z + 30.3), (.15, z + 30.8), (0, z + 31.6)], 'bronze', n=(8, 5, 3)[st], mitte=(x, y), zu=False)
        # Trikolore, im leichten Wind hängend
        n = (9, 3, 3)[st]
        F = lambda i, k: (x + .15 + (3.4 * i / n) * (1 - .25 * k), y - .5 * math.sin(i * 1.4) * (i / n) - .1, z + 29. - k * 6.2 - 2.6 * (i / n) ** 1.3)
        for i in range(n):
            q = [F(i, 1), F(i + 1, 1), F(i + 1, 0), F(i, 0)]
            for p in (q, q[::-1]):
                N.flaeche(p, ('gruen', 'weiss', 'rot')[i * 3 // n])
        for x in (s * 35.4, s * 50.6):  # Säulen der geflügelten Siegesgöttinnen
            N.quader(x - 1.2, -48.8, ZP, x + 1.2, -46.4, ZP + 1.6, 'marmor', ohne='u')
            saeule(B, x, -47.6, ZP + 1.6, ZP + 11.4, .62, (12, 6, 4))


def figuren(M, B, lager):
    """Reiterstandbild, zwei Viergespanne, Bronzegruppen, Marmorgruppen, Siegesgöttinnen, die Göttin Roma, 16 Regionen"""
    N, st = B.N, B.st
    probe = getattr(M, 'probe', False)
    if st == 2:
        for s in (-1, 1):
            N.dreh([(3.4, ZO + 3.7), (3., ZO + 6.5), (.5, ZO + 10.5)], 'bronze', n=5, mitte=(s * TX, -28.))
            N.dreh([(2.6, 10.4), (2., 16.), (.5, 19.)], 'bronze', n=5, mitte=(s * 34., -70.))
        N.quader(-1.3, -46., 38.4, 1.3, -38., 46., 'bronze', ohne='u'), N.quader(-.9, -43., 46., .9, -41., 51., 'bronze', ohne='u')
        return

    def fig(name, n):
        if probe:
            return None
        if (name, n) not in lager:
            lager[name, n] = figur_scan(M, SCAN[name][0], n, **SCAN[name][1])
        return lager[name, n]

    def ross(x, y, z, h, dreh, hebt, blick):
        """Pferd, h = Widerristmaß in Vielfachen von 2,3 m; dreh 0 blickt nach +y"""
        m = N.marke()
        if st == 0 and not probe:
            k = 'ross', hebt, blick
            if k not in lager:
                lager[k] = bronzepferd(M, hebt, blick, 420)
            N.aus(lager[k], 'bronze')
        else:
            f = len(N.f)
            pferd_klein(N, hebt, blick)
            N.f[f:] = [(a, 'bronze', *rest) for a, _, *rest in N.f[f:]]
        N.strecke(h, h, h, ab=m), N.drehe(dreh, ab=m), N.schiebe(x, y, z, ab=m)
    n = (600, 70)[st]
    # Viktor Emanuel II.: 12 m hoch
    ross(0, -42., 38.4, 2.25, 180., 1, 8)
    B.standbild(fig('alter', n), 0, -42.1, 41.6, 8.8, 0, 'bronze')
    N.quader(-1., -42.8, 42.8, 1., -41.4, 44.2, 'bronze')
    N.dreh([(.75, 49.6), (.55, 50.2), (.35, 50.5), (.12, 51.4)], 'bronze', n=(8, 5)[st], mitte=(0, -42.3), zu=False)
    for s in (-1, 1):
        z = ZO + 3.7
        for i, x in enumerate((-3.6, -1.25, 1.25, 3.6)):  # Viergespann
            ross(s * TX + x, -33.2 + (.5 if i in (1, 2) else 0), z, 1.32, 180. + (-10, -3, 3, 10)[i], (1, -1)[i % 2], (12, -6, 6, -12)[i])
        N.dreh([(1.7, z + .5), (2., z + 1.2), (1.9, z + 2.4), (1.5, z + 2.5)], 'bronze', n=(12, 6)[st], mitte=(s * TX, -28.4))
        for e in (-1, 1):
            m = N.marke()
            N.dreh([(1.1, -.12), (1.1, .12)], 'bronze', n=(12, 6)[st])
            N.v[m:] = [(c + s * TX + e * 2.1, a - 28.2, b + z + 1.1) for a, b, c in N.v[m:]]
        B.standbild(fig('frau', n), s * TX, -28.4, z + 2.4, 5.4, 0, 'bronze')
        B.fluegel(s * TX, -28.4, z + 2.4, 5.4, 0, 'bronze', breit=True)
        # Bronzegruppen „Gedanke“ und „Tat“
        for i, (dx, dy, h, w, wer) in enumerate(((0, .3, 6.6, 0, 'frau'), (-1.7, -.8, 4.6, -30, 'alter'), (1.7, -.9, 4.4, 30, 'prophet'), (0, -1.9, 3.4, 5, 'dame'))):
            B.standbild(fig(wer, (300, 40)[st]), s * 34. + dx, -69.9 + dy, 10.4 + (1.6 if i == 0 else 0), h, w, 'bronze')
        N.dreh([(2.4, 10.4), (2.1, 11.2), (1.3, 12.2)], 'bronze', n=(9, 6)[st], mitte=(s * 34., -69.9))
        B.fluegel(s * 34., -69.6, 12., 6.6, 0, 'bronze', breit=True)
        # vier Marmorgruppen auf den Eckpostamenten
        for c, k in ((43.5, 0), (63.5, 1)):
            for i, (dx, dy, h, w, wer) in enumerate(((0, .4, 6.2, 0, ('frau', 'alter')[k]), (-1.2, -.7, 4.4, -25, 'dame'), (1.2, -.7, 4.2, 25, 'prophet'))):
                B.standbild(fig(wer, (230, 36)[st]), s * c + dx, -56. + dy, 13.2, h, w, 'figur')
            N.dreh([(1.9, 13.2), (1.5, 13.9), (.9, 14.4)], 'figur', n=(8, 5)[st], mitte=(s * c, -56.))
        # Tyrrhenisches Meer und Adria: liegende Figuren der Brunnen
        if st == 0:
            m, fm = N.marke(), len(N.f)
            B.standbild(fig('alter', 420), 0, 0, 0, 5.6, 0, 'figur')
            N.v[m:] = [(s * (c - 2.4) * .92 + s * 53.5, -57.6 + b * .8, 3.3 + abs(c - 2.8) * .1 + a * .9 + (1.2 if c > 3.6 else 0) * (c - 3.6) / 2.) for a, b, c in N.v[m:]]
            if s > 0:
                N.f[fm:] = [(list(a)[::-1], *rest) for a, *rest in N.f[fm:]]
            N.quader(s * 53.5 - 3., -58.8, 2.2, s * 53.5 + 3., -56., 3., 'figur', ohne='u')
        for x in (s * 35.4, s * 50.6):
            B.standbild(fig('frau', (200, 36)[st]), x, -47.6, ZP + 11.4, 3.4, 0, 'bronze')
            if st == 0:
                with B.mittel():
                    B.fluegel(x, -47.6, ZP + 11.4, 3.4, 0, 'bronze', breit=True)
    B.standbild(fig('dame', (700, 90)[st]), 0, -60., 12.4, 5.8, 0, 'figur')
    for i in range(16 if st == 0 else 0):
        x = -XB + 2 * XB * (i + 1) / 17
        B.standbild(fig(('frau', 'dame')[i % 2], (110, 14)[st]), x, YB(x) - .95, ZG + .1, 4.2, 0, 'figur')


def altare(lib, aus):
    NORD = 163.2
    LON, LAT = welt(41.89464, 12.483077, NORD)(2.9, 0.)  # die Mittelachse liegt 2,9 m neben dem Kartenpunkt
    M = MalS('altare-della-patria', lib, aus, name='Altare della Patria', gross=5., atlas=(2048, 1024, 512))
    M.foto('marmor', 'white_stucco_02', 4., einfarbig=True, nk=.6, hell=.66, farbe=(1.04, 1., .92), schmutz=.5, var=.08, streifen=.45, kante=0, dreck=(.27, .235, .19))
    M.foto('wand', 'white_stucco_02', 4., einfarbig=True, nk=.6, hell=.40, farbe=(1.06, 1., .90), schmutz=.4, var=.08, streifen=.3, kante=0, dreck=(.2, .17, .14))
    M.foto('figur', 'white_stucco_02', 2.6, einfarbig=True, nk=.2, hell=.60, farbe=(1.04, 1., .91), schmutz=.7, var=.08, streifen=.5, kante=0, dreck=(.22, .19, .15))
    M.foto('fries', 'ro_fries', 28., einfarbig=True, hell=.60, farbe=(1.04, 1., .91), schmutz=.4, var=.08, streifen=.3, kante=0, dreck=(.27, .235, .19))
    M.foto('mosaik', 've_mosaik', 5.3, hell=.12, farbe=(1.3, 1., .55), schmutz=.2, var=.1, streifen=.1, kante=0)
    M.foto('schrift', 'ro_inschrift2', 11.2, hell=.62, farbe=(1.04, 1., .92), schmutz=.3, var=.06, streifen=.3, kante=0, dreck=(.27, .235, .19))
    M.foto('gelaender', 'white_stucco_02', 1., einfarbig=True, hell=.62, farbe=(1.04, 1., .92), schmutz=.3, var=.05, streifen=.2, kante=0, gitter=(3, .30, .11, .12))
    for n, f, r in (('dunkel', (.05, .048, .045), .5), ('wasser', (.09, .13, .12), .15), ('gold', (.62, .42, .10), .45), ('bronze', (.055, .075, .06), .5), ('mast', (.16, .11, .07), .6), ('gruen', (.02, .22, .07), .8), ('weiss', (.75, .74, .70), .8), ('rot', (.52, .03, .04), .8)):
        M.farbton(n, f, rau=r, schmutz=.3 if n == 'bronze' else .1, var=.12, streifen=.3 if n == 'bronze' else 0, kante=0)
    M.winkel = 50.
    probe, rel, lager = getattr(M, 'probe', False), Reliefs(M, 'marmor', tief=.2), {}

    def bau(st, rel=None, fein=False):
        B = Teile(M, 'altare%d%s' % (st, 'fein' if fein else ''), st)
        for f in (altar, reiter_sockel, vorbauten, saeulengang, torbau):
            f(B, rel)
        masten(B)
        figuren(M, B, lager)
        return B.N
    urbild = None  # ohne Urbild: sonst beginnen die Backstrahlen in Nachbarfiguren, und die Standbilder werden schwarz
    for st in (0, 1, 2):
        M.stufe(st, bau(st), quelle=urbild if st == 0 else None, kaefig=(.25, .8, 1.8)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q506234', name_lokal='Altare della Patria', sicht=3000., front=343.2, licht=[2.8, 2.65, 2.3],
             grund=[w(*p) for p in ((-24.5, -86), (24.5, -86), (24.5, -60), (66, -60), (66, 60), (57, 70), (-57, 70), (-66, 60), (-66, -60), (-24.5, -60))],
             eigen=[[w(*p) for p in ((-24.5, -86), (24.5, -86), (24.5, -74), (38, -74), (38, -60), (67, -60), (67, 72), (-67, 72), (-67, -60), (-38, -60), (-38, -74), (-24.5, -74))]])


ALLE = {'altare': altare}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
