# Bauteile ostasiatischer Tempel, Tore, Pagoden und Schreine für die Wahrzeichen (mark_asien*.py): geschwungene Dächer mit Sparren und Firsten,
# Kragkonsolen, Lacksäulen, Fachwerkwände, Umgang mit Geländer, Laternen, Pagodenspitze. Eigene Kacheln asien_* aus scratchpad mark/asien/tex.mjs (CC0).
# Achsen: First entlang x, Schauseite nach -y, z oben, Meter. Seiten eines Rechtecks: 0 vorn (-y), 1 rechts (+x), 2 hinten (+y), 3 links (-x);
# auf jeder Seite läuft s von links nach rechts (von außen gesehen), 0 in der Mitte. st: 0 nah, 1 mittel, 2 fern
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mark import Mal, R  # noqa: E402

UNTEN = -1.6
SEITEN = ((0, -1), (1, 0), (0, 1), (-1, 0))  # Außenrichtung je Seite


class MalA(Mal):
    """Wie Mal, legt aber beim Schreiben alle Farbtöne ohne Foto zu ein bis zwei Zeichenaufrufen zusammen: ihre Farbe steckt ohnehin im Atlas"""

    def _neu(self, art, name, *a, **k):
        alt = self.mats.get(name)
        getattr(super(), art)(name, *a, **k)
        if alt and 'i' in alt:  # ein zweiter Eintrag mit demselben Namen ersetzt den ersten und behält dessen Nummer
            self.mats[name]['i'] = alt['i']

    def foto(self, name, *a, **k):
        self._neu('foto', name, *a, **k)

    def farbton(self, name, *a, **k):
        self._neu('farbton', name, *a, **k)

    stapel = True  # gleiche Kleinteile im Atlas übereinander legen (Türme aus vielen verschieden langen Stäben schalten das ab)

    def _abwickeln(self, ob, N, packen):
        """Legt gleiche Kleinteile (Sparren, Konsolen, Ziegelköpfe) im Atlas übereinander: nur eines je Sorte, Himmelsrichtung, Höhe und Seite wird gepackt, die anderen bekommen dessen Platz.
        So bleibt für jedes Teil ein Vielfaches an Bildpunkten, und die Farben laufen nicht ineinander"""
        if self.stapel:
            try:
                return self._stapeln(ob, N, packen)
            except Exception:  # dann eben ohne Stapeln
                import traceback
                traceback.print_exc()
        super()._abwickeln(ob, N, packen)

    def _stapeln(self, ob, N, packen):
        import bpy
        me = ob.data
        nf = len(me.polygons)
        co, lv, plan, mi = np.empty(len(me.vertices) * 3, np.float32), np.empty(nf * 3, np.int32), np.empty(nf, np.int32), np.empty(nf, np.int32)
        me.vertices.foreach_get('co', co)
        me.loops.foreach_get('vertex_index', lv)
        me.attributes['plan'].data.foreach_get('value', plan)
        me.polygons.foreach_get('material_index', mi)
        co, lv = co.reshape(-1, 3).astype(np.float64), lv.reshape(-1, 3)
        plan[np.isin(plan, list(getattr(self, '_pl', {}).values()) or [-9])] = -1
        P = co[lv]
        kreuz = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        fl = np.linalg.norm(kreuz, axis=1) / 2
        nn = kreuz / np.maximum(fl[:, None] * 2, 1e-12)
        eltern = list(range(nf))

        def wurzel(a):
            while eltern[a] != a:
                eltern[a] = eltern[eltern[a]]
                a = eltern[a]
            return a
        kante = {}
        for f in np.nonzero(plan < 0)[0]:  # ebene Stücke aus einem Material
            for k in range(3):
                e = (int(lv[f, k]), int(lv[f, (k + 1) % 3]))
                e = e if e[0] < e[1] else e[::-1]
                g = kante.get(e)
                if g is None:
                    kante[e] = f
                elif mi[g] == mi[f] and nn[g] @ nn[f] > .9995:
                    eltern[wurzel(f)] = wurzel(g)
        stueck = {}
        for f in np.nonzero(plan < 0)[0]:
            stueck.setdefault(wurzel(f), []).append(int(f))
        grenze = {'L0': .8, 'L1': 1.6}.get(ob.name[:2], 3.)
        mitte, vertreter, quelle, ecke = (co.min(0) + co.max(0)) / 2, np.ones(nf, bool), np.arange(nf), np.tile(np.arange(3), (nf, 1))
        muster = {}
        for fs in stueck.values():
            if fl[fs].sum() > grenze or len(fs) > 24:
                continue
            q = np.round((P[fs] - P[fs].reshape(-1, 3).min(0) + .0031) / .012).astype(int)
            n, m = nn[fs[0]], P[fs].reshape(-1, 3).mean(0)
            aussen = 0 if abs(n[2]) > .8 else 1 if (m - mitte)[:2] @ n[:2] > 0 else 2
            tri = [(tuple(sorted(map(tuple, t.tolist()))), f, [tuple(v) for v in t.tolist()]) for t, f in zip(q, fs)]
            k = (int(mi[fs[0]]), tuple(np.round(n * 12).astype(int)), aussen, round(m[2] / 3.2), tuple(sorted(t[0] for t in tri)))
            alt = muster.setdefault(k, {t[0]: (t[1], t[2]) for t in tri})
            for schl, f, v in tri:
                g, w = alt[schl]
                if g != f:
                    vertreter[f], quelle[f] = False, g
                    ecke[f] = [w.index(x) for x in v]
        ganz = np.nonzero(vertreter)[0]
        m2 = bpy.data.meshes.new(me.name + '_muster')
        m2.from_pydata(co.tolist(), [], lv[ganz].tolist())
        for m in me.materials:
            m2.materials.append(m)
        m2.polygons.foreach_set('material_index', mi[ganz])
        m2.attributes.new('plan', 'INT', 'FACE').data.foreach_set('value', plan[ganz])
        m2.uv_layers.new(name='atlas')
        o2 = bpy.data.objects.new(ob.name + '_muster', m2)
        self.sc.collection.objects.link(o2)
        super()._abwickeln(o2, N, packen)
        uv2 = np.empty(len(ganz) * 6, np.float32)
        m2.uv_layers['atlas'].data.foreach_get('uv', uv2)
        platz = np.full(nf, -1)
        platz[ganz] = np.arange(len(ganz))
        uv = uv2.reshape(-1, 3, 2)[platz[quelle][:, None], ecke]
        me.uv_layers['atlas'].data.foreach_set('uv', uv.astype(np.float32).ravel())
        print('  gestapelt: %d von %d Dreiecken liegen auf gleichen' % (nf - len(ganz), nf))
        bpy.data.objects.remove(o2)
        bpy.data.meshes.remove(m2)
        self._waehle([ob], ob)

    def _teile(self, ob):
        teile, grenzen = super()._teile(ob)
        aus, gruppen = [], {}
        for t in teile:
            m = self.mats[t['name']]
            if m['kachel'] or m.get('gitter') or m.get('lose') or m.get('saum'):
                aus.append(t)
                continue
            gruppen.setdefault(m['rau'] < .45, []).append(t)
        for _, ts in sorted(gruppen.items()):
            while ts:
                g, n = [], 0
                while ts and n + len(ts[0]['pos']) < 60000:
                    g.append(ts.pop(0))
                    n += len(g[-1]['pos'])
                gross = max(g, key=lambda t: len(t['pos']))
                ab = np.cumsum([0] + [len(t['pos']) for t in g])
                aus.append({'name': gross['name'], 'idx': np.concatenate([t['idx'] + a for t, a in zip(g, ab)]), **{k: np.concatenate([t[k] for t in g]) for k in ('pos', 'nor', 'uv', 'uv1')}})
        return aus, grenzen

    def pl(self, n, schluessel=None):
        """Abwickelrichtung, die sich gleiche Kleinteile teilen: alle Flächen mit demselben Schlüssel und derselben Richtung liegen im Atlas übereinander"""
        k = (schluessel, tuple(round(float(x), 2) for x in n))
        if not hasattr(self, '_pl'):
            self._pl = {}
        if k not in self._pl:
            self._pl[k] = self.plan(n)
        return self._pl[k]


def lackalter(rot, sonne=.34, fuss=.45):
    """Zusatz für den roten Lack: auf der Schauseite (Süden) fleckig ausgeblichen, am Fuß der Säulen dunkel von Händen und Spritzwasser"""
    hell = tuple(.50 * c + .50 * w for c, w in zip(rot, (.60, .235, .165)))
    dunkel = tuple(c * .30 + .012 for c in rot)

    def mehr(k, c):
        s = k.n('ShaderNodeSeparateXYZ')
        k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
        fleck = k.spanne(k.plus(k.mal(k.rauschen(.8, 3, versatz=23.), .6), k.mal(k.rauschen(4., 3, sx=1, sy=.12, versatz=27.), .4)), .42, .60, .10, 1., weich=True)
        c = k.mix(k.mal(k.spanne(k.mal(s.outputs[1], -1), .15, .95, 0., sonne, weich=True), fleck), c, hell)
        return k.mix(k.spanne(k.plus(k.y, k.mal(k.rauschen(2.5, 3, versatz=31.), .7)), .45, 1.55, fuss, 0., weich=True), c, dunkel)
    return mehr


def farben(M, rot=(.40, .028, .012), ziegel=(1., 1., 1.08), zhell=.20, weiss=(.80, .775, .72), reihe=.30, **kw):
    """Grundausstattung: Ziegel, First, Lack, Sparren, Weiß, Gold, Bronze, Stein, Grün, Dunkel"""
    lack = dict(einfarbig=True, schmutz=.22, var=.07, streifen=.10, patina=0., kante=.006, dreck=(.10, .02, .012), relief=.4)
    s = sum(a * b for a, b in zip(rot, (.2126, .7152, .0722)))
    f = tuple(c / s for c in rot)
    M.foto('ziegel', kw.get('dachbild', 'asien_hongawara'), reihe * 4, einfarbig=True, hell=zhell, farbe=ziegel, schmutz=.25, var=.10, streifen=.30, patina=.12, kante=0, dichte=.45, rau=kw.get('zrau', 1.), dreck=(.05, .05, .048))
    M.foto('first', 'asien_first', 1.12, einfarbig=True, hell=zhell * .95, farbe=ziegel, schmutz=.3, var=.10, streifen=.25, patina=.10, kante=0, dichte=.7, dreck=(.05, .05, .048))
    M.foto('lack', kw.get('lackbild', 'PaintedWood009C'), 1.6, hell=s, farbe=f, nk=.35, rau=kw.get('lrau', .8), mehr=lackalter(rot) if rot[0] > 4 * rot[1] else None, **lack)
    M.foto('sparren', 'asien_sparren', 1.28, hell=s * .95, farbe=f, dichte=.35, **{**lack, 'streifen': 0., 'schmutz': .1})
    M.foto('koepfe', 'asien_koepfe', 1.28, dichte=.7, schmutz=.1, var=.03, streifen=0, kante=0)
    M.farbton('rot', tuple(c * .82 for c in rot), rau=.85, schmutz=.2, var=.07, streifen=.08, kante=.004, dichte=.9, dreck=(.10, .02, .012))
    M.foto('weiss', 'asien_putz', 1.6, einfarbig=True, hell=weiss[1], farbe=tuple(c / weiss[1] for c in weiss), rau=.95, schmutz=.05, var=.02, streifen=.05, patina=0, kante=0, dichte=.8, nk=.5)
    M.farbton('gold', (.72, .47, .12), rau=.35, schmutz=.35, var=.08, streifen=0, kante=.004, dichte=1.8)
    M.farbton('bronze', (.045, .050, .046), rau=.42, schmutz=.3, var=.15, streifen=.1, kante=.004, dichte=.8)
    M.farbton('gruen', (.055, .20, .155), rau=.6, schmutz=.3, var=.08, streifen=.05, kante=0, dichte=.8)
    M.farbton('dunkel', (.030, .012, .010), rau=.9, schmutz=0, var=.1, streifen=0, kante=0, dichte=.25)
    M.farbton('rand', tuple(zhell * .8 * c for c in ziegel), rau=.75, schmutz=.3, var=.16, streifen=.1, kante=.004, dichte=1.)
    M.foto('stein', 'Granite002B', 1.6, einfarbig=True, hell=.36, farbe=(1.05, 1., .92), schmutz=.4, var=.12, streifen=.2, moos=.08, kante=.012, nk=.6)


def schriftfarben(M, *namen):
    """Bilder mit Schrift und Schnitzwerk (eigene Zeichnungen): die Kachel trägt Farbe und Relief, der Atlas nur Schatten"""
    kw = dict(schmutz=.08, var=.03, streifen=.04, patina=0, kante=0, dichte=.5)
    for n, tex, rau in (('raimon', 'raimon', .8), ('tafel', 'furai', .7), ('zierde', 'furai', .38), ('kobuna', 'kobuna', .7), ('shinbashi', 'shinbashi', .8), ('drache', 'drache', .62), ('tafeln', 'tafeln', .6), ('tafeln2', 'tafeln2', .6), ('burg', 'burg', .5)):
        if n in namen:
            M.foto(n, 'asien_' + tex, 1., rau=rau, bild=True, **kw)


def quaderz(N, F, u0, u1, v0, v1, z0, z1, mat, ohne='', **kw):
    """Kasten im Rahmen F = (x, y, nx, ny): u quer (von außen gesehen nach rechts), v nach außen. ohne: o oben, u unten, l links, r rechts, v vorn, h hinten"""
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    f = N.flaeche
    if 'v' not in ohne:
        f([P(u0, v1, z0), P(u1, v1, z0), P(u1, v1, z1), P(u0, v1, z1)], mat, **kw)
    if 'h' not in ohne:
        f([P(u1, v0, z0), P(u0, v0, z0), P(u0, v0, z1), P(u1, v0, z1)], mat, **kw)
    if 'l' not in ohne:
        f([P(u0, v0, z0), P(u0, v1, z0), P(u0, v1, z1), P(u0, v0, z1)], mat, **kw)
    if 'r' not in ohne:
        f([P(u1, v1, z0), P(u1, v0, z0), P(u1, v0, z1), P(u1, v1, z1)], mat, **kw)
    if 'o' not in ohne:
        f([P(u0, v1, z1), P(u1, v1, z1), P(u1, v0, z1), P(u0, v0, z1)], mat, **kw)
    if 'u' not in ohne:
        f([P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z0), P(u0, v1, z0)], mat, **kw)


def rahmen(a, b, u=None):
    """Rahmen (x, y, nx, ny) auf der Wand a -> b (außen rechts der Laufrichtung) an der Stelle u (sonst Mitte), dazu die Länge"""
    L = math.dist(a, b)
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    u = L / 2 if u is None else u
    return (a[0] + dx * u, a[1] + dy * u, dy, -dx), L


def riegel(N, a, b, z0, z1, d, mat, vor=0., lang=0., ohne=''):
    """Waagrechter Balken von a nach b, d dick, um vor nach außen gerückt, an beiden Enden um lang verlängert"""
    F, L = rahmen(a, b)
    quaderz(N, F, -L / 2 - lang, L / 2 + lang, vor - d / 2, vor + d / 2, z0, z1, mat, ohne)


