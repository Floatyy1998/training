# Bausatz Gründerzeit: die geschlossenen Blöcke der mitteleuropäischen Großstädte (Berlin, Wien, Prag, Budapest, München, Hamburg, Leipzig, Dresden, Köln, Zürich, Basel, Pressburg, Laibach, Zagreb).
# Das großstädtische Gegenstück zu mitteleuropa (Dorf und Kleinstadt). Ein Backlauf, alle Spielarten teilen sich gruenderzeit.glb und dieselben Bilder:
#   gruenderzeit       Mietshäuser von 1870 bis 1910, 12 bis 25 m Wandhöhe: gebändertes Erdgeschoss mit Läden und hohem Hoftor, je Geschoss andere Fenster (Dreiecks- und Segmentgiebel im
#                      ersten Stock, gerade Verdachungen, oben Rundbogen), Stuck eine Spur heller als der Putz, Eisen- und Steinbalkone, Erker, Konsolgesims, flaches dunkles Dach. Ein Teil in Ziegel mit Stuck
#   gruenderzeit_cz, _hu, _int   dasselbe mit tschechischen und ungarischen Ladenschildern und mit Wörtern, die in Pressburg, Laibach und Zagreb ebenso stehen könnten (CAFÉ, OPTIKA, HOTEL …)
#   gruenderzeit_alt   Altstadtpalais in Prag, Wien, Budapest: Barock und Klassizismus in kräftigerem Pastell, weiße Fenstergewände mit Ohren, Bogenläden, Lauben, Steinportale, rotbraunes Ziegeldach
#   gruenderzeit_alt_cz, _alt_hu   dasselbe mit tschechischen und ungarischen Schildern
#   gruenderzeit_neu   Nachkrieg und Gegenwart dazwischen: glatter Putz, Natursteinplatten oder Klinker, gleichmäßige Fenster, verglastes Erdgeschoss, Flachdach mit Staffelgeschoss
#   gruenderzeit_linden  Hauptstraßen in Berlins Mitte: Sandstein, Grau und wenig Farbe, 22 m Traufe, Mansarde oder Flachdach, alte und neue Fronten gemischt
#   gruenderzeit_nord  Hamburg, Bremen, Hannover: Kontorhäuser und Wohnblöcke in dunklem Klinker, weiße Sprossenfenster, Kupfer und Schiefer; dazwischen rote Ziegelhäuser mit hellem Stuck
# Aufruf: blender -b --factory-startup -P gruenderzeit.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_PROBE=1: nur die rohen Teile rendern, ohne zu backen (RAMPE_NUR=name,name/name,...: je Gruppe ein Bild), RAMPE_PROBE=2: nur Flächen und Dreiecke zählen,
# RAMPE_REGELN=1: nur die Regeln der Spielarten neu schreiben (Teile und Bilder bleiben vom letzten Backen), RAMPE_KACHELN=1: nur die Wand- und Dachbilder neu schreiben, dann wie RAMPE_REGELN
import bpy, bmesh, json, math, os, struct, sys, unicodedata
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb


def _insel(self):
    """Eigener Platz im UV-Raum, je Teil neu gezählt: sonst lägen die Inseln so weit draußen, dass eine Zahl mit 32 Bit dünne Stäbe nicht mehr auflöst"""
    self._n = getattr(self, '_n', 0) + 1
    return self._n * 16.


rampe.Bau._insel = _insel
R = math.radians
a = argumente()
PROBE, KACHELN = os.environ.get('RAMPE_PROBE'), bool(os.environ.get('RAMPE_KACHELN'))
REGELN = bool(os.environ.get('RAMPE_REGELN')) or KACHELN
NUR_FERN = bool(os.environ.get('RAMPE_FERN'))   # nur die Fernbilder (_fc, _fn, _form) backen; die übrigen Ausgaben dieses Laufs sind dann leer und werden nicht eingebaut
NAME = 'gruenderzeit'
BF, HE, HG = 2.7, 4.7, 3.9          # Gründerzeit: Bezugsbreite eines Feldes, Höhe von Erdgeschoss und Obergeschoss
HEA, HA = 4.3, 3.6                  # Altstadt
BN, HEN, HN = 2.9, 4.2, 3.25        # neu
HEK, HK = 4.5, 3.5                  # Kontorhaus
NEBEN = os.path.dirname(os.path.abspath(a[1]))   # Hilfsbilder (Schrift, Stuckrelief) liegen neben dem Ausgabeordner: sie stecken danach im Atlas und werden nicht ausgeliefert
# allgemeine Wörter, keine Marken; je Bogen acht: deutsch, überall verständlich, tschechisch, ungarisch
WORTE = [['BÄCKEREI', 'BLUMEN', 'APOTHEKE', 'CAFÉ', 'BUCHHANDLUNG', 'WEINHANDEL', 'SPORT', 'RESTAURANT'], ['SCHUHE', 'ÉTTEREM', 'KONDITOREI', 'GALERIE', 'HOTEL', 'BISTRO', 'SALON', 'BAR'],
         ['ANTIK', 'BOUTIQUE', 'OPTIKA', 'PEKÁRNA', 'KVĚTINY', 'LÉKÁRNA', 'KAVÁRNA', 'KNIHY'], ['VINOTÉKA', 'RESTAURACE', 'PÉKSÉG', 'VIRÁG', 'PATIKA', 'KÁVÉHÁZ', 'KÖNYVEK', 'BORBOLT'],
         ['OPTIK', 'MODE', 'SCHMUCK', 'FEINKOST', 'TEEHAUS', 'SCHREIBWAREN', 'REISEBÜRO', 'FRISEUR']]
WORT = lambda w: next(i * 8 + j for i, l in enumerate(WORTE) for j, x in enumerate(l) if x == w)
SCHRIFT = [os.path.join(NEBEN, 'schrift%d.png' % i) for i in range(len(WORTE))]


