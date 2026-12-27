# Bausatz Amsterdam (Benelux, deutsche Nord- und Ostseeküste, Dänemark). Zwei Teile-Bilder, sechs Spielarten:
#   amsterdam        Grachtenhäuser: schmal und hoch, dunkler Ziegel, große weiße Schiebefenster fast bündig in der Mauer, Rollschicht über jedem Fenster,
#                    Treppen-, Hals-, Glocken-, Tuit- und Lijstgiebel mit Hebebalken und Luke, Freitreppe mit Eisengeländer, Kellerfenster, dunkelgrüne Türen
#   amsterdam_laden  dieselben Häuser an der Ladenstraße: ebenerdig, unten Ladenfronten aus Holz mit Schildband
#   amsterdam_lager  Speicher (Pakhuizen, Hamburger Speicherstadt): breite Felder, kleine Bogenfenster, in der Mitte je Geschoss eine Ladeluke mit Klappläden
#   amsterdam_hanse  Giebelhäuser der Hansestädte und Flanderns (Lübeck, Stralsund, Wismar, Brügge): breiter, roter oder farbig geschlämmter Backstein, Treppen- und Schweifgiebel
#   amsterdam_neu    Backstein-Zeilen von 1900 bis 1935 (Amsterdamer Schule, Hamburg, Bremen): breite dreiteilige Fenster mit Oberlichtern, Erker, Kastenrinne, Gauben
#   amsterdam_nord   Dänemark und die Küstenstädte: Putz in kräftigen Farben oder gelber und roter Ziegel, bündige Sprossenfenster, steiles rotes Ziegeldach zur Straße
# Aufruf: blender -b --factory-startup -P amsterdam.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# RAMPE_SATZ=a oder b: nur das eine Teile-Bild (a = Grachtenhäuser, b = neu und nord). RAMPE_ROH=1: nichts backen, nur die Formen rendern (<Vorschaubild>-<satz>-<n>.png)
# RAMPE_REGELN=1: nicht backen, nur Regeln und Teilelisten der Spielarten neu schreiben (Sekunden statt einer Stunde)
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from rampe import Bausatz, argumente, bogen, lade, halb, nach_srgb, von_srgb, schreibe, schreibe_glb

R = math.radians
a = argumente()
LIB, AUS = a[0], a[1]
BILD = a[2] if len(a) > 2 else None
SATZ = os.environ.get('RAMPE_SATZ', 'ab')
ROH = bool(os.environ.get('RAMPE_ROH'))
REGELN = bool(os.environ.get('RAMPE_REGELN'))   # nur die Regeln und Teilelisten der Spielarten neu schreiben; Bilder und Netze bleiben (braucht <satz>.alle.json vom letzten Backen)

ZIEGEL, ZBREIT = 'brick_wall_10', 1.5    # dunkler Klinker; 23 Schichten auf 1,5 m: das schmale Waalformat
HELL = .60                               # Helligkeit, auf die alle Wandbilder farblos gestellt werden: die Hausfarbe kommt von der Seite
DACHFARBE = '#d9b3a0'                    # Ton der Dachpfannen: die Seite färbt das Dachbild damit, die gebackenen Pfannen (Lijstgiebel, Gauben) bekommen denselben Ton
DACHLIN = tuple(((int(DACHFARBE[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5))
TL, KB = .05, .075                       # Tiefe der Laibung (die Fenster sitzen fast bündig), Breite des Blockrahmens


# ---------- Stoffe ----------
def stoffe(K, ziegel=ZIEGEL, zbreit=ZBREIT):
    K.foto('ziegel', ziegel, zbreit, tint='wand', hell=HELL * 1.12, schmutz=.5, var=.08, streifen=.3, relief=1., kante=.004, dichte=.62)    # Giebel und Kamine: wie die Wand, die die Seite zeichnet
    K.foto('ziegelh', ziegel, zbreit, tint='wand', hell=HELL * 1.2, schmutz=.6, var=.1, streifen=.4, relief=1., kante=0, dichte=.25)       # Rückseiten
    K.foto('leib', ziegel, zbreit, tint='wand', hell=HELL * 1.2, schmutz=.6, var=.06, streifen=.2, relief=1., kante=.003, dichte=.8)
    k = K._neu('strek', 'wand', .9)      # Rollschicht: dieselben Ziegel hochkant
    m = k.n('ShaderNodeMapping')
    k.setze(m.inputs[0], k.ort)
    m.inputs['Rotation'].default_value = (0, R(90), 0)
    m.inputs['Scale'].default_value = (1 / zbreit,) * 3
    t = k.n('ShaderNodeTexImage', projection='BOX')
    t.projection_blend = .1
    t.image = bpy.data.images.load(K._tex(ziegel, 'color'), check_existing=True)
    k.setze(t.inputs[0], m.outputs[0])
    c = k.farbmal(t.outputs[0], tuple(float(HELL * 1.02 / max(x, .02)) for x in K._mittel(ziegel)))
    c, r, nrm = K._altern(k, c, .85, .5, .08, .3, 0, (.10, .085, .07), .004, 0, None)
    k.fertig(c, r, nrm)
    K.foto('stein', 'Marble005', 1.6, hell=.70, farbe=(1., .95, .84), schmutz=.8, var=.12, streifen=.55, relief=.5, kante=.006, rau_fest=.75, patina=.3)        # Bentheimer Sandstein, cremeweiß gestrichen
    K.foto('steing', 'Marble005', 1.6, hell=.70, farbe=(1., .95, .84), schmutz=.8, var=.12, streifen=.55, relief=.5, kante=.006, rau_fest=.75, patina=.3, dichte=.6)
    K.foto('hart', 'Granite002B', 1.0, hell=.10, farbe=(.90, .97, 1.08), schmutz=.5, var=.08, streifen=.3, moos=.45, relief=.6, kante=.008, rau_fest=.62, dichte=.7)   # belgischer Blaustein: Sockel, Stufen, Fensterbänke
    K.foto('weiss', 'PaintedWood009C', 1.1, hell=.80, farbe=(1., .975, .91), schmutz=.55, var=.05, streifen=.25, relief=.5, kante=.003, abrieb=.2, abriebfarbe=(.42, .36, .28))   # das gebrochene Weiß der Fensterrahmen
    K.foto('weissg', 'PaintedWood009C', 1.1, hell=.80, farbe=(1., .975, .91), schmutz=.6, var=.06, streifen=.4, relief=.5, kante=.004, abrieb=.2, abriebfarbe=(.42, .36, .28), dichte=.55)   # große Gesimse
    K.lack('lack', 'PaintedWood009C', 1.1, schmutz=.45, abrieb=.35)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.13, schmutz=.5, abrieb=.5, dichte=.8)
    K.glas('glas', vorhang=.28)
    K.glas('schau', vorhang=0, farbe=(.05, .055, .055))   # Schaufenster: kein Vorhang
    k = K._neu('vitrage', None, .5)      # Store hinter der Scheibe
    f = k.spanne(k.rauschen(11, 2, sx=1, sy=.04, versatz=3.3), .3, .7, .62, 1.)
    k.fertig(k.farbmal((.60, .58, .53), k.vek(f, f, f)), .3, None, glas=.5)
    k = K._neu('bleiglas', None, .9)     # kleine Scheiben in Bleiruten
    li = lambda v, w: k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', v, w)), .5)), .40, .46, 0, 1)
    blei = k.math('MAXIMUM', li(k.x, .085), li(k.y, .115))
    k.fertig(k.mix(blei, k.mix(k.spanne(k.rauschen(9, 2, versatz=2.2), .3, .7), (.03, .04, .045), (.09, .10, .09)), (.10, .10, .10)), k.spanne(blei, 0, 1, .08, .6), None, glas=k.math('SUBTRACT', 1., blei))
    K.eisen('eisen')
    K.farbton('messing', (.58, .42, .14), rau=.35, schmutz=.3, var=.1)
    K.farbton('dunkel', (.012, .012, .014), rau=.9, schmutz=0, var=0, dichte=.3)
    K.farbton('zink', (.40, .43, .45), rau=.5, schmutz=.5, var=.15)
    K.farbton('ton', (.50, .24, .14), rau=.8, schmutz=.6, var=.15)
    K.foto('pfanne', 'roof_09', 2.6, farbe=DACHLIN, schmutz=.4, var=.1, streifen=.2, relief=1.4, kante=0, dichte=.5)
    k = K._neu('blatt', None, .8)        # Geranien im Kasten: Grün mit roten Tupfen
    k.fertig(k.mix(k.spanne(k.rauschen(38, 2, versatz=1.1), .60, .66), k.mix(k.spanne(k.rauschen(16, 3, versatz=5.), .3, .7), (.03, .09, .02), (.10, .22, .05)), (.62, .05, .06)), .7, None)


# ---------- Hilfen ----------
def Q(b, x0, y0, x1, y1, z, mat):
    """Viereck in der Wandebene, nach vorn gerichtet"""
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def beide(b, pkt, mat):
    """Dünnes Blatt, von beiden Seiten zu sehen"""
    b.flaeche(pkt, mat)
    b.flaeche(pkt[::-1], mat)


def stange(b, p, q, d, mat, n=4):
    """Stab von p nach q in beliebiger Richtung, d = Kantenlänge"""
    p, q = np.array(p, float), np.array(q, float)
    t = q - p
    l = float(np.linalg.norm(t))
    t /= l
    h = np.array((0, 1., 0)) if abs(t[1]) < .9 else np.array((1., 0, 0))
    u = np.cross(t, h)
    u /= np.linalg.norm(u)
    v = np.cross(t, u)
    r = d / (2 * math.sin(math.pi / n)) if n == 4 else d / 2
    w = 2 * r * math.sin(math.pi / n)
    o = b._insel()
    for i in range(n):
        a0, a1 = 2 * math.pi * (i + .5) / n, 2 * math.pi * (i + 1.5) / n
        e0, e1 = (u * math.cos(a0) + v * math.sin(a0)) * r, (u * math.cos(a1) + v * math.sin(a1)) * r
        b.viereck(tuple(p + e0), tuple(p + e1), tuple(q + e1), tuple(q + e0), mat, [(o + i * w, 0), (o + (i + 1) * w, 0), (o + (i + 1) * w, l), (o + i * w, l)])


def spiegle(b):
    """Spiegelt ein fertiges Teil an der Mitte (x = 0)"""
    b.v = [(-x, y, z) for x, y, z in b.v]
    b.f = [(idx[::-1], m, uv[::-1] if uv else None) for idx, m, uv in b.f]


def bezier(p0, c1, c2, p3, n):
    return [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * c1[i] + 3 * (1 - t) * t * t * c2[i] + t ** 3 * p3[i] for i in (0, 1)) for t in (j / n for j in range(n + 1))]


def kreis(b, cx, cy, r, z, mat, n=8, ry=None):
    b.flaeche([(cx + r * math.cos(2 * math.pi * i / n), cy + (ry or r) * math.sin(2 * math.pi * i / n), z) for i in range(n)], mat)


def bank(b, W, mat='hart', ueber=.045, aus=.05, d=.055, y=0.):
    """Schmale Fensterbank aus Blaustein"""
    b.profil([(0, y - d), (aus - .008, y - d), (aus, y - d + .012), (aus, y - .012), (0, y + .004)], -W / 2 - ueber, W / 2 + ueber, mat, enden=True)


def fluegel(b, x0, x1, y0, y1, z, nx, ny, glas='glas', fb=.045, sb=.022, rahmen='weiss', seiten=0.):
    """Ein Fensterflügel: Rahmen und Sprossen als flache Leisten vor dem Glas. seiten: Anteil der Breite, den links und rechts ein Vorhang deckt"""
    Q(b, x0, y0, x1, y0 + fb, z, rahmen)
    Q(b, x0, y1 - fb, x1, y1, z, rahmen)
    Q(b, x0, y0 + fb, x0 + fb, y1 - fb, z, rahmen)
    Q(b, x1 - fb, y0 + fb, x1, y1 - fb, z, rahmen)
    xa, xb, ya, yb = x0 + fb, x1 - fb, y0 + fb, y1 - fb
    if seiten:
        w = (xb - xa) * seiten
        Q(b, xa, ya, xa + w, yb, z - .012, 'vitrage')
        Q(b, xa + w, ya, xb - w, yb, z - .012, glas)
        Q(b, xb - w, ya, xb, yb, z - .012, 'vitrage')
    else:
        Q(b, xa, ya, xb, yb, z - .012, glas)
    for i in range(1, nx):
        x = xa + (xb - xa) * i / nx
        Q(b, x - sb / 2, ya, x + sb / 2, yb, z - .006, rahmen)
    for j in range(1, ny):
        y = ya + (yb - ya) * j / ny
        Q(b, xa, y - sb / 2, xb, y + sb / 2, z - .006, rahmen)


def blockrahmen(b, L, kb=KB, tl=TL, tief=.055, leib='leib'):
    """Laibung aus Ziegel und der breite weiße Rahmen, der fast bündig in der Mauer sitzt"""
    b.zug([(0, 0), (0, -tl)], L, leib)
    b.zug([(0, -tl), (-kb, -tl), (-kb, -tl - tief)], L, 'weiss')


def schuif(b, W, H, nx, no, nu, oben=.44, auf=0., gard=None):
    """Schiebefenster: der obere Flügel sitzt vorn, der untere dahinter. nx Scheiben nebeneinander, no und nu Reihen oben und unten; oben = Anteil des oberen Flügels.
    auf: der untere Flügel ist so weit hochgeschoben. gard: 'store' (Store hinter dem unteren Flügel) oder 'seiten' (zur Seite gezogene Vorhänge)"""
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    blockrahmen(b, L)
    xa, xb, ya, yb = -W / 2 + KB, W / 2 - KB, KB, H - KB
    ym, zo, zu = yb - (yb - ya) * oben, -TL - .02, -TL - .045
    fluegel(b, xa, xb, ym, yb, zo, nx, no, seiten=.2 if gard == 'seiten' else 0)
    fluegel(b, xa, xb, ya + auf, ym + auf, zu, nx, nu, glas='vitrage' if gard == 'store' else 'glas', seiten=.2 if gard == 'seiten' else 0)
    b.viereck((xa, ym, zu), (xb, ym, zu), (xb, ym, zo), (xa, ym, zo), 'weiss')     # Unterseite des oberen Flügels
    if auf:
        Q(b, xa, ya, xb, ya + auf, -TL - .12, 'dunkel')
        b.viereck((xa, ya + auf, -TL - .12), (xb, ya + auf, -TL - .12), (xb, ya + auf, zu), (xa, ya + auf, zu), 'weiss')
    bank(b, W)
    return L


def strek(b, W, H, h=.18, ueber=.07):
    """Rollschicht über der Öffnung: hochkant gestellte Ziegel, leicht gespreizt"""
    b.viereck((-W / 2 - ueber * .4, H, .008), (W / 2 + ueber * .4, H, .008), (W / 2 + ueber, H + h, .008), (-W / 2 - ueber, H + h, .008), 'strek')


def laterne(b):
    """Wandlaterne an schmiedeeisernem Arm"""
    b.quader(-.012, 0, 0, .012, .03, .42, 'eisen', ohne='h')
    b.quader(-.012, -.22, 0, .012, -.19, .03, 'eisen', ohne='h')
    b.flaeche([(-.012, -.19, .03), (-.012, -.21, .03), (-.012, 0, .40), (-.012, .0, .37)][::-1], 'eisen')
    b.flaeche([(.012, -.19, .03), (.012, -.21, .03), (.012, 0, .40), (.012, .0, .37)], 'eisen')
    b.dreh([(.0, -.36), (.06, -.34), (.10, -.10), (.11, -.08), (.03, -.02), (.0, -.02)], 0, .40, 6, 'glas')
    b.dreh([(.11, -.08), (.12, -.07), (.04, .0), (.0, .04)], 0, .40, 6, 'eisen')


def blumen(K):
    b = K.teil('anbau_blumen', 'anbau', platz='fenster', hoehe=-.24, anteil=.1, geschosse='og')   # Blumenkasten unter der Fensterbank
    b.quader(-.46, 0, .02, .46, .17, .20, 'ton', ohne='ho')
    for i in range(4):
        x = -.34 + i * .227
        sp = (x + (.03 if i % 2 else -.02), .40 + .05 * (i % 2), .12)
        ecken = [(x - .12, .15, .03), (x + .12, .15, .03), (x + .12, .15, .21), (x - .12, .15, .21)]
        for j in range(4):
            if j != 0:   # die Seite zur Wand sieht niemand
                b.flaeche([ecken[j], ecken[(j + 1) % 4], sp][::-1], 'blatt')


def kachel(K, schluessel, tex, breite, hell=None, orm=False, stapel=False, n=1024, farbe=(1, 1, 1)):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (amsterdam_k_<Schlüssel>): die Bilder anderer Bausätze bleiben unberührt.
    stapel: für Fotos, die doppelt so breit wie hoch sind; sie werden zweimal übereinandergelegt, damit die Ziegel ihre Verhältnisse behalten"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if stapel:
            x = x.reshape(n // 2, 2, n, 3).mean(1)
            x = np.concatenate([x, x], 0)
        return x
    c = hol('color', False)
    if hell:
        lin = von_srgb(c)
        c = nach_srgb(np.clip(lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell * np.array(farbe, np.float32), 0, 1))
    d = 'amsterdam_k_' + schluessel
    if REGELN:
        K.kacheln[schluessel] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite, **({'n': d + '_n.webp'} if K._tex(tex, 'normal') else {}), **({'orm': d + '_orm.webp'} if orm else {})}
        return
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    nm = hol('normal', True)
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 84)
        e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 82)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


