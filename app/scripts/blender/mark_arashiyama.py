# Wahrzeichen Arashiyama (Kyōto): Togetsukyō über den Katsura-Fluss und der Tenryū-ji: Küche (Kuri) mit dem weißen Fachwerkgiebel, Haupttor und Mitteltor.
# Umrisse aus der Karte (OpenStreetMap, ODbL), Formen nach Fotos (Wikimedia Commons, S/ostasien/ref). Bauteile aus mark_teile_asien.py. Achsen: Schauseite nach -y, z oben, Meter
# Aufruf: blender -b --factory-startup -P mark_arashiyama.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_asien_burgen import burgdach  # noqa: E402
from mark_asien_tuerme import rohr  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, boden, farben, feld, giebelwand, kanten, quaderz, rahmen, ring, saeule, welt  # noqa: E402

VERGE = dict(holz='holz', unter='holz', zier=None)

# ---------- Togetsukyō ----------
TOGETSU = (35.01287, 135.67776, 5.8)
FUSS = 27.  # z = 0 liegt so hoch über dem Meer: das Flussbett
DECK = [(-79., 31.7), (-60., 31.9), (-30., 32.1), (0., 32.2), (30., 32.2), (55., 32.2), (79., 32.4)]  # Fahrbahn über dem Meer, wie die Strecke sie trägt


def deckhoch(y):
    for (a, p), (b, q) in zip(DECK, DECK[1:]):
        if y <= b:
            return p + (q - p) * (y - a) / (b - a) - FUSS
    return DECK[-1][1] - FUSS


