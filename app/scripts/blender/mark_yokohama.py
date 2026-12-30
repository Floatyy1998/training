# Wahrzeichen Yokohama: Landmark Tower, Hochhäuser von Minato Mirai, Riesenrad Cosmo Clock 21, Marine Tower, Rote Backsteinspeicher, Schiffe Nippon Maru und Hikawa Maru, Tore der Chinatown.
# Umrisse aus der Karte (OpenStreetMap, ODbL), Höhen laut Karte, Formen nach Fotos (Wikimedia Commons, S/ostasien/ref). Eigene Kacheln oa_* aus scratchpad ostasien/tex.mjs (CC0). Keine Schriften, keine Firmenzeichen.
# Aufruf: blender -b --factory-startup -P mark_yokohama.py -- <Texturensammlung> <Ausgabeordner> [Funktion,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R, argumente  # noqa: E402
from mark_asien_tuerme import rohr  # noqa: E402
from mark_hafen import aufbau, bug, kasten, linie, mast, reling, rumpf, stab, wanten  # noqa: E402
from mark_pudong import GLAS, METALL  # noqa: E402
from mark_pudong_reihe import himmel  # noqa: E402
from mark_teile_asien import UNTEN, Gestellt, MalA, arbeite, feld, kanten, quaderz, rahmen, saeule, welt  # noqa: E402
from mark_teile_china import chinadach, chinafarben, dougong, malbalken  # noqa: E402


def haut(N, P, z0, z1, mat, e=1.5, Q=None):
    """Haut um den Umriss P (gegen den Uhrzeigersinn; oben Q, sonst senkrecht); z1 darf eine Liste je Ecke sein. e: eine Fensterachse, jede Wand trägt ganze Achsen"""
    Q, b = Q or P, N.mal.mats[mat]['breite']
    h = z1 if isinstance(z1, list) else [z1] * len(P)
    for i in range(len(P)):
        j = (i + 1) % len(P)
        w, a = max(1, round(math.dist(P[i], P[j]) / e)) * e / b, i * 5 * e / b
        N.flaeche([(*P[i], z0), (*P[j], z0), (*Q[j], h[j]), (*Q[i], h[i])], mat, uv=[(a, z0 / b), (a + w, z0 / b), (a + w, h[j] / b), (a, h[i] / b)])


def deckel(N, P, z, mat='dach'):
    N.flaeche([(*p, z[i] if isinstance(z, list) else z) for i, p in enumerate(P)], mat)


def feld4(N, a, b, c, d, mat, u=None):
    """Viereck mit Foto: u = Breite in Metern unten, die Höhe zählt nach z"""
    t = N.mal.mats[mat]['breite']
    w = (u or math.dist(a, b)) / t
    N.flaeche([a, b, c, d], mat, uv=[(0, a[2] / t), (w, b[2] / t), (w, c[2] / t), (0, d[2] / t)])


# ---------- Landmark Tower ----------
LANDMARK = (35.4546, 139.63148, 326.7)


def _landmark(M, st):
    N = M.netz('landmark%d' % st)
    # Höhe, halbe Seite, Breite der Eckpfeiler, Rücksprung der Mittelfelder. Der Schaft verjüngt sich bis 205 m, darüber steht das Hotel fast senkrecht
    prof = [(UNTEN, 37.3, 11.5, 5.), (24., 36.6, 11.5, 5.), (60., 34.6, 11.6, 4.8), (110., 31.4, 11.4, 4.4), (160., 28.0, 11.2, 3.8), (204., 25.2, 11., 3.2), (208., 24.2, 10.6, 3.2), (266., 22.7, 10.4, 3.2), (296., 22.2, 9.6, 3.2)]
    if st == 2:
        prof = [prof[i] for i in (0, 3, 5, 7, 8)]

    def ring(z, H, w, t):
        s = []
        for g in range(4):
            c, q = (1, 0, -1, 0)[g], (0, 1, 0, -1)[g]
            for x, y in ((-H + w, -H), (-H + w + t * .9, -H + t), (H - w - t * .9, -H + t), (H - w, -H), (H, -H)):
                s.append((x * c - y * q, x * q + y * c, z))
        return s
    ringe = [ring(*p) for p in prof]
    e = 1.5
    for k, (a, b) in enumerate(zip(ringe, ringe[1:])):
        kopf = k == len(ringe) - 2
        for i in range(20):
            j, art = (i + 1) % 20, i % 5
            if kopf and art in (0, 1, 2):  # Krone: die Mittelfelder enden tiefer, dazwischen Gitterwerk
                continue
            m = 'mitte' if art == 1 else 'pfeiler'
            t = M.mats[m]['breite']
            w = max(1, round(math.dist(ringe[0][i], ringe[0][j]) / e)) * e / t
            d = lambda p, q: (1 - math.dist(p[:2], q[:2]) / math.dist(ringe[0][i][:2], ringe[0][j][:2])) * w / 2
            N.flaeche([a[i], a[j], b[j], b[i]], m, uv=[(d(a[i], a[j]), a[i][2] / t), (w - d(a[i], a[j]), a[i][2] / t), (w - d(b[i], b[j]), b[i][2] / t), (d(b[i], b[j]), b[i][2] / t)])
    z, H, w, t = prof[-2]
    zo, Ho, wo, _ = prof[-1]
    I = H - t - 3.2  # Schacht hinter der Krone
    N.flaeche([(*p[:2], z) for p in ringe[-2]], 'dach')
    haut(N, [(-I, -I), (I, -I), (I, I), (-I, I)], z, 293., 'nacht', 3.)
    N.flaeche([(-I, -I, 293.), (I, -I, 293.), (I, I, 293.), (-I, I, 293.)], 'dach')
    for g in range(4):
        G = Gestellt(N, 0, 0, 90 * g)
        # Rückseiten der vier Hörner und ihr Dach
        G.flaeche([(H - w, -H + 0., z), (H - w, -H + w * .8, z), (Ho - wo, -Ho + wo * .8, zo), (Ho - wo, -Ho, zo)][::-1], 'fuge')
        G.flaeche([(H - w * .8, -H + w, z), (H, -H + w, z), (Ho, -Ho + wo, zo), (Ho - wo * .8, -Ho + wo, zo)][::-1], 'fuge')
        G.flaeche([(H - w, -H + w * .8, z), (H - w * .8, -H + w, z), (Ho - wo * .8, -Ho + wo, zo), (Ho - wo, -Ho + wo * .8, zo)][::-1], 'fuge')
        G.flaeche([(Ho - wo, -Ho, zo), (Ho, -Ho, zo), (Ho, -Ho + wo, zo), (Ho - wo * .8, -Ho + wo, zo), (Ho - wo, -Ho + wo * .8, zo)], 'dach')
        # Glaswand der Halle in der Krone: sie beginnt weit unter dem Rand und liegt tief zwischen den Hörnern
        b = H - w - t * .4
        G.flaeche([(-b, -H + t + .9, z), (b, -H + t + .9, z), (b, -H + t + .9, 288.), (-b, -H + t + .9, 288.)], 'kronglas')
        G.flaeche([(-b, -H + t + .9, 288.), (b, -H + t + .9, 288.), (b, -I, 293.), (-b, -I, 293.)], 'dach')
        if st == 2:
            continue
        quaderz(G, (0, -H + t, 0, -1), -b, b, -1., 1.2, 287., 289.2, 'stein', 'h')
        quaderz(G, (0, -H + t, 0, -1), -b, b, -.6, .8, z - .6, z + 1., 'stein', 'h')
        for u in (-.62, -.21, .21, .62):
            quaderz(G, (0, -H + t, 0, -1), u * b - .45, u * b + .45, -.9, .5, z, 288., 'stein', 'hou')
        # Gesimse: am Übergang zum Hotel und über dem Sockel stehen Steinbänder vor
        for zz, HH, ww, tt in ((206., 25.0, 11., 3.2), (23., 36.9, 11.5, 5.)):
            quaderz(G, (0, 0, 0, -1), -HH - .4, -HH + ww, HH - .6, HH + .5, zz - 1.4, zz + 1., 'stein', 'h')
            quaderz(G, (0, 0, 0, -1), HH - ww, HH + .4, HH - .6, HH + .5, zz - 1.4, zz + 1., 'stein', 'h')
            quaderz(G, (0, 0, 0, -1), -HH + ww + tt * .9, HH - ww - tt * .9, HH - tt - .6, HH - tt + .6, zz - 1.2, zz + .8, 'stein', 'h')
        # Sockel: hohe Vorhalle mit Pfeilern und Glas
        hh = 36.9 - 5.
        for u in range(-3, 4):
            quaderz(G, (0, 0, 0, -1), u * 5.6 - .8, u * 5.6 + .8, hh, hh + 1.5, UNTEN, 21.6, 'stein', 'hu')
        G.flaeche([(-19.5, -hh - .35, UNTEN), (19.5, -hh - .35, UNTEN), (19.5, -hh - .25, 21.6), (-19.5, -hh - .25, 21.6)], 'kronglas')
        # Balkontiefe Brüstungen der Mittelfelder ganz nah als echte Kanten
        if st == 0:
            for z4 in range(28, 204, 4):
                k = next(i for i in range(len(prof)) if prof[i + 1][0] >= z4)
                (z0, h0, w0, t0), (z1, h1, w1, t1) = prof[k], prof[k + 1]
                f = (z4 - z0) / (z1 - z0)
                h_, w_, t_ = h0 + (h1 - h0) * f, w0 + (w1 - w0) * f, t0 + (t1 - t0) * f
                b_ = h_ - w_ - t_ * .9
                y = -h_ + t_
                G.flaeche([(-b_, y - .55, z4 + 2.2), (b_, y - .55, z4 + 2.2), (b_, y - .55, z4 + 4.), (-b_, y - .55, z4 + 4.)], 'stein')
                G.flaeche([(-b_, y + .1, z4 + 2.2), (b_, y + .1, z4 + 2.2), (b_, y - .55, z4 + 2.2), (-b_, y - .55, z4 + 2.2)], 'fuge')
                G.flaeche([(-b_, y - .55, z4 + 4.), (b_, y - .55, z4 + 4.), (b_, y + .1, z4 + 4.), (-b_, y + .1, z4 + 4.)], 'stein')
    return N


