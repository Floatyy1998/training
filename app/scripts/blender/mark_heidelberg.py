# Heidelberg (Strecke philosophenweg): Schlossruine, Alte Brücke mit Brückentor, Heiliggeistkirche, Jesuitenkirche.
# Maße: Umrisse und Teilhöhen aus OpenStreetMap, Rest an Fotos abgegriffen (nur angesehen). Achsen je Bau in der ersten Zeile der Funktion.
# Aufruf: blender -b --factory-startup -P mark_heidelberg.py -- <Texturensammlung> <Ausgabeordner> [funktion,…]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall  # noqa: E402
from mark_bau import Figuren, docken, eckig, front, gebaelk, giebelfeld, welt  # noqa: E402
from mark_teile_nord import abschluss, brustwehr, eck8, flaechig, gauben, huelle, rechteck, satt, seiten, spitze, spitzfenster, strebe  # noqa: E402
from typ_kirchen import UNTEN, rund, tuer  # noqa: E402

ROT = (1.80, 1., .68)                                                                # Neckartäler Buntsandstein


def stoffe(M, hell=.17):
    M.foto('stein', 'sandstone_blocks_05', 2.4, einfarbig=True, hell=hell, farbe=ROT, schmutz=.45, var=.13, streifen=.4, patina=.12, moos=.1, dreck=(.07, .05, .04))
    M.foto('putz', 'plastered_wall', 2.5, einfarbig=True, streu=True, hell=.62, farbe=(1.05, 1., .90), schmutz=.35, var=.06, streifen=.35, dreck=(.26, .23, .18))
    M.foto('schiefer', 'roof_slates_02', 2.4, einfarbig=True, hell=.075, farbe=(.98, 1., 1.05), schmutz=.35, var=.15, patina=.15, streifen=.25)
    M.foto('dach', 'clay_roof_tiles_03', 2.6, einfarbig=True, hell=.115, farbe=(1.75, 1., .66), schmutz=.4, var=.17, streifen=.3, patina=.25, dreck=(.05, .04, .03))
    M.farbton('glas', (.020, .026, .034), rau=.08, glanz=1.)
    M.farbton('unter', (.12, .085, .06), rau=.85)
    M.farbton('dunkel', (.016, .013, .012), rau=.95)
    M.farbton('blei', (.17, .175, .18), rau=.6, var=.15, streifen=.4)
    M.farbton('weiss', (.60, .58, .53), rau=.5)
    M.farbton('laden', (.05, .03, .02), rau=.8)
    M.farbton('holz', (.075, .038, .022), rau=.7)
    M.farbton('gold', (.75, .53, .14), rau=.3)
    M.farbton('uhr', (.02, .024, .04), rau=.4)
    M.farbton('markise', (.42, .38, .30), rau=.85)


def haube(B, c, prof, mat='schiefer', n=(20, 12, 8), k=8):
    """Barocke Haube: Drehkörper mit k Kanten (k 0: rund)"""
    if k:
        B.eck(prof if B.st < 2 else prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else []), mat, c, n=k)
    else:
        B.N.dreh(prof if B.st < 2 else prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else []), mat, n=n[B.st], mitte=c, zu=False)


# ---------- Alte Brücke ----------
MX = .3                                                                              # Achse der Brücke im Modell
L0, L1 = -103., 101.5


def deck(y):
    """Lauffläche über dem Neckarspiegel: in der Mitte am höchsten"""
    t = y / 103.
    return 7.3 - (3.6 if y > 0 else .4) * abs(t) ** 1.8                            # im Norden höher als in Wirklichkeit: dort liegt das Gelände der Welt bei 113 m


