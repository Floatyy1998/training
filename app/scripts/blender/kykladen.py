# Bausatz Griechenland und Zypern. Drei Backläufe, daraus fünf Spielarten (je eine JSON; die Spielarten eines Laufs teilen sich Modell und Bilder über "glb"):
#   Lauf "insel":  kykladen              Gassen auf Santorin, Mykonos, Paros: gekalkte Würfel mit weichen, runden Kanten und dicken, unebenen Mauern,
#                                        kleine Fenster, blaues Holz, Außentreppen, niedrige runde Brüstung, Bougainvillea, weiß gemalte Fugen am Mauerfuß
#                  kykladen_stein        Steindörfer der Mani, Kretas Berge, Peloponnes, Troodos: Bruchstein mit Eckquadern, Hausteingewände, alte Ziegeldächer
#                  kykladen_pelion       Pilion, Sagori, Metsovo: dasselbe unter grauen Steinplatten, oben der hölzerne Erker (Sachnisi)
#   Lauf "stadt":  kykladen_stadt        Athen und jede griechische Stadt: Polykatoikia mit umlaufenden Balkonen, Markisen, Rollläden, Solarboilern, Läden im Erdgeschoss
#   Lauf "neo":    kykladen_neoklassisch Nafplio, Plaka, Ermoupoli: Putz in Ocker, Rosa, Creme, Marmorgewände, Eisenbalkone, Ziegeldach mit Stirnziegeln
# Aufruf: blender -b --factory-startup -P kykladen.py -- <Texturensammlung> <Ausgabeordner>
# RAMPE_LAUF=insel|stadt|neo: nur diese Läufe (Vorgabe: alle, mit Komma getrennt). RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern, RAMPE_NUR=name,name: nur diese Teile,
# RAMPE_PROBE=2: nur Flächen und Dreiecke drucken. RAMPE_REGELN=1: nur die JSON der Spielarten neu schreiben (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden)
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

_profil = rampe.Bau.profil


def profil(self, prof, x0, x1, mat, enden=False):
    """Wie rampe.profil, aber mit richtig herum liegenden Endkappen: dort zeigen sie nach innen, Fensterbänke und Gesimse sehen am Ende dann offen und schwarz aus"""
    _profil(self, prof, x0, x1, mat)
    if enden:
        self.flaeche([(x0, y, z) for z, y in prof], mat); self.flaeche([(x1, y, z) for z, y in reversed(prof)], mat)


rampe.Bau.profil = profil

R = math.radians
a = argumente()
LAUF = os.environ.get('RAMPE_LAUF', 'insel,stadt,neo').split(',')
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))
WORTE = ['ΦΟΥΡΝΟΣ', 'ΚΑΦΕΝΕΙΟ', 'ΤΑΒΕΡΝΑ', 'ΠΑΝΤΟΠΩΛΕΙΟ', 'ΦΑΡΜΑΚΕΙΟ', 'ΒΙΒΛΙΟΠΩΛΕΙΟ', 'ΕΝΟΙΚΙΑΖΕΤΑΙ', 'ΚΕΡΑΜΙΚΑ']   # Bäcker, Kaffeehaus, Taverne, Krämer, Apotheke, Buchladen, "zu vermieten", Keramik: allgemeine Wörter
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'kykladen_schrift.png')
K = BILD = None


# ====================================================================== Schrift, Materialien
def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    f = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansMath-Regular.woff2'))   # enthält die griechischen Großbuchstaben; Inter liegt nur als Schnitt mit überlappenden Umrissen bei, die Blender zerreißt
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = f; c.size = 1; c.space_character = 1.14; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.3 / max(max(xs) - min(xs), .01), .74 / max(max(ys) - min(ys), .01))
        for k in range(8):                                                  # fett durch versetzte Abzüge: Blenders eigener Versatz verschluckt den Bauch des Beta
            q = o if k == 0 else o.copy(); f_ = .022
            if k: sc.collection.objects.link(q)
            q.scale = (s, s, s); q.location = (-(min(xs) + max(xs)) / 2 * s + f_ * math.cos(k * math.pi / 4), i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s + f_ * math.sin(k * math.pi / 4), k * .001)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(8, n); cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 128 * n; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


STAUB, SCHLIERE = (.30, .27, .22), (.40, .37, .32)   # heller Kalkstaub; blasser Schmutz auf Weiß (dunkler sähe es verwahrlost aus, gekalkt wird jedes Frühjahr)


def grund():
    """Materialien, die beide Läufe brauchen"""
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.4, abrieb=.4, dichte=.85)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.115, schmutz=.45, abrieb=.45, dichte=.9)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.048, schmutz=.45, abrieb=.4)
    K.glas('glas', vorhang=.45)
    K.eisen('eisen', rost=.25)
    K.farbton('dunkel', (.014, .013, .012), rau=.9, schmutz=0, var=0, dichte=.2)
    K.foto('ton', 'Clay002', 1.2, hell=.24, farbe=(1.35, .78, .52), schmutz=.5, var=.2, streifen=.3, relief=.4, kante=.004, dreck=(.14, .10, .07), dichte=.6)
    K.glas('solar', vorhang=0, farbe=(.012, .018, .034), dichte=.4)
    K.glas('glasd', vorhang=0, farbe=(.020, .025, .027), dichte=.4)                 # Ladentür: dahinter Dunkel statt Gardine
    K.farbton('russ', (.075, .062, .052), rau=.95, schmutz=.3, var=.3, dichte=.45)
    K.farbton('innen', (.42, .38, .32), rau=.9, schmutz=.3, var=.12, dichte=.3)
    K.farbton('regal', (.27, .16, .085), rau=.6, schmutz=.4, var=.2, dichte=.45)
    for n, c in (('brot', (.42, .20, .065)), ('rot', (.42, .045, .03)), ('gelb', (.68, .44, .09)), ('gruen', (.09, .23, .06)), ('blau', (.04, .13, .36)), ('weiss', (.74, .72, .67)), ('braun', (.15, .06, .025))):
        K.farbton('w_' + n, c, rau=.45, schmutz=.3, var=.25, dichte=.4)
    pflanze('obst', ((.78, .24, .02), (.62, .035, .02)), (.30, .42, .05), .52, 14.)
    buecher('buecher')
    K.farbton('blank', (.62, .64, .66), rau=.28, schmutz=.35, var=.06, dichte=.5)
    pflanze('laub', ((.022, .065, .012), (.115, .21, .045)), None)
    pflanze('bluete', ((.36, .012, .15), (.80, .10, .40)), (.05, .13, .025), .50)


def pflanze(name, farben, dazwischen, anteil=.62, mass=26.):
    """Laub oder Hochblätter: Zellen von Blattgröße, jede in eigenem Ton, dazwischen dunkle Lücken; so liest sich auch eine grobe Kugel als Busch"""
    k = K._neu(name, None, .85)
    v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = mass
    d = k.rauschen(9, 2, versatz=1.4); k.setze(v.inputs['Vector'], k.vek(k.plus(k.x, k.mal(d, .06)), k.plus(k.y, k.mal(d, .05)), k.z))
    ton, rand = k.grau(v.outputs['Color']), k.spanne(v.outputs['Distance'], .30, .66, 1, 0, weich=True)
    c = k.mix(k.spanne(ton, .12, .88), *farben)
    if dazwischen:
        c = k.mix(k.spanne(k.plus(k.mal(ton, .22), k.rauschen(5, 3, versatz=7.3)), anteil + .10, anteil + .14), c, dazwischen)
    c = k.farbmal(c, k.vek(*[k.mal(k.spanne(k.rauschen(4, 2, versatz=5.1), .25, .75, .74, 1.2), k.spanne(rand, 0, 1, .20, 1.))] * 3))
    k.fertig(c, .72, k.relief(rand, 1., .025))


def schild(name, zeile, x0, y0, w, h, grund_, schrift, dichte=1.15, tint=None):
    """Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil (8:1)"""
    k = K._neu(name, tint, dichte)
    u, v = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = BILD
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile), len(WORTE)), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    c = k.farbmal(k.mix(m, grund_, schrift), k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .84, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, .5, .45, .06, .3, 0, STAUB, .003, 0, None)
    k.fertig(c, r, nrm)


def buecher(name):
    """Buchrücken an Buchrücken, jeder in seiner Farbe, mit hellem Titelfeld"""
    k = K._neu(name, None, .8)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); s = k.math('DIVIDE', k.x, .042)
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', s), 3., 0.))
    f = k.math('FRACT', s); t = k.math('FRACT', k.math('DIVIDE', k.y, .31))
    c = k.farbmal(k.mix(.55, w.outputs['Color'], (.34, .20, .11)), k.vek(*[k.mal(k.spanne(f, 0, .16, .15, .62), k.spanne(f, 1., .88, .3, 1.))] * 3))
    c = k.mix(k.mal(k.mal(k.spanne(t, .56, .58), k.spanne(t, .72, .70)), .55), c, (.62, .52, .34))
    k.fertig(c, .6, None)


def tuerfelder(name, felder, hell=.72, dichte=.95):
    """Gestrichene Haustür mit erhabenen Füllungen: die Felder sind gerechnet, das Türblatt bleibt eine Fläche"""
    k = K._neu(name, 'akzent', dichte)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.045, -.012, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .004)), .0, .011, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .4)] * 3))
    c, r, nrm = K._altern(k, c, .5, .45, .07, .2, 0, STAUB, .003, .35, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .012), k.mal(rille, -.007)), 1., 1., nrm))


