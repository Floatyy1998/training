# Bautypen Place de la Concorde: saeule_rostral (Rostralsäule mit zwei Schiffsschnäbeln und Laternen), stadtpavillon (Wärterhaus mit sitzender Stadtgöttin), rossbaendiger (Pferd von Marly mit Knecht), brunnen_concorde.
# Vorderseite +y, Boden z 0. Feste Plätze: models/typ/stellen/N48E002.json (stellen_concorde.cjs). Scans der Abguss-Sammlung des SMK (CC0): KAS202, KAS250, KAS1133-2, KAS2100.
# Aufruf: blender -b --factory-startup -P typ_concorde.py -- <Sammlung> <Ausgabeordner> [Namen ...]
import math, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_figur import drehung, figur, kopf_an, netzhaut, pferd  # noqa: E402

R = math.radians
STEIN = dict(einfarbig=True, schmutz=.45, var=.1, streifen=.45, patina=.08, dreck=(.13, .12, .10))


def stoffe(M):
    M.foto('stein', 'Rock019', 2.6, hell=.50, farbe=(1.10, 1., .84), kante=.012, streu=True, **STEIN)
    M.foto('quader', 'large_sandstone_blocks_01', 2.4, hell=.47, farbe=(1.12, 1., .80), kante=.02, streu=True, **STEIN)
    M.foto('marmor', 'Rock019', 3.4, nk=.5, hell=.52, farbe=(1.05, 1., .90), rau=1.2, kante=.01, streu=True, **STEIN)
    M.farbton('gruen', (.030, .062, .045), rau=.5, schmutz=.4, var=.22, streifen=.5, kante=.004, dichte=1.6)
    M.farbton('hell', (.115, .175, .125), rau=.6, schmutz=.45, var=.18, streifen=.5, kante=.004, dichte=1.4)
    M.farbton('bronze', (.050, .046, .034), rau=.45, schmutz=.35, var=.2, streifen=.4, kante=.004, dichte=1.8)
    M.farbton('gold', (.58, .37, .085), rau=.36, schmutz=.35, var=.1, streifen=.15, kante=.004, glanz=.85, dichte=1.6)
    M.farbton('glas', (.42, .44, .42), rau=.2, schmutz=.3, var=.1, streifen=.2, kante=0, dichte=.8)


def zweite(M, ob, fn):
    """Kopie eines Scans in neuer Lage"""
    k = ob.copy()
    k.data = ob.data.copy()
    M.sc.collection.objects.link(k)
    return M.forme(k, fn)


def weg(*obs):
    import bpy
    for o in obs:
        bpy.data.objects.remove(o)


