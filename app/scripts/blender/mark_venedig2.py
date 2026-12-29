# Wahrzeichen Venedig, zweiter Teil: dogenpalast (mit Porta della Carta), seufzerbruecke. Markusdom und Campanile stehen in mark_venedig.py.
# Dogenpalast: Ursprung ist die Ecke zwischen Piazzetta und Ufer, +y das Ufer entlang nach Osten (Kompass 74), -x die Piazzetta entlang zur Basilika, z 0 = Pflaster. Meter.
# Alle Maße der Seeseite stammen aus einem entzerrten Foto (17 Bögen unten, 34 oben, 73,7 m lang, Mauerkrone 26,5 m); das Rautenmuster ve_raute rechnet S/mark/sued/blatt_doge.mjs.
# Aufruf: blender -b --factory-startup -P mark_venedig2.py -- <Texturensammlung> <Ausgabeordner> [dogenpalast ...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import UNTEN, MalS, Teile, feld, figur_scan, welt  # noqa: E402
from mark_venedig import BODEN, FLUEGEL, KAP, LAT, LON, NORD, figuren, loewe, stoffe_venedig  # noqa: E402

LW, LS, TIEF = 77.1, 73.7, 5.2  # Länge an der Piazzetta, am Ufer, Tiefe der Laubengänge
ZB, ZG, ZK, ZM, ZO = 3.3, 6.5, 10.15, 14.1, 26.5  # Kämpfer unten, Boden der Loggia, Kämpfer der Loggia, Fuß der Rautenwand, Mauerkrone
RAND = .5  # Achse der Ecksäulen hinter der Mauerflucht


def spitz(w, h, n):
    """Spitzbogen aus zwei Kreisbögen von (w, 0) über (0, h) nach (-w, 0)"""
    r = (w * w + h * h) / (2 * w)
    a = math.asin(min(1., h / r))
    k = [(w - r + r * math.cos(a * i / n), r * math.sin(a * i / n)) for i in range(n + 1)]
    return k + [(-x, y) for x, y in k[-2::-1]]


def band(B, P, c, z, innen, aussen, v0, v1, mat, kante=True):
    """Leiste zwischen zwei gleich langen Linienzügen (u, z), Stirn bei v1, außen bis v0 zurück"""
    for a, b, d, e in zip(innen, aussen, aussen[1:], innen[1:]):
        B.N.flaeche([P(c + a[0], z + a[1], v1), P(c + b[0], z + b[1], v1), P(c + d[0], z + d[1], v1), P(c + e[0], z + e[1], v1)], mat)
        if kante:
            B.N.flaeche([P(c + b[0], z + b[1], v1), P(c + b[0], z + b[1], v0), P(c + d[0], z + d[1], v0), P(c + d[0], z + d[1], v1)], mat)


# Halbes Joch der Loggia: links die Säulenachse, rechts die Mitte der Öffnung (Teilung 2,14 m). Dreipass mit Kielspitze, darüber halber Vierpass
DREIPASS = ((.32, 0), (.34, .24), (.45, .44), (.63, .47), (.63, .70), (.76, .92), (.95, 1.05), (1.07, 1.30))
VIERPASS = ((0, 2.95), (.20, 2.86), (.25, 2.66), (.16, 2.43), (.52, 2.51), (.70, 2.25), (.52, 1.99), (.16, 2.07), (.25, 1.84), (.20, 1.64), (0, 1.55))


def loggia(B, P, us, plan, hinten):
    """Durchbrochene Steinplatte über den Loggiasäulen (Achsen us): Dreipassbögen, Vierpässe mit Ring, Kielbogenleiste"""
    N, st = B.N, B.st
    p = us[1] - us[0]
    k, zo = p / 2.14, 13.62 - ZK
    drei = [(x * k, z) for x, z in (DREIPASS if st == 0 else (DREIPASS[0], DREIPASS[3], DREIPASS[5], DREIPASS[7]))]
    vier = VIERPASS if st == 0 else ((0, 2.94), (.47, 2.68), (.64, 2.25), (.47, 1.82), (0, 1.56))
    t = -.42 if st == 0 else -.03  # mittlere Stufe ohne Leibungen: Vorder- und Rückseite liegen fast aufeinander
    for i, u in enumerate(us):
        for s in (1, -1):
            if (i == 0 and s < 0) or (i == len(us) - 1 and s > 0):
                continue
            q = [P(u, ZK)] + [P(u + s * x, ZK + z) for x, z in drei] + [P(u + s * p / 2, ZK + zo), P(u, ZK + zo)] + [P(u + s * x, ZK + z) for x, z in vier]
            N.flaeche(q if s > 0 else q[::-1], 'stein', plan=plan)
            if st == 0:
                for a, b in list(zip(drei, drei[1:])) + list(zip(vier, vier[1:])):
                    r = [P(u + s * a[0], ZK + a[1]), P(u + s * a[0], ZK + a[1], t), P(u + s * b[0], ZK + b[1], t), P(u + s * b[0], ZK + b[1])]
                    N.flaeche(r if s > 0 else r[::-1], 'stein')
        if st == 0:
            voll = 0 < i < len(us) - 1
            B.bogenring(P, u, ZK + 2.25, .80, 1.0, 0, .05, 'zier2', n=8 if voll else 4, aussen=False, w0=0 if voll else -90 if i == 0 else 90, w1=360 if voll else 90 if i == 0 else 270, innen=False)
    if st == 0:  # Leiste, die den Kielbogen begleitet
        for a, b in zip(us, us[1:]):
            c = (a + b) / 2
            i = [(.98 * k, .10), (.93 * k, .55), (.62 * k, 1.05), (.20 * k, 1.42), (0, 1.95)]
            o = [(1.07 * k, .10), (1.05 * k, .60), (.70 * k, 1.16), (.27 * k, 1.52), (0, 2.12)]
            band(B, P, c, ZK, i + [(-x, y) for x, y in i[-2::-1]], o + [(-x, y) for x, y in o[-2::-1]], 0, .09, 'zier2', kante=False)
    for u0, u1 in ((us[0] - RAND, us[0]), (us[-1], us[-1] + RAND)):  # volle Ecke
        N.flaeche([P(u0, ZK), P(u1, ZK), P(u1, ZK + zo), P(u0, ZK + zo)], 'stein', plan=plan)
    if st < 2:  # Rückseite an der Ecke, wo man quer durch beide Gänge sieht
        for u in (us[:6] if us[0] < 1 and hinten < 0 else us[-6:]):
            for s in (1, -1):
                if us[0] <= u + s * p / 2 <= us[-1]:
                    q = [P(u, ZK, t)] + [P(u + s * x, ZK + z, t) for x, z in drei] + [P(u + s * p / 2, ZK + zo, t), P(u, ZK + zo, t)] + [P(u + s * x, ZK + z, t) for x, z in vier]
                    N.flaeche(q[::-1] if s > 0 else q, 'stein')


def zinnen(B, P, u0, u1, n, ends=True):
    """Durchbrochene Zinnen mit dünnen Nadeln dazwischen"""
    N, st = B.N, B.st
    p = (u1 - u0) / n
    halb = [(.30, 0), (.62, 0), (.64, .30), (.50, .46), (.50, .82), (.34, 1.02), (.30, 1.28), (.10, 1.58), (.13, 1.76), (0, 2.0), (0, .74), (.20, .58), (.30, .32)]
    for i in range(n):
        c = u0 + (i + .5) * p
        if st == 0:
            for s in (1, -1):
                q = [P(c + s * x, ZO + z, .02) for x, z in halb]
                N.flaeche(q if s > 0 else q[::-1], 'zier2')
                q = [P(c + s * x, ZO + z, -.12) for x, z in halb[1:10]]
                for a, b, d, e in zip([P(c + s * x, ZO + z, .02) for x, z in halb[1:10]], q, q[1:], [P(c + s * x, ZO + z, .02) for x, z in halb[2:10]]):
                    N.flaeche([a, b, d, e] if s > 0 else [e, d, b, a], 'zier2')
        else:
            N.flaeche([P(c + x, ZO + z, .02) for x, z in ((-.62, 0), (.62, 0), (.42, 1.0), (0, 2.0), (-.42, 1.0))], 'zier2')
        if i and st == 0:
            x, y, _ = P(u0 + i * p, 0, -.05)
            N.dreh([(.085, ZO), (.05, ZO + 1.2), (0, ZO + 1.95)], 'zier2', n=3, mitte=(x, y), zu=False)