def schriftbogen(pfad, worte):
    """Ein quadratisches Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(worte)
    noto = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'))   # Noto Sans samt lateinischem Alphabet, ohne überlappende Umrisse; liegt Blender bei
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(worte):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = noto; c.size = 1; c.space_character = 1.14; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.2 / max(max(xs) - min(xs), .01), .66 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):   # fetter durch versetzte Abzüge
            q = o.copy(); q.location = (o.location.x + dx * .017 * s, o.location.y + dy * .017 * s, 0); sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8; cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 1024; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


# ---------- Stuckrelief: Ranken, Rosetten und Palmetten als Höhenbild, aus Halbkugeln entlang von Spiralen und Blättern gestempelt ----------
def stempel(H, pkt, mass):
    """Drückt Kugelkappen (x, y, r) in das Höhenbild; mass = Punkte je Einheit, Ursprung unten in der Mitte"""
    h, w = H.shape
    for x, y, r in pkt:
        px, py, pr = x * mass + w / 2, y * mass, max(r * mass, 1.)
        x0, x1, y0, y1 = int(max(px - pr, 0)), int(min(px + pr + 2, w)), int(max(py - pr, 0)), int(min(py + pr + 2, h))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        H[y0:y1, x0:x1] = np.maximum(H[y0:y1, x0:x1], np.sqrt(np.clip(pr * pr - (xx - px) ** 2 - (yy - py) ** 2, 0, None)) / mass)


def spirale(cx, cy, r0, r1, w0, umlauf, d0, d1, n=150):
    return [(cx + (r0 + (r1 - r0) * t) * math.cos(w0 + umlauf * 2 * math.pi * t), cy + (r0 + (r1 - r0) * t) * math.sin(w0 + umlauf * 2 * math.pi * t), d0 + (d1 - d0) * t) for t in np.linspace(0, 1, n)]


def blatt(x, y, winkel, laenge, breite, krumm=0., n=46):
    out = []
    for t in np.linspace(.0, 1., n):
        out.append((x, y, max(.004, breite * math.sin(math.pi * min(1, .12 + .88 * t)) ** .75)))
        w = winkel + krumm * t
        x, y = x + math.cos(w) * laenge / n, y + math.sin(w) * laenge / n
    return out


def spiegel(p):
    return p + [(-x, y, r) for x, y, r in p]


def stuckbilder():
    H = np.zeros((512, 1024), np.float32)   # Ranke, 2:1, eine Einheit = Bildhöhe
    p = []
    for i in range(8):
        w = i * math.pi / 4
        p += blatt(.05 * math.cos(w), .5 + .05 * math.sin(w), w, .22, .062)
    p += [(0, .5, .075)]
    p += spiegel(spirale(.60, .54, .30, .05, math.pi * 1.04, -1.75, .034, .022) + [(.60, .54, .055)] + blatt(.30, .52, 2.2, .36, .050, -1.5) + blatt(.32, .44, -2.1, .34, .048, 1.7) + blatt(.60, .84, .35, .30, .046, -1.6)
                 + blatt(.84, .70, .9, .22, .040, -1.1) + blatt(.52, .22, -.4, .34, .046, 1.0) + blatt(.80, .34, -.9, .22, .040, 1.4) + blatt(.42, .78, 1.9, .20, .036, -.9))
    stempel(H, p, 512.)
    schreibe(os.path.join(NEBEN, 'ranke.png'), np.repeat((H / H.max())[:, :, None], 3, 2))
    H = np.zeros((512, 1024), np.float32)   # Palmette mit Voluten für Giebelfelder und Schlusssteine
    p = []
    for i in range(-4, 5):
        w = math.pi / 2 - i * .33
        p += blatt(.02 * i, .14, w, .72 - abs(i) * .06, .066, -.10 * i)
    p += [(0, .13, .11)] + spiegel(spirale(.42, .16, .15, .03, math.pi * 1.1, -1.4, .035, .024) + [(.42, .16, .045)] + blatt(.52, .30, .5, .42, .055, -1.0) + blatt(.60, .12, .1, .34, .045, .6))
    stempel(H, p, 512.)
    schreibe(os.path.join(NEBEN, 'palmette.png'), np.repeat((H / H.max())[:, :, None], 3, 2))


if not REGELN:
    for pf, wo in zip(SCHRIFT, WORTE):
        assert len(wo) == 8
        merk = pf[:-4] + '.txt'   # welche Wörter im Bild stehen: nur bei Änderung neu rendern
        if not (os.path.exists(pf) and (PROBE or os.path.exists(merk) and open(merk, encoding='utf-8').read() == ' '.join(wo))):
            schriftbogen(pf, wo); open(merk, 'w', encoding='utf-8').write(' '.join(wo))
    stuckbilder()
# ---------- Waren: echte kleine Modelle, einmal scharf gerendert. Regalbilder (0,90 x 0,38 m, mit Rückwand und Schatten) und freigestellte Stücke (Puppen, Sträuße, Bilder, Plakate) auf einem Bogen, dazu drei Räume ----------
WB_M = 4.7                                  # Kantenlänge des Warenbogens in Metern (2048 Punkte: 436 je Meter)
REGALE = ['schuhe1', 'schuhe2', 'taschen', 'pullover', 'buecher1', 'buecher2', 'buecher3', 'flaschen1', 'flaschen2', 'brot1', 'brot2', 'kuchen1', 'kuchen2', 'apotheke1', 'apotheke2', 'dosen1', 'tee2', 'brillen1', 'brillen2', 'schmuck1', 'uhren1', 'feinkost1', 'feinkost2', 'papier1', 'antik1']
FREI = {'kleid1': (.02, 2.2, .5, 1.36), 'kleid2': (.54, 2.2, .5, 1.36), 'anzug': (1.06, 2.2, .58, 1.36), 'rosen': (1.68, 2.2, .44, .62), 'tulpen': (2.14, 2.2, .44, .62), 'sonnen': (1.68, 2.88, .44, .62), 'topf': (2.14, 2.88, .44, .62),
        'bild1': (2.62, 2.2, .64, .48), 'bild2': (2.62, 2.72, .64, .48), 'bild3': (2.62, 3.24, .48, .62), 'plakat1': (3.32, 2.2, .44, .62), 'plakat2': (3.80, 2.2, .44, .62), 'plakat3': (3.32, 2.88, .44, .62)}
ZELLE = {n: (.02 + (i % 5) * .93, .02 + (i // 5) * .42, .90, .38) for i, n in enumerate(REGALE)} | FREI
RAEUME = ['raum_l', 'raum_g', 'raum_s']; RB, RH = 2.4, 2.8            # Raumbild: so breit und hoch ist die Öffnung, durch die man hineinsieht
WARENBILD = os.path.join(NEBEN, 'waren.png'); RAUMBILD = {n: os.path.join(NEBEN, n + '.png') for n in RAEUME}


class Modell:
    """Baut Gegenstände aus Grundkörpern in eine leere Szene: x nach rechts, y vom Betrachter weg, z nach oben"""
    def __init__(s):
        from mathutils import Matrix
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.sc, s.M, s.lage, s.stoffe, s.zahl = bpy.context.scene, Matrix, Matrix(), {}, np.random.RandomState(7)

    def stoff(s, f, rau=.55, metall=0., art=None):
        k = (tuple(round(x, 4) for x in f), rau, metall, art)
        if k not in s.stoffe:
            m = bpy.data.materials.new('w'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = (*f, 1); b.inputs['Roughness'].default_value = rau; b.inputs['Metallic'].default_value = metall
            if art in ('kruste', 'holz', 'welt', 'stoff', 'laub'):
                t, r, c = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeValToRGB'), nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
                nt.links.new(c.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs['Vector']); nt.links.new(t.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
                t.inputs['Scale'].default_value = {'kruste': 22, 'holz': 5, 'welt': 14, 'stoff': 70, 'laub': 26}[art]; mp.inputs['Scale'].default_value = (1, 1, 9) if art == 'holz' else (1, 1, 1)
                a, z = {'kruste': (.5, 1.35), 'holz': (.7, 1.2), 'welt': (1, 1), 'stoff': (.82, 1.12), 'laub': (.45, 1.5)}[art]
                r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = (.49, .51) if art == 'welt' else (.32, .68)
                r.color_ramp.elements[0].color = (*(min(x * a, 1) for x in f), 1); r.color_ramp.elements[1].color = (.10, .34, .10, 1) if art == 'welt' else (*(min(x * z, 1) for x in f), 1)
            s.stoffe[k] = m
        return s.stoffe[k]

    def netz(s, v, f, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), mass=1., rau=.55, metall=0., art=None, glatt=True, fase=0.):
        from mathutils import Euler
        me = bpy.data.meshes.new('w'); me.from_pydata([tuple(p) for p in v], [], f)
        if fase:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=fase, segments=2, affect='EDGES'); bm.to_mesh(me); bm.free()
        me.materials.append(s.stoff(farbe, rau, metall, art))
        if glatt:
            me.shade_smooth(); me.set_sharp_from_angle(angle=R(50))
        o = bpy.data.objects.new('w', me); m3 = mass if isinstance(mass, tuple) else (mass,) * 3
        o.matrix_world = s.lage @ s.M.Translation(ort) @ Euler([R(x) for x in dreh]).to_matrix().to_4x4() @ s.M.Diagonal((*m3, 1)); s.sc.collection.objects.link(o)
        return o

    def kiste(s, w, d, h, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), fase=.002, **k):
        x, y = w / 2, d / 2
        return s.netz([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], farbe, ort, dreh, fase=min(fase, w * .3, d * .3, h * .3), **k)

    def dreh(s, prof, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), n=26, **k):
        v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
        return s.netz(v, f, farbe, ort, dreh, **k)

    def kugel(s, rx, ry, rz, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), n=16, **k):
        return s.dreh([(math.sin(t), -math.cos(t)) for t in np.linspace(.001, math.pi - .001, n // 2 + 2)], farbe, ort, dreh, n, mass=(rx, ry, rz), **k)

    def zug(s, ringe, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), n=20, zu=True, **k):
        """Haut über senkrecht gestapelte Ellipsen (x, y, z, rx, ry)"""
        v = [(x + rx * math.cos(2 * math.pi * i / n), y + ry * math.sin(2 * math.pi * i / n), z) for x, y, z, rx, ry in ringe for i in range(n)]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(ringe) - 1) for i in range(n)]
        if zu:
            f += [tuple(range(n))[::-1], tuple(range((len(ringe) - 1) * n, len(ringe) * n))]
        return s.netz(v, f, farbe, ort, dreh, **k)

    def leisten(s, ringe, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), n=9, **k):
        """Haut über Querschnitte entlang x: (x, halbe Breite, z unten, z oben), oben rund (Schuhe)"""
        v = []
        for x, w, z0, z1 in ringe:
            v += [(x, w * math.cos(t), z0 + (z1 - z0) * abs(math.sin(t)) ** .6) for t in np.linspace(0, math.pi, n)]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(ringe) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((len(ringe) - 1) * n, len(ringe) * n))]
        return s.netz(v, [q[::-1] for q in f], farbe, ort, dreh, **k)

    def rohr(s, p, r, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), n=8, zu=False, **k):
        """Schlauch entlang eines Linienzugs, r Zahl oder Liste"""
        p = [np.array(q, float) for q in p]; m = len(p); v = []
        for i, q in enumerate(p):
            t = (p[(i + 1) % m] - p[i - 1]) if zu else p[min(i + 1, m - 1)] - p[max(i - 1, 0)]; t /= np.linalg.norm(t) or 1
            h = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(t, h); ri = r[i] if isinstance(r, (list, tuple)) else r
            v += [tuple(q + ri * (math.cos(2 * math.pi * a / n) * h + math.sin(2 * math.pi * a / n) * g)) for a in range(n)]
        f = [(j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i) for j in range(m if zu else m - 1) for i in range(n)] + ([] if zu else [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))])
        return s.netz(v, f, farbe, ort, dreh, **k)

    def flach(s, p, y, farbe, ort=(0, 0, 0), dreh=(0, 0, 0), **k):
        """Fläche aus Punkten (x, z), schaut zum Betrachter"""
        return s.netz([(x, y, z) for x, z in p], [tuple(range(len(p)))], farbe, ort, dreh, glatt=False, **k)


SCHW, WEI, ROT, BLAU, GRUEN, BEIGE, BRAUN, MESS = (.02, .02, .022), (.82, .81, .77), (.42, .025, .03), (.03, .07, .22), (.04, .15, .07), (.62, .50, .34), (.16, .07, .03), (.70, .46, .14)


def schuh(m, x, y, farbe, art='flach', gier=-14, g=1.):
    """Ein Schuh von der Seite, Spitze rechts"""
    o, d = (x, y, 0), (0, 0, gier); k = dict(ort=o, dreh=d, mass=g)
    if art == 'pumps':
        q = [(0, .022, .070, .112), (.03, .027, .069, .116), (.07, .027, .053, .086), (.11, .028, .029, .058), (.15, .034, .011, .048), (.19, .038, .004, .049), (.22, .032, .003, .038), (.245, .016, .003, .018), (.252, .004, .004, .008)]
        m.leisten(q, farbe, rau=.22, **k); m.leisten([(a, w * .8, z1 - .004, z1 + .0015) for a, w, _, z1 in q[1:5]], (.35, .22, .14), **k); m.rohr([(.014, 0, .072), (.018, 0, .03), (.021, 0, 0)], [.015 * g, .007 * g, .006 * g], farbe, rau=.22, **k); return
    dick = {'flach': .016, 'turn': .030, 'stiefel': .022}[art]; sohle = WEI if art == 'turn' else (.05, .03, .02)
    q = [(0, .024, .05), (.012, .033, .076), (.05, .038, .086), (.10, .038, .082), (.15, .041, .072), (.20, .044, .056), (.24, .041, .044), (.27, .028, .034), (.283, .010, .022)]
    m.leisten([(a * 1.03 - .004, w * 1.10, 0 if a < .08 or a > .13 or art == 'turn' else .007, dick) for a, w, _ in q], sohle, **k)
    m.leisten([(a, w, dick - .002, z + dick * .6) for a, w, z in q], farbe, rau=.75 if art == 'turn' else .28, **k)
    if art == 'stiefel':
        m.zug([(.050, 0, .07, .046, .037), (.048, 0, .14, .043, .038), (.046, 0, .22, .052, .044), (.046, 0, .31, .056, .048)], farbe, rau=.28, **k); m.zug([(.046, 0, .309, .050, .042), (.046, 0, .312, .050, .042)], SCHW, **k); m.rohr([(-.004, -.035, .15), (.05, -.052, .15), (.098, -.02, .15)], .006 * g, MESS if farbe != SCHW else (.3, .3, .3), **k); return
    m.kugel(.044, .027, .010, SCHW, (x + .052 * g * math.cos(R(gier)), y + .052 * g * math.sin(R(gier)), (.092 + dick * .4) * g), (0, 10, gier))
    for i in range(4):
        a = .105 + i * .017; z = .088 - i * .0085 + dick * .6; m.rohr([(a, -.022, z - .006), (a + .004, 0, z + .001), (a, .022, z - .006)], .0032 * g, WEI if art == 'turn' else (.08, .05, .03), **k)
    if art == 'turn':
        m.leisten([(a - .004, w * 1.04, dick, z + dick * .55) for a, w, z in q[:3]], SCHW if farbe[0] > .5 else (.62, .60, .56), rau=.6, **k)   # Fersenkappe statt Streifen: Streifen an der Seite sind Marken


def flasche(m, x, y, glas, etikett=WEI, kapsel=ROT, g=1.):
    m.dreh([(0, 0), (.037, .002), (.038, .19), (.033, .212), (.017, .25), (.0135, .30), (.0155, .302), (.0155, .315), (0, .316)], glas, (x, y, 0), rau=.08, mass=g); m.dreh([(.0388, .055), (.0388, .135)], etikett, (x, y, 0), rau=.8, mass=g); m.dreh([(.0389, .112), (.0389, .122)], kapsel, (x, y, 0), mass=g); m.dreh([(.0165, .262), (.0165, .318), (0, .319)], kapsel, (x, y, 0), rau=.35, mass=g)


def glas_voll(m, x, y, inhalt, deckel=ROT, r=.042, h=.11):
    m.dreh([(0, 0), (r, .003), (r, h * .84), (r * .84, h * .94), (r * .84, h)], inhalt, (x, y, 0), rau=.12, art='kruste'); m.dreh([(r * .92, h * .95), (r * .92, h * 1.12), (0, h * 1.13)], deckel, (x, y, 0), rau=.4); m.dreh([(r * 1.012, h * .24), (r * 1.012, h * .62)], WEI, (x, y, 0), rau=.8)


def dose(m, x, y, farbe, r=.045, h=.15, band=MESS):
    m.dreh([(0, 0), (r, .001), (r, h), (0, h + .001)], farbe, (x, y, 0), rau=.35); m.dreh([(r * 1.05, h), (r * 1.05, h + .024), (r * .5, h + .030), (0, h + .030)], band, (x, y, 0), rau=.3, metall=.4); m.dreh([(r * 1.012, h * .30), (r * 1.012, h * .66)], (.80, .74, .58), (x, y, 0), rau=.7); m.dreh([(r * 1.02, h * .42), (r * 1.02, h * .54)], farbe, (x, y, 0), rau=.6)


def regalbild(m, n):
    """Inhalt eines Regalfachs: x von -.45 bis .45, y von 0 (vorn) bis .28, z von 0 bis .34"""
    z = m.zahl; hell = n[:-1] not in ('buecher', 'flaschen', 'brot', 'antik', 'dosen', 'feinkost')
    grund = {True: (.80, .78, .73), False: (.42, .27, .15)}[hell]
    m.kiste(.93, .02, .47, grund, (0, .30, -.12), fase=0, art=None if hell else 'holz'); m.kiste(.93, .34, .03, (.74, .72, .67) if hell else (.36, .22, .12), (0, .14, -.03), art=None if hell else 'holz')
    reihe = lambda k, a=.42: np.linspace(-a, a, k)
    if n == 'schuhe1':
        for i, (f, a) in enumerate(((ROT, 'pumps'), (SCHW, 'pumps'), ((.50, .30, .18), 'pumps'))):
            x = -.43 + i * .30; schuh(m, x + .03, .17, f, a); schuh(m, x, .07, f, a)
    elif n == 'schuhe2':
        for i, (f, a) in enumerate(((BRAUN, 'flach'), ((.70, .70, .68), 'turn'), (BLAU, 'turn'))):
            x = -.43 + i * .30; schuh(m, x + .03, .18, f, a); schuh(m, x, .07, f, a)
    elif n == 'taschen':
        for x, f, w in ((-.30, ROT, .24), (.02, (.36, .19, .08), .28)):
            m.zug([(0, 0, 0, w / 2, .055), (0, 0, .02, w / 2 + .006, .060), (0, 0, .17, w / 2 - .02, .040), (0, 0, .175, w / 2 - .03, .030)], f, (x, .13, 0), n=28, rau=.35); m.rohr([(-w * .27, 0, .165), (-w * .24, 0, .25), (0, 0, .285), (w * .24, 0, .25), (w * .27, 0, .165)], .006, f, (x, .13, 0), rau=.35); m.kiste(.03, .012, .024, MESS, (x, .073, .115), metall=.6, rau=.3)
        schuh(m, .20, .17, (.11, .05, .025), 'stiefel', -10); schuh(m, .17, .07, (.11, .05, .025), 'stiefel', -10)
    elif n == 'pullover':
        for i, x in enumerate((-.31, .0, .31)):
            for j in range(6 - i % 2):
                f = [(.55, .50, .42), (.20, .24, .30), (.42, .06, .07), (.10, .20, .16), (.62, .46, .20), (.70, .68, .64)][(i * 2 + j) % 6]; m.kiste(.25, .22, .040, f, (x + .004 * (j % 2), .13, j * .043), fase=.016, rau=.95, art='stoff'); m.kiste(.10, .03, .010, f, (x, .024, j * .043 + .016), fase=.004, rau=.95)
    elif n in ('buecher1', 'buecher2'):
        x = -.44; satz = [(.30, .04, .04), (.05, .10, .20), (.08, .18, .11), (.50, .36, .18), (.66, .60, .48), (.13, .07, .05), (.36, .15, .06), (.20, .22, .24), (.46, .10, .08), (.10, .24, .30), (.72, .68, .60)]
        while x < .42:
            b, h, t = z.uniform(.020, .044), z.uniform(.20, .305), z.uniform(.14, .19); f = satz[z.randint(len(satz))]
            if n == 'buecher2' and -.05 < x < .06:   # ein liegender Stapel dazwischen
                for j in range(5):
                    m.kiste(.24 - j * .008, .17, .030, satz[(j * 3 + 1) % len(satz)], (x + .13, .12, j * .031), fase=.003); m.kiste(.05, .003, .016, MESS, (x + .13, .033, j * .031 + .007), fase=0)
                x += .27; continue
            m.kiste(b - .0015, t, h, f, (x + b / 2, .03 + t / 2, 0), fase=.004, rau=.6); g = MESS if sum(f) < .6 else (.12, .06, .05)
            for zz, hh in ((h * .84, .004), (h * .20, .004), (h * .62, .030 if z.rand() < .6 else .004)):
                m.kiste(b * .80, .003, hh, g, (x + b / 2, .0295, zz), fase=0)
            x += b
    elif n == 'buecher3':                       # Neuerscheinungen: Umschläge von vorn, schräg gestellt
        for i, (f, g) in enumerate((((.60, .12, .08), 'sonne'), ((.06, .16, .30), 'berg'), ((.78, .72, .58), 'blatt'), ((.10, .26, .18), 'berg'), ((.70, .48, .14), 'blatt'))):
            o, d = (-.36 + i * .18, .10, 0), (-14, 0, 0); m.kiste(.155, .022, .235, f, o, d, fase=.002, rau=.45); k = dict(ort=o, dreh=d); h2 = tuple(min(1, x * 2.6 + .12) for x in f) if sum(f) < 1.2 else (.30, .08, .06)
            if g == 'sonne':
                m.flach([(.040 * math.cos(t), .10 + .040 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22)[:-1]], -.0125, (.86, .62, .16), **k)
            elif g == 'berg':
                m.flach([(-.062, .05), (.062, .05), (.030, .105), (.012, .085), (-.020, .14)], -.0125, h2, **k)
            else:
                m.flach([(0, .045), (.030, .075), (.028, .115), (0, .155), (-.028, .115), (-.030, .075)], -.0125, h2, **k)
            for zz, w in ((.205, .11), (.188, .075), (.022, .06)):
                m.flach([(-w / 2, zz), (w / 2, zz), (w / 2, zz + .009), (-w / 2, zz + .009)], -.0125, h2, **k)
    elif n == 'flaschen1':
        for i, x in enumerate(reihe(9, .40)):
            flasche(m, x + .04, .20, (.014, .035, .014)); flasche(m, x, .09, [(.016, .045, .016), (.05, .008, .012), (.016, .045, .016)][i % 3], [(.80, .76, .64), (.70, .62, .42), (.84, .82, .78)][i // 3], [ROT, MESS, SCHW][i // 3])
    elif n == 'flaschen2':
        for i, x in enumerate(reihe(8, .40)):
            f = [(.30, .36, .10), (.46, .20, .03), (.55, .58, .52)][i % 3]; flasche(m, x, .10, f, WEI if i % 2 else (.12, .16, .12), [MESS, SCHW, GRUEN][i % 3], .97)
            m.dreh([(0, 0), (.022, .001), (.004, .008), (.003, .07), (.030, .10), (.034, .135), (.027, .165)], (.72, .76, .76), (x + .05, .22, 0), rau=.05)
    elif n == 'brot1':
        for i, (x, y) in enumerate(((-.32, .10), (.0, .09), (.31, .10), (-.17, .22), (.16, .22))):
            l = i in (1, 3); f = [(.52, .25, .08), (.62, .34, .12), (.40, .17, .05), (.58, .30, .10), (.48, .22, .07)][i]; m.kugel(.155 if l else .125, .078 if l else .10, .080 if l else .092, f, (x, y, .062), rau=.8, art='kruste', n=22)
            for j in (-1, 0, 1):
                m.kugel(.010, .055, .008, (.80, .62, .36), (x + j * (.065 if l else .045), y - .012, .062 + (.078 if l else .090) * math.sqrt(max(0, 1 - (j * (.42 if l else .36)) ** 2)) - .004), (0, 0, 24), rau=.9)
    elif n == 'brot2':
        m.kiste(.24, .18, .10, (.46, .30, .14), (-.31, .14, 0), art='holz')       # Korb mit Stangenbroten
        for i in range(6):
            m.kugel(.026, .026, .19, (.64, .36, .13), (-.40 + i * .036, .13 + (i % 2) * .04, .15), (4, (i - 2.5) * 3, 0), art='kruste', rau=.8, n=14)
        for i in range(11):
            x, y = -.10 + (i % 4) * .078 + (i // 4) * .03, .07 + (i // 4) * .062; m.kugel(.040, .038, .030, (.66, .40, .15), (x, y, .026 + (.026 if i > 7 else 0)), art='kruste', rau=.75); m.kugel(.026, .005, .004, (.84, .68, .42), (x, y - .006, .055 + (.026 if i > 7 else 0)), (0, 0, 20))
        br = [(-.5, -.62), (-.1, -.12), (.14, .18), (.55, .56), (.90, .22), (.74, -.42), (0, -.84), (-.74, -.42), (-.90, .22), (-.55, .56), (-.14, .18), (.1, -.12), (.5, -.62)]; fein = []   # Brezeln
        for i in range(len(br) - 1):
            p = [np.array(br[min(max(i + q, 0), len(br) - 1)]) for q in (-1, 0, 1, 2)]
            fein += [tuple(.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3)) for t in np.linspace(0, 1, 5)[:-1]]
        for x, zz in ((.32, .085), (.32, .245)):
            m.rohr([(a * .088, .005 * (i % 2), b * .088) for i, (a, b) in enumerate(fein)], .0125, (.36, .13, .035), (x, .10, zz), (-10, 0, 0), rau=.35)
        m.kiste(.24, .01, .33, (.40, .26, .14), (.32, .135, 0), (-10, 0, 0), art='holz')
    elif n in ('kuchen1', 'kuchen2'):
        def torte(x, y, zz, r, h, f, rand, obst, ganz=True):
            m.dreh([(0, 0), (r, .001), (r * 1.01, h), (r * .94, h + .006), (0, h + .006)], f, (x, y, zz), rau=.5, n=34)
            for i in range(12):
                t = i * math.pi / 6; m.kugel(.014, .014, .015, rand, (x + r * .84 * math.cos(t), y + r * .84 * math.sin(t), zz + h + .014), n=10, rau=.5)
                if obst:
                    m.kugel(.0085, .0085, .0085, obst, (x + r * .84 * math.cos(t), y + r * .84 * math.sin(t), zz + h + .032), n=10, rau=.15)
        staender = lambda x, y, r, h: m.dreh([(.055, 0), (.050, .006), (.012, .02), (.012, h - .012), (r, h - .006), (r, h), (0, h)], (.80, .80, .78), (x, y, 0), rau=.2, n=34)
        if n == 'kuchen1':
            staender(-.30, .14, .125, .11); torte(-.30, .14, .11, .11, .085, (.80, .72, .58), (.86, .83, .76), (.55, .02, .04)); staender(.31, .14, .125, .07); torte(.31, .14, .07, .11, .09, (.13, .05, .022), (.84, .80, .72), None)
            torte(0, .11, 0, .115, .07, (.82, .48, .50), (.86, .80, .76), (.60, .03, .05))
        else:
            for x, fr in ((-.31, (.55, .03, .05)), (.02, (.86, .52, .06))):
                m.dreh([(0, 0), (.115, .001), (.128, .034), (.118, .036), (.112, .024), (0, .024)], (.62, .36, .14), (x, .13, 0), rau=.8, n=34, art='kruste')
                for i in range(30):
                    r, t = .105 * math.sqrt((i + .5) / 30), i * 2.4; m.kugel(.0165, .0165, .013, fr, (x + r * math.cos(t), .13 + r * math.sin(t), .032), n=10, rau=.15)
            for i in range(6):     # Törtchen auf der Etagere
                x, y = .24 + (i % 3) * .085, .07 + (i // 3) * .10; m.dreh([(.022, 0), (.032, .035), (0, .036)], (.50, .28, .12), (x, y, 0), n=14); m.kugel(.031, .031, .024, [(.84, .60, .62), (.86, .82, .72), (.20, .09, .04)][i % 3], (x, y, .046)); m.kugel(.008, .008, .008, (.55, .02, .04), (x, y, .072), rau=.15)
    elif n in ('apotheke1', 'apotheke2'):
        farb = [(.10, .36, .20), (.12, .28, .55), (.62, .10, .10), (.80, .46, .08), (.16, .44, .46)]
        if n == 'apotheke1':
            x, i = -.42, 0
            while x < .36:
                w, h, t = [(.075, .12), (.11, .07), (.06, .15), (.13, .09)][i % 4][0], [(.075, .12), (.11, .07), (.06, .15), (.13, .09)][i % 4][1], .05; f = farb[i % 5]
                for j in range(2 if h < .1 else 1):
                    for k_ in range(2):
                        yy, zz = .07 + k_ * .09, j * h; m.kiste(w, t, h - .002, WEI, (x + w / 2, yy, zz), rau=.45); m.kiste(w * 1.004, t * 1.01, h * .26, f, (x + w / 2, yy, zz + h * .08), rau=.45, fase=.0005)
                        if not k_:
                            m.kiste(w * .52, .002, h * .07, f, (x + w * .36, yy - t / 2 - .0008, zz + h * .66), fase=0); m.kiste(w * .34, .002, h * .04, (.35, .35, .35), (x + w * .27, yy - t / 2 - .0008, zz + h * .52), fase=0)
                x += w + .018; i += 1
        else:
            for i, x in enumerate(reihe(5, .37)):      # braune Apothekengläser mit Schild, dahinter weiße Porzellangefäße
                m.dreh([(0, 0), (.052, .002), (.052, .15), (.040, .175), (.034, .18), (.034, .195)], (.17, .065, .015), (x, .09, 0), rau=.08); m.dreh([(.036, .195), (.036, .215), (.016, .222), (.014, .24), (0, .243)], (.17, .065, .015), (x, .09, 0), rau=.08)
                m.flach([(-.032, .055), (.032, .055), (.032, .115), (-.032, .115)], -.053, WEI, (x, .09, 0)); m.flach([(-.022, .078), (.022, .078), (.022, .084), (-.022, .084)], -.0535, SCHW, (x, .09, 0)); m.flach([(-.016, .094), (.016, .094), (.016, .100), (-.016, .100)], -.0535, SCHW, (x, .09, 0))
                if i < 4:
                    m.dreh([(0, 0), (.045, .002), (.050, .20), (.040, .235), (.042, .24), (.030, .262), (.010, .275), (0, .29)], (.82, .82, .79), (x + .0925, .21, 0), rau=.2); m.dreh([(.0505, .19), (.0505, .196)], BLAU, (x + .0925, .21, 0))
    elif n == 'dosen1':
        for i, x in enumerate(reihe(8, .39)):
            dose(m, x, .09, [ROT, GRUEN, BLAU, (.10, .08, .07), (.55, .30, .06), (.30, .05, .16), (.05, .22, .22), ROT][i], h=.15 if i % 2 else .185)
        for i, x in enumerate(reihe(7, .34)):
            dose(m, x, .21, [GRUEN, BLAU, ROT, (.55, .30, .06), (.05, .22, .22), (.10, .08, .07), GRUEN][i], h=.24, r=.040)
    elif n == 'tee2':
        for x, f in ((-.29, (.80, .80, .77)), (.27, (.06, .16, .30))):
            m.kugel(.078, .070, .066, f, (x, .14, .070), rau=.15, n=24); m.dreh([(.030, .130), (.026, .140), (.010, .146), (.011, .160), (0, .166)], f, (x, .14, 0), rau=.15); m.rohr([(.066, 0, .055), (.105, 0, .085), (.128, 0, .135)], [.017, .012, .009], f, (x, .14, 0), rau=.15); m.rohr([(-.070, 0, .10), (-.115, 0, .115), (-.122, 0, .07), (-.072, 0, .040)], .007, f, (x, .14, 0), rau=.15)
        for x, y, f in ((-.10, .08, WEI), (.02, .13, (.55, .12, .12)), (.12, .07, WEI)):
            m.dreh([(0, .004), (.055, .010), (.058, .014)], f, (x, y, 0), rau=.15); m.dreh([(.018, .008), (.036, .035), (.041, .062), (.038, .062), (.030, .05), (0, .05)], f, (x, y, 0), rau=.15); m.rohr([(.038, 0, .052), (.058, 0, .046), (.054, 0, .024), (.034, 0, .022)], .0045, f, (x, y, 0))
    elif n in ('brillen1', 'brillen2'):
        def brille(x, y, zz, f, dunkel, rund_, g=1.25):
            for s_ in (-1, 1):
                ring = [(s_ * .034 + .027 * math.copysign(abs(math.cos(t)) ** (1 if rund_ else .55), math.cos(t)), 0, .022 * math.copysign(abs(math.sin(t)) ** (1 if rund_ else .6), math.sin(t))) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
                m.rohr(ring, .0036 * g, f, (x, y, zz), zu=True, mass=g, rau=.2); m.netz([(a, .002, c) for a, _, c in ring], [tuple(range(24))[::-1]], (.03, .03, .035) if dunkel else (.62, .70, .74), (x, y, zz), mass=g, rau=.05); m.rohr([(s_ * .061, 0, .008), (s_ * .064, .02, .008), (s_ * .058, .11, .002)], .003 * g, f, (x, y, zz), mass=g)
            m.rohr([(-.008, 0, .006), (0, -.002, .010), (.008, 0, .006)], .0035 * g, f, (x, y, zz), mass=g)
        for j, zz in enumerate((.065, .235)):
            m.kiste(.92, .10, .012, (.84, .84, .82), (0, .10 + j * .08, zz - .050), rau=.2)
            for i, x in enumerate(reihe(4, .335)):
                q = i + j * 4 + (3 if n == 'brillen2' else 0); f = [SCHW, (.24, .09, .03), (.55, .04, .05), MESS, (.05, .10, .28), (.10, .10, .11), (.45, .25, .10), (.05, .28, .20)][q % 8]; m.kiste(.012, .012, .04, (.7, .7, .7), (x, .115 + j * .08, zz - .040)); brille(x, .075 + j * .08, zz, f, q % 3 == 1, q % 2 == 0)
    elif n == 'schmuck1':
        for x, h, f in ((-.29, 1., (.86, .84, .78)), (.02, 1.12, MESS), (.31, 1., (.72, .74, .78))):    # Büsten mit Ketten, davor Ringe
            m.zug([(0, 0, 0, .088, .05), (0, 0, .10 * h, .096, .050), (0, 0, .16 * h, .086, .042), (0, 0, .19 * h, .040, .034), (0, 0, .25 * h, .034, .032), (0, 0, .27 * h, .030, .028)], (.035, .035, .06), (x, .17, 0), rau=.95)
            for r_, u, k_ in ((.055, .085, 19), (.040, .135, 15)):
                for i in range(k_):
                    t = math.pi * (1.02 + .96 * i / (k_ - 1)); m.kugel(.0068, .0068, .0068, f, (x + r_ * math.cos(t) * 1.05, .17 - .053 + .012 * abs(math.cos(t)), (.185 * h + (.185 * h - u) * math.sin(t) * 1.)), n=8, rau=.12, metall=0. if f[2] > .7 else .5)
            m.kugel(.012, .008, .015, (.45, .02, .05), (x, .112, .072 if h > 1 else .070), n=10, rau=.05)
        for x in (-.44, -.145, .165, .44):
            m.kiste(.06, .05, .028, (.32, .03, .05), (x, .06, 0), rau=.9, fase=.006); m.rohr([(.013 * math.cos(t), 0, .013 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], .0022, MESS, (x, .05, .036), zu=True, metall=.5, rau=.2); m.kugel(.005, .005, .005, (.80, .88, .90), (x, .05, .052), n=8, rau=.02)
    elif n == 'uhren1':
        for i, x in enumerate(reihe(5, .36)):
            f, b = [(MESS, BRAUN), ((.70, .71, .72), SCHW), (SCHW, (.5, .5, .52)), (MESS, ROT), ((.70, .71, .72), BLAU)][i]; o, d = (x, .12, .075 if i % 2 else .115), (-18, 0, 0)
            m.kiste(.10, .10, .06 if i % 2 else .10, (.82, .80, .74), (x, .13, 0), rau=.8, fase=.01); m.kiste(.030, .010, .155, b, (o[0], o[1] - .040, o[2] - .045), d, rau=.6, fase=.004); k = dict(ort=(o[0], o[1] - .052, o[2] + .03), dreh=(72, 0, 0))
            m.dreh([(.036, -.006), (.040, 0), (.036, .010), (.032, .011)], f, metall=.4, rau=.2, **k); m.dreh([(.033, .009), (0, .009)], WEI if i % 2 == 0 else (.04, .05, .08), rau=.3, **k)
            for a, l in ((60, .021), (-50, .027)):
                m.rohr([(0, 0, 0), (math.sin(R(a)) * l, 0, math.cos(R(a)) * l)], .0018, SCHW if i % 2 == 0 else WEI, (o[0], o[1] - .066, o[2] + .033))
        m.kiste(.92, .02, .20, (.10, .11, .20), (0, .27, .13), rau=.95)
    elif n == 'feinkost1':
        for x, y, zz, r, h, f in ((-.33, .15, 0, .10, .075, (.80, .52, .12)), (-.33, .15, .075, .092, .06, (.60, .06, .04)), (-.10, .17, 0, .085, .11, (.84, .70, .36))):
            m.dreh([(0, 0), (r * .96, .001), (r, .01), (r, h - .01), (r * .96, h), (0, h)], f, (x, y, zz), rau=.4, n=34)
        m.netz([(0, 0, 0), (.13, -.045, 0), (.13, .045, 0), (0, 0, .055), (.13, -.045, .055), (.13, .045, .055)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], (.86, .68, .28), (-.10, .055, 0), glatt=False)
        for i, x in enumerate((.09, .20, .31)):        # Schinken und Würste am Haken
            r, h = ((.026, .100), (.048, .090), (.026, .085))[i]; m.kugel(r, r * .95, h, (.30, .055, .035) if i == 1 else (.26, .045, .035), (x, .15, .285 - h), (0, 0, 0), art='kruste', rau=.45); m.rohr([(x, .15, .28), (x, .15, .315)], .0025, (.62, .55, .42))
        m.rohr([(.03, .15, .315), (.44, .15, .315)], .006, (.5, .5, .5)); m.kugel(.055, .05, .035, (.62, .36, .14), (.40, .09, .034), art='kruste')
    elif n == 'feinkost2':
        for i, x in enumerate(reihe(8, .40)):
            glas_voll(m, x, .08, [(.55, .06, .03), (.70, .40, .05), (.20, .26, .06), (.30, .03, .10)][i % 4], [ROT, WEI, GRUEN, MESS][i % 4])
            if i < 7:
                flasche(m, x + .057, .20, (.34, .32, .05) if i % 2 else (.05, .09, .03), (.80, .74, .52), SCHW, .86)
    elif n == 'papier1':
        for j in range(6):
            m.kiste(.21, .15, .022, [ROT, (.70, .66, .56), BLAU, (.10, .10, .11), GRUEN, (.62, .42, .12)][j], (-.32, .14, j * .0235), (0, 0, (j % 3 - 1) * 3), fase=.002)
        for x, f in ((-.13, (.72, .72, .70)), (.0, (.30, .06, .05))):   # Stiftebecher
            m.dreh([(0, 0), (.036, .001), (.040, .095), (.036, .095), (.034, .02), (0, .02)], f, (x, .11, 0), rau=.4)
            for i in range(7):
                t = i * .9; m.rohr([(.012 * math.cos(t), .012 * math.sin(t), .02), (.034 * math.cos(t), .030 * math.sin(t), .175 + .012 * (i % 3))], .0042, [(.80, .60, .05), ROT, BLAU, GRUEN, SCHW, (.85, .40, .06), (.45, .10, .35)][i], (x, .11, 0))
        m.dreh([(0, 0), (.060, .001), (.055, .012), (.010, .02), (.010, .05)], BRAUN, (.18, .14, 0), rau=.3); m.kugel(.090, .090, .090, (.12, .34, .58), (.18, .14, .155), art='welt', rau=.3, n=28); m.rohr([(.098 * math.cos(t), 0, .155 + .098 * math.sin(t)) for t in np.linspace(-1.35, 1.35, 13)], .004, MESS, (.18, .14, 0), metall=.5)
        for i in range(5):
            m.kiste(.030, .19, .25, [BLAU, ROT, (.10, .10, .11), GRUEN, (.62, .60, .55)][i], (.315 + i * .032, .15, 0)); m.flach([(-.010, .15), (.010, .15), (.010, .20), (-.010, .20)], -.0965, WEI, (.315 + i * .032, .15, 0))
    elif n == 'antik1':
        m.dreh([(0, 0), (.040, .002), (.036, .02), (.075, .10), (.080, .15), (.045, .22), (.030, .25), (.045, .28), (.040, .28)], (.78, .79, .80), (-.34, .14, 0), rau=.12, n=30)
        for zz, r in ((.07, .062), (.19, .066), (.235, .037)):
            m.dreh([(r, zz), (r * 1.0, zz + .012)], (.05, .12, .42), (-.34, .14, 0), mass=(1.03, 1.03, 1), n=30)
        m.kiste(.24, .10, .03, BRAUN, (0, .14, 0)); m.kiste(.20, .09, .17, BRAUN, (0, .14, .03), rau=.25); m.kugel(.10, .045, .075, BRAUN, (0, .14, .20), rau=.25, n=24); m.dreh([(.068, 0), (.064, .012), (.058, .012)], MESS, (0, .094, .135), (90, 0, 0), metall=.5, rau=.2); m.dreh([(.060, .006), (0, .006)], (.86, .84, .76), (0, .094, .135), (90, 0, 0))   # Kaminuhr
        for t in range(12):
            a = t * math.pi / 6; m.kiste(.005, .002, .010, SCHW, (.048 * math.sin(a), .0865, .130 + .048 * math.cos(a)), fase=0)
        for a, l in ((55, .030), (-20, .042)):
            m.rohr([(0, 0, 0), (math.sin(R(a)) * l, 0, math.cos(R(a)) * l)], .0022, SCHW, (0, .085, .135))
        for x in (.22, .42):     # Leuchter
            m.dreh([(0, 0), (.045, .002), (.040, .012), (.010, .03), (.016, .06), (.008, .09), (.015, .14), (.022, .16), (.018, .165)], MESS, (x, .12, 0), metall=.6, rau=.25); m.dreh([(.010, .165), (.010, .27), (0, .272)], (.84, .80, .68), (x, .12, 0))
        m.kiste(.13, .015, .17, MESS, (.32, .20, .04), (-10, 0, 0), rau=.35); m.kiste(.095, .017, .135, (.20, .13, .09), (.32, .1985, .058), (-10, 0, 0)); m.kugel(.022, .004, .030, (.72, .50, .38), (.32, .178, .14), n=14); m.kugel(.038, .004, .024, (.05, .05, .07), (.32, .176, .088), n=14)


def freibild(m, n):
    z = m.zahl
    if n in ('kleid1', 'kleid2', 'anzug'):
        m.dreh([(0, 0), (.15, .002), (.15, .014), (.014, .022), (.012, .60)], (.30, .30, .31), rau=.3, metall=.5, n=30)
        if n == 'anzug':
            f = (.075, .085, .12)
            for s_ in (-1, 1):
                m.zug([(s_ * .080, 0, .06, .062, .070), (s_ * .076, 0, .35, .066, .075), (s_ * .070, 0, .62, .078, .088)], f, rau=.9); m.kugel(.058, .056, .056, f, (s_ * .170, 0, 1.085), rau=.9, n=20); m.rohr([(s_ * .176, 0, 1.085), (s_ * .206, 0, .96), (s_ * .216, -.02, .79), (s_ * .210, -.04, .60)], [.052, .047, .041, .036], f, rau=.9); m.kugel(.026, .024, .040, (.50, .40, .32), (s_ * .208, -.045, .565))
            m.zug([(0, 0, .52, .170, .110), (0, 0, .72, .158, .102), (0, 0, .92, .178, .108), (0, 0, 1.08, .200, .100), (0, 0, 1.145, .175, .078), (0, 0, 1.175, .070, .060)], f, rau=.9, n=30); m.zug([(0, 0, 1.16, .058, .054), (0, 0, 1.225, .054, .052)], WEI); m.zug([(0, 0, 1.20, .046, .046), (0, 0, 1.27, .044, .044), (0, 0, 1.285, .020, .020)], (.50, .40, .32))
            m.flach([(0, .84), (.062, 1.165), (-.062, 1.165)], -.117, WEI); m.flach([(0, .87), (.017, .91), (.011, 1.13), (-.011, 1.13), (-.017, .91)], -.119, ROT); m.flach([(-.016, 1.125), (.016, 1.125), (.020, 1.158), (-.020, 1.158)], -.120, ROT)
            for s_ in (-1, 1):
                q = [(s_ * .003, .83), (s_ * .070, 1.165), (s_ * .098, 1.10), (s_ * .088, 1.03), (s_ * .104, 1.02)]; m.flach(q if s_ > 0 else q[::-1], -.121, (.050, .058, .085))
            for zz in (.79, .70):
                m.kugel(.009, .004, .009, SCHW, (.012, -.112, zz), n=10)
        else:
            f, g = (((.46, .03, .05), (.10, .02, .02)), ((.045, .13, .24), (.80, .76, .62)))[n == 'kleid2']
            w = .235 if n == 'kleid1' else .165
            falten = [(0, 0, zz, rx, ry) for zz, rx, ry in ((.42, w, .165), (.60, w * .86, .145), (.76, .125, .105), (.83, .105, .085), (.87, .106, .086), (.98, .148, .112), (1.08, .150, .092), (1.135, .165, .072), (1.155, .150, .064))]
            m.zug(falten, f, rau=.8, n=40, art='stoff'); m.zug([(0, 0, .825, .108, .088), (0, 0, .865, .109, .089)], g, n=30)
            m.zug([(0, 0, 1.14, .120, .060), (0, 0, 1.175, .055, .048), (0, 0, 1.25, .045, .044), (0, 0, 1.27, .022, .022)], (.52, .43, .35))
            for s_ in (-1, 1):
                m.kugel(.056, .062, .062, f, (s_ * .158, 0, 1.105), art='stoff'); m.rohr([(s_ * .175, 0, 1.08), (s_ * .200, -.01, .92), (s_ * .170, -.08, .78)], [.036, .030, .024], (.52, .43, .35))
            if n == 'kleid2':
                for i in range(46):
                    t, zz = math.pi * (1 + z.rand()), z.uniform(.46, 1.06); r = np.interp(zz, [q[2] for q in falten], [q[3] for q in falten]), np.interp(zz, [q[2] for q in falten], [q[4] for q in falten]); m.kugel(.008, .004, .008, (.84, .82, .74), (r[0] * math.cos(t), r[1] * math.sin(t) - .001, zz), n=8)
            m.rohr([(-.055, -.055, 1.14), (-.030, -.090, 1.07), (0, -.112, 1.035), (.030, -.090, 1.07), (.055, -.055, 1.14)], .006, MESS, metall=.5, rau=.2)
    elif n in ('rosen', 'tulpen', 'sonnen', 'topf'):
        if n == 'topf':       # Zimmerpalme im Tontopf
            m.dreh([(0, 0), (.080, .001), (.105, .16), (.115, .16), (.115, .185), (.100, .185), (.095, .16), (0, .16)], (.46, .17, .08), rau=.85)
            for i in range(26):
                t, h = i * 2.4, .20 + .30 * ((i * 7) % 11) / 11; l = .19 - .10 * (h - .2); d = np.array((math.cos(t), math.sin(t) * .8)); q = [np.array((d[0] * l * s_, d[1] * l * s_, .16 + (h - .16) * min(1, s_ * 2.2) + .07 * s_ - .10 * s_ * s_)) for s_ in np.linspace(0, 1, 7)]; b = np.array((-d[1], d[0], 0)) * .021
                v = [tuple(p + b * w_) for p, w_ in zip(q, (.10, .5, 1, 1, .8, .45, .02))] + [tuple(p - b * w_) for p, w_ in zip(q, (.10, .5, 1, 1, .8, .45, .02))]; m.netz(v, [(j, j + 1, j + 8, j + 7) for j in range(6)], [(.05, .20, .045), (.08, .28, .06), (.03, .13, .035)][i % 3], rau=.4)
            return
        m.dreh([(0, 0), (.085, .001), (.108, .21), (.116, .212), (.116, .222), (.104, .222), (.100, .19), (0, .19)], (.52, .54, .55), rau=.35, metall=.5)
        for i in range(46):
            t, r = i * 2.4, .17 * math.sqrt((i + .5) / 46); m.kugel(.045, .016, .070, (.05, .19, .045), (r * math.cos(t), r * math.sin(t), .30 + .10 * (1 - (r / .17) ** 2) + z.uniform(-.03, .03)), (z.uniform(-50, 50), z.uniform(-50, 50), t * 57), n=8, art='laub')
        k_ = {'rosen': 30, 'tulpen': 26, 'sonnen': 9}[n]
        for i in range(k_):
            t, r = i * 2.4 + .4, .165 * math.sqrt((i + .5) / k_); x, y, zz = r * math.cos(t), r * math.sin(t) - .02, .40 + .13 * (1 - (r / .165) ** 2) + z.uniform(-.012, .012); f = {'rosen': [(.62, .02, .05), (.82, .30, .38), (.86, .78, .70)][(i * 7) % 3], 'tulpen': [(.86, .56, .05), (.74, .05, .05), (.84, .40, .10)][(i * 5) % 3], 'sonnen': (.88, .55, .03)}[n]
            if n == 'rosen':
                m.kugel(.036, .036, .030, f, (x, y, zz), n=14); m.kugel(.024, .024, .026, tuple(c * .72 for c in f), (x, y - .012, zz + .010), n=12); m.kugel(.012, .012, .014, tuple(c * .5 for c in f), (x, y - .022, zz + .017), n=8)
            elif n == 'tulpen':
                for a in range(3):
                    m.kugel(.019, .017, .038, tuple(c * (1 - .12 * a) for c in f), (x + .011 * math.cos(a * 2.1 + 4), y + .010 * math.sin(a * 2.1 + 4), zz + .01), (0, 10 * math.cos(a * 2.1 + 4), 0), n=12)
            else:
                for a in range(15):
                    w_ = a * 2 * math.pi / 15; m.kugel(.012, .004, .034, f, (x + .044 * math.sin(w_), y - .03 + .004 * (a % 2), zz + .044 * math.cos(w_)), (0, w_ * 57.3, 0), n=8)
                m.kugel(.030, .012, .030, (.12, .05, .02), (x, y - .036, zz), n=16, art='kruste', rau=.9)
    else:
        w, h = FREI[n][2] - .02, FREI[n][3] - .02; rahmen = {'bild1': MESS, 'bild2': (.05, .035, .025), 'bild3': MESS}.get(n, (.86, .86, .84)); d = .045 if n.startswith('bild') else .012
        for x0, x1, z0, z1 in ((-w / 2, w / 2, 0, d), (-w / 2, w / 2, h - d, h), (-w / 2, -w / 2 + d, d, h - d), (w / 2 - d, w / 2, d, h - d)):
            m.kiste(x1 - x0, .03, z1 - z0, rahmen, ((x0 + x1) / 2, .0, z0), fase=.008, rau=.35)
        a, b, c, e = -w / 2 + d, w / 2 - d, d, h - d; P = lambda q, y, f: m.flach([(a + (b - a) * u, c + (e - c) * v) for u, v in q], y, f, rau=.6)
        P([(0, 0), (1, 0), (1, 1), (0, 1)], .004, {'bild1': (.50, .62, .70), 'bild2': (.80, .56, .30), 'bild3': (.10, .075, .05), 'plakat1': (.28, .60, .82), 'plakat2': (.40, .62, .80), 'plakat3': (.88, .50, .20)}[n])
        if n == 'bild1':       # Hügel mit Fluss
            P([(0, .55), (.2, .66), (.42, .56), (.66, .72), (1, .54), (1, 0), (0, 0)], .003, (.26, .34, .36)); P([(0, .40), (.3, .50), (.62, .38), (1, .46), (1, 0), (0, 0)], .002, (.20, .30, .09)); P([(.40, 0), (.72, 0), (.56, .22), (.63, .41), (.55, .41), (.44, .22)], .001, (.62, .70, .72)); P([(0, 0), (.36, 0), (.22, .20), (0, .28)], 0, (.10, .17, .05))
            for u in (.10, .20, .84, .92):
                P([(u - .055, .26), (u + .055, .26), (u + .03, .56), (u, .68), (u - .03, .56)], -.001, (.05, .11, .035))
        elif n == 'bild2':     # Schiffe im Abendlicht
            P([(0, 0), (1, 0), (1, .40), (0, .40)], .003, (.16, .22, .26)); P([(.68 + .07 * math.cos(t), .52 + .10 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20)[:-1]], .002, (.92, .82, .50)); P([(.60, .36), (.76, .36), (.72, .30), (.66, .24), (.62, .30)], .001, (.80, .56, .28))
            for u, g in ((.30, 1.), (.52, .55)):
                P([(u - .13 * g, .36), (u + .13 * g, .36), (u + .10 * g, .30), (u - .10 * g, .30)], 0, (.06, .04, .03)); P([(u - .10 * g, .38), (u - .005, .38), (u - .005, .38 + .44 * g)], 0, (.84, .78, .66)); P([(u + .012, .38), (u + .09 * g, .38), (u + .012, .38 + .34 * g)], 0, (.76, .68, .54))
        elif n == 'bild3':     # Bildnis
            P([(.18, 0), (.82, 0), (.78, .24), (.62, .34), (.38, .34), (.22, .24)], .003, (.10, .03, .035)); P([(.44, .30), (.56, .30), (.56, .44), (.44, .44)], .002, (.62, .42, .31)); P([(.5 + .17 * math.cos(t), .60 + .185 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)[:-1]], .0025, (.10, .045, .025)); P([(.5 + .125 * math.cos(t), .57 + .150 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)[:-1]], .001, (.74, .53, .41))
            for u in (.452, .548):
                P([(u - .018, .592), (u + .018, .592), (u, .604)], 0, (.06, .035, .03))
            P([(.468, .500), (.532, .500), (.5, .490)], 0, (.48, .14, .12)); P([(.40, .335), (.60, .335), (.5, .24)], 0, (.80, .76, .68))
        elif n == 'plakat1':   # Strand mit Palme
            P([(0, .30), (1, .30), (1, .50), (0, .50)], .003, (.02, .26, .42)); P([(0, 0), (1, 0), (1, .26), (.5, .34), (0, .30)], .002, (.82, .66, .38)); P([(.74 + .09 * math.cos(t), .80 + .065 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20)[:-1]], .002, (.95, .82, .30)); P([(.26, .16), (.33, .16), (.42, .52), (.47, .72), (.43, .73), (.36, .52)], 0, (.26, .15, .07))
            for a_ in (-160, -125, -60, -20, 20, 60, 120, 165):
                t = R(a_); q = [(.45 + .30 * s_ * math.cos(t) - v_ * math.sin(t), .73 + (.20 * s_ * math.sin(t) - .10 * s_ * s_ + v_ * math.cos(t))) for s_, v_ in ((0, 0), (.4, -.030), (1, -.02), (.5, .030))]; P(q, -.001, (.04, .22, .06))
        elif n == 'plakat2':   # Berge mit Schnee und See
            P([(0, .34), (.22, .62), (.34, .52), (.58, .86), (.80, .58), (.90, .66), (1, .54), (1, .2), (0, .2)], .003, (.20, .24, .32)); P([(.58, .86), (.475, .71), (.54, .73), (.58, .68), (.63, .73), (.685, .725)], .002, (.88, .90, .92)); P([(.22, .62), (.16, .545), (.22, .56), (.29, .56)], .002, (.88, .90, .92)); P([(0, .36), (.3, .28), (.7, .32), (1, .38), (1, 0), (0, 0)], .001, (.06, .20, .08)); P([(.12, .06), (.88, .06), (.76, .22), (.30, .24)], 0, (.10, .36, .50))
        else:                  # Stadt am Abend mit Kuppel und Brücke
            P([(.30 + .11 * math.cos(t), .66 + .08 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20)[:-1]], .003, (.96, .86, .52)); P([(0, .30), (0, .46), (.12, .46), (.12, .54), (.24, .54), (.24, .44), (.44, .44), (.44, .56), (.50, .68), (.555, .74), (.56, .84), (.57, .74), (.625, .68), (.68, .56), (.68, .46), (.84, .46), (.84, .60), (.88, .70), (.92, .60), (.92, .44), (1, .44), (1, .30)], .002, (.22, .07, .12)); P([(0, 0), (1, 0), (1, .30), (0, .30)], .001, (.12, .16, .30))
            P([(0, .27), (1, .27), (1, .33), (0, .33)], 0, (.10, .035, .06))
            for u in (.16, .5, .84):
                P([(u - .03, .10), (u + .03, .10), (u + .03, .28), (u - .03, .28)], 0, (.10, .035, .06))


def licht(sc, ort, ziel, kraft, groesse, farbe=(1, .97, .92)):
    from mathutils import Vector
    l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = kraft, groesse, farbe; o = bpy.data.objects.new('l', l); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)


def ablichten(sc, pfad, bx, by, proben, welt, durchsichtig):
    p = bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX', 'CUDA'):
        try:
            p.compute_device_type = typ; p.get_devices()
            for d in p.devices:
                d.use = d.type == typ
            if any(d.use for d in p.devices):
                sc.cycles.device = 'GPU'; break
        except TypeError:
            pass
    sc.render.engine = 'CYCLES'; sc.cycles.samples = proben; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = bx, by; sc.render.film_transparent = durchsichtig; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (*welt, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)


def warenbogen():
    m = Modell(); M4 = m.M
    for n in REGALE:
        x0, z0, w, h = ZELLE[n]; m.lage = M4.Translation((x0 + w / 2, 0, z0 + .006)) @ M4.Rotation(R(7), 4, 'X'); regalbild(m, n)
        for s_ in (-1, 1):
            m.lage = M4.Identity(4); m.kiste(.028, .36, .42, (.60, .57, .50), (x0 + w / 2 + s_ * .465, .14, z0 - .02), fase=0)   # Wange zwischen zwei Fächern
    for n in FREI:
        x0, z0, w, h = ZELLE[n]; m.lage = M4.Translation((x0 + w / 2, .1, z0 + .01)); freibild(m, n)
    sc = m.sc; g = WB_M / 2; licht(sc, (g - 1.8, -6.5, WB_M + 3.), (g, 0, g * .8), 730, 2.8); licht(sc, (g + 3.2, -4.6, g + .6), (g, 0, g * .8), 190, 3., (.95, .97, 1))
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); k.data.type = 'ORTHO'; k.data.ortho_scale = WB_M; k.location = (g, -12, g); k.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(k); sc.camera = k
    ablichten(sc, WARENBILD, 2048, 2048, 112, (.62, .61, .59), True)


def raumbild(n):
    """Blick durch die Scheibe in einen fünf Meter tiefen Raum, aus drei Metern Abstand vor dem Schaufenster"""
    m = Modell(); sc, z = m.sc, m.zahl; H_, T_, B_ = 3.0, 4.6, 2.1
    wand, boden = {'raum_l': ((.74, .71, .64), (.34, .21, .12)), 'raum_g': ((.40, .16, .09), (.16, .085, .045)), 'raum_s': ((.78, .77, .74), (.46, .45, .43))}[n]
    m.kiste(2 * B_, T_, .1, tuple(c * .4 for c in boden) if n != 'raum_s' else boden, (0, T_ / 2, -.102), fase=0)
    for i in range(0 if n == 'raum_s' else 20):        # Dielen, jede in eigenem Ton, versetzt gestoßen
        for j in range(-1, 3):
            g = z.uniform(.78, 1.18); m.kiste(.206, 1.594, .1, tuple(c * g for c in boden), (-B_ + .105 + i * .21, .8 + j * 1.6 + (i * .61) % 1.6, -.1), fase=0, rau=.4)
    m.kiste(2 * B_, .1, H_, wand, (0, T_ + .05, 0), fase=0); m.kiste(2 * B_, T_, .1, (.82, .81, .78), (0, T_ / 2, H_), fase=0)
    for s_ in (-1, 1):
        m.kiste(.1, T_, H_, wand, (s_ * (B_ + .05), T_ / 2, 0), fase=0); m.kiste(.03, T_, .10, (.70, .68, .62) if n != 'raum_g' else (.12, .06, .03), (s_ * (B_ - .015), T_ / 2, 0), fase=0)
    lampe = lambda x, y, h, f=(.95, .86, .66), r=.13: (m.rohr([(x, y, H_), (x, y, h + r)], .008, SCHW), m.kugel(r, r, r * .92, f, (x, y, h), n=20))
    def stuhl(x, y, d, f):
        m.dreh([(0, .44), (.19, .445), (.19, .47), (0, .472)], f, (x, y, 0), rau=.4)
        for a in range(4):
            t = a * math.pi / 2 + .78 + R(d); m.rohr([(x + .16 * math.cos(t), y + .16 * math.sin(t), .45), (x + .20 * math.cos(t), y + .20 * math.sin(t), 0)], .013, f)
        c_, s_ = math.cos(R(d)), math.sin(R(d)); q = [(-.17, .15, .46), (-.18, .19, .80), (-.10, .20, .92), (.10, .20, .92), (.18, .19, .80), (.17, .15, .46)]; m.rohr([(x + a * c_ - b * s_, y + a * s_ + b * c_, h) for a, b, h in q], .013, f); q = [(-.10, .17, .47), (-.09, .20, .74), (0, .20, .82), (.09, .20, .74), (.10, .17, .47)]; m.rohr([(x + a * c_ - b * s_, y + a * s_ + b * c_, h) for a, b, h in q], .010, f)
    def tisch(x, y, f=(.30, .15, .07)):
        m.dreh([(0, .72), (.33, .725), (.33, .75), (0, .752)], f, (x, y, 0), rau=.3, n=34); m.dreh([(.22, 0), (.20, .02), (.03, .05), (.028, .72)], SCHW, (x, y, 0)); m.dreh([(0, .755), (.055, .762), (.058, .766)], WEI, (x + .1, y - .1, 0)); m.dreh([(.018, .76), (.040, .80), (.040, .815)], WEI, (x + .1, y - .1, 0)); m.dreh([(0, .752), (.03, .754), (.035, .85), (.03, .86)], (.55, .62, .62), (x - .1, y, 0), rau=.1); m.kugel(.05, .05, .04, (.70, .08, .10), (x - .1, y, .90))
    def bild(x, zz, w, h, f, rahmen=MESS):
        m.kiste(w, .03, h, rahmen, (x, T_ - .02, zz)); m.kiste(w - .08, .034, h - .08, f, (x, T_ - .022, zz + .04)); m.flach([(-w * .4, h * .12), (w * .4, h * .12), (w * .4, h * .36), (w * .1, h * .52), (-w * .15, h * .34), (-w * .4, h * .46)], T_ - .042, tuple(c * .45 for c in f), (x, 0, zz))
    if n == 'raum_g':        # Gastraum: Theke, beleuchtetes Flaschenregal, Tische, Kugellampen
        m.kiste(2.6, .55, 1.08, (.20, .09, .04), (.35, 3.6, 0), art='holz'); m.kiste(2.7, .65, .05, (.30, .15, .07), (.35, 3.6, 1.08), rau=.2)
        for i in range(5):
            m.kiste(.44, .02, .72, (.26, .12, .055), (-.70 + i * .52, 3.32, .16), art='holz')
        for zz in (1.35, 1.75, 2.15):
            m.kiste(2.3, .22, .03, (.36, .20, .10), (.35, T_ - .13, zz)); m.lage = m.M.Translation((0, 0, zz + .03))
            for i in range(17):
                flasche(m, -.72 + i * .134, T_ - .13, [(.02, .06, .02), (.40, .18, .03), (.30, .34, .12), (.07, .01, .015)][(i * 3 + int(zz * 10)) % 4], (.78, .72, .56), [ROT, MESS, SCHW][i % 3], .95) if zz < 2.1 or i % 4 else None
            m.lage = m.M.Identity(4)
        m.kiste(2.3, .01, 1.2, (.95, .72, .40), (.35, T_ - .005, 1.32)); m.dreh([(.10, 1.13), (.14, 1.20), (.13, 1.50), (.05, 1.56), (0, 1.60)], (.62, .62, .60), (1.15, 3.6, 0), metall=.6, rau=.25)
        for x, y in ((-1.15, 1.25), (.95, 1.55), (-1.2, 2.9)):
            tisch(x, y); stuhl(x - .52, y + .1, 80, (.13, .06, .03)); stuhl(x + .50, y + .15, -75, (.13, .06, .03))
        bild(-1.55, 1.35, .60, .75, (.60, .58, .44))
        for x, y in ((-1.1, 1.3), (.95, 1.6), (-.4, 3.4), (.4, 3.4), (1.2, 3.4)):
            lampe(x, y, 2.05)
    elif n == 'raum_s':      # Salon: drei Spiegel mit Leuchten, Sessel, Ablage mit Flaschen
        for x in (-1.25, 0, 1.25):
            m.kiste(.80, .04, 1.40, MESS, (x, T_ - .02, .95), metall=.4, rau=.25); m.kiste(.72, .05, 1.32, (.34, .40, .43), (x, T_ - .025, .99), rau=.12); m.kiste(1.0, .32, .05, (.80, .79, .76), (x, T_ - .18, .80))
            for i in range(4):
                m.dreh([(0, 0), (.028, .001), (.028, .13), (.012, .15), (.012, .18), (0, .181)], [(.75, .30, .34), WEI, (.10, .32, .34), (.72, .55, .20)][i], (x - .32 + i * .075, T_ - .16, .85), rau=.3)
            m.kiste(.52, .50, .13, (.07, .07, .075), (x, 3.25, .46), fase=.05, rau=.35); m.kiste(.50, .13, .52, (.07, .07, .075), (x, 2.98, .56), (-8, 0, 0), fase=.05, rau=.35); m.dreh([(.26, 0), (.24, .02), (.035, .04), (.035, .46)], (.70, .70, .72), (x, 3.25, 0), metall=.7, rau=.2)
            for s_ in (-1, 1):
                m.kiste(.07, .42, .06, (.07, .07, .075), (x + s_ * .28, 3.22, .68), fase=.02); lampe(x + s_ * .52, T_ - .18, 1.95, r=.07)
        m.kiste(1.0, .5, 1.02, (.80, .78, .74), (-1.45, 1.5, 0)); m.dreh([(0, 0), (.05, .002), (.035, .12), (.055, .22)], (.20, .40, .42), (-1.3, 1.5, 1.02), rau=.1)
    else:                    # Laden ohne bestimmte Ware: Tresen mit Kasse, Wandschrank mit Türen, Spiegel, Durchgang, Pflanze
        m.kiste(1.5, .55, .95, (.46, .28, .14), (-.95, 3.1, 0), art='holz'); m.kiste(1.6, .65, .05, (.76, .74, .68), (-.95, 3.1, .95)); m.kiste(.34, .32, .16, (.10, .10, .11), (-1.25, 3.1, 1.0)); m.kiste(.30, .03, .22, (.12, .13, .14), (-1.25, 3.18, 1.16), (-14, 0, 0))
        m.kiste(1.9, .42, 2.35, (.62, .60, .54), (-.85, T_ - .21, 0))
        for i in range(4):
            m.kiste(.43, .02, 1.05, (.70, .68, .62), (-1.565 + i * .475, T_ - .43, .06), fase=.008); m.kiste(.43, .02, 1.10, (.70, .68, .62), (-1.565 + i * .475, T_ - .43, 1.18), fase=.008); m.kugel(.016, .016, .016, MESS, (-1.565 + i * .475 + (.17 if i % 2 == 0 else -.17), T_ - .46, .85), n=8)
        m.kiste(.92, .04, 2.12, (.80, .78, .72), (.95, T_ - .02, 0)); m.kiste(.76, .05, 2.04, (.12, .10, .085), (.95, T_ - .025, 0)); m.kiste(.70, .04, 1.55, MESS, (B_ - .03, 2.6, .5), (0, 0, 90), metall=.4, rau=.25); m.kiste(.62, .05, 1.47, (.60, .67, .70), (B_ - .035, 2.6, .54), (0, 0, 90), rau=.12)
        m.dreh([(0, 0), (.14, .002), (.19, .34), (.16, .34)], (.70, .68, .62), (1.62, 3.9, 0))
        for i in range(30):
            t = i * 2.4; m.kugel(.045, .012, .17, (.05, .19, .05), (1.62 + .20 * math.cos(t) * (i % 5) / 4, 3.9 + .20 * math.sin(t) * (i % 5) / 4, .62 + .5 * (i % 7) / 7), (30 * math.sin(t), 35 * math.cos(t), 0), n=8, art='laub')
        for x in (-1.3, -.6, .8):
            lampe(x, 2.4, 2.25)
        for x in (-.55, .55):       # zwei leere Tische mit Tuch, auf denen je eine Vase steht
            m.kiste(.80, .55, .74, (.74, .71, .64), (x * 1.6, 1.35, 0), fase=.02); m.dreh([(0, .74), (.05, .742), (.075, .86), (.03, .97), (.042, 1.0)], (.12, .30, .34) if x < 0 else (.62, .28, .12), (x * 1.6, 1.35, 0), rau=.15)
    for y in (1.0, 2.6, 4.0):
        licht(sc, (0, y, H_ - .02), (0, y, 0), {'raum_l': 40, 'raum_g': 58, 'raum_s': 24}[n], 1.5, (1, .90, .74) if n == 'raum_g' else (1, .96, .90))
    licht(sc, (0, -1.4, 2.4), (0, 3, 1.0), 32, 2.)
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); k.data.sensor_width = 36; k.data.sensor_fit = 'VERTICAL'; k.data.sensor_height = 36; k.data.lens = 36 * 3.0 / RH; k.location = (0, -3.0, 1.62); k.rotation_euler = (math.pi / 2, 0, 0); k.data.shift_y = (RH / 2 - 1.62) / RH; sc.collection.objects.link(k); sc.camera = k
    ablichten(sc, RAUMBILD[n], int(720 * RB / RH), 720, 112, (.42, .42, .42), False)


def umriss(alpha, n, reihen=15):
    """Umriss eines freigestellten Stücks als Vieleck in Anteilen seines Felds: je Höhe die äußersten deckenden Punkte"""
    x0, z0, w, h = ZELLE[n]; N = alpha.shape[0]; f = N / WB_M; a = alpha[int(z0 * f):int((z0 + h) * f), int(x0 * f):int((x0 + w) * f)] > .5
    ys = np.nonzero(a.any(1))[0]; lo, hi = ys[0], ys[-1]; li, re = [], []
    for y in np.linspace(lo, hi, reihen):
        q = np.nonzero(a[int(round(y))])[0]
        if len(q):
            li.append((q[0] / a.shape[1], y / a.shape[0])); re.append((q[-1] / a.shape[1], y / a.shape[0]))
    return re + li[::-1]


if not REGELN:
    if os.environ.get('RAMPE_WAREN') or not all(os.path.exists(p) for p in (WARENBILD, *RAUMBILD.values())):
        warenbogen()
        for n_ in RAEUME:
            raumbild(n_)
        im_ = lade(WARENBILD); d_ = (im_[:, :, 3] > .5).astype(np.float32); f_ = im_.copy()                           # Farbe über den Rand der freigestellten Stücke hinaus fortsetzen
        f_[:, :, :3] = rampe.saum(im_[:, :, :3].copy(), d_, 24); f_[:, :, 3] = 1; np.save(os.path.join(NEBEN, 'waren_umriss.npy'), d_[::2, ::2].astype(np.uint8)); schreibe(WARENBILD.replace('.png', '_voll.png'), f_[:, :, :3])
        if os.environ.get('RAMPE_WAREN'):
            sys.exit(0)


K = Bausatz(NAME, a[0], a[1], flach=1536)
_objekt_grund = K._objekt


def _objekt(b, versatz):
    """Wie im Grundgerüst, trennt aber Ecken, an denen sich zwei Flächen nur in einem Punkt berühren: sonst mittelt der Renderer dort ihre Normalen, und das Foto verzieht sich auf der ganzen Fläche zu dunklen Schlieren"""
    ob = _objekt_grund(b, versatz)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for v in list(bm.verts):
        offen_ = [e for e in v.link_edges if len(e.link_faces) == 1]
        if len(offen_) > 2:
            bmesh.utils.vert_separate(v, offen_)
    bm.to_mesh(ob.data); bm.free()
    return ob


K._objekt = _objekt
K.quellen['NotoSans'] = {'id': 'NotoSans', 'quelle': 'https://github.com/notofonts/hebrew', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
BILD = [bpy.data.images.load(pf) for pf in SCHRIFT] if not REGELN else []

# ---------- Materialien ----------
RUSS = (.085, .078, .068)   # Stadtruß: sitzt in allen Ritzen und unter allen Gesimsen
# tint 'halb': nimmt die Hausfarbe nur zu knapp der Hälfte an, Stuck ist fast immer eine Spur heller als die Wand (siehe netz() und backe_verbunden())
HALB = .42
for n_, d_ in (('stuck', .82), ('stuck_g', .5)):
    K.foto(n_, 'Plaster001', 2.0, tint='halb', hell=.86, farbe=(1., .985, .95), schmutz=.45, var=.06, streifen=.4, relief=.35, kante=.007, dreck=RUSS, dichte=d_)
K.foto('weissp', 'Plaster001', 2.0, hell=.80, farbe=(1., .98, .93), schmutz=.45, var=.06, streifen=.4, relief=.35, kante=.007, dreck=RUSS, dichte=.78)          # weiß gestrichene Gewände des Barock
for n_, d_ in (('putzw', .5), ('putzw_g', .32)):
    K.foto(n_, 'plastered_wall', 2.0, tint='wand', hell=.98, schmutz=.3, var=.05, streifen=.15, relief=.4, kante=.006, dreck=RUSS, dichte=d_)              # Putz in der Hausfarbe: Laibungen, Erker, Giebel
K.foto('sandst', 'sandstone_blocks_08', 3.0, hell=.56, farbe=(1., .93, .79), schmutz=.7, var=.1, streifen=.45, relief=.5, kante=.008, dreck=RUSS, dichte=.72)   # Sandstein der Portale und Lauben
for n_, d_ in (('granit', .7), ('granit_s', 1.15)):
    K.foto(n_, 'Granite002B', 1.0, hell=.36, farbe=(1., .98, .94), schmutz=.4, var=.08, streifen=.3, moos=.05, relief=.3, kante=.0025, dreck=RUSS, rau_fest=.7, dichte=d_)
KL_D, KL_DB = ('brick_wall_10', 1.85), (.122, .086, .066)     # dunkler Klinker: Foto und Zielfarbe (linear), dieselbe wie im Wandbild klinker_d
K.foto('klinker', KL_D[0], KL_D[1], hell=1., farbe=KL_DB, schmutz=.35, var=.08, streifen=.2, relief=.9, kante=.004, dreck=(.03, .025, .022), dichte=.95)
K.foto('klinker_g', KL_D[0], KL_D[1], hell=1., farbe=KL_DB, schmutz=.35, var=.08, streifen=.2, relief=.9, kante=0, dreck=(.03, .025, .022), dichte=.75)
K.foto('kaminz', 'Bricks101', 2.0, hell=1., farbe=(.30, .17, .11), schmutz=.8, var=.14, streifen=.5, relief=.9, kante=.006, dreck=(.05, .045, .04), dichte=.26)
K.foto('kupfer', 'Metal061C', 2.4, hell=1., farbe=(.185, .315, .255), schmutz=.5, var=.16, streifen=.5, relief=.2, kante=.004, rau_fest=.62, dreck=(.06, .07, .06), dichte=.42)
K.foto('zink', 'Metal061C', 2.6, hell=.30, farbe=(.94, 1.0, 1.08), schmutz=.5, var=.1, streifen=.35, relief=.25, kante=.004, rau_fest=.45, dreck=(.10, .10, .10), dichte=.36)
K.foto('platte', 'stone_tile_wall', 4.0, tint='wand', hell=.88, schmutz=.18, var=.05, streifen=.12, relief=.6, kante=.004, dreck=RUSS, dichte=.5)                  # Natursteinplatten der Neubauten in der Hausfarbe
K.foto('platte_e', 'stone_tile_wall', 4.0, tint='halb', hell=.84, schmutz=.18, var=.05, streifen=.12, relief=.6, kante=.004, dreck=RUSS, dichte=.5)                # dieselben Platten im Erdgeschoss: nur halb in der Hausfarbe, sonst wird der Stein grün oder gelb
K.foto('beton', 'Concrete034', 2.2, hoehe=1.1, hell=.44, schmutz=.6, var=.1, streifen=.5, relief=.4, kante=.006, dichte=.45)
K.lack('weiss', 'PaintedWood009C', 1.1, tint=None, hell=.80, schmutz=.4, abrieb=.12, dichte=.7)
K.lack('lack', 'PaintedWood009C', 1.1, hell=.62, schmutz=.45, abrieb=.25, dichte=.7)             # Ladenfronten und Türen in der Akzentfarbe
K.lack('lamelle', 'painted_metal_shutter', 2.0, tint=None, hell=.40, schmutz=.5, abrieb=.0, dichte=.32)   # Rolltor der Tiefgarage
K.farbton('anthrazit', (.040, .043, .047), rau=.38, schmutz=.25, var=.06, dichte=.5)             # Aluminiumrahmen der Neubauten
K.farbton('alu', (.50, .51, .52), rau=.34, schmutz=.4, var=.06, dichte=.5)
K.farbton('pvc', (.80, .80, .78), rau=.36, schmutz=.35, var=.03, dichte=.55)
K.farbton('tafelw', (.80, .80, .77), rau=.34, schmutz=.3, var=.03, dichte=.5)
K.glas('glas', vorhang=0); K.glas('glas_n', vorhang=.14, farbe=(.030, .038, .046)); K.glas('glas_v', vorhang=.5, farbe=(.034, .040, .046)); K.glas('gelglas', vorhang=0, farbe=(.13, .17, .165))
K.eisen('eisen', rost=.07); K.mats['eisen']['dichte'] = .5
K.farbton('gold', (.48, .31, .09), rau=.42, schmutz=.3, var=.08, dichte=.5)
K.farbton('ton', (.42, .17, .09), rau=.85, schmutz=.8, var=.22, dichte=.35)
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
K.farbton('store', (.80, .78, .72), rau=.9, schmutz=.25, var=.08, dichte=.35)
K.farbton('markise', (.70, .66, .58), rau=.9, tint='akzent', schmutz=.45, var=.12, dichte=.5)
K.farbton('markise_u', (.10, .09, .08), rau=.95, schmutz=.2, var=.1, dichte=.16)


def streifentuch(name, f1, f2, breite=.16):
    """Markisentuch mit Blockstreifen"""
    k = K._neu(name, None, .5)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breite * 2)), .5)), .245, .255, 0, 1)
    c, r, nrm = K._altern(k, k.mix(s, f1, f2), .9, .4, .1, .2, 0, RUSS, .003, 0, None)
    k.fertig(c, r, nrm)


def blumen(name):
    """Geranien: dunkles Laub, darin rote und rosa Büschel"""
    k = K._neu(name, None, .9)
    bl = k.spanne(k.plus(k.rauschen(21, 2, .6, versatz=3.3), k.mal(k.rauschen(47, 2, versatz=8.8), .22)), .64, .69, 0, 1)
    laub = k.mix(k.spanne(k.rauschen(24, 3, versatz=7.1), .3, .7), (.02, .075, .012), (.09, .24, .04))
    rot = k.mix(k.spanne(k.rauschen(1.6, 2, versatz=1.9), .47, .53), (.78, .02, .025), (.86, .17, .34))
    k.fertig(k.mix(bl, laub, rot), .7, k.relief(k.rauschen(26, 3, versatz=5.5), 1., .035))


def gardine(name):
    """Tüllgardine hinter der Scheibe: halb durchsichtig, feine senkrechte Falten"""
    k = K._neu(name, None, .4)
    falten = k.spanne(k.rauschen(12, 2, sx=1, sy=.04, versatz=3.1), .3, .7, .6, 1.)
    k.fertig(k.farbmal((.44, .43, .40), k.vek(falten, falten, falten)), .35, None, glas=.5)


def tuerlack(name, felder, hell=.60, tint='akzent'):
    """Gestrichene Tür mit erhabenen Feldern: die Felder sind gerechnet, das Blatt bleibt eine Fläche"""
    k = K._neu(name, tint, .9)
    c = k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C')))
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.05, -.015, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .005)), .0, .012, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .42)] * 3))
    c, r, nrm = K._altern(k, c, .32, .45, .06, .15, 0, RUSS, .003, .25, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .012), k.mal(rille, -.008)), 1., 1., nrm))


def tafel(name, bild, x0, y0, w, h, tint='halb', tiefe=.034, hell=.86, dichte=1.2):
    """Stuckfeld mit Ranke oder Palmette: Höhenbild als Relief, dazu Schmutz in den Tiefen. x0, y0, w, h: Feld auf dem Teil"""
    k = K._neu(name, tint, dichte)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    if not REGELN:
        t.image = bpy.data.images.load(os.path.join(NEBEN, bild + '.png'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), 0.))
    z = k.grau(t.outputs[0])
    c = k.farbmal(k.bild(K._tex('Plaster001', 'color'), 2.0), tuple(float(hell * f / max(x, .02)) for x, f in zip(K._mittel('Plaster001'), (1., .985, .95))))
    c = k.farbmal(c, k.mix(k.spanne(z, .0, .55, 0, 1, weich=True), (.76, .74, .70), (1.06, 1.06, 1.06)))
    c, r, nrm = K._altern(k, c, .85, .45, .06, .3, 0, RUSS, .005, 0, None)
    k.fertig(c, r, k.relief(z, 1., tiefe, nrm))


def schild(name, zeile, x0, y0, w, h, grund, schrift, glanz=.4):
    """Schild mit einem Wort aus dem Schriftbogen. zeile: Nummer des Worts über beide Bögen; x0, y0, w, h: Feld der Schrift auf dem Teil (8:1)"""
    k = K._neu(name, None, 1.5)
    u = k.math('DIVIDE', k.math('SUBTRACT', k.x, x0), w)
    v = k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    if BILD:
        t.image = BILD[zeile // 8]
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile % 8), 8), 0.))
    m = k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))
    c = k.mix(m, grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .86, 1.05)] * 3))
    c, r, nrm = K._altern(k, c, glanz, .4, .05, .2, 0, RUSS, .003, 0, None)
    k.fertig(c, r, nrm)


streifentuch('markise_s', (.030, .115, .060), (.80, .77, .68)); blumen('blumen'); gardine('gardine')
# Felder der Türblätter: je Flügel (gespiegelt)
tuerlack('tor', [(min(s * .11, s * .87), y0, max(s * .11, s * .87), y1) for s in (-1, 1) for y0, y1 in ((.24, .92), (1.10, 2.20), (2.36, 2.72))])
tuerlack('tuer', [(min(s * .06, s * .60), y0, max(s * .06, s * .60), y1) for s in (-1, 1) for y0, y1 in ((.26, .92), (1.08, 2.26))])
tuerlack('tuer_g', [(min(s * .06, s * .56), .26, max(s * .06, s * .56), .86) for s in (-1, 1)])                 # Tür mit Glas im oberen Teil
tafel('ranke_b', 'ranke', -.42, .25, .84, .42)                      # Brüstungsfeld unter dem Fenster
tafel('palm_g', 'palmette', -.56, 3.39, 1.12, .31, tiefe=.05)                   # Giebelfeld
tafel('ranke_f', 'ranke', -.40, 3.09, .80, .20, tiefe=.024)          # Fries unter der Verdachung
tafel('palm_w', 'palmette', -.36, 2.98, .72, .36, tint=None, hell=.80)   # weißer Aufsatz des Barockfensters
tafel('ranke_p', 'ranke', -.52, 3.46, 1.04, .34, tint=None, hell=.62)     # Giebelfeld des Steinportals

GOLD, HELLW, NACHT = (.80, .62, .22), (.82, .79, .70), (.022, .022, .024)

# ---------- Läden: Raum, Ware und Schilder ----------
K.farbton('torblech', (.36, .37, .38), rau=.45, schmutz=.3, var=.03, dichte=.42)     # Garagentor
K.farbton('putzw_a', (.98, .98, .98), rau=.88, tint='wand', schmutz=.03, var=.02, dichte=.40)      # Wand über den Lauben: so hell und sauber wie das Wandbild, in das sie übergeht
K.foto('keil', 'plastered_wall', 2.0, tint='wand', hell=.86, schmutz=.3, var=.05, streifen=.15, relief=.3, kante=.004, dreck=RUSS, dichte=.55)      # Keilsteine wie die Quader der Wand
K.foto('keil_f', 'plastered_wall', 2.0, tint='wand', hell=.42, schmutz=.3, var=.05, streifen=0, relief=.2, kante=0, dreck=RUSS, dichte=.2)          # ihre Fugen
K.foto('eiche', 'Wood051', 1.2, hell=.22, farbe=(1.12, .92, .70), schmutz=.35, var=.10, streifen=.2, relief=.5, kante=.004, rau_fest=.42, dichte=.8)
K.foto('terrazzo', 'Granite002B', .8, hell=.52, farbe=(1.04, .99, .92), schmutz=.35, var=.05, streifen=.2, relief=.2, kante=.004, rau_fest=.5, dichte=.6)
K.farbton('innen', (.66, .61, .52), rau=.85, schmutz=.12, var=.03, dichte=.22)
K.farbton('brett', (.045, .042, .040), rau=.4, schmutz=.1, var=.02, dichte=.12)                                                                    # Schildgrund der Vorlage; die Farbe der Sorte kommt aus den Farbfeldern


def glasbausteine(name, mass=.19):
    k = K._neu(name, None, .6); u, v = (k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', c, mass)), .5)) for c in (k.x, k.y)); m = k.math('MAXIMUM', u, v)
    welle = k.rauschen(9, 2, versatz=2.2); c = k.mix(k.spanne(m, .42, .46), k.mix(welle, (.16, .22, .21), (.40, .47, .44)), (.50, .49, .46)); k.fertig(c, .16, k.relief(k.spanne(m, .30, .47, 1, 0, weich=True), 1., .012), glas=.35)


def karten(name, eintraege, dichte, glas=.10, datei=None):
    """Bild aus Feldern des Warenbogens (oder einem Raumbild): eintraege = [((x, y, w, h) im Bogen in Metern, (x0, y0, x1, y1) auf dem Teil)]; außerhalb gilt der erste Eintrag"""
    k = K._neu(name, None, dichte); uv = None
    for (cx, cy, cw, ch), (x0, y0, x1, y1) in eintraege:
        q = k.vek(k.plus(k.mal(k.math('SUBTRACT', k.x, x0), cw / (x1 - x0) / WB_M), cx / WB_M), k.plus(k.mal(k.math('SUBTRACT', k.y, y0), ch / (y1 - y0) / WB_M), cy / WB_M), 0.)
        if uv is None:
            uv = q; continue
        drin = k.mal(k.mal(k.math('GREATER_THAN', k.x, x0), k.math('LESS_THAN', k.x, x1)), k.mal(k.math('GREATER_THAN', k.y, y0), k.math('LESS_THAN', k.y, y1))); uv = k.mix(drin, uv, q)
    t = k.n('ShaderNodeTexImage', extension='EXTEND')
    if not REGELN:
        t.image = bpy.data.images.load(datei or WARENBILD.replace('.png', '_voll.png'), check_existing=True)
    k.setze(t.inputs[0], uv); k.fertig(t.outputs[0], .5, None, glas=glas)


RKB, RKH = 2.62, 3.10                      # so breit und hoch liegt das Raumbild hinter jedem Laden
glasbausteine('glasstein')
karten('raum', [((0, 0, WB_M, WB_M), (-RKB / 2, 0, RKB / 2, RKH))], .10, .12, RAUMBILD['raum_l']); karten('raum_w', [((0, 0, WB_M, WB_M), (-RKB / 2, 0, RKB / 2, RKH))], .10, .12, RAUMBILD['raum_g'])     # raum_w: Gastraum hinter den Rundbögen, nur fürs Fernbild von Belang
# Ware der Vorlagen, nur im flachen Fernbild zu sehen: Reihen von unten nach oben
# Das Fernbild teilen sich alle Sorten einer Vorlage: nur eine niedrige Reihe, die zu keiner falsch ist (bunte Dosen, Brot im Gastraum), keine Bücher im Blumenladen
FERNWARE = {'eg_laden_a': [['dosen1']], 'eg_laden_b': [['dosen1']], 'eg_laden_c': [['brot2']], 'eg_laden_s': [['antik1', 'dosen1']], 'eg_schau': [['antik1', 'papier1']], 'eg_nladen': [['papier1', 'dosen1']], 'eg_kladen': [['dosen1']]}
FERNPLATZ = {'eg_laden_a': (-1.03, .24, .66), 'eg_laden_b': (-1.16, .17, .17), 'eg_laden_c': (-.27, 1.08, .62), 'eg_laden_s': (-.25, 1.12, .52), 'eg_schau': (-.94, .94, .96), 'eg_nladen': (-1.24, .22, .12), 'eg_kladen': (-1.15, .20, .56)}
for vn, reihen_ in FERNWARE.items():
    x0_, x1_, y0_ = FERNPLATZ[vn]; karten('fern_' + vn, [(ZELLE[n_], (x0_ + (x1_ - x0_) * i / len(re_), y0_ + j * .38, x0_ + (x1_ - x0_) * (i + 1) / len(re_), y0_ + (j + 1) * .38)) for j, re_ in enumerate(reihen_) for i, n_ in enumerate(re_)], .05)
for n_ in RAEUME:
    karten('k_' + n_, [((0, 0, WB_M, WB_M), (RAEUME.index(n_) * 2.8, 9., RAEUME.index(n_) * 2.8 + RB, 9. + RH))], 1.4, .10, RAUMBILD[n_])
karten('ware', [((0, 0, WB_M, WB_M), (-6., 4., -6. + WB_M, 4. + WB_M))], 3.5)


# ---------- Bauhilfen ----------
def RE(b, x0, y0, x1, y1, z, mat):
    """Rechteck in der Ebene z, schaut nach vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def marke(b, h, mat='stuck'):
    """Winzige Stücke am Fuß und unter der Decke: damit reicht der Kasten des Teils genau über das ganze Geschoss (so dehnt die Seite ein rahmen-Teil richtig)"""
    RE(b, -.02, 0, .02, .02, -.03, mat); RE(b, -.02, h - .02, .02, h, -.03, mat)   # hinter der Wand: davor sähe man sie als dunkle Punkte


