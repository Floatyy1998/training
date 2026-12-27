# Bausatz Gewerbe: weltweit gültig, für große niedrige Grundrisse. Ein Backlauf, vier Spielarten (je eine JSON, alle teilen sich gewerbe.glb und die Bilder):
#   gewerbe        Hallen und Logistik: Trapezblech stehend oder liegend oder Betonfertigteile, Verladetore mit Torabdichtung und Rampe,
#                  ebenerdige Sektionaltore, Stahltüren, Lichtbänder, Lüftungsgitter, Büroecke aus Kassetten mit Glasband, farbiges Attikaband
#   gewerbe_alt    alte Fabrik: Ziegel (auch verputzt und abgeplatzt), Pfeiler mit Segmentbogenfenstern oder Betonskelett mit Sprossenfenstern,
#                  Sheddach als Krone über der Schauseite, Konsolgesims, hoher Schlot
#   gewerbe_markt  Verbrauchermarkt und Fachmarktzeile: Glasfront, Eingang mit Schiebetüren, Vordach an Zugstangen mit leerer Schildtafel,
#                  Wagenunterstand, hohes farbiges Band rundum; lange Zeilen werden in Läden geteilt
#   gewerbe_hof    Hof: Scheunen und Ställe mit Brettern über gemauertem Sockelgeschoss oder aus Blech, Schiebetore, offene Felder mit Rundballen,
#                  Stalltür, Heuluke, Spaltenboden-Lüftung, flaches Satteldach aus Wellplatten mit Lichtplatten
# Wand und Dach erzeugt die Seite; die Teile sind fast alle auf ihr Feld gedehnt (rahmen=1), damit sie zu jeder Hallenhöhe passen.
# Lange Wände: jedes Feld (5 bis 6,6 m) trägt ein Teil, auch das leere (Deckleisten an den Feldgrenzen); dazu Sockel, Attikaband, Eckleisten.
#
# Vorschlag für die Zuordnung je Gebäude (Schritt 1 im Worker), F = Grundfläche, h = Wandhöhe, b = F / längste Seite (mittlere Tiefe):
#   Gewerbe überhaupt, wenn h < 16 und kein Innenhof und (die Karte sagt industrial, warehouse, retail, supermarket, hangar, barn, farm_auxiliary,
#   cowshed, stable, sty, greenhouse nicht) oder (F >= 900 und b >= 14 und h <= 0,45 * Wurzel(F)); in dichter Innenstadt erst ab F >= 2500.
#   Spielart: Fläche landuse=farmyard oder Gebäudeart barn/farm_auxiliary/cowshed/stable/sty, sonst auf dem Land (kaum Häuser im Umkreis von 150 m)
#   und F < 3000: gewerbe_hof. landuse=retail/commercial oder Gebäudeart retail/supermarket: gewerbe_markt. Sonst gewerbe; davon in dichter
#   Bebauung (über ein Drittel der Fläche im Umkreis bebaut) jedes dritte Gebäude nach `saat` als gewerbe_alt, außerhalb jedes zwölfte.
#   Fehlt die Höhe: gewerbe 7 + min(5, F / 2500) m, gewerbe_markt 6, gewerbe_hof 5, gewerbe_alt 9 bis 12.
# Aufruf: blender -b --factory-startup -P gewerbe.py -- <Texturensammlung> <Ausgabeordner> [Probebild.png]
# RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (ohne Backen; falsch herum gedrehte Flächen leuchten rot), RAMPE_PROBE=2: nur die Flächen ausgeben,
# RAMPE_NUR=name,name: nur diese Teile
import bpy, math, os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, Bau, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb

a = argumente()
K = None                            # der Bausatz, der gerade gebaut wird: zwei Backläufe, gewerbe (Hallen, Markt) und gewerbe_alt (alte Fabrik, Hof)
PROBE = os.environ.get('RAMPE_PROBE')
R = math.radians

BF, HE, HG = 5.8, 4.6, 3.4          # Feldbreite, Erdgeschoss- und Obergeschosshöhe, für die die Teile gebaut sind; das Haus dehnt sie auf sein Feld
X0, X1 = -BF / 2, BF / 2
ATT, ATA = .5, .35                            # Attikahöhe von Halle und Markt und der alten Fabrik: das Attikaband reicht darüber


# ---------- Materialien ----------
def linie(k, v, abstand, breite, versatz=0.):
    """1 auf Linien im Abstand `abstand` entlang v (Linie bei v = (n - versatz) * abstand), sonst 0"""
    f = k.math('FRACT', k.math('ADD', k.math('DIVIDE', v, abstand), .5 + versatz))
    return k.spanne(k.mal(k.math('ABSOLUTE', k.math('SUBTRACT', f, .5)), abstand), breite / 2, breite / 2 + .004, 1, 0)


def fugen(k, fx, fy, fz, fb, vx=0., vy=0.):
    f = None
    for v, ab, vs in ((k.x, fx, vx), (k.y, fy, vy), (k.z, fz, 0.)):
        if ab:
            l = linie(k, v, ab, fb, vs)
            f = l if f is None else k.math('MAXIMUM', f, l)
    return f


def tafel(name, farbe, tint=None, rau=.5, fx=0., fy=0., fz=0., fb=.012, vx=0., vy=0., ff=(.02, .02, .025), tex=None, texb=2., hell=None, schmutz=.3, var=.05, streifen=.2, dichte=.6, relief=.6):
    """Glatte Tafel mit Fugen im Raster (Sektionaltor, Kassetten, Solartafeln): fx, fy, fz = Fugenabstand entlang der Achsen, fb = Fugenbreite, ff = Fugenfarbe.
    Mit tex liegt ein Foto darunter (hell stellt es farblos auf diese Helligkeit), farbe ist dann ein Faktor"""
    k = K._neu(name, tint, dichte)
    if tex:
        c = k.bild(K._tex(tex, 'color'), texb)
        if hell:
            c = k.farbmal(c, tuple(float(hell / max(x, .02)) for x in K._mittel(tex)))
        c = k.farbmal(c, farbe)
        pr = K._tex(tex, 'rough')
        r = k.grau(k.bild(pr, texb, True)) if pr else rau
    else:
        c, r = k.mix(0., farbe, farbe), rau
    f = fugen(k, fx, fy, fz, fb, vx, vy)
    if f is not None:
        c = k.mix(k.mal(f, .8), c, ff)
    c, r, nrm = K._altern(k, c, r, schmutz, var, streifen, 0, (.10, .085, .07), .003, 0, None)
    if f is not None:
        nrm = k.relief(k.math('SUBTRACT', 1., f), 1., .006, nrm)
    if tex and relief and K._tex(tex, 'disp'):
        nrm = k.relief(k.grau(k.bild(K._tex(tex, 'disp'), texb, True)), relief, .006, nrm)
    k.fertig(c, r, nrm)
    return name


PX, PY = .42, .5                     # Scheibenmaß der alten Fabrikfenster: Sprossen sitzen auf Vielfachen davon


def altglas(name):
    """Glas alter Fabrikfenster: jede Scheibe für sich, manche blind gestrichen, mit Blech geflickt oder milchig"""
    k = K._neu(name, None, .55)
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D')
    k.setze(wn.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, PX)), k.math('FLOOR', k.math('DIVIDE', k.y, PY)), 3.7))
    z = wn.outputs['Value']
    blind = k.spanne(z, .70, .71, 0, 1)
    c = k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), (.03, .04, .045), (.075, .095, .09))
    c = k.mix(blind, c, k.mix(k.spanne(z, .71, 1.), (.40, .44, .43), (.16, .15, .13)))
    staub = k.spanne(k.rauschen(2.2, 3, versatz=2.9), .35, .8, 0, .5)
    c = k.mix(staub, c, (.30, .29, .25))
    k.fertig(c, k.spanne(k.math('MAXIMUM', blind, staub), 0, 1, .07, .75), None, glas=k.spanne(k.math('MAXIMUM', blind, k.mal(staub, 1.2)), 0, 1, 1, .0))
    return name


def glasraster(name, farbe, fx=0., fy=0., fz=0., fb=.05, dichte=.3):
    """Verglasung mit Sprossen als Zeichnung (Sheddach): spart die Dreiecke für Hunderte Sprossen"""
    k = K._neu(name, None, dichte)
    f = fugen(k, fx, fy, fz, fb)
    c = k.mix(k.spanne(k.rauschen(.5, 2, versatz=4.4), .3, .7), farbe, tuple(x * 1.8 for x in farbe))
    staub = k.spanne(k.rauschen(1.4, 3, versatz=7.9), .3, .8, 0, .45)
    c = k.mix(staub, c, (.32, .31, .27))
    k.fertig(k.mix(f, c, (.10, .10, .10)), k.spanne(k.math('MAXIMUM', f, staub), 0, 1, .07, .7), None, glas=k.spanne(k.math('MAXIMUM', f, staub), 0, 1, 1, 0))
    return name


def warnband(name):
    """Gelb-schwarze Schrägstreifen an Rampenkanten"""
    k = K._neu(name, None, .6)
    s = k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.y), .3))
    c, r, nrm = K._altern(k, k.mix(k.spanne(s, .48, .52), (.78, .56, .04), (.03, .03, .03)), .6, .55, .08, .2, 0, (.10, .085, .07), .003, 0, None)
    k.fertig(c, r, nrm)
    return name


