# Wahrzeichen Rom, dritter Teil: engelsburg (Castel Sant'Angelo mit Wehrmauer, vier Bastionen, Trommel, Papstwohnung und Engel).
# Achsen: x rechts, y vorn (Himmelsrichtung nord), z hoch; 0 = Ursprung der Karte auf Straßenhöhe. Wände a -> b so, dass außen rechts liegt.
# Aufruf: blender -b --factory-startup -P mark_rom3.py -- <Texturensammlung> <Ausgabeordner> [engelsburg,...]
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import argumente  # noqa: E402
from mark_bau import Figuren, welt  # noqa: E402
from mark_rom2 import deckel, rechteck, rund  # noqa: E402
from mark_teile_sued import MalS, Teile, figur_scan  # noqa: E402

# ---------- Engelsburg: Mauerviereck 87 x 89 m, Trommel 68 m, Terrasse 46 m, Engel 57 m ----------
EX, EY, ER = .6, -2.6, 33.4  # Mitte und Halbmesser der Trommel
BAST = {  # Umrisse der Bastionen nach der Karte, gegen den Uhrzeigersinn
    'sw': [(-43.6, -34.7), (-55.4, -38.0), (-58.1, -45.4), (-55.4, -53.6), (-50.8, -58.3), (-42.9, -60.6), (-35.2, -57.9), (-32.0, -48.5)],
    'nw': [(-29.1, 40.4), (-33.5, 55.5), (-43.6, 59.2), (-54.8, 57.2), (-61.4, 50.9), (-62.0, 39.8), (-57.3, 29.3), (-43.7, 25.4)],
    'no': [(43.4, 24.8), (59.2, 27.0), (63.8, 37.0), (63.1, 49.1), (55.2, 57.5), (43.8, 60.9), (33.7, 56.1), (30.0, 40.2)]}
OFFEN = (288.2, 611.8)  # Winkel, über den die Brüstung der Trommel läuft; vorn steht der Papstbau bündig mit ihr
VY, VX = 32.8, 10.7  # Papstbau: Abstand der Front von der Achse, halbe Breite
SO = (45.3, -48.6, 9.6)  # runder Eckturm im Südosten
ZW, ZB = 12.4, 13.6  # Oberkante der Wehrgänge: Mauer, Bastionen


