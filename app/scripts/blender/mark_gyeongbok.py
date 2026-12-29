# Wahrzeichen Seoul, Palast Gyeongbokgung: Gwanghwamun auf seinem Steinsockel, Heungnyemun (dasselbe Modell steht noch einmal als Geunjeongmun), die Wandelgänge des ersten Hofs, Geunjeongjeon auf der zweistufigen Terrasse,
# der Eckturm Dongsipjagak und das kleine Seitentor Hyeopsaengmun, durch das die Strecke führt. Grundrisse aus der Karte (OSM), Höhen aus Fotos geschätzt; Tafeln ohne Schrift.
# Achsen: y nach Norden entlang der Palastachse (2,26 Grad), Schauseite -y, Meter. Bauteile in mark_teile_china.py und mark_teile_asien.py, Farben wie bei der koreanischen Tempelhalle
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, Dach, Gestellt, MalA, arbeite, feld, kanten, quaderz, rahmen, riegel, ring, saeule, treppe, welt  # noqa: E402
from mark_teile_china import achsen, chinafirste, dougong, malbalken, marmorgelaender, torsockel  # noqa: E402
from typ_tempel_china import _koreafarben  # noqa: E402

NORD = 2.26
R0 = math.radians(NORD)


def ort(x, y):
    """Punkt im Achsenkreuz des Palasts (Ursprung in der Mitte von Geunjeongjeon) -> (lat, lon, nord)"""
    return (37.578538 + (y * math.cos(R0) - x * math.sin(R0)) / 110950, 126.977009 + (x * math.cos(R0) + y * math.sin(R0)) / (111320 * math.cos(math.radians(37.578538))), NORD)


# ---------- Hallen ----------
def _dach(N, st, A, B, z, hoch, art, ue, auf=1.0, tiere=5, kopf=1.25, tier=.36, first=(.42, .92, .36, .50), **kw):
    """Koreanisches Palastdach: graue Ziegel, grüne Untersicht mit bunten Sparrenköpfen, alle Firste weiß gekalkt, oben Firstköpfe, auf den Graten kleine Figuren"""
    D = Dach(N, st, A, B, z, hoch, art, ue=ue, hohl=.42, auf=auf, lauf=A * .72, weit=.42, dick=.12, stark=2., **kw)
    D.decke().traufe(leiste='rot', koepfe='gold', holz='gruen', unter='gruen', spitze='gruen', echt=(), rund=st == 0)
    chinafirste(D, hb=first[0], hh=first[1], gb=first[2], gh=first[3], kopf=kopf, zahl=tiere, tier=tier)
    if art == 'irimoya':
        D.giebel(feld='rotbraun', holz='rot', brett=.6, zier=None, unter='rot')
    return D


def _brett(N, a, b, z0, z1, st, art='tor'):
    """Rot gestrichene Bretterwand zwischen zwei Säulen, darüber ein grünes Gitterband; art 'tor': zwei Flügel mit Fuge, 'gitter': grüne Gittertüren, 'weiss': aufgeschlagene Flügel mit heller Rückseite"""
    F, L = rahmen(a, b)
    zt = z0 + (z1 - z0) * (.80 if art == 'tor' else .72)
    feld(N, a, b, z0, zt, {'tor': 'rotbraun', 'gitter': 'tuergruen', 'weiss': 'weiss'}[art])
    feld(N, a, b, zt, z1, 'gitterfern')
    quaderz(N, F, -L / 2, L / 2, -.02, .10, zt - .09, zt + .09, 'lack', 'hlr')
    if st == 0:
        n = max(2, round(L / .30))
        for k in range(1, n):  # Stäbe des Oberlichts
            u = -L / 2 + L * k / n
            quaderz(N, F, u - .035, u + .035, 0., .05, zt + .09, z1, 'tuergruen', 'hou')
        m = 2 if art == 'tor' else 4
        for k in range(1, m):
            u = -L / 2 + L * k / m
            quaderz(N, F, u - .05, u + .05, 0., .06, z0, zt - .09, 'lack', 'hou')
        if art == 'gitter':
            for k in range(1, round(L / .28)):
                u = -L / 2 + L * k / round(L / .28)
                quaderz(N, F, u - .02, u + .02, 0., .04, z0 + .9, zt - .09, 'gitterfern', 'hou')
            for k in range(1, 7):
                z = z0 + .9 + (zt - z0 - .99) * k / 7
                quaderz(N, F, -L / 2, L / 2, 0., .035, z - .02, z + .02, 'gitterfern', 'hlrou')
        else:
            for z in (z0 + .5, z0 + (zt - z0) * .55):
                quaderz(N, F, -L / 2, L / 2, 0., .05, z - .06, z + .06, 'lack', 'hlr')