class Gestellt:
    """Netz, das alles Gebaute gedreht (grad, gegen den Uhrzeigersinn) und verschoben ablegt, samt der Abwickelrichtungen: für Dächer und Bauten, die nicht in der Mitte oder quer stehen"""

    def __init__(s, N, dx, dy, grad=0., dz=0.):
        if isinstance(N, Gestellt):  # ein Gestell auf dem anderen
            x0, y0, g0, z0 = N.lage
            (dx, dy, dz), grad, N = N.T((dx, dy, dz)), g0 + grad, N.N0
        s.lage = (dx, dy, grad, dz)
        s.N0, s.v, s.f, s.name = N, N.v, N.f, N.name
        c, q = math.cos(R(grad)), math.sin(R(grad))
        s.T = lambda p: (dx + p[0] * c - p[1] * q, dy + p[0] * q + p[1] * c, p[2] + dz)
        s.rn = lambda n: (n[0] * c - n[1] * q, n[0] * q + n[1] * c, n[2])
        s.mal = _MalGestellt(N.mal, s.rn)

    def punkt(s, p):
        return s.N0.punkt(s.T(p))

    def __getattr__(s, n):  # alle übrigen Bauweisen von Netz laufen über punkt() und flaeche()
        f = getattr(type(s.N0), n)
        return f.__get__(s) if callable(f) else f


class _MalGestellt:
    def __init__(s, M, rn):
        s.__dict__.update(M=M, rn=rn)

    def plan(s, n):
        return s.M.plan(s.rn(n))

    def pl(s, n, schluessel=None):
        return s.M.pl(s.rn(n), schluessel)

    def __getattr__(s, n):
        return getattr(s.M, n)


class Ohne:
    """Netz, das alles Gebaute im Bereich x0 < x < x1, y < y1 wegschneidet (Lücke in einer Traufe)"""

    def __init__(s, N, x0, x1, y1):
        s.N0, s.v, s.f, s.name, s.mal, s.b = N, N.v, N.f, N.name, N.mal, (x0, x1, y1)

    def flaeche(s, pkt, mat, uv=None, plan=-1, **kw):
        p, (x0, x1, y1) = [s.N0.v[q] if isinstance(q, int) else tuple(q) for q in pkt], s.b
        if min(q[0] for q in p) >= x1 or max(q[0] for q in p) <= x0 or min(q[1] for q in p) >= y1:
            return s.N0.flaeche(p, mat, uv=uv, plan=plan, **kw)
        voll = [q + tuple(u) for q, u in zip(p, uv)] if uv else p
        for halb in ([(0, -1, -x0)], [(0, 1, x1)], [(0, 1, x0), (0, -1, -x1), (1, 1, y1)]):
            t = voll
            for a, k, g in halb:  # behalten, wo k * Koordinate >= g
                r = []
                for c, d in zip(t, t[1:] + t[:1]):
                    e, f = k * c[a] - g, k * d[a] - g
                    if e >= 0:
                        r.append(c)
                    if (e > 1e-9 and f < -1e-9) or (e < -1e-9 and f > 1e-9):
                        r.append(tuple(i + (j - i) * e / (e - f) for i, j in zip(c, d)))
                t = r
                if len(t) < 3:
                    break
            if len(t) > 2:
                s.N0.flaeche([q[:3] for q in t], mat, uv=[q[3:] for q in t] if uv else None, plan=plan, **kw)

    def __getattr__(s, n):
        f = getattr(type(s.N0), n)
        return f.__get__(s) if callable(f) else f


class Vorn:
    """Netz, das nur behält, was wenigstens teilweise vor x = x0 liegt (Giebel, die nach hinten im Dach verschwinden)"""

    def __init__(s, N, x0=0.):
        s.N0, s.v, s.f, s.name, s.mal, s.x0 = N, N.v, N.f, N.name, N.mal, x0

    def flaeche(s, pkt, mat, uv=None, plan=-1, **kw):
        if max(q[0] for q in pkt) > s.x0 + 1e-6:
            return s.N0.flaeche(pkt, mat, uv=uv, plan=plan, **kw)

    def __getattr__(s, n):
        return getattr(s.N0, n)


