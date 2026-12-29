# Gemeinsames der sieben ostasiatischen Bausätze (ostasien.py: Festland, Taiwan, Korea; ostasien_alt.py: Hutong, Jiangnan, Jiufen, Hanok):
# Schilderbogen mit echten Schriften und Blicken in die Läden, Ziegeldächer aus gebauter Form, Gitterwerk, Türen, Laternen, Vorschau ohne Backen.
# Packen, Backen und Aufdruck kommen aus japan_hilfen.py (nur eingebunden, nicht verändert). Einige Handgriffe (Q, leiste, dreh, holz, ziegelbahn) folgen machiya.py.
import bpy, bmesh, math, os, sys, json, random, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import japan_hilfen as jh   # vor dem ersten Bausatz: Packen und Backen laufen über die Hülle
import rampe
import ostasien_auslagen as stuben
from rampe import Bausatz, bogen, lade, schreibe, pixel, nach_srgb, von_srgb, halb, maske_halb

R = math.radians
K = druck = LAGER = None
SCHNELL = bool(os.environ.get('RAMPE_SCHNELL'))
SW, SH = stuben.W, stuben.H

SCHRIFT = {   # Kürzel: Datei in <Sammlung>/schrift/ostasien, alle SIL OFL 1.1
    'sc': 'NotoSansSC-Black.otf', 'sc_m': 'NotoSansSC-Bold.otf', 'sc_s': 'NotoSerifSC-Black.otf', 'kai': 'MaShanZheng.ttf',
    'tc': 'NotoSansTC-Black.otf', 'tc_m': 'NotoSansTC-Bold.otf', 'tc_s': 'NotoSerifTC-Black.otf', 'kai_t': 'LXGWWenKaiTC-Bold.ttf',
    'kr': 'NotoSansKR-Black.otf', 'kr_m': 'NotoSansKR-Bold.otf', 'kr_s': 'NotoSerifKR-Black.otf', 'kr_d': 'DoHyeon.ttf', 'kr_b': 'BlackHanSans.ttf', 'kr_p': 'NanumBrush.ttf'}
QUELLE = {'Noto': 'https://github.com/notofonts/noto-cjk', 'MaShan': 'https://github.com/google/fonts/tree/main/ofl/mashanzheng', 'LXGW': 'https://github.com/google/fonts/tree/main/ofl/lxgwwenkaitc',
          'DoHyeon': 'https://github.com/google/fonts/tree/main/ofl/dohyeon', 'BlackHan': 'https://github.com/google/fonts/tree/main/ofl/blackhansans', 'NanumBrush': 'https://github.com/google/fonts/tree/main/ofl/nanumbrushscript'}


class Bogen(jh.Bogen):
    """Schilderbogen, der auch fertige Bilder aufnimmt. Schriftgröße h heißt hier: ein Zeichen ist h breit (Blender misst nach dem Kasten der Schrift, und der ist bei jeder Datei anders)"""

    def _geviert(self, schrift):
        self.g, self.mitte = getattr(self, 'g', {}), getattr(self, 'mitte', {})
        if schrift not in self.g:
            z, b = '가' if schrift.startswith('kr') else '田', []
            for s in (z, z * 2):
                c = bpy.data.curves.new('t', 'FONT')
                c.body, c.font, c.size, c.align_x, c.align_y = s, self.schrift[schrift], 1., 'CENTER', 'CENTER'
                o = bpy.data.objects.new('t', c)
                self.sc.collection.objects.link(o)
                bpy.context.view_layer.update()
                b.append(o.dimensions.x)
                y = [q[1] for q in o.bound_box]
                self.mitte[schrift] = (min(y) + max(y)) / 2          # so weit sitzt das Zeichen neben der Mitte
                bpy.data.objects.remove(o)
            self.g[schrift] = b[1] - b[0]
            print('Geviert %s %.3f' % (schrift, self.g[schrift]))
        return self.g[schrift]

    def text(self, s, cx, cy, h, farbe, schrift='sc', fett=0., breite=None, senkrecht=False, zeile=1.):
        e = self._geviert(schrift)
        cy -= self.mitte[schrift] * h / e
        return super().text(s, cx, cy, h / e, farbe, schrift, fett * e, breite, senkrecht, zeile * e)

    def bild(self, name, w, h, pfad):
        self.feld(name, w, h)
        self.z += .0005
        me = bpy.data.meshes.new('b')
        r = .028
        me.from_pydata([(self.o[0] + x, self.o[1] + y, self.z) for x, y in ((-r, -r), (w + r, -r), (w + r, h + r), (-r, h + r))], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='UVMap')
        for i, q in enumerate(((-r / w, -r / h), (1 + r / w, -r / h), (1 + r / w, 1 + r / h), (-r / w, 1 + r / h))):
            uv.data[i].uv = q
        m = bpy.data.materials.new('bild')
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        e, o, t = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeTexImage')
        t.image, t.extension = bpy.data.images.load(pfad), 'EXTEND'
        nt.links.new(t.outputs[0], e.inputs[0])
        nt.links.new(e.outputs[0], o.inputs[0])
        me.materials.append(m)
        self.sc.collection.objects.link(bpy.data.objects.new('b', me))

    def schild(self, name, w, h, wort, grund, farbe, schrift, gross=.62, neben=None, nfarbe=None, nschrift=None, rand=None, lage='mitte', fett=0., vorn=None, vfarbe=None):
        """Ladenschild: großes Wort, darunter oder daneben eine ehrliche zweite Zeile, auf Wunsch Rand und farbiges Vorderfeld mit Zeichen"""
        self.feld(name, w, h, grund)
        if rand:
            d = min(w, h) * .055
            for q in ((d * .6, d * .6, w - d * 1.2, d), (d * .6, h - d * 1.6, w - d * 1.2, d), (d * .6, d * .6, d, h - d * 1.2), (w - d * 1.6, d * .6, d, h - d * 1.2)):
                self.recht(*q, rand)
        if h > w * 1.2:       # senkrecht: Zeichen untereinander
            n = len(wort)
            g = min(w * .74, (h * (.94 if not neben else .80)) / n)
            y0 = h / 2 + (h * .08 if neben else 0)
            for i, z in enumerate(wort):
                self.text(z, w / 2, y0 + ((n - 1) / 2 - i) * g * 1.04, g * .96, farbe, schrift, fett)
            if neben:
                self.text(neben, w / 2, h * .075, w * .24, nfarbe or farbe, nschrift or schrift, breite=w * .84)
            return
        xa = 0.
        if vorn:              # Farbfeld links mit einem Zeichen
            self.recht(-.03, -.03, h + .03, h + .06, vfarbe or farbe)
            self.text(vorn, h / 2, h / 2, h * .62, grund, schrift, fett)
            xa = h
        b = w - xa
        if neben and lage == 'unten':
            self.text(wort, xa + b / 2, h * .60, h * gross, farbe, schrift, fett, breite=b * .90)
            self.text(neben, xa + b / 2, h * .175, h * .165, nfarbe or farbe, nschrift or schrift, breite=b * .86)
        elif neben:
            self.text(wort, xa + b * .37, h / 2, h * gross, farbe, schrift, fett, breite=b * .60)
            self.text(neben, xa + b * .83, h / 2, h * .22, nfarbe or farbe, nschrift or schrift, breite=b * .26)
        else:
            self.text(wort, xa + b / 2, h / 2, h * gross, farbe, schrift, fett, breite=b * .86)


def beginne(name, lib, aus, male, arten, schriften, seite=9.):
    """Stuben und Schilderbogen malen, dann den Bausatz öffnen"""
    global K, druck, LAGER
    aus = os.path.abspath(aus)
    os.makedirs(aus, exist_ok=True)
    LAGER = os.path.join(os.path.dirname(aus), 'lager' + ('_schnell' if SCHNELL else ''))
    os.makedirs(LAGER, exist_ok=True)
    bilder = stuben.male(lib, os.path.join(os.path.dirname(aus), 'auslagen'), arten)
    B = Bogen(os.path.join(aus, '_bogen_%s.png' % name), {k: os.path.join(lib, 'schrift', 'ostasien', SCHRIFT[k]) for k in schriften}, seite=seite, px=2048 if SCHNELL else 4096)
    for a, p in bilder.items():
        B.bild('stube_' + a, SW, SH, p)
    male(B)
    felder, S = B.render()
    if os.environ.get('OSTASIEN_BOGEN'):
        sys.stdout.flush()
        os._exit(0)
    jh._gepackt.clear()
    K = Bausatz(name, lib, aus)
    K.sc.world.light_settings.distance = .75
    druck = jh.Druck(K, B.pfad, felder, S)
    for k in schriften:
        d = SCHRIFT[k]
        K.quellen[d] = {'id': d.rsplit('.', 1)[0], 'quelle': next(u for v, u in QUELLE.items() if d.startswith(v)) + ' (nur als Bild eingebacken)', 'lizenz': 'SIL OFL 1.1'}
    K.quellen['auslagen'] = {'id': 'ostasien_auslagen', 'quelle': 'eigene Szenen, in Blender gebaut (scripts/blender/ostasien_auslagen.py)', 'lizenz': 'CC0 1.0'}
    return K


# ====================================================================== Flächen
def Q(b, p, mat, key=None):
    """Ebenes Vieleck mit eigener Abwicklung; gleicher key und gleiche Form = gleicher Platz im Atlas, auch über Teile hinweg"""
    uv = jh.eben(p, 0.)
    o = b._insel() if key is None else jh.platz(b, (key, mat, tuple(round(c, 3) for q in uv for c in q)))
    b.flaeche([tuple(q) for q in p], mat, [(o + u, v) for u, v in uv])


def vorn(b, x0, y0, x1, y1, z, mat, key=None):
    Q(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, key)


def seite(b, x, y0, y1, z0, z1, mat, nach=1, key=None):
    """Fläche quer zur Wand; nach = +1: sie schaut nach rechts, -1: nach links"""
    Q(b, [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)] if nach > 0 else [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], mat, key)


def liegt(b, x0, x1, y, z0, z1, mat, nach=1, key=None):
    """Waagerechte Fläche von z0 (hinten) bis z1; nach = +1: sie schaut nach oben"""
    Q(b, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)] if nach > 0 else [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, key)


def beid(b, p, mat, key=None):
    """Dünnes Blatt mit Vorder- und Rückseite, 6 mm auseinander"""
    Q(b, p, mat, key)
    n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
    n = n / (np.linalg.norm(n) or 1) * .006
    Q(b, [tuple(np.subtract(q, n)) for q in p[::-1]], mat, key and key + 'r')


def scheibe(b, cx, cy, r, z, mat, n=16, key=None, a0=0.):
    Q(b, [(cx + r * math.cos(R(a0 + 360 * i / n)), cy + r * math.sin(R(a0 + 360 * i / n)), z) for i in range(n)], mat, key)