def _togetsu(M, st):
    """152 m lang, 11 m breit: Stahlbeton hinter Holz. Reihen schlanker Rundpfeiler mit Querbalken, Holzblende an der Kante, Geländer aus grau verwittertem Holz; Fahrbahn mit zwei Spuren, Gehwege aus hellem Stein"""
    N = M.netz('togetsu%d' % st)
    f = N.flaeche
    L, W = 76.5, 6.0
    n = (26, 13, 7)[st]
    ys = [-L + 2 * L * k / n for k in range(n + 1)]
    Z = deckhoch

    def band(x0, z0, x1, z1, mat, t=None):  # Streifen längs, von (x0, z0) bis (x1, z1) quer; Außenseite links der Laufrichtung x0 -> x1
        b = M.mats[mat]['breite'] if 'breite' in M.mats[mat] else 1.
        w = math.hypot(x1 - x0, z1 - z0)
        for a, c in zip(ys, ys[1:]):
            f([(x0, a, Z(a) + z0), (x1, a, Z(a) + z1), (x1, c, Z(c) + z1), (x0, c, Z(c) + z0)], mat, uv=[(0, a / b), (w / b, a / b), (w / b, c / b), (0, c / b)])
    band(-3.15, 0., 3.15, 0., 'asphalt')
    for s in (-1, 1):
        a, b = sorted((s * 3.35, s * W))
        band(a, .16, b, .16, 'gehweg')
        a, b = sorted((s * 3.15, s * 3.35))
        band(a, .17, b, .17, 'bord')
        if s > 0:
            band(3.15, 0., 3.15, .17, 'bord')
        else:
            band(-3.15, .17, -3.15, 0., 'bord')
        # Randstreifen und Mittellinie
        a, b = sorted((s * 2.8, s * 2.95))
        band(a, .012, b, .012, 'linie') if st < 2 else None
        # Holzblende vor dem Träger, Unterkante gestuft
        for x, z0, z1, mat in ((W + .06, -.42, .30, 'holz'), (W - .10, -1.15, -.42, 'traeger')):
            band(x, z1, x, z0, mat) if s > 0 else band(-x, z0, -x, z1, mat)
        a, b = sorted((s * W, s * (W + .06)))
        band(a, .30, b, .30, 'holz')
        a, b = sorted((s * (W - .1), s * (W + .06)))
        band(b, -.42, a, -.42, 'holz')
    if st < 2:
        for k in range(int(2 * L / 5.)):  # unterbrochene Mittellinie
            a, c = -L + 5. * k, -L + 5. * k + 2.6
            f([(-.07, a, Z(a) + .012), (.07, a, Z(a) + .012), (.07, c, Z(c) + .012), (-.07, c, Z(c) + .012)], 'linie')
    band(W - .1, -1.15, -W + .1, -1.15, 'unter')
    # Pfeilerreihen alle 9,5 m: sechs Rundpfeiler, Querbalken, vor dem Oberlauf ein schräger Eisbrecherpfahl aus Holz
    joche = [-L + 153. * (k + .5) / 16 for k in range(16)]
    e = (9, 6, 4)[st]
    for y in joche:
        z = Z(y) - 1.15
        N.quader(-W + .15, y - .55, z - .75, W - .15, y + .55, z, 'beton')
        for x in (-5.2, -3.1, -1.05, 1.05, 3.1, 5.2) if st < 2 else (-4.6, 0., 4.6):
            N.dreh([(.42 if st < 2 else .6, -2.5), (.42 if st < 2 else .6, z - .75)], 'beton', n=e, mitte=(x, y), zu=False)
        if st < 2:
            N.quader(-5.4, y - .22, z - 2.6, 5.4, y + .22, z - 2.2, 'beton')
            for v in (-1, 1) if st == 0 else ():  # Holzbohlen als Kopfstücke
                N.quader(min(v * W, v * (W - .5)) - (0. if v < 0 else -.0), y - .30, z - .55, max(v * W, v * (W - .5)), y + .30, z - .1, 'holz')
            rohr(N, (-7.6, y, -2.5), (-6.5, y, 2.6), .24, .20, 'holz', e, kappen=True)
    # Geländer: Pfosten alle 2,2 m mit dunkler Kappe, Handlauf und zwei Riegel
    m = round(2 * L / 2.19)
    for s in (-1, 1):
        x = s * (W - .22)
        for z0, z1, d in ((1.10, 1.26, .10), (.74, .86, .05), (.40, .52, .05)) if st < 2 else ((.40, 1.26, .05),):
            band(x + d, z1, x + d, z0, 'holz' if st < 2 else 'gelaender')
            band(x - d, z0, x - d, z1, 'holz' if st < 2 else 'gelaender')
            if st < 2:
                band(x - d, z1, x + d, z1, 'holz')
                band(x + d, z0, x - d, z0, 'holz') if st == 0 else None
        for k in range(m + 1) if st < 2 else ():
            if st == 1 and k % 2:
                continue
            y = -L + .1 + (2 * L - .2) * k / m
            z = Z(y)
            N.quader(x - .11, y - .11, z + .1, x + .11, y + .11, z + 1.32, 'holz', ohne='u')
            if st == 0:
                N.quader(x - .13, y - .13, z + 1.32, x + .13, y + .13, z + 1.40, 'kappe', ohne='u')
        for y in (-L - .1, L + .1):  # Endpfosten aus Stein
            z = Z(y)
            N.quader(s * (W - .2) - .32, y - .32, -2., s * (W - .2) + .32, y + .32, z + 1.45, 'stein', ohne='u')
            N.dreh([(.40, z + 1.45), (.30, z + 1.62), (0., z + 1.78)], 'stein', n=4, mitte=(s * (W - .2), y), zu=False)
    # Widerlager
    for s in (-1, 1):
        y0, y1 = sorted((s * (L - 1.2), s * (L + 1.0)))
        N.quader(-W, y0, -2.5, W, y1, Z(s * L) - .30, 'stein', ohne='u')
        a = s * (L + 1.)
        q = [(-3.15, s * L, Z(s * L)), (3.15, s * L, Z(s * L)), (3.15, a, Z(a)), (-3.15, a, Z(a))]
        f(q if s > 0 else q[::-1], 'asphalt')
        for v in (-1, 1):
            x0, x1 = sorted((v * 3.15, v * W))
            q = [(x0, s * L, Z(s * L) + .16), (x1, s * L, Z(s * L) + .16), (x1, a, Z(a) + .16), (x0, a, Z(a) + .16)]
            f(q if s > 0 else q[::-1], 'gehweg')
    return N


