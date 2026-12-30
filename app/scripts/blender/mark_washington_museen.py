# Washington, Museen am National Mall: National Gallery (West und Ost), Naturkunde, Amerikanische Geschichte, Afroamerikanische Geschichte, Smithsonian Castle, Luft und Raumfahrt, Hirshhorn, Indianermuseum.
# Achsen: +x nach Osten, +y nach Norden, z nach oben. Grundrisse aus der Karte (OSM), Gliederung nach Fotos. Die Strecke läuft auf dem Kiesweg der Nordseite (y etwa 0), 30 bis 60 m vor den nördlichen Museen.
# Aufruf: blender -b --factory-startup -P mark_washington_museen.py -- <Texturensammlung> <Ausgabeordner> [Funktionen]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import eckig, front, gebaelk, giebelfeld, halbkugel, kuppel, saeule, welt  # noqa: E402
from mark_usa_bruecken import Mal  # noqa: E402
from mark_washington import kreis, stufe  # noqa: E402
from typ_kirchen import Bau  # noqa: E402

LA0, LO0 = 38.8906, -77.0235                                      # Nullpunkt der Grundrisse unten
KX = 111320 * math.cos(math.radians(LA0))
ringum = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def stoffe(M, hell=.52, farbe=(1.09, 1., .92), dach=.30):
    M.foto('stein', 'Marble005', 4., einfarbig=True, hell=hell, farbe=farbe, schmutz=.4, var=.08, streifen=.35, relief=.6, dreck=(.17, .15, .13), kante=.01)
    M.foto('glatt', 'Marble005', 3., einfarbig=True, hell=hell * 1.05, farbe=farbe, schmutz=.3, var=.05, streifen=.25, dreck=(.17, .15, .13), kante=.01)
    M.foto('dach', 'concrete_wall_004', 6., einfarbig=True, hell=dach, farbe=(.98, 1., .98), schmutz=.4, var=.1, streifen=0)
    M.farbton('glas', (.030, .036, .042), rau=.25, schmutz=.15, var=.3, streifen=0, kante=0, dichte=.6)


def fertig(M, cx, cy, ring, sicht, qid, **mehr):
    la, lo = LA0 + cy / 110950, LO0 + cx / KX
    w = welt(la, lo, 0.)
    M.fertig(la, lo, 0., wikidata=qid, sicht=sicht, grund=[w(x - cx, y - cy) for x, y in ring], **{'front': 180., **mehr})


def block(B, r, z, achse=7.5, fenster=None, pfeiler=1.1, vor=.35, h=2.2, unten=None, attika=0.):
    """Baukörper über dem Ring r bis z: Wände mit Achsen, Gebälk, flaches Dach, Attika"""
    st = B.st
    for a, b in zip(r, r[1:] + r[:1]):
        l = math.dist(a, b)
        n = max(1, round(l / achse))
        if l < 4 or (not fenster and not pfeiler):
            B.wand(a, b, z - h, 'stein', z0=-2. if unten is None else unten, sockel=False)
            continue
        front(B, a, b, -2. if unten is None else unten, z - h, 'stein', n, fenster, pfeiler=pfeiler if st == 0 else 0., vor=vor, pmat='glatt', ez=z - h, sockel=False)
        if st < 2 and unten is None:
            B.kasten(a, b, 0., l, -2., 1.6, 0., .5, 'glatt', ohne='u')
    gebaelk(B, r, z - h, h, .8, 'glatt', zahn=False)
    if attika:
        for a, b in zip(r, r[1:] + r[:1]):
            B.wand(a, b, z + attika, 'glatt', z0=z, sockel=False)
    B.N.flaeche([(x, y, z + attika) for x, y in r], 'dach')


def portal(B, x, y0, y1, halb, n, z0, z1, xt, giebel=True, art='ionisch', r=.8):
    """Säulenvorbau nach Süden: n Säulen bei y1 (südlich), Wand bei y0, Freitreppe bis xt"""
    N, st = B.N, B.st
    N.quader(x - halb, y1 - 1.2, -2., x + halb, y0 + .5, z0, 'stein', 'un')
    for i in range(n):
        saeule(B, x - halb + 1.4 + (2 * halb - 2.8) * i / (n - 1), y1, z0, z1 - 2.4 - z0, r, 'glatt', art='korinth' if art == 'korinth' else 'dorisch', schlicht=st > 0)
    G = [(x - halb, y1 - 1.1), (x + halb, y1 - 1.1), (x + halb, y0 + .3), (x - halb, y0 + .3)]
    N.flaeche([(a, b, z1 - 2.4) for a, b in G[::-1]], 'glatt')
    gebaelk(B, G, z1 - 2.4, 2.4, .8, 'glatt', zahn=False)
    if giebel:
        h = halb * .42
        giebelfeld(B, G[0], G[1], z1, h, .7, 'glatt')
        for s in (-1, 1):
            p = [(x + s * halb, y1 - 1.1, z1), (x, y1 - 1.1, z1 + h), (x, y0 + 6., z1 + h), (x + s * halb, y0 + 6., z1)]
            N.flaeche(p if s > 0 else p[::-1], 'dach')
    else:
        N.flaeche([(a, b, z1) for a, b in G], 'dach')
    m = (14, 6, 3)[st]
    for i in range(m):
        a, b = y1 - 1.2 - (y1 - 1.2 - xt) * i / m, y1 - 1.2 - (y1 - 1.2 - xt) * (i + 1) / m
        N.quader(x - halb + 1.5, b, -2., x + halb - 1.5, a, z0 * (1 - (i + 1) / (m + 1)), 'glatt', 'un')
    for s in (-1, 1):
        x0, x1 = sorted((x + s * (halb - 1.5), x + s * (halb + .8)))
        N.quader(x0, (y1 + xt) / 2, -2., x1, y1 - 1.2, z0 + .2, 'stein', 'un')
        N.quader(x0, xt, -2., x1, (y1 + xt) / 2, z0 * .5, 'stein', 'un')


