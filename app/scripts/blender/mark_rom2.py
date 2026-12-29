# Wahrzeichen Rom, zweiter Teil: konstantin (Konstantinsbogen), trajan (Trajanssäule).
# Achsen: x rechts, y vorn (Himmelsrichtung nord), z hoch; 0 = Mitte des Baus auf Pflasterhöhe. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom2.py -- <Texturensammlung> <Ausgabeordner> [konstantin,...]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import Figuren, Reliefs, welt  # noqa: E402
from mark_teile_sued import MalS, Teile, feld, friesband, friesfeld  # noqa: E402


# ---------- Konstantinsbogen: 25,4 x 6,9 m, 21 m hoch, drei Bögen, vier Säulen je Seite, acht Daker auf der Attika ----------
TX, TY = 12.7, 3.45
SU = (-11.2, -4.85, 4.85, 11.2)  # Säulen
ZP, ZK, ZG, ZA, ZO = 4.05, 13.05, 15.45, 16.9, 21.0  # Sockel, Kapitell oben, Gebälk oben, Standbildsockel oben, Attika oben


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def deckel(N, ring, z, mat, unten=False):
    N.flaeche([(x, y, z) for x, y in (ring[::-1] if unten else ring)], mat)


def rund(N, P, u, z, r, v, mat, n):
    N.flaeche([P(u + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n), v) for i in range(n)], mat)


def verkroepft(vor, breit):
    """Umlaufender Ring, der über jeder Säule vorspringt"""
    q = [(-TX, -TY)] + [p for u in SU for p in ((u - breit, -TY), (u - breit, -TY - vor), (u + breit, -TY - vor), (u + breit, -TY))] + [(TX, -TY)]
    return q + [(-x, -y) for x, y in q]


