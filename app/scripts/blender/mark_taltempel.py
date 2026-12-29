# Wahrzeichen Gizeh: der Taltempel des Chephren. Grundriss, Räume und Pfeiler nach OpenStreetMap (Wege 1238523832 und 297157678), Aussehen nach Fotos (Wikimedia Commons,
# "Taltempel des Chephren 2019-11-07a/b/c", nur zum Vergleich). Der Kern aus Kalkstein ist verwittert und verschieden hoch, davor steht innen die Verkleidung aus rotem Granit
# mit Pfeilern und Balken. Die Strecke läuft mitten durch die Räume: ihr Weg bleibt frei, an zwei Stellen fehlt dafür ein Stück Mauer.
# Aufruf: blender -b --factory-startup -P mark_taltempel.py -- <Texturensammlung> <Ausgabeordner>
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_ruine as U  # noqa: E402

GANG = [[7.7,-19], [7.7,-13], [4.8,-5.2], [0,-0.8], [0,9.2], [-7.7,11.4], [-7.7,21.4], [-14.5,24.7], [-25.1,24.7], [-34.7,25.9]]  # so läuft der Weg durch die Räume (Karte, 3548 bis 3620 m)
LAT, LON, HOEHE = 29.974637, 31.138450, 20.6  # Ursprung des Modells; Höhe des Bodens am Osteingang
UMRISS = [(-37., -11.3), (5.8, -12.3), (6.9, 33.5), (-35.9, 34.6)]
RAEUME = [(-36.1, 26.9), (-36.1, 25.9), (-36.2, 24.2), (-13, 23.7), (-13.1, 16.4), (-29.9, 16.8), (-30.1, 5.6), (-12.7, 5.2), (-12.8, 2.8), (-14.2, 2.9), (-14.2, 3.9), (-30.5, 4.2), (-30.6, -.5),
          (-23, -.7), (-23.1, -5.4), (-14.5, -5.6), (-14.4, -1.6), (-6.7, -1.8), (-6.5, 8.1), (-1.9, 8), (-2.2, -2.7), (-2.3, -7.1), (5.9, -7.3), (6, -5.4), (6, -3.9), (1.5, -3.8), (1.5, -2.8),
          (2.2, 23.7), (6.7, 23.6), (6.7, 25.1), (6.8, 26.8), (-1.6, 27), (-2, 11.6), (-6.7, 11.7), (-6.4, 26.2)]
PFEILER = {'x1': [(-27.5, 8.1), (-24.3, 8.), (-21., 8.), (-18., 8.), (-14.6, 7.9)], 'x2': [(-27.3, 11.5), (-24.2, 11.5), (-21., 11.5), (-18., 11.4), (-14.6, 11.4)],
           'y': [(-10.3, 4.7), (-10.3, 7.4), (-10.3, 10.2), (-10.4, 13.7), (-10.5, 17.5), (-10.6, 21.4)]}
# Weg der Strecke in Metern um den Ursprung (S/mark/durch.ts) und die Breite, die er braucht: 2 m zu jeder Seite und etwas Luft
STRECKE = [(7.4, -21.5), (7.4, -17.5), (6.8, -13.6), (5.8, -9.9), (4.4, -6.4), (2.8, -2.9), (1.3, .5), (-.1, 3.7), (-1.6, 6.7), (-3.3, 9.5), (-5.1, 12.2), (-6.7, 14.9), (-8.4, 17.8), (-10.2, 20.5),
           (-12.8, 22.5), (-16., 23.8), (-19.7, 24.6), (-23.6, 25.), (-27.6, 25.4), (-31.5, 25.9), (-35.4, 26.7), (-39.3, 27.8), (-43.1, 28.9)]
TOENE = ('glattgranit', 'granitrosa', 'granitgrau')
FREI, DICK = 2.45, .85  # freie Breite je Seite, Dicke der Granitplatten
LAGEN = [-3., -1.4, .2, 1.95, 3.2, 5.0, 6.3, 7.9, 9.0, 10.6, 11.8, 13.]