# ---------- Rostralsäule ----------
def rostralform(M, name, st):
    N = M.netz(name)
    n = (24, 12, 6)[st]
    u = lambda prof, mat: N.dreh(prof, mat, n=n, zu=False)
    q = lambda b, z0, z1, mat='stein', **k: N.quader(-b, -b, z0, b, b, z1, mat, **k)
    q(1.12, -.4, .34, ohne='u')
    q(.98, .34, .55, ohne='u')
    q(.88, .55, 2.05, ohne='uo')
    q(1.04, 2.05, 2.32, ohne='')
    if st == 0:
        for s, (ax, ay) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):  # dunkle Marmortafel je Seite
            f = [(-.55, .75), (.55, .75), (.55, 1.85), (-.55, 1.85)]
            N.flaeche([((ay * -a if ay else ax * .885), (ax * a if ax else ay * .885), z) for a, z in f], 'bronze')
    if st == 2:
        u([(.62, 2.32), (.46, 2.7), (.44, 5.2), (.40, 9.0)], 'gruen')
        u([(.40, 9.0), (.62, 9.75)], 'gold')
        u([(.36, 9.75), (.52, 10.4), (.10, 11.6), (.0, 11.8)], 'hell')
    else:
        u([(.80, 2.32), (.80, 2.5), (.70, 2.56), (.74, 2.66), (.60, 2.74), (.60, 2.84), (.48, 2.92)] if st == 0 else [(.80, 2.32), (.74, 2.66), (.48, 2.92)], 'gruen')
        u([(.48, 2.92), (.52, 2.96), (.52, 3.06), (.47, 3.1)], 'gold')
        if st == 0:  # unterer Schaft: Schuppen als vorstehende Ringe mit goldenen Nägeln
            z = 3.1
            while z < 4.98:
                u([(.47, z), (.485, z + .03), (.46, z + .17), (.47, z + .19)], 'gruen')
                for i in range(12):
                    a = 2 * math.pi * (i + .5 * (round(z / .19) % 2)) / 12
                    N.quader(.475 * math.cos(a) - .025, .475 * math.sin(a) - .025, z + .06, .475 * math.cos(a) + .025, .475 * math.sin(a) + .025, z + .11, 'gold')
                z += .19
            zu = z
        else:
            u([(.47, 3.1), (.465, 5.0)], 'gruen')
            zu = 5.0
        u([(.47, zu), (.56, zu + .05), (.56, zu + .14), (.50, zu + .18), (.50, zu + .62), (.57, zu + .67), (.57, zu + .76), (.44, zu + .82)], 'gold' if st else 'gruen')
        if st == 0:
            for a in (zu + .06, zu + .68):
                u([(.565, a), (.575, a + .035), (.565, a + .07)], 'gold')
            for i in range(16):  # Blattkranz am Ring
                a = 2 * math.pi * i / 16
                c, s = math.cos(a), math.sin(a)
                N.flaeche([(.505 * c + .06 * s, .505 * s - .06 * c, zu + .2), (.505 * c - .06 * s, .505 * s + .06 * c, zu + .2), (.53 * c, .53 * s, zu + .58)], 'gold')
        # kannelierter oberer Schaft
        z0, z1 = zu + .82, 9.0
        if st == 0:
            k = 16
            for i in range(k):
                for j, (w0, w1, r0, r1) in enumerate(((0., .32, 1., .93), (.32, .68, .93, .93), (.68, 1., .93, 1.))):
                    p = lambda w, r, z, ro: (ro * r * math.cos(2 * math.pi * (i + w) / k), ro * r * math.sin(2 * math.pi * (i + w) / k), z)
                    N.flaeche([p(w0, r0, z0, .43), p(w1, r1, z0, .43), p(w1, r1, z1, .385), p(w0, r0, z1, .385)], 'gruen')
                a = 2 * math.pi * i / k  # goldene Stege im unteren Drittel
                c, s = math.cos(a), math.sin(a)
                N.flaeche([(.436 * c + .02 * s, .436 * s - .02 * c, z0 + .1), (.436 * c - .02 * s, .436 * s + .02 * c, z0 + .1), (.424 * c - .02 * s, .424 * s + .02 * c, z0 + 1.0), (.424 * c + .02 * s, .424 * s - .02 * c, z0 + 1.0)], 'gold')
        else:
            u([(.43, z0), (.385, z1)], 'gruen')
        u([(.36, 9.0), (.45, 9.04), (.45, 9.12), (.40, 9.16)], 'gold')
        u([(.40, 9.16), (.42, 9.4), (.55, 9.62), (.58, 9.72)], 'gold')
        if st == 0:
            for i in range(8):  # Voluten und Blätter des Kapitells
                a = 2 * math.pi * (i + .5) / 8
                c, s = math.cos(a), math.sin(a)
                N.dreh([(.0, 9.46), (.10, 9.5), (.12, 9.6), (.10, 9.7), (.0, 9.74)], 'gold', n=6, mitte=(.58 * c, .58 * s), zu=False)
                N.flaeche([(.41 * c + .12 * s, .41 * s - .12 * c, 9.18), (.41 * c - .12 * s, .41 * s + .12 * c, 9.18), (.56 * c, .56 * s, 9.5)], 'gold')
        N.quader(-.56, -.56, 9.72, .56, .56, 9.86, 'gruen')
        # Zapfen auf der Schale
        u([(.42, 9.86), (.30, 9.98), (.20, 10.1), (.22, 10.16), (.44, 10.34), (.50, 10.5), (.46, 10.56)], 'hell')
        u([(.46, 10.56), (.52, 10.6), (.52, 10.66), (.40, 10.7)], 'gold')
        u([(.40, 10.7), (.44, 10.86), (.34, 11.1), (.20, 11.28), (.09, 11.42), (.05, 11.8), (.0, 11.95)] if st == 0 else [(.40, 10.7), (.44, 10.86), (.20, 11.28), (.05, 11.8), (.0, 11.95)], 'hell')
    # Schiffsschnäbel mit Laternen, links und rechts
    zs = 5.35
    for s in (-1, 1):
        f = lambda pts, mat: N.flaeche(pts if s > 0 else pts[::-1], mat)
        rumpf = [(.44, .30, .10), (.80, .26, .04), (1.08, .13, .10), (1.24, .02, .34)]  # x, halbe Breite, Kiel über zs - .28
        for (x0, b0, k0), (x1, b1, k1) in zip(rumpf, rumpf[1:]):
            for v in (-1, 1):
                p = [(s * x0, v * b0, zs + .30), (s * x0, v * b0 * .25, zs - .28 + k0), (s * x1, v * b1 * .25, zs - .28 + k1), (s * x1, v * b1, zs + .30 + (.10 if x1 > 1.2 else 0))]
                N.flaeche(p if v * s < 0 else p[::-1], 'gruen' if st < 2 else 'gold')
            f([(s * x0, -b0, zs + .30), (s * x1, -b1, zs + .30), (s * x1, b1, zs + .30), (s * x0, b0, zs + .30)], 'gold')
        if st < 2:
            for v in (-1, 1):  # goldene Reling
                for (x0, b0, _), (x1, b1, _) in zip(rumpf, rumpf[1:]):
                    p = [(s * x0, v * (b0 + .015), zs + .22), (s * x1, v * (b1 + .015), zs + .24), (s * x1, v * (b1 + .015), zs + .36), (s * x0, v * (b0 + .015), zs + .34)]
                    N.flaeche(p if v * s < 0 else p[::-1], 'gold')
                    p = [(s * x0, v * (b0 + .015), zs + .34), (s * x1, v * (b1 + .015), zs + .36), (s * x1, v * max(0., b1 - .03), zs + .31), (s * x0, v * (b0 - .03), zs + .30)]
                    N.flaeche(p if v * s < 0 else p[::-1], 'gold')
            N.dreh([(.0, zs + .1), (.10, zs + .2), (.12, zs + .5), (.05, zs + .62), (.0, zs + .66)], 'gold', n=6 if st else 8, mitte=(s * 1.26, 0.), zu=False)
        m = (s * .86, 0.)
        k = (8, 6, 4)[st]
        N.dreh([(.10, zs + .3), (.05, zs + .42), (.05, zs + .62), (.16, zs + .72)], 'gruen', n=k, mitte=m, zu=False)
        N.dreh([(.0, zs + .725), (.17, zs + .74), (.25, zs + 1.24)], 'glas', n=k, mitte=m, zu=False)
        N.dreh([(.27, zs + 1.24), (.29, zs + 1.3), (.20, zs + 1.46), (.09, zs + 1.56), (.09, zs + 1.64), (.0, zs + 1.76)], 'hell', n=k, mitte=m, zu=False)
        if st == 0:
            for i in range(k):
                a = 2 * math.pi * i / k
                c, d = math.cos(a), math.sin(a)
                N.flaeche([(m[0] + .18 * c + .018 * d, .18 * d - .018 * c, zs + .74), (m[0] + .18 * c - .018 * d, .18 * d + .018 * c, zs + .74), (m[0] + .26 * c - .018 * d, .26 * d + .018 * c, zs + 1.24), (m[0] + .26 * c + .018 * d, .26 * d - .018 * c, zs + 1.24)], 'gruen')
    return N


