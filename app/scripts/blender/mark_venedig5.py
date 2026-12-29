# Wahrzeichen Venedig, fünfter Teil: piazza (Pflaster von Markusplatz, Piazzetta und Piazzetta dei Leoncini mit den weißen Bändern, Fahnenmasten, Kaffeehaustische, Kandelaber, Tauben)
# und saeulen (die zwei Säulen am Ufer mit Markuslöwe und heiligem Theodor).
# Achsen des Platzes: x vom Fuß der Procuratie Vecchie nach Süden (t - 35), y an ihrer Schauseite entlang zur Basilika (s - 78); s und t zählen ab der Ecke zur Ala Napoleonica.
# Das Bändermuster ist aus einem entzerrten Foto vom Campanile gemessen (S/mark/sued/entz_piazza.py), auf etwa 20 cm genau.
# Aufruf: blender -b --factory-startup -P mark_venedig5.py -- <Texturensammlung> <Ausgabeordner> [piazza,saeulen]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_teile_sued import MalS, Teile, welt  # noqa: E402
from mark_venedig import BODEN, KAP, LAT, LON, NORD, STADT, figuren, loewe  # noqa: E402
from mark_venedig2 import stoffe_palast  # noqa: E402

C, S = .9637, .267  # Richtung der Vecchie im Achsenkreuz der Basilika
S0, T0 = 78., 35.
# Boden in konvexen Stücken (Achsenkreuz der Basilika): Platz, Streifen vor der Basilika (reicht bis unter die Portale), Ecke zum Dogenpalast, Piazzetta, Leoncini
STUECKE = (((9.5, -219.7), (66.9, -214.3), (54.5, -79.3), (-32., -70.6)), ((-32., -70.6), (54.5, -79.3), (53.4, -66.3), (24., -32.), (-24., -32.), (-37.9, -48.9)),
           ((24., -32.), (53.4, -66.3), (54., -17.), (24., -17.)), ((53.4, -66.3), (137.1, -58.9), (141., -58.5), (141., -17.2), (54., -17.)),
           ((-37.9, -48.9), (-24., -32.), (-24.5, -15.), (-33., -1.5), (-48., -4.), (-45.9, -31.3)))
RAND = ((9.5, -219.7), (66.9, -214.3), (54.5, -79.3), (53.4, -66.3), (137.1, -58.9), (141., -58.5), (141., -17.2), (54., -17.), (24., -17.), (24., -32.), (-24., -32.), (-24.5, -15.), (-33., -1.5), (-48., -4.), (-45.9, -31.3), (-37.9, -48.9), (-32., -70.6))
STRECKE = ((-66.6, -67.8), (-56.6, -65.), (-46.8, -62.9), (-36.7, -60.1), (-26.9, -58.), (-19.7, -60.9), (-17.8, -70.4), (-15., -80.9), (-5.3, -119.5), (8., -165.))
BREIT = .42


def st_von(x, y):
    dx, dy = x - 9.3, y + 219.6
    return C * dy - S * dx, C * dx + S * dy


def lok(x, y):
    s, t = st_von(x, y)
    return t - T0, s - S0


def basilika(x, y):
    """Modellachsen -> Achsenkreuz der Basilika"""
    s, t = y + S0, x + T0
    return 9.3 - S * s + C * t, -219.6 + C * s + S * t


# ---------- Flächen zerlegen ----------
def teile(poly, n, c):
    """Schneidet ein konvexes Vieleck an der Geraden n·p = c: (Teil mit n·p <= c, Teil darüber), je None, wenn leer"""
    innen, aussen = [], []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        dp, dq = n[0] * p[0] + n[1] * p[1] - c, n[0] * q[0] + n[1] * q[1] - c
        if dp <= 1e-6:
            innen.append(p)
        if dp >= -1e-6:
            aussen.append(p)
        if dp * dq < -1e-12 and abs(dp) > 1e-6 and abs(dq) > 1e-6:
            f = dp / (dp - dq)
            m = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
            innen.append(m)
            aussen.append(m)
    A = lambda v: abs(sum(v[i - 1][0] * v[i][1] - v[i][0] * v[i - 1][1] for i in range(len(v)))) / 2 if len(v) > 2 else 0
    return innen if A(innen) > 1e-3 else None, aussen if A(aussen) > 1e-3 else None