class Dach:
    """Geschwungenes Dach über einem Rechteck. A, B: halbe Ausdehnung der Traufe in x und y; z0: Oberkante der Ziegel an der Traufe (Mitte); hoch: Anstieg bis zum
    oberen Ende. art: 'irimoya' (Fußwalmdach, Giebel nach ±x), 'kirizuma' (Satteldach), 'walm', 'zelt' (Pyramide), 'rock' (umlaufend zwischen zwei Geschossen, tief = Breite).
    dg: so weit reichen die Walme nach innen, ein: Rücksprung des Giebelfelds; hohl: Krümmung (0 gerade); auf: Aufschwung der Ecken, lauf: seine Länge; weit: Ausladung der Ecken.
    firstl: halbe Firstlänge eines Walmdachs, sonst laufen seine Grate unter 45 Grad; ue: Dachüberstand bis zur Wand; reihe: Abstand der Ziegelreihen; haut: Material (Ziegel oder Rinde), dick: Stärke der Traufe über den Sparren"""
    mager = False  # sparsame Firste ohne Stirnziegel (mittlere Stufe großer Bauten mit vielen Dächern)

    def __init__(s, N, st, A, B, z0, hoch, art='irimoya', tief=None, dg=3., ein=.9, hohl=.32, auf=.7, lauf=None, weit=.12, ue=2.4, haut='ziegel', rinde=False, dick=.10, stark=2.4, seiten=None, firstl=None):
        s.N, s.M, s.st, s.A, s.B, s.z0, s.hoch, s.art, s.D = N, N.mal, st, A, B, z0, hoch, art, tief or B
        s.dg, s.ein, s.hohl, s.auf, s.weit, s.ue, s.mat, s.rinde, s.dick, s.stark = dg if art == 'irimoya' else 0., ein, hohl, auf, weit, ue, haut, rinde, dick, stark
        s.reihe = s.M.mats[haut]['breite'] / getattr(s.M, 'dachreihen', 4)  # so viele Ziegelreihen zeigt die Kachel
        s.mehr = (firstl or A - B) - (A - B)  # um so viel rückt der Grat oben nach außen
        s.lauf = lauf or min(A, B) * (.9 if art != 'kirizuma' else 1.2)
        s.seiten = seiten or ((0, 2) if art == 'kirizuma' else (0, 1, 2, 3))
        s.luecke = 0.  # halbe Breite eines Vordachs vorn: keine Ziegelköpfe an der Haupttraufe darunter
        s.spm = 'sparren'  # Kachel der Sparrenlage
        s.welle, s.unten = {}, False  # Seite -> (halbe Breite, Höhe): die Traufe wölbt sich dort zum Karahafu auf und läuft waagrecht ins Dach (Noki-Karahafu)

    # ---------- Fläche ----------
    def halb(s, seite):
        return s.B if seite % 2 else s.A

    def breit(s, seite, d):
        """halbe Breite der Dachfläche in der Tiefe d"""
        if s.art == 'kirizuma':
            return s.A
        if s.art == 'irimoya' and seite % 2 == 0:
            return s.A - min(d, s.dg)
        return max(0., s.halb(seite) - d + (0. if seite % 2 else s.rueck(d)))

    def rueck(s, d):
        """so weit weicht der Grat in der Tiefe d von 45 Grad nach außen ab (erst über der Wand, darunter bleibt die Traufe regelmäßig)"""
        return s.mehr * max(0., (d - s.ue) / (s.D - s.ue)) ** 1.12 if s.mehr and s.art == 'walm' else 0.

    def tiefe(s, seite):
        return s.dg + s.ein if s.art == 'irimoya' and seite % 2 else s.D

    def prof(s, d):
        t = d / s.D
        return s.hoch * ((1 - s.hohl) * t + s.hohl * t * t)

    def laenge(s, d, n=12):
        q = [(d * k / n, s.prof(d * k / n)) for k in range(n + 1)]
        return sum(math.dist(a, b) for a, b in zip(q, q[1:]))

    def heb(s, a, d):
        f = max(0., 1 - max(a, 0.) / s.lauf) ** s.stark
        return f * (1. if s.art == 'kirizuma' else max(0., 1 - (max(0., d) / max(s.D, s.lauf)) ** 1.5))

    def hub(s, seite, q):
        w, h = s.welle[seite]
        return h * (.5 + .5 * math.cos(math.pi * q / w)) if abs(q) < w else 0.

    def wellenfeld(s, seite, mat, d=None):
        """Wandstück unter der aufgewölbten Traufe, in der Tiefe d (sonst an der Wand); nach traufe() aufrufen"""
        w, n, d = s.welle[seite][0], (12, 6, 4)[s.st], d or s.ue
        s.unten = True
        p = [s.P(seite, -w + 2 * w * k / n, d, s.zgrund(d) - .02) for k in range(n + 1)]
        s.unten = False
        z = p[0][2]
        for a, b in zip(p, p[1:]):
            q = [(a[0], a[1], z - .3), (b[0], b[1], z - .3), b, a]
            s.N.flaeche(q, mat, plan=s.M.pl((*SEITEN[seite], 0), 'welle%d' % seite))
        return z

    def P(s, seite, q, d, dz=0., raus=0.):
        """Punkt auf dem Dach: q entlang der Traufe, d nach innen, dz senkrecht dazu, raus waagrecht nach außen"""
        if seite in s.welle:
            dz += s.hub(seite, q) if s.unten else max(0., s.hub(seite, q) - s.prof(d))
        h, v = s.halb(seite), 1 if q > 0 else -1
        r = s.rueck(d)
        f = s.heb(h - abs(q) + (0. if seite % 2 else r), d)
        o = s.weit * f * (0 if s.art == 'kirizuma' else 1)
        nx, ny = SEITEN[seite]
        t = (s.A + r if seite % 2 else s.B) - d + o + raus
        u = q + v * o
        return (nx * t - ny * u, ny * t + nx * u, s.z0 + s.prof(d) + s.auf * f + dz)

    def spalten(s, seite):
        q = ((.24, .46, .64, .78, .89, .96, 1.), (.5, .82, 1.), (.7, 1.))[s.st]
        if s.art == 'zelt':
            q = ((.3, .6, .8, .92, 1.), (.6, 1.), (.7, 1.))[s.st]
        if seite in s.welle:  # genug Spalten für den Bogen
            w, n = s.welle[seite][0] / s.halb(seite), (6, 4, 2)[s.st]
            q = [w * k / n for k in range(1, n + 1)] + [x for x in q if x > w * 1.08]
            return [-x for x in reversed(q)] + [0.] + q
        return [-x for x in reversed(q)] + ([0.] if s.st < 2 else []) + list(q)

    def stufen(s, seite):
        t = s.tiefe(seite)
        if s.art == 'irimoya' and seite % 2 == 0:
            u, o = ((4, 6), (2, 3), (1, 2))[s.st]
            return [s.dg * k / u for k in range(u)] + [s.dg + (t - s.dg) * k / o for k in range(o + 1)]
        n = (7, 3, 2)[s.st] if t > 4 else (4, 2, 1)[s.st]
        if s.art == 'irimoya':
            u, o = ((4, 1), (2, 1), (1, 1))[s.st]
            return [s.dg * k / u for k in range(u)] + [s.dg + (t - s.dg) * k / o for k in range(o + 1)]
        return [t * k / n for k in range(n + 1)]

    def decke(s):
        """Die sichtbare Dachhaut, Ziegelreihen laufen den Hang hinauf"""
        b = s.M.mats[s.mat]['breite']
        for seite in s.seiten:
            nx, ny = SEITEN[seite]
            pl = s.M.plan((nx * .55, ny * .55, .83))
            ds, qs = s.stufen(seite), s.spalten(seite)
            v = [s.laenge(d) / b for d in ds]
            for j in range(len(ds) - 1):
                w0, w1 = s.breit(seite, ds[j]), s.breit(seite, ds[j + 1])
                for i in range(len(qs) - 1):
                    k = [(qs[i] * w0, j), (qs[i + 1] * w0, j), (qs[i + 1] * w1, j + 1), (qs[i] * w1, j + 1)]
                    if w1 < 1e-6:
                        k = k[:3]
                    s.N.flaeche([s.P(seite, q, ds[m]) for q, m in k], s.mat, uv=[(q / b, v[m]) for q, m in k], plan=pl)
        return s

    def rippen(s, r=None, seiten=None, n=7):
        """Rundziegelreihen als echte Wülste (nur ganz nah)"""
        if s.st:
            return s
        b, t = s.M.mats[s.mat]['breite'], s.reihe
        r = r or t * .245
        for seite in seiten or s.seiten:
            nx, ny = SEITEN[seite]
            pl = [s.M.plan((nx * .5 - ny * m * .75, ny * .5 + nx * m * .75, .6)) for m in (-1, 1)]
            m = int((s.halb(seite) - .1) / t)
            for i in range(-m, m):
                q = (i + .5) * t
                de = s.tiefe(seite)
                if s.art != 'kirizuma':
                    a = s.halb(seite) - abs(q)
                    if not (s.art == 'irimoya' and seite % 2 == 0 and a >= s.dg):
                        de = min(de, a)
                        if s.mehr and seite % 2 == 0:
                            u, o = 0., s.D
                            for _ in range(24):
                                u, o = ((u + o) / 2, o) if s.breit(seite, (u + o) / 2) > abs(q) else (u, (u + o) / 2)
                            de = u
                if de < .5:
                    continue
                k = max(2, round(n * de / s.D))
                ds = [de * j / k for j in range(k + 1)]
                R_ = [[s.P(seite, q + du, d, dz) for du, dz in ((-r, .0), (-r * .5, r * .92), (r * .5, r * .92), (r, .0))] for d in ds]
                v = [s.laenge(d) / b for d in ds]
                for j in range(k):
                    for c in range(3):
                        s.N.flaeche([R_[j][c], R_[j][c + 1], R_[j + 1][c + 1], R_[j + 1][c]], s.mat, uv=[((q + du) / b, vv) for du, vv in ((-r + r * .67 * c, v[j]), (-r + r * .67 * (c + 1), v[j]), (-r + r * .67 * (c + 1), v[j + 1]), (-r + r * .67 * c, v[j + 1]))], plan=pl[0 if c == 0 else 1] if c != 1 else pl[0])
        return s

    # ---------- Traufe ----------
    def traufe(s, leiste='weiss', koepfe='weiss', holz='lack', sp=.34, echt=None, fl=.42, n1=.10, n2=.30, w=.115, h=.13, rund=None, spitze='gold', unter='rot', wulst=False, folgt=False):
        """Traufkante mit Ziegelköpfen, Leiste, zwei Lagen Sparren (Flug- und Grundsparren) und Untersicht. echt: Sparren als Körper (sonst Kachel);
        fl: Anteil der Flugsparren am Überstand; sp: Sparrenabstand. echt darf auch die Seiten nennen, die Körper bekommen, z. B. (0, 2)"""
        N, st, M = s.N, s.st, s.M
        wo = (0, 1, 2, 3) if echt in (None, True) else echt or ()
        rund = st == 0 and not s.rinde if rund is None else rund and st == 0
        ue, df, dk = s.ue, s.ue * fl, s.dick
        lh = .15 if leiste else 0.
        if folgt:  # Sparren laufen gleich mit der Dachfläche (Schreinhallen) statt flacher als sie
            n1, n2 = s.prof(df) / df * .97, (s.prof(ue) - s.prof(df)) / (ue - df) * .97
        zu = -dk - lh  # Oberkante der Flugsparren an der Kante
        s.zflug = lambda d: zu + n1 * d - s.prof(d)
        s.zgrund = lambda d: zu - h - .03 + n1 * df + n2 * (d - df) - s.prof(d)
        s.unten = True
        for seite in s.seiten:
            nx, ny = SEITEN[seite]
            echt = st == 0 and seite in wo
            H, qs = s.halb(seite), s.spalten(seite)
            schmal = s.ein if s.art == 'kirizuma' and s.ein > .6 else 0.  # Satteldach: Sparrenlage nur bis zur Giebelwand, den Überstand daneben schließt giebel()
            W = lambda d: H - (0 if s.art == 'kirizuma' else d)
            Wb = lambda d: W(d) - (schmal if d > .07 or st == 1 else 0.)
            vorn, unten_, unten2 = M.plan((nx, ny, 0)), M.plan((0, 0, -1)), M.plan((0, 0, -1))

            def band(d0, dz0, d1, dz1, mat, uv=None, plan=-1, r0=0., r1=0.):
                w0, w1 = (W(d0), W(d1)) if max(d0, d1) < .07 else (Wb(d0), Wb(d1))
                for a, b in zip(qs, qs[1:]):
                    p = [(a * w0, d0, dz0, r0), (b * w0, d0, dz0, r0), (b * w1, d1, dz1, r1), (a * w1, d1, dz1, r1)]
                    kw = {} if uv is None else {'uv': [(q / uv, v) for (q, *_), v in zip(p, (0, 0, 1, 1))]}
                    N.flaeche([s.P(seite, q, d, dz, r) for q, d, dz, r in p], mat, plan=plan, **kw)
            band(0., -dk, 0., 0., 'rand' if not s.rinde else s.mat, plan=vorn)
            if leiste:
                e = 0. if st == 1 else .06
                if st != 1:
                    band(e, -dk - s.prof(e), 0., -dk, 'rand' if not s.rinde else holz, plan=unten_)
                band(e, zu - s.prof(e), e, -dk - s.prof(e), leiste, plan=vorn)
            if st == 2:
                band(ue, s.zgrund(ue), .06, zu - s.prof(.06), unter, plan=unten_)
                continue
            d0 = .14
            if st == 1:  # mittlere Stufe: Kopfreihe, dann beide Sparrenlagen in einem Zug
                b = 1.28 * sp / .32
                band(0., zu - h - .01, 0., zu, 'koepfe', uv=b, plan=M.pl((nx, ny, 0), 'kopf%d' % seite)) if koepfe in ('weiss', 'gold', 'kopfholz') else band(0., zu - h - .01, 0., zu, unter)
                z_ = [(0., zu - h - .01), (df, zu + n1 * df - s.prof(df) - h), (ue, s.zgrund(ue) - h)]
                for a, c in zip(qs, qs[1:]):
                    for (da, za), (de, ze) in zip(z_, z_[1:]):
                        p = [(a * Wb(de), de, ze), (c * Wb(de), de, ze), (c * Wb(da), da, za), (a * Wb(da), da, za)]
                        N.flaeche([s.P(seite, q, d, z) for q, d, z in p], s.spm, uv=[(q / b, d / b) for q, d, _ in p], plan=unten_)
            elif echt:
                band(df, zu + n1 * df - s.prof(df), .06, zu + n1 * .06 - s.prof(.06), unter, plan=unten_)
                band(ue + .05, s.zgrund(ue + .05) + .02, df, s.zgrund(df) + .02, unter, plan=unten2)
                band(df, s.zgrund(df) + .02, df, zu + n1 * df - s.prof(df), unter, plan=M.pl((nx, ny, 0), 'stufe'))
                for da, de, zf, art in ((d0, df + .02, lambda d: zu + n1 * d - s.prof(d), 'f'), (df - .16, ue + .02, s.zgrund, 'g')):
                    m = int((H - schmal - .2) / sp)
                    pq = [M.pl((-ny * k, nx * k, 0), art + str(seite)) for k in (-1, 1)]
                    pu, pv = M.pl((0, 0, -1), art + str(seite)), M.pl((nx, ny, 0), art + str(seite))
                    for i in range(-m, m + 1):
                        q = i * sp
                        e = min(de, H - abs(q) - .14) if s.art != 'kirizuma' else de
                        if e - da < .2:
                            continue
                        p = [s.P(seite, q + u, d, zf(d) + dz) for d in (da, e) for u, dz in ((-w / 2, 0), (w / 2, 0), (w / 2, -h), (-w / 2, -h))]
                        N.flaeche([p[3], p[2], p[1], p[0]], koepfe, plan=pv)
                        N.flaeche([p[7], p[6], p[2], p[3]], holz if art == 'x' else unter, plan=pu)
                        N.flaeche([p[7], p[3], p[0], p[4]], unter, plan=pq[0])
                        N.flaeche([p[2], p[6], p[5], p[1]], unter, plan=pq[1])
            else:
                band(d0 + .02, zu + n1 * d0 - s.prof(d0 + .02), .06, zu - s.prof(.06), unter, plan=unten_)
                b = 1.28 * sp / .32
                v = lambda d: d / b
                for a, c in zip(qs, qs[1:]):
                    for da, de, zf, pl in ((d0, df, lambda d: zu + n1 * d - s.prof(d), unten_), (df - .16, ue, s.zgrund, unten2)):
                        p = [(a * Wb(de), de), (c * Wb(de), de), (c * Wb(da), da), (a * Wb(da), da)]
                        N.flaeche([s.P(seite, q, d, zf(d) - h) for q, d in p], s.spm, uv=[(q / b, v(d)) for q, d in p], plan=pl)
                for d, zf in ((d0, lambda d: zu + n1 * d - s.prof(d)), (df - .16, s.zgrund)):
                    band(d, zf(d) - h - .01, d, zf(d) + .02 + .20 * max(0., n2 - n1), 'koepfe', uv=b, plan=M.pl((nx, ny, 0), 'kopf%d' % seite)) if koepfe in ('weiss', 'gold', 'kopfholz') else band(d, zf(d) - h - .01, d, zf(d) + .02 + .20 * max(0., n2 - n1), unter)
            if schmal and st < 2:  # seitlicher Abschluss der Sparrenlage
                for v_ in (-1, 1):
                    q_ = v_ * (H - schmal)
                    zf = lambda d: (zu + n1 * d - s.prof(d) if d <= df else s.zgrund(d)) - h
                    dd = [.05] + [df * k / 2 for k in (1, 2)] + [df + (ue - df) * k / 3 for k in (1, 2, 3)]
                    for da, de in zip(dd, dd[1:]):
                        p = [s.P(seite, q_, da, zf(da)), s.P(seite, q_, de, zf(de)), s.P(seite, q_, de, -dk * .85), s.P(seite, q_, da, -dk * .85)]
                        N.flaeche(p if v_ > 0 else p[::-1], unter)
            if rund:
                s.maru(seite, wulst=wulst)
        if s.art != 'kirizuma' and st < 2:  # Gratsparren an den Ecken
            for seite in range(4):
                if not {seite, (seite + 1) % 4} & set(s.seiten):
                    continue
                p = lambda d, dz, quer: s._ecke(seite, d, dz, quer)
                b, hh = .13, .26
                za, ze = zu - .02, s.zgrund(ue) - .02
                a0, a1 = .02, ue + .1
                q = [[p(a0, za + dz, u) for u, dz in ((-b, 0), (b, 0), (b, -hh), (-b, -hh))], [p(a1, ze + dz, u) for u, dz in ((-b, 0), (b, 0), (b, -hh * 1.3), (-b, -hh * 1.3))]]
                N.flaeche([q[0][3], q[0][2], q[0][1], q[0][0]], spitze or unter)
                N.flaeche([q[1][3], q[1][2], q[0][2], q[0][3]], unter)
                N.flaeche([q[1][3], q[0][3], q[0][0], q[1][0]], unter)
                N.flaeche([q[0][2], q[1][2], q[1][1], q[0][1]], unter)
        s.unten = False
        return s

    def _ecke(s, seite, d, dz=0., quer=0.):
        """Punkt auf dem Grat an der rechten Ecke der Seite, in der Tiefe d, quer dazu verschoben (von außen gesehen nach rechts)"""
        x, y, z = s.P(seite, s.halb(seite) - d + (0. if seite % 2 else s.rueck(d)), d, dz)
        nx, ny = SEITEN[seite]
        dx, dy = nx - ny, ny + nx  # nach außen über die Ecke
        l = math.hypot(dx, dy)
        dx, dy = dx / l, dy / l
        return (x - dy * quer, y + dx * quer, z)

    def maru(s, seite, r=None, lang=.16, wulst=True):
        """Köpfe der Rundziegel an der Traufe: runde Scheibe und kurzer Wulst, dazwischen hängende Flachziegel"""
        N, M, t = s.N, s.M, s.reihe
        r = r or t * .27
        nx, ny = SEITEN[seite]
        pv, po = M.pl((nx, ny, 0), 'maru%d' % seite), M.pl((0, 0, 1), 'maru%d' % seite)
        m = int((s.halb(seite) - .06) / t)
        for i in range(-m, m):
            q = (i + .5) * t
            if seite == 0 and abs(q) < s.luecke:  # dort läuft ein Vordach weiter
                continue
            ring = [(math.cos(R(a)) * r, math.sin(R(a)) * r + .012) for a in (0, 60, 120, 180, 240, 300)]
            p = [s.P(seite, q + u, 0., dz, .05) for u, dz in ring]
            N.flaeche(p, 'rand', plan=pv)
            if not wulst:
                continue
            h = [s.P(seite, q + u, lang, dz) for u, dz in ring[:4]]
            for k in range(3):
                N.flaeche([p[k + 1], p[k], h[k], h[k + 1]], 'rand', plan=po)

    # ---------- Firste ----------
    def grat(s, pfad, b=.30, h=.32, auf=0., mat='first', kappe='rand', hebung=None, tief=.18):
        """Aufgemauerter First entlang pfad (Punkte auf dem Dach): geschichtete Flachziegel, obenauf eine Reihe Rundziegel. auf: das letzte Stück steigt um so viel, hebung: eigene Höhe je Punkt"""
        N, M = s.N, s.M
        n, br = len(pfad), M.mats[mat]['breite']
        pts = []
        for i, p in enumerate(pfad):
            a, c = pfad[max(i - 1, 0)], pfad[min(i + 1, n - 1)]
            l = math.hypot(c[0] - a[0], c[1] - a[1]) or 1.
            qx, qy = (c[1] - a[1]) / l, -(c[0] - a[0]) / l
            pts.append((p[0], p[1], p[2], qx, qy, hebung[i] if hebung else auf * (i / (n - 1)) ** 4))
        prof = [(b / 2, -tief), (b / 2 * .92, h), (b * .26, h + b * .26), (-b * .26, h + b * .26), (-b / 2 * .92, h), (-b / 2, -tief)]
        if s.st == 2 or s.mager:
            prof = [(b / 2, -tief), (b * .3, h + b * .2), (-b * .3, h + b * .2), (-b / 2, -tief)]
        ring = [[(x + qx * u, y + qy * u, z + dz + (hb if dz > 0 else 0.)) for u, dz in prof] for x, y, z, qx, qy, hb in pts]
        lauf = [0.]
        for a, c in zip(pts, pts[1:]):
            lauf.append(lauf[-1] + math.dist(a[:3], c[:3]))
        m = len(prof) - 1
        for i in range(n - 1):
            for k in range(m):
                seite = k in (0, m - 1)
                q = [ring[i][k], ring[i + 1][k], ring[i + 1][k + 1], ring[i][k + 1]]
                v0, v1 = (0, (h + tief) / br) if k == 0 else ((h + tief) / br, 0)
                if seite:
                    N.flaeche(q, mat, uv=[(lauf[i] / br, v0), (lauf[i + 1] / br, v0), (lauf[i + 1] / br, v1), (lauf[i] / br, v1)])
                else:
                    N.flaeche(q, kappe)
        N.flaeche(ring[0], kappe)
        N.flaeche(ring[-1][::-1], kappe)
        return [(x, y, z + hb) for x, y, z, _, _, hb in pts]

    def oni(s, p, nx, ny, b=.6, h=.7, horn=True, mat='rand'):
        """Stirnziegel (Onigawara) am Ende eines Firsts bei p, schaut nach (nx, ny); horn: runder Ziegel, der schräg nach oben ragt"""
        N, st = s.N, s.st
        if st == 2 or s.mager:
            return
        P = lambda u, v, z: (p[0] - ny * u + nx * v, p[1] + nx * u + ny * v, p[2] + z)
        um = [(-.5, -.12), (.5, -.12), (.60, .22), (.44, .60), (.20, .86), (0, 1.), (-.20, .86), (-.44, .60), (-.60, .22)] if st == 0 else [(-.5, -.1), (.5, -.1), (.5, .5), (0, 1.), (-.5, .5)]
        v0, v1 = -.06, .10
        aussen = [P(u * b, v1, z * h) for u, z in um]
        if st == 0:  # Gesicht als flacher Buckel
            innen = [P(u * b * .55, v1 + .10, (.38 + (z - .38) * .5) * h) for u, z in um]
            for k in range(len(um)):
                j = (k + 1) % len(um)
                N.flaeche([aussen[k], aussen[j], innen[j], innen[k]], mat)
            N.flaeche(innen, mat)
        else:
            N.flaeche(aussen, mat)
        hinten = [P(u * b, v0, z * h) for u, z in um]
        for k in range(len(um)):
            j = (k + 1) % len(um)
            N.flaeche([aussen[j], aussen[k], hinten[k], hinten[j]], mat)
        N.flaeche(hinten[::-1], mat)
        if horn and st == 0 and getattr(s, 'hornig', True):  # Korea kennt den schrägen Rundziegel nicht
            r, l = .07, .38 * max(.7, h)
            a, e = [[P(math.cos(R(60 * k)) * r, v, z + math.sin(R(60 * k)) * r) for k in range(6)] for v, z in ((-.1, h * .93), (l, h * .93 + l * .55))]
            for k in range(6):
                j = (k + 1) % 6
                N.flaeche([a[k], e[k], e[j], a[j]][::-1], mat)
            N.flaeche(e, mat)

    def firste(s, hb=.42, hh=.55, gb=.28, gh=.24, ende=.35, fallend=.55, zipfel=True, mat='first', kappe='rand', nur=False):
        """Hauptfirst mit Stirnziegeln, abfallende Firste neben dem Giebel und Eckgrate mit aufgebogener Spitze. hb, hh: Breite und Höhe des Hauptfirsts, gb, gh: der übrigen. nur: allein der Hauptfirst (Rindendächer haben keine Grate aus Ziegeln)"""
        st, A, B = s.st, s.A, s.B
        n = (6, 4, 1)[st]
        if s.art in ('irimoya', 'kirizuma', 'walm'):
            W = s.breit(0, s.D)
            xs = [-1 + 2 * k / (2 * n) for k in range(2 * n + 1)]
            pf = [s.P(0, x * W, s.D, .02) for x in xs]
            pf = s.grat([(x, 0., z) for x, _, z in pf], hb, hh, hebung=[ende * abs(q) ** 5 for q in xs], tief=.06 + hb / 2 * s.hoch / s.D * (1 + s.hohl), mat=mat, kappe=kappe)
            if nur and mat != 'first' and st == 0:  # Firstkasten der Schreine: goldene Wappenscheiben an den Seiten
                m = max(2, round(2 * W / 2.6))
                for i in range(m):
                    for v in (-1, 1):
                        N_ = s.N
                        x, r_ = -W + 2 * W * (i + .5) / m, hh * .30
                        N_.flaeche([(x - v * math.cos(R(a)) * r_, v * (hb / 2 + .015), s.P(0, 0., s.D)[2] + hh * .45 + math.sin(R(a)) * r_) for a in range(0, 360, 45)], 'gold')
            for v in (-1, 1):
                x, _, z = pf[0 if v < 0 else -1]
                s.oni((x, 0., z), v, 0, hb * 1.7, hh * 1.75, mat='rand' if mat == 'first' else mat, horn=mat == 'first')
        if nur:
            return s
        k = (6 if s.art != 'rock' and s.art != 'zelt' else 4, 3 if s.art != 'rock' else 2, 1)[st]
        if s.art in ('irimoya', 'kirizuma'):
            unten = (s.dg * .55 if s.art == 'irimoya' else s.D * .20) if fallend is None else fallend * (s.dg if s.art == 'irimoya' else s.D * .4)
            for seite in (0, 2):
                for v in (-1, 1):
                    q = v * (s.breit(0, s.D) - (.55 if s.art == 'irimoya' else .95))
                    pf = [s.P(seite, q, s.D - .15 - (s.D - .15 - unten) * i / k) for i in range(k + 1)]
                    e = s.grat(pf, gb, gh, .10)[-1]
                    nx, ny = SEITEN[seite]
                    s.oni(e, nx, ny, gb * 1.7, gh * 1.9, horn=False)
        if s.art != 'kirizuma':
            oben = s.dg - .25 if s.art == 'irimoya' else s.D - .1
            for seite in range(4):
                nx, ny = SEITEN[seite]
                dx, dy = (nx - ny) * .7071, (ny + nx) * .7071
                teil = [(oben, .28 * oben, gh), (.30 * oben, .12, gh * .55)] if zipfel and st == 0 and oben > 2 else [(oben, .12, gh * .9)]
                for d0, d1, hh_ in teil:
                    pf = [s._ecke(seite, d0 + (d1 - d0) * i / k) for i in range(k + 1)]
                    e = s.grat(pf, gb, hh_, .16 if d1 < .2 else .12)[-1]
                    s.oni(e, dx, dy, gb * 1.5, hh_ * 1.5 + .1, horn=d1 < .2)
        return s

    # ---------- Giebel ----------
    def giebel(s, feld='weiss', holz='lack', brett=.55, zier='gold', gitter=False, unter='rot', ort=(.30, 6)):
        """Giebel an den Schmalseiten: Ortgang mit Ziegelrand, geschwungene Windbretter, Hängezierde (Gegyo) und zurückgesetztes Feld. ort: Abstand und Ecken der Rundziegel am Ortgang"""
        N, st, M = s.N, s.st, s.M
        W, D = s.breit(0, s.D), s.D
        d0 = s.dg if s.art == 'irimoya' else 0.
        n = (7, 4, 2)[st]
        ds = [d0 + (D - d0) * k / n for k in range(n + 1)]
        kd = max(.20, s.dick * .92) if s.rinde else .20  # so dick ist der Rand des Dachs am Ortgang
        ein, oz = s.ein, .06 if st == 0 and not s.rinde else 0.
        for v in (-1, 1):
            nx = v
            P = lambda y, d, x, dz: (v * x, y * (s.B - d), s.P(0, v * min(x, s.A), d, dz)[2])
            pl = M.plan((v, 0, 0))
            for y in (-1, 1):
                dreh = (y * v > 0)
                F = lambda p, m, **kw: N.flaeche(p if dreh else p[::-1], m, **kw)
                for a, b in zip(ds, ds[1:]):
                    F([P(y, a, W, -kd), P(y, b, W, -kd), P(y, b, W, oz), P(y, a, W, oz)][::-1], 'rand' if not s.rinde else s.mat, plan=pl)
                    if st == 2:  # nur die Untersicht des Ortgangs, sonst sieht man dort durch das Dach
                        F([P(y, a, W - ein, -kd + .01), P(y, b, W - ein, -kd + .01), P(y, b, W, -kd + .01), P(y, a, W, -kd + .01)][::-1], unter)
                        continue
                    bh = lambda d: brett * (1 + .25 * (1 - (d - d0) / (D - d0)))
                    F([P(y, a, W - .10, -kd - bh(a)), P(y, b, W - .10, -kd - bh(b)), P(y, b, W - .10, -kd + .02), P(y, a, W - .10, -kd + .02)][::-1], holz)
                    F([P(y, a, W - .24, -kd - bh(a)), P(y, b, W - .24, -kd - bh(b)), P(y, b, W - .10, -kd - bh(b)), P(y, a, W - .10, -kd - bh(a))][::-1], holz)
                    F([P(y, a, W - .24, -kd + .02), P(y, b, W - .24, -kd + .02), P(y, b, W - .24, -kd - bh(b)), P(y, a, W - .24, -kd - bh(a))][::-1], holz)
                    F([P(y, a, W - ein, -kd + .01), P(y, b, W - ein, -kd + .01), P(y, b, W, -kd + .01), P(y, a, W, -kd + .01)][::-1], unter)  # Untersicht des Ortgangs
                if s.art == 'kirizuma' and st < 2:  # Stirn der Windbretter an der Traufe
                    bh = brett * 1.25
                    q = [P(y, 0, W - .24, -kd - bh), P(y, 0, W - .10, -kd - bh), P(y, 0, W - .10, -kd + .02), P(y, 0, W - .24, -kd + .02)]
                    N.flaeche(q if y * v < 0 else q[::-1], zier or holz)
                if st == 0 and not s.rinde:  # quer liegende Rundziegel am Ortgang
                    L, m, e6 = s.laenge(D), int(s.laenge(D) / ort[0]), ort[1]
                    for i in range(m):
                        d = d0 + (D - d0) * (i + .5) / m
                        c = P(y, d, W + .015, .03)
                        ring = [(c[0], c[1] + math.cos(R(a)) * .075, c[2] + math.sin(R(a)) * .075) for a in (360 / e6 * i for i in range(e6))]
                        N.flaeche(ring if v > 0 else ring[::-1], 'rand', plan=M.pl((v, 0, 0), 'ort'))
                        for k in (0, 1, 2, 3 if y < 0 else 5) if e6 == 6 else (0, 1):
                            q = [ring[(k + 1) % e6], ring[k], (ring[k][0] - v * .30, *ring[k][1:]), (ring[(k + 1) % e6][0] - v * .30, *ring[(k + 1) % e6][1:])]
                            N.flaeche(q if v > 0 else q[::-1], 'rand', plan=M.pl((0, 0, 1), 'ort%d' % v))
            # Giebelfeld
            x = W - ein
            di = s.dg + ein if s.art == 'irimoya' else None
            oben = [(y * (s.B - d), s.P(0, v * x, d, -kd + .01)[2]) for y, dl in ((1, ds[::-1]), (-1, ds)) for d in dl]
            if s.art == 'irimoya':
                zb = s.z0 + s.prof(di)
                zu_ = s.z0 + s.prof(d0) - .45
                unten = [(-(s.B - d0 - .05), zu_), (s.B - d0 - .05, zu_)]
                um = unten + [(y, z) for y, z in sorted(set((round(y, 4), round(z, 4)) for y, z in oben), key=lambda p: -p[0]) if z > zu_ + .2]
                p = [(v * x, y, z) for y, z in um]
                N.flaeche(p if v > 0 else p[::-1], feld, plan=M.plan((v, 0, 0)))
                s.giebelfeld = (x, zb)
                if st == 0:
                    zt = lambda y: s.P(0, v * x, s.B - abs(y), -kd + .01)[2]
                    F_ = (v * x, 0., v, 0.)
                    hw = lambda z: next((y / 100 for y in range(int(s.B * 100), 0, -5) if zt(y / 100) >= z), .1)  # halbe Breite des Felds in der Höhe z
                    h1 = zb + (zt(0) - zb) * .10
                    br = min(s.B - di, hw(h1 + .16))
                    quaderz(N, F_, -br, br, 0, .10, zb, h1 + .12, holz, 'h')
                    if gitter:
                        m = int(br / .24)
                        for i in range(-m, m + 1):
                            y = i * .24
                            if zt(y) - h1 > .3:
                                quaderz(N, F_, y - .03, y + .03, 0, .05, h1, zt(y), holz, 'hou')
                    else:
                        z2 = zb + (zt(0) - zb) * .52
                        b2 = max(.3, hw(z2 + .04))
                        quaderz(N, F_, -b2, b2, 0, .12, z2 - .18, z2, holz, 'h')
                        for y in (-br * .42, 0, br * .42):
                            quaderz(N, F_, y - .10, y + .10, 0, .10, h1, min(z2, zt(y)), holz, 'hou')
                        quaderz(N, F_, -.10, .10, 0, .10, z2, zt(0), holz, 'hou')
            if st == 0 and zier:  # Gegyo: hängende Zierde unter der Giebelspitze
                zt = s.P(0, v * W, D, -kd)[2] - brett * .75
                g = brett * 1.05
                um = [(0, -1.25), (.18, -1.02), (.52, -.86), (.62, -.55), (.40, -.30), (.52, -.02), (.25, .12), (0, .15), (-.25, .12), (-.52, -.02), (-.40, -.30), (-.62, -.55), (-.52, -.86), (-kd + .02, -1.02)]
                for xx, vz in ((W - .06, 1), (W - .14, -1)):
                    p = [(v * xx, v * u * g, zt + z * g) for u, z in um]
                    N.flaeche(p if vz > 0 else p[::-1], holz)
                p = [(v * (W - .055), v * math.cos(R(60 * k)) * .14 * g / .55, zt - .35 * g + math.sin(R(60 * k)) * .14 * g / .55) for k in range(6)]
                N.flaeche(p, zier)
        return s


