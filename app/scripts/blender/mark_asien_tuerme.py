# Wahrzeichen Ostasien, Gittertürme: Tokyo Skytree (634 m) und Tokio-Turm (333 m). Achsen: x Osten, y Norden (Skytree) bzw. Hausachsen (Tokio-Turm), z oben, Meter
# Aufruf: blender -b --factory-startup -P mark_asien_tuerme.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import R, argumente  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, boden, kanten, quaderz, rahmen, ring, welt  # noqa: E402

RICHTUNG = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def _pl(N, n):
    """Abwicklung nach der Hauptrichtung: das ganze Stabwerk liegt so in sechs großen Inseln statt in Tausenden kleinen"""
    k = max(range(6), key=lambda i: sum(a * b for a, b in zip(RICHTUNG[i], n)))
    return N.mal.pl(RICHTUNG[k], 'stab')


def rohr(N, a, b, ra, rb, mat, n=6, dreh=0., kappen=False):
    """Rohr oder Stab von a nach b mit n Seiten, ohne Deckel"""
    a, b = np.array(a, float), np.array(b, float)
    e = b - a
    e /= np.linalg.norm(e) or 1.
    q = np.cross(e, (0, 0, 1.)) if abs(e[2]) < .95 else np.cross(e, (0, 1., 0))
    q /= np.linalg.norm(q)
    p = np.cross(q, e)
    w = [dreh + 2 * math.pi * k / n for k in range(n)]
    A, B = [[tuple(m + r * (math.cos(t) * q + math.sin(t) * p)) for t in w] for m, r in ((a, ra), (b, rb))]
    for k in range(n):
        j = (k + 1) % n
        t = (w[k] + w[k] + 2 * math.pi / n) / 2
        nn = math.cos(t) * q + math.sin(t) * p
        N.flaeche([A[k], B[k], B[j], A[j]], mat, plan=_pl(N, nn))
    if kappen:
        N.flaeche(B[::-1], mat)
        N.flaeche(A, mat)


def dreh(N, prof, mat, n, **kw):
    N.dreh(prof, mat, n=n, zu=False, **kw)


# ---------- Tokyo Skytree ----------
ECKEN = (97.5, 217.5, 337.5)  # Himmelsrichtung der drei Fußpunkte als Winkel im Modell


def _rand(z, grad):
    """Halbmesser des Stabwerks in der Höhe z: unten ein abgerundetes Dreieck mit 68 m Seite, das bis 300 m in einen Kreis übergeht"""
    s = min(1., z / 300)
    d = min(abs((grad - e + 180) % 360 - 180) for e in ECKEN)  # 0 an der Ecke, 60 in der Mitte der Seite
    c = 19.6
    tri = c / max(.5, math.cos(R(60 - d)))
    tri = min(tri, 37.5 - .012 * d * d)
    rund = 17.5 if z < 318 else 17.5 + (z - 318) * .10
    return tri * (1 - s) + rund * s


