# Bausatz Lateinamerika. Drei Backläufe (je ein Bildsatz), daraus neun Spielarten (je eine JSON und GLB):
#   lateinamerika           die gewöhnliche Straße von heute (Lima, Vororte überall): Betonskelett mit roten Hohlziegeln, zur Straße verputzt und
#                           bunt gestrichen, Brandwände roh, Läden mit Rolltor und gemalter Schrift, Gitter vor jedem Fenster, Flachdach mit
#                           Wassertank und Bewehrungseisen fürs nächste Geschoss, Kabel an der Fassade, dazwischen ältere Häuser mit hohen Holzläden
#   lateinamerika_block     Wohnblöcke mittlerer Höhe (Santiago, Bogotá, Lima): durchlaufende Balkone, Schiebefenster mit Rollläden
#   lateinamerika_br, _br_block   dasselbe mit portugiesischen Schildern für Brasilien
#   lateinamerika_kolonial  Kolonialstadt an der Karibik (Cartagena, Havanna) und Altstädte: dicke Mauern in kräftigen Farben mit weißen Faschen und
#                           farbigem Sockelband, hohe Nageltüren, Holzbalkone unter eigenem Ziegeldach, Fensterkörbe aus Holz und Eisen, Tonziegel
#   lateinamerika_stadt     Gründerzeit am Río de la Plata (Buenos Aires, Montevideo): Stuck nach Pariser Art, Eisenbalkone, hohe Fenstertüren
#                           mit Läden und Rollvorhängen, Eckläden, Kranzgesims mit Brüstung
#   lateinamerika_boca      La Boca in Buenos Aires: Häuser aus bunt gestrichenem Wellblech
#   lateinamerika_mexiko    mexikanische Altstadt: Flachdach hinter heller Brüstung, Rahmen aus Werkstein (cantera), gerade Eisengitter und Balkone
#   lateinamerika_brasil    brasilianische Altstadt (Salvador, Santa Teresa, Paraty): Segmentbögen in breiten weißen Rahmen, weiße Eckpfeiler, Pastellfarben
# Welche Spielart wo: lateinamerika ist die Vorgabe der Region, die übrigen Regeln (Gebiete und Höhen) stehen in src/welt/worldkitwahl.ts.
# Aufruf: blender -b --factory-startup -P lateinamerika.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_TEIL=neu|alt|mx: nur einen der drei Backläufe. RAMPE_PROBE=1: nur die rohen Teile rendern (ohne Backen), RAMPE_NUR=name,name: nur diese Teile.
# RAMPE_CPU=1: auf dem Prozessor backen (schneller, wenn die Grafikkarte von vielen Läufen zugleich belegt ist)
import bpy, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

R = math.radians
a = argumente()
PROBE, TEIL, NUR = bool(os.environ.get('RAMPE_PROBE')), os.environ.get('RAMPE_TEIL'), os.environ.get('RAMPE_NUR')
# Wörter der Ladenschilder: allgemeine Begriffe, keine Marken
WORTE = [
    # Spanisch
    'BODEGA', 'ABARROTES', 'FRUTAS', 'VERDURAS', 'VÍVERES', 'TIENDA', 'FERRETERÍA', 'PINTURAS', 'REPUESTOS', 'PANADERÍA', 'PASTELERÍA', 'HORNO', 'PAN CASERO', 'ABIERTO', 'CAFÉ', 'CAFÉ BAR', 'JUGOS', 'CONFITERÍA',
    'RESTAURANTE', 'COMEDOR', 'FONDA', 'PARRILLA', 'ASADERO', 'PICANTERÍA', 'CHICHERÍA', 'HELADERÍA', 'FARMACIA', 'DROGUERÍA', 'BOTICA', 'ÓPTICA',
    'LIBRERÍA', 'PAPELERÍA', 'ANTIGÜEDADES', 'ARTESANÍA', 'HAMACAS', 'SOMBREROS', 'RECUERDOS', 'TEJIDOS', 'ALPACA', 'LANAS', 'MANTAS', 'CERÁMICA', 'TEXTILES', 'JOYERÍA', 'GALERÍA',
    'ZAPATERÍA', 'PELUQUERÍA', 'BARBERÍA', 'SASTRERÍA', 'FLORERÍA', 'MERCERÍA', 'CERRAJERÍA', 'LAVANDERÍA', 'MUEBLERÍA', 'IMPRENTA', 'CARNICERÍA', 'TAPICERÍA', 'RELOJERÍA', 'BICICLETAS', 'KIOSCO',
    'TAQUERÍA', 'NEVERÍA', 'MISCELÁNEA', 'TORTILLERÍA', 'TLAPALERÍA', 'ANTOJITOS',
    # Portugiesisch
    'PADARIA', 'CONFEITARIA', 'BOTECO', 'LANCHONETE', 'SUCOS', 'RESTAURANTE E BAR', 'CHURRASCARIA', 'SORVETERIA', 'MERCEARIA', 'MERCADINHO', 'EMPÓRIO', 'HORTIFRUTI', 'LIVRARIA', 'PAPELARIA', 'ARTESANATO', 'ATELIÊ', 'JOALHERIA',
    'FARMÁCIA', 'DROGARIA', 'SAPATARIA', 'BARBEARIA', 'FERRAGENS', 'TINTAS', 'LAVANDERIA', 'CHAVEIRO', 'AÇOUGUE', 'FLORICULTURA', 'COSTUREIRA', 'BAZAR', 'ANTIGUIDADES']
SCHRIFT = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'schrift.png')
INTER = {'id': 'Inter', 'quelle': 'https://github.com/rsms/inter',
         'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Ladenschilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
DRECK = (.12, .10, .08)


def schriftbogen(pfad):
    """Ein Bild mit allen Wörtern untereinander (weiß auf schwarz, jedes Feld 4:1), fett und abwechselnd schräg wie vom Schildermaler.
    Die Umrisse werden hier selbst gefüllt (Umlaufzahl): Blenders Füllung schließt bei D, R und M dieser Schrift Dreiecke, die nicht hineingehören"""
    from mathutils.geometry import interpolate_bezier
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f, n, F = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Inter.woff2')), len(WORTE), 4
    B, H = 512 * F, 128 * F
    bild = np.zeros((H * n, B), np.float32)
    for i, w in enumerate(WORTE):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = f; c.size = 1; c.shear = .22 if i % 3 == 1 else 0; c.space_character = 1.12
        o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        ringe = []
        for sp in o.to_curve(bpy.context.evaluated_depsgraph_get()).splines:
            bp = sp.bezier_points; r = []
            for p, q in zip(bp, list(bp[1:]) + [bp[0]]):
                r += [(v[0], v[1]) for v in interpolate_bezier(p.co, p.handle_right, q.handle_left, q.co, 9)[:-1]]
            ringe.append(np.array(r))
        o.to_curve_clear()
        al = np.concatenate(ringe); lo, hi = al.min(0), al.max(0)
        m = min(3.4 / max(hi[0] - lo[0], .01), .66 / max(hi[1] - lo[1], .01))
        yy, feld = (np.arange(H) + .5) / H - .5, np.zeros((H, B + 1), np.int32)
        for r in ringe:
            r = (r - (lo + hi) / 2) * m
            for (xa, ya), (xb, yb) in zip(r, np.roll(r, -1, 0)):
                if ya == yb:
                    continue
                z = np.nonzero((yy >= min(ya, yb)) & (yy < max(ya, yb)))[0]
                x = xa + (yy[z] - ya) / (yb - ya) * (xb - xa)
                np.add.at(feld, (z, np.clip(np.ceil((x / 4 + .5) * B - .5).astype(int), 0, B)), 1 if yb > ya else -1)
        voll, fett = np.cumsum(feld, 1)[:, :B] != 0, None
        for dx, dy in ((0, 0), (.011, 0), (-.011, 0), (0, .01), (0, -.01), (.008, .007), (-.008, .007), (.008, -.007), (-.008, -.007)):   # fetter Pinselstrich
            v = np.roll(voll, (round(dy * H), round(dx * B / 4)), (0, 1)); fett = v if fett is None else fett | v
        bild[i * H:(i + 1) * H] = fett
    bild = bild.reshape(128 * n, F, 512, F).mean((1, 3))
    im = bpy.data.images.new('schrift', 512, 128 * n); px = np.ones((128 * n, 512, 4), np.float32); px[:, :, :3] = bild[:, :, None]
    im.pixels.foreach_set(px.ravel()); im.filepath_raw = pfad; im.file_format = 'PNG'; im.save()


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
    rand = k.math('MAXIMUM', k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', v, .5)), .38, .56), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', u, .5)), .46, .52))
    c = k.mix(k.mal(rand, k.spanne(k.rauschen(9, 3, versatz=8.8), .44, .60, 0, .55)), c, (.44, .41, .36))   # an den Rändern abgerieben
    c = k.mix(k.spanne(k.rauschen(26, 2, sx=.05, versatz=6.1), .66, .70, 0, .35), c, (.44, .41, .36))        # feine Kratzer statt weißer Flocken
    c, r, nrm = K._altern(k, c, .7, .6, .08, .45, 0, DRECK, .003, 0, None)
    k.fertig(c, r, nrm)


def schilder(K, an, breite, y, h, z, liste, dicke=.045):
    """Ladenschilder als eigene flache Stücke: der Baukasten legt sie genau über die Öffnung der Läden aus `an` und dehnt sie mit. So bekommt derselbe Laden viele Namen.
    liste: [(kurz, Wort, Grundfarbe, Schriftfarbe)]. Jeder Laden bekommt genau eins: das erste mit 1/n, das nächste mit 1/(n-1) …, das letzte immer, wo noch keins hängt"""
    for i, (kurz, wort, grund, schrift) in enumerate(liste):
        schild(K, 'schild_' + kurz, wort, -breite / 2 + .05, y + .035, breite - .10, h - .07, grund, schrift)
        K.mats['schild_' + kurz]['dichte'] = 1.05
        b = K.teil('anbau_schild_' + kurz, 'anbau', platz='mitte', dehnen=1, an=an, hoehe=0, anteil=round(1 / (len(liste) - i), 3), geschosse='eg', fern=1)
        b.quader(-breite / 2, y, z, breite / 2, y + h, z + dicke, 'schild_' + kurz, ohne='h')


def namen(*kurz, an=None, leer=0):
    """Für die Listen der Spielarten: diese Schilder eines Ladens, mit passenden Anteilen. leer: so viele Lose ohne Schild"""
    return [('anbau_schild_' + n, {'anteil': round(1 / (len(kurz) + leer - i), 3), **({'an': an} if an else {})}) for i, n in enumerate(kurz)]


PACKUNG = [(.42, .05, .04), (.66, .60, .46), (.60, .40, .06), (.06, .13, .32), (.09, .24, .10), (.24, .12, .06), (.68, .68, .66), (.55, .20, .04), (.20, .32, .42), (.36, .08, .05)]   # Dosen und Schachteln
OBST = [(.62, .24, .03), (.68, .52, .06), (.20, .34, .05), (.50, .05, .03), (.66, .34, .05), (.36, .42, .08), (.30, .05, .08)]                          # Orangen, Bananen, Limetten, Äpfel, Mangos, Avocados, Pflaumen
BUECHER = [(.24, .04, .03), (.05, .08, .18), (.07, .16, .09), (.22, .12, .06), (.55, .48, .36), (.05, .05, .05), (.40, .26, .08), (.16, .05, .10)]


def ware(K, name, bx=.13, by=.30, misch=.12, grund=(.40, .22, .10), etikett_=.7, rund=False, palette=PACKUNG, sorte=0.):
    """Regale voller Packungen im Halbdunkel eines Ladens: Bretter, darauf Schachteln und Dosen mit hellem Etikett"""
    k = K._neu(name, None, .8)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, bx)), k.math('FLOOR', k.math('DIVIDE', k.y, by)), 0.))
    fx, fy = k.math('FRACT', k.math('DIVIDE', k.x, bx)), k.math('FRACT', k.math('DIVIDE', k.y, by))
    hoch = k.spanne(k.grau(w.outputs['Color']), 0, 1, .55, .9)                                   # jede Packung ist anders hoch
    da = k.mal(k.mal(k.spanne(fx, .06, .10), k.spanne(fx, .96, .92)), k.mal(k.spanne(fy, .12, .14), k.math('LESS_THAN', fy, hoch)))
    if rund:                                                                                     # Brote und Früchte: runde Stücke statt Schachteln
        ux, uy = k.math('DIVIDE', k.math('SUBTRACT', fx, .5), .47), k.math('DIVIDE', k.math('SUBTRACT', fy, .44), .32)
        d = k.math('SQRT', k.plus(k.mal(ux, ux), k.mal(uy, uy)))
        da = k.spanne(d, 1., .92)
    farbe = w.outputs['Color']
    if palette:                                                                                  # echte Warenfarben statt beliebiger Zufallsfarben; sorte: so breit liegt dieselbe Sorte nebeneinander
        zahl = w.outputs['Value']
        if sorte:
            w2 = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
            k.setze(w2.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.plus(k.x, 3.02), sorte)), 7., 0.)); zahl = w2.outputs['Value']
        rampe = k.n('ShaderNodeValToRGB'); r_ = rampe.color_ramp; r_.interpolation = 'CONSTANT'
        while len(r_.elements) < len(palette):
            r_.elements.new(.5)
        for i, f in enumerate(palette):
            r_.elements[i].position = i / len(palette)
        for i, f in enumerate(palette):
            r_.elements[i].color = (*f, 1)
        k.setze(rampe.inputs[0], zahl)
        farbe = k.farbmal(rampe.outputs[0], k.vek(*[k.spanne(k.grau(w.outputs['Color']), 0, 1, .7, 1.2)] * 3))
    c = k.mix(misch, farbe, grund)
    if rund:
        c = k.farbmal(c, k.vek(*[k.spanne(k.plus(d, k.mal(uy, -.45)), 1.2, .0, .45, 1.2)] * 3))
    etikett = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('DIVIDE', fy, hoch), .55)), .17, .15), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', fx, .5)), .36, .33))
    c = k.mix(k.mal(etikett, 0. if rund else etikett_), c, (.62, .58, .50))
    c = k.mix(da, (.035, .03, .025), c)                                                          # Lücken und Schatten zwischen den Packungen
    c = k.mix(k.spanne(fy, .12, .10), c, (.20, .14, .09))                                        # Regalbrett
    c = k.farbmal(c, k.vek(*[k.spanne(k.y, 2.4, .2, .45, .95)] * 3))                             # oben unter der Decke ist es dunkler
    k.fertig(c, .6, None)


def gewebe(K, name, breite=.06, satt=(.80, .42, .30), grund=(.42, .05, .06)):
    """Gewebte Hängematten und Decken: schmale bunte Streifen, dazwischen dunkle Fäden"""
    k = K._neu(name, None, .7)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D')
    k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.y, breite)), 0., 0.))
    c = k.mix(.40, k.farbmal(w.outputs['Color'], satt), grund)
    c = k.mix(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, breite * 4)), .5)), .44, .47, 0, 1), c, (.02, .02, .03))
    c, r, nrm = K._altern(k, c, .9, .4, .12, .15, 0, DRECK, 0, 0, None)
    k.fertig(c, r, nrm)


def streifen(K, name, a_=(.74, .70, .60), b_=(.13, .30, .20), breite=.26):
    """Gestreifter Markisenstoff"""
    k = K._neu(name, None, .7)
    s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, breite)), .5)), .24, .26, 0, 1)
    c, r, nrm = K._altern(k, k.mix(s, a_, b_), .9, .5, .14, .3, 0, DRECK, 0, 0, None)
    k.fertig(c, r, nrm)


def laub(K, name, dunkel=(.02, .055, .012), hell=(.09, .19, .035), bluete=None, anteil=.5):
    """Blattwerk ohne Foto: fleckiges Grün mit tiefen Schatten, auf Wunsch mit Blüten (Bougainvillea, Geranien)"""
    if name == 'laub':
        laub(K, 'laub_d', dunkel=(.008, .022, .005), hell=(.020, .050, .011))      # das Innere des Buschs: so dunkel, dass man seine Flächen nicht sieht
    k = K._neu(name, None, .8 if name != 'laub_d' else .4)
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
    """Dünner Stab zwischen zwei beliebigen Punkten (Eisen, Leinen, Kabel). Alle Seiten liegen im Bild als EIN Streifen nebeneinander:
    einzeln abgewickelt bräuchte jede ihren eigenen Rand, und Gitter fräßen den halben Bildsatz"""
    p, q = np.array(p, float), np.array(q, float)
    l = np.linalg.norm(q - p); ax = (q - p) / l; w = d * math.sin(math.pi / n)
    b._stab = getattr(b, '_stab', 0) + 1; o = -1. - (b._stab % 400) * .2
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * i / n) * h + math.sin(2 * math.pi * i / n) * g) * d / 2 for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])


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


def busch(b, c, r, mat, saat=1, s=(1., 1., 1.), blatt=None, dicht=.72, kern=None, kg=.80):
    """Laubmasse: ein dunkler Kern, darauf viele kleine spitze Blätter. Jedes Blatt wächst mit seinem Ansatz aus dem Kern (nichts schwebt frei daneben)
    und hängt schräg nach unten ab wie eine Schindel, einige stehen weiter ab. blatt: Länge in Metern, dicht: wie viel vom Kern sie verdecken"""
    rz = random.Random(saat)
    l0 = blatt or min(max(.065, r * .38), .15)
    n_, m_ = (10, 4) if r > .27 else (8, 3)
    klumpen(b, c, r * kg, kern or (mat + '_d' if mat == 'laub' else mat), n=n_, m=m_, saat=saat, s=s, wild=.10)             # kern, kg: anderer Stoff und Größe des Kerns (Bougainvillea: grünes Laub unter den Blüten)
    a_ = 4 * math.pi * r * r * ((s[0] * s[1]) ** 1.6 + (s[0] * s[2]) ** 1.6 + (s[1] * s[2]) ** 1.6) ** .625 / 3 ** .625
    n = max(26, int(a_ * dicht / (l0 * l0 * .42)))
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; rr = math.sqrt(1 - y * y); f = i * 2.39996 + rz.random() * .8
        d = np.array((rr * math.sin(f), y, rr * math.cos(f)))
        if d[2] < -.30:   # zur Wand hin sieht sie niemand
            continue
        p = np.array(c) + d * np.array(s) * r * (kg - .08) * (1 if kern is None else .92 + .3 * rz.random())
        d = d / np.array(s); d /= np.linalg.norm(d)
        g = np.array((rz.random() - .5, -.80 + rz.random() * 1.0, rz.random() - .5)); g = g - d * (g @ d); g /= np.linalg.norm(g)
        auf = math.radians(14 + 52 * rz.random() ** 1.6)                                     # so weit steht das Blatt vom Kern ab
        ax = g * math.cos(auf) + d * math.sin(auf); h = np.cross(ax, d); h /= np.linalg.norm(h)
        l = l0 * (.75 + rz.random() * .6); w = l * (.27 + rz.random() * .10)
        b.flaeche([tuple(p), tuple(p + ax * l * .45 + h * w), tuple(p + ax * l), tuple(p + ax * l * .45 - h * w)], mat)


def geranienstoff(K):
    """Laub und Blüten der Geranien als zwei Stoffe (Fotos gemessen: Rot Farbton 358 bis 3, Laub 65 bis 78). Früher war das Rot über den ganzen Ballen gemalt"""
    laub(K, 'geranie', dunkel=(.030, .055, .014), hell=(.13, .20, .045)); laub(K, 'bluete', dunkel=(.24, .006, .006), hell=(.64, .020, .018))


def geranie(b, c, r, saat):
    """Geranie im Topf. c: Mitte des Topfrands, r: halbe Breite des Laubs. Lockeres grünes Laub aus runden Blättern, das über den Rand hängt,
    darüber auf dünnen Stielen vier bis sieben kleine Blütenköpfe. Rot ist höchstens ein Viertel der Ansicht"""
    rz = random.Random(saat); gross = r > .2
    m, s, auf = np.array((c[0], c[1] + r * .62, c[2])), np.array((1., .74, 1.)), np.array((0., 1., 0.))
    klumpen(b, tuple(m), r * .74, 'geranie', n=7 if gross else 6, m=2 if gross else 1, saat=saat, s=tuple(s), wild=.35)
    lr = min(max(.034, r * .21), .055); anz = int(4 * math.pi * r * r * .5 / (2.6 * lr * lr)); ecken = 6 if gross else 5
    for i in range(anz):
        y = 1 - 1.55 * (i + .5) / anz; rr = math.sqrt(1 - y * y); f = i * 2.39996 + rz.random() * .6
        d = np.array((rr * math.sin(f), y, rr * math.cos(f))); p = m + d * s * r * (.80 + .34 * rz.random())
        if d[2] < -.5 or p[2] < .03:   # zur Wand hin sieht sie niemand
            continue
        nr = d * .8 + auf * .6 + np.array([rz.random() - .5 for _ in range(3)]) * .8; nr /= np.linalg.norm(nr)
        u = np.cross(nr, (.1, .2, 1.) if abs(nr[1]) > .8 else auf); u /= np.linalg.norm(u); v = np.cross(nr, u); g = lr * (.75 + .5 * rz.random()); w = rz.random()
        b.flaeche([tuple(p + (u * math.cos(w + 2 * math.pi * q / ecken) + v * math.sin(w + 2 * math.pi * q / ecken)) * g * (.88 + .22 * rz.random())) for q in range(ecken)], 'geranie')
    koepfe = 7 if gross else 5 if r > .16 else 4
    for i in range(koepfe):
        y = .95 - .70 * i / (koepfe - 1); rr = math.sqrt(1 - y * y); f = saat + i * 2.39996 + rz.random() * .5
        d = np.array((rr * math.sin(f), y, rr * math.cos(f)))
        if d[2] < -.3:
            d[2] = -d[2]
        fuss, kopf = m + d * s * r * .68, m + d * s * r * 1.0 + auf * (.05 + .05 * rz.random()); kopf[2] = max(kopf[2], .06)
        stange(b, tuple(fuss), tuple(kopf), .008, 'geranie')
        klumpen(b, tuple(kopf), min(max(.028, r * .19), .050) * (.8 + .4 * rz.random()), 'bluete', n=6 if gross else 5, m=2 if gross else 1, saat=saat * 7 + i, s=(1.1, .8, 1.1), wild=.35)


def tuch(b, x0, x1, y0, y1, z, mat, n=4):
    """Hängendes Wäschestück, von beiden Seiten zu sehen: Falten, zwischen den Klammern durchhängender Saum, schiefe Unterkante"""
    rz = random.Random(int(abs(x0) * 977 + abs(y0) * 131 + abs(z) * 57)); s = (rz.random() - .5) * .10 * min(1, y1 - y0); q = []
    for i in range(n + 1):
        f = i / n; q.append((x0 + (x1 - x0) * f, y1 - (.022 if i % 2 else 0), z + (.012 if i % 2 else -.004), x0 + (x1 - x0) * (f + (rz.random() - .5) * .10), y0 + s * (1 - 2 * f) + (rz.random() - .5) * .035, z + (.045 if i % 2 else -.030) * (.6 + .8 * rz.random())))
    for a_, c_ in zip(q, q[1:]):
        beid(b, [a_[3:], c_[3:], c_[:3]], mat, d=(0, 0, -.005)); beid(b, [a_[3:], c_[:3], a_[:3]], mat, d=(0, 0, -.005))   # Dreiecke: ein windschiefes Viereck teilt sich hinten anders als vorn


def hemd(b, x, y1, z, w, h, mat):
    """Hemd, am Saum aufgehängt: Leib, zwei Ärmel, die nach unten fallen"""
    tuch(b, x - w * .30, x + w * .30, y1 - h, y1, z, mat, n=3)
    for s in (-1, 1):
        P = [(x + s * w * .14, y1 - h, z), (x + s * w * .30, y1 - h * 1.27, z), (x + s * w * .50, y1 - h * 1.20, z), (x + s * w * .30, y1 - h * .78, z)]
        beid(b, P if s > 0 else P[::-1], mat, d=(0, 0, -.005))


def hose(b, x, y1, z, w, h, mat):
    """Hose, am Bund aufgehängt"""
    beid(b, [(x - w * .5, y1 - h * .30, z), (x + w * .5, y1 - h * .30, z), (x + w * .46, y1, z), (x - w * .46, y1, z)], mat, d=(0, 0, -.005))
    for s in (-1, 1):
        xa, xb = sorted((x + s * w * .03, x + s * w * .5)); beid(b, [(xa, y1 - h * (.96 if s < 0 else 1), z + .03), (xb, y1 - h * (.99 if s < 0 else .96), z - .01), (xb, y1 - h * .30, z), (xa, y1 - h * .30, z)], mat, d=(0, 0, -.005))


def leine(b, stuecke, y, z):
    """Wäsche an einer Leine: (Art, Mitte, Breite, Länge, Stoff)"""
    for art, x, w, l, m_ in stuecke:
        tuch(b, x - w / 2, x + w / 2, y - l, y, z, m_) if art == 't' else (hemd if art == 'h' else hose)(b, x, y, z, w, l, m_)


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


RAUM = [0]


def raum(b, w, h, zv, zh, rueck, mat='innen', y0=0.):
    """Ladenraum hinter einer Öffnung: Rückwand mit der Auslage, Wangen, Decke und Boden, alle nach innen sichtbar"""
    x0, x1 = -w / 2, w / 2; RAUM[0] = (RAUM[0] + 1) % 7; y0, h = y0 + .003 * RAUM[0], h - .003 * RAUM[0]      # jeder Raum etwas anders hoch: an Hausecken schneiden sich zwei Läden, gleich hohe Böden flimmern dann
    b.viereck((x0, y0, zh), (x1, y0, zh), (x1, h, zh), (x0, h, zh), rueck)
    b.viereck((x0, h, zh), (x0, h, zv), (x0, y0, zv), (x0, y0, zh), mat); b.viereck((x1, h, zv), (x1, h, zh), (x1, y0, zh), (x1, y0, zv), mat)
    b.viereck((x1, h, zh), (x1, h, zv), (x0, h, zv), (x0, h, zh), mat); b.viereck((x0, y0, zv), (x1, y0, zv), (x1, y0, zh), (x0, y0, zh), mat)


def schraege(b, x0, x1, ya, za, yb, zb, oben, seite):
    """Schräg angekippte Auslage (Obst, Brot, Bücher): vorn bei za in Höhe ya, hinten bei zb in Höhe yb; darunter ein geschlossener Kasten"""
    b.viereck((x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb), oben)
    b.viereck((x0, 0, za), (x1, 0, za), (x1, ya, za), (x0, ya, za), seite)
    b.flaeche([(x0, 0, zb), (x0, 0, za), (x0, ya, za), (x0, yb, zb)], seite); b.flaeche([(x1, 0, za), (x1, 0, zb), (x1, yb, zb), (x1, ya, za)], seite)


# ---------- Gerechnete Kacheln: gemeinsame Hilfen ----------
def ablage(ordner, farbe, h, px, rauh, ao, quelle, lizenz='CC0 1.0'):
    """Schreibt eine gerechnete Kachel als Texturordner wie in der Sammlung. farbe linear, h Höhe in Metern, px Meter je Bildpunkt"""
    nr = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px), -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px), np.ones_like(h)], 2)
    nr /= np.linalg.norm(nr, axis=2, keepdims=True)
    os.makedirs(ordner, exist_ok=True)
    drei = lambda a_: np.repeat(np.clip(a_, 0, 1)[:, :, None], 3, 2)
    for karte, bild in (('color', nach_srgb(np.clip(farbe, 0, 1))), ('normal', nr * .5 + .5), ('rough', drei(rauh)), ('ao', drei(ao)), ('disp', drei((h - h.min()) / (h.max() - h.min())))):
        schreibe(os.path.join(ordner, karte + '.jpg'), bild.astype(np.float32))
    json.dump({'quelle': quelle, 'lizenz': lizenz}, open(os.path.join(ordner, 'meta.json'), 'w', encoding='utf-8'))
    return ordner


def einmal(ordner, rechne):
    """Rechnet eine Kachel; mit RAMPE_KACHELN=alt bleibt eine schon gerechnete stehen (Proben, zweiter Backlauf)"""
    if not (os.environ.get('RAMPE_KACHELN') == 'alt' and os.path.exists(os.path.join(ordner, 'meta.json'))):
        rechne(ordner)
    return ordner


def stufe(a_, x0, x1):
    """Weicher Übergang von 0 bei x0 nach 1 bei x1"""
    q = np.clip((a_ - x0) / (x1 - x0), 0, 1)
    return q * q * (3 - 2 * q)


class Flaeche:
    """Nahtlose Kachel aus ny x nx Bildpunkten, jeder px Meter groß: Rauschen und Weichzeichnen im Maß des Hauses"""

    def __init__(self, nx, ny, px, saat):
        self.nx, self.ny, self.px, self.rz = nx, ny, px, np.random.default_rng(saat)
        self.fx, self.fy = np.meshgrid(np.fft.rfftfreq(nx, px), np.fft.fftfreq(ny, px))   # Wellen je Meter
        self.X, self.Y = (q.astype(np.float32) for q in np.meshgrid((np.arange(nx) + .5) * px, (np.arange(ny) + .5) * px))

    def rausch(self, lo, hi, sx=1., sy=1.):
        """Rauschen mit lo bis hi Wellen je Meter, Streuung 1. sx, sy: so viel länger sind die Wellen quer und hoch"""
        f = np.hypot(self.fx * sx, self.fy * sy)
        a_ = np.fft.irfft2(np.fft.rfft2(self.rz.standard_normal((self.ny, self.nx))) * ((f >= lo) & (f <= hi)) / np.maximum(f, 1e-3), s=(self.ny, self.nx))
        return ((a_ - a_.mean()) / a_.std()).astype(np.float32)

    def weich(self, a_, s_):
        """Gauß mit s_ Metern Streuung"""
        return np.fft.irfft2(np.fft.rfft2(a_) * np.exp(-2 * (np.pi * s_) ** 2 * (self.fx ** 2 + self.fy ** 2)), s=(self.ny, self.nx)).astype(np.float32)


def fels(K, tex, n):
    """Farbe (linear, Mittel 1) und Tiefe (Mittel 0) einer Aufnahme"""
    c = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3]); t = lade(K._tex(tex, 'disp'), n, True)[:, :, 0]
    if tex == 'Rock050':   # helle Flechten und dunkle Flecken der Aufnahme herausrechnen: sonst erkennt man denselben Stein an jedem Haus wieder
        F = Flaeche(n, n, 1 / n, 0); c = c / np.stack([F.weich(c[:, :, k], .035) for k in range(3)], 2); c = np.clip(c, .35, 1.9)
    return c / c.reshape(-1, 3).mean(0), t - t.mean()


def blass(K, ordner, tex, grau, farbe, n=1024, flechten=0.):
    """Dieselbe Aufnahme heller und blasser: alte Tondächer sind in der Sonne orangebraun bis schwärzlich, nicht dunkelrot. flechten: Anteil dunkler Krusten, die über mehrere Ziegel laufen"""
    c = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3]); c = (c * (1 - grau) + (c @ np.array((.21, .72, .07), np.float32))[:, :, None] * grau) * np.array(farbe, np.float32)
    if flechten:
        F = Flaeche(n, n, 4.2 / n, 3); m = (stufe(F.rausch(.5, 2.2) + .45 * F.rausch(4, 40), 1.0, 1.9) * flechten)[:, :, None]
        c = c * (1 - m) + (c.mean(2, keepdims=True) * .35 + np.array((.045, .043, .036), np.float32)) * m
    os.makedirs(ordner, exist_ok=True); schreibe(os.path.join(ordner, 'color.jpg'), nach_srgb(np.clip(c, 0, 1)).astype(np.float32))
    for karte in ('normal', 'rough', 'ao', 'disp'):
        if K._tex(tex, karte):
            schreibe(os.path.join(ordner, karte + '.jpg'), lade(K._tex(tex, karte), n, True)[:, :, :3])
    q = json.load(open(os.path.join(os.path.dirname(K._tex(tex, 'color')), 'meta.json'), encoding='utf-8'))
    json.dump({'quelle': q.get('quelle') or q.get('url') or tex, 'lizenz': q.get('lizenz', 'CC0 1.0')}, open(os.path.join(ordner, 'meta.json'), 'w', encoding='utf-8'))
    return ordner


