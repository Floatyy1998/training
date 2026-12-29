# Bausatz Gewerbe: weltweit gültig, für große niedrige Grundrisse. Zwei Backläufe, vier Spielarten (je eine JSON): gewerbe und gewerbe_markt teilen sich gewerbe.glb samt Bildern, gewerbe_alt und gewerbe_hof gewerbe_alt.glb:
#   gewerbe        Hallen und Logistik: Trapezblech stehend oder liegend oder Betonfertigteile, Verladetore mit Torabdichtung und Rampe,
#                  ebenerdige Sektionaltore, Stahltüren, Lichtbänder, Lüftungsgitter, Büroecke aus Kassetten mit Glasband, farbiges Attikaband
#   gewerbe_alt    alte Fabrik: Ziegel (auch verputzt und abgeplatzt), Pfeiler mit Segmentbogenfenstern oder Betonskelett mit Sprossenfenstern,
#                  Sheddach als Krone über der Schauseite, Konsolgesims, hoher Schlot
#   gewerbe_markt  Verbrauchermarkt und Fachmarktzeile: Glasfront, je Laden ein vorgesetztes Eingangsportal mit Schiebetüren und Schriftzug (erfundene Gattungswörter),
#                  Vordach, Wagenunterstand, hohes farbiges Band rundum; lange Zeilen werden in Läden geteilt
#   gewerbe_hof    Hof: Scheunen und Ställe mit Brettern über gemauertem Sockelgeschoss oder aus Blech, Schiebetore, offene Felder mit Rundballen,
#                  Stalltür, Heuluke, Spaltenboden-Lüftung, flaches Satteldach aus Wellplatten mit Lichtplatten
# Wand und Dach erzeugt die Seite; die Teile sind fast alle auf ihr Feld gedehnt (rahmen=1), damit sie zu jeder Hallenhöhe passen.
# Lange Wände: jedes Feld (5 bis 6,6 m) trägt ein Teil, auch das leere (Deckleisten an den Feldgrenzen); dazu Sockel, Attikaband, Eckleisten.
#
# Vorschlag für die Zuordnung je Gebäude, F = Grundfläche, h = Wandhöhe, b = kurze Seite des umschließenden Rechtecks. Nie mit Innenhof, nie ab h = 16.
#   Kennt die Karte die Nutzung, gilt sie: Hof, Stall, Scheune, landuse=farmyard: gewerbe_hof ab F 150, b 8, h 3 bis 9. Supermarkt, retail: gewerbe_markt ab F 500, b 14, h 3,5 bis 9 (höher: gewerbe).
#   industrial, warehouse, hangar: gewerbe ab F 400, b 10, h 4 bis 16; davon im dichten Ort (city über .35) ein Drittel gewerbe_alt, sonst jede zwölfte Halle. Schule, Klinik, Kirche, Büro, Hotel, Wohnen: nie.
#   Kennt sie nur Umriss und Umgebung: erst ab F 900 und b 14, Hof auf dem Land (city unter .12, F bis 3000), Markt in Ladengegenden (com, city unter .5), gewerbe ab F 1200 und b 16, gewerbe_alt ab F 2500 bei city .35 bis .75.
#   Fehlt die Höhe: gewerbe 7 + min(5, F / 2500), gewerbe_markt 5 bis 7, gewerbe_hof 4,5 bis 6,5, gewerbe_alt 8 bis 12.
# Aufruf: blender -b --factory-startup -P gewerbe.py -- <Texturensammlung> <Ausgabeordner> [Probebild.png]
# RAMPE_PROBE=1: nur die rohen Teile mit ihren Materialien rendern (ohne Backen; falsch herum gedrehte Flächen leuchten rot), RAMPE_PROBE=2: nur die Flächen ausgeben,
# RAMPE_NUR=name,name: nur diese Teile
import bpy, bmesh, math, os, sys, json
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


def altglas(name, saat=3.7):
    """Glas alter Fabrikfenster: jede Scheibe für sich, manche blind gestrichen, mit Blech geflickt oder milchig"""
    k = K._neu(name, None, .55)
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D')
    k.setze(wn.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, PX)), k.math('FLOOR', k.math('DIVIDE', k.y, PY)), saat))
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


def schaufenster(name):
    """Glasfront eines Markts: dahinter im Halbdunkel Regale mit bunter Ware und Lampenreihen an der Decke"""
    k = K._neu(name, None, .5)
    wn = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D')
    k.setze(wn.inputs['Vector'], k.vek(k.math('FLOOR', k.math('DIVIDE', k.x, .17)), k.math('FLOOR', k.math('DIVIDE', k.y, .29)), 1.3))
    ware = k.farbmal(k.mix(.38, wn.outputs['Color'], (.5, .5, .48)), (.72, .70, .66))
    ware = k.mix(linie(k, k.y, .29, .05), ware, (.05, .05, .05))                                   # Regalböden
    gang = k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 7.), 1.9))                                    # Gänge zwischen den Regalen
    da = k.mal(k.spanne(k.y, 1.92, 1.96, 1, 0), k.mal(k.spanne(k.y, .30, .34), k.spanne(gang, .62, .66, 1, 0)))
    c = k.mix(k.spanne(k.y, .2, 2.6), (.05, .052, .055), (.13, .13, .12))
    c = k.mix(k.mal(da, .9), c, ware)
    lampe = k.mal(linie(k, k.y, 4., .07, -.665), k.spanne(k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 7.), 1.35)), .70, .72, 1, 0))
    lampe2 = k.mal(linie(k, k.y, 4., .045, -.61), k.spanne(k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 7.3), 1.0)), .66, .68, 1, 0))
    c = k.mix(k.math('MAXIMUM', lampe, k.mal(lampe2, .7)), c, (1., 1., .92))
    k.fertig(c, .06, None, glas=.5)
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
    K.foto('ziegel', 'Bricks097', 2.0, hoehe=1.0, tint='wand', schmutz=.6, var=.08, streifen=.4, relief=1., kante=.005, dichte=.72, farbe=(1.15, 1.15, 1.15))
    K.foto('ziegelk', 'Bricks097', 2.0, hoehe=1.0, tint='wand', schmutz=.5, var=.12, streifen=.5, relief=.6, kante=0, dichte=.22, farbe=(1.1, 1.1, 1.1))   # derselbe Ziegel für den Schlot, grob aufgelöst
    K.foto('holzroh', 'wood_planks_grey', 1.5, schmutz=.5, var=.1, streifen=.3, moos=.15, relief=.8, kante=.005, dichte=.8)
    K.foto('spalt', 'wood_planks_grey', 1.5, schmutz=.3, var=.12, streifen=.3, relief=.8, kante=0, dichte=.6)
    K.foto('wellzement', 'asbestos_sheet_02', 1.8, schmutz=.3, var=.12, streifen=.3, moos=0, relief=.8, kante=0, dichte=.25)
    K.lack('bretter', 'PaintedWood009C', 1.1, bretter=.16, schmutz=.5, abrieb=.5, dichte=.62)                       # gestrichene Bretter in der Akzentfarbe: Tore und Türen am Hof
    tafel('lamelle', (.74, .75, .76), tint='wand', rau=.5, fy=.10, fb=.034, ff=(.05, .05, .055), schmutz=.3, var=.05, streifen=.3, dichte=.8)              # Wetterschutzgitter: Blechlamellen mit Schattenfugen
    tafel('tor', (1, 1, 1), tex='painted_metal_shutter', texb=1.5, hell=.70, fy=.5, vy=.6, fb=.016, schmutz=.45, streifen=.35, dichte=.55)                 # Sektionaltor, hell
    tafel('torf', (1, 1, 1), tint='akzent', tex='painted_metal_shutter', texb=1.5, hell=.74, fy=.5, fb=.016, schmutz=.45, streifen=.35, dichte=.55)       # Sektionaltor in der Akzentfarbe
    tafel('kassette', (.80, .80, .80), tint='akzent', rau=.42, fx=1.45, fy=.85, fb=.016, schmutz=.3, var=.05, streifen=.3, dichte=.5)                      # Kassettenfassade der Büroecke
    tafel('solar', (.018, .026, .06), rau=.14, fx=1.05, fz=.85, fb=.035, ff=(.5, .5, .5), schmutz=.15, var=.1, streifen=0, dichte=.36)
    tafel('wagen', (.42, .44, .46), rau=.3, fx=.07, fy=.09, fz=.2, fb=.03, ff=(.06, .06, .07), schmutz=.3, var=.1, streifen=0, dichte=.6)                  # ineinandergeschobene Einkaufswagen als Drahtgitterblock
    tafel('licht', (.72, .78, .78), rau=.32, fx=.25, fb=.035, ff=(.5, .55, .55), schmutz=.45, var=.1, streifen=.5, dichte=.36)                               # lichtdurchlässige Wellplatte, Lichtkuppel
    altglas('glasalt')
    altglas('glasalt2', 9.2)
    glasraster('shedglas', (.045, .06, .065), fz=.75, fy=1.05, fb=.05)
    warnband('warn')
    K.glas('glas', vorhang=.22)
    schaufenster('schau')
    K.farbton('kante', (.80, .80, .80), rau=.45, tint='akzent', schmutz=.35, var=.06, dichte=.5)        # Abschlussbleche, Bänder, Türblätter: Akzentfarbe
    K.farbton('wkante', (.80, .80, .80), rau=.5, tint='wand', schmutz=.45, var=.05, dichte=.5)          # Deckleisten und Laibungsbleche in der Wandfarbe
    K.farbton('alu', (.66, .68, .70), rau=.32, schmutz=.2, var=.04)
    K.farbton('dunkel', (.05, .055, .06), rau=.5, schmutz=.25, var=.08, dichte=.45)
    K.farbton('innen', (.022, .022, .025), rau=.8, schmutz=0, var=.2, dichte=.14)                       # Dunkel hinter offenen Toren, Unterseiten: braucht kaum Platz im Atlas
    K.farbton('blechdach', (.50, .52, .53), rau=.42, schmutz=.5, var=.15, dichte=.22)                   # große Blechflächen von oben
    K.farbton('unter', (.80, .80, .78), rau=.6, schmutz=.3, var=.06, dichte=.22)                        # Untersicht des Vordachs
    K.farbton('leuchte', (1., 1., .95), rau=.4, schmutz=0, var=0, dichte=.4)                            # Leuchtfeld in der Untersicht
    K.farbton('zink', (.50, .52, .53), rau=.42, schmutz=.5, var=.12)
    K.farbton('gummi', (.03, .03, .033), rau=.9, schmutz=.3, var=.15, dichte=.5)
    K.farbton('gelb', (.80, .58, .04), rau=.55, schmutz=.5, var=.08)
    K.farbton('rot', (.55, .05, .04), rau=.5, schmutz=.35, var=.06)
    K.farbton('gruen', (.03, .36, .15), rau=.5, schmutz=.2, var=.04)
    K.farbton('weiss', (.82, .82, .80), rau=.6, schmutz=.35, var=.05)
    K.farbton('karton', (.50, .38, .24), rau=.9, schmutz=.3, var=.2)
    K.foto('stroh', 'reed_roof_04', .9, farbe=(1.05, .92, .62), schmutz=.45, var=.12, streifen=0, relief=.9, kante=0, dichte=.5)      # Stroh: Halme aus dem Reetfoto, gelber
    K.eisen('eisen', rost=.3)
    K.mats['eisen']['dichte'] = 1.1                                                                     # Sprossen sind nur 4 cm breit: ohne genug Punkte blutet die Nachbarfläche hinein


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


