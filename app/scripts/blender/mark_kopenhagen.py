# Kopenhagen (Strecke kopenhagen): Häuserzeile am Nyhavn in drei Stücken, Museumsschiffe davor, Schloss Amalienborg mit Reiterstandbild, Marmorkirche, Gefion-Brunnen, St Alban's, Kastellmühle.
# Die Kleine Meerjungfrau fehlt mit Absicht. Hausbreiten und Umrisse aus OpenStreetMap, Höhen an Fotos abgegriffen (nur angesehen). z = 0 Boden, Achsen in der ersten Zeile jeder Funktion.
# Aufruf: blender -b --factory-startup -P mark_kopenhagen.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import Figuren, balustrade, docken, eckig, front, gebaelk, giebelfeld, halbkugel, kuppel, saeule, welt  # noqa: E402
from mark_hafen import linie, rumpf, stab  # noqa: E402
from mark_teile_nord import abschluss, brustwehr, eck8, fiale, flaechig, gauben, huelle, kreisring, rechteck, satt, schornstein, seiten, spitze, spitzfenster, strebe  # noqa: E402
from typ_kirchen import UNTEN, rund, tuer  # noqa: E402

# Putzfarben: Helligkeit und Farbstich
PUTZ = dict(gelb=(.45, (1.58, 1., .34)), ocker=(.32, (1.66, 1., .36)), rot=(.15, (2.6, .72, .50)), orange=(.29, (1.85, .86, .30)), blau=(.20, (.80, 1.02, 1.26)), weiss_=(.68, (1.03, 1., .93)), creme=(.58, (1.14, 1., .70)),
            grau=(.40, (1., 1.01, .96)), blaugrau=(.40, (.84, 1.02, 1.10)), gruen_=(.27, (.84, 1.08, .80)), rosa=(.40, (1.35, .92, .76)))


def stoffe(M, putze=(), stein=(.42, (1.05, 1., .90))):
    M.foto('stein', 'sandstone_blocks_05', 2.8, einfarbig=True, hell=stein[0], farbe=stein[1], schmutz=.4, var=.08, streifen=.4, dreck=(.12, .11, .095))
    for p in putze:
        M.foto(p, 'plastered_wall', 2.6, einfarbig=True, streu=True, hell=PUTZ[p][0], farbe=PUTZ[p][1], schmutz=.3, var=.06, streifen=.35, dreck=(.14, .115, .085))
    M.foto('dach', 'clay_roof_tiles_03', 2.6, einfarbig=True, hell=.135, farbe=(2.0, .92, .52), schmutz=.35, var=.17, streifen=.3, patina=.15, dreck=(.05, .035, .028))
    M.foto('schiefer', 'roof_slates_02', 2.4, einfarbig=True, hell=.065, farbe=(.98, 1., 1.05), schmutz=.3, var=.15, patina=.15, streifen=.25)
    M.farbton('glas', (.022, .030, .038), rau=.08, glanz=1.)
    M.farbton('unter', (.14, .12, .10), rau=.85)
    M.farbton('dunkel', (.014, .013, .012), rau=.95)
    M.farbton('blei', (.20, .205, .21), rau=.6, var=.15, streifen=.4)
    M.farbton('weiss', (.70, .69, .65), rau=.5)
    M.farbton('holz', (.055, .085, .062), rau=.5)
    M.farbton('laden', (.035, .055, .04), rau=.6)
    M.farbton('gold', (.80, .56, .15), rau=.3)
    M.farbton('uhr', (.02, .024, .04), rau=.4)
    M.farbton('kupfer', (.19, .335, .27), rau=.6, schmutz=.45, var=.14, streifen=.65, dreck=(.10, .16, .125))
    M.farbton('bronze', (.10, .17, .135), rau=.5, schmutz=.5, var=.2, streifen=.6)
    docken(M, hell=stein[0], farbe=stein[1])


def glatt(B, a, b, z1, mat, n, reihen, rahmen='weiss', z0=None):
    """Glatte Wand mit aufgesetzten Fenstern (vier Dreiecke je Fenster) für Seiten, die die Strecke nur von weitem sieht. reihen: [(z, Breite, Höhe), ...]"""
    B.wand(a, b, z1, mat, z0=z0, sockel=z0 is None)
    if B.st == 2:
        return
    P, w = B.lage(a, b), math.dist(a, b) / n
    for i in range(n):
        u = (i + .5) * w
        for z, bb, h in reihen:
            for e, v, m in ((.16, .03, rahmen), (0, .05, 'glas'))[B.st:]:
                B.N.flaeche([P(u - bb / 2 - e, z - e, v), P(u + bb / 2 + e, z - e, v), P(u + bb / 2 + e, z + h + e, v), P(u - bb / 2 - e, z + h + e, v)], m)


# ---------- Nyhavn ----------
NY = (55.6803, 12.5902, 26.)                                                        # Achsen der ganzen Zeile: x 116° (zum Hafen), Häuser schauen nach -y auf den Kanal
BODEN = [(-180., 8.9), (-100., 8.8), (-80., 8.5), (-60., 8.3), (-40., 8.), (-20., 7.7), (0., 7.3), (20., 6.8), (40., 6.4), (60., 5.9), (80., 5.5), (100., 5.), (120., 4.6)]
# Nummer: x von, x bis, Geschosse, Art, Putz, Dach
HAEUSER = {1: (-161.9, -153.4, 5, 'gauben', 'creme', 'schiefer'), 2: (-153.4, -145.6, 4, 'gauben', 'weiss_', 'dach'), 3: (-145.6, -133.9, 4, 'gauben', 'gelb', 'dach'), 5: (-133.9, -122.1, 4, 'kvist', 'rosa', 'dach'),
           7: (-122.1, -113.3, 4, 'gauben', 'grau', 'dach'), 9: (-113.3, -103.6, 2, 'kvist', 'rosa', 'dach'), 11: (-103.6, -92.1, 4, 'gauben', 'ocker', 'dach'), 13: (-92.1, -85.3, 3, 'giebel', 'blau', 'dach'),
           15: (-85.3, -78.2, 4, 'gauben', 'gelb', 'dach'), 17: (-78.2, -67.2, 4, 'kvist', 'gelb', 'dach'),
           19: (-57.7, -49.6, 4, 'gauben', 'rosa', 'dach'), 21: (-49.6, -39.9, 4, 'kvist', 'orange', 'dach'), 23: (-39.9, -31.5, 3, 'giebel', 'rosa', 'dach'), 25: (-31.5, -24., 4, 'gauben', 'blau', 'dach'),
           27: (-24., -10.9, 4, 'kvist', 'rot', 'dach'), 29: (-10.9, -4.5, 3, 'giebel', 'gelb', 'dach'), 31: (-4.5, 3.9, 4, 'gauben', 'grau', 'dach'), 33: (3.9, 13.5, 4, 'kvist', 'weiss_', 'dach'),
           35: (13.5, 22., 4, 'gauben', 'orange', 'dach'), 37: (22., 31., 4, 'kvist', 'rot', 'dach'), 39: (31., 39.9, 3, 'gauben', 'rot', 'dach'), 41: (39.9, 49.3, 4, 'giebel', 'gelb', 'dach'),
           43: (49.3, 60.4, 4, 'kvist', 'rosa', 'dach'), 45: (60.4, 69.2, 4, 'gauben', 'blaugrau', 'dach'), 47: (69.2, 88.4, 5, 'gauben', 'ziegel', 'schiefer')}
HOCH = (3.5, 3.15, 3.0, 2.75, 2.5)