def materialien():
    K.foto('beton', 'Concrete034', 2.4, hoehe=1.2, schmutz=.6, var=.1, streifen=.45, moos=.25, relief=.6, kante=.006, dichte=.7)
    K.foto('ziegel', 'Bricks097', 2.0, hoehe=1.0, tint='wand', schmutz=.6, var=.08, streifen=.4, relief=1., kante=.005, dichte=.8, farbe=(1.15, 1.15, 1.15))
    K.foto('ziegelk', 'Bricks097', 2.0, hoehe=1.0, tint='wand', schmutz=.5, var=.12, streifen=.5, relief=.6, kante=0, dichte=.22, farbe=(1.1, 1.1, 1.1))   # derselbe Ziegel für den Schlot, grob aufgelöst
    K.foto('holzroh', 'wood_planks_grey', 1.5, schmutz=.5, var=.1, streifen=.3, moos=.15, relief=.8, kante=.005, dichte=.8)
    K.foto('spalt', 'wood_planks_grey', 1.5, schmutz=.3, var=.12, streifen=.3, relief=.8, kante=0, dichte=.6)
    K.foto('wellzement', 'asbestos_sheet_02', 1.8, schmutz=.3, var=.12, streifen=.3, moos=0, relief=.8, kante=0, dichte=.25)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.16, schmutz=.6, abrieb=.6, dichte=.7)                       # gestrichene Bretter in der Akzentfarbe: Tore und Türen am Hof
    K.lack('lamelle', 'PaintedMetal012', 1.2, tint='wand', hell=.62, lamellen=.09, schmutz=.35, abrieb=0., dichte=.6)
    tafel('tor', (1, 1, 1), tex='painted_metal_shutter', texb=1.5, hell=.70, fy=.5, vy=.6, fb=.016, schmutz=.45, streifen=.35, dichte=.55)                 # Sektionaltor, hell
    tafel('torf', (1, 1, 1), tint='akzent', tex='painted_metal_shutter', texb=1.5, hell=.74, fy=.5, fb=.016, schmutz=.45, streifen=.35, dichte=.55)       # Sektionaltor in der Akzentfarbe
    tafel('kassette', (.80, .80, .80), tint='akzent', rau=.42, fx=1.45, fy=.85, fb=.016, schmutz=.3, var=.05, streifen=.3, dichte=.5)                      # Kassettenfassade der Büroecke
    tafel('solar', (.018, .026, .06), rau=.14, fx=1.05, fz=.85, fb=.035, ff=(.5, .5, .5), schmutz=.15, var=.1, streifen=0, dichte=.36)
    tafel('wagen', (.42, .44, .46), rau=.3, fx=.07, fy=.09, fz=.2, fb=.03, ff=(.06, .06, .07), schmutz=.3, var=.1, streifen=0, dichte=.6)                  # ineinandergeschobene Einkaufswagen als Drahtgitterblock
    tafel('licht', (.72, .78, .78), rau=.32, fx=.25, fb=.035, ff=(.5, .55, .55), schmutz=.45, var=.1, streifen=.5, dichte=.36)                               # lichtdurchlässige Wellplatte, Lichtkuppel
    altglas('glasalt')
    glasraster('shedglas', (.045, .06, .065), fz=.75, fy=1.05, fb=.05)
    warnband('warn')
    K.glas('glas', vorhang=.22)
    K.glas('schau', vorhang=0, farbe=(.05, .06, .07))
    K.farbton('kante', (.80, .80, .80), rau=.45, tint='akzent', schmutz=.35, var=.06, dichte=.5)        # Abschlussbleche, Bänder, Türblätter: Akzentfarbe
    K.farbton('wkante', (.80, .80, .80), rau=.5, tint='wand', schmutz=.45, var=.05, dichte=.5)          # Deckleisten und Laibungsbleche in der Wandfarbe
    K.farbton('alu', (.66, .68, .70), rau=.32, schmutz=.2, var=.04)
    K.farbton('dunkel', (.05, .055, .06), rau=.5, schmutz=.25, var=.08, dichte=.45)
    K.farbton('innen', (.022, .022, .025), rau=.8, schmutz=0, var=.2, dichte=.14)                       # Dunkel hinter offenen Toren, Unterseiten: braucht kaum Platz im Atlas
    K.farbton('blechdach', (.50, .52, .53), rau=.42, schmutz=.5, var=.15, dichte=.22)                   # große Blechflächen von oben
    K.farbton('unter', (.80, .80, .78), rau=.6, schmutz=.3, var=.06, dichte=.22)                        # Untersicht des Vordachs
    K.farbton('zink', (.50, .52, .53), rau=.42, schmutz=.5, var=.12)
    K.farbton('gummi', (.03, .03, .033), rau=.9, schmutz=.3, var=.15, dichte=.5)
    K.farbton('gelb', (.80, .58, .04), rau=.55, schmutz=.5, var=.08)
    K.farbton('rot', (.55, .05, .04), rau=.5, schmutz=.35, var=.06)
    K.farbton('gruen', (.03, .36, .15), rau=.5, schmutz=.2, var=.04)
    K.farbton('weiss', (.82, .82, .80), rau=.6, schmutz=.35, var=.05)
    K.farbton('karton', (.50, .38, .24), rau=.9, schmutz=.3, var=.2)
    K.farbton('stroh', (.60, .50, .26), rau=.95, schmutz=.5, var=.3, dichte=.38)
    K.eisen('eisen', rost=.3)


# ---------- Hilfen zum Bauen ----------
def fl(b, pts, mat, nach, uv=None):
    """Fläche, deren Vorderseite in Richtung `nach` zeigt: die Punktfolge wird dafür notfalls umgedreht"""
    p = [np.array(q, float) for q in pts]
    if float(np.dot(np.cross(p[1] - p[0], p[2] - p[0]), np.array(nach, float))) < 0:
        pts, uv = pts[::-1], (uv[::-1] if uv else None)
    b.flaeche([tuple(float(v) for v in q) for q in pts], mat, uv)


def platte(b, x0, y0, x1, y1, z, mat):
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def marke(b, h):
    """Zwei winzige Dreiecke bei y = 0 und y = h: so reicht der Kasten des Teils über das ganze Geschoss und es wird richtig aufs Feld gedehnt, ohne dass sein flaches Bild breiter wird"""
    b.flaeche([(-.002, 0, 0), (.002, 0, 0), (0, .003, 0)], 'wkante')
    b.flaeche([(-.002, h - .003, 0), (.002, h - .003, 0), (0, h, 0)], 'wkante')


def leisten(b, h, mat='wkante'):
    """Halbe Deckleisten an beiden Feldgrenzen; zwei Nachbarfelder ergeben eine ganze"""
    b.quader(X0, 0, 0, X0 + .06, h, .035, mat, ohne='hlou')
    b.quader(X1 - .06, 0, 0, X1, h, .035, mat, ohne='hrou')