def flanke(b, bf, y0, y1, z, mat, z0=0):
    """Außenseiten vorstehender Pfeiler an den Feldgrenzen: am Hausende schließt kein Nachbarfeld an, dort sähe man sonst durch einen Spalt ins Leere"""
    for s in (-1, 1):
        S2(b, s, [(bf / 2, y0, z), (bf / 2, y0, z0), (bf / 2, y1, z0), (bf / 2, y1, z)], mat)


def offen(L):
    """Umriss einer Öffnung ohne die Unterkante: für Gewände, die auf der Bank stehen"""
    return L[1:] + L[:1]


def S2(b, s, pkt, mat):
    """Fläche, für s = 1 von außen gesehen gegen den Uhrzeigersinn beschrieben; für s = -1 in x gespiegelt"""
    b.flaeche(pkt if s > 0 else [(-x, y, z) for x, y, z in pkt][::-1], mat)


def kasten(b, s, x0, x1, y0, y1, z0, z1, mat, ohne=''):
    """Quader rechts der Mitte (s = 1) oder gespiegelt links davon"""
    if s > 0:
        b.quader(x0, y0, z0, x1, y1, z1, mat, ohne=ohne)
    else:
        b.quader(-x1, y0, z0, -x0, y1, z1, mat, ohne=ohne.translate(str.maketrans('lr', 'rl')))


def vstab(b, p, q, w, z, mat='eisen'):
    """Eisenstab als Keil aus zwei Flächen von p nach q in der Ebene z: von vorn und von beiden Seiten voll, hinten offen; eine Insel im Atlas"""
    (x0, y0), (x1, y1) = p, q
    l = math.hypot(x1 - x0, y1 - y0); ex, ey = (x1 - x0) / l, (y1 - y0) / l; nx, ny = ey * w / 2, -ex * w / 2
    o, s, h = b._insel(), math.hypot(w / 2, w / 2), w / 2
    b.viereck((x0 - nx, y0 - ny, z), (x0, y0, z + h), (x1, y1, z + h), (x1 - nx, y1 - ny, z), mat, [(o, 0), (o + s, 0), (o + s, l), (o, l)])
    b.viereck((x0, y0, z + h), (x0 + nx, y0 + ny, z), (x1 + nx, y1 + ny, z), (x1, y1, z + h), mat, [(o + s, 0), (o + 2 * s, 0), (o + 2 * s, l), (o + s, l)])


def stange(b, p, q, d, mat, n=3):
    """Dünner Stab zwischen zwei beliebigen Punkten, Mantel in einem Stück abgewickelt"""
    p, q = np.array(p, float), np.array(q, float)
    L = float(np.linalg.norm(q - p)); ax = (q - p) / L
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    o, w = b._insel(), d * math.sin(math.pi / n)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, L), (o + i * w, L)])


def konsole(b, x, w, pz, mat='stuck'):
    """Konsole mit dem Seitenumriss pz = [(z, y), ...]: von der Wand oben nach vorn und unten herum zurück zur Wand; w breit um x"""
    b.flaeche([(x - w / 2, y, z) for z, y in pz][::-1], mat)
    b.flaeche([(x + w / 2, y, z) for z, y in pz], mat)
    o, t = b._insel(), 0.
    for (za, ya), (zb, yb) in zip(pz[1:], pz[2:]):
        l = math.hypot(zb - za, yb - ya)
        b.viereck((x - w / 2, yb, zb), (x + w / 2, yb, zb), (x + w / 2, ya, za), (x - w / 2, ya, za), mat, [(o, t + l), (o + w, t + l), (o + w, t), (o, t)])
        t += l


def schlussstein(b, y0, y1, w0=.15, w1=.21, z=.08, mat='stuck', x=0.):
    """Schlussstein, nach oben breiter"""
    a0, a1 = w0 / 2, w1 / 2
    b.flaeche([(x - a0, y0, z), (x + a0, y0, z), (x + a1, y1, z), (x - a1, y1, z)], mat)
    b.flaeche([(x - a0, y0, 0), (x - a0, y0, z), (x - a1, y1, z), (x - a1, y1, 0)], mat)
    b.flaeche([(x + a0, y0, z), (x + a0, y0, 0), (x + a1, y1, 0), (x + a1, y1, z)], mat)
    b.flaeche([(x - a0, y0, 0), (x + a0, y0, 0), (x + a0, y0, z), (x - a0, y0, z)], mat)
    b.flaeche([(x - a1, y1, z), (x + a1, y1, z), (x + a1, y1, 0), (x - a1, y1, 0)], mat)


SO = .785                                  # Oberkante des Granitsockels und aller Granitblöcke neben Läden und Türen


def sockelrand(b, x, mat='granit_s'):
    """Sockel vom Rahmen eines Ladens oder einer Tür bis eine Spur über die Feldgrenze: so endet der Sockel genau am Rahmen, und zwischen zwei Läden bleibt kein Rest. Wenige Millimeter vor dem durchlaufenden Sockel, rechts und links verschieden"""
    for s, z in ((-1, .076), (1, .079)):
        b.profil([(0, 0), (z, 0), (z, SO - .012), (z - .012, SO), (0, SO)], *((x, 1.37) if s > 0 else (-1.37, -x)), mat)