class Burg(Teile):
    def feld(self, P, u0, u1, z0, z1, v, mat):
        self.N.flaeche([P(u0, z0, v), P(u1, z0, v), P(u1, z1, v), P(u0, z1, v)], mat)

    def zinnen(self, a, b, z, dick=.9, w=1.5, fein=True):
        """Rechteckige Zinnen und Kragsteine auf der Wand a -> b, außen rechts; die Brüstung selbst legt mauer()"""
        N, P, L, st, k = self.N, self.lage(a, b), math.dist(a, b), self.st, .45
        if st == 2:
            return
        n = max(1, round(L / (w * (1.75, 3.2)[st])))
        t = L / n
        for i in range(n):
            u0, u1 = (i + .5) * t - w / 2 * (1, 1.6)[st], (i + .5) * t + w / 2 * (1, 1.6)[st]
            self.kasten(a, b, u0, u1, z + 1., z + 2.25, k - dick, k, 'ziegel', ohne='u')
            N.flaeche([P(u1, z + 1., k - dick), P(u0, z + 1., k - dick), P(u0, z + 2.25, k - dick), P(u1, z + 2.25, k - dick)], 'ziegel')
        if st == 0 and fein:
            m = max(1, round(L / 1.05))
            for i in range(m):
                u = (i + .5) * L / m
                self.kasten(a, b, u - .17, u + .17, z - 1.05, z - .15, 0, k - .02, 'trav', ohne='o')
                self.N.flaeche([P(u + .2, z - .75, .16), P(u + L / m - .2, z - .75, .16), P(u + L / m - .2, z - .2, k - .04), P(u + .2, z - .2, k - .04)] if i < m - 1 else [P(u + .2, z - .75, .16), P(u + .5, z - .75, .16), P(u + .5, z - .2, k - .04), P(u + .2, z - .2, k - .04)], 'schatten')

    def mauer(self, ring, z, unten='putz', teil=.55, fein=True, zu=False):
        """Wehrmauer entlang eines Linienzugs (außen rechts): unten heller Stein mit Anzug, darüber Ziegel, vorgekragte Brüstung mit Zinnen; die Ecken sind auf Gehrung"""
        zt, k, d, st = z * teil, .45, .45, self.st
        self.profil(ring, [(.55, 0), (.12, zt)], unten, zu)
        if st < 2:
            self.profil(ring, [(.12, zt), (.3, zt + .02), (.3, zt + .3), (0, zt + .34)] if st == 0 else [(.12, zt), (.28, zt + .15), (0, zt + .34)], 'trav', zu)
        zo = z + (1. if st < 2 else 1.7)
        self.profil(ring, [(0 if st < 2 else .12, zt + (.34 if st < 2 else 0)), (0, z - .9), (k, z - .15), (k, zo), (-d, zo), (-d, z - .02)], 'ziegel', zu)
        for a, b in zip(ring, ring[1:] + (ring[:1] if zu else [])):
            self.zinnen(a, b, z, fein=fein)

    def trommelring(self, prof, mat, n, w0=0., w1=360.):
        """Drehfläche um die Achse der Trommel, prof [(Halbmesser, Höhe)] von unten nach oben, außen sichtbar"""
        N, b = self.N, self.M.mats[mat]['breite']
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            l = math.hypot(r1 - r0, z1 - z0)
            for i in range(n):
                a, c = math.radians(w0 + (w1 - w0) * i / n), math.radians(w0 + (w1 - w0) * (i + 1) / n)
                q = lambda r, w, z: (EX + r * math.cos(w), EY + r * math.sin(w), z)
                u0, u1 = a * ER / b, c * ER / b
                v0 = z0 / b if abs(z1 - z0) > .3 else 0
                N.flaeche([q(r0, a, z0), q(r0, c, z0), q(r1, c, z1), q(r1, a, z1)], mat, uv=[(u0, v0), (u1, v0), (u1, v0 + l / b), (u0, v0 + l / b)])


