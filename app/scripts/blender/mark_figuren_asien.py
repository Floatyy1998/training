# Figuren ostasiatischer Tempel aus weich verschmolzenen Grundkörpern (mark_figur.netzhaut, rechnet ohne Blender): Torwächter Nio, Windgott Fujin, Donnergott Raijin.
# Einheit: Körpergröße 1, Blick nach -y, Füße bei z 0; frei gestaltet, keine Abgüsse
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

ACHSEN = ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))


def haut_netz(N, teile, h, weich, mat, pl=None):
    """Legt die geschlossene Haut der Teile ins Netz; jedes zusammenhängende Stück gleicher Hauptrichtung wird für sich abgewickelt, damit im Atlas nichts übereinander liegt"""
    from mark_figur import netzhaut
    P, Q = netzhaut(teile, h, weich)
    P = np.asarray(P, float)
    art, kante, eltern = [], {}, list(range(len(Q)))

    def wurzel(a):
        while eltern[a] != a:
            eltern[a] = eltern[eltern[a]]
            a = eltern[a]
        return a
    for f, q in enumerate(Q):
        q = [int(i) for i in q]
        n = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]])
        art.append(None if np.linalg.norm(n) < 1e-12 else max(range(6), key=lambda k: float(np.dot(n, ACHSEN[k]))))
        for i in range(len(q)):
            e = tuple(sorted((q[i], q[(i + 1) % len(q)])))
            g = kante.setdefault(e, f)
            if g != f and art[g] == art[f] is not None:
                eltern[wurzel(f)] = wurzel(g)
    plaene = {}
    for f, q in enumerate(Q):
        if art[f] is None:
            continue
        w = wurzel(f)
        if w not in plaene:
            plaene[w] = N.mal.plan(ACHSEN[art[f]])
        N.flaeche([tuple(P[int(i)]) for i in q], mat, plan=plaene[w])