def sockelanschluss(b, x, tief=0):
    """Schließt den Sockellauf der Seite an eine Öffnung an: der Lauf endet 13 cm neben ihr. Ein Hauch flacher als der Lauf, damit an der Überlappung nichts flimmert"""
    for xa, xb in ((-x - .2, -x), (x, x + .2)):
        b.profil([(z * .9, y - tief) for z, y in SOCKEL], xa, xb, 'beton')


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


def walze(b, cx, cy, z0, z1, r, n, mat, boden=False):
    """Liegende Walze mit der Stirn nach vorn (Rundballen)"""
    pk = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        (xa, ya), (xb, yb) = pk[i], pk[(i + 1) % n]
        if (ya + yb) / 2 > cy - .3 * r:                                                            # die Unterseite sieht niemand
            fl(b, [(xa, ya, z1 - .05), (xb, yb, z1 - .05), (xb, yb, z0), (xa, ya, z0)], mat, (xa + xb - 2 * cx, ya + yb - 2 * cy, 0))
        f = .9                                                                                      # Fase: die Stirn wölbt sich, so wirkt der Ballen gewickelt statt geschnitten
        fl(b, [(xa, ya, z1 - .05), (xb, yb, z1 - .05), (cx + (xb - cx) * f, cy + (yb - cy) * f, z1), (cx + (xa - cx) * f, cy + (ya - cy) * f, z1)], mat, (xa + xb - 2 * cx, ya + yb - 2 * cy, .4))
    b.flaeche([(cx + (x - cx) * .9, cy + (y - cy) * .9, z1) for x, y in pk], mat)


def schrift(b, text, cx, y0, h, z, mat, dick=.07, sperrung=1.06):
    """Körperhafte Buchstaben, Versalhöhe h, Mitte bei cx, Unterkante y0, Rückseite bei z. Schrift: Noto Sans CJK (SIL Open Font License 1.1), liegt Blender bei; Inter taugt nicht, seine Buchstaben bestehen aus überlappenden Umrissen.
    Der Fettungsversatz verträgt keine spitzen Winkel: Wörter ohne A, K, M, N, V, W wählen"""
    cu = bpy.data.curves.new('schrift', 'FONT')
    cu.body, cu.align_x, cu.resolution_u, cu.offset, cu.space_character = text, 'CENTER', 3, .016, sperrung
    cu.font = bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'fonts', 'Noto Sans CJK Regular.woff2'), check_existing=True)
    ob = bpy.data.objects.new('schrift', cu)
    K.sc.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.array([q.co[:2] for q in me.vertices], float)
    x0, x1, u0, u1 = v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max()
    f = h / (u1 - u0)
    v = np.stack([(v[:, 0] - (x0 + x1) / 2) * f + cx, (v[:, 1] - u0) * f + y0], 1)
    rand = {}
    for q in me.polygons:
        ix = list(q.vertices)
        if sum(v[ix[i]][0] * v[ix[(i + 1) % len(ix)]][1] - v[ix[(i + 1) % len(ix)]][0] * v[ix[i]][1] for i in range(len(ix))) < 0:
            ix.reverse()
        b.flaeche([(float(v[i][0]), float(v[i][1]), z + dick) for i in ix], mat)
        for i in range(len(ix)):
            e = (ix[i], ix[(i + 1) % len(ix)])
            if (e[1], e[0]) in rand:
                del rand[(e[1], e[0])]
            else:
                rand[e] = 1
    for i, j in rand:   # Zarge der Buchstaben
        (xa, ya), (xb, yb) = v[i], v[j]
        b.flaeche([(xa, ya, z), (xb, yb, z), (xb, yb, z + dick), (xa, ya, z + dick)], mat)
    bpy.data.objects.remove(ob)


SOCKEL = [(0, 0), (.04, 0), (.04, .50), (0, .54)]