def togetsu(lib, aus):
    M = MalA('togetsukyo', lib, aus, name='Togetsukyō', gross=1.5, atlas=(2048, 1024, 512))
    alt = dict(einfarbig=True, patina=0., kante=0)
    M.foto('holz', 'weathered_planks', 1.6, hell=.115, farbe=(1.10, 1., .86), schmutz=.3, var=.16, streifen=.25, dichte=.8, **alt)
    M.foto('gelaender', 'weathered_planks', 1.6, hell=.115, farbe=(1.10, 1., .86), schmutz=.2, var=.10, streifen=.1, dichte=.4, gitter=(3, 2.2, .12, .22), **alt)
    M.foto('asphalt', 'clean_asphalt', 2.1, hell=.10, farbe=(1., 1., 1.02), schmutz=.25, var=.10, streifen=0., dichte=.7, **alt)
    M.foto('gehweg', 'PavingStones046', 2.4, hell=.36, farbe=(1.03, 1., .94), schmutz=.3, var=.08, streifen=0., dichte=.7, **alt)
    M.foto('beton', 'eu_glatt', 4.8, hell=.25, farbe=(1.05, 1., .90), schmutz=.45, var=.12, streifen=.35, dichte=.6, **alt)
    M.foto('stein', 'Granite002B', 1.6, hell=.34, farbe=(1.04, 1., .93), schmutz=.4, var=.12, streifen=.3, dichte=.8, **alt)
    M.farbton('bord', (.40, .39, .37), rau=.85, schmutz=.25, var=.06, streifen=0, kante=0, dichte=.4)
    M.farbton('linie', (.62, .62, .60), rau=.8, schmutz=.35, var=.10, streifen=0, kante=0, dichte=.4)
    M.farbton('traeger', (.075, .062, .050), rau=.8, schmutz=.3, var=.10, streifen=.2, kante=0, dichte=.4)
    M.farbton('unter', (.13, .12, .11), rau=.9, schmutz=.2, var=.08, streifen=0, kante=0, dichte=.2)
    M.farbton('kappe', (.035, .035, .036), rau=.5, schmutz=.2, var=.10, streifen=0, kante=0, dichte=.6)
    for st in (0, 1, 2):
        M.stufe(st, _togetsu(M, st), kaefig=(.05, .3, 1.)[st])
    w = welt(*TOGETSU)
    wasser = 29.0  # Wasser der Welt an der Brücke
    M.fertig(*TOGETSU, wikidata='Q2438447', name_lokal='渡月橋', sicht=2500, bahn=dict(linie=[[*w(0., y), z] for y, z in DECK], breite=6, anlauf=40), hoehe=FUSS, deck=dict(r=82, h=round(deckhoch(0.) + FUSS - wasser, 2), profil=[[y, round(z - wasser, 2)] for y, z in DECK]),
             eigen=[[w(x, y) for x, y in ((-6., -77.4), (6., -77.4), (6., 77.4), (-6., 77.4))]], grund=[w(x, y) for x, y in ((-7., -78.), (7., -78.), (7., 78.), (-7., 78.))])