def waechter(N, x, y, z, gross, st, art='nio', seite=1, dreh=0., haut='haut', tuch='tuch', schal='schal', haar='haar', fein=1.):
    """Muskulöse stehende Figur mit erhobenem Arm, Hüfttuch und wehendem Schal. art: 'nio', 'fujin' (Windsack über den Schultern), 'raijin' (Kranz aus Trommeln); seite: welcher Arm oben ist"""
    if st == 2:
        return
    ab, s = N.marke(), seite
    pl = [N.mal.plan(n) for n in ACHSEN]
    h = (.0265, .056)[st] / fein
    K = [.02]
    for k in (-1, 1):
        vor = -.06 if k == s else .03
        K += [('k', (k * .07, 0, .47), (k * .155, vor, .26), .080, .058), ('k', (k * .155, vor + .01, .25), (k * .175, vor * .4 + .02, .06), .056, .036), ('e', (k * .18, vor * .4 - .03, .024), (.042, .078, .026))]
    K += [('e', (0, 0, .50), (.125, .095, .075)), ('e', (0, -.02, .575), (.115, .100, .075)), ('e', (0, 0, .69), (.155, .098, .100)), .012, ('e', (.066, -.068, .705), (.068, .040, .050)), ('e', (-.066, -.068, .705), (.068, .040, .050)),
          .03, ('k', (0, 0, .76), (0, -.02, .82), .064, .056), .012, ('e', (0, -.03, .868), (.064, .070, .078)), ('e', (0, -.070, .832), (.040, .034, .030)), ('e', (0, -.100, .866), (.020, .022, .018)), ('e', (.030, -.084, .892), (.030, .022, .012)), ('e', (-.030, -.084, .892), (.030, .022, .012)),
          .022, ('e', (s * .165, 0, .762), (.066, .060, .060)), ('k', (s * .16, 0, .765), (s * .300, .0, .785), .058, .050), ('k', (s * .300, 0, .785), (s * .315, -.05, .945), .050, .034), ('e', (s * .315, -.060, .985), (.044, .038, .044)),
          ('e', (-s * .165, 0, .762), (.066, .060, .060)), ('k', (-s * .165, 0, .755), (-s * .275, .02, .625), .060, .048), ('k', (-s * .275, .02, .625), (-s * .235, -.11, .515), .048, .034), ('e', (-s * .225, -.135, .500), (.042, .044, .036))]
    haut_netz(N, K, h, .02, haut, pl)
    # Haar: beim Nio ein Knoten, bei Wind- und Donnergott wild nach oben gesträubt; dazu Bart und Brauen
    H = [.010, ('e', (0, .002, .902), (.072, .072, .062))]
    H += [('k', (0, 0, .95), (0, .01, 1.0), .030, .026), ('e', (0, .01, 1.015), (.036, .036, .028))] if art == 'nio' else [('k', (.045 * math.cos(a), .02 + .02 * math.sin(3 * a), .92), (.115 * math.cos(a), .02 + .04 * math.sin(2 * a), .93 + .105 * math.sin(a) + .02), .030, .008) for a in [math.radians(-10 + 25 * k) for k in range(9)]]
    haut_netz(N, H, h, .012, haar, pl)
    T = [.02, ('k', (0, -.005, .525), (0, .005, .43), .128, .160), ('k', (.09, -.02, .44), (.150, -.05, .275), .092, .072), ('k', (-.09, -.02, .44), (-.150, .02, .275), .092, .072), ('k', (0, .06, .45), (.05, .13, .22), .08, .04)]
    T += [.006] + [('k', (.16 * math.sin(a), -.135 * math.cos(a), .46), (.205 * math.sin(a), -.155 * math.cos(a), .235 + .03 * math.cos(5 * a)), .020, .026) for a in [math.radians(-95 + 38 * k) for k in range(6)]]
    haut_netz(N, T, h, .025, tuch, pl)
    if art == 'fujin':  # Windsack: ein dicker Bogen über den Kopf, an beiden Enden gefasst
        B = [.02] + [('k', (.32 * math.cos(a), .09, .80 + .30 * math.sin(a)), (.32 * math.cos(b), .09, .80 + .30 * math.sin(b)), .035 + .045 * math.sin(a), .035 + .045 * math.sin(b)) for a, b in [(math.pi * k / 8, math.pi * (k + 1) / 8) for k in range(8)]]
        haut_netz(N, B, h, .012, schal, pl)
    else:  # wehender Schal als gewelltes Band: Bogen hinter den Schultern, Enden fallen seitlich herab
        n = (22, 9)[st]
        L = []
        for i in range(n + 1):
            t = -1 + 2 * i / n
            a = math.pi / 2 - t * math.radians(118) / .72 if abs(t) < .72 else None
            if a is not None:
                p, q = (.31 * math.cos(a), .80 + .30 * math.sin(a)), (math.cos(a), math.sin(a))
            else:
                u, k = (abs(t) - .72) / .28, math.copysign(1, t)
                p, q = (k * (.274 + .07 * math.sin(u * 5)), .66 - .42 * u), (k, .25 * math.cos(u * 5))
            f = .034 + .006 * math.sin(9 * t)
            yy = .10 + .025 * math.sin(7 * t)
            L.append(((p[0] - q[0] * f, yy - .012, p[1] - q[1] * f), (p[0] + q[0] * f, yy + .012, p[1] + q[1] * f)))
        for (a, b), (c, d) in zip(L, L[1:]):
            N.flaeche([a, b, d, c], schal, plan=pl[2])
            N.flaeche([a, c, d, b], schal, plan=pl[3])
    if art == 'raijin':  # acht Trommeln auf dem Kranz
        for k in range(8):
            a = math.radians(-45 + 270 * k / 7)
            m = (.36 * math.cos(a), .08, .80 + .35 * math.sin(a))
            n, r = (10, 6)[st], .066
            v = [(m[0] + r * math.cos(2 * math.pi * i / n), m[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            N.flaeche([(p, m[1] - .04, q) for p, q in v], 'gold')
            for i in range(n):
                (p, q), (u, w) = v[i], v[(i + 1) % n]
                N.flaeche([(p, m[1] + .03, q), (u, m[1] + .03, w), (u, m[1] - .04, w), (p, m[1] - .04, q)], tuch)
    N.strecke(gross, gross, gross, ab=ab)
    N.drehe(dreh, ab=ab)
    N.schiebe(x, y, z, ab=ab)


def drachengott(N, x, y, z, gross, st, dreh=0., seite=1, haut='holz', tuch='robe', schurz='schurz', haar='haar', schein='schein'):
    """Ruhig stehender Drachengott (Tenryu, Kinryu an der Rückseite des Kaminarimon): langes Gewand, eine Hand erhoben, in der anderen eine silberne Kugel, runder goldener Schein"""
    if st:
        return
    ab, s, h = N.marke(), seite, .030
    haut_netz(N, [.02, ('e', (0, -.01, .70), (.098, .070, .105)), ('k', (-.085, 0, .755), (.085, 0, .755), .046, .046), ('k', (0, 0, .78), (0, -.01, .83), .036, .032), .012, ('e', (0, -.018, .880), (.050, .056, .064)), ('e', (0, -.070, .872), (.011, .012, .014)),
                  ('k', (s * .125, .0, .755), (s * .165, .01, .625), .036, .030), ('k', (s * .165, .01, .625), (s * .180, -.10, .565), .028, .022), ('e', (s * .180, -.130, .562), (.026, .034, .018)),
                  ('k', (-s * .125, .0, .755), (-s * .170, .02, .630), .036, .030), ('k', (-s * .170, .02, .630), (-s * .185, -.06, .735), .028, .020), ('e', (-s * .188, -.068, .775), (.026, .014, .036)),
                  ('e', (.045, -.035, .018), (.030, .062, .018)), ('e', (-.045, -.035, .018), (.030, .062, .018))], h, .015, haut)
    haut_netz(N, [.02, ('k', (.040, 0, .50), (.050, .0, .06), .080, .070), ('k', (-.040, 0, .50), (-.050, .0, .06), .080, .070), ('k', (.085, .03, .45), (.115, .05, .06), .035, .030), ('k', (-.085, .03, .45), (-.115, .05, .06), .035, .030)], h, .02, tuch)
    haut_netz(N, [.02, ('e', (0, -.005, .575), (.108, .080, .038)), ('k', (.050, -.012, .56), (.060, -.012, .42), .080, .078), ('k', (-.050, -.012, .56), (-.060, -.012, .42), .080, .078)], h, .02, schurz)
    haut_netz(N, [.012, ('e', (0, .010, .905), (.058, .056, .052)), ('e', (0, .0, .962), (.026, .026, .020)), ('k', (.050, .012, .89), (.056, .010, .76), .018, .014), ('k', (-.050, .012, .89), (-.056, .010, .76), .018, .014)], h * .8, .012, haar)
    m, r = (s * .180, -.135, .612), .036
    for k in range(4):
        a, b = math.pi * k / 4 - math.pi / 2, math.pi * (k + 1) / 4 - math.pi / 2
        for i in range(8):
            u, v = math.pi * i / 4, math.pi * (i + 1) / 4
            p = lambda q, w: (m[0] + r * math.cos(q) * math.cos(w), m[1] + r * math.cos(q) * math.sin(w), m[2] + r * math.sin(q))
            N.flaeche([p(a, u), p(a, v), p(b, v), p(b, u)][0 if k else 1:] if k in (0,) else [p(a, u), p(a, v), p(b, v), p(b, u)][:3 if k == 3 else 4], 'silber', plan=False)
    k = [(math.cos(math.pi * i / 12), math.sin(math.pi * i / 12)) for i in range(24)]
    N.flaeche([(c * .155, .070, .895 + e * .155) for c, e in k], schein, uv=[(.5 + .488 * c, .5 + .488 * e) for c, e in k])
    N.flaeche([(-c * .155, .075, .895 + e * .155) for c, e in k], 'gold')
    N.strecke(gross, gross, gross, ab=ab)
    N.drehe(dreh, ab=ab)
    N.schiebe(x, y, z, ab=ab)


def zuijin(N, x, y, z, gross, st, dreh=0., gewand='schwarz', haut='haut'):
    """Sitzender Leibwächter eines Schreintors (Zuijin): weites dunkles Hofgewand mit abstehenden Ärmeln, helle Hose, Kappe. Größe = Sitzhöhe"""
    if st == 2:
        return
    ab, h = N.marke(), (.055, .11)[st]
    haut_netz(N, [.03, ('e', (0, 0, .46), (.20, .15, .26)), ('k', (.16, -.03, .58), (.42, -.10, .40), .10, .085), ('k', (-.16, -.03, .58), (-.42, -.10, .40), .10, .085), ('k', (.40, -.10, .42), (.52, -.05, .30), .075, .05), ('k', (-.40, -.10, .42), (-.52, -.05, .30), .075, .05), ('e', (0, .02, .955), (.060, .070, .055)), ('k', (0, .06, .97), (0, .11, 1.10), .022, .016)], h, .03, gewand)
    haut_netz(N, [.03, ('k', (.10, -.02, .20), (.26, -.26, .16), .12, .10), ('k', (-.10, -.02, .20), (-.26, -.26, .16), .12, .10), ('k', (.26, -.26, .16), (.20, -.28, -.02), .09, .07), ('k', (-.26, -.26, .16), (-.20, -.28, -.02), .09, .07)], h, .03, 'weiss')
    haut_netz(N, [.015, ('e', (0, -.03, .86), (.070, .080, .095)), ('k', (0, 0, .74), (0, -.01, .80), .045, .045)], min(h, .06), .015, haut)
    N.strecke(gross, gross, gross, ab=ab)
    N.drehe(dreh, ab=ab)
    N.schiebe(x, y, z, ab=ab)
