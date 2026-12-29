# Bausatz Mitteleuropa (Deutschland, Österreich, Tschechien, Schweizer Mittelland): Dorf und Kleinstadt mit verputzten Häusern unter steilen Ziegeldächern.
# Fensterfamilien: Dorf (Sprossenfenster mit Klappläden, auch mit Geranienkästen), Fasche (weißes Putzband), Siedlung und Nachkrieg (Kunststofffenster mit Rollladen, Balkon),
# Gründerzeit (Stuckrahmen, gebändertes Erdgeschoss) und Scheune (Bretterwand). Dazu fünf Haustüren mit eigenen Vordächern, zwei Ladenfronten mit neun Geschäften, Gasthof, Garage, Scheunentor.
# Aufruf: blender -b --factory-startup -P mitteleuropa.py -- <Texturensammlung> <Ausgabeordner>
# RAMPE_PROBE=1 rendert die rohen Teile (drittes Argument: Bild; RAMPE_NUR=name,name/name: je Gruppe ein Bild), RAMPE_PROBE=2 druckt nur Flächen und Dreiecke,
# RAMPE_REGELN=1 schreibt nur Regeln und Angaben neu (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden), RAMPE_SCHNELL=1 backt in halber Größe.
# Der erste Teil dieser Datei ist die gemeinsame Werkstatt: alpen.py lädt sie als Modul (Geranien, Läden, Schilder, Zusammensetzen, Backen in einem Zug).
import bpy, contextlib, json, math, os, random, sys, types
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe
from rampe import Bausatz, argumente, bogen, schreibe_glb, lade, schreibe, halb, von_srgb, nach_srgb

K = None                                   # der Bausatz, an dem gerade gebaut wird
PROBE, REGELN = os.environ.get('RAMPE_PROBE'), bool(os.environ.get('RAMPE_REGELN'))
RUSS = (.10, .085, .07)
R = math.radians


def _insel(self):
    """Eigener Platz im UV-Raum je Kasten, je Teil neu gezählt: in Schritten von 500 über alle Teile lösen 32 Bit die Breite eines Stabs nicht mehr auf"""
    self._n = getattr(self, '_n', 0) + 1
    return self._n * 16.


rampe.Bau._insel = _insel


def nimm(k):
    global K
    K = k
    VERBUND.clear()
    return k


# ==================== Schrift ====================
BILD = []


