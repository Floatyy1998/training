# Wahrzeichen Gizeh: Cheops-Pyramide mit den drei Königinnenpyramiden, Chephren-Pyramide mit dem Rest der glatten Verkleidung,
# Mykerinos-Pyramide mit Granitsockel, Bresche und drei Nebenpyramiden, die Sphinx in ihrer Grube mit den Tempelruinen davor.
# Aufruf: blender -b --factory-startup -P mark_gizeh.py -- <Texturensammlung> <Ausgabeordner> [cheops,chephren,mykerinos,sphinx]
import math, os, sys
import bmesh, bpy
import numpy as np
from mathutils import noise, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_ruine as RU  # noqa: E402
from mark import Mal, argumente, zufall, R  # noqa: E402

# Seiten gegen den Uhrzeigersinn: (Laufrichtung t, Außenrichtung o) für Süd, Ost, Nord, West; es gilt t x oben = o
SEITEN = [((1, 0), (0, -1)), ((0, 1), (1, 0)), ((-1, 0), (0, 1)), ((0, -1), (-1, 0))]
rausch = lambda x, y, z=0.: noise.noise(Vector((x, y, z)))  # -1 bis 1


def stoffe(M):
    sand = (.32, .225, .125)
    # Stein heller und weniger satt als bis 28.12.: in der Welt maß die Cheops-Flanke Sättigung 41 %, Helligkeit 139; Fotos zeigen 21 bis 33 % und 161 bis 213
    M.foto('stein', 'sandstone_blocks_05', 3., steine=True, hell=.45, farbe=(1.36, 1., .60), var=.11, schmutz=.3, dreck=sand, streifen=.12, patina=.1, kante=.03)
    M.foto('schutt', 'rocky_trail', 2.5, einfarbig=True, streu=True, hell=.47, farbe=(1.32, 1., .62), var=.12, schmutz=.2, dreck=sand, streifen=0, kante=0)  # Schutt und Sand im Ton des Gesteins, kein grauer Teller
    M.foto('fuss', 'rocky_trail', FUSS, einfarbig=True, streu=True, saum=(1.0, 2.6), lose=2, hell=.38, farbe=(1.30, 1., .57), var=.14, schmutz=.2, dreck=sand, streifen=0, kante=0)  # derselbe Schutt am Fuß, läuft nach außen durchsichtig aus
    M.foto('lose', 'cliff_side', 3., einfarbig=True, streu=True, rau=1.15, lose=1, hell=.44, farbe=(1.34, 1., .62), var=.16, schmutz=.35, dreck=(.30, .22, .135), streifen=0, kante=.02)  # verstürzte Blöcke am Fuß: jeder setzt sich in der Welt für sich auf den Boden
    def mantelton(k, c):  # Plattenlagen als feine, unterbrochene Linien, dazu große, rauere, dunklere Flecken: so sieht man die Verkleidung vom Boden aus
        c = k.mix(k.mal(k.spanne(k.rauschen(.31, 4., sx=.10, sz=.10, sy=1., versatz=4.4), .5, .8, 0, 1, weich=True), .22), c, (.24, .19, .14))
        return k.mix(k.mal(k.spanne(k.rauschen(.13, 5., sy=1.7, versatz=9.1), .48, .72, 0, 1, weich=True), .38), c, (.28, .215, .145))
    M.foto('glatt', 'Rock019', 5., einfarbig=True, streu=True, nk=.7, rau=1.5, hell=.53, farbe=(1.25, 1., .69), var=.14, schmutz=.35, dreck=(.18, .13, .085), streifen=.55, patina=.25, kante=.02, mehr=mantelton)
    M.foto('granit', 'Granite002B', 1.5, steine=True, hell=.23, farbe=(1.32, .96, .74), var=.18, schmutz=.3, dreck=sand, streifen=.15, patina=.2, kante=.04)
    M.farbton('dunkel', (.012, .011, .010), rau=.95, schmutz=0, var=0, streifen=0, kante=0)


FUSS = 2.5  # Kachelbreite des Schuttfußes; davon hängt sein durchsichtiger Rand ab


# ---------- Quaderwerk: dieselbe Rechnung wie markH/markB in src/welt/worldmark.ts, nur gemeinsam ändern ----------
def wurf(a, b):
    h = (a * 374761393 + b * 668265263) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 65535) / 65535


blockbreite = lambda lage: 1.1 + .55 * wurf(7919, lage)                       # mittlere Breite der Blöcke einer Lage (in Lagenhöhen)
fuge = lambda k, lage: (k + (wurf(k, lage) - .5) * .76) * blockbreite(lage)   # Lage der Fuge Nummer k (in Lagenhöhen)


def ein_stein(r):
    """uv eines Vierecks (unten links, unten rechts, oben rechts, oben links), das genau einen Block zeigt"""
    lage, k = int(r.integers(1, 90)), int(r.integers(-60, 60))
    a, b = fuge(k, lage), fuge(k + 1, lage)
    a, b = a + .14 * (b - a), b - .14 * (b - a)  # ohne die Fugen ringsum, sonst hat jeder lose Block dunkle Umrisse
    return [(a, lage + .16), (b, lage + .16), (b, lage + .86), (a, lage + .86)]


def brocken(N, r, x, y, z, bx, by, bz, mat='stein'):
    """Ein verstürzter Block: ungleichmäßiger Quader, verdreht und leicht gekippt, ohne Unterseite. x, y, z: Mitte der Unterseite"""
    w, k1, k2 = r.uniform(0, 6.3), r.normal(0, .12), r.normal(0, .12)
    e = []
    for sz in (0, 1):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = 1 - .16 * sz
            px, py, pz = sx * bx / 2 * q * r.uniform(.8, 1.08), sy * by / 2 * q * r.uniform(.8, 1.08), sz * bz * r.uniform(.78, 1.05)
            pz += px * k1 + py * k2
            e.append((x + px * math.cos(w) - py * math.sin(w), y + px * math.sin(w) + py * math.cos(w), z + pz))
    for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
        N.flaeche([e[i] for i in q], mat, uv=ein_stein(r), kantig=True)


def plaene(M):
    """Abwickelrichtungen einer Pyramide: je Seite schräg von außen oben (Stirn- und Trittflächen der Stufen bekommen beide Platz), Schuttfuß je Seite von oben"""
    c, s = math.cos(R(38)), math.sin(R(38))
    return {'seite': [M.plan((o[0] * c, o[1] * c, s)) for _, o in SEITEN], 'fuss': [M.plan((0, 0, 1.)) for _ in SEITEN], 'oben': M.plan((0, 0, 1.))}


def lagen(h0, h1, hoehe, saat, dick=.07, tief=2):
    """Höhen der Steinlagen von unten: unten dick (h0), rasch dünner bis h1, dazwischen einzelne dicke Lagen. tief: so viele Lagen stecken unter dem Boden,
    damit auf unebenem Gelände nirgends eine Lücke entsteht"""
    r, z = zufall(saat), [0.]
    while z[-1] < hoehe - .35:
        f = z[-1] / hoehe
        h = (h1 + (h0 - h1) * math.exp(-f * 9)) * r.uniform(.86, 1.16) * (1.45 if r.random() < dick else 1.)
        z.append(min(hoehe, z[-1] + h))
    if hoehe - z[-2] < .3 and len(z) > 2:
        z.pop(-2)
    return [-h0 * 1.05 * (tief - i) for i in range(tief)] + z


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


def stutzen(pts, seg, unten, luft=.08):
    """Schiebt den Linienzug einer Lage dort zurück, wo er über die Lage darunter hinausragen würde: sonst sieht man von unten die Kante als langen Streifen.
    pts, unten: [(u, Abstand)]; seg: Material je Abschnitt"""
    ua, da = [p[0] for p in unten], [p[1] for p in unten]
    frei = lambda u: float(np.interp(u, ua, da)) - luft
    us, ds = [p[0] for p in pts], [p[1] for p in pts]
    dazu = [u for u in ua if us[0] + .05 < u < us[-1] - .05 and float(np.interp(u, us, ds)) > frei(u) and min(abs(u - q) for q in us) > .03]
    neu, sn = [pts[0]], []
    for k in range(len(pts) - 1):
        for u in dazu:
            if us[k] < u < us[k + 1]:
                neu.append((u, frei(u)))
                sn.append(seg[k])
        neu.append(pts[k + 1])
        sn.append(seg[k])
    return [neu[0]] + [(u, min(d, frei(u))) for u, d in neu[1:-1]] + [neu[-1]], sn


