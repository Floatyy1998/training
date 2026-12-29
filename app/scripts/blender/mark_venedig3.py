# Wahrzeichen Venedig, dritter Teil: rialto (Rialtobrücke mit Ladenzeilen und Mittelbogen), uhrturm (Torre dell'Orologio, die Strecke läuft durch seinen Bogen).
# Rialto: Ursprung Mitte der Brücke, +y entlang der Brücke nach Südosten (Kompass 129,9), +x nach Südwesten, z 0 = Uferpflaster, Wasser bei -1. Maße aus der Karte (47 x 23 m, Bogen 28,8 m) und aus Fotos.
# Aufruf: blender -b --factory-startup -P mark_venedig3.py -- <Texturensammlung> <Ausgabeordner> [rialto,uhrturm]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_sued import UNTEN, MalS, Teile, feld, welt  # noqa: E402
from mark_venedig import BODEN, KAP, LAT, LON, NORD, figuren, loewe  # noqa: E402
from mark_venedig2 import band, masken, spitz, stoffe_palast  # noqa: E402

RY, ZD, FL = 23.4, 7.1, 1.6  # halbe Länge der Treppen, Höhe des Scheitels, halbe Länge der ebenen Mitte
XL0, XL1, XA = 3.3, 7.5, 11.0  # Ladenzeile innen und außen, Außenkante der Gehwege
BO, KR = 14.4, 6.2  # halbe Spannweite, Scheitel des Bogens
RB = (BO * BO + (KR + 1.1) ** 2) / (2 * (KR + 1.1))


