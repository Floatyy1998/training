# Bausatz Lateinamerika. Zwei Backläufe (je ein Bildsatz), daraus vier Spielarten (je eine JSON und GLB):
#   lateinamerika           die gewöhnliche Straße von heute (Lima, Vororte überall): Betonskelett mit roten Hohlziegeln, zur Straße verputzt und
#                           bunt gestrichen, Brandwände roh, Läden mit Rolltor und gemalter Schrift, Gitter vor jedem Fenster, Flachdach mit
#                           Wassertank und Bewehrungseisen fürs nächste Geschoss, Kabel an der Fassade, dazwischen ältere Häuser mit hohen Holzläden
#   lateinamerika_block     Wohnblöcke mittlerer Höhe (Rio, São Paulo, Santiago): durchlaufende Balkone, Schiebefenster mit Rollläden, Klimageräte
#   lateinamerika_kolonial  Kolonialstadt (Cartagena, Altstädte): dicke Mauern in kräftigen Farben mit weißen Faschen und farbigem Sockelband, hohe
#                           Nageltüren, Holzbalkone mit gedrechselten Stäben unter eigenem Ziegeldach, Fensterkörbe aus Holz und Eisen, Tonziegel
#   lateinamerika_stadt     Gründerzeit am Río de la Plata (Buenos Aires, Montevideo): Stuck nach Pariser Art, Eisenbalkone, hohe Fenstertüren
#                           mit Läden und Rollvorhängen, Eckläden, Kranzgesims mit Brüstung
# Welche Spielart wo: lateinamerika ist die Vorgabe der Region. _block für Häuser von etwa 16 bis 40 m (darüber der Bausatz hochhaus).
# _kolonial für Altstädte: Cartagena ganz, sonst Häuser bis etwa 11 m im Stadtkern (Lima Centro, Altstadt von Montevideo).
# _stadt für Buenos Aires und Montevideo, Häuser von etwa 9 bis 22 m im Stadtkern.
# Aufruf: blender -b --factory-startup -P lateinamerika.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_TEIL=neu|alt: nur einen der beiden Backläufe. RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen), RAMPE_NUR=name,name: nur diese Teile.
# RAMPE_CPU=1: auf dem Prozessor backen (schneller, wenn die Grafikkarte von vielen Läufen zugleich belegt ist)
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
PROBE, TEIL, NUR = bool(os.environ.get('RAMPE_PROBE')), os.environ.get('RAMPE_TEIL'), os.environ.get('RAMPE_NUR')
# Wörter der Ladenschilder: allgemeine Begriffe, keine Marken (Markt, Krämer, Obst, Eisenwaren, Café, Kolonialwaren, Bäckerei, Buchladen, Apotheke, offen)
WORTE = ['MERCADO', 'BODEGA', 'FRUTAS', 'FERRETERÍA', 'CAFÉ BAR', 'ALMACÉN', 'PANADERÍA', 'LIBRERÍA', 'FARMACIA', 'ABIERTO']
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'schrift.png')
DRECK = (.12, .10, .08)


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 4:1), fett und abwechselnd schräg wie vom Schildermaler"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(WORTE)
    f = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Inter.woff2'))
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = f; c.size = 1; c.shear = .22 if i % 3 == 1 else 0; c.space_character = 1.12; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(3.4 / max(max(xs) - min(xs), .01), .66 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
        for dx, dy in ((.011, 0), (-.011, 0), (0, .01), (0, -.01), (.008, .007), (-.008, .007), (.008, -.007), (-.008, -.007)):   # fetter Pinselstrich: dieselbe Schrift leicht versetzt übereinander
            q = bpy.data.objects.new('t', c); q.scale = o.scale; q.location = (o.location.x + dx, o.location.y + dy, 0); sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(4, n); cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 256 * n; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


# ---------- Eigene Materialien ----------
def schild(K, name, wort, x0, y0, w, h, grund, schrift, achse='x', tint=None, strich=True):
    """Gemaltes Schild mit einem Wort aus dem Schriftbogen. x0, y0, w, h: Feld der Schrift auf dem Teil. achse 'z': Nasenschild quer zur Wand"""
    k = K._neu(name, tint, 1.)
    if achse == 'x':
        u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w)
    else:
        u = k.math('DIVIDE', k.math('SUBTRACT', k.z, x0), w)
        s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
        re = k.math('GREATER_THAN', s.outputs[0], 0.)
        u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = K.schrift
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, WORTE.index(wort)), len(WORTE)), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    if strich:   # gemalter Rahmenstrich um das Feld
        m = k.math('MAXIMUM', m, k.math('MAXIMUM', k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', v, .5)), .57, .58), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', v, .5)), .62, .61)), k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', u, .5)), .512, .514), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', u, .5)), .522, .520))))
    c = k.mix(m, grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .70, 1.08)] * 3))   # von der Sonne ausgeblichen und fleckig
    c = k.mix(k.spanne(k.rauschen(34, 3, versatz=8.8), .60, .70, 0, .5), c, (.55, .52, .47))        # abgeblätterte Farbe
    c, r, nrm = K._altern(k, c, .7, .6, .08, .45, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)


def ware(K, name):
    """Regale voller Packungen im Halbdunkel eines Ladens: Bretter, darauf Schachteln und Dosen mit hellem Etikett"""
    k = K._neu(name, None, .8)
    bx, by = .13, .30
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, bx)), k.math('FLOOR', k.math('DIVIDE', k.y, by)), 0.))
    fx, fy = k.math('FRACT', k.math('DIVIDE', k.x, bx)), k.math('FRACT', k.math('DIVIDE', k.y, by))
    hoch = k.spanne(k.grau(w.outputs['Color']), 0, 1, .55, .9)                                   # jede Packung ist anders hoch
    da = k.mal(k.mal(k.spanne(fx, .06, .10), k.spanne(fx, .96, .92)), k.mal(k.spanne(fy, .12, .14), k.math('LESS_THAN', fy, hoch)))
    c = k.mix(.45, w.outputs['Color'], (.40, .22, .10))
    etikett = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('DIVIDE', fy, hoch), .55)), .17, .15), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fx, .5)), .36, .33))
    c = k.mix(k.mal(etikett, .7), c, (.62, .58, .50))
    c = k.mix(da, (.035, .03, .025), c)                                                          # Lücken und Schatten zwischen den Packungen
    c = k.mix(k.spanne(fy, .12, .10), c, (.20, .14, .09))                                        # Regalbrett
    c = k.farbmal(c, k.vek(*[k.spanne(k.y, 2.4, .2, .45, .95)] * 3))                             # oben unter der Decke ist es dunkler
    k.fertig(c, .6, None)


def streifen(K, name, a_=(.74, .70, .60), b_=(.13, .30, .20), breite=.26):
    """Gestreifter Markisenstoff"""
    k = K._neu(name, None, .7)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breite)), .5)), .24, .26, 0, 1)
    c, r, nrm = K._altern(k, k.mix(s, a_, b_), .9, .5, .14, .3, 0, DRECK, 0, 0, None)
    k.fertig(c, r, nrm)


def laub(K, name, dunkel=(.02, .055, .012), hell=(.09, .19, .035), bluete=None, anteil=.5):
    """Blattwerk ohne Foto: fleckiges Grün mit tiefen Schatten, auf Wunsch mit Blüten (Bougainvillea, Geranien)"""
    k = K._neu(name, None, .8)
    n1, n2 = k.rauschen(34, 3, versatz=2.2), k.rauschen(7, 3, versatz=5.5)
    c = k.mix(k.spanne(n1, .32, .68), dunkel, hell)
    c = k.farbmal(c, k.vek(*[k.spanne(n2, .25, .75, .45, 1.15)] * 3))
    if bluete:
        da = k.mal(k.spanne(k.rauschen(19, 3, versatz=7.1), .52 - anteil * .12, .58 - anteil * .12), k.spanne(n2, .3, .5))
        c = k.mix(da, c, k.mix(k.spanne(n1, .3, .7), tuple(x * .6 for x in bluete), bluete))
    k.fertig(c, .7, k.relief(k.plus(n1, k.mal(n2, 2.)), 1., .05))


def lamellen(K, name, farbe, abstand=.05, tint=None, dichte=.6):
    """Waagrechte Lamellen ohne Foto (Rollladen aus Kunststoff, Lüftungsgitter von Klimageräten)"""
    k = K._neu(name, tint, dichte)
    saege = k.math('FRACT', k.math('DIVIDE', k.y, abstand))
    c = k.farbmal(k.mix(0., farbe, farbe), k.vek(*[k.spanne(saege, 0, .4, .45, 1., weich=True)] * 3))
    c, r, nrm = K._altern(k, c, .55, .55, .1, .3, 0, DRECK, .003, 0, None)
    k.fertig(c, r, k.relief(k.mal(saege, abstand * .5), 1., 1., nrm))


def blech(K, name, tint='akzent', farbe=(.66, .66, .66), dichte=.7):
    """Gestrichenes Eisenblech (Türen, Tore, Theken): Lack mit Pinselspuren, Rost an den Kanten und am Fuß, wo das Spritzwasser hinkommt"""
    k = K._neu(name, tint, dichte)
    c = k.farbmal(k.mix(0., farbe, farbe), k.vek(*[k.spanne(k.rauschen(60, 2, sx=1, sy=.04, versatz=1.3), .2, .8, .93, 1.05)] * 3))
    c, r, nrm = K._altern(k, c, .5, .6, .12, .45, 0, (.16, .10, .06), .003, .7, (.20, .08, .03))
    rost = k.spanne(k.plus(k.rauschen(11, 4, versatz=6.1), k.spanne(k.y, .45, 0., 0, .22)), .64, .72, 0, 1, weich=True)
    c = k.mix(rost, c, (.75, .30, .12) if tint else (.20, .08, .03))   # unter einer Tönung hell und rot backen, sonst verschwindet der Rost in dunklen Farben
    k.fertig(c, k.math('ADD', r, k.mal(rost, .3), clamp=True), nrm)


def nagelholz(K, name, tex='PaintedWood009C', hell=.62, tint='akzent', raster=.19, r=.024, bretter=.17, nagel=(.55, .38, .12)):
    """Brettertür mit Reihen von Ziernägeln aus Messing (clavos)"""
    k = K._neu(name, tint, .85)
    c = k.farbmal(k.bild(K._tex(tex, 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, bretter)), .5)), .46, .5, 1, 0)
    c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, .4, 1)] * 3))
    fx = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, raster)), .5); fy = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, raster)), .5)
    d = k.mal(k.math('SQRT', k.plus(k.mal(fx, fx), k.mal(fy, fy))), raster)
    da = k.spanne(d, r, r * .72, 0, 1)
    c, ra, nrm = K._altern(k, c, .65, .55, .09, .25, 0, DRECK, .003, .5, (.30, .22, .15))
    if tint:   # die Nägel sollen nicht mitgefärbt werden: sehr hell backen, damit sie nach dem Einfärben noch als Metall lesbar sind
        nagel = tuple(min(1., x * 2.4) for x in nagel)
    c = k.mix(da, c, nagel)
    nrm = k.relief(k.plus(k.mal(fuge, .004), k.mal(k.spanne(d, r, 0, 0, 1), .014)), 1., 1., nrm)
    k.fertig(c, ra, nrm)


# ---------- Bauhilfen ----------
def rechteck(w, h, y0=0.):
    return bogen('gerade', -w / 2, w / 2, y0, y0 + h)


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten (Eisen, Leinen, Kabel)"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat)


def kette(b, pkt, d, mat, n=3):
    for p, q in zip(pkt, pkt[1:]):
        stange(b, p, q, d, mat, n)


def rohr(b, p, q, r, mat, n=8, deckel=True):
    """Walze zwischen zwei Punkten, auf Wunsch mit Deckeln (liegende Tanks, Rohre, Rollen)"""
    p, q = np.array(p, float), np.array(q, float)
    ax = (q - p) / np.linalg.norm(q - p)
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * r for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat)
    if deckel:
        b.flaeche([tuple(p + ring[i]) for i in reversed(range(n))], mat)
        b.flaeche([tuple(q + ring[i]) for i in range(n)], mat)


def klumpen(b, c, r, mat, n=6, m=3, saat=1, s=(1., 1., 1.), wild=.5):
    """Unregelmäßiger Ballen (Laubmasse, Blütenpolster): Kugel mit verbeulter Oberfläche"""
    rz = random.Random(saat)
    rad = [[1 + (rz.random() - .5) * wild for _ in range(n)] for _ in range(m + 1)]
    def p(i, j):
        if j == 0:
            return (c[0], c[1] - r * s[1], c[2])
        if j == m + 1:
            return (c[0], c[1] + r * s[1], c[2])
        t, f, k = math.pi * j / (m + 1), 2 * math.pi * (i % n) / n, r * rad[j - 1][i % n]
        return (c[0] + k * s[0] * math.sin(t) * math.sin(f), c[1] - r * s[1] * math.cos(t) * (.8 + .2 * rad[j - 1][i % n]), c[2] + k * s[2] * math.sin(t) * math.cos(f))
    for i in range(n):
        b.flaeche([p(i, 0), p(i + 1, 1), p(i, 1)], mat)
        for j in range(1, m):
            b.viereck(p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1), mat)
        b.flaeche([p(i, m), p(i + 1, m), p(i, m + 1)], mat)


def busch(b, c, r, mat, n=None, saat=1, s=(1., 1., 1.), blatt=None, fein=False):
    """Laubmasse: ein dunkler Kern, darum viele kleine schräg gestellte Blattflächen. Das gibt einen ausgefransten Umriss statt eines glatten Balls.
    fein: für große Büsche; die Blätter bleiben klein und werden dafür mehr, sonst stehen aus der Nähe handgroße Splitter ab"""
    rz = random.Random(saat)
    if fein:
        n, blatt = n or max(10, int(r * 70 * max(1, r / .26))), blatt or min(max(.07, r * .5), .14)
    n, blatt = n or max(10, int(r * 70)), blatt or max(.07, r * .5)
    klumpen(b, c, r * (.8 if fein else .7), mat, n=5, m=2, saat=saat, s=s, wild=.4)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; rr = math.sqrt(1 - y * y); f = i * 2.39996 + rz.random() * .6
        d = np.array((rr * math.sin(f), y, rr * math.cos(f)))
        if d[2] < -.45:   # zur Wand hin sieht sie niemand
            continue
        p = np.array(c) + d * np.array(s) * r * (.78 + rz.random() * .4)
        h = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(d, h)
        w = rz.random() * math.pi; h, g = h * math.cos(w) + g * math.sin(w), g * math.cos(w) - h * math.sin(w)
        l, kipp = blatt * (.7 + rz.random() * .7), d * (rz.random() - .5) * .7
        b.flaeche([tuple(p - h * l - g * l * .6 + kipp * l), tuple(p + h * l - g * l * .5 - kipp * l), tuple(p + g * l * (.9 + rz.random() * .4))], mat)


def tuch(b, x0, x1, y0, y1, z, mat):
    """Hängendes Wäschestück, von beiden Seiten zu sehen"""
    s = ((x0 * 7.3 + y0 * 3.1) % 1 - .5) * .22 * min(1, y1 - y0)   # die Unterkante hängt schief: kein Tuch ist ein sauberes Rechteck
    b.flaeche([(x0, y0 + s, z), (x1, y0 - s, z), (x1, y1, z), (x0, y1, z)], mat)
    b.flaeche([(x1, y0 - s, z - .006), (x0, y0 + s, z - .006), (x0, y1, z - .006), (x1, y1, z - .006)], mat)


def beid(b, pkt, mat, d=(0, 0, -.006)):
    """Dünne Fläche, von beiden Seiten zu sehen"""
    b.flaeche(pkt, mat)
    b.flaeche([(x + d[0], y + d[1], z + d[2]) for x, y, z in reversed(pkt)], mat)


def laden(b, x0, x1, y0, y1, z0=.032, lack='lack', lam='lamellen'):
    """Ein Flügel eines Lamellenladens, flach vor der Wand"""
    d, r = .034, .055
    b.quader(x0, y0, z0, x1, y1, z0 + d, lack, ohne='hv')
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        b.viereck((xa, y0, z0 + d), (xb, y0, z0 + d), (xb, y1, z0 + d), (xa, y1, z0 + d), lack)
    m = (y0 + y1) / 2
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        b.viereck((x0 + r, ya, z0 + d), (x1 - r, ya, z0 + d), (x1 - r, yb, z0 + d), (x0 + r, yb, z0 + d), lack)
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        b.viereck((x0 + r, ya, z0 + d * .62), (x1 - r, ya, z0 + d * .62), (x1 - r, yb, z0 + d * .62), (x0 + r, yb, z0 + d * .62), lam)