def pyramide(M, N, P, a, b, H, zl, stufe, saat, mitte=(0., 0.), mat='stein', einzug=1.1, kerben=(), huelle=None, dreiecke=50000, verkl=None, rauh=1., deckel=True, ver=0, sockel=None, geroell=0):
    """Stufenkern einer Pyramide. a, b: Seitenlängen Ost-West und Nord-Süd; H: Höhe der gedachten Spitze; zl: Lagenhöhen aus lagen().
    stufe 0: jede Lage in ungleich tief abgewitterte Blockgruppen zerlegt, die Versätze liegen auf den Fugen, die auch die Seite zeichnet; 1, 2: glatte Flanken.
    kerben: (Seite, u0, u1, z0, z1, Tiefe) = Ausbrüche. huelle(z) -> Anteil der halben Breite (sonst gerade Flanke).
    verkl(seite, u, z0, z1) -> (Material, Vorsprung) oder None: Reste einer Verkleidung vor dem Kern (je Blockgruppe gefragt).
    sockel: (Material, Höhe) = dasselbe vereinfacht für die glatten Flanken. ver: ganze Blöcke Versatz, damit Nebenpyramiden andere Steine zeigen. geroell: lose Blöcke auf den Stufen."""
    r, n = zufall(saat), len(zl) - 1
    fr = huelle or (lambda z: max(0., 1 - z / H))
    wx = [max(.4, a / 2 * fr(z) - einzug) for z in zl[1:]]  # halbe Breite jeder Lage an ihrer Oberkante
    wy = [max(.4, b / 2 * fr(z) - einzug) for z in zl[1:]]
    start = len(N.f)
    P3 = lambda t, o, u, d, z: (mitte[0] + t[0] * u + o[0] * d, mitte[1] + t[1] * u + o[1] * d, z)
    nr = lambda s, i: i if s % 2 == 0 else i - (n + 3)  # Nummer der Lage: nur benachbarte Seiten müssen verschieden sein, gegenüberliegende sieht man nie zugleich
    if stufe >= 1:
        # Glatte Flanken: Blöcke und Lagen zeichnet die Seite nach denselben Nummern wie auf den Stufen (in der Ferne gemittelt, flimmert nicht), das Relief ist gebacken.
        # Die Abschnitte enden auf ganzen Lagen, so darf jeder seine eigene Blockbreite haben. Stufe 1: die Eckkanten sind leicht ausgebrochen, beide Flanken teilen sich die Punkte.
        m, r2 = min(n, 14 if stufe == 1 else 3), zufall(saat + 100)
        idx = sorted(set(int(round(n * (j / m) ** (1. if stufe == 1 else 1.6))) for j in range(m + 1)))
        if sockel:
            idx = sorted(set(idx + [min(range(n + 1), key=lambda i: abs(zl[i] - sockel[1]))]))
        m = len(idx) - 1
        halb = lambda w, i: w[0] + (w[0] - w[1]) * .5 if i == 0 else w[i - 1] - ((w[i - 1] - w[i]) * .5 if i < n else 0.)
        kanten = []
        for c in range(4):
            oa, ob = SEITEN[c][1], SEITEN[(c + 1) % 4][1]
            linie = []
            for j, i in enumerate(idx):
                e = r2.uniform(0., 1.5) * (1 if 0 < j < m else 0) * (1 - j / m * .6) if stufe == 1 else 0.
                ha, hb = halb(wy if oa[0] == 0 else wx, i) - e, halb(wy if ob[0] == 0 else wx, i) - e
                linie.append((mitte[0] + oa[0] * ha + ob[0] * hb, mitte[1] + oa[1] * ha + ob[1] * hb, zl[i]))
            kanten.append(linie)
        for s, (t, o) in enumerate(SEITEN):
            li, re = kanten[(s - 1) % 4], kanten[s]
            for j in range(m):
                h = (zl[idx[j + 1]] - zl[idx[j]]) / (idx[j + 1] - idx[j])
                ma = sockel[0] if sockel and zl[idx[j + 1]] <= sockel[1] + 1. else mat
                q = [li[j], re[j], re[j + 1], li[j + 1]]
                uv = [(((p[0] - mitte[0]) * t[0] + (p[1] - mitte[1]) * t[1]) / h + ver, v) for p, v in zip(q, (nr(s, idx[j]) + .006,) * 2 + (nr(s, idx[j + 1]) - .006,) * 2)]
                N.flaeche(q, ma, uv=uv, plan=P['seite'][s], norm=(o[0], o[1], 0.))  # Licht und Backstrahlen wie auf den Stirnseiten der Stufen: vom Boden sieht man nur sie
        if deckel:
            N.flaeche([kanten[3][m], kanten[0][m], kanten[1][m], kanten[2][m]], 'schutt', plan=P['oben'])
        return len(N.f) - start

    def bau(fein):
        """Baut alle vier Seiten; fein = Faktor auf die Länge der Blockgruppen. Liefert (Flächenliste, Dreieckszahl, Linienzüge je Seite)"""
        rr, fl, tri = zufall(saat), [], 0
        ringe, enden, alle = [], [], []
        re = zufall(saat + 7)  # ausgebrochene Eckkanten: je Lage und Ecke fehlt ein Stück, beide Flanken enden gleich weit vor der Ecke
        EK = [[min(2., .12 * min(wx[i], wy[i]), max(0., re.normal(.2, .3)) + (re.uniform(.7, 1.9) if re.random() < .13 else 0.) + max(0., rausch(zl[i] / 7., c * 3.1 + saat)) * 1.3) for c in range(4)] for i in range(n)]
        for s, (t, o) in enumerate(SEITEN):
            w, U = (wy, wx) if o[0] == 0 else (wx, wy)
            G, Umax = .5, U[0] + 2
            Dg = np.zeros(int(2 * Umax / G) + 3)
            gi = lambda u: int(np.clip((u + Umax) / G, 0, len(Dg) - 1))
            zellen = lambda u0, u1: slice(gi(u0 + G * .6), max(gi(u0 + G * .6) + 1, gi(u1 - G * .6) + 1))  # nur die Zellen ganz im Abschnitt, sonst wandert die Tiefe seitwärts
            zuege, ende = [], []
            for i in range(n):
                z0, z1 = zl[i], zl[i + 1]
                h, lage = z1 - z0, nr(s, i)
                Ui, wi = U[i], w[i]
                tritt = (w[i - 1] - wi) if i else .5
                auf_fuge = lambda u: min(((fuge(k, lage) - ver) * h for k in range(int((u / h + ver) / blockbreite(lage)) - 1, int((u / h + ver) / blockbreite(lage)) + 3)), key=lambda q: abs(q - u))
                L = (2.6 + max(0., z0) * .16) * fein
                m = max(3, int(round(2 * Ui / L)))
                cut = [auf_fuge(-Ui + 2 * Ui * (j + rr.uniform(-.42, .42)) / m) for j in range(1, m)]
                for k in kerben:  # Ausbrüche brauchen Schnitte genau an ihren Rändern
                    if k[0] == s and k[3] - 2 <= z0 <= k[4] + (k[6] if len(k) > 6 else 9):
                        cut = [c for c in cut if abs(c - k[1]) > 1.3 and abs(c - k[2]) > 1.3] + [c for c in (k[1], k[2]) if -Ui + 1.5 < c < Ui - 1.5]
                cut = sorted(set(c for c in cut if -Ui + .9 < c < Ui - .9))
                cut = [-Ui] + [c for q, c in enumerate(cut) if q == 0 or c - cut[q - 1] > .35] + [Ui]
                m = len(cut) - 1
                D, MA, mind, fest = [], [], [], []
                for j in range(m):
                    u0, u1 = cut[j], cut[j + 1]
                    um = (u0 + u1) / 2
                    eck = min(um + Ui, Ui - um) < max(4., 2.4 * (u1 - u0))  # nahe der Kante: kaum Abtrag, damit die Seiten sauber zusammenstoßen
                    c = max(0., rr.normal(.07, .15)) * rauh
                    if rr.random() < .08 * rauh and not eck:  # ausgebrochene Blöcke: tief nur, wo wenige fehlen. Lange tiefe Rücksprünge stehen im Streiflicht als schwarze Schlitze in der Flanke
                        c = rr.uniform(.35, .8) * min(1., 3.4 / (u1 - u0))
                    c += max(0., rausch(um / 17, z0 / 20, s * 7.3 + saat) - .16) * 1.9 * rauh  # flache Mulden über viele Lagen
                    if eck:
                        c = min(c, .25)
                    f_ = False
                    for k in kerben:
                        if k[0] == s and u0 >= k[1] - .5 and u1 <= k[2] + .5 and k[3] <= z0 <= k[4]:
                            c = max(c, (wi - k[5][1]) if isinstance(k[5], tuple) else k[5])  # ('wand', y): senkrechte Rückwand an dieser Stelle
                            f_ = True
                    v = verkl(s, um, z0, z1) if verkl else None
                    if v:
                        c = min(c, .1) - v[1]
                    unten_ = float(Dg[zellen(u0, u1)].max()) - tritt + .12
                    c = max(c, unten_)
                    if (j == 0 or j == m - 1) and not v:
                        c = 0.
                    D.append(c)
                    MA.append(v[0] if v else mat)
                    mind.append(unten_)
                    fest.append(f_ or bool(v))
                for _ in range(2):  # Nachbargruppen angleichen: je länger die Gruppe, desto weniger darf sie hinter der nächsten zurückliegen
                    for j in range(m):
                        lim = .3 + max(0., 1.1 - .3 * (cut[j + 1] - cut[j]))
                        for q in (j - 1, j + 1):
                            if 0 <= q < m and not fest[j] and not fest[q] and D[j] > D[q] + lim:
                                D[j] = max(mind[j], D[q] + lim)
                Dg[:] = 0
                for j in range(m):
                    Dg[zellen(cut[j], cut[j + 1])] = D[j]
                # Versätze: schräg abgebrochen statt senkrecht, je tiefer, desto breiter; nur an den Rändern der Ausbrüche scharf
                E = []
                for j in range(1, m):
                    scharf = any(k[0] == s and k[3] - 2 <= z0 <= k[4] and min(abs(cut[j] - k[1]), abs(cut[j] - k[2])) < .01 for k in kerben)
                    E.append(.1 if scharf else min(.3 * min(cut[j] - cut[j - 1], cut[j + 1] - cut[j]), .04 + abs(D[j] - D[j - 1]) * rr.uniform(.35, 1.15)))
                pts = []
                for j in range(m):
                    pts.append((cut[j] + (E[j - 1] if j else EK[i][(s - 1) % 4]), wi - D[j]))
                    pts.append((cut[j + 1] - (E[j] if j < m - 1 else EK[i][s]), wi - D[j]))
                # Seitenflächen gehören der vorstehenden Gruppe
                seg = [MA[k // 2] if k % 2 == 0 else (MA[k // 2] if pts[k][1] > pts[k + 1][1] else MA[k // 2 + 1]) for k in range(len(pts) - 1)]
                if zuege:
                    pts, seg = stutzen(pts, seg, zuege[-1])
                zuege.append(pts)
                ende.append((pts[0], pts[-1], MA[0], MA[-1]))
                for k in range(len(pts) - 1):  # Stirnflächen der Lage
                    (ua, da), (ub, db) = pts[k], pts[k + 1]
                    ma = seg[k]
                    q = [P3(t, o, ua, da, z0), P3(t, o, ub, db, z0), P3(t, o, ub, db, z1), P3(t, o, ua, da, z1)]
                    ka, kb = ua / h + ver, ub / h + ver
                    if abs(da - db) > .8:  # tiefe Seitenwand eines Ausbruchs: nach ihrer wahren Länge, sonst werden die Steine zu Brettern
                        kb = ka + math.hypot(ub - ua, db - da) / h
                    fl.append((q, ma, [(ka, lage + .006), (kb, lage + .006), (kb, lage + .994), (ka, lage + .994)], P['seite'][s]))
                    tri += 2
            # Trittflächen zwischen den Lagen: dort liegen Sand und Schutt
            for i in range(n - 1):
                A = [P3(t, o, u, d, zl[i + 1]) for u, d in zuege[i]]
                B = [P3(t, o, u, d, zl[i + 1]) for u, d in zuege[i + 1]]
                for d3 in naht(A, B, [p[0] for p in zuege[i]], [p[0] for p in zuege[i + 1]]):
                    fl.append((list(d3), 'schutt', None, P['seite'][s]))
                    tri += 1
            ringe.append([P3(t, o, u, d, zl[-1]) for u, d in zuege[-1]])
            enden.append(ende)
            alle.append(zuege)
        for c in range(4):  # die Ecken schließen: schräge Stirnfläche und Trittfläche zwischen dem Ende der einen und dem Anfang der nächsten Flanke
            (ta, oa), (tb, ob) = SEITEN[c], SEITEN[(c + 1) % 4]
            pa = lambda i, z: P3(ta, oa, enden[c][i][1][0], enden[c][i][1][1], z)
            pb = lambda i, z: P3(tb, ob, enden[(c + 1) % 4][i][0][0], enden[(c + 1) % 4][i][0][1], z)
            nah = lambda p, q: abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-4
            for i in range(n):
                if not nah(pa(i, 0), pb(i, 0)):
                    h, lage = zl[i + 1] - zl[i], nr(c, i)
                    ka = enden[c][i][1][0] / h + ver
                    kb = ka + math.dist(pa(i, 0), pb(i, 0)) / h
                    fl.append(([pa(i, zl[i]), pb(i, zl[i]), pb(i, zl[i + 1]), pa(i, zl[i + 1])], enden[c][i][3], [(ka, lage + .006), (kb, lage + .006), (kb, lage + .994), (ka, lage + .994)], P['seite'][c]))
                    tri += 2
                if i < n - 1:
                    z = zl[i + 1]
                    q = [pa(i, z), pb(i, z)] if not nah(pa(i, 0), pb(i, 0)) else [pa(i, z)]
                    q += [pb(i + 1, z), pa(i + 1, z)] if not nah(pa(i + 1, 0), pb(i + 1, 0)) else [pa(i + 1, z)]
                    if len(q) > 2:
                        fl.append((q, 'schutt', None, P['seite'][c]))
                        tri += len(q) - 2
            if deckel and not nah(pa(n - 1, 0), pb(n - 1, 0)):
                fl.append(([(mitte[0], mitte[1], zl[-1]), pa(n - 1, zl[-1]), pb(n - 1, zl[-1])], 'schutt', None, P['seite'][c]))
                tri += 1
        if deckel:
            c = (mitte[0], mitte[1], zl[-1])
            for s, ring in enumerate(ringe):
                for p, q in zip(ring, ring[1:]):
                    fl.append(([c, p, q], 'schutt', None, P['seite'][s]))
                    tri += 1
        return fl, tri, alle

    fein = 1.
    fl, tri, alle = bau(fein)
    for _ in range(6):  # Blockgruppen so lang wählen, dass die Zahl der Dreiecke passt
        if abs(tri - dreiecke) < dreiecke * .06:
            break
        fein *= tri / dreiecke
        fl, tri, alle = bau(fein)
    for q, ma, uv, pl in fl:
        N.flaeche(q, ma, uv=uv, plan=pl)
    rg = zufall(saat + 55)
    for _ in range(geroell):  # lose Blöcke auf den Stufen, unten mehr als oben
        s, i = int(rg.integers(4)), min(n - 2, 3 + int(rg.exponential(n * .22)))
        t, o = SEITEN[s]
        A, B = alle[s][i], alle[s][i + 1]
        u = rg.uniform(-.93, .93) * B[-1][0]
        au, wa = np.interp(u, [p[0] for p in A], [p[1] for p in A]), np.interp(u, [p[0] for p in B], [p[1] for p in B])
        g = min(.75, (au - wa) * .85) * rg.uniform(.55, 1.)
        if au - wa > .35:
            brocken(N, rg, *P3(t, o, u, wa + (au - wa) * rg.uniform(.4, .6), zl[i + 1] - .03), g * rg.uniform(.9, 1.6), g, g * rg.uniform(.6, 1.), mat)
    return tri


def schuttfuss(M, N, P, a, b, hoch, breit, saat, mitte=(0., 0.), mat='fuss', fein=6., innen=1.6, steine=0, gross=1., weit=.2, ab_g=0.):
    """Sand und Schutt am Fuß: unregelmäßige Haufen rund um den Sockel, die flach auslaufen und nach außen durchsichtig werden, damit sie in jeden Boden übergehen.
    steine: Zahl der verstürzten Blöcke, die darin und davor liegen. gross: Maßstab der Blöcke (1 = 0,3 bis 1,5 m), weit: mittlerer Abstand vom Sockel in Teilen von breit,
    ab_g: nur Blöcke ab dieser Größe bauen (mittlere Stufe: dieselben großen Blöcke an derselben Stelle, die kleinen fehlen)"""
    ebene = breit - 2.2  # hier erreicht der Schutt den Boden
    def hoehe(x, y, f, ab):
        h = hoch * (.12 + 1.15 * max(0., .42 + .55 * rausch(x / 19 + saat, y / 19) + .35 * rausch(x / 5.5, y / 5.5 + saat))) * (1 + .6 * (1 - f * f))  # in der Mitte der Flanken liegt mehr
        return h * max(0., 1 - ab / ebene) ** 1.6 + .04 * min(1., max(0., (breit - ab) / 2.2)) - .3 * max(0., ab - ebene) / 2.2
    reihen = [breit * q for q in ((1., .8, .62, .46, .32, .2, .09) if fein < 8 else (1., .7, .4, .15) if fein < 20 else (1., .35))] + [None]  # Abstand von der Sockelkante; die innerste Reihe steckt in der Flanke
    netz = []
    for s, (t, o) in enumerate(SEITEN):
        w, U = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
        m = max(2, int(round(2 * (U + breit) / fein)))
        gitter = []
        for ab in reihen:
            zeile = []
            for j in range(m + 1):
                f = -1 + 2 * j / m
                if ab is None:  # so weit hinein, dass der Rand sicher unter den Stufen verschwindet
                    z = 1.08 * hoehe(mitte[0] + t[0] * f * U + o[0] * w, mitte[1] + t[1] * f * U + o[1] * w, f, 0.)
                    q = -(max(0., z) * .8 + innen + 1.4)
                else:
                    q = ab
                u = f * (U + q)
                x, y = mitte[0] + t[0] * u + o[0] * (w + q), mitte[1] + t[1] * u + o[1] * (w + q)
                zeile.append(((x, y, z if ab is None else hoehe(x, y, f, ab)), (u / FUSS, (breit - q) / FUSS)))
            gitter.append(zeile)
        for za, zb in zip(gitter, gitter[1:]):
            for j in range(m):
                e = [za[j], za[j + 1], zb[j + 1], zb[j]]
                N.flaeche([p for p, _ in e], mat, uv=[v for _, v in e], plan=P['fuss'][s])
                p = [q for q, _ in e]
                netz += [(p[0], p[1], p[2]), (p[0], p[2], p[3])] if steine else []
    D = np.array(netz, float) if steine else None

    def auf(x, y):
        """Höhe der gebauten Sandfläche an dieser Stelle (nicht der Formel: dazwischen ist die Fläche gerade), nie unter dem Boden"""
        a, b, c = D[:, 0], D[:, 1], D[:, 2]
        n = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        n = np.where(abs(n) < 1e-9, 1e9, n)
        u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / n
        v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / n
        k = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6)
        return max(0., float((a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[k].max(initial=0.)))
    for i in range(steine):
        r = zufall(saat + 77 + 13 * i)  # jeder Block hat seine eigene Zahlenfolge, sonst lägen die Blöcke je Stufe woanders
        s = int(r.integers(4))
        t, o = SEITEN[s]
        w, U = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
        ab, f = min(breit * weit * 3.5, r.exponential(breit * weit)), r.uniform(-1., 1.)
        x, y = mitte[0] + t[0] * f * (U + ab) + o[0] * (w + ab), mitte[1] + t[1] * f * (U + ab) + o[1] * (w + ab)
        g = float(np.clip(r.lognormal(-.35, .45) * gross, .3, 1.5 * gross))
        if g < ab_g:
            continue
        hz = g * r.uniform(.6, 1.)
        gx, gy = g * r.uniform(1., 1.7), g * r.uniform(.8, 1.2)
        unter = [auf(x + q * gx * math.cos(k * math.pi / 4), y + q * gx * math.sin(k * math.pi / 4)) for q in (0., .28, .46) for k in range(8)]
        tief = min(unter)  # tiefste Stelle unter seinem Umriss
        if max(unter) - tief > .5 * hz:  # am steilen Haufen wäre er fast begraben
            continue
        RU.findling(N, r, x, y, tief - hz * r.uniform(.15, .25), gx, gy, hz)  # steckt zu 15 bis 25 % im Sand; auf das Gelände der Welt setzt ihn worldmark.ts (lege), auch dort zählt der tiefste Punkt


def mantel(M, N, P, a, b, H, z_unten, z_oben, stufe, saat, mat='glatt', zacken=7.):
    """Rest der glatten Verkleidung oben an der Chephren-Pyramide: vier Flanken auf der alten Außenlinie. Der untere Rand folgt den Steinlagen: einzelne Platten fehlen,
    andere hängen noch tiefer; die Bruchkante ist so dick wie die Verkleidung und rau"""
    if stufe == 2:
        for s, (t, o) in enumerate(SEITEN):
            w0, U0 = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
            W = lambda f, z: (t[0] * f * U0 * (1 - z / H) + o[0] * w0 * (1 - z / H), t[1] * f * U0 * (1 - z / H) + o[1] * w0 * (1 - z / H), z)
            N.flaeche([W(-1, z_unten), W(1, z_unten), W(1, z_oben), W(-1, z_oben)], mat, plan=P['seite'][s])
        return
    r, hl, breite, dick = zufall(saat), (.95, 3.2)[stufe], (1.45, 8.)[stufe], 2.2
    k = 1 - z_unten / H
    m = max(3, int(round(min(a, b) * k / breite)))
    n = int(math.ceil((zacken * 2.4 + 5.) / hl))
    zc = z_unten - zacken * 1.2
    am_eck = [r.uniform(.35, 1.25) for _ in range(4)]
    def rand(s, f):  # Unterkante an dieser Stelle: aus der Lage im Raum gerechnet, damit sie um die Ecken weiterläuft
        t, o = SEITEN[s]
        w0, U0 = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
        x, y = (t[0] * f * U0 + o[0] * w0) * k, (t[1] * f * U0 + o[1] * w0) * k
        hoch = 5.5 * max(0., (abs(f) - .62) / .38) ** 2 * am_eck[s if f > 0 else (s - 1) % 4]  # an den Kanten der Pyramide ist mehr weggebrochen als in der Mitte
        return z_unten + hoch + zacken * float(np.clip(rausch(x / 17, y / 17, saat * 1.7) * 1.1 + .55 * rausch(x / 6., y / 6., saat + 3.) + .35 * rausch(x / 1.9, y / 1.9, saat + 8.), -1., 1.))
    F = [-1 + 2 * j / m for j in range(m + 1)]
    da = []
    for s in range(4):
        rd = [rand(s, (F[j] + F[j + 1]) / 2) for j in range(m)]
        da.append([[i >= n - 1 or (zc + hl * (i + .5) > rd[j] and not (r.random() < .2 * (1 - (zc + hl * i - rd[j]) / 4.) and zc + hl * i < rd[j] + 4)) for j in range(m)] for i in range(n)])
        for i in range(n - 2, -1, -1):  # nichts hängt frei: eine Platte braucht Halt an einer Nachbarin darüber
            for j in range(m):
                da[s][i][j] = da[s][i][j] and any(da[s][i + 1][q] for q in (j - 1, j, j + 1) if 0 <= q < m)
    # Bruchstellen auf den Kanten der Pyramide: ein gemeinsamer Punkt beider Flanken, um e nach innen versetzt. So steht dort keine dünne Platte in der Luft
    ganz = lambda c, i: 0 <= i < n and da[c][i][m - 1] and da[(c + 1) % 4][i][0]
    KE = [[(abs(r.normal(.55, .3)) + .1, r.uniform(-.35, .35)) if stufe == 0 and i < n and not (ganz(c, i) and (i == 0 or ganz(c, i - 1))) else (0., 0.) for i in range(n + 1)] for c in range(4)]
    ecke = [r.uniform(-1.5, -.5) for _ in range(4)]  # oben an den Kanten ist mehr weggebrochen; beide Flanken teilen sich die Höhe
    for s, (t, o) in enumerate(SEITEN):
        w0, U0 = (b / 2, a / 2) if o[0] == 0 else (a / 2, b / 2)
        def W(f, z, d=0.):
            q = 1 - z / H
            return (t[0] * f * U0 * q + o[0] * (w0 * q + d), t[1] * f * U0 * q + o[1] * (w0 * q + d), z)
        # Punkte an der Bruchkante sitzen nie auf dem Raster: seitlich und in der Höhe verschoben, die Lippe ist nach innen abgeplatzt. An den Pyramidenkanten bleiben sie liegen, dort stößt die Nachbarflanke an
        bruchig = lambda i, j: 0 < j < m and i < n and not all(da[s][q][p] for q in (i - 1, i) if q >= 0 for p in (j - 1, j)) and stufe == 0
        VE = [[(r.uniform(-.36, .36) * (F[1] - F[0]), r.uniform(-.3, .3), -min(1., abs(r.normal(0, .45)))) if bruchig(i, j) else (0., 0., 0.) for j in range(m + 1)] for i in range(n + 1)]
        def G(i, j, d=0., ab=0.):  # Punkt der Außenfläche (d = 0) oder der Innenkante dahinter; ab: so viel tiefer
            if j in (0, m):  # auf der Kante: beide Flanken rechnen denselben Punkt
                e, dz = KE[s if j else (s - 1) % 4][i]
                z = zc + hl * i + dz + ab
                q, e = 1 - z / H, e if d == 0. else -d
                return (t[0] * F[j] * (U0 * q - e) + o[0] * (w0 * q - e), t[1] * F[j] * (U0 * q - e) + o[1] * (w0 * q - e), z)
            du, dz, dd = VE[i][j]
            return W(F[j] + du, zc + hl * i + dz + ab, dd if d == 0. else d)
        E = lambda i, j: da[(s - 1) % 4][i][m - 1] if j < 0 else da[(s + 1) % 4][i][0] if j >= m else da[s][i][j]
        bruch = lambda q, l, hh: N.flaeche(q, 'stein', uv=[(l[0], .01), (l[1], .01), (l[1], .99), (l[0], .99)])
        for i in range(n):
            for j in range(m):
                if not da[s][i][j]:
                    continue
                u0 = F[j] * U0 * k / hl
                frei = i == 0 or not E(i - 1, j)
                tief = r.uniform(-.4, .1) if frei else 0.  # die Bruchfläche fällt nach innen ab
                N.flaeche([G(i, j), G(i, j + 1), G(i + 1, j + 1), G(i + 1, j)], mat, plan=P['seite'][s])
                if frei:
                    bruch([G(i, j, -dick, tief), G(i, j + 1, -dick, tief), G(i, j + 1), G(i, j)], (u0, u0 + breite / hl), 1.)
                if not E(i, j - 1):
                    bruch([G(i, j, -dick), G(i, j), G(i + 1, j), G(i + 1, j, -dick)], (u0, u0 + 1.6), 1.)
                if not E(i, j + 1):
                    bruch([G(i, j + 1), G(i, j + 1, -dick), G(i + 1, j + 1, -dick), G(i + 1, j + 1)], (u0, u0 + 1.6), 1.)
                if i < n - 1 and not E(i + 1, j):
                    bruch([G(i + 1, j), G(i + 1, j + 1), G(i + 1, j + 1, -dick), G(i + 1, j, -dick)], (u0, u0 + breite / hl), 1.)
        z = zc + hl * n
        nz = max(1, int(round((z_oben - z) / (3.4 if stufe == 0 else 9.))))
        gitter = []
        grob = np.linspace(-1., 1., 8 if stufe == 0 else 4)  # oben sind die Spalten nur noch handbreit: der Rand bricht in Stücken von etwa einem Meter
        rauf = [r.uniform(-1.1, .5) for _ in grob]
        rauf[0], rauf[-1] = ecke[(s - 1) % 4], ecke[s]
        for iz in range(nz + 1):
            zz = z + (z_oben - z) * iz / nz
            schmal = (1 - zz / H) / k
            gitter.append([W(f, zz + (float(np.interp(f, grob, rauf)) if iz == nz else 0.), 0. if iz in (0, nz) or j in (0, m) else r.uniform(-.1, .05) * schmal) for j, f in enumerate(F)])
        for za, zb in zip(gitter, gitter[1:]):
            for j in range(m):
                N.flaeche([za[j], za[j + 1], zb[j + 1], zb[j]], mat, plan=P['seite'][s])
        for j in range(m):  # Oberkante der Verkleidung: bis in den Kern geschlossen
            p, q = gitter[-1][j], gitter[-1][j + 1]
            bruch([p, q, (q[0] - o[0] * 3., q[1] - o[1] * 3., q[2] + .4), (p[0] - o[0] * 3., p[1] - o[1] * 3., p[2] + .4)], (j, j + 1.), 1.)


def prisma(N, poly, y0, y1, mat, saat=None):
    """Scheibe mit dem Umriss poly = [(x, z), ...] zwischen y0 (Süden) und y1 (Norden). saat: jede Fläche zeigt genau einen Stein (für Quaderwerk-Material)"""
    fl = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if fl > 0:  # die Nordseite soll nach Norden zeigen
        poly = list(reversed(poly))
    v = [N.punkt((x, y1, z)) for x, z in poly]
    h = [N.punkt((x, y0, z)) for x, z in poly]
    r = zufall(saat) if saat is not None else None

    def flach(p):  # Umriss in Richtung seiner längsten Kante auf einen Stein legen
        if r is None:
            return None
        k = max(range(len(p)), key=lambda i: math.dist(p[i], p[(i + 1) % len(p)]))
        a, b = p[k], p[(k + 1) % len(p)]
        c, s = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        q = np.array([(x * c + z * s, -x * s + z * c) for x, z in p])
        q = (q - q.min(0)) / np.maximum(q.max(0) - q.min(0), 1e-6)
        e = ein_stein(r)
        return [(e[0][0] + (e[1][0] - e[0][0]) * x, e[0][1] + (e[2][1] - e[0][1]) * z) for x, z in q]
    N.flaeche(v, mat, kantig=True, uv=flach([(-x, z) for x, z in poly]))
    N.flaeche(list(reversed(h)), mat, kantig=True, uv=flach(list(reversed(poly))))
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        N.flaeche([v[j], v[i], h[i], h[j]], mat, kantig=True, uv=ein_stein(r) if r is not None else None)


def ebene(lat, lon, kasten, hoehe):
    """Ebener Baugrund unter einer Pyramide (Kasten in Metern um den Ursprung): in den Höhendaten steckt sonst die Pyramide selbst als Hügel"""
    kx, ky = 1 / (111320 * math.cos(R(lat))), 1 / 110950
    x0, y0, x1, y1 = kasten
    return {'ring': [[lon + x * kx, lat + y * ky] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], 'hoehe': hoehe - .12, 'rand': 22, 'saum': 75}


FELD = [[31.1235, 29.9665], [31.1386, 29.9665], [31.1386, 29.9835], [31.1235, 29.9835]]  # Gräberfeld: was die Karte hier als Haus führt, sind Mastabas aus Stein


WEG = [[[31.138485, 29.975768], [31.138729, 29.975768], [31.138729, 29.975904], [31.138485, 29.975904]]]  # Baracke der Verwaltung hinter der Sphinx (Weg 1238041029): in der Welt würde daraus ein graues Wohnhaus


def cheops(lib, aus):
    M = Mal('great-pyramid-of-giza', lib, aus, name='Cheops-Pyramide', gross=8., ao_weite=2.2)
    stoffe(M)
    P0, PN = plaene(M), [plaene(M) for _ in range(3)]
    A, H, TOP = 230.33, 146.6, 138.5
    zl = lagen(1.5, .62, TOP, 11)
    print('Cheops:', len(zl) - 1, 'Lagen')
    # Eingang in der Nordseite: 7,3 m östlich der Mitte ausgebrochen bis hinter die Giebelsteine des alten Eingangs
    YR = A / 2 * (1 - 19.5 / H) - 1.1  # Rückwand der Nische: senkrecht, oben trifft sie die Flanke
    kerben = [(2, -13.2, -1.4, 12., 19.5, ('wand', YR))]
    neben = [((192.8, -33.4), 47., 30.2, 11., 31), ((193.0, -91.8), 48., 30., 13., 32), ((192.0, -143.2), 46.2, 29.6, 19., 33)]  # Lage, Seitenlänge, alte Höhe, heutige Höhe, Saat
    for st in (0, 1, 2):
        N, P = M.netz('cheops%d' % st), P0
        t = pyramide(M, N, P, A, A, H, zl, st, 11, kerben=kerben, dreiecke=22800, rauh=1.3, geroell=60 if st == 0 else 0)
        schuttfuss(M, N, P, A, A, 2.0, 16., 5, fein=(5., 12., 60.)[st], steine=(150, 150, 0)[st], gross=1.5, weit=.3, ab_g=(0., 1.7, 0.)[st])  # Geröllband und verstürzte Verkleidungsblöcke bis 2,2 m, die großen auch in der mittleren Stufe
        if st == 0:
            eingang(N, 7.3, YR)
        for j, ((mx, my), a, h, top, saat) in enumerate(neben):
            P = PN[j]
            pyramide(M, N, P, a, a, h, lagen(1.1, .85, top, saat, 0), st, saat, mitte=(mx, my), einzug=.8, dreiecke=2600, rauh=1.8, ver=40 * (j + 1))
            schuttfuss(M, N, P, a, a, 3.2, 9., saat, mitte=(mx, my), fein=(4., 9., 30.)[st], steine=12 if st == 0 else 0)
        M.stufe(st, N, kaefig=(.5, 1.2, 2.2)[st], packen='CONCAVE')
        print('Stufe', st, 'Kern', t)
    M.fertig(29.979169, 31.134213, 0., hoehe=60.4, eben=ebene(29.979169, 31.134213, (-116, -186, 217, 116), 60.4), feld=FELD, weg=WEG, wikidata='Q37200', name_lokal='هرم خوفو', deckt=['great-pyramid-of-giza', 'pyramid-g1-a', 'pyramid-g1-b', 'pyramid-g1-c'], sicht=15000)


def chephren(lib, aus):
    M = Mal('pyramid-of-khafre', lib, aus, name='Chephren-Pyramide', gross=8., ao_weite=2.2)
    stoffe(M)
    P = plaene(M)
    PV = plaene(M)  # die Verkleidung braucht eigene Inseln: läge sie im Atlas auf dem Kern dahinter, schrieben dessen verdeckte Stufen Reihen dunkler Striche hinein
    A, H, TOP, ZM, ZK = 215.25, 143.5, 141.2, 106., 139.2
    zl = lagen(1.75, .78, TOP, 21, dick=.1)
    print('Chephren:', len(zl) - 1, 'Lagen')

    def kappe(z):  # der Kern liegt 1,7 m hinter der alten Außenhaut; am Rand der Verkleidung reicht er näher heran, darunter bleibt gut 1 m Luft, über ihr läuft er in eine zerklüftete Spitze aus
        f = max(0., 1 - min(z, ZK) / H) + float(np.interp(z, (ZM - 16, ZM - 6, ZM + 12, ZM + 18, ZK - 2, ZK), (0., .6, .6, 0., 0., 1.2))) / (A / 2)
        return f if z <= ZK else f + (2.7 / (A / 2) - f) * (z - ZK) / (TOP - ZK)
    for st in (0, 1, 2):
        N = M.netz('chephren%d' % st)
        t = pyramide(M, N, P, A, A, H, zl, st, 21, einzug=1.7, huelle=kappe, dreiecke=22500, rauh=1.5, geroell=70 if st == 0 else 0)
        if st == 0:  # Kern, der ganz unter der geschlossenen Verkleidung steckt, sieht niemand (ihr Rand reicht höchstens bis ZM + 12)
            vor = len(N.f)
            N.f = [f for f in N.f if not all(ZM + 15. < N.v[i][2] < ZK - 3.5 for i in f[0])]
            print('  verdeckter Kern weggelassen:', vor - len(N.f), 'Flächen')
        mantel(M, N, PV, A, A, H, ZM, ZK, st, 21, zacken=5.)
        schuttfuss(M, N, P, A, A, 1.6, 8., 9, fein=(5., 12., 60.)[st], steine=(120, 120, 0)[st], gross=1.4, weit=.2, ab_g=(0., 1.6, 0.)[st])  # der Weg führt 8 m am Fuß vorbei: schmal halten
        M.stufe(st, N, kaefig=(.5, 1.4, 2.6)[st], packen='CONCAVE')
        print('Stufe', st, 'Kern', t)
    M.fertig(29.97599, 31.130737, 0., hoehe=72., eben=ebene(29.97599, 31.130737, (-108, -108, 108, 108), 72.), wikidata='Q208358', name_lokal='هرم خفرع', deckt=['pyramid-of-khafre'], sicht=15000)


def mykerinos(lib, aus):
    M = Mal('pyramid-of-menkaure', lib, aus, name='Mykerinos-Pyramide', gross=8., ao_weite=2.2)
    stoffe(M)
    P0, PN = plaene(M), [plaene(M) for _ in range(3)]
    A, B, H, TOP = 102.2, 104.6, 65.5, 61.5
    zl = lagen(1.3, .95, TOP, 41, dick=.12)
    print('Mykerinos:', len(zl) - 1, 'Lagen')

    def granit(s, u, z0, z1):  # unten stehen noch Lagen der roten Granitverkleidung, lückenhaft; auf der Nordseite am meisten
        hoch = (11.5 if s == 2 else 7.5) * (.74 + .85 * rausch(u / 14 + s * 5.1, 4.7) + .55 * rausch(u / 4.5 + s * 3.3, 9.1))
        return ('granit', 1.05) if z1 <= (14. if s == 2 else 10.5) and z0 < hoch else None
    kerben, rk, z = [], zufall(77), 12.5  # die Bresche in der Nordseite (Abbruchversuch von 1196): von Absatz zu Absatz andere Breite, Mitte und Tiefe
    while z < 43.:
        dz, br, mi = rk.uniform(1.7, 4.4), float(np.interp(z, (12.5, 17., 23., 33., 39., 43.), (2.4, 4.6, 6.9, 6.4, 4.4, 2.4))), rk.normal(0., .7)
        for an, (t0, t1) in ((1., (1.4, 3.2)), (.64, (3.6, 5.6)), (.36, (5.8, 8.2))):
            kerben.append((2, mi - br * an * rk.uniform(.78, 1.2), mi + br * an * rk.uniform(.78, 1.2), z, min(43., z + dz), rk.uniform(t0, t1), 9 if z + dz >= 43. else 2.4))
        z += dz
    stufig = lambda z: (1., .78, .57, .37)[min(3, max(0, int(z / 5.6)))] - .03 * ((z % 5.6) / 5.6)  # Nebenpyramiden b und c: vier Stufen
    neben = [((4.05, -98.5), 44., 28.4, 25.5, 51, None), ((-43.6, -97.6), 31.2, 21.2, 20.6, 52, stufig), ((-88.8, -99.2), 31.2, 21.2, 19.2, 53, stufig)]
    for st in (0, 1, 2):
        N, P = M.netz('mykerinos%d' % st), P0
        t = pyramide(M, N, P, A, B, H, zl, st, 41, einzug=1.2, kerben=kerben, dreiecke=20000, verkl=granit, rauh=1.2, sockel=('granit', 6.5), geroell=50 if st == 0 else 0)
        schuttfuss(M, N, P, A, B, 1.8, 12., 14, fein=(4., 10., 50.)[st], steine=60 if st == 0 else 0)
        for j, ((mx, my), a, h, top, saat, hu) in enumerate(neben):
            P = PN[j]
            pyramide(M, N, P, a, a, h, lagen(1.05, .9, top, saat, 0), st, saat, mitte=(mx, my), einzug=.5, huelle=hu, dreiecke=2400, rauh=1.6, ver=50 * (j + 1))
            schuttfuss(M, N, P, a, a, 2.4, 8., saat, mitte=(mx, my), fein=(4., 9., 30.)[st], steine=12 if st == 0 else 0)
        M.stufe(st, N, kaefig=(.5, 1.4, 2.6)[st], packen='CONCAVE')
        print('Stufe', st, 'Kern', t)
    M.fertig(29.97251, 31.128261, 0., hoehe=70.5, eben=ebene(29.97251, 31.128261, (-112, -127, 62, 62), 70.5), wikidata='Q238623', name_lokal='هرم منقرع', deckt=['pyramid-of-menkaure', 'pyramid-g3-a', 'pyramid-g-iiib', 'pyramid-g-iiic'], sicht=12000)


# ---------- Sphinx ----------
def _kopftuch():
    """Königskopftuch nach Seitenfotos: vom Scheitel im Bogen fast 6 m nach hinten und 4 m tief abfallend, seitlich zum Kinn hin weit ausgestellt, unten waagrecht abgebrochen.
    Die vordere Kante steht außen weiter vor als innen am Ohr."""
    ringe, hs = [], np.linspace(0, 1, 26)
    for t in np.linspace(0, 1, 44):
        x, zo = 18.35 - 6.25 * t, 19.5 - 3.5 * t ** 2.6 - .53 * t ** 9
        zu, zv = (15.1 - .08 * t + .16 * noise.noise(Vector((t * 7, s, .5))) + .10 * noise.noise(Vector((t * 21, s, 3.5))) for s in (1.3, 9.7))  # Bruchkante links und rechts
        b = (1 - .27 * t ** 2.2) * (1 - t ** 7) ** .4
        h = np.sin(hs * np.pi / 2)  # oben dichter
        w = np.interp(h, (0, .1, .35, .65, .85, .95, 1), (4.2, 4.12, 3.7, 3.05, 2.4, 1.7, 0.)) * b
        v = .55 * (w / 4.2) ** 3 * max(0., 1 - 5 * t)
        ringe.append([(x + e, q, zu + (zo - zu) * p) for p, q, e in zip(h, w, v)] + [(x + e, -q, zv + (zo - zv) * p) for p, q, e in zip(h[::-1], w[::-1], v[::-1])])
    return _haut('tuch', ringe)


def _rau(x, y, z):
    """Weiches Rauschen (-1..1) an vielen Stellen"""
    x, y, z = np.broadcast_arrays(x, y, z)
    return np.fromiter((noise.noise(Vector(p)) for p in zip(x.ravel().tolist(), y.ravel().tolist(), z.ravel().tolist())), float, x.size).reshape(x.shape)


def _hals():
    """Hals: ein fast senkrechter, grob zerfressener Felsblock, seitlich bündig unter dem Tuch, vorn 2,7 m hinter dem Kinn; unten läuft er breit in Rücken und Brust aus"""
    I, a = np.interp, (np.arange(120) + .5) / 120 * np.pi
    ringe = []
    for z in np.arange(10.6, 15.56, .07):
        zs = (10.6, 11.5, 12.2, 12.8, 13.6, 15.6)
        v, h, b = I(z, zs, (22.2, 21.2, 20.2, 19.6, 19.35, 19.4)), I(z, zs, (8.4, 10.2, 11.7, 12.45, 12.7, 12.85)), I(z, zs, (5.0, 4.4, 3.8, 3.45, 3.4, 3.5))
        x, y = np.cos(a), np.sin(a)
        x, y = np.sign(x) * np.abs(x) ** .5 * (v - h) / 2, np.abs(y) ** .5 * b * (1 - .16 * np.clip(x, 0, 1) ** 3 * I(z, (13.6, 14.4), (1., .2)))
        r = []
        for s in (1, -1):
            xs, ys = (x, y) if s > 0 else (x[::-1], -y[::-1])
            tief = .2 * _rau(xs / 1.9, ys / 1.9, z / .7) + .13 * _rau(xs / .7, ys / .7, z / .33 + 5) + .1 * _rau(0., 0., z / .3 + 40)
            tief = tief + .3 * np.exp(-((z - 14.93) / .15) ** 2) * np.clip(.35 + 1.6 * _rau(xs / 1.3, ys / 1.3, 77.), 0, 1)  # unter dem Tuch klafft eine ausgewaschene Fuge
            l = np.hypot(xs, ys)
            r += list(zip((v + h) / 2 + xs * (1 - tief / l), ys * (1 - tief / l), np.full(len(xs), z)))
        ringe.append(r)
    return _haut('hals', ringe)


def _sphinx_kopf(M):
    """Kopf der Sphinx aus einem freien Scan (Bildnis des Pharaos Amasis mit Königskopftuch, SMK Kopenhagen, CC0), umgeformt nach dem Vorbild:
    Gesicht breiter und steiler, Augen und Mund größer, Nase abgebrochen, Stirnschlange nur noch ein Stumpf, Scheitel flach, alles vom Sand gerundet."""
    K, g = M.koerper, lambda v, m, s: np.exp(-((v - m) / s) ** 2)
    kopf = M.scan('kas576')
    k, w = .116, R(8.)  # Maßstab; der Kopf neigt sich so weit nach vorn, dass das Kinn wie am Vorbild gut einen halben Meter vor der Stirn steht
    tab = np.linspace(0, 8, 161)  # halbe Breite: Gesicht breiter, Tuch schmaler als am Scan, weich ineinander
    breit = np.convolve(np.pad(np.interp(tab, [0, 1.86, 2.35, 4.4, 8], [0, 2.2, 2.8, 4.15, 7.2]), 6, mode='reflect', reflect_type='odd'), np.ones(13) / 13, 'valid')

    def lage(p):
        x, y, z = p[:, 0] - 53.8, p[:, 1] - 5., p[:, 2] - 95.
        q = x * k
        return np.stack([21.95 - (y * math.cos(w) - z * math.sin(w)) * k, np.sign(q) * np.interp(np.abs(q), tab, breit), 16.3 + (y * math.sin(w) + z * math.cos(w)) * k], 1)
    P = lambda x, y, z: lage(np.array([[53.8 + x, y, z]], float))[0]  # Stelle am Scan -> Meter
    M.forme(kopf, lambda co, no: lage(co))
    M.schneide(kopf, (21.6, 0, 14.42), (.1, 0, 1))  # Hals und Bartansatz der Büste fallen weg: unter dem Kinn ist die Fläche waagrecht
    for s in (-1, 1):
        M.schneide(kopf, (0, s * 3.9, 15.15), (0, -s * .35, .94))  # Schultern der Büste und die Tuchlappen vor der Brust fallen weg: an der Sphinx sind sie abgebrochen
    M.forme(kopf, lambda co, no: np.stack([co[:, 0], np.sign(co[:, 1]) * np.minimum(np.abs(co[:, 1]), np.interp(co[:, 2], (15.0, 15.6), (2.6, 5.))), co[:, 2]], 1))  # was von den Lappen blieb, verschwindet im Hals: sonst stehen unter dem Tuch Splitter
    teile = [kopf, _hals(), _kopftuch()]
    kopf = M.verschmelze(teile, .042, 0)
    kopf.name = 'kopf'
    auge, wurzel, rinne, lippe, stirn = P(7.5, 8., 107.2), P(0, 8.1, 108), P(0, 1.2, 96), P(0, .1, 91), P(0, 12., 115.5)
    band = P(0, 9.9, 112.6)[2]

    def zuege(co, no):
        x, y, z = co[:, 0], co[:, 1], co[:, 2]
        vorn = np.clip((x - 20.2) / .5, 0, 1)
        dy, dz = np.zeros_like(x), np.zeros_like(x)
        for s in (-1, 1):  # Augen: groß und weit offen
            ry, rz = y - s * auge[1], z - auge[2]
            f = .5 * np.clip(1 - (ry / .88) ** 2 - (rz / .66) ** 2, 0, 1) ** 1.5 * vorn
            dy += ry * f
            dz += rz * f
        f = .34 * np.clip(1 - (y / 1.7) ** 2 - ((z - lippe[2]) / .85) ** 2, 0, 1) ** 2 * vorn  # volle Lippen, breiter Mund
        dy += y * f
        dz += (z - lippe[2]) * f
        co[:, 1] += dy
        co[:, 2] += dz
        co[:, 0] -= .07 * np.clip(1 - (y / 2.) ** 2, 0, 1) * np.exp(-((z - lippe[2]) / .8) ** 2) * vorn  # flaches, breites Untergesicht: der Mund steht nicht vor
        y, z = co[:, 1], co[:, 2]
        t = np.clip((wurzel[2] - z) / (wurzel[2] - rinne[2]), 0, 1)  # Nase abgeschlagen: alles vor einer schrägen, rauen Bruchfläche fällt weg
        bruch = wurzel[0] + (rinne[0] - wurzel[0]) * t - .1 - .2 * np.sin(math.pi * t ** .8) + .02 * t + .025 * np.sin(y * 9 + z * 5) * np.sin(z * 8.3 + 1)
        co[:, 0] = np.where((np.abs(y) < 1.) & (z > rinne[2] - .02) & (z < wurzel[2] + .1), np.minimum(co[:, 0], bruch), co[:, 0])
        for s in (-1, 1):  # Lidrand: der Augapfel liegt mandelförmig hinter einer scharfen Kante, darüber das breite obere Lid
            u = (y - s * auge[1]) / .66
            m = np.clip(1 - u * u, 0, 1)
            oben, unten = auge[2] + .02 + .06 * u * s + .21 * m, auge[2] + .02 + .06 * u * s - .15 * m
            innen = np.clip((oben - z) / .05, 0, 1) * np.clip((z - unten) / .05, 0, 1) * (m > .02) * vorn
            co[:, 0] -= innen * (.13 - .07 * m)  # am Rand tief, in der Mitte wölbt sich der Augapfel vor
            co[:, 0] += .05 * g(z, oben + .07, .05) * (m > 0) * vorn
        co[:, 0] += .13 * g(z, auge[2] + .62, .2) * np.clip((2. - np.abs(y)) / .7, 0, 1) * vorn  # Brauenwulst: im Profil springt die Stirn vor
        kante = band + .05 * y * y * .3  # unterer Rand des Stirnbands
        co[:, 0] += .09 * np.clip((z - kante) / .05, 0, 1) * np.clip((kante + 1.1 - z) / .9, 0, 1) * np.clip((2.35 - np.abs(y)) / .2, 0, 1) * vorn
        return co
    M.forme(kopf, zuege)
    M.weiche(kopf, lambda co, no: g(co[:, 1], 0., .75) * g(co[:, 2], (wurzel[2] + rinne[2]) / 2 - .1, .75) * (co[:, 0] > 20.4), 45, .5)  # Bruchkanten der Nase vom Sand verschliffen
    schlange = lambda co, no: np.clip((1.7 - np.abs(co[:, 1])) / .3, 0, 1) * np.clip((co[:, 2] - stirn[2]) / .15, 0, 1) * (co[:, 0] > 15.5)
    M.weiche(kopf, schlange, 380, .8)
    M.weiche(kopf, lambda co, no: np.where((co[:, 0] > 20.4) & (np.abs(co[:, 1]) < 2.9), .12, 1.), 8, .5)  # Sandschliff: das Tuch stärker als das Gesicht
    r = zufall(78)
    bank = r.uniform(0, 1, 60)

    def alter(co, no):
        x, y, z = co[:, 0].copy(), co[:, 1].copy(), co[:, 2].copy()
        gesicht = np.clip((x - 20.4) / .7, 0, 1) * np.clip((2.5 - np.abs(y)) / .4, 0, 1) * np.clip((z - 14.3) / .3, 0, 1)
        tuch = (1 - gesicht) * np.clip((z - 15.1) / .2, 0, 1)
        lappen = (no[:, 0] > .45) * (np.abs(y) > 2.75) * np.clip((z - 14.) / .5, 0, 1) * np.clip((19.2 - z) / .4, 0, 1)
        a, b, c = _rau(x / 2.6, y / 2.6, z / .9), _rau(x / .8, y / .8, z / .45 + 9), _rau(x / .3, y / .3, z / .3 + 21)
        zz = z + .12 * np.sin(y * 1.2) + .1 * np.sin(x * .9) + .25 * a
        rille = np.interp(zz / .42, np.arange(60), bank) ** 2  # weiche Bänder sind ausgewaschen
        tief = rille * (.015 + .05 * tuch * np.clip(.5 + a, 0, 1)) * np.clip(1.25 - np.abs(no[:, 2]) * 1.5, 0, 1)
        tief += (.05 * a + .03 * b) * (1 - .75 * gesicht) + .012 * c * (1 - .5 * gesicht)
        tief += .22 * np.clip(b - .22, 0, 1) * np.clip(.55 + a, 0, 1) * (1 - .8 * gesicht)  # unregelmäßige Ausbrüche
        tief += .012 * np.clip(np.sin(zz * 2 * math.pi / .55 + 1.3 * np.sin(y * .8)), 0, 1) ** 3 * gesicht  # feine Bänder auch im Gesicht
        tief += .034 * np.sin(z * 2 * math.pi / .34) * lappen * np.clip(.6 + 2 * a, 0, 1)  # Falten des Tuchs: nur noch stellenweise flach zu sehen
        tief += .042 * np.clip(np.sin((z + .27 * (18. - x)) * 2 * math.pi / .31), -.3, 1) * (x < 17.9) * tuch * (np.abs(y) > 1.) * np.clip(.65 + 1.6 * a, .12, 1)  # Streifen auf den Seiten des Tuchs, vom Sand fast verschliffen
        co -= no * tief[:, None]
        co[:, 2] = np.where(co[:, 2] > 19.3, 19.3 + (co[:, 2] - 19.3) * .6, co[:, 2])  # Scheitel flach abgewittert
        return co
    M.forme(kopf, alter)
    M.forme(kopf, lambda co, no: np.stack([co[:, 0], co[:, 1], co[:, 2] + .18 * np.maximum(0., co[:, 2] - 12.6)], 1))  # Kopf und Hals zusammen gut vier Fünftel so hoch wie der Kopf lang ist (an Seitenfotos gemessen)
    M.forme(kopf, lambda co, no: co - np.array((5.7, 0, 0)))  # an seinen Platz: das Kinn steht 5 m hinter dem Fuß der Brust
    return kopf


# Felsbänke der Sphinx nach Fotos: (Oberkante in m über der Grube, Rücksprung in m). Harte Bänke stehen vor, die weichen dazwischen sind tief und scharf ausgewaschen
BAENKE = ((3.3, 0.), (3.75, .45), (5.5, -.1), (5.95, .65), (7.5, .05), (7.75, .35), (8.5, .1), (9.1, .8), (10.5, .05), (10.72, .4), (11.2, .2), (11.4, .5), (13., .1))


def _klotz(M, mitte, gr, p=4.):
    """Abgerundeter Quader (Superellipsoid): p = 2 Kugel, größer = eckiger"""
    ob = M.koerper('kugel', (0, 0, 0), (2, 2, 2), teilung=5)
    M.forme(ob, lambda co, no: co / (np.abs(co) ** p).sum(1)[:, None] ** (1 / p) * np.array(gr) / 2 + np.array(mitte))
    return ob


def _haut(name, ringe):
    """Geschlossene Haut aus gleich langen Ringen von unten nach oben; Deckel und Boden verbinden Punkt i mit Punkt n-1-i"""
    n = len(ringe[0])
    v = [tuple(map(float, p)) for r in ringe for p in r]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(ringe) - 1) for i in range(n)]
    o = (len(ringe) - 1) * n
    f += [(o + i, o + i + 1, o + n - 2 - i, o + n - 1 - i) for i in range(n // 2 - 1)] + [(n - 1 - i, n - 2 - i, i + 1, i) for i in range(n // 2 - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    return ob


def _bank(z):
    """Rücksprung der Felsbänke in der Höhe z: fast senkrechte Kanten, die harten Bänke oben etwas abgerundet"""
    o = np.array([b[0] for b in BAENKE])
    t = np.array([b[1] for b in BAENKE])
    i = np.clip(np.searchsorted(o, z), 0, len(o) - 1)
    unten = np.where(i > 0, o[np.maximum(i - 1, 0)], z - 9)
    q = t[i] + (t[np.maximum(i - 1, 0)] - t[i]) * np.clip(.5 - (z - unten) / .16, 0, .5) + (t[np.minimum(i + 1, len(o) - 1)] - t[i]) * np.clip(.5 - (o[i] - z) / .16, 0, .5)
    return q + np.where(t[i] < .2, .16 * np.clip(1 - (o[i] - z) / .4, 0, 1) ** 2, 0.)


def _sphinx_rumpf():
    """Rumpf in einem Stück, Maße aus Seitenfotos: Brust tritt nach unten in Terrassen 7 m vor, Flanken fast senkrecht, Rücken fast waagrecht, hinten läuft er schräg zum Boden aus.
    Jede Bank ist durch senkrechte Klüfte in ungleich lange Blöcke zerlegt, die verschieden weit zurückgewittert oder ganz ausgebrochen sind."""
    g = lambda v, m, s: np.exp(-((v - m) / s) ** 2)
    zuf = lambda a, b: np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233) * 43758.5453))[0]
    I, oben = np.interp, np.array([b[0] for b in BAENKE])
    n = 520
    t = (np.arange(n) + .5) / n
    u = .5 - .5 * np.cos(np.pi * t)  # an den Enden dichter
    ringe = []
    for z in np.arange(-.5, 12.21, .085):
        xb, xf = I(z, (0, 2, 6, 9, 11, 12.2), (-36.4, -36.0, -33.6, -30.6, -28.2, -25.6)), I(z, (0, 2, 4, 6, 8.5, 10.2, 11.3, 12.2), (21.6, 21.2, 20.2, 19.0, 17.7, 16.6, 15.4, 14.4))
        x = xf - (xf - xb) * u

        def halb(x):
            w = I(z, (0, 2, 5, 8, 10, 11.4, 12.2), (6.2, 6.1, 5.9, 5.6, 5.35, 4.95, 4.2)) - .4 * g(x, -6., 7.)
            w = w + 1.1 * g(x, 11.5, 5.) * I(z, (0, 3, 8, 11, 12.2), (.9, 1., 1., .8, .5)) + 2.1 * g(x, -24., 7.) * I(z, (0, 2, 6.5, 9.5, 12.2), (1., 1., 1., .6, .1))
            vorn, hinten = np.clip((xf - x) / 4., 0, 1), np.clip((x - xb) / 6.5, 0, 1)
            return w * (1 - (1 - vorn) ** 3.4) ** (1 / 3.4) * (1 - (1 - hinten) ** 2.3) ** (1 / 2.3)
        ring = []
        for s in (1, -1):
            xs = x if s > 0 else x[::-1]
            ys = s * halb(xs)
            dx, dy = np.gradient(xs), np.gradient(ys)
            l = np.maximum(np.hypot(dx, dy), 1e-6)
            nx, ny = dy / l, -dx / l  # nach außen: beide Hälften laufen im selben Sinn um den Rumpf
            grob, fein, korn = _rau(xs / 6.5, ys / 6.5, z / 2.2), _rau(xs / 1.5, ys / 1.5, z / .5 + 9), _rau(xs / .55, ys / .55, z / .3 + 30)
            zz = z + .22 * np.sin(xs / 8. + 1) + .1 * np.sin(ys / 3. + 2) + .3 * grob + .06 * fein  # die Bänke liegen schief und wellig
            nr = np.clip(np.searchsorted(oben, zz), 0, len(oben) - 1)
            lauf = np.where(np.abs(nx) > .72, 200 + ys, xs + s * 57)
            lang = 1.7 + 3.2 * zuf(nr, 3.)
            q = (lauf + 1.1 * _rau(lauf / 3., nr * 7.1, 3.)) / lang + nr * .37
            zelle = np.floor(q)
            rand = np.minimum(q - zelle, 1 - q + zelle) * lang
            h1, h2 = zuf(zelle, nr), zuf(zelle + 31., nr + 5.)
            hart = np.clip(1.3 - 2.5 * _bank(zz), .25, 1)
            tief = _bank(zz) * np.clip(.85 + 1.5 * grob + .5 * (h1 - .5), .1, 1.6) + (h1 - .4) * .34 * hart  # Block für Block verschieden
            tief += np.where(h2 > .86, .45 * hart, 0.) + .22 * np.clip(1 - rand / .2, 0, 1) * (h2 > .3)  # fehlende Blöcke, Klüfte
            tief += .9 * np.clip(_rau(xs / 2.6 + 50, ys / 2.6, z / 1.1) - .3, 0, 1) + .16 * fein + .07 * korn  # große Ausbrüche und Rauheit
            tief += .5 * g(xs, -11.4 + .25 * z + .7 * noise.noise(Vector((3.3, 1.1 * s, z * .7))), .3) * (z > 6)  # der große Riss quer durch den Rumpf
            mh = _mauer_h(xs, ys)
            nah = np.maximum.reduce([_mauer_h(xs + d, ys) for d in (-2.6, -1.3, 0., 1.3, 2.6)])  # über und neben dem Mauerwerk ist der Fels nur flach ausgewaschen: sonst stehen dort schwarze Kästen
            tief = np.where(z < nah + 1.2, np.minimum(tief, .16 + .1 * fein + .6 * np.clip((z - nah) / 1.2, 0, 1)), tief)
            tief = np.where(z < mh, np.where(z < 1.3, -.55, -.32 - .03 * np.floor((mh - z) / 1.5)) + .03 * fein, tief)  # Mauerwerk der Restaurierungen: glatt, steht vor dem Fels, unten noch eine Stufe
            hoch = z + (I(xs, (-30, -22, -8, 6, 14), (0., .1, -.45, 0., .35)) + .5 * grob + .12 * fein) * np.clip((z - 9.) / 3.2, 0, 1)
            ring += list(zip(xs - nx * tief, ys - ny * tief, hoch))
        ringe.append(ring)
    return _haut('rumpf', ringe)