def rostral(lib, aus):
    M = Mal('saeule_rostral', lib, aus, name='Rostralsäule', art='typ', atlas=(1024, 512, 128), gross=.6, glatt=40.)
    stoffe(M)
    fein = M.objekt([rostralform(M, 'fein', 0)], 'urbild')
    for st in (0, 1, 2):
        M.stufe(st, [rostralform(M, 'r%d' % st, st)], quelle=[fein], kaefig=(.02, .06, .14)[st])
    M.fertig(b=2.3, t=2.3, h=11.95, vorn='y', gleich=True)


# ---------- Wärterhaus mit Stadtgöttin ----------
def sitzende(M, kennung, hoch, z, fein=60000):
    """Sitzfigur aus dem Scan, Blick nach +y, Unterkante Platte auf z"""
    ob = M.scan(kennung, fein)
    if kennung == 'kas202':  # Penelope: Knie nach -x, Blick nach vorn unten; 45 Grad gedreht sieht man Gesicht und Gewand
        def f(co, _):
            s, a = hoch / 130., R(-125)
            x, y = (co[:, 0] - 40) * s, (co[:, 1] - 26) * s
            return np.stack([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), co[:, 2] * s + z], 1)
    else:
        def f(co, _):
            s = hoch / 130.
            return np.stack([-(co[:, 0] - 50) * s, -(co[:, 1] - 12) * s, co[:, 2] * s + z], 1)
    return M.forme(ob, f)