def burgform(M, name, st):
    B = Burg(M, name, st)
    N, r = B.N, random.Random(3)
    # ---------- Wehrmauer ----------
    X0, X1, Y0, Y1 = -43.6, 43.4, -48.5, 40.3
    sued, ost, nord, west = [(-32., Y0), (SO[0] - 6.4, Y0)], [(X1, SO[1] + 9.5), (X1, 24.8)], [(30., Y1), (-29.1, Y1)], [(X0, 25.4), (X0, -34.7)]
    for i, q in enumerate((sued, ost, nord, west)):
        B.mauer(q, ZW, fein=i in (0, 3), teil=.88 if i == 0 else .55)
    for k, ring in BAST.items():
        q = ring if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1])) > 0 else ring[::-1]  # außen rechts
        B.mauer(q, ZB, fein=k == 'sw')
        deckel(N, q, ZB, 'platten')
        a, b = q[-1], q[0]  # Rückseite zum Hof
        B.feld(B.lage(a, b), 0, math.dist(a, b), 0, ZB, 0, 'ziegel')
    n = (18, 10, 7)[st]
    turm = [(SO[0] + SO[2] * math.cos(2 * math.pi * i / n), SO[1] + SO[2] * math.sin(2 * math.pi * i / n)) for i in range(n)]
    B.mauer(turm, ZB + .4, teil=.36, zu=True)
    if st == 0:
        for i in range(n * 5 // 9, n, 2):
            a, b = turm[i], turm[(i + 1) % n]
            B.kasten(a, b, .9, 2.4, 9.2, 10.4, 0, .12, 'trav')
            B.feld(B.lage(a, b), 1.1, 2.2, 9.35, 10.25, .14, 'schatten')
    deckel(N, turm, ZB + .4, 'platten')
    # Wehrgang hinter der Mauer (6 m), Innenseite, Hofboden
    t = 6.
    A, I = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], [(X0 + t, Y0 + t), (X1 - t, Y0 + t), (X1 - t, Y1 - t), (X0 + t, Y1 - t)]
    for i in range(4):
        j = (i + 1) % 4
        N.flaeche([(*A[i], ZW), (*A[j], ZW), (*I[j], ZW), (*I[i], ZW)], 'platten')
        B.feld(B.lage(I[j], I[i]), 0, math.dist(I[i], I[j]), 0, ZW, 0, 'ziegel')
    deckel(N, I, .08, 'platten')
    # ---------- Trommel ----------
    m = (64, 32, 16)[st]
    B.trommelring([(ER + .8, 0), (ER + .3, 8.)], 'quader', m)
    if st < 2:
        z = [17.7 + r.uniform(-1.3, 1.1) for _ in range(m)]
        nz = (4, 1)[st]
        rau = [[ER + .35 - .3 * h / nz + (r.uniform(-.5, .4) if st == 0 and 0 < h < nz else 0) for h in range(nz + 1)] for _ in range(m)]
        b, bt = M.mats['ziegel']['breite'], M.mats['tuff']['breite']
        for i in range(m):  # raue Kernmauer: die Ziegelhaut ist unten abgebrochen
            j = (i + 1) % m
            w0, w1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m
            q = lambda rr, w, zz: (EX + rr * math.cos(w), EY + rr * math.sin(w), zz)
            hz = lambda c, h: 8. + (z[c] - 8.) * h / nz
            for h in range(nz):
                p = [(rau[i][h], w0, hz(i, h)), (rau[j][h], w1, hz(j, h)), (rau[j][h + 1], w1, hz(j, h + 1)), (rau[i][h + 1], w0, hz(i, h + 1))]
                N.flaeche([q(*a) for a in p], 'tuff', uv=[(w * ER / bt, zz / bt) for _, w, zz in p])
            N.flaeche([q(ER, w0, z[i]), q(ER, w1, z[j]), q(ER + .16, w1, z[j] + .15), q(ER + .16, w0, z[i] + .15)], 'ziegel')
            N.flaeche([q(ER + .16, w0, z[i] + .15), q(ER + .16, w1, z[j] + .15), q(ER, w1, 19.9), q(ER, w0, 19.9)], 'ziegel', uv=[(w0 * ER / b, z[i] / b), (w1 * ER / b, z[j] / b), (w1 * ER / b, 19.9 / b), (w0 * ER / b, 19.9 / b)])
        B.trommelring([(ER, 19.9), (ER + .32, 20.), (ER + .32, 20.35), (ER, 20.45)], 'trav', m)
        B.trommelring([(ER, 20.45), (ER, 25.)], 'ziegel', m)
    else:
        B.trommelring([(ER + .3, 8.), (ER, 15.)], 'tuff', m)
        B.trommelring([(ER, 15.), (ER, 25.)], 'ziegel', m)
    k = 1.15
    if st == 0:  # Kragsteine mit kleinen Bögen
        B.trommelring([(ER, 25.), (ER, 26.5)], 'ziegel', m)
        nk = 150
        for i in range(nk):
            w = 2 * math.pi * i / nk
            c, s, h = math.cos(w), math.sin(w), .27
            Q = lambda rr, q, zz: (EX + c * rr - s * q, EY + s * rr + c * q, zz)
            p = [(ER, 24.7), (ER + k * .45, 25.2), (ER + k * .5, 25.6), (ER + k - .05, 26.1), (ER + k - .05, 26.5)]
            for (r0, z0), (r1, z1) in zip(p, p[1:]):
                N.flaeche([Q(r0, h, z0), Q(r0, -h, z0), Q(r1, -h, z1), Q(r1, h, z1)][::-1], 'trav')
            for e in (-1, 1):
                q = [Q(rr, e * h, zz) for rr, zz in p] + [Q(ER, e * h, 26.5)]
                N.flaeche(q[::-1] if e > 0 else q, 'trav')
        for i in range(nk):  # Schatten unter den kleinen Bögen
            w0, w1 = 2 * math.pi * (i + .24) / nk, 2 * math.pi * (i + .76) / nk
            N.flaeche([(EX + rr * math.cos(w), EY + rr * math.sin(w), zz) for rr, w, zz in ((ER + .5, w0, 25.5), (ER + .5, w1, 25.5), (ER + k - .06, w1, 26.45), (ER + k - .06, w0, 26.45))], 'schatten')
        B.trommelring([(ER, 26.5), (ER + k, 26.5), (ER + k, 27.2)], 'ziegel', m)
    else:
        B.trommelring([(ER, 25.), (ER + k, 26.4), (ER + k, 27.2)], 'ziegel', m)
    if st < 2:
        B.trommelring([(ER + k, 27.2), (ER + k + .22, 27.25), (ER + k + .22, 27.5), (ER + k, 27.55)], 'trav', m)
        B.trommelring([(ER + k, 27.55), (ER + k, 30.6)], 'ziegel', m - 6, *OFFEN)
    else:
        B.trommelring([(ER + k, 27.2), (ER + k, 30.6)], 'ziegel', m, *OFFEN)
    ri = ER + k
    B.trommelring([(ri, 27.55), (ri - .9, 27.6), (ri - .9, 28.)], 'trav', 8, OFFEN[1] - 361., OFFEN[0] + 1.)  # Austritt vor dem Papstbau
    B.trommelring([(ri, 30.6), (ri + .15, 30.65), (ri + .15, 30.9), (ri - .8, 30.95)] if st == 0 else [(ri, 30.6), (ri - .8, 30.7)], 'trav', m, *OFFEN)
    for i in range(m):  # Innenseite der Brüstung und Dachterrasse
        w0, w1 = (math.radians(OFFEN[0] + (OFFEN[1] - OFFEN[0]) * (i + d) / m) for d in (0, 1))
        q = lambda rr, w, zz: (EX + rr * math.cos(w), EY + rr * math.sin(w), zz)
        N.flaeche([q(ri - .8, w1, 28.), q(ri - .8, w0, 28.), q(ri - .8, w0, 30.95 if st == 0 else 30.7), q(ri - .8, w1, 30.95 if st == 0 else 30.7)], 'ziegel')
    deckel(N, [(EX + (ri - .8) * math.cos(2 * math.pi * i / m), EY + (ri - .8) * math.sin(2 * math.pi * i / m)) for i in range(m)], 28., 'platten')
    if st < 2:  # Öffnungen in der oberen Galerie, Rundfenster und Wappen darunter
        for i in range(36):
            w = 2 * math.pi * (i + .5) / 36
            if abs(math.degrees(w) - 270) < 21:
                continue
            R_, gross = ri + .04, i % 3 == 1
            h, z0, z1 = (.95, 28.5, 29.7) if gross else (.6, 28.7, 29.5)
            Q = lambda q, zz, e=0.: (EX + math.cos(w) * (R_ + e) - math.sin(w) * q, EY + math.sin(w) * (R_ + e) + math.cos(w) * q, zz)
            p = [(-h, z0), (h, z0), (h, z1)] + ([(h * .6, z1 + .5), (-h * .6, z1 + .5)] if gross else []) + [(-h, z1)]
            N.flaeche([Q(u, zz) for u, zz in p], 'schatten')
        a, b = (EX - 14., EY - ER), (EX + 14., EY - ER)
        P = B.lage(a, b)
        v = lambda u: ER * (math.sqrt(max(0, 1 - ((u - 14) / ER) ** 2)) - 1)
        for u in (14 - 11.3, 14 + 11.3):
            N.flaeche([P(u + .75 * math.cos(math.pi * i / 5), 22.5 + .75 * math.sin(math.pi * i / 5), v(u) + .16) for i in range(10)], 'trav')
            N.flaeche([P(u + .48 * math.cos(math.pi * i / 5), 22.5 + .48 * math.sin(math.pi * i / 5), v(u) + .2) for i in range(10)], 'schatten')
        B.kasten(a, b, 14 - 2.0, 14 + 2.0, 20.4, 24.2, -.4, .22, 'trav')
        if st == 0:
            B.kasten(a, b, 14 - 2.2, 14 + 2.2, 24.2, 24.5, -.4, .4, 'trav')
            rund(N, P, 14, 22.6, 1.15, .3, 'trav', 14)
            B.kasten(a, b, 14 - .5, 14 + .5, 21.8, 23.3, .2, .45, 'trav')
    # ---------- Papstwohnung ----------
    def block(x0, y0, x1, y1, z0, z1, mat='ziegel'):
        q = rechteck(x0, y0, x1, y1)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            B.feld(B.lage(a, b), 0, math.dist(a, b), z0, z1, 0, mat)
        return q
    TV, TB = (EX - VX, EY - VY, EX + VX, EY - 13.), (EX - 11.6, EY - 13.4, EX + 11.6, EY + 13.)
    TO = (EX - 10.4, EY - 12.6, EX + 10.4, EY + 11.5)
    qv = block(*TV, 27.55, 37.6)
    B.gesims(qv, 37.1, v=.45, h=.5, mat='trav') if st < 2 else None
    deckel(N, qv, 37.6, 'platten')
    if st < 2:
        B.gesims(qv, 32.35, v=.12, h=.22, mat='trav')
    q = block(*TB, 28., 41.4)
    B.gesims(q, 41.4, v=.45, h=.5, mat='trav') if st < 2 else None
    deckel(N, q, 41.4, 'platten')
    q2 = block(*TO, 41.4, 46.4)
    B.gesims(q2, 45.6, v=.4, h=.45, mat='trav') if st < 2 else None
    deckel(N, q2, 45.9, 'platten')
    for a, b in zip(q2, q2[1:] + q2[:1]):  # Brüstung der Engelsterrasse, Rückseite und Krone
        P, L = B.lage(a, b), math.dist(a, b)
        N.flaeche([P(L, 45.9, -.5), P(0, 45.9, -.5), P(0, 46.4, -.5), P(L, 46.4, -.5)], 'ziegel')
        N.flaeche([P(0, 46.4, 0), P(L, 46.4, 0), P(L, 46.4, -.5), P(0, 46.4, -.5)], 'trav')
        if st == 0:
            for i in range(int(L / 2.4) + 1):
                u = min(L - .4, max(.4, i * L / int(L / 2.4)))
                B.kasten(a, b, u - .35, u + .35, 46.4, 47., -.5, 0, 'ziegel', ohne='u')
    # Schwünge neben der Wohnung auf der Trommel
    for e in (-1, 1):  # sie folgen der Rundung
        w0 = math.radians(270 + e * 17.5)
        p = [(0, 28.), (3.6, 28.), (3.6, 30.95), (2.4, 31.2), (1.5, 31.7), (.8, 32.4), (0, 33.)]
        ort = lambda u, z, rr: (EX + rr * math.cos(w0 + e * u / ri), EY + rr * math.sin(w0 + e * u / ri), z)
        f, g = [ort(u, z, ri - .02) for u, z in p], [ort(u, z, ri - 1.2) for u, z in p]
        N.flaeche(f if e > 0 else f[::-1], 'ziegel')
        N.flaeche(g[::-1] if e > 0 else g, 'ziegel')
        for i in range(1, 6):
            s = [f[i], f[i + 1], g[i + 1], g[i]]
            N.flaeche(s[::-1] if e > 0 else s, 'trav')
    if st < 2:
        a, b = qv[0], qv[1]
        P, c = B.lage(a, b), VX
        def fenster(u, z, w, h, korb=True):
            B.kasten(a, b, u - w / 2 - .22, u + w / 2 + .22, z - .22, z + h + .3, 0, .12, 'trav', ohne='u')
            B.feld(P, u - w / 2, u + w / 2, z, z + h, .15, 'glas')
            if korb and st == 0:
                B.kasten(a, b, u - w / 2 - .25, u + w / 2 + .25, z - .1, z + .95, .1, .65, 'gitter')
        for u in (-7.4, -2.5, 2.5, 7.4):
            fenster(c + u, 33.2, 1.35, 2.5)
        for u in (-7.4, 7.4):
            fenster(c + u, 30.1, 1.35, 1.9)
            B.feld(P, c + u - 1.9, c + u - .9, 28.1, 28.9, .03, 'schatten')
        B.kasten(a, b, c - 3.9, c + 3.9, 27.6, 31.4, 0, .25, 'putz')  # Loggia Julius' II.: drei Öffnungen, zwei Säulen
        for u0, u1 in ((-3.45, -1.3), (-1.05, 1.05), (1.3, 3.45)):
            B.feld(P, c + u0, c + u1, 27.85, 30.8, .28, 'schatten')
        if st == 0:
            for u in (-1.18, 1.18):
                N.dreh([(.2, 27.85), (.17, 30.4), (.27, 30.8)], 'trav', n=8, mitte=P(c + u, 0, .42)[:2], zu=False)
            B.kasten(a, b, c - 4.1, c + 4.1, 31.4, 31.75, 0, .5, 'trav')
            B.kasten(a, b, c - .75, c + .75, 33.2, 35.3, 0, .2, 'trav')
            for a2, b2, m2 in ((q[1], q[2], 27.5), (q[3], q[0], 27.5)):
                P2 = B.lage(a2, b2)
                for u in (5, 11, 17, 23):
                    B.kasten(a2, b2, u - .95, u + .95, 36.4, 39.8, 0, .12, 'trav', ohne='u')
                    B.feld(P2, u - .72, u + .72, 36.6, 39.5, .15, 'glas')
        P2 = B.lage(q2[0], q2[1])
        for u in (10.4 - 4., 10.4 + 4.):
            B.feld(P2, u - .55, u + .55, 43.2, 44.6, .06, 'glas')
    # Sockel des Engels
    N.quader(EX - 1.5, EY - 1.5, 45.9, EX + 1.5, EY + 1.5, 47.2, 'trav', ohne='u')
    N.quader(EX - 1.05, EY - 1.05, 47.2, EX + 1.05, EY + 1.05, 51.2, 'trav', ohne='u')
    if st < 2:
        N.quader(EX - 1.35, EY - 1.35, 51.2, EX + 1.35, EY + 1.35, 51.6, 'trav')
        N.dreh([(.09, 45.9), (.05, 69.5)], 'gitter', n=4, mitte=(EX + .2, EY + 2.2))
    # ---------- Südseite: Tor, Torhaus mit Ziegeldach hinter der Mauer ----------
    P, L = B.lage(*sued), math.dist(*sued)
    c = 1. - sued[0][0]
    if st < 2:
        z = .13
        B.kasten(*sued, c - 3.1, c + 3.1, 0, 6.6, .1, .75, 'trav', ohne='u')
        n = (10, 6)[st]
        N.flaeche([P(c - 1.75, 0, .78), P(c + 1.75, 0, .78)] + [P(c + 1.75 * math.cos(math.pi * i / n), 3.4 + 1.75 * math.sin(math.pi * i / n), .78) for i in range(n + 1)], 'schatten')
        B.kasten(*sued, c - 3.4, c + 3.4, 6.6, 7.0, .1, 1.05, 'trav')
        B.kasten(*sued, c - 1.4, c + 1.4, 8., 11., 0, .55, 'putz')  # Bildstock über dem Tor
        N.flaeche([P(c - .8, 8.5, .58), P(c + .8, 8.5, .58), P(c + .8, 9.9, .58), P(c + .4, 10.5, .58), P(c - .4, 10.5, .58), P(c - .8, 9.9, .58)], 'schatten')
        for s in (1, -1):
            f = [P(c, 12.1, .75), P(c - s * 1.65, 11., .75), P(c - s * 1.65, 11., 0), P(c, 12.1, 0)]
            N.flaeche(f[::-1] if s > 0 else f, 'dach')
        N.flaeche([P(c - 1.65, 11., .75), P(c + 1.65, 11., .75), P(c, 12.1, .75)], 'putz')
    x0, x1, y0, y1 = 1. - 8.6, 1. + 8.6, Y0 + 5.2, EY - ER + 3.
    q = rechteck(x0, y0, x1, y1)
    for i in (0, 1, 3):
        a, b = q[i], q[(i + 1) % 4]
        B.feld(B.lage(a, b), 0, math.dist(a, b), 0, 15.6, 0, 'putz')
    ym = y1
    N.flaeche([(x0 - .5, y0 - .5, 15.5), (x1 + .5, y0 - .5, 15.5), (x1 - 3.6, ym, 18.6), (x0 + 3.6, ym, 18.6)], 'dach')
    N.flaeche([(x1 + .5, y0 - .5, 15.5), (x1 + .5, ym, 15.5), (x1 - 3.6, ym, 18.6)], 'dach')
    N.flaeche([(x0 - .5, ym, 15.5), (x0 - .5, y0 - .5, 15.5), (x0 + 3.6, ym, 18.6)], 'dach')
    if st < 2:
        deckel(N, rechteck(x0 - .5, y0 - .5, x1 + .5, ym), 15.49, 'putz', True)
        P = B.lage(q[0], q[1])
        n = (10, 6)[st]
        N.flaeche([P(8.6 - 1.2, 13., .05), P(8.6 + 1.2, 13., .05)] + [P(8.6 + 1.2 * math.cos(math.pi * i / n), 13.6 + 1.2 * math.sin(math.pi * i / n), .05) for i in range(n + 1)], 'schatten')
    return B


