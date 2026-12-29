# Wahrzeichen Paris, zweiter Teil: pyramide, carrousel, triumphbogen, obelisk, louvre_hof (zweimal gestellt: Richelieu und Denon), louvre_sully, louvre_lang (zweimal: Marsan und Flore).
# Lage und Grundriss aus der Karte (OpenStreetMap), Aufbau nach Fotos. z oben, Meter, Boden z 0. Achse der Stadt: +y = Westnordwest (Kompass 296), x = Nordnordost
# Aufruf: blender -b --factory-startup -P mark_paris2.py -- <Texturensammlung> <Ausgabeordner> [pyramide,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, R, argumente  # noqa: E402
from mark_bau import Figuren, Reliefs, welt  # noqa: E402
from typ_kirchen import UNTEN, Bau  # noqa: E402

# Stein des Triumphbogens: an der Weltansicht geeicht (Ziel in der Sonne: Farbton 37, Sättigung 9 bis 13 %, Helligkeit 205)
ARC_HELL, ARC_FARBE = .60, (1.17, 1., .86)  # gemessen 28.12.: mit .52 und (1.10, 1, .80) war die Sonnenseite 190 bis 195 hell, Farbton 46 bis 48 (zu gelb), Sättigung 13 %
KALK = dict(einfarbig=True, streu=True, hell=.52, farbe=(1.10, 1., .80), schmutz=.42, var=.09, streifen=.4, patina=.08, kante=.01, dreck=(.15, .135, .11))


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def deckel(N, r, z, mat, unten=False):
    N.flaeche([(x, y, z) for x, y in (r[::-1] if unten else r)], mat)


# ---------- Glaspyramide mit drei kleinen. Rauten aus Stahl als durchbrochene Fläche dicht über dem Glas ----------
def pyramidenform(M, name, st):
    B = Bau(M, name, st)
    N, f = B.N, B.N.flaeche

    def pyr(cx, cy, h, hoch, w0, raute):
        k = [(cx + h * 2 ** .5 * math.cos(w0 + math.pi / 2 * i), cy + h * 2 ** .5 * math.sin(w0 + math.pi / 2 * i)) for i in range(4)]
        for i in range(4):
            a, b = k[i], k[(i + 1) % 4]
            L, s = math.dist(a, b), math.hypot(h, hoch)
            nx, ny = (b[1] - a[1]) / L, (a[0] - b[0]) / L
            for v, z, mat in ((0., .55, 'pglas'), (.05, .57, 'netz')) if st < 2 else ((0., .55, 'pglasfern'),):
                o = (nx * v, ny * v)
                f([(a[0] + o[0], a[1] + o[1], z), (b[0] + o[0], b[1] + o[1], z), (cx + o[0], cy + o[1], hoch)], mat, uv=[(0, 0), (L / raute[0], 0), (L / raute[0] / 2, s / raute[1])] if mat == 'netz' else None)
            B.kasten(a, b, -.35, L + .35, UNTEN, .55, 0., .35, 'granit')
            if st < 2:  # Gratprofil
                d = .13 if hoch > 10 else .07
                e = ((a[0] - cx) / (h * 2 ** .5), (a[1] - cy) / (h * 2 ** .5))
                q = (-e[1] * d, e[0] * d)
                p = lambda s_, t: (a[0] * (1 - t) + cx * t + e[0] * .06 + q[0] * s_, a[1] * (1 - t) + cy * t + e[1] * .06 + q[1] * s_, .55 + (hoch - .55) * t + .06)
                f([p(-1, 0), p(1, 0), p(1, 1), p(-1, 1)], 'stahl')
    pyr(0, 0, 17.7, 21.6, math.pi / 4, (35.4 / 18, math.hypot(17.7, 21.6) / 9))  # 18 Scheiben an jeder Kante, 18 Reihen bis zur Spitze: eine Raute ist 1,97 m breit und 3,10 m hoch
    for x, y in ((45., 3.5), (-45.5, -4.5), (4.5, -46.)):
        pyr(x, y, 4.0, 5.0, 0., (2., math.hypot(4., 5.) / 2))  # vier Scheiben je Kante
    # Eingang im Westen: Glasportal im Fuß der Pyramide, vier Scheiben breit. Klar wie die Pyramide selbst: ein dunkler Kasten stünde aus 150 m als schwarzer Balken im Glas
    if B.auf:
        N.quader(-3.9, 13.6, .1, 3.9, 18.1, 4.3, 'eingang', ohne='u')
        N.quader(-4.05, 13.5, 4.3, 4.05, 18.3, 4.5, 'stahl')
        for i in range(5):
            x = -3.9 + 7.8 * i / 4
            N.quader(x - .05, 18.05, .1, x + .05, 18.2, 4.3, 'stahl', ohne='uo')
    return N