def teile():
    # =====================================================================================================
    # Gemeinsame Teile
    # =====================================================================================================
    # Leeres Feld: nur die Deckleisten. Der Kasten ist bloß einen halben Meter hoch und wird aufs Geschoss gedehnt: das spart Platz im flachen Bild.
    # Der Wandgenerator lässt den Sockel überall aussetzen, wo ein Teil bis zum Boden reicht; maßgeblich ist die Unterkante der Öffnung. Der schmale Schlitz hinter der linken Leiste (zu, von außen
    # nicht zu sehen) hält den Sockel deshalb unter leeren Feldern durchgehend
    b = teil('eg_leer', 'eg', art='fenster', rahmen=1, breite=BF, bank=0, gewicht=3, loch=bogen('gerade', X0 + .014, X0 + .046, .16, .45))
    leisten(b, .5)
    platte(b, X0 + .004, .155, X0 + .056, .455, -.008, 'wkante')
    b = teil('og_leer', 'og', rahmen=1, breite=BF, gewicht=5, familie='lager')
    leisten(b, .5)
    # Dasselbe ohne Leisten, für Bruchstein und Bretter: nur zwei Splitter hinter der Wand, die den Kasten aufspannen
    # (im Erdgeschoss ungedehnt einen Meter über dem Boden, damit der Sockel durchläuft)
    for name, rolle, meta in (('eg_blank', 'eg', {'art': 'fenster', 'sitz': 1, 'gewicht': 2.6}), ('og_blank', 'og', {'familie': 'stall', 'gewicht': 5, 'rahmen': 1, 'breite': BF})):
        b = teil(name, rolle, **meta)
        for y in (0, .497):
            b.flaeche([(-.2, y, -.02), (.2, y, -.02), (0, y + .003, -.02)], 'wkante')

    # Verladetor: Tor auf Rampenhöhe, Torabdichtung aus Schaumstoffkissen, Anfahrpuffer, Rampe aus Beton, Signalkasten
    TB, T0, T1 = 1.4, 1.2, 4.0


    def rampe(name, gewicht, offen):
        L = bogen('gerade', -TB, TB, T0, T1)
        b = teil(name, 'eg', art='tor', rahmen=1, breite=BF, loch=L, gewicht=gewicht, boden=1, vorn=1, familien=['lager'])
        leisten(b, HE)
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
    leisten(b, HE)
    b.laibung(L, .2, 'wkante')
    sockelanschluss(b, TW)
    platte(b, -TW, .03, TW, TH, -.2, 'torf')
    for i in range(4):
        x = -1.5 + i
        platte(b, x - .36, 2.05, x + .36, 2.45, -.195, 'dunkel')
        platte(b, x - .32, 2.09, x + .32, 2.41, -.19, 'glas')
    b.quader(-TW - .12, TH, 0, TW + .12, TH + .14, .05, 'wkante', ohne='h')                      # Tropfblech über dem Sturz
    b.quader(-2.4, 0, 0, 2.4, .035, .7, 'beton', ohne='hu')
    for s in (-1, 1):
        b.dreh([(.085, 0), (.085, 1.05), (.0, 1.1)], s * 2.25, .5, 6, 'gelb')

    # Stahltür mit Stufe, Leuchte, Fluchtwegschild, daneben Löschwasserkasten und Schaltschrank
    WD, HD, ST = 1.0, 2.1, .12


    def stahltuer(name, voll, **meta):
        L = bogen('gerade', -WD / 2, WD / 2, 0, HD)
        b = teil(name, 'eg', art='tuer', loch=L, sitz=ST, boden=1, **meta)
        b.zug([(.07, 0), (.07, .03), (0, .03), (0, -.1)], L, 'dunkel')
        b.scheibe(L, -.08, 'kante')
        b.quader(.28, .98, -.08, .42, 1.04, -.03, 'alu', ohne='h')
        platte(b, -WD / 2 + .03, .03, WD / 2 - .03, .28, -.076, 'alu')                            # Trittblech
        b.quader(-.16, HD + .30, 0, .16, HD + .38, .14, 'dunkel', ohne='hu')
        fl(b, [(-.16, HD + .30, 0), (.16, HD + .30, 0), (.16, HD + .30, .14), (-.16, HD + .30, .14)], 'weiss', (0, -1, 0))
        b.quader(-.8, -ST, 0, .8, 0, .7, 'beton', ohne='hu')
        if voll:
            platte(b, -.22, HD + .08, .22, HD + .26, .015, 'gruen')
            platte(b, -.06, HD + .12, .12, HD + .22, .019, 'weiss')
            b.quader(-2.25, .7, 0, -1.7, 1.4, .17, 'rot', ohne='h')
            platte(b, -2.1, .95, -1.85, 1.2, .174, 'weiss')
            b.quader(1.55, -ST, 0, 2.2, 1.45, .32, 'zink', ohne='hu')
            platte(b, 1.86, -ST + .1, 1.89, 1.38, .324, 'dunkel')
        else:                                                                                       # Fenster in der Tür, Klingel daneben
            platte(b, -.24, 1.35, .24, 1.85, -.076, 'dunkel')
            platte(b, -.20, 1.39, .20, 1.81, -.072, 'glas')
            b.quader(.68, 1.15, 0, .80, 1.35, .05, 'alu', ohne='h')
        sockelanschluss(b, WD / 2 + .05, ST)


    stahltuer('eg_tuer', True, gewicht=1)
    stahltuer('eg_tuer_b', False, gewicht=1)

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
    leisten(b, HG)
    glasfeld(b, -BW, 1.2, BW, 2.45, 0, .1, 'dunkel', 'glas', xs=(-1.1, 0, 1.1), d=.07)
    b.zug([(.05, 0), (.05, .02), (0, .02)], L, 'dunkel')
    b.profil([(0, 1.13), (.09, 1.13), (.09, 1.19), (0, 1.21)], -BW - .08, BW + .08, 'wkante', enden=True)
    platte(b, .04, 1.75, 1.06, 2.43, -.094, 'weiss')

    b = teil('og_licht', 'og', rahmen=1, breite=BF, gewicht=1.5, familie='lager')
    leisten(b, HG)
    b.quader(-2.5, 1.9, 0, 2.5, 3.0, .03, 'licht', ohne='h')
    b.quader(-2.55, 1.84, 0, 2.55, 1.9, .05, 'wkante', ohne='h')
    b.quader(-2.55, 3.0, 0, 2.55, 3.06, .05, 'wkante', ohne='h')

    b = teil('og_lamelle', 'og', rahmen=1, breite=BF, gewicht=.5, familie='lager')
    leisten(b, HG)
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


    def rahmenfeld(b, h):
        b.quader(X0, 0, 0, X0 + .3, h, .1, 'beton', ohne='hou')
        b.quader(X1 - .3, 0, 0, X1, h, .1, 'beton', ohne='hou')
        b.quader(X0 + .3, h - .45, 0, X1 - .3, h, .1, 'beton', ohne='hlro')


    def skelett(name, rolle, h, y0, y1, kipp=False, luefter=False, glas='glasalt', **meta):
        """Feld der Skelettfabrik: halbe Betonstützen, Riegel, dazwischen ein breites Sprossenfenster; kipp: zwei Flügel stehen offen; luefter: Lüfter statt vier Scheiben"""
        hw = 5 * PX
        L = bogen('gerade', -hw, hw, y0, y1)
        b = teil(name, rolle, rahmen=1, breite=BF, loch=L, **meta)
        rahmenfeld(b, h)
        b.zug([(.09, 0), (.09, .035), (0, .035), (0, -.17)], L, 'beton')
        b.scheibe(L, -.17, glas)
        sprossen(b, -hw, hw, y0, y1, -.16)
        if kipp:
            for x in (-3 * PX, 2 * PX):
                ya = y0 + PY * (2 if x < 0 else 1)
                yo, za, zb = ya + PY * .96, .10, -.15
                fl(b, [(x, ya + .06, za), (x + PX, ya + .06, za), (x + PX, yo, zb), (x, yo, zb)], 'eisen', (0, 1, 1))
                f = lambda dx, t: (x + dx, ya + .06 + (yo - ya - .06) * t + .003, za + (zb - za) * t + .004)
                fl(b, [f(.03, .07), f(PX - .03, .07), f(PX - .03, .93), f(.03, .93)], 'glas', (0, 1, 1))
                fl(b, [(x, ya + .055, za - .004), (x + PX, ya + .055, za - .004), (x + PX, yo - .005, zb - .004), (x, yo - .005, zb - .004)], 'eisen', (0, -1, -1))
                platte(b, x, ya, x + PX, ya + PY, -.158, 'dunkel')
        if luefter:
            xa, ya = 2 * PX, y1 - 2 * PY
            b.quader(xa + .02, ya + .02, -.16, xa + 2 * PX - .02, y1 - .04, -.08, 'zink', ohne='h')
            cx, cy, n = xa + PX, ya + PY - .01, 12
            b.flaeche([(cx + .33 * math.cos(2 * math.pi * i / n), cy + .33 * math.sin(2 * math.pi * i / n), -.076) for i in range(n)], 'dunkel')
            for i in range(4):
                w = math.pi / 2 * i + .3
                fl(b, [(cx, cy, -.07), (cx + .30 * math.cos(w), cy + .30 * math.sin(w), -.07), (cx + .30 * math.cos(w + .8), cy + .30 * math.sin(w + .8), -.055)], 'zink', (0, 0, 1))
        return b


    skelett('og_skelett_a', 'og', HG, 1.0, 2.5, kipp=True, gewicht=2, familie='skelett')
    skelett('og_skelett_b', 'og', HG, 1.0, 2.5, luefter=True, glas='glasalt2', gewicht=1.4, familie='skelett')
    skelett('eg_skelett_fenster', 'eg', HE, 1.0, 3.5, glas='glasalt2', art='fenster', sitz=1, gewicht=4, boden=1, familien=['skelett'])

    # Tor der Skelettfabrik: dasselbe Sektionaltor wie an der Halle, aber zwischen Betonstützen und unter dem Riegel, daneben eine Schlupftür
    L = bogen('gerade', -1.35, 2.15, .03, 3.6)
    b = teil('eg_skelett_tor', 'eg', art='tor', rahmen=1, breite=BF, loch=L, gewicht=1.4, boden=1, familien=['skelett'])
    rahmenfeld(b, HE)
    b.zug([(.12, 0), (.12, .035), (0, .035), (0, -.2)], L[1:] + L[:1], 'beton', zu=False)
    platte(b, -1.35, .03, 2.15, 3.6, -.2, 'torf')
    for i in range(3):
        x = -.72 + i * 1.12
        platte(b, x - .36, 1.95, x + .36, 2.35, -.195, 'dunkel')
        platte(b, x - .32, 1.99, x + .32, 2.31, -.19, 'glas')
    b.quader(-1.7, 0, 0, 2.5, .035, .6, 'beton', ohne='hu')
    platte(b, -2.4, .12, -1.62, 2.2, .012, 'dunkel')                                                # Schlupftür: flach aufgesetzt mit Zarge
    platte(b, -2.34, .12, -1.68, 2.14, .022, 'kante')
    platte(b, -1.83, 1.05, -1.75, 1.13, .03, 'alu')
    b.quader(-2.16, 2.36, 0, -1.86, 2.46, .16, 'dunkel', ohne='h')
    b.quader(X0, 0, 0, X0 + .33, .54, .14, 'beton', ohne='hu')
    b.quader(X1 - .33, 0, 0, X1, .54, .14, 'beton', ohne='hu')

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


    def plakat(b, xa, ya, xb, yb, z, mat):
        """Werbeplakat: Grund, Schlagzeile, Bild und Preisfeld als kleine Farbflächen. Aus fünf Metern liest sich das als Plakat, ohne dass ein Wort draufsteht"""
        platte(b, xa, ya, xb, yb, z, mat)
        kopf, bild, zeile = {'weiss': ('rot', 'kante', 'dunkel'), 'gelb': ('rot', 'weiss', 'dunkel')}.get(mat, ('weiss', 'weiss', 'weiss'))
        w, h, m, z1 = xb - xa, yb - ya, (xa + xb) / 2, z + .004
        platte(b, xa + .1 * w, yb - .17 * h, xb - .1 * w, yb - .07 * h, z1, kopf)
        platte(b, xa + .1 * w, yb - .25 * h, xb - .36 * w, yb - .21 * h, z1, zeile)
        rx, my = min(.30 * w, .22 * h), ya + .48 * h
        fl(b, [(m + rx * math.cos(R(45 * i + 22.5)), my + rx * math.sin(R(45 * i + 22.5)), z1) for i in range(8)], bild, (0, 0, 1))
        platte(b, xb - .46 * w, ya + .08 * h, xb - .08 * w, ya + .24 * h, z1 + .004, 'rot' if mat != 'gelb' else 'dunkel')
        platte(b, xa + .1 * w, ya + .17 * h, xa + .46 * w, ya + .20 * h, z1, zeile)
        platte(b, xa + .1 * w, ya + .10 * h, xa + .40 * w, ya + .13 * h, z1, zeile)


    def vordach(b, z0=0):
        """Kragplatte über einem Feld: Blende in der Akzentfarbe, unten Leuchten. Hängt am Feld und nicht als Band an der Wand, sonst ragte sie an den Hausecken ins Leere"""
        ya, yb, tv, x0, x1 = 3.62, 4.06, 1.7, X0, X1
        fl(b, [(x0, yb, z0), (x1, yb, z0), (x1, yb - .06, tv), (x0, yb - .06, tv)], 'blechdach', (0, 1, 0))
        fl(b, [(x0, ya, z0), (x1, ya, z0), (x1, ya + .06, tv), (x0, ya + .06, tv)], 'unter', (0, -1, 0))
        b.quader(x0, ya, tv, x1, yb, tv + .05, 'kante', ohne='lr')
        for x, s in ((x0, -1), (x1, 1)):
            fl(b, [(x, ya, z0), (x, yb, z0), (x, yb, tv + .05), (x, ya, tv + .05), (x, ya, tv), (x, ya + .06, tv)], 'kante', (s, 0, 0))
        for x in (-1.5, 1.5):
            fl(b, [(x - .6, ya + .025, tv - .85), (x + .6, ya + .025, tv - .85), (x + .6, ya + .032, tv - .65), (x - .6, ya + .032, tv - .65)], 'leuchte', (0, -1, 0))


    def glasfront(name, gewicht, pfosten, plakate):
        L = bogen('gerade', -GW, GW, G0, G1)
        b = teil(name, 'eg', art='laden', rahmen=1, breite=BF, loch=L, gewicht=gewicht, boden=1, vorn=1)
        marke(b, HE)
        glasfeld(b, -GW, G0, GW, G1, 0, .12, 'alu', 'schau', xs=pfosten, ys=(.38, 2.55), d=.07, bank=False)
        platte(b, -GW, G0, GW, .38, -.112, 'dunkel')                                              # Brüstung
        for xa, ya, xb, yb, mat in plakate:                                                       # Plakate in der Scheibe; das lange Band oben bleibt glatt
            (platte if xb - xa > 3 else plakat)(b, xa, ya, xb, yb, -.114, mat)
        b.quader(-GW - .1, G1, 0, GW + .1, G1 + .1, .05, 'alu', ohne='h')
        vordach(b)


    glasfront('eg_markt_glas_a', 9, (-1.3, 0, 1.3), [(-2.45, .55, -1.45, 2.4, 'kante'), (.15, 1.2, 1.15, 2.4, 'weiss'), (1.45, .55, 2.45, 1.5, 'gelb')])
    glasfront('eg_markt_glas_b', 8, (-.87, .87), [(-2.5, 2.65, 2.5, 3.2, 'kante'), (-.7, .6, .7, 1.6, 'weiss')])

    # Eingangsportal (als Erker: je Laden genau eins, mitten in der Schauseite): vorgesetzter Rahmen in der Akzentfarbe, zurückgesetzte Schiebetüren, darüber der Schriftzug
    VP2, E1, ET, PB, HS1 = .55, 3.45, .9, .62, 2.1
    EW = X1 - PB
    b = teil('erker_markt_eg', 'erker', art='eg', breite=BF, boden=1, loch=bogen('gerade', -EW, EW, .02, E1))   # das Loch zählt nur beim Backen: sonst läge der Eingang hinter der Rückwand im Dunkeln
    for s in (-1, 1):
        xa, xb = (X0, -EW) if s < 0 else (EW, X1)
        platte(b, xa, 0, xb, HE, VP2, 'kassette')
        fl(b, [(s * X1, 0, 0), (s * X1, 0, VP2), (s * X1, HE, VP2), (s * X1, HE, 0)], 'kassette', (s, 0, 0))
        fl(b, [(s * EW, 0, VP2), (s * EW, E1, VP2), (s * EW, E1, -ET), (s * EW, 0, -ET)], 'weiss', (-s, 0, 0))
    platte(b, -EW, E1, EW, HE, VP2, 'kassette')
    fl(b, [(-EW, E1, VP2), (EW, E1, VP2), (EW, E1, -ET), (-EW, E1, -ET)], 'unter', (0, -1, 0))
    fl(b, [(-EW, .02, VP2 + .9), (EW, .02, VP2 + .9), (EW, .02, -ET), (-EW, .02, -ET)], 'dunkel', (0, 1, 0))    # Schmutzfangmatte
    platte(b, -EW, .02, EW, E1, -ET, 'schau')
    for x in (-EW + .04, -1.15, 0, 1.15, EW - .04):
        b.quader(x - .04, .02, -ET, x + .04, 2.45, -ET + .06, 'alu', ohne='hou')
    b.quader(-EW, 2.45, -ET, EW, 2.68, -ET + .14, 'alu', ohne='hlr')                               # Antriebskasten der Schiebetüren
    for x, y, w, h, m in ((-EW + .45, 1.1, .5, .75, 'weiss'), (EW - .95, .9, .55, .4, 'gelb')):        # Aushang an der Scheibe
        plakat(b, x, y, x + w, y + h, -ET + .006, m)
    for x in (-1.2, 1.2):
        fl(b, [(x - .3, E1 - .004, -.4), (x + .3, E1 - .004, -.4), (x + .3, E1 - .004, .1), (x - .3, E1 - .004, .1)], 'weiss', (0, -1, 0))   # Deckenleuchten
    vordach(b, VP2)
    for x in (-1.6, 1.6):
        b.dreh([(.06, 0), (.06, .95), (.0, .98)], x, VP2 + 1.3, 6, 'zink')


    def schild(name, text, gewicht):
        """Aufsatz des Portals mit Schriftzug. Nur erfundene Gattungswörter, keine Marken"""
        b = teil(name, 'erker', art='og', breite=BF, gewicht=gewicht)
        platte(b, X0, 0, X1, HS1, VP2, 'kassette')
        for s in (-1, 1):
            fl(b, [(s * X1, 0, 0), (s * X1, 0, VP2), (s * X1, HS1, VP2), (s * X1, HS1, 0)], 'kassette', (s, 0, 0))
        schrift(b, text, 0, .2, .9, VP2 + .01, 'weiss')                                           # tief genug, dass das Attikaband den Schriftzug im flachen Bild nicht anschneidet (Geschosse ab 1,65 m)
        if name in NUR:
            K.quellen['NotoSansCJK'] = {'id': 'NotoSansCJK', 'quelle': 'https://github.com/notofonts/noto-cjk', 'lizenz': 'SIL Open Font License 1.1 (Schriftzüge der Märkte)'}


    schild('erker_schild_a', 'SUPER', 2)
    schild('erker_schild_b', 'STORE', 2)
    schild('erker_schild_c', 'OUTLET', 1.5)
    schild('erker_schild_d', 'SPORT', 1.6)
    schild('erker_schild_e', 'FOOD', 1.8)
    schild('erker_schild_f', 'SHOES', 1.6)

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

    b = teil('sims_markt', 'sims', breite=2.9)                                                  # hohes farbiges Band rundum
    b.profil([(0, -.7), (.06, -.7), (.06, ATT + .04), (-.27, ATT + .04)], 0, 2.9, 'kante')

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
    walze(b, -1.95, .68, -1.25, -.35, .65, 14, 'stroh')
    walze(b, -.85, .68, -1.25, -.45, .65, 14, 'stroh')
    walze(b, -1.4, 1.82, -1.25, -.4, .65, 14, 'stroh')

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
    walze(b, -1.85, .68, -1.25, -.3, .65, 14, 'stroh')
    walze(b, -.5, .68, -1.25, -.4, .65, 14, 'stroh')
    walze(b, -1.2, 1.82, -1.25, -.35, .65, 14, 'stroh')
    for y in (.3, .55, .8, 1.05, 1.3):                                                             # Weidetor aus verzinktem Rohr vor der rechten Hälfte
        b.stab((.25, y, -.05), (2.55, y, -.05), .04, 'zink')
    for x in (.25, 1.4, 2.55):
        b.stab((x, .15, -.05), (x, 1.4, -.05), .045, 'zink')

    # Stalltür, quer geteilt, daneben eine Tränke (festes Maß)
    WS, HS2 = 1.2, 2.05
    L = bogen('gerade', -WS / 2, WS / 2, 0, HS2)
    b = teil('eg_stalltuer', 'eg', art='tuer', loch=L, sitz=.06, gewicht=1, boden=1)
    b.zug([(.12, 0), (.12, .04), (0, .04), (0, -.12)], L, 'holzroh')
    b.scheibe(L, -.08, 'bretter')
    platte(b, -WS / 2, 1.02, WS / 2, 1.05, -.076, 'dunkel')
    for y in (.2, .8, 1.25, 1.85):
        b.quader(-WS / 2 + .03, y, -.08, WS / 2 - .1, y + .07, -.065, 'eisen', ohne='hlr')
    b.quader(-.14, HS2 + .25, 0, .14, HS2 + .33, .14, 'dunkel', ohne='hu')

    # Stallfenster zu zweit, mit Sprossen und Holzbank (festes Maß)
    b = teil('eg_stallfenster', 'eg', art='fenster', sitz=1.55, gewicht=4)
    for cx in (-.95, .95):
        platte(b, cx - .5, 0, cx + .5, .8, .012, 'glasalt2')
        for xa, ya, xb, yb in ((cx - .56, -.06, cx - .48, .86), (cx + .48, -.06, cx + .56, .86), (cx - .48, .78, cx + .48, .86)):
            b.quader(xa, ya, 0, xb, yb, .05, 'holzroh', ohne='h')
        b.quader(cx - .64, -.1, 0, cx + .64, 0, .1, 'holzroh', ohne='h')
        platte(b, cx - .025, 0, cx + .025, .78, .03, 'weiss')
        platte(b, cx - .48, .38, cx + .48, .42, .032, 'weiss')

    # Vor der Wand abgestellt: Stapel Strohballen, Tränke, angelehnte Bretter (festes Maß)
    b = teil('eg_ballen', 'eg', art='fenster', sitz=0, gewicht=1.2, boden=1)
    for i, (x, y, w) in enumerate(((-1.95, 0, .95), (-.98, 0, .95), (-1.7, .44, .95), (-.74, .44, .85), (-1.42, .88, .95))):
        b.quader(x, y, .04 + .05 * (i % 2), x + w, y + .43, .52 + .05 * (i % 3), 'stroh', ohne='hu')
    b.quader(.75, .1, .08, 2.05, .6, .62, 'zink', ohne='hu')
    fl(b, [(.8, .54, .13), (2.0, .54, .13), (2.0, .54, .57), (.8, .54, .57)], 'dunkel', (0, 1, 0))
    for x in (.85, 1.85):
        b.quader(x, 0, .12, x + .1, .1, .58, 'zink', ohne='uo')
    for x, h in ((.35, 2.3), (.5, 2.05)):
        fl(b, [(x, 0, .5), (x + .14, 0, .5), (x + .14, h, .04), (x, h, .04)], 'holzroh', (0, .2, 1))
        fl(b, [(x + .14, 0, .5), (x + .14, 0, .46), (x + .14, h, 0), (x + .14, h, .04)], 'holzroh', (1, 0, 0))
        fl(b, [(x, 0, .5), (x, 0, .46), (x, h, 0), (x, h, .04)], 'holzroh', (-1, 0, 0))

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
def kachel(schluessel, tex, breite, hell=None, orm=False, stapel=False, quer=False, n=1024, farbe=(1, 1, 1), grau=False):
    """stapel: Fotos, die doppelt so breit wie hoch sind, zweimal übereinander (Ziegel behalten ihr Maß); quer: um 90 Grad gedreht (liegendes Trapezblech);
    grau: erst entfärben (kräftig gestrichenes Blech hat im Blau fast nichts mehr, Hochziehen je Kanal gäbe ein giftiges Gelb)"""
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
        if grau:
            lin = np.repeat((lin @ np.array((.3, .55, .15), np.float32))[:, :, None], 3, 2)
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