def schriftbogen(pfad, worte):
    """Ein quadratisches Bild mit acht Wörtern untereinander (weiß auf schwarz, jedes Feld 8:1); die Schilder holen sich ihr Feld daraus"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, n = bpy.context.scene, len(worte)
    noto = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'NotoSansHebrew-Regular.woff2'))   # Noto Sans samt lateinischem Alphabet; liegt Blender bei
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i, w in enumerate(worte):
        c = bpy.data.curves.new('t', 'FONT'); c.body = w; c.font = noto; c.size = 1; c.space_character = 1.12; c.materials.append(m)
        o = bpy.data.objects.new('t', c); sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [p[0] for p in o.bound_box], [p[1] for p in o.bound_box]
        s = min(7.3 / max(max(xs) - min(xs), .01), .66 / max(max(ys) - min(ys), .01))
        o.scale = (s, s, s); o.location = (-(min(xs) + max(xs)) / 2 * s, i + .5 - n / 2 - (min(ys) + max(ys)) / 2 * s, 0)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):   # fetter durch versetzte Abzüge: Blenders Umrissversatz reißt B und M auf
            q = o.copy(); q.location = (o.location.x + dx * .017 * s, o.location.y + dy * .017 * s, 0); sc.collection.objects.link(q)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8; cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1024, 1024; sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)


def neuer_bausatz(name, a, boegen, atlas=2048):
    """Schriftbögen rendern (vor dem Bausatz, weil jeder Bogen die Szene leert), dann den Bausatz öffnen"""
    pfade = [os.path.join(os.path.dirname(os.path.abspath(a[1])), '%s_schrift%d.png' % (name, i)) for i in range(len(boegen))]
    for pf, wo in zip(pfade, boegen):
        assert len(wo) == 8
        if not REGELN and not (PROBE and os.path.exists(pf)):
            schriftbogen(pf, wo)
    warenbilder(os.path.join(os.path.dirname(os.path.abspath(a[0])), 'waren_dorf'))                    # neben der Texturensammlung: alle drei Bausätze teilen sich die Bilder
    k = nimm(Bausatz(name, a[0], a[1], atlas=atlas))
    k.quellen['NotoSans'] = {'id': 'NotoSans', 'quelle': 'https://github.com/notofonts/hebrew', 'lizenz': 'SIL OFL 1.1 (liegt Blender bei; nur das gerenderte Schriftbild der Schilder ist im Atlas, die Schrift selbst wird nicht ausgeliefert)'}
    BILD[:] = [] if REGELN else [bpy.data.images.load(pf) for pf in pfade]
    return k


# ==================== Materialien ====================
def wort(k, zeile, u, v):
    """Deckung eines Worts aus dem Schriftbogen; u, v 0..1 im Feld des Worts"""
    t = k.n('ShaderNodeTexImage', extension='CLIP')
    if BILD:
        t.image = BILD[zeile // 8]
    k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(v, zeile % 8), 8), 0.))
    return k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(v, .0, .04), k.spanne(v, 1., .96)))


def schild(name, zeile, x0, y0, w, h, grund, schrift, glanz=.45, achse='x', rand=0.):
    """Schild mit einem Wort. x0, y0, w, h: Feld der Schrift auf dem Teil (8:1); w negativ: das Wort läuft gegen die Achse (rechte Seite eines Auslegers).
    rand: Breite eines Zierstrichs in der Schriftfarbe am Rand des Felds"""
    k = K._neu(name, None, 1.15)
    lauf = k.x if achse == 'x' else k.z
    u, v = k.math('DIVIDE', k.math('SUBTRACT', lauf, x0), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    m = wort(k, zeile, u, v)
    if rand:
        dx = k.math('MULTIPLY', k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', u, .5))), w)
        dy = k.math('MULTIPLY', k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', v, .5))), h)
        d = k.math('MINIMUM', dx, dy)
        m = k.math('MAXIMUM', m, k.mal(k.spanne(d, rand, rand + .002), k.spanne(d, rand * 2, rand * 2 - .002)))
    c = k.mix(m, grund, schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .84, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, glanz, .45, .05, .25, 0, RUSS, .003, 0, None)
    k.fertig(c, r, nrm)


def tafel(name, zeile, cx=0., cy=0., grund=(.012, .045, .30)):
    """Hausnummer: emaillierte Tafel mit weißem Rand und weißer Zahl"""
    k = K._neu(name, None, 3.2)
    x, y = k.math('SUBTRACT', k.x, cx), k.math('SUBTRACT', k.y, cy)
    rand = k.math('MAXIMUM', k.spanne(k.math('ABSOLUTE', x), .066, .071, 0, 1), k.spanne(k.math('ABSOLUTE', y), .056, .061, 0, 1))
    zahl = wort(k, zeile, k.math('DIVIDE', k.plus(x, .52), 1.04), k.math('DIVIDE', k.plus(y, .065), .13))
    k.fertig(k.mix(k.math('MAXIMUM', rand, zahl), grund, (.80, .80, .78)), .3, None)


# ==================== Gestellte Auslagen ====================
# Kleine Kulissen (Werkzeug aus laeden.py), einmal gerendert und dann als Bild hinter das Schaufenster gelegt. Sie liegen neben dem Ausgabeordner in waren/; fehlt eins, wird es neu gemacht.
WAREN, WB, WH = {}, 1.30, 1.86             # Bildfeld in Metern: x -.65 .. .65, y 0 (Brett hinter dem Glas) .. 1.86


def warenbilder(ordner, neu=False):
    import laeden as L
    os.makedirs(ordner, exist_ok=True)
    for art in ('brot', 'buecher', 'gast', 'dosen', 'friseur', 'blumen', 'wurst', 'flaschen', 'sport', 'brillen'):
        pf = os.path.join(ordner, art + '.png'); WAREN[art] = pf
        if REGELN or PROBE or (os.path.exists(pf) and not neu):
            continue
        b = L.Buehne()
        kulisse(b, art, L)
        b.bild(pf, WB, WH, 420, tiefe=3.2, welt=.30, proben=96)


def kulisse(b, art, L):
    if art in ('buecher', 'flaschen', 'blumen'):
        return L.auslage({'buecher': 'buch'}.get(art, art), b)
    z = random.Random(art + '3'); u, wahl = z.uniform, z.choice
    HOLZ, HOLZD, WEISS, STAHL = L.HOLZ, L.HOLZD, (.74, .73, .69), (.42, .43, .44)

    def rohr(pkt, r, farbe, zu=False, **kw):
        """Rundes Rohr durch die Punkte: Brezeln, Seile, Stöcke, Brillenränder"""
        c = bpy.data.curves.new('r', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = not zu
        s = c.splines.new('NURBS'); s.points.add(len(pkt) - 1)
        for p, (x, y, zz) in zip(s.points, pkt):
            p.co = (x, -zz, y, 1)
        s.use_cyclic_u = zu; s.use_endpoint_u = not zu; s.order_u = min(4, len(pkt)); s.resolution_u = 6; c.materials.append(b.mat(farbe, **kw))
        b.sc.collection.objects.link(bpy.data.objects.new('r', c))

    def scheibe(x, y, zz, r, d, farbe, **kw):
        """Runde Scheibe, die zum Betrachter schaut"""
        b.walze(x, y - d / 2, zz, r, d, farbe, dreh=(90, 0, 0), **kw)

    def bahn(stufen, farbe, **kw):
        """Streifen aus Querschnitten [(y, xl, xr, z)], von vorn gesehen"""
        for (y0, a0, e0, z0), (y1, a1, e1, z1) in zip(stufen, stufen[1:]):
            me = bpy.data.meshes.new('b'); me.from_pydata([(a0, -z0, y0), (e0, -z0, y0), (e1, -z1, y1), (a1, -z1, y1)], [], [(0, 1, 2, 3)]); me.materials.append(b.mat(farbe, **kw))
            b.sc.collection.objects.link(bpy.data.objects.new('b', me))

    def schildchen(x, y, zz, w=.07, h=.045):
        b.kasten(x - w / 2, y, zz, x + w / 2, y + h, zz + .003, (.80, .78, .70), streu=.02); b.kasten(x - w * .32, y + h * .55, zz + .003, x + w * .32, y + h * .68, zz + .004, (.06, .06, .06)); b.kasten(x - w * .2, y + h * .22, zz + .003, x + w * .2, y + h * .40, zz + .004, (.45, .05, .04))

    if art == 'brot':
        L.raum(b, (.50, .39, .25), (.40, .78, 1.16), HOLZ)
        KRUSTE = [(.40, .185, .058), (.52, .28, .10), (.27, .115, .040), (.46, .23, .075)]
        for i in range(6):                                                               # runde Bauernbrote mit Mehl und Kreuzschnitt
            x, r = -.60 + i * .24, u(.098, .112); b.kugel(x, 1.16 + r * .62, -.44, r, r * .66, r, wahl(KRUSTE), rau=.8)
            for d in (-1, 1):
                rohr([(x + d * r * .62 * t, 1.16 + r * .62 + r * .66 * max(1 - .385 * t * t - (.55 + .3 * t) ** 2, 0) ** .5 + .001, -.44 + r * (.55 + .3 * t)) for t in (-.8, -.4, 0, .4, .8)], .0065, (.80, .68, .47), rau=.9)
        x = -.62
        for i in range(4):                                                               # lange Laibe mit schrägen Schnitten
            f = wahl(KRUSTE); b.kugel(x + .15, .78 + .062, -.42, .165, .074, .085, f, rau=.75)
            for k in range(5):
                xx = x + .055 + k * .048; q = (1 - ((xx - x - .15) / .165) ** 2) ** .5
                rohr([(xx + d, .842 + .074 * q * (1 - c * c) ** .5, -.42 + .085 * q * c) for d, c in ((-.022, .86), (-.007, .62), (.008, .36), (.022, .10))], .0060, (.78, .60, .34), rau=.9)
            x += .335
        for i in range(5):                                                               # Zöpfe und Kastenbrote
            x = -.56 + i * .28
            if i % 2:
                b.kasten(x - .11, .40, -.52, x + .11, .485, -.36, (.42, .20, .065), rau=.7); b.kugel(x, .482, -.44, .112, .034, .080, (.33, .14, .045), rau=.6)
            else:
                for k in range(6):
                    b.kugel(x - .10 + k * .040, .432 + .010 * (k % 2), -.41 + (.018 if k % 2 else -.018), .036, .040, .050, (.55, .27, .075), rau=.35, dreh=(0, 34 if k % 2 else -34, 0))
                    b.kugel(x - .10 + k * .040, .468, -.41, .006, .003, .004, (.85, .82, .74))
        for xk, sorte in ((-.42, 0), (.44, 1)):                                          # Körbe mit Brötchen
            b.walze(xk, .0, -.10, .175, .115, (.36, .22, .10), oben=1.12, rau=.9)
            for k in range(5):
                rohr([(xk + (.178 + k * .004) * math.cos(w), .012 + k * .024, -.10 + (.178 + k * .004) * math.sin(w)) for w in [R(30 * j) for j in range(12)]], .0085, (.40, .25, .115) if k % 2 else (.30, .175, .075), zu=True, rau=.9)
            for k in range(22):
                w, r = k * 2.4, .145 * (k / 22) ** .5; f = (.58, .33, .125) if not sorte else (.36, .19, .075)
                b.kugel(xk + r * math.cos(w), .155 + .045 * (1 - r / .15), -.10 + r * math.sin(w), .046, .034, .036, f, rau=.6, dreh=(0, u(0, 180), 0))
                rohr([(xk + r * math.cos(w) + d, .155 + .045 * (1 - r / .15) + .0335, -.10 + r * math.sin(w) + d * .3) for d in (-.026, 0, .026)], .0040, (.80, .60, .33), rau=.9)
            schildchen(xk, .0, .10)
        b.walze(.01, .0, -.06, .016, .15, WEISS); b.walze(.01, .15, -.06, .150, .010, WEISS); b.walze(.01, .16, -.06, .125, .085, (.80, .71, .60)); b.walze(.01, .188, -.06, .1262, .014, (.42, .06, .07))
        for k in range(9):
            w = R(40 * k); b.kugel(.01 + .092 * math.cos(w), .256, -.06 + .092 * math.sin(w), .017, .017, .017, (.50, .03, .04), rau=.25)
        rohr([(-.64, 1.40, -.10), (.64, 1.40, -.10)], .010, HOLZD)                       # Brezeln an der Stange
        for x in (-.44, -.15, .16, .45):
            P = [((3.3 - .4 * t * t) * math.sin(t) * .036, (2.5 - .3 * t * t) * math.cos(t) * .036, .010 * math.sin(3 * t)) for t in [-4 + 8 * i / 26 for i in range(27)]]
            oben = max(p[1] for p in P); rohr([(x + a, 1.392 - oben + q, -.075 + c) for a, q, c in P], .0165, (.32, .125, .032), rau=.35)
            for k in range(9):
                p = P[3 + k * 2]; b.kugel(x + p[0], 1.392 - oben + p[1], -.058 + p[2], .0035, .0035, .0035, (.86, .85, .80))
    elif art == 'wurst':
        L.raum(b, (.46, .45, .42), (), (.52, .52, .50))
        for i in range(10):                                                              # weiße Fliesen
            for k in range(13):
                b.kasten(-.80 + i * .162, k * .152, -.62, -.80 + i * .162 + .156, k * .152 + .146, -.612, (.70, .69, .64), rau=.12, streu=.05)
        for y, zz in ((1.36, -.30), (1.70, -.42)):
            rohr([(-.8, y, zz), (.8, y, zz)], .012, STAHL, rau=.2)
        x, i = -.60, 0
        while x < .62:
            s = i % 5; faden = lambda l, zz=-.30: rohr([(x, 1.36, zz), (x, 1.36 - l, zz)], .0025, (.70, .62, .46))
            if s in (0, 3):                                                              # Salami
                l = u(.15, .19); faden(.05); f = wahl([(.34, .085, .052), (.24, .050, .034), (.55, .44, .36)]); b.kugel(x, 1.31 - l, -.30, .036, l, .036, f, rau=.55); rohr([(x, 1.31 - 2 * l * t, -.30 + .037 * (1 - (2 * t - 1) ** 2) ** .5) for t in (.03, .2, .5, .8, .97)], .0022, (.74, .66, .50)); x += .105
            elif s == 1:                                                                 # Schinken
                faden(.05); b.kugel(x + .035, 1.12, -.30, .095, .165, .080, (.27, .085, .040), rau=.5); b.kugel(x + .035, 1.255, -.30, .040, .070, .040, (.42, .24, .13), rau=.6); b.kugel(x + .045, 1.02, -.262, .062, .058, .050, (.42, .12, .075), rau=.45); x += .20
            elif s == 2:                                                                 # Bratwurstkette
                for k in range(4):
                    b.kugel(x + (.014 if k % 2 else -.014), 1.30 - k * .112, -.29, .021, .060, .021, (.58, .30, .20), rau=.4, dreh=(0, 0, 14 if k % 2 else -14))
                x += .095
            else:                                                                        # Fleischwurst im Ring
                rohr([(x + .062 * math.cos(w), 1.265 + .085 * math.sin(w), -.29) for w in [R(110 + 34 * j) for j in range(10)]], .021, (.50, .135, .075), rau=.35); x += .175
            i += 1
        b.kasten(-.8, 0, -.36, .8, .40, -.10, (.60, .60, .57), streu=.01); b.kasten(-.8, .40, -.42, .8, .425, -.02, (.55, .55, .54), rau=.2)       # Theke mit Schalen
        for i in range(4):
            x = -.48 + i * .32; b.kasten(x - .145, .425, -.30, x + .145, .440, -.04, (.78, .78, .75), rau=.2, streu=0)
            if i == 0:
                for k in range(9):
                    b.kugel(x - .10 + (k % 5) * .050, .462 + (k // 5) * .030, -.10 - (k // 5) * .05, .024, .022, .085, (.62, .36, .25), rau=.35)
            elif i == 1:
                for k in range(7):
                    b.kugel(x - .095 + k * .032, .478, -.13, .013, .046, .070, (.46, .060, .050), rau=.35, dreh=(0, 0, -24)); b.kugel(x - .088 + k * .032, .510, -.12, .010, .014, .062, (.80, .68, .58), rau=.4, dreh=(0, 0, -24))
            elif i == 2:
                for k in range(16):
                    b.kugel(x + u(-.09, .09), .455 + u(0, .04), -.15 + u(-.06, .06), .030, .018, .030, (.50, .085, .065), rau=.4)
            else:
                b.kugel(x, .490, -.16, .115, .062, .075, (.50, .22, .12), rau=.4)
                for k in range(5):
                    rohr([(x - .08 + k * .04, .448 + .10 * math.sin(R(a)), -.16 + .082 * math.cos(R(a))) for a in (-10, 30, 60, 100)], .003, (.78, .72, .58))
            for k in range(12):                                                          # Petersilie zwischen den Schalen
                b.kugel(x + .16 + u(-.012, .012), .445 + u(0, .025), -.05 - k * .020, .017, .013, .015, (.07, .20, .045))
            schildchen(x, .428, -.036)
        for i in range(9):                                                               # davor Senfgläser und Dosenwurst
            x = -.58 + i * .145; b.walze(x, 0, -.02, .040, .085, wahl([(.62, .42, .07), (.50, .10, .06), (.66, .60, .46)]), rau=.2); b.walze(x, .085, -.02, .042, .016, (.55, .47, .22), rau=.25); b.walze(x, .022, -.02, .0408, .042, (.80, .76, .66))
    elif art == 'friseur':
        L.raum(b, (.62, .58, .50), (), (.42, .29, .17))
        b.kasten(-.80, .0, -.62, .80, .80, -.60, (.30, .33, .31), streu=.02); b.kasten(-.80, .78, -.62, .80, .82, -.36, (.40, .24, .12), rau=.35)
        for x in (-.33, .33):
            scheibe(x, 1.22, -.605, .245, .020, (1., .90, .70), licht=1.6); scheibe(x, 1.22, -.590, .222, .020, (.36, .41, .43), rau=.04, streu=.0)
            b.vieleck([(x - .16, 1.10), (x - .10, 1.07), (x + .11, 1.35), (x + .05, 1.38)], -.578, (.52, .57, .59)); b.vieleck([(x - .05, 1.04), (x - .03, 1.03), (x + .15, 1.28), (x + .13, 1.30)], -.578, (.47, .52, .54))
            LED, CH = (.045, .032, .028), (.50, .51, .52)                               # Stuhl: Fuß, Säule, Sitz, Lehne, Kopfstütze
            b.walze(x, 0, -.12, .17, .022, CH, rau=.12); b.walze(x, .02, -.12, .026, .22, CH, rau=.12); b.kugel(x, .30, -.10, .165, .060, .155, LED, rau=.3)
            b.kugel(x, .56, -.215, .155, .215, .050, LED, rau=.3); b.kugel(x, .815, -.215, .075, .048, .036, LED, rau=.3)
            for s in (-1, 1):
                rohr([(x + s * .17, .30, -.20), (x + s * .19, .44, -.20), (x + s * .19, .46, .0)], .015, CH, rau=.15); b.kugel(x + s * .19, .472, -.07, .025, .016, .095, LED, rau=.3)
        x = -.58
        while x < .6:
            h = u(.09, .18); f = wahl([(.75, .72, .66), (.10, .20, .21), (.55, .30, .10), (.06, .06, .06), (.60, .22, .24)]); r = u(.020, .028); b.walze(x, .82, -.46 + u(-.04, .04), r, h, f, rau=.2); b.walze(x, .82 + h, -.46, r * .5, .030, (.08, .08, .08)); x += u(.075, .15)
        for x, h in ((-.58, .30), (-.50, .22), (.02, .26), (.58, .32), (.50, .20)):       # vorn Flaschen und ein Topf
            b.walze(x, 0, .02, .034, h, wahl([(.72, .69, .62), (.08, .09, .10), (.50, .33, .16)]), rau=.2); b.walze(x, h, .02, .016, .045, (.10, .10, .10)); b.walze(x, h * .3, .02, .0348, h * .35, (.80, .77, .68))
        b.walze(-.02 - .10, 0, .0, .058, .11, (.60, .55, .46), oben=1.15)
        for k in range(34):
            w, r = u(0, 6.28), u(.02, .10); b.kugel(-.12 + r * math.cos(w), .13 + u(0, .20), r * math.sin(w), .034, .010, .016, (.055, .16, .040), dreh=(u(-40, 40), u(0, 180), u(-60, 60)))
    elif art == 'dosen':                                                                 # Apotheke: weiße Regale, Schachteln, Braunglas, vorn alte Porzellangefäße und ein Mörser
        L.raum(b, (.70, .70, .66), (.36, .70, 1.04, 1.38), (.72, .71, .66))
        BUNT = [(.05, .16, .38), (.50, .045, .040), (.06, .27, .13), (.62, .34, .05), (.05, .28, .34), (.32, .08, .28)]
        for y in (.36, .70, 1.04, 1.38):
            x = -.66
            while x < .62:
                f, n = wahl(BUNT), z.randint(2, 4)
                if u(0, 1) < .62:                                                        # eine Sorte steht immer mehrfach da
                    w, h = u(.050, .095), u(.095, .20)
                    for k in range(n):
                        b.kasten(x, y, -.46, x + w, y + h, -.36, (.80, .80, .76), streu=.03); b.kasten(x, y + h * .58, -.36, x + w, y + h * .84, -.358, f, streu=.02); b.kasten(x + w * .12, y + h * .30, -.36, x + w * .74, y + h * .36, -.358, (.12, .13, .15)); b.kasten(x + w * .12, y + h * .16, -.36, x + w * .55, y + h * .20, -.358, (.45, .46, .47)); x += w + .004
                else:
                    r, h = u(.026, .036), u(.09, .14)
                    for k in range(n):
                        b.walze(x + r, y, -.42, r, h, (.20, .075, .014), rau=.12); b.walze(x + r, y + h, -.42, r * .62, .034, (.78, .77, .73)); b.walze(x + r, y + h * .20, -.42, r * 1.02, h * .52, (.80, .79, .73)); b.kasten(x + r * .5, y + h * .50, -.42 + r * 1.02, x + r * 1.5, y + h * .62, -.42 + r * 1.03, f); x += 2 * r + .008
                x += u(.012, .05)
        for x, r, h in ((-.52, .062, .17), (-.36, .062, .17), (.40, .062, .17), (.55, .055, .14)):
            b.walze(x, 0, -.06, r, h, (.80, .79, .74), rau=.15, streu=.0); b.kugel(x, h, -.06, r * 1.02, r * .42, r * 1.02, (.80, .79, .74), rau=.15, streu=0.); b.kugel(x, h + r * .52, -.06, r * .22, r * .22, r * .22, (.62, .46, .16), rau=.25)
            for yy, d in ((.04, .004), (h - .03, .004)):
                b.walze(x, yy, -.06, r * 1.015, d, (.08, .14, .34))
            b.kugel(x, h * .5, -.06 + r * .82, r * .70, r * .52, r * .24, (.72, .62, .34), streu=0.); b.kasten(x - r * .42, h * .5 - .006, -.06 + r * 1.055, x + r * .42, h * .5 + .006, -.06 + r * 1.06, (.10, .07, .05))
        b.walze(0, 0, -.05, .050, .030, (.60, .45, .17), oben=.7, rau=.25); b.walze(0, .030, -.05, .052, .110, (.60, .45, .17), oben=1.5, rau=.25); b.walze(0, .137, -.05, .083, .012, (.66, .50, .20), oben=1.02, rau=.2)
        rohr([(.0, .10, -.05), (.10, .27, -.02)], .014, (.66, .50, .20), rau=.25); b.kugel(.105, .28, -.018, .022, .022, .022, (.66, .50, .20), rau=.25)
        for i in range(4):                                                               # Kräutertees
            x = -.21 + i * .038 + (.26 if i > 1 else 0); b.kasten(x - .017, 0, -.10, x + .017, .16, -.02, wahl([(.42, .50, .24), (.62, .50, .22), (.60, .30, .22)]))
    elif art == 'sport':
        L.raum(b, (.44, .33, .21), (1.56,), HOLZ)
        for i in range(9):                                                               # Bretterwand
            b.kasten(-.80 + i * .18, 0, -.62, -.80 + i * .18 + .172, 1.9, -.606, (.46, .335, .205), rau=.7, streu=.10)
        SKI = [((.72, .72, .68), (.52, .05, .035)), ((.045, .13, .34), (.76, .74, .66)), ((.56, .055, .040), (.05, .05, .055)), ((.06, .065, .075), (.80, .52, .06)), ((.05, .30, .26), (.78, .76, .70))]
        for i, (f, g) in enumerate(SKI):                                                 # fünf Paar Ski an der Wand, tailliert, Schaufel oben
            for s in (-1, 1):
                x, l = -.53 + i * .152 + s * .034, 1.42 + .05 * (i % 3); br = lambda t: .029 - .0085 * math.sin(math.pi * min(t / .88, 1.)) + .005 * t
                P = [(t * l, x - br(t), x + br(t), -.50 + .03 * (1 - t)) for t in (0, .12, .25, .38, .50, .62, .74, .84, .92)]
                P += [(l * (.92 + .08 * q), x - br(.92) * (1 - q ** 2.6) ** .5, x + br(.92) * (1 - q ** 2.6) ** .5, -.50 + .055 * q * q) for q in (.35, .6, .8, .93, 1.)]
                bahn(P[:3], g, rau=.15); bahn(P[2:7], f, rau=.15); bahn(P[6:8], g, rau=.15); bahn(P[7:], f, rau=.15)
                y = l * .40; b.kasten(x - .024, y, -.485, x + .024, y + .055, -.440, (.06, .06, .065), rau=.4); b.kasten(x - .022, y + .20, -.485, x + .022, y + .255, -.445, (.06, .06, .065), rau=.4); b.kasten(x - .012, y + .055, -.485, x + .012, y + .20, -.474, (.40, .41, .42), rau=.3)
        def jacke(x, f, g):                                                              # Daunenjacke auf der Büste, Mütze oder Helm darüber
            zz = -.24
            b.walze(x, 0, zz, .12, .02, STAHL, rau=.2); b.walze(x, .02, zz, .014, .50, STAHL, rau=.2)
            for k in range(9):
                y = .52 + k * .060; rx = (.172, .176, .172, .168, .168, .174, .182, .180, .150)[k]; b.kugel(x, y, zz, rx, .070, .112, g if k in (5, 6) else f, rau=.45, streu=.03)
            b.walze(x, 1.02, zz, .072, .075, f, oben=1.1, rau=.45)
            for s in (-1, 1):
                for k in range(8):
                    t = k / 7; b.kugel(x + s * (.180 + .045 * t), .985 - .43 * t, zz + .03 * t, .056 - .010 * t, .062, .060 - .010 * t, g if k == 1 else f, rau=.45, streu=.04)
                b.kugel(x + s * .228, .505, zz + .035, .036, .050, .038, (.05, .05, .055), rau=.6)
            rohr([(x, .50, zz + .114), (x, .70, zz + .117), (x, .90, zz + .118), (x, 1.07, zz + .082)], .0055, (.74, .74, .72), rau=.3)
            b.walze(x, 1.08, zz, .040, .07, (.62, .55, .46)); b.kugel(x, 1.235, zz, .090, .115, .100, (.62, .55, .46), rau=.5, streu=0.)
            b.kugel(x, 1.285, zz - .008, .108, .095, .118, g, rau=.2, streu=0.)                                    # Helm und Skibrille
            b.kugel(x, 1.238, zz + .060, .101, .038, .064, (.05, .05, .055), rau=.4, streu=0.); b.kugel(x, 1.238, zz + .068, .088, .028, .063, (.42, .15, .03), rau=.05, streu=0.)
        jacke(.42, (.56, .055, .040), (.76, .75, .71))
        for i, (x, f) in enumerate(((-.50, (.30, .16, .065)), (-.24, (.14, .15, .15)), (.02, (.36, .22, .10)))):    # Bergschuhe
            for s in (-.045, .045):
                xx = x + s; b.kasten(xx - .036, 0, -.17, xx + .036, .024, .07, (.045, .042, .040)); b.kugel(xx, .052, .010, .036, .036, .062, f, rau=.7); b.kasten(xx - .031, .022, -.15, xx + .031, .080, .0, f, rau=.7); b.walze(xx, .07, -.105, .037, .105, f, oben=1.08, rau=.7); b.walze(xx, .168, -.105, .041, .016, (.05, .05, .05))
                for k in range(4):
                    rohr([(xx - .022, .072 + k * .026, .012 - k * .024), (xx + .022, .078 + k * .026, .012 - k * .024)], .0032, (.62, .10, .05))
        for x, f, g in ((-.42, (.05, .15, .32), (.74, .42, .06)), (.12, (.10, .24, .11), (.08, .08, .085))):              # Rucksäcke
            zz = -.33; b.kugel(x, .235, zz, .125, .225, .085, f, rau=.8); b.kugel(x, .165, zz + .062, .095, .105, .046, f, rau=.8, streu=.25); b.kugel(x, .415, zz + .010, .118, .060, .088, g, rau=.8)
            for s in (-1, 1):
                rohr([(x + s * .055, .43, zz + .092), (x + s * .058, .30, zz + .106), (x + s * .060, .14, zz + .108), (x + s * .058, .06, zz + .070)], .0075, g, rau=.8)
        for i in range(5):                                                               # oben Helme und Mützen
            x = -.56 + i * .27; b.kugel(x, 1.64, -.42, .092, .085, .105, wahl([(.74, .74, .71), (.05, .14, .34), (.55, .06, .04), (.06, .065, .07)]), rau=.2); b.kugel(x, 1.64, -.345, .080, .026, .036, (.06, .06, .065), rau=.1)
        for k in range(5):                                                               # Kletterseil am Haken
            rohr([(.16 + (.070 + .006 * math.sin(k * 2.1)) * math.cos(w), 1.10 + (.125 + .008 * math.cos(k * 1.7)) * math.sin(w), -.585 + k * .010) for w in [R(30 * j) for j in range(12)]], .0065, (.66, .26, .04) if k % 2 else (.10, .28, .36), zu=True, rau=.8)
    elif art == 'brillen':                                                               # Optiker und Foto: Brillen auf Leuchtborden, unten Kameras
        L.raum(b, (.62, .59, .53), (.52, .84, 1.16, 1.48), (.60, .47, .32))
        for j, y in enumerate((.52, .84, 1.16, 1.48)):
            b.kasten(-.80, y - .006, -.30, .80, y, -.275, (1., .93, .80), licht=2.2)
            for i in range(5):
                x = -.52 + i * .26 + (.03 if j % 2 else -.03); f = wahl([(.04, .035, .03), (.26, .11, .035), (.40, .05, .045), (.05, .10, .22), (.58, .43, .16)]); yy, zz, r = y + .105, -.36, .038 if (i + j) % 3 else .033
                b.walze(x, y, zz - .03, .030, .012, (.76, .74, .68)); b.walze(x, y + .01, zz - .03, .006, .085, (.76, .74, .68))
                for s in (-1, 1):
                    rohr([(x + s * .050 + r * 1.12 * math.cos(w), yy + r * .92 * math.sin(w), zz) for w in [R(36 * k) for k in range(10)]], .0062, f, zu=True, rau=.2); scheibe(x + s * .050, yy, zz - .003, r * .95, .003, (.46, .52, .54), rau=.04, streu=0.)
                    rohr([(x + s * .092, yy + .010, zz), (x + s * .100, yy + .012, zz - .03), (x + s * .100, yy + .008, zz - .13)], .0045, f, rau=.2)
                rohr([(x - .012, yy + .012, zz), (x, yy + .018, zz + .004), (x + .012, yy + .012, zz)], .0050, f, rau=.2)
        for x, w in ((-.46, .15), (.45, .16)):                                           # Kameras
            b.kasten(x - w / 2, .0, -.12, x + w / 2, .105, -.03, (.045, .045, .048), rau=.45); b.kasten(x - w * .18, .105, -.11, x + w * .18, .135, -.04, (.045, .045, .048), rau=.45); b.kasten(x - w / 2, .084, -.031, x + w / 2, .105, -.028, (.52, .53, .53), rau=.25)
            for r, d in ((.040, .03), (.036, .06), (.032, .075)):
                scheibe(x, .052, -.03 + d / 2, r, d, (.05, .05, .054), rau=.3)
            scheibe(x, .052, .047, .024, .004, (.10, .09, .20), rau=.04)
        for x, ww, hh, himmel, land in ((-.12, .24, .32, (.30, .46, .62), (.10, .22, .07)), (.16, .22, .28, (.66, .46, .26), (.10, .085, .09))):   # gerahmte Bilder: Berge
            zz = -.16; b.kasten(x - ww / 2, 0, zz - .02, x + ww / 2, hh, zz, HOLZD); b.kasten(x - ww / 2 + .014, .014, zz, x + ww / 2 - .014, hh - .014, zz + .002, (.80, .79, .74), streu=0.); b.kasten(x - ww / 2 + .034, .036, zz + .002, x + ww / 2 - .034, hh - .036, zz + .003, himmel, streu=0.)
            a, e, g = x - ww / 2 + .034, x + ww / 2 - .034, .036
            b.vieleck([(a, g), (e, g), (e, hh * .46), (x + ww * .16, hh * .62), (x + .01, hh * .44), (x - ww * .14, hh * .72), (a, hh * .42)], zz + .004, (.30, .32, .37)); b.vieleck([(x - ww * .22, hh * .61), (x - ww * .14, hh * .72), (x - ww * .06, hh * .60), (x - ww * .13, hh * .63)][::-1], zz + .005, (.80, .82, .84))
            b.vieleck([(a, g), (e, g), (e, hh * .30), (x, hh * .36), (a, hh * .26)], zz + .006, land)
    else:                                                                                # Gaststube: getäfelte Wand, gedeckter Tisch mit Lampe darüber, unten die Halbgardine
        L.raum(b, (.50, .37, .21), (), HOLZD, tief=-1.35)
        for i in range(14):
            b.kasten(-1.15 + i * .165, -.1, -1.35, -1.15 + i * .165 + .158, .62, -1.33, (.20, .105, .048), rau=.4)
        b.kasten(-1.2, .62, -1.35, 1.2, .66, -1.30, (.24, .13, .06), rau=.35)
        for x, y, ww, hh in ((-.66, .84, .34, .26), (-.18, .92, .22, .30), (.62, .86, .38, .28)):       # Bilder an der Wand
            b.kasten(x - ww / 2, y, -1.33, x + ww / 2, y + hh, -1.31, (.14, .07, .03)); b.kasten(x - ww / 2 + .025, y + .025, -1.31, x + ww / 2 - .025, y + hh - .025, -1.308, (.46, .52, .54), streu=.2); b.vieleck([(x - ww / 2 + .025, y + .025), (x + ww / 2 - .025, y + .025), (x + ww / 2 - .025, y + hh * .40), (x + ww * .10, y + hh * .66), (x - ww * .12, y + hh * .42), (x - ww / 2 + .025, y + hh * .55)], -1.306, (.13, .19, .08))
        b.walze(0, .34, -.52, .44, .012, (.78, .75, .66), rau=.8); b.walze(0, .10, -.52, .445, .25, (.74, .70, .60), rau=.9, oben=.985)                         # Tischtuch
        for s in (-1, 1):                                                                # Stühle, Gläser, Teller
            for k in range(4):
                rohr([(s * .60 + (k - 1.5) * .055, .10, -.86), (s * .60 + (k - 1.5) * .062, .74, -.90)], .011, (.22, .11, .045), rau=.4)
            rohr([(s * .60 - .13, .74, -.90), (s * .60, .775, -.905), (s * .60 + .13, .74, -.90)], .020, (.22, .11, .045), rau=.4)
            x = s * .24; b.walze(x, .352, -.34, .110, .008, (.80, .79, .75), rau=.15); b.walze(x, .360, -.34, .070, .004, (.74, .73, .69), rau=.15)
            x = s * .13; b.walze(x, .352, -.56, .032, .004, (.60, .64, .66), rau=.05); b.walze(x, .356, -.56, .004, .075, (.60, .64, .66), rau=.05); b.kugel(x, .475, -.56, .036, .050, .036, (.30, .030, .040) if s < 0 else (.66, .56, .24), rau=.05)
        b.walze(0, .352, -.48, .034, .085, (.70, .68, .62), oben=.8, rau=.2)
        for k in range(16):
            w, r = u(0, 6.28), u(0, .060); b.kugel(r * math.cos(w), .47 + u(0, .07), -.48 + r * math.sin(w), .017, .015, .017, wahl([(.66, .07, .08), (.80, .76, .66), (.74, .46, .08)]))
        for k in range(12):
            w, r = u(0, 6.28), u(.02, .07); b.kugel(r * math.cos(w), .455 + u(-.01, .05), -.48 + r * math.sin(w), .024, .007, .012, (.06, .17, .04), dreh=(u(-40, 40), u(0, 180), u(-50, 50)))
        b.walze(0, 1.16, -.50, .165, .13, (.10, .17, .10), oben=.38, rau=.3); b.walze(0, 1.158, -.50, .160, .004, (1., .84, .56), licht=5.); b.walze(0, 1.29, -.50, .005, .6, (.05, .05, .05))
        b.licht(0, 1.12, -.50, .25, 7, nach=(0, .3, -.5))
        for x in (-.88, .88):                                                            # Wandleuchten hinten
            b.kugel(x, 1.12, -1.22, .055, .065, .055, (1., .80, .50), licht=3.)
        N = 90; falte = lambda i: .055 + .017 * math.sin(i * 1.22) + .006 * math.sin(i * .37 + 1)                                                               # Halbgardine an der Messingstange
        me = bpy.data.meshes.new('g'); vs = []
        for y in (0., .285):
            vs += [(-.80 + 1.6 * i / N, -falte(i), y) for i in range(N + 1)]
        me.from_pydata(vs, [], [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)]); me.materials.append(b.mat((.74, .71, .62), rau=.95))
        for p in me.polygons:
            p.use_smooth = True
        b.sc.collection.objects.link(bpy.data.objects.new('g', me))
        rohr([(-.8, .292, .055), (.8, .292, .055)], .008, (.62, .46, .16), rau=.25)
        for i in range(20):
            rohr([(-.76 + i * .08 + .011 * math.cos(w), .292 + .011 * math.sin(w), .055) for w in [R(60 * k) for k in range(6)]], .0022, (.62, .46, .16), zu=True, rau=.3)


def auslage(name, art, feld=(-1., .50, .22, 1.94), glas=None, dichte=.75, hell=.70):
    """Schaufenster: das Glas spiegelt nur halb, dahinter die gestellte Ware. feld: die Fläche (x0, y0, x1, y1) in dem Teil, das dieses Material trägt; glas: wirkliche Breite und Höhe der Scheibe,
    wenn feld ein Platz auf dem Musterblatt ist. Das Bild wird nicht verzerrt: es beginnt unten auf dem Brett und ist mittig beschnitten"""
    k = K._neu(name, None, dichte)
    x0, y0, x1, y1 = feld
    w, h = glas or (x1 - x0, y1 - y0)
    m = max(1., w / WB, h / WH)
    u = k.spanne(k.x, x0, x1, .5 - w / WB / m / 2, .5 + w / WB / m / 2)
    v = k.spanne(k.y, y0, y1, 0., h / WH / m)
    if not os.path.exists(WAREN[art]):      # nur Regeln oder rohe Teile: ohne Bild
        return k.fertig((.20, .15, .10), .08, None, glas=.45)
    t = k.n('ShaderNodeTexImage', extension='EXTEND'); t.image = bpy.data.images.load(WAREN[art], check_existing=True); k.setze(t.inputs[0], k.vek(u, v, 0.))
    k.fertig(k.farbmal(t.outputs[0], (hell, hell, hell)), .08, None, glas=.45)


def brettwand(name, tex, breite, teilung=.14, farbe=(1, 1, 1), tint=None, hell=None, tuer=False, dichte=.8, schmutz=.5):
    """Stehende Bretter mit Deckfugen aus einem Holzfoto. tuer: dazu dunkle Fuge in der Mitte für zwei Flügel"""
    k = K._neu(name, tint, dichte)
    c = k.bild(K._tex(tex, 'color'), breite)
    if hell:
        c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
    c = k.farbmal(c, farbe)
    r = k.grau(k.bild(K._tex(tex, 'rough'), breite, True)) if K._tex(tex, 'rough') else .8
    dj = k.mal(k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, teilung)), .5))), teilung)
    fuge = k.spanne(dj, .002, .006, 1, 0)
    if tuer:
        fuge = k.math('MAXIMUM', fuge, k.spanne(k.math('ABSOLUTE', k.x), .006, .010, 1, 0))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D')
    k.setze(w.inputs['W'], k.math('FLOOR', k.math('DIVIDE', k.x, teilung)))
    c = k.farbmal(c, k.vek(*[k.spanne(w.outputs['Value'], 0, 1, .82, 1.12)] * 3))                                 # jedes Brett etwas anders
    c = k.farbmal(c, k.vek(*[k.spanne(fuge, 0, 1, 1., .28)] * 3))
    c, r, nrm = K._altern(k, c, r, schmutz, .1, .3, 0, RUSS, .004, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), 1., .01, nrm))


def fuellung(name, felder, tint='akzent', hell=.62, tex='PaintedWood009C', breite=1.1, farbe=(1, 1, 1), glanz=.4, dichte=.8):
    """Türblatt mit erhabenen Feldern [(x0, y0, x1, y1), ...]: die Felder sind gerechnet, das Blatt bleibt eine Fläche"""
    k = K._neu(name, tint, dichte)
    c = k.farbmal(k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(hell / max(x, .02)) for x in K._mittel(tex))), farbe)
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.045, -.012, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .005)), .0, .012, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .42)] * 3))
    c, r, nrm = K._altern(k, c, glanz, .45, .06, .15, 0, RUSS, .003, .25, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .012), k.mal(rille, -.008)), 1., 1., nrm))


def bluete(name, hell, tief, dichte=1.5):
    """Geraniendolde: viele kleine Einzelblüten, dazwischen dunkle Lücken"""
    k = K._neu(name, None, dichte)
    v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 62.
    k.setze(v.inputs['Vector'], k.ort)
    c = k.mix(k.spanne(k.grau(v.outputs['Color']), .25, .75), tief, hell)
    c = k.mix(k.spanne(v.outputs['Distance'], .48, .80), c, tuple(x * .30 for x in tief))
    k.fertig(c, .62, k.relief(k.math('SUBTRACT', 1., v.outputs['Distance']), .8, .006))


def pflanzenstoffe():
    """Laub, Blüten, Holzkasten, Erde: die Stoffe der Geranienkästen"""
    k = K._neu('laub', None, 1.5)           # einzelne Blätter: jedes in einem anderen Grün
    c = k.mix(k.spanne(k.rauschen(17, 1, versatz=3.7), .35, .65), (.035, .115, .020), (.105, .235, .045))
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(70, 2, versatz=1.7), .2, .8, .72, 1.18)] * 3))
    k.fertig(c, .80, None)                  # matt: glänzende Blätter spiegeln den Himmel und werden grau
    k = K._neu('laub_d', None, .8)          # dunkler Kern des Busches: Blatt an Blatt, dazwischen fast schwarz
    v = k.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 27.
    k.setze(v.inputs['Vector'], k.ort)
    ton = k.grau(v.outputs['Color'])
    c = k.mix(k.spanne(ton, .32, .75), (.010, .036, .008), (.085, .205, .040))
    c = k.farbmal(c, k.vek(*[k.spanne(ton, .30, .38, .22, 1.)] * 3))                                                       # jedes vierte Feld eine Lücke
    k.fertig(k.mix(k.spanne(v.outputs['Distance'], .50, .85), c, (.008, .020, .006)), .85, k.relief(k.math('SUBTRACT', 1., v.outputs['Distance']), 1., .02))
    bluete('bl_rot', (.74, .030, .020), (.40, .010, .012))
    bluete('bl_rosa', (.80, .20, .33), (.52, .060, .16))
    bluete('bl_weiss', (.84, .80, .74), (.55, .46, .42))
    K.foto('kasten', 'weathered_planks', 1.3, farbe=(1.10, .78, .52), schmutz=.6, var=.14, streifen=.3, relief=.8, kante=.004, dichte=.7)
    K.farbton('erde', (.035, .022, .014), rau=.95, schmutz=.2, var=.3, dichte=.3)


# ==================== Formen ====================
def RE(b, x0, y0, x1, y1, z, mat):
    """Rechteck in der Ebene z, schaut nach vorn"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