def ohne(stuecke, viereck):
    """Nimmt ein Viereck (gegen den Uhrzeiger) aus einer Liste konvexer Stücke heraus"""
    aus = []
    for rest in stuecke:
        for i in range(4):
            p, q = viereck[i], viereck[(i + 1) % 4]
            n = (q[1] - p[1], p[0] - q[0])
            rest, weg = teile(rest, n, n[0] * p[0] + n[1] * p[1])
            if weg:
                aus.append(weg)
            if not rest:
                break
    return aus


def raster(stuecke, w):
    """Unterteilt in Felder von höchstens w Metern, damit der Boden dem Gelände folgen kann"""
    for achse in (0, 1):
        n, neu = ((1, 0), (0, 1))[achse], []
        for p in stuecke:
            lo, hi = min(q[achse] for q in p), max(q[achse] for q in p)
            k = math.floor(lo / w) + 1
            while p and k * w < hi - .3:
                a, p = teile(p, n, k * w)
                if a:
                    neu.append(a)
                k += 1
            if p:
                neu.append(p)
        stuecke = neu
    return stuecke


# ---------- Bändermuster ----------
def muster(voll):
    """Ein Streifen mit der gegebenen Zahl ganzer Rahmen und je einem kurzen an den Enden: Rechtecke der weißen Bänder (a0, a1, b0, b1), Länge, Mitten der weißen Scheiben. a läuft entlang, b quer (0 bis 12)"""
    kurz = [(0, 5.05), (1.65, 5.05), (1.65, 2.1), (4.2, 2.1), (4.2, 0), None, (5.7, 0), (5.7, 2.1), (8.35, 2.1), (8.35, 5.4), (9.95, 5.4), (9.95, 3.4), (14.35, 3.4), (14.35, 5.4), (15.85, 5.4), None, (12.15, 3.4), (12.15, 0)]
    L = 2 * 20.55 + 17 * (voll - 1)
    zuege, innen, scheiben = [], [(2.45, 7.45, 3.2, 8.8)], [12.15, L - 12.15]

    def zug(pkt, f):
        z = []
        for p in [*pkt, None]:
            if p is None:
                zuege.append(z)
                z = []
            else:
                z.append(f(p))
    for g in (lambda b: b, lambda b: 12 - b):
        zug(kurz, lambda p: (p[0], g(p[1])))
        zug(kurz, lambda p: (L - p[0], g(p[1])))
        for k in range(voll):
            m = 20.55 + 17 * k
            zug([(-4.7, 5.4), (-4.7, 2.15), (-.85, 2.15), (-.85, 0), None, (.85, 0), (.85, 2.15), (4.7, 2.15), (4.7, 5.4)], lambda p: (m + p[0], g(p[1])))
            if k < voll - 1:
                zug([(4.7, 5.4), (6.3, 5.4), (6.3, 3.35), (10.7, 3.35), (10.7, 5.4), (12.3, 5.4), None, (8.5, 3.35), (8.5, 0)], lambda p: (m + p[0], g(p[1])))
    innen += [(L - 7.45, L - 2.45, 3.2, 8.8)]
    for k in range(voll):
        m = 20.55 + 17 * k
        innen.append((m - 3.85, m + 3.85, 3.2, 8.8))
        if k < voll - 1:
            scheiben.append(m + 8.5)
    h = BREIT / 2
    re = [(-h, L + h, -h, h), (-h, L + h, 12 - h, 12 + h), (-h, h, 0, 12), (L - h, L + h, 0, 12)]
    for z in zuege:
        for (a0, b0), (a1, b1) in zip(z, z[1:]):
            re.append((min(a0, a1) - h, max(a0, a1) + h, min(b0, b1) - h, max(b0, b1) + h))
    d = .11
    for a0, a1, b0, b1 in innen:
        re += [(a0 - d, a1 + d, b0 - d, b0 + d), (a0 - d, a1 + d, b1 - d, b1 + d), (a0 - d, a0 + d, b0, b1), (a1 - d, a1 + d, b0, b1)]
    return re, L, scheiben