def bank(b, w, y, aus=.12, h=.10, ueber=.20, mat='stuck', tief=.18):
    """Fensterbank mit Kehle, innen bis an den Rahmen"""
    b.profil([(0, y - h), (aus * .45, y - h), (aus * .62, y - h * .55), (aus, y - h * .42), (aus, y - .014), (0, y + .008)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)
    b.viereck((-w / 2, y + .008, 0), (w / 2, y + .008, 0), (w / 2, y + .02, -tief), (-w / 2, y + .02, -tief), mat)


def gesimsstueck(b, gx, y, aus=.17, h=.13, mat='stuck'):
    """Gerades Gesims über einem Fenster: Kehle, Platte, Tropfkante"""
    b.profil([(0, y), (.035, y), (.045, y + h * .22), (aus - .05, y + h * .52), (aus, y + h * .56), (aus, y + h * .86), (aus - .02, y + h * .92), (0, y + h)], -gx, gx, mat, enden=True)


def dreieck(b, gx, y, hoch, aus=.17, d=.075, z=.045, mat='stuck', feld='stuck'):
    """Dreiecksgiebel auf einem Gesims (Oberkante y): Giebelfeld und die beiden schrägen Gesimse"""
    b.flaeche([(-gx + .05, y, z), (gx - .05, y, z), (0, y + hoch - d, z)], feld)
    for s in (-1, 1):
        P0, P1 = (gx, y), (0, y + hoch - d)
        S2(b, s, [(P0[0], P0[1], aus), (P0[0], P0[1] + d, aus), (P1[0], P1[1] + d, aus), (P1[0], P1[1], aus)], mat)
        S2(b, s, [(P0[0], P0[1] + d, aus), (P0[0], P0[1] + d, 0), (P1[0], P1[1] + d, 0), (P1[0], P1[1] + d, aus)], mat)
        S2(b, s, [(P0[0], P0[1], z), (P0[0], P0[1], aus), (P1[0], P1[1], aus), (P1[0], P1[1], z)], mat)
        S2(b, s, [(P0[0], P0[1], aus), (P0[0], P0[1], 0), (P0[0], P0[1] + d, 0), (P0[0], P0[1] + d, aus)], mat)


def segmentgiebel(b, gx, y, hoch, aus=.17, d=.075, z=.045, mat='stuck', feld='stuck', n=8):
    """Flacher Bogengiebel auf einem Gesims"""
    s_ = hoch - d; r = (gx * gx + s_ * s_) / (2 * s_); w = math.asin(gx / r)
    q = [(r * math.sin(t), y + s_ - r + r * math.cos(t)) for t in np.linspace(-w, w, n + 1)]
    b.flaeche([(-gx, y, z), (gx, y, z)] + [(px, py, z) for px, py in q[1:-1]][::-1], feld)
    o, t = b._insel(), 0.
    for (xa, ya), (xb, yb) in zip(q, q[1:]):
        l = math.hypot(xb - xa, yb - ya); u = [(o + t, 0), (o + t + l, 0)]
        for v0, h0, A, B in ((0, d, ((0, aus), (d, aus)), 0), (d, aus, ((d, aus), (d, 0)), 0), (-aus + z, aus - z, ((0, z), (0, aus)), 0)):
            (y0, z0), (y1, z1) = A
            b.viereck((xa, ya + y0, z0), (xb, yb + y0, z0), (xb, yb + y1, z1), (xa, ya + y1, z1), mat, [(u[0][0], v0), (u[1][0], v0), (u[1][0], v0 + h0), (u[0][0], v0 + h0)])
        t += l
    for s in (-1, 1):
        S2(b, s, [(gx, y, aus), (gx, y, 0), (gx, y + d, 0), (gx, y + d, aus)], mat)


def pilaster(b, x, w, y0, y1, z, mat='stuck', fuss=.12, kopf=.13):
    """Flacher Wandpfeiler mit Fuß und Kapitell"""
    b.quader(x - w / 2, y0 + fuss, 0, x + w / 2, y1 - kopf, z, mat, ohne='huo')
    b.quader(x - w / 2 - .025, y0, 0, x + w / 2 + .025, y0 + fuss, z + .03, mat, ohne='h')
    b.quader(x - w / 2 - .02, y1 - kopf, 0, x + w / 2 + .02, y1 - kopf * .55, z + .025, mat, ohne='ho')
    b.quader(x - w / 2 - .045, y1 - kopf * .55, 0, x + w / 2 + .045, y1, z + .055, mat, ohne='h')


def saeule(b, x, z, r, y0, y1, mat='sandst', n=8):
    """Säule mit Basis und Kapitell"""
    h = y1 - y0
    b.quader(x - r * 1.45, y0, z - r * 1.45, x + r * 1.45, y0 + r * .5, z + r * 1.45, mat, ohne='u')
    b.dreh([(r * 1.35, r * .5), (r * 1.35, r * .8), (r * 1.02, r * 1.15), (r * .98, h * .35), (r * .86, h - r * 1.7), (r * 1.0, h - r * 1.6), (r * .92, h - r * 1.35), (r * 1.3, h - r * .55)], x, z, n, mat, y0=y0)
    b.quader(x - r * 1.45, y1 - r * .55, z - r * 1.45, x + r * 1.45, y1, z + r * 1.45, mat, ohne='o')


def tfenster(b, L, t=.16, mat='weiss', glas='glas', teil=.70, rb=.06, sprossen=0):
    """Großstadtfenster: zwei Flügel, darüber hinter einem kräftigen Kämpfer zwei Oberlichter"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    b.fenster(L, t, mat, glas, nx=1, ny=1, rb=rb)
    yk, z, m = y0 + (y1 - y0) * teil, -t, (x0 + x1) / 2
    b.quader(x0 + rb, yk - .045, z - .03, x1 - rb, yk + .045, z + .022, mat, ohne='hlr')
    b.quader(m - .05, y0 + rb, z - .03, m + .05, yk - .045, z + .010, mat, ohne='hou')
    b.quader(m - .022, yk + .045, z - .03, m + .022, y1 - rb * .5, z - .008, mat, ohne='hou')
    for i in range(sprossen):   # schmale waagerechte Sprossen in den unteren Flügeln
        y = y0 + rb + (yk - y0 - rb) * (i + 1) / (sprossen + 1)
        b.quader(x0 + rb, y - .013, z - .03, x1 - rb, y + .013, z - .012, mat, ohne='hlr')


def raster(b, x0, x1, y0, y1, z, nx, ny, mat='weiss', glas='glas', rb=.06, sb=.028, t=.03):
    """Fenster aus vielen kleinen Scheiben in der Ebene z: Glas, Rahmen, Sprossen als schmale Bänder"""
    RE(b, x0, y0, x1, y1, z - t, glas)
    b.zug([(0, z), (-rb, z), (-rb, z - t)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], mat)
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        b.quader(x - sb / 2, y0 + rb, z - t, x + sb / 2, y1 - rb, z - .006, mat, ohne='hou')
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j / ny
        RE(b, x0 + rb, y - sb / 2, x1 - rb, y + sb / 2, z - .008, mat)


def markise(b, x0, x1, y0, z0, y1, z1, mat, volant=.22):
    """Ausgefahrene Markise: schräges Tuch von der Wand (y0, z0) nach vorn unten (y1, z1), vorn der Volant; Gelenkarme liegen unter dem Tuch"""
    b.viereck((x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0), mat)
    b.viereck((x1, y1 - .006, z1), (x0, y1 - .006, z1), (x0, y0 - .006, z0), (x1, y0 - .006, z0), 'markise_u')
    RE(b, x0, y1 - volant, x1, y1, z1, mat)
    b.viereck((x1, y1 - volant, z1 - .004), (x0, y1 - volant, z1 - .004), (x0, y1, z1 - .004), (x1, y1, z1 - .004), 'markise_u')
    b.quader(x0 - .02, y0 - .02, z0 - .11, x1 + .02, y0 + .11, z0 + .02, 'alu', ohne='h')   # Kassette an der Wand
    b.quader(x0, y1 - .03, z1 - .03, x1, y1 + .012, z1 + .006, 'alu', ohne='h')             # Fallrohr vorn
    for x in (x0 + .10, x1 - .10):
        m = (x + (.32 if x < 0 else -.32), (y0 + y1) / 2 - .05, (z0 + z1) / 2)
        stange(b, (x, y0 - .02, z0), m, .035, 'alu'); stange(b, m, (x, y1 - .035, z1 - .03), .035, 'alu')


# --- Körper über einem Vieleck im Grundriss (Erker) ---
def gehrung(pfad, d):
    """Versetzt einen offenen Linienzug [(x, z), ...] um d nach außen (links nach rechts gelesen, außen ist vorn)"""
    n = len(pfad); no = []
    for (xa, za), (xb, zb) in zip(pfad, pfad[1:]):
        l = math.hypot(xb - xa, zb - za); no.append((-(zb - za) / l, (xb - xa) / l))
    out = []
    for i, (x, z) in enumerate(pfad):
        if i in (0, n - 1):   # Enden an der Wand: entlang der Wand verschieben, damit sie auf z = 0 bleiben
            nx, nz = no[0] if i == 0 else no[-1]
            out.append((x + d / nx if abs(nx) > .2 else x, z)); continue
        n1, n2 = no[i - 1], no[i]; k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((x + (n1[0] + n2[0]) / k * d, z + (n1[1] + n2[1]) / k * d))
    return out


def gesimszug(b, prof, pfad, mat):
    """Querschnitt [(d, y), ...] von unten außen herum nach oben, an einem Linienzug im Grundriss entlang gezogen"""
    ringe = [gehrung(pfad, d) for d, _ in prof]; o, t = b._insel(), 0.
    for (d0, y0), (d1, y1), A, B in zip(prof, prof[1:], ringe, ringe[1:]):
        h, s = math.hypot(d1 - d0, y1 - y0), 0.
        for i in range(len(pfad) - 1):
            l = math.hypot(A[i + 1][0] - A[i][0], A[i + 1][1] - A[i][1])
            b.viereck((A[i][0], y0, A[i][1]), (A[i + 1][0], y0, A[i + 1][1]), (B[i + 1][0], y1, B[i + 1][1]), (B[i][0], y1, B[i][1]), mat, [(o + s, t), (o + s + l, t), (o + s + l, t + h), (o + s, t + h)])
            s += l
        t += h


def ebene(p, q):
    """Umrechnung für eine senkrechte Wand vom Grundrisspunkt p nach q: T(u, y, d) mit u entlang, y hoch, d nach außen"""
    l = math.hypot(q[0] - p[0], q[1] - p[1]); ex, ez = (q[0] - p[0]) / l, (q[1] - p[1]) / l
    return (lambda u, y, d=0.: (p[0] + ex * u - ez * d, y, p[1] + ez * u + ex * d)), l


def wandfenster(b, T, l, y0, y1, u0, u1, f0, f1, wand='putzw', tiefe=.12, teil=.70):
    """Wandstück der Länge l von y0 bis y1 mit einem Fenster samt Laibung, Gewände, Rahmen und Glas in einer schrägen Ebene"""
    v = lambda ua, ya, ub, yb, d, mat: b.viereck(T(ua, ya, d), T(ub, ya, d), T(ub, yb, d), T(ua, yb, d), mat)
    v(0, y0, l, f0, 0, wand); v(0, f1, l, y1, 0, wand); v(0, f0, u0, f1, 0, wand); v(u1, f0, l, f1, 0, wand)
    g, h = .09, .03   # Gewände: flacher Rahmen, 3 cm vor der Wand
    for ua, ya, ub, yb in ((u0 - g, f1, u1 + g, f1 + g), (u0 - g, f0, u0, f1), (u1, f0, u1 + g, f1)):
        v(ua, ya, ub, yb, h, 'stuck')
    b.viereck(T(u0 - g, f0, 0), T(u0 - g, f0, h), T(u0 - g, f1 + g, h), T(u0 - g, f1 + g, 0), 'stuck'); b.viereck(T(u1 + g, f0, h), T(u1 + g, f0, 0), T(u1 + g, f1 + g, 0), T(u1 + g, f1 + g, h), 'stuck')
    b.viereck(T(u0 - g, f1 + g, h), T(u1 + g, f1 + g, h), T(u1 + g, f1 + g, 0), T(u0 - g, f1 + g, 0), 'stuck')
    b.viereck(T(u0, f0, h), T(u0, f0, -tiefe), T(u0, f1, -tiefe), T(u0, f1, h), 'stuck'); b.viereck(T(u1, f0, -tiefe), T(u1, f0, h), T(u1, f1, h), T(u1, f1, -tiefe), 'stuck')
    b.viereck(T(u0, f1, h), T(u0, f1, -tiefe), T(u1, f1, -tiefe), T(u1, f1, h), 'stuck'); b.viereck(T(u0, f0, h), T(u1, f0, h), T(u1, f0, -tiefe), T(u0, f0, -tiefe), 'stuck')
    r, z, yk, m = .055, -tiefe + .03, f0 + (f1 - f0) * teil, (u0 + u1) / 2
    v(u0, f0, u1, f1, -tiefe, 'glas')
    for ua, ya, ub, yb in ((u0, f0, u0 + r, f1), (u1 - r, f0, u1, f1), (u0 + r, f0, u1 - r, f0 + r), (u0 + r, f1 - r, u1 - r, f1), (u0 + r, yk - .04, u1 - r, yk + .04)) + (((m - .045, f0 + r, m + .045, yk - .04), (m - .02, yk + .04, m + .02, f1 - r)) if u1 - u0 > .8 else ()):
        v(ua, ya, ub, yb, z, 'weiss')


def gelaender(b, x0, x1, y0, y1, z, n, d=.026, fries=True, ring=True):
    """Geländer vor einem Balkon in der Ebene z: Stäbe, Fußholm, Handlauf, darunter ein Fries aus Ringen (Rauten)"""
    yo = y1 - (.17 if fries else .035)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        vstab(b, (x, y0 + .03), (x, yo), d, z)
        if ring and i % 2:
            r, ym = .034, y0 + (yo - y0) * .5
            b.flaeche([(x - r, ym, z + d * .5 + .004), (x, ym - r * 2.2, z + d * .5 + .004), (x + r, ym, z + d * .5 + .004), (x, ym + r * 2.2, z + d * .5 + .004)], 'eisen')
    b.quader(x0 - .02, y1 - .04, z - .028, x1 + .02, y1, z + .034, 'eisen')
    b.quader(x0, y0 - .03, z - .012, x1, y0 + .03, z + .018, 'eisen', ohne='lru')
    if fries:
        b.quader(x0, yo, z - .010, x1, yo + .022, z + .016, 'eisen', ohne='lru')
        m = max(2, round((x1 - x0) / .13))
        for i in range(m):
            x, ym, r = x0 + (x1 - x0) * (i + .5) / m, (yo + .022 + y1 - .04) / 2, .048
            b.flaeche([(x - r, ym, z + .004), (x, ym - r, z + .004), (x + r, ym, z + .004), (x, ym + r, z + .004)], 'eisen')


def seitengitter(b, x, y0, y1, z0, z1, n, d=.022, mat='eisen'):
    """Seitliches Balkongitter: Flachstäbe von beiden Seiten, Holme"""
    for i in range(n):
        z = z0 + (z1 - z0) * (i + .5) / n
        q = [(x, y0 + .03, z - d / 2), (x, y0 + .03, z + d / 2), (x, y1 - .03, z + d / 2), (x, y1 - .03, z - d / 2)]
        b.flaeche([(p[0] - .003, *p[1:]) for p in q], mat); b.flaeche([(p[0] + .003, *p[1:]) for p in q][::-1], mat)
    b.quader(x - .028, y1 - .04, z0, x + .028, y1, z1, mat, ohne='hv'); b.quader(x - .014, y0, z0, x + .014, y0 + .03, z1, mat, ohne='hvu')


# ====================================================================== Obergeschosse der Gründerzeit. rahmen-Teile: auf Feldbreite und Geschosshöhe gedehnt, die Wand bleibt, nur die Öffnung wird ausgeschnitten
WF, F0, F1 = 1.14, .86, 3.02
LF = bogen('gerade', -WF / 2, WF / 2, F0, F1)
CH = [(.17, 0), (.17, .05), (.065, .05), (.035, .022), (0, .022), (0, -.18)]      # Gewände mit Kehle, läuft 18 cm in die Laibung
CHS = [(.12, 0), (.12, .03), (0, .03), (0, -.18)]                                # glattes Gewände


def og(name, h=HG, breite=BF, **meta):
    return K.teil(name, 'og', loch=meta.pop('loch', LF), rahmen=1, breite=breite, gewicht=meta.pop('gewicht', 1), **meta)


b = og('og_giebel')      # Beletage: Dreiecksgiebel auf zwei Wandpfeilern, Ranke im Brüstungsfeld
b.zug([(.09, 0), (.09, .03), (.03, .03), (0, .015), (0, -.18)], offen(LF), 'stuck', zu=False)
bank(b, WF, F0, aus=.15, h=.12, ueber=.32); tfenster(b, LF)
for s in (-1, 1):
    pilaster(b, s * (WF / 2 + .20), .17, F0 + .005, F1 + .10, .085)
    kasten(b, s, WF / 2 + .10, WF / 2 + .30, .22, F0 - .12, 0, .075, 'stuck', ohne='hu')
RE(b, -.42, .25, .42, .67, .028, 'ranke_b'); b.zug([(.05, 0), (.05, .045), (0, .045), (0, .028)], [(-.42, .25), (.42, .25), (.42, .67), (-.42, .67)], 'stuck')
b.quader(-WF / 2 - .30, F1 + .10, 0, WF / 2 + .30, F1 + .24, .085, 'stuck', ohne='hou')
gesimsstueck(b, WF / 2 + .37, F1 + .24, aus=.20, h=.13)
dreieck(b, WF / 2 + .37, F1 + .37, .40, aus=.20, feld='palm_g'); marke(b, HG)

b = og('og_segment')     # Beletage: Segmentgiebel auf geschweiften Konsolen, Baluster unter der Bank
KO = [(0, F1 + .24), (.15, F1 + .24), (.155, F1 + .17), (.12, F1 + .10), (.075, F1 + .02), (.07, F1 - .10), (.045, F1 - .16), (0, F1 - .18)]
b.zug(CH, offen(LF), 'stuck', zu=False); bank(b, WF, F0, aus=.15, h=.12, ueber=.27); tfenster(b, LF)
for s in (-1, 1):
    konsole(b, s * (WF / 2 + .24), .13, KO)
    kasten(b, s, WF / 2 + .04, WF / 2 + .22, .22, F0 - .12, 0, .08, 'stuck', ohne='hu')
RE(b, -.42, 3.09, .42, 3.26, .034, 'ranke_f'); b.quader(-WF / 2 - .16, F1 + .05, 0, WF / 2 + .16, F1 + .24, .03, 'stuck', ohne='hou')
gesimsstueck(b, WF / 2 + .36, F1 + .24, aus=.19, h=.12)
segmentgiebel(b, WF / 2 + .36, F1 + .36, .36, aus=.19, feld='palm_g')
b.quader(-WF / 2 - .224, .22, 0, WF / 2 + .224, .30, .10, 'stuck', ohne='hu')
for i in range(5):       # Halbbaluster vor der Brüstung
    b.dreh([(.040, .30), (.028, .36), (.056, .47), (.030, .64), (.045, .75)], -.44 + i * .22, .035, 6, 'stuck')
marke(b, HG)

b = og('og_verdach')     # gerade Verdachung auf Konsolen, Schlussstein, Ranke im Brüstungsfeld
b.zug(CH, offen(LF), 'stuck', zu=False); bank(b, WF, F0, ueber=.24); tfenster(b, LF)
for s in (-1, 1):
    konsole(b, s * (WF / 2 + .235), .11, KO)
    kasten(b, s, WF / 2 + .02, WF / 2 + .15, F0 - .30, F0 - .10, 0, .07, 'stuck', ohne='ho')
gesimsstueck(b, WF / 2 + .33, F1 + .24, aus=.19, h=.15)
b.quader(-WF / 2 - .16, F1 + .17, 0, WF / 2 + .16, F1 + .24, .03, 'stuck', ohne='hou'); schlussstein(b, F1 - .02, F1 + .24, .15, .22, .10)
RE(b, -.42, .25, .42, .67, .022, 'ranke_b'); b.zug([(.045, 0), (.045, .038), (0, .038), (0, .022)], [(-.42, .25), (.42, .25), (.42, .67), (-.42, .67)], 'stuck'); marke(b, HG)

LB = bogen('segment', -WF / 2, WF / 2, F0, F1 - .16, .16, n=6)
b = og('og_stich', loch=LB)   # Stichbogen mit Schlussstein und Ohren
b.zug(CH, offen(LB), 'stuck', zu=False); bank(b, WF, F0, ueber=.22); tfenster(b, LB, teil=.68)
schlussstein(b, F1 - .04, F1 + .30, .17, .27, .11)
for s in (-1, 1):
    kasten(b, s, WF / 2 - .01, WF / 2 + .24, F1 - .34, F1 - .18, 0, .075, 'stuck', ohne='h')
    kasten(b, s, WF / 2 - .02, WF / 2 + .10, F0 - .26, F0 - .10, 0, .07, 'stuck', ohne='ho')
b.zug([(.0, .0), (.0, .026), (-.03, .026), (-.03, .0)], [(-.44, .30), (.44, .30), (.44, .58), (-.44, .58)], 'stuck'); marke(b, HG)

RS = 2.42                     # oberstes Geschoss: Rundbogen mit Archivolte, Kämpferband über das ganze Feld
LR = bogen('rund', -WF / 2, WF / 2, F0, RS, n=10)
b = og('og_rund', loch=LR)
b.zug([(.20, 0), (.20, .055), (.12, .055), (.10, .03), (.0, .03), (0, -.18)], [p for p in LR[2:]], 'stuck', zu=False)
for s in (-1, 1):
    kasten(b, s, WF / 2, WF / 2 + .20, F0, RS - .13, -.18, .035, 'stuck', ohne='huo')
    b.profil([(0, RS - .13), (.05, RS - .13), (.075, RS - .06), (.075, RS), (0, RS + .01)], *((WF / 2 - .01, BF / 2) if s > 0 else (-BF / 2, -WF / 2 + .01)), 'stuck', enden=False)
    S2(b, s, [(WF / 2 - .01, RS - .13, .075), (WF / 2 - .01, RS, .075), (WF / 2 - .01, RS, -.18), (WF / 2 - .01, RS - .13, -.18)], 'stuck')
bank(b, WF, F0, aus=.10, ueber=BF / 2 - WF / 2 - .001); tfenster(b, LR, teil=.76); schlussstein(b, RS + WF / 2 - .03, RS + WF / 2 + .34, .15, .23, .12); marke(b, HG)

b = og('og_schlicht')         # schlichtes Fenster: glattes Gewände, schmale Leiste darüber
b.zug(CHS, offen(LF), 'stuck', zu=False); bank(b, WF, F0, aus=.09, h=.08, ueber=.14); tfenster(b, LF)
b.profil([(0, F1 + .14), (.05, F1 + .14), (.08, F1 + .19), (.08, F1 + .23), (0, F1 + .25)], -WF / 2 - .17, WF / 2 + .17, 'stuck', enden=True); marke(b, HG)

# Balkonachse: Fenstertür, Platte auf Konsolen, Eisengitter mit Blumenkasten bzw. Steinbrüstung mit Balustern
WB, B0 = 1.22, .10
LBK = bogen('gerade', -WB / 2, WB / 2, B0, F1)
BZ, BX = 1.02, 1.22


def busch(b, x0, x1, z, n=7):
    """Geranien im Kasten: einzelne Büschel aus kantigen Kuppen, ungleich groß, manche hängen über den Kastenrand"""
    rnd = np.random.RandomState(11)
    for i in range(n):
        x, rx, hoch = x0 + (x1 - x0) * (i + .5 + (rnd.rand() - .5) * .5) / n, .12 + .05 * rnd.rand(), .13 + .13 * rnd.rand(); zz, hang = z + .07 + .05 * rnd.rand(), .16 * rnd.rand() if i % 2 else .02; y = .86
        ring = lambda f, yy, dz: [(x + rx * f * (1 + .35 * (rnd.rand() - .5)) * math.cos(t), yy + .05 * (rnd.rand() - .5), zz + dz + rx * f * .95 * (1 + .35 * (rnd.rand() - .5)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
        A, B, o = ring(1.1, y - .02, .03), ring(.86, y + hoch * .62, 0), b._insel(); oben = (x + .03 * (rnd.rand() - .5), y + hoch, zz)
        unten = (x, y - .05 - hang, zz + rx * .8)
        for j in range(6):
            k = (j + 1) % 6
            b.viereck(A[k], A[j], B[j], B[k], 'blumen', [(o + .13 * j + .13, .1), (o + .13 * j, .1), (o + .13 * j, .24), (o + .13 * j + .13, .24)]); b.flaeche([B[k], B[j], oben], 'blumen', [(o + .13 * j + .12, .25), (o + .13 * j + .01, .25), (o + .13 * j + .06, .36)])
            b.flaeche([A[j], A[k], unten], 'blumen', [(o + .13 * j, .09), (o + .13 * j + .13, .09), (o + .13 * j + .06, .0)])


def balkon(name, eisen, **meta):
    b = og(name, loch=LBK, balkon=1, korb=[-BX, -.16, BX, 1.02 if eisen else .94, BZ], **meta)   # korb: Platte und Brüstung als einfacher Körper in der Ferne
    b.zug(CH, offen(LBK), 'stuck', zu=False); tfenster(b, LBK, teil=.76)
    b.quader(-WB / 2, 0, -.18, WB / 2, B0, .03, 'stuck', ohne='hulr')
    schlussstein(b, F1 - .02, F1 + .24, .15, .22, .10); gesimsstueck(b, WB / 2 + .30, F1 + .24, aus=.17, h=.13)
    b.profil([(0, -.16), (BZ - .10, -.16), (BZ - .06, -.12), (BZ, -.09), (BZ, -.01), (BZ - .02, 0), (0, 0)], -BX, BX, 'stuck_g', enden=True)
    for s in (-1, 1):
        konsole(b, s * .84, .17, [(0, -.16), (.78, -.16), (.78, -.25), (.70, -.32), (.48, -.33), (.26, -.44), (.15, -.62), (0, -.74)])
    if eisen:
        gelaender(b, -BX + .06, BX - .06, .02, 1.0, BZ - .07, 15)
        for s in (-1, 1):
            seitengitter(b, s * (BX - .06), .02, 1.0, 0, BZ - .10, 6)
        b.quader(-.78, .70, BZ - .02, .78, .87, BZ + .17, 'beton', ohne='h')   # Blumenkasten außen am Gitter, die Geranien hängen über
        busch(b, -.80, .80, BZ)
    else:
        for s in (-1, 1):   # Eckpfosten, dazwischen Baluster, oben Deckplatte
            kasten(b, s, BX - .24, BX - .03, .0, .80, BZ - .24, BZ - .03, 'stuck', ohne='uo')
            for i in range(3):
                b.dreh([(.050, .10), (.034, .17), (.066, .33), (.034, .58), (.052, .80)], s * (BX - .135), .14 + i * .24, 5, 'stuck')
            kasten(b, s, BX - .27, BX, .80, .94, 0, BZ - .27, 'stuck', ohne='hv'); kasten(b, s, BX - .23, BX - .04, .0, .10, 0, BZ - .24, 'stuck', ohne='hvu')
        for i in range(8):
            b.dreh([(.050, .10), (.034, .17), (.066, .33), (.034, .58), (.052, .80)], -.84 + i * .24, BZ - .135, 6, 'stuck')
        b.quader(-BX + .24, 0, BZ - .23, BX - .24, .10, BZ - .04, 'stuck', ohne='lru'); b.quader(-BX, .80, BZ - .27, BX, .94, BZ, 'stuck')
    marke(b, HG)


balkon('og_balkon', True, gewicht=1.3); balkon('og_balkon_st', False, gewicht=1)

# ---------- Erker: dreiseitig vorgezogen, je Geschoss ein Stück; darunter ein geschweifter Fuß, oben ein Kupferdach ----------
EP = [(-1.24, 0.), (-.80, .84), (.80, .84), (1.24, 0.)]
b = K.teil('erker_og', 'erker', art='og', breite=BF)
for i, (u0, u1) in enumerate(((.26, .74), (.20, 1.40), (.21, .69))):
    T, l = ebene(EP[i], EP[i + 1])
    wandfenster(b, T, l, 0, HG, u0, u1, F0, F1)
gesimszug(b, [(0, F0 - .13), (.05, F0 - .13), (.09, F0 - .06), (.09, F0 - .01), (0, F0 + .01)], EP, 'stuck')
gesimszug(b, [(0, F1 + .26), (.03, F1 + .26), (.05, F1 + .34), (.13, F1 + .42), (.13, F1 + .50), (0, F1 + .53)], EP, 'stuck')
gesimszug(b, [(0, .0), (.05, .0), (.05, .10), (0, .13)], EP, 'stuck')
RE(b, -.42, .25, .42, .67, .862, 'ranke_b'); b.zug([(.045, .84), (.045, .878), (0, .878), (0, .862)], [(-.42, .25), (.42, .25), (.42, .67), (-.42, .67)], 'stuck')
for s in (-1, 1):
    kasten(b, s, .70, .79, F0 + .02, F1 + .24, .84, .872, 'stuck', ohne='huo')   # Lisenen an den Kanten
    kasten(b, s, 1.20, BF / 2, 0, HG, -.02, .035, 'stuck', ohne='huor')          # der Erker füllt das ganze Feld: ohne diese Streifen sähe man neben ihm ins Haus
flanke(b, BF, 0, HG, .035, 'stuck')
RE(b, -.02, HG - .02, .02, HG, .845, 'putzw')


def ringe(b, stufen, mat, pfad=EP):
    """Stapelt verkleinerte Fassungen des Erkergrundrisses übereinander: stufen = [(y, Maßstab), ...] von unten nach oben"""
    o, t = b._insel(), 0.
    for (y0, s0), (y1, s1) in zip(stufen, stufen[1:]):
        h, u = math.hypot(y1 - y0, (s1 - s0) * .9), 0.
        for (xa, za), (xb, zb) in zip(pfad, pfad[1:]):
            l = math.hypot(xb - xa, zb - za)
            q = [(xa * s0, y0, za * s0), (xb * s0, y0, zb * s0), (xb * s1, y1, zb * s1), (xa * s1, y1, za * s1)]
            uv = [(o + u, t), (o + u + l, t), (o + u + l, t + h), (o + u, t + h)]
            if s0 < 1e-6:
                b.flaeche([q[0], q[2], q[3]], mat, [uv[0], uv[2], uv[3]])
            elif s1 < 1e-6:
                b.flaeche([q[0], q[1], q[2]], mat, uv[:3])
            else:
                b.flaeche(q, mat, uv)
            u += l
        t += h


b = K.teil('erkerfuss', 'erkerfuss', breite=BF)
ringe(b, [(-.74, 0), (-.72, .12), (-.62, .16), (-.55, .40), (-.40, .66), (-.26, .84), (-.20, .86), (-.18, .96), (-.10, 1.05), (0, 1.05)], 'stuck')
b = K.teil('erkerdach', 'erkerdach', breite=BF)
ringe(b, [(-.10, 1.0), (-.06, 1.09), (.05, 1.12), (.08, 1.06)], 'stuck'); ringe(b, [(.08, 1.08), (.19, .90), (.34, .68), (.53, .44), (.70, .22), (.79, .06), (.82, 0)], 'kupfer')

# ====================================================================== Altstadt (Barock und Klassizismus): Fenster fast bündig in der Wand, weiße Gewände
WA, A0, A1 = 1.10, .86, 2.80
LA = bogen('gerade', -WA / 2, WA / 2, A0, A1)
GA = [(.15, 0), (.15, .035), (.10, .05), (.03, .05), (0, .03), (0, -.10)]


def ohren(b, w, y1, d=.17, mat='weissp'):
    """Gewände mit Ohren: an den oberen Ecken springt der Rahmen seitlich vor"""
    for s in (-1, 1):
        kasten(b, s, w / 2 + .14, w / 2 + .15 + d * .55, y1 - .22, y1 + .154, 0, .046, mat, ohne='h')


def schuerze(b, w, y, tief=.34, mat='weissp'):
    """Geschweifte Schürze unter der Bank"""
    n, q = 18, [(-w / 2, y)]     # außen je eine kleine Welle, in der Mitte ein runder Lappen
    for i in range(n + 1):
        u = abs(2 * i / n - 1); q.append((-w / 2 + w * i / n, y - tief * (.36 + .64 * (.5 + .5 * math.cos(math.pi * min(1, u / .46))) + (.20 * math.sin(math.pi * (u - .56) / .44) if u > .56 else 0))))
    q.append((w / 2, y))
    b.flaeche([(x, yy, .03) for x, yy in q], mat)
    for (xa, ya), (xb, yb) in zip(q, q[1:]):
        b.viereck((xa, ya, 0), (xb, yb, 0), (xb, yb, .03), (xa, ya, .03), mat)


b = og('og_barock', loch=LA)    # Beletage: geschwungene Verdachung über einer Muschel
b.zug(GA, offen(LA), 'weissp', zu=False); ohren(b, WA, A1); bank(b, WA, A0, aus=.13, h=.09, ueber=.22, mat='weissp', tief=.10); schuerze(b, WA + .10, A0 - .09)
raster(b, -WA / 2, WA / 2, A0, A1, -.07, 2, 3, glas='glas_v', sb=.03); b.quader(-.05, A0 + .06, -.08, .05, A1 - .06, -.045, 'weiss', ohne='hou')
RE(b, -.36, 2.98, .36, 3.30, .016, 'palm_w')
n_ = 12; gx = WA / 2 + .24    # Schwung: außen waagerecht, in der Mitte hochgezogen
q_ = [(-gx + 2 * gx * i / n_, 3.05 + .28 * (.5 - .5 * math.cos(math.pi * min(1, max(0, (1 - abs(2 * i / n_ - 1)) * 1.5 - .25)))) ** .8) for i in range(n_ + 1)]
o_, t_ = b._insel(), 0.
for (xa, ya), (xb, yb) in zip(q_, q_[1:]):
    l = math.hypot(xb - xa, yb - ya)
    for v0, (ya0, za0), (yb0, zb0) in ((0, (0, .015), (0, .13)), (.12, (0, .13), (.05, .17)), (.19, (.05, .17), (.09, .17)), (.23, (.09, .17), (.10, 0))):
        h = math.hypot(yb0 - ya0, zb0 - za0)
        b.viereck((xa, ya + ya0, za0), (xb, yb + ya0, za0), (xb, yb + yb0, zb0), (xa, ya + yb0, zb0), 'weissp', [(o_ + t_, v0), (o_ + t_ + l, v0), (o_ + t_ + l, v0 + h), (o_ + t_, v0 + h)])
    t_ += l
for s in (-1, 1):
    S2(b, s, [(gx, 3.05, .015), (gx, 3.05, .0), (gx, 3.15, .0), (gx, 3.14, .17), (gx, 3.10, .17), (gx, 3.05, .13)], 'weissp')
marke(b, HA, 'weissp')

b = og('og_barock2', loch=LA)   # Obergeschoss: Gewände mit Ohren, Schlussstein, Schürze
b.zug(GA, offen(LA), 'weissp', zu=False); ohren(b, WA, A1); bank(b, WA, A0, aus=.11, h=.08, ueber=.19, mat='weissp', tief=.10); schuerze(b, WA - .10, A0 - .08, .26)
raster(b, -WA / 2, WA / 2, A0, A1, -.07, 2, 3, glas='glas_v', sb=.03); b.quader(-.05, A0 + .06, -.08, .05, A1 - .06, -.045, 'weiss', ohne='hou'); schlussstein(b, A1 - .02, A1 + .25, .17, .24, .10, 'weissp')
b.profil([(0, A1 + .24), (.05, A1 + .24), (.10, A1 + .29), (.10, A1 + .32), (0, A1 + .34)], -.40, .40, 'weissp', enden=True); marke(b, HA, 'weissp')

b = og('og_klassik', loch=LA)   # Klassizismus: hohe Wandpfeiler an den Feldgrenzen, gerade Verdachung
b.zug([(.10, 0), (.10, .03), (0, .03), (0, -.10)], offen(LA), 'weissp', zu=False); bank(b, WA, A0, aus=.10, h=.08, ueber=.14, mat='weissp', tief=.10)
raster(b, -WA / 2, WA / 2, A0, A1, -.07, 2, 3, glas='glas_v', sb=.03); b.quader(-.05, A0 + .06, -.08, .05, A1 - .06, -.045, 'weiss', ohne='hou'); gesimsstueck(b, WA / 2 + .20, A1 + .20, aus=.14, h=.12, mat='weissp')
for s in (-1, 1):
    kasten(b, s, BF / 2 - .19, BF / 2, .0, HA, 0, .075, 'weissp', ohne='huor')
    kasten(b, s, BF / 2 - .22, BF / 2, .0, .16, 0, .105, 'weissp', ohne='hur'); kasten(b, s, BF / 2 - .22, BF / 2, HA - .20, HA - .02, 0, .115, 'weissp', ohne='hr')
flanke(b, BF, .16, HA - .20, .075, 'weissp'); flanke(b, BF, 0, .16, .105, 'weissp'); flanke(b, BF, HA - .20, HA - .02, .115, 'weissp'); marke(b, HA, 'weissp')

b = og('og_altfein', loch=LA)   # schlichtes Bürgerhaus: Putzrahmen, Bank, Läden gibt es in der Stadt nicht
b.zug([(.12, 0), (.12, .018), (0, .018), (0, -.10)], offen(LA), 'weissp', zu=False); bank(b, WA, A0, aus=.08, h=.06, ueber=.13, mat='weissp', tief=.10)
raster(b, -WA / 2, WA / 2, A0, A1, -.07, 2, 3, glas='glas_v', sb=.03); b.quader(-.05, A0 + .06, -.08, .05, A1 - .06, -.045, 'weiss', ohne='hou'); marke(b, HA, 'weissp')

# ====================================================================== Neubauten
def glasrahmen(b, L, t, mat, glas, teiler=(), quer=(), rb=.07, tief=.035):
    """Fenster mit Rahmen, senkrechten Teilern (x, halbe Breite) und waagerechten (y, halbe Breite)"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    b.scheibe(L, -t - tief, glas); b.zug([(0, -t), (-rb, -t), (-rb, -t - tief)], L, mat)
    for x, d in teiler:
        b.quader(x - d, min(ys) + rb, -t - tief, x + d, max(ys) - rb, -t + .004, mat, ohne='hou')
    for y, d, x0, x1 in quer:
        b.quader(x0, y - d, -t - tief, x1, y + d, -t + .002, mat, ohne='hlr')


LN5 = bogen('gerade', -.84, .84, .92, 2.42)
b = og('og_n50', loch=LN5, breite=BN)    # Nachkrieg: breites Fenster in schmalem Steinrahmen, ungleich geteilt, Rollladenschiene
b.zug([(.075, 0), (.075, .045), (0, .045), (0, -.13)], LN5, 'beton'); glasrahmen(b, LN5, .12, 'pvc', 'glas_v', teiler=((.27, .055),), rb=.075); b.quader(-.84, 2.30, -.13, .84, 2.42, -.03, 'pvc', ohne='hlro'); marke(b, HN, 'beton')

LN9 = bogen('gerade', -.70, .70, .22, 2.72)
b = og('og_n90', loch=LN9, breite=BN)    # Lochfassade in Naturstein: hohe Fenster tief in der Wand, dunkle Rahmen
b.laibung(LN9, .26, 'platte'); glasrahmen(b, LN9, .26, 'anthrazit', 'glas_n', teiler=((.18, .04),), quer=((.86, .03, -.63, .14),), rb=.055)
b.quader(-.73, .185, -.20, .73, .224, .035, 'anthrazit', ohne='h'); marke(b, HN, 'platte')

b = K.teil('og_nraster', 'og', voll=1, breite=BN, gewicht=1)   # Rasterfassade: Steinpfeiler, Brüstung, breites Fensterband dazwischen
for s in (-1, 1):
    kasten(b, s, BN / 2 - .20, BN / 2, 0, HN, -.16, .10, 'platte', ohne='huor')
RE(b, -BN / 2 + .20, 0, BN / 2 - .20, .20, -.02, 'platte'); b.quader(-BN / 2 + .20, .20, -.16, BN / 2 - .20, .23, .05, 'alu', ohne='hlr')
RE(b, -BN / 2 + .20, .23, BN / 2 - .20, .88, -.10, 'platte'); b.quader(-BN / 2 + .20, .88, -.20, BN / 2 - .20, .92, -.05, 'alu', ohne='hlr')
b.quader(-BN / 2 + .20, HN - .26, -.24, BN / 2 - .20, HN, -.02, 'platte', ohne='hlro')
flanke(b, BN, 0, HN, .10, 'platte'); LRA = bogen('gerade', -BN / 2 + .20, BN / 2 - .20, .92, HN - .26); glasrahmen(b, LRA, .17, 'alu', 'glas_n', teiler=((-.42, .035), (.42, .035)), quer=((HN - .72, .025, -.385, .385),), rb=.05)

LNF = bogen('gerade', -.92, .92, .06, 2.62)
b = og('og_nfranz', loch=LNF, breite=BN)   # Wohnhaus von heute: bodentiefe Fenster hinter einer Glasbrüstung
b.laibung(LNF, .14, 'putzw'); glasrahmen(b, LNF, .14, 'anthrazit', 'glas_n', teiler=((-.02, .05),), rb=.07); b.quader(-.95, .03, -.14, .95, .064, .03, 'anthrazit', ohne='h')
RE(b, -.90, .12, .90, 1.02, -.02, 'gelglas'); b.quader(-.92, 1.02, -.045, .92, 1.065, .005, 'alu', ohne='hlr'); b.quader(-.92, .09, -.035, .92, .12, -.005, 'alu', ohne='hlr'); marke(b, HN, 'putzw')

b = og('og_nbalkon', loch=LNF, breite=BN, balkon=1, korb=[-1.32, -.18, 1.32, 1.06, 1.40])   # Vorstellbalkon: Betonplatte, Gitter aus Flachstahl
b.laibung(LNF, .14, 'putzw'); glasrahmen(b, LNF, .14, 'anthrazit', 'glas_n', teiler=((-.02, .05),), rb=.07)
b.quader(-1.32, -.18, 0, 1.32, 0, 1.40, 'beton', ohne='h'); b.quader(-1.32, 1.02, 1.33, 1.32, 1.06, 1.39, 'anthrazit'); b.quader(-1.32, -.01, 1.35, 1.32, .09, 1.37, 'anthrazit', ohne='lru')
for s in (-1, 1):
    seitengitter(b, s * 1.30, .06, 1.06, 0, 1.36, 8, .035, 'anthrazit'); kasten(b, s, 1.27, 1.32, 0, 1.03, 1.33, 1.38, 'anthrazit', ohne='uo')
for i in range(19):
    x = -1.20 + i * 2.40 / 18
    for d_, r_ in ((.003, 1), (-.003, -1)):
        b.flaeche([(x - .018, .09, 1.36 + d_), (x + .018, .09, 1.36 + d_), (x + .018, 1.02, 1.36 + d_), (x - .018, 1.02, 1.36 + d_)][::r_], 'anthrazit')
marke(b, HN, 'putzw')

# ====================================================================== Kontorhaus und Wohnblock in Klinker
b = K.teil('og_kontor', 'og', voll=1, breite=BN, gewicht=1)   # gestufte Klinkerpfeiler, dazwischen zwei weiße Sprossenfenster, Brüstung mit gefalteten Lisenen
for s in (-1, 1):
    kasten(b, s, BN / 2 - .28, BN / 2, 0, HK, -.14, .06, 'klinker_g', ohne='huor'); kasten(b, s, BN / 2 - .14, BN / 2, 0, HK, .06, .17, 'klinker_g', ohne='huor')
X_ = BN / 2 - .28
RE(b, -X_, 0, X_, .86, -.03, 'klinker_g'); RE(b, -X_, HK - .34, X_, HK, -.02, 'klinker_g')
b.quader(-X_, HK - .56, -.14, X_, HK - .34, .02, 'klinker', ohne='hlr'); b.quader(-X_, .86, -.14, X_, .93, .06, 'klinker', ohne='hlr')
for i in range(7):       # Brüstung mit gefalteten Klinkerlisenen wie an den Hamburger Kontorhäusern
    x = -.96 + i * .32
    b.viereck((x - .10, .14, -.03), (x, .14, .06), (x, .76, .06), (x - .10, .76, -.03), 'klinker'); b.viereck((x, .14, .06), (x + .10, .14, -.03), (x + .10, .76, -.03), (x, .76, .06), 'klinker'); b.flaeche([(x - .10, .76, -.03), (x, .76, .06), (x + .10, .76, -.03)], 'klinker'); b.flaeche([(x + .10, .14, -.03), (x, .14, .06), (x - .10, .14, -.03)], 'klinker')
flanke(b, BN, 0, HK, .17, 'klinker_g'); b.quader(-.14, .93, -.14, .14, HK - .56, .02, 'klinker_g', ohne='huo')
for s in (-1, 1):
    raster(b, *((.14, X_) if s > 0 else (-X_, -.14)), .93, HK - .56, -.10, 3, 5, rb=.05, sb=.026)

LW = bogen('gerade', -.90, .90, .95, 2.45)
b = og('og_wohn', loch=LW, breite=BN)      # Klinkerblock der 1920er: breites weißes Sprossenfenster bündig in der Wand, Rollschicht darüber
b.laibung(LW, .07, 'klinker'); raster(b, -.90, .90, .95, 2.45, -.04, 6, 3, rb=.055, sb=.026)
for x in (-.42, .42):
    b.quader(x - .045, 1.0, -.07, x + .045, 2.40, -.025, 'weiss', ohne='hou')
b.quader(-1.0, 2.45, 0, 1.0, 2.70, .018, 'klinker', ohne='h'); b.profil([(0, .86), (.05, .86), (.06, .92), (0, .955)], -.98, .98, 'klinker', enden=True); marke(b, HK, 'klinker')

# ====================================================================== Erdgeschoss Gründerzeit (4,7 m): Bandputz macht die Wandart
def eg(name, art, loch, breite=BF, gewicht=1, **meta):
    return K.teil(name, 'eg', art=art, loch=loch, rahmen=1, breite=breite, gewicht=gewicht, boden=1, **meta)


# Jeder Laden hat hinter dem Rahmen einen echten, einen halben Meter tiefen Schaufensterraum. Die Teile hier sind Vorlagen: Ware, Schild und Raumbild jeder Sorte setzt neue_laeden() nach dem Backen ein
NT = -.49                                 # Rückwand der Schaufenster; tiefer darf sie nicht liegen, sonst schneiden sich an der Hausecke zwei Läden
FENSTER = {}                              # Vorlage: (x0, x1, y0, y1, z der Scheibe), der Raum für die Ware
SCHILDFELD = {}                           # Vorlage: (x0, y0, x1, y1, z)


def nische(b, x0, x1, y0, y1, zv, brett=.05):
    """Schaufensterraum: heller Boden, Seiten, Decke und hinten der Blick in den Laden. Er steht acht Millimeter innerhalb der Öffnung, sonst flimmert er mit Laibung und Rahmen"""
    fern = (x0, x1, y0); x0, x1, y0, y1 = x0 + .008, x1 - .008, y0 + .008, y1 - .008
    b.viereck((x0, y0, zv), (x1, y0, zv), (x1, y0, NT), (x0, y0, NT), 'innen'); b.viereck((x0, y1, NT), (x1, y1, NT), (x1, y1, zv), (x0, y1, zv), 'innen')
    b.viereck((x0, y0, zv), (x0, y0, NT), (x0, y1, NT), (x0, y1, zv), 'innen'); b.viereck((x1, y0, NT), (x1, y0, zv), (x1, y1, zv), (x1, y1, NT), 'innen'); RE(b, x0, y0, x1, y1, NT, 'raum_w' if b.name == 'eg_laden_c' else 'raum')
    if b.name not in FENSTER:
        FENSTER[b.name] = (x0, x1, y0, y1, zv); n, h, bild = max(1, round((x1 - x0) / .9)), .38, FERNWARE[b.name]
        for j in range(len(bild)):       # Ware nur für das flache Fernbild; in der Nähe steht dort die echte
            RE(b, fern[0], fern[2] + j * h, fern[1], fern[2] + (j + 1) * h, zv - .10 - j * .05, 'fern_' + b.name)


def schildplatz(b, x0, y0, x1, y1, z):
    SCHILDFELD[b.name] = (x0, y0, x1, y1, z); RE(b, x0, y0, x1, y1, z, 'brett')


def schwelle(b, x0, x1, z=.03, h=.10, hinten=-.20):
    """Granitschwelle quer durch die ganze Öffnung, vorn vor der Wand und gerade bis aufs Pflaster"""
    b.quader(x0, 0, hinten, x1, h, z, 'granit', ohne='hu')


LX, LY = 1.16, 3.74
b = eg('eg_laden_a', 'laden', [(-LX, .03), (LX, .03), (LX, LY), (-LX, LY)])   # alte Ladenfront aus Holz: Pilaster, Brüstung, Tür rechts, Schildband, ausgefahrene Markise
sockelrand(b, 1.26)
for s in (-1, 1):
    kasten(b, s, 1.03, 1.24, 0, 3.10, -.08, .065, 'lack', ohne='huo'); kasten(b, s, 1.0, 1.27, 0, .30, -.02, .095, 'lack', ohne='hu')
b.quader(-1.27, 3.10, 0, 1.27, 3.58, .10, 'lack', ohne='h'); schildplatz(b, -1.16, 3.165, 1.16, 3.515, .108)
b.profil([(0, 3.58), (.10, 3.58), (.12, 3.62), (.19, 3.68), (.19, 3.73), (0, 3.76)], -1.31, 1.31, 'lack', enden=True); RE(b, -LX, 3.70, LX, LY + .02, -.01, 'lack')
b.quader(-1.03, .10, -.10, .24, .60, .03, 'lack', ohne='hlru'); b.quader(-1.03, .60, -.12, .24, .66, .05, 'lack', ohne='hlr'); nische(b, -1.03, .24, .66, 3.10, -.09); RE(b, .31, .12, 1.03, 3.10, -.24, 'raum')
for x in (-.98, -.38):
    RE(b, x, .17, x + .56, .53, .034, 'lack')
b.quader(.24, 0, -.24, .31, 3.10, -.02, 'lack', ohne='hou'); b.quader(-1.03, 2.54, -.08, .24, 2.61, -.02, 'lack', ohne='hlr'); b.quader(.31, 2.54, -.25, 1.03, 2.61, -.19, 'lack', ohne='hlr')
b.quader(.31, .12, -.25, .39, 2.54, -.205, 'lack', ohne='hou'); b.quader(.95, .12, -.25, 1.03, 2.54, -.205, 'lack', ohne='hou'); b.quader(.39, .12, -.25, .95, .62, -.205, 'lack', ohne='hlru'); b.quader(.39, 2.44, -.25, .95, 2.54, -.205, 'lack', ohne='hlro')
b.quader(-1.03, 0, -.10, .24, .10, .055, 'granit', ohne='hlru'); b.quader(.24, 0, -.26, 1.03, .12, .06, 'granit', ohne='hlru'); b.quader(.40, 1.05, -.20, .425, 1.35, -.13, 'alu', ohne='h')
markise(b, -1.24, 1.24, 3.00, .19, 2.52, 1.35, 'markise'); marke(b, HE)

b = eg('eg_laden_b', 'laden', [(-LX, .03), (LX, .03), (LX, LY), (-LX, LY)])   # später eingebauter Laden: große Scheiben in dunklem Aluminium, heller Leuchtkasten
sockelrand(b, LX)
b.laibung([(-LX, .03), (LX, .03), (LX, LY), (-LX, LY)], .16, 'putzw', unten=False)
b.quader(-LX, 3.06, -.16, LX, 3.72, .05, 'tafelw', ohne='h'); schildplatz(b, -1.06, 3.20, 1.06, 3.58, .058)
nische(b, -LX, .17, .17, 3.06, -.13); RE(b, .23, .10, LX, 3.06, -.13, 'raum')
for x, d in ((-LX + .035, .035), (.20, .035), (1.12, .035)):
    b.quader(x - d, .10, -.13, x + d, 3.06, -.07, 'anthrazit', ohne='hou')
schwelle(b, -LX, LX); b.quader(-LX, .10, -.13, .17, .17, -.075, 'anthrazit', ohne='hlr'); b.quader(-LX, 2.98, -.13, LX, 3.06, -.074, 'anthrazit', ohne='hlr'); b.quader(.235, 2.36, -.13, 1.085, 2.42, -.08, 'anthrazit', ohne='hlr'); b.quader(.235, .10, -.13, 1.085, .22, -.085, 'anthrazit', ohne='hlru')
b.quader(.29, .95, -.12, .315, 1.45, -.045, 'alu', ohne='h'); marke(b, HE)

CR, CK = 1.08, 2.52
LC = bogen('rund', -CR, CR, .03, CK, n=12)
b = eg('eg_laden_c', 'laden', LC)     # Bogenladen: großer Rundbogen mit Quadern und Schlussstein, dahinter eine Holzfront mit Oberlicht, die Tür links
sockelrand(b, 1.27)
b.zug([(.24, 0), (.24, .06), (.035, .06), (0, .03), (0, -.22)], offen(LC), 'stuck', zu=False); schlussstein(b, CK + CR - .06, CK + CR + .42, .22, .34, .16)
for s in (-1, 1):
    kasten(b, s, CR - .03, CR + .29, CK - .16, CK + .02, -.05, .10, 'stuck', ohne='h'); kasten(b, s, CR - .01, CR + .28, 0, SO + .003, 0, .095, 'granit', ohne='hu')
b.quader(-CR, CK - .24, -.22, CR, CK + .16, -.08, 'lack', ohne='hlr'); schildplatz(b, -1.0, CK - .19, 1.0, CK + .11, -.072)
b.flaeche([(CR * math.cos(t), CK + .16 + (CR - .15) * math.sin(t), -.20) for t in np.linspace(0, math.pi, 11)], 'glas')
for t in (math.pi * .25, math.pi * .5, math.pi * .75):
    vstab(b, (0, CK + .16), (CR * .97 * math.cos(t), CK + .16 + (CR - .18) * math.sin(t)), .05, -.19, 'lack')
nische(b, -.27, CR, .62, CK - .24, -.18); b.quader(-.27, .10, -.20, CR, .56, -.09, 'lack', ohne='hlru'); b.quader(-.27, .56, -.20, CR, .62, -.06, 'lack', ohne='hlr'); RE(b, -.99, .10, -.35, CK - .24, -.19, 'raum_w')
for x in (-CR + .045, -.31, CR - .045):
    b.quader(x - .045, .10, -.20, x + .045, CK - .24, -.10, 'lack', ohne='hou')
b.quader(-.99, .10, -.19, -.35, .62, -.14, 'lack', ohne='hlru'); b.quader(-.99, 2.16, -.19, -.35, 2.24, -.15, 'lack', ohne='hlr'); b.quader(-.44, .95, -.19, -.415, 1.35, -.10, 'gold', ohne='h'); schwelle(b, -CR, CR, z=.04); marke(b, HE)

LS = 1.12                                 # steinerner Laden: gerades Portal aus Werkstein ohne Bogen, bronzefarbenes Schildband, Tür links, Oberlicht mit kleinen Scheiben, eine Kugelleuchte
LSS = [(-LS, .03), (LS, .03), (LS, 3.66), (-LS, 3.66)]
b = eg('eg_laden_s', 'laden', LSS)
sockelrand(b, LS + .19)
b.zug([(.20, 0), (.20, .05), (.09, .05), (.09, .09), (.02, .09), (0, .07), (0, -.30)], offen(LSS), 'stuck_g', zu=False); gesimsstueck(b, LS + .20, 3.86, aus=.16, h=.12)
for s in (-1, 1):
    kasten(b, s, LS - .01, LS + .21, 0, SO + .003, 0, .125, 'granit', ohne='hu')
b.dreh([(.0, 0), (.07, .05), (.095, .12), (.07, .19), (.0, .24)], -(LS + .10), .20, 6, 'tafelw', y0=2.62); stange(b, (-(LS + .10), 2.60, .05), (-(LS + .10), 2.60, .22), .025, 'eisen')
b.quader(-LS, 3.24, -.30, LS, 3.66, -.03, 'anthrazit', ohne='hlro'); schildplatz(b, -1.04, 3.285, 1.04, 3.615, -.022)
nische(b, -.25, LS, .52, 2.70, -.22); raster(b, -LS, LS, 2.70, 3.24, -.22, 7, 1, mat='anthrazit', rb=.05, sb=.03); b.quader(-.26, .10, -.26, LS, .46, -.10, 'granit', ohne='hlu')
RE(b, -LS, .08, -.30, 2.70, -.25, 'raum')
for x, y0 in ((-LS + .03, .10), (-.28, .10), (LS - .03, .46)):
    b.quader(x - .03, y0, -.25, x + .03, 2.70, -.17, 'anthrazit', ohne='hou')
b.quader(-.25, .46, -.24, LS, .52, -.16, 'anthrazit', ohne='hlr'); b.quader(-LS + .06, .10, -.25, -.31, .34, -.20, 'anthrazit', ohne='hlru'); b.quader(-.40, .95, -.24, -.375, 1.55, -.14, 'alu', ohne='h'); schwelle(b, -LS, LS, z=.04, hinten=-.26); marke(b, HE)

SW = .94                                  # Schaufenster ohne Namen: Stichbogen über einer Steinbrüstung, Holzrahmen, kurze Markise; steht neben einem Laden mit Namen
LSF = bogen('segment', -SW, SW, .96, 3.30, .16, n=6)
b = eg('eg_schau', 'laden', LSF, neutral=1, sitz=5)
b.zug([(.18, 0), (.18, .045), (.04, .045), (0, .02), (0, -.17)], offen(LSF), 'stuck', zu=False); bank(b, 2 * SW, .96, aus=.13, h=.11, ueber=.18, tief=.17); schlussstein(b, 3.40, 3.86, .20, .29, .12)
nische(b, -SW, SW, .96, 3.46, -.16)
b.zug([(0, -.16), (0, -.10), (-.07, -.10), (-.07, -.16)], LSF, 'lack'); b.quader(-.03, .98, -.16, .03, 3.42, -.104, 'lack', ohne='hou'); b.quader(-SW, 2.62, -.16, SW, 2.69, -.095, 'lack', ohne='hlr')
markise(b, -1.02, 1.02, 3.16, .06, 2.80, .82, 'markise'); marke(b, HE)

# Erdgeschossfenster: hinter Quadern, unten Kellerfenster im Granitsockel
WE, E0, E1 = 1.16, 1.42, 3.58
LE = bogen('segment', -WE / 2, WE / 2, E0, E1 - .14, .14, n=6)


def keilbogen(b, w, yk, stich, ab, hoch, n=7, z=.035, mat='keil'):
    """Keilsteine über einem Stichbogen: ein geschlossener Fächer in der Farbe der Wand, die Fugen sind acht Millimeter breit und liegen auf einer dunkleren Rückplatte. ab: Abstand der Unterkante vom Bogen (Breite des Gewändes)"""
    r = (w * w + stich * stich) / (2 * stich); my = yk + stich - r; ri, ra = r + ab, r + ab + hoch; t = math.asin((w + ab) / ri) + .012
    P = lambda rr, a, z_: (rr * math.sin(a), my + rr * math.cos(a), z_); q = np.linspace(-t, t, n + 1)
    b.flaeche([P(ri, a, .008) for a in q] + [P(ra, a, .008) for a in q[::-1]], 'keil_f')
    for i in range(n):
        mitte = i == n // 2; f, h_, z_ = .004, ra + (.10 if mitte else 0), z + (.022 if mitte else 0); a0, a1 = q[i], q[i + 1]; o = b._insel(); br, ho = (a1 - a0) * ra, h_ - ri
        A, B, C, D = [P(rr, a + s * f / rr, z_) for rr, a, s in ((ri, a0, 1), (ri, a1, -1), (h_, a1, -1), (h_, a0, 1))]; A0, B0, C0, D0 = [(x, y, 0) for x, y, _ in (A, B, C, D)]
        b.viereck(A, B, C, D, mat, [(o + .05, .05), (o + .05 + br * .85, .05), (o + .05 + br, .05 + ho), (o, .05 + ho)])
        for p0, p1, p2, p3 in ((A0, B0, B, A), (B, B0, C0, C), (D, C, C0, D0), (A0, A, D, D0)):
            b.viereck(p0, p1, p2, p3, mat)


def kellerfenster(b):
    RE(b, -.36, .20, .36, .56, .081, 'dunkel'); b.zug([(.05, .07), (.05, .092), (0, .092), (0, .081)], [(-.36, .20), (.36, .20), (.36, .56), (-.36, .56)], 'granit')
    for i in range(5):
        vstab(b, (-.36 + (i + .5) * .144, .20), (-.36 + (i + .5) * .144, .56), .022, .083)


b = eg('eg_fenster', 'fenster', LE, sitz=5)   # sitz: nur ein Zeichen für die Seite, dass der Sockel hier nicht unterbrochen wird
b.zug([(.15, 0), (.15, .03), (0, .03), (0, -.20)], offen(LE), 'stuck', zu=False); bank(b, WE, E0, aus=.11, h=.10, ueber=.16, tief=.20); tfenster(b, LE, t=.18, teil=.70)
keilbogen(b, WE / 2, E1 - .14, .14, .152, .34); kellerfenster(b); marke(b, HE)

# Hoftor: hoher Rundbogen für Fuhrwerke, zweiflügeliges Holztor, verglastes Bogenfeld
TW, TK = 1.0, 2.86
LT = bogen('rund', -TW, TW, .03, TK, n=12)
b = eg('eg_tor', 'tuer', LT)
sockelrand(b, 1.30)
b.zug([(.27, 0), (.27, .06), (.20, .09), (.05, .09), (0, .05), (0, -.32)], offen(LT), 'stuck', zu=False); schlussstein(b, TK + TW - .08, TK + TW + .50, .26, .38, .20)
for s in (-1, 1):
    kasten(b, s, TW - .02, TW + .32, TK - .15, TK + .03, -.06, .13, 'stuck', ohne='h'); kasten(b, s, TW - .01, TW + .31, 0, SO + .003, 0, .12, 'granit', ohne='hu')
    b.dreh([(.15, 0), (.145, .10), (.115, .34), (.075, .42), (0, .45)], s * (TW - .05), .06, 8, 'granit')
    S2(b, s, [(0, .03, -.28), (TW, .03, -.28), (TW, TK - .06, -.28), (0, TK - .06, -.28)], 'tor')
b.quader(-TW, TK - .08, -.30, TW, TK + .10, -.20, 'lack', ohne='hlr'); b.quader(-.035, .03, -.28, .035, TK - .08, -.245, 'lack', ohne='hou')
b.flaeche([(TW * math.cos(t), TK + .10 + (TW - .10) * math.sin(t), -.29) for t in np.linspace(0, math.pi, 11)], 'glas')
for t in np.linspace(math.pi / 6, math.pi * 5 / 6, 5):
    vstab(b, (0, TK + .10), (TW * .98 * math.cos(t), TK + .10 + (TW - .13) * math.sin(t)), .055, -.28, 'lack')
b.quader(-TW, 0, -.32, TW, .03, .02, 'granit', ohne='hlru'); marke(b, HE)

DW, DH = .68, 3.18
LD = [(-DW, .03), (DW, .03), (DW, DH), (-DW, DH)]
b = eg('eg_tuer', 'tuer', LD, gewicht=.8)   # Haustür zwischen Pilastern, Oberlicht, gerade Verdachung auf Konsolen
sockelrand(b, 1.04)
b.zug([(.06, 0), (.06, .04), (0, .04), (0, -.26)], offen(LD), 'stuck', zu=False)
for s in (-1, 1):
    pilaster(b, s * (DW + .22), .24, .0, DH + .12, .11, fuss=.62, kopf=.18); konsole(b, s * (DW + .22), .16, [(0, DH + .42), (.22, DH + .42), (.22, DH + .34), (.17, DH + .24), (.12, DH + .12), (0, DH + .12)])
    S2(b, s, [(0, .14, -.22), (DW, .14, -.22), (DW, 2.42, -.22), (0, 2.42, -.22)], 'tuer')
b.quader(-DW, 2.42, -.24, DW, 2.54, -.15, 'lack', ohne='hlr'); RE(b, -DW, 2.54, DW, DH, -.23, 'glas'); b.quader(-.03, .14, -.22, .03, 2.42, -.19, 'lack', ohne='hou')
for i in range(3):
    b.quader(-.36 + i * .36 - .015, 2.54, -.23, -.36 + i * .36 + .015, DH, -.20, 'lack', ohne='hou')
b.quader(-DW - .36, 0, -.26, DW + .36, .14, .34, 'granit', ohne='hu'); gesimsstueck(b, DW + .44, DH + .42, aus=.27, h=.16); RE(b, -DW - .08, DH + .06, DW + .08, DH + .42, .03, 'stuck'); schlussstein(b, DH - .02, DH + .42, .18, .26, .12); marke(b, HE)

DB, DKB = .74, 2.62
LDB = bogen('segment', -DB, DB, .03, DKB, .20, n=8)
b = eg('eg_tuer_b', 'tuer', LDB, gewicht=.8)   # zweite Haustür: Stichbogen in einem Quaderrahmen, Bogengiebel darüber, verglaste Flügel hinter Eisenranken
sockelrand(b, DB + .36)
b.zug([(.10, 0), (.10, .05), (0, .03), (0, -.24)], offen(LDB), 'stuck', zu=False)
for s in (-1, 1):
    for i in range(6):                         # Quader im Wechsel lang und kurz
        kasten(b, s, DB + .10, DB + (.36 if i % 2 else .28), SO + i * .40, SO + i * .40 + .392, 0, .075, 'stuck', ohne='h')
    kasten(b, s, DB + .06, DB + .37, 0, SO + .003, 0, .10, 'granit', ohne='hu')
    S2(b, s, [(0, .14, -.22), (DB, .14, -.22), (DB, 1.02, -.22), (0, 1.02, -.22)], 'tuer_g'); S2(b, s, [(0, 1.02, -.225), (DB, 1.02, -.225), (DB, 2.30, -.225), (0, 2.30, -.225)], 'glas')
    for x0, x1, y0, y1 in ((.0, .09, 1.02, 2.30), (DB - .11, DB, 1.02, 2.30), (.09, DB - .11, 1.02, 1.10), (.09, DB - .11, 2.20, 2.30)):
        kasten(b, s, x0, x1, y0, y1, -.225, -.19, 'lack', ohne='h')
    for i in range(3):                         # Eisenstäbe mit Rauten vor dem Glas
        x = s * (.19 + i * .145); vstab(b, (x, 1.10), (x, 2.20), .018, -.195); b.flaeche([(x - .045, 1.65, -.186), (x, 1.53, -.186), (x + .045, 1.65, -.186), (x, 1.77, -.186)], 'eisen')
    konsole(b, s * (DB + .22), .17, [(0, 3.46), (.26, 3.46), (.26, 3.38), (.20, 3.28), (.12, 3.17), (0, 3.15)])
b.quader(-DB, 2.30, -.24, DB, 2.40, -.16, 'lack', ohne='hlr'); b.flaeche([(-DB, 2.40, -.225), (DB, 2.40, -.225)] + [(x, y, -.225) for x, y in LDB[2:]], 'glas')
b.quader(-DB - .30, 0, -.24, DB + .30, .14, .32, 'granit', ohne='hu'); schlussstein(b, DKB + .17, 3.18, .18, .26, .12)
gesimsstueck(b, DB + .48, 3.46, aus=.31, h=.13); segmentgiebel(b, DB + .48, 3.59, .40, aus=.30, d=.08); marke(b, HE)

RB = 2.72
LEB = bogen('rund', -.60, .60, 1.42, RB, n=10)
b = eg('eg_fenster_b', 'fenster', LEB, sitz=5)   # zweites Erdgeschossfenster: Rundbogen mit Kämpfern, unten ein niedriges Gitter
b.zug([(.17, 0), (.17, .045), (.03, .045), (0, .03), (0, -.20)], LEB[2:], 'stuck', zu=False); schlussstein(b, RB + .57, RB + .60 + .34, .17, .27, .12); bank(b, 1.20, 1.42, aus=.11, h=.10, ueber=.20, tief=.20); tfenster(b, LEB, t=.18, teil=.68)
for s in (-1, 1):
    kasten(b, s, .60, .77, 1.42, RB - .12, -.20, .03, 'stuck', ohne='huo'); kasten(b, s, .58, .81, RB - .13, RB + .01, -.20, .07, 'stuck', ohne='h')
for i in range(9):
    x = -.54 + i * .135; vstab(b, (x, 1.45), (x, 1.92 + (.07 if i % 2 else 0)), .02, .03)
b.quader(-.60, 1.86, .02, .60, 1.885, .05, 'eisen', ohne='hu'); b.quader(-.60, 1.50, .02, .60, 1.52, .045, 'eisen', ohne='hu')
RE(b, -.36, .20, .36, .56, .081, 'dunkel'); b.zug([(.05, .07), (.05, .092), (0, .092), (0, .081)], [(-.36, .20), (.36, .20), (.36, .56), (-.36, .56)], 'granit')
for i in range(5):
    vstab(b, (-.36 + (i + .5) * .144, .20), (-.36 + (i + .5) * .144, .56), .022, .083)
marke(b, HE)

# ====================================================================== Erdgeschoss Altstadt
PW, PK = .78, 2.42
LP = bogen('rund', -PW, PW, .03, PK, n=10)
b = eg('eg_portal', 'tuer', LP)            # Steinportal: Säulen auf Sockeln, Gebälk, Segmentgiebel mit Ranke
sockelrand(b, 1.32)
b.zug([(.16, 0), (.16, .06), (.03, .06), (0, .03), (0, -.30)], offen(LP), 'sandst', zu=False); schlussstein(b, PK + PW - .04, PK + PW + .16, .18, .22, .16, 'sandst')
for s in (-1, 1):
    kasten(b, s, .92, 1.33, 0, .72, 0, .40, 'sandst', ohne='hu'); kasten(b, s, .90, 1.34, .72, .80, 0, .43, 'sandst', ohne='h')
    kasten(b, s, .96, 1.30, .80, 3.0, 0, .05, 'sandst', ohne='huo'); saeule(b, s * 1.12, .21, .125, .80, 3.0)
    S2(b, s, [(0, .14, -.26), (PW, .14, -.26), (PW, 2.36, -.26), (0, 2.36, -.26)], 'tuer')
b.quader(-1.32, 3.0, 0, 1.32, 3.28, .36, 'sandst', ohne='ho'); gesimsstueck(b, 1.35, 3.28, aus=.46, h=.13, mat='sandst'); segmentgiebel(b, 1.35, 3.41, .56, aus=.44, d=.09, z=.12, mat='sandst', feld='sandst', n=10)
RE(b, -.52, 3.46, .52, 3.80, .135, 'ranke_p')
b.quader(-PW, 2.36, -.28, PW, 2.48, -.20, 'lack', ohne='hlr'); b.flaeche([(PW * math.cos(t), PK + PW * math.sin(t), -.27) for t in np.linspace(0.02, math.pi - .02, 9)], 'glas'); b.quader(-.03, .14, -.26, .03, 2.36, -.23, 'lack', ohne='hou')
for t in np.linspace(math.pi / 4, math.pi * 3 / 4, 3):
    vstab(b, (0, PK + .06), (PW * .97 * math.cos(t), PK + PW * .97 * math.sin(t)), .035, -.262)
b.quader(-PW - .1, 0, -.30, PW + .1, .14, .30, 'granit', ohne='hu'); marke(b, HEA, 'sandst')

LAE = bogen('segment', -.58, .58, 1.28, 2.92, .14, n=6)
b = eg('eg_altfenster', 'fenster', LAE, sitz=5)     # Erdgeschossfenster mit Steingewände und vorgewölbtem Korbgitter
b.zug([(.17, 0), (.17, .05), (0, .05), (0, -.16)], offen(LAE), 'sandst', zu=False); bank(b, 1.16, 1.28, aus=.13, h=.12, ueber=.20, mat='sandst', tief=.16); schlussstein(b, 3.0, 3.34, .17, .25, .10, 'sandst')
raster(b, -.58, .58, 1.28, 3.06, -.10, 2, 3)
for i in range(6):
    x = -.52 + i * .208
    b.quader(x - .011, 1.62, .115, x + .011, 2.96, .137, 'eisen', ohne='ou'); stange(b, (x, 1.33, .06), (x, 1.63, .126), .02, 'eisen')
for y in (1.62, 2.28, 2.94):
    b.quader(-.56, y - .014, .10, .56, y + .014, .13, 'eisen', ohne='h')
for s in (-1, 1):
    for y in (1.62, 2.94):
        kasten(b, s, .548, .572, y - .012, y + .012, 0, .12, 'eisen', ohne='hv')
marke(b, HEA, 'sandst')

AW, AK = 1.02, 2.72
LAR = bogen('rund', -AW, AW, 0, AK, n=12)
b = K.teil('arkade_bogen', 'arkade', breite=BF, loch=LAR, boden=1, voll=1)   # Laube: ein Bogen auf Pfeilern
ob = [(BF / 2, 0), (BF / 2, HEA), (-BF / 2, HEA), (-BF / 2, 0)]
bo = LAR[2:]
b.flaeche([(AW, 0, 0), (BF / 2, 0, 0), (BF / 2, AK, 0), (AW, AK, 0)], 'putzw_a'); b.flaeche([(-BF / 2, 0, 0), (-AW, 0, 0), (-AW, AK, 0), (-BF / 2, AK, 0)], 'putzw_a')
m_ = len(bo) // 2                          # Wand über dem Bogen: rechts und links je ein Fächer aus der oberen Ecke
for i in range(len(bo) - 1):
    (xa, ya), (xb, yb) = bo[i], bo[i + 1]; ex = BF / 2 if i < m_ else -BF / 2
    b.flaeche([(ex, HEA, 0), (xb, yb, 0), (xa, ya, 0)], 'putzw_a')
b.flaeche([(BF / 2, HEA, 0), (-BF / 2, HEA, 0), (0, AK + AW, 0)], 'putzw_a'); b.flaeche([(BF / 2, AK, 0), (BF / 2, HEA, 0), (AW, AK, 0)], 'putzw_a'); b.flaeche([(-BF / 2, AK, 0), (-AW, AK, 0), (-BF / 2, HEA, 0)], 'putzw_a')
b.zug([(.17, 0), (.17, .05), (0, .05), (0, -.50)], offen(LAR), 'sandst', zu=False); schlussstein(b, AK + AW - .04, AK + AW + .30, .18, .26, .12, 'sandst')
for s in (-1, 1):
    kasten(b, s, AW - .05, BF / 2, AK - .14, AK + .02, -.50, .09, 'sandst', ohne='hr'); kasten(b, s, AW - .04, BF / 2, 0, .60, -.50, .08, 'sandst', ohne='hur')
    S2(b, s, [(BF / 2, AK - .14, .09), (BF / 2, AK - .14, 0), (BF / 2, AK + .02, 0), (BF / 2, AK + .02, .09)], 'sandst'); S2(b, s, [(BF / 2, 0, .08), (BF / 2, 0, 0), (BF / 2, .60, 0), (BF / 2, .60, .08)], 'sandst')
    S2(b, s, [(BF / 2, 0, -.5), (AW, 0, -.5), (AW, AK, -.5), (BF / 2, AK, -.5)], 'putzw_g')

# ====================================================================== Erdgeschoss Neubau: ohne Granitstreifen am Fuß, er schwebte am Hang in der Wand. Rahmen-Teile, die Pfeiler dazwischen macht die Wandart (Platten oder Putz, scharf wie die Wand selbst)
def egn(name, art, loch, gewicht=1, **meta):
    return K.teil(name, 'eg', art=art, loch=loch, rahmen=1, breite=BN, gewicht=gewicht, boden=1, **meta)


def tiefe(b, L, z, mat='platte', unten=False):
    b.zug([(0, 0), (0, z)], L if unten else offen(L), mat, zu=unten)


XN, HL = 1.24, HEN - .42
LN = [(-XN, .03), (XN, .03), (XN, HL), (-XN, HL)]
b = egn('eg_nladen', 'laden', LN)         # Ladenzeile: Glas bis zum Boden, breites Schildband aus Metall, Tür rechts von der Mitte
tiefe(b, LN, -.30); b.quader(-XN, HL - .56, -.30, XN, HL, -.03, 'anthrazit', ohne='hlro'); schildplatz(b, -1.16, HL - .47, 1.16, HL - .09, -.022); YN = HL - .56
nische(b, -XN, .22, .12, YN, -.22); RE(b, .28, .06, XN, YN, -.24, 'raum'); schwelle(b, -XN, XN, h=.06, hinten=-.30); b.quader(-XN, YN - .08, -.26, XN, YN, -.18, 'anthrazit', ohne='hlr'); b.quader(-XN, .06, -.26, .22, .12, -.184, 'anthrazit', ohne='hlr')
for x in (-XN + .03, .25, 1.06, XN - .03):
    b.quader(x - .03, .06, -.26, x + .03, YN - .08, -.18, 'anthrazit', ohne='hou')
b.quader(.28, 2.24, -.25, 1.03, 2.30, -.19, 'anthrazit', ohne='hlr'); b.quader(.28, .06, -.25, 1.03, .18, -.20, 'anthrazit', ohne='hlru'); b.quader(.94, .9, -.24, .965, 1.5, -.14, 'alu', ohne='h'); marke(b, HEN, 'platte')

XT0, XT1, YT = -1.02, .52, 2.96
LT_ = [(XT0, .03), (XT1, .03), (XT1, YT), (XT0, YT)]
b = egn('eg_neingang', 'tuer', LT_)       # Hauseingang: zurückgesetzte Glastür unter einem dünnen Vordach, Klingeltafel rechts
tiefe(b, LT_, -.47); RE(b, XT0, .05, XT1, YT, -.44, 'glas_n'); schwelle(b, XT0, XT1, h=.05, hinten=-.46, z=.05)
for x, d in ((XT0 + .03, .03), (-.56, .03), (XT1 - .03, .03)):
    b.quader(x - d, .05, -.45, x + d, YT, -.39, 'anthrazit', ohne='hou')
b.quader(XT0, 2.28, -.45, XT1, 2.34, -.394, 'anthrazit', ohne='hlr'); b.quader(XT0, YT - .06, -.45, XT1, YT, -.394, 'anthrazit', ohne='hlro'); b.quader(-.53, .05, -.45, XT1 - .06, .20, -.395, 'anthrazit', ohne='hlru'); b.quader(-.44, .85, -.43, -.41, 1.55, -.32, 'alu', ohne='h')
b.quader(XT0 - .10, 3.04, 0, XT1 + .12, 3.13, 1.10, 'anthrazit', ohne='h'); b.quader(.74, 1.18, 0, 1.06, 1.72, .02, 'alu', ohne='h')
for i in range(8):
    RE(b, .79, 1.24 + i * .055, .93, 1.27 + i * .055, .022, 'pvc'); RE(b, .97, 1.245 + i * .055, 1.00, 1.265 + i * .055, .022, 'anthrazit')
marke(b, HEN, 'platte')

XP = 1.10
LP_ = [(-XP, .03), (XP, .03), (XP, 3.06), (-XP, 3.06)]
b = egn('eg_neingang_b', 'tuer', LP_)     # zweiter Eingang: breites Glasportal in tiefem Metallrahmen, Hausnummernlicht darüber
b.zug([(.05, 0), (.05, .09), (-.10, .09), (-.10, -.40)], offen(LP_), 'anthrazit', zu=False); RE(b, -XP + .10, .05, XP - .10, 2.96, -.40, 'glas_n'); schwelle(b, -XP, XP, h=.05, hinten=-.42, z=.10)
for x, d in ((-XP + .13, .03), (0, .045), (XP - .13, .03)):
    b.quader(x - d, .05, -.41, x + d, 2.96, -.35, 'alu', ohne='hou')
b.quader(-XP + .10, 2.26, -.41, XP - .10, 2.33, -.354, 'alu', ohne='hlr'); b.quader(-XP + .10, .05, -.41, XP - .10, .22, -.36, 'alu', ohne='hlru')
for s in (-1, 1):
    kasten(b, s, .10, .135, .80, 1.70, -.39, -.29, 'alu', ohne='h')
b.quader(-.30, 3.26, .0, .30, 3.48, .08, 'tafelw', ohne='h'); marke(b, HEN, 'platte')

LC_ = [(-.98, .03), (1.0, .03), (1.0, 2.74), (-.98, 2.74)]
b = egn('eg_neingang_c', 'tuer', LC_)     # dritter Eingang, fünfziger Jahre: Eichentür mit schrägen Glasschlitzen, daneben Glasbausteine, Gewände aus Terrazzo, dünnes geschwungenes Vordach aus Beton
b.zug([(.12, 0), (.12, .05), (0, .05), (0, -.24)], offen(LC_), 'terrazzo', zu=False); b.quader(-.98, .05, -.24, -.02, 2.74, -.17, 'eiche', ohne='hlruo'); b.quader(-.02, .05, -.24, .06, 2.74, -.13, 'eiche', ohne='hou')
for i in range(5):                         # versetzte Glasschlitze, je mit einer Holzleiste gerahmt
    y = .98 + i * .30; b.quader(-.80 + i * .035, y, -.168, -.22 + i * .035 - .10, y + .085, -.158, 'glas_n', ohne='hlruo'); b.quader(-.82 + i * .035, y - .03, -.17, -.30 + i * .035, y, -.145, 'eiche', ohne='h')
b.quader(-.115, .95, -.17, -.085, 1.45, -.09, 'gold', ohne='h'); RE(b, .06, .05, 1.0, 2.74, -.19, 'glasstein'); b.quader(-1.12, .0, -.24, 1.14, .05, .30, 'granit', ohne='hu')
q = [(0, 2.96), (.55, 2.93), (1.0, 2.98), (1.02, 3.03), (.55, 3.03), (0, 3.10)]; b.profil(q, -1.16, 1.18, 'beton', enden=True); b.quader(1.16, 1.15, 0, 1.38, 1.62, .018, 'gold', ohne='h')
for i in range(6):
    RE(b, 1.19, 1.21 + i * .06, 1.31, 1.24 + i * .06, .020, 'tafelw')
marke(b, HEN, 'platte')

LD_ = [(-.62, .03), (.62, .03), (.62, 2.82), (-.62, 2.82)]
b = egn('eg_neingang_d', 'tuer', LD_)     # vierter Eingang: gestrichene Tür in der Akzentfarbe mit langem Glasfeld, breiter glatter Rahmen, Briefkastenfeld daneben, Leuchte
b.zug([(.18, 0), (.18, .035), (0, .035), (0, -.20)], offen(LD_), 'pvc', zu=False); b.quader(-.62, .05, -.20, .62, 2.82, -.15, 'lack', ohne='hlruo'); RE(b, .10, .40, .40, 2.45, -.147, 'glas_n'); b.zug([(.03, -.15), (.03, -.13), (0, -.13), (0, -.147)], [(.10, .40), (.40, .40), (.40, 2.45), (.10, 2.45)], 'lack')
for y in (.75, 1.25, 1.75, 2.25):
    b.quader(-.54, y, -.15, -.02, y + .03, -.135, 'lack', ohne='h')
b.quader(-.054, .95, -.15, -.024, 1.55, -.07, 'alu', ohne='h'); b.quader(-.804, 0, -.20, .804, .05, .22, 'granit', ohne='hu'); b.quader(.92, .96, 0, 1.34, 1.66, .03, 'alu', ohne='h'); b.dreh([(.0, 0), (.10, .03), (.11, .09), (.05, .13), (.0, .13)], 0, .10, 9, 'tafelw', y0=3.12); b.quader(-.05, 3.15, 0, .05, 3.22, .06, 'alu', ohne='h')
for i in range(2):
    for j in range(4):
        x, y = .95 + i * .19, 1.0 + j * .16; RE(b, x, y, x + .17, y + .13, .032, 'pvc'); RE(b, x + .03, y + .085, x + .14, y + .10, .034, 'anthrazit')
marke(b, HEN, 'platte')

LG_ = [(-1.24, .03), (1.24, .03), (1.24, 2.72), (-1.24, 2.72)]
b = egn('eg_ntor', 'tor', LG_, gewicht=.16)    # Einfahrt zur Tiefgarage
tiefe(b, LG_, -.32); RE(b, -1.24, .04, 1.24, 2.72, -.318, 'dunkel')
for i in range(5):        # Sektionaltor: fünf glatte Felder mit Schattenfuge, darin je eine Sicke; das zweite von oben trägt drei Scheiben
    y0, y1 = .05 + i * .534, .05 + i * .534 + .522; b.quader(-1.24, y0, -.318, 1.24, y1, -.290, 'torblech', ohne='hlr')
    if i == 3:
        for x in (-.76, 0, .76):
            RE(b, x - .24, y0 + .13, x + .24, y1 - .13, -.2885, 'dunkel'); RE(b, x - .21, y0 + .16, x + .21, y1 - .16, -.287, 'glas_n')
    else:
        b.quader(-1.20, (y0 + y1) / 2 - .012, -.292, 1.20, (y0 + y1) / 2 + .012, -.284, 'torblech', ohne='hlr')
b.quader(-.14, .98, -.29, .14, 1.02, -.262, 'anthrazit', ohne='h'); schwelle(b, -1.24, 1.24, h=.04, hinten=-.30); marke(b, HEN, 'platte')

LF_ = [(-1.16, .82), (1.16, .82), (1.16, 3.22), (-1.16, 3.22)]
b = egn('eg_nfenster', 'fenster', LF_, gewicht=.8)   # Büro oder Praxis im Erdgeschoss: breites Fenster über einer Brüstung
tiefe(b, LF_, -.20); b.quader(-1.20, .76, -.20, 1.20, .82, .05, 'alu', ohne='h')
glasrahmen(b, LF_, .18, 'anthrazit', 'glas_n', teiler=((-.40, .03), (.40, .03)), quer=((2.66, .025, -1.11, 1.11),), rb=.05); marke(b, HEN, 'platte')

# ====================================================================== Erdgeschoss Kontorhaus
X_ = BN / 2 - .30
b = K.teil('eg_kladen', 'eg', art='laden', voll=1, breite=BN, gewicht=1, boden=1)  # Laden zwischen gestuften Klinkerpfeilern, oben kleine Scheiben, Tür rechts
for s in (-1, 1):
    kasten(b, s, X_, BN / 2, .0, HEK, -.30, .10, 'klinker_g', ohne='huor'); kasten(b, s, BN / 2 - .15, BN / 2, 0, HEK, .10, .21, 'klinker_g', ohne='huor'); kasten(b, s, X_ - .03, BN / 2, 0, .504, -.30, .24, 'granit', ohne='hur')
flanke(b, BN, .5, HEK, .21, 'klinker_g'); flanke(b, BN, 0, .504, .24, 'granit'); RE(b, -X_, HEK - .62, X_, HEK, .04, 'klinker_g'); b.quader(-X_, HEK - .84, -.30, X_, HEK - .62, .07, 'klinker', ohne='hlr')
Y_ = HEK - .84
raster(b, -X_, X_, 2.86, Y_, -.18, 6, 2, rb=.05, sb=.026); b.quader(-X_, 2.46, -.22, X_, 2.86, -.10, 'lack', ohne='hlr'); schildplatz(b, -1.06, 2.49, 1.06, 2.83, -.092)
nische(b, -X_, .20, .56, 2.46, -.20); b.quader(-X_, 0, -.24, .20, .50, -.10, 'klinker', ohne='hlru'); b.quader(-X_, .50, -.24, .20, .56, -.06, 'granit', ohne='hlr'); RE(b, .20, .08, X_, 2.46, -.21, 'raum')
for x in (-X_ + .03, -.44, .20, X_ - .03):
    b.quader(x - .03, .08 if x > .1 else .56, -.21, x + .03, 2.46, -.14, 'weiss', ohne='hou')
b.quader(.23, .08, -.21, X_ - .06, .62, -.16, 'weiss', ohne='hlru'); b.quader(.30, .95, -.20, .325, 1.35, -.11, 'gold', ohne='h'); b.quader(.17, 0, -.22, X_, .08, .25, 'granit', ohne='hlru')

b = K.teil('eg_ktor', 'eg', art='tuer', voll=1, breite=BN, gewicht=1, boden=1)     # Portal: dreifach gestufter Klinkerbogen, grün gestrichene Tür mit Rauten, Laterne
def spitz(w, yk, n=8):
    return bogen('spitz', -w, w, 0, yk, stich=w * 1.15, n=n)[1:] + bogen('spitz', -w, w, 0, yk, stich=w * 1.15, n=n)[:1]
A_, B_, C_ = spitz(1.02, 2.40), spitz(.86, 2.40), spitz(.70, 2.40)
ob = [(BN / 2, 0), (BN / 2, 2.40), (BN / 2, HEK), (0, HEK), (-BN / 2, HEK), (-BN / 2, 2.40), (-BN / 2, 0)]
re = A_[:len(A_) // 2 + 1]; li = A_[len(A_) // 2:]
b.flaeche([(x, y, .10) for x, y in [(1.02, 0), (BN / 2, 0), (BN / 2, HEK), (0, HEK)] + re[1:][::-1]], 'klinker_g'); b.flaeche([(x, y, .10) for x, y in [(-1.02, 0)] + li[:-1][::-1] + [(0, HEK), (-BN / 2, HEK), (-BN / 2, 0)]], 'klinker_g')
flanke(b, BN, 0, HEK, .10, 'klinker_g'); b.zug([(0, .10), (0, -.04), (-.16, -.04), (-.16, -.18), (-.32, -.18), (-.32, -.34)], A_, 'klinker', zu=False)
b.flaeche([(x, y, -.33) for x, y in [(-.70, .12), (.70, .12), (.70, 2.30), (-.70, 2.30)]], 'tuer'); b.quader(-.70, 2.30, -.34, .70, 2.42, -.26, 'lack', ohne='hlr')
b.flaeche([(x, y, -.33) for x, y in [(-.70, 2.42), (.70, 2.42)] + C_[2:-2]], 'glas'); b.quader(-.03, .12, -.33, .03, 2.30, -.30, 'lack', ohne='hou'); b.quader(-.02, 2.42, -.33, .02, 3.16, -.30, 'lack', ohne='hou')
b.quader(-1.0, 0, -.34, 1.0, .12, .34, 'granit', ohne='hu'); b.quader(-.09, 3.86, .10, .09, 4.24, .30, 'glas', ohne='h'); b.quader(-.12, 4.24, .08, .12, 4.32, .33, 'kupfer', ohne='h'); b.quader(-.11, 3.82, .08, .11, 3.86, .32, 'kupfer', ohne='h')

b = K.teil('eg_ktuer', 'eg', art='tuer', voll=1, breite=BN, gewicht=1, boden=1)    # zweite Tür: gerader Sturz, seitlich Klinkerrippen, weiß gerahmtes Oberlicht mit Sprossen, Stufen
b.quader(-BN / 2, 0, -.30, -.78, HEK, .08, 'klinker_g', ohne='hulo'); b.quader(.78, 0, -.30, BN / 2, HEK, .08, 'klinker_g', ohne='huro'); b.quader(-.78, 3.20, -.30, .78, HEK, .08, 'klinker_g', ohne='hlro'); flanke(b, BN, 0, HEK, .08, 'klinker_g')
for s in (-1, 1):
    for i in range(3):
        kasten(b, s, .86 + i * .17, .95 + i * .17, .14, 3.62, .08, .14, 'klinker', ohne='h')
    S2(b, s, [(0, .28, -.28), (.70, .28, -.28), (.70, 2.42, -.28), (0, 2.42, -.28)], 'tuer'); kasten(b, s, .70, .78, .28, 3.20, -.29, -.20, 'weiss', ohne='hou')
b.quader(-1.40, 3.62, .08, 1.40, 3.76, .18, 'klinker', ohne='h'); b.quader(-.70, 2.42, -.29, .70, 2.52, -.20, 'weiss', ohne='hlr'); raster(b, -.70, .70, 2.52, 3.20, -.24, 5, 2, rb=.04, sb=.024); b.quader(-.03, .28, -.28, .03, 2.42, -.25, 'lack', ohne='hou')
b.quader(-.95, 0, -.30, .95, .14, .62, 'granit', ohne='hu'); b.quader(-.86, .14, -.30, .86, .28, .32, 'granit', ohne='hu')

# ====================================================================== Bänder
b = K.teil('sims', 'sims', breite=1.35)   # Hauptgesims: Architrav, Fries, Konsolen, weit vortretende Platte, Rinne aus Zink
b.profil([(0, -.80), (.059, -.80), (.059, -.71), (.022, -.69), (.022, -.40), (.10, -.33), (.10, -.29), (.50, -.27), (.50, -.15), (.56, -.08), (.60, 0)], 0, 1.35, 'stuck_g')
b.viereck((0, 0, .60), (1.35, 0, .60), (1.35, .05, 0), (0, .05, 0), 'zink')
for i in range(3):
    konsole(b, (i + .5) * .45, .14, [(0, -.285), (.42, -.275), (.42, -.36), (.34, -.41), (.20, -.43), (.12, -.55), (.059, -.62), (0, -.63)], 'stuck_g')

b = K.teil('lauf_gurt', 'lauf', breite=BF)  # Gurtgesims
b.profil([(0, -.15), (.045, -.15), (.055, -.09), (.13, -.03), (.15, .01), (.15, .06), (0, .10)], 0, BF, 'stuck_g')

b = K.teil('sockel', 'sockel', breite=1.5, boden=1)
b.profil([(0, -.9), (.07, -.9), (.07, SO - .012), (.058, SO), (0, SO)], 0, 1.5, 'granit_s')   # reicht neunzig Zentimeter in den Boden: am Hang steht das Haus auf Granit statt auf einem Streifen Wand

b = K.teil('sockel_n', 'sockel', breite=1.5, boden=1)   # Neubauten: niedriger Granitsockel unter den Fensterbänken, ebenfalls bis in den Boden
b.profil([(0, -.9), (.032, -.9), (.032, .39), (.02, .42), (0, .42)], 0, 1.5, 'granit_s')

b = K.teil('sims_alt', 'sims', breite=1.5)  # Barock: gezogene Hohlkehle, Rinne davor
b.profil([(0, -.52), (.04, -.52), (.04, -.44), (.08, -.40), (.11, -.28), (.20, -.17), (.32, -.12), (.32, -.05), (.36, 0)], 0, 1.5, 'weissp')
RI = [(.35 + .08 - .08 * math.cos(t), .03 - .08 * math.sin(t)) for t in np.linspace(0, math.pi, 6)]
b.profil(RI, 0, 1.5, 'zink'); b.profil([(z, y - .006) for z, y in RI][::-1], 0, 1.5, 'zink'); b.viereck((0, 0, .36), (1.5, 0, .36), (1.5, .04, 0), (0, .04, 0), 'zink')

ATT = .72                                   # Brüstung des Flachdachs
b = K.teil('sims_neu', 'sims', breite=1.6)  # Attikablech auf der Brüstung
b.profil([(.0, ATT - .10), (.035, ATT - .10), (.035, ATT + .012), (-.30, ATT + .03)], 0, 1.6, 'zink'); b.viereck((1.6, ATT - .05, -.30), (0, ATT - .05, -.30), (0, ATT + .03, -.30), (1.6, ATT + .03, -.30), 'zink')

b = K.teil('sims_nord', 'sims', breite=1.2) # Klinkergesims: Zahnschnitt aus Köpfen, zwei Schichten, Kupferrinne
b.profil([(0, -.52), (.03, -.52), (.03, -.44), (0, -.44)], 0, 1.2, 'klinker'); b.profil([(0, -.22), (.12, -.22), (.12, -.12), (.174, -.12), (.174, 0), (0, 0)], 0, 1.2, 'klinker')
for i in range(5):
    x = (i + .5) * .24; b.quader(x - .06, -.38, 0, x + .06, -.22, .11, 'klinker', ohne='ho')
RI = [(.17 + .075 - .075 * math.cos(t), .03 - .075 * math.sin(t)) for t in np.linspace(0, math.pi, 6)]
b.profil(RI, 0, 1.2, 'kupfer'); b.profil([(z, y - .006) for z, y in RI][::-1], 0, 1.2, 'kupfer')

b = K.teil('lauf_klinker', 'lauf', breite=1.45)  # Rollschicht als Gurt am Klinkerbau
b.profil([(0, -.13), (.045, -.13), (.045, .09), (0, .11)], 0, 1.45, 'klinker')

# ---------- Zwerchgiebel mit Voluten auf der Schauseite: als Krone, auf die Hausbreite gedehnt (nur das Mittelstück ist gebaut) ----------
KB = 17.
b = K.teil('krone_giebel', 'krone', breite=KB)
M_ = KB / 2
rechts = [(2.74, 0), (2.74, .22), (2.52, .30), (2.26, .52), (2.02, .92), (1.86, 1.42), (1.72, 1.86), (1.72, 2.0)]
b.flaeche([(M_ - 2.74, 0, .05), (M_ + 2.74, 0, .05)] + [(M_ + x, y, .05) for x, y in rechts[1:]] + [(M_ - x, y, .05) for x, y in rechts[1:]][::-1], 'putzw_g')
oben = [(1.42, 2.16), (1.42, 2.30), (1.22, 2.44), (1.04, 2.72), (.96, 3.02)]
b.flaeche([(M_ + x, y, .05) for x, y in oben] + [(M_ - x, y, .05) for x, y in oben][::-1], 'putzw_g')
for kurve in (rechts[1:], oben[1:]):        # Deckleiste auf den Schwüngen
    for s in (-1, 1):
        o_, t_ = b._insel(), 0.
        for k_, ((xa, ya), (xb, yb)) in enumerate(zip(kurve, kurve[1:])):
            l = math.hypot(xb - xa, yb - ya); nx, ny = (yb - ya) / l, -(xb - xa) / l; vz = .12 + .003 * (k_ % 2)
            for pa, pb, v0, h in ((((0, vz), (0, vz)), ((.07, vz), (.07, vz)), 0, .07), (((.07, vz), (.07, vz)), ((.07, -.32), (.07, -.32)), .07, .44)):
                A = (xa + nx * pa[0][0], ya + ny * pa[0][0], pa[0][1]); B = (xb + nx * pa[0][0], yb + ny * pa[0][0], pa[0][1]); C = (xb + nx * pb[0][0], yb + ny * pb[0][0], pb[0][1]); D = (xa + nx * pb[0][0], ya + ny * pb[0][0], pb[0][1])
                q = [A, B, C, D]; uv = [(o_ + t_, v0), (o_ + t_ + l, v0), (o_ + t_ + l, v0 + h), (o_ + t_, v0 + h)]
                q = [(M_ + s * x, y, z) for x, y, z in q]
                b.flaeche(q[::-1] if s > 0 else q, 'stuck_g', uv[::-1] if s > 0 else uv)
            t_ += l
def gsk(y, gx, aus, h, mat='stuck_g'):
    b.profil([(.05, y), (.09, y), (.10, y + h * .3), (aus, y + h * .55), (aus, y + h), (-.32, y + h)], M_ - gx, M_ + gx, mat, enden=True)
gsk(1.98, 1.84, .22, .18); gsk(3.0, 1.08, .20, .15); gsk(-.02, 2.80, .12, .10)
s_ = .42; r_ = (1.05 ** 2 + s_ ** 2) / (2 * s_); w_ = math.asin(1.05 / r_)      # Bogengiebel obenauf mit Kugel
q_ = [(r_ * math.sin(t), 3.15 + s_ - r_ + r_ * math.cos(t)) for t in np.linspace(-w_, w_, 9)]
b.flaeche([(M_ - 1.05, 3.15, .06), (M_ + 1.05, 3.15, .06)] + [(M_ + x, y, .06) for x, y in q_[1:-1]][::-1], 'stuck_g')
for (xa, ya), (xb, yb) in zip(q_, q_[1:]):
    b.viereck((M_ + xa, ya, .16), (M_ + xb, yb, .16), (M_ + xb, yb + .08, .16), (M_ + xa, ya + .08, .16), 'stuck_g'); b.viereck((M_ + xa, ya + .08, .16), (M_ + xb, yb + .08, .16), (M_ + xb, yb + .08, -.32), (M_ + xa, ya + .08, -.32), 'stuck_g'); b.viereck((M_ + xa, ya, .06), (M_ + xb, yb, .06), (M_ + xb, yb, .16), (M_ + xa, ya, .16), 'stuck_g')
b.dreh([(.09, 0), (.06, .10), (.15, .24), (.16, .32), (.10, .44), (.0, .50)], M_, -.05, 7, 'stuck_g', y0=3.62)
for x in (-.62, .62):                       # zwei Rundbogenfenster, rund umrahmt; das Glas liegt vor der Putzfläche, das Gewände steht davor
    L_ = [(M_ + x + px, py) for px, py in bogen('rund', -.36, .36, .42, 1.32, n=8)]
    b.flaeche([(px, py, .058) for px, py in L_], 'glas'); b.zug([(.11, .05), (.11, .11), (0, .11), (0, .06)], L_, 'stuck_g'); b.quader(M_ + x - .025, .42, .058, M_ + x + .025, 1.66, .075, 'weiss', ohne='hou'); b.quader(M_ + x - .36, 1.27, .058, M_ + x + .36, 1.33, .08, 'weiss', ohne='hlr')
for s in (-1, 1):                           # Wangen und Dach des Giebelhauses hinter der Blende, laufen ins Hauptdach
    x = M_ + s * 1.55; q = [(x, 0, -.3), (x, 0, -5.), (x, 1.98, -5.), (x, 1.98, -.3)]; b.flaeche(q if s > 0 else q[::-1], 'putzw_g')
    q = [(M_ + s * 1.62, 1.92, -.3), (M_ + s * 1.62, 1.92, -5.4), (M_, 2.92, -5.4), (M_, 2.92, -.3)]; b.flaeche(q if s > 0 else q[::-1], 'zink')
q = [(M_ - 2.74, 0, -.32), (M_ + 2.74, 0, -.32)] + [(M_ + x, y, -.32) for x, y in rechts[1:] + oben] + [(M_ - x, y, -.32) for x, y in rechts[1:] + oben][::-1]; b.flaeche(q[::-1], 'putzw_g')

# ====================================================================== Dach
TOPF = [(.10, 0), (.082, .30), (.062, .305), (.058, .20)]


def toepfe(b, xs, y):
    """Tontöpfe mit offener, rußschwarzer Mündung"""
    for i, x in enumerate(xs):
        h = (1., 1.22, .9, 1.1, 1.)[i % 5]
        b.dreh([(r_, yy * h) for r_, yy in TOPF], x, 0, 7, 'ton', y0=y); b.dreh([(.060, .21 * h), (.0, .21 * h)], x, 0, 7, 'dunkel', y0=y)
b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=2, nur='schraeg')     # langer gemauerter Schornsteinzug
b.quader(-1.05, -1.6, -.24, 1.05, 1.55, .24, 'kaminz', ohne='uo'); b.quader(-1.13, 1.55, -.32, 1.13, 1.70, .32, 'beton', ohne='')
toepfe(b, [-.80 + i * .40 for i in range(5)], 1.70)
b = K.teil('dach_kamin_k', 'dach', art='kamin', gewicht=1, nur='schraeg')
b.quader(-.34, -1.4, -.28, .34, 1.35, .28, 'kaminz', ohne='uo'); b.quader(-.40, 1.35, -.34, .40, 1.46, .34, 'beton'); toepfe(b, [.14], 1.46); b.dreh([(.075, 0), (.075, .42)], -.14, 0, 7, 'zink', y0=1.46); b.dreh([(.0, .44), (.15, .44), (.0, .58)], -.14, 0, 7, 'zink', y0=1.46)

b = K.teil('dach_kamin_w', 'dach', art='kamin', gewicht=2, brandwand=1)     # langer Zug auf der Brandwand zwischen zwei Häusern: x quer zur Wand, z an ihr entlang
b.quader(-.24, -.5, -1.30, .24, 1.15, 1.30, 'kaminz', ohne='uo'); b.quader(-.32, 1.15, -1.38, .32, 1.29, 1.38, 'beton', ohne='')
for i in range(6):
    h_ = (1., 1.22, .9, 1.1, 1., 1.15)[i]
    b.dreh([(r_, yy * h_) for r_, yy in TOPF], 0, -1.05 + i * .42, 7, 'ton', y0=1.29); b.dreh([(.060, .21 * h_), (.0, .21 * h_)], 0, -1.05 + i * .42, 7, 'dunkel', y0=1.29)
KZ, KR = -1.25, 1.42                       # Eckturm über der abgeschrägten Hausecke: achteckige Trommel, Kupferhaube, Laterne
b = K.teil('eckkuppel', 'eckkuppel', anteil=.6)
b.dreh([(KR + .16, -.12), (KR + .16, .10), (KR, .16), (KR, 1.72), (KR + .10, 1.78), (KR + .24, 1.90), (KR + .24, 2.02), (KR + .02, 2.06)], 0, KZ, 8, 'putzw')
b.dreh([(KR + .06, 2.04), (KR - .02, 2.40), (KR - .06, 2.95), (KR - .26, 3.55), (KR - .66, 4.05), (KR - 1.02, 4.32), (.32, 4.42)], 0, KZ, 8, 'kupfer')
b.dreh([(.28, 4.42), (.28, 5.0)], 0, KZ, 8, 'weissp'); b.dreh([(.40, 5.0), (.36, 5.14), (.16, 5.42), (.05, 5.85), (.0, 6.5)], 0, KZ, 8, 'kupfer')
for w_ in (-math.pi / 4, 0, math.pi / 4):  # Fenster der Trommel auf den drei Seiten zur Straße
    c_, s_ = math.cos(w_ + math.pi / 8), math.sin(w_ + math.pi / 8); ap = KR * math.cos(math.pi / 8)
    P_ = lambda x, y, z: (x * c_ + (ap + z) * s_, y, KZ - x * s_ + (ap + z) * c_)
    b.flaeche([P_(-.34, .50, .012), P_(.34, .50, .012), P_(.34, 1.50, .012), P_(-.34, 1.50, .012)], 'weiss'); b.flaeche([P_(-.27, .57, .020), P_(.27, .57, .020), P_(.27, 1.43, .020), P_(-.27, 1.43, .020)], 'glas'); b.flaeche([P_(-.025, .57, .026), P_(.025, .57, .026), P_(.025, 1.43, .026), P_(-.025, 1.43, .026)], 'weiss')

WG, HGB = .92, 1.04
b = K.teil('dach_gaube', 'dach', art='gaube', gewicht=1, dachton=1, kern=[[-.61, 0], [.61, 0], [.71, 1.42], [.40, 1.70], [-.40, 1.70], [-.71, 1.42]])   # stehende Gaube mit Blechbogen: Ursprung auf der Dachfläche, der Körper läuft ins Dach
LG = bogen('gerade', -WG / 2, WG / 2, .25, .25 + HGB); GX, GO, TG = WG / 2 + .15, .25 + HGB + .10, math.tan(R(20))
for s in (-1, 1):
    S2(b, s, [(GX - .004, -.6, 0), (GX - .004, .9, -2.6), (GX - .004, GO, -2.6), (GX - .004, GO, 0)], 'zink'); kasten(b, s, WG / 2, GX, -.6, GO, -.05, .02, 'weissp', ohne='hou')
RE(b, -WG / 2, -.6, WG / 2, .25, 0, 'weissp'); RE(b, -WG / 2, .25 + HGB, WG / 2, GO, .02, 'weissp'); b.fenster(LG, .04, 'weiss', 'glas', nx=2, ny=2)
s_ = .30; r_ = ((GX + .10) ** 2 + s_ ** 2) / (2 * s_); w_ = math.asin((GX + .10) / r_); q_ = [(r_ * math.sin(t), GO + s_ - r_ + r_ * math.cos(t)) for t in np.linspace(-w_, w_, 7)]
b.flaeche([(x, y, .03) for x, y in q_][::-1], 'weissp')
for (xa, ya), (xb, yb) in zip(q_, q_[1:]):
    b.viereck((xa, ya, .15), (xb, yb, .15), (xb, yb + .06, .15), (xa, ya + .06, .15), 'zink'); b.viereck((xa, ya + .06, .15), (xb, yb + .06, .15), (xb, yb + .06, -3.1), (xa, ya + .06, -3.1), 'zink'); b.viereck((xa, ya, .03), (xb, yb, .03), (xb, yb, .15), (xa, ya, .15), 'zink')

b = K.teil('dach_technik', 'dach', art='technik', gewicht=1, nur='flach')   # Aufzugskopf mit Lüftungsgerät daneben
b.quader(-1.5, -.1, -1.2, 1.5, 2.3, 1.2, 'putzw_g', ohne='u'); b.quader(-1.58, 2.3, -1.28, 1.58, 2.42, 1.28, 'zink', ohne='u'); RE(b, .5, 0, 1.3, 2.0, 1.205, 'lamelle')
b = K.teil('dach_luefter', 'dach', art='technik', gewicht=1.4, nur='flach')
b.quader(-.95, .15, -.45, .95, 1.10, .45, 'alu', ohne='u'); b.quader(-.95, -.1, -.40, -.80, .15, .40, 'dunkel', ohne='uo'); b.quader(.80, -.1, -.40, .95, .15, .40, 'dunkel', ohne='uo'); b.quader(-.85, .25, .45, .85, 1.0, .47, 'lamelle', ohne='h')
b.dreh([(.36, 1.10), (.36, 1.18), (.0, 1.18)], -.42, 0, 8, 'dunkel'); b.dreh([(.36, 1.10), (.36, 1.18), (.0, 1.18)], .42, 0, 8, 'dunkel')

# ====================================================================== Anbauten: Fallrohr, Ausleger, das Leben hinter den Fenstern
NISCHE = [(-.9, -.4), (.9, -.4), (.9, 3.4), (-.9, 3.4)]
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.4)
b.dreh([(.055, 0), (.055, 3.0)], 0, .085, 6, 'zink')
for y in (.42, 1.02, 1.62, 2.22, 2.82):
    b.quader(-.066, y, .02, .066, y + .008, .148, 'zink', ohne='h')