# Felder im Blatt ve_uhr (Zifferblatt, Mosaike, Fenster, Läden)
UHR = {'uhr': (0, 0, 640, 640), 'sterne': (644, 0, 378, 264), 'ranken': (644, 268, 378, 330), 'xi': (0, 650, 132, 216), 'min': (136, 650, 132, 216), 'holz': (281, 651, 108, 298), 'rot': (397, 651, 108, 298), 'laden': (514, 652, 504, 296), 'laden0': (520, 652, 160, 292), 'laden1': (687, 652, 160, 292), 'laden2': (854, 652, 160, 292), 'roll0': (1, 876, 126, 143), 'roll1': (135, 876, 126, 143)}
UHR = {k: feld(*v) for k, v in UHR.items()}
# Felder im Blatt ve_rialto: Rollläden, Holzläden, Bogenfelder, Blenden mit Warenwörtern, Markisentuch
# Schaufenster im Blatt ve_laden (Uhrturm)
AUSLAGE = [feld((0, 341, 683)[i % 3] + 3, 512 * (i // 3) + 2, 335, 508) for i in range(6)]
RI = {'roll%d' % i: feld(256 * i + 2, 2, 251, 326) for i in range(4)}
RI.update(bretter=feld(3, 334, 249, 326), gruen=feld(259, 334, 249, 326), lamelle=feld(514, 334, 334, 166), sprosse=feld(514, 506, 334, 166), schwarz=feld(700, 690, 300, 150), eisen=feld(866, 350, 140, 300))
RI.update({'schild%d' % i: feld((i % 2) * 340 + 1, 677 + i // 2 * 62, 336, 58) for i in range(6)}, **{'tuch%d' % i: feld(i * 340 + 2, 866, 334, 108) for i in range(3)}, **{'saum%d' % i: feld(i * 340 + 2, 980, 334, 40) for i in range(3)})
LW = 1.15  # halbe Breite der Ladenöffnungen


def zeig(N, q, ziel, mat, **kw):
    """Fläche so herum, dass ihre Vorderseite in Richtung ziel (x, y, z) weist"""
    a, b, c = q[0], q[1], q[2]
    u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    vor = sum(n[i] * ziel[i] for i in range(3)) > 0
    uv = kw.pop('uv', None)
    N.flaeche(q if vor else q[::-1], mat, uv=uv if uv is None or vor else uv[::-1], **kw)


def gang(y):
    """Höhe des Wegs auf der Brücke an der Stelle y"""
    return ZD * max(0., min(1., (RY - abs(y)) / (RY - FL)))


def bogen(y):
    """Unterkante des Brückenbogens"""
    return KR - RB + math.sqrt(max(0., RB * RB - y * y))


def treppe(B, x0, x1, d, mat='stufen'):
    """Stufen von der Mitte zum Ufer in Richtung d (1 oder -1)"""
    N = B.N
    n = (48, 24, 1)[B.st]
    t, h = (RY - FL) / n, ZD / n
    F = lambda *q: N.flaeche(list(q) if d > 0 else list(q)[::-1], q0)
    for i in range(n):
        y0, y1, z = d * (FL + t * i), d * (FL + t * (i + 1)), ZD - h * i
        q0, z1 = mat, z - h
        if B.st == 2:
            F((x0, y0, z), (x1, y0, z), (x1, y1, 0), (x0, y1, 0))
            continue
        # Blockstufen: helle Stirn mit Stoßfugen, breite helle Kante, dahinter der grauere Auftritt. Jede Stufe nimmt eine andere Reihe des Blatts
        reihe, sch = (i * 5 % 8) / 8, i * .377 % 1
        U = lambda x, v: (x / 4.16 + sch, 1 - reihe - .125 + .125 * v)
        k = d * .17 if B.st == 0 else d * t
        if B.st == 0:
            F((x0, y0, z), (x1, y0, z), (x1, y1 - k, z), (x0, y1 - k, z))
        for q, vs in (([(x0, y1 - k, z), (x1, y1 - k, z), (x1, y1, z), (x0, y1, z)], (.98, .98, .62, .62)), ([(x0, y1, z), (x1, y1, z), (x1, y1, z1), (x0, y1, z1)], (.60, .60, .08, .08))):
            uv = [U(p[0], v) for p, v in zip(q, vs)]
            N.flaeche(q if d > 0 else q[::-1], 'stufen', uv=uv if d > 0 else uv[::-1])


def leiste(B, P, y0, y1, f, z0, z1, v0, v1, mat, enden=False, oben=True):
    """Schräg laufende Leiste: Höhe f(y) + z0 bis f(y) + z1, von v0 nach außen bis v1. oben=False: Oberseite weglassen, wenn dort etwas aufliegt"""
    N = B.N
    a, b = f(y0), f(y1)
    q = [P(y0, a + z0, v1), P(y1, b + z0, v1), P(y1, b + z1, v1), P(y0, a + z1, v1)]
    N.flaeche(q, mat)
    if oben:
        N.flaeche([q[3], q[2], P(y1, b + z1, v0), P(y0, a + z1, v0)], mat)
    N.flaeche([P(y0, a + z0, v0), P(y1, b + z0, v0), q[1], q[0]], mat)
    if enden:
        N.flaeche([P(y0, a + z0, v0), q[0], q[3], P(y0, a + z1, v0)], mat)
        N.flaeche([q[1], P(y1, b + z0, v0), P(y1, b + z1, v0), q[2]], mat)


def ladenwand(B, x, s, aussen):
    """Eine lange Seite der Ladenzeile auf der Seite s, x = Lage der Wand. aussen: dem Wasser zugewandt (Holzläden), sonst zur mittleren Treppe (Rollläden, Schaufenster, Markisen)"""
    N, st, M = B.N, B.st, B.M
    blick = s if aussen else -s  # Richtung der Außennormalen in x
    P = lambda y, z, v=0.: (x + blick * v, y * blick, z)  # entlang y so, dass außen rechts liegt
    plan = M.plan((blick, 0, 0))
    fein, n, y0 = (7, 3, 1)[st], 6, 3.05
    t = (22.7 - y0) / n
    H = 5.15
    if st == 2 and not aussen:
        for d in (1, -1):
            zeig(N, [(x, d * a, gang(a) + h) for a, h in ((2.9, -.3), (22.7, -.3), (22.7, H + .5), (2.9, H + .5))], (blick, 0, 0), 'istria', plan=plan)
        return
    for d in (1, -1):
        for i in range(n):
            a, b = y0 + t * i, y0 + t * (i + 1)
            c, w = (a + b) / 2, LW
            zf, zs = gang(c), gang(c) + 2.75
            k = [(-w * math.cos(math.pi * j / (2 * fein)), zs + w * math.sin(math.pi * j / (2 * fein))) for j in range(2 * fein + 1)]
            m = lambda q: [P(d * (c + u) if d > 0 else -(c + u), z) for u, z in q] if d > 0 else [P(-(c + u), z) for u, z in q][::-1]
            ha, hb, hc = gang(a) + H, gang(b) + H, gang(c) + H
            tief = lambda u: gang(c + u) - .25
            N.flaeche(m([(a - c, gang(a) - .25), (-w, tief(-w)), (-w, zs)] + k[1:fein + 1] + [(0, hc), (a - c, ha)]), 'istria', plan=plan)
            N.flaeche(m([(w, tief(w)), (b - c, gang(b) - .25), (b - c, hb), (0, hc)] + k[fein:]), 'istria', plan=plan)
            e = .32 if st < 2 else .02  # fern liegt die Füllung bündig, dann braucht es keine Laibung
            f = lambda q, v, mat: N.flaeche([(p[0] - blick * v, p[1], p[2]) for p in m(q)], mat)
            if st < 2:
                um = [(-w, tief(-w))] + k + [(w, tief(w))]
                for (u0, z0), (u1, z1) in zip(um, um[1:]):
                    p, q = m([(u0, z0), (u1, z1)]) if d > 0 else m([(u0, z0), (u1, z1)])[::-1]
                    r = [p, (p[0] - blick * e, *p[1:]), (q[0] - blick * e, *q[1:]), q]
                    N.flaeche(r if d > 0 else r[::-1], 'istria')
            zt = zs - .1
            wahl = i * 5 + (d > 0) * 2 + (s > 0) * 3
            zb = gang(c - w) + .05  # die Läden enden waagrecht, darunter bleibt ein Keil aus Stein

            def bild(q, feldname, v, unten, oben):
                r = m(q)
                ys = [p[1] * blick for p in r]
                N.flaeche([(p[0] - blick * v, p[1], p[2]) for p in r], 'laden', uv=[RI[feldname](min(1., max(0., (y - d * c + w) / (2 * w))), min(1., max(0., (p[2] - unten) / (oben - unten)))) for p, y in zip(r, ys)], plan=plan)
            if st < 2:
                f([(-w, tief(-w)), (w, tief(w)), (w, zb), (-w, zb)], e - .06, 'stein')
                bild([(-w, zb - .03), (w, zb - .03), (w, zt), (-w, zt)], ('bretter', 'gruen', 'bretter')[wahl % 3] if aussen else 'roll%d' % (0, 1, 3, 1, 0, 2, 3)[wahl % 7], e, zb, zt)
            else:
                f([(-w, tief(-w)), (w, tief(w)), (w, zt), (-w, zt)], e, 'holzladen')
            bild([(-w, zt), (w, zt)] + k[::-1], 'lamelle' if aussen or wahl % 3 else 'sprosse', e, zt, zt + w + .1)
            if st < 2:
                g = lambda u0, u1, z0, z1, v0, v1, mat, dz=0.: leiste(B, P, *((d * (c + u0), d * (c + u1)) if d > 0 else (-(c + u1), -(c + u0))), lambda y: 0., z0, z1, v0, v1, mat, True)
                if aussen:  # schwarzes Schutzdach aus Brettern mit weißer Steinkante darüber
                    g(-w - .10, w + .10, zt - .10, zt + .02, -e, .34, 'holzladen')
                    if st == 0:
                        g(-w, w, zt - .30, zt - .10, -e, .10, 'holzladen')
                        g(-w, w, zt + .02, zt + .09, -e, .02, 'stein')
                else:  # Kämpferbank: zwei Platten auf der Blende
                    g(-w - .10, w + .10, zt + .04, zt + .14, -e, .26, 'stein')
                    if st == 0:
                        g(-w - .02, w + .02, zt - .08, zt + .04, -e, .15, 'stein')
                    bild([(-w, zt - .56), (w, zt - .56), (w, zt - .06), (-w, zt - .06)], 'schild%d' % (wahl % 6), .06, zt - .56, zt - .06)
                    if st == 0:
                        g(-w, w, zt - .60, zt - .56, -e, -.05, 'holzladen')
            if st == 0:
                for j in range(fein * 2):  # Keilsteine um den Bogen, abwechselnd lang und kurz
                    l = .34
                    a0, a1 = math.pi * j / (2 * fein), math.pi * (j + 1) / (2 * fein)
                    q = m([(-w * math.cos(a0), zs + w * math.sin(a0)), (-w * math.cos(a1), zs + w * math.sin(a1)), (-(w + l) * math.cos(a1), zs + (w + l) * math.sin(a1)), (-(w + l) * math.cos(a0), zs + (w + l) * math.sin(a0))])
                    N.flaeche([(p[0] + blick * (.012 + .016 * (j % 2)), *p[1:]) for p in q], 'stein')
                for j in range(7):  # flache Bossen der Pfeiler, 2 bis 4 cm vor der Wand, Fugen 2 cm. Ein Stein geht über den ganzen Pfeiler, deshalb setzt ihn nur das linke Feld
                    for u in (-t / 2, t / 2) if i == n - 1 else (-t / 2,):
                        zz = gang(c + u) + .02 + .40 * j
                        l = .43 - .02 * ((j * 5 + i) % 3)
                        g(u - (0 if i == 0 and u < 0 else l), u + (0 if u > 0 else l), zz, zz + .38, 0, .022 + .008 * ((j * 3 + i) % 3), 'stein')
                if not aussen and wahl % 4:  # kleine Markise, halb eingerollt: steiles Tuch mit Saum, zwei dünne Stangen
                    tu, zo, zu, va = (0, 1, 2, 0)[(wahl // 4) % 4], zs + .98, zs + .52, .58
                    for q, fd in (([(-w - .06, zu, va), (w + .06, zu, va), (w + .06, zo, .06), (-w - .06, zo, .06)], 'tuch%d' % tu), ([(-w - .06, zu - .20, va), (w + .06, zu - .20, va), (w + .06, zu, va), (-w - .06, zu, va)], 'saum%d' % tu)):
                        r = m([(a, b) for a, b, _ in q])
                        vs = [v for *_, v in q] if d > 0 else [v for *_, v in q][::-1]
                        r = [(p[0] + blick * v, *p[1:]) for p, v in zip(r, vs)]
                        uv = [RI[fd](*x) for x in ((0, 0), (1, 0), (1, 1), (0, 1))]
                        uv = uv if d > 0 else uv[::-1]
                        N.flaeche(r, 'laden', uv=uv)
                        N.flaeche(r[::-1], 'laden', uv=uv[::-1])
                    for u in (-w - .05, w + .05):
                        A, C = [(p[0] + blick * v, *p[1:]) for v, p in ((.05, m([(u, zs - .35)])[0]), (va, m([(u, zu)])[0]))]
                        for ax in (1, 2):
                            o = [0, 0, 0]
                            o[ax] = .014
                            q = [tuple(a - b for a, b in zip(A, o)), tuple(a - b for a, b in zip(C, o)), tuple(a + b for a, b in zip(C, o)), tuple(a + b for a, b in zip(A, o))]
                            N.flaeche(q, 'holzladen')
                            N.flaeche(q[::-1], 'holzladen')
        ys = [y0 * .98, 22.7] if d > 0 else [-22.7, -y0 * .98]
        leiste(B, P, *ys, gang, H - .12, H + .1, 0, .16, 'stein', True)
        leiste(B, P, *ys, gang, H + .32, H + .52, 0, .42, 'stein', True)
        N.flaeche([P(ys[0], gang(ys[0]) + H + .1), P(ys[1], gang(ys[1]) + H + .1), P(ys[1], gang(ys[1]) + H + .32), P(ys[0], gang(ys[0]) + H + .32)], 'stein')
        if st == 0:
            m2 = 62
            for j in range(m2):
                y = ys[0] + (ys[1] - ys[0]) * (j + .5) / m2
                leiste(B, P, y - .065, y + .065, gang, H + .16, H + .32, 0, .30, 'stein', True, False)
                leiste(B, P, y - .065, y + .065, gang, H + .10, H + .16, 0, .15, 'stein', False, False)


def stirn(B, s, d, H):
    """Kopf der Ladenzeile zum Ufer: Quaderecken, ein Bogen mit Schaufenster wie an den Langseiten, umlaufendes Gesims"""
    N, st, M = B.N, B.st, B.M
    c, y, zg, b2 = s * (XL0 + XL1) / 2, d * 22.7, gang(22.7), (XL1 - XL0) / 2
    a, b = (c + d * b2, y), (c - d * b2, y)
    P, w, fein = B.lage(a, b), LW, (8, 3, 2)[st]
    if P(0, 0, 1)[1] * d < y * d:
        raise ValueError('Stirn zeigt nach innen')
    zs, zt = zg + 2.75, zg + 2.65
    N.wand(a, b, -1.5, zg + H, 'istria', [dict(u=b2, z=zg - .1, b=2 * w, h=zs - zg + .1, bogen='rund', fuell=None, tief=.32 if st < 2 else .02, fein=fein)], plan=M.plan((0, d, 0)))
    v = -.32 if st < 2 else -.02
    f = RI['roll%d' % ((d > 0) * 2 + (s > 0)) if (d > 0) == (s > 0) else 'gruen']
    N.flaeche([P(b2 - w, zg - .1, v), P(b2 + w, zg - .1, v), P(b2 + w, zt, v), P(b2 - w, zt, v)], 'laden', uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)])
    k = [(b2 + w * math.cos(math.pi * i / (2 * fein)), zs + w * math.sin(math.pi * i / (2 * fein))) for i in range(2 * fein + 1)]
    um = [(b2 - w, zt), (b2 + w, zt)] + k
    N.flaeche([P(u, z, v) for u, z in um], 'laden', uv=[RI['lamelle'](min(1., max(0., (u - b2 + w) / (2 * w))), min(1., (z - zt) / (w + .1))) for u, z in um])
    if st < 2:
        B.kasten(a, b, b2 - w - .10, b2 + w + .10, zt + .04, zt + .14, v, .26, 'stein')
        B.kasten(a, b, b2 - w - .02, b2 + w + .02, zt - .08, zt + .04, v, .15, 'stein')
        N.flaeche([P(b2 - w, zt - .56, -.06), P(b2 + w, zt - .56, -.06), P(b2 + w, zt - .06, -.06), P(b2 - w, zt - .06, -.06)], 'laden', uv=[RI['schild5'](*x) for x in ((0, 0), (1, 0), (1, 1), (0, 1))])
        B.kasten(a, b, b2 - w, b2 + w, zt - .60, zt - .56, v, -.05, 'holzladen')
        for z0, z1, vv in ((H - .62, H - .40, .16), (H - .40, H - .18, .03), (H - .18, H + .02, .42)):
            B.kasten(a, b, -(.16 if vv < .4 else .42), 2 * b2 + (.16 if vv < .4 else .42), zg + z0, zg + z1, 0, vv, 'stein')
    if st == 0:
        for j in range(15):  # Keilsteine, jeder zweite einen Hauch vor
            a0, a1, vv = math.pi * (j + .04) / 15, math.pi * (j + .96) / 15, .022 + .016 * (j % 2)
            q = [(b2 + r * math.cos(x), zs + r * math.sin(x)) for r, x in ((w, a1), (w, a0), (w + .36, a0), (w + .36, a1))]
            N.flaeche([P(u, z, vv) for u, z in q], 'stein')
        for j in range(14):  # flache Bossen der Ecken und Pfeiler, 3 bis 4 cm vor der Wand
            z = zg + .02 + .40 * j
            if z + .38 > zg + H - .64:
                break
            l = (.62 if j % 2 else .58) if z < zs + .3 else (.60 if j % 2 else .56)
            vv = .022 + .008 * (j % 3)
            B.kasten(a, b, -vv, l, z, z + .38, 0, vv, 'stein')
            B.kasten(a, b, 2 * b2 - l, 2 * b2 + vv, z, z + .38, 0, vv, 'stein')
        for j in range(16):
            u = 2 * b2 * (j + .5) / 16
            B.kasten(a, b, u - .065, u + .065, zg + H - .34, zg + H - .18, 0, .30, 'stein')


def ladenzeile(B, s, maske):
    """Ladenzeile auf der Seite s der mittleren Treppe: zwei Wände, Stirnen, gewölbtes Bleidach, in der Mitte der große Bogen"""
    N, st, M = B.N, B.st, B.M
    ladenwand(B, s * XL1, s, True)
    ladenwand(B, s * XL0, s, False)
    H = 5.15 + .5
    n = (8, 4, 2)[st]
    ue = .3 if st < 2 else 0.  # Dachüberstand zur Treppe, fern ohne
    g = [(XL0 - ue + (XL1 - XL0 + ue + (.3 if st < 2 else .42)) * i / n, H + .75 * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]
    ye, yw = 22.95, 21.0  # vordere Dachkante und Beginn der Abwalmung: das Dach fällt zum Ufer hin auf das Gesims ab
    for d in (1, -1):
        for (x0, h0), (x1, h1) in zip(g, g[1:]):
            for ya, yb, k0, k1 in ((2.9, yw, (h0, h1), (h0, h1)), (yw, ye, (h0, h1), (H, H))):
                a, b = d * ya, d * yb
                q = [(s * x0, a, gang(a) + k0[0]), (s * x1, a, gang(a) + k0[1]), (s * x1, b, gang(b) + k1[1]), (s * x0, b, gang(b) + k1[0])]
                if k1[0] == k1[1] and abs(k0[0] - H) < 1e-6 and abs(k0[1] - H) < 1e-6:
                    continue
                uv = [((ya - 3.9) / 4.28, x0 / 4.28), ((ya - 3.9) / 4.28, x1 / 4.28), ((yb - 3.9) / 4.28, x1 / 4.28), ((yb - 3.9) / 4.28, x0 / 4.28)]
                r = s * d > 0
                N.flaeche(q if r else q[::-1], 'blech', uv=uv if r else uv[::-1])
            if st == 0:  # stehende Falze quer über das Bleidach
                for j in range(17):
                    y = 3.9 + j * 1.07
                    r = [(s * x, d * (y + e), gang(y + e) + h + o) for e, o in ((-.05, .005), (0., .07), (.05, .005)) for x, h in ((x0, h0), (x1, h1))]
                    for k in (0, 2):
                        zeig(N, [r[k], r[k + 1], r[k + 3], r[k + 2]], (0, d * (k - 1), .5), 'blech')
        stirn(B, s, d, H)
    mittelbogen(B, s, maske)


def mittelbogen(B, s, maske):
    """Offene Halle in der Mitte jeder Ladenzeile: große Bögen nach innen und außen, Pilaster, Dreiecksgiebel. Hier geht die Strecke hindurch"""
    N, st, M = B.N, B.st, B.M
    w, r, z0 = 3.05, 2.35, ZD
    zs, zg = z0 + 4.15, z0 + 7.0
    x0, x1 = XL0 - .15, XL1 + .35
    fein = (7, 4, 2)[st]
    for x, blick in ((s * x1, s), (s * x0, -s)):
        a, b = (x, -w * blick), (x, w * blick)
        P = B.lage(a, b)
        N.wand(a, b, z0 - .3, zg, 'istria', [dict(u=w, z=z0 - .3, b=2 * r, h=4.45, bogen='rund', fuell=None, tief=.75, fein=fein)], plan=M.plan((blick, 0, 0)))
        N.wand(P(2 * w, 0, -.75)[:2], P(0, 0, -.75)[:2], z0 - .3, zg - .2, 'istria', [dict(u=w, z=z0 - .3, b=2 * r, h=4.45, bogen='rund', fuell=None, tief=.01, fein=fein)])
        if st < 2:
            for u in (.33, 2 * w - .33):  # Pilaster
                B.kasten(a, b, u - .30, u + .30, z0, zg - .75, 0, .16, 'stein', ohne='uo')
                for z, h, v in ((z0, .4, .24), (zs - .12, .26, .28), (zg - 1.0, .28, .28)):
                    B.kasten(a, b, u - .36, u + .36, z, z + h, 0, v, 'stein')
            B.bogenring(P, w, zs, r, r + .34, 0, .10, 'stein', n=(12, 7, 5)[st])
            B.kasten(a, b, w - .22, w + .22, zs + r - .1, zg - .65, 0, .30, 'zier2')
            zeig(N, [P(w - .22, zs + r - .1, .3), P(w + .22, zs + r - .1, .3), P(w + .22, zs + r - .1, 0), P(w - .22, zs + r - .1, 0)], (0, 0, -1), 'zier2')
            px, py, _ = P(w, 0, .32)
            B.standbild(maske('loewe'), px, py, zs + r - .06, .86, dreh=90 * blick, mat='zier2')
        B.kasten(a, b, -.25, 2 * w + .25, zg - .7, zg - .35, 0, .22, 'stein')
        B.kasten(a, b, -.5, 2 * w + .5, zg - .3, zg, 0, .52, 'stein')
        # Giebel
        N.flaeche([P(-.6, zg, .06), P(2 * w + .6, zg, .06), P(w, zg + 1.75, .06)], 'istria')
        for e in (-1, 1):
            if st == 0 and blick != s:  # Laterne am Ausleger über der mittleren Treppe
                u, z = w + e * (w - .33), z0 + 4.3
                p = lambda v0, v1, b, za, zb, mat: N.quader(*(f(P(u - b, 0, v0)[i], P(u + b, 0, v1)[i]) if i < 2 else g for f, g in ((min, za), (max, zb)) for i in range(3)), mat)
                p(.16, 1.15, .025, z, z + .05, 'holzladen')
                p(.93, 1.17, .12, z - .50, z - .12, 'licht')
                p(.90, 1.20, .15, z - .12, z - .06, 'holzladen')
                p(.90, 1.20, .15, z - .54, z - .50, 'holzladen')
                p(1.02, 1.08, .03, z - .06, z, 'holzladen')
            q = [(w + e * (w + .55), zg), (w + e * (w + .55), zg + .30), (w, zg + 1.95), (w, zg + 1.62)]
            f = [P(u, z, .5) for u, z in q]
            N.flaeche(f if e > 0 else f[::-1], 'stein')
            zeig(N, [P(q[0][0], q[0][1], .5), P(q[3][0], q[3][1], .5), P(q[3][0], q[3][1], 0), P(q[0][0], q[0][1], 0)], (0, 0, -1), 'stein')
    # Tonne, Seitenwände mit dunklen Fenstern, Satteldach
    n = (10, 6, 3)[st]
    ri = 2.9
    k = [(ri * math.cos(math.pi * i / n), zs + ri * .86 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    xa, xb = s * (x0 + .75), s * (x1 - .75)
    for (y0, a), (y1, b) in zip(k, k[1:]):
        zeig(N, [(xa, y0, a), (xa, y1, b), (xb, y1, b), (xb, y0, a)], (0, -(y0 + y1), -1), 'istria')
    for e in (-1, 1):
        y = e * ri
        zeig(N, [(xa, y, z0 - .1), (xb, y, z0 - .1), (xb, y, zs), (xa, y, zs)], (0, -e, 0), 'istria')
        for x in (4.7, 6.2) if st < 2 else ():
            for z, h in ((z0 + .1, 2.3), (z0 + 2.75, 1.1)):
                zeig(N, [(s * (x - .45), y * .995, z), (s * (x + .45), y * .995, z), (s * (x + .45), y * .995, z + h), (s * (x - .45), y * .995, z + h)], (0, -e, 0), 'holzladen')
        y = e * w
        zeig(N, [(s * x0, y, z0 - .3), (s * x1, y, z0 - .3), (s * x1, y, zg), (s * x0, y, zg)], (0, e, 0), 'istria')
        q = [(s * (x0 - .5), e * (w + .55), zg + .28), (s * (x1 + .5), e * (w + .55), zg + .28), (s * (x1 + .5), 0, zg + 1.96), (s * (x0 - .5), 0, zg + 1.96)]
        N.schraeg(q if (e < 0) == (s > 0) else q[::-1], 'blech')
        zeig(N, [(s * (x0 - .5), e * (w + .55), zg), (s * (x1 + .5), e * (w + .55), zg), (s * (x1 + .5), e * (w + .55), zg + .28), (s * (x0 - .5), e * (w + .55), zg + .28)], (0, e, 0), 'stein')
        zeig(N, [(s * (x0 - .5), e * w, zg), (s * (x1 + .5), e * w, zg), (s * (x1 + .5), e * (w + .55), zg), (s * (x0 - .5), e * (w + .55), zg)], (0, 0, -1), 'stein')


def docke(N, x, y, z, h, n, mat='istria', dick=1.):
    """Bauchige Docke der Balustrade"""
    p = [(.075, 0), (.15, .28), (.055, .74), (.10, 1.)] if n > 4 else [(.08, 0), (.14, .3), (.07, 1.)]
    N.dreh([(r * dick, z + h * t) for r, t in p], mat, n=n, mitte=(x, y), zu=False)


def aussen(B, s, fig, maske):
    """Schauseite zum Wasser: Zwickelmauer, Bogen mit Leisten, Gesims auf Konsolen, Balustrade, Verkündigung"""
    N, st, M = B.N, B.st, B.M
    P = lambda y, z, v=0.: (s * (XA + v), y * s, z)
    plan = M.plan((s, 0, 0))
    n = (12, 7, 4)[st]
    ys = [BO * i / n for i in range(n + 1)]
    for d in (1, -1):
        q = [(y, bogen(y)) for y in ys] + [(BO, -2.6), (RY + .3, -2.6), (RY + .3, 0), (RY, 0), (FL, ZD - .05), (0, ZD - .05)]
        f = [P(d * y, z) for y, z in q]
        N.flaeche(f if d > 0 else f[::-1], 'istria', plan=plan)
        if st == 2:
            continue
        for r0, r1, v in ((0, .50, .10), (.50, .82, .16)) if st == 0 else ((0, .8, .12),):
            f = lambda y, r: ((RB + r) * y / RB, KR - RB + (RB + r) * math.sqrt(max(0., 1 - (y / RB) ** 2)))
            for y0, y1 in zip(ys, ys[1:]):
                a, b, c, e = f(y0, r0), f(y1, r0), f(y1, r1), f(y0, r1)
                q = [P(d * a[0], a[1], v), P(d * b[0], b[1], v), P(d * c[0], c[1], v), P(d * e[0], e[1], v)]
                N.flaeche(q if d > 0 else q[::-1], 'stein')
                q = [P(d * e[0], e[1], v), P(d * c[0], c[1], v), P(d * c[0], c[1], 0), P(d * e[0], e[1], 0)]
                N.flaeche(q if d > 0 else q[::-1], 'stein')
        # Verkündigung in den Zwickeln: links der Engel, rechts Maria, als Hochrelief; daneben Schrifttafel und Kopf
        x, y, z = P(d * 11.7, 1.55, .14)
        m = N.marke()
        B.standbild(fig('engel' if d < 0 else 'frau', 2), 0, 0, 0, 2.8, mat='zier2')
        N.strecke(1, .55, 1, ab=m)
        N.drehe(90 * s, ab=m)
        N.schiebe(x, y, z, ab=m)
        leiste(B, P, *sorted((d * 14.6, d * 17.6)), lambda y: 0., .4, 2.0, 0, .08, 'stein', True)
        if st == 0:
            leiste(B, P, *sorted((d * 14.8, d * 17.4)), lambda y: 0., .55, 1.85, .05, .09, 'zier2', False)
        x, y, z = P(d * 15.9, 2.3, .10)
        B.standbild(maske('alt'), x, y, z, .70, dreh=90 * s, mat='zier2')
    if st < 2:
        x, y, z = P(0, KR + .02, .12)
        B.standbild(maske('jung'), x, y, z, .85, dreh=90 * s, mat='zier2')
    # Gesims und Balustrade in drei Stücken: schräg, eben, schräg
    st0 = [(-RY, -FL), (-FL, FL), (FL, RY)]
    for y0, y1 in st0:
        for a, b, v, k in ((-.40, -.22, .22, 1), (-.02, .16, .52, 1)):
            leiste(B, P, y0, y1, gang, a, b, 0, v, 'stein')
        q = [P(y0, gang(y0) - .22, .08), P(y1, gang(y1) - .22, .08), P(y1, gang(y1) - .02, .08), P(y0, gang(y0) - .02, .08)]
        N.flaeche(q, 'stein')
        N.flaeche([P(y1, gang(y1) - .25, 0), P(y0, gang(y0) - .25, 0), P(y0, gang(y0) + .16, 0), P(y1, gang(y1) + .16, 0)], 'istria')  # Innenseite über den Stufen
        if st == 0:
            m = round((y1 - y0) / .72)
            for j in range(m):
                y = y0 + (y1 - y0) * (j + .5) / m
                leiste(B, P, y - .15, y + .15, gang, -.24, -.02, 0, .44, 'stein', True)
        vi = -.12  # Mitte der Balustrade hinter der Kante
        for z0, z1, h in ((.16, .30, .16), (.98, 1.14, .19)):
            leiste(B, P, y0, y1, gang, z0, z1, vi - h, vi + h, 'istria')
            q = [P(y1, gang(y1) + z0, vi - h), P(y0, gang(y0) + z0, vi - h), P(y0, gang(y0) + z1, vi - h), P(y1, gang(y1) + z1, vi - h)]
            N.flaeche(q, 'istria')
        if st == 2:
            for f in (1, -1):
                q = [P(y0, gang(y0) + .1, vi + .02 * f), P(y1, gang(y1) + .1, vi + .02 * f), P(y1, gang(y1) + 1., vi + .02 * f), P(y0, gang(y0) + 1., vi + .02 * f)]
                N.flaeche(q[::f], 'istria')
            continue
        L = y1 - y0
        k = max(1, round(L / 3.6))
        for i in range(k + 1):
            y = y0 + L * i / k
            if i == k and y1 != RY:
                continue
            a = P(y - .24, 0, vi - .21)
            b = P(y + .24, 0, vi + .21)
            N.quader(min(a[0], b[0]), min(a[1], b[1]), gang(y) + .02, max(a[0], b[0]), max(a[1], b[1]), gang(y) + 1.2, 'istria', ohne='u')
        nd = round(L / k / (.36 if st == 0 else .62))
        for i in range(k):
            for j in range(1, nd):
                y = y0 + L * (i + j / nd) / k
                x, yy, _ = P(y, 0, vi)
                docke(N, x, yy, gang(y) + .28, .72, 5 if st == 0 else 3, dick=1 if st == 0 else 1.25)


def rialto_form(B, fig, maske):
    N, st, M = B.N, B.st, B.M
    for s in (1, -1):
        aussen(B, s, fig, maske)
        ladenzeile(B, s, maske)
        for d in (1, -1):
            treppe(B, *((XL1 - .34, XA) if s > 0 else (-XA, .34 - XL1)), d)
        q = [(XL1, -FL, ZD), (XA, -FL, ZD), (XA, FL, ZD), (XL1, FL, ZD)]
        N.flaeche([(s * x, s * y, z) for x, y, z in q], 'pflaster')
        N.flaeche([(s * XL0, -s * 3.0, ZD - .01), (s * XL1, -s * 3.0, ZD - .01), (s * XL1, s * 3.0, ZD - .01), (s * XL0, s * 3.0, ZD - .01)], 'pflaster')
    for d in (1, -1):
        treppe(B, -XL0 - .34, XL0 + .34, d)
    N.flaeche([(-XL0, -FL, ZD), (XL0, -FL, ZD), (XL0, FL, ZD), (-XL0, FL, ZD)], 'pflaster')
    n = (24, 14, 8)[st]  # gleiche Teilung wie die Schauseite, sonst klaffen Schlitze
    k = [-BO + 2 * BO * i / n for i in range(n + 1)]
    for y0, y1 in zip(k, k[1:]):
        o = XA + (.10, .12, 0.)[st]
        N.flaeche([(-o, y0, bogen(y0)), (-o, y1, bogen(y1)), (o, y1, bogen(y1)), (o, y0, bogen(y0))], 'unten')
    for y, f in ((-BO, 1), (BO, -1)):
        N.flaeche([(-XA, y, -2.6), (XA, y, -2.6), (XA, y, bogen(y)), (-XA, y, bogen(y))][::-f], 'istria')
    for d in (1, -1):  # Stirn der Rampen am Ufer
        N.flaeche([(-XA, d * (RY + .3), -2.6), (XA, d * (RY + .3), -2.6), (XA, d * (RY + .3), .02), (-XA, d * (RY + .3), .02)][::-d], 'istria')
        N.flaeche([(-XA, d * RY, .02), (XA, d * RY, .02), (XA, d * (RY + .3), .02), (-XA, d * (RY + .3), .02)][::d], 'pflaster')


def rialto(lib, aus):
    M = MalS('rialto-bridge', lib, aus, name='Ponte di Rialto', atlas=(2048, 1024, 512), gross=2.4, orm=True)
    stoffe_palast(M, weiss=2)
    M.foto('unten', 'white_stucco_02', 2.6, einfarbig=True, nk=.5, hell=.36, farbe=(1.05, 1., .87), schmutz=.6, var=.15, streifen=.1, kante=0)
    M.farbton('licht', (.78, .75, .66), rau=.3, schmutz=.1, var=.03, streifen=0, kante=0)
    M.foto('pflaster', 'grey_stone_path', 2.6, einfarbig=True, hell=.20, farbe=(1.03, 1., .95), schmutz=.35, var=.10, streifen=.0, kante=0)
    # Istrischer Stein: Wände mit feinen Plattenfugen, Bossen und Gesimse ohne Fugen, beide mit Laufspuren und Flecken im Blatt
    M.foto('istria', 've_istria', 4.16, hell=.72, farbe=(1.06, 1., .88), schmutz=.32, var=.08, streifen=.35, kante=0, dreck=(.10, .092, .078))
    M.foto('stein', 've_kalk', 2.6, hell=.73, farbe=(1.06, 1., .88), schmutz=.42, var=.10, streifen=.30, kante=.010, dreck=(.10, .092, .078))
    M.foto('laden', 've_rialto', 9.1, schmutz=.15, var=.05, streifen=.1, kante=0, bild=True)
    M.foto('stufen', 've_tritt', 4.16, hell=.56, farbe=(1.08, 1., .84), schmutz=.35, var=.10, streifen=.0, kante=0, dreck=(.14, .13, .11))
    for n, f, r in (('holzladen', (.026, .026, .023), .7), ('rollo', (.17, .175, .18), .5), ('braun', (.10, .045, .025), .6), ('lamellen', (.020, .022, .020), .7), ('markise', (.50, .41, .27), .9)):
        M.farbton(n, f, rau=r, schmutz=.35, var=.2, streifen=.3, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'rialto%d' % st, st, kap=KAP, saat=9)
        rialto_form(B, figuren(M, st), masken(M, st))
        M.stufe(st, B.N, kaefig=(.3, .4, 1.)[st])
    lat, lon, nord = 45.4380514, 12.3359315, 129.9
    W = welt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q52505', name_lokal='Ponte di Rialto', sicht=900., hoehe=BODEN, grund=[W(*p) for p in ((-11.6, -23.8), (11.6, -23.8), (11.6, 23.8), (-11.6, 23.8))],
             deck={'r': 32, 'h': ZD + 1., 'profil': [[-RY, 1.], [-FL, ZD + 1.], [FL, ZD + 1.], [RY, 1.]]}, enge=[{'a': [0, -23], 'b': [0, -12], 'frei': 3}, {'a': [0.3, -13], 'b': [2.4, -4.3], 'frei': 1.3}, {'a': [2.4, -4.3], 'b': [7.7, 5.3], 'frei': 1.3, 'hoch': 13}, {'a': [9.3, 2.2], 'b': [9.3, 23], 'frei': 1.5}])  # passt zur Strecke durch den Mittelbogen; mit den Punkten aus wunsch.md 17:20 (gerade über die Treppe): [{'a': [0, -24], 'b': [0, 23], 'frei': 3.0}]


# ---------- Uhrturm ----------
TW, WL, WR, TT = 3.1, 11.8, -10.9, 8.5  # halbe Turmbreite, linkes und rechtes Ende der Seitenflügel (vom Platz aus gesehen), Tiefe


def tafel(B, P, u, z, b, h, v, bild, mat='uhr'):
    """Bildfeld flach vor der Wand, Mitte unten (u, z): aus ve_uhr (Name) oder eine Auslage aus ve_laden (Nummer, mat='laden')"""
    f = AUSLAGE[bild % 6] if mat == 'laden' else UHR[bild]
    B.N.flaeche([P(u - b / 2, z, v), P(u + b / 2, z, v), P(u + b / 2, z + h, v), P(u - b / 2, z + h, v)], mat, uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)], plan=B.M.plan(tuple(P(0, 0, 1)[i] - P(0, 0, 0)[i] for i in range(3))))


def pilaster(B, a, b, u, w, z0, z1, v=.16, mat='stein'):
    """Flacher Wandpfeiler mit Sockel und Kapitell"""
    B.kasten(a, b, u - w / 2, u + w / 2, z0, z1, 0, v, mat, ohne='uo')
    if B.st < 2:
        P = B.lage(a, b)
        B.kasten(a, b, u - w / 2 - .06, u + w / 2 + .06, z0, z0 + .3, 0, v + .07, mat, ohne='u')
        zk = z1 - w * .95
        k = lambda x, z, q: P(u + x * w, z, v + q)
        N = B.N
        f = B.kap[0] if B.kap else None
        N.flaeche([k(-.5, zk, .01), k(.5, zk, .01), k(.66, z1 - .07, .14), k(-.66, z1 - .07, .14)], 'zier', uv=[f(.1, .05), f(.9, .05), f(.97, .95), f(.03, .95)] if f else None)
        for e in (-1, 1):  # Wangen des ausladenden Kapitells
            q = [k(e * .5, zk, .01), k(e * .66, z1 - .07, .14), k(e * .66, z1 - .07, -v), k(e * .5, zk, -v)]
            N.flaeche(q[::-1] if e > 0 else q, mat)
        B.kasten(a, b, u - w * .7, u + w * .7, z1 - .07, z1, 0, v + .17, mat, ohne='o')


def fluegel(B, a, b, seite):
    """Seitenflügel: Ladenhalle auf Säulen, drei Fenstergeschosse, Brüstung, zurückgesetztes Dachgeschoss"""
    N, st, M = B.N, B.st, B.M
    P, L = B.lage(a, b), math.dist(a, b)
    pl = M.plan((0, 1, 0))
    fein = (6, 4, 2)[st]
    w = .55
    jo = [(w + (L - 3 * w) / 4 + i * ((L - 3 * w) / 2 + w)) for i in (0, 1)]  # Jochmitten
    jb = (L - 3 * w) / 2
    paare = [(c + e * .68, z, h, bg) for c in jo for e in (-1, 1) for z, h, bg in ((5.25, 1.75, 'recht'), (8.62, 2.2, 'rund'), (12.1, 1.15, 'recht'))]
    N.wand(a, b, UNTEN, 4.8, 'istria', [dict(u=c, z=0, b=jb, h=4.25, bogen='recht', fuell=None, tief=1.3) for c in jo], plan=pl)
    for z0, z1 in ((4.8, 8.3), (8.3, 11.8), (11.8, 14.4)):  # je Geschoss ein Stück Wand
        N.wand(a, b, z0, z1, 'istria', [dict(u=u, z=z, b=1.02, h=h, bogen=bg, fuell=None, tief=.28, fein=fein) for u, z, h, bg in paare if z0 < z < z1], plan=pl)
    for c in jo:  # Schaufenster hinter den Säulen
        for e in (-1, 1) if st < 2 else (0,):
            tafel(B, P, c + e * jb / 4, 0, jb / (2 if e else 1), 3.3, -1.29, (0 if c < L / 2 else 3) + (1 if e > 0 else 0) + (seite == 'rechts'), 'laden')
        N.flaeche([P(c - jb / 2, 3.3, -1.29), P(c + jb / 2, 3.3, -1.29), P(c + jb / 2, 4.25, -1.29), P(c - jb / 2, 4.25, -1.29)], 'braun')
        if st < 2:
            for e in (-1, 1):
                x, y, _ = P(c + e * (jb / 2 - .33), 0, -.32)
                B.saeule(x, y, 0, 4.25, .2, 'stein', kap='zier', dreh=180)
    for i, (u, z, h, bg) in enumerate(paare):
        t = 'rot' if seite == 'rechts' else 'holz'
        tafel(B, P, u, z, 1.04, h + (.52 if bg == 'rund' else 0), -.27, t)
        if st == 2:
            continue
        if bg == 'rund':
            B.bogenring(P, u, z + h, .51, .67, 0, .09, 'stein', n=(8, 5)[st], stelz=h if st == 0 else 0)
        elif st == 0:
            B.kasten(a, b, u - .68, u + .68, z + h, z + h + .14, 0, .10, 'stein', ohne='')
            for e in (-1, 1):
                B.kasten(a, b, u + e * .59 - .08, u + e * .59 + .08, z, z + h, 0, .06, 'stein', ohne='uo')
    for c in jo:
        for z in (5.25, 8.62, 12.1) if st < 2 else ():
            B.kasten(a, b, c - 1.42, c + 1.42, z - .16, z, 0, .20, 'stein')
            if st == 0 and z < 9:  # Eisengitter
                q = [P(c - 1.35, z + .02, .17), P(c + 1.35, z + .02, .17), P(c + 1.35, z + .62, .17), P(c - 1.35, z + .62, .17)]
                N.flaeche(q, 'gitter', uv=[(0, 0), (4.5, 0), (4.5, 1), (0, 1)])
                N.flaeche(q[::-1], 'gitter', uv=[(0, 1), (4.5, 1), (4.5, 0), (0, 0)][::-1])
    ps = [w / 2, L / 2, L - w / 2]
    for u in ps:
        if st < 2:
            for z0, z1 in ((0, 4.2), (5.0, 7.6), (8.55, 13.3)):
                pilaster(B, a, b, u, w, z0, z1)
    for z0, z1, v in ((4.35, 4.95, .26), (7.62, 7.95, .20), (8.2, 8.5, .36), (13.35, 13.75, .22), (14.1, 14.5, .55)):
        if st < 2 or z1 in (4.95, 8.5, 14.5):
            B.kasten(a, b, 0, L, z0, z1, 0, v, 'stein', ohne='')
    # Terrasse, Dachgeschoss
    y1 = -2.4
    xa, xb = a[0], b[0]
    N.flaeche([(xa, y1, 14.42), (xb, y1, 14.42), (xb, a[1], 14.51), (xa, a[1], 14.51)][::-1], 'istria')
    B.balustrade([(xa, a[1] + .12), (xb, a[1] + .12)], 14.5, 1.0, pf=3.6, abst=.34)
    a2, b2 = (xa, y1), (xb, y1)
    P2 = B.lage(a2, b2)
    f2 = [(c + e * .75) for c in jo for e in (-1, 1)]
    N.wand(a2, b2, 14.3, 18.1, 'istria', [dict(u=u, z=15.9, b=1.15, h=1.15, bogen='recht', fuell=None, tief=.2) for u in f2] if st < 2 else [], plan=pl)
    for u in f2:
        tafel(B, P2, u, 15.9, 1.15, 1.15, -.19 if st < 2 else .02, 'rot')
    if st < 2:
        for u in ps:
            pilaster(B, a2, b2, u, w, 14.5, 17.4, .12)
    for z0, z1, v in ((17.45, 17.7, .16), (17.95, 18.25, .45)):
        B.kasten(a2, b2, 0, L, z0, z1, 0, v, 'stein', ohne='')
    B.balustrade([(xa, y1 + .05), (xb, y1 + .05)], 18.25, 1.0, pf=3.6, abst=.34)
    N.flaeche([(xa, -TT, 18.1), (xb, -TT, 18.1), (xb, y1 + .05, 18.26), (xa, y1 + .05, 18.26)][::-1], 'ziegel')
    # Rückwand und Giebelseite
    N.wand((xb, -TT), (xa, -TT), UNTEN, 18.1, 'putz', [dict(u=u, z=z, b=1.0, h=1.7, bogen='recht', fuell='schatten', tief=.2) for u in (L * .27, L * .73) for z in (1., 5.4, 9.4, 13.4)] if st < 2 else [], plan=M.plan((0, -1, 0)))
    if st == 0:
        PR = B.lage((xb, -TT), (xa, -TT))
        for u in (L * .27, L * .73):
            for z in (1., 5.4, 9.4, 13.4):
                tafel(B, PR, u, z, 1.0, 1.7, -.18, 'holz')
                B.kasten((xb, -TT), (xa, -TT), u - .62, u + .62, z - .14, z, 0, .14, 'stein')
    x = xa if seite == 'links' else xb
    q = [(x, a[1], UNTEN), (x, y1, UNTEN), (x, y1, 14.42), (x, a[1], 14.42)], [(x, y1, UNTEN), (x, -TT, UNTEN), (x, -TT, 18.1), (x, y1, 18.1)]
    for f in q:
        zeig(N, f, (x, 0, 0), 'putz', plan=M.plan((1 if x > 0 else -1, 0, 0)))


def uhrturm_form(B, fig):
    N, st, M = B.N, B.st, B.M
    a, b = (TW, 0), (-TW, 0)
    P, w, L = B.lage(a, b), TW, 2 * TW
    pl = M.plan((0, 1, 0))
    fein = (9, 5, 3)[st]
    r, zi = 2.08, 4.6
    # Durchgang: Bogen vorn, tiefe Tonne, Bogen hinten
    N.wand(a, b, UNTEN, 8.2, 'marmor', [dict(u=w, z=UNTEN, b=2 * r, h=zi - UNTEN, bogen='rund', fuell=None, tief=.5, fein=fein)], laibung='stein', plan=pl)
    N.wand((-TW, -TT), (TW, -TT), UNTEN, 7.6, 'putz', [dict(u=w, z=UNTEN, b=2 * r, h=zi - UNTEN, bogen='rund', fuell=None, tief=.5, fein=fein)], laibung='stein', plan=M.plan((0, -1, 0)))
    N.wand((-TW, -TT), (TW, -TT), 7.6, 24., 'putz', ([dict(u=w + e * 1.4, z=z, b=1., h=1.7, bogen='recht', fuell='schatten', tief=.2) for e in (-1, 1) for z in (8.4, 12.2, 16.)] if st < 2 else []), laibung='stein', plan=M.plan((0, -1, 0)))
    PH = B.lage((-TW, -TT), (TW, -TT))
    if st < 2:
        for e in (-1, 1):
            for z in (8.4, 12.2, 16.):
                tafel(B, PH, w + e * 1.4, z, 1., 1.7, -.18, 'holz')
                B.kasten((-TW, -TT), (TW, -TT), w + e * 1.4 - .62, w + e * 1.4 + .62, z - .14, z, 0, .14, 'stein')
        B.bogenring(PH, w, zi, r, r + .4, 0, .12, 'stein', n=(12, 7)[st], stelz=zi)
    n, y0, y1 = 2 * fein, -.5, -TT + .5  # gleiche Teilung wie der Bogen vorn und hinten
    k = [(r * math.cos(math.pi * i / n), zi + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (x0, z0), (x1, z1) in zip(k, k[1:]):
        zeig(N, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], (-(x0 + x1), 0, -1), 'putz')
    for e in (-1, 1):
        zeig(N, [(e * r, y0, UNTEN), (e * r, y1, UNTEN), (e * r, y1, zi), (e * r, y0, zi)], (-e, 0, 0), 'istria')
        Q = B.lage((e * r, y0 if e > 0 else y1), (e * r, y1 if e > 0 else y0))
        Q2 = lambda u, z, v: (e * (r - v), (y0 - u) if e > 0 else (y1 + u), z)
        for j, u in enumerate((2.0, 5.5)):
            f = AUSLAGE[(j * 2 + (e > 0) * 3) % 6]
            zeig(N, [Q2(u - 1.3, .35, .02), Q2(u + 1.3, .35, .02), Q2(u + 1.3, 3.1, .02), Q2(u - 1.3, 3.1, .02)], (-e, 0, 0), 'laden', uv=[f(0, 0), f(1, 0), f(1, 1), f(0, 1)])
        zeig(N, [Q2(0, zi - .25, .10), Q2(TT - 1, zi - .25, .10), Q2(TT - 1, zi, .10), Q2(0, zi, .10)], (-e, 0, 0), 'stein')
        zeig(N, [Q2(0, zi - .25, .10), Q2(TT - 1, zi - .25, .10), Q2(TT - 1, zi - .25, 0), Q2(0, zi - .25, 0)], (0, 0, -1), 'stein')
    if st < 2:
        B.bogenring(P, w, zi, r, r + .42, 0, .16, 'zier2', n=(14, 8)[st])
        for u in (w - r - .16, w + r + .16):  # Pfeilerchen unter dem Bogen
            B.kasten(a, b, u - .17, u + .17, 0, zi - .3, 0, .14, 'stein', ohne='uo')
            B.kasten(a, b, u - .24, u + .24, zi - .3, zi, 0, .2, 'stein')
        for u in (w - 2.18, w + 2.18):  # Rundfenster in den Zwickeln
            loch(B, P, u, 7.2, .34)
    # Uhrgeschoss
    N.wand(a, b, 8.2, 14., 'marmor', plan=pl)
    c, zc, R1 = w, 10.95, 2.28
    f = UHR['uhr']
    m = (40, 20, 12)[st]
    s = [(math.cos(2 * math.pi * i / m), math.sin(2 * math.pi * i / m)) for i in range(m)]
    v = .16
    if st == 0:  # äußerer Zahlenring vorn, Innenscheibe versenkt
        ri = 218 / 320
        for i in range(m):
            p, q = s[i], s[(i + 1) % m]
            N.flaeche([P(c + p[0] * R1, zc + p[1] * R1, v), P(c + q[0] * R1, zc + q[1] * R1, v), P(c + q[0] * R1 * ri, zc + q[1] * R1 * ri, v), P(c + p[0] * R1 * ri, zc + p[1] * R1 * ri, v)], 'uhr',
                      uv=[f(.5 + p[0] / 2, .5 + p[1] / 2), f(.5 + q[0] / 2, .5 + q[1] / 2), f(.5 + q[0] * ri / 2, .5 + q[1] * ri / 2), f(.5 + p[0] * ri / 2, .5 + p[1] * ri / 2)])
            N.flaeche([P(c + p[0] * R1 * ri, zc + p[1] * R1 * ri, v), P(c + q[0] * R1 * ri, zc + q[1] * R1 * ri, v), P(c + q[0] * R1 * ri, zc + q[1] * R1 * ri, .03), P(c + p[0] * R1 * ri, zc + p[1] * R1 * ri, .03)], 'stein')
        N.flaeche([P(c + x * R1 * ri, zc + y * R1 * ri, .03) for x, y in s], 'uhr', uv=[f(.5 + x * ri / 2, .5 + y * ri / 2) for x, y in s])
        B.bogenring(P, c, zc, R1, R1 + .13, 0, .24, 'zier2', n=m, w0=0, w1=360, aussen='immer')
    else:
        N.flaeche([P(c + x * R1, zc + y * R1, .235) for x, y in s], 'uhr', uv=[f(.5 + x / 2, .5 + y / 2) for x, y in s])
        B.bogenring(P, c, zc, R1, R1 + .13, 0, .24, 'zier2', n=m, w0=0, w1=360, aussen='immer')
    if st < 2:
        for u in (w - 2.14, w + 2.14):
            for z in (8.98, 12.92):
                loch(B, P, u, z, .36)
    # Balkon der Madonna
    if st < 2:
        n = (12, 7)[st]
        hz = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
        pr = [(.55, 12.95), (.75, 13.35), (1.15, 13.6), (1.75, 14.15), (1.85, 14.3), (1.85, 14.5)]
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
            for (x0, y0_), (x1, y1_) in zip(hz, hz[1:]):
                q = [P(c - x0 * r0, z0, y0_ * r0 * .72), P(c - x1 * r0, z0, y1_ * r0 * .72), P(c - x1 * r1, z1, y1_ * r1 * .72), P(c - x0 * r1, z1, y0_ * r1 * .72)]
                N.flaeche(q, 'stein')
        N.flaeche([P(c - x * 1.85, 14.5, y * 1.85 * .72) for x, y in hz], 'stein')
        for (x0, y0_), (x1, y1_) in zip(hz, hz[1:]):
            q = [P(c - x0 * 1.78, 14.5, y0_ * 1.28), P(c - x1 * 1.78, 14.5, y1_ * 1.28), P(c - x1 * 1.78, 14.95, y1_ * 1.28), P(c - x0 * 1.78, 14.95, y0_ * 1.28)]
            uv = [(0, 0), (1.05, 0), (1.05, 1), (0, 1)]
            N.flaeche(q, 'gitter2', uv=uv)
            N.flaeche(q[::-1], 'gitter2', uv=uv[::-1])
    # Madonnengeschoss und Löwengeschoss: eingetiefte Mosaikfelder zwischen Pilastern
    for z0, z1, bild, zf0, zf1 in ((14., 19.9, 'ranken', 14.55, 18.35), (19.9, 24., 'sterne', 20.25, 22.95)):
        N.wand(a, b, z0, z1, 'istria', [dict(u=w, z=zf0, b=4.36, h=zf1 - zf0, bogen='recht', fuell=None, tief=.22)] if st < 2 else [], plan=pl)
        tafel(B, P, w, zf0, 4.36, zf1 - zf0, -.21 if st < 2 else .02, bild)
        if st < 2:  # Kragsteine unter dem Gebälk
            for u in (1.35, 2.2, 3.1, 4.0, 4.85):
                B.kasten(a, b, u - .11, u + .11, zf1 - .02, zf1 + .28, -.2, .32, 'zier2')
            B.kasten(a, b, 1.0, L - 1.0, zf1 + .28, zf1 + .42, 0, .4, 'stein')
            B.kasten(a, b, 1.0, L - 1.0, zf1 + .42, zf1 + .95, 0, .28, 'stein')
    if st < 2:
        # Nische mit Säulen und Rundgiebel, Madonna mit Kind, Stundentafeln
        for e in (-1, 1):
            tafel(B, P, w + e * 1.52, 14.55, .98, 1.75, -.14, 'xi' if e < 0 else 'min')
            for q in (.55, -.55):
                B.kasten(a, b, w + e * 1.52 + q * .98 - .05, w + e * 1.52 + q * .98 + .05, 14.55, 16.35, -.2, -.05, 'stein')
            x, y, _ = P(w + e * .72, 0, .12)
            B.saeule(x, y, 14.55, 16.75, .11, 'stein', kap='zier2', dreh=180)
        B.kasten(a, b, w - .95, w + .95, 16.75, 17.05, -.2, .32, 'stein')
        B.bogenring(P, w, 17.0, .72, .95, -.2, .32, 'stein', n=(8, 5)[st], sz=.62)
        B.scheibe(P, w, 17.0, .74, .1, 'stein', sz=.62, n=(8, 5)[st])
        B.kasten(a, b, w - .62, w + .62, 14.55, 16.75, -.2, -.1, 'stein')
        N.flaeche([P(w - .5, 14.7, -.08), P(w + .5, 14.7, -.08), P(w + .5, 16.05, -.08), P(w + .3, 16.45, -.08), P(w, 16.6, -.08), P(w - .3, 16.45, -.08), P(w - .5, 16.05, -.08)], 'rost')
        x, y, _ = P(w, 0, .10)
        B.standbild(fig('dame'), x, y, 14.6, 1.75, dreh=180, mat='kupfer')
        ob = loewe(M, 900 if st == 0 else 260)
        if ob:
            q = N.marke()
            N.aus(ob, 'figur')
            N.strecke(.98, 1.0, 1.02, ab=q)
            N.schiebe(-.05, .16, 20.27, ab=q)
        else:  # Probe: Platzhalter
            B.kasten(a, b, w - 1.5, w + 1.5, 20.27, 22.3, 0, .1, 'figur')
    us = (.42, L - .42)
    for u in us:
        for z0, z1 in ((0, 4.3), (5.0, 7.6), (8.62, 13.35), (14.55, 18.4), (20.2, 23.)):
            if st < 2:
                pilaster(B, a, b, u, .62, z0, z1, .26)
            else:
                B.kasten(a, b, u - .31, u + .31, z0, z1, 0, .26, 'stein', ohne='uo')
        if st < 2:
            for z0, z1, v in ((4.3, 4.95, .42), (7.6, 8.5, .44), (13.35, 14.5, .5), (18.4, 20.2, .46), (23., 24.2, .46)):
                B.kasten(a, b, u - .42, u + .42, z0, z1 - .22, 0, v - .1, 'stein')
                B.kasten(a, b, u - .52, u + .52, z1 - .22, z1, 0, v + .16, 'stein')
    for z0, z1, v in ((7.62, 7.9, .16), (8.2, 8.5, .34), (13.35, 13.6, .14), (14.2, 14.5, .30), (19.9, 20.2, .5), (23.9, 24.2, .5)):
        B.kasten(a, b, 0, L, z0, z1, 0, v, 'stein')
    # Seiten über den Flügeln, Dachterrasse mit Glocke
    for e in (-1, 1):
        for y0, y1, z0 in ((-.0, -2.4, 14.4), (-2.4, -TT, 18.0)):
            zeig(N, [(e * TW, y0, z0), (e * TW, y1, z0), (e * TW, y1, 24.), (e * TW, y0, 24.)], (e, 0, 0), 'istria', plan=M.plan((e, 0, 0)))
        s1, s2 = ((TW, -TT), (TW, 0)) if e > 0 else ((-TW, 0), (-TW, -TT))
        for z0, z1, v in ((19.9, 20.2, .3), (23.9, 24.2, .5)):
            B.kasten(s1, s2, 0, TT, z0, z1, 0, v, 'stein')
        N.wand((e * TW, 0), (e * TW, -.3), 0, 14.4, 'stein') if e < 0 else N.wand((TW, -.3), (TW, 0), 0, 14.4, 'stein')
    N.flaeche([(-TW, -TT, 24.02), (TW, -TT, 24.02), (TW, 0, 24.02), (-TW, 0, 24.02)], 'istria')
    B.kasten((-TW, -TT), (TW, -TT), 0, L, 23.8, 24.2, 0, .3, 'stein')
    h = TW + .15
    B.balustrade([(h, -TT), (h, .2), (-h, .2), (-h, -TT)], 24.2, 1.05, pf=1.6, abst=.3)
    gl = (0, -2.2)
    zb = 24.05
    N.dreh([(.8, zb), (.8, zb + 1.2)], 'stein', n=8 if st == 0 else 5, mitte=gl, zu=False)
    N.flaeche([(gl[0] + .8 * math.cos(2 * math.pi * i / 8), gl[1] + .8 * math.sin(2 * math.pi * i / 8), zb + 1.2) for i in range(8)], 'stein')
    gp = [(1.05, 26.1), (1.0, 26.28), (.76, 26.8), (.64, 27.5), (.57, 27.95), (.32, 28.2), (0, 28.26)]
    N.dreh(gp if st == 0 else gp[::2] + [(0, 28.26)] if st == 1 else [(1., 26.1), (.6, 27.6), (0, 28.3)], 'bronze', n=(18, 9, 5)[st], mitte=gl, zu=False)
    N.dreh([(.12, 25.2), (.12, 26.6)], 'bronze', n=5, mitte=gl, zu=False)
    n = (18, 9, 5)[st]
    N.flaeche([(gl[0] + 1. * math.cos(-2 * math.pi * i / n), gl[1] + 1. * math.sin(-2 * math.pi * i / n), 26.14) for i in range(n)], 'schatten')
    if st < 2:
        N.dreh([(.10, 28.2), (.08, 28.4), (.24, 28.6), (.24, 28.75), (.05, 28.95), (.04, 29.9), (0, 29.92)], 'gold', n=8 if st == 0 else 5, mitte=gl, zu=False)
        N.quader(-.34, gl[1] - .035, 29.42, .34, gl[1] + .035, 29.52, 'gold')
        for e in (-1, 1):  # die beiden Mohren mit ihren Hämmern
            B.standbild(fig('alter', 2), e * 1.95, gl[1] + .15, 24.75, 2.75, dreh=180 - e * 70, mat='bronze')
            N.quader(e * 1.95 - .4, gl[1] - .25, 24., e * 1.95 + .4, gl[1] + .55, 24.75, 'stein', ohne='u')
            q = N.marke()
            N.quader(0, -.05, -.05, 1.0, .05, .05, 'bronze')
            N.quader(.92, -.10, -.28, 1.12, .10, .28, 'bronze')
            N.quader(-.35, -.09, -.11, .25, .09, .09, 'bronze')
            if e > 0:
                N.drehe(180, ab=q)
            N.schiebe(e * 1.85, gl[1] + .25, 26.75, ab=q)


def loch(B, P, u, z, r):
    """Rundfenster mit Kranz"""
    n = (12, 7, 5)[B.st]
    B.N.flaeche([P(u + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n), .02) for i in range(n)], 'glas')
    B.bogenring(P, u, z, r, r + .12, 0, .10, 'zier2', n=n, w0=0, w1=360)


def uhrturm(lib, aus):
    """Uhrturm von San Marco: die Strecke läuft durch seinen Bogen auf den Platz. Ursprung Mitte der Turmfront, +y zum Platz hinaus, +x vom Platz aus nach links"""
    M = MalS('st-mark-s-clocktower', lib, aus, name="Torre dell'Orologio", atlas=(2048, 1024, 512), gross=2.4, orm=True)
    stoffe_palast(M)
    M.foto('uhr', 've_uhr', 7.4, schmutz=.15, var=.04, streifen=.05, kante=0, bild=True)
    M.foto('laden', 've_laden', 7.2, schmutz=.1, var=.03, streifen=0, kante=0, bild=True)
    M.farbton('braun', (.045, .030, .022), rau=.6, schmutz=.3, var=.15, streifen=.2, kante=0)
    M.foto('putz', 'white_stucco_02', 2.6, einfarbig=True, hell=.36, farbe=(1.12, 1., .80), schmutz=.6, var=.16, streifen=.5, patina=.2, kante=0, dreck=(.12, .10, .08))
    M.foto('gitter', 'white_stucco_02', 1., hell=.04, farbe=(1., 1., 1.), schmutz=.1, var=.05, streifen=0, kante=0, gitter=(4, .5, .10, .08))
    M.foto('gitter2', 'white_stucco_02', 1., hell=.34, farbe=(1.05, 1., .85), schmutz=.4, var=.1, streifen=.1, kante=0, gitter=(4, .5, .16, .12))
    M.farbton('kupfer', (.20, .23, .20), rau=.6, schmutz=.5, var=.25, streifen=.5, kante=0)
    for st in (0, 1, 2):
        B = Teile(M, 'uhrturm%d' % st, st, kap=KAP, saat=4)
        B.deckel = True
        uhrturm_form(B, figuren(M, st))
        fluegel(B, (WL, -.3), (TW, -.3), 'links')
        fluegel(B, (-TW, -.3), (WR, -.3), 'rechts')
        M.stufe(st, B.N, kaefig=(.3, .35, .9)[st])
    nord = NORD + 90 - math.degrees(math.atan2(.277, .961))
    lon, lat = welt(LAT, LON, NORD)(-35.05, -59.15)
    W = welt(lat, lon, nord)
    M.fertig(lat, lon, nord, wikidata='Q966625', name_lokal="Torre dell'Orologio", sicht=900., hoehe=BODEN, grund=[W(*p) for p in ((WL, -TT - .1), (WL, .3), (WR, .3), (WR, -TT - .1))], enge=[{'a': [.35, -9.5], 'b': [.75, .6], 'frei': 1.5, 'hoch': 5.6}])


ALLE = {'rialto': rialto, 'uhrturm': uhrturm}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