def zellen(re, L, stufe):
    """Teilt den Streifen lückenlos in Rechtecke: [(ist Band, a0, a1, b0, b1)], gleiche Nachbarn zusammengefasst"""
    h = BREIT / 2
    A = sorted({round(v, 3) for r in re for v in r[:2]} | set(range(12, int(L), 12)))
    B = sorted({round(v, 3) for r in re for v in r[2:]})
    band = [[any(r[0] < (a0 + a1) / 2 < r[1] and r[2] < (b0 + b1) / 2 < r[3] for r in re) for a0, a1 in zip(A, A[1:])] for b0, b1 in zip(B, B[1:])]
    frei, aus = [[True] * (len(A) - 1) for _ in B[1:]], []
    for j in range(len(B) - 1):
        for i in range(len(A) - 1):
            if not frei[j][i]:
                continue
            w, m, n = band[j][i], i, j
            while m + 1 < len(A) - 1 and frei[j][m + 1] and band[j][m + 1] == w and A[m + 2] - A[i] < 16:
                m += 1
            while n + 1 < len(B) - 1 and all(frei[n + 1][k] and band[n + 1][k] == w for k in range(i, m + 1)):
                n += 1
            for y in range(j, n + 1):
                for x in range(i, m + 1):
                    frei[y][x] = False
            aus.append((w, A[i], A[m + 1], B[j], B[n + 1]))
    return aus


def nord(a, b):
    """Streifen vor den Vecchie: (a, b) -> Modellachsen"""
    return 9.75 + .045 * (a + 7) + b - T0, 7. + a - .15 * b - S0


def sued(a, b):
    return 31.14 + .1435 * a + .9896 * b - T0, 3.7 + .9896 * a - .1435 * b - S0


# ---------- Einrichtung ----------
def mast(B, x, y):
    """Einer der drei Fahnenmasten: Stufen, Bronzesockel von Leopardi mit Reliefs und Löwenköpfen, roter Mast mit goldener Spitze"""
    N, st = B.N, B.st
    n = (16, 8, 5)[st]
    N.dreh([(1.95, 0), (1.95, .32), (1.62, .32), (1.62, .62), (0, .62)] if st < 2 else [(1.8, 0), (1.6, .62)], 'stein', n=n, mitte=(x, y), zu=False)
    p = [(1.08, .62), (1.12, .80), (.92, .98), (.96, 1.12), (.80, 1.24), (.80, 1.98), (.94, 2.08), (.98, 2.20), (.66, 2.34), (.60, 2.44), (.60, 2.92), (.74, 3.02), (.70, 3.14), (.34, 3.34), (.30, 3.62), (.22, 3.72)]
    N.dreh(p if st == 0 else p[::3] + p[-1:], 'bronze', n=n, mitte=(x, y), zu=False)
    if st == 0:  # Relieffiguren am Schaft
        for i in range(8):
            w = 2 * math.pi * i / 8
            a, b = x + .82 * math.cos(w), y + .82 * math.sin(w)
            N.dreh([(.11, 1.26), (.13, 1.55), (.07, 1.76), (.08, 1.86), (0, 1.95)], 'bronze', n=5, mitte=(a, b), zu=False)
    N.dreh([(.20, 3.62), (.17, 14.), (.10, 26.4)], 'mast', n=(8, 5, 3)[st], mitte=(x, y), zu=False)
    N.dreh([(.10, 26.4), (.24, 26.6), (.24, 26.9), (.06, 27.1), (.05, 27.9), (0, 28.3)], 'gold', n=(8, 5, 3)[st], mitte=(x, y), zu=False)


def tisch(B, x, y, w, r, stuhl):
    """Runder Kaffeehaustisch mit drei Stühlen"""
    N = B.N
    N.dreh([(.33, .715), (.34, .75), (0, .752)], 'tuch', n=8, mitte=(x, y), zu=False)
    N.dreh([(.21, .10), (.03, .16), (.025, .72)], 'eisen', n=4, mitte=(x, y), zu=False)
    for i in range(3):
        a = w + i * 120 + r.uniform(-14, 14)
        d = r.uniform(.56, .74)
        m = N.marke()
        N.quader(-.21, -.21, .53, .21, .21, .57, stuhl)
        q = [(-.20, .20, .57), (.20, .20, .57), (.21, .29, .94), (-.21, .29, .94)]
        N.flaeche(q, stuhl)
        N.flaeche(q[::-1], stuhl)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            N.dreh([(.018, .10), (.018, .53)], 'eisen', n=3, mitte=(sx * .19, sy * .19), zu=False)
        N.schiebe(0, d, 0, ab=m)
        N.drehe(a, ab=m)
        N.schiebe(x, y, 0, ab=m)


