# Wahrzeichen Venedig, vierter Teil: die Häuser am Markusplatz. vecchie (Procuratie Vecchie, Nordseite, 50 Bögen, 100 Fenster je Geschoss, Vasenzinnen), nuove (Procuratie Nuove, Südseite, 36 Joche),
# ala (Ala Napoleonica, Westseite, 15 Joche mit Attika und Standbildern), libreria (Biblioteca Marciana an der Piazzetta, 21 Joche).
# Fluchten aus der Karte im Achsenkreuz der Basilika (Ursprung und Richtung wie mark_venedig.py), Höhen aus entzerrten Fotos. Jedes Haus: x entlang der Schauseite, Schauseite blickt nach -y, z 0 = Pflaster.
# Aufruf: blender -b --factory-startup -P mark_venedig4.py -- <Texturensammlung> <Ausgabeordner> [vecchie,nuove,ala,libreria]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import UNTEN, MalS, Teile, feld, welt  # noqa: E402
from mark_venedig import BODEN, KAP, LAT, LON, NORD, figuren  # noqa: E402
from mark_venedig2 import masken, stoffe_palast  # noqa: E402
from mark_venedig3 import AUSLAGE, zeig  # noqa: E402

# Felder im Blatt ve_prok
V = [feld(1 + 124 * i, 1, 118, 392) for i in range(4)]  # Fenster der Vecchie: Glas, geschlossene Läden, roter und heller Vorhang
G = [feld(497, 1, 151, 416), feld(654, 1, 151, 416)]  # grüne Läden, weiße Flügel
G2, TUCH, RAFF = feld(811, 1, 115, 268), feld(1, 431, 168, 338), feld(176, 431, 168, 126)
KRANZ, ZUG, SIEG = feld(352, 432, 276, 168), feld(352, 612, 656, 122), feld(642, 432, 136, 166)
METOPEN, GIRLANDE = feld(0, 790, 512, 98), feld(512, 790, 512, 98)
# Häuserfluchten im Achsenkreuz der Basilika: links nach rechts, vom Platz aus gesehen
FLUCHT = {'vecchie': ((9.3, -219.6), (-32.0, -70.6)), 'nuove': ((54.5, -79.3), (66.9, -214.2)), 'ala': ((70.9, -215.1), (9.6, -219.7)), 'libreria': ((137.1, -58.9), (53.4, -66.3))}


def lage(name):
    """Länge der Front, Ort ihrer Mitte (lat, lon) und Himmelsrichtung der y-Achse"""
    a, b = FLUCHT[name]
    w = NORD + math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
    lon, lat = welt(LAT, LON, NORD)((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return math.dist(a, b), lat, lon, round((w - 90) % 360, 2)


def stoffe_platz(M, name):
    """Die Neuen Prokuratien sind ungereinigt: Wand, Zwickel und Friese fast schwarzgrau, nur Säulen und Gesimse vom Regen hell gewaschen"""
    stoffe_palast(M)
    alt = name == 'nuove'
    M.foto('prok', 've_prok', 9., schmutz=.25, var=.05, streifen=.15, kante=0, bild=True)
    M.foto('relief', 've_prok', 9., farbe=(.50, .485, .45) if alt else (1.06, 1.02, .93), schmutz=.35, var=.05, streifen=.35, kante=0, bild=True, dreck=(.07, .068, .064))
    # Istrischer Stein, gemessen an pro_ala.jpg und pro_nuove1.jpg (Sonne: 156 bis 167, 158 bis 164, 128 bis 149): hell und leicht warm, nicht betongrau
    vecchie = name == 'vecchie'
    M.farbton('stein', (.64, .60, .505) if alt else (.74, .70, .60), rau=.85, schmutz=.62 if alt else .5, var=.14, streifen=.7 if alt else .45, kante=.012, dichte=.75, dreck=(.10, .092, .078))
    M.farbton('zier2', (.54, .505, .43) if alt else (.68, .64, .545), rau=.85, schmutz=.6 if alt else .5, var=.13, streifen=.5 if alt else .35, kante=0, dreck=(.10, .092, .078))
    M.foto('istria', 've_istria', 4.16, hell=.66, farbe=(1.05, 1., .90), schmutz=.45, var=.10, streifen=.65, patina=.08, kante=0, dreck=(.13, .118, .095))
    M.foto('alt', 'white_stucco_02', 2.6, einfarbig=True, hell=.18 if alt else .46, farbe=(1.06, 1., .87), schmutz=.6, var=.2, streifen=.6, patina=.1, kante=0, dreck=(.06, .058, .054))
    M.foto('laden', 've_laden', 7.2, schmutz=.1, var=.03, streifen=0, kante=0, bild=True)
    M.foto('dach', 'clay_roof_tiles_03', 2.6, hell=.17, farbe=(1.75, .9, .58), schmutz=.35, var=.20, streifen=.30, patina=.3, kante=0, dreck=(.07, .055, .04))
    M.foto('platten', 've_masegni', 4.2, schmutz=.25, var=.08, streifen=0, kante=0)
    for n, f, r in (('putz', (.44, .37, .27), .9), ('lampe', (.13, .12, .105) if vecchie else (.52, .47, .40), .25), ('himmel', (.14, .19, .24), .2), ('decke', (.17, .14, .11), .9)):
        M.farbton(n, f, rau=r, schmutz=.35, var=.12, streifen=.2, kante=0)


def blick(P):
    """Richtung, in die eine Wand schaut"""
    return tuple(p - q for p, q in zip(P(0, 0, 1), P(0, 0, 0)))


def bild(B, P, u, z, b, h, v, f, mat='prok'):
    """Feld aus einem Bildblatt flach an der Wand; Mitte unten bei (u, z)"""
    B.N.flaeche([P(u - b / 2, z, v), P(u + b / 2, z, v), P(u + b / 2, z + h, v), P(u - b / 2, z + h, v)], mat, uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)], plan=B.M.plan(blick(P)))


def stuecke(L, gs, je):
    """Teilt eine lange Front an jeder je-ten Achse gs: jedes Stück liegt für sich im Atlas, sonst bestimmt die längste Leiste die Schärfe des ganzen Hauses"""
    k = [0.] + [g for g in gs[je:-1:je]] + [L]
    return list(zip(k, k[1:]))


def wandzug(B, P, K, z0, z1, mat, luecken=()):
    for u0, u1 in K:
        pl = B.M.plan(blick(P))
        if luecken:
            B.N.wand(P(u0, 0)[:2], P(u1, 0)[:2], z0, z1, mat, [dict(l, u=l['u'] - u0) for l in luecken if u0 <= l['u'] < u1], plan=pl)
        else:
            B.N.flaeche([P(u0, z0), P(u1, z0), P(u1, z1), P(u0, z1)], mat, plan=pl)