def prunkfenster(B, P, c, fig, art):
    """Der große Balkon in der Mitte: Strebenpaare mit Fialen, Balkon, Bogen, Rundbild oder Löwe, Kanzel mit Giebeln, obenauf Justitia"""
    N, st = B.N, B.st
    a, b = P(c - 5, 0)[:2], P(c + 5, 0)[:2]
    K = lambda u0, u1, z0, z1, v0, v1, m='zier2', **k: B.kasten(a, b, u0 + 5, u1 + 5, z0, z1, v0, v1, m, **k)
    w = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for u in (-3.15, -2.45, 2.45, 3.15):
        K(u - .2, u + .2, ZM, 26.2, 0, .55, ohne='u')
        x, y, _ = P(c + u, 0, .3)
        N.dreh([(.26, 26.2), (.24, 27.2), (.13, 29.3), (.20, 29.5), (0, 29.95)], 'zier2', n=4, mitte=(x, y), zu=False)
        if st == 0:
            for z in (16.9, 19.2, 21.2, 23.0, 24.8):
                K(u - .28, u + .28, z, z + .16, 0, .63)
                N.flaeche([P(c + u - .1, z + .3, .56), P(c + u + .1, z + .3, .56), P(c + u + .1, z + 1.2, .56), P(c + u, z + 1.45, .56), P(c + u - .1, z + 1.2, .56)], 'schatten')
    if st < 2:
        for u in (-3.15, 3.15):  # Tugenden und Heilige an den Streben
            x, y, _ = P(c + u, 0, .75)
            for z, f in ((15.7, 'frau' if u < 0 else 'alter'), (19.4, 'dame' if u < 0 else 'prophet')) if st == 0 else ((15.7, 'frau'),):
                K(u - .25, u + .25, z - .25, z, .5, 1.0)
                B.standbild(fig(f, 0), x, y, z, 1.55, dreh=w)
    # Balkon
    K(-2.7, 2.7, 14.35, 14.62, 0, 1.1)
    K(-2.65, 2.65, 14.62, 15.72, .93, 1.05, ohne='u')
    for s in (-1, 1):
        K(s * 2.6 - .06, s * 2.6 + .06, 14.62, 15.72, 0, .95, ohne='u')
    K(-2.72, 2.72, 15.66, 15.80, .88, 1.12)
    if st == 0:
        for i in range(12):
            u = -2.42 + .44 * i
            for z in (14.72, 15.18):
                N.flaeche([P(c + u - .13, z + .19, 1.06), P(c + u, z + .06, 1.06), P(c + u + .13, z + .19, 1.06), P(c + u, z + .32, 1.06)], 'schatten')
        for u in (-2.2, -.75, .75, 2.2):
            K(u - .16, u + .16, 13.9, 14.35, 0, .7, ohne='o')
    # Bogen mit Säulchen
    zs = 17.6
    n = (6, 3, 2)[st]
    band(B, P, c, zs, spitz(1.72, 2.35, n), spitz(2.2, 2.85, n), 0, .22, 'zier2')
    for s in (-1, 1):
        K(s * 1.96 - .24, s * 1.96 + .24, 14.62, zs, 0, .2, ohne='u')
        if st == 0:
            for v, u in ((.32, 1.85), (.32, 2.1)):
                x, y, _ = P(c + s * u, 0, v)
                B.saeule(x, y, 14.62, zs, .085, 'stein', kap='stein', hk=.3, n=5, basis=False, platte=False)
    if art == 'rund':
        B.bogenring(P, c, 21.5, .78, 1.05, 0, .2, 'zier2', n=(14, 8, 6)[st], w0=0, w1=360)
        if st == 0:
            q = [(math.cos(math.pi * i / 6) * .8, math.sin(math.pi * i / 6) * .8) for i in range(12)]
            N.flaeche([P(c + x, 21.5 + z, .03) for x, z in q], 'figur')
            x, y, _ = P(c, 0, .06)
            B.standbild(fig('dame', 0), x, y, 20.85, 1.3, dreh=w)
    else:  # Piazzetta: Doge kniet vor dem Löwen
        K(-1.9, 1.9, 20.75, 22.45, 0, .12)
        if st < 2:  # Bild und Neigungen aus dem eigenen Reliefmodell (S/mark/sued/relief_doge.py)
            f = feld(0, 0, 1024, 458)
            N.flaeche([P(c + x, z, .135) for x, z in ((-1.9, 20.75), (1.9, 20.75), (1.9, 22.45), (-1.9, 22.45))], 'relief', uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)], plan=B.M.plan(tuple(p - q for p, q in zip(P(0, 0, 1), P(0, 0, 0)))))
    K(-1.95, 1.95, 22.62, 22.85, 0, .45, 'rosa')
    # Kanzel mit drei Giebeln, Sockel, Justitia
    q = [(-1.72, 0), (-.95, 1.0), (.95, 1.0), (1.72, 0)]
    for (u0, v0), (u1, v1) in zip(q, q[1:]):
        for z0, z1, d, m in ((25.1, 25.4, .14, 'zier2'), (25.4, 27.3, 0, 'marmor'), (27.3, 27.5, .1, 'zier2')):
            f = 1 + d
            N.flaeche([P(c + u0 * f, z0, v0 * f), P(c + u1 * f, z0, v1 * f), P(c + u1 * f, z1, v1 * f), P(c + u0 * f, z1, v0 * f)], m)
        if st < 2:
            mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
            g = lambda s, z: P(c + mu + (u1 - mu) * s, z, mv + (v1 - mv) * s + .05)
            N.flaeche([g(-.95, 27.3), g(.95, 27.3), g(.5, 27.95), g(.12, 28.3), g(0, 28.9), g(-.12, 28.3), g(-.5, 27.95)], 'zier2')
    N.flaeche([P(c + u * 1.14, 25.1, v * 1.14) for u, v in q[::-1]], 'zier2')
    x, y, _ = P(c, 0, -.15)
    N.dreh([(1.35, 27.4), (1.0, 28.8), (1.1, 29.2), (.62, 29.6), (.55, 30.3), (.7, 30.5)], 'zier2', n=8 if st == 0 else 5, mitte=(x, y))
    B.standbild(fig('dame', 1), x, y, 30.5, 3.2, dreh=w)
    if st == 0:
        X = B.lage((x, y), (x + b[0] - a[0], y + b[1] - a[1]))
        N.flaeche([X(-.46, 32.2, .25), X(-.40, 32.2, .25), X(-.42, 34.4, .25)], 'bronze')


