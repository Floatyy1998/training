# Bautypen Japan: gewöhnliche Tempelhallen in vier Größen, Pagoden mit drei und fünf Geschossen, Tempeltor, Schreinhallen und der kleine Wegschrein. Bauteile in mark_teile_asien.py
# Damit Türen und Konsolen nicht gestreckt werden, gibt es je Größe ein eigenes Modell mit eigener Zahl der Felder; dehnen nur, was dazwischen fehlt (worldhalle.ts wählt aus).
# Schauseite nach -y, First entlang x, z oben, Meter; b und t messen die Traufe, denn die Umrisse der Karte sind aus der Luft gezeichnet. Aufruf wie mark_asien.py
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_teile_asien import (UNTEN, Dach, Gestellt, MalA, arbeite, feld, froschbein, gelaender, giebelwand, kanten, karahafu, konsole, konsolkranz, pagode, quaderz, rahmen, regenbogen, riegel, rindendach, ring, saeule, staebe, treppe, vordach)  # noqa: E402
from mark_asien_nara import _kofufarben  # noqa: E402
from mark_asien_kyoto import schreinfarben  # noqa: E402

nix = lambda *a, **k: None
DEHN = {'b': [.7, 1.45], 't': [.7, 1.45], 'h': [.7, 1.4]}


def lagen(felder):
    x = [-sum(felder) / 2]
    for f in felder:
        x.append(x[-1] + f)
    return x


def pfosten(N, x, y, z0, z1, r, mat):
    """Vierkantpfosten, die Maserung läuft hinauf"""
    b = N.mal.mats[mat]['breite']
    e = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
    for i, (a, c) in enumerate(zip(e, e[1:] + e[:1])):
        u = i * 2 * r / b
        N.flaeche([(*a, z0), (*c, z0), (*c, z1), (*a, z1)], mat, uv=[(z0 / b, u), (z0 / b, u + 2 * r / b), (z1 / b, u + 2 * r / b), (z1 / b, u)])


def wandfeld(N, a, b, z0, z1, art, st, zt, d=.11, holz='lack'):
    """Ein Feld zwischen zwei Säulen, von der Schwelle z0 bis unter den Kopfbalken z1; zt: Höhe des Sturzes. art: tuer (Brettertüren mit Füllungen), gitter (dunkles Klappgitter vor Papier),
    putz (weiß mit Riegel), fenster (Stabfenster über Putz), bretter, offen"""
    F, L = rahmen(a, b)
    w = L / 2 - .02
    f = lambda u0, u1, za, zb, m, v=0.: quaderz(N, F, u0, u1, v, v + .001, za, zb, m, 'hlrou')
    feld(N, a, b, zt, z1, 'weiss')
    if art == 'offen':
        return
    if art == 'putz' or st == 2 and art != 'tuer' and art != 'gitter':
        return feld(N, a, b, z0, zt, 'bretter' if art == 'bretter' else 'weiss')
    if art == 'bretter':
        feld(N, a, b, z0, zt, 'holz')
        n = round(L / .45)
        for k in range(1, n) if st == 0 else ():
            quaderz(N, F, -L / 2 + L * k / n - .02, -L / 2 + L * k / n + .02, 0, .02, z0, zt, 'balken', 'hou')
        return
    if art == 'fenster':
        zu = z0 + (zt - z0) * .38
        feld(N, a, b, z0, zt, 'weiss')
        m = min(w - .25, .95)
        f(-m, m, zu + .1, zt - .2, 'dunkel', .02)
        for u in (-m, m):
            quaderz(N, F, u - .07, u + .07, 0, .12, zu, zt - .1, holz, 'h')
        for z in (zu, zt - .2):
            quaderz(N, F, -m, m, 0, .12, z, z + .12, holz, 'hlr')
        p = lambda u: (F[0] - F[3] * u, F[1] + F[2] * u)
        staebe(N, p(-m + .07), p(m - .07), zu + .12, zt - .2, 'gitterholz', st, t=.17, d=.05, vor=.08)
        return
    if art == 'gitter':  # Shitomi: Gitter aus feinen Leisten vor hellem Papier, unten und oben je ein Flügel
        f(-w, w, z0, zt, 'papierwand', .01)
        zm = z0 + (zt - z0) * .46
        for za, zb in ((z0, zm - .03), (zm + .03, zt)):
            for u in (-w, w - .09):
                quaderz(N, F, u, u + .09, 0, .08, za, zb, holz, 'hou')
            for z in (za, zb - .09):
                quaderz(N, F, -w, w, 0, .08, z, z + .09, holz, 'hlr')
            if st == 0:
                n, m = max(4, round(2 * w / .24)), max(3, round((zb - za) / .24))
                for k in range(1, n):
                    u = -w + 2 * w * k / n
                    quaderz(N, F, u - .022, u + .022, .01, .06, za + .09, zb - .09, holz, 'hou')
                for k in range(1, m):
                    z = za + (zb - za) * k / m
                    quaderz(N, F, -w, w, .01, .05, z - .022, z + .022, holz, 'hlr')
        if st:
            f(-w, w, z0, zt, 'gitterfern', .03)
        return
    # Türen: zwei oder vier Flügel mit Rahmen und Füllungen
    n = 4 if L > 3. else 2
    f(-w, w, z0, zt, 'bretter' if art == 'hell' else 'holz', .01)
    for k in range(n) if st < 2 else ():
        u0, u1 = -w + 2 * w * k / n, -w + 2 * w * (k + 1) / n
        for u in (u0, u1 - .09):
            quaderz(N, F, u, u + .09, 0, d * .6, z0, zt, holz, 'hou')
        zz = (0., .30, .42, .80, 1.) if st == 0 else (0., .42, 1.)
        for t in zz:
            z = z0 + (zt - z0 - .10) * t
            quaderz(N, F, u0 + .09, u1 - .09, 0, d * .5, z, z + .10, holz, 'hlr')
        if st == 0:  # oben ein durchbrochenes Feld mit Papier
            f(u0 + .09, u1 - .09, z0 + (zt - z0 - .10) * .42 + .10, z0 + (zt - z0 - .10) * .80, 'papierwand', .02)
            for j in range(1, 5):
                u = u0 + .09 + (u1 - u0 - .18) * j / 5
                quaderz(N, F, u - .015, u + .015, .02, .045, z0 + (zt - z0 - .10) * .42 + .10, z0 + (zt - z0 - .10) * .80, holz, 'hou')