b = K.teil('anbau_ausleger', 'anbau', platz='grenze', hoehe=3.35, anteil=.13, geschosse='eg')   # Nasenschild am Eisenarm
b.quader(-.018, .30, 0, .018, .335, .86, 'eisen', ohne='h'); stange(b, (0, -.10, .02), (0, .30, .62), .022, 'eisen'); b.quader(-.03, -.14, 0, .03, .40, .02, 'eisen', ohne='h')
for s in (-1, 1):
    rund = lambda r_, x_, n_, zack=1.: [(s * x_, .03 + r_ * (zack if i % 2 else 1) * math.sin(math.pi * 2 * i / n_), .52 + r_ * (zack if i % 2 else 1) * math.cos(math.pi * 2 * i / n_)) for i in range(n_)][::-s]
    b.flaeche(rund(.24, .022, 12), 'gold'); b.flaeche(rund(.205, .026, 12), 'lack'); b.flaeche(rund(.13, .030, 16, .55), 'gold')   # vergoldeter Rand und Stern
b = K.teil('anbau_store', 'anbau', platz='mitte', dehnen=1, hoehe=0, anteil=.16, geschosse='og', loch=NISCHE)
RE(b, -.72, 1.95, .72, 3.30, -.1875, 'store')
b = K.teil('anbau_gardine', 'anbau', platz='mitte', dehnen=1, hoehe=0, anteil=.34, geschosse='og', loch=NISCHE)
RE(b, -.72, .10, .72, 3.30, -.186, 'gardine')
b = K.teil('anbau_gardine_h', 'anbau', platz='mitte', dehnen=1, hoehe=0, anteil=.2, geschosse='og', loch=NISCHE)
RE(b, -.72, .10, -.10, 3.30, -.1865, 'gardine')