def giebelwand(D, y0, y1, z, mat='weiss', x=None, holz='lack', balken=(), dz=.17):
    """Wand unter einem Satteldach an beiden Schmalseiten, von y0 bis y1, ab Höhe z bis unter die Dachhaut. balken: (Höhe über z, halbe Breite) je Querbalken, dazu eine Mittelstütze"""
    N, x = D.N, x or D.A - D.ein + .02
    zt = lambda y: D.P(0, x, D.B - abs(y), -dz)[2]
    n = (10, 6, 4)[D.st]
    ys = sorted({y0 + (y1 - y0) * k / n for k in range(n + 1)} | {0.})
    for s in (-1, 1):
        p = [(s * x, y0, z), (s * x, y1, z)] + [(s * x, y, zt(y)) for y in ys[::-1]]
        N.flaeche(p if s > 0 else p[::-1], mat, plan=N.mal.plan((s, 0, 0)))
        if D.st < 2 and balken:
            for h, w in balken:
                quaderz(N, (s * x, 0., s, 0), -w, w, 0, .15, z + h, z + h + .22, holz, 'h')
            quaderz(N, (s * x, 0., s, 0), -.11, .11, 0, .13, z + balken[-1][0] + .2, zt(0), holz, 'hou')


# ---------- Holzbau ----------
def saeule(N, x, y, z0, z1, r, st, mat='lack', fuss='bronze', stein='stein', fh=.55, n=None, kissen=True):
    """Runde Lacksäule auf Steinplatte, mit Metallschuh; oben etwas eingezogen"""
    n = n or (16, 6, 4)[st]
    b = N.mal.mats[mat]['breite']
    zs = [z0 + (.12 if kissen else 0), z1 - .5, z1] if st == 0 else [z0, z1]
    rs = [r, r, r * .88] if st == 0 else [r, r]
    ringe = [[(x + math.cos(2 * math.pi * i / n) * q, y + math.sin(2 * math.pi * i / n) * q, z) for i in range(n)] for q, z in zip(rs, zs)]
    um = max(1, round(2 * math.pi * r / b))
    for (a, za), (c, zc) in zip(zip(ringe, zs), zip(ringe[1:], zs[1:])):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([a[i], a[j], c[j], c[i]], mat, uv=[(za / b, um * i / n), (za / b, um * (i + 1) / n), (zc / b, um * (i + 1) / n), (zc / b, um * i / n)])  # Maserung läuft den Stamm hinauf
    if st == 2:
        return
    if fuss and st < 2:
        N.dreh([(r * 1.10, z0 + .10), (r * 1.10, z0 + fh - .05), (r * 1.02, z0 + fh)] if st == 0 else [(r * 1.12, z0), (r * 1.06, z0 + fh)], fuss, n=n, mitte=(x, y), zu=False)
    if kissen and st == 0:
        N.dreh([(r * 1.75, z0 - .05), (r * 1.75, z0 + .05), (r * 1.35, z0 + .13), (r * .9, z0 + .13)], stein, n=12, mitte=(x, y), zu=False)


def arm(N, F, l, d, z0, h, mat, v=0., vorn=False, ohne=''):
    """Bootsförmiger Tragarm (Hijiki), quer im Rahmen F, halbe Länge l, Dicke d, Unterkante z0, an der Stelle v nach außen; vorn: läuft nach außen statt quer"""
    x, y, nx, ny = F
    P = (lambda u, t, z: (x + nx * u - ny * t, y + ny * u + nx * t, z)) if vorn else (lambda u, t, z: (x - ny * u + nx * (v + t), y + nx * u + ny * (v + t), z))
    e, k = min(.22, l * .5), h * .62
    links = [(-l, z0 + h), (-l, z0 + k), (-l + e, z0)] if not vorn else [(0., z0 + h), (0., z0)]
    um = links + [(l - e, z0), (l, z0 + k), (l, z0 + h)]
    a = [P(u, d / 2, z) for u, z in um]
    b = [P(u, -d / 2, z) for u, z in um]
    dreh = vorn
    N.flaeche(a[::-1] if dreh else a, mat)
    if 'h' not in ohne:
        N.flaeche(b if dreh else b[::-1], mat)
    for i in range(0 if not vorn else 1, len(um) - 1):
        q = [a[i], b[i], b[i + 1], a[i + 1]]
        N.flaeche(q[::-1] if dreh else q, mat)