def _granit(M):
    S = dict(schmutz=.15, var=.05, streifen=.10, kante=0., dichte=.45, bild=True)
    M.foto('pfeiler', 'oa_pfeiler', 48., hell=.47, farbe=(1.03, 1., .965), rau=1., **S)
    M.foto('mitte', 'oa_mitte', 48., hell=.30, farbe=(1.02, 1., .98), rau=1., **S)
    M.farbton('stein', (.50, .485, .46), rau=.75, **METALL)
    M.farbton('fuge', (.075, .085, .095), rau=.6, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.3)
    M.farbton('dach', (.22, .225, .23), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.15)
    M.foto('kronglas', 'asien_bandglas', 24., hell=.22, farbe=(.88, 1., 1.10), rau=.6, dichte=.5, **GLAS)
    M.foto('nacht', 'asien_bandglas', 24., hell=.16, farbe=(.9, 1., 1.08), rau=.6, dichte=.4, **GLAS)


def landmark(lib, aus):
    M = MalA('yokohama-landmark-tower', lib, aus, name='Landmark Tower Yokohama', gross=7., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    _granit(M)
    for st in (0, 1, 2):
        M.stufe(st, _landmark(M, st), kaefig=(.3, .8, 2.)[st])
    w = welt(*LANDMARK)
    M.fertig(*LANDMARK, wikidata='Q579612', name_lokal='横浜ランドマークタワー', sicht=9000, grund=[w(x, y) for x, y in ((-38.5, -38.5), (38.5, -38.5), (38.5, 38.5), (-38.5, 38.5))])


# ---------- Hochhäuser ----------
REIHE = (35.4546, 139.63148, 0.)
_Q = (math.cos(R(33.3)), math.sin(R(33.3)))
KOENIGIN = [(172., (117.9, 141.7), 44.2, 55.6), (138., (157.8, 205.0), 43.6, 61.0), (109., (201.9, 273.0), 44.9, 69.0)]  # Höhe, Westecke, Tiefe, Länge nach Nordosten
KASTEN = [  # Höhe, Haut, Fensterachse, Umriss
    (105., 'hotel', 3., [(323.2, 266.5), (305.4, 251.2), (308.7, 248.0), (355.0, 237.9), (369.8, 298.0), (357.6, 297.4), (355.5, 287.4), (344.6, 280.3), (341.0, 262.9)]),  # Bay Hotel
    (130., 'glasblau', 1.5, [(-151.4, -77.0), (-130.9, -108.1), (-99.5, -87.7), (-120.1, -56.4), (-129.1, -54.7)]),  # Nisseki
    (153., 'raster', 3., [(-223.3, 2.7), (-176.5, -59.9), (-142.2, -37.5), (-168.4, 6.4), (-183.2, 28.9)]),  # Bank von Yokohama
    (155., 'glasblau', 1.5, [(218.8, -502.), (222.3, -503.6), (279.2, -503.3), (279.2, -444.0), (218.9, -444.6)]),  # Rathaus
    (212., 'wohn', 3., [(435.7, -354.9), (393.4, -334.3), (356.1, -392.9), (398.2, -413.3)]),  # The Tower Kitanaka
    (100., 'glasblau', 1.5, [(116.7, 342.3), (146.7, 296.7), (213.3, 340.1), (183.3, 385.7)]),  # Center Building
]


def _gegen(P):
    A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    return P if A > 0 else P[::-1]


def _segel(N, st, a, ri, breite, L, h, innen):
    """Hotel in Segelform: Scheibe von der hohen Kante a in Richtung ri (Einheitsvektor), oben als Viertelbogen; innen: +1 oder -1, Seite der Tiefe"""
    n = (18, 10, 6)[st]
    nx, ny = -ri[1] * innen, ri[0] * innen
    H = lambda s: h * (1 - min(1., s / L) ** 2.3) ** .55
    ss = [L * math.sin(math.pi / 2 * k / n) for k in range(n)] + [L]
    P = lambda s, v, z: (a[0] + ri[0] * s + nx * v, a[1] + ri[1] * s + ny * v, z)
    b = N.mal.mats['hotel']['breite']
    for s0, s1 in zip(ss, ss[1:]):
        z0, z1 = max(H(s0), 24.), max(H(s1), 24.)
        q = [P(s0, 0, UNTEN), P(s1, 0, UNTEN), P(s1, 0, z1), P(s0, 0, z0)]
        uv = [(s0 / b, UNTEN / b), (s1 / b, UNTEN / b), (s1 / b, z1 / b), (s0 / b, z0 / b)]
        r = [P(s0, breite, UNTEN), P(s1, breite, UNTEN), P(s1, breite, z1), P(s0, breite, z0)]
        vorn = innen > 0
        N.flaeche(q if vorn else q[::-1], 'hotel', uv=uv if vorn else uv[::-1])
        N.flaeche(r[::-1] if vorn else r, 'hotel', uv=uv[::-1] if vorn else uv)
        r_ = .6 if st < 2 else 0.
        d = [P(s0, -r_, z0), P(s1, -r_, z1), P(s1, breite + r_, z1), P(s0, breite + r_, z0)]
        N.flaeche(d if vorn else d[::-1], 'weissglatt')
        if st < 2:  # weißer Rahmen entlang des Bogens, steht 60 cm vor
            for v, s in ((-.6, 1), (breite + .6, -1)):
                w0, w1 = max(z0 - 3.2, UNTEN), max(z1 - 3.2, UNTEN)
                f = [P(s0, v, w0), P(s1, v, w1), P(s1, v, z1 + .4), P(s0, v, z0 + .4)]
                N.flaeche(f if (s > 0) == vorn else f[::-1], 'weissglatt')
    e = [P(0, 0, UNTEN), P(0, breite, UNTEN), P(0, breite, h), P(0, 0, h)]
    N.flaeche(e[::-1] if vorn else e, 'weissglatt')
    e = [P(L, 0, UNTEN), P(L, breite, UNTEN), P(L, breite, 24.), P(L, 0, 24.)]
    N.flaeche(e if vorn else e[::-1], 'weissglatt')


def _reihe(M, st):
    N = M.netz('mirai%d' % st)
    c, s = _Q
    for h, (x, y), t, l in KOENIGIN:  # weiße Scheiben mit wellenförmig auslaufendem Dach; x' nach Nordosten, y' nach Nordwesten
        G = Gestellt(N, x, y, 33.3)
        n = (16, 9, 5)[st]
        welle = lambda u: h - 13. * (.5 - .5 * math.cos(math.pi * min(1., max(0., (u - .10) / .62)))) + 5. * max(0., (u - .72) / .28) ** 1.6
        us = [k / n for k in range(n + 1)]
        T = 16.  # Vorbau: die Südostseite springt in zwei Schichten
        for y0, y1, dz in ((-t, -t + T, -10.), (-t + T, 0., 0.)):
            z = [welle(u) + dz for u in us]
            b = M.mats['weiss']['breite']
            for (u0, z0), (u1, z1) in zip(zip(us, z), list(zip(us, z))[1:]):
                a0, a1 = u0 * l, u1 * l
                k = [(a0 / b, UNTEN / b), (a1 / b, UNTEN / b), (a1 / b, z1 / b), (a0 / b, z0 / b)]
                G.flaeche([(a0, y0, UNTEN), (a1, y0, UNTEN), (a1, y0, z1), (a0, y0, z0)], 'weiss', uv=k)
                G.flaeche([(a1, y1, UNTEN), (a0, y1, UNTEN), (a0, y1, z0), (a1, y1, z1)], 'weiss', uv=[k[1], k[0], k[3], k[2]])
                G.flaeche([(a0, y0, z0), (a1, y0, z1), (a1, y1, z1), (a0, y1, z0)], 'weissglatt')
            feld4(G, (0, y1, UNTEN), (0, y0, UNTEN), (0, y0, z[0]), (0, y1, z[0]), 'weiss')
            feld4(G, (l, y0, UNTEN), (l, y1, UNTEN), (l, y1, z[-1]), (l, y0, z[-1]), 'weiss')
        if st < 2:
            quaderz(G, (0, -t / 2, -1, 0), -2.4, 2.4, -.2, .35, 6., h - 6., 'glasfuge', 'h')  # dunkle Aufzugsfuge in der Stirn
            quaderz(G, (l, -t / 2, 1, 0), -2.4, 2.4, -.2, .35, 6., h - 20., 'glasfuge', 'h')
    e = (575.6, 307.6)
    for (px, py), inn in (((530.4, 373.8), 1), ((498.2, 323.4), -1)):
        L = math.dist(e, (px, py))
        _segel(N, st, e, ((px - e[0]) / L, (py - e[1]) / L), 13., L, 140., inn)
    haut(N, _gegen([(566., 312.), (531., 366.), (505., 329.)]), UNTEN, 30., 'hotel', 3.)
    deckel(N, _gegen([(566., 312.), (531., 366.), (505., 329.)]), 30.)
    for h, mat, ax, P in KASTEN:
        P = _gegen(P)
        haut(N, P, UNTEN, h - 5., mat, ax)
        deckel(N, P, h - 5.)
        m = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
        k = [(m[0] + (a - m[0]) * .8, m[1] + (b - m[1]) * .8) for a, b in P]
        haut(N, k, h - 5., h, 'weissglatt' if mat != 'glasblau' else 'metall', 3.)
        deckel(N, k, h)
    return N


def mirai(lib, aus):
    M = MalA('yokohama-minato-mirai', lib, aus, name='Minato Mirai', gross=10., atlas=(2048, 1024, 512), orm=True)
    M.winkel = 30.
    S = dict(schmutz=.15, var=.05, streifen=.08, kante=0., dichte=.45, bild=True)
    M.foto('weiss', 'oa_weiss', 48., hell=.52, farbe=(.99, 1., 1.02), rau=1., **S)
    M.foto('hotel', 'oa_weiss', 38.4, hell=.55, farbe=(1.01, 1., .99), rau=1., **S)
    M.foto('wohn', 'oa_weiss', 38.4, hell=.36, farbe=(1.03, 1., .96), rau=1., **S)
    M.foto('raster', 'oa_pfeiler', 48., hell=.36, farbe=(1.04, 1., .95), rau=1., **S)
    M.foto('glasblau', 'asien_vorhang', 48., hell=.36, farbe=(.86, 1.01, 1.12), rau=.6, dichte=.5, **GLAS, mehr=himmel)
    M.farbton('weissglatt', (.62, .63, .64), rau=.6, **METALL)
    M.farbton('metall', (.42, .43, .44), rau=.45, **METALL)
    M.farbton('glasfuge', (.10, .125, .145), rau=.3, schmutz=.1, var=.08, streifen=0., kante=0., dichte=.3)
    M.farbton('dach', (.20, .205, .21), rau=.9, schmutz=.3, var=.08, streifen=0., kante=0., dichte=.15)
    for st in (0, 1, 2):
        M.stufe(st, _reihe(M, st), kaefig=(.4, 1., 2.5)[st])
    w = welt(*REIHE)
    c, s = _Q
    teile = []
    for _, (x, y), t, l in KOENIGIN:
        teile.append([(x + c * a - s * b, y + s * a + c * b) for a, b in ((-2, -t - 2), (l + 2, -t - 2), (l + 2, 2), (-2, 2))])
    teile.append(_gegen([(579., 306.), (534., 381.), (524., 368.), (536., 348.), (526., 331.), (501., 335.), (494., 320.)]))
    for _, _, _, P in KASTEN:
        P = _gegen(P)
        m = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
        teile.append([(m[0] + (a - m[0]) * 1.06, m[1] + (b - m[1]) * 1.06) for a, b in P])
    g = []
    for P in teile:
        g += P + [P[0]]
    g += [P[0] for P in teile[-2::-1]]
    M.fertig(*REIHE, name_lokal='みなとみらい21', sicht=9000, ao=.5, grund=[w(*p) for p in g])


# ---------- Cosmo Clock 21 ----------
COSMO = (35.45537, 139.63677, 5.)  # das Rad steht in der Ebene x = 0


def _cosmo(M, st):
    N = M.netz('cosmo%d' % st)
    Z, RA, RI, tb = 62.5, 47.6, 45.2, 3.2
    P = lambda r, w, x: (x, r * math.sin(w), Z + r * math.cos(w))
    n = (60, 30, 30)[st]
    W = lambda i: math.tau * i / n
    for i in range(n):
        a, b = W(i), W(i + 1)
        for x in (-tb, tb):
            rohr(N, P(RA, a, x), P(RA, b, x), (.26, .28, .34)[st], (.26, .28, .34)[st], 'weiss', (4, 3, 3)[st])
            if st == 0:
                rohr(N, P(RI, a, x), P(RI, b, x), .16, .16, 'weiss', 3)
                rohr(N, P(RI, a, x), P(RA, b, x), .10, .10, 'weiss', 3)
        if st == 0:
            rohr(N, P(RA, a, -tb), P(RA, a, tb), .14, .14, 'weiss', 3)
    m = (60, 30, 30)[st]
    for i in range(m):  # Speichen: zu jeder Gondel eine je Seite
        a = math.tau * i / m
        for x in (-1, 1) if st < 2 else ((-1, 1)[i % 2],):
            rohr(N, P(2.4, a, x * 4.6), P(RA, a, x * tb), (.10, .14, .20)[st], (.08, .11, .16)[st], 'speiche', 3)
    if st == 0:  # Stern aus Leuchtstäben auf beiden Seiten
        for k in (1, -1):
            f = [P((22. if i % 2 else 31.) * (1.12 if i % 4 == 0 else 1.), math.tau * i / 60, 4. * k) for i in range(60)]
            for p, q in zip(f, f[1:] + f[:1]):
                rohr(N, p, q, .09, .09, 'leuchter', 3)
    farbe = ('g_blau', 'g_tuerkis', 'g_gruen', 'g_gelb', 'g_orange', 'g_rot', 'g_lila')
    for i in range(60):  # 60 Gondeln, die Farbe wandert einmal um das Rad
        a = math.tau * (i + .5) / 60
        y, z = (RA + 2.3) * math.sin(a), Z + (RA + 2.3) * math.cos(a)
        f = farbe[int(i / 60 * 7) % 7]
        if st == 2:
            quaderz(N, (0, y, 0, -1), -1.2, 1.2, -.95, .95, z - 1.4, z + 1., f)
            continue
        k = 8 if st == 0 else 5
        kw = dict(n=k, mitte=(0, y), sx=1.2, zu=False)
        N.dreh([(0., z - 1.45), (.95, z - 1.3), (1.15, z - .55)] if st == 0 else [(0., z - 1.45), (1.15, z - .55)], f, **kw)
        N.dreh([(1.15, z - .55), (1.12, z + .45)], 'glas', **kw)
        N.dreh([(1.12, z + .45), (.8, z + 1.05), (0., z + 1.25)] if st == 0 else [(1.12, z + .45), (0., z + 1.25)], f, **kw)
    # Nabe und Achse
    e = (14, 8, 5)[st]
    rohr(N, (-6.8, 0, Z), (6.8, 0, Z), 1.5, 1.5, 'stahl', e, kappen=True)
    for x in (-4.6, 4.6):
        rohr(N, (x - .3, 0, Z), (x + .3, 0, Z), 2.7, 2.7, 'weiss', e, kappen=True)
    # Stützen: je Seite vier schräge Beine mit Querriegeln und Kreuzstreben auf dem Sockelbau
    zb = 13.
    for x in (-1, 1):
        fuss = [(x * 9.6, y, zb) for y in (-19., -8.2, 8.2, 19.)]
        kopf = [(x * 5.9, y, Z) for y in (-1.5, -.5, .5, 1.5)]
        r0, r1 = (.95, .62)
        for f, k in zip(fuss, kopf):
            rohr(N, f, k, r0, r1, 'stahl', (8, 5, 3)[st])
        T = lambda i, t: tuple(a + (b - a) * t for a, b in zip(fuss[i], kopf[i]))
        ts = (.18, .36, .53, .68, .81) if st == 0 else (.30, .62)
        for t in ts if st < 2 else ():
            rohr(N, T(0, t), T(3, t), .34, .34, 'stahl', 4 if st == 0 else 3)
        for t0, t1 in zip((0.,) + ts, ts) if st == 0 else ():
            for i, j in ((0, 1), (2, 3)):
                rohr(N, T(i, t0), T(j, t1), .20, .20, 'stahl', 3)
                rohr(N, T(j, t0), T(i, t1), .20, .20, 'stahl', 3)
            rohr(N, T(1, t0), T(2, t1), .20, .20, 'stahl', 3)
            rohr(N, T(2, t0), T(1, t1), .20, .20, 'stahl', 3)
        rohr(N, (x * 15.5, 0, zb), (x * 6.4, 0, Z - 3.), .8, .5, 'stahl', (8, 5, 3)[st])  # Strebe nach außen
        # Anzeige der Uhr: dunkler Kasten unter der Nabe, die Leuchtziffern bleiben leer
        quaderz(N, (x * 7.4, 0, x, 0), -8.2, 8.2, 0., 1.5, Z - 13.2, Z - 8.2, 'stahl')
        quaderz(N, (x * 7.4, 0, x, 0), -7.7, 7.7, 1.5, 1.62, Z - 12.8, Z - 8.6, 'anzeige', 'h')
    # Sockelbau mit umlaufendem Steg
    N.quader(-13., -26.5, UNTEN, 13., 26.5, 9., 'sockel', ohne='u')
    N.quader(-14.2, -27.7, 9., 14.2, 27.7, 9.8, 'weiss')
    N.quader(-11.2, -22., 9.8, 11.2, 22., zb, 'sockel', ohne='u')
    if st < 2:
        for x in (-1, 1):
            quaderz(N, (x * 13., 0, x, 0), -25., 25., 0., .06, 1., 3.4, 'glas', 'h')
            quaderz(N, (x * 13., 0, x, 0), -25., 25., 0., .06, 5.2, 7.8, 'glas', 'h')
            for k in range(11 if st == 0 else 0):
                quaderz(N, (x * 13., 0, x, 0), -25.4 + k * 5.08 - .3, -25.4 + k * 5.08 + .3, 0., .5, UNTEN, 9., 'weiss', 'hu')
    # Achterbahn: rosa Schleife um den Fuß des Rads, auf blaugrauen Stützen
    k = (72, 36, 20)[st]
    bahn = []
    for i in range(k):
        t = math.tau * i / k
        bahn.append(((22. + 3. * math.cos(2 * t)) * math.cos(t), 40. * math.sin(t), 11. + 6. * math.sin(2 * t + .6) + 11. * max(0., math.cos(t - .3)) ** 3))
    for p, q in zip(bahn, bahn[1:] + bahn[:1]):
        l = math.hypot(q[0] - p[0], q[1] - p[1])
        nx, ny = (q[1] - p[1]) / l, -(q[0] - p[0]) / l
        for v in (-.75, .75) if st < 2 else (0.,):
            rohr(N, (p[0] + nx * v, p[1] + ny * v, p[2]), (q[0] + nx * v, q[1] + ny * v, q[2]), .16 if st < 2 else .4, .16 if st < 2 else .4, 'rosa', 4 if st == 0 else 3)
        if st == 0:
            rohr(N, (*p[:2], p[2] - .75), (*q[:2], q[2] - .75), .26, .26, 'rosa', 4)
            rohr(N, (p[0] - nx * .75, p[1] - ny * .75, p[2]), (p[0] + nx * .75, p[1] + ny * .75, p[2]), .10, .10, 'rosa', 3)
    for i in range(0, k, 4 if st < 2 else 5):
        p = bahn[i]
        rohr(N, (p[0] * 1.02, p[1] * 1.02, UNTEN), (*p[:2], p[2] - .9), .34, .26, 'stahl', (6, 4, 3)[st])
    return N


def cosmo(lib, aus):
    M = MalA('cosmo-clock-21', lib, aus, name='Cosmo Clock 21', gross=2.6, atlas=(1024, 1024, 512))
    lack = dict(schmutz=.15, var=.05, streifen=.10, kante=0., dichte=.5)
    M.farbton('weiss', (.70, .71, .72), rau=.5, **lack)
    M.farbton('speiche', (.62, .635, .66), rau=.5, schmutz=0, var=.03, streifen=0, kante=0, dichte=.2)
    M.farbton('leuchter', (.62, .30, .36), rau=.5, schmutz=0, var=.05, streifen=0, kante=0, dichte=.2)
    M.farbton('stahl', (.36, .41, .46), rau=.55, schmutz=.25, var=.06, streifen=.12, kante=0, dichte=.5)
    M.farbton('sockel', (.42, .46, .48), rau=.8, schmutz=.3, var=.06, streifen=.2, kante=0, dichte=.4)
    M.farbton('glas', (.055, .075, .09), rau=.15, schmutz=.05, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('anzeige', (.012, .013, .015), rau=.35, schmutz=.05, var=.05, streifen=0, kante=0, dichte=.4)
    M.farbton('rosa', (.62, .17, .24), rau=.5, **lack)
    for n, f in (('g_blau', (.03, .10, .38)), ('g_tuerkis', (.02, .30, .38)), ('g_gruen', (.03, .30, .12)), ('g_gelb', (.62, .42, .03)), ('g_orange', (.60, .18, .02)), ('g_rot', (.45, .025, .03)), ('g_lila', (.20, .06, .34))):
        M.farbton(n, f, rau=.4, **lack)
    for st in (0, 1, 2):
        M.stufe(st, _cosmo(M, st), kaefig=(.05, .3, 1.)[st])
    w = welt(*COSMO)
    M.fertig(*COSMO, wikidata='Q1136138', name_lokal='コスモクロック21', sicht=6000, grund=[w(x, y) for x, y in ((-26., -30.), (26., -30.), (26., 30.), (-26., 30.))])


# ---------- Marine Tower ----------
MARINE = (35.44393, 139.65090, 0.)


def _marine(M, st):
    N = M.netz('marine%d' % st)
    n = 10
    Rz = lambda z: 3.95 + 4.4 * max(0., (78. - z) / 64.) ** 1.35
    P = lambda k, z, d=0.: ((Rz(z) + d) * math.cos(math.tau * k / n), (Rz(z) + d) * math.sin(math.tau * k / n), z)
    m = (17, 9, 0)[st]
    zs = [13. + 65. * (1 - (1 - i / m) ** 1.12) for i in range(m + 1)] if m else [13., 34., 56., 78.]
    if st < 2:
        for a, b in zip(zs, zs[1:]):
            for k in range(n):
                rohr(N, P(k, a), P(k, b), .20, .20, 'stahl', 4 if st == 0 else 3)
                rohr(N, P(k, b), P(k + 1, b), .13, .13, 'stahl', 3)
                rohr(N, P(k, a), P(k + 1, b), .10, .10, 'stahl', 3)
                rohr(N, P(k + 1, a), P(k, b), .10, .10, 'stahl', 3)
        for z in zs[1:-1]:
            for k in range(n if st == 0 else 0):  # Knotenbleche
                x, y, _ = P(k, z)
                N.dreh([(.0, z - .42), (.34, z), (0., z + .42)], 'stahl', n=4, mitte=(x, y), zu=False)
    else:
        for a, b in zip(zs, zs[1:]):  # fern: Gitter als Kachel
            for k in range(n):
                w = 1.
                N.flaeche([P(k, a), P(k + 1, a), P(k + 1, b), P(k, b)], 'gitter', uv=[(k, a / 4.), (k + 1, a / 4.), (k + 1, b / 4.), (k, b / 4.)])
    N.dreh([(2.1, 8.), (2.1, 80.)], 'schacht', n=(10, 8, 5)[st], zu=False)
    e = (30, 20, 10)[st]
    N.dreh([(4.2, 78.), (4.5, 79.2), (4.7, 83.4)], 'weiss', n=e, zu=False)
    N.dreh([(4.2, 78.), (0., 78.)][::-1], 'weiss', n=e, zu=False)
    N.dreh([(4.7, 83.4), (6.6, 85.8), (6.75, 86.4)], 'unterseite', n=e, zu=False)
    N.dreh([(6.75, 86.4), (7.0, 88.9)], 'glas', n=e, zu=False)
    N.dreh([(7.0, 88.9), (7.2, 89.0), (7.25, 90.1), (7.1, 90.2)], 'weiss', n=e, zu=False)
    N.dreh([(7.1, 90.2), (7.25, 92.6)], 'glas', n=e, zu=False)
    N.dreh([(7.25, 92.6), (7.5, 92.7), (7.5, 93.9), (6.9, 94.9), (3.6, 95.2)], 'weiss', n=e, zu=False)
    N.dreh([(3.5, 95.2), (3.45, 97.)], 'weiss', n=e, zu=False)
    N.dreh([(3.45, 97.), (3.45, 99.)], 'glas', n=e, zu=False)
    N.dreh([(3.45, 99.), (3.8, 99.1), (3.8, 99.7), (3.3, 99.8), (3.2, 101.6), (2.3, 102.6), (0., 103.)], 'weiss', n=e, zu=False)
    if st < 2:
        for k in range(15 if st == 0 else 0):  # Fensterpfosten
            w = math.tau * (k + .5) / 15
            c, q = math.cos(w), math.sin(w)
            rohr(N, (6.8 * c, 6.8 * q, 86.3), (7.06 * c, 7.06 * q, 89.), .11, .11, 'weiss', 3)
            rohr(N, (7.14 * c, 7.14 * q, 90.), (7.3 * c, 7.3 * q, 92.7), .11, .11, 'weiss', 3)
        for k in range(20 if st == 0 else 0):  # Geländer auf dem Dach
            w, v = math.tau * k / 20, math.tau * (k + 1) / 20
            rohr(N, (6.7 * math.cos(w), 6.7 * math.sin(w), 95.8), (6.7 * math.cos(v), 6.7 * math.sin(v), 95.8), .05, .05, 'stahl', 3)
            rohr(N, (6.7 * math.cos(w), 6.7 * math.sin(w), 94.8), (6.7 * math.cos(w), 6.7 * math.sin(w), 95.8), .05, .05, 'stahl', 3)
        for x, y, h in ((0., 0., 107.), (1.6, .8, 105.4), (-1.3, 1.2, 105.)):
            rohr(N, (x, y, 101.8), (x, y, h), .13, .05, 'stahl', 4)
    # Sockelbau: rund, unten begrünte Wand, darüber graue Lamellen, eine Seite aus Glas
    s = (40, 24, 12)[st]
    for k in range(s):
        a, b = math.tau * k / s, math.tau * (k + 1) / s
        Q = lambda w, r, z: (r * 1.25 * math.cos(w), r * .92 * math.sin(w), z)
        vorn = 1. < a < 2.1  # Eingang nach Norden, zum Park
        N.flaeche([Q(a, 17., UNTEN), Q(b, 17., UNTEN), Q(b, 17., 7.6), Q(a, 17., 7.6)], 'sockelglas' if vorn else 'gruenwand')
        N.flaeche([Q(a, 17., 7.6), Q(b, 17., 7.6), Q(b, 17.4, 7.8), Q(a, 17.4, 7.8)], 'weiss')
        N.flaeche([Q(a, 17.4, 7.8), Q(b, 17.4, 7.8), Q(b, 17.4, 13.4), Q(a, 17.4, 13.4)], 'lamelle' if k % 2 else 'lamelle2')
        N.flaeche([Q(a, 17.4, 13.4), Q(b, 17.4, 13.4), (0, 0, 13.4)], 'dachgrau')
    return N


def marine(lib, aus):
    M = MalA('yokohama-marine-tower', lib, aus, name='Yokohama Marine Tower', gross=2.2, atlas=(1024, 1024, 512))
    lack = dict(schmutz=.15, var=.05, streifen=.12, kante=0., dichte=.6)
    M.farbton('stahl', (.60, .61, .62), rau=.5, schmutz=.15, var=.05, streifen=.1, kante=0, dichte=.4)
    M.farbton('weiss', (.68, .69, .69), rau=.5, **lack)
    M.farbton('unterseite', (.46, .47, .48), rau=.6, **lack)
    M.farbton('schacht', (.20, .11, .09), rau=.7, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=.4)
    M.farbton('glas', (.035, .060, .085), rau=.12, schmutz=0, var=.12, streifen=0, kante=0, dichte=.6)
    M.farbton('sockelglas', (.05, .095, .11), rau=.15, schmutz=0, var=.12, streifen=0, kante=0, dichte=.6)
    M.farbton('lamelle', (.25, .26, .27), rau=.6, **lack)
    M.farbton('lamelle2', (.38, .39, .40), rau=.6, **lack)
    M.farbton('dachgrau', (.26, .265, .27), rau=.9, **lack)
    M.farbton('gruenwand', (.055, .085, .025), rau=.95, schmutz=.5, var=.35, streifen=.1, kante=0, dichte=.8)
    M.foto('gitter', 'eu_glatt', 4., einfarbig=True, hell=.60, farbe=(1., 1., 1.02), schmutz=.1, var=.05, streifen=0, kante=0, dichte=.3, gitter=(2, 1., .10, .07))
    for st in (0, 1, 2):
        M.stufe(st, _marine(M, st), kaefig=(.05, .2, .8)[st])
    w = welt(*MARINE)
    M.fertig(*MARINE, wikidata='Q704640', name_lokal='横浜マリンタワー', sicht=5000, deckt=['yokohama-marine-tower'], grund=[w(21.5 * math.cos(math.tau * k / 12), 16. * math.sin(math.tau * k / 12)) for k in range(12)])


# ---------- Rote Backsteinspeicher ----------
RENGA = (35.45261, 139.64287, 346.3)
TRAUFE, FIRST = 13.2, 18.2


def _speicher(N, st, mx, my, L, T, joche, galerie=False):
    """Dreigeschossiger Speicher (1911): je Joch zwei Fensterpaare, Pfeiler dazwischen, jedes vierte Joch als Giebelrisalit; Brandmauern mit Spitzen auf dem Dach"""
    b = L / joche
    f = N.flaeche
    xs = [mx - L / 2 + b * k for k in range(joche + 1)]
    giebel = lambda k: k % 4 == 1 or k == joche - 2 and joche % 4 != 3
    for s in (-1, 1):
        y = my + s * T / 2
        for k in range(joche):
            x0, x1 = xs[k], xs[k + 1]
            m, vor = (x0 + x1) / 2, 0.
            g = giebel(k)
            a, c = ((x0, y), (x1, y)) if s < 0 else ((x1, y), (x0, y))
            F, _ = rahmen(a, c)
            hoch = 3.4 if g else None
            us = (-.31, -.13, .13, .31) if not g else (-.22, -.06, .06, .22)
            lu = []
            for z, h in ((1.6, 1.9), (5.6, 2.1), (9.6, 2.1)):
                lu += [(u * b, z, 1.12, h) for u in us]
            tuer = k % 2 == 0
            if tuer:
                lu = [q for q in lu if q[1] > 2 or abs(q[0]) > b * .2]
            if st == 0:
                o = [dict(u=u + b / 2, z=z, b=w, h=h, bogen='recht', fuell='dunkel', tief=.34) for u, z, w, h in lu]
                if tuer:
                    o = [q for q in o if q['z'] > 2.]
                    o += [dict(u=b / 2 + d, z=5.6, b=.01, h=.01, bogen='recht', fuell='dunkel') for d in ()]
                N.wand(a, c, UNTEN, TRAUFE, 'backstein', o, giebel=None, laibung='backstein')
            else:
                f([(*a, UNTEN), (*c, UNTEN), (*c, TRAUFE), (*a, TRAUFE)], 'backstein')
                if st == 1:
                    for u, z, w, h in lu:
                        quaderz(N, F, u - w / 2, u + w / 2, 0, .02, z, z + h, 'dunkel', 'houlr')
                else:
                    for z in (5.6, 9.6):
                        for u in (-.22, .22):
                            quaderz(N, F, u * b - 1.4, u * b + 1.4, 0, .02, z, z + 2., 'dunkel', 'houlr')
            if st == 0:
                for u, z, w, h in lu:
                    if tuer and z < 2.:
                        quaderz(N, F, u - w / 2, u + w / 2, 0, .02, z, z + h, 'dunkel', 'houlr')
                    quaderz(N, F, u - w / 2 - .12, u + w / 2 + .12, 0, .12, z - .22, z, 'stein', 'h')
                    f([(F[0] - F[3] * uu + F[2] * .03, F[1] + F[2] * uu + F[3] * .03, zz) for uu, zz in ((u - w / 2 - .1, z + h), (u + w / 2 + .1, z + h), (u + w / 2 + .22, z + h + .28), (u, z + h + .42), (u - w / 2 - .22, z + h + .28))], 'backsteind')
            if tuer:  # Tor mit hellem Vordach
                quaderz(N, F, -1.5, 1.5, 0, .04, 0., 3.3, 'dunkel', 'hu')
                if st < 2 and not (galerie and s > 0):
                    P = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
                    f([P(-2.3, 0., 4.4), P(-2.3, 2.2, 3.75), P(2.3, 2.2, 3.75), P(2.3, 0., 4.4)], 'blech')
                    f([P(-2.3, 0., 4.3), P(2.3, 0., 4.3), P(2.3, 2.2, 3.62), P(-2.3, 2.2, 3.62)], 'blech')
                    f([P(-2.3, 2.2, 3.62), P(2.3, 2.2, 3.62), P(2.3, 2.2, 3.75), P(-2.3, 2.2, 3.75)], 'blech')
                    if st == 0:
                        for u in (-2.1, 2.1):
                            rohr(N, P(u, 0., 2.6), P(u, 1.9, 3.68), .07, .07, 'stein', 4)
            # Gesims und Pfeiler
            if st < 2:
                quaderz(N, F, -b / 2, b / 2, 0, .30, TRAUFE - .5, TRAUFE + .1, 'backsteind', 'hlr')
                quaderz(N, F, -b / 2, b / 2, 0, .10, 4.55, 4.85, 'backsteind', 'hlr')
                quaderz(N, F, -b / 2, b / 2, 0, .22, UNTEN, .7, 'stein', 'hlru')
                quaderz(N, F, -b / 2 - .45, -b / 2 + .45, 0, .42, UNTEN, TRAUFE + .2, 'backstein', 'hu')
            if g:  # Giebel über der Traufe, abgetreppt gemauert, mit kleinem Satteldach quer in das Hauptdach
                w = b * .40
                D = lambda u, v, z: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)
                ht = TRAUFE + hoch
                f([D(-w, .32, TRAUFE - .2), D(w, .32, TRAUFE - .2), D(w, .32, TRAUFE + .6), D(0, .32, ht), D(-w, .32, TRAUFE + .6)], 'backstein')
                tief = T / 2 * hoch / (FIRST - TRAUFE)
                for v in (-1, 1):
                    q = [D(v * w * 1.06, .5, TRAUFE + .6), D(0, .5, ht + .12), D(0, -tief, ht + .12), D(v * w * 1.06, -tief * .2, TRAUFE + .6)]
                    f(q[::-1] if v > 0 else q, 'schiefer')
                    q = [D(v * w, .32, TRAUFE - .2), D(v * w, -1.5, TRAUFE - .2), D(v * w, -1.5, TRAUFE + .6), D(v * w, .32, TRAUFE + .6)]
                    f(q if v > 0 else q[::-1], 'backstein')
                    if st < 2:
                        q = [D(v * w * 1.06, .5, TRAUFE + .25), D(0, .5, ht - .25), D(0, .5, ht + .12), D(v * w * 1.06, .5, TRAUFE + .6)]
                        f(q[::-1] if v > 0 else q, 'backsteind')
                    if st == 0:
                        quaderz(N, F, v * w - .5, v * w + .5, .3, .62, TRAUFE - 1.2, TRAUFE + 1.0, 'backsteind', 'h')
                if st == 0:
                    quaderz(N, F, -.45, .45, .3, .62, ht - .6, ht + .8, 'backsteind', 'h')
                    quaderz(N, F, -.55, .55, .3, .34, TRAUFE + .5, TRAUFE + 1.7, 'dunkel', 'houlr')
        if galerie and s > 0:  # offene Stahlgalerie auf der Westseite
            for z in (4.3, 8.5):
                N.quader(mx - L / 2 + 12., y, z, mx + L / 2 - 12., y + 3.4, z + .3, 'stahlrot')
            N.flaeche([(mx - L / 2 + 12., y + 3.6, 12.2), (mx - L / 2 + 12., y, 12.8), (mx + L / 2 - 12., y, 12.8), (mx + L / 2 - 12., y + 3.6, 12.2)], 'blech')
            N.flaeche([(mx - L / 2 + 12., y + 3.6, 12.1), (mx - L / 2 + 12., y, 12.6), (mx + L / 2 - 12., y, 12.6), (mx + L / 2 - 12., y + 3.6, 12.1)][::-1], 'blech')
            for k in range(1, 2 * joche):
                x = mx - L / 2 + b * k / 2
                if abs(x - mx) < L / 2 - 11.5 and st < 2:
                    rohr(N, (x, y + 3.3, UNTEN), (x, y + 3.3, 12.2), .16, .16, 'stahlrot', 4 if st == 0 else 3)
            if st == 0:
                for z in (5.65, 9.85):
                    rohr(N, (mx - L / 2 + 12., y + 3.3, z), (mx + L / 2 - 12., y + 3.3, z), .05, .05, 'stahlrot', 3)
    # Dach mit Brandmauern und Spitzen
    e, br = .55, N.mal.mats['schiefer']['breite']
    for s in (-1, 1):
        p = [(mx - L / 2, my + s * (T / 2 + e), TRAUFE - .1), (mx + L / 2, my + s * (T / 2 + e), TRAUFE - .1), (mx + L / 2, my, FIRST), (mx - L / 2, my, FIRST)]
        h = math.hypot(T / 2 + e, FIRST - TRAUFE + .1) / br
        uv = [(0, 0), (L / br, 0), (L / br, h), (0, h)]
        f(p if s < 0 else p[::-1], 'schiefer', uv=uv if s < 0 else uv[::-1])
    for k, x in enumerate(xs[1:-1]):
        if st == 2:
            break
        for s in (-1, 1):
            q = [(my + s * (T / 2 + .7), TRAUFE - .1), (my, FIRST), (my, FIRST + .55), (my + s * (T / 2 + .7), TRAUFE + .45)]
            for v in (-1, 1):
                p = [(x + v * .22, yy, z) for yy, z in q]
                f(p[::-1] if s * v > 0 else p, 'blech')
            p = [(x - .22, *q[3]), (x + .22, *q[3]), (x + .22, *q[2]), (x - .22, *q[2])]
            f(p if s < 0 else p[::-1], 'blech')
        if k % 2 == 0 or st == 0:
            N.dreh([(.34, FIRST + .4), (.34, FIRST + 1.1), (.12, FIRST + 1.5), (.05, FIRST + 3.2)], 'schmiede', n=6 if st == 0 else 3, mitte=(x, my), zu=False)
    # Stirnseiten: abgetreppte Backsteingiebel
    for v in (-1, 1):
        x = mx + v * L / 2
        F = (x, my, v, 0.)
        P = lambda u, z, d=0.: (x + v * d, my + v * u, z)
        f([P(-T / 2, UNTEN), P(T / 2, UNTEN), P(T / 2, TRAUFE), P(0, FIRST), P(-T / 2, TRAUFE)], 'backstein')
        for u, z in [(u, z) for z in (5.6, 9.6) for u in (-6.4, -4.8, -.8, .8, 4.8, 6.4)] + [(-1.0, 13.4), (1.0, 13.4)]:
            quaderz(N, F, u - .5, u + .5, 0, .02, z, z + 2., 'dunkel', 'houlr')
            if st == 0:
                quaderz(N, F, u - .62, u + .62, 0, .12, z - .22, z, 'stein', 'h')
        quaderz(N, F, -1.7, 1.7, 0, .04, 0., 3.6, 'dunkel', 'hu')
        if st == 2:
            continue
        for s in (-1, 1):
            m = 6 if st == 0 else 3
            for k in range(m):
                a, c = T / 2 * (1 - k / m) + .5, T / 2 * (1 - (k + 1) / m)
                z = TRAUFE + (FIRST - TRAUFE) * (k + 1) / m + .15
                u0, u1 = sorted((s * a, s * c))
                quaderz(N, F, u0, u1, -.35, .35, z - 1.6, z + .25, 'backsteind')
            for u in (T / 2, 3.1):
                quaderz(N, F, s * u - .45, s * u + .45, 0, .40, UNTEN, TRAUFE + (FIRST - TRAUFE) * (1 - u / (T / 2)), 'backstein', 'hu')


def _renga(M, st):
    N = M.netz('renga%d' % st)
    _speicher(N, st, 0., 0., 148.6, 22.4, 13, True)
    _speicher(N, st, 36.4, -62.3, 75.6, 22.3, 7)
    return N


def renga(lib, aus):
    M = MalA('yokohama-red-brick', lib, aus, name='Rote Backsteinspeicher Yokohama', gross=2.6, atlas=(2048, 1024, 512))
    S = dict(einfarbig=True, schmutz=.35, var=.10, streifen=.25, patina=0., kante=0, dichte=.6, dreck=(.05, .035, .03))
    M.foto('backstein', 'brick_wall_10', 3.2, hell=.135, farbe=(2.15, .72, .46), **S)
    M.foto('backsteind', 'brick_wall_10', 3.2, hell=.095, farbe=(2.0, .74, .52), **S)
    M.foto('schiefer', 'asien_vorhang', 6., einfarbig=True, hell=.20, farbe=(.98, 1., 1.03), rau=1.2, schmutz=.2, var=.10, streifen=.25, patina=0, kante=0, dichte=.4)
    M.farbton('dunkel', (.030, .028, .028), rau=.35, schmutz=.1, var=.15, streifen=0, kante=0, dichte=.4)
    M.farbton('stein', (.40, .37, .33), rau=.85, schmutz=.35, var=.1, streifen=.2, kante=0, dichte=.6)
    M.farbton('blech', (.40, .42, .42), rau=.55, schmutz=.3, var=.08, streifen=.2, kante=0, dichte=.5)
    M.farbton('stahlrot', (.17, .055, .045), rau=.6, schmutz=.2, var=.08, streifen=.1, kante=0, dichte=.5)
    M.farbton('schmiede', (.06, .06, .062), rau=.6, schmutz=.2, var=.08, streifen=0, kante=0, dichte=.5)
    for st in (0, 1, 2):
        M.stufe(st, _renga(M, st), kaefig=(.08, .4, 1.)[st])
    w = welt(*RENGA)
    M.fertig(*RENGA, wikidata='Q845588', name_lokal='横浜赤レンガ倉庫', sicht=4000, grund=[w(x, y) for x, y in ((-76., -12.5), (0., -12.5), (0., -75.), (75.5, -75.), (75.5, -50.), (1., -50.), (1., -12.5), (76., -12.5), (76., 16.5), (-76., 16.5))])


# ---------- Schiffe ---------- (x zum Bug, y nach Backbord, z = 0 Wasserlinie; nord zeigt nach Backbord)
class Schiff:
    def __init__(s, M, name, st):
        s.M, s.st, s.N = M, st, M.netz(name)

    def q(s, pts, mat, uv=None, **kw):
        s.N.flaeche(pts, mat, uv=uv, **kw)

    def lage(s, a, b):
        F, L = rahmen(a, b, 0.)
        return lambda u, z, v=0.: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, z)