# ====================================================================== Bauhilfen
def RE(b, x0, y0, x1, y1, z, mat):
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten, Mantel in einem Stück abgewickelt"""
    p, q = np.array(p, float), np.array(q, float)
    l = float(np.linalg.norm(q - p)); ax = (q - p) / l
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])
    return [p + r for r in ring], [q + r for r in ring]


def walze(b, p, q, d, mat, n=8):
    """Liegende oder stehende Walze mit Deckeln (Boiler, Tank)"""
    u, o = stange(b, p, q, d, mat, n)
    b.flaeche([tuple(x) for x in reversed(u)], mat); b.flaeche([tuple(x) for x in o], mat)


def laden(b, x0, x1, y0, y1, z0=.03):
    """Ein Flügel eines Lamellenladens, flach vor der Wand"""
    d, r = .034, .055
    b.quader(x0, y0, z0, x1, y1, z0 + d, 'lack', ohne='hv')
    o = b._insel()
    def q(xa, xb, ya, yb, mat):
        b.viereck((xa, ya, z0 + d), (xb, ya, z0 + d), (xb, yb, z0 + d), (xa, yb, z0 + d), mat, [(o + xa - x0, ya - y0), (o + xb - x0, ya - y0), (o + xb - x0, yb - y0), (o + xa - x0, yb - y0)])
    m = y0 + (y1 - y0) * .46
    ys = (y0, y0 + r * 1.3, m - r * .6, m + r * .6, y1 - r, y1)
    for i in range(5):
        q(x0, x0 + r, ys[i], ys[i + 1], 'lack'); q(x1 - r, x1, ys[i], ys[i + 1], 'lack'); q(x0 + r, x1 - r, ys[i], ys[i + 1], 'lamellen' if i % 2 else 'lack')


def brettladen(b, x0, x1, y0, y1, z0=.03):
    """Ein Flügel aus senkrechten Brettern mit zwei Querleisten"""
    b.quader(x0, y0, z0, x1, y1, z0 + .03, 'bretter', ohne='h')
    for t in (.17, .83):
        y = y0 + (y1 - y0) * t
        b.quader(x0 + .02, y - .04, z0 + .03, x1 - .02, y + .04, z0 + .052, 'lack', ohne='hlr')


def gewaende(b, L, prof, mat):
    """Einfassung einer Tür: links, oben, rechts, unten offen"""
    b.zug(prof, L[1:] + L[:1], mat, zu=False)


def rechteck(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def scheibe_im_rahmen(b, x0, y0, x1, y1, z, rb=.05, tief=.012, vor=.022, glas='glas', rahmen='lack', nx=1, ny=1, sb=.024):
    """Verglaste Füllung: Rahmen ringsum, darin Glas und Sprossen. Das Glas liegt 2 mm vor z: dahinter steht oft ein durchgehendes Türblatt, das es sonst verdeckt"""
    b.zug([(rb, z), (rb, z + vor), (0, z + vor), (0, z - tief)], rechteck(x0, y0, x1, y1), rahmen)
    RE(b, x0, y0, x1, y1, z + .002, glas)
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx; RE(b, x - sb / 2, y0, x + sb / 2, y1, z + .008, rahmen)
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j / ny; RE(b, x0, y - sb / 2, x1, y + sb / 2, z + .008, rahmen)


def zufallsvek(rz):
    while True:
        v = np.array([rz.uniform(-1, 1) for _ in range(3)])
        l = np.linalg.norm(v)
        if .1 < l < 1:
            return v / l


def laubwolke(b, ballen, n, gross, mats, saat, kern='laub', zmin=.015):
    """Kletterpflanze oder Busch: dunkler Kern aus groben Ballen, darum viele kleine Blattvierecke, die nach außen schauen. ballen: [(x, y, z, rx, ry, rz)]"""
    n, gross = int(n * 2.2), gross * .72
    rz = random.Random(saat)
    fl = [(q[3] * q[4] + q[4] * q[5] + q[3] * q[5]) for q in ballen]
    for (cx, cy, cz, ax, ay, az), f in zip(ballen, fl):
        m, s = 4, 7; be = [[1. if i in (0, 4) else rz.uniform(.80, 1.10) for _ in range(7)] for i in range(5)]
        p = lambda i, j: (lambda ax, ay, az: (cx + .74 * ax * math.sin(math.pi * i / m) * math.sin(2 * math.pi * j / s), cy - .74 * ay * math.cos(math.pi * i / m), max(zmin, cz + .74 * az * math.sin(math.pi * i / m) * math.cos(2 * math.pi * j / s))))(ax * be[i][j % 7], ay * be[i][j % 7], az * be[i][j % 7])
        for i in range(m):
            for j in range(s):
                q = [p(i, j), p(i, j + 1), p(i + 1, j + 1), p(i + 1, j)]
                if max(x[2] for x in q) <= zmin + .001:
                    continue
                if i == 0: q = [q[0], q[2], q[3]]
                elif i == m - 1: q = q[:3]
                b.flaeche(q, kern)
        for _ in range(int(n * f / sum(fl) + .5)):
            for _ in range(20):
                d = zufallsvek(rz); r = rz.uniform(.72, 1.02)
                o = np.array((cx, cy, cz)) + d * (ax, ay, az) * r
                if o[2] > zmin + .02:
                    break
            nr = d / (ax, ay, az); nr = nr / np.linalg.norm(nr) + zufallsvek(rz) * .5; nr[2] += .15; nr /= np.linalg.norm(nr)
            t = np.cross(nr, zufallsvek(rz)); t /= np.linalg.norm(t); u = np.cross(nr, t)
            g = gross * rz.uniform(.65, 1.35); w = g * rz.uniform(.55, .8)
            q = [o - t * g / 2, o + u * w / 2 - t * g * .08, o + t * g / 2, o - u * w / 2 + t * g * .06]
            for e in q:
                e[2] = max(e[2], zmin)
            b.flaeche([tuple(e) for e in q], rz.choices([m_[0] for m_ in mats], [m_[1] for m_ in mats])[0])


def rankwand(b, ballen, tief=.30, g=.19, blaetter=90, saat=11, mat='bluete', abb=lambda x, y, z: (x, y, z), blatt=(.08, .15)):
    """Kletterpflanze, die an der Mauer klebt: ein buckliges Relief mit ausgefranstem Umriss (Vereinigung der Ellipsen [(x, y, rx, ry)]), am Rand und davor einzelne Büschel. abb dreht das Relief anderswohin (Laubdach)"""
    rz = random.Random(saat); wo = {}
    x0, x1 = min(q[0] - q[2] for q in ballen), max(q[0] + q[2] for q in ballen); y0, y1 = min(q[1] - q[3] for q in ballen), max(q[1] + q[3] for q in ballen)
    nx, ny = int((x1 - x0) / g) + 1, int((y1 - y0) / g) + 1; lage = lambda i, j: (x0 + (i + (j % 2) * .5) * g, y0 + j * g)
    def tiefe(x, y):
        return max(1 - math.hypot((x - q[0]) / q[2], (y - q[1]) / q[3]) for q in ballen)
    def ecke(i, j):
        if (i, j) not in wo:
            x, y = lage(i, j); t = tiefe(x, y) + rz.uniform(-.10, .10)
            z = .02 if t <= .04 else tief * min(1., .35 + 1.5 * t) * rz.uniform(.68, 1.12)
            wo[i, j] = (x + rz.uniform(-.3, .3) * g, y + rz.uniform(-.3, .3) * g, z)
        return wo[i, j]
    for j in range(ny):
        for i in range(-1, nx + 1):
            d0 = ((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1)); d1 = ((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1), (i, j + 1))
            for dr in (d0 if j % 2 else d1):
                pk = [ecke(*q) for q in dr]
                if sum(q[2] > .021 for q in pk) >= 1 and all(tiefe(*lage(*q)) > -.22 for q in dr):
                    b.flaeche([abb(*q) for q in pk], mat)
    n = 0
    while n < blaetter:
        x, y = rz.uniform(x0, x1), rz.uniform(y0, y1); t = tiefe(x, y)
        if not -.14 < t < .55 or rz.random() < t:
            continue
        n += 1; o = np.array((x, y, (.03 if t < 0 else .03 + .92 * tief * min(1., .35 + 1.4 * t)) + rz.uniform(-.02, .03)))
        nr = np.array((0, .25, 1.)) + zufallsvek(rz) * .8; nr /= np.linalg.norm(nr); u = np.cross(nr, zufallsvek(rz)); u /= np.linalg.norm(u); w = np.cross(nr, u); m_ = rz.uniform(*blatt)
        q = [o - u * m_, o + w * m_ * .7 - u * m_ * .1, o + u * m_, o - w * m_ * .7 + u * m_ * .1]
        for e in q:
            e[2] = max(e[2], .02)
        b.flaeche([abb(*e) for e in q], rz.choices([mat, 'laub'], [3, 1.3])[0])


def topf(b, x, z, r, h, mat, pflanze_=True, saat=1, bluete=.4, y=0., n=7, blatt=16):
    """Blumentopf mit Busch"""
    b.dreh([(r * .72, 0), (r, h * .86), (r * 1.08, h * .88), (r * 1.08, h), (r * .85, h)], x, z, n, mat, y0=y)
    if pflanze_:
        laubwolke(b, [(x, y + h + r * .95, z, r * 1.35, r * 1.3, r * 1.35)], blatt, r * .85, [('laub', 1 - bluete), ('bluete' if bluete else 'laub', bluete or .01)], saat, zmin=.02)


def konsole(b, x, prof, mat, d=.05):
    """Kragstein: Umriss [(z, y), ...] gegen den Uhrzeigersinn von rechts gesehen, d = halbe Dicke"""
    b.flaeche([(x + d, y, z) for z, y in reversed(prof)], mat); b.flaeche([(x - d, y, z) for z, y in prof], mat)
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
        b.viereck((x - d, y0, z0), (x + d, y0, z0), (x + d, y1, z1), (x - d, y1, z1), mat)


def ware3d(b, sorte, x0, x1, y, z, frei, rz):
    """Eine Reihe Ware auf einem Brett von x0 bis x1. y: Oberkante des Bretts, z: Mitte der Reihe, frei: Luft bis zum nächsten Brett"""
    x = x0 + rz.uniform(.01, .06)
    while True:
        zz, m = z + rz.uniform(-.02, .02), None
        if sorte == 'brot':
            if rz.random() < .76:
                r = min(rz.uniform(.075, .125), frei * .5); w = 2.1 * r
                if x + w > x1: return
                b.dreh([(r * .92, 0), (r, r * .5), (r * .55, r * 1.0), (0, r * 1.06)], x + w / 2, zz, 6, 'w_brot', y0=y)
            else:
                w = .20
                if x + w > x1: return
                b.quader(x, y, zz - .09, x + w, y + .15, zz + .09, 'regal', ohne='hu')
                for i in range(4):
                    stange(b, (x + .04 + i * .04, y + .08, zz + .02), (x + .02 + i * .055, y + min(frei * .92, .52) - .03 * (i % 2), zz - .05 + .02 * i), .055, 'w_brot', n=4)
        elif sorte == 'buch':
            w = rz.choice((.168, .21, .294, .336)); h = min(frei * .92, .30) * rz.uniform(.74, 1.)
            if x + w > x1: return
            if rz.random() < .3:                                                                    # ein Band steht mit dem Deckel nach vorn
                w = .16; b.quader(x, y, zz + .01, x + w, y + h, zz + .045, 'w_' + rz.choice(('rot', 'blau', 'gelb', 'gruen', 'weiss')), ohne='hu'); RE(b, x + .03, y + h * .62, x + w - .03, y + h * .80, zz + .047, 'w_weiss')
            else:
                b.quader(x, y, zz - .10, x + w, y + h, zz + .06, 'buecher', ohne='hu')
        elif sorte == 'krug':
            r = min(rz.uniform(.055, .10), frei * .26); w = 2.2 * r; h = min(frei * .94, r * rz.uniform(2.2, 3.6))
            if x + w > x1: return
            b.dreh([(r * .55, 0), (r, h * .45), (r * .40, h * .80), (r * .58, h), (0, h * .94)], x + w / 2, zz, 6, rz.choice(('ton', 'ton', 'w_blau', 'w_weiss')), y0=y)
        elif sorte == 'flasche':
            r = rz.uniform(.036, .046); w = 2.4 * r; h = min(frei * .92, rz.uniform(.24, .32))
            if x + w > x1: return
            b.dreh([(r, 0), (r, h * .58), (r * .34, h * .78), (r * .34, h), (0, h)], x + w / 2, zz, 5, rz.choice(('w_gruen', 'w_braun', 'w_braun', 'w_gelb', 'w_weiss')), y0=y)
        elif sorte == 'dose':
            if rz.random() < .55:
                r = rz.uniform(.045, .075); w = 2.1 * r; h = min(frei * .85, r * rz.uniform(2.2, 3.2))
                if x + w > x1: return
                b.dreh([(r, 0), (r, h), (0, h)], x + w / 2, zz, 6, 'w_' + rz.choice(('rot', 'gelb', 'gruen', 'blau', 'weiss')), y0=y)
            else:
                w = rz.uniform(.10, .19); h = min(frei * .9, rz.uniform(.18, .32))
                if x + w > x1: return
                m = rz.choice(('rot', 'gelb', 'blau', 'gruen', 'weiss')); b.quader(x, y, zz - .07, x + w, y + h, zz + .06, 'w_' + m, ohne='hu'); RE(b, x + .015, y + h * .45, x + w - .015, y + h * .75, zz + .062, 'w_weiss' if m != 'weiss' else 'w_rot')
        else:                                                                                       # Apotheke: ordentliche Reihen kleiner Schachteln und Flaschen
            w = rz.uniform(.09, .15); h = min(frei * .85, rz.choice((.10, .16, .22)))
            if x + w > x1: return
            m = rz.choice(('weiss', 'weiss', 'gruen', 'blau')); b.quader(x, y, zz - .06, x + w, y + h, zz + .06, 'w_' + m, ohne='hu'); RE(b, x + .012, y + h * .30, x + w - .012, y + h * .55, zz + .062, 'w_gruen' if m == 'weiss' else 'w_weiss')
        x += w + rz.uniform(.012, .05) + (.10 if rz.random() < .12 else 0)


def auslage(b, x0, x1, y0, y1, z, t, sorte, saat, bretter=(0., .62, 1.10), innen='innen'):
    """Schaufenster: Nische hinter dem offenen Rahmen (klares Glas sieht man von der Straße nicht), darin Bretter mit echter Ware; unten vorn, oben zurückgesetzt"""
    rz = random.Random(saat); zt = z - t
    RE(b, x0, y0, x1, y1, zt, innen)
    b.viereck((x0, y0, z), (x0, y0, zt), (x0, y1, zt), (x0, y1, z), innen); b.viereck((x1, y0, zt), (x1, y0, z), (x1, y1, z), (x1, y1, zt), innen)
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y0, zt), (x0, y0, zt), 'regal'); b.viereck((x0, y1, zt), (x1, y1, zt), (x1, y1, z), (x0, y1, z), innen)
    for i, h in enumerate(bretter):
        y = y0 + h; frei = (y0 + bretter[i + 1] if i + 1 < len(bretter) else y1) - y - .04; zv = z - .06 if i == 0 else zt + .30
        if i:
            b.quader(x0, y - .03, zt, x1, y, zv, 'regal', ohne='hlr')
        ware3d(b, sorte, x0 + .02, x1 - .02, y, zv - .13, frei, rz)


def offener_rahmen(b, x0, y0, x1, y1, z, rb, vor, mat, tief=.05):
    """Rahmen eines Schaufensters ohne Scheibe"""
    b.zug([(rb, z - tief), (rb, z + vor), (0, z + vor), (0, z - tief)], rechteck(x0, y0, x1, y1), mat)


def kiste(b, x0, x1, y, z0, z1, h, was='obst'):
    """Steige mit Obst, zur Straße geneigt"""
    b.quader(x0, y, z0, x1, y + h, z1, 'regal', ohne='hu')
    yv, yh = y + h - .01, y + h + .09
    b.viereck((x0 + .02, yv, z1 - .015), (x1 - .02, yv, z1 - .015), (x1 - .02, yh, z0 + .02), (x0 + .02, yh, z0 + .02), was)
    b.flaeche([(x0 + .02, yv, z1 - .015), (x0 + .02, yh, z0 + .02), (x0 + .02, yv, z0 + .02)], was); b.flaeche([(x1 - .02, yv, z1 - .015), (x1 - .02, yv, z0 + .02), (x1 - .02, yh, z0 + .02)], was)


def schlot(b, x, y, r, h, z=0.):
    """Offenes Tonrohr eines Kamins: rußiger Rand, innen schwarz"""
    b.dreh([(r * .88, 0), (r, h * .70)], x, z, 8, 'ton', y0=y); b.dreh([(r, h * .70), (r * 1.06, h), (r * .76, h), (r * .70, h * .62)], x, z, 8, 'russ', y0=y); b.dreh([(r * .72, h * .64), (0, h * .64)], x, z, 8, 'dunkel', y0=y)


def solar(b):
    """Solarboiler, wie er auf fast jedem Dach steht: zwei Kollektoren nach Süden geneigt, darüber der liegende Speicher"""
    n = R(42); c, s, l = math.cos(n), math.sin(n), 1.75
    p = lambda x, t, h: (x, .12 + t * s + h * c, .85 - t * c + h * s)
    for x0, x1 in ((-1.0, -.03), (.03, 1.0)):
        b.viereck(p(x0, 0, .07), p(x1, 0, .07), p(x1, l, .07), p(x0, l, .07), 'blank')
        b.viereck(p(x0 + .04, .04, .073), p(x1 - .04, .04, .073), p(x1 - .04, l - .04, .073), p(x0 + .04, l - .04, .073), 'solar')
        b.viereck(p(x1, 0, 0), p(x0, 0, 0), p(x0, l, 0), p(x1, l, 0), 'dunkel')
        b.viereck(p(x0, 0, 0), p(x1, 0, 0), p(x1, 0, .07), p(x0, 0, .07), 'blank')
        b.viereck(p(x0, 0, 0), p(x0, 0, .07), p(x0, l, .07), p(x0, l, 0), 'blank'); b.viereck(p(x1, 0, .07), p(x1, 0, 0), p(x1, l, 0), p(x1, l, .07), 'blank')
    yo, zo = .12 + l * s + .22, .85 - l * c - .18
    walze(b, (-.86, yo, zo), (.86, yo, zo), .54, 'blank', 9)
    for x in (-.8, .8):
        stange(b, (x, -.1, zo - .1), (x, yo - .2, zo - .1), .045, 'blank'); stange(b, (x, -.05, .85), (x, -.05, zo - .1), .045, 'blank')
    stange(b, (.7, yo - .1, zo + .2), (.7, .5, .55), .035, 'dunkel')


# ====================================================================== Kachelbare Flächen
def beulen(n, staerke, saat=3, k_max=6):
    """Ableitungen einer sanft gewellten, kachelbaren Fläche: die Mauer ist von Hand verputzt, nicht abgezogen"""
    rz = random.Random(saat)
    x, y = np.meshgrid(np.arange(n) / n, np.arange(n) / n)
    dx, dy = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for kx in range(-k_max, k_max + 1):
        for ky in range(0, k_max + 1):
            f = math.hypot(kx, ky)
            if not 1 <= f <= k_max or (ky == 0 and kx < 0):
                continue
            a_, ph = rz.gauss(0, 1) / f ** 1.15, rz.uniform(0, 2 * math.pi)
            s = np.sin(2 * math.pi * (kx * x + ky * y) + ph) * a_
            dx += s * kx; dy += s * ky
    g = math.sqrt(float((dx ** 2 + dy ** 2).mean()))
    return dx / g * staerke, dy / g * staerke


def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, rep=1, beule=0., kontrast=1., grau=False, nstark=1., ao=0., n=1024):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen. rep: Foto so oft nebeneinander; beule: Neigung der gewellten Mauer; kontrast: Farbunterschiede des Fotos;
    grau: entfärben (getünchter Stein); nstark: Stärke des Reliefs; ao: Schatten in den Fugen"""
    if PROBE:
        return
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if rep == 1:
            return x
        i = np.arange(n) * rep                                              # rep-mal nebeneinander und dabei gemittelt: bleibt n groß und nahtlos, auch wenn n nicht durch rep teilbar ist
        return np.mean([x[(i + p_) % n][:, (i + q_) % n] for p_ in range(rep) for q_ in range(rep)], 0, dtype=np.float32)
    c = von_srgb(hol('color', False))
    if grau:
        c = np.repeat(c.mean(2, keepdims=True), 3, 2)
    m = c.reshape(-1, 3).mean(0)
    c = m + (c - m) * kontrast
    if ao:
        o = hol('ao', True)
        if o is not None:
            c = c * (1 - ao * (1 - np.clip(o[:, :, :1] / max(float(np.percentile(o[:, :, 0], 90)), .05), 0, 1)))
    if hell:
        c = c / np.maximum(c.reshape(-1, 3).mean(0), .02) * hell
    c = nach_srgb(np.clip(c * np.array(farbe, np.float32), 0, 1))
    d = '%s_k_%s' % (K.name, schluessel)
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 86)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 84)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        v = nm * 2 - 1
        v[:, :, :2] *= nstark
        if beule:
            bx, by = beulen(n, beule)
            v[:, :, 0] -= bx; v[:, :, 1] -= by
        v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-4)
        schreibe(os.path.join(K.aus, d + '_n.webp'), v * .5 + .5, 88)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 84)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


# ====================================================================== Prüfen, Backen, Spielarten
def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    fx, fy = float(os.environ.get('RAMPE_FELD', 4.6)), float(os.environ.get('RAMPE_ZEILE', 5.4))
    sp = max(1, math.ceil(math.sqrt(len(teile) * 16 / 9 * fy / fx)))
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ob.location = ((i % sp) * fx - (lo[0] + hi[0]) / 2, 0, -(i // sp) * fy - lo[1])
        w = K._wand(t, 0, lo, hi)
        if w:
            w.location = ob.location
            if fx < 9:
                w.scale = (1, 1, 1)
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * fx / 2, 0, -(zl - 1) * fy / 2 + fy * .42))
    cam.data.ortho_scale = max(sp * fx, zl * fy * 16 / 9) * 1.02
    from mathutils import Vector
    richt = Vector((.45, -1, .30)).normalized()
    cam.location = Vector(mitte) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    for m in K.mats.values():
        m['mat'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0   # Glasmaske
    for m in K.mats.values():   # Haus- und Akzentfarbe kommen sonst erst auf der Seite dazu
        if m['tint']:
            t = m['mat'].node_tree; e = t.nodes['Principled BSDF'].inputs['Base Color']
            x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
            x.inputs[7].default_value = (.95, .95, .92, 1) if m['tint'] == 'wand' else (.02, .12, .40, 1) if K.name == 'kykladen' else (.06, .16, .09, 1)
            von = e.links[0].from_socket; t.links.new(von, x.inputs[6]); t.links.new(x.outputs[2], e)
    sc.render.resolution_x, sc.render.resolution_y = 1900, 1070
    sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.5
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet)"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges, dr = {}, 0., 0
    for t in K.teile:
        v, roh_, gew, d = np.array(t.v, float), 0., 0., sum(len(f[0]) - 2 for f in t.f)
        for idx, m, _ in t.f:
            q = v[idx]
            fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh_ += fl; gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        ges += gew; dr += d
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke' % (t.name, roh_, gew, d))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche %.1f m2 in %d Teilen, %d Dreiecke: bei 60 %% Füllung %.0f Punkte je Meter im 2048er Atlas' % (ges, len(K.teile), dr, 2048 * math.sqrt(.6 / ges)))


def verbunden(alt):
    """Alle Teile als EIN Netz backen statt Teil für Teil: Blender richtet sonst für jedes Teil in jedem Durchgang die ganze Szene neu ein. Die Materialien
    rechnen im Raum des einzelnen Teils (Schrift, Füllungen): das Abbild trägt diesen Ort je Ecke als Zahl mit"""
    def backe(art, bild, proben, obs, aktiv=None, rand=8, **kw):
        rand = rand if aktiv else min(rand, 5)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        kopien = []
        for o in obs:
            c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); c.select_set(True); kopien.append(c)
            co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
            c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
            o.hide_render = True
        bpy.context.view_layer.objects.active = kopien[0]
        bpy.ops.object.join()
        ein, um = bpy.context.view_layer.objects.active, []
        for m in K.mats.values():
            t = m['mat'].node_tree
            for l in list(t.links):
                if l.from_node.type == 'TEX_COORD' and l.from_socket.identifier == 'Object':
                    at = t.nodes.get('LOKAL')
                    if not at:
                        at = t.nodes.new('ShaderNodeAttribute'); at.name = 'LOKAL'; at.attribute_name = 'lokal'
                    von, zu = l.from_node.name, (l.to_node.name, list(l.to_node.inputs).index(l.to_socket))
                    t.links.remove(l); t.links.new(at.outputs['Vector'], t.nodes[zu[0]].inputs[zu[1]]); um.append((t, von, zu))
        try:
            alt(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)
        finally:
            for t, von, zu in um:
                t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
            me = ein.data
            bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
            for o in obs:
                o.hide_render = False
    return backe


T = lambda name, **anders: (name, anders)
ALS_EG = lambda name, sitz, gew, **mehr: T(name, rolle='eg', art='fenster', sitz=sitz, gewicht=gew, familie=None, **mehr)


def schluss(arten):
    """Prüft oder backt den Lauf und schreibt die Spielarten. arten: {Name: (Teileliste, Regeln, Kachelschlüssel)}; die erste trägt den Namen des Laufs und behält Modell und Bilder.
    Teileliste: [(Teilname, {Angaben, die anders sind; None löscht})], ein Teil darf mehrfach vorkommen. Sonderangabe xb=(x0, x1): Teil gilt nur als so breit, das flache Bild wird dort abgeschnitten"""
    if PROBE:
        flaechen()
        if PROBE != '2':
            nur = os.environ.get('RAMPE_NUR')
            probe(os.path.join(a[1], 'probe_%s.png' % K.name), nur.split(',') if nur else None)
        return
    alle = os.path.join(K.aus, '_alle_%s.json' % K.name)
    if not REGELN:
        flaechen()
        K.teile.sort(key=lambda t: (t.name == 'krone_rund', -(t.grenzen()[1][1] - t.grenzen()[0][1])))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser. Die Brüstung ans Ende: sie ist 8 m breit und stünde sonst in der Rückwand des nächsten Teils (dunkler Streifen)
        K._backe = verbunden(K._backe)
        K.fertig(None)
        os.replace(os.path.join(K.aus, K.name + '.json'), alle)
    basis = json.load(open(alle, encoding='utf-8'))
    if REGELN and K.kacheln:
        basis['kacheln'].update(K.kacheln); json.dump(basis, open(alle, 'w', encoding='utf-8'), ensure_ascii=False)
    nach = {t['name']: t for t in basis['teile']}
    for t in K.teile:
        nach[t.name].update(rolle=t.rolle, **t.meta)
    for name, (liste, regeln, kacheln) in arten.items():
        js, teile = json.loads(json.dumps(basis)), []
        for tn, anders in liste:
            t = json.loads(json.dumps(nach[tn])); t.update(anders)
            if t.get('xb'):
                (x0, x1), k, f = t.pop('xb'), t['kasten'], t.get('flach')
                if f:
                    u = lambda x: round(f[0] + (f[2] - f[0]) * (min(max(x, k[0]), k[3]) - k[0]) / (k[3] - k[0]), 5)
                    t['flach'] = [u(x0), f[1], u(x1), f[3]]
                k[0], k[3] = x0, x1
            teile.append({k: v for k, v in t.items() if v is not None})
        js.update(name=name, regeln=regeln, teile=teile, kacheln={k: basis['kacheln'][k] for k in kacheln})
        js['quellen'] = js['quellen'] + [{'id': 'Schrift der Schilder: Noto Sans Math (liegt Blender bei; gebacken ist nur das Schriftbild)', 'quelle': 'https://github.com/notofonts/math', 'lizenz': 'SIL Open Font License 1.1'}]
        if name != K.name:
            js['glb'] = K.name
        json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        namen = {t['name'] for t in teile}
        print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(namen), sum(nach[n]['dreiecke'] for n in namen)))