@contextlib.contextmanager
def nah(b):
    """Was in diesem Block gebaut wird, fehlt im flachen Bild der Fernstufe: schräg Vorstehendes (Vordach, Streben, Wangen) würde dort zu einem Fleck plattgedrückt"""
    n = len(b.f)
    yield
    b.nah = getattr(b, 'nah', set()) | set(range(n, len(b.f)))


def stange(b, p, q, d, mat, n=4):
    """Stab zwischen zwei beliebigen Punkten, Mantel in einem Stück abgewickelt"""
    p, q = np.array(p, float), np.array(q, float)
    L = float(np.linalg.norm(q - p)); ax = (q - p) / L
    h = np.cross(ax, (0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); g = np.cross(ax, h)
    ring = [(math.cos(2 * math.pi * (i + .5) / n) * h + math.sin(2 * math.pi * (i + .5) / n) * g) * d / 2 / math.cos(math.pi / n) for i in range(n)]
    o, w = b._insel(), d * math.tan(math.pi / n)
    for i in range(n):
        j = (i + 1) % n
        b.viereck(tuple(p + ring[i]), tuple(p + ring[j]), tuple(q + ring[j]), tuple(q + ring[i]), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, L), (o + i * w, L)])


def balken_schraeg(b, p, q, d, mat, u=(1, 0, 0), enden=True):
    """Kantholz von p nach q mit Querschnitt d x d, eine Querachse ist u"""
    p, q, u = np.array(p, float), np.array(q, float), np.array(u, float)
    ax = (q - p) / np.linalg.norm(q - p); w = np.cross(ax, u); w /= np.linalg.norm(w)
    e = [(-u - w) * d / 2, (u - w) * d / 2, (u + w) * d / 2, (-u + w) * d / 2]
    L, o = float(np.linalg.norm(q - p)), b._insel()
    for i in range(4):
        j = (i + 1) % 4
        b.viereck(tuple(p + e[i]), tuple(p + e[j]), tuple(q + e[j]), tuple(q + e[i]), mat, [(o + i * d, 0), (o + (i + 1) * d, 0), (o + (i + 1) * d, L), (o + i * d, L)])
    if enden:
        b.flaeche([tuple(q + x) for x in e], mat); b.flaeche([tuple(p + x) for x in reversed(e)], mat)


def scheibe3(b, pkt, mat, beide=False, um=None):
    b.flaeche(pkt, mat)
    if beide:
        b.flaeche(pkt[::-1], um or mat)


def geranien(b, x0, x1, y, z0, saat, blueten=('bl_rot',), tiefe=.17, hoch=.20, haengt=.31, kasten=True, blatt=104, dolden=34):
    """Holzkasten auf Eisenhaltern mit Geranien. y = Oberkante des Kastens, z0 = seine Rückseite. Ein unruhiger dunkler Kern, darauf einzelne Blätter in alle Richtungen,
    darüber und vorn herab die Blütendolden. blatt, dolden: Stück je Meter"""
    rnd = random.Random(saat)
    zf, L = z0 + tiefe, x1 - x0
    if kasten:
        b.quader(x0, y - .17, z0, x1, y - .02, zf, 'kasten', ohne='ho')
        b.quader(x0 - .012, y - .035, z0, x1 + .012, y, zf + .013, 'kasten', ohne='ho')                                   # Randleiste
        b.viereck((x0, y - .025, zf), (x1, y - .025, zf), (x1, y - .025, z0), (x0, y - .025, z0), 'erde')
        with nah(b):
            for x in (x0 + min(.16, L * .2), x1 - min(.16, L * .2)):                                                    # Winkeleisen unter dem Kasten
                b.quader(x - .013, y - .182, 0, x + .013, y - .171, zf + .007, 'eisen', ohne='h')
                b.quader(x - .013, y - .182, zf, x + .013, y - .075, zf + .007, 'eisen', ohne='hu')
    m = max(3, round(L / .12))
    ringe = []
    for i in range(m + 1):
        t = i / m
        ende = min(1., .55 + 5 * min(t, 1 - t))                                                                           # an den Enden schmaler
        j = lambda s: 1 + rnd.uniform(-s, s)
        ha, ho, vo = haengt * rnd.uniform(.12, .62) * ende, hoch * .80 * j(.45) * ende, .060 * j(.5) * ende
        p = [(zf + .020, y - ha), (zf + .030 + vo * .55, y - ha * .62), (zf + .012 + vo, y - .015), (zf + vo * .72, y + ho * .62), (z0 + tiefe * .52, y + ho * .92), (z0 + tiefe * .10, y + ho * .60), (z0 + .02, y - .02)]
        ringe.append((x0 + .02 + (L - .04) * t, p))
    P = lambda x, q: (x, q[1], q[0])
    for (xa, pa), (xb, pb) in zip(ringe, ringe[1:]):
        for i in range(len(pa) - 1):
            b.viereck(P(xa, pa[i]), P(xb, pb[i]), P(xb, pb[i + 1]), P(xa, pa[i + 1]), 'laub_d')
    b.flaeche([P(ringe[0][0], q) for q in reversed(ringe[0][1])], 'laub_d'); b.flaeche([P(ringe[-1][0], q) for q in ringe[-1][1]], 'laub_d')

    def stelle(t, s):
        """Punkt und Außenrichtung auf dem Kern: t entlang des Kastens 0..1, s um den Querschnitt 0 (vorn unten) .. 6 (hinten)"""
        i, f = min(m - 1, int(t * m)), t * m - min(m - 1, int(t * m))
        q, g = min(5, int(s)), s - min(5, int(s))
        ec = lambda r, n: np.array((ringe[r][0], ringe[r][1][n][1], ringe[r][1][n][0]))
        p = (1 - f) * ((1 - g) * ec(i, q) + g * ec(i, q + 1)) + f * ((1 - g) * ec(i + 1, q) + g * ec(i + 1, q + 1))
        n = np.cross(ec(i + 1, q) - ec(i, q), ec(i, q + 1) - ec(i, q)); n = n / max(np.linalg.norm(n), 1e-6)
        if t < .06 or t > .94:
            n = n + np.array((-1. if t < .5 else 1., 0, 0)) * .8; n /= np.linalg.norm(n)
        return p, n

    def achsen(n, kipp):
        n = n + np.array([rnd.uniform(-kipp, kipp) for _ in range(3)]); n /= np.linalg.norm(n)
        u = np.cross((0, 1, 0), n); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else np.array((1., 0, 0)); w = np.cross(n, u)
        d = rnd.uniform(0, 6.28)
        return n, u * math.cos(d) + w * math.sin(d), w * math.cos(d) - u * math.sin(d)
    for i in range(round(blatt * L)):                                                                                     # Blätter: flache Sechsecke, rund 7 cm
        p, n = stelle((i + rnd.random()) / round(blatt * L), rnd.choice((.15, .5, .9, 1.3, 1.8, 2.3, 2.8, 3.3, 3.9, 4.6)) + rnd.uniform(-.15, .3))
        r = rnd.uniform(.030, .050)
        n2, u, w = achsen(n, .75)
        p = p + n * rnd.uniform(.004, .048) + np.array((rnd.uniform(-.03, .03), 0, 0))
        b.flaeche([tuple(p + r * (math.cos(R(60 * j)) * u + .86 * math.sin(R(60 * j)) * w)) for j in range(6)], 'laub')
    for i in range(max(3, round(6 * L))):                                                                               # Triebe, die über die Kante hängen, unten eine Dolde
        x, l, z = x0 + L * (i + rnd.uniform(.1, .9)) / max(3, round(6 * L)), rnd.randint(2, 4), zf + .035
        for k in range(l):
            n2, u, w = achsen(np.array((0., .25, 1.)), .5)
            r, p = rnd.uniform(.028, .044), np.array((x + rnd.uniform(-.025, .025), y - .07 - .068 * k, z + rnd.uniform(.0, .03)))
            b.flaeche([tuple(p + r * (math.cos(R(60 * j)) * u + .86 * math.sin(R(60 * j)) * w)) for j in range(6)], 'laub')
    for i in range(round(dolden * L)):                                                                                   # Dolden: kleine Kuppeln
        p, n = stelle((i + rnd.random()) / round(dolden * L), rnd.choice((.2, .7, 1.2, 1.7, 2.1, 2.6, 3.0, 3.5, 4.0)) + rnd.uniform(-.2, .3))
        r, mat = rnd.uniform(.034, .054), blueten[rnd.randrange(len(blueten))]
        n2, u, w = achsen(n, .35)
        p = p + n * rnd.uniform(.030, .075)
        ring = [tuple(p + r * rnd.uniform(.86, 1.1) * (math.cos(R(60 * j)) * u + math.sin(R(60 * j)) * w)) for j in range(6)]
        for j in range(6):
            b.flaeche([tuple(p + n2 * r * .62), ring[j], ring[(j + 1) % 6]], mat)


# ==================== Zusammensetzen: neue Teile aus gebackenen, ohne neuen Platz im Atlas ====================
VERBUND = {}


def verbund(name, stuecke, rolle=None, flach=True, **anders):
    """Neues Teil aus vorhandenen: stuecke = [(Teil, (dx, dy, dz), {Material: Material auf dem Musterblatt})]. Angaben erbt es vom ersten Stück, None löscht eine.
    flach: eigenes Bild für die Fernstufe; sonst benutzt es das des ersten Stücks (dafür muss der Umriss gleich sein)"""
    nach = {t.name: t for t in K.teile}
    stuecke = [(s, (0, 0, 0), {}) if isinstance(s, str) else (*s, {})[:3] for s in stuecke]
    erst = nach[stuecke[0][0]]
    meta = {k: v for k, v in {**erst.meta, **anders}.items() if v is not None}
    VERBUND[name] = {'stuecke': stuecke, 'rolle': rolle or erst.rolle, 'meta': meta, 'flach': flach}
    if flach:                               # Platzhalter: zwei winzige Dreiecke in den Ecken des Umrisses
        g = [(np.array(nach[s].grenzen()) + np.array(d)) for s, d, _ in stuecke]
        lo, hi = np.min([x[0] for x in g], 0), np.max([x[1] for x in g], 0)
        b = K.teil(name, rolle or erst.rolle, **meta)
        e = .004
        for p, s in ((lo, 1), (hi, -1)):
            b.flaeche([tuple(p), tuple(p + np.array((s * e, 0, 0))), tuple(p + np.array((0, s * e, s * e)))], 'dunkel')
    return name


def felder(teil, material):
    """Kleinster und größter Punkt (x, y) der Flächen eines Teils aus diesem Material"""
    i = K.mats[material]['i']
    q = np.array([teil.v[j][:2] for idx, m, _ in teil.f if m == i for j in idx])
    return q.min(0), q.max(0)


def form(b, fern=False):
    """Alle Flächen eines Teils (auch eines zusammengesetzten): [(Punkte im Teil, Materialnummer, Orte fürs Material)]; fern: ohne das, was nur aus der Nähe da ist"""
    nach, out = {t.name: t for t in K.teile}, []
    for s, d, tausch in (VERBUND[b.name]['stuecke'] if b.name in VERBUND else [(b.name, (0, 0, 0), {})]):
        t, d = nach[s], np.array(d, float)
        um = {}
        for alt, neu in tausch.items():
            (a0, a1), (z0, z1) = felder(t, alt), felder(nach['muster'], neu)
            um[K.mats[alt]['i']] = (K.mats[neu]['i'], a0, a1, z0, z1)
        for n, (idx, mi, _) in enumerate(t.f):
            if fern and n in getattr(t, 'nah', ()):
                continue
            p = np.array([t.v[i] for i in idx], float)
            ort = p.copy()
            if mi in um:
                mi, a0, a1, z0, z1 = um[mi]
                ort[:, :2] = z0 + (p[:, :2] - a0) / (a1 - a0) * (z1 - z0)
            out.append((p + d, mi, ort))
    return out


def netz(teile, orte, fern=False):
    """Ein Blender-Objekt aus vielen Teilen; jedes liegt um orte[i] versetzt. Der Ort im Teil, den die Materialien lesen, reist als Zahl mit"""
    v, f, m, lok = [], [], [], []
    for b, o in zip(teile, orte):
        for p, mi, ort in form(b, fern):
            f.append(list(range(len(v), len(v) + len(p)))); m.append(mi)
            v += [(x + o[0], -z + o[1], y + o[2]) for x, y, z in p]
            lok += [(x, -z, y) for x, y, z in ort]
    me = bpy.data.meshes.new('verbund')
    me.from_pydata(v, [], f)
    me.polygons.foreach_set('material_index', np.array(m, np.int32))
    me.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(lok, np.float32).ravel())
    for x in K.mats.values():
        me.materials.append(x['mat'])
    ob = bpy.data.objects.new('verbund', me)
    K.sc.collection.objects.link(ob)
    return ob


@contextlib.contextmanager
def ort_aus_zahl():
    """Die Materialien lesen den Ort für die Dauer dieses Blocks aus der mitgeführten Zahl statt aus dem Objektraum"""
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
        yield
    finally:
        for t, von, zu in um:
            t.links.new(t.nodes[von].outputs['Object'], t.nodes[zu[0]].inputs[zu[1]])


# ==================== Backen in einem Zug ====================
def backe(art, bild, proben, obs, aktiv=None, rand=8, **kw):
    """Blender backt gewählte Objekte einzeln und richtet dafür jedes Mal die Szene neu ein. Hier backen alle Teile als ein verbundenes Abbild. Die flache Fernstufe entsteht aus
    der reinen Form: ohne das Vorstehende, mit den zusammengesetzten Teilen an ihrem Platz"""
    if aktiv is None and len(obs) < 2:
        return BACKE(art, bild, proben, obs, aktiv=aktiv, rand=rand, **kw)
    for o in obs:
        o.hide_render = True
    if aktiv is not None:
        nach = {b.ob: b for b in K.teile}
        ein = netz([nach[o] for o in obs], [tuple(o.location) for o in obs], fern=True)
        alle = [t.ob for t in K.teile]
        for o in alle:
            o.hide_render = True
    else:
        alle, kopien = [], []
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in obs:
            c = o.copy(); c.data = o.data.copy(); c.hide_render = False; K.sc.collection.objects.link(c); kopien.append(c); c.select_set(True)
            co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co)
            c.data.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        bpy.context.view_layer.objects.active = kopien[0]
        bpy.ops.object.join()
        ein = bpy.context.view_layer.objects.active
    try:
        with ort_aus_zahl():
            BACKE(art, bild, proben, [ein], aktiv=aktiv, rand=rand, **kw)
    finally:
        me = ein.data
        bpy.data.objects.remove(ein); bpy.data.meshes.remove(me)
        for o in [*obs, *alle]:
            o.hide_render = False


def ecken(teil, material):
    """Alle Ecken der Flächen eines Teils aus diesem Material nach dem Backen: [(x, y), (u, v)]"""
    me, i = teil.ob.data, K.mats[material]['i']
    uv = me.uv_layers.active.data
    return [((me.vertices[me.loops[l].vertex_index].co.x, me.vertices[me.loops[l].vertex_index].co.z), tuple(uv[l].uv)) for p in me.polygons if p.material_index == i for l in p.loop_indices]


