# Bausteine für Prachtbauten (Dom, Parlament, Palast, Triumphbogen), auf Grundlage von Bau (typ_kirchen.py): Fassaden mit Achsen und Pfeilern, Balustraden, Säulen, Kuppeln, Standbilder.
# Alles in drei Feinheiten: B.st 0 nah, 1 mittel, 2 fern. Wände a -> b immer so, dass außen rechts liegt (Ringe gegen den Uhrzeigersinn).
import math

from mark import R
from typ_kirchen import UNTEN, Bau, rund


def eckig(u, z, b, h, fuell='glas', gewaende='stein', rahmen=.2, **kw):
    """Rechteckfenster mit Rahmen"""
    return {**dict(u=u, z=z, b=b, h=h, bogen='recht', fuell=fuell, gewaende=gewaende, rahmen=rahmen, tief=.35), **kw}


def saeule(B, x, y, z0, h, r, mat='stein', art='korinth', schlicht=False):
    """Säule mit Fuß, Schaft und Kapitell (korinth: Kelch mit ausladender Platte, dorisch: Wulst). schlicht: weit oben oder weit weg, ein Viertel der Dreiecke"""
    N, st = B.N, B.st
    n = (8 if schlicht else 12, 6, 5)[st]
    if st == 2:
        N.dreh([(r * 1.02, z0), (r * .88, z0 + h * .9), (r * 1.25, z0 + h)], mat, n=n, mitte=(x, y), zu=False)
        return
    k = 2.2 * r if art == 'korinth' else r
    N.quader(x - r * 1.35, y - r * 1.35, z0, x + r * 1.35, y + r * 1.35, z0 + r * .35, mat, ohne='u')
    if schlicht or st:
        N.dreh([(r * 1.2, z0 + r * .3), (r, z0 + r), (r * .86, z0 + h - k), (r * 1.3, z0 + h - k * .1)], mat, n=n, mitte=(x, y), zu=False)
        q = r * 1.36
        N.quader(x - q, y - q, z0 + h - k * .16, x + q, y + q, z0 + h, mat, ohne='o')
        return
    schaft = [(r * 1.3, z0 + r * .35), (r * 1.3, z0 + r * .7), (r, z0 + r), (r * .97, z0 + h * .4), (r * .86, z0 + h - k)] if st == 0 else [(r * 1.3, z0 + r * .35), (r, z0 + r), (r * .86, z0 + h - k)]
    kopf = [(r * .95, z0 + h - k), (r * .88, z0 + h - k * .88), (r * 1.06, z0 + h - k * .5), (r * .95, z0 + h - k * .45), (r * 1.32, z0 + h - k * .14)] if art == 'korinth' else [(r * .95, z0 + h - k), (r * 1.25, z0 + h - k * .4)]
    N.dreh(schaft + (kopf if st == 0 else [(r * 1.32, z0 + h - k * .14)]), mat, n=n, mitte=(x, y), zu=False)
    q = r * 1.36
    N.quader(x - q, y - q, z0 + h - k * .16, x + q, y + q, z0 + h, mat, ohne='o')


def front(B, a, b, z0, z1, mat, n, fenster=None, pfeiler=0., vor=.3, rand=0., boden=False, lai=None, pmat=None, ez=None, sockel=True, **kw):
    """Wandfeld mit n gleichen Achsen. fenster(i, u) liefert die Öffnungen der Achse (Liste oder eine), pfeiler: Breite der Wandpfeiler zwischen den Achsen, rand: Mauer links und rechts, ez: Pfeiler enden hier"""
    L = math.dist(a, b)
    w = (L - 2 * rand) / n
    ls = []
    for i in range(n):
        f = fenster(i, rand + (i + .5) * w) if fenster else None
        ls += f if isinstance(f, list) else [f] if f else []
    if not kw.pop('offen', False) and B.st == 1:  # in der mittleren Stufe sind die Fenster gebacken
        ls = []
    B.wand(a, b, z1, mat, ls, z0=None if boden else z0, lai=lai or mat, ecke=0., sockel=sockel, **kw)
    if pfeiler and B.auf:
        m, zu, zo = pmat or mat, B.hoch if boden else z0, ez or z1
        for i in range(n + 1):
            u = min(max(rand + i * w, pfeiler / 2), L - pfeiler / 2)
            B.kasten(a, b, u - pfeiler / 2, u + pfeiler / 2, zu, zo, 0., vor, m, ohne='uo')
            if B.st == 0:
                B.kasten(a, b, u - pfeiler * .62, u + pfeiler * .62, zu, zu + pfeiler * .55, 0., vor + .1, m, ohne='u', fase=.08)
                B.kasten(a, b, u - pfeiler * .64, u + pfeiler * .64, zo - pfeiler * .95, zo, 0., vor + .12, m, ohne='o')
    return L