def _halle(N, st, fx, fy, z, hs, r, wand, balken=.75, dh=1.1, aus=1.0, ue=2.6, unten=(1.6, 1.75), oben=None, art='walm', sp=.62, tiere=5, kopf=1.25, tafel=None, dg=3., stufe=1.):
    """Doppelte Traufe. fx, fy: Jochbreiten; wand(N, Seite, Joch, a, b, z0, z1): füllt ein Feld; unten: (Tiefe bis zur oberen Wand, Anstieg) des unteren Dachs; oben: x, y halbe Maße der oberen Wand, h ihre Höhe, hoch Anstieg des Dachs, ue"""
    xs, ys = achsen(fx), achsen(fy)
    X, Y, H = xs[-1], ys[-1], z + hs
    for x in xs:
        for y in ys:
            if (abs(x) > X - .1 or abs(y) > Y - .1) and (st < 2 or y < -Y + .1):
                saeule(N, x, y, z, H, r, st, fuss=None, stein='marmor', n=(14, 6, 4)[st])
    for s, (a, b) in enumerate(kanten(ring(X, Y))):
        F0, _ = rahmen(a, b)
        Q = (xs, ys)[s % 2]
        p = lambda u: (F0[0] - F0[3] * u, F0[1] + F0[2] * u)
        for i, (u0, u1) in enumerate(zip(Q, Q[1:])):
            malbalken(N, p(u0), p(u1), H - balken, balken, st, i % 2, vor=r * .7, d=r * 1.4, schmal=False)
            wand(N, s, i, p(u0), p(u1), z, H - balken)
    N.flaeche([(-X, Y, H - .05), (X, Y, H - .05), (X, -Y, H - .05), (-X, -Y, H - .05)], 'gruen')
    dougong(N, X + .08, Y + .08, H, dh, aus, st, sp, nasen=True)
    t, h = unten
    zt = H + dh * .62
    _dach(N, st, X + ue, Y + ue, zt, h, 'rock', ue, auf=1.0 * stufe, tiere=tiere, kopf=0, tief=t + ue)
    o, z1 = oben, zt + h
    ox, oy, zo = o['x'], o['y'], z1 + o['h']
    N.quader(-ox + .04, -oy + .04, z1 - 1.0, ox - .04, oy - .04, zo, 'rotbraun', ohne='uo')
    ex, bh = [x * ox / X for x in xs], balken * .8
    zf = zo - bh
    for s, (a, b) in enumerate(kanten(ring(ox, oy))):  # Fensterband unter den Balken: grüne Gitter zwischen roten Pfosten
        F0, L = rahmen(a, b)
        Q = ex if s % 2 == 0 else [-oy, oy] if oy < 4 else [-oy, 0., oy]
        p = lambda u: (F0[0] - F0[3] * u, F0[1] + F0[2] * u)
        for i, (u0, u1) in enumerate(zip(Q, Q[1:])):
            malbalken(N, p(u0), p(u1), zf, bh, st, i % 2, vor=.12, d=.1, schmal=False, unten=False)
            if st < 2:
                n = max(2, round((u1 - u0) / 1.5))
                for k in range(n):
                    um = u0 + (u1 - u0) * (k + .5) / n
                    w = (u1 - u0) / n / 2 - .12
                    F = (*p(um), F0[2], F0[3])
                    quaderz(N, F, -w, w, -.02, .03, z1 + .22, zf - .06, 'tuergruen', 'hou')
                    if st == 0:
                        quaderz(N, F, -w + .12, w - .12, .0, .05, z1 + .34, zf - .18, 'gitterfern', 'hlrou')
            else:
                feld(N, p(u0), p(u1), z1 + .2, zf, 'tuergruen', vor=.02)
        if st < 2:
            riegel(N, a, b, z1 + .02, z1 + .22, .18, 'lack', vor=.05)
    dougong(N, ox + .12, oy + .12, zo, dh, aus, st, sp, nasen=True)
    u = o.get('ue', ue)
    _dach(N, st, ox + u, oy + u, zo + dh * .62, o['hoch'], art, u, auf=1.05 * stufe, tiere=tiere, kopf=kopf, dg=dg, ein=.8, **o.get('dach', {}))
    if tafel and st < 2:
        w, hh, m = tafel
        F = (0., -oy - aus * .62, 0., -1.)
        quaderz(N, F, -w, w, -.1, .10, zo + .05, zo + .05 + hh, 'rot', '')
        quaderz(N, F, -w + .16, w - .16, .0, .13, zo + .19, zo - .09 + hh, m, 'h')


def _sockel(N, st, X, Y, z, stufen=1, mat='terrasse'):
    """Granitterrasse mit Randplatten"""
    N.quader(-X, -Y, UNTEN, X, Y, z - .16, mat, ohne='uo')
    N.quader(-X - .05, -Y - .05, z - .18, X + .05, Y + .05, z, 'marmor', ohne='')


# ---------- Gwanghwamun ----------
GW = ort(-5.6, -290.2)


def _mauer(N, st, x0, x1, y, h, stufe=0.):
    """Stück der Palastmauer entlang x: heller Granit, obenauf ein kleines Ziegeldach"""
    N.quader(x0, y - .75, UNTEN, x1, y + .75, h, 'stein', ohne='uo' + ('lr' if st == 2 else ''))
    G = Gestellt(N, (x0 + x1) / 2, y)
    D = Dach(G, st, (x1 - x0) / 2, 1.35, h + .22, .62, 'kirizuma', ein=.05, ue=.6, hohl=.25, auf=0., dick=.08)
    D.hornig = False
    D.decke()
    for s in (-1, 1):
        a, b = ((x0, y - 1.35), (x1, y - 1.35)) if s < 0 else ((x1, y + 1.35), (x0, y + 1.35))
        feld(N, a, b, h, h + .22, 'rand')
    for x, v in ((x0, -1), (x1, 1)):
        p = [(x, y - 1.35, h), (x, y + 1.35, h), (x, y + 1.35, h + .22), (x, y, h + .84), (x, y - 1.35, h + .22)]
        N.flaeche(p if v > 0 else p[::-1], 'dunkelziegel')
    N.flaeche([(x0, y + 1.35, h), (x1, y + 1.35, h), (x1, y - 1.35, h), (x0, y - 1.35, h)], 'stein')
    D.grat([(-(x1 - x0) / 2, 0., h + .82), ((x1 - x0) / 2, 0., h + .82)], .26, .22, mat='dunkelziegel', kappe='rand')