def konsole(N, F, z, stufen, st, sp=.42, m=.30, mat='rot', kopf='weiss', quer=.62, ecke=False, hs=.34):
    """Kragkonsole (Tokyo) am Säulenkopf: großer Block, dann je Stufe ein Arm nach außen, darauf ein Querarm mit drei Blöcken. Liefert (Ausladung, Höhe) der letzten Stufe.
    sp: Ausladung je Stufe, m: Blockgröße, hs: Höhe je Stufe"""
    h = hs * .62
    if st == 0:
        quaderz(N, F, -m * .85, m * .85, -m * .85, m * .85, z, z + hs * .8, mat, 'o')
    for k in range(stufen + 1):
        zk = z + hs * .8 + k * hs
        v = k * sp
        w = quer * (1 if ecke is False else .8) * (1. if k < stufen else .85)
        if st == 0:
            if k < stufen:
                arm(N, F, v + sp + m * .45, m * .5, zk, h, mat, vorn=True)
                quaderz(N, F, -m * .25, m * .25, v + sp + m * .45, v + sp + m * .47, zk + h * .55, zk + h, kopf, 'hulr') if kopf else None
            arm(N, F, w, m * .5, zk, h, mat, v=v, ohne='h')
            for u in (-w + m * .5, 0, w - m * .5):
                quaderz(N, F, u - m * .5, u + m * .5, v - m * .42, v + m * .42, zk + h, zk + hs + .01, mat, 'oh')
        elif st == 1:
            quaderz(N, F, -w, w, max(0, v - sp * .6), v + m * .3, zk, zk + hs, mat, 'oh')
        elif st == 3:  # mittlere Stufe kleiner Pagoden: zwei Kästen für alle Lagen
            if k in (0, stufen):
                quaderz(N, F, -w, w, 0, v + m * .3, zk if k else z, zk + hs, mat, 'oh')
    return stufen * sp, z + hs * .8 + (stufen + 1) * hs


def konsolkranz(N, X, Y, z, stufen, st, sp=.42, m=.30, hs=.36, holz='lack', mat='rot', weiss='weiss', gold='gold', whoch=None, quer=.62, rippen=True, leicht=False, plakette=None):
    """Umlaufender Kranz aus Konsolen über den Außensäulen (Lagen X, Y): weiße Wandfelder mit Mittelstütze, durchlaufende Balken je Stufe, weiße Rippen (Shirin), außen die Fußpfette.
    Liefert (Ausladung, Oberkante der Pfette)"""
    ax, ay = X[-1], Y[-1]
    h, z1 = hs * .62, z + hs * .8
    wh = whoch or hs * 1.5
    oben = z1 + (stufen + 1) * hs
    for seite, (a, b) in enumerate(kanten(ring(ax, ay))):
        F0, L = rahmen(a, b)
        nx, ny = F0[2:]
        lagen = [q for q in (X if seite % 2 == 0 else Y)]
        for u in lagen if st < 2 else ():
            F = (F0[0] - ny * u, F0[1] + nx * u, nx, ny)
            rand = abs(abs(u) - L / 2) < .01
            konsole(N, F, z, stufen, 3 if st == 1 and stufen > 1 else 1 if leicht else st, sp, m, mat, quer=quer, ecke=rand, hs=hs, kopf=weiss)
            if st == 0 and gold and stufen > 1:
                rostrum(N, F, z1 + (stufen - .55) * hs, sp * (stufen - .1) + m, mat, gold)
            if st == 0 and plakette:
                v = (stufen - 1) * sp + m * .5
                quaderz(N, F, -.10, .10, v, v + .02, z1 + (stufen - 1.9) * hs, z1 + (stufen - 1.1) * hs, plakette, 'h')
        feld(N, a, b, z, z + wh, weiss)
        feld(N, a, b, z + wh, oben + 1.1, mat)
        if st == 2:
            continue
        for k in range(1, stufen + 1):
            v = k * sp
            if st == 1 and k < stufen:
                continue
            riegel(N, a, b, z1 + k * hs + h, z1 + k * hs + hs + (.18 if k == stufen else 0), .20 if k == stufen else .15, holz, vor=v, lang=v + (.35 if k == stufen else .1))
        riegel(N, a, b, z1 + hs * .9, z1 + hs * 1.5, .14, holz, vor=.05)
        if st == 0:
            for u0, u1 in zip(lagen, lagen[1:]):
                um, w = (u0 + u1) / 2, u1 - u0
                F = (F0[0] - ny * um, F0[1] + nx * um, nx, ny)
                quaderz(N, F, -.10, .10, 0, .08, z, z + wh, mat, 'hou')
                quaderz(N, F, -.16, .16, 0, .10, z + wh - .10, z + wh, mat, 'ho')
                if rippen and stufen > 1:  # Shirin: weiße, nach außen geneigte Rippen zwischen erster und zweiter Stufe
                    za, zb, va, vb = z1 + 2 * hs - .02, z1 + 2 * hs + h + .10, sp + .08, 2 * sp - .08
                    P = lambda u, v, zz: (F[0] - ny * u + nx * v, F[1] + nx * u + ny * v, zz)
                    br = w / 2 - quer * .9
                    N.flaeche([P(-br, vb, zb), P(-br, va, za), P(br, va, za), P(br, vb, zb)], mat)
                    n = max(3, round(2 * br / .27))
                    for i in range(n):
                        u = -br + 2 * br * (i + .5) / n
                        N.flaeche([P(u - .045, vb + .02, zb - .02), P(u - .045, va + .02, za - .02), P(u + .045, va + .02, za - .02), P(u + .045, vb + .02, zb - .02)], weiss)
        # Eckarm in der Diagonalen
        if st == 0 and stufen:
            x, y = b
            dx, dy = nx - ny, ny + nx
            Fd = (x, y, dx * .7071, dy * .7071)
            for k in range(stufen) if not leicht else ():
                arm(N, Fd, ((k + 1) * sp) * 1.414 + m * .4, m * .55, z1 + k * hs, h, mat, vorn=True)
                quaderz(N, Fd, -m * .5, m * .5, (k + 1) * sp * 1.414 - m * .5, (k + 1) * sp * 1.414 + m * .5, z1 + k * hs + h, z1 + (k + 1) * hs, mat, 'o')
            if gold:
                rostrum(N, Fd, z1 + (stufen - .55) * hs, sp * (stufen + .2) * 1.414 + m, mat, gold)
    return stufen * sp, oben + .18


def rostrum(N, F, z, l, mat, spitze='gold'):
    """Schräg nach unten aus der Konsole ragender Hebelarm (Odaruki) mit Metallkappe"""
    x, y, nx, ny = F
    P = lambda u, v, zz: (x - ny * u + nx * v, y + nx * u + ny * v, zz)
    b, h = .09, .16
    a, e = [[P(u, v, zz + dz) for u, dz in ((-b, 0), (b, 0), (b, h), (-b, h))] for v, zz in ((l * .35, z + l * .22), (l, z))]
    for k in range(4):
        j = (k + 1) % 4
        N.flaeche([a[k], a[j], e[j], e[k]], mat)
    N.flaeche(e, spitze)


def ring(ax, ay):
    return [(-ax, -ay), (ax, -ay), (ax, ay), (-ax, ay)]


def kanten(r):
    return list(zip(r, r[1:] + r[:1]))


def feld(N, a, b, z0, z1, mat, plan=True, vor=0., uv=None):
    """Schlichtes Wandfeld von a nach b, außen rechts der Laufrichtung"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, z: (x - ny * u + nx * vor, y + nx * u + ny * vor, z)
    N.flaeche([P(-L / 2, z0), P(L / 2, z0), P(L / 2, z1), P(-L / 2, z1)], mat, plan=N.mal.plan((nx, ny, 0)) if plan else -1)


def staebe(N, a, b, z0, z1, mat, st, t=.16, d=.07, vor=0., dahinter=None, tief=.12):
    """Stabfenster (Renji) oder Lattenzaun: senkrechte, übereck gestellte Stäbe; dahinter: Material einer dunklen Fläche"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    if dahinter:
        N.flaeche([P(-L / 2, -tief, z0), P(L / 2, -tief, z0), P(L / 2, -tief, z1), P(-L / 2, -tief, z1)], dahinter)
    if st:
        N.flaeche([P(-L / 2, vor, z0), P(L / 2, vor, z0), P(L / 2, vor, z1), P(-L / 2, vor, z1)], mat)
        return
    n = max(1, round(L / t))
    pl = [N.mal.pl((nx * .7 - ny * k * .7, ny * .7 + nx * k * .7, 0), 'stab%.1f' % z0) for k in (-1, 1)]
    for i in range(n):
        u = -L / 2 + L * (i + .5) / n
        for k, (u0, v0, u1, v1) in enumerate(((-d, 0, 0, d), (0, d, d, 0))):
            N.flaeche([P(u + u0, vor + v0 - d, z0), P(u + u1, vor + v1 - d, z0), P(u + u1, vor + v1 - d, z1), P(u + u0, vor + v0 - d, z1)], mat, plan=pl[k])


def regenbogen(N, a, b, z0, z1, d, mat, zier='weiss', vor=0.):
    """Leicht gewölbter Hauptbalken (Koryo) über einer Durchfahrt, an den Enden dünner, mit weißen Ranken"""
    F, L = rahmen(a, b)
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * (v + vor), y + nx * u + ny * (v + vor), z)
    um = [(-L / 2, z0 + .02), (-L / 2 + .28, z0 + .02), (-L / 2 + .55, z0 + .14), (-L / 5, z0 + .20), (L / 5, z0 + .20), (L / 2 - .55, z0 + .14), (L / 2 - .28, z0 + .02), (L / 2, z0 + .02), (L / 2, z1 - .10), (L / 4, z1), (-L / 4, z1), (-L / 2, z1 - .10)]
    N.flaeche([P(u, d / 2, z) for u, z in um], mat)
    N.flaeche([P(u, -d / 2, z) for u, z in um][::-1], mat)
    for i in range(len(um)):
        j = (i + 1) % len(um)
        N.flaeche([P(um[j][0], d / 2, um[j][1]), P(um[i][0], d / 2, um[i][1]), P(um[i][0], -d / 2, um[i][1]), P(um[j][0], -d / 2, um[j][1])], mat)
    if zier and N.mal is not None:
        for v, w in ((d / 2 + .006, 1), (-d / 2 - .006, -1)):
            for k in (-1, 1):  # Ranke: geschwungenes Band, das zur Mitte ausläuft
                pts = [(k * (L / 2 - .30 - t * .85), (z0 + z1) / 2 + .02 + .10 * math.sin(t * 5.2) * (1 - t * .6), .045 * (1 - .75 * t)) for t in (0, .2, .4, .6, .8, 1.)]
                for (ua, za, wa), (ub, zb, wb) in zip(pts, pts[1:]):
                    q = [P(ua, v, za - wa), P(ub, v, zb - wb), P(ub, v, zb + wb), P(ua, v, za + wa)]
                    N.flaeche(q if k * w < 0 else q[::-1], zier)


def froschbein(N, F, b, h, z, mat, fuell=None, v=.08):
    """Froschbeinstütze (Kaerumata) zwischen Balken und Traufe, Mitte farbig geschnitzt"""
    x, y, nx, ny = F
    P = lambda u, vv, zz: (x - ny * u + nx * vv, y + nx * u + ny * vv, z + zz)
    li = [(-1., 0), (-.92, .16), (-.62, .30), (-.45, .72), (-.18, 1.), (0, 1.)]
    um = [(u * b / 2, zz * h) for u, zz in li + [(-u, q) for u, q in li[-2::-1]]]
    N.flaeche([P(u, v, zz) for u, zz in um][::-1], mat)
    if fuell:
        N.flaeche([P(u * b / 2, v + .01, zz * h) for u, zz in ((-.62, .06), (.62, .06), (.42, .34), (.26, .72), (-.26, .72), (-.42, .34))], fuell)


def gelaender(N, r, z, h, st, mat='lack', spitze='gold', offen=(), ueber=.35, pf=1.6):
    """Umgang-Geländer (Koran) entlang des Rings r: drei Holme, die an den Ecken überstehen und sich leicht aufbiegen, Pfosten"""
    if st == 2:
        for a, b in kanten(r):
            feld(N, a, b, z, z + h, mat)
        return
    for i, (a, b) in enumerate(kanten(r)):
        if i in offen:
            continue
        F, L = rahmen(a, b)
        for zz, d, hh, ue in ((h - .09, .10, .10, ueber), (h * .55, .07, .07, ueber * .7), (.02, .12, .10, ueber * .5)):
            quaderz(N, F, -L / 2 - ue, L / 2 + ue, -d / 2, d / 2, z + zz, z + zz + hh, mat)
            if spitze and st == 0:
                for k in (-1, 1):
                    quaderz(N, F, k * (L / 2 + ue) - .05, k * (L / 2 + ue) + .05, -d / 2 - .012, d / 2 + .012, z + zz - .012, z + zz + hh + .012, spitze)
        n = max(1, round(L / pf))
        for k in range(n + 1) if st == 0 else ():
            u = -L / 2 + L * k / n
            quaderz(N, F, u - .05, u + .05, -.05, .05, z + .1, z + h * (.92 if k % 2 == 0 else .56), mat, 'ou')


def laterne(N, x, y, z, r, h, st, papier='papier', band='bronze', gold='gold', kappe=True):
    """Große Papierlaterne (Chochin): bauchig, mit Reifen, dunkle Ringe oben und unten, vergoldeter Fuß. z = Unterkante. Ohne Schrift"""
    n, m = ((28, 12), (14, 6), (8, 3))[st]
    b = N.mal.mats[papier]['breite']
    zu, zo = z + h * .09, z + h * .95
    prof = []
    for k in range(m + 1):
        t = k / m
        prof.append((r * (.64 + .36 * math.sin(math.pi * t) ** .62), zu + (zo - zu) * t))
    ringe = [[(x + math.cos(2 * math.pi * i / n) * q, y + math.sin(2 * math.pi * i / n) * q, zz) for i in range(n)] for q, zz in prof]
    um = round(2 * math.pi * r / b)
    for (a, (_, za)), (c, (_, zc)) in zip(zip(ringe, prof), zip(ringe[1:], prof[1:])):
        for i in range(n):
            j = (i + 1) % n
            N.flaeche([a[i], a[j], c[j], c[i]], papier, uv=[(um * i / n, za / b), (um * (i + 1) / n, za / b), (um * (i + 1) / n, zc / b), (um * i / n, zc / b)])
    r0, r1 = prof[0][0], prof[-1][0]
    N.dreh([(r0 * .90, zu - h * .05), (r0 * 1.03, zu - h * .045), (r0 * 1.03, zu + h * .012)], band, n=n, mitte=(x, y))
    N.dreh([(r1 * 1.03, zo - h * .012), (r1 * 1.03, zo + h * .035), (r1 * .85, zo + h * .05)], band, n=n, mitte=(x, y))
    if st < 2:
        N.dreh([(r0 * .50, z), (r0 * .62, z + h * .015), (r0 * .56, z + h * .035), (r0 * .74, z + h * .045)], gold, n=n, mitte=(x, y))
        for k in range(4) if kappe else ():
            w = math.pi / 4 + k * math.pi / 2
            N.quader(x + math.cos(w) * r1 * .5 - .03, y + math.sin(w) * r1 * .5 - .03, zo + h * .04, x + math.cos(w) * r1 * .5 + .03, y + math.sin(w) * r1 * .5 + .03, zo + h * .12, band, ohne='uo')


def bildfeld(N, p, mat, uv, **kw):
    """Viereck p (unten links, unten rechts, oben rechts, oben links, von außen gesehen) mit dem Bildausschnitt uv = (u0, u1, v0, v1)"""
    u0, u1, v0, v1 = uv
    N.flaeche(p, mat, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], **kw)