# ====================================================================== Schilder, Farbfelder und Musterblatt. Das Blatt wird mitgebacken, aber nicht aufgestellt: aus ihm holen sich die Läden nach dem Backen Ware, Raumbild und Farben
F_ = {'weiss': (.80, .80, .77), 'creme': (.68, .66, .55), 'rot': (.16, .018, .024), 'gruen': (.020, .050, .036), 'blau': (.020, .038, .085), 'holz': (.10, .045, .022), 'nacht': (.022, .022, .024), 'wein': (.09, .014, .022), 'rosa': (.70, .52, .46), 'petrol': (.018, .085, .090), 'orange': (.50, .16, .025), 'grau': (.24, .25, .25),
      's_gold': (.80, .62, .22), 's_hell': (.82, .79, .70), 's_rot': (.55, .02, .025), 's_gruen': (.03, .12, .05), 's_braun': (.14, .05, .03), 's_blau': (.02, .06, .22), 's_nacht': (.03, .03, .035), 's_brett': (.38, .24, .13)}
for n_, f_ in F_.items():
    K.farbton('f_' + n_, f_, rau=.36, schmutz=.12, var=.05, dichte=.5)
SCHILDER = {   # Name: (Wort, Grund, Schrift)
    'buch': ('BUCHHANDLUNG', 'nacht', 's_gold'), 'baeckerei': ('BÄCKEREI', 'holz', 's_gold'), 'mode': ('MODE', 'nacht', 's_hell'),
    'blumen': ('BLUMEN', 'creme', 's_gruen'), 'apotheke': ('APOTHEKE', 'weiss', 's_rot'), 'cafe': ('CAFÉ', 'rot', 's_hell'), 'wein': ('WEINHANDEL', 'wein', 's_gold'), 'sport': ('SPORT', 'orange', 's_hell'), 'boutique': ('BOUTIQUE', 'nacht', 's_hell'), 'schuhe': ('SCHUHE', 'weiss', 's_braun'),
    'konditorei': ('KONDITOREI', 'rosa', 's_braun'), 'restaurant': ('RESTAURANT', 'gruen', 's_gold'), 'galerie': ('GALERIE', 'grau', 's_hell'), 'hotel': ('HOTEL', 'blau', 's_gold'), 'bistro': ('BISTRO', 'orange', 's_hell'), 'antik': ('ANTIK', 'holz', 's_gold'),
    'salon': ('SALON', 'petrol', 's_hell'), 'bar': ('BAR', 'nacht', 's_gold'), 'optika': ('OPTIKA', 'weiss', 's_blau'),
    'pekarna': ('PEKÁRNA', 'holz', 's_gold'), 'kvetiny': ('KVĚTINY', 'creme', 's_gruen'), 'lekarna': ('LÉKÁRNA', 'weiss', 's_gruen'), 'kavarna': ('KAVÁRNA', 'rot', 's_hell'), 'knihy': ('KNIHY', 'nacht', 's_gold'), 'vinoteka': ('VINOTÉKA', 'wein', 's_gold'), 'restaurace': ('RESTAURACE', 'gruen', 's_gold'),
    'optik': ('OPTIK', 'weiss', 's_blau'), 'schmuck': ('SCHMUCK', 'nacht', 's_gold'), 'feinkost': ('FEINKOST', 'gruen', 's_hell'), 'teehaus': ('TEEHAUS', 'petrol', 's_gold'), 'schreibwaren': ('SCHREIBWAREN', 'rot', 's_hell'), 'reisebuero': ('REISEBÜRO', 'blau', 's_hell'), 'friseur': ('FRISEUR', 'grau', 's_hell'),
    'pekseg': ('PÉKSÉG', 'holz', 's_gold'), 'virag': ('VIRÁG', 'creme', 's_gruen'), 'patika': ('PATIKA', 'weiss', 's_gruen'), 'kavehaz': ('KÁVÉHÁZ', 'rot', 's_hell'), 'konyvek': ('KÖNYVEK', 'nacht', 's_gold'), 'borbolt': ('BORBOLT', 'wein', 's_gold'), 'etterem': ('ÉTTEREM', 'gruen', 's_gold'),
}
MX, MY = -6., 4.                           # hier liegt der Warenbogen auf dem Blatt
b = K.teil('dach_muster', 'dach')
for n_, (cx, cy, cw, ch) in ZELLE.items():
    RE(b, MX + cx, MY + cy, MX + cx + cw, MY + cy + ch, 0, 'ware')