FARBEN = {'weiss': (.85, .83, .76), 'weissg': (.85, .83, .76), 'stein': (.78, .73, .62), 'steing': (.78, .73, .62), 'hart': (.24, .27, .31), 'glas': (.06, .09, .12), 'schau': (.05, .07, .09), 'vitrage': (.62, .62, .56), 'bleiglas': (.14, .19, .18),
          'eisen': (.04, .04, .05), 'messing': (.62, .45, .15), 'dunkel': (.01, .01, .01), 'zink': (.42, .45, .47), 'ton': (.5, .25, .15), 'pfanne': (.50, .26, .18), 'blatt': (.1, .3, .08), 'stoff': (.7, .64, .5),
          'reifen': (.03, .03, .03), 'radlack': (.05, .06, .08), 'kiste': (.42, .30, .18), 'beton': (.62, .61, .58), 'teer': (.07, .07, .08), 'strek': (.42, .20, .14)}


def roh(K, pfad, je=6):
    """Rendert die rohen Teile in schlichten Farben, ohne zu backen und ohne Cycles: schneller Blick auf die Form (Sekunden, auch wenn die Grafikkarte belegt ist)"""
    sc = K.sc
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity, sh.cavity_type, sh.shadow_intensity = 'STUDIO', 'MATERIAL', True, True, 'BOTH', .45
    sh.show_object_outline = False
    sc.display.light_direction = (.45, -.5, .74)
    sc.display.render_aa = '8'
    for n_, m in K.mats.items():
        m['mat'].diffuse_color = (*((.36, .17, .12) if m['tint'] == 'wand' else (.05, .16, .09) if m['tint'] == 'akzent' else FARBEN.get(n_, (.5, .5, .5))), 1)
    K._grau().diffuse_color = (.50, .30, .24, 1)
    sc.world.color = (.75, .82, .9)
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    cam.data.type = 'ORTHO'
    sc.collection.objects.link(cam)
    sc.camera = cam
    nur = os.environ.get('RAMPE_NUR')
    teile = [t for t in K.teile if not nur or any(t.name.startswith(x) for x in nur.split(','))]
    print('Dreiecke:', ' '.join('%s %d' % (t.name, sum(len(f[0]) - 2 for f in t.f)) for t in K.teile), 'zusammen', sum(sum(len(f[0]) - 2 for f in t.f) for t in K.teile))
    mi = {m['i']: m.get('dichte', 1.) for m in K.mats.values()}
    ges = 0.
    for t in K.teile:
        v, gew = np.array(t.v, float), 0.
        for idx, m, _ in t.f:
            q = v[idx]
            gew += sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2 * mi[m] ** 2
        ges += gew
        lo, hi = t.grenzen()
        print('  %-18s %5.2f x %5.2f x %5.2f  gewichtet %5.1f m2' % (t.name, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], gew))
    print('Gewichtete Fläche %.1f m2: bei 65 %% Füllung etwa %.0f Punkte je Meter' % (ges, 2048 * math.sqrt(.65 / ges)))
    from mathutils import Vector
    seite = 0
    while teile:
        gruppe, x, hoch, tief = [], 0., 0., 0.
        while teile and (len(gruppe) < je * 2 and x + (teile[0].grenzen()[1][0] - teile[0].grenzen()[0][0]) < 20 or not gruppe):
            b = teile.pop(0)
            lo, hi = b.grenzen()
            ob = K._objekt(b, 0)
            wd = K._wand(b, 0, lo, hi) if b.rolle not in ('anbau',) else None
            dx = x - lo[0] + (1.3 if wd else .2)
            ob.location.x = dx
            ob.location.z = -min(lo[1], 0) if not wd else 0
            if wd:
                wd.location.x = dx
                wd.scale = (1, 1, 1)
            gruppe += [ob] + ([wd] if wd else [])
            x += hi[0] - lo[0] + (2.6 if wd else .5)
            hoch = max(hoch, hi[1] - min(lo[1], 0) + (.5 if wd else 0))
            tief = min(tief, lo[1])
        mitte = Vector((x / 2, 0, hoch / 2 - .2))
        cam.location = mitte + Vector((-.38, -1, .30)).normalized() * 60
        cam.rotation_euler = (mitte - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(x * 1.08, (hoch + 1.5) * 16 / 9 * 1.05)
        seite += 1
        sc.render.filepath = pfad.replace('.png', '-%s-%d.png' % (K.name, seite))
        bpy.ops.render.render(write_still=True)
        print('Roh:', sc.render.filepath)
        for o in gruppe:
            bpy.data.objects.remove(o)


def ohne_wand(K):
    """Giebel und Dachteile werden ohne Rückwand gebacken: die Wand stünde mitten im Giebel und machte seine Flanken dunkel"""
    alt = K._wand
    K._wand = lambda b, v, lo, hi: None if b.rolle == 'krone' else alt(b, v, lo, hi)


def spielart(K, name, namen, regeln, kacheln, anders=None):
    """Schreibt eine Spielart: dieselben Bilder, eine Auswahl der Teile (ein Teil darf mehrfach vorkommen), eigene Regeln, eigenes kleines GLB.
    anders: {Teilname: geänderte Angaben}; 'kasten' = der Kasten, mit dem die Seite rechnet (Treppe: bis zur obersten Stufe, ohne Geländer); das flache Bild wird passend beschnitten"""
    js = json.load(open(os.path.join(K.aus, K.name + '.alle.json'), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    teile = []
    for n in namen:
        n, mehr = (n, {}) if isinstance(n, str) else n
        t = dict(nach[n])
        for k2, v in {**(anders or {}).get(n, {}), **mehr}.items():
            if v is None:
                t.pop(k2, None)
            else:
                t[k2] = v
        teile.append(t)
    js.update(name=name, teile=teile, regeln=regeln, kacheln={k: K.kacheln[k] for k in kacheln})
    bs = {bt.name: bt for bt in K.teile}
    if not REGELN:
        schreibe_glb(os.path.join(K.aus, name + '.glb.neu'), [K._netz(bs[n]) for n in dict.fromkeys(t['name'] for t in teile)])
    json.dump(js, open(os.path.join(K.aus, name + '.json.neu'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(teile), sum(t['dreiecke'] for t in {t['name']: t for t in teile}.values())))


def backe(K, kasten=None):
    """Backt das Teile-Bild und legt die Grunddatei beiseite. kasten: {Teilname: (x0, y0, x1, y1)}: nur dieser Ausschnitt zählt für die Seite"""
    if REGELN:
        return
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    K.fertig(None)
    pfad = os.path.join(K.aus, K.name + '.json')
    js = json.load(open(pfad, encoding='utf-8'))
    for t in js['teile']:
        if kasten and t['name'] in kasten:
            x0, y0, x1, y1 = kasten[t['name']]
            k, f = t['kasten'], t['flach']
            u = lambda x: f[0] + (f[2] - f[0]) * (x - k[0]) / (k[3] - k[0])
            v = lambda y: f[1] + (f[3] - f[1]) * (y - k[1]) / (k[4] - k[1])
            t['flach'] = [round(u(x0), 5), round(v(y0), 5), round(u(x1), 5), round(v(y1), 5)]
            t['kasten'] = [x0, y0, k[2], x1, y1, k[5]]
    json.dump(js, open(os.path.join(K.aus, K.name + '.alle.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.remove(pfad)


def fertig(K, namen):
    """Erst wenn alle Spielarten geschrieben sind, die Dateien umbenennen"""
    for n in namen:
        for e in ('.json',) if REGELN else ('.glb', '.json'):
            os.replace(os.path.join(K.aus, n + e + '.neu'), os.path.join(K.aus, n + e))


# =====================================================================================================================
# Satz a: Grachtenhäuser, Ladenstraße, Speicher, Hanse
# =====================================================================================================================
GB = 6.4                                 # Bezugsbreite der Giebel
NEIG = 50                                # Dachneigung
TAN = math.tan(R(NEIG))
AH = GB / 2 * TAN + .04                  # Firsthöhe über der Wandkrone bei der Bezugsbreite
ZF, ZR = .03, -.28                       # Vorder- und Rückseite der Giebelscheibe
dachlinie = lambda x: min(x, GB - x) * TAN + .04


def oben_bei(pfad, x):
    """Höhe des Giebelumrisses an der Stelle x"""
    ys = [ya + (yb - ya) * (x - xa) / (xb - xa) for (xa, ya), (xb, yb) in zip(pfad, pfad[1:]) if min(xa, xb) <= x <= max(xa, xb) and abs(xb - xa) > 1e-9]
    return max(ys) if ys else 0.


def breite_bei(pfad, y):
    """Linker und rechter Rand des Giebels in der Höhe y"""
    xs = [xa + (xb - xa) * (y - ya) / (yb - ya) for (xa, ya), (xb, yb) in zip(pfad, pfad[1:]) if min(ya, yb) <= y <= max(ya, yb) and abs(yb - ya) > 1e-9]
    return min(xs), max(xs)


def giebel(K, name, rechts, gewicht, flanke='ziegelh'):
    """Giebelscheibe aus Ziegel. rechts: Umriss der rechten Hälfte von (GB, 0) hinauf bis zur Mitte; die linke Hälfte ist ihr Spiegelbild"""
    b = K.teil(name, 'krone', breite=GB, gleich=1, gewicht=gewicht)
    links = [(GB - x, y) for x, y in reversed(rechts)]
    pfad = rechts + (links[1:] if abs(rechts[-1][0] - GB / 2) < 1e-6 else links)
    for i in range(1, 64):   # der Giebel muss das Dach dahinter überall decken
        x = GB * i / 64
        assert oben_bei(pfad, x) >= dachlinie(x) + .1, (name, x, oben_bei(pfad, x), dachlinie(x))
    b.flaeche([(x, y, ZF) for x, y in pfad], 'ziegel')
    b.flaeche([(x, y, ZR) for x, y in reversed(pfad)], 'ziegelh')
    if flanke:
        b.zug([(0, ZR), (0, ZF)], pfad, flanke, zu=False)
    return b, pfad


def band_im_giebel(b, pfad, y, h=.085, mat='stein'):
    xa, xb = breite_bei(pfad, y + h / 2)
    Q(b, xa, y, xb, y + h, ZF + .012, mat)


def hebebalken(b, x, y, lang=1.05):
    """Der Balken, an dem Möbel und Waren in die Häuser gezogen werden, mit Haken"""
    b.quader(x - .065, y - .085, ZF, x + .065, y + .085, lang, 'lack', ohne='h')
    b.quader(x - .09, y - .11, ZF, x + .09, y + .11, ZF + .05, 'weiss', ohne='h')
    stange(b, (x, y - .085, lang - .13), (x, y - .40, lang - .13), .022, 'eisen')
    b.quader(x - .04, y - .47, lang - .15, x + .04, y - .40, lang - .11, 'eisen')


def luke(b, cx, y0, w, h, z=ZF, rahmen='weiss'):
    """Bodenluke im Giebel: zwei Brettläden in der Akzentfarbe im weißen Rahmen"""
    b.quader(cx - w / 2 - .07, y0 - .07, z, cx + w / 2 + .07, y0 + h + .07, z + .03, rahmen, ohne='h')
    b.quader(cx - w / 2, y0, z + .03, cx - .008, y0 + h, z + .045, 'bretter', ohne='h')
    b.quader(cx + .008, y0, z + .03, cx + w / 2, y0 + h, z + .045, 'bretter', ohne='h')
    for s in (-1, 1):   # Bänder
        for y in (y0 + h * .2, y0 + h * .8):
            Q(b, cx + s * w / 2 - (.30 if s > 0 else 0), y - .02, cx + s * w / 2 + (.30 if s < 0 else 0), y + .02, z + .05, 'eisen')


def giebelfenster(b, cx, y0, w, h, nx=2, ny=3, z=ZF):
    b.quader(cx - w / 2 - .07, y0 - .07, z, cx + w / 2 + .07, y0 + h + .07, z + .03, 'weiss', ohne='h')
    fluegel(b, cx - w / 2, cx + w / 2, y0, y0 + h, z + .034, nx, ny, fb=.04)


def anker(b, x, y, z=ZF, h=.42):
    """Maueranker: das Eisen, das die Balken hält"""
    b.quader(x - .016, y - h / 2, z, x + .016, y + h / 2, z + .03, 'eisen', ohne='h')


def satz_a():
    K = Bausatz('amsterdam', LIB, AUS)
    ohne_wand(K)
    stoffe(K)
    G, EG = 3.35, 3.7

    # ---------- Obergeschoss: W x H so, dass das Fenster samt Rollschicht auch in ein um ein Fünftel gestauchtes Geschoss passt ----------
    W, H, SITZ = 1.20, 1.84, .60
    L = bogen('gerade', -W / 2, W / 2, 0, H)
    b = K.teil('og_schuif', 'og', loch=L, sitz=SITZ, gewicht=5, familie='schuif')   # Schiebefenster des 18. Jahrhunderts mit kleinen Scheiben
    schuif(b, W, H, 3, 2, 3)
    strek(b, W, H)
    b = K.teil('og_schuif_auf', 'og', loch=L, sitz=SITZ, gewicht=1.2, familie='schuif')    # unten hochgeschoben
    schuif(b, W, H, 3, 2, 3, auf=.34)
    strek(b, W, H)
    b = K.teil('og_schuif_gard', 'og', loch=L, sitz=SITZ, gewicht=2.2, familie='schuif')   # mit Vorhängen
    schuif(b, W, H, 3, 2, 3, gard='seiten')
    strek(b, W, H)

    def sturz(b, W, H):   # heller Steinsturz mit Schlussstein
        b.quader(-W / 2 - .08, H, 0, W / 2 + .08, H + .13, .03, 'stein', ohne='hu')
        b.flaeche([(-.07, H - .0, .03), (.07, H, .03), (.10, H + .18, .03), (-.10, H + .18, .03)], 'stein')
        b.flaeche([(-.07, H, .055), (.07, H, .055), (.10, H + .18, .055), (-.10, H + .18, .055)], 'stein')
        b.viereck((.07, H, .055), (.07, H, .03), (.10, H + .18, .03), (.10, H + .18, .055), 'stein')
        b.viereck((-.07, H, .03), (-.07, H, .055), (-.10, H + .18, .055), (-.10, H + .18, .03), 'stein')
    b = K.teil('og_empire', 'og', loch=L, sitz=SITZ, gewicht=4, familie='empire')          # 19. Jahrhundert: sechs große Scheiben, Steinsturz
    schuif(b, W, H, 2, 1, 2, oben=.36)
    sturz(b, W, H)
    b = K.teil('og_empire_gard', 'og', loch=L, sitz=SITZ, gewicht=2.5, familie='empire')   # mit halbhohem Store
    schuif(b, W, H, 2, 1, 2, oben=.36, gard='store')
    sturz(b, W, H)

    def kruis(b, zu=False):
        """Kreuzstockfenster des 17. Jahrhunderts: schwerer Rahmen mit Kreuz, oben Bleiglas, unten Flügel oder geschlossene Läden"""
        kb = .085
        blockrahmen(b, L, kb=kb, tief=.07)
        xa, xb, ya, yb, yk = -W / 2 + kb, W / 2 - kb, kb, H - kb, H * .60
        b.quader(-.04, ya, -TL - .07, .04, yb, -TL, 'weiss', ohne='hou')
        for x0, x1 in ((xa, -.04), (.04, xb)):
            b.quader(x0, yk - .04, -TL - .07, x1, yk + .04, -TL, 'weiss', ohne='hlr')
            Q(b, x0, yk + .04, x1, yb, -TL - .05, 'bleiglas')
            if zu:
                b.quader(x0 + .006, ya + .006, -TL - .06, x1 - .006, yk - .046, -TL - .025, 'bretter', ohne='h')
            else:
                fluegel(b, x0, x1, ya, yk - .04, -TL - .04, 1, 2, fb=.04)
        bank(b, W)
        strek(b, W, H)
    b = K.teil('og_kruis', 'og', loch=L, sitz=SITZ, gewicht=4, familie='kruis')
    kruis(b)
    b = K.teil('og_kruis_zu', 'og', loch=L, sitz=SITZ, gewicht=1.3, familie='kruis')
    kruis(b, zu=True)

    # ---------- Speicher: Ladeluke in der Mittelachse, kleine Bogenfenster ----------
    WL, HL = 1.25, 1.95
    LL = bogen('segment', -WL / 2, WL / 2, 0, HL, .16, n=6)

    bogenstrek = lambda b, L, h=.20: bogenband(b, L, h, 'strek')   # Rollschicht, die dem Bogen folgt

    def ladeluke(b, offen):
        b.zug([(0, 0), (0, -.10)], LL, 'leib')
        b.zug([(0, -.10), (-.07, -.10), (-.07, -.16)], LL, 'weiss')
        bogenstrek(b, LL)
        b.quader(-WL / 2 - .05, -.07, 0, WL / 2 + .05, 0, .06, 'hart', ohne='h')
        innen = [(x * (WL - .14) / WL, .07 + y * (HL + .16 - .14) / (HL + .16)) for x, y in LL]
        if offen:   # Läden auf, dahinter Glastüren und ein Geländer
            b.scheibe(innen, -.15, 'glas')
            b.quader(-.03, .07, -.15, .03, HL + .08, -.12, 'weiss', ohne='hou')
            for x0, x1 in ((-WL / 2 + .07, -.03), (.03, WL / 2 - .07)):
                Q(b, x0, .07, x1, .16, -.14, 'weiss')
                Q(b, x0, HL * .55, x1, HL * .55 + .03, -.14, 'weiss')
            for s in (-1, 1):
                xa, xb = sorted((s * (WL / 2 + .02), s * (WL / 2 + .62)))
                b.quader(xa, .02, .012, xb, HL - .02, .05, 'bretter', ohne='h')
                for y in (.3, HL - .3):
                    Q(b, xa, y - .025, xb, y + .025, .054, 'eisen')
            stange(b, (-WL / 2, .95, -.03), (WL / 2, .95, -.03), .03, 'eisen')
            stange(b, (-WL / 2, .12, -.03), (WL / 2, .12, -.03), .025, 'eisen')
            for i in range(7):
                x = -WL / 2 + (i + .5) * WL / 7
                beide(b, [(x - .008, .12, -.03), (x + .008, .12, -.03), (x + .008, .95, -.03), (x - .008, .95, -.03)], 'eisen')
        else:
            b.scheibe([(x, y, ) for x, y in innen], -.12, 'bretter')
            b.quader(-.012, .07, -.12, .012, HL + .09, -.10, 'bretter', ohne='hou')
            for y in (.35, 1.0, 1.65):
                Q(b, -WL / 2 + .07, y - .03, -.05, y + .03, -.114, 'eisen')
                Q(b, .05, y - .03, WL / 2 - .07, y + .03, -.114, 'eisen')
    b = K.teil('og_luke', 'og', loch=LL, sitz=.07, gewicht=3, balkon=1)
    ladeluke(b, False)
    b = K.teil('og_luke_auf', 'og', loch=LL, sitz=.07, gewicht=2, balkon=1)
    ladeluke(b, True)

    WB, HB = .86, 1.12
    LB = bogen('segment', -WB / 2, WB / 2, 0, HB, .13, n=6)

    def bogenfenster(b, zu=False):
        b.zug([(0, 0), (0, -.09)], LB, 'leib')
        b.zug([(0, -.09), (-.06, -.09), (-.06, -.14)], LB, 'weiss')
        bogenstrek(b, LB, .19)
        innen = [(x * (WB - .12) / WB, .06 + y * (HB + .13 - .12) / (HB + .13)) for x, y in LB]
        if zu:
            b.scheibe(innen, -.105, 'bretter')
            for y in (.3, HB - .15):
                Q(b, -WB / 2 + .06, y - .025, WB / 2 - .1, y + .025, -.10, 'eisen')
        else:
            b.scheibe(innen, -.13, 'glas')
            for x in (-.12, .12):
                Q(b, x - .012, .06, x + .012, HB + .06, -.124, 'weiss')
            for y in (.34, .62, .90):
                Q(b, -WB / 2 + .06, y - .012, WB / 2 - .06, y + .012, -.124, 'weiss')
        bank(b, WB, d=.06)
    b = K.teil('og_bogen', 'og', loch=LB, sitz=1.0, gewicht=5, familie='lager')
    bogenfenster(b)
    b = K.teil('og_bogen_zu', 'og', loch=LB, sitz=1.0, gewicht=1.2, familie='lager')
    bogenfenster(b, True)

    # ---------- Erdgeschoss ----------
    WE, HE, SE = 1.20, 2.08, .56
    b = K.teil('eg_fenster', 'eg', art='fenster', loch=bogen('gerade', -WE / 2, WE / 2, 0, HE), sitz=SE, gewicht=5)   # hohes Fenster der Beletage
    schuif(b, WE, HE, 2, 2, 2, oben=.42, gard='store')
    strek(b, WE, HE)
    b = K.teil('eg_fenster_b', 'eg', art='fenster', loch=bogen('gerade', -WE / 2, WE / 2, 0, HE), sitz=SE, gewicht=3)   # dasselbe mit zur Seite gezogenen Vorhängen
    schuif(b, WE, HE, 2, 2, 2, oben=.42, gard='seiten')
    strek(b, WE, HE)

    # Haustür: dunkelgrün, mit Oberlicht und weißer hölzerner Umrahmung samt Gesims
    WT, HT, HF = 1.04, 2.58, 2.08
    LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
    b = K.teil('eg_tuer', 'eg', art='tuer', loch=LT, sitz=.05, gewicht=3, boden=1)
    b.zug([(0, 0), (0, -.05)], LT[1:] + LT[:1], 'weiss', zu=False)
    b.zug([(0, -.05), (-.07, -.05), (-.07, -.13)], LT[1:] + LT[:1], 'weiss', zu=False)
    xa, xb = -WT / 2 + .07, WT / 2 - .07
    b.quader(xa, HF, -.13, xb, HF + .06, -.05, 'weiss', ohne='hlr')
    Q(b, xa, 0, xb, HF, -.12, 'lack')
    for x0, x1 in ((xa + .09, -.04), (.04, xb - .09)):   # Füllungen
        b.quader(x0, .22, -.12, x1, .82, -.105, 'lack', ohne='h')
        b.quader(x0, 1.02, -.12, x1, HF - .14, -.105, 'lack', ohne='h')
    Q(b, -.11, .89, .11, .95, -.117, 'messing')           # Briefschlitz
    b.dreh([(.0, 0), (.03, .0), (.04, .025), (.025, .05), (.0, .055)], xb - .05, -.12, 6, 'messing', y0=1.0)
    Q(b, xa, HF + .06, xb, HT - .07, -.115, 'glas')       # Oberlicht mit Fächer
    for i in range(1, 6):
        t = math.pi * i / 6
        c, s = math.cos(t), math.sin(t)
        r0, r1 = .10, min((xb - .01) / max(abs(c), 1e-6), (HT - .07 - HF - .07) / max(s, 1e-6))
        b.viereck((r0 * c + s * .009, HF + .06 + r0 * s - c * .009, -.11), (r1 * c + s * .009, HF + .06 + r1 * s - c * .009, -.11), (r1 * c - s * .009, HF + .06 + r1 * s + c * .009, -.11), (r0 * c - s * .009, HF + .06 + r0 * s + c * .009, -.11), 'weiss')
    b.flaeche([(.10 * math.cos(math.pi * i / 6), HF + .06 + .10 * math.sin(math.pi * i / 6), -.108) for i in range(7)], 'weiss')
    for s in (-1, 1):   # Pilasterbretter
        x0, x1 = sorted((s * WT / 2, s * (WT / 2 + .15)))
        b.quader(x0, -.05, 0, x1, HT, .03, 'weiss', ohne='hu')
    b.profil([(0, HT), (.035, HT), (.035, HT + .06), (.07, HT + .08), (.13, HT + .12), (.13, HT + .16), (.10, HT + .19), (0, HT + .19)], -WT / 2 - .19, WT / 2 + .19, 'weiss', enden=True)
    b.quader(-WT / 2 - .2, -.05, 0, WT / 2 + .2, 0, .30, 'hart', ohne='hu')

    # Zweiflüglige Tür des 19. Jahrhunderts mit vergitterten Scheiben, Steinrahmen
    WD, HD, HG = 1.24, 2.56, 2.10
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_tuer_b', 'eg', art='tuer', loch=LD, sitz=.05, gewicht=2, boden=1)
    b.zug([(.12, 0), (.12, .035), (0, .035), (0, -.14)], LD[1:] + LD[:1], 'stein', zu=False)
    b.quader(-WD / 2, HG, -.14, WD / 2, HG + .06, -.08, 'weiss', ohne='hlr')
    Q(b, -WD / 2, HG + .06, WD / 2, HD, -.125, 'glas')
    Q(b, -.012, HG + .06, .012, HD, -.119, 'weiss')
    Q(b, -WD / 2, 0, WD / 2, HG, -.13, 'lack')
    b.quader(-.02, 0, -.13, .02, HG, -.105, 'lack', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .07, s * (WD / 2 - .07)))
        b.quader(x0, .18, -.13, x1, .80, -.115, 'lack', ohne='h')
        Q(b, x0, .98, x1, HG - .14, -.126, 'glas')
        for i in range(4):
            x = x0 + (i + .5) * (x1 - x0) / 4
            Q(b, x - .008, .98, x + .008, HG - .14, -.12, 'eisen')
        Q(b, x0, 1.45, x1, 1.47, -.12, 'eisen')
        b.dreh([(.0, 0), (.025, .0), (.035, .02), (.02, .045), (.0, .05)], s * .045, -.105, 6, 'messing', y0=1.02)
    b.quader(-WD / 2 - .17, HD + .12, 0, WD / 2 + .17, HD + .19, .08, 'stein', ohne='h')
    b.quader(-WD / 2 - .2, -.05, 0, WD / 2 + .2, 0, .30, 'hart', ohne='hu')

    # Ladenfront aus Holz: füllt das ganze Feld vom Boden bis zur Decke, mehrere Felder ergeben eine durchgehende Front
    BL, HLa = 2.0, 3.7

    def ladenfeld(b, tuer=False, markise=False):
        z0 = -.16
        for s in (-1, 1):   # schmale Pfosten am Feldrand
            x0, x1 = sorted((s * BL / 2, s * (BL / 2 - .07)))
            b.quader(x0, 0, z0, x1, 3.0, .04, 'lack', ohne='hou' + ('l' if s < 0 else 'r'))
        b.profil([(.04, 3.0), (.05, 3.0), (.05, 3.46), (.09, 3.50), (.20, 3.56), (.22, 3.62), (.22, 3.68), (.18, 3.70), (0, 3.70)], -BL / 2, BL / 2, 'weissg')   # Schildband und Gesims
        Q(b, -BL / 2 + .1, 3.07, BL / 2 - .1, 3.40, .053, 'lack')
        xa, xb = -BL / 2 + .07, BL / 2 - .07
        if tuer:
            Q(b, xa, 0, xb, 3.0, z0 - .25, 'schau')                     # zurückgesetzter Eingang
            b.viereck((xa, 0, z0 - .25), (xa, 0, .0), (xa, 3.0, .0), (xa, 3.0, z0 - .25), 'weiss')
            b.viereck((xb, 0, .0), (xb, 0, z0 - .25), (xb, 3.0, z0 - .25), (xb, 3.0, .0), 'weiss')
            b.viereck((xa, 0, z0 - .25), (xb, 0, z0 - .25), (xb, 0, .0), (xa, 0, .0), 'hart')
            b.viereck((xa, 3.0, .0), (xb, 3.0, .0), (xb, 3.0, z0 - .25), (xa, 3.0, z0 - .25), 'weiss')
            for x0, x1 in ((xa, -.48), (.48, xb)):
                Q(b, x0, 0, x1, 3.0, z0 - .245, 'lack')
            Q(b, -.48, 2.2, .48, 2.28, z0 - .24, 'lack')
            fluegel(b, -.44, .44, .0, 2.2, z0 - .23, 1, 1, fb=.09, rahmen='lack', glas='schau')
            Q(b, -.35, .09, .35, .50, z0 - .236, 'lack')
            b.dreh([(.0, 0), (.02, .0), (.02, .30), (.0, .30)], .30, z0 - .21, 4, 'messing', y0=.95)
        else:
            b.quader(xa, 0, z0, xb, .52, -.02, 'lack', ohne='hlru')     # Brüstung
            b.quader(xa, .52, z0, xb, .58, .0, 'hart', ohne='hlr')
            Q(b, xa, .58, xb, 2.36, z0 + .02, 'schau')
            Q(b, xa, .58, xa + .04, 2.36, z0 + .03, 'lack')
            Q(b, xb - .04, .58, xb, 2.36, z0 + .03, 'lack')
            b.quader(xa, 2.36, z0, xb, 2.44, -.04, 'lack', ohne='hlr')
            fluegel(b, xa, xb, 2.44, 3.0, z0 + .04, 5, 1, glas='bleiglas', rahmen='lack', fb=.035, sb=.025)
            b.viereck((xa, .58, -.0), (xa, .58, z0 + .02), (xa, 3.0, z0 + .02), (xa, 3.0, .0), 'lack')
            b.viereck((xb, .58, z0 + .02), (xb, .58, 0), (xb, 3.0, 0), (xb, 3.0, z0 + .02), 'lack')
        if markise:
            MY, MZ = 2.98, 1.15
            beide(b, [(-BL / 2 + .02, MY - .55, MZ), (BL / 2 - .02, MY - .55, MZ), (BL / 2 - .02, MY, .06), (-BL / 2 + .02, MY, .06)], 'stoff')
            beide(b, [(-BL / 2 + .02, MY - .72, MZ), (BL / 2 - .02, MY - .72, MZ), (BL / 2 - .02, MY - .55, MZ), (-BL / 2 + .02, MY - .55, MZ)], 'stoff')
            for x in (-BL / 2 + .05, BL / 2 - .05):
                stange(b, (x, MY - .56, MZ), (x, MY - .9, .06), .02, 'eisen')
    k = K._neu('stoff', None, .6)        # Markisentuch: Ecru mit graugrünen Streifen
    st = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .24)), .5)), .23, .27, 0, 1)
    c, r, nrm = K._altern(k, k.mix(st, (.70, .64, .50), (.26, .33, .28)), .85, .4, .1, .2, 0, (.10, .085, .07), 0, 0, None)
    k.fertig(c, r, nrm)
    b = K.teil('eg_laden', 'eg', art='laden', voll=1, breite=BL, gewicht=3, boden=1)
    ladenfeld(b)
    b = K.teil('eg_laden_m', 'eg', art='laden', voll=1, breite=BL, gewicht=1.2, boden=1)
    ladenfeld(b, markise=True)
    b = K.teil('eg_laden_tuer', 'eg', art='laden', voll=1, breite=BL, gewicht=1.6, boden=1)
    ladenfeld(b, tuer=True)

    # Speichertor: Bogen, zwei Brettflügel mit langen Bändern
    WP, HP = 1.9, 2.15
    LP = bogen('segment', -WP / 2, WP / 2, 0, HP, .28, n=8)
    b = K.teil('eg_tor', 'eg', art='tor', loch=LP, sitz=.04, gewicht=2, boden=1, breit=1)
    b.zug([(0, 0), (0, -.14)], LP[1:] + LP[:1], 'leib', zu=False)
    bogenstrek(b, LP, .20)
    b.scheibe(LP, -.14, 'bretter')
    b.quader(-.015, 0, -.14, .015, HP + .27, -.115, 'bretter', ohne='hou')
    for s in (-1, 1):
        for y in (.35, 1.1, 1.85):
            x0, x1 = sorted((s * WP / 2, s * .25))
            Q(b, x0, y - .03, x1, y + .03, -.134, 'eisen')
        for h_ in (.5, HP - .1):   # Prellsteine und Angelsteine aus Blaustein
            b.quader(s * WP / 2 - .09, h_ - .12, 0, s * WP / 2 + .09, h_ + .12, .03, 'hart', ohne='h')
    b.quader(-WP / 2 - .1, -.04, 0, WP / 2 + .1, 0, .2, 'hart', ohne='hu')

    # ---------- Freitreppe (Stoep): Podest vor der Tür, die Stufen laufen an der Wand entlang hinunter; Eisengeländer, darunter die Tür zum Souterrain ----------
    SH = 1.10

    def treppe(name, gespiegelt):
        b = K.teil(name, 'treppe', boden=1, gewicht=1)
        n, tr, px, pz = 5, .27, .72, 1.0
        st = SH / (n + 1)
        b.viereck((-px, SH, 0), (-px, SH, pz), (px, SH, pz), (px, SH, 0), 'hart')
        Q(b, -px, 0, px, SH, pz, 'hart')
        b.viereck((-px, 0, 0), (-px, 0, pz), (-px, SH, pz), (-px, SH, 0), 'hart')
        stirn = [(px, 0), (px + n * tr, 0)]
        for i in range(1, n + 1):
            x, y, yo = px + (i - 1) * tr, SH - i * st, SH - (i - 1) * st
            b.viereck((x, y, pz), (x, y, 0), (x, yo, 0), (x, yo, pz), 'hart')
            b.viereck((x, y, 0), (x, y, pz), (x + tr, y, pz), (x + tr, y, 0), 'hart')
        for i in range(n, 0, -1):
            stirn += [(px + i * tr, SH - i * st), (px + (i - 1) * tr, SH - i * st)]
        stirn.append((px, SH))
        b.flaeche([(x, y, pz) for x, y in stirn], 'hart')
        xe = px + n * tr
        b.viereck((xe, 0, pz), (xe, 0, 0), (xe, st, 0), (xe, st, pz), 'hart')
        b.quader(-.52, 0, pz, .30, .90, pz + .012, 'bretter', ohne='hu')       # Tür zum Souterrain unter dem Podest
        b.quader(-.58, .90, pz, .36, .98, pz + .025, 'hart', ohne='hu')
        # Geländer
        gh, zg = .92, pz - .04
        pf = [(-px + .04, SH), (px - .04, SH), (xe - .06, st)]
        for x, y in pf:
            b.quader(x - .02, y, zg - .02, x + .02, y + gh + .06, zg + .02, 'eisen', ohne='u')
            b.dreh([(.0, 0), (.035, .02), (.04, .05), (.0, .10)], x, zg, 4, 'eisen', y0=y + gh + .06)
        stange(b, (pf[0][0], SH + gh, zg), (pf[1][0], SH + gh, zg), .03, 'eisen')
        stange(b, (pf[1][0], SH + gh, zg), (pf[2][0], st + gh, zg), .03, 'eisen')
        stange(b, (pf[0][0], SH + .14, zg), (pf[1][0], SH + .14, zg), .02, 'eisen')
        for i in range(1, 6):
            x = pf[0][0] + (pf[1][0] - pf[0][0]) * i / 6
            beide(b, [(x - .009, SH + .14, zg), (x + .009, SH + .14, zg), (x + .009, SH + gh, zg), (x - .009, SH + gh, zg)], 'eisen')
        for i in range(1, n):
            x = px + (i - .5) * tr
            y0 = SH - i * st
            y1 = SH + gh + (st - SH) * (x - pf[1][0]) / (pf[2][0] - pf[1][0])
            beide(b, [(x - .009, y0, zg), (x + .009, y0, zg), (x + .009, y1, zg), (x - .009, y1, zg)], 'eisen')
        stange(b, (-px + .04, SH + gh, zg), (-px + .04, SH + gh, .02), .03, 'eisen')
        for z in (.3, .62):
            beide(b, [(-px + .04, SH, z - .009), (-px + .04, SH, z + .009), (-px + .04, SH + gh, z + .009), (-px + .04, SH + gh, z - .009)], 'eisen')
        if gespiegelt:
            spiegle(b)
        return b
    treppe('treppe', False)
    treppe('treppe_l', True)

    # ---------- Kellerfenster im Sockel; eine Spielart mit abgestelltem Fahrrad davor ----------
    WK, HK = .84, .44
    LK = bogen('gerade', -WK / 2, WK / 2, 0, HK)

    def kellerfenster(b):
        b.zug([(0, 0), (0, -.07)], LK, 'leib')
        b.zug([(0, -.07), (-.045, -.07), (-.045, -.11)], LK, 'weiss')
        Q(b, -WK / 2 + .045, .045, WK / 2 - .045, HK - .045, -.105, 'glas')
        Q(b, -.012, .045, .012, HK - .045, -.10, 'weiss')
        for i in range(5):
            x = -WK / 2 + (i + .5) * WK / 5
            Q(b, x - .008, 0, x + .008, HK, -.02, 'eisen')
        b.quader(-WK / 2 - .06, HK, 0, WK / 2 + .06, HK + .07, .02, 'hart', ohne='hu')

    def rad(b, x0, z0, neig=R(5)):
        """Hollandrad auf dem Ständer, parallel zur Wand"""
        cn, sn = math.cos(neig), math.sin(neig)
        P = lambda u, v, w=0.: (x0 + u, v * cn, z0 + w - v * sn)
        rr, n = .345, 12
        for ax in (0., 1.08):
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                beide(b, [P(ax + (rr - .035) * math.cos(a0), rr + (rr - .035) * math.sin(a0)), P(ax + rr * math.cos(a0), rr + rr * math.sin(a0)), P(ax + rr * math.cos(a1), rr + rr * math.sin(a1)), P(ax + (rr - .035) * math.cos(a1), rr + (rr - .035) * math.sin(a1))], 'reifen')
            for i in range(3):
                t = math.pi * i / 3 + .3
                c, s = math.cos(t), math.sin(t)
                beide(b, [P(ax - (rr - .035) * c - s * .006, rr - (rr - .035) * s + c * .006), P(ax + (rr - .035) * c - s * .006, rr + (rr - .035) * s + c * .006), P(ax + (rr - .035) * c + s * .006, rr + (rr - .035) * s - c * .006), P(ax - (rr - .035) * c + s * .006, rr - (rr - .035) * s - c * .006)], 'zink')
        HR, VR, TL_, SI, KO, KU = (0, rr), (1.08, rr), (.44, .30), (.30, .84), (.86, .93), (.90, .70)
        for p, q in ((HR, TL_), (HR, SI), (TL_, SI), (SI, KO), (TL_, KU), (KU, VR), (KU, (.84, 1.10)), (SI, (.27, .97))):
            stange(b, P(*p), P(*q), .03, 'radlack')
        stange(b, P(.82, 1.10, -.27), P(.82, 1.10, .27), .025, 'zink')           # Lenker
        for w in (-.27, .27):
            stange(b, P(.82, 1.10, w), P(.66, 1.08, w), .028, 'reifen')
        b.flaeche([P(.14, .99, -.07), P(.14, .99, .07), P(.40, 1.0, .04), P(.40, 1.0, -.04)][::-1], 'reifen')   # Sattel
        b.flaeche([P(.14, .95, -.07), P(.14, .95, .07), P(.40, .96, .04), P(.40, .96, -.04)], 'reifen')
        beide(b, [P(-.30, .74, -.07), P(-.30, .74, .07), P(.20, .74, .07), P(.20, .74, -.07)], 'radlack')            # Gepäckträger
        stange(b, P(-.02, rr), P(-.26, .74), .018, 'radlack')
        stange(b, P(.50, .30), P(.42, .02, .16), .02, 'zink')                    # Ständer
        k0, k1, kb, kh = 1.00, 1.38, .21, (.86, 1.10)                            # Kiste vorn
        for (ua, wa), (ub, wb) in (((k0, -kb), (k1, -kb)), ((k1, -kb), (k1, kb)), ((k1, kb), (k0, kb)), ((k0, kb), (k0, -kb))):
            beide(b, [P(ua, kh[0], wa), P(ub, kh[0], wb), P(ub, kh[1], wb), P(ua, kh[1], wa)], 'kiste')
        b.flaeche([P(k0, kh[0], -kb), P(k1, kh[0], -kb), P(k1, kh[0], kb), P(k0, kh[0], kb)][::-1], 'kiste')
        b.flaeche([P(k0, kh[0] + .02, -kb), P(k1, kh[0] + .02, -kb), P(k1, kh[0] + .02, kb), P(k0, kh[0] + .02, kb)], 'kiste')
    K.farbton('reifen', (.02, .02, .022), rau=.8, schmutz=.3, var=.1, dichte=.6)
    K.farbton('radlack', (.03, .035, .04), rau=.4, schmutz=.3, var=.2)
    K.foto('kiste', 'PaintedWood009C', 1.1, hell=.30, farbe=(1., .78, .5), schmutz=.6, var=.1, streifen=.2, relief=.6, kante=.003, dichte=.7)
    b = K.teil('keller', 'keller', loch=LK, sitz=.12, gewicht=5)
    kellerfenster(b)
    b = K.teil('keller_rad', 'keller', loch=LK, sitz=.12, gewicht=1.1)
    kellerfenster(b)
    rad(b, -.62, 1.28)
    b = K.teil('keller_rad_b', 'keller', loch=LK, sitz=.12, gewicht=.5)
    kellerfenster(b)
    rad(b, -.46, 1.3)
    spiegle(b)

    # ---------- Bänder ----------
    b = K.teil('sims', 'sims', breite=1.6)       # schmales weißes Gesims am Fuß des Giebels und unter der Traufe
    b.profil([(0, -.19), (.03, -.19), (.03, -.11), (.09, -.07), (.12, -.03), (.10, 0), (0, 0)], 0, 1.6, 'weiss')
    b = K.teil('sockel', 'sockel', breite=2.0, boden=1)     # Blaustein
    b.profil([(0, 0), (.04, 0), (.04, .26), (.025, .30), (0, .30)], 0, 2.0, 'hart')
    b = K.teil('band', 'band', breite=2.0)       # Specklage: heller Steinstreifen im Ziegel
    b.profil([(0, -.045), (.018, -.045), (.018, .045), (0, .045)], 0, 2.0, 'stein')

    # ---------- Giebel ----------
    # Tuitgiebel: schlichte Schräge mit Schultern, oben ein gerader Aufsatz mit Steinabdeckung (Speicher und einfache Häuser)
    tw, th = .40, AH + .85
    b, pf = giebel(K, 'krone_tuit', [(GB, 0), (GB, .50), (GB - .32, .50), (GB - .32, .72), (GB / 2 + tw, dachlinie(GB / 2 + tw) + .30), (GB / 2 + tw, th)], 4)
    for s in (-1, 1):
        xm = GB / 2 + s * (GB / 2 - .16)
        b.quader(xm - .21, .50, ZR - .02, xm + .21, .57, ZF + .04, 'stein')
    b.quader(GB / 2 - tw - .06, th, ZR - .03, GB / 2 + tw + .06, th + .08, ZF + .05, 'stein')
    b.flaeche([(GB / 2 - tw - .02, th + .08, ZF + .03), (GB / 2 + tw + .02, th + .08, ZF + .03), (GB / 2, th + .34, ZF + .03)], 'stein')
    b.flaeche([(GB / 2 - tw - .02, th + .08, ZR), (GB / 2 + tw + .02, th + .08, ZR), (GB / 2, th + .34, ZR)][::-1], 'stein')
    b.viereck((GB / 2 + tw + .02, th + .08, ZF + .03), (GB / 2 + tw + .02, th + .08, ZR), (GB / 2, th + .34, ZR), (GB / 2, th + .34, ZF + .03), 'stein')
    b.viereck((GB / 2 - tw - .02, th + .08, ZR), (GB / 2 - tw - .02, th + .08, ZF + .03), (GB / 2, th + .34, ZF + .03), (GB / 2, th + .34, ZR), 'stein')
    luke(b, GB / 2, .50, .95, 1.45)
    luke(b, GB / 2, 2.45, .56, .78)
    hebebalken(b, GB / 2, AH + .30)
    for x in (GB / 2 - 1.35, GB / 2 + 1.35):
        anker(b, x, 1.0)

    # Treppengiebel: fünf Stufen je Seite mit Sandsteinplatten, helle Bänder, Aufsatz mit Bekrönung
    n, sw = 5, GB / 2 / 5.62
    ys = [(i + 1) * sw * TAN + .04 + .20 for i in range(n)]
    top = AH + .62
    re = [(GB, 0)]
    for i in range(n):
        re += [(GB - i * sw, ys[i]), (GB - (i + 1) * sw, ys[i])]
    re.append((GB - n * sw, top))
    b, pf = giebel(K, 'krone_stufe', re, 3)
    for i in range(n):
        for s in (-1, 1):
            x0, x1 = sorted((GB / 2 + s * (GB / 2 - i * sw + .035), GB / 2 + s * (GB / 2 - (i + 1) * sw - .0)))
            b.quader(x0, ys[i], ZR - .02, x1, ys[i] + .065, ZF + .04, 'stein', ohne='u')
    b.quader(n * sw - .04, top, ZR - .02, GB - n * sw + .04, top + .07, ZF + .04, 'stein', ohne='u')
    b.quader(GB / 2 - .13, top + .07, ZR + .05, GB / 2 + .13, top + .30, ZF, 'stein', ohne='u')
    b.dreh([(.0, 0), (.10, .03), (.12, .12), (.06, .22), (.0, .30)], GB / 2, (ZF + ZR) / 2 + .02, 6, 'stein', y0=top + .30)
    for y in (ys[0] - .30, ys[1] + .12, ys[2] + .25, ys[3] + .30):
        band_im_giebel(b, pf, y)
    luke(b, GB / 2, .22, .95, 1.42)
    luke(b, GB / 2, 2.32, .56, .80)
    hebebalken(b, GB / 2, AH + .12)
    for x in (GB / 2 - 1.5, GB / 2 + 1.5):
        anker(b, x, 1.05)

    # Halsgiebel: hoher schmaler Hals, links und rechts Klauenstücke aus Sandstein, darüber ein Segmentgiebel
    hw, hy, kl = 1.28, AH + .50, 3.2
    klaue = bezier((GB - .08, .45), (GB - .10, 1.35), (GB - 1.25, 1.55), (GB / 2 + hw, kl), 8)
    r_ = ((hw + .14) ** 2 + .52 ** 2) / (2 * .52)
    bog = [(GB / 2 + r_ * math.sin(t), hy + .12 + .52 - r_ + r_ * math.cos(t)) for t in np.linspace(math.asin((hw + .14) / r_), 0, 6)]
    b, pf = giebel(K, 'krone_hals', [(GB, 0), (GB, .45)] + klaue + [(GB / 2 + hw, hy), (GB / 2 + hw + .14, hy), (GB / 2 + hw + .14, hy + .12)] + bog[1:], 3, flanke='steing')
    for s in (-1, 1):
        kp = [(GB / 2 + hw, .45)] + klaue
        if s < 0:
            kp = [(GB - x, y) for x, y in reversed(kp)]
        b.flaeche([(x, y, ZF + .025) for x, y in kp], 'steing')
        kreis(b, GB / 2 + s * (GB / 2 - .50), .90, .27, ZF + .045, 'steing', 8)
        kreis(b, GB / 2 + s * (hw + .26), kl - .42, .15, ZF + .045, 'steing', 8)
        x0, x1 = sorted((GB / 2 + s * (GB / 2 + .03), GB / 2 + s * hw))
        b.quader(x0, .39, ZR, x1, .46, ZF + .05, 'steing', ohne='hu')
    kopf = [(GB / 2 - hw - .14, hy), (GB / 2 + hw + .14, hy), (GB / 2 + hw + .14, hy + .12)] + bog[1:] + [(GB - x, y) for x, y in reversed(bog[:-1])] + [(GB / 2 - hw - .14, hy + .12)]
    b.flaeche([(x, y, ZF + .03) for x, y in kopf], 'steing')
    b.quader(GB / 2 - hw - .18, hy - .03, ZF, GB / 2 + hw + .18, hy + .09, ZF + .10, 'steing', ohne='h')
    innen = [(GB / 2 + (x - GB / 2) * .78, hy + .14 + (y - hy - .12) * .70) for x, y in [(GB / 2 + hw + .14, hy + .12)] + bog[1:] + [(GB - x, y) for x, y in reversed(bog[:-1])]]
    b.flaeche([(x, y, ZF + .045) for x, y in innen], 'ziegel')
    luke(b, GB / 2, .62, .95, 1.50)
    kreis(b, GB / 2, 3.02, .33, ZF + .03, 'steing', 12, ry=.26)
    kreis(b, GB / 2, 3.02, .25, ZF + .04, 'glas', 12, ry=.18)
    hebebalken(b, GB / 2, AH - .08)
    for x in (GB / 2 - .9, GB / 2 + .9):
        anker(b, x, 1.2)

    # Glockengiebel: geschwungener Umriss mit Sandsteinkante, runder Kopf mit Bekrönung
    schw = bezier((GB, .80), (GB - .60, .95), (GB - 1.50, 1.70), (GB - 1.72, 2.85), 6)
    kopfb = bezier((GB / 2 + 1.40, 4.05), (GB / 2 + 1.40, 4.78), (GB / 2 + .75, 5.02), (GB / 2, 5.02), 5)
    b, pf = giebel(K, 'krone_glocke', [(GB, 0)] + schw + kopfb, 3, flanke=None)
    b.zug([(.03, ZR), (.03, ZF + .04), (-.16, ZF + .04), (-.16, ZF)], pf, 'steing', zu=False)
    for s in (-1, 1):
        kreis(b, GB / 2 + s * (GB / 2 - .33), 1.10, .20, ZF + .06, 'steing', 8)
    b.quader(GB / 2 - .34, 5.02, ZR + .04, GB / 2 + .34, 5.10, ZF + .06, 'steing', ohne='u')
    b.dreh([(.0, 0), (.13, .02), (.17, .14), (.09, .28), (.05, .36), (.0, .44)], GB / 2, (ZF + ZR) / 2 + .02, 6, 'steing', y0=5.10)
    luke(b, GB / 2, .78, .95, 1.50)
    giebelfenster(b, GB / 2, 2.78, .62, .70, 2, 2)
    hebebalken(b, GB / 2, AH + .22)
    for x in (GB / 2 - .95, GB / 2 + .95):
        anker(b, x, 1.4)
    band_im_giebel(b, pf, .62 - .2)

    # Lijstgiebel: gerades weißes Holzgesims auf Konsolen, darüber die steile Dachfläche mit der Hebegaube
    b = K.teil('krone_lijst', 'krone', breite=GB, gleich=1, gewicht=6)
    b.profil([(0, 0), (.06, 0), (.06, .46), (.10, .52), (.34, .58), (.40, .66), (.40, .76), (.36, .82), (0, .82)], 0, GB, 'weissg', enden=True)
    for i in range(5):
        x = .45 + i * (GB - .9) / 4
        b.flaeche([(x - .07, .52, .06), (x - .07, .52, .32), (x - .07, .34, .26), (x - .07, .10, .10), (x - .07, .10, .06)][::-1], 'weissg')
        b.flaeche([(x + .07, .52, .06), (x + .07, .52, .32), (x + .07, .34, .26), (x + .07, .10, .10), (x + .07, .10, .06)], 'weissg')
        b.viereck((x - .07, .10, .10), (x + .07, .10, .10), (x + .07, .34, .26), (x - .07, .34, .26), 'weissg')
        b.viereck((x - .07, .34, .26), (x + .07, .34, .26), (x + .07, .52, .32), (x - .07, .52, .32), 'weissg')
    for i in range(4):   # Felder im Fries
        x = .45 + (i + .5) * (GB - .9) / 4
        b.quader(x - .42, .14, .06, x + .42, .40, .075, 'weissg', ohne='h')
    yo, ho = AH + .22, .9
    b.flaeche([(.02, .82, .34), (GB - .02, .82, .34), (GB / 2 + ho, yo, .04), (GB / 2 - ho, yo, .04)], 'pfanne')
    b.flaeche([(GB - .02, .82, .34), (GB - .02, .82, 0), (GB / 2 + ho, yo, 0), (GB / 2 + ho, yo, .04)], 'pfanne')
    b.flaeche([(.02, .82, 0), (.02, .82, .34), (GB / 2 - ho, yo, .04), (GB / 2 - ho, yo, 0)], 'pfanne')
    b.quader(GB / 2 - ho - .03, yo, -.3, GB / 2 + ho + .03, yo + .07, .07, 'zink', ohne='u')
    gx, gy = .66, 2.62   # Hebegaube
    b.quader(GB / 2 - gx, .82, .05, GB / 2 + gx, gy, .36, 'weissg', ohne='hu')
    b.profil([(.05, gy), (.36, gy), (.44, gy + .05), (.44, gy + .10), (.05, gy + .16)], GB / 2 - gx - .08, GB / 2 + gx + .08, 'weissg', enden=True)
    b.flaeche([(GB / 2 - gx - .08, gy + .10, .44), (GB / 2 + gx + .08, gy + .10, .44), (GB / 2, gy + .52, .44)], 'weissg')
    b.viereck((GB / 2 + gx + .08, gy + .10, .44), (GB / 2 + gx + .08, gy + .10, .05), (GB / 2, gy + .52, .05), (GB / 2, gy + .52, .44), 'zink')
    b.viereck((GB / 2 - gx - .08, gy + .10, .05), (GB / 2 - gx - .08, gy + .10, .44), (GB / 2, gy + .52, .44), (GB / 2, gy + .52, .05), 'zink')
    luke(b, GB / 2, .98, .86, 1.36, z=.36)
    hebebalken(b, GB / 2, gy + .26, lang=1.35)

    # ---------- Dach und Anbauten ----------
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=1)
    b.quader(-.30, -.9, -.24, .30, 1.45, .24, 'ziegel', ohne='uo')
    b.quader(-.34, 1.45, -.28, .34, 1.53, .28, 'stein')
    for x in (-.14, .14):
        b.dreh([(.085, 1.53), (.10, 1.57), (.075, 1.86), (.09, 1.89), (.06, 1.90)], x, 0, 6, 'ton')
    b = K.teil('anbau_anker', 'anbau', platz='grenze', hoehe=.0, anteil=.92, geschosse='og')   # Maueranker auf Höhe der Balkenlage
    b.quader(-.017, -.24, 0, .017, .24, .03, 'eisen', ohne='h')
    b.quader(-.05, -.03, 0, .05, .03, .022, 'eisen', ohne='h')
    b = K.teil('anbau_lampe', 'anbau', hoehe=2.75, anteil=.07)
    laterne(b)
    blumen(K)
    b = K.teil('anbau_schild', 'anbau', platz='grenze', hoehe=3.05, anteil=.3, geschosse='eg')   # Aushängeschild am Eisenarm
    stange(b, (0, .42, .0), (0, .42, .85), .025, 'eisen')
    stange(b, (0, .10, .0), (0, .42, .45), .02, 'eisen')
    b.quader(-.02, -.12, .22, .02, .36, .82, 'lack')
    b.quader(-.025, -.06, .28, .025, .30, .76, 'weiss', ohne='ouhv')

    # ---------- Kachelbare Flächen ----------
    if not ROH:
        kachel(K, 'ziegel', ZIEGEL, ZBREIT, hell=HELL)
        kachel(K, 'rot', 'Bricks085', 2.2, hell=HELL, stapel=True)
        kachel(K, 'dach', 'roof_09', 2.6, orm=True)

    # ---------- Regeln ----------
    DUNKEL = ['#6e4638', '#5f3c32', '#7a4c3a', '#523630', '#845240', '#4a3430', '#684036', '#3e302c', '#73503f', '#5a4038', '#8a5a48', '#7d4a3c']   # Ziegeltöne von fast Schwarz bis Rotbraun (das Wandbild ist dunkler als die Farbe)
    AKZ = ['#17301f', '#122619', '#1b3a26', '#1d1d1c', '#17301f', '#4f1714', '#1c2b3f', '#122619', '#2e2118']   # Grachtengrün, Schwarz, Ochsenblut, dunkles Blau
    grund = {
        'feld': [1.7, 2.1], 'geschoss': G, 'erdgeschoss': EG, 'rand': .35,
        'wand': {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .4, 'algen': .3, 'flecken': .25},
        'farben': {'wand': DUNKEL, 'akzent': AKZ},
        'dach': {'form': 'sattel', 'neigung': NEIG, 'ueberstand': .12, 'zurStrasse': 1, 'kachel': 'dach', 'farbe': DACHFARBE, 'kamine': .8},
        'haus': {'breite': [5.2, 7.6], 'traufsprung': 1.7}, 'hochparterre': [.9, 1.4],
        'balkon': 0, 'edel': 0, 'band': .3, 'baender': 'alle', 'dg': 0, 'krone': 1, 'symmetrie': .45,
        'tueren': {'abstand': 9, 'mitte': .25, 'wand': 2.4}, 'hof': {'fenster': .7}, 'glas': {'spiegel': .34},
    }
    if ROH:
        roh(K, BILD or os.path.join(AUS, 'roh.png'))
        return
    K.regeln = grund
    backe(K, {'treppe': (-.72, 0, 2.07, SH), 'treppe_l': (-2.07, 0, .72, SH), 'keller_rad': (-WK / 2 - .06, 0, WK / 2 + .06, HK + .07), 'keller_rad_b': (-WK / 2 - .06, 0, WK / 2 + .06, HK + .07)})
    T = lambda n, **k: (n, k)
    FENSTER = ['og_schuif', 'og_schuif_auf', 'og_schuif_gard', 'og_empire', 'og_empire_gard', 'og_kruis', 'og_kruis_zu']
    GIEBEL = ['krone_lijst', 'krone_hals', 'krone_glocke', 'krone_stufe', 'krone_tuit']
    REST = ['sims', 'sockel', 'band', 'dach_kamin', 'anbau_anker', 'anbau_lampe', 'anbau_blumen']
    spielart(K, 'amsterdam', FENSTER + ['eg_fenster', 'eg_fenster_b', 'eg_tuer', 'eg_tuer_b', 'treppe', 'treppe_l', 'keller', 'keller_rad', 'keller_rad_b'] + GIEBEL + REST, grund, ['ziegel', 'dach'])
    laden = json.loads(json.dumps(grund))
    del laden['hochparterre']
    laden.update(erdgeschoss=3.6, tueren={'abstand': 7, 'mitte': .1, 'wand': 2.4})
    spielart(K, 'amsterdam_laden', FENSTER + ['eg_laden', 'eg_laden_m', 'eg_laden_tuer', T('eg_fenster', gewicht=.7, sitz=.75), 'eg_tuer', 'eg_tuer_b'] + GIEBEL + REST + ['anbau_schild'], laden, ['ziegel', 'dach'])
    lager = json.loads(json.dumps(grund))
    del lager['hochparterre']
    lager.update(feld=[2.6, 3.2], geschoss=3.2, erdgeschoss=3.5, rand=.5, balkon=1, balkonGeschosse=list(range(1, 12)), band=.15, symmetrie=1, haus={'breite': [6.4, 9.6], 'traufsprung': 2.2},
                 tueren={'abstand': 14, 'mitte': .2, 'wand': 3}, farben={'wand': ['#7a4c3a', '#6e4638', '#8a5a48', '#94604a', '#845240', '#5f3c32', '#9a6248'], 'akzent': ['#17301f', '#3b2a1e', '#4f1714', '#1d1d1c', '#2b3a44', '#5a4a36']})
    lager['dach']['kamine'] = .15
    spielart(K, 'amsterdam_lager', ['og_bogen', 'og_bogen_zu', 'og_luke', 'og_luke_auf', T('eg_tor', gewicht=2.5), T('og_bogen', rolle='eg', art='fenster', sitz=1.25, gewicht=3, familie=None), T('og_bogen_zu', rolle='eg', art='fenster', sitz=1.25, gewicht=1.5, familie=None),
                                    T('eg_tuer_b', gewicht=1), T('krone_tuit', gewicht=5), T('krone_stufe', gewicht=1), 'sims', 'sockel', 'band', 'dach_kamin', 'anbau_anker', 'anbau_lampe'], lager, ['ziegel', 'dach'])
    hanse = json.loads(json.dumps(grund))
    del hanse['hochparterre']
    hanse.update(feld=[1.9, 2.5], geschoss=3.3, erdgeschoss=3.9, rand=.5, haus={'breite': [6.6, 10], 'traufsprung': 2.0}, band=.2, symmetrie=.7, tueren={'abstand': 11, 'mitte': .6, 'wand': 2.6},
                 wand={'name': 'rot', 'kachel': 'rot', 'abplatzen': 0, 'feucht': .4, 'algen': .25, 'flecken': .5, 'gewicht': 1.2, 'farben': ['#a8624c', '#985642', '#b26e54', '#8c4e3e', '#a05c48', '#804a3c']},
                 waende=[{'name': 'schlamm', 'kachel': 'rot', 'abplatzen': 0, 'feucht': .45, 'algen': .3, 'flecken': .3, 'gewicht': .8, 'farben': ['#e9e2d0', '#d9c08a', '#c9d3d8', '#e3b9a0', '#b8c9b0', '#f0ead9', '#d6a26e', '#aebfcf', '#e6d7a8', '#cf8f78']}],   # geschlämmter Backstein: die Ziegel bleiben unter der Farbe sichtbar, so passt der Giebel zur Wand
                 farben={'wand': ['#c9765a'], 'akzent': ['#1d3a2a', '#3a2418', '#5a1c18', '#22344a', '#1d1d1c', '#3f4a2a']})
    hanse['dach'].update(kamine=.6)
    spielart(K, 'amsterdam_hanse', ['og_empire', 'og_empire_gard', 'og_kruis', 'og_kruis_zu', T('eg_fenster', sitz=.85), T('eg_fenster_b', sitz=.85), T('eg_tor', gewicht=1.3, breit=None), 'eg_tuer', 'eg_tuer_b', T('krone_stufe', gewicht=4), T('krone_glocke', gewicht=3), T('krone_hals', gewicht=1.5),
                                    T('krone_tuit', gewicht=1.5), 'sims', 'sockel', 'band', 'dach_kamin', 'anbau_anker', 'anbau_lampe', 'anbau_blumen'], hanse, ['rot', 'dach'])
    fertig(K, ['amsterdam_laden', 'amsterdam_lager', 'amsterdam_hanse', 'amsterdam'])