def neu(name):
    global K, BILD
    K = Bausatz(name, a[0], a[1])
    BILD = bpy.data.images.load(SCHRIFT)
    grund()


# ====================================================================== Lauf 1: Inseln und Steindörfer
ATT = .45                                            # Brüstung des gekalkten Flachdachs: niedrig und rund
WEICH = [(.13, 0), (.115, .018), (.07, .032), (.015, .028), (0, .010), (0, -.22)]   # dick aufgetragener Kalkputz um die Öffnung, läuft weich in die tiefe Laibung


def kalkbank(b, w):
    b.profil([(0, -.11), (.06, -.10), (.088, -.075), (.09, -.035), (.06, -.006), (0, .008)], -w / 2 - .09, w / 2 + .09, 'kalk', enden=True)


def fugenplatten(b, breite, tief, y0, y1, fuge=.05, saat=7):
    """Unregelmäßige Steinplatten mit weiß gemalten Fugen, in x-Richtung nahtlos zu wiederholen: jede Platte ragt über den Rand des Stücks, wo ihr Nachbar Platz lässt"""
    rz = random.Random(saat); nx, nz = 6, 2
    kerne = [((i + .5 + rz.uniform(-.3, .3) + (.5 if j else 0)) * breite / nx, (j + .5 + rz.uniform(-.17, .17)) * tief / nz) for i in range(nx) for j in range(nz)]
    alle = [(x + v * breite, z) for v in (-1, 0, 1) for x, z in kerne]
    hoch = lambda z: y0 + (y1 - y0) * z / tief
    b.viereck((0, hoch(tief), tief), (breite, hoch(tief), tief), (breite, y0, 0), (0, y0, 0), 'kalk')
    b.viereck((0, -.6, tief), (breite, -.6, tief), (breite, hoch(tief), tief), (0, hoch(tief), tief), 'kalk')
    for x, z in kerne:
        poly = [(x - 1, .012), (x + 1, .012), (x + 1, tief - .035), (x - 1, tief - .035)]
        for ox, oz in alle:
            dx, dz = ox - x, oz - z; l = math.hypot(dx, dz)
            if l < 1e-6:
                continue
            dx, dz = dx / l, dz / l; c = ((ox + x) * dx + (oz + z) * dz) / 2 - fuge / 2
            neu_, n = [], len(poly)
            for i in range(n):
                p, q = poly[i], poly[(i + 1) % n]; dp, dq = p[0] * dx + p[1] * dz - c, q[0] * dx + q[1] * dz - c
                if dp <= 0: neu_.append(p)
                if dp * dq < 0:
                    t = dp / (dp - dq); neu_.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            poly = neu_
        b.flaeche([(px, hoch(pz) + .004, pz) for px, pz in reversed(poly)], 'platte')


def runde_krone(b, breite, att, e=.05, rr=.16):
    """Die weichen Kanten der Kykladen: über die ganze Wandbreite eine runde Brüstung, an beiden Enden ein Putzwulst, der die scharfe Hausecke bis unter den Boden rund einhüllt.
    Steht mit y = 0 auf der Wandkrone und wird auf die Wandbreite gedehnt; die Rundung hüllt die Ecke bei jeder Dehnung ein (e >= 0,293 rr)"""
    rz = random.Random(4); m = rr - e
    halbe = [(m + rr * math.cos(R(t)), -m + rr * math.sin(R(t)), .29, -.29) for t in (180, 150, 120, 90)] + [(.28, e * .8, .28, -.29), (.46, e * .42, .46, -.29), (.66, e * .1, .66, -.29), (.84, -.004, .84, -.29)]
    sp = [(x, z, ix, iz, i < 4) for i, (x, z, ix, iz) in enumerate(halbe)] + [(x, -.004, x, -.29, False) for x in (2.7, 4.0, 5.3)]
    sp += [(breite - x, z, breite - ix, iz, rund) for x, z, ix, iz, rund in reversed(sp[:8])]
    reihen = [(-8.6, 0, 0), (att - .42, 0, 0), (att - .17, 0, 1), (att - .07, .02, 1), (att - .012, .09, 1), (att + .03, .26, 1), (att + .03, .70, 1), (att - .005, .93, 1), (att - .22, 1., 1)]
    P = []
    for x, z, ix, iz, rund in sp:
        wy, wz = rz.uniform(-.014, .014), rz.uniform(-.008, .010); s = []
        for i, (y, f, oben) in enumerate(reihen):
            zz = z if rund or not oben else max(z, .044 + wz)
            s.append((x + (ix - x) * f, y + (wy if i > 2 else 0), zz + (iz - zz) * f))
        P.append(s)
    for i in range(len(P) - 1):
        for r in range(len(reihen) - 1):
            if r == 0 and P[i][0][2] < 0 and P[i + 1][0][2] < 0 and not (sp[i][4] or sp[i + 1][4]):
                continue
            b.viereck(P[i][r], P[i + 1][r], P[i + 1][r + 1], P[i][r + 1], 'kalk_d')


def block(b, x0, y0, x1, y1, z, mat='haustein', f=.006):
    """Ein Werkstein in der Mauer, rundum eine Fuge"""
    b.quader(x0 + f, y0 + f, 0, x1 - f, y1 - f, z, mat, ohne='h')


def steingewaende(b, W, H, sturz=.24, z=.03, n=3):
    """Gewände aus Werksteinen: lange und kurze Steine im Wechsel, ein großer Sturz"""
    for s in (-1, 1):
        for i in range(n):
            w = .25 if i % 2 == 0 else .15
            x0, x1 = sorted((s * W / 2, s * (W / 2 + w)))
            block(b, x0, H * i / n, x1, H * (i + 1) / n, z)
    block(b, -W / 2 - .27, H, W / 2 + .27, H + sturz, z + .006)