# Boden liegt in den Räumen und dort, wo die Strecke durch eine Mauer bricht
bodenfeld = lambda X, Y: np.maximum(raeume(X, Y), np.minimum(FREI + .5 - weg(X, Y), U.abstand(X, Y, UMRISS)))
raeume = lambda X, Y: U.abstand(X, Y, RAEUME if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(RAEUME, RAEUME[1:] + RAEUME[:1])) > 0 else RAEUME[::-1])
weg = lambda X, Y: U.zugabstand(X, Y, STRECKE)


def kern_hoch(X, Y):
    """So hoch steht der Kalksteinkern noch: im Westen bis zu elf Meter, im Osten und am Weg der Strecke stark zerfallen"""
    west = np.clip((2. - X) / 40., 0, 1)
    h = 5.2 + 3.6 * west + 3.1 * U.rausch(X / 9.5, Y / 9.5, 1., 71) + 1.5 * U.rausch(X / 3.6, Y / 3.6, 2., 72)
    sued = np.clip((Y + 13.) / 6., 0, 1)
    h = h * (.62 + .38 * sued)
    ein = np.hypot(X - 5.5, Y + 9.5)  # am Eingang der Strecke ist die Ostecke eingestürzt
    h = np.minimum(h, 1.4 + np.maximum(0., ein - 3.) * .95)
    aus = np.hypot(X + 36.5, Y - 26.5)
    return np.maximum(1.3, np.minimum(h, 2.6 + np.maximum(0., aus - 2.8) * 1.3))


def kern(h):
    def fl(X, Y):
        return np.minimum(np.minimum(U.abstand(X, Y, UMRISS), -raeume(X, Y) - DICK + .12), weg(X, Y) - FREI)
    zerfall = lambda X, Y: np.clip(.3 + 1.1 * U.fbm(X / 7., Y / 7., 4., 81, 2) + .5 * np.clip(1. - U.abstand(X, Y, UMRISS) / 3., 0, 1), 0, 1)
    D, u = U.mauerwerk((-39.5, -14.8, -3., 9.4, 37., 13.2), h, fl, kern_hoch, LAGEN, (3.3, 2.7), 91, luecken=.12, tiefe=.42, fuge=.24, zahn=.52, rund=.55, boeschung=.03, verfall=zerfall)
    D = U.ohne_zinken(D, max(1, int(round(.45 / h))), hoch=1)
    # Schutt auf den Mauerkronen, in den Winkeln und als Kegel vor den Außenwänden, nie auf dem Weg
    def lose(X, Y):
        a, w = U.abstand(X, Y, UMRISS), weg(X, Y)
        z = 1.5 * np.clip(zerfall(X, Y) * 1.6 - .7, 0, 1) - np.clip(-a, 0, 9) * .55 + .3 * U.fbm(X / 1.1, Y / 1.1, 0., 95, 3)
        z = np.where((a < .3) & (a > -4.), z, -9.)
        return z - 3. * np.clip(1. - (w - FREI - .2) / 1.6, 0, 1)
    U.schutt(D, u, h, lose)
    return U.ohne_boden(*U.haut(D, u, h), -2.2)


def frei_innen(x, y):
    """Gehört dieser Wandpunkt zum Weg der Strecke? Dort steht keine Verkleidung"""
    return float(weg(np.array([x]), np.array([y]))[0]) < FREI - .05


def pfosten(N, mitte, laengs, a, b, z0, z1, mat, st, r, liegend=False, konisch=1.):
    """Balken oder Pfeiler aus einem Stück: Querschnitt 2a mal 2b, Kanten abgestoßen, mal mehr, mal weniger. laengs: Einheitsvektor im Grundriss; liegend: z0, z1 zählen dann entlang laengs"""
    (cx, cy), (tx, ty) = mitte, laengs
    n = (6 if not liegend else 4) if st == 0 else 1
    ringe = []
    for i in range(n + 1):
        t, s = z0 + (z1 - z0) * i / n, 1. + (konisch - 1.) * i / n
        ring = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = 0. if st else r.uniform(.03, .06) + (.05 * r.random() if r.random() < .3 else 0.)
            for dx, dy in ([(c, 0.), (0., c)] if sx * sy < 0 else [(0., c), (c, 0.)]) if st == 0 else [(0., 0.)]:
                ring.append((sx * (a * s - dx), sy * (b * s - dy)))
        ringe.append([(cx + tx * t - ty * p, cy + ty * t + tx * p, q) if liegend else (cx + tx * p - ty * q, cy + ty * p + tx * q, t) for p, q in ring])
    m = len(ringe[0])
    for u, o in zip(ringe, ringe[1:]):
        for j in range(m):
            q = (j + 1) % m
            N.flaeche([u[j], u[q], o[q], o[j]], mat, kantig=True)
    N.flaeche(ringe[-1], mat, kantig=True)
    if liegend:
        N.flaeche(ringe[0][::-1], mat, kantig=True)