for i, n_ in enumerate(RAEUME):
    RE(b, i * 2.8, 9., i * 2.8 + RB, 9. + RH, 0, 'k_' + n_)
for i, n_ in enumerate(F_):
    RE(b, (i % 5) * .6, 4. + (i // 5) * .12, (i % 5) * .6 + .48, 4.06 + (i // 5) * .12, 0, 'f_' + n_)

# Sorte: (Raumbild, Art der Auslage, Ware). regal: gestufte Böden mit diesen Fächern; zeile: ein Bord vorn, dahinter der Raum; stuecke: freigestellte Dinge (Name, Anteil der Breite, Höhe über dem Boden, z, Größe)
_BUCH, _BROT, _WEIN = ('raum_l', 'regal', ['buecher3', 'buecher1', 'buecher2']), ('raum_l', 'regal', ['kuchen2', 'brot2', 'brot1']), ('raum_l', 'regal', ['flaschen1', 'flaschen2', 'flaschen1'])
_CAFE, _GAST, _BLUM = ('raum_g', 'zeile', ['kuchen1', 'kuchen2']), ('raum_g', 'stuecke', [('topf', .16, 0, -.34, 1.), ('topf', .86, 0, -.30, .82)]), ('raum_l', 'blumen', ['rosen', 'tulpen', 'sonnen', 'topf', 'rosen', 'tulpen'])
_APO, _OPT = ('raum_l', 'regal', ['apotheke2', 'apotheke1', 'apotheke2']), ('raum_l', 'regal', ['brillen1', 'brillen2'])
_BILD = ('raum_l', 'stuecke', [('bild1', .27, .62, -.42, 1.05), ('bild3', .74, .50, -.40, 1.1), ('bild2', .30, .05, -.30, .9)])
AUSLAGE = {'buch': _BUCH, 'knihy': _BUCH, 'konyvek': _BUCH, 'baeckerei': _BROT, 'pekarna': _BROT, 'pekseg': _BROT, 'wein': _WEIN, 'vinoteka': _WEIN, 'borbolt': _WEIN, 'cafe': _CAFE, 'kavarna': _CAFE, 'kavehaz': _CAFE, 'konditorei': ('raum_g', 'regal', ['kuchen1', 'kuchen2']),
           'restaurant': _GAST, 'restaurace': _GAST, 'etterem': _GAST, 'hotel': _GAST, 'bistro': ('raum_g', 'zeile', ['flaschen2', 'brot2']), 'bar': ('raum_g', 'zeile', ['flaschen2', 'flaschen1']), 'blumen': _BLUM, 'kvetiny': _BLUM, 'virag': _BLUM, 'apotheke': _APO, 'lekarna': _APO, 'patika': _APO,
           'optik': _OPT, 'optika': _OPT, 'schuhe': ('raum_l', 'regal', ['schuhe1', 'schuhe2', 'taschen']), 'mode': ('raum_l', 'stuecke', [('kleid1', .20, .0, -.32, 1.12), ('anzug', .52, .0, -.40, 1.14), ('kleid2', .83, .0, -.30, 1.12)]), 'galerie': _BILD, 'antik': ('raum_l', 'bild_regal', ['antik1', 'antik1'], ['bild3', 'bild2']),
           'schmuck': ('raum_l', 'regal', ['schmuck1', 'uhren1']), 'sport': ('raum_l', 'regal', ['schuhe2', 'pullover']), 'boutique': ('raum_l', 'stuecke', [('kleid2', .22, .0, -.32, 1.12), ('kleid1', .72, .0, -.36, 1.14), ('topf', .48, 0, -.42, .7)]), 'feinkost': ('raum_l', 'regal', ['feinkost2', 'feinkost1', 'flaschen2']), 'teehaus': ('raum_l', 'regal', ['tee2', 'dosen1', 'tee2']), 'schreibwaren': ('raum_l', 'regal', ['papier1', 'buecher3', 'papier1']),
           'reisebuero': ('raum_l', 'bild_regal', ['papier1', 'buecher3'], ['plakat1', 'plakat2', 'plakat3']), 'salon': ('raum_s', 'stuecke', [('topf', .14, 0, -.36, 1.)]), 'friseur': ('raum_s', 'stuecke', [('topf', .86, 0, -.36, 1.)]), 'schau': ('raum_l', 'stuecke', [('topf', .15, 0, -.34, 1.), ('rosen', .50, 0, -.38, .9), ('topf', .86, 0, -.32, .85)])}
SORTEN = {'eg_laden_a': ['buch', 'blumen', 'wein', 'cafe', 'galerie', 'knihy', 'kvetiny', 'vinoteka', 'konyvek', 'virag', 'borbolt'], 'eg_laden_b': ['mode', 'apotheke', 'schuhe', 'optika', 'lekarna', 'patika', 'salon', 'sport'],
          'eg_laden_c': ['baeckerei', 'cafe', 'konditorei', 'restaurant', 'antik', 'hotel', 'bistro', 'pekarna', 'kavarna', 'restaurace', 'pekseg', 'kavehaz', 'etterem'],
          'eg_nladen': ['mode', 'cafe', 'salon', 'bistro', 'galerie', 'hotel', 'bar', 'antik', 'restaurant', 'optik', 'friseur', 'reisebuero', 'apotheke', 'schuhe', 'sport', 'boutique'], 'eg_kladen': ['apotheke', 'blumen', 'cafe', 'bar', 'wein', 'feinkost', 'teehaus', 'schreibwaren', 'optik'],
          'eg_laden_s': ['mode', 'schmuck', 'feinkost', 'teehaus', 'schreibwaren', 'reisebuero', 'optik', 'friseur', 'galerie', 'optika', 'knihy', 'vinoteka', 'konyvek', 'borbolt', 'cafe', 'hotel', 'restaurant', 'antik']}
LAEDEN = {v + '_' + s: (v, s) for v, l in SORTEN.items() for s in l}      # Name des Ladens: (Vorlage, Sorte). Die Vorlagen selbst werden nicht aufgestellt; das Schaufenster ohne Namen behält seinen
for n_, (v_, s_) in LAEDEN.items():        # Schild fürs Fernbild: liegt genau vor dem Schildfeld seines Ladens, trägt das Wort als Bild und steht nur im flachen Bild (kein Netz in der GLB)
    x0, y0, x1, y1, z = SCHILDFELD[v_]; wort, grund, schrift = SCHILDER[s_]; m_ = 'wort_%s_%s' % (v_[3:], s_); bh, my_ = (x1 - x0) / 8, (y0 + y1) / 2
    schild(m_, WORT(wort), x0, my_ - bh / 2, x1 - x0, bh, F_[grund], F_[schrift]); K.mats[m_]['dichte'] = .06
    b = K.teil('anbau_wort_' + n_[3:], 'anbau', platz='mitte', dehnen=1, an=[n_], anteil=1, geschosse='eg', vorn=0, fern=1); RE(b, x0, y0, x1, y1, z + .02, m_)


def feld_uv(teil, material):
    """Eckpunkte der Flächen dieses Materials nach dem Backen: je Fläche (x0, y0, x1, y1, uv unten links, unten rechts, oben links)"""
    me, i = teil.ob.data, K.mats[material]['i']; uv = me.uv_layers.active.data; out = []
    for p in me.polygons:
        if p.material_index == i:
            e = [((me.vertices[me.loops[l].vertex_index].co.x, me.vertices[me.loops[l].vertex_index].co.z), np.array(tuple(uv[l].uv))) for l in p.loop_indices]; x0, y0 = np.min([q for q, _ in e], 0); x1, y1 = np.max([q for q, _ in e], 0)
            eck = {(round((q[0] - x0) / (x1 - x0)), round((q[1] - y0) / (y1 - y0))): u for q, u in e}; out.append((x0, y0, x1, y1, eck[0, 0], eck[1, 0], eck[0, 1]))
    return out


class Feld:
    """Ein Stück des Atlas: rechnet Anteile (0 bis 1) in Bildstellen um"""
    def __init__(s, f):
        s.o, s.a, s.b = f[4], f[5] - f[4], f[6] - f[4]

    def __call__(s, u, v):
        return s.o + s.a * u + s.b * v


def wortnetz(wort, x0, y0, x1, y1):
    """Das Wort als Netz aus Dreiecken, mittig ins Feld gesetzt: Buchstaben bleiben so aus jeder Nähe scharf"""
    if wort not in WORTNETZ:
        netze = [buchstaben(z_) for z_ in wort]; v, f, x = [], [], 0.
        for p, d, breite_ in netze:
            f += [tuple(i + len(v) for i in t) for t in d]; v += [(a_ + x, b_) for a_, b_ in p]; x += breite_
        WORTNETZ[wort] = np.array(v, float), f
    v, f = WORTNETZ[wort]; lo, hi = v.min(0), v.max(0); gross = .70                       # Versalhöhe: wie bei H ohne Akzente
    s = min((x1 - x0) * .88 / (hi[0] - lo[0]), (y1 - y0) * .60 / gross); return (v[:, 0] - (lo[0] + hi[0]) / 2) * s + (x0 + x1) / 2, v[:, 1] * s + (y0 + y1) / 2 - gross * s / 2 - (.012 if hi[1] > .8 else 0), f


WORTNETZ, BUCHSTABEN = {}, {}
RAUM_GESPIEGELT = {'hotel', 'bistro', 'cafe', 'kavarna', 'kavehaz', 'etterem', 'sport', 'mode', 'optik', 'optika', 'feinkost', 'buch', 'knihy', 'konyvek', 'schmuck', 'antik', 'wein', 'reisebuero'}     # derselbe Raum seitenverkehrt: zwei Lokale nebeneinander sehen dann nicht gleich aus


def buchstaben(z):
    """Ein Buchstabe als Dreiecke, etwas fetter als die Schrift. Beim Fetten überschlagen sich spitze Winkel (M): dann gilt die nächstdünnere Fassung, deren Fläche zu Umriss und Zugabe passt"""
    if z not in BUCHSTABEN:
        def netz_(fett):
            c = bpy.data.curves.new('w', 'FONT'); c.body = z; c.font = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'), check_existing=True); c.size = 1; c.resolution_u = 2; c.offset = fett; c.fill_mode = 'FRONT'
            o = bpy.data.objects.new('w', c); K.sc.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
            fl = [(tuple(v.index for v in f.verts), f.calc_area(), f.normal.z) for f in bm.faces if f.calc_area() > 1e-7]; rand = sum(e.calc_length() for e in bm.edges if len(e.link_faces) == 1); p = [(v.co.x, v.co.y) for v in bm.verts]
            bm.free(); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me); return p, fl, rand
        if z in 'MN':        # beide überschlagen sich schon bei wenig Zugabe: aus Balken zusammengesetzt, so kräftig wie die anderen
            hy = [q[1] for q in buchstaben('H')[0]]; u, o = min(hy), max(hy); g = (o - u - .026) / .714; s_, b_ = .091 * g + .026, (.715 if z == 'M' else .57) * g + .026; q = [[(0, u), (s_, u), (s_, o), (0, o)], [(b_ - s_, u), (b_, u), (b_, o), (b_ - s_, o)]]
            q += [[(b_ / 2 - s_ * .47, u), (b_ / 2 + s_ * .47, u), (s_ * 1.15, o), (0, o)], [(b_ / 2 - s_ * .47, u), (b_ / 2 + s_ * .47, u), (b_, o), (b_ - s_ * 1.15, o)]] if z == 'M' else [[(b_ - s_ * 1.2, u), (b_, u), (s_ * 1.2, o), (0, o)]]
            BUCHSTABEN[z] = [(x_ + .072, y_) for r_ in q for x_, y_ in r_], [(k * 4 + i, k * 4 + i + 1, k * 4 + 3) if i == 0 else (k * 4 + 1, k * 4 + 2, k * 4 + 3) for k in range(len(q)) for i in (0, 1)], b_ + .144; return BUCHSTABEN[z]
        p0, fl0, rand0 = netz_(0.); a0 = sum(q[1] for q in fl0); wahl = p0, fl0; g = 0.
        for fett in (.013, .010, .007, .004):
            p, fl, _ = netz_(fett); a = sum(q[1] for q in fl); vor = max(sum(q[1] for q in fl if q[2] > 0), sum(q[1] for q in fl if q[2] < 0))
            if abs(a / (a0 + rand0 * fett) - 1) < .025 and vor > a * .999:
                wahl = p, fl; g = fett; break
        p, fl = wahl; xs = [q[0] for q in p]; links = min(xs); grund = unicodedata.normalize('NFD', z)[0]
        li = .055 if grund in 'CGOQ' else .028 if grund in 'AVWYT' else .042 if grund in 'SJ' else .072; re = .055 if grund in 'DOQ' else .028 if grund in 'AVWYTPLF' else .042 if grund in 'SCEKRXB' else .072      # Luft links und rechts: gerade Stämme brauchen mehr als runde und schräge Seiten
        BUCHSTABEN[z] = [(x_ - links + li, y_) for x_, y_ in p], [t if n > 0 else t[::-1] for t, _, n in fl], max(xs) - links + li + re; print('Buchstabe %s: %d Dreiecke, fetter um %.3f, Fläche %.4f' % (ascii(z), len(fl), g, a0))
    return BUCHSTABEN[z]


class Zusatz:
    """Sammelt Flächen, die nach dem Backen zu einem Laden kommen"""
    def __init__(s, d):
        s.d, s.p, s.u, s.n, s.i = d, [], [], [], []

    def flaeche(s, pkt, uv, nor=(0, 0, 1)):
        k = len(s.p); s.p += pkt; s.u += list(uv); s.n += [nor] * len(pkt); s.i += [(k, k + i, k + i + 1) for i in range(1, len(pkt) - 1)]

    def rechteck(s, x0, y0, x1, y1, z, f, u0=0., u1=1., v0=0., v1=1.):
        s.flaeche([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)])

    def netz(s, xs, ys, z, dreiecke, uv):
        k = len(s.p); s.p += [(x, y, z) for x, y in zip(xs, ys)]; s.u += [uv] * len(xs); s.n += [(0, 0, 1)] * len(xs); s.i += [(a_ + k, b_ + k, c_ + k) for a_, b_, c_ in dreiecke]

    def fertig(s):
        d, k = s.d, len(s.d['pos']); m = len(s.p)
        d['pos'] = np.concatenate([d['pos'], np.array(s.p, np.float32).reshape(m, 3)]); d['nor'] = np.concatenate([d['nor'], np.array(s.n, np.float32).reshape(m, 3)]); d['uv'] = np.concatenate([d['uv'], np.array(s.u, np.float32).reshape(m, 2)])
        d['col'] = np.concatenate([d['col'], np.tile(np.array([[0, 0, 0, 255]], np.uint8), (m, 1))]); d['idx'] = np.concatenate([d['idx'], (np.array(s.i, np.uint32) + k).ravel()])


SPIEGELT = {'schuhe1', 'schuhe2', 'pullover', 'brillen1', 'brillen2'}     # Fächer, deren Trennstellen von rechts gezählt dieselben sind
TEILUNG = {'schuhe1': (.344, .678), 'schuhe2': (.344, .678), 'taschen': (.333, .683), 'pullover': (.328, .672), 'buecher1': (.4,), 'buecher2': (.4,), 'buecher3': (.2, .4, .6), 'flaschen1': (.333, .444), 'flaschen2': (.373, .5), 'brot1': (.306, .683), 'brot2': (.317, .722), 'kuchen1': (.339, .667), 'kuchen2': (.339, .7), 'apotheke1': (.356, .52),
           'apotheke2': (.397,), 'dosen1': (.376, .5), 'tee2': (.317,), 'brillen1': (.25, .5), 'brillen2': (.25, .5), 'schmuck1': (.35,), 'uhren1': (.2, .4), 'feinkost1': (.278, .5), 'feinkost2': (.373, .5), 'papier1': (.289, .567), 'antik1': (.289, .667)}   # hier darf ein Fach enden, ohne einen Gegenstand zu zerschneiden


def einrichten(z, fenster, auslage, W_, F, umriss_):
    """Stellt die Ware einer Sorte in den Schaufensterraum"""
    x0, x1, y0, y1, zv = fenster; b_ = x1 - x0; raum, art, *was = auslage; brett = F['s_brett']; rand = .012
    def boeden(namen, zahl, vorn, schritt):
        schritt = min(schritt, (vorn - NT - .012) / max(1, zahl))
        for j in range(zahl):
            y, zz, zn, rest, teile, k = y0 + .004 + j * .365, vorn - j * schritt, vorn - (j + 1) * schritt, b_ / .9, [], j
            while rest > .17:              # ganze Fächer, am Ende ein passend abgeschnittenes
                n = namen[k % len(namen)]; t = min((1., *TEILUNG[n]), key=lambda q: abs(q - rest) + (0 if q < 1 or rest > .8 else 1)); teile.append((n, t)); rest -= t; k += 1
            if j % 2:
                teile = teile[::-1]
            mass, x = b_ / sum(t for _, t in teile), x0
            for i, (n, t) in enumerate(teile):
                w, f = t * mass, W_[n]; u0, u1 = (1 - t, 1.) if j % 2 and t < 1 and n in SPIEGELT else (0., t)      # am linken Rand steht das hintere Ende des Fachs
                u0, u1 = max(u0, rand), min(u1, 1 - rand); z.rechteck(x, y, x + w, y + .365, zz, f, u0, u1, rand, 1 - rand); x += w
            z.flaeche([(x0, y + .365, zz), (x1, y + .365, zz), (x1, y + .365, max(zn, NT + .005)), (x0, y + .365, max(zn, NT + .005))], [brett(.1, .1), brett(.9, .1), brett(.9, .9), brett(.1, .9)], (0, 1, 0))
        return y0 + .004 + zahl * .365
    def stueck(n, mx, y, zz, g):
        cx, cy, cw, ch = ZELLE[n]; f = W_[n]; p = umriss_[n]; z.flaeche_vieleck([(mx + (u - .5) * cw * g, y + (v - .014) * ch * g, zz) for u, v in p], [f(u, v) for u, v in p])
    hoch = y1 - y0
    if art == 'regal':
        boeden(was[0], min(4 if y0 < .3 else 3, int((hoch - .5) / .365)), zv - .09, .075)
    elif art == 'zeile':
        boeden(was[0], 1, zv - .10, .10)
    elif art == 'bild_regal':
        y = boeden(was[0], 1 if y0 > .3 else 2, zv - .09, .09); n = min(len(was[1]), max(2, round(b_ / .55)))
        for i in range(n):
            cw = ZELLE[was[1][i]][2]; stueck(was[1][i], x0 + b_ * (i + .5) / n, y + .13, -.42, min(1.15, b_ / n / cw * .9))
    elif art == 'blumen':
        n = max(3, round(b_ / .40)); stufe = .40 if y0 > .3 else .62
        z.rechteck(x0, y0, x1, y0 + stufe, -.40, brett, .1, .9, .1, .9); z.flaeche([(x0, y0 + stufe, -.40), (x1, y0 + stufe, -.40), (x1, y0 + stufe, NT + .004), (x0, y0 + stufe, NT + .004)], [brett(.1, .1), brett(.9, .1), brett(.9, .9), brett(.1, .9)], (0, 1, 0))
        for i in range(n):
            stueck(was[0][(i + 2) % len(was[0])], x0 + b_ * (i + .5) / n, y0 + stufe, -.44, min(1.1, b_ / n / .40))
        for i in range(n):
            stueck(was[0][i % len(was[0])], x0 + b_ * (i + .5) / n + (.04 if i % 2 else -.02), y0 + .004, -.30, min(1.05, b_ / n / .42))
    else:
        for n, a_, y, zz, g in was[0]:
            g = g * min(1., b_ / 1.27) if n[:4] in ('klei', 'anzu', 'bild') else g; stueck(n, x0 + b_ * a_, y0 + .004 + y * (1.15 if y0 < .3 else 1.), min(zz, zv - .08), g)


def _vieleck(s, pkt, uv):
    """Freigestelltes Stück: Streifen zwischen linkem und rechtem Rand, von oben nach unten"""
    k, n = len(s.p), len(pkt); h = n // 2; s.p += pkt; s.u += list(uv); s.n += [(0, 0, 1)] * n      # Reihenfolge: rechter Rand von unten nach oben, dann linker Rand von oben nach unten
    for i in range(h - 1):
        r0, r1, l0, l1 = i, i + 1, n - 1 - i, n - 2 - i; s.i += [(k + l0, k + r0, k + r1), (k + l0, k + r1, k + l1)]


Zusatz.flaeche_vieleck = _vieleck


def neue_laeden(teile):
    """Macht aus den gebackenen Vorlagen die einzelnen Läden: gleiche Front, dazu Ware, Raumbild, Schildfarbe und Buchstaben aus dem Musterblatt"""
    nach, bau = {t['name']: t for t in teile}, {t.name: t for t in K.teile}; m = bau['dach_muster']
    W_ = {}
    for f in feld_uv(m, 'ware'):
        W_[min(ZELLE, key=lambda n: abs(MX + ZELLE[n][0] - f[0]) + abs(MY + ZELLE[n][1] - f[1]))] = Feld(f)
    assert len(W_) == len(ZELLE)
    raum = {n: Feld(feld_uv(m, 'k_' + n)[0]) for n in RAEUME}; F = {n: Feld(feld_uv(m, 'f_' + n)[0]) for n in F_}; alpha = np.load(os.path.join(NEBEN, 'waren_umriss.npy')); um = {n: umriss(alpha, n, 11 if n[:4] in ('bild', 'plak') else 17) for n in FREI}
    for n in FREI:
        if n[:4] in ('bild', 'plak'):       # gerade Rahmen: vier Ecken genügen
            p = np.array(um[n]); lo, hi = p.min(0), p.max(0); um[n] = [(hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]), (lo[0], lo[1])]
    fern = {K.mats['fern_' + v]['i'] for v in FERNWARE}; mi = lambda n: K.mats[n]['i']
    def mache(name, vorlage, sorte):
        q = nach[vorlage]; d = {k: v.copy() if hasattr(v, 'copy') else v for k, v in q.items()}; d['name'] = name; tri, mat = d['idx'].reshape(-1, 3), d['mat']; rk, art = raum[AUSLAGE[sorte][0]], AUSLAGE[sorte]
        for i in np.unique(tri[np.isin(mat, [mi('raum'), mi('raum_w')])]):
            x, y = float(d['pos'][i][0]), float(d['pos'][i][1]); d['uv'][i] = rk(min(.995, max(.005, .5 + (-x if sorte in RAUM_GESPIEGELT else x) / RKB)), min(.995, max(.004, y / RKH)))
        if vorlage in SCHILDFELD and sorte in SCHILDER:
            x0, y0, x1, y1, _ = SCHILDFELD[vorlage]; f = F[SCHILDER[sorte][1]]
            for i in np.unique(tri[mat == mi('brett')]):
                d['uv'][i] = f(.05 + .9 * (float(d['pos'][i][0]) - x0) / (x1 - x0), .1 + .8 * (float(d['pos'][i][1]) - y0) / (y1 - y0))
        bleibt = ~np.isin(mat, list(fern)); tri = tri[bleibt]; benutzt, neu = np.unique(tri, return_inverse=True)      # Fernware weglassen, Punkte ohne Dreieck auch
        for k in ('pos', 'nor', 'uv', 'col'):
            d[k] = d[k][benutzt]
        d['idx'] = neu.reshape(-1).astype(np.uint32); z = Zusatz(d); einrichten(z, FENSTER[vorlage], art, W_, F, um)
        if vorlage in SCHILDFELD and sorte in SCHILDER:
            x0, y0, x1, y1, zz = SCHILDFELD[vorlage]; wort, _, schrift = SCHILDER[sorte]; f = F[schrift]; xs, ys, dr = wortnetz(wort, x0, y0, x1, y1); z.netz(xs, ys, zz + .012, dr, f(.5, .5))
            for a0, b0, a1, b1 in ((x0 + .03, y0 + .024, x1 - .03, y0 + .034), (x0 + .03, y1 - .034, x1 - .03, y1 - .024), (x0 + .03, y0 + .034, x0 + .04, y1 - .034), (x1 - .04, y0 + .034, x1 - .03, y1 - .034)):   # feine Linie rundum
                z.rechteck(a0, b0, a1, b1, zz + .008, f, .3, .7, .3, .7)
        z.fertig(); d.pop('mat', None); ZAHL[name] = len(d['idx']) // 3; return d
    out = [t for t in teile if t['name'] != 'dach_muster' and t['name'] not in SORTEN and t['name'] != 'eg_schau' and not t['name'].startswith('anbau_wort_')]
    for t in out:
        t.pop('mat', None)
    return [*out, mache('eg_schau', 'eg_schau', 'schau'), *(mache(n, v, s) for n, (v, s) in LAEDEN.items())]


ZAHL = {}


def glb(pfad, teile):
    """Wie rampe.schreibe_glb, aber gleiche Zahlenreihen stehen nur einmal in der Datei: die vielen Läden unterscheiden sich bloß in den Bildstellen"""
    daten, sichten, zugriffe, netze, schon = bytearray(), [], [], [], {}
    def lege(a, typ, art, ziel, norm=False, grenzen=False, schritt=0):
        roh = a.tobytes(); k = (typ, art, roh)
        if k in schon:
            return schon[k]
        while len(daten) % 4:
            daten.append(0)
        sichten.append({'buffer': 0, 'byteOffset': len(daten), 'byteLength': len(roh), 'target': ziel, **({'byteStride': schritt} if schritt else {})}); daten.extend(roh)
        z = {'bufferView': len(sichten) - 1, 'componentType': typ, 'count': int(a.shape[0]), 'type': art}
        if norm:
            z['normalized'] = True
        if grenzen:
            z['min'], z['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        zugriffe.append(z); schon[k] = len(zugriffe) - 1
        return schon[k]
    for t in teile:
        assert len(t['pos']) < 65536
        att = {'POSITION': lege(t['pos'], 5126, 'VEC3', 34962, grenzen=True), 'NORMAL': lege(np.concatenate([np.round(np.clip(t['nor'], -1, 1) * 127), np.zeros((len(t['nor']), 1))], 1).astype(np.int8), 5120, 'VEC3', 34962, norm=True, schritt=4), 'TEXCOORD_0': lege(np.round(np.clip(t['uv'], 0, 1) * 65535).astype(np.uint16), 5123, 'VEC2', 34962, norm=True), 'COLOR_0': lege(t['col'], 5121, 'VEC4', 34962, norm=True)}
        netze.append({'name': t['name'], 'primitives': [{'attributes': att, 'indices': lege(t['idx'].astype(np.uint16), 5123, 'SCALAR', 34963)}]})
    while len(daten) % 4:
        daten.append(0)
    js = json.dumps({'asset': {'version': '2.0', 'generator': 'gruenderzeit.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(netze)))}], 'nodes': [{'name': n['name'], 'mesh': i} for i, n in enumerate(netze)], 'meshes': netze,
                     'accessors': zugriffe, 'bufferViews': sichten, 'buffers': [{'byteLength': len(daten)}]}, separators=(',', ':')).encode('utf-8')
    js += b' ' * (-len(js) % 4)
    with open(pfad, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(daten)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(daten), 0x004E4942) + daten)


# ---------- Halbe Hausfarbe für Stuck ----------
class Halb(str):
    """Kennt sich als Wand- und als Akzentfarbe zugleich: so setzt das Lesen der Netze beide Masken, und netz() macht daraus den Anteil HALB in der Wandmaske"""
    __hash__ = str.__hash__
    def __eq__(self, o):
        return o in ('wand', 'akzent') or str.__eq__(self, o)


def netz(b):
    stuck = [m for m in K.mats.values() if m['tint'] == 'halb']
    for m in stuck:
        m['tint'] = Halb('halb')
    try:
        d = NETZ(b)
    finally:
        for m in stuck:
            m['tint'] = 'halb'
    me = b.ob.data; po = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('polygon_index', po); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); d['mat'] = mi[po]
    beide = (d['col'][:, 0] == 255) & (d['col'][:, 1] == 255)
    d['col'][beide, 0], d['col'][beide, 1] = round(HALB * 255), 0
    return d