def insel():
    neu('kykladen')
    K.foto('kalk', 'Plaster003', 1.0, tint='wand', hell=.89, schmutz=.20, var=.035, streifen=.10, relief=.45, kante=.018, dreck=SCHLIERE, dichte=.62)
    K.foto('kalk_d', 'Plaster003', 2.6, tint='wand', hell=.89, schmutz=.07, var=.02, streifen=.04, relief=.12, kante=.012, dreck=SCHLIERE, dichte=.38)       # große ruhige Flächen: Hausecken, Brüstung, Dachaufbauten
    K.foto('platte', 'Concrete036', 1.3, hell=.30, farbe=(1., .98, .93), schmutz=.2, var=.28, streifen=0, relief=.8, kante=.008, dreck=STAUB, dichte=.75)    # graue Schieferplatten
    K.foto('stein', 'Marble005', 1.4, hell=.62, farbe=(1., .98, .94), schmutz=.35, var=.1, streifen=.2, relief=.4, kante=.008, rau_fest=.7, dreck=STAUB, dichte=.75)   # Schwellen aus hellem Marmor
    K.foto('haustein', 'Travertine009', 1.2, hell=.43, farbe=(1., .90, .73), schmutz=.6, var=.24, streifen=.25, relief=.9, kante=.012, rau_fest=.86, patina=.35, dreck=(.15, .13, .10), dichte=.8)
    K.foto('fels', 'stone_wall', 1.7, farbe=(1.06, 1., .90), schmutz=.5, var=.1, streifen=.2, relief=1.4, kante=.004, dreck=(.15, .13, .10), dichte=.45)
    K.foto('schiefer', 'roof_slates_02', 3.0, hell=.28, farbe=(.97, .985, 1.), schmutz=.4, var=.12, streifen=.1, relief=1.3, kante=0, dreck=(.12, .11, .10), dichte=.5)
    K.foto('holz', 'Wood051', .8, hell=.16, farbe=(1.15, .95, .76), schmutz=.4, var=.15, streifen=.2, relief=.8, kante=.005, dreck=STAUB, abrieb=.35, abriebfarbe=(.40, .34, .27), dichte=.6)
    K.farbton('blau', (.016, .085, .36), rau=.38, schmutz=.3, var=.10, dichte=.42)      # Kuppeln: Ölfarbe auf Putz
    K.farbton('kreuz', (.80, .80, .78), rau=.6, schmutz=.2, var=.05, dichte=.6)
    K.farbton('dose', (.66, .67, .66), rau=.55, schmutz=.5, var=.1, dichte=.6)           # weiß gestrichene Blechdosen als Blumentöpfe
    schild('schild_k', 7, -.80, 2.445, 1.60, .20, (.05, .16, .36), (.80, .79, .74))
    schild('schild_f', 0, -.80, 2.445, 1.60, .20, (.80, .77, .68), (.24, .09, .03))
    schild('schild_p', 3, -.80, 2.445, 1.60, .20, (.07, .20, .13), (.82, .79, .68))
    schild('schild_t', 2, -.80, 2.445, 1.60, .20, (.42, .30, .18), (.82, .80, .74))
    k = K._neu('tritt', 'wand', .7)                                                      # Stufe: graue Platte, Kante und Seiten jedes Frühjahr weiß nachgezogen
    u = k.math('FRACT', k.math('DIVIDE', k.plus(k.x, .2), .21)); w = k.mal(k.rauschen(9, 2, versatz=3.3), .16)
    frei = k.mal(k.mal(k.spanne(k.plus(u, w), .30, .33), k.spanne(k.plus(u, w), 1.03, 1.0)), k.mal(k.spanne(k.plus(k.z, k.mal(w, .4)), .10, .115), k.spanne(k.plus(k.z, k.mal(w, .4)), .93, .915)))
    c = k.mix(frei, (.86, .86, .85), k.farbmal(k.bild(K._tex('Concrete036', 'color'), 1.3), (1.35, 1.35, 1.32)))
    c, r, nrm = K._altern(k, c, .85, .25, .06, 0, 0, STAUB, .015, 0, None); k.fertig(c, r, nrm)

    # ---------- Fenster ----------
    def fenster(name, W, H, sitz, gewicht, laeden, ny=2, familie='klein', nx=2, tief=.17, **meta):
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'og', loch=L, sitz=sitz, gewicht=gewicht, familie=familie, **meta)
        b.zug(WEICH, L, 'kalk'); kalkbank(b, W)
        if laeden == 'zu':
            b.scheibe(L, -.10, 'dunkel')
            brettladen(b, -W / 2 + .004, -.003, .008, H - .008, z0=-.085); brettladen(b, .003, W / 2 - .004, .008, H - .008, z0=-.085)
        elif laeden == 'lamzu':
            b.scheibe(L, -.10, 'dunkel')
            laden(b, -W / 2 + .004, -.003, .008, H - .008, z0=-.085); laden(b, .003, W / 2 - .004, .008, H - .008, z0=-.085)
        else:
            b.fenster(L, tief, 'lack', 'glas', nx=nx, ny=ny, rb=.048, sb=.026)
            if laeden:
                f = brettladen if laeden == 'brett' else laden
                f(b, -W / 2 - .03 - W / 2, -W / 2 - .03, .02, H - .02, z0=.036); f(b, W / 2 + .03, W / 2 + .03 + W / 2, .02, H - .02, z0=.036)
        return b

    fenster('og_klein', .64, .80, 1.05, 4, 'brett')
    fenster('og_zu', .64, .80, 1.05, 2.6, 'zu')
    fenster('og_luke', .42, .46, 1.40, 1.6, None, ny=1, nx=1)
    fenster('og_lam', .80, 1.12, .92, 4, 'lam', ny=3, familie='lam')
    fenster('og_lamzu', .80, 1.12, .92, 2.4, 'lamzu', familie='lam')

    # Außentreppe: ein gemauerter Block, der vom Boden zur Tür im Obergeschoss steigt. Reicht tief unter den Boden, damit sie bei jeder Geschosshöhe und am Hang aufsteht
    LT = bogen('gerade', -1.05, -.30, 0, 1.94); LA, Z1, ST, TR, N, UN = -.20, .98, .245, .175, 14, -3.6      # steil wie auf den Inseln, so bleibt das Nachbarfeld mit seinem Fenster frei
    b = K.teil('og_treppe', 'og', loch=LT, sitz=.07, gewicht=1, balkon=1)
    gewaende(b, LT, WEICH, 'kalk')
    b.scheibe(LT, -.18, 'bretter')
    b.quader(-.69, 0, -.18, -.66, 1.94, -.165, 'lack', ohne='hou')
    scheibe_im_rahmen(b, -.97, 1.12, -.74, 1.76, -.176, rb=.03, vor=.018, ny=2); scheibe_im_rahmen(b, -.61, 1.12, -.38, 1.76, -.176, rb=.03, vor=.018, ny=2)
    b.viereck((-1.05, 0, 0), (-.30, 0, 0), (-.30, 0, -.2), (-1.05, 0, -.2), 'stein')
    b.viereck((-1.32, -.03, Z1), (LA, -.03, Z1), (LA, -.03, 0), (-1.32, -.03, 0), 'tritt')                     # Podest
    b.quader(-1.32, -.05, Z1 - .15, LA, .66, Z1, 'kalk', ohne='uvl')                                             # Brüstung vor der Tür
    b.quader(-1.32, -.05, 0, -1.18, .66, Z1 - .15, 'kalk', ohne='uhvl')
    o = b._insel()
    NI = bogen('rund', -1.10, -.46, UN, -1.62, n=6)                                                              # Nische unter dem Podest: Brennholz, Kalkeimer
    for xa, xb in ((-1.32, -1.10), (-.46, LA)):
        RE(b, xa, UN, xb, .66, Z1, 'kalk')
    ob = NI[2:]                                                                                                 # Bogen von rechts über den Scheitel nach links
    b.flaeche([(ob[i][0], ob[i][1], Z1) for i in range(len(ob) - 1, -1, -1)][:4] + [(-.78, .66, Z1), (-1.10, .66, Z1)], 'kalk')
    b.flaeche([(ob[i][0], ob[i][1], Z1) for i in range(3, -1, -1)] + [(-.46, .66, Z1), (-.78, .66, Z1)], 'kalk')
    b.zug([(0, Z1), (0, Z1 - .5)], NI, 'kalk'); b.scheibe(NI, Z1 - .5, 'dunkel')
    b.viereck((-1.32, UN, 0), (-1.32, UN, Z1), (-1.32, .66, Z1), (-1.32, .66, 0), 'kalk')
    for i in range(N):
        x0, x1, yo, yu = LA + i * TR, LA + (i + 1) * TR, -.03 - i * ST, -.03 - (i + 1) * ST
        b.viereck((x0, yu, Z1), (x0, yu, 0), (x0, yo, 0), (x0, yo, Z1), 'kalk')                                  # Setzstufe
        b.viereck((x0, yu, Z1), (x1, yu, Z1), (x1, yu, 0), (x0, yu, 0), 'tritt')
        b.viereck((x0, UN, Z1), (x1, UN, Z1), (x1, yu, Z1), (x0, yu, Z1), 'kalk', [(o + x0, UN), (o + x1, UN), (o + x1, yu), (o + x0, yu)])
    WZ, WX = .14, 1.22
    b.viereck((LA, UN, WZ), (WX, UN, WZ), (WX, -.20, WZ), (LA, -.20, WZ), 'kalk'); b.viereck((LA, -.20, WZ), (WX, -.20, WZ), (WX, -.12, .02), (LA, -.12, .02), 'kalk'); b.flaeche([(WX, UN, WZ), (WX, UN, 0), (WX, -.12, .0), (WX, -.20, WZ)], 'kalk')
    b.viereck((LA + N * TR, UN, Z1), (LA + N * TR, UN, 0), (LA + N * TR, -.03 - N * ST, 0), (LA + N * TR, -.03 - N * ST, Z1), 'kalk')

    # Holzbalkon (Klein-Venedig auf Mykonos): Balkenköpfe, Bretterboden, gestrichenes Geländer
    LB = bogen('gerade', -.42, .42, 0, 2.02)
    b = K.teil('og_balkon', 'og', loch=LB, sitz=.08, gewicht=1, balkon=1)
    gewaende(b, LB, WEICH, 'kalk'); b.scheibe(LB, -.19, 'lack')
    for x in (-.40, .02):
        scheibe_im_rahmen(b, x + .05, .72, x + .33, 1.92, -.185, rb=.03, vor=.018, ny=3)
        RE(b, x + .06, .10, x + .32, .60, -.183, 'bretter')
    BX, BZ = 1.12, .92
    for x in (-1.0, -.5, 0, .5, 1.0):
        b.quader(x - .05, -.22, 0, x + .05, -.09, BZ + .06, 'holz', ohne='h')
    b.quader(-BX, -.09, 0, BX, -.04, BZ, 'holz', ohne='h')
    for i in range(15):
        x = -BX + .04 + i * (2 * BX - .08) / 14
        d = .065 if i % 7 == 0 else .032
        stange(b, (x, -.04, BZ - .05), (x, .90, BZ - .05), d, 'lack', n=4 if i % 7 == 0 else 3)
    for s in (-1, 1):
        for i in range(5):
            stange(b, (s * (BX - .04), -.04, BZ - .20 - i * .15), (s * (BX - .04), .90, BZ - .20 - i * .15), .032, 'lack')
        b.quader(s * (BX - .04) - .035, .89, 0, s * (BX - .04) + .035, .94, BZ - .09, 'lack', ohne='h')
    b.quader(-BX, .89, BZ - .09, BX, .94, BZ - .01, 'lack')

    # ---------- Türen und Laden ----------
    LD = bogen('gerade', -.48, .48, 0, 2.0)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.12, gewicht=3)            # Brettertür, oben verglast, Schwelle aus Marmor
    gewaende(b, LD, WEICH[:-1] + [(0, -.26)], 'kalk'); b.scheibe(LD, -.21, 'bretter')
    b.quader(-.022, 0, -.21, .022, 2.0, -.188, 'lack', ohne='hou')
    for x in (-.40, .10):
        scheibe_im_rahmen(b, x, 1.16, x + .30, 1.80, -.206, rb=.035, vor=.02, ny=2, nx=1)
        b.quader(x - .02, .20, -.21, x + .32, .28, -.192, 'lack', ohne='h')
    b.quader(.05, .98, -.19, .09, 1.10, -.16, 'eisen', ohne='h')
    b.quader(-.64, -.13, -.26, .64, 0, .24, 'stein', ohne='hu')

    LR = bogen('rund', -.54, .54, 0, 1.52, n=18)
    b = K.teil('eg_tuer_bogen', 'eg', art='tuer', loch=LR, sitz=.10, gewicht=1.6)     # Bogentür: zwei Flügel, die bis in den Bogen reichen, oben Glas
    gewaende(b, LR, [(.17, 0), (.15, .03), (.09, .046), (.02, .04), (0, .015), (0, -.26)], 'kalk')
    b.scheibe(LR, -.21, 'bretter'); b.quader(-.03, 0, -.21, .03, 2.06, -.18, 'lack', ohne='hou')
    b.quader(-.54, .72, -.21, .54, .82, -.186, 'lack', ohne='hlr'); b.quader(-.54, .10, -.21, .54, .24, -.188, 'lack', ohne='hlr')
    for x in (-.47, .06):
        scheibe_im_rahmen(b, x, .88, x + .41, 1.62, -.206, rb=.035, vor=.022, ny=3, nx=2)
    b.dreh([(0, 0), (.026, .004), (.034, .02), (0, .035)], .10, -.186, 6, 'eisen', y0=1.02)
    b.quader(-.74, -.13, -.26, .74, 0, .30, 'stein', ohne='hu')

    LM = bogen('gerade', -.47, .47, 0, 2.0)
    b = K.teil('eg_tuer_lam', 'eg', art='tuer', loch=LM, sitz=.12, gewicht=2)         # hinter geschlossenen Lamellenflügeln: so bleibt es mittags kühl
    gewaende(b, LM, WEICH[:-1] + [(0, -.26)], 'kalk'); b.scheibe(LM, -.19, 'dunkel')
    laden(b, -.466, -.003, .02, 1.99, z0=-.16); laden(b, .003, .466, .02, 1.99, z0=-.16)
    b.quader(-.045, .98, -.126, .045, 1.02, -.10, 'eisen', ohne='h')
    b.quader(-.62, -.13, -.26, .62, 0, .24, 'stein', ohne='hu')

    LL = bogen('gerade', -.86, .86, 0, 2.12)
    for name, sorte, sa in (('eg_laden_k', 'krug', 5), ('eg_laden_t', 'flasche', 6), ('eg_laden_f', 'brot', 7), ('eg_laden_p', 'dose', 8)):       # Laden in der Gasse: Flügel offen, Ware im weißen Raum
        b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.08, gewicht=1, breit=1); rz = random.Random(sa)
        gewaende(b, LL, WEICH, 'kalk')
        b.zug([(0, -.22), (0, -1.1)], LL, 'innen'); b.scheibe(LL, -1.1, 'innen')
        laden(b, -.86 - .43, -.88, .02, 2.08, z0=.038); laden(b, .88, .86 + .43, .02, 2.08, z0=.038)
        b.quader(-.90, 2.40, .03, .90, 2.69, .065, 'holz', ohne='h'); RE(b, -.86, 2.425, .86, 2.665, .067, 'schild_' + name[-1])
        b.quader(-.95, -.10, -.22, .95, 0, .20, 'stein', ohne='hu')
        for h, frei in ((.95, .40), (1.40, .42)):
            b.quader(-.80, h - .035, -1.1, .80, h, -.84, 'regal', ohne='hlr'); ware3d(b, sorte, -.78, .78, h, -.96, frei, rz)
        if sorte == 'krug':
            b.quader(.12, 0, -.60, .80, .50, -.20, 'holz', ohne='hu'); ware3d(b, 'krug', .13, .80, .50, -.32, .42, rz); ware3d(b, 'krug', .15, .80, .50, -.50, .55, rz)
            for x, z, r, h in ((-.62, -.40, .15, .62), (-.30, -.66, .12, .46)):
                b.dreh([(r * .5, 0), (r, h * .5), (r * .5, h * .86), (r * .62, h)], x, z, 7, 'ton')
        elif sorte == 'flasche':                                                                    # Taverne: Tisch mit zwei Stühlen in der Tür
            b.quader(-.72, .70, -.62, -.06, .74, -.05, 'lack', ohne=''); stange(b, (-.39, 0, -.34), (-.39, .70, -.34), .06, 'eisen'); ware3d(b, 'krug', -.55, -.20, .74, -.34, .30, rz)
            for x in (.20, .62):
                b.quader(x - .19, .42, -.55, x + .19, .46, -.17, 'holz'); b.quader(x - .19, .46, -.55, x + .19, .92, -.52, 'holz')
                for sx in (-.17, .17):
                    stange(b, (x + sx, 0, -.19), (x + sx, .42, -.19), .035, 'lack')
        elif sorte == 'brot':
            b.quader(-.20, 0, -.66, .82, .80, -.26, 'lack', ohne='hu'); ware3d(b, 'brot', -.18, .82, .80, -.36, .35, rz); ware3d(b, 'brot', -.18, .82, .80, -.55, .50, rz)
        else:
            for i, x in enumerate((-.80, -.38, .06, .48)):
                if i == 1: continue
                kiste(b, x, x + .38, 0, -.52, -.10, .34 + .06 * (i % 2), ('obst', '', 'laub', 'w_gelb')[i])

    # ---------- Mauerfuß, Ecken, Brüstung ----------
    b = K.teil('sockel_fugen', 'sockel', breite=2.4)
    fugenplatten(b, 2.4, .62, .055, .03)
    b = K.teil('krone_rund', 'dach_krone', breite=8.0)
    runde_krone(b, 8.0, ATT)

    # ---------- Was die Gasse lebendig macht ----------
    b = K.teil('anbau_bougain', 'anbau', platz='mitte', an=['tuer'], hoehe=0, anteil=.4, geschosse='eg')      # neben der Tür gepflanzt, wächst über ihr zusammen und hängt an der Seite herab
    for st in ([(.98, .30, .20), (1.02, .7, .13), (.94, 1.5, .11), (1.0, 2.25, .11)], [(1.06, .30, .20), (1.14, .8, .10), (1.08, 1.4, .09), (1.12, 2.2, .09)], [(.99, 1.2, .10), (.80, 2.1, .09), (.30, 2.42, .09), (-.45, 2.46, .08)]):
        for p, q in zip(st, st[1:]):
            stange(b, p, q, .055, 'holz', n=4)
    rankwand(b, [(1.05, 1.95, .27, .62), (.90, 2.44, .48, .30), (.15, 2.50, .75, .24), (-.62, 2.46, .48, .22), (-.95, 2.28, .20, .24)], tief=.26, g=.15, blaetter=190, blatt=(.05, .10))
    b.dreh([(.20, 0), (.24, .34), (.26, .36), (.26, .42), (.21, .42), (.20, .38), (0, .38)], 1.02, .22, 8, 'ton')                        # im großen Tonkübel
    b = K.teil('anbau_pergola', 'anbau', platz='mitte', an=['tuer'], hoehe=0, anteil=.16, geschosse='eg')      # Laube vor der Haustür: zwei gekalkte Pfeiler, Balken, darüber Ranken
    for x in (-1.12, 1.12):
        b.quader(x - .12, -.6, 1.30, x + .12, 2.28, 1.54, 'kalk', ohne='u')
        b.quader(x - .05, 2.40, .0, x + .05, 2.50, 1.62, 'holz', ohne='h')
    b.quader(-1.30, 2.28, 1.36, 1.30, 2.40, 1.48, 'holz')
    for i in range(6):
        z = .15 + i * .26
        stange(b, (-1.25, 2.53, z), (1.25, 2.53, z), .05, 'holz')
    stange(b, (1.0, -.1, 1.25), (1.02, 2.5, 1.2), .06, 'holz', n=4)
    DB = [(-.55, .75, .80, .62), (.55, .95, .85, .62), (1.10, 1.45, .32, .30), (-.1, .35, .9, .35)]                 # Laubdach von oben und von unten, dazu ein Zopf am vorderen Pfeiler
    rankwand(b, [(x, -z, rx, rz_) for x, z, rx, rz_ in DB], tief=.18, g=.21, blaetter=90, blatt=(.06, .11), saat=12, abb=lambda x, y, z: (x, 2.55 + z, -y))
    rankwand(b, [(x, z, rx, rz_) for x, z, rx, rz_ in DB], tief=.12, g=.30, blaetter=30, blatt=(.06, .11), saat=13, mat='laub', abb=lambda x, y, z: (x, 2.53 - z, y))
    rankwand(b, [(1.10, 2.10, .27, .55), (.80, 2.38, .45, .22)], tief=.16, g=.15, blaetter=50, blatt=(.05, .10), saat=14, abb=lambda x, y, z: (x, y, z + 1.53))
    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=.05, anteil=.28, geschosse='eg')
    topf(b, -.30, .20, .13, .26, 'dose', saat=1, bluete=.55); topf(b, .02, .24, .17, .32, 'ton', saat=2, bluete=.12, blatt=20); topf(b, .36, .19, .11, .22, 'dose', saat=3, bluete=.35)
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.25, anteil=.07, geschosse='eg')
    b.quader(-.035, -.22, 0, .035, .08, .015, 'eisen', ohne='h'); stange(b, (0, 0, 0), (0, .04, .28), .026, 'eisen'); stange(b, (0, -.16, 0), (0, .02, .2), .016, 'eisen')
    b.dreh([(.0, -.30), (.05, -.28), (.085, -.10), (.095, -.07)], 0, .28, 6, 'glas'); b.dreh([(.11, -.08), (.06, -.01), (.015, .03), (.0, .05)], 0, .28, 6, 'eisen')

    # ---------- Dachaufbauten: rund oder klein, denn sie stehen in jeder Drehung des Hauses gleich ----------
    b = K.teil('dach_kamin', 'dach', gewicht=4, nur='flach')
    b.dreh([(.34, -.15), (.30, .10), (.27, .70), (.21, .80), (.12, .82)], 0, 0, 8, 'kalk_d'); schlot(b, 0, .79, .14, .32)
    b = K.teil('dach_kamin2', 'dach', gewicht=2.5, nur='flach')                                    # Kaminkopf mit vier Öffnungen unter einer Platte
    b.quader(-.27, -.15, -.24, .27, .75, .24, 'kalk_d', ohne='u')
    for x in (-.22, .22):
        b.quader(x - .05, .75, -.19, x + .05, .97, .19, 'kalk_d', ohne='uo')
    b.quader(-.17, .75, -.12, .17, .96, .12, 'dunkel', ohne='uo'); b.quader(-.33, .97, -.30, .33, 1.05, .30, 'kalk_d')
    b = K.teil('dach_kuppel', 'dach', gewicht=.35, nur='flach')
    b.dreh([(1.0, -.15), (1.0, .55), (1.05, .58), (1.05, .66), (.96, .68)], 0, 0, 12, 'kalk_d')
    b.dreh([(.96 * math.cos(R(t)), .68 + 1.02 * math.sin(R(t))) for t in (0, 20, 40, 60, 78)] + [(0, 1.72)], 0, 0, 12, 'blau')
    b.dreh([(.09, 1.66), (.07, 1.80), (.0, 1.86)], 0, 0, 5, 'kreuz')
    b.quader(-.025, 1.80, -.02, .025, 2.28, .02, 'kreuz', ohne='u'); b.quader(-.15, 2.05, -.02, .15, 2.10, .02, 'kreuz')
    b = K.teil('dach_gewoelbe', 'dach', gewicht=1.1, nur='flach')                                  # Tonnendach eines Höhlenhauses auf Santorin
    G = bogen('segment', -.95, .95, -.15, .42, stich=.78, n=8); gz = 1.15
    b.zug([(0, gz - .06), (0, -gz + .06)], G[1:] + G[:1], 'kalk_d', zu=False)
    b.zug([(-.09, gz), (-.03, gz), (0, gz - .06)], G[1:] + G[:1], 'kalk_d', zu=False)
    b.flaeche([(x * .905, .0 + y * .93 if y > .5 else y, gz) for x, y in G], 'kalk_d'); b.flaeche([(x, y, -gz + .06) for x, y in reversed(G)], 'kalk_d')
    F = bogen('rund', -.34, .34, .30, .55, n=6); b.zug([(.05, gz), (.05, gz + .03), (0, gz + .03), (0, gz + .008)], F, 'lack'); b.scheibe(F, gz + .008, 'glas'); b.quader(-.018, .30, gz + .008, .018, .89, gz + .022, 'lack', ohne='hou')
    b = K.teil('dach_solar', 'dach', gewicht=1.2, nur='flach')
    solar(b)

    # ====================== Steindörfer ======================
    def steinfenster(name, W, H, sitz, gewicht, zu, familie='stein', n=3):
        L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'og', loch=L, sitz=sitz, gewicht=gewicht, familie=familie)
        b.zug([(0, .02), (0, -.26)], L, 'haustein'); steingewaende(b, W, H, n=n)
        b.quader(-W / 2 - .20, -.11, 0, W / 2 + .20, 0, .075, 'haustein', ohne='h')
        if zu:
            b.scheibe(L, -.12, 'dunkel'); brettladen(b, -W / 2 + .004, -.003, .006, H - .006, z0=-.105); brettladen(b, .003, W / 2 - .004, .006, H - .006, z0=-.105)
        else:
            b.fenster(L, .20, 'lack', 'glas', nx=2, ny=3, rb=.05, sb=.026)
            brettladen(b, -W - .01, -W / 2 - .01, .01, H - .01, z0=.045); brettladen(b, W / 2 + .01, W + .01, .01, H - .01, z0=.045)
        return b

    steinfenster('og_st_a', .78, 1.12, .88, 4, False)
    steinfenster('og_st_zu', .78, 1.12, .88, 3, True)
    LU = bogen('gerade', -.21, .21, 0, .52)
    b = K.teil('og_st_luke', 'og', loch=LU, sitz=1.45, gewicht=1.4, familie='stein')              # kleine vergitterte Luke
    b.zug([(0, .02), (0, -.30)], LU, 'haustein'); steingewaende(b, .42, .52, sturz=.18, n=2); block(b, -.36, -.12, .36, 0, .04); b.scheibe(LU, -.28, 'dunkel'); b.gitter(-.21, 0, .21, .52, -.08, 3, 2, 'eisen')

    LS = bogen('gerade', -.44, .44, 0, 2.02)
    b = K.teil('og_st_balkon', 'og', loch=LS, sitz=.08, gewicht=1, balkon=1)                       # Steinplatte auf Kragsteinen, schlichtes Eisengeländer
    gewaende(b, LS, [(0, .02), (0, -.26)], 'haustein'); steingewaende(b, .88, 2.02, n=5); b.scheibe(LS, -.21, 'lack')
    for x in (-.41, .02):
        scheibe_im_rahmen(b, x + .05, .80, x + .34, 1.92, -.205, rb=.03, vor=.018, ny=3); RE(b, x + .06, .10, x + .33, .68, -.203, 'bretter')
    b.quader(-.95, -.16, 0, .95, -.05, .80, 'haustein', ohne='h')
    for x in (-.70, .70):
        konsole(b, x, [(0, -.44), (.16, -.40), (.30, -.32), (.55, -.27), (.62, -.16), (0, -.16)], 'haustein', d=.09)
    for i in range(14):
        x = -.90 + i * 1.8 / 13
        stange(b, (x, -.05, .75), (x, .88, .75), .02, 'eisen')
    for s in (-.90, .90):
        for i in range(4):
            stange(b, (s, -.05, .60 - i * .16), (s, .88, .60 - i * .16), .02, 'eisen')
        stange(b, (s, .88, 0), (s, .88, .76), .034, 'eisen')
    stange(b, (-.91, .88, .75), (.91, .88, .75), .034, 'eisen')

    WA, YA, RI = 1.12, 1.48, .25
    LG = bogen('rund', -WA / 2, WA / 2, 0, YA, n=18)
    b = K.teil('eg_st_bogen', 'eg', art='tuer', loch=LG, sitz=.10, gewicht=2)             # Bogentür mit Keilsteinen
    gewaende(b, LG, [(0, .025), (0, -.30)], 'haustein')
    for s in (-1, 1):
        for i in range(4):
            x0, x1 = sorted((s * WA / 2, s * (WA / 2 + (.34 if i % 2 == 0 else .20))))
            block(b, x0, YA * i / 4, x1, YA * (i + 1) / 4, .035)
    for i in range(9):
        t0, t1 = math.pi * i / 9 + .012, math.pi * (i + 1) / 9 - .012; r0, r1, z = WA / 2, WA / 2 + (RI + .05 if i == 4 else RI), .035 if i != 4 else .06
        p = lambda r, t, zz: (r * math.cos(t), YA + r * math.sin(t), zz)
        tm = (t0 + t1) / 2; b.flaeche([p(r0, t0, z), p(r1, t0, z), p(r1, tm, z), p(r1, t1, z), p(r0, t1, z), p(r0, tm, z)], 'haustein')
        for ta, tb in ((t0, tm), (tm, t1)):
            b.viereck(p(r1, ta, z), p(r1, ta, 0), p(r1, tb, 0), p(r1, tb, z), 'haustein')
        b.viereck(p(r0, t0, 0), p(r1, t0, 0), p(r1, t0, z), p(r0, t0, z), 'haustein'); b.viereck(p(r0, t1, z), p(r1, t1, z), p(r1, t1, 0), p(r0, t1, 0), 'haustein')
    b.scheibe(LG, -.24, 'bretter')
    b.quader(-.03, 0, -.24, .03, YA + WA / 2, -.215, 'lack', ohne='hou')
    for y in (.20, .90, 1.46):
        b.quader(-WA / 2, y, -.24, WA / 2, y + .09, -.222, 'lack', ohne='hlr')
    b.dreh([(0, 0), (.035, .005), (.045, .02), (.03, .035), (0, .04)], .12, -.20, 6, 'eisen', y0=1.18)
    b.quader(-.82, -.14, -.30, .82, 0, .30, 'haustein', ohne='hu')

    LH = bogen('gerade', -.49, .49, 0, 2.0)
    b = K.teil('eg_st_tuer', 'eg', art='tuer', loch=LH, sitz=.10, gewicht=2)
    gewaende(b, LH, [(0, .02), (0, -.28)], 'haustein'); steingewaende(b, .98, 2.0, sturz=.28, n=5); b.scheibe(LH, -.23, 'bretter')
    b.quader(-.025, 0, -.23, .025, 2.0, -.208, 'lack', ohne='hou')
    for x in (-.42, .10):
        scheibe_im_rahmen(b, x, 1.25, x + .32, 1.82, -.226, rb=.035, vor=.02, ny=2); b.quader(x - .02, .22, -.23, x + .34, .30, -.212, 'lack', ohne='h')
    b.quader(-.72, -.14, -.28, .72, 0, .28, 'haustein', ohne='hu')

    b = K.teil('eg_st_glas', 'eg', art='tuer', loch=LH, sitz=.10, gewicht=1.4)                      # zweiflügelig, oben Glas hinter Eisenstäben
    gewaende(b, LH, [(0, .02), (0, -.28)], 'haustein'); steingewaende(b, .98, 2.0, sturz=.28, n=5); b.scheibe(LH, -.23, 'lack')
    for s in (-1, 1):
        x0, x1 = sorted((s * .47, s * .02)); scheibe_im_rahmen(b, x0, .86, x1, 1.94, -.226, rb=.05, vor=.024); b.quader(x0 + .06, .14, -.23, x1 - .06, .70, -.205, 'bretter', ohne='h')
        for i in range(3):
            stange(b, (s * (.12 + i * .125), .91, -.19), (s * (.12 + i * .125), 1.89, -.19), .018, 'eisen')
        for y in (1.16, 1.62):
            stange(b, (s * .07, y, -.185), (s * .42, y, -.185), .018, 'eisen')
    b.quader(-.72, -.14, -.28, .72, 0, .28, 'haustein', ohne='hu')

    b = K.teil('ecke_stein', 'ecke')
    rz = random.Random(8); y = 0.
    hs = [rz.uniform(.22, .38) for _ in range(9)]; hs = [h * 2.8 / sum(hs) for h in hs]
    for i, h in enumerate(hs):
        z = .034 + rz.uniform(-.002, .012); sp = [-.195, .195] if i % 3 != 1 else [-.195, rz.choice((-.05, .05)), .195]
        for xa, xb in zip(sp, sp[1:]):
            b.quader(xa + (.006 if xa > -.19 else 0), y + .008, 0, xb - (.006 if xb < .19 else 0), y + h - .008, z + rz.uniform(-.004, .004), 'haustein', ohne='h')
        y += h
    b = K.teil('sims_stein', 'sims', breite=2.0)
    b.profil([(0, -.15), (.04, -.15), (.045, -.07), (.13, -.07), (.13, 0), (0, 0)], 0, 2.0, 'haustein')
    b = K.teil('dach_kamin_stein', 'dach', gewicht=1)
    b.quader(-.34, -.9, -.28, .34, .95, .28, 'fels', ohne='u'); b.quader(-.42, .95, -.36, .42, 1.02, .36, 'haustein')
    for x in (-.27, .27):
        b.quader(x - .07, 1.02, -.24, x + .07, 1.20, .24, 'fels', ohne='uo')
    b.quader(-.20, 1.02, -.17, .20, 1.19, .17, 'dunkel', ohne='uo'); b.quader(-.44, 1.20, -.38, .44, 1.26, .38, 'haustein')

    # Sachnisi: der hölzerne Erker der Bergdörfer, weiß verputztes Fachwerk mit Fensterreihe
    EB, EH, ET = 1.42, 2.75, .74
    b = K.teil('erker_holz', 'erker', breite=2 * EB, art='og')
    RE(b, -EB, 0, EB, EH, ET, 'kalk')
    b.viereck((-EB, 0, 0), (-EB, 0, ET), (-EB, EH, ET), (-EB, EH, 0), 'kalk'); b.viereck((EB, 0, ET), (EB, 0, 0), (EB, EH, 0), (EB, EH, ET), 'kalk')
    b.viereck((-EB, 0, 0), (EB, 0, 0), (EB, 0, ET), (-EB, 0, ET), 'holz')
    for x in (-EB + .05, -.48, .48, EB - .05):
        b.quader(x - .055, 0, ET, x + .055, EH, ET + .035, 'holz', ohne='hou')
    for y, h in ((0, .13), (.80, .09), (2.10, .09), (EH - .12, .12)):
        b.quader(-EB, y, ET, EB, y + h, ET + .028, 'holz', ohne='hlr')
        for s in (-1, 1):
            x = s * EB; q0, q1 = (0, ET) if s < 0 else (ET, 0)
            b.viereck((x + s * .02, y, q0), (x + s * .02, y, q1), (x + s * .02, y + h, q1), (x + s * .02, y + h, q0), 'holz')
    for x in (-.93, 0, .93):
        scheibe_im_rahmen(b, x - .33, .93, x + .33, 2.06, ET + .006, rb=.05, vor=.03, tief=0, nx=2, ny=4)
    b = K.teil('erkerdach_holz', 'erkerdach', breite=2 * EB)
    AZ, AY = -.80, .44                                                                              # hinterer Rand: steckt im Hausdach (24 Grad, ab der Wand 9 cm hoch)
    b.viereck((-1.56, -.04, .90), (1.56, -.04, .90), (1.56, AY, AZ), (-1.56, AY, AZ), 'schiefer'); b.viereck((-1.56, -.11, .90), (1.56, -.11, .90), (1.56, -.04, .90), (-1.56, -.04, .90), 'schiefer')
    b.viereck((1.56, -.11, .90), (-1.56, -.11, .90), (-1.56, .10, 0), (1.56, .10, 0), 'holz')
    for s in (-1, 1):
        for q, m_ in (([(.90, -.11), (.90, -.04), (AZ, AY), (AZ, .10), (.30, .02)], 'schiefer'), ([(.46, -.26), (.62, -.045), (.30, .02), (0, .04), (0, -.26)], 'holz')):
            b.flaeche([(s * 1.56, y, z) for z, y in (q if s < 0 else q[::-1])], m_)
    b = K.teil('erkerfuss_holz', 'erkerfuss', breite=2 * EB)
    for x in (-1.30, -.92, -.31, .31, .92, 1.30):
        b.quader(x - .06, -.14, 0, x + .06, 0, ET + .05, 'holz', ohne='ho')
        if abs(x) > .5: stange(b, (x, -.58, .0), (x, -.10, ET - .14), .10, 'holz', n=4)

    # ---------- Kachelbare Flächen ----------
    kachel('kalk', 'Plaster003', 3.0, hell=.745, rep=3, beule=.02, kontrast=.5, nstark=.42)                      # mit der Kelle gekalkte Mauer, sanft gewellt
    kachel('kalkstein', 'coral_stone_wall', 2.2, hell=.745, grau=True, kontrast=.20, nstark=.62, ao=.45)         # Bruchstein unter vielen Schichten Kalk
    kachel('estrich', 'Plaster003', 3.0, hell=.70, farbe=(1., .985, .95), rep=2, orm=True, n=512, kontrast=.35)                # gekalktes Flachdach
    kachel('bruch', 'stone_wall', 2.1, hell=.40, farbe=(1.03, 1.0, .95))                                         # warmer Kalkbruchstein: Mani, Kreta
    kachel('schicht', 'castle_wall_slates', 2.5, hell=.32, farbe=(1.05, 1.0, .95))                               # flache graue Schieferlagen: Pilion, Sagori
    kachel('ziegel', 'clay_roof_tiles', 3.4, hell=.24, farbe=(1.55, .90, .60), orm=True)                         # alte Mönch-und-Nonne-Ziegel, von der Sonne gebleicht
    kachel('schieferdach', 'roof_slates_02', 3.0, hell=.30, farbe=(1., 1., 1.), orm=True)

    # ---------- Spielarten ----------
    BLAU = ['#1c5aa0', '#2566b0', '#174a88', '#2f78bd', '#123f78', '#1c5aa0', '#3f8cc8', '#2566b0', '#4b93b8']
    schluss({
        'kykladen': ([
            T('og_klein'), T('og_zu'), T('og_luke'), T('og_lam'), T('og_lamzu'), T('og_treppe', xb=(-1.3, 1.1)), T('og_balkon', gewicht=.5),
            ALS_EG('og_klein', 1.0, 3), ALS_EG('og_zu', 1.0, 2), ALS_EG('og_luke', 1.45, 1.6), ALS_EG('og_lam', .85, 2), T('eg_tuer'), T('eg_tuer_bogen'), T('eg_tuer_lam'), *[T('eg_laden_' + n, gewicht=.5, vorn=1) for n in 'ktfp'],
            T('sockel_fugen'), T('krone_rund', rolle='krone', rundum=1), T('anbau_pergola'), T('anbau_bougain'), T('anbau_toepfe'), T('anbau_laterne', anteil=.04),
            T('dach_kamin'), T('dach_kamin2'), T('dach_kuppel'), T('dach_gewoelbe'), T('dach_solar')], {
            'feld': [2.35, 3.3], 'geschoss': 2.75, 'erdgeschoss': 2.95, 'rand': .5,
            'wand': {'name': 'kalk', 'kachel': 'kalk', 'abplatzen': 0, 'feucht': .10, 'algen': 0, 'flecken': .13, 'laufspuren': .10, 'gewicht': 2},
            'waende': [{'name': 'kalkstein', 'kachel': 'kalkstein', 'abplatzen': 0, 'feucht': .10, 'algen': 0, 'flecken': .10, 'laufspuren': .08, 'gewicht': 1}],
            'farben': {'wand': ['#fbfbf9', '#f7f7f4', '#ffffff', '#f9f9f8', '#f4f3ee', '#fcfcfa', '#f8f7f3', '#fbfbf9', '#f5ecd6', '#f2ddcf'],
                       'akzent': BLAU + ['#2f6b4c', '#4b8468', '#8f2c24', '#6a4a30', '#8c9696', '#3a94a0', '#2f6b4c']},
            'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'estrich', 'farbe': '#f4f2ec', 'kamine': 1.5, 'attika': ATT}, 'haus': {'breite': [5, 9], 'traufsprung': 1.1},
            'balkon': .42, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 1, 'symmetrie': .1, 'tueren': {'abstand': 7, 'mitte': .3, 'wand': 2.4}, 'hof': {'fenster': .5}}, ['kalk', 'kalkstein', 'estrich']),
        'kykladen_stein': ([
            T('og_st_a'), T('og_st_zu'), T('og_st_luke'), T('og_st_balkon'), ALS_EG('og_st_a', .95, 2.5), ALS_EG('og_st_zu', .95, 2.5), ALS_EG('og_st_luke', 1.45, 2), T('eg_st_bogen'), T('eg_st_tuer'), T('eg_st_glas'),
            T('ecke_stein', xb=(-.17, .17)), T('sims_stein'), T('dach_kamin_stein'), T('anbau_pergola', anteil=.09), T('anbau_bougain', anteil=.10), T('anbau_toepfe', anteil=.16), T('anbau_laterne', anteil=.05)], {
            'feld': [2.6, 3.7], 'geschoss': 2.85, 'erdgeschoss': 3.1, 'rand': .75,
            'wand': {'name': 'bruch', 'kachel': 'bruch', 'abplatzen': 0, 'feucht': .25, 'algen': .06, 'flecken': .3, 'laufspuren': .2},
            'farben': {'wand': ['#f2ead8', '#e8dcc4', '#efe4cf', '#dfd3bd', '#f6efe0', '#e4d8c4', '#d8cdb8'], 'akzent': ['#5a4230', '#6b4e36', '#4a3626', '#3f6078', '#4f6b58', '#7a3a2c', '#6f7470', '#5a4230', '#2f5d86']},
            'dach': {'form': 'walm', 'formen': [['sattel', 3], ['walm', 2]], 'neigung': 21, 'ueberstand': .28, 'kachel': 'ziegel', 'farben': ['#ffffff', '#f2e4d6', '#e6d6c8', '#fff0e2'], 'kamine': 1.1}, 'haus': {'breite': [6, 11], 'traufsprung': .9},
            'balkon': .3, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .35, 'tueren': {'abstand': 9, 'mitte': .5, 'wand': 2.6}, 'hof': {'fenster': .5}}, ['bruch', 'ziegel']),
        'kykladen_pelion': ([
            T('og_st_a'), T('og_st_zu'), T('og_st_balkon'), ALS_EG('og_st_a', .95, 2.5), ALS_EG('og_st_zu', .95, 2.5), ALS_EG('og_st_luke', 1.45, 2), T('eg_st_bogen'), T('eg_st_tuer'), T('eg_st_glas'), T('ecke_stein', xb=(-.17, .17)), T('sims_stein'),
            T('erker_holz'), T('erkerdach_holz', flach=None), T('erkerfuss_holz'), T('dach_kamin_stein'), T('anbau_toepfe', anteil=.16), T('anbau_laterne', anteil=.05)], {
            'feld': [2.6, 3.5], 'geschoss': 2.85, 'erdgeschoss': 3.1, 'rand': .7,
            'wand': {'name': 'schicht', 'kachel': 'schicht', 'abplatzen': 0, 'feucht': .25, 'algen': .12, 'flecken': .25, 'laufspuren': .2},
            'farben': {'wand': ['#eae6dc', '#ded9cd', '#f0ebe0', '#d6d1c6', '#e6e0d2'], 'akzent': ['#5a4230', '#4a3626', '#6b4e36', '#7a2f28', '#3f6b52', '#35566e']},
            'dach': {'form': 'walm', 'formen': [['walm', 3], ['sattel', 1]], 'neigung': 24, 'ueberstand': .45, 'kachel': 'schieferdach', 'farben': ['#dcdedd', '#c8cccb', '#e6e4de'], 'kamine': 1.6}, 'haus': {'breite': [7, 12], 'traufsprung': .7},
            'erker': {'anteil': .55, 'von': 1, 'bis': 3, 'spalte': 'mitte'},
            'balkon': .25, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .45, 'tueren': {'abstand': 10, 'mitte': .6, 'wand': 2.6}, 'hof': {'fenster': .5}}, ['schicht', 'schieferdach']),
    })