def verkleidung(M, N, st, r):
    """Granitplatten vor dem Kern, je Wandstück unterschiedlich hoch erhalten. Jede Steinlage ist ein eigener Streifen, leicht vor- oder zurückgesetzt"""
    from mark_gizeh import blockbreite
    ring = RAEUME if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(RAEUME, RAEUME[1:] + RAEUME[:1])) > 0 else RAEUME[::-1]
    lh = 1.18  # Höhe einer Granitlage
    lage0 = 3
    for i in range(len(ring)):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % len(ring)]
        l = math.dist((ax, ay), (bx, by))
        if l < .6:
            continue
        tx, ty = (bx - ax) / l, (by - ay) / l
        nx, ny = ty, -tx  # nach außen aus dem Raum, also in die Mauer
        mx, my = (ax + bx) / 2 + nx * .5, (ay + by) / 2 + ny * .5
        if float(U.abstand(np.array([mx]), np.array([my]), UMRISS)[0]) < .3 or (l < 2.2 and abs(tx) < .3 and (mx > 5. or mx < -35.)):
            continue  # Türöffnung nach draußen
        n = max(1, int(round(l / (2.6 if st == 0 else 5.))))
        teile = [(l * j / n, l * (j + 1) / n) for j in range(n)]
        plan, oben, rueck = M.plan((-nx, -ny, .12)), M.plan((0, 0, 1.)), M.plan((nx, ny, .1))
        lage0 += 11
        hoch0 = 3.4 + .8 * r.random()
        weg_da = [any(frei_innen(ax + tx * u, ay + ty * u) for u in (u0, (u0 + u1) / 2, u1)) for u0, u1 in teile]
        lagen = [int(np.clip(round(hoch0 + r.normal(0, .55)), 2, 5)) for _ in teile]
        kopf = [r.uniform(.72, 1.05) for _ in teile]
        gipfel = [-9. if w else -1.3 + lh * (k + q) for k, q, w in zip(lagen, kopf, weg_da)]
        for nr, (u0, u1) in enumerate(teile):
            pa, pb = (ax + tx * u0, ay + ty * u0), (ax + tx * u1, ay + ty * u1)
            if weg_da[nr]:
                continue
            ende = (nr == 0 or weg_da[nr - 1], nr == n - 1 or weg_da[nr + 1])  # freies Ende: dort sieht man die Stirn der Platten, die Kante ist abgestoßen
            k, daneben = lagen[nr], (-9. if nr == 0 else gipfel[nr - 1], -9. if nr == n - 1 else gipfel[nr + 1])  # so hoch steht die Platte links und rechts davon
            z = -1.3
            for q in range(k + 1):  # die unterste Lage steckt im Boden
                z1 = z + lh * (1. if q < k else kopf[nr])
                v = r.uniform(-.03, .05) + (.0 if q < k else r.uniform(0., .10))
                e = [(pa[0] + nx * v, pa[1] + ny * v), (pb[0] + nx * v, pb[1] + ny * v)]
                c = [(r.uniform(.04, .10) if st == 0 and d else 0.) for d in ende]
                f = [(e[0][0] + tx * c[0], e[0][1] + ty * c[0]), (e[1][0] - tx * c[1], e[1][1] - ty * c[1])]
                N.flaeche([(*f[1], z), (*f[0], z), (*f[0], z1), (*f[1], z1)], 'granit', uv=[(-(u1 - c[1]) / lh, lage0 + q + .004), (-(u0 + c[0]) / lh, lage0 + q + .004), (-(u0 + c[0]) / lh, lage0 + q + .996), (-(u1 - c[1]) / lh, lage0 + q + .996)], plan=plan, kantig=True)
                if st < 2:
                    for d, s in ((0, 1.), (1, -1.)):  # Stirn: eigene Steine je Lage, dazwischen die Fase
                        zu = max(z, daneben[d])  # neben einer niedrigeren Platte schaut nur das obere Stück heraus
                        if zu > z1 - .02:
                            continue
                        g0, g1 = (e[d][0] + nx * c[d], e[d][1] + ny * c[d]), (e[d][0] + nx * (DICK - v), e[d][1] + ny * (DICK - v))
                        for (p0, p1), (w0, w1) in (((f[d], g0), (0., c[d] / lh)), ((g0, g1), (c[d] / lh, DICK / lh))):
                            if math.dist(p0, p1) < .01:
                                continue
                            l0 = lage0 + 40 + 9 * d + q
                            ecken, h0 = [(*p0, zu), (*p1, zu), (*p1, z1), (*p0, z1)], .004 + .992 * (zu - z) / (z1 - z)
                            tex = [(w0 + 3 * d, l0 + h0), (w1 + 3 * d, l0 + h0), (w1 + 3 * d, l0 + .996), (w0 + 3 * d, l0 + .996)]
                            N.flaeche(ecken if s > 0 else ecken[::-1], 'granit', uv=tex if s > 0 else tex[::-1], kantig=True)
                z = z1
            # Oberseite und die beiden Enden der Platten
            g = [(pa[0], pa[1]), (pb[0], pb[1]), (pb[0] + nx * DICK, pb[1] + ny * DICK), (pa[0] + nx * DICK, pa[1] + ny * DICK)]
            N.flaeche([(*g[1], z), (*g[0], z), (*g[3], z), (*g[2], z)], 'granit', uv=[(-u1 / lh, lage0 + 7.1), (-u0 / lh, lage0 + 7.1), (-u0 / lh, lage0 + 7.8), (-u1 / lh, lage0 + 7.8)], plan=oben, kantig=True)
            if st < 2:
                zr = -1.  # Rückseite in Lagen wie vorn: eine einzige Steinreihe über die ganze Höhe sah aus wie Rinde
                while z - zr > .02:
                    zo, q = min(z, zr + lh), lage0 + 60 + int(round((zr + 1.) / lh))
                    N.flaeche([(*g[3], zr), (*g[2], zr), (*g[2], zo), (*g[3], zo)], 'granit', uv=[(0., q + .004), ((u1 - u0) / lh, q + .004), ((u1 - u0) / lh, q + .004 + .992 * (zo - zr) / lh), (0., q + .004 + .992 * (zo - zr) / lh)], plan=rueck, kantig=True)
                    zr = zo