def _gwanghwamun(M, st):
    N = M.netz('gwanghwamun%d' % st)
    X, Y, H = 15.0, 6.3, 7.9
    tore = [(-9.3, 2.05, 5.2), (0., 2.75, 6.0), (9.3, 2.05, 5.2)]
    torsockel(N, st, X, Y, H, .55, tore, mat='stein', fuss=0, rahmen_=None, innen='stein')
    for x, w, h in tore:  # geschlossene rote Torflügel in der Laibung
        n = (10, 6, 4)[st]
        um = [(x - w, 0.), (x - w, h - w)] + [(x + math.cos(math.pi * (1 - k / n)) * w, h - w + math.sin(math.pi * k / n) * w) for k in range(1, n)] + [(x + w, h - w), (x + w, 0.)]
        N.flaeche([(u, -Y + 1.6, z) for u, z in um[::-1]], 'rotbraun')
        N.flaeche([(u, -Y + 1.7, z) for u, z in um], 'rotbraun')
        if st == 0:
            for u0, u1, z0, z1 in ((x - .06, x + .06, 0., h - .05), (x - w, x + w, 1.2, 1.36), (x - w, x + w, h - w - .1, h - w + .1)):
                quaderz(N, (0., -Y + 1.6, 0., -1.), u0, u1, 0., .07, z0, z1, 'lack', 'h')
    for s, (a, b) in enumerate(kanten(ring(X, Y))):  # Brüstung aus dunklem Ziegel mit hellen Feldern
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2 - .1, L / 2 + .1, -.55, .10, H - .02, H + .16, 'marmor', 'u')
        quaderz(N, F, -L / 2, L / 2, -.5, .02, H + .16, H + 1.15, 'dunkelziegel', 'ulr')
        quaderz(N, F, -L / 2 - .06, L / 2 + .06, -.6, .12, H + 1.15, H + 1.30, 'rand', '')
        if st < 2:
            n = 10 if s % 2 == 0 else 4
            for k in range(n):
                u = -L / 2 + L * (k + .5) / n
                quaderz(N, F, u - .46, u + .46, .02, .05, H + .24, H + 1.04, 'kalk', 'h')
                if st == 0:
                    e = [(u + math.cos(math.pi * j / 4) * .20, H + .64 + math.sin(math.pi * j / 4) * .20) for j in range(8)]
                    N.flaeche([(F[0] - F[3] * q + F[2] * .055, F[1] + F[2] * q + F[3] * .055, zz) for q, zz in e], 'dunkelziegel')
        if s % 2 == 0 and st < 2:  # Wasserspeier
            for k in range(6):
                u = -L / 2 + L * (k + .5) / 6
                quaderz(N, F, u - .16, u + .16, .0, .75, H - .55, H - .22, 'marmor', 'h')
    wand = lambda N, s, i, a, b, z0, z1: _brett(N, a, b, z0, z1, st)
    _halle(N, st, [7.8, 8.6, 7.8], [3.9, 3.9], H + .1, 3.9, .30, wand, balken=.75, dh=1.15, aus=1.05, ue=3.1, unten=(1.3, 1.45), sp=.66, tiere=7, kopf=1.6,
           oben=dict(x=10.8, y=2.7, h=1.95, hoch=3.45, ue=3.1, dach=dict(firstl=8.0)), tafel=(1.9, 1.35, 'dunkel'))
    for s in (-1, 1):  # Mauer mit gestuftem Dach, in Stücken nach außen niedriger
        for k, (u0, u1, h) in enumerate(((14.7, 20.5, 6.4), (20.5, 26.5, 5.6), (26.5, 40.5, 5.2), (40.5, 54.7, 5.0))):
            _mauer(N, st, *sorted((s * u0, s * u1)), .1 if s < 0 else .6, h)
    return N


# ---------- Heungnyemun und Geunjeongmun ----------
HM, GM = ort(-2.35, -176.1), ort(-2.0, -90.1)