# ====================================================================== Lauf 2: Städte
def rolladen(name, farbe):
    """Heruntergelassener Rollladen aus gewölbten Kunststoffstäben"""
    k = K._neu(name, None, .75)
    s = k.math('FRACT', k.math('DIVIDE', k.y, .045))
    c = k.farbmal(farbe, k.vek(*[k.spanne(s, 0, .3, .5, 1., weich=True)] * 3))
    c, r, nrm = K._altern(k, c, .55, .35, .07, .35, 0, STAUB, 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SINE', k.mal(s, math.pi)), .8, .008))


def stoff(name):
    """Markisenstoff: von Sonne und Staub ausgeblichen, weiche Falten"""
    k = K._neu(name, 'akzent', .5)
    f = k.spanne(k.rauschen(5, 2, sx=1, sy=.12, versatz=3.7), .3, .7, .88, 1.04)
    c, r, nrm = K._altern(k, k.farbmal((.72, .71, .68), k.vek(f, f, f)), .9, .3, .10, .35, 0, STAUB, 0, 0, None)
    k.fertig(c, r, k.relief(k.rauschen(5, 2, sx=1, sy=.12, versatz=3.7), .5, .03))


def leiste(b, p, q, dick, z, mat):
    """Schräge Leiste in der Wandebene von p nach q (Giebelgesims): vorn, oben, unten"""
    (x0, y0), (x1, y1) = p, q; l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * dick, (x1 - x0) / l * dick
    A, B_, C, D = (x0, y0), (x1, y1), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)
    b.viereck((*A, z), (*B_, z), (*C, z), (*D, z), mat); b.viereck((*D, z), (*C, z), (*C, 0), (*D, 0), mat); b.viereck((*A, 0), (*B_, 0), (*B_, z), (*A, z), mat)
    b.viereck((*A, 0), (*A, z), (*D, z), (*D, 0), mat); b.viereck((*B_, z), (*B_, 0), (*C, 0), (*C, z), mat)


RUSS = (.17, .15, .125)


def stadtgrund():
    """Baustoffe, die Stadt und Klassizismus brauchen"""
    K.foto('putz', 'plastered_wall', 1.2, tint='wand', hell=.90, schmutz=.35, var=.06, streifen=.35, relief=.38, kante=.006, dreck=RUSS, dichte=.42)
    K.foto('marmor', 'Marble005', 1.6, hell=.68, farbe=(1., .985, .95), schmutz=.45, var=.08, streifen=.35, relief=.35, kante=.007, rau_fest=.62, patina=.12, dreck=RUSS, dichte=.72)
    stoff('markise')