def saeulen(M, N, st, r):
    """Pfeiler aus einem Stück und die Balken darauf. Ein Pfeiler stünde mitten auf dem Weg der Strecke und fehlt, wer zu nah steht, rückt ein Stück ab"""
    oben, rest = 4.55, {}
    for reihe, orte in PFEILER.items():
        rest[reihe] = []
        for x, y in orte:
            w = float(weg(np.array([x]), np.array([y]))[0])
            if w < 1.6:
                continue
            while w < FREI + .62:
                e = .05
                gx = float(weg(np.array([x + e]), np.array([y]))[0]) - w
                gy = float(weg(np.array([x]), np.array([y + e]))[0]) - w
                l = math.hypot(gx, gy)
                x, y = x + gx / l * .06, y + gy / l * .06
                w = float(weg(np.array([x]), np.array([y]))[0])
            rest[reihe].append((x, y))
            a, b = (.66, .52) if reihe != 'y' else (.52, .66)
            pfosten(N, (x, y), (1., 0.), a, b, -1.2, oben, TOENE[int(r.integers(3))], st, r, konisch=.985)
    for reihe, orte in rest.items():
        for (x0, y0), (x1, y1) in zip(orte, orte[1:]):
            if math.dist((x0, y0), (x1, y1)) > 5.2:
                continue
            l = math.dist((x0, y0), (x1, y1))
            tx, ty = (x1 - x0) / l, (y1 - y0) / l
            h, b, v = 1.05 + r.uniform(-.06, .06), .56, r.uniform(-.03, .03)
            m = N.marke()
            pfosten(N, (x0 + ty * v, y0 - tx * v), (tx, ty), b, h / 2, .01, l - .01, TOENE[int(r.integers(3))], st, r, liegend=True)
            N.schiebe(0., 0., oben + h / 2, ab=m)
    return rest