def namenstafel(N, F, b, z0, h, st, mat, uv, neig=.14, dick=.09, v=0., rand='gold', quer=False):
    """Namenstafel mit eigenem Bild, oben um neig (Tangens) nach vorn geneigt. F: Rahmen (x, y, nx, ny), v: Abstand der Unterkante. quer: das Bild liegt um 90 Grad gedreht (Oberkante links)"""
    x, y, nx, ny = F
    P = lambda u, w, d: (x - ny * u + nx * (v + d + w * neig), y + nx * u + ny * (v + d + w * neig), z0 + w - d * neig)
    p, q = [P(-b / 2, 0, dick), P(b / 2, 0, dick), P(b / 2, h, dick), P(-b / 2, h, dick)], [P(-b / 2, 0, 0), P(b / 2, 0, 0), P(b / 2, h, 0), P(-b / 2, h, 0)]
    u0, u1, v0, v1 = uv
    N.flaeche(p, mat, uv=[(u1, v0), (u1, v1), (u0, v1), (u0, v0)] if quer else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if st < 2:
        for i in range(4):
            j = (i + 1) % 4
            N.flaeche([p[j], p[i], q[i], q[j]], rand)


# Bildausschnitte (u0, u1, v0, v1) der selbst gezeichneten Tafeln, siehe scratchpad mark/asien/schrift.mjs
BILD = {'gitterfenster': (0., .25, 1 - 700 / 2048, 1.), 'tiger': (540 / 2048, 2040 / 2048, 1 - 800 / 2048, 1.), 'beschlag': (0., .5, 1 - 1252 / 2048, 1 - 740 / 2048), 'raimon': ('raimon', 77, (0., 1., 0., 1.)), 'furai': ('tafel', 50, (0., .625, 0., 1474 / 2048)), 'kinryuzan': (0., .625, 1 - 533 / 2048, 1.), 'ranke': (1320 / 2048, 1., 1 - 616 / 2048, 1 - 204 / 2048), 'zierplatte': (1320 / 2048, 1., 0., 728 / 2048),
        'lotos': (1322 / 2048, 2046 / 2048, 1 - 1318 / 2048, 1 - 626 / 2048), 'kobuna': ('kobuna', 75, (0., 1., 1 - 1660 / 2048, 1.)), 'sensoji': (0., 660 / 2048, 0., 376 / 2048), 'uogashi': (676 / 2048, 1496 / 2048, 0., 376 / 2048), 'zeilen': (1512 / 2048, 1., 0., 376 / 2048),
        'daikegon': (0., 1400 / 2048, 1 - 480 / 2048, 1.), 'itsuku': (0., 560 / 2048, 1 - 1290 / 2048, 1 - 500 / 2048), 'itsuki': (580 / 2048, 1140 / 2048, 1 - 1290 / 2048, 1 - 500 / 2048), 'shinbashi': ('shinbashi', 65, (0., 1352 / 2048, 0., 1.)), 'fushimi': (0., 1000 / 2048, 1 - 1460 / 2048, 1.), 'kiyomizu': (1040 / 2048, 2040 / 2048, 1 - 1400 / 2048, 1.), 'vorhang': (1041 / 2048, 2039 / 2048, 9 / 2048, 607 / 2048), 'spruchl': (1380 / 2048, 1692 / 2048, 0., 1.), 'spruchr': (1716 / 2048, 2028 / 2048, 0., 1.)}


def schriftlaterne(N, x, y, z, r, h, st, vorn, hinten, fuss=.135, boden='drache', seile=()):
    """Große Papierlaterne (Chochin) mit Schrift vorn und hinten: vorn/hinten = (Material, halber Winkel, Bildausschnitt). Unten eine vergoldete Trommel mit vier Zierplatten,
    darin von unten sichtbar der geschnitzte Drache. z: Unterkante. seile: Punkte an den Säulen, zu denen weiße Seile laufen"""
    zu, zo, m = z + h * fuss, z + h * .965, (12, 7, 3)[st]
    ts = [.5 - .5 * math.cos(math.pi * k / m) for k in range(m + 1)]
    prof = [(r * (.50 + (.50 * math.sin(math.pi * t) ** .30 if 0 < k < m else -.085 if k == 0 else 0.)), zu + (zo - zu) * t) for k, t in enumerate(ts)]
    (mv, hv, av), (mh, hh, ah) = vorn, hinten
    for w0, w1, mat, u0, u1, (v0, v1), n in ((-90 - hv, -90 + hv, mv, av[0], av[1], av[2:], (14, 6, 4)[st]), (-90 + hv, 90 - hh, mv, av[0] + .001, av[0] + .010, av[2:], (4, 2, 1)[st]),
                                             (90 - hh, 90 + hh, mh, ah[0], ah[1], ah[2:], (9, 4, 2)[st]), (90 + hh, 270 - hv, mv, av[0] + .001, av[0] + .010, av[2:], (4, 2, 1)[st])):
        for i in range(n):
            a, b = math.radians(w0 + (w1 - w0) * i / n), math.radians(w0 + (w1 - w0) * (i + 1) / n)
            ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            for k in range(m):
                (q0, za), (q1, zb) = prof[k], prof[k + 1]
                p = lambda w, q, zz: (x + math.cos(w) * q, y + math.sin(w) * q, zz)
                N.flaeche([p(a, q0, za), p(b, q0, za), p(b, q1, zb), p(a, q1, zb)], mat, uv=[(ua, v0 + (v1 - v0) * ts[k]), (ub, v0 + (v1 - v0) * ts[k]), (ub, v0 + (v1 - v0) * ts[k + 1]), (ua, v0 + (v1 - v0) * ts[k + 1])])
    n, rz = (24, 12, 6)[st], r * .42
    N.dreh([(r * .53, zo - .012 * h), (r * .52, zo + .012 * h), (r * .30, zo + .035 * h)], 'bronze', n=n, mitte=(x, y))
    N.dreh([(rz, z), (rz, zu + .02)] if st else [(rz * .98, z), (rz * 1.05, z + .03), (rz, z + .07), (rz, zu - .08), (rz * 1.06, zu - .03), (rz * 1.02, zu + .03)], 'gold', n=n, mitte=(x, y), zu=False)
    ri, zd = rz * .76, z + .10
    k = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    if st < 2:
        for i in range(n):
            (c, s), (d, e) = k[i], k[(i + 1) % n]
            bildfeld(N, [(x + c * ri, y + s * ri, z), (x + d * ri, y + e * ri, z), (x + d * rz, y + e * rz, z), (x + c * rz, y + s * rz, z)], 'zierde', BILD['ranke'])
            N.flaeche([(x + d * ri, y + e * ri, z), (x + c * ri, y + s * ri, z), (x + c * ri, y + s * ri, zd), (x + d * ri, y + e * ri, zd)], 'gold')
        N.flaeche([(x + c * ri, y - s * ri, zd) for c, s in k], boden, uv=[(.5 + .489 * c, .5 + .489 * s) for c, s in k])
        for i in range(4):  # Zierplatten mit Ringen, an denen die Haltseile hängen
            w = math.radians(45 + 90 * i)
            F, b, ro = (x + math.cos(w) * rz, y + math.sin(w) * rz, math.cos(w), math.sin(w)), rz * .25, rz * .16
            quaderz(N, F, -b, b, -rz * .30, ro, z - .02, zu + .01, 'gold', 'ovu')
            P = lambda u, v, zz: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, zz)
            bildfeld(N, [P(-b, ro, z - .02), P(b, ro, z - .02), P(b, ro, zu + .01), P(-b, ro, zu + .01)], 'zierde', BILD['zierplatte'])
            bildfeld(N, [P(-b, -rz * .30, z - .02), P(b, -rz * .30, z - .02), P(b, ro, z - .02), P(-b, ro, z - .02)], 'zierde', BILD['zierplatte'])
    else:
        N.flaeche([(x + c * rz, y - s * rz, z) for c, s in k], 'gold')
    for q in seile if st == 0 else ():
        w = math.atan2(q[1] - y, q[0] - x)
        a = (x + math.cos(w) * rz * 1.12, y + math.sin(w) * rz * 1.12, z + .18)
        pt = [tuple(a[j] + (q[j] - a[j]) * t - (.55 * t * (1 - t) if j == 2 else 0.) for j in range(3)) for t in (0, .2, .4, .6, .8, 1.)]
        nx, ny = -math.sin(w) * .014, math.cos(w) * .014
        for c, d in zip(pt, pt[1:]):
            for (ux, uy, uz), (vx, vy, vz) in (((nx, ny, -.008), (0, 0, .016)), ((0, 0, .016), (-nx, -ny, -.008)), ((-nx, -ny, -.008), (nx, ny, -.008))):
                N.flaeche([(c[0] + ux, c[1] + uy, c[2] + uz), (c[0] + vx, c[1] + vy, c[2] + vz), (d[0] + vx, d[1] + vy, d[2] + vz), (d[0] + ux, d[1] + uy, d[2] + uz)], 'weiss', plan=False)