def _bullaugen(B, sp, p, z, xs, r=.22, mat='dunkel'):
    for x in xs:
        y = p(linie([(s[0], *s) for s in sp], x), z)[1] + .04
        for s in (-1, 1):
            f = [(x + r * math.cos(math.tau * j / 6), s * y, z + r * math.sin(math.tau * j / 6)) for j in range(6)]
            B.q(f if s < 0 else f[::-1], mat)


def _boot(B, x, y, z, l=3.6, deck='persenning'):
    """Rettungsboot mit Persenning"""
    b = [(-l, 0, .5, 1.3), (-l * .67, l * .27, .1, 1.15), (0, l * .33, 0., 1.05), (l * .67, l * .27, .1, 1.15), (l, 0, .5, 1.3)]
    for (u0, w0, a0, t0), (u1, w1, a1, t1) in zip(b, b[1:]):
        for q in (-1, 1):
            f = [(x + u0, y, z + a0), (x + u1, y, z + a1), (x + u1, y + q * w1, z + t1), (x + u0, y + q * w0, z + t0)]
            B.q(f if q < 0 else f[::-1], 'weiss')
            f = [(x + u0, y + q * w0, z + t0), (x + u1, y + q * w1, z + t1), (x + u1, y, z + t1 + .4), (x + u0, y, z + t0 + (.4 if w0 else 0.))]
            B.q(f if q < 0 else f[::-1], deck)