def boden(M, N, st):
    """Heller Plattenboden der Räume, legt sich in der Welt auf das Gelände, 10 cm hoch: Das Streckenband liegt bei 6 cm. Unter den Granitplatten endet er"""
    fein = (1.6, 3.2, 9.)[st]
    hoch = lambda x, y: float(np.clip(.1 + bodenfeld(np.array([x]), np.array([y]))[0] * .25, -.2, .1))  # draußen taucht der Boden in den Sand
    xs, ys = np.arange(-37., 7.5 + fein, fein), np.arange(-8., 28. + fein, fein)
    p = M.plan((0, 0, 1.))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            X, Y = np.array([xs[i] + fein / 2]), np.array([ys[j] + fein / 2])
            if float(bodenfeld(X, Y)[0]) < -fein * .55:
                continue
            N.flaeche([(a, b, hoch(a, b)) for a, b in ((xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1]))], 'platten', plan=p)


def verwehung(M, N, st):
    """Sand in den Winkeln der Räume: an der Wand ein flacher Keil, zum Weg hin durchsichtig"""
    ring = RAEUME if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(RAEUME, RAEUME[1:] + RAEUME[:1])) < 0 else RAEUME[::-1]
    plan, zeilen = M.plan((0, 0, 1.)), []
    for x, y, nx, ny, lauf in U.spalten(ring, (1.1, 2.6)[st]):
        z = []
        breit = 1.5 + 1.3 * float(U.rausch(np.array([x / 3.1]), np.array([y / 3.1]), 2., 57)[0])
        for q in (1., .55, .2, -.12):
            px, py = x + nx * breit * q, y + ny * breit * q
            w = float(weg(np.array([px]), np.array([py]))[0])
            auf = float(np.clip((w - 1.5) / 1.6, 0, 1))
            z.append(((px, py, .112 + .24 * max(0., 1 - max(q, 0.)) ** 1.7 * auf * breit / 1.5), (lauf / U.KACHEL, breit * (1 - max(q, 0.)) * 1.25 * auf / U.KACHEL)))
        zeilen.append(z)
    for a, b in zip(zeilen, zeilen[1:] + zeilen[:1]):
        for i in range(3):
            e = [a[i], b[i], b[i + 1], a[i + 1]]
            if max(t[1] for _, t in e) > .05 and math.dist(a[i][0][:2], b[i][0][:2]) < 6.:
                N.flaeche([p for p, _ in e], 'sand', uv=[t for _, t in e], plan=plan)