# ---------------------------------------------------------------- National Gallery, Westbau ----------------------------------------------------------------
def nga_west(tex, aus):
    """Rosa Marmor, fensterlos, mit Blendfeldern; in der Mitte Säulenvorbau und flache Kuppel über gestuftem Unterbau"""
    M = Mal('national-gallery-west', tex, aus, name='National Gallery of Art', atlas=(2048, 1024, 512))
    stoffe(M, .54, (1.14, 1., .91))
    M.foto('kuppel', 'concrete_wall_004', 5., einfarbig=True, hell=.42, farbe=(1.08, 1., .92), schmutz=.4, var=.06, streifen=.4)
    cx, cy = 312., 80.
    for st in (0, 1, 2):
        B = Bau(M, 'ngaw%d' % st, st, sockel='glatt')
        N = B.N
        block(B, ringum(-120., -27., 120., 27.), 16.5, 8., attika=1.6)
        for x0, x1 in ((-99., -55.), (56., 99.)):
            block(B, ringum(x0, -48., x1, -26.), 18., 7.3, attika=1.8)
            block(B, ringum(x0, 26., x1, 47.), 18., 7.3, attika=1.8)
        block(B, ringum(-25., -31., 25., 31.), 20.5, 8.3, attika=1.2)
        portal(B, 0., -31., -41., 18., 8, 5.6, 19.4, -58., art='ionisch', r=.95)
        if st < 2:
            for x in (-3.4, 0., 3.4):                                     # Eingang hinter den Säulen
                N.flaeche([(x - 1.2, -31.25, 5.7), (x + 1.2, -31.25, 5.7), (x + 1.2, -31.25, 11.), (x - 1.2, -31.25, 11.)], 'glas')
        N.quader(-21., -21., 21.6, 21., 21., 24.6, 'glatt', 'u')
        n = (48, 28, 14)[st]
        N.dreh([(18.6, 24.6), (18.6, 27.), (18., 27.2), (17.4, 28.2), (16.7, 28.2), (16.7, 29.2), (16., 29.2)], 'glatt', n, (0., 0.), zu=False)
        kuppel(B, (0., 0.), halbkugel(16., 29.2, 9.6, 2.4, 8), 'kuppel', (48, 28, 14))
        N.dreh([(2.6, 38.6), (2.6, 39.4), (0., 40.1)], 'glas', (16, 10, 6)[st], (0., 0.), zu=False)
        stufe(M, st, N, (.1, .4, 1.2))
    fertig(M, cx, cy, ringum(191., 30., 433., 129.), 2200, 'Q214867')


# ---------------------------------------------------------------- National Gallery, Ostbau ----------------------------------------------------------------
def nga_ost(tex, aus):
    """I. M. Pei 1978: scharfkantige Körper aus demselben rosa Marmor, hohe Türme an den Ecken, dunkle waagrechte Schlitze"""
    M = Mal('national-gallery-east', tex, aus, name='National Gallery of Art, Ostbau', atlas=(2048, 1024, 512))
    stoffe(M, .54, (1.14, 1., .91))
    cx, cy = 603., 78.
    p = lambda l: [(x - cx, y - cy) for x, y in l]
    for st in (0, 1, 2):
        B = Bau(M, 'ngae%d' % st, st, sockel='glatt')
        N = B.N

        def prisma(r, z, schlitze=()):
            r = p(r)
            for a, b in zip(r, r[1:] + r[:1]):
                B.wand(a, b, z, 'stein', z0=-2., sockel=False)
                l, P = math.dist(a, b), B.lage(a, b)
                for z0, z1, v0, v1 in schlitze:
                    if l > 30 and st < 2:
                        N.flaeche([P(l * v0, z0, .04), P(l * v1, z0, .04), P(l * v1, z1, .04), P(l * v0, z1, .04)], 'glas')
                        if st == 0:
                            B.kasten(a, b, l * v0, l * v1, z1, z1 + .5, 0., .5, 'glatt')
                            B.kasten(a, b, l * v0, l * v1, z0 - .4, z0, 0., .35, 'glatt')
            N.flaeche([(x, y, z) for x, y in r], 'dach')
        prisma([(545., 37.), (662., 38.), (660., 62.), (570., 60.), (545., 60.)], 21., ((4., 8.4, .22, .78), (13., 16.4, .30, .92)))        # Südriegel am Mall
        prisma([(545., 60.), (640., 62.), (650., 85.), (609., 98.), (545., 119.)], 21., ((13., 16.4, .2, .8),))
        for r in ([(545., 37.), (570., 37.), (570., 56.), (545., 56.)], [(545., 100.), (570., 92.), (570., 111.), (545., 119.)], [(632., 38.), (662., 38.), (661., 72.)], [(622., 76.), (648., 68.), (650., 85.), (626., 93.)]):
            prisma(r, 32.5 if r[0][0] < 600 else 29.)
        stufe(M, st, N, (.1, .4, 1.2))
    fertig(M, cx, cy, [(544., 36.), (663., 37.), (662., 82.), (610., 99.), (544., 121.)], 2000, 'Q214867')