def glatt(x, sigma):
    """Weichzeichner über den Rand hinweg (Fourier), damit eine Kachel kachelbar bleibt"""
    n = x.shape[0]
    f = np.fft.fftfreq(n)
    g = np.exp(-2 * (math.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(x) * g))


def eigen(schluessel, breite, bauen, orm=False, n=1024):
    """Gerechnete Kachel für Flächen, deren Foto sich auf hundert Metern sichtbar wiederholen würde. bauen(x, y, fein) liefert Helligkeit (linear), Höhe in Metern und Rauheit; fein: gerechnetes Korn mit Poren. Ein Foto taugt dafür nicht, jede Schramme darin käme alle paar Meter wieder"""
    zufall = np.random.default_rng(sum(map(ord, schluessel)))

    def koernung(sigma):
        x = glatt(zufall.standard_normal((n, n)), sigma)
        return x / x.std()
    fein = np.clip(.065 * koernung(.6) + .045 * koernung(1.6) + .03 * koernung(4.5), -.35, .35)
    fein -= .22 * np.clip(koernung(1.1) - 3.1, 0, 1)                                                  # einzelne Poren
    y, x = np.mgrid[0:n, 0:n] / n * breite
    hell, hoch, rau = bauen(x, y, fein)
    c = nach_srgb(np.repeat(np.clip(hell, 0, 1)[:, :, None], 3, 2)).astype(np.float32)
    s = n / breite
    dx, dy = (np.roll(hoch, -1, 1) - np.roll(hoch, 1, 1)) * s / 2, (np.roll(hoch, -1, 0) - np.roll(hoch, 1, 0)) * s / 2
    nm = np.stack([-dx, -dy, np.ones_like(dx)], 2)
    nm = (nm / np.linalg.norm(nm, axis=2, keepdims=True) * .5 + .5).astype(np.float32)
    d = 'gewerbe_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88)
    schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 92)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'n': d + '_n.webp', 'breite': breite}
    if orm:
        schreibe(os.path.join(K.aus, d + '_orm.webp'), np.stack([np.ones_like(hell), np.clip(rau, 0, 1), np.zeros_like(hell)], 2).astype(np.float32), 90)
        e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


