# Wahrzeichen Rom, fünfter Teil: engel (die zehn Engel der Engelsbrücke mit Sockeln, dazu Petrus und Paulus am Südende). Brückenkörper, Fahrbahn und Brüstung baut die Brückenseite.
# Achsen: x nach Osten, y entlang der Brücke nach Norden zur Burg, z hoch; 0 = Fahrbahn. Maße aus Karte (126 m) und Foto (Abstand der Sockel 25 m, 5,6 m neben der Mitte, Sockel 3,5 m, Figur 3,2 m).
# Aufruf: blender -b --factory-startup -P mark_rom5.py -- <Texturensammlung> <Ausgabeordner> [sued,mitte,nord]
# Drei Stücke zu je vier Standbildern: So bekommt jede Figur gut 8000 Dreiecke (Gesicht extra) und jedes Stück schaltet nach seiner eigenen Entfernung um.
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import MalS, Teile, apostel, figur_scan, welt  # noqa: E402
from mark_venedig import OHNE, SCAN  # noqa: E402

LAT, LON, NORD = 41.901892, 12.466463, -3.65
XS, HS = 5.6, 3.5  # Sockelmitte neben der Brückenachse, Höhe der Sockel
# von Süden nach Norden, je links und rechts: Säule, Geißel | Dornenkrone, Schweißtuch | Gewand, Nägel | Kreuz, Inschrift | Schwamm, Lanze
DINGE = (('saeule', 'geissel'), ('krone', 'tuch'), ('gewand', 'naegel'), ('kreuz', 'schrift'), ('schwamm', 'lanze'))