def bruecke(B, G):
    N, st = B.N, B.st
    n, pf, H = 9, 3.4, 4.05
    feld = (L1 - L0 - pf) / n
    k = (10, 6, 3)[st]
    for i in range(n):
        ya, yb = L0 + pf / 2 + i * feld + pf / 2, L0 + pf / 2 + (i + 1) * feld - pf / 2
        m, w = (ya + yb) / 2, (yb - ya) / 2
        zk, zs = deck(m) - 1.55, .5 if 0 < i < n - 1 else .2
        h = zk - zs
        r = (w * w + h * h) / (2 * h)
        bog = [(m - w + 2 * w * j / k, zs + math.sqrt(max(0., r * r - (w - 2 * w * j / k) ** 2)) - (r - h)) for j in range(k + 1)]
        for (y0, z0), (y1, z1) in zip(bog, bog[1:]):
            N.flaeche([(MX + H, y0, z0), (MX + H, y1, z1), (MX + H, y1, deck(y1)), (MX + H, y0, deck(y0))], 'stein')
            N.flaeche([(MX - H, y1, z1), (MX - H, y0, z0), (MX - H, y0, deck(y0)), (MX - H, y1, deck(y1))], 'stein')
            N.flaeche([(MX - H, y0, z0), (MX - H, y1, z1), (MX + H, y1, z1), (MX + H, y0, z0)], 'stein')
            if st == 0:                                                             # Bogensteine stehen vor
                for s in (1, -1):
                    v, o = MX + s * (H + .14), .75
                    q = [(v, y0, z0), (v, y1, z1), (v, y1, z1 + o), (v, y0, z0 + o)]
                    N.flaeche(q if s > 0 else q[::-1], 'stein')
                    q = [(v, y0, z0 + o), (v, y1, z1 + o), (MX + s * H, y1, z1 + o), (MX + s * H, y0, z0 + o)]
                    N.flaeche(q if s > 0 else q[::-1], 'stein')
                    q = [(MX + s * H, y0, z0), (MX + s * H, y1, z1), (v, y1, z1), (v, y0, z0)]
                    N.flaeche(q if s > 0 else q[::-1], 'stein')
    for i in range(n + 1):                                                          # Pfeiler mit spitzen Vorköpfen und Hauben
        y = L0 + pf / 2 + i * feld
        a, b = max(L0, y - pf / 2), min(L1, y + pf / 2)
        for s in (1, -1):
            q = [(MX + s * H, a, -4.), (MX + s * H, b, -4.), (MX + s * H, b, deck(b)), (MX + s * H, a, deck(a))]
            N.flaeche(q if s > 0 else q[::-1], 'stein')
        for y_, s in ((a, -1), (b, 1)):
            q = [(MX - H, y_, -4.), (MX + H, y_, -4.), (MX + H, y_, 1.2), (MX - H, y_, 1.2)]
            N.flaeche(q[::-1] if s > 0 else q, 'stein')
        if 0 < i < n:
            platz = i in (3, 6)                                                     # breite Bastionen unter den Standbildern
            zt = deck(y) - (.0 if platz else 2.1)
            for s in (1, -1):
                v = 3.2 if platz else 2.6
                e = [(MX + s * H, a - .25), (MX + s * (H + v * .45), a - .25), (MX + s * (H + v), y), (MX + s * (H + v * .45), b + .25), (MX + s * H, b + .25)]
                for p, q in zip(e, e[1:]):
                    f = [(*p, -4.), (*q, -4.), (*q, zt), (*p, zt)]
                    N.flaeche(f if s > 0 else f[::-1], 'stein')
                    if not platz:
                        t = (MX + s * H, y, zt + 1.5)
                        N.flaeche([(*p, zt), (*q, zt), t] if s > 0 else [(*q, zt), (*p, zt), t], 'stein')
                if platz:
                    f = [(*p, zt) for p in e]
                    N.flaeche(f if s > 0 else f[::-1], 'stein')
    m = (26, 12, 6)[st]
    ys = [L0 + (L1 - L0) * i / m for i in range(m + 1)]
    for y0, y1 in zip(ys, ys[1:]):                                                  # Fahrbahn und Brüstung
        z0, z1 = deck(y0), deck(y1)
        N.flaeche([(MX - 3.6, y0, z0 + .1), (MX + 3.6, y0, z0 + .1), (MX + 3.6, y1, z1 + .1), (MX - 3.6, y1, z1 + .1)], 'pflaster')
        for s in (1, -1):
            for u, f in ((H + .08, 1), (3.6, -1)):
                q = [(MX + s * u, y0, z0 - (.35 if f > 0 else 0)), (MX + s * u, y1, z1 - (.35 if f > 0 else 0)), (MX + s * u, y1, z1 + 1.1), (MX + s * u, y0, z0 + 1.1)]
                N.flaeche(q if s * f > 0 else q[::-1], 'stein')
            q = [(MX + s * 3.52, y0, z0 + 1.1), (MX + s * (H + .16), y0, z0 + 1.1), (MX + s * (H + .16), y1, z1 + 1.1), (MX + s * 3.52, y1, z1 + 1.1)]
            N.flaeche(q if s > 0 else q[::-1], 'stein')
            if st == 0:
                q = [(MX + s * (H + .16), y0, z0 + .92), (MX + s * (H + .16), y1, z1 + .92), (MX + s * (H + .16), y1, z1 + 1.1), (MX + s * (H + .16), y0, z0 + 1.1)]
                N.flaeche(q if s > 0 else q[::-1], 'stein')
    if st < 2:                                                                      # Karl Theodor (Süden) und Minerva (Norden) auf hohen Sockeln
        for i, s in ((6, -1), (3, 1)):
            y = L0 + pf / 2 + i * feld
            x, z = MX + s * (H + 1.25), deck(y)
            N.quader(x - 1.25, y - 1.25, z - .1, x + 1.25, y + 1.25, z + .7, 'stein', ohne='u')
            N.quader(x - .85, y - .85, z + .7, x + .85, y + .85, z + 3.3, 'stein', ohne='u')
            N.quader(x - 1.1, y - 1.1, z + 3.3, x + 1.1, y + 1.1, z + 3.6, 'stein')
            G.figur(x, y, z + 3.6, 2.9, -90 * s)
            for d in (-1.75, 1.75):
                N.quader(x - .5, y + d - .5, z - .1, x + .5, y + d + .5, z + 1.1, 'stein', ohne='u')
                G.figur(x, y + d, z + 1.1, 1.7, -90 * s + d * 12, 1.3)


def brueckentor(B, z):
    """Zwei weiße Rundtürme mit welschen Hauben, dazwischen der Torbau; Mitte (.65, 110), 3 m weiter landeinwärts als auf der Karte: die Strecke kürzt an dieser Ecke ab, Durchfahrt entlang y; z: Straßenhöhe"""
    N, st = B.N, B.st
    cx, cy = .65, 110.
    n = (24, 14, 8)[st]
    for s in (-1, 1):
        c = (cx + s * 5.35, cy)
        N.dreh([(3.05, -4.), (3.05, z + 1.2), (2.85, z + 1.4), (2.85, z + 16.6)] if st == 0 else [(2.9, -4.), (2.85, z + 16.6)], 'putz', n=n, mitte=c, zu=False)
        if st < 2:
            for zz in (z + 6.6, z + 11.6, z + 16.3):
                N.dreh([(2.84, zz - .2), (3.08, zz), (3.08, zz + .22), (2.84, zz + .34)], 'stein', n=n, mitte=c, zu=False)
            for zz, h in ((z + 3., 1.5), (z + 8.3, 1.6), (z + 13., 1.7)):            # Fenster mit Sandsteinrahmen nach vier Seiten
                for w in range(4):
                    t = math.pi / 4 + math.pi / 2 * w
                    e, f = math.cos(t), math.sin(t)
                    P = lambda u, zz_, v: (c[0] + e * v - f * u, c[1] + f * v + e * u, zz_)
                    N.flaeche([P(-.62, zz - .2, 2.9), P(.62, zz - .2, 2.9), P(.62, zz + h + .2, 2.9), P(-.62, zz + h + .2, 2.9)], 'stein')
                    N.flaeche([P(-.42, zz, 2.94), P(.42, zz, 2.94), P(.42, zz + h, 2.94), P(-.42, zz + h, 2.94)], 'glas')
        haube(B, c, [(3.35, z + 16.5), (3.3, z + 16.8), (3.15, z + 18.2), (2.6, z + 19.8), (1.6, z + 21.1), (1.15, z + 21.9), (1.05, z + 22.5)], k=0)
        haube(B, c, [(.95, z + 22.4), (.95, z + 24.2), (1.3, z + 24.3), (1.1, z + 25.1), (.35, z + 26.), (.12, z + 27.4), (0, z + 28.)], k=0, n=(12, 8, 5))
        if st == 0:
            for w in range(6):
                t = math.pi / 3 * w
                P = lambda u, zz_: (c[0] + math.cos(t) * .97 - math.sin(t) * u, c[1] + math.sin(t) * .97 + math.cos(t) * u, zz_)
                N.flaeche([P(-.24, z + 22.7), P(.24, z + 22.7), P(.24, z + 24.), P(-.24, z + 24.)], 'dunkel')
            N.dreh([(0, z + 27.8), (.2, z + 28.), (0, z + 28.25)], 'gold', n=6, mitte=c, zu=False)
    # Torbau zwischen den Türmen: Durchfahrt 4,4 m breit, darüber zwei Geschosse und Walmdach
    x0, x1, y0, y1 = cx - 3.3, cx + 3.3, cy - 2.6, cy + 2.6
    loch = dict(u=3.3, z=-4., b=4.4, h=z + 3.1 + 4., bogen='rund', fuell=None, tief=y1 - y0, gewaende='stein', rahmen=.5, fein=(7, 4, 2)[st])
    fe = [eckig(1.6, z + 7.2, .9, 1.4), eckig(5., z + 7.2, .9, 1.4)] if st == 0 else []
    N.wand((x0, y0), (x1, y0), -4., z + 10.4, 'putz', [loch] + [], laibung='stein', fein=(7, 4, 2)[st])
    N.wand((x1, y1), (x0, y1), -4., z + 10.4, 'putz', [{**loch, 'tief': .02}], laibung='stein', fein=(7, 4, 2)[st])
    for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))):
        P = B.lage(a, b)
        if st < 2:
            for f in fe or [eckig(1.6, z + 7.2, .9, 1.4), eckig(5., z + 7.2, .9, 1.4)]:
                u, zz = f['u'], f['z']
                N.flaeche([P(u - .65, zz - .2, .05), P(u + .65, zz - .2, .05), P(u + .65, zz + 1.6, .05), P(u - .65, zz + 1.6, .05)], 'stein')
                N.flaeche([P(u - .45, zz, .09), P(u + .45, zz, .09), P(u + .45, zz + 1.4, .09), P(u - .45, zz + 1.4, .09)], 'glas')
            B.kasten(a, b, 0, 6.6, z + 5.9, z + 6.3, 0, .3, 'stein')
            N.flaeche([P(3.3 + .75 * math.cos(t), z + 7.9 + .75 * math.sin(t), .08) for t in [math.pi / 6 * i for i in range(12)]], 'stein')   # Medaillon des Kurfürsten
    satt(B, (x0 - .5, cy), (x1 + .5, cy), 2.6, z + 10.4, z + 13.6, ue=.35, og=0, mat='schiefer')