# ---------------------------------------------------------------- Naturkundemuseum ----------------------------------------------------------------
def naturkunde(tex, aus):
    """Grauer Granit, 1910: Säulenvorbau, achteckige Halle mit Halbkuppelfenstern, graugrüne Kuppel, Flügel mit hohen Fenstern zwischen Säulen"""
    M = Mal('natural-history-washington', tex, aus, name='National Museum of Natural History', atlas=(2048, 1024, 512))
    stoffe(M, .50, (1.03, 1., .94))
    M.foto('kuppel', 'roof_slates_02', 3., einfarbig=True, hell=.24, farbe=(.92, 1., .90), schmutz=.4, var=.1, streifen=.3)
    cx, cy = -214., 72.
    fl = lambda i, u: [eckig(u, 1.9, 2.3, 2.6, gewaende=None), eckig(u, 6.6, 2.6, 5.4, gewaende=None), eckig(u, 13.4, 2.6, 3.6, gewaende=None)]
    for st in (0, 1, 2):
        B = Bau(M, 'nmnh%d' % st, st, sockel='glatt')
        N = B.N
        block(B, ringum(-85., -50., 86., -8.), 20.5, 5.6, fl, attika=1.)
        block(B, ringum(-85., -8., 86., 40.), 20.5, 5.6, fl, attika=1.)
        block(B, ringum(-137., -20., -85., 35.), 19., 6.4, fl)
        block(B, ringum(86., -16., 137., 40.), 19., 6.4, fl)
        # Halle: Achteck mit großen Bogenfenstern, darüber die Kuppel
        N.quader(-21., -53., -2., 21., -8., 26., 'stein', 'u')
        gebaelk(B, ringum(-21., -53., 21., -8.), 24., 2., .9, 'glatt', zahn=False)
        m = (0., -30.)
        n = (48, 28, 16)[st]
        N.dreh([(20.5, 26.), (20.5, 30.5), (21.2, 31.), (21.2, 31.6), (19.6, 32.)], 'stein', n, m, zu=False)
        kuppel(B, m, halbkugel(19.6, 32., 10.5, 2.6, 8), 'kuppel', (48, 28, 16), rippen=16, breit=.7, dick=.25)
        N.dreh([(2.8, 42.2), (2.8, 43.2), (0., 44.)], 'kuppel', (14, 8, 6)[st], m, zu=False)
        for a, b in (((-21., -53.), (21., -53.)), ((21., -53.), (21., -8.)), ((-21., -8.), (-21., -53.))):   # Halbkreisfenster
            l, P = math.dist(a, b), B.lage(a, b)
            k = (14, 8, 5)[st]
            q = [P(l / 2 + 6.8 * math.cos(math.pi * i / k), 17.4 + 5.6 * math.sin(math.pi * i / k), .06) for i in range(k + 1)]
            N.flaeche(q, 'glas')
        portal(B, 0., -53., -55.5, 14.5, 6, 5.4, 17., -66., giebel=False, art='korinth', r=.8)
        if st < 2:
            for x in (-4.6, 0., 4.6):
                N.flaeche([(x - 1.3, -53.08, 5.5), (x + 1.3, -53.08, 5.5), (x + 1.3, -53.08, 11.5), (x - 1.3, -53.08, 11.5)], 'glas')
        stufe(M, st, N, (.1, .4, 1.2))
    fertig(M, cx, cy, [(-352., 50.), (-300., 50.), (-300., 17.), (-127., 17.), (-127., 54.), (-76., 54.), (-76., 114.), (-133., 122.), (-235., 128.), (-352., 109.)], 2200, 'Q1192305')