def seite(B, a, b, n, mitte, fenster, runde, quadrate, fig, rot, art, erste):
    """Eine der beiden Schauseiten mit n Bögen. fenster: [(u, 'eisen' | 'mass')], runde: Mitten der Rundfenster, rot: Nummern der roten Loggiasäulen"""
    N, st, M = B.N, B.st, B.M
    P, L = B.lage(a, b), math.dist(a, b)
    pl = M.plan((b[1] - a[1], a[0] - b[0], 0))
    p, vorn_ecke = (L - 2 * RAND) / n, b == (0, LS)  # die offene Gebäudeecke liegt am Anfang oder am Ende der Seite
    us, ob = [RAND + p * i for i in range(n + 1)], [RAND + p / 2 * i for i in range(2 * n + 1)]
    dreh = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    # Erdgeschoss: stämmige Säulen ohne Fuß, Spitzbögen
    h = 2.0
    N.wand(a, b, ZB, 6.05, 'istria', [dict(u=u + p / 2, z=ZB, b=p - .82, h=.02, bogen='spitz', steil=h / (p - .82), fuell=None, tief=.85, fein=(5, 2, 2)[st]) for u in us[:-1]], plan=pl)
    for i, u in enumerate(us):
        if i < erste:
            continue
        ecke = i in (0, n)
        x, y, _ = P(u, 0, -RAND)
        B.saeule(x, y, UNTEN, ZB, .52 if ecke else .41, 'istria', dreh=dreh, hk=.78, basis=False, n=(10, 5, 4)[st], schaft=.96)
    if st < 2:
        k = (p - .82) / 2
        for u in us[:-1]:
            band(B, P, u + p / 2, ZB, spitz(k + .02, h + .02, 5 if st == 0 else 2), spitz(k + .30, h + .42, 5 if st == 0 else 2), 0, .10, 'stein', kante=st == 0)
        if st == 0:
            for u in us[1:-1]:  # Rosetten in den Zwickeln
                N.flaeche([P(u + .2 * math.cos(q * math.pi / 3), 5.35 + .2 * math.sin(q * math.pi / 3), .05) for q in range(6)], 'zier2')
    B.kasten(a, b, 0, L, 6.02, 6.32, 0, .16, 'stein')
    B.kasten(a, b, -.2, L + .2, 6.32, ZG, 0, .30, 'stein')
    # Loggia
    for i, u in enumerate(ob):
        if i < erste:
            continue
        ecke = i in (0, 2 * n)
        x, y, _ = P(u, 0, -.30 if not ecke else -RAND)
        m = 'rosa' if i in rot else 'istria'
        B.saeule(x, y, ZG, ZK, .40 if ecke else .27, m, dreh=dreh, hk=.70, kap='zier', fuss='rosa' if m == 'rosa' else 'stein', n=(7, 3 if (i < 5 if vorn_ecke else i > 2 * n - 5) else None, 3)[st], basis=st == 0)
    loggia(B, P, ob, pl, -1 if erste else 1)
    if st < 2:  # Querwand in beiden Gängen, wo die ausgearbeitete Rückseite an der Ecke endet
        for u, z0, z1, v in ((ob[5] + p / 4 if vorn_ecke else ob[-6] - p / 4, ZG, 13.65, -.42), (us[3] if vorn_ecke else us[-4], 0, 5.95, -.85)):
            q = [P(u, z0, v), P(u, z0, -TIEF), P(u, z1, -TIEF), P(u, z1, v)]
            N.flaeche(q, 'istria')
            N.flaeche(q[::-1], 'istria')
    if st < 2:  # Rückseite der unteren Bögen nahe der Ecke
        ks = range(3) if erste else range(n - 3, n)
        q = [P(us[k] + p / 2, 0, -.85)[:2] for k in ks]
        r, l = P(us[ks[-1] + 1], 0, -.85)[:2], P(us[ks[0]], 0, -.85)[:2]
        N.wand(r, l, ZB, 5.95, 'istria', [dict(u=p * (k + .5), z=ZB, b=p - .82, h=.02, bogen='spitz', steil=h / (p - .82), fuell=None, tief=.01, fein=(5, 3, 2)[st]) for k in range(3)])
    if st == 0:
        for u0, u1 in zip(ob, ob[1:]):
            c, l = (u0 + u1) / 2, p / 2 - .5
            K = lambda x0, x1, z0, z1, v0, v1, **k: B.kasten(a, b, c + x0, c + x1, z0, z1, v0, v1, 'stein', **k)
            K(-l / 2, l / 2, 7.62, 7.78, -.42, -.18, ohne='lr')
            K(-l / 2, l / 2, ZG, 6.64, -.42, -.18, ohne='lru')
            for z0, z1 in ((7.62, 7.78), (ZG, 6.64)) if min(u0, L - u1) < 14 else ():
                N.flaeche([P(c + l / 2, z0, -.42), P(c - l / 2, z0, -.42), P(c - l / 2, z1, -.42), P(c + l / 2, z1, -.42)], 'stein')
            for j in range(4):
                x, y, _ = P(c + l * ((j + .5) / 4 - .5), 0, -.30)
                N.dreh([(.075, 6.64), (.06, 7.62)], 'stein', n=3, mitte=(x, y), zu=False)
    elif st == 1:
        N.flaeche([P(0, ZG, -.3), P(L, ZG, -.3), P(L, 7.78, -.3), P(0, 7.78, -.3)], 'gelaender', uv=[(0, 0), (L / 1.28, 0), (L / 1.28, 1), (0, 1)])
    # Gesims mit Blattfries unter der Rautenwand
    B.kasten(a, b, 0, L, 13.60, ZM - .16, 0, .10, 'zier2')
    B.kasten(a, b, -.15, L + .15, ZM - .16, ZM, 0, .26, 'stein')
    # Rautenwand
    ls = []
    for u, f in fenster:
        if f == 'mass':
            ls.append(dict(u=u, z=15.75, b=3.5, h=2.5, bogen='spitz', steil=.68, fuell='glas', tief=.6, gewaende='stein', rahmen=.42, fein=(6, 3, 2)[st]))
        else:
            ls.append(dict(u=u, z=16.65, b=3.4, h=2.35, bogen='spitz', steil=.72, fuell='glas', tief=.7, gewaende='stein', rahmen=.45, fein=(6, 3, 2)[st]))
    ls.append(dict(u=mitte, z=14.62, b=3.44, h=2.98, bogen='spitz', steil=.68, fuell='glas', tief=.7, fein=(6, 3, 2)[st]))
    ls += [dict(u=u, z=23.15, b=1.24, h=0, bogen='kreis', fuell='glas', tief=.3, fein=(3, 2, 1)[st]) for u in runde]
    if st:
        ls = [{k: v for k, v in l.items() if k != 'gewaende'} for l in ls]
    N.wand(a, b, ZM, ZO, 'raute', ls, laibung='stein', plan=pl)
    for u, f in fenster + [(mitte, 'eisen')]:
        z, hz, w = (15.75, 5.0, 3.5) if f == 'mass' else (14.62, 5.3, 3.4) if u == mitte else (16.65, 4.8, 3.4)
        if st == 1:
            continue
        if u != mitte and st == 0:
            B.kasten(a, b, u - 2.3, u + 2.3, z - .22, z, 0, .22, 'stein')
        r = lambda x, zs, wi, h: zs + h * math.sqrt(max(0., 1 - (abs(x) / wi) ** 1.7))
        if f == 'eisen' and st == 0:
            for k in range(1, 5):
                x = -1.7 + 3.4 * k / 5
                B.kasten(a, b, u + x - .035, u + x + .035, z, r(x, z + hz - 2.45, 1.7, 2.4), -.68, -.60, 'rost', ohne='uo')
            for zz in (z + 1.05, z + 2.1, z + 3.2, z + 4.0):
                w2 = 1.7 if zz < z + hz - 2.4 else 1.7 * (1 - ((zz - (z + hz - 2.45)) / 2.45) ** 2) ** .62
                B.kasten(a, b, u - w2, u + w2, zz - .05, zz + .05, -.66, -.59, 'rost', ohne='lr')
        elif st == 0:  # Maßwerk: drei Lanzetten, darüber Pässe
            for x in (-1.17, 0, 1.17):
                k = spitz(.46, .85, 4)
                band(B, P, u + x, 18.25, k, spitz(.60, 1.12, 4), -.5, -.32, 'stein', kante=False)
                band(B, P, u + x, 18.25, spitz(.60, 1.12, 4), [(.585, 1.0 + .5 * j / 4) if 0 < j < 4 else (.585, 0) if j == 0 else (0, 1.5) for j in range(5)] + [(-.585, 1.0 + .5 * (4 - j) / 4) if j < 4 else (-.585, 0) for j in range(1, 5)], -.5, -.34, 'stein', kante=False)
            for x in (-1.74, -.585, .585, 1.74):
                q = P(u + x, 0, -.4)
                B.saeule(q[0], q[1], 15.75, 18.3, .10, 'stein', kap='stein', hk=.3, n=5, basis=False, platte=False)
            for x, zz, ra in ((-.6, 19.75, .30), (.6, 19.75, .30), (0, 20.32, .22)):
                B.bogenring(P, u + x, zz, ra, ra + .17, -.5, -.33, 'stein', n=8, w0=0, w1=360)
    if st < 2:
        for u in runde:
            B.bogenring(P, u, 23.77, .62, .88, 0, .10, 'stein', n=12 if st == 0 else 6, w0=0, w1=360, aussen=st == 0)
            if st == 0:
                for w in (45, 135, 225, 315):  # Nasen des Vierpasses
                    c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
                    N.flaeche([P(u + c * .20, 23.77 + s * .20, -.1), P(u + c * .66 + s * .30, 23.77 + s * .66 - c * .30, -.1), P(u + c * .66 - s * .30, 23.77 + s * .66 + c * .30, -.1)], 'stein')
        for u in quadrate:
            N.flaeche([P(u - .5, 22.95, .03), P(u + .5, 22.95, .03), P(u + .5, 24.0, .03), P(u - .5, 24.0, .03)], 'schatten')
    B.kasten(a, b, -.12, L + .12, ZO - .28, ZO + .02, 0, .14, 'stein')
    m = round((mitte - 4.4) / 1.96)
    zinnen(B, P, .5, mitte - 3.5, m)
    zinnen(B, P, mitte + 3.5, L - .5, round((L - mitte - 4.) / 1.96))
    prunkfenster(B, P, mitte, fig, art)