def alte_bruecke(lib, aus):
    """y nach Süden (nord 178), z = 0 Neckarspiegel, 105,5 m; das Tor steht am Altstadtufer (+y)"""
    M = Mal('old-bridge', lib, aus, name='Alte Brücke', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, .20)
    M.foto('pflaster', 'cobblestone_floor_08', 2.2, einfarbig=True, hell=.15, farbe=(1.10, 1., .88), schmutz=.3, var=.1, kaefig=.03)
    G = Figuren(M, 'stein', (420, 110, 0))

    def netze(st):
        B = huelle(M, 'bruecke', st)
        bruecke(B, G)
        brueckentor(B, deck(L1))
        z = deck(L1) + .1
        B.N.flaeche([(MX - 3.6, L1, z), (MX + 3.6, L1, z), (3.6, 113.4, z), (-2.2, 113.4, z)], 'pflaster')
        return [B.N, G.netz(st)]
    abschluss(M, netze)
    w = welt(49.414284, 8.709551, 178.)
    prof = [[y, round(deck(y), 2)] for y in (-103, -85, -65, -45, -20, 0, 20, 45, 65, 85, 101.5, 113)]
    prof[-1][1] = prof[-2][1]
    ebn = [dict(ring=[w(*p) for p in rechteck(-9, 102.5, 14, 113.5)], hoehe=round(105.5 + deck(L1), 2), rand=2., saum=14.), dict(ring=[w(*p) for p in rechteck(-7, -112, 7, -104)], hoehe=round(105.5 + deck(L0), 2), rand=2., saum=26.)]
    M.fertig(49.414284, 8.709551, 178., name_lokal='Alte Brücke', wikidata='Q435416', sicht=5000, hoehe=105.5, deckt=['old-bridge', 'heidelberg-bridge-monkey'],
             grund=[w(*p) for p in ((-6.2, -104), (6.2, -104), (6.2, 99), (10.8, 99), (10.8, 114), (-9.4, 114), (-9.4, 99), (-6.2, 99))], eben=ebn,
             eigen=[[w(*p) for p in rechteck(-4., -103, 4., 101.5)]], bahn=dict(linie=[[*w(0., y), round(105.5 + deck(y) + .04, 2)] for y in (-103, -85, -65, -45, -20, 0, 20, 45, 65, 85, 98)] + [[*w(0., y), round(105.5 + deck(L1) + .02, 2)] for y in (101.5, 108)], breite=4.6, anlauf=16), deck=dict(r=112, h=7.3, profil=prof), enge=[dict(a=w(.65, 106.), b=w(.65, 114.), frei=1.95, hoch=4.9)])