# ---------------------------------------------------------------- Amerikanische Geschichte ----------------------------------------------------------------
def geschichte(tex, aus):
    """1964, McKim, Mead & White: flacher Quader, vorspringende Marmortafeln, dazwischen tiefe dunkle Nischen, darüber ein zurückgesetztes Dachgeschoss"""
    M = Mal('american-history-washington', tex, aus, name='National Museum of American History', atlas=(1024, 1024, 512))
    stoffe(M, .56, (1.08, 1., .92))
    M.foto('nische', 'Marble005', 4., einfarbig=True, hell=.30, farbe=(1.08, 1., .90), schmutz=.5, var=.08, streifen=.4, dreck=(.15, .13, .11))
    cx, cy = -565., 69.
    for st in (0, 1, 2):
        B = Bau(M, 'nmah%d' % st, st, sockel='glatt')
        N = B.N
        N.quader(-83., -44., -2., 83., 42., 1.2, 'glatt', 'u')                     # Terrasse
        r = ringum(-73.5, -32., 73.5, 32.)
        for a, b in zip(r, r[1:] + r[:1]):
            l = math.dist(a, b)
            B.wand(a, b, 18.6, 'nische', z0=1., sockel=False)
            n = 9 if l > 100 else 4
            w = l / n
            for i in range(n):
                if l > 100 and i == 4:                                             # Eingang: Glas unter einem Vordach
                    P = B.lage(a, b)
                    N.flaeche([P(i * w + 1., 1.2, .1), P((i + 1) * w - 1., 1.2, .1), P((i + 1) * w - 1., 7., .1), P(i * w + 1., 7., .1)], 'glas')
                    B.kasten(a, b, i * w - .5, (i + 1) * w + .5, 7., 7.9, 0., 5.5, 'glatt')
                    B.kasten(a, b, i * w + 1.9, (i + 1) * w - 1.9, 7.9, 17.6, 0., 2.1, 'stein', ohne='u')
                    continue
                B.kasten(a, b, i * w + 1.9, (i + 1) * w - 1.9, 3.4, 17.6, 0., 2.1, 'stein')
                if st == 0:                                                        # schmale Fenster in den Nischen
                    P = B.lage(a, b)
                    N.flaeche([P(i * w + .9, 1.4, .05), P((i + 1) * w - .9, 1.4, .05), P((i + 1) * w - .9, 3.2, .05), P(i * w + .9, 3.2, .05)], 'glas')
        N.quader(-76.2, -34.7, 18.6, 76.2, 34.7, 20.5, 'glatt')
        N.quader(-62., -22., 20.5, 62., 22., 24.4, 'nische', 'u')
        N.quader(-63.5, -23.5, 24.4, 63.5, 23.5, 25.2, 'glatt')
        N.flaeche([(x, y, 25.24) for x, y in ringum(-63., -23., 63., 23.)], 'dach')
        stufe(M, st, N, (.1, .4, 1.2))
    fertig(M, cx, cy, ringum(-649., 24., -481., 112.), 2000, 'Q148584')


# ---------------------------------------------------------------- Afroamerikanische Geschichte ----------------------------------------------------------------
def nmaahc(tex, aus):
    """2016, David Adjaye: drei nach oben ausladende Körbe aus bronzefarbenem Gitter über einem gläsernen Erdgeschoss"""
    M = Mal('african-american-history-washington', tex, aus, name='National Museum of African American History and Culture', atlas=(1024, 512, 512), orm=True)
    M.foto('korb', 'asien_lochwand', 2.6, einfarbig=True, hell=.115, farbe=(1.42, 1., .60), rau=.5, schmutz=.3, var=.16, streifen=.25)
    M.farbton('fuge', (.012, .010, .008), rau=.6, schmutz=0, var=.1, streifen=0, kante=0)
    M.farbton('glas', (.030, .036, .042), rau=.15, schmutz=.1, var=.3, streifen=0, kante=0, dichte=.6)
    M.foto('dach', 'concrete_wall_004', 6., einfarbig=True, hell=.25, farbe=(1., 1., .98), schmutz=.4, var=.1, streifen=0)
    cx, cy = -797.5, 51.5
    q = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
    for st in (0, 1, 2):
        N = M.netz('korb%d' % st)
        N.quader(-22., -22., -2., 22., 22., 6.2, 'glas', 'uo')
        if st < 2:
            for i in range(9 if st == 0 else 5):                                    # Stützen im Glas
                u = -22. + 44. * i / (8 if st == 0 else 4)
                for a, b in ((u, -22.1), (u, 22.1), (-22.1, u), (22.1, u)):
                    N.quader(a - .18, b - .18, -2., a + .18, b + .18, 6.2, 'fuge', 'uo')
        z = 6.2
        for h in (7.6, 7.6, 7.6):
            u, o = q(24.6, z), q(29.4, z + h)
            for i in range(4):
                j = (i + 1) % 4
                N.flaeche([u[i], u[j], o[j], o[i]], 'korb')
                N.flaeche([(u[j][0], u[j][1], z), (u[i][0], u[i][1], z), (u[i][0] * .9, u[i][1] * .9, z), (u[j][0] * .9, u[j][1] * .9, z)], 'fuge')
                if st < 2:                                                          # Fugen: das Gitter besteht aus Tafeln
                    for k in range(1, 12 if st == 0 else 6):
                        t = k / (12 if st == 0 else 6)
                        A = [u[i][c] + (u[j][c] - u[i][c]) * t for c in range(3)]
                        C = [o[i][c] + (o[j][c] - o[i][c]) * t for c in range(3)]
                        d = [(u[j][c] - u[i][c]) / 49.2 * .09 for c in range(3)]
                        n = [(-(-1) if i == 1 else -1 if i == 3 else 0) * .05, (-1 if i == 0 else 1 if i == 2 else 0) * .05, 0]
                        N.flaeche([[A[c] - d[c] + n[c] for c in range(3)], [A[c] + d[c] + n[c] for c in range(3)], [C[c] + d[c] + n[c] for c in range(3)], [C[c] - d[c] + n[c] for c in range(3)]], 'fuge')
            N.flaeche(o, 'dach')
            z += h
        # Vordach der Südseite, eine flache Platte über dem Wasserbecken
        N.quader(-27., -40., 5.2, 27., -29., 6., 'fuge')
        for x in (-25., 25.):
            N.quader(x - .5, -39., -2., x + .5, -30., 5.2, 'fuge', 'uo')
        stufe(M, st, N, (.1, .4, 1.))
    fertig(M, cx, cy, ringum(-829., 10., -766., 83.), 2000, 'Q1967614')