def taltempel(lib, aus):
    from mark import Mal, zufall, R
    M = Mal('ancient-egyptian-valley-temple', lib, aus, name='Taltempel des Chephren', gross=3., ao_weite=2.5, glatt=36., atlas=(2048, 1024, 512))
    U.stoffe(M)
    dreck = (.13, .095, .065)

    def fuss(k, c):  # Aufsteigende Feuchte: unten bis Mannshöhe dunkler und röter, oben von der Sonne golden gebleicht; dazu weiche Felder in Rosa und Grau
        c = k.mix(k.mal(k.spanne(k.rauschen(.75, 3, versatz=2.3), .46, .66, 0, 1, weich=True), .42), c, (.42, .255, .185))
        c = k.mix(k.mal(k.spanne(k.rauschen(.55, 3, versatz=8.8), .52, .70, 0, 1, weich=True), .34), c, (.335, .30, .25))
        return k.mix(k.spanne(k.plus(k.y, k.mal(k.rauschen(.8, 4, versatz=6.1), 1.5)), 1.3, 2.7, .62, 0, weich=True), c, (.205, .125, .083))

    alt = dict(var=.16, schmutz=.34, dreck=dreck, streifen=.22, kante=.035, nk=.8, rau=1.1, mehr=fuss)
    M.foto('granit', 'assuan_granit', 1.6, steine=True, hell=.29, farbe=(1.5, 1., .52), patina=.08, dichte=1.1, **alt)
    M.foto('glattgranit', 'assuan_granit', 1.6, streu=True, hell=.29, farbe=(1.5, 1., .52), dichte=1.5, **alt)
    M.foto('granitrosa', 'assuan_granit', 1.6, streu=True, hell=.255, farbe=(1.56, 1., .60), dichte=1.5, **alt)
    M.foto('granitgrau', 'assuan_granit', 1.6, streu=True, hell=.285, farbe=(1.34, 1., .62), dichte=1.5, **alt)
    M.foto('platten', 'alabasterplatten', 5., rau=1.15, lose=2, nk=.9, kaefig=.006, hell=.53, farbe=(1.06, 1., .87), var=.07, schmutz=.2, dreck=(.38, .30, .20), streifen=0, kante=0, dichte=.6)
    M.winkel, M.rund = 70., 16  # 16 Blickrichtungen: das Felsfoto liegt auch auf schräg stehenden Kernmassen in wahrer Größe (vorher bis 2,4-fach gezogen)
    p, f = kern(.19)
    print('Kern: %d Vierecke, hoch %.1f' % (len(f), p[:, 2].max()))
    voll = M.material(U.objekt(p, f, 'kern'), lambda p, n: 'schutt' if n[2] > .72 else 'fels')
    stufen = {}
    for st, ziel in enumerate((17000, 3600, 460)):
        N, r = M.netz('tal%d' % st), zufall(5)
        N.aus(M.dezimiere(voll, ziel, 'k%d' % st), lambda p, n: 'schutt' if n[2] > .72 else 'fels')
        G = M.netz('granit%d' % st)
        verkleidung(M, G, st, r)
        saeulen(M, G, st, zufall(6))
        boden(M, G, st)
        if st < 2:
            verwehung(M, G, st)
        if st < 2:
            U.sandsaum(M, G, UMRISS, 4.2, .85, 14, fein=(1.6, 3.6)[st], reihen=(1., .72, .46, .24, .08) if st == 0 else (1., .5, .1), innen=.9,
                       frei=lambda x, y: float(np.clip((weg(np.array([x]), np.array([y]))[0] - 1.9) / 1.8, 0, 1)))
            q = zufall(8)
            for _ in range(46 if st == 0 else 16):  # verstürzte Blöcke, außen und in den Winkeln der Räume, nie auf dem Weg
                x, y = q.uniform(-41., 11.), q.uniform(-16.5, 38.5)
                a, i, w = (float(z[0]) for z in (U.abstand(np.array([x]), np.array([y]), UMRISS), raeume(np.array([x]), np.array([y])), weg(np.array([x]), np.array([y]))))
                g = float(np.clip(q.lognormal(-.3, .45), .35, 1.5))
                if w < 2.6 + g or not (-4. < a < -.5 or (i > .2 and i < 1.)):
                    continue
                hz = g * q.uniform(.55, .85)
                U.findling(G, q, x, y, -.3 * hz, g * q.uniform(1., 1.7), g * q.uniform(.8, 1.2), hz)
        stufen[st] = (N, G)
    urbild = [voll, M.objekt(stufen[0][1], 'granit')]
    for st in (0, 1, 2):
        M.stufe(st, list(stufen[st]), quelle=urbild, kaefig=(.2, .5, 1.4)[st])
    kx, ky = 1 / (111320 * math.cos(R(LAT))), 1 / 110950
    ort = lambda x, y: [round(LON + x * kx, 7), round(LAT + y * ky, 7)]
    M.fertig(LAT, LON, 0., hoehe=HOEHE, wikidata='Q2944397', name_lokal='معبد الوادي لخفرع', deckt=['ancient-egyptian-valley-temple'], sicht=2500, enge=[{'a': list(a), 'b': list(b), 'frei': 2.45} for a, b in zip(GANG, GANG[1:])],
             eben={'ring': [ort(-41, -16), ort(10, -16), ort(10, 32), ort(-41, 32)], 'hoehe': [21.4, 20.35, 20.6, 22.6], 'rand': 1.5, 'saum': 14},
             eigen=[[ort(x, y) for x, y in UMRISS]],
             grund=[ort(x, y) for x, y in ((-41., -15.5), (10., -16.5), (11., 37.), (-40., 38.))])


if __name__ == '__main__':
    from mark import argumente
    a = argumente()
    taltempel(a[0], a[1])