def qk(b, x0, y0, z0, x1, y1, z1, mat, ohne='', key='qk'):
    """Quader, dessen gleich große Flächen sich über alle Teile hinweg den Platz im Atlas teilen (Balken und Pfosten der Ladenreihe)"""
    if 'v' not in ohne:
        vorn(b, x0, y0, x1, y1, z1, mat, key + 'v')
    if 'h' not in ohne:
        Q(b, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], mat, key + 'h')
    for c, x, s in (('l', x0, -1), ('r', x1, 1)):
        if c not in ohne:
            seite(b, x, y0, y1, z0, z1, mat, s, key + 'lr')
    for c, y, s in (('o', y1, 1), ('u', y0, -1)):
        if c not in ohne:
            liegt(b, x0, x1, y, z0, z1, mat, s, key + c)


def leiste(b, x, w, y0, y1, z0, z1, mat, key, flanken=True):
    vorn(b, x - w / 2, y0, x + w / 2, y1, z1, mat, key)
    if flanken:
        seite(b, x + w / 2, y0, y1, z0, z1, mat, 1, key + '_s')
        seite(b, x - w / 2, y0, y1, z0, z1, mat, -1, key + '_s')


def staebe(b, x0, x1, w, schritt, y0, y1, z0, z1, mat, key, flanken=True):
    n = int((x1 - x0 - w) / schritt) + 1
    s = (x0 + x1) / 2 - (n - 1) * schritt / 2
    for i in range(n):
        leiste(b, s + i * schritt, w, y0, y1, z0, z1, mat, key, flanken)


def rahmen(b, x0, y0, x1, y1, z0, z1, d, mat, innen=True, key='rahmen'):
    """Rahmen aus vier Leisten, die sich nicht überdecken; innen = auch die Innenseiten zeigen"""
    qk(b, x0, y0, z0, x0 + d, y1, z1, mat, 'houl' if innen else 'houlr', key)
    qk(b, x1 - d, y0, z0, x1, y1, z1, mat, 'hour' if innen else 'houlr', key)
    if innen:          # die Außenseiten stoßen meist an einen Pfosten und sind dort schwarz: eigener Platz, sonst erben die Innenseiten den Schatten
        seite(b, x0, y0, y1, z0, z1, mat, -1, key + 'aus')
        seite(b, x1, y0, y1, z0, z1, mat, 1, key + 'aus')
    qk(b, x0 + d, y0, z0, x1 - d, y0 + d, z1, mat, 'hulr' if innen else 'houlr', key)
    qk(b, x0 + d, y1 - d, z0, x1 - d, y1, z1, mat, 'holr' if innen else 'houlr', key)


def saeule(b, x, r, y0, y1, z, mat, n=10, a0=-100, a1=100, key='saeule'):
    """Runde Säule, nur die Seite zur Straße"""
    o, br = jh.platz(b, (key, mat, r, round(y1 - y0, 3), n)), R(a1 - a0) / n * r
    p = lambda i, y: (x + r * math.sin(R(a0 + (a1 - a0) * i / n)), y, z + r * math.cos(R(a0 + (a1 - a0) * i / n)))
    for i in range(n):
        b.viereck(p(i, y0), p(i + 1, y0), p(i + 1, y1), p(i, y1), mat, [(o + i * br, 0), (o + (i + 1) * br, 0), (o + (i + 1) * br, y1 - y0), (o + i * br, y1 - y0)])


def enden(b, prof, x0, x1, mat, key=None):
    """Schließt ein Stück an beiden Enden mit dem Querschnitt [(z, y), ...], gegen den Uhrzeigersinn bei z nach rechts und y nach oben"""
    Q(b, [(x0, y, z) for z, y in prof], mat, key and key + 'l')
    Q(b, [(x1, y, z) for z, y in reversed(prof)], mat, key and key + 'r')


def ohne_vorsprung(b):
    """Das Stück endet an der Hausecke statt um seine Tiefe darüber hinauszulaufen"""
    if b.rolle == 'sims':          # kein Ziegel ragt ins Nachbarstück, sonst decken sich zwei Bilder in der Ferne
        br = b.meta['breite']
        b.v[:] = [(min(max(p[0], 0.), br), p[1], p[2]) for p in b.v]
    lo, hi = b.grenzen()
    b.meta['kasten'] = [round(float(v), 3) for v in (*lo, hi[0], hi[1], 0.)]


def schildkasten(b, feld, x0, y0, x1, y1, z0, z1, mat='metall', leuchtet=.0, tief_mat=None, key=None, dichte=1.):
    """Kasten mit bedruckter Vorderseite"""
    b.quader(x0, y0, z0, x1, y1, z1, mat, ohne='hv')
    vorn(b, x0, y0, x1, y1, z1, druck(feld, 'x', x0, x1, y0, y1, rau=.38, schmutz=.3, streifen=.22, dichte=dichte), key)


def nasenschild(b, feld, z0, z1, y0, y1, d=.09, mat='metall', arm=True):
    """Schild quer zur Straße, von beiden Seiten richtig lesbar: die rechte Seite liest von vorn (z1) nach hinten, die linke umgekehrt"""
    h = d / 2
    for s in (-1, 1):
        # nach rechts schauend läuft die Leserichtung von z1 nach z0, nach links schauend von z0 nach z1
        m = druck(feld, 'z', *((z1, z0) if s > 0 else (z0, z1)), y0, y1, rau=.38, schmutz=.35, streifen=.25)
        # beide Seiten zeigen dasselbe Bild und teilen sich darum den Platz im Atlas
        p = [(s * h, y0, z1), (s * h, y0, z0), (s * h, y1, z0), (s * h, y1, z1)] if s > 0 else [(s * h, y0, z0), (s * h, y0, z1), (s * h, y1, z1), (s * h, y1, z0)]
        o = jh.platz(b, ('nase', feld))
        b.flaeche(p, m, [(o, 0), (o + z1 - z0, 0), (o + z1 - z0, y1 - y0), (o, y1 - y0)])
    b.quader(-h, y0, z0, h, y1, z1, mat, ohne='lrh')
    if arm:
        for y in (y0 + (y1 - y0) * .12, y0 + (y1 - y0) * .86):
            b.stab((0, y, 0), (0, y, z0 + .01), .03, 'eisen')


# ====================================================================== Materialien
def _foto(k, tex, karte, breite, daten=False, quer=False):
    p = K._tex(tex, karte)
    if not p:
        return None
    out = k.bild(p, breite, daten)
    if quer:
        out.node.inputs[0].links[0].from_node.inputs['Rotation'].default_value = (0, math.pi / 2, 0)
    return out


def holz(name, tex='rough_wood', breite=.6, grund=.40, spritz=0., silber=.3, quer=False, bretter=0., dichte=1., tint='akzent', farbe=None, brettquer=False):
    """Altes Holz, farblos gebacken (die Holzfarbe des Hauses kommt von der Seite) oder mit fester Farbe"""
    k = K._neu(name, tint, dichte)
    m = K._mittel(tex)
    c = k.farbmal(_foto(k, tex, 'color', breite, quer=quer), tuple(float(grund / max(x, .02)) for x in m))
    r0 = _foto(k, tex, 'rough', breite, True, quer)
    r = k.spanne(k.grau(r0), 0, 1, .6, .9) if r0 is not None else .8
    hoehe = None
    if bretter:
        fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y if brettquer else k.x, bretter)), .5)), .465, .5, 1, 0)
        c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .3, 1)] * 3))
        wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D')
        k.setze(wn.inputs['W'], k.math('FLOOR', k.math('DIVIDE', k.y if brettquer else k.x, bretter)))
        c = k.farbmal(c, k.vek(*[k.spanne(wn.outputs['Value'], 0, 1, .82, 1.14)] * 3))
        hoehe = k.mal(fuge, .008)
    if silber:
        w = k.plus(k.mal(k.rauschen(1.3, 3, versatz=21.), .5), k.mal(k.rauschen(5, 3, sx=1, sy=.1, versatz=23.), .5))
        if spritz:
            w = k.plus(w, k.spanne(k.y, .12, spritz, .5, 0, weich=True))
        w = k.mal(k.spanne(w, .45, .8, 0, silber, weich=True), k.spanne(k.ritzen(.2), .5, .95, .25, 1.))
        c = k.mix(w, c, k.farbmal(c, (1.25, 1.75, 2.2)))
    if farbe:
        c = k.farbmal(c, farbe)
    c, r, nrm = K._altern(k, c, r, .6, .10, .2, 0, (.05, .045, .04), .003, .35, (.55, .72, .9) if not farbe else tuple(min(1, x * 1.6 + .1) for x in farbe))
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    d = _foto(k, tex, 'disp', breite, True, quer)
    if d is not None:
        nrm = k.relief(k.grau(d), .6, .005, nrm)
    k.fertig(c, r, nrm)
    return name


def lackholz(name, farbe, rau=.42, quer=False, bretter=0., dichte=1., tint=None, abrieb=.45, schmutz=.5, unter=(.30, .20, .13)):
    """Mit Ölfarbe oder Lack gestrichenes Holz: satte Farbe, feine Pinselspur, an Kanten abgestoßen, unten verblasst"""
    k = K._neu(name, tint, dichte)
    g = k.grau(_foto(k, 'Wood051', 'color', .8, quer=quer))
    m = float(np.dot(K._mittel('Wood051')[:3], (.2126, .7152, .0722)))
    f = k.spanne(k.math('DIVIDE', g, m), .5, 1.5, .84, 1.14)
    c = k.farbmal(farbe, k.vek(f, f, f))
    blass = k.spanne(k.plus(k.y, k.mal(k.rauschen(2.2, 3, versatz=14.), .7)), .35, 1.0, .22, 0, weich=True)
    c = k.mix(blass, c, tuple(min(1., x * .75 + .10) for x in farbe))
    hoehe = None
    if bretter:
        fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .47, .5, 1, 0)
        c, hoehe = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .35, 1)] * 3)), k.mal(fuge, .006)
    c, r, nrm = K._altern(k, c, k.spanne(k.rauschen(6, 3, versatz=9.), .3, .7, rau - .06, rau + .12), schmutz, .07, .22, 0, (.08, .065, .05), .003, abrieb, unter)
    if hoehe is not None:
        nrm = k.relief(hoehe, 1., 1., nrm)
    k.fertig(c, r, k.relief(k.grau(_foto(k, 'Wood051', 'color', .8, quer=quer)), .25, .003, nrm))
    return name