# ---------------------------------------------------------------- Smithsonian Castle ----------------------------------------------------------------
def castle(tex, aus):
    """Roter Sandstein, 1855: Türme verschiedener Höhe, Zinnen, Rundbogenfenster, spitze Helme"""
    M = Mal('smithsonian-castle', tex, aus, name='Smithsonian Castle', atlas=(1024, 1024, 512))
    M.foto('stein', 'red_sandstone_wall', 3.2, einfarbig=True, hell=.155, farbe=(1.85, 1., .74), schmutz=.45, var=.12, streifen=.35, dreck=(.06, .035, .025))
    M.foto('glatt', 'red_sandstone_wall', 2.4, einfarbig=True, hell=.19, farbe=(1.80, 1., .74), schmutz=.35, var=.08, streifen=.3, dreck=(.07, .04, .03))
    M.foto('dach', 'roof_slates_02', 3., einfarbig=True, hell=.17, farbe=(1., 1., 1.02), schmutz=.3, var=.1, streifen=.2)
    M.farbton('glas', (.025, .028, .032), rau=.3, schmutz=.2, var=.3, streifen=0, kante=0, dichte=.6)
    cx, cy = -212., -201.
    for st in (0, 1, 2):
        B = Bau(M, 'castle%d' % st, st, sockel='glatt')
        N = B.N
        fenster = lambda zs: lambda i, u: [dict(u=u, z=z, b=b, h=h, bogen='rund', fuell='glas', tief=.4) for z, b, h in zs]

        def zinnen(r, z, k=2.2):
            for a, b in zip(r, r[1:] + r[:1]):
                l = math.dist(a, b)
                B.kasten(a, b, -.3, l + .3, z - .9, z, 0., .4, 'glatt')
                n = max(2, round(l / k)) if st == 0 else 0
                for i in range(n):
                    B.kasten(a, b, (i + .22) * l / n, (i + .78) * l / n, z, z + 1.1, -.5, .4, 'glatt', ohne='u')

        def trakt(x0, y0, x1, y1, z, zs, achse=4.6, first=0.):
            r = ringum(x0, y0, x1, y1)
            for a, b in zip(r, r[1:] + r[:1]):
                front(B, a, b, -2., z, 'stein', max(1, round(math.dist(a, b) / achse)), fenster(zs), sockel=False)
            zinnen(r, z)
            if first:
                m = (y0 + y1) / 2
                N.flaeche([(x0, y0, z), (x1, y0, z), (x1, m, z + first), (x0, m, z + first)], 'dach'), N.flaeche([(x1, y1, z), (x0, y1, z), (x0, m, z + first), (x1, m, z + first)], 'dach')
                N.flaeche([(x1, y0, z), (x1, y1, z), (x1, m, z + first)], 'stein'), N.flaeche([(x0, y1, z), (x0, y0, z), (x0, m, z + first)], 'stein')
            else:
                N.flaeche([(x, y, z) for x, y in r], 'dach')

        def turm(x, y, b, z, n=4, helm=0., zs=()):
            if n == 4:
                r = ringum(x - b, y - b, x + b, y + b)
            else:
                r = kreis(b * 1.08, n, x, y, math.pi / n)
            for a, c in zip(r, r[1:] + r[:1]):
                front(B, a, c, -2., z, 'stein', 1, fenster(zs) if st < 2 else None, sockel=False)
            zinnen(r, z, 1.8)
            if helm:
                for a, c in zip(r, r[1:] + r[:1]):
                    N.flaeche([(*a, z), (*c, z), (x, y, z + helm)], 'dach')
            else:
                N.flaeche([(*p, z) for p in r], 'dach')
        zw = ((1.6, 1.5, 3.4), (7.6, 1.5, 5.4))
        trakt(-33., -13., 32., 10., 17., zw, 4.6, 5.)                      # Mittelbau
        trakt(-52., -9., -33., 6., 10.5, ((1.8, 1.4, 5.2),), 3.8, 3.5)       # Verbindungsbauten
        trakt(32., -9., 47., 7., 10.5, ((1.8, 1.4, 5.2),), 3.8, 3.5)
        trakt(-65., -14., -52., 8., 13., ((1.8, 1.6, 7.),), 4.4, 5.)         # Westflügel, einst Kapelle
        trakt(47., -15., 66., 10., 15., zw, 4.4, 4.)                        # Ostflügel
        hoch = ((3., 1.2, 3.6), (11., 1.2, 4.), (20., 1.2, 4.4))
        turm(-7., 17., 4.3, 42., 4, 0., hoch + ((30., 1.4, 6.),))            # die zwei Nordtürme am Eingang, der höhere mit Fahne
        turm(3.5, 17., 3.6, 31., 4, 9., hoch)
        N.quader(-2.8, 13., -2., .2, 20., 13., 'stein', 'u')
        turm(-3., -15., 5.4, 26., 4, 0., hoch[:2])                          # Südturm
        turm(-33., 9., 3., 27., 8, 0., hoch[:2])                            # achteckiger Turm im Nordwesten (Campanile)
        turm(33., 10., 2.6, 24., 4, 8., hoch[:2])
        turm(-64., 8., 1.7, 17., 8, 5.), turm(-52., 8., 1.7, 17., 8, 5.)
        turm(65., 10., 1.6, 19., 8, 5.), turm(48., 10., 1.6, 19., 8, 5.)
        if st < 2:
            N.dreh([(.09, 42.), (.05, 54.)], 'glas', 5, (-7., 17.), zu=False)
        stufe(M, st, N, (.1, .4, 1.))
    fertig(M, cx, cy, ringum(-280., -226., -143., -176.), 1800, 'Q797603', front=0.)