def haus(B, x0, x1, xm, dz, stock, art, putz, dach, r, markise):
    N, st = B.N, B.st
    yf = lambda x: -2.5 + 4.5 * (x + 161.9) / 250.
    a, b = (x0 - xm, yf(x0)), (x1 - xm, yf(x1))
    D, L = 10.4, math.dist(a, b)
    n = max(3, round(L / 2.3))
    w, u0 = L / n, dz + HOCH[0]
    H = dz + sum(HOCH[:stock])
    F = H + D / 2 * .98
    t = n // 2 if art != 'gauben' else int(r.integers(0, n))                        # Achse der Haustür
    fe = lambda u, z, h, bb=1.12: eckig(u, z, min(bb, w * .56), h, gewaende='weiss', rahmen=.13, sprosse='weiss', tief=.22)
    ls = []
    for i in range(n):
        u = (i + .5) * w
        ls.append(tuer(u, 1.25, 2.45, 'recht', z=dz + .15, rahmen=.18, gewaende='weiss', tief=.4) if i == t else fe(u, dz + 1., 1.8, 1.4))
        z = u0
        for k in range(1, stock):
            ls.append(fe(u, z + .8, (1.75, 1.65, 1.35, 1.2)[k - 1]))
            z += HOCH[k]
    B.wand(a, b, H, putz, ls, z0=dz - 2.4, sockel=False, lai='weiss', giebel=F - H if art == 'giebel' else 0)
    c, d = (b[0], b[1] + D), (a[0], a[1] + D)
    g = 0 if art == 'giebel' else F - H
    B.wand(b, c, H, putz, z0=dz - 2.4, sockel=False, giebel=g), B.wand(d, a, H, putz, z0=dz - 2.4, sockel=False, giebel=g)
    B.wand(c, d, H, putz, z0=dz - 2.4, sockel=False, giebel=F - H if art == 'giebel' else 0)
    P = B.lage(a, b)
    if st < 2:                                                                      # Sockel, Gurt, Traufgesims
        ut = (t + .5) * w
        for p, q in ((0, ut - .85), (ut + .85, L)):
            if q - p > .2:
                B.kasten(a, b, p, q, dz - 2.4, dz + .62, 0, .09, 'stein', ohne='u')
        B.gesims([a, b], u0 + .1, 'weiss' if putz not in ('weiss_', 'creme') else 'stein', v=.1, h=.22, zu=False)
        if art != 'giebel':
            B.gesims([a, b], H, 'weiss', v=.32, h=.42, zu=False)
        B.kasten(a, b, ut - .95, ut + .95, dz - .6, dz + .14, 0, .75, 'stein', ohne='u')
    p, q = (a[0], a[1] + D / 2), (b[0], b[1] + D / 2)
    if art == 'giebel':
        m, m2 = P(L / 2, 0)[:2], ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2)
        satt(B, m, m2, L / 2, H + .1, F + .1, ue=.05, og=.1, mat=dach)
        if st < 2:
            zz = H + (F - H) * .2
            for u, z, h in ((L / 2 - .95, zz, 1.4), (L / 2 + .95, zz, 1.4)):
                f = lambda e, v: [P(u - .5 - e, z - e, v), P(u + .5 + e, z - e, v), P(u + .5 + e, z + h + e, v), P(u - .5 - e, z + h + e, v)]
                N.flaeche(f(.13, .03), 'weiss'), N.flaeche(f(0, .05), 'glas')
    else:
        satt(B, p, q, D / 2, H + .1, F + .1, ue=.3, og=0, mat=dach)
        if art == 'gauben':
            gauben(B, p, q, D / 2, H + .1, F + .1, max(2, round(L / 3.2)), 1.5, 1.15, .22, 'weiss', dach, beide=False, rand=.8)
        else:                                                                       # breiter Giebelaufbau über der Mitte, dahinter läuft sein Dach in das große
            b3, h3, g3 = min(L * .46, 5.2), 2.4, 1.9
            ua = L / 2 - b3 / 2
            e, f_ = P(ua, 0)[:2], P(ua + b3, 0)[:2]
            B.wand(e, f_, H + h3, putz, [eckig(b3 * k, H + .75, 1., 1.4, gewaende='weiss', rahmen=.12, sprosse='weiss', tief=.2) for k in ((.27, .73) if b3 < 4.6 else (.2, .5, .8))], z0=H, sockel=False, giebel=g3)
            for u, s in ((ua, 1), (ua + b3, -1)):
                k = [P(u, H, -h3 / .98), P(u, H), P(u, H + h3), P(u, H + h3, -h3 / .98)]
                N.flaeche(k if s > 0 else k[::-1], putz)
            satt(B, P(L / 2, 0, .0)[:2], P(L / 2, 0, -(h3 + g3) / .98)[:2], b3 / 2, H + h3 + .08, H + h3 + g3 + .08, ue=.2, og=.12, mat=dach)
    for x, y in (((a[0] + b[0]) / 2 + .9, a[1] + 4.), ) if art == 'giebel' else ((a[0] + .8, a[1] + D / 2 + 1.), (b[0] - .8, b[1] + D / 2 + 1.))[:2 if L > 9 else 1]:
        schornstein(B, x, y, F - 2., F + 1.1, .75, 1.3, 'ziegel', 2)
    # Gastwirtschaft: Markise, Schirme und Tische
    if markise and st < 2:
        for i in range(n):
            if i != t:
                A, C, u, v = P(i * w + .15, dz + 3.15, .05), P((i + 1) * w - .15, dz + 3.15, .05), P((i + 1) * w - .15, dz + 2.45, 1.7), P(i * w + .15, dz + 2.45, 1.7)
                N.flaeche([v, u, C, A], markise), N.flaeche([(x, y, z - .04) for x, y, z in (A, C, u, v)], markise)
                k = [P(i * w + .15, dz + 2.2, 1.7), P((i + 1) * w - .15, dz + 2.2, 1.7)]
                N.flaeche([*k, u, v], markise), N.flaeche([(x, y + .04, z) for x, y, z in (v, u, k[1], k[0])], markise)
    if markise and st < 2:
        k = max(2, round(L / 3.1))
        for i in range(k):
            x, y, _ = P(L * (i + .5) / k, 0, 3.3)
            s, z = 1.35, dz + 2.35
            e = [(x - s, y - s, z), (x + s, y - s, z), (x + s, y + s, z), (x - s, y + s, z)]
            for j in range(4):
                N.flaeche([e[j], e[(j + 1) % 4], (x, y, z + .55)], 'schirm')
                N.flaeche([e[(j + 1) % 4], e[j], (x, y, z + .5)], 'schirm')
            N.quader(x - .035, y - .035, dz - .3, x + .035, y + .035, z + .4, 'laden', ohne='ou')
            if st == 0:
                for tx in (-.75, .75):
                    N.quader(x + tx - .36, y - .36, dz + .70, x + tx + .36, y + .36, dz + .75, 'tisch')
                    N.quader(x + tx - .04, y - .04, dz - .3, x + tx + .04, y + .04, dz + .70, 'laden', ohne='ou')
                    for ty in (-.72, .72):                                          # Stühle
                        N.quader(x + tx - .21, y + ty - .2, dz + .42, x + tx + .21, y + ty + .2, dz + .47, 'tisch')
                        N.quader(x + tx - .21, y + ty + (.17 if ty > 0 else -.21), dz + .47, x + tx + .21, y + ty + (.21 if ty > 0 else -.17), dz + .92, 'tisch')
                        for sx in (-.18, .18):
                            N.quader(x + tx + sx - .02, y + ty - .02, dz - .2, x + tx + sx + .02, y + ty + .02, dz + .42, 'laden', ohne='ou')