def ziegelstein(name, farbe, w=.25, h=.062, fuge=.008, fugenton=(.30, .29, .27), streu=.16, tint=None, dichte=1., schmutz=.5, glatt=.8, versatz=.5, tex=None, tief=.004):
    """Mauerwerk aus eigener Rechnung, damit Fugen, Format und Farbe zum Ort passen: graue Hofhausziegel, rote Klinker, kleine Fliesen"""
    k = K._neu(name, tint, dichte)
    q = k.math('ADD', k.x, k.math('MULTIPLY', k.z, 1.))
    r = k.math('DIVIDE', k.y, h)
    rh = k.math('FLOOR', r)
    s = k.plus(k.math('DIVIDE', q, w), k.mal(k.math('MODULO', k.math('ABSOLUTE', rh), 2), versatz))
    fx, fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', s), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', r), .5))
    stein = k.math('MINIMUM', k.spanne(fx, .5 - fuge / w * .8, .5 - fuge / w * .3, 1, 0), k.spanne(fy, .5 - fuge / h * .8, .5 - fuge / h * .3, 1, 0))
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(k.math('FLOOR', s), rh, 0.))
    ton = k.spanne(wn.outputs['Value'], 0, 1, 1 - streu, 1 + streu)
    fein = k.spanne(k.rauschen(60, 3, versatz=33.), .25, .75, .9, 1.1)
    if tex:         # Korn eines Fotos (gespitzter Granit), farblos
        fein = k.spanne(k.math('DIVIDE', k.grau(_foto(k, tex, 'color', .8)), float(np.dot(K._mittel(tex)[:3], (.2126, .7152, .0722)))), .4, 1.6, .55, 1.45)
    c = k.mix(stein, fugenton, k.farbmal(farbe, k.vek(*[k.mal(ton, fein)] * 3)))
    c, ra, nrm = K._altern(k, c, k.spanne(stein, 0, 1, .92, glatt), schmutz, .08, .25, .1, (.10, .09, .075), .003, 0, None)
    k.fertig(c, ra, k.relief(k.plus(k.mal(stein, tief), k.mal(fein, tief * .5 if tex else 0.)), 1., 1., nrm))
    return name


def ziegelkachel(schluessel, datei, breite, spalten, reihen, farbe, fugenton, fuge=.008, streu=.16, versatz=.5, glatt=.8, wolke=.14, relief=.6, n=1024, streu_ton=None, seed=3, fuge_tief=True):
    """Kachelbares Mauerwerk als Bild gerechnet: spalten x reihen Steine auf breite x breite Metern. farbe, fugenton linear; streu_ton: zweite Steinfarbe mit Anteil"""
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:n, 0:n]
    X, Y = (xx + .5) / n * spalten, (yy + .5) / n * reihen
    rh = np.floor(Y).astype(int) % reihen
    s = X + (rh % 2) * versatz
    sp = np.floor(s).astype(int) % spalten
    fw, fh = fuge / (breite / spalten), fuge / (breite / reihen)
    # leicht unruhige Kanten
    def wolken(stufen, seed_, a0=4):
        r_, z = np.random.default_rng(seed_), np.zeros((n, n), np.float32)
        for q in range(stufen):
            m = a0 * 2 ** q
            g = r_.random((m, m), np.float32)
            gx, gy = np.arange(n) / n * m, np.arange(n) / n * m
            x0, y0 = gx.astype(int), gy.astype(int)
            fx_, fy_ = gx - x0, gy - y0
            fx_, fy_ = fx_ * fx_ * (3 - 2 * fx_), fy_ * fy_ * (3 - 2 * fy_)
            a, b_ = g[y0][:, x0], g[y0][:, (x0 + 1) % m]
            c_, d_ = g[(y0 + 1) % m][:, x0], g[(y0 + 1) % m][:, (x0 + 1) % m]
            z += ((a * (1 - fx_) + b_ * fx_) * (1 - fy_)[:, None] + (c_ * (1 - fx_) + d_ * fx_) * fy_[:, None]) * .5 ** q
        z -= z.mean()
        return z / (np.abs(z).max() or 1)
    rau_ = wolken(3, seed + 5, 64)
    dx, dy = .5 - np.abs(s - np.floor(s) - .5), .5 - np.abs(Y - np.floor(Y) - .5)
    kante = np.minimum(dx / fw, dy / fh) + rau_ * .22
    stein = np.clip((kante - .45) / .5, 0, 1)
    ton = 1 + (rnd.random((reihen, spalten)) * 2 - 1)[rh, sp] * streu
    grund = np.array(farbe, np.float32)[None, None, :] * ton[:, :, None]
    if streu_ton:
        an, zweite = streu_ton
        w = (rnd.random((reihen, spalten)) < an)[rh, sp]
        grund[w] = (np.array(zweite, np.float32)[None, :] * ton[w][:, None])
    fein, gross = wolken(4, seed + 1, 96), wolken(4, seed + 2, 3)
    grund *= (1 + fein * .20)[:, :, None]
    fu = np.array(fugenton, np.float32)[None, None, :] * (1 + fein * .15)[:, :, None]
    c = fu * (1 - stein)[:, :, None] + grund * stein[:, :, None]
    c *= (1 + gross * wolke)[:, :, None]
    h = stein * (.6 + .15 * (rnd.random((reihen, spalten)))[rh, sp]) + fein * .10 * stein + rau_ * .04
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * relief * 2.2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * relief * 2.2
    l = np.sqrt(gx * gx + gy * gy + 1)
    nrm = np.stack([-gx / l, -gy / l, 1 / l], 2) * .5 + .5
    orm = np.stack([.72 + .28 * stein, .93 - (.93 - glatt) * stein + fein * .05, np.zeros_like(stein)], 2)
    name = 'ostasien_' + datei
    cs = nach_srgb(np.clip(c, 0, 1))
    schreibe(os.path.join(K.aus, name + '_c.webp'), cs, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(cs), 86)
    schreibe(os.path.join(K.aus, name + '_n.webp'), nrm, 92)
    schreibe(os.path.join(K.aus, name + '_orm.webp'), orm, 90)
    K.kacheln[schluessel] = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'n': name + '_n.webp', 'orm': name + '_orm.webp', 'breite': breite}
    K.quellen[name] = {'id': name, 'quelle': 'eigene Rechnung (scripts/blender/ostasien_hilfen.py, ziegelkachel)', 'lizenz': 'CC0 1.0'}


def fotokachel(schluessel, datei, tex, breite, hell=None, grau=0., farbe=None, orm=False, n=1024, relief=1.):
    """Kachelbares Foto unter eigenem Namen (ostasien_<datei>_*.webp), damit kein anderer Bausatz es überschreibt. grau: Anteil der Entfärbung"""
    c = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3])
    if grau:
        c = c * (1 - grau) + (c @ np.array([.2126, .7152, .0722], np.float32))[:, :, None] * grau
    if hell:
        c = c / np.maximum(c.reshape(-1, 3).mean(0), .02) * hell
    if farbe:
        c = c * np.array(farbe, np.float32)
    c, name = nach_srgb(np.clip(c, 0, 1)), 'ostasien_' + datei
    schreibe(os.path.join(K.aus, name + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, name + '_c_k.webp'), halb(c), 86)
    e = {'c': name + '_c.webp', 'c_k': name + '_c_k.webp', 'breite': breite}
    p = K._tex(tex, 'normal')
    if p:
        nm = lade(p, n, True)[:, :, :3]
        schreibe(os.path.join(K.aus, name + '_n.webp'), .5 + (nm - .5) * np.array([relief, relief, 1.], np.float32), 80)
        e['n'] = name + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        pa, pr = K._tex(tex, 'ao'), K._tex(tex, 'rough')
        if pa:
            o[:, :, 0] = lade(pa, n, True)[:, :, 0]
        if pr:
            o[:, :, 1] = lade(pr, n, True)[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, name + '_orm.webp'), o, 90)
        e['orm'] = name + '_orm.webp'
    K.kacheln[schluessel] = e


def stubenglas(art, cx, y0, dichte=.62, glas=.5, hell=1., mass=1.):
    """Blick durch die Scheibe in die Stube: das Bild liegt in wahrer Größe um cx, seine Unterkante bei y0; glas = wie stark die Scheibe den Himmel spiegelt"""
    name = 'stube_%s_%d_%d_%d_%d' % (art, round(cx * 100), round(y0 * 100), round(hell * 100), round(mass * 100))
    if name not in K.mats:
        k = K._neu(name, None, dichte)
        c = druck.farbe(k, 'stube_' + art, k.spanne(k.x, cx - SW / 2 * mass, cx + SW / 2 * mass, 0, 1), k.spanne(k.y, y0, y0 + SH * mass, 0, 1))
        if hell != 1.:
            c = k.farbmal(c, (hell, hell, hell))
        k.fertig(c, .1 if glas else .7, None, glas=glas)
    return name


def stoffbahn(name, farbe, falten=.28, dichte=.8, muster=None):
    k = K._neu(name, None, dichte)
    m = K._mittel('Fabric062')
    c = k.farbmal(k.farbmal(_foto(k, 'Fabric062', 'color', .4), tuple(float(1 / max(x, .02)) for x in m)), farbe)
    if muster:       # breite Streifen quer zur Wand (Markisen)
        zweite, breit = muster
        c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breit)), .5)), .24, .26, 0, 1), c, zweite)
    f = k.spanne(k.rauschen(5, 2, sx=1, sy=.08, versatz=51.), .3, .7, 1 - falten, 1.05)
    c, r, nrm = K._altern(k, k.farbmal(c, k.vek(f, f, f)), .9, .3, .06, .15, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)
    return name


def blattwerk(name, farbe):
    k = K._neu(name, None, .8)
    f = k.spanne(k.rauschen(14, 2, versatz=81.), .25, .75, .65, 1.45)
    k.fertig(k.farbmal(farbe, k.vek(f, k.mal(f, 1.02), k.mal(f, .9))), .5, None)
    return name


# ====================================================================== Gitterwerk: Striche werden als Bild gemalt und als Holz mit Relief vor Glas oder Papier gelegt
def _strich(bild, ppm, x0, y0, x1, y1, d):
    H, W = bild.shape[:2]
    a0, a1 = max(0, int((min(x0, x1) - d) * ppm)), min(W, int((max(x0, x1) + d) * ppm) + 2)
    b0, b1 = max(0, int((min(y0, y1) - d) * ppm)), min(H, int((max(y0, y1) + d) * ppm) + 2)
    if a1 <= a0 or b1 <= b0:
        return
    yy, xx = np.mgrid[b0:b1, a0:a1]
    X, Y = (xx + .5) / ppm, (yy + .5) / ppm
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
    bild[b0:b1, a0:a1] = np.maximum(bild[b0:b1, a0:a1], np.clip((d / 2 - np.hypot(X - x0 - t * dx, Y - y0 - t * dy)) * ppm + .5, 0, 1))


def m_kasten(x0, y0, x1, y1):
    return [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]


def m_feld(x0, y0, x1, y1, nx, ny):
    return m_kasten(x0, y0, x1, y1) + [(x0 + (x1 - x0) * i / nx, y0, x0 + (x1 - x0) * i / nx, y1) for i in range(1, nx)] + [(x0, y0 + (y1 - y0) * j / ny, x1, y0 + (y1 - y0) * j / ny) for j in range(1, ny)]