NIPPON = (35.453755, 139.632321, 119.6)


def nippon(lib, aus):
    """Viermastbark Nippon Maru (1930) im Trockendock: 97 m, vier Masten bis 46 m über Wasser, Rahen ohne Segel, Bug nach Südwesten"""
    M = MalA('nippon-maru', lib, aus, name='Nippon Maru', gross=1.7, atlas=(1024, 1024, 512))
    lack = dict(schmutz=.22, var=.08, streifen=.30, kante=0, dichte=.7)
    M.farbton('weiss', (.70, .71, .70), rau=.45, **lack)
    M.farbton('rot', (.26, .035, .03), rau=.6, **lack)
    M.farbton('mast', (.52, .205, .075), rau=.5, schmutz=.2, var=.08, streifen=.2, kante=0, dichte=.7)
    M.farbton('tau', (.05, .045, .04), rau=.9, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.3)
    M.farbton('dunkel', (.02, .022, .024), rau=.4, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.5)
    M.farbton('gold', (.62, .42, .12), rau=.4, schmutz=.2, var=.1, streifen=0, kante=0, dichte=.8)
    M.farbton('grau', (.40, .41, .41), rau=.7, **lack)
    M.farbton('persenning', (.55, .55, .52), rau=.9, **lack)
    M.farbton('beton', (.36, .355, .34), rau=.9, **lack)
    M.foto('deck', 'weathered_planks', 1.8, einfarbig=True, hell=.24, farbe=(1.2, 1., .74), schmutz=.3, var=.12, streifen=0, patina=0, kante=0, dichte=.5)
    form = [(0., -40.0, -44.0, .5, 3.2, 7.4), (.03, -38.0, -41.4, 2.0, 4.6, 7.1), (.08, -34.4, -37., 3.9, 5.7, 6.7), (.16, -28., -29.4, 5.4, 6.3, 6.3), (.28, -18., -18.6, 6.25, 6.5, 6.0), (.42, -6.5, -6.7, 6.45, 6.5, 5.9),
            (.56, 5.5, 5.5, 6.45, 6.5, 6.0), (.68, 15.6, 15.8, 6.2, 6.4, 6.3), (.78, 24., 24.8, 5.3, 6.1, 6.7), (.86, 30.6, 32.4, 3.9, 5.3, 7.2), (.92, 35.2, 38., 2.4, 4.0, 7.7), (.965, 38.2, 42., 1.1, 2.3, 8.2), (1., 40.4, 45.4, .10, .25, 8.8)]
    for st in (0, 1, 2):
        B = Schiff(M, 'nippon%d' % st, st)
        N, k = B.N, (26, 13, 7)[st]
        sp = [tuple(linie(form, i / k)) for i in range(k + 1)]
        p = rumpf(B, sp, [(.55, 'rot'), (None, 'weiss')], schanz=1.0, zu=-1.4)
        d = lambda x: linie([(s[1], s[4] - 1.0, s[3]) for s in sp], x)
        if st == 0:
            _bullaugen(B, sp, p, 3.6, [-28. + i * 3.1 for i in range(19)], .2)
        if st < 2:
            for x0, x1, dz in ((28., 41.5, .95), (-41.5, -27., .95)):  # Back und Poop
                r = [x0 + (x1 - x0) * i / 5 for i in range(6)]
                for a, b in zip(r, r[1:]):
                    (za, ya), (zb, yb) = d(a), d(b)
                    B.q([(a, -ya, za + dz), (b, -yb, zb + dz), (b, yb, zb + dz), (a, ya, za + dz)], 'deck')
                e = x0 if x0 > 0 else x1
                z, y = d(e)
                f = [(e, -y, z), (e, y, z), (e, y, z + dz), (e, -y, z + dz)]
                B.q(f[::-1] if e > 0 else f, 'weiss')
                for s in (-1, 1):
                    reling(B, [(a, s * (d(a)[1] - .1), d(a)[0] + 1.0) for a in r], 1.0)
            for x0, x1, w, h in ((14., 22., 2.6, 2.4), (-3., 7., 2.9, 2.4), (-22., -12., 2.9, 2.4), (-36., -30., 2.0, 3.0)):
                z = d((x0 + x1) / 2)[0] - .05
                kasten(B, x0, -w, z, x1, w, z + h, 'weiss')
                kasten(B, x0 - .2, -w - .2, z + h, x1 + .2, w + .2, z + h + .1, 'deck', '')
                for i in range(round((x1 - x0) / 1.7) if st == 0 else 0):
                    u = x0 + .9 + i * 1.7
                    for s in (-1, 1):
                        f = [(u - .24, s * (w + .02), z + 1.2), (u + .24, s * (w + .02), z + 1.2), (u + .24, s * (w + .02), z + 1.7), (u - .24, s * (w + .02), z + 1.7)]
                        B.q(f if s < 0 else f[::-1], 'dunkel')
            for x in (-17., 2.) if st == 0 else ():
                for s in (-1, 1):
                    _boot(B, x, s * 5.2, d(x)[0] + 2.3, 3.2)
        # Bugspriet, Galion in Gold, Masten: drei mit Rahen, der hinterste mit Gaffel
        stab(B, (39.5, 0, 8.6), (55.5, 0, 14.2), .42, .15, 'mast', (7, 5, 3)[st])
        if st < 2:
            for s in (-1, 1):
                stab(B, (54.8, 0, 13.9), (40.5, s * 1.6, 6.9), .03, .03, 'tau', 3)
                f = [(38.6, s * 1.85, 7.0), (43.8, s * .55, 7.7), (44.4, s * .4, 8.3), (39., s * 2.2, 7.7)]
                B.q(f if s < 0 else f[::-1], 'gold')
            stab(B, (55., 0, 14.), (42.8, 0, 4.6), .03, .03, 'tau', 3)
        R_ = ((13.4, 12.6), (18.2, 11.6), (21., 11.), (26.4, 9.4), (29.4, 8.8), (34.6, 7.), (38.8, 5.4))
        spitz = []
        for x, h, zm, rahen in ((25., 44., 16.4, R_), (6., 46., 16.8, tuple((z + .6, l) for z, l in R_)), (-13.5, 45., 16.6, R_), (-31.5, 40., 15., ())):
            z, y = d(x)
            X = mast(B, x, h, z, zm, rahen if st < 2 else rahen[::2])
            wanten(B, X, x, z + .9, zm, h, y)
            spitz.append((X, h, zm))
        if st < 2:
            ziele = (((54.4, 0, 13.9), (48.5, 0, 11.8), (41., 0, 9.1)), ((26., 0, 16.), (27., 0, 8.), (26.4, 0, 7.)), ((7., 0, 16.), (8., 0, 8.), (7.2, 0, 7.)), ((-12.4, 0, 15.6), (-11.6, 0, 8.), (-12.4, 0, 7.)))
            for (X, h, zm), ziel in zip(spitz, ziele):
                for q, t in zip(ziel, (h - 1., zm + (h - zm) * .52, zm)):
                    stab(B, (X(t), 0, t), q, .03, .03, 'tau', 3)
            X = spitz[3][0]
            stab(B, (X(13.), 0, 13.), (-41., 0, 19.4), .16, .08, 'mast', 5 if st == 0 else 3)
            stab(B, (X(9.4), 0, 9.4), (-46., 0, 10.4), .19, .10, 'mast', 5 if st == 0 else 3)
        M.stufe(st, N, kaefig=(.05, .3, 1.2)[st])
    w = welt(*NIPPON)
    M.fertig(*NIPPON, wikidata='Q1137853', name_lokal='日本丸', sicht=3500, hoehe=HOCH_NIPPON, grund=[w(*q) for q in ((-45., -7.5), (33., -7.5), (47., 0.), (33., 7.5), (-45., 7.5))])