# =====================================================================================================================
# Satz b: Backstein-Zeilen von 1900 bis 1935 (amsterdam_neu) und die Häuser des Nordens (amsterdam_nord)
# =====================================================================================================================
def seit(b, ab, fn):
    """Versetzt alle Punkte, die seit dem Stand ab dazugekommen sind: so entstehen Fenster in Seitenwänden und offen stehende Flügel"""
    b.v[ab:] = [fn(*q) for q in b.v[ab:]]


def doppelt(b, ab):
    """Alle Flächen seit dem Stand ab auch von hinten sichtbar machen"""
    b.f += [(idx[::-1], m, uv[::-1] if uv else None) for idx, m, uv in b.f[ab:]]


def offen(b, x0, x1, y0, y1, z, winkel, **kw):
    """Nach außen aufgeschlagener Flügel, Band an der Seite x1"""
    Q(b, min(x0, x1), y0, max(x0, x1), y1, z - .07, 'dunkel')
    w, c, s = abs(x1 - x0), math.cos(R(winkel)), math.sin(R(winkel))
    r = 1 if x1 > x0 else -1
    pv, pf = len(b.v), len(b.f)
    fluegel(b, 0, w, y0, y1, 0, **kw)
    if r > 0:
        seit(b, pv, lambda x, y, zz: (x1 + (x - w) * c + zz * s, y, z - (x - w) * s + zz * c))
    else:
        seit(b, pv, lambda x, y, zz: (x1 + x * c - zz * s, y, z + x * s + zz * c))
    doppelt(b, pf)