def m_bubu(x0, y0, x1, y1, ringe=3):
    """Bubujin: ineinander liegende Rahmen, mit kurzen Stegen versetzt verbunden"""
    s, e = m_kasten(x0, y0, x1, y1), min(x1 - x0, y1 - y0) / (ringe * 2 + 1.2)
    for k in range(1, ringe + 1):
        a, b, c, d = x0 + e * k, y0 + e * k, x1 - e * k, y1 - e * k
        s += m_kasten(a, b, c, d)
        for f in ((.28, .72) if k % 2 else (.5,)):
            xm, ym = a + (c - a) * f, b + (d - b) * f
            s += [(xm, b - e, xm, b), (xm, d, xm, d + e), (a - e, ym, a, ym), (c, ym, c + e, ym)]
    a, b, c, d = x0 + e * ringe, y0 + e * ringe, x1 - e * ringe, y1 - e * ringe
    return s + ([(a, b + (d - b) * f, c, b + (d - b) * f) for f in (.33, .67)] if d - b > c - a else [(a + (c - a) * f, b, a + (c - a) * f, d) for f in (.33, .67)])


def m_eis(x0, y0, x1, y1, seed=2, n=9):
    """Eisbruch (bingliewen): unregelmäßige Splitter, das Fenstermuster der Gärten von Suzhou"""
    rnd = random.Random(seed)
    s, felder = m_kasten(x0, y0, x1, y1), [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
    fl = lambda p: abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2
    for _ in range(n):
        felder.sort(key=fl)
        p = felder.pop()
        l = sorted(range(len(p)), key=lambda i: -math.dist(p[i], p[(i + 1) % len(p)]))
        i, j = sorted(l[:2])
        f, g = rnd.uniform(.32, .68), rnd.uniform(.32, .68)
        a = tuple(p[i][q] + (p[(i + 1) % len(p)][q] - p[i][q]) * f for q in (0, 1))
        c = tuple(p[j][q] + (p[(j + 1) % len(p)][q] - p[j][q]) * g for q in (0, 1))
        s.append((*a, *c))
        felder += [[a] + p[i + 1:j + 1] + [c], [c] + p[j + 1:] + p[:i + 1] + [a]]
    return s


def m_wan(x0, y0, x1, y1, n=3):
    """Versetzte Rechtecke (Ziegelverband auf Lücke), oft in Türfüllungen Südchinas"""
    s, h = m_kasten(x0, y0, x1, y1), (y1 - y0) / max(2, round((y1 - y0) / ((x1 - x0) / n * .62)))
    j, y, w = 0, y0, (x1 - x0) / n
    while y < y1 - 1e-6:
        s.append((x0, y + h, x1, y + h))
        s += [(x0 + w * (i + (.5 if j % 2 else 0)), y, x0 + w * (i + (.5 if j % 2 else 0)), min(y1, y + h)) for i in range(0 if j % 2 else 1, n)]
        y, j = y + h, j + 1
    return s


def m_raute(x0, y0, x1, y1, n):
    s, w = m_kasten(x0, y0, x1, y1), (x1 - x0) / n
    k = -int((y1 - y0) / w) - 1
    for i in range(k, n + 1):
        for sg in (1, -1):
            a = x0 + i * w if sg > 0 else x1 - i * w
            t0, t1 = 0., y1 - y0
            if sg > 0:
                t0, t1 = max(t0, x0 - a), min(t1, x1 - a)
            else:
                t0, t1 = max(t0, a - x1), min(t1, a - x0)
            if t1 > t0:
                s.append((a + sg * t0, y0 + t0, a + sg * t1, y0 + t1))
    return s


def m_muenze(x0, y0, x1, y1, n):
    s, r = [], (x1 - x0) / n / 2
    m = max(1, round((y1 - y0) / (2 * r)))
    for i in range(n + 1):
        for j in range(m + 1):
            cx, cy = x0 + 2 * r * i, y0 + (y1 - y0) * j / m
            s += [(cx + r * math.cos(R(t)), cy + r * math.sin(R(t)), cx + r * math.cos(R(t + 30)), cy + r * math.sin(R(t + 30))) for t in range(0, 360, 30)]
    return s


def m_tti(x0, y0, x1, y1, nv, baender=((.1, 4), (.5, 6), (.9, 4)), ab=.042):
    """Koreanisches Ttisal: dichte senkrechte Stäbe, oben, mitten und unten je ein Bündel waagerechter"""
    s = m_kasten(x0, y0, x1, y1) + [(x0 + (x1 - x0) * i / nv, y0, x0 + (x1 - x0) * i / nv, y1) for i in range(1, nv)]
    for f, n in baender:
        s += [(x0, y0 + (y1 - y0) * f + (j - (n - 1) / 2) * ab, x1, y0 + (y1 - y0) * f + (j - (n - 1) / 2) * ab) for j in range(n)]
    return s


def gitterstoff(name, feld, striche, d=.03, flaechen=(), grund='glas', farbe=None, tint='akzent', dichte=1., hinten=None, hell=.62, ppm=320, relief=.016, rillen=()):
    """Ganzes Fenster oder Türfeld aus Gitterwerk auf einer Fläche. striche im Maß des Teils; grund: 'glas', 'papier', 'loch' (dunkel) oder (Stubenart, cx, y0); rillen: vertiefte Linien in den vollen Flächen (Füllungen)"""
    x0, y0, x1, y1 = feld
    b = np.zeros((max(8, int((y1 - y0) * ppm)), max(8, int((x1 - x0) * ppm))), np.float32)
    for q in flaechen:
        b[max(0, int((q[1] - y0) * ppm)):int((q[3] - y0) * ppm), max(0, int((q[0] - x0) * ppm)):int((q[2] - x0) * ppm)] = 1
    for s in striche:
        _strich(b, ppm, s[0] - x0, s[1] - y0, s[2] - x0, s[3] - y0, s[4] if len(s) > 4 else d)
    ri = np.zeros_like(b)
    for s in rillen:
        _strich(ri, ppm, s[0] - x0, s[1] - y0, s[2] - x0, s[3] - y0, s[4] if len(s) > 4 else .014)
    # Schlagschatten der Stäbe auf Papier und Glas: nach rechts unten versetzt und weichgezeichnet
    sch, v = b.copy(), max(1, int(.012 * ppm))
    sch = np.roll(np.roll(sch, v, 1), -v, 0)
    for _ in range(3):
        sch = (sch + np.roll(sch, 2, 0) + np.roll(sch, -2, 0) + np.roll(sch, 2, 1) + np.roll(sch, -2, 1)) / 5
    pf = os.path.join(LAGER, '%s_%s.png' % (K.name, name))
    schreibe(pf, np.stack([b, sch, ri], 2))
    k = K._neu(name, tint, dichte)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    t.image = bpy.data.images.load(pf, check_existing=False)
    t.image.colorspace_settings.name = 'Non-Color'
    k.setze(t.inputs[0], k.vek(k.spanne(k.x, x0, x1, 0, 1), k.spanne(k.y, y0, y1, 0, 1), 0.))
    m = k.n('ShaderNodeSeparateColor')
    k.setze(m.inputs[0], t.outputs[0])
    ho, sh, ril = m.outputs[0], m.outputs[1], m.outputs[2]
    mi = K._mittel('Wood051')
    hz = k.farbmal(_foto(k, 'Wood051', 'color', .8), tuple(float((hell if not farbe else 1.) / max(x, .02)) for x in mi))
    if farbe:
        hz = k.farbmal(hz, farbe)
    if rillen:
        hz = k.farbmal(hz, k.vek(*[k.spanne(ril, 0, 1, 1, .42)] * 3))
    gl = 0.
    if grund == 'papier':
        g, rg = k.mix(k.spanne(k.rauschen(2.2, 3, versatz=4.4), .3, .8), (.76, .72, .62), (.62, .57, .46)), .9
    elif grund == 'loch':
        g, rg = k.mix(0., (.035, .036, .035), (.035, .036, .035)), .9
    elif isinstance(grund, tuple):
        art, cx, yb = grund
        g, rg, gl = druck.farbe(k, 'stube_' + art, k.spanne(k.x, cx - SW / 2, cx + SW / 2, 0, 1), k.spanne(k.y, yb, yb + SH, 0, 1)), .1, .5
    else:
        g, rg, gl = k.mix(k.spanne(k.rauschen(1.2, 2, versatz=2.2), .3, .8), (.030, .036, .038), (.075, .08, .075)), .1, .8
    g = k.farbmal(g, k.vek(*[k.spanne(sh, 0, 1, 1, .5)] * 3))
    c, r, nrm = K._altern(k, k.mix(ho, g, hz), k.spanne(ho, 0, 1, rg, .6), .35, .08, .2, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', ho, k.mal(ril, .5)) if rillen else ho, 1., relief, nrm), glas=k.mal(k.math('SUBTRACT', 1., ho), gl) if gl else 0.)
    return name


# ====================================================================== Ziegeldach
class Ziegel:
    """Maße und Aussehen einer Ziegeldeckung. welle: Querschnitt einer Bahn als [(Anteil, Höhe)], scheibe = (Anteil, Halbmesser, Höhe über der Dachfläche)"""

    def __init__(s, px, n, rl, reihen, welle, scheibe, ton, tropf=None, stufe=.018, siegel='lotos', streu=.10, kalk=0., gruen=0.):
        s.px, s.n, s.rl, s.welle, s.scheibe, s.ton, s.tropf, s.stufe, s.siegel, s.streu, s.kalk, s.gruen = px, n, rl, welle, scheibe, ton, tropf, stufe, siegel, streu, kalk, gruen
        s.reihen, s.ZB = reihen, px * n

    def profil(s, u):
        w = s.welle
        for (a, ha), (b, hb) in zip(w, w[1:]):
            if u <= b:
                return ha + (hb - ha) * (u - a) / ((b - a) or 1)
        return w[-1][1]


def ziegelton(k, Z, sp, rh, stirn):
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(wn.inputs['Vector'], k.vek(sp, rh, 0.))
    ton = k.spanne(wn.outputs['Value'], 0, 1, 1 - Z.streu, 1 + Z.streu)
    c = k.farbmal(Z.ton, k.vek(ton, ton, ton))
    fein = k.spanne(k.rauschen(50, 3, versatz=31.), .2, .8, .86, 1.12)
    c = k.farbmal(c, k.vek(fein, fein, fein))
    c = k.mix(k.spanne(stirn, .86, 1., 0, .35), c, tuple(min(1, x * 1.45) for x in Z.ton))
    if Z.gruen:
        c = k.mix(k.spanne(k.rauschen(6, 4, versatz=17.), .56, .74, 0, Z.gruen, weich=True), c, (.10, .115, .06))
    return c, k.spanne(ton, .9, 1.1, .78, .66)


def ziegelmat(name, Z, winkel, flach=False):
    """Ziegel für Traufe und Vordach: die Welle ist Form, die Reihen kommen aus dem Bild. flach: auch die Welle ist nur gemalt (Mauerkappen)"""
    k = K._neu(name, None, .85)
    s = k.plus(k.mal(k.z, math.cos(R(winkel))), k.mal(k.y, -math.sin(R(winkel))))
    reihe = k.math('DIVIDE', s, Z.rl)
    fr = k.math('FRACT', reihe)
    c, r = ziegelton(k, Z, k.math('FLOOR', k.math('DIVIDE', k.x, Z.px)), k.math('FLOOR', reihe), fr)
    c = k.farbmal(c, k.vek(*[k.spanne(fr, 0, .16, .45, 1., weich=True)] * 3))
    c, r, nrm = K._altern(k, c, r, .4, .05, .12, 0, (.05, .05, .045), .004, 0, None)
    if flach:
        w = k.math('ABSOLUTE', k.math('SINE', k.math('MULTIPLY', k.math('DIVIDE', k.x, Z.px), math.pi)))
        c = k.farbmal(c, k.vek(*[k.spanne(w, .1, .8, .35, 1.1)] * 3))
        nrm = k.relief(k.mal(w, .05), 1., 1., nrm)
    k.fertig(c, r, k.relief(k.mal(fr, .016), 1., 1., nrm))
    return name


def siegelmat(name, Z, cy):
    """Schauseite der runden Traufziegel: Rand und Lotosblüte, Glücksknoten oder weißer Kalkpfropfen (Hanok)"""
    if name in K.mats:
        return name
    k = K._neu(name, None, 1.5)
    u0, ra, _ = Z.scheibe
    u = k.mal(k.math('SUBTRACT', k.math('FRACT', k.plus(k.math('DIVIDE', k.x, Z.px), .5 - u0)), .5), Z.px)
    v = k.math('SUBTRACT', k.y, cy)
    r = k.math('DIVIDE', k.math('SQRT', k.plus(k.mal(u, u), k.mal(v, v))), ra)
    rand = k.spanne(r, .78, .84, 0, 1)
    if Z.siegel == 'kalk':
        c = k.mix(rand, k.mix(k.spanne(k.rauschen(30, 3, versatz=5.), .3, .7), (.62, .60, .55), (.48, .46, .42)), Z.ton)
        k.fertig(c, .85, k.relief(k.mal(rand, .006), 1., 1.))
        return name
    w = k.math('DIVIDE', k.math('ARCTAN2', v, u), 2 * math.pi / 8)
    blatt = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.plus(w, 9.)), .5)), .28, .44, 1, 0)
    blatt = k.mal(blatt, k.mal(k.spanne(r, .26, .34, 0, 1), k.spanne(r, .64, .72, 1, 0)))
    h = k.math('MAXIMUM', k.math('MAXIMUM', rand, blatt), k.spanne(r, .14, .20, 1, 0))
    k.fertig(k.mix(h, tuple(x * .42 for x in Z.ton), tuple(min(1, x * 1.35) for x in Z.ton)), .7, k.relief(k.mal(h, .006), 1., 1.))
    return name