def maske(flache, fo, F, weit):
    """Wie Bausatz._maske, dazu der Stuck: die Seite liest aus dem Abstand zu .5, wie stark die Wandfarbe wirkt"""
    alt = []
    for m in K.mats.values():
        b = m['mat'].node_tree.nodes.get('Principled BSDF')
        if not b:
            continue
        e = b.inputs['Emission Color']
        alt.append((m, e, [l.from_socket for l in e.links], tuple(e.default_value)))
        for l in list(e.links):
            m['mat'].node_tree.links.remove(l)
        e.default_value = ({'akzent': 1, 'wand': .5, 'halb': .5 - (1 - HALB) / 4}.get(m['tint'], 0), 0, 0, 1)
    fm = bpy.data.materials.new('flachmat2'); rampe.Knoten(fm).fertig((.5, .5, .5), .5)
    K.mats['__flach'] = {'mat': fm, 'i': -1, 'tint': None}
    fo.data.materials.clear(); fo.data.materials.append(fm)
    img = bpy.data.images.new('fm', F, F, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    K._backe('EMIT', img, 2, [b.ob for b in flache], aktiv=fo, rand=4, cage_extrusion=weit, max_ray_distance=weit + 1.5)
    x = rampe.pixel(img)[:, :, 0].copy()
    bpy.data.images.remove(img); del K.mats['__flach']
    for m, e, von, wert in alt:
        e.default_value = wert
        for s in von:
            m['mat'].node_tree.links.new(s, e)
    return x


# ---------- Kachelbare Flächen ----------
def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, nn=None, fugen=None, kontrast=1., quer=False, satt=1., rep=1, eben=1., toene=None, qk=78):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (gruenderzeit_k_<schlüssel>), mit Farbstich und auf Wunsch mit Nuten im Putz:
    fugen = (Schichthöhe, Fugenbreite, Tiefe, Steinlänge) in Metern; Steinlänge 0: nur waagrechte Bänder, sonst Quader im Läuferverband.
    quer: das Foto ist doppelt so breit wie hoch (2:1); es wird zweimal übereinandergelegt. satt: Sättigung des Fotos. rep: das Foto liegt so oft neben- und übereinander im Bild. eben: Stärke des Reliefs. toene = (Schichten, Steine je Schicht, Streuung): jeder Stein bekommt seinen eigenen Ton"""
    d = '%s_k_%s' % (NAME, schluessel)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if K._tex(tex, 'normal'):
        e['n'] = d + '_n.webp'
    if orm:
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e
    if (REGELN and not KACHELN) or PROBE:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, m // rep, daten)[:, :, :3]
        if quer:
            h = x.reshape(m // 2, 2, m, 3).mean(1)
            x = np.concatenate([h, h], 0)
        return np.tile(x, (rep, rep, 1)) if rep > 1 else x
    lin = von_srgb(hol('color', False))
    if satt < 1:
        g = lin @ np.array((.2126, .7152, .0722), np.float32)
        lin = g[:, :, None] * (1 - satt) + lin * satt
    if hell:
        lin = (lin / np.maximum(lin.reshape(-1, 3).mean(0), .02)) ** kontrast * hell
    if toene:
        sch, je, streu = toene; q = (np.arange(n) + .5) / n; X, Y = np.meshgrid(q, q); zz = np.floor(Y * sch).astype(int); sp = np.floor(X * je + np.where(zz % 2 == 1, .5, 0)).astype(int) % math.ceil(je)      # Schichten im Läuferverband
        zf = np.random.RandomState(5); hell_ = zf.normal(0, streu * .6, (sch, math.ceil(je))).clip(-streu, streu); warm = zf.normal(0, .02, (sch, math.ceil(je))).clip(-.04, .04); h_, w_ = hell_[zz, sp], warm[zz, sp]
        lin = lin * ((1 + h_)[:, :, None] * np.stack([1 + w_, np.ones_like(w_), 1 - w_], 2)).astype(np.float32); lin = lin * (hell / max(float(lin.mean()), .02))
    lin = lin * np.array(farbe, np.float32)
    nm = hol('normal', True, nn or n)
    if nm is not None and eben < 1:
        nm = (nm * 2 - 1) * np.array((eben, eben, 1), np.float32); nm = nm / np.linalg.norm(nm, axis=2, keepdims=True) * .5 + .5
    if fugen:
        fh, fb, ft, fl = fugen
        def nut(m):
            q = (np.arange(m) + .5) / m * breite
            X, Y = np.meshgrid(q, q)
            g = np.clip(1 - np.abs((Y / fh + .5) % 1 - .5) * fh / (fb / 2), 0, 1)                       # Lagerfugen
            if fl:
                g = np.maximum(g, np.clip(1 - np.abs((X / fl + .5 * (np.floor(Y / fh) % 2) + .5) % 1 - .5) * fl / (fb / 2), 0, 1))   # Stoßfugen, je Schicht um einen halben Stein versetzt
            return g, breite / m
        g, _ = nut(n)
        lin = lin * (1 - .60 * g ** 1.3)[:, :, None]
        g, dq = nut(nm.shape[0])
        h = -ft * np.minimum(g * 1.6, 1)
        gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * dq), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * dq)
        v = nm * 2 - 1
        v[:, :, 0] -= gx * 1.2; v[:, :, 1] -= gy * 1.2
        nm = v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5
    c = nach_srgb(np.clip(lin, 0, 1))
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 86)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), qk)   # qk: Güte des kleinen Bilds
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 90)
    if orm:
        m = nn or n
        o = np.ones((m, m, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True, m)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 86)


kachel('putz', 'plastered_wall', 1.0, hell=.84, n=512, kontrast=1.05, eben=.7, qk=45)                                              # feiner Reibeputz, farblos
kachel('baender', 'plastered_wall', 2.3, hell=.84, nn=512, kontrast=1.05, rep=2, eben=.7, qk=40, fugen=(.46, .055, .028, 0))              # Bandrustika
kachel('quaderputz', 'plastered_wall', 2.3, hell=.84, nn=512, kontrast=1.05, rep=2, eben=.7, qk=40, fugen=(.575, .05, .026, 1.15))        # Quaderputz
kachel('klinker_r', 'Bricks101', 2.0, farbe=(.98, .94, 1.04), nn=512)                                            # roter Verblendziegel
kachel('klinker_g', 'Bricks105', 2.4, hell=1., farbe=(.60, .47, .32), nn=512, quer=True)                         # gelber Verblender
kachel('klinker_d', KL_D[0], KL_D[1], hell=1., farbe=KL_DB, nn=512, kontrast=1.35, toene=(24, 8.5, .20))                                              # dunkler Klinker des Nordens
kachel('stein', 'stone_tile_wall', 4.0, hell=.80, nn=512, satt=.28, kontrast=1.5, toene=(10, 5, .20))                                               # Natursteinplatten der Neubauten
kachel('dach', 'grey_roof_01', 8.0, hell=.62, kontrast=.7, qk=60, orm=True, nn=512, satt=.4)                                         # dunkle Falzziegel und Pappe: die Farbe kommt aus den Regeln
kachel('ziegel', 'clay_roof_tiles_03', 2.6, qk=62, hell=.46, farbe=(1.22, .90, .72), orm=True, nn=512, satt=.5)         # alte rotbraune Biberschwänze
kachel('flach', 'bitumen', 10.0, hell=.42, orm=True, nn=512, satt=.3)                                            # Dachbahn
kachel('schiefer', 'grey_roof_tiles_02', 1.5, hell=.62, orm=True, nn=512, satt=.4)                               # Schiefer und, grün gefärbt, Kupfer

# ---------- Regeln ----------
PUTZ_F = ['#ece6da', '#d9c08e', '#c4c6c5', '#dcc0b0', '#bfc8ae', '#e9e2cf', '#d6c6a6', '#b4bcc0', '#e8d8ae', '#b7b4ac', '#cda78f', '#e6dfce', '#b0baa4', '#d8d0bd', '#d8bdb7', '#d9c8bc']
STUCK_F = ['#efe6d2', '#e8dec8', '#f1ead9', '#e2d9c6']                                                             # an Ziegelhäusern färbt die Wandfarbe nur den Stuck; die Ziegelbilder sind schon satt
LACK_F = ['#1d3326', '#3a2618', '#4a1a1a', '#1c2a3e', '#22211f', '#5a3a20', '#28403c', '#6b4a2a', '#33291f', '#2c4a38', '#5d2320', '#3d4a52', '#7a5a34', '#26364a']
DACH_F = ['#6a6866', '#5c5a59', '#746e68', '#675a51', '#75675c', '#585c60', '#6c6560']
W = lambda name, kach, **m: {'name': name, 'kachel': kach, 'abplatzen': 0, 'feucht': .42, 'algen': .04, 'flecken': .3, 'laufspuren': .32, **m}
EG_BAND, EG_QUADER, EG_HELL = W('baender', 'baender', nur='eg'), W('quaderputz', 'quaderputz', nur='eg'), W('baender_h', 'baender', nur='eg', farben=['#d9ceb8', '#cfc6b4', '#e0d6c2', '#c7bda9'])

K.regeln = {
    'feld': [BF, 3.15], 'geschoss': HG, 'erdgeschoss': HE, 'rand': .34,
    'wand': W('putz', 'putz', eg='baender', egAnteil=.85, familien=['a', 'b', 'c']),
    'waende': [W('putz_q', 'putz', eg='quaderputz', gewicht=.5, familien=['a', 'b', 'c']), W('putz_f', 'quaderputz', eg='quaderputz', gewicht=.7, familien=['a', 'b', 'c'], farben=['#ece6da', '#e9e2cf', '#d8d0bd', '#e6dfce', '#d9c08e', '#d6c6a6', '#cda78f', '#dcc0b0']), W('haustein', 'stein', eg='quaderputz', gewicht=.5, familien=['a', 'b'], farben=['#ddd2c0', '#c6c2ba', '#d6c6ac', '#cdb09a'], flecken=.25),
               W('klinker_r', 'klinker_r', eg='baender_h', gewicht=1.2, familien=['d'], farben=STUCK_F), W('klinker_g', 'klinker_g', eg='baender_h', gewicht=.7, familien=['d'], farben=STUCK_F),
               EG_BAND, EG_QUADER, EG_HELL],
    'brandwand': {'art': 'putz', 'farbe': '#b9b2a2'},
    'farben': {'wand': PUTZ_F, 'akzent': LACK_F},
    'dach': {'form': 'walm', 'formen': [['walm', 3], ['mansarde', 1]], 'neigung': 28, 'ueberstand': .04, 'blech': 1, 'dicke': .08, 'flecken': .15, 'flechten': 0, 'kachel': 'dach', 'farben': DACH_F, 'rinne': 0, 'brandmauer': .3, 'kamine': 1.8, 'gauben': {'anteil': .5, 'abstand': 4.4, 'hoch': .2}},
    'haus': {'breite': [15, 24], 'traufsprung': .45},      # gleiche Traufhöhe nach Bauordnung
    'balkon': .55, 'balkonGeschosse': [2, 3, 4], 'edel': 0, 'band': 0, 'dg': 0, 'krone': .26, 'symmetrie': 0, 'streuung': .15,
    'erker': {'anteil': .3, 'von': 1, 'bis': 3, 'spalte': 'seite'},
    'tueren': {'abstand': 19, 'mitte': .5, 'wand': 5.0}, 'hof': {'fenster': .8},
}
REGELN_ALT = {
    'feld': [BF, 3.1], 'geschoss': HA, 'erdgeschoss': HEA, 'rand': .32,
    'wand': W('putz', 'putz', flecken=.32, feucht=.45), 'waende': [W('putz_b', 'putz', eg='baender', gewicht=.6), EG_BAND],
    'brandwand': {'farbe': '#c4b596'},
    'farben': {'wand': ['#e6d3a8', '#ecdfb8', '#d89a88', '#e4c4b2', '#b7c1a6', '#cbd2ba', '#bac7cc', '#e6d9b9', '#ddc8a6', '#e9e0cc', '#cfa89a', '#d9cfba', '#c0cabf', '#e8d8b2', '#d3c8ce', '#dedbd8'],
               'akzent': ['#3a2618', '#1d3326', '#4a1a1a', '#5a3a20', '#6b4a2a', '#22211f', '#28403c', '#7a5230']},
    'dach': {'form': 'walm', 'formen': [['walm', 3], ['sattel', 2]], 'neigung': 36, 'ueberstand': .10, 'flecken': .2, 'flechten': .05, 'kachel': 'ziegel', 'farben': ['#be8478', '#b0776b', '#a76f63', '#c0877a', '#9e6c62'], 'rinne': 0, 'brandmauer': .3, 'kamine': 1.5, 'gauben': {'anteil': .7, 'abstand': 3.8, 'hoch': .26}},
    'haus': {'breite': [9.5, 17], 'traufsprung': 1.3},
    'balkon': .12, 'balkonGeschosse': [1], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'streuung': .12, 'arkade': {'anteil': .2, 'tiefe': 2.4},
    'tueren': {'abstand': 17, 'mitte': .65, 'wand': 4.0}, 'hof': {'fenster': .75},
}
STEIN_F = ['#e2d9c8', '#cbc8c3', '#e0ceb0', '#b4b1ac', '#d8d3c8', '#c6b497', '#a3a09a']
PLATTEN = W('platten', 'stein', nur='eg', farben=['#8d8984', '#d9cdb6', '#6f6b67', '#c9c5bc', '#b39f86', '#a7a6a2', '#575554'], flecken=.25)
REGELN_NEU = {
    'feld': [2.6, 3.3], 'geschoss': HN, 'erdgeschoss': HEN, 'rand': .28,
    'wand': W('putz', 'putz', eg='platten', egAnteil=.75, familien=['n50', 'nwohn', 'nbalk'], flecken=.18, laufspuren=.25),
    'waende': [W('stein', 'stein', eg='platten', egAnteil=.35, familien=['n90', 'nraster'], flecken=.25, farben=STEIN_F), W('klinker_r', 'klinker_r', eg='platten', egAnteil=.6, familien=['n50', 'nwohn'], gewicht=.3, farben=['#d8d2c6']),
               W('klinker_d', 'klinker_d', familien=['nwohn', 'n90'], gewicht=.2, farben=['#c9c3b8']), PLATTEN],
    'brandwand': {'art': 'putz', 'farbe': '#c3beb2'},
    'farben': {'wand': ['#eae7e0', '#c9c6be', '#e2d3ae', '#b9bdbf', '#d9c1b0', '#dfdcd2', '#a9a9a6', '#cbcec2', '#d6c8ae', '#949a9d', '#e5ddca', '#c4a18d'], 'akzent': ['#3a3d40', '#1f4a3c', '#5a1f22', '#24405c', '#6a6d6e', '#7a5a34']},
    'dach': {'form': 'flach', 'neigung': 0, 'ueberstand': 0, 'flecken': .25, 'flechten': 0, 'kachel': 'flach', 'farben': ['#8f8d89', '#7c7b79', '#a09c94'], 'attika': ATT, 'kamine': 2.0},
    'haus': {'breite': [18, 34], 'traufsprung': .9},
    'staffel': {'ab': 14, 'anteil': .45, 'einzug': [1.8, 2.6], 'stufen': 1, 'hoehe': [.80, .86]},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'streuung': .1,
    'tueren': {'abstand': 21, 'mitte': .3, 'wand': 5.0}, 'hof': {'fenster': .9}, 'glas': {'spiegel': .36},
}
GRAU_L = ['#cfccc6', '#e0dcd2', '#bab8b4', '#d8d0c0', '#c6c2b9', '#e6e2d9', '#d5cbb8', '#b0b4b3']                                    # Grau und Sand; ein einziges Haus darf gelblich sein
REGELN_LINDEN = {
    'feld': [BF, 3.2], 'geschoss': 3.75, 'erdgeschoss': HE, 'rand': .32,
    'wand': W('sandstein', 'stein', eg='quader_l', familien=['a', 'b', 'c'], farben=['#d8d0c8', '#c8c3bd', '#dcd4ca', '#bcb7b2', '#d2c9bf', '#cac3ba'], flecken=.25, gewicht=1.),
    'waende': [W('grau', 'stein', eg='platten', egAnteil=.5, familien=['n90', 'nraster'], farben=['#cfc8c1', '#b5b0ac', '#dbd1c8', '#a19d9a'], gewicht=1., flecken=.25), W('putz', 'putz', eg='band_l', familien=['a', 'b', 'c'], farben=GRAU_L, gewicht=1.1), W('putz_n', 'putz', eg='platten', familien=['n50'], farben=GRAU_L, gewicht=.35), PLATTEN,
               W('quader_l', 'quaderputz', nur='eg', hausfarbe=.93), W('band_l', 'baender', nur='eg', hausfarbe=.93)],
    'brandwand': {'art': 'putz', 'farbe': '#b5afa3'},
    'farben': {'wand': GRAU_L, 'akzent': ['#22211f', '#2b3033', '#3a2618', '#1d3326', '#1c2a3e', '#3d4a52', '#4a1a1a', '#33291f']},
    'dach': {'form': 'mansarde', 'formen': [['mansarde', 1.6], ['flach', 1.2], ['walm', .5]], 'neigung': 28, 'ueberstand': .04, 'blech': 1, 'dicke': .08, 'flecken': .15, 'flechten': 0, 'kachel': 'schiefer', 'farben': ['#84888b', '#74797d', '#8f9293', '#7c8081', '#8a8580'], 'kacheln': [{'kachel': 'flach', 'gewicht': 12, 'formen': ['flach'], 'farben': ['#8f8d89', '#7c7b79', '#a09c94']}],
             'attika': ATT, 'rinne': 0, 'brandmauer': .3, 'kamine': 1.8, 'gauben': {'anteil': .85, 'abstand': 3.3, 'hoch': .2}},
    'haus': {'breite': [18, 32], 'traufsprung': .35},     # Berliner Traufhöhe: 22 m
    'staffel': {'ab': 17, 'anteil': .25, 'einzug': [1.8, 2.6], 'stufen': 1, 'hoehe': [.80, .86]},
    'balkon': .4, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'streuung': .1,
    'tueren': {'abstand': 21, 'mitte': .5, 'wand': 5.0}, 'hof': {'fenster': .85}, 'glas': {'spiegel': .34},
}
KLINK, STUCKH = ['kontor', 'wohn'], ['s', 'v']
REGELN_NORD = {
    'feld': [BN, 3.3], 'geschoss': 3.6, 'erdgeschoss': HEK, 'rand': .36,
    'wand': W('klinker_d', 'klinker_d', familien=KLINK, farben=['#ffffff', '#f4eeea', '#fff8f2', '#e8e4e2'], flecken=.3),
    'waende': [W('klinker_r', 'klinker_r', familien=['wohn'], gewicht=.45, farben=['#f0e2da', '#e2d2ca'], flecken=.35), W('rot_stuck', 'klinker_r', familien=['s'], eg='baender_h', farben=STUCK_F), W('weiss', 'putz', familien=['v'], eg='baender', farben=['#f0ede4', '#eae6da', '#e6e0d2', '#efe8d8'], flecken=.28), EG_BAND, EG_HELL],
    'brandwand': {'art': 'rot_stuck', 'farbe': '#d8cec4'},
    'farben': {'wand': ['#ffffff'], 'akzent': ['#16352c', '#1c2a3e', '#22211f', '#4a1a1a', '#23483c', '#2e2620', '#5a3a22', '#12303a']},
    'dach': {'form': 'walm', 'neigung': 38, 'ueberstand': .06, 'blech': 1, 'dicke': .08, 'flecken': .15, 'flechten': 0, 'kachel': 'schiefer', 'farben': ['#8a8f96', '#7c8188', '#989a9c', '#82888c', '#7db09c', '#6fa592'], 'rinne': 0, 'brandmauer': .3, 'kamine': 1.5, 'gauben': {'anteil': .75, 'abstand': 3.4, 'hoch': .22}},
    'haus': {'breite': [16, 28], 'traufsprung': .7}, 'staffel': {'ab': 20, 'anteil': .35, 'einzug': [1.4, 2.2], 'stufen': 1, 'hoehe': [.78, .84]},
    'balkon': .2, 'balkonGeschosse': [2, 3], 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'streuung': .12,
    'tueren': {'abstand': 19, 'mitte': .6, 'wand': 5.0}, 'hof': {'fenster': .8},
}


# ---------- Prüfhilfen ----------
def probe(pfad, nur=None):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    gr = [t.grenzen() for t in teile]
    cw = max(hi[0] - lo[0] + (hi[2] - lo[2]) * .5 for lo, hi in gr) + .35
    ch = max(hi[1] - lo[1] for lo, hi in gr) + .55
    sp = max(1, math.ceil(math.sqrt(len(teile) * ch / cw * 16 / 9)))
    obs = []
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0); obs.append(ob)
        lo, hi = gr[i]
        ob.location = ((i % sp) * cw - (lo[0] + hi[0]) / 2, 0, -(i // sp) * ch - lo[1])
        w_ = K._wand(t, 0, lo, hi) if t.meta.get('loch') and not t.rolle.startswith('anbau') else None
        if w_:
            w_.location = ob.location; w_.hide_render = False; obs.append(w_)
    zl = -(-len(teile) // sp)
    w = sc.world; w.use_nodes = True
    if 'Sky Texture' not in w.node_tree.nodes:
        sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
        w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    mitte = np.array(((sp - 1) * cw / 2, 0, -(zl - 1) * ch / 2 + ch / 2 - .25))
    cam.data.ortho_scale = max(sp * cw, zl * ch * 16 / 9) * 1.03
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
    for ob in obs + [cam]:
        bpy.data.objects.remove(ob)


def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges, flach = {}, 0., 0.
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            fl = np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))) / 2
            roh_ += fl; gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        ges += gew
        lo, hi = t.grenzen()
        if not t.rolle.startswith(('dach', 'anbau')) or t.meta.get('fern'):
            flach += (hi[0] - lo[0]) * (hi[1] - lo[1])
        print('  %-18s %6.1f m2  gewichtet %5.1f  %4d Dreiecke  Kasten %.2f x %.2f x %.2f' % (t.name, roh_, gew, sum(len(f[0]) - 2 for f in t.f), hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas; flach %.0f m2: etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.62 / ges), flach, 1024 * math.sqrt(.72 / flach)))
    print('Dreiecke zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile), 'in', len(K.teile), 'Teilen')


if PROBE:
    flaechen()
    for m in K.mats.values():   # das Leuchten trägt beim Backen nur den Glasanteil: im Probebild stört es
        for nd in m['mat'].node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Emission Strength'].default_value = 0
    if PROBE == '2':
        sys.exit(0)
    for i, nur in enumerate((os.environ.get('RAMPE_NUR') or '').split('/')):   # mehrere Gruppen, mit / getrennt: jede bekommt ihr Bild
        probe(a[2].replace('.png', '_%d.png' % i), nur.split(',') if nur else None)
    sys.exit(0)

ALLE = '_alle_%s.json' % NAME   # alle Teile mit ihren Angaben, wie sie aus dem Backen kommen: Vorlage der Spielarten, wird nicht ausgeliefert
K.teile.sort(key=lambda t: (t.name == 'krone_giebel', -(t.grenzen()[1][1] - t.grenzen()[0][1])))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser. Der Giebel steht 8,5 m neben seinem Ursprung: als letzter verdeckt er beim Backen niemanden


# Tiefes (Markisen, Vordächer) läge in der flachen Fernstufe plattgedrückt auf der Wand: dort zählt nur, was höchstens so weit vorsteht
FERN_BIS = {'og_balkon': 9, 'og_balkon_st': 9, 'eg_laden_a': .22, 'eg_neingang': .12, 'eg_neingang_c': .1, 'eg_schau': .14, 'eg_laden_s': .14}


def ohne_tiefes(ob, name):
    """Nimmt für das flache Fernbild weg, was weit vorsteht. An Balkonen bleibt die Brüstung stehen (der Körper in der Ferne trägt dieses Bild), nur die Konsolen darunter fallen weg: sie blieben als dunkle Punkte an der Wand"""
    if name not in FERN_BIS:
        return
    rest = (lambda f: any(v.co.z < -.2 for v in f.verts)) if name in ('og_balkon', 'og_balkon_st') else lambda f: False
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if rest(f) or any(-v.co.y > FERN_BIS[name] for v in f.verts)], context='FACES'); bm.to_mesh(ob.data); bm.free()


def backe_verbunden(art, bild, proben, obs, aktiv=None, rand=8, **kw):
    """Blender backt gewählte Objekte eines nach dem anderen und richtet dafür jedes Mal die ganze Szene neu ein: bei über 40 Teilen kostet das
    ein Vielfaches der Rechenzeit. Darum backen hier alle Teile als ein verbundenes Abbild in einem Zug; die Abwicklung ist dieselbe, das Ergebnis auch.
    Die Materialien rechnen im Raum des einzelnen Teils (Schrift, Türfelder): das Abbild trägt diesen Ort je Ecke als Zahl mit, und die Materialien lesen ihn für die Dauer des Backens von dort"""
    if NUR_FERN and aktiv is None:   # Atlas und Kacheln überspringen, nur die flachen Fernbilder neu
        return
    if len(obs) < 2:
        return BACKE(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
    namen = {t.ob: t.name for t in K.teile}
    for o in bpy.context.selected_objects:
        o.select_set(False)
    kopien = []
    for o in obs:
        c = o.copy(); c.data = o.data.copy(); K.sc.collection.objects.link(c); kopien.append(c)
        o.hide_render = True
    for c, o in zip(kopien, obs):
        if aktiv is not None:
            ohne_tiefes(c, namen[o])
        c.select_set(True)
        co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
        c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
    bpy.context.view_layer.objects.active = kopien[0]
    bpy.ops.object.join()
    ein = bpy.context.view_layer.objects.active
    um = []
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
        BACKE(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)
    finally:
        for t, von, zu in um:
            t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
        me = ein.data
        bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
        for o in obs:
            o.hide_render = False


if not REGELN:
    BACKE, K._backe = K._backe, backe_verbunden
    NETZ, K._netz, K._maske = K._netz, netz, maske
    rampe.schreibe_glb = lambda pfad, teile: glb(pfad, neue_laeden(teile))
    K.fertig(None)
    js = json.load(open(os.path.join(K.aus, NAME + '.json'), encoding='utf-8'))
    alle = {t['name']: t for t in js['teile'] if t['name'] != 'dach_muster'}
    js['teile'] = [*alle.values(), *({**alle[v], 'name': n, 'dreiecke': ZAHL[n]} for n, (v, _) in LAEDEN.items())]   # das flache Bild der Front teilen sie mit der Vorlage, ihr Schild hängt als anbau_wort davor
    for t in js['teile']:
        t['dreiecke'] = ZAHL.get(t['name'], 0 if t['name'].startswith('anbau_wort_') else t['dreiecke'])
    json.dump(js, open(os.path.join(K.aus, ALLE), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


# ---------- Spielarten: dieselben Teile (gruenderzeit.glb) und Bilder, andere Auswahl, Gewichte und Regeln ----------
def spielart(name, liste, regeln, kacheln):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als og und eg)"""
    js = json.load(open(os.path.join(K.aus, ALLE), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    if REGELN:   # Rolle und Angaben aus diesem Skript, Maße und Bildausschnitte aus dem letzten Backen
        for t in K.teile:
            for n in [t.name, *(n for n, (v, _) in LAEDEN.items() if v == t.name)]:
                if n in nach:
                    nach[n].update(rolle=t.rolle, **t.meta)
    teile = []; liste = [*liste, *((w, {}) for w in dict.fromkeys('anbau_wort_' + tn[3:] for tn, _ in liste if tn in LAEDEN))]   # zu jedem Laden sein Schild fürs Fernbild
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        if t['rolle'] in ('dg', 'anbau', 'arkade'):
            t.pop('loch', None)   # galt nur fürs Backen
        t.pop('boden', None)
        teile.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: K.kacheln[k] for k in kacheln})
    if name != NAME:
        js['glb'] = NAME
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)
SELTEN = .001   # Fenster, die nur über einen Gurt (reihe) an die Reihe kommen, nie als ganze Hausfamilie
LEBEN = [T('anbau_store'), T('anbau_gardine'), T('anbau_gardine_h')]


def haustyp(fam, erst, mitte, oben, gewicht, **wo):
    """Ein Mietshaustyp: Beletage, Regelgeschosse und oberstes Geschoss haben je ihr Fenster; die Gurtgesimse dazwischen tragen den Wechsel"""
    out = [T(mitte, familie=fam, gewicht=gewicht), T('lauf_gurt', ebene=[1], reihe=fam + '1' if erst else None, familien=[fam], **wo), T('lauf_gurt', ebene=[-1], reihe=fam + '9' if oben else None, familien=[fam], ab=3, **wo)]
    if erst:
        out.append(T(erst, familie=fam + '1', gewicht=SELTEN))
    if oben:
        out.append(T(oben, familie=fam + '9', gewicht=SELTEN))
    return out


KLASS = ['a', 'b', 'c', 'd']


def mietshaus(worte):
    """Die Teileliste der Gründerzeit. Jeder Haustyp hat seine Ladenfront: a die Holzfront mit Markise, b und c das gerade Steinportal und den Laden in Aluminium, nur die Ziegelhäuser d den Rundbogen; sonst steht der Bogen selten"""
    return [*haustyp('a', 'og_giebel', 'og_verdach', 'og_rund', 1.3), *haustyp('b', 'og_segment', 'og_stich', 'og_schlicht', 1.1), *haustyp('c', 'og_verdach', 'og_schlicht', 'og_stich', .8), *haustyp('d', 'og_giebel', 'og_stich', 'og_rund', .32),
            T('og_balkon'), T('og_balkon_st'), T('erker_og'), T('erkerfuss'), T('erkerdach'),
            *laeden(worte[0], worte[1], [(n, g * .22) for n, g in worte[2]], [(n, g * .8) for n, g in worte[3]], ('a',), ('b',), ('a', 'b'), ('b', 'c')), *laeden([], [], worte[2], [], None, None, ('d',), None), T('eg_schau', gewicht=1.1),
            T('eg_fenster', familien=['a', 'd'], gewicht=2.2), T('eg_fenster_b', familien=['b'], gewicht=2.2), T('eg_fenster', familien=['c'], gewicht=1.6), T('eg_tor', gewicht=1), T('eg_tuer', familien=['a', 'c'], gewicht=1), T('eg_tuer_b', familien=['b', 'c', 'd'], gewicht=1),
            T('sims'), T('sockel'), T('krone_giebel', waende=['klinker_r', 'klinker_g', 'putz_q'], ab=4), T('dach_gaube'), T('dach_kamin', gewicht=.6), T('dach_kamin_k'), T('dach_kamin_w'), T('eckkuppel'), T('anbau_rohr', anteil=.3), T('anbau_ausleger'), *LEBEN]


def laeden(holz, modern, bogen_, stein, fam_holz, fam_modern, fam_bogen, fam_stein):
    """Ladenfronten einer Sprache: [(Sorte, Gewicht)] je Bauform; Sorte '' ist die Vorlage selbst"""
    return [T(v + ('_' + n if n else ''), gewicht=g, **({'familien': list(f)} if f else {})) for v, l, f in (('eg_laden_a', holz, fam_holz), ('eg_laden_b', modern, fam_modern), ('eg_laden_c', bogen_, fam_bogen), ('eg_laden_s', stein, fam_stein)) for n, g in l]


DEUTSCH = [('buch', .8), ('blumen', .9), ('wein', .7), ('galerie', .5), ('cafe', .8)], [('mode', .6), ('apotheke', .8), ('schuhe', .8)], [('baeckerei', .9), ('cafe', .6), ('konditorei', .6), ('restaurant', .6), ('antik', .4), ('bistro', .5), ('hotel', .3)], [('mode', .6), ('schmuck', .5), ('feinkost', .6), ('teehaus', .4), ('schreibwaren', .5), ('reisebuero', .4), ('optik', .5), ('friseur', .5)]
TSCHECHISCH = [('knihy', .8), ('kvetiny', .9), ('vinoteka', .8), ('galerie', .5), ('cafe', .4)], [('lekarna', .9), ('optika', .8), ('salon', .4)], [('pekarna', .9), ('kavarna', .9), ('restaurace', .9), ('hotel', .4), ('antik', .4)], [('knihy', .6), ('vinoteka', .7), ('optika', .7), ('galerie', .5), ('cafe', .5), ('hotel', .4), ('antik', .4)]
UNGARISCH = [('konyvek', .8), ('virag', .9), ('borbolt', .8), ('galerie', .5), ('cafe', .4)], [('patika', .9), ('optika', .8), ('salon', .4)], [('pekseg', .9), ('kavehaz', .9), ('etterem', .9), ('hotel', .4), ('antik', .4)], [('konyvek', .6), ('borbolt', .7), ('optika', .7), ('galerie', .5), ('hotel', .4), ('antik', .4)]
UEBERALL = [('cafe', 1.), ('galerie', .8)], [('optika', .9), ('salon', .5), ('sport', .5)], [('bistro', .9), ('restaurant', .9), ('hotel', .6), ('antik', .6), ('cafe', .4)], [('optika', .7), ('galerie', .6), ('cafe', .5), ('hotel', .4), ('restaurant', .5), ('antik', .5)]
KACH = ['putz', 'baender', 'quaderputz', 'stein', 'klinker_r', 'klinker_g', 'dach']
for endung, worte in (('', DEUTSCH), ('_cz', TSCHECHISCH), ('_hu', UNGARISCH), ('_int', UEBERALL)):
    spielart('gruenderzeit' + endung, mietshaus(worte), K.regeln, KACH)


def palais(worte):
    """Die Teileliste der Altstadt: nur Bogenläden, dazu ein paar der alten Holzfronten"""
    return [T('og_barock2', familie='k', gewicht=1.2), T('og_barock', familie='k1', gewicht=SELTEN), T('lauf_gurt', ebene=[1], reihe='k1', familien=['k']), T('og_klassik', familie='l', gewicht=1), T('lauf_gurt', ebene=[1], familien=['l', 'm']),
            T('og_altfein', familie='m', gewicht=.8), T('og_balkon_st', gewicht=1), T('og_balkon', gewicht=.6), *laeden([(n, g * .4) for n, g in worte[0]], [], [(n, g * .6) for n, g in worte[2]], [(n, g * .4) for n, g in worte[3]], None, None, None, None), T('eg_schau', gewicht=.8), T('eg_altfenster', gewicht=1.8), T('eg_fenster_b', gewicht=.9),
            T('eg_portal', gewicht=1), T('eg_tuer_b', gewicht=.7), T('eg_tor', gewicht=.4), T('arkade_bogen'), T('sims_alt'), T('sockel'), T('dach_gaube'), T('dach_kamin_k'), T('dach_kamin', gewicht=.5), T('dach_kamin_w'), T('eckkuppel', anteil=.4), T('anbau_rohr', anteil=.3), T('anbau_ausleger', anteil=.1)]


for endung, worte in (('', DEUTSCH), ('_cz', TSCHECHISCH), ('_hu', UNGARISCH)):
    spielart('gruenderzeit_alt' + endung, palais(worte), REGELN_ALT, ['putz', 'baender', 'ziegel'])

NEUTRAL = [('boutique', .45), ('sport', .35), ('cafe', .4), ('salon', .3), ('bistro', .35), ('galerie', .3), ('hotel', .2), ('bar', .25), ('antik', .25), ('restaurant', .35)]   # Wörter, die in jeder dieser Städte so stehen können
spielart('gruenderzeit_neu', [T('og_n50', familie='n50', gewicht=1.), T('og_n90', familie='n90', gewicht=1.), T('og_nraster', familie='nraster', gewicht=.7), T('og_nfranz', familie='nwohn', gewicht=.7), T('og_nbalkon', familie='nbalk', gewicht=.12, balkon=None),
    *[T('eg_nladen_' + n, gewicht=g) for n, g in NEUTRAL], T('eg_nfenster', gewicht=1.3), T('eg_ntor', gewicht=.2, einmal=1), *[T('eg_neingang' + e_) for e_ in ('', '_b', '_c', '_d')],
    T('sims_neu'), T('sockel_n'), T('dach_technik'), T('dach_luefter')], REGELN_NEU, ['putz', 'stein', 'klinker_r', 'klinker_d', 'flach'])

spielart('gruenderzeit_nord', [T('og_kontor', familie='kontor', gewicht=.9), T('og_wohn', familie='wohn', gewicht=1), *haustyp('s', 'og_segment', 'og_stich', 'og_rund', .7), *haustyp('v', 'og_giebel', 'og_verdach', 'og_rund', .55), T('og_balkon', gewicht=1, familien=STUCKH),
    T('lauf_klinker', ebene=[1, -1], familien=KLINK), *[T('eg_kladen' + n, gewicht=g, familien=KLINK) for n, g in (('_apotheke', .4), ('_bar', .25), ('_blumen', .4), ('_cafe', .4), ('_wein', .35), ('_feinkost', .35), ('_teehaus', .3), ('_schreibwaren', .3), ('_optik', .3))], T('eg_ktor', familien=KLINK), T('eg_ktuer', familien=KLINK),
    T('og_wohn', rolle='eg', art='fenster', sitz=5, familie=None, familien=['wohn'], gewicht=1.8), T('og_kontor', rolle='eg', art='fenster', familie=None, familien=['kontor'], gewicht=1.8),
    *laeden([(n, g * .8) for n, g in DEUTSCH[0]], [], [(n, g * .3) for n, g in DEUTSCH[2]], [(n, g * .7) for n, g in DEUTSCH[3]], ['v'], None, ['s'], ['s', 'v']), T('eg_schau', gewicht=.9, familien=STUCKH), T('eg_fenster', gewicht=2., familien=['v']), T('eg_fenster_b', gewicht=2., familien=['s']), T('eg_tor', gewicht=.7, familien=STUCKH), T('eg_tuer', gewicht=1, familien=['v']), T('eg_tuer_b', gewicht=1, familien=['s']),
    T('sims_nord', familien=KLINK), T('sims', familien=STUCKH), T('sockel'), T('dach_gaube'), T('dach_kamin', gewicht=.6), T('dach_kamin_k'), T('dach_kamin_w'), T('eckkuppel', anteil=.3, familien=STUCKH), T('anbau_rohr', anteil=.3), T('anbau_ausleger', familien=STUCKH), *[(n, {**d, 'familien': STUCKH}) for n, d in LEBEN]], REGELN_NORD, ['klinker_d', 'klinker_r', 'putz', 'baender', 'schiefer'])


def linden():
    """Hauptstraßen im Zentrum von Berlin: Sandstein und Grau, wenig Farbe, fünf bis sechs Geschosse unter gleicher Traufe, Mansarde oder Flachdach; alte Fronten mit Verdachungen neben neuen in Steinplatten"""
    A3, NEUZ = ['a', 'b', 'c'], ['n90', 'nraster', 'n50']
    return [*haustyp('a', 'og_giebel', 'og_verdach', 'og_rund', .9), *haustyp('b', 'og_segment', 'og_stich', 'og_schlicht', .5), *haustyp('c', 'og_verdach', 'og_schlicht', 'og_stich', 1.), T('og_n90', familie='n90', gewicht=.9), T('og_nraster', familie='nraster', gewicht=.7), T('og_n50', familie='n50', gewicht=.35),
            T('og_balkon_st', gewicht=1, familien=A3), T('og_balkon', gewicht=.5, familien=A3), *laeden([], [(n, g * .8) for n, g in DEUTSCH[1]], [(n, g * .15) for n, g in DEUTSCH[2]], DEUTSCH[3], None, ('b', 'c'), ('a',), A3), T('eg_schau', gewicht=.8, familien=['a', 'b']),
            *[T('eg_nladen_' + n, gewicht=g * .9, familien=NEUZ) for n, g in [*NEUTRAL, ('mode', .3), ('optik', .3), ('friseur', .3), ('reisebuero', .3), ('apotheke', .3), ('schuhe', .35)]], T('eg_nfenster', gewicht=1.2, familien=NEUZ), *[T('eg_neingang' + e_, familien=NEUZ) for e_ in ('', '_b', '_c', '_d')],
            T('eg_fenster', gewicht=2.2, familien=['a', 'c']), T('eg_fenster_b', gewicht=2.2, familien=['b']), T('eg_tor', gewicht=.5, familien=A3), T('eg_tuer', gewicht=1, familien=['a', 'c']), T('eg_tuer_b', gewicht=1, familien=['b', 'c']),
            T('sims', familien=A3), T('sims_neu', familien=NEUZ), T('sockel', familien=A3), T('sockel_n', familien=NEUZ), T('dach_gaube'), T('dach_technik'), T('dach_luefter'), T('dach_kamin_k'), T('dach_kamin_w'), T('eckkuppel', anteil=.35, familien=A3), T('anbau_rohr', anteil=.2), *[(n, {**d, 'familien': A3}) for n, d in LEBEN]]


spielart('gruenderzeit_linden', linden(), REGELN_LINDEN, ['stein', 'putz', 'baender', 'quaderputz', 'schiefer', 'flach'])

# ---------- Vorschau ----------
if len(a) > 2 and not REGELN:
    for t in K.teile:
        if t.name not in ('sims', 'sockel') and t.rolle in ('sims', 'sockel', 'band'):
            t.rolle = 'aus'
    K.vorschau(a[2], reihen=[['eg_laden_a', 'eg_tor', 'eg_laden_b', 'eg_fenster', 'eg_laden_c'], ['og_giebel', 'og_giebel', 'og_segment', 'og_segment', 'og_giebel'], ['og_verdach', 'og_balkon', 'og_stich', 'og_balkon_st', 'og_verdach'], ['og_rund', 'og_schlicht', 'og_barock', 'og_barock2', 'og_klassik']],
               wand=(.74, .66, .48), akzent=(.02, .05, .03), feld=BF)