def ecke(B, x, y, dreh, fig, unten=()):
    """Gebäudekante: gedrehtes Säulchen neben der Rautenwand, Erzengel vor der Loggia, Türmchen auf der Mauerkrone"""
    N, st = B.N, B.st
    if st == 2:
        return
    m, n = (18, 6) if st == 0 else (1, 4)
    ringe = [[N.punkt((x + math.cos(2 * math.pi * (i / n) + j * .55) * (.27 if i % 2 else .17), y + math.sin(2 * math.pi * (i / n) + j * .55) * (.27 if i % 2 else .17), ZM + (25.0 - ZM) * j / m)) for i in range(n)] for j in range(m + 1)]
    for p, q in zip(ringe, ringe[1:]):
        for i in range(n):
            N.flaeche([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]], 'zier2')
    N.quader(x - .42, y - .42, 25.0, x + .42, y + .42, ZO + .02, 'zier2')
    B.tuermchen(x, y, ZO + .2, .95, 1.55, 1.35, mat='zier2', dach='zier2', fahne=None, saeulen='stein', figur=None if st else (lambda a, b, c: B.standbild(fig('frau', 0), a, b, c, 1.4, dreh=dreh)))
    c, s = math.cos(math.radians(dreh - 90)), math.sin(math.radians(dreh - 90))  # dreh 0 blickt nach -y
    N.dreh([(.12, ZK - .1), (.38, ZK + .25), (.38, ZK + .4)], 'zier2', n=6 if st == 0 else 4, mitte=(x + c * .42, y + s * .42))
    B.standbild(fig('engel', 1), x + c * .42, y + s * .42, ZK + .4, 2.3, dreh=dreh)
    for q, f in unten if st == 0 else ():  # Adam und Eva, Noah, Salomo über dem Kapitell der Ecksäule
        k, l = math.cos(math.radians(q - 90)), math.sin(math.radians(q - 90))
        B.standbild(fig(f), x + k * .55, y + l * .55, ZB + .02, 2.05, dreh=q)


def portacarta(B, fig):
    """Porta della Carta zwischen Palast und Schatzkammer der Basilika: Tür, Doge vor dem Löwen, Maßwerkfenster, Kielgiebel, Justitia"""
    N, st = B.N, B.st
    a, b = (-84.2, 6.0), (-LW, 6.0)
    P, L = B.lage(a, b), 7.1
    pl = B.M.plan((0, -1, 0))
    c = L / 2
    N.wand(a, b, UNTEN, 14.6, 'marmor', [dict(u=c, z=0, b=2.7, h=5.2, bogen='recht', fuell='schatten', tief=1.2), dict(u=c, z=8.7, b=2.9, h=2.4, bogen='spitz', steil=.75, fuell='glas', tief=.4, fein=(5, 3, 2)[st])], laibung='stein', plan=pl)
    if st == 2:
        return
    for u in (.75, L - .75):
        B.kasten(a, b, u - .55, u + .55, UNTEN, 15.2, 0, .8, 'zier2', ohne='u')
        x, y, _ = P(u, 0, .4)
        N.dreh([(.55, 15.2), (.45, 16.6), (.12, 19.2), (0, 19.6)], 'zier2', n=4, mitte=(x, y), zu=False)
        for z, f in ((2.6, 'frau'), (6.6, 'dame'), (10.4, 'frau')) if st == 0 else ():
            q = P(u, 0, .95)
            N.flaeche([P(u - .35, z, .81), P(u + .35, z, .81), P(u + .35, z + 2., .81), P(u, z + 2.7, .81), P(u - .35, z + 2., .81)], 'schatten')
            B.kasten(a, b, u - .4, u + .4, z - .25, z, .8, 1.25, 'zier2')
            B.standbild(fig(f), q[0], q[1], z, 1.75)
    B.kasten(a, b, c - 2.2, c + 2.2, 5.2, 5.75, 0, .35, 'zier2')
    if st == 0:
        ob = loewe(B.M, 240)
        if ob:
            m = N.marke()
            N.aus(ob, 'figur')
            N.strecke(.85, .8, .85, ab=m)
            x, y, _ = P(c + .45, 0, .25)
            N.schiebe(x, y, 5.75, ab=m)
        x, y, _ = P(c - 1.5, 0, .3)
        B.standbild(fig('alter'), x, y, 5.75, 1.6, dreh=50)
        for x in (-.55, .55):
            B.kasten(a, b, c + x - .06, c + x + .06, 8.7, 11.6, -.38, -.25, 'stein', ohne='uo')
        B.bogenring(P, c, 12.0, .35, .5, -.38, -.22, 'stein', n=8, w0=0, w1=360)
        band(B, P, c, 11.1, spitz(1.45, 2.2, 5), spitz(1.8, 2.7, 5), 0, .18, 'zier2')
    um = [(c + x, 14.6 + z) for x, z in ((-2.3, 0), (2.3, 0), (2.0, 1.2), (1.1, 2.4), (.35, 3.2), (.15, 4.3), (-.15, 4.3), (-.35, 3.2), (-1.1, 2.4), (-2.0, 1.2))]
    N.flaeche([P(u, z, .1) for u, z in um], 'zier2')
    N.flaeche([P(u, z, -.4) for u, z in um[::-1]], 'zier2')
    for (u0, z0), (u1, z1) in zip(um[1:], um[2:] + um[:1]):
        N.flaeche([P(u0, z0, .1), P(u0, z0, -.4), P(u1, z1, -.4), P(u1, z1, .1)], 'zier2')
    if st == 0:
        for (u0, z0), (u1, z1) in list(zip(um[1:], um[2:5])) + list(zip(um[6:], um[7:])):
            d = math.dist((u0, z0), (u1, z1))
            B.krabbe(P, (u0 + u1) / 2, (z0 + z1) / 2, (z1 - z0) / d, (u0 - u1) / d, .7, -.15)
    x, y, _ = P(c, 0, -.15)
    N.dreh([(.35, 18.8), (.5, 19.1), (.4, 19.3)], 'zier2', n=6, mitte=(x, y))
    B.standbild(fig('dame'), x, y, 19.3, 1.9)


RIO = feld(0, 0, 412, 818), feld(416, 0, 412, 780), feld(836, 236, 187, 331)  # Felder im Blatt ve_rio, 124,8 Punkte je Meter