def pavillonform(M, name, st):
    from typ_kirchen import Bau
    B = Bau(M, name, st, hoch=.5)
    N = B.N
    bx, by = 2.35, 2.1
    ring = [(-bx, -by), (bx, -by), (bx, by), (-bx, by)]
    tuer = dict(u=bx, z=.1, b=1.15, h=2.6, bogen='recht', fuell='bronze', gewaende='stein', rahmen=.16, tief=.3)
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        B.wand(a, b, 3.55, 'quader', [tuer] if i in (0, 2) and st < 2 else [], z0=-.4, ecke=0., sockel=False)
        if st < 2 and i % 2:  # Rundtafel mit dem Stadtnamen
            P, n = B.lage(a, b), (18, 8)[st]
            f = lambda r, v, j: P(by + r * math.cos(2 * math.pi * j / n), 2.1 + r * 1.15 * math.sin(2 * math.pi * j / n), v)
            for k in range(n):
                N.flaeche([f(.72, 0., k), f(.72, 0., k + 1), f(.66, .12, k + 1), f(.66, .12, k)], 'stein')
                N.flaeche([f(.66, .12, k), f(.66, .12, k + 1), P(by, 2.1, .08)], 'stein')
    if st < 2:
        B.profil(ring, [(0, -.4), (.16, -.4), (.16, .42), (.04, .5)], 'stein', True)
        B.profil(ring, [(0, 3.5), (.08, 3.55), (.10, 3.85), (.34, 4.02), (.40, 4.2), (.40, 4.3), (.0, 4.38)], 'stein', True)
    else:
        B.profil(ring, [(0, 3.5), (.38, 4.1), (.38, 4.3), (0, 4.38)], 'stein', True)
    N.flaeche([(x, y, 4.37) for x, y in ring], 'stein')
    N.quader(-1.75, -1.6, 4.3, 1.75, 1.6, 4.95, 'stein', ohne='u')
    return N


def pavillon(lib, aus):
    M = Mal('stadtpavillon', lib, aus, name='Pavillon mit Stadtgöttin', art='typ', atlas=(1024, 512, 128), gross=1.6, glatt=40.)
    stoffe(M)
    g = sitzende(M, 'kas202', 3.9, 4.9)
    M.material(g, 'stein')
    fein = M.objekt([pavillonform(M, 'fein', 0)], 'urbild')
    for st in (0, 1, 2):
        N = M.netz('g%d' % st)
        N.aus(M.dezimiere(g, (2600, 620, 110)[st], 'g%d' % st), 'stein')
        N.eng = (.03, .07, .2)[st]
        M.stufe(st, [pavillonform(M, 'p%d' % st, st), N], quelle=[fein, g], kaefig=(.03, .08, .25)[st])
    M.fertig(b=5.5, t=5., h=8.8, vorn='y', gleich=True)


# ---------- Pferd von Marly ----------
def steigend():
    """Teile des steigenden Pferdes ohne Kopf: Rumpf und Vorderbeine um die Hüfte gedreht, Hinterbeine eingeknickt, Fels unter dem Bauch"""
    T, _ = pferd(1, .3)
    k = [i for i, t in enumerate(T) if not isinstance(t, tuple)]
    rumpf = T[:k[2]]  # bis vor das Standbein
    hinge, W = np.array([0, -.95, 1.55]), 36.
    D = drehung(('x', W))
    d = lambda p: tuple(D @ (np.array(p) - hinge) + hinge)
    q = lambda t: t if not isinstance(t, tuple) else (t[0], d(t[1]), d(t[2])) + t[3:] if t[0] in 'kz' else (t[0], d(t[1]), t[2], *t[3:], ('x', W))
    aus = [q(t) for t in rumpf]
    for s, (kn, hu) in ((1, ((.55, 1.28), (-.10, .92))), (-1, ((.62, 1.05), (.12, .62)))):  # beide Vorderbeine angezogen
        x, sch = s * .25, np.array(d((s * .25, 1.08, 1.5)))
        knie = (x, sch[1] + kn[0], sch[2] + kn[1] - 1.25)
        huf = (x, knie[1] + hu[0], knie[2] - hu[1] * .62)
        aus += [.09, ('k', tuple(sch), knie, .19, .11), .05, ('e', knie, (.10, .125, .125)), ('k', knie, huf, .072, .062), ('e', huf, (.084, .10, .088)), .02, ('z', huf, (x, huf[1] - .16, huf[2] - .13), .068, .125)]
    for x, dy in ((.27, .0), (-.27, .42)):  # Hinterbeine stark gebeugt
        aus += [.12, ('k', (x, -.98, 1.45), (x * 1.12, -.42 + dy, 1.12), .32, .22), ('k', (x * 1.12, -.42 + dy, 1.12), (x, -1.12 + dy, .78), .21, .10), .05, ('e', (x, -1.2 + dy, .74), (.09, .135, .15)),
                ('k', (x, -1.18 + dy, .70), (x, -.92 + dy, .30), .078, .066), ('e', (x, -.92 + dy, .27), (.088, .105, .09)), ('k', (x, -.90 + dy, .25), (x, -.80 + dy, .12), .070, .078), .02, ('z', (x, -.80 + dy, .14), (x, -.75 + dy, 0), .088, .138)]
    s = [(0, -1.42, 1.92, .11), (0, -1.68, 1.80, .13), (.05, -1.86, 1.52, .16), (.10, -1.90, 1.2, .18), (.12, -1.84, .88, .17), (.13, -1.78, .55, .15), (.12, -1.72, .2, .12)]
    aus += [.22] + [('k', a[:3], b[:3], a[3], b[3]) for a, b in zip(s, s[1:])]
    # Fels und Stamm als Stütze unter dem Bauch
    aus += [.10, ('e', (0, .10, .42), (.42, .62, .52)), ('e', (.12, .30, .95), (.30, .36, .50)), ('e', (-.05, .22, 1.45), (.24, .27, .45)), ('e', (-.1, -.35, .22), (.55, .6, .28)), ('e', (.2, .75, .18), (.6, .5, .24)), .04]
    return aus