GERECHNET = 'gerechnet in scripts/blender/lateinamerika.py'


def mosaik(ordner, breite=1.28, n=1024):
    """Pastilhas: Glasmosaik der Wohnblöcke, Steinchen von 3 cm in geraden Reihen. Farblos, die Farbe kommt vom Haus"""
    F = Flaeche(n, n, breite / n, 21); z = 40; i, j = (F.X / breite * z).astype(int) % z, (F.Y / breite * z).astype(int) % z
    u, v = (F.X / breite * z) % 1, (F.Y / breite * z) % 1; d = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * breite / z
    zahl = lambda a_, b_: F.rz.uniform(a_, b_, (z, z)).astype(np.float32)[j, i]
    m = stufe(d, .0010, .0024) * (zahl(0, 1) > .004); ton = zahl(.93, 1.07) * np.where(zahl(0, 1) > .94, .84, 1.) * (1 + .05 * F.rausch(.7, 3))
    f = (.74 * ton * m + .46 * (1 - m)) * (1 + .02 * F.rausch(20, 200)); h = m * (.0010 + zahl(0, .0003))
    return ablage(ordner, np.repeat(f[:, :, None], 3, 2) * np.array((1., .995, .97)), h, breite / n, .30 + .5 * (1 - m), .75 + .25 * m, GERECHNET)


def lochziegel(ordner, breite=2.0, n=1024):
    """Hohlziegel (bloque rayado, 33 x 20 cm) mit waagerechten Rillen, grob vermauert: der Zementmörtel quillt aus den Fugen und ist über die Kanten verschmiert"""
    F = Flaeche(n, n, breite / n, 22); rausch, rz = F.rausch, F.rz; ny, nx = 10, 6
    Y = F.Y / breite * ny + .022 * rausch(.4, 2); j = np.floor(Y).astype(int) % ny; v = Y % 1; X = F.X / breite * nx + .5 * (j % 2) + (rz.random(ny) * .10 - .05)[j] + .008 * rausch(1, 5); i = np.floor(X).astype(int) % nx; u = X % 1
    zahl = lambda a_, b_: rz.uniform(a_, b_, (ny, nx)).astype(np.float32)[j, i]
    d = np.minimum(np.minimum(u, 1 - u) * breite / nx, np.minimum(v, 1 - v) * breite / ny) + .0012 * rausch(12, 70); m = stufe(d, .005, .010)
    rille = .5 + .5 * np.cos(2 * np.pi * v * 11); rille = stufe(rille, .55, .95) * m * stufe(np.minimum(v, 1 - v), .06, .10)
    schmier = stufe(rausch(2, 9) + .5 * rausch(10, 60) - d * 42, .15, .75) * m * .85                                                  # verschmierter Mörtel, dicht an der Fuge
    ton = zahl(.68, 1.30)[:, :, None] * np.stack([np.ones((n, n)), zahl(.90, 1.12), zahl(.82, 1.14)], 2)
    brand = (stufe(rausch(.9, 14, 1, .35) + zahl(-1, 1), .9, 2.8) * .30)[:, :, None]
    ziegel = np.array((.225, .108, .068)) * ton * (1 - brand) * (1 + .10 * rausch(8, 120))[:, :, None] * (1 - .38 * rille)[:, :, None]
    zement = np.array((.255, .232, .200)) * (1 + .10 * rausch(3, 60) + .08 * rausch(.6, 3))[:, :, None]; g = np.maximum(1 - m, schmier)[:, :, None]
    f = ziegel * (1 - g) + zement * g; wasser = (1 - .20 * stufe(rausch(.4, 2.5, 1, .25), .6, 1.8))[:, :, None]
    h = m * .006 - rille * .0022 + schmier * .0022 + zahl(-.0015, .0015) * m + .0005 * rausch(20, 160)
    sch = np.clip(1 - np.maximum(F.weich(h, .012) - h, 0) * 60, .55, 1)
    return ablage(ordner, f * wasser * sch[:, :, None], h, breite / n, .92 + .04 * rausch(10, 80), sch, GERECHNET)


def wellhaut(ordner, breite=2.128, n=1024):
    """Gestrichenes Wellblech von La Boca: glatte Wellen von 7,6 cm, waagerechter Stoß alle 2,1 m, Nagelreihen, Rost nur an Stoß und Nägeln, Farbe ausgeblichen. Farblos"""
    F = Flaeche(n, n, breite / n, 23); rausch, rz = F.rausch, F.rz; w = 28; phase = F.X / breite * w; h = .0085 * np.cos(2 * np.pi * phase)
    y = F.Y; stoss = np.where(y < .012, y / .012, 1.) ; h = h + .0018 * np.exp(-((y - .012) / .02) ** 2)                     # Unterkante der oberen Tafel
    kamm = np.round(phase); naegel = np.zeros((n, n), np.float32); lauf = np.zeros((n, n), np.float32)
    for y0 in (.07, breite * .36, breite * .68):
        for k in range(0, w, 3):
            x0 = k * breite / w; dx = (F.X - x0 + breite / 2) % breite - breite / 2; dy = F.Y - y0; r = np.hypot(dx, dy); naegel = np.maximum(naegel, stufe(-r, -.010, -.006))
            lang = rz.uniform(.05, .30); lauf = np.maximum(lauf, rz.uniform(.2, .9) * stufe(-np.abs(dx), -.012, -.002) * np.where(dy < 0, np.exp(dy / lang), np.exp(-(dy / .012) ** 2)))
    rand = np.exp(-np.minimum(y, 9) / .035) * stufe(rausch(1.5, 9), -.6, 1.2)
    rost = np.clip(np.maximum(lauf * stufe(rausch(4, 40), -.8, 1.), rand * .9), 0, 1)
    blass_ = stufe(rausch(.35, 1.6, 1, .5), -.3, 1.6) * .16                                                                        # ausgeblichene Bahnen
    tafel = 1 + (rz.uniform(-.05, .05, 4).astype(np.float32))[(F.X / breite * 4).astype(int) % 4]
    f = (.60 + blass_) * tafel * (1 + .035 * rausch(3, 50)); f = f * (.80 + .20 * stufe(h, -.0085, .004)); f = np.repeat(f[:, :, None], 3, 2)
    f = f * (1 - .75 * rost[:, :, None]) + np.array((.20, .075, .030)) * .75 * rost[:, :, None]; f = f * (1 - .5 * naegel[:, :, None]) * (.55 + .45 * stoss)[:, :, None]
    return ablage(ordner, f, h + naegel * .004, breite / n, .50 + .4 * rost + .05 * rausch(3, 30), .80 + .20 * stufe(h, -.0085, .002), GERECHNET)


def altputz(K, ordner, breite=3.2, n=1024, fugen=False):
    """Hundert Jahre alter Glattputz: helle und dunkle Wolken, Regenfahnen, abgeblätterte Anstriche mit scharfem Rand. fugen: Bandrustika des Erdgeschosses, alle 40 cm eine tiefe Fuge. Farblos"""
    F = Flaeche(n, n, breite / n, 25 if fugen else 24); rausch = F.rausch
    foto = von_srgb(lade(K._tex('plastered_wall', 'color'), n)[:, :, :3]).mean(2); foto = foto / foto.mean()
    fahne = stufe(rausch(.8, 14, 1, .09), .2, 2.2); wolke = rausch(.3, 1.6)
    q = rausch(.6, 3.2) + .50 * rausch(4, 22) + .22 * rausch(30, 120); ab = stufe(q, 1.45, 1.53); ab2 = stufe(q, 1.95, 2.02)       # abgeblättert: erst der alte Anstrich, dann der nackte Putz
    h = -.0012 * ab - .0016 * ab2 + .0005 * rausch(10, 90); riss = stufe(-np.abs(rausch(.7, 5)), -.020, -.006) * stufe(rausch(.4, 1.5), .5, 1.3)
    f = .66 * foto ** .6 * (1 + .10 * wolke) * (1 - .28 * fahne) * (1 - .35 * riss)
    f = f * (1 - ab) + (.50 * (1 + .08 * rausch(6, 60))) * ab; f = f * (1 - ab2) + .34 * (1 + .12 * rausch(6, 80)) * ab2; sch = np.ones((n, n), np.float32)
    if fugen:
        v = (F.Y / .40 + .012 * rausch(.3, 1.2)) % 1 * .40; t = stufe(np.abs(v - .20), .010, .022); h = h - (1 - t) * .018
        sch = .42 + .58 * t; ruß = np.exp(-np.maximum(.20 - v, 0) / .05) * (v < .20); f = f * (1 - .22 * ruß * (.6 + .4 * stufe(rausch(1, 8), -1, 1)))
    ton = np.stack([np.ones((n, n)), 1 - .015 * wolke, 1 - .05 * stufe(wolke, -1, 2) - .06 * ab], 2)
    return ablage(ordner, (f * sch)[:, :, None] * ton, h, breite / n, .88 + .05 * rausch(5, 50), sch, 'https://polyhaven.com/a/plastered_wall')


def granitplatten(K, ordner, breite=1.2, n=1024):
    """Gestockter Granit für Sockelplatten und Schwellen, scharf bis auf Armlänge: Körner aus der Aufnahme, dazu Spritzwasser und Schmutz in den Poren"""
    F = Flaeche(n, n, breite / n, 26); c = von_srgb(np.tile(lade(K._tex('Granite002B', 'color'), n // 2)[:, :, :3], (2, 2, 1))); c = c / c.reshape(-1, 3).mean(0)
    f = np.clip(c, .3, 2.2) ** .8 * np.array((.265, .250, .225)) * (1 + .09 * F.rausch(.8, 5) - .10 * stufe(F.rausch(15, 90), .8, 2.2))[:, :, None]
    return ablage(ordner, f, .0008 * F.rausch(20, 220), breite / n, .72 + .06 * F.rausch(4, 60), np.ones((n, n)), 'https://ambientcg.com/view?id=Granite002B')


# ---------- Ladenräume: jede Branche hat ihre eigene Ware, aus einzelnen Stücken statt aus einem Regalbild ----------
WAREN = {'w_rot': (.40, .035, .03), 'w_creme': (.62, .55, .40), 'w_gelb': (.62, .40, .04), 'w_blau': (.04, .12, .34), 'w_gruen': (.05, .20, .08), 'w_braun': (.17, .08, .04), 'w_weiss': (.66, .66, .62), 'w_flasche': (.03, .075, .03)}


def warenstoffe(K):
    for n_, f_ in WAREN.items():
        K.farbton(n_, f_, rau=.45, schmutz=.35, var=.08, dichte=1.2)
    K.farbton('kruste', (.46, .215, .065), rau=.8, schmutz=.35, var=.22, dichte=1.1); K.farbton('nische', (.030, .025, .021), rau=.95, schmutz=.2, var=.2, dichte=.3)
    K.farbton('wand_h', (.42, .40, .35), rau=.9, schmutz=.45, var=.12, dichte=.35)            # helle Rückwand im Halbdunkel (Apotheke, Stube)
    k = K._neu('lampe', None, .5); k.fertig((.95, .74, .42), .5, None)
    fruechte(K, 'obst')


def fruechte(K, name, d=.082, kiste=.52):
    """Früchte dicht an dicht in schräg gestellten Kisten: Kugeln auf Lücke, je Kiste eine Sorte"""
    k = K._neu(name, None, 1.2)
    v = k.math('SUBTRACT', k.mal(k.y, .47), k.mal(k.z, .88)); r = k.math('DIVIDE', v, d * .866); reihe = k.math('FLOOR', r); halb = k.mal(k.math('FLOORED_MODULO', reihe, 2.), .5)
    s = k.plus(k.math('DIVIDE', k.x, d), halb); spalte = k.math('FLOOR', s); ux, uv = k.math('SUBTRACT', k.math('FRACT', s), .5), k.mal(k.math('SUBTRACT', k.math('FRACT', r), .5), .866)
    ab = k.math('SQRT', k.plus(k.mal(ux, ux), k.mal(uv, uv))); hoch = k.math('SQRT', k.math('MAXIMUM', k.math('SUBTRACT', 1., k.math('POWER', k.math('DIVIDE', ab, .53), 2.)), 0.))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(spalte, reihe, 0.))
    w2 = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w2.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.plus(k.x, 3.02), kiste)), 7., 0.))
    rampe = k.n('ShaderNodeValToRGB'); r_ = rampe.color_ramp; r_.interpolation = 'CONSTANT'
    while len(r_.elements) < len(OBST):
        r_.elements.new(.5)
    for i, f in enumerate(OBST):
        r_.elements[i].position = i / len(OBST)
    for i, f in enumerate(OBST):
        r_.elements[i].color = (*f, 1)
    k.setze(rampe.inputs[0], w2.outputs['Value'])
    c = k.farbmal(rampe.outputs[0], k.vek(*[k.mal(k.spanne(w.outputs['Value'], 0, 1, .72, 1.15), k.spanne(hoch, .0, .9, .30, 1.1))] * 3))
    k.fertig(c, .5, k.relief(hoch, 1., .034))


def laib(b, x, y, z, l, mat='kruste', saat=1, lang=True):
    """Ein Brot: länglicher Laib oder runder Fladen"""
    klumpen(b, (x, y + l * (.20 if lang else .14), z), l * .5, mat, n=6, m=2, saat=saat, s=(1., .46, .52) if lang else (1., .34, 1.), wild=.10)


def brote(b, x0, x1, ya, za, yb, zb, reihen, zahl, lang=True, saat=1):
    """Brote in Reihen auf einem schrägen Blech"""
    for r in range(reihen):
        t_ = (r + .5) / reihen
        for i in range(zahl):
            laib(b, x0 + (x1 - x0) * (i + .5 + .12 * math.sin(i * 7.3 + r * 3.1 + saat)) / zahl, ya + (yb - ya) * t_, za + (zb - za) * t_, (x1 - x0) / zahl * .92, saat=saat + r * 9 + i, lang=lang)


def regal(b, x0, x1, ys, z, art, saat, holz='nische', tiefe=.24, dicht=1.):
    """Bretter an der Rückwand (Höhen ys, Vorderkante z + tiefe), darauf einzelne Dosen, Flaschen und Schachteln. art: kraemer, apotheke, farbe, papier, bar"""
    rz = random.Random(saat); farben = {'kraemer': ('w_rot', 'w_creme', 'w_gelb', 'w_blau', 'w_gruen', 'w_braun', 'w_weiss'), 'apotheke': ('w_weiss', 'w_weiss', 'w_creme', 'w_weiss', 'w_gruen', 'w_blau'),
                                       'farbe': ('w_weiss', 'w_creme', 'w_rot', 'w_blau', 'w_gelb'), 'papier': ('w_creme', 'w_weiss', 'w_blau', 'w_rot', 'w_braun', 'w_gruen'), 'bar': ('w_flasche', 'w_braun', 'w_flasche', 'w_creme')}[art]
    for y in ys:
        b.quader(x0, y - .035, z, x1, y, z + tiefe, holz, ohne='hlr' if y > 1.35 else 'hlru')
        x = x0 + .04
        while x < x1 - .10:
            w = rz.random(); mat, zm = farben[rz.randrange(len(farben))], z + tiefe * .55; menge = rz.choice((2, 3, 3, 4))     # gleiche Ware steht nebeneinander
            if art == 'bar' or (art == 'kraemer' and w < .35):
                for _ in range(menge):
                    if x < x1 - .08:
                        b.dreh([(.034, 0), (.034, .15), (.013, .20), (.012, .27)], x + .036, zm, 4 if art == 'bar' else 5, mat, y0=y)      # Flaschen; oben offen, das sieht niemand
                    x += .078
            elif art == 'farbe' or (art != 'papier' and w < .62):
                r_ = .085 if art == 'farbe' else .048
                for _ in range(menge if art != 'farbe' else 2):
                    if x < x1 - 2 * r_:
                        b.dreh([(r_, 0), (r_, r_ * 2.2), (0, r_ * 2.2)], x + r_, zm, 6, mat, y0=y)
                    x += 2 * r_ + .008
            elif art == 'papier':
                for _ in range(menge + 2):
                    h_ = .20 + .08 * rz.random(); d_ = .025 + .02 * rz.random()
                    if x < x1 - .05:
                        b.quader(x, y, z + .02, x + d_, y + h_, z + tiefe * .8, farben[rz.randrange(len(farben))], ohne='hu')
                    x += d_ + .003
            else:
                bx, h_ = .10 + .07 * rz.random(), .14 + .12 * rz.random()
                for _ in range(min(menge, 3)):
                    if x < x1 - bx:
                        b.quader(x, y, z + .02, x + bx, y + h_, z + tiefe * .82, mat, ohne='hu')
                        ze, et = z + tiefe * .82 + .003, 'w_rot' if mat in ('w_creme', 'w_weiss') else 'w_creme'                     # Etikett
                        b.viereck((x + .012, y + h_ * .34, ze), (x + bx - .012, y + h_ * .34, ze), (x + bx - .012, y + h_ * .72, ze), (x + .012, y + h_ * .72, ze), et)
                    x += bx + .008
            x += (.02 + .10 * rz.random()) / dicht


def gastraum(b, w, h, zv, zh, tische, holz='holz', stoff=None, lampen=(-.35, .35)):
    """Gastwirtschaft: dunkler Raum, halbhoch getäfelt, Tische mit Stühlen und tief hängende Lampen"""
    raum(b, w, h, zv, zh, 'nische', 'nische'); b.quader(-w / 2, 0, zh, w / 2, .95, zh + .03, holz, ohne='hlru')
    for x, z_, br in tische:
        b.quader(x - br / 2, .72, z_ - .28, x + br / 2, .76, z_ + .28, stoff or holz, ohne='u')
        if stoff:
            b.quader(x - br / 2, .52, z_ + .27, x + br / 2, .72, z_ + .28, stoff, ohne='uohlr')
        b.quader(x - .04, 0, z_ - .04, x + .04, .72, z_ + .04, holz, ohne='uo')
        for s in (-1, 1):                                                                        # Stuhl: Sitz, Lehne, zwei Beine
            xs = x + s * (br / 2 + .16)
            if abs(xs) < w / 2 - .12:
                b.quader(xs - .17, .43, z_ - .17, xs + .17, .46, z_ + .17, holz, ohne='u'); b.quader(xs + s * .17 - .015, .46, z_ - .17, xs + s * .17 + .015, .90, z_ + .17, holz, ohne='u')
                for zz in (-.14, .14):
                    b.stab((xs, 0, z_ + zz), (xs, .43, z_ + zz), .03, holz)
        b.dreh([(.025, 0), (.03, .10), (.010, .15), (.010, .19), (0, .19)], x + .08, z_, 5, 'w_flasche', y0=.76)
    for x in lampen:
        b.dreh([(0, .26), (.010, .26), (.010, .14), (.05, .12), (.13, .0), (0, .02)], x, (zv + zh) / 2, 8, 'lampe', y0=h - .60)


def bank(b, w, mat, y=0., aus=.06, ueber=.08, z=0., h=.07):
    b.quader(-w / 2 - ueber, y - h, z, w / 2 + ueber, y - .003, z + aus, mat, ohne='h')   # 3 mm unter der Fasche, sonst flimmert es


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


def baluster(b, x, z, h, mat, y0=0., r=.034, n=6):
    """Gedrechselter Geländerstab"""
    b.dreh([(r * .8, 0), (r * .8, h * .10), (r * .5, h * .16), (r, h * .34), (r * .62, h * .56), (r * .45, h * .84), (r * .8, h * .90), (r * .8, h)], x, z, n, mat, y0=y0)


def gesims(b, prof, x0, x1, mat, ein=0.):
    """Bausatz.profil mit geschlossenen Enden. Die Endflächen von profil(enden=True) zeigen nach innen: die Seite zeichnet sie nicht, man sieht ins Gesims hinein.
    ein: um so viel sitzt die Endfläche zurück. An der Hausecke läuft ein Zug um seine Tiefe weiter, seine Endfläche läge sonst genau in der Vorderfläche des Zuges ums Eck"""
    b.profil(prof, x0, x1, mat)
    x0, x1 = x0 + ein, x1 - ein
    b.flaeche([(x0, y, z) for z, y in prof], mat)
    b.flaeche([(x1, y, z) for z, y in reversed(prof)], mat)


def konsole(b, x, y, tief, hoch, mat, d=.04):
    """Dreieckige Stütze: oben waagrecht von der Wand bis `tief`, unten an der Wand bei y - hoch"""
    b.flaeche([(x - d, y, 0), (x - d, y - hoch, 0), (x - d, y, tief)], mat)
    b.flaeche([(x + d, y, 0), (x + d, y, tief), (x + d, y - hoch, 0)], mat)
    b.viereck((x - d, y - hoch, 0), (x + d, y - hoch, 0), (x + d, y, tief), (x - d, y, tief), mat)


def kachel(K, vor, schluessel, tex, breite, hell=None, orm=False, farbe=None, n=1024, qual=(88, 92), relief=1., grau=0.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (<vor>_k_<schlüssel>): so überschreibt nichts die Kacheln anderer Bausätze"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        return lade(p, n, daten)[:, :, :3] if p else None
    c = hol('color', False)
    if hell or farbe:
        lin = von_srgb(c)
        if grau:   # Farbreste der Aufnahme entfernen (rosa Lack auf dem Wellblech): die Farbe kommt aus den Regeln
            lin = lin * (1 - grau) + (lin @ np.array((.21, .72, .07), np.float32))[:, :, None] * grau
        if hell:
            lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
        if farbe:
            lin = lin * np.array(farbe, np.float32)
        c = nach_srgb(lin)
    d = vor + '_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, qual[0])
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        if relief != 1.:   # Putz: das volle Relief der Aufnahme sieht im Streiflicht wie Popcorn aus
            v = (nm * 2 - 1) * np.array([relief, relief, 1.], np.float32); nm = (v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5).astype(np.float32)
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, qual[1])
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


ECKEN = {'ecke_b': .30, 'ecke_br': .20}   # halbe Breite der Eckstücke ohne den Überstand


def spielart(K, alle, name, liste, regeln, kacheln, glb=None):
    """liste: [(Teilname, {Angaben, die für diese Spielart anders sind; None löscht eine Angabe})]. Ein Teil darf mehrfach vorkommen (etwa als eg und og).
    glb: Name des Bausatzes, dessen Modelldatei alle Spielarten gemeinsam benutzen; sonst bekommt jede ihre eigene"""
    js = json.load(open(os.path.join(K.aus, alle), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for tn, anders in liste:
        t = dict(nach[tn]); t.update(anders)
        if t.get('ecke'):   # um diese Tiefe läuft ein Zug an der freien Hausecke weiter (sonst um die Sparrenköpfe, dann kreuzen sich dort zwei Gesimse in der Luft)
            t['kasten'] = t['kasten'][:5] + [t.pop('ecke')]
        if t['rolle'] == 'ecke' and t['name'] in ECKEN:   # der Kasten zählt nur bis zur Hausecke; was darüber hinausragt, schließt die Kante zur Nachbarwand (sonst klafft dort ein Schlitz)
            t['kasten'] = [-ECKEN[t['name']]] + t['kasten'][1:3] + [ECKEN[t['name']]] + t['kasten'][4:]
        teile.append({k: v for k, v in t.items() if v is not None})
    namen = {t['name'] for t in teile}
    if not glb:
        schreibe_glb(os.path.join(K.aus, name + '.glb'), [K._netz(t) for t in K.teile if t.name in namen])
    elif glb != name:
        js['glb'] = glb
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in teile)))


T = lambda name, **anders: (name, anders)


def backe_verbunden(K):
    """Backt alle Teile als EIN Netz statt Teil für Teil: Blender richtet sonst für jedes Teil in jedem Durchgang die ganze Szene neu ein (Minuten statt Stunden).
    Die Materialien rechnen im Raum des einzelnen Teils (Schrift der Schilder, Nägel, Fugen): das Abbild trägt diesen Ort je Ecke als Zahl mit"""
    einzeln = K._backe

    def backe(art, bild, proben, obs, aktiv=None, **kw):
        if len(obs) < 2:
            return einzeln(art, bild, proben, obs, aktiv=aktiv, **kw)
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
            einzeln(art, bild, proben, [ein], aktiv=aktiv, **kw)
        finally:
            for t, von, zu in um:
                t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])
            me = ein.data
            bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
            for o in obs:
                o.hide_render = False
    K._backe = backe
    K.fertig(None)
    K._backe = einzeln


# Je Bildsatz nur, was in derselben Stadt zusammen steht: sonst teilen sich Cartagena und Buenos Aires einen Atlas, und beide werden unscharf.
# Name der Bilder: (Bauplan, Spielarten)
SAETZE = {'lateinamerika': ('neu', ['lateinamerika', 'lateinamerika_block']), 'lateinamerika_pt': ('neu', ['lateinamerika_br', 'lateinamerika_br_block']),
          'lateinamerika_kol': ('alt', ['lateinamerika_kolonial', 'lateinamerika_quito']), 'lateinamerika_plata': ('alt', ['lateinamerika_stadt', 'lateinamerika_boca']),
          'lateinamerika_mex': ('mx', ['lateinamerika_mexiko']), 'lateinamerika_bras': ('mx', ['lateinamerika_brasil', 'lateinamerika_minas'])}
SATZ = None