def pyramide(lib, aus):
    LAT, LON, NORD = 48.861013, 2.335853, 296.
    M = Mal('louvre-pyramid', lib, aus, name='Glaspyramide im Innenhof des Louvre', gross=3., atlas=(1024, 512, 256), orm=True)
    # klares Glas: man sieht die Flügel dahinter, darüber liegt der gespiegelte Himmel; das Gitter ist dünner dunkler Stahl (5 cm auf 2,95 m Raute)
    M.farbton('pglas', (.78, .85, .90), rau=.05, glanz=1., schmutz=.04, var=.05, streifen=0, kante=0, durch=.42)
    M.farbton('pglasfern', (.40, .48, .55), rau=.12, glanz=1., schmutz=.1, var=.08, streifen=0, kante=0)
    M.farbton('eingang', (.62, .70, .76), rau=.05, glanz=1., schmutz=.04, kante=0, durch=.38)
    M.farbton('stahl', (.17, .18, .19), rau=.35, schmutz=.1, kante=0)
    M.foto('netz', 'PaintedMetal012', 1., einfarbig=True, hell=.11, farbe=(1., 1.02, 1.05), schmutz=0, kante=0, gitter=(2, 1., .024, 0.))
    M.foto('granit', 'Granite002B', 2.4, einfarbig=True, hell=.24, farbe=(1., 1., 1.), schmutz=.3, var=.06, streifen=.1, kante=.004)
    M.farbton('blei', (.1, .1, .1), rau=.5)
    for st in (0, 1, 2):
        M.stufe(st, pyramidenform(M, 'pyr%d' % st, st), kaefig=(.05, .1, .3)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q13397', name_lokal='Pyramide du Louvre', deckt=['louvre-pyramid'], sicht=1500, ao=.5, hoehe=36.0, eben={'ring': [w(*p) for p in rechteck(-52, -53, 52, 19)], 'hoehe': 36.0, 'rand': 40.0, 'saum': 40.0}, grund=[w(*p) for p in rechteck(-52, -53, 52, 19)])


# ---------- Triumphbogen des Carrousel: drei Durchgänge, acht Säulen aus rosa Marmor, Soldaten, Quadriga ----------
def carrouselform(M, name, st, rel=None):
    B = Bau(M, name, st, sockel='stein', hoch=.7)
    N = B.N
    X, Y, ZK, ZO = 8.75, 3.35, 10.3, 14.6
    b0, b1 = (dict(b=3.9, h=5.3), dict(b=2.7, h=3.2))
    for a, b, s in (((-X, -Y), (X, -Y), 1), ((X, Y), (-X, Y), -1)):
        ls = [dict(u=u, z=-1.4, bogen='rund', fuell=None, gewaende='stein' if st == 0 else None, rahmen=.36, tief=Y, fein=(9, 5, 3)[st], b=q['b'], h=q['h'] + 1.4) for u, q in ((X - 5.6, b1), (X, b0), (X + 5.6, b1))]
        B.N.wand(a, b, UNTEN, ZK, 'stein', B.grob(ls) if st else ls, tiefe=Y, laibung='stein', plan=M.plan((0, -s, 0)), fein=(9, 5, 3)[st])
        P = B.lage(a, b)
        for u in (X - 7.75, X - 2.95, X + 2.95, X + 7.75):
            B.kasten(a, b, u - .82, u + .82, UNTEN, 2.55, 0., 1.85, 'stein', ohne='u')
            if B.auf:
                B.kasten(a, b, u - .95, u + .95, UNTEN, .5, 0., 1.98, 'stein', ohne='u', fase=.1)
                B.kasten(a, b, u - .95, u + .95, 2.45, 2.75, 0., 1.98, 'stein')
            x, y, _ = P(u, 0, 1.0)
            if st == 2:
                N.dreh([(.42, 2.7), (.36, 9.4)], 'marmor', n=5, mitte=(x, y), zu=False)
            else:
                N.dreh([(.56, 2.75), (.56, 2.95), (.44, 3.1)], 'bronze', n=(14, 8)[st], mitte=(x, y), zu=False)
                N.dreh([(.43, 3.05), (.43, 5.), (.36, 8.55)], 'marmor', n=(14, 8)[st], mitte=(x, y), zu=False)
                N.dreh([(.36, 8.5), (.40, 8.6), (.42, 9.0), (.58, 9.35)], 'bronze', n=(14, 8)[st], mitte=(x, y), zu=False)
                N.quader(x - .62, y - .62, 9.33, x + .62, y + .62, 9.75, 'stein')
            B.kasten(a, b, u - .62, u + .62, 9.7, ZK + .55, 0., 1.62, 'rotmarmor' if B.auf else 'stein')
        if st == 0:
            for u in (X - 5.6, X, X + 5.6):  # Kämpfer
                w, z = (1.95, 5.3) if u == X else (1.35, 3.2)
                for s_ in (-1, 1):
                    B.kasten(a, b, u + s_ * (w + .3) - .3, u + s_ * (w + .3) + .3, z - .25, z + .1, 0., .14, 'stein')
            for u in (X - 5.4, X + 5.4):  # gerahmte Reliefs über den Seitenbögen
                for z0, z1 in ((6.0, 8.3), (8.6, 9.4)):
                    B.kasten(a, b, u - 1.7, u + 1.7, z0 - .14, z0, 0., .1, 'stein')
                    B.kasten(a, b, u - 1.7, u + 1.7, z1, z1 + .14, 0., .1, 'stein')
                    if rel:
                        rel.reihe(a, b, u - 1.6, u + 1.6, z0 + .03, (z1 - z0) * .96, 9 if z0 < 7 else 7, .14)
            if rel:
                rel.reihe(a, b, X - 2.35, X - 1.7, 6.6, 2.4, 1, .16, 1.7, 40.)
                rel.reihe(a, b, X + 1.7, X + 2.35, 6.6, 2.4, 1, .16, 1.7, 40.)
                for u in (X - 5.3, X + 5.3):
                    rel.reihe(a, b, u - 1.7, u + 1.7, 12.6, 1.55, 9, .14)
        if B.auf:
            B.kasten(a, b, X - 2.3, X + 2.3, 12.45, 14.3, 0., .06, 'tafel')
    for a, b in (((X, -Y), (X, Y)), ((-X, Y), (-X, -Y))):  # Schmalseiten mit Querdurchgang
        B.N.wand(a, b, UNTEN, ZK, 'stein', [dict(u=Y, z=-1.4, b=1.9, h=4.2, bogen='rund', fuell='dunkel', tief=1.2, fein=(7, 4, 2)[st])] if st < 2 else [], tiefe=.4, laibung='stein', plan=M.plan((1 if b[1] > 0 else -1, 0, 0)))
    r = rechteck(-X, -Y, X, Y)
    B.profil(r, [(0, ZK - .55), (.06, ZK - .5), (.06, ZK + .5)] if st < 2 else [(0, ZK), (.06, ZK + .5)], 'rotmarmor' if B.auf else 'stein')
    us = (-7.75, -2.95, 2.95, 7.75)
    unten = [(-X, -Y)] + [p for u in us for p in ((u - .66, -Y), (u - .66, -Y - 1.66), (u + .66, -Y - 1.66), (u + .66, -Y))] + [(X, -Y)]
    ring = unten + [(-x, -y) for x, y in unten]
    if st == 2:
        ring = rechteck(-X, -Y - 1.4, X, Y + 1.4)
    B.profil(ring, [(0, ZK + .5), (.12, ZK + .6), (.16, ZK + .95), (.5, ZK + 1.1), (.72, ZK + 1.2), (.72, ZK + 1.45), (.85, ZK + 1.6), (0, ZK + 1.75)] if st == 0 else [(0, ZK + .5), (.8, ZK + 1.2), (.85, ZK + 1.6), (0, ZK + 1.75)], 'stein')
    if st == 0:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            L = math.dist(a, b)
            for i in range(int(L / .42)):
                u = (i + .5) * L / int(L / .42)
                B.kasten(a, b, u - .11, u + .11, ZK + .96, ZK + 1.16, .1, .5, 'stein', ohne='o')
    if st == 2:
        deckel(N, ring, ZK + 1.74, 'stein')
        deckel(N, ring, ZK + .5, 'stein', True)
    else:  # Deckplatte nur dort, wo das Gesims vorspringt
        deckel(N, r, ZK + 1.74, 'stein')
        for u in us:
            for s in (-1, 1):
                k = rechteck(u - .66, min(s * Y, s * (Y + 1.66)), u + .66, max(s * Y, s * (Y + 1.66)))
                deckel(N, k, ZK + 1.74, 'stein')
                deckel(N, k, ZK + .5, 'stein', True)
    for i in range(4):  # Attika
        B.wand(r[i], r[(i + 1) % 4], ZO - .1, 'stein', z0=ZK + 1.7, ecke=0.)
    for u in us:
        for s in (-1, 1):
            N.quader(u - .5, s * (Y + .55) - .55, ZK + 1.7, u + .5, s * (Y + .55) + .55, ZK + 2.35, 'stein', ohne='u')
    B.gesims(r, ZO - .2, v=.35, h=.4)
    deckel(N, r, ZO + .15, 'stein')
    N.quader(-3.1, -2.2, ZO, 3.1, 2.2, ZO + .8, 'stein', ohne='u')
    return N


def carrousel(lib, aus):
    LAT, LON, NORD = 48.861728, 2.332909, 296.
    M = Mal('arc-de-triomphe-du-carrousel', lib, aus, name='Arc de Triomphe du Carrousel', gross=2., atlas=(2048, 1024, 512))
    M.foto('stein', 'sandstone_blocks_05', 2.2, **{**KALK, 'hell': .42, 'farbe': (1.12, 1., .78), 'schmutz': .5})
    M.foto('marmor', 'Marble016', 1.6, einfarbig=True, hell=.40, farbe=(1.42, .95, .84), schmutz=.35, var=.22, streifen=.35, kante=0, rau=.4)
    M.farbton('rotmarmor', (.20, .075, .055), rau=.4, schmutz=.35, var=.22, streifen=.3, kante=0)
    M.farbton('bronze', (.075, .085, .075), rau=.45, schmutz=.4, var=.15, kante=0)
    M.farbton('kupfer', (.115, .17, .15), rau=.45, schmutz=.45, var=.15, streifen=.4, kante=0)
    M.farbton('gold', (.80, .55, .14), rau=.3, glanz=1., schmutz=.2, kante=0)
    M.foto('tafel', 'Rock019', 3., einfarbig=True, hell=.42, farbe=(1.1, .98, .84), schmutz=.4, var=.08, streifen=.2, kante=0)
    M.farbton('dunkel', (.03, .027, .024), rau=.95, schmutz=0, kante=0)
    M.winkel = 55.
    probe = getattr(M, 'probe', False)
    rel, HQ, pferde = Reliefs(M, tief=.085), 15.4, []
    fein = carrouselform(M, 'fein', 0, rel)
    if not probe:
        import mark_berlin as T
        alt, T.HQ = T.HQ, HQ
        pferde = [(o, n) for o, n in T.standbilder(M)]
        T.HQ = alt
        import mathutils
        for o, _ in pferde:  # Gespann nach den Pferden von San Marco: kleiner, vier Tiere dicht nebeneinander, Blick nach Osten (-y)
            o.data.transform(mathutils.Matrix.Translation((0, 0, HQ)) @ mathutils.Matrix.Rotation(math.pi, 4, 'Z') @ mathutils.Matrix.Diagonal((.52, .52, .58, 1)) @ mathutils.Matrix.Translation((0, 0, -HQ)))
    urbild = None if probe else [M.objekt(fein, 'fein')] + rel.aus + [o for o, _ in pferde]
    for st in (0, 1, 2):
        F, G = Figuren(M, 'stein', (420, 90, 0)), Figuren(M, 'gold', (520, 110, 24))
        for u in (-7.75, -2.95, 2.95, 7.75):
            for s in (-1, 1):
                F.figur(u, s * 3.95, 12.65, 2.35, 0. if s < 0 else 180.)
        for u in (-2.75, 2.75):
            G.figur(u, -1.2, 15.4, 2.1, 0.)
        N = M.netz('gespann%d' % st)
        for i, (o, n) in enumerate(pferde):
            N.aus(M.dezimiere(o, max(20, n[st] * 2 // 3), 'g%d_%d' % (st, i)), 'kupfer')
        N2 = G.netz(st)
        M.stufe(st, [carrouselform(M, 'bogen%d' % st, st), F.netz(st), N2, N], quelle=urbild if st else None if probe else urbild, kaefig=(.1, .25, .7)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q631104', name_lokal='Arc de Triomphe du Carrousel', deckt=['arc-de-triomphe-du-carrousel'], sicht=1800, enge=[{'a': [x, -5.2], 'b': [x, 5.2], 'frei': f, 'hoch': h} for x, f, h in ((0., 1.9, 7.2), (-5.6, 1.3, 4.5), (5.6, 1.3, 4.5))], grund=[w(*p) for p in rechteck(-10, -6, 10, 6)])


# ---------- Triumphbogen am Étoile: 45 x 22 m, 49,5 m hoch, vier Figurengruppen, Fries, Schilde in der Attika ----------
def bogenform(M, name, st, rel=None):
    B = Bau(M, name, st, sockel='stein', hoch=1.4)
    N = B.N
    # Höhen nach dem Aufriss von 1836 (Monuments publics, Tafel 1, Maßstab 4 mm je Meter): Kämpfer 22, Gebälk 31,6 bis 38,6, Attika bis 45,2, Palmetten bis 46,9
    X, Y, W, ZI, ZG, ZA, ZO = 22.3, 11.0, 7.3, 21.5, 31.7, 41.0, 45.0
    fein = (18, 9, 5)[st]
    plan = {}
    for a, b, s in (((-X, -Y), (X, -Y), 1), ((X, Y), (-X, Y), -1)):  # Hauptseiten: großer Bogen, 29,2 m hoch
        N.wand(a, b, UNTEN, ZG, 'stein', [dict(u=X, z=-1.4, b=2 * W, h=21.9 + 1.4, bogen='rund', fuell=None, tief=.03, fein=fein)], tiefe=.03, laibung='stein', plan=M.plan((0, -s, 0)), fein=fein)
        P = B.lage(a, b)
        for u0, u1 in ((0., X - W), (X + W, 2 * X)):
            B.kasten(a, b, u0 - (.5 if u0 == 0 else 0), u1 + (.5 if u1 > 40 else 0), ZI - 1.7, ZI - .4, 0., .22, 'stein')
            B.kasten(a, b, u0 - (.9 if u0 == 0 else -.0), u1 + (.9 if u1 > 40 else 0), ZI - .4, ZI + .5, 0., .85, 'stein', fase=.12)
            B.kasten(a, b, u0, u1, UNTEN, 1.9, 0., .55, 'stein', ohne='u', fase=.2)
            B.kasten(a, b, u0, u1, 5.7, 6.1, 0., .4, 'stein', fase=.1)
            m = X + (-1 if u0 == 0 else 1) * 15.3
            B.kasten(a, b, m - 2.9, m + 2.9, UNTEN, 6.3, 0., 2.5, 'stein', ohne='u')  # Sockel der Gruppen
            if B.auf:
                B.kasten(a, b, m - 3.15, m + 3.15, 5.65, 6.15, 0., 2.75, 'stein')
                B.kasten(a, b, m - 3.2, m + 3.2, UNTEN, 1.9, 0., 2.85, 'stein', ohne='u', fase=.2)
                B.kasten(a, b, m - 3.2, m + 3.2, 6.3, 7.3, 0., 2.3, 'stein', ohne='u')
                for z0, z1, d0, d1 in ((24.1, 24.6, -5.25, 5.25), (29.6, 30.1, -5.25, 5.25), (24.6, 29.6, -5.25, -4.75), (24.6, 29.6, 4.75, 5.25)):  # Rahmen der Schlachtenreliefs
                    B.kasten(a, b, m + d0, m + d1, z0, z1, 0., .35, 'stein')
            if rel:
                rel.reihe(a, b, m - 4.5, m + 4.5, 24.8, 4.4, 14, .4, 1.3)
                rel.reihe(a, b, m - 4.4, m + 4.3, 25.5, 3.7, 9, .3, 1.3)
        n = (22, 10, 5)[st]
        for r0, r1, v in ((W, W + 1.5, .35), (W + 1.5, W + 2.0, .55)) if st == 0 else ((W, W + 1.8, .4),) if st == 1 else ():  # Bogenstirn
            for i in range(n):
                w0, w1 = math.pi * i / n, math.pi * (i + 1) / n
                q = lambda r, w, d: P(X - r * math.cos(w), 21.9 + r * math.sin(w), d)
                N.flaeche([q(r1, w1, v), q(r1, w0, v), q(r0, w0, v), q(r0, w1, v)], 'stein')
                N.flaeche([q(r1, w1, 0), q(r1, w0, 0), q(r1, w0, v), q(r1, w1, v)], 'stein')
                N.flaeche([q(r0, w0, 0), q(r0, w1, 0), q(r0, w1, v), q(r0, w0, v)], 'stein')
        if B.auf:
            B.kasten(a, b, X - .8, X + .8, 28.9, 31.5, 0., 1.0, 'stein')
            for s_ in (-1, 1):  # Pfeiler neben dem Bogen
                u = X + s_ * (W + .95)
                B.kasten(a, b, u - .95, u + .95, UNTEN, ZI - 1.7, 0., .4, 'stein', ohne='uo')
        if rel:
            for s_ in (-1, 1):
                rel.reihe(a, b, X + s_ * 7.6 - 1.4, X + s_ * 7.6 + 1.4, 26.6, 4.6, 1, .45, 1.8, 60.)
    for a, b, s in (((X, -Y), (X, Y), 1), ((-X, Y), (-X, -Y), -1)):  # Schmalseiten: kleiner Bogen, 18,7 m hoch
        N.wand(a, b, UNTEN, ZG, 'stein', [dict(u=Y, z=-1.4, b=8.4, h=14.5 + 1.4, bogen='rund', fuell=None, tief=X - W, fein=fein * 2 // 3)], tiefe=X - W, laibung='kassette', plan=M.plan((s, 0, 0)), fein=fein * 2 // 3)
        P = B.lage(a, b)
        B.kasten(a, b, 0, 2 * Y, ZI - 1.7, ZI - .4, 0., .22, 'stein')
        B.kasten(a, b, 0, 2 * Y, ZI - .4, ZI + .5, 0., .85, 'stein', fase=.12)
        for u0, u1 in ((0., Y - 4.2), (Y + 4.2, 2 * Y)):
            B.kasten(a, b, u0, u1, UNTEN, 1.9, 0., .55, 'stein', ohne='u', fase=.2)
            B.kasten(a, b, u0, u1, 5.7, 6.1, 0., .4, 'stein', fase=.1)
        if B.auf:
            for z0, z1, d0, d1 in ((24.1, 24.6, -7.4, 7.4), (29.6, 30.1, -7.4, 7.4), (24.6, 29.6, -7.4, -6.9), (24.6, 29.6, 6.9, 7.4)):
                B.kasten(a, b, Y + d0, Y + d1, z0, z1, 0., .35, 'stein')
        if rel:
            rel.reihe(a, b, Y - 6.8, Y + 6.8, 24.8, 4.4, 20, .4, 1.3)
    # innen: Wände der großen Durchfahrt mit den Öffnungen des Quergangs, darüber die Tonne mit Kassetten
    for a, b, s in (((-W, -Y), (-W, Y), 1), ((W, Y), (W, -Y), -1)):
        N.wand(a, b, UNTEN, 21.9, 'stein', [dict(u=Y, z=-1.4, b=8.4, h=14.5 + 1.4, bogen='rund', fuell=None, tief=.03, fein=fein * 2 // 3)], tiefe=.03, laibung='stein', plan=M.plan((s, 0, 0)), fein=fein * 2 // 3)
    for i in range(2 * fein):
        w0, w1 = math.pi * i / 2 / fein, math.pi * (i + 1) / 2 / fein
        k = lambda w, y: (W * math.cos(w), y, 21.9 + W * math.sin(w))
        N.flaeche([k(w0, -Y), k(w1, -Y), k(w1, Y), k(w0, Y)], 'kassette')
    if rel:  # nur im Urbild: Rippen zwischen den Kassetten, in jeder eine Rosette; Mäander am Kämpfer
        K = lambda w, y, d: ((W - d) * math.cos(w), y, 21.9 + (W - d) * math.sin(w))

        def platte(wa, wb, ya, yb, d):
            m = max(1, round((wb - wa) / .09))
            for i in range(m):
                p, q = wa + (wb - wa) * i / m, wa + (wb - wa) * (i + 1) / m
                N.flaeche([K(p, ya, d), K(q, ya, d), K(q, yb, d), K(p, yb, d)], 'kassette')
                N.flaeche([K(p, ya, 0), K(q, ya, 0), K(q, ya, d), K(p, ya, d)], 'kassette')
                N.flaeche([K(q, yb, 0), K(p, yb, 0), K(p, yb, d), K(q, yb, d)], 'kassette')
            for w, o in ((wa, 1), (wb, -1)):
                N.flaeche([K(w, ya, 0), K(w, ya, d), K(w, yb, d), K(w, yb, 0)][::o], 'kassette')
        nw, ny, w0, w1 = 11, 5, .10, math.pi - .10
        dw, dy = (w1 - w0) / nw, 2 * (Y - .4) / ny
        for i in range(nw + 1):
            platte(w0 + i * dw - .035, w0 + i * dw + .035, -Y + .1, Y - .1, .24)
        for j in range(ny + 1):
            y = -Y + .4 + j * dy
            platte(w0, w1, y - .28, y + .28, .24)
        for i in range(nw):
            for j in range(ny):
                w, y = w0 + (i + .5) * dw, -Y + .4 + (j + .5) * dy
                platte(w - .075, w + .075, y - 1.35, y + 1.35, .08)
                platte(w - .042, w + .042, y - .32, y + .32, .22)
        for a, b, l in (((-X, -Y), (X, -Y), ((0., X - W - 2.), (X + W + 2., 2 * X))), ((X, Y), (-X, Y), ((0., X - W - 2.), (X + W + 2., 2 * X))), ((X, -Y), (X, Y), ((0., 2 * Y),)), ((-X, Y), (-X, -Y), ((0., 2 * Y),))):
            for ua, ub in l:
                n_ = round((ub - ua) / 1.2)
                t = (ub - ua) / n_
                for i in range(n_):
                    u = ua + i * t
                    for d0, d1, z0, z1 in ((0., .10, .05, 1.05), (.0, .82, .95, 1.05), (.82, .92, .30, 1.05), (.32, .92, .30, .40), (.32, .42, .30, .75), (.0, 1., .05, .15)):
                        B.kasten(a, b, u + d0 * t, u + d1 * t, ZI - 1.7 + z0, ZI - 1.7 + z1, .2, .30, 'stein')
    if B.auf:
        for s in (-1, 1):
            a, b = ((-W, -Y), (-W, Y)) if s < 0 else ((W, Y), (W, -Y))
            for u0, u1 in ((0., Y - 4.2), (Y + 4.2, 2 * Y)):
                B.kasten(a, b, u0, u1, ZI - .4, ZI + .5, 0., .6, 'stein')
                B.kasten(a, b, u0, u1, UNTEN, 1.6, 0., .3, 'stein', ohne='u', fase=.15)
    r = rechteck(-X, -Y, X, Y)
    # Gebälk mit Figurenfries, Zahnschnitt und weit vorstehender Platte
    B.profil(r, [(0, 31.6), (.2, 31.62), (.2, 32.4), (.3, 32.45), (.3, 33.1), (.5, 33.3), (.5, 33.5), (.15, 33.55), (.15, 35.7), (.45, 35.85), (.45, 36.05), (1.0, 36.15), (1.0, 36.6), (2.0, 36.75), (2.0, 37.6), (2.35, 38.1), (2.35, 38.5), (0, 38.7)] if st == 0 else [(0, 31.6), (.3, 32.4), (.15, 33.5), (.15, 35.7), (2.0, 36.7), (2.35, 38.5), (0, 38.7)], 'stein')
    for a, b in zip(r, r[1:] + r[:1]):
        L = math.dist(a, b)
        if st == 0:
            k = int(L / 1.35)
            for i in range(k):
                u = (i + .5) * L / k
                B.kasten(a, b, u - .34, u + .34, 36.1, 36.72, .8, 1.85, 'stein', ohne='o')
        if rel:
            rel.reihe(a, b, .4, L - .4, 33.6, 2.05, int(L / .95), .3, 1.25)
        # Attika: Pfeiler und Schilde
        B.wand(a, b, ZO, 'stein', z0=38.5, ecke=0.)
        n = 11 if L > 30 else 5
        for i in range(n + 1) if B.auf else ():
            u = 1. + (L - 2.) * i / n
            B.kasten(a, b, u - 1., u + 1., ZA, ZO - 1.1, 0., .3, 'stein', ohne='uo')
            if st == 0:  # Schmuckfeld im Pfeiler
                B.kasten(a, b, u - .42, u + .42, ZA + .35, ZO - 1.45, .3, .38, 'stein')
            if i < n and st == 0:
                m = u + (L - 2.) / n / 2
                P = B.lage(a, b)
                k = [(math.cos(math.pi * j / 6), math.sin(math.pi * j / 6)) for j in range(12)]
                for j in range(12):
                    (ca, sa), (cb, sb) = k[j], k[(j + 1) % 12]
                    N.flaeche([P(m + .85 * ca, 42.6 + .85 * sa, 0.), P(m + .85 * cb, 42.6 + .85 * sb, 0.), P(m + .75 * cb, 42.6 + .75 * sb, .28), P(m + .75 * ca, 42.6 + .75 * sa, .28)], 'stein')
                    N.flaeche([P(m + .75 * ca, 42.6 + .75 * sa, .28), P(m + .75 * cb, 42.6 + .75 * sb, .28), P(m, 42.6, .36)], 'stein')
        if B.auf:
            B.kasten(a, b, 0, L, 38.5, 40.3, 0., .35, 'stein', fase=.1)
            B.kasten(a, b, 0, L, 40.3, ZA, 0., .5, 'stein', fase=.1)
    B.profil(r, [(0, ZO - 1.2), (.5, ZO - 1.0), (.5, ZO - .5), (1., ZO - .1), (1., ZO + .3), (0, ZO + .5)] if st < 2 else [(0, ZO - 1.), (1., ZO), (0, ZO + .5)], 'stein')
    deckel(N, r, ZO + .3, 'stein')
    for a, b in zip(r, r[1:] + r[:1]):  # Kranz aus Palmetten
        L = math.dist(a, b)
        if B.auf:
            k = int(L / 3.9)
            for i in range(k + 1):
                u = L * i / k
                B.kasten(a, b, u - .5, u + .5, ZO + .4, ZO + 1.85, -.5, .1, 'stein', ohne='u')
                if i < k and st == 0:
                    for j in range(1, 5):
                        v = u + L / k * j / 5
                        B.kasten(a, b, v - .26, v + .26, ZO + .4, ZO + 1.3, -.3, 0., 'stein', ohne='u')
        else:
            B.kasten(a, b, 0, L, ZO + .4, ZO + 1.1, -.4, 0., 'stein', ohne='u')
    return N


def gruppe(M, art):
    """Hochrelief am Pfeiler, zu einer Haut verschmolzen: unten Krieger und Frauen dicht gedrängt, darüber eine zweite Reihe, oben eine geflügelte Göttin. Blick nach -y, Wand bei y = 0, z ab 7,3"""
    import numpy as np
    from mark_figur import figur, netzhaut
    muse, mann = M.scan('kas252', 60000), M.scan('kas2100', 60000)
    s = -1 if art else 1  # die zweite Gruppe ist seitenverkehrt aufgestellt, nicht gespiegelt
    obs = []
    for q, x, v, z, h, dreh, neig in (('m', -.95, 1.35, 7.3, 5.3, 52, 4), ('m', 1.35, 1.55, 7.3, 5.0, -48, -5), ('f', -2.35, 1.2, 7.3, 4.8, 25, 3), ('f', .3, 1.75, 7.3, 4.6, -8, 0), ('f', 2.5, 1.0, 7.3, 4.9, -35, -4),
                                      ('m', -1.75, .85, 10.1, 5.0, 60, 6), ('f', 1.95, .8, 9.9, 5.0, -20, -6), ('f', -.1, 1.05, 10.4, 4.7, 12, 0), ('f', .1, 1.25, 12.7, 5.9, -14, 6)):
        ob = (mann if q == 'm' else muse).copy()
        ob.data = ob.data.copy()
        M.sc.collection.objects.link(ob)
        if q == 'f':
            M.schneide(ob, (0, 0, 10.5), (0, 0, 1))  # Platte des Scans weg
        mx, my, mz, hh = (62, 15, 0, 122) if q == 'm' else (32, 18, 10, 120)

        def f(co, _, x=x * s, v=v, z=z, k=h / hh, a=R(dreh * s), n=R(neig * s), q=q):
            p, r, u = (co[:, 0] - mx) * k, (co[:, 1] - my) * k, (co[:, 2] - mz) * k
            p, u = p * math.cos(n) + u * math.sin(n), u * math.cos(n) - p * math.sin(n)
            if q == 'm':  # Arme an den Leib holen
                p = np.sign(p) * np.where(np.abs(p) > .7, .7 + (np.abs(p) - .7) * .62, np.abs(p))
            return np.stack([p * math.cos(a) - r * math.sin(a) + x, np.minimum(p * math.sin(a) + r * math.cos(a) - v, .25), u + z], 1)
        obs.append(M.forme(ob, f))
    import bpy
    for o in (muse, mann):
        bpy.data.objects.remove(o)
    T = []
    for sx in (-1, 1):  # Schwingen: Federn fächern von oben außen nach unten außen
        wx, wz = sx * .3 + .1 * s, 16.6
        T += [.05, ('k', (wx, -.7, wz), (wx + sx * .9, -.65, wz + .75), .2, .16)]
        for i in range(10):
            g, l = R(30 + 9.5 * i), 2.75 - .11 * i
            x0, z0 = wx + sx * (.35 + .5 * (1 - i / 9)), wz + .25 + .45 * (1 - i / 9)
            T.append(('e', (x0 + sx * math.sin(g) * l / 2, -.62 - .03 * (i % 2), z0 + math.cos(g) * l / 2), (.23, .09, l / 2), ('y', sx * math.degrees(g))))
    grund = [.35, ('e', (0, .05, 9.6), (2.9, .85, 2.9)), ('e', (0, .0, 13.0), (2.5, .8, 3.0)), ('e', (-1.3 * s, -.5, 8.2), (1.2, .8, 1.2)), .12, ('e', (1.5 * s, -.35, 12.6), (.5, .4, 1.9), ('y', -14 * s)), ('e', (-1.4 * s, -.35, 13.2), (.45, .4, 1.8), ('y', 16 * s)),
             ('e', (.9 * s, -.7, 14.2), (.35, .3, 1.5), ('y', 24 * s)), .03, ('k', (.45 * s, -1.4, 16.8), (1.15 * s, -1.7, 17.7), .17, .13), ('k', (1.15 * s, -1.7, 17.7), (1.35 * s, -1.75, 18.8), .13, .08), ('k', (-.4 * s, -1.4, 16.7), (-1.5 * s, -1.7, 16.5), .16, .11), ('k', (-1.2 * s, -1.75, 16.3), (-2.4 * s, -1.9, 17.2), .06, .05)]
    obs += [figur(*netzhaut(grund, .07), name='grund'), figur(*netzhaut(T, .035), name='schwingen')]
    ob = M.verschmelze(obs, .05, 1)
    return M.material(ob, 'stein')


def triumphbogen(lib, aus):
    LAT, LON, NORD = 48.873777, 2.295037, 296.
    M = Mal('arc-de-triomphe', lib, aus, name='Triumphbogen', gross=2.8, atlas=(2048, 1024, 512))
    def alter(k, c):  # Pariser Kalkstein am Bogen: unten gereinigt und heller, nach oben grauer; dazu senkrechte Regenbahnen in Metergröße (gemessen an ref2/paris/arc.jpg und ref2/arc/b.jpg)
        c = k.mix(k.spanne(k.plus(k.y, k.mal(k.rauschen(.3, 3, versatz=5.3), 2.4)), 9.5, 4.5, 0, .30, weich=True), c, (.70, .655, .555))
        bahn = k.plus(k.mal(k.rauschen(.9, 3, sx=1, sy=.09, versatz=11.), .6), k.mal(k.rauschen(.2, 3, versatz=3.7), .4))
        return k.mix(k.mal(k.spanne(bahn, .50, .68, 0., 1., weich=True), k.spanne(k.y, 14., 44., .10, .42)), c, (.20, .18, .145))
    kalk = {**KALK, 'hell': ARC_HELL, 'farbe': ARC_FARBE, 'schmutz': .58, 'streifen': .62, 'patina': .12, 'dreck': (.105, .092, .072), 'mehr': alter}
    M.foto('stein', 'sandstone_blocks_05', 3.4, **kalk)
    M.foto('kassette', 'sandstone_blocks_05', 3.4, **{**kalk, 'hell': ARC_HELL - .08})
    M.winkel = 55.
    probe = getattr(M, 'probe', False)
    rel = Reliefs(M, tief=.30)
    fein = bogenform(M, 'fein', 0, rel)
    from os import environ
    gruppen = [] if probe and not environ.get('SCAN') else [gruppe(M, 0), gruppe(M, 1)]
    urbild = None if probe else [M.objekt(fein, 'fein')] + rel.aus
    alle = []
    for sy, sx, art in ((-1, -1, 0), (-1, 1, 1), (1, 1, 0), (1, -1, 1)) if gruppen else ():
        ob = gruppen[art].copy()
        ob.data = ob.data.copy()
        M.sc.collection.objects.link(ob)
        alle.append(M.forme(ob, lambda co, _, sx=sx, sy=sy: co * [[-sy, -sy, 1]] + [[sx * 15.3, sy * 11., 0]]))
    for st in (0, 1, 2):
        N = M.netz('gruppen%d' % st)
        for i, ob in enumerate(alle):
            N.aus(M.dezimiere(ob, (3000, 720, 170)[st], 'g%d_%d' % (st, i)), 'stein')
        N.eng = (.07, .15, .35)[st]
        M.stufe(st, [bogenform(M, 'bogen%d' % st, st), N], quelle=urbild and urbild + alle, kaefig=(.35, .5, 1.4)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, front=116., wikidata='Q64436', name_lokal='Arc de Triomphe de l’Étoile', deckt=['arc-de-triomphe'], sicht=4500, enge=[{'a': [0, -12], 'b': [0, 12], 'frei': 7., 'hoch': 28.}, {'a': [-23, 0], 'b': [23, 0], 'frei': 4., 'hoch': 18.}], grund=[w(*p) for p in rechteck(-26, -15, 26, 15)])


# ---------- Obelisk von Luxor auf der Place de la Concorde: 22,8 m rosa Granit mit Hieroglyphen, vergoldete Spitze, Sockel ----------
def inschrift(B, a, b, z0, z1, breite, neig, mat, saat):
    """Drei Schriftspalten mit Namensringen, oben der König vor dem Gott: nur fürs Urbild. breite(z): halbe Seitenlänge auf der Höhe z, neig: Neigung der Fläche nach innen"""
    from typ_aegypten import Relief
    P, L = B.lage(a, b), math.dist(a, b)
    w0 = breite(z0)
    Q = lambda u, z, d: P(L / 2 + u * breite(z) / w0, z, d - neig * (z - z0))
    H, s = z1 - z0, w0 * .50
    for k in (-1, 0, 1):
        r = Relief(B.N, Q, mat, saat * 7 + k + 1, .030 if k == 0 else .022)
        u, oben = k * w0 * .62, z1 - H * .085
        z = oben - s
        ringe = [z0 + H * .60, z0 + H * .27]
        r.zeichen(u, z - s * .25, s * 1.15)
        z -= s * 1.45
        while z > z0 + s * .2:
            if ringe and z - s * 1.2 < ringe[0] + (k % 2) * .12:
                r.ring(u, z - s * 1.05, s * .86, s * 1.95)
                ringe.pop(0)
                z -= s * 2.35
                continue
            r.zeichen(u, z, s * .94)
            z -= s * 1.04
    r = Relief(B.N, Q, mat, saat, .02)
    for u in (-.93, -.31, .31, .93):
        r.form([(u * w0 - .012, z0), (u * w0 + .012, z0), (u * w0 + .012, oben), (u * w0 - .012, oben)], .010)
    r.leiste(-w0 * .93, w0 * .93, oben, .05)
    h = H * .078
    r.figur(-w0 * .42, oben + .08, h, 1, 0)
    r.figur(w0 * .42, oben + .08, h, -1, 1)


def obeliskform(M, name, st, z0=8.9, h=23.9, u=1.22, o=.74, fein=False, mat='rosa', spitze='gold', sockel=True, kappe=1.9, frei=.4):
    B = Bau(M, name, st)
    N = B.N
    zs = z0 + h - kappe
    q0, q1 = rechteck(-u, -u, u, u), rechteck(-o, -o, o, o)
    for i in range(4):
        a, b, c, d = q0[i], q0[(i + 1) % 4], q1[(i + 1) % 4], q1[i]
        n = (4, 2, 1)[st]
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n
            m = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z0 + (zs - z0) * t)
            N.flaeche([m(a, d, t0), m(b, c, t0), m(b, c, t1), m(a, d, t1)], mat)
        N.flaeche([(d[0], d[1], zs), (c[0], c[1], zs), (0, 0, z0 + h)], spitze)
        if fein:
            neig = (u - o) / (zs - z0)
            inschrift(B, a, b, z0 + frei, zs - .15, lambda z: u - neig * (z - z0), neig, mat + 'zeichen', i + 3)
    return B


def goldtafel(B, a, b, z0, z1, art):
    """Vergoldete Tafeln am Sockel: art 0 die Inschrift, 1 die Zeichnung der Maschinen, mit denen der Obelisk aufgerichtet wurde. Nur fürs Urbild"""
    import random
    r, P, L = random.Random(5 + art), B.lage(a, b), math.dist(a, b)
    f = lambda pts: B.N.flaeche([P(L / 2 + x, z, .012) for x, z in pts], 'goldzeichen')
    h, w = z1 - z0, L * .40
    if art == 0:
        reihen = [(.95, .13, .62), (.875, .10, .40)] + [(.80 - .062 * i, .085, (.94, .80, .97, .66, .88, .97, .74, .90, .58, .84, .46)[i]) for i in range(11)]
        for t, hoch, breit in reihen:
            x, z = -w * breit, z0 + h * t
            while x < w * breit - .04:
                if r.random() < .17:
                    x += hoch * .55
                    continue
                q = hoch * r.choice((.22, .42, .55, .55, .62))
                m = r.randrange(3)
                f([(x, z), (x + hoch * .15, z), (x + hoch * .15, z + hoch), (x, z + hoch)])
                if m != 1 and q > hoch * .3:
                    f([(x, z + hoch * .84), (x + q, z + hoch * .84), (x + q, z + hoch), (x, z + hoch)])
                if m != 0 and q > hoch * .3:
                    f([(x + q - hoch * .15, z), (x + q, z), (x + q, z + hoch), (x + q - hoch * .15, z + hoch)])
                x += q + hoch * .24
        return

    def st(x0, y0, x1, y1, d=.022):
        (p, q), (u, v) = (X(x0), Z(y0)), (X(x1), Z(y1))
        l = max(1e-6, math.hypot(u - p, v - q))
        nx, ny = (v - q) / l * d / 2, (p - u) / l * d / 2
        f([(p - nx, q - ny), (p + nx, q + ny), (u + nx, v + ny), (u - nx, v - ny)])
    X, Z = lambda x: (x - .5) * 2 * w, lambda y: z0 + h * (.08 + .86 * y)
    k = lambda x0, y0, x1, y1: f([(X(x0), Z(y0)), (X(x1), Z(y0)), (X(x1), Z(y1)), (X(x0), Z(y1))])
    k(0., .66, 1., .68); k(0., .68, .24, .755); k(.25, .68, .33, .755); k(.34, .68, .52, .75)  # Aufriss: Rampe, Sockel, liegender und stehender Obelisk, Mast, Seile
    k(.06, .785, .45, .82); k(.46, .75, .51, .985)
    st(.11, .78, .14, .95, .03); st(.14, .95, .29, .77, .03)
    for i in range(4):
        st(.14, .95 - i * .006, .74 + i * .03, .70, .012)
    for x in (.70, .82, .90):
        k(x, .68, x + .05, .70)
    k(.72, .72, .81, .745); k(.88, .72, .97, .745); k(.82, .74, .87, .84)  # Stirnansicht des Bocks
    for i in range(5):
        st(.73 + i * .012, .745, .775 + i * .008, .97, .010); st(.96 - i * .012, .745, .915 - i * .008, .97, .010); st(.78 + i * .008, .965, .845, .85, .008); st(.91 - i * .008, .965, .845, .85, .008)
    k(0., .505, .14, .545); k(.14, .485, .16, .565); k(.17, .505, .50, .545); k(.68, .485, .72, .565); k(.79, .485, .82, .565); k(.24, .575, .32, .605); k(.24, .445, .32, .475)  # Grundriss
    for i in range(5):
        st(.15, .55 + i * .005, .80, .553 + i * .005, .010); st(.15, .50 - i * .005, .80, .497 - i * .005, .010)
    for i in range(9):
        t = math.radians(-78 + 19.5 * i)
        st(.80, .525 + .035 * math.sin(t), .84 + .13 * math.cos(t), .525 + .105 * math.sin(t), .012)
        x, y = .84 + .13 * math.cos(t), .525 + .105 * math.sin(t)
        k(x - .015, y - .007, x + .015, y + .007)
    st(.03, .25, .55, .335, .05); st(.36, .20, .52, .40, .09); st(.46, .24, .46, .43, .05); st(.27, .40, .48, .39, .012); st(.12, .345, .28, .355, .03); st(.12, .20, .28, .215, .03); st(.28, .21, .60, .225, .012)  # Lageplan mit Leiter und Winden
    st(.05, .42, .05, .34, .02); st(.95, .42, .95, .34, .02); st(.05, .34, 0., .30, .02); st(.95, .34, 1., .30, .02)
    x = .08
    while x < .86:  # Unterschrift
        k(x, .10, x + .012, .125); x += r.choice((.022, .03, .045))
    k(.40, .05, .56, .07)


def obelisk(lib, aus):
    """Sockel nach Foto: ausgestellter Fuß, schlanker Schaft (2,9 auf 2,6 m), kräftiges Deckgesims, flache Platte; Spitze seit 1998 vergoldet"""
    LAT, LON, NORD = 48.865476, 2.321131, 296.
    M = Mal('luxor-obelisk', lib, aus, name='Obelisk von Luxor', gross=1.25, atlas=(2048, 1024, 256))
    gr = dict(einfarbig=True, schmutz=.35, var=.10, streifen=.30, kante=.004, rau=.7)
    M.foto('rosa', 'Granite002B', 1.6, hell=.40, farbe=(1.20, 1., .82), **gr)
    M.foto('rosazeichen', 'Granite002B', 1.6, hell=.27, farbe=(1.24, 1., .78), **gr)
    M.foto('sockel', 'Granite002B', 1.6, hell=.42, farbe=(1.13, 1., .84), **gr)
    M.farbton('gold', (.82, .58, .16), rau=.28, glanz=1., schmutz=.1, kante=0)
    M.farbton('goldzeichen', (.55, .38, .12), rau=.4, glanz=.6, schmutz=.1, kante=0)
    M.foto('stufe', 'Rock019', 3., einfarbig=True, hell=.42, farbe=(1.08, 1., .86), schmutz=.4, var=.08, streifen=.1, kante=.01)
    M.foto('gitter', 'PaintedMetal012', 1., einfarbig=True, hell=.07, farbe=(1., 1., 1.), schmutz=0, kante=0, gitter=(3, .16, .035, .07))
    M.winkel = 40.

    def ganz(name, st, fein=False):
        from typ_aegypten import ringe
        B = obeliskform(M, name, st, z0=8.95, h=24.2, kappe=3., frei=1.0, fein=fein)
        N = B.N
        N.quader(-4.4, -4.4, UNTEN, 4.4, 4.4, .32, 'stufe', ohne='u')
        fuss = [(2.25, .32), (2.25, .95), (2.18, 1.05), (1.92, 1.25), (1.74, 1.55), (1.60, 1.95), (1.60, 2.15), (1.47, 2.2)] if st == 0 else [(2.25, .32), (2.25, .95), (1.85, 1.3), (1.60, 1.95), (1.47, 2.2)] if st == 1 else [(2.25, .32), (2.2, 1.), (1.47, 2.1)]
        kopf = [(1.32, 7.35), (1.42, 7.38), (1.42, 7.52), (1.50, 7.60), (1.62, 7.80), (1.80, 7.92), (1.80, 8.22), (1.74, 8.30), (1.32, 8.42), (1.32, 8.95)] if st == 0 else [(1.32, 7.35), (1.50, 7.6), (1.80, 7.92), (1.80, 8.25), (1.32, 8.42), (1.32, 8.95)] if st == 1 else [(1.32, 7.4), (1.8, 7.9), (1.8, 8.25), (1.3, 8.42), (1.3, 8.95)]
        ringe(N, [(r, r, z) for r, z in fuss + kopf], 'sockel')
        if fein:  # Tafeln liegen auf dem leicht geböschten Schaft
            for i, (a, b) in enumerate(zip(rechteck(-1.47, -1.47, 1.47, 1.47), (rechteck(-1.47, -1.47, 1.47, 1.47) * 2)[1:5])):
                m0 = N.marke()
                goldtafel(B, a, b, 2.5, 7.15, i % 2)
                nx, ny, g = (b[1] - a[1]) / 2.94, (a[0] - b[0]) / 2.94, .15 / 5.15
                for k in range(m0, len(N.v)):
                    x, y, z = N.v[k]
                    N.v[k] = (x - nx * g * (z - 2.2), y - ny * g * (z - 2.2), z)
        if st < 2:
            r = rechteck(-7., -7., 7., 7.)
            for i in range(4):  # Gitter mit vergoldeten Spitzen
                a, b = r[i], r[(i + 1) % 4]
                Q = B.lage(a, b)
                N.flaeche([Q(0, .0), Q(14, .0), Q(14, 1.35), Q(0, 1.35)], 'gitter', uv=[(0, 0), (14, 0), (14, 1), (0, 1)])
                for j in range(43 if st == 0 else 0):
                    x, y, _ = Q(j / 3, 0)
                    N.dreh([(.035, 1.33), (.045, 1.42), (0, 1.62)], 'gold', n=4, mitte=(x, y), zu=False)
                for j in range(4):
                    x, y, _ = Q(3.5 * j, 0)
                    N.quader(x - .07, y - .07, UNTEN, x + .07, y + .07, 1.45, 'gitterstab', ohne='u')
                    N.dreh([(.10, 1.45), (.11, 1.55), (.04, 1.62), (.07, 1.72), (0, 1.9)], 'gold', n=(8, 5)[st], mitte=(x, y), zu=False)
        return N
    M.farbton('gitterstab', (.03, .032, .035), rau=.5, schmutz=.2, var=.1, kante=0)
    probe = getattr(M, 'probe', False)
    urbild = None if probe else [M.objekt(ganz('fein', 0, True), 'fein')]
    for st in (0, 1, 2):
        M.stufe(st, ganz('obelisk%d' % st, st), quelle=urbild, kaefig=(.05, .12, .5)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q1503331', name_lokal='Obélisque de Louxor', deckt=['luxor-obelisk'], sicht=3000, grund=[w(*p) for p in rechteck(-8, -8, 8, 8)])


ALLE = {'pyramide': pyramide, 'carrousel': carrousel, 'triumphbogen': triumphbogen, 'obelisk': obelisk}

if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