HIKAWA = (35.44667, 139.65124, 305.4)
HOCH_NIPPON, HOCH_HIKAWA = 1.0, .6  # Wasserlinie in Metern über dem Meer


def hikawa(lib, aus):
    """Fracht- und Fahrgastschiff Hikawa Maru (1930) am Yamashita-Park: 163 m, schwarzer Rumpf, weißer Aufbau, heller Schornstein mit roten Ringen, Bug zur See"""
    M = MalA('hikawa-maru', lib, aus, name='Hikawa Maru', gross=2., atlas=(1024, 1024, 512))
    lack = dict(schmutz=.25, var=.08, streifen=.35, kante=0, dichte=.6)
    M.farbton('schwarz', (.018, .019, .022), rau=.5, **lack)
    M.farbton('weiss', (.70, .71, .70), rau=.5, **lack)
    M.farbton('rot', (.36, .035, .03), rau=.55, **lack)
    M.farbton('grau', (.30, .33, .30), rau=.8, **lack)
    M.farbton('creme', (.60, .43, .24), rau=.55, **lack)
    M.farbton('luke', (.34, .36, .33), rau=.85, **lack)
    M.farbton('dunkel', (.022, .026, .030), rau=.3, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.6)
    M.farbton('tau', (.06, .06, .06), rau=.9, schmutz=.1, var=.1, streifen=0, kante=0, dichte=.3)
    M.farbton('persenning', (.50, .51, .50), rau=.9, **lack)
    M.foto('deck', 'weathered_planks', 1.8, einfarbig=True, hell=.24, farbe=(1.2, 1., .74), schmutz=.3, var=.12, streifen=0, patina=0, kante=0, dichte=.4)
    form = [(0., -71., -79.5, .4, 3.4, 10.6), (.025, -69., -77.6, 1.4, 6.0, 10.4), (.06, -65.5, -72., 3.6, 8.2, 10.1), (.13, -56., -59., 7.2, 9.7, 9.7), (.22, -43., -44.4, 9.4, 10., 9.4), (.34, -25., -25.4, 10., 10., 9.2), (.5, 0., 0., 10., 10., 9.2),
            (.62, 18.6, 18.8, 9.8, 10., 9.4), (.72, 35., 36., 8.6, 9.8, 9.9), (.80, 47., 48.6, 6.7, 9.1, 10.5), (.87, 57.6, 60., 4.4, 7.6, 11.2), (.93, 67., 70., 2.3, 5.2, 11.9), (.975, 73.6, 77., .8, 2.6, 12.5), (1., 76.6, 80.6, .08, .4, 12.9)]
    for st in (0, 1, 2):
        B = Schiff(M, 'hikawa%d' % st, st)
        N, k = B.N, (30, 15, 8)[st]
        sp = [tuple(linie(form, i / k)) for i in range(k + 1)]
        p = rumpf(B, sp, [(1.3, 'rot'), (1.55, 'weiss'), (None, 'schwarz')], schanz=1.1)
        d = lambda x: linie([(s[1], s[4] - 1.1, s[3]) for s in sp], x)
        if st < 2:  # weißer Strich unter der Reling
            for a, b in zip(sp, sp[1:]):
                for s in (-1, 1):
                    f = [(a[1], s * (a[3] + .05), a[4] - 1.5), (b[1], s * (b[3] + .05), b[4] - 1.5), (b[1], s * (b[3] + .05), b[4] - 1.15), (a[1], s * (a[3] + .05), a[4] - 1.15)]
                    B.q(f if s < 0 else f[::-1], 'weiss')
        if st == 0:
            _bullaugen(B, sp, p, 6.4, [-56. + i * 2.5 for i in range(43)], .24)
            _bullaugen(B, sp, p, 4.2, [-40. + i * 2.5 for i in range(32)], .24)
        if st < 2:
            for x0, x1, w in ((56., 64., 3.0), (41., 50., 3.8), (-48., -39., 4.2), (-62., -54., 3.6)):  # Luken
                z = d((x0 + x1) / 2)[0]
                kasten(B, x0, -w, z - .3, x1, w, z + 1.1, 'weiss')
                N.flaeche([(x0 + .2, -w + .2, z + 1.15), (x1 - .2, -w + .2, z + 1.15), (x1 - .2, w - .2, z + 1.15), (x0 + .2, w - .2, z + 1.15)], 'luke')
        z = d(0.)[0]
        aufbau(B, bug(-34., 33., 9.7, 5.), z, z + 2.7, fenster=(.9, 1.9, 2.6, .5), dach='deck')
        aufbau(B, bug(-30., 30., 9.4, 5.), z + 2.7, z + 5.3, fenster=(.8, 2.0, 2.6, .62), dach='deck')
        aufbau(B, bug(-22., 27., 7.2, 4.), z + 5.3, z + 7.9, fenster=(.9, 1.9, 2.4, .5), dach='deck')
        aufbau(B, bug(16., 26., 6.6, 3.), z + 7.9, z + 10.5, fenster=(1.0, 2.0, 1.3, .8), dach='grau')
        for s in (-1, 1) if st < 2 else ():
            kasten(B, 21., min(s * 6.4, s * 10.4), z + 7.9, 23.6, max(s * 6.4, s * 10.4), z + 9.1, 'weiss', '')  # Brückennocken
            for w, zz, x0, x1 in ((9.6, z + 2.7, -33.6, 28.), (9.3, z + 5.3, -29.6, 25.), (7.1, z + 7.9, -21.6, 15.6)):
                reling(B, [(x0, s * w, zz), (x1, s * w, zz)], 1.0)
            for x in (-18., -9., 0., 9.):
                _boot(B, x, s * 8.5, z + 6.0, 3.8)
            for x in range(-28, 28, 5) if st == 0 else ():  # Stützen der Promenade
                stab(B, (x, s * 9.35, z + 5.3), (x, s * 9.0, z + 7.7), .08, .08, 'weiss', 4)
        # Schornstein: kurz und dick, unten schwarz, darüber weiß mit zwei roten Ringen, schwarze Kappe
        e = (24, 12, 7)[st]
        for z0, z1, mat in ((7.9, 10.6, 'schwarz'), (10.6, 11.9, 'weiss'), (11.9, 13.2, 'rot'), (13.2, 14.5, 'weiss'), (14.5, 15.8, 'rot'), (15.8, 17.1, 'weiss'), (17.1, 18.6, 'schwarz')):
            N.dreh([(3.5, z + z0), (3.5, z + z1)], mat, n=e, mitte=(-1., 0.), sx=1.25, zu=False)
        N.flaeche([(-1. + 3.5 * 1.25 * math.cos(math.tau * i / e), 3.5 * math.sin(math.tau * i / e), z + 18.4) for i in range(e)], 'dunkel')
        if st < 2:
            for x, s in ((6., 1), (6., -1), (12., 1), (12., -1), (-8., 1), (-8., -1), (-14., 1), (-14., -1)):  # Lüfter
                N.dreh([(.45, z + 7.9), (.45, z + 10.), (.85, z + 10.3), (.7, z + 11.), (0, z + 11.1)], 'creme', n=7 if st == 0 else 4, mitte=(x, s * 4.6), zu=False)
        for x, h in ((52.5, 25.), (-51., 24.)):  # Masten mit Ladebäumen
            f = d(x)[0]
            stab(B, (x, 0, f), (x, 0, f + h), .55, .22, 'creme', (8, 5, 3)[st])
            if st < 2:
                stab(B, (x, 0, f + h), (x, 0, f + h + 6.), .14, .05, 'creme', 4)
                kasten(B, x - .4, -3.4, f + 13., x + .4, 3.4, f + 13.4, 'creme', '')
                kasten(B, x - 2., -2.8, f, x + 2., 2.8, f + 2.6, 'weiss')
                for v in (-1, 1):
                    stab(B, (x, v * 3., f), (x, v * .3, f + 20.), .05, .05, 'tau', 3)
                    for s in (-1, 1):
                        stab(B, (x + v * 1.4, s * 2., f + 2.7), (x + v * 12., s * 3.4, f + 9.5), .2, .12, 'creme', 5 if st == 0 else 3)
                        stab(B, (x + v * 12., s * 3.4, f + 9.5), (x, s * 3.2, f + 13.2), .03, .03, 'tau', 3)
                        stab(B, (x - v * 5., s * d(x)[1] * .9, f + .9), (x, 0, f + h - 2.), .03, .03, 'tau', 3)
        if st < 2:  # Stage über das Schiff
            stab(B, (52.5, 0, d(52.5)[0] + 24.), (-51., 0, d(-51.)[0] + 23.), .03, .03, 'tau', 3)
            stab(B, (52.5, 0, d(52.5)[0] + 22.), (78.5, 0, 12.8), .03, .03, 'tau', 3)
            stab(B, (-51., 0, d(-51.)[0] + 21.), (-77., 0, 10.6), .03, .03, 'tau', 3)
            kasten(B, -73., -3.4, d(-70.)[0], -66., 3.4, d(-70.)[0] + 2.5, 'weiss')
            for x0, x1 in ((58., 79.),):
                r = [x0 + (x1 - x0) * i / 5 for i in range(6)]
                for s in (-1, 1):
                    reling(B, [(a, s * (d(a)[1] - .1), d(a)[0] + 1.05) for a in r], .9)
        M.stufe(st, N, kaefig=(.05, .3, 1.2)[st])
    w = welt(*HIKAWA)
    M.fertig(*HIKAWA, wikidata='Q1348459', name_lokal='氷川丸', sicht=4500, hoehe=HOCH_HIKAWA, grund=[w(*q) for q in ((-80., -10.4), (52., -10.4), (81., 0.), (52., 10.4), (-80., 10.4))])