def ziegelbahn(b, Z, zo, yo, zu, yu, zh, siegel, seg=10, mat='ziegel', x0=0., n=None):
    """n Bahnen ab x0: gewellte Fläche von (zo, yo) bis (zu, yu) an der Traufe, die Lippe bis zum Traufbrett bei zh, runde Scheiben auf den Wülsten, Tropfziegel in den Mulden"""
    n, PX, W = n or Z.n, Z.px, Z.welle
    L = math.hypot(zu - zo, yu - yo)
    ca, sa = (zu - zo) / L, (yo - yu) / L
    pts = [((i + u) * PX + x0, h) for i in range(n) for u, h in (W[:-1] if i < n - 1 else W)]
    us = [0.]
    for (xa, ha), (xb, hb) in zip(pts, pts[1:]):
        us.append(us[-1] + math.hypot(xb - xa, hb - ha))
    P = lambda x, h, z, y: (x, y + h * ca, z + h * sa)
    o = jh.platz(b, ('bahn', siegel, round(L, 3), n))
    for q in range(len(pts) - 1):
        (xa, ha), (xb, hb) = pts[q], pts[q + 1]
        A, B_ = P(xa, ha, zu, yu), P(xb, hb, zu, yu)
        b.viereck(A, B_, P(xb, hb, zo, yo), P(xa, ha, zo, yo), mat, [(o + us[q], 0), (o + us[q + 1], 0), (o + us[q + 1], L), (o + us[q], L)])
    for i in range(n):          # Lippe: je Ziegel eine Stirnfläche bis unter die Mulde
        xo = x0 + i * PX
        Q(b, [(xo, yu - .05, zu), (xo + PX, yu - .05, zu)] + [(xo + u * PX, yu + h * ca, zu) for u, h in reversed(W)], mat, 'lippe')
    liegt(b, x0, x0 + n * PX, yu - .05, zh, zu, mat, -1, 'lippe_u')
    u0, ra, hd = Z.scheibe
    cy, cz = yu + hd, zu + .008
    m = siegelmat(siegel, Z, cy)
    for i in range(n):
        cx = (i + u0) * PX + x0
        Q(b, [(cx + ra * math.cos(R((t + .5) * 360 / seg)), cy + ra * math.sin(R((t + .5) * 360 / seg)), cz) for t in range(seg)], m, 'siegel%d' % i)
        if Z.tropf:       # Tropfziegel: hängende Zunge unter der Mulde
            tu, tw, th = Z.tropf
            cx = (i + tu) * PX + x0
            yt = yu + Z.profil(tu) - .006
            Q(b, [(cx - tw, yt, cz - .002), (cx - tw * .86, yt - th * .58, cz + .006), (cx, yt - th, cz + .012), (cx + tw * .86, yt - th * .58, cz + .006), (cx + tw, yt, cz - .002)], 'tropf', 'tropf')


def dachkachel(schluessel, datei, Z, n=1024):
    """Dachfläche aus gebauten Ziegeln, von oben abgebacken; einmal gerechnet, dann aus dem Lager"""
    ds = ['ostasien_%s_%s.webp' % (datei, x) for x in ('c', 'c_k', 'n', 'orm')]
    if os.environ.get('OSTASIEN_DACH') or not all(os.path.exists(os.path.join(LAGER, d)) for d in ds):
        _backe_dach(ds, Z, 512 if SCHNELL else n)
    for d in ds:
        shutil.copyfile(os.path.join(LAGER, d), os.path.join(K.aus, d))
    K.kacheln[schluessel] = {'c': ds[0], 'c_k': ds[1], 'n': ds[2], 'orm': ds[3], 'breite': round(Z.ZB, 3)}
    K.quellen['ostasien_' + datei] = {'id': 'ostasien_' + datei, 'quelle': 'eigene Form, in Blender gebaut und gebacken (scripts/blender/ostasien_hilfen.py)', 'lizenz': 'CC0 1.0'}