def _heungnyemun(M, st):
    """Drei Joche, vorn und hinten offen, in der Mittelachse Torflügel (die mittleren stehen auf), Granitterrasse mit Stufen über die ganze Breite"""
    N = M.netz('heungnyemun%d' % st)
    z, X, Y = 1.0, 8.4, 4.6
    _sockel(N, st, X + 1.9, Y + 1.5, z)
    for s in (-1, 1):
        treppe(N, (0., s * (Y + 1.55), 0, s), X + .6, 1.7, 0., z, st, mat='marmor', wange=.35, steig=.2)
        if st < 2:  # Rampenstein in der Mitte
            y0, y1 = s * (Y + 1.56), s * (Y + 3.3)
            p = [(-1.5, y0, z + .05), (1.5, y0, z + .05), (1.5, y1, .16), (-1.5, y1, .16)]
            N.flaeche(p if s > 0 else p[::-1], 'terrasse')
            for x in (-1.5, 1.5):
                quaderz(N, (x, (y0 + y1) / 2, 1., 0.), -.87, .87, -.16, .16, .1, z * .75, 'marmor', 'u')

    def wand(N, s, i, a, b, z0, z1):
        if s % 2:
            _brett(N, a, b, z0, z1, st)
            feld(N, b, a, z0, z1, 'rotbraun', vor=.05)
        elif st < 2:  # vorn und hinten offen, nur ein Gitterband unter dem Balken
            feld(N, a, b, z1 - .5, z1, 'tuergruen')
    _halle(N, st, [5.2, 6.4, 5.2], [Y, Y], z, 5.1, .30, wand, balken=.85, dh=1.05, aus=1.0, ue=2.55, unten=(1.35, 1.5), sp=.62, tiere=5, kopf=1.35,
           oben=dict(x=7.0, y=3.25, h=1.9, hoch=3.25, ue=2.5, dach=dict(firstl=4.4)), tafel=(1.05, .95, 'dunkel'))
    xs, zt = achsen([5.2, 6.4, 5.2]), z + 4.25
    for i, (a, b) in enumerate(zip(xs, xs[1:])):  # Torebene unter dem First
        for k in (-1, 1):
            A, B = ((a, 0.), (b, 0.)) if k < 0 else ((b, 0.), (a, 0.))
            feld(N, A, B, zt - 1.0, zt, 'rotbraun', vor=.06)
        w = (b - a) / 2
        for q in (-1, 1) if st < 2 else ():  # Flügel, nach innen aufgeschlagen
            x = (a + b) / 2 + q * (w - .35)
            N.quader(x - .06, .1, z + .1, x + .06, w - .3, zt - 1.0, 'rotbraun', ohne='uo')
    for x in xs[1:-1] if st < 2 else ():
        saeule(N, x, 0., z, zt + .8, .27, st, fuss=None, stein='marmor', n=(12, 5)[st])
    return N