# ---------- Heiliggeistkirche ----------
def heiliggeist(B):
    N, st = B.N, B.st
    X, H, F = 11., 19.5, 35.
    # Halle mit Strebepfeilern, hohe Maßwerkfenster, Chor mit fünf Seiten im Osten (+y)
    chor = [(X, 23.), (8.8, 29.2), (3.9, 32.4), (-3.6, 32.4), (-8.4, 29.2), (-X, 23.)]
    teile = [((X, -22.), (X, 23.), 9)] + [(a, b, 1) for a, b in zip(chor, chor[1:])] + [((-X, 23.), (-X, -22.), 9)]
    for a, b, n in teile:
        L = math.dist(a, b)
        B.wand(a, b, H, 'stein', [spitzfenster(L * (i + .5) / n, 5.4, min(2.5, L * .44), 8.8) for i in range(n)])
        for i in range(n + (n > 1)):
            if n > 1 or True:
                strebe(B, a, b, min(max(L * i / n, .45), L - .45), H - 1.6, 1.5, 1.)
        if n > 1 and st < 2:                                                        # Verkaufsbuden zwischen den Pfeilern
            for i in range(n):
                u0, u1 = L * i / n + .55, L * (i + 1) / n - .55
                B.kasten(a, b, u0, u1, UNTEN, 2.7, 0, 1.9, 'laden', ohne='u', fase=.9)
                P = B.lage(a, b)
                N.flaeche([P(u0 + .15, .9, 1.94), P(u1 - .15, .9, 1.94), P(u1 - .15, 2.4, 1.94), P(u0 + .15, 2.4, 1.94)], 'dunkel')
                N.flaeche([P(u0, 2.35, 2.9), P(u1, 2.35, 2.9), P(u1, 2.8, 1.85), P(u0, 2.8, 1.85)], 'markise')
                N.flaeche([P(u1, 2.33, 2.9), P(u0, 2.33, 2.9), P(u0, 2.78, 1.85), P(u1, 2.78, 1.85)], 'markise')
    B.wand((-X, -22.), (-5.6, -22.), H + .5, 'stein'), B.wand((5.6, -22.), (X, -22.), H + .5, 'stein')
    um = [(-X, -22.), (X, -22.)] + chor
    B.gesims([(X, -22.)] + chor + [(-X, -22.)], H, v=.45, h=.6, zu=False)
    # Mansarddach: steil bis 27 m, darüber flacher, am Chor abgewalmt
    def ring(d, z):
        return [(x * (X - d) / X, (-22. + d * .25) if y < 0 else 23. + (y - 23.) * (1 - d / 10.) - d * .55, z) for x, y in um]
    r0, r1, r2 = ring(-.5, H + .3), ring(3.4, 27.6), ring(10.4, F)
    for a, b in ((r0, r1), (r1, r2)):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            q = [a[i], a[j], b[j], b[i]]
            N.schraeg(q, 'schiefer')
    N.flaeche(r2, 'schiefer')
    if st < 2:                                                                      # Gaubenreihen in der steilen Fläche
        for s in (1, -1):
            for reihe, (z, v, n) in enumerate(((H + 2.2, 1.0, 8), (28.3, 4.2, 5))):
                for i in range(n):
                    y = -18. + 38. * (i + .5) / n
                    a, b = ((s * (X - v), y - s * .7), (s * (X - v), y + s * .7))
                    P, f = B.lage(a, b), N.flaeche
                    f([P(0, z), P(1.4, z), P(1.4, z + 1.7), P(0, z + 1.7)], 'laden')
                    f([P(.2, z + .3, .03), P(1.2, z + .3, .03), P(1.2, z + 1.5, .03), P(.2, z + 1.5, .03)], 'glas')
                    t = 1.6 if reihe == 0 else 3.6
                    f([P(0, z, -t), P(0, z), P(0, z + 1.7), P(0, z + 1.7, -t)], 'laden'), f([P(1.4, z), P(1.4, z, -t), P(1.4, z + 1.7, -t), P(1.4, z + 1.7)], 'laden')
                    f([P(-.15, z + 1.65, .2), P(1.55, z + 1.65, .2), P(1.55, z + 2.3, -t), P(-.15, z + 2.3, -t)], 'schiefer')
    # Westturm: quadratisch, darüber Achteck und barocke Haube
    c, r = (0., -27.4), 5.6
    q = rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
    zq = 38.5
    for i, (a, b) in enumerate(seiten(q)):
        ls = [spitzfenster(r, 27.6, 2.6, 6.2, fuell='dunkel', lamellen='blei', schritt=.5, masswerk=None, eisen=None)]
        if i == 0:
            ls = [tuer(r, 2.4, 3.4, 'spitz', rahmen=.7, tief=1.1), spitzfenster(r, 9.4, 3., 7.)] + ls
        elif i != 2:
            ls = [spitzfenster(r, 10., 1.8, 5.4)] + ls
        B.wand(a, b, zq, 'stein', ls)
        for u in (.65, 2 * r - .65):
            strebe(B, a, b, u, 31., 1.4, 1.3)
    for z in (8.4, 19.6, 25.8):
        B.gesims(q, z, v=.3, h=.45)
    gebaelk(B, q, zq - .6, 1.1, .6, zahn=False)
    brustwehr(B, [(x * 1.03 + 0, c[1] + (y - c[1]) * 1.03) for x, y in q], zq + .5, 1.1, .3)
    flaechig(B, q, zq + .5, 'blei')
    ro = 4.4
    B.eck([(ro, zq + .5), (ro, 48.6)], 'stein', c)
    if st < 2:
        rr = B.ringn(ro, c)
        for i in range(8):
            a, b = rr[i], rr[(i + 1) % 8]
            L, P = math.dist(a, b), B.lage(a, b)
            N.flaeche([P(L / 2 - .95, zq + 2.2, .04), P(L / 2 + .95, zq + 2.2, .04), P(L / 2 + .95, 45.4, .04), P(L / 2 + .55, 46.1, .04), P(L / 2, 46.4, .04), P(L / 2 - .55, 46.1, .04), P(L / 2 - .95, 45.4, .04)], 'dunkel')
            B.kasten(a, b, 0, .35, zq + .6, 48., 0, .2, 'stein', ohne='uo'), B.kasten(a, b, L - .35, L, zq + .6, 48., 0, .2, 'stein', ohne='uo')
            if i % 2 == 0:
                B.uhr(a, b, L / 2, 47.4, .85)
    haube(B, c, [(ro + .1, 48.2), (ro + .6, 48.7), (ro + .55, 49.2), (ro + .5, 51.), (4.2, 54.), (3.0, 57.), (2.2, 58.6), (2.0, 59.6)])
    haube(B, c, [(2.0, 59.5), (1.9, 64.2), (2.4, 64.5), (2.3, 66.), (1.5, 68.2), (.85, 69.4), (.75, 72.4), (1.0, 72.6), (.35, 75.), (.1, 79.5), (0, 80.)])
    if st < 2:
        rr = B.ringn(1.96, c)
        for i in range(8):
            a, b = rr[i], rr[(i + 1) % 8]
            L, P = math.dist(a, b), B.lage(a, b)
            N.flaeche([P(L * .22, 60.2, .03), P(L * .78, 60.2, .03), P(L * .78, 63.2, .03), P(L / 2, 63.8, .03), P(L * .22, 63.2, .03)], 'dunkel')
    B.kreuz(c[0], c[1], 80., 2., 'gold', .35)


def heiliggeistkirche(lib, aus):
    """x Süd, y Ost (nord 86): Turm im Westen (-y), der Marktplatz liegt im Osten und Süden"""
    M = Mal('church-of-the-holy-spirit-heidelberg', lib, aus, name='Heiliggeistkirche', gross=1.6, orm=True, atlas=(2048, 1024, 512))
    stoffe(M, .18)

    def netze(st):
        B = huelle(M, 'geist', st, hoch=.9)
        heiliggeist(B)
        return [B.N]
    abschluss(M, netze)
    w = welt(49.412104, 8.709661, 86.)
    M.fertig(49.412104, 8.709661, 86., wikidata='Q574702', hoehe=120.1, sicht=5000, front=266., deckt=['church-of-the-holy-spirit-heidelberg'], grund=[w(*p) for p in rechteck(-15, -34.5, 14.5, 35)])