def konstantinform(M, name, st, rel=None):
    B = Teile(M, name, st)
    N = B.N
    mitte, seite = dict(u=TX, b=6.5, h=8.25), dict(b=3.36, h=5.8)  # h bis zum Kämpfer, darüber der Halbkreis
    for a, b, s in (((-TX, -TY), (TX, -TY), 1), ((TX, TY), (-TX, TY), -1)):
        ls = [dict(z=0, bogen='rund', fuell=None, gewaende=None, tief=TY, fein=(12, 6, 4)[st], **q) for q in (dict(seite, u=TX - 7.95), mitte, dict(seite, u=TX + 7.95))]
        N.wand(a, b, 0, ZG, 'stein', ls, tiefe=TY, laibung='stein', plan=M.plan((0, -s, 0)), fein=(12, 6, 4)[st])
        P, L = B.lage(a, b), 2 * TX
        if B.auf:
            for q, d in ((ls[1], .62), (ls[0], .42), (ls[2], .42)):
                r, kz, u = q['b'] / 2, q['h'], q['u']
                B.bogenring(P, u, kz, r, r + d, 0, .14 if q is ls[1] else .1, 'stein', n=(14, 6)[st], innen='stein', aussen=st == 0)
                B.kasten(a, b, u - d * .42, u + d * .42, kz + r - .05, kz + r + d + .28, 0, .42, 'stein')
                for e in (-1, 1):  # Kämpfer, läuft in den Durchgang hinein
                    w = .95 if q is ls[1] else .62
                    x0, x1 = sorted((u + e * (r - .16), u + e * (r + w)))
                    for z0, z1, v in ((kz - .5, kz - .22, .1), (kz - .22, kz, .2)) if st == 0 else ((kz - .5, kz, .18),):
                        B.kasten(a, b, x0, x1, z0, z1, -TY, v, 'stein')
        for u0 in SU:
            u = u0 + TX
            B.kasten(a, b, u - .86, u + .86, .55 if B.auf else 0, ZP - .38, 0, 1.62, 'stein', ohne='uo' if B.auf else 'u')
            if B.auf:
                B.kasten(a, b, u - 1.02, u + 1.02, 0, .55, 0, 1.80, 'stein', ohne='u', fase=.12 if st == 0 else 0)
                B.kasten(a, b, u - 1.0, u + 1.0, ZP - .38, ZP, 0, 1.76, 'stein')
                B.kasten(a, b, u - .5, u + .5, ZP, ZK, 0, .24, 'stein', ohne='uo')
            x, y, _ = P(u, 0, .92)
            mat = 'gelb' if B.auf else 'stein'
            r, zk = .46, ZK - 1.05
            if st == 0:  # Schaft mit 20 Kehlen
                N.quader(x - .66, y - .66, ZP, x + .66, y + .66, ZP + .2, 'stein', ohne='u')
                N.dreh([(.64, ZP + .2), (.66, ZP + .3), (.55, ZP + .42), (.57, ZP + .5), (r, ZP + .6)], 'stein', n=14, mitte=(x, y), zu=False)
                n, zr = 40, ((ZP + .6, 1.), (ZP + 3.4, .985), (zk, .87))
                for (z0, k0), (z1, k1) in zip(zr, zr[1:]):
                    for i in range(n):
                        w0, w1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                        f0, f1 = (1., .9) if i % 2 else (.9, 1.)
                        q = lambda w, f, z: (x + r * f * math.cos(w), y + r * f * math.sin(w), z)
                        N.flaeche([q(w0, f0 * k0, z0), q(w1, f1 * k0, z0), q(w1, f1 * k1, z1), q(w0, f0 * k1, z1)], mat)
            else:
                N.dreh([(.62, ZP), (r, ZP + .5), (r * .87, zk)], mat, n=(0, 8, 5)[st], mitte=(x, y), zu=False)
            if B.auf:  # korinthisches Kapitell: Blattkranz, Kelch, geschweifte Platte
                kap = lambda *p: N.dreh(list(p), 'stein', n=(16, 8)[st], mitte=(x, y), zu=False)
                if st == 0:
                    from mark_rom4 import korinth
                    korinth(B, x, y, zk, r * .87, ZK - zk, 'stein')
                else:
                    kap((r * .87, zk), (r * 1.5, zk + .92))
                    N.quader(x - .70, y - .70, ZK - .14, x + .70, y + .70, ZK, 'stein', ohne='o')
        if st < 2:  # Bildfelder aus glattem Stein ohne Fugen: nur so sieht man die eingebackenen Figuren
            for u in (TX - 7.95, TX + 7.95):
                friesband(N, P, u - 2.5, u + 2.5, 8.52, 9.55, .02, (0 if u < TX else 2) + (s < 0), u * .09)
                for i, m in enumerate((u - 1.32, u + 1.32)):
                    n_ = (20, 10)[st]
                    friesfeld(N, P, [(m + 1.08 * math.cos(2 * math.pi * k / n_), 11.05 + 1.08 * math.sin(2 * math.pi * k / n_)) for k in range(n_)], .06, (i + (u > TX) * 2 + (s < 0)) % 4, 1.75, 10.18, m, .15 + .31 * i + .1 * (u > TX))
            for u, z, r, x1, z1 in ((TX, 8.25, 3.88, 3.98, 12.95), (TX - 7.95, 5.8, 2.11, 2.5, 8.36), (TX + 7.95, 5.8, 2.11, 2.5, 8.36)):
                for e in (-1, 1):  # Zwickel neben den Bögen
                    w = [math.radians(14 + 11.5 * i) for i in range(6)] if u == TX else [math.radians(10 + 12. * i) for i in range(6)]
                    b_ = [(u + e * r * math.cos(t), z + r * math.sin(t)) for t in w]
                    for p, q in zip(b_, b_[1:]):  # schwebende Siegesgöttinnen, Flussgötter: liegend geneigte Figuren
                        g = (3.8, 2.)[u != TX]
                        mi = (u + e * r * .84, z + r * .80)
                        friesfeld(N, P, [(u + e * x1, z1), p, q][::-e], .02, 3 if e > 0 else 1, g, mi[1] - g * .5, mi[0], .385 if e > 0 else .24, e * 52., mi)
            for u in SU:
                friesband(N, P, u + TX - .78, u + TX + .78, .7, 3.55, 1.635, (3, 1, 0, 2)[SU.index(u)], (.32, .30, .52, .28)[SU.index(u)])
            for e in (-1, 1):
                for i, m in enumerate((TX + e * 8.03 - 1.33, TX + e * 8.03 + 1.33)):
                    friesband(N, P, m - 1.1, m + 1.1, 16.98, 19.72, -.18, (i + e + 1 + (s < 0)) % 4, .1 + .37 * i)
        if st == 0:
            for u in (TX - 7.95, TX + 7.95):  # Friesband und zwei Rundbilder über jedem Seitenbogen
                for z0, z1, v in ((8.38, 8.52, .16), (9.55, 9.72, .18), (12.42, 12.58, .16)):
                    B.kasten(a, b, u - 2.55, u + 2.55, z0, z1, 0, v, 'stein')
                if s < 0:
                    N.flaeche([P(u - 2.5, 9.72, .02), P(u + 2.5, 9.72, .02), P(u + 2.5, 12.42, .02), P(u - 2.5, 12.42, .02)], 'porphyr' if u > TX else 'stein')  # Porphyr nur noch im Nordwesten
                for m in (u - 1.32, u + 1.32):
                    B.bogenring(P, m, 11.05, 1.04, 1.24, .0, .17, 'stein', n=20, w0=0, w1=360)
                    if rel:
                        rel.reihe(a, b, m - .72, m + .72, 10.2, 1.55, 4, .2, 1.2)
                if rel:
                    rel.reihe(a, b, u - 2.5, u + 2.5, 8.52, 1.0, 15, .16)
                    for e in (-1, 1):  # Flussgötter in den Zwickeln
                        rel.reihe(a, b, u + e * 1.95 - .3, u + e * 1.95 + .3, 6.55, 1.6, 1, .16, 1.7, 55.)
            if rel:
                for e in (-1, 1):  # Siegesgöttinnen neben dem Hauptbogen
                    rel.reihe(a, b, TX + e * 3.35 - .4, TX + e * 3.35 + .4, 9.7, 2.9, 1, .24, 1.8, 50.)
                for u in SU:
                    rel.reihe(a, b, u + TX - .45, u + TX + .45, .7, 2.75, 1, .16, 1.4)
                    P2 = B.lage(a, b)
                    p, q = P2(u + TX - .86, 0, 1.62)[:2], P2(u + TX + .86, 0, 1.62)[:2]
                    rel.reihe(p, q, .3, 1.42, .7, 2.75, 1, .16, 1.4)
        # Attika: Inschrift, vier Reliefs, Pfeiler hinter den Dakern
        if B.auf:
            for u in SU:
                B.kasten(a, b, u + TX - .92, u + TX + .92, ZG, ZA, -.2, 1.72, 'stein', ohne='u')
                B.kasten(a, b, u + TX - .92, u + TX + .92, ZA, ZO - 1.0, -.2, .32, 'stein', ohne='uo')
            for e in (-1, 1):
                for m in (TX + e * 8.03 - 1.33, TX + e * 8.03 + 1.33):
                    if st == 0:
                        for u0, u1, z0, z1 in ((m - 1.28, m + 1.28, 16.82, 16.98), (m - 1.28, m + 1.28, 19.72, 19.9), (m - 1.28, m - 1.1, 16.98, 19.72), (m + 1.1, m + 1.28, 16.98, 19.72)):
                            B.kasten(a, b, u0, u1, z0, z1, -.2, .14, 'stein')
                    if rel:
                        a_, b_ = (a[0], a[1] + s * .2), (b[0], b[1] + s * .2)  # die Attika steht 20 cm zurück
                        rel.reihe(a_, b_, m - 1.05, m + 1.05, 17.0, 1.75, 5, .34, 1.2)
                        rel.reihe(a_, b_, m - 1.0, m + 1.0, 17.8, 1.75, 4, .22, 1.2)
            B.kasten(a, b, TX - 3.85, TX + 3.85, 16.55, 19.95, -.2, .05, 'stein', ohne='u')
            N.flaeche([P(TX - 3.75, 16.65, .07), P(TX + 3.75, 16.65, .07), P(TX + 3.75, 19.85, .07), P(TX - 3.75, 19.85, .07)], 'tafel', uv=[(0, 0), (1, 0), (1, .427), (0, .427)])
    for a, b in (((TX, -TY), (TX, TY)), ((-TX, TY), (-TX, -TY))):  # Schmalseiten: ein Rundbild, Fries, zwei Reliefs
        N.wand(a, b, 0, ZG, 'stein', plan=M.plan((1 if b[1] > 0 else -1, 0, 0)))
        P = B.lage(a, b)
        if st == 0:
            for z0, z1, v in ((8.38, 8.52, .16), (9.55, 9.72, .18), (ZP - .3, ZP, .2)):
                B.kasten(a, b, .0, 2 * TY, z0, z1, 0, v, 'stein')
            B.kasten(a, b, 0, 2 * TY, 0, .55, 0, .22, 'stein', ohne='u')
            friesfeld(N, P, [(TY + 1.08 * math.cos(2 * math.pi * k / 20), 11.05 + 1.08 * math.sin(2 * math.pi * k / 20)) for k in range(20)], .06, 1, 1.75, 10.18, TY, .6)
            friesband(N, P, .7, 6.2, 8.52, 9.55, .02, 2, .3)
            B.bogenring(P, TY, 11.05, 1.04, 1.26, .0, .17, 'stein', n=20, w0=0, w1=360)
            for u0, u1 in ((0, .75), (2 * TY - .75, 2 * TY)):
                B.kasten(a, b, u0, u1, ZP, ZK, 0, .2, 'stein', ohne='uo')
            if rel:
                rel.reihe(a, b, .7, 6.2, 8.52, 1.0, 15, .16)
                rel.reihe(a, b, TY - .8, TY + .8, 10.2, 1.55, 4, .2, 1.2)
                rel.reihe(a, b, .75, 6.15, 17.0, 2.2, 14, .3, 1.2)
        elif B.auf:
            rund(N, P, TY, 11.05, 1.2, .1, 'stein', 10)
    # Gebälk mit Vorsprüngen über den Säulen
    ring, r = verkroepft(1.62, .74) if B.auf else rechteck(-TX, -TY - 1., TX, TY + 1.), rechteck(-TX, -TY, TX, TY)
    B.profil(ring, [(0, ZK), (.08, ZK + .02), (.08, ZK + .62), (.2, ZK + .70), (.06, ZK + .76), (.06, ZK + 1.36), (.22, ZK + 1.46), (.62, ZK + 1.72), (.66, ZK + 2.0), (.82, ZK + 2.28), (-.25, ZG + .03)] if st == 0 else [(0, ZK), (.08, ZK + 1.36), (.78, ZK + 1.9), (.82, ZK + 2.28), (-.25, ZG + .03)], 'stein')
    if st == 0:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            L = math.dist(a, b)
            k = max(1, int(L / .5))
            for i in range(k):
                u = (i + .5) * L / k
                B.kasten(a, b, u - .12, u + .12, ZK + 1.42, ZK + 1.66, .1, .5, 'stein', ohne='o')
    if B.auf:
        for u in SU:
            for s in (-1, 1):
                k = rechteck(u - .74, min(s * TY, s * (TY + 1.62)), u + .74, max(s * TY, s * (TY + 1.62)))
                deckel(N, k, ZG + .01, 'stein')
                deckel(N, k, ZK, 'stein', True)
    else:
        deckel(N, ring, ZG, 'stein')
        deckel(N, ring, ZK, 'stein', True)
    k = rechteck(-TX + .2, -TY + .2, TX - .2, TY - .2)
    for i in range(4):
        N.wand(k[i], k[(i + 1) % 4], ZG, ZO, 'stein', plan=M.plan([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i]))
    # Kranz der Attika, über den Dakern vorgezogen
    o = verkroepft(.62, .95) if B.auf else r
    B.profil(o, [(-.2, ZO - 1.0), (.05, ZO - .98), (.1, ZO - .62), (.45, ZO - .38), (.5, ZO - .12), (.62, ZO + .05), (-.3, ZO + .15)] if st == 0 else [(-.2, ZO - 1.0), (.55, ZO - .3), (.6, ZO + .05), (-.3, ZO + .15)], 'stein')
    if B.auf:
        for u in SU:
            for s in (-1, 1):
                q = rechteck(u - .95, min(s * (TY - .3), s * (TY + .62)), u + .95, max(s * (TY - .3), s * (TY + .62)))
                deckel(N, q, ZO + .1, 'stein')
                deckel(N, q, ZO - .99, 'stein', True)
    deckel(N, r, ZO + .12, 'dach')
    if B.auf:  # Pflaster im Gitterhof
        N.quader(-TX - 2.2, -TY - 3.6, 0, TX + 2.2, TY + 3.6, .1, 'pflaster', ohne='u')
        if not rel and not name.startswith('fein'):  # der Eisenzaun ringsum, 2,3 m hoch
            g = rechteck(-TX - 2.05, -TY - 3.45, TX + 2.05, TY + 3.45)
            for a, b in zip(g, g[1:] + g[:1]):
                P, L = B.lage(a, b), math.dist(a, b)
                N.flaeche([P(0, .1, 0), P(L, .1, 0), P(L, 2.4, 0), P(0, 2.4, 0)], 'gitter', uv=[(0, 0), (L / 2.3, 0), (L / 2.3, 1), (0, 1)])
    return N