# ---------------------------------------------------------------- Südseite, von der Strecke 230 bis 300 m entfernt ----------------------------------------------------------------
def luftfahrt(tex, aus):
    """1976, HOK: vier Marmorwürfel, dazwischen drei Hallen aus dunklem Glas"""
    M = Mal('air-and-space-washington', tex, aus, name='National Air and Space Museum', atlas=(1024, 512, 256))
    stoffe(M, .54, (1.08, 1., .92))
    M.farbton('stahl', (.10, .10, .10), rau=.5, schmutz=.1, var=.05, streifen=0, kante=0)
    cx, cy = 318., -273.
    for st in (0, 1, 2):
        N = M.netz('nasm%d' % st)
        for i in range(4):
            x = -104.5 + i * 58.6
            N.quader(x, -35., 3.5, x + 33.2, 35., 25.3, 'stein')
            N.quader(x + 2., -32., -2., x + 31.2, 32., 3.5, 'glas', 'uo')
            if i < 3:
                N.quader(x + 33.2, -27., -2., x + 58.6, 27., 21.5, 'glas', 'uow')
                N.flaeche([(x + 33.2, -27., 21.5), (x + 58.6, -27., 21.5), (x + 58.6, 27., 21.5), (x + 33.2, 27., 21.5)], 'dach')
                for k in range(1, (8, 4, 0)[st]):
                    u = x + 33.2 + 25.4 * k / (8, 4, 1)[st]
                    for y in (-27.2, 27.2):
                        N.quader(u - .14, y - .14, -2., u + .14, y + .14, 21.5, 'stahl', 'uo')
                for z in (7., 14., 21.) if st < 2 else ():
                    for y in (-27.2, 27.2):
                        N.quader(x + 33.2, y - .2, z, x + 58.6, y + .2, z + .4, 'stahl', 'ow')
        stufe(M, st, N, (.1, .4, 1.))
    fertig(M, cx, cy, ringum(211., -311., 425., -236.), 1600, 'Q752669', front=0.)