# ---------- Wandelgänge ----------
def _gang(N, st, pfad, X=4.0, U=5.45, zt=4.3, zf=6.7, enden=(True, True), feldl=3.9, offen=True):
    """Überdachter Gang entlang pfad (Mittellinie, außen rechts der Laufrichtung): außen Mauer aus Haustein, darüber rote Felder mit grünen Gitterfenstern, zum Hof offene rote Säulen. Ecken auf Gehrung"""
    n = len(pfad)
    norm = []
    for a, b in zip(pfad, pfad[1:]):
        l = math.dist(a, b)
        norm.append(((b[1] - a[1]) / l, -(b[0] - a[0]) / l))
    def reihe(v):  # Linie im Abstand v nach außen
        p = []
        for i, q in enumerate(pfad):
            m = [norm[max(i - 1, 0)], norm[min(i, n - 2)]]
            k = 1 + m[0][0] * m[1][0] + m[0][1] * m[1][1]
            p.append((q[0] + v * (m[0][0] + m[1][0]) / k, q[1] + v * (m[0][1] + m[1][1]) / k))
        return p
    zd = lambda v: zt + (zf - zt) * ((1 - .28) * (1 - abs(v) / U) + .28 * (1 - abs(v) / U) ** 2)  # Dachlinie, leicht durchhängend
    vs = [U * k for k in ((1., .72, .40, 0.), (1., .5, 0.), (1., 0.))[st]]
    vs = vs + [-v for v in vs[-2::-1]]
    b = N.mal.mats['ziegel']['breite']
    lauf = [0.]
    for p, q in zip(pfad, pfad[1:]):
        lauf.append(lauf[-1] + math.dist(p, q))
    for v0, v1 in zip(vs, vs[1:]):
        P, Q = reihe(v0), reihe(v1)
        w0, w1 = (math.hypot(U - abs(v), zd(v) - zt) / b for v in (v0, v1))
        for i in range(n - 1):
            d = (pfad[i + 1][0] - pfad[i][0], pfad[i + 1][1] - pfad[i][1])
            l = math.hypot(*d)
            u = lambda q: ((q[0] - pfad[i][0]) * d[0] + (q[1] - pfad[i][1]) * d[1]) / l / b
            N.flaeche([(*P[i], zd(v0)), (*P[i + 1], zd(v0)), (*Q[i + 1], zd(v1)), (*Q[i], zd(v1))], 'ziegel', uv=[(u(P[i]), w0), (u(P[i + 1]), w0), (u(Q[i + 1]), w1), (u(Q[i]), w1)])
    aussen, innen = reihe(U), reihe(-U)
    wa, wi = reihe(X), reihe(-X)
    for i in range(n - 1):
        for A, B, W, V in ((aussen[i], aussen[i + 1], wa[i], wa[i + 1]), (innen[i + 1], innen[i], wi[i + 1], wi[i])):
            F, L = rahmen(A, B)
            q = lambda p, z: (*p, z)
            N.flaeche([q(A, zt - .12), q(B, zt - .12), q(B, zt), q(A, zt)], 'rand')
            if st < 2:
                N.flaeche([q(A, zt - .34), q(B, zt - .34), q(B, zt - .12), q(A, zt - .12)], 'koepfe', uv=[(0, 0), (L / 1.28, 0), (L / 1.28, 1), (0, 1)])
            zu = zt - (.34 if st < 2 else .12)
            N.flaeche([q(W, zu + .30), q(V, zu + .30), q(B, zu), q(A, zu)], 'sparren', uv=[(0, 1.1), (L / 1.28, 1.1), (L / 1.28, 0), (0, 0)])
        D = Dach(N, st, 1., 1., 0., 1., 'kirizuma')
        D.grat([(*pfad[i], zf - .04), (*pfad[i + 1], zf - .04)], .34, .40, mat='dunkelziegel', kappe='rand')
        # Außenwand
        a, c = wa[i], wa[i + 1]
        F, L = rahmen(a, c)
        zk = zt + .10
        quaderz(N, F, -L / 2, L / 2, -.2, .06, UNTEN, .35, 'marmor', 'uh')
        quaderz(N, F, -L / 2, L / 2, -.2, .0, .35, 1.55, 'stein', 'uh')
        feld(N, a, c, 1.55, zk, 'rosa')
        m = max(1, round(L / feldl))
        malbalken(N, a, c, zk - .55, .55, st, 0, vor=.10, d=.1, schmal=False, unten=False) if st == 2 else None
        for k in range(m):
            u0, u1 = -L / 2 + L * k / m, -L / 2 + L * (k + 1) / m
            p = lambda u: (F[0] - F[3] * u, F[1] + F[2] * u)
            if st < 2:
                malbalken(N, p(u0), p(u1), zk - .55, .55, st, k % 2, vor=.10, d=.1, schmal=False, unten=False)
                quaderz(N, F, u0 - .13, u0 + .13, .0, .12, .35, zk - .5, 'lack', 'hou')
                um = (u0 + u1) / 2
                quaderz(N, F, um - .62, um + .62, .0, .06, 1.95, 3.05, 'lack', 'h')
                quaderz(N, F, um - .50, um + .50, .06, .07, 2.07, 2.93, 'gitterfern' if st == 0 else 'tuergruen', 'hlrou')
                if st == 0:
                    for j in range(1, 7):
                        quaderz(N, F, um - .5 + j / 7 - .02, um - .5 + j / 7 + .02, .07, .10, 2.07, 2.93, 'tuergruen', 'hou')
            else:
                um = (u0 + u1) / 2
                quaderz(N, F, um - .55, um + .55, .0, .04, 2., 3., 'tuergruen', 'hlrou')
        if st < 2:
            for z in (1.55, zk - .75):
                quaderz(N, F, -L / 2, L / 2, .0, .09, z, z + .16, 'lack', 'hlr')
        # Hofseite: Säulen vor dunkler Tiefe
        a, c = wi[i + 1], wi[i]
        F, L = rahmen(a, c)
        quaderz(N, F, -L / 2, L / 2, -2., .5, UNTEN, .35, 'marmor', 'uhlr')
        m = max(1, round(L / feldl))
        for k in range(m):
            p = lambda u: (F[0] - F[3] * u, F[1] + F[2] * u)
            u0, u1 = -L / 2 + L * k / m, -L / 2 + L * (k + 1) / m
            if st < 2:
                malbalken(N, p(u0), p(u1), zk - .55, .55, st, k % 2, vor=.10, d=.2, schmal=False)
                saeule(N, *p(u0), .35, zk, .19, st, fuss=None, stein='marmor', n=(10, 4)[st])
        g = rahmen(a, c)[0]
        q = lambda p: (p[0] - g[2] * X, p[1] - g[3] * X)
        feld(N, q(a), q(c), .35, zk, 'rosa' if st < 2 else 'rotbraun')
        N.flaeche([(*q(a), .35), (*q(c), .35), (*c, .35), (*a, .35)][::-1], 'terrasse')
    for i, an in ((0, enden[0]), (n - 1, enden[1])):  # Giebelwände an freien Enden
        if an:
            q = [(*reihe(v)[i], zd(v) - .05) for v in vs]
            f = [(*wa[i], UNTEN)] + [(p if abs(v) < U else (*(wa if v > 0 else wi)[i], zt)) for p, v in zip(q, vs)] + [(*wi[i], UNTEN)]
            N.flaeche(f[::-1] if i else f, 'rosa')


GG = ort(-2., -138.)


def _gaenge(M, st):
    """Beide Gänge des Hofs zwischen Heungnyemun und Geunjeongmun, dazu die Rückseite des Hofs neben Geunjeongmun"""
    N = M.netz('gaenge%d' % st)
    P = lambda *q: [(x + 2., y + 138.) for x, y in q]
    _gang(N, st, P((-12.9, -175.6), (-55.9, -175.6), (-55.9, -93.))[::-1], enden=(True, True))
    _gang(N, st, P((8.2, -175.6), (52., -175.6), (52., -93.)), enden=(True, True))
    _gang(N, st, P((-12.2, -88.6), (-61.4, -88.6)), X=3.2, U=4.4, enden=(True, True))
    _gang(N, st, P((57.2, -88.6), (8.2, -88.6)), X=3.2, U=4.4, enden=(True, True))
    return N


# ---------- Geunjeongjeon ----------
GJ = ort(-1.65, .65)