def knecht(M):
    """Zeus vom Kap Artemision (KAS2100) als Pferdeknecht: der vordere Arm greift hoch zum Zaumzeug, der Leib lehnt sich zurück; um die Hüfte ein Tuch"""
    ob = M.scan('kas2100', 60000)
    def f(co, _):
        s = 3.05 / 122.
        x, y, z = (co[:, 0] - 62) * s, (co[:, 1] - 15) * s, co[:, 2] * s
        a = R(18) * np.clip(z / 1.2, 0, 1)  # Beine bleiben stehen, der Leib neigt sich vom Pferd weg
        x, z = x * np.cos(a) - np.clip(z - .4, 0, None) * np.sin(a) * .55, z * np.cos(a * .5) + x * np.sin(a)
        b = R(152)  # Arm in Richtung Pferdemaul
        return np.stack([x * math.cos(b) - y * math.sin(b) + 1.05, x * math.sin(b) + y * math.cos(b) + .80, z], 1)
    return M.forme(ob, f), f(np.array([[126., 13., 97.]]), None)[0]


def rossbaendiger(lib, aus):
    M = Mal('rossbaendiger', lib, aus, name='Pferd von Marly', art='typ', atlas=(2048, 1024, 256), gross=.8, glatt=50.)
    stoffe(M)
    k, HS = .80, 3.05
    leib = figur(*netzhaut(steigend(), .03), name='ross')
    kopf = M.scan('kas1133', 60000)
    kopf_an(M, kopf, -14.)
    hinge, D = np.array([0, -.95, 1.55]), drehung(('x', 30.))
    M.forme(kopf, lambda co, _: (co - hinge) @ D.T + hinge + np.array([[0, -.02, .12]]))
    mann, hand = knecht(M)
    maul = np.array([-.12, .92, 2.78])
    mitte = (hand + maul) / 2 - np.array([0, -.05, .12])
    tuch = figur(*netzhaut([.06, ('e', (1.15, .79, 1.46), (.27, .24, .20), ('y', -8)), ('e', (1.36, .56, 1.12), (.13, .20, .44), ('y', -14)), ('e', (1.48, .44, .82), (.09, .18, .42), ('y', -18)), ('e', (1.30, .40, .95), (.10, .10, .42), ('y', -6))], .02), name='tuch')
    zaum = figur(*netzhaut([.02, ('k', tuple(maul), tuple(mitte), .028, .028), ('k', tuple(mitte), tuple(hand), .028, .028)], .012), name='zaum')
    boden = figur(*netzhaut([.08, ('q', (.2, .1, .02), (1.35, 1.95, .10), .04), ('e', (.9, .9, .06), (.6, .6, .14)), ('e', (0, -1., .05), (.6, .6, .16)), ('e', (-.7, .6, .05), (.35, .5, .16))], .04), name='boden')
    ob = M.verschmelze([leib, kopf, mann, tuch, zaum, boden], .02, 1)
    M.forme(ob, lambda co, _: (co - np.array([[.2, .1, 0]])) * k + np.array([[0, 0, HS]]))
    M.material(ob, 'marmor')

    def sockel(name, st):
        N = M.netz(name)
        r = lambda l, mat: [N.flaeche([(sx * bx, sy * by, z) for (sx, sy), bx, by, z in zip(e, (a[0], a[0], b[0], b[0]), (a[1], a[1], b[1], b[1]), (a[2], a[2], b[2], b[2]))], mat)
                            for a, b in zip(l, l[1:]) for e in ([(-1, -1), (1, -1), (1, -1), (-1, -1)], [(1, -1), (1, 1), (1, 1), (1, -1)], [(1, 1), (-1, 1), (-1, 1), (1, 1)], [(-1, 1), (-1, -1), (-1, -1), (-1, 1)])]
        r([(1.42, 1.92, -.4), (1.42, 1.92, .30), (1.32, 1.82, .42), (1.22, 1.72, .5), (1.18, 1.68, 2.55), (1.22, 1.72, 2.6), (1.38, 1.88, 2.8), (1.38, 1.88, HS), (1.0, 1.4, HS + .01)] if st < 2 else [(1.35, 1.85, -.4), (1.18, 1.68, .5), (1.18, 1.68, 2.55), (1.38, 1.88, HS), (1.0, 1.4, HS + .01)], 'stein')
        N.flaeche([(-1., -1.4, HS + .01), (1., -1.4, HS + .01), (1., 1.4, HS + .01), (-1., 1.4, HS + .01)], 'stein')
        return N
    fein = M.objekt([sockel('sockelfein', 0)], 'sockelurbild')
    for st in (0, 1, 2):
        N = M.netz('ross%d' % st)
        N.aus(M.dezimiere(ob, (8200, 1900, 260)[st], 'r%d' % st, (lambda c: c[:, 2] > HS + 1.35, (.62, .6, .5)[st])), 'marmor')
        N.eng = (.025, .06, .16)[st]
        M.stufe(st, [sockel('sockel%d' % st, st), N], quelle=[ob, fein], kaefig=(.03, .07, .2)[st])
    M.fertig(b=2.8, t=3.8, h=HS + 3.7, vorn='y', gleich=True)


