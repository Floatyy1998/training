# Louvre: hof (Flügel am Cour Napoléon mit Pavillon Richelieu, zweimal gestellt: Norden und Süden), sully (Cour Carrée), lang (Flügel an den Tuilerien, zweimal gestellt).
# Grundriss aus der Karte (OpenStreetMap): Der Hof ist gegen die Achse der Champs-Élysées um 3,5 Grad gedreht. Schauseite jedes Flügels = -y, x läuft an ihr entlang. z oben, Meter
# Aufruf: blender -b --factory-startup -P mark_louvre.py -- <Texturensammlung> <Ausgabeordner> [hof,sully,lang]
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import Mal, argumente  # noqa: E402
from mark_bau import Figuren, Reliefs, balustrade, docken, eckig, front, gebaelk, giebelfeld, saeule, welt  # noqa: E402
from typ_kirchen import UNTEN, Bau, rund  # noqa: E402

LAT, LON, ACHSE = 48.861013, 2.335853, 296.  # Glaspyramide: Ursprung aller Maße aus der Karte; +y dort = Westnordwest
HELL = .58  # glatte Quader (sandstone_blocks_08) seit 28.12., vorher .56 mit Bossenkachel: in der Welt 137 bis 173 statt 197;  mittlere Helligkeit des Steins, an der Weltansicht geeicht (Triumphbogen mit .52 in der Sonne: 190 bis 195, Ziel Louvre 197); Farbe wärmer, weil (1.10, 1, .80) in der Welt Farbton 46 bis 48 ergab statt 35 bis 43
ZT, ZW, ZB = 10.3, 21.6, 22.8  # Terrasse über den Arkaden, Hauptgesims der Flügel, Oberkante Brüstung


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def platte(N, x0, y0, x1, y1, z, mat):
    N.flaeche([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)


def fen(u, z, b, h, **k):
    return eckig(u, z, b, h, **{**dict(sprosse='rahm', sprossenbreit=.055, rahmen=.24, tief=.3), **k})


def verdachung(B, a, b, u, z, w, spitz=True):
    """Fensterverdachung auf Konsolen: spitzer Giebel oder gerade Platte"""
    p = B.lage(a, b)
    B.kasten(a, b, u - w, u + w, z, z + .26, 0., .42, 'stein')
    for s in (-1, 1):
        B.kasten(a, b, u + s * (w - .16) - .14, u + s * (w - .16) + .14, z - .75, z, 0., .3, 'stein', ohne='o')
    if spitz:
        N, h = B.N, .78
        q = lambda x, y, v: p(u + x, z + .26 + y, v)
        N.flaeche([q(-w, 0, .42), q(w, 0, .42), q(0, h, .42)], 'stein')
        N.flaeche([q(w, 0, .42), q(w, 0, 0), q(0, h, 0), q(0, h, .42)], 'stein')
        N.flaeche([q(-w, 0, 0), q(-w, 0, .42), q(0, h, .42), q(0, h, 0)], 'stein')


def fluegel(B, a, b, n, tief=4.6, stand=None):
    """Hofseite: Arkadengang mit Terrasse und Standbildern, dahinter zwei Geschosse, Gesims und Brüstung. a -> b ist die Flucht der Arkaden"""
    N, st = B.N, B.st
    L, P = math.dist(a, b), B.lage(a, b)
    w = L / n
    front(B, a, b, 0, ZT - 1.5, 'stein', n, lambda i, u: dict(u=u, z=.75, b=3.7, h=4.9, bogen='rund', fuell='innen', gewaende='stein', rahmen=.32, tief=2.6), pfeiler=.95, vor=.42, boden=True, offen=True)
    if st == 0:
        for i in range(n):  # Brüstung im Bogen, Schlussstein
            u = (i + .5) * w
            B.kasten(a, b, u - 1.85, u + 1.85, .7, 1.5, -.6, -.35, 'stein', ohne='lru')
            B.kasten(a, b, u - .26, u + .26, 7.3, 8.6, 0., .34, 'stein', ohne='o')
    gebaelk(B, [a, b], ZT - 1.5, 1.5, .6, zu=False)
    c, d = P(0, 0, -tief)[:2], P(L, 0, -tief)[:2]
    N.flaeche([(*a, ZT), (*b, ZT), (*d, ZT), (*c, ZT)], 'zink')
    if B.auf:
        B.kasten(a, b, 0, L, ZT, ZT + .35, -.4, .1, 'stein', ohne='u')
        for i in range(n + 1):
            u = min(max(i * w, .5), L - .5)
            B.kasten(a, b, u - .5, u + .5, ZT, ZT + .95, -.8, .2, 'stein', ohne='u')
            if stand:
                x, y, _ = P(u, 0, -.3)
                stand(x, y, ZT + .95, 2.9)
    obergeschoss(B, c, d, n)


def obergeschoss(B, a, b, n, z0=ZT, zier=True):
    """Hauptgeschoss mit Giebelfenstern, Attika mit kleinen Bogenfenstern, Gesims, Brüstung mit Trophäen"""
    st, L, P = B.st, math.dist(a, b), B.lage(a, b)
    w = L / n
    front(B, a, b, z0, ZW - 1.4, 'stein', n, lambda i, u: [fen(u, 11.6, 1.6, 3.3), rund(u, 18., 1.15, 1.35, rahmen=.18, tief=.3, fein=4, eisen=None)])
    if B.auf:
        B.kasten(a, b, 0, L, 16.95, 17.25, 0., .2, 'stein', fase=.08)
        B.kasten(a, b, 0, L, 11.1, 11.4, 0., .16, 'stein', fase=.06)
    if st == 0:
        for i in range(n):
            verdachung(B, a, b, (i + .5) * w, 15.35, 1.35)
    gebaelk(B, [a, b], ZW - 1.4, 1.4, .75, zu=False)
    p, q = P(0, 0, .1)[:2], P(L, 0, .1)[:2]
    balustrade(B, [p, q], ZW, ZB - ZW, zu=False, feld=w)
    if st == 0 and zier:
        for i in range(n + 1):
            u = min(max(i * w, .6), L - .6)
            B.kasten(a, b, u - .55, u + .55, ZB, ZB + .5, -.45, .1, 'stein', ohne='u', fase=.1)
            B.kasten(a, b, u - .34, u + .34, ZB + .5, ZB + 1.35, -.3, .1, 'stein', ohne='u', fase=.25)


def schlicht(B, a, b, n, pfeiler=0.):
    """Rückseiten und Seiten: Erdgeschoss mit Bogenfenstern statt Arkaden"""
    L = math.dist(a, b)
    front(B, a, b, 0, ZT, 'stein', n, lambda i, u: rund(u, 1.5, 2., 4.6, rahmen=.3, tief=.45, fein=4), pfeiler=pfeiler, vor=.3, boden=True, ez=ZT - .5)
    if B.auf:
        B.kasten(a, b, 0, L, ZT - .6, ZT, 0., .4, 'stein', fase=.1)
    obergeschoss(B, a, b, n)


def hinten(B, a, b, n, z0=0., reihen=((1.5, 2., 5.), (11.6, 1.6, 3.3), (18., 1.15, 1.9))):
    """Abgewandte Seiten (Rue de Rivoli, Seine): glatte Wand, Fenster als Fläche davor"""
    L, P, st = math.dist(a, b), B.lage(a, b), B.st
    B.wand(a, b, ZW - 1.4, 'stein', ecke=0.)
    if B.auf:
        for z in (ZT - .6, 16.95):
            B.kasten(a, b, 0, L, z, z + .5, 0., .3, 'stein', fase=.1)
    for i in range(n) if st == 0 else ():
        u = (i + .5) * L / n
        for z, w, h in reihen:
            B.kasten(a, b, u - w / 2 - .22, u + w / 2 + .22, z - .2, z + h + .25, 0., .08, 'stein', ohne='lr')
            B.N.flaeche([P(u - w / 2, z, .1), P(u + w / 2, z, .1), P(u + w / 2, z + h, .1), P(u - w / 2, z + h, .1)], 'glas')
    gebaelk(B, [a, b], ZW - 1.4, 1.4, .75, zu=False, zahn=False)
    B.kasten(a, b, 0, L, ZW, ZB, -.4, 0., 'stein', ohne='u')


def mansarde(B, x0, y0, x1, y1, z, h, ein, gauben=(), schorn=()):
    """Schieferdach über einem Rechteck: vier steile Flächen, oben flach mit Zink. gauben: (Seite, u)"""
    N = B.N
    u, o = rechteck(x0, y0, x1, y1), rechteck(x0 + ein, y0 + ein, x1 - ein, y1 - ein)
    for i in range(4):
        j = (i + 1) % 4
        N.schraeg([(*u[i], z), (*u[j], z), (*o[j], z + h), (*o[i], z + h)], 'schiefer')
    platte(N, x0 + ein, y0 + ein, x1 - ein, y1 - ein, z + h, 'zink')
    if B.auf:
        for i in range(4):
            B.kasten(o[i], o[(i + 1) % 4], 0, math.dist(o[i], o[(i + 1) % 4]), z + h - .15, z + h + .25, -.3, .15, 'zink')
    for x, y in schorn if B.auf else ():
        N.quader(x - .9, y - 1.5, z, x + .9, y + 1.5, z + h + 2.6, 'stein', ohne='u')
        N.quader(x - 1.1, y - 1.7, z + h + 2.6, x + 1.1, y + 1.7, z + h + 3., 'stein')


def pavillon(B, xm, w, haupt=True, stand=None, rel=None, y0=-1.4, t=23., boden=0.):
    """Pavillon: gekuppelte Säulen in zwei Geschossen, Attika, drittes Geschoss mit Karyatiden, Giebel; darüber Kuppel auf Quadrat (haupt) oder hohes Schieferdach"""
    N, st = B.N, B.st
    x0, x1 = xm - w / 2, xm + w / 2
    a, b = (x0, y0), (x1, y0)
    P, m = B.lage(a, b), w / 2
    rand = w / 2 - 1.75
    paare = (m - rand, m - 3.6, m + 3.6, m + rand)
    aus = lambda u: (m + u, m - u)
    zwi = (rand + 3.6) / 2
    # Erdgeschoss mit Durchfahrt, erstes Geschoss mit Bogenfenster
    B.wand(a, b, ZT - 1.5, 'stein', [dict(u=m, z=-1.4, b=3.3, h=7.2, bogen='rund', fuell='dunkel', gewaende='stein', rahmen=.35, tief=2.4)] + [l for u in aus(zwi) for l in (eckig(u, .9, 1.5, 3., 'dunkel', tief=.8, rahmen=.25), dict(u=u, z=5.6, b=1.5, h=1.5, bogen='kreis', fuell='glas', gewaende='stein', rahmen=.25, tief=.4))], ecke=0.)
    B.wand(a, b, 17.2, 'stein', [rund(m, 10.9, 2.7, 3.6, rahmen=.35, tief=.5, fein=5)] + [fen(u, 11.3, 1.5, 3.4) for u in aus(zwi)], z0=ZT, ecke=0.)
    for c, d in (((x0, y0 + 8.), a), (b, (x1, y0 + 8.))):  # Wangen des Vorsprungs
        B.wand(c, d, 22.4, 'stein', ecke=0.)
    for z0, z1, r in ((0., ZT - 1.5, .5), (ZT, 17.2, .43)):
        for u in paare:
            if B.auf:
                B.kasten(a, b, u - 1.45, u + 1.45, UNTEN if z0 == 0 else z0, z0 + (1.7 if z0 == 0 else .75), 0., 1.55, 'stein', ohne='u')
            for s in (-.68, .68):
                x, y, _ = P(u + s, 0, .85)
                if st < 2:
                    saeule(B, x, y, z0 + (1.7 if z0 == 0 else .75), z1 - z0 - (1.7 if z0 == 0 else .75), r, schlicht=z0 > 0)
            if st == 2:
                B.kasten(a, b, u - 1.2, u + 1.2, UNTEN if z0 == 0 else z0, z1, 0., 1.2, 'stein', ohne='uo')
            B.kasten(a, b, u - 1.35, u + 1.35, z1, z1 + 1.52, 0., 1.5, 'stein')
            if st == 0:
                B.kasten(a, b, u - 1.6, u + 1.6, z1 + 1.1, z1 + 1.5, 0., 1.85, 'stein')
    um = [(x0, y0 + 8.), a, b, (x1, y0 + 8.)]
    for z in (ZT - 1.5, 17.2):
        gebaelk(B, um, z, 1.5, .55, zu=False, zahn=z > 12)
    platte(N, x0 - .4, y0 - .4, x1 + .4, y0 + .2, ZT + .02, 'stein')
    # Attika
    B.wand(a, b, 22.4, 'stein', [rund(u, 19.6, 1.1, 1.4, rahmen=.2, tief=.3, fein=4, eisen=None) for u in aus(zwi)], z0=18.7, ecke=0.)
    if B.auf:
        for u in paare[::3]:  # Voluten
            B.kasten(a, b, u - 1.2, u + 1.2, 18.7, 20.2, 0., 1.4, 'stein', ohne='u', fase=1.2)
        B.kasten(a, b, m - 2.6, m + 2.6, 18.7, 19.4, 0., 1.5, 'stein')
        B.kasten(a, b, m - 1.2, m + 1.2, 19.4, 21.9, 0., .5, 'stein', ohne='u', fase=.3)
        if stand:
            for s in (-1.9, 1.9):
                x, y, _ = P(m + s, 0, .9)
                stand(x, y, 19.4, 2.7)
    gebaelk(B, um, 22.4, 1.2, .6, zu=False, zahn=False)
    # drittes Geschoss ringsum
    k = rechteck(x0 + .3, y0 + .3, x1 - .3, y0 + t)
    for i in range(4):
        c, d = k[i], k[(i + 1) % 4]
        nf = 3
        front(B, c, d, 21., 29.8, 'stein', nf, (lambda i_, u: rund(u, 24.9, 1.9, 2.6, rahmen=.28, tief=.4, fein=5)) if i != 2 else None, rand=2.6)
        if B.auf and i != 2:
            Lk = math.dist(c, d)
            for j in range(nf + 1):
                u = min(max(2.6 + (Lk - 5.2) * j / nf, 1.3), Lk - 1.3) if 0 < j < nf else (1.5 if j == 0 else Lk - 1.5)
                B.kasten(c, d, u - 1.05, u + 1.05, 23.6, 24.6, 0., .9, 'stein')
                if stand and i == 0:
                    Q = B.lage(c, d)
                    for s in (-.5, .5):
                        x, y, _ = Q(u + s, 0, .45)
                        stand(x, y, 24.6, 4.7)
                else:
                    B.kasten(c, d, u - .8, u + .8, 24.6, 29.3, 0., .35, 'stein', ohne='uo')
    gebaelk(B, k, 29.3, 1.5, .8)
    g = [(x0 + .3, y0 + .3), (x1 - .3, y0 + .3)]
    giebelfeld(B, *g, 30.8, 3.9 if haupt else 3.4, .8)
    if rel:
        rel.reihe(*g, 5., w - 5.6, 31.2, 1.9, 9, .4, 1.4, 25.)
        rel.reihe(*g, w / 2 - 2.2, w / 2 + 1.6, 31.3, 3., 3, .4, 1.5, 15.)
    h = 3.9 if haupt else 3.4
    for s in (-1, 1):  # Satteldach hinter dem Giebel
        d = [(xm + s * (w / 2 + .5), y0 - .5, 30.8), (xm + s * (w / 2 + .5), y0 + 9., 30.8), (xm, y0 + 9., 30.8 + h + .35), (xm, y0 - .5, 30.8 + h + .35)]
        B.dach(d if s > 0 else d[::-1], (0, 1, 2, 3), 'zink', 'unter', .25)
    platte(N, x0, y0, x1, y0 + t, 30.75, 'zink')
    ym, hx, hy = y0 + t / 2 + .6, w / 2 - 1.3, t / 2 - 1.2
    if haupt:
        prof = [(1., 30.8), (.985, 32.4), (.93, 34.6), (.82, 36.8), (.66, 38.6), (.47, 39.9), (.33, 40.4)]
        prof = prof if st == 0 else prof[::2] if st == 1 else [prof[0], prof[3], prof[-1]]
    else:
        prof = [(1., 30.8), (.96, 32.), (.62, 39.6)] if B.auf else [(1., 30.8), (.62, 39.6)]
    r = lambda q: rechteck(xm - hx * q, ym - hy * q, xm + hx * q, ym + hy * q)
    for (q0, z0), (q1, z1) in zip(prof, prof[1:]):
        u, o = r(q0), r(q1)
        for i in range(4):
            j = (i + 1) % 4
            N.schraeg([(*u[i], z0), (*u[j], z0), (*o[j], z1), (*o[i], z1)], 'schiefer')
            if B.auf:  # Grate aus Zink
                ex, ey = (1 if u[i][0] > xm else -1), (1 if u[i][1] > ym else -1)
                g_ = lambda p, z, q: (p[0] + q[0], p[1] + q[1], z + .1)
                l, m_, n_ = (ex * .12 - ey * 0, ey * .12), (-ex * .55, ey * .14), (ex * .14, -ey * .55)
                for v, sg in ((m_, ex * ey), (n_, -ex * ey)):
                    f = [g_(u[i], z0, l), g_(u[i], z0, v), g_(o[i], z1, v), g_(o[i], z1, l)]
                    N.flaeche(f if sg > 0 else f[::-1], 'zink')
    q, z = prof[-1]
    o = r(q)
    N.flaeche([(*p, z) for p in o], 'zink')
    for i in range(4) if B.auf else ():  # Dachkamm
        c, d = o[i], o[(i + 1) % 4]
        L = math.dist(c, d)
        B.kasten(c, d, -.2, L + .2, z - .2, z + .45, -.5, .25, 'zink')
        f = [(*c, z + .4), (*d, z + .4), (*d, z + 2.), (*c, z + 2.)]
        for g_ in (f, f[::-1]):
            N.flaeche(g_, 'kamm', uv=[(0, 0), (L, 0), (L, 1), (0, 1)] if g_ is f else [(0, 1), (L, 1), (L, 0), (0, 0)])
        N.quader(c[0] - .3, c[1] - .3, z + .4, c[0] + .3, c[1] + .3, z + 2.6, 'kammvoll', ohne='u')
    for s in (-1, 1) if B.auf else ():  # Kamine
        x = xm + s * (hx - 1.3)
        N.quader(x - 1.25, ym - 1.3, 30.7, x + 1.25, ym + 1.3, 41.2, 'stein', ohne='u')
        N.quader(x - 1.55, ym - 1.6, 41.2, x + 1.55, ym + 1.6, 41.8, 'stein')
        N.quader(x - 1.1, ym - 1.15, 41.8, x + 1.1, ym + 1.15, 42.5, 'stein', ohne='u')


def stoffe(M):
    # heller Pariser Kalkstein nach der Reinigung, gemessen an zwei Fotos in der Sonne: Farbton 35 bis 43, Sättigung 10 bis 13 %, Helligkeit 176 bis 214; grau nur in Fugen und unter den Gesimsen
    st_ = dict(schmutz=.22, var=.06, streifen=.30, patina=.05, kante=.010, dreck=(.21, .20, .185))
    # glatter Quader mit Haarfugen, Lage 0,48 m: das Relief kommt am Louvre aus Pilastern, Gesimsen und Gewänden, nicht aus der Steinfläche
    M.foto('stein', 'sandstone_blocks_08', 2.4, einfarbig=True, hell=HELL, farbe=(1.17, 1., .86), **st_)
    M.farbton('innen', (.20, .165, .115), rau=.9, schmutz=.3, var=.1, streifen=0, kante=0, dichte=.4)
    M.farbton('schiefer', (.092, .116, .150), rau=.55, schmutz=.35, var=.16, streifen=.35, kante=0, dichte=.5)
    M.farbton('zink', (.33, .37, .37), rau=.5, schmutz=.4, var=.12, streifen=.3, kante=0, dichte=.4)
    M.farbton('kammvoll', (.05, .055, .06), rau=.5, schmutz=.2, kante=0)
    M.foto('kamm', 'PaintedMetal012', 1., einfarbig=True, hell=.055, farbe=(1., 1.02, 1.08), schmutz=0, kante=0, gitter=(4, .8, .1, .12))
    M.farbton('glas', (.03, .036, .045), rau=.12, glanz=1., schmutz=.2, var=.25, kante=0)
    M.farbton('glasdach', (.16, .19, .20), rau=.2, glanz=1., schmutz=.3, var=.15, kante=0, dichte=.3)
    M.farbton('blei', (.10, .10, .10), rau=.55, kante=0)
    M.farbton('rahm', (.27, .26, .235), rau=.6, schmutz=.25, kante=0)  # gestrichenes Holz im Schatten der Laibung: helle Sprossen flimmern vor dem dunklen Glas
    M.farbton('dunkel', (.03, .027, .022), rau=.95, schmutz=0, kante=0, dichte=.25)
    M.farbton('unter', (.16, .14, .11), rau=.9, kante=0, dichte=.4)
    docken(M, hell=HELL - .04, farbe=(1.17, 1., .86))
    M.winkel = 50.


# ---------- Flügel am Hof ----------
HX, HT = 88., 72.


def hofform(M, name, st, F=None, rel=None):
    B = Bau(M, name, st, sockel='stein', hoch=.75)
    N = B.N
    stand = (lambda x, y, z, h: F.figur(x, y, z, h, 0.)) if F else None
    for s in (-1, 1):
        fluegel(B, *([(13.5, 0.), (65., 0.)] if s > 0 else [(-65., 0.), (-13.5, 0.)]), 9, stand=stand)
        pavillon(B, s * 76., 22., False, stand, rel if s < 0 else None)
        a, b = ((87.2, 0.), (87.2, HT)) if s > 0 else ((-87.2, HT), (-87.2, 0.))
        schlicht(B, a, b, 12)
        # Seitenflügel und Mittelflügel: Dächer
        mansarde(B, *(sorted((s * 87., s * 73.))[:1]), 20., *(sorted((s * 87., s * 73.))[1:]), HT - 14., ZW, 4.6, 3.4)
        mansarde(B, *sorted((s * 13., s * 66.))[:1], 4.9, *sorted((s * 13., s * 66.))[1:], 19., ZW, 4.2, 4.2, schorn=[(s * x, 13.) for x in (24., 39., 54.)])
        platte(N, *sorted((s * 13., s * 73.))[:1], 19., *sorted((s * 13., s * 73.))[1:], HT - 13., 20.5, 'glasdach')
    pavillon(B, 0., 27., True, stand, rel)
    hinten(B, (87.2, HT), (-87.2, HT), 30)
    mansarde(B, -87., HT - 14., 87., HT - .3, ZW, 4.6, 3.6)
    mansarde(B, -13., 20., 13., HT - 13., ZW, 4.4, 3.8)
    return N


def stellen(x, y, blick):
    """Lage eines Modells mit Ursprung (x, y) im Netz der Pyramide; blick: Kompassrichtung der y-Achse"""
    lon, lat = welt(LAT, LON, ACHSE)(x, y)
    return round(lat, 6), round(lon, 6), blick


def umriss(la, lo, nord, x0, y0, x1, y1):
    w = welt(la, lo, nord)
    return [w(*p) for p in rechteck(x0, y0, x1, y1)]


def hof(lib, aus):
    M = Mal('louvre-hof', lib, aus, name='Louvre, Pavillon Richelieu', gross=2.8, atlas=(2048, 1024, 512), orm=True)
    stoffe(M)
    probe = getattr(M, 'probe', False)
    rel = Reliefs(M, dreiecke=900, tief=.10)
    urbild = None if probe else [M.objekt(hofform(M, 'fein', 0, None, rel), 'fein')] + rel.aus
    for st in (0, 1, 2):
        F = Figuren(M, 'stein', (150, 36, 0))
        N = hofform(M, 'hof%d' % st, st, F)
        M.stufe(st, [N, F.netz(st)], quelle=urbild, kaefig=(.12, .3, .9)[st])
    n, s = stellen(65.3, 8., 22.6), stellen(-61.6, -8., 201.6)
    M.fertig(*n, wikidata='Q1075988', name_lokal='Palais du Louvre', deckt=['louvre-palace'], sicht=2500, hoehe=36.0, eben={'ring': umriss(*n, -90., -3., 90., HT + 1), 'hoehe': 36.0, 'rand': 30.0, 'saum': 40.0}, grund=umriss(*n, -90., -3., 90., HT + 1),
             auch=[{'id': 'louvre-denon', 'name': 'Louvre, Pavillon Denon', 'lat': s[0], 'lon': s[1], 'nord': s[2], 'grund': umriss(*s, -90., -3., 90., HT + 1), 'hoehe': 36.0, 'eben': {'ring': umriss(*s, -90., -3., 90., HT + 1), 'hoehe': 36.0, 'rand': 3.0, 'saum': 18.0}}])


# ---------- Cour Carrée mit Pavillon de l'Horloge ----------
def sullyform(M, name, st, F=None, rel=None):
    B = Bau(M, name, st, sockel='stein', hoch=.75)
    N = B.N
    X, T, D = 80., 168., 17.
    stand = (lambda x, y, z, h: F.figur(x, y, z, h, 0.)) if F else None
    pavillon(B, 0., 24., True, stand, rel, t=D + 4.)
    for s in (-1, 1):
        schlicht(B, *([(12., 0.), (X, 0.)] if s > 0 else [(-X, 0.), (-12., 0.)]), 12, pfeiler=.9)
    hinten(B, (X, 0.), (X, T), 26)
    hinten(B, (X, T), (-X, T), 26)
    hinten(B, (-X, T), (-X, 0.), 26)
    if B.auf:
        for a, b, n in (((-X + D, D), (-X + D, T - D), 20), ((-X + D, T - D), (X - D, T - D), 20), ((X - D, T - D), (X - D, D), 20), ((X - D, D), (-X + D, D), 20)):  # Hofseiten schlicht
            B.wand(a, b, ZW, 'stein', ecke=0.)
            gebaelk(B, [a, b], ZW - 1.4, 1.4, .6, zu=False, zahn=False)
    for x0, y0, x1, y1 in ((-X + .3, .3, X - .3, D), (-X + .3, T - D, X - .3, T - .3), (-X + .3, D - 4., -X + D, T - D + 4.), (X - D, D - 4., X - .3, T - D + 4.)):
        mansarde(B, x0, y0, x1, y1, ZW, 4.6, 4.2, schorn=[(x, y0 + 8.) for x in (-60., -36., 36., 60.)] if y1 == D else ())
    return N


def sully(lib, aus):
    M = Mal('louvre-sully', lib, aus, name='Louvre, Cour Carrée', gross=2.8, atlas=(2048, 1024, 512), orm=True)
    stoffe(M)
    probe = getattr(M, 'probe', False)
    rel = Reliefs(M, dreiecke=900, tief=.10)
    urbild = None if probe else [M.objekt(sullyform(M, 'fein', 0, None, rel), 'fein')] + rel.aus
    for st in (0, 1, 2):
        F = Figuren(M, 'stein', (150, 36, 0))
        N = sullyform(M, 'sully%d' % st, st, F)
        M.stufe(st, [N, F.netz(st)], quelle=urbild, kaefig=(.12, .3, .9)[st])
    o = stellen(12., -127., 112.6)
    M.fertig(*o, wikidata='Q1075988', name_lokal='Palais du Louvre, Cour Carrée', deckt=['louvre-palace'], sicht=2500, hoehe=36.0, eben={'ring': umriss(*o, -81., -3., 81., 169.), 'hoehe': 36.0, 'rand': 8.0, 'saum': 30.0}, grund=umriss(*o, -81., -3., 81., 169.))


# ---------- Lange Flügel an den Tuilerien: Kolossalpfeiler, zwei Eckpavillons mit hohem Dach ----------
LX, LT = 134., 18.


def langform(M, name, st, F=None):
    B = Bau(M, name, st, sockel='stein', hoch=.75)
    N = B.N
    e = LX - 27.
    hinten(B, (e, LT), (-e, LT), 34)
    for a, b in (((-e, 0.), (e, 0.)),):
        front(B, a, b, 0, ZW - 1.4, 'stein', 34, lambda i, u: [rund(u, 1.4, 1.9, 3.6, rahmen=.25, tief=.4, fein=3), fen(u, 8.6, 1.6, 3.4), fen(u, 15.2, 1.4, 2.4)], pfeiler=1.0, vor=.4, boden=True, ez=ZW - 1.4)
        if B.auf:
            B.kasten(a, b, 0, 2 * e, 7.2, 7.6, 0., .25, 'stein', fase=.08)
        if st == 0:
            for i in range(34):
                verdachung(B, a, b, (i + .5) * 2 * e / 34, 12.35, 1.3, i % 2 == 0)
        gebaelk(B, [a, b], ZW - 1.4, 1.4, .75, zu=False)
        balustrade(B, [(a[0], a[1] + (-.1 if a[1] == 0 else .1)), (b[0], b[1] + (-.1 if a[1] == 0 else .1))], ZW, ZB - ZW, zu=False, feld=2 * e / 34)
    mansarde(B, -e - 1, .4, e + 1, LT - .4, ZW, 5., 3.8, schorn=[(x, LT / 2) for x in range(-96, 97, 24)])
    if B.auf:  # Gauben
        for i in range(0, 34, 2 if st else 1):
            x = -e + (i + .5) * 2 * e / 34
            for s in (-1, 1):
                y = LT / 2 + s * (LT / 2 - 1.5)
                N.quader(x - .8, min(y, y - s * 2.6), ZW + .2, x + .8, max(y, y - s * 2.6), ZW + 3., 'stein', ohne='u')
                a, b = ((x - .55, y - .02), (x + .55, y - .02)) if s < 0 else ((x + .55, y + .02), (x - .55, y + .02))
                N.flaeche([(*a, ZW + .9), (*b, ZW + .9), (*b, ZW + 2.7), (*a, ZW + 2.7)], 'glas')
    for s in (-1, 1):  # Eckpavillons
        x0, x1 = sorted((s * e, s * LX))
        k = rechteck(x0, -4., x1, LT + 4.)
        for i in range(4):
            a, b = k[i], k[(i + 1) % 4]
            n = 4
            front(B, a, b, 0, 26.6, 'stein', n, lambda i_, u: [rund(u, 1.4, 2., 3.8, rahmen=.25, tief=.4, fein=3), fen(u, 8.6, 1.7, 3.8), fen(u, 15.2, 1.6, 2.8), fen(u, 21.4, 1.5, 2.8)], pfeiler=1.2, vor=.5, boden=True, rand=1.2, ez=ZW - 1.4)
            L = math.dist(a, b)
            if B.auf:
                for z in (7.2, 19.9):
                    B.kasten(a, b, -.3, L + .3, z, z + (.4 if z < 9 else 1.3), 0., .7, 'stein', fase=.1)
            giebelfeld(B, B.lage(a, b)(L / 2 - 5., 0)[:2], B.lage(a, b)(L / 2 + 5., 0)[:2], 28.2, 2.8, .5)
        gebaelk(B, k, 26.6, 1.6, .9)
        N.flaeche([(*p, 28.15) for p in k], 'zink')
        mansarde(B, x0 + .6, -3.4, x1 - .6, LT + 3.4, 28.2, 13., 4.6, schorn=[(x0 + 5., 9.), (x1 - 5., 9.)])
    return N


def lang(lib, aus):
    M = Mal('louvre-marsan', lib, aus, name='Louvre, Pavillon de Marsan', gross=2.8, atlas=(2048, 1024, 512), orm=True)
    stoffe(M)
    for st in (0, 1, 2):
        M.stufe(st, langform(M, 'lang%d' % st, st), kaefig=(.12, .3, .9)[st])
    n, s = stellen(120., 230., 26.), stellen(-143., 236., 201.2)
    M.fertig(*n, wikidata='Q1075988', name_lokal='Pavillon de Marsan', deckt=['louvre-palace'], sicht=2500, hoehe=36.0, eben={'ring': umriss(*n, -135., -5., 135., 23.), 'hoehe': 36.0, 'rand': 30.0, 'saum': 40.0}, grund=umriss(*n, -135., -5., 135., 23.),
             auch=[{'id': 'louvre-flore', 'name': 'Louvre, Pavillon de Flore', 'lat': s[0], 'lon': s[1], 'nord': s[2], 'grund': umriss(*s, -135., -5., 135., 23.), 'hoehe': 36.0, 'eben': {'ring': umriss(*s, -135., -5., 135., 23.), 'hoehe': 36.0, 'rand': 3.0, 'saum': 18.0}}])


ALLE = {'hof': hof, 'sully': sully, 'lang': lang}

if __name__ == '__main__':
    a = argumente()
    for w in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[w](a[0], a[1])