def bogenband(b, L, h, mat, z=.008):
    """Band, das dem Bogen einer Öffnung folgt (Rollschicht oder gestrichene Einfassung)"""
    ob, aus = L[2:], []
    for i, (x, y) in enumerate(ob):
        xa, ya = ob[max(0, i - 1)]
        xb, yb = ob[min(len(ob) - 1, i + 1)]
        l = math.hypot(xb - xa, yb - ya)
        aus.append((x + (yb - ya) / l * h, y - (xb - xa) / l * h))
    for i in range(len(ob) - 1):
        b.viereck((ob[i][0], ob[i][1], z), (aus[i][0], aus[i][1], z), (aus[i + 1][0], aus[i + 1][1], z), (ob[i + 1][0], ob[i + 1][1], z), mat)


def gaube(K, name, GW, GH, neig, giebel=0., nx=2, ny=2, teile=1, gewicht=1):
    """Dachgaube: Ursprung auf der Dachfläche, x längs der Traufe, z zur Traufe hin. giebel: Neigung des eigenen Satteldachs in Grad, 0 = flaches Zinkdach (die breite holländische Dakkapel)"""
    b = K.teil(name, 'dach', art='gaube', gewicht=gewicht, neigung=neig)
    tan, ZG = math.tan(R(neig)), .30
    YR = -tan * ZG                       # Dachfläche unter der Front
    YT = YR + GH
    for s in (-1, 1):                    # Wangen, reichen etwas unter die Dachfläche
        x = s * GW / 2
        pk = [(x, YR - .14, ZG), (x, YT - .02, -(YT - .02) / tan), (x, YT - .02, ZG)]
        b.flaeche(pk if s > 0 else pk[::-1], 'weiss')
    Q(b, -GW / 2, YR - .14, GW / 2, YR + .12, ZG, 'weiss')
    wb = (GW - .12) / teile
    for i in range(teile):
        fluegel(b, -GW / 2 + .06 + i * wb, -GW / 2 + .06 + (i + 1) * wb, YR + .12, YT - .10, ZG, nx, ny, fb=.05)
    Q(b, -GW / 2, YR + .12, -GW / 2 + .06, YT - .10, ZG, 'weiss')
    Q(b, GW / 2 - .06, YR + .12, GW / 2, YT - .10, ZG, 'weiss')
    if not giebel:
        Q(b, -GW / 2, YT - .10, GW / 2, YT, ZG, 'weiss')
        b.quader(-GW / 2 - .09, YT, -(YT + .0) / tan - .05, GW / 2 + .09, YT + .12, ZG + .12, 'weissg', ohne='ho')
        b.viereck((-GW / 2 - .09, YT + .12, ZG + .12), (GW / 2 + .09, YT + .12, ZG + .12), (GW / 2 + .09, YT + .12, -(YT + .12) / tan), (-GW / 2 - .09, YT + .12, -(YT + .12) / tan), 'zink')
        return b
    tg, e = math.tan(R(giebel)), GW / 2 + .09
    YF, ye, zf = YT + GW / 2 * tg, YT - .09 * tg, ZG + .10
    b.flaeche([(-GW / 2, YT - .10, ZG), (GW / 2, YT - .10, ZG), (GW / 2, YT, ZG), (0, YF, ZG), (-GW / 2, YT, ZG)], 'weiss')
    for s in (-1, 1):
        pk = [(s * e, ye, zf), (s * e, ye, -ye / tan), (0, YF + .01, -YF / tan), (0, YF + .01, zf)]
        b.flaeche(pk if s > 0 else pk[::-1], 'pfanne')
        pk = [(s * e, ye, zf), (0, YF + .01, zf), (0, YF - .07, zf), (s * e, ye - .07, zf)]   # Windbrett
        b.flaeche(pk if s > 0 else pk[::-1], 'weiss')
    return b


