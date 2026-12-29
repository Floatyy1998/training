# Bauteile chinesischer Palastbauten für die Wahrzeichen (mark_china_*.py), aufbauend auf mark_teile_asien.py: gelb glasierte Dächer mit Firstdrachen und Firsttieren,
# Dougong-Kränze, bemalte Balken, Fensterwände, geböschte Torsockel mit Durchfahrten, Marmorgeländer, mehrstufige Terrassen. Eigene Kacheln aus scratchpad mark/asien/tex_china.mjs (CC0).
# Achsen: First entlang x, Schauseite (Süden) nach -y, z oben, Meter. Seiten eines Rechtecks: 0 vorn, 1 rechts, 2 hinten, 3 links. st: 0 nah, 1 mittel, 2 fern
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import R  # noqa: E402
from mark_teile_asien import SEITEN, UNTEN, Dach, bildfeld, feld, kanten, lackalter, quaderz, rahmen, ring, saeule  # noqa: E402

Z = lambda px: 1 - px / 2048  # Bildzeile (von oben) -> v der Kachel
BALKEN = ((Z(352), Z(0)), (Z(704), Z(352)))  # He-xi-Malerei, Blau und Grün vertauscht
SCHMAL, KONSOLEN = (Z(832), Z(704)), (Z(1344), Z(832))
FELDER = dict(nagel=(0, .25), gitter=(.25, .5), kopfband=(.5, .75), relief=(.75, 1.))  # vier Felder nebeneinander, Zeilen 1504-2048
TUEREN, OBER, BRUEST = (Z(1400), Z(0)), (Z(1720), Z(1400)), (Z(2048), Z(1720))