def _geunjeongjeon(M, st):
    """Thronhalle: fünf mal fünf Joche auf zweistufiger Steinterrasse mit Geländern, doppelte Traufe, Fußwalm; Türen grün, in der Mitte und an den Seiten aufgeschlagen"""
    N = M.netz('geunjeongjeon%d' % st)
    for X, Y0, Y1, z0, z1 in ((29.5, -31., 24., UNTEN, 1.45), (24., -23., 20., 1.4, 2.85)):  # Vorplatz vorn tiefer als hinten
        r = [(-X, Y0), (X, Y0), (X, Y1), (-X, Y1)]
        for a, b in kanten(r):
            feld(N, a, b, z0, z1 - .22, 'stein')
            riegel(N, a, b, z1 - .24, z1, .5, 'marmor', vor=-.13, ohne='u')
        N.flaeche([(*p, z1 - .02) for p in r], 'terrasse')
        zs = 0. if z0 < 0 else 1.45
        for x in (0.,):
            treppe(N, (x, Y0 - .1, 0, -1), 3.6, 2.6, zs, z1, st, mat='marmor', wange=.5, steig=.19)
        if st < 2:
            g = .3
            for a, b in (((-X + g, Y0 + g), (-4.2, Y0 + g)), ((4.2, Y0 + g), (X - g, Y0 + g)), ((X - g, Y0 + g), (X - g, Y1 - g)), ((X - g, Y1 - g), (-X + g, Y1 - g)), ((-X + g, Y1 - g), (-X + g, Y0 + g))):
                marmorgelaender(N, a, b, z1, 1.0, st, sp=2.2, voll=False)
    z = 3.25
    _sockel(N, st, 17.2, 12.4, z)

    def wand(N, s, i, a, b, z0, z1):
        if s == 2:
            return _brett(N, a, b, z0, z1, st, 'gitter')
        if s == 0 and i == 2:
            feld(N, a, b, z0 + (z1 - z0) * .72, z1, 'gitterfern')
            F, L = rahmen(a, b)
            quaderz(N, F, -L / 2, L / 2, -2., -1.98, z0, z1, 'dunkel', 'hlrou')
            for k in (-1, 1):
                u = sorted((k * L / 2, k * L / 4))
                quaderz(N, F, *u, .0, .06, z0, z0 + (z1 - z0) * .72, 'weiss', 'hou')
            return
        _brett(N, a, b, z0, z1, st, 'gitter')
    _halle(N, st, [5.1, 6.4, 7.0, 6.4, 5.1], [4.2] * 5, z, 5.9, .36, wand, balken=1.0, dh=1.45, aus=1.35, ue=3.9, unten=(2.6, 2.5), sp=.72, tiere=7, kopf=1.9, art='irimoya', dg=5.2,
           oben=dict(x=12.6, y=8.1, h=2.2, hoch=5.6, ue=3.8), tafel=(1.7, 1.5, 'dunkel'))
    return N


# ---------- Dongsipjagak ----------
DA = ort(223.6, -260.8)