def stange(b, p, q, d, mat):
    """Vierkantstab zwischen zwei beliebigen Punkten (Zugstangen, Streben)"""
    p, q = np.array(p, float), np.array(q, float)
    r = (q - p) / np.linalg.norm(q - p)
    u = np.cross(r, (0, 1, 0) if abs(r[1]) < .9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    w = np.cross(r, u)
    e = [(-u - w) * d / 2, (u - w) * d / 2, (u + w) * d / 2, (-u + w) * d / 2]
    for i in range(4):
        A, B = e[i], e[(i + 1) % 4]
        fl(b, [p + A, p + B, q + B, q + A], mat, A + B)


def glasfeld(b, x0, y0, x1, y1, z, t, rahmen, glas, xs=(), ys=(), d=.05, bank=True):
    """Verglasung in einer Öffnung: Laibung von z bis z - t, Scheibe, Pfosten bei xs, Riegel bei ys"""
    if bank:
        fl(b, [(x0, y0, z), (x1, y0, z), (x1, y0, z - t), (x0, y0, z - t)], rahmen, (0, 1, 0))
    fl(b, [(x0, y1, z), (x1, y1, z), (x1, y1, z - t), (x0, y1, z - t)], rahmen, (0, -1, 0))
    fl(b, [(x0, y0, z), (x0, y1, z), (x0, y1, z - t), (x0, y0, z - t)], rahmen, (1, 0, 0))
    fl(b, [(x1, y0, z), (x1, y1, z), (x1, y1, z - t), (x1, y0, z - t)], rahmen, (-1, 0, 0))
    platte(b, x0, y0, x1, y1, z - t, glas)
    for x in xs:
        b.quader(x - d / 2, y0, z - t, x + d / 2, y1, z - t + .04, rahmen, ohne='hou')
    for y in ys:
        b.quader(x0, y - d / 2, z - t, x1, y + d / 2, z - t + .035, rahmen, ohne='hlr')


def walze(b, cx, cy, z0, z1, r, n, mat):
    """Liegende Walze mit der Stirn nach vorn (Rundballen)"""
    pk = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        (xa, ya), (xb, yb) = pk[i], pk[(i + 1) % n]
        fl(b, [(xa, ya, z1), (xb, yb, z1), (xb, yb, z0), (xa, ya, z0)], mat, (xa + xb - 2 * cx, ya + yb - 2 * cy, 0))
    b.flaeche([(x, y, z1) for x, y in pk], mat)


SOCKEL = [(0, 0), (.04, 0), (.04, .50), (0, .54)]


def teile():
    # =====================================================================================================
    # Gemeinsame Teile
    # =====================================================================================================
    # Leeres Feld: nur die Deckleisten. Der Kasten ist bloß einen halben Meter hoch und wird aufs Geschoss gedehnt: das spart Platz im flachen Bild. sitz=1 hält den Sockel durchgehend
    b = teil('eg_leer', 'eg', art='fenster', rahmen=1, breite=BF, sitz=1, gewicht=3)
    leisten(b, .5)
    b = teil('og_leer', 'og', rahmen=1, breite=BF, gewicht=5, familie='lager')
    leisten(b, .5)

    # Verladetor: Tor auf Rampenhöhe, Torabdichtung aus Schaumstoffkissen, Anfahrpuffer, Rampe aus Beton, Signalkasten
    TB, T0, T1 = 1.4, 1.2, 4.0


    def rampe(name, gewicht, offen):
        L = bogen('gerade', -TB, TB, T0, T1)
        b = teil(name, 'eg', art='tor', rahmen=1, breite=BF, loch=L, gewicht=gewicht, boden=1, vorn=1, familien=['lager'])
        marke(b, HE)
        b.quader(-2.35, 0, 0, 2.35, T0, .14, 'beton', ohne='hu')                                # Rampenwand
        b.laibung(L, .2, 'wkante')
        for s in (-1, 1):
            x = s * (TB + .2)
            b.quader(x - .2, T0, 0, x + .2, T1, .4, 'gummi', ohne='hu')                         # seitliche Kissen
            platte(b, x - .05, T0 + .15, x + .05, T1 - .15, .405, 'gelb')                        # Einweiser
            b.quader(s * 1.1 - .15, T0 - .5, .14, s * 1.1 + .15, T0, .3, 'gummi', ohne='h')      # Anfahrpuffer
        b.quader(-TB - .4, T1, 0, TB + .4, T1 + .35, .4, 'gummi', ohne='h')                      # Kopfkissen
        platte(b, -.9, T0 - .14, .9, T0, .145, 'warn')
        platte(b, -.9, T0 - .46, .9, T0 - .14, .15, 'zink')                                      # heruntergeklappte Lippe der Überladebrücke
        b.quader(1.98, 3.0, 0, 2.3, 3.75, .1, 'dunkel', ohne='h')                                # Ampel
        platte(b, 2.06, 3.42, 2.22, 3.6, .104, 'rot')
        platte(b, 2.06, 3.12, 2.22, 3.3, .104, 'gruen')
        platte(b, -2.3, 3.05, -1.95, 3.5, .012, 'weiss')                                         # leere Tornummerntafel
        if offen:   # Tor halb hochgefahren: Blick in die Halle
            ym, zi = 2.75, -1.3
            platte(b, -TB, ym, TB, T1, -.2, 'tor')
            platte(b, -TB, T0, TB, ym, zi, 'innen')
            fl(b, [(-TB, T0, -.2), (TB, T0, -.2), (TB, T0, zi), (-TB, T0, zi)], 'beton', (0, 1, 0))
            fl(b, [(-TB, ym, -.2), (TB, ym, -.2), (TB, ym, zi), (-TB, ym, zi)], 'innen', (0, -1, 0))
            fl(b, [(-TB, T0, -.2), (-TB, ym, -.2), (-TB, ym, zi), (-TB, T0, zi)], 'innen', (1, 0, 0))
            fl(b, [(TB, T0, -.2), (TB, ym, -.2), (TB, ym, zi), (TB, T0, zi)], 'innen', (-1, 0, 0))
            b.quader(-1.0, T0, -1.2, -.1, T0 + .14, -.4, 'holzroh', ohne='hu')                   # Palette mit Kartons
            b.quader(-.95, T0 + .14, -1.15, -.15, T0 + .95, -.45, 'karton', ohne='hu')
            b.quader(.25, T0, -1.25, 1.1, T0 + 1.2, -.6, 'weiss', ohne='hu')
        else:
            platte(b, -TB, T0, TB, T1, -.2, 'tor')
            for x in (-.75, 0, .75):
                platte(b, x - .26, 2.72, x + .26, 3.08, -.195, 'dunkel')
                platte(b, x - .22, 2.76, x + .22, 3.04, -.19, 'glas')


    rampe('eg_rampe_a', 4, False)
    rampe('eg_rampe_b', 1.6, True)

    # Ebenerdiges Sektionaltor in der Akzentfarbe mit Lichtband, Anfahrpollern und Betonschwelle
    TW, TH = 2.0, 4.1
    L = bogen('gerade', -TW, TW, .03, TH)
    b = teil('eg_tor', 'eg', art='tor', rahmen=1, breite=BF, loch=L, gewicht=1, boden=1)
    marke(b, HE)
    b.laibung(L, .2, 'wkante')
    platte(b, -TW, .03, TW, TH, -.2, 'torf')
    for i in range(4):
        x = -1.5 + i
        platte(b, x - .36, 2.05, x + .36, 2.45, -.195, 'dunkel')
        platte(b, x - .32, 2.09, x + .32, 2.41, -.19, 'glas')
    b.quader(-TW - .12, TH, 0, TW + .12, TH + .14, .05, 'wkante', ohne='h')                      # Tropfblech über dem Sturz
    b.quader(-2.4, 0, 0, 2.4, .035, .7, 'beton', ohne='hu')
    for s in (-1, 1):
        b.dreh([(.085, 0), (.085, 1.05), (.0, 1.1)], s * 2.25, .5, 6, 'gelb')

    # Stahltür mit Stufe, Leuchte, Fluchtwegschild, daneben Löschwasserkasten und Schaltschrank; eigener Sockel, weil der Sockellauf an Türen aussetzt
    WD, HD, ST = 1.0, 2.1, .12
    L = bogen('gerade', -WD / 2, WD / 2, 0, HD)
    b = teil('eg_tuer', 'eg', art='tuer', loch=L, sitz=ST, gewicht=1, boden=1)
    b.zug([(.07, 0), (.07, .03), (0, .03), (0, -.1)], L, 'dunkel')
    b.scheibe(L, -.08, 'kante')
    b.quader(.28, .98, -.08, .42, 1.04, -.03, 'alu', ohne='h')
    platte(b, -WD / 2 + .03, .03, WD / 2 - .03, .28, -.076, 'alu')                                # Trittblech
    platte(b, -.22, HD + .12, .22, HD + .32, .015, 'gruen')
    platte(b, -.06, HD + .16, .12, HD + .28, .019, 'weiss')
    b.quader(-.16, HD + .42, 0, .16, HD + .5, .14, 'dunkel', ohne='hu')
    fl(b, [(-.16, HD + .42, 0), (.16, HD + .42, 0), (.16, HD + .42, .14), (-.16, HD + .42, .14)], 'weiss', (0, -1, 0))
    b.quader(-.8, -ST, 0, .8, 0, .7, 'beton', ohne='hu')
    b.quader(-2.25, .7, 0, -1.7, 1.4, .17, 'rot', ohne='h')
    platte(b, -2.1, .95, -1.85, 1.2, .174, 'weiss')
    b.quader(1.55, -ST, 0, 2.2, 1.45, .32, 'zink', ohne='hu')
    platte(b, 1.87, -ST + .1, 1.885, 1.38, .324, 'dunkel')
    for xa, xb in ((-2.25, -.8), (.8, 1.55)):
        b.profil([(z, y - ST) for z, y in SOCKEL], xa, xb, 'beton')

    # Lüftungsgitter und Wandleuchte (festes Maß)
    b = teil('eg_luft', 'eg', art='fenster', sitz=1.9, gewicht=.7)
    b.quader(-2.1, 0, 0, -.3, 1.1, .05, 'lamelle', ohne='h')
    b.quader(-2.16, -.05, 0, -.24, 0, .07, 'wkante', ohne='h')
    b.quader(-2.16, 1.1, 0, -.24, 1.15, .07, 'wkante', ohne='h')
    b.quader(.9, .35, 0, 2.1, .95, .05, 'lamelle', ohne='h')
    b.quader(.2, .5, 0, .5, .64, .2, 'dunkel', ohne='hu')

    # Büroband im Erdgeschoss, nur an der Schauseite der Werkhallen
    BW, BH = 2.2, 1.5
    L = bogen('gerade', -BW, BW, 0, BH)
    b = teil('eg_buero', 'eg', art='fenster', loch=L, sitz=.95, gewicht=3, vorn=1, familien=['werk'])
    glasfeld(b, -BW, 0, BW, BH, 0, .1, 'dunkel', 'glas', xs=(-1.1, 0, 1.1), d=.07)
    b.zug([(.05, 0), (.05, .02), (0, .02)], L, 'dunkel')
    b.profil([(0, -.07), (.09, -.07), (.09, -.01), (0, .01)], -BW - .08, BW + .08, 'wkante', enden=True)
    platte(b, -BW + .04, BH - .55, -1.14, BH - .02, -.094, 'weiss')                                # Lamellenstore, halb herunter
    platte(b, 1.14, BH - .95, BW - .04, BH - .02, -.094, 'weiss')

    # Obergeschoss der Hallen: Fensterband, lichtdurchlässiges Band, Lüftungsband
    L = bogen('gerade', -BW, BW, 1.2, 2.45)
    b = teil('og_band', 'og', rahmen=1, breite=BF, loch=L, gewicht=4, familie='werk')
    marke(b, HG)
    glasfeld(b, -BW, 1.2, BW, 2.45, 0, .1, 'dunkel', 'glas', xs=(-1.1, 0, 1.1), d=.07)
    b.zug([(.05, 0), (.05, .02), (0, .02)], L, 'dunkel')
    b.profil([(0, 1.13), (.09, 1.13), (.09, 1.19), (0, 1.21)], -BW - .08, BW + .08, 'wkante', enden=True)
    platte(b, .04, 1.75, 1.06, 2.43, -.094, 'weiss')

    b = teil('og_licht', 'og', rahmen=1, breite=BF, gewicht=1.5, familie='lager')
    marke(b, HG)
    b.quader(-2.5, 1.9, 0, 2.5, 3.0, .03, 'licht', ohne='h')
    b.quader(-2.55, 1.84, 0, 2.55, 1.9, .05, 'wkante', ohne='h')
    b.quader(-2.55, 3.0, 0, 2.55, 3.06, .05, 'wkante', ohne='h')

    b = teil('og_lamelle', 'og', rahmen=1, breite=BF, gewicht=.5, familie='lager')
    marke(b, HG)
    b.quader(-2.3, 1.3, 0, 2.3, 2.3, .05, 'lamelle', ohne='h')
    b.quader(-2.36, 1.24, 0, 2.36, 1.3, .07, 'wkante', ohne='h')
    b.quader(-2.36, 2.3, 0, 2.36, 2.36, .07, 'wkante', ohne='h')
    b.quader(-.04, 1.3, .05, .04, 2.3, .065, 'wkante', ohne='hou')

    # Büroecke als Erker: ein Feld der Schauseite, Kassetten in der Akzentfarbe, Glasband, Eingang mit Vordach
    VE = .4


    def wangen(b, h):
        fl(b, [(X0, 0, 0), (X0, 0, VE), (X0, h, VE), (X0, h, 0)], 'kassette', (-1, 0, 0))
        fl(b, [(X1, 0, 0), (X1, 0, VE), (X1, h, VE), (X1, h, 0)], 'kassette', (1, 0, 0))


    b = teil('erker_eg', 'erker', art='eg', breite=BF, boden=1)
    wangen(b, HE)
    GX, GY0, GY1 = BF / 2 - .725, .2, 3.0
    platte(b, X0, 0, X1, GY0, VE, 'kassette')
    platte(b, X0, GY1, X1, HE, VE, 'kassette')
    platte(b, X0, GY0, -GX, GY1, VE, 'kassette')
    platte(b, GX, GY0, X1, GY1, VE, 'kassette')
    glasfeld(b, -GX, GY0, GX, GY1, VE, .1, 'alu', 'glas', xs=(-.95, .95), ys=(2.3,), d=.06)
    b.quader(-.03, GY0, VE - .1, .03, 2.3, VE - .05, 'alu', ohne='hou')                            # Stoß der beiden Türflügel
    for s in (-1, 1):
        b.quader(s * .22 - .025, .95, VE - .06, s * .22 + .025, 1.45, VE - .01, 'alu', ohne='h')    # Griffstangen
    b.quader(-1.7, GY1 + .06, VE, 1.7, GY1 + .18, VE + 1.4, 'dunkel', ohne='h')                    # Vordach
    for s in (-1, 1):
        stange(b, (s * 1.5, GY1 + .18, VE + 1.25), (s * 1.5, GY1 + 1.2, VE + .01), .035, 'alu')

    b = teil('erker_og', 'erker', art='og', breite=BF)
    wangen(b, HG)
    platte(b, X0, 0, X1, 1.0, VE, 'kassette')
    platte(b, X0, 2.55, X1, HG, VE, 'kassette')
    platte(b, X0, 1.0, X0 + .2, 2.55, VE, 'kassette')
    platte(b, X1 - .2, 1.0, X1, 2.55, VE, 'kassette')
    glasfeld(b, X0 + .2, 1.0, X1 - .2, 2.55, VE, .1, 'alu', 'glas', xs=(-1.45, 0, 1.45), d=.06)
    platte(b, -1.4, 1.9, -.05, 2.53, VE - .094, 'weiss')

    b = teil('erkerdach', 'erkerdach', breite=BF)
    b.quader(X0, 0, -1.5, X1, .72, VE, 'kassette', ohne='uo')
    b.quader(X0 - .03, .72, -1.53, X1 + .03, .78, VE + .03, 'alu', ohne='uo')
    fl(b, [(X0 - .03, .78, -1.53), (X1 + .03, .78, -1.53), (X1 + .03, .78, VE + .03), (X0 - .03, .78, VE + .03)], 'blechdach', (0, 1, 0))

    # Attikaband in der Akzentfarbe: reicht von unter der Traufe über die Brüstung und deckt deren Krone
    b = teil('sims', 'sims', breite=2.9)
    b.profil([(0, -.3), (.05, -.3), (.05, ATT + .04), (-.27, ATT + .04)], 0, 2.9, 'kante')
    b = teil('sockel', 'sockel', breite=2.9, boden=1)
    b.profil(SOCKEL, 0, 2.9, 'beton')
    b = teil('ecke', 'ecke')                                                                    # Eckblech, wird auf die Geschosshöhe gedehnt
    b.quader(-.07, 0, 0, .07, HG, .04, 'kante', ohne='hou')
    b = teil('lauf_streifen', 'lauf', breite=2.9, ebene=[1], anteil=.4)                        # farbiges Band auf halber Höhe
    b.quader(0, -.3, 0, 2.9, .3, .045, 'kante', ohne='hlr')

    b = teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.55)                         # Fallrohr an den Gebäudeecken, wird auf die Wandhöhe gedehnt
    b.dreh([(.055, 0), (.055, 3.0)], 0, .09, 6, 'zink')
    for y in (.4, 1.5, 2.6):
        b.quader(-.075, y, 0, .075, y + .03, .15, 'zink', ohne='h')
    b = teil('anbau_lampe', 'anbau', platz='grenze', hoehe=3.1, geschosse='eg', anteil=.2)      # Wandleuchte zwischen zwei Feldern
    b.quader(-.15, 0, 0, .15, .12, .2, 'dunkel', ohne='hu')
    fl(b, [(-.15, 0, 0), (.15, 0, 0), (.15, 0, .2), (-.15, 0, .2)], 'weiss', (0, -1, 0))

    # Dachaufbauten fürs Flachdach
    b = teil('dach_kuppel', 'dach', nur='flach', gewicht=3)                                     # drei Lichtkuppeln in einer Reihe
    for cx in (-3.2, 0, 3.2):
        b.quader(cx - .75, 0, -.75, cx + .75, .3, .75, 'zink', ohne='uo')
        u, o = [(-.75, -.75), (.75, -.75), (.75, .75), (-.75, .75)], [(-.4, -.4), (.4, -.4), (.4, .4), (-.4, .4)]
        for i in range(4):
            (xa, za), (xb, zb), (xc, zc), (xd, zd) = u[i], u[(i + 1) % 4], o[(i + 1) % 4], o[i]
            fl(b, [(cx + xa, .3, za), (cx + xb, .3, zb), (cx + xc, .62, zc), (cx + xd, .62, zd)], 'licht', (xa + xb, 1, za + zb))
        fl(b, [(cx + x, .62, z) for x, z in o], 'licht', (0, 1, 0))
    b = teil('dach_rtu', 'dach', nur='flach', gewicht=2)                                        # Lüftungsgerät mit Kanal
    b.quader(-1.4, .25, -.8, 1.4, 1.6, .8, 'zink', ohne='u')
    b.quader(-1.3, 0, -.7, -1.1, .25, .7, 'dunkel', ohne='uo')
    b.quader(1.1, 0, -.7, 1.3, .25, .7, 'dunkel', ohne='uo')
    b.quader(-1.2, .5, .8, .3, 1.4, .82, 'lamelle', ohne='h')
    b.dreh([(.42, 1.6), (.42, 1.7), (.0, 1.7)], -.55, 0, 8, 'dunkel')
    b.quader(1.4, .55, -.35, 2.7, 1.1, .35, 'zink', ohne='l')
    b.quader(2.3, 0, -.35, 2.7, .55, .35, 'zink', ohne='uo')
    b = teil('dach_solar', 'dach', nur='flach', gewicht=2)                                      # vier Reihen aufgeständerter Solartafeln, nach Süden (+z) geneigt
    for kz in range(4):
        z0 = -4.4 + kz * 2.4
        fl(b, [(-3.15, .55, z0), (3.15, .55, z0), (3.15, .1, z0 + 1.64), (-3.15, .1, z0 + 1.64)], 'solar', (0, 1, .3))
        fl(b, [(-3.15, .52, z0), (3.15, .52, z0), (3.15, .07, z0 + 1.64), (-3.15, .07, z0 + 1.64)], 'innen', (0, -1, -.3))
        fl(b, [(-3.15, 0, z0), (3.15, 0, z0), (3.15, .52, z0), (-3.15, .52, z0)], 'innen', (0, 0, -1))
        for s in (-1, 1):
            fl(b, [(s * 3.15, 0, z0), (s * 3.15, .52, z0), (s * 3.15, .07, z0 + 1.64)], 'innen', (s, 0, 0))
    b = teil('dach_luefter', 'dach', nur='flach', gewicht=1.5)                                  # zwei Pilzlüfter
    for cx in (-1.3, 1.3):
        b.dreh([(.3, 0), (.3, .5), (.55, .55), (.55, .75), (.0, .92)], cx, 0, 8, 'zink')

    # =====================================================================================================
    # Alte Fabrik
    # =====================================================================================================
    PW, VP = .42, .14                   # halbe Pfeilerbreite, Vorsprung
    GEW = [(.22, 0), (.22, .06), (0, .06), (0, -.2)]


    def sprossen(b, x0, x1, y0, yk, z, oben=None):
        """Eisensprossen auf dem Scheibenraster; oben(x) gibt die Höhe des Bogens"""
        for i in range(1, round((x1 - x0) / PX)):
            x = x0 + i * PX
            platte(b, x - .018, y0, x + .018, oben(x) if oben else yk, z, 'eisen')
        y = y0 + PY
        while y < yk + .01:
            platte(b, x0, y - .018, x1, y + .018, z + .002, 'eisen')
            y += PY


    def bogenfeld(name, rolle, h, y0, yk, zu=False, **meta):
        """Feld der Pfeilerfabrik: zwei halbe Ziegelpfeiler, dazwischen ein Segmentbogenfenster mit Eisensprossen (zu: zugemauert), Bank aus Stein, Gurt"""
        hw, stich = 4 * PX, .36
        L = bogen('segment', -hw, hw, y0, yk, stich, n=8)
        r = (hw * hw + stich * stich) / (2 * stich)
        b = teil(name, rolle, rahmen=1, breite=BF, loch=L, **meta)
        b.quader(X0, 0, 0, X0 + PW, h, VP, 'ziegel', ohne='hou')
        b.quader(X1 - PW, 0, 0, X1, h, VP, 'ziegel', ohne='hou')
        b.quader(X0 + PW, h - .3, 0, X1 - PW, h, .07, 'ziegel', ohne='hlro')                      # Gurt unter der Geschossgrenze
        if rolle == 'eg':   # Pfeilerfuß aus Stein
            b.quader(X0, 0, 0, X0 + PW + .03, .6, VP + .04, 'beton', ohne='hu')
            b.quader(X1 - PW - .03, 0, 0, X1, .6, VP + .04, 'beton', ohne='hu')
        b.zug(GEW, L, 'ziegel')
        b.profil([(0, y0 - .13), (.11, y0 - .13), (.13, y0 - .11), (.13, y0 - .02), (.06, y0 + .01)], -hw - .2, hw + .2, 'beton', enden=True)
        if zu:
            b.scheibe(L, -.12, 'ziegel')
        else:
            b.scheibe(L, -.2, 'glasalt')
            sprossen(b, -hw, hw, y0, yk, -.19, lambda x: yk + stich - r + math.sqrt(r * r - x * x))
        return b


    bogenfeld('og_alt_a', 'og', HG, 1.0, 2.5, gewicht=5, familie='pfeiler')
    bogenfeld('og_alt_zu', 'og', HG, 1.0, 2.5, zu=True, gewicht=.8, familie='pfeiler')
    bogenfeld('eg_alt_fenster', 'eg', HE, 1.5, 3.5, art='fenster', sitz=1, gewicht=4, boden=1, familien=['pfeiler'])

    # Fabriktor: Segmentbogen zwischen den Pfeilern, zweiflügeliges Brettertor in der Akzentfarbe mit Schlupftür, Oberlicht mit Sprossen
    hw, stich, yk = 4 * PX, .36, 3.5
    L = bogen('segment', -hw, hw, .03, yk, stich, n=8)
    rr = (hw * hw + stich * stich) / (2 * stich)
    b = teil('eg_alt_tor', 'eg', art='tor', rahmen=1, breite=BF, loch=L, gewicht=1.2, boden=1, familien=['pfeiler'])
    b.quader(X0, 0, 0, X0 + PW, HE, VP, 'ziegel', ohne='hou')
    b.quader(X1 - PW, 0, 0, X1, HE, VP, 'ziegel', ohne='hou')
    b.quader(X0 + PW, HE - .3, 0, X1 - PW, HE, .07, 'ziegel', ohne='hlro')
    b.zug(GEW, L[1:] + L[:1], 'ziegel', zu=False)
    for s in (-1, 1):   # Radabweiser aus Stein und Sockel der Pfeiler
        b.quader(s * (hw + .11) - .13, 0, 0, s * (hw + .11) + .13, .7, .2, 'beton', ohne='hu')
        b.quader(min(s * BF / 2, s * (BF / 2 - PW - .03)), 0, 0, max(s * BF / 2, s * (BF / 2 - PW - .03)), .6, VP + .04, 'beton', ohne='hu')
    platte(b, -hw, .03, hw, 3.0, -.2, 'bretter')
    b.quader(-hw, 3.0, -.2, hw, 3.12, -.12, 'bretter', ohne='hlr')
    b.quader(-.03, .03, -.2, .03, 3.0, -.17, 'dunkel', ohne='hou')
    for xa, xb in ((-hw + .08, -.12), (.12, hw - .08)):
        for y in (.45, 2.5):
            b.quader(xa, y, -.2, xb, y + .09, -.185, 'eisen', ohne='hlr')                          # Langbänder
    for xa, xb, ya, yb in ((.35, .38, .03, 2.05), (1.25, 1.28, .03, 2.05), (.35, 1.28, 2.05, 2.08)):
        platte(b, xa, ya, xb, yb, -.198, 'dunkel')                                                 # Schlupftür als Fuge
    b.scheibe([(-hw, 3.12), (hw, 3.12)] + [(x, yk + stich - rr + math.sqrt(rr * rr - x * x)) for x in np.linspace(hw, -hw, 9)], -.2, 'glasalt')
    for i in range(1, 8):
        x = -hw + i * PX
        platte(b, x - .018, 3.12, x + .018, yk + stich - rr + math.sqrt(rr * rr - x * x), -.19, 'eisen')
    platte(b, -hw, 3.48, hw, 3.516, -.188, 'eisen')


    def skelett(name, rolle, h, y0, y1, kipp=False, **meta):
        """Feld der Skelettfabrik: halbe Betonstützen, Riegel, dazwischen ein breites Sprossenfenster; kipp: zwei Flügel stehen offen"""
        hw = 5 * PX
        L = bogen('gerade', -hw, hw, y0, y1)
        b = teil(name, rolle, rahmen=1, breite=BF, loch=L, **meta)
        b.quader(X0, 0, 0, X0 + .3, h, .1, 'beton', ohne='hou')
        b.quader(X1 - .3, 0, 0, X1, h, .1, 'beton', ohne='hou')
        b.quader(X0 + .3, h - .45, 0, X1 - .3, h, .1, 'beton', ohne='hlro')
        b.zug([(.09, 0), (.09, .035), (0, .035), (0, -.17)], L, 'beton')
        b.scheibe(L, -.17, 'glasalt')
        sprossen(b, -hw, hw, y0, y1, -.16)
        if kipp:
            for x in (-3 * PX, 2 * PX):
                ya = y0 + PY * (2 if x < 0 else 1)
                fl(b, [(x, ya, -.15), (x + PX, ya, -.15), (x + PX, ya + PY * .86, .12), (x, ya + PY * .86, .12)], 'glas', (0, .5, 1))
                fl(b, [(x, ya, -.155), (x + PX, ya, -.155), (x + PX, ya + PY * .86, .115), (x, ya + PY * .86, .115)], 'eisen', (0, -.5, -1))
                platte(b, x, ya, x + PX, ya + PY, -.158, 'dunkel')
        return b


    skelett('og_skelett_a', 'og', HG, 1.0, 2.5, kipp=True, gewicht=4, familie='skelett')
    skelett('eg_skelett_fenster', 'eg', HE, 1.0, 3.5, art='fenster', sitz=1, gewicht=4, boden=1, familien=['skelett'])

    # Konsolgesims aus Ziegeln, darüber Abdeckstein der Brüstung
    b = teil('sims_alt', 'sims', breite=3 * PX)
    b.quader(0, -.32, 0, 3 * PX, -.2, .16, 'ziegel', ohne='hlr')
    b.quader(0, -.2, 0, 3 * PX, -.12, .2, 'beton', ohne='hlr')
    for i in range(3):
        b.quader(i * PX + .1, -.5, 0, i * PX + .32, -.32, .11, 'ziegel', ohne='ho')
    b.quader(0, ATA, -.28, 3 * PX, ATA + .08, .06, 'beton', ohne='lr')

    # Sheddach als Krone: ein Zahn, wird die Schauseite entlang gereiht und läuft neun Meter ins Dach zurück. Steile Seite verglast
    BS, HS, TS, ZS = 6.0, 3.1, 9.0, .04
    b = teil('krone_shed', 'krone', breite=BS, reihen=1, gewicht=1)
    fl(b, [(0, 0, ZS), (BS, 0, ZS), (1.0, HS, ZS)], 'ziegel', (0, 0, 1))
    fl(b, [(0, 0, -TS), (BS, 0, -TS), (1.0, HS, -TS)], 'ziegelk', (0, 0, -1))
    fl(b, [(0, .25, ZS - .3), (1.0 * (HS - .1) / HS, HS - .1, ZS - .3), (1.0 * (HS - .1) / HS, HS - .1, -TS), (0, .25, -TS)], 'shedglas', (-1, .3, 0))
    fl(b, [(0, 0, ZS - .3), (0, .25, ZS - .3), (0, .25, -TS), (0, 0, -TS)], 'zink', (-1, 0, 0))     # Rinnenblech unter der Verglasung
    fl(b, [(1.0, HS, ZS - .3), (BS, 0, ZS - .3), (BS, 0, -TS), (1.0, HS, -TS)], 'wellzement', (.5, 1, 0), [(0, 0), (0, 6), (9, 6), (9, 0)])
    for (xa, ya), (xb, yb), n in (((0, 0), (1.0, HS), (-1, .32)), ((1.0, HS), (BS, 0), (.52, 1))):     # Abdeckung des Giebels
        nx, ny = n[0] / math.hypot(*n) * .07, n[1] / math.hypot(*n) * .07
        fl(b, [(xa + nx, ya + ny, ZS + .05), (xb + nx, yb + ny, ZS + .05), (xb + nx, yb + ny, ZS - .32), (xa + nx, ya + ny, ZS - .32)], 'beton', (n[0], n[1], 0))
        fl(b, [(xa - nx * .5, ya - ny * .5, ZS + .05), (xb - nx * .5, yb - ny * .5, ZS + .05), (xb + nx, yb + ny, ZS + .05), (xa + nx, ya + ny, ZS + .05)], 'beton', (0, 0, 1))

    b = teil('dach_schlot', 'dach', nur='flach', gewicht=.6)                                    # Fabrikschlot auf gemauertem Fuß
    b.quader(-1.5, 0, -1.5, 1.5, 2.6, 1.5, 'ziegelk', ohne='u')
    b.dreh([(1.2, 2.6), (.82, 20.), (.92, 20.25), (.92, 20.8), (.74, 20.8)], 0, 0, 10, 'ziegelk')
    fl(b, [(.74 * math.sin(2 * math.pi * i / 10), 20.7, .74 * math.cos(2 * math.pi * i / 10)) for i in range(10)], 'innen', (0, 1, 0))   # rußiges Dunkel im Schlund

    # =====================================================================================================
    # Markt
    # =====================================================================================================
    GW, G0, G1 = 2.6, .03, 3.3


    def glasfront(name, gewicht, pfosten, plakate):
        L = bogen('gerade', -GW, GW, G0, G1)
        b = teil(name, 'eg', art='laden', rahmen=1, breite=BF, loch=L, gewicht=gewicht, boden=1, vorn=1)
        marke(b, HE)
        glasfeld(b, -GW, G0, GW, G1, 0, .12, 'alu', 'schau', xs=pfosten, ys=(.38, 2.55), d=.07, bank=False)
        platte(b, -GW, G0, GW, .38, -.112, 'dunkel')                                              # Brüstung
        for xa, ya, xb, yb, mat in plakate:                                                       # Plakate hinter der Scheibe: reine Farbflächen
            platte(b, xa, ya, xb, yb, -.114, mat)
        b.quader(-GW - .1, G1, 0, GW + .1, G1 + .1, .05, 'alu', ohne='h')


    glasfront('eg_markt_glas_a', 4, (-1.3, 0, 1.3), [(-2.45, .55, -1.45, 2.4, 'kante'), (.15, 1.2, 1.15, 2.4, 'weiss'), (1.45, .55, 2.45, 1.5, 'gelb')])
    glasfront('eg_markt_glas_b', 3, (-.87, .87), [(-2.5, 2.65, 2.5, 3.2, 'kante'), (-.7, .6, .7, 1.6, 'weiss')])

    EW, E1, ET = 2.2, 3.0, 1.1
    L = bogen('gerade', -EW, EW, .03, E1)
    b = teil('eg_markt_eingang', 'eg', art='tuer', rahmen=1, breite=BF, loch=L, gewicht=1, boden=1, vorn=1)     # zurückgesetzter Eingang mit Schiebetüren
    marke(b, HE)
    fl(b, [(-EW, .03, 0), (-EW, E1, 0), (-EW, E1, -ET), (-EW, .03, -ET)], 'weiss', (1, 0, 0))
    fl(b, [(EW, .03, 0), (EW, E1, 0), (EW, E1, -ET), (EW, .03, -ET)], 'weiss', (-1, 0, 0))
    fl(b, [(-EW, E1, 0), (EW, E1, 0), (EW, E1, -ET), (-EW, E1, -ET)], 'weiss', (0, -1, 0))
    fl(b, [(-EW, .03, 0), (EW, .03, 0), (EW, .03, -ET), (-EW, .03, -ET)], 'dunkel', (0, 1, 0))
    platte(b, -EW, .03, EW, E1, -ET, 'schau')
    for x in (-1.1, 0, 1.1):
        b.quader(x - .04, .03, -ET, x + .04, 2.35, -ET + .05, 'alu', ohne='hou')
    b.quader(-EW, 2.35, -ET, EW, 2.55, -ET + .09, 'alu', ohne='hlr')
    b.quader(-EW - .15, E1, 0, EW + .15, E1 + .55, .07, 'kante', ohne='h')                        # farbiger Sturz
    for x in (-1.5, 0, 1.5):
        b.dreh([(.07, 0), (.07, .95), (.0, .98)], x, 1.3, 6, 'zink')

    # Wagenunterstand vor der Wand (festes Maß): Bogendach aus Stegplatten, drei Reihen Einkaufswagen, Hinweistafel
    b = teil('eg_markt_wagen', 'eg', art='laden', sitz=0, gewicht=1.2, boden=1, vorn=1)
    WU, TU = 2.2, 1.95
    dach = [(2.42, 0), (2.5, .7), (2.4, 1.4), (2.12, 2.0)]
    for (ya, za), (yb, zb) in zip(dach, dach[1:]):
        fl(b, [(-WU, ya, za), (WU, ya, za), (WU, yb, zb), (-WU, yb, zb)], 'licht', (0, 1, .2))
        fl(b, [(-WU, ya - .03, za), (WU, ya - .03, za), (WU, yb - .03, zb), (-WU, yb - .03, zb)], 'licht', (0, -1, -.2))
    for s in (-1, 1):
        b.stab((s * WU, 0, TU), (s * WU, 2.12, TU), .07, 'zink')
        b.stab((s * WU, 0, .08), (s * WU, 2.4, .08), .07, 'zink')
        fl(b, [(s * WU, .25, .12), (s * WU, .25, TU - .04), (s * WU, 2.0, TU - .04), (s * WU, 2.0, .12)], 'licht', (s, 0, 0))
        fl(b, [(s * (WU - .02), .25, .12), (s * (WU - .02), .25, TU - .04), (s * (WU - .02), 2.0, TU - .04), (s * (WU - .02), 2.0, .12)], 'licht', (-s, 0, 0))
    for x in (-1.45, -.7, .05):
        b.quader(x - .3, .28, .15, x + .3, 1.02, 1.75, 'wagen', ohne='hu')
        b.quader(x - .3, 1.02, 1.7, x + .3, 1.07, 1.78, 'kante', ohne='lr')
        b.quader(x - .27, .05, .2, x + .27, .28, 1.7, 'dunkel', ohne='hou')
    platte(b, 1.15, 1.25, 1.95, 2.05, .02, 'weiss')                                               # Tafel mit Wagen-Zeichen
    platte(b, 1.38, 1.62, 1.78, 1.84, .024, 'dunkel')
    platte(b, 1.3, 1.82, 1.42, 1.86, .024, 'dunkel')
    for x in (1.45, 1.68):
        platte(b, x, 1.46, x + .08, 1.54, .024, 'dunkel')

    # Vordach an Zugstangen die Schauseite entlang, darauf alle zwei Felder eine leere Schildtafel mit Punkt und Balken
    BV, TV = 2 * BF, 2.3
    b = teil('lauf_vordach', 'lauf', breite=BV, ebene=[1], vorn=1, anteil=.75, ab=2)
    fl(b, [(0, -.22, 0), (BV, -.22, 0), (BV, -.22, TV), (0, -.22, TV)], 'blechdach', (0, 1, 0))
    fl(b, [(0, -.55, 0), (BV, -.55, 0), (BV, -.55, TV), (0, -.55, TV)], 'unter', (0, -1, 0))
    b.quader(0, -.62, TV, BV, -.22, TV + .05, 'kante', ohne='hlr')
    for x, s in ((0, -1), (BV, 1)):
        fl(b, [(x, -.62, 0), (x, -.22, 0), (x, -.22, TV + .05), (x, -.62, TV + .05)], 'kante', (s, 0, 0))
    for x in (1.45, 4.35, 7.25, 10.15):
        stange(b, (x, -.22, TV - .3), (x, 1.0, .02), .035, 'zink')
    b.quader(3.4, -.22, TV - .1, 8.2, 1.1, TV, 'weiss', ohne='u')
    kr = [(4.35 + .4 * math.cos(2 * math.pi * i / 14), .45 + .4 * math.sin(2 * math.pi * i / 14), TV + .004) for i in range(14)]
    b.flaeche(kr, 'kante')
    platte(b, 5.05, .27, 7.75, .63, TV + .004, 'kante')
    for x in (4.0, 7.6):
        stange(b, (x, -.3, TV - .9), (x, .9, TV - .1), .04, 'zink')

    b = teil('sims_markt', 'sims', breite=2.9)                                                  # hohes farbiges Band rundum
    b.profil([(0, -1.0), (.06, -1.0), (.06, ATT + .04), (-.27, ATT + .04)], 0, 2.9, 'kante')

    # =====================================================================================================
    # Hof
    # =====================================================================================================
    SH = 4.0


    def torblatt(b, x0, x1):
        """Schiebetorblatt aus Brettern mit aufgesetzten Riegeln und Streben, hängt vor der Wand an der Laufschiene"""
        b.quader(x0, .06, .05, x1, SH + .1, .1, 'bretter', ohne='h')
        for y in (.3, 2.0, 3.7):
            b.quader(x0 + .04, y, .1, x1 - .04, y + .17, .13, 'bretter', ohne='hlr')
        for ya, yb in ((.47, 2.0), (2.17, 3.7)):
            fl(b, [(x0 + .04, ya, .128), (x0 + .26, ya, .128), (x1 - .04, yb, .128), (x1 - .26, yb, .128)], 'bretter', (0, 0, 1))
        for x in (x0 + .4, x1 - .4):
            b.quader(x - .05, SH + .02, .1, x + .05, SH + .3, .13, 'eisen', ohne='h')                # Laufwagen


    def schiene(b):
        b.quader(-2.85, SH + .22, .03, 2.85, SH + .32, .16, 'eisen', ohne='h')
        b.quader(-2.9, SH + .32, 0, 2.9, SH + .36, .24, 'zink', ohne='h')                           # Wetterschutz über der Schiene


    b = teil('eg_scheunentor_a', 'eg', art='tor', rahmen=1, breite=BF, gewicht=3, boden=1)        # geschlossen
    marke(b, HE)
    schiene(b)
    torblatt(b, -2.8, -.05)
    b.quader(-.05, 0, 0, .05, 1.0, .16, 'holzroh', ohne='hu')                                      # Anschlagpfosten

    LS = bogen('gerade', -2.7, -.15, .03, SH - .1)
    b = teil('eg_scheunentor_b', 'eg', art='tor', rahmen=1, breite=BF, loch=LS, gewicht=2, boden=1)   # aufgeschoben: Blick in die Tenne mit Rundballen
    marke(b, HE)
    schiene(b)
    torblatt(b, .0, 2.75)
    b.zug([(.14, 0), (.14, .04), (0, .04), (0, -.15)], LS[1:] + LS[:1], 'holzroh', zu=False)
    zi = -1.3
    platte(b, -2.7, .03, -.15, SH - .1, zi, 'innen')
    fl(b, [(-2.7, .03, -.15), (-.15, .03, -.15), (-.15, .03, zi), (-2.7, .03, zi)], 'stroh', (0, 1, 0))
    fl(b, [(-2.7, SH - .1, -.15), (-.15, SH - .1, -.15), (-.15, SH - .1, zi), (-2.7, SH - .1, zi)], 'innen', (0, -1, 0))
    fl(b, [(-2.7, .03, -.15), (-2.7, SH - .1, -.15), (-2.7, SH - .1, zi), (-2.7, .03, zi)], 'innen', (1, 0, 0))
    fl(b, [(-.15, .03, -.15), (-.15, SH - .1, -.15), (-.15, SH - .1, zi), (-.15, .03, zi)], 'innen', (-1, 0, 0))
    walze(b, -1.95, .68, -1.25, -.35, .65, 10, 'stroh')
    walze(b, -.85, .68, -1.25, -.45, .65, 10, 'stroh')
    walze(b, -1.4, 1.82, -1.25, -.4, .65, 10, 'stroh')

    OW, OH = 2.6, 3.7
    LO = bogen('gerade', -OW, OW, .03, OH)
    b = teil('eg_offen', 'eg', art='tor', rahmen=1, breite=BF, loch=LO, gewicht=2, boden=1)     # offenes Feld eines Schuppens: Holzständer mit Kopfbändern, Rundballen, Weidetor
    marke(b, HE)
    b.zug([(.2, 0), (.2, .05), (0, .05), (0, -.2)], LO[1:] + LO[:1], 'holzroh', zu=False)
    platte(b, -OW, .03, OW, OH, zi, 'innen')
    fl(b, [(-OW, .03, -.2), (OW, .03, -.2), (OW, .03, zi), (-OW, .03, zi)], 'stroh', (0, 1, 0))
    fl(b, [(-OW, OH, -.2), (OW, OH, -.2), (OW, OH, zi), (-OW, OH, zi)], 'innen', (0, -1, 0))
    fl(b, [(-OW, .03, -.2), (-OW, OH, -.2), (-OW, OH, zi), (-OW, .03, zi)], 'innen', (1, 0, 0))
    fl(b, [(OW, .03, -.2), (OW, OH, -.2), (OW, OH, zi), (OW, .03, zi)], 'innen', (-1, 0, 0))
    for s in (-1, 1):
        fl(b, [(s * OW, OH - .95, -.06), (s * OW, OH - .75, -.06), (s * (OW - .75), OH, -.06), (s * (OW - .95), OH, -.06)], 'holzroh', (0, 0, 1))   # Kopfband
    walze(b, -1.85, .68, -1.25, -.3, .65, 10, 'stroh')
    walze(b, -.5, .68, -1.25, -.4, .65, 10, 'stroh')
    walze(b, -1.2, 1.82, -1.25, -.35, .65, 10, 'stroh')
    for y in (.3, .55, .8, 1.05, 1.3):                                                             # Weidetor aus verzinktem Rohr vor der rechten Hälfte
        b.stab((.25, y, -.05), (2.55, y, -.05), .04, 'zink')
    for x in (.25, 1.4, 2.55):
        b.stab((x, .15, -.05), (x, 1.4, -.05), .045, 'zink')

    # Stalltür, quer geteilt, daneben Tränke und ein Stapel Strohballen (festes Maß)
    WS, HS2 = 1.2, 2.05
    L = bogen('gerade', -WS / 2, WS / 2, 0, HS2)
    b = teil('eg_stalltuer', 'eg', art='tuer', loch=L, sitz=.06, gewicht=1, boden=1)
    b.zug([(.12, 0), (.12, .04), (0, .04), (0, -.12)], L, 'holzroh')
    b.scheibe(L, -.08, 'bretter')
    platte(b, -WS / 2, 1.02, WS / 2, 1.05, -.076, 'dunkel')
    for y in (.2, .8, 1.25, 1.85):
        b.quader(-WS / 2 + .03, y, -.08, WS / 2 - .1, y + .07, -.065, 'eisen', ohne='hlr')
    b.quader(-2.25, -.06, 0, -1.1, .5, .5, 'zink', ohne='hu')
    platte(b, -2.2, .44, -1.15, .47, .25, 'dunkel')
    for x, y, w in ((1.2, -.06, 1.0), (1.25, .4, .95), (1.3, .86, .9)):
        b.quader(x, y, 0, x + w, y + .44, .5, 'stroh', ohne='hu')
    b.quader(-.14, HS2 + .25, 0, .14, HS2 + .33, .14, 'dunkel', ohne='hu')

    # Heuluke mit Aufzugbalken, links und rechts Lüftungsschlitze
    b = teil('og_luke', 'og', rahmen=1, breite=BF, gewicht=2, familie='stall')
    marke(b, HG)
    b.quader(-.8, 1.0, 0, .8, 2.5, .06, 'bretter', ohne='h')
    for y in (1.15, 2.2):
        b.quader(-.76, y, .06, .76, y + .14, .085, 'bretter', ohne='hlr')
    b.quader(-.9, .9, 0, .9, 1.0, .09, 'holzroh', ohne='h')
    b.quader(-.09, 2.72, 0, .09, 2.9, 1.0, 'holzroh', ohne='h')
    for s in (-1, 1):
        for dx in (0, .22):
            platte(b, s * (1.9 + dx) - .05, 1.2, s * (1.9 + dx) + .05, 2.3, .012, 'dunkel')
    b = teil('og_spalt', 'og', rahmen=1, breite=BF, gewicht=3, familie='stall')                  # Lüftungsband aus Brettern auf Lücke unter der Traufe
    marke(b, HG)
    b.quader(-2.6, 1.6, 0, 2.6, 3.1, .03, 'spalt', ohne='h')
    b = teil('sims_hof', 'sims', breite=2.9)                                                    # Stirnbrett unter dem Dachüberstand
    b.quader(0, -.24, 0, 2.9, 0, .04, 'holzroh', ohne='hlro')

    TA = math.tan(R(16))
    b = teil('dach_lichtplatte', 'dach', art='liegend', neigung=16, nur='schraeg', gewicht=3)     # drei Lichtplatten in der Dachfläche (z läuft die Schräge hinab)
    for cx in (-3.3, 0, 3.3):
        fl(b, [(cx - .55, 2.3 * TA + .05, -2.3), (cx + .55, 2.3 * TA + .05, -2.3), (cx + .55, -2.3 * TA + .05, 2.3), (cx - .55, -2.3 * TA + .05, 2.3)], 'licht', (0, 1, .2))
    b = teil('dach_haube', 'dach', nur='schraeg', gewicht=1)                                     # Lüfterhaube
    b.dreh([(.22, -.4), (.22, .5), (.42, .55), (.42, .8), (.0, .95)], 0, 0, 8, 'zink')