def sockel(B, x, y):
    """Marmorsockel: Stufe, Fuß, Würfel mit eingetieften Feldern, Deckplatte"""
    N, st = B.N, B.st
    N.quader(x - 1.05, y - 1.05, -1.2, x + 1.05, y + 1.05, 1.15, 'trav', ohne='u')
    ring = lambda r: [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
    if st == 0:
        B.profil(ring(.72), [(.33, 1.15), (.33, 1.38), (.2, 1.42), (.16, 1.55), (.04, 1.68), (0, 1.7)], 'marmor', True)
        B.profil(ring(.72), [(0, 3.1), (.05, 3.14), (.1, 3.24), (.26, 3.3), (.28, 3.46), (.22, HS)], 'marmor', True)
    else:
        B.profil(ring(.72), [(.33, 1.15), (.3, 1.4), (0, 1.7)], 'marmor', True)
        B.profil(ring(.72), [(0, 3.1), (.28, 3.32), (.25, HS)], 'marmor', True)
    B.profil(ring(.72), [(0, 1.7), (0, 3.1)], 'marmor', True)
    N.flaeche([(*p, HS) for p in ring(.94)], 'marmor')
    if st == 0:
        q = ring(.72)
        for a, b in zip(q, q[1:] + q[:1]):
            for u0, u1, z0, z1 in ((.14, 1.3, 1.82, 1.88), (.14, 1.3, 2.92, 2.98), (.14, .2, 1.88, 2.92), (1.24, 1.3, 1.88, 2.92)):
                B.kasten(a, b, u0, u1, z0, z1, 0, .025, 'marmor')


def wolke(B, x, y, saat):
    """Wolkenballen unter den Füßen"""
    import random
    r, N = random.Random(saat), B.N
    n, m = ((9, 3), (6, 2))[B.st]
    p = [[(x + (.62 - .30 * (j / m) ** 2 + r.uniform(-.09, .09)) * math.cos(2 * math.pi * i / n), y + (.60 - .28 * (j / m) ** 2 + r.uniform(-.09, .09)) * math.sin(2 * math.pi * i / n), HS + .46 * j / m + (r.uniform(-.05, .05) if j else 0)) for i in range(n)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n):
            k = (i + 1) % n
            N.schraeg([p[j][i], p[j][k], p[j + 1][k], p[j + 1][i]], 'figur')
    N.flaeche(p[m], 'figur')


def ding(B, art, x, y, z, h, w):
    """Leidenswerkzeug vor der Brust; die Figur blickt unter dem Winkel w (0 = nach -y)"""
    N, st, c, s = B.N, B.st, math.cos(math.radians(w)), math.sin(math.radians(w))
    P = lambda a, b, d: (x + h * ((a + .045) * c - (b + .055) * s), y + h * ((a + .045) * s + (b + .055) * c), z + h * d)
    def stab(p, q, r0, r1, n=5):
        p, q = [tuple(float(v) for v in o) for o in (p, q)]
        d = [q[i] - p[i] for i in range(3)]; l = math.hypot(*d); d = [v / l for v in d]
        e = (d[1], -d[0], 0.) if abs(d[2]) < .95 else (1., 0., 0.); k = math.hypot(*e); e = [v / k for v in e]
        f = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
        g = lambda o, r, i: P(*(o[j] + r * (math.cos(2 * math.pi * i / n + .4) * e[j] + math.sin(2 * math.pi * i / n + .4) * f[j]) for j in range(3)))
        for i in range(n):
            N.schraeg([g(p, r0, i), g(p, r0, i + 1), g(q, r1, i + 1), g(q, r1, i)], 'figur')
        N.schraeg([g(q, r1, i) for i in range(n)], 'figur'), N.schraeg([g(p, r0, i) for i in range(n)][::-1], 'figur')
    if art == 'kreuz':
        a, b = (-.04, -.17, .40), (-.36, -.16, 1.14)
        stab(a, b, .045, .045, 4)
        m, d = [a[i] + (b[i] - a[i]) * .76 for i in range(3)], (.27, 0, .105)
        stab([m[i] - d[i] * .72 for i in range(3)], [m[i] + d[i] * .72 for i in range(3)], .045, .045, 4)
    elif art == 'saeule':
        stab((-.17, -.16, .36), (-.17, -.16, .76), .06, .05, 8), stab((-.17, -.16, .30), (-.17, -.16, .36), .085, .085, 8), stab((-.17, -.16, .76), (-.17, -.16, .82), .08, .08, 8)
    elif art in ('lanze', 'schwamm'):
        stab((-.20, -.13, .12), (-.27, -.10, 1.22), .013, .013, 4 + st * -1)
        stab((-.27, -.10, 1.22), (-.28, -.10, 1.34), .035, .004 if art == 'lanze' else .04, 5)
    elif art == 'geissel':
        stab((-.17, -.16, .52), (-.21, -.18, .74), .016, .02, 5)
        for d in (-.03, .0, .03):
            stab((-.17, -.16, .52), (-.17 + d, -.19, .26), .009, .013, 3)
    elif art == 'krone' and st == 0:
        k = 10
        for i in range(k):
            o = lambda j: (-.10 + .095 * math.cos(2 * math.pi * j / k), -.20 + .05 * math.sin(2 * math.pi * j / k), .60 + .08 * math.sin(2 * math.pi * j / k))
            stab(o(i), o(i + 1), .02, .02, 4)
    elif art in ('tuch', 'gewand', 'schrift'):
        n, b, z0, z1 = {'tuch': (12, .17, .42, .66), 'gewand': (12, .11, .24, .60), 'schrift': (4, .12, .52, .66)}[art]
        n, m = (n, 4) if st == 0 else (3, 1)
        def f(i, k):  # oben zwischen den Händen durchhängend, nach unten tiefere Falten
            u, t = 2 * i / n - 1, k / m
            falte = 0 if art == 'schrift' else (.012 + .022 * (1 - t)) * math.sin(i * 1.9 + .5 * k)
            return P(b * u * (.86 + .14 * (1 - t)) - .02, -.155 + falte + .05 * u * u, z0 + (z1 - z0) * t - (0 if art == 'schrift' else .035 * (1 - u * u) * t - .02 * math.sin(i * 1.3) * (1 - t)))
        for i in range(n):
            for k in range(m):
                q = [f(i, k), f(i + 1, k), f(i + 1, k + 1), f(i, k + 1)]
                N.schraeg(q, 'figur'), N.schraeg(q[::-1], 'figur')
    elif art == 'schwert':
        stab((.13, -.13, .60), (.15, -.15, .06), .017, .012, 4), stab((.13, -.13, .60), (.127, -.127, .70), .012, .016, 5), stab((.06, -.13, .60), (.20, -.13, .605), .012, .012, 4)
    elif art == 'schluessel':
        stab((-.19, -.13, .56), (-.17, -.15, .78), .011, .011, 5), stab((-.17, -.15, .76), (-.105, -.15, .755), .022, .022, 4), stab((-.21, -.13, .53), (-.17, -.13, .545), .024, .024, 5)
    elif art == 'naegel':
        for d in (-.03, 0, .03):
            stab((-.14 + d, -.18, .56), (-.15 + d * 1.6, -.19, .69), .004, .012, 4)


# Kennung, Mitte auf der Brückenachse, Paare aus DINGE, Petrus und Paulus dabei, Umriss von/bis (y)
STUECKE = {'sued': ('ponte-sant-angelo-sued', -56.5, (0,), True, -65., -38.), 'mitte': ('ponte-sant-angelo', -12.5, (1, 2), False, -38., 13.), 'nord': ('ponte-sant-angelo-nord', 37.5, (3, 4), False, 13., 53.)}


def engel(lib, aus, stueck):
    kennung, my, paare, mit_aposteln, y0, y1 = STUECKE[stueck]
    M = MalS(kennung, lib, aus, name='Ponte Sant’Angelo', gross=1.6, atlas=(2048, 1024, 256))
    M.foto('trav', 'ro_travertin', 6., hell=.44, farbe=(1.10, 1., .86), schmutz=.7, var=.14, streifen=.6, kante=.02, dreck=(.13, .11, .085))
    M.foto('marmor', 'white_stucco_02', 2.6, einfarbig=True, hell=.50, farbe=(1.08, 1., .86), schmutz=.55, var=.1, streifen=.6, kante=.02, dreck=(.17, .145, .11))
    M.foto('figur', 'white_stucco_02', 2.4, einfarbig=True, nk=.12, hell=.56, farbe=(1.10, 1., .85), schmutz=.8, var=.1, streifen=.5, kante=.01, dreck=(.15, .125, .095))
    M.winkel = 60.
    lager = {}

    def fig(name, st):
        if getattr(M, 'probe', False) or st == 2:
            return None
        if (name, st) not in lager:
            if name not in lager:
                lager[name] = figur_scan(M, SCAN[name][0], 60000, **{**SCAN[name][1], **({'huelle': .0055} if 'huelle' in SCAN[name][1] else {})})
            lager[name, st] = M.dezimiere(lager[name], (8300, 1650)[st], '%s_%d' % (name, st), wichtig=(lambda co: co[:, 2] > .85, (.3, .2)[st]))
        return lager[name, st]

    def bau(st):
        B = Teile(M, 'engel_%s%d' % (stueck, st), st)
        for i in paare:
            for e, art in zip((-1, 1), DINGE[i]):
                x, y, h = e * XS, (i - 2) * 25. - my, 2.75
                sockel(B, x, y)
                w = e * -90. + (12, -9, 6, -14, 8)[i] * e  # Blick zur Fahrbahn, leicht verdreht
                if st == 2:
                    B.N.dreh([(.6, HS), (.45, HS + 1.2), (.55, HS + 2.2), (.15, HS + 3.1)], 'figur', n=5, mitte=(x, y))
                    continue
                wolke(B, x, y, i * 2 + (e > 0))
                # 'dame' hält schon einen Kreuzstab: nie zusammen mit Kreuz, Lanze oder Schwamm
                B.standbild(fig('dame' if art in ('geissel', 'krone', 'naegel', 'schrift') else 'frau', st), x, y, HS + .4, h, w, 'figur')
                B.fluegel(x, y, HS + .4, h, w, 'figur', neig=(-5, 4, -3, 6, 2)[i] * e)
                ding(B, art, x, y, HS + .4, h, w)
        for e, wer in ((-1, 'alter'), (1, 'prophet')) if mit_aposteln else ():  # Petrus und Paulus am Südende, etwas größer und ohne Flügel
            x, y = e * (XS + .9), -63. - my
            sockel(B, x, y)
            if st == 2:
                B.N.dreh([(.6, HS), (.5, HS + 2.4), (.15, HS + 3.4)], 'figur', n=5, mitte=(x, y))
            else:
                if wer not in lager and not getattr(M, 'probe', False):
                    lager[wer] = [apostel(M, n, OHNE, wer == 'prophet') for n in (8300, 1650)]
                B.standbild(None if getattr(M, 'probe', False) else lager[wer][st], x, y, HS, 3.4, 0., 'figur')
                ding(B, 'schluessel' if e < 0 else 'schwert', x, y, HS, 3.4, 0.)
        return B.N
    for st in (0, 1, 2):  # ohne feineres Urbild: Die Dreiecke der Figuren sind im Atlas nur 3 Punkte groß, eingebackene Falten werden dort zu Flecken
        M.stufe(st, bau(st), kaefig=(.06, .2, 1.)[st])
    lon, lat = welt(LAT, LON, NORD)(0., my)
    W = welt(lat, lon, NORD)
    M.fertig(lat, lon, NORD, name_lokal='Ponte Sant’Angelo', sicht=900., grund=[W(x, y - my) for x, y in ((-7.5, y0), (7.5, y0), (7.5, y1), (-7.5, y1))], **({'wikidata': 'Q870476'} if stueck == 'mitte' else {}))


ALLE = {k: (lambda lib, aus, k=k: engel(lib, aus, k)) for k in STUECKE}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