# ---------- Tenryū-ji ----------
def _farben(M):
    farben(M, rot=(.095, .058, .036), weiss=(.74, .72, .66), ziegel=(1., 1., 1.04), zhell=.17, reihe=.30, lackbild='weathered_planks')
    M.foto('holz', 'weathered_planks', 1.8, einfarbig=True, hell=.075, farbe=(1.35, 1., .72), schmutz=.3, var=.14, streifen=.2, patina=0, kante=0, dichte=.7)
    M.farbton('tuer', (.022, .017, .014), rau=.7, schmutz=.15, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('papier', (.55, .52, .44), rau=.9, schmutz=.15, var=.06, streifen=0, kante=0, dichte=.4)


KURI = (35.016034, 135.673790, 272.)  # Umrisse w319185029 (Kuri) und w427255580 (Shoin dahinter)


def _latten(N, st, F, u0, u1, z0, z1, t=.17):
    """Fenster aus senkrechten Holzlatten vor dunklem Grund"""
    quaderz(N, F, u0, u1, 0., .05, z0, z1, 'tuer', 'houlr')
    if st == 2:
        return
    quaderz(N, F, u0 - .08, u1 + .08, .0, .14, z0 - .10, z0, 'holz', 'h')
    quaderz(N, F, u0 - .08, u1 + .08, .0, .14, z1, z1 + .10, 'holz', 'h')
    k = max(2, round((u1 - u0) / (t if st == 0 else t * 2)))
    for i in range(k):
        u = u0 + (u1 - u0) * (i + .5) / k
        quaderz(N, F, u - .035 * (1 + st), u + .035 * (1 + st), .05, .10, z0, z1, 'holz', 'hou')


def _kuri(M, st):
    """Küche des Klosters: breiter Giebel aus weißem Putz mit Fachwerk, geschwungenes Dach, Rauchhaube auf dem First; links der niedrige Eingangsbau mit eigenem Giebel"""
    N = M.netz('kuri%d' % st)
    X, T, zt, hoch, ue = 9.6, 7.1, 4.5, 10.2, 1.5  # halbe Breite, halbe Tiefe, Traufe, Anstieg
    for a, b in kanten(ring(X, T)):
        feld(N, a, b, UNTEN, zt + .3, 'weiss')
    N.quader(-X - .5, -T - .7, UNTEN, X + .5, T + .5, .12, 'stein', ohne='u')
    G = Gestellt(N, 0., 0., 90.)
    D = burgdach(G, st, T + 1.6, X + ue, zt, hoch, 'kirizuma', ue, auf=.35, hb=.46, rund=st == 0, ein=1.6, sp=.40, hohl=.30)
    giebelwand(D, -X, X, zt - .3, 'weiss')
    D.giebel(brett=.62, ort=(.36, 4), **VERGE)
    # Fachwerk der Schauseite
    F = (0., -T, 0., -1.)
    oben = lambda u: D.P(0, D.A - 1.6, D.B - abs(u), -.40)[2]
    halb = lambda z: next((k / 40 for k in range(int(X * 40), 0, -1) if oben(k / 40) >= z), .1)
    posten = [-X + .16 + (2 * X - .32) * k / 10 for k in range(11)]
    for k, u in enumerate(posten):
        z1 = min(oben(u) - .1, 11.9 if k % 2 == 0 else 8.3)
        quaderz(N, F, u - .13, u + .13, 0., .11, .1, z1, 'holz', 'hu')
    for z, d in ((.35, .22), (2.55, .20), (4.05, .26), (5.25, .16), (6.45, .22), (7.45, .16), (8.45, .26), (9.7, .16), (10.8, .20)):
        w = min(X, halb(z + d))
        quaderz(N, F, -w, w, 0., .14, z, z + d, 'holz', 'h')
    for u in (-3.4, 0., 3.4) if st == 0 else ():  # geschnitzte Froschbeine und Balkenköpfe im oberen Giebel
        quaderz(N, F, u - .5, u + .5, .12, .34, 8.75, 9.25, 'holz', 'h')
    N.flaeche([(-1.9, -T - .20, 10.95), (1.9, -T - .20, 10.95), (1.0, -T - .20, 11.7), (0., -T - .20, 12.3), (-1.0, -T - .20, 11.7)], 'holz')
    _latten(N, st, F, -1.65, 1.65, 4.55, 5.2)
    _latten(N, st, F, -5.0, -3.55, 2.8, 3.95)
    _latten(N, st, F, 3.55, 6.7, 2.8, 3.95)
    _latten(N, st, F, -1.6, -.2, 6.75, 7.4)
    _latten(N, st, F, .2, 1.6, 6.75, 7.4)
    quaderz(N, F, -1.55, 1.75, 0., .06, .12, 2.5, 'tuer', 'hu')  # Eingang mit halb offener Schiebetür
    quaderz(N, F, -3.2, -1.5, 0., .10, .3, 2.45, 'papier', 'hu')
    # Rauchhaube auf dem First
    zf = zt + hoch
    H = Gestellt(N, 0., -T + 5.2, 90.)
    for a, b in kanten(ring(1.7, 1.15)):
        feld(H, a, b, zf - .8, zf + 1.35, 'tuer')
        if st == 0:
            FF, L = rahmen(a, b)
            for k in range(round(L / .3)):
                u = -L / 2 + (k + .5) * L / round(L / .3)
                quaderz(H, FF, u - .05, u + .05, 0., .06, zf - .2, zf + 1.3, 'holz', 'hou')
    d = burgdach(H, max(st, 1), 2.6, 1.85, zf + 1.25, 1.35, 'kirizuma', .7, auf=.14, hb=.28, rund=False, ein=.5, sp=.3)
    giebelwand(d, -1.1, 1.1, zf + 1.1, 'holz')
    d.giebel(brett=.28, ort=(.36, 3), **VERGE)
    # Eingangsbau links, zum Hōjō hin
    x0, x1, y0, y1 = -19.1, -9.6, -T + 1.2, T
    for a, b in kanten([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
        feld(N, a, b, UNTEN, 3.6, 'weiss')
    mx, my, A, B = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 2, (x1 - x0) / 2
    E = Gestellt(N, mx, my, 90.)
    d = burgdach(E, st, A + 1.5, B + 1.2, 3.35, 4.6, 'irimoya', 1.2, dg=1.5, auf=.45, hb=.38, brett=.42, rund=st == 0, sp=.36)
    # Shoin dahinter: langer niedriger Bau mit eigenem Walmgiebeldach
    for a, b in kanten([(-19.2, T), (-2.8, T), (-2.8, 33.), (-19.2, 33.)]):
        feld(N, a, b, UNTEN, 3.6, 'weiss')
    burgdach(Gestellt(N, -11., 20.05, 90.), max(st, 1), 14.4, 9.6, 3.35, 5.2, 'irimoya', 1.3, dg=2., auf=.4, hb=.36, brett=.36, rund=False, sp=.4)
    F = (mx, y0, 0., -1.)
    if st < 2:
        for k in range(6):
            u = -B + .14 + (2 * B - .28) * k / 5
            quaderz(N, F, u - .12, u + .12, 0., .10, .0, 3.4, 'holz', 'hu')
        for z in (.25, 2.5):
            quaderz(N, F, -B, B, 0., .12, z, z + .2, 'holz', 'h')
        quaderz(N, F, -B - .1, B + .1, 0., 1.1, UNTEN, .3, 'stein', 'hu')
    for u0, u1, m in ((-2.2, -.85, 'papier'), (-.75, .75, 'papier'), (.85, 2.2, 'papier')):
        quaderz(N, F, u0, u1, 0., .05, .5, 2.45, m, 'houlr')
    _latten(N, st, F, -3.6, -2.5, .6, 2.4)
    return N


def kuri(lib, aus):
    M = MalA('tenryu-ji-kuri', lib, aus, name='Tenryū-ji, Kuri', gross=1.2, atlas=(2048, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _kuri(M, st), kaefig=(.08, .3, 1.)[st])
    w = welt(*KURI)
    U = ((-19.8, -8.), (10.2, -8.), (10.2, 8.), (-2.2, 8.), (-2.2, 33.6), (-19.8, 33.6))
    M.fertig(*KURI, wikidata='Q867396', name_lokal='天龍寺 庫裏', sicht=2500, **boden(w, ((-20.4, -9.), (10.8, -9.), (10.8, 9.), (-1.6, 9.), (-1.6, 34.2), (-20.4, 34.2)), 45.3, 2., 10.), grund=[w(x, y) for x, y in U])


TORE = ((35.01595, 135.67698, 258.), (35.01590, 135.67651, 263.))  # Haupttor (Sōmon), Mitteltor (Chūmon)


def _tor(M, st):
    """Dachtor auf vier Pfosten (Yakuimon): zwei schwere Hauptpfosten, Stützpfosten dahinter, Ziegeldach mit Giebeln, weiße Mauerstücke zu beiden Seiten"""
    N = M.netz('somon%d' % st)
    b, h = 2.15, 3.3
    for s in (-1, 1):
        N.quader(s * b - .34, -.34, UNTEN, s * b + .34, .34, .22, 'stein', ohne='u')
        N.quader(s * b - .21, -.19, .2, s * b + .21, .19, h, 'holz', ohne='u')
        N.quader(s * b - .28, 1.42, UNTEN, s * b + .28, 1.98, .22, 'stein', ohne='u')
        N.quader(s * b - .14, 1.56, .2, s * b + .14, 1.84, h - .1, 'holz', ohne='u')
        if st < 2:
            for z in (.9, 2.3, h - .35):
                N.quader(s * b - .07, .15, z, s * b + .07, 1.6, z + .2, 'holz')
            N.quader(s * b - s * .10 - .05, .2, .25, s * b - s * .10 + .05, 1.5, 2.75, 'holz', ohne='u')  # offener Torflügel
        # Seitenmauer mit kleinem Dach
        x0, x1 = sorted((s * (b + .2), s * 3.75))
        N.quader(x0, -.14, UNTEN, x1, .14, 1.95, 'weiss', ohne='u')
        G = Gestellt(N, (x0 + x1) / 2, 0.)
        d = burgdach(G, max(st, 1), (x1 - x0) / 2 + .1, .55, 1.95, .38, 'kirizuma', .4, auf=.03, hb=.16, rund=False, ein=.12, sp=.3)
        giebelwand(d, -.4, .4, 1.8, 'weiss')
        d.giebel(brett=.14, ort=(.2, 2), **VERGE)
    N.quader(-b - .75, -.20, h - .55, b + .75, .20, h - .12, 'holz')
    N.quader(-b - .6, 1.58, h - .5, b + .6, 1.82, h - .12, 'holz')
    if st < 2:
        N.quader(-b, -.09, 2.42, b, .09, 2.62, 'holz')
        for u in (-b, -b / 2, 0., b / 2, b):
            N.quader(u - .10, -1.0, h - .14, u + .10, 2.6, h + .08, 'holz')
    if st == 2:
        N.quader(-b - 1., -1.4, h - .1, b + 1., 3., h + .2, 'holz')
    G = Gestellt(N, 0., .8)
    d = burgdach(G, st, b + 1.35, 2.35, h + .22, 1.75, 'kirizuma', 1.0, auf=.18, hb=.34, rund=st == 0, ein=.85, sp=.30)
    giebelwand(d, -1.35, 1.35, h + .05, 'weiss', balken=((.35, .9),))
    d.giebel(brett=.34, ort=(.34, 4), **VERGE)
    return N


def tore(lib, aus):
    M = MalA('tenryu-ji-somon', lib, aus, name='Tenryū-ji, Haupttor', gross=.8, atlas=(1024, 1024, 512))
    _farben(M)
    for st in (0, 1, 2):
        M.stufe(st, _tor(M, st), kaefig=(.05, .2, .6)[st])
    g = lambda o: [welt(*o)(x, y) for x, y in ((-3.9, -1.6), (3.9, -1.6), (3.9, 3.2), (-3.9, 3.2))]
    M.fertig(*TORE[0], name_lokal='天龍寺 総門', sicht=900, enge=[{'a': [0, -3.], 'b': [0, 4.], 'frei': 1.3, 'hoch': 2.4}], grund=g(TORE[0]),
             auch=[{'id': 'tenryu-ji-chumon', 'name': 'Tenryū-ji, Mitteltor', 'lat': TORE[1][0], 'lon': TORE[1][1], 'nord': TORE[1][2], 'grund': g(TORE[1])}])


ALLE = {'togetsu': togetsu, 'kuri': kuri, 'tore': tore}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