def hirshhorn(tex, aus):
    """1974, Gordon Bunshaft: Betonring auf vier Pfeilern, zum Mall ein langes Balkonfenster"""
    M = Mal('hirshhorn', tex, aus, name='Hirshhorn Museum', atlas=(1024, 512, 256))
    stoffe(M)
    M.foto('beton', 'concrete_wall_004', 5., einfarbig=True, hell=.42, farbe=(1.10, 1., .88), schmutz=.4, var=.08, streifen=.4)
    cx, cy = 47.5, -269.
    for st in (0, 1, 2):
        N = M.netz('hirsh%d' % st)
        n = (64, 36, 18)[st]
        N.dreh([(17.5, 4.6), (35.2, 4.6), (35.2, 25.), (17.5, 25.), (17.5, 4.6)], 'beton', n, (0., 0.), zu=False)
        for w in range(4):
            a = math.pi / 4 + w * math.pi / 2
            N.quader(25. * math.cos(a) - 5., 25. * math.sin(a) - 5., -2., 25. * math.cos(a) + 5., 25. * math.sin(a) + 5., 4.8, 'beton', 'uo')
        N.dreh([(9., -2.), (9., 4.6)], 'glas', (24, 14, 8)[st], (0., 0.), zu=False)
        k = (14, 8, 4)[st]
        for i in range(k):                                                         # Balkonfenster nach Norden
            a0, a1 = math.pi / 2 - .38 + .76 * i / k, math.pi / 2 - .38 + .76 * (i + 1) / k
            f = lambda a, z: (35.35 * math.cos(a), 35.35 * math.sin(a), z)
            N.flaeche([f(a1, 13.), f(a0, 13.), f(a0, 16.4), f(a1, 16.4)][::-1], 'glas')
        stufe(M, st, N, (.1, .4, 1.))
    fertig(M, cx, cy, kreis(37., 16, cx, cy), 1500, 'Q46814', front=0.)


UMRISS = [(566, -235), (581, -235), (596, -234), (612, -234), (634, -235), (643, -237), (650, -242), (654, -247), (658, -255), (659, -262), (652, -267), (638, -271), (626, -274), (613, -279), (601, -285), (588, -289), (575, -293), (560, -298),
          (546, -303), (544, -296), (545, -281), (544, -266), (545, -251), (545, -243), (548, -237), (554, -233)]


def indianer(tex, aus):
    """2004, Douglas Cardinal: vom Wind geschliffener Kalkstein, jedes Geschoss anders gebogen, dunkle Fensterbänder in den Schatten"""
    M = Mal('american-indian-washington', tex, aus, name='National Museum of the American Indian', atlas=(1024, 512, 256))
    M.foto('kalk', 'sandstone_blocks_05', 3.4, einfarbig=True, hell=.42, farbe=(1.24, 1., .70), schmutz=.35, var=.1, streifen=.3)
    M.farbton('glas', (.030, .032, .034), rau=.3, schmutz=.1, var=.2, streifen=0, kante=0, dichte=.6)
    M.foto('dach', 'concrete_wall_004', 6., einfarbig=True, hell=.34, farbe=(1.1, 1., .85), schmutz=.4, var=.1, streifen=0)
    cx, cy = 601., -266.
    R = [(x - cx, y - cy) for x, y in UMRISS][::-1]                                 # gegen den Uhrzeigersinn
    for st in (0, 1, 2):
        N = M.netz('nmai%d' % st)
        r = R if st < 2 else R[::2]
        n = len(r)

        def ring(z, k, vor):
            out = []
            for i, (x, y) in enumerate(r):
                (ax, ay), (bx, by) = r[i - 1], r[(i + 1) % n]
                l = math.hypot(bx - ax, by - ay)
                w = vor + 1.7 * math.sin(x * .05 + k * 1.9) + 1.2 * math.sin(y * .11 + k * 2.7)
                out.append(N.punkt((x + (by - ay) / l * w, y - (bx - ax) / l * w, z)))
            return out
        z, G = -2., []
        for k, h in enumerate((7.6, 5.2, 5.2, 5.2, 4.6)):
            unten = ring(z, k, -1.4)
            oben = ring(z + h - 1.3, k, -.4)
            spalt0, spalt1 = ring(z + h - 1.3, k, -2.6), ring(z + h, k, -2.6)
            for a, b, m in ((unten, oben, 'kalk'), (oben, spalt0, 'kalk'), (spalt0, spalt1, 'glas' if k < 4 else 'kalk')):
                for i in range(n):
                    j = (i + 1) % n
                    N.flaeche([a[i], a[j], b[j], b[i]], m)
            z += h
            if k < 4:                                                              # Unterseite des nächsten Geschosses
                nu = ring(z, k + 1, -1.4)
                for i in range(n):
                    j = (i + 1) % n
                    N.flaeche([spalt1[i], spalt1[j], nu[j], nu[i]], 'kalk')
            else:
                N.flaeche([N.v[i] for i in spalt1], 'dach')
        N.dreh([(12., z - .2), (12., z + 1.4), (9.5, z + 4.2), (5., z + 6.), (0., z + 6.6)], 'dach', (24, 14, 8)[st], (34., 16.), zu=False)
        stufe(M, st, N, (.1, .4, 1.))
    fertig(M, cx, cy, [(float(x), float(y)) for x, y in UMRISS], 1600, 'Q1137652', front=0.)