def gesims(B, P, K, prof, mat='stein'):
    for u0, u1 in K:
        B.profil([P(u0, 0)[:2], P(u1, 0)[:2]], prof, mat, zu=False)


def leiste(B, a, b, K, z0, z1, v, ohne='lr', mat='stein'):
    for u0, u1 in K:
        B.kasten(a, b, u0, u1, z0, z1, 0, v, mat, ohne=ohne)


def dachflaeche(B, q, u0, u1):
    """Schräge Dachfläche: q = vier Ecken, die ersten beiden an der Traufe; Ziegel laufen von der Traufe zum First"""
    l = math.dist(q[1], q[2]) / 2.6
    B.N.flaeche(q, 'dach', uv=[(u0 / 2.6, 0), (u1 / 2.6, 0), (u1 / 2.6, l), (u0 / 2.6, l)])


def satteldach(B, P, u0, u1, v0, zt, vf, zf, v1, zr):
    """Dach zwischen vorderer Traufe (v0, zt), First (vf, zf) und hinterer Traufe (v1, zr), in Stücken, damit Alter und Farbe wechseln"""
    n = max(1, round((u1 - u0) / (12 if B.st == 0 else 20)))
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        dachflaeche(B, [P(a, zt, v0), P(b, zt, v0), P(b, zf, vf), P(a, zf, vf)], a, b)
        dachflaeche(B, [P(b, zr, v1), P(a, zr, v1), P(a, zf, vf), P(b, zf, vf)], b, a)


def koerper(B, P, u0, u1, v1, zt, zr, vf, zf, mat='putz', v0=0., links=True, rechts=True, vt=0.):
    """Rück- und Stirnwände eines Hauses bis unter das Dach"""
    f = B.N.flaeche
    n = max(1, round((u1 - u0) / 18))
    for i in range(n):
        x0, x1 = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        f([P(x1, UNTEN, v1), P(x0, UNTEN, v1), P(x0, zr, v1), P(x1, zr, v1)], mat)
    if links:
        f([P(u0, UNTEN, v1), P(u0, UNTEN, v0), P(u0, zt, v0), P(u0, zt, vt), P(u0, zf, vf), P(u0, zr, v1)] if vt else [P(u0, UNTEN, v1), P(u0, UNTEN, v0), P(u0, zt, v0), P(u0, zf, vf), P(u0, zr, v1)], mat)
    if rechts:
        f([P(u1, UNTEN, v0), P(u1, UNTEN, v1), P(u1, zr, v1), P(u1, zf, vf)] + ([P(u1, zt, vt)] if vt else []) + [P(u1, zt, v0)], mat)