def gebaelk(B, ring, z, h=1.6, v=.7, mat='stein', zu=True, zahn=True):
    """Hauptgesims: Architrav, Fries, weit vorstehende Platte; Oberkante z + h"""
    if B.st == 2:
        B.profil(ring, [(0, z), (v * .3, z + h * .1), (v, z + h * .75), (v, z + h), (0, z + h)], mat, zu)
    elif B.st == 1:
        B.profil(ring, [(0, z), (.12, z + .05), (.12, z + h * .55), (v, z + h * .78), (v, z + h), (0, z + h + .05)], mat, zu)
    else:
        B.profil(ring, [(0, z), (.1, z + .02), (.1, z + h * .28), (.18, z + h * .32), (.08, z + h * .36), (.08, z + h * .6), (.24, z + h * .68), (v * .85, z + h * .76), (v * .85, z + h * .9), (v, z + h), (0, z + h + .05)], mat, zu)
        if zahn:
            for a, b in zip(ring, ring[1:] + (ring[:1] if zu else [])):
                L = math.dist(a, b)
                k = int(L / 1.1)
                for i in range(k):
                    u = (i + .5) * L / k
                    B.kasten(a, b, u - .2, u + .2, z + h * .62, z + h * .765, 0., v * .78, mat, ohne='o')


def balustrade(B, ring, z, h=1.1, mat='stein', docke='docke', zu=True, feld=3.2, d=.36):
    """Brüstung mit Pfosten; die Docken sind eine durchbrochene Fläche (gitter Art 3, Werkstoff docke), fern eine niedrige Mauer"""
    for a, b in zip(ring, ring[1:] + (ring[:1] if zu else [])):
        L = math.dist(a, b)
        if L < .4:
            continue
        P, f = B.lage(a, b), B.N.flaeche
        if B.st == 2:
            f([P(0, z, 0), P(L, z, 0), P(L, z + h, 0), P(0, z + h, 0)], mat)
            f([P(L, z, -d), P(0, z, -d), P(0, z + h, -d), P(L, z + h, -d)], mat)
            f([P(0, z + h, 0), P(L, z + h, 0), P(L, z + h, -d), P(0, z + h, -d)], mat)
            continue
        n = max(1, round(L / feld))
        for z0, z1 in ((z, z + h * .2), (z + h * .82, z + h)):
            f([P(0, z0, 0), P(L, z0, 0), P(L, z1, 0), P(0, z1, 0)], mat)
            f([P(L, z0, -d), P(0, z0, -d), P(0, z1, -d), P(L, z1, -d)], mat)
            f([P(0, z1, 0), P(L, z1, 0), P(L, z1, -d), P(0, z1, -d)], mat)
            if z0 > z and B.st == 0:
                f([P(L, z0, 0), P(0, z0, 0), P(0, z0, -d), P(L, z0, -d)], mat)
        f([P(0, z + h * .18, -d / 2), P(L, z + h * .18, -d / 2), P(L, z + h * .84, -d / 2), P(0, z + h * .84, -d / 2)], docke, uv=[(0, 0), (L, 0), (L, 1), (0, 1)])
        for i in range(n + (0 if zu else 1)):
            u, w = L * i / n, .3
            u0, u1 = max(0, u - w), min(L, u + w)
            f([P(u0, z, .05), P(u1, z, .05), P(u1, z + h + .08, .05), P(u0, z + h + .08, .05)], mat)
            f([P(u1, z, -d - .05), P(u0, z, -d - .05), P(u0, z + h + .08, -d - .05), P(u1, z + h + .08, -d - .05)], mat)
            f([P(u0, z + h + .08, .05), P(u1, z + h + .08, .05), P(u1, z + h + .08, -d - .05), P(u0, z + h + .08, -d - .05)], mat)
            f([P(u0, z, -d - .05), P(u0, z, .05), P(u0, z + h + .08, .05), P(u0, z + h + .08, -d - .05)], mat)
            f([P(u1, z, .05), P(u1, z, -d - .05), P(u1, z + h + .08, -d - .05), P(u1, z + h + .08, .05)], mat)