def zelt(B, x, y, w, b=6.2, t=4.6):
    """Musikbühne eines Kaffeehauses: niedriges Podest, vier Pfosten, helles Zeltdach mit Zackenrand"""
    N, st = B.N, B.st
    m = N.marke()
    N.quader(-b / 2, -t / 2, .1, b / 2, t / 2, .42, 'holz', ohne='u')
    for sx in (-1, 1):
        for sy in (-1, 1):
            N.dreh([(.05, .42), (.05, 2.75)], 'eisen', n=4, mitte=(sx * (b / 2 - .1), sy * (t / 2 - .1)), zu=False)
    o, f = 3.75, b * .22
    E = [(-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2)]
    for i in range(4):
        (x0, y0), (x1, y1) = E[i], E[(i + 1) % 4]
        oben = [(max(-f, min(f, x1)), 0, o), (max(-f, min(f, x0)), 0, o)] if i % 2 == 0 else [(max(-f, min(f, x1)), 0, o)]
        q = [(x0, y0, 2.75), (x1, y1, 2.75), *oben]
        N.flaeche(q, 'tuch')
        N.flaeche([(a, c, z - .02) for a, c, z in q[::-1]], 'tuch')
        k = 1 if st else round(math.dist((x0, y0), (x1, y1)) / .55)
        for j in range(k):  # Volant in Zacken
            P = lambda v, z: (x0 + (x1 - x0) * v, y0 + (y1 - y0) * v, z)
            z = [P(j / k, 2.76), P((j + .5) / k, 2.42) if k > 1 else P(j / k, 2.5), P((j + 1) / k, 2.76) if k > 1 else P(1, 2.5)] + ([] if k > 1 else [P(1, 2.76)])
            N.flaeche(z, 'tuch')
            N.flaeche(z[::-1], 'tuch')
    N.drehe(w, ab=m)
    N.schiebe(x, y, 0, ab=m)


def kandelaber(B, x, y, w=0.):
    """Gusseiserner Kandelaber mit drei Laternen aus rosafarbenem Glas"""
    N, st = B.N, B.st
    n = (8, 5, 3)[st]
    N.dreh([(.46, 0), (.46, .28), (.30, .34), (.30, .95), (.36, 1.02), (.15, 1.2)], 'stein', n=n, mitte=(x, y), zu=False)
    N.dreh([(.14, 1.2), (.17, 1.5), (.08, 1.7), (.065, 3.5), (.12, 3.6), (.05, 3.75), (.045, 4.3)], 'eisen', n=n if st else 6, mitte=(x, y), zu=False)
    m = N.marke()
    if st < 2:
        for s in (-1, 1):
            for z0, z1, a0, a1 in ((3.55, 3.45, 0, .32), (3.45, 3.78, .32, .62)):  # geschwungener Arm
                N.quader(min(s * a0, s * a1), -.025, min(z0, z1), max(s * a0, s * a1), .025, max(z0, z1) if z1 < z0 else z1, 'eisen')
    for px, z in ((0, 4.3), (-.62, 3.78), (.62, 3.78)):
        N.dreh([(.10, z), (.19, z + .48)], 'laterne', n=6 if st == 0 else 4, mitte=(px, 0), zu=False)
        N.dreh([(.22, z + .48), (.10, z + .64), (.03, z + .70), (0, z + .84)], 'eisen', n=6 if st == 0 else 4, mitte=(px, 0), zu=False)
    N.drehe(w, ab=m)
    N.schiebe(x, y, 0, ab=m)