# ---------- Jesuitenkirche ----------
def jesuitenkirche(lib, aus):
    """y Nord (nord 357): Barockfassade im Norden (+y), Turm hinter dem Chor im Süden (-y)"""
    M = Mal('jesuitenkirche-heidelberg', lib, aus, name='Jesuitenkirche', gross=1.6, orm=True, atlas=(1024, 1024, 512))
    stoffe(M, .20)

    def netze(st):
        B = huelle(M, 'jesu', st, hoch=1.)
        N = B.N
        X, H, F, Y = 14.6, 17.6, 30.5, 31.
        fe = lambda i, u: rund(u, 5., 2.4, 7.2, rahmen=.35)
        chor = [(-X, -21.), (-11.4, -28.4), (-4.6, -32.), (4.6, -32.), (11.4, -28.4), (X, -21.)]
        for a, b, n in (((X, -21.), (X, Y), 8), ((-X, Y), (-X, -21.), 8), *((a, b, 1) for a, b in zip(chor, chor[1:]))):
            front(B, a, b, None, H, 'stein', n, fe if n > 1 else (lambda i, u: rund(u, 5., 2., 7.2, rahmen=.35)), pfeiler=1.1, vor=.3, boden=True, ez=H - 1., offen=True)
        gebaelk(B, [(X, Y)] [:0] + [(-X, Y)] + chor + [(X, Y)], H - 1., 1.5, .7, zu=False, zahn=False)
        satt(B, (0, -22.), (0, Y - .4), X, H + .4, F, ue=.5, og=0)
        for a, b in zip(chor, chor[1:]):
            N.schraeg([(a[0] * 1.04, a[1] - .4, H + .4), (b[0] * 1.04, b[1] - .4, H + .4), (0, -21.8, F)], 'dach')
        gauben(B, (0, -20.), (0, 28.), X, H + .4, F, 5, wo=.3, mat='laden')
        # Fassade: zwei Geschosse mit Wandpfeilern, Voluten und Dreiecksgiebel
        a, b = (X + .6, Y), (-X - .6, Y)
        L = math.dist(a, b)
        us = [L * t for t in (.03, .21, .37, .63, .79, .97)]
        ls = [tuer(L / 2, 3., 4.6, rahmen=.5), rund(L / 2, 9.8, 2.7, 3.6)] + [rund(L * t, 8.4, 1.8, 3.) for t in (.12, .29, .71, .88)]
        if st < 2:
            ls += [tuer(L * t, 1.9, 3.2, rahmen=.4) for t in (.12, .88)]
        B.wand(a, b, H, 'stein', ls if st < 2 else ls[:2])
        for u in us:
            B.kasten(a, b, max(0, u - .75), min(L, u + .75), 1., H - 1., 0, .45, 'stein', ohne='uo')
        gebaelk(B, [a, b], H - 1., 1.8, .9, zu=False)
        P = B.lage(a, b)
        zo = 27.2
        N.wand((L * .24 * -1 + a[0], Y), (L * .24 + b[0], Y), H + .8, zo, 'stein', [rund(L * .26, 20.2, 2.6, 3.4)] if st < 2 else [], fein=B.fein)
        for s in (-1, 1):                                                          # Voluten
            vo = [(L * .26, H + .8), (L * .47, H + .8), (L * .46, H + 2.2), (L * .40, H + 2.8), (L * .32, H + 4.4), (L * .28, H + 7.), (L * .26, H + 8.)]
            f = [P(L / 2 + s * u, z) for u, z in vo]
            N.flaeche(f if s > 0 else f[::-1], 'stein')
            f = [P(L / 2 + s * u, z, -.6) for u, z in vo]
            N.flaeche(f[::-1] if s > 0 else f, 'stein')
            for (u0, z0), (u1, z1) in zip(vo[1:], vo[2:]):
                f = [P(L / 2 + s * u0, z0, 0), P(L / 2 + s * u0, z0, -.6), P(L / 2 + s * u1, z1, -.6), P(L / 2 + s * u1, z1, 0)]
                N.flaeche(f if s > 0 else f[::-1], 'stein')
            B.kasten(a, b, L / 2 + s * L * .22 - .7, L / 2 + s * L * .22 + .7, H + .8, zo - .8, 0, .4, 'stein', ohne='uo')
        q = [(a[0] - L * .24, Y), (b[0] + L * .24, Y)]
        gebaelk(B, q, zo - .8, 1.3, .7, zu=False, zahn=False)
        N.wand((q[1][0], Y - .6), (q[0][0], Y - .6), H + .8, zo, 'stein', plan=-1)
        giebelfeld(B, q[0], q[1], zo + .5, 4.6)
        # Turm: Neubarock, drei Geschosse, Haube mit Laterne
        c, r = (-.4, -34.6), 4.3
        t = rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r)
        for i, (p, s) in enumerate(seiten(t)):
            B.wand(p, s, 45., 'stein', [rund(r, 9., 1.5, 3.), rund(r, 22., 1.5, 3.2), rund(r, 36.4, 2.2, 4.4, 'dunkel', lamellen='blei', schritt=.5)] if st < 2 else [])
            for u in (.7, 2 * r - .7):
                B.kasten(p, s, u - .7, u + .7, 1., 44., 0, .3, 'stein', ohne='uo')
        for z in (18.6, 32.8):
            B.gesims(t, z, v=.45, h=.7)
        gebaelk(B, t, 44., 1.6, .8, zahn=False)
        flaechig(B, t, 45.55, 'blei')
        B.eck([(3.7, 45.5), (3.7, 52.)], 'stein', c)
        if st < 2:
            rr = B.ringn(3.7, c)
            for i in range(0, 8, 2):
                B.uhr(rr[i], rr[(i + 1) % 8], math.dist(rr[i], rr[(i + 1) % 8]) / 2, 49., 1.1)
        haube(B, c, [(3.7, 51.8), (4.3, 52.2), (4.2, 53.4), (3.9, 56.), (2.8, 59.), (1.9, 60.6), (1.7, 61.6)])
        haube(B, c, [(1.6, 61.4), (1.6, 65.4), (2.1, 65.7), (1.7, 67.4), (.7, 69.4), (.25, 71.), (.08, 76.), (0, 76.4)])
        B.kreuz(c[0], c[1], 76.4, 1.8, 'gold', .3)
        return [N]
    abschluss(M, netze)
    w = welt(49.410818, 8.707705, 357.)
    M.fertig(49.410818, 8.707705, 357., wikidata='Q884093', hoehe=123.2, sicht=4500, front=357., deckt=['jesuitenkirche-heidelberg'], grund=[w(*p) for p in rechteck(-16.5, -39.5, 16.5, 33)])