def _sphinx_koerper(M):
    """Rumpf und Kopf als fein vernetzte Urbilder. Blick nach Osten (+x), Boden der Grube bei z = 0, Mitte im Ursprung. Echte Maße: 73 m lang, 19 m breit,
    20 m hoch; Rücken bei 12 m, Vorderpranken 15 m lang, Gesicht 4,1 m breit, Kopf mit Tuch gut 9 m tief."""
    K = M.koerper
    teile = [_sphinx_rumpf()]
    for s in (-1, 1):
        teile += [_klotz(M, (-24., s * 6.5, 3.1), (17., 5.6, 8.6), 2.9),  # Schenkel: breit und flach an der Flanke
                  _klotz(M, (-15.6, s * 8.3, 1.4), (15., 3.0, 4.4), 3.2),  # Hinterlauf flach am Boden, vorn gerundet
                  _klotz(M, (15.4, s * 5.0, 1.7), (15., 5.0, 6.6), 3.6),  # Unterarm: läuft flach in die Pranke aus
                  _klotz(M, (25.6, s * 4.3, 1.2), (20., 4.1, 4.8), 5.)]  # Vorderpranke: 15 m gerade nach vorn
        teile += [_klotz(M, (34.2, s * 4.3 + q, 1.35), (5.4, 1.2, 3.9), 2.6) for q in (-1.5, -.5, .5, 1.5)]  # vier Zehen, vorn gerundet
    schwanz = [(-35.6, -3.6, 1.2), (-34.2, -7.2, 1.1), (-30.5, -9.7, 1.0), (-25., -10.7, .95), (-19., -10.6, .9), (-13.6, -10.4, .85), (-10.6, -10.3, .8)]  # der Schwanz liegt um den rechten Schenkel
    for (x0, y0, z0), (x1, y1, z1) in zip(schwanz, schwanz[1:]):
        for q in np.linspace(0, 1, 15)[:-1]:
            teile.append(K('kugel', (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, z0 + (z1 - z0) * q), (2.0, 1.55, 1.7)))
    teile.append(K('kugel', schwanz[-1], (3., 1.8, 1.9)))
    rumpf = M.verschmelze(teile, .13, 1)
    rumpf.name = 'rumpf'
    pfote = lambda co, no: np.where((co[:, 2] < 5.) & ((co[:, 0] > 19.) | (np.abs(co[:, 1]) > 7.6)), np.clip((co[:, 2] - .2) / .4, 0, 1), 0.)
    M.weiche(rumpf, pfote, 14, .5)  # Grundkörper an den Läufen weich ineinander, die Bänke am Rumpf bleiben scharf
    g = lambda v, m, s: np.exp(-((v - m) / s) ** 2)

    def zehen_fn(co, no):
        x, y, z = co[:, 0].copy(), co[:, 1].copy(), co[:, 2].copy()
        for s in (-1, 1):
            dy = y - s * 4.3
            rille = sum(g(dy, c, .13) for c in (-1., 0., 1.)) * np.clip((x - 32.6) / 1.4, 0, 1) * .25  # drei Rillen = vier Zehen
            co -= no * (rille * ((x > 32.6) & (np.abs(dy) < 2.2) & (z < 3.7)))[:, None]
        co[:, 2] = np.maximum(co[:, 2], -.6)
        return co
    M.forme(rumpf, zehen_fn)
    return rumpf, _sphinx_kopf(M)