# ---------- Kachelbare Flächen: unter eigenem Namen (gewerbe_k_<Schlüssel>), damit sie keinem anderen Bausatz in die Quere kommen ----------
def kachel(schluessel, tex, breite, hell=None, orm=False, stapel=False, quer=False, n=1024, farbe=(1, 1, 1)):
    """stapel: Fotos, die doppelt so breit wie hoch sind, zweimal übereinander (Ziegel behalten ihr Maß); quer: um 90 Grad gedreht (liegendes Trapezblech)"""
    def hol(karte, daten):
        p = K._tex(tex, karte)
        if not p:
            return None
        x = lade(p, n, daten)[:, :, :3]
        if stapel:
            x = x.reshape(n // 2, 2, n, 3).mean(1)
            x = np.concatenate([x, x], 0)
        if quer:
            x = np.ascontiguousarray(np.transpose(x[::-1], (1, 0, 2)))
            if karte == 'normal':
                x = np.stack([1 - x[:, :, 1], x[:, :, 0], x[:, :, 2]], 2)
        return x
    c = hol('color', False)
    if hell:
        lin = von_srgb(c)
        c = nach_srgb(np.clip(lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell * np.array(farbe, np.float32), 0, 1))
    d = 'gewerbe_k_' + schluessel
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


def geliehen(schluessel, tex, breite, orm=False):
    """Kachel, die ein anderer Bausatz (hochhaus) schon in models/bau abgelegt hat: nur eintragen, nicht noch einmal schreiben"""
    K._tex(tex, 'color')
    e = {'c': tex + '_c.webp', 'c_k': tex + '_c_k.webp', 'n': tex + '_n.webp', 'breite': breite}
    if orm:
        e['orm'] = tex + '_orm.webp'
    K.kacheln[schluessel] = e


def kacheln():
    kachel('trapez', 'box_profile_metal_sheet', 2.0, hell=.80)                 # Trapezblech, Rippen stehend
    kachel('quer', 'box_profile_metal_sheet', 2.0, hell=.80, quer=True)        # dasselbe liegend
    kachel('ziegel', 'Bricks097', 2.0, stapel=True)                            # alter dunkler Fabrikziegel
    kachel('block', 'concrete_wall_004', 2.0, hell=.80)                        # gestrichene Betonsteine
    kachel('bretter', 'wood_planks_grey', 1.5)                                 # graue stehende Bretter
    kachel('welle', 'asbestos_sheet_02', 1.8, hell=.74, orm=True)              # Wellplatten aus Faserzement fürs Scheunendach
    kachel('dach', 'Concrete036', 4.5, hell=.74, orm=True)                     # fleckige helle Dachbahn
    geliehen('beton', 'Concrete036', 3.0)                                      # Betonfertigteile, alter Putz
    geliehen('platte', 'MetalPlates009', 4.0)                                  # glatte Fassadenplatten
    geliehen('bitumen', 'bitumen', 5.0, orm=True)                              # Dachpappe der alten Fabrik

# ---------- Probe: rohe Teile nebeneinander, ohne Backen ----------
def flaechen():
    """Druckt, wie viel Oberfläche jedes Teil und jedes Material in den Atlas bringt (mit der Dichte gewichtet), und die Größe der flachen Bilder"""
    mi = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}
    jem, roh, ges, flach, drei = {}, {}, 0., 0., 0
    for t in K.teile:
        v, roh_, gew = np.array(t.v, float), 0., 0.
        for idx, m, _ in t.f:
            q = v[idx]
            f = sum(np.linalg.norm(np.cross(q[i] - q[0], q[i + 1] - q[0])) for i in range(1, len(q) - 1)) / 2
            roh_ += f
            gew += f * mi[m][1] ** 2
            jem[mi[m][0]] = jem.get(mi[m][0], 0.) + f * mi[m][1] ** 2
            roh[mi[m][0]] = roh.get(mi[m][0], 0.) + f
        ges += gew
        lo, hi = t.grenzen()
        fb = (hi[0] - lo[0]) * (hi[1] - lo[1]) if not t.rolle.startswith(('dach', 'anbau')) else 0
        flach += fb
        n3 = sum(len(f[0]) - 2 for f in t.f)
        drei += n3
        print('  %-20s %4d Dreiecke %6.1f m2  gewichtet %5.1f  flach %5.1f  Kasten x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (t.name, n3, roh_, gew, fb, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    print('Material (gewichtet/roh):', ' '.join('%s %.1f/%.0f' % (n, f, roh[n]) for n, f in sorted(jem.items(), key=lambda x: -x[1])))
    print('%d Teile, %d Dreiecke. Gewichtete Fläche %.1f m2: bei 62 %% Füllung %.0f Punkte je Meter im 2048er Atlas. Flache Bilder %.0f m2: etwa %.0f Punkte je Meter bei 1024' % (len(K.teile), drei, ges, 2048 * math.sqrt(.62 / ges), flach, 1024 * math.sqrt(.8 / max(flach, 1))))


def probe(pfad, nur=None):
    sc = K.sc
    teile = [t for t in K.teile if not nur or t.name in nur]
    for m in K.mats.values():   # Rückseiten leuchten rot: so fällt eine falsch herum gebaute Fläche sofort auf
        nt = m['mat'].node_tree
        out, bs = nt.nodes['Material Output'], nt.nodes['Principled BSDF']
        g, e, mx = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeMixShader')
        e.inputs[0].default_value = (1, 0, 0, 1)
        e.inputs[1].default_value = 3
        nt.links.new(g.outputs['Backfacing'], mx.inputs[0])
        nt.links.new(bs.outputs[0], mx.inputs[1])
        nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    bx, by = (7.2, 6.2) if not nur else (max(t.grenzen()[1][0] - t.grenzen()[0][0] for t in teile) + .8, max(min(t.grenzen()[1][1] - t.grenzen()[0][1], 12) for t in teile) + .8)
    sp = max(1, math.ceil(math.sqrt(len(teile) * 1.78 * by / bx)))
    zl = -(-len(teile) // sp)
    wm = bpy.data.materials.new('probewand')
    wm.use_nodes = True
    wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .57, .58, 1)
    for i, t in enumerate(teile):
        ob = K._objekt(t, 0)
        lo, hi = t.grenzen()
        ox, oz = (i % sp) * bx - (lo[0] + hi[0]) / 2, -(i // sp) * by - lo[1]
        ob.location = (ox, 0, oz)
        if not t.rolle.startswith('dach'):   # Wand dahinter, bei Öffnungen ausgespart
            me = bpy.data.meshes.new('pw')
            x0, x1, y0, y1 = lo[0] - .3, hi[0] + .3, lo[1], hi[1] + .2
            L = t.meta.get('loch')
            if L:
                lx0, lx1, ly0, ly1 = min(p[0] for p in L), max(p[0] for p in L), min(p[1] for p in L), max(p[1] for p in L)
                q = [((x0, y0), (lx0, y1)), ((lx1, y0), (x1, y1)), ((lx0, ly1), (lx1, y1)), ((lx0, y0), (lx1, ly0))]
            else:
                q = [((x0, y0), (x1, y1))]
            vs, fs = [], []
            for (xa, ya), (xb, yb) in q:
                if xb - xa > .001 and yb - ya > .001:
                    fs.append([len(vs) + j for j in range(4)])
                    vs += [(xa, .004, ya), (xb, .004, ya), (xb, .004, yb), (xa, .004, yb)]
            me.from_pydata(vs, [], fs)
            me.materials.append(wm)
            wo = bpy.data.objects.new('pw', me)
            wo.location = (ox, 0, oz)
            sc.collection.objects.link(wo)
    w = sc.world
    w.use_nodes = True
    sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    sky.sky_type, sky.sun_elevation, sky.sun_rotation, sky.sun_intensity = 'NISHITA', R(46), R(205), .35
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes['Background'].inputs[0])
    w.node_tree.nodes['Background'].inputs[1].default_value = .25
    cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera'))
    cam.data.type = 'ORTHO'
    from mathutils import Vector
    mitte = Vector(((sp - 1) * bx / 2, 0, -(zl - 1) * by + (zl * by) / 2 - .2))
    cam.data.ortho_scale = max(sp * bx, zl * by * 16 / 9) * 1.03
    richt = Vector((.40, -1, .20)).normalized()
    cam.location = mitte + richt * 80
    cam.rotation_euler = (-richt).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = 400
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.exposure = 24, True, -1.2
    sc.render.filepath, sc.render.image_settings.file_format = pfad, 'PNG'
    bpy.ops.render.render(write_still=True)
    print('Probe:', pfad, ' '.join('%d:%s' % (i, t.name) for i, t in enumerate(teile)))


# ---------- Regeln und Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
FLACH = lambda farben, kamine, att=ATT, kachel_='dach': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': kachel_, 'farben': farben, 'kamine': kamine, 'attika': att}
BLECH = {'abplatzen': 0, 'feucht': .35, 'algen': .25, 'flecken': .3, 'laufspuren': .75}
OHNE = {'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'symmetrie': 0}
R_HALLE = {
    'feld': [5.0, 6.6], 'geschoss': HG, 'erdgeschoss': HE, 'rand': .4,
    'wand': {'name': 'trapez', 'kachel': 'trapez', 'gewicht': 3, **BLECH},
    'waende': [{'name': 'quer', 'kachel': 'quer', 'gewicht': 2, **BLECH},
               {'name': 'beton', 'kachel': 'beton', 'abplatzen': 0, 'feucht': .5, 'algen': .2, 'flecken': .55, 'gewicht': 1.5, 'farben': ['#e9e6de', '#d8d4ca', '#f1eee6', '#c9c5bb', '#e6dccb', '#d4d9dc']}],
    'farben': {'wand': ['#d9dcdd', '#eef0ee', '#c3c7c9', '#e6e1d3', '#9fa6aa', '#eef0ee', '#d9dcdd', '#7c8a94', '#b8beb6', '#3f6f9e', '#4c7a5a', '#f4f4f0'],
               'akzent': ['#1f5fa8', '#2e7d4f', '#c0392b', '#30363c', '#e07b1a', '#1d3f6e', '#5a6268', '#d9a400', '#0f7a8a', '#30363c']},
    'dach': FLACH(['#c9cbcc', '#e4e4e0', '#9a9c9d', '#b5b0a4', '#d6d8d9'], 2.7),
    **OHNE, 'krone': 0, 'tueren': {'abstand': 30, 'mitte': .2, 'wand': 6}, 'hof': {'fenster': 1},
    'erker': {'anteil': .6, 'von': 0, 'bis': 9, 'spalte': 'seite'}, 'glas': {'spiegel': .5},
}
R_ALT = {
    'feld': [4.8, 6.4], 'geschoss': 3.6, 'erdgeschoss': HE, 'rand': .35,
    'wand': {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .6, 'algen': .35, 'flecken': .7, 'gewicht': 3, 'farben': ['#ffffff', '#f3e3d8', '#e2d5cc', '#ffeedd', '#d9c8c0', '#f0d2bc', '#cdbfb6']},
    'waende': [{'name': 'putz', 'kachel': 'beton', 'mauer': 'ziegel', 'abplatzen': .5, 'feucht': .7, 'algen': .4, 'flecken': .85, 'gewicht': 1.2, 'farben': ['#d8d2c4', '#c9c4b8', '#e2dccd', '#bdb5a6', '#d9c7a8']}],
    'farben': {'wand': ['#ffffff'], 'akzent': ['#2f4a3a', '#5a2f24', '#2c3f55', '#3a3a38', '#6b6f6a', '#7a5a2a', '#1f3b2c']},
    'dach': FLACH(['#8f8d88', '#77756f', '#a09c94', '#6a6a68'], 1.7, ATA, 'bitumen'),
    **OHNE, 'krone': .7, 'tueren': {'abstand': 32, 'mitte': .4, 'wand': 6}, 'hof': {'fenster': .9}, 'glas': {'spiegel': .35},
}
R_MARKT = {
    'feld': [5.0, 6.6], 'geschoss': HG, 'erdgeschoss': HE, 'rand': .4,
    'wand': {'name': 'platte', 'kachel': 'platte', 'abplatzen': 0, 'feucht': .3, 'algen': .15, 'flecken': .3, 'laufspuren': .6, 'gewicht': 3},
    'waende': [{'name': 'block', 'kachel': 'block', 'abplatzen': 0, 'feucht': .45, 'algen': .2, 'flecken': .45, 'gewicht': 2, 'farben': ['#efe9da', '#e3dccb', '#f4f1e8', '#d9d4c8', '#e9dfc6']},
               {'name': 'quer', 'kachel': 'quer', 'gewicht': 1.5, **BLECH}],
    'farben': {'wand': ['#f1f1ee', '#e3e4e2', '#d6d8d8', '#f4f0e4', '#c9cccd', '#f1f1ee', '#ebe6d8'],
               'akzent': ['#c1272d', '#1f5fa8', '#2e8b4f', '#e9a800', '#e06a1a', '#30363c', '#7a2a7a', '#0f6f8a', '#c1272d', '#1d3f6e']},
    'dach': FLACH(['#c9cbcc', '#e4e4e0', '#b5b0a4', '#d6d8d9'], 2.7),
    'haus': {'breite': [24, 46], 'traufsprung': .9},
    **OHNE, 'krone': 0, 'tueren': {'abstand': 26, 'mitte': .6, 'wand': 6}, 'hof': {'fenster': 1}, 'glas': {'spiegel': .5},
}
R_HOF = {
    'feld': [4.6, 6.2], 'geschoss': 3.0, 'erdgeschoss': 4.2, 'rand': .35,
    'wand': {'name': 'bretter', 'kachel': 'bretter', 'abplatzen': 0, 'feucht': .5, 'algen': .5, 'flecken': .5, 'gewicht': 3, 'eg': 'block', 'egAnteil': .55,
             'farben': ['#ffffff', '#e6dccf', '#c9b9a6', '#8a7868', '#b5665a', '#ffffff', '#5f5a55']},
    'waende': [{'name': 'block', 'kachel': 'block', 'abplatzen': 0, 'feucht': .6, 'algen': .5, 'flecken': .6, 'nur': 'eg', 'farben': ['#e9e4d6', '#d6d2c6', '#c9c6bc', '#f0ece0']},
               {'name': 'trapez', 'kachel': 'trapez', 'gewicht': 2, **BLECH, 'algen': .4, 'farben': ['#4f6b4a', '#6d5a45', '#8a8f8c', '#5c6b70', '#7a3b2e', '#c9cccb', '#3f5a48']}],
    'farben': {'wand': ['#ffffff'], 'akzent': ['#2f5a3c', '#7a2f25', '#4a3a2c', '#5f6468', '#1f3f5a', '#8a8f8c', '#2f5a3c']},
    'dach': {'form': 'sattel', 'neigung': 16, 'ueberstand': .45, 'ortgang': .35, 'kachel': 'welle', 'farben': ['#c4c1b8', '#a3a199', '#8e9187', '#b0a79a', '#8a5546', '#667566'], 'kamine': 1.5},
    **OHNE, 'krone': 0, 'tueren': {'abstand': 24, 'mitte': .3, 'wand': 6}, 'hof': {'fenster': 1},
}

T = lambda name, **anders: (name, anders)                                # Teil mit den Angaben, die in dieser Spielart anders sind (None löscht eine Angabe); ein Teil darf mehrfach vorkommen
NEBEN = lambda name, gewicht: T(name, art='neben', gewicht=gewicht)      # Tür auch an den Seitenwänden: als Nicht-Tür in den Lostopf der Felder
SPIELARTEN = {
    'gewerbe': [
        ('gewerbe', [
            T('og_leer'), T('og_licht'), T('og_lamelle'), T('og_band'), T('og_leer', familie='werk', gewicht=2), T('og_lamelle', familie='werk', gewicht=.5),
            T('eg_rampe_a'), T('eg_rampe_b'), T('eg_leer'), T('eg_luft'), T('eg_tor', familien=['lager'], gewicht=.6), T('eg_tor', familien=['werk'], gewicht=3.5),
            T('eg_buero'), T('eg_tuer'), NEBEN('eg_tuer', .45), T('erker_eg'), T('erker_og'), T('erkerdach'),
            T('sims'), T('sockel'), T('ecke'), T('lauf_streifen'), T('anbau_rohr'), T('anbau_lampe'),
            T('dach_kuppel'), T('dach_rtu'), T('dach_solar'), T('dach_luefter')], R_HALLE, ['trapez', 'quer', 'beton', 'dach']),
        ('gewerbe_markt', [
            T('og_leer', familie='markt'),
            T('eg_markt_glas_a'), T('eg_markt_glas_b'), T('eg_markt_eingang'), T('eg_markt_wagen'), T('eg_leer', gewicht=4), T('eg_luft', gewicht=.5), T('eg_tor', gewicht=.5), NEBEN('eg_tuer', .6),
            T('sims_markt'), T('sockel'), T('lauf_vordach'), T('anbau_rohr', anteil=.35), T('anbau_lampe', anteil=.25),
            T('dach_rtu', gewicht=3), T('dach_kuppel', gewicht=2), T('dach_solar', gewicht=1.5), T('dach_luefter', gewicht=1)], R_MARKT, ['platte', 'block', 'quer', 'dach'])],
    'gewerbe_alt': [
        ('gewerbe_alt', [
            T('og_alt_a'), T('og_alt_zu'), T('og_skelett_a'),
            T('eg_alt_fenster'), T('eg_alt_tor'), T('eg_alt_tor', art='tuer', gewicht=1), T('eg_skelett_fenster'), T('eg_tor', familien=['skelett'], gewicht=1.2), T('eg_tuer', familien=['skelett']),
            T('sims_alt'), T('sockel'), T('krone_shed'), T('anbau_rohr', anteil=.8), T('anbau_lampe', anteil=.08),
            T('dach_schlot'), T('dach_luefter', gewicht=2.5), T('dach_kuppel', gewicht=1)], R_ALT, ['ziegel', 'beton', 'bitumen']),
        ('gewerbe_hof', [
            T('og_spalt'), T('og_luke'), T('og_leer', familie='stall', gewicht=4),
            T('eg_scheunentor_a'), T('eg_scheunentor_b'), T('eg_offen'), T('eg_leer', gewicht=5), T('eg_stalltuer'), NEBEN('eg_stalltuer', .7), T('eg_tor', waende=['trapez'], gewicht=1.5),
            T('sims_hof'), T('anbau_lampe', anteil=.06), T('anbau_rohr', anteil=.4), T('dach_lichtplatte'), T('dach_haube')], R_HOF, ['bretter', 'block', 'trapez', 'welle'])],
}


def spielart(satz, name, liste, regeln, kn):
    js = json.load(open(os.path.join(K.aus, satz + '_alle.json'), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    tl = []
    for tn, anders in liste:
        t = dict(nach[tn])
        t.update(anders)
        tl.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, glb=satz, regeln=regeln, teile=tl, kacheln={k: js['kacheln'][k] for k in kn})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(tl), sum(nach[n]['dreiecke'] for n in {t['name'] for t in tl})))


def teil(name, rolle, **meta):
    """Was der laufende Backlauf nicht braucht, wird gebaut, aber nicht in den Bausatz aufgenommen"""
    return K.teil(name, rolle, **meta) if name in NUR else Bau(K, name, rolle, meta)


for satz, arten in SPIELARTEN.items():
    if os.environ.get('GEWERBE_SATZ', satz) != satz:   # GEWERBE_SATZ=gewerbe_alt: nur diesen Backlauf
        continue
    NUR = {tn for _, liste, _, _ in arten for tn, _ in liste}
    K = Bausatz(satz, a[0], a[1])
    materialien()
    teile()
    if PROBE:
        flaechen()
        if PROBE != '2':
            nur = os.environ.get('RAMPE_NUR')
            probe(a[2].replace('.png', '_%s.png' % satz), nur.split(',') if nur else None)
        continue
    kacheln()
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    # Die Werkbank stellt die Teile zum Backen neun Meter auseinander; das Vordach ist breiter. Hier doppelter Abstand, damit kein Teil dem Nachbarn Schatten macht
    _objekt, _wand = K._objekt, K._wand
    K._objekt = lambda b, versatz, _o=_objekt: _o(b, versatz * 2)
    K._wand = lambda b, versatz, lo, hi, _w=_wand: _w(b, versatz * 2, lo, hi)
    K.fertig(None)
    os.replace(os.path.join(K.aus, satz + '.json'), os.path.join(K.aus, satz + '_alle.json'))
    for name, liste, regeln, kn in arten:
        spielart(satz, name, liste, regeln, kn)
    os.remove(os.path.join(K.aus, satz + '_alle.json'))