def _halle(M, st, name, fx, fy, zf, H, ue, hoch, vorn, seite, hinten, r=.16, stufen=1, sp=.32, block=.26, hs=.26, sturz=.70, dg=None, ein=.8, auf=.5, hohl=.26, kohai=None, umgang=1.1, sockel=(1.2, .35), haut='ziegel', karaha=None, first=(.42, .60), gel=True, koepfe='kopfholz', leiste='balken', rindenkw=None, dz=.0, spst=.32):
    """Halle mit Fußwalmdach. fx, fy: Feldbreiten vorn und an der Seite; zf: Fußboden, H: Oberkante der Säulen; ue: Dachüberstand; hoch: Anstieg des Dachs; vorn, seite, hinten: Wandart je Feld;
    stufen: Stufen der Konsolen; kohai: (Zahl der Mittelfelder, Tiefe) des vorgezogenen Dachs über der Treppe; umgang: Breite der Holzveranda; sockel: (Überstand, Höhe) der Steinplatte"""
    N = M.netz('%s%d' % (name, st))
    rg = riegel if st < 2 else nix
    X, Y = lagen(fx), lagen(fy)
    ax, ay = X[-1], Y[-1]
    A, B = ax + ue, ay + ue
    so, sh = sockel
    # Steinplatte, darauf Pfosten der Veranda
    px, py = ax + max(umgang, 0) + so, ay + max(umgang, 0) + so
    N.quader(-px, -py, UNTEN, px, py, sh, 'stein', ohne='u')
    qx, qy = px + .025, py + .025  # etwas vor der Platte, sonst liegen beide Steinflächen in einer Ebene
    for u, v, q, w in ((-qx, -qy, qx, -py + .45), (-qx, py - .45, qx, qy), (-qx, -py + .45, -px + .45, py - .45), (px - .45, -py + .45, qx, py - .45)) if st == 0 else ():
        N.quader(u, v, sh - .16, q, w, sh + .03, 'stein', ohne='u')  # Randsteine
    if umgang:
        g = umgang
        N.quader(-ax - g, -ay - g, zf - .14, ax + g, ay + g, zf - .02, 'bretter', ohne='' if st == 0 else 'u')
        for a, b in kanten(ring(ax + g - .06, ay + g - .06)):
            rg(N, a, b, zf - .34, zf - .13, .13, 'balken')
        for (a, b), F_ in zip(kanten(ring(ax + g - .2, ay + g - .2)), (fx, fy, fx, fy)):
            F, L = rahmen(a, b)
            n = max(2, len(F_) + (1 if L / len(F_) > 3.4 else 0))
            for k in range(n + 1) if st < 2 else ():
                u = -L / 2 + L * k / n
                quaderz(N, F, u - .075, u + .075, -.075, .075, sh, zf - .13, 'balken', 'uo')
        feld_ = kanten(ring(ax - .02, ay - .02))
        for a, b in feld_:  # weißer Putz oder Dunkel unter dem Boden
            feld(N, a, b, sh, zf, 'dunkel')
        if gel and st < 2:
            kw = kohai[0] if kohai else 1
            m = len(fx) // 2 - kw // 2
            xo = X[len(fx) - m]
            gx, gy = ax + g - .10, ay + g - .10
            for a, b in (((xo + .1, -gy), (gx, -gy)), ((gx, -gy), (gx, gy)), ((gx, gy), (-gx, gy)), ((-gx, gy), (-gx, -gy)), ((-gx, -gy), (-xo - .1, -gy))):
                F, L = rahmen(a, b)
                for zz, d, hh in ((.62, .08, .08), (.36, .055, .055), (0., .10, .09)):
                    quaderz(N, F, -L / 2 - (.18 if zz else 0), L / 2 + (.18 if zz else 0), -d / 2, d / 2, zf + zz, zf + zz + hh, 'balken')
                n = max(1, round(L / 1.7))
                for k in range(n + 1) if st == 0 else ():
                    u = -L / 2 + L * k / n
                    quaderz(N, F, u - .045, u + .045, -.045, .045, zf + .08, zf + .62, 'balken', 'ou')
    # Säulen
    for i, x in enumerate(X):
        for y in Y:
            if (i in (0, len(X) - 1) or y in (Y[0], Y[-1])) and (st < 2 or y == Y[0] or (abs(x) > ax - .01 and abs(y) > ay - .01)):
                saeule(N, x, y, zf - .02, H, r, st, fuss=None, kissen=not umgang, n=(10, 6, 4)[st])
    # Wände
    zt = zf + (H - zf) * sturz
    for s, (a, b) in enumerate(kanten(ring(ax, ay))):
        F0, L = rahmen(a, b)
        Q, arten = (X, Y, X, Y)[s], (vorn, seite, hinten, seite)[s]
        arten = arten if s != 3 else arten[::-1]
        for i, (u0, u1) in enumerate(zip(Q, Q[1:])):
            p = lambda u: (F0[0] - F0[3] * u, F0[1] + F0[2] * u)
            wandfeld(N, p(u0), p(u1), zf, H, arten[i], st, zt)
        rg(N, a, b, zf - .02, zf + .16, .24, 'lack')
        rg(N, a, b, zt - .08, zt + .12, .26, 'lack')
        rg(N, a, b, H - .26, H, .20, 'lack')
        if s and st < 2 and arten[0] != 'tuer':
            rg(N, a, b, zf + (zt - zf) * .38 - .08, zf + (zt - zf) * .38 + .06, .23, 'lack')
        if st == 2:
            feld(N, a, b, zt - .1, zt + .15, 'lack', vor=.04)
    # Konsolen und Dach
    v, zp = konsolkranz(N, X, Y, H, stufen, st, sp=sp, m=block, hs=hs, whoch=hs * 2.1, gold=None, rippen=False, quer=min(block * 2.1, min(fx) * .3), mat='balken', weiss='traufholz')
    fl = .42
    z0 = zp + .42 - .042 * ue - .30 * max(0., (1 - fl) * ue - v) + dz
    kw = dict(dg=dg or min(B * .36, 3.2), ein=ein, hohl=hohl, auf=auf, lauf=min(A, B) * .8, weit=.18, ue=ue, haut=haut, rinde=haut != 'ziegel', dick=.10 if haut == 'ziegel' else .22)
    D = Dach(N, st, A, B, z0, hoch, 'irimoya', **kw)
    if kohai:
        D.luecke = X[len(fx) - (len(fx) - kohai[0]) // 2] + .95
    if haut == 'ziegel':
        D.decke().traufe(leiste=leiste, koepfe=koepfe, holz='balken', unter='traufholz', spitze=None, echt=(0,), sp=spst, fl=fl)
        D.firste(hb=first[0], hh=first[1], gb=.27, gh=.24, ende=.25)
        D.giebel(feld='weiss', holz='lack', brett=.42, zier='balken', unter='balken')
    else:
        rindendach(D, holz='balken', koepfe=koepfe, sp=spst, echt=(0,), first=first, **(rindenkw or {}))
    # Vordach über der Treppe
    if kohai:
        n, tief = kohai
        m = (len(fx) - n) // 2
        xs = X[m:len(X) - m]
        W = xs[-1] + .95
        yk = -B - tief + 1.0
        P = vordach(D, W, tief, leiste='balken', holz='balken', sp=.32, dick=.40, brett='lack', bis=.8, first=haut == 'ziegel')
        zk = P(xs[-1], -tief + 1.0)[2] - .62  # Oberkante der Pfette
        if st < 2:
            for x in xs:
                pfosten(N, x, yk, sh - .3, zk - .60, r * .95, 'lack')
                N.quader(x - .27, yk - .27, UNTEN, x + .27, yk + .27, sh - .12, 'stein', ohne='u')
                konsole(N, (x, yk, 0, -1), zk - .62, 0, st, m=.24, hs=.22, quer=.55, mat='balken')
                P0 = [(x, yk, zk - .95), (x, -ay, zk - .35)]  # Verbindungsbalken zur Halle
                for (xa, ya, za), (xb, yb, zb) in zip(P0, P0[1:]):
                    for sx in (-1, 1):
                        q = [(xa + sx * .10, ya, za - .16), (xb + sx * .10, yb, zb - .16), (xb + sx * .10, yb, zb + .16), (xa + sx * .10, ya, za + .16)]
                        N.flaeche(q if sx > 0 else q[::-1], 'balken')
                    N.flaeche([(xa - .10, ya, za - .16), (xb - .10, yb, zb - .16), (xb + .10, yb, zb - .16), (xa + .10, ya, za - .16)], 'balken')
                    N.flaeche([(xa + .10, ya, za + .16), (xb + .10, yb, zb + .16), (xb - .10, yb, zb + .16), (xa - .10, ya, za + .16)], 'balken')
            for xa, xb in zip(xs, xs[1:]):
                regenbogen(N, (xa, yk), (xb, yk), zk - 1.22, zk - .84, .22, 'balken', zier='weiss' if st == 0 else None)
                froschbein(N, ((xa + xb) / 2, yk, 0, -1), .95, .52, zk - .85, 'lack', None) if st == 0 else None
            for sx in (-1, 1):  # Balkenköpfe an den Enden
                quaderz(N, (sx * (xs[-1] + .32), yk, 0, -1), -.18, .18, -.10, .10, zk - 1.18, zk - .90, 'balken')
        rg(N, (xs[0], yk), (xs[-1], yk), zk - .12, zk + .10, .22, 'balken', lang=.7)
        # Treppe aus Holz hinauf zur Veranda
        yt = -ay - max(umgang, .1)
        if zf - sh > .25:
            treppe(N, (0., yt, 0, -1), xs[-1] - .35, min(1.9, (zf - sh) * 1.7), sh, zf - .02, st, mat='bretter', wange=0, steig=.2)
            for sx in (-1, 1) if st < 2 else ():  # Wangen aus Bohlen
                t = min(1.9, (zf - sh) * 1.7)
                u0, u1 = sorted((sx * (xs[-1] - .42), sx * (xs[-1] - .30)))
                q = [(yt, sh), (yt - t, sh), (yt - t, sh + .14), (yt, zf + .10)]
                for u, um in ((u0, 0), (u1, 1)):
                    s_ = [(u, y, z) for y, z in q]
                    N.flaeche(s_[::-1] if um else s_, 'balken')
                for (y0, za), (y1, zb) in zip(q[1:], q[2:]):
                    N.flaeche([(u0, y0, za), (u1, y0, za), (u1, y1, zb), (u0, y1, zb)], 'balken')
        treppe(N, (0., -py, 0, -1), xs[-1] + .3, .7, 0., sh, st, wange=0) if sh > .3 else None
        # Opferkasten vor der Tür
        if st < 2:
            N.quader(-.75, -ay - .62, zf - .02, .75, -ay - .12, zf + .55, 'lack', ohne='u')
            N.quader(-.68, -ay - .56, zf + .551, .68, -ay - .18, zf + .56, 'dunkel', ohne='uswno') if st == 0 else None
            if st == 0:
                for k in range(9):
                    N.quader(-.66 + .16 * k, -ay - .58, zf + .55, -.62 + .16 * k, -ay - .16, zf + .59, 'balken', ohne='u')
    if karaha:  # geschwungener Giebel über dem Eingang der Schreinhalle
        w, h, tief = karaha
        karahafu(N, (0., -B - tief, 0, -1), w, tief + 2.4, z0 - .1, h, st, haut=haut, holz='balken', dick=.28, gold='gold', feldmat='balken', brett=.36, ein=1.2, frosch='balken', stirn='lack', leiste='balken')
    N.masse_ = (A, B, z0 + hoch)
    return N


# ---------- Tempelhallen ----------
def _klein(M, st):
    """Drei mal drei Felder: Andachtshalle eines Stadtviertels"""
    return _halle(M, st, 'tempel_klein', (2.3, 2.8, 2.3), (2.0, 2.0, 2.0), .95, 3.75, 1.75, 3.5, ('gitter', 'tuer', 'gitter'), ('gitter', 'putz', 'putz'), ('putz', 'putz', 'putz'), r=.13, stufen=0, hs=.22, block=.22, kohai=(1, 1.5), umgang=.9, sockel=(.45, .25), koepfe='holz', first=(.34, .48), auf=.38, hohl=.24, dg=2.0, ein=.6, spst=.28)


def _mittel(M, st):
    """Fünf mal vier Felder: Haupthalle eines gewöhnlichen Tempels"""
    return _halle(M, st, 'tempel_mittel', (2.4, 2.6, 3.5, 2.6, 2.4), (2.6, 2.6, 2.6, 2.6), 1.15, 4.75, 2.5, 5.5, ('gitter', 'gitter', 'tuer', 'gitter', 'gitter'), ('gitter', 'tuer', 'fenster', 'putz'), ('putz', 'putz', 'tuer', 'putz', 'putz'), r=.17, stufen=1, kohai=(1, 1.9), umgang=1.25, sockel=(.6, .35), dg=3.0)


def _breit(M, st):
    """Sieben mal vier Felder, deutlich breiter als tief"""
    return _halle(M, st, 'tempel_breit', (2.5, 2.7, 2.9, 3.6, 2.9, 2.7, 2.5), (2.7, 2.7, 2.7, 2.7), 1.15, 4.9, 2.7, 5.9, ('fenster', 'gitter', 'tuer', 'tuer', 'tuer', 'gitter', 'fenster'), ('gitter', 'putz', 'fenster', 'putz'), ('putz', 'putz', 'putz', 'tuer', 'putz', 'putz', 'putz'), r=.18, stufen=1, kohai=(1, 1.9), umgang=1.3, sockel=(.7, .4), koepfe='holz', dg=2.9)


def _gross(M, st):
    """Neun mal sieben Felder: Haupthalle eines Haupttempels"""
    return _halle(M, st, 'tempel_gross', (3.1, 3.2, 3.3, 3.6, 4.4, 3.6, 3.3, 3.2, 3.1), (3.4, 3.4, 3.4, 3.4, 3.4, 3.4, 3.4), 1.9, 7.3, 4.0, 11.6, ('gitter', 'gitter', 'gitter', 'tuer', 'tuer', 'tuer', 'gitter', 'gitter', 'gitter'), ('gitter', 'tuer', 'putz', 'fenster', 'putz', 'fenster', 'putz'), ('putz', 'fenster', 'putz', 'putz', 'tuer', 'putz', 'putz', 'fenster', 'putz'), r=.27, stufen=2, sp=.42, block=.34, hs=.34, kohai=(3, 3.0), umgang=2.0, sockel=(.9, .6), dg=5.6, ein=1.2, auf=.8, first=(.62, 1.0), spst=.38, hohl=.30)


# ---------- Schreine ----------
def strohseil(N, y, z, w, st, r=.075, vorn=-1):
    """Strohseil (Shimenawa), in der Mitte durchhängend und dicker, mit weißen Papierstreifen; vorn: -1 Schauseite nach -y"""
    if st == 2:
        return
    n = 14 if st == 0 else 5
    zs = lambda t: z - .16 * w * (1 - t * t)
    for i in range(n):
        t0, t1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
        tm = (t0 + t1) / 2
        q = r * (1.5 - .9 * abs(tm))
        p = [(t * w, y + math.cos(a) * q, zs(t) + math.sin(a) * q) for t in (t0, t1) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
        for k in range(4):
            j = (k + 1) % 4
            N.flaeche([p[k], p[j], p[4 + j], p[4 + k]], 'stroh')
        if i % 4 == 2 and st == 0:  # gezackte Papierstreifen
            for k in range(3):
                x0, zz = tm * w + .035 * k, zs(tm) - q - .17 * k
                for a, b in (((x0 - .055, y - .014), (x0 + .055, y - .014)), ((x0 + .055, y - .006), (x0 - .055, y - .006))):
                    feld(N, a, b, zz - .17, zz, 'weiss', plan=False)


def _schrein(M, st):
    """Gebetshalle (Haiden) aus unbemaltem Holz mit Kupferdach: fünf mal drei Felder, vorn offen, Strohseil, Glocke"""
    N = _halle(M, st, 'schrein', (2.1, 2.2, 2.9, 2.2, 2.1), (2.2, 2.2, 2.2), .95, 4.0, 1.9, 4.1, ('gitter', 'gitter', 'tuer', 'gitter', 'gitter'), ('gitter', 'bretter', 'bretter'), ('bretter', 'bretter', 'tuer', 'bretter', 'bretter'), r=.15, stufen=0, hs=.24, block=.24, kohai=(1, 1.9), umgang=1.05, sockel=(.5, .3), haut='kupferdach', first=None, auf=.42, hohl=.36, dg=2.2, ein=.65, koepfe='gold', spst=.26, rindenkw=dict(w=.08, h=.10))
    strohseil(N, -8.0, 3.35, 1.35, st)
    if st == 0:  # Glocke mit Seil
        N.dreh([(0., 3.42), (.10, 3.40), (.15, 3.30), (.15, 3.20), (.05, 3.12)], 'gold', n=8, mitte=(0., -7.1))
        N.quader(-.03, -7.13, 1.5, .03, -7.07, 3.15, 'latz', ohne='uo')
    return N


def _schrein_gross(M, st):
    """Große Gebetshalle mit geschwungenem Giebel über dem Eingang, Rindendach"""
    N = _halle(M, st, 'schrein_gross', (2.6, 2.8, 2.9, 4.2, 2.9, 2.8, 2.6), (2.9, 2.9, 2.9, 2.9), 1.15, 4.9, 2.6, 6.2, ('gitter', 'gitter', 'gitter', 'tuer', 'gitter', 'gitter', 'gitter'), ('gitter', 'bretter', 'gitter', 'bretter'), ('bretter', 'bretter', 'bretter', 'tuer', 'bretter', 'bretter', 'bretter'), r=.19, stufen=1, sp=.34, hs=.27, block=.27, kohai=(1, 2.6), umgang=1.4, sockel=(.8, .4), haut='rinde', first=(.52, .66), auf=.6, hohl=.36, dg=3.2, ein=.9, koepfe='gold', spst=.30, rindenkw=dict(w=.095, h=.115))
    strohseil(N, -11.3, 3.75, 2.0, st, r=.12)
    return N


def _nagare(N, st, X, Y, zf, H, ue, hoch, vor, r, haut, holz, wand, sockel, dick=.26, first=(.40, .48), giebelein=1.1, gold='gold', zier=True, sp=.24):
    """Haupthalle in der Nagare-Art: Satteldach, das vorn weit über die Treppe hinausläuft. Säulen X, Y (Wände), davor die Pfosten des Vordachs"""
    rg = riegel if st < 2 else nix
    ax, ay = X[-1], Y[-1]
    g, sh = .75 * ue, sockel
    N.quader(-ax - g - .25, -ay - ue - vor + .3, UNTEN if sockel > .1 else -.4, ax + g + .25, ay + g + .2, sh, 'stein', ohne='u')
    N.quader(-ax - g, -ay - g, zf - .11, ax + g, ay + g * .6, zf - .02, holz)
    N.quader(-ax, -ay, sh, ax, ay, zf - .1, wand, ohne='uo')
    for x in X:
        for y in Y:
            if abs(x) > ax - .01 or abs(y) > ay - .01:
                saeule(N, x, y, zf - .02, H, r, st, fuss=None, kissen=False, n=(10, 6, 4)[st], mat=holz)
    for x in (-ax - g + .1, *X, ax + g - .1) if st < 2 else ():
        quaderz(N, (x, -ay - g + .1, 0, -1), -r * .6, r * .6, -r * .6, r * .6, sh, zf - .1, holz, 'uo')
    zt = zf + (H - zf) * .72
    for s, (a, b) in enumerate(kanten(ring(ax, ay))):
        F0, L = rahmen(a, b)
        Q = (X, Y)[s % 2]
        for i, (u0, u1) in enumerate(zip(Q, Q[1:])):
            p = lambda u: (F0[0] - F0[3] * u, F0[1] + F0[2] * u)
            m = i == (len(Q) - 2) / 2
            if s == 0 and (m or len(Q) < 4) and st < 2:  # Flügeltür
                feld(N, p(u0), p(u1), zf, H, wand)
                F, l = rahmen(p(u0), p(u1))
                w = l / 2 - r - .02
                quaderz(N, F, -w, w, 0, r * .5, zf + .1, zt, 'tuerholz', 'hu')
                quaderz(N, F, -.02 * l, .02 * l, r * .5, r * .7, zf + .1, zt, holz, 'hu')
                for z in (zf + .25 * (zt - zf), zf + .78 * (zt - zf)) if st == 0 else ():
                    for k in (-1, 1):
                        quaderz(N, F, k * w * .55 - w * .4, k * w * .55 + w * .4, r * .5, r * .56, z, z + .04 * (zt - zf), gold, 'h')
            else:
                feld(N, p(u0), p(u1), zf, H, wand)
        for z0, h in ((zf - .02, r), (zt, r * .9), (H - r, r)):
            rg(N, a, b, z0, z0 + h, r * 1.7, holz)
    # Dach
    zw = H + r * 1.6
    A, B = ax + giebelein, ay + ue
    t_ = (ue - r) / B
    z0 = zw + .14 + dick - hoch * (.58 * t_ + .42 * t_ * t_)  # die Dachhaut liegt samt ihrer Stärke auf der Wandpfette
    D = Dach(N, st, A, B, z0, hoch, 'kirizuma', ein=giebelein, hohl=.42, auf=.10, lauf=A * .9, ue=ue, haut=haut, rinde=True, dick=dick)
    D.decke().traufe(leiste=holz, koepfe='gold', holz=holz, sp=sp, echt=(2,) if st == 0 else False, w=sp * .30, h=sp * .34, folgt=True)
    D.firste(hb=first[0], hh=first[1], ende=.08, mat='kasten', kappe='kasten', nur=True)
    D.giebel(feld=wand, holz=holz, brett=dick * 1.3, unter=holz, zier=gold)
    P = vordach(D, A - .03, vor, leiste=holz, holz=holz, sp=sp, dick=dick, brett=holz, first=False, bis=ue * .5)
    giebelwand(D, -ay - .1, ay + .1, H - .06, mat=wand, balken=((r * 4, ay * .75),), dz=dick * .9, holz=holz)
    rg(N, (-ax, -ay), (ax, -ay), H, zw + .1, r * 1.6, holz, lang=giebelein * .8), rg(N, (ax, ay), (-ax, ay), H, zw + .1, r * 1.6, holz, lang=giebelein * .8)
    # Vordere Pfosten auf Steinen, Balken, Treppe
    yk = -B - vor * .45
    zk = P(0, -vor * .45)[2] - dick - .16 - sp * .6
    xs = (-ax, ax)
    for x in xs if st < 2 else ():
        pfosten(N, x, yk, sh, zk - r * 1.5, r, holz)
        N.quader(x - r * 1.5, yk - r * 1.5, sh - .02, x + r * 1.5, yk + r * 1.5, sh + r * .8, 'stein', ohne='u')
        quaderz(N, (x, yk, 0, -1), -r * 2.6, r * 2.6, -r * .8, r * .8, zk - r * 1.5, zk - r * .2, holz)
        for sx in (-1, 1):  # Balken zur Wand
            q = [(x + sx * r * .6, yk, zk - r * 4.4), (x + sx * r * .6, -ay, H - r * 3.2), (x + sx * r * .6, -ay, H - r * 1.4), (x + sx * r * .6, yk, zk - r * 2.4)]
            N.flaeche(q if sx > 0 else q[::-1], holz)
        N.flaeche([(x - r * .6, yk, zk - r * 4.4), (x - r * .6, -ay, H - r * 3.2), (x + r * .6, -ay, H - r * 3.2), (x + r * .6, yk, zk - r * 4.4)], holz)
        N.flaeche([(x + r * .6, yk, zk - r * 2.4), (x + r * .6, -ay, H - r * 1.4), (x - r * .6, -ay, H - r * 1.4), (x - r * .6, yk, zk - r * 2.4)], holz)
    rg(N, (xs[0], yk), (xs[1], yk), zk - r * .3, zk + r * 1.4, r * 1.5, holz, lang=giebelein * .8)
    rg(N, (xs[0], yk), (xs[1], yk), zk - r * 4.6, zk - r * 2.4, r * 1.3, holz, lang=r * 2)
    treppe(N, (0., -ay - g, 0, -1), ax * (.62 if len(X) > 2 else .8), (zf - sh) * 1.05, sh, zf - .02, st, mat=holz, wange=0, steig=.2 if zf > .8 else .12)
    # Geländer um die Veranda
    if st < 2 and zier:
        gx, gy, xo, hg = ax + g - .06, ay + g - .06, ax * (.62 if len(X) > 2 else .8) + .1, .62 * min(1., zf)
        for a, b in (((xo, -gy), (gx, -gy)), ((gx, -gy), (gx, ay)), ((-gx, ay), (-gx, -gy)), ((-gx, -gy), (-xo, -gy))):
            F, L = rahmen(a, b)
            for zz, d in ((hg, .07), (hg * .55, .05), (.04, .07)):
                quaderz(N, F, -L / 2 - .1, L / 2 + .1, -d / 2, d / 2, zf + zz - .04, zf + zz + d - .04, holz)
            n = max(1, round(L / 1.1))
            for k in range(n + 1) if st == 0 else ():
                u = -L / 2 + L * k / n
                quaderz(N, F, u - .035, u + .035, -.035, .035, zf, zf + hg, holz, 'ou')
    return D, A, B, yk, zk


def _schrein_rot(M, st):
    """Zinnoberrote Haupthalle mit Rindendach, drei Felder (Nagare-Art, wie an vielen Schreinen in Kyoto und Nara)"""
    N = Gestellt(M.netz('schrein_rot%d' % st), 0., 1.)  # Mitte der Traufe auf den Ursprung
    _, A, B, yk, zk = _nagare(N, st, (-2.9, -1.0, 1.0, 2.9), (-1.7, 1.7), 1.25, 3.9, 1.45, 2.9, 2.1, .13, 'rinde', 'lack', 'weiss', .30)
    strohseil(N, yk - .2, zk - .62, 2.3, st, r=.07)
    return N.N0


def _wegschrein(M, st, n=1):
    """Kleiner Schrein am Weg (Hokora): ein Häuschen in der Nagare-Art auf Steinsockel, davor zwei Fuchsfiguren aus Stein und ein kleines rotes Tor. Schauseite nach +y"""
    N = M.netz('wegschrein%d' % st)
    G = Gestellt(N, 0., -.15, 180.)
    G.quader(-.95, -.95, -.6, .95, .85, .28, 'stein', ohne='u')
    G.quader(-.72, -.55, .2, .72, .68, .72, 'stein', ohne='u')
    H_, k_ = Gestellt(N, 0., -.15, 180., .72), .19  # groß gebaut und verkleinert abgelegt
    T_ = H_.T
    H_.T = lambda p: T_((p[0] * k_, p[1] * k_, p[2] * k_))
    _nagare(H_, st, (-2.1, 2.1), (-1.2, 1.5), 1.3, 5.2, 1.7, 3.2, 2.1, .22, 'kupferdach', 'balken', 'bretter', .1, dick=.32, first=(.6, .6), giebelein=1.2, zier=False, sp=.42)
    strohseil(G, -.92, 1.55, .36, st, r=.024) if st == 0 else None
    for s in (-1, 1) if st < 2 else ():  # weiße Vasen, daneben Zweige
        G.dreh([(.035, .72), (.05, .80), (.025, .90), (.035, .93)], 'weiss', n=6, mitte=(s * .52, -.38))
    # kleines Tor davor
    y, w, h = -1.55, .62, 1.95
    for s in (-1, 1):
        G.dreh([(.055, -.2), (.05, h + .06)], 'lack', n=(8, 5, 4)[st], mitte=(s * w, y), zu=False)
        G.dreh([(.075, -.2), (.072, .22)], 'schwarz', n=(8, 5, 4)[st], mitte=(s * w, y), zu=False) if st < 2 else None
    k = (5, 2, 1)[st]
    for i in range(-k, k):
        u0, u1 = i / k, (i + 1) / k
        z = lambda u: h + .09 * abs(u) ** 2.4
        for a, b, d, mat in ((0., .10, .10, 'lack'), (.10, .16, .14, 'schwarz')):
            x0, x1 = u0 * (w + .30 + a), u1 * (w + .30 + a)
            P = lambda x, u, yy, zz: (x, y + yy, z(u) + zz)
            G.flaeche([P(x0, u0, -d / 2, a), P(x1, u1, -d / 2, a), P(x1, u1, -d / 2, b), P(x0, u0, -d / 2, b)], mat)
            G.flaeche([P(x1, u1, d / 2, a), P(x0, u0, d / 2, a), P(x0, u0, d / 2, b), P(x1, u1, d / 2, b)], mat)
            G.flaeche([P(x0, u0, -d / 2, b), P(x1, u1, -d / 2, b), P(x1, u1, d / 2, b), P(x0, u0, d / 2, b)], mat)
            G.flaeche([P(x0, u0, d / 2, a), P(x1, u1, d / 2, a), P(x1, u1, -d / 2, a), P(x0, u0, -d / 2, a)], mat)
            for ende, x, u in ((-k, x0, u0), (k - 1, x1, u1)):
                if i == ende:
                    q = [P(x, u, -d / 2, a), P(x, u, d / 2, a), P(x, u, d / 2, b), P(x, u, -d / 2, b)]
                    G.flaeche(q if ende > 0 or k == 1 and u > 0 else q[::-1], mat)
    G.quader(-w - .20, y - .035, h - .36, w + .20, y + .035, h - .27, 'lack')
    G.quader(-.09, y - .045, h - .27, .09, y + .045, h + .01, 'schwarz', ohne='uo') if st < 2 else None
    return N


def _schreinfarben(M, plan=False, **kw):
    """plan: unbemaltes, warm nachgedunkeltes Zypressenholz, sonst Zinnober"""
    _tempelfarben(M) if plan else schreinfarben(M, **kw)
    alt = dict(schmutz=.3, var=.12, streifen=.25, dichte=.8)
    if plan:
        M.foto('rinde', 'asien_hiwada', 1.4, einfarbig=True, hell=.085, farbe=(1.18, 1., .80), schmutz=.35, var=.16, streifen=.25, moos=.05, kante=0, dichte=.7, rau=1.)
        for n, h, f in (('lack', .185, (1.28, .98, .70)), ('balken', .18, (1.28, .98, .70)), ('holz', .15, (1.28, .98, .70)), ('bretter', .24, (1.22, .99, .76))):
            M.foto(n, 'PaintedWood009C' if n in ('lack', 'balken') else 'weathered_planks', 1.7, einfarbig=True, hell=h, farbe=f, moos=0, kante=.006, nk=.8, **alt)
        M.foto('sparren', 'asien_sparren', 1.28, einfarbig=True, hell=.16, farbe=(1.28, .98, .70), dichte=.35, schmutz=.1, var=.05, streifen=0, kante=0)
        M.foto('koepfe', 'asien_koepfe', 1.28, einfarbig=True, hell=.30, farbe=(1.45, 1., .30), dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
        M.farbton('kasten', (.050, .034, .026), rau=.6, schmutz=.2, var=.1, streifen=.1, kante=.003, dichte=.8)
        M.farbton('schwarz', (.016, .015, .015), rau=.45, schmutz=.2, var=.1, streifen=0, kante=.004, dichte=.8)
    else:
        M.farbton('tuerholz', (.50, .062, .024), rau=.7, schmutz=.2, var=.05, streifen=.05, kante=.003, dichte=1.)
    M.foto('kupferdach', 'asien_hiwada', 1.4, einfarbig=True, hell=.26, farbe=(.75, 1.07, .92), schmutz=.35, var=.16, streifen=.35, moos=0, kante=0, dichte=.6, rau=.75)
    M.farbton('kupfer', (.13, .27, .21), rau=.62, schmutz=.35, var=.16, streifen=.3, kante=.004, dichte=.9)
    M.farbton('stroh', (.50, .40, .22), rau=.95, schmutz=.2, var=.15, streifen=0, kante=0, dichte=1.)
    M.farbton('latz', (.55, .05, .04), rau=.9, schmutz=.1, var=.05, streifen=0, kante=0, dichte=1.)


def _wegfarben(M):
    _schreinfarben(M, True)
    M.farbton('tuerholz', (.16, .105, .065), rau=.8, schmutz=.2, var=.05, streifen=.05, kante=.003, dichte=1.5)
    M.foto('lack', 'PaintedWood009C', 1.6, einfarbig=True, hell=.135, farbe=(3.3, .42, .16), nk=.35, rau=.8, schmutz=.25, var=.1, streifen=.15, kante=.004, dichte=1.)


# ---------- Farben und Ausgabe ----------
def _dachfarben(M):
    # Dachziegel: acht Reihen je Kachel, ruhiges Schiefergrau, helle Einzelziegel selten
    M.dachreihen, blau = 8, (.96, 1., 1.08)
    M.foto('ziegel', 'asien_kawara8j', .34 * 8, einfarbig=True, hell=.105, nk=.7, farbe=blau, schmutz=.25, var=.12, streifen=.30, patina=.10, kante=0, dichte=.45, dreck=(.05, .05, .05))
    M.foto('first', 'asien_first', 1.12, einfarbig=True, hell=.095, farbe=blau, schmutz=.3, var=.10, streifen=.25, patina=.10, kante=0, dichte=.7, dreck=(.05, .05, .05))
    M.farbton('rand', tuple(.088 * c for c in blau), rau=.75, schmutz=.3, var=.16, streifen=.1, kante=.004, dichte=1.)


def _tempelfarben(M, **kw):
    _kofufarben(M, **kw)
    holz = dict(einfarbig=True, schmutz=.35, var=.20, streifen=.30, moos=0, kante=.008, dichte=.8, nk=.8)  # verwittert: braun mit Grau, nicht frisch gestrichen
    # Altes Holz, dunkelbraun: gemessen am Chion-in (Türen 61/44/42) und an der zweiten Halle (Türen in der Sonne 116/85/68); unter der Traufe fast schwarz (28/25/24)
    for n, h, f in (('lack', .050, (1.58, .84, .62)), ('balken', .050, (1.52, .85, .65)), ('holz', .036, (1.36, .91, .70)), ('bretter', .15, (1.12, .98, .84)), ('traufholz', .026, (1.36, .91, .70))):
        M.foto(n, 'PaintedWood009C' if n in ('lack', 'balken') else 'weathered_planks', 1.7, hell=h, farbe=f, **holz)
    alt = dict(schmutz=.12, var=.05, streifen=.05, kante=0, dichte=.7)
    M.foto('koepfe', 'asien_koepfe', 1.28, einfarbig=True, hell=.055, farbe=(1.12, 1., .86), dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    M.farbton('kopfholz', (.105, .090, .074), rau=.85, schmutz=.3, var=.15, streifen=0, kante=0, dichte=.6)
    M.foto('sparren', 'asien_sparren', 1.28, einfarbig=True, hell=.030, farbe=(1.36, .91, .70), dichte=.35, schmutz=.1, var=.05, streifen=0, kante=0)
    _dachfarben(M)
    M.farbton('dunkel', (.021, .017, .013), rau=.9, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25)
    M.farbton('papierwand', (.60, .55, .45), rau=.9, **alt)
    M.farbton('gitterholz', (.080, .046, .030), rau=.8, schmutz=.3, var=.1, streifen=.05, kante=0, dichte=.6)
    M.farbton('gitterfern', (.29, .25, .20), rau=.9, **alt)  # Holz und Papier aus der Ferne zusammen


def _baue(kennung, name, lib, aus, bau, farbe, b, t, h, hinweis, atlas=(2048, 1024, 512), gross=1.6, dehn=DEHN, vorn='-y'):
    M = MalA(kennung, lib, aus, name=name, art='typ', gross=gross, atlas=atlas)
    M.winkel = 40.
    farbe(M)
    for st in (0, 1, 2):
        M.stufe(st, bau(M, st), kaefig=(.06, .25, .7)[st])
    M.fertig(b=b, t=t, h=h, gleich=False, dehnbar=dehn, vorn=vorn, hinweis=hinweis)


HALLE = 'Schauseite -y gehört an die lange Seite des Umrisses; b und t sind die Traufe, das Vordach ragt vorn weiter heraus'


def tempel_klein(lib, aus):
    _baue('tempel_japan_klein', 'Kleine Tempelhalle, Japan', lib, aus, _klein, _tempelfarben, 10.9, 9.5, 9.1, HALLE + '; 3 Felder', atlas=(1024, 1024, 512))


def tempel_mittel(lib, aus):
    _baue('tempel_japan', 'Tempelhalle, Japan', lib, aus, _mittel, _tempelfarben, 18.5, 15.4, 12.8, HALLE + '; 5 Felder')


def tempel_breit(lib, aus):
    _baue('tempel_japan_breit', 'Breite Tempelhalle, Japan', lib, aus, _breit, _tempelfarben, 25.2, 16.2, 13.3, HALLE + '; 7 Felder')


def tempel_gross(lib, aus):
    _baue('tempel_japan_gross', 'Große Tempelhalle, Japan', lib, aus, _gross, _tempelfarben, 39., 31.8, 22.7, HALLE + '; 9 Felder')


SCHREIN = HALLE + '; Schrein'


def schrein(lib, aus):
    _baue('schrein', 'Gebetshalle eines Schreins, Japan', lib, aus, _schrein, lambda M: _schreinfarben(M, True), 15.3, 10.4, 9.1, SCHREIN)


def schrein_gross(lib, aus):
    _baue('schrein_gross', 'Große Gebetshalle eines Schreins, Japan', lib, aus, _schrein_gross, lambda M: _schreinfarben(M, True), 26., 16.8, 13.4, SCHREIN)


def schrein_rot(lib, aus):
    _baue('schrein_rot', 'Rote Haupthalle eines Schreins, Japan', lib, aus, _schrein_rot, _schreinfarben, 8., 8.4, 7.5, SCHREIN, atlas=(1024, 1024, 512))


def schrein_klein(lib, aus):
    _baue('schrein_klein', 'Kleiner Schrein am Weg, Japan', lib, aus, _wegschrein, _wegfarben, 1.9, 2.8, 2.6, 'Schauseite nach +y wie bei allem Kleinen am Weg (freiStelle)', atlas=(1024, 512, 256), gross=1.2, vorn='y')


# ---------- Pagoden ----------
def _pagode5(M, st):
    """Fünf Geschosse aus dunklem Holz mit weißem Putz, gut 32 m hoch, davon ein Drittel Spitze"""
    N = M.netz('pagode5%d' % st)
    N.quader(-4.6, -4.6, UNTEN, 4.6, 4.6, .8, 'stein', ohne='u')
    for a, b in kanten(ring(4.6, 4.6)) if st < 2 else ():
        treppe(N, rahmen(a, b)[0], 1.0, 1.2, 0., .8, st, wange=.25)
    ze, A, W, zf = (5.1, 8.75, 12.35, 15.85, 19.3), (5.6, 5.25, 4.9, 4.55, 4.25), (2.75, 2.5, 2.26, 2.04, 1.84), (.8, 6.75, 10.35, 13.95, 17.4)
    pagode(N, st, [(zf[i], W[i], ze[i] - 1.12 - zf[i], A[i], ze[i], 3.7 if i == 4 else 1.45) for i in range(5)], 9.6, konsolen=2, sp=.50, hs=.30, block=.24, balkon=.55, auf=.55, fenster='holz', oben_feld='holz', tuer='holz', hell='weiss', gold=None, gel='balken', whoch=.60, spb=1.2, spmat='patina', leiste='balken', koepfe='holz', unter='balken', spitze=None, hohl=.20, kon='balken')
    return N


def _pagode3(M, st):
    """Drei Geschosse, zinnoberrot, gut 21 m hoch"""
    N = M.netz('pagode3%d' % st)
    N.quader(-4.0, -4.0, UNTEN, 4.0, 4.0, .7, 'stein', ohne='u')
    treppe(N, (0., -4., 0, -1), 1.0, 1.0, 0., .7, st, wange=.25)
    pagode(N, st, [(.7, 2.35, 2.85, 5.0, 4.75, 1.4), (6.35, 2.12, 1.55, 4.65, 9.05, 1.35), (10.6, 1.9, 1.45, 4.35, 13.1, 2.6)], 7.2, konsolen=2, sp=.42, hs=.28, balkon=.55, auf=.55, spb=1.05, tuer='rot', gold=None)
    return N


def pagode5(lib, aus):
    def farbe(M):
        _tempelfarben(M)
        M.farbton('patina', (.115, .150, .125), rau=.55, schmutz=.35, var=.20, streifen=.2, kante=.006, dichte=1.)
    _baue('pagode_japan', 'Fünfstöckige Pagode, Japan', lib, aus, _pagode5, farbe, 11.2, 11.2, 32.5, 'quadratisch, b und t sind die unterste Traufe; Höhe nur wenig dehnen', dehn={'b': [.75, 1.35], 't': [.75, 1.35], 'h': [.8, 1.4]})


def pagode3(lib, aus):
    def farbe(M):
        schreinfarben(M, rot=(.50, .080, .034), zhell=.14)
        _dachfarben(M)
        M.foto('koepfe', 'asien_koepfe', 1.28, dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    _baue('pagode_japan_3', 'Dreistöckige Pagode, Japan', lib, aus, _pagode3, farbe, 10., 10., 22.9, 'quadratisch, b und t sind die unterste Traufe', dehn={'b': [.7, 1.4], 't': [.7, 1.4], 'h': [.75, 1.35]})


ALLE = {'p5': _pagode5, 'p3': _pagode3, 'tk': _klein, 'tm': _mittel, 'tb': _breit, 'tg': _gross, 's': _schrein, 'sg': _schrein_gross, 'sr': _schrein_rot, 'sk': _wegschrein}

if __name__ == '__main__':
    arbeite(globals(), argumente())