def _mauer_h(x, y):
    """So hoch reicht das helle Mauerwerk der Restaurierungen: in Stufen von 75 cm, an Flanken und Schultern fünf bis acht Meter hoch, Läufe und Pranken ganz; vorn zwischen den Pranken bleibt der Fels frei"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    q = np.floor(x / 1.9) * 1.9
    s = np.sign(y)
    h = 6.2 + 1.3 * np.sin(q / 5.3 + 1.7 * s) + .9 * np.sin(q / 1.7 + s * 2.) + np.interp(q, (-34, -26, -12, 2, 10, 17), (1., .6, .2, -.3, .5, -.4))
    h = np.maximum(2.25, np.floor(h / .75) * .75)
    h = np.where((x < -14.) & (np.abs(y) > 6.7), np.maximum(h, 7.9), np.where((x > 8.) & (np.abs(y) > 5.8), np.maximum(h, 5.25), h))
    h = np.where(x > 13.2, np.minimum(h, 5.25), np.where(x > 9.4, np.minimum(h, 6.75), h))
    return np.where((np.abs(y) < 2.05) & (x > 14.), 0., np.where(x > 21.8, 9., h))


def _sphinx_stoff(p, n):
    """Material nach Ort: unten und an den Pfoten das helle Mauerwerk der Restaurierungen, oben der gebankte Fels, Kopf aus härterem, dunklerem Stein"""
    x, y, z = p[0], p[1], p[2]
    if z > 12.3 and x > 5.5:
        if z > 15.2 or (x > 12.6 and z > 14.12):
            return 'kopf'
        return 'hals' if x < 12.68 and z > 13. + .3 * math.sin(x * 1.3 + y * .7) + .16 * math.sin(x * 3.7 - y * 2.9) else 'fels'  # unter dem Tuch dunkler, zerfressener Fels, vorn unter dem Kinn hell wie der Körper
    if z < float(_mauer_h(x, y)) or (z < 4.6 and abs(y) > 7.7) or (z < 2.2 and x < -34.5):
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

    # Die Wände in einem Zug, von der Nordostecke über Westen bis zur Südostecke (innen ist links): (Punkt, Höhe, Breite der Kante, Breite der Böschung).
    # Innen Fels in Bänken, oben eine unebene Kante, außen Sand, der flach unter das Gelände taucht: das liegt dort fast so hoch wie die Kante (siehe eben und loch in sphinx()). An beiden Enden laufen sie zerklüftet aus
    ecken = [((38., 19.), 5.2, 3., 14.), ((-44., 19.), 8.2, 3., 14.), ((-44., -17.), 6.6, 3., 13.), ((38., -17.), 2.6, 2.5, 10.)]
    planN = [M.plan((0, -1., .15)), M.plan((1., 0, .15)), M.plan((0, 1., .15))]
    spalten = []  # (x, y, nach außen x, y, Höhe, Kante, Böschung, Wand)
    for w, ((p, h0, k0, b0), (q, h1, k1, b1)) in enumerate(zip(ecken, ecken[1:])):
        l = math.dist(p, q)
        nx, ny = (q[1] - p[1]) / l, -(q[0] - p[0]) / l
        m = max(2, int(round(l / (2.1, 5., 27.)[st])))
        for j in range(m + 1):
            f = j / m
            h = h0 + (h1 - h0) * f
            ende = f * l if w == 0 else (1 - f) * l if w == 2 else 99.
            h *= min(1., .05 + max(0., ende + 1.6 * rausch(f * l / 2.3, 3.1, w)) / 9.) ** .7
            spalten.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, nx, ny, h, k0 + (k1 - k0) * f, b0 + (b1 - b0) * f, w))
        if w < 2:  # Fächer um die Ecke
            v = ecken[w + 2][0]
            d = math.dist(q, v)
            ox, oy = (v[1] - q[1]) / d, -(v[0] - q[0]) / d
            for i in range(1, (4, 3, 2)[st]):
                a = math.pi / 2 * i / (4, 3, 2)[st]
                spalten.append((q[0], q[1], nx * math.cos(a) + ox * math.sin(a), ny * math.cos(a) + oy * math.sin(a), h1, k1, b1, w))
    BANK = ((0., 0.), (.16, .1), (.2, .42), (.36, .3), (.4, .72), (.6, .5), (.64, .95), (.8, .8), (.86, 1.05), (1., 1.25)) if st == 0 else ((0., 0.), (.4, .5), (1., 1.25)) if st == 1 else ((0., 0.), (1., .9))
    AUSS = (.15, .35, .6, 1., 1.2) if st == 0 else (.5, 1., 1.2) if st == 1 else (1., 1.2)
    reihen = []
    for px, py, nx, ny, h, tief, breit, w in spalten:
        R3 = (lambda a, b, c: rausch(a, b, c)) if st < 2 else (lambda a, b, c: 0.)
        P2 = lambda ab, z: (px + nx * ab, py + ny * ab, z)
        lx, ly = px + nx * .7, py + ny * .7
        zeile = [P2(-.2, -1.5)]
        for f, ab in BANK:
            z = h * f + (.18 * R3(lx / 7., ly / 7., f * 5) if 0 < f < 1 else 0.)
            zeile.append(P2(ab * min(1., h / 5.) + .55 * f ** .3 * R3(lx / 3.7, ly / 3.7, z / 1.9) + .3 * (f > 0) * R3(lx / 1.6, ly / 1.6, z / .8 + 9), z * (1 + .13 * f * R3(lx / 5., ly / 5., 21.)) + .25 * (f == 1.) * R3(lx / 1.9, ly / 1.9, 33.)))
        ho = zeile[-1][2]
        zeile.append(P2(tief * (.75 + .35 * R3(lx / 6., ly / 6., 40.)), ho * (1 + .05 * R3(lx / 4., ly / 4., 44.)) + .1))
        for g in AUSS:
            ab = tief + breit * g * (1 + .16 * R3(lx / 11., ly / 11., 50.))
            zeile.append(P2(ab, min(ho, -3.5) if g > 1 else ho + .12 - 2.6 * g * g + .3 * R3((px + nx * ab) / 4.4, (py + ny * ab) / 4.4, 60.)))
        reihen.append(zeile)
    nf = len(BANK)  # so viele Reihen sind Fels, der Rest Sand
    for (r0, r1), sp in zip(zip(reihen, reihen[1:]), spalten[1:]):
        for i in range(len(r0) - 1):
            N.flaeche([r0[i], r0[i + 1], r1[i + 1], r1[i]], 'fels' if i < nf else 'grund', plan=planN[sp[7]] if i < nf else P_oben)
    # Traumstele (roter Granit) zwischen den Pranken
    bogen = [(-1.05, -.3), (-1.05, 2.55)] + [(-1.05 * math.cos(math.pi * k / 8), 2.55 + 1.05 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(1.05, 2.55), (1.05, -.3)]  # 2,1 m breit, 3,6 m hoch, oben gerundet
    N.flaeche([(23.2, y, z) for y, z in reversed(bogen)], 'granit', kantig=True)  # Schauseite nach Osten
    N.flaeche([(22.65, y, z) for y, z in bogen], 'granit', kantig=True)
    for (ya, za), (yb, zb) in zip(bogen, bogen[1:]):
        N.flaeche([(23.2, ya, za), (23.2, yb, zb), (22.65, yb, zb), (22.65, ya, za)], 'granit')
    if st < 2:
        N.quader(22.4, -1.3, -.2, 23.4, 1.3, .35, 'mauer', ohne='u')
        for x0, x1, y0, y1, h in ((4.4, 8.2, -10.6, -6.4, 2.5), (-6.4, -3.9, -9.2, -6., 1.7), (2.2, 5.4, 6.3, 10.2, 2.2), (-8.6, -6.4, 6., 8.9, 1.5)):  # gemauerte Kästen an den Flanken
            N.quader(x0, y0, -.2, x1, y1, h, 'mauer', ohne='u')

    zb, nr = zufall(612), [0]

    def klotz(x0, y0, x1, y1, z0, z1, lage, schief=.1):
        """Ein Block oder ein kurzes Stück einer Lage: Kasten mit leicht verrückten Ecken. Die uv zählen in Steinlagen von 1,5 m, damit die Seite einzelne Blöcke zeigt"""
        v = [(x + zb.uniform(-schief, schief), y + zb.uniform(-schief, schief), z + (zb.uniform(-1.6, .5) * schief if z > 0 else 0.)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        nr[0] += 1
        u0, n = 7.3 * nr[0], lage + 3 * (nr[0] % 17)
        vu, vo = n + (z0 / 1.5) % 1. if z1 - z0 < 1.45 else float(n), n + .98
        for q, l in (((0, 1, 5, 4), x1 - x0), ((1, 2, 6, 5), y1 - y0), ((2, 3, 7, 6), x1 - x0), ((3, 0, 4, 7), y1 - y0)):
            N.flaeche([v[i] for i in q], 'block', uv=[(u0, vu), (u0 + l / 1.5, vu), (u0 + l / 1.5, vo), (u0, vo)])
            u0 += l / 1.5 + .37
        lx, ly = (x1 - x0) / 1.5, (y1 - y0) / 1.5
        oben = [(0, 0), (lx, 0), (lx, ly), (0, ly)] if lx > ly else [(0, 0), (0, lx), (-ly, lx), (-ly, 0)]
        for j in range(max(1, int(round(min(lx, ly))))):  # Oberseite: je Lagenbreite ein eigener Streifen Steine
            g = max(1, int(round(min(lx, ly))))
            a, b = j / g, (j + 1) / g
            m = lambda p, q, f: tuple(p[i] + (q[i] - p[i]) * f for i in range(3))
            if lx > ly:
                q, L = [m(v[4], v[7], a), m(v[5], v[6], a), m(v[5], v[6], b), m(v[4], v[7], b)], lx
            else:
                q, L = [m(v[5], v[4], a), m(v[6], v[7], a), m(v[6], v[7], b), m(v[5], v[4], b)], ly
            N.flaeche(q, 'block', uv=[(u0, n + 2 + j + .02), (u0 + L, n + 2 + j + .02), (u0 + L, n + 2 + j + .98), (u0, n + 2 + j + .98)])

    def mauer(x0, y0, x1, y1, lage2=((0., 1.),), lage3=()):
        """Mauerzug aus Kernblöcken in Lagen von 1,5 m: die unterste ganz, darüber nur die genannten Abschnitte (Anteile der Länge). Stücke von drei bis fünf Metern,
        jedes etwas anders weit vor- oder zurückgesetzt und oben verschieden stark abgewittert"""
        lang = x1 - x0 > y1 - y0
        L0, L1 = (x0, x1) if lang else (y0, y1)
        if st == 2:
            return N.quader(x0, y0, -1.5, x1, y1, 2.6, 'block', ohne='u')
        for i, teile in enumerate((((0., 1.),), lage2, lage3)):
            for a, b in teile:
                p, ziel = L0 + (L1 - L0) * a, L0 + (L1 - L0) * b
                while ziel - p > .4:
                    q = ziel if st == 1 else p + zb.uniform(2.8, 5.2)
                    q = ziel if ziel - q < 1.6 else q
                    e0, e1 = (zb.uniform(-.05, .3) + .1 * i for _ in 'ab')
                    z0, z1 = (-1.5 if i == 0 else 1.5 * i - .25), 1.5 * (i + 1) - (abs(zb.normal(0, .22)) if st == 0 else .1)
                    klotz(*((p, y0 + e0, q, y1 - e1) if lang else (x0 + e0, p, x1 - e1, q)), z0, z1, 40 + i, .1 if st == 0 else 0.)
                    p = q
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
                for i in range(int(hoch / 1.5)):
                    klotz(x, y, x + 2., y + 2., -1.5 if i == 0 else 1.5 * i - .2, 1.5 * (i + 1) - .15 * (hoch < 2), 50 + i, .08 if st == 0 else 0.)
    # Boden des Tempels, ringsum fällt er unter das Gelände
    a, b, c, d = (38., Y0 - 2.), (X1 + 2., Y0 - 2.), (X1 + 2., Y1 + 2.), (38., Y1 + 2.)
    N.flaeche([(a[0], a[1], -.02), (b[0], b[1], -.02), (c[0], c[1], -.02), (d[0], d[1], -.02)], 'grund', plan=P_oben)
    for (p, q), (ox, oy) in (((a, b), (0, -1)), ((b, c), (1, 0)), ((c, d), (0, 1))):
        N.flaeche([(p[0] + ox * 5, p[1] + oy * 5, -2.5), (q[0] + ox * 5, q[1] + oy * 5, -2.5), (q[0], q[1], -.02), (p[0], p[1], -.02)], 'grund', plan=P_oben)
    return N


# Geländehöhe rund um die Sphinxgrube: x, y im Modell und Höhe über dem Meer
RAND = ((-53, 28, 27.6), (-8, 28, 26.3), (30, 27, 24.9), (50, 22, 20.6), (90, 21, 19.7), (91, -6, 19.7), (90, -35, 19.7), (44, -35, 19.8), (32, -25, 22.1), (0, -25, 23.8), (-53, -25, 25.9))


def sphinx(lib, aus):
    M = Mal('the-great-sphinx', lib, aus, name='Große Sphinx von Gizeh', gross=3., ao_weite=3.5, glatt=50.)
    sand = (.32, .235, .145)
    schicht = lambda k, c: k.mix(k.mal(k.spanne(k.rauschen(.5, 3, sx=.05, sz=.05, sy=1., versatz=7.7), .46, .68, 0, 1, weich=True), .4), c, (.24, .165, .10))
    M.foto('fels', 'cliff_side', 7., einfarbig=True, streu=True, hell=.41, farbe=(1.40, 1., .63), var=.10, schmutz=.28, dreck=(.17, .12, .075), streifen=.18, patina=0., kante=0, mehr=schicht, dichte=1.3)
    M.foto('hals', 'cliff_side', 3.2, einfarbig=True, streu=True, hell=.27, farbe=(1.50, 1., .56), var=.12, schmutz=.3, dreck=(.10, .07, .045), streifen=0, kante=0, dichte=1.6)  # der Hals unter dem Tuch: weicher, dunkler, zerfressener Fels
    def lagen(k, c):  # waagrechte Bänder im Stein, darüber feine senkrechte Regenspuren: keine Flecken
        c = k.mix(k.mal(k.spanne(k.rauschen(1.1, 3, sx=.06, sz=.06, sy=1., versatz=3.3), .45, .7, 0, 1, weich=True), .38), c, (.27, .145, .075))
        c = k.mix(k.mal(k.spanne(k.rauschen(2.3, 2, sx=.05, sz=.05, sy=1., versatz=8.8), .55, .75, 0, 1, weich=True), .25), c, (.52, .37, .24))
        return k.mix(k.mal(k.spanne(k.rauschen(2.6, 3, sy=.05, versatz=6.1), .5, .74, 0, 1, weich=True), .3), c, (.16, .095, .05))
    M.foto('kopf', 'Rock019', 4.2, einfarbig=True, streu=True, rau=1.75, hell=.265, farbe=(1.58, 1., .57), var=.05, schmutz=.22, dreck=(.13, .085, .05), streifen=0, patina=0., kante=0, nk=.6, mehr=lagen, dichte=2.6)  # feinkörniger, ruhiger Fels: im Gesicht soll die Form sprechen, nicht ein Fleckenmuster
    # Mauerwerk der Restaurierungen an Pranken und Flanken: heller als der Fels darüber (Foto ref/vorn.jpg, Mittagssonne: Pranke Farbton 31, 30 %, Helligkeit 172; Kopftuch 135)
    M.foto('mauer', 'sandstone_blocks_05', 2.4, einfarbig=True, nk=.45, hell=.40, farbe=(1.34, 1., .68), var=.06, schmutz=.2, dreck=sand, streifen=.1, kante=0, dichte=1.2)
    M.foto('grund', 'rocky_trail', 3., einfarbig=True, streu=True, hell=.48, farbe=(1.30, 1., .66), var=.07, schmutz=.2, dreck=sand, streifen=0, kante=0, dichte=.4)
    M.foto('block', 'sandstone_blocks_05', 3., steine=True, hell=.39, farbe=(1.45, 1., .56), var=.12, schmutz=.3, dreck=sand, streifen=.12, patina=.08, kante=.03, dichte=.8)
    M.foto('granit', 'Granite002B', 1.5, hell=.15, farbe=(1.28, .93, .76), var=.2, schmutz=.45, dreck=sand, streifen=.2, kante=.02, dichte=1.)
    M.winkel, M.rund = 72., True  # runder Fels: lieber wenige, etwas verzerrte Inseln als tausend winzige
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
    M.fertig(29.975282, 31.137656, 0., hoehe=20., wikidata='Q130958', name_lokal='أبو الهول', deckt=['the-great-sphinx', 'sphinx-temple-of-giza'], sicht=5000, front=90., licht=[1.35, 1.22, 1.05],
             # Rund um die Grube liegt das Gelände knapp unter der Oberkante der Wände, am Tempel knapp unter dem Boden; in der Grube selbst wird es ausgeschnitten
             eben={'ring': [[lon(x), lat(y)] for x, y, _ in RAND], 'hoehe': [h for _, _, h in RAND], 'rand': 4, 'saum': 45},
             loch=[[lon(x), lat(y)] for x, y in ((-50, 25), (30, 25), (37, 17), (86, 17), (86, -31), (39, -31), (37, -22), (30, -23), (-50, -23))],
             grund=[[lon(-66), lat(-31)], [lon(93), lat(-38)], [lon(93), lat(40)], [lon(-66), lat(40)]])


def eingang(N, x, y):
    """Der alte Eingang vor der Rückwand y der Nische: zwei Lagen gegeneinander gelehnter Giebelsteine über Sturz und dunklem Schacht"""
    for dz, dy in ((0., 0.), (1.3, -.5)):
        for seite in (-1, 1):
            prisma(N, [(x + seite * 3.4, 15.0 + dz), (x + seite * 2.4, 14.5 + dz), (x, 17.3 + dz), (x, 18.6 + dz)], y - 1.5 + dy, y + 1.5 + dy, 'stein', saat=900)
    prisma(N, [(x - 2.7, 13.5), (x + 2.7, 13.5), (x + 2.7, 14.7), (x - 2.7, 14.7)], y - 1.5, y + 1.25, 'stein', saat=901)
    prisma(N, [(x - 2.7, 11.0), (x - .65, 11.0), (x - .65, 13.5), (x - 2.7, 13.5)], y - 1.5, y + 1.1, 'stein', saat=902)
    prisma(N, [(x + .65, 11.0), (x + 2.7, 11.0), (x + 2.7, 13.5), (x + .65, 13.5)], y - 1.5, y + 1.1, 'stein', saat=903)
    N.quader(x - .7, y - .5, 11.0, x + .7, y + .25, 13.5, 'dunkel')


if __name__ == '__main__':
    a = argumente()
    was = a[2].split(',') if len(a) > 2 else ['cheops', 'chephren', 'mykerinos', 'sphinx']
    for w in was:
        globals()[w](a[0], a[1])