def paneel(x, y, fein):
    """Sandwichpaneele: liegende Tafeln, einen Meter hoch, mit Schattenfuge und ganz flacher Linierung"""
    t = np.abs((y + .5) % 1. - .5)                                                                   # Abstand zur nächsten Fuge
    f = np.clip(1 - t / .011, 0, 1)
    lin = .5 + .5 * np.cos(2 * math.pi * y / .05)
    return .80 * (1 + .12 * fein) * (1 - .72 * np.clip(f * 1.6, 0, 1)), -.012 * f + .0006 * lin + .0006 * fein, .5 + .2 * fein


def dachbahn(x, y, fein):
    """Kunststoffbahnen auf dem Flachdach: 1,5 m breit, geschweißte Überlappung, je Bahn etwas anders gealtert, Querstöße versetzt"""
    b = np.floor(y / 1.5).astype(int) % 4
    ton = np.array([1.02, .97, 1.0, .985])[b]
    q = np.array([1.1, 4.3, 2.6, 5.2])[b]
    t, u = y % 1.5, np.abs((x - q + 3.) % 6. - 3.)
    naht = np.maximum(np.clip(1 - np.abs(t - .012) / .014, 0, 1), np.clip(1 - u / .012, 0, 1))
    rand = np.clip(1 - np.abs(t - .06) / .05, 0, 1)                                                  # Schmutz sammelt sich an der Schweißnaht
    return .72 * ton * (1 + .22 * fein) * (1 - .30 * naht) * (1 - .07 * rand), .004 * (t < .08) + .0012 * fein, .72 + .3 * fein