def docken(M, name='docke', hell=.34, farbe=(1.12, 1., .82), tex='Rock019'):
    """Werkstoff für die Docken von balustrade(): u in Metern, v 0 bis 1"""
    M.foto(name, tex, 1., einfarbig=True, hell=hell, farbe=farbe, schmutz=.5, streifen=.3, kante=0, gitter=(3, .34, .17, 0.))


def kuppel(B, m, prof, mat, n=(40, 24, 12), rippen=0, breit=.6, dick=.3, rmat=None):
    """Kuppelschale aus prof [(Halbmesser, Höhe), ...] mit aufgesetzten Rippen, die dem Profil folgen"""
    N = B.N
    p = prof if B.st == 0 else prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else []) if B.st == 1 else [prof[0], prof[len(prof) // 2], prof[len(prof) * 4 // 5], prof[-1]]
    N.dreh(p, mat, n=n[B.st], mitte=m, zu=False)
    if not rippen or B.st == 2:
        return
    for i in range(rippen):
        w = 2 * math.pi * i / rippen
        c, s = math.cos(w), math.sin(w)
        for (r0, z0), (r1, z1) in zip(p, p[1:]):
            b0, b1 = breit * (.35 + .65 * r0 / prof[0][0]) / 2, breit * (.35 + .65 * r1 / prof[0][0]) / 2
            l = math.hypot(r1 - r0, z1 - z0) or 1
            dr, dz = (z1 - z0) / l * dick, (r0 - r1) / l * dick
            Q = lambda r, q, z: (m[0] + c * r - s * q, m[1] + s * r + c * q, z)
            A, C = (r0 * .995, z0), (r1 * .995, z1)
            Ao, Co = (r0 + dr, z0 + dz), (r1 + dr, z1 + dz)
            N.flaeche([Q(Ao[0], -b0, Ao[1]), Q(Ao[0], b0, Ao[1]), Q(Co[0], b1, Co[1]), Q(Co[0], -b1, Co[1])], rmat or mat)
            if B.st == 0:
                N.flaeche([Q(A[0], -b0, A[1]), Q(Ao[0], -b0, Ao[1]), Q(Co[0], -b1, Co[1]), Q(C[0], -b1, C[1])], rmat or mat)
                N.flaeche([Q(Ao[0], b0, Ao[1]), Q(A[0], b0, A[1]), Q(C[0], b1, C[1]), Q(Co[0], b1, Co[1])], rmat or mat)


def halbkugel(r, z, hoch, oben=0., n=9):
    """Profil einer Kuppel: von (r, z) hinauf bis zum Halbmesser oben; hoch: Höhe der ganzen Wölbung"""
    e = math.acos(min(1., oben / r))
    return [(r * math.cos(e * i / n), z + hoch * math.sin(e * i / n)) for i in range(n + 1)]


def giebelfeld(B, a, b, z, hoch, vor=.6, mat='stein', d=.5):
    """Dreiecksgiebel über der Wand a -> b mit vorstehendem Rand"""
    from mark_berlin import giebel
    giebel(B, a, b, z, hoch, vor, mat)


class Figuren:
    """Standbilder nach dem Scan KAS252 (Muse, CC0): figur(x, y, z, hoch, blick) stellt eine auf. blick: Himmelsrichtung im Modell, 0 = -y, 90 = +x. netz(st) liefert das Netz der Stufe"""

    def __init__(self, M, mat='stein', dreiecke=(260, 70, 0)):
        self.M, self.mat, self.n, self.orte = M, mat, dreiecke, []
        self.probe = getattr(M, 'probe', False)

    def figur(self, x, y, z, hoch=2.6, blick=0., breit=1.):
        self.orte.append((x, y, z, hoch, blick, breit))

    def netz(self, st):
        N = self.M.netz('figuren%d' % st)
        orte, self.orte = self.orte, []
        if not self.n[st] or not orte:
            return N
        if self.probe:
            for x, y, z, h, _, b in orte:
                N.quader(x - h * .14, y - h * .14, z, x + h * .14, y + h * .14, z + h, self.mat, ohne='u')
            return N
        def fein():  # feines Urbild: mark.py backt daraus, wenn die Stufe eine Quelle ohne Figuren hat
            f = self.M.netz('figurenfein%d' % st)
            self._stelle(f, orte, 2600)
            return f
        N.fein, N.eng = fein, max(o[3] for o in orte) * (.02, .035, .07)[st]  # enger Käfig, sonst backt die Nachbarfigur mit hinein
        self._stelle(N, orte, self.n[st])
        return N

    def _stelle(self, N, orte, dreiecke):
        import numpy as np
        co, ecken = punkte_von(self.M, 'kas252', dreiecke)
        for i, (x, y, z, h, w, b) in enumerate(orte):
            s, c, n, sp = h / 125., math.cos(R(w)), math.sin(R(w)), 1 if i % 2 else -1

            u, v, k = (co[:, 0] - 32) * s * sp * b, (co[:, 1] - 18) * s, (co[:, 2] - 5) * s
            basis = len(N.v)
            N.v.extend(map(tuple, np.stack([x + u * c - v * n, y + u * n + v * c, z + k], 1).tolist()))
            N.f.extend((e, self.mat, None, -1, False, None) for e in (basis + (ecken if sp > 0 else ecken[:, ::-1])).tolist())


def welt(lat, lon, nord):
    """Umrechnung Modell -> [Länge, Breite] für grund, eben, weg"""
    c, s, kx = math.cos(R(nord)), math.sin(R(nord)), 111320 * math.cos(R(lat))
    return lambda x, y: [round(lon + (x * c + y * s) / kx, 7), round(lat + (y * c - x * s) / 110950, 7)]


def punkte_von(M, kennung, dreiecke):
    """Scan als Felder: Punkte (n x 3) und Dreiecke (m x 3). Hunderte Figuren als eigene Blender-Objekte kosteten beim Triumphbogen fünf Minuten"""
    import bpy
    import numpy as np
    ob = M.scan(kennung, dreiecke)
    me = ob.data
    me.calc_loop_triangles()
    v, f = np.empty(len(me.vertices) * 3, np.float64), np.empty(len(me.loop_triangles) * 3, np.int32)
    me.vertices.foreach_get('co', v)
    me.loop_triangles.foreach_get('vertices', f)
    bpy.data.objects.remove(ob)
    return v.reshape(-1, 3), f.reshape(-1, 3)


class Reliefs:
    """Figurenreliefs aus dem Scan KAS252 (CC0), nur fürs Urbild: werden in die glatte Wand gebacken. reihe() stellt n Figuren nebeneinander, aus ist die Liste für quelle=:
    ein einziges Objekt mit allen Figuren, erst abfragen, wenn alle Reihen stehen. tief: so weit dürfen die Figuren höchstens vor die Wand treten (m), sanft gestaucht.
    Muss unter dem kaefig der feinsten Stufe liegen: Der Backstrahl beginnt so weit vor der Wand, und in einer Figur ist es dunkel (braune Flecken)"""

    def __init__(self, M, mat='stein', dreiecke=1500, tief=None):
        self.tief = tief
        self.M, self.mat, self.n, self.teile, self.muse, self.probe = M, mat, dreiecke, [], None, getattr(M, 'probe', False)

    @property
    def aus(self):
        if not self.teile:
            return []
        import bpy
        import numpy as np
        me, n = bpy.data.meshes.new('reliefs'), len(self.muse[0])
        me.from_pydata(np.concatenate([v for v, _ in self.teile]).tolist(), [], np.concatenate([f + i * n for i, (_, f) in enumerate(self.teile)]).tolist())
        me.update()
        ob = bpy.data.objects.new('reliefs', me)
        self.M.sc.collection.objects.link(ob)
        self.teile = []
        return [self.M.material(ob, self.mat)]

    def reihe(self, a, b, u0, u1, z, hoch, n, dick=.18, breit=1.15, wild=10.):
        if self.probe:
            return
        import numpy as np
        self.muse = self.muse or punkte_von(self.M, 'kas252', self.n)
        co, ecken = self.muse
        L = math.dist(a, b)
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for i in range(n):
            k = len(self.teile)
            g, sp = R(wild * math.sin(k * 2.4)), 1 if k % 3 else -1
            s = hoch / 125. * (.86 + .14 * math.sin(k * 1.7))
            u = u0 + (u1 - u0) * (i + .5) / n

            x, y, h = (co[:, 0] - 32) * s * sp * breit, np.clip((18 - co[:, 1]) / 18., -.4, 1.5) * dick, (co[:, 2] - 5) * s
            if self.tief:
                y = np.where(y > 0, self.tief * np.tanh(y / self.tief), y)
            uu, hh = u + x * math.cos(g) + h * math.sin(g), z + h * math.cos(g) - x * math.sin(g)
            self.teile.append((np.stack([a[0] + dx * uu + dy * y, a[1] + dy * uu - dx * y, hh], 1), ecken if sp > 0 else ecken[:, ::-1]))
