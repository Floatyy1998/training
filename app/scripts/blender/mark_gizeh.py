# Wahrzeichen Gizeh: Cheops-Pyramide mit den drei Königinnenpyramiden, Chephren-Pyramide mit dem Rest der glatten Verkleidung,
# Mykerinos-Pyramide mit Granitsockel, Bresche und drei Nebenpyramiden, die Sphinx in ihrer Grube mit den Tempelruinen davor.
# Aufruf: blender -b --factory-startup -P mark_gizeh.py -- <Texturensammlung> <Ausgabeordner> [cheops,chephren,mykerinos,sphinx]
import math, os, sys
import numpy as np
from mathutils import noise, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente, zufall, R  # noqa: E402

# Seiten gegen den Uhrzeigersinn: (Laufrichtung t, Außenrichtung o) für Süd, Ost, Nord, West; es gilt t x oben = o
SEITEN = [((1, 0), (0, -1)), ((0, 1), (1, 0)), ((-1, 0), (0, 1)), ((0, -1), (-1, 0))]
# Das Foto large_sandstone_blocks_01 zeigt vier Steinlagen: Unterkante und Höhe jeder Lage im Bild (von unten gezählt)
REIHE0, REIHEH = (.185, .431, .689, .930), (.246, .258, .241, .255)
rausch = lambda x, y, z=0.: noise.noise(Vector((x, y, z)))  # -1 bis 1


def stoffe(M):
    sand = (.30, .24, .16)
    M.foto('stein', 'large_sandstone_blocks_01', 3., einfarbig=True, hell=.43, farbe=(1.2, 1., .74), var=.13, schmutz=.3, dreck=sand, streifen=0, patina=.22, kante=.03)
    M.foto('schutt', 'rocky_trail', 2.5, einfarbig=True, hell=.40, farbe=(1.2, 1., .76), var=.12, schmutz=.2, dreck=sand, streifen=0, kante=0)  # Schutt und Sand im Ton des Gesteins, kein grauer Teller
    M.foto('glatt', 'sandstone_blocks_08', 3., hell=.50, farbe=(1.07, 1., .88), var=.14, schmutz=.3, dreck=(.16, .13, .10), streifen=.55, patina=.4, kante=.02)
    M.foto('granit', 'Granite002B', 1.5, hell=.20, farbe=(1.3, .93, .82), var=.18, schmutz=.3, dreck=sand, streifen=.15, patina=.2, kante=.04)
    M.farbton('dunkel', (.012, .011, .010), rau=.95, schmutz=0, var=0, streifen=0, kante=0)


def plaene(M):
    """Abwickelrichtungen einer Pyramide: je Seite schräg von außen oben (Stirn- und Trittflächen der Stufen bekommen beide Platz), Schuttfuß je Seite von oben"""
    c, s = math.cos(R(38)), math.sin(R(38))
    return {'seite': [M.plan((o[0] * c, o[1] * c, s)) for _, o in SEITEN], 'fuss': [M.plan((0, 0, 1.)) for _ in SEITEN], 'oben': M.plan((0, 0, 1.))}


def lagen(h0, h1, hoehe, saat, dick=.07):
    """Höhen der Steinlagen von unten: unten dick (h0), rasch dünner bis h1, dazwischen einzelne dicke Lagen"""
    r, z = zufall(saat), [0.]
    while z[-1] < hoehe - .35:
        f = z[-1] / hoehe
        h = (h1 + (h0 - h1) * math.exp(-f * 9)) * r.uniform(.86, 1.16) * (1.45 if r.random() < dick else 1.)
        z.append(min(hoehe, z[-1] + h))
    if hoehe - z[-2] < .3 and len(z) > 2:
        z.pop(-2)
    return z


def naht(A, B, ua, ub):
    """Dreiecke zwischen zwei Linienzügen, die beide in Laufrichtung geordnet sind (A außen, B innen): die Trittfläche einer Lage"""
    i = j = 0
    tri = []
    while i < len(A) - 1 or j < len(B) - 1:
        if j >= len(B) - 1 or (i < len(A) - 1 and ua[i + 1] <= ub[j + 1]):
            tri.append((A[i], A[i + 1], B[j]))
            i += 1
        else:
            tri.append((A[i], B[j + 1], B[j]))
            j += 1
    return tri


