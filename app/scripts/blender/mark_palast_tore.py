# Wahrzeichen Peking, Verbotene Stadt, Hof vor der Halle der Höchsten Harmonie: Tor der Höchsten Harmonie (die Strecke läuft über seine Terrasse mitten hindurch), die beiden Seitentore, die zwei Pavillons an den Hofseiten
# und die vier Ecktürme des Hofs. Umrisse aus der Karte (OSM), Höhen aus der Literatur (Tor 23,8 m, Pavillons 25 m) und nach Fotos. Achsen wie in mark_palast.py: y nach Norden, Meter; bei den Pavillons zeigt -y zum Hof
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import UNTEN, MalA, arbeite, feld, kanten, quaderz, rahmen, ring, saeule, treppe, welt  # noqa: E402
from mark_teile_china import achsen, chinadach, dougong, malbalken, marmorgelaender, sumeru, tuerfeld, wachloewe  # noqa: E402
from mark_china_tore import _saal  # noqa: E402
from mark_palast import PALAST, _farben  # noqa: E402


def ort(x, y, dreh=0.):
    """Punkt in den Achsen des Palasts -> (lat, lon, nord), dreh: Schauseite weiter im Uhrzeigersinn"""
    lon, lat = welt(*PALAST)(x, y)
    return lat, lon, (PALAST[2] + dreh) % 360


def _platte(N, st, X, Y, h, treppen, gel=1.0, unten=0.):
    """Marmorterrasse (halbe Maße) mit Sumeru-Profil, Geländer und Freitreppen: treppen = [(Seite 0 vorn / 2 hinten, x, halbe Breite, Länge), ...]. Zwischen zwei nahen Treppen bleibt das Geländer weg"""
    sumeru(N, ring(X, Y), 0., h, st)
    for a, b in kanten(ring(X, Y)):
        feld(N, a, b, UNTEN, .02, 'marmor')
    N.flaeche([(-X - .08 * h, -Y - .08 * h, h), (X + .08 * h, -Y - .08 * h, h), (X + .08 * h, Y + .08 * h, h), (-X - .08 * h, Y + .08 * h, h)], 'pflaster')
    v = Y + .08 * h
    for s, x, w, l in treppen:
        k = -1 if s == 0 else 1
        treppe(N, (x, k * v, 0, k), w, l, unten, h, st, mat='marmor', wange=.36, steig=.17)
        if st < 2 and gel:  # schräges Geländer auf den Wangen
            n = max(2, round(l / 1.9))
            for e in (-1, 1):
                u = x + e * (w + .18)
                for i in range(n):
                    t0, t1 = i / n, (i + 1) / n
                    P = lambda t, z: (u, k * (v + l * t), h - (h - unten) * t + z)
                    for d in (-1, 1):
                        p = [(u + d * .07, *P(t0, .1)[1:]), (u + d * .07, *P(t1, .1)[1:]), (u + d * .07, *P(t1, gel * .85)[1:]), (u + d * .07, *P(t0, gel * .85)[1:])]
                        N.flaeche(p if d * k > 0 else p[::-1], 'marmor')
                    p = [(u + d * .07, *P(t, gel * .85)[1:]) for t, d in ((t0, -1), (t0, 1), (t1, 1), (t1, -1))]
                    N.flaeche(p[::-1] if k < 0 else p, 'marmor')
                    q = P(t1, 0.)
                    N.quader(u - .13, q[1] - .13, q[2] - .1, u + .13, q[1] + .13, q[2] + gel * 1.12, 'marmor', ohne='u')
    if not gel or st == 2:
        return
    g = .28
    for s, (a, b) in enumerate(kanten(ring(X - g + .08 * h, Y - g + .08 * h))):
        luecken = sorted((x - w - .36, x + w + .36) for q, x, w, _ in treppen if q == s)
        if s == 2:
            luecken = sorted((-q, -p) for p, q in luecken)
        F, L = rahmen(a, b)
        p = lambda u: (F[0] - F[3] * u, F[1] + F[2] * u)
        u = -L / 2
        for l0, l1 in luecken + [(L / 2, None)]:
            if l0 - u > .9:
                marmorgelaender(N, p(u), p(l0), h, gel, st, sp=1.7, voll=False)
            u = l1