def setze_zusammen(teile):
    """Nach dem Backen: Platzhalter und Musterteile raus, zusammengesetzte Teile aus den gebackenen Stücken hinein"""
    nach, bau = {t['name']: t for t in teile}, {t.name: t for t in K.teile}
    out = [t for t in teile if not t['name'].startswith('muster') and t['name'] not in VERBUND]
    for name, e in VERBUND.items():
        st = []
        for s, d, tausch in e['stuecke']:
            q = {k: v.copy() if hasattr(v, 'copy') else v for k, v in nach[s].items()}
            for alt_m, neu_m in tausch.items():
                von, z = ecken(bau[s], alt_m), ecken(bau['muster'], neu_m)
                (qx0, qy0), (qx1, qy1) = np.min([p for p, _ in von], 0), np.max([p for p, _ in von], 0)
                (zx0, zy0), (zx1, zy1) = np.min([p for p, _ in z], 0), np.max([p for p, _ in z], 0)
                eck = {(round((p[0] - zx0) / (zx1 - zx0)), round((p[1] - zy0) / (zy1 - zy0))): np.array(u) for p, u in z}
                alte, n = {(round(p[0], 3), round(p[1], 3), round(u[0], 4), round(u[1], 4)) for p, u in von}, 0
                # Nachbarflächen (Türscheibe neben der Auslage) teilen sich nach dem Backen Eckpunkte: nur Dreiecke zählen, deren drei Ecken dazugehören, und sie bekommen eigene Punkte
                ist = np.array([(round(float(p[0]), 3), round(float(p[1]), 3), round(float(u[0]), 4), round(float(u[1]), 4)) in alte for p, u in zip(q['pos'], q['uv'])])
                drei = np.asarray(q['idx']).reshape(-1, 3).copy(); mit = ist[drei].all(1)
                ort = np.unique(drei[mit]); neu = {int(i): len(q['pos']) + k for k, i in enumerate(ort)}; n = len(ort)
                if n:
                    drei[mit] = np.vectorize(neu.get)(drei[mit]); uv = []
                    for i in ort:
                        a, c = (float(q['pos'][i][0]) - qx0) / (qx1 - qx0), (float(q['pos'][i][1]) - qy0) / (qy1 - qy0)
                        uv.append((1 - c) * ((1 - a) * eck[0, 0] + a * eck[1, 0]) + c * ((1 - a) * eck[0, 1] + a * eck[1, 1]))
                    alt_uv = q['uv']
                    for k in ('pos', 'nor', 'col'):
                        q[k] = np.concatenate([q[k], q[k][ort]])
                    q['uv'] = np.concatenate([alt_uv, np.array(uv, alt_uv.dtype)])
                    bleibt = np.unique(drei); um = np.full(len(q['pos']), -1); um[bleibt] = np.arange(len(bleibt))                       # verwaiste Punkte wieder weg
                    for k in ('pos', 'nor', 'col', 'uv'):
                        q[k] = q[k][bleibt]
                    q['idx'] = um[drei].ravel().astype(np.uint32)
                assert n >= 4, (name, alt_m, n)
            q['pos'] = q['pos'] + np.array(d, np.float32)
            st.append(q)
        ab, idx = 0, []
        for q in st:
            idx.append(q['idx'] + ab); ab += len(q['pos'])
        out.append({'name': name, **{k: np.concatenate([q[k] for q in st]) for k in ('pos', 'nor', 'uv', 'col')}, 'idx': np.concatenate(idx).astype(np.uint32)})
    ZAHL.update({t['name']: len(t['idx']) // 3 for t in out})
    return out


ZAHL = {}


def fertigen():
    """Backt den Bausatz und legt _alle_<name>.json ab: alle Teile mit ihren Maßen, aus denen spielart() die Bausätze schreibt"""
    global BACKE
    if REGELN:
        return
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))                                                # hohe Teile zuerst: so füllt das Regal der flachen Stufe seine Reihen besser
    BACKE, K._backe = K._backe, backe
    rampe.schreibe_glb = lambda pfad, teile: schreibe_glb(pfad, setze_zusammen(teile))
    K.fertig(None)
    pf = os.path.join(K.aus, K.name + '.json')
    js = json.load(open(pf, encoding='utf-8'))
    nach = {t['name']: t for t in js['teile'] if not t['name'].startswith('muster')}
    for n, e in VERBUND.items():
        if not e['flach']:
            nach[n] = {**nach[e['stuecke'][0][0]], 'name': n, 'rolle': e['rolle'], **e['meta']}
    for n, t in nach.items():
        t['dreiecke'] = ZAHL[n]
    js['teile'] = list(nach.values())
    json.dump(js, open(os.path.join(K.aus, '_alle_%s.json' % K.name), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def spielart(name, regeln, kacheln, nur=None, ohne=(), anders={}, reihenfolge=()):
    """Schreibt <name>.json: Teile aus _alle_<bausatz>.json, Regeln und Angaben aus dem Skript. nur/ohne: Teilnamen, anders: {Teil: {Angaben; None löscht}}"""
    js = json.load(open(os.path.join(K.aus, '_alle_%s.json' % K.name), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    for t in K.teile:                       # Rolle und Angaben immer aus dem Skript, Maße und Bildausschnitte aus dem letzten Backen
        if t.name in nach:
            nach[t.name] = {**{k: nach[t.name][k] for k in ('name', 'kasten', 'flach', 'dreiecke') if k in nach[t.name]}, 'rolle': t.rolle, **t.meta}
    for n, e in VERBUND.items():
        if n in nach:
            nach[n] = {**{k: nach[n][k] for k in ('name', 'kasten', 'flach', 'dreiecke') if k in nach[n]}, 'rolle': e['rolle'], **e['meta']}
    folge = [t.name for t in REIHE if t.name in nach] if REIHE else list(nach)
    liste = [n for n in dict.fromkeys([*reihenfolge, *folge, *nach]) if (nur is None or n in nur) and n not in ohne]
    teile = []
    for n in liste:
        t = {**nach[n], **anders.get(n, {})}
        if t['rolle'] in ('anbau', 'dach', 'lauf', 'sims', 'band', 'sockel'):
            t.pop('loch', None)            # galt nur fürs Backen
        if t.get('tiefe'):                 # Balkonläufe: das Haus rechnet mit der Tiefe des Holzes, nicht mit den Blumen davor
            t['kasten'] = [*t['kasten'][:5], t.pop('tiefe')]
        if t.get('rolle2'):                # als Dachteil gebacken, damit es kein flaches Bild belegt
            t['rolle'] = t.pop('rolle2')
        if t.get('hoch'):                  # Pfettenköpfe: das Haus soll sie nicht für einen Giebelaufsatz halten, vor dem das Dach endet
            t['kasten'] = [*t['kasten'][:4], t.pop('hoch'), t['kasten'][5]]
        teile.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, regeln=regeln, teile=teile, kacheln={k: js['kacheln'][k] for k in kacheln}, quellen=[q for q in js['quellen']])
    if name != K.name:
        js['glb'] = K.name
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke, Atlas %s Punkte je Meter' % (name, len(teile), sum(t['dreiecke'] for t in teile), js['punkte_je_meter']))


REIHE = []


# ==================== Kachelbare Flächen ====================
def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, relief=1., kontrast=1., datei=None, baender=0, drehen=False, ausgleich=0., grau=0.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen, mit Farbstich, wählbarem Relief und auf Wunsch waagrechten Bandfugen (baender = Zahl der Bänder im Bild).
    drehen: um 90 Grad (liegende Bretter). ausgleich 0..1: nimmt große helle und dunkle Flecken heraus, die sich sonst über die Wand wiederholen"""
    if PROBE or REGELN:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        x = lade(p, m, daten)[:, :, :3] if p else None
        return x if x is None or not drehen else np.rot90(x).copy()
    lin = von_srgb(hol('color', False))
    if grau:                                                                                                          # farbig lackierte Vorlage entfärben: die Farbe kommt von der Seite
        lin = lin * (1 - grau) + lin.mean(2, keepdims=True) * grau
    if ausgleich:
        f = np.fft.fft2(lin.mean(2)); q = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
        grob = np.real(np.fft.ifft2(f * np.exp(-(q / 3.) ** 2)))                                                      # nur, was größer als ein Drittel des Bildes ist
        lin = lin * (1 + ausgleich * (grob.mean() / np.maximum(grob, .01) - 1))[:, :, None]
    if hell:
        lin = (lin / np.maximum(lin.reshape(-1, 3).mean(0), .02)) ** kontrast * hell
    lin = lin * np.array(farbe, np.float32)
    nm = hol('normal', True)
    if nm is not None:
        v = nm * 2 - 1
        if drehen:
            v = np.stack([-v[:, :, 1], v[:, :, 0], v[:, :, 2]], 2)
        v[:, :, :2] *= relief
    if baender:
        nut, fase, tief = .034, .012, .014
        t = (np.arange(n) + .5) / n * baender % 1
        h = np.clip((np.minimum(t, 1 - t) * breite / baender - nut / 2) / fase, 0, 1)
        lin = lin * ((.52 + .48 * h) * np.where((t < .5) & (h < 1), .78 + .22 * h, 1.))[:, None, None]                    # oben in der Nut liegt der Schatten des Bandes darüber
        v[:, :, 1] -= np.gradient(h * tief, breite / n)[:, None] * .9
    c = nach_srgb(np.clip(lin, 0, 1)); d = datei or '%s_%s' % (K.name, schluessel)
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 86); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 84)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if nm is not None:
        v /= np.linalg.norm(v, axis=2, keepdims=True)
        schreibe(os.path.join(K.aus, d + '_n.webp'), halb(v * .5 + .5) if relief < .8 else v * .5 + .5, 90); e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), halb(o), 88); e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


# ==================== Prüfen ohne Backen ====================
def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Dreiecke"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, ges, flach = {}, 0., 0.
    for t in K.teile:
        v, gew = np.array(t.v, float), 0.
        for idx, m, _ in t.f:
            q = v[idx]
            fl = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            gew += fl * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + fl * mi[m][1] ** 2
        ges += gew
        lo, hi = t.grenzen()
        if not t.rolle.startswith(('dach', 'anbau')) or t.meta.get('fern'):
            flach += (hi[0] - lo[0]) * (hi[1] - lo[1])
        dr = sum(len(p) - 2 for p, _, _ in form(t))
        print('  %-18s gewichtet %5.1f m2  %4d Dreiecke  Kasten %.2f x %.2f x %.2f  oben %.2f' % (t.name, gew, dr, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], hi[1] + (t.meta.get('sitz') or 0)))
    print('Material:', ' '.join('%s %.1f' % (n, f) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('Gewichtete Fläche zusammen %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter; flach %.0f m2: etwa %.0f Punkte je Meter' % (ges, K.atlas * math.sqrt(.62 / ges), flach, 1024 * math.sqrt(.72 / flach)))


def probe(pfad, nur=None, blick=tuple(float(x) for x in os.environ.get('RAMPE_BLICK', '.42,-1,.22').split(','))):
    """Rendert die rohen Teile mit ihren Materialien nebeneinander: zum Prüfen von Form und Farbe, ohne zu backen"""
    from mathutils import Vector
    sc = K.sc
    nach = {t.name: t for t in K.teile}
    teile = [nach.get(n) or types.SimpleNamespace(name=n) for n in nur] if nur else K.teile
    gr = []
    for t in teile:
        q = np.concatenate([x for x, _, _ in form(t)])
        gr.append((q.min(0), q.max(0)))
    cw = max(hi[0] - lo[0] + (hi[2] - lo[2]) * .5 for lo, hi in gr) + .3
    ch = max(hi[1] - lo[1] for lo, hi in gr) + .45
    sp = max(1, math.ceil(math.sqrt(len(teile) * ch / cw * 16 / 9))); zl = -(-len(teile) // sp)
    ob = netz(teile, [((i % sp) * cw - (lo[0] + hi[0]) / 2, 0, -(i // sp) * ch - lo[1]) for i, (lo, hi) in enumerate(gr)])
    w = sc.world; w.use_nodes = True
    if 'Sky Texture' not in w.node_tree.nodes:
        sky = w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = R(48); sky.sun_rotation = R(205); sky.sun_intensity = .35
        w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(sp * cw, zl * ch * 16 / 9) * 1.03
    richt = Vector(blick).normalized()
    cam.location = Vector(((sp - 1) * cw / 2, 0, -(zl - 1) * ch / 2 + ch / 2 - .22)) + richt * 60
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.exposure = -1.2
    sc.render.filepath = pfad; sc.render.image_settings.file_format = 'PNG'
    with ort_aus_zahl():
        bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))
    for o in (ob, cam):
        bpy.data.objects.remove(o)


def doppelte(eng=.0018):
    """Meldet Flächen aus verschiedenem Material, die in dieselbe Richtung schauen und weniger als 2 mm auseinanderliegen: im Browser flimmern sie ineinander"""
    name = {m['i']: n for n, m in K.mats.items()}
    for t in K.teile:
        fl, sum_, wo = {}, 0, []
        for idx, mi, _ in t.f:
            p = np.array([t.v[i] for i in idx], float)
            n = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); l = np.linalg.norm(n)
            if l > 2e-3:
                fl.setdefault(tuple(np.round(n / l * 40).astype(int)), []).append((float(p[0] @ n / l), p, n / l, mi))
        for l in fl.values():
            l.sort(key=lambda q: q[0])
            for i, (d0, p, n, mi) in enumerate(l):
                for d1, q, _, mj in l[i + 1:]:
                    if d1 - d0 > eng:
                        break
                    if mi == mj:
                        continue
                    a, b = [c for c in range(3) if c != int(np.argmax(abs(n)))]
                    poly, um = [(x[a], x[b]) for x in p], [(x[a], x[b]) for x in q]
                    fl2 = lambda o: sum(o[k - 1][0] * o[k][1] - o[k][0] * o[k - 1][1] for k in range(len(o))) / 2
                    if fl2(um) < 0:
                        um.reverse()
                    for e in range(len(um)):                                          # q ist in allen Teilen gewölbt oder fast: Näherung genügt
                        A, B = um[e - 1], um[e]; s = lambda x: (B[0] - A[0]) * (x[1] - A[1]) - (B[1] - A[1]) * (x[0] - A[0]); neu = []
                        for k in range(len(poly)):
                            u, v = poly[k - 1], poly[k]; su, sv = s(u), s(v)
                            if su * sv < 0:
                                r = su / (su - sv); neu.append((u[0] + (v[0] - u[0]) * r, u[1] + (v[1] - u[1]) * r))
                            if sv >= 0:
                                neu.append(v)
                        poly = neu
                        if not poly:
                            break
                    g = abs(fl2(poly)) if len(poly) > 2 else 0
                    if g > .0015:
                        sum_ += g; wo.append((g, name[mi], name[mj], round(d1 - d0, 4), [round(float(x), 2) for x in p.mean(0)], [round(float(x), 1) for x in n]))
        if wo and not t.name.startswith('muster'):
            wo.sort(key=lambda x: -x[0]); print('DOPPELT', t.name, '%.3f' % sum_, *['%.3f %s/%s %s %s %s' % x for x in wo[:3]], sep=' | ')


def pruefen(a):
    """Bei RAMPE_PROBE: Übersicht drucken, Bilder der rohen Teile rendern, Schluss"""
    doppelte()
    if not PROBE:
        return
    flaechen()
    if os.environ.get('RAMPE_SEITE'):       # Rückseiten leuchten rosa: im Browser sind sie unsichtbar, also Löcher
        for m in K.mats.values():
            t = m['mat'].node_tree; aus = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); alt = aus.inputs['Surface'].links[0].from_socket
            geo, em, mi = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeMixShader')
            em.inputs[0].default_value = (1, 0, .8, 1); em.inputs[1].default_value = 4
            t.links.new(geo.outputs['Backfacing'], mi.inputs[0]); t.links.new(alt, mi.inputs[1]); t.links.new(em.outputs[0], mi.inputs[2]); t.links.new(mi.outputs[0], aus.inputs['Surface'])
    for m in K.mats.values():               # das Leuchten trägt beim Backen nur den Glasanteil: im Probebild stört es
        for nd in m['mat'].node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Emission Strength'].default_value = 0
                f = {'wand': (.80, .72, .52, 1), 'akzent': (.09, .22, .13, 1)}.get(m['tint'])   # Hausfarbe und Akzentfarbe, wie sie die Seite auflegt
                if f:
                    t = m['mat'].node_tree; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
                    l = nd.inputs['Base Color'].links
                    if l:
                        t.links.new(l[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = f; t.links.new(mx.outputs[2], nd.inputs['Base Color'])
    if PROBE != '2':
        for i, nur in enumerate((os.environ.get('RAMPE_NUR') or '').split('/')):
            probe(a[2].replace('.png', '_%d.png' % i), nur.split(',') if nur else None)
    sys.exit(0)


# ==================== Der Bausatz Mitteleuropa ====================
DACHTON = (.25, (1.86, 1.0, .60))         # Helligkeit und Farbe der Ziegel: im Bild rund 138 92 74, wie die Dächer von Landsberg (150 90 60) und Ladenburg (121 97 87)
NEIG, UEBER = 42, .25                      # Dachneigung und Überstand: Gauben, Dachfenster, Solarfeld und Gesims sind dafür gebaut
TAN, SIN, COS = math.tan(R(NEIG)), math.sin(R(NEIG)), math.cos(R(NEIG))
GG, GE = 3.0, 3.2                          # Geschoss und Erdgeschoss; Wände werden um 0,8 bis 1,2 gedehnt, darum enden Fenster unter 2,34 m und Türen unter 2,5 m
WORTE = [['BÄCKEREI', 'APOTHEKE', 'BUCHHANDLUNG', 'FRISEUR', 'BLUMEN', 'CAFÉ', 'METZGEREI', 'GASTHOF'], ['WEINSTUBE', 'OPTIK', 'BISTRO', 'HOTEL', '3', '12', '27', '8'], ['PIZZERIA', 'SPORT', 'BAR', 'FOTO', 'EISCAFÉ', 'SCHREIBWAREN', 'REISEBÜRO', 'MODE'], ['5', '14', '19', '31', '2', '42', '9', '36']]


@contextlib.contextmanager
def ringsum(laenge):
    """Stoffe für durchlaufende Teile (Sockel, Band, Gesims): Flecken und Schmutz schließen nach dieser Länge an sich selbst an, sonst sieht man an jedem Stoß eine Naht.
    Das Rauschen läuft dafür im Kreis statt geradeaus; das Foto muss in der Länge aufgehen"""
    alt = K._neu

    def neu(*a, **kw):
        k = alt(*a, **kw)
        w, r = k.mal(k.x, 2 * math.pi / laenge), laenge / (2 * math.pi)
        gerade, rund, bild = k.ort, k.vek(k.mal(k.math('COSINE', w), r), k.math('SUBTRACT', k.mal(k.math('SINE', w), r), k.z), k.y), k.bild

        def foto(*b, **kb):         # nur das Rauschen läuft im Kreis; Fotos bleiben gerade, sonst spiegeln und verschmieren sie sich an den Umkehrpunkten
            k.ort = gerade
            try:
                return bild(*b, **kb)
            finally:
                k.ort = rund
        k.ort, k.bild = rund, foto
        return k
    K._neu = neu
    try:
        yield
    finally:
        del K._neu


def hausnummern(worte, zeilen, tueren, x=.925, y=1.585):
    """Hausnummern als eigene kleine Tafeln rechts neben der Tür (Lage im Maß der Tür). Das Haussystem achtet darauf, dass keine Zahl in der Nachbarschaft zweimal hängt.
    zeilen: Zeilen im Schriftbogen (Bogen * 8 + Zeile), aus denen die Zahlen kommen"""
    for z in zeilen:
        n = int(worte[z // 8][z % 8])
        tafel('nr%d' % n, z, x, y)
        RE(K.teil('anbau_nr_%d' % n, 'anbau', platz='mitte', geschosse='eg', dehnen=1, einmal=1, anteil=1, vorn=0, beiLaden=0, an=tueren), x - .075, y - .065, x + .075, y + .065, .012, 'nr%d' % n)


def stoffe():
    """Materialien beider Bausätze, die an jeder Hauswand vorkommen"""
    K.lack('rahmen', 'PaintedWood009C', 1.1, tint=None, hell=.80, schmutz=.3, abrieb=.1, dichte=.85)
    K.lack('lack', 'PaintedWood009C', 1.1)
    K.lack('lamellen', 'PaintedWood009C', 1.1, lamellen=.048)
    K.lack('brettl', 'PaintedWood009C', 1.1, bretter=.115, abrieb=.6)
    K.glas('glas')
    K.eisen('eisen', rost=.2)
    K.farbton('dunkel', (.03, .03, .035), rau=.8, schmutz=0, var=.05, dichte=.25)    # was im Schatten hinter etwas liegt
    K.farbton('alu', (.56, .57, .57), rau=.35, schmutz=.5, var=.08, dichte=.7)
    K.foto('zink', 'Metal061C', 1.1, hell=.32, farbe=(.96, 1.0, 1.05), schmutz=.5, var=.07, streifen=.35, relief=.25, kante=.004, rau_fest=.45, dreck=(.10, .10, .10), dichte=.55)
    with ringsum(2.0):
        k = K._neu('stein', None, .8)       # Fensterbänke, Stufen, Gewände: Granit, dessen Körnung schon aus drei Metern zu einem ruhigen Grau verschwimmt
    c = k.farbmal(k.bild(K._tex('Granite002B', 'color'), 2.0), tuple(float(.44 / x) for x in K._mittel('Granite002B')))
    c = k.mix(.70, c, k.mix(k.spanne(k.rauschen(2.3, 4, versatz=4.4), .3, .7), (.385, .375, .350), (.475, .465, .435)))
    c, r, nrm = K._altern(k, c, .82, .8, .10, .5, 0, (.10, .085, .07), .006, 0, None)
    k.fertig(c, r, k.relief(k.rauschen(60, 3), .25, .004, nrm))
    pflanzenstoffe()


def bank(b, w, t, y=0., aus=.05, dick=.06, ueber=.06, mat='stein'):
    """Fensterbank: außen mit Tropfnase, innen geneigt bis an den Rahmen"""
    b.profil([(0, y - dick), (aus - .012, y - dick), (aus, y - dick + .015), (aus, y - .004), (0, y + .006)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)
    b.viereck((-w / 2, y + .006, 0), (w / 2, y + .006, 0), (w / 2, y + .03, -t), (-w / 2, y + .03, -t), mat)


def laden(b, x0, x1, y0, y1, z0=.03, mat='lack', feld='lamellen'):
    """Ein Flügel eines Klappladens: Rahmen, Querfries, zwei Lamellenfelder, auf Bändern eine Handbreit vor der Wand"""
    d, r = .032, .058
    b.quader(x0, y0, z0, x1, y1, z0 + d, mat, ohne='hv')
    for xa, xb in ((x0, x0 + r), (x1 - r, x1)):
        RE(b, xa, y0, xb, y1, z0 + d, mat)
    m = y0 + (y1 - y0) * .42
    for ya, yb in ((y0, y0 + r * 1.3), (m - r * .6, m + r * .6), (y1 - r, y1)):
        RE(b, x0 + r, ya, x1 - r, yb, z0 + d, mat)
    for ya, yb in ((y0 + r * 1.3, m - r * .6), (m + r * .6, y1 - r)):
        RE(b, x0 + r - .025, ya - .022, x1 - r + .025, yb + .022, z0 + d * .6, feld)


def bretterladen(b, x0, x1, y0, y1, z0=.03, steigt=True, brett='brettl', leiste='lack'):
    """Klappladen aus Brettern mit zwei Querleisten und einer schrägen Strebe"""
    d = .028
    b.quader(x0, y0, z0, x1, y1, z0 + d, brett, ohne='h')
    ya, yb = y0 + .16, y1 - .24
    for y in (ya, yb):
        b.quader(x0 + .03, y, z0 + d, x1 - .03, y + .08, z0 + d + .02, leiste, ohne='h')
    z, e = z0 + d + .014, .075
    p, q = ((x0 + .05, ya + .08), (x1 - .05, yb)) if steigt else ((x1 - .05, ya + .08), (x0 + .05, yb))
    l, r_ = (p, q) if p[0] < q[0] else (q, p)
    b.viereck((l[0], l[1] - (0 if steigt else e), z), (r_[0], r_[1] - (e if steigt else 0), z), (r_[0], r_[1] + (0 if steigt else e), z), (l[0], l[1] + (e if steigt else 0), z), leiste)


def rollladen(b, w, h, t, anteil):
    """Vorbaurollladen: Kasten oben in der Laibung, Führungsschienen, Panzer zu `anteil` herabgelassen"""
    kh = .165
    b.quader(-w / 2, h - kh, -t, w / 2, h, -.03, 'pvc', ohne='hlro')
    for x0, x1, o in ((-w / 2, -w / 2 + .04, 'houl'), (w / 2 - .04, w / 2, 'hour')):
        b.quader(x0, .02, -t, x1, h - kh, -t + .045, 'pvc', ohne=o)
    if anteil > 0:
        yu, z = (h - kh) * (1 - anteil) + .02, -t + .03
        RE(b, -w / 2 + .04, yu, w / 2 - .04, h - kh, z, 'rollo')
        b.quader(-w / 2 + .04, yu - .03, z - .012, w / 2 - .04, yu, z + .008, 'pvc', ohne='hlro')


def tfenster(b, L, t, rb=.07):
    """Gründerzeitfenster mit Kämpfer: zwei Flügel unten, geteiltes Oberlicht"""
    xs, ys = [p[0] for p in L], [p[1] for p in L]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    b.fenster(L, t, 'rahmen', 'glas', nx=1, ny=1, rb=rb)
    yk, z = y0 + (y1 - y0) * .68, -t
    b.quader(x0 + rb, yk - .045, z - .03, x1 - rb, yk + .045, z + .02, 'rahmen', ohne='hlr')          # Kämpfer, steht etwas vor
    b.quader(-.045, y0 + rb, z - .03, .045, yk - .045, z + .008, 'rahmen', ohne='hou')                # Stulp der beiden Flügel
    b.quader(-.018, yk + .045, z - .03, .018, y1 - rb, z - .008, 'rahmen', ohne='hou')                # Sprosse im Oberlicht


def schraeg(u, v, h=0.):
    """Punkt auf der Dachfläche: u an der Traufe entlang, v die Schräge hinauf, h senkrecht über der Fläche"""
    return (u, v * SIN + h * COS, -v * COS + h * SIN)


def platte(b, u0, v0, u1, v1, h, mat):
    b.viereck(schraeg(u0, v0, h), schraeg(u1, v0, h), schraeg(u1, v1, h), schraeg(u0, v1, h), mat)


def kranz(b, u0, v0, u1, v1, h0, h1, mat):
    """Die vier Seiten eines flachen Kastens auf der Dachfläche"""
    b.viereck(schraeg(u0, v0, h0), schraeg(u1, v0, h0), schraeg(u1, v0, h1), schraeg(u0, v0, h1), mat)
    b.viereck(schraeg(u1, v1, h0), schraeg(u0, v1, h0), schraeg(u0, v1, h1), schraeg(u1, v1, h1), mat)
    b.viereck(schraeg(u1, v0, h0), schraeg(u1, v1, h0), schraeg(u1, v1, h1), schraeg(u1, v0, h1), mat)
    b.viereck(schraeg(u0, v1, h0), schraeg(u0, v0, h0), schraeg(u0, v0, h1), schraeg(u0, v1, h1), mat)


def sockelstuecke(b, w, sitz, ab=0., y0=None, breit=.13):
    """Sockel neben Tür oder Tor: das Haus lässt seinen Sockel 13 cm vor der Öffnung enden, dort bliebe sonst ein Streifen Wandfarbe. Genau bis dorthin, nicht weiter: 5 mm Überdeckung lagen in derselben Ebene und flimmerten. ab: so breit ist das Gewände, y0: Unterkante (über einer breiteren Stufe 0)"""
    u = -sitz if y0 is None else y0
    for s in (-1, 1):
        x0, x1 = sorted((s * (w / 2 + ab), s * (w / 2 + breit)))
        b.profil([(0, u), (.020, u), (.020, .45 - sitz), (.009, .47 - sitz), (0, .47 - sitz)], x0, x1, 'sockel', enden=True)   # 2 mm hinter dem Sockel des Hauses: wo der am Hang doch bis hierher läuft, liegt er eindeutig davor


def stufe(b, w, aus=.34, hoch=.16, mat='stein'):
    """Türstufe, nicht breiter als das Gewände: so läuft der Sockel bis an die Tür. Die Schwelle liegt in der Laibung"""
    b.quader(-w / 2, -hoch, 0, w / 2, 0, aus, mat, ohne='hu')


def tuergriff(b, x, y, z, lang=.14):
    b.quader(x - .022, y - lang / 2, z, x + .022, y + lang / 2, z + .010, 'eisen', ohne='h')
    b.quader(x - .06, y + .012, z + .034, x + .012, y + .032, z + .052, 'eisen')
    b.quader(x - .010, y + .012, z + .010, x + .010, y + .032, z + .034, 'eisen', ohne='hv')


def leuchte(b, x, y, z=0., g=1.):
    """Wandlaterne: Arm, Glaskorb, spitzes Dächlein"""
    b.quader(x - .03 * g, y - .05 * g, z, x + .03 * g, y + .12 * g, z + .02, 'eisen', ohne='h')
    stange(b, (x, y + .09 * g, z + .02), (x, y + .13 * g, z + .15 * g), .018 * g, 'eisen', n=3)
    cz, r0, r1 = z + .15 * g, .042 * g, .062 * g
    e = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    for i in range(4):
        (ax, az), (bx, bz) = e[i], e[(i + 1) % 4]
        b.viereck((x + ax * r0, y - .12 * g, cz + az * r0), (x + bx * r0, y - .12 * g, cz + bz * r0), (x + bx * r1, y + .06 * g, cz + bz * r1), (x + ax * r1, y + .06 * g, cz + az * r1), 'licht')
        b.flaeche([(x + ax * r1 * 1.25, y + .06 * g, cz + az * r1 * 1.25), (x + bx * r1 * 1.25, y + .06 * g, cz + bz * r1 * 1.25), (x, y + .15 * g, cz)], 'eisen')
        stange(b, (x + ax * r0, y - .12 * g, cz + az * r0), (x + ax * r1, y + .06 * g, cz + az * r1), .010 * g, 'eisen', n=3)
    b.quader(x - r0 * 1.1, y - .135 * g, cz - r0 * 1.1, x + r0 * 1.1, y - .12 * g, cz + r0 * 1.1, 'eisen', ohne='o')


def standrohr(b, y1, r=.045, z=.085, schellen=()):
    """Gerades Regenfallrohr mit Standrohr aus Guss; den Anschluss an die Rinne setzt das Haus"""
    b.dreh([(r * 1.35, 0), (r * 1.35, .55), (r * 1.55, .56), (r * 1.55, .60), (r, .61), (r, y1)], 0, z, 8, 'zink')
    for y in schellen:
        b.quader(-r * 1.25, y, 0, r * 1.25, y + .012, z + r * 1.25, 'zink', ohne='h')


def werkstatt():
    a = argumente()
    neuer_bausatz('mitteleuropa', a, WORTE)
    stoffe()
    K.foto('putzw', 'plastered_wall', 2.0, tint='wand', hell=.92, schmutz=.45, var=.06, streifen=.25, relief=.35, kante=.004, dichte=.55)       # Putz in der Hausfarbe: Laibungen, Gaubenwangen
    with ringsum(2.0):
        K.foto('fasche', 'plastered_wall', 2.0, hell=.80, farbe=(1., .985, .95), schmutz=.3, var=.03, streifen=.12, relief=.3, kante=.004, dichte=.8)   # weiß abgesetzte Putzbänder
    K.foto('stuck', 'Plaster001', 2.0, hell=.76, farbe=(1., .97, .90), schmutz=.9, var=.1, streifen=.5, relief=.3, kante=.007, patina=.25, dichte=.8)   # gestrichener Stuck
    K.foto('sand', 'sandstone_blocks_08', 2.4, hell=.50, farbe=(1.06, .96, .80), schmutz=.7, var=.1, streifen=.4, relief=.5, kante=.008, dichte=.85)  # Sandsteingewände der alten Portale
    with ringsum(2.0):
        K.foto('sockel', 'plastered_wall', 2.0, hell=.28, farbe=(1., .98, .94), schmutz=.85, var=.15, streifen=.5, moos=.45, relief=.6, kante=.006, dichte=.6)
    K.foto('klinker', 'Bricks085', 1.5, hoehe=.75, schmutz=.7, var=.1, streifen=.5, relief=1.2, kante=.004, dreck=(.03, .025, .022), dichte=.6)
    K.foto('dachz', 'clay_roof_tiles_03', 1.1, schmutz=.4, var=.1, streifen=.15, relief=1.4, kante=0, farbe=(.92, .80, .74), dichte=.6)
    K.foto('beton', 'Concrete034', 2.2, hoehe=1.1, hell=.44, schmutz=.75, var=.12, streifen=.6, relief=.5, kante=.006, dichte=.5)
    K.foto('holz', 'Wood051', .8, schmutz=.5, var=.1, streifen=.2, relief=.6, kante=.004, dichte=.65)
    K.foto('altholz', 'weathered_planks', 1.6, farbe=(1.05, .86, .70), schmutz=.6, var=.12, streifen=.35, relief=1., kante=.005, dichte=.7)
    brettwand('tortuer', 'weathered_planks', 1.6, .15, (1.12, .86, .64), dichte=.65)
    K.farbton('tor', (.66, .65, .62), rau=.42, schmutz=.75, var=.05, dichte=.42)
    K.lack('rollo', 'PaintedWood009C', 1.1, tint=None, hell=.74, lamellen=.052, schmutz=.2, abrieb=0., dichte=1.35)
    K.farbton('pvc', (.82, .82, .80), rau=.38, schmutz=.5, var=.04, dichte=.7)
    K.farbton('anthrazit', (.050, .054, .058), rau=.45, schmutz=.45, var=.08, dichte=.6)
    K.farbton('stoff', (.92, .90, .84), rau=.85, tint='akzent', schmutz=.5, var=.12, dichte=.7)
    K.farbton('stoff_u', (.12, .11, .10), rau=.95, schmutz=.2, var=.1, dichte=.2)
    K.farbton('licht', (.95, .80, .52), rau=.25, schmutz=.2, var=.06, dichte=.8)
    K.farbton('russ', (.012, .011, .010), rau=.95, schmutz=0, var=.1, dichte=.4)
    k = K._neu('solar', None, .4)          # Solarzellen: fast schwarz, feines helles Raster
    gx = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .157)), .5)), .465, .5, 0, 1)
    gy = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .157 * SIN)), .5)), .465, .5, 0, 1)
    k.fertig(k.mix(k.math('MAXIMUM', gx, gy), (.010, .016, .04), (.16, .18, .21)), .14, None, glas=.7)
    fuellung('tuer_a', [(-.37, .16, .05, .86), (-.37, 1.00, .05, 1.88)], dichte=.7)
    fuellung('tuer_g', [(s * .56 if s < 0 else .10, y0, -.10 if s < 0 else .56, y1) for s in (-1, 1) for y0, y1 in ((.14, .74), (.88, 1.70))], hell=.58, dichte=.7)
    fuellung('tuer_s', [(-.36, .18, .36, .80), (-.36, .94, -.05, 1.92), (.05, .94, .36, 1.92)], tint=None, hell=.20, farbe=(1.25, .92, .62), tex='Wood051', breite=.8, dichte=.75)
    fuellung('front', [(-1.10, .08, -.63, .40), (-.55, .08, -.08, .40)], dichte=.75)
    fuellung('front_n', [(-1.10, .08, -.63, .40), (-.55, .08, -.10, .40), (.10, .08, .55, .40), (.63, .08, 1.10, .40)], dichte=.75)
    auslage('brot', 'brot', (-1.165, .56, -.005, 2.18)); auslage('buecher', 'buecher', (-1.165, .20, -.005, 2.26)); auslage('gast', 'gast', (-.65, .50, .65, 1.94))
    auslage('gast_l', 'gast', (-1.165, .56, -.05, 2.18)); auslage('gast_r', 'gast', (1.165, .56, .05, 2.18)); auslage('dosen_l', 'dosen', (-1.165, .20, -.045, 2.26)); auslage('dosen_r', 'dosen', (1.165, .20, .045, 2.26))   # namenlose Schaufenster: rechts gespiegelt
    k = K._neu('vglas', None, .3)          # Glas des Vordachs: grünliche Scheibe, durch die nichts zu sehen ist
    k.fertig(k.mix(k.spanne(k.rauschen(2.5, 3), .3, .7), (.66, .73, .71), (.80, .85, .83)), .22, None, glas=.25)
    # Schilder der drei Vorlagen: Zeile im Schriftbogen, Feld auf dem Teil, Grund, Schrift
    GOLD = (.78, .60, .24)
    schild('sch_a', 0, -.98, 2.625, 1.96, .245, (.20, .075, .028), GOLD, rand=.010)            # BÄCKEREI auf der alten Holzfront
    schild('sch_b', 2, -.98, 2.68, 1.96, .245, (.045, .050, .054), (.86, .85, .80))              # BUCHHANDLUNG auf der neuen Front
    schild('sch_g', 7, -.80, 2.13, 1.60, .20, (.70, .64, .50), (.10, .055, .028))                 # GASTHOF, gemalt auf hellem Putzfeld
    schild('ausl', 7, .27, 2.095, .56, .07, (.025, .060, .035), GOLD, achse='z')
    schild('ausl_r', 7, .83, 2.095, -.56, .07, (.025, .060, .035), GOLD, achse='z')
    bauteile()
    pruefen(a)
    kacheln()
    REIHE[:] = list(K.teile)
    fertigen()
    schreiben()


W, H, T = 1.0, 1.24, .13                   # Sprossenfenster der alten Häuser
L = bogen('gerade', -W / 2, W / 2, 0, H)
LW = W / 2 + .01                           # Breite eines Ladenflügels
FAS = [(.105, 0), (.105, .009), (0, .009), (0, -T)]
DORF = ['dorf', 'dorf_bl', 'brett']        # Fensterfamilien mit Klappläden
HANDEL = ['handel_d', 'handel_f']          # Geschäftshäuser: alte Fenster oben, Läden über die ganze Front (dazu handel_g: Stuckhaus mit Läden)
GRUENDER = ['gruender', 'gruender2']


def altfenster(name, links, rechts, ladenbau=laden, **meta):
    """Sprossenfenster in Putzlaibung mit zwei Klappläden. links, rechts: auf oder zu"""
    b = K.teil(name, 'og', loch=L, sitz=.92, **meta)
    b.laibung(L, T, 'putzw')
    bank(b, W, T)
    if links != 'zu' or rechts != 'zu':
        b.fenster(L, T, 'rahmen', 'glas', nx=2, ny=3, rb=.065, sb=.024)
    for s, zust in ((-1, links), (1, rechts)):
        if zust == 'auf':
            x0, x1 = sorted((s * (W / 2 + .015), s * (W / 2 + LW + .015)))
            ladenbau(b, x0, x1, 0, H)
        else:
            x0, x1 = sorted((s * .003, s * (W / 2 - .004)))
            ladenbau(b, x0, x1, .012, H - .008, z0=-.07)
    return b


def gruender(name, h, giebel, **meta):
    """Hohes Fenster mit Stuckrahmen, Bank auf Konsolen, Brüstungsfeld, Verdachung oder flachem Giebel"""
    w = 1.02
    Lg = bogen('gerade', -w / 2, w / 2, 0, h)
    b = K.teil(name, 'og', loch=Lg, sitz=.62, **meta)
    b.zug([(.15, 0), (.15, .04), (.05, .04), (.022, .016), (0, .016), (0, -.16)], Lg, 'stuck')
    bank(b, w, .16, aus=.11, dick=.09, ueber=.20, mat='stuck')
    for s in (-1, 1):
        x = s * (w / 2 + .06)
        b.quader(x - .055, -.27, 0, x + .055, -.09, .08, 'stuck', ohne='ho')
    b.quader(-w / 2 + .10, -.50, 0, w / 2 - .10, -.15, .02, 'stuck', ohne='h')
    tfenster(b, Lg, .16)
    hw, y = w / 2 + .23, h + .15
    if not giebel:
        b.profil([(0, y), (.036, y), (.036, y + .04), (.10, y + .075), (.15, y + .085), (.15, y + .11), (0, y + .12)], -hw, hw, 'stuck', enden=True)
        for s in (-1, 1):
            x = s * (hw - .075)
            b.quader(x - .04, y - .12, .04, x + .04, y + .04, .095, 'stuck', ohne='ho')
        return b
    b.profil([(0, y), (.06, y), (.13, y + .03), (.13, y + .05), (0, y + .05)], -hw, hw, 'stuck', enden=True)
    yg, st, d = y + .05, .16, .055
    b.flaeche([(-hw + .04, yg, .09), (hw - .04, yg, .09), (0, yg + st - d, .09)], 'stuck')   # Feld nur 4 cm hinter dem Rahmen, sonst wird es ein schwarzer Schlitz
    for s in (-1, 1):
        A, B, C, D = (s * hw, yg), (0, yg + st - d), (0, yg + st), (s * hw, yg + d)
        for q in ([(*A, .13), (*B, .13), (*C, .13), (*D, .13)], [(*D, .13), (*C, .13), (*C, 0), (*D, 0)], [(*B, .13), (*A, .13), (*A, .09), (*B, .09)]):   # Stirn, Oberseite, Unterseite der Schräge
            b.flaeche(q if s < 0 else q[::-1], 'stuck')
    return b


def tuerlaibung(b, w, h, t, mat, breit=.12, vor=.02, L=None, laib=None):
    """Glattes Gewände um eine Tür, unten offen"""
    L = L or bogen('gerade', -w / 2, w / 2, 0, h)
    b.zug([(breit, 0), (breit, vor), (0, vor), (0, -t)], L[1:] + L[:1], mat, zu=False)
    b.viereck((-w / 2, .003, vor), (w / 2, .003, vor), (w / 2, .003, -t), (-w / 2, .003, -t), 'stein')


def bauteile():
    # ---------- Musterteile: Geranienkästen, Markise; dazu das Musterblatt der weiteren Schilder und Auslagen. Sie werden mitgebacken, aber nicht aufgestellt ----------
    for i, (bl, saat) in enumerate(((('bl_rot',), 5), (('bl_rosa', 'bl_weiss', 'bl_rosa'), 17), (('bl_rot', 'bl_rot', 'bl_weiss'), 29))):
        geranien(K.teil('muster_ger%d' % (i + 1), 'dach'), -W / 2 + .02, W / 2 - .02, -.005, .055, saat, bl)
    b = K.teil('muster_markise', 'dach')
    MX, MZ, M0, M1 = 1.09, .95, 2.36, 2.14
    b.quader(-MX, M0 - .10, 0, MX, M0, .11, 'alu', ohne='h')
    with nah(b):
        b.viereck((-MX, M1, MZ), (MX, M1, MZ), (MX, M0 - .03, .11), (-MX, M0 - .03, .11), 'stoff')
        b.viereck((MX, M1, MZ), (-MX, M1, MZ), (-MX, M0 - .034, .11), (MX, M0 - .034, .11), 'stoff_u')
        for x in (-MX + .10, MX - .10):
            stange(b, (x, M0 - .09, .08), (x, M1 - .015, MZ - .02), .028, 'alu')
    RE(b, -MX, M1 - .19, MX, M1, MZ, 'stoff'); b.viereck((MX, M1 - .19, MZ - .003), (-MX, M1 - .19, MZ - .003), (-MX, M1, MZ - .003), (MX, M1, MZ - .003), 'stoff_u')
    GOLD, WEISS, CREME = (.78, .60, .24), (.86, .85, .80), (.74, .69, .56)
    m = K.teil('muster', 'dach')
    for i, (n, zeile, grund, schrift, rand) in enumerate((('s_metz', 6, (.24, .020, .018), CREME, .010), ('s_cafe', 5, (.028, .055, .038), GOLD, .010), ('s_wein', 8, (.12, .014, .022), GOLD, .010),
                                                  ('s_apo', 1, WEISS, (.55, .012, .014), 0), ('s_fris', 3, (.62, .58, .50), (.030, .028, .028), 0), ('s_blum', 4, (.055, .12, .045), WEISS, 0), ('s_opt', 9, (.030, .075, .16), WEISS, 0), ('s_bist', 10, (.10, .028, .022), CREME, .010), ('s_hot', 11, (.030, .050, .075), GOLD, .010),
                                                  ('s_pizz', 16, (.045, .10, .055), CREME, .010), ('s_sport', 17, (.60, .58, .54), (.030, .06, .17), 0), ('s_bar', 18, (.14, .040, .018), CREME, .010), ('s_foto', 19, (.075, .078, .085), WEISS, 0))):
        y = 4. + i * .35
        schild(n, zeile, -.98, y, 1.96, .245, grund, schrift, rand=rand)
        RE(m, -.98, y, .98, y + .245, 0, n)
    hausnummern(WORTE, [*range(12, 16), *range(24, 32)], ['eg_tuer_n', 'eg_tuer_m', 'eg_tuer_d', 'eg_tuer_alt'])
    for i, (n, art) in enumerate((('dosen', 'dosen'), ('friseur', 'friseur'), ('blumen', 'blumen'), ('wurst', 'wurst'), ('flaschen', 'flaschen'), ('gast_m', 'gast'), ('sport_m', 'sport'), ('brillen', 'brillen'))):
        y0 = .18 if n in ('dosen', 'friseur', 'blumen', 'sport_m', 'brillen') else .50                                                      # so hoch wie das Glas der Vorlage: sonst rutschen die Regalböden
        fe = (-6. + i * 2.4, y0, -4. + i * 2.4, 2.0 if y0 < .2 else 1.94); auslage(n, art, fe, glas=(1.16, 2.06) if y0 < .2 else (1.16, 1.62)); RE(m, *fe, 0, n)

    # ---------- Obergeschoss, Familie Dorf: Sprossenfenster mit Klappläden, mit und ohne Geranien (Kästen nur an offenen Fenstern) ----------
    altfenster('og_dorf_a', 'auf', 'auf', familie='dorf', gewicht=4.6, bis=5)
    altfenster('og_dorf_zu', 'zu', 'zu', familie='dorf', gewicht=.8)
    altfenster('og_dorf_halb', 'zu', 'auf', familie='dorf', gewicht=.7)
    verbund('og_dorf_bl1', ['og_dorf_a', 'muster_ger1'], familie='dorf_bl', gewicht=2.2, bis=5)
    verbund('og_dorf_bl2', ['og_dorf_a', 'muster_ger3'], familie='dorf_bl', gewicht=1.4)
    verbund('og_dorf_ohne', ['og_dorf_a'], flach=False, familie='dorf_bl', gewicht=.5)
    altfenster('og_brett_a', 'auf', 'auf', ladenbau=bretterladen, familie='brett', gewicht=2.6, bis=3)
    verbund('og_brett_bl', ['og_brett_a', 'muster_ger2'], familie='brett', gewicht=1.2)
    # Geschäftshäuser: oben dieselben Fenster, unten Läden über die ganze Hausbreite (eigene Familien, damit nicht jedes Haus Läden bekommt)
    verbund('og_hd_a', ['og_dorf_a'], flach=False, familie='handel_d', gewicht=2.3)
    verbund('og_hd_halb', ['og_dorf_halb'], flach=False, familie='handel_d', gewicht=.3)

    # niedriges Stubenfenster für gedrückte Geschosse (unter 2,4 m): damit bleibt auch dort keine Wand leer
    WK, HK = .84, .74
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)
    b = K.teil('og_klein', 'og', loch=LK, sitz=.86, familie='dorf', gewicht=.05)
    b.zug(FAS, LK, 'fasche'); bank(b, WK, T, ueber=.109)
    b.fenster(LK, T, 'rahmen', 'glas', nx=2, ny=2, rb=.06, sb=.024)
    for n, f in (('og_klein_b', 'dorf_bl'), ('og_klein_c', 'brett'), ('og_klein_d', 'fasche'), ('og_klein_e', 'neu'), ('og_klein_f', 'handel_d'), ('og_klein_g', 'handel_f')):
        verbund(n, ['og_klein'], flach=False, familie=f, gewicht=.05)

    # ---------- Familie Fasche: ohne Läden, mit weißem Putzband ringsum ----------
    b = K.teil('og_fasche_a', 'og', loch=L, sitz=.92, gewicht=3., familie='fasche', bis=6)
    b.zug(FAS, L, 'fasche'); bank(b, W, T, ueber=.109)
    b.fenster(L, T, 'rahmen', 'glas', nx=2, ny=3, rb=.065, sb=.024)
    verbund('og_fasche_bl', ['og_fasche_a', 'muster_ger2'], familie='fasche', gewicht=.5)
    verbund('og_hf_a', ['og_fasche_a'], flach=False, familie='handel_f', gewicht=1.9)
    verbund('dg_giebel', ['og_fasche_a'], rolle='dg', flach=False, familie=None, bis=None, gewicht=2)                    # Fenster im Giebeldreieck: schlicht, auch an den Stuckhäusern
    verbund('dg_giebel_k', ['og_klein'], rolle='dg', flach=False, familie=None, gewicht=1)

    # ---------- Familie Neu: Kunststofffenster ohne Sprossen, Rollladenkasten, Blechbank ----------
    WN, HN, TN = 1.30, 1.28, .17
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)
    for name, gewicht, anteil in (('og_neu_a', 1.5, .0), ('og_neu_halb', .65, .42), ('og_neu_zu', .25, 1.)):   # Nachkrieg: höchstens jedes sechste Haus
        b = K.teil(name, 'og', loch=LN, sitz=.90, gewicht=gewicht, familie='neu', ab=2)
        b.laibung(LN, TN, 'putzw')
        bank(b, WN, TN, aus=.04, dick=.032, ueber=.03, mat='alu')
        if anteil < 1:
            b.fenster(LN, TN, 'pvc', 'glas', nx=2, ny=1, rb=.085)
        rollladen(b, WN, HN, TN, anteil)
    gruender('og_gr_a', 1.44, False, gewicht=.9, familie='gruender', ab=3)
    gruender('og_gr_giebel', 1.35, True, gewicht=.5, familie='gruender2', ab=3)
    verbund('og_hg_a', ['og_gr_a'], flach=False, familie='handel_g', gewicht=.5)

    # ---------- Familie Scheune: Heutor und Lüftungsfenster in der Bretterwand ----------
    WS, HS = 1.15, 1.42
    LS = bogen('gerade', -WS / 2, WS / 2, 0, HS)
    b = K.teil('og_heutor', 'og', loch=LS, sitz=.42, gewicht=.30, familie='scheune', bis=2)
    b.zug([(.10, 0), (.10, .035), (0, .035), (0, -.05)], LS, 'altholz')
    b.scheibe(LS, -.05, 'tortuer')
    for y in (.18, HS - .30):
        b.quader(-WS / 2 + .03, y, -.05, WS / 2 - .03, y + .11, -.015, 'altholz', ohne='h')
    balken_schraeg(b, (-WS / 2 + .10, .31, -.035), (WS / 2 - .10, HS - .32, -.035), .06, 'altholz', u=(0, 0, 1))
    tuergriff(b, WS / 2 - .12, .74, -.05)
    WL, HL = .78, .60
    LL = bogen('gerade', -WL / 2, WL / 2, 0, HL)
    b = K.teil('og_luke', 'og', loch=LL, sitz=1.0, gewicht=.45, familie='scheune')
    b.zug([(.09, 0), (.09, .03), (0, .03), (0, -.12)], LL, 'altholz')
    b.scheibe(LL, -.12, 'dunkel')
    for i in range(1, 6):                   # Lüftungslatten
        x = -WL / 2 + WL * i / 6
        b.quader(x - .026, 0, -.05, x + .026, HL, -.02, 'altholz', ohne='hou')

    # ---------- Balkonachse: Fenstertür, Betonplatte, Geländer aus Flachstäben ----------
    WT, HT = .92, 2.08
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('og_balkon', 'og', loch=LT, sitz=.08, gewicht=1, balkon=1)
    b.laibung(LT, .17, 'putzw')
    b.fenster(LT, .17, 'pvc', 'glas', nx=1, ny=1, rb=.085)
    BX, BZ, BO = 1.05, .95, -.035
    b.profil([(0, BO - .15), (BZ - .02, BO - .15), (BZ, BO - .13), (BZ, BO - .012), (BZ - .012, BO), (0, BO)], -BX, BX, 'beton', enden=True)
    YH, ZG = BO + .98, BZ - .05
    b.quader(-BX + .02, YH - .04, ZG - .025, BX - .02, YH, ZG + .025, 'eisen')
    b.quader(-BX + .02, BO + .08, ZG - .012, BX - .02, BO + .11, ZG + .012, 'eisen', ohne='lr')
    for i in range(1, 15):
        x = -BX + .045 + i * (2 * BX - .09) / 15
        b.quader(x - .014, BO + .11, ZG - .005, x + .014, YH - .04, ZG + .005, 'eisen', ohne='ou')
    for s in (-1, 1):
        x = s * (BX - .045)
        b.quader(x - .02, BO, ZG - .02, x + .02, YH - .04, ZG + .02, 'eisen', ohne='ou')
        with nah(b):
            b.quader(x - .025, YH - .04, .0, x + .025, YH, ZG - .025, 'eisen', ohne='hv')
            b.quader(x - .012, BO + .08, .0, x + .012, BO + .11, ZG - .012, 'eisen', ohne='hv')
            for i in range(1, 7):
                z = i * (ZG - .02) / 7
                b.quader(x - .005, BO + .11, z - .014, x + .005, YH - .04, z + .014, 'eisen', ohne='ou')
    verbund('og_balkon_bl', ['og_balkon', ('muster_ger1', (-.50, YH - .02, ZG - .03)), ('muster_ger3', (.50, YH - .02, ZG - .03))], gewicht=1)

    # ---------- Erdgeschoss: Fenster ----------
    WE, HE = 1.10, 1.26
    LE = bogen('gerade', -WE / 2, WE / 2, 0, HE)
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=LE, sitz=.98, gewicht=5, familien=['fasche', *GRUENDER])   # das Fenster mit Putzband gehört zu den Häusern ohne Läden: an Dorfhäusern stehen unten dieselben Fenster wie oben
    b.zug(FAS, LE, 'fasche'); bank(b, WE, T, ueber=.109)
    b.fenster(LE, T, 'rahmen', 'glas', nx=2, ny=2, rb=.065, sb=.024)
    verbund('eg_fenster_k', ['og_klein'], rolle='eg', flach=False, art='fenster', sitz=.80, familie=None, gewicht=.7, bis=2)
    verbund('eg_fenster_l', ['og_dorf_a'], rolle='eg', flach=False, art='fenster', sitz=.95, familie=None, bis=None, gewicht=5, familien=['dorf', 'dorf_bl'])
    verbund('eg_fenster_hd', ['og_dorf_a'], rolle='eg', flach=False, art='fenster', sitz=.95, familie=None, bis=None, gewicht=.35, familien=['handel_d'])      # im Geschäftshaus selten: dort stehen Schaufenster
    verbund('eg_fenster_hf', ['eg_fenster'], flach=False, gewicht=.35, familien=['handel_f', 'handel_g'])
    verbund('eg_fenster_bl', ['og_dorf_a', 'muster_ger1'], rolle='eg', flach=False, art='fenster', sitz=.95, familie=None, bis=None, gewicht=4, familien=['dorf_bl'])
    verbund('eg_fenster_br', ['og_brett_a'], rolle='eg', flach=False, art='fenster', sitz=.95, familie=None, bis=None, gewicht=7, familien=['brett'])
    verbund('eg_fenster_n', ['og_neu_a'], rolle='eg', flach=False, art='fenster', sitz=.92, familie=None, ab=None, gewicht=4.5, familien=['neu'])
    verbund('eg_fenster_nh', ['og_neu_halb'], rolle='eg', flach=False, art='fenster', sitz=.92, familie=None, ab=None, gewicht=3, familien=['neu'])

    # ---------- Haustüren ----------
    # a) Dorf: Holztür mit Füllungen, gemauertes Gewände, Ziegelvordach auf zwei Streben
    WD, HD = .98, 2.04
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=1.6, boden=1, bis=5, familien=[*DORF, 'fasche', *HANDEL])
    tuerlaibung(b, WD, HD, .20, 'fasche', .11, .012); sockelstuecke(b, WD, .14, .11)
    b.scheibe(LD, -.18, 'tuer_s')
    b.zug([(0, -.15), (-.05, -.15), (-.05, -.18)], LD[1:] + LD[:1], 'holz', zu=False)
    tuergriff(b, .38, 1.02, -.18)
    stufe(b, WD + .22, .34, .14)
    VX, VZ, V0, V1, VD = .80, .78, 2.36, 2.13, .07                                                                    # Vordach: halbe Breite, Tiefe, Höhe an der Wand und vorn, Dicke
    with nah(b):
        b.viereck((-VX, V1, VZ), (VX, V1, VZ), (VX, V0, 0), (-VX, V0, 0), 'dachz')
        b.viereck((VX, V1 - VD, VZ), (-VX, V1 - VD, VZ), (-VX, V0 - VD, 0), (VX, V0 - VD, 0), 'holz')
        for s in (-1, 1):
            q = [(s * VX, V1 - VD, VZ), (s * VX, V0 - VD, 0), (s * VX, V0, 0), (s * VX, V1, VZ)]
            b.flaeche(q if s > 0 else q[::-1], 'holz')
            x = s * (VX - .09)
            b.quader(x - .035, 1.62, 0, x + .035, V0 - VD - .02, .07, 'holz', ohne='h')                                # Wandholz, Pfette, Strebe
            balken_schraeg(b, (x, 1.70, .06), (x, V1 - VD - .02 + .10 * (V0 - V1) / VZ, VZ - .12), .06, 'holz')
        b.quader(-VX, V1 - VD - .075, VZ - .15, VX, V1 - VD + .005, VZ - .08, 'holz')
    RE(b, -VX, V1 - VD, VX, V1, VZ, 'holz')

    # b) Siedlung: Kunststofftür mit Glasstreifen und Seitenteil, Glasvordach an Zugstäben, Briefkasten, Leuchte, Hausnummer
    b = K.teil('eg_tuer_n', 'eg', art='tuer', loch=bogen('gerade', -.68, .68, 0, 2.12), sitz=.12, gewicht=1., boden=1, familien=['neu', 'fasche'])
    LX = bogen('gerade', -.68, .68, 0, 2.12)
    tuerlaibung(b, 1.36, 2.12, .20, 'putzw', .03, .004); sockelstuecke(b, 1.36, .12, .03)
    b.quader(-.68, 0, -.20, .30, 2.12, -.15, 'anthrazit', ohne='hlrou')
    b.scheibe([(.36, .07), (.62, .07), (.62, 2.05), (.36, 2.05)], -.17, 'glas')
    for x0, x1, y0, y1 in ((.30, .36, 0, 2.12), (.62, .68, 0, 2.12), (.36, .62, 0, .07), (.36, .62, 2.05, 2.12)):
        RE(b, x0, y0, x1, y1, -.15, 'anthrazit')
    for i in range(3):                      # drei quadratische Fenster im Türblatt
        y = .92 + i * .36
        b.quader(-.42, y, -.15, -.16, y + .26, -.142, 'alu', ohne='h'); RE(b, -.40, y + .02, -.18, y + .24, -.138, 'glas')
    stange(b, (.22, .70, -.10), (.22, 1.45, -.10), .03, 'alu', n=6)
    b.quader(.21, .76, -.15, .23, .79, -.10, 'alu', ohne='hv'); b.quader(.21, 1.36, -.15, .23, 1.39, -.10, 'alu', ohne='hv')
    stufe(b, 1.42, .55, .12, 'beton')
    b.quader(.76, .98, 0, 1.06, 1.38, .11, 'alu', ohne='h'); b.quader(.78, 1.27, .11, 1.04, 1.31, .118, 'anthrazit', ohne='h')   # Briefkasten
    b.quader(-1.00, 1.55, 0, -.88, 1.83, .07, 'licht', ohne='h'); b.quader(-1.01, 1.83, 0, -.87, 1.85, .08, 'alu', ohne='h')
    with nah(b):
        b.viereck((-1., 2.248, .96), (1., 2.248, .96), (1., 2.248, 0), (-1., 2.248, 0), 'vglas'); b.viereck((1., 2.232, .96), (-1., 2.232, .96), (-1., 2.232, 0), (1., 2.232, 0), 'vglas')
        b.quader(-1.025, 2.222, .955, 1.025, 2.256, .985, 'alu', ohne='h')          # die Scheibe liegt in einem schmalen Rahmen
        for s in (-1, 1):
            x0, x1 = sorted((s * 1.025, s * .995)); b.quader(x0, 2.222, 0, x1, 2.256, .955, 'alu', ohne='hv')
        for s in (-1, 1):
            stange(b, (s * .74, 2.37, .01), (s * .74, 2.245, .80), .016, 'alu', n=3)
        b.quader(-.995, 2.248, 0, .995, 2.290, .025, 'alu', ohne='hulr')
        for s in (-1, 1):
            b.quader(s * .70 - .02, 2.150, 0, s * .70 + .02, 2.221, .93, 'alu', ohne='h'); b.quader(s * .70 - .05, 2.02, 0, s * .70 + .05, 2.221, .012, 'alu', ohne='h')


    # b2) Siedlungshaus der Sechziger: Holztür mit schmalem Glas, daneben Glasbausteine, darüber eine Betonplatte
    LM = bogen('gerade', -.74, .74, 0, 2.16)
    b = K.teil('eg_tuer_m', 'eg', art='tuer', loch=LM, sitz=.12, gewicht=1.6, boden=1, familien=['neu', 'fasche'])
    tuerlaibung(b, 1.48, 2.16, .20, 'putzw', .03, .004); sockelstuecke(b, 1.48, .12, .03, y0=0.)
    RE(b, -.74, 0, .26, 2.16, -.16, 'holz')
    for x0, x1, y0, y1, o in ((-.74, -.67, 0, 2.16, 'hlou'), (.19, .26, 0, 2.16, 'hou'), (-.67, .19, 2.09, 2.16, 'hlro')):
        b.quader(x0, y0, -.16, x1, y1, -.125, 'holz', ohne=o)
    b.quader(-.52, .50, -.16, -.24, 1.92, -.150, 'alu', ohne='h'); RE(b, -.50, .52, -.26, 1.90, -.146, 'glas')
    RE(b, .26, 0, .74, 2.16, -.150, 'beton')
    for i in range(2):
        for j in range(10):                 # Glasbausteine im Betonraster
            x, y = .305 + i * .200, .075 + j * .205
            RE(b, x, y, x + .186, y + .19, -.144, 'glas')
    tuergriff(b, .08, 1.02, -.16)
    stufe(b, 1.90, .70, .14, 'beton')
    b.quader(-1.02, 1.62, 0, -.90, 1.84, .09, 'licht', ohne='h')
    with nah(b):
        b.quader(-1.05, 2.36, 0, 1.05, 2.47, .95, 'beton', ohne='h'); b.quader(-1.06, 2.455, 0, 1.06, 2.485, .965, 'zink', ohne='hu')

    # b3) weiße Kunststofftür mit Sprossenglas, flaches Zinkdach auf zwei Bügeln
    b = K.teil('eg_tuer_w', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=1.4, boden=1, familien=['neu', 'fasche'])
    tuerlaibung(b, WD, HD, .20, 'putzw', .03, .004); sockelstuecke(b, WD, .14, .03, y0=0.)
    b.scheibe(LD, -.18, 'pvc')
    b.zug([(0, -.15), (-.05, -.15), (-.05, -.18)], LD[1:] + LD[:1], 'pvc', zu=False)
    for y0, y1 in ((.16, .50), (.60, .94), (1.06, 1.88)):
        b.quader(-.33, y0, -.18, .33, y1, -.168, 'pvc', ohne='h')
    RE(b, -.28, 1.11, .28, 1.83, -.163, 'glas')
    b.quader(-.012, 1.11, -.163, .012, 1.83, -.153, 'pvc', ohne='hou'); b.quader(-.28, 1.458, -.163, .28, 1.482, -.153, 'pvc', ohne='hlr')
    tuergriff(b, -.39, 1.02, -.18)
    stufe(b, WD + .30, .40, .14)
    leuchte(b, .80, 1.72)
    b.quader(-.98, 1.02, 0, -.68, 1.40, .10, 'pvc', ohne='h'); b.quader(-.95, 1.29, .10, -.71, 1.33, .108, 'anthrazit', ohne='h')
    with nah(b):
        b.quader(-.82, 2.26, 0, .82, 2.31, .72, 'zink', ohne='h')
        for s in (-1, 1):
            stange(b, (s * .62, 1.98, .01), (s * .62, 2.26, .60), .022, 'eisen', n=4)

    # c) Altstadt: Rundbogenportal aus Sandstein mit Kämpfer- und Schlussstein, zwei Türflügel aus Eiche
    WP, HP = 1.10, 1.62
    LP = bogen('rund', -WP / 2, WP / 2, 0, HP, n=10)
    b = K.teil('eg_tuer_s', 'eg', art='tuer', loch=LP, sitz=.12, gewicht=1., boden=1, ab=2, familien=[*DORF, 'fasche', *GRUENDER, *HANDEL, 'handel_g'])
    b.zug([(.19, 0), (.19, .05), (.045, .05), (0, .012), (0, -.26)], LP[1:] + LP[:1], 'sand', zu=False)
    b.viereck((-WP / 2, .003, .05), (WP / 2, .003, .05), (WP / 2, .003, -.26), (-WP / 2, .003, -.26), 'stein')
    b.scheibe(LP, -.24, 'tortuer')
    b.quader(-.03, 0, -.24, .03, HP + WP / 2 - .02, -.205, 'altholz', ohne='hou')
    for s in (-1, 1):
        b.quader(s * (WP / 2 + .095) - .115, HP - .05, 0, s * (WP / 2 + .095) + .115, HP + .06, .075, 'sand', ohne='h')     # Kämpfer
        b.quader(s * (WP / 2 + .095) - .115, 0, 0, s * (WP / 2 + .095) + .115, .30, .075, 'sand', ohne='hu')                # Fußstein
        x0, x1 = sorted((s * .05, s * (WP / 2 - .03)))
        for y in (.22, 1.36):
            b.quader(x0, y, -.24, x1, y + .05, -.228, 'eisen', ohne='h')                                                  # Langbänder
    b.flaeche([(-.075, HP + WP / 2 - .01, .085), (.075, HP + WP / 2 - .01, .085), (.105, HP + WP / 2 + .21, .085), (-.105, HP + WP / 2 + .21, .085)], 'sand')
    for s in (-1, 1):
        q = [(s * .075, HP + WP / 2 - .01, .085), (s * .075, HP + WP / 2 - .01, 0), (s * .105, HP + WP / 2 + .21, 0), (s * .105, HP + WP / 2 + .21, .085)]
        b.flaeche(q if s > 0 else q[::-1], 'sand')
    b.viereck((-.105, HP + WP / 2 + .21, .085), (.105, HP + WP / 2 + .21, .085), (.105, HP + WP / 2 + .21, 0), (-.105, HP + WP / 2 + .21, 0), 'sand')
    tuergriff(b, .12, 1.02, -.24)
    stufe(b, WP + .38, .36, .12, 'sand')
    leuchte(b, .93, 1.72)

    # d) Dorf: lackierte Tür mit Lichtausschnitt unter kleinem Giebeldach mit Zinkdeckung
    b = K.teil('eg_tuer_d', 'eg', art='tuer', loch=LD, sitz=.14, gewicht=1.2, boden=1, bis=5, familien=[*DORF, 'fasche', *HANDEL])
    tuerlaibung(b, WD, HD, .20, 'fasche', .11, .012); sockelstuecke(b, WD, .14, .11)
    b.scheibe(LD, -.18, 'tuer_a')
    b.quader(.13, .28, -.18, .33, 1.86, -.166, 'lack', ohne='h'); RE(b, .16, .31, .30, 1.83, -.161, 'glas')
    b.zug([(0, -.15), (-.05, -.15), (-.05, -.18)], LD[1:] + LD[:1], 'rahmen', zu=False)
    tuergriff(b, -.38, 1.02, -.18)
    stufe(b, WD + .22, .34, .14)
    DX, DZ, D0, D1 = .72, .66, 2.10, 2.35
    with nah(b):
        for s in (-1, 1):
            q = [(s * DX, D0, DZ), (0, D1, DZ), (0, D1, 0), (s * DX, D0, 0)]
            b.flaeche(q if s < 0 else q[::-1], 'zink')
            q = [(s * DX, D0 - .045, DZ), (0, D1 - .045, DZ), (0, D1 - .045, 0), (s * DX, D0 - .045, 0)]
            b.flaeche(q[::-1] if s < 0 else q, 'rahmen')
            q = [(s * DX, D0 - .045, DZ), (s * DX, D0 - .045, 0), (s * DX, D0, 0), (s * DX, D0, DZ)]
            b.flaeche(q if s > 0 else q[::-1], 'zink')
            x = s * (DX - .11)                # geschweifte Konsole
            pz = [(0, D0 + .0), (.50, D0 + .0), (.50, D0 - .06), (.26, D0 - .14), (.10, D0 - .30), (.07, D0 - .48), (0, D0 - .50)]
            for dx in (-.028, .028):
                q = [(x + dx, y, z) for z, y in pz]
                b.flaeche(q if dx > 0 else q[::-1], 'rahmen')
            for (za, ya), (zb, yb) in zip(pz[1:], pz[2:]):
                b.viereck((x - .028, yb, zb), (x + .028, yb, zb), (x + .028, ya, za), (x - .028, ya, za), 'rahmen')
    b.flaeche([(-DX, D0 - .05, DZ), (0, D1 - .05, DZ), (0, D1 + .005, DZ), (-DX, D0 + .005, DZ)], 'rahmen'); b.flaeche([(0, D1 - .05, DZ), (DX, D0 - .05, DZ), (DX, D0 + .005, DZ), (0, D1 + .005, DZ)], 'rahmen')


    # e) Gründerzeit: zweiflügelige Füllungstür mit Oberlicht im Stuckrahmen, Schlussstein, ohne Vordach
    WA, HA, YK = 1.28, 2.24, 1.84
    LA = bogen('gerade', -WA / 2, WA / 2, 0, HA)
    b = K.teil('eg_tuer_alt', 'eg', art='tuer', loch=LA, sitz=.10, gewicht=2, boden=1, ab=3, familien=[*GRUENDER, 'fasche', 'handel_f', 'handel_g'])
    b.zug([(.14, 0), (.14, .045), (.045, .045), (.02, .016), (0, .016), (0, -.22)], LA[1:] + LA[:1], 'stuck', zu=False)
    b.scheibe(bogen('gerade', -WA / 2, WA / 2, 0, YK), -.20, 'tuer_g'); b.scheibe(bogen('gerade', -WA / 2, WA / 2, YK, HA), -.21, 'glas')
    b.quader(-WA / 2, YK - .05, -.20, WA / 2, YK + .05, -.15, 'lack', ohne='hlr'); b.quader(-.03, 0, -.20, .03, YK - .05, -.175, 'lack', ohne='hou')
    for x in (-.21, 0, .21):
        b.quader(x - .014, YK + .05, -.21, x + .014, HA, -.195, 'lack', ohne='hou')
    tuergriff(b, .10, 1.0, -.20)
    b.viereck((-WA / 2, .003, 0), (WA / 2, .003, 0), (WA / 2, .003, -.20), (-WA / 2, .003, -.20), 'stein')
    stufe(b, WA + .28, .36, .10)
    b.quader(-.07, HA - .01, .03, .07, HA + .15, .085, 'stuck', ohne='h')

    # k) niedrige Brettertür: für gedrückte Erdgeschosse, Nebeneingänge, Schuppen
    WQ, HQ = .90, 1.76
    LQ = bogen('gerade', -WQ / 2, WQ / 2, 0, HQ)
    b = K.teil('eg_tuer_k', 'eg', art='tuer', loch=LQ, sitz=.04, gewicht=.35, boden=1, bis=2)
    tuerlaibung(b, WQ, HQ, .14, 'altholz', .10, .03); sockelstuecke(b, WQ, .04, .10)
    b.scheibe(LQ, -.12, 'tortuer')
    for y in (.22, 1.36):
        b.quader(-WQ / 2 + .04, y, -.12, WQ / 2 - .04, y + .10, -.095, 'altholz', ohne='h')
    balken_schraeg(b, (-WQ / 2 + .10, .34, -.105), (WQ / 2 - .10, 1.34, -.105), .05, 'altholz', u=(0, 0, 1))
    tuergriff(b, WQ / 2 - .10, .92, -.12)

    # ---------- Läden ----------
    # Ladenfronten füllen ihr Feld (rahmen=1): die Seite dehnt sie auf Feldbreite und Geschosshöhe, nebeneinander ergeben sie eine durchgehende Front mit durchlaufendem Schriftband.
    # Ein Geschäft ist ein Feld mit Namen und Tür und bis zu zwei namenlose Schaufenster daneben (neutral=1) in derselben Farbe. Läden stehen nur in den Geschäftshäusern (Familien handel_*).
    BF, HF, XO, YO = 2.6, 3.2, 1.21, 2.50                                         # Feldbreite, Feldhöhe, halbe Öffnung, Sturz
    LF = bogen('gerade', -XO, XO, 0, YO)
    P0, P1 = -1.165, -.005                                                          # Scheibe der Auslage: 1,16 m breit
    ZF = -.10                                                                       # Ebene der Rahmen hinter der Wand

    def altfront(b, schild):
        """Alte Holzfront: Pfeiler am Feldrand, Schriftbrett über die ganze Breite, Gesims mit Zinkabdeckung bis an die Decke"""
        for s in (-1, 1):
            x0, x1 = sorted((s * XO, s * BF / 2))
            b.quader(x0, 0, 0, x1, YO, .055, 'lack', ohne='hou'); b.quader(x0, 0, .055, x1, .22, .07, 'lack', ohne='hu')
        Y0, Y1 = YO + .125, YO + .37                                                # Schriftfeld
        b.quader(-BF / 2, YO, 0, BF / 2, 2.98, .06, 'lack', ohne='hvo')
        if schild:
            RE(b, -.98, Y0, .98, Y1, .062, schild)
            for x0, y0, x1, y1 in ((-BF / 2, YO, BF / 2, Y0), (-BF / 2, Y1, BF / 2, 2.98), (-BF / 2, Y0, -.98, Y1), (.98, Y0, BF / 2, Y1)):
                RE(b, x0, y0, x1, y1, .06, 'lack')
        else:
            RE(b, -BF / 2, YO, BF / 2, 2.98, .06, 'lack')
            for x0, x1 in ((-BF / 2 + .12, -.06), (.06, BF / 2 - .12)):               # zwei Füllungen statt der Schrift
                b.quader(x0, Y0, .06, x1, Y1, .068, 'lack', ohne='h')
        b.profil([(0, 2.97), (.075, 2.97), (.10, 3.0), (.16, 3.02), (.16, 3.06), (0, 3.06)], -BF / 2, BF / 2, 'lack', enden=True)
        b.viereck((-BF / 2, 3.06, .17), (BF / 2, 3.06, .17), (BF / 2, HF, 0), (-BF / 2, HF, 0), 'zink')
        b.quader(-BF / 2, 3.045, .16, BF / 2, 3.06, .17, 'zink', ohne='ho')
        for s in (-1, 1):
            q = [(s * BF / 2, 3.06, 0), (s * BF / 2, 3.06, .17), (s * BF / 2, HF, 0)]
            b.flaeche(q[::-1] if s > 0 else q, 'zink')

    def altfenster_laden(b, x0, x1, ware, pfosten=True):
        """Brüstung mit Füllungen, Auslage, Kämpfer und Oberlicht zwischen x0 und x1 (Scheibe 4,5 cm innerhalb)"""
        a, c = x0 + .045, x1 - .045
        b.quader(x0, .48, ZF, x1, .56, .035, 'lack', ohne='hlr')
        RE(b, a, .56, c, 2.18, -.08, ware)
        b.quader(a, 2.18, ZF, c, 2.24, .01, 'lack', ohne='hlr')
        RE(b, a, 2.24, c, 2.46, -.08, 'glas')
        for i in (1, 2):
            x = a + (c - a) * i / 3
            b.quader(x - .012, 2.24, -.08, x + .012, 2.46, -.06, 'lack', ohne='hou')
        b.quader(a, 2.46, ZF, c, YO, .01, 'lack', ohne='hlro')
        if pfosten:
            b.quader(x0, .56, ZF, a, YO, .02, 'lack', ohne='hlou'); b.quader(c, .56, ZF, x1, YO, .02, 'lack', ohne='hrou')

    # a) alte Holzfront mit Namen: links die Auslage, rechts die zurückgesetzte Glastür
    b = K.teil('eg_laden_a', 'eg', art='laden', loch=LF, rahmen=1, breite=BF, gewicht=.34, boden=1, vorn=1, familien=['handel_d'])
    altfront(b, 'sch_a')
    XN, zt = .09, -.42                                                              # linke Wange der Eingangsnische, ihre Tiefe
    b.viereck((-XO, 0, -.02), (XN, 0, -.02), (XN, .48, -.02), (-XO, .48, -.02), 'front')
    altfenster_laden(b, -XO, .04, 'brot', pfosten=False)
    b.quader(-XO, .56, ZF, P0, YO, .02, 'lack', ohne='hlou'); b.quader(P1, 0, ZF, XN, YO, .02, 'lack', ohne='hlrou'); b.quader(.04, .48, .02, XN, .56, .035, 'lack', ohne='hl')
    b.viereck((XN, .003, 0), (XO, .003, 0), (XO, .003, zt), (XN, .003, zt), 'stein')
    b.viereck((XN, 0, .02), (XN, 0, zt), (XN, YO, zt), (XN, YO, .02), 'lack'); b.viereck((XO, 0, zt), (XO, 0, 0), (XO, YO, 0), (XO, YO, zt), 'lack')
    b.viereck((XO, YO, zt), (XN, YO, zt), (XN, YO, 0), (XO, YO, 0), 'dunkel')
    TA, TB = .23, 1.07                                                              # Türblatt
    for x0, y0, x1, y1 in ((XN, 0, TA, YO), (TB, 0, XO, YO), (TA, 0, TA + .08, 2.10), (TB - .08, 0, TB, 2.10), (TA + .08, 0, TB - .08, .62), (TA + .08, 1.98, TB - .08, 2.10), (TA, 2.10, TB, 2.16), (TA, 2.46, TB, YO)):
        RE(b, x0, y0, x1, y1, zt, 'lack')
    RE(b, TA + .08, .62, TB - .08, 1.98, zt - .02, 'glas'); RE(b, TA, 2.16, TB, 2.46, zt - .02, 'glas')
    tuergriff(b, TA + .14, 1.0, zt, .22)

    # a0) dieselbe Front ohne Namen und ohne Tür: zwei Auslagen, daneben steht immer ein Laden mit Namen
    b = K.teil('eg_schau_a', 'eg', art='laden', loch=LF, rahmen=1, breite=BF, gewicht=2.4, boden=1, vorn=1, neutral=1, familien=['handel_d'])
    altfront(b, None)
    b.viereck((-XO, 0, -.02), (XO, 0, -.02), (XO, .48, -.02), (-XO, .48, -.02), 'front_n')
    altfenster_laden(b, -XO, -.005, 'gast_l'); altfenster_laden(b, .005, XO, 'gast_r')
    b.quader(-.03, 0, ZF, .03, YO, .03, 'lack', ohne='hou')

    def neufront(b, schild):
        """Neue Front: Putzlaibung, dunkle Metallprofile, glattes Schriftband über die ganze Feldbreite"""
        b.laibung(LF, .14, 'putzw', unten=False)
        Y0 = 2.68
        b.quader(-BF / 2, 2.56, 0, BF / 2, 3.04, .03, 'anthrazit', ohne='hv')
        if schild:
            RE(b, -.98, Y0, .98, Y0 + .245, .032, schild)
            for x0, y0, x1, y1 in ((-BF / 2, 2.56, BF / 2, Y0), (-BF / 2, Y0 + .245, BF / 2, 3.04), (-BF / 2, Y0, -.98, Y0 + .245), (.98, Y0, BF / 2, Y0 + .245)):
                RE(b, x0, y0, x1, y1, .03, 'anthrazit')
        else:
            RE(b, -BF / 2, 2.56, BF / 2, 3.04, .03, 'anthrazit')
        for s in (-1, 1):                                                           # das Feld reicht bis zur Decke: ohne diese zwei Punkte würde die Seite es kleiner rechnen
            p = np.array((s * BF / 2, HF, -.001)); b.flaeche([tuple(p), tuple(p - np.array((s * .004, 0, 0))), tuple(p - np.array((0, .004, 0)))][::s], 'dunkel')

    def neufenster(b, x0, x1, ware):
        """Schaufenster fast bis zum Boden zwischen x0 und x1"""
        a, c = x0 + .045, x1 - .045
        b.quader(x0, 0, -.14, x1, .18, -.07, 'stein', ohne='hlru')
        RE(b, a, .20, c, 2.26, -.12, ware)
        for xa, xb in ((x0, a), (c, x1)):
            b.quader(xa, .18, -.12, xb, YO, -.075, 'anthrazit', ohne='hou')
        b.quader(a, .18, -.12, c, .20, -.065, 'anthrazit', ohne='hlr'); b.quader(a, 2.26, -.12, c, 2.31, -.071, 'anthrazit', ohne='hlr')
        RE(b, a, 2.31, c, YO, -.085, 'anthrazit')

    # b) neue Front mit Namen: links die Auslage, rechts die Glastür mit Oberlicht
    b = K.teil('eg_laden_b', 'eg', art='laden', loch=LF, rahmen=1, breite=BF, gewicht=.30, boden=1, vorn=1, familien=['handel_f', 'handel_g'])
    neufront(b, 'sch_b')
    neufenster(b, -XO, .04, 'buecher')
    for x0, x1 in ((.04, .11), (1.14, XO)):
        b.quader(x0, 0, -.12, x1, YO, -.075, 'anthrazit', ohne='hou')
    b.quader(.11, 0, -.12, 1.14, .10, -.085, 'anthrazit', ohne='hlr'); b.quader(.11, 2.16, -.12, 1.14, 2.22, -.071, 'anthrazit', ohne='hlr')
    RE(b, .11, .10, 1.14, 2.16, -.12, 'glas'); RE(b, .11, 2.22, 1.14, 2.46, -.12, 'glas'); RE(b, .11, 2.46, 1.14, YO, -.085, 'anthrazit')
    stange(b, (.21, .85, -.055), (.21, 1.35, -.055), .028, 'alu', n=6)
    for y in (.90, 1.28):
        b.quader(.20, y, -.12, .22, y + .02, -.055, 'alu', ohne='hv')
    b.viereck((.04, .003, 0), (XO, .003, 0), (XO, .003, -.12), (.04, .003, -.12), 'stein')

    # b0) dieselbe Front ohne Namen und ohne Tür
    b = K.teil('eg_schau_b', 'eg', art='laden', loch=LF, rahmen=1, breite=BF, gewicht=2.4, boden=1, vorn=1, neutral=1, familien=['handel_f', 'handel_g'])
    neufront(b, None)
    neufenster(b, -XO, .0, 'dosen_l'); neufenster(b, .0, XO, 'dosen_r')

    A, B = 'eg_laden_a', 'eg_laden_b'
    verbund('eg_laden_a2', [(A, (0, 0, 0), {'sch_a': 's_metz', 'brot': 'wurst'})], gewicht=.22)
    verbund('eg_laden_a3', [(A, (0, 0, 0), {'sch_a': 's_wein', 'brot': 'flaschen'})], gewicht=.14)
    verbund('eg_laden_b2', [(B, (0, 0, 0), {'sch_b': 's_apo', 'buecher': 'dosen'})], gewicht=.26)
    verbund('eg_laden_b3', [(B, (0, 0, 0), {'sch_b': 's_fris', 'buecher': 'friseur'})], gewicht=.30)
    verbund('eg_laden_m1', [(B, (0, 0, 0), {'sch_b': 's_blum', 'buecher': 'blumen'}), ('muster_markise', (0, .13, 0))], gewicht=.18)   # die Markise hängt unter dem Schriftband
    verbund('eg_laden_b4', [(B, (0, 0, 0), {'sch_b': 's_opt', 'buecher': 'brillen'})], gewicht=.16)
    verbund('eg_laden_a5', [(A, (0, 0, 0), {'sch_a': 's_bist', 'brot': 'gast_m'})], gewicht=.12)
    verbund('eg_laden_a6', [(A, (0, 0, 0), {'sch_a': 's_hot', 'brot': 'gast_m'})], gewicht=.10)
    verbund('eg_laden_a4', [(A, (0, 0, 0), {'sch_a': 's_cafe', 'brot': 'gast_m'})], gewicht=.26)
    verbund('eg_laden_a7', [(A, (0, 0, 0), {'sch_a': 's_pizz', 'brot': 'gast_m'})], gewicht=.12)
    verbund('eg_laden_a8', [(A, (0, 0, 0), {'sch_a': 's_bar', 'brot': 'flaschen'})], gewicht=.08)
    verbund('eg_laden_b5', [(B, (0, 0, 0), {'sch_b': 's_sport', 'buecher': 'sport_m'})], gewicht=.14)
    verbund('eg_laden_b6', [(B, (0, 0, 0), {'sch_b': 's_foto', 'buecher': 'brillen'})], gewicht=.08)

    # c) Gasthof: Stichbogentür im Sandsteingewände, gemalter Name, zwei Laternen, Wirtshausschild an geschmiedetem Arm
    LG = bogen('segment', -.60, .60, 0, 1.86, .15, n=6)
    b = K.teil('eg_gasthof', 'eg', art='laden', loch=LG, sitz=.10, gewicht=.20, boden=1, vorn=1, ab=2, familien=[*DORF, 'fasche'], einmal=1)   # ein Gasthof je Front: im Wohnhaus gibt es keinen anderen Laden, gegen den die Seite ihn tauschen könnte
    b.zug([(.15, 0), (.15, .045), (.03, .045), (0, .015), (0, -.24)], LG[1:] + LG[:1], 'sand', zu=False)
    b.viereck((-.60, .003, .045), (.60, .003, .045), (.60, .003, -.24), (-.60, .003, -.24), 'stein')
    b.scheibe(LG, -.22, 'tortuer')
    b.quader(-.03, 0, -.22, .03, 2.0, -.185, 'altholz', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .14, s * .46))
        b.quader(x0 - .03, 1.02, -.22, x1 + .03, 1.66, -.20, 'altholz', ohne='h'); RE(b, x0, 1.05, x1, 1.63, -.195, 'gast')
        b.quader((x0 + x1) / 2 - .012, 1.05, -.199, (x0 + x1) / 2 + .012, 1.63, -.188, 'altholz', ohne='hou'); b.quader(x0, 1.32, -.199, x1, 1.344, -.188, 'altholz', ohne='hlr')
        leuchte(b, s * .92, 1.62, g=1.15)
    tuergriff(b, .10, .90, -.22)
    stufe(b, 1.50, .42, .10, 'sand')
    RE(b, -.86, 2.10, .86, 2.36, .006, 'fasche'); RE(b, -.80, 2.13, .80, 2.33, .008, 'sch_g')
    with nah(b):                            # Ausleger: rechts neben der Tür, quer zur Hauswand
        x = 1.02
        b.quader(x - .02, 2.02, 0, x + .02, 2.40, .018, 'eisen', ohne='h')
        stange(b, (x, 2.36, .01), (x, 2.36, .90), .024, 'eisen'); stange(b, (x, 2.06, .01), (x, 2.33, .30), .018, 'eisen')
        for z in (.33, .77):
            stange(b, (x, 2.36, z), (x, 2.185, z), .010, 'eisen', n=3)
        e, z0, z1, y0, y1 = .010, .27, .83, 2.075, 2.185
        b.viereck((x + e, y0, z1), (x + e, y0, z0), (x + e, y1, z0), (x + e, y1, z1), 'ausl_r'); b.viereck((x - e, y0, z0), (x - e, y0, z1), (x - e, y1, z1), (x - e, y1, z0), 'ausl')
        b.quader(x - e, y0 - .01, z0 - .01, x + e, y0, z1 + .01, 'eisen'); b.quader(x - e, y1, z0 - .01, x + e, y1 + .01, z1 + .01, 'eisen')

    # ---------- Tore ----------
    WG, HG = 2.10, 2.04
    LG = bogen('gerade', -WG / 2, WG / 2, 0, HG)
    b = K.teil('eg_garage', 'eg', art='tor', loch=LG, sitz=.03, gewicht=.30, boden=1, breit=1, bis=3, familien=['neu', 'fasche'])
    b.laibung(LG, .14, 'putzw', unten=False); sockelstuecke(b, WG, .03)
    b.scheibe(LG, -.14, 'dunkel')
    for i in range(4):
        y0, y1 = .012 + i * HG / 4, (i + 1) * HG / 4 - .006
        b.quader(-WG / 2 + .02, y0, -.14, WG / 2 - .02, y1, -.118, 'tor', ohne='h')
    b.quader(-.09, .78, -.118, .09, .81, -.085, 'eisen', ohne='h')
    LR = bogen('segment', -WG / 2, WG / 2, 0, 1.92, .20, n=6)
    b = K.teil('eg_scheunentor', 'eg', art='tor', loch=LR, sitz=.03, gewicht=.30, boden=1, breit=1, bis=3, einmal=1, familien=['brett', 'scheune'])   # nur am Bauernhaus mit Bretterläden und an der Scheune, einmal je Wand: in der Stadtstraße steht kein Scheunentor
    b.zug([(.03, 0), (.03, .012), (0, .012), (0, -.18)], LR[1:] + LR[:1], 'fasche', zu=False); sockelstuecke(b, WG, .03, .03)
    b.scheibe(LR, -.16, 'tortuer')
    for s in (-1, 1):
        x0, x1 = sorted((s * .03, s * (WG / 2 - .03)))
        for y in (.26, 1.56):
            b.quader(x0, y, -.16, x1, y + .13, -.125, 'altholz', ohne='h')
        balken_schraeg(b, (s * (WG / 2 - .12), .42, -.145), (s * .12, 1.54, -.145), .07, 'altholz', u=(0, 0, 1))
    b.quader(-.35, .96, -.125, .35, 1.05, -.085, 'altholz', ohne='h')

    # ---------- Bänder ----------
    yr = .04 - UEBER * TAN                 # Höhe der Dachkante
    b = K.teil('sims_holz', 'sims', breite=1.6, traufe=1, familien=[*DORF, 'scheune'])     # sichtbare Schalung unter dem Dachrand mit Sparrenköpfen
    b.profil([(0, yr - .10), (.03, yr - .10), (.03, yr + .10)], 0, 1.6, 'altholz')
    b.viereck((1.6, yr - .045, UEBER - .03), (0, yr - .045, UEBER - .03), (0, yr + .15, .02), (1.6, yr + .15, .02), 'altholz')
    b.quader(0, yr - .13, UEBER - .03, 1.6, yr + .01, UEBER - .016, 'altholz', ohne='hlr')   # 16 statt 10 mm hinter der Dachkante: die Stirn lag 1 mm vor einer Dachfläche
    for x in (.2, 1.0):
        b.quader(x - .045, yr - .11, .0, x + .045, yr + .0, UEBER - .03, 'altholz', ohne='hov')
    b = K.teil('sims', 'sims', breite=2.0, traufe=1)  # weißer Gesimskasten: Kehle, Unterseite, Stirnbrett
    b.profil([(0, yr - .185), (.03, yr - .185), (.05, yr - .165), (.05, yr - .135), (.17, yr - .065), (UEBER - .025, yr - .05), (UEBER - .025, yr + .01), (0, yr + .01)], 0, 2.0, 'fasche')
    b = K.teil('sims_flach', 'sims', breite=2.0, nur='flach')
    b.profil([(0, -.24), (.03, -.24), (.05, -.20), (.05, -.15), (.13, -.08), (.13, .05), (0, .06)], 0, 2.0, 'fasche')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.022, 0), (.022, .45), (.010, .47), (0, .47)], 0, 2.0, 'sockel')
    b = K.teil('band', 'band', breite=2.0, familien=['fasche', *GRUENDER, 'handel_f', 'handel_g'])
    b.profil([(0, -.085), (.03, -.085), (.05, -.06), (.05, .0), (.08, .03), (.08, .055), (0, .085)], 0, 2.0, 'fasche')

    # ---------- Dach ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=3, nur='schraeg', kernton='#8f5a48')       # Klinkerkamin: auskragende Krone, Zinkkragen, offener schwarzer Schacht mit Abdeckplatte auf Füßen
    b.quader(-.25, -.7, -.25, .25, 1.12, .25, 'klinker', ohne='uo')
    b.quader(-.29, 1.12, -.29, .29, 1.26, .29, 'klinker', ohne='o')
    for x0, z0, x1, z1 in ((-.29, .17, .29, .29), (-.29, -.29, .29, -.17), (-.29, -.17, -.17, .17), (.17, -.17, .29, .17)):
        b.viereck((x0, 1.26, z1), (x1, 1.26, z1), (x1, 1.26, z0), (x0, 1.26, z0), 'beton')
    b.viereck((-.17, 1.20, .17), (.17, 1.20, .17), (.17, 1.20, -.17), (-.17, 1.20, -.17), 'russ')
    for a, c in (((-.17, .17), (-.17, -.17)), ((.17, -.17), (.17, .17)), ((-.17, -.17), (.17, -.17)), ((.17, .17), (-.17, .17))):   # Schachtwände, von innen zu sehen
        b.viereck((a[0], 1.20, a[1]), (c[0], 1.20, c[1]), (c[0], 1.26, c[1]), (a[0], 1.26, a[1]), 'russ')
    for x in (-.23, .23):
        for z in (-.23, .23):
            b.quader(x - .03, 1.26, z - .03, x + .03, 1.40, z + .03, 'klinker', ohne='uo')
    b.quader(-.33, 1.40, -.33, .33, 1.45, .33, 'beton')
    b.quader(-.28, .12, -.28, .28, .20, .28, 'zink', ohne='u')
    b = K.teil('dach_kamin_b', 'dach', art='kamin', gewicht=1.4, nur='schraeg', kernton='#a19d95')   # verputzter Kamin mit Zinkhaube und Edelstahlrohr
    b.quader(-.22, -.7, -.22, .22, .95, .22, 'sockel', ohne='uo')
    b.quader(-.26, .95, -.26, .26, .99, .26, 'zink')
    b.dreh([(.095, .99), (.095, 1.40)], 0, 0, 10, 'alu')
    b.dreh([(.080, 1.40), (.080, 1.36)], 0, 0, 8, 'russ')
    for i in range(3):
        t = 2 * math.pi * i / 3
        stange(b, (.09 * math.cos(t), 1.38, .09 * math.sin(t)), (.09 * math.cos(t), 1.50, .09 * math.sin(t)), .012, 'alu', n=3)
    b.dreh([(.17, 1.50), (.0, 1.58)], 0, 0, 10, 'alu'); b.dreh([(0, 1.545), (.17, 1.50)], 0, 0, 10, 'russ')
    gaube_schlepp(); gaube_giebel()
    b = K.teil('dach_fenster', 'dach', art='liegend', gewicht=1.4, neigung=NEIG, nur='schraeg')
    platte(b, -.33, -.52, .33, .52, .045, 'glas')
    for u0, v0, u1, v1 in ((-.39, -.59, .39, -.52), (-.39, .52, .39, .59), (-.39, -.52, -.33, .52), (.33, -.52, .39, .52)):
        platte(b, u0, v0, u1, v1, .07, 'zink')
    kranz(b, -.39, -.59, .39, .59, -.03, .07, 'zink')
    platte(b, -.47, -.72, .47, -.59, .012, 'zink')
    b = K.teil('dach_solar', 'dach', art='liegend', gewicht=.7, neigung=NEIG, bis=3, nur='schraeg')
    for i in range(3):
        platte(b, -1.55 + i * 1.04, -.83, -1.55 + i * 1.04 + 1.02, .83, .11, 'solar')
    kranz(b, -1.55, -.83, 1.55, .83, .03, .11, 'alu')
    b = K.teil('dach_schuessel', 'dach', art='schuessel', gewicht=.7, nur='schraeg')   # Satellitenschüssel am Mast auf dem Dach: an einer Schauwand hängt keine
    schuessel(b, (0, 1.02, .10))
    stange(b, (0, -.5, 0), (0, 1.10, 0), .045, 'alu', n=6)
    b.quader(-.03, .94, -.02, .03, 1.02, .08, 'alu')

    # ---------- Anbauten ----------
    b = K.teil('anbau_fallrohr', 'anbau', platz='rand', dehnen=1, anteil=.40, traufe=1)
    standrohr(b, 3.0, schellen=(1.0, 2.1))


def schuessel(b, c, r=.36, az=32, el=26):
    """Satellitenschüssel um den Punkt c: gewölbter Spiegel, Rückseite, Arm mit Empfangskopf"""
    az, el = R(az), R(el)
    d = np.array((math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)))
    e1 = np.array((math.cos(az), 0, -math.sin(az))); e2 = np.cross(d, e1); c = np.array(c, float) + d * .10
    for s, mat, o in ((1, 'pvc', 0), (-1, 'alu', -.006)):
        for (ra, ta), (rb, tb) in zip([(0, -.075), (.55, -.052), (1, 0)], [(.55, -.052), (1, 0)]):
            for i in range(12):
                p = lambda q, t, j: tuple(c + d * (t + o) + r * q * (math.cos(R(30 * j)) * e1 + 1.08 * math.sin(R(30 * j)) * e2))
                q = [p(ra, ta, i), p(rb, tb, i), p(rb, tb, i + 1), p(ra, ta, i + 1)] if ra else [p(0, ta, 0), p(rb, tb, i), p(rb, tb, i + 1)]
                b.flaeche(q if s > 0 else q[::-1], mat)
    kopf = c + d * .34 - e2 * r * .55
    stange(b, tuple(c - e2 * r * 1.0), tuple(kopf), .022, 'alu', n=4)
    k0 = kopf - .035; k1 = kopf + .035
    b.quader(*k0, *k1, 'anthrazit' if 'anthrazit' in K.mats else 'eisen')


def gaube_schlepp():
    """Schleppgaube: Front knapp vor der Dachfläche, Wangen und Dach aus Zink, damit sie zu jeder Ziegelfarbe passt"""
    GW, ZF, GT = 1.40, .30, math.tan(R(17))
    YR, YT = -TAN * ZF, -TAN * ZF + 1.20
    b = K.teil('dach_gaube', 'dach', art='gaube', gewicht=1.2, neigung=NEIG, kern=[[-GW / 2, YR], [GW / 2, YR], [GW / 2, YT], [-GW / 2, YT]], kernton='#b3b5b5', kernglas=[-.46, round(YR + .22, 3), .46, round(YR + 1.06, 3)])
    ZB = -(YT + GT * ZF) / (TAN - GT); YB = -TAN * ZB                                                                 # dort läuft das Schleppdach ins Hauptdach
    FW, FH, FY = .92, .84, YR + .22
    LF = [(-FW / 2, FY), (FW / 2, FY), (FW / 2, FY + FH), (-FW / 2, FY + FH)]
    for x0, x1, y0, y1 in ((-GW / 2, -FW / 2, YR - .12, YT), (FW / 2, GW / 2, YR - .12, YT), (-FW / 2, FW / 2, YR - .12, FY), (-FW / 2, FW / 2, FY + FH, YT)):
        RE(b, x0, y0, x1, y1, ZF, 'putzw')
    b.zug([(.05, ZF), (.05, ZF + .018), (0, ZF + .018), (0, ZF - .07)], LF, 'rahmen')
    b.fenster(LF, -(ZF - .07), 'rahmen', 'glas', nx=2, ny=2, rb=.055, sb=.022)
    b.profil([(ZF, FY - .035), (ZF + .05, FY - .035), (ZF + .05, FY - .004), (ZF, FY + .004)], -FW / 2 - .07, FW / 2 + .07, 'zink', enden=True)
    platte(b, -GW / 2 - .10, -.62, GW / 2 + .10, -(ZF / COS) + .02, .012, 'zink')                                     # Blechschürze vor der Front
    for s in (-1, 1):
        x = s * GW / 2
        q = [(x, YR - .12, ZF), (x, YB - .6, ZB), (x, YB, ZB), (x, YT, ZF)]
        b.flaeche(q if s > 0 else q[::-1], 'zink')
    DX, DZ = GW / 2 + .09, ZF + .14
    Y0 = YT + .03 - .14 * GT
    dachhaut(b, [(-DX, Y0, DZ), (DX, Y0, DZ), (DX, YB + .04, ZB - .04), (-DX, YB + .04, ZB - .04)], 4)
    b.viereck((DX, Y0 - .06, DZ), (-DX, Y0 - .06, DZ), (-DX, YT - .03, ZF), (DX, YT - .03, ZF), 'rahmen')
    RE(b, -DX, Y0 - .07, DX, Y0, DZ, 'zink')
    for s in (-1, 1):
        q = [(s * DX, Y0 - .06, DZ), (s * DX, YB - .02, ZB - .04), (s * DX, YB + .04, ZB - .04), (s * DX, Y0, DZ)]
        b.flaeche(q if s > 0 else q[::-1], 'zink')


def dachhaut(b, q, n):
    """Blechdach mit Stehfalzen: Fläche aus vier Punkten (unten links, unten rechts, oben rechts, oben links), n Bahnen"""
    b.viereck(*q, 'zink')
    ul, ur, or_, ol = [np.array(p, float) for p in q]
    nrm = np.cross(ur - ul, ol - ul); nrm /= np.linalg.norm(nrm)
    for i in range(n + 1):
        f = i / n
        p, o = ul + (ur - ul) * f, ol + (or_ - ol) * f
        balken_schraeg(b, tuple(p + nrm * .012), tuple(o + nrm * .012), .022, 'zink', u=tuple((ur - ul) / np.linalg.norm(ur - ul)))


def gaube_giebel():
    """Satteldachgaube: Giebelfront mit Bretterdreieck, Wangen und Dach aus Zink"""
    GW, ZF = 1.16, .28
    YR, YT = -TAN * ZF, -TAN * ZF + 1.08
    GS = .42                               # Giebelhöhe
    b = K.teil('dach_gaube_b', 'dach', art='gaube', gewicht=1., neigung=NEIG, kern=[[-GW / 2, YR], [GW / 2, YR], [GW / 2, YT], [0, YT + GS], [-GW / 2, YT]], kernton='#b3b5b5', kernglas=[-.37, round(YR + .20, 3), .37, round(YR + 1.02, 3)])
    ZT, ZS = -YT / TAN, -(YT + GS) / TAN                                                                              # dort trifft die Traufe und der First der Gaube das Hauptdach
    FW, FH, FY = .74, .82, YR + .20
    LF = [(-FW / 2, FY), (FW / 2, FY), (FW / 2, FY + FH), (-FW / 2, FY + FH)]
    for x0, x1, y0, y1 in ((-GW / 2, -FW / 2, YR - .12, YT), (FW / 2, GW / 2, YR - .12, YT), (-FW / 2, FW / 2, YR - .12, FY), (-FW / 2, FW / 2, FY + FH, YT)):
        RE(b, x0, y0, x1, y1, ZF, 'putzw')
    b.flaeche([(-GW / 2, YT, ZF), (GW / 2, YT, ZF), (0, YT + GS, ZF)], 'altholz')
    b.zug([(.05, ZF), (.05, ZF + .018), (0, ZF + .018), (0, ZF - .07)], LF, 'rahmen')
    b.fenster(LF, -(ZF - .07), 'rahmen', 'glas', nx=2, ny=2, rb=.055, sb=.022)
    b.profil([(ZF, FY - .035), (ZF + .05, FY - .035), (ZF + .05, FY - .004), (ZF, FY + .004)], -FW / 2 - .07, FW / 2 + .07, 'zink', enden=True)
    platte(b, -GW / 2 - .10, -.60, GW / 2 + .10, -(ZF / COS) + .02, .012, 'zink')
    st, aus, vor = GS / (GW / 2), .11, .15
    for s in (-1, 1):
        x = s * GW / 2
        q = [(x, YR - .12, ZF), (x, YT - .6, ZT), (x, YT, ZT), (x, YT, ZF)]
        b.flaeche(q if s > 0 else q[::-1], 'zink')
        xu, yu = s * (GW / 2 + aus), YT - aus * st + .03
        yo = YT + GS + .03
        zu_, zo = -(yu) / TAN - .05, -(yo) / TAN - .05
        q = [(xu, yu, ZF + vor), (0, yo, ZF + vor), (0, yo, zo), (xu, yu, zu_)]
        b.flaeche(q[::-1] if s > 0 else q, 'zink')
        q = [(xu, yu - .05, ZF + vor), (0, yo - .05, ZF + vor), (0, yo - .05, ZF), (xu, yu - .05, ZF)]
        b.flaeche(q if s > 0 else q[::-1], 'rahmen')                                                                 # Untersicht am Giebel
        q = [(xu, yu - .09, ZF + vor), (0, yo - .09, ZF + vor), (0, yo + .006, ZF + vor), (xu, yu + .006, ZF + vor)]
        b.flaeche(q if s < 0 else q[::-1], 'rahmen')                                                                 # Ortbrett
        q = [(xu, yu - .05, ZF + vor), (xu, yu, ZF + vor), (xu, yu, zu_), (xu, yu - .05, zu_)]
        b.flaeche(q if s < 0 else q[::-1], 'zink')


def kacheln():
    kachel('putz', 'plastered_wall', 2.0, hell=.82, relief=.45, kontrast=.7, ausgleich=.8, datei='mitteleuropa_putz')    # feiner Scheibenputz, farblos: die Hausfarbe kommt von der Seite
    kachel('glatt', 'Plaster001', 2.4, hell=.82, relief=.5, kontrast=.7, ausgleich=.8)                                 # glatter Anstrich über Stuck
    kachel('baender', 'Plaster001', 2.4, hell=.82, relief=.5, kontrast=.7, ausgleich=.8, baender=5)                    # Bandfugen des Gründerzeit-Erdgeschosses
    kachel('holz', 'weathered_planks', 2.0, hell=.30, farbe=(1.10, .92, .78), ausgleich=.5)                          # stehende Schalung: Obergeschosse, Giebel, Scheunen
    kachel('dach', 'clay_roof_tiles_03', 1.8, hell=DACHTON[0], farbe=DACHTON[1], kontrast=.9, orm=True, datei='mitteleuropa_ziegel')   # gebrannter Ton, an Straßenfotos gemessen


def schreiben():
    WETTER = {'abplatzen': 0, 'feucht': .25, 'algen': .12, 'flecken': .22, 'laufspuren': .15}
    HELL = ['#f1ece0', '#ece6d6', '#f3f0e8', '#e6e1d3', '#e9e4da']                                                      # Weiß und Creme: ein gutes Drittel
    BUNT = ['#e9d6aa', '#dcc8a1', '#e9dcba', '#dab58f', '#d9ab90', '#e2bca4', '#d2a896', '#dcbcb3', '#c6cfb4', '#d2d7be', '#b7c5ca', '#c6d1d5', '#d9c8a6', '#cfb997', '#ddc9b0', '#eadaae', '#c7baa0']
    HOLZT = ['#c9a27c', '#a98464', '#8f7a68', '#b9ab9c', '#7d6350', '#d3b48e']
    ZIEGEL = ['#ffffff', '#f0d6c8', '#d9b3a0', '#b58d7e', '#8f7a74', '#77767c', '#c9a08c']
    regeln = {
        'feld': [2.3, 2.95], 'geschoss': GG, 'erdgeschoss': GE, 'rand': .55,
        'wand': {'name': 'putz', 'kachel': 'putz', 'gewicht': 1, 'farben': HELL + BUNT, 'familien': [*DORF, 'fasche', 'neu', *HANDEL], **WETTER},
        'waende': [
            {'name': 'gruender', 'kachel': 'glatt', **WETTER, 'familien': [*GRUENDER, 'handel_g'], 'eg': 'baender', 'egAnteil': .9, 'farben': HELL[:3] + BUNT[:9]},
            {'name': 'baender', 'kachel': 'baender', 'nur': 'eg', **WETTER},
            {'name': 'holz', 'kachel': 'holz', 'gewicht': .10, 'abplatzen': 0, 'feucht': .15, 'algen': .05, 'flecken': .2, 'laufspuren': .1, 'eg': 'putz', 'farben': HOLZT, 'familien': DORF, 'bis': 3},
            {'name': 'scheune', 'kachel': 'holz', 'gewicht': 1, 'abplatzen': 0, 'feucht': .2, 'algen': .1, 'flecken': .3, 'laufspuren': .1, 'farben': HOLZT, 'familien': ['scheune'], 'bis': 3},
        ],
        'farben': {'wand': HELL + BUNT, 'akzent': ['#2f5a3f', '#4a3524', '#74301f', '#3f5a6b', '#3c4440', '#7d5a33', '#2c4a45', '#5b2420', '#6b7a4a', '#8a8f88', '#3b5c78']},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': UEBER, 'ortgang': .35, 'kachel': 'dach', 'farbe': '#ffffff', 'farben': ZIEGEL, 'formen': [['sattel', 5], ['walm', 1]], 'kamine': 1.5, 'zurStrasse': .28,
                 'dicke': .09, 'rand': '#d8d2c4', 'unten': '#cdc6b6', 'rinne': '#8f9496', 'giebelfenster': .9,
                 'gauben': {'anteil': .42, 'abstand': 3.6, 'hoch': .3}},
        'haus': {'breite': [8, 15], 'traufsprung': 1.4},
        'balkon': .16, 'balkonGeschosse': [1, 2, 3], 'edel': 0, 'band': .45, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .55,
        'tueren': {'abstand': 9.5, 'mitte': .35, 'wand': 2.4},
        'hof': {'fenster': .7}, 'brandwand': {'farbe': '#c2beb4', 'art': 'putz'},
    }
    FLAECHEN = ['putz', 'glatt', 'baender', 'holz', 'dach']
    spielart('mitteleuropa', regeln, FLAECHEN)
    # dieselben Häuser für Länder mit anderer Sprache: nur Wörter, die dort genauso heißen
    DEUTSCH = ['eg_laden_a', 'eg_laden_a2', 'eg_laden_a3', 'eg_laden_b', 'eg_laden_b2', 'eg_laden_b3', 'eg_laden_m1', 'eg_gasthof']
    spielart('mitteleuropa_neutral', regeln, FLAECHEN, ohne=DEUTSCH, anders={'eg_laden_a4': {'gewicht': .5}, 'eg_laden_a5': {'gewicht': .4}, 'eg_laden_a6': {'gewicht': .3}, 'eg_laden_b4': {'gewicht': .4}})


if __name__ == '__main__':
    werkstatt()