def satz_b():
    K = Bausatz('amsterdam_neu', LIB, AUS)
    ohne_wand(K)
    stoffe(K, 'Bricks101', 1.9)
    K.foto('klinker', ZIEGEL, ZBREIT, hell=.075, farbe=(1., .88, .95), schmutz=.5, var=.1, streifen=.3, moos=.3, relief=1., kante=.004, dichte=.6)   # dunkler Klinker des Sockels
    K.farbton('teer', (.022, .022, .025), rau=.8, schmutz=.6, var=.25, dichte=.5)                                                               # geteerter Sockel der dänischen Häuser
    K.farbton('laub', (.07, .17, .04), rau=.75, schmutz=.1, var=.5)
    K.farbton('bluete', (.72, .20, .34), rau=.7, schmutz=0, var=.55)
    G, EG = 3.0, 3.1

    # ---------- Backstein-Zeile: breites dreiteiliges Fenster, weißer Rahmen fast bündig, Flügel in der Akzentfarbe, Oberlichter mit kleinen Scheiben ----------
    W, H, SITZ = 1.90, 1.46, .66
    L = bogen('gerade', -W / 2, W / 2, 0, H)

    def dreiteil(b, leiter=True, gard=False, auf=False):
        """In der Mitte eine feste Scheibe, außen schmale Drehflügel, darüber ein Band von Oberlichtern. leiter: Flügel farbig mit liegenden Sprossen (Amsterdamer Schule), sonst alles weiß (Hamburg, Bremen)"""
        fl = 'lack' if leiter else 'weiss'
        blockrahmen(b, L)
        xa, xb, ya, yb = -W / 2 + KB, W / 2 - KB, KB, H - KB
        yo, z = yb - .34, -TL - .035
        xs = [xa, xa + (xb - xa) * .26, xb - (xb - xa) * .26, xb]
        b.quader(xa, yo - .03, -TL - .055, xb, yo + .03, -TL, 'weiss', ohne='hlr')          # Kämpfer
        for x in xs[1:3]:
            b.quader(x - .03, ya, -TL - .055, x + .03, yo - .03, -TL - .005, 'weiss', ohne='hou')
            Q(b, x - .03, yo + .03, x + .03, yb, z + .005, 'weiss')
        for i in range(3):
            x0, x1 = xs[i] + (.03 if i else 0), xs[i + 1] - (.03 if i < 2 else 0)
            fluegel(b, x0, x1, yo + .03, yb, z, ((4 if i == 1 else 2) if leiter else (2 if i == 1 else 1)), 1, glas='bleiglas' if leiter else 'glas', fb=.035, rahmen=fl)
            if i == 1:
                fluegel(b, x0, x1, ya, yo - .03, z, 1 if leiter else 2, 1, fb=.04 if leiter else .05, seiten=.24 if gard else 0)
            elif auf and i == 2:
                offen(b, x0, x1, ya, yo - .03, z, 62, nx=1, ny=3 if leiter else 1, rahmen=fl)
            else:
                fluegel(b, x0, x1, ya, yo - .03, z, 1, 3 if leiter else 1, rahmen=fl, glas='vitrage' if gard and not leiter else 'glas')
        bank(b, W)
        strek(b, W, H, h=.20)
    for name, gew, kw in (('og_neu', 5, {}), ('og_neu_gard', 3, {'gard': True}), ('og_neu_auf', 1.2, {'auf': True})):
        dreiteil(K.teil(name, 'og', loch=L, sitz=SITZ, gewicht=gew, familie='leiter'), **kw)
    for name, gew, kw in (('og_neu_w', 5, {}), ('og_neu_w_gard', 3, {'gard': True})):
        dreiteil(K.teil(name, 'og', loch=L, sitz=SITZ, gewicht=gew, familie='weiss'), leiter=False, **kw)

    # Balkon mit gemauerter Brüstung: Tür und Fenster in einem Rahmen
    HB = 2.06
    LBk = bogen('gerade', -W / 2, W / 2, 0, HB)
    b = K.teil('og_neu_balkon', 'og', loch=LBk, sitz=.06, gewicht=1, balkon=1)
    blockrahmen(b, LBk)
    xa, xb, ya, yb = -W / 2 + KB, W / 2 - KB, KB, HB - KB
    yo, z, xt = yb - .34, -TL - .035, -W / 2 + KB + .80
    b.quader(xa, yo - .03, -TL - .055, xb, yo + .03, -TL, 'weiss', ohne='hlr')
    b.quader(xt, ya, -TL - .055, xt + .06, yo - .03, -TL - .005, 'weiss', ohne='hou')
    fluegel(b, xa, xt, yo + .03, yb, z, 2, 1, glas='bleiglas', fb=.035, rahmen='lack')
    fluegel(b, xt + .06, xb, yo + .03, yb, z, 3, 1, glas='bleiglas', fb=.035, rahmen='lack')
    fluegel(b, xa, xt, ya, yo - .03, z, 1, 4, fb=.07, rahmen='lack')                     # Tür
    Q(b, xa + .07, ya + .07, xt - .07, ya + .50, z - .004, 'lack')
    Q(b, xt + .06, ya, xb, .82, z, 'lack')                                               # Holzbrüstung unter dem Fenster
    b.quader(xt + .06, .82, -TL - .055, xb, .88, -TL, 'weiss', ohne='hlr')
    fluegel(b, xt + .06, xb, .88, yo - .03, z, 2, 1, fb=.045, seiten=.2)
    strek(b, W, HB, h=.20)
    BX, BT, BH = 1.15, .95, .90
    b.quader(-BX, -.10, 0, BX, .0, BT, 'stein', ohne='h')
    b.quader(-BX, 0, BT - .12, BX, BH, BT, 'ziegel', ohne='u')
    for s in (-1, 1):
        x0, x1 = sorted((s * BX, s * (BX - .12)))
        b.quader(x0, 0, 0, x1, BH, BT - .12, 'ziegel', ohne='uhv')
        b.quader(x0 - .025, BH, 0, x1 + .025, BH + .06, BT - .12, 'stein', ohne='uhv')
    b.quader(-BX - .025, BH, BT - .145, BX + .025, BH + .06, BT + .025, 'stein', ohne='u')

    # Erker: gemauerter Kasten mit Fensterband, füllt Feld und Geschoss
    BE, EH, ET = 2.8, 3.0, .60
    X0, X1, FY0, FY1 = -BE / 2 + .30, BE / 2 - .30, .86, 2.40
    b = K.teil('erker_neu', 'erker', art='og', breite=BE)
    Q(b, -BE / 2, 0, X0, EH, 0, 'ziegel')
    Q(b, X1, 0, BE / 2, EH, 0, 'ziegel')
    b.quader(X0, 0, 0, X1, .80, ET, 'ziegel', ohne='hou')
    b.quader(X0 - .03, .80, 0, X1 + .03, FY0, ET + .03, 'stein', ohne='h')
    b.quader(X0 - .02, FY1, 0, X1 + .02, FY1 + .12, ET + .02, 'stein', ohne='h')
    b.quader(X0, FY1 + .12, 0, X1, EH, ET, 'ziegel', ohne='hou')
    for x in (X0, X1 - .09):
        b.quader(x, FY0, ET - .09, x + .09, FY1, ET, 'weiss', ohne='ou')
    fy = FY1 - .36
    Q(b, X0 + .09, fy - .03, X1 - .09, fy + .03, ET - .02, 'weiss')
    xs = [X0 + .09, X0 + .09 + .52, X1 - .09 - .52, X1 - .09]
    for i in range(3):
        fluegel(b, xs[i], xs[i + 1], fy + .03, FY1, ET - .03, 3 if i == 1 else 2, 1, glas='bleiglas', fb=.035, rahmen='lack')
        fluegel(b, xs[i], xs[i + 1], FY0, fy - .03, ET - .03, 1, 1 if i == 1 else 3, fb=.045, rahmen='weiss' if i == 1 else 'lack', seiten=.22 if i == 1 else 0)
    for s in (-1, 1):                    # Seitenfenster
        pv = len(b.v)
        fluegel(b, 0, ET - .09, fy + .03, FY1, -.03, 2, 1, glas='bleiglas', fb=.035, rahmen='lack')
        fluegel(b, 0, ET - .09, FY0, fy - .03, -.03, 1, 3, fb=.045, rahmen='lack')
        Q(b, 0, fy - .03, ET - .09, fy + .03, -.02, 'weiss')
        seit(b, pv, (lambda x, y, zz: (X1 + zz, y, ET - .09 - x)) if s > 0 else (lambda x, y, zz: (X0 - zz, y, x)))
    b = K.teil('erkerdach_neu', 'erkerdach', breite=BE)
    b.quader(X0 - .09, 0, 0, X1 + .09, .10, ET + .09, 'stein', ohne='ho')
    b.viereck((X0 - .09, .10, ET + .09), (X1 + .09, .10, ET + .09), (X1 + .09, .10, 0), (X0 - .09, .10, 0), 'zink')
    b = K.teil('erkerfuss_neu', 'erkerfuss', breite=BE)
    for i in range(3):                   # gestufte Auskragung aus Ziegel
        b.quader(X0 + i * .10, -.13 * (i + 1), 0, X1 - i * .10, -.13 * i, ET * (1 - i / 3.), 'ziegel', ohne='ho')

    # Haustür unter einem Betonvordach; das Türblatt mit hohem schmalem Leiterfenster
    def blatt_neu(b, x0, x1, hoch, z):
        Q(b, x0, 0, x1, hoch, z, 'lack')
        cx = (x0 + x1) / 2
        b.quader(x0 + .10, .16, z, x1 - .10, .76, z + .014, 'lack', ohne='h')
        fluegel(b, cx - .17, cx + .17, .98, hoch - .15, z + .02, 1, 4, fb=.03, sb=.02, rahmen='lack')
        Q(b, cx - .10, .83, cx + .10, .88, z + .004, 'messing')
        b.dreh([(.0, 0), (.022, .0), (.03, .02), (.018, .04), (.0, .045)], x1 - .07, z, 6, 'messing', y0=1.02)

    def neutuer(name, WT, gewicht, zwei):
        HT = 2.04
        LT = bogen('gerade', -WT / 2, WT / 2, 0, HT)
        b = K.teil(name, 'eg', art='tuer', loch=LT, sitz=.10, gewicht=gewicht, boden=1)
        b.zug([(0, 0), (0, -.06)], LT[1:] + LT[:1], 'leib', zu=False)
        b.zug([(0, -.06), (-.06, -.06), (-.06, -.14)], LT[1:] + LT[:1], 'weiss', zu=False)
        if zwei:                         # zwei Türen nebeneinander: unten die eine Wohnung, die Treppe hinauf die andere
            b.quader(-.05, 0, -.14, .05, HT - .06, -.06, 'weiss', ohne='hou')
            blatt_neu(b, -WT / 2 + .06, -.05, HT - .06, -.13)
            blatt_neu(b, .05, WT / 2 - .06, HT - .06, -.13)
        else:
            blatt_neu(b, -WT / 2 + .06, WT / 2 - .06, HT - .06, -.13)
        strek(b, WT, HT, h=.16)
        b.quader(-WT / 2 - .28, HT + .16, 0, WT / 2 + .28, HT + .23, .55, 'stein', ohne='h')
        b.quader(-WT / 2 - .18, -.10, 0, WT / 2 + .18, 0, .34, 'hart', ohne='hu')
    neutuer('eg_neu_tuer', 1.02, 3, False)
    neutuer('eg_neu_tuer2', 2.0, 2.2, True)

    b = K.teil('sims_neu', 'sims', breite=1.6)        # Kastenrinne: weißer Holzkasten unter der Traufe
    b.profil([(0, -.32), (.03, -.32), (.03, -.22), (.24, -.20), (.27, -.16), (.27, -.02), (.25, 0), (0, 0)], 0, 1.6, 'weissg')
    b = K.teil('sockel_neu', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.035, 0), (.035, .50), (.0, .54)], 0, 2.0, 'klinker')
    b = K.teil('band_neu', 'band', breite=2.0)        # Betonband
    b.profil([(0, -.06), (.02, -.06), (.02, .06), (0, .06)], 0, 2.0, 'stein')
    gaube(K, 'dach_gaube_neu', 2.1, 1.22, 45, teile=3, nx=1, ny=1)
    b = K.teil('dach_kamin', 'dach', art='kamin', gewicht=1)
    b.quader(-.42, -.9, -.24, .42, 1.25, .24, 'ziegel', ohne='uo')
    b.quader(-.46, 1.25, -.28, .46, 1.33, .28, 'stein')
    for x in (-.24, 0, .24):
        b.dreh([(.075, 1.33), (.09, 1.37), (.07, 1.60), (.085, 1.63), (.055, 1.64)], x, 0, 6, 'ton')
    b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.7)      # Fallrohr aus Zink
    b.quader(-.04, .0, .03, .04, 3.0, .11, 'zink', ohne='ou')
    for y in (.9, 2.1):
        b.quader(-.055, y, 0, .055, y + .03, .115, 'zink', ohne='h')
    b = K.teil('anbau_lampe', 'anbau', hoehe=2.6, anteil=.06)
    laterne(b)
    blumen(K)

    # ---------- Der Norden: bündige weiße Sprossenfenster in flacher Einfassung, nach außen aufgehend ----------
    WN, HN, SN = 1.10, 1.46, .78
    LN = bogen('gerade', -WN / 2, WN / 2, 0, HN)

    def nordfenster(b, gard=None, auf=False):
        kb = .06
        b.zug([(0, 0), (0, -.03)], LN, 'weiss')
        b.zug([(0, -.03), (-kb, -.03), (-kb, -.08)], LN, 'weiss')
        xa, xb, ya, yb, z = -WN / 2 + kb, WN / 2 - kb, kb, HN - kb, -.045
        yk = ya + (yb - ya) * .70
        b.quader(-.03, ya, -.075, .03, yb, -.025, 'weiss', ohne='hou')
        for x0, x1 in ((xa, -.03), (.03, xb)):
            b.quader(x0, yk - .03, -.075, x1, yk + .03, -.025, 'weiss', ohne='hlr')
            fluegel(b, x0, x1, yk + .03, yb, z, 1, 1, fb=.035)
            if auf and x0 > 0:
                offen(b, x0, x1, ya, yk - .03, z, 55, nx=1, ny=3, fb=.04, sb=.02)
            else:
                fluegel(b, x0, x1, ya, yk - .03, z, 1, 3, fb=.04, sb=.02, glas='vitrage' if gard == 'store' else 'glas', seiten=.3 if gard == 'seiten' else 0)
        for x0, x1 in ((-WN / 2 - .09, -WN / 2), (WN / 2, WN / 2 + .09)):       # Einfassung
            b.quader(x0, 0, 0, x1, HN + .07, .014, 'weiss', ohne='hu')
        b.quader(-WN / 2, HN, 0, WN / 2, HN + .07, .014, 'weiss', ohne='hulr')
        b.profil([(0, -.06), (.05, -.06), (.06, -.045), (.06, -.012), (0, .004)], -WN / 2 - .11, WN / 2 + .11, 'weiss', enden=True)
    for name, gew, kw in (('og_nord', 5, {}), ('og_nord_gard', 2.5, {'gard': 'seiten'}), ('og_nord_store', 1.5, {'gard': 'store'}), ('og_nord_auf', 1., {'auf': True})):
        nordfenster(K.teil(name, 'og', loch=LN, sitz=SN, gewicht=gew, familie='nord'), **kw)

    # Zweiflüglige Füllungstür mit Oberlicht, weiße Einfassung mit Gesims, zwei Granitstufen
    WD, HD, HO = 1.06, 2.12, 1.80
    LD = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = K.teil('eg_nord_tuer', 'eg', art='tuer', loch=LD, sitz=.16, gewicht=3, boden=1)
    b.zug([(0, 0), (0, -.12)], LD[1:] + LD[:1], 'weiss', zu=False)
    Q(b, -WD / 2, 0, WD / 2, HO, -.12, 'lack')
    b.quader(-.018, 0, -.12, .018, HO, -.10, 'lack', ohne='hou')
    for s in (-1, 1):
        x0, x1 = sorted((s * .07, s * (WD / 2 - .07)))
        b.quader(x0, .16, -.12, x1, .70, -.106, 'lack', ohne='h')
        b.quader(x0, .86, -.12, x1, HO - .12, -.106, 'lack', ohne='h')
    b.dreh([(.0, 0), (.022, .0), (.03, .02), (.018, .04), (.0, .045)], .06, -.10, 6, 'messing', y0=.98)
    b.quader(-WD / 2, HO, -.12, WD / 2, HO + .05, -.06, 'weiss', ohne='hlr')
    fluegel(b, -WD / 2, WD / 2, HO + .05, HD, -.10, 4, 1, fb=.035)
    for s in (-1, 1):
        x0, x1 = sorted((s * WD / 2, s * (WD / 2 + .14)))
        b.quader(x0, -.0, 0, x1, HD, .03, 'weiss', ohne='hu')
    b.profil([(0, HD), (.035, HD), (.035, HD + .04), (.07, HD + .06), (.11, HD + .09), (.11, HD + .12), (0, HD + .12)], -WD / 2 - .18, WD / 2 + .18, 'weiss', enden=True)
    b.quader(-WD / 2 - .22, -.08, 0, WD / 2 + .22, 0, .30, 'hart', ohne='hu')
    b.quader(-WD / 2 - .30, -.16, 0, WD / 2 + .30, -.08, .58, 'hart', ohne='hu')

    # Tordurchfahrt zum Hof: Korbbogen, Brettflügel in der Akzentfarbe
    WG, HG = 1.9, 2.08
    LG = bogen('segment', -WG / 2, WG / 2, 0, HG, .15, n=6)
    b = K.teil('eg_nord_tor', 'eg', art='tor', loch=LG, sitz=.02, gewicht=.8, boden=1, breit=1)
    b.zug([(0, 0), (0, -.14)], LG[1:] + LG[:1], 'weiss', zu=False)
    bogenband(b, LG, .08, 'weiss', .012)
    for s in (-1, 1):
        x0, x1 = sorted((s * WG / 2, s * (WG / 2 + .08)))
        Q(b, x0, 0, x1, HG, .012, 'weiss')
    b.scheibe(LG, -.14, 'bretter')
    b.quader(-.015, 0, -.14, .015, HG + .14, -.118, 'bretter', ohne='hou')
    for s in (-1, 1):
        for y in (.4, 1.75):
            x0, x1 = sorted((s * WG / 2, s * .3))
            Q(b, x0, y - .028, x1, y + .028, -.134, 'eisen')
    b.quader(-WG / 2 - .1, -.02, 0, WG / 2 + .1, 0, .16, 'hart', ohne='hu')

    b = K.teil('sims_nord', 'sims', breite=1.6)       # weißes Holzgesims unter der Traufe
    b.profil([(0, -.27), (.025, -.27), (.025, -.20), (.07, -.16), (.07, -.10), (.14, -.05), (.17, -.02), (.17, 0), (0, 0)], 0, 1.6, 'weissg')
    b = K.teil('sockel_nord', 'sockel', breite=2.0, boden=1)
    b.profil([(0, 0), (.02, 0), (.02, .42), (0, .42)], 0, 2.0, 'teer')
    gaube(K, 'dach_gaube_nord', 1.0, 1.12, 48, giebel=40, nx=2, ny=3)
    b = K.teil('dach_kamin_nord', 'dach', art='kamin', gewicht=1)            # weiß geschlämmter Schornstein mit Kragen
    b.quader(-.28, -.9, -.22, .28, 1.25, .22, 'weissg', ohne='uo')
    b.quader(-.32, 1.25, -.26, .32, 1.40, .26, 'weissg')
    b.quader(-.18, 1.40, -.12, .18, 1.42, .12, 'dunkel', ohne='u')
    b = K.teil('anbau_rose', 'anbau', platz='grenze', hoehe=0., anteil=.3, geschosse='eg')   # Stockrosen an der Hauswand
    for i, (x, h, nz) in enumerate(((-.24, 1.6, -.04), (.02, 2.0, .05), (.27, 1.35, .02))):
        z0 = .10 + .05 * i
        stange(b, (x, 0, z0), (x + nz, h, z0 + .03), .024, 'laub')
        for j in range(5):               # große runde Blätter unten, nach oben kleiner
            t = .06 + .095 * j
            r = .15 - .017 * j
            kreis(b, x + nz * t + (r * .8 if (j + i) % 2 else -r * .8), h * t + .06, r, z0 + .02 + .012 * j, 'laub', 6, ry=r * .85)
        for j in range(6):               # Blüten den Stängel hinauf
            t = .50 + .09 * j
            kreis(b, x + nz * t + (.055 if (j + i) % 2 else -.055), h * t, .085 - .008 * j, z0 + .05, 'bluete', 6)

    # ---------- Kachelbare Flächen ----------
    if ROH:
        roh(K, BILD or os.path.join(AUS, 'roh.png'))
        return
    kachel(K, 'neu', 'Bricks101', 1.9, hell=HELL)
    kachel(K, 'gelb', 'Bricks105', 2.4, hell=HELL, stapel=True)
    kachel(K, 'rot', 'Bricks085', 2.2, hell=HELL, stapel=True)
    kachel(K, 'putz', 'white_stucco_02', 1.8, hell=.80)
    kachel(K, 'dach', 'roof_09', 2.6, orm=True)

    # ---------- Regeln ----------
    neu = {
        'feld': [2.5, 3.3], 'geschoss': G, 'erdgeschoss': EG, 'rand': .45,
        'wand': {'name': 'ziegel', 'kachel': 'neu', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .4},
        'farben': {'wand': ['#9c5a44', '#8e4e3c', '#a8684c', '#845040', '#96563e', '#76463e', '#ac7654', '#8a5242', '#6c463e', '#b8966a'],
                   'akzent': ['#17301f', '#1b3a26', '#f2ead6', '#17301f', '#1c2b3f', '#4f1714', '#e8dcc0', '#1d1d1c', '#2a4a3a']},
        'dach': {'form': 'sattel', 'neigung': 45, 'ueberstand': .22, 'kachel': 'dach', 'farbe': DACHFARBE, 'kamine': .7, 'gauben': {'anteil': .6, 'abstand': 3.4, 'hoch': .3}},
        'haus': {'breite': [5.5, 8.5], 'traufsprung': .35},
        'balkon': .4, 'balkonGeschosse': [1, 2], 'edel': 0, 'band': .6, 'baender': 'eg', 'dg': 0, 'krone': 0, 'symmetrie': .5,
        'erker': {'anteil': .32, 'von': 1, 'bis': 2, 'spalte': 'seite'},
        'tueren': {'abstand': 7, 'mitte': .3, 'wand': 2.4}, 'hof': {'fenster': .75}, 'glas': {'spiegel': .34},
    }
    NYHAVN = ['#d9a441', '#b5503a', '#e8dcc0', '#6f9fc4', '#d98f7e', '#eee9dd', '#c9783a', '#8fa88a', '#3f5f86', '#e2b65a', '#a8483c', '#9aa3a6', '#f0d28a', '#c4603f']
    nord = {
        'feld': [1.9, 2.5], 'geschoss': G, 'erdgeschoss': EG, 'rand': .5,
        'wand': {'name': 'putz', 'kachel': 'putz', 'mauer': 'rot', 'abplatzen': .06, 'feucht': .4, 'algen': .2, 'flecken': .4, 'gewicht': 3},
        'waende': [{'name': 'gelb', 'kachel': 'gelb', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .4, 'gewicht': 1, 'farben': ['#d9b877', '#cfa864', '#e2c58a', '#c79d5e']},
                   {'name': 'rot', 'kachel': 'rot', 'abplatzen': 0, 'feucht': .3, 'algen': .2, 'flecken': .45, 'gewicht': 1, 'farben': ['#a8624c', '#985642', '#8c4e3e', '#a05c48']}],
        'farben': {'wand': NYHAVN, 'akzent': ['#1d3a2a', '#22344a', '#5a1c18', '#1d1d1c', '#2f5a5a', '#3a2418', '#274a7a', '#6b6a3a']},
        'dach': {'form': 'sattel', 'neigung': 48, 'ueberstand': .2, 'kachel': 'dach', 'farbe': DACHFARBE, 'kamine': .8, 'gauben': {'anteil': .6, 'abstand': 2.6, 'hoch': .28}},
        'haus': {'breite': [6.5, 12], 'traufsprung': 1.2},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .6,
        'tueren': {'abstand': 10, 'mitte': .4, 'wand': 2.4}, 'hof': {'fenster': .7}, 'glas': {'spiegel': .34},
    }
    K.regeln = neu
    backe(K)
    T = lambda n, **k: (n, k)
    spielart(K, 'amsterdam_neu', ['og_neu', 'og_neu_gard', 'og_neu_auf', 'og_neu_w', 'og_neu_w_gard', 'og_neu_balkon', 'erker_neu', 'erkerdach_neu', 'erkerfuss_neu',
                                  T('og_neu', rolle='eg', art='fenster', sitz=.80, gewicht=3, familie=None), T('og_neu_gard', rolle='eg', art='fenster', sitz=.80, gewicht=3, familie=None), 'eg_neu_tuer', 'eg_neu_tuer2',
                                  'sims_neu', 'sockel_neu', 'band_neu', 'dach_gaube_neu', 'dach_kamin', 'anbau_rohr', 'anbau_lampe', 'anbau_blumen'], neu, ['neu', 'dach'])
    spielart(K, 'amsterdam_nord', ['og_nord', 'og_nord_gard', 'og_nord_store', 'og_nord_auf', T('og_nord', rolle='eg', art='fenster', sitz=.92, gewicht=4, familie=None), T('og_nord_store', rolle='eg', art='fenster', sitz=.92, gewicht=2.5, familie=None),
                                   'eg_nord_tuer', 'eg_nord_tor', 'sims_nord', 'sockel_nord', 'dach_gaube_nord', 'dach_kamin_nord', 'anbau_rohr', 'anbau_lampe', 'anbau_blumen', 'anbau_rose'], nord, ['putz', 'gelb', 'rot', 'dach'])
    fertig(K, ['amsterdam_nord', 'amsterdam_neu'])


if 'a' in SATZ:
    satz_a()
if 'b' in SATZ:
    satz_b()