def fertigteil(x, y, fein):
    """Betonfertigteile: drei Meter hohe liegende Tafeln mit dunkler Dichtfuge, Waschbetonkorn. Die stehenden Stöße machen die Deckleisten der Felder, sonst lägen zwei Raster übereinander"""
    t = np.abs((y + 1.5) % 3. - 1.5)
    f = np.clip(1.25 - t / .014, 0, 1)
    rand = np.clip(1 - t / .12, 0, 1)                                                                # Kanten der Tafeln dunkeln zuerst nach
    return .66 * (1 + 1.1 * fein) * np.where(y < 3., 1., .98) * (1 - .62 * f) * (1 - .06 * rand), -.012 * f + .003 * fein, .8 + .3 * fein


def altputz(x, y, fein):
    """Glatter alter Industrieputz: feines Korn, weiche Wolken; Flecken, Nässe und abgeplatzte Stellen macht die Seite, die wiederholen sich nicht"""
    return .64 * (1 + .55 * fein), .004 * fein, .85 + .2 * fein


def geliehen(schluessel, tex, breite, orm=False):
    """Kachel, die ein anderer Bausatz schon in models/bau abgelegt hat: nur eintragen, nicht noch einmal schreiben"""
    K._tex(tex, 'color')
    e = {'c': tex + '_c.webp', 'c_k': tex + '_c_k.webp', 'n': tex + '_n.webp', 'breite': breite}
    if orm:
        e['orm'] = tex + '_orm.webp'
    K.kacheln[schluessel] = e


def kacheln(satz):
    if satz == 'gewerbe':   # die Bilder liegen einmal im Ordner; der zweite Backlauf trägt sie nur ein
        kachel('trapez', 'box_profile_metal_sheet', 2.0, hell=.80, grau=True)              # Trapezblech, Rippen stehend
        kachel('quer', 'box_profile_metal_sheet', 2.0, hell=.80, grau=True, quer=True)     # dasselbe liegend
        kachel('block', 'concrete_wall_004', 2.0, hell=.80)                                # gestrichene Betonsteine
        eigen('paneel', 3.0, paneel)                                                       # glatte Sandwichpaneele
        eigen('beton', 6.0, fertigteil)                                                    # Betonfertigteile
        eigen('dach', 6.0, dachbahn, orm=True)                                             # Dachbahnen
        GETEILT.update({k: K.kacheln[k] for k in ('trapez', 'dach')})
    else:
        K.kacheln.update(GETEILT or {'trapez': {'c': 'gewerbe_k_trapez_c.webp', 'c_k': 'gewerbe_k_trapez_c_k.webp', 'n': 'gewerbe_k_trapez_n.webp', 'breite': 2.0},
                                     'dach': {'c': 'gewerbe_k_dach_c.webp', 'c_k': 'gewerbe_k_dach_c_k.webp', 'n': 'gewerbe_k_dach_n.webp', 'orm': 'gewerbe_k_dach_orm.webp', 'breite': 6.0}})
        for t in ('box_profile_metal_sheet',):
            K._tex(t, 'color')                                                              # für die Quellenliste
        kachel('ziegel', 'Bricks097', 2.0, stapel=True)                                    # alter dunkler Fabrikziegel
        kachel('bretter', 'wood_planks_grey', 1.5, hell=.30)                               # stehende Bretter, farblos: der Ton kommt aus den Regeln
        kachel('welle', 'asbestos_sheet_02', 1.8, hell=.74, orm=True)                      # Wellplatten aus Faserzement fürs Scheunendach
        geliehen('stein', 'plaster_stone_wall_02', 2.12)                                   # Bruchstein, liegt schon für fachwerk und mittelmeer im Ordner
        eigen('putz', 4.0, altputz)                                                        # alter Putz über dem Ziegel