def pyramide(M, N, P, a, b, H, zl, stufe, saat, mitte=(0., 0.), mat='stein', einzug=1.1, kerben=(), huelle=None, dreiecke=50000, verkl=None, rauh=1., deckel=True):
    """Stufenkern einer Pyramide. a, b: Seitenlängen Ost-West und Nord-Süd; H: Höhe der gedachten Spitze; zl: Lagenhöhen aus lagen().
    stufe 0: jede Lage in ungleich tief abgewitterte Blockgruppen zerlegt; 1: gerade Stufen (nur Kerben bleiben); 2: glatte Flanken.
    kerben: (Seite, u0, u1, z0, z1, Tiefe) = Ausbrüche. huelle(z) -> Anteil der halben Breite (sonst gerade Flanke).
    verkl(seite, u, z0, z1) -> (Material, Vorsprung) oder None: Reste einer Verkleidung vor dem Kern (je Blockgruppe gefragt). Gibt die Zahl der Dreiecke zurück."""
    r, n = zufall(saat), len(zl) - 1
    fr = huelle or (lambda z: max(0., 1 - z / H))
    wx = [max(.4, a / 2 * fr(z) - einzug) for z in zl[1:]]  # halbe Breite jeder Lage an ihrer Oberkante
    wy = [max(.4, b / 2 * fr(z) - einzug) for z in zl[1:]]
    hm = zl[-1] / n
    start = len(N.f)
    P3 = lambda t, o, u, d, z: (mitte[0] + t[0] * u + o[0] * d, mitte[1] + t[1] * u + o[1] * d, z)
    if stufe >= 1:
        # Glatte Flanken: die Steinlagen kommen nur aus dem Foto (mit Mip-Maps, flimmert in der Ferne nicht) und aus dem gebackenen Relief.
        # Stufe 1: die Eckkanten sind in Abschnitten leicht ausgebrochen, beide Flanken teilen sich die Punkte.
        m, r2, k = (14 if stufe == 1 else 1), zufall(saat + 100), 1 / (4 * hm)
        fuss = lambda v: v[0] + (v[0] - v[1]) * .5
        halb = lambda o, f: (fuss(wy) + (wy[-1] - fuss(wy)) * f) if o[0] == 0 else (fuss(wx) + (wx[-1] - fuss(wx)) * f)
        kanten = []
        for c in range(4):
            oa, ob = SEITEN[c][1], SEITEN[(c + 1) % 4][1]
            linie = []
            for j in range(m + 1):
                f = j / m
                e = r2.uniform(0., 1.5) * (1 if 0 < j < m else 0) * (1 - f * .6)
                linie.append((mitte[0] + oa[0] * (halb(oa, f) - e) + ob[0] * (halb(ob, f) - e), mitte[1] + oa[1] * (halb(oa, f) - e) + ob[1] * (halb(ob, f) - e), zl[-1] * f))
            kanten.append(linie)
        for s, (t, o) in enumerate(SEITEN):
            li, re = kanten[(s - 1) % 4], kanten[s]
            ut = lambda p: ((p[0] - mitte[0]) * t[0] + (p[1] - mitte[1]) * t[1]) * k
            for j in range(m):
                q = [li[j], re[j], re[j + 1], li[j + 1]]
                N.flaeche(q, mat, uv=[(ut(p), p[2] * k) for p in q], plan=P['seite'][s], norm=(o[0], o[1], 0.))  # Licht und Backstrahlen wie auf den Stirnseiten der Stufen: vom Boden sieht man nur sie
        if deckel:
            N.flaeche([kanten[3][m], kanten[0][m], kanten[1][m], kanten[2][m]], mat, plan=P['oben'])
        return len(N.f) - start

    def bau(fein):
        """Baut alle vier Seiten; fein = Faktor auf die Länge der Blockgruppen. Liefert (Flächenliste, Dreieckszahl)"""
        rr, fl, tri = zufall(saat), [], 0
        ringe, enden = [], []
        re = zufall(saat + 7)  # ausgebrochene Eckkanten: je Lage und Ecke fehlt ein Stück, beide Flanken enden gleich weit vor der Ecke
        EK = [[min(1.4, .1 * min(wx[i], wy[i]), max(0., re.normal(.12, .22)) + (re.uniform(.6, 1.4) if re.random() < .1 else 0.) + max(0., rausch(zl[i] / 8., c * 3.1 + saat)) * .8) for c in range(4)] for i in range(n)]
        for s, (t, o) in enumerate(SEITEN):
            w, U = (wy, wx) if o[0] == 0 else (wx, wy)
            G, Umax = .5, U[0] + 2
            Dg = np.zeros(int(2 * Umax / G) + 3)
            gi = lambda u: int(np.clip((u + Umax) / G, 0, len(Dg) - 1))
            zellen = lambda u0, u1: slice(gi(u0 + G * .6), max(gi(u0 + G * .6) + 1, gi(u1 - G * .6) + 1))  # nur die Zellen ganz im Abschnitt, sonst wandert die Tiefe seitwärts
            zuege, ende = [], []
            for i in range(n):
                z0, z1 = zl[i], zl[i + 1]
                Ui, wi = U[i], w[i]
                tritt = (w[i - 1] - wi) if i else .5
                if stufe == 0:
                    L = (2.6 + z0 * .16) * fein
                    m = max(3, int(round(2 * Ui / L)))
                    cut = [-Ui] + sorted((-Ui + 2 * Ui * (j + rr.uniform(-.3, .3)) / m) for j in range(1, m)) + [Ui]
                    for k in kerben:  # Ausbrüche brauchen Schnitte genau an ihren Rändern
                        if k[0] == s and k[3] - 2 <= z0 <= k[4] + 9:
                            cut = [c for c in cut if abs(c - k[1]) > 1.3 and abs(c - k[2]) > 1.3] + [c for c in (k[1], k[2]) if -Ui + 1.5 < c < Ui - 1.5]
                    cut = sorted(set(cut))
                    m = len(cut) - 1
                else:
                    cut = sorted(set([-Ui, Ui] + [c for k in kerben if k[0] == s and k[3] - 14 <= z0 <= k[4] + 14 for c in (k[1], k[2]) if -Ui + 1 < c < Ui - 1]
                                     + ([-Ui + 2 * Ui * j / max(2, int(Ui / 4)) for j in range(1, max(2, int(Ui / 4)))] if verkl and verkl(s, None, z0, z1) else [])))
                    m = len(cut) - 1
                pts, D, MA = [], [], []
                for j in range(m):
                    u0, u1 = cut[j], cut[j + 1]
                    um = (u0 + u1) / 2
                    eck = min(um + Ui, Ui - um) < max(4., 2.4 * (u1 - u0))  # nahe der Kante: kaum Abtrag, damit die Seiten sauber zusammenstoßen
                    if stufe == 0:
                        c = max(0., rr.normal(.06, .13)) * rauh
                        if rr.random() < .07 * rauh and not eck:
                            c = rr.uniform(.35, .8)
                        c += max(0., rausch(um / 17, z0 / 22, s * 7.3 + saat) - .22) * 1.5 * rauh
                        if eck:
                            c = min(c, .25)
                    else:
                        c = 0.
                    for k in kerben:
                        if k[0] == s and u0 >= k[1] - .5 and u1 <= k[2] + .5 and k[3] <= z0 <= k[4]:
                            c = max(c, (wi - k[5][1]) if isinstance(k[5], tuple) else k[5])  # ('wand', y): senkrechte Rückwand an dieser Stelle
                    v = verkl(s, um, z0, z1) if verkl and stufe < 2 else None
                    if v:
                        c = min(c, .1) - v[1]
                    c = max(c, float(Dg[zellen(u0, u1)].max()) - tritt + .12)
                    if (j == 0 or j == m - 1) and not v:
                        c = 0.
                    D.append(c)
                    MA.append(v[0] if v else mat)
                Dg[:] = 0
                for j in range(m):
                    Dg[zellen(cut[j], cut[j + 1])] = D[j]
                    e = min(.14, (cut[j + 1] - cut[j]) / 4)
                    pts.append((cut[j] + (e if j else EK[i][(s - 1) % 4]), wi - D[j]))
                    pts.append((cut[j + 1] - (e if j < m - 1 else EK[i][s]), wi - D[j]))
                zuege.append(pts)
                ende.append((pts[0], pts[-1], MA[0], MA[-1]))
                # Stirnflächen der Lage
                h, reihe, ver = z1 - z0, i % 4, rr.uniform(0, 1)
                for k in range(len(pts) - 1):
                    (ua, da), (ub, db) = pts[k], pts[k + 1]
                    ma = MA[k // 2] if k % 2 == 0 else (MA[k // 2] if da > db else MA[k // 2 + 1])  # Seitenflächen gehören der vorstehenden Gruppe
                    q = [P3(t, o, ua, da, z0), P3(t, o, ub, db, z0), P3(t, o, ub, db, z1), P3(t, o, ua, da, z1)]
                    if k % 2 == 0:  # jede Blockgruppe ein anderer Ausschnitt des Fotos, sonst wiederholt sich das Muster sichtbar
                        reihe, ver = int(rr.integers(4)), rr.uniform(0, 1)
                    ka, kb = ua / (4 * h) + ver, ub / (4 * h) + ver
                    uv = [(ka, REIHE0[reihe]), (kb, REIHE0[reihe]), (kb, REIHE0[reihe] + REIHEH[reihe]), (ka, REIHE0[reihe] + REIHEH[reihe])] if ma == mat else None
                    fl.append((q, ma, uv, P['seite'][s]))
                    tri += 2
            # Trittflächen zwischen den Lagen
            for i in range(n - 1):
                A = [P3(t, o, u, d, zl[i + 1]) for u, d in zuege[i]]
                B = [P3(t, o, u, d, zl[i + 1]) for u, d in zuege[i + 1]]
                for d3 in naht(A, B, [p[0] for p in zuege[i]], [p[0] for p in zuege[i + 1]]):
                    fl.append((list(d3), mat, None, P['seite'][s]))
                    tri += 1
            ringe.append([P3(t, o, u, d, zl[-1]) for u, d in zuege[-1]])
            enden.append(ende)
        for c in range(4):  # die Ecken schließen: schräge Stirnfläche und Trittfläche zwischen dem Ende der einen und dem Anfang der nächsten Flanke
            (ta, oa), (tb, ob) = SEITEN[c], SEITEN[(c + 1) % 4]
            pa = lambda i, z: P3(ta, oa, enden[c][i][1][0], enden[c][i][1][1], z)
            pb = lambda i, z: P3(tb, ob, enden[(c + 1) % 4][i][0][0], enden[(c + 1) % 4][i][0][1], z)
            nah = lambda p, q: abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-4
            for i in range(n):
                if not nah(pa(i, 0), pb(i, 0)):
                    fl.append(([pa(i, zl[i]), pb(i, zl[i]), pb(i, zl[i + 1]), pa(i, zl[i + 1])], enden[c][i][3], None, P['seite'][c]))
                    tri += 2
                if i < n - 1:
                    z = zl[i + 1]
                    q = [pa(i, z), pb(i, z)] if not nah(pa(i, 0), pb(i, 0)) else [pa(i, z)]
                    q += [pb(i + 1, z), pa(i + 1, z)] if not nah(pa(i + 1, 0), pb(i + 1, 0)) else [pa(i + 1, z)]
                    if len(q) > 2:
                        fl.append((q, mat, None, P['seite'][c]))
                        tri += len(q) - 2
            if deckel and not nah(pa(n - 1, 0), pb(n - 1, 0)):
                fl.append(([(mitte[0], mitte[1], zl[-1]), pa(n - 1, zl[-1]), pb(n - 1, zl[-1])], mat, None, P['seite'][c]))
                tri += 1
        if deckel:
            c = (mitte[0], mitte[1], zl[-1])
            for s, ring in enumerate(ringe):
                for p, q in zip(ring, ring[1:]):
                    fl.append(([c, p, q], mat, None, P['seite'][s]))
                    tri += 1
        return fl, tri

    fein = 1.
    fl, tri = bau(fein)
    if stufe == 0:
        for _ in range(6):  # Blockgruppen so lang wählen, dass die Zahl der Dreiecke passt
            if abs(tri - dreiecke) < dreiecke * .06:
                break
            fein *= tri / dreiecke
            fl, tri = bau(fein)
    for q, ma, uv, pl in fl:
        N.flaeche(q, ma, uv=uv, plan=pl)
    return tri


def schuttfuss(M, N, P, a, b, hoch, breit, saat, mitte=(0., 0.), mat='schutt', fein=6., innen=1.6):
    """Schutt und Sand am Fuß: ein Wall rund um den Sockel, außen läuft er unter den Boden (damit er auf jedem Gelände aufsitzt)"""
    reihen = [(breit, -4.), (breit * .6, -1.6), (breit * .32, .22), (1.6, .8), (None, 1.1)]  # (Abstand von der Sockelkante, Höhenanteil); die innerste Reihe steckt in der Flanke
    for s, (t, o) in enumerate(SEITEN):
        w, U = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
        m = max(2, int(round(2 * (U + breit) / fein)))
        gitter = []
        for ab, ha in reihen:
            zeile = []
            for j in range(m + 1):
                f = -1 + 2 * j / m
                hoehe = lambda x, y: hoch * (.3 + 1.1 * max(0., .5 + .5 * rausch(x / 23 + saat, y / 23) + .25 * rausch(x / 6, y / 6 + saat))) * (1 + .7 * (1 - f * f))  # in der Mitte der Flanken liegt mehr
                if ab is None:  # so weit hinein, dass der Rand sicher unter den Stufen verschwindet
                    z = 1.1 * hoehe(mitte[0] + t[0] * f * U + o[0] * w, mitte[1] + t[1] * f * U + o[1] * w)
                    ab = -(z * .8 + innen + 1.4)
                    zeile.append((mitte[0] + t[0] * f * (U + ab) + o[0] * (w + ab), mitte[1] + t[1] * f * (U + ab) + o[1] * (w + ab), z))
                    ab = None
                    continue
                u = f * (U + ab)
                x, y = mitte[0] + t[0] * u + o[0] * (w + ab), mitte[1] + t[1] * u + o[1] * (w + ab)
                zeile.append((x, y, ha if ha < 0 else ha * hoehe(x, y)))
            gitter.append(zeile)
        for za, zb in zip(gitter, gitter[1:]):
            for j in range(m):
                N.flaeche([za[j], za[j + 1], zb[j + 1], zb[j]], mat, plan=P['fuss'][s])


def mantel(M, N, P, a, b, H, z_unten, z_oben, stufe, saat, mat='glatt', zacken=7.):
    """Rest der glatten Verkleidung oben an der Chephren-Pyramide: vier Flanken auf der alten Außenlinie, der untere Rand ausgebrochen"""
    r = zufall(saat)
    fein = (2.6, 9., 40.)[stufe]
    nz = max(1, int(round((z_oben - z_unten) / (fein * .8))))
    for s, (t, o) in enumerate(SEITEN):
        w0, U0 = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
        Uu = U0 * (1 - z_unten / H)
        m = max(2, int(round(2 * Uu / fein)))
        gitter = []
        for iz in range(nz + 1):
            zeile = []
            for j in range(m + 1):
                f = -1 + 2 * j / m
                zu = z_unten + (0 if stufe == 2 else zacken * (rausch(f * 4.1 + s * 3.3, saat) * .9 + .5 * rausch(f * 13 + s, saat + 2.7)) * (1 - abs(f) ** 6))  # Unterkante je Spalte
                if stufe == 0:
                    zu = round(zu / 1.05) * 1.05  # ganze Steinlagen
                z = zu + (z_oben - zu) * iz / nz
                k = 1 - z / H
                d = 0. if (stufe == 2 or iz in (0, nz) or j in (0, m)) else r.uniform(-.1, .05)
                zeile.append((t[0] * f * U0 * k + o[0] * (w0 * k + d), t[1] * f * U0 * k + o[1] * (w0 * k + d), z))
            gitter.append(zeile)
        for za, zb in zip(gitter, gitter[1:]):
            for j in range(m):
                N.flaeche([za[j], za[j + 1], zb[j + 1], zb[j]], mat, plan=P['seite'][s])
        if stufe < 2:  # Unterseite: vom ausgebrochenen Rand waagrecht nach innen bis in den Kern
            for j in range(m):
                p, q = gitter[0][j], gitter[0][j + 1]
                N.flaeche([(p[0] - o[0] * 3.5, p[1] - o[1] * 3.5, p[2]), (q[0] - o[0] * 3.5, q[1] - o[1] * 3.5, q[2]), q, p], mat)
    k = 1 - z_oben / H
    N.flaeche([(-a / 2 * k, -b / 2 * k, z_oben), (a / 2 * k, -b / 2 * k, z_oben), (a / 2 * k, b / 2 * k, z_oben), (-a / 2 * k, b / 2 * k, z_oben)], mat, plan=P['oben'])


def prisma(N, poly, y0, y1, mat):
    """Scheibe mit dem Umriss poly = [(x, z), ...] zwischen y0 (Süden) und y1 (Norden)"""
    fl = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if fl > 0:  # die Nordseite soll nach Norden zeigen
        poly = list(reversed(poly))
    v = [N.punkt((x, y1, z)) for x, z in poly]
    h = [N.punkt((x, y0, z)) for x, z in poly]
    N.flaeche(v, mat, kantig=True)
    N.flaeche(list(reversed(h)), mat, kantig=True)
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        N.flaeche([v[j], v[i], h[i], h[j]], mat, kantig=True)


def cheops(lib, aus):
    M = Mal('great-pyramid-of-giza', lib, aus, name='Cheops-Pyramide', gross=8., ao_weite=2.2)
    stoffe(M)
    P0, PN = plaene(M), [plaene(M) for _ in range(3)]
    A, H, TOP = 230.33, 146.6, 138.5
    zl = lagen(1.45, .62, TOP, 11)
    print('Cheops:', len(zl) - 1, 'Lagen')
    # Eingang in der Nordseite: 7,3 m östlich der Mitte ausgebrochen bis hinter die Giebelsteine des alten Eingangs
    YR = A / 2 * (1 - 19.5 / H) - 1.1  # Rückwand der Nische: senkrecht, oben trifft sie die Flanke
    kerben = [(2, -13.2, -1.4, 12., 19.5, ('wand', YR))]
    neben = [((192.8, -33.4), 47., 30.2, 11., 31), ((193.0, -91.8), 48., 30., 13., 32), ((192.0, -143.2), 46.2, 29.6, 19., 33)]  # Lage, Seitenlänge, alte Höhe, heutige Höhe, Saat
    for st in (0, 1, 2):
        N, P = M.netz('cheops%d' % st), P0
        t = pyramide(M, N, P, A, A, H, zl, st, 11, kerben=kerben, dreiecke=24000)
        schuttfuss(M, N, P, A, A, 2.4, 15., 5, fein=(5., 12., 60.)[st])
        if st == 0:
            eingang(N, 7.3, YR)
        for j, ((mx, my), a, h, top, saat) in enumerate(neben):
            P = PN[j]
            pyramide(M, N, P, a, a, h, lagen(1.1, .85, top, saat, 0), st, saat, mitte=(mx, my), einzug=.8, dreiecke=2600, rauh=1.8)
            schuttfuss(M, N, P, a, a, 3.2, 9., saat, mitte=(mx, my), fein=(4., 9., 30.)[st])
        M.stufe(st, N, kaefig=(.5, 1.2, 2.2)[st], packen='CONCAVE')
        print('Stufe', st, 'Kern', t)
    M.fertig(29.979169, 31.134213, 0., wikidata='Q37200', name_lokal='هرم خوفو', deckt=['great-pyramid-of-giza', 'pyramid-g1-a', 'pyramid-g1-b', 'pyramid-g1-c'], sicht=15000)


def chephren(lib, aus):
    M = Mal('pyramid-of-khafre', lib, aus, name='Chephren-Pyramide', gross=8., ao_weite=2.2)
    stoffe(M)
    P = plaene(M)
    A, H, TOP, ZM = 215.25, 143.5, 136.4, 99.
    zl = lagen(1.25, .78, TOP, 21, dick=.1)
    print('Chephren:', len(zl) - 1, 'Lagen')
    # der Kern liegt 1,7 m hinter der alten Außenhaut; ganz oben trägt er noch die glatte Verkleidung
    kappe = lambda z: max(0., 1 - z / H) if z < ZM + 9 else max(0., 1 - z / H) + 1.2 / (A / 2)  # unter der Kappe reicht der Kern bis an sie heran
    for st in (0, 1, 2):
        N = M.netz('chephren%d' % st)
        t = pyramide(M, N, P, A, A, H, zl, st, 21, einzug=1.7, huelle=kappe, dreiecke=24000, rauh=1.5)
        mantel(M, N, P, A, A, H, ZM, TOP, st, 21)
        schuttfuss(M, N, P, A, A, 2.6, 12., 9, fein=(5., 12., 60.)[st])  # der Weg führt 8 m am Fuß vorbei: schmal halten
        M.stufe(st, N, kaefig=(.5, 1.4, 2.6)[st], packen='CONCAVE')
        print('Stufe', st, 'Kern', t)
    M.fertig(29.97599, 31.130737, 0., wikidata='Q208358', name_lokal='هرم خفرع', deckt=['pyramid-of-khafre'], sicht=15000)


def mykerinos(lib, aus):
    M = Mal('pyramid-of-menkaure', lib, aus, name='Mykerinos-Pyramide', gross=8., ao_weite=2.2)
    stoffe(M)
    P0, PN = plaene(M), [plaene(M) for _ in range(3)]
    A, B, H, TOP = 102.2, 104.6, 65.5, 61.5
    zl = lagen(1.3, .95, TOP, 41, dick=.12)
    print('Mykerinos:', len(zl) - 1, 'Lagen')

    def granit(s, u, z0, z1):  # unten stehen noch Lagen der roten Granitverkleidung, lückenhaft; auf der Nordseite am meisten
        if z1 > (12.5 if s == 2 else 9.5):
            return None
        if u is None:
            return True
        hoch = (11.5 if s == 2 else 7.5) * (.55 + .6 * (.5 + .5 * rausch(u / 13 + s * 5.1, 4.7)))
        return ('granit', 1.05) if z0 < hoch else None
    kerben = [(2, -7., 7., 21., 33., 3.2), (2, -4.8, 4.8, 16.5, 38., 5.4), (2, -2.6, 2.6, 12.5, 43., 7.6)]  # die Bresche in der Nordseite (Abbruchversuch von 1196)
    stufig = lambda z: (1., .78, .57, .37)[min(3, int(z / 5.6))] - .03 * ((z % 5.6) / 5.6)  # Nebenpyramiden b und c: vier Stufen
    neben = [((4.05, -98.5), 44., 28.4, 25.5, 51, None), ((-43.6, -97.6), 31.2, 21.2, 20.6, 52, stufig), ((-88.8, -99.2), 31.2, 21.2, 19.2, 53, stufig)]
    for st in (0, 1, 2):
        N, P = M.netz('mykerinos%d' % st), P0
        t = pyramide(M, N, P, A, B, H, zl, st, 41, einzug=1.2, kerben=kerben, dreiecke=20000, verkl=granit, rauh=1.2)
        schuttfuss(M, N, P, A, B, 2.6, 12., 14, fein=(4., 10., 50.)[st])
        for j, ((mx, my), a, h, top, saat, hu) in enumerate(neben):
            P = PN[j]
            pyramide(M, N, P, a, a, h, lagen(1.05, .9, top, saat, 0), st, saat, mitte=(mx, my), einzug=.5, huelle=hu, dreiecke=2400, rauh=1.6)
            schuttfuss(M, N, P, a, a, 2.4, 8., saat, mitte=(mx, my), fein=(4., 9., 30.)[st])
        M.stufe(st, N, kaefig=(.5, 1.4, 2.6)[st], packen='CONCAVE')
        print('Stufe', st, 'Kern', t)
    M.fertig(29.97251, 31.128261, 0., wikidata='Q238623', name_lokal='هرم منقرع', deckt=['pyramid-of-menkaure', 'pyramid-g3-a', 'pyramid-g-iiib', 'pyramid-g-iiic'], sicht=12000)


# ---------- Sphinx ----------
def _sphinx_koerper(M):
    """Rumpf und Kopf als fein vernetzte Urbilder: aus runden Grundkörpern zu einer Haut verschmolzen, dann Gesicht, Schichten und Mauerwerk
    hineingeformt. Blick nach Osten (+x), Boden der Grube bei z = 0, Mitte des Rumpfs im Ursprung. Echte Maße: 73 m lang, 19 m breit,
    20 m hoch; Rücken waagrecht bei 12 m, Vorderpranken 15 m lang, Kopf 6 m hoch und ohne Tuch 4,3 m breit."""
    K = M.koerper
    L = lambda m, g: K('walze', m, (g[2], g[1], g[0]), dreh=(0, 90., 0))  # liegende Walze: g = (Länge x, Breite y, Höhe z)
    teile = [L((-6.5, 0, 7.3), (53., 12.2, 9.6)),  # Rumpf: lang gestreckt, Rücken waagrecht
             K('kasten', (-6.5, 0, 3.4), (53., 11.4, 6.8)),  # Flanken senkrecht bis zum Boden
             K('kugel', (-31.5, 0, 6.2), (10., 12.6, 12.)),  # Hinterteil
             K('kugel', (18.2, 0, 7.4), (9.6, 10.2, 14.6)),  # Brust, steigt steil zum Hals
             K('kugel', (21.0, 0, 10.2), (4.8, 6.4, 6.6))]  # Brustbein
    for s in (-1, 1):
        teile += [K('kugel', (-23., s * 5.5, 5.6), (21., 8.4, 11.2)),  # Schenkel
                  K('kasten', (-20.5, s * 8.3, 1.6), (18., 2.8, 3.2)), K('kugel', (-11.4, s * 8.3, 1.6), (3.6, 3.0, 3.2)),  # Hinterlauf flach am Boden
                  K('kugel', (13.5, s * 4.7, 6.4), (12., 6.2, 11.)),  # Schulter
                  K('kugel', (17.6, s * 3.3, 11.2), (6., 5.4, 5.6)),  # Schulterpolster unter dem Lappen des Kopftuchs
                  K('kugel', (21.5, s * 4.2, 3.2), (8., 3.5, 6.0)),  # Ellbogen
                  K('kasten', (29., s * 4.25, 1.7), (15.4, 3.4, 3.4)),  # Vorderpranke: 15 m gerade nach vorn
                  K('kugel', (36.4, s * 4.25, 1.75), (3.6, 3.7, 3.4))]  # Zehen
    rumpf = M.verschmelze(teile, .2, 2)
    rumpf.name = 'rumpf'
    kt = [K('kugel', (20.0, 0, 17.0), (4.7, 4.4, 6.0), teilung=4),  # Schädel
          K('kugel', (20.35, 0, 15.5), (3.7, 3.3, 3.4), teilung=4),  # Kiefer und Kinn: schmaler als der Schädel
          K('walze', (18.5, 0, 13.0), (4.2, 4.6, 3.8)),  # kurzer Hals
          K('kugel', (18.9, 0, 18.3), (6.2, 6.0, 3.8), teilung=4),  # Kopftuch: Kappe
          K('kugel', (18.0, 0, 16.4), (4.4, 7.4, 7.8), teilung=4),  # Kopftuch: runde Haube hinter Ohren und Gesicht, eine Fläche vom Scheitel bis zur Schulter
          K('kasten', (16.5, 0, 15.2), (2.2, 5.6, 7.0), dreh=(0, 20., 0)),  # fällt hinter dem Kopf auf den Nacken
          K('kugel', (22.0, 0, 18.8), (.7, .55, .7), teilung=2)]  # Stumpf der Stirnschlange
    for s in (-1, 1):
        kt += [K('kasten', (18.45, s * 3.0, 15.5), (2.3, 1.5, 5.0), dreh=(s * 14., 0, 0)),  # Seitenlappen: fällt vom Scheitel hinter dem Ohr herab, nach unten ausgestellt, vorn glatt
               K('kasten', (18.4, s * 3.5, 13.2), (2.4, 2.1, 3.8), dreh=(s * 18., 0, 0)),  # breiter auf der Schulter, mit dem Hals verwachsen
               K('kugel', (20.1, s * 2.5, 17.3), (1.15, .95, 2.3), teilung=2)]  # Ohr: groß, hoch, vor dem Tuch
    kopf = M.verschmelze(kt, .09, 2)
    kopf.name = 'kopf'
    r = zufall(77)
    nb = 44  # Felsbänke von je 0,7 m: harte stehen vor, weiche sind tief ausgewaschen
    hart = np.where(r.random(nb) < .42, r.uniform(0., .3, nb), r.uniform(.78, 1., nb))
    hart[:5] = 1.
    bank = lambda z: np.interp(z / .7, np.arange(nb), hart)
    g = lambda v, m, s: np.exp(-((v - m) / s) ** 2)

    def rumpf_fn(co, no):
        x, y, z = co[:, 0].copy(), co[:, 1].copy(), co[:, 2].copy()
        zz = z + .25 * np.sin(x / 11.) + .15 * np.sin(y / 5. + 1.)
        seite = np.clip(1.25 - np.abs(no[:, 2]) * 1.7, 0, 1)  # nur an steilen Flächen
        mauer_h = 3.3 + .5 * np.sin(x / 5.)  # bis hier reicht das Mauerwerk der Restaurierungen (wie in _sphinx_stoff)
        frei = np.clip((z - mauer_h) / .8, 0, 1) * np.clip(1 - (z - 11.3) / 1., 0, 1)
        brust = np.clip((x - 12.) / 8., 0, 1)  # vorn an der Brust am stärksten ausgewittert
        tief = (1 - bank(zz)) * (.5 + .45 * brust) * frei * seite
        tief += .1 * frei * seite * np.clip(np.sin(x * 1.1 + 3 * np.sin(z * .8)) * np.sin(y * .9 + z) - .55, 0, 1) * 3  # senkrechte Risse
        h = no.copy()
        h[:, 2] = 0.
        co -= h * tief[:, None]
        co += h * (np.where(z < 1.3, .42, np.where(z < mauer_h - .15, .2, 0.)) * seite)[:, None]  # Mauerwerk steht in zwei Stufen vor dem Fels
        for s in (-1, 1):  # Zehen der Vorderpranken
            dy = y - s * 4.25
            rille = sum(g(dy, c, .13) for c in (-.9, 0., .9)) * np.clip((x - 33.6) / 1.4, 0, 1) * .34  # drei Rillen = vier Zehen
            co -= no * (rille * ((x > 33.6) & (np.abs(dy) < 1.9) & (z < 3.7)))[:, None]
        co[:, 2] = np.maximum(co[:, 2], -.6)
        return co
    M.forme(rumpf, rumpf_fn)

    def kopf_fn(co, no):
        x, y, z = co[:, 0].copy(), co[:, 1].copy(), co[:, 2].copy()
        # Gesicht als Fläche x = Profil(z) - Wölbung(y) + Züge. Vorn flach, erst an den Wangen biegt es nach hinten (keine Kugel).
        zp = [14.2, 14.6, 14.95, 15.3, 15.46, 15.62, 15.78, 16.0, 16.5, 17.0, 17.32, 17.7, 17.95, 18.3, 18.6]
        xp = [21.5, 22.0, 22.26, 22.22, 22.3, 22.33, 22.36, 22.3, 22.24, 22.2, 22.18, 22.26, 22.28, 22.2, 22.0]
        d = np.zeros_like(x)
        for s in (-1, 1):
            ey = y - s * 1.05
            d -= .34 * g(ey, 0., .56) * g(z, 17.36, .24)  # Augenhöhle: tief unter der Braue
            d += .15 * g(ey, 0., .36) * g(z, 17.33 + .06 * ey * s, .1)  # Augapfel: mandelförmig, außen leicht gehoben
            lid = np.abs(ey) < .62
            d += .06 * g(z, 17.5 - .2 * (ey / .62) ** 2, .04) * lid  # oberes Lid als Wulst
            d -= .035 * g(z, 17.13 + .14 * (ey / .62) ** 2, .04) * lid  # unteres Lid
            d += .24 * g(y, s * 1.15, .7) * g(z, 17.84 - .12 * ((np.abs(y) - 1.05) / .9) ** 2, .12)  # Brauenwulst, über der Nasenwurzel unterbrochen
            d += .2 * g(y, s * 1.5, .5) * g(z, 16.8, .34)  # hohe Wangenknochen
            d += .07 * g(y, s * 1.3, .55) * g(z, 16.2, .45)  # Wange
            d -= .1 * g(y, s * .8, .18) * g(z, 16.2, .42)  # Falte neben der Nase
            d -= .1 * g(y, s * 1.16, .13) * g(z, 15.66, .11)  # Mundwinkel
            d -= .12 * g(y, s * .22, .1) * g(z, 16.22, .09)  # Nasenloch als Mulde in der Bruchfläche
        t = np.clip((17.6 - z) / 1.5, 0, 1)  # abgebrochene Nase: breiter Stumpf mit flacher Bruchfläche, von der Nasenwurzel nach unten breiter
        d += (.08 + .2 * t) * np.clip((1. - np.abs(y) / (.24 + .44 * t)) * 2.5, 0, 1) * np.clip((z - 16.05) / .12, 0, 1) * np.clip((17.65 - z) / .3, 0, 1)
        zm = z - .04 * y * y  # Mundwinkel leicht gehoben
        la = np.clip(1. - (y / 1.1) ** 2, 0, 1)  # Lippen laufen zu den Mundwinkeln spitz aus
        d += la * (.17 * g(zm, 15.82 + .03 * g(y, 0., .25), .05 + .06 * la) + .2 * g(zm, 15.43, .06 + .09 * la)) - la ** .6 * .13 * g(zm, 15.64, .04)  # volle, geschlossene Lippen
        d -= .04 * g(y, 0., .13) * g(z, 15.98, .1)  # Rinne unter der Nase
        d += .22 * g(z, 14.95, .28) * g(y, 0., .85)  # kräftiges Kinn, kein Bart
        hw = np.interp(z, [14.4, 15.2, 16.8, 18.6], [.75, 1.35, 2.05, 2.05])  # halbe Breite des Gesichts: vom Wangenknochen zum Kinn schmaler
        xf = np.interp(z, zp, xp) - .035 * y * y - .045 * y ** 4 - .7 * np.clip((np.abs(y) - hw) / .7, 0, 1) ** 2 + d
        w = np.clip((2.25 - np.abs(y)) / .4, 0, 1) * np.clip((z - 14.25) / .3, 0, 1) * np.clip((18.62 - z) / .12, 0, 1) * np.clip((no[:, 0] - .1) / .3, 0, 1) * (x > 20.5)
        x = x + w * (xf - x)
        x = x + .13 * np.clip((z - 18.5) / .06, 0, 1) * np.clip((19.0 - z) / .08, 0, 1) * (x > 20.4) * (np.abs(y) < 2.9) * np.clip(no[:, 0] * 2, 0, 1)  # Stirnband des Kopftuchs: klare Kante über der Stirn
        x = x + .012 * np.sin(z * (2 * math.pi / .3)) * ((np.abs(y) > 2.45) & (z > 13.2) & (z < 19.3) & (no[:, 0] > .6))  # Streifen der Lappen: nur flach eingeritzt
        ohr = (np.abs(y) > 2.45) & (x > 19.5) & (x < 20.7) & (z > 16.3) & (z < 18.4)
        co[:, 1] -= np.sign(y) * .16 * g(x, 20.15, .22) * g(z, 17.4, .55) * ohr  # Mulde der Ohrmuschel
        co[:, 2] = np.where(z > 19.55, 19.55 + (z - 19.55) * .35, z)  # Scheitel des Kopftuchs flach
        co[:, 0] = x
        # Verwitterung: schmale Bänder, am Hals stark (der ist tief ausgewittert)
        zz = z + .1 * np.sin(y * 1.3) + .1 * np.sin(x * .9)
        hals = np.clip(1 - np.abs(z - 13.5) / 1.3, 0, 1)
        tief = (1 - bank(zz + 9.3)) * (.04 + .3 * hals) * np.clip(1.2 - np.abs(no[:, 2]) * 1.6, 0, 1) * (1 - w)
        co -= no * tief[:, None]
        return co
    M.forme(kopf, kopf_fn)
    return rumpf, kopf


def _sphinx_stoff(p, n):
    """Material nach Ort: unten und an den Pfoten das helle Mauerwerk der Restaurierungen, oben der gebankte Fels, Kopf aus härterem Stein"""
    x, y, z = p[0], p[1], p[2]
    if z > 12.6 and x > 15.3:
        return 'kopf'
    if (x > 16.5 and z < 5.6 and abs(y) > 2.5) or z < 3.3 + .5 * math.sin(x / 5.) or (abs(y) > 6.5 and z < 4.6 and x < -8) or (x < -31 and z < 6.5):
        return 'mauer'
    return 'fels'


def _sphinx_gehege(M, st):
    """Die Grube: Felsboden, an drei Seiten senkrecht abgearbeitete Felswände (im Westen 8 m, nach Osten niedriger), außen fällt das Gelände
    unter den Boden ab. Nach Osten offen zum Sphinxtempel: Mauerreste aus großen Kernblöcken in ordentlichen Lagen, im Hof zwei Reihen Pfeilerstümpfe.
    Zwischen den Pranken die Traumstele."""
    N = M.netz('gehege%d' % st)
    fein = (4., 9., 30.)[st]
    P_oben = M.plan((0, 0, 1.))
    N.flaeche([(-44, -17, 0), (38, -17, 0), (38, 19, 0), (-44, 19, 0)], 'grund', plan=P_oben)

    def wand(a, b, h0, h1, tief, aussen, saat, plan):
        """Felswand von a nach b (innen ist links): fast senkrecht mit leichtem Anzug, oben eine ebene Kante der Breite tief, dahinter Böschung bis unter den Boden"""
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        m = max(1, int(round(l / fein)))
        dx, dy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        nx, ny = dy, -dx  # rechts = außen
        reihen = []
        for j in range(m + 1):
            f = j / m
            px, py, h = a[0] + dx * l * f, a[1] + dy * l * f, h0 + (h1 - h0) * f
            k = (lambda q: rausch(px / 9 + saat, py / 9 + q)) if st < 2 else (lambda q: 0.)
            P2 = lambda ab, z: (px + nx * ab, py + ny * ab, z)
            reihen.append([P2(-.15, -1.5), P2(.0, 0.), P2(.3 + .12 * k(1.), h * .55), P2(.55 + .15 * k(2.), h * (1 + .03 * k(3.))),
                           P2(tief, h * (1 + .04 * k(4.))), P2(tief + aussen * .45, h * .45), P2(tief + aussen, -3.5)])
        for r0, r1 in zip(reihen, reihen[1:]):
            for i in range(6):
                N.flaeche([r0[i], r0[i + 1], r1[i + 1], r1[i]], 'fels' if i < 3 else 'grund', plan=plan if i < 3 else P_oben)
    wand((-44, 19), (-44, -17), 8.2, 7.8, 5., 16., 1.3, M.plan((1., 0, .15)))  # Westen
    wand((38, 19), (-44, 19), 5.4, 8.2, 4., 16., 2.6, M.plan((0, -1., .15)))  # Norden
    wand((-44, -17), (38, -17), 3.6, 2.2, 3., 9., 3.9, M.plan((0, 1., .15)))  # Süden: niedriger, damit man vom Aufweg daneben in die Grube sieht
    # Traumstele (roter Granit) zwischen den Pranken
    bogen = [(-1.05, -.3), (-1.05, 2.55)] + [(-1.05 * math.cos(math.pi * k / 8), 2.55 + 1.05 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(1.05, 2.55), (1.05, -.3)]  # 2,1 m breit, 3,6 m hoch, oben gerundet
    N.flaeche([(23.2, y, z) for y, z in reversed(bogen)], 'granit', kantig=True)  # Schauseite nach Osten
    N.flaeche([(22.65, y, z) for y, z in bogen], 'granit', kantig=True)
    for (ya, za), (yb, zb) in zip(bogen, bogen[1:]):
        N.flaeche([(23.2, ya, za), (23.2, yb, zb), (22.65, yb, zb), (22.65, ya, za)], 'granit')
    if st < 2:
        N.quader(22.4, -1.3, -.2, 23.4, 1.3, .35, 'mauer', ohne='u')

    def mauer(x0, y0, x1, y1, lage2=((0., 1.),), lage3=()):
        """Mauerzug aus Kernblöcken in Lagen von 1,5 m: die unterste ganz, darüber nur die genannten Abschnitte (Anteile der Länge)"""
        lang = x1 - x0 > y1 - y0
        L0, L1 = (x0, x1) if lang else (y0, y1)

        def stueck(a, b, z0, z1, e):
            p, q = L0 + (L1 - L0) * a + (e if a else 0), L0 + (L1 - L0) * b - (e if b < 1 else 0)
            if lang:
                N.quader(p, y0 + e, z0, q, y1 - e, z1, 'block', ohne='u')
            else:
                N.quader(x0 + e, p, z0, x1 - e, q, z1, 'block', ohne='u')
        if st == 2:
            return stueck(0., 1., -1.5, 2.6, 0.)
        stueck(0., 1., -1.5, 1.5, 0.)
        for a, b in lage2:
            stueck(a, b, 1.5, 3.0, .12)
        for a, b in lage3:
            stueck(a, b, 3.0, 4.5, .26)
    X0, X1, Y0, Y1, D = 44., 86., -31., 17., 4.2
    mauer(X0, Y0, X1, Y0 + D, ((0., .62), (.74, 1.)), ((.05, .34),))  # Süden
    mauer(X0, Y1 - D, X1, Y1, ((0., 1.),), ((.1, .5), (.68, .9)))  # Norden
    mauer(X0, Y0 + D, X0 + D, Y1 - D, ((0., .38), (.62, 1.)), ((0., .2), (.8, 1.)))  # Westen, zur Sphinx: in der Mitte niedrig
    mauer(X1 - D, Y0 + D, X1, -15., ((0., 1.),), ((0., .6),))  # Osten: drei Stücke, dazwischen die beiden Eingänge
    mauer(X1 - D, -10., X1, 3., ((0., 1.),), ((.25, .75),))
    mauer(X1 - D, 8., X1, Y1 - D, ((0., 1.),))
    if st < 2:  # Pfeilerstümpfe um den Hof, in zwei Reihen
        for i in range(6):
            x = X0 + 9.2 + i * 4.7
            for y, hoch in ((-19.5, (3., 3., 1.5, 3., 1.5, 3.)[i]), (3.5, (3., 1.5, 3., 3., 3., 1.5)[i])):
                N.quader(x, y, -1.5, x + 2., y + 2., hoch, 'block', ohne='u')
    # Boden des Tempels, ringsum fällt er unter das Gelände
    a, b, c, d = (38., Y0 - 2.), (X1 + 2., Y0 - 2.), (X1 + 2., Y1 + 2.), (38., Y1 + 2.)
    N.flaeche([(a[0], a[1], -.02), (b[0], b[1], -.02), (c[0], c[1], -.02), (d[0], d[1], -.02)], 'grund', plan=P_oben)
    for (p, q), (ox, oy) in (((a, b), (0, -1)), ((b, c), (1, 0)), ((c, d), (0, 1))):
        N.flaeche([(p[0] + ox * 5, p[1] + oy * 5, -2.5), (q[0] + ox * 5, q[1] + oy * 5, -2.5), (q[0], q[1], -.02), (p[0], p[1], -.02)], 'grund', plan=P_oben)
    return N


def sphinx(lib, aus):
    M = Mal('the-great-sphinx', lib, aus, name='Große Sphinx von Gizeh', gross=3., ao_weite=3.5, glatt=50.)
    sand = (.30, .24, .16)
    schicht = lambda k, c: k.mix(k.mal(k.spanne(k.rauschen(.5, 3, sx=.05, sz=.05, sy=1., versatz=7.7), .46, .68, 0, 1, weich=True), .5), c, (.15, .11, .065))
    M.foto('fels', 'cliff_side', 7., einfarbig=True, hell=.34, farbe=(1.22, 1., .72), var=.16, schmutz=.45, dreck=(.12, .09, .06), streifen=.35, patina=.2, kante=0, mehr=schicht, dichte=1.3)
    M.foto('kopf', 'Rock029', 5., einfarbig=True, hell=.30, farbe=(1.26, 1., .70), var=.14, schmutz=.5, dreck=(.10, .075, .05), streifen=.45, patina=.25, kante=0, nk=.6, dichte=2.6)  # feinkörniger, ruhiger Fels: im Gesicht soll die Form sprechen, nicht ein Fleckenmuster
    M.foto('mauer', 'sandstone_blocks_05', 2.4, einfarbig=True, hell=.47, farbe=(1.15, 1., .78), var=.1, schmutz=.4, dreck=sand, streifen=.2, kante=0, dichte=1.2)
    M.foto('grund', 'rocky_trail', 3., einfarbig=True, hell=.42, farbe=(1.16, 1., .78), var=.1, schmutz=.2, dreck=sand, streifen=0, kante=0, dichte=.4)
    M.foto('block', 'large_sandstone_blocks_01', 6., einfarbig=True, hell=.40, farbe=(1.18, 1., .76), var=.14, schmutz=.4, dreck=sand, streifen=.25, patina=.25, kante=.03, dichte=.6)
    M.foto('granit', 'Granite002B', 1.5, hell=.19, farbe=(1.5, .8, .66), var=.15, schmutz=.3, dreck=sand, streifen=.2, kante=.02, dichte=1.)
    M.winkel = 80.  # runder Fels: lieber wenige, etwas verzerrte Inseln als tausend winzige
    rumpf, kopf = _sphinx_koerper(M)
    M.material(rumpf, _sphinx_stoff)
    M.material(kopf, _sphinx_stoff)
    urbild = [rumpf, kopf, M.objekt(_sphinx_gehege(M, 0), 'gehege')]
    for st, (nr, nk) in enumerate(((22000, 9000), (3600, 2200), (520, 300))):
        N = M.netz('sphinx%d' % st)
        N.aus(M.dezimiere(rumpf, nr, 'r%d' % st), _sphinx_stoff)
        N.aus(M.dezimiere(kopf, nk, 'k%d' % st), _sphinx_stoff)
        M.stufe(st, [N, _sphinx_gehege(M, st)], quelle=urbild, kaefig=(.22, .55, 1.3)[st])
    lon = lambda x: 31.137656 + x / (111320 * math.cos(R(29.975282)))
    lat = lambda y: 29.975282 + y / 110950
    M.fertig(29.975282, 31.137656, 0., wikidata='Q130958', name_lokal='أبو الهول', deckt=['the-great-sphinx', 'sphinx-temple-of-giza'], sicht=5000,
             grund=[[lon(-66), lat(-31)], [lon(93), lat(-38)], [lon(93), lat(40)], [lon(-66), lat(40)]],
             mulde={'grund': [[lon(-44), lat(-17)], [lon(38), lat(-17)], [lon(38), lat(19)], [lon(-44), lat(19)]], 'tiefe': 0.})


def eingang(N, x, y):
    """Der alte Eingang vor der Rückwand y der Nische: zwei Lagen gegeneinander gelehnter Giebelsteine über Sturz und dunklem Schacht"""
    for dz, dy in ((0., 0.), (1.3, -.5)):
        for seite in (-1, 1):
            prisma(N, [(x + seite * 3.4, 15.0 + dz), (x + seite * 2.4, 14.5 + dz), (x, 17.3 + dz), (x, 18.6 + dz)], y - 1.5 + dy, y + 1.5 + dy, 'stein')
    prisma(N, [(x - 2.7, 13.5), (x + 2.7, 13.5), (x + 2.7, 14.7), (x - 2.7, 14.7)], y - 1.5, y + 1.25, 'stein')
    prisma(N, [(x - 2.7, 11.0), (x - .65, 11.0), (x - .65, 13.5), (x - 2.7, 13.5)], y - 1.5, y + 1.1, 'stein')
    prisma(N, [(x + .65, 11.0), (x + 2.7, 11.0), (x + 2.7, 13.5), (x + .65, 13.5)], y - 1.5, y + 1.1, 'stein')
    N.quader(x - .7, y - .5, 11.0, x + .7, y + .25, 13.5, 'dunkel')


if __name__ == '__main__':
    a = argumente()
    was = a[2].split(',') if len(a) > 2 else ['cheops', 'chephren', 'mykerinos', 'sphinx']
    for w in was:
        globals()[w](a[0], a[1])