def fasche(b, L, mat, breit=.10, vor=.02, tief=.16, offen=False):
    """Putzband um eine Öffnung, läuft in die Laibung. offen: ohne die untere Seite (Türen)"""
    prof = [(breit, 0), (breit, vor), (0, vor), (0, -tief)] if breit else [(0, 0), (0, -tief)]
    if offen:
        b.zug(prof, L[1:] + L[:1], mat, zu=False)
    else:
        b.zug(prof, L, mat)


def bank(b, w, mat, y=0., aus=.06, ueber=.08, z=0., h=.07):
    b.quader(-w / 2 - ueber, y - h, z, w / 2 + ueber, y, z + aus, mat, ohne='h')


def gitter(b, x0, y0, x1, y1, z, nx, ny, mat, d=.016, paar=False):
    """Fenstergitter aus runden Stäben: nx senkrechte (paar: paarweise gestellt), ny waagrechte Flacheisen davor"""
    for i in range(nx):
        t = (i + .5) / nx
        if paar:
            t = (i // 2 + .5) / (nx / 2) + (.11 if i % 2 else -.11) / (nx / 2)
        x = x0 + (x1 - x0) * t
        stange(b, (x, y0, z), (x, y1, z), d, mat)
    for j in range(ny):
        y = y0 + (y1 - y0) * (j + .5) / ny if ny > 2 else (y0 + .04, y1 - .04)[j]
        stange(b, (x0, y, z + d * .8), (x1, y, z + d * .8), d * 1.25, mat)


def bauchgitter(b, x0, x1, y0, y1, n, mat, z=.03, bauch=.17, d=.016):
    """Gitterkorb, der unten ausbaucht (reja panzuda): Platz für Blumentöpfe und um sich hinauszulehnen"""
    h = y1 - y0
    prof = [(y1, z), (y0 + .48 * h, z), (y0 + .30 * h, z + bauch), (y0 + .06 * h, z + bauch), (y0, z + bauch * .4)]
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        kette(b, [(x, y, zz) for y, zz in prof], d, mat)
    for y, zz in ((y1 - .03, z), (y0 + .48 * h, z), (y0 + .18 * h, z + bauch), (y0, z + bauch * .4)):
        stange(b, (x0, y, zz + d), (x1, y, zz + d), d * 1.2, mat)
    for x in (x0, x1):
        stange(b, (x, y0, 0), (x, y0, z + bauch * .4), d, mat)


def baluster(b, x, z, h, mat, y0=0., r=.034, n=4):
    """Gedrechselter Geländerstab"""
    b.dreh([(r * .8, 0), (r * .8, h * .10), (r * .5, h * .16), (r, h * .34), (r * .62, h * .56), (r * .45, h * .84), (r * .8, h * .90), (r * .8, h)], x, z, n, mat, y0=y0)


def konsole(b, x, y, tief, hoch, mat, d=.04):
    """Dreieckige Stütze: oben waagrecht von der Wand bis `tief`, unten an der Wand bei y - hoch"""
    b.flaeche([(x - d, y, 0), (x - d, y - hoch, 0), (x - d, y, tief)], mat)
    b.flaeche([(x + d, y, 0), (x + d, y, tief), (x + d, y - hoch, 0)], mat)
    b.viereck((x - d, y - hoch, 0), (x + d, y - hoch, 0), (x + d, y, tief), (x - d, y, tief), mat)


def kachel(K, vor, schluessel, tex, breite, hell=None, orm=False, farbe=None, n=1024):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (<vor>_k_<schlüssel>): so überschreibt nichts die Kacheln anderer Bausätze"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        return lade(p, n, daten)[:, :, :3] if p else None
    c = hol('color', False)
    if hell or farbe:
        lin = von_srgb(c)
        if hell:
            lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
        if farbe:
            lin = lin * np.array(farbe, np.float32)
        c = nach_srgb(lin)
    d = vor + '_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 92)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 90)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


def probe(K, pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    sp = max(1, math.ceil(math.sqrt(len(teile) * 2.2)))
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ob.location = ((i % sp) * 4.4 - (lo[0] + hi[0]) / 2, 0, -(i // sp) * 5.6 - lo[1])
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * 2.2, 0, -(zl - 1) * 2.8 + 2.2))
    cam.data.ortho_scale = max(sp * 4.4, zl * 5.6 * 16 / 9) * 1.04
    from mathutils import Vector
    richt = Vector((.42, -1, .22)).normalized()
    cam.location = Vector(mitte) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))


def zaehle(K):
    """Dreiecke und Fläche je Teil, damit man vor dem Backen sieht, was der Atlas tragen muss"""
    ges, fl = 0, 0.
    for t in K.teile:
        n = sum(len(f[0]) - 2 for f in t.f)
        f_ = 0.
        for idx, mi, uv in t.f:
            p = np.array([t.v[i] for i in idx])
            f_ += sum(np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) / 2 for i in range(1, len(p) - 1))
        ges += n; fl += f_
        print('  %-22s %-8s %4d Dreiecke %6.1f m2' % (t.name, t.rolle, n, f_))
    print('zusammen %d Teile, %d Dreiecke, %.0f m2' % (len(K.teile), ges, fl))