# ---------- Brunnen ----------
def brunnenform(M, name, st):
    N = M.netz(name)
    n = (48, 24, 12)[st]
    u = lambda prof, mat, k=n, m=(0., 0.): N.dreh(prof, mat, n=k, mitte=m, zu=False)
    # Steinbecken mit Wasser
    u([(8.95, -.4), (8.95, .16), (8.7, .2), (8.62, .3), (8.62, .85), (8.85, .95), (8.85, 1.12), (8.05, 1.14), (8.05, .5)] if st < 2 else [(8.95, -.4), (8.7, .9), (8.85, 1.12), (8.05, 1.14), (8.05, .5)], 'stein')
    u([(8.1, .72), (.0, .73)], 'wasser')
    if st == 0:
        for i in range(12):  # Pfosten mit Zapfen am Beckenrand
            a = 2 * math.pi * (i + .5) / 12
            c, s = 8.45 * math.cos(a), 8.45 * math.sin(a)
            u([(.48, .2), (.48, 1.2), (.52, 1.24), (.52, 1.34), (.0, 1.36)], 'stein', 8, (c, s))
            u([(.42, 1.36), (.32, 1.46), (.16, 1.54), (.20, 1.7), (.17, 1.92), (.0, 2.05)], 'gruen', 8, (c, s))
    # Sockel, Säulenbündel, untere Schale, Kinderstütze, obere Schale, Krone
    m = (24, 14, 8)[st]
    u([(2.7, .3), (2.7, .95), (2.35, 1.1), (2.2, 1.55), (2.35, 1.72), (1.2, 1.76)], 'gruen', m)
    u([(.78, 1.7), (.66, 1.95), (.60, 3.4), (.82, 3.75), (1.02, 3.95)], 'gruen', m)
    u([(2.42, 1.66), (2.45, 1.74), (2.36, 1.8)], 'gold', m)
    k = (36, 18, 10)[st]
    schale = [(.9, 3.92), (1.5, 4.0), (2.3, 4.28), (2.86, 4.62), (3.02, 4.78)]
    u(schale if st < 2 else [schale[0], schale[2], schale[4]], 'gruen', k)
    u([(3.02, 4.78), (3.14, 4.82), (3.16, 4.92), (3.05, 4.97)], 'gold', k)
    u([(3.05, 4.97), (2.4, 5.1), (1.5, 5.26), (.62, 5.36)], 'gruen', k)
    u([(.72, 5.34), (.5, 5.5), (.42, 5.9), (.44, 6.3), (.62, 6.46), (.8, 6.52)], 'gruen', m)
    u([(.6, 6.5), (1.1, 6.62), (1.44, 6.86), (1.5, 6.92)], 'gruen', m)
    u([(1.5, 6.92), (1.58, 6.95), (1.58, 7.03), (1.5, 7.06)], 'gold', m)
    u([(1.5, 7.06), (.95, 7.2), (.4, 7.28), (.32, 7.5), (.52, 7.72), (.56, 7.9), (.42, 8.0), (.26, 8.06), (.30, 8.24), (.16, 8.5), (.0, 8.62)] if st < 2 else [(1.5, 7.06), (.4, 7.28), (.55, 7.8), (.0, 8.62)], 'gruen', m)
    if st == 0:
        for i in range(24):  # goldene Eierstäbe unter der großen Schale
            a = 2 * math.pi * i / 24
            c, s = math.cos(a), math.sin(a)
            for (r0, z0), (r1, z1) in zip(schale[1:4], schale[2:5]):
                b0, b1 = .035 * r0, .035 * r1
                N.flaeche([(r0 * c + b0 * s, r0 * s - b0 * c, z0 - .035), (r1 * c + b1 * s, r1 * s - b1 * c, z1 - .035), (r1 * c - b1 * s, r1 * s + b1 * c, z1 - .035), (r0 * c - b0 * s, r0 * s + b0 * c, z0 - .035)][::-1], 'gold')
        for i in range(12):
            a = 2 * math.pi * i / 12
            c, s = math.cos(a), math.sin(a)
            N.flaeche([(.63 * c + .05 * s, .63 * s - .05 * c, 2.0), (.63 * c - .05 * s, .63 * s + .05 * c, 2.0), (.615 * c - .05 * s, .615 * s + .05 * c, 3.4), (.615 * c + .05 * s, .615 * s - .05 * c, 3.4)], 'gold')
    for i in range(6):  # Schiffsschnäbel zwischen den Sitzenden
        a = math.pi * (i + .5) / 3
        c, s = math.cos(a), math.sin(a)
        P = lambda r, q, z: (r * c - q * s, r * s + q * c, z)
        b = [(2.2, .5, 1.0), (2.75, .36, .9), (3.25, .05, 1.35)]
        for (r0, b0, z0), (r1, b1, z1) in zip(b, b[1:]):
            N.flaeche([P(r0, -b0, 1.75), P(r0, -b0 * .3, z0), P(r1, -b1 * .3, z1), P(r1, -b1, 1.85)], 'gruen')
            N.flaeche([P(r1, b1, 1.85), P(r1, b1 * .3, z1), P(r0, b0 * .3, z0), P(r0, b0, 1.75)], 'gruen')
            N.flaeche([P(r0, b0 * .3, z0), P(r1, b1 * .3, z1), P(r1, -b1 * .3, z1), P(r0, -b0 * .3, z0)], 'gruen')
            N.flaeche([P(r0, -b0, 1.76), P(r1, -b1, 1.86), P(r1, b1, 1.86), P(r0, b0, 1.76)], 'gold')
    # Wasser: fallende Fäden am Rand beider Schalen, sechs Strahlen aus dem Becken
    if st < 2:
        for r0, r1, z0, z1 in ((3.12, 3.32, 4.93, .74), (1.56, 1.66, 7.02, 5.2)):
            for i in range(k):
                P = lambda r, j, z: (r * math.cos(2 * math.pi * j / k), r * math.sin(2 * math.pi * j / k), z)
                L, q = 2 * math.pi * r0 / k, [P(r0, i, z0), P(r0, i + 1, z0), P((r0 + r1) / 2 + .03, i + 1, (z0 + z1) / 2 + .5), P((r0 + r1) / 2 + .03, i, (z0 + z1) / 2 + .5), P(r1, i + 1, z1), P(r1, i, z1)]
                for f, v in (([q[3], q[2], q[1], q[0]], (.5, 1.)), ([q[5], q[4], q[2], q[3]], (0., .5))):
                    uv = [(i * L, v[0]), ((i + 1) * L, v[0]), ((i + 1) * L, v[1]), (i * L, v[1])]
                    N.flaeche(f, 'faden', uv=uv)
                    N.flaeche(f[::-1], 'faden', uv=uv[::-1])
        for i in range(6):
            a = math.pi * i / 3 + math.pi / 6
            c, s, p = math.cos(a), math.sin(a), []
            for t in range(9):  # Wurfparabel vom Fisch zur unteren Schale
                w = t / 8
                p.append((5.5 - 2.7 * w, 2.0 + 7.6 * w - 4.6 * w * w, .035 + .05 * w))
            for (r0, z0, d0), (r1, z1, d1) in zip(p, p[1:]):
                for j in range(5):
                    e = lambda r, z, d, j: ((r + d * math.cos(2 * math.pi * j / 5) * .7) * c - d * math.sin(2 * math.pi * j / 5) * s, (r + d * math.cos(2 * math.pi * j / 5) * .7) * s + d * math.sin(2 * math.pi * j / 5) * c, z + d * math.cos(2 * math.pi * j / 5) * .7)
                    N.flaeche([e(r0, z0, d0, j + 1), e(r1, z1, d1, j + 1), e(r1, z1, d1, j), e(r0, z0, d0, j)], 'gischt')
    return N