def _skytree(M, st):
    N = M.netz('skytree%d' % st)
    P = lambda z, g, dr=0.: ((_rand(z, g) + dr) * math.cos(R(g)), (_rand(z, g) + dr) * math.sin(R(g)), z)
    m = 24
    wi = [ECKEN[0] + 360 * k / m for k in range(m)]
    # Hauptschaft bis 332 m: senkrechte Rohre, Ringe, Streben, die an jeder Seite zur Mitte hin steigen
    zs = [0, 14, 27] + [27 + 12.7 * k for k in range(1, 24)]
    zs = zs if st == 0 else [0, 27, 77, 127, 177, 227, 277, 319.] if st == 1 else [0, 40, 110, 210, 319.]
    seiten = (6, 4, 3)[st]
    for k, g in enumerate(wi):
        ecke, mitte = k % 8 == 0, k % 8 == 4
        if st == 2 and k % 2:
            continue
        for z0, z1 in zip(zs, zs[1:]):
            f = lambda z: (1.45 if ecke else .90) * (1 - .38 * min(1, z / 330)) * (1, 1.05, 1.3)[st]
            if mitte and z1 <= 27.5:  # in der Mitte jeder Seite teilt sich der Stiel am Fuß wie ein umgekehrtes V
                if z0 == 0:
                    for s in (-1, 1):
                        rohr(N, P(-1.6, g + s * 9.5), P(27, g), .95, .85, 'stahl', seiten)
                continue
            rohr(N, P(z0 if z0 else -1.6, g), P(z1, g), f(z0), f(z1), 'stahl', seiten)
            if st == 0 and ecke and z0 in (27,):
                rohr(N, P(z1 - .5, g), P(z1 + .5, g), 2.1, 2.1, 'stahl', 8, kappen=True)
    if st == 0:
        for i, (z0, z1) in enumerate(zip(zs, zs[1:])):
            for k in range(m):
                g0, g1 = wi[k], wi[k] + 360 / m
                d = .50 * (1 - .3 * z1 / 330)
                if i % 1 == 0:
                    rohr(N, P(z1, g0), P(z1, g1), d, d, 'stahl', 4)
                auf = k % 8 < 4  # zur Seitenmitte hin steigend
                if z1 > 27.5 or k % 8 not in (3, 4):
                    rohr(N, P(z0, g0 if auf else g1), P(z1, g1 if auf else g0), d * 1.1, d * 1.1, 'stahl', 4)
    else:  # durchbrochene Haut statt einzelner Streben
        n = 24 if st == 1 else 12
        zq = [0, 40, 80, 120, 160, 200, 240, 280, 319] if st == 1 else [0, 80, 160, 240, 319]
        for z0, z1 in zip(zq, zq[1:]):
            for k in range(n):
                g0, g1 = ECKEN[0] + 360 * k / n, ECKEN[0] + 360 * (k + 1) / n
                u = lambda g: (g - ECKEN[0]) / 15
                N.flaeche([P(z0, g0), P(z0, g1), P(z1, g1), P(z1, g0)], 'raute', uv=[(u(g0), z0 / 12.7), (u(g1), z0 / 12.7), (u(g1), z1 / 12.7), (u(g0), z1 / 12.7)])
    # innerer Schacht und Fußgebäude
    nk = (20, 12, 8)[st]
    dreh(N, [(12.5, UNTEN), (12.5, 13), (9.6, 13.01), (9.6, 120), (9.2, 200), (9.0, 334)], 'schacht', nk)
    if st == 0:
        for z in range(40, 330, 25):
            dreh(N, [(9.7, z), (10.6, z + .1), (10.6, z + 1.4), (9.7, z + 1.5)], 'stahl', nk)
        dreh(N, [(13.6, 11.6), (13.6, 13.2), (9.5, 13.3)], 'stahl', nk)
        for k in range(20):
            g = 18 * k
            rohr(N, (12.6 * math.cos(R(g)), 12.6 * math.sin(R(g)), 0), (12.6 * math.cos(R(g)), 12.6 * math.sin(R(g)), 12), .16, .16, 'stahl', 4)
    for g in ECKEN:  # Betonköpfe der drei Hauptfüße
        x, y, _ = P(0, g)
        N.dreh([(3.2, UNTEN), (3.2, .5), (2.6, 1.1)], 'beton', n=(12, 8, 5)[st], mitte=(x, y))
    # untere Aussichtsplattform: nach oben weiter werdender Kegel mit drei Fensterbändern
    nr = (48, 28, 14)[st]
    unten = 333.
    kegel = lambda z: float(np.interp(z, (333., 336., 340.5, 347.6, 355., 361., 364.4), (17.9, 19.3, 21.3, 23.9, 26.3, 28.0, 28.6)))
    for k in range(m) if st < 2 else ():
        rohr(N, P(312, wi[k]), (17.6 * math.cos(R(wi[k])), 17.6 * math.sin(R(wi[k])), unten + .3), .5, .5, 'stahl', 4 if st == 0 else 3)
    N.dreh([(9., unten), (17.9, unten + .01)], 'unterseite', n=nr, zu=False)
    lagen = [(unten, 335.8, 'paneel'), (335.8, 338.7, 'glas'), (338.7, 341.4, 'paneel'), (341.4, 344.3, 'glas'), (344.3, 347., 'paneel'), (347., 352.3, 'glas'), (352.3, 364.4, 'paneel')]
    for a, b, mat in lagen:
        dz = [a, b] if b - a < 8 or st == 2 else [a, 355., 361., b]
        tief = mat == 'glas' and st == 0
        N.dreh([(kegel(z) - (.14 if tief else 0), z) for z in dz] + ([(kegel(b) + .001, b + .005)] if tief else []), mat, n=nr, zu=False)
    # Kranz über der Schale: Band, dunkler Spalt mit den Umlaufwagen, Brüstung
    N.dreh([(28.6, 364.4), (27.3, 364.5), (27.1, 370.2)], 'paneel', n=nr, zu=False)
    N.dreh([(27.1, 370.2), (25.6, 370.3), (25.6, 371.6), (26.7, 371.7)], 'dunkelgrau', n=nr, zu=False)
    N.dreh([(26.7, 371.7), (26.5, 376.3), (25.9, 376.3), (25.9, 375.), (11., 374.9)], 'paneel', n=nr, zu=False)
    if st == 0:
        streifen = lambda z0, z1, r0, r1, g, b, mat, dr: N.flaeche([((r + dr) * math.cos(g) - s * b * math.sin(g), (r + dr) * math.sin(g) + s * b * math.cos(g), z) for r, z, s in ((r0, z0, -1), (r0, z0, 1), (r1, z1, 1), (r1, z1, -1))], mat, plan=_pl(N, (math.cos(g), math.sin(g), 0)))
        for z in (338., 340., 349.6, 355.4, 358.4, 361.4):  # waagrechte Fugen der Platten und Sprossen
            N.dreh([(kegel(z - .07) + .03, z - .07), (kegel(z + .07) + .03, z + .07)], 'fuge', n=nr, zu=False)
        N.dreh([(27.45, 367.1), (27.45, 367.5)], 'dunkelgrau', n=nr, zu=False)
        for k in range(nr * 2):  # senkrechte Lisenen über die ganze Schale, Plattenfugen im Kranz
            g = R(360 * (k + .5) / nr / 2)
            c, s = math.cos(g), math.sin(g)
            zz = [333.1, 340.5, 347.6, 355., 364.9]
            for z0, z1 in zip(zz, zz[1:]):
                p = lambda z, dr, q: ((kegel(z) + dr) * c - s * q, (kegel(z) + dr) * s + c * q, z)
                for q, kk in ((.06, 1), (-.06, -1)):
                    f = [p(z0, -.1, q), p(z0, .20, q), p(z1, .20, q), p(z1, -.1, q)]
                    N.flaeche(f[::-1] if kk > 0 else f, 'fuge', plan=_pl(N, (-s * kk, c * kk, 0)))
                N.flaeche([p(z0, .20, -.06), p(z0, .20, .06), p(z1, .20, .06), p(z1, .20, -.06)], 'fuge', plan=_pl(N, (c, s, 0)))
            streifen(364.6, 370.1, 27.3, 27.1, g, .04, 'fuge', .04)
            streifen(371.8, 376.2, 26.7, 26.5, g, .04, 'fuge', .04)
        for k in range(24):  # helle Stützen hinter dem Glas
            for z0, z1, v in ((335.9, 338.6, .3), (341.5, 344.2, .6), (347.1, 352.2, 0.)):
                streifen(z0, z1, kegel(z0), kegel(z1), R(15 * (k + v) + 1.9), .42, 'stuetze', -.10)
    # oberer Schaft 377 bis 443 m
    ro = lambda z: 13.0 - (z - 377) * .010
    _korb(N, st, 377, 444, 12, ro, .52, .26, 8.4, 11.)
    N.dreh([(7.4, 377), (7.4, 444)], 'dunkelgrau', n=nk, zu=False)
    if st < 2:  # Antennen und Bühnen am oberen Schaft
        for lage in range(6 if st == 0 else 3):
            z = 396 + lage * (6.3 if st == 0 else 13)
            for g in (12, 38, 142, 168, 192, 218, 322, 348):
                c, s = math.cos(R(g)), math.sin(R(g))
                quaderz(N, (c * 13., s * 13., c, s), -1.6, 1.6, 0, 3.0, z - .3, z, 'dunkelgrau')
                quaderz(N, (c * 14.6, s * 14.6, c, s), -.9, .9, -.4, 1.0, z, z + 2.4, 'stahl', 'u')
    # obere Plattform 443 bis 466 m
    N.dreh([(7.4, 439.9), (11.2, 440), (15.2, 443.), (16.3, 445.4)], 'paneel', n=nr, zu=False)
    N.dreh([(16.2, 445.4), (16.6, 448.6)], 'glas', n=nr, zu=False)
    N.dreh([(16.7, 448.6), (16.7, 450.4), (14.8, 450.5)], 'paneel', n=nr, zu=False)
    N.dreh([(14.6, 450.5), (15.1, 454.)], 'glas', n=nr, zu=False)
    N.dreh([(15.3, 454.), (15.3, 459.), (16.0, 459.1), (16.0, 463.5), (15.2, 463.6), (10.5, 463.5)], 'paneel', n=nr, zu=False)
    if st == 0:
        for k in range(nr):
            g = R(360 * (k + .5) / nr)
            streifen(454.1, 458.9, 15.3, 15.3, g, .04, 'fuge', .04)
            streifen(459.2, 463.4, 16., 16., g, .04, 'fuge', .04)
            streifen(445.5, 448.5, 16.25, 16.6, g, .06, 'stuetze', .04)
    if st == 0:  # Wendelgang aus Glas um die Plattform
        for k in range(30):
            t0, t1 = k / 30, (k + 1) / 30
            p = lambda t: ((17.0) * math.cos(R(20 + 300 * t)), (17.0) * math.sin(R(20 + 300 * t)), 446.5 + 6.5 * t)
            rohr(N, p(t0), p(t1), 1.25, 1.25, 'glas' if k % 2 else 'paneel', 6)
    _korb(N, st, 463, 497, 12, lambda z: 10.9 - (z - 463) * .018, .48, .24, 8.5, 11.)
    N.dreh([(6.4, 463), (6.4, 497)], 'dunkelgrau', n=nk, zu=False)
    N.dreh([(6.4, 496.3), (11., 496.4), (11., 498.2), (2.5, 498.3)], 'stahl', n=nr // 2, zu=False)
    # Antennenmast
    na = (16, 10, 6)[st]
    N.dreh([(2.1, 498), (2.1, 524)], 'stahl', n=na, zu=False)
    N.dreh([(2.1, 524), (4.2, 524.1), (4.2, 526), (3.2, 526.1), (3.2, 533), (4.3, 533.1), (4.3, 535), (4.0, 535.1), (4.0, 556), (4.4, 556.1), (4.4, 557.5), (3.1, 557.6)] if st < 2 else [(2.1, 524), (4., 524.1), (4., 557), (3.1, 557.6)], 'dunkelgrau', n=na, zu=False)
    if st == 2:
        N.dreh([(3.2, 557), (3.2, 619)], 'stahl', n=na, zu=False)
    else:
        z = 557.6
        for k in range(8):
            N.dreh([(2.5, z), (2.5, z + 1.7)], 'dunkelgrau', n=na, zu=False)
            N.dreh([(2.5, z + 1.7), (3.5, z + 1.75), (3.5, z + 7.5), (2.5, z + 7.55)], 'stahl', n=na, zu=False)
            z += 7.6
    N.dreh([(2.5, 618), (4.6, 619.), (5.2, 624.), (6.9, 628.), (7.2, 631.4), (6.6, 631.5), (6.4, 634.), (0, 634.)] if st < 2 else [(3., 618), (7., 629), (6.8, 634), (0, 634)], 'stahl', n=na, zu=False)
    return N


def _korb(N, st, z0, z1, m, r, dick, duenn, feld_, _):
    """Runder Gitterschaft mit m Stielen, Ringen und gekreuzten Streben"""
    P = lambda z, k: (r(z) * math.cos(2 * math.pi * k / m), r(z) * math.sin(2 * math.pi * k / m), z)
    n = max(1, round((z1 - z0) / feld_))
    for k in range(m) if st < 2 else range(0, m, 3):
        rohr(N, P(z0, k), P(z1, k), dick * (1, 1.05, 1.6)[st], dick * (1, 1.05, 1.6)[st], 'stahl', (6, 4, 3)[st])
    if st == 0:
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            for k in range(m):
                rohr(N, P(b, k), P(b, k + 1), duenn, duenn, 'stahl', 4)
                p, q = (k, k + 1) if (i + k) % 2 else (k + 1, k)
                rohr(N, P(a, p), P(b, q), duenn, duenn, 'stahl', 4)
    else:
        q = m if st == 1 else m // 2
        for k in range(q):
            a, b = k * m / q, (k + 1) * m / q
            N.flaeche([P(z0, a), P(z0, b), P(z1, b), P(z1, a)], 'raute', uv=[(a, 0), (b, 0), (b, n), (a, n)])


def _turmfarben(M, stahl, dreck=(.10, .10, .10), stab=.11):
    lack = dict(einfarbig=True, schmutz=.22, var=.06, streifen=.12, kante=0, dreck=dreck, patina=0.)
    s = sum(a * b for a, b in zip(stahl, (.2126, .7152, .0722)))
    f = tuple(c / s for c in stahl)
    M.foto('stahl', 'PaintedMetal012', 2.4, hell=s, farbe=f, nk=.5, dichte=.6, **lack)
    M.foto('raute', 'PaintedMetal012', 1., gitter=(2, 1., stab, .06), hell=s, farbe=f, dichte=.35, **{**lack, 'streifen': 0})


SKY = (35.710045, 139.810714, 0.)


def skytree(lib, aus):
    M = MalA('tokyo-skytree', lib, aus, name='Tokyo Skytree', gross=9., atlas=(2048, 1024, 512), ao_weite=5.)
    M.stapel = False
    M.winkel = 40.
    _turmfarben(M, (.65, .755, .83), stab=.145)
    M.farbton('paneel', (.52, .635, .745), rau=.5, schmutz=.12, var=.05, streifen=.1, kante=0, dichte=.8)
    M.farbton('stuetze', (.50, .67, .63), rau=.6, schmutz=0, var=.05, streifen=0, kante=0, dichte=.3)
    M.farbton('glas', (.090, .135, .195), rau=.12, schmutz=0, var=.12, streifen=0, kante=0, dichte=.6)
    M.farbton('fuge', (.125, .135, .150), rau=.5, schmutz=0, var=0, streifen=0, kante=0, dichte=.2)
    M.farbton('schacht', (.28, .33, .375), rau=.6, schmutz=.2, var=.1, streifen=.15, kante=0, dichte=.4)
    M.farbton('dunkelgrau', (.13, .145, .155), rau=.6, schmutz=.2, var=.12, streifen=.1, kante=0, dichte=.5)
    M.farbton('unterseite', (.34, .40, .45), rau=.6, schmutz=.1, var=.05, streifen=0, kante=0, dichte=.3)
    M.farbton('beton', (.36, .35, .33), rau=.9, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _skytree(M, st), kaefig=(.3, 1.5, 4.)[st])
    w = welt(*SKY)
    M.fertig(*SKY, wikidata='Q57965', name_lokal='東京スカイツリー', deckt=['tokyo-skytree'], sicht=30000, **boden(w, [(42 * math.cos(R(g)), 42 * math.sin(R(g))) for g in ECKEN for g in (g - 25, g + 25)], 5.2, 4., 25.), grund=[w(36 * math.cos(R(g)), 36 * math.sin(R(g))) for g in ECKEN for g in (g - 8, g + 8)])


# ---------- Tokio-Turm ----------
BREIT = [(-2, 45.), (0, 44.), (12, 37.2), (26, 30.4), (42, 24.6), (60, 19.6), (80, 15.8), (105, 13.0), (143, 10.4), (165, 9.2), (205, 7.0), (235, 5.8), (252, 5.2)]
INNEN = [(-2, 35.), (0, 34.), (12, 26.8), (26, 18.6), (36, 11.8), (43, 4.5), (46, 0.)]


def _tokioturm(M, st):
    """Gitterturm nach dem Vorbild von Paris, orange und weiß in Bändern, zweigeschossige Plattform auf 145 m, obere Kanzel auf 250 m"""
    N = M.netz('tokioturm%d' % st)
    w, xi = (lambda z: float(np.interp(z, *zip(*BREIT)))), (lambda z: float(np.interp(z, *zip(*INNEN))))
    farbe = lambda z: 'weiss' if 178 < z < 205 or 230 < z < 252 or 288 < z < 317 else 'orange'
    dicht = (1., 1.1, 1.7)[st]

    def alle(p, q, r0, r1, mat, n=4):
        """denselben Stab an allen vier Seiten"""
        for k in range(4):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
            d = lambda v: (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])
            rohr(N, d(p), d(q), r0, r1, mat, n, dreh=math.pi / 4)

    def tafel(p, mat, uv):
        for k in range(4):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
            N.flaeche([(x * c - y * s, x * s + y * c, z) for x, y, z in p], mat, uv=uv)
    # Eckstiele, ganze Höhe
    zs = ([-1.6, 6, 14, 24, 35, 46, 57, 69, 82, 95, 108, 120, 132, 143, 155, 167, 179, 192, 205, 218, 231] if st == 0 else [-1.6, 14, 30, 46, 69, 95, 143, 179, 205, 231] if st == 1 else [-1.6, 20, 46, 82, 143, 179, 205, 231])
    for z0, z1 in zip(zs, zs[1:]):
        f = farbe((z0 + z1) / 2)
        d = lambda z: (1.05 - .55 * min(1, max(z, 0) / 231)) * dicht
        alle((w(z0), -w(z0), z0), (w(z1), -w(z1), z1), d(z0), d(z1), f)
        if z1 <= 46:  # Beine: innere Stiele laufen als Bogen zur Mitte zusammen; vorn und in der Tiefe
            for s in (-1, 1):
                alle((s * xi(z0), -w(z0), z0), (s * xi(z1), -w(z1), z1), d(z0) * .72, d(z1) * .72, f)
            if st < 2:
                alle((xi(z0), -xi(z0), z0), (xi(z1), -xi(z1), z1), d(z0) * .6, d(z1) * .6, f)
            if st == 0:
                for s in (-1, 1):
                    A = lambda z, t: (s * (xi(z) + (w(z) - xi(z)) * t), -w(z), z)
                    I = lambda z, t: (s * xi(z), -(xi(z) + (w(z) - xi(z)) * t), z)
                    for Q, q in ((A, .34), (I, .26)):
                        alle(Q(z0, 0), Q(z1, 1), q, q, f)
                        alle(Q(z0, 1), Q(z1, 0), q, q, f)
                        alle(Q(z1, 0), Q(z1, 1), q * 1.1, q * 1.1, f)
            else:
                for s in (-1, 1):
                    p = [(s * xi(z0), -w(z0), z0), (s * w(z0), -w(z0), z0), (s * w(z1), -w(z1), z1), (s * xi(z1), -w(z1), z1)]
                    v = (z1 - z0) / 9
                    tafel(p if s > 0 else p[::-1], 'raute', [(0, 0), (1, 0), (1, v), (0, v)] if s > 0 else [(0, v), (1, v), (1, 0), (0, 0)])
        elif st == 0:
            q = .34 - .16 * z0 / 231
            alle((-w(z0), -w(z0), z0), (0, -w(z1), z1), q, q, f)
            alle((w(z0), -w(z0), z0), (0, -w(z1), z1), q, q, f)
            alle((-w(z1), -w(z1), z1), (w(z1), -w(z1), z1), q * 1.2, q * 1.2, f)
            zm = (z0 + z1) / 2
            for s in (-1, 1):
                alle((s * w(z0) * .5, -w(zm), zm), (s * w(z1), -w(z1), z1), q * .7, q * .7, f)
                alle((s * w(zm) * .5, -w(zm), zm), (s * w(zm), -w(zm), zm), q * .7, q * .7, f)
            if z0 < 140:
                alle((0, -w(z0), z0), (0, -w(z1), z1), q, q, f)
        else:
            n = (3, 1.5)[st - 1]
            v = (z1 - z0) / (2 * w(zs[-1]) / n) * .35
            tafel([(-w(z0), -w(z0), z0), (w(z0), -w(z0), z0), (w(z1), -w(z1), z1), (-w(z1), -w(z1), z1)], 'raute' if f == 'orange' else 'rautew', [(-n, 0), (n, 0), (n, v), (-n, v)])
    if st == 0:  # Bogen zwischen den Beinen
        pts = [(x, 46 - 9.5 * (abs(x) / 14) ** 2.2) for x in (-14, -10, -5, 0, 5, 10, 14)]
        for (a, za), (b, zb) in zip(pts, pts[1:]):
            alle((a, -w(za) - .1, za), (b, -w(zb) - .1, zb), .42, .42, 'orange')
    # Aufzugsschacht in der Mitte
    N.quader(-3.2, -3.2, 20, 3.2, 3.2, 143, 'schacht', ohne='uo')
    N.quader(-2., -2., 158, 2., 2., 232, 'schacht', ohne='uo')
    # Haus zwischen den Beinen: brauner Kasten mit Fenstern
    N.quader(-31, -19, UNTEN, 31, 19, 21.5, 'braun', ohne='u')
    N.quader(-24, -14, 21.5, 24, 14, 25, 'braun', ohne='u')
    if st < 2:
        for y, s in ((-19, -1), (19, 1)):
            for z in (5., 9.6, 14.2):
                for k in range(7):
                    if st == 1 and k:
                        continue
                    u0, u1 = (-28 + 8 * k, -28 + 8 * k + 6.6) if st == 0 else (-28, 27)
                    quaderz(N, (0, y, 0, s), u0 * s if s > 0 else -u1, u1 * s if s > 0 else -u0, 0, .12, z, z + 3.2, 'glas', 'h')
    # Hauptplattform mit abgeschrägten Ecken
    a, e = 15., 4.6
    acht = lambda q: [(-q + e, -q), (q - e, -q), (q, -q + e), (q, q - e), (q - e, q), (-q + e, q), (-q, q - e), (-q, -q + e)]
    N.flaeche([(x, y, 144.) for x, y in acht(a)][::-1], 'orange')
    for z0, z1, mat, q in ((144., 146.2, 'weiss', a), (146.2, 149.4, 'glas', a - .15), (149.4, 151., 'weiss', a), (151., 154.2, 'glas', a - .15), (154.2, 157.4, 'weiss', a)):
        r_ = acht(q)
        for p, o in zip(r_, r_[1:] + r_[:1]):
            N.flaeche([(*p, z0), (*o, z0), (*o, z1), (*p, z1)], mat)
            if st == 0 and mat == 'glas':
                F, L = rahmen(p, o)
                for k in range(round(L / 1.5) + 1):
                    u = -L / 2 + L * k / round(L / 1.5)
                    quaderz(N, F, u - .12, u + .12, 0, .22, z0, z1, 'weiss', 'hou')
    N.flaeche([(x, y, 157.4) for x, y in acht(a)], 'weiss')
    if st == 0:
        for p, o in kanten(ring(10.6, 10.6)):  # Kragträger unter der Plattform
            for t in (0, .33, .67, 1.):
                x, y = p[0] + (o[0] - p[0]) * t, p[1] + (o[1] - p[1]) * t
                k = 14.6 / max(abs(x), abs(y))
                rohr(N, (x * .98, y * .98, 137.5), (x * k, y * k, 144.), .3, .3, 'orange', 4)
    # obere Kanzel
    n = (24, 14, 7)[st]
    N.dreh([(2., 228.9), (5.6, 229), (7.6, 231.5), (8.6, 233.)], 'weiss', n=n, zu=False)
    N.dreh([(8.5, 233.), (8.5, 235.2)], 'glas', n=n, zu=False)
    N.dreh([(8.8, 235.2), (8.8, 236.2), (5., 236.3)], 'weiss', n=n, zu=False)
    N.dreh([(5., 236.2), (5.6, 243.4)], 'dunkelgrau', n=n, zu=False)
    N.dreh([(5.5, 243.2), (8.2, 243.4), (8.0, 250.)], 'weiss', n=n, zu=False)
    N.dreh([(8.0, 250.), (7.8, 256.5), (2.2, 256.8)], 'orange', n=n, zu=False)
    # Antennenmast
    for z0, z1, r0, r1, f in ((256, 289, 2.4, 2.3, 'orange'), (289, 316, 1.7, 1.45, 'weiss'), (316, 324, 1.6, 1.3, 'orange')):
        ecken = lambda z, r: [(x * r, y * r, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if st == 0:
            for p, q in zip(ecken(z0, r0), ecken(z1, r1)):
                rohr(N, p, q, .22, .2, f, 4)
        A, B = ecken(z0, r0 * .96), ecken(z1, r1 * .96)
        for k in range(4):
            j = (k + 1) % 4
            v = (z1 - z0) / (2 * r0)
            N.flaeche([A[k], A[j], B[j], B[k]], 'raute' if f == 'orange' else 'rautew', uv=[(0, 0), (1, 0), (1, v), (0, v)])
        rohr(N, (0, 0, z0), (0, 0, z1), .62 * dicht, .5 * dicht, f, 5 if st < 2 else 3)
    rohr(N, (0, 0, 324), (0, 0, 332.9), .5 * dicht, .16, 'orange', 6 if st < 2 else 3)
    # Fußsockel
    for x, y in ring(42.5, 42.5):
        q0, q1 = ring(6.2, 6.2), ring(3.4, 3.4)
        for (p, o), (r_, t) in zip(kanten(q0), kanten(q1)):
            N.flaeche([(x + p[0], y + p[1], UNTEN), (x + o[0], y + o[1], UNTEN), (x + t[0], y + t[1], 4.2), (x + r_[0], y + r_[1], 4.2)], 'dunkelgrau')
        N.flaeche([(x + p[0], y + p[1], 4.2) for p in q1], 'dunkelgrau')
    return N


TOKIO = (35.658575, 139.745444, 34.)


def tokioturm(lib, aus):
    M = MalA('tokyo-tower', lib, aus, name='Tokio-Turm', gross=6., atlas=(2048, 1024, 512), ao_weite=3.)
    M.stapel = False
    M.winkel = 40.
    lack = dict(einfarbig=True, schmutz=.2, var=.06, streifen=.12, kante=0, dreck=(.12, .03, .015), patina=0.)
    f = (.60, .085, .022)
    s = sum(a * b for a, b in zip(f, (.2126, .7152, .0722)))
    fn = tuple(c / s for c in f)
    M.foto('orange', 'PaintedMetal012', 2.4, hell=s, farbe=fn, nk=.5, dichte=.7, **lack)
    M.foto('raute', 'PaintedMetal012', 1., gitter=(2, 1., .12, .07), hell=s, farbe=fn, dichte=.4, **{**lack, 'streifen': 0})
    M.farbton('weiss', (.70, .69, .66), rau=.5, schmutz=.25, var=.05, streifen=.15, kante=0, dichte=.7)
    M.foto('rautew', 'PaintedMetal012', 1., gitter=(2, 1., .12, .07), hell=.66, farbe=(1.02, 1., .96), dichte=.4, **{**lack, 'streifen': 0, 'dreck': (.1, .1, .1)})
    M.farbton('glas', (.030, .042, .050), rau=.12, schmutz=0, var=.12, streifen=0, kante=0, dichte=.6)
    M.farbton('braun', (.060, .036, .032), rau=.7, schmutz=.25, var=.08, streifen=.2, kante=0, dichte=.5)
    M.farbton('schacht', (.16, .15, .145), rau=.6, schmutz=.2, var=.12, streifen=.15, kante=0, dichte=.4)
    M.farbton('dunkelgrau', (.12, .13, .14), rau=.6, schmutz=.2, var=.12, streifen=.1, kante=0, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _tokioturm(M, st), kaefig=(.2, .9, 2.5)[st])
    w = welt(*TOKIO)
    M.fertig(*TOKIO, wikidata='Q183536', name_lokal='東京タワー', deckt=['tokyo-tower'], sicht=20000, **boden(w, ring(48, 48), 34., 4., 25.), grund=[w(x, y) for x, y in ring(46, 46)])


if __name__ == '__main__':
    arbeite(globals(), argumente())