def _eckturm(M, st):
    """Eckturm der alten Palastmauer: Granitsockel, Brüstung aus Ziegel, Pavillon mit drei mal drei Jochen und Zeltdach, an der Westseite der Rest des Aufgangs mit kleinem Tor"""
    N = M.netz('eckturm%d' % st)
    H, X, Y = 4.7, 4.75, 5.0
    for a, b in kanten([(-1, -1), (1, -1), (1, 1), (-1, 1)]):  # drei Absätze, jeder etwas zurückgesetzt
        for z0, z1, v in ((UNTEN, 1.7, .30), (1.7, 3.6, .14), (3.6, H, 0.)):
            p = lambda q, z: (q[0] * (X + v), q[1] * (Y + v), z)
            feld(N, p(a, 0)[:2], p(b, 0)[:2], z0, z1, 'stein')
            e = v - (.16 if v > .2 else .14)
            if v:
                q = lambda c: (c[0] * (X + e), c[1] * (Y + e), z1)
                N.flaeche([p(a, z1), p(b, z1), q(b), q(a)], 'stein')
    N.flaeche([(-X, -Y, H), (X, -Y, H), (X, Y, H), (-X, Y, H)], 'terrasse')
    for s, (a, b) in enumerate(kanten(ring(X - .02, Y - .02))):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2 - .06, L / 2 + .06, -.45, .06, H, H + .14, 'marmor', 'u')
        quaderz(N, F, -L / 2, L / 2, -.40, .0, H + .14, H + .98, 'backstein', 'ulr')
        quaderz(N, F, -L / 2 - .05, L / 2 + .05, -.46, .07, H + .98, H + 1.12, 'marmor', '')
        for k in range(12) if st == 0 else ():  # Kreuzöffnungen als dunkle Rauten
            u, c = -L / 2 + L * (k + .5) / 12, H + .56
            N.flaeche([(F[0] - F[3] * (u + q) + F[2] * .012, F[1] + F[2] * (u + q) + F[3] * .012, c + d) for q, d in ((-.2, 0), (0, -.2), (.2, 0), (0, .2))], 'dunkel')
        if s != 3 and st < 2:
            for k in (-1, 1):
                quaderz(N, F, k * L / 4 - .14, k * L / 4 + .14, .0, .55, H - .32, H - .06, 'marmor', 'h')
    G = Gestellt(N, 0., 0.)
    xs, z, r = achsen([1.9, 2.2, 1.9]), H + .3, .16
    N.quader(-3.4, -3.4, H, 3.4, 3.4, z, 'marmor', ohne='u')
    zk = z + 3.0
    for k in range(4):
        Q = Gestellt(N, 0., 0., 90. * k)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            malbalken(Q, (a, -3.), (b, -3.), zk - .5, .5, st, i % 2, vor=r * .75, d=r * 1.5, schmal=False)
            saeule(Q, a, -3., z, zk, r, st, fuss=None, stein='marmor', n=(12, 6, 4)[st])
            if st < 2:  # geschwungene Zierbretter unter dem Balken, niedriges Geländer
                feld(Q, (a, -3.), (b, -3.), zk - .78, zk - .5, 'tuergruen', vor=.03)
                feld(Q, (b, -3.), (a, -3.), zk - .78, zk - .5, 'tuergruen', vor=.03)
                riegel(Q, (a, -3.), (b, -3.), z + .1, z + .62, .06, 'tuergruen')
    N.flaeche([(-3., 3., zk - .04), (3., 3., zk - .04), (3., -3., zk - .04), (-3., -3., zk - .04)], 'gruen')
    dougong(N, 3.08, 3.08, zk, .62, .55, st, .55, nasen=True)
    zt = zk + .36
    _dach(N, st, 5.0, 5.0, zt, 2.75, 'zelt', 2.0, auf=.75, tiere=5, kopf=0, tier=.28, first=(.3, .4, .30, .34))
    k = zt + 2.75
    N.dreh([(.42, k - .1), (.36, k + .3), (.16, k + .42), (.30, k + .62), (.34, k + .80), (.14, k + 1.0), (.20, k + 1.16), (0., k + 1.55)] if st == 0 else [(.4, k - .1), (.15, k + .45), (.3, k + .8), (0., k + 1.5)], 'rand', n=(12, 6, 4)[st])
    # Aufgang im Westen
    N.quader(-X - 3.3, -3.9, UNTEN, -X + .05, 2.4, 3.5, 'stein', ohne='u' + 'r')
    N.quader(-X - .75, -1.5, 3.5, -X + .02, .3, 5.95, 'stein', ohne='u')
    feld(N, (-X - .76, .0), (-X - .76, -1.2), 3.5, 5.4, 'rotbraun', vor=.01)
    D = Dach(Gestellt(N, -X - .4, -.6, 90.), st, 1.25, .85, 6.0, .42, 'kirizuma', ein=.05, ue=.4, hohl=.2, auf=0., dick=.06)
    D.hornig = False
    D.decke()
    N.quader(-X - 1.25, -1.85, 5.93, -X + .45, .65, 6.0, 'rand', ohne='o')
    return N


# ---------- Hyeopsaengmun ----------
HS = ort(53.9, -224.4)