def rioseite(B, ring):
    """Renaissancefront am Rio di Palazzo: weiße Steinwand mit vier Reihen Fenster"""
    N, st, M = B.N, B.st, B.M
    for a, b in zip(ring, ring[1:]):
        L, P = math.dist(a, b), B.lage(a, b)
        N.wand(a, b, UNTEN - 1, 28.5, 'istriario', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
        if L < 5 or st == 2:
            continue
        # Joche aus dem Blatt ve_rio: unten Diamantquader, Felder und Gitterfenster, darüber dreimal Bogenfenster mit Halbsäulen und Rundscheiben
        u0 = 9.2 if a == ring[0] else 0.  # Eckbau aus Ziegeln am Ponte della Paglia
        n = round((L - u0) / 3.3)
        t = (L - u0) / n
        tafel = lambda u, z, w, h, f, v=.03, mat='rio': N.flaeche([P(u, z, v), P(u + w, z, v), P(u + w, z + h, v), P(u, z + h, v)], mat, uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)], plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
        for z, h, v in ((5.62, .55, .16), (6.17, .83, .38), (13.22, .55, .20), (13.77, .47, .50), (20.42, .8, .45), (27.4, .45, .30), (27.85, .65, .8)):
            B.kasten(a, b, u0, L, z, z + h, 0, v, 'steinrio', ohne='lr')
        for i in range(n):
            tafel(u0 + i * t, -.9, t, 6.55, RIO[0])
            for z in (7., 14.2, 21.2):
                tafel(u0 + i * t, z, t, 6.25, RIO[1])
        if u0:
            N.flaeche([P(0, 6.6, .02), P(u0, 6.6, .02), P(u0, 27.9, .02), P(0, 27.9, .02)], 'ziegel', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
            for z, h, v in ((6.2, .5, .25), (13.4, .55, .22), (20.5, .5, .2), (27.85, .65, .6)):
                B.kasten(a, b, 0, u0, z, z + h, 0, v, 'steinrio', ohne='l')
            for u in (1.4, 4.1, 6.8):
                for z in (3.0, 7.6, 14.8, 21.8):
                    tafel(u - .75, z, 1.5, 2.65, RIO[2], .06)


def innen(B):
    """Laubengänge, Dächer, Hof"""
    N, st, M = B.N, B.st, B.M
    T = TIEF
    L = [(-LW, 0), (0, 0), (0, LS), (-T, LS), (-T, T), (-LW, T)]
    N.flaeche([(x, y, .03) for x, y in L], 'istria')
    wand = ((-LW, T), (-T, T), (-T, LS))
    for a, b in zip(wand, wand[1:]):
        l, P = math.dist(a, b), B.lage(a, b)
        for z0, z1 in ((UNTEN, 5.9), (ZG, 13.7)):
            N.wand(a, b, z0, z1, 'istria', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
        if st < 2:
            n = round(l / 8.5)
            for i in range(n):
                u = l * (i + .5) / n
                for z, w, h, s in ((.03, 1.1, 2.7, 1.4), (ZG + .03, .85, 2.9, 1.2), (ZG + 1.1, .6, 1.9, .9))[:3 - st]:
                    x = u + (3.6 if s == .9 else 0)
                    if x + w < l:
                        N.flaeche([P(x + q, z + r, .03) for q, r in ((-w, 0), (w, 0), (w, h), (0, h + s), (-w, h))], 'schatten')
                        if st == 0:
                            band(B, P, x, z + h, [(w, -h), *spitz(w, s, 3), (-w, -h)], [(w + .22, -h), *spitz(w + .22, s + .3, 3), (-w - .22, -h)], 0, .10, 'stein', kante=False)
    e = .86
    I = [(-LW, e), (-e, e), (-e, LS), (-T, LS), (-T, T), (-LW, T)]
    for z, m, unten in ((5.92, 'holz', 1), (ZG, 'istria', 0), (13.66, 'holz', 1)):
        q = [(x, y, z) for x, y in (I if unten else L)]
        N.flaeche(q[::-1] if unten else q, m)
    for z0, z1 in ((UNTEN, 5.95), (ZG, 13.7)):  # Stirnwände der beiden Gänge, von innen
        N.wand((-T, LS - .02), (0, LS - .02), z0, z1, 'istria')
        N.wand((-LW + .02, 0), (-LW + .02, T), z0, z1, 'istria')
    # Stirnen der Laubengänge zur Basilika und zum Kanal
    for a, b in (((-LW, 17.8), (-LW, 0)), ((0, LS), (-20.3, LS))):
        N.wand(a, b, UNTEN - 1, ZO, 'ziegel' if a[0] == 0 else 'raute', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
        P, l = B.lage(a, b), math.dist(a, b)
        B.kasten(a, b, 0, l, ZO - .3, ZO + .02, 0, .16, 'stein')
        if a[0] == 0 and st < 2:
            for u in (5., 10., 15.):
                for z, h in ((3., 2.), (8.5, 2.4), (17., 3.), (22.5, 1.4)):
                    N.flaeche([P(u + q, z + r, .02) for q, r in ((-.6, 0), (.6, 0), (.6, h), (0, h + .7), (-.6, h))], 'schatten')
    rioseite(B, [(-20.3, LS), (-20.3, 75.4), (-43.6, 75.8), (-101.4, 78.5)])
    # Hof und Dächer
    hof = [(-26.4, 17.8), (-76.0, 18.4), (-63.9, 53.4), (-26.2, 52.8)]
    for a, b in zip(hof, hof[1:] + hof[:1]):
        N.wand(a, b, 0, 25.5, 'ziegel')
    N.wand((-63.9, 53.4), (-76., 18.4), UNTEN, 25.5, 'ziegel')  # Hofmauer von der Basilika her
    d = 1.0
    ro = ZO + .1
    F = lambda *q: N.schraeg(list(q), 'blech')
    g = 9.0  # First
    A, C, D = (-d, d), (-d, LS - d), (-26.4 + d, LS - d)
    F((-LW + d, d, ro), (*A, ro), (-g - 4, 13., ro + 4.6), (-LW + 5, 9., ro + 3.6))
    F((*A, ro), (*C, ro), (-13., LS - 12, ro + 4.6), (-g - 4, 13., ro + 4.6))
    F((*C, ro), (-20.3, LS - d, ro), (-26.4, LS - d, ro), (-13., LS - 12, ro + 4.6))
    F((-26.4, LS - d, ro), (-26.4, 17.8, ro), (-g - 4, 13., ro + 4.6), (-13., LS - 12, ro + 4.6))
    F((-26.4, 17.8, ro), (-LW + d, 17.8, ro), (-LW + 5, 9., ro + 3.6), (-g - 4, 13., ro + 4.6))
    F((-LW + d, 17.8, ro), (-LW + d, d, ro), (-LW + 5, 9., ro + 3.6))
    N.flaeche([(-LW, 0, ZO), (0, 0, ZO), (0, LS, ZO), (-26.4, LS, ZO), (-26.4, 17.8, ZO), (-LW, 17.8, ZO)], 'istria')
    q = [(-26.3, 53., 27.5), (-26.3, 75.3, 28.5), (-101.4, 78.5, 28.5), (-101.4, 54., 27.5)]
    m0, m1 = (-30., 64.5, 32.), (-98., 66.5, 32.)
    F(q[0], q[1], m0)
    F(q[1], q[2], m1, m0)
    F(q[2], q[3], m1)
    F(q[3], q[0], m0, m1)
    N.wand((-101.4, 78.5), (-101.4, 54.), UNTEN, 28., 'istria')
    N.wand((-101.4, 54.), (-63.9, 53.4), UNTEN, 28., 'ziegel')
    N.wand((-20.3, 57.), (-20.3, LS), ZO, 28.5, 'ziegel')
    N.wand((-26.3, 53.), (-20.3, 57.), ZO, 28.5, 'ziegel')


def palast_fern(B):
    """Ferne Stufe: glatte Wände mit dem gebackenen Bild, dunkle Laubengänge, Zinnenreihe als gezackte Fläche"""
    N, M = B.N, B.M
    for a, b, n in (((-LW, 0), (0, 0), 18), ((0, 0), (0, LS), 17)):
        P, L, pl = B.lage(a, b), math.dist(a, b), M.plan((b[1] - a[1], a[0] - b[0], 0))
        N.flaeche([P(0, UNTEN), P(L, UNTEN), P(L, ZM), P(0, ZM)], 'stein', plan=pl)
        N.flaeche([P(0, ZM), P(L, ZM), P(L, ZO), P(0, ZO)], 'raute', plan=pl)
        for i in range(n):
            u = RAND + (L - 1) * (i + .5) / n
            N.flaeche([P(u + x, z, .05) for x, z in ((-1.6, 0), (1.6, 0), (1.6, 3.6), (0, 5.3), (-1.6, 3.6))], 'schatten')
            for s in (-1, 1):
                N.flaeche([P(u + s * L / n / 4 + x, z, .05) for x, z in ((-.75, 7.7), (.75, 7.7), (.75, 10.3), (0, 11.4), (-.75, 10.3))], 'schatten')
        for i in range(17):
            u = L * (2 * i + 1) / 34
            for s in (-1, 1):
                c = u + s * L / 68
                N.flaeche([P(c - .75, ZO), P(c + .75, ZO), P(c, ZO + 2.)], 'zier2')
        for u in (7.9, 18.4, 29.3, 46.8, 57.3, 68.4):
            u = u * L / LS
            N.flaeche([P(u + x, z, .05) for x, z in ((-1.7, 16.5), (1.7, 16.5), (1.7, 19.), (0, 21.4), (-1.7, 19.))], 'glas')
        c = L / 2
        N.flaeche([P(c + x, z, .5) for x, z in ((-3.3, ZM), (3.3, ZM), (3.3, 29.), (1.6, 27.), (.4, 30.), (.3, 33.6), (-.3, 33.6), (-.4, 30.), (-1.6, 27.), (-3.3, 29.))], 'zier2', plan=pl)
    ring = [(0, LS), (-20.3, LS), (-20.3, 75.4), (-101.4, 78.5), (-101.4, 54.), (-63.9, 53.4), (-LW, 17.8), (-LW, 0)]
    for a, b in zip(ring, ring[1:]):
        N.flaeche([(*a, UNTEN), (*b, UNTEN), (*b, ZO), (*a, ZO)], 'stein', plan=M.plan((b[1] - a[1], a[0] - b[0], 0)))
    ro = ZO + .02
    F = lambda *q: N.schraeg(list(q), 'blech')
    A, B1, C1, D1, E1, G1 = (-LW, 0, ro), (0, 0, ro), (0, LS, ro), (-26.4, LS, ro), (-26.4, 17.8, ro), (-LW, 17.8, ro)
    I, J, K = (-13., 13., 31.1), (-13., LS - 12, 31.1), (-LW + 5, 9., 30.1)
    for q in ((A, B1, I, K), (B1, C1, J, I), (C1, D1, J), (D1, E1, I, J), (E1, G1, K, I), (G1, A, K)):
        F(*q)
    q = [(-26.3, 53., ro), (-26.3, 75.3, ro), (-101.4, 78.5, ro), (-101.4, 54., ro)]
    m0, m1 = (-30., 64.5, 32.), (-98., 66.5, 32.)
    F(q[0], q[1], m0)
    F(q[1], q[2], m1, m0)
    F(q[2], q[3], m1)
    F(q[3], q[0], m0, m1)


def stoffe_palast(M, weiss=False, rio=None):
    """weiss: heller, wenig verschmutzter Istrischer Stein der Brücken (Seufzerbrücke; 2 = Rialto: noch heller und glatt behauen, Streifen nur unter den Gesimsen)"""
    ri = weiss == 2
    stoffe_venedig(M, ('zier', 'rost') + (('stein', 'zier2') if weiss else ()))
    if weiss:
        for n, f in (('stein', (.72, .695, .63) if ri else (.62, .595, .54)), ('zier2', (.74, .715, .65) if ri else (.66, .635, .58))):
            M.farbton(n, f, rau=.8, schmutz=.60, var=.12, streifen=.55, kante=.012, dichte=.75, dreck=(.085, .082, .075))
    M.foto('raute', 've_raute', 5.48, schmutz=.35, var=.10, streifen=.30, kante=0, dreck=(.16, .13, .11))
    M.foto('istria', 'white_stucco_02', 2.6, einfarbig=True, nk=.3 if ri else 1., hell=.70 if ri else .58 if weiss else .55, farbe=(1.03, 1., .92) if weiss else (1.06, 1., .88), schmutz=.42 if ri else .55, var=.09 if ri else .12, streifen=.75 if weiss else .45, patina=.10 if weiss else .15, kante=0, dreck=(.085, .082, .075) if weiss else (.13, .12, .10))
    M.foto('blech', 've_bleibahn' if weiss else 've_blei', 4.28 if weiss else 4., einfarbig=True, hell=.27 if weiss else .40, farbe=(1., 1., .98), schmutz=.3, var=.1, streifen=.3, kante=0)
    M.foto('zier', 've_zier', 3., einfarbig=True, hell=.40, farbe=(1.04, 1., .90), schmutz=.4, var=.08, streifen=.2, kante=0)
    M.foto('rio', 've_rio', 1024 / 124.8, farbe=rio, schmutz=.2, var=.08, streifen=.2, kante=0, bild=True)
    M.farbton('rost', (.045, .032, .026), rau=.7, schmutz=.3, var=.1, streifen=.1, kante=0)
    M.farbton('holz', (.075, .048, .03), rau=.8, schmutz=.4, var=.2, streifen=.1, kante=0)


def dogenpalast(lib, aus):
    M = MalS('doge-s-palace', lib, aus, name="Doge's Palace", atlas=(2048, 1024, 1024), gross=3., orm=True)
    stoffe_palast(M, rio=(1.62, 1.56, 1.45))  # Kanalseite: heller Istrischer Stein, gemessen am Foto (dort 158, vorher hier 78)
    M.farbton('steinrio', (.70, .665, .59), rau=.8, schmutz=.55, var=.12, streifen=.5, kante=.01, dichte=.7, dreck=(.13, .12, .10))
    M.foto('istriario', 'white_stucco_02', 2.6, einfarbig=True, nk=.5, hell=.62, farbe=(1.05, 1., .90), schmutz=.45, var=.1, streifen=.4, kante=0, dreck=(.13, .12, .10))
    M.foto('relief', 've_doge', 3.8, schmutz=.15, var=.05, streifen=.1, kante=0, bild=True)
    for st in (0, 1, 2):
        B = Teile(M, 'doge%d' % st, st, kap=KAP, saat=5)
        B.deckel = True
        if st == 2:
            palast_fern(B)
        else:
            fig = figuren(M, st)
            f = LW / LS
            seite(B, (-LW, 0), (0, 0), 18, LW / 2, [(u * f, 'eisen') for u in (7.9, 18.0, 28.0, 46.6, 57., 67.4)], [u * f for u in (3.6, 12.9, 23.2, 32.2, 42.3, 51.8, 62.2, 71.2)], [], fig, (8, 9), 'loewe', 0)
            seite(B, (0, 0), (0, LS), 17, 37.6, [(7.87, 'eisen'), (18.4, 'eisen'), (29.3, 'eisen'), (46.75, 'eisen'), (57.3, 'mass'), (68.4, 'mass')], (4.4, 14.3, 24.8, 32.3, 42.15, 50.4, 62.3, 71.3), (59.9, 65.4), fig, (), 'rund', 1)
            innen(B)
            ecke(B, -.12, .12, 45, fig, ((0, 'alter'), (90, 'frau')))
            ecke(B, -.12, LS - .12, 135, fig, ((90, 'alter'), (180, 'prophet')))
            ecke(B, -LW + .12, .12, -45, fig, ((0, 'dame'),))
            portacarta(B, fig)
        M.stufe(st, B.N, kaefig=(.4, .5, 1.3)[st])
    lon, lat = welt(LAT, LON, NORD)(116.25, -17.3)
    W = welt(lat, lon, NORD)
    M.fertig(lat, lon, NORD, wikidata='Q189883', name_lokal='Palazzo Ducale', sicht=1400., hoehe=BODEN, grund=[W(*p) for p in ((-84.6, 4.5), (-LW - .6, -.6), (.6, -.6), (.6, LS + .4), (-20., 76.), (-43.6, 76.2), (-101.6, 78.9), (-101.6, 53.6), (-77.4, 53.), (-77.4, 18.), (-84.6, 12.))])


# ---------- Seufzerbrücke ----------
# Felder im Blatt ve_gitter
GIT = {'fenster': feld(0, 0, 512, 512), 'schild': feld(520, 8, 496, 752), 'klein': feld(640, 772, 256, 248)}


def bildfeld(N, P, u, z, b, h, v, f, mat='gitter'):
    """Gezeichnetes Feld, Mitte (u, z), b breit und h hoch, v vor der Wand"""
    N.flaeche([P(u - b / 2, z - h / 2, v), P(u + b / 2, z - h / 2, v), P(u + b / 2, z + h / 2, v), P(u - b / 2, z + h / 2, v)], mat, uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)])


def loewenmaske():
    """Löwenkopf für Schlusssteine, 1 hoch, Blick nach -y, Rückseite bei y = 0: Mähne aus langen Locken, Brauen, Augen, breite Schnauze, offenes Maul. Liefert Punkte und Vierecke"""
    from mark_figur import netzhaut
    T = [.05, ('e', (0, -.04, .56), (.25, .22, .30)), ('e', (0, -.22, .44), (.15, .15, .12)), ('e', (0, -.19, .25), (.115, .12, .06)), .02, ('k', (0, -.24, .70), (0, -.39, .535), .05, .062), ('e', (0, -.41, .505), (.085, .035, .038))]
    for s in (-1, 1):
        T += [.025, ('k', (s * .055, -.275, .69), (s * .20, -.20, .755), .048, .036), ('k', (s * .20, -.20, .755), (s * .245, -.13, .69), .036, .03), ('e', (s * .175, -.13, .47), (.085, .09, .115)),
              ('e', (s * .085, -.355, .405), (.092, .075, .062)), .008, ('e', (s * .125, -.225, .635), (.045, .045, .034)), .02, ('k', (s * .075, -.25, .588), (s * .185, -.19, .60), .016, .014), .03, ('e', (s * .285, -.05, .87), (.075, .05, .085))]
    T += [.05, ('e', (0, .02, .53), (.38, .10, .44)), .012]  # Mähne: flacher Grund, darauf zwei Kränze geschwungener Locken, links und rechts gleich
    for n, r0, r1, y in ((6, .24, .37, -.12), (7, .32, .49, -.05)):
        for s in (-1, 1):
            for i in range(n):
                w = math.radians(80 - 164 * i / (n - 1) + (7 if n == 6 else 0))
                p = [(s * r * .90 * math.cos(w - d), y + e, .53 + r * 1.04 * math.sin(w - d)) for r, d, e in ((r0, 0, 0), ((2 * r0 + r1) / 3, .10, -.035), ((r0 + 2 * r1) / 3, .16, -.01), (r1, .04, .03))]
                T += [('k', p[0], p[1], .045, .062), ('k', p[1], p[2], .062, .05), ('k', p[2], p[3], .05, .018)]
    return netzhaut(T, .02)


def masken(M, st, fein=None):
    """Gesichter für Bogensteine: maske('loewe' | 'alt' | 'jung') -> Objekt 1 hoch, Blick nach -y. Köpfe aus freien Scans (Zeus vom Artemision, Kastor und Pollux), der Löwe ist geformt. fein: Dreiecke für (Löwe, Kopf), sonst nach der Stufe"""
    lager = {}

    def maske(name):
        if getattr(M, 'probe', False) or st == 2:
            return None
        if name not in lager:
            n = (fein or ((620, 330), (70, 46))[st])[name != 'loewe']
            if name == 'loewe':
                from mark_figur import figur
                loewe = M.verschmelze([figur(*loewenmaske(), name='loewenmaske%d' % st)], .018 if n > 200 else .03, 0)  # erst zu einer geschlossenen Haut, sonst zerreißt das Vereinfachen die Locken
                lager[name] = M.dezimiere(loewe, n, 'loewenmaske_%d' % n)
            else:
                lager[name] = figur_scan(M, {'alt': 'kopf_zeus', 'jung': 'kopf_pollux'}[name], n)
        return lager[name]
    return maske


def spirale(B, P, u, z, r, seite, v0, v1, mat='zier2', dick=.24, turns=1.8, w0=90.):
    """Schnecke einer Volute als erhabenes Band: Mitte (u, z), Halbmesser r, dreht von oben zur Seite (1 rechts, -1 links) einwärts; v0 Grund, v1 Vorderkante"""
    N, n = B.N, round(turns * (13, 7)[min(B.st, 1)])
    k = []
    for i in range(n + 1):
        w, q = math.radians(w0 - seite * 360 * turns * i / n), r * (1 - .86 * i / n)
        b = r * dick * (1 - .55 * i / n)
        k.append(((u + q * math.cos(w), z + q * math.sin(w)), (u + (q - b) * math.cos(w), z + (q - b) * math.sin(w))))
    for (a, b), (c, d) in zip(k, k[1:]):
        f = [P(*a, v1), P(*b, v1), P(*d, v1), P(*c, v1)]
        N.flaeche(f if seite > 0 else f[::-1], mat)
        f = [P(*b, v0), P(*d, v0), P(*d, v1), P(*b, v1)]
        N.flaeche(f if seite > 0 else f[::-1], 'dreck')
    N.flaeche([P(u + .17 * r * math.cos(math.radians(60 * i)), z + .17 * r * math.sin(math.radians(60 * i)), v1 + .015) for i in range(6)], mat)


def platte(N, P, um, v0, v1, mat):
    """Ausgesägte Steinplatte: Umriss um (u, z) gegen den Uhrzeigersinn, Rückseite v0, Vorderseite v1"""
    N.flaeche([P(u, z, v1) for u, z in um], mat)
    N.flaeche([P(u, z, v0) for u, z in um[::-1]], mat)
    for (a, b), (c, d) in zip(um, um[1:] + um[:1]):
        N.flaeche([P(a, b, v1), P(a, b, v0), P(c, d, v0), P(c, d, v1)], mat)


def bekroenung(B, a, b, H):
    """Voluten und Sockel auf dem Bogen der Seufzerbrücke"""
    N, P, st = B.N, B.lage(a, b), B.st
    def sockel(u, z0, z1, w):
        B.kasten(a, b, u - w, u + w, z0, z1, -.32, .10, 'zier2', ohne='u')
        B.kasten(a, b, u - w - .05, u + w + .05, z1, z1 + .07, -.36, .15, 'zier2')
        B.kasten(a, b, u - w - .10, u + w + .10, z1 + .07, z1 + .17, -.40, .20, 'zier2')
        N.flaeche([P(u + w, z0, -.32), P(u - w, z0, -.32), P(u - w, z1, -.32), P(u + w, z1, -.32)], 'zier2')
        for q, v in ((.05, -.36), (.10, -.40)):
            z = z1 if q < .1 else z1 + .07
            N.flaeche([P(u + w + q, z, v), P(u - w - q, z, v), P(u - w - q, z + .1, v), P(u + w + q, z + .1, v)], 'zier2')
    sockel(H, 13.9, 15.22, .25)
    for d in (-1, 1):
        sockel(H + d * 2.9, 13.3, 14.68, .22)
        for um, sp in (([(.25, 13.9), (.25, 15.08), (.42, 15.24), (.70, 15.32), (.96, 15.24), (1.16, 15.05), (1.30, 14.78), (1.42, 14.48), (1.62, 14.24), (1.92, 14.10), (2.05, 13.98), (1.9, 13.7)], (.72, 14.84, .47, -1)),
                       ([(2.68, 13.6), (1.98, 13.8), (2.10, 14.02), (2.24, 14.12), (2.21, 14.32), (2.28, 14.50), (2.44, 14.60), (2.60, 14.56), (2.68, 14.44)], (2.45, 14.33, .24, 1)),
                       ([(3.12, 13.5), (3.12, 14.44), (3.22, 14.56), (3.40, 14.60), (3.56, 14.50), (3.63, 14.32), (3.58, 14.12), (3.64, 13.98), (3.90, 13.94), (4.20, 13.84), (4.45, 13.64), (4.56, 13.36), (4.50, 13.1), (4.3, 13.0)], (3.38, 14.33, .24, -1))):
            q = [(H + d * u, z) for u, z in um]
            platte(N, P, q if d < 0 else q[::-1], -.26, .04, 'zier2')
            u, z, r, s = sp
            spirale(B, P, H + d * u, z, r, d * s, .04, .12)
        spirale(B, P, H + d * 4.27, 13.38, .26, d, .04, .12)


def seufzer(B, fig, maske):
    """Geschlossene Brücke aus weißem Stein, +x blickt zum Ponte della Paglia, y quer über den Kanal; z 0 = Pflaster (Wasser etwa bei -1)"""
    N, st, M = B.N, B.st, B.M
    H, T = 4.85, 2.05
    n = (14, 8, 8)[st]
    r = lambda w: (7.25 + 1.75 * math.sin(math.acos(max(-1., min(1., w / 4.62)))))
    for s in (1, -1):
        a, b = ((T, -H), (T, H)) if s > 0 else ((-T, H), (-T, -H))
        P, pl = B.lage(a, b), M.plan((s, 0, 0))
        k = [(H - 4.62 * math.cos(math.pi * i / n), r(4.62 * math.cos(math.pi * i / n))) for i in range(n + 1)]
        N.flaeche([P(0, 6.4)] + [P(k[0][0], 6.4)] + [P(u, z) for u, z in k[:n // 2 + 1]] + [P(H, 9.65), P(0, 9.65)], 'istria', plan=pl)
        N.flaeche([P(u, z) for u, z in k[n // 2:]] + [P(k[-1][0], 6.4), P(2 * H, 6.4), P(2 * H, 9.65), P(H, 9.65)], 'istria', plan=pl)
        N.flaeche([P(0, 9.65), P(2 * H, 9.65), P(2 * H, 12.1), P(0, 12.1)], 'istria', plan=pl)
        o = lambda u: 12.2 + 1.95 * math.sqrt(max(0., 1 - ((u - H) / 5.0) ** 2) ** 1.0) if abs(u - H) < 5 else 12.2
        m = (14, 8, 8)[st]
        N.flaeche([P(0, 12.1), P(2 * H, 12.1)] + [P(2 * H * (1 - i / m), o(2 * H * (1 - i / m))) for i in range(m + 1)], 'istria', plan=pl)
        if st == 2:
            for u in (3.05, 6.65):
                bildfeld(N, P, u, 11.25, 1.12, 1.12, .04, GIT['fenster'])
            for z0, z1, v in ((9.62, 9.92, .20), (12.02, 12.3, .30)):
                B.kasten(a, b, 0, 2 * H, z0, z1, 0, v, 'stein', ohne='lr')
            k = [(-3.7, 12.9), (3.7, 12.9), (3.1, 14.2), (2.4, 14.6), (1.9, 14.2), (1.5, 15.2), (.45, 15.35), (.4, 15.5), (-.4, 15.5), (-.45, 15.35), (-1.5, 15.2), (-1.9, 14.2), (-2.4, 14.6), (-3.1, 14.2)]
            N.flaeche([P(H + x, z, -.02) for x, z in k], 'zier2')
            continue
        # Archivolte mit Köpfen
        w = [(-(4.62 + d) * math.cos(math.pi * i / n), 7.25 + (1.75 + d) * math.sin(math.pi * i / n)) for d in (0, .42) for i in range(n + 1)]
        i0, i1 = w[:n + 1], w[n + 1:]
        band(B, P, H, 0, [(x, z) for x, z in i0][::-1], [(max(-H, min(H, x)), z) for x, z in i1][::-1], 0, .10, 'stein', kante=st == 0)
        B.kasten(a, b, 0, 2 * H, 9.62, 9.92, 0, .22, 'stein', ohne='lr')
        B.kasten(a, b, 0, 2 * H, 12.02, 12.3, 0, .34, 'stein', ohne='lr')
        # Giebelbogen
        q = [(2 * H * i / m, o(2 * H * i / m)) for i in range(m + 1)]
        for (u0, z0), (u1, z1) in zip(q, q[1:]):
            N.flaeche([P(u0, z0 - .22, .2), P(u1, z1 - .22, .2), P(u1, z1 + .1, .28), P(u0, z0 + .1, .28)], 'stein')
            N.flaeche([P(u0, z0 + .1, .28), P(u1, z1 + .1, .28), P(u1, z1 + .1, -.2), P(u0, z0 + .1, -.2)], 'stein')
            N.flaeche([P(u0, z0 - .22, 0), P(u1, z1 - .22, 0), P(u1, z1 - .22, .2), P(u0, z0 - .22, .2)], 'stein')
        for u in (.35, 2.02, 2.32, 3.75, 4.0, 5.7, 5.95, 7.4, 7.7, 9.35) if st == 0 else (.35, 2.17, 3.87, 5.83, 7.55, 9.35):  # Pilaster in Quadern
            if st == 0:
                for j in range(5):
                    B.kasten(a, b, u - .13, u + .13, 9.95 + .40 * j, 10.29 + .40 * j, 0, .12, 'stein', ohne='u')
            else:
                B.kasten(a, b, u - .2, u + .2, 9.92, 12.02, 0, .12, 'stein', ohne='uo')
        rahmen = lambda u0, u1, z0, z1, w, v: [B.kasten(a, b, *q, 0, v, 'stein') for q in ((u0, u1, z0, z0 + w), (u0, u1, z1 - w, z1), (u0, u0 + w, z0 + w, z1 - w), (u1 - w, u1, z0 + w, z1 - w))]
        for u in (3.05, 6.65):  # Fenster mit Steingitter, darunter Feld mit Scheibe
            bildfeld(N, P, u, 11.25, 1.0, 1.0, .015, GIT['fenster'])
            rahmen(u - .60, u + .60, 10.65, 11.85, .10, .10)
            if st == 0:
                B.kasten(a, b, u - .66, u + .66, 10.55, 10.65, 0, .14, 'stein')
                N.flaeche([P(u + .24 * math.cos(i * math.pi / 6), 10.24 + .24 * math.sin(i * math.pi / 6), .035) for i in range(12)], 'zier2')
        for u0, u1 in ((.55, 1.85), (7.85, 9.15)):  # äußere Felder
            if st == 0:
                rahmen(u0, u1, 10.72, 11.88, .07, .05)
        # Wappen und Kartuschen
        for u, z, g, art in ((H, 11.27, 1.12, 'schild'), (H, 10.26, .60, 'klein'), (1.18, 10.30, .60, 'klein'), (8.52, 10.30, .60, 'klein')):
            bildfeld(N, P, u, z, g * (.72 if art == 'schild' else 1.05), g * (1.08 if art == 'schild' else 1.), .09, GIT[art])
            B.kasten(a, b, u - g * (.36 if art == 'schild' else .52), u + g * (.36 if art == 'schild' else .52), z - g * (.54 if art == 'schild' else .5), z + g * (.54 if art == 'schild' else .5), 0, .085, 'stein', ohne='')
        if st == 0:  # schwebende Siegesgöttinnen in den Zwickeln
            for d in (-1, 1):
                m1 = N.marke()
                B.standbild(fig('engel', 2), 0, 0, 0, 1.5, mat='zier2')
                N.strecke(1, .35, 1, ab=m1)
                N.drehe(90 * s, ab=m1)
                x, y, z = P(H + d * 4.1, 7.95, .10)
                N.schiebe(x, y, z, ab=m1)
        for u, name, h in ((0, 'loewe', .66), (-1., 'alt', .50), (1., 'alt', .50), (-2., 'jung', .46), (2., 'jung', .46), (-2.95, 'alt', .50), (2.95, 'alt', .50)):  # Masken auf den Bogensteinen
            z, w = 7.25 + 1.95 * math.sqrt(1 - (u / 4.83) ** 2), math.degrees(math.asin(u / 4.83)) * .55
            m1 = N.marke()
            B.standbild(maske(name), 0, 0, -h / 2, h, mat='zier2')
            c, q = math.cos(math.radians(w)), math.sin(math.radians(w))
            N.v[m1:] = [(x * c + zz * q, y * (1.15 if name == 'loewe' else 1.), zz * c - x * q) for x, y, zz in N.v[m1:]]  # Kopf folgt der Krümmung des Bogens
            N.drehe(90 * s, ab=m1)
            N.schiebe(*P(H + u, z, .02 if name == 'loewe' else .02 + h * .14), ab=m1)
        # sitzende Venezia im Giebel: Relieftafel; Felder daneben
        B.kasten(a, b, H - .42, H + .42, 12.45, 13.85, 0, .13, 'zier2')
        x, y, _ = P(H, 0, .14)
        B.standbild(fig('dame'), x, y, 12.5, 1.3, dreh=90 * s, mat='zier2')
        for d in (-1, 1):  # gerahmte Felder im Giebel, oben dem Bogen nach
            q = [(H + d * x, z) for x, z in ((.62, 12.42), (3.9, 12.42), (3.0, 13.18), (1.9, 13.62), (.62, 13.80))]
            for (u0, z0), (u1, z1) in zip(q, q[1:] + q[:1]):
                l = math.hypot(u1 - u0, z1 - z0)
                nx, nz = -(z1 - z0) / l * .05 * d, (u1 - u0) / l * .05 * d
                e = [P(u0, z0, .03), P(u1, z1, .03), P(u1 + nx, z1 + nz, .03), P(u0 + nx, z0 + nz, .03)]
                N.flaeche(e if d > 0 else e[::-1], 'dreck')
        bekroenung(B, a, b, H)
    # Untersicht, Dach
    k = [(-4.62 * math.cos(math.pi * i / n), r(4.62 * math.cos(math.pi * i / n))) for i in range(n + 1)]
    for (y0, z0), (y1, z1) in zip([(-4.62, 6.4)] + k, k + [(4.62, 6.4)]):
        N.flaeche([(-T, y0, z0), (-T, y1, z1), (T, y1, z1), (T, y0, z0)], 'istria')
    m = (14, 8, 8)[st]  # gleiche Teilung wie die Schauseiten
    q = [(-H + 2 * H * i / m, 12.2 + 1.95 * math.sqrt(max(0., 1 - ((2 * H * i / m - H) / 5.) ** 2))) for i in range(m + 1)]
    for (y0, z0), (y1, z1) in zip(q, q[1:]):
        N.schraeg([(T, y0, z0), (T, y1, z1), (-T, y1, z1), (-T, y0, z0)], 'blech')
    for y, s in ((-H, 1), (H, -1)):  # Widerlager an den Mauern
        N.flaeche([(-T, y, 6.4), (T, y, 6.4), (T, y, q[0][1]), (-T, y, q[0][1])][::s], 'istria')
        N.flaeche([(-T, y, 6.4), (-T, -s * 4.62, 6.4), (T, -s * 4.62, 6.4), (T, y, 6.4)][::s], 'istria')


def seufzerbruecke(lib, aus):
    M = MalS('bridge-of-sighs', lib, aus, name='Ponte dei Sospiri', atlas=(1024, 1024, 512), gross=1.6, orm=True)
    stoffe_palast(M, weiss=2)
    M.foto('gitter', 've_gitter', 1.1, schmutz=.2, var=.05, streifen=.15, kante=0, bild=True)
    M.farbton('dreck', (.30, .285, .25), rau=.9, schmutz=.3, var=.2, streifen=.2, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'seufzer%d' % st, st, kap=KAP, saat=2)
        seufzer(B, figuren(M, st), masken(M, st))
        B.N.v = [(x, y * 1.0206, z) for x, y, z in B.N.v]  # 9,90 m: der Umriss des Gefängnisses beginnt laut Karte 20 cm weiter hinten als in der Zeichnung
        M.stufe(st, B.N, kaefig=(.15, .3, .7)[st])
    lon, lat = welt(LAT, LON, NORD)(74.8, 63.32)
    W = welt(lat, lon, NORD)
    M.fertig(lat, lon, NORD, wikidata='Q52517', name_lokal='Ponte dei Sospiri', sicht=500., hoehe=BODEN, grund=[W(*p) for p in ((-2.2, -4.9), (2.2, -4.9), (2.2, 4.9), (-2.2, 4.9))])


ALLE = {'dogenpalast': dogenpalast, 'seufzerbruecke': seufzerbruecke}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