# ---------- Chinatown: Osttor Chōyōmon ----------
CHOYO = (35.44401, 139.64788, 219.)


def _tor(M, st):
    """Tor mit zwei blauen Pfosten: zwei Lagen bemalter Balken mit Schnitzwerk, über den Pfosten kleine Dächer, in der Mitte die Namenstafel (leer) unter dem großen Dach. 13,5 m hoch"""
    N = M.netz('choyo%d' % st)
    B, r = 4.3, .42
    for x in (-B, B):
        N.dreh([(.95, UNTEN), (.95, .25), (.8, .45), (.62, .6), (.72, .95), (.60, 1.25)], 'marmor', n=(16, 8, 5)[st], mitte=(x, 0.), zu=False)
        N.dreh([(r, 1.2), (r, 8.3)], 'lack', n=(16, 8, 5)[st], mitte=(x, 0.), zu=False)
        if st < 2:
            for z in (1.35, 5.75):
                N.dreh([(r + .05, z), (r + .05, z + .22)], 'gold', n=(16, 8)[st], mitte=(x, 0.))
        for v in (-1, 1) if st < 2 else ():  # Flügelstücke unter dem Balken
            for s in (-1, 1):
                p = [(x + v * r, s * .1, 5.0), (x + v * (r + .5), s * .1, 5.35), (x + v * (r + 1.5), s * .1, 5.75), (x + v * (r + 1.7), s * .1, 6.05), (x + v * r, s * .1, 6.05)]
                N.flaeche(p if (v > 0) == (s < 0) else p[::-1], 'gruen')
            q = [(x + v * r, 5.0), (x + v * (r + .5), 5.35), (x + v * (r + 1.5), 5.75), (x + v * (r + 1.7), 6.05)]
            for (xa, za), (xb, zb) in zip(q, q[1:]):
                f = [(xa, .1, za), (xb, .1, zb), (xb, -.1, zb), (xa, -.1, za)]
                N.flaeche(f if v > 0 else f[::-1], 'gruen')
    A = B + .95
    for p, q in (((-A, 0.), (A, 0.)), ((A, 0.), (-A, 0.))):
        malbalken(N, p, q, 6.0, .62, st, 0, vor=.26, d=.52, schmal=False, unten=False)
        feld(N, p, q, 6.6, 7.32, 'gruen', vor=.14)
        malbalken(N, p, q, 7.3, .58, st, 1, vor=.24, d=.48, schmal=False, unten=False)
        F, L = rahmen(p, q)
        for k in range(9) if st < 2 else ():  # vergoldetes Schnitzwerk in blauen Feldern
            u = (k - 4) * 1.02
            quaderz(N, F, u - .46, u + .46, .14, .20, 6.66, 7.26, 'gold', 'h' if st == 0 else 'hlrou')
            quaderz(N, F, u - .38, u + .38, .20, .215, 6.73, 7.19, 'blau', 'houlr')
            if st == 0:
                quaderz(N, F, u - .24, u + .24, .215, .27, 6.84, 7.08, 'gold', 'h')
    for z, y in ((6.0, .26), (7.3, .24)):
        N.flaeche([(-A, y, z), (A, y, z), (A, -y, z), (-A, -y, z)], 'gruen')
    for z, y in ((6.62, .26), (7.88, .24)):
        N.flaeche([(-A, -y, z), (A, -y, z), (A, y, z), (-A, y, z)], 'gruen')
    for x in (-A, A):
        for z, h, y in ((6., .62, .26), (6.6, .72, .14), (7.3, .58, .24)):
            quaderz(N, (x, 0, 1 if x > 0 else -1, 0), -y, y, -.02, 0., z, z + h, 'gruen', 'houlr')
    # Namenstafel zwischen kurzen Pfosten
    for x in (-2.35, 2.35):
        N.quader(x - .22, -.24, 7.85, x + .22, .24, 10.3, 'lack', ohne='u')
    for p, q in (((-2.2, 0.), (2.2, 0.)), ((2.2, 0.), (-2.2, 0.))):
        F, _ = rahmen(p, q)
        quaderz(N, F, -2.14, 2.14, .0, .34, 7.92, 10.0, 'gold', 'h')
        quaderz(N, F, -1.72, 1.72, .34, .36, 8.2, 9.72, 'blau', 'houlr')
        if st == 0:
            for u in (-1.93, 1.93):
                for z in (8.1, 8.55, 9., 9.45, 9.85):
                    quaderz(N, F, u - .13, u + .13, .34, .42, z - .13, z + .13, 'gold', 'h')
            for k in range(11):
                for z in (8.05, 9.86):
                    quaderz(N, F, -1.6 + .32 * k - .1, -1.6 + .32 * k + .1, .34, .42, z - .1, z + .1, 'gold', 'h')
    unter = lambda x, a, b, z: N.flaeche([(x - a, b, z), (x + a, b, z), (x + a, -b, z), (x - a, -b, z)], 'gruen')  # Untersicht zwischen den Konsolen
    unter(-B - .15, 1.9, .9, 8.44)
    unter(B + .15, 1.9, .9, 8.44)
    unter(0., 3.55, 1.08, 11.2)
    # Dächer
    fl = lambda h: dict(hb=.22 * h, hh=.34 * h, gb=.17 * h, gh=.16 * h, tier=.17 * h)
    for x in (-B - .15, B + .15):
        G = Gestellt(N, x, 0.)
        dougong(G, 1.35, .34, 7.88, .62, .62, st, sp=.44, nasen=False)
        chinadach(G, st, 2.25, 1.45, 8.42, .92, 'walm', tiere=3, kopf=.5, first=fl(.9), ue=.95, hohl=.3, auf=.48, lauf=1.4, weit=.2, dick=.08)
    malbalken(N, (-2.75, 0.), (2.75, 0.), 10.0, .5, st, 0, vor=.24, d=.48, schmal=False)
    malbalken(N, (2.75, 0.), (-2.75, 0.), 10.0, .5, st, 0, vor=.24, d=.48, schmal=False)
    for x in (-2.75, 2.75):
        quaderz(N, (x, 0, 1 if x > 0 else -1, 0), -.42, .42, -.02, 0., 10., 10.5, 'gruen', 'houlr')
    dougong(N, 2.85, .36, 10.48, .82, .78, st, sp=.46, nasen=False)
    chinadach(N, st, 4.0, 1.85, 11.2, 1.25, 'walm', tiere=5, kopf=.72, first=fl(1.15), ue=1.2, hohl=.34, auf=.72, lauf=1.9, weit=.28, dick=.09)
    return N


def choyo(lib, aus):
    M = MalA('yokohama-choyomon', lib, aus, name='Chōyōmon, Osttor der Chinatown', gross=1., atlas=(1024, 1024, 512))
    chinafarben(M, reihe=.24, glasur=(.055, .085, .075), rot=(.028, .070, .20))
    for st in (0, 1, 2):
        M.stufe(st, _tor(M, st), kaefig=(.04, .15, .5)[st])
    w = welt(*CHOYO)
    M.fertig(*CHOYO, wikidata='Q11517026', name_lokal='朝陽門', sicht=1200, grund=[w(x, y) for x, y in ((-6.2, -1.9), (6.2, -1.9), (6.2, 1.9), (-6.2, 1.9))])


ALLE = {'landmark': landmark, 'mirai': mirai, 'cosmo': cosmo, 'marine': marine, 'renga': renga, 'nippon': nippon, 'hikawa': hikawa, 'choyo': choyo}
if __name__ == '__main__':
    arbeite(ALLE, argumente())