def _seitentor(M, st):
    """Kleines Tor in der Ostmauer des äußeren Hofs: ein Joch, Satteldach, zu beiden Seiten Mauer. Schauseite +x und -x, die Strecke läuft hindurch"""
    N = M.netz('seitentor%d' % st)
    G = Gestellt(N, 0., 0., 90.)  # hier liegt die Durchfahrt entlang y
    w, zk = 2.05, 4.15
    N.quader(-2.3, -3.2, UNTEN, 2.3, 3.2, .02, 'terrasse', ohne='u')
    for x in (-w, w):
        for y in (-1.5, 0., 1.5):
            if st < 2 or y == 0:
                saeule(G, x, y, .02, zk, .19, st, fuss=None, stein='marmor', n=(12, 6, 4)[st])
    for y0 in (-1.5, 1.5):
        a, b = ((-w, y0), (w, y0)) if y0 < 0 else ((w, y0), (-w, y0))
        malbalken(G, a, b, zk - .5, .5, st, 0, vor=.14, d=.28, schmal=False)
        feld(G, a, b, zk - .72, zk - .5, 'tuergruen', vor=.03)
        feld(G, b, a, zk - .72, zk - .5, 'tuergruen', vor=.03)
    for s in (-1, 1):
        a, b = ((s * w, -s * 1.5), (s * w, s * 1.5))
        feld(G, a, b, .02, zk, 'rotbraun', vor=.03)
        feld(G, b, a, .02, zk, 'rotbraun', vor=.03)
        malbalken(G, a, b, zk - .5, .5, st, 1, vor=.14, d=.1, schmal=False, unten=False)
        if st < 2:  # aufgeschlagener Flügel
            u = s * (w - .28)
            G.quader(u - .04, .1, .12, u + .04, 1.9, 3.25, 'rotbraun', ohne='')
    D = Dach(G, st, w + 1.0, 2.75, zk + .15, 1.75, 'kirizuma', ein=1.0, ue=1.25, hohl=.35, auf=.25, dick=.10)
    D.hornig = False
    D.decke().traufe(leiste='rot', koepfe='gold', holz='gruen', unter='gruen', spitze='gruen', echt=(), rund=st == 0)
    D.firste(hb=.30, hh=.26, gb=.22, gh=.16, ende=.10, fallend=0.)
    D.giebel(feld='rotbraun', holz='rot', brett=.34, zier=None, unter='rot')
    for s in (-1, 1):  # Giebelwände
        dz = lambda y: D.P(0, s * w, D.B - abs(y), -.19)[2]
        q = [(s * w, y, z) for y, z in ((-1.5, zk - .02), (1.5, zk - .02), (1.5, dz(1.5)), (.7, dz(.7)), (0., dz(0.)), (-.7, dz(.7)), (-1.5, dz(1.5)))]
        G.flaeche(q if s > 0 else q[::-1], 'rotbraun')
    G.flaeche([(-w, 1.5, zk - .04), (w, 1.5, zk - .04), (w, -1.5, zk - .04), (-w, -1.5, zk - .04)], 'gruen')
    for s in (-1, 1):  # Mauer neben dem Tor
        x0, x1 = sorted((s * (w + .2), s * 3.35))
        G.quader(x0, -.42, UNTEN, x1, .42, 2.5, 'stein', ohne='uo')
        p = [(-.80, 2.5), (.80, 2.5), (.80, 2.62), (0., 3.0), (-.80, 2.62)]
        for (ya, za), (yb, zb) in zip(p, p[1:] + p[:1]):
            G.flaeche([(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], 'rand')
        G.flaeche([(x1, y, z) for y, z in p], 'rand')
        G.flaeche([(x0, y, z) for y, z in p][::-1], 'rand')
    return N


# ---------- Farben und Ausgabe ----------
def _farben(M):
    _koreafarben(M)
    alt = dict(schmutz=.35, var=.08, streifen=.22, kante=.006, dichte=.6)
    M.farbton('first', (.68, .67, .64), rau=.95, **{**alt, 'streifen': .30})  # Firste sind weiß gekalkt, oben liegen graue Rundziegel
    M.farbton('rand', (.085, .090, .094), rau=.85, **alt)
    M.farbton('dunkelziegel', (.105, .108, .108), rau=.9, **alt)
    M.foto('stein', 'asien_haustein', 5.6, einfarbig=True, hell=.42, farbe=(1.05, 1., .91), schmutz=.35, var=.06, streifen=.25, moos=0, kante=.008, nk=.7, dichte=.45)
    M.farbton('rosa', (.36, .105, .105), rau=.9, schmutz=.2, var=.06, streifen=.12, kante=0., dichte=.5)
    M.foto('backstein', 'asien_mauer', 2.4, einfarbig=True, hell=.19, farbe=(1.06, 1., .93), schmutz=.35, var=.1, streifen=.2, moos=0, kante=.006, nk=.8, dichte=.7)


def _palast(id_, name, lokal, bau, lib, aus, mitte, grund, kaefig=(.12, .45, 1.1), atlas=(2048, 1024, 512), sicht=2500, qid=None, **kw):
    M = MalA(id_, lib, aus, name=name, gross=3., atlas=atlas)
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=kaefig[st])
    w = welt(*mitte)
    if qid:
        kw['wikidata'] = qid
    M.fertig(*mitte, name_lokal=lokal, sicht=sicht, grund=[w(x, y) for x, y in grund], **kw)


def gwanghwamun(lib, aus):
    _palast('gwanghwamun', 'Gwanghwamun', '광화문', _gwanghwamun, lib, aus, GW, [(-55., -1.4), (-16., -1.4), (-16., -7.4), (16., -7.4), (16., -.9), (55., -.9), (55., 2.1), (16., 7.4), (-16., 7.4), (-55., 1.6)], qid='Q485034', sicht=3500, front=182.26)


def heungnyemun(lib, aus):
    r = [(-10.9, -8.), (10.9, -8.), (10.9, 8.), (-10.9, 8.)]
    w = welt(*GM)
    _palast('heungnyemun', 'Heungnyemun', '흥례문', _heungnyemun, lib, aus, HM, r, front=182.26, enge=[{'a': [0, -9.], 'b': [0, 9.], 'frei': 2.4, 'hoch': 3.9}],
            auch=[{'id': 'geunjeongmun', 'name': 'Geunjeongmun', 'lat': GM[0], 'lon': GM[1], 'nord': NORD, 'grund': [w(x, y) for x, y in r]}])


def gaenge(lib, aus):
    g = [(-62., -44.), (62., -44.), (62., 56.), (-62., 56.)]
    _palast('gyeongbokgung-gaenge', 'Wandelgänge am Heungnyemun', '회랑', _gaenge, lib, aus, GG, g, sicht=1500)


def geunjeongjeon(lib, aus):
    _palast('gyeongbokgung', 'Geunjeongjeon, Gyeongbokgung', '근정전', _geunjeongjeon, lib, aus, GJ, [(-30., -34.5), (30., -34.5), (30., 24.5), (-30., 24.5)], qid='Q482485', sicht=3500, front=182.26)


def eckturm(lib, aus):
    _palast('dongsipjagak', 'Dongsipjagak', '동십자각', _eckturm, lib, aus, DA, [(-8.3, -5.4), (5.3, -5.4), (5.3, 5.4), (-8.3, 5.4)], atlas=(1024, 1024, 512), sicht=1800)


def seitentor(lib, aus):
    _palast('hyeopsaengmun', 'Hyeopsaengmun', '협생문', _seitentor, lib, aus, HS, ring(3.2, 3.4), atlas=(1024, 512, 512), sicht=800, enge=[{'a': [-3.4, 0], 'b': [3.4, 0], 'frei': 1.55, 'hoch': 3.3}])


if __name__ == '__main__':
    arbeite(globals(), argumente())