def spitze(N, x, y, z, h, st, mat='bronze', b=1.1):
    """Pagodenspitze (Sorin): Kasten, umgekehrte Schale, neun Ringe, Wasserflamme, zwei Kugeln"""
    n = (12, 7, 4)[st]
    N.quader(x - b / 2, y - b / 2, z - .3, x + b / 2, y + b / 2, z + h * .055, mat, ohne='u')
    if st == 2:
        N.dreh([(b * .30, z + h * .055), (b * .42, z + h * .22), (b * .24, z + h * .70), (.03, z + h)], mat, n=n, mitte=(x, y), zu=False)
        return
    N.dreh([(b * .46, z + h * .055), (b * .42, z + h * .10), (b * .24, z + h * .13), (b * .40, z + h * .155), (.09, z + h * .165)], mat, n=n, mitte=(x, y), zu=False)
    N.dreh([(.09, z + h * .16), (.07, z + h * .985)], mat, n=6, mitte=(x, y))
    for k in range(9):
        zr, r, d = z + h * (.205 + .056 * k), b * (.50 - .024 * k), .05 * b
        if st == 0:
            N.dreh([(r * .78, zr - d * .6), (r, zr - d), (r * 1.02, zr + d), (r * .78, zr + d * .6), (r * .78, zr - d * .6)], mat, n=n, mitte=(x, y), zu=False)
            for q in range(4):
                w = math.pi / 4 + q * math.pi / 2
                c, s_ = math.cos(w), math.sin(w)
                N.flaeche([(x + c * .05, y + s_ * .05, zr - .03), (x + c * r * .85, y + s_ * r * .85, zr - .03), (x + c * r * .85, y + s_ * r * .85, zr + .03), (x + c * .05, y + s_ * .05, zr + .03)], mat)
        else:
            N.dreh([(.08, zr - .02), (r, zr - d), (r, zr + d), (.08, zr + .02)], mat, n=n, mitte=(x, y), zu=False)
    for w in range(4 if st == 0 else 2):  # Wasserflamme: vier durchbrochene Blätter
        c, s_ = math.cos(w * math.pi / (2 if st == 0 else 1)), math.sin(w * math.pi / (2 if st == 0 else 1))
        z0, zh = z + h * .72, h * .135
        p = [(.05, 0), (.42 * b * .7, .22), (.52 * b * .7, .5), (.30 * b * .7, .78), (.08, 1.), (.05, 1.)]
        q = [(x + c * u, y + s_ * u, z0 + zh * v) for u, v in p]
        N.flaeche(q, mat)
        N.flaeche(q[::-1], mat)
    for zk, r in ((z + h * .90, .16), (z + h * .955, .20)):
        N.dreh([(.02, zk - r), (r * .8, zk - r * .5), (r, zk), (r * .75, zk + r * .6), (.02, zk + r * 1.3)], mat, n=max(6, n // 2), mitte=(x, y), zu=False)


def steinlaterne(N, x, y, z, h, st, mat='stein', dreh=0.):
    """Steinlaterne (Kasuga-Art): sechseckiger Fuß, Schaft mit Ringen, Lichtkasten, Dach mit aufgebogenen Ecken, Knauf"""
    ab = N.marke()
    n = 6
    N.dreh([(.42 * h / 2.2, z - .2), (.42 * h / 2.2, z + .10 * h), (.24 * h / 2.2, z + .15 * h), (.10 * h / 2.2, z + .152 * h)], mat, n=n, mitte=(x, y), zu=False)
    if st == 0:
        N.dreh([(.14 * h / 2.2, z + .15 * h), (.14 * h / 2.2, z + .30 * h), (.17 * h / 2.2, z + .32 * h), (.17 * h / 2.2, z + .34 * h), (.14 * h / 2.2, z + .36 * h), (.14 * h / 2.2, z + .53 * h)], mat, n=10, mitte=(x, y), zu=False)
    else:
        N.dreh([(.15 * h / 2.2, z + .15 * h), (.15 * h / 2.2, z + .53 * h)], mat, n=6, mitte=(x, y), zu=False)
    N.dreh([(.10 * h / 2.2, z + .528 * h), (.18 * h / 2.2, z + .53 * h), (.36 * h / 2.2, z + .58 * h), (.36 * h / 2.2, z + .62 * h), (.24 * h / 2.2, z + .62 * h), (.24 * h / 2.2, z + .77 * h)], mat, n=n, mitte=(x, y), zu=False)
    if st == 0:
        for k in (0, 1, 3, 4):
            w = math.pi / 6 + k * math.pi / 3
            quaderz(N, (x, y, math.cos(w), math.sin(w)), -.065 * h / 2.2, .065 * h / 2.2, .205 * h / 2.2, .212 * h / 2.2, z + .645 * h, z + .745 * h, 'dunkel', 'hlrou')
    N.dreh([(.22 * h / 2.2, z + .77 * h), (.46 * h / 2.2, z + .80 * h), (.48 * h / 2.2, z + .835 * h), (.24 * h / 2.2, z + .875 * h), (.10 * h / 2.2, z + .90 * h), (.13 * h / 2.2, z + .94 * h), (.10 * h / 2.2, z + .98 * h), (0, z + h)], mat, n=n, mitte=(x, y), zu=False)
    if dreh:
        N.drehe(dreh, um=(x, y), ab=ab)


def vordach(D, W, vor, seite=0, leiste='weiss', holz='rot', sp=.40, dick=.42, brett='lack', first=True, bis=.6):
    """Verlängert das Dach über der Mitte einer Seite nach vorn (Kohai): dieselbe Fläche läuft weiter nach unten aus. W: halbe Breite, vor: Ausladung vor die Traufe, bis: so weit reicht die
    Untersicht unter das Hauptdach. Liefert P(q, d, dz), d negativ vor der Traufe"""
    N, M, st = D.N, D.M, D.st
    nx, ny = SEITEN[seite]
    b, K, t = M.mats[D.mat]['breite'], (4, 2, 1)[st], D.reihe
    tief = D.A if seite % 2 else D.B

    def P(q, d, dz=0., raus=0.):
        v = tief - d + raus
        return (nx * v - ny * q, ny * v + nx * q, D.z0 + D.prof(d) + dz + .025 + .10 * (abs(q) / W) ** 4)
    ds = [-vor * (1 - k / K) for k in range(K + 1)]
    ds[-1] = .45
    m = (6, 2, 1)[st]
    qs, nq = [W * (2 * k / m - 1) for k in range(m + 1)], (-ny, nx)
    v = [math.copysign(D.laenge(abs(d)), d) / b for d in ds]
    pl = M.plan((nx * .3, ny * .3, .9))
    for j in range(K):
        for q0, q1 in zip(qs, qs[1:]):
            N.flaeche([P(q0, ds[j]), P(q1, ds[j]), P(q1, ds[j + 1]), P(q0, ds[j + 1])], D.mat, uv=[(q0 / b, v[j]), (q1 / b, v[j]), (q1 / b, v[j + 1]), (q0 / b, v[j + 1])], plan=pl)
        for k in (-1, 1):  # Seitenkante: Ziegelrand, darunter das Brett
            for z0, z1, mat, w in ((-.14, .0, 'rand' if not D.rinde else D.mat, W), (-dick - .12, -.13, brett, W - .05)):
                p = [P(k * w, ds[j], z0), P(k * w, ds[j + 1], z0), P(k * w, ds[j + 1], z1), P(k * w, ds[j], z1)]
                N.flaeche(p if k > 0 else p[::-1], mat)
                if mat == brett:  # Rückseite des Bretts, von schräg unten zu sehen
                    q = [(a - k * nq[0] * .06, b - k * nq[1] * .06, c) for a, b, c in p]
                    N.flaeche(q[::-1] if k > 0 else q, mat)
            p = [P(k * (W - .05), ds[j], -.139), P(k * (W - .05), ds[j + 1], -.139), P(k * W, ds[j + 1], -.139), P(k * W, ds[j], -.139)]
            N.flaeche(p if k > 0 else p[::-1], brett)
    for q0, q1 in zip(qs, qs[1:]):
        N.flaeche([P(q0, -vor, -.10), P(q1, -vor, -.10), P(q1, -vor), P(q0, -vor)], 'rand' if not D.rinde else D.mat)
        if leiste:
            N.flaeche([P(q0, -vor + .05, -.20), P(q1, -vor + .05, -.20), P(q1, -vor + .05, -.09), P(q0, -vor + .05, -.09)], leiste)
        N.flaeche([P(q0, -vor + .06, -.30), P(q1, -vor + .06, -.30), P(q1, -vor + .06, -.19), P(q0, -vor + .06, -.19)], holz)
        N.flaeche([P(q0, bis, -dick - .1), P(q1, bis, -dick - .1), P(q1, -vor + .06, -.28), P(q0, -vor + .06, -.28)], holz)
        if st < 2:
            c = 1.28 * sp / .32
            ka, ke = -vor + .16, bis
            N.flaeche([P(q0, ke, -dick - .22), P(q1, ke, -dick - .22), P(q1, ka, -.44), P(q0, ka, -.44)], 'sparren', uv=[(q0 / c, ke / c), (q1 / c, ke / c), (q1 / c, ka / c), (q0 / c, ka / c)])
            N.flaeche([P(q0, ka, -.445), P(q1, ka, -.445), P(q1, ka, -.28), P(q0, ka, -.28)], 'koepfe', uv=[(q0 / c, 0), (q1 / c, 0), (q1 / c, .125), (q0 / c, .125)]) if leiste else None
    if st == 0 and not D.rinde:
        n = int((W - .06) / t)
        for i in range(-n, n):
            q = (i + .5) * t
            N.flaeche([P(q + math.cos(R(a)) * t * .27, -vor, math.sin(R(a)) * t * .27 + .012, .05) for a in (0, 60, 120, 180, 240, 300)], 'rand', plan=M.pl((nx, ny, 0), 'maru%d' % seite))
    if first and st < 2:
        for k in (-1, 1):
            pf = [P(k * (W - .22), d, 0) for d in ds[::-1]]
            D.oni(D.grat(pf, .26, .16, .06)[-1], nx, ny, .36, .42, horn=st == 0)
    return P


def treppe(N, F, w, tief, z0, z1, st, mat='stein', wange=.35, steig=.17):
    """Freitreppe im Rahmen F (oberste Kante bei v = 0, Stufen laufen nach außen), w: halbe Breite; ganz nah echte Stufen, sonst eine Schräge; seitlich Wangen"""
    x, y, nx, ny = F
    P = lambda u, v, z: (x - ny * u + nx * v, y + nx * u + ny * v, z)
    n = max(2, round((z1 - z0) / steig)) if st == 0 else 1
    if st == 0:
        a, h = tief / n, (z1 - z0) / n
        pl = [N.mal.plan((nx, ny, 0)), N.mal.plan((0, 0, 1))]
        for k in range(n):
            zo, v = z1 - k * h, k * a
            N.flaeche([P(-w, v, zo - h), P(w, v, zo - h), P(w, v, zo), P(-w, v, zo)], mat, plan=pl[0])
            N.flaeche([P(-w, v + a, zo - h), P(w, v + a, zo - h), P(w, v, zo - h), P(-w, v, zo - h)], mat, plan=pl[1])
    else:
        N.flaeche([P(-w, tief, z0), P(w, tief, z0), P(w, 0, z1), P(-w, 0, z1)], mat)
    if wange:
        for k in (-1, 1):
            u0, u1 = sorted((k * w, k * (w + wange)))
            um = [(0, z1 + .18), (tief + .15, z0 + .22), (tief + .15, UNTEN), (0, UNTEN)]
            for u, dreh in ((u0, 0), (u1, 1)):
                p = [P(u, v, z) for v, z in um]
                N.flaeche(p if dreh else p[::-1], mat)
            for (v0, a0), (v1, a1) in zip(um[:2], um[1:3]):
                N.flaeche([P(u0, v1, a1), P(u1, v1, a1), P(u1, v0, a0), P(u0, v0, a0)], mat)


def pagode(N, st, stock, spitzh, konsolen=3, sp=.36, hs=.26, balkon=.62, auf=.55, fenster='gruen', oben_feld=None, tuer='dunkel', kante=None, whoch=.30, hell=None, gold=None, gel='lack', wand='weiss', spb=1.5, spmat='bronze', leiste='weiss', koepfe='weiss', block=.24, hohl=.16, kon='rot', **traufe):
    """Pagode mit quadratischem Grundriss, drei Felder je Seite. stock: je Geschoss (Fußboden z, halbe Wandbreite, Säulenhöhe, halbe Traufbreite, Traufhöhe z0, Dachanstieg);
    ganz oben ein Zeltdach mit der Spitze (Höhe spitzh)"""
    riegel_ = riegel if st < 2 else (lambda *a, **k: None)
    for i, (z, w, h, A, z0, hoch) in enumerate(stock):
        oben, X = i == len(stock) - 1, (-w, -w * .36, w * .36, w)
        for x in X:
            for y in X:
                if max(abs(x), abs(y)) > w - .01 and (st < 1 or min(abs(x), abs(y)) > w - .01):
                    saeule(N, x, y, z, z + h, .27 if i == 0 else .21, st, fuss=None, kissen=i == 0, n=(8, 4, 4)[st])
        for a, b in kanten(ring(w, w)):
            feld(N, a, b, z, z + h, 'lack')
            riegel_(N, a, b, z + h - .26, z + h, .22, 'lack')
            riegel_(N, a, b, z + h * .30, z + h * .30 + .14, .24, 'lack') if i == 0 else None
            riegel_(N, a, b, z, z + .2, .22, 'lack')
            F, L = rahmen(a, b)
            if st < 2:
                quaderz(N, F, -w * .30, w * .30, 0, .05, z + .2, z + h - .3, tuer, 'h')
                for k in (-1, 1):
                    m = k * w * .68
                    zu, zo = z + h * (.38 if i == 0 else .22), z + h - .36
                    quaderz(N, F, m - w * .20, m + w * .20, 0, .05, zu, zo, fenster if i == 0 or not oben_feld else oben_feld, 'h')
                    if hell and i == 0:  # weiße Streifen beiderseits des Fensters, weißes Feld darunter
                        for q in (-1, 1):
                            quaderz(N, F, m + q * w * .235 - .06, m + q * w * .235 + .06, 0, .045, zu - .05, zo + .05, hell, 'h')
                        quaderz(N, F, m - w * .235, m + w * .235, 0, .045, z + .30, zu - .35, hell, 'h')
                if st == 0:
                    quaderz(N, F, -.04, .04, .05, .08, z + .2, z + h - .3, 'lack', 'hou')
        v, zp = konsolkranz(N, X, X, z + h, konsolen, st, sp=sp, m=block, hs=hs, weiss=wand, gold=gold, quer=min(block * 2.1, w * .30), whoch=whoch, leicht=True, rippen=False, mat=kon)
        ue = A - w
        if oben:
            D = Dach(N, st, A, A, z0, hoch, 'zelt', hohl=.22, auf=auf, lauf=A * .85, weit=.14, ue=ue)
        else:
            z2, w2 = stock[i + 1][:2]
            D = Dach(N, st, A, A, z0, hoch, 'rock', tief=A - w2 - balkon * .5, hohl=hohl, auf=auf, lauf=A * .85, weit=.14, ue=ue)
        D.decke().traufe(echt=False, fl=.38, leiste=leiste, koepfe=koepfe, **traufe)
        D.firste(gb=.26, gh=.20)
        if not oben:
            bw = w2 + balkon
            N.quader(-bw, -bw, z2 - .32, bw, bw, z2, 'lack', ohne='')
            N.quader(-bw + .25, -bw + .25, z2 - .75, bw - .25, bw - .25, z2 - .3, wand, ohne='uo')
            for a, b in kanten(ring(bw, bw)) if kante and st < 2 else ():
                feld(N, a, b, z2 - .28, z2 - .10, kante, vor=.012, plan=False)
            gelaender(N, ring(bw - .08, bw - .08), z2, .72, st, mat=gel, spitze=None if st else gold, ueber=.22, pf=1.5)
        else:
            spitze(N, 0., 0., z0 + hoch - .1, spitzh + .1, st, mat=spmat, b=spb)
    return D


def karahafu(N, F, w, tief, z, h, st, haut='kupfer', holz='rot', dick=.36, gold='gold', feldmat='weiss', brett=.45, ein=.9, frosch='gruen', stirn='schwarz', leiste='weiss', aufsatz=True):
    """Geschwungener Giebelvorbau (Karahafu) im Rahmen F: Dachfläche in Wellenform (Mitte gewölbt, Enden auslaufend), w: halbe Breite, z: Höhe der Enden, h: Anstieg zur Mitte;
    läuft von v = 0 (vorn) um tief nach hinten. Weiße Leiste, rotes Giebelbrett, Goldbeschlag, dahinter das helle Feld mit Balken"""
    x, y, nx, ny = F
    P = lambda u, v, zz: (x - ny * u - nx * v, y + nx * u - ny * v, zz)
    m = (20, 10, 4)[st]
    b = N.mal.mats[haut]['breite']
    k = lambda t: z + h * (.5 + .5 * math.cos(math.pi * min(1., abs(t) * 1.06))) ** .85 + .12 * h * max(0., abs(t) - .86) / .14
    ts = [2 * i / m - 1 for i in range(m + 1)]
    la = [0.]
    for a, c in zip(ts, ts[1:]):
        la.append(la[-1] + math.hypot((c - a) * w, k(c) - k(a)))
    M = N.mal
    po, pv, pu, ph = M.plan((0, 0, 1)), M.plan((nx, ny, 0)), M.plan((0, 0, -1)), M.plan((nx, ny, 0))
    for i, (a, c) in enumerate(zip(ts, ts[1:])):
        ua, uc, za, zc = a * w, c * w, k(a), k(c)
        N.flaeche([P(ua, 0, za), P(uc, 0, zc), P(uc, tief, zc), P(ua, tief, za)], haut, plan=po, uv=[(la[i] / b, 0), (la[i + 1] / b, 0), (la[i + 1] / b, tief / b), (la[i] / b, tief / b)])
        N.flaeche([P(ua, 0, za - dick), P(uc, 0, zc - dick), P(uc, 0, zc), P(ua, 0, za)], stirn, plan=pv)
        N.flaeche([P(ua, .1, za - dick), P(uc, .1, zc - dick), P(uc, 0, zc - dick), P(ua, 0, za - dick)], stirn, plan=pu)
        if st == 2:
            N.flaeche([P(ua, tief, za - dick - .1), P(uc, tief, zc - dick - .1), P(uc, .1, zc - dick), P(ua, .1, za - dick)], holz, plan=pu)
            continue
        N.flaeche([P(ua, .08, za - dick - .14), P(uc, .08, zc - dick - .14), P(uc, .08, zc - dick), P(ua, .08, za - dick)], leiste, plan=pv)
        br = lambda t: brett * (1 - .35 * abs(t))
        N.flaeche([P(ua, .16, za - dick - .12 - br(a)), P(uc, .16, zc - dick - .12 - br(c)), P(uc, .16, zc - dick - .12), P(ua, .16, za - dick - .12)], holz, plan=ph)
        N.flaeche([P(ua, .32, za - dick - .12 - br(a)), P(uc, .32, zc - dick - .12 - br(c)), P(uc, .16, zc - dick - .12 - br(c)), P(ua, .16, za - dick - .12 - br(a))], holz)
        N.flaeche([P(uc, .32, zc - dick - .12 - br(c)), P(ua, .32, za - dick - .12 - br(a)), P(ua, .32, za - dick - .1), P(uc, .32, zc - dick - .1)], holz)
        N.flaeche([P(ua, tief, za - dick - .2), P(uc, tief, zc - dick - .2), P(uc, .1, zc - dick - .12), P(ua, .1, za - dick - .12)], holz, plan=pu)
    for t in (-1, 1):
        q = [P(t * w, 0, k(t) - dick), P(t * w, 0, k(t)), P(t * w, tief, k(t)), P(t * w, tief, k(t) - dick - .2)]
        N.flaeche(q if t < 0 else q[::-1], stirn)
        if st < 2:  # Seite der Bretter und der Untersicht
            for v0, v1, u0, u1 in ((.08, tief, .14, .22), (.16, .32, .12 + brett * .65, .12 + brett * .65)):
                q = [P(t * w, v0, k(t) - dick - u0), P(t * w, v0, k(t) - dick + .01), P(t * w, v1, k(t) - dick + .01), P(t * w, v1, k(t) - dick - u1)]
                N.flaeche(q if t < 0 else q[::-1], holz)
    if st < 2:
        # helles Feld im Bogen, mit waagrechtem Balken und Mittelstütze
        in_ = [t for t in ts if abs(t) <= .72]
        zu = k(.72) - dick - .2
        N.flaeche([P(in_[0] * w, ein, zu - .2), P(in_[-1] * w, ein, zu - .2)] + [P(t * w, ein, k(t) - dick - .18) for t in in_[::-1]], feldmat)
        Fi = (x - nx * ein, y - ny * ein, nx, ny)
        quaderz(N, Fi, in_[0] * w - .5, in_[-1] * w + .5, 0, .22, zu - .45, zu, holz, 'h')
        if st == 0:
            quaderz(N, Fi, -.14, .14, 0, .18, zu, k(0) - dick - .2, holz, 'hou')
            froschbein(N, Fi, w * .75, h * .42, zu, frosch, 'zier', v=.12)
            for t, bw in ((0, .62), (-.56, .4), (.56, .4), (-.97, .34), (.97, .34)):  # Goldbeschläge auf dem Giebelbrett
                u, zz = t * w, k(t) - dick - .12
                s = (k(t + .02) - k(t - .02)) / (.04 * w)
                pu_ = lambda du, dz: P(u + du, .15, zz + s * du + dz)
                lo = brett * (1.0 if t == 0 else .8)
                N.flaeche([pu_(-bw, -.05), pu_(-bw * .78, -lo * .42), pu_(-bw * .52, -lo * .38), pu_(-bw * .34, -lo * .85), pu_(0, -lo * 1.1), pu_(bw * .34, -lo * .85), pu_(bw * .52, -lo * .38), pu_(bw * .78, -lo * .42), pu_(bw, -.05)], gold)
    if st < 2 and aufsatz:  # Firstaufsatz
        Fv = (x, y, nx, ny)
        quaderz(N, Fv, -.75, .75, -tief, -.05, k(0) - .1, k(0) + .30, 'kupfer', 'uh')
        quaderz(N, Fv, -.45, .45, -tief, .02, k(0) + .30, k(0) + .62, 'kupfer', 'uh')
        if st == 0:
            N.flaeche([(P(math.cos(R(a)) * .2, -.04, k(0) + .40 + math.sin(R(a)) * .2)) for a in range(0, 360, 45)], gold)
    return k


def zaun(N, a, b, z, h, st, mat='rot', t=.20, br=.10):
    """Lattenzaun der Schreine (Tamagaki): dicht stehende flache Latten, zwei Riegel, Pfosten"""
    F, L = rahmen(a, b)
    if st:
        for p in ((a, b), (b, a)):
            feld(N, *p, z, z + h * .95, mat, plan=False)
        return
    n = max(1, round(L / t))
    for zz in (h * .22, h * .74):
        quaderz(N, F, -L / 2, L / 2, -.04, .04, z + zz, z + zz + .09, mat, 'lr')
    pl = [N.mal.pl((F[2] * k, F[3] * k, 0), 'latte') for k in (1, -1)]
    P = lambda u, v, zz: (F[0] - F[3] * u + F[2] * v, F[1] + F[2] * u + F[3] * v, zz)
    for i in range(n):
        u = -L / 2 + L * (i + .5) / n
        w = br if i % 8 else br * 1.5
        for v, k in ((.06, 0), (-.06, 1)):
            q = [P(u - w / 2, v, z), P(u + w / 2, v, z), P(u + w / 2, v, z + h), P(u - w / 2, v, z + h)]
            N.flaeche(q if k == 0 else q[::-1], mat, plan=pl[k])
        N.flaeche([P(u - w / 2, .06, z + h), P(u + w / 2, .06, z + h), P(u + w / 2, -.06, z + h), P(u - w / 2, -.06, z + h)], mat)
        for q in ((-w / 2, 1), (w / 2, -1)):
            p = [P(u + q[0], -.06, z), P(u + q[0], .06, z), P(u + q[0], .06, z + h), P(u + q[0], -.06, z + h)]
            N.flaeche(p if q[1] > 0 else p[::-1], mat, plan=N.mal.pl((-F[3] * -q[1], F[2] * -q[1], 0), 'lattes'))


def rindendach(D, holz='rot', koepfe='gold', sp=.36, echt=(0, 2), first=(.5, .62), ende=.18, giebel=True, firstmat='kasten', **kw):
    """Alles an einem Rindendach in einem Zug: Haut, dicke Traufe, Sparren mit Goldköpfen, Firstkasten, Giebel"""
    D.decke().traufe(leiste=holz, koepfe=koepfe, holz=holz, sp=sp, echt=echt, unter=holz, **kw)
    if first:
        D.firste(hb=first[0], hh=first[1], ende=ende, mat=firstmat, kappe='kasten' if firstmat == 'kasten' else 'rand', nur=True)
    elif D.art != 'zelt' and D.st < 2:  # Blechdach: nur ein flacher Kasten aus demselben Blech
        W, xs = D.breit(0, D.D), [k / 4 for k in range(-4, 5)] if D.st == 0 else (-1, 0, 1)
        if W > 1:
            D.grat([(x, 0., z) for x, _, z in (D.P(0, q * W, D.D, .02) for q in xs)], .34, .26, tief=.10, mat=D.mat, kappe=D.mat)
    if giebel and D.art in ('irimoya', 'kirizuma'):
        D.giebel(feld='weiss' if holz == 'rot' else holz, holz=holz if holz != 'rot' else 'lack', brett=.5, unter=holz)
    return D


def _weiter(ecken, d):
    """Umriss (gegen den Uhrzeigersinn) um d nach außen versetzt, Ecken auf Gehrung"""
    r, n = [], len(ecken)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = ecken[i - 1], ecken[i], ecken[(i + 1) % n]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        n1, n2 = ((by - ay) / l1, -(bx - ax) / l1), ((cy - by) / l2, -(cx - bx) / l2)
        q = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        r.append((bx + d * (n1[0] + n2[0]) / q, by + d * (n1[1] + n2[1]) / q))
    return r


def burgsockel(N, ecken, z0, z1, aus, st, mat='burgstein', eck='eckstein', krumm=2.1, deckel='stein', unten=1.6, block=.75):
    """Steinsockel japanischer Burgen (Ishigaki): unten flach geböscht, nach oben immer steiler, zuletzt senkrecht (Fächerlinie). ecken: Umriss oben, gegen den Uhrzeigersinn;
    aus: Ausladung am Fuß; an den Ecken wechselnd lang und kurz liegende behauene Quader (Sangi-zumi)"""
    n, b = (9, 4, 2)[st], N.mal.mats[mat]['breite']
    zs = [z0 - unten] + [z0 + (z1 - z0) * k / n for k in range(n + 1)]
    weit = lambda z: aus * max(0., (z1 - z) / (z1 - z0)) ** krumm if z >= z0 else aus * (1 + krumm * (z0 - z) / (z1 - z0))
    R_ = [_weiter(ecken, weit(z)) for z in zs]
    v = [0.]
    for i in range(1, len(zs)):
        v.append(v[-1] + math.hypot(zs[i] - zs[i - 1], weit(zs[i]) - weit(zs[i - 1])) / b)
    m = len(ecken)
    for i in range(m):
        j = (i + 1) % m
        (ax, ay), (bx, by) = ecken[i], ecken[j]
        l = math.hypot(bx - ax, by - ay)
        t = ((bx - ax) / l, (by - ay) / l)
        pl = N.mal.plan((t[1] * .97, -t[0] * .97, .25))
        for k in range(len(zs) - 1):
            p = [(R_[k][i], k), (R_[k][j], k), (R_[k + 1][j], k + 1), (R_[k + 1][i], k + 1)]
            N.flaeche([(x, y, zs[q]) for (x, y), q in p], mat, uv=[((x * t[0] + y * t[1]) / b, v[q]) for (x, y), q in p], plan=pl)
        if st < 2 and eck:  # Ecke j: Quader abwechselnd mit der langen Seite auf dieser und auf der nächsten Wand
            (cx, cy) = ecken[(j + 1) % m]
            l2 = math.hypot(cx - bx, cy - by)
            t2 = ((cx - bx) / l2, (cy - by) / l2)
            if t[0] * t2[1] - t[1] * t2[0] < .3:
                continue
            h = block if st == 0 else block * 3
            lagen = max(2, round((z1 - z0) / h))
            for q in range(lagen):
                za, zb = z0 + (z1 - z0) * q / lagen, z0 + (z1 - z0) * (q + 1) / lagen
                la, lb = (2.3, 1.15) if q % 2 else (1.15, 2.3)
                if st:
                    la = lb = 1.7
                e = .05
                Pa, Pb = _weiter(ecken, weit(za) + e)[j], _weiter(ecken, weit(zb) + e)[j]
                f = .015 if st == 0 else 0
                for tt, lang, s_ in ((t, la * block / .75, -1), (t2, lb * block / .75, 1)):
                    A_, B_ = (Pa[0] + s_ * tt[0] * lang, Pa[1] + s_ * tt[1] * lang), (Pb[0] + s_ * tt[0] * lang, Pb[1] + s_ * tt[1] * lang)
                    g = [(Pa[0], Pa[1], za + f), (A_[0], A_[1], za + f), (B_[0], B_[1], zb - f), (Pb[0], Pb[1], zb - f)]
                    N.flaeche(g if s_ > 0 else g[::-1], eck)
                    if st == 0:  # Stirn am langen Ende
                        nx, ny = tt[1] * e * 1.4, -tt[0] * e * 1.4
                        h_ = [(A_[0], A_[1], za + f), (A_[0] - nx, A_[1] - ny, za + f), (B_[0] - nx, B_[1] - ny, zb - f), (B_[0], B_[1], zb - f)]
                        N.flaeche(h_ if s_ > 0 else h_[::-1], eck)
    if deckel:
        N.flaeche([(x, y, z1) for x, y in ecken], deckel)


def burgfarben(M, stein=(1.04, 1., .92), hell=.26):
    """Bruchsteine und Ecksteine für burgsockel"""
    M.foto('burgstein', 'japanese_stone_wall', 3.4, einfarbig=True, hell=hell, farbe=stein, schmutz=.35, var=.16, streifen=.2, moos=.12, kante=0, nk=1.1, dichte=.7)
    M.foto('eckstein', 'Granite002B', 1.6, einfarbig=True, hell=hell * 1.12, farbe=stein, schmutz=.45, var=.22, streifen=.2, moos=.1, kante=.02, nk=.8, dichte=.8)


def reine_haut(D, ursprung, h):
    """Oberfläche eines Dichtefelds ohne Kanten, an denen vier Flächen hängen, und ohne Splitter und Hohlräume im Inneren: nur so lässt sie sich in Blender sauber vereinfachen"""
    import numpy as np
    from mark_ruine import haut
    D = np.array(D, np.float32)
    for _ in range(30):  # Schachbrettmuster aus vier Nachbarn zufüllen
        n = 0
        for p, q in ((0, 1), (0, 2), (1, 2)):
            def teil(a, b, F=D):
                i = [slice(None)] * 3
                i[p], i[q] = slice(a, F.shape[p] - 1 + a), slice(b, F.shape[q] - 1 + b)
                return F[tuple(i)]
            s = D > 0
            a, b, c, d = teil(0, 0, s), teil(1, 1, s), teil(0, 1, s), teil(1, 0, s)
            for m, x, y in ((a & b & ~c & ~d, (0, 1), (1, 0)), (c & d & ~a & ~b, (0, 0), (1, 1))):
                n += int(m.sum())
                for ab in (x, y):
                    f = teil(*ab)
                    f[m] = np.maximum(f[m], .15 * h)
        if not n:
            break
    P, Q = haut(D, ursprung, h)
    P, Q = np.asarray(P, float), np.asarray(Q)
    r = np.arange(len(P))
    while True:  # zusammenhängende Teile
        m = r[Q].min(1)
        a = r.copy()
        for i in range(4):
            np.minimum.at(a, Q[:, i], m)
        a = a[a]
        if (a == r).all():
            break
        r = a
    t, k, c = np.unique(r[Q[:, 0]], return_inverse=True, return_counts=True)
    V = P[Q]
    vol = np.bincount(k, np.einsum('ij,ij->i', V[:, 0], np.cross(V[:, 1], V[:, 2]) + np.cross(V[:, 2], V[:, 3])))
    Q = Q[(c[k] > 400) & (vol[k] > 0)]
    w = np.unique(Q)
    neu = np.zeros(len(P), np.int64)
    neu[w] = np.arange(len(w))
    return P[w], neu[Q]


def welt(lat, lon, nord):
    """Funktion (x, y) in Modellachsen -> [lon, lat]"""
    c, s, mx = math.cos(R(nord)), math.sin(R(nord)), 111320 * math.cos(R(lat))
    return lambda x, y: [round(lon + (x * c + y * s) / mx, 7), round(lat + (y * c - x * s) / 110950, 7)]


def boden(w, punkte, hoehe, rand=2., saum=15.):
    """Angaben fürs Gelände: Modellboden auf hoehe Metern über dem Meer, das Gelände unter den Punkten (Modellachsen) wird auf dieselbe Höhe gezogen. Mit ** an M.fertig geben"""
    return dict(hoehe=hoehe, eben=dict(ring=[w(x, y) for x, y in punkte], hoehe=hoehe, rand=rand, saum=saum))


def nach_modell(lat, lon, nord):
    """Funktion (lat, lon) -> (x, y) in Modellachsen"""
    c, s, mx = math.cos(R(nord)), math.sin(R(nord)), 111320 * math.cos(R(lat))
    return lambda la, lo: ((lo - lon) * mx * c - (la - lat) * 110950 * s, (lo - lon) * mx * s + (la - lat) * 110950 * c)


def zaehle(N, name, fn, *a, **k):
    """Hilfe beim Sparen: druckt, wie viele Dreiecke ein Aufruf kostet"""
    ab = len(N.f)
    r = fn(*a, **k)
    print('  %-14s %6d Dreiecke' % (name, sum(len(f[0]) - 2 for f in N.f[ab:])))
    return r


def arbeite(funktionen, a, grenze=12.):
    """Baut der Reihe nach, was im Aufruf steht (Kommaliste). Liegt neben dem Ausgabeordner eine auftrag.txt (je Zeile: Skript Funktion), gilt sie stattdessen; Fertiges wird dort gestrichen.
    Nach grenze Minuten beginnt kein weiteres Stück, damit ein Blender-Platz nicht zu lange belegt ist"""
    import importlib, time, traceback
    t0, auf = time.time(), os.path.join(os.path.dirname(os.path.abspath(a[1])), 'auftrag.txt')
    if not os.path.exists(auf):
        for f in a[2].split(','):
            funktionen[f](a[0], a[1])
        return
    an = os.path.join(os.path.dirname(auf), 'bild.an')
    while os.path.exists(an) and time.time() - max(t0, 0) < 360 and time.time() - os.path.getmtime(an) < 1200:  # eigener Prüf-Browser läuft noch: nie beides zugleich
        time.sleep(5)
    while (time.time() - t0) / 60 < grenze:
        zeilen = [z.split() for z in open(auf, encoding='utf-8').read().splitlines() if z.strip()]
        if not zeilen:
            break
        m, f = zeilen[0][:2]
        print('ASIEN beginnt', m, f, flush=True)
        t1 = time.time()
        try:
            getattr(importlib.import_module(m), f)(a[0], a[1] + ('_typ' if m.startswith('typ_') else ''))  # Bautypen in einen eigenen Ordner, sie haben ein eigenes Register
            print('ASIEN fertig', f, '%.1f min' % ((time.time() - t1) / 60), flush=True)
        except Exception:  # ein kaputtes Stück hält die anderen nicht auf
            traceback.print_exc()
            print('ASIEN FEHLER', f, flush=True)
        rest = [z for z in open(auf, encoding='utf-8').read().splitlines() if z.strip()]
        open(auf, 'w', encoding='utf-8').write('\n'.join(rest[1:]) + '\n')