def _einfach(N, st, fx, Y, gang, z, hs, r, hoch, balken=.95, ue=2.2, dh=.8, aus=.85, offen=(2,), kopf=1.7, tiere=5, dg=3.2, art='irimoya'):
    """Halle mit einfacher Traufe, vorn und hinten offener Gang, Wandlinie in der Tiefe; offen: Joche der Wand mit Durchgang"""
    xs = achsen(fx)
    X, zb, zd = xs[-1], z + hs, z + hs + balken
    for s in (-1, 1):
        for x in xs if st < 2 else ():
            saeule(N, x, s * Y, z, zd, r, st, fuss=None, stein='marmor', n=(14, 6)[st])
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            A, B = ((a, s * Y), (b, s * Y)) if s < 0 else ((b, s * Y), (a, s * Y))
            malbalken(N, A, B, zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
        A, B = ((s * X, -s * Y), (s * X, s * Y))
        feld(N, A, B, z, zb, 'mauer')
        feld(N, B, A, z, zb, 'mauer', vor=.25)
        for i, (a, b) in enumerate(((-Y, 0.), (0., Y))):
            malbalken(N, *(((s * X, a), (s * X, b)) if s > 0 else ((s * X, b), (s * X, a))), zb, balken, st, i % 2, vor=r * .75, d=r * 1.5)
        yi = Y - gang
        for i, (a, b) in enumerate(zip(xs, xs[1:])):  # Wandlinie hinten, von beiden Seiten gemalt
            A, B = ((a, yi + s * .06), (b, yi + s * .06)) if s < 0 else ((b, yi + s * .06), (a, yi + s * .06))
            if i not in offen:
                tuerfeld(N, A, B, z, zd, st, 'mauer' if i in (0, len(xs) - 2) else 'tuer')
            else:
                feld(N, A, B, zb - .5, zd, 'rot')
    for x in xs[1:-1] if st < 2 else ():
        saeule(N, x, Y - gang, z, zd, r * .9, st, fuss=None, kissen=False, n=(10, 5)[st])
        if st == 0:
            saeule(N, x, -Y + gang, z, zd, r * .9, st, fuss=None, kissen=False, n=10)
    N.flaeche([(-X, Y, zd - .08), (X, Y, zd - .08), (X, -Y, zd - .08), (-X, -Y, zd - .08)], 'gruen')
    dougong(N, X + .1, Y + .1, zd, dh, aus, st, .72, False)
    chinadach(N, st, X + ue, Y + ue, zd + dh * .55, hoch, art, ue=ue, dg=dg, ein=.8, hohl=.36, auf=.8, lauf=5., weit=.38, dick=.15, kopf=kopf, tiere=tiere, maru=st == 0, first=dict(hb=.46, hh=.85, gb=.34, gh=.38, tier=.38))
    return zd + dh * .55


# ---------- Tor der Höchsten Harmonie ----------
TX, TY = .6, -214.75
TM = ort(TX, TY)
BODEN = 53.6  # Gelände dort (Höhendaten 53,5 im Süden bis 53,8 im Norden)
STUFEN = 3.44


def _taihemen(M, st):
    N = M.netz('taihemen%d' % st)
    h = STUFEN
    tr = [(0, -.75, 3.05, 10.6), (0, -7.6, 1.7, 10.6), (0, 6.3, 1.7, 10.6), (2, -1.1, 3.0, 11.9), (2, -7.7, 1.7, 11.), (2, 6.5, 1.7, 11.)]
    _platte(N, st, 28., 14.6, h, tr)
    fx = [3.5] + [5.15] * 3 + [7.6] + [5.15] * 3 + [3.5]
    z = h + .32
    N.quader(-24.6, -11.6, h, 24.6, 11.6, z, 'marmor', ohne='u')
    N.flaeche([(-24.5, -11.5, z + .005), (24.5, -11.5, z + .005), (24.5, 11.5, z + .005), (-24.5, 11.5, z + .005)], 'pflaster')
    _saal(N, st, fx, 10.2, 3.5, z, 4.9, .44, balken=1.35, dh=1.0, aus=1.2, ueber=2.7, unten=(3.2, 2.35), art='irimoya', dg=4.2, kopf=2.7, vorn='offen', hinten=['mauer', 'tuer', 'tuer', 'offen', 'offen'], maru=st == 0,
          oben=dict(x=19.4, y=7.0, h=1.35, hoch=6.7, ueber=2.7, balken=.9), first=dict(hb=.55, hh=1.0, gb=.38, gh=.44, tier=.46))
    xs = achsen(fx)
    for s in (-1, 1):  # Schmalseiten von innen
        a, b = ((s * xs[-1], s * 6.7), (s * xs[-1], -s * 6.7))
        feld(N, a, b, z, z + 6.2, 'mauer', vor=.2)
    zt = z + 4.9 + 1.35
    for i in range(len(xs) - 1):  # Rückwand auch vom Tor aus gesehen
        k = min(i, len(xs) - 2 - i)
        if k == 0:
            feld(N, (xs[i], 6.6), (xs[i + 1], 6.6), z, zt, 'mauer')
        elif k in (1, 2):
            tuerfeld(N, (xs[i], 6.6), (xs[i + 1], 6.6), z, zt, st, 'tuer')
        elif st < 2:
            feld(N, (xs[i], 6.6), (xs[i + 1], 6.6), z + 5.1, zt, 'rot')
            feld(N, (xs[i + 1], 6.72), (xs[i], 6.72), z + 5.1, zt, 'rot')
    for x in xs[1:-1] if st == 0 else ():  # Säulen im Inneren
        saeule(N, x, -.2, z, zt, .42, st, fuss=None, kissen=False, n=12)
    if st < 2:  # blaue Namenstafel unter der oberen Traufe, ohne Schrift
        quaderz(N, (0., -7.95, 0., -1.), -.80, .80, -.1, .06, zt + 2.95, zt + 4.85, 'gold', '')
        quaderz(N, (0., -7.95, 0., -1.), -.58, .58, .0, .09, zt + 3.17, zt + 4.63, 'blau', 'h')
    for s in (-1, 1):  # das größte Löwenpaar des Palasts, 4,4 m mit Sockel: rechts das Männchen mit Ball, links das Weibchen mit Jungem
        x, y = s * 15.8, -19.4
        for b, t, z0, z1 in ((1.45, 2.0, UNTEN, .42), (1.22, 1.75, .42, 1.06), (1.40, 1.95, 1.06, 1.42)) if st < 2 else ((1.4, 1.95, UNTEN, 1.42),):
            N.quader(x - b, y - t, z0, x + b, y + t, z1, 'marmor', ohne='u')
        N.quader(x - 1.02, y - 1.42, 1.42, x + 1.02, y + 1.42, 1.74, 'bronze', ohne='u')
        wachloewe(N, x, y + .12, 1.74, 2.66, st, ball=s > 0)
    return N


# ---------- Seitentore Zhaodemen und Zhendumen ----------
def _seitentor(M, st):
    N = M.netz('zhaodemen%d' % st)
    h = 2.4
    _platte(N, st, 13.1, 8.7, h, [(0, 0., 5.3, 5.6), (2, 0., 5.3, 5.6)])
    _einfach(N, st, [3.9, 4.2, 5.4, 4.2, 3.9], 5.9, 2.4, h + .02, 4.3, .33, 5.4, ue=2.1, offen=(2,))
    return N


# ---------- Pavillons an den Hofseiten ----------
def _pavillon(M, st):
    """Zweigeschossig: unten Gang mit umlaufendem Dach, oben Fensterband, Walmdach"""
    N = M.netz('tirenge%d' % st)
    h = 3.8
    _platte(N, st, 31.2, 14.0, h, [(0, 0., 3.2, 11.), (0, -5.6, 1.5, 11.), (0, 5.6, 1.5, 11.)])
    z, fx = h + .3, [3.4] + [5.1] * 3 + [6.4] + [5.1] * 3 + [3.4]
    N.quader(-23.4, -10.4, h, 23.4, 10.4, z, 'marmor', ohne='u')
    hs, balken, dh, u, oben = 4.0, 1.15, .85, (2.9, 1.85), dict(x=18.5, y=6.1, h=4.3, hoch=5.7, ueber=2.45, balken=.9, dach=dict(firstl=12.6))
    _saal(N, st, fx, 9.0, 2.9, z, hs, .38, balken=balken, dh=dh, aus=1.0, ueber=2.45, unten=u, art='walm', kopf=2.4, vorn=['mauer', 'fenster', 'fenster', 'tuer', 'tuer'], hinten='mauer', gangseite=3.4, nasen=False, maru=st == 0, oben=oben, first=dict(hb=.52, hh=.95, gb=.36, gh=.42, tier=.42))
    z1 = z + hs + balken + dh * .55 + u[1]
    zo, zu = z1 + oben['h'] - oben['balken'], z1 + .55
    ex = [x * oben['x'] / achsen(fx[1:-1])[-1] for x in achsen(fx[1:-1])]
    for a, b in zip(ex, ex[1:]):  # Fensterband und Geländer des Obergeschosses
        for A, B in (((a, -oben['y'] - .06), (b, -oben['y'] - .06)),) + ((((b, oben['y'] + .06), (a, oben['y'] + .06)),) if st < 2 else ()):
            tuerfeld(N, A, B, zu, zo, st, 'fenster')
        if st < 2:
            saeule(N, a, -oben['y'] - .1, zu - .3, zo, .26, st, fuss=None, kissen=False, n=(10, 5)[st])
    for s in (-1, 1):
        A, B = ((s * (oben['x'] + .06), -s * oben['y']), (s * (oben['x'] + .06), s * oben['y']))
        feld(N, A, B, zu, zo, 'mauer')
    if st < 2:
        for a, b in kanten(ring(oben['x'] + .75, oben['y'] + .75)):  # rotes Holzgeländer über der unteren Traufe
            F, L = rahmen(a, b)
            for z0, z2 in ((.35, .47), (1.05, 1.18)):
                quaderz(N, F, -L / 2, L / 2, -.05, .05, z1 + z0, z1 + z2, 'lack', '')
            for k in range(round(L / 2.4) + 1):
                u_ = -L / 2 + L * k / round(L / 2.4)
                quaderz(N, F, u_ - .07, u_ + .07, -.07, .07, z1 - .4, z1 + 1.25, 'lack', 'u')
    return N


# ---------- Ecktürme des Hofs ----------
def _eckturm(M, st):
    N = M.netz('chonglou%d' % st)
    X = 7.9
    for a, b in kanten(ring(X, X)):  # hoher roter Unterbau, unten grauer Ziegel
        feld(N, a, b, UNTEN, 1.3, 'grau')
        feld(N, a, b, 1.3, 5.4, 'mauer')
    for a, b in kanten(ring(X + .1, X + .1)):
        F, L = rahmen(a, b)
        quaderz(N, F, -L / 2, L / 2, -.4, .08, 5.4, 5.75, 'marmor', 'u')
    _saal(N, st, [2.2, 3.4, 3.6, 3.4, 2.2], 7.4, 2.2, 5.75, 2.5, .28, balken=.85, dh=.7, aus=.75, ueber=2.0, unten=(2.2, 1.5), art='irimoya', dg=2.7, kopf=1.7, vorn='tuer', hinten='tuer', wandseite='tuer', gangseite=2.2, nasen=False, maru=st == 0,
          oben=dict(x=5.2, y=5.2, h=1.0, hoch=4.6, ueber=1.95, balken=.65, gleich=True), first=dict(hb=.42, hh=.75, gb=.30, gh=.34, tier=.34))
    return N


def _aus(id_, name, lokal, bau, lib, aus, mitte, grund, atlas=(2048, 1024, 512), sicht=2500, auch=(), **kw):
    M = MalA(id_, lib, aus, name=name, gross=3., atlas=atlas)
    _farben(M)
    M.foto('grau', 'asien_mauer', 3., einfarbig=True, hell=.22, farbe=(1.03, 1., .96), rau=.95, schmutz=.4, var=.12, streifen=.3, patina=0, kante=.01, dichte=.4)
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=(.12, .45, 1.1)[st])
    g = lambda m: [welt(*m)(x, y) for x, y in grund]
    if auch:
        kw['auch'] = [{'id': i, 'name': n, 'lat': m[0], 'lon': m[1], 'nord': m[2], 'grund': g(m)} for i, n, m in auch]
    M.fertig(*mitte, name_lokal=lokal, sicht=sicht, grund=g(mitte), **kw)