GETEILT = {}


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
BLECH = {'abplatzen': 0, 'feucht': .1, 'algen': .08, 'flecken': .04, 'laufspuren': .35}   # Blech saugt nichts auf: kaum Nässe und Wolken, nur Laufspuren
OHNE = {'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'symmetrie': 0}
R_HALLE = {
    'feld': [5.0, 6.6], 'geschoss': HG, 'erdgeschoss': HE, 'rand': .4,
    'wand': {'name': 'trapez', 'kachel': 'trapez', 'gewicht': 3, **BLECH},
    'waende': [{'name': 'quer', 'kachel': 'quer', 'gewicht': 2, **BLECH},
               {'name': 'beton', 'kachel': 'beton', 'abplatzen': 0, 'feucht': .3, 'algen': .15, 'flecken': .2, 'laufspuren': .5, 'gewicht': 1.2, 'farben': ['#f3f0e8', '#e4e0d6', '#fbf8f0', '#d6d2c8', '#efe5d4', '#dfe3e6']},
               {'name': 'paneel', 'kachel': 'paneel', 'gewicht': 2.5, **BLECH}],
    'farben': {'wand': ['#d9dcdd', '#eef0ee', '#c3c7c9', '#e6e1d3', '#9fa6aa', '#eef0ee', '#d9dcdd', '#7c8a94', '#b8beb6', '#587c9a', '#5f7d69', '#f4f4f0'],
               'akzent': ['#1f5fa8', '#2e7d4f', '#c0392b', '#30363c', '#e07b1a', '#1d3f6e', '#5a6268', '#d9a400', '#0f7a8a', '#30363c']},
    'dach': FLACH(['#c9cbcc', '#e4e4e0', '#9a9c9d', '#b5b0a4', '#d6d8d9'], 3), 'haus': {'breite': [60, 105], 'traufsprung': 1.2},   # erst Hallen über 140 m werden geteilt
    **OHNE, 'krone': 0, 'tueren': {'abstand': 30, 'mitte': .2, 'wand': 6}, 'hof': {'fenster': 1},
    'erker': {'anteil': .6, 'von': 0, 'bis': 9, 'spalte': 'seite'}, 'glas': {'spiegel': .4},
}
R_ALT = {
    'feld': [4.8, 6.4], 'geschoss': 3.6, 'erdgeschoss': HE, 'rand': .35,
    'wand': {'name': 'ziegel', 'kachel': 'ziegel', 'abplatzen': 0, 'feucht': .6, 'algen': .35, 'flecken': .7, 'gewicht': 3, 'farben': ['#ffffff', '#f3e3d8', '#e2d5cc', '#ffeedd', '#d9c8c0', '#f0d2bc', '#cdbfb6']},
    'waende': [{'name': 'putz', 'kachel': 'putz', 'mauer': 'ziegel', 'abplatzen': .5, 'feucht': .7, 'algen': .4, 'flecken': .85, 'gewicht': 1.2, 'farben': ['#d8d2c4', '#c9c4b8', '#e2dccd', '#bdb5a6', '#d9c7a8']}],
    'farben': {'wand': ['#ffffff'], 'akzent': ['#2f4a3a', '#5a2f24', '#2c3f55', '#3a3a38', '#6b6f6a', '#7a5a2a', '#1f3b2c']},
    'dach': FLACH(['#8a8883', '#75736e', '#9b978f', '#686866'], 2.2, ATA),                   # dieselben Bahnen, dunkler: alte Dachpappe
    **OHNE, 'krone': .7, 'tueren': {'abstand': 32, 'mitte': .4, 'wand': 6}, 'hof': {'fenster': .9}, 'glas': {'spiegel': .35},
}
R_MARKT = {
    'feld': [5.0, 6.6], 'geschoss': 2.1, 'erdgeschoss': 3.8, 'rand': .4,
    'wand': {'name': 'paneel', 'kachel': 'paneel', 'abplatzen': 0, 'feucht': .08, 'algen': .06, 'flecken': .04, 'laufspuren': .25, 'gewicht': 3},
    'waende': [{'name': 'block', 'kachel': 'block', 'abplatzen': 0, 'feucht': .2, 'algen': .1, 'flecken': .14, 'laufspuren': .3, 'gewicht': 2, 'farben': ['#efe9da', '#e3dccb', '#f4f1e8', '#d9d4c8', '#e9dfc6']},
               {'name': 'quer', 'kachel': 'quer', 'gewicht': 1.2, **BLECH}],
    'farben': {'wand': ['#f1f1ee', '#e3e4e2', '#d6d8d8', '#f4f0e4', '#c9cccd', '#f1f1ee', '#ebe6d8'],
               'akzent': ['#b3262b', '#1f5fa8', '#2e8048', '#dd9c0a', '#d4601a', '#30363c', '#0f6f8a', '#a5232a', '#1d3f6e', '#5c7a2a']},
    'dach': FLACH(['#c9cbcc', '#e4e4e0', '#b5b0a4', '#d6d8d9'], 3),
    'haus': {'breite': [24, 46], 'traufsprung': .7}, 'erker': {'anteil': 1, 'von': 0, 'bis': 1, 'spalte': 'mitte'},
    **OHNE, 'krone': 0, 'tueren': {'abstand': 200, 'mitte': .2, 'wand': 6}, 'hof': {'fenster': 1}, 'glas': {'spiegel': .22},
}
R_HOF = {
    'feld': [4.6, 6.2], 'geschoss': 3.0, 'erdgeschoss': 4.2, 'rand': .35,
    'wand': {'name': 'bretter', 'kachel': 'bretter', 'abplatzen': 0, 'feucht': .4, 'algen': .3, 'flecken': .3, 'laufspuren': .35, 'gewicht': 3, 'eg': 'stein', 'egAnteil': .5,
             'farben': ['#d9c4a4', '#b9a084', '#c8b8a2', '#94785c', '#c25846', '#a8473a', '#8d8478', '#e2d6c4']},
    'waende': [{'name': 'stein', 'kachel': 'stein', 'abplatzen': 0, 'feucht': .4, 'algen': .4, 'flecken': .25, 'laufspuren': .3, 'gewicht': .9, 'farben': ['#ffffff', '#efe6d6', '#dcd6cc', '#f4e6cc']},
               {'name': 'trapez', 'kachel': 'trapez', 'gewicht': 2, **BLECH, 'farben': ['#4f6b4a', '#6d5a45', '#8a8f8c', '#5c6b70', '#7a3b2e', '#c9cccb', '#3f5a48', '#d8d6cc']}],
    'farben': {'wand': ['#ffffff'], 'akzent': ['#48544a', '#7a2f25', '#6a5540', '#5f6468', '#2a4a66', '#8a7a62', '#3c4a40']},
    'dach': {'form': 'sattel', 'neigung': 16, 'ueberstand': .45, 'ortgang': .35, 'kachel': 'welle', 'farben': ['#c4c1b8', '#a3a199', '#8e9187', '#b0a79a', '#8a5546', '#667566'], 'kamine': 1.8},
    **OHNE, 'krone': 0, 'tueren': {'abstand': 40, 'mitte': .3, 'wand': 6}, 'hof': {'fenster': 1}, 'glas': {'spiegel': .35},
}

T = lambda name, **anders: (name, anders)                                # Teil mit den Angaben, die in dieser Spielart anders sind (None löscht eine Angabe); ein Teil darf mehrfach vorkommen
NEBEN = lambda name, gewicht: T(name, art='neben', gewicht=gewicht)      # Tür auch an den Seitenwänden: als Nicht-Tür in den Lostopf der Felder
SPIELARTEN = {
    'gewerbe': [
        ('gewerbe', [
            T('og_leer'), T('og_licht'), T('og_lamelle'), T('og_band'), T('og_leer', familie='werk', gewicht=2), T('og_lamelle', familie='werk', gewicht=.5),
            T('og_leer', familie='logistik', gewicht=4), T('og_licht', familie='logistik', gewicht=.5),
            # lager: hier und da ein Tor; logistik: Tor an Tor über die ganze Schauseite; werk: ebenerdige Tore und Büros
            T('eg_rampe_a'), T('eg_rampe_b'), T('eg_rampe_a', familien=['logistik'], gewicht=34), T('eg_rampe_b', familien=['logistik'], gewicht=9), T('eg_tor', familien=['logistik'], gewicht=3),
            T('eg_leer', gewicht=2.4), T('eg_luft', gewicht=.9), T('eg_buero', familien=['lager', 'logistik'], vorn=None, gewicht=.5), T('eg_tor', familien=['lager'], gewicht=.7), T('eg_tor', familien=['werk'], gewicht=3.5),
            T('eg_buero'), T('eg_tuer'), T('eg_tuer_b'), NEBEN('eg_tuer_b', .4), T('erker_eg'), T('erker_og'), T('erkerdach'),
            T('sims'), T('sockel'), T('ecke'), T('lauf_streifen'), T('anbau_rohr'),
            T('dach_kuppel'), T('dach_rtu'), T('dach_solar'), T('dach_luefter')], R_HALLE, ['trapez', 'quer', 'beton', 'paneel', 'dach']),
        ('gewerbe_markt', [
            T('og_leer', familie='markt'),
            T('eg_markt_glas_a'), T('eg_markt_glas_b'), T('eg_markt_glas_b', art='tuer', gewicht=1), T('eg_markt_wagen', gewicht=2.5), T('eg_leer', gewicht=1.3), T('eg_luft', gewicht=1.2), T('eg_buero', gewicht=1.6, vorn=None, familien=None), T('eg_tor', gewicht=.6), NEBEN('eg_tuer', .4), NEBEN('eg_tuer_b', .4),
            T('erker_markt_eg'), T('erker_schild_a'), T('erker_schild_b'), T('erker_schild_c'), T('erker_schild_d'), T('erker_schild_e'), T('erker_schild_f'), T('erkerdach'),
            T('sims_markt'), T('sockel'), T('anbau_rohr', anteil=.35),
            T('dach_rtu', gewicht=3), T('dach_kuppel', gewicht=2), T('dach_solar', gewicht=1.5), T('dach_luefter', gewicht=1)], R_MARKT, ['paneel', 'block', 'quer', 'dach'])],
    'gewerbe_alt': [
        ('gewerbe_alt', [
            T('og_alt_a'), T('og_alt_zu'), T('og_skelett_a'), T('og_skelett_b'),
            T('eg_alt_fenster'), T('eg_alt_tor'), T('eg_alt_tor', art='tuer', gewicht=1), T('eg_skelett_fenster'), T('eg_skelett_tor'), T('eg_skelett_tor', art='tuer', gewicht=1),
            T('sims_alt'), T('sockel'), T('krone_shed'), T('anbau_rohr', anteil=.8), T('anbau_lampe', anteil=.08),
            T('dach_schlot'), T('dach_luefter', gewicht=2.5), T('dach_kuppel', gewicht=1)], R_ALT, ['ziegel', 'putz', 'dach']),
        ('gewerbe_hof', [
            T('og_spalt'), T('og_luke', gewicht=1.4), T('og_blank'),
            T('eg_scheunentor_a'), T('eg_scheunentor_b', gewicht=1.6), T('eg_offen'), T('eg_blank'), T('eg_stallfenster'), T('eg_ballen'), T('eg_stalltuer'), NEBEN('eg_stalltuer', .5), T('eg_tor', waende=['trapez'], gewicht=1.5),
            T('sims_hof'), T('sockel', waende=['trapez']), T('anbau_rohr', anteil=.4), T('dach_lichtplatte'), T('dach_haube')], R_HOF, ['bretter', 'stein', 'trapez', 'welle'])],
}


def spielart(satz, name, liste, regeln, kn):
    js = json.load(open(os.path.join(K.aus, satz + '_alle.json'), encoding='utf-8'))
    nach = {t['name']: t for t in js['teile']}
    tl = []
    for tn, anders in liste:
        t = dict(nach[tn])
        t.update(anders)
        if 'flach' in t and t['kasten'][3] - t['kasten'][0] >= t.get('breite', 99) - .03:           # Teile, die Kante an Kante stehen: im flachen Bild zwei Bildpunkte vom Rand weg, sonst wird die Deckung dort halb und eine Fuge blitzt auf
            u0, v0, u1, v1 = t['flach']
            t['flach'] = [round(u0 + 2 / K.flach, 5), v0, round(u1 - 2 / K.flach, 5), v1]
        tl.append({k: v for k, v in t.items() if v is not None})
    js.update(name=name, glb=satz, regeln=regeln, teile=tl, kacheln={k: js['kacheln'][k] for k in kn})
    json.dump(js, open(os.path.join(K.aus, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Spielart %s: %d Teile, %d Dreiecke' % (name, len(tl), sum(nach[n]['dreiecke'] for n in {t['name'] for t in tl})))


def teil(name, rolle, **meta):
    """Was der laufende Backlauf nicht braucht, wird gebaut, aber nicht in den Bausatz aufgenommen"""
    return K.teil(name, rolle, **meta) if name in NUR else Bau(K, name, rolle, meta)


def als_ein_netz():
    """Backt alle Teile als EIN Netz: Blender richtet sonst für jedes Teil in jedem Durchgang die ganze Szene neu ein. Beim Zusammenlegen geht der eigene Nullpunkt der Teile verloren;
    Fugen, Scheiben und Regale hängen aber daran. Darum trägt jede Ecke ihre alte Lage im Attribut `ort`, und die Materialien lesen das statt der Objektkoordinate"""
    for m in K.mats.values():
        nt = m['mat'].node_tree
        at = nt.nodes.new('ShaderNodeAttribute')
        at.attribute_type, at.attribute_name = 'GEOMETRY', 'ort'
        for tc in [k for k in nt.nodes if k.type == 'TEX_COORD']:
            for ziel in [l.to_socket for l in tc.outputs['Object'].links]:
                nt.links.new(at.outputs['Vector'], ziel)
    # Die Werkbank stellt die Teile neun Meter auseinander; Schlot, Sheddach und Solarfeld sind größer. Doppelter Abstand, damit kein Teil dem Nachbarn Schatten macht
    objekt, wand, alt, eins = K._objekt, K._wand, K._backe, {}

    def neu_objekt(b, versatz):
        ob = objekt(b, versatz * 2)
        me = ob.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        me.attributes.new('ort', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        return ob

    def loese():
        for o in eins.get('teile', ()):
            o.hide_render = False
        if eins:
            bpy.data.objects.remove(eins['netz'])
        eins.clear()

    def backe(art, bild, proben, obs, aktiv=None, **kw):
        if eins.get('fuer') != bool(aktiv):   # erst der Atlas (alle Teile), dann die flache Fernstufe (nur Wandteile, von vorn auf ein Viereck)
            loese()
            for o in list(bpy.context.selected_objects):
                o.select_set(False)
            kopien = []
            for o in obs:
                c = o.copy()
                c.data = o.data.copy()
                K.sc.collection.objects.link(c)
                c.select_set(True)
                kopien.append(c)
            bpy.context.view_layer.objects.active = kopien[0]
            bpy.ops.object.join()
            # Cycles trennt ein Netz nur an scharfen KANTEN. Flächen, die sich bloß in einer Ecke berühren, teilen sich dort eine Normale: im Normalenbild stand dann ein Verlauf quer über die Fläche,
            # auf der Seite sah das wie ein wandernder Schatten aus. Darum hier jeden Fächer mit eigener Ecke versehen
            bm = bmesh.new()
            bm.from_mesh(kopien[0].data)
            bmesh.ops.split_edges(bm, edges=[k for k in bm.edges if not k.smooth])
            for v in list(bm.verts):
                if len(v.link_faces) > 1:
                    bmesh.utils.vert_separate(v, [])
            bm.to_mesh(kopien[0].data)
            bm.free()
            eins.update(fuer=bool(aktiv), netz=kopien[0], teile=list(obs))
            for o in obs:
                o.hide_render = True
        return alt(art, bild, proben, [eins['netz']], aktiv=aktiv, **kw)
    K._objekt, K._wand, K._backe = neu_objekt, lambda b, versatz, lo, hi: wand(b, versatz * 2, lo, hi), backe
    return loese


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
    kacheln(satz)
    K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser
    loese = als_ein_netz()
    K.fertig(None)
    loese()
    os.replace(os.path.join(K.aus, satz + '.json'), os.path.join(K.aus, satz + '_alle.json'))
    for name, liste, regeln, kn in arten:
        spielart(satz, name, liste, regeln, kn)
    os.remove(os.path.join(K.aus, satz + '_alle.json'))