# ---------- Schloss ----------
def bruch(B, a, b, z, h, mat='stein', d=1.6, saat=3, weite=3.2):
    """Abgebrochene Mauerkrone: ungleich hohe Stücke, schräg abgewittert"""
    if B.st == 2:
        return
    r = zufall(saat)
    L = math.dist(a, b)
    n = max(1, round(L / (weite if B.st == 0 else weite * 2)))
    P, f = B.lage(a, b), B.N.flaeche
    hs = [h * float(r.uniform(.0, 1.)) ** 1.5 + .05 for _ in range(n + 1)]
    for i in range(n):
        u0, u1, z0, z1 = L * i / n, L * (i + 1) / n, z + hs[i], z + hs[i + 1]
        f([P(u0, z - .1), P(u1, z - .1), P(u1, z1), P(u0, z0)], mat)
        f([P(u1, z - .1, -d), P(u0, z - .1, -d), P(u0, z0, -d), P(u1, z1, -d)], mat)
        f([P(u0, z0), P(u1, z1), P(u1, z1, -d), P(u0, z0, -d)], mat)


def ruinenwand(B, a, b, z0, z1, n, reihen, d=1.6, krone_=2.5, saat=3, breite=1.7):
    """Freistehende Mauer mit leeren Fensterhöhlen, von beiden Seiten sichtbar"""
    L = math.dist(a, b)
    ls = [dict(u=L * (i + .5) / n, z=z, b=breite, h=h, bogen='recht', fuell=None, tief=d, gewaende='stein' if B.st == 0 else None, rahmen=.25) for i in range(n) for z, h in reihen] if B.st < 2 else []
    P = B.lage(a, b)
    if B.st == 1:                                                                   # mittlere Stufe: Höhlen nur aufgemalt
        B.N.wand(a, b, z0, z1, 'stein'), B.N.wand(P(L, 0, -d)[:2], P(0, 0, -d)[:2], z0, z1, 'stein')
        for l in ls:
            for v, s in ((.05, 1), (-d - .05, -1)):
                q = [P(l['u'] + x * l['b'] / 2, l['z'] + y * l['h'], v) for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
                B.N.flaeche(q[::s], 'dunkel')
    else:
        B.N.wand(a, b, z0, z1, 'stein', ls, tiefe=d, fein=2)
        B.N.wand(P(L, 0, -d)[:2], P(0, 0, -d)[:2], z0, z1, 'stein', [{**l, 'u': L - l['u'], 'tief': .02, 'gewaende': None} for l in ls], fein=2)
    for u, s in ((0., 1), (L, -1)):
        q = [P(u, z0, -d), P(u, z0), P(u, z1), P(u, z1, -d)]
        B.N.flaeche(q if s > 0 else q[::-1], 'stein')
    B.N.flaeche([P(0, z1), P(L, z1), P(L, z1, -d), P(0, z1, -d)], 'stein')
    bruch(B, a, b, z1, krone_, 'stein', d, saat)


def rundruine(B, c, r, z0, z1, w0, w1, reihen=(), d=2.2, n=None, krone_=2.5, saat=5, dach=None):
    """Runder Turm oder ein stehen gebliebenes Stück davon zwischen den Winkeln w0 und w1 (Grad, 0 = Ost)"""
    n = n or (18, 10, 7)[B.st]
    voll = w1 - w0 >= 360
    p = [(c[0] + r * math.cos(math.radians(w0 + (w1 - w0) * i / n)), c[1] + r * math.sin(math.radians(w0 + (w1 - w0) * i / n))) for i in range(n + 1)]
    q = [(c[0] + (x - c[0]) * (1 - d / r), c[1] + (y - c[1]) * (1 - d / r)) for x, y in p]
    f = B.N.flaeche
    for i in range(n):
        a, b = p[i], p[i + 1]
        L, P = math.dist(a, b), B.lage(a, b)
        f([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'stein')
        f([(*q[i + 1], z0), (*q[i], z0), (*q[i], z1), (*q[i + 1], z1)], 'stein')
        f([(*a, z1), (*b, z1), (*q[i + 1], z1), (*q[i], z1)], 'stein')
        if B.st < 2 and i % 2 == 1:
            for z, h, w in reihen:
                f([P(L / 2 - w / 2, z, .05), P(L / 2 + w / 2, z, .05), P(L / 2 + w / 2, z + h, .05), P(L / 2 - w / 2, z + h, .05)], 'dunkel')
                f([P(L / 2 + w / 2, z, -d - .05), P(L / 2 - w / 2, z, -d - .05), P(L / 2 - w / 2, z + h, -d - .05), P(L / 2 + w / 2, z + h, -d - .05)], 'dunkel')
        if krone_ and dach is None:
            bruch(B, a, b, z1, krone_, 'stein', d * .7, saat + i, 4.)
    if not voll:
        f([(*q[0], z0), (*p[0], z0), (*p[0], z1), (*q[0], z1)], 'stein')
        f([(*p[-1], z0), (*q[-1], z0), (*q[-1], z1), (*p[-1], z1)], 'stein')
    return p


def dreieckgiebel(B, P, u, w, z, h, t=1.2, mat='stein'):
    """Zwerchhaus: geschweifter Renaissancegiebel über der Traufe"""
    f = B.N.flaeche
    um = [(-w, 0), (w, 0), (w, h * .30), (w * .72, h * .36), (w * .66, h * .60), (w * .40, h * .68), (w * .34, h * .84), (0, h), (-w * .34, h * .84), (-w * .40, h * .68), (-w * .66, h * .60), (-w * .72, h * .36), (-w, h * .30)]
    if B.st == 2:
        um = [(-w, 0), (w, 0), (w, h * .3), (0, h), (-w, h * .3)]
    f([P(u + x, z + y, .1) for x, y in um], mat)
    f([P(u + x, z + y, -t) for x, y in um[::-1]], mat)
    for (x0, y0), (x1, y1) in zip(um[1:], um[2:] + um[:1]):
        f([P(u + x0, z + y0, .1), P(u + x0, z + y0, -t), P(u + x1, z + y1, -t), P(u + x1, z + y1, .1)], mat)
    if B.st < 2:
        for x, y, b, hh in ((-w * .42, h * .08, w * .4, h * .2), (w * .42, h * .08, w * .4, h * .2), (0, h * .42, w * .42, h * .17)):
            f([P(u + x - b / 2, z + y, .14), P(u + x + b / 2, z + y, .14), P(u + x + b / 2, z + y + hh, .14), P(u + x - b / 2, z + y + hh, .14)], 'glas')


def schloss(B, G):
    N, st = B.N, B.st

    def gedreht(c, w, bau):
        """bau() steht um den Nullpunkt, wird um w Grad gedreht und nach c geschoben"""
        m = N.marke()
        bau()
        N.drehe(w, ab=m), N.schiebe(c[0], c[1], 0., ab=m)
    paar = lambda u, z, h, b=1.5: eckig(u, z, b, h, rahmen=.26, sprosse='stein')

    # Friedrichsbau: vier Geschosse, reiche Fensterachsen, je zwei Zwerchgiebel, rotes Dach
    def friedrich():
        l, t, H, F = 15., 7.6, 20.5, 32.
        for i, (a, b) in enumerate(seiten(rechteck(-l, -t, l, t))):
            L = math.dist(a, b)
            n = 8 if i in (0, 2) else 3
            B.wand(a, b, H, 'stein', [paar(L * (k + .5) / n, z, h, 1.7) for k in range(n) for z, h in ((2., 2.7), (6.8, 2.9), (11.6, 2.9), (16.2, 2.6))] if st == 0 or (st == 1 and i == 2) else (), z0=-22. if i == 2 else -3., sockel=False)
            P = B.lage(a, b)
            if st == 0:
                for z in (5.4, 10.2, 15.0):
                    B.kasten(a, b, 0, L, z, z + .5, 0, .35, 'stein')
                for k in range(n + 1):
                    B.kasten(a, b, max(0, L * k / n - .38), min(L, L * k / n + .38), .4, H, 0, .28, 'stein', ohne='uo')
            if i in (0, 2):
                for u in (L * .25, L * .75):
                    dreieckgiebel(B, P, u, 4.3, H, 11.6, 3.)
            if i == 0 and st == 0:                                                  # Ahnenreihe der Hofseite
                for k in range(1, n):
                    for z in (6.4, 11.2):
                        x, y, _ = P(L * k / n, 0, .5)
                        G.append((x, y, z, 2.5))
        B.gesims(rechteck(-l, -t, l, t), H, v=.5, h=.6)
        satt(B, (-l, 0), (l, 0), t, H + .3, F, ue=.4, og=0, walm=(4., 4.))
        for s in (-1, 1):
            for x in (-l / 2, l / 2):                                              # Querdächer hinter den Giebeln
                satt(B, (x, s * (t - .2)), (x, 0), 3.6, H + 3., H + 10.6, ue=0, og=0)
    gedreht((-7.4, 64.4), 26.2, friedrich)
    # Altan davor: hohe Terrasse über dem Zeughaus, Brüstung, zwei Erker
    al = [(4., 75.5), (5.6, 86.), (-2.2, 94.), (-30., 80.5), (-26., 69.5)]
    for a, b in zip(al, al[1:]):
        L = math.dist(a, b)
        B.wand(a, b, .2, 'stein', [rund(L * (k + .5) / 5, -9., 1.8, 2.4, 'dunkel', rahmen=.3) for k in range(5)] if L > 24 and st < 2 else (), z0=-30., sockel=False)
    brustwehr(B, al, .2, 1.1, .5, zu=False)
    N.flaeche([(x, y, .2) for x, y in al], 'stein')

    # Gläserner Saalbau zwischen Friedrichsbau und Glockenturm: Ruine
    ruinenwand(B, (34., 88.), (4., 75.5), -20., 19., 7, ((-3., 2.2), (3., 2.4), (8.6, 2.6), (13.8, 2.6)), 1.6, 3., 11)
    ruinenwand(B, (11.3, 67.4), (23.5, 72.4), -2., 15., 3, ((2.5, 3.), (8., 3.)), 1.2, 2., 12)
    # Glockenturm: rund, oben achteckiger Aufsatz, offen
    c = (29.8, 94.5)
    rundruine(B, c, 8.2, -26., 14., 0, 360, ((-6., 1.8, .8), (3., 2.2, 1.1), (9., 2.2, 1.1)), 1.6, None, 0., 5)
    q = B.ringn(7.4, c)
    for i in range(8):
        ruinenwand(B, q[i], q[(i + 1) % 8], 13.9, 33., 1, ((16.4, 5.2), (25., 5.4)), 1., 2.6, 21 + i, 2.3)
    B.gesims(q, 23.4, v=.35, h=.6)
    # Ottheinrichsbau: berühmte Hoffassade (Westen), Außenwand (Osten), leer dazwischen
    ruinenwand(B, (24.4, 71.2), (42.6, 34.6), -3., 19.4, 10, ((2., 3.), (7.8, 3.2), (13.8, 3.2)), 1.5, .8, 31)
    ruinenwand(B, (59.6, 52.2), (43.4, 80.8), -20., 19.4, 8, ((2., 3.), (7.8, 3.), (13.8, 3.)), 1.5, 2.6, 32)
    ruinenwand(B, (43.4, 80.8), (24.4, 71.2), -14., 17., 4, ((7.8, 3.), (13., 2.6)), 1.4, 2.6, 33)
    ruinenwand(B, (42.6, 34.6), (60.5, 38.4), -10., 17., 4, ((2., 3.), (7.8, 3.), (13., 2.6)), 1.4, 2.6, 34)
    # Apothekerturm und Krautturm (gesprengt: die Schale steht nach innen offen)
    rundruine(B, (66.6, 45.4), 9.8, -22., 22., 0, 360, ((3., 2.4, 1.3), (10., 2.6, 1.4), (16., 2.4, 1.4)), 1.6, None, 2.2, 41)
    rundruine(B, (68., -10.), 12.6, -16., 21., 20, 290, ((2., 2., 1.), (12., 2., 1.)), 4.2, None, 3., 51)
    if st < 2:                                                                      # abgesprengtes Stück des Krautturms im Graben
        m = N.marke()
        rundruine(B, (0., 0.), 12.4, -12., 8., 290, 365, (), 4.2, (6, 4, 2)[st], 3., 55)
        N.schiebe(75., -17., 0., ab=m)
    # Englischer Bau: zwei hohe Fensterwände, dazwischen Himmel
    ruinenwand(B, (-47.6, 64.4), (-71., 50.2), -26., 17.5, 9, ((-8., 2.6), (-1., 3.2), (6., 4.2), (12.6, 3.)), 1.7, 1.5, 61, 1.5)
    ruinenwand(B, (-69.4, 38.), (-34.2, 45.2), -8., 21., 11, ((1., 3.2), (7.4, 4.2), (14.6, 3.2)), 1.5, 1.8, 62, 1.5)
    ruinenwand(B, (-40.6, 53.), (-47.2, 65.), -20., 18., 2, ((2., 3.), (9., 3.)), 1.4, 2., 63, 1.4)
    # Dicker Turm: nur die Schale zum Schloss hin steht noch
    rundruine(B, (-83.4, 43.4), 15.2, -30., 21., -128, 28, ((-8., 1.6, .9), (1., 2., 1.2), (12., 4., 1.8)), 3.4, (12, 8, 5)[st], 4.5, 71)
    rundruine(B, (-83.4, 43.4), 15.2, -34., -8., 28, 232, (), 3.4, (12, 8, 5)[st], 5., 72)
    for a, b, h, s in (((-86., 28.), (-60., 6.), -4., 73), ((-60., 6.), (-34., -4.), 3., 74), ((-34., -4.), (-12., -16.), 5., 75)):   # Westwall mit Stückgarten
        ruinenwand(B, b, a, -34., h, 1, (), 2.4, .8, s)

    # Bauten mit Dach: Frauenzimmerbau (Königssaal), Ruprechtsbau, Bibliotheksbau, Soldatenbau, Ökonomiebau
    def haus(lx, ly, z0, H, F, nx, reihen, mat='dach', walm=5.):
        def bau():
            for i, (a, b) in enumerate(seiten(rechteck(-lx / 2, -ly / 2, lx / 2, ly / 2))):
                L = math.dist(a, b)
                n = nx if i in (0, 2) else max(1, round(nx * ly / lx))
                B.wand(a, b, H, 'stein', [paar(L * (k + .5) / n, z, h) for k in range(n) for z, h in reihen] if st == 0 else (), z0=z0, sockel=False)
            B.gesims(rechteck(-lx / 2, -ly / 2, lx / 2, ly / 2), H, v=.35, h=.45)
            satt(B, (-lx / 2, 0), (lx / 2, 0), ly / 2, H + .2, F, ue=.4, og=.2 if not walm else 0, mat=mat, walm=(walm, walm))
        return bau
    gedreht((-27.2, 43.), 116.4, haus(34., 15.2, -12., 11.5, 21.5, 7, ((1.6, 2.8), (6.8, 2.8)), walm=5.))
    gedreht((-21.5, 14.), 107., haus(17., 9., -10., 14., 21., 5, ((2., 2.6), (6.4, 2.8), (10.6, 2.4)), 'schiefer', 4.))
    gedreht((24., -2.), 15., haus(21., 17.5, -6., 13., 19.5, 6, ((2., 2.2), (7.4, 2.4)), 'schiefer', 5.))
    gedreht((47., 1.), 15., haus(27., 18., -8., 14.5, 21.5, 7, ((2., 2.2), (7.8, 2.4)), 'dach', 6.))
    # Torturm mit welscher Haube und Uhr, Brückenhaus davor
    c, w, r, HT = (-3.6, -13.), 11.7, 6.6, 27.

    def tor():
        q = rechteck(-r, -r, r, r)
        for i, (a, b) in enumerate(seiten(q)):
            ls = [dict(u=r, z=1., b=3.6, h=4.6, bogen='rund', fuell='dunkel', gewaende='stein', rahmen=.7, tief=1.6)] if i in (0, 2) else []
            B.wand(a, b, HT, 'stein', ls + ([paar(r, 11.5, 2.2), paar(r, 19., 2.2)] if st == 0 else []), z0=-14., sockel=False)
            B.uhr(a, b, r, 24., 1.6)
        B.gesims(q, HT, v=.5, h=.6)
        for z in (9., 17.4):
            B.gesims(q, z, v=.3, h=.4)
    gedreht(c, w, tor)
    m = N.marke()
    B.eck([(r + .4, HT + .5), (r * .98, HT + 2.), (r * .80, HT + 5.), (r * .52, HT + 7.4), (r * .36, HT + 8.8)], 'schiefer', c, n=8)
    flaechig(B, rechteck(c[0] - r, c[1] - r, c[0] + r, c[1] + r), HT + .5, 'schiefer')
    B.eck([(2.2, HT + 8.6), (2.2, HT + 11.6), (2.7, HT + 11.8), (1.6, HT + 13.6), (.4, HT + 15.4), (0, HT + 18.4)], 'schiefer', c, n=8)
    N.drehe(w, um=c, ab=m)
    # Südwall mit Seltenleer und Graben, Ostmauer
    for a, b, h, s in (((4., -20.5), (35., -20.5), 11., 81), ((-60., 6.), (-14., -22.), -4., 82), ((79., 2.), (76., 38.), 6., 83)):
        ruinenwand(B, a, b, -16., h, max(1, int(math.dist(a, b) / 7)), ((3., 2.),) if h > 5 else (), 1.6, 1.6, s)
    # Terrassenmauer unter der Nordseite (Schlossgarten am Hang)
    for a, b, h, s in (((34., 104.), (33., 123.), -13., 91), ((33., 123.), (16., 118.), -14., 92), ((16., 118.), (-3., 91.), -14., 93)):
        ruinenwand(B, a, b, -42., h, 1, (), 1.4, .4, s)


def heidelberg_castle(lib, aus):
    """x Ost, y Nord (nord 0), z = 0 im Schlosshof; die Nordseite schaut über die Stadt zum Philosophenweg"""
    M = Mal('heidelberg-castle', lib, aus, name='Heidelberger Schloss', gross=1.6, orm=True, atlas=(2048, 2048, 1024))
    stoffe(M, .175)

    def netze(st):
        B = huelle(M, 'schloss', st)
        g = []
        schloss(B, g)
        F = Figuren(M, 'stein', (120, 0, 0))
        c, s = math.cos(math.radians(26.2)), math.sin(math.radians(26.2))
        for x, y, z, h in g:
            F.figur(-7.4 + x * c - y * s, 64.4 + x * s + y * c, z, h, 26.2)
        return [B.N, F.netz(st)]
    abschluss(M, netze, (.15, .8, 2.5))
    w = welt(49.410387, 8.715217, 0.)
    M.fertig(49.410387, 8.715217, 0., name_lokal='Heidelberger Schloss', wikidata='Q327265', sicht=8000, front=333., hoehe=187., deckt=['heidelberg-castle', 'thick-tower', 'rondell', 'english-building'],
             grund=[w(*p) for p in ((-100, 60), (-100, 26), (-62, 2), (-14, -25), (36, -24), (60, -26), (84, -24), (84, 58), (50, 100), (37, 126), (12, 121), (-6, 97), (-33, 84), (-48, 68))])


if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ['alte_bruecke', 'heiliggeistkirche', 'jesuitenkirche', 'heidelberg_castle']):
        globals()[w](a[0], a[1])