def spielart(K, alle, name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als eg und og)"""
    js = json.load(open(os.path.join(K.aus, alle), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        teile.append({k: v for k, v in t.items() if v is not None})
    namen = {t['name'] for t in teile}
    schreibe_glb(os.path.join(K.aus, name + '.glb'), [K._netz(t) for t in K.teile if t.name in namen])
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)


def abschluss(K, vorschau, reihen, wand, akzent, feld, spielarten):
    """Probe oder Backen, danach die Spielarten schreiben und die Vorschau rendern"""
    zaehle(K)
    if os.environ.get('RAMPE_CPU'):   # jedes Teil ist ein eigener Backschritt: teilen sich viele Läufe die Grafikkarte, kostet deren Anlauf mehr als das Rechnen
        K.sc.cycles.device = 'CPU'
    if PROBE:
        probe(K, vorschau, NUR.split(',') if NUR else None)
        return
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    K.fertig(None)
    alle = K.name + '_alle.json'
    os.replace(os.path.join(K.aus, K.name + '.json'), os.path.join(K.aus, alle))
    if not any(s[0] == K.name for s in spielarten):
        os.remove(os.path.join(K.aus, K.name + '.glb'))
    for name, liste, regeln, kacheln in spielarten:
        spielart(K, alle, name, liste, regeln, kacheln)
    os.remove(os.path.join(K.aus, alle))
    if vorschau:
        erste = set()
        for t in K.teile:   # in der Vorschau nur je ein Gesims, Band und Sockel
            if t.rolle in ('sims', 'sockel', 'band'):
                if t.rolle in erste:
                    t.rolle = 'aus'
                erste.add(t.rolle)
        K.vorschau(vorschau, reihen=reihen, wand=wand, akzent=akzent, feld=feld)


# =====================================================================================================================
# Backlauf 1: die Straße von heute und die Wohnblöcke
# =====================================================================================================================
ATT = .8                                                   # Brüstungshöhe des Flachdachs
BW, BH, SH, RH, ZB, ZC = 3.0, 2.8, .15, .30, .012, .055    # rohes Feld: Breite, Höhe, halbe Stütze, Deckenrand, Ziegel und Beton vor der Wandebene


def neu(aus, vorschau):
    K = Bausatz('lateinamerika', a[0], aus)
    K.schrift = bpy.data.images.load(SCHRIFT)
    rz = random.Random(7)
    # ---------- Materialien ----------
    K.foto('beton', 'Concrete036', 2.2, farbe=(1.02, 1.0, .96), schmutz=.65, var=.14, streifen=.5, relief=.6, kante=.007, dichte=.55)
    K.foto('hohl', 'Bricks088', 1.5, farbe=(.92, .86, .82), schmutz=.5, var=.13, streifen=.3, relief=1.2, kante=.004, dichte=.6)
    K.foto('putz', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.35, relief=.7, kante=.008, dichte=.6)
    # dasselbe für die Dachaufbauten: die sieht man nur von weitem, sie bekommen wenig Platz im Bild
    K.foto('beton_d', 'Concrete036', 2.2, farbe=(1.02, 1.0, .96), schmutz=.65, var=.14, streifen=.5, relief=.6, kante=.007, dichte=.25)
    K.foto('hohl_d', 'Bricks088', 1.5, farbe=(.92, .86, .82), schmutz=.5, var=.13, streifen=.3, relief=1.2, kante=.004, dichte=.28)
    K.foto('putz_d', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.35, relief=.7, kante=.008, dichte=.22)
    K.foto('zement', 'plastered_wall', 2.0, hell=.30, farbe=(1., .99, .95), schmutz=.6, var=.16, streifen=.5, relief=.8, kante=.006, dichte=.5)   # grauer Zementputz, nie gestrichen
    K.foto('kalk', 'plastered_wall', 2.0, hell=.74, farbe=(1., .98, .93), schmutz=.7, var=.1, streifen=.5, relief=.7, kante=.008, dichte=.7)        # weiß gestrichene Faschen
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.40, farbe=(.98, 1., 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.6)
    K.foto('rolltor_a', 'painted_metal_shutter', 2.0, tint='akzent', hell=.72, schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.6)
    blech(K, 'blech')
    K.foto('well', 'worn_corrugated_iron', 1.8, schmutz=.5, var=.12, streifen=.3, relief=1.5, kante=0, dichte=.35)
    K.foto('fliese', 'rounded_square_tiled_wall', 2.0, tint='wand', hell=.80, schmutz=.5, var=.08, streifen=.4, relief=.8, kante=.004, dichte=.6)   # Kleinmosaik der Wohnblöcke (pastilhas)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.55)
    K.lack('bretter', 'PaintedWood009C', 1.1, hell=.62, bretter=.15, schmutz=.55, abrieb=.7, dichte=.8)
    K.glas('glas', vorhang=.45)
    K.glas('glas_b', vorhang=.3, farbe=(.05, .043, .032))                                     # bronzefarben getöntes Glas der Wohnblöcke
    K.eisen('eisen'); K.mats['eisen']['dichte'] = 2.5   # dünne Stäbe brauchen im Bild mehr Platz, sonst färben die Nachbarn ab
    K.farbton('eisen_a', (.66, .66, .66), rau=.55, tint='akzent', schmutz=.5, var=.1, dichte=2.)        # gestrichene Gitter und Geländer
    K.farbton('eisen_w', (.66, .65, .61), rau=.5, schmutz=.6, var=.1, dichte=2.)                        # weiß gestrichene Gitter
    K.farbton('alu', (.46, .47, .48), rau=.35, schmutz=.45, var=.06, dichte=.5)
    K.farbton('weiss', (.74, .73, .68), rau=.55, schmutz=.65, var=.1, dichte=.55)            # Klimagerät, Kunststoffrohr, Schüssel
    K.farbton('tank_s', (.022, .022, .025), rau=.5, schmutz=.5, var=.15, dichte=.45)
    K.farbton('tank_b', (.035, .17, .42), rau=.5, schmutz=.55, var=.12, dichte=.45)
    K.farbton('rost', (.23, .11, .055), rau=.9, schmutz=.3, var=.3, dichte=.6)
    K.farbton('kabel', (.014, .014, .016), rau=.6, schmutz=0, var=0, dichte=1.5)
    K.farbton('innen', (.07, .06, .05), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('plane', (.03, .13, .46), rau=.6, schmutz=.5, var=.2, dichte=.5)               # blaue Plane als Sonnendach
    K.farbton('ton', (.40, .16, .08), rau=.85, schmutz=.6, var=.15, dichte=.6)
    K.farbton('eimer', (.52, .50, .46), rau=.6, schmutz=.6, var=.15, dichte=.5)              # Farbeimer als Blumentopf
    for n_, f_ in (('tuch_w', (.74, .72, .67)), ('tuch_r', (.42, .07, .08)), ('tuch_b', (.10, .22, .42)), ('tuch_g', (.62, .48, .10))):
        K.farbton(n_, f_, rau=.9, schmutz=.3, var=.22, dichte=.5)
    lamellen(K, 'rollo', (.70, .69, .64)); lamellen(K, 'klima', (.62, .62, .60), abstand=.028)
    ware(K, 'ware'); streifen(K, 'streif', (.72, .70, .62), (.50, .08, .07))
    laub(K, 'laub'); laub(K, 'blume', bluete=(.60, .05, .08), anteil=.6)
    nagelholz(K, 'nagel')
    # gemalte Ladenschilder: Farbe direkt auf dem Putz, Feld über dem Rolltor
    schild(K, 'schild_a', 'BODEGA', -1.15, 2.48, 2.3, .34, (.62, .50, .06), (.40, .04, .03))          # gelb mit roter Schrift
    schild(K, 'schild_b', 'MERCADO', -1.15, 2.48, 2.3, .34, (.05, .16, .40), (.80, .78, .70))         # blau mit weißer Schrift
    schild(K, 'schild_c', 'FERRETERÍA', -1.15, 2.48, 2.3, .34, (.72, .70, .64), (.03, .20, .09))      # weiß mit grüner Schrift
    schild(K, 'schild_d', 'ABIERTO', .20, .10, .80, .22, (.45, .05, .04), (.80, .76, .62), achse='z', strich=False)   # Nasenschild
    schild(K, 'schild_e', 'FRUTAS', -1.15, 2.48, 2.3, .34, (.05, .30, .12), (.78, .66, .10))          # grün mit gelber Schrift

    # ---------- Obergeschoss, rohe Häuser: jedes Teil füllt ein ganzes Feld (halbe Betonstützen, Deckenrand, Hohlziegel dazwischen) ----------
    FW, FH, FS = 1.4, 1.15, 1.0
    LF = rechteck(FW, FH, FS)

    def roh(name, gewicht, loch=None, fuell='hohl', **meta):
        b = K.teil(name, 'og', voll=1, breite=BW, gewicht=gewicht, familie='roh', **({'loch': loch} if loch else {}), **meta)
        b.quader(-BW / 2, 0, 0, -BW / 2 + SH, BH - RH, ZC, 'beton', ohne='houl')
        b.quader(BW / 2 - SH, 0, 0, BW / 2, BH - RH, ZC, 'beton', ohne='hour')
        b.quader(-BW / 2, BH - RH, 0, BW / 2, BH, ZC + .012, 'beton', ohne='holr')
        xa, xb, yo = -BW / 2 + SH, BW / 2 - SH, BH - RH
        if loch:
            xs, ys = [p[0] for p in loch], [p[1] for p in loch]
            lx0, lx1, ly0, ly1 = min(xs), max(xs), min(ys), max(ys)
            for q in (((xa, 0), (xb, 0), (xb, ly0), (xa, ly0)), ((xa, ly1), (xb, ly1), (xb, yo), (xa, yo)), ((xa, ly0), (lx0, ly0), (lx0, ly1), (xa, ly1)), ((lx1, ly0), (xb, ly0), (xb, ly1), (lx1, ly1))):
                b.flaeche([(x, y, ZB) for x, y in q], fuell)
            b.zug([(0, ZB), (0, -.20)], loch, fuell)
            b.quader(lx0 - .2, ly1, ZB, lx1 + .2, ly1 + .18, ZB + .016, 'beton', ohne='h')   # Betonsturz
        else:
            b.flaeche([(xa, 0, ZB), (xb, 0, ZB), (xb, yo, ZB), (xa, yo, ZB)], fuell)
        return b

    b = roh('og_roh_a', 3, LF)                       # Schiebefenster aus Aluminium hinter schwarzem Gitter
    b.fenster(LF, .13, 'alu', 'glas', nx=2, ny=1, rb=.04)
    b.quader(-FW / 2 - .06, FS - .06, ZB, FW / 2 + .06, FS, ZB + .06, 'beton', ohne='h')
    gitter(b, -FW / 2 - .05, FS - .02, FW / 2 + .05, FS + FH + .05, ZB + .03, 9, 2, 'eisen')

    b = roh('og_roh_b', 2, LF)                       # Fenster mit Wäsche an der Leine darunter
    b.fenster(LF, .13, 'alu', 'glas', nx=2, ny=1, rb=.04)
    b.quader(-FW / 2 - .06, FS - .06, ZB, FW / 2 + .06, FS, ZB + .06, 'beton', ohne='h')
    gitter(b, -FW / 2 - .05, FS - .02, FW / 2 + .05, FS + FH + .05, ZB + .03, 8, 2, 'eisen', paar=True)
    stange(b, (-.95, FS - .14, ZB), (-.95, FS - .14, .34), .018, 'eisen'); stange(b, (.95, FS - .14, ZB), (.95, FS - .14, .34), .018, 'eisen')
    stange(b, (-.95, FS - .14, .33), (.95, FS - .14, .33), .012, 'eisen')
    tuch(b, -.84, -.42, FS - .80, FS - .14, .33, 'tuch_w'); tuch(b, -.34, -.02, FS - .60, FS - .14, .33, 'tuch_r'); tuch(b, .08, .46, FS - .86, FS - .14, .33, 'tuch_b'); tuch(b, .54, .86, FS - .52, FS - .14, .33, 'tuch_g')

    b = roh('og_roh_leer', 2.2)                      # nur Mauerwerk, ein Fallrohr an der Stütze
    stange(b, (BW / 2 - SH - .10, 0, ZB + .06), (BW / 2 - SH - .10, BH - RH, ZB + .06), .09, 'weiss', n=4)

    LO = rechteck(1.1, 1.45, .85)
    b = roh('og_roh_loch', 1.2, LO)                  # unfertig: leere Öffnung, unten halb zugemauert
    b.scheibe(LO, -.20, 'dunkel')
    b.quader(-.55, .85, -.18, .55, 1.40, -.08, 'hohl', ohne='hlru')

    b = roh('og_roh_putz', 1.6, LF, fuell='zement')  # dieses Feld ist schon mit Zement verputzt, aber nie gestrichen worden
    b.fenster(LF, .13, 'alu', 'glas', nx=2, ny=1, rb=.04)
    b.quader(-FW / 2 - .06, FS - .06, ZB, FW / 2 + .06, FS, ZB + .06, 'beton', ohne='h')
    gitter(b, -FW / 2 - .05, FS - .02, FW / 2 + .05, FS + FH + .05, ZB + .03, 9, 2, 'eisen_w')

    # ---------- Obergeschoss, verputzte und gestrichene Häuser ----------
    W, H = 1.45, 1.2
    L = rechteck(W, H)
    b = K.teil('og_p_a', 'og', loch=L, sitz=1.0, gewicht=4, familie='putz')        # Schiebefenster hinter flachem Gitter in der Farbe der Türen
    fasche(b, L, 'putz', breit=0, tief=.15)
    b.fenster(L, .12, 'alu', 'glas', nx=2, ny=1, rb=.04)
    bank(b, W, 'beton')
    gitter(b, -W / 2 - .05, -.03, W / 2 + .05, H + .05, .03, 9, 2, 'eisen_a')

    b = K.teil('og_p_b', 'og', loch=L, sitz=1.0, gewicht=2.5, familie='putz')      # weiße Fasche, Bauchgitter mit Blumentöpfen
    fasche(b, L, 'kalk', breit=.11, vor=.018, tief=.15)
    b.fenster(L, .12, 'alu', 'glas', nx=2, ny=1, rb=.04)
    bank(b, W, 'kalk', ueber=.13)
    bauchgitter(b, -W / 2 - .04, W / 2 + .04, -.06, H + .04, 7, 'eisen_w')
    for x, s in ((-.36, 3), (.30, 5)):
        b.dreh([(.06, 0), (.085, .14), (.0, .14)], x, .12, 5, 'ton', y0=-.04)
        busch(b, (x, .24, .12), .15, 'blume', saat=s)

    b = K.teil('og_p_c', 'og', loch=L, sitz=1.0, gewicht=2, familie='putz')        # Fenster mit Klimagerät im Flügel und halb geschlossenem Rollo
    fasche(b, L, 'putz', breit=0, tief=.15)
    b.fenster(L, .12, 'alu', 'glas', nx=2, ny=1, rb=.04)
    bank(b, W, 'beton')
    b.quader(-W / 2 + .04, H * .45, -.11, -.02, H - .04, -.09, 'rollo', ohne='hlruo')
    gitter(b, -W / 2 - .05, -.03, W / 2 + .05, H + .05, .03, 8, 2, 'eisen_a', paar=True)

    WK_, HK_ = .6, .5
    LK = rechteck(WK_, HK_)
    b = K.teil('og_p_klein', 'og', loch=LK, sitz=1.65, gewicht=1.3, familie='putz')   # Badfenster mit Glaslamellen
    fasche(b, LK, 'putz', breit=0, tief=.15)
    b.fenster(LK, .10, 'alu', 'glas', nx=1, ny=4, rb=.03, sb=.02)
    gitter(b, -WK_ / 2 - .03, -.03, WK_ / 2 + .03, HK_ + .03, .025, 4, 2, 'eisen_a')

    # ältere Häuser zwischen den neuen: hohes Fenster mit Holzläden, weißer Fasche und Bauchgitter
    WA, HA = 1.0, 1.75
    LA = rechteck(WA, HA)
    b = K.teil('og_alt_a', 'og', loch=LA, sitz=.60, gewicht=2.2, familie='alt')
    fasche(b, LA, 'kalk', breit=.13, vor=.025, tief=.20)
    b.fenster(LA, .16, 'lack', 'glas', nx=2, ny=3)
    bank(b, WA, 'kalk', ueber=.16, aus=.08)
    laden(b, -WA / 2 - .49, -WA / 2 - .01, .03, HA - .02); laden(b, WA / 2 + .01, WA / 2 + .49, .03, HA - .02)
    b = K.teil('og_alt_zu', 'og', loch=LA, sitz=.60, gewicht=1.6, familie='alt')   # Läden zu
    fasche(b, LA, 'kalk', breit=.13, vor=.025, tief=.20)
    b.scheibe(LA, -.12, 'dunkel')
    bank(b, WA, 'kalk', ueber=.16, aus=.08)
    laden(b, -WA / 2 + .005, -.004, .01, HA - .01, z0=-.08); laden(b, .004, WA / 2 - .005, .01, HA - .01, z0=-.08)
    bauchgitter(b, -WA / 2 - .05, WA / 2 + .05, -.08, HA * .62, 6, 'eisen')

    # Balkon: Betonplatte, Eisengeländer, Wäsche und Töpfe
    WT, HT = 1.5, 2.1
    LT = rechteck(WT, HT)
    BX, BZ = 1.28, .85
    b = K.teil('og_balkon', 'og', loch=LT, sitz=.05, gewicht=1.5, balkon=1)
    fasche(b, LT, 'putz', breit=0, tief=.15)
    b.fenster(LT, .12, 'alu', 'glas', nx=2, ny=1, rb=.045)
    b.quader(-BX, -.17, 0, BX, -.03, BZ, 'beton', ohne='h')
    for i in range(15):
        x = -BX + .04 + i * (2 * BX - .08) / 14
        stange(b, (x, -.03, BZ - .04), (x, .95, BZ - .04), .016, 'eisen_a')
    for s in (-1, 1):
        for z in (.2, .42, .64):
            stange(b, (s * (BX - .04), -.03, z), (s * (BX - .04), .95, z), .016, 'eisen_a')
        stange(b, (s * (BX - .04), .95, 0), (s * (BX - .04), .95, BZ - .04), .03, 'eisen_a')
    stange(b, (-BX + .04, .95, BZ - .04), (BX - .04, .95, BZ - .04), .03, 'eisen_a')
    tuch(b, -.95, -.45, .32, .95, BZ - .02, 'tuch_r'); tuch(b, -.30, .12, .46, .95, BZ - .02, 'tuch_w'); tuch(b, .40, .98, .22, .95, BZ - .02, 'tuch_b')
    b.dreh([(.10, 0), (.14, .24), (.0, .24)], -1.0, .25, 6, 'eimer', y0=-.03); busch(b, (-1.0, .50, .25), .26, 'laub', saat=2)

    b = K.teil('og_balkon_b', 'og', loch=LT, sitz=.05, gewicht=1, balkon=1)        # gemauerte Brüstung, roh geblieben, mit Schüssel
    fasche(b, LT, 'putz', breit=0, tief=.15)
    b.fenster(LT, .12, 'alu', 'glas', nx=2, ny=1, rb=.045)
    b.quader(-BX, -.17, 0, BX, -.03, BZ, 'beton', ohne='h')
    b.quader(-BX, -.03, BZ - .11, BX, .90, BZ, 'hohl', ohne='u')
    b.quader(-BX, -.03, 0, -BX + .11, .90, BZ - .11, 'hohl', ohne='uhv'); b.quader(BX - .11, -.03, 0, BX, .90, BZ - .11, 'hohl', ohne='uhv')
    b.quader(-BX - .02, .90, BZ - .13, BX + .02, .95, BZ + .02, 'beton', ohne='')
    tuch(b, -.9, -.3, .25, .955, BZ + .028, 'tuch_g'); b.viereck((-.9, .955, BZ + .028), (-.3, .955, BZ + .028), (-.3, .955, BZ - .14), (-.9, .955, BZ - .14), 'tuch_g')
    busch(b, (.75, 1.12, BZ - .06), .22, 'blume', saat=6); b.dreh([(.09, 0), (.12, .18), (.0, .18)], .75, BZ - .06, 5, 'ton', y0=.95)

    # ---------- Wohnblock: Schiebefenster mit Rollladen, Klimakasten; Fenstertüren hinter dem durchlaufenden Balkon ----------
    WBk, HBk = 1.8, 1.3
    LBk = rechteck(WBk, HBk)

    def blockfenster(name, gewicht, rollo, klima):
        b = K.teil(name, 'og', loch=LBk, sitz=1.0, gewicht=gewicht, familie='block')
        fasche(b, LBk, 'putz', breit=0, tief=.14)
        b.fenster(LBk, .11, 'alu', 'glas_b', nx=2, ny=1, rb=.045)
        bank(b, WBk, 'beton', ueber=.05, aus=.05)
        b.quader(-WBk / 2, HBk, 0, WBk / 2, HBk + .20, .02, 'weiss', ohne='h')                     # Rollladenkasten
        if rollo:
            b.quader(-WBk / 2 + .02, HBk * (1 - rollo), -.07, WBk / 2 - .02, HBk, -.05, 'rollo', ohne='hlro')
        if klima:   # Fenstergerät: Kasten unter der Bank, tropft auf die Wand
            b.quader(.25, -.50, 0, .85, -.10, .30, 'weiss', ohne='h')
            b.viereck((.28, -.47, .302), (.82, -.47, .302), (.82, -.13, .302), (.28, -.47 + .34, .302), 'klima')
        return b
    blockfenster('og_bl_a', 4, .35, True)
    blockfenster('og_bl_b', 3, .8, False)
    blockfenster('og_bl_c', 2.5, 0, False)

    WD, HD = 2.0, 2.15
    LD = rechteck(WD, HD)

    def balkontuer(name, gewicht, was):
        b = K.teil(name, 'og', loch=LD, sitz=.06, gewicht=gewicht, familie='bltuer')
        fasche(b, LD, 'putz', breit=0, tief=.14)
        b.fenster(LD, .11, 'alu', 'glas_b', nx=2, ny=1, rb=.05)
        if was == 'waesche':   # Wäscheständer
            for x in (-.75, .15):
                kette(b, [(x, 0, .35), (x, 1.05, .55), (x, 0, .75)], .02, 'alu')
            for z_, m_, x0, x1, y0 in ((.47, 'tuch_w', -.7, -.2, .45), (.55, 'tuch_b', -.6, .1, .50), (.63, 'tuch_r', -.3, .1, .40)):
                beid(b, [(x0, y0, z_), (x1, y0, z_), (x1, 1.0, z_ + .02), (x0, 1.0, z_ + .02)], m_)
        if was == 'pflanzen':
            for x, z_, r_, s in ((-1.15, .55, .30, 11), (1.1, .7, .36, 12)):
                b.dreh([(.13, 0), (.17, .30), (.0, .30)], x, z_, 6, 'ton', y0=0); busch(b, (x, .30 + r_, z_), r_, 'laub', saat=s, s=(1, 1.4, 1))
        if was == 'klima':     # Außengerät an der Wand neben der Tür
            b.quader(1.08, 1.55, 0, 1.40 + .38, 2.10, .28, 'weiss', ohne='h')
            b.viereck((1.12, 1.59, .282), (1.74, 1.59, .282), (1.74, 2.06, .282), (1.12, 2.06, .282), 'klima')
        return b
    balkontuer('og_blt_a', .0007, 'waesche'); balkontuer('og_blt_b', .0008, 'pflanzen'); balkontuer('og_blt_c', .0006, 'klima'); balkontuer('og_blt_d', .0006, None)

    # durchlaufender Balkon: Betonplatte, unten gemauerte Brüstung in Hausfarbe, darüber getöntes Glas mit Handlauf, niedrige Trennwand an jedem Stoß
    BT = 1.15
    b = K.teil('lauf_bl_balkon', 'lauf', breite=BW, ebene=list(range(1, 40)), anteil=.6, vorn=1, reihe='bltuer')
    b.profil([(0, -.17), (BT, -.17), (BT, 0), (0, 0)], 0, BW, 'beton')
    b.quader(0, 0, BT - .10, BW, .50, BT, 'putz', ohne='u')
    b.quader(0, .50, BT - .06, BW, 1.02, BT - .04, 'glas_b', ohne='lruo')
    b.quader(0, 1.02, BT - .09, BW, 1.07, BT - .01, 'alu', ohne='lr')
    for x in (.75, 1.5, 2.25):
        b.quader(x - .02, .50, BT - .075, x + .02, 1.02, BT - .025, 'alu', ohne='ou')
    for xa, xb in ((0, .05), (BW - .05, BW)):
        b.quader(xa, 0, 0, xb, 1.07, BT - .10, 'putz', ohne='uhv')

    # ---------- Erdgeschoss ----------
    WS, HS = 2.4, 2.35
    LS = rechteck(WS, HS)

    def ladenkopf(name, gewicht, schildmat):
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.05, gewicht=gewicht, boden=1, breit=1)
        fasche(b, LS, 'beton', breit=.08, vor=.025, tief=.12, offen=True)
        b.quader(-WS / 2 - .08, -.05, 0, WS / 2 + .08, 0, .28, 'beton', ohne='hu')            # Schwelle
        b.quader(-1.22, HS + .08, 0, 1.22, HS + .52, .018, schildmat, ohne='h')              # gemaltes Schriftfeld über dem Tor
        return b

    b = ladenkopf('eg_laden_zu', 3, 'schild_a')            # Rolltor unten, Vorhängeschloss
    b.scheibe(LS, -.10, 'rolltor')
    b.quader(-WS / 2, 0, -.10, WS / 2, .08, -.06, 'eisen', ohne='hlru')
    b.quader(-.05, .08, -.10, .05, .20, -.07, 'eisen', ohne='h')

    b = ladenkopf('eg_laden_auf', 2.6, 'schild_b')         # offener Krämerladen: Verkauf durchs Gitter, Regale dahinter, blaue Plane als Sonnendach
    b.scheibe(LS, -.95, 'ware')
    b.viereck((-WS / 2, 0, -.95), (-WS / 2, 0, -.12), (-WS / 2, HS, -.12), (-WS / 2, HS, -.95), 'innen'); b.viereck((WS / 2, 0, -.12), (WS / 2, 0, -.95), (WS / 2, HS, -.95), (WS / 2, HS, -.12), 'innen')
    b.viereck((-WS / 2, HS, -.95), (-WS / 2, HS, -.12), (WS / 2, HS, -.12), (WS / 2, HS, -.95), 'innen'); b.viereck((-WS / 2, 0, -.12), (-WS / 2, 0, -.95), (WS / 2, 0, -.95), (WS / 2, 0, -.12), 'innen')
    b.quader(-WS / 2, HS - .30, -.12, WS / 2, HS, -.08, 'rolltor', ohne='hlro')                # aufgerolltes Tor
    b.quader(-WS / 2, 0, -.40, .35, .95, -.14, 'blech', ohne='hlu')                            # Theke
    gitter(b, -WS / 2, .95, .35, HS - .30, -.14, 12, 3, 'eisen')
    for x, m_ in ((.55, 'tuch_r'), (.80, 'tuch_g'), (1.02, 'tuch_w')):                           # Ware am Türpfosten
        b.quader(x - .09, 1.2, -.13, x + .09, 1.95, -.06, m_, ohne='h')
    PY, PZ = HS + .02, 1.35
    beid(b, [(-WS / 2 - .15, PY - .55, PZ), (WS / 2 + .15, PY - .50, PZ), (WS / 2 + .15, PY, .03), (-WS / 2 - .15, PY, .03)], 'plane', d=(0, -.008, 0))
    for x in (-WS / 2 - .13, WS / 2 + .13):
        stange(b, (x, PY - .52, PZ - .02), (x, 0, PZ + .12), .035, 'eisen')

    b = ladenkopf('eg_laden_b', 2.2, 'schild_c')           # Tor halb oben, dahinter dunkel, gestrichenes Rolltor
    b.scheibe(LS, -.60, 'innen')
    b.quader(-WS / 2, HS * .45, -.10, WS / 2, HS, -.07, 'rolltor_a', ohne='hlro')
    b.viereck((-WS / 2, 0, -.60), (-WS / 2, 0, -.10), (-WS / 2, HS * .45, -.10), (-WS / 2, HS * .45, -.60), 'innen'); b.viereck((WS / 2, 0, -.10), (WS / 2, 0, -.60), (WS / 2, HS * .45, -.60), (WS / 2, HS * .45, -.10), 'innen')
    b.quader(-.95, 0, -.55, -.25, .62, -.16, 'bretter', ohne='hu'); b.quader(.1, 0, -.50, .9, .40, -.16, 'ware', ohne='hu')

    b = ladenkopf('eg_laden_c', 1.6, 'schild_e')           # Obstladen: Kisten vor der Tür, gestreifte Markise
    b.scheibe(LS, -.70, 'ware')
    b.quader(-WS / 2, HS - .25, -.12, WS / 2, HS, -.08, 'rolltor', ohne='hlro')
    b.viereck((-WS / 2, 0, -.70), (-WS / 2, 0, -.12), (-WS / 2, HS, -.12), (-WS / 2, HS, -.70), 'innen'); b.viereck((WS / 2, 0, -.12), (WS / 2, 0, -.70), (WS / 2, HS, -.70), (WS / 2, HS, -.12), 'innen')
    for x0, x1, h_, m_ in ((-1.15, -.55, .42, 'tuch_g'), (-.5, .1, .55, 'tuch_r'), (.2, .8, .40, 'laub')):
        b.quader(x0, 0, .05, x1, h_, .55, 'bretter', ohne='hu')
        b.viereck((x0 + .03, h_ + .002, .52), (x1 - .03, h_ + .002, .52), (x1 - .03, h_ + .002, .08), (x0 + .03, h_ + .002, .08), m_)
    MY, MZ = HS + .03, .95
    beid(b, [(-WS / 2 - .1, MY - .42, MZ), (WS / 2 + .1, MY - .42, MZ), (WS / 2 + .1, MY, .03), (-WS / 2 - .1, MY, .03)], 'streif', d=(0, -.008, 0))
    beid(b, [(-WS / 2 - .1, MY - .58, MZ), (WS / 2 + .1, MY - .58, MZ), (WS / 2 + .1, MY - .42, MZ), (-WS / 2 - .1, MY - .42, MZ)], 'streif')

    WE, HE = .95, 2.5
    LE = rechteck(WE, HE)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LE, sitz=.15, gewicht=2, boden=1)      # Blechtür mit vergittertem Oberlicht, Betonstufe
    fasche(b, LE, 'putz', breit=0, tief=.14, offen=True)
    b.scheibe(rechteck(WE, 2.08), -.10, 'blech')
    b.scheibe(rechteck(WE, HE - 2.12, 2.12), -.12, 'glas')
    b.quader(-WE / 2, 2.08, -.12, WE / 2, 2.14, -.07, 'blech', ohne='hlr')
    gitter(b, -WE / 2, 2.14, WE / 2, HE, -.07, 6, 0, 'eisen_a')
    for y in (.5, 1.05, 1.6):                                                           # Sicken im Türblatt
        b.quader(-WE / 2 + .08, y - .02, -.10, WE / 2 - .08, y + .02, -.085, 'blech', ohne='hlr')
    b.dreh([(.0, 0), (.03, .0), (.035, .03), (.0, .05)], .33, -.10, 5, 'eisen', y0=1.02)
    b.quader(-WE / 2 - .2, -.15, 0, WE / 2 + .2, 0, .32, 'beton', ohne='hu')

    WA2, HA2 = 1.15, 2.55
    LA2 = rechteck(WA2, HA2)
    b = K.teil('eg_alt_tuer', 'eg', art='tuer', loch=LA2, sitz=.15, gewicht=1.2, boden=1)   # alte zweiflüglige Holztür mit Ziernägeln in weißer Fasche
    fasche(b, LA2, 'kalk', breit=.14, vor=.03, tief=.22, offen=True)
    b.scheibe(LA2, -.20, 'nagel')
    b.quader(-.014, 0, -.20, .014, HA2, -.185, 'lack', ohne='hou')
    b.quader(-WA2 / 2 - .22, -.15, 0, WA2 / 2 + .22, 0, .34, 'beton', ohne='hu')

    WG, HG = 2.5, 2.4
    LG = rechteck(WG, HG)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.03, gewicht=1.8, boden=1, breit=1)   # Blechtor der Garage mit Schlupftür, oben Spitzen
    fasche(b, LG, 'beton', breit=.08, vor=.025, tief=.10, offen=True)
    b.scheibe(rechteck(WG, 2.0), -.08, 'blech')
    b.scheibe(rechteck(WG, HG - 2.0, 2.0), -.30, 'dunkel')
    for x in (-WG / 2 + .03, -.02, .02, WG / 2 - .03):
        b.quader(x - .03, 0, -.08, x + .03, 2.0, -.05, 'blech', ohne='hou')
    for y in (.03, 1.0, 1.97):
        b.quader(-WG / 2, y - .03, -.08, WG / 2, y + .03, -.055, 'blech', ohne='hlr')
    for i in range(16):
        x = -WG / 2 + .08 + i * (WG - .16) / 15
        stange(b, (x, 2.0, -.07), (x, HG - .03, -.07), .018, 'eisen_a')

    WF2, HF2 = 1.4, 1.15
    LF2 = rechteck(WF2, HF2)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LF2, sitz=1.15, gewicht=3)             # Fenster zur Straße im Gitterkasten
    fasche(b, LF2, 'putz', breit=0, tief=.15)
    b.fenster(LF2, .12, 'alu', 'glas', nx=2, ny=1, rb=.04)
    bank(b, WF2, 'beton')
    gitter(b, -WF2 / 2 - .06, -.06, WF2 / 2 + .06, HF2 + .06, .10, 10, 3, 'eisen_a')
    for x in (-WF2 / 2 - .06, WF2 / 2 + .06):
        for y in (-.06, HF2 + .06):
            stange(b, (x, y, 0), (x, y, .11), .016, 'eisen_a')

    WH, HH = 2.3, 2.5
    LH = rechteck(WH, HH)
    b = K.teil('eg_bl_eingang', 'eg', art='tuer', loch=LH, sitz=.12, gewicht=1, boden=1, breit=1)   # Hauseingang des Wohnblocks: Glastür hinter dem Gittertor, Betonvordach
    fasche(b, LH, 'putz', breit=0, tief=.45, offen=True)
    b.fenster(LH, .42, 'alu', 'glas_b', nx=3, ny=1, rb=.05)
    for i in range(17):
        x = -WH / 2 + .03 + i * (WH - .06) / 16
        stange(b, (x, 0, -.05), (x, HH, -.05), .02, 'eisen_a')
    for y in (.08, 1.1, HH - .08):
        stange(b, (-WH / 2, y, -.03), (WH / 2, y, -.03), .035, 'eisen_a')
    b.quader(-WH / 2 - .35, HH + .06, 0, WH / 2 + .35, HH + .20, .95, 'beton', ohne='h')
    b.quader(-WH / 2 - .25, -.12, 0, WH / 2 + .25, 0, .50, 'beton', ohne='hu')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=2.0)            # Rand der Dachdecke
    b.profil([(0, -.24), (.09, -.24), (.09, -.03), (.06, 0), (0, 0)], 0, 2.0, 'beton')
    b = K.teil('band', 'band', breite=2.0)            # Deckenrand zwischen den Geschossen
    b.profil([(0, -.16), (.045, -.16), (.045, .10), (0, .10)], 0, 2.0, 'beton')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # Zementsockel, vom Spritzwasser dunkel
    b.profil([(0, 0), (.025, 0), (.025, .50), (0, .53)], 0, 2.0, 'zement')

    b = K.teil('krone_eisen', 'krone', breite=9.0)    # Stützenstummel mit Bewehrungseisen: hier kommt irgendwann das nächste Geschoss
    for x in (.2, 3.05, 5.95, 8.8):
        h = ATT + .2 + rz.random() * .45
        b.quader(x - .15, 0, -.28, x + .15, h, .016, 'beton', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, -.13 + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .16, h + .45 + rz.random() * .55, o[2] + (rz.random() - .5) * .16), .026, 'rost')

    # ---------- Dach ----------
    b = K.teil('dach_tank', 'dach', gewicht=4, nur='flach')         # schwarzer Wassertank auf gemauertem Sockel, Rohr nach unten
    b.quader(-.7, -.1, -.7, .7, 1.0, .7, 'hohl_d', ohne='u')
    b.quader(-.78, 1.0, -.78, .78, 1.10, .78, 'beton_d')
    b.dreh([(.55, 1.10), (.58, 1.22), (.56, 1.50), (.58, 1.56), (.56, 1.86), (.58, 1.92), (.50, 2.22), (.22, 2.34), (.20, 2.40), (.0, 2.40)], 0, 0, 10, 'tank_s')
    kette(b, [(.5, 1.25, .0), (.95, 1.25, .0), (.95, -.1, .0)], .05, 'weiss', n=4)

    b = K.teil('dach_tank_b', 'dach', gewicht=2.5, nur='flach')     # blauer Tank mit Deckel auf Betonplatte und vier Ziegelpfeilern, daneben eine Schüssel
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.quader(sx * .62 - .14, -.1, sz * .62 - .14, sx * .62 + .14, .75, sz * .62 + .14, 'hohl_d', ohne='uo')
    b.quader(-.85, .75, -.85, .85, .87, .85, 'beton_d')
    b.dreh([(.58, .87), (.72, 1.60), (.74, 1.66), (.70, 1.70), (.30, 1.80), (.0, 1.80)], 0, 0, 10, 'tank_b')
    stange(b, (1.7, -.1, .4), (1.7, 1.5, .4), .05, 'eisen')
    for i in range(8):
        t0, t1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
        p = lambda t, r_=.42: (1.7 + .12 + r_ * math.cos(t) * .5, 1.55 + r_ * math.sin(t), .4 + .25 - r_ * math.cos(t) * .6)
        beid(b, [(1.7 + .02, 1.50, .4 + .12), p(t0), p(t1)], 'weiss', d=(-.006, 0, -.006))

    b = K.teil('dach_eisen', 'dach', gewicht=4, nur='flach')        # angefangenes Geschoss: Stützen mit Eisen, ein Stück Mauer, ein Stapel Ziegel
    for x, z in ((-1.6, -1.5), (1.6, -1.5), (-1.6, 1.5), (1.6, 1.5)):
        h = .9 + rz.random() * .8
        b.quader(x - .15, -.1, z - .15, x + .15, h, z + .15, 'beton_d', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, z + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .2, h + .5 + rz.random() * .7, o[2] + (rz.random() - .5) * .2), .026, 'rost')
    b.quader(-1.45, -.1, -1.58, 1.45, .95, -1.44, 'hohl_d', ohne='u')
    b.quader(-1.58, -.1, -1.35, -1.44, 1.45, .2, 'hohl_d', ohne='u')
    b.quader(.2, -.1, .3, 1.1, .50, .8, 'hohl_d', ohne='u')

    b = K.teil('dach_haus', 'dach', gewicht=2.5, nur='flach')       # Treppenhaus aufs Dach unter Wellblech, daneben die Wäscheleine
    b.quader(-1.3, -.1, -1.1, 1.3, 2.2, 1.1, 'hohl_d', ohne='uo')
    beid(b, [(-1.5, 2.18, 1.35), (1.5, 2.18, 1.35), (1.5, 2.50, -1.35), (-1.5, 2.50, -1.35)], 'well', d=(0, -.012, 0))
    b.viereck((-1.3, 2.2, -1.1), (1.3, 2.2, -1.1), (1.3, 2.47, -1.1), (-1.3, 2.47, -1.1), 'hohl_d')
    b.viereck((-.42, 0, 1.11), (.42, 0, 1.11), (.42, 1.92, 1.11), (-.42, 1.92, 1.11), 'blech')
    stange(b, (3.9, -.1, .7), (3.9, 1.95, .7), .05, 'eisen'); stange(b, (1.3, 1.85, .7), (3.9, 1.85, .7), .014, 'eisen')
    for x0, x1, y0, m_ in ((1.5, 1.95, .95, 'tuch_w'), (2.05, 2.35, 1.25, 'tuch_b'), (2.45, 2.95, .85, 'tuch_r'), (3.05, 3.4, 1.1, 'tuch_w'), (3.45, 3.8, 1.3, 'tuch_g')):
        tuch(b, x0, x1, y0, 1.85, .7, m_)

    b = K.teil('dach_well', 'dach', gewicht=2, nur='flach')         # Wellblechdach auf Holzpfosten, mit Steinen beschwert: Waschplatz, Abstellecke
    for x, z, h in ((-1.5, -1.1, 2.3), (1.5, -1.1, 2.3), (-1.5, 1.1, 2.0), (1.5, 1.1, 2.0)):
        stange(b, (x, -.1, z), (x, h, z), .09, 'bretter', n=4)
    beid(b, [(-1.8, 1.96, 1.4), (1.8, 1.96, 1.4), (1.8, 2.36, -1.4), (-1.8, 2.36, -1.4)], 'well', d=(0, -.012, 0))
    for x, z in ((-1.2, .6), (.3, -.5), (1.3, .9)):
        klumpen(b, (x, 2.13 - z * .143, z), .13, 'beton_d', n=5, m=2, saat=int(x * 10 + 30), s=(1.2, .6, 1))
    b.quader(-1.3, -.1, -.9, -.3, .8, -.3, 'beton_d', ohne='u')                                 # Waschbecken aus Beton
    b.dreh([(.20, 0), (.24, .5), (.22, .52), (.0, .52)], .8, -.6, 7, 'tank_b', y0=-.1)        # Regentonne

    b = K.teil('dach_bl', 'dach', gewicht=1, nur='flach')           # Wohnblock: Aufzugshaus mit Wasserbehälter aus Beton, Antennen
    b.quader(-2.2, -.1, -1.8, 2.2, 2.6, 1.8, 'putz_d', ohne='u')
    b.quader(-1.4, 2.6, -1.2, 1.4, 4.3, 1.2, 'beton_d', ohne='u')
    b.viereck((-.45, 0, 1.81), (.45, 0, 1.81), (.45, 2.0, 1.81), (-.45, 2.0, 1.81), 'blech')
    for x, h in ((1.9, 3.4), (-1.8, 2.4)):
        stange(b, (x, 2.6, 1.5), (x, 2.6 + h, 1.5), .04, 'eisen')
        for y in (h - .2, h - .55, h - .9):
            stange(b, (x - .5, 2.6 + y, 1.5), (x + .5, 2.6 + y, 1.5), .02, 'eisen')

    # ---------- Anbauten ----------
    # Kabel: läuft als Band die ganze Straßenseite entlang; an jedem Stoß ein Halter, dazwischen hängen die Leitungen durch
    b = K.teil('lauf_kabel', 'lauf', breite=BW, ebene=[1], anteil=.65)
    b.quader(-.03, -.34, 0, .03, -.02, .05, 'rost', ohne='h')
    for y, sag, z, d in ((-.06, .10, .07, .022), (-.13, .16, .09, .028), (-.19, .07, .06, .018), (-.26, .20, .08, .034), (-.31, .12, .07, .02)):
        kette(b, [(BW * t, y - sag * 4 * t * (1 - t), z + .02 * math.sin(t * 9 + y * 40)) for t in (0, .18, .4, .6, .82, 1)], d, 'kabel')
    kette(b, [(.05, -.26, .09), (.14, -.52, .11), (.27, -.58, .10), (.38, -.46, .11), (.30, -.30, .09)], .026, 'kabel')   # aufgerollter Rest

    b = K.teil('anbau_zaehler', 'anbau', platz='grenze', hoehe=1.35, anteil=.12, geschosse='eg')    # Zählerkasten, das Rohr führt hinauf zu den Kabeln
    b.quader(-.15, 0, 0, .15, .40, .12, 'weiss', ohne='h')
    b.viereck((-.10, .16, .122), (.10, .16, .122), (.10, .34, .122), (-.10, .34, .122), 'glas')
    stange(b, (.06, .40, .05), (.06, 1.75, .05), .03, 'weiss', n=4)

    b = K.teil('anbau_klima', 'anbau', platz='fenster', hoehe=-.66, anteil=.16, geschosse='og', fern=1)   # Außengerät auf zwei Winkeln, Schlauch nach unten
    b.quader(-1.3, 0, .06, -.5, .55, .36, 'weiss')
    b.viereck((-1.25, .05, .362), (-.55, .05, .362), (-.55, .50, .362), (-1.25, .50, .362), 'klima')
    for x in (-1.2, -.6):
        stange(b, (x, -.02, 0), (x, -.02, .38), .03, 'eisen')
    stange(b, (-1.34, .3, .1), (-1.36, -.9, .02), .03, 'kabel')

    b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=2.6, anteil=.10, geschosse='eg')   # Nasenschild
    b.quader(-.025, 0, .16, .025, .42, 1.04, 'schild_d')
    stange(b, (0, .36, 0), (0, .36, .18), .03, 'eisen'); stange(b, (0, .06, 0), (0, .06, .18), .03, 'eisen')

    b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.6, anteil=.07, geschosse='og')   # Schüssel am Wandarm
    stange(b, (0, 0, 0), (0, .05, .45), .04, 'eisen'); stange(b, (0, .05, .45), (0, .35, .45), .04, 'eisen')
    for i in range(8):
        t0, t1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8
        p = lambda t, r_=.36: (.10 + r_ * math.cos(t) * .8, .42 + r_ * math.sin(t), .55 + .16 - r_ * math.cos(t) * .5)
        beid(b, [(0, .38, .48), p(t0), p(t1)], 'weiss', d=(-.005, 0, -.006))

    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.10, geschosse='eg')     # Pflanzen in Farbeimern und Tontöpfen am Wandfuß
    for x, z_, r_, hh, m_, lm, s in ((-.30, .28, .15, .28, 'eimer', 'laub', 21), (.18, .24, .19, .34, 'ton', 'blume', 22)):
        b.dreh([(r_ * .8, 0), (r_, hh), (.0, hh)], x, z_, 6, m_, y0=0)
        busch(b, (x, hh + r_ * 1.5, z_), r_ * 1.7, lm, saat=s, s=(1, 1.3, 1))

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'lateinamerika', 'putz', 'plastered_wall', 2.0, hell=.82)                      # feiner Putz, farblos: die Hausfarbe kommt von der Seite
        kachel(K, 'lateinamerika', 'hohl', 'Bricks088', 1.5, farbe=(.92, .86, .82))             # rote Hohlziegel
        kachel(K, 'lateinamerika', 'fliese', 'rounded_square_tiled_wall', 2.0, hell=.82)        # Kleinmosaik der Wohnblöcke
        kachel(K, 'lateinamerika', 'dach', 'Concrete036', 4.0, hell=.70, orm=True)              # Estrich der Flachdächer

    # ---------- Regeln ----------
    BUNT = ['#e6c768', '#dcaa58', '#d48a70', '#c26a58', '#5f97c0', '#4f79a8', '#66a79e', '#88b284', '#f0e9d8', '#e8d9b8', '#e3a497', '#c795b2', '#f2efe6', '#d9b98c', '#97c2d0', '#e6b894', '#ece2c6', '#e9d28a']
    AKZ = ['#3d6a9a', '#2f6a4a', '#8a2f2a', '#5a4636', '#2a2c30', '#b08a2a', '#7a7d80', '#1f4f5a', '#a8502c']
    DACH = lambda kamine: {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#cfc7b8', 'kamine': kamine, 'attika': ATT}
    K.regeln = {
        'feld': [2.7, 3.4], 'geschoss': 2.8, 'erdgeschoss': 3.3, 'rand': .3,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'hohl', 'abplatzen': .28, 'feucht': .55, 'algen': .15, 'flecken': .6, 'gewicht': 1, 'farben': BUNT, 'familien': ['putz', 'alt']},
        'waende': [{'name': 'roh', 'kachel': 'hohl', 'abplatzen': 0, 'feucht': .35, 'algen': .1, 'flecken': .5, 'gewicht': 1, 'farben': ['#ffffff', '#f4e8de', '#ebdfd2', '#fff3ea'], 'familien': ['roh'], 'eg': 'putz', 'egAnteil': .7}],
        'brandwand': {'art': 'roh', 'farbe': '#f1e6da'},
        'farben': {'wand': BUNT, 'akzent': AKZ},
        'dach': DACH(1.9), 'haus': {'breite': [6, 11], 'traufsprung': 2.8},
        'balkon': .4, 'balkonGeschosse': [1, 2, 3, 4, 5], 'edel': 0, 'band': .35, 'baender': 'alle', 'dg': 0, 'krone': .55, 'symmetrie': .15,
        'tueren': {'abstand': 10, 'mitte': .3, 'wand': 2.6}, 'hof': {'fenster': .6},
    }
    DT = lambda **g: [T(n, gewicht=w) for n, w in g.items()]
    regeln_block = {
        'feld': [2.8, 3.4], 'geschoss': 2.9, 'erdgeschoss': 3.6, 'rand': .35,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'hohl', 'abplatzen': .06, 'feucht': .4, 'algen': .1, 'flecken': .75, 'gewicht': 1.4},
        'waende': [{'name': 'fliese', 'kachel': 'fliese', 'abplatzen': 0, 'feucht': .35, 'algen': .05, 'flecken': .5, 'gewicht': 1}],
        'brandwand': {'art': 'putz', 'farbe': '#b9b4a8'},
        'farben': {'wand': ['#e9e2d0', '#d9cfb8', '#f0ece2', '#c9b79a', '#b9c4c9', '#d6c3a0', '#e0a98a', '#cfd8c0', '#e6d9a8', '#b8aa98', '#f3efe6', '#a9b8b0', '#d8b89c'], 'akzent': ['#5a5d60', '#2a2c30', '#3d6a9a', '#2f6a4a', '#7a4a36', '#8a8d90']},
        'dach': DACH(1.2), 'haus': {'breite': [16, 30], 'traufsprung': 6},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .5,
        'tueren': {'abstand': 22, 'mitte': .5, 'wand': 3.0}, 'hof': {'fenster': .8},
    }
    abschluss(K, vorschau, [['eg_laden_zu', 'eg_tuer', 'eg_laden_auf', 'eg_tor', 'eg_fenster', 'eg_laden_b', 'eg_alt_tuer', 'eg_laden_c', 'eg_bl_eingang'],
                            ['og_roh_a', 'og_roh_leer', 'og_roh_b', 'og_roh_putz', 'og_p_a', 'og_balkon', 'og_p_b', 'og_alt_a', 'og_bl_a'],
                            ['og_roh_loch', 'og_roh_a', 'og_roh_putz', 'og_roh_b', 'og_p_c', 'og_balkon_b', 'og_p_klein', 'og_alt_zu', 'og_blt_a'],
                            ['dach_tank', 'dach_tank_b', 'dach_eisen', 'dach_haus', 'dach_well', 'og_bl_b', 'og_bl_c', 'og_blt_b', 'og_blt_c']], (.72, .45, .16), (.05, .16, .30), BW, [
        ('lateinamerika', [
            T('og_roh_a'), T('og_roh_b'), T('og_roh_leer'), T('og_roh_loch'), T('og_roh_putz'), T('og_p_a'), T('og_p_b'), T('og_p_c'), T('og_p_klein'), T('og_alt_a'), T('og_alt_zu'), T('og_balkon'), T('og_balkon_b'),
            T('eg_laden_zu'), T('eg_laden_auf'), T('eg_laden_b'), T('eg_laden_c'), T('eg_tuer'), T('eg_alt_tuer'), T('eg_tor'), T('eg_fenster'), T('sims'), T('band'), T('sockel'), T('krone_eisen'),
            *DT(dach_tank=4, dach_tank_b=2.5, dach_eisen=4, dach_haus=2.5, dach_well=2), T('lauf_kabel'), T('anbau_zaehler'), T('anbau_klima', anteil=.08), T('anbau_schild'), T('anbau_schuessel'), T('anbau_toepfe')], K.regeln, ['putz', 'hohl', 'dach']),
        ('lateinamerika_block', [
            T('og_bl_a'), T('og_bl_b'), T('og_bl_c'), T('og_p_klein', familie='block', gewicht=1.2), T('og_blt_a'), T('og_blt_b'), T('og_blt_c'), T('og_blt_d'), T('lauf_bl_balkon'),
            T('eg_bl_eingang'), T('eg_tuer', gewicht=.4), T('eg_laden_zu', gewicht=2), T('eg_laden_b', gewicht=2), T('eg_laden_c', gewicht=1.2), T('eg_laden_auf', gewicht=1), T('eg_tor', gewicht=2), T('eg_fenster', gewicht=2),
            T('sims'), T('sockel'), *DT(dach_bl=3, dach_tank_b=1, dach_tank=1), T('lauf_kabel', anteil=.3), T('anbau_klima', anteil=.22), T('anbau_schild', anteil=.06), T('anbau_schuessel', anteil=.03)], regeln_block, ['putz', 'hohl', 'fliese', 'dach']),
    ])


# =====================================================================================================================
# Backlauf 2: Kolonialstadt und Gründerzeit
# =====================================================================================================================
NEIG = 22                                   # Dachneigung der Kolonialhäuser: die Sparrenköpfe des Gesimses folgen ihr
TAN = math.tan(R(NEIG))


def holzgitter(K, name, teilung=.07, tint='akzent'):
    """Celosía: Gitterwerk aus gekreuzten Leisten, dahinter dunkel (Kastenbalkone von Lima)"""
    k = K._neu(name, tint, .9)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(.74 / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    u = k.plus(k.x, k.z)
    s1 = k.math('SINE', k.mal(k.plus(u, k.y), math.pi / teilung)); s2 = k.math('SINE', k.mal(k.math('SUBTRACT', u, k.y), math.pi / teilung))
    loch = k.spanne(k.math('ABSOLUTE', k.mal(s1, s2)), .34, .46, 0, 1)
    c = k.mix(loch, c, (.010, .008, .007))
    c, r, nrm = K._altern(k, c, .7, .5, .08, .15, 0, DRECK, .003, .3, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., loch), 1., .012, nrm))


def sparren(b, x, d, y0, h, lang, mat, oben=False):
    """Sparrenkopf: Balken, der von der Wand aus schräg nach unten vorsteht (Neigung des Dachs)"""
    xa, xb, f = x - d / 2, x + d / 2, lang * TAN
    b.viereck((xa, y0 - h, 0), (xa, y0 - h - f, lang), (xa, y0 - f, lang), (xa, y0, 0), mat)
    b.viereck((xb, y0 - h - f, lang), (xb, y0 - h, 0), (xb, y0, 0), (xb, y0 - f, lang), mat)
    b.viereck((xa, y0 - h, 0), (xb, y0 - h, 0), (xb, y0 - h - f, lang), (xa, y0 - h - f, lang), mat)
    b.viereck((xa, y0 - h - f, lang), (xb, y0 - h - f, lang), (xb, y0 - f, lang), (xa, y0 - f, lang), mat)
    if oben:
        b.viereck((xa, y0 - f, lang), (xb, y0 - f, lang), (xb, y0, 0), (xa, y0, 0), mat)


def pultdach(b, x0, x1, yw, z1, fall, oben, unten, dick=.07):
    """Kleines Ziegeldach an der Wand: von yw an der Wand um `fall` nach vorn abfallend bis z1"""
    b.viereck((x0, yw - fall, z1), (x1, yw - fall, z1), (x1, yw, 0), (x0, yw, 0), oben)
    b.viereck((x0, yw - dick, 0), (x1, yw - dick, 0), (x1, yw - fall - dick, z1), (x0, yw - fall - dick, z1), unten)
    b.viereck((x0, yw - fall - dick, z1), (x1, yw - fall - dick, z1), (x1, yw - fall, z1), (x0, yw - fall, z1), unten)
    b.viereck((x0, yw - dick, 0), (x0, yw - fall - dick, z1), (x0, yw - fall, z1), (x0, yw, 0), unten)
    b.viereck((x1, yw - fall - dick, z1), (x1, yw - dick, 0), (x1, yw, 0), (x1, yw - fall, z1), unten)


def stab3(b, x, z, h, mat, y0=0., r=.034, n=3):
    """Gedrechselter Stab in sparsamer Form: Fuß, Bauch, Hals"""
    b.dreh([(r * .72, 0), (r, h * .30), (r * .46, h * .64), (r * .78, h)], x, z, n, mat, y0=y0)


def alt(aus, vorschau):
    K = Bausatz('lateinamerika_alt', a[0], aus)
    K.schrift = bpy.data.images.load(SCHRIFT)
    # ---------- Materialien ----------
    SCHIMMEL = (.07, .065, .055)      # in den Tropen laufen schwarze Schlieren von jedem Vorsprung
    K.foto('kalk', 'plastered_wall', 2.0, hell=.76, farbe=(1., .98, .93), schmutz=.75, var=.1, streifen=.6, relief=.7, kante=.009, dreck=SCHIMMEL, dichte=.8)        # weiß gekalkte Faschen und Gesimse
    K.foto('putz', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.4, relief=.7, kante=.008, dreck=SCHIMMEL, dichte=.6)
    K.foto('putz_d', 'plastered_wall', 2.0, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.4, relief=.7, kante=.008, dichte=.22)
    K.foto('stuck', 'plastered_wall', 2.0, tint='wand', hell=.84, schmutz=.8, var=.09, streifen=.55, relief=.6, kante=.007, dreck=(.10, .09, .08), dichte=.9)   # Stuck der Gründerzeit in der Hausfarbe, Ruß in allen Kehlen
    K.foto('band', 'plastered_wall', 2.0, tint='akzent', hell=.70, schmutz=.75, var=.12, streifen=.3, moos=.35, relief=.7, kante=.006, dreck=SCHIMMEL, dichte=.6)   # farbiges Sockelband (zócalo)
    K.foto('stein', 'Travertine009', 1.2, hell=.52, farbe=(1., .95, .84), schmutz=.8, var=.14, streifen=.5, relief=.6, kante=.008, rau_fest=.8, patina=.5, dreck=SCHIMMEL)   # Korallenkalk der Portale
    K.foto('granit', 'Granite002B', 1.0, hell=.34, schmutz=.6, var=.1, streifen=.3, relief=.4, kante=.006, dichte=.6)
    K.foto('holz', 'Wood051', .8, farbe=(.80, .72, .66), schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.7)   # dunkles Tropenholz: Sparren, Balken
    K.foto('pfanne', 'clay_roof_tiles_02', 2.5, schmutz=.45, var=.12, streifen=.15, relief=1.6, kante=0, dreck=SCHIMMEL, dichte=.55)
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.36, farbe=(.98, 1., 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.55)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.55)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.16, schmutz=.55, abrieb=.7, dichte=.8)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.60, schmutz=.6, abrieb=.3)
    nagelholz(K, 'nagel'); holzgitter(K, 'celosia'); blech(K, 'blech')
    lamellen(K, 'rollo', (.66, .66, .66), abstand=.06, tint='akzent', dichte=1.)        # hölzerner Rollvorhang (cortina de enrollar)
    lamellen(K, 'klima', (.62, .62, .60), abstand=.028)
    K.glas('glas', vorhang=.5); K.glas('glas_l', vorhang=.15, dichte=.4)
    K.eisen('eisen'); K.mats['eisen']['dichte'] = 2.5   # dünne Stäbe brauchen im Bild mehr Platz, sonst färben die Nachbarn ab
    K.farbton('messing', (.55, .38, .12), rau=.4, schmutz=.4, var=.1, dichte=.6)
    K.farbton('weiss', (.74, .73, .68), rau=.55, schmutz=.65, var=.1, dichte=.5)
    K.farbton('innen', (.06, .05, .04), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('ton', (.40, .16, .08), rau=.85, schmutz=.6, var=.15, dichte=.6)
    K.farbton('stamm', (.11, .08, .06), rau=.9, schmutz=.3, var=.2, dichte=2.)
    K.farbton('stoff', (.62, .60, .56), rau=.85, tint='akzent', schmutz=.5, var=.12)
    K.farbton('tank', (.36, .36, .35), rau=.6, schmutz=.6, var=.15, dichte=.4)
    ware(K, 'ware')
    laub(K, 'laub'); laub(K, 'bugan', bluete=(.62, .03, .26), anteil=1.5); laub(K, 'blume', bluete=(.65, .08, .05), anteil=.7)
    schild(K, 'schild_a', 'ALMACÉN', -.85, 3.00, 1.7, .30, (.05, .05, .045), (.62, .48, .14))                     # Brett über dem Kolonialladen: Gold auf Schwarz
    schild(K, 'schild_b', 'CAFÉ BAR', -.95, 2.83, 1.9, .30, (.03, .10, .06), (.66, .52, .16))                    # Ladenfront der Gründerzeit: Gold auf Dunkelgrün
    schild(K, 'schild_c', 'LIBRERÍA', -.95, 2.83, 1.9, .30, (.30, .04, .04), (.76, .72, .60))                    # Creme auf Weinrot
    schild(K, 'schild_d', 'FARMACIA', .18, .10, .84, .22, (.72, .70, .64), (.04, .22, .10), achse='z', strich=False)   # Nasenschild

    GEW = [(.16, 0), (.16, .03), (0, .03), (0, -.28)]      # weiße Fasche, dicke Mauer: 28 cm Laibung
    GEWo = lambda L: L[1:] + L[:1]

    def kranz(b, w, y, mat='kalk', aus=.10, ueber=.24):
        """Kleines Gesims über einer Öffnung"""
        b.profil([(0, y), (aus * .6, y), (aus, y + .05), (aus, y + .09), (0, y + .12)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)

    def holzbalkon(b, bx, bz, n, stab=stab3, seite=1, hoch=.92, lack='lack'):
        """Hölzerner Balkon auf Balkenköpfen: Dielen, gedrechselte Stäbe, Handlauf"""
        for i in range(3 if bx < 1.2 else 4):
            x = -bx + .14 + i * (2 * bx - .28) / ((3 if bx < 1.2 else 4) - 1)
            b.quader(x - .05, -.22, 0, x + .05, -.08, bz + .04, 'holz', ohne='ho')
        b.quader(-bx, -.08, 0, bx, -.03, bz, lack, ohne='h')
        for i in range(n):
            stab(b, -bx + .06 + i * (2 * bx - .12) / (n - 1), bz - .06, hoch - .09, lack, y0=-.01)
        for s in (-1, 1):
            for j in range(seite):
                stab(b, s * (bx - .06), (j + .5) * (bz - .12) / seite, hoch - .09, lack, y0=-.01)
            b.quader(s * bx - .09 if s > 0 else -bx, hoch - .10, 0, s * bx if s > 0 else -bx + .09, hoch - .03, bz - .10, lack, ohne='hv')
        b.quader(-bx, hoch - .10, bz - .10, bx, hoch - .03, bz, lack)

    # ---------- Kolonial, Obergeschoss ----------
    WK, HK = 1.15, 2.55
    LKo = rechteck(WK, HK)
    b = K.teil('og_k_a', 'og', loch=LKo, sitz=.10, gewicht=3, familie='kolonial')   # Fenstertür mit offenen Lamellenläden, kleiner Holzbalkon
    b.zug(GEW, LKo, 'kalk'); kranz(b, WK, HK + .17)
    b.fenster(LKo, .26, 'lack', 'glas', nx=2, ny=4)
    laden(b, -WK / 2 - .56, -WK / 2 - .03, .03, HK - .02); laden(b, WK / 2 + .03, WK / 2 + .56, .03, HK - .02)
    holzbalkon(b, 1.0, .58, 8)

    b = K.teil('og_k_zu', 'og', loch=LKo, sitz=.10, gewicht=2, familie='kolonial')  # Läden zu gegen die Mittagshitze
    b.zug(GEW, LKo, 'kalk'); kranz(b, WK, HK + .17)
    b.scheibe(LKo, -.16, 'dunkel')
    laden(b, -WK / 2 + .005, -.004, .01, HK - .01, z0=-.13); laden(b, .004, WK / 2 - .005, .01, HK - .01, z0=-.13)
    holzbalkon(b, 1.0, .58, 8)
    for x, sd in ((-.62, 31), (.55, 32)):                                          # Töpfe mit Geranien auf den Dielen
        b.dreh([(.10, 0), (.14, .22), (.0, .22)], x, .30, 6, 'ton', y0=-.03); busch(b, (x, .42, .30), .22, 'blume', saat=sd)

    WR, HR = 1.05, 1.75
    LR = rechteck(WR, HR)

    def holzkorb(b, w, h, tief, n, y0=0., fuss=.5):
        """Fensterkorb aus gedrechselten Holzstäben auf gemauertem Fuß, darüber ein kleines Dach aus Putz (ventana de reja)"""
        x0, x1 = -w / 2 - .12, w / 2 + .12
        b.profil([(0, y0 - fuss), (.05, y0 - fuss), (.09, y0 - fuss + .10), (tief * .55, y0 - fuss * .45), (tief * .62, y0 - .16), (tief + .04, y0 - .10), (tief + .04, y0 - .02), (tief, y0), (0, y0)], x0 - .03, x1 + .03, 'kalk', enden=True)   # gestufter Fuß (poyo)
        for i in range(n):
            x = x0 + .04 + i * (x1 - x0 - .08) / (n - 1)
            b.stab((x, y0, tief - .04), (x, y0 + h, tief - .04), .036, 'lack')
        for s in (x0 + .04, x1 - .04):
            b.stab((s, y0, tief * .45), (s, y0 + h, tief * .45), .036, 'lack')
        for y in (y0 + .04, y0 + h * .5, y0 + h - .04):
            b.quader(x0, y - .03, tief - .075, x1, y + .03, tief - .005, 'lack', ohne='h')
            for s in (x0, x1 - .07):
                b.quader(s, y - .03, 0, s + .07, y + .03, tief - .075, 'lack', ohne='hv')
        b.profil([(0, y0 + h), (tief + .02, y0 + h), (tief + .07, y0 + h + .06), (tief + .02, y0 + h + .12), (0, y0 + h + .30)], x0 - .05, x1 + .05, 'kalk', enden=True)

    b = K.teil('og_k_reja', 'og', loch=LR, sitz=.85, gewicht=2.2, familie='kolonial')   # Fenster im hölzernen Korb
    b.zug([(0, 0), (0, -.28)], LR, 'kalk')
    b.scheibe(LR, -.20, 'dunkel')
    laden(b, -WR / 2 + .005, -.004, .01, HR - .01, z0=-.17)
    b.viereck((.0, .0, -.19), (.0, HR, -.19), (.36, HR, -.03), (.36, 0, -.03), 'bretter'); b.viereck((.36, 0, -.036), (.36, HR, -.036), (.0, HR, -.196), (.0, .0, -.196), 'bretter')   # ein Flügel steht halb offen
    holzkorb(b, WR, HR, .26, 8, fuss=.42)

    # überdachter Balkon der Stadthäuser von Cartagena: Pfosten tragen ein eigenes kleines Ziegeldach
    WB, HB = 1.2, 2.5
    LB = rechteck(WB, HB)
    BXk, BZk = 1.38, .95
    b = K.teil('og_k_balkon', 'og', loch=LB, sitz=.10, gewicht=1, balkon=1)
    b.zug(GEW, LB, 'kalk')
    b.fenster(LB, .26, 'lack', 'glas', nx=2, ny=4)
    laden(b, -WB / 2 - .56, -WB / 2 - .03, .03, HB - .02); laden(b, WB / 2 + .03, WB / 2 + .56, .03, HB - .02)
    holzbalkon(b, BXk, BZk, 11, seite=2)
    for x in (-BXk + .05, -.46, .46, BXk - .05):
        b.stab((x, .89, BZk - .05), (x, 2.50, BZk - .05), .085, 'lack')
    b.quader(-BXk - .04, 2.50, BZk - .11, BXk + .04, 2.62, BZk + .01, 'lack', ohne='h')
    pultdach(b, -BXk - .08, BXk + .08, 3.05, BZk + .28, .50, 'pfanne', 'holz')
    busch(b, (BXk - .5, 1.12, BZk - .02), .30, 'bugan', saat=41, s=(1.2, .8, .7)); busch(b, (BXk - .38, .55, BZk + .08), .28, 'bugan', saat=42, s=(.8, 1.5, .6)); busch(b, (BXk - .95, 1.05, BZk + .02), .22, 'bugan', saat=43, s=(1.3, .7, .7)); busch(b, (BXk - .6, .0, BZk + .1), .2, 'bugan', saat=44, s=(.9, 1.4, .6))

    # durchlaufender Balkon unter eigenem Ziegeldach, dahinter schlichte Fenstertüren
    LW, DY = 2.4, 3.12
    b = K.teil('lauf_k_balkon', 'lauf', breite=LW, ebene=[1], anteil=.32, vorn=1, reihe='ktuer')
    for x in (.6, 1.8):
        b.quader(x - .055, -.24, 0, x + .055, -.08, BZk + .05, 'holz', ohne='ho')
    b.quader(0, -.08, 0, LW, -.03, BZk, 'lack', ohne='hlr')
    for i in range(10):
        stab3(b, .16 + i * (LW - .32) / 9, BZk - .06, .83, 'lack', y0=-.01)
    b.quader(0, .82, BZk - .10, LW, .89, BZk, 'lack', ohne='lr')
    for x in (.045, LW - .045):
        b.stab((x, -.03, BZk - .05), (x, 2.60, BZk - .05), .085, 'lack')
    b.quader(0, 2.60, BZk - .11, LW, 2.72, BZk + .01, 'lack', ohne='hlr')
    b.viereck((0, DY - .50, BZk + .28), (LW, DY - .50, BZk + .28), (LW, DY, 0), (0, DY, 0), 'pfanne')
    b.viereck((0, DY - .07, 0), (LW, DY - .07, 0), (LW, DY - .07 - .50, BZk + .28), (0, DY - .07 - .50, BZk + .28), 'holz')
    b.viereck((0, DY - .07 - .50, BZk + .28), (LW, DY - .07 - .50, BZk + .28), (LW, DY - .50, BZk + .28), (0, DY - .50, BZk + .28), 'holz')
    for nm, gw, zu in (('og_kt_a', .0006, False), ('og_kt_b', .0004, True)):
        b = K.teil(nm, 'og', loch=LKo, sitz=.10, gewicht=gw, familie='ktuer')
        b.zug(GEW, LKo, 'kalk')
        if zu:
            b.scheibe(LKo, -.16, 'dunkel')
            laden(b, -WK / 2 + .005, -.004, .01, HK - .01, z0=-.13); laden(b, .004, WK / 2 - .005, .01, HK - .01, z0=-.13)
        else:
            b.fenster(LKo, .26, 'lack', 'glas', nx=2, ny=4)
            laden(b, -WK / 2 - .56, -WK / 2 - .03, .03, HK - .02); laden(b, WK / 2 + .03, WK / 2 + .56, .03, HK - .02)

    # Kastenbalkon (balcón de cajón, Lima und Cusco): geschlossener Holzerker mit Gitterfenstern auf geschnitzten Konsolen
    EW, EH, ET = 3.0, 3.9, .85
    b = K.teil('erker_k', 'erker', breite=EW, art='og')
    X0, X1 = -EW / 2 + .12, EW / 2 - .12
    b.quader(X0, .0, 0, X1, 1.0, ET, 'lack', ohne='hou')                         # Brüstung mit Kassetten
    b.quader(X0, 1.0, 0, X1, 2.25, ET - .03, 'celosia', ohne='hou')               # Gitterfenster
    b.quader(X0, 2.25, 0, X1, 2.75, ET, 'lack', ohne='hou')                      # Fries
    for i in range(5):
        x = X0 + .04 + i * (X1 - X0 - .08) / 4
        b.quader(x - .05, 1.0, ET - .03, x + .05, 2.25, ET + .012, 'lack', ohne='hou')
        b.quader(x - .06, .0, ET, x + .06, 1.0, ET + .02, 'lack', ohne='hou')
    for i in range(4):
        xa, xb = X0 + .04 + i * (X1 - X0 - .08) / 4 + .16, X0 + .04 + (i + 1) * (X1 - X0 - .08) / 4 - .16
        b.quader(xa, .2, ET, xb, .8, ET + .025, 'lack', ohne='h')
    for y in (1.0, 2.25):
        b.quader(X0 - .03, y - .05, 0, X1 + .03, y + .05, ET + .04, 'lack', ohne='h')
    b.viereck((X0, 2.75, 0), (X1, 2.75, 0), (X1, EH, 0), (X0, EH, 0), 'putz')    # Wand über dem Kasten
    b.viereck((-EW / 2, 0, 0), (X0, 0, 0), (X0, EH, 0), (-EW / 2, EH, 0), 'putz'); b.viereck((X1, 0, 0), (EW / 2, 0, 0), (EW / 2, EH, 0), (X1, EH, 0), 'putz')
    b = K.teil('erkerdach_k', 'erkerdach', breite=EW)
    pultdach(b, X0 - .12, X1 + .12, -EH + 2.75 + .62, ET + .22, .50, 'pfanne', 'holz')
    b = K.teil('erkerfuss_k', 'erkerfuss', breite=EW)
    b.quader(X0 - .03, -.10, 0, X1 + .03, .0, ET + .04, 'lack', ohne='ho')
    for i in range(5):
        x = X0 + .08 + i * (X1 - X0 - .16) / 4
        b.flaeche([(x - .055, -.10, 0), (x - .055, -.62, 0), (x - .055, -.50, .12), (x - .055, -.30, ET * .55), (x - .055, -.10, ET - .05)], 'holz')
        b.flaeche([(x + .055, -.10, 0), (x + .055, -.10, ET - .05), (x + .055, -.30, ET * .55), (x + .055, -.50, .12), (x + .055, -.62, 0)], 'holz')
        b.viereck((x - .055, -.62, 0), (x + .055, -.62, 0), (x + .055, -.50, .12), (x - .055, -.50, .12), 'holz'); b.viereck((x - .055, -.50, .12), (x + .055, -.50, .12), (x + .055, -.30, ET * .55), (x - .055, -.30, ET * .55), 'holz')
        b.viereck((x - .055, -.30, ET * .55), (x + .055, -.30, ET * .55), (x + .055, -.10, ET - .05), (x - .055, -.10, ET - .05), 'holz')

    # ---------- Kolonial, Erdgeschoss ----------
    WP, HP = 1.9, 3.0
    LP = rechteck(WP, HP)
    b = K.teil('eg_k_portal', 'eg', art='tuer', loch=LP, sitz=.12, gewicht=1.2, boden=1, breit=1)    # Portal aus Korallenkalk, Nageltor mit Schlupftür
    b.zug([(0, .07), (0, -.34)], GEWo(LP), 'stein', zu=False)
    for s in (-1, 1):                                                                              # Pilaster mit Basis und Kapitell
        xa, xb = (WP / 2, WP / 2 + .30) if s > 0 else (-WP / 2 - .30, -WP / 2)
        b.quader(xa, 0, 0, xb, HP, .07, 'stein', ohne='h' + ('l' if s > 0 else 'r'))
        b.quader(xa - .03, -.12, 0, xb + .03, .34, .11, 'stein', ohne='hu'); b.quader(xa - .03, HP - .16, 0, xb + .03, HP, .11, 'stein', ohne='h')
    b.profil([(0, HP), (.08, HP), (.08, HP + .22), (.13, HP + .28), (.20, HP + .34), (.20, HP + .40), (0, HP + .46)], -WP / 2 - .38, WP / 2 + .38, 'stein', enden=True)
    b.scheibe(LP, -.34, 'nagel')
    b.quader(-.016, 0, -.34, .016, HP, -.32, 'lack', ohne='hou')
    for xa, xb, ya, yb in ((.18, .82, .0, 2.0),):                                                  # Schlupftür im rechten Flügel
        for q in ((xa, ya, xa + .035, yb), (xb - .035, ya, xb, yb), (xa, yb - .035, xb, yb)):
            b.quader(q[0], q[1], -.34, q[2], q[3], -.325, 'lack', ohne='h')
    b.dreh([(.0, 0), (.05, .0), (.06, .03), (.03, .07), (.0, .08)], -.30, -.34, 6, 'messing', y0=1.25)
    b.quader(-WP / 2 - .40, -.12, 0, WP / 2 + .40, 0, .42, 'stein', ohne='hu')

    WT, HT = 1.25, 2.75
    LT = rechteck(WT, HT)
    b = K.teil('eg_k_tuer', 'eg', art='tuer', loch=LT, sitz=.12, gewicht=2, boden=1)                # hohe Nageltür in weißer Fasche
    b.zug(GEW, GEWo(LT), 'kalk', zu=False); kranz(b, WT, HT + .17)
    b.scheibe(LT, -.28, 'nagel')
    b.quader(-.014, 0, -.28, .014, HT, -.265, 'lack', ohne='hou')
    for x in (-.14, .14):
        b.dreh([(.0, 0), (.04, .0), (.05, .03), (.03, .06), (.0, .07)], x, -.28, 6, 'messing', y0=1.1)
    b.quader(-WT / 2 - .26, -.12, 0, WT / 2 + .26, 0, .36, 'stein', ohne='hu')

    WV, HV = 1.15, 2.1
    LV = rechteck(WV, HV)
    b = K.teil('eg_k_reja', 'eg', art='fenster', loch=LV, sitz=.80, gewicht=3)                      # das Fenster von Cartagena: Holzkorb auf gemauertem Fuß, Läden dahinter
    b.zug([(0, 0), (0, -.28)], LV, 'kalk')
    b.scheibe(LV, -.22, 'dunkel')
    laden(b, -WV / 2 + .005, -.004, .01, HV - .01, z0=-.19)
    b.viereck((.0, .0, -.21), (.0, HV, -.21), (.40, HV, -.04), (.40, 0, -.04), 'bretter'); b.viereck((.40, 0, -.046), (.40, HV, -.046), (.0, HV, -.216), (.0, .0, -.216), 'bretter')
    holzkorb(b, WV, HV, .32, 9, fuss=.58)

    WI, HI = 1.0, 1.8
    LI = rechteck(WI, HI)
    b = K.teil('eg_k_eisen', 'eg', art='fenster', loch=LI, sitz=.95, gewicht=2)                     # Fenster mit Eisengitter, Holzläden zu
    b.zug(GEW, LI, 'kalk'); bank(b, WI, 'kalk', ueber=.20, aus=.09, h=.09)
    b.scheibe(LI, -.20, 'bretter')
    b.quader(-.014, 0, -.20, .014, HI, -.185, 'lack', ohne='hou')
    gitter(b, -WI / 2 - .04, -.02, WI / 2 + .04, HI + .04, .05, 7, 3, 'eisen', d=.02)

    WL, HL = 2.0, 2.8
    LL = rechteck(WL, HL)
    b = K.teil('eg_k_laden', 'eg', art='laden', loch=LL, sitz=.10, gewicht=1.6, boden=1, breit=1)   # Laden im alten Haus: beide Torflügel stehen offen, Brett mit Schrift darüber
    b.zug(GEW, GEWo(LL), 'kalk', zu=False)
    b.scheibe(LL, -.95, 'ware')
    b.viereck((-WL / 2, 0, -.95), (-WL / 2, 0, -.28), (-WL / 2, HL, -.28), (-WL / 2, HL, -.95), 'innen'); b.viereck((WL / 2, 0, -.28), (WL / 2, 0, -.95), (WL / 2, HL, -.95), (WL / 2, HL, -.28), 'innen')
    b.viereck((-WL / 2, HL, -.95), (-WL / 2, HL, -.28), (WL / 2, HL, -.28), (WL / 2, HL, -.95), 'innen'); b.viereck((-WL / 2, 0, -.28), (-WL / 2, 0, -.95), (WL / 2, 0, -.95), (WL / 2, 0, -.28), 'innen')
    for sg in (-1, 1):                                                                             # Torflügel nach innen aufgeschlagen
        P = [(sg * (WL / 2 - .03), 0, -.30), (sg * (WL / 2 - .34), 0, -.93), (sg * (WL / 2 - .34), HL, -.93), (sg * (WL / 2 - .03), HL, -.30)]
        b.flaeche(P if sg < 0 else P[::-1], 'nagel')
    b.quader(-.9, HL + .16, .02, .9, HL + .54, .05, 'schild_a', ohne='h')
    b.quader(-.75, 0, -.6, -.15, .7, -.30, 'bretter', ohne='hu'); klumpen(b, (.45, .28, -.5), .32, 'ton', n=6, m=2, saat=51, s=(1, .9, 1))
    b.quader(-WL / 2 - .2, -.10, 0, WL / 2 + .2, 0, .34, 'stein', ohne='hu')

    # ---------- Kolonial, Bänder ----------
    b = K.teil('sims_k', 'sims', breite=1.2)             # Sparrenköpfe unter dem weit vorstehenden Ziegeldach, darunter eine Putzkehle
    for x in (.2, .6, 1.0):
        sparren(b, x, .09, -.015, .14, .66, 'holz')
    b.profil([(0, -.34), (.04, -.34), (.09, -.25), (.09, -.19), (0, -.19)], 0, 1.2, 'kalk')
    b = K.teil('sockel_k', 'sockel', breite=2.0, boden=1)   # farbiges Sockelband
    b.profil([(0, 0), (.022, 0), (.022, .93), (0, .955)], 0, 2.0, 'band')
    b = K.teil('band_k', 'band', breite=2.0)             # schmales weißes Gurtband
    b.profil([(0, -.07), (.04, -.07), (.065, -.03), (.065, .03), (.03, .07), (0, .07)], 0, 2.0, 'kalk')

    # ---------- Kolonial, Anbauten ----------
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=3.0, anteil=.14, geschosse='eg')     # Laterne am geschmiedeten Arm
    b.quader(-.014, 0, 0, .014, .035, .55, 'eisen', ohne='h')
    kette(b, [(0, -.42, 0), (0, -.36, .22), (0, -.10, .46), (0, .0, .52)], .026, 'eisen')
    b.dreh([(.0, -.46), (.06, -.44), (.11, -.14), (.12, -.12), (.03, -.04), (.0, -.04)], 0, .52, 6, 'glas_l')
    b.dreh([(.12, -.12), (.14, -.10), (.05, .0), (.0, .02)], 0, .52, 6, 'eisen')

    b = K.teil('anbau_bugan', 'anbau', platz='grenze', hoehe=0, anteil=.16, geschosse='eg')         # Bougainvillea: aus dem Topf am Wandfuß die Wand hinauf, oben hängt sie in Polstern über
    b.dreh([(.20, 0), (.27, .42), (.24, .46), (.0, .46)], 0, .30, 7, 'ton', y0=0)
    kette(b, [(0, .44, .30), (.07, 1.1, .10), (-.06, 1.9, .07), (.08, 2.6, .08)], .06, 'stamm', n=4)
    kette(b, [(-.06, 1.9, .07), (-.45, 2.5, .07)], .04, 'stamm'); kette(b, [(.07, 1.1, .10), (.42, 1.7, .07), (.55, 2.4, .07)], .035, 'stamm')
    for c_, r_, sd, s_ in (((.10, 2.95, .20), .50, 61, (1.4, .7, .45)), ((-.62, 2.80, .18), .42, 62, (1.3, .8, .45)), ((.72, 2.75, .18), .40, 63, (1.2, .9, .45)), ((.0, 3.40, .16), .36, 64, (1.6, .6, .4)),
                           ((-.30, 2.25, .22), .30, 65, (1.2, 1.1, .5)), ((.55, 2.15, .24), .28, 66, (1., 1.3, .5))):
        busch(b, c_, r_, 'bugan', saat=sd, s=s_, fein=True)

    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.12, geschosse='eg')        # große Tontöpfe mit Grün am Wandfuß
    for x, z_, r_, hh, lm, sd in ((-.4, .30, .20, .40, 'laub', 71), (.25, .26, .16, .30, 'blume', 72)):
        b.dreh([(r_ * .75, 0), (r_ * 1.15, hh * .6), (r_, hh), (.0, hh)], x, z_, 7, 'ton', y0=0)
        busch(b, (x, hh + r_ * 1.6, z_), r_ * 1.9, lm, saat=sd, s=(1, 1.3, 1), fein=True)

    # ---------- Gründerzeit, Obergeschoss ----------
    WF, HF = 1.1, 2.6
    LFt = rechteck(WF, HF)
    GST = [(.17, 0), (.17, .03), (.12, .055), (.03, .055), (0, .03), (0, -.22)]

    def stuckrahmen(b, w, h, giebel=False):
        b.zug(GST, rechteck(w, h), 'stuck')
        y = h + .19
        for s in (-1, 1):                                                           # Konsolen unter der Verdachung
            x = s * (w / 2 + .09)
            b.quader(x - .07, y - .30, 0, x + .07, y, .10, 'stuck', ohne='ho')
        b.profil([(0, y), (.10, y), (.10, y + .05), (.17, y + .10), (.17, y + .15), (0, y + .19)], -w / 2 - .30, w / 2 + .30, 'stuck', enden=True)
        if giebel:                                                                  # Segmentgiebel
            pts = [(-w / 2 - .26 + (w + .52) * i / 8, y + .19 + .20 * math.sin(math.pi * i / 8)) for i in range(9)]
            b.flaeche([(x_, y_, .10) for x_, y_ in pts], 'stuck')
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                b.viereck((xa, ya, .10), (xb, yb, .10), (xb, yb, 0), (xa, ya, 0), 'stuck')
        else:
            b.quader(-.07, h + .02, .03, .07, h + .22, .085, 'stuck', ohne='h')     # Schlussstein

    def eisenbalkon(b, bx, bz, n, y=-.02):
        """Kleiner Balkon mit Eisengeländer auf einer Steinplatte mit zwei Konsolen"""
        b.profil([(0, y - .13), (bz - .03, y - .13), (bz, y - .10), (bz, y - .02), (bz - .02, y), (0, y)], -bx, bx, 'stuck', enden=True)
        for s in (-1, 1):
            konsole(b, s * (bx - .18), y - .13, bz - .10, .34, 'stuck', d=.06)
        for i in range(n):
            x = -bx + .04 + i * (2 * bx - .08) / (n - 1)
            kette(b, [(x, y, bz - .05), (x, y + .28, bz + .04), (x, y + .95, bz - .05)], .016, 'eisen')
        for s in (-1, 1):
            stange(b, (s * (bx - .04), y, bz * .5 - .04), (s * (bx - .04), y + .95, bz * .5 - .04), .016, 'eisen')
            stange(b, (s * (bx - .04), y + .95, 0), (s * (bx - .04), y + .95, bz - .05), .03, 'eisen')
            stange(b, (s * (bx - .04), y + .66, 0), (s * (bx - .04), y + .66, bz - .05), .02, 'eisen')
        stange(b, (-bx + .04, y + .95, bz - .05), (bx - .04, y + .95, bz - .05), .032, 'eisen')
        stange(b, (-bx + .04, y + .66, bz - .05), (bx - .04, y + .66, bz - .05), .02, 'eisen')

    b = K.teil('og_b_a', 'og', loch=LFt, sitz=.08, gewicht=3, familie='belle')     # Fenstertür mit offenen Läden und Eisenbalkon
    stuckrahmen(b, WF, HF)
    b.fenster(LFt, .16, 'rahmen', 'glas', nx=2, ny=4)
    laden(b, -WF / 2 - .55, -WF / 2 - .04, .03, HF - .02, z0=.06); laden(b, WF / 2 + .04, WF / 2 + .55, .03, HF - .02, z0=.06)
    eisenbalkon(b, .92, .42, 8)

    b = K.teil('og_b_zu', 'og', loch=LFt, sitz=.08, gewicht=2.4, familie='belle')  # Läden geschlossen
    stuckrahmen(b, WF, HF)
    b.scheibe(LFt, -.14, 'dunkel')
    laden(b, -WF / 2 + .005, -.004, .01, HF - .01, z0=-.10); laden(b, .004, WF / 2 - .005, .01, HF - .01, z0=-.10)
    eisenbalkon(b, .92, .42, 8)

    b = K.teil('og_b_rollo', 'og', loch=LFt, sitz=.08, gewicht=2.2, familie='belle')   # hölzerner Rollvorhang halb herabgelassen
    stuckrahmen(b, WF, HF)
    b.fenster(LFt, .18, 'rahmen', 'glas', nx=2, ny=4)
    b.quader(-WF / 2 + .01, HF * .42, -.10, WF / 2 - .01, HF, -.07, 'rollo', ohne='hlro')
    eisenbalkon(b, .92, .42, 8)

    b = K.teil('og_b_edel', 'og', loch=LFt, sitz=.08, gewicht=1, edel=1)           # Beletage: Segmentgiebel über der Tür
    stuckrahmen(b, WF, HF, giebel=True)
    b.fenster(LFt, .16, 'rahmen', 'glas', nx=2, ny=4)
    b.quader(-WF / 2 + .01, HF * .70, -.10, WF / 2 - .01, HF, -.07, 'rollo', ohne='hlro')
    eisenbalkon(b, .92, .42, 8)

    b = K.teil('og_b_balkon', 'og', loch=LFt, sitz=.08, gewicht=1, balkon=1)       # Mittelachse: Balkon mit Steinbalustrade auf Konsolen
    stuckrahmen(b, WF, HF, giebel=True)
    b.fenster(LFt, .16, 'rahmen', 'glas', nx=2, ny=4)
    BXs, BZs = 1.12, .62
    b.profil([(0, -.18), (BZs - .03, -.18), (BZs, -.15), (BZs, -.04), (BZs - .02, -.02), (0, -.02)], -BXs, BXs, 'stuck', enden=True)
    for x in (-BXs + .24, BXs - .24):
        konsole(b, x, -.18, BZs - .12, .42, 'stuck', d=.075)
    BAL = [(.036, 0), (.03, .10), (.066, .28), (.03, .50), (.036, .62)]
    for i in range(8):
        b.dreh(BAL, -BXs + .22 + i * (2 * BXs - .44) / 7, BZs - .10, 4, 'stuck', y0=-.02)
    for s in (-1, 1):
        b.dreh(BAL, s * (BXs - .10), .26, 4, 'stuck', y0=-.02)
        b.quader(s * BXs - .2 if s > 0 else -BXs, -.02, BZs - .20, s * BXs if s > 0 else -BXs + .2, .70, BZs, 'stuck', ohne='u')
        b.quader(s * BXs - .09 if s > 0 else -BXs, .60, 0, s * BXs if s > 0 else -BXs + .09, .70, BZs - .20, 'stuck', ohne='hv')
    b.quader(-BXs + .2, .60, BZs - .19, BXs - .2, .70, BZs - .01, 'stuck', ohne='lr')

    # durchlaufender Eisenbalkon, dahinter Fenstertüren ohne eigenen Balkon
    LE = 1.5
    b = K.teil('lauf_b_balkon', 'lauf', breite=LE, ebene=[1, 3], anteil=.38, vorn=1, reihe='btuer')
    BZl = .66
    b.profil([(0, -.16), (BZl - .04, -.16), (BZl, -.12), (BZl, -.03), (BZl - .02, 0), (0, 0)], 0, LE, 'stuck')
    konsole(b, LE / 2, -.16, BZl - .12, .40, 'stuck', d=.07)
    for i in range(8):
        x = .094 + i * .1875
        kette(b, [(x, 0, BZl - .06), (x, .28, BZl + .03), (x, .97, BZl - .06)], .016, 'eisen')
    stange(b, (0, .97, BZl - .06), (LE, .97, BZl - .06), .032, 'eisen'); stange(b, (0, .66, BZl - .06), (LE, .66, BZl - .06), .02, 'eisen')
    for nm, gw, art in (('og_bt_a', .0006, 'auf'), ('og_bt_b', .0005, 'zu'), ('og_bt_c', .0005, 'rollo')):
        b = K.teil(nm, 'og', loch=LFt, sitz=.08, gewicht=gw, familie='btuer')
        stuckrahmen(b, WF, HF)
        if art == 'zu':
            b.scheibe(LFt, -.14, 'dunkel')
            laden(b, -WF / 2 + .005, -.004, .01, HF - .01, z0=-.10); laden(b, .004, WF / 2 - .005, .01, HF - .01, z0=-.10)
        else:
            b.fenster(LFt, .16, 'rahmen', 'glas', nx=2, ny=4)
            if art == 'rollo':
                b.quader(-WF / 2 + .01, HF * .5, -.10, WF / 2 - .01, HF, -.07, 'rollo', ohne='hlro')
            else:
                laden(b, -WF / 2 - .55, -WF / 2 - .04, .03, HF - .02, z0=.06); laden(b, WF / 2 + .04, WF / 2 + .55, .03, HF - .02, z0=.06)

    WDg, HDg = .95, 1.0
    LDg = rechteck(WDg, HDg)
    b = K.teil('dg_b', 'dg', loch=LDg, sitz=1.1, gewicht=3)                        # niedriges Fenster im obersten Geschoss
    b.zug(GST, LDg, 'stuck'); bank(b, WDg, 'stuck', ueber=.2, aus=.09, h=.09)
    b.fenster(LDg, .16, 'rahmen', 'glas', nx=2, ny=2)
    b = K.teil('dg_b_rollo', 'dg', loch=LDg, sitz=1.1, gewicht=2)
    b.zug(GST, LDg, 'stuck'); bank(b, WDg, 'stuck', ueber=.2, aus=.09, h=.09)
    b.scheibe(LDg, -.12, 'dunkel'); b.quader(-WDg / 2 + .01, .0, -.10, WDg / 2 - .01, HDg, -.07, 'rollo', ohne='hlrou')

    # ---------- Gründerzeit, Erdgeschoss ----------
    WQ, HQ, HO = 1.5, 3.0, 2.3
    LQ = rechteck(WQ, HQ)
    b = K.teil('eg_b_portal', 'eg', art='tuer', loch=LQ, sitz=.15, gewicht=1.5, boden=1)   # zweiflüglige Kassettentür, darüber Oberlicht mit Eisengitter
    b.zug(GST, GEWo(LQ), 'stuck', zu=False)
    for s in (-1, 1):
        x = s * (WQ / 2 + .10)
        b.quader(x - .08, HQ - .12, 0, x + .08, HQ + .22, .11, 'stuck', ohne='ho')
    b.profil([(0, HQ + .22), (.12, HQ + .22), (.12, HQ + .27), (.20, HQ + .33), (.20, HQ + .38), (0, HQ + .43)], -WQ / 2 - .34, WQ / 2 + .34, 'stuck', enden=True)
    b.scheibe(rechteck(WQ, HO), -.20, 'lack')
    b.scheibe(rechteck(WQ, HQ - HO - .08, HO + .08), -.22, 'glas')
    b.quader(-WQ / 2, HO, -.22, WQ / 2, HO + .08, -.16, 'lack', ohne='hlr')
    b.quader(-.02, 0, -.20, .02, HO, -.17, 'lack', ohne='hou')
    for s in (-1, 1):                                                                      # Kassetten
        for ya, yb in ((.18, .80), (.95, 1.60), (1.75, 2.15)):
            b.quader(s * .38 - .25, ya, -.20, s * .38 + .25, yb, -.175, 'lack', ohne='h')
        b.dreh([(.0, 0), (.03, .0), (.04, .03), (.02, .06), (.0, .07)], s * .07, -.17, 5, 'messing', y0=1.15)
    for i in range(7):
        x = -WQ / 2 + (i + .5) * WQ / 7
        stange(b, (x, HO + .08, -.18), (x + (x * .25), HQ, -.18), .018, 'eisen')
    b.quader(-WQ / 2 - .3, -.15, 0, WQ / 2 + .3, 0, .40, 'granit', ohne='hu')

    WSb, HSb = 2.1, 2.72
    LSb = rechteck(WSb, HSb)

    def ladenfront(name, gewicht, schildmat):
        b = K.teil(name, 'eg', art='laden', loch=LSb, sitz=.08, gewicht=gewicht, boden=1, breit=1)
        b.zug([(.12, 0), (.12, .05), (0, .05), (0, -.16)], GEWo(LSb), 'lack', zu=False)                 # hölzerner Rahmen der Ladenfront
        b.quader(-WSb / 2 - .12, HSb + .02, 0, WSb / 2 + .12, HSb + .46, .07, 'lack', ohne='h')           # Schriftbrett
        b.quader(-.98, HSb + .06, .07, .98, HSb + .42, .08, schildmat, ohne='h')
        b.profil([(0, HSb + .46), (.14, HSb + .46), (.18, HSb + .50), (.18, HSb + .54), (0, HSb + .58)], -WSb / 2 - .16, WSb / 2 + .16, 'lack', enden=True)
        b.quader(-WSb / 2 - .12, -.08, 0, WSb / 2 + .12, 0, .22, 'granit', ohne='hu')
        return b

    b = ladenfront('eg_b_laden', 3, 'schild_b')            # Café an der Ecke: Schaufenster über Holzbrüstung, Tür in der Mitte, Markise
    b.quader(-WSb / 2, 0, -.15, WSb / 2, .62, -.10, 'lack', ohne='hlru'); b.quader(-WSb / 2, .62, -.15, WSb / 2, .68, -.08, 'lack', ohne='hlr')
    b.scheibe(rechteck(WSb, HSb - .68, .68), -.13, 'glas_l')
    for x in (-WSb / 2 + .03, -.36, .36, WSb / 2 - .03):
        b.quader(x - .035, .68, -.13, x + .035, HSb, -.09, 'lack', ohne='hou')
    b.quader(-WSb / 2, 2.12, -.13, WSb / 2, 2.19, -.09, 'lack', ohne='hlr')
    b.quader(-.36, 0, -.13, .36, .68, -.11, 'lack', ohne='hou')
    MY, MZ = HSb - .02, 1.0
    beid(b, [(-WSb / 2 - .08, MY - .50, MZ), (WSb / 2 + .08, MY - .50, MZ), (WSb / 2 + .08, MY, .08), (-WSb / 2 - .08, MY, .08)], 'stoff', d=(0, -.008, 0))
    beid(b, [(-WSb / 2 - .08, MY - .66, MZ), (WSb / 2 + .08, MY - .66, MZ), (WSb / 2 + .08, MY - .50, MZ), (-WSb / 2 - .08, MY - .50, MZ)], 'stoff')
    for x in (-WSb / 2 - .06, WSb / 2 + .06):
        stange(b, (x, MY - .50, MZ), (x, MY - .95, .06), .02, 'eisen')

    b = ladenfront('eg_b_laden_zu', 2.4, 'schild_c')       # Laden geschlossen: Rolltor in der Holzfront
    b.scheibe(LSb, -.12, 'rolltor')
    b.quader(-WSb / 2, 0, -.12, WSb / 2, .08, -.08, 'eisen', ohne='hlru')

    WN, HN = 1.1, 2.35
    LN = rechteck(WN, HN)
    b = K.teil('eg_b_fenster', 'eg', art='fenster', loch=LN, sitz=1.0, gewicht=3)            # hohes Fenster mit Bauchgitter und Rollvorhang
    stuckrahmen(b, WN, HN)
    b.profil([(0, -.14), (.08, -.14), (.11, -.10), (.11, -.02), (0, 0)], -WN / 2 - .22, WN / 2 + .22, 'stuck', enden=True)
    b.fenster(LN, .18, 'rahmen', 'glas', nx=2, ny=3)
    b.quader(-WN / 2 + .01, HN * .55, -.10, WN / 2 - .01, HN, -.07, 'rollo', ohne='hlro')
    bauchgitter(b, -WN / 2 - .02, WN / 2 + .02, .0, HN * .62, 6, 'eisen', z=.04, bauch=.15, d=.018)

    WGa, HGa = 2.2, 2.9
    LGa = rechteck(WGa, HGa)
    b = K.teil('eg_b_tor', 'eg', art='tor', loch=LGa, sitz=.04, gewicht=1.2, boden=1, breit=1)   # Einfahrt: Holztor mit Kassetten
    b.zug(GST, GEWo(LGa), 'stuck', zu=False)
    b.scheibe(LGa, -.20, 'bretter')
    b.quader(-.02, 0, -.20, .02, HGa, -.17, 'lack', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.15, 1.2), (1.35, 2.1), (2.25, 2.75)):
            b.quader(s * .56 - .42, ya, -.20, s * .56 + .42, ya + .05, -.175, 'lack', ohne='h'); b.quader(s * .56 - .42, yb - .05, -.20, s * .56 + .42, yb, -.175, 'lack', ohne='h')

    # ---------- Gründerzeit, Bänder ----------
    b = K.teil('sims_b', 'sims', breite=1.2)             # Kranzgesims auf Konsolen
    b.profil([(0, -.52), (.05, -.52), (.09, -.44), (.09, -.32), (.34, -.32), (.42, -.24), (.42, -.10), (.47, -.04), (.47, 0), (0, 0)], 0, 1.2, 'stuck')
    for x in (.2, .6, 1.0):
        b.quader(x - .06, -.50, .09, x + .06, -.32, .30, 'stuck', ohne='ho')
    b = K.teil('band_b', 'band', breite=2.0)             # Gurtgesims über dem Erdgeschoss
    b.profil([(0, -.12), (.05, -.12), (.10, -.06), (.10, .05), (.05, .11), (0, .11)], 0, 2.0, 'stuck')
    b = K.teil('sockel_b', 'sockel', breite=2.0, boden=1)   # Granitsockel
    b.profil([(0, 0), (.05, 0), (.05, .72), (.03, .78), (0, .78)], 0, 2.0, 'granit')
    b = K.teil('ecke_b', 'ecke')                         # Eckquader in Putz
    for i in range(6):
        v = .05 if i % 2 else .03
        b.quader(-.30 if i % 2 else -.24, i * .65 + .02, 0, .30 if i % 2 else .24, (i + 1) * .65 - .02, v, 'stuck', ohne='h')

    # ---------- Gründerzeit, Dach und Anbauten ----------
    b = K.teil('dach_b_tank', 'dach', gewicht=2, nur='flach')      # Dachhaus mit Tür, darauf der Wassertank; Antenne
    b.quader(-1.4, -.1, -1.2, 1.4, 2.4, 1.2, 'putz_d', ohne='u')
    b.viereck((-.42, 0, 1.21), (.42, 0, 1.21), (.42, 1.95, 1.21), (-.42, 1.95, 1.21), 'blech')
    b.dreh([(.55, 2.4), (.55, 3.5), (.48, 3.62), (.0, 3.66)], -.5, 0, 9, 'tank')
    stange(b, (1.1, 2.4, .8), (1.1, 4.6, .8), .04, 'eisen')
    for y in (4.4, 4.1, 3.8):
        stange(b, (.6, y, .8), (1.6, y, .8), .02, 'eisen')
    b = K.teil('dach_b_kamin', 'dach', gewicht=1.5)                # gemauerter Schornstein mit Blechhaube
    b.quader(-.3, -.4, -.3, .3, 1.5, .3, 'putz_d', ohne='uo')
    b.quader(-.36, 1.5, -.36, .36, 1.6, .36, 'putz_d')
    b.dreh([(.14, 1.6), (.14, 2.0), (.22, 2.04), (.0, 2.2)], 0, 0, 6, 'tank')

    b = K.teil('anbau_klima_b', 'anbau', platz='grenze', hoehe=2.7, anteil=.07, geschosse='og')   # Außengerät hoch an der Wand zwischen den Fenstern
    b.quader(-.38, 0, .05, .38, .52, .34, 'weiss')
    b.viereck((-.33, .05, .342), (.33, .05, .342), (.33, .47, .342), (-.33, .47, .342), 'klima')
    for x in (-.3, .3):
        stange(b, (x, -.02, 0), (x, -.02, .36), .03, 'eisen')
    b = K.teil('anbau_schild_b', 'anbau', platz='grenze', hoehe=3.1, anteil=.08, geschosse='eg')  # Nasenschild
    b.quader(-.025, 0, .14, .025, .42, 1.06, 'schild_d')
    stange(b, (0, .36, 0), (0, .36, .16), .03, 'eisen'); stange(b, (0, .06, 0), (0, .06, .16), .03, 'eisen')

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        K.kachel('wand', 'yellow_plaster', 2.0, hell=.82)        # fleckiger alter Putz, farblos gestellt (dieselbe Datei wie beim Mittelmeer)
        kachel(K, 'lateinamerika', 'putz', 'plastered_wall', 2.0, hell=.82)   # feiner, gleichmäßiger Putz für die Gründerzeit (dieselbe Datei wie im ersten Backlauf)
        K.kachel('mauer', 'Bricks094', 1.8)                     # Ziegel unter abgeplatztem Putz
        K.kachel('dach', 'clay_roof_tiles_02', 2.5, orm=True)    # Mönch und Nonne
        K.kachel('terrasse', 'Tiles066', .9)                     # Tonplatten der Flachdächer am Río de la Plata (ohne Glanzbild: spart 300 KB)

    # ---------- Regeln ----------
    K.regeln = {   # Kolonialstadt
        'feld': [3.0, 3.9], 'geschoss': 3.9, 'erdgeschoss': 4.3, 'rand': .55,
        'wand': {'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .2, 'feucht': .7, 'algen': .35, 'flecken': .85},
        'farben': {'wand': ['#e8b23a', '#d99a2b', '#e07b39', '#c2452d', '#e58e86', '#ea6f5a', '#3f6fb5', '#6fa8d6', '#3fa7a0', '#f4efe2', '#f1ead8', '#7fae6a', '#d6a32a', '#b9583a', '#2f5a9a', '#f0c85a'],
                   'akzent': ['#4a3020', '#3a2618', '#1f5a3c', '#1f4f8a', '#6a1f1a', '#1f6a6a', '#a86a1a', '#5a3a22', '#2a4a7a']},
        'dach': {'form': 'walm', 'neigung': NEIG, 'ueberstand': .72, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#f2e2d6', '#e6d2c4', '#fff0e0', '#dcc8b8', '#f6e8dc'], 'kamine': 0},
        'haus': {'breite': [8, 15], 'traufsprung': 1.2},
        'balkon': .45, 'balkonGeschosse': [1], 'edel': 0, 'band': .45, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .4,
        'tueren': {'abstand': 11, 'mitte': .5, 'wand': 3.2}, 'hof': {'fenster': .5},
        'erker': {'anteil': .14, 'von': 1, 'bis': 1, 'spalte': 'seite'},
    }
    regeln_stadt = {
        'feld': [2.5, 3.1], 'geschoss': 4.0, 'erdgeschoss': 4.5, 'rand': .5,
        'wand': {'kachel': 'putz', 'mauer': 'mauer', 'abplatzen': .07, 'feucht': .5, 'algen': .1, 'flecken': .7},
        'farben': {'wand': ['#d9d2c0', '#cfc6b0', '#e3dccb', '#bfb8a8', '#d8c9a8', '#b9b3a6', '#c7c9c4', '#ebe6da', '#d8b0a0', '#c9a090', '#d2b070', '#b8c2b0', '#aebac2', '#e0c9b0', '#a9a69e'],
                   'akzent': ['#2f4a3a', '#233a2e', '#6b6f6a', '#4a3426', '#5a2a26', '#2a3a50', '#8a8f8a', '#3a3c3a']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'terrasse', 'farbe': '#c9b9a4', 'kamine': 1.3, 'attika': 1.0},
        'haus': {'breite': [8.5, 14], 'traufsprung': 3.2},
        'balkon': .35, 'balkonGeschosse': [1, 2], 'edel': .5, 'band': .85, 'baender': 'eg', 'dg': .55, 'krone': 0, 'symmetrie': .7,
        'tueren': {'abstand': 12, 'mitte': .6, 'wand': 3.0}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#a8a297'},
    }
    abschluss(K, vorschau, [['eg_k_reja', 'eg_k_portal', 'eg_k_eisen', 'eg_k_tuer', 'eg_k_laden', 'eg_b_portal', 'eg_b_laden', 'eg_b_fenster', 'eg_b_tor', 'eg_b_laden_zu'],
                            ['og_k_a', 'og_k_balkon', 'og_k_reja', 'og_k_zu', 'og_kt_a', 'og_b_a', 'og_b_balkon', 'og_b_zu', 'og_b_edel', 'og_b_rollo'],
                            ['og_k_zu', 'og_k_a', 'og_k_reja', 'og_kt_b', 'erker_k', 'og_bt_a', 'og_b_rollo', 'dg_b', 'og_b_zu', 'dg_b_rollo']], (.80, .55, .10), (.10, .07, .045), 3.2, [
        ('lateinamerika_kolonial', [
            T('og_k_a'), T('og_k_zu'), T('og_k_reja'), T('og_k_balkon'), T('lauf_k_balkon'), T('og_kt_a'), T('og_kt_b'), T('erker_k'), T('erkerdach_k'), T('erkerfuss_k'),
            T('eg_k_portal'), T('eg_k_tuer'), T('eg_k_reja'), T('eg_k_eisen'), T('eg_k_laden'), T('sims_k'), T('sockel_k'), T('band_k'),
            T('anbau_laterne'), T('anbau_bugan'), T('anbau_toepfe')], K.regeln, ['wand', 'mauer', 'dach']),
        ('lateinamerika_stadt', [
            T('og_b_a'), T('og_b_zu'), T('og_b_rollo'), T('og_b_edel'), T('og_b_balkon'), T('lauf_b_balkon'), T('og_bt_a'), T('og_bt_b'), T('og_bt_c'), T('dg_b'), T('dg_b_rollo'),
            T('eg_b_portal'), T('eg_b_laden'), T('eg_b_laden_zu'), T('eg_b_fenster'), T('eg_b_tor'), T('sims_b'), T('band_b'), T('sockel_b'), T('ecke_b'),
            T('dach_b_tank'), T('dach_b_kamin'), T('anbau_klima_b'), T('anbau_schild_b'), T('anbau_laterne', anteil=.05, hoehe=3.3)], regeln_stadt, ['putz', 'mauer', 'terrasse']),
    ])


if __name__ == '__main__':   # anden.py holt sich von hier nur die Hilfen
    if not os.path.exists(SCHRIFT) or not PROBE:
        schriftbogen(SCHRIFT)
    if TEIL in (None, '', 'neu'):
        neu(a[1], a[2] if len(a) > 2 else None)
    if TEIL in (None, '', 'alt'):
        v = a[2] if len(a) > 2 else None
        alt(a[1], v[:-4] + '_alt.png' if v and TEIL != 'alt' else v)