def taube(B, x, y, w, pickt, z=.10):
    """Taube, 32 cm lang: Rumpf und Kopf als ein Schlauch aus fünf Ringen, kurze Beine"""
    N = B.N
    m = N.marke()
    kopf = [(.145, .082, .036, .034), (.185, .055, .023, .022)] if pickt else [(.108, .168, .038, .034), (.128, .200, .030, .028)]
    ringe = [(-.20, .075, .032, .006), (-.09, .095, .058, .042), (.02, .100, .074, .062), (.085, .13 if not pickt else .095, .055, .052), *kopf]
    idx = [[(sb * b, l, h + sh * c) for sb, sh in ((0, -1), (1, .1), (.5, .9), (-.5, .9), (-1, .1))] for l, h, b, c in ringe]
    for i, (a, b) in enumerate(zip(idx, idx[1:])):
        for k in range(5):
            j = (k + 1) % 5
            N.flaeche([a[k], b[k], b[j], a[j]], 'taube' if i < 3 else 'hals')
    s = idx[-1]
    sp = (0, ringe[-1][0] + .055, ringe[-1][1] - .012)
    for k in range(5):
        N.flaeche([s[k], sp, s[(k + 1) % 5]], 'hals')
    for sx in (-.022, .022):
        N.dreh([(.006, 0), (.008, .06)], 'fuss', n=3, mitte=(sx, .01), zu=False)
    N.drehe(w, ab=m)
    N.schiebe(x, y, z, ab=m)


def abstand_strecke(x, y):
    d = 1e9
    for (ax, ay), (bx, by) in zip(WEG, WEG[1:]):
        l = (bx - ax) ** 2 + (by - ay) ** 2
        f = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l))
        d = min(d, math.hypot(x - ax - (bx - ax) * f, y - ay - (by - ay) * f))
    return d


WEG = [lok(*p) for p in STRECKE]


def stoffe_boden(M):
    stoffe_palast(M)
    M.foto('platten', 've_masegni', 4.2, hell=None, schmutz=.30, var=.16, streifen=0, kante=0, lose=2, dichte=.33, dreck=(.10, .095, .085))
    M.foto('band', 'white_stucco_02', 2.6, einfarbig=True, hell=.47, farbe=(1.04, 1., .92), schmutz=.35, var=.10, streifen=0, kante=0, lose=2, dichte=.33, dreck=(.20, .19, .17))
    for n, f, r in (('mast', (.23, .035, .022), .5), ('tuch', (.68, .66, .60), .8), ('korb', (.52, .40, .22), .7), ('korb2', (.60, .55, .42), .7), ('eisen', (.035, .04, .04), .5), ('laterne', (.74, .665, .66), .3),
                    ('taube', (.20, .21, .235), .7), ('hals', (.085, .11, .13), .5), ('fuss', (.35, .10, .08), .8), ('tonne', (.03, .032, .035), .5)):
        M.farbton(n, f, rau=r, schmutz=.3, var=.08, streifen=0, kante=0, dichte=1.6 if n in ('tuch', 'korb', 'korb2', 'laterne') else .8)