def engelsburg(lib, aus):
    LAT, LON, NORD = 41.903074, 12.466347, -3.3
    M = MalS('castel-sant-angelo', lib, aus, name='Castel Sant’Angelo', gross=8., atlas=(2048, 1024, 256))
    M.foto('ziegel', 'ro_ziegel', 3.2, hell=.36, farbe=(1.52, 1., .50), schmutz=.5, var=.16, streifen=.45, dreck=(.13, .095, .065))
    M.foto('tuff', 'medieval_wall_01', 4., hell=.26, farbe=(1.34, 1., .60), schmutz=.7, var=.2, streifen=.4, dreck=(.11, .09, .065))
    M.foto('quader', 'large_sandstone_blocks_01', 4., hell=.32, farbe=(1.12, 1., .82), schmutz=.6, var=.14, streifen=.4, dreck=(.12, .10, .08))
    M.foto('trav', 'ro_travertin', 8., hell=.46, farbe=(1.12, 1., .84), schmutz=.5, var=.1, streifen=.5, kante=.02, dreck=(.14, .115, .09))
    M.foto('putz', 'white_stucco_02', 3., einfarbig=True, hell=.44, farbe=(1.20, 1., .71), schmutz=.7, var=.14, streifen=.7, dreck=(.17, .14, .11))
    M.foto('platten', 'ro_ziegel', 3.2, hell=.28, farbe=(1.22, 1., .80), schmutz=.5, var=.15, streifen=0)
    M.foto('dach', 'clay_roof_tiles', 2.2, einfarbig=True, hell=.20, farbe=(1.85, 1., .66), schmutz=.5, var=.15, streifen=.2)
    M.farbton('schatten', (.030, .024, .020), rau=.95, schmutz=0, var=0, streifen=0)
    M.farbton('glas', (.055, .06, .065), rau=.3, schmutz=.1, var=.05, kante=0)
    M.farbton('gitter', (.045, .045, .045), rau=.6, schmutz=.2, kante=0)
    M.farbton('bronze', (.075, .15, .125), rau=.55, schmutz=.45, var=.2, streifen=.5, kante=0)
    M.winkel = 50.
    for st in (0, 1, 2):
        B = burgform(M, 'burg%d' % st, st)
        if st < 2:  # Erzengel Michael mit ausgebreiteten Flügeln
            B.standbild(figur_scan(M, 'kas1221k', (3000, 700)[st], ohne=((0, .13, .65), (0, -1, -.17))), EX, EY, 51.6, 4.9, 0., 'bronze')
            B.fluegel(EX, EY, 51.6, 4.9, 0., 'bronze', breit=True, neig=8.)
            B.N.quader(EX - 1.55, EY - .62, 53.6, EX - 1.45, EY - .52, 56.4, 'bronze')  # Schwert
        else:
            B.N.dreh([(.5, 51.4), (.7, 54.6), (.2, 56.8)], 'bronze', n=5, mitte=(EX, EY))
        M.stufe(st, B.N, kaefig=(.3, .8, 2.)[st])
    w = welt(LAT, LON, NORD)
    grund = [(-32., -49.2), (38.8, -49.2), (40.4, -56.), (46.6, -58.6), (53., -55.), (55.4, -48.), (52., -41.), (44., -38.), (44., 24.8)] + BAST['no'][1:-1] + [(30., 41.), (-29., 41.)] + BAST['nw'][1:-1] + [(-44.2, 25.4)] + BAST['sw'][:-1]
    M.fertig(LAT, LON, NORD, wikidata='Q486382', name_lokal='Castel Sant’Angelo', sicht=2500., grund=[w(*p) for p in grund])


ALLE = {'engelsburg': engelsburg}

if __name__ == '__main__':
    a = argumente()
    for n in (a[2].split(',') if len(a) > 2 else ALLE):
        ALLE[n](a[0], a[1])