def konstantin(lib, aus):
    LAT, LON, NORD = 41.8897618, 12.4906673, 13.
    M = MalS('arch-of-constantine', lib, aus, name='Arco di Costantino', gross=2., atlas=(2048, 1024, 256))
    M.foto('stein', 'ro_travertin', 6., hell=.44, farbe=(1.34, .98, .70), schmutz=.7, var=.16, streifen=.6, patina=.25, kante=.02, dreck=(.16, .12, .085))
    M.foto('fries', 'ro_fries', 3.9, einfarbig=True, hell=.45, farbe=(1.32, .98, .71), schmutz=.6, var=.14, streifen=.4, kante=0, dreck=(.16, .12, .085))
    M.foto('gelb', 'Rock019', 2.5, einfarbig=True, hell=.40, farbe=(1.32, 1., .62), schmutz=.5, var=.14, streifen=.6, kante=0, dreck=(.16, .12, .08))
    M.farbton('porphyr', (.125, .06, .065), rau=.55, schmutz=.45, var=.2, kante=0)
    M.foto('tafel', 'ro_inschrift', 7.5, hell=.46, farbe=(1.34, .98, .74), schmutz=.3, var=.08, streifen=.4, kante=0, dreck=(.16, .12, .085))
    M.foto('dach', 'Rock019', 3., einfarbig=True, hell=.25, farbe=(1.1, 1., .85), schmutz=.5, var=.15, kante=0)
    M.foto('pflaster', 'large_grey_tiles', 3., hell=.36, farbe=(1.08, 1., .88), schmutz=.4, var=.1, streifen=0)
    M.foto('gitter', 'Metal046B', 1., einfarbig=True, hell=.10, schmutz=.1, streifen=0, kante=0, gitter=(3, .068, .012, .025))
    M.winkel = 55.
    probe, rel = getattr(M, 'probe', False), Reliefs(M, 'relief', tief=.17)
    urbild = None
    for st in (0, 1, 2):
        F = Figuren(M, 'stein', (1500, 260, 0))
        for u in SU:
            for s in (-1, 1):
                F.figur(u, s * (TY + 1.05), ZA, 3.05, 0. if s < 0 else 180.)
        M.stufe(st, [konstantinform(M, 'bogen%d' % st, st), F.netz(st)], quelle=urbild, kaefig=(.2, .3, .8)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q5786', name_lokal='Arco di Costantino', sicht=1800, grund=[w(*p) for p in rechteck(-TX - .3, -TY - .3, TX + .3, TY + .3)], eigen=[[w(*p) for p in rechteck(-TX - 2.2, -TY - 3.6, TX + 2.2, TY + 3.6)]])


# ---------- Trajanssäule: Sockel 5,3 m, Schaft mit 23 Windungen Reliefband, dorisches Kapitell, oben Petrus (35 m ohne Figur) ----------
WIND, Z0, Z1, R0, R1 = 23, 7.0, 33.3, 1.86, 1.62


def trajanform(M, name, st, rel=None):
    B = Teile(M, name, st)
    N = B.N
    s = 2.66
    q = rechteck(-s, -s, s, s)
    B.profil(q, [(.5, 0), (.5, .78), (.36, .84), (.2, 1.08), (.04, 1.2), (0, 1.22), (0, 3.72), (.1, 3.8), (.14, 3.95), (.42, 4.12), (.46, 4.32), (-.1, 4.4), (-.22, 5.05), (-.16, 5.2), (-.16, 5.75), (-.9, 5.76)] if st == 0 else [(.5, 0), (.5, .8), (0, 1.2), (0, 3.8), (.44, 4.15), (.46, 4.32), (-.1, 4.4), (-.18, 5.75), (-.9, 5.76)] if st == 1 else [(.4, 0), (0, 1.2), (0, 3.9), (.45, 4.3), (-.1, 4.4), (-.16, 5.75)], 'stein')
    N.flaeche([(x * .9, y * .9, 5.752) for x, y in q], 'stein')
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        P = B.lage(a, b)
        if st == 0:
            for u0, u1, z0, z1 in ((.12, 2 * s - .12, 1.24, 1.34), (.12, 2 * s - .12, 3.58, 3.68), (.12, .24, 1.34, 3.58), (2 * s - .24, 2 * s - .12, 1.34, 3.58)):
                B.kasten(a, b, u0, u1, z0, z1, 0, .07, 'stein')
            for k in range(2):
                friesband(N, P, .24, 2 * s - .24, 1.34 + 1.12 * k, 2.46 + 1.12 * k, .015, (i + 2 * k) % 4, .37 * k + .2 * i)
            for u0, u1 in ((.35, 1.55), (1.45, 2.65), (2.65, 3.85), (3.75, 4.95)):
                if rel:  # Beutewaffen als dichtes Relief
                    rel.reihe(a, b, u0, u1, 1.36, 2.1, 3, .13, 1.7, 80.)
        if i == 0 and B.auf:  # Tür im Südosten, darüber die Inschrift mit zwei Siegesgöttinnen
            B.kasten(a, b, s - .62, s + .62, 0, 2.35, 0, .56, 'stein', ohne='u')
            N.flaeche([P(s - .42, .5, .58), P(s + .42, .5, .58), P(s + .42, 2.2, .58), P(s - .42, 2.2, .58)], 'dunkel')
            B.kasten(a, b, s - 1.45, s + 1.45, 2.55, 3.55, 0, .12, 'stein')
    n = (28, 14, 8)[st]
    # Lorbeerkranz, Plinthe, Schaft
    N.dreh([(2.1, 5.74), (2.38, 5.84), (2.48, 6.12), (2.38, 6.42), (2.1, 6.52), (2.08, 6.62), (1.93, 6.75), (R0, Z0)] if st == 0 else [(2.2, 5.74), (2.48, 6.12), (2.1, 6.52), (R0, Z0)], 'stein', n=n, mitte=(0, 0), zu=False)
    r = lambda z: R0 + (R1 - R0) * ((z - Z0) / (Z1 - Z0)) ** 1.35
    m = (8, 4, 2)[st]
    zs = [Z0 + (Z1 - Z0) * i / m for i in range(m + 1)]
    w0 = math.radians(45)  # Naht nach Nordosten, weg von der Strecke
    ww = [w0 + 2 * math.pi * i / n for i in range(n + 1)]
    for za, zb in zip(zs, zs[1:]):
        for i in range(n):
            p = [(r(z) * math.cos(w), r(z) * math.sin(w), z) for z, w in ((za, ww[i]), (za, ww[i + 1]), (zb, ww[i + 1]), (zb, ww[i]))]
            v = lambda z, k: ((z - Z0) / (Z1 - Z0) * WIND - k / n) / 4
            N.flaeche(p, 'fries', uv=[(3 * i / n, v(za, i)), (3 * (i + 1) / n, v(za, i + 1)), (3 * (i + 1) / n, v(zb, i + 1)), (3 * i / n, v(zb, i))])
    N.dreh([(R1, Z1), (R1 + .02, 33.42), (R1 + .14, 33.48), (R1 + .14, 33.6), (1.96, 33.8), (2.06, 34.1), (1.98, 34.32)] if st == 0 else [(R1, Z1), (R1 + .1, 33.5), (2.05, 34.32)], 'stein', n=n, mitte=(0, 0), zu=False)
    if st == 0:  # Eierstab
        for i in range(24):
            w = 2 * math.pi * (i + .5) / 24
            N.dreh([(.0, 33.58), (.13, 33.72), (.17, 33.95), (.13, 34.2), (.0, 34.3)], 'stein', n=6, mitte=(1.96 * math.cos(w), 1.96 * math.sin(w)), zu=False)
    N.quader(-2.08, -2.08, 34.28, 2.08, 2.08, 35.05, 'stein')
    if B.auf:
        g = rechteck(-1.98, -1.98, 1.98, 1.98)
        for a, b in zip(g, g[1:] + g[:1]):
            P = B.lage(a, b)
            N.flaeche([P(0, 35.05, 0), P(3.96, 35.05, 0), P(3.96, 36.05, 0), P(0, 36.05, 0)], 'gitter', uv=[(0, 0), (3.96, 0), (3.96, 1), (0, 1)])
    N.dreh([(1.42, 35.05), (1.42, 35.35), (1.3, 35.45), (1.3, 36.3), (1.24, 36.8), (1.02, 37.4), (.74, 37.7), (.7, 37.8), (.8, 37.88), (.8, 38.02), (.5, 38.08)] if st == 0 else [(1.4, 35.05), (1.28, 36.6), (.74, 37.7), (.8, 38.05)], 'stein', n=(16, 8, 5)[st], mitte=(0, 0))
    if st == 2:
        N.dreh([(.45, 37.9), (.5, 40.), (.2, 41.6)], 'bronze', n=5, mitte=(0, 0))
    return N


def trajan(lib, aus):
    LAT, LON, NORD = 41.8958093, 12.4842733, -40.
    M = MalS('trajan-s-column', lib, aus, name='Colonna Traiana', gross=1.5, atlas=(1024, 512, 256))
    ST = dict(hell=.50, farbe=(1.17, 1., .80), schmutz=.7, var=.14, streifen=.6, patina=.3, dreck=(.13, .115, .10))
    M.foto('stein', 'white_stucco_02', 3., einfarbig=True, nk=.8, kante=.02, **ST)
    M.foto('fries', 'ro_fries', 3.9, einfarbig=True, kante=0, **{**ST, 'streifen': .35})
    M.farbton('dunkel', (.03, .027, .024), rau=.95, schmutz=0, kante=0)
    M.farbton('bronze', (.11, .155, .13), rau=.6, schmutz=.5, var=.2, streifen=.4, kante=0)
    M.foto('gitter', 'Metal046B', 1., einfarbig=True, hell=.05, schmutz=.1, streifen=0, kante=0, gitter=(3, .16, .03, .06))
    M.winkel = 50.
    probe, rel = getattr(M, 'probe', False), Reliefs(M, 'relief', tief=.10)
    urbild = None
    for st in (0, 1, 2):
        F = Figuren(M, 'bronze', (2200, 320, 0))
        F.figur(0, 0, 38.05, 3.9, 0.)
        M.stufe(st, [trajanform(M, 'saeule%d' % st, st), F.netz(st)], quelle=urbild, kaefig=(.12, .3, .6)[st])
    w = welt(LAT, LON, NORD)
    M.fertig(LAT, LON, NORD, wikidata='Q192784', name_lokal='Colonna Traiana', sicht=1800, grund=[w(*p) for p in rechteck(-3.3, -3.3, 3.3, 3.3)])


ALLE = {'konstantin': konstantin, 'trajan': trajan}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