def _backe_dach(ds, Z, n):
    sc, ZB, RL = K.sc, Z.ZB, Z.ZB / Z.reihen
    us = sorted({u for u, _ in Z.welle} | {i / 24 for i in range(25)})
    ny, bm, oben = 6, bmesh.new(), None
    for r in range(-1, Z.reihen + 1):
        git = []
        for j in range(ny + 1):
            t = j / ny
            git.append([bm.verts.new(((c + u) * Z.px, (r + t) * RL, Z.profil(u) + Z.stufe * (1 - t))) for c in range(-1, Z.n + 1) for u in us[:-1]])
        for j in range(ny):
            for i in range(len(git[0]) - 1):
                bm.faces.new((git[j][i], git[j][i + 1], git[j + 1][i + 1], git[j + 1][i]))
        if oben:
            for i in range(len(git[0]) - 1):
                bm.faces.new((oben[i], oben[i + 1], git[0][i + 1], git[0][i]))
        oben = git[ny]
    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('ziegelfeld')
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=R(40))
    hoch = bpy.data.objects.new('ziegelfeld', me)
    sc.collection.objects.link(hoch)
    mat = bpy.data.materials.new('ziegelfeld')
    k = rampe.Knoten(mat)
    sp, rh = k.math('DIVIDE', k.x, Z.px), k.math('DIVIDE', k.math('MULTIPLY', k.z, -1.), RL)     # liegend gebaut: Blenders y ist hier hangaufwärts
    c, r = ziegelton(k, Z, k.math('WRAP', k.math('FLOOR', sp), Z.n, 0), k.math('WRAP', k.math('FLOOR', rh), Z.reihen, 0), k.math('SUBTRACT', 1., k.math('FRACT', rh)))
    hg = k.math('MULTIPLY', k.y, 1.)
    tiefe = k.spanne(hg, min(h for _, h in Z.welle), max(h for _, h in Z.welle) * .7, .62, 1.06)      # Mulden stauben ein und bleiben im Schatten
    c = k.farbmal(c, k.vek(tiefe, tiefe, tiefe))
    k.fertig(c, r, None)
    me.materials.append(mat)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    f = bm.faces.new([bm.verts.new(p) for p in ((0, 0, 0), (ZB, 0, 0), (ZB, ZB, 0), (0, ZB, 0))])
    for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = q
    pm = bpy.data.meshes.new('ziel')
    bm.to_mesh(pm)
    bm.free()
    ziel = bpy.data.objects.new('ziel', pm)
    sc.collection.objects.link(ziel)
    zm = bpy.data.materials.new('ziel')
    zk = rampe.Knoten(zm)
    zk.fertig((.5, .5, .5), .5)
    pm.materials.append(zm)
    alt, aus = sc.world.light_settings.distance, {}
    sc.world.light_settings.distance = .2
    for name, art, proben, kw in (('c', 'DIFFUSE', 16, {'pass_filter': {'COLOR'}}), ('r', 'ROUGHNESS', 4, {}), ('n', 'NORMAL', 16, {}), ('ao', 'AO', 96, {})):
        img = bpy.data.images.new('k' + name, n, n, alpha=True, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        zk.ziel.image = img
        zm.node_tree.nodes.active = zk.ziel
        sc.cycles.samples = max(2, proben // 4) if SCHNELL else proben
        for o in bpy.context.selected_objects:
            o.select_set(False)
        hoch.select_set(True)
        ziel.select_set(True)
        bpy.context.view_layer.objects.active = ziel
        bpy.ops.object.bake(type=art, margin=0, use_clear=True, target='IMAGE_TEXTURES', use_selected_to_active=True, cage_extrusion=.2, max_ray_distance=.5, **kw)
        aus[name] = pixel(img).copy()
        bpy.data.images.remove(img)
    sc.world.light_settings.distance = alt
    bpy.data.objects.remove(hoch)
    bpy.data.objects.remove(ziel)
    ao = aus['ao'][:, :, 0]
    farbe = nach_srgb(np.clip(aus['c'][:, :, :3] * (.5 + .5 * ao)[:, :, None], 0, 1))
    for d, a, q in zip(ds, (farbe, halb(farbe), aus['n'][:, :, :3], np.stack([ao, aus['r'][:, :, 0], np.zeros_like(ao)], 2)), (88, 86, 92, 90)):
        schreibe(os.path.join(LAGER, d), a, q)


def traufe(Z, ue, neigung, name='sims', mat_holz='sparren', brett='schalung', rund=True, sp=.30, d=.085, balken=(-.30, -.12, .10), tief=.30, stirn=None, vier=False, kalk=False, mat_balken=None, stirnbrett=None, zahn=None, hoch=0.):
    """Traufe mit sichtbaren Sparren: Balken an der Wand, runde oder eckige Sparren, Schalung, Traufbrett, vorn die Reihe der Stirn- und Tropfziegel. Folgt am Dach der geschwungenen Kante (traufe=1)"""
    tn = math.tan(R(neigung))
    b, ZB = K.teil(name, 'sims', breite=Z.ZB, traufe=1), Z.ZB
    yr = lambda z: .04 - z * tn
    sn = (ue * tn - .04) / ue
    ys = lambda z: -.035 - sn * z          # Untersicht
    Q(b, [(ZB, ys(ue - .02), ue - .02), (0, ys(ue - .02), ue - .02), (0, ys(0), 0), (ZB, ys(0), 0)], brett, 'schalung')
    n = max(1, round(ZB / sp))
    for i in range(n):
        x, zv = (i + .5) * ZB / n, ue - .07
        if rund:
            ec = [(-.5, 0), (-.38, -.78), (.38, -.78), (.5, 0)] if d < .09 else [(-.5, 0), (-.45, -.55), (-.2, -.93), (.2, -.93), (.45, -.55), (.5, 0)]
            for q, ((xa, ya), (xb, yb)) in enumerate(zip(ec, ec[1:])):
                Q(b, [(x + xb * d, ys(zv) + yb * d, zv), (x + xa * d, ys(zv) + ya * d, zv), (x + xa * d, ys(0) + ya * d, 0), (x + xb * d, ys(0) + yb * d, 0)], mat_holz, 'sp%d' % q)
            Q(b, [(x + a * d, ys(zv) + c * d, zv) for a, c in ec], stirn or mat_holz, 'spst')
        else:
            w = d * .8
            for xs, s in ((x + w / 2, 1), (x - w / 2, -1)):
                p = [(xs, ys(zv) - d, zv), (xs, ys(0) - d, 0), (xs, ys(0), 0), (xs, ys(zv), zv)]
                Q(b, p if s > 0 else p[::-1], mat_holz, 'spe%d' % s)
            Q(b, [(x - w / 2, ys(0) - d, 0), (x + w / 2, ys(0) - d, 0), (x + w / 2, ys(zv) - d, zv), (x - w / 2, ys(zv) - d, zv)], mat_holz, 'spu')
            vorn(b, x - w / 2, ys(zv) - d, x + w / 2, ys(zv), zv, stirn or mat_holz, 'spst')
    if balken:
        b.quader(0, balken[0], 0, ZB, balken[1], balken[2], mat_balken or mat_holz, ohne='hlro')
        if zahn:      # Ziegelgesims mit Zahnlage statt Balken
            m = round(ZB / .20)
            for i in range(m):
                x = i * ZB / m
                b.quader(x + .04, balken[1], 0, x + .15, balken[1] + .06, balken[2] - .02, zahn, ohne='hou')
    # hoch: an geschwungenen Dächern endet die Dachfläche höher als am geraden Satteldach; die Ziegelreihe sitzt dazwischen, das Traufbrett füllt den Rest
    vorn(b, 0, yr(ue) - .085, ZB, yr(ue) - .02 + hoch, ue + .010, stirnbrett or brett, 'traufbrett')          # 1 cm vor der Stirn der Dachplatte, sonst flimmern beide
    ziegelbahn(b, Z, ue - tief, yr(ue - tief) - .05 + hoch * .8, ue + .055, yr(ue + .055) + .035 + hoch, ue + .005, 'siegel_' + name)
    enden(b, [(0, ys(0) - .06), (ue - .04, ys(ue - .04) - .05), (ue + .04, yr(ue + .04) - .02), (ue + .055, yr(ue + .055) + .04 + hoch), *([(ue - tief, yr(ue - tief) - .05 + hoch * .8)] if hoch else []), (0, .02)], .008, ZB - .008, brett)          # 8 mm hinter dem Ortgang des Dachs
    ohne_vorsprung(b)
    return b


def vordach(Z, name, yo, ze, neigung, meta, mat_holz='sparren', brett='schalung', sp=.36, d=.055, hoch=.10):
    """Schleppdach über dem Erdgeschoss: Ziegelbahn mit Wandanschluss, Sparren, Traufbrett"""
    tn, ZB = math.tan(R(neigung)), Z.ZB
    ye = yo - ze * tn
    b = K.teil(name, 'lauf', breite=ZB, kern=[[0, yo - .06], [ze, ye - .085], [ze, ye + .04], [0, yo + .06]], **meta)
    ziegelbahn(b, Z, 0, yo, ze, ye, ze - .05, 'siegel_' + name)
    Q(b, [(0, yo - .03, .12), (ZB, yo - .03, .12), (ZB, yo + hoch, 0), (0, yo + hoch, 0)], 'first_z', 'anschluss')
    Q(b, [(ZB, ye - .05, ze - .05), (0, ye - .05, ze - .05), (0, yo - .06, 0), (ZB, yo - .06, 0)], brett, 'vschal')
    n = max(1, round(ZB / sp))
    for i in range(n):
        x, zv = (i + .5) * ZB / n, ze - .08
        ys = lambda z: yo - .06 - z * (yo - ye - .01) / (ze - .05)
        w = d * .85
        for xs, s in ((x + w / 2, 1), (x - w / 2, -1)):
            p = [(xs, ys(zv) - d, zv), (xs, ys(0) - d, 0), (xs, ys(0), 0), (xs, ys(zv), zv)]
            Q(b, p if s > 0 else p[::-1], mat_holz, 'vsp%d' % s)
        Q(b, [(x - w / 2, ys(0) - d, 0), (x + w / 2, ys(0) - d, 0), (x + w / 2, ys(zv) - d, zv), (x - w / 2, ys(zv) - d, zv)], mat_holz, 'vspu')
        vorn(b, x - w / 2, ys(zv) - d, x + w / 2, ys(zv), zv, mat_holz, 'vspst')
    vorn(b, 0, ye - .09, ZB, ye - .03, ze - .045, mat_holz, 'vtraufb')
    enden(b, [(0, yo - .10), (ze - .06, ye - .09), (ze, ye - .04), (ze, ye + .03), (0, yo + .03)], 0, ZB, brett)
    ohne_vorsprung(b)
    return b


# ====================================================================== Kleinteile
def dreh(b, prof, cx, cz, y0, mat, key, n=8, a0=-108, a1=108):
    """Drehkörper, nur die Seite zur Straße; gleiche Form und Farbe teilt sich den Platz im Atlas"""
    o, t, br = jh.platz(b, ('dreh', key, mat, n)), 0., R(a1 - a0) / n * max(r for r, _ in prof)
    for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
        l = math.hypot(rb - ra, yb - ya)
        for i in range(n):
            w0, w1 = R(a0 + (a1 - a0) * i / n), R(a0 + (a1 - a0) * (i + 1) / n)
            p = lambda r, y, w: (cx + r * math.sin(w), y0 + y, cz + r * math.cos(w))
            u0, u1 = o + i * br, o + (i + 1) * br
            if ra < 1e-6:
                b.flaeche([p(0, ya, w0), p(rb, yb, w1), p(rb, yb, w0)][::-1], mat, [((u0 + u1) / 2, t), (u1, t + l), (u0, t + l)][::-1])
            elif rb < 1e-6:
                b.flaeche([p(ra, ya, w0), p(ra, ya, w1), p(0, yb, w0)], mat, [(u0, t), (u1, t), ((u0 + u1) / 2, t + l)])
            else:
                b.viereck(p(ra, ya, w0), p(ra, ya, w1), p(rb, yb, w1), p(rb, yb, w0), mat, [(u0, t), (u1, t), (u1, t + l), (u0, t + l)])
        t += l


def laterne(b, x, y, z, r=.19, mat='laterne_r', kappe='gold', n=14, lang=.18, quaste='quaste'):
    """Runde Laterne, hängt mit der Öse bei (x, y, z): Papierkugel auf Rippen, Goldkappen, Quaste"""
    h = r * 1.62
    p = [(r * .42, -h), (r * .72, -h * .90), (r * .94, -h * .70), (r, -h * .5), (r * .94, -h * .30), (r * .72, -h * .10), (r * .42, 0)]
    yk = y - .12
    b.stab((x, y, z), (x, yk + .02, z), .012, 'eisen')
    b.dreh([(r * .42, 0), (r * .42, .035), (.0, .035)], x, z, n // 2, kappe, y0=yk - .035)
    b.dreh([(a, c) for a, c in p], x, z, n, mat, y0=yk - .035)
    b.dreh([(0., -.035), (r * .42, -.035), (r * .42, 0)], x, z, n // 2, kappe, y0=yk - .035 - h)
    if quaste:
        yq = yk - .07 - h
        b.dreh([(.0, -lang), (.034, -lang), (.024, -.06), (.012, 0), (0, 0)], x, z, 6, quaste, y0=yq)


def langblatt(b, cx, y0, cz, w, lang, breit, kipp, mat, key):
    dx, dz, p = math.sin(w), math.cos(w), []
    for i in range(4):
        t = i / 3
        r, h = lang * kipp * t ** 1.5, lang * (t - .62 * kipp * t ** 2.4)
        br = breit * (.30, 1., .85, .05)[i] / 2
        p.append(((cx + dx * r - dz * br, y0 + h, cz + dz * r + dx * br), (cx + dx * r + dz * br, y0 + h, cz + dz * r - dx * br)))
    for i in range(3):
        beid(b, [p[i][1], p[i][0], p[i + 1][0], p[i + 1][1]], mat, '%s%d' % (key, i))


def strauch(b, cx, cy, cz, r, n, mat, seed, hoch=1., kern='blatt_d'):
    """Runder Topfstrauch aus vielen einzelnen Blattbüscheln um einen dunklen Kern"""
    rnd = random.Random(seed)
    b.dreh([(.0, cy - r * .62 * hoch), (r * .62, cy - r * .2 * hoch), (r * .62, cy + r * .3 * hoch), (.0, cy + r * .66 * hoch)], cx, cz, 6, kern)
    for i in range(n):
        h, w = 1 - 2 * (i + .5) / n * .86, i * 2.39996
        s = math.sqrt(1 - h * h)
        d = np.array([s * math.sin(w), h, s * math.cos(w)])
        m_ = np.array([cx, cy, cz]) + d * np.array([1, hoch, 1]) * r * rnd.uniform(.72, 1.)
        nrm = d + np.array([rnd.uniform(-.7, .7), rnd.uniform(-.2, .8), rnd.uniform(-.7, .7)])
        nrm /= np.linalg.norm(nrm)
        t1 = np.cross(nrm, (0, 1, 0) if abs(nrm[1]) < .9 else (1, 0, 0))
        t1 /= np.linalg.norm(t1)
        t2, dw = np.cross(nrm, t1), rnd.uniform(0, 6.28)
        u, v = t1 * math.cos(dw) + t2 * math.sin(dw), t2 * math.cos(dw) - t1 * math.sin(dw)
        l, br = r * .30, r * .14
        beid(b, [tuple(m_ - v * l), tuple(m_ + u * br - v * l * .1), tuple(m_ + v * l), tuple(m_ - u * br - v * l * .1)], mat, 'lb%d' % round(r * 100))


def klima(b, x, y, z0=0., w=.80, h=.56, t=.28, gestell=True):
    """Außengerät einer Klimaanlage auf zwei Winkeln: heller Kasten, Lüftergitter mit Ring und Nabe, Kältemittelleitung"""
    zb = z0 + (.07 if gestell else 0)
    b.quader(x - w / 2, y, zb, x + w / 2, y + h, zb + t, 'klima', ohne='h')
    cx, cy, r, zf = x - w * .13, y + h / 2, h * .41, zb + t
    scheibe(b, cx, cy, r, zf + .006, 'luefter', 18, 'luefter')
    scheibe(b, cx, cy, .055, zf + .012, 'klima', 10, 'nabe')
    for i in range(4):
        vorn(b, x + w * .32, y + h * (.2 + i * .16), x + w * .45, y + h * (.24 + i * .16), zf + .006, 'luefter', 'schlitz')
    b.quader(x + w * .5, y + .06, zb + .05, x + w * .5 + .035, y + .14, zb + .16, 'klima', ohne='hl')
    if gestell:
        for s in (-1, 1):
            b.quader(x + s * w * .36 - .015, y - .035, z0, x + s * w * .36 + .015, y, zb + t, 'eisen', ohne='h')


def hocker(b, x, z, mat, h=.42, w=.30):
    """Stapelhocker aus Kunststoff oder Holz: Sitz, vier schräge Beine, Zarge"""
    r = w / 2
    b.quader(x - r, h - .035, z - r, x + r, h, z + r, mat, ohne='u')
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.stab((x + sx * r * 1.05, 0, z + sz * r * 1.05), (x + sx * r * .82, h - .03, z + sz * r * .82), .034, mat)
    qk(b, x - r * .86, h * .42, z + r * .86, x + r * .86, h * .42 + .035, z + r * .92, mat, 'lr', 'hz')
    for s in (-1, 1):
        seite(b, x + s * r * .92, h * .42, h * .42 + .035, z - r * .86, z + r * .86, mat, s, 'hzs')


def schirmstaender(b, x, z):
    """Blecheimer mit drei zusammengerollten Regenschirmen"""
    b.dreh([(.095, 0), (.115, .42), (.10, .42), (.085, .05), (0, .05)], x, z, 8, 'metall')
    for dx, dz, m, h in ((-.045, .02, 'schirm_s', .02), (.045, .03, 'schirm_r', -.03), (.0, -.045, 'schirm_g', .05)):
        b.dreh([(.012, .08), (.036, .34), (.040, .56), (.016, .68), (.010, .86)], x + dx, z + dz, 5, m, y0=h)
        b.stab((x + dx, .85 + h, z + dz), (x + dx, .87 + h, z + dz + .07), .02, 'schirm_s')


def alltag(laeden, tueren=(), anteil=.16, bank=('hocker_r', 'hocker_b'), klima_seite=.35, zaehler=None):
    """Was vor und an den Häusern lebt, sparsam: Hocker und Schirmständer vor Läden und Türen, Außengeräte an den Seiten- und Hofwänden, Stromzähler"""
    for n, f in (('hocker_r', (.40, .035, .028)), ('hocker_b', (.045, .14, .34)), ('hocker_h', (.20, .115, .06)), ('schirm_s', (.022, .026, .040)), ('schirm_r', (.28, .03, .035)), ('schirm_g', (.05, .16, .12))):
        if n in bank or n.startswith('schirm'):
            K.farbton(n, f, rau=.45 if n != 'hocker_h' else .7, schmutz=.4, var=.08, dichte=.6)
    b = K.teil('anbau_hocker', 'anbau', platz='mitte', an=list(laeden) + list(tueren), hoehe=0, anteil=anteil, wort=0)
    hocker(b, -1.02, .44, bank[0])
    hocker(b, -.60, .56, bank[-1])
    b = K.teil('anbau_schirme', 'anbau', platz='mitte', an=list(laeden), hoehe=0, anteil=anteil * .8, wort=0)
    schirmstaender(b, 1.08, .36)
    if klima_seite:
        b = K.teil('anbau_klima_seite', 'anbau', platz='grenze', hoehe=1.9, anteil=klima_seite, geschosse='alle', vorn=-1, wort=0)
        klima(b, 0, 0)
        b.stab((-.44, .20, .03), (-.44, -1.1, .03), .035, 'metall')
    if zaehler:
        b = K.teil('anbau_zaehler', 'anbau', platz='grenze', hoehe=1.30, anteil=zaehler, geschosse='eg', wort=0)
        b.quader(-.17, 0, 0, .17, .46, .14, 'metall', ohne='h')
        b.quader(-.10, .22, .14, .10, .38, .146, 'luefter', ohne='h')
        b.stab((-.08, .46, .03), (-.08, .98, .03), .028, 'metall')
        b.stab((.06, .46, .03), (.06, .98, .03), .018, 'eisen')


def duennstab(b, p, q, d, mat):
    """Dünner Gitterstab mit zwei statt acht Dreiecken je Seite: senkrecht und waagerecht als Kante zur Straße, in die Tiefe als Blatt mit zwei Seiten. Hinten ist nichts, das sieht niemand"""
    (xa, ya, za), (xb, yb, zb), h = p, q, d / 2
    if abs(zb - za) > max(abs(xb - xa), abs(yb - ya)):
        if za > zb:
            (xa, ya, za), (xb, yb, zb) = (xb, yb, zb), (xa, ya, za)
        for s in (-1, 1):
            r = [(xa + s * .001, ya - h, za), (xa + s * .001, ya - h, zb), (xa + s * .001, ya + h, zb), (xa + s * .001, ya + h, za)]
            Q(b, r if s < 0 else r[::-1], mat)
        return
    l = math.hypot(xb - xa, yb - ya)
    nx, ny = -(yb - ya) / l * h, (xb - xa) / l * h          # quer zum Stab in der Gitterebene
    if xb < xa or (xb == xa and yb < ya):
        (xa, ya, za), (xb, yb, zb), nx, ny = (xb, yb, zb), (xa, ya, za), -nx, -ny
    Q(b, [(xa - nx, ya - ny, za - h), (xb - nx, yb - ny, zb - h), (xb, yb, zb + h), (xa, ya, za + h)], mat)
    Q(b, [(xa, ya, za + h), (xb, yb, zb + h), (xb + nx, yb + ny, zb - h), (xa + nx, ya + ny, za - h)], mat)


def seitstab(b, x, y0, y1, z, d, mat):
    """Senkrechter Stab in der Seitenwand eines Gitterkorbs: ein Blatt mit zwei Seiten"""
    for s in (-1, 1):
        r = [(x + s * .001, y0, z - d / 2), (x + s * .001, y0, z + d / 2), (x + s * .001, y1, z + d / 2), (x + s * .001, y1, z - d / 2)]
        Q(b, r if s < 0 else r[::-1], mat)


def kaefig(b, x0, x1, y0, y1, t, mat, nx=8, d=.014, mitte=(.5,), seiten=2, dach=None):
    """Vorgebautes Fenstergitter: Stäbe vorn und seitlich, Rahmen, der an die Wand zurückläuft; dach: schräges Blech darüber"""
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        duennstab(b, (x, y0, t), (x, y1, t), d, mat)
    for y in [y0, y1] + [y0 + (y1 - y0) * f for f in mitte]:
        duennstab(b, (x0, y, t + d), (x1, y, t + d), d * 1.3, mat)
        for x in (x0, x1):
            duennstab(b, (x, y, 0), (x, y, t), d * 1.3, mat)
    for i in range(seiten):
        z = t * (i + 1) / (seiten + 1)
        for x in (x0, x1):
            seitstab(b, x, y0, y1, z, d, mat)
    if dach:
        blechdach(b, x0 - .08, x1 + .08, y1 + .02, t + .10, dach)


def blechdach(b, x0, x1, y, t, mat, fall=.16, stuetz=True):
    """Kleines Vordach aus Wellblech oder Kunststoff, mit Unterseite, Stirn und Wangen"""
    Q(b, [(x0, y, t), (x1, y, t), (x1, y + fall, 0), (x0, y + fall, 0)], mat, 'bldach')
    Q(b, [(x1, y - .012, t), (x0, y - .012, t), (x0, y + fall - .012, 0), (x1, y + fall - .012, 0)], mat, 'bldachu')
    vorn(b, x0, y - .045, x1, y + .003, t + .002, mat, 'blstirn')
    for x, s in ((x0, -1), (x1, 1)):
        p = [(x, y - .012, t), (x, y + fall - .012, 0), (x, y + fall, 0), (x, y, t)]
        Q(b, p if s > 0 else p[::-1], mat, 'blwange%d' % s)
    if stuetz:
        for x in (x0 + .12, x1 - .12):
            b.stab((x, y - .02, .02), (x, y - .02, t), .018, 'eisen')


def markise(b, x0, x1, yo, ze, mat, fall=.42, volant=.16, feld=None):
    """Stoffmarkise: an der Wand fest, schräge Bahn mit Rückseite, Seitenwangen, Volant; feld: Aufdruck auf dem Volant"""
    ye = yo - fall
    Q(b, [(x0, ye, ze), (x1, ye, ze), (x1, yo, 0), (x0, yo, 0)], mat, 'mk')
    Q(b, [(x1, ye - .012, ze - .01), (x0, ye - .012, ze - .01), (x0, yo - .014, 0), (x1, yo - .014, 0)], mat, 'mku')
    for x, s in ((x0, -1), (x1, 1)):
        p = [(x, ye - volant, ze), (x, ye - volant, ze - .02), (x, yo - .014, 0), (x, yo, 0), (x, ye, ze)]
        Q(b, p if s > 0 else p[::-1], mat, 'mkw%d' % s)
    vorn(b, x0, ye - volant, x1, ye, ze, druck(feld, 'x', x0, x1, ye - volant, ye, rau=.85, tex='Fabric062', breite=.4, falten=.12) if feld else mat, 'mkv')
    Q(b, [(x1, ye - volant, ze - .012), (x0, ye - volant, ze - .012), (x0, ye - .012, ze - .012), (x1, ye - .012, ze - .012)], mat, 'mkvr')


# ====================================================================== Schluss: ordnen, backen, Vorschau
def vorschau(pfad, reihen, wand=(.4, .4, .4), akzent=(.2, .05, .04), feld=3., eg=3.2, og=3., breite=1500, hoehe=760, krone=None, blick=0.):
    """Reihen von Teilen auf glatter Wand, mit den rohen Materialien gerendert (kein Backen nötig). Zahlen in einer Reihe sind Lücken; dazu Sockel, Traufe und Läufe"""
    sc = K.sc
    namen = {b.name: b for b in K.teile}
    alt = []
    for m in K.mats.values():         # die Glasmaske steht im Leuchten; für die Vorschau aus
        m['mat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
    for n, m in K.mats.items():       # Haus- und Akzentfarbe kurz einmischen
        if not m['tint']:
            continue
        nt = m['mat'].node_tree
        b = nt.nodes['Principled BSDF'].inputs['Base Color']
        von = b.links[0].from_socket if b.links else None
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type, mx.blend_type, mx.inputs[0].default_value = 'RGBA', 'MULTIPLY', 1.
        mx.inputs[7].default_value = (*(wand if m['tint'] == 'wand' else akzent), 1)
        if von:
            nt.links.new(von, mx.inputs[6])
        else:
            mx.inputs[6].default_value = b.default_value
        nt.links.new(mx.outputs[2], b)
        alt.append((nt, mx, von, b))
    obs = []
    putz = bpy.data.materials.new('vwand')
    putz.use_nodes = True
    putz.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*wand, 1)
    putz.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9

    def stell(b, x, y, z=0., sx=1., sy=1.):
        o = K._objekt(b, 0)
        o.location, o.scale = (x, -z, y), (sx, 1, sy)
        obs.append(o)

    def loch_wand(x, y, w, h, loch):
        bm = bmesh.new()
        vs = [bm.verts.new((x + a, 0, y + c)) for a, c in ((0, 0), (w, 0), (w, h), (0, h))]
        if loch:
            ls = [bm.verts.new((x + w / 2 + p, 0, y + q)) for p, q in loch]
            for j in range(4):
                bm.edges.new((vs[j], vs[(j + 1) % 4]))
            for j in range(len(ls)):
                bm.edges.new((ls[j], ls[(j + 1) % len(ls)]))
            bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in ls for v in f.verts)], context='FACES_ONLY')
        else:
            bm.faces.new(vs)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new('vw')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(putz)
        o = bpy.data.objects.new('vw', me)
        sc.collection.objects.link(o)
        obs.append(o)
    y, B = 0., len(reihen[0]) * feld
    for g, reihe in enumerate(reihen):
        h = eg if g == 0 else og
        for i, e in enumerate(reihe):
            haupt, *zus = e.split('+') if e else (None,)
            b = namen.get(haupt)
            if b and b.meta.get('voll'):
                k0, k1 = b.grenzen()
                stell(b, (i + .5) * feld, y, 0, feld / b.meta.get('breite', feld), h / max(l[1] for l in b.meta['loch']))
                continue
            s = b.meta.get('sitz', 0) if b else 0
            loch_wand(i * feld, y, feld, h, [(p, q + s) for p, q in b.meta['loch']] if b and b.meta.get('loch') else None)
            if b:
                stell(b, (i + .5) * feld, y + s)
            for z_ in zus:
                q = namen[z_]
                stell(q, (i + (.5 if q.meta.get('platz') in ('mitte', 'fenster') else .0)) * feld, y + q.meta.get('hoehe', 0) + (s if q.meta.get('platz') == 'fenster' else 0))
        y += h
    if krone:
        q = namen[krone]
        stell(q, 0, y, 0, B / q.meta['breite'], B / q.meta['breite'])
        y += 1.4
    for b in K.teile:
        if krone and b.rolle in ('sims', 'lauf'):
            continue
        yy = {'sims': y, 'sockel': 0, 'lauf': eg, 'band': eg}.get(b.rolle)
        if yy is None or b.meta.get('vv') == 0 or (b.rolle == 'lauf' and len(reihen) < 2):
            continue
        w = b.meta.get('breite', 2.)
        n = max(1, round(B / w))
        for i in range(n):
            unten = namen.get((reihen[0][min(len(reihen[0]) - 1, int((i + .5) * B / n / feld))] or '').split('+')[0]) if b.rolle == 'sockel' else None
            if unten and unten.meta.get('boden'):          # wie zur Laufzeit: vor Türen und Läden kein Sockel
                continue
            stell(b, i * B / n, yy, 0, B / (n * w))
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in ((-30, 0, 0), (B + 30, 0, 0), (B + 30, -60, 0), (-30, -60, 0))][::-1])
    me = bpy.data.meshes.new('boden')
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new('bodenmat')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.28, .27, .25, 1)
    me.materials.append(gm)
    o = bpy.data.objects.new('boden', me)
    sc.collection.objects.link(o)
    obs.append(o)
    w = sc.world
    w.use_nodes = True
    nt = w.node_tree
    if 'Sky' not in nt.nodes:
        sky = nt.nodes.new('ShaderNodeTexSky')
        sky.name, sky.sky_type, sky.sun_elevation, sky.sun_rotation, sky.sun_intensity = 'Sky', 'NISHITA', R(46), R(212), .35
        nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0])
        nt.nodes['Background'].inputs[1].default_value = .22
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    obs.append(cam)
    f = max(B / 1.02, (y + 1.) * breite / hoehe / 1.1)
    cam.data.lens = 34
    cam.location = (B * (.5 - blick), -f * .98, 1.75)
    ziel = (B * .5, 0, y * .5 + .1)
    d = np.array(ziel) - np.array(cam.location)
    cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = breite, hoehe
    sc.cycles.samples, sc.cycles.use_denoising = 40, True
    sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', -1.1
    sc.render.filepath, sc.render.image_settings.file_format = pfad, 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Vorschau:', pfad)
    for o in obs:
        bpy.data.objects.remove(o)
    for nt, mx, von, b in alt:
        nt.nodes.remove(mx)
        if von:
            nt.links.new(von, b)
    sc.view_settings.exposure = 0
    for m in K.mats.values():
        m['mat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1


def fernbild(grund, akzent, tief):
    """Fernbild wie jh.fern_hell aufhellen und den Akzentton fest einmalen. Unterschied: Wand ist, wo der MITTLERE Wert der Maske in 5 x 5 Punkten bei 0,5 liegt. Der strengere Vergleich
    dort hält gefliese Brüstungen und Pfeiler für Akzent, weil die Fugen die verlustbehaftete Maske verrauschen: in der Ferne standen dann fleckige helle Streifen auf den Balkonen"""
    pc, pf = (os.path.join(K.aus, K.name + s) for s in ('_fc.webp', '_form.webp'))
    c, form = lade(pc), lade(pf, None, True).copy()
    ao, b = form[:, :, 0], form[:, :, 2]
    l = von_srgb(c[:, :, :3]) / (.45 + .55 * ao)[:, :, None] * (grund + (1 - grund) * ao ** tief)[:, :, None]
    mitte = np.median(np.stack([np.roll(b, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3)]), 0)
    wand = np.abs(mitte - .5) <= .12
    holz = ~wand & (b > .05)
    m = np.where(holz, np.clip(b * 1.08, 0, 1), 0)
    l = l * (1 - m[:, :, None] + m[:, :, None] * np.mean([jh.lin(h) for h in akzent], 0)[None, None, :])
    form[:, :, 2] = np.where(wand, .5, 0)
    a = c[:, :, 3].copy() if c.shape[2] > 3 else np.ones(ao.shape, np.float32)
    n = a.shape[0]
    for t in K.teile:          # Kabel sind im Fernbild dünner als ein Punkt: ganz weglassen statt eine gestrichelte Linie zeigen
        if t.name.startswith('lauf_kabel') and hasattr(t, 'flach'):
            u0, v0, u1, v1 = (round(q * n) for q in t.flach)
            a[max(0, v0 - 2):v1 + 2, max(0, u0 - 2):u1 + 2] = 0
    c = np.concatenate([nach_srgb(np.clip(l, 0, 1)), a[:, :, None]], 2)
    schreibe(pf, form[:, :, :3], 90)
    schreibe(os.path.join(K.aus, K.name + '_form_k.webp'), maske_halb(form[:, :, :3]), 100)
    schreibe(pc, c, 90)
    schreibe(os.path.join(K.aus, K.name + '_fc_k.webp'), halb(c), 88)


def schluss(akzent, ansichten=(), png=None, tief=1.2, grund=.72):
    """ansichten: Listen von Argumenten für vorschau(). OSTASIEN_ROH=1: nur Vorschau, nicht backen"""
    # an der Grenze zweier Häuser können zwei Hängeschilder auf dieselbe Stelle fallen: jedes sitzt darum ein, zwei Fingerbreit anders, dann flimmert nichts
    for i, b in enumerate(b for b in K.teile if b.name.startswith('anbau_ausleger')):
        d = ((i * 5) % 11 - 5) * .013
        b.v = [(q[0] + d, *q[1:]) for q in b.v]
    if png:
        if os.environ.get('OSTASIEN_REIHE'):          # nur eine bestimmte Reihe ansehen: Teile mit Komma, Geschosse mit |
            ansichten = [([r.split(',') for r in os.environ['OSTASIEN_REIHE'].split('|')], ansichten[0][1])]
        for i, (reihen, kw) in enumerate(ansichten):
            vorschau(png.replace('.png', '-%d.png' % i), reihen, **kw)
    if os.environ.get('OSTASIEN_ROH'):
        for r in ('eg', 'og', 'sims', 'anbau', 'lauf', 'krone', 'dach', 'arkade'):
            l = [b for b in K.teile if b.rolle == r]
            if l:
                print('Satz', r, ' '.join('%s:%d' % (b.name, sum(len(f[0]) - 2 for f in b.f)) for b in l))
        print('Satz gesamt %d Teile, %d Dreiecke' % (len(K.teile), sum(len(f[0]) - 2 for b in K.teile for f in b.f)))
        jh.ordne(K)
        jh.bilanz(K)
        return
    jh.ordne(K)
    jh.bilanz(K)
    K.fertig(None)
    fernbild(grund, akzent, tief)
    for f in os.listdir(K.aus):
        if f.startswith('_roh_'):
            os.remove(os.path.join(K.aus, f))