def chinafarben(M, mauer=(.40, .080, .058), rot=(.36, .036, .020), reihe=.36, glasur=(.44, .203, .070), marmor=(.60, .57, .52)):
    """Grundausstattung der Pekinger Bauten: gelbe Glasur, roter Lack, blaugrüne Traufe, roter Putz, weißer Marmor"""
    def ton(c):
        s = sum(a * b for a, b in zip(c, (.2126, .7152, .0722)))
        return dict(hell=s, farbe=tuple(x / s for x in c))
    lack = dict(einfarbig=True, schmutz=.22, var=.07, streifen=.10, patina=0., kante=.006, dreck=(.10, .02, .012), relief=.4)
    glas = dict(einfarbig=True, schmutz=.30, var=.12, patina=0., kante=0, dreck=(.09, .055, .03))
    M.foto('ziegel', 'asien_glasur', reihe * 4, streifen=.25, dichte=.5, rau=.75, **ton(glasur), **glas)
    M.foto('first', 'asien_chinafirst', 1.12, streifen=.2, dichte=.7, rau=.75, **ton(glasur), **glas)
    M.farbton('rand', tuple(c * .92 for c in glasur), rau=.45, schmutz=.3, var=.14, streifen=.1, kante=.004, dichte=1., dreck=(.09, .055, .03))
    M.foto('lack', 'PaintedWood009C', 1.6, nk=.35, rau=.75, mehr=lackalter(rot), **ton(rot), **lack)
    M.foto('sparren', 'asien_chinasparren', 1.28, dichte=.35, schmutz=.1, var=.05, streifen=0, kante=0)
    M.foto('koepfe', 'asien_chinakopf', 1.28, dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    M.farbton('rot', tuple(c * .80 for c in rot), rau=.8, schmutz=.2, var=.07, streifen=.08, kante=.004, dichte=.8, dreck=(.08, .02, .012))
    M.farbton('gruen', (.012, .085, .068), rau=.7, schmutz=.3, var=.10, streifen=.05, kante=0, dichte=.6)
    M.farbton('blau', (.020, .055, .205), rau=.7, schmutz=.3, var=.10, streifen=.05, kante=0, dichte=.6)
    M.farbton('gold', (.72, .47, .12), rau=.35, schmutz=.35, var=.08, streifen=0, kante=.004, dichte=1.6)
    M.farbton('dunkel', (.026, .013, .011), rau=.9, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25)
    M.foto('mauer', 'asien_putz', 2.2, einfarbig=True, rau=.95, schmutz=.22, var=.09, streifen=.22, patina=0, kante=.01, dichte=.45, nk=.6, dreck=(.13, .035, .03), **ton(mauer))
    M.foto('marmor', 'Granite002B', 1.8, einfarbig=True, schmutz=.45, var=.11, streifen=.25, kante=.012, nk=.35, dichte=.7, dreck=(.20, .18, .15), **ton(marmor))
    M.foto('china', 'asien_china', 1., rau=.75, bild=True, schmutz=.10, var=.04, streifen=.04, patina=0, kante=0, dichte=.5)
    M.foto('tuer', 'asien_chinatuer', 1., rau=.65, bild=True, schmutz=.10, var=.04, streifen=.04, patina=0, kante=0, dichte=.5)


# ---------- Wächterlöwe ----------
def wachloewe(N, x, y, z, h, st, vorn=-1, ball=True, mat='bronze'):
    """Sitzender Wächterlöwe mit Lockenmähne, Halsband und Schelle, h hoch, schaut nach -y (vorn = -1) oder +y. ball: das Männchen hat die rechte Tatze auf dem Ball, sonst liegt ein Junges unter der linken"""
    from mark_figuren_asien import haut_netz
    s = 1 if ball else -1
    K = [.04, ('e', (0, -.12, .35), (.20, .26, .26)), ('e', (0, .05, .46), (.205, .19, .25)), ('e', (0, .15, .47), (.15, .12, .17)), ('e', (0, .02, .80), (.20, .19, .19)), ('k', (0, -.02, .50), (0, .0, .74), .19, .17),
         .025, ('e', (.16, -.17, .20), (.11, .20, .18)), ('e', (-.16, -.17, .20), (.11, .20, .18)), ('k', (.20, -.10, .06), (.22, .07, .055), .065, .055), ('k', (-.20, -.10, .06), (-.22, .07, .055), .065, .055),
         ('k', (-s * .14, .14, .50), (-s * .15, .20, .07), .09, .068), ('e', (-s * .15, .27, .045), (.078, .10, .045)), ('k', (s * .14, .14, .50), (s * .16, .25, .24), .09, .066), ('e', (s * .16, .31, .215), (.075, .095, .042)),
         .012, ('e', (0, .22, .775), (.125, .125, .062)), ('e', (0, .20, .655), (.105, .115, .034)), ('k', (-.035, .335, .815), (.035, .335, .815), .032, .032), ('k', (-.11, .20, .885), (.11, .20, .885), .038, .038),
         ('e', (.075, .225, .850), (.034, .03, .03)), ('e', (-.075, .225, .850), (.034, .03, .03)), ('e', (.185, .08, .905), (.03, .055, .05)), ('e', (-.185, .08, .905), (.03, .055, .05)),
         ('k', (0, -.36, .10), (0, -.37, .40), .05, .085), ('e', (0, -.36, .50), (.09, .06, .10)), ('r', (0, .045, .555), (0, -.40, 1.), .205, .030), ('e', (0, .285, .465), (.045, .04, .05))]
    if ball:
        K += [('e', (.165, .315, .10), (.115, .115, .10))]
    else:
        K += [('e', (-.17, .30, .09), (.075, .14, .075)), ('e', (-.17, .42, .135), (.055, .055, .055))]
    if st == 0:  # Locken in Reihen um Kopf und Nacken
        for hoch, n, r in ((-.78, 9, .050), (-.36, 8, .054), (.04, 9, .056), (.44, 7, .054), (.86, 4, .050)):
            for i in range(n):
                w = math.radians(-205 + 230 * (i + .5) / n)
                c = math.cos(max(hoch, -.45)) * .215
                K.append(('e', (c * math.cos(w), .0 + c * math.sin(w), .80 + math.sin(hoch) * .20), (r, r, r)))
    ab = N.marke()
    haut_netz(N, K, (.040, .062, .10)[st], .02, mat)
    N.strecke(h, h, h, ab=ab)
    N.drehe(0. if vorn > 0 else 180., ab=ab)
    N.schiebe(x, y, z, ab=ab)


# ---------- Dach ----------
CHIWEN = [(-.20, -.05), (.30, -.05), (.32, .13), (.46, .17), (.50, .28), (.40, .33), (.37, .42), (.25, .47), (.24, .60), (.26, .74), (.17, .88), (.02, .97), (-.14, .95), (-.24, .84), (-.23, .73),
          (-.14, .69), (-.16, .60), (-.27, .52), (-.32, .38), (-.30, .16)]


def chiwen(N, p, v, h, st, mat='rand'):
    """Firstdrache am Ende des Hauptfirsts: beißt in den First, der Schwanz rollt sich auf, im Rücken steckt der Schwertgriff. p: Fußpunkt, v: Richtung nach außen (+1, -1 entlang x)"""
    P = lambda u, q, z: (p[0] - v * u * h, p[1] + q * h, p[2] + z * h)  # u zeigt zur Dachmitte
    um = CHIWEN if st == 0 else [CHIWEN[i] for i in (0, 1, 4, 7, 10, 12, 14, 18)]
    d = .115
    F = lambda q: N.flaeche(q if v < 0 else q[::-1], mat)
    c = (sum(u for u, _ in um) / len(um), sum(z for _, z in um) / len(um))
    innen = [(c[0] + (u - c[0]) * .74, c[1] + (z - c[1]) * .80) for u, z in um]
    for s in (-1, 1):
        G = (lambda q: F(q)) if s < 0 else (lambda q: F(q[::-1]))
        rand, dach = [P(u, s * d, z) for u, z in um], [P(u, s * d * 1.7, z) for u, z in innen]
        if st == 0:
            for i in range(len(um)):
                j = (i + 1) % len(um)
                G([rand[i], rand[j], dach[j], dach[i]])
            G(dach)
        else:
            G(rand)
    for i in range(1, len(um)):
        j = (i + 1) % len(um)
        F([P(um[j][0], -d, um[j][1]), P(um[i][0], -d, um[i][1]), P(um[i][0], d, um[i][1]), P(um[j][0], d, um[j][1])])
    if st == 0:  # Schwertgriff mit Fächer, kleines Tier im Nacken
        N.quader(p[0] - .06 * h, p[1] - .05 * h, p[2] + .93 * h, p[0] + .06 * h, p[1] + .05 * h, p[2] + 1.14 * h, mat, ohne='u')
        a = sorted((p[0] + v * .28 * h, p[0] + v * .46 * h))
        N.quader(a[0], p[1] - .05 * h, p[2] + .40 * h, a[1], p[1] + .05 * h, p[2] + .60 * h, mat, ohne='')


SITZT = [(-.42, 0), (.42, 0), (.40, .34), (.30, .52), (.42, .66), (.40, .86), (.16, 1.), (-.02, .86), (-.10, .60), (-.36, .40)]  # sitzendes Firsttier von der Seite, schaut nach +


def firsttier(N, p, dx, dy, h, st, mat='rand', b=.20, form=SITZT):
    """Kleines sitzendes Tier auf dem Grat, schaut nach (dx, dy)"""
    um = form if st == 0 else [(-.4, 0), (.4, 0), (.42, .7), (.1, 1.)]
    P = lambda u, q, z: (p[0] + dx * u * h * .7 - dy * q, p[1] + dy * u * h * .7 + dx * q, p[2] + z * h)
    b *= h
    N.flaeche([P(u, -b, z) for u, z in um], mat)
    N.flaeche([P(u, b, z) for u, z in um][::-1], mat)
    for i in range(1, len(um)):
        j = (i + 1) % len(um)
        N.flaeche([P(um[j][0], -b, um[j][1]), P(um[i][0], -b, um[i][1]), P(um[i][0], b, um[i][1]), P(um[j][0], b, um[j][1])], mat)


def _tiere(D, seite, d0, d1, zahl, h, dz):
    """Reihe der Firsttiere auf dem Eckgrat zwischen den Tiefen d0 (oben) und d1 (Ecke), vorn der Unsterbliche auf dem Huhn"""
    nx, ny = SEITEN[seite]
    dx, dy = (nx - ny) * .7071, (ny + nx) * .7071
    n = zahl if D.st == 0 else max(3, zahl // 2)
    for i in range(n + 1):
        t = i / n
        d = d0 + (d1 - d0) * t
        x, y, z = D._ecke(seite, d)
        firsttier(D.N, (x, y, z + dz), dx, dy, h * (1.15 if i == n else 1.), D.st)


def chinafirste(D, hb=.55, hh=1.0, gb=.36, gh=.42, kopf=2.6, zahl=7, tier=.42, wulst=True):
    """Firste eines Palastdachs: hoher Hauptfirst mit zwei Firstdrachen, abfallende Grate mit sitzendem Tierkopf, davor die Reihe der Firsttiere.
    kopf: Höhe der Drachen, zahl: Tiere je Grat, tier: ihre Höhe. Beim umlaufenden unteren Dach statt des Hauptfirsts ein Wandfirst mit Eckköpfen"""
    st, N = D.st, D.N
    n = (6, 4, 1)[st]
    if D.art in ('irimoya', 'walm'):
        W = D.breit(0, D.D)
        z = D.P(0, 0., D.D, .02)[2]
        tief = .06 + hb / 2 * D.hoch / D.D * (1 + D.hohl)
        D.grat([(-W, 0., z), (0., 0., z), (W, 0., z)] if st < 2 else [(-W, 0., z), (W, 0., z)], hb, hh, tief=tief)
        for v in (-1, 1):
            chiwen(N, (v * (W - .10 * kopf), 0., z - .05), v, kopf, st)
    if D.art == 'irimoya':
        for seite in (0, 2):
            nx, ny = SEITEN[seite]
            for v in (-1, 1):
                q = v * (D.breit(0, D.D) - .62)
                unten = D.dg * .80
                k = (6, 3, 1)[st]
                pf = [D.P(seite, q, D.D - .15 - (D.D - .15 - unten) * i / k) for i in range(k + 1)]
                e = D.grat(pf, gb, gh)[-1]
                if st < 2:
                    firsttier(N, (e[0], e[1], e[2] + gh * .8), nx, ny, tier * 2.0, st)
    oben = {'irimoya': D.dg - .1, 'walm': D.D - .1}.get(D.art, D.D - .1)
    knick = min(oben * .62, D.ue * .95)  # hier sitzt der große Tierkopf, darunter die Reihe der kleinen
    k = (7 if D.art == 'walm' else 3, 3 if D.art == 'walm' else 2, 1)[st]
    for seite in range(4):
        nx, ny = SEITEN[seite]
        dx, dy = (nx - ny) * .7071, (ny + nx) * .7071
        if st == 2:
            D.grat([D._ecke(seite, oben), D._ecke(seite, oben * .5), D._ecke(seite, .1)], gb, gh * .8)
            continue
        pf = [D._ecke(seite, oben + (knick - oben) * i / k) for i in range(k + 1)]
        e = D.grat(pf, gb, gh)[-1]
        firsttier(N, (e[0], e[1], e[2] + gh * .7), dx, dy, tier * 2.1, st)
        m = 4 if st == 0 else 2
        D.grat([D._ecke(seite, knick + (.10 - knick) * i / m) for i in range(m + 1)], gb * .8, gh * .42)
        _tiere(D, seite, knick * .80, .16, zahl, tier, gh * .42 + gb * .18)
    if D.art == 'rock' and wulst:  # Wandfirst am oberen Rand des unteren Dachs
        a = [D._ecke(s, D.D - .05) for s in range(4)]  # Ecken rechts der Seiten 0, 1, 2, 3
        z = a[0][2]
        for s in range(4):
            p, q = a[s - 1], a[s]
            D.grat([(p[0], p[1], z), (q[0], q[1], z)], gb * 1.1, gh * 1.2)
        if st < 2:
            for s in range(4):
                nx, ny = SEITEN[s]
                firsttier(N, (a[s][0], a[s][1], z), (nx - ny) * .7071, (ny + nx) * .7071, gh * 3.2, st, b=.26)


def chinadach(N, st, A, B, z0, hoch, art, maru=True, tiere=7, kopf=2.6, first=None, relief=True, **kw):
    """Fertiges Palastdach: Haut, Traufe mit zwei Sparrenlagen, Firste, beim Fußwalmdach rote Giebelbretter und goldenes Giebelrelief"""
    D = Dach(N, st, A, B, z0, hoch, art, **kw)
    D.decke()
    D.traufe(leiste='rot', koepfe='gold', holz='gruen', unter='rot', spitze='gruen', echt=(), rund=maru)
    chinafirste(D, **{'kopf': kopf, 'zahl': tiere, **(first or {})})
    if art == 'irimoya':
        D.giebel(feld='mauer', holz='rot', brett=.95, zier=None, unter='rot')
        if relief and st < 2:  # goldene Bänder im Giebelfeld
            x, zb = D.giebelfeld
            zt = lambda y: D.P(0, x, D.B - abs(y), -.2)[2] - 1.15
            for v in (-1, 1):
                b = D.B - D.dg - D.ein - .7
                k = 5
                for i in range(-k, k):
                    y0, y1 = b * i / k, b * (i + 1) / k
                    z0_, u0, u1 = zb + .55, .75 + (i + k) / (2 * k) * .25, .75 + (i + 1 + k) / (2 * k) * .25
                    ze = lambda y: max(z0_ + .02, zt(y))
                    vv = lambda z: Z(2048) + (z - z0_) / max(.1, zt(0) - z0_) * (Z(1504) - Z(2048))
                    p = [(v * (x + .13), y, z) for y, z in ((y0, z0_), (y1, z0_), (y1, ze(y1)), (y0, ze(y0)))]
                    uv = [(u0, vv(p[0][2])), (u1, vv(p[1][2])), (u1, vv(p[2][2])), (u0, vv(p[3][2]))]
                    N.flaeche(p if v > 0 else p[::-1], 'china', uv=uv if v > 0 else uv[::-1])
    return D


# ---------- Tragwerk ----------
def dougong(N, X, Y, z, h, aus, st, sp=.72, nasen=True):
    """Kranz aus Konsolen über dem Rechteck X x Y (halbe Maße) von z bis z + h, kragt um aus vor: vier gemalte Stufen, ganz nah stecken dazwischen die schrägen Nasen"""
    k = 4 if st == 0 else 2 if st == 1 else 1
    v0, v1 = KONSOLEN
    for s, (a, b) in enumerate(kanten(ring(X, Y))):
        F, L = rahmen(a, b)
        x, y, nx, ny = F
        P = lambda u, v, zz: (x - ny * u + nx * v, y + nx * u + ny * v, zz)
        m = max(2, round(L / sp / 2) * 2)
        pv, pu = N.mal.pl((nx, ny, 0), 'dou%d' % s), N.mal.pl((0, 0, -1), 'dou%d' % s)
        for i in range(k):
            o, o_ = aus * (i + .45) / k, aus * (i - .55) / k if i else 0.
            H0, H1 = L / 2 + o, L / 2 + o
            z0, z1 = z + h * i / k, z + h * (i + 1) / k
            # lange Seiten in Stücken, damit die Kachel (16 Konsolen breit) sauber weiterläuft
            u0 = -m / 2 * (1 + 2 * o / L)
            N.flaeche([P(-H0, o, z0), P(H0, o, z0), P(H1, o, z1), P(-H1, o, z1)], 'china', plan=pv,
                      uv=[(u0 / 16, v0 + (v1 - v0) * i / k), (-u0 / 16, v0 + (v1 - v0) * i / k), (-u0 / 16, v0 + (v1 - v0) * (i + 1) / k), (u0 / 16, v0 + (v1 - v0) * (i + 1) / k)])
            N.flaeche([P(-L / 2 - o_, o_, z0), P(L / 2 + o_, o_, z0), P(H0, o, z0), P(-H0, o, z0)], 'gruen', plan=pu)
        if st == 0 and nasen:
            pq = [N.mal.pl((-ny * q, nx * q, 0), 'nase') for q in (-1, 1)]
            pf, pb = N.mal.pl((nx, ny, 0), 'nase'), N.mal.pl((0, 0, -1), 'nase')
            for j in range(m):
                u, mat = -L / 2 + L * (j + .5) / m, ('blau', 'gruen')[j % 2]
                for i in (1, 3):
                    o = aus * (i + .45) / k
                    z0 = z + h * (i + .02) / k
                    q = [P(u + s_ * .055, v, zz) for v, zz in ((o - .02, z0 + .16), (o - .02, z0 + .02), (o + aus * .30, z0 - .10), (o + aus * .30, z0 + .02)) for s_ in (-1, 1)]
                    N.flaeche([q[4], q[5], q[7], q[6]], 'gold' if i == 3 else mat, plan=pf)
                    N.flaeche([q[2], q[3], q[5], q[4]], mat, plan=pb)
                    N.flaeche([q[0], q[2], q[4], q[6]], mat, plan=pq[0])
                    N.flaeche([q[3], q[1], q[7], q[5]], mat, plan=pq[1])


def malbalken(N, a, b, z, h, st, um=0, vor=0., d=.35, schmal=True, unten=True):
    """Bemalter Doppelbalken von a nach b: großer Balken, schmales Brett, darüber der kleinere Balken; die Malerei liegt je Feld einmal über der ganzen Länge"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, zz: (x - ny * u + nx * v, y + nx * u + ny * v, zz)
    lage = ((0., .50, BALKEN[um], 0.), (.50, .62, SCHMAL, -.05), (.62, 1., BALKEN[1 - um], 0.)) if schmal else ((0., 1., BALKEN[um], 0.),)
    for z0, z1, (v0, v1), t in lage:
        w = L / 1.05 / 6 if v1 - v0 < .1 else 1.
        N.flaeche([P(-L / 2, vor + t, z + h * z0), P(L / 2, vor + t, z + h * z0), P(L / 2, vor + t, z + h * z1), P(-L / 2, vor + t, z + h * z1)], 'china', uv=[(0, v0), (w, v0), (w, v1), (0, v1)], plan=N.mal.plan((nx, ny, 0)))
    if unten and st < 2:
        N.flaeche([P(-L / 2, vor - d, z), P(L / 2, vor - d, z), P(L / 2, vor, z), P(-L / 2, vor, z)], 'gruen')
        N.flaeche([P(L / 2, vor - d, z), P(-L / 2, vor - d, z), P(-L / 2, vor - d, z + h), P(L / 2, vor - d, z + h)], 'gruen')


def tuerfeld(N, a, b, z0, z1, st, art='tuer', vor=0., sockel=1.1, fluegel=4):
    """Ausgefachtes Joch zwischen zwei Säulen: Türen oder Fenster mit Rautengitter, darüber Oberlichter; art 'fenster': unten gemauerte Brüstung; 'mauer', 'nagel' (genageltes Tor), 'offen'"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    Q = lambda u0, u1, za, zb, v=0.: [P(u0, vor + v, za), P(u1, vor + v, za), P(u1, vor + v, zb), P(u0, vor + v, zb)]
    if art == 'mauer':
        return N.flaeche(Q(-L / 2, L / 2, z0, z1), 'mauer', plan=N.mal.plan((nx, ny, 0)))
    if art == 'offen':
        return
    if st == 2:
        return bildfeld(N, Q(-L / 2, L / 2, z0, z1), 'tuer', (0, 1., *TUEREN))
    zo = z0 + (z1 - z0) * .76
    if art == 'nagel':  # zweiflügeliges Tor mit Goldnägeln, seitlich rote Felder
        w = L * .30
        N.flaeche(Q(-L / 2, -w, z0, z1), 'rot'), N.flaeche(Q(w, L / 2, z0, z1), 'rot'), N.flaeche(Q(-w, w, zo, z1), 'rot')
        for s in (-1, 1):
            u = sorted((0, s * w))
            bildfeld(N, Q(*u, z0, zo, -.12), 'china', (*FELDER['nagel'], Z(2048), Z(1504)))
        for u in (-w, w):
            quaderz(N, (x, y, nx, ny), u - .11, u + .11, vor - .15, vor + .06, z0, zo + .2, 'lack', 'hu')
        return
    zu = z0 + (sockel if art == 'fenster' else 0.)
    if art == 'fenster':
        bildfeld(N, Q(-L / 2, L / 2, z0, zu), 'tuer', (0, fluegel / 4, *BRUEST))
    v0 = TUEREN[0] if art != 'fenster' else TUEREN[1] - (TUEREN[1] - TUEREN[0]) * .62  # Fensterflügel zeigen nur den Gitterteil
    bildfeld(N, Q(-L / 2, L / 2, zu, zo - .12), 'tuer', (0, fluegel / 4, v0, TUEREN[1]))
    bildfeld(N, Q(-L / 2, L / 2, zo + .12, z1), 'tuer', (0, fluegel / 4, *OBER))
    quaderz(N, (x, y, nx, ny), -L / 2, L / 2, vor - .02, vor + .07, zo - .12, zo + .12, 'lack', 'hlr' if st == 0 else 'hlrou')
    if st == 0:
        quaderz(N, (x, y, nx, ny), -L / 2, L / 2, vor - .02, vor + .10, z0, z0 + .16, 'lack', 'hlru')


def achsen(felder):
    """Jochbreiten -> Säulenachsen, um die Mitte"""
    x = [-sum(felder) / 2]
    for f in felder:
        x.append(x[-1] + f)
    return x


# ---------- Steinbau ----------
def marmorgelaender(N, a, b, z, h, st, sp=1.45, mat='marmor', voll=True, enden=(True, True)):
    """Weißes Geländer von a nach b (außen rechts): Pfosten mit runden Köpfen, Handlauf, Wolkenbaluster und Brüstungsplatte. voll=False: nur Platte und Pfosten"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, zz: (x - ny * u + nx * v, y + nx * u + ny * v, zz)
    n = max(1, round(L / (sp if st == 0 else sp * 2)))
    if st == 2:
        return quaderz(N, F, -L / 2, L / 2, -.07, .07, z, z + h * .8, mat, 'u')
    fr = st == 0 and voll
    if fr:
        quaderz(N, F, -L / 2, L / 2, -.075, .075, z, z + h * .50, mat, 'ulr')
        quaderz(N, F, -L / 2, L / 2, -.07, .07, z + h * .68, z + h * .80, mat, 'lr')
    else:
        quaderz(N, F, -L / 2, L / 2, -.075, .075, z, z + h * .78, mat, 'ulr')
    pl = [N.mal.pl(q, 'pfosten') for q in ((nx, ny, 0), (-ny, nx, 0), (-nx, -ny, 0), (ny, -nx, 0))]
    for i in range(0 if enden[0] else 1, n + 1 if enden[1] else n):
        u = -L / 2 + L * i / n
        c = P(u, 0, 0)
        w = .13
        for j, (s0, s1) in enumerate((((-w, w), (w, w)), ((w, w), (w, -w)), ((w, -w), (-w, -w)), ((-w, -w), (-w, w)))):
            q = [P(u + s0[0], s0[1], z), P(u + s1[0], s1[1], z), P(u + s1[0], s1[1], z + h * .92), P(u + s0[0], s0[1], z + h * .92)]
            N.flaeche(q, mat, plan=pl[j])
        e = 6 if fr else 4
        N.dreh([(w * .8, z + h * .92), (w * 1.02, z + h * 1.02), (w * 1.02, z + h * 1.25), (0., z + h * 1.34)] if fr else [(w, z + h * .92), (0., z + h * 1.34)], mat, n=e, mitte=c[:2], zu=False)
        if fr and i < n:  # zwei Wolkenbaluster je Feld
            for t in (.33, .67):
                m = u + L / n * t
                quaderz(N, F, m - .13, m + .13, -.045, .045, z + h * .50, z + h * .68, mat, 'ou')


def sims(N, r, z, prof, mat='marmor'):
    """Umlaufendes Steinprofil um den Ring r (Ecken gegen den Uhrzeigersinn): prof = [(vor, Höhe), ...] von unten nach oben"""
    n = len(r)
    def versetzt(d):
        p = []
        for i in range(n):
            a, b, c = r[i - 1], r[i], r[(i + 1) % n]
            l0, l1 = math.dist(a, b), math.dist(b, c)
            n0, n1 = ((b[1] - a[1]) / l0, -(b[0] - a[0]) / l0), ((c[1] - b[1]) / l1, -(c[0] - b[0]) / l1)
            k = 1 + n0[0] * n1[0] + n0[1] * n1[1]
            p.append((b[0] + d * (n0[0] + n1[0]) / k, b[1] + d * (n0[1] + n1[1]) / k))
        return p
    lagen = [(versetzt(v), z + h) for v, h in prof]
    for (p, z0), (q, z1) in zip(lagen, lagen[1:]):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([(*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1)], mat)


SUMERU = [(.10, 0.), (.10, .14), (.02, .22), (-.10, .30), (-.10, .62), (.02, .72), (.08, .80), (.08, 1.)]  # Buddhasockel: Fuß, Kehle, Oberglied (Höhe auf 1)


def sumeru(N, r, z, h, st, mat='marmor'):
    sims(N, r, z, [(v * h, t * h) for v, t in (SUMERU if st == 0 else [(.10, 0.), (.02, .22), (-.08, .35), (-.08, .60), (.08, 1.)] if st == 1 else [(.05, 0.), (.05, 1.)])], mat)


def torsockel(N, st, X, Y, h, boesch, tore, zu=UNTEN, mat='mauer', fuss=1.5, ecken=None, innen='mauer', rahmen_='marmor', eckig=False):
    """Geböschter Sockel eines Palasttors (halbe Maße oben X x Y, unten um boesch breiter) mit Durchfahrten entlang y. tore: [(x, halbe Breite, Scheitelhöhe), ...]; fuss: Höhe des Marmorsockels.
    eckig: vorn rechteckige Öffnungen mit Sturz (Wumen), hinten Bögen"""
    dy = lambda z: Y + boesch * (1 - max(z, 0.) / h)
    dx = lambda z: X + boesch * (1 - max(z, 0.) / h)
    nb = (12, 6, 4)[st]
    tore = sorted(tore)
    for s in (-1, 1):  # Vorder- und Rückseite
        P = lambda x, z: (x, s * dy(z), z)
        F = lambda q, m=mat, **kw: N.flaeche(q if s < 0 else q[::-1], m, **kw)
        pl = N.mal.plan((0, s, 0))
        links = lambda z: -dx(z)
        for i, t in enumerate(tore + [None]):
            re = (lambda z, t=t: t[0] - t[1]) if t else dx
            li = links
            for za, zb in ((zu, 0.), (0., h)):
                F([P(li(za), za), P(re(za), za), P(re(zb), zb), P(li(zb), zb)], plan=pl)
            if not t:
                break
            x, w, hs = t
            um = [(x - w, zu), (x - w, hs), (x + w, hs), (x + w, zu)] if eckig and s < 0 else \
                [(x - w, zu)] + [(x + math.cos(R(180 - 180 * k / nb)) * w, hs - w + math.sin(R(180 * k / nb)) * w) for k in range(nb + 1)] + [(x + w, zu)]
            for (xa, za), (xb, zb) in zip(um[1:-1], um[2:-1]):  # Mauer über dem Bogen
                F([P(xa, za), P(xb, zb), P(xb, h), P(xa, h)], plan=pl)
            if st < 2 and rahmen_:  # Steinkranz um die Öffnung, leicht vorstehend
                g = .42
                a_ = [(x + (px - x) * (1 + g / w), pz + (g if eckig and s < 0 else (pz - (hs - w)) / w * g if pz > hs - w else 0.)) for px, pz in um[1:-1]]
                a_ = [(x - w - g, 0.)] + a_ + [(x + w + g, 0.)]
                b_ = [(x - w, 0.)] + um[1:-1] + [(x + w, 0.)]
                V = lambda p, d=.06: (p[0], s * (dy(p[1]) + d), p[1])
                for (a, c), (b, d) in zip(zip(a_, b_), zip(a_[1:], b_[1:])):
                    F([V(c), V(d), V(b), V(a)], rahmen_)
                    F([V(a), V(b), V(b, 0.), V(a, 0.)], rahmen_)
            links = lambda z, t=t: t[0] + t[1]
    for s in (-1, 1):  # Seiten
        for za, zb in ((zu, 0.), (0., h)):
            q = [(s * dx(za), -s * dy(za), za), (s * dx(za), s * dy(za), za), (s * dx(zb), s * dy(zb), zb), (s * dx(zb), -s * dy(zb), zb)]
            N.flaeche(q, mat, plan=N.mal.plan((s, 0, 0)))
    for x, w, hs in tore:  # Gewölbe von vorn nach hinten
        um = [(x - w, zu), (x - w, hs - w)] + [(x + math.cos(R(180 - 180 * k / nb)) * w, hs - w + math.sin(R(180 * k / nb)) * w) for k in range(1, nb)] + [(x + w, hs - w), (x + w, zu)]
        for (xa, za), (xb, zb) in zip(um, um[1:]):
            y0 = lambda z: -dy(z)
            if eckig:  # hinter dem Sturz liegt der Bogen tiefer
                N.flaeche([(xa, -Y + 1.2, za), (xb, -Y + 1.2, zb), (xb, dy(zb), zb), (xa, dy(za), za)][::-1], innen)
            else:
                N.flaeche([(xa, -dy(za), za), (xb, -dy(zb), zb), (xb, dy(zb), zb), (xa, dy(za), za)][::-1], innen)
        if eckig:
            e = [(x - w, zu), (x - w, hs), (x + w, hs), (x + w, zu)]
            for (xa, za), (xb, zb) in zip(e, e[1:]):
                N.flaeche([(xa, -dy(za), za), (xb, -dy(zb), zb), (xb, -Y + 1.2, zb), (xa, -Y + 1.2, za)][::-1], innen)
            for k in range(nb):  # Stirn zwischen eckiger Öffnung und Bogen
                p, q = um[1 + k], um[2 + k]
                N.flaeche([(p[0], -Y + 1.2, p[1]), (q[0], -Y + 1.2, q[1]), (q[0], -Y + 1.2, hs), (p[0], -Y + 1.2, hs)], innen)
    N.flaeche([(-X, -Y, h), (X, -Y, h), (X, Y, h), (-X, Y, h)], 'pflaster' if 'pflaster' in N.mal.mats else 'marmor')
    if fuss:  # Marmorsockel in Stücken zwischen den Toren
        for s in (-1, 1):
            gr = [-dx(0) - .02] + [q for x, w, _ in tore for q in (x - w - .42, x + w + .42)] + [dx(0) + .02]
            for a, b in zip(gr[::2], gr[1::2]):
                F_ = (0., s * dy(0), 0., s)
                for v, z0, z1 in ((.30, UNTEN, fuss * .28), (.14, fuss * .28, fuss * .74), (.26, fuss * .74, fuss)) if st < 2 else ((.25, UNTEN, fuss),):
                    u0, u1 = (a, b) if s < 0 else (-b, -a)
                    quaderz(N, F_, u0, u1, 0., v, z0, z1, 'marmor', 'hu')
            for v, z0, z1 in ((.30, UNTEN, fuss * .28), (.14, fuss * .28, fuss * .74), (.26, fuss * .74, fuss)) if st < 2 else ((.25, UNTEN, fuss),):
                quaderz(N, (s * dx(0), 0., s, 0.), -dy(0) - .1, dy(0) + .1, 0., v, z0, z1, 'marmor', 'hu')