def arkadengang(B, P, L, boden, decke, us, b, r, tiefe=4.6, ab=0.):
    """Der Gang hinter den Bögen: Pflaster, Decke, Rückwand mit Läden, Kugellampen; us = Bogenmitten, b = Bogenbreite, r = Kämpferhöhe. ab: erst hier beginnt der Gang, davor kreuzt der Gang der Hauptfront; negativ: so weit vor dem Ende hört er auf"""
    N, st = B.N, B.st
    n, von, bis = max(1, round(L / 20)), max(0., ab), L + min(0., ab)
    for i in range(n):
        a, c = von + (bis - von) * i / n, von + (bis - von) * (i + 1) / n
        N.flaeche([P(a, boden, 0), P(c, boden, 0), P(c, boden, -tiefe), P(a, boden, -tiefe)], 'platten')
        N.flaeche([P(a, decke, -tiefe), P(c, decke, -tiefe), P(c, decke, 0), P(a, decke, 0)], 'decke')
        N.flaeche([P(a, boden, -tiefe), P(c, boden, -tiefe), P(c, decke, -tiefe), P(a, decke, -tiefe)], 'decke')
    for x, s in ((0, 1), (L, -1))[1 if ab > 0 else 0:1 if ab < 0 else 2]:
        zeig(N, [P(x, boden, 0), P(x, boden, -tiefe), P(x, decke, -tiefe), P(x, decke, 0)], tuple(s * (p - q) for p, q in zip(P(1, 0), P(0, 0))), 'decke')
        if ab:  # am Eckgang sieht man die Wand von beiden Seiten
            zeig(N, [P(x, boden, 0), P(x, boden, -tiefe), P(x, decke, -tiefe), P(x, decke, 0)], tuple(s * (q - p) for p, q in zip(P(1, 0), P(0, 0))), 'decke')
    # Vorhänge in unregelmäßigen Gruppen wie auf den Fotos: ein bis drei nebeneinander, verschieden tief herabgelassen, dann mehrere offene Bögen
    w, tuch = random.Random(round(L * 7)), []
    while len(tuch) < len(us):
        tuch += [w.choice((1, 1, 1, 2)) for _ in range(w.choice((1, 2, 2, 3)))] + [0] * w.choice((1, 2, 3, 4, 5))
    for i, u in enumerate(us):
        if von < u < bis:
            f = AUSLAGE[(i * 5 + 2 + i // 6) % 6]
            bild(B, P, u, boden + .1, b * 1.05, 3.1, -tiefe + .04, f if w.random() < .5 else lambda s, t, f=f: f(1 - s, t), 'laden')
        if tuch[i] == 1:  # Vorhang gegen die Sonne
            ab_, s0 = w.choice((.05, .15, .3, .75)), w.random() < .5
            unten = boden + ab_
            bild(B, P, u, unten, b * 1.02, r + b / 2 - unten, -.46, lambda s, t, s0=s0: TUCH(1 - s if s0 else s, t))
        elif tuch[i] == 2:
            bild(B, P, u, r - .30, b * 1.02, b / 2 + .32, -.46, RAFF)
        if st == 0:  # Kugellampe im Scheitel des Bogens
            x, y, _ = P(u, 0, -.30)
            z = r + .18
            N.dreh([(0, z - .19), (.16, z - .08), (.16, z + .08), (0, z + .19)], 'lampe', n=6, mitte=(x, y), zu=False)
            N.quader(x - .012, y - .012, z + .18, x + .012, y + .012, r + b / 2, 'rost', ohne='uo')


# ---------- Procuratie Vecchie ----------
def vecchie_form(B, *_):
    N, st, M = B.N, B.st, B.M
    L = lage('vecchie')[0]
    a, b = (-L / 2, 0.), (L / 2, 0.)
    P, n, t = B.lage(a, b), 50, L / 50
    K = stuecke(L, [t * i for i in range(n + 1)], 5 if st == 0 else 10)
    us, fs = [t * (i + .5) for i in range(n)], [t * (i + .5) / 2 for i in range(2 * n)]
    w, zs, rf = 1.16, 3.75, .54
    boden = .12
    r = random.Random(4)
    art = [r.choices((0, 1, 2, 3), (5, 5, 3, 2))[0] for _ in range(4 * n)]
    if st == 2:
        wandzug(B, P, K, UNTEN, 17.9, 'istria')
        for u in us:
            N.flaeche([P(u + x, z, .03) for x, z in ((-w, boden), (w, boden), (w, zs), (w * .7, zs + w * .7), (0, zs + w), (-w * .7, zs + w * .7), (-w, zs))], 'schatten')
        for j, z in enumerate((6.5, 11.35)):
            for i, u in enumerate(fs):
                bild(B, P, u, z, 2 * rf, 3.49, .03, V[art[j * 100 + i]])
    else:
        fein = (5, 3)[st]
        wandzug(B, P, K, UNTEN, 6.15, 'istria', [dict(u=u, z=boden, b=2 * w, h=zs - boden, bogen='rund', fuell=None, tief=.62, fein=fein) for u in us])
        arkadengang(B, P, L, boden, 5.6, us, 2 * w, zs)
        for i, u in enumerate(us):
            B.bogenring(P, u, zs, w, w + .24, 0, .08, 'stein', n=(9, 5)[st], innen=False)
            if st == 0:
                x = u - t / 2
                B.kasten(a, b, max(0, x - .47), x + .47, zs - .24, zs, 0, .09, 'stein')  # Kämpfer des Pfeilers
                B.kasten(a, b, max(0, x - .44), x + .44, UNTEN, .42, 0, .07, 'stein', ohne='u')
        for j, (z0, z1, zf) in enumerate(((6.15, 11.0, 6.55), (11.0, 15.8, 11.35))):
            zk = zf + 2.95
            wandzug(B, P, K, z0, z1, 'istria', [dict(u=u, z=zf, b=2 * rf, h=2.95, bogen='rund', fuell=None, tief=.26, fein=4) for u in fs] if st == 0 else ())
            for i, u in enumerate(fs):
                bild(B, P, u, zf, 2 * rf + .02, 3.50, -.24 if st == 0 else .015, V[art[j * 100 + i]])
                B.bogenring(P, u, zk, rf, rf + .17, 0, .10, 'stein', n=(7, 4)[st], innen=False)
            for i in range(2 * n + 1):  # Säule zwischen je zwei Fenstern
                x, y, _ = P(min(L - .16, max(.16, i * t / 2)), 0, .06)
                B.saeule(x, y, zf - .02, zk + .02, .145, 'stein', n=5 if st == 0 else None, basis=st == 0, platte=False, hk=.36)
        # Fries mit Rundfenstern
        wandzug(B, P, K, 15.8, 17.8, 'istria')
        for u in fs:
            N.flaeche([P(u + .31 * math.cos(k * math.pi / 4), 16.95 + .31 * math.sin(k * math.pi / 4), .02) for k in range(8)] if st == 0 else [P(u - .28, 16.67, .02), P(u + .28, 16.67, .02), P(u + .28, 17.23, .02), P(u - .28, 17.23, .02)], 'schatten')
            if st == 0:
                B.bogenring(P, u, 16.95, .30, .40, 0, .05, 'stein', n=8, w0=0, w1=360, innen=False, aussen=False)
    # Gesimse: über den Bögen, zwischen den Geschossen, unter und über dem Fries
    for z, h, v in ((6.12, .40, .34), (10.95, .38, .30), (15.72, .36, .32), (17.75, .50, .52)):
        if st == 2:
            leiste(B, a, b, K, z, z + h, v)
        else:
            gesims(B, P, K, [(0, z), (v * .45, z + h * .25), (v * .55, z + h * .5), (v, z + h * .7), (v, z + h), (-.9 if z > 17 else 0, z + h + (.02 if z > 17 else .06))])
    # Zinnen: über jedem Fenster ein Sockel mit großer Vase, dazwischen eine kleine
    for i in range(2 * n + 1):
        u = i * t / 2
        if i < 2 * n:
            x, y, _ = P(u + t / 4, 0, .10)
            if st == 0:
                N.quader(x - .36, y - .26, 18.25, x + .36, y + .26, 19.12, 'zier2', ohne='u')
                N.dreh([(.20, 19.12), (.31, 19.44), (.10, 19.94), (.23, 20.06), (0, 20.40)], 'zier2', n=5, mitte=(x, y), zu=False)
            elif st == 1:
                N.dreh([(.42, 18.25), (.30, 19.4), (0, 20.35)], 'zier2', n=3, mitte=(x, y), zu=False)
            else:
                q = [P(u + .30, 18.2, .1), P(u + t / 2 - .30, 18.2, .1), P(u + t / 4, 20.3, .1)]
                N.flaeche(q, 'zier2')
                N.flaeche(q[::-1], 'zier2')
        x, y, _ = P(min(L - .2, max(.2, u)), 0, .10)
        if st < 2:
            N.dreh([(.12, 18.25), (.20, 18.62), (.06, 18.92), (0, 19.28)] if st == 0 else [(.18, 18.25), (0, 19.2)], 'zier2', n=4 if st == 0 else 3, mitte=(x, y), zu=False)
    # Haus dahinter: Osthälfte 16,5 m tief, Westhälfte 10 m
    m = 75.9
    for u0, u1, v1, zr in ((0, m, -10.1, 20.3), (m, L, -16.5, 18.2)):
        satteldach(B, P, u0, u1, -.7 if st < 2 else .1, 18.24, -8.25, 21.3, v1 - .3, zr)
        koerper(B, P, u0, u1, v1, 18.2, zr, -8.25, 21.25, links=u0 == 0, rechts=u1 == L, vt=-.75)
    N.flaeche([P(m, UNTEN, -16.5), P(m, UNTEN, -10.1), P(m, 20.6, -10.1), P(m, 18.2, -16.5)], 'putz')
    if st < 2:
        for i in range(17):  # Dachfenster
            u = 5. + i * 9.
            z = lambda v: 18.24 + (21.3 - 18.24) * (-v - .7) / 7.55
            q = [P(u - 1.1, z(-3.2) + .16, -3.2), P(u + 1.1, z(-3.2) + .16, -3.2), P(u + 1.1, z(-5.6) + .16, -5.6), P(u - 1.1, z(-5.6) + .16, -5.6)]
            N.flaeche(q, 'himmel')
            if st == 0:
                o = [P(u + s * 1.1, z(v), v) for s, v in ((-1, -3.2), (1, -3.2), (1, -5.6), (-1, -5.6))]
                for k in range(4):
                    N.flaeche([o[k], o[(k + 1) % 4], q[(k + 1) % 4], q[k]], 'rost')


# ---------- Säulenordnungen der Bibliothek, von Nuove und Ala wiederholt ----------
def docken(B, P, u0, u1, z, h, v, mat='stein'):
    """Balustrade zwischen zwei Postamenten: nah einzelne Docken, sonst durchbrochene Fläche"""
    N, st = B.N, B.st
    if st == 0:
        m = max(2, round((u1 - u0) / .47))
        for j in range(m):
            x, y, _ = P(u0 + (u1 - u0) * (j + .5) / m, 0, v)
            N.dreh([(.07, z), (.13, z + h * .3), (.06, z + h)], mat, n=4, mitte=(x, y), zu=False)
    else:
        N.flaeche([P(u0, z, v), P(u1, z, v), P(u1, z + h, v), P(u0, z + h, v)], 'gelaender', uv=[(0, 0), ((u1 - u0) / h, 0), ((u1 - u0) / h, 1), (0, 1)])


def balustrade(B, a, b, L, gs, K, z, h, v, breit=.52):
    """Durchlaufende Balustrade: Sockelleiste, Handlauf, Postament vor jeder Säule"""
    P, N = B.lage(a, b), B.N
    if B.st == 2:
        leiste(B, a, b, K, z, z + h, v + .1, 'lru')
        return
    leiste(B, a, b, K, z, z + .20, v + .43, 'lru')
    o, i = v + .16, v - .16
    zu, zo = z + h - .20, z + h
    for c, d in K:
        for q in ([(c, zu, o), (d, zu, o), (d, zo, o), (c, zo, o)], [(d, zu, i), (c, zu, i), (c, zo, i), (d, zo, i)], [(c, zo, o), (d, zo, o), (d, zo, i), (c, zo, i)], [(c, zu, i), (d, zu, i), (d, zu, o), (c, zu, o)]):
            N.flaeche([P(*p) for p in q], 'stein')
    for k, g in enumerate(gs):
        B.kasten(a, b, max(0, g - breit), min(L, g + breit), z + .18, z + h + .02, 0, v + .42, 'stein', ohne='u')
        if k + 1 < len(gs):
            docken(B, P, g + breit, gs[k + 1] - breit, z + .20, h - .40, v)


def zwickel(B, P, c, z, r, b, zo, v):
    """Schwebende Siegesgöttinnen links und rechts neben einem Bogen: Mitte c, Kämpfer z, äußerer Halbmesser r, bis zur Breite b und Höhe zo"""
    for d in (-1, 1):
        um = [(b, z + .15), (b, zo), (.22, zo), (.22, z + r * .98)] + [(r * math.sin(math.radians(w)), z + r * math.cos(math.radians(w))) for w in (30, 52, 72)]
        zeig(B.N, [P(c + d * x, y, v) for x, y in um], blick(P), 'relief', uv=[SIEG(1 - (x - .22) / (b - .22), (y - z - .15) / (zo - z - .15)) for x, y in um])


def ordnung(B, name, n, rand, maske, ab=None, gang=0.):
    """Die zwei unteren Geschosse (dorisch mit Bogengang, ionisch mit Bogenfenstern) samt Stufen, Gebälk und Balustrade bis z 16,6. Liefert Wand, Lage, Länge, Jochmitten, Säulenachsen, Jochbreite und Stücke. ab: andere Wand als die Hauptfront, gang: siehe arkadengang"""
    N, st, M = B.N, B.st, B.M
    L = math.dist(*ab) if ab else lage(name)[0]
    a, b = ab or ((-L / 2, 0.), (L / 2, 0.))
    P, t = B.lage(a, b), (L - 2 * rand) / n
    us, gs = [rand + t * (i + .5) for i in range(n)], [rand + t * i for i in range(n + 1)]
    K = stuecke(L, gs, 4 if n > 20 else 3)
    r = random.Random(len(name))
    art = [r.choices((0, 1), (3, 2) if name == 'nuove' else (1, 6))[0] for _ in us]
    boden, w, zs, w2, zs2 = .45, 1.24, 3.95, .86, 13.1
    for i, (z, v) in enumerate(((.15, 1.55), (.30, 1.20), (boden, .85))):
        leiste(B, a, b, K, z - .15 if i else UNTEN, z, v, 'lru')
    if st == 2:
        wandzug(B, P, K, UNTEN, 16.6, 'alt')
        for i, u in enumerate(us):
            N.flaeche([P(u + x, z, .03) for x, z in ((-w, boden), (w, boden), (w, zs), (w * .7, zs + w * .7), (0, zs + w), (-w * .7, zs + w * .7), (-w, zs))], 'schatten')
            bild(B, P, u, 9.35, 2 * w2, 4.62, .03, G[art[i]])
        for g in gs:
            for z0, z1 in ((boden, 6.05), (9.45, 14.7)):
                N.flaeche([P(g + x, z, .47) for x, z in ((-.33, z0), (.33, z0), (.33, z1), (-.33, z1))], 'stein')
        for z0, z1, v in ((6.05, 7.1, .46), (7.1, 7.95, .9), (14.7, 15.95, .48), (15.95, 16.6, 1.05)):
            leiste(B, a, b, K, z0, z1, v)
        balustrade(B, a, b, L, gs, K, 7.95, 1.5, .25)
        return a, b, P, L, us, gs, t, K
    fein = (6, 3)[st]
    wandzug(B, P, K, UNTEN, 6.05, 'alt', [dict(u=u, z=boden, b=2 * w, h=zs - boden, bogen='rund', fuell=None, tief=.62, fein=fein) for u in us])
    arkadengang(B, P, L, boden, 6.0, us, 2 * w, zs, 5., gang)
    wandzug(B, P, K, 6.05, 14.7, 'alt', [dict(u=u, z=9.3, b=2 * w2, h=zs2 - 9.3, bogen='rund', fuell=None, tief=.42 if st == 0 else .2, fein=(5, 3)[st]) for u in us])
    for i, u in enumerate(us):
        bild(B, P, u, 9.35, 2 * w2 + .02, zs2 + w2 - 9.33, -.40 if st == 0 else -.18, G[art[i]])
        B.bogenring(P, u, zs, w, w + .30, 0, .12, 'stein', n=(10, 6)[st], innen=False)
        B.bogenring(P, u, zs2, w2, w2 + .26, 0, .12, 'stein', n=(8, 5)[st], innen=False)
        for z, bild_f, h, f in ((6.52, METOPEN, .72, .46), (15.14, GIRLANDE, .80, .46)):
            bild(B, P, u, z, t, h, f, bild_f, 'relief')
        if st:
            continue
        for k, (z, name_m, h) in enumerate(((zs + w - .06, 'loewe' if i % 2 else 'alt', .72), (zs2 + w2 - .06, 'jung' if i % 2 else 'loewe', .64))):  # Schlusssteine mit Köpfen
            B.kasten(a, b, u - .15, u + .15, z, z + .74 - .1 * k, 0, .20, 'stein')
            x, y, _ = P(u, 0, .26)
            B.standbild(maske(name_m), x, y, z + .04, h, mat='zier2')
        zwickel(B, P, u, zs, w + .28, t / 2 - .32, 6.0, .02)
        zwickel(B, P, u, zs2, w2 + .24, t / 2 - .32, 14.62, .02)
        for d in (-1, 1):
            for z0, z1, vv in ((zs - .30, zs, .14), (boden, boden + .36, .10)):  # Pfeiler des unteren Bogens: Kämpfer und Fuß
                B.kasten(a, b, *sorted((u + d * (w - .02), u + d * (w + .34))), z0, z1, 0, vv, 'stein')
            x, y, _ = P(u + d * (w2 + .17), 0, .02)  # kleine Säule neben dem Fenster, darüber ein Stück Gebälk
            B.saeule(x, y, 9.45, zs2 - .42, .135, 'stein', n=5, platte=False)
            B.kasten(a, b, *sorted((u + d * (w2 - .02), u + d * (w2 + .36))), zs2 - .42, zs2, 0, .22, 'stein')
    for g in gs:
        for z0, z1, rr, kap in ((boden, 6.05, .36, 'stein'), (9.45, 14.7, .33, 'zier')):
            x, y, _ = P(min(L - .37, max(.37, g)), 0, .16)
            q = 1.32 if kap == 'stein' else 1.5
            B.saeule(x, y, z0, z1, rr, 'stein', kap=kap, n=8 if st == 0 else None, hk=.42 if kap == 'stein' else .62, weit=q)
    gesims(B, P, K, [(0, 6.02), (.46, 6.05), (.50, 6.48), (.44, 6.52), (.44, 7.24), (.56, 7.28), (.88, 7.55), (.94, 7.92), (0, 7.97)])
    gesims(B, P, K, [(0, 14.66), (.46, 14.7), (.52, 15.10), (.44, 15.14), (.44, 15.94), (.60, 15.98), (1.04, 16.28), (1.12, 16.55), (-.2, 16.62)])
    if st == 0:  # Zahnschnitt unter dem oberen Gesims
        m = round(L / .76)
        for i in range(m):
            B.kasten(a, b, L * (i + .25) / m, L * (i + .75) / m, 15.98, 16.18, .36, .86, 'stein', ohne='o')
    balustrade(B, a, b, L, gs, K, 7.95, 1.5, .25)
    return a, b, P, L, us, gs, t, K


def nuove_form(B, fig, maske):
    """Procuratie Nuove: über den zwei Ordnungen ein drittes Geschoss, korinthisch, Fenster mit Dreiecks- und Segmentgiebeln im Wechsel"""
    N, st, M = B.N, B.st, B.M
    a, b, P, L, us, gs, t, K = ordnung(B, 'nuove', 36, .30, maske)
    wandzug(B, P, K, 16.6, 22.9, 'istria', [dict(u=u, z=18.05, b=1.24, h=3.12, bogen='recht', fuell=None, tief=.30) for u in us] if st == 0 else ())
    for i, u in enumerate(us):
        bild(B, P, u, 18.05, 1.26, 3.12, -.28 if st == 0 else .02, G2)
        z = 21.56
        um = [(-1.12, 0), (1.12, 0)] + ([(0, .66)] if i % 2 else [(1.12 * math.cos(math.radians(w)), .04 + .62 * math.sin(math.radians(w))) for w in (30, 60, 90, 120, 150)])
        if st == 2:
            N.flaeche([P(u + x, z + y, .05) for x, y in ((-1.1, 0), (1.1, 0), (0, .66))], 'stein')
            continue
        N.flaeche([P(u + x, z + y, .30) for x, y in um], 'stein')
        if st == 0:
            for (x0, y0), (x1, y1) in zip(um[1:], um[2:] + um[:1]):  # Oberseite und vortretender Rand des Giebels
                N.flaeche([P(u + x0, z + y0, .37), P(u + x0, z + y0, 0), P(u + x1, z + y1, 0), P(u + x1, z + y1, .37)], 'stein')
                N.flaeche([P(u + x0, z + y0, .37), P(u + x1, z + y1, .37), P(u + x1 * .94, z + y1 - .12, .37), P(u + x0 * .94, z + y0 - .12, .37)], 'stein')
            B.kasten(a, b, u - 1.14, u + 1.14, 21.20, 21.58, 0, .32, 'stein')
            for d in (-1, 1):
                x, y, _ = P(u + d * .80, 0, .12)
                B.saeule(x, y, 18.0, 21.2, .125, 'stein', n=5, platte=False)
            x, y, _ = P(u, 0, .2)
            N.dreh([(.10, z + .66), (.15, z + .80), (0, z + 1.12)], 'zier2', n=4, mitte=(x, y), zu=False)
        else:
            B.kasten(a, b, u - 1.1, u + 1.1, 21.20, 21.56, 0, .25, 'stein', ohne='lru')
    for g in gs:
        x, y, _ = P(min(L - .33, max(.33, g)), 0, .14)
        if st == 2:
            N.flaeche([P(g - .3, 18., .45), P(g + .3, 18., .45), P(g + .3, 22.9, .45), P(g - .3, 22.9, .45)], 'stein')
        else:
            B.saeule(x, y, 18.0, 22.9, .31, 'stein', n=8 if st == 0 else None, hk=.74, weit=1.5)
    balustrade(B, a, b, L, gs, K, 16.6, 1.4, .25)
    if st == 2:
        leiste(B, a, b, K, 22.9, 23.7, .46)
        leiste(B, a, b, K, 23.7, 24.35, 1.1)
    else:
        gesims(B, P, K, [(0, 22.86), (.46, 22.9), (.52, 23.26), (.44, 23.30), (.44, 23.66), (.60, 23.70), (1.10, 24.02), (1.18, 24.32), (-.4, 24.40)])
        m = round(L / .76)
        for i in range(m) if st == 0 else ():
            B.kasten(a, b, L * (i + .28) / m, L * (i + .72) / m, 23.70, 23.90, .36, .88, 'stein', ohne='o')
    satteldach(B, P, 0, L, -.1 if st < 2 else .1, 24.38, -8.2, 27.4, -16.8, 24.2)
    koerper(B, P, 0, L, -16.5, 24.3, 24.3, -8.2, 27.35)
    for u0, u1 in ((30.5, 41.), (49.5, 60.), (69.5, 80.), (88., 98.5), (107., 117.)) if st < 2 else ():  # Hofflügel zum Garten
        m = (u0 + u1) / 2
        koerper(B, P, u0, u1, -26.8, 15., 15., -21., 15., v0=-16.5)
        zeig(N, [P(u0, 15., -26.8), P(u1, 15., -26.8), P(m, 17.2, -26.8)], (0, 1, 0), 'putz')
        dachflaeche(B, [P(u0 - .3, 14.95, -27.), P(u0 - .3, 14.95, -16.5), P(m, 17.25, -16.5), P(m, 17.25, -27.)], 0, 10.5)
        dachflaeche(B, [P(u1 + .3, 14.95, -16.5), P(u1 + .3, 14.95, -27.), P(m, 17.25, -27.), P(m, 17.25, -16.5)], 0, 10.5)
    if st == 0:
        for i in range(9):  # Schornsteine
            x, y, _ = P(8. + i * 15., 0, -5.5 - 2 * (i % 2))
            N.quader(x - .4, y - .4, 25., x + .4, y + .4, 28.4, 'ziegel', ohne='u')
            N.quader(x - .52, y - .52, 28.4, x + .52, y + .52, 28.62, 'stein')


def ala_form(B, fig, maske):
    """Ala Napoleonica: über den zwei Ordnungen eine hohe Attika mit Reliefs und vierzehn Standbildern römischer Kaiser"""
    N, st, M = B.N, B.st, B.M
    a, b, P, L, us, gs, t, K = ordnung(B, 'ala', 15, .95, maske)
    wandzug(B, P, K, 16.6, 20.4, 'istria')
    for i, u in enumerate(us):
        if i == 7:
            bild(B, P, u, 17.65, 2.75 * t, 1.95, .06, ZUG)
        elif i not in (6, 8):
            bild(B, P, u, 17.65, t - .95, 1.95, .06, KRANZ)
    if st < 2:
        gesims(B, P, K, [(0, 16.62), (.62, 16.62), (.62, 16.95), (.10, 17.05)])
        gesims(B, P, K, [(0, 20.05), (.12, 20.1), (.18, 20.4), (.50, 20.55), (.55, 20.85), (-1., 20.9)])
    else:
        leiste(B, a, b, K, 20.3, 20.9, .5)
    for i, g in enumerate(gs):
        if i in (7, 8):
            continue
        x, y, _ = P(g, 0, .42)
        if st < 2:
            B.kasten(a, b, g - .36, g + .36, 16.9, 17.5, 0, .72, 'stein', ohne='u')
            B.standbild(fig(('prophet', 'alter', 'frau', 'dame')[(i * 3) % 4], 2), x, y, 17.5, 2.6, dreh=((i * 37) % 5 - 2) * 9, mat='zier2')
        else:
            N.dreh([(.42, 17.2), (.40, 19.2), (0, 20.1)], 'zier2', n=4, mitte=(x, y), zu=False)
    n = 5 if st == 0 else 3
    for i in range(n):
        u0, u1 = L * i / n, L * (i + 1) / n
        N.flaeche([P(u0, 20.88, -.9), P(u1, 20.88, -.9), P(u1, 21.6, -8.5), P(u0, 21.6, -8.5)], 'blech')
        N.flaeche([P(u0, 21.6, -8.5), P(u1, 21.6, -8.5), P(u1, 20.5, -17.), P(u0, 20.5, -17.)], 'blech')
    koerper(B, P, 0, L, -17., 20.88, 20.5, -8.5, 21.6, vt=-.95)


def libreria_form(B, fig, maske):
    """Biblioteca Marciana von Sansovino, das Vorbild der beiden anderen: 21 Joche an der Piazzetta, Balustrade mit Standbildern, Obelisken an den Ecken"""
    N, st = B.N, B.st
    a, b, P, L, us, gs, t, K = ordnung(B, 'libreria', 21, .45, maske)
    balustrade(B, a, b, L, gs, K, 16.6, 1.45, .25)
    for i, g in enumerate(gs):
        x, y, _ = P(min(L - .4, max(.4, g)), 0, .25)
        if i in (0, len(gs) - 1):
            N.dreh([(.50, 18.0), (.50, 18.7), (.36, 18.8), (.16, 22.6), (0, 23.0)], 'zier2', n=4, mitte=(x, y), zu=False)
        elif st == 0:
            B.standbild(fig(('prophet', 'dame', 'alter', 'frau')[(i * 3) % 4], 1), x, y, 18.05, 2.2, dreh=((i * 31) % 5 - 2) * 10, mat='zier2')
        else:
            N.dreh([(.34, 18.05), (.30, 19.8), (0, 20.3)], 'zier2', n=3, mitte=(x, y), zu=False)
    satteldach(B, P, .3, L - .3, -.3, 16.62, -6.2, 19.6, -12.3, 16.4)
    koerper(B, P, 0, L, -12., 16.6, 16.5, -6.2, 19.55, mat='istria', vt=-.35, links=False, rechts=False)
    N.flaeche([P(L - .32, 16.5, -.35), P(L - .32, 16.5, -12.2), P(L - .32, 19.55, -6.2)], 'istria')
    N.flaeche([P(.32, 16.5, -12.2), P(.32, 16.5, -.35), P(.32, 19.55, -6.2)], 'istria')
    ende = P(0, 0, -12.2)[:2], P(0, 0)[:2]
    # Stirnseite zum Campanile: drei weitere Joche
    a, b, P, L2, us, gs, t, K = ordnung(B, 'libreria', 3, .30, maske, (P(L, 0)[:2], P(L, 0, -12.2)[:2]), 5.)
    balustrade(B, a, b, L2, gs, K, 16.6, 1.45, .25)
    for i, g in enumerate(gs[1:]):
        x, y, _ = P(min(L2 - .4, g), 0, .25)
        if i == 2 or st:
            N.dreh([(.50, 18.0), (.50, 18.7), (.36, 18.8), (.16, 22.6), (0, 23.0)] if i == 2 else [(.34, 18.05), (.30, 19.8), (0, 20.3)], 'zier2', n=4, mitte=(x, y), zu=False)
        else:
            B.standbild(fig(('alter', 'dame')[i], 1), x, y, 18.05, 2.2, dreh=90 + 12 * i, mat='zier2')
    # Stirnseite zum Bacino: ebenfalls drei Joche
    a, b, P, L2, us, gs, t, K = ordnung(B, 'libreria', 3, .30, maske, ende, -5.)
    balustrade(B, a, b, L2, gs, K, 16.6, 1.45, .25)
    for i, g in enumerate(gs[:-1]):
        x, y, _ = P(max(.4, g), 0, .25)
        if i == 0 or st:
            N.dreh([(.50, 18.0), (.50, 18.7), (.36, 18.8), (.16, 22.6), (0, 23.0)] if i == 0 else [(.34, 18.05), (.30, 19.8), (0, 20.3)], 'zier2', n=4, mitte=(x, y), zu=False)
        else:
            B.standbild(fig(('dame', 'prophet')[i - 1], 1), x, y, 18.05, 2.2, dreh=-90 - 12 * i, mat='zier2')
    for v, z0, z1 in ((1.55, UNTEN, .15), (1.20, .15, .30), (.85, .30, .45), (.46, 6.05, 7.28), (.72, 7.28, 7.55), (.94, 7.55, 7.95), (.67, 7.95, 9.45), (.46, 14.7, 15.98), (.82, 15.98, 16.28), (1.12, 16.28, 16.6), (.67, 16.6, 18.05)):  # Ecke zwischen beiden Fronten
        N.quader(L / 2, -v, z0, L / 2 + v, 0., z1, 'stein', ohne=''), N.quader(-L / 2 - v, -v, z0, -L / 2, 0., z1, 'stein', ohne='')


# Prigioni Nuove, das Gefängnis am anderen Ende der Seufzerbrücke: Umriss aus der Karte im Achsenkreuz der Basilika. Die Kanalwand liegt so, dass die Brücke 1 bis 4 cm tief in ihr steckt
KNAST = [(59.3, 68.08), (116.9, 68.58), (119.0, 101.5), (103.8, 103.2), (73.7, 109.2), (71.2, 92.9), (85.7, 91.8), (85.3, 85.8), (59.6, 87.5)]
KNAST_MITTE = 88., 85.
ZELLE, ZELLE_RAND = feld(853, 22, 153, 187), feld(836, 0, 187, 230)


def gefaengnis_form(B, fig, maske):
    """Kanalwand aus Bossenquadern mit vergitterten Fenstern in drei Reihen, Pilastern und Konsolgesims; zur Riva sieben Bögen, darüber sieben Fenster mit Giebeln zwischen Halbsäulen"""
    N, st = B.N, B.st
    Q = [(x - KNAST_MITTE[0], y - KNAST_MITTE[1]) for x, y in KNAST]
    H, tief = 15.9, -3.
    # Kanalwand
    a, b = Q[0], Q[1]
    L, P, n = math.dist(a, b), B.lage(a, b), 16
    t = L / n
    gs, us = [t * i for i in range(n + 1)], [t * (i + .5) for i in range(n)]
    K = stuecke(L, gs, 4)
    fenster = [(u, z) for u in us for z in (1.1, 6.95, 11.6) if not (12.9 < u < 18.2 and 5 < z) and not (u > L - 5 and z < 5)]  # hinter der Brücke und neben dem Bogengang keine
    wandzug(B, P, K, tief, H, 'rustika', [dict(u=u, z=z, b=1.22, h=1.5, bogen='recht', fuell=None, tief=.45) for u, z in fenster] if st == 0 else ())
    for u, z in fenster:
        if st == 0:
            bild(B, P, u, z, 1.24, 1.5, -.42, ZELLE, 'rio')
            if z == 6.95:  # Verdachung auf zwei Konsolen
                B.kasten(a, b, u - .95, u + .95, 8.95, 9.2, 0, .42, 'stein')
                for d in (-.72, .72):
                    B.kasten(a, b, u + d - .13, u + d + .13, 8.5, 8.95, 0, .30, 'stein', ohne='o')
        else:
            bild(B, P, u, z - .15, 1.5, 1.8, .02, ZELLE_RAND, 'rio')
    leiste(B, a, b, K, 4.7, 5.35, .16)
    for g in gs[1:-1] if st < 2 else ():
        if not 13 < g < 18.2:
            B.kasten(a, b, g - .32, g + .32, 5.35, 14.6, 0, .12, 'rustika', ohne='uo')
            for z0, z1, v in ((5.35, 5.8, .22), (14.2, 14.6, .24)):
                B.kasten(a, b, g - .4, g + .4, z0, z1, 0, v, 'stein')
    # Seite zur Riva degli Schiavoni
    a2, b2 = Q[1], Q[2]
    L2, P2, m = math.dist(a2, b2), B.lage(a2, b2), 7
    rand = .9
    t2 = (L2 - 2 * rand) / m
    us2, gs2 = [rand + t2 * (i + .5) for i in range(m)], [rand + t2 * i for i in range(m + 1)]
    K2 = stuecke(L2, gs2, 4)
    if st < 2:
        wandzug(B, P2, K2, UNTEN, 6.3, 'rustika', [dict(u=u, z=.2, b=3., h=3.5, bogen='rund', fuell=None, tief=.7, fein=(7, 4)[st]) for u in us2])
        arkadengang(B, P2, L2, .2, 6.1, [], 3., 3.7, 4.4)
    else:
        wandzug(B, P2, K2, UNTEN, 6.3, 'rustika')
        for u in us2:
            N.flaeche([P2(u + x, z, .03) for x, z in ((-1.5, .2), (1.5, .2), (1.5, 3.7), (1.05, 4.75), (0, 5.2), (-1.05, 4.75), (-1.5, 3.7))], 'schatten')
    leiste(B, a2, b2, K2, UNTEN, .2, .5)
    wandzug(B, P2, K2, 6.3, H, 'istria', [dict(u=u, z=8.1, b=1.8, h=4.1, bogen='recht', fuell=None, tief=.4) for u in us2] if st == 0 else ())
    for i, u in enumerate(us2):
        bild(B, P2, u, 8.1, 1.82, 4.1, -.38 if st == 0 else .02, G2)
        if st == 2:
            continue
        B.bogenring(P2, u, 3.7, 1.5, 1.95, 0, .14, 'stein', n=(9, 5)[st], innen=False)
        um = [(-1.35, 0), (1.35, 0)] + ([(0, .85)] if i % 2 == 0 else [(1.35 * math.cos(math.radians(w)), .8 * math.sin(math.radians(w))) for w in (30, 60, 90, 120, 150)])
        N.flaeche([P2(u + x, 12.75 + y, .36) for x, y in um], 'stein')
        for (x0, y0), (x1, y1) in zip(um[1:], um[2:] + um[:1]):
            N.flaeche([P2(u + x0, 12.75 + y0, .36), P2(u + x0, 12.75 + y0, 0), P2(u + x1, 12.75 + y1, 0), P2(u + x1, 12.75 + y1, .36)], 'stein')
        B.kasten(a2, b2, u - 1.35, u + 1.35, 12.4, 12.75, 0, .36, 'stein')
        for d in (-1, 1):
            B.kasten(a2, b2, *sorted((u + d * .92, u + d * 1.18)), 8.1, 12.4, 0, .16, 'stein', ohne='uo')
    for g in gs2:
        if st == 2:
            N.flaeche([P2(g - .33, 7.2, .4), P2(g + .33, 7.2, .4), P2(g + .33, 14.6, .4), P2(g - .33, 14.6, .4)], 'stein')
            continue
        x, y, _ = P2(g, 0, .16)
        B.saeule(x, y, 7.5, 14.6, .36, 'stein', n=9 if st == 0 else None, hk=.62, weit=1.5)
        B.kasten(a2, b2, g - .6, g + .6, 6.9, 7.5, 0, .72, 'stein')
    leiste(B, a2, b2, K2, 6.2, 6.9, .4)
    # Kranzgesims auf Konsolen um beide Schauseiten, Ecke geschlossen
    for (c, d, Pq, Kq, Lq) in ((a, b, P, K, L), (a2, b2, P2, K2, L2)):
        gesims(B, Pq, Kq, [(0, 14.6), (.30, 14.65), (.34, 15.1), (.22, 15.15), (.22, 15.8), (.95, 15.95), (1.05, 16.5), (-.3, 16.6)] if st < 2 else [(0, 14.6), (.3, 14.7), (.3, 15.8), (1., 16.), (1., 16.5), (-.3, 16.6)])
        for i in range(round(Lq / 1.1)) if st == 0 else ():
            u = (i + .5) * Lq / round(Lq / 1.1)
            B.kasten(c, d, u - .17, u + .17, 15.2, 15.85, .2, .8, 'stein', ohne='o')
    x, y = Q[1]
    for v, z0, z1 in ((.30, 14.65, 15.8), (.95, 15.9, 16.2), (1.02, 16.2, 16.55)):
        N.quader(x - .02, y - v, z0, x + v, y + .02, z1, 'stein', ohne='')
    # übrige Mauern und Dächer
    for i in range(2, len(Q)):
        c, d = Q[i], Q[(i + 1) % len(Q)]
        N.flaeche([(*c, tief), (*d, tief), (*d, 16.5), (*c, 16.5)], 'putz', plan=B.M.plan((d[1] - c[1], c[0] - d[0], 0)))
    satteldach(B, P, 0, L - 15., -.25, 16.55, -7.5, 19.2, -15., 16.5)
    satteldach(B, P2, 15., L2, -.25, 16.55, -7.5, 19.2, -15., 16.5)
    A, I = (*P(L - 7.5, 0, -7.5)[:2], 19.2), (*P(L - 15., 0, -15.)[:2], 16.5)  # Walm über der Ecke: First und Kehle
    for Pq, q, us in ((P, [P(L - 15., 16.55, -.25), P(L, 16.55, -.25), A, P(L - 15., 19.2, -7.5)], (0, 15., 7.5, 0)), (P, [I, P(L - 15., 19.2, -7.5), A], (0, 0, 7.5)),
                      (P2, [P2(0, 16.55, -.25), P2(15., 16.55, -.25), P2(15., 19.2, -7.5), A], (0, 15., 15., 7.5)), (P2, [P2(15., 16.5, -15.), I, A, P2(15., 19.2, -7.5)], (15., 0., 7.5, 15.))):
        zeig(N, q, (0, 0, 1), 'dach', uv=[(u / 2.6, 0 if p[2] < 17 else 2.95) for u, p in zip(us, q)])
    N.flaeche([(*q, 16.5) for q in (Q[8], Q[7], Q[6], Q[5], Q[4], Q[3], Q[2], Q[1], Q[0])][::-1], 'dach')
    for Pq, s, vf, vh, zf in ((P, 0., -7.5, -15., 19.2), (P2, L2, -7.5, -15., 19.2)):  # freie Giebel
        q = [Pq(s, 16.5, -.25), Pq(s, 16.5, vh), Pq(s, zf, vf)]
        r = tuple((1 if s else -1) * (p - o) for p, o in zip(Pq(1, 0), Pq(0, 0)))
        zeig(N, q, r, 'putz')


def gefaengnis(lib, aus):
    M = MalS('new-prisons', lib, aus, name='Prigioni Nuove', atlas=(2048, 1024, 512), gross=3., orm=True)
    stoffe_platz(M, 'gefaengnis')
    M.foto('rustika', 've_rustika', 4.16, hell=.48, farbe=(1.27, 1., .83), schmutz=.45, var=.12, streifen=.6, kante=0, dreck=(.10, .092, .08))
    for st in (0, 1, 2):
        B = Teile(M, 'knast%d' % st, st, kap=KAP, saat=8)
        B.deckel = True
        gefaengnis_form(B, None, None)
        M.stufe(st, B.N, kaefig=(.35, .4, .9)[st])
    lon, lat = welt(LAT, LON, NORD)(*KNAST_MITTE)
    W = welt(lat, lon, NORD)
    M.fertig(lat, lon, NORD, name_lokal='Prigioni Nuove', sicht=700., hoehe=BODEN, grund=[W(x - KNAST_MITTE[0], y - KNAST_MITTE[1]) for i, (x, y) in enumerate(KNAST) if i not in (6, 7)])  # ohne die Hofkerbe: die Mitte des Kartenhauses fällt genau hinein, sonst bleibt es stehen


def haus(name, kennung, titel, wd, form, kaefig, umriss):
    """Baut und backt ein Haus am Platz; umriss(h): Grundfläche in Modellachsen, h = halbe Länge"""
    def bau(lib, aus):
        M = MalS(kennung, lib, aus, name=titel, atlas=(2048, 1024, 512), gross=3., orm=True)
        stoffe_platz(M, name)
        for st in (0, 1, 2):
            B = Teile(M, name + '%d' % st, st, kap=KAP, saat=len(name))
            B.deckel = True
            form(B, figuren(M, st), masken(M, st, (100, 56) if name == 'nuove' else (260, 140)))
            M.stufe(st, B.N, kaefig=kaefig[st])
        L, lat, lon, nord = lage(name)
        W = welt(lat, lon, nord)
        M.fertig(lat, lon, nord, wikidata=wd, name_lokal=titel, sicht=900., hoehe=BODEN, grund=[W(*p) for p in umriss(L / 2)])
    return bau


ALLE = {'vecchie': haus('vecchie', 'procuratie', 'Procuratie Vecchie', 'Q162796', vecchie_form, (.35, .4, .9), lambda h: ((-h, -.3), (h, -.3), (h, 16.6), (75.9 - h, 16.6), (75.9 - h, 10.2), (-h, 10.2))),
        'nuove': haus('nuove', 'procuratie-nuove', 'Procuratie Nuove', None, nuove_form, (.35, .4, .9), lambda h: ((-h, -.8), (h, -.8), (h, 17.), (h - 18., 27.2), (30. - h, 27.2), (-h, 17.))),
        'ala': haus('ala', 'ala-napoleonica', 'Ala Napoleonica', None, ala_form, (.35, .4, .9), lambda h: ((-h, -.8), (h, -.8), (h, 17.), (-h, 17.))),
        'libreria': haus('libreria', 'biblioteca-nazionale-marciana', 'Biblioteca Marciana', 'Q578460', libreria_form, (.35, .4, .9), lambda h: ((-h, -.8), (h, -.8), (h, 12.2), (-h, 12.2)))}
ALLE['gefaengnis'] = gefaengnis
vecchie, nuove, ala, libreria = (ALLE[k] for k in ('vecchie', 'nuove', 'ala', 'libreria'))

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