def stadt():
    neu('kykladen_stadt'); stadtgrund()
    K.foto('weissbeton', 'plastered_wall', 1.2, hell=.66, farbe=(1., .985, .95), schmutz=.45, var=.08, streifen=.5, relief=.32, kante=.006, dreck=RUSS, dichte=.45)   # gestrichene Balkonplatten, Regenfahnen an der Kante
    K.foto('boden', 'Concrete036', 2.0, hell=.34, farbe=(1.05, 1., .92), schmutz=.4, var=.15, streifen=0, relief=.5, kante=0, dreck=RUSS, dichte=.32)
    K.foto('travertin', 'Travertine009', 1.2, hell=.52, farbe=(1., .94, .84), schmutz=.4, var=.12, streifen=.25, relief=.4, kante=.005, rau_fest=.5, dreck=RUSS, dichte=.55)     # Verkleidung der Erdgeschosse
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.36, farbe=(.98, .99, 1.), schmutz=.6, var=.14, streifen=.4, relief=1.3, kante=.003, dreck=(.20, .15, .10), dichte=.38)
    rolladen('rolla', (.66, .64, .58)); rolladen('rolla_b', (.26, .16, .09))
    K.farbton('alu', (.68, .69, .69), rau=.35, schmutz=.35, var=.05, dichte=.62)
    K.farbton('bronze', (.13, .08, .05), rau=.4, schmutz=.35, var=.08, dichte=.62)            # braun eloxierte Fenster der siebziger Jahre
    K.farbton('klima', (.70, .70, .67), rau=.5, schmutz=.55, var=.1, dichte=.55)
    K.farbton('grau', (.20, .20, .20), rau=.6, schmutz=.3, var=.1, dichte=.5)
    K.farbton('innen_d', (.16, .155, .145), rau=.9, schmutz=.4, var=.2, dichte=.22)
    K.farbton('kreuz_gr', (.03, .42, .12), rau=.35, schmutz=.2, var=.05, dichte=.8)
    tuerfelder('tuer_haus', [(s * .26 - .18, y0, s * .26 + .18, y1) for s in (-1, 1) for y0, y1 in ((.14, .60), (.74, 1.30), (1.44, 1.92))])
    SX, SY, SW, SH = -1.44, 2.86, 2.88, .36
    schild('schild_f', 0, SX, SY, SW, SH, (.16, .065, .03), (.86, .74, .48), dichte=1.)
    schild('schild_a', 4, SX, SY, SW, SH, (.70, .72, .70), (.02, .30, .10), dichte=1.)
    schild('schild_p', 3, SX, SY, SW, SH, (.03, .10, .28), (.86, .84, .74), dichte=1.)
    schild('schild_b', 5, SX, SY, SW, SH, (.30, .035, .03), (.86, .82, .70), dichte=1.)

    # ====================== Polykatoikia ======================
    # Fenstertüren und Fenster mit Rollladenkasten; der Rollladen steht überall anders
    def oeffnung(name, L, tueren, rollo, sitz, gewicht, rahmen='alu', rol='rolla', art='tuer', **meta):
        """tueren: [(x0, y0, x1, y1, Flügelzahl, Anteil Rollladen unten)]"""
        b = K.teil(name, 'og', loch=L, sitz=sitz, gewicht=gewicht, **meta)
        b.zug([(.0, 0), (0, -.17)], L, 'putz')
        for x0, y0, x1, y1, nf, zu in tueren:
            b.quader(x0, y1 - .17, -.17, x1, y1, -.03, rahmen, ohne='holr')
            yu = y1 - .17 - (y1 - .17 - y0) * zu
            if zu:
                RE(b, x0 + .02, yu, x1 - .02, y1 - .17, -.075, rol); b.quader(x0 + .02, yu - .03, -.09, x1 - .02, yu, -.062, rahmen, ohne='hlr')
            for s, xa in ((1, x0), (-1, x1)):
                x_, y_ = sorted((xa, xa + s * .03)); b.quader(x_, y0, -.17, y_, y1 - .17, -.055, rahmen, ohne='hou')
            if zu < 1:
                for i in range(nf):
                    xa, xb = x0 + (x1 - x0) * i / nf, x0 + (x1 - x0) * (i + 1) / nf
                    scheibe_im_rahmen(b, xa + .055, y0 + .055, xb - .055, y1 - .20, -.145 - (.02 if i % 2 else 0), rb=.055, vor=.02, rahmen=rahmen)
            if y0 > .3:
                b.quader(x0 - .05, y0 - .05, -.17, x1 + .05, y0, .05, 'marmor', ohne='hu')
            else:
                b.quader(x0, y0 - .03, -.17, x1, y0 + .015, .03, 'marmor', ohne='hu')
        return b
    LA_ = bogen('gerade', -.80, .80, 0, 2.18)
    oeffnung('og_ft_a', LA_, [(-.80, 0, .80, 2.18, 2, .22)], 1, .05, 4)
    oeffnung('og_ft_zu', LA_, [(-.80, 0, .80, 2.18, 2, 1.)], 1, .05, 2.4)
    oeffnung('og_ft_b', LA_, [(-.80, 0, .80, 2.18, 2, .52)], 1, .05, 2.6, rahmen='bronze', rol='rolla_b')
    oeffnung('og_ft_l', [(-1.02, 0), (-.18, 0), (-.18, .92), (1.02, .92), (1.02, 2.18), (-1.02, 2.18)], [(-1.02, 0, -.18, 2.18, 1, .3), (-.18, .92, 1.02, 2.18, 2, .62)], 1, .05, 3.4)
    LF = bogen('gerade', -.65, .65, 0, 1.30)
    oeffnung('og_fe_a', LF, [(-.65, 0, .65, 1.30, 2, .30)], 1, .92, 3)
    oeffnung('og_fe_zu', LF, [(-.65, 0, .65, 1.30, 2, 1.)], 1, .92, 1.6, rahmen='bronze', rol='rolla_b')

    # Einzelbalkon der kleinen Häuser: Betonplatte, Stabgeländer an drei Seiten
    b = oeffnung('og_ft_balkon', LA_, [(-.80, 0, .80, 2.18, 2, .35)], 1, .05, 1, balkon=1); BX, BZ = 1.34, 1.02
    b.quader(-BX, -.16, 0, BX, -.02, BZ, 'weissbeton', ohne='ho'); b.viereck((-BX, -.02, BZ), (BX, -.02, BZ), (BX, -.02, 0), (-BX, -.02, 0), 'boden')
    for y, d in ((.08, .03), (.92, .045)):
        for p, q in (((-BX + .04, y, BZ - .04), (BX - .04, y, BZ - .04)), ((-BX + .04, y, 0), (-BX + .04, y, BZ - .04)), ((BX - .04, y, 0), (BX - .04, y, BZ - .04))):
            stange(b, p, q, d, 'grau', n=4)
    for i in range(18):
        x = -BX + .04 + i * (2 * BX - .08) / 17; stange(b, (x, -.02 if i in (0, 17) else .08, BZ - .04), (x, .92, BZ - .04), .034 if i in (0, 17) else .018, 'grau')
    for s in (-1, 1):
        for i in range(6):
            z = BZ - .04 - (i + 1) * (BZ - .04) / 7; stange(b, (s * (BX - .04), .08, z), (s * (BX - .04), .92, z), .018, 'grau')

    # Balkone: laufen an jedem Geschoss um das ganze Haus
    BT, BR = 1.08, 3.0
    def platte(b, zv):
        o = b._insel()
        b.viereck((0, -.15, zv), (BR, -.15, zv), (BR, .0, zv), (0, .0, zv), 'weissbeton'); b.viereck((0, -.15, 0), (BR, -.15, 0), (BR, -.15, zv), (0, -.15, zv), 'weissbeton')
        b.viereck((0, 0, zv), (BR, 0, zv), (BR, 0, 0), (0, 0, 0), 'boden')
        b.viereck((0, -.15, 0), (0, -.15, zv), (0, 0, zv), (0, 0, 0), 'weissbeton'); b.viereck((BR, -.15, zv), (BR, -.15, 0), (BR, 0, 0), (BR, 0, zv), 'weissbeton')
    b = K.teil('lauf_gel', 'lauf', breite=BR, ebene=[1, 2, 3, 4, 5, 6, 7, 8, 9], anteil=1)       # schlichtes Stabgeländer
    platte(b, BT)
    for y, d in ((.09, .03), (.98, .045)):
        stange(b, (0, y, BT - .05), (BR, y, BT - .05), d, 'grau', n=4)
    for i in range(16):
        x = (i + .5) * BR / 16; w = .017 if i % 8 else .03
        b.viereck((x - w / 2, 0 if w > .02 else .09, BT - .045), (x + w / 2, 0 if w > .02 else .09, BT - .045), (x + w / 2, .97, BT - .045), (x - w / 2, .97, BT - .045), 'grau')
        b.viereck((x + w / 2, .09, BT - .058), (x - w / 2, .09, BT - .058), (x - w / 2, .97, BT - .058), (x + w / 2, .97, BT - .058), 'grau')
    b = K.teil('lauf_bet', 'lauf', breite=BR, ebene=[1, 2, 3, 4, 5, 6, 7, 8, 9], anteil=1)       # gemauerte Brüstung mit Rohr darüber
    b.viereck((0, -.15, 0), (BR, -.15, 0), (BR, -.15, BT), (0, -.15, BT), 'weissbeton'); b.viereck((0, 0, BT - .10), (BR, 0, BT - .10), (BR, 0, 0), (0, 0, 0), 'boden')
    b.profil([(BT, -.15), (BT, .70), (BT + .025, .70), (BT + .025, .745), (BT - .125, .745), (BT - .125, .70), (BT - .10, .70), (BT - .10, 0)], 0, BR, 'putz')
    for x, s in ((0, -1), (BR, 1)):
        q = [(x, -.15, 0), (x, -.15, BT), (x, 0, BT), (x, 0, 0)], [(x, 0, BT - .10), (x, 0, BT), (x, .745, BT), (x, .745, BT - .10)]
        for p in q:
            b.flaeche(p if s < 0 else p[::-1], 'putz')
    stange(b, (0, .96, BT - .05), (BR, .96, BT - .05), .045, 'alu', n=4)
    for x in (.75, 2.25):
        stange(b, (x, .74, BT - .05), (x, .95, BT - .05), .03, 'alu')

    b = K.teil('anbau_markise', 'anbau', platz='mitte', hoehe=0, anteil=.34, geschosse='og', fern=1)   # Tenta: ausgefahren bis über das Geländer
    MB, y0, z0, y1, z1 = 1.28, 2.46, .07, 1.86, 1.34
    b.viereck((-MB, y1, z1), (MB, y1, z1), (MB, y0, z0), (-MB, y0, z0), 'markise'); b.viereck((MB, y1 - .012, z1), (-MB, y1 - .012, z1), (-MB, y0 - .012, z0), (MB, y0 - .012, z0), 'markise')
    b.viereck((-MB, y1 - .22, z1 + .01), (MB, y1 - .22, z1 + .01), (MB, y1, z1), (-MB, y1, z1), 'markise'); b.viereck((MB, y1 - .22, z1 + .004), (-MB, y1 - .22, z1 + .004), (-MB, y1, z1 - .006), (MB, y1, z1 - .006), 'markise')
    b.quader(-MB - .02, y0 - .03, 0, MB + .02, y0 + .07, .12, 'alu', ohne='h')
    for x in (-MB + .06, MB - .06):
        stange(b, (x, y1 + .02, z1 - .03), (x, 1.45, .03), .028, 'alu')
    b = K.teil('anbau_klima', 'anbau', platz='grenze', hoehe=1.98, anteil=.24, geschosse='og', fern=1)
    b.quader(-.35, 0, .06, .35, .52, .34, 'klima', ohne='h')
    rund = lambda r, z, n=16: [(-.09 + r * math.cos(2 * math.pi * i / n), .26 + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    b.flaeche(rund(.205, .342), 'dunkel')
    for r in (.205, .125):
        a_, i_ = rund(r, .350), rund(r - .016, .350)
        for i in range(16):
            j = (i + 1) % 16; b.viereck(i_[i], a_[i], a_[j], i_[j], 'grau')
    for t in (0, 45, 90, 135):
        dx, dy = math.cos(R(t)), math.sin(R(t)); b.viereck((-.09 - .2 * dx + .007 * dy, .26 - .2 * dy - .007 * dx, .348), (-.09 + .2 * dx + .007 * dy, .26 + .2 * dy - .007 * dx, .348), (-.09 + .2 * dx - .007 * dy, .26 + .2 * dy + .007 * dx, .348), (-.09 - .2 * dx - .007 * dy, .26 - .2 * dy + .007 * dx, .348), 'grau')
    for i in range(7):
        RE(b, .17, .10 + i * .05, .31, .115 + i * .05, .343, 'grau')
    for x in (-.26, .26):
        stange(b, (x, -.02, 0), (x, -.02, .36), .03, 'grau')
    stange(b, (.24, .06, .10), (.10, -.35, .03), .028, 'klima'); stange(b, (.10, -.35, .03), (.10, -1.96, .03), .028, 'klima')
    b = K.teil('anbau_pflanzen', 'anbau', platz='mitte', an=['og_ft_a', 'og_ft_zu', 'og_ft_b', 'og_ft_l'], hoehe=0, anteil=.20, geschosse='og')     # Töpfe am Geländer
    for i, (x, r, h, m, bl) in enumerate(((-.62, .15, .28, 'ton', .0), (-.18, .13, .24, 'klima', .35), (.30, .17, .32, 'ton', .06))):
        topf(b, x, .78, r, h, m, saat=20 + i, bluete=bl, n=6, blatt=15)
    b = K.teil('sims_stadt', 'sims', breite=3.0)                                                   # auskragende Dachplatte über dem obersten Balkon
    b.profil([(0, -.17), (.98, -.17), (.98, 0), (0, 0)], 0, 3.0, 'weissbeton', enden=True)
    b = K.teil('sims_klein', 'sims', breite=3.0)
    b.profil([(0, -.14), (.22, -.14), (.22, 0), (0, 0)], 0, 3.0, 'weissbeton', enden=True)
    # Erdgeschoss: Teile füllen ihr Feld (Breite 3,4, Höhe 3,6)
    HB, HE = 1.7, 3.6
    def front(name, art, gewicht, zu=None, sch=None, **meta):
        b = K.teil(name, 'eg', art=art, voll=1, breite=2 * HB, gewicht=gewicht, boden=1, **meta)
        for s in (-1, 1):                                                                          # halbe Pfeiler links und rechts
            x0, x1 = sorted((s * HB, s * (HB - .16))); RE(b, x0, 0, x1, HE, 0, 'travertin')
            b.viereck(*[(s * (HB - .16), y, z) for y, z in (((0, 0), (0, -.32), (2.80, -.32), (2.80, 0)) if s < 0 else ((0, -.32), (0, 0), (2.80, 0), (2.80, -.32)))], 'travertin')
        XI = HB - .16
        RE(b, -XI, 2.80, XI, HE, 0, 'putz'); b.viereck((-XI, 2.80, -.32), (XI, 2.80, -.32), (XI, 2.80, 0), (-XI, 2.80, 0), 'putz')
        return b, XI
    def ladenfront(name, sch, sorte, saat, gewicht, tuer=1, kisten=False, markise=False, bretter=(0., .72, 1.26)):
        b, XI = front(name, 'laden', gewicht)
        b.quader(-1.52, 2.80, 0, 1.52, 3.28, .14, sch, ohne='h')
        XT = XI - 1.0 if tuer > 0 else -XI + 1.0
        xa, xb = (-XI, XT) if tuer > 0 else (XT, XI)
        b.quader(xa, 0, -.32, xb, .42, -.16, 'travertin', ohne='hlru')
        auslage(b, xa + .02, xb - .02, .46, 2.58, -.24, .80, sorte, saat, bretter)
        offener_rahmen(b, xa, .42, xb, 2.60, -.20, .055, .035, 'alu', tief=.06)
        xm = (xa + xb) / 2; b.quader(xm - .024, .47, -.24, xm + .024, 2.55, -.17, 'alu', ohne='hou')
        ta, tb = (XT, XI) if tuer > 0 else (-XI, XT)
        scheibe_im_rahmen(b, ta + .08, .10, tb - .08, 2.12, -.24, rb=.08, vor=.03, glas='glasd', rahmen='alu'); scheibe_im_rahmen(b, ta + .05, 2.22, tb - .05, 2.56, -.22, rb=.05, vor=.02, glas='glasd', rahmen='alu')
        RE(b, ta + .20, 1.52, tb - .20, 1.66, -.248, 'w_weiss')                                      # Zettel mit den Öffnungszeiten
        b.quader(-XI, 2.60, -.32, XI, 2.80, -.10, 'alu', ohne='hlro')                               # Kasten des Rollgitters
        b.viereck((-XI, .01, 0), (XI, .01, 0), (XI, .01, -.32), (-XI, .01, -.32), 'marmor')
        b.quader((ta + .16) if tuer > 0 else (tb - .19), .95, -.21, (ta + .19) if tuer > 0 else (tb - .16), 1.35, -.17, 'grau', ohne='h')
        if kisten:
            for i, (x, m) in enumerate(((xa + .42, 'obst'), (xa + 1.10, 'laub'), (xa + 1.72, 'w_gelb'))):
                kiste(b, x - .30, x + .30, 0, .05, .52, .46 + .1 * (i % 2), m)
        if markise:
            b.viereck((-1.55, 2.18, 1.15), (1.55, 2.18, 1.15), (1.55, 2.78, .06), (-1.55, 2.78, .06), 'markise'); b.viereck((1.55, 2.174, 1.15), (-1.55, 2.174, 1.15), (-1.55, 2.774, .06), (1.55, 2.774, .06), 'markise')
            b.viereck((-1.55, 1.98, 1.155), (1.55, 1.98, 1.155), (1.55, 2.18, 1.15), (-1.55, 2.18, 1.15), 'markise'); b.viereck((1.55, 1.98, 1.149), (-1.55, 1.98, 1.149), (-1.55, 2.174, 1.144), (1.55, 2.174, 1.144), 'markise')
        return b
    ladenfront('eg_laden_f', 'schild_f', 'brot', 51, 1)
    b = ladenfront('eg_laden_a', 'schild_a', 'apo', 52, 1, tuer=-1, bretter=(0., .46, .88, 1.30))
    kr = [(-.10, 0), (.10, 0), (.10, .20), (.30, .20), (.30, .40), (.10, .40), (.10, .60), (-.10, .60), (-.10, .40), (-.30, .40), (-.30, .20), (-.10, .20)]    # grünes Apothekenkreuz, quer zur Straße
    KX, KY, KZ = 1.60, 2.18, .52
    b.flaeche([(KX + .05, KY + y, KZ - u) for u, y in kr], 'kreuz_gr'); b.flaeche([(KX - .05, KY + y, KZ + u) for u, y in kr], 'kreuz_gr')
    for (ua, ya), (ub, yb) in zip(kr, kr[1:] + kr[:1]):
        b.viereck((KX - .05, KY + ya, KZ + ua), (KX - .05, KY + yb, KZ + ub), (KX + .05, KY + yb, KZ + ub), (KX + .05, KY + ya, KZ + ua), 'alu')
    stange(b, (KX, KY + .30, 0), (KX, KY + .30, KZ - .28), .04, 'alu')
    ladenfront('eg_laden_p', 'schild_p', 'dose', 53, 1.2, kisten=True, markise=True)
    ladenfront('eg_laden_b', 'schild_b', 'buch', 54, 1, tuer=-1, bretter=(0., .50, .92, 1.34))
    b, XI = front('eg_tor', 'laden', 1.2)                                                           # Rollgitter zu: Lager oder Garage
    RE(b, -XI, 0, XI, 2.62, -.16, 'rolltor'); b.quader(-XI, 2.62, -.32, XI, 2.80, -.10, 'alu', ohne='hlro')
    b.quader(-XI, .0, -.16, XI, .07, -.13, 'alu', ohne='hlru'); b.quader(-.10, .62, -.16, .10, .70, -.13, 'grau', ohne='h')
    b, XI = front('eg_eingang', 'tuer', 1)                                                          # Hauseingang: Marmor, braune Alutür, Vordach, Klingelbrett
    for s in (-1, 1):
        x0, x1 = sorted((s * XI, s * .92)); RE(b, x0, 0, x1, 2.80, -.10, 'marmor')
        b.viereck(*[(s * .92, y, z) for y, z in (((0, -.10), (0, -.80), (2.5, -.80), (2.5, -.10)) if s < 0 else ((0, -.80), (0, -.10), (2.5, -.10), (2.5, -.80)))], 'marmor')
    RE(b, -.92, 2.5, .92, 2.80, -.10, 'marmor'); b.viereck((-.92, 2.5, -.80), (.92, 2.5, -.80), (.92, 2.5, -.10), (-.92, 2.5, -.10), 'weissbeton')
    b.quader(-XI, 0, -.80, XI, .14, .10, 'marmor', ohne='hu')
    for xa, xb in ((-.92, -.40), (-.40, .92)):
        for ya, yb in ((.14, 2.12), (2.12, 2.5)):
            scheibe_im_rahmen(b, xa + .06, ya + .06, xb - .06, yb - .05, -.76, rb=.06, vor=.035, rahmen='bronze')
    b.quader(-.30, .95, -.73, -.26, 1.50, -.68, 'alu', ohne='h'); b.quader(1.08, 1.30, -.10, 1.32, 1.66, -.07, 'alu', ohne='h')
    RE(b, 1.15, 1.60, 1.25, 1.64, -.068, 'dunkel')
    for i in range(5):
        RE(b, 1.10, 1.325 + i * .052, 1.23, 1.358 + i * .052, -.068, 'grau'); RE(b, 1.255, 1.325 + i * .052, 1.29, 1.358 + i * .052, -.068, 'dunkel')
    b.quader(-1.30, 2.80, 0, 1.30, 2.92, .85, 'weissbeton', ohne='h')
    topf(b, -1.22, .22, .17, .38, 'klima', saat=31, bluete=0, y=.0, blatt=20)
    b, XI = front('eg_eingang_b', 'tuer', .8)                                                       # älterer Eingang: Eisentür mit Glas und Stäben im Marmorrahmen, Briefkästen
    for s in (-1, 1):
        x0, x1 = sorted((s * XI, s * .80)); RE(b, x0, 0, x1, 2.80, -.04, 'putz')
    RE(b, -.80, 2.44, .80, 2.80, -.04, 'putz'); LB = bogen('gerade', -.80, .80, 0, 2.44)
    gewaende(b, LB, [(.16, -.04), (.16, .0), (0, .0), (0, -.44)], 'marmor'); RE(b, -.80, 0, .80, 2.44, -.42, 'bronze')
    for x0, x1 in ((-.74, -.02), (.02, .74)):
        scheibe_im_rahmen(b, x0, .12, x1, 1.98, -.41, rb=.075, vor=.04, rahmen='bronze'); b.gitter(x0 + .07, .30, x1 - .07, 1.90, -.36, 4, 1, 'grau')
        for y in (.78, 1.38):
            RE(b, x0 + .08, y - .03, x1 - .08, y + .03, -.35, 'grau')
    scheibe_im_rahmen(b, -.74, 2.06, .74, 2.40, -.41, rb=.05, vor=.03, rahmen='bronze')
    b.quader(-.96, 0, -.42, .96, .12, .12, 'marmor', ohne='hu'); b.quader(1.02, 1.05, -.04, 1.38, 1.62, .06, 'alu', ohne='h'); RE(b, 1.05, 1.32, 1.35, 1.34, .062, 'dunkel')
    b.dreh([(0, -.05), (.07, -.03), (.09, .05), (.05, .10), (0, .11)], 0, .06, 7, 'w_weiss', y0=2.66)

    LH_ = bogen('gerade', -.52, .52, 0, 2.02)
    b = K.teil('eg_haustuer', 'eg', art='tuer', loch=LH_, sitz=.14, gewicht=1.2)                     # kleine Häuser: gestrichene Füllungstür, Oberlicht, dünnes Vordach
    gewaende(b, LH_, [(.12, 0), (.12, .03), (0, .03), (0, -.24)], 'marmor'); b.scheibe(LH_, -.20, 'tuer_haus'); b.quader(-.03, 0, -.20, .03, 2.02, -.17, 'lack', ohne='hou')
    b.dreh([(0, 0), (.028, .005), (.034, .02), (0, .04)], .10, -.17, 6, 'grau', y0=1.02); b.quader(-.70, -.16, -.24, .70, 0, .30, 'marmor', ohne='hu')
    b.quader(-.85, 2.20, 0, .85, 2.28, .62, 'weissbeton', ohne='h'); b.quader(.72, 1.40, 0, .84, 1.66, .10, 'grau', ohne='h')
    b = K.teil('eg_haustuer_b', 'eg', art='tuer', loch=LH_, sitz=.14, gewicht=1)                     # Eisentür mit geripptem Glas und Stäben
    gewaende(b, LH_, [(.10, 0), (.10, .025), (0, .025), (0, -.24)], 'putz'); RE(b, -.52, 0, .52, 2.02, -.20, 'lack')
    scheibe_im_rahmen(b, -.47, .10, .17, 1.96, -.19, rb=.07, vor=.035); scheibe_im_rahmen(b, .21, .10, .48, 1.96, -.19, rb=.05, vor=.03)
    for x in (-.31, -.15, .01, .345):
        stange(b, (x, .18, -.15), (x, 1.88, -.15), .018, 'lack')
    for y in (.62, 1.28):
        b.quader(-.42, y, -.17, .12, y + .05, -.14, 'lack', ohne='hlr')
    b.quader(-.66, -.16, -.24, .66, 0, .28, 'marmor', ohne='hu')

    b, XI = front('eg_piloti', 'tor', 1.8)                                                          # Pilotis: offenes Erdgeschoss zum Parken
    PT = -2.9
    b.viereck((-XI, .015, 0), (XI, .015, 0), (XI, .015, PT), (-XI, .015, PT), 'boden'); b.viereck((-XI, 2.80, PT), (XI, 2.80, PT), (XI, 2.80, -.32), (-XI, 2.80, -.32), 'innen_d'); RE(b, -XI, 0, XI, 2.80, PT, 'innen_d')
    b.viereck((-XI, 0, -.32), (-XI, 0, PT), (-XI, 2.8, PT), (-XI, 2.8, -.32), 'innen_d'); b.viereck((XI, 0, PT), (XI, 0, -.32), (XI, 2.8, -.32), (XI, 2.8, PT), 'innen_d')
    LE = bogen('gerade', -.62, .62, 0, 1.28)
    b = K.teil('eg_fe', 'eg', art='fenster', loch=LE, sitz=1.25, gewicht=2)                          # vergittertes Fenster im Hochparterre
    b.zug([(0, 0), (0, -.17)], LE, 'putz'); b.quader(-.62, 1.11, -.17, .62, 1.28, -.03, 'alu', ohne='holr'); RE(b, -.60, .62, .60, 1.11, -.075, 'rolla')
    for i in range(2):
        scheibe_im_rahmen(b, -.565 + i * .62, .055, -.055 + i * .62, 1.08, -.145, rb=.055, vor=.02, rahmen='alu')
    b.quader(-.68, -.05, -.17, .68, 0, .05, 'marmor', ohne='hu'); b.gitter(-.62, 0, .62, 1.28, .0, 8, 2, 'grau')
    # Dach
    b = K.teil('dach_solar', 'dach', gewicht=5, nur='flach'); solar(b)
    b = K.teil('dach_antenne', 'dach', gewicht=3, nur='flach')
    stange(b, (0, -.1, 0), (0, 3.4, 0), .05, 'alu', n=4)
    for y, l, n, w in ((3.25, 1.3, 7, .55), (2.6, .9, 5, .9)):
        stange(b, (-l / 2, y, .03), (l / 2, y, .03), .03, 'alu')
        for i in range(n):
            x = -l / 2 + l * (i + .5) / n; stange(b, (x, y, -w * (.35 + .15 * i / n)), (x, y, w * (.35 + .15 * i / n)), .016, 'alu')
    b = K.teil('dach_schacht', 'dach', gewicht=2, nur='flach')                                       # Schornsteinblock mit Blechhauben und Schüssel
    b.quader(-.42, -.1, -.30, .42, 1.45, .30, 'putz', ohne='u'); b.quader(-.48, 1.45, -.36, .48, 1.53, .36, 'weissbeton')
    schlot(b, -.2, 1.53, .11, .30); b.dreh([(.09, 1.53), (.09, 1.84), (.16, 1.84), (.16, 1.88), (.0, 1.98)], .2, 0, 6, 'alu')
    d, c0 = np.array((.35, .45, .82)), np.array((.55, 1.15, .50)); d = d / np.linalg.norm(d); e1 = np.cross(d, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    rand_ = [c0 + .42 * (math.cos(2 * math.pi * i / 10) * e1 + math.sin(2 * math.pi * i / 10) * e2) for i in range(10)]
    for i in range(10):
        j = (i + 1) % 10
        b.flaeche([tuple(c0 - d * .10), tuple(rand_[i]), tuple(rand_[j])], 'klima'); b.flaeche([tuple(c0 - d * .112), tuple(rand_[j] - d * .012), tuple(rand_[i] - d * .012)], 'klima')
    stange(b, tuple(rand_[7]), tuple(c0 + d * .32), .02, 'alu'); stange(b, (.42, 1.05, .1), tuple(c0 - d * .1), .04, 'alu')

    # ---------- Kachelbare Flächen ----------
    kachel('putz', 'plastered_wall', 2.4, hell=.75, kontrast=.8, rep=2, nstark=.55)
    kachel('dach', 'Concrete036', 4.0, hell=.62, orm=True, n=512, kontrast=.45)

    # ---------- Spielarten ----------
    BAL = {'gel': 4., 'bet': 3.}
    og = [T(n, familie=f, gewicht=g * BAL[f] / 4) for f in BAL for n, g in (('og_ft_a', 4), ('og_ft_zu', 2.4), ('og_ft_l', 3.4))] + [T('og_ft_b', familie='bet', gewicht=1.6)]   # der Einzelbalkon gehört den glatten Häusern, sonst regeln die Läufe alles
    schluss({
        'kykladen_stadt': (og + [T('og_fe_a', familie='glatt', gewicht=2.2, bis=3), T('og_fe_zu', familie='glatt', gewicht=1.4, bis=3), T('og_ft_balkon'),
            T('eg_laden_f'), T('eg_laden_a'), T('eg_laden_p'), T('eg_laden_b'), T('eg_tor'), T('eg_eingang', ab=3), T('eg_eingang_b', ab=3), T('eg_haustuer', bis=3), T('eg_haustuer_b', bis=3), T('eg_piloti', ab=3),
            T('eg_fe'), ALS_EG('og_fe_a', 1.10, 1.6), ALS_EG('og_fe_zu', 1.10, .8),
            T('lauf_gel', familien=['gel'], reihe='gel'), T('lauf_bet', familien=['bet'], reihe='bet'), T('sims_stadt', familien=['gel', 'bet']), T('sims_klein', familien=['glatt']),
            T('anbau_markise', familien=['gel', 'bet']), T('anbau_klima'), T('anbau_pflanzen', familien=['gel', 'bet']), T('dach_solar'), T('dach_antenne'), T('dach_schacht')], {
            'feld': [2.8, 3.6], 'geschoss': 3.05, 'erdgeschoss': 3.6, 'rand': .3,
            'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .15, 'algen': 0, 'flecken': .3, 'laufspuren': .4},
            'farben': {'wand': ['#ebe5d7', '#f2efe7', '#e2dbca', '#d8d3c8', '#eee2c9', '#e6dac8', '#dad0bc', '#f4f2ec', '#e8d8bc', '#d5ccbe', '#ece9e2'],
                       'akzent': ['#4a7a58', '#cdb98f', '#b8703a', '#2f5f4a', '#d9cfae', '#8a4632', '#5f86a0', '#c9a35c', '#e0dac8', '#6f8f6a']},
            'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#d9d4c8', 'kamine': 2.8, 'attika': .95}, 'haus': {'breite': [9, 17], 'traufsprung': 2.4},
            'staffel': {'ab': 13.5, 'anteil': .6, 'einzug': [1.8, 2.8], 'stufen': 1, 'hoehe': [.74, .82]}, 'brandwand': {'farbe': '#cfc8ba'},
            'balkon': .75, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .5, 'tueren': {'abstand': 16, 'mitte': .3, 'wand': 3.2}, 'hof': {'fenster': .7}}, ['putz', 'dach']),
    })


# ====================================================================== Lauf 3: Klassizismus
def neo():
    neu('kykladen_neoklassisch'); stadtgrund()
    SX, SY, SW, SH = -.98, 2.995, 1.96, .245
    schild('schild_ka', 1, SX, SY, SW, SH, (.10, .07, .045), (.80, .66, .36), dichte=1.)
    schild('schild_b', 5, SX, SY, SW, SH, (.05, .10, .09), (.82, .76, .60), dichte=1.)
    schild('schild_k', 7, SX, SY, SW, SH, (.62, .56, .42), (.07, .13, .30), dichte=1.)
    schild('schild_f', 0, SX, SY, SW, SH, (.26, .05, .03), (.84, .74, .50), dichte=1.)
    tuerfelder('tuer_neo_b', [(s * .30 - .21, y0, s * .30 + .21, y1) for s in (-1, 1) for y0, y1 in ((.14, .78), (.94, 1.86))])
    NEO = [(.17, 0), (.17, .035), (.145, .058), (.055, .058), (.035, .036), (0, .036), (0, -.18)]
    def verdachung(b, w, y):
        """Gerade Verdachung über einem Fenster: Fries und ausladendes Gesims"""
        b.quader(-w + .05, y - .03, 0, w - .05, y + .09, .045, 'marmor', ohne='hou')
        b.profil([(.045, y + .09), (.075, y + .09), (.11, y + .13), (.17, y + .145), (.17, y + .19), (0, y + .23)], -w - .04, w + .04, 'marmor', enden=True)
    def giebel(b, w, y, hoch=.17):
        b.quader(-w + .05, y, 0, w - .05, y + .06, .045, 'marmor', ohne='hou'); b.quader(-w - .05, y + .06, 0, w + .05, y + .11, .16, 'marmor', ohne='h')
        b.flaeche([(-w, y + .11, .06), (w, y + .11, .06), (0, y + .11 + hoch, .06)], 'marmor')
        leiste(b, (-w - .08, y + .105), (.0, y + .105 + hoch), .06, .17, 'marmor'); leiste(b, (0, y + .105 + hoch), (w + .08, y + .105), .06, .17, 'marmor')
    def neofenster(name, laeden, kopf, gewicht, familie='neo', **meta):
        W, H = 1.0, 1.66; L = bogen('gerade', -W / 2, W / 2, 0, H)
        b = K.teil(name, 'og', loch=L, sitz=.58, gewicht=gewicht, familie=familie, **meta)
        gewaende(b, L, NEO, 'marmor')
        b.profil([(0, -.13), (.06, -.13), (.12, -.08), (.13, -.02), (.10, .0), (-.18, .012)], -W / 2 - .22, W / 2 + .22, 'marmor', enden=True)
        for x in (-.44, .44):
            konsole(b, x, [(0, -.34), (.05, -.30), (.09, -.13), (0, -.13)], 'marmor', d=.055)
        if kopf == 'giebel': giebel(b, W / 2 + .20, H + .17)
        elif kopf: verdachung(b, W / 2 + .20, H + .17)
        if laeden == 'zu':
            b.scheibe(L, -.10, 'dunkel'); laden(b, -W / 2 + .004, -.003, .012, H - .006, z0=-.07); laden(b, .003, W / 2 - .004, .012, H - .006, z0=-.07)
        else:
            b.fenster(L, .13, 'rahmen', 'glas', nx=2, ny=3, rb=.055, sb=.03)
            if laeden == 'auf':
                laden(b, -W - .02, -W / 2 - .02, .02, H - .01, z0=.066); laden(b, W / 2 + .02, W + .02, .02, H - .01, z0=.066)
            else:
                laden(b, -W / 2 + .004, -.003, .012, H - .006, z0=-.07); laden(b, W / 2 + .02, W + .02, .02, H - .01, z0=.066)
        return b
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.66, schmutz=.4, abrieb=.25, dichte=.65)
    neofenster('og_neo_a', 'auf', 'gerade', 4)
    neofenster('og_neo_zu', 'zu', 'gerade', 2.6)
    neofenster('og_neo_halb', 'halb', 'gerade', 1.2)
    neofenster('og_neo_giebel', 'auf', 'giebel', 1, familie=None, edel=1)
    LN = bogen('gerade', -.56, .56, 0, 2.28)
    b = K.teil('og_neo_balkon', 'og', loch=LN, sitz=.06, gewicht=1, balkon=1)                       # Balkon: Marmorplatte auf Volutenkonsolen, schmiedeeisernes Geländer
    gewaende(b, LN, NEO, 'marmor'); verdachung(b, .76, 2.45)
    b.scheibe(LN, -.15, 'rahmen')
    for x in (-.52, .03):
        for ya, yb, ny in ((.68, 1.80, 2), (1.90, 2.23, 1)):
            scheibe_im_rahmen(b, x + .05, ya, x + .44, yb, -.145, rb=.035, vor=.02, ny=ny, rahmen='rahmen')
        RE(b, x + .07, .12, x + .42, .56, -.143, 'rahmen')
    laden(b, -1.14, -.58, .02, 2.26, z0=.066); laden(b, .58, 1.14, .02, 2.26, z0=.066)
    b.profil([(0, -.20), (.78, -.20), (.82, -.15), (.86, -.13), (.86, -.05), (0, -.04)], -1.20, 1.20, 'marmor', enden=True)
    for x in (-1.0, 1.0):                                                                           # außen, neben der Verdachung des Fensters darunter
        konsole(b, x, [(0, -.72), (.09, -.70), (.15, -.61), (.16, -.50), (.24, -.42), (.42, -.39), (.58, -.39), (.68, -.32), (.68, -.20), (0, -.20)], 'marmor', d=.085)
    for i in range(17):
        x = -1.13 + i * 2.26 / 16; stange(b, (x, -.05, .79), (x, .93, .79), .018, 'eisen')
    for s in (-1.13, 1.13):
        for i in range(5):
            stange(b, (s, -.05, .66 - i * .14), (s, .93, .66 - i * .14), .018, 'eisen')
        for y, d in ((.06, .022), (.76, .022), (.94, .04)):
            stange(b, (s, y, 0), (s, y, .80), d, 'eisen')
    for y, d in ((.06, .022), (.76, .022), (.94, .04)):
        stange(b, (-1.14, y, .79), (1.14, y, .79), d, 'eisen')
    for i in range(8):                                                                              # Rautenband unter dem Handlauf
        x = -1.13 + (2 * i + 1) * 2.26 / 16; e, m_ = .066, .85
        for (xa, ya), (xb, yb) in (((x - e, m_), (x, m_ + .075)), ((x, m_ + .075), (x + e, m_)), ((x + e, m_), (x, m_ - .075)), ((x, m_ - .075), (x - e, m_))):
            nx, ny = (yb - ya) * .09, -(xb - xa) * .09
            b.viereck((xa, ya, .80), (xb, yb, .80), (xb + nx, yb + ny, .80), (xa + nx, ya + ny, .80), 'eisen') if nx * (yb - ya) - ny * (xb - xa) < 0 else b.viereck((xa + nx, ya + ny, .80), (xb + nx, yb + ny, .80), (xb, yb, .80), (xa, ya, .80), 'eisen')

    tuerfelder('tuer_neo', [(s * .31 - .22, y0, s * .31 + .22, y1) for s in (-1, 1) for y0, y1 in ((.14, .62), (.78, 1.42), (1.58, 2.02))])
    LP = bogen('gerade', -.64, .64, 0, 2.50)
    b = K.teil('eg_neo_tuer', 'eg', art='tuer', loch=LP, sitz=.30, gewicht=1)              # Portal: Marmorpilaster, Gebälk, Füllungstür, vergittertes Oberlicht, zwei Stufen
    b.zug([(0, .02), (0, -.24)], LP, 'marmor'); b.scheibe(LP, -.20, 'tuer_neo')
    b.quader(-.03, 0, -.20, .03, 2.08, -.165, 'lack', ohne='hou'); b.quader(-.64, 2.08, -.20, .64, 2.17, -.15, 'lack', ohne='hlr')
    RE(b, -.60, 2.17, .60, 2.47, -.19, 'glas')
    for i in range(9):
        x = -.56 + i * .14; stange(b, (x, 2.17, -.16), (x, 2.50, -.16), .018, 'eisen')
    for s in (-1, 1):
        f = lambda xa, xb, ya, yb, z: b.quader(*((s * xa, ya, 0, s * xb, yb, z) if s > 0 else (s * xb, ya, 0, s * xa, yb, z)), 'marmor', ohne='h')
        f(.645, .90, -.30, .02, .15); f(.665, .88, .02, 2.34, .09); f(.645, .91, 2.34, 2.50, .14)
        b.dreh([(0, 0), (.03, .005), (.035, .02), (0, .04)], s * .10, -.165, 6, 'eisen', y0=1.05)
    b.quader(-.90, 2.50, 0, .90, 2.68, .10, 'marmor', ohne='hu'); b.profil([(.10, 2.68), (.13, 2.68), (.18, 2.74), (.27, 2.77), (.27, 2.82), (0, 2.88)], -.98, .98, 'marmor', enden=True)
    b.quader(-.96, -.32, 0, .96, -.15, .58, 'marmor', ohne='hu'); b.quader(-.91, -.15, -.24, .91, 0, .32, 'marmor', ohne='hu')
    LQ = bogen('gerade', -.50, .50, 0, 1.70)
    b = K.teil('eg_neo_fe', 'eg', art='fenster', loch=LQ, sitz=1.12, gewicht=3)
    gewaende(b, LQ, NEO, 'marmor'); b.profil([(0, -.12), (.08, -.12), (.12, -.07), (.12, -.01), (-.18, .01)], -.70, .70, 'marmor', enden=True); b.quader(-.66, 1.87, 0, .66, 1.96, .10, 'marmor', ohne='h')
    b.fenster(LQ, .14, 'rahmen', 'glas', nx=2, ny=3, rb=.055, sb=.03)
    for i in range(7):
        x = -.45 + i * .15; stange(b, (x, .0, -.03), (x, 1.70, -.03), .018, 'eisen')
    for y in (.30, .62, 1.40):
        stange(b, (-.50, y, -.025), (.50, y, -.025), .024, 'eisen')
    LR = bogen('rund', -.60, .60, 0, 2.04, n=18)
    b = K.teil('eg_neo_tuer_b', 'eg', art='tuer', loch=LR, sitz=.20, gewicht=.9)                     # Bogentür wie in Nafplio: Kämpfer, Schlussstein, eiserner Fächer im Oberlicht
    gewaende(b, LR, [(.21, 0), (.21, .05), (.17, .075), (.05, .075), (.03, .04), (0, .04), (0, -.26)], 'marmor')
    b.scheibe(LR, -.22, 'tuer_neo_b'); b.quader(-.60, 1.98, -.22, .60, 2.08, -.16, 'lack', ohne='hlr'); b.quader(-.03, 0, -.22, .03, 1.98, -.185, 'lack', ohne='hou')
    b.scheibe([(x * .90, 2.04 + (y - 2.04) * .90 + .03) for x, y in LR if y >= 2.04], -.212, 'glas')
    for t in (30, 60, 90, 120, 150):
        stange(b, (.12 * math.cos(R(t)), 2.08 + .12 * math.sin(R(t)), -.18), (.58 * math.cos(R(t)), 2.06 + .56 * math.sin(R(t)), -.18), .02, 'eisen')
    b.zug([(.0, -.17), (-.02, -.17)], [(.13 * math.cos(R(t)), 2.08 + .13 * math.sin(R(t))) for t in (0, 45, 90, 135, 180)], 'eisen', zu=False)
    b.flaeche([(-.085, 2.62, .10), (.085, 2.62, .10), (.13, 2.90, .13), (-.13, 2.90, .13)], 'marmor')
    b.viereck((-.13, 2.90, 0), (-.085, 2.62, 0), (-.085, 2.62, .10), (-.13, 2.90, .13), 'marmor'); b.viereck((.085, 2.62, 0), (.13, 2.90, 0), (.13, 2.90, .13), (.085, 2.62, .10), 'marmor'); b.viereck((-.13, 2.90, .13), (.13, 2.90, .13), (.13, 2.90, 0), (-.13, 2.90, 0), 'marmor')
    for s in (-1, 1):
        x0, x1 = sorted((s * .60, s * .85)); b.quader(x0, 1.96, 0, x1, 2.10, .105, 'marmor', ohne='h'); b.quader(x0, -.20, 0, x1, .26, .105, 'marmor', ohne='hu')
        b.dreh([(0, 0), (.03, .005), (.035, .02), (0, .04)], s * .10, -.185, 6, 'eisen', y0=1.02)
    b.quader(-.90, -.22, -.24, .90, 0, .34, 'marmor', ohne='hu')

    LC = bogen('gerade', -.58, .58, 0, 2.50)
    b = K.teil('eg_neo_tuer_c', 'eg', art='tuer', loch=LC, sitz=.20, gewicht=.9)                     # schmale Flügel, oben Glas hinter geschmiedetem Gitter, gerade Verdachung
    gewaende(b, LC, NEO, 'marmor'); verdachung(b, .78, 2.68); b.scheibe(LC, -.20, 'lack')
    for s in (-1, 1):
        x0, x1 = sorted((s * .55, s * .02)); scheibe_im_rahmen(b, x0, .96, x1, 1.98, -.19, rb=.07, vor=.03); b.quader(x0 + .07, .14, -.20, x1 - .07, .80, -.168, 'lack', ohne='h')
        for i in range(3):
            stange(b, (s * (.155 + i * .13), 1.02, -.15), (s * (.155 + i * .13), 1.92, -.15), .016, 'eisen')
        for y in (1.24, 1.70):
            RE(b, x0 + .07, y - .012, x1 - .07, y + .012, -.140, 'eisen')
        q = [(s * .285 + .10 * math.cos(R(t)), 1.47 + .15 * math.sin(R(t))) for t in range(0, 360, 45)]; b.zug([(0, -.142), (-.022, -.142)], q, 'eisen')
        b.dreh([(0, 0), (.026, .005), (.03, .02), (0, .035)], s * .06, -.165, 6, 'eisen', y0=1.0)
    scheibe_im_rahmen(b, -.55, 2.10, .55, 2.46, -.19, rb=.05, vor=.025, nx=3); b.quader(-.58, 1.99, -.20, .58, 2.09, -.15, 'lack', ohne='hlr')
    b.quader(-.86, -.22, -.24, .86, 0, .36, 'marmor', ohne='hu')

    # Läden mit gestrichener Holzfront zwischen Marmorpfeilern. Sie dehnen sich auf ihr ganzes Feld (rahmen): zwischen zwei Läden bleibt kein Rest vom Haussockel stehen
    NB, HO = 1.32, 4.1; LV = bogen('gerade', -1.05, 1.05, .05, 2.77)
    for name, sorte, sa, mk in (('eg_neo_laden_ka', 'flasche', 61, True), ('eg_neo_laden_b', 'buch', 62, False), ('eg_neo_laden_k', 'krug', 63, False), ('eg_neo_laden_f', 'brot', 64, True)):
        b = K.teil(name, 'eg', art='laden', loch=LV, gewicht=1, breit=1, rahmen=1, breite=2 * NB)
        RE(b, -.01, 0, .01, .02, -.05, 'dunkel'); RE(b, -.01, HO - .02, .01, HO, -.05, 'dunkel')      # unsichtbare Marken: das Teil reicht vom Boden bis zur Decke, daran misst die Seite die Dehnung
        for s in (-1, 1):
            f = lambda xa, xb, ya, yb, z: b.quader(*((s * xa, ya, 0, s * xb, yb, z) if s > 0 else (s * xb, ya, 0, s * xa, yb, z)), 'marmor', ohne='h')
            f(1.05, NB, 0, .70, .085); f(1.075, NB, .70, 2.72, .055); f(1.05, NB, 2.72, 2.90, .10)
        b.quader(-1.075, 2.77, 0, 1.075, 2.90, .06, 'marmor', ohne='hu'); b.zug([(0, .055), (0, -.20)], LV[1:] + LV[:1], 'marmor', zu=False)
        RE(b, -1.05, 2.12, 1.05, 2.77, -.18, 'lack'); b.quader(-1.05, 2.12, -.18, 1.05, 2.22, -.10, 'lack', ohne='hlr')
        for i in range(4):
            xa = -1.02 + i * .51; scheibe_im_rahmen(b, xa + .03, 2.27, xa + .48, 2.70, -.17, rb=.035, vor=.02)
        for s in (-1, 1):
            xa, xb = sorted((s * 1.03, s * .47)); RE(b, *sorted((s * 1.05, s * .45))[:1], .05, sorted((s * 1.05, s * .45))[1], .70, -.18, 'lack'); b.quader(xa + .05, .16, -.18, xb - .05, .60, -.150, 'lack', ohne='h')
            auslage(b, xa, xb, .72, 2.12, -.20, .62, sorte, sa + (9 if s > 0 else 0), (0., .52, .94)); offener_rahmen(b, *sorted((s * 1.05, s * .45))[:1], .68, sorted((s * 1.05, s * .45))[1], 2.13, -.16, .045, .035, 'lack')
            b.quader(s * .45 - .025, .05, -.215, s * .45 + .025, 2.12, -.15, 'lack', ohne='hou')
            x0, x1 = sorted((s * .43, s * .01)); RE(b, *sorted((s * .45, 0.))[:1], .05, sorted((s * .45, 0.))[1], 2.12, -.21, 'lack')
            scheibe_im_rahmen(b, x0, .64, x1, 2.06, -.20, rb=.06, vor=.025, glas='glasd', ny=2); RE(b, x0 + .05, .14, x1 - .05, .54, -.195, 'bretter')
        b.quader(-1.05, 0, -.22, 1.05, .06, .10, 'marmor', ohne='hu')
        b.quader(-1.10, 2.96, 0, 1.10, 3.28, .07, 'lack', ohne='h'); RE(b, -1.04, 2.98, 1.04, 3.26, .073, 'schild_' + name.split('_')[-1]); b.quader(-1.16, 3.28, 0, 1.16, 3.34, .13, 'lack', ohne='h')
        if mk:
            for f, m_ in ((1, 0), (-1, .006)):
                q = [(-1.12 * f, 2.34 - m_, 1.10), (1.12 * f, 2.34 - m_, 1.10), (1.12 * f, 2.92 - m_, .07), (-1.12 * f, 2.92 - m_, .07)]; b.flaeche(q, 'markise')
                b.flaeche([(-1.12 * f, 2.16, 1.105 - m_), (1.12 * f, 2.16, 1.105 - m_), (1.12 * f, 2.34 - m_, 1.10 - m_), (-1.12 * f, 2.34 - m_, 1.10 - m_)], 'markise')

    b = K.teil('ecke_neo', 'ecke')                                                                   # Eckpilaster mit Fuß und Kapitell, in jedem Geschoss
    b.quader(-.27, 0, 0, .27, .26, .09, 'marmor', ohne='hu'); b.quader(-.235, .26, 0, .235, 3.26, .055, 'marmor', ohne='hou')
    b.profil([(.055, 3.26), (.085, 3.28), (.085, 3.33), (.06, 3.35), (.06, 3.46), (.11, 3.52), (.11, 3.60), (0, 3.60)], -.28, .28, 'marmor', enden=True)
    b = K.teil('band_neo', 'band', breite=2.4)
    b.profil([(0, -.10), (.045, -.10), (.045, .02), (.08, .06), (.10, .07), (.10, .11), (0, .13)], 0, 2.4, 'marmor')
    b = K.teil('sims_neo', 'sims', breite=1.6)                                                       # Kranzgesims mit Zahnschnitt
    b.viereck((0, -.40, 0), (1.6, -.40, 0), (1.6, -.38, .07), (0, -.38, .07), 'marmor'); b.profil([(.07, -.38), (.07, -.27), (.24, -.27), (.26, -.21), (.36, -.18), (.40, -.15), (.40, -.115), (0, .02)], 0, 1.6, 'marmor', enden=True)
    for i in range(8):
        b.quader(.05 + i * .2, -.37, .07, .15 + i * .2, -.27, .16, 'marmor', ohne='ho')
    b = K.teil('sockel_neo', 'sockel', breite=2.4)
    b.profil([(.05, 0), (.05, .62), (.03, .66), (0, .68)], 0, 2.4, 'marmor')
    b = K.teil('krone_antefix', 'krone', breite=1.6, reihen=1, rundum=1)                             # Stirnziegel: Palmetten aus Ton entlang der Traufe
    pal = [(-.04, 0), (.04, 0), (.09, .11), (.06, .175), (0, .225), (-.06, .175), (-.09, .11)]
    for i in range(4):
        x = .2 + i * .4
        b.flaeche([(x + u, -.13 + v, .43) for u, v in pal], 'ton'); b.flaeche([(x + u, -.13 + v, .40) for u, v in reversed(pal)], 'ton')
        b.quader(x - .045, -.13, .43, x + .045, .06, .455, 'ton', ohne='hu')
    b = K.teil('dach_kamin_neo', 'dach', gewicht=1, nur='schraeg')
    b.quader(-.36, -.9, -.27, .36, .85, .27, 'putz', ohne='u'); b.profil([(.27, .80), (.33, .85), (.33, .93), (0, .97)], -.42, .42, 'marmor', enden=True); b.quader(-.42, .85, -.33, .42, .93, 0, 'marmor', ohne='v')
    for x in (-.17, .17):
        schlot(b, x, .93, .13, .32)
    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.12, geschosse='eg')
    topf(b, -.11, .22, .15, .30, 'ton', saat=41, bluete=.5, blatt=20); topf(b, .16, .30, .12, .22, 'ton', saat=42, bluete=.1, blatt=18)
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=2.9, anteil=.07, geschosse='eg')
    b.quader(-.04, -.30, 0, .04, .10, .018, 'eisen', ohne='h'); stange(b, (0, 0, 0), (0, .05, .42), .03, 'eisen'); stange(b, (0, -.24, 0), (0, .03, .30), .02, 'eisen')
    b.dreh([(.0, -.46), (.06, -.43), (.11, -.14), (.12, -.10)], 0, .42, 6, 'glas'); b.dreh([(.14, -.11), (.07, -.02), (.02, .03), (.0, .06)], 0, .42, 6, 'eisen')

    # ---------- Kachelbare Flächen ----------
    kachel('glatt', 'Plaster001', 3.0, hell=.75, rep=2, beule=.03, nstark=.5)                          # alter Glattputz der Bürgerhäuser
    kachel('ziegel', 'clay_roof_tiles_02', 2.5, hell=.26, farbe=(1.5, .88, .58), orm=True)

    # ---------- Spielart ----------
    schluss({
        'kykladen_neoklassisch': ([
            T('og_neo_a'), T('og_neo_zu'), T('og_neo_halb'), T('og_neo_giebel'), T('og_neo_balkon'), T('eg_neo_tuer'), T('eg_neo_tuer_b'), T('eg_neo_tuer_c'), T('eg_neo_fe'), T('og_neo_zu', rolle='eg', art='fenster', sitz=1.02, gewicht=1.6, familie=None),
            *[T('eg_neo_laden_' + n, gewicht=.5, vorn=1) for n in ('ka', 'b', 'k', 'f')], T('ecke_neo', xb=(-.186, .186)), T('band_neo'), T('sims_neo'), T('sockel_neo'), T('krone_antefix'), T('dach_kamin_neo'),
            T('anbau_toepfe'), T('anbau_laterne')], {
            'feld': [2.6, 3.3], 'geschoss': 3.55, 'erdgeschoss': 3.9, 'rand': .7,
            'wand': {'name': 'glatt', 'kachel': 'glatt', 'abplatzen': 0, 'feucht': .3, 'algen': 0, 'flecken': .42, 'laufspuren': .35},
            'farben': {'wand': ['#d9b27a', '#e6c794', '#d6a693', '#e3bfae', '#f0e2c0', '#f3ead2', '#c8d2d0', '#c58d74', '#e9d3a6', '#dfb596', '#f1ece0', '#d8b7a4'],
                       'akzent': ['#2f5a44', '#55382a', '#3d5a78', '#7a2f2a', '#7d8a8a', '#2f4f6a', '#4a6a52', '#6a4a34', '#8c9a92']},
            'dach': {'form': 'walm', 'neigung': 21, 'ueberstand': .42, 'kachel': 'ziegel', 'farben': ['#ffffff', '#f3e8dc', '#fff2e6', '#e8d8ca'], 'kamine': .8}, 'haus': {'breite': [7.5, 13], 'traufsprung': 1.0},
            'balkon': .65, 'balkonGeschosse': [1, 2], 'edel': .4, 'band': .85, 'baender': 'alle', 'dg': 0, 'krone': .8, 'symmetrie': .85, 'tueren': {'abstand': 13, 'mitte': .8, 'wand': 2.8}, 'hof': {'fenster': .6}}, ['glatt', 'ziegel']),
    })


# ====================================================================== Aufruf
if not REGELN:
    os.makedirs(a[1], exist_ok=True); schriftbogen(SCHRIFT)
if 'insel' in LAUF:
    insel()
if 'stadt' in LAUF:
    stadt()
if 'neo' in LAUF:
    neo()