def zeile(lib, aus, id_, name, nummern, xm, saat):
    M = Mal(id_, lib, aus, name=name, gross=1.3, orm=True, atlas=(2048, 2048, 512))
    stoffe(M, sorted({HAEUSER[k][4] for k in nummern} - {'ziegel'}))
    M.foto('ziegel', 'Bricks097', 1.5, einfarbig=True, hell=.12, farbe=(1.75, .88, .62), schmutz=.4, var=.12)
    M.farbton('schirm', (.62, .58, .48), rau=.8, var=.05)
    M.farbton('tisch', (.24, .15, .08), rau=.6, var=.1)
    M.farbton('m_rot', (.32, .035, .03), rau=.8), M.farbton('m_gruen', (.04, .12, .07), rau=.8), M.farbton('m_blau', (.05, .09, .20), rau=.8)
    boden = lambda x: linie(BODEN, x)[0]

    def netze(st):
        B, r = huelle(M, id_, st, hoch=.8), zufall(saat)
        for i, k in enumerate(nummern):
            x0, x1, stock, art, putz, dach = HAEUSER[k]
            haus(B, x0, x1, xm, boden((x0 + x1) / 2) - boden(xm), stock, art, putz, dach, r, (None, 'm_rot', 'm_gruen', 'schirm', 'm_blau')[(k // 2 * 3 + saat) % 5])
        return [B.N]
    abschluss(M, netze, (.1, .35, 1.2))
    lon, lat = welt(*NY)(xm, -10.)
    w = welt(lat, lon, NY[2])
    l, r_ = HAEUSER[nummern[0]][0] - xm, HAEUSER[nummern[-1]][1] - xm
    y0 = lambda x: -2.5 + 4.5 * (x + xm + 161.9) / 250.
    M.fertig(lat, lon, NY[2], wikidata='Q1137688', name_lokal='Nyhavn', sicht=2500, front=206., deckt=['nyhavn'], grund=[w(*p) for p in ((l - .3, y0(l) - 5.2), (r_ + .3, y0(r_) - 5.2), (r_ + .3, y0(r_) + 12.), (l - .3, y0(l) + 12.))])


def nyhavn_west(lib, aus):
    """x 116° zum Hafen, Schauseite -y zum Kanal: Nr. 1 bis 17"""
    zeile(lib, aus, 'nyhavn-west', 'Nyhavn', (1, 2, 3, 5, 7, 9, 11, 13, 15, 17), -114., 3)


def nyhavn_mitte(lib, aus):
    """wie nyhavn_west: Nr. 19 bis 33"""
    zeile(lib, aus, 'nyhavn-mitte', 'Nyhavn', (19, 21, 23, 25, 27, 29, 31, 33), -22., 4)


def nyhavn_ost(lib, aus):
    """wie nyhavn_west: Nr. 35 bis 47"""
    zeile(lib, aus, 'nyhavn-ost', 'Nyhavn', (35, 37, 39, 41, 43, 45, 47), 51., 5)


# ---------- Museumsschiffe ----------
class Boot:
    """Zeichnet in den Achsen des Schiffs (x zum Bug, z = 0 Wasser) in das Netz des ganzen Hafens"""
    def __init__(self, B, m, w):
        self.B, self.N, self.st, self.m, self.c, self.s = B, B.N, B.st, m, math.cos(math.radians(w)), math.sin(math.radians(w))

    def p(self, k):
        return (self.m[0] + k[0] * self.c - k[1] * self.s, self.m[1] + k[0] * self.s + k[1] * self.c, k[2])

    def q(self, pkt, mat):
        self.N.schraeg([self.p(k) for k in pkt], mat)

    def kiste(self, x0, x1, y, z0, z1, mat, dach=None, wulst=.0):
        e = [(x0, -y), (x1, -y), (x1, y), (x0, y)]
        for (a, b), (c, d) in seiten(e):
            self.q([(a, b, z0), (c, d, z0), (c, d, z1), (a, b, z1)], mat)
        self.q([(x0 - wulst, -y - wulst, z1), (x1 + wulst, -y - wulst, z1), (x1 + wulst, y + wulst, z1), (x0 - wulst, y + wulst, z1)], dach or mat)


SPANT = [(-.46, -.50, .05, .38, 1.28), (-.42, -.455, .45, .74, 1.16), (-.30, -.32, .86, .96, 1.03), (-.10, -.10, 1., 1., .95), (.10, .10, 1., 1., .97), (.28, .29, .84, .94, 1.08), (.39, .42, .48, .68, 1.22), (.455, .50, .04, .13, 1.42)]


def schiff(B, m, w, L, b, h, farben, masten, haus_=True):
    """Hölzerner Küstensegler. masten: [(Lage in Anteilen der Länge, Höhe, Baum nach achtern), ...]"""
    S, st = Boot(B, m, w), B.st
    sp = [(a * L, c * L, d * b, e * b, f * h) for a, c, d, e, f in (SPANT if st < 2 else SPANT[::2] + SPANT[-1:])]
    rumpf(S, sp, farben, zu=-.9, schanz=.62, innen='weiss')
    deck = lambda x: linie([(s[1], s[4] - .62) for s in sp], x)[0]
    if st < 2:                                                                      # Innenseiten von Heckspiegel und Bug
        for s, f in ((sp[0], 1), (sp[-1], -1)):
            x, y, z = s[1] + .06 * f, s[3] - .04, s[4]
            S.q([(x, -y, z - .7), (x, y, z - .7), (x, y, z), (x, -y, z)][::f], 'weiss')
    if st < 2:                                                                      # Scheuerleiste
        for a, c in zip(sp, sp[1:]):
            for s in (-1, 1):
                f = [(a[1], s * (a[3] + .07), a[4] - .16), (c[1], s * (c[3] + .07), c[4] - .16), (c[1], s * (c[3] + .07), c[4] + .04), (a[1], s * (a[3] + .07), a[4] + .04)]
                S.q(f if s < 0 else f[::-1], 'spiere')
                f = [(a[1], s * (a[3] + .07), a[4] + .04), (c[1], s * (c[3] + .07), c[4] + .04), (c[1], s * max(c[3] - .16, .01), c[4] + .04), (a[1], s * max(a[3] - .16, .01), a[4] + .04)]
                S.q(f if s < 0 else f[::-1], 'spiere')
        S.kiste(-.03 * L, .12 * L, b * .42, deck(0) - .1, deck(0) + .5, 'spiere', 'luke', .05)
    if haus_:
        S.kiste(-.38 * L, -.24 * L, b * .5, deck(-.3 * L) - .1, deck(-.3 * L) + 1.55, 'weiss', 'spiere', .12)
        if st == 0:
            for s in (-1, 1):
                for k in (-.35, -.31, -.27):
                    f = [(k * L - .25, s * (b * .5 + .02), deck(-.3 * L) + .75), (k * L + .25, s * (b * .5 + .02), deck(-.3 * L) + .75), (k * L + .25, s * (b * .5 + .02), deck(-.3 * L) + 1.2), (k * L - .25, s * (b * .5 + .02), deck(-.3 * L) + 1.2)]
                    S.q(f if s < 0 else f[::-1], 'glas')
    n = (7, 5, 3)[st]
    bug = (.5 * L, 0, sp[-1][4] - .1)
    spitz = (.5 * L + L * .17, 0, sp[-1][4] + 1.1)
    stab(S, (.42 * L, 0, sp[-1][4] - .3), spitz, .15, .07, 'spiere', n)
    vor = None
    for x, hm, bl in masten:
        x *= L
        z0 = deck(x) - .2
        top = (x - hm * .025, 0, hm)
        stab(S, (x, 0, z0), (x - hm * .018, 0, hm * .72), .17, .14, 'spiere', n)
        stab(S, (x - hm * .016, 0, hm * .68), top, .11, .05, 'spiere', n)
        if bl:                                                                      # Baum und Gaffel mit aufgetuchtem Segel
            e = (x - bl, 0, z0 + 2.7)
            stab(S, (x - .2, 0, z0 + 2.3), e, .10, .07, 'spiere', n)
            stab(S, (x - .25, 0, z0 + 2.62), (e[0] + .8, 0, e[2] + .25), .24, .13, 'segel', (7, 5, 3)[st])
            stab(S, (x - .2, 0, z0 + 3.1), (e[0] + 1.3, 0, e[2] + .75), .08, .05, 'spiere', n)
        if st < 2:
            for s in (-1, 1):
                for k in ((-.9, 0., .9) if st == 0 else (0.,)):
                    y = linie([(q[1], q[3]) for q in sp], x + k)[0]
                    stab(S, (x + k, s * y, deck(x) + .62), (x - hm * .017, s * .1, hm * .7), .03, .025, 'tau', 3)
                if st == 0:
                    y = linie([(q[1], q[3]) for q in sp], x)[0]
                    for i in range(1, 9):
                        t = i / 10.
                        g = lambda k: (x + k * (1 - t) - hm * .017 * t, s * (y * (1 - t) + .1 * t), deck(x) + .62 + (hm * .7 - deck(x) - .62) * t)
                        stab(S, g(-.9), g(.9), .018, .018, 'tau', 3)
            ziel = spitz if vor is None else (vor[0], 0, vor[1] * .7)
            stab(S, (top[0], 0, hm * .95), ziel, .025, .025, 'tau', 3)
            if vor is None:
                stab(S, (x, 0, hm * .7), bug, .03, .03, 'tau', 3)
        vor = (x, hm)
    if st < 2 and masten:
        stab(S, (masten[-1][0] * L, 0, masten[-1][1] * .9), (-.49 * L, 0, sp[0][4]), .025, .025, 'tau', 3)


WASSER = 3.6                                                                        # Höhe des Kanals in der Welt


def nyhavn_schiffe(lib, aus):
    """Achsen der Häuserzeile um (-20, -39): x zum Hafen, y zur Zeile; z = 0 Wasserlinie"""
    M = Mal('nyhavn-schiffe', lib, aus, name='Nyhavn', gross=1.3, orm=True, atlas=(1024, 1024, 512))
    for n, f, r in (('rot', (.30, .035, .028), .5), ('gruen', (.028, .11, .065), .45), ('schwarz', (.022, .022, .024), .5), ('blau', (.04, .10, .20), .45), ('weiss', (.66, .65, .60), .5), ('spiere', (.34, .19, .075), .45),
                    ('eiche', (.17, .09, .042), .6), ('tau', (.06, .05, .04), .9), ('segel', (.42, .20, .13), .85), ('luke', (.10, .16, .12), .7), ('glas', (.022, .03, .038), .1)):
        M.farbton(n, f, rau=r, schmutz=.35, var=.12, streifen=.35)
    M.foto('deck', 'weathered_planks', 1.8, einfarbig=True, hell=.22, farbe=(1.2, 1., .74), schmutz=.3, var=.12)
    flotte = [((-98., 7.), 2., 24., 3.1, 2.5, [(.35, 'rot'), (1.75, 'schwarz'), (None, 'weiss')], [(.2, 17.5, 8.), (-.22, 14., 5.)]), ((-68., 7.4), 181., 19., 2.7, 2.2, [(.3, 'rot'), (None, 'eiche')], [(.12, 16., 7.5)]),
              ((-40., 7.2), 1., 22., 2.9, 2.4, [(.3, 'rot'), (1.7, 'gruen'), (None, 'weiss')], [(.2, 18., 7.5), (-.2, 15., 5.)]), ((-12., 7.6), 179., 17., 2.5, 2., [(.25, 'schwarz'), (None, 'blau')], [(.1, 14.5, 6.5)]),
              ((14., 7.2), 2., 25., 3.2, 2.6, [(.35, 'rot'), (None, 'eiche')], [(.24, 18., 7.), (-.08, 19.5, 8.)]), ((46., 7.6), 180., 20., 2.8, 2.3, [(.3, 'rot'), (1.6, 'weiss'), (None, 'gruen')], [(.16, 16.5, 7.5), (-.26, 12., 4.)]),
              ((-84., -8.4), 180., 18., 2.6, 2.1, [(.3, 'rot'), (None, 'schwarz')], [(.12, 15., 7.)]), ((-54., -8.6), 1., 21., 2.8, 2.3, [(.3, 'schwarz'), (None, 'rot')], [(.2, 17., 7.), (-.22, 13.5, 4.5)]),
              ((-22., -8.4), 179., 19., 2.7, 2.2, [(.3, 'rot'), (1.6, 'eiche'), (None, 'weiss')], [(.14, 16., 7.5)]), ((26., -8.5), 1., 18., 2.6, 2.1, [(.3, 'rot'), (None, 'gruen')], [(.12, 15.5, 7.)])]

    def netze(st):
        B = huelle(M, 'schiffe', st)
        for s in flotte:
            schiff(B, *s)
        return [B.N]
    abschluss(M, netze, (.05, .25, 1.))
    lon, lat = welt(*NY)(-20., -39.)
    M.fertig(lat, lon, NY[2], wikidata='Q1137688', sicht=2500, front=206., hoehe=WASSER, grund=[welt(lat, lon, NY[2])(*p) for p in rechteck(-112, -11.5, 58, 10.6)])


# ---------- Amalienborg ----------
def palais(B, a, b, tief, F, uhr_=False):
    """Rokokopalais: Schauseite a -> b zum Platz, Mitte mit vier Säulen und Aufsatz, Eckvorbauten, Balustrade, schwarz glasiertes Walmdach"""
    N, st = B.N, B.st
    L, H = math.dist(a, b), 17.
    P = B.lage(a, b)
    fen = lambda u, z, h, w=1.35, **k: eckig(u, z, w, h, rahmen=.24, sprosse='weiss', **k)
    alle = lambda i, u: [fen(u, 1.5, 2.5), fen(u, 6.5, 3.5, 1.45), fen(u, 12.3, 1.7)]
    k = [P(0, 0)[:2], P(L, 0)[:2], P(L, 0, -tief)[:2], P(0, 0, -tief)[:2]]
    m0, m1 = L / 2 - 7., L / 2 + 7.
    A = lambda u, v=0.: P(u, 0, v)[:2]
    front(B, A(0), A(m0), None, H, 'stein', 5, alle, boden=True), front(B, A(m1), A(L), None, H, 'stein', 5, alle, boden=True)
    front(B, A(m0, .8), A(m1, .8), None, H, 'stein', 5, lambda i, u: ([tuer(u, 2., 3.4, rahmen=.35)] if i == 2 else [fen(u, 1.5, 2.5)]) + [fen(u, 6.5, 3.8, 1.5), fen(u, 12.3, 1.7)], boden=True)
    B.wand(A(m0), A(m0, .8), H, 'stein'), B.wand(A(m1, .8), A(m1), H, 'stein')
    for p, q, n in ((k[1], k[2], 5), (k[2], k[3], 15), (k[3], k[0], 5)):
        glatt(B, p, q, H, 'stein', n, ((1.5, 1.35, 2.5), (6.5, 1.45, 3.5), (12.3, 1.35, 1.7)))
    B.gesims(k, 5.3, v=.18, h=.4)
    if st < 2:
        for u in (.7, 6.6, L - 6.6, L - .7):                                         # Wandpfeiler der Eckteile
            B.kasten(a, b, u - .5, u + .5, 5.6, H - 1.2, 0, .28, 'stein', ohne='u')
        for v in (m0 + .9, m0 + 4.2, m1 - 4.2, m1 - .9):                             # vier Säulen vor der Mitte
            x, y = A(v, 1.7)
            saeule(B, x, y, 5.7, 9.6, .5)
        B.kasten(a, b, m0, m1, UNTEN, 5.7, .8, 2.3, 'stein', ohne='u')
        for u in (m0 + 2.55, L / 2, m1 - 2.55):
            f = [P(u - .8, .3, 2.33), P(u + .8, .3, 2.33), P(u + .8, 3.4, 2.33), P(u + .4, 4., 2.33), P(u - .4, 4., 2.33), P(u - .8, 3.4, 2.33)]
            N.flaeche(f, 'dunkel')
        B.kasten(a, b, m0, m1, 15.3, H, .8, 2.4, 'stein', ohne='')
    gebaelk(B, k, H - 1.2, 1.4, .7, zahn=False)
    balustrade(B, k, H + .2, 1.2)
    # Aufsatz mit Wappen über der Mitte
    if st < 2:
        B.kasten(a, b, L / 2 - 4.6, L / 2 + 4.6, H, H + 3.2, -1.2, 1.6, 'stein', ohne='u')
        c = [P(L / 2 + s, z, 1.6) for s, z in ((-3., H + 3.2), (3., H + 3.2), (2., H + 4.4), (.8, H + 5.2), (-.8, H + 5.2), (-2., H + 4.4))]
        N.flaeche(c, 'stein')
        N.flaeche([P(L / 2 - s, z, .9) for s, z in ((-3., H + 3.2), (3., H + 3.2), (2., H + 4.4), (.8, H + 5.2), (-.8, H + 5.2), (-2., H + 4.4))], 'stein')
        N.flaeche([P(L / 2 + s, z, 1.64) for s, z in ((-1.2, H + 1.), (1.2, H + 1.), (1.3, H + 2.6), (0, H + 3.4), (-1.3, H + 2.6))], 'gold')
    for i in range(12 if st == 0 else 0):                                            # Vasen auf der Balustrade
        u = L * (i + .5) / 12
        if abs(u - L / 2) > 5.:
            x, y = A(u, -.1)
            N.dreh([(.22, H + 1.4), (.16, H + 1.6), (.42, H + 2.1), (.36, H + 2.5), (.12, H + 2.7), (0, H + 3.)], 'stein', n=7, mitte=(x, y), zu=False)
    p, q = A(0, -tief / 2), A(L, -tief / 2)
    satt(B, p, q, tief / 2 - .5, H + .3, F, ue=0, og=-.5, mat='schiefer', walm=(6.5, 6.5))
    for u in (.24, .42, .58, .76):
        x, y = A(L * u, -tief / 2)
        schornstein(B, x, y, F - 1., F + 2.3, 1.5, 1.5, 'stein', 2)


def amalienborg(lib, aus):
    """x 115° zum Hafen, y 25° (nord 25): vier Palais schräg um den achteckigen Platz, dahinter in der Achse (-x) die Marmorkirche"""
    from mark_paris3 import reiter
    M = Mal('amalienborg', lib, aus, name='Amalienborg', gross=1.8, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (), (.40, (1.08, 1., .86)))
    M.farbton('gruen', (.13, .24, .19), rau=.5, schmutz=.5, var=.16, streifen=.6)
    pferd_ = [] if getattr(M, 'probe', False) else reiter(M)

    def netze(st):
        B, Q = huelle(M, 'amalie', st, hoch=.9), M.netz('reiter%d' % st)
        N = B.N
        for a, b in (((65.6, -29.5), (35., -60.3)), ((-25.3, -60.1), (-56.4, -28.6)), ((-56.4, 31.4), (-25., 62.4)), ((35., 62.1), (66.5, 31.1))):
            palais(B, a, b, 16.3, 23.4)
        # Kopfbauten an den vier Straßen und die niedrigen Flügel dazwischen
        for x0, y0, x1, y1 in ((-13.6, -76, -5, -60), (14.6, -76, 23.5, -60), (-13.6, 60, -5, 76), (14.6, 60, 23.5, 76), (57, -20, 78, -9), (57, 9, 78, 20), (-78, -20, -57, -9), (-78, 9, -57, 20)):
            r = rechteck(x0, y0, x1, y1)
            for a, b in seiten(r):
                glatt(B, a, b, 14., 'stein', max(2, round(math.dist(a, b) / 3.4)), ((1.5, 1.3, 2.4), (6., 1.35, 3.), (10.6, 1.2, 1.3)))
            gebaelk(B, r, 13., 1.1, .5, zahn=False)
            quer = x1 - x0 > y1 - y0
            p, q, h = (((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), (y1 - y0) / 2) if quer else (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x1 - x0) / 2))
            satt(B, p, q, h, 14.1, 19., ue=.3, og=.3, mat='schiefer', walm=(4., 4.))
        for x0, y0, x1, y1 in ((23.5, -73, 42, -64), (-32, -73, -13.6, -64), (23.5, 64, 42, 73), (-32, 64, -13.6, 73), (62, -36, 74, -20), (62, 20, 74, 36), (-74, -36, -62, -20), (-74, 20, -62, 36)):
            for a, b in seiten(rechteck(x0, y0, x1, y1)):
                glatt(B, a, b, 6.2, 'stein', max(2, round(math.dist(a, b) / 3.2)), ((1.4, 1.3, 2.5),))
            r = rechteck(x0, y0, x1, y1)
            B.gesims(r, 6.2, v=.4, h=.5)
            quer = x1 - x0 > y1 - y0
            p, q, h = (((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), (y1 - y0) / 2) if quer else (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), (x1 - x0) / 2))
            satt(B, p, q, h, 6.3, 9.6, ue=.2, og=0, mat='schiefer')
        # Reiterstandbild auf hohem Sockel, Ketten weggelassen
        for v, z0, z1 in ((4.2, UNTEN, .5), (3.4, .5, .9), (2.2, .9, 1.8)):
            N.quader(-v, -v * .72, z0, v, v * .72, z1, 'stein', ohne='u')
        B.eck([(1.5, 1.8), (1.35, 2.2), (1.3, 5.2), (1.65, 5.5), (1.65, 5.9)], 'marmor', (-.9, 0.)), B.eck([(1.5, 1.8), (1.35, 2.2), (1.3, 5.2), (1.65, 5.5), (1.65, 5.9)], 'marmor', (.9, 0.))
        N.quader(-1.2, -1.32, 1.8, 1.2, 1.32, 5.3, 'marmor', ohne='uo'), N.quader(-2.5, -1.6, 5.7, 2.5, 1.6, 6., 'marmor')
        R = Figuren(M, 'gruen', (900, 200, 0))                                       # der Reiter selbst: der Scan lässt sich als Objekt nicht verkleinern
        R.figur(.2, 0., 7.45, 3.1, 90.)
        for ob, n in pferd_:
            if n[st] and 'kas252' not in ob.name:
                m = Q.marke()
                Q.aus(M.dezimiere(ob, n[st], 'a%d_%s' % (st, ob.name)), 'gruen')
                Q.v[m:] = [(y * 1.35, -x * 1.35, z * 1.35 + 6.) for x, y, z in Q.v[m:]]       # Blick zum Hafen
        return [N, Q, R.netz(st)]
    M.farbton('marmor', (.58, .56, .51), rau=.5, schmutz=.4, var=.1)
    abschluss(M, netze, (.12, .4, 1.5))
    w = welt(55.684008, 12.593134, 25.)
    alle = [((65.6, -29.5), (35., -60.3), (46.5, -71.8), (77.2, -41.)), ((-25.3, -60.1), (-56.4, -28.6), (-68, -39.8), (-37.2, -71.5)), ((-56.4, 31.4), (-25., 62.4), (-36.8, 74.3), (-68.2, 43.3)), ((35., 62.1), (66.5, 31.1), (77.6, 42.3), (45.9, 73.4))]
    M.fertig(55.684008, 12.593134, 25., wikidata='Q206199', sicht=4000, front=115., deckt=['amalienborg', 'amalienborg-palace'], grund=[w(*p) for p in ((-79, -42), (-44, -77), (50, -77), (79, -44), (79, 44), (50, 77), (-42, 77), (-79, 44))])


# ---------- Marmorkirche ----------
def marmorkirche(lib, aus):
    """x 115° (Schauseite +x zu Amalienborg), y 25° (nord 25), Kuppelmitte im Nullpunkt"""
    M = Mal('frederiks-kirke', lib, aus, name='Marble Church', gross=2., orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (), (.40, (1.02, 1., .94)))

    def netze(st):
        B, F = huelle(M, 'marmor', st, hoch=1.1), Figuren(M, 'stein', (420, 60, 0))
        N = B.N
        # Unterbau: Rotunde, seitlich vorgezogene Glockenbauten, Säulenvorhalle
        n = (24, 24, 12)[st]
        HU, R = 20.5, 22.4
        k = kreisring((0, 0), R, n, math.pi / n)
        for i, (a, b) in enumerate(seiten(k)):
            L = math.dist(a, b)
            mx = (a[0] + b[0]) / 2
            ls = () if mx > 16 else [rund(L / 2, 2.6, 2.1, 4.6, rahmen=.35, eisen='blei'), eckig(L / 2, 12.2, 1.9, 2.3, rahmen=.3)]
            B.wand(a, b, HU, 'stein', ls)
            if st == 0 and mx < 17:
                B.kasten(a, b, -.55, .55, 1., HU - 2., 0, .5, 'stein', ohne='u')
        gebaelk(B, k, HU - 2., 2., 1., zahn=False)
        balustrade(B, k, HU, 1.4)
        flaechig(B, k, HU + .05, 'blei')
        for s in (-1, 1):                                                           # Glockenbauten neben der Vorhalle
            r = rechteck(8.5, 12.5, 20.5, 22.) if s > 0 else rechteck(8.5, -22., 20.5, -12.5)
            for a, b in seiten(r):
                L = math.dist(a, b)
                B.wand(a, b, HU, 'stein', [rund(L / 2, 3., 2., 4.4, rahmen=.35, eisen='blei'), eckig(L / 2, 12.2, 1.8, 2.3, rahmen=.3)])
                for u in (.6, L - .6):
                    B.kasten(a, b, u - .55, u + .55, .7, HU - 2., 0, .35, 'stein', ohne='u')
            gebaelk(B, r, HU - 2., 2., .8, zahn=False)
            balustrade(B, r, HU, 1.4)
            flaechig(B, r, HU + .06, 'blei')
        x0, y1 = 22.4, 9.4
        N.quader(17., -y1 - 1., UNTEN, 29.4, y1 + 1., 1.2, 'stein', ohne='u')
        for i in range(3 if st < 2 else 0):
            N.quader(29.4 + i * .5, -y1, UNTEN, 29.9 + i * .5, y1, .9 - i * .3, 'stein', ohne='uw')
        B.wand((x0 - 1., -y1), (x0 - 1., y1), HU, 'stein', [tuer(y1, 3.2, 6.2, rahmen=.5, z=1.25), eckig(3., 2.6, 1.8, 4., rahmen=.3), eckig(2 * y1 - 3., 2.6, 1.8, 4., rahmen=.3)])
        for y in (-8.2, -2.9, 2.9, 8.2):
            saeule(B, 28., y, 1.2, 15., .95)
        for y in (-8.2, 8.2):
            saeule(B, 24.2, y, 1.2, 15., .95)
        r = [(x0 - 1.5, -y1), (29., -y1), (29., y1), (x0 - 1.5, y1)]
        for a, b in list(zip(r, r[1:])):
            B.wand(a, b, 18.6, 'stein', z0=16.2, sockel=False)
        N.flaeche([(x, y, 16.2) for x, y in r[::-1]], 'stein')
        gebaelk(B, r, 16.8, 1.9, .8, zu=False)
        giebelfeld(B, r[1], r[2], 18.7, 4.2)
        satt(B, (29.2, 0), (8., 0), y1 + .3, 18.6, 22.9, ue=.2, og=0, mat='kupfer')
        # Tambour mit Fenstern zwischen gekuppelten Säulen
        T, RT = 38.5, 18.2
        t = kreisring((0, 0), RT, n, math.pi / n)
        for i, (a, b) in enumerate(seiten(t)):
            L = math.dist(a, b)
            B.wand(a, b, T, 'stein', [rund(L / 2, 25.6, 2.3, 7.4, rahmen=.4, eisen='blei')] if i % 2 == 0 else (), z0=HU - .5, sockel=False)
            if i % 2 and st < 2:
                e, f = math.cos(2 * math.pi * (i + 1) / n), math.sin(2 * math.pi * (i + 1) / n)
                for s in (-1.05, 1.05):
                    saeule(B, (RT + .75) * e - s * f, (RT + .75) * f + s * e, 24.2, 11.6, .62, schlicht=True)
                if st == 0:
                    F.figur((RT + 1.2) * e, (RT + 1.2) * f, 39.8, 3.2, math.degrees(math.atan2(f, e)) + 90)
        N.dreh([(RT + 2., HU), (RT + 2., 24.2), (RT - .5, 24.2)], 'stein', n=(48, 24, 12)[st], zu=False)
        N.dreh([(RT - .3, 35.8), (RT + 1.7, 35.9), (RT + 1.7, 37.2), (RT + 2.3, 37.6), (RT + 2.3, 38.2), (RT + 1.4, 38.5), (RT + 1.4, 39.8), (17.7, 39.8), (17.7, 42.), (18.1, 42.4), (17.4, 42.8)], 'stein', n=(48, 24, 12)[st], zu=False)
        # Kupferkuppel mit zwölf Rippen und zwei Kränzen runder Fenster, Laterne, Spitzhelm
        prof = halbkugel(17.5, 42.8, 18.2, 4.2, 10)
        kuppel(B, (0, 0), prof, 'kupfer', rippen=12, breit=.9, dick=.35, rmat='kupfer')
        if st < 2:
            for z, g, nn in ((46.2, 1.15, 12), (53.8, .85, 12)):
                rr = 17.5 * math.sqrt(max(0, 1 - ((z - 42.8) / 18.2) ** 2))
                for i in range(nn):
                    w = 2 * math.pi * (i + .5) / nn
                    e, f = math.cos(w), math.sin(w)
                    v = lambda s, zz, d: ((rr + d) * e - s * f, (rr + d) * f + s * e, zz)
                    o = [v(g * math.cos(q), z + 1.35 * g * math.sin(q), .45) for q in [2 * math.pi * j / 10 for j in range(10)]]
                    i_ = [v(g * .7 * math.cos(q), z + 1.35 * g * .7 * math.sin(q), .47) for q in [2 * math.pi * j / 10 for j in range(10)]]
                    h = [v(g * math.cos(q), z + 1.35 * g * math.sin(q), -1.6) for q in [2 * math.pi * j / 10 for j in range(10)]]
                    N.flaeche(o, 'kupfer'), N.flaeche(i_, 'dunkel')
                    if st == 0:
                        for j in range(10):
                            N.schraeg([h[j], h[(j + 1) % 10], o[(j + 1) % 10], o[j]], 'kupfer')
        zl = prof[-1][1]
        N.dreh([(4.4, zl - .4), (4.9, zl), (4.9, zl + .7), (3.4, zl + .8)], 'kupfer', n=(24, 12, 8)[st], zu=False)
        for i in range(8 if st < 2 else 0):
            w = 2 * math.pi * (i + .5) / 8
            saeule(B, 3.5 * math.cos(w), 3.5 * math.sin(w), zl + .8, 5.8, .38, 'kupfer', 'dorisch', True)
        N.dreh([(2.6 if st < 2 else 3.4, zl + .7), (2.6 if st < 2 else 3.4, zl + 6.6)], 'dunkel' if st < 2 else 'kupfer', n=8, zu=False)
        N.dreh([(2.4, zl + 6.4), (4.2, zl + 6.7), (4.2, zl + 7.4), (3.2, zl + 7.7), (2.7, zl + 9.4), (1.5, zl + 11.2), (.7, zl + 12.6), (.45, zl + 14.), (.1, zl + 17.6)], 'kupfer', n=(16, 10, 6)[st], zu=False)
        if st < 2:
            N.dreh([(0, zl + 17.2), (.42, zl + 17.6), (0, zl + 18.)], 'gold', n=8, zu=False)
            B.kreuz(0, 0, zl + 18., 2.6, 'gold', .22)
        return [N, F.netz(st)]
    abschluss(M, netze, (.12, .5, 1.8))
    w = welt(55.684968, 12.589572, 25.)
    M.fertig(55.684968, 12.589572, 25., wikidata='Q830173', name_lokal='Frederiks Kirke (Marmorkirken)', sicht=6000, front=115., deckt=['frederiks-kirke', 'marble-church'], grund=[w(*p) for p in ((-25, -12), (-12, -25), (22, -25), (32, -12), (32, 12), (22, 25), (-12, 25), (-25, 12))])


# ---------- Gefion ----------
def ochse(s=1):
    """Ziehender Ochse, Blick nach +y, Widerrist 1,75 m, Kopf gesenkt und zur Seite s gewandt"""
    T = [.14, ('e', (0, .62, 1.30), (.42, .55, .52)), ('e', (0, -.10, 1.24), (.46, .85, .47)), ('e', (0, -.88, 1.28), (.40, .52, .46)), ('e', (0, .60, 1.72), (.24, .42, .22)), ('k', (0, 1.05, 1.42), (s * .10, 1.50, 1.18), .33, .24),
         ('e', (s * .02, 1.10, .98), (.12, .42, .30)), .06, ('k', (s * .12, 1.58, 1.20), (s * .20, 1.98, .86), .20, .115), ('e', (s * .20, 2.0, .82), (.12, .13, .11)), .03]
    for t in (-1, 1):
        T += [('k', (s * .12 + t * .15, 1.56, 1.34), (s * .12 + t * .42, 1.62, 1.44), .055, .045), ('k', (s * .12 + t * .42, 1.62, 1.44), (s * .12 + t * .50, 1.70, 1.74), .045, .012), ('k', (s * .12 + t * .17, 1.50, 1.24), (s * .12 + t * .40, 1.44, 1.16), .07, .03)]
    for x, y, v, h in ((-.24, .78, .38, 0), (.24, .78, -.22, 0), (-.24, -.98, -.42, 1), (.24, -.98, .22, 1)):
        T += [.10, ('k', (x, y, 1.05), (x, y + v * .45 + (.06 if h else 0), .58), .21, .10), .04, ('k', (x, y + v * .45 + (.06 if h else 0), .58), (x, y + v - (.08 if h else 0), .16), .085, .065), ('z', (x, y + v - .02, .17), (x, y + v + .03, 0), .08, .11)]
    T += [.05, ('k', (0, -1.36, 1.56), (.05, -1.62, 1.2), .05, .035), ('k', (.05, -1.62, 1.2), (.06, -1.60, .62), .035, .07)]
    return T


def gefion(lib, aus):
    """x 113° zur Strecke, y 23° (nord 23): Ochsen und Göttin pflügen nach -y, der Wassertreppe und dem großen Becken entgegen"""
    M = Mal('gefion-fountain', lib, aus, name='Gefion Fountain', gross=1.2, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, (), (.30, (1.06, 1., .90)))
    M.foto('fels', 'cliff_side', 6., einfarbig=True, streu=True, hell=.16, farbe=(1.06, 1., .90), schmutz=.4, var=.2, streifen=.4, moos=.2)
    M.farbton('wasser', (.05, .085, .085), rau=.08, glanz=1.), M.farbton('gischt', (.62, .66, .66), rau=.6)
    M.farbton('gruen', (.115, .20, .155), rau=.5, schmutz=.5, var=.2, streifen=.7)
    probe, obs = getattr(M, 'probe', False), []
    if not probe:
        from mark_figur import figur, netzhaut
        obs = [figur(*netzhaut(ochse(s), .045), name='ochse%d' % s) for s in (1, -1)]
        for o in obs:
            M.material(o, 'gruen')

    def netze(st):
        B, F, Q = huelle(M, 'gefion', st, hoch=.8), Figuren(M, 'gruen', (2600, 700, 120)), M.netz('ochsen%d' % st)
        N = B.N
        n = (40, 24, 12)[st]
        oval = lambda rx, ry, cy: [(rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
        # Becken von unten nach oben: großer Teich, zwei Wasserstufen, gemauertes Rund unter der Gruppe
        for k, (rx, ry, cy, z1, d) in enumerate(((7.8, 11.6, -10.8, .55, .5), (7.7, 7.4, 3.6, 1.25, .45), (7.3, 7.4, 7.4, 2.1, .45), (7.2, 8., 13.4, 3.3, .55))):
            o, i_ = oval(rx, ry, cy), oval(rx - d, ry - d, cy)
            B.profil(o, [(0, UNTEN), (0, z1 - .3), (.16, z1 - .24), (.16, z1), (-d, z1)], 'stein')
            for a, b in seiten(i_):
                N.schraeg([(*b, z1 - .5), (*a, z1 - .5), (*a, z1), (*b, z1)], 'stein')
            flaechig(B, i_, z1 - (.2 if k in (0, 3) else .02), 'wasser')
            if k in (1, 2) and st < 2:                                              # Schleier aus fallendem Wasser
                f = oval(rx + .3, ry + .3, cy)
                g = oval(rx + .02, ry + .02, cy)
                for i in range(n):
                    if n * .53 <= i < n * .97:
                        j_ = (i + 1) % n
                        N.schraeg([(*f[i], z1 - .75), (*f[j_], z1 - .75), (*g[j_], z1 + .04), (*g[i], z1 + .04)], 'gischt')
        r = zufall(7)
        for i in range((26, 14, 6)[st]):                                            # Findlinge an den Stufen
            w = math.pi * (1.02 + .96 * float(r.uniform(0, 1)))
            k = i % 2
            x, y = (7.9 if k else 7.6) * math.cos(w), (3.6 if k else 7.4) + 7.9 * math.sin(w)
            s, h = float(r.uniform(.35, .75)), (.75 if k else 1.5) + float(r.uniform(-.15, .35))
            spitze(B, x, y, h - .9, h, s * 1.5, 'fels', 5, float(r.uniform(0, 6)))
        # Granithügel unter der Gruppe
        D = lambda x, y: (y - 13.3, 13.3 - x)                                        # vorwärts (+x) zeigt nach -y
        ho = lambda x: 5.2 - .14 * (x + 6)
        p = [(-7., 10.4), (-2.4, 9.6), (3., 9.8), (6.4, 10.8), (7.1, 13.4), (6.2, 15.8), (2., 16.8), (-3., 16.8), (-6.8, 15.8), (-7.4, 13.)]
        ringe = []
        for f, zf in ((1., 0.), (.97, .45), (.86, .75), (.74, 1.)):
            ringe.append([N.punkt((*D(x * f + float(r.uniform(-.25, .25)) * (0 < zf < 1), 13.3 + (y - 13.3) * f + float(r.uniform(-.2, .2)) * (0 < zf < 1)), 2.6 + (ho(x * f) - 2.6) * zf)) for x, y in p])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(len(p)):
                j = (i + 1) % len(p)
                N.flaeche([a[i], a[j], b[j]], 'fels'), N.flaeche([a[i], b[j], b[i]], 'fels')
        N.flaeche(ringe[-1], 'fels')
        # vier Ochsen, zwei und zwei versetzt, dahinter Gefion mit Pflug
        for i, (x, y, w) in enumerate(((3.6, 12.2, 4.), (3.0, 14.2, -5.), (.4, 12.4, 6.), (-.2, 14.3, -4.))):
            if probe:
                a, b = D(x, y)
                N.quader(a - .5, b - 1.6, ho(x) - .3, a + .5, b + 1.6, ho(x) + 1.9, 'gruen')
                continue
            c, s, m = math.cos(math.radians(w)), math.sin(math.radians(w)), Q.marke()
            Q.aus(M.dezimiere(obs[i % 2], (3400, 620, 90)[st], 'o%d_%d' % (st, i)), 'gruen')
            Q.v[m:] = [(*D(x + (v * c + u * s) * 1.25, y + (v * s - u * c) * 1.25), ho(x) - .12 + z * 1.25 - .16 * v * 1.25) for u, v, z in Q.v[m:]]
        F.figur(*D(-4., 13.2), ho(-4.) + .1, 4.2, 0.)
        if st < 2:
            S = Boot(B, (-13.3, 13.3), -90.)                                        # dieselbe Drehung wie D
            z = ho(-2.6)
            stab(S, (-3.4, 13.25, z + 1.5), (-1.6, 13.3, z + .5), .11, .10, 'gruen', 5), stab(S, (-3.3, 12.8, z + 1.6), (-1.8, 13.2, z + .4), .07, .08, 'gruen', 5)  # Pflugsterze
            stab(S, (-1.9, 13.3, z + .6), (4.9, 13.2, ho(4.9) + 1.35), .10, .09, 'gruen', 5)                                                                      # Deichsel
            for x in (4.4, 1.3):
                stab(S, (x, 11.7, ho(x) + 2.1), (x, 14.8, ho(x) + 2.1), .11, .11, 'gruen', 5)
            stab(S, (-3.7, 13.7, ho(-4) + 3.5), (-2.6, 14.3, ho(-4) + 4.8), .035, .02, 'gruen', 4)
            stab(S, (-2.6, 14.3, ho(-4) + 4.8), (.2, 14.6, ho(0) + 3.4), .02, .012, 'gruen', 3)                                                                   # Peitsche
        return [N, F.netz(st), Q]
    abschluss(M, netze, (.06, .2, .7))
    w = welt(55.68926, 12.597572, 23.)
    M.fertig(55.68926, 12.597572, 23., wikidata='Q1498168', name_lokal='Gefionspringvandet', sicht=2000, front=113., deckt=['gefion-fountain'], grund=[w(*p) for p in ((-9, -20), (-5, -23), (5, -23), (9, -14), (9, 14), (6, 22), (-6, 22), (-9, 14))])


# ---------- St Alban's ----------
def st_albans(lib, aus):
    """x Süd, y Ost (nord 83): englische Neugotik aus Feuerstein mit hellem Haustein, Turm an der Südwestecke"""
    M = Mal('st-albans-church-copenhagen', lib, aus, name="St Alban's Church", gross=1.4, orm=True, atlas=(1024, 1024, 512))
    stoffe(M, (), (.46, (1.08, 1., .86)))
    M.foto('flint', 'sandstone_blocks_05', 1.1, einfarbig=True, hell=.19, farbe=(1.0, 1., .98), schmutz=.4, var=.25, streifen=.3)

    def netze(st):
        B = huelle(M, 'alban', st, hoch=.7)
        x0, x1, y0, y1, H, F = -5.8, 5.8, -15., 15.6, 6.6, 13.6
        fe = lambda u, b=1.7, h=2.7: spitzfenster(u, 2., b, h)
        for a, b in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))):
            L = math.dist(a, b)
            B.wand(a, b, H, 'flint', [fe(L * (i + .5) / 6) for i in range(6)])
            for i in range(7):
                strebe(B, a, b, min(max(L * i / 6, .4), L - .4), H - .8, .8, .6)
            B.gesims([a, b], H, v=.2, h=.3, zu=False)
        W = x1 - x0
        B.wand((x0, y0), (x1, y0), H, 'flint', [tuer(W * .5, 1.7, 2.1, 'spitz', rahmen=.45), spitzfenster(W / 2, 5., 3.2, 3.)], giebel=F - H)
        B.wand((x1, y1), (x0, y1), H, 'flint', [spitzfenster(W / 2, 3., 3.6, 4.2)], giebel=F - H)
        satt(B, (0, y0), (0, y1), W / 2, H + .1, F + .1, ue=.2, og=.2, mat='schiefer')
        # Querarm nach Süden
        B.wand((x1 + 2.6, 5.), (x1 + 2.6, 11.), H, 'flint', [fe(3., 2., 3.2)], giebel=3.4), B.wand((x1, 5.), (x1 + 2.6, 5.), H, 'flint'), B.wand((x1 + 2.6, 11.), (x1, 11.), H, 'flint')
        satt(B, (x1 + 2.6, 8.), (1., 8.), 3., H + .1, H + 3.5, ue=.2, og=.2, mat='schiefer')
        # Turm mit Steinhelm
        c, t, HT = (7.1, -11.), 2.6, 19.
        q = rechteck(c[0] - t, c[1] - t, c[0] + t, c[1] + t)
        for a, b in seiten(q):
            B.wand(a, b, HT, 'flint', [spitzfenster(t, 3., 1.2, 2.4), dict(u=t, z=13.4, b=1.7, h=2.9, bogen='spitz', fuell='dunkel', gewaende='stein', rahmen=.25, lamellen='blei', schritt=.4, tief=.4)])
            for u in (.4, 2 * t - .4):
                strebe(B, a, b, u, HT - 2.4, .9, .75)
        for z in (7.4, 12.4, HT):
            B.gesims(q, z, v=.22, h=.32)
        brustwehr(B, q, HT + .2, .7, .3, zinne=.4)
        flaechig(B, q, HT + .3, 'blei')
        for x, y in q:
            fiale(B, x, y, HT - .4, .75, 4.4)
        B.eck([(2.2, HT + .3), (1.42, HT + 8.), (1.5, HT + 8.1), (1.38, HT + 8.3), (.06, HT + 21.)], 'stein', c, n=8)
        B.kreuz(c[0], c[1], HT + 21., 1.4, 'gold', .14)
        return [B.N]
    abschluss(M, netze, (.08, .35, 1.2))
    w = welt(55.689194, 12.596983, 83.)
    M.fertig(55.689194, 12.596983, 83., wikidata='Q1541139', name_lokal='St. Albans Kirke', sicht=3000, front=113., deckt=['st-albans-church', 'st-alban-s-church'], grund=[w(*p) for p in rechteck(-8, -17, 11, 17)])