def taihemen(lib, aus):
    w = welt(*TM)
    h = STUFEN + .32
    linie = [(-.4, -26., BODEN - .12), (-.4, -14.95, BODEN + STUFEN), (-.6, -11.6, BODEN + h), (.2, 11.6, BODEN + h), (.6, 14.95, BODEN + STUFEN), (1.6, 27., BODEN + .22)]
    _aus('gate-of-supreme-harmony', 'Tor der Höchsten Harmonie', '太和门', _taihemen, lib, aus, TM, [(-29., -26.5), (29., -26.5), (29., 27.5), (-29., 27.5)], sicht=3000, hoehe=BODEN, front=(TM[2] + 180) % 360,
         enge=[{'a': [-.4, -12.], 'b': [.4, 12.], 'frei': 2.6, 'hoch': h + 4.4}], bahn=dict(linie=[[*w(x, y), round(z, 2)] for x, y, z in linie], breite=4.6, anlauf=2))


def seitentore(lib, aus):
    a, b = ort(64.1, -214.2), ort(-62.5, -214.1)
    _aus('zhaodemen', 'Zhaodemen', '昭德门', _seitentor, lib, aus, a, ring(13.6, 14.8), auch=[('zhendumen', 'Zhendumen', b)])


def pavillons(lib, aus):
    a, b = ort(108., -108.5, 90.), ort(-108.6, -110.6, 270.)
    _aus('tirenge', 'Pavillon der Verkörperten Güte', '体仁阁', _pavillon, lib, aus, a, [(-31.8, -25.6), (31.8, -25.6), (31.8, 14.5), (-31.8, 14.5)], sicht=3000, auch=[('hongyige', 'Pavillon der Verbreiteten Rechtschaffenheit', b)])


def ecktuerme(lib, aus):
    p = [ort(109.8, -213.2), ort(-105.1, -215.5), ort(106.8, 123.), ort(-110.1, 121.3)]
    _aus('chonglou-so', 'Eckturm Chonglou', '崇楼', _eckturm, lib, aus, p[0], ring(9.4, 9.4), auch=[('chonglou-sw', 'Eckturm Chonglou', p[1]), ('chonglou-no', 'Eckturm Chonglou', p[2]), ('chonglou-nw', 'Eckturm Chonglou', p[3])])


if __name__ == '__main__':
    arbeite(globals(), argumente())