def abschluss(K, vorschau, reihen, wand, akzent, feld, spielarten, gemeinsam=False, schlank=None):
    """Probe oder Backen, danach die Spielarten schreiben und die Vorschau rendern"""
    if SATZ and not PROBE:
        K.name = SATZ; spielarten = [s for s in spielarten if s[0] in SAETZE[SATZ][1]]; da = {q[0] for s in spielarten for q in s[1]}
        K.teile[:] = [q for q in K.teile if q.name in da]; reihen = [r for r in ([n for n in r if n in da] for r in reihen) if r]
    zaehle(K)
    if os.environ.get('RAMPE_CPU'):   # jedes Teil ist ein eigener Backschritt: teilen sich viele Läufe die Grafikkarte, kostet deren Anlauf mehr als das Rechnen
        K.sc.cycles.device = 'CPU'
    if PROBE:
        probe(K, vorschau, NUR.split(',') if NUR else None)
        return
    # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser. Sehr breite ganz ans Ende: beim Backen stehen die Teile alle 9 m,
    # und die Rückwand eines 9 m breiten Teils stünde vor dem Loch des nächsten (dessen Fenster würde schwarz)
    K.teile.sort(key=lambda t: (t.grenzen()[1][0] > 5.5, -(t.grenzen()[1][1] - t.grenzen()[0][1])))
    backe_verbunden(K)
    for karte in ('n', 'orm') if schlank else ():   # Relief und Rauheit vertragen eine kleinere Güte als die Farbe: halbe Größe ohne sichtbaren Unterschied
        p = os.path.join(K.aus, '%s_%s.webp' % (K.name, karte))
        schreibe(p, lade(p, None, True)[:, :, :3], schlank)
    alle = K.name + '_alle.json'
    os.replace(os.path.join(K.aus, K.name + '.json'), os.path.join(K.aus, alle))
    if not any(s[0] == K.name for s in spielarten):
        os.remove(os.path.join(K.aus, K.name + '.glb'))
    for name, liste, regeln, kacheln in spielarten:
        spielart(K, alle, name, liste, regeln, kacheln, K.name if gemeinsam else None)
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
    K.quellen['Inter'] = INTER
    rz = random.Random(7)
    TEX = lambda n_: os.path.join(os.path.dirname(os.path.abspath(aus)), 'tex', n_)
    LOCH, MOSAIK = einmal(TEX('lochziegel'), lochziegel), einmal(TEX('mosaik'), mosaik)
    # ---------- Materialien ----------
    # Schalbeton: das frühere Foto (Concrete036) hatte weiße Kleckse, die auf jedem Stück an derselben Stelle saßen
    K.foto('beton', 'concrete_layers_02', 2.0, hell=.33, farbe=(1.04, 1.0, .87), schmutz=.65, var=.14, streifen=.5, relief=.6, kante=.007, dichte=.55)
    K.foto('hohl', LOCH, 2.0, schmutz=.5, var=.13, streifen=.3, relief=1.4, kante=.004, dichte=.6)
    K.foto('putz', 'plastered_wall', 1.1, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.35, relief=.4, kante=.008, dichte=.6)
    # dasselbe für die Dachaufbauten: die sieht man nur von weitem, sie bekommen wenig Platz im Bild
    K.foto('beton_d', 'concrete_layers_02', 2.0, hell=.33, farbe=(1.04, 1.0, .87), schmutz=.65, var=.14, streifen=.5, relief=.6, kante=.007, dichte=.32)
    K.foto('hohl_d', LOCH, 2.0, schmutz=.5, var=.13, streifen=.3, relief=1.4, kante=.004, dichte=.34)
    K.foto('putz_d', 'plastered_wall', 1.1, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.35, relief=.4, kante=.008, dichte=.3)
    K.foto('zement', 'plastered_wall', 1.1, hell=.30, farbe=(1., .99, .95), schmutz=.6, var=.16, streifen=.5, relief=.4, kante=.006, dichte=.5)   # grauer Zementputz, nie gestrichen
    K.foto('kalk', 'plastered_wall', 1.1, hell=.74, farbe=(1., .98, .93), schmutz=.7, var=.1, streifen=.5, relief=.4, kante=.008, dichte=.7)        # weiß gestrichene Faschen
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.40, farbe=(.98, 1., 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.6)
    K.foto('rolltor_a', 'painted_metal_shutter', 2.0, tint='akzent', hell=.72, schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.6)
    blech(K, 'blech')
    K.foto('well', 'worn_corrugated_iron', 1.8, schmutz=.5, var=.12, streifen=.3, relief=1.5, kante=0, dichte=.35)
    K.foto('fliese', MOSAIK, 1.28, tint='wand', hell=.80, schmutz=.5, var=.08, streifen=.4, relief=.8, kante=.004, dichte=.6)   # Kleinmosaik der Wohnblöcke (pastilhas)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.55)
    K.lack('bretter', 'PaintedWood009C', 1.1, hell=.62, bretter=.15, schmutz=.55, abrieb=.7, dichte=.8)
    K.glas('glas', vorhang=.45)
    K.glas('glas_b', vorhang=.3, farbe=(.05, .043, .032))                                     # bronzefarben getöntes Glas der Wohnblöcke
    K.eisen('eisen'); K.mats['eisen']['dichte'] = 1.4   # dünne Stäbe brauchen im Bild mehr Platz, sonst färben die Nachbarn ab
    K.farbton('eisen_a', (.66, .66, .66), rau=.55, tint='akzent', schmutz=.5, var=.1, dichte=1.4)        # gestrichene Gitter und Geländer
    K.farbton('eisen_w', (.66, .65, .61), rau=.5, schmutz=.6, var=.1, dichte=1.4)                        # weiß gestrichene Gitter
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
    for n_, f_ in (('tuch_w', (.74, .72, .67)), ('tuch_r', (.42, .07, .08)), ('tuch_b', (.10, .22, .42)), ('tuch_g', (.62, .48, .10)), ('tuch_j', (.045, .075, .16)), ('tuch_t', (.16, .42, .40)), ('tuch_p', (.60, .30, .34))):
        K.farbton(n_, f_, rau=.9, schmutz=.3, var=.22, dichte=.5)
    lamellen(K, 'rollo', (.70, .69, .64)); lamellen(K, 'klima', (.62, .62, .60), abstand=.028)
    warenstoffe(K); K.farbton('toldo', (.74, .73, .70), rau=.9, tint='akzent', schmutz=.6, var=.16, dichte=.7); K.farbton('toldo_w', (.72, .70, .62), rau=.9, schmutz=.6, var=.14, dichte=.7)   # Markisenstoff: einmal in der Akzentfarbe des Hauses, einmal ungebleicht
    laub(K, 'laub'); geranienstoff(K)
    nagelholz(K, 'nagel')
    # gemalte Ladenschilder: Farbe direkt auf dem Putz, Feld über dem Rolltor
    schild(K, 'schild_d', 'ABIERTO', .20, .10, .80, .22, (.45, .05, .04), (.80, .76, .62), achse='z', strich=False)   # Nasenschild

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

    b = roh('og_roh_b', 2, LF)                       # zweites Gitter: Stäbe paarweise
    b.fenster(LF, .13, 'alu', 'glas', nx=2, ny=1, rb=.04)
    b.quader(-FW / 2 - .06, FS - .06, ZB, FW / 2 + .06, FS, ZB + .06, 'beton', ohne='h')
    gitter(b, -FW / 2 - .05, FS - .02, FW / 2 + .05, FS + FH + .05, ZB + .03, 8, 2, 'eisen', paar=True)

    roh('og_roh_leer', 2.2, vorn=-1)                          # nur Mauerwerk (ein Fallrohr hier hinge in der Luft: das Feld darüber oder darunter hat keins)

    LO = rechteck(1.1, 1.45, .85)
    b = roh('og_roh_loch', 1.2, LO, vorn=-1)                  # unfertig: leere Öffnung, unten halb zugemauert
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
        b.dreh([(.06, 0), (.085, .14), (.0, .14)], x, .12, 8, 'ton', y0=-.04)
        geranie(b, (x, .10, .12), .13, s)

    b = K.teil('og_p_c', 'og', loch=L, sitz=1.0, gewicht=2, familie='putz')        # Fenster mit Klimagerät im Flügel und halb geschlossenem Rollo
    fasche(b, L, 'putz', breit=0, tief=.15)
    b.fenster(L, .12, 'alu', 'glas', nx=2, ny=1, rb=.04)
    bank(b, W, 'beton')
    b.quader(-W / 2 + .04, H * .45, -.11, -.02, H - .04, -.09, 'rollo', ohne='hlruo')
    gitter(b, -W / 2 - .05, -.03, W / 2 + .05, H + .05, .03, 8, 2, 'eisen_a', paar=True)

    WK_, HK_ = .6, .5
    LK = rechteck(WK_, HK_)
    # vorn=-1: Badluke, blinde Wand und Mauerloch stehen nur an Seiten- und Hofwänden. Auf der Straßenseite füllte jedes davon ein ganzes Feld von 3 m und machte die Front blind
    b = K.teil('og_p_klein', 'og', vorn=-1, loch=LK, sitz=1.65, gewicht=1.3, familie='putz')   # Badfenster mit Glaslamellen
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
    def gitterbalkon(name, gewicht):
        b = K.teil(name, 'og', loch=LT, sitz=.05, gewicht=gewicht, balkon=1)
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
        return b

    b = gitterbalkon('og_balkon_c', 1.6)                                           # ohne Wäsche: zwei Pflanzen und ein Hocker
    b.dreh([(.13, 0), (.17, .28), (.0, .28)], .95, .30, 10, 'ton', y0=-.03); busch(b, (.95, .62, .30), .30, 'laub', saat=12, s=(1., 1.3, 1.))
    b.dreh([(.09, 0), (.12, .20), (.0, .20)], -1.02, .55, 9, 'eimer', y0=-.03); geranie(b, (-1.02, .17, .55), .18, 13)
    b.quader(-.78, .36, .22, -.42, .40, .58, 'bretter', ohne='')
    for x in (-.75, -.45):
        for z in (.25, .55):
            b.stab((x, -.03, z), (x, .36, z), .035, 'bretter')
    b = gitterbalkon('og_balkon', .8)
    leine(b, (('t', -.70, .56, .62, 'tuch_p'), ('h', -.10, .46, .44, 'tuch_w'), ('t', .66, .60, .70, 'tuch_b')), .97, BZ - .01)
    b.dreh([(.10, 0), (.14, .24), (.0, .24)], -1.0, .25, 10, 'eimer', y0=-.03); busch(b, (-1.0, .50, .25), .26, 'laub', saat=2)

    b = K.teil('og_balkon_b', 'og', loch=LT, sitz=.05, gewicht=1, balkon=1)        # gemauerte Brüstung, roh geblieben, mit Schüssel
    fasche(b, LT, 'putz', breit=0, tief=.15)
    b.fenster(LT, .12, 'alu', 'glas', nx=2, ny=1, rb=.045)
    b.quader(-BX, -.17, 0, BX, -.03, BZ, 'beton', ohne='h')
    b.quader(-BX, -.03, BZ - .11, BX, .90, BZ, 'hohl', ohne='u')
    b.quader(-BX, -.03, 0, -BX + .11, .90, BZ - .11, 'hohl', ohne='uhv'); b.quader(BX - .11, -.03, 0, BX, .90, BZ - .11, 'hohl', ohne='uhv')
    b.quader(-BX - .02, .90, BZ - .13, BX + .02, .95, BZ + .02, 'beton', ohne='')
    geranie(b, (.75, 1.13, BZ - .06), .19, 6); b.dreh([(.09, 0), (.12, .18), (.0, .18)], .75, BZ - .06, 9, 'ton', y0=.95)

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
                tuch(b, x0, x1, y0, 1.0, z_, m_)
        if was == 'pflanzen':
            for x, z_, r_, s in ((-1.15, .55, .30, 11), (1.1, .7, .36, 12)):
                b.dreh([(.13, 0), (.17, .30), (.0, .30)], x, z_, 10, 'ton', y0=0); busch(b, (x, .30 + r_, z_), r_, 'laub', saat=s, s=(1, 1.4, 1))
        if was == 'klima':     # Außengerät an der Wand neben der Tür
            b.quader(1.08, 1.55, 0, 1.40 + .38, 2.10, .28, 'weiss', ohne='h')
            b.viereck((1.12, 1.59, .282), (1.74, 1.59, .282), (1.74, 2.06, .282), (1.12, 2.06, .282), 'klima')
        return b
    def verbau(name, gewicht, art):
        """Balkon, den sich die Bewohner selbst zugebaut haben: Gitter bis zur Decke, Schiebefenster oder eine Markise. Steht auf der Brüstung des Laufs"""
        b = balkontuer(name, gewicht, 'pflanzen' if art == 'markise' else None); Z, X, Y0, Y1 = 1.09, 1.30, 1.0, 2.64
        if art == 'gitter':
            gitter(b, -X, Y0, X, Y1, Z, 15, 3, 'eisen_w', d=.018)
            for s in (-1, 1):
                for z_ in (.25, .55, .85):
                    stange(b, (s * X, Y0, z_), (s * X, Y1, z_), .018, 'eisen_w')
                stange(b, (s * X, 1.85, 0), (s * X, 1.85, Z), .02, 'eisen_w')
        elif art == 'glas':
            for s in (-1, 1):
                b.quader(s * X - .03, Y0, Z - .05, s * X + .03, Y1, Z, 'alu', ohne='uo'); beid(b, [(s * X, Y0, 0), (s * X, Y0, Z - .05), (s * X, Y1, Z - .05), (s * X, Y1, 0)][::-s], 'glas_b', d=(-.004 * s, 0, 0))
            for y in (Y0, 1.98, Y1 - .05):
                b.quader(-X, y, Z - .05, X, y + .05, Z, 'alu', ohne='lr')
            for i in range(4):
                xa, xb = -X + .03 + i * (2 * X - .06) / 4, -X + .03 + (i + 1) * (2 * X - .06) / 4; b.viereck((xa, Y0 + .05, Z - .03), (xb, Y0 + .05, Z - .03), (xb, Y1, Z - .03), (xa, Y1, Z - .03), 'rollo' if i == 2 else 'glas')
                b.quader(xb - .02, Y0 + .05, Z - .045, xb + .02, Y1 - .05, Z - .005, 'alu', ohne='uoh')
        else:
            beid(b, [(-X, 2.02, Z + .62), (X, 2.02, Z + .62), (X, 2.60, Z - .10), (-X, 2.60, Z - .10)], 'toldo', d=(0, -.008, 0)); beid(b, [(-X, 1.88, Z + .62), (X, 1.88, Z + .62), (X, 2.02, Z + .62), (-X, 2.02, Z + .62)], 'toldo_w')     # einfarbiges Tuch mit hellem Volant
            for s in (-1, 1):
                stange(b, (s * (X - .03), 1.10, Z - .02), (s * (X - .03), 2.02, Z + .60), .022, 'alu')
    verbau('og_blt_e', .0007, 'gitter'); verbau('og_blt_f', .0008, 'glas'); verbau('og_blt_g', .00026, 'markise')
    b = K.teil('anbau_gitter_bl', 'anbau', platz='mitte', dehnen=1, an=['og_bl_a', 'og_bl_b', 'og_bl_c'], hoehe=0, anteil=.30, geschosse='og')    # nachgerüstete Fenstergitter
    gitter(b, -WBk / 2 - .04, -.03, WBk / 2 + .04, HBk + .05, .05, 11, 3, 'eisen_w', d=.018)

    balkontuer('og_blt_a', .0007, 'waesche'); balkontuer('og_blt_c', .0006, 'klima')

    # durchlaufender Balkon: Betonplatte, unten gemauerte Brüstung in Hausfarbe, darüber getöntes Glas mit Handlauf, niedrige Trennwand an jedem Stoß
    BT = 1.15
    b = K.teil('lauf_bl_balkon', 'lauf', breite=BW, ebene=list(range(1, 40)), anteil=.6, vorn=1, reihe='bltuer', ende=['ende_bl', 'ende_bl'])
    gesims(b, [(0, -.17), (BT, -.17), (BT, 0), (0, 0)], 0, BW, 'beton')
    b.quader(0, 0, BT - .10, BW, .50, BT, 'putz', ohne='u')
    b.quader(0, .50, BT - .06, BW, 1.02, BT - .04, 'glas_b', ohne='lruoh')
    b.quader(0, 1.02, BT - .09, BW, 1.07, BT - .01, 'alu', ohne='lr')
    for x in (.75, 1.5, 2.25):
        b.quader(x - .02, .50, BT - .075, x + .02, 1.02, BT - .025, 'alu', ohne='ou')
    b.quader(0, 0, 0, .06, 1.07, BT - .10, 'putz', ohne='uhv')     # Trennwand nur links: rechts steht die des nächsten Stücks oder das Ende des Laufs
    b = K.teil('ende_bl', 'ende', nah=1)                                                       # Seitenwand am Ende des Laufs, mittig auf dem Rand der Platte
    b.quader(-.055, -.175, 0, .055, 1.02, BT + .005, 'putz', ohne='h'); b.quader(-.07, 1.02, 0, .07, 1.08, BT + .02, 'alu', ohne='h')

    # ---------- Erdgeschoss ----------
    WS, HS = 2.4, 2.35
    LS = rechteck(WS, HS)

    def ladenkopf(name, gewicht):
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.05, gewicht=gewicht, boden=1, breit=1)
        fasche(b, LS, 'beton', breit=.08, vor=.025, tief=.12, offen=True)
        b.quader(-WS / 2 - .08, -.05, -.12, WS / 2 + .08, 0, .28, 'beton', ohne='hu')            # Schwelle
        return b

    b = ladenkopf('eg_laden_zu', 1.5)            # Rolltor unten, Vorhängeschloss
    b.scheibe(LS, -.10, 'rolltor')
    b.quader(-WS / 2, 0, -.10, WS / 2, .08, -.06, 'eisen', ohne='hlru')
    b.quader(-.05, .08, -.10, .05, .20, -.07, 'eisen', ohne='h')

    b = ladenkopf('eg_laden_zu2', 1.2)           # gestrichenes Rolltor in der Hausfarbe der Türen, darunter ein Betonrand
    b.scheibe(LS, -.10, 'rolltor_a'); b.quader(-WS / 2, 0, -.10, WS / 2, .10, -.05, 'beton', ohne='hlru'); b.quader(-WS / 2, HS - .26, -.10, WS / 2, HS, -.03, 'blech', ohne='hlro')   # Kasten der Welle
    b = ladenkopf('eg_laden_zu3', 1.0)           # zwei schmale Tore mit Mittelpfosten, eins mit eingelassener Tür
    b.scheibe(LS, -.10, 'blech')
    for x in (-WS / 2 + .03, -.60, 0, .60, WS / 2 - .03):
        b.quader(x - .03, 0, -.10, x + .03, HS, -.07 if abs(x) > .01 else -.04, 'blech', ohne='hou')
    for y in (.04, 1.12, HS - .05):
        b.quader(-WS / 2, y - .035, -.10, WS / 2, y + .035, -.075, 'blech', ohne='hlr')
    for q in ((.12, .10, .16, 1.98), (.50, .10, .54, 1.98), (.12, 1.94, .54, 1.98)):
        b.quader(q[0], q[1], -.10, q[2], q[3], -.055, 'eisen_a', ohne='h')
    b.quader(.44, .98, -.06, .50, 1.12, -.04, 'eisen', ohne='h')

    b = ladenkopf('eg_laden_auf', 2.4)         # offener Krämerladen: Verkauf durchs Gitter, Regale dahinter, blaue Plane als Sonnendach
    raum(b, WS, HS, -.12, -.82, 'nische'); regal(b, -WS / 2 + .04, WS / 2 - .04, (1.02, 1.42), -.82, 'kraemer', 11, dicht=.8)
    b.quader(-WS / 2, HS - .30, -.12, WS / 2, HS, -.08, 'rolltor', ohne='hlro')                # aufgerolltes Tor
    b.quader(-WS / 2, 0, -.40, .35, .95, -.14, 'blech', ohne='hlu')                            # Theke
    gitter(b, -WS / 2, .95, .35, HS - .30, -.14, 12, 3, 'eisen')
    for x, m_ in ((.55, 'tuch_r'), (.80, 'tuch_g'), (1.02, 'tuch_w')):                           # Ware am Türpfosten
        b.quader(x - .09, 1.2, -.13, x + .09, 1.95, -.06, m_, ohne='h')
    PY, PZ = HS + .02, 1.35
    beid(b, [(-WS / 2 - .09, PY - .55, PZ), (WS / 2 + .09, PY - .50, PZ), (WS / 2 + .09, PY, .03), (-WS / 2 - .09, PY, .03)], 'plane', d=(0, -.025, 0))
    for x in (-WS / 2 - .07, WS / 2 + .07):
        stange(b, (x, PY - .52, PZ - .02), (x, 0, PZ + .12), .035, 'eisen')

    b = ladenkopf('eg_laden_b', 2.2)           # Eisenwaren: Tor fast ganz oben, Ladentisch, Eimer, Stiele
    raum(b, WS, HS * .72, -.12, -.85, 'nische'); regal(b, -WS / 2 + .04, WS / 2 - .04, (.98, 1.34), -.85, 'farbe', 12)
    b.quader(-WS / 2, HS * .72, -.12, WS / 2, HS, -.07, 'rolltor_a', ohne='hlro')
    b.quader(-1.05, 0, -.62, .10, .92, -.22, 'bretter', ohne='hu'); b.quader(-1.0, .92, -.56, -.72, 1.10, -.30, 'w_rot', ohne='hu'); b.quader(-.68, .92, -.52, -.44, 1.04, -.30, 'w_blau', ohne='hu')   # Ladentisch mit Schachteln
    for x, r_ in ((.45, .13), (.80, .11)):                                                     # Farbeimer, Rollen
        b.dreh([(r_ * .85, 0), (r_, .34), (.0, .34)], x, -.36, 9, 'eimer', y0=0)
    for x, l_ in ((.35, 1.5), (.55, 1.3), (.72, 1.6)):                                          # Besen und Schaufeln lehnen an der Wange
        stange(b, (x + .25, 0, -.30), (x + .32, l_, -.55), .03, 'eisen')

    b = ladenkopf('eg_laden_c', 1.6)           # Obstladen: Kisten vor der Tür, gestreifte Markise
    raum(b, WS, HS, -.12, -.88, 'nische'); regal(b, -WS / 2 + .04, WS / 2 - .04, (1.45,), -.88, 'kraemer', 13)
    b.quader(-WS / 2, HS - .25, -.12, WS / 2, HS, -.08, 'rolltor', ohne='hlro'); schraege(b, -1.10, 1.10, .86, -.50, 1.12, -.86, 'obst', 'bretter')
    for x0, x1, h_, m_ in ((-1.15, -.55, .42, 'obst'), (-.5, .1, .50, 'obst'), (.2, .8, .40, 'laub')):   # angekippte Kisten
        schraege(b, x0, x1, h_, .55, h_ + .26, .06, m_, 'bretter')
    MY, MZ = HS + .03, .95
    for i in range(9):                                                                                          # Streifen als Stoffbahnen, jede zweite in der Farbe des Ladens
        xa, xb, m_ = -WS / 2 - .1 + i * (WS + .2) / 9, -WS / 2 - .1 + (i + 1) * (WS + .2) / 9, 'toldo_w' if i % 2 else 'toldo'
        beid(b, [(xa, MY - .42, MZ), (xb, MY - .42, MZ), (xb, MY, .03), (xa, MY, .03)], m_, d=(0, -.008, 0)); beid(b, [(xa, MY - .58, MZ), (xb, MY - .58, MZ), (xb, MY - .42, MZ), (xa, MY - .42, MZ)], m_)

    b = ladenkopf('eg_laden_d', 2.2)           # Bäckerei: Schaufenster in Aluminiumrahmen, Brote auf schrägen Blechen, Tür offen
    raum(b, WS, HS, -.12, -1.0, 'wand_h', 'wand_h')
    b.quader(-WS / 2, 0, -.12, .39, .52, -.06, 'blech', ohne='hlu')
    for k_, (y, z_, lg) in enumerate(((.56, -.30, True), (.92, -.40, False), (1.28, -.48, True))):            # drei Bleche hinter der Scheibe
        b.quader(-WS / 2 + .02, y - .02, z_ - .24, .39, y, z_ + .14, 'alu', ohne='hl'); brote(b, -WS / 2 + .05, .37, y, z_ + .06, y, z_ - .16, 2 if k_ < 2 else 1, 6 if lg else 5, lang=lg, saat=30 + k_)
    b.viereck((.42, 0, -.12), (.42, 0, -.62), (.42, 1.02, -.62), (.42, .54, -.12), 'blech')
    b.quader(.46, 1.30, -1.0, WS / 2 - .05, 1.335, -.78, 'bretter', ohne='hlr'); brote(b, .48, WS / 2 - .07, 1.335, -.88, 1.335, -.90, 1, 4, saat=41)
    for x in (-WS / 2 + .03, -.40, .42, WS / 2 - .03):
        b.quader(x - .03, .52 if x < .4 else 0, -.12, x + .03, HS, -.06, 'alu', ohne='hou')
    b.quader(-WS / 2, 1.92, -.12, WS / 2, 1.98, -.07, 'alu', ohne='hlr')
    b.quader(-WS / 2, HS - .06, -.12, WS / 2, HS, -.07, 'alu', ohne='hlro')

    b = ladenkopf('eg_laden_e', 1.8)           # Gaststätte: dunkler Raum, Tische mit Tuch, Lampen
    gastraum(b, WS, HS - .22, -.12, -1.25, ((-.62, -.60, .66), (.62, -.84, .66)), holz='bretter', stoff='tuch_r', lampen=(-.6, .1, .7)); b.quader(-WS / 2, HS - .24, -.12, WS / 2, HS, -.08, 'rolltor', ohne='hlro')
    b.quader(-1.12, .55, -.10, -.62, 1.35, -.06, 'nische', ohne=''); b.quader(-1.14, .0, -.09, -1.10, 1.38, -.05, 'bretter', ohne='u'); b.quader(-.64, .0, -.09, -.60, 1.38, -.05, 'bretter', ohne='u')   # Tafel mit dem Tagesgericht
    for i in range(4):
        b.quader(-1.05, 1.20 - i * .15, -.06, -1.05 + (.30, .22, .34, .18)[i], 1.235 - i * .15, -.056, 'tuch_w', ohne='h')
    b = ladenkopf('eg_laden_f', 1.6)           # Apotheke: helle Regale, weißer Tresen, Scheibe im Aluminiumrahmen
    raum(b, WS, HS, -.12, -.86, 'wand_h', 'wand_h'); regal(b, -WS / 2 + .04, WS / 2 - .04, (1.08, 1.42, 1.76), -.86, 'apotheke', 14, holz='w_weiss', dicht=.7)
    b.quader(-WS / 2, 0, -.58, .50, .95, -.40, 'weiss', ohne='hlu'); b.quader(-.62, .30, -.40, -.50, .66, -.39, 'w_gruen', ohne='h'); b.quader(-.74, .42, -.40, -.38, .54, -.388, 'w_gruen', ohne='h')
    for x in (-WS / 2 + .03, .45, WS / 2 - .03):
        b.quader(x - .03, 0, -.12, x + .03, HS, -.06, 'alu', ohne='hou')
    for y in (0, 2.02, HS - .06):
        b.quader(-WS / 2, y, -.12, WS / 2 if y else .45, y + .06, -.07, 'alu', ohne='hlr')

    # Schriftfelder über dem Tor, direkt auf den Putz gemalt: gelb, blau, weiß, grün, creme, rot
    GELB, BLAU, WEISS, GRUEN, CREME, ROT = ((.62, .50, .06), (.40, .04, .03)), ((.05, .16, .40), (.80, .78, .70)), ((.72, .70, .64), (.03, .20, .09)), ((.05, .30, .12), (.78, .66, .10)), ((.76, .66, .46), (.24, .07, .03)), ((.46, .05, .04), (.82, .78, .66))
    FELD_ = (2.44, HS + .08, .44, 0)
    F6 = [GELB, BLAU, WEISS, GRUEN, CREME, ROT]
    LISTEN = {'eg_laden_auf': ('BODEGA', 'ABARROTES', 'TIENDA', 'VÍVERES'), 'eg_laden_b': ('FERRETERÍA', 'PINTURAS', 'REPUESTOS'), 'eg_laden_c': ('FRUTAS', 'VERDURAS', 'JUGOS'), 'eg_laden_d': ('PANADERÍA', 'PASTELERÍA', 'CAFÉ'),
              'eg_laden_e': ('RESTAURANTE', 'ASADERO', 'COMEDOR'), 'eg_laden_f': ('FARMACIA', 'DROGUERÍA'),
              'eg_laden_zu': ('PELUQUERÍA', 'ZAPATERÍA', 'CERRAJERÍA', 'LAVANDERÍA', 'PAPELERÍA', 'MUEBLERÍA', 'MISCELÁNEA', 'SASTRERÍA', 'BICICLETAS', 'RELOJERÍA', 'CARNICERÍA', 'TAPICERÍA')}
    LISTEN_PT = {'eg_laden_auf': ('MERCADINHO', 'MERCEARIA', 'EMPÓRIO'), 'eg_laden_b': ('FERRAGENS', 'TINTAS', 'BAZAR'), 'eg_laden_c': ('HORTIFRUTI', 'SUCOS'), 'eg_laden_d': ('PADARIA', 'LANCHONETE', 'CONFEITARIA'),
                 'eg_laden_e': ('RESTAURANTE', 'CHURRASCARIA', 'BOTECO'), 'eg_laden_f': ('FARMÁCIA', 'DROGARIA'),
                 'eg_laden_zu': ('BARBEARIA', 'SAPATARIA', 'CHAVEIRO', 'LAVANDERIA', 'PAPELARIA', 'AÇOUGUE', 'FLORICULTURA', 'COSTUREIRA', 'SORVETERIA', 'ANTIGUIDADES', 'JOALHERIA', 'LIVRARIA')}
    ZU = ['eg_laden_zu', 'eg_laden_zu2', 'eg_laden_zu3']; kurz = lambda vor, w: vor + w.lower().translate(str.maketrans('áéíóúâêôãõç', 'aeiouaeoaoc')).replace(' ', '')
    for vor, L_ in (('', LISTEN), ('pt_', LISTEN_PT)):
        nr = 0
        for an, l in L_.items():
            schilder(K, ZU if an == 'eg_laden_zu' else [an], *FELD_, [(kurz(vor, w), w, *F6[(nr + q * 5) % 6]) for q, w in enumerate(l)], dicke=.018); nr += 1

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
    b.quader(-WE / 2 - .04, -.15, -.12, WE / 2 + .04, 0, .32, 'beton', ohne='hu')

    WE3, HE3 = 1.0, 2.15
    LE3 = rechteck(WE3, HE3)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LE3, sitz=.12, gewicht=1.6, boden=1)      # neue Aluminiumtür: oben Milchglas hinter weißem Gitter, kleines Betondach
    fasche(b, LE3, 'kalk', breit=.09, vor=.018, tief=.14, offen=True)
    b.scheibe(LE3, -.10, 'weiss')
    b.scheibe([(-.36, .98), (.36, .98), (.36, 2.02), (-.36, 2.02)], -.095, 'glas')
    for q in ((-.42, .16, .42, .22), (-.42, .80, .42, .86), (-.42, .22, -.36, .80), (.36, .22, .42, .80)):   # Kassette unten
        b.quader(q[0], q[1], -.10, q[2], q[3], -.08, 'alu', ohne='h')
    for i in range(6):
        stange(b, (-.36 + i * .144, .98, -.075), (-.36 + i * .144, 2.02, -.075), .014, 'eisen_w')
    for y in (.98, 1.33, 1.68, 2.02):
        stange(b, (-.38, y, -.075), (.38, y, -.075), .018, 'eisen_w')
    stange(b, (.43, .95, -.07), (.43, 1.25, -.07), .025, 'eisen')
    b.quader(-WE3 / 2 - .09, HE3 + .16, 0, WE3 / 2 + .09, HE3 + .26, .55, 'beton', ohne='h')
    b.quader(-WE3 / 2 - .09, -.12, -.12, WE3 / 2 + .09, 0, .30, 'beton', ohne='hu')

    WA2, HA2 = 1.15, 2.55
    LA2 = rechteck(WA2, HA2)
    b = K.teil('eg_alt_tuer', 'eg', art='tuer', loch=LA2, sitz=.15, gewicht=1.2, boden=1)   # alte zweiflüglige Holztür mit Ziernägeln in weißer Fasche
    fasche(b, LA2, 'kalk', breit=.14, vor=.03, tief=.22, offen=True)
    b.scheibe(LA2, -.20, 'nagel')
    b.quader(-.014, 0, -.20, .014, HA2, -.185, 'lack', ohne='hou')
    b.quader(-WA2 / 2 - .14, -.15, -.20, WA2 / 2 + .14, 0, .34, 'beton', ohne='hu')

    WG, HG = 2.5, 2.4
    LG = rechteck(WG, HG)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LG, sitz=.03, gewicht=1.8, boden=1, breit=1)   # Blechtor der Garage mit Schlupftür, oben Spitzen
    fasche(b, LG, 'beton', breit=.08, vor=.025, tief=.30, offen=True)
    b.quader(-WG / 2 - .08, -.03, -.30, WG / 2 + .08, .012, .05, 'beton', ohne='hu')
    b.scheibe(rechteck(WG, 2.0), -.08, 'blech')
    b.scheibe(rechteck(WG, HG - 2.0, 2.0), -.30, 'dunkel'); b.viereck((-WG / 2, 2.0, -.08), (WG / 2, 2.0, -.08), (WG / 2, 2.0, -.30), (-WG / 2, 2.0, -.30), 'dunkel')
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
        for y in (-.06 + (HF2 + .12) / 6, -.06 + (HF2 + .12) * 5 / 6):
            stange(b, (x, y, 0), (x, y, .12), .018, 'eisen_a')

    WH, HH = 2.3, 2.5
    LH = rechteck(WH, HH)
    b = K.teil('eg_bl_eingang', 'eg', art='tuer', loch=LH, sitz=.12, gewicht=1, boden=1, breit=1)   # Hauseingang des Wohnblocks: Glastür hinter dem Gittertor, Betonvordach
    fasche(b, LH, 'beton', breit=.12, vor=.025, tief=.45, offen=True)
    b.fenster(LH, .42, 'alu', 'glas_b', nx=3, ny=1, rb=.05)
    for i in range(15):
        x = -WH / 2 + .03 + i * (WH - .06) / 14
        stange(b, (x, 0, -.05), (x, HH, -.05), .02, 'eisen_a')
    for y in (.08, 1.1, HH - .08):
        stange(b, (-WH / 2, y, -.03), (WH / 2, y, -.03), .035, 'eisen_a')
    for i in range(12):                                                                              # Vorgitter: der Käfig, in dem der Portier sitzt
        x = -WH / 2 + .02 + i * (WH - .04) / 11
        if abs(x) > .45:
            stange(b, (x, 0, .46), (x, HH + .06, .46), .02, 'eisen_a')
    for s in (-1, 1):
        for x in (WH / 2 - .02, .45):
            stange(b, (s * x, 0, .46), (s * x, HH + .06, .46), .04, 'eisen_a')
        for y in (.10, 1.15, 2.2):
            stange(b, (s * (WH / 2 - .02), y, .46), (s * .45, y, .46), .03, 'eisen_a')
        for z_ in (.12, .28):
            stange(b, (s * (WH / 2 - .02), 0, z_), (s * (WH / 2 - .02), HH + .06, z_), .02, 'eisen_a')
    b.quader(-WH / 2 - .14, HH + .06, 0, WH / 2 + .14, HH + .18, .85, 'beton', ohne='h')
    b.quader(-WH / 2 - .12, -.12, -.42, WH / 2 + .12, 0, .50, 'beton', ohne='hu')

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=2.0)            # Rand der Dachdecke
    gesims(b, [(0, -.24), (.09, -.24), (.09, -.03), (.06, 0), (0, 0)], 0, 2.0, 'beton', ein=.012)
    b = K.teil('band', 'band', breite=2.0)            # Deckenrand zwischen den Geschossen
    gesims(b, [(0, -.16), (.045, -.16), (.045, .10), (0, .10)], 0, 2.0, 'beton', ein=.012)
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)   # Zementsockel, vom Spritzwasser dunkel
    gesims(b, [(0, 0), (.025, 0), (.025, .50), (0, .53)], 0, 2.0, 'zement', ein=.012)

    b = K.teil('krone_eisen', 'krone', breite=9.0)    # Stützenstummel mit Bewehrungseisen: hier kommt irgendwann das nächste Geschoss
    for x in (.2, 3.05, 5.95, 8.8):
        h = ATT + .2 + rz.random() * .45
        b.quader(x - .15, 0, -.28, x + .15, h, .016, 'beton', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, -.13 + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .16, h + .45 + rz.random() * .55, o[2] + (rz.random() - .5) * .16), .026, 'rost')

    # ---------- Dach ----------
    b = K.teil('dach_tank', 'dach', gewicht=4, nur='flach')         # schwarzer Wassertank auf gemauertem Sockel, Rohr nach unten
    b.quader(-.62, -.1, -.62, .62, 1.0, .62, 'hohl_d', ohne='uo')
    b.quader(-.70, 1.0, -.70, .70, 1.10, .70, 'beton_d', ohne='u')
    b.dreh([(.55, 1.10), (.58, 1.22), (.56, 1.50), (.58, 1.56), (.56, 1.86), (.58, 1.92), (.50, 2.22), (.22, 2.34), (.20, 2.40), (.0, 2.40)], 0, 0, 16, 'tank_s')
    kette(b, [(.5, 1.25, .0), (.95, 1.25, .0), (.95, -.1, .0)], .05, 'weiss', n=4)

    b = K.teil('dach_tank_b', 'dach', gewicht=2.5, nur='flach')     # blauer Tank mit Deckel auf Betonplatte und vier Ziegelpfeilern, daneben eine Schüssel
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.quader(sx * .62 - .14, -.1, sz * .62 - .14, sx * .62 + .14, .75, sz * .62 + .14, 'hohl_d', ohne='uo')
    b.quader(-.80, .75, -.80, .80, .87, .80, 'beton_d', ohne='u')
    b.dreh([(.58, .87), (.72, 1.60), (.74, 1.66), (.70, 1.70), (.30, 1.80), (.0, 1.80)], 0, 0, 16, 'tank_b')
    stange(b, (1.7, -.1, .4), (1.7, 1.5, .4), .05, 'eisen')
    for i in range(16):       # runde, gewölbte Schale
        t0, t1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
        p = lambda t, r_=.42: (1.7 + .12 + r_ * math.cos(t) * .5, 1.55 + r_ * math.sin(t), .4 + .25 - r_ * math.cos(t) * .6)
        M_ = (1.7 + .02, 1.50, .4 + .12); m_ = lambda t: tuple(.5 * (u + v) + w for u, v, w in zip(M_, p(t), (-.028, 0, -.034)))
        beid(b, [m_(t0), p(t0), p(t1), m_(t1)], 'weiss', d=(-.006, 0, -.006)); beid(b, [M_, m_(t0), m_(t1)], 'weiss', d=(-.006, 0, -.006))

    b = K.teil('dach_eisen', 'dach', gewicht=4, nur='flach')        # angefangenes Geschoss: Stützen mit Eisen, ein Stück Mauer, ein Stapel Ziegel
    for x, z in ((-1.6, -1.5), (1.6, -1.5), (-1.6, 1.5), (1.6, 1.5)):
        h = .6 + rz.random() * .7
        b.quader(x - .15, -.1, z - .15, x + .15, h, z + .15, 'beton_d', ohne='u')
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            o = (x + sx * .09, h, z + sz * .09)
            stange(b, o, (o[0] + (rz.random() - .5) * .2, h + .5 + rz.random() * .7, o[2] + (rz.random() - .5) * .2), .026, 'rost')
    b.quader(-1.45, -.1, -1.58, 1.45, .75, -1.44, 'hohl_d', ohne='ulr')
    b.quader(-1.58, -.1, -1.35, -1.44, 1.15, .2, 'hohl_d', ohne='uh')
    b.quader(.3, -.1, .3, 1.0, .40, .7, 'hohl_d', ohne='u')

    b = K.teil('dach_haus', 'dach', gewicht=2.5, nur='flach')       # Treppenhaus aufs Dach unter Wellblech, daneben die Wäscheleine
    b.quader(-1.0, -.1, -.74, 1.0, 2.2, .74, 'hohl_d', ohne='uo')
    beid(b, [(-1.12, 2.19, .92), (1.12, 2.19, .92), (1.12, 2.46, -.92), (-1.12, 2.46, -.92)], 'well', d=(0, -.012, 0))
    b.viereck((1.0, 2.2, -.74), (-1.0, 2.2, -.74), (-1.0, 2.42, -.74), (1.0, 2.42, -.74), 'hohl_d')
    b.flaeche([(1.0, 2.2, .74), (1.0, 2.2, -.74), (1.0, 2.42, -.74)], 'hohl_d'); b.flaeche([(-1.0, 2.2, -.74), (-1.0, 2.2, .74), (-1.0, 2.42, -.74)], 'hohl_d')
    b.viereck((-.42, 0, .75), (.42, 0, .75), (.42, 1.92, .75), (-.42, 1.92, .75), 'blech')
    stange(b, (3.9, -.1, .7), (3.9, 1.95, .7), .05, 'eisen'); stange(b, (1.0, 1.85, .7), (3.9, 1.85, .7), .014, 'eisen')
    leine(b, (('t', 1.75, .56, .95, 'tuch_w'), ('h', 2.32, .46, .52, 'tuch_t'), ('j', 2.80, .34, .85, 'tuch_j'), ('t', 3.22, .36, .60, 'tuch_p'), ('h', 3.66, .40, .46, 'tuch_r')), 1.85, .7)

    b = K.teil('dach_bl', 'dach', gewicht=1, nur='flach')           # Wohnblock: Aufzugshaus mit Wasserbehälter aus Beton, Antennen
    b.quader(-1.4, -.1, -1.0, 1.4, 2.15, 1.0, 'putz_d', ohne='u')
    b.quader(-.9, 2.15, -.7, .9, 3.15, .7, 'beton_d', ohne='u')
    b.viereck((-.45, 0, 1.01), (.45, 0, 1.01), (.45, 2.0, 1.01), (-.45, 2.0, 1.01), 'blech')
    for x, h in ((1.2, 3.3), (-1.25, 2.5)):
        stange(b, (x, 2.15, .85), (x, 2.15 + h, .85), .04, 'eisen')
        for y in (h - .2, h - .55, h - .9):
            stange(b, (x - .5, 2.15 + y, .85), (x + .5, 2.15 + y, .85), .02, 'eisen')

    for m_, d_ in (('nische', .52), ('innen', .5), ('wand_h', .58), ('glas_b', .5), ('hohl_d', .4), ('beton_d', .4), ('putz_d', .36), ('kabel', 1.1), ('kruste', .9), ('laub', K.mats['laub']['dichte'] * .85)):   # große glatte Rückwände füllen den Bildsatz besser als Kleinkram
        K.mats[m_]['dichte'] = d_
    # ---------- Anbauten ----------
    # Kabel: läuft als Band die ganze Straßenseite entlang; an jedem Stoß ein Halter, dazwischen hängen die Leitungen durch
    b = K.teil('lauf_kabel', 'lauf', breite=BW, ebene=[1], anteil=.65)   # 5 mm vor dem Deckenrand (band), sonst flimmert der Halter
    b.quader(-.03, -.24, 0, .03, -.02, .055, 'rost', ohne='h')
    b.quader(BW - .026, -.236, 0, BW + .026, -.024, .051, 'rost', ohne='h')   # etwas kleiner: steckt im Halter des nächsten Stücks, trägt aber das Ende der Leitung
    for y, sag, z, d in ((-.05, .07, .07, .022), (-.09, .11, .09, .028), (-.13, .05, .06, .018), (-.17, .10, .08, .034), (-.20, .07, .07, .02)):
        kette(b, [(BW * t, y - sag * 2.2 * t * (1 - t), z + .02 * math.sin(t * 9 + y * 40)) for t in (0, .18, .4, .6, .82, 1)], d, 'kabel')
    for r_, z_ in ((.065, .07), (.08, .10)):
        kette(b, [(.10 + r_ * math.sin(2 * math.pi * i / 12), -.23 - r_ * 1.15 * math.cos(2 * math.pi * i / 12), z_) for i in range(13)], .022, 'kabel')   # aufgerollter Rest

    for nm, stk in (('anbau_waesche_a', (('t', -.62, .50, .70, 'tuch_w'), ('h', -.08, .44, .46, 'tuch_r'), ('j', .34, .32, .80, 'tuch_j'), ('t', .74, .30, .42, 'tuch_g'))),
                    ('anbau_waesche_b', (('t', -.42, .92, .78, 'tuch_w'), ('h', .34, .44, .48, 'tuch_b'), ('t', .76, .28, .36, 'tuch_p'))),
                    ('anbau_waesche_c', (('h', -.70, .40, .44, 'tuch_w'), ('h', -.24, .42, .50, 'tuch_t'), ('h', .24, .44, .46, 'tuch_g'), ('j', .70, .34, .82, 'tuch_j'))),
                    ('anbau_waesche_d', (('j', -.68, .34, .86, 'tuch_b'), ('t', -.02, .74, .92, 'tuch_p'), ('h', .66, .42, .44, 'tuch_w')))):
        b = K.teil(nm, 'anbau', platz='mitte', an=['og_roh_a', 'og_roh_b', 'og_roh_putz'], hoehe=.78, anteil=.045, geschosse='og')     # Wäsche an der Leine unter dem Fenster
        for x in (-.95, .95):
            stange(b, (x, 0, 0), (x, 0, .34), .018, 'eisen')
        stange(b, (-.95, 0, .33), (.95, 0, .33), .012, 'eisen'); leine(b, stk, 0, .33)

    b = K.teil('anbau_zaehler', 'anbau', platz='grenze', hoehe=1.35, anteil=.12, geschosse='eg')    # Zählerkasten, das Rohr führt hinauf zu den Kabeln
    b.quader(-.15, 0, 0, .15, .40, .12, 'weiss', ohne='h')
    b.viereck((-.10, .16, .122), (.10, .16, .122), (.10, .34, .122), (-.10, .34, .122), 'glas')
    stange(b, (.06, .40, .05), (.06, 1.75, .05), .03, 'weiss', n=4)

    b = K.teil('anbau_klima', 'anbau', platz='grenze', hoehe=.30, anteil=.16, geschosse='og', fern=1)   # Außengerät auf zwei Winkeln, Schlauch nach unten
    b.quader(-.40, 0, .06, .40, .55, .36, 'weiss')
    b.viereck((-.35, .05, .362), (.35, .05, .362), (.35, .50, .362), (-.35, .50, .362), 'klima')
    for x in (-.30, .30):
        stange(b, (x, -.02, 0), (x, -.02, .38), .03, 'eisen')
    kette(b, [(.40, .30, .20), (.45, .26, .12), (.45, .10, .03), (.45, -.55, .02)], .028, 'kabel')

    b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=2.6, anteil=.10, geschosse='eg')   # Nasenschild
    b.quader(-.025, 0, .16, .025, .42, 1.04, 'schild_d')
    stange(b, (0, .36, 0), (0, .36, .18), .03, 'eisen'); stange(b, (0, .06, 0), (0, .06, .18), .03, 'eisen')

    b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=1.6, anteil=.07, geschosse='og')   # Schüssel am Wandarm
    kette(b, [(0, 0, 0), (0, 0, .30), (0, .02, .38), (0, .10, .44), (0, .37, .47)], .035, 'eisen', n=5)
    for i in range(14):
        t0, t1 = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
        p = lambda t, r_=.36: (.10 + r_ * math.cos(t) * .8, .42 + r_ * math.sin(t), .55 + .16 - r_ * math.cos(t) * .5)
        m_ = lambda t: tuple(.5 * (u + v) + w for u, v, w in zip((.0, .38, .48), p(t), (.02, 0, -.045)))   # die Schale ist gewölbt
        beid(b, [m_(t0), p(t0), p(t1), m_(t1)], 'weiss', d=(-.005, 0, -.006)); beid(b, [(0, .38, .48), m_(t0), m_(t1)], 'weiss', d=(-.005, 0, -.006))

    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.10, geschosse='eg')     # Pflanzen in Farbeimern und Tontöpfen am Wandfuß
    for x, z_, r_, hh, m_, lm, s in ((-.30, .28, .15, .28, 'eimer', 'laub', 21), (.18, .24, .19, .34, 'ton', 'blume', 22)):
        b.dreh([(r_ * .8, 0), (r_, hh), (.0, hh)], x, z_, 10, m_, y0=0)
        geranie(b, (x, hh, z_), r_ * 1.5, s) if lm == 'blume' else busch(b, (x, hh + r_ * 1.5, z_), r_ * 1.7, lm, saat=s, s=(1, 1.3, 1))

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'lateinamerika', 'putz', 'plastered_wall', 1.1, hell=.82, relief=.5)                      # feiner Putz, farblos: die Hausfarbe kommt von der Seite
        kachel(K, 'lateinamerika', 'hohl', LOCH, 2.0)             # rote Hohlziegel
        kachel(K, 'lateinamerika', 'fliese', MOSAIK, 1.28, hell=.82)        # Kleinmosaik der Wohnblöcke
        kachel(K, 'lateinamerika', 'dach', 'Concrete034', 2.6, hell=.62, grau=1., orm=True)     # glatter Estrich der Flachdächer (Concrete036 hatte Lachen und Kleckse, auf 4 m gezogen ein grobes Fleckenmuster)

    # ---------- Regeln ----------
    BUNT = ['#e6c768', '#dcaa58', '#d48a70', '#c26a58', '#5f97c0', '#4f79a8', '#66a79e', '#88b284', '#f0e9d8', '#e8d9b8', '#e3a497', '#c795b2', '#f2efe6', '#d9b98c', '#97c2d0', '#e6b894', '#ece2c6', '#e9d28a']
    AKZ = ['#3d6a9a', '#2f6a4a', '#8a2f2a', '#5a4636', '#2a2c30', '#b08a2a', '#7a7d80', '#1f4f5a', '#a8502c']
    DACH = lambda kamine: {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#cfc7b8', 'kamine': kamine, 'attika': ATT}
    K.regeln = {
        'feld': [2.7, 3.4], 'geschoss': 2.8, 'erdgeschoss': 3.3, 'rand': .3,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'hohl', 'abplatzen': .16, 'feucht': .2, 'algen': .2, 'flecken': .2, 'laufspuren': .6, 'gewicht': 1, 'farben': BUNT, 'familien': ['putz', 'alt']},
        'waende': [{'name': 'roh', 'kachel': 'hohl', 'abplatzen': 0, 'feucht': .35, 'algen': .1, 'flecken': .5, 'gewicht': 1, 'farben': ['#ffffff', '#f4e8de', '#ebdfd2', '#fff3ea'], 'familien': ['roh'], 'eg': 'putz', 'egAnteil': .7}],
        'brandwand': {'art': 'roh', 'farbe': '#f1e6da'},
        'farben': {'wand': BUNT, 'akzent': AKZ},
        'dach': DACH(1.9), 'haus': {'breite': [6, 11], 'traufsprung': 2.8},
        'balkon': .4, 'balkonGeschosse': [1, 2, 3, 4, 5], 'edel': 0, 'band': .35, 'baender': 'alle', 'dg': 0, 'krone': .34, 'symmetrie': .15,
        'tueren': {'abstand': 10, 'mitte': .3, 'wand': 2.6}, 'hof': {'fenster': .6},
    }
    EG = lambda n, w: T(n, rolle='eg', art='fenster', sitz=1.12, familie=None, gewicht=w)   # dasselbe Fenster noch einmal zu ebener Erde
    DT = lambda **g: [T(n, gewicht=w) for n, w in g.items()]
    regeln_block = {
        'feld': [2.8, 3.4], 'geschoss': 2.9, 'erdgeschoss': 3.6, 'rand': .35,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'hohl', 'abplatzen': .06, 'feucht': .4, 'algen': .1, 'flecken': .28, 'laufspuren': .8, 'gewicht': 1.4},
        'waende': [{'name': 'fliese', 'kachel': 'fliese', 'abplatzen': 0, 'feucht': .35, 'algen': .05, 'flecken': .5, 'gewicht': 1}],
        'brandwand': {'art': 'putz', 'farbe': '#b9b4a8'},
        'farben': {'wand': ['#e9e2d0', '#d9cfb8', '#f0ece2', '#c9b79a', '#b9c4c9', '#d6c3a0', '#e0a98a', '#cfd8c0', '#e6d9a8', '#b8aa98', '#f3efe6', '#a9b8b0', '#d8b89c'], 'akzent': ['#5a5d60', '#2f6a4a', '#3d6a9a', '#a8583a', '#7a4a36', '#8a8d90', '#c09a52', '#8a2f2a']},
        'dach': DACH(1.2), 'haus': {'breite': [16, 30], 'traufsprung': 6},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .5,
        'tueren': {'abstand': 22, 'mitte': .5, 'wand': 3.0}, 'hof': {'fenster': .8},
    }
    def schriften(vor, L_):
        return [q for an, l in L_.items() for q in namen(*[kurz(vor, w) for w in l], leer=3 if an == 'eg_laden_zu' else 0)]
    SPANISCH, PORTUG = schriften('', LISTEN), schriften('pt_', LISTEN_PT)
    for q, n_ in ((LOCH, 'Hohlziegel (gerechnet, ohne Aufnahme)'), (MOSAIK, 'Glasmosaik (gerechnet, ohne Aufnahme)')):
        if q in K.quellen:
            K.quellen[q]['id'] = n_
    strasse = lambda schrift: [
        T('og_roh_a'), T('og_roh_b'), T('og_roh_leer'), T('og_roh_loch'), T('og_roh_putz', gewicht=2.4), T('og_p_a'), T('og_p_b'), T('og_p_c'), T('og_p_klein'), T('og_alt_a'), T('og_alt_zu'), T('og_balkon'), T('og_balkon_c'), T('og_balkon_b'),
        T('eg_laden_zu', gewicht=.9), T('eg_laden_zu2', gewicht=.8), T('eg_laden_zu3', gewicht=.7), T('eg_laden_auf', gewicht=1.5), T('eg_laden_b', gewicht=1.2), T('eg_laden_c', gewicht=1.1), T('eg_laden_d', gewicht=1.2), T('eg_laden_e', gewicht=1.2), T('eg_laden_f', gewicht=.8), T('eg_tuer'), T('eg_tuer_b'), T('eg_alt_tuer'), T('eg_tor'), T('eg_fenster'), EG('og_p_b', 1.3), EG('og_p_c', 1), T('sims'), T('band'), T('sockel'), T('krone_eisen'),
        *DT(dach_tank=4, dach_tank_b=2.5, dach_eisen=2.6, dach_haus=2.5), T('lauf_kabel', ecke=0, flach=None), T('anbau_waesche_a'), T('anbau_waesche_b'), T('anbau_waesche_c'), T('anbau_waesche_d'), T('anbau_zaehler'), T('anbau_klima', anteil=.08), T('anbau_schuessel'), T('anbau_toepfe'), *schrift]
    block = lambda schrift: [
        T('og_bl_a'), T('og_bl_b'), T('og_bl_c'), T('og_p_klein', familie='block', gewicht=1.2), T('og_blt_a'), T('og_blt_c'), T('og_blt_e'), T('og_blt_f'), T('og_blt_g'), T('anbau_gitter_bl'), T('lauf_bl_balkon'), T('ende_bl'),
        T('eg_bl_eingang'), T('eg_tuer', gewicht=.3), T('eg_tuer_b', gewicht=.4), T('eg_laden_zu', gewicht=.7), T('eg_laden_zu2', gewicht=.7), T('eg_laden_zu3', gewicht=.4), T('eg_laden_b', gewicht=1.2), T('eg_laden_c', gewicht=1), T('eg_laden_d', gewicht=1.4), T('eg_laden_auf', gewicht=1), T('eg_laden_e', gewicht=1.4), T('eg_laden_f', gewicht=1.4), T('eg_tor', gewicht=1.6), T('eg_fenster', gewicht=1.4), EG('og_p_c', .8),
        T('sims'), T('sockel'), *DT(dach_bl=3, dach_tank_b=2, dach_tank=2), T('lauf_kabel', anteil=.6, ecke=0, flach=None), T('anbau_schuessel', anteil=.03), *schrift]
    abschluss(K, vorschau, [['eg_laden_zu', 'eg_tuer', 'eg_laden_auf', 'eg_tor', 'eg_tuer_b', 'eg_laden_d', 'eg_fenster', 'eg_laden_b', 'eg_alt_tuer', 'eg_laden_c', 'eg_bl_eingang'],
                            ['og_roh_a', 'og_roh_leer', 'og_roh_b', 'og_roh_putz', 'og_p_a', 'og_balkon', 'og_p_b', 'og_alt_a', 'og_bl_a'],
                            ['og_roh_loch', 'og_roh_a', 'og_roh_putz', 'og_roh_b', 'og_p_c', 'og_balkon_b', 'og_p_klein', 'og_alt_zu', 'og_blt_a'],
                            ['dach_tank', 'dach_tank_b', 'dach_eisen', 'dach_haus', 'og_bl_b', 'og_bl_c', 'og_blt_c']], (.72, .45, .16), (.05, .16, .30), BW, [
        ('lateinamerika', [*strasse(SPANISCH), T('anbau_schild')], K.regeln, ['putz', 'hohl', 'dach']),
        ('lateinamerika_block', [*block(SPANISCH), T('anbau_schild', anteil=.06)], regeln_block, ['putz', 'hohl', 'fliese', 'dach']),
        ('lateinamerika_br', strasse(PORTUG), K.regeln, ['putz', 'hohl', 'dach']),             # dieselbe Straße mit portugiesischen Schildern (Rio, São Paulo)
        ('lateinamerika_br_block', block(PORTUG), regeln_block, ['putz', 'hohl', 'fliese', 'dach']),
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


def stab3(b, x, z, h, mat, y0=0., r=.034, n=5):
    """Gedrechselter Stab in sparsamer Form: Fuß, Bauch, Hals"""
    b.dreh([(r * .72, 0), (r, h * .30), (r * .46, h * .64), (r * .78, h)], x, z, n, mat, y0=y0)


def bluetenbusch(b, c, r, saat, s):
    """Bougainvillea: lockeres Laub, darüber dichte Polster aus kleinen, papierdünnen Hochblättern in Dreiergruppen; hängt an den Rändern über"""
    rz = random.Random(saat); klumpen(b, c, r * .80, 'laub', n=7, m=2, saat=saat, s=s, wild=.45); m, s_ = np.array(c), np.array(s)
    for i in range(max(3, int(9 * r / .3))):                                                         # Polster: verbeulte Ballen, ein Drittel bleibt grün
        y = .95 - 1.75 * (i + .5) / max(3, int(9 * r / .3)); rr = math.sqrt(max(0, 1 - y * y)); f = i * 2.39996 + rz.random(); d = np.array((rr * math.sin(f), y, rr * math.cos(f)))
        if d[2] > -.35:
            klumpen(b, tuple(m + d * s_ * r * .74), r * (.26 + .14 * rz.random()), 'bugan' if i % 3 else 'laub', n=5, m=1, saat=saat * 5 + i, s=(1., .8, .8), wild=.6)
    anz = int(85 * (r / .3) ** 2)
    for i in range(anz):
        y = 1 - 1.9 * (i + .5) / anz; rr = math.sqrt(1 - y * y); f = i * 2.39996 + rz.random() * .7; d = np.array((rr * math.sin(f), y, rr * math.cos(f)))
        if d[2] < -.25:
            continue
        o = m + d * s_ * r * (.80 + .16 * rz.random()); nr = d + np.array([rz.random() - .5 for _ in range(3)]) * 1.5; nr /= np.linalg.norm(nr); u = np.cross(nr, (.1, 1., .2)); u /= np.linalg.norm(u); v = np.cross(nr, u); g = .024 + .016 * rz.random(); w = rz.random() * 6
        b.flaeche([tuple(o + (u * math.cos(w + q * math.pi * .5) * (1. if q % 2 else .72) + v * math.sin(w + q * math.pi * .5) * (1. if q % 2 else .72)) * g * 1.5) for q in range(4)], 'laub' if rz.random() < .22 else 'bugan')


def alt(aus, vorschau):
    K = Bausatz('lateinamerika_alt', a[0], aus)
    K.schrift = bpy.data.images.load(SCHRIFT)
    K.quellen['Inter'] = INTER
    TEX = lambda n_: os.path.join(os.path.dirname(os.path.abspath(aus)), 'tex', n_)
    DACH = einmal(TEX('tondach'), lambda o: blass(K, o, 'clay_roof_tiles_02', .42, (2.5, 2.75, 2.9), flechten=.7)); WELL = einmal(TEX('wellhaut'), wellhaut)
    GRANIT, ALTP, ALTQ = einmal(TEX('granitplatten'), lambda o: granitplatten(K, o)), einmal(TEX('altputz'), lambda o: altputz(K, o)), einmal(TEX('altquader'), lambda o: altputz(K, o, fugen=True))
    # ---------- Materialien ----------
    SCHIMMEL = (.07, .065, .055)      # in den Tropen laufen schwarze Schlieren von jedem Vorsprung
    K.foto('kalk', 'plastered_wall', 1.1, hell=.76, farbe=(1., .98, .93), schmutz=.75, var=.1, streifen=.6, relief=.4, kante=.009, dreck=SCHIMMEL, dichte=.8)        # weiß gekalkte Faschen und Gesimse
    K.foto('putz', 'plastered_wall', 1.1, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.4, relief=.4, kante=.008, dreck=SCHIMMEL, dichte=.6)
    K.foto('putz_d', 'plastered_wall', 1.1, tint='wand', hell=.80, schmutz=.6, var=.09, streifen=.4, relief=.4, kante=.008, dichte=.22)
    K.foto('stuck', 'plastered_wall', 1.1, tint='wand', hell=.80, schmutz=1., var=.14, streifen=.8, relief=.5, kante=.007, dreck=(.075, .068, .06), dichte=.9)   # Stuck der Gründerzeit in der Hausfarbe, Ruß in allen Kehlen
    K.foto('band', 'plastered_wall', 1.1, tint='akzent', hell=.70, schmutz=.75, var=.12, streifen=.3, moos=.35, relief=.4, kante=.006, dreck=SCHIMMEL, dichte=.6)   # farbiges Sockelband (zócalo)
    K.foto('stein', 'Travertine009', 1.2, hell=.52, farbe=(1., .95, .84), schmutz=.8, var=.14, streifen=.5, relief=.6, kante=.008, rau_fest=.8, patina=.5, dreck=SCHIMMEL)   # Korallenkalk der Portale
    K.foto('granit', GRANIT, 1.2, schmutz=.6, var=.12, streifen=.3, relief=.6, kante=.006, dichte=1.5)
    K.foto('holz', 'Wood051', .8, farbe=(.80, .72, .66), schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.7)   # dunkles Tropenholz: Sparren, Balken
    K.foto('pfanne', DACH, 4.2, schmutz=.35, var=.12, streifen=.15, relief=1.6, kante=0, dreck=SCHIMMEL, dichte=.55)
    for q in K.mats['pfanne']['mat'].node_tree.nodes:   # nach oben weisende Flächen belegt Blender quer: Bild drehen, damit die Ziegelreihen zur Traufe hinunterlaufen
        if q.type == 'MAPPING' and q.outputs[0].links and q.outputs[0].links[0].to_node.type == 'TEX_IMAGE':
            q.inputs['Rotation'].default_value[2] = -math.pi / 2
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.36, farbe=(.98, 1., 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.85)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6)
    K.foto('stab', 'PaintedWood009C', 1.1, tint='akzent', hell=.62, schmutz=.6, var=.12, streifen=.2, relief=.4, rau_fest=.90, dichte=.8)   # gedrechselte Stäbe: matt, sonst glänzen sie in der Sonne weiß
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.55)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.16, schmutz=.55, abrieb=.7, dichte=.8)
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.60, schmutz=.6, abrieb=.3)
    nagelholz(K, 'nagel'); holzgitter(K, 'celosia'); blech(K, 'blech')
    lamellen(K, 'rollo', (.66, .66, .66), abstand=.06, tint='akzent', dichte=1.)        # hölzerner Rollvorhang (cortina de enrollar)
    lamellen(K, 'klima', (.62, .62, .60), abstand=.028)
    K.glas('glas', vorhang=.5); K.glas('glas_l', vorhang=.15, dichte=.4)
    K.eisen('eisen'); K.mats['eisen']['dichte'] = 2.   # dünne Stäbe brauchen im Bild mehr Platz, sonst färben die Nachbarn ab
    K.farbton('messing', (.55, .38, .12), rau=.4, schmutz=.4, var=.1, dichte=.6)
    K.farbton('weiss', (.74, .73, .68), rau=.55, schmutz=.65, var=.1, dichte=.5)
    K.farbton('innen', (.06, .05, .04), rau=.9, schmutz=.3, var=.2, dichte=.3)
    K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.2)
    K.farbton('ton', (.40, .16, .08), rau=.85, schmutz=.6, var=.15, dichte=.6)
    K.farbton('stamm', (.11, .08, .06), rau=.9, schmutz=.3, var=.2, dichte=2.)
    K.farbton('stoff', (.62, .60, .56), rau=.85, tint='akzent', schmutz=.5, var=.12)
    K.farbton('tank', (.36, .36, .35), rau=.6, schmutz=.6, var=.15, dichte=.4)
    warenstoffe(K); gewebe(K, 'gewebe')
    K.farbton('stoff_w', (.60, .56, .47), rau=.9, schmutz=.5, var=.15, dichte=.6); K.farbton('stroh', (.62, .47, .24), rau=.85, schmutz=.3, var=.2, dichte=.8)
    K.foto('schlot', 'Bricks094', 1.8, schmutz=.7, var=.15, streifen=.5, relief=1., kante=.008, dreck=(.06, .05, .045), dichte=.35)   # Schornstein aus Ziegeln
    K.farbton('russ', (.05, .045, .04), rau=.95, schmutz=.3, var=.3, dichte=.4)
    laub(K, 'laub'); laub(K, 'bugan', dunkel=(.30, .012, .13), hell=(.66, .045, .30)); geranienstoff(K)
    schild(K, 'schild_d', 'FARMACIA', .18, .10, .84, .22, (.72, .70, .64), (.04, .22, .10), achse='z', strich=False)   # Nasenschild

    GEW = [(.16, 0), (.16, .03), (0, .03), (0, -.28)]      # weiße Fasche, dicke Mauer: 28 cm Laibung
    GEWo = lambda L: L[1:] + L[:1]

    def kranz(b, w, y, mat='kalk', aus=.10, ueber=.18):
        """Kleines Gesims über einer Öffnung"""
        gesims(b, [(0, y), (aus * .6, y), (aus, y + .05), (aus, y + .09), (0, y + .12)], -w / 2 - ueber, w / 2 + ueber, mat)

    def holzbalkon(b, bx, bz, n, stab=stab3, seite=1, hoch=.92, lack='lack'):
        """Hölzerner Balkon auf Balkenköpfen: Dielen, gedrechselte Stäbe, Handlauf"""
        for i in range(3 if bx < 1.2 else 4):
            x = -bx + .14 + i * (2 * bx - .28) / ((3 if bx < 1.2 else 4) - 1)
            b.quader(x - .05, -.22, 0, x + .05, -.08, bz + .04, 'holz', ohne='ho')
        b.quader(-bx, -.08, 0, bx, -.03, bz, lack, ohne='h')
        for i in range(n):
            stab(b, -bx + .06 + i * (2 * bx - .12) / (n - 1), bz - .06, hoch - .09, 'stab', y0=-.01)
        for s in (-1, 1):
            for j in range(seite):
                stab(b, s * (bx - .06), (j + .5) * (bz - .12) / seite, hoch - .09, 'stab', y0=-.01)
            b.quader(s * bx - .09 if s > 0 else -bx, hoch - .10, 0, s * bx if s > 0 else -bx + .09, hoch - .03, bz - .10, lack, ohne='hv')
        b.quader(-bx, hoch - .10, bz - .10, bx, hoch - .03, bz, lack)

    # ---------- Kolonial, Obergeschoss ----------
    WK, HK = 1.15, 2.30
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
        b.dreh([(.10, 0), (.14, .20), (.155, .20), (.155, .25), (.0, .25)], x, .30, 9, 'ton', y0=-.03); geranie(b, (x, .22, .30), .20, sd)

    WR, HR = 1.05, 1.50
    LR = rechteck(WR, HR)

    def holzkorb(b, w, h, tief, n, y0=0., fuss=.5):
        """Fensterkorb aus gedrechselten Holzstäben auf gemauertem Fuß, darüber ein kleines Dach aus Putz (ventana de reja)"""
        x0, x1 = -w / 2 - .12, w / 2 + .12
        gesims(b, [(0, y0 - fuss), (.05, y0 - fuss), (.09, y0 - fuss + .10), (tief * .55, y0 - fuss * .45), (tief * .62, y0 - .16), (tief + .04, y0 - .10), (tief + .04, y0 - .02), (tief, y0), (0, y0)], x0 - .03, x1 + .03, 'kalk')   # gestufter Fuß (poyo)
        for i in range(n):
            x = x0 + .04 + i * (x1 - x0 - .08) / (n - 1)
            b.stab((x, y0, tief - .04), (x, y0 + h, tief - .04), .036, 'lack')
        for s in (x0 + .04, x1 - .04):
            b.stab((s, y0, tief * .45), (s, y0 + h, tief * .45), .036, 'lack')
        for y in (y0 + .04, y0 + h * .5, y0 + h - .04):
            b.quader(x0, y - .03, tief - .075, x1, y + .03, tief - .005, 'lack', ohne='h')
            for s in (x0, x1 - .07):
                b.quader(s, y - .03, 0, s + .07, y + .03, tief - .075, 'lack', ohne='hv')
        gesims(b, [(0, y0 + h), (tief + .02, y0 + h), (tief + .07, y0 + h + .06), (tief + .02, y0 + h + .12), (0, y0 + h + .30)], x0 - .05, x1 + .05, 'kalk')

    b = K.teil('og_k_reja', 'og', loch=LR, sitz=.75, gewicht=2.2, familie='kolonial')   # Fenster im hölzernen Korb
    b.zug([(0, 0), (0, -.28)], LR, 'kalk')
    b.scheibe(LR, -.20, 'dunkel')
    laden(b, -WR / 2 + .005, -.004, .01, HR - .01, z0=-.17)
    b.viereck((.0, .0, -.19), (.0, HR, -.19), (.36, HR, -.03), (.36, 0, -.03), 'bretter'); b.viereck((.36, 0, -.036), (.36, HR, -.036), (.0, HR, -.196), (.0, .0, -.196), 'bretter')   # ein Flügel steht halb offen
    holzkorb(b, WR, HR, .26, 8, fuss=.42)

    # überdachter Balkon der Stadthäuser von Cartagena: Pfosten tragen ein eigenes kleines Ziegeldach
    WB, HB = 1.2, 2.35
    LB = rechteck(WB, HB)
    BXk, BZk = 1.38, .95
    b = K.teil('og_k_balkon', 'og', loch=LB, sitz=.10, gewicht=1, balkon=1)
    b.zug(GEW, LB, 'kalk')
    b.fenster(LB, .26, 'lack', 'glas', nx=2, ny=4)
    laden(b, -WB / 2 - .56, -WB / 2 - .03, .03, HB - .02); laden(b, WB / 2 + .03, WB / 2 + .56, .03, HB - .02)
    holzbalkon(b, BXk, BZk, 11, seite=2)
    for x in (-BXk + .05, -.46, .46, BXk - .05):
        b.stab((x, .89, BZk - .05), (x, 2.25, BZk - .05), .085, 'lack')
    b.quader(-BXk - .04, 2.25, BZk - .11, BXk + .04, 2.37, BZk + .01, 'lack', ohne='h')
    pultdach(b, -BXk - .08, BXk + .08, 2.80, BZk + .28, .50, 'pfanne', 'holz')
    bluetenbusch(b, (BXk - .5, 1.10, BZk - .02), .30, 41, (1.2, .7, .7)); bluetenbusch(b, (BXk - .38, .62, BZk + .07), .27, 42, (.8, 1.5, .55)); bluetenbusch(b, (BXk - .95, 1.05, BZk + .01), .20, 43, (1.4, .7, .7)); bluetenbusch(b, (BXk - .52, .08, BZk + .08), .20, 44, (.8, 1.5, .5))

    # durchlaufender Balkon unter eigenem Ziegeldach, dahinter schlichte Fenstertüren
    LW, DY = 2.4, 2.82
    b = K.teil('lauf_k_balkon', 'lauf', breite=LW, ebene=[1], anteil=.32, vorn=1, reihe='ktuer', ende=['ende_k', 'ende_k'])
    for x in (.6, 1.8):
        b.quader(x - .055, -.24, 0, x + .055, -.08, BZk + .05, 'holz', ohne='ho')
    b.quader(0, -.08, 0, LW, -.03, BZk, 'lack', ohne='h')
    for i in range(10):
        stab3(b, .16 + i * (LW - .32) / 9, BZk - .06, .83, 'stab', y0=-.01)
    b.quader(0, .82, BZk - .10, LW, .89, BZk, 'lack', ohne='lr')
    for x in (.045, LW - .045):
        b.stab((x, -.03, BZk - .05), (x, 2.30, BZk - .05), .085, 'lack')
    b.quader(0, 2.30, BZk - .11, LW, 2.42, BZk + .01, 'lack', ohne='h')
    b.viereck((0, DY - .50, BZk + .28), (LW, DY - .50, BZk + .28), (LW, DY, 0), (0, DY, 0), 'pfanne')
    b.viereck((0, DY - .07, 0), (LW, DY - .07, 0), (LW, DY - .07 - .50, BZk + .28), (0, DY - .07 - .50, BZk + .28), 'holz')
    b.viereck((0, DY - .07 - .50, BZk + .28), (LW, DY - .07 - .50, BZk + .28), (LW, DY - .50, BZk + .28), (0, DY - .50, BZk + .28), 'holz')
    b = K.teil('ende_k', 'ende', nah=1)                                                 # Abschluss an beiden Enden des Laufs, mittig auf dem Rand: Boden, Geländer, Pfosten, Ortgang
    b.quader(-.035, -.10, 0, .035, .0, BZk + .01, 'lack', ohne='h')
    for z in (.18, .36, .54, .72):
        stab3(b, 0, z, .83, 'stab', y0=-.01)
    b.quader(-.045, .815, 0, .045, .895, BZk + .01, 'lack', ohne='h'); b.stab((0, -.03, BZk - .05), (0, 2.30, BZk - .05), .095, 'lack')
    b.quader(-.05, 2.295, 0, .05, 2.425, BZk + .02, 'lack', ohne='h')
    for s in (-1, 1):
        b.flaeche([(s * .03, DY - .60, BZk + .29), (s * .03, DY - .49, BZk + .29), (s * .03, DY + .01, 0), (s * .03, DY - .10, 0)][::-s], 'holz')
    b.viereck((-.03, DY - .60, BZk + .29), (.03, DY - .60, BZk + .29), (.03, DY - .49, BZk + .29), (-.03, DY - .49, BZk + .29), 'holz')
    b.viereck((-.03, DY - .49, BZk + .29), (.03, DY - .49, BZk + .29), (.03, DY + .01, 0), (-.03, DY + .01, 0), 'holz')
    b.viereck((-.03, DY - .10, 0), (.03, DY - .10, 0), (.03, DY - .60, BZk + .29), (-.03, DY - .60, BZk + .29), 'holz')
    for nm, gw, zu in (('og_kt_a', .0006, False), ('og_kt_b', .0004, True)):
        b = K.teil(nm, 'og', loch=LKo, sitz=.10, gewicht=gw, familie='ktuer')
        b.zug(GEW, LKo, 'kalk')
        if zu:
            b.scheibe(LKo, -.16, 'dunkel')
            laden(b, -WK / 2 + .005, -.004, .01, HK - .01, z0=-.13); laden(b, .004, WK / 2 - .005, .01, HK - .01, z0=-.13)
        else:
            b.fenster(LKo, .26, 'lack', 'glas', nx=2, ny=4)
            laden(b, -WK / 2 - .56, -WK / 2 - .03, .03, HK - .02); laden(b, WK / 2 + .03, WK / 2 + .56, .03, HK - .02)

    # Kastenbalkon (balcón de cajón, Lima und Cusco): geschlossener Holzkasten mit Gitterfenstern auf geschnitzten Konsolen, eigenes Ziegeldach
    KB, KZ = 1.33, .80
    LKb = rechteck(1.2, 2.2)
    b = K.teil('og_k_kasten', 'og', loch=LKb, sitz=.10, gewicht=.8, balkon=1)
    b.scheibe(LKb, -.05, 'dunkel')
    b.quader(-KB - .03, -.12, 0, KB + .03, -.02, KZ + .04, 'lack', ohne='h')
    b.quader(-KB, -.02, 0, KB, .90, KZ, 'lack', ohne='hou')                      # Brüstung mit Kassetten
    b.quader(-KB, .90, 0, KB, 2.0, KZ - .03, 'celosia', ohne='hou')               # Gitterfenster
    b.quader(-KB, 2.0, 0, KB, 2.36, KZ, 'lack', ohne='hou')                      # Fries
    b.flaeche([(KB, 2.36, KZ), (KB, 2.36, 0), (KB, 2.74, 0)], 'lack'); b.flaeche([(-KB, 2.36, 0), (-KB, 2.36, KZ), (-KB, 2.74, 0)], 'lack')
    for i in range(5):
        x = -KB + .04 + i * (2 * KB - .08) / 4
        b.quader(x - .05, .90, KZ - .03, x + .05, 2.0, KZ + .012, 'lack', ohne='hou')
        b.quader(x - .06, -.02, KZ, x + .06, .90, KZ + .02, 'lack', ohne='hou')
        for sg in (-1, 1):                                                       # geschnitzte Konsole: Wangen und geschweifte Unterseite
            q = [(-.12, 0), (-.62, 0), (-.50, .12), (-.32, KZ * .55), (-.12, KZ - .05)]
            b.flaeche([(x + sg * .055, y_, z_) for y_, z_ in (q if sg < 0 else [q[0]] + q[:0:-1])], 'holz')
        for (ya, za), (yb, zb) in zip(q[1:], q[2:]):
            b.viereck((x - .055, ya, za), (x + .055, ya, za), (x + .055, yb, zb), (x - .055, yb, zb), 'holz')
    for i in range(4):
        xa, xb = -KB + .04 + i * (2 * KB - .08) / 4 + .15, -KB + .04 + (i + 1) * (2 * KB - .08) / 4 - .15
        b.quader(xa, .16, KZ, xb, .74, KZ + .025, 'lack', ohne='h')
    for y in (.90, 2.0):
        b.quader(-KB - .03, y - .05, 0, KB + .03, y + .05, KZ + .04, 'lack', ohne='h')
    pultdach(b, -KB - .12, KB + .12, 2.80, KZ + .24, .42, 'pfanne', 'holz')

    # ---------- Kolonial, Erdgeschoss ----------
    WP, HP = 1.9, 3.0
    LP = rechteck(WP, HP)
    b = K.teil('eg_k_portal', 'eg', art='tuer', loch=LP, sitz=.12, gewicht=1.2, boden=1, breit=1)    # Portal aus Korallenkalk, Nageltor mit Schlupftür
    b.zug([(0, 0), (0, -.34)], GEWo(LP), 'stein', zu=False)   # vor der Wand zeigen Pilaster und Gesims ihre eigenen Innenseiten
    for s in (-1, 1):                                                                              # Pilaster mit Basis und Kapitell
        xa, xb = (WP / 2, WP / 2 + .30) if s > 0 else (-WP / 2 - .30, -WP / 2)
        b.quader(xa, 0, 0, xb, HP, .07, 'stein', ohne='h')
        b.quader(xa - .03, -.12, 0, xb + .03, .34, .11, 'stein', ohne='hu'); b.quader(xa - .03, HP - .16, 0, xb + .03, HP, .11, 'stein', ohne='h')
    gesims(b, [(0, HP), (.08, HP), (.08, HP + .22), (.13, HP + .28), (.20, HP + .34), (.20, HP + .40), (0, HP + .46)], -WP / 2 - .33, WP / 2 + .33, 'stein')
    b.scheibe(LP, -.34, 'nagel')
    b.quader(-.016, 0, -.34, .016, HP, -.32, 'lack', ohne='hou')
    for xa, xb, ya, yb in ((.18, .82, .0, 2.0),):                                                  # Schlupftür im rechten Flügel
        for q in ((xa, ya, xa + .035, yb), (xb - .035, ya, xb, yb), (xa, yb - .035, xb, yb)):
            b.quader(q[0], q[1], -.34, q[2], q[3], -.325, 'lack', ohne='h')
    b.dreh([(.0, 0), (.05, .0), (.06, .03), (.03, .07), (.0, .08)], -.30, -.34, 6, 'messing', y0=1.25)
    b.quader(-WP / 2 - .31, -.12, -.34, WP / 2 + .31, 0, .42, 'stein', ohne='hu')

    WT, HT = 1.25, 2.75
    LT = rechteck(WT, HT)
    b = K.teil('eg_k_tuer', 'eg', art='tuer', loch=LT, sitz=.12, gewicht=2, boden=1)                # hohe Nageltür in weißer Fasche
    b.zug(GEW, GEWo(LT), 'kalk', zu=False); kranz(b, WT, HT + .17)
    b.scheibe(LT, -.28, 'nagel')
    b.quader(-.014, 0, -.28, .014, HT, -.265, 'lack', ohne='hou')
    for x in (-.14, .14):
        b.dreh([(.0, 0), (.04, .0), (.05, .03), (.03, .06), (.0, .07)], x, -.28, 6, 'messing', y0=1.1)
    b.quader(-WT / 2 - .17, -.12, -.28, WT / 2 + .17, 0, .36, 'stein', ohne='hu')

    WT2, HT2 = 1.2, 2.5                                                                             # Rundbogentür in farbiger Fasche, die Klappe im linken Flügel steht offen
    LT2 = [(-WT2 / 2, 0), (WT2 / 2, 0)] + [(WT2 / 2 * math.cos(math.pi * i / 10), HT2 - WT2 / 2 + WT2 / 2 * math.sin(math.pi * i / 10)) for i in range(11)]
    b = K.teil('eg_k_tuer_b', 'eg', art='tuer', loch=LT2, sitz=.12, gewicht=1.8, boden=1)
    b.zug(GEW, GEWo(LT2), 'band', zu=False)
    b.scheibe(LT2, -.28, 'bretter')
    b.quader(-.014, 0, -.28, .014, HT2 - .02, -.262, 'lack', ohne='hou')
    b.quader(-WT2 / 2, 1.88, -.28, WT2 / 2, 1.96, -.25, 'lack', ohne='hlr')
    for y in (.22, .92, 1.62):
        for s in (-1, 1):
            b.quader(s * .30 - .25, y, -.28, s * .30 + .25, y + .09, -.262, 'lack', ohne='h')
    b.viereck((-.49, 1.08, -.274), (-.11, 1.08, -.274), (-.11, 1.56, -.274), (-.49, 1.56, -.274), 'dunkel')
    for i in range(4):
        stange(b, (-.42 + i * .08, 1.08, -.262), (-.42 + i * .08, 1.56, -.262), .012, 'eisen')
    b.dreh([(.0, 0), (.04, .0), (.05, .03), (.03, .06), (.0, .07)], .10, -.28, 7, 'messing', y0=1.15)
    b.quader(-WT2 / 2 - .16, -.12, -.28, WT2 / 2 + .16, 0, .36, 'stein', ohne='hu')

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

    def altladen(name, gewicht, rueck):
        """Laden im alten Haus: beide Torflügel nach innen aufgeschlagen, Brett mit Schrift darüber, dahinter die Regale"""
        b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.10, gewicht=gewicht, boden=1, breit=1)
        b.zug(GEW, GEWo(LL), 'kalk', zu=False)
        raum(b, WL, HL, -.28, -.95, rueck) if rueck else None     # ohne Angabe baut der Laden seinen Raum selbst
        for sg in (-1, 1):
            P = [(sg * (WL / 2 - .03), 0, -.30), (sg * (WL / 2 - .34), 0, -.93), (sg * (WL / 2 - .34), HL, -.93), (sg * (WL / 2 - .03), HL, -.30)]
            b.flaeche(P if sg < 0 else P[::-1], 'nagel')
        b.quader(-WL / 2 - .16, -.10, -.28, WL / 2 + .16, 0, .34, 'stein', ohne='hu')
        return b

    KRUG = [(.13, 0), (.25, .22), (.26, .36), (.15, .54), (.12, .58), (.16, .62), (.0, .60)]
    b = altladen('eg_k_laden', 1.6, 'nische'); regal(b, -.64, .64, (1.05, 1.42, 1.79), -.95, 'kraemer', 51, holz='bretter')      # Kolonialwaren: Kiste, Tonkrug
    b.quader(-.75, 0, -.6, -.15, .7, -.30, 'bretter', ohne='hu'); b.dreh(KRUG, .50, -.55, 10, 'ton', y0=0)
    b = altladen('eg_k_laden_b', 1.4, 'wand_h')                                         # Bäckerei: Tresen mit Broten, Regal, Mehlsack
    schraege(b, -.74, .20, .78, -.34, 1.06, -.74, 'bretter', 'bretter'); brote(b, -.70, .16, .80, -.36, 1.04, -.70, 3, 5, saat=52)
    for y, lg in ((1.42, True), (1.80, False)):
        b.quader(-.62, y - .035, -.95, .62, y, -.72, 'bretter', ohne='hlr'); brote(b, -.58, .58, y, -.82, y, -.84, 1, 6, lang=lg, saat=int(y * 50))
    b.dreh([(.17, 0), (.22, .20), (.20, .46), (.10, .56), (.0, .56)], .55, -.52, 9, 'stoff_w', y0=0)
    b = altladen('eg_k_laden_c', 1.4, 'gewebe')                                         # Kunsthandwerk: Hängematten im Eingang, Krüge, Strohhüte
    stange(b, (-WL / 2, HL - .16, -.20), (WL / 2, HL - .16, -.20), .03, 'holz')
    for xa, xb, y0 in ((-.96, -.58, .85), (-.50, -.22, 1.30), (.52, .94, .70)):
        b.viereck((xa, y0, -.19), (xb, y0, -.19), (xb, HL - .16, -.19), (xa, HL - .16, -.19), 'gewebe')
    b.dreh(KRUG, -.40, -.60, 10, 'ton', y0=0); b.dreh([(r_ * .75, y * .7) for r_, y in KRUG], .12, -.50, 10, 'ton', y0=0)
    for y in (1.10, 1.52, 1.94):                                                                    # Hüte am rechten Flügel
        b.dreh([(.0, .115), (.07, .10), (.085, .0), (.19, .02), (.19, .0), (.0, .0)], .38, -.62, 9, 'stroh', y0=y)
    b = altladen('eg_k_laden_d', 1.4, 'nische'); regal(b, -.64, .64, (1.32, 1.70), -.95, 'kraemer', 53, holz='bretter')     # Obst: angekippte Kisten vor der Schwelle
    for x0, x1, h_ in ((-.92, -.34, .40), (-.29, .29, .50)):
        schraege(b, x0, x1, h_, .62, h_ + .26, .12, 'obst', 'bretter')
    b.quader(.40, 0, -.60, .90, .80, -.30, 'bretter', ohne='hu')

    b = altladen('eg_k_laden_e', 1.5, None)                                          # Gasthaus: dunkle Stube, gedeckte Tische
    gastraum(b, WL, HL, -.28, -1.55, ((-.34, -.72, .56), (.40, -1.12, .56)), holz='holz', stoff='stoff_w', lampen=(-.35, .35)); b.quader(-.98, .62, -.26, -.62, 1.42, -.22, 'nische', ohne='')
    for i in range(5):
        b.quader(-.93, 1.30 - i * .13, -.22, -.93 + (.24, .18, .26, .20, .14)[i], 1.33 - i * .13, -.216, 'stoff_w', ohne='h')

    # ---------- Kolonial, Bänder ----------
    b = K.teil('sims_k', 'sims', breite=1.2, traufe=1)             # Sparrenköpfe unter dem weit vorstehenden Ziegeldach, darunter eine Putzkehle
    for x in (.2, .6, 1.0):
        sparren(b, x, .09, -.015, .14, .66, 'holz')
    gesims(b, [(0, -.29), (.04, -.29), (.08, -.22), (.08, -.17), (0, -.17)], 0, 1.2, 'kalk', ein=.012)
    b.quader(0, -.18, 0, 1.2, .0, .022, 'holz', ohne='hulr')   # Brett zwischen den Sparren: sonst steht über dem Gesims ein Streifen Wand in der Hausfarbe
    b = K.teil('sockel_k', 'sockel', breite=2.0, boden=1)   # farbiges Sockelband
    gesims(b, [(0, 0), (.008, 0), (.008, .765), (0, .77)], 0, 2.0, 'band', ein=.012)     # nur gestrichen, keine Platte
    b = K.teil('band_k', 'band', breite=2.0)             # schmales weißes Gurtband
    gesims(b, [(0, -.075), (.04, -.075), (.065, -.03), (.065, .03), (.03, .066), (0, .066)], 0, 2.0, 'kalk', ein=.012)   # oben 4 mm unter der Fasche der Fenstertüren

    # ---------- Kolonial, Anbauten ----------
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=3.0, anteil=.14, geschosse='eg')     # Laterne am geschmiedeten Arm
    b.quader(-.014, 0, 0, .014, .035, .55, 'eisen', ohne='h')
    b.quader(-.035, -.48, 0, .035, .09, .018, 'eisen', ohne='h')                        # Wandplatte, an der der Arm sitzt
    kette(b, [(0, -.42, 0), (0, -.36, .22), (0, -.10, .46), (0, .0, .52)], .026, 'eisen')
    b.dreh([(.0, -.46), (.06, -.44), (.11, -.14), (.12, -.12), (.03, -.04), (.0, -.04)], 0, .52, 6, 'glas_l')
    b.dreh([(.12, -.12), (.14, -.10), (.05, .0), (.0, .02)], 0, .52, 6, 'eisen')

    b = K.teil('anbau_bugan', 'anbau', platz='grenze', hoehe=0, anteil=.10, geschosse='eg')         # Bougainvillea: aus dem Topf am Wandfuß die Wand hinauf, oben hängt sie in Polstern über
    b.dreh([(.19, 0), (.26, .38), (.29, .38), (.29, .46), (.0, .46)], 0, .31, 11, 'ton', y0=0)   # schmal gehalten: sonst wächst sie vor die Läden
    kette(b, [(0, .44, .30), (.03, .70, .20), (.08, 1.0, .10), (.04, 1.35, .06), (-.05, 1.7, .05), (-.04, 2.05, .06), (.05, 2.4, .07), (.10, 2.80, .13)], .042, 'stamm', n=5)
    kette(b, [(.04, 1.35, .06), (-.10, 1.7, .05), (-.22, 2.1, .06), (-.28, 2.45, .09), (-.30, 2.66, .13)], .028, 'stamm'); kette(b, [(.08, 1.0, .10), (.20, 1.4, .06), (.25, 1.8, .05), (.36, 2.2, .07), (.42, 2.60, .13)], .028, 'stamm')
    for c_, r_, sd, s_ in (((-.30, 2.68, .14), .32, 61, (1.10, .75, .45)), ((.10, 2.88, .16), .38, 62, (1.20, .70, .42)), ((.42, 2.62, .13), .31, 63, (1.05, .78, .45)), ((-.40, 2.26, .13), .23, 65, (.75, 1.40, .50)),
                           ((.10, 2.38, .15), .26, 66, (.95, 1.25, .48)), ((.48, 2.18, .13), .20, 67, (.75, 1.45, .50)), ((-.20, 1.92, .09), .20, 68, (.8, 1.5, .4)), ((.22, 1.78, .08), .17, 69, (.8, 1.7, .4))):
        bluetenbusch(b, c_, r_, sd, s_)
    for c_, r_, sd, s_ in (((.0, 1.42, .08), .16, 84, (.9, 1.7, .4)), ((.10, .98, .12), .12, 85, (.9, 1.6, .5)), ((-.02, .60, .28), .15, 86, (1.2, .8, 1.))):   # Laub am Stamm und über dem Topfrand
        busch(b, c_, r_, 'laub', saat=sd, s=s_, blatt=.13, dicht=.85, kern='laub', kg=.55)

    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.12, geschosse='eg')        # große Tontöpfe mit Grün am Wandfuß
    for x, z_, r_, hh, lm, sd in ((-.22, .28, .18, .38, 'laub', 71), (.26, .24, .14, .28, 'blume', 72)):
        b.dreh([(r_ * .72, 0), (r_ * 1.0, hh * .84), (r_ * 1.12, hh * .84), (r_ * 1.12, hh), (.0, hh)], x, z_, 10, 'ton', y0=0)
        geranie(b, (x, hh, z_), r_ * 1.65, sd) if lm == 'blume' else busch(b, (x, hh + r_ * 1.6, z_), r_ * 1.9, lm, saat=sd, s=(1, 1.3, 1))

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
        gesims(b, [(0, y), (.10, y), (.10, y + .05), (.17, y + .10), (.17, y + .15), (0, y + .19)], -w / 2 - .30, w / 2 + .30, 'stuck')
        if giebel:                                                                  # Segmentgiebel
            pts = [(-w / 2 - .26 + (w + .52) * i / 8, y + .19 + .20 * math.sin(math.pi * i / 8)) for i in range(9)]
            b.flaeche([(x_, y_, .10) for x_, y_ in reversed(pts)], 'stuck')
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                b.viereck((xa, ya, .10), (xb, yb, .10), (xb, yb, 0), (xa, ya, 0), 'stuck')
        else:
            b.quader(-.07, h + .02, .03, .07, h + .22, .085, 'stuck', ohne='h')     # Schlussstein

    def eisenbalkon(b, bx, bz, n, y=-.02):
        """Kleiner Balkon mit Eisengeländer auf einer Steinplatte mit zwei Konsolen"""
        gesims(b, [(0, y - .13), (bz - .03, y - .13), (bz, y - .10), (bz, y - .02), (bz - .02, y), (0, y)], -bx, bx, 'stuck')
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
    gesims(b, [(0, -.18), (BZs - .03, -.18), (BZs, -.15), (BZs, -.04), (BZs - .02, -.02), (0, -.02)], -BXs, BXs, 'stuck')
    for x in (-BXs + .24, BXs - .24):
        konsole(b, x, -.18, BZs - .12, .42, 'stuck', d=.075)
    BAL = [(.036, 0), (.03, .10), (.066, .28), (.03, .50), (.036, .62)]
    for i in range(8):
        b.dreh(BAL, -BXs + .22 + i * (2 * BXs - .44) / 7, BZs - .10, 7, 'stuck', y0=-.02)
    for s in (-1, 1):
        b.dreh(BAL, s * (BXs - .10), .26, 7, 'stuck', y0=-.02)
        b.quader(s * BXs - .2 if s > 0 else -BXs, -.02, BZs - .20, s * BXs if s > 0 else -BXs + .2, .70, BZs, 'stuck', ohne='u')
        b.quader(s * BXs - .09 if s > 0 else -BXs, .60, 0, s * BXs if s > 0 else -BXs + .09, .70, BZs - .20, 'stuck', ohne='hv')
    b.quader(-BXs + .2, .60, BZs - .19, BXs - .2, .70, BZs - .01, 'stuck', ohne='lr')

    # durchlaufender Eisenbalkon, dahinter Fenstertüren ohne eigenen Balkon
    LE = 1.5
    b = K.teil('lauf_b_balkon', 'lauf', breite=LE, ebene=[1, 3], anteil=.38, vorn=1, reihe='btuer', ende=['ende_b', 'ende_b'])
    BZl = .66
    gesims(b, [(0, -.16), (BZl - .04, -.16), (BZl, -.12), (BZl, -.03), (BZl - .02, 0), (0, 0)], 0, LE, 'stuck')
    konsole(b, LE / 2, -.16, BZl - .12, .40, 'stuck', d=.07)
    for i in range(8):
        x = .094 + i * .1875
        kette(b, [(x, 0, BZl - .06), (x, .28, BZl + .03), (x, .97, BZl - .06)], .016, 'eisen')
    stange(b, (0, .97, BZl - .06), (LE, .97, BZl - .06), .032, 'eisen'); stange(b, (0, .66, BZl - .06), (LE, .66, BZl - .06), .02, 'eisen')
    b = K.teil('ende_b', 'ende', nah=1)                                           # Abschluss an beiden Enden des Laufs, mittig auf dem Rand der Platte
    b.quader(-.03, -.165, 0, .03, .005, BZl + .005, 'stuck', ohne='h')
    for z in (.12, .28, .44):
        stange(b, (0, 0, z), (0, .97, z), .016, 'eisen')
    for y, d in ((.97, .032), (.66, .02)):
        stange(b, (0, y, 0), (0, y, BZl - .06), d, 'eisen')
    b.stab((0, 0, BZl - .06), (0, .99, BZl - .06), .03, 'eisen')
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
    gesims(b, [(0, HQ + .22), (.12, HQ + .22), (.12, HQ + .27), (.20, HQ + .33), (.20, HQ + .38), (0, HQ + .43)], -WQ / 2 - .24, WQ / 2 + .24, 'stuck')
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
    b.quader(-WQ / 2 - .2, -.15, -.24, WQ / 2 + .2, 0, .40, 'granit', ohne='hu')

    WQ3, HQ3 = 1.45, 3.45                                                                   # hohe zweiflüglige Bogentür (San Telmo): gestemmte Flügel, Fächer aus Eisen im Oberlicht
    LQ3 = [(-WQ3 / 2, 0), (WQ3 / 2, 0)] + [(WQ3 / 2 * math.cos(math.pi * i / 12), HQ3 - WQ3 / 2 + WQ3 / 2 * math.sin(math.pi * i / 12)) for i in range(13)]
    b = K.teil('eg_b_bogen', 'eg', art='tuer', loch=LQ3, sitz=.15, gewicht=2, boden=1)
    b.zug(GST, GEWo(LQ3), 'stuck', zu=False); b.quader(-.11, HQ3 - .02, 0, .11, HQ3 + .30, .12, 'stuck', ohne='h')
    KA = HQ3 - WQ3 / 2 - .04; b.scheibe(LQ3, -.23, 'glas'); b.quader(-WQ3 / 2, 0, -.23, WQ3 / 2, KA, -.19, 'lack', ohne='hulro'); b.quader(-WQ3 / 2, KA, -.23, WQ3 / 2, KA + .10, -.15, 'lack', ohne='hlr'); b.quader(-.022, 0, -.19, .022, KA, -.16, 'lack', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.16, .62), (.76, 1.62), (1.76, KA - .12)):
            b.quader(s * .365 - .25, ya, -.19, s * .365 + .25, yb, -.17, 'lack', ohne='h'); b.quader(s * .365 - .17, ya + .08, -.17, s * .365 + .17, yb - .08, -.155, 'lack', ohne='h')
        b.dreh([(.0, 0), (.035, .0), (.045, .03), (.02, .06), (.0, .07)], s * .07, -.16, 6, 'messing', y0=1.18)
    for i in range(1, 8):
        t_ = math.pi * i / 8; stange(b, (.12 * math.cos(t_), KA + .10 + .10 * math.sin(t_), -.19), (.70 * math.cos(t_), KA + .06 + .68 * math.sin(t_), -.19), .018, 'eisen')
    b.quader(-WQ3 / 2 - .2, -.15, -.24, WQ3 / 2 + .2, 0, .40, 'granit', ohne='hu')

    WQ2, HQ2 = 1.05, 2.75                                                                   # schmale Tür zur Treppe: ein Flügel mit Glasfeldern hinter Eisen, schlichter Rahmen, Klingelbrett
    LQ2 = rechteck(WQ2, HQ2)
    b = K.teil('eg_b_tuer', 'eg', art='tuer', loch=LQ2, sitz=.15, gewicht=1.3, boden=1)
    b.zug(GST, GEWo(LQ2), 'stuck', zu=False)
    b.scheibe(LQ2, -.20, 'lack')
    b.scheibe([(-.36, .95), (.36, .95), (.36, 2.60), (-.36, 2.60)], -.195, 'glas')
    b.quader(-.40, .18, -.20, .40, .78, -.175, 'lack', ohne='h')
    for i in range(5):
        stange(b, (-.36 + i * .18, .95, -.17), (-.36 + i * .18, 2.60, -.17), .016, 'eisen')
    for y in (.95, 1.36, 2.19, 2.60):
        stange(b, (-.38, y, -.17), (.38, y, -.17), .02, 'eisen')
    b.dreh([(.0, 0), (.03, .0), (.04, .03), (.02, .06), (.0, .07)], .44, -.18, 7, 'messing', y0=1.05)
    b.quader(-WQ2 / 2 - .2, -.15, -.24, WQ2 / 2 + .2, 0, .36, 'granit', ohne='hu')

    WSb, HSb = 2.1, 2.72
    LSb = rechteck(WSb, HSb)

    def ladenfront(name, gewicht):
        b = K.teil(name, 'eg', art='laden', loch=LSb, sitz=.08, gewicht=gewicht, boden=1, breit=1)
        b.zug([(.12, 0), (.12, .05), (0, .05), (0, -.16)], GEWo(LSb), 'lack', zu=False)                 # hölzerner Rahmen der Ladenfront
        b.quader(-WSb / 2 - .123, HSb + .02, 0, WSb / 2 + .123, HSb + .46, .07, 'lack', ohne='h')           # Schriftbrett
        gesims(b, [(0, HSb + .46), (.14, HSb + .46), (.18, HSb + .50), (.18, HSb + .54), (0, HSb + .58)], -WSb / 2 - .13, WSb / 2 + .13, 'lack')
        b.quader(-WSb / 2 - .12, -.08, -.16, WSb / 2 + .12, 0, .22, 'granit', ohne='hu')
        return b

    b = ladenfront('eg_b_laden', 3)            # Café an der Ecke: Schaufenster über Holzbrüstung, Tür in der Mitte, Markise
    for xa, xb in ((-WSb / 2, -.36), (.36, WSb / 2)):                                   # die Tür in der Mitte steht offen
        b.quader(xa, 0, -.16, xb, .62, -.10, 'lack', ohne='hu'); b.quader(xa, .62, -.16, xb, .68, -.08, 'lack', ohne='h')
    raum(b, WSb, HSb, -.16, -1.30, 'nische'); regal(b, -.95, .95, (1.42, 1.86), -1.30, 'bar', 54, holz='bretter', dicht=.6)     # hinten die Flaschen, davor die Theke mit Hockern, darüber drei Lampen
    b.quader(-WSb / 2, 0, -1.0, WSb / 2, 1.08, -.72, 'bretter', ohne='hlru'); b.quader(-WSb / 2, 1.08, -1.0, WSb / 2, 1.13, -.68, 'holz', ohne='hlru')
    for x in (-.72, .0, .72):
        b.dreh([(.0, .30), (.012, .30), (.012, .16), (.05, .14), (.13, .0), (.0, .03)], x, -.62, 9, 'messing', y0=1.86); stange(b, (x, 2.14, -.62), (x, HSb, -.62), .012, 'eisen')
    for x in (-.55, .48):
        b.dreh([(.13, 0), (.13, .02), (.025, .04), (.025, .70), (.16, .72), (.16, .77), (.0, .77)], x, -.50, 9, 'eisen', y0=0)
    for x in (-WSb / 2 + .03, -.36, .36, WSb / 2 - .03):
        b.quader(x - .035, 0, -.14, x + .035, HSb, -.09, 'lack', ohne='hou')
    b.quader(-WSb / 2, 2.12, -.13, WSb / 2, 2.19, -.093, 'lack', ohne='hlr')
    MY, MZ = HSb - .02, 1.0
    beid(b, [(-WSb / 2 - .08, MY - .50, MZ), (WSb / 2 + .08, MY - .50, MZ), (WSb / 2 + .08, MY, .08), (-WSb / 2 - .08, MY, .08)], 'stoff', d=(0, -.008, 0))
    beid(b, [(-WSb / 2 - .08, MY - .66, MZ), (WSb / 2 + .08, MY - .66, MZ), (WSb / 2 + .08, MY - .50, MZ), (-WSb / 2 - .08, MY - .50, MZ)], 'stoff')
    for x in (-WSb / 2 - .06, WSb / 2 + .06):
        stange(b, (x, MY - .50, MZ), (x, MY - .95, .06), .02, 'eisen')

    def schaufenster(name, gewicht, art, tuer, saat, rueck='nische', holz='holz'):
        """Ladenfront mit Auslage: Holzbrüstung, darüber die Ware auf Brettern, hinten Regale; die Ladentür daneben steht offen"""
        b = ladenfront(name, gewicht)
        raum(b, WSb, HSb, -.16, -1.15, rueck, rueck); regal(b, -WSb / 2 + .05, WSb / 2 - .05, (1.30, 1.66, 2.02), -1.15, art, saat, holz=holz, dicht=.8)
        xa, xb = (-WSb / 2, tuer) if tuer > 0 else (tuer, WSb / 2)
        b.quader(xa, 0, -.16, xb, .55, -.08, 'lack', ohne='hlu'); b.quader(xa, .55, -.16, xb, .61, -.05, 'lack', ohne='hlr')
        for i, y in enumerate((.66, .98)):
            regal(b, xa + .06, xb - .06, (y,), -.42 - i * .20, art, saat + 1 + i, holz=holz, dicht=.6)
        P = [(tuer, 0, -.16), (tuer, 0, -.75), (tuer, .95, -.75), (tuer, .61, -.17)]
        b.flaeche(P if tuer > 0 else P[::-1], 'bretter')
        for x in (-WSb / 2 + .03, tuer, WSb / 2 - .03):
            b.quader(x - .035, 0, -.16, x + .035, HSb, -.09, 'lack', ohne='hou')
        m = (xa + xb) / 2
        b.quader(m - .02, .61, -.15, m + .02, 2.12, -.10, 'lack', ohne='hou')
        b.quader(-WSb / 2, 2.12, -.15, WSb / 2, 2.19, -.093, 'lack', ohne='hlr')
        return b

    schaufenster('eg_b_laden_c', 2.2, 'papier', .32, 61)                                # Buchladen
    schaufenster('eg_b_laden_d', 2.2, 'apotheke', -.32, 65, rueck='wand_h', holz='weiss')      # Apotheke

    b = ladenfront('eg_b_laden_e', 2.4)        # Grillhaus: dunkler Gastraum hinter offener Falttür, gedeckte Tische, Tafel
    gastraum(b, WSb, HSb, -.16, -1.75, ((-.56, -.66, .62), (.60, -.96, .62), (-.30, -1.36, .56)), holz='holz', stoff='stoff_w', lampen=(-.62, .0, .62))
    for sg in (-1, 1):
        for q in (0, 1):                                                                # zusammengeschobene Falttüren mit Glasfeldern
            x = sg * (WSb / 2 - .05 - q * .07); b.quader(min(x, x - sg * .035), 0, -.52, max(x, x - sg * .035), 2.15, -.12, 'lack', ohne='u')
    b.quader(-WSb / 2, 2.15, -.15, WSb / 2, 2.22, -.093, 'lack', ohne='hlr'); b.scheibe(rechteck(WSb, HSb - 2.22, 2.22), -.13, 'glas')
    b.quader(.30, 0, .10, .34, 1.05, .14, 'bretter', ohne='u'); b.quader(.80, 0, .10, .84, 1.05, .14, 'bretter', ohne='u'); b.quader(.32, .30, .09, .82, 1.02, .13, 'nische', ohne='')
    for i in range(5):
        b.quader(.38, .90 - i * .12, .13, .38 + (.32, .24, .36, .20, .28)[i], .93 - i * .12, .134, 'stoff_w', ohne='h')

    b = ladenfront('eg_b_laden_zu2', 1.)       # Laden geschlossen: vier gestrichene Klappläden mit Querriegel
    b.scheibe(LSb, -.13, 'bretter')
    for x in (-WSb / 4, 0, WSb / 4):
        b.quader(x - .014, 0, -.13, x + .014, HSb, -.108, 'lack', ohne='hou')
    b.quader(-WSb / 2 + .06, 1.16, -.13, WSb / 2 - .06, 1.23, -.095, 'eisen', ohne='h')

    b = ladenfront('eg_b_laden_zu', 1.2)       # Laden geschlossen: Rolltor in der Holzfront
    b.scheibe(LSb, -.12, 'rolltor')
    b.quader(-WSb / 2, 0, -.12, WSb / 2, .08, -.08, 'eisen', ohne='hlru')

    WN, HN = 1.1, 2.35
    LN = rechteck(WN, HN)
    b = K.teil('eg_b_fenster', 'eg', art='fenster', loch=LN, sitz=1.0, gewicht=3)            # hohes Fenster mit Bauchgitter und Rollvorhang
    stuckrahmen(b, WN, HN)
    gesims(b, [(0, -.14), (.08, -.14), (.11, -.10), (.11, -.02), (0, 0)], -WN / 2 - .22, WN / 2 + .22, 'stuck')
    b.fenster(LN, .18, 'rahmen', 'glas', nx=2, ny=3)
    b.quader(-WN / 2 + .01, HN * .55, -.10, WN / 2 - .01, HN, -.07, 'rollo', ohne='hlro')
    bauchgitter(b, -WN / 2 - .02, WN / 2 + .02, .0, HN * .62, 6, 'eisen', z=.04, bauch=.15, d=.018)

    WN2, HN2 = 1.25, 1.75
    LN2 = rechteck(WN2, HN2)
    b = K.teil('eg_b_fenster_b', 'eg', art='fenster', loch=LN2, sitz=1.25, gewicht=2)        # breiteres Fenster der Wohnung im Erdgeschoss: Rollvorhang fast unten, flaches Gitter
    b.zug(GST, LN2, 'stuck')
    gesims(b, [(0, -.14), (.08, -.14), (.11, -.10), (.11, -.02), (0, 0)], -WN2 / 2 - .20, WN2 / 2 + .20, 'stuck')
    b.fenster(LN2, .18, 'rahmen', 'glas', nx=2, ny=2)
    b.quader(-WN2 / 2 + .01, HN2 * .30, -.10, WN2 / 2 - .01, HN2, -.07, 'rollo', ohne='hlro')
    gitter(b, -WN2 / 2 + .02, .02, WN2 / 2 - .02, HN2 - .02, -.03, 9, 3, 'eisen', d=.018)

    WGa, HGa = 2.2, 2.9
    LGa = rechteck(WGa, HGa)
    b = K.teil('eg_b_tor', 'eg', art='tor', loch=LGa, sitz=.04, gewicht=1.2, boden=1, breit=1)   # Einfahrt: Holztor mit Kassetten
    b.zug(GST, GEWo(LGa), 'stuck', zu=False)
    b.scheibe(LGa, -.20, 'bretter'); b.quader(-WGa / 2, -.04, -.22, WGa / 2, .015, .06, 'granit', ohne='hlru')
    b.quader(-.02, 0, -.20, .02, HGa, -.17, 'lack', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.15, 1.2), (1.35, 2.1), (2.25, 2.75)):
            b.quader(s * .56 - .42, ya, -.20, s * .56 + .42, ya + .05, -.175, 'lack', ohne='h'); b.quader(s * .56 - .42, yb - .05, -.20, s * .56 + .42, yb, -.175, 'lack', ohne='h')

    # ---------- Schilder ----------
    GOLDS, GOLDG, WEINC, CREMB, PETRO, GRUEG, WEISG, BRAUG = ((.05, .05, .045), (.62, .48, .14)), ((.03, .10, .06), (.66, .52, .16)), ((.30, .04, .04), (.76, .72, .60)), ((.70, .60, .42), (.24, .07, .03)), ((.05, .20, .24), (.80, .70, .40)), ((.06, .24, .10), (.80, .70, .20)), ((.72, .70, .62), (.03, .24, .11)), ((.10, .05, .03), (.74, .60, .32))
    KF, BF = [GOLDS, CREMB, WEINC, GOLDG, PETRO, GRUEG], [GOLDG, WEINC, GOLDS, BRAUG, WEISG, PETRO]; kurz = lambda vor, w: vor + w.lower().translate(str.maketrans('áéíóúüñ', 'aeiouun')).replace(' ', '')
    K_L = {'eg_k_laden': ('ABARROTES', 'TIENDA', 'BODEGA', 'VÍVERES'), 'eg_k_laden_b': ('PANADERÍA', 'HORNO', 'PASTELERÍA'), 'eg_k_laden_c': ('ARTESANÍA', 'HAMACAS', 'SOMBREROS', 'RECUERDOS'), 'eg_k_laden_d': ('FRUTAS', 'JUGOS', 'VERDURAS'), 'eg_k_laden_e': ('RESTAURANTE', 'COMEDOR', 'FONDA')}
    B_L = {'eg_b_laden': ('CAFÉ BAR', 'CONFITERÍA', 'CAFÉ'), 'eg_b_laden_c': ('LIBRERÍA', 'PAPELERÍA', 'IMPRENTA'), 'eg_b_laden_d': ('FARMACIA', 'BOTICA'), 'eg_b_laden_e': ('PARRILLA', 'RESTAURANTE', 'ASADERO'),
           'eg_b_laden_zu': ('SASTRERÍA', 'FLORERÍA', 'ANTIGÜEDADES', 'ZAPATERÍA', 'JOYERÍA', 'ÓPTICA', 'RELOJERÍA', 'TAPICERÍA', 'CERRAJERÍA', 'GALERÍA', 'MUEBLERÍA', 'PELUQUERÍA')}
    ZU = ['eg_b_laden_zu', 'eg_b_laden_zu2']; nr = 0
    for vor, L_, F_, mass in (('k_', K_L, KF, (1.80, HL + .15, .30, .012, .038)), ('b_', B_L, BF, (1.96, HSb + .06, .36, .072, .014))):
        for an, l in L_.items():
            schilder(K, ZU if an == 'eg_b_laden_zu' else [an], *mass[:4], [(kurz(vor, w), w, *F_[(nr + q) % 6]) for q, w in enumerate(l)], dicke=mass[4]); nr += 1

    # ---------- Gründerzeit, Bänder ----------
    b = K.teil('sims_b', 'sims', breite=1.2)             # Kranzgesims auf Konsolen
    gesims(b, [(0, -.52), (.05, -.52), (.09, -.44), (.09, -.32), (.34, -.32), (.42, -.24), (.42, -.10), (.47, -.04), (.47, 0), (0, 0)], 0, 1.2, 'stuck', ein=.012)
    for x in (.2, .6, 1.0):
        b.quader(x - .06, -.50, .09, x + .06, -.32, .30, 'stuck', ohne='ho')
    b = K.teil('band_b', 'band', breite=2.0)             # Gurtgesims über dem Erdgeschoss
    gesims(b, [(0, -.12), (.05, -.12), (.10, -.06), (.10, .05), (.05, .11), (0, .11)], 0, 2.0, 'stuck', ein=.012)
    b = K.teil('sockel_b', 'sockel', breite=2.0, boden=1)   # Granitsockel
    b.quader(0, 0, 0, 2.0, .775, .034, 'dunkel', ohne='hulro')                 # Grund der Fugen
    for x0, x1 in ((.004, .996), (1.004, 1.996)):                                 # zwei Platten je Stück, dazwischen die Fuge
        gesims(b, [(0, 0), (.05, 0), (.05, .72), (.03, .78), (0, .78)], x0, x1, 'granit', ein=.0)
    b = K.teil('sims_w', 'sims', breite=2.0)             # La Boca: gestrichenes Traufbrett mit Zinkblech, mehr Schmuck hat ein Haus aus Schiffsblech nicht
    b.quader(0, -.20, 0, 2.0, -.03, .045, 'lack', ohne='hlr'); gesims(b, [(0, -.03), (.10, -.03), (.10, .0), (0, .02)], 0, 2.0, 'blech', ein=.012)
    b = K.teil('sockel_w', 'sockel', breite=2.0, boden=1)   # niedriger Sockel aus Beton
    b.quader(0, 0, 0, 2.0, .39, .026, 'dunkel', ohne='hulro')
    for x0, x1 in ((.004, .996), (1.004, 1.996)):
        gesims(b, [(0, 0), (.04, 0), (.04, .36), (.02, .40), (0, .40)], x0, x1, 'granit', ein=.0)
    ATS = .5; b = K.teil('krone_b', 'krone', breite=2.0, reihen=1)                # Dachbalustrade über der niedrigen Brüstung
    b.quader(0, ATS - .03, -.24, 2.0, ATS + .09, .03, 'stuck', ohne='ulr'); b.quader(0, 1.16, -.23, 2.0, 1.28, .02, 'stuck', ohne='lr'); b.quader(.0, ATS + .09, -.22, .30, 1.16, .015, 'stuck', ohne='uo')
    for i in range(6):
        b.dreh([(.045, 0), (.040, .06), (.078, .22), (.034, .42), (.050, .575)], .46 + i * .272, -.105, 7, 'stuck', y0=ATS + .09)
    b = K.teil('ecke_b', 'ecke')                         # Eckquader in Putz
    for i in range(6):
        v = .05 if i % 2 else .03; q = .30 + v - .006   # links und rechts um die eigene Stärke über die Hausecke hinaus; lange und kurze Steine macht der Baukasten
        b.quader(-q, i * .65 + .02, 0, q, (i + 1) * .65 - .02, v, 'stuck', ohne='h')

    # ---------- Gründerzeit, Dach und Anbauten ----------
    b = K.teil('dach_b_tank', 'dach', gewicht=2, nur='flach')      # Dachhaus mit Tür, darauf der Wassertank; Antenne
    b.quader(-1.4, -.1, -1.2, 1.4, 2.4, 1.2, 'putz_d', ohne='u')
    b.viereck((-.42, 0, 1.21), (.42, 0, 1.21), (.42, 1.95, 1.21), (-.42, 1.95, 1.21), 'blech')
    b.dreh([(.55, 2.4), (.55, 3.5), (.48, 3.62), (.0, 3.66)], -.5, 0, 16, 'tank')
    stange(b, (1.1, 2.4, .8), (1.1, 4.6, .8), .04, 'eisen')
    for y in (4.4, 4.1, 3.8):
        stange(b, (.6, y, .8), (1.6, y, .8), .02, 'eisen')
    b = K.teil('dach_b_kamin', 'dach', gewicht=1.5)                # gemauerter Schornstein mit Blechhaube
    b.quader(-.3, -.4, -.3, .3, 1.42, .3, 'schlot', ohne='uo')
    b.quader(-.35, 1.42, -.35, .35, 1.56, .35, 'schlot', ohne='o')
    b.viereck((-.35, 1.56, .35), (.35, 1.56, .35), (.35, 1.56, -.35), (-.35, 1.56, -.35), 'russ')
    b.dreh([(.15, 1.56), (.15, 1.86), (.10, 1.86), (.10, 1.98)], 0, 0, 10, 'russ'); b.dreh([(.10, 1.98), (.25, 1.98), (.0, 2.14)], 0, 0, 10, 'tank')   # Rohr mit Spalt unter der Haube

    b = K.teil('anbau_klima_b', 'anbau', platz='grenze', hoehe=2.0, anteil=.07, geschosse='og')   # Außengerät hoch an der Wand zwischen den Fenstern
    b.quader(-.38, 0, .05, .38, .52, .34, 'weiss')
    b.viereck((-.33, .05, .342), (.33, .05, .342), (.33, .47, .342), (-.33, .47, .342), 'klima')
    for x in (-.3, .3):
        stange(b, (x, -.02, 0), (x, -.02, .36), .03, 'eisen')
    b = K.teil('anbau_schild_b', 'anbau', platz='grenze', hoehe=3.1, anteil=.08, geschosse='eg')  # Nasenschild
    b.quader(-.025, 0, .14, .025, .42, 1.06, 'schild_d')
    stange(b, (0, .36, 0), (0, .36, .16), .03, 'eisen'); stange(b, (0, .06, 0), (0, .06, .16), .03, 'eisen')

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'lateinamerika', 'wand', 'yellow_plaster', 1.3, hell=.82, relief=.5)        # fleckiger alter Putz, farblos gestellt
        kachel(K, 'lateinamerika', 'putz', 'plastered_wall', 1.1, hell=.82, relief=.5)   # feiner, gleichmäßiger Putz für die Gründerzeit (dieselbe Datei wie im ersten Backlauf)
        K.kachel('mauer', 'Bricks094', 1.8)                     # Ziegel unter abgeplatztem Putz
        kachel(K, 'lateinamerika', 'ton', DACH, 4.2, orm=True); K.kacheln['dach'] = K.kacheln.pop('ton')    # Mönch und Nonne, alt und fleckig
        kachel(K, 'lateinamerika', 'well', WELL, 2.128, hell=.72)
        kachel(K, 'lateinamerika', 'altputz', ALTP, 3.2, hell=.80); kachel(K, 'lateinamerika', 'quader', ALTQ, 3.2, hell=.80)   # alter Glattputz; Erdgeschoss mit Bandrustika
            # Wellblech, farblos: La Boca streicht es in allen Farben (als Wand und als Dach)
        K.kachel('terrasse', 'Tiles066', .9)                     # Tonplatten der Flachdächer am Río de la Plata (ohne Glanzbild: spart 300 KB)

    # ---------- Regeln ----------
    K.regeln = {   # Kolonialstadt
        'feld': [3.0, 3.9], 'geschoss': 3.5, 'erdgeschoss': 3.9, 'rand': .55,
        # abplatzen klein: dann sitzen die Schäden am nassen Wandfuß; höher liegen sie als braune Inseln mitten auf der Wand wie Aufkleber
        'wand': {'kachel': 'wand', 'mauer': 'mauer', 'abplatzen': .06, 'feucht': .5, 'algen': .3, 'flecken': .18, 'laufspuren': .8},   # flecken höher legt helle Wolken auf blaue und rote Häuser
        'farben': {'wand': ['#ecbf5e', '#d99a2b', '#e07b39', '#c2452d', '#e58e86', '#ea7f6a', '#4a4ca6', '#6fa8d6', '#7fbcb2', '#7fae6a', '#b9583a', '#f0c85a',
                            '#f4efe2', '#f1ead8', '#f6f2e8', '#efe6cf', '#f3ecdc', '#ece4d2', '#f5f0e4', '#f0e8d4'],   # vier von zehn Häusern weiß oder cremefarben
                   'akzent': ['#4a3020', '#3a2618', '#1f5a3c', '#1f4f8a', '#6a1f1a', '#1f6a6a', '#a86a1a', '#5a3a22', '#2a4a7a', '#e4ddcc', '#e4ddcc']},
        'dach': {'form': 'walm', 'neigung': NEIG, 'ueberstand': .72, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#d8ccc0', '#b8aea6', '#fff0dc', '#a89c92', '#e6d6c8', '#cfc6bc'], 'kamine': 0},
        'haus': {'breite': [8, 15], 'traufsprung': 1.2},
        'balkon': .45, 'balkonGeschosse': [1], 'edel': 0, 'band': .45, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .4,
        'tueren': {'abstand': 11, 'mitte': .5, 'wand': 3.2}, 'hof': {'fenster': .5},
    }
    WEISSE = ['#f4f0e6', '#f1ebdd', '#f6f3ea', '#ece6d8', '#f3eee0', '#efe9db', '#f5f1e8', '#eee7d6']
    regeln_quito = {**K.regeln, 'farben': {'wand': [*WEISSE, '#e6cf96', '#c8d2d8'], 'akzent': ['#2a5a9a', '#1f4a80', '#2f6a48', '#24523a', '#5a3a22', '#4a3020', '#6a4428', '#3a7aa0']},      # Andenstädte: vier von fünf Häusern weiß, das Holz blau, grün oder braun
                    'wand': {**K.regeln['wand'], 'algen': .08, 'flecken': .22}, 'dach': {**K.regeln['dach'], 'ueberstand': .60}, 'balkon': .35}
    regeln_stadt = {
        'feld': [2.5, 3.1], 'geschoss': 4.0, 'erdgeschoss': 4.5, 'rand': .5,
        'wand': {'name': 'altputz', 'kachel': 'altputz', 'mauer': 'mauer', 'abplatzen': .06, 'feucht': .6, 'algen': .1, 'flecken': .45, 'laufspuren': 1., 'gewicht': 1, 'eg': 'quader', 'egAnteil': .7},
        'waende': [{'name': 'quader', 'kachel': 'quader', 'mauer': 'mauer', 'abplatzen': .05, 'feucht': .6, 'algen': .1, 'flecken': .4, 'laufspuren': .8, 'gewicht': .0001, 'nur': 'eg', 'hausfarbe': 1}],
        'farben': {'wand': ['#d9d2c0', '#cfc6b0', '#e3dccb', '#bfb8a8', '#d8c9a8', '#b9b3a6', '#c7c9c4', '#ebe6da', '#d8b0a0', '#c9a090', '#d2b070', '#b8c2b0', '#aebac2', '#e0c9b0', '#a9a69e'],
                   'akzent': ['#2f4a3a', '#233a2e', '#6b6f6a', '#4a3426', '#5a2a26', '#2a3a50', '#8a8f8a', '#3a3c3a']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'terrasse', 'farbe': '#c9b9a4', 'kamine': 1.3, 'attika': .5},
        'haus': {'breite': [8.5, 14], 'traufsprung': 3.2},
        'balkon': .35, 'balkonGeschosse': [1, 2], 'edel': .5, 'band': .85, 'baender': 'eg', 'dg': .55, 'krone': .6, 'symmetrie': .7,
        'tueren': {'abstand': 12, 'mitte': .6, 'wand': 3.0}, 'hof': {'fenster': .7}, 'brandwand': {'farbe': '#a8a297'},
    }
    LACK_BOCA = ['#e8b21e', '#2a6cc0', '#c8362a', '#2f8a55', '#e0762a', '#38a0a8', '#d85a8a', '#7a4aa0', '#e6d04a', '#3a56a8', '#5aa84a']
    regeln_boca = {
        'feld': [2.4, 3.2], 'geschoss': 3.5, 'erdgeschoss': 3.8, 'rand': .45,
        'wand': {'name': 'well', 'kachel': 'well', 'abplatzen': 0, 'feucht': .25, 'algen': 0, 'flecken': .3, 'laufspuren': .6, 'gewicht': 2.2, 'rau': .6, 'farben': LACK_BOCA, 'eg': 'bunt', 'egAnteil': .6},
        'waende': [{'name': 'bunt', 'kachel': 'putz', 'mauer': 'mauer', 'abplatzen': .07, 'feucht': .4, 'algen': .05, 'flecken': .3, 'laufspuren': .6, 'gewicht': 1, 'farben': LACK_BOCA[::-1]}],
        'farben': {'wand': LACK_BOCA, 'akzent': ['#1f7a4a', '#2a5ab0', '#c0302a', '#e0a81e', '#f0ece0', '#d8642a', '#2a8a90']},
        'dach': {'form': 'sattel', 'neigung': 14, 'ueberstand': .28, 'kachel': 'well', 'farbe': '#c8ccce', 'farben': ['#ffffff', '#d8b8a0', '#e4e8ea', '#c98a68'], 'blech': 1, 'raster': 0, 'kamine': .4, 'dicke': .06},
        'brandwand': {'farbe': '#a8b0b4', 'art': 'well'},
        'haus': {'breite': [6, 10], 'traufsprung': 1.4}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .3,
        'tueren': {'abstand': 8, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .5},
    }
    def schriften(vor, L_, ohne=()):
        return [q for an, l in L_.items() if an not in ohne for q in namen(*[kurz(vor, w) for w in l], leer=3 if an == 'eg_b_laden_zu' else 0)]
    KOLN, STADTN = schriften('k_', K_L) + schriften('b_', B_L, ('eg_b_laden_zu', 'eg_b_laden_e')), schriften('b_', B_L)
    KOLT = lambda **g: [T('og_k_a'), T('og_k_zu'), T('og_k_reja'), T('og_k_kasten', gewicht=g['kasten']), T('eg_k_portal'), T('eg_k_tuer'), T('eg_k_tuer_b'), T('eg_k_reja', gewicht=g['reja']), T('eg_k_eisen', gewicht=g['eisen']), T('eg_k_laden'), T('eg_k_laden_b'), T('eg_k_laden_c'), T('eg_k_laden_d'), T('eg_k_laden_e'),
                        T('eg_b_laden', gewicht=1), T('eg_b_laden_c', gewicht=.8), T('eg_b_laden_d', gewicht=.8), T('sims_k', ecke=.09), T('sockel_k'), T('band_k'), *KOLN, T('anbau_laterne')]
    for q, n_ in ((DACH, 'clay_roof_tiles_02'), (WELL, 'Wellblech (gerechnet, ohne Aufnahme)'), (GRANIT, 'Granite002B'), (ALTP, 'plastered_wall'), (ALTQ, 'plastered_wall')):
        if q in K.quellen:
            K.quellen[q]['id'] = n_
    abschluss(K, vorschau, [['eg_k_reja', 'eg_k_portal', 'eg_k_eisen', 'eg_k_tuer', 'eg_k_laden', 'eg_k_laden_b', 'eg_k_tuer_b', 'eg_k_laden_c', 'eg_k_laden_d', 'eg_k_laden_e'],
                            ['eg_b_portal', 'eg_b_bogen', 'eg_b_laden', 'eg_b_laden_e', 'eg_b_laden_zu2', 'eg_b_fenster', 'eg_b_tor', 'eg_b_laden_zu', 'eg_b_tuer', 'eg_b_laden_c', 'eg_b_fenster_b', 'eg_b_laden_d'],
                            ['og_k_a', 'og_k_balkon', 'og_k_reja', 'og_k_zu', 'og_kt_a', 'og_b_a', 'og_b_balkon', 'og_b_zu', 'og_b_edel', 'og_b_rollo'],
                            ['og_k_zu', 'og_k_a', 'og_k_reja', 'og_kt_b', 'og_k_kasten', 'og_bt_a', 'og_b_rollo', 'dg_b', 'og_b_zu', 'dg_b_rollo']], (.80, .55, .10), (.10, .07, .045), 3.2, [
        ('lateinamerika_kolonial', [*KOLT(kasten=.8, reja=3, eisen=2), T('og_k_balkon'), T('lauf_k_balkon'), T('ende_k'), T('og_kt_a'), T('og_kt_b'), T('anbau_bugan'), T('anbau_toepfe')], K.regeln, ['wand', 'mauer', 'dach']),
        ('lateinamerika_quito', [   # Quito, Cuenca, Popayán: weiß gekalkt, schlichter als an der Küste, keine Bougainvillea
            *KOLT(kasten=.6, reja=.6, eisen=3.4), T('og_k_balkon', gewicht=.7), T('og_b_a', gewicht=1.4, familie='kolonial'), T('og_b_zu', gewicht=1, familie='kolonial'), T('anbau_toepfe', anteil=.05)], regeln_quito, ['wand', 'mauer', 'dach']),
        ('lateinamerika_stadt', [
            T('og_b_a'), T('og_b_zu'), T('og_b_rollo'), T('og_b_edel'), T('og_b_balkon'), T('lauf_b_balkon'), T('ende_b'), T('og_bt_a'), T('og_bt_b'), T('og_bt_c'), T('dg_b'), T('dg_b_rollo'),
            T('eg_b_bogen'), T('eg_b_portal', gewicht=1), T('eg_b_tuer'), T('eg_b_laden', gewicht=2.4), T('eg_b_laden_e', gewicht=1.8), T('eg_b_laden_c'), T('eg_b_laden_d', gewicht=1.4), T('eg_b_laden_zu'), T('eg_b_laden_zu2'), T('krone_b'), T('eg_b_fenster'), T('eg_b_fenster_b'), T('eg_b_tor'), T('sims_b'), T('band_b'), T('sockel_b'), T('ecke_b'), *STADTN,
            T('dach_b_tank'), T('dach_b_kamin'), T('anbau_klima_b'), T('anbau_schild_b'), T('anbau_laterne', anteil=.05, hoehe=3.3)], regeln_stadt, ['altputz', 'quader', 'mauer', 'terrasse']),
        ('lateinamerika_boca', [   # La Boca: Mietshäuser der Hafenarbeiter aus Wellblech, jedes Geschoss in einer anderen Farbe
            T('og_k_zu', gewicht=2), T('og_k_a', gewicht=2), T('og_b_zu', gewicht=1.2, familie='kolonial'), T('og_b_a', gewicht=1, familie='kolonial'), T('dg_b', rolle='og', familie='kolonial', gewicht=1, sitz=1.0),
            T('eg_k_tuer_b', gewicht=2), T('eg_b_tuer', gewicht=1.6), T('eg_b_portal', gewicht=.8), T('eg_b_laden', gewicht=1.4), T('eg_b_laden_e', gewicht=1.6), T('eg_b_laden_c', gewicht=.9), T('eg_b_laden_d', gewicht=.6), T('eg_b_laden_zu', gewicht=.6), T('eg_b_laden_zu2', gewicht=.6), T('eg_b_fenster_b', gewicht=2), T('eg_k_eisen', gewicht=1.6), T('sims_w'), T('sockel_w'), *STADTN,
            T('dach_b_kamin'), T('anbau_toepfe'), T('anbau_laterne', anteil=.08, hoehe=3.1), T('anbau_klima_b', anteil=.04)], regeln_boca, ['well', 'putz', 'mauer']),
    ])


# =====================================================================================================================
# Backlauf 3: Mexiko (Zentren aus der Kolonialzeit) und Brasilien (Altstädte an der Küste)
# =====================================================================================================================
def segbogen(w, h, st=.17, n=8):
    """Öffnung mit flachem Segmentbogen: Breite, Höhe im Scheitel, Stich"""
    r = (w * w / 4 + st * st) / (2 * st); a_ = math.asin(w / 2 / r)
    return [(-w / 2, 0), (w / 2, 0)] + [(r * math.sin(a_ - 2 * a_ * i / n), h - r + r * math.cos(a_ - 2 * a_ * i / n)) for i in range(n + 1)]


def mexbras(aus, vorschau):
    K = Bausatz('lateinamerika_mx', a[0], aus)
    K.schrift = bpy.data.images.load(SCHRIFT); K.quellen['Inter'] = INTER
    TEX = lambda n_: os.path.join(os.path.dirname(os.path.abspath(aus)), 'tex', n_)
    DACH = einmal(TEX('tondach'), lambda o: blass(K, o, 'clay_roof_tiles_02', .42, (2.5, 2.75, 2.9), flechten=.7)); GRANIT, ALTP = einmal(TEX('granitplatten'), lambda o: granitplatten(K, o)), einmal(TEX('altputz'), lambda o: altputz(K, o))
    # ---------- Materialien ----------
    RUSS = (.09, .08, .07)
    K.foto('kalk', 'plastered_wall', 1.1, hell=.80, farbe=(1., .985, .95), schmutz=.7, var=.08, streifen=.5, relief=.4, kante=.008, dreck=RUSS, dichte=.8)     # weiße Rahmen und Gesimse
    K.foto('putz', 'plastered_wall', 1.1, tint='wand', hell=.82, schmutz=.6, var=.09, streifen=.4, relief=.4, kante=.008, dreck=RUSS, dichte=.6)
    K.foto('putz_d', 'plastered_wall', 1.1, tint='wand', hell=.82, schmutz=.6, var=.09, streifen=.4, relief=.4, kante=.008, dichte=.22)
    K.foto('oxid', 'plastered_wall', 1.1, hell=.30, farbe=(1.0, .085, .062), schmutz=.35, var=.12, streifen=.2, relief=.4, kante=.006, dreck=(.16, .06, .045), dichte=.6)   # Oxidrot, gemessen in Guanajuato: Farbton 359 bis 4, Sättigung 42 bis 78
    K.foto('band', 'plastered_wall', 1.1, tint='akzent', hell=.70, schmutz=.75, var=.12, streifen=.3, relief=.4, kante=.006, dreck=RUSS, dichte=.6)            # farbige Fasche und Sockel (guardapolvo)
    K.foto('cantera', 'plastered_wall', .9, hell=.30, farbe=(1.24, 1., .70), schmutz=.75, var=.18, streifen=.5, relief=.7, kante=.010, rau_fest=.88, patina=.35, dreck=RUSS)   # gelblicher Tuff der Rahmen in Oaxaca
    K.foto('granit', GRANIT, 1.2, schmutz=.6, var=.12, streifen=.3, relief=.6, kante=.006, dichte=1.2)
    K.foto('holz', 'Wood051', .8, farbe=(.80, .72, .66), schmutz=.55, var=.14, streifen=.2, relief=.7, kante=.004, abrieb=.3, abriebfarbe=(.36, .28, .20), dichte=.7)
    K.foto('rolltor', 'painted_metal_shutter', 2.0, hell=.36, farbe=(.98, 1., 1.), schmutz=.75, var=.16, streifen=.5, relief=1.4, kante=.003, dreck=(.24, .15, .08), dichte=.55)
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.55, abrieb=.6)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.05, schmutz=.55)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.16, schmutz=.55, abrieb=.7, dichte=.8)
    K.lack('weisslack', 'PaintedWood009C', 1.1, tint=None, hell=.72, schmutz=.55, abrieb=.35)                                                                  # weiße Fensterflügel der brasilianischen Häuser
    nagelholz(K, 'nagel'); blech(K, 'blech')
    K.glas('glas', vorhang=.5); K.glas('glas_l', vorhang=.15, dichte=.4)
    K.eisen('eisen'); K.mats['eisen']['dichte'] = 2.
    for n_, f_, r_, d_ in (('messing', (.55, .38, .12), .4, .6), ('innen', (.07, .06, .05), .9, .3), ('stube', (.40, .36, .29), .9, .4), ('dunkel', (.012, .011, .010), .9, .2), ('ton', (.42, .17, .08), .85, .6), ('tank', (.022, .022, .025), .5, .4), ('stahl', (.46, .47, .48), .35, .5),
                           ('tuch_w', (.72, .70, .64), .9, .5), ('tuch_r', (.52, .05, .05), .9, .5), ('stroh', (.62, .47, .24), .85, .8), ('hocker', (.60, .10, .05), .5, .5), ('stamm', (.11, .08, .06), .9, 1.5)):
        K.farbton(n_, f_, rau=r_, schmutz=.45 if n_ not in ('dunkel',) else 0, var=.14 if n_ != 'dunkel' else 0, dichte=d_)
    warenstoffe(K)
    gewebe(K, 'gewebe'); streifen(K, 'streif', (.74, .72, .64), (.50, .06, .05)); streifen(K, 'streif_g', (.74, .72, .64), (.04, .26, .12))
    laub(K, 'laub'); geranienstoff(K); laub(K, 'agave', dunkel=(.05, .10, .07), hell=(.16, .26, .18))

    offen = lambda L: L[1:] + L[:1]
    CAN = [(.17, 0), (.17, .055), (.14, .07), (.03, .07), (0, .05), (0, -.26)]        # Rahmen aus Werkstein (Mexiko)
    GLATTR = [(.13, 0), (.13, .025), (0, .025), (0, -.26)]                             # aufgemalte oder geputzte Fasche
    BRR = [(.18, 0), (.18, .045), (.03, .045), (0, .03), (0, -.24)]                    # breiter weißer Rahmen (Brasilien)

    def eisenbalkon(b, bx, bz, mat, y=-.02, n=9, schmuck=True, hoch=.98):
        """Balkon aus geraden Eisenstäben auf einer Steinplatte; Ringe zwischen den beiden oberen Gurten"""
        gesims(b, [(0, y - .14), (bz - .05, y - .14), (bz, y - .10), (bz, y - .02), (bz - .02, y), (0, y)], -bx, bx, mat)
        for s in (-1, 1):
            konsole(b, s * (bx - .20), y - .14, bz - .10, .28, mat, d=.055)
        xs = [-bx + .04 + i * (2 * bx - .08) / (n - 1) for i in range(n)]
        for x in xs:
            stange(b, (x, y, bz - .05), (x, y + hoch, bz - .05), .016, 'eisen')
        for s in (-1, 1):
            for z_ in (bz * .28, bz * .60):
                stange(b, (s * (bx - .04), y, z_), (s * (bx - .04), y + hoch, z_), .016, 'eisen')
            for yy, d in ((hoch, .032), (hoch - .17, .02), (.10, .02)):
                stange(b, (s * (bx - .04), y + yy, 0), (s * (bx - .04), y + yy, bz - .05), d, 'eisen')
        for yy, d in ((hoch, .034), (hoch - .17, .02), (.10, .02)):
            stange(b, (-bx + .04, y + yy, bz - .05), (bx - .04, y + yy, bz - .05), d, 'eisen')
        if schmuck:
            for xa, xb in list(zip(xs, xs[1:]))[::2]:
                m = (xa + xb) / 2
                kette(b, [(m + .065 * math.cos(t * math.pi / 3), y + hoch - .085 + .065 * math.sin(t * math.pi / 3), bz - .05) for t in range(7)], .012, 'eisen')

    def kopfgesims(b, w, y, mat, aus=.15, ueber=.24):
        gesims(b, [(0, y), (aus * .4, y), (aus * .5, y + .05), (aus, y + .09), (aus, y + .14), (0, y + .18)], -w / 2 - ueber, w / 2 + ueber, mat)

    # ---------- Mexiko, Obergeschoss ----------
    WM, HM = 1.10, 2.35
    LM = rechteck(WM, HM)
    b = K.teil('og_m_a', 'og', loch=LM, sitz=.10, gewicht=3, familie='mex')            # Fenstertür im Werksteinrahmen, Balkon aus Eisen
    b.zug(CAN, LM, 'cantera'); kopfgesims(b, WM, HM + .17, 'cantera')
    b.fenster(LM, .20, 'lack', 'glas', nx=2, ny=4)
    eisenbalkon(b, .88, .46, 'cantera')
    b = K.teil('og_m_zu', 'og', loch=LM, sitz=.10, gewicht=2, familie='mex')           # Holzflügel zu, Geranien am Geländer
    b.zug(CAN, LM, 'cantera'); kopfgesims(b, WM, HM + .17, 'cantera')
    b.scheibe(LM, -.18, 'lack'); b.quader(-.014, 0, -.18, .014, HM, -.155, 'lack', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.12, .72), (.84, 1.50), (1.62, 2.22)):
            b.quader(s * .275 - .19, ya, -.18, s * .275 + .19, yb, -.155, 'lack', ohne='h')
    eisenbalkon(b, .88, .46, 'cantera')
    for x, sd in ((-.55, 31), (.10, 32), (.58, 33)):
        b.dreh([(.09, 0), (.13, .18), (.145, .18), (.145, .23), (.0, .23)], x, .27, 8, 'ton', y0=-.02); geranie(b, (x, .21, .28), .17, sd) if sd != 32 else busch(b, (x, .38, .28), .19, 'laub', saat=sd)
    WM2, HM2 = 1.0, 1.45
    LM2 = rechteck(WM2, HM2)
    b = K.teil('og_m_fenster', 'og', loch=LM2, sitz=.92, gewicht=1.6, familie='mex')   # Fenster in farbiger Fasche hinter flachem Gitter
    b.zug(GLATTR, LM2, 'kalk'); bank(b, WM2, 'kalk', ueber=.16, aus=.08, h=.08)
    b.fenster(LM2, .18, 'lack', 'glas', nx=2, ny=3)
    gitter(b, -WM2 / 2, .0, WM2 / 2, HM2, .02, 7, 3, 'eisen', d=.018)
    b = K.teil('og_m_balkon', 'og', loch=LM, sitz=.10, gewicht=1, balkon=1)            # Mittelachse: Pilaster, Giebelgesims, breiter Balkon
    b.zug(CAN, LM, 'cantera')
    for s in (-1, 1):
        xa, xb = (WM / 2 + .17, WM / 2 + .42) if s > 0 else (-WM / 2 - .42, -WM / 2 - .17)
        b.quader(xa, 0, 0, xb, HM + .22, .06, 'cantera', ohne='hu'); b.quader(xa - .03, HM + .06, 0, xb + .03, HM + .22, .09, 'cantera', ohne='h')
    kopfgesims(b, WM, HM + .22, 'cantera', aus=.22, ueber=.50)
    b.fenster(LM, .20, 'lack', 'glas', nx=2, ny=4)
    eisenbalkon(b, 1.22, .62, 'cantera', n=13)

    # ---------- Mexiko, Erdgeschoss ----------
    WR, HR = 1.05, 2.05
    LR = rechteck(WR, HR)
    b = K.teil('eg_m_reja', 'eg', art='fenster', loch=LR, sitz=1.02, gewicht=3)         # hohes Fenster im Gitterkorb auf einer Steinbank
    b.zug(CAN, LR, 'cantera'); kopfgesims(b, WR, HR + .17, 'cantera')
    gesims(b, [(0, -.24), (.08, -.24), (.24, -.12), (.26, -.10), (.26, 0), (0, 0)], -WR / 2 - .20, WR / 2 + .20, 'cantera')
    b.fenster(LR, .20, 'lack', 'glas', nx=2, ny=4)
    GX, GZ_ = WR / 2 + .06, .20
    for i in range(8):
        x = -GX + i * 2 * GX / 7
        stange(b, (x, 0, GZ_), (x, HR + .10, GZ_), .019, 'eisen')
    for y in (.06, .72, 1.38, HR + .08):
        stange(b, (-GX, y, GZ_ + .016), (GX, y, GZ_ + .016), .026, 'eisen')
        for s in (-1, 1):
            stange(b, (s * GX, y, .05), (s * GX, y, GZ_), .022, 'eisen')
    kette(b, [(-.20, HR + .10, GZ_), (-.10, HR + .24, GZ_), (0, HR + .30, GZ_), (.10, HR + .24, GZ_), (.20, HR + .10, GZ_)], .016, 'eisen')
    for s in (-1, 1):                                                                 # der Werksteinrahmen läuft bis zum Pflaster durch
        b.quader(s * (WR / 2 + .085) - .085, -1.02, 0, s * (WR / 2 + .085) + .085, -.24, .07, 'cantera', ohne='hou')
    b.quader(-WR / 2, -1.02, 0, WR / 2, -.24, .035, 'cantera', ohne='houlr')
    WM3, HM3 = 1.15, 1.90; LM3 = rechteck(WM3, HM3)
    b = K.teil('eg_m_fenster', 'eg', art='fenster', loch=LM3, sitz=.95, gewicht=2)    # einfaches Fenster: gemalte Fasche, Holzläden zu, Gitter
    b.zug(GLATTR, LM3, 'kalk'); bank(b, WM3, 'kalk', ueber=.16, aus=.08, h=.08)
    b.scheibe(LM3, -.16, 'bretter'); b.quader(-.014, 0, -.16, .014, HM3, -.14, 'lack', ohne='hou')
    gitter(b, -WM3 / 2 - .03, -.02, WM3 / 2 + .03, HM3 + .03, .05, 8, 3, 'eisen', d=.018)

    WZ, HZ = 2.0, 2.95
    LZ = segbogen(WZ, HZ, .30, 10)
    b = K.teil('eg_m_zaguan', 'eg', art='tuer', loch=LZ, sitz=.10, gewicht=1.1, boden=1, breit=1)   # Zaguán: Nageltor mit Schlupftür unter einem Korbbogen aus Werkstein
    b.zug([(.24, 0), (.24, .08), (.03, .08), (0, .05), (0, -.32)], offen(LZ), 'cantera', zu=False)
    b.quader(-.13, HZ - .04, .06, .13, HZ + .34, .12, 'cantera', ohne='h')                         # Schlussstein
    b.scheibe(LZ, -.32, 'nagel'); b.quader(-.016, 0, -.32, .016, HZ - .02, -.30, 'lack', ohne='hou')
    for q in ((.16, 0, .20, 1.95), (.80, 0, .84, 1.95), (.16, 1.91, .84, 1.95)):
        b.quader(q[0], q[1], -.32, q[2], q[3], -.302, 'lack', ohne='h')
    b.dreh([(.0, 0), (.05, .0), (.06, .03), (.03, .07), (.0, .08)], .0, -.29, 7, 'messing', y0=1.3)
    b.quader(-WZ / 2 - .26, -.10, -.32, WZ / 2 + .26, 0, .34, 'granit', ohne='hu')
    WT, HT = 1.15, 2.60
    LT = rechteck(WT, HT)
    b = K.teil('eg_m_tuer', 'eg', art='tuer', loch=LT, sitz=.10, gewicht=2.2, boden=1)             # Kassettentür im Werksteinrahmen
    b.zug(CAN, offen(LT), 'cantera', zu=False); kopfgesims(b, WT, HT + .17, 'cantera')
    b.scheibe(LT, -.22, 'lack'); b.quader(-.014, 0, -.22, .014, HT, -.195, 'lack', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.12, .70), (.82, 1.62), (1.74, 2.46)):
            b.quader(s * .29 - .20, ya, -.22, s * .29 + .20, yb, -.195, 'lack', ohne='h')
        b.dreh([(.0, 0), (.035, .0), (.045, .03), (.02, .06), (.0, .07)], s * .07, -.19, 6, 'messing', y0=1.12)
    b.quader(-WT / 2 - .20, -.10, -.22, WT / 2 + .20, 0, .30, 'granit', ohne='hu')
    WT2, HT2 = 1.05, 2.30
    LT2 = rechteck(WT2, HT2)
    b = K.teil('eg_m_tuer_b', 'eg', art='tuer', loch=LT2, sitz=.10, gewicht=1.8, boden=1)          # Eisentür mit Glasfeldern in farbiger Fasche
    b.zug(GLATTR, offen(LT2), 'band', zu=False)
    b.scheibe(LT2, -.16, 'lack'); b.scheibe([(-.38, 1.0), (.38, 1.0), (.38, 2.12), (-.38, 2.12)], -.155, 'glas')
    for i in range(5):
        stange(b, (-.36 + i * .18, 1.0, -.13), (-.36 + i * .18, 2.12, -.13), .016, 'eisen')
    for y in (1.0, 1.36, 1.76, 2.12):
        stange(b, (-.40, y, -.13), (.40, y, -.13), .02, 'eisen')
    b.quader(-.40, .16, -.16, .40, .84, -.14, 'lack', ohne='h')
    b.quader(-WT2 / 2 - .16, -.10, -.18, WT2 / 2 + .16, 0, .28, 'granit', ohne='hu')

    # ---------- Mexiko, Läden ----------
    WL, HL = 2.0, 2.65
    LL = rechteck(WL, HL)

    def mladen(name, gewicht, rueck, wand='innen'):
        """Laden im alten Haus: Werksteinrahmen, Holzflügel nach innen aufgeschlagen, der Name ist als Schriftzug auf die Wand gemalt (anbau_schild_…)"""
        b = K.teil(name, 'eg', art='laden', loch=LL, sitz=.08, gewicht=gewicht, boden=1, breit=1)
        b.zug(CAN, offen(LL), 'cantera', zu=False)
        raum(b, WL, HL, -.26, -1.0, rueck, wand) if rueck else None
        for sg in (-1, 1):
            P = [(sg * (WL / 2 - .02), 0, -.28), (sg * (WL / 2 - .24), 0, -.96), (sg * (WL / 2 - .24), HL, -.96), (sg * (WL / 2 - .02), HL, -.28)]
            b.flaeche(P if sg < 0 else P[::-1], 'bretter')
        b.quader(-WL / 2 - .17, -.09, -.26, WL / 2 + .17, 0, .30, 'granit', ohne='hu')
        return b

    def markise(b, w, y, z, stoff, fall=.44):
        beid(b, [(-w / 2, y - fall, z), (w / 2, y - fall, z), (w / 2, y, .08), (-w / 2, y, .08)], stoff, d=(0, -.008, 0))
        beid(b, [(-w / 2, y - fall - .16, z), (w / 2, y - fall - .16, z), (w / 2, y - fall, z), (-w / 2, y - fall, z)], stoff)
        for x in (-w / 2 + .03, w / 2 - .03):
            stange(b, (x, y - fall, z), (x, y - fall - .42, .06), .02, 'eisen')

    def hocker(b, x, z, mat='hocker', h=.62):
        b.dreh([(.14, 0), (.14, .02), (.025, .04), (.025, h - .06), (.15, h - .05), (.15, h), (.0, h)], x, z, 8, mat, y0=0)

    b = mladen('eg_m_laden', 1.5, 'stube', 'stube')                                                # Taquería: Theke mit Blech und Haube, Hocker davor, Salsaschalen
    b.quader(-.74, 0, -.86, .60, .98, -.46, 'streif', ohne='hu'); b.quader(-.78, .98, -.90, .64, 1.03, -.40, 'stahl', ohne='hu')
    b.quader(-.62, 1.03, -.84, .02, 1.12, -.52, 'tank', ohne='hu')                                # Comal
    b.quader(-.66, 1.95, -.99, .06, 2.45, -.50, 'stahl', ohne='h')                                # Abzug
    for x, m_ in ((.16, 'ton'), (.32, 'tuch_r'), (.48, 'ton')):
        b.dreh([(.05, 0), (.08, .07), (.0, .06)], x, -.56, 8, m_, y0=1.03)
    for x in (-.52, -.05, .42):
        hocker(b, x, -.10)
    b.quader(.14, 1.38, -1.0, .66, 2.14, -.98, 'dunkel', ohne='h')                                 # Tafel mit der Karte
    for i in range(5):
        b.quader(.20, 1.98 - i * .13, -.98, .20 + (.36, .28, .38, .24, .33)[i], 2.02 - i * .13, -.975, 'tuch_w', ohne='h')
    b = mladen('eg_m_laden_b', 1.5, 'nische'); regal(b, -.74, .74, (1.12, 1.48, 1.84), -1.0, 'kraemer', 71, holz='bretter')                                                        # Abarrotes: Ladentisch, Säcke, Obst in Kisten vor der Schwelle
    b.quader(-.74, 0, -.80, .24, .94, -.42, 'bretter', ohne='hu')
    schraege(b, -.92, -.30, .40, .42, .64, .04, 'obst', 'bretter')
    for x, z_, r_ in ((.42, -.52, .19), (.58, -.82, .16)):
        b.dreh([(r_ * .8, 0), (r_, .20), (r_ * .92, .44), (r_ * .5, .54), (.0, .54)], x, z_, 9, 'stroh', y0=0)
    b = mladen('eg_m_laden_c', 1.4, 'wand_h', 'wand_h')                                            # Panadería: Pan dulce auf schrägen Blechen, Regal an der Rückwand
    schraege(b, -.72, .02, .74, -.34, 1.08, -.78, 'stahl', 'bretter'); brote(b, -.70, 0, .755, -.36, 1.075, -.74, 3, 5, lang=False, saat=72)
    schraege(b, .12, .72, .48, -.44, .82, -.84, 'stahl', 'bretter'); brote(b, .14, .70, .495, -.46, .815, -.80, 3, 4, saat=75)
    for y in (1.46, 1.84):
        b.quader(-.74, y - .035, -1.0, .74, y, -.76, 'bretter', ohne='hlr'); brote(b, -.70, .70, y, -.87, y, -.89, 1, 7, lang=y > 1.6, saat=int(y * 40))
    b = mladen('eg_m_laden_d', 1.2, 'wand_h', 'wand_h'); regal(b, -.74, .74, (1.12, 1.48, 1.84), -1.0, 'papier', 73, holz='bretter')      # Papelería: Hefte, Ladentisch
    b.quader(-.74, 0, -.74, .20, .94, -.40, 'bretter', ohne='hu'); b.quader(-.76, .94, -.76, .22, .98, -.38, 'holz', ohne='hu'); regal(b, -.72, .18, (.30, .62), -.44, 'papier', 74, tiefe=.16)
    b = mladen('eg_m_laden_f', 1.4, None)                                                      # Restaurante: dunkler Raum, bunte Tischtücher
    gastraum(b, WL, HL, -.26, -1.60, ((-.36, -.74, .56), (.40, -1.16, .56)), holz='holz', stoff='tuch_r', lampen=(-.35, .35))
    b = mladen('eg_m_laden_e', 1.3, 'gewebe')                                                      # Textiles: Tücher im Eingang, Krüge
    stange(b, (-WL / 2, HL - .14, -.18), (WL / 2, HL - .14, -.18), .03, 'holz')
    for xa, xb, y0 in ((-.94, -.52, .80), (-.44, -.12, 1.30), (.48, .92, .66)):
        b.viereck((xa, y0, -.17), (xb, y0, -.17), (xb, HL - .14, -.17), (xa, HL - .14, -.17), 'gewebe')
    KRUG = [(.13, 0), (.25, .22), (.26, .36), (.15, .54), (.12, .58), (.16, .62), (.0, .60)]
    b.dreh(KRUG, -.30, -.60, 10, 'ton', y0=0); b.dreh([(r_ * .7, y * .7) for r_, y in KRUG], .20, -.46, 10, 'ton', y0=0)
    b = K.teil('eg_m_laden_zu', 'eg', art='laden', loch=LL, sitz=.08, gewicht=1, boden=1, breit=1)   # geschlossen: Rolltor im Werksteinrahmen
    b.zug(CAN, offen(LL), 'cantera', zu=False); b.scheibe(LL, -.14, 'rolltor'); b.quader(-WL / 2, 0, -.14, WL / 2, .08, -.09, 'eisen', ohne='hlru')
    b.quader(-WL / 2 - .17, -.09, -.16, WL / 2 + .17, 0, .28, 'granit', ohne='hu')

    b = K.teil('eg_m_laden_zu2', 'eg', art='laden', loch=LL, sitz=.08, gewicht=1, boden=1, breit=1)  # geschlossen: vier gestrichene Holzflügel
    b.zug(CAN, offen(LL), 'cantera', zu=False); b.scheibe(LL, -.16, 'bretter')
    for x in (-WL / 4, 0, WL / 4):
        b.quader(x - .014, 0, -.16, x + .014, HL, -.138, 'lack', ohne='hou')
    b.quader(-WL / 2 + .05, 1.15, -.16, WL / 2 - .05, 1.22, -.125, 'eisen', ohne='h'); b.quader(-WL / 2 - .17, -.09, -.18, WL / 2 + .17, 0, .28, 'granit', ohne='hu')

    # ---------- Mexiko, Bänder, Dach, Anbauten ----------
    b = K.teil('sims_m', 'sims', breite=2.0)                 # helles Gesims unter der Brüstung des Flachdachs, darunter Wasserspeier aus Ton
    gesims(b, [(0, -.44), (.05, -.44), (.08, -.36), (.08, -.26), (.17, -.16), (.22, -.14), (.22, -.04), (.16, .0), (0, .0)], 0, 2.0, 'kalk', ein=.012)
    for n_, m_, w_ in (('sockel_m', 'band', 'altputz_b'), ('sockel_m_rot', 'oxid', 'altputz')):    # hoher farbiger Sockel (guardapolvo). Er ist nur gestrichen: 8 mm Farbschicht, keine Platte
        b = K.teil(n_, 'sockel', breite=2.0, boden=1, waende=[w_])
        gesims(b, [(0, 0), (.008, 0), (.008, .74), (0, .745)], 0, 2.0, m_, ein=.012)
    b = K.teil('sockel_m_stein', 'sockel', breite=2.0, boden=1, waende=['altputz_s'])    # Sockel aus Werksteinplatten mit offenen Fugen
    b.quader(0, 0, 0, 2.0, .60, .026, 'dunkel', ohne='hulro')
    for x0, x1 in ((.004, .796), (.804, 1.396), (1.404, 1.996)):
        gesims(b, [(0, 0), (.042, 0), (.042, .57), (.025, .605), (0, .605)], x0, x1, 'cantera', ein=.0)
    b = K.teil('band_m', 'band', breite=2.0)
    gesims(b, [(0, -.09), (.05, -.09), (.09, -.04), (.09, .04), (.04, .09), (0, .09)], 0, 2.0, 'kalk', ein=.012)
    b = K.teil('dach_m_tinaco', 'dach', gewicht=4, nur='flach')      # schwarzer Wassertank auf gemauertem Sockel
    b.quader(-.62, -.1, -.62, .62, .55, .62, 'putz_d', ohne='u')
    b.dreh([(.54, .55), (.56, .85), (.54, 1.10), (.56, 1.35), (.50, 1.52), (.16, 1.62), (.16, 1.70), (.0, 1.70)], 0, 0, 16, 'tank')
    b = K.teil('dach_m_haus', 'dach', gewicht=2.4, nur='flach')      # Treppenhaus zum Dach, daneben die Wäsche
    b.quader(-1.2, -.1, -1.1, 1.2, 2.35, 1.1, 'putz_d', ohne='u'); b.quader(-1.3, 2.35, -1.2, 1.3, 2.47, 1.2, 'putz_d', ohne='u')
    b.viereck((-.40, 0, 1.11), (.40, 0, 1.11), (.40, 1.95, 1.11), (-.40, 1.95, 1.11), 'blech')
    b = K.teil('anbau_laterne', 'anbau', platz='grenze', hoehe=3.0, anteil=.14, geschosse='eg')
    b.quader(-.014, 0, 0, .014, .035, .55, 'eisen', ohne='h'); b.quader(-.035, -.48, 0, .035, .09, .018, 'eisen', ohne='h')
    kette(b, [(0, -.42, 0), (0, -.36, .22), (0, -.10, .46), (0, .0, .52)], .026, 'eisen')
    b.dreh([(.0, -.46), (.06, -.44), (.11, -.14), (.12, -.12), (.03, -.04), (.0, -.04)], 0, .52, 6, 'glas_l'); b.dreh([(.12, -.12), (.14, -.10), (.05, .0), (.0, .02)], 0, .52, 6, 'eisen')
    b = K.teil('anbau_agave', 'anbau', platz='grenze', hoehe=0, anteil=.12, geschosse='eg')         # Agave im Tonkübel
    b.dreh([(.20, 0), (.27, .34), (.31, .34), (.31, .43), (.0, .43)], 0, .34, 11, 'ton', y0=0)
    for i in range(15):
        f_, au = i * 2.39996, .30 + .62 * (i / 14)
        dx, dz = math.sin(f_), math.cos(f_) * .8; l = .52 - .12 * (i / 14)
        p0, p1, p2 = (dx * .07, .40, .34 + dz * .07), (dx * (.07 + l * .55 * math.cos(1.45 - au)), .40 + l * .62, .34 + dz * (.07 + l * .55 * math.cos(1.45 - au))), (dx * (.07 + l * 1.05 * math.sin(au)), .40 + l * (1.25 - .55 * au), .34 + dz * (.07 + l * 1.05 * math.sin(au)))
        qx, qz = math.cos(f_) * .055, -math.sin(f_) * .055
        for vz in (1, -1):
            P = [(p0[0] - qx * .7, p0[1], p0[2] - qz * .7), (p0[0] + qx * .7, p0[1], p0[2] + qz * .7), (p1[0] + qx, p1[1], p1[2] + qz), (p2[0], p2[1], max(.02, p2[2])), (p1[0] - qx, p1[1], p1[2] - qz)]
            b.flaeche([(x, y, z + (.0 if vz > 0 else -.004)) for x, y, z in P][::vz], 'agave')

    # ---------- Brasilien, Obergeschoss: hohe Fenstertüren mit Segmentbogen in breiten weißen Rahmen ----------
    WB, HB = 1.05, 2.50
    LB = segbogen(WB, HB)

    def fluegel(b, L, w, h, art):
        if art == 'glas':
            b.fenster(L, .20, 'weisslack', 'glas', nx=2, ny=4)
        else:                                                                                        # farbige Läden zu, oben ein Oberlicht
            b.scheibe(L, -.17, 'glas'); laden(b, -w / 2 + .005, -.004, .01, h - .52, z0=-.15); laden(b, .004, w / 2 - .005, .01, h - .52, z0=-.15)
            b.quader(-w / 2, h - .52, -.17, w / 2, h - .44, -.11, 'weisslack', ohne='hlr'); b.quader(-.02, h - .44, -.17, .02, h - .01, -.13, 'weisslack', ohne='hou')

    MIR = [(.16, 0), (.16, .04), (0, .04), (0, -.24)]                                  # flaches Holz in der Farbe der Türen (Minas Gerais)
    for V, RB, RS in (('br', BRR, 'kalk'), ('mi', MIR, 'lack')):   # br: weiß geputzte Rahmen wie in Salvador, mi: farbiges Holz wie in Ouro Preto
        for nm, gw, art in (('og_' + V + '_a', 3, 'glas'), ('og_' + V + '_zu', 2.4, 'zu')):
            b = K.teil(nm, 'og', loch=LB, sitz=.10, gewicht=gw, familie='bras')
            b.zug(RB, LB, RS); fluegel(b, LB, WB, HB, art)
            eisenbalkon(b, .80, .30, 'granit', n=9)
            if art == 'glas':                                                                            # ein Flügel steht nach innen offen, dahinter der Vorhang
                b.viereck((.06, .30, -.19), (.46, .30, -.19), (.46, 1.9, -.19), (.06, 1.9, -.19), 'tuch_w')
        WG_, HG = 1.0, 1.60
        LG = segbogen(WG_, HG, .12)
        for nm, gw, zu in (('og_' + V + '_guil', 1.8, False), ('og_' + V + '_guil_zu', 1.2, True)):                      # Schiebefenster mit kleinen Scheiben (guilhotina)
            b = K.teil(nm, 'og', loch=LG, sitz=.88, gewicht=gw, familie='bras')
            b.zug(RB, LG, RS); bank(b, WG_, RS, ueber=.22, aus=.10, h=.09)
            if zu:
                b.scheibe(LG, -.12, 'bretter'); b.quader(-.014, 0, -.12, .014, HG - .01, -.097, 'lack', ohne='hou')
                for y in (.25, 1.15):
                    b.quader(-WG_ / 2 + .03, y, -.12, WG_ / 2 - .03, y + .09, -.10, 'lack', ohne='h')
            else:
                b.fenster(LG, .16, 'weisslack', 'glas', nx=3, ny=4, rb=.045, sb=.026); b.quader(-WG_ / 2, HG * .5 - .035, -.17, WG_ / 2, HG * .5 + .035, -.13, 'weisslack', ohne='hlr')
        b = K.teil('og_' + V + '_balkon', 'og', loch=LB, sitz=.10, gewicht=1, balkon=1)                          # Mittelachse: breiter Balkon mit Eisengeländer, Schmuckgesims
        b.zug(RB, LB, RS); b.zug([(.31, 0), (.31, .11), (.27, .13), (.19, .09), (.17, .04)], LB[2:], RS, zu=False); fluegel(b, LB, WB, HB, 'glas')
        for s in (-1, 1):                                                                                  # Kragsteine unter den Bogenenden
            b.quader(s * (WB / 2 + .20) - .09, HB - .34, 0, s * (WB / 2 + .20) + .09, HB - .10, .12, RS, ohne='h')
        eisenbalkon(b, 1.22, .56, 'granit', n=14)

    # ---------- Brasilien, Erdgeschoss ----------
    WU, HU = 1.12, 2.80
    LU = segbogen(WU, HU)
    WE, HE = 1.05, 1.80
    LE = segbogen(WE, HE, .13)
    for V, RB, RS in (('br', BRR, 'kalk'), ('mi', MIR, 'lack')):
        b = K.teil('eg_' + V + '_tuer', 'eg', art='tuer', loch=LU, sitz=.12, gewicht=2.4, boden=1)                # hohe Tür im weißen Rahmen, Oberlicht
        b.zug(RB, offen(LU), RS, zu=False)
        b.scheibe(LU, -.22, 'lack'); b.quader(-.014, 0, -.22, .014, 2.20, -.195, 'lack', ohne='hou')
        b.quader(-WU / 2, 2.20, -.22, WU / 2, 2.28, -.17, 'lack', ohne='hlr'); b.flaeche([(x * .94, y, -.215) for x, y in [(-WU / 2, 2.30), (WU / 2, 2.30)] + [q for q in segbogen(WU, HU - .03)[2:]]], 'glas')
        for s in (-1, 1):
            for ya, yb in ((.12, .72), (.84, 1.44), (1.56, 2.10)):
                b.quader(s * .28 - .19, ya, -.22, s * .28 + .19, yb, -.195, 'lack', ohne='h')
        b.dreh([(.0, 0), (.035, .0), (.045, .03), (.02, .06), (.0, .07)], .08, -.19, 6, 'messing', y0=1.12)
        b.quader(-WU / 2 - .20, -.12, -.24, WU / 2 + .20, 0, .30, 'granit', ohne='hu')
        b = K.teil('eg_' + V + '_tuer_b', 'eg', art='tuer', loch=LU, sitz=.12, gewicht=1.8, boden=1)              # Brettertür, unten ein Eisengitter davor
        b.zug(RB, offen(LU), RS, zu=False)
        b.scheibe(LU, -.20, 'bretter'); b.quader(-.014, 0, -.20, .014, HU - .02, -.177, 'lack', ohne='hou')
        for y in (.30, 1.20, 2.05):
            b.quader(-WU / 2 + .03, y, -.20, WU / 2 - .03, y + .10, -.18, 'lack', ohne='h')
        gitter(b, -WU / 2, .02, WU / 2, 1.05, -.04, 9, 2, 'eisen', d=.018)
        b.quader(-WU / 2 - .20, -.12, -.22, WU / 2 + .20, 0, .30, 'granit', ohne='hu')
        b = K.teil('eg_' + V + '_fenster', 'eg', art='fenster', loch=LE, sitz=.98, gewicht=3)                     # Schiebefenster, die unteren Läden halb zu
        b.zug(RB, LE, RS); bank(b, WE, RS, ueber=.22, aus=.10, h=.09)
        b.fenster(LE, .16, 'weisslack', 'glas', nx=3, ny=4, rb=.045, sb=.026)
        laden(b, -WE / 2 + .01, -.01, .01, .86, z0=-.12); laden(b, .01, WE / 2 - .01, .01, .86, z0=-.12)
        b = K.teil('eg_' + V + '_fenster_b', 'eg', art='fenster', loch=LE, sitz=.98, gewicht=2)                   # Fenster mit Eisengitter
        b.zug(RB, LE, RS); bank(b, WE, RS, ueber=.22, aus=.10, h=.09)
        b.scheibe(LE, -.16, 'bretter'); b.quader(-.014, 0, -.16, .014, HE - .02, -.14, 'lack', ohne='hou')
        gitter(b, -WE / 2, .0, WE / 2, HE - .10, .01, 8, 3, 'eisen', d=.018)
    WP, HP = 1.75, 2.95
    LP = segbogen(WP, HP, .26, 10)
    b = K.teil('eg_br_portal', 'eg', art='tuer', loch=LP, sitz=.12, gewicht=1.1, boden=1, breit=1)     # Portal mit Granitrahmen und Fächer aus Eisen im Oberlicht
    b.zug([(.22, 0), (.22, .07), (.03, .07), (0, .05), (0, -.26)], offen(LP), 'granit', zu=False)
    b.scheibe(LP, -.24, 'glas'); b.quader(-WP / 2, 0, -.24, WP / 2, 2.12, -.20, 'lack', ohne='hulro'); b.quader(-WP / 2, 2.12, -.24, WP / 2, 2.22, -.17, 'lack', ohne='hlr')
    b.quader(-.016, 0, -.20, .016, 2.12, -.178, 'lack', ohne='hou')
    for s in (-1, 1):
        for ya, yb in ((.12, .66), (.78, 1.40), (1.52, 2.02)):
            b.quader(s * .44 - .31, ya, -.20, s * .44 + .31, yb, -.178, 'lack', ohne='h')
    for i in range(1, 8):
        t_ = math.pi * i / 8
        stange(b, (.10 * math.cos(t_), 2.24, -.20), (.78 * math.cos(t_), 2.24 + (.44 + .20 * math.sin(t_)) * math.sin(t_), -.20), .018, 'eisen')
    b.quader(-WP / 2 - .24, -.12, -.26, WP / 2 + .24, 0, .32, 'granit', ohne='hu')

    # ---------- Brasilien, Läden ----------
    WS, HS = 1.95, 2.55
    LS = segbogen(WS, HS, .24, 10)

    def bladen(name, gewicht, rueck, wand='innen', RB=BRR, RS='kalk'):
        """Laden im Erdgeschoss des Sobrado: weit offener Bogen, schmale Holzflügel innen an die Leibung geklappt"""
        b = K.teil(name, 'eg', art='laden', loch=LS, sitz=.10, gewicht=gewicht, boden=1, breit=1)
        b.zug(RB, offen(LS), RS, zu=False)
        raum(b, WS, HS, -.24, -1.0, rueck, wand) if rueck else None
        for sg in (-1, 1):
            P = [(sg * (WS / 2 - .02), 0, -.26), (sg * (WS / 2 - .20), 0, -.94), (sg * (WS / 2 - .20), HS - .28, -.94), (sg * (WS / 2 - .02), HS - .28, -.26)]
            b.flaeche(P if sg < 0 else P[::-1], 'bretter')
        b.quader(-WS / 2 - .20, -.11, -.24, WS / 2 + .20, 0, .28, 'granit', ohne='hu')
        return b

    b = bladen('eg_br_laden', 1.5, 'wand_h', 'wand_h')                                              # Padaria: Glastheke mit Broten, Regal dahinter
    b.quader(-.76, 0, -.78, .66, .42, -.40, 'bretter', ohne='hu')
    for y, z_ in ((.44, -.50), (.70, -.60)):
        b.quader(-.76, y - .02, z_ - .12, .66, y, z_ + .10, 'stahl', ohne='hl'); brote(b, -.74, .64, y, z_ + .03, y, z_ - .05, 1, 8, lang=y > .5, saat=int(y * 100))
    b.stab((-.75, .42, -.41), (-.75, 1.02, -.50), .02, 'stahl'); b.stab((.65, .42, -.41), (.65, 1.02, -.50), .02, 'stahl'); b.quader(-.78, 1.02, -.80, .68, 1.06, -.48, 'stahl', ohne='hu')
    for y in (1.42, 1.78):
        b.quader(-.76, y - .035, -1.0, .76, y, -.76, 'bretter', ohne='hlr'); brote(b, -.72, .72, y, -.87, y, -.89, 1, 7, lang=y < 1.6, saat=int(y * 40))
    b = bladen('eg_br_laden_d', 1.1, 'nische'); regal(b, -.76, .76, (1.14, 1.48, 1.82), -1.0, 'papier', 81, holz='bretter')      # Livraria: Büchertisch
    b.quader(-.72, 0, -.72, .34, .72, -.34, 'bretter', ohne='hu'); regal(b, -.70, .32, (.76,), -.66, 'papier', 82, holz='bretter')
    b = bladen('eg_br_laden_f', 1.3, None)                                                      # Churrascaria, Restaurante: dunkler Raum, gedeckte Tische
    gastraum(b, WS, HS, -.24, -1.60, ((-.36, -.72, .56), (.40, -1.14, .56)), holz='holz', stoff='tuch_w', lampen=(-.35, .35))
    for V, RB, RS in (('br', BRR, 'kalk'), ('mi', MIR, 'lack')):
        b = bladen('eg_' + V + '_laden_b', 1.5, 'nische', 'innen', RB, RS); regal(b, -.76, .76, (1.40, 1.76), -1.0, 'bar', 83, holz='bretter')      # Boteco: Theke, rote Hocker, Tischchen vor der Tür
        b.quader(-.76, 0, -.86, .70, 1.06, -.60, 'streif_g', ohne='hu'); b.quader(-.80, 1.06, -.90, .74, 1.11, -.54, 'stahl', ohne='hu')
        for x in (-.50, .0, .48):
            hocker(b, x, -.34, h=.72)
        b.dreh([(.17, 0), (.17, .02), (.025, .04), (.025, .70), (.27, .72), (.27, .75), (.0, .75)], -.62, .62, 10, 'stahl', y0=0)
        b.dreh([(.03, 0), (.03, .16), (.012, .22), (.012, .27), (.0, .27)], -.68, .60, 6, 'glas_l', y0=.75)
        b = bladen('eg_' + V + '_laden_c', 1.3, 'nische', 'innen', RB, RS); regal(b, -.76, .76, (1.12, 1.48, 1.84), -1.0, 'kraemer', 84, holz='bretter')      # Empório: Säcke, Kisten mit Obst
        b.quader(-.74, 0, -.84, .10, .94, -.52, 'bretter', ohne='hu'); schraege(b, .06, .74, .42, -.18, .70, -.56, 'obst', 'bretter')
        b.dreh([(.16, 0), (.20, .20), (.18, .44), (.10, .54), (.0, .54)], -.52, -.30, 9, 'stroh', y0=0)
        b = bladen('eg_' + V + '_laden_e', 1.1, 'gewebe', 'innen', RB, RS)                                                      # Artesanato: Tücher, Hüte, Krüge
        stange(b, (-WS / 2 + .02, HS - .40, -.20), (WS / 2 - .02, HS - .40, -.20), .03, 'holz')
        for xa, xb, y0 in ((-.90, -.50, .85), (-.40, -.10, 1.25), (.50, .90, .70)):
            b.viereck((xa, y0, -.19), (xb, y0, -.19), (xb, HS - .40, -.19), (xa, HS - .40, -.19), 'gewebe')
        b.dreh(KRUG, .10, -.62, 10, 'ton', y0=0)
        for y in (1.05, 1.45):
            b.dreh([(.0, .115), (.07, .10), (.085, .0), (.19, .02), (.19, .0), (.0, .0)], .16, -.72, 9, 'stroh', y0=y)
        b = K.teil('eg_' + V + '_laden_zu', 'eg', art='laden', loch=LS, sitz=.10, gewicht=1, boden=1, breit=1)    # geschlossen: vier Holzflügel
        b.zug(RB, offen(LS), RS, zu=False); b.scheibe(LS, -.18, 'bretter')
        for x in (-WS / 4, 0, WS / 4):
            b.quader(x - .014, 0, -.18, x + .014, HS - .06, -.16, 'lack', ohne='hou')
        b.quader(-.50, 1.10, -.18, .50, 1.17, -.14, 'eisen', ohne='h'); b.quader(-WS / 2 - .20, -.11, -.20, WS / 2 + .20, 0, .28, 'granit', ohne='hu')

    # ---------- Brasilien, Bänder ----------
    b = K.teil('sims_br', 'sims', breite=1.2)                # weißes, geschweiftes Traufgesims (cimalha), darüber die Mönchziegel der Traufe
    gesims(b, [(0, -.46), (.05, -.46), (.07, -.40), (.07, -.34), (.13, -.24), (.24, -.17), (.30, -.15), (.30, -.05), (0, -.05)], 0, 1.2, 'kalk', ein=.012)
    b = K.teil('sockel_br', 'sockel', breite=2.0, boden=1)
    b.quader(0, 0, 0, 2.0, .64, .016, 'dunkel', ohne='hulro')
    for x0, x1 in ((.004, .896), (.904, 1.396), (1.404, 1.996)):
        gesims(b, [(0, 0), (.03, 0), (.03, .62), (0, .65)], x0, x1, 'granit', ein=.0)
    b = K.teil('band_br', 'band', breite=2.0)
    gesims(b, [(0, -.10), (.045, -.10), (.075, -.04), (.075, .05), (.03, .096), (0, .096)], 0, 2.0, 'kalk', ein=.012)   # oben 4 mm unter den Rahmen der Fenstertüren
    b = K.teil('ecke_br', 'ecke')                            # weißer Eckpfeiler (cunhal)
    b.quader(-.232, .0, 0, .232, 3.6, .038, 'kalk', ohne='h')     # 6 mm schmaler als bündig: sonst liegen beide Seiten der Hausecke in einer Ebene
    b = K.teil('sims_mi', 'sims', breite=1.2, traufe=1)      # Minas: breite Holztraufe auf Sparrenköpfen (cachorros), alles in der Farbe der Türen
    for x in (.2, .6, 1.0):
        sparren(b, x, .10, -.015, .15, .56, 'lack')
    b.quader(0, -.34, 0, 1.2, .0, .030, 'lack', ohne='hlr'); gesims(b, [(0, -.40), (.045, -.40), (.045, -.34), (0, -.34)], 0, 1.2, 'lack', ein=.012)
    b = K.teil('ecke_mi', 'ecke')                            # Eckpfeiler aus Quadern
    for i in range(6):
        b.quader(-.232, i * .60 + .004, 0, .232, (i + 1) * .60 - .004, .038, 'granit', ohne='h')
    b = K.teil('anbau_toepfe', 'anbau', platz='grenze', hoehe=0, anteil=.10, geschosse='eg')         # Kübel mit Blattwerk am Wandfuß
    for x, z_, r_, hh, lm, sd in ((-.22, .28, .18, .38, 'laub', 71), (.26, .24, .14, .28, 'blume', 72)):
        b.dreh([(r_ * .72, 0), (r_ * 1.0, hh * .84), (r_ * 1.12, hh * .84), (r_ * 1.12, hh), (.0, hh)], x, z_, 10, 'ton', y0=0)
        geranie(b, (x, hh, z_), r_ * 1.65, sd) if lm == 'blume' else busch(b, (x, hh + r_ * 1.6, z_), r_ * 1.9, lm, saat=sd, s=(1, 1.3, 1))

    # ---------- Schilder ----------
    ROTW, GELBR, BLAUW, WEISB, GRUENG, ROSA = ((.50, .04, .03), (.84, .80, .68)), ((.70, .48, .05), (.44, .03, .03)), ((.04, .14, .42), (.84, .82, .74)), ((.76, .74, .68), (.04, .12, .38)), ((.03, .24, .11), (.80, .72, .20)), ((.58, .06, .24), (.84, .80, .72))
    kurz = lambda vor, w: vor + w.lower().translate(str.maketrans('áéíóúüñâêôãõç', 'aeiouunaeoaoc')).replace(' ', ''); MF = [ROTW, GELBR, BLAUW, ROSA, GRUENG, WEISB]
    M_L = {'eg_m_laden': ('TAQUERÍA', 'ANTOJITOS', 'NEVERÍA'), 'eg_m_laden_b': ('ABARROTES', 'MISCELÁNEA', 'VERDURAS'), 'eg_m_laden_c': ('PANADERÍA', 'PASTELERÍA', 'TORTILLERÍA'), 'eg_m_laden_d': ('PAPELERÍA', 'LIBRERÍA'),
           'eg_m_laden_e': ('TEXTILES', 'ARTESANÍA', 'SOMBREROS'), 'eg_m_laden_f': ('RESTAURANTE', 'FONDA', 'COMEDOR'),
           'eg_m_laden_zu': ('MERCERÍA', 'ZAPATERÍA', 'TLAPALERÍA', 'PELUQUERÍA', 'JOYERÍA', 'ÓPTICA', 'RELOJERÍA', 'SASTRERÍA', 'IMPRENTA', 'CERRAJERÍA', 'FARMACIA', 'GALERÍA')}
    ZUM = ['eg_m_laden_zu', 'eg_m_laden_zu2']
    for nr, (an, l) in enumerate(M_L.items()):
        schilder(K, ZUM if an == 'eg_m_laden_zu' else [an], 2.10, HL + .20, .40, 0, [(kurz('m_', w), w, *MF[(nr + q * 5) % 6]) for q, w in enumerate(l)], dicke=.018)
    VERDE, AZUL, CREME_, VINHO, OURO = ((.03, .20, .12), (.80, .74, .56)), ((.04, .12, .34), (.82, .80, .72)), ((.74, .68, .52), (.28, .06, .04)), ((.28, .03, .05), (.80, .72, .52)), ((.05, .045, .04), (.66, .50, .16))
    BF_ = [VERDE, AZUL, CREME_, VINHO, OURO]
    B_L = {'eg_br_laden': ('PADARIA', 'CONFEITARIA', 'LANCHONETE'), 'eg_br_laden_b': ('BOTECO', 'SUCOS', 'SORVETERIA'), 'eg_br_laden_c': ('EMPÓRIO', 'MERCEARIA', 'HORTIFRUTI'), 'eg_br_laden_d': ('LIVRARIA', 'PAPELARIA'),
           'eg_br_laden_e': ('ARTESANATO', 'ATELIÊ', 'BAZAR'), 'eg_br_laden_f': ('RESTAURANTE', 'CHURRASCARIA', 'RESTAURANTE E BAR'),
           'eg_br_laden_zu': ('FARMÁCIA', 'SAPATARIA', 'BARBEARIA', 'JOALHERIA', 'ANTIGUIDADES', 'COSTUREIRA', 'FLORICULTURA', 'CHAVEIRO', 'LAVANDERIA', 'AÇOUGUE', 'TINTAS', 'FERRAGENS')}
    for nr, (an, l) in enumerate(B_L.items()):   # die Schilder gelten auch für die Läden mit farbigem Rahmen (mi)
        schilder(K, [an, an.replace('_br_', '_mi_')], 1.90, HS + .19, .26, 0, [(kurz('br_', w), w, *BF_[(nr + q) % 5]) for q, w in enumerate(l)], dicke=.05)

    # ---------- Kachelbare Flächen ----------
    if not PROBE:
        kachel(K, 'lateinamerika', 'altputz', ALTP, 3.2, hell=.80); kachel(K, 'lateinamerika', 'ton', DACH, 4.2, orm=True); K.kacheln['dach'] = K.kacheln.pop('ton')      # dieselben Dateien wie im zweiten Backlauf
        K.kachel('mauer', 'Bricks094', 1.8); K.kachel('terrasse', 'Tiles066', .9)

    # ---------- Regeln ----------
    ALTW = {'name': 'altputz', 'kachel': 'altputz', 'mauer': 'mauer', 'abplatzen': .06, 'feucht': .4, 'algen': .05, 'flecken': .45, 'laufspuren': .8}
    regeln_mx = {
        'feld': [2.4, 3.1], 'geschoss': 3.8, 'erdgeschoss': 4.1, 'rand': .5,
        'wand': {**ALTW, 'gewicht': 1},
        'waende': [{**ALTW, 'name': 'altputz_b', 'gewicht': .6}, {**ALTW, 'name': 'altputz_s', 'gewicht': .5}],     # dieselbe Wand, nur anderer Sockel: Türfarbe oder Werkstein
        'farben': {'wand': ['#b0504a', '#dca048', '#7c93b2', '#a8c0dc', '#cc7a72', '#f2ede0', '#a4483f', '#ecd8a0', '#b8708a', '#d08c48', '#84a68c', '#f0e4c4', '#86524d', '#8ca4c4', '#e2b8a2'],
                   'akzent': ['#5a3420', '#3e2618', '#7a2a1e', '#1f4a3a', '#2a3f66', '#8a4a22', '#4a2a22']},
        'dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'terrasse', 'farbe': '#c8a890', 'rand': '#efeade', 'kamine': 1.6, 'attika': .75},
        'haus': {'breite': [9, 17], 'traufsprung': 1.6}, 'balkon': .35, 'balkonGeschosse': [1], 'edel': 0, 'band': .5, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .55,
        'tueren': {'abstand': 13, 'mitte': .5, 'wand': 2.4}, 'hof': {'fenster': .6}, 'brandwand': {'farbe': '#c9b8a4'},
    }
    regeln_bras = {
        'feld': [2.2, 2.9], 'geschoss': 3.7, 'erdgeschoss': 4.0, 'rand': .5,
        'wand': {'name': 'altputz', 'kachel': 'altputz', 'mauer': 'mauer', 'abplatzen': .06, 'feucht': .4, 'algen': .25, 'flecken': .3, 'laufspuren': .9},
        'farben': {'wand': ['#6592b2', '#4a74a4', '#c4603f', '#d8bc84', '#e0aca6', '#a0c4ae', '#f4efe2', '#e0b880', '#b4ccda', '#e2c8cc', '#d08c74', '#e4cfa0', '#8ab6ae', '#c8d2b0', '#e8dcc8', '#5a86a8'],
                   'akzent': ['#1f5a40', '#2a5a9a', '#7a2a24', '#3a6a5a', '#5a3a24', '#2f4a78', '#8a4a20']},
        'dach': {'form': 'walm', 'neigung': 24, 'ueberstand': .40, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ['#ffffff', '#d8ccc0', '#b8aea6', '#fff0dc', '#a89c92', '#e6d6c8'], 'kamine': 0, 'rand': '#e8e2d6', 'unten': '#e8e2d6'},
        'haus': {'breite': [6, 11], 'traufsprung': 1.8}, 'balkon': .3, 'balkonGeschosse': [1], 'edel': 0, 'band': .7, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': .75,
        'tueren': {'abstand': 8, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .6}, 'brandwand': {'farbe': '#d8d0c0'},
    }
    regeln_minas = {**regeln_bras,   # Ouro Preto, Tiradentes, Paraty: weiße Wände, Farbe nur am Holz
        'wand': {**regeln_bras['wand'], 'algen': .12, 'flecken': .3},
        'farben': {'wand': ['#f4f0e6', '#f2ecde', '#f6f3ea', '#efe9db', '#f3eee2', '#f5f1e7', '#ece6d6', '#f1ecdf', '#f4efe4', '#f2ede1', '#eee8da', '#e6d2a0', '#d4dadc'],
                   'akzent': ['#722c21', '#2c557e', '#2f6248', '#a87a2c', '#28456e', '#5a3a24', '#6a2a24', '#3a7288']},
        'dach': {**regeln_bras['dach'], 'ueberstand': .62, 'unten': '#8a7058', 'rand': '#8a7058'}}
    SCHILD_AN = {'anbau_schild_' + kurz('br_', w): [an, an.replace('_br_', '_mi_')] for an, l in B_L.items() for w in l}      # jede Spielart nennt nur Läden, die sie hat
    def schriften(vor, L_, ohne=()):
        return [q for an, l in L_.items() if an not in ohne for q in namen(*[kurz(vor, w) for w in l], leer=3 if an.endswith('_zu') else 0)]
    for q, n_ in ((DACH, 'clay_roof_tiles_02'), (GRANIT, 'Granite002B'), (ALTP, 'plastered_wall')):
        if q in K.quellen:
            K.quellen[q]['id'] = n_
    abschluss(K, vorschau, [['eg_m_zaguan', 'eg_m_reja', 'eg_m_laden', 'eg_m_tuer', 'eg_m_laden_b', 'eg_m_fenster', 'eg_m_laden_c', 'eg_m_tuer_b', 'eg_m_laden_d', 'eg_m_laden_e', 'eg_m_laden_f', 'eg_m_laden_zu', 'eg_m_laden_zu2'],
                            ['eg_br_portal', 'eg_br_fenster', 'eg_br_laden', 'eg_br_tuer', 'eg_br_laden_b', 'eg_br_fenster_b', 'eg_br_laden_c', 'eg_br_tuer_b', 'eg_br_laden_d', 'eg_br_laden_e', 'eg_br_laden_f', 'eg_br_laden_zu'],
                            ['eg_mi_fenster', 'eg_mi_tuer', 'eg_mi_laden_b', 'eg_mi_fenster_b', 'eg_mi_laden_c', 'eg_mi_tuer_b', 'eg_mi_laden_e', 'eg_mi_laden_zu', 'og_mi_a', 'og_mi_zu', 'og_mi_guil'],
                            ['og_m_a', 'og_m_balkon', 'og_m_zu', 'og_m_fenster', 'og_br_a', 'og_br_balkon', 'og_br_zu', 'og_br_guil', 'og_br_guil_zu']], (.62, .30, .10), (.10, .05, .03), 3.1, [
        ('lateinamerika_mexiko', [
            T('og_m_a'), T('og_m_zu'), T('og_m_fenster'), T('og_m_balkon'),
            T('eg_m_zaguan'), T('eg_m_tuer'), T('eg_m_tuer_b'), T('eg_m_reja'), T('eg_m_fenster'), T('eg_m_laden'), T('eg_m_laden_b'), T('eg_m_laden_c'), T('eg_m_laden_d'), T('eg_m_laden_e'), T('eg_m_laden_f'), T('eg_m_laden_zu', gewicht=.7), T('eg_m_laden_zu2', gewicht=.7), T('sims_m'), T('sockel_m_rot'), T('sockel_m'), T('sockel_m_stein'), T('band_m'),
            *schriften('m_', M_L),
            T('dach_m_tinaco'), T('dach_m_haus'), T('anbau_laterne'), T('anbau_agave')], regeln_mx, ['altputz', 'mauer', 'terrasse']),
        ('lateinamerika_brasil', [
            T('og_br_a'), T('og_br_zu'), T('og_br_guil'), T('og_br_guil_zu'), T('og_br_balkon'),
            T('eg_br_portal'), T('eg_br_tuer'), T('eg_br_tuer_b'), T('eg_br_fenster'), T('eg_br_fenster_b'), T('eg_br_laden'), T('eg_br_laden_b'), T('eg_br_laden_c'), T('eg_br_laden_d'), T('eg_br_laden_e'), T('eg_br_laden_f'), T('eg_br_laden_zu'), T('sims_br'), T('sockel_br'), T('band_br'), T('ecke_br'),
            *[(n, {**g, 'an': [q for q in SCHILD_AN[n] if '_br_' in q]}) for n, g in schriften('br_', B_L)],
            T('anbau_laterne'), T('anbau_toepfe')], regeln_bras, ['altputz', 'mauer', 'dach']),
        ('lateinamerika_minas', [
            T('og_mi_a'), T('og_mi_zu'), T('og_mi_guil'), T('og_mi_guil_zu'), T('og_mi_balkon'),
            T('eg_br_portal', gewicht=.6), T('eg_mi_tuer'), T('eg_mi_tuer_b'), T('eg_mi_fenster'), T('eg_mi_fenster_b'), T('eg_mi_laden_b', gewicht=1.2), T('eg_mi_laden_c'), T('eg_mi_laden_e'), T('eg_mi_laden_zu', gewicht=.8), T('sims_mi', ecke=.09), T('sockel_br'), T('ecke_mi'),
            *[(n, {**g, 'an': [q for q in SCHILD_AN[n] if '_mi_' in q]}) for n, g in schriften('br_', B_L, ('eg_br_laden', 'eg_br_laden_d', 'eg_br_laden_f'))],
            T('anbau_laterne'), T('anbau_toepfe', anteil=.04)], regeln_minas, ['altputz', 'mauer', 'dach']),
    ])


if __name__ == '__main__':   # anden.py holt sich von hier nur die Hilfen
    if not os.path.exists(SCHRIFT) or not PROBE:
        schriftbogen(SCHRIFT)
    for SATZ, (bau, _) in SAETZE.items():   # RAMPE_TEIL: ein Bauplan (neu, alt, mx) oder ein Bildsatz
        if TEIL in (None, '', bau, SATZ):
            v = a[2] if len(a) > 2 else None
            {'neu': neu, 'alt': alt, 'mx': mexbras}[bau](a[1], v[:-4] + '_' + SATZ + '.png' if v else None)
            if PROBE and TEIL == bau:       # in der Probe steht der ganze Bauplan auf einem Bild
                break