# ---------- Kastellmühle ----------
def kastellmuehle(lib, aus):
    """x Ost, y Nord (nord 0): Holländermühle auf dem Wall, Flügel nach Südosten zur Strecke"""
    M = Mal('kastelsmollen', lib, aus, name='Kastellet windmill', gross=1.2, orm=True, atlas=(1024, 512, 512))
    stoffe(M, (), (.55, (1.05, 1., .92)))
    M.foto('schindel', 'weathered_planks', 1.4, einfarbig=True, hell=.032, farbe=(1.2, 1., .85), schmutz=.4, var=.2, streifen=.4)
    M.farbton('rutte', (.045, .036, .03), rau=.7, var=.1), M.farbton('rot', (.40, .05, .03), rau=.7, schmutz=.3, var=.08)

    def netze(st):
        B = huelle(M, 'muehle', st, hoch=.7)
        N, n = B.N, 8
        B.eck([(6.1, UNTEN), (6., 4.4)], 'rot', (0, 0), n=n)                         # Unterbau, rot gestrichen
        for i in range(8 if st < 2 else 0):
            a, b = B.ringn(6.06, (0, 0), n)[i], B.ringn(6.06, (0, 0), n)[(i + 1) % 8]
            P, L = B.lage(a, b), math.dist(a, b)
            h, bb, z = (2.4, .75, .1) if i % 4 == 0 else (1.3, .5, 1.5)
            N.flaeche([P(L / 2 - bb, z, .05), P(L / 2 + bb, z, .05), P(L / 2 + bb, z + h, .05), P(L / 2 - bb, z + h, .05)], 'weiss')
            N.flaeche([P(L / 2 - bb * .8, z + .12, .08), P(L / 2 + bb * .8, z + .12, .08), P(L / 2 + bb * .8, z + h - .12, .08), P(L / 2 - bb * .8, z + h - .12, .08)], 'laden' if i % 4 == 0 else 'glas')
        B.eck([(6., 4.3), (8.2, 4.5), (8.2, 4.75), (5., 4.75)], 'schindel', (0, 0), n=n)  # Umgang mit Geländer
        if st == 0:
            S = Boot(B, (0, 0), 0)
            k = B.ringn(8.1, (0, 0), n)
            for a, b in seiten(k):
                for z in (5.3, 5.8):
                    stab(S, (*a, z), (*b, z), .05, .05, 'rutte', 4)
                for j in range(3):
                    x, y = a[0] + (b[0] - a[0]) * j / 3, a[1] + (b[1] - a[1]) * j / 3
                    stab(S, (x, y, 4.7), (x, y, 5.85), .05, .05, 'rutte', 4)
                    stab(S, (x * .74, y * .74, 2.6), (x * .98, y * .98, 4.45), .08, .08, 'schindel', 4)
        B.eck([(4.9, 4.7), (4.1, 8.), (3.5, 11.), (3.15, 13.6)], 'schindel', (0, 0), n=n)
        for z, rr, h in ((6., 4.62, 1.5), (9.6, 3.82, 1.2)) if st < 2 else ():          # weiße Fenster im Rumpf
            for i in range(0, 8, 2):
                w = math.tau * i / 8 - math.pi / 2
                e, f = math.cos(w), math.sin(w)
                G = lambda s, zz, v: (e * (rr + v - (zz - z) * .21) - f * s, f * (rr + v - (zz - z) * .21) + e * s, zz)
                N.flaeche([G(-.5, z, .06), G(.5, z, .06), G(.5, z + h, .06), G(-.5, z + h, .06)], 'weiss'), N.flaeche([G(-.34, z + .16, .09), G(.34, z + .16, .09), G(.34, z + h - .16, .09), G(-.34, z + h - .16, .09)], 'glas')
        B.eck([(3.4, 13.5), (3.5, 14.), (3.2, 15.2), (2.3, 16.7), (.9, 17.6), (0, 17.8)], 'schindel', (0, 0), n=(12, 8, 8)[st])
        # Welle und vier Flügel: Holm, Sprossen, Vorderkante; Blick nach Südosten
        c = (math.cos(math.radians(-45)), math.sin(math.radians(-45)))
        q = (-c[1], c[0])
        nab = (c[0] * 4.3, c[1] * 4.3, 15.3)
        S = Boot(B, (0, 0), 0)
        stab(S, (0, 0, 15.), nab, .35, .32, 'schindel', 6)
        R = 11.4
        for k in range(4):
            w = math.radians(20 + 90 * k)
            e, f = (q[0] * math.cos(w), q[1] * math.cos(w), math.sin(w)), (-q[0] * math.sin(w), -q[1] * math.sin(w), math.cos(w))
            G = lambda r, s, d=0.: tuple(nab[i] + e[i] * r + f[i] * s + (c[i] if i < 2 else 0) * d for i in range(3))
            stab(S, G(0, 0), G(R, 0), .17, .08, 'rutte', 4)
            stab(S, G(1.8, 1.9), G(R, 1.9), .04, .04, 'rutte', 3), stab(S, G(1.8, .95), G(R, .95), .03, .03, 'rutte', 3)
            for i in range((22, 10, 5)[st]):
                r = 1.8 + (R - 1.8) * i / ((22, 10, 5)[st] - 1)
                stab(S, G(r, -.35), G(r, 1.95), .035 if st == 0 else .06, .035 if st == 0 else .06, 'rutte', 3)
        for s in (-1, 1):                                                           # Steert hinten zum Drehen
            stab(S, (-c[0] * 3. + q[0] * 1.6 * s, -c[1] * 3. + q[1] * 1.6 * s, 14.4), (-c[0] * 8.4, -c[1] * 8.4, 5.4), .11, .11, 'schindel', 4)
        return [N]
    abschluss(M, netze, (.05, .25, .9))
    w = welt(55.691397, 12.591620, 0.)
    M.fertig(55.691397, 12.591620, 0., wikidata='Q12322060', name_lokal='Kastelsmøllen', sicht=3000, front=135., deckt=['kastellet-windmill', 'kastelsmollen'], grund=[w(*p) for p in kreisring((0, 0), 7., 10)])


if __name__ == '__main__':
    a = argumente()
    for w_ in (a[2].split(',') if len(a) > 2 else ['nyhavn_west', 'nyhavn_mitte', 'nyhavn_ost', 'nyhavn_schiffe', 'amalienborg', 'marmorkirche', 'gefion', 'st_albans', 'kastellmuehle']):
        globals()[w_](a[0], a[1])