# ---------------------------------------------------------------- Regierungsviertel nördlich der Constitution Avenue ----------------------------------------------------------------
# x0, y0, x1, y1, Höhe, Geschosse, Ziegeldach. Grundflächen aus der Karte, auf Rechtecke vereinfacht: von der Strecke aus stehen sie 190 bis 260 m entfernt zwischen den Museen
AEMTER = [(-858., 198., -756., 300., 25.4, 6, 1), (-705., 194., -415., 252., 27., 7, 1), (-391., 196., -236., 300., 25.4, 6, 1), (-193., 196., -64., 300., 25.4, 6, 1), (161., 198., 258., 255., 26., 6, 1),
          (416., 223., 471., 309., 24., 6, 0), (560., 188., 702., 315., 28., 7, 0)]


def regierung(tex, aus):
    """Federal Triangle und Nationalarchiv: heller Kalkstein, Sockelgeschoss, hohe Fensterachsen, Gebälk, rote Walmdächer; das Archiv als Säulentempel mit fensterlosem Aufsatz"""
    M = Mal('federal-triangle-washington', tex, aus, name='National Archives und Federal Triangle', atlas=(2048, 1024, 512))
    stoffe(M, .50, (1.10, 1., .89))
    M.farbton('ziegel', (.23, .085, .045), rau=.85, schmutz=.35, var=.18, streifen=.1)
    cx, cy = 0., 245.
    ringe = []
    for st in (0, 1, 2):
        B = Bau(M, 'amt%d' % st, st, sockel='glatt')
        N = B.N
        for x0, y0, x1, y1, h, g, ziegel in AEMTER:
            r = ringum(x0 - cx, y0 - cy, x1 - cx, y1 - cy)
            if st == 0:
                ringe.append(ringum(x0 - 4., y0 - 4., x1 + 4., y1 + 4.))
            for k, (a, b) in enumerate(zip(r, r[1:] + r[:1])):
                B.wand(a, b, h, 'stein', z0=-3., sockel=False)
                l, P = math.dist(a, b), B.lage(a, b)
                B.kasten(a, b, -.6, l + .6, 5.4, 6.1, 0., .6, 'glatt')                    # Gurt über dem Sockelgeschoss
                B.kasten(a, b, -1., l + 1., h - 2.6, h - .2, 0., 1.1, 'glatt')            # Gebälk
                if k == 2:
                    continue                                                             # Rückseite sieht niemand
                n = max(3, round(l / (5.2, 7.5, 15.)[st]))
                w = l / n
                for i in range(n):
                    m = (i + .5) * w
                    if st < 2:
                        N.flaeche([P(m - 1., 1.2, .06), P(m + 1., 1.2, .06), P(m + 1., 4.4, .06), P(m - 1., 4.4, .06)], 'glas')
                    for j in range(g - 3 if st == 0 else 1):
                        z0, z1 = (7.2 + j * (h - 10.6) / (g - 3), 7.2 + (j + .68) * (h - 10.6) / (g - 3)) if st == 0 else (7.2, h - 4.)
                        N.flaeche([P(m - 1.05, z0, .06), P(m + 1.05, z0, .06), P(m + 1.05, z1, .06), P(m - 1.05, z1, .06)], 'glas')
                    if st == 0 and k == 0:
                        B.kasten(a, b, i * w - .55, i * w + .55, 6.1, h - 2.6, 0., .5, 'glatt', ohne='uo')
            (ax, ay), (bx, by) = r[0], r[2]
            if ziegel:                                                                   # Walmdach
                d = min(16., (by - ay) / 2)
                o = [(ax + d, ay + d), (bx - d, ay + d), (bx - d, by - d), (ax + d, by - d)]
                for i in range(4):
                    j = (i + 1) % 4
                    N.flaeche([(*r[i], h - .2), (*r[j], h - .2), (*o[j], h + 5.4), (*o[i], h + 5.4)], 'ziegel')
                N.flaeche([(*q, h + 5.4) for q in o], 'dach')
            else:
                N.flaeche([(*q, h - .2) for q in r], 'dach')
        # Nationalarchiv: Säulenhalle nach Süden, dahinter der hohe Block
        x = 50.
        block(B, ringum(x - 54., 215. - cy, x + 54., 288. - cy), 24., 9., pfeiler=0.)
        block(B, ringum(x - 38., 224. - cy, x + 38., 280. - cy), 43., 9., pfeiler=0., unten=22., attika=1.5)
        portal(B, x, 215. - cy, 205. - cy, 27., 8, 7., 25., 190. - cy, art='korinth', r=1.05)
        stufe(M, st, N, (.1, .4, 1.5))
    w = welt(LA0 + cy / 110950, LO0 + cx / KX, 0.)
    fertig(M, cx, cy, ringum(-6., 188., 108., 292.), 1600, 'Q518155', weg=[[w(x - cx, y - cy) for x, y in r] for r in ringe])


ALLE = 'nga_west,nga_ost,naturkunde,geschichte,nmaahc,castle,luftfahrt,hirshhorn,indianer,regierung'
if __name__ == '__main__':
    a = argumente()
    for f in (a[2] if len(a) > 2 else ALLE).split(','):
        globals()[f](a[0], a[1])