def piazza_form(B, *_):
    N, st, M = B.N, B.st, B.M
    Z = .10
    hoch = (0, 0, 1)
    streifen = [(nord, 7), (sued, 5)]
    boden = [[lok(*p) for p in q] for q in STUECKE]
    # rechnet x nach rechts, y nach oben: die Stücke laufen gegen den Uhrzeiger
    sinn = lambda v: v if sum(v[i - 1][0] * v[i][1] - v[i][0] * v[i - 1][1] for i in range(len(v))) > 0 else v[::-1]
    boden = [sinn(q) for q in boden]
    h = BREIT / 2
    quer = sinn([nord(-h, 12 + h), nord(h, 12 + h), sued(h, -h), sued(-h, -h)])  # Band am Westende zwischen beiden Streifen
    for lage_, voll in streifen:
        L = muster(voll)[1]
        boden = ohne(boden, sinn([lage_(-h, -h), lage_(L + h, -h), lage_(L + h, 12 + h), lage_(-h, 12 + h)]))
    boden = ohne(boden, quer)
    halb = M.plan(hoch), M.plan(hoch), M.plan(hoch)  # drei Abschnitte, damit der lange Platz besser in den Atlas passt
    for p in raster(boden, (9., 14., 30.)[st]):
        y = sum(q[1] for q in p) / len(p)
        N.flaeche([(a, b, Z) for a, b in p], 'platten', plan=halb[0 if y < -10 else 1 if y < 52 else 2])
    N.flaeche([(a, b, Z) for a, b in quer], 'band', plan=M.plan(hoch))
    for lage_, voll in streifen:
        re, L, scheiben = muster(voll)
        if st == 2:
            re = re[:4]
        pl, pb = M.plan(hoch), M.plan(hoch)
        for w, a0, a1, b0, b1 in zellen(re, L, st):
            N.flaeche([(*q, Z) for q in sinn([lage_(a0, b0), lage_(a1, b0), lage_(a1, b1), lage_(a0, b1)])], 'band' if w else 'platten', plan=pb if w else pl)
        for a in scheiben if st < 2 else ():
            x, y = lage_(a, 6.)
            N.flaeche([(x + .5 * math.cos(k * math.pi / 5), y + .5 * math.sin(k * math.pi / 5), Z + .014) for k in range(10)], 'band', plan=pb)
    ring = sinn([lok(*p) for p in RAND])
    for p, q in zip(ring, ring[1:] + ring[:1]):  # Kante nach unten, wo der Boden an die Umgebung stößt
        N.flaeche([(*p, Z - .5), (*q, Z - .5), (*q, Z), (*p, Z)], 'platten')
    m = N.marke()
    for p in ((1.8, -64.4), (-12.4, -67.), (16.3, -61.6)):
        mast(B, *lok(*p))
    r = random.Random(11)
    for p, w in (((61., -21.5), 0), ((79., -21.5), 0), ((97., -21.5), 0), ((115., -21.5), 0), ((64., -60.5), 0), ((83., -59.), 0), ((102., -57.3), 0), ((121., -55.6), 0), ((139., -40.), 90), ((26., -44.), 45), ((-27., -44.), 45)):
        kandelaber(B, *lok(*p), w)
    cafe = [(62. + 2.5 * i, 3.1 + 2.25 * j, 'korb') for i in range(12) for j in range(4)] + [(56. + 2.5 * i, 56.9 + .1815 * (66.2 + 2.5 * i) - 9.6 + 2.2 * j, 'korb2') for i in range(12) for j in range(4)]
    for s, t, stuhl in cafe if st < 2 else ():
        x, y = t - T0 + r.uniform(-.2, .2), s - S0 + r.uniform(-.25, .25)
        if st == 0:
            tisch(B, x, y, r.uniform(0, 120), r, stuhl)
        else:
            N.dreh([(.34, .73), (0, .74)], 'tuch', n=4, mitte=(x, y), zu=False)
            N.dreh([(.95, .1), (.8, .62), (0, .5)], stuhl, n=3, mitte=(x, y), zu=False)
    zelt(B, 6.2 - T0, 94.8 - S0, 90)
    zelt(B, 56.9 + .1815 * 98. - 5.2 - T0, 88. - S0, 79.7)
    for s, t in ((26., .9), (52., .9), (118., .9), (24., 61.2), (102., 75.4)):  # Abfallbehälter
        N.dreh([(.24, .1), (.27, .95), (.20, 1.02), (0, 1.03)], 'tonne', n=(8, 5, 3)[st], mitte=(t - T0, s - S0), zu=False)
    if st == 0:
        schwarm = [(104., 26., 9.), (118., 38., 7.), (44., 27., 8.), (78., 40., 10.), (131., 27., 6.), (150., 45., 7.)]
        n = 0
        while n < 96:
            s, t, w = schwarm[n % len(schwarm)]
            x, y = r.gauss(t, w * .45) - T0, r.gauss(s, w * .45) - S0
            if abstand_strecke(x, y) < 2.6:
                continue
            taube(B, x, y, r.uniform(0, 360), r.random() < .45)
            n += 1
    N.schiebe(0, 0, 0, ab=m)


def piazza(lib, aus):
    M = MalS('piazza-san-marco', lib, aus, name='Piazza San Marco', atlas=(2048, 1024, 512), gross=2., orm=True)
    stoffe_boden(M)
    for st in (0, 1, 2):
        B = Teile(M, 'platz%d' % st, st, kap=KAP, saat=3)
        piazza_form(B)
        M.stufe(st, B.N, kaefig=(.12, .15, .3)[st])
    lon, lat = welt(LAT, LON, NORD)(*basilika(0, 0))
    W = welt(LAT, LON, NORD)
    ring = [W(*p) for p in RAND]
    M.fertig(lat, lon, round(NORD - math.degrees(math.atan2(S, C)), 3), name_lokal='Piazza San Marco', deckt=['piazzetta-dei-leoncini'], sicht=700., hoehe=BODEN, eben=STADT, grund=ring, eigen=[ring])