def brunnen(lib, aus):
    M = Mal('brunnen_concorde', lib, aus, name='Brunnen der Place de la Concorde', art='typ', atlas=(2048, 1024, 256), gross=1.2, glatt=40.)
    stoffe(M)
    M.farbton('wasser', (.045, .075, .070), rau=.10, schmutz=0., var=.12, streifen=0, kante=0, glanz=.4, dichte=.4)
    M.farbton('gischt', (.80, .84, .86), rau=.4, schmutz=0., var=.05, streifen=0, kante=0, dichte=.4)
    M.foto('faden', 'Rock019', 1., einfarbig=True, hell=.80, farbe=(.98, 1., 1.02), schmutz=0., streifen=0., kante=0, gitter=(3, .15, .028, 0.))
    maenner, frauen = sitzende(M, 'kas250', 2.75, 1.62, 40000), sitzende(M, 'kas202', 2.75, 1.62, 40000)
    alle = []
    for i in range(6):  # sechs Sitzende mit dem Rücken zur Säule, Männer und Frauen im Wechsel
        a = R(60 * i - 90)
        alle.append(zweite(M, frauen if i % 2 else maenner, lambda co, _, a=a: np.stack([co[:, 0] * math.cos(a) - (co[:, 1] + 1.55) * math.sin(a), co[:, 0] * math.sin(a) + (co[:, 1] + 1.55) * math.cos(a), co[:, 2]], 1)))
    weg(maenner, frauen)
    triton = M.scan('kas2100', 30000)
    M.schneide(triton, (0, 0, 52), (0, 0, 1))
    for i in range(6):  # Tritonen im Becken, ab der Hüfte über dem Wasser, mit einem Fisch im Arm
        a = R(60 * i - 60)
        def f(co, _, a=a):
            s = 2.2 / 122.
            x, y, z = (co[:, 0] - 62) * s, (co[:, 1] - 15) * s, (co[:, 2] - 54) * s + .72
            b = np.abs(x) - .30  # Arme nach vorn biegen, sie halten den Fisch
            w = np.clip(b, 0, None) * 1.9
            x2, y2 = np.where(b > 0, np.sign(x) * (.30 + np.sin(np.minimum(w, 1.6)) / 1.9), x), np.where(b > 0, y + (1 - np.cos(np.minimum(w, 1.6))) / 1.9 * -1.0 - np.clip(w - 1.6, 0, None) / 1.9, y)
            z = z - np.clip(b, 0, None) * .45
            p, q = -x2, -(y2) - 5.75  # Blick zur Mitte
            return np.stack([p * math.cos(a) - q * math.sin(a), p * math.sin(a) + q * math.cos(a), z], 1)
        alle.append(zweite(M, triton, f))
        fisch = figur(*netzhaut([.05, ('k', (0, -5.30, 1.22), (0, -5.40, 1.66), .115, .09), ('e', (0, -5.46, 1.84), (.10, .13, .11)), ('k', (0, -5.3, 1.2), (.1, -5.42, .85), .10, .03), ('e', (.1, -5.42, .85), (.20, .05, .09))], .03), name='fisch')
        alle.append(M.forme(fisch, lambda co, _, a=a: np.stack([co[:, 0] * math.cos(a) - co[:, 1] * math.sin(a), co[:, 0] * math.sin(a) + co[:, 1] * math.cos(a), co[:, 2]], 1)))
    weg(triton)
    stoff = ['gold' if n > 5 and (n - 6) % 2 else 'bronze' if n % 2 == 0 else 'gruen' for n in range(len(alle))]
    for ob, m in zip(alle, stoff):
        M.material(ob, m)
    fein = M.objekt([brunnenform(M, 'fein', 0)], 'urbild')
    for st in (0, 1, 2):
        N = M.netz('f%d' % st)
        for n, (ob, m) in enumerate(zip(alle, stoff)):
            N.aus(M.dezimiere(ob, ((1150, 280, 60) if n < 6 else (120, 40, 12) if m == 'gold' else (620, 150, 36))[st], 'f%d_%d' % (st, n)), m)
        N.eng = (.03, .07, .2)[st]
        M.stufe(st, [brunnenform(M, 'b%d' % st, st), N], quelle=[fein, *alle], kaefig=(.03, .08, .25)[st])
    M.fertig(b=17.9, t=17.9, h=8.6, vorn='y', gleich=True)


ALLE = {'saeule_rostral': rostral, 'stadtpavillon': pavillon, 'rossbaendiger': rossbaendiger, 'brunnen_concorde': brunnen}

if __name__ == '__main__':
    a = argumente()
    for w_ in a[2:] or ALLE:
        ALLE[w_](a[0], a[1])