# ---------- Die zwei Säulen am Ufer ----------
def saeulen_form(B, fig, loewe_ob):
    """Ursprung: Markussäule (näher am Dogenpalast); die Theodorsäule steht 21 m westlich. Stufen, Granitschaft, helles Kapitell, Löwe bzw. Heiliger mit Krokodil"""
    N, st = B.N, B.st
    for k, (x, y, mat, r) in enumerate(((0., 0., 'granit', 1.02), (1.6, -21.2, 'rosagranit', .96))):
        n = (24, 12, 6)[st]
        N.dreh([(3.25, -.6), (3.25, .22), (2.8, .22), (2.8, .44), (2.35, .44), (2.35, .66), (1.95, .66), (1.95, 1.05), (0, 1.05)] if st < 2 else [(3., -.6), (2.6, .5), (0, .9)], 'stein', n=8, mitte=(x, y), zu=False)
        N.dreh([(r * 1.42, 1.05), (r * 1.42, 1.4), (r * 1.1, 1.62), (r, 1.72), (r * .90, 13.4)] if st < 2 else [(r, .8), (r * .9, 13.4)], mat, n=n, mitte=(x, y), zu=False)
        N.dreh([(r * .90, 13.4), (r * 1.02, 13.5), (r * .94, 13.62), (r * 1.0, 14.2), (r * 1.32, 14.95)] if st < 2 else [(r * .9, 13.4), (r * 1.3, 14.95)], 'zier2', n=n, mitte=(x, y), zu=False)
        q = 1.55
        N.quader(x - q, y - q, 14.95, x + q, y + q, 15.4, 'stein')
        N.quader(x - q * .8, y - q * .8, 15.4, x + q * .8, y + q * .8, 15.75, 'stein', ohne='u')
        m = N.marke()
        if k == 0:
            if loewe_ob is None:
                N.quader(-.5, -1.6, 0, .5, 1.6, 2.2, 'bronze')
            else:
                N.aus(loewe_ob, 'bronze')
                v = N.v[m:]
                lo, hi = [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
                f = 3.9 / max(hi[0] - lo[0], hi[1] - lo[1])
                N.v[m:] = [((a - (lo[0] + hi[0]) / 2) * f, (b - (lo[1] + hi[1]) / 2) * f, (c - lo[2]) * f) for a, b, c in v]
                if hi[0] - lo[0] > hi[1] - lo[1]:
                    N.drehe(90, ab=m)
            N.schiebe(x, y, 15.75, ab=m)
        else:
            B.standbild(fig('alter', 2), x, y, 16.25, 2.7, dreh=90, mat='zier2')
            N.quader(x - .5, y - 1.5, 15.75, x + .5, y + 1.5, 16.3, 'zier2', ohne='u')  # Drache unter den Füßen
            if st < 2:
                N.quader(x - .72, y - .05, 16.3, x - .66, y + .05, 19.3, 'eisen')


def saeulen(lib, aus):
    M = MalS('column-of-san-marco', lib, aus, name='Colonne di San Marco e San Todaro', atlas=(1024, 1024, 512), gross=2., orm=True)
    stoffe_palast(M)
    M.foto('granit', 'assuan_granit', 3., einfarbig=True, hell=.33, farbe=(1.02, 1., .97), schmutz=.4, var=.10, streifen=.4, kante=0)
    M.foto('rosagranit', 'assuan_granit', 3., einfarbig=True, hell=.36, farbe=(1.12, .98, .90), schmutz=.4, var=.10, streifen=.4, kante=0)
    M.farbton('eisen', (.05, .055, .05), rau=.5, schmutz=.3, var=.1, streifen=0, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'saeulen%d' % st, st, kap=KAP, saat=2)
        saeulen_form(B, figuren(M, min(st, 1)), None if getattr(M, 'probe', False) else loewe(M, (900, 260, 90)[st]))
        M.stufe(st, B.N, kaefig=(.15, .25, .5)[st])
    W = welt(LAT, LON, NORD)
    lon, lat = W(130.5, -29.9)
    um = lambda x, y, r=3.4: [W(130.5 + x + r * math.cos(k * math.pi / 3), -29.9 + y + r * math.sin(k * math.pi / 3)) for k in range(6)]
    M.fertig(lat, lon, NORD, wikidata='Q13776647', name_lokal='Colonne di San Marco e San Todaro', sicht=700., hoehe=BODEN, grund=um(0, 0))


ALLE = {'piazza': piazza, 'saeulen': saeulen}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
