# Bausatz London: Großbritannien und Irland. Zwei Teilsätze mit eigenen Bildern, acht Spielarten (je eine JSON und GLB):
#   Satz a (london_*.webp)
#   london          georgianische Reihenhäuser (Bloomsbury, Islington, Dublin): gelber Londoner Ziegel, Schiebefenster unter gefächerten Ziegelstürzen,
#                   Stuck-Erdgeschoss, Tür mit Oberlicht im Bogen, Speergitter, Brüstung vor dem Dach
#   london_stuck    weiße Stuckzeilen (Kensington, Belgravia, Brighton): Säulenvorbau, durchlaufender Eisenbalkon, verputzte Kamine
#   london_rot      viktorianische Reihenhäuser aus rotem Ziegel: Erker über zwei Geschosse, Schieferdach, Kamine auf der Brandwand
#   london_gelb     Londoner Vorstadt aus gelbem Ziegel: Erker nur unten, rote Bögen und Bänder, Konsolgesims, Brüstung statt Traufe
#   london_laden    Geschäftsstraße: Ladenfronten mit neun Namen, vier Wirtshäuser
#   london_schott   schottische Mietshäuser aus Sandstein: Steinrahmen, steinerne Erker, Treppengiebel
#   Satz b (london_west_*.webp)
#   london_irland   gestrichene Putzhäuser irischer Kleinstädte: farbige Rahmen und Eckquader, geschnitzte und verputzte Ladenfronten mit irischen Namen
#   london_dorf     Dorf aus Kalkstein (Cotswolds): Steinpfosten- und Holzfenster, Steingauben, Vordach, Kletterrose, niedrige Vorgartenmauer
# Aufruf: blender -b --factory-startup -P london.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
# LONDON_NUR=a oder b: nur dieser Teilsatz. RAMPE_PROBE=1: rohe Teile ohne Backen rendern, 2: nur Flächen und Dreiecke drucken, RAMPE_NUR=name,name/name: nur diese Teile.
# RAMPE_REGELN=1: nur Regelsätze neu schreiben. LONDON_VORBILD=1: Schilder und Auslagen neu rendern
import bpy, bmesh, json, math, os, random, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen, lade, schreibe, halb, von_srgb, nach_srgb
import laeden
from laeden import *

a = argumente()
PROBE = os.environ.get('RAMPE_PROBE')
REGELN = bool(os.environ.get('RAMPE_REGELN'))   # nur die Regelsätze der Spielarten neu schreiben (Teile und Bilder bleiben, wie sie zuletzt gebacken wurden)
SATZ = os.environ.get('LONDON_SATZ')
if not SATZ:   # jeder Teilsatz läuft in einem eigenen Blender: so bleibt jeder Aufbau sauber
    for s in (os.environ.get('LONDON_NUR') or 'a,b').split(','):
        r = subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', os.path.abspath(__file__), '--', *a], env={**os.environ, 'LONDON_SATZ': s})
        if r.returncode:
            sys.exit(r.returncode)
    sys.exit(0)
A = SATZ == 'a'
NAME = 'london' if A else 'london_west'
ATT = .95                      # Brüstung über der Wandkrone: Gesims und Abdeckstein sind dafür gebaut
ZG = 1.0                       # so weit vor der Wand steht das Gitter am Lichtgraben
BILDER = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'london_vorbild')
laeden.SCHRIFT = os.path.join(a[0], 'schrift')
zz = random.Random(7)

# ---------- Läden: alle Namen sind erfunden oder nennen nur das Handwerk ----------
FELL, CINZ, RYE, UNZ = 'IMFeENsc28P.ttf', 'PlayfairDisplaySC-Bold.ttf', 'Rye-Regular.ttf', 'UncialAntiqua-Regular.ttf'
SCHWARZ, CREME, GRUEN, ROT, BLAU, GOLD, ELFEN = (.018, .018, .020), (.72, .67, .55), (.025, .085, .050), (.21, .020, .022), (.022, .050, .13), (.80, .56, .17), (.80, .74, .60)
# Schlüssel: Wort, Schrift, Grund, Schriftfarbe, Schattenfarbe
SCHILDER = {
    'baecker': ('BAKERY', FELL, SCHWARZ, GOLD, (.30, .05, .03)), 'buch': ('BOOKSHOP', CINZ, CREME, (.20, .03, .03), (.52, .46, .34)), 'apotheke': ('CHEMIST', CINZ, BLAU, GOLD, (.01, .01, .02)),
    'blumen': ('FLORIST', FELL, (.42, .52, .42), (.95, .92, .82), (.16, .24, .17)), 'obst': ('GREENGROCER', FELL, GRUEN, ELFEN, (.01, .03, .02)), 'schneider': ('TAILOR', CINZ, SCHWARZ, ELFEN, (.12, .12, .12)),
    'fisch': ('FISH & CHIPS', RYE, BLAU, (.90, .88, .80), (.30, .03, .03)), 'wein': ('WINES & SPIRITS', FELL, ROT, GOLD, (.05, .01, .01)),
    'pub_reiher': ('THE TIN HERON', RYE, GRUEN, GOLD, (.01, .03, .02)), 'pub_laterne': ('LARK & LANTERN', FELL, SCHWARZ, GOLD, (.30, .05, .03)), 'pub_anker': ('THE MOSSY ANCHOR', FELL, BLAU, GOLD, (.01, .01, .02)), 'pub_distel': ('THIMBLE & THISTLE', RYE, ROT, GOLD, (.05, .01, .01)),
} if A else {
    'baecker': ('Bácús an Droichid', UNZ, (.70, .60, .34), (.20, .03, .03), (.40, .32, .16)), 'buch': ('Siopa Leabhar', UNZ, GRUEN, GOLD, (.01, .03, .02)), 'strick': ('Siopa na Trá', UNZ, (.03, .16, .24), (.92, .88, .74), (.01, .05, .08)),
    'apotheke': ('CÓGASLANN', CINZ, (.03, .13, .09), (.92, .88, .74), (.01, .04, .03)), 'obst': ('T. Ó DUBHAGÁIN', CINZ, (.16, .02, .02), GOLD, (.04, .01, .01)), 'kram': ('M. BREASLÁIN', FELL, SCHWARZ, GOLD, (.30, .05, .03)),
    'pub_tadhg': ('Tigh Thaidhg Rua', UNZ, SCHWARZ, GOLD, (.32, .04, .03)), 'pub_puca': ('An Púca Ciúin', UNZ, GRUEN, GOLD, (.01, .03, .02)), 'pub_curach': ('TEACH TÁBHAIRNE', CINZ, (.20, .02, .02), GOLD, (.05, .01, .01)),
}
# Ladenteil: Front, Auslage, Gewicht
LAEDEN = {'baecker': ('a', 'brot', 1), 'buch': ('c', 'buch', 1), 'apotheke': ('b', 'apotheke', 1), 'blumen': ('b', 'blumen', 1), 'obst': ('a', 'obst', 1), 'schneider': ('c', 'mode', 1), 'fisch': ('b', 'imbiss', .8), 'wein': ('a', 'flaschen', .8),
          'pub_reiher': ('pub', None, .5), 'pub_laterne': ('pub', None, .5), 'pub_anker': ('pub', None, .5), 'pub_distel': ('pub', None, .5)} if A else \
         {'baecker': ('holz', 'brot', 1), 'buch': ('putz', 'buch', 1), 'strick': ('putz', 'strick', 1), 'apotheke': ('holz', 'apotheke', .9), 'obst': ('putz', 'obst', 1), 'kram': ('holz', 'strick', .9),
          'pub_tadhg': ('pub', None, .9), 'pub_puca': ('pub', None, .9), 'pub_curach': ('pub', None, .8)}
AUSLAGEN = sorted({x[1] for x in LAEDEN.values() if x[1]}) + ['stube']
SB, SHO = 2.46, .41            # Schildfläche in Metern (6:1)


# ---------- Vorbilder: Schriftbogen, Auslagen, Wirtshauszeichen und Laub werden hier gestellt und fotografiert ----------
def zeichen(art, b):
    """Gemaltes Bild auf dem Wirtshausschild, 1 x 1.24"""
    g, h = GOLD, (.62, .64, .66)
    if art == 'pub_reiher':
        b.vieleck([(-.10, .34), (.06, .30), (.22, .40), (.30, .56), (.14, .60), (.02, .66), (-.04, .78), (-.02, .92), (-.08, 1.02), (-.20, 1.03), (-.44, .93), (-.20, .96), (-.12, .92), (-.13, .78), (-.16, .62), (-.18, .46)], 0, h)
        for x in (-.02, .06):
            b.kasten(x, .10, -.01, x + .022, .34, 0, g)
        for y in (.10, .16):
            b.vieleck([(-.38, y), (.38, y), (.38, y + .02), (-.38, y + .02)], .01, (.25, .42, .50))
    elif art == 'pub_laterne':
        b.vieleck([(-.17, .36), (.17, .36), (.24, .84), (-.24, .84)], 0, (.95, .74, .30)); b.vieleck([(-.30, .84), (.30, .84), (.10, 1.02), (-.10, 1.02)], .01, g); b.vieleck([(-.21, .28), (.21, .28), (.21, .36), (-.21, .36)], .01, g); b.kasten(-.012, .36, .01, .012, .84, .02, g); b.kugel(0, 1.07, 0, .05, .05, .02, g)
        b.vieleck([(-.02, .46), (.10, .52), (.13, .62), (.05, .70), (-.05, .74), (-.14, .70), (-.06, .68), (-.08, .56)], .02, (.16, .09, .04))
    elif art == 'pub_anker':
        b.kasten(-.035, .28, 0, .035, .94, .01, g); b.kasten(-.20, .78, 0, .20, .84, .01, g)
        for i in range(24):
            w = R(200 + i * 140 / 23); b.kugel(.32 * math.cos(w), .60 + .34 * math.sin(w), 0, .035, .035, .01, g)
        for s in (-1, 1):
            b.vieleck([(s * .40, .62), (s * .22, .46), (s * .36, .40)][::-s], .01, g)
        for i in range(16):
            w = i * math.pi / 8; b.kugel(.075 * math.cos(w), 1.0 + .075 * math.sin(w), 0, .02, .02, .01, g)
        for i in range(26):
            b.kugel(-.03 + zz.uniform(-.05, .05), zz.uniform(.3, .75), .01, .03, .02, .01, (.12, .30, .08))
    else:
        b.kugel(0, .62, 0, .15, .16, .05, (.16, .34, .14)); b.vieleck([(-.14, .70), (.14, .70), (.22, 1.0), (.10, .92), (.05, 1.04), (0, .93), (-.05, 1.04), (-.10, .92), (-.22, 1.0)], .01, (.48, .16, .50)); b.kasten(-.015, .16, -.01, .015, .50, 0, (.16, .34, .14))
        for s in (-1, 1):
            b.vieleck([(0, .24), (s * .30, .46), (s * .22, .34), (s * .34, .30), (s * .16, .24)][::s], .0, (.16, .34, .14))
    for x0, y0, x1, y1 in ((-.47, .03, .47, .06), (-.47, 1.18, .47, 1.21), (-.47, .03, -.44, 1.21), (.44, .03, .47, 1.21)):
        b.kasten(x0, y0, .01, x1, y1, .02, g)


def vorbilder():
    os.makedirs(BILDER, exist_ok=True); neu, probe_ = os.environ.get('LONDON_VORBILD'), []
    ziel = lambda n: os.path.join(BILDER, '%s_%s.png' % (SATZ, n))
    fehlt = lambda n: neu or not os.path.exists(ziel(n))
    if fehlt('schrift'):
        b = Buehne(); n = len(SCHILDER)
        for i, (wort, schrift, *_) in enumerate(SCHILDER.values()):
            b.text(wort, 0, i + .5, 0, 5.3, .60, (1, 1, 1), schrift, licht=1., sperren=1.12)
        b.bild(ziel('schrift'), 6, n, 220, welt=0., proben=16)
    for s in AUSLAGEN:
        if fehlt(s):
            b = Buehne(); auslage(s, b); b.bild(ziel(s), AW, AH, 420, tiefe=3.2, welt=.30)
    for s in SCHILDER:
        if s.startswith('pub') and A and fehlt(s):
            b = Buehne(); zeichen(s, b); b.kasten(-.6, -.1, -.1, .6, 1.4, -.08, tuple(c * 1.6 + .01 for c in SCHILDER[s][2]), streu=0); b.bild(ziel(s), 1., 1.24, 400, welt=1.)
    if A and fehlt('plakette'):   # Schrift der blauen Gedenktafel, erfundener Name
        b = Buehne()
        for wort, y, breit, hoch in (('1841-1907', .80, .46, .085), ('MARTHA', .655, .60, .115), ('QUILLWELL', .515, .80, .115), ('Lampmaker', .365, .70, .125), ('lived here', .225, .56, .115)):
            b.text(wort, 0, y, 0, breit, hoch, (1, 1, 1), CINZ, licht=1., sperren=1.04)
        b.bild(ziel('plakette'), 1., 1., 420, welt=0., proben=16)



if not REGELN and PROBE != '2':
    vorbilder()
K = Bausatz(NAME, a[0], a[1], flach=1408 if A else 1280); fluchten(K)
K.quellen['Schriften'] = {'id': 'IM Fell English SC, Playfair Display SC, Rye, Uncial Antiqua', 'quelle': 'https://github.com/google/fonts', 'lizenz': 'SIL Open Font License 1.1 (nur gerenderte Wörter in den Bildern)'}
vorbild = lambda n: os.path.join(BILDER, '%s_%s.png' % (SATZ, n))

# ---------- Materialien ----------
RUSS = (.075, .068, .06)   # Stadtruß statt Erde: sitzt in allen Ritzen und unter allen Simsen

K.foto('stuck', 'Plaster001', 2.0, tint='wand', hell=.86, schmutz=.45, var=.06, streifen=.3, relief=.15, kante=.006, dreck=RUSS, dichte=.47)                      # gestrichener Stuck: nimmt die Hausfarbe an
K.foto('stein', 'Concrete034', 2.0, hell=.64, farbe=(1., .97, .91), schmutz=.6, var=.13, streifen=.4, relief=.4, kante=.007, rau_fest=.78, patina=.3, dreck=RUSS, dichte=.55)   # Portlandstein: Bänke, Stufen, Abdecksteine
K.foto('stock', 'yellow_brick', 2.0, tint='wand', farbe=(1.62, 1.65, 1.30), schmutz=.7, var=.12, streifen=.45, relief=1.1, kante=.005, dreck=RUSS, dichte=.42)                             # Ziegel der Kamine: dieselben Fotos wie die Wand, dazu die Farbe des Hauses
K.foto('rotz', 'Bricks101', 2.0, tint='wand', farbe=(.68, .47, .45), schmutz=.75, var=.12, streifen=.45, relief=1.1, kante=.005, dreck=RUSS, dichte=.42)
if A:
    K.foto('rotband', 'Bricks101', 2.0, farbe=(.68, .47, .45), schmutz=.6, var=.1, streifen=.4, relief=1.1, kante=.005, dreck=RUSS, dichte=.7)                  # rotes Band im gelben Ziegel
K.foto('steinw', 'sandstone_blocks_08', 1.5, tint='wand', hell=.80, schmutz=.55, var=.1, streifen=.3, relief=.7, kante=.008, dreck=RUSS, dichte=.47 if A else .60)   # behauener Stein in der Farbe des Hauses
K.foto('schiefer', 'grey_roof_tiles_02', 1.5, farbe=(.62, .64, .70), schmutz=.4, var=.1, streifen=.15, relief=1.2, kante=0, dichte=.35)
if not A:
    K.foto('erde', 'brown_mud_03', 1.6, hell=.13, schmutz=.3, var=.2, relief=1., dichte=.4)
    K.foto('steindach', 'roof_slates_02', 3.0, farbe=(1.08, 1.06, 1.02), schmutz=.5, var=.12, streifen=.15, moos=0, relief=1.2, kante=0, dichte=.5)
    K.foto('mauer', 'castle_wall_slates', 1.7, tint='wand', hell=.72, schmutz=.5, var=.1, streifen=.2, relief=1.1, kante=.008, dreck=RUSS, dichte=.95)          # Gartenmauer aus demselben Bruchstein wie die grauen Häuser, fein gebacken: man geht dicht daran vorbei
    K.foto('balken', 'rough_wood', 1.2, hell=.17, farbe=(1., .82, .62), schmutz=.5, var=.12, relief=.8, kante=.006, dichte=.85)                                 # Pfosten und Streben des Vordachs aus Eiche
    def liegend(name, tint, dichte, neu=K._neu):
        """Dasselbe Foto um ein Viertel gedreht: bei Stürzen und Pfetten läuft die Maserung längs des Balkens, nicht quer dazu"""
        k = neu(name, tint, dichte); s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal'])
        quer = k.math('GREATER_THAN', k.math('ABSOLUTE', s.outputs[0]), .5); nicht = k.math('SUBTRACT', 1., quer); k.ort = k.vek(k.y, k.plus(k.mal(quer, k.y), k.mal(nicht, k.z)), k.plus(k.mal(quer, k.z), k.mal(nicht, k.x))); return k
    K._neu = liegend; K.foto('balkenq', 'rough_wood', 1.2, hell=.17, farbe=(1., .82, .62), schmutz=.5, var=.12, relief=.8, kante=.006, dichte=.85); del K._neu   # Sturz, Pfette, Ortgang


def glasur(name, ton_, fuge_, tint=None, bw=.225, bh=.075, borte=None):
    """Glasierte Riemchen im Verband, jede Kachel etwas anders. borte: (y0, y1, Farbe) legt einen andersfarbigen Streifen hinein"""
    k = K._neu(name, tint, .7)
    reihe = k.math('FLOOR', k.math('DIVIDE', k.y, bh))
    laengs = k.plus(k.x, k.z)
    xs = k.plus(k.math('DIVIDE', laengs, bw), k.mal(k.math('MODULO', reihe, 2.), .5))
    fx, fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', xs), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, bh)), .5))
    fuge = k.math('MAXIMUM', k.spanne(fx, .478, .488, 0, 1), k.spanne(fy, .435, .46, 0, 1))
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', xs), reihe, 0.))
    f = k.mix(w.outputs['Value'], tuple(c * .8 for c in ton_), tuple(c * 1.15 for c in ton_))
    if borte:
        f = k.mix(k.mal(k.spanne(k.y, borte[0], borte[0] + .002), k.spanne(k.y, borte[1], borte[1] - .002)), f, borte[2])
    c, r, nrm = K._altern(k, k.mix(fuge, f, fuge_), k.spanne(fuge, 0, 1, .14, .8), .35, .05, .2, 0, RUSS, 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), .5, .003, nrm))


glasur('fliese', (.60, .60, .60), (.34, .33, .31), 'akzent')
if A:
    glasur('riemchen', (.030, .072, .052), (.30, .28, .24), None, .15, .075, borte=(1.125, 1.2, (.62, .56, .40)))   # Kacheln im Hauseingang: flaschengrün mit cremefarbener Borte


def mosaik(name):
    """Viktorianischer Boden im Hauseingang: schwarze und cremeweiße Platten über Eck, rote Rauten"""
    k = K._neu(name, None, .9); g = .105
    p, q = k.math('DIVIDE', k.plus(k.x, k.z), g), k.math('DIVIDE', k.math('SUBTRACT', k.x, k.z), g)
    s = k.math('MODULO', k.math('ABSOLUTE', k.plus(k.math('FLOOR', p), k.math('FLOOR', q))), 2.)
    fu = k.spanne(k.math('MAXIMUM', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', p), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5))), .46, .48)
    r2 = k.spanne(k.math('MAXIMUM', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', p), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5))), .17, .19, 1, 0)
    c = k.mix(fu, k.mix(k.mal(r2, s), k.mix(s, (.035, .035, .037), (.56, .50, .38)), (.30, .07, .045)), (.25, .23, .2))
    c, r, nrm = K._altern(k, c, .35, .5, .08, 0, 0, RUSS, 0, 0, None); k.fertig(c, r, nrm)


if A:
    mosaik('mosaik')


def anstrich(name, tint, hell, rau, schmutz, dichte):
    """Gepflegter Lack auf Holz: glatt und fast einfarbig, vom Foto bleibt nur ein Hauch Maserung. Türen und Läden einer Hauptstraße werden alle paar Jahre gestrichen"""
    k = K._neu(name, tint, dichte); t = 'PaintedWood009C'; m = K._mittel(t); foto = k.bild(K._tex(t, 'color'), 1.1)
    c, r, nrm = K._altern(k, k.mix(.16, (hell, hell, hell * .985), k.farbmal(foto, tuple(float(hell / max(x, .02)) for x in m))), rau, schmutz, .04, .08, 0, RUSS, .003, 0, None)
    k.fertig(c, r, k.relief(k.grau(foto), .25, .002, nrm))


anstrich('weiss', None, .72, .45, .35, .66)     # weiß gestrichene Fensterrahmen
anstrich('lack', 'akzent', .74, .30, .28, .62)


def schieferdach():
    """Schiefer auf einer schrägen Fläche, die nach vorn fällt: die Reihen laufen waagerecht (die Kastenprojektion der übrigen Dächer legt sie hier quer)"""
    k = K._neu('schieferv', None, .35)
    def bild(p, daten=False):
        t = k.n('ShaderNodeTexImage', extension='REPEAT'); t.image = bpy.data.images.load(p, check_existing=True)
        if daten:
            t.image.colorspace_settings.name = 'Non-Color'
        k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(k.x, 7.5), 1.5), k.math('DIVIDE', k.mal(k.y, 1.57), 1.5), 0.)); return t.outputs[0]
    tx = 'grey_roof_tiles_02'; c, r, nrm = K._altern(k, k.farbmal(bild(K._tex(tx, 'color')), (.62, .64, .70)), .8, .4, .1, .15, 0, (.10, .085, .07), 0, 0, None); k.fertig(c, r, k.relief(k.grau(bild(K._tex(tx, 'color'))), .6, .012, nrm))


if A:
    schieferdach()
if not A:
    K.lack('bretter', 'PaintedWood009C', 1.1, hell=.62, bretter=.15, schmutz=.6, abrieb=.5, dichte=.85)
    K.foto('putzfarbe', 'Plaster001', 2.0, tint='akzent', hell=.80, schmutz=.4, var=.06, streifen=.25, relief=.35, kante=.006, dreck=RUSS, dichte=.72)              # gestrichener Putz in der zweiten Hausfarbe: Rahmen, Ecken, Sockel
K.glas('glas', vorhang=0.)
K.eisen('eisen', rost=.10)
K.farbton('blei', (.25, .27, .29), rau=.6, schmutz=.4, var=.15, dichte=.3)                  # Bleiblech auf Erkern und Gauben
K.farbton('ton', (.34, .155, .09), rau=.9, schmutz=.85, var=.25, dichte=.5)                  # Kamintöpfe aus Ton, oben schwarz vom Rauch
K.farbton('messing', (.55, .38, .12), rau=.32, schmutz=.35, var=.08, dichte=.7)
K.farbton('dunkel', (.012, .011, .010), rau=.9, schmutz=0, var=0, dichte=.15)
K.farbton('plastik', (.60, .60, .58), rau=.5, schmutz=.6, var=.1, dichte=.5)                 # Schüssel, Alarmkasten
K.farbton('topf', (.10, .11, .10), rau=.7, schmutz=.5, var=.2, dichte=.5)                    # Blumenkasten


def stoff(name):
    """Markise: gestreift in der Farbe des Ladens"""
    k = K._neu(name, 'akzent', .55); s = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 5.), .25)), .5)), .245, .255)
    c, r, nrm = K._altern(k, k.mix(s, (.86, .86, .86), (.55, .55, .55)), .92, .5, .12, .2, 0, RUSS, 0, 0, None); k.fertig(c, r, nrm)


def tuerlack(name, felder, y0=0., hell=.66, glasfeld=None):
    """Glänzend lackiertes Türblatt mit erhabenen Feldern: die Felder sind gerechnet, das Blatt bleibt eine Fläche. y0: Schwelle; felder relativ dazu"""
    k = K._neu(name, 'akzent', .95)
    c = k.mix(.16, (hell, hell, hell), k.farbmal(k.bild(K._tex('PaintedWood009C', 'color'), 1.1), tuple(float(hell / max(x, .02)) for x in K._mittel('PaintedWood009C'))))   # nur ein Hauch Maserung unter dem Lack
    hoch = rille = None
    for xa, ya, xb, yb in felder:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (xa + xb) / 2)), (xb - xa) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, y0 + (ya + yb) / 2)), (yb - ya) / 2))
        f, r = k.spanne(d, -.045, -.012, 1., 0.), k.spanne(k.math('ABSOLUTE', k.plus(d, .005)), .0, .011, 1., 0.)
        hoch, rille = (f, r) if hoch is None else (k.math('MAXIMUM', hoch, f), k.math('MAXIMUM', rille, r))
    c = k.farbmal(c, k.vek(*[k.spanne(rille, 0, 1, 1., .42)] * 3))
    c, r, nrm = K._altern(k, c, .3, .4, .06, .12, 0, RUSS, .003, .2, (.30, .22, .15))
    k.fertig(c, r, k.relief(k.plus(k.mal(hoch, .010), k.mal(rille, -.006)), 1., 1., nrm))
    return name


def bogenziegel(name, H, farbe, hell_=1.4):
    """Gefächerter Sturz aus geschliffenen Ziegeln: feine helle Fugen, die von einem Punkt unter dem Fenster ausstrahlen"""
    k = K._neu(name, None, 1.)
    u = k.math('DIVIDE', k.x, k.plus(.072, k.mal(k.math('SUBTRACT', k.y, H), .085)))
    fuge = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', u), .5)), .43, .49, 0, 1)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); k.setze(w.inputs['W'], k.math('FLOOR', u))
    c = k.mix(fuge, k.mix(w.outputs['Value'], farbe, tuple(x * hell_ for x in farbe)), (.46, .42, .36))
    c, r, nrm = K._altern(k, c, .85, .6, .1, .3, 0, RUSS, 0, 0, None)
    k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), .5, .003, nrm))
    return name


def schild(name, zeile, n, grund, schrift, schatten):
    """Gemaltes Schild: Schrift mit Schlagschatten und feiner Zierlinie; das Teil liegt mit seiner Mitte unten im Ursprung"""
    k = K._neu(name, None, 1.35)
    u, v = k.math('DIVIDE', k.plus(k.x, SB / 2), SB), k.math('DIVIDE', k.y, SHO)
    def wort(du, dv):
        t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(vorbild('schrift'), check_existing=True)
        k.setze(t.inputs[0], k.vek(k.plus(u, du), k.math('DIVIDE', k.plus(k.plus(v, dv), zeile), n), 0.))
        return k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(k.plus(v, dv), .02, .05), k.spanne(k.plus(v, dv), .98, .95)))
    s1, s2 = wort(0, 0), k.math('MAXIMUM', wort(-.0022, .013), wort(-.0045, .027))
    dx, dy = k.math('SUBTRACT', SB / 2, k.math('ABSOLUTE', k.x)), k.math('SUBTRACT', SHO / 2, k.math('ABSOLUTE', k.math('SUBTRACT', k.y, SHO / 2)))
    d = k.math('MINIMUM', dx, dy); linie = k.mal(k.spanne(d, .022, .024), k.spanne(d, .031, .029))
    c = k.mix(k.math('MAXIMUM', s1, k.mal(linie, .8)), k.mix(s2, grund, schatten), schrift)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(2.2, 3, versatz=4.2), .2, .8, .82, 1.06)] * 3))
    c, r, nrm = K._altern(k, c, .42, .4, .06, .2, 0, RUSS, .003, 0, None)
    k.fertig(c, r, k.relief(s1, .8, .006, nrm))


def bildflaeche(name, datei, w, h, y0=0., hell=.62, glas=.5, dichte=1.2, seite=False):
    """Ein gestelltes Bild auf einer Fläche, Mitte unten im Ursprung. seite: quer zur Wand, von beiden Seiten richtig herum"""
    k = K._neu(name, None, dichte)
    if seite:
        s = k.n('ShaderNodeSeparateXYZ'); k.setze(s.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Normal']); re = k.math('GREATER_THAN', s.outputs[0], 0.)
        u = k.math('DIVIDE', k.math('SUBTRACT', k.z, seite), w); u = k.plus(k.mal(re, k.math('SUBTRACT', 1., u)), k.mal(k.math('SUBTRACT', 1., re), u))
    else:
        u = k.math('DIVIDE', k.plus(k.x, w / 2), w)
    t = k.n('ShaderNodeTexImage', extension='EXTEND'); t.image = bpy.data.images.load(vorbild(datei), check_existing=True); k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), 0.))
    k.fertig(k.farbmal(t.outputs[0], (hell, hell, hell)), .06 if glas else .5, None, glas=glas)


def sonderglas(name, art, y0=0.):
    """blei: Bleiverglasung in Rauten (Dorf); bunt: klares Glas mit wenigen gedämpften Farben in Bleiruten; aetz: geätztes milchiges Glas im Pub"""
    k = K._neu(name, None, .9)
    if art == 'aetz':
        d = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.y), .085)), .5)); e = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.math('SUBTRACT', k.x, k.y), .085)), .5))
        return k.fertig(k.mix(k.mal(k.spanne(d, .30, .36), k.spanne(e, .30, .36)), (.17, .18, .16), (.05, .045, .035)), .25, None, glas=.8)
    if art == 'bunt':
        fx, fy = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.x, .13)), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .19)), .5))
        raute = k.plus(fx, fy); linie = k.math('MAXIMUM', k.spanne(k.math('MAXIMUM', fx, fy), .455, .475), k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', raute, .27)), .035, .022))
        c = k.mix(k.spanne(raute, .26, .28, 1, 0), k.mix(k.spanne(raute, .74, .76), (.085, .10, .09), (.025, .10, .055)), (.20, .035, .025))
        return k.fertig(k.mix(linie, c, (.05, .05, .05)), k.spanne(linie, 0, 1, .1, .6), None, glas=k.math('SUBTRACT', 1., linie))
    ra = .105
    p, q = k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, k.mal(k.y, .62)), ra)), .5)), k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.math('SUBTRACT', k.x, k.mal(k.y, .62)), ra)), .5))
    linie = k.spanne(k.math('MAXIMUM', p, q), .43, .47, 0, 1)
    c = k.mix(linie, k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), (.035, .045, .05), (.07, .085, .09)), (.13, .13, .135))
    k.fertig(c, k.spanne(linie, 0, 1, .07, .6), k.relief(linie, .5, .004), glas=k.math('SUBTRACT', 1., linie))


def laub(name, datei, hell=.55):
    k = K._neu(name, None, .85); c = k.farbmal(k.bild(vorbild(datei), .6), (hell, hell, hell)); k.fertig(c, .75, k.relief(k.grau(c), .7, .02))


def plakette(name):
    """Blaue Gedenktafel: runde Scheibe mit weißem Rand und lesbarer Schrift"""
    k = K._neu(name, None, 4.); t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(vorbild('plakette'), check_existing=True); k.setze(t.inputs[0], k.vek(k.plus(k.math('DIVIDE', k.x, .40), .5), k.plus(k.math('DIVIDE', k.y, .40), .5), 0.)); wort = k.grau(t.outputs[0])
    r = k.math('SQRT', k.plus(k.mal(k.x, k.x), k.mal(k.y, k.y)))
    ring = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', r, .218)), .004, .008, 1, 0)
    k.fertig(k.mix(k.math('MAXIMUM', ring, wort), (.02, .09, .34), (.78, .78, .74)), .35, None)


TW, TH = .94, 2.10   # Türblatt, bei allen Haustüren gleich
SECHS = [(-.40, .14, -.04, .62), (.04, .14, .40, .62), (-.40, .76, -.04, 1.44), (.04, .76, .40, 1.44), (-.40, 1.58, -.04, 1.98), (.04, 1.58, .40, 1.98)]
VIER = [(-.38, .16, -.05, .78), (.05, .16, .38, .78), (-.38, 1.0, -.05, 1.96), (.05, 1.0, .38, 1.96)]
ZWEI = [(-.36, .16, .36, .70), (-.36, .92, -.04, 1.96), (.04, .92, .36, 1.96)]
FUENF = [(-.38, .14, .38, .44), (-.38, .56, -.05, 1.12), (.05, .56, .38, 1.12), (-.38, 1.26, -.05, 1.96), (.05, 1.26, .38, 1.96)]
stoff('markise'); sonderglas('aetzglas', 'aetz')
for i, (s, (w_, f_, gr_, sf_, st_)) in enumerate(SCHILDER.items()):
    schild('s_' + s, i, len(SCHILDER), gr_, sf_, st_)
for s in AUSLAGEN:
    bildflaeche('a_' + s, s, AW, AH, hell=.50)
if A:
    for H_ in (1.2, 1.78, 2.25):
        bogenziegel('bogenz%d' % round(H_ * 100), H_, (.335, .21, .086))
    bogenziegel('bogenr130', 1.30, (.235, .08, .048)); bogenziegel('bogenr162', 1.62, (.235, .08, .048)); bogenziegel('bogenr190', 1.90, (.235, .08, .048))
    sonderglas('buntglas', 'bunt'); plakette('plakette')
    for s in SCHILDER:
        if s.startswith('pub'):
            bildflaeche('z_' + s, s, .62, .77, y0=2.18, hell=.62, glas=0., dichte=1.1, seite=.26)
else:
    sonderglas('bleiglas', 'blei')

def bank(b, w, y=0., aus=.06, ueber=.06, dick=.085, mat='stein'):
    """Schmale Fensterbank aus Stein mit Tropfkante"""
    b.profil([(0, y - dick), (aus - .015, y - dick), (aus, y - dick + .015), (aus, y - .008), (0, y + .012)], -w / 2 - ueber, w / 2 + ueber, mat, enden=True)


def zu(b, loch, z, unten=None):
    """Dunkle Rückwand hinter einer ganzen Öffnung"""
    b.scheibe(loch, z, 'dunkel')


def sash(b, x0, x1, y0, y1, z, nx=3, no=2, nu=2, f=I, teil=.5, auf=0., glas='glas', fu=.034, st=.045, sp=.022, mat='weiss'):
    """Schiebefenster aus vollen Hölzern: Blendrahmen, dahinter der obere Flügel, dahinter der untere, zuletzt eine dunkle Rückwand über die ganze Öffnung. Die Wangen des Blendrahmens
    reichen bis zur Rückwand: von keiner Seite sieht man an den Flügeln vorbei. nx Scheiben nebeneinander, no und nu Reihen oben und unten; z: Ebene des Futters; teil: Lage der Mitte; auf: unterer Flügel so weit hochgeschoben"""
    zo, zu_, zh, gl, mr, ur = z - .014, z - .056, z - .105, .018, .021, .07
    ring(b, x0, y0, x1, y1, fu, fu, fu, fu, z, zh, mat, f)
    xa, xb, ya, yb = x0 + fu, x1 - fu, y0 + fu, y1 - fu
    RE(b, xa, ya, xb, yb, zh, 'dunkel', f)
    ym = ya + (yb - ya) * teil; g0, g1 = xa + st, xb - st
    ring(b, xa, ym - mr, xb, yb, st, st, 2 * mr, st, zo, zo - gl, mat, f); RE(b, g0, ym + mr, g1, yb - st, zo - gl, glas, f)
    b.viereck(f(xa, ym - mr, zh), f(xb, ym - mr, zh), f(xb, ym - mr, zo), f(xa, ym - mr, zo), mat)
    u0, u1 = ya + auf, ym - mr
    ring(b, xa, u0, xb, u1, st, st, ur, 0, zu_, zu_ - gl, mat, f); RE(b, g0, u0 + ur, g1, u1, zu_ - gl, glas, f)
    if auf:
        b.viereck(f(xa, u0, zu_ - gl), f(xb, u0, zu_ - gl), f(xb, u0, zu_), f(xa, u0, zu_), mat)
    for i in range(1, nx):
        x = g0 + (g1 - g0) * i / nx
        leiste(b, x - sp / 2, ym + mr, x + sp / 2, yb - st, zo - .004, zo - gl, mat, f); leiste(b, x - sp / 2, u0 + ur, x + sp / 2, u1, zu_ - .004, zu_ - gl, mat, f)
    for j in range(1, no):
        y = ym + mr + (yb - st - ym - mr) * j / no; leiste(b, g0, y - sp / 2, g1, y + sp / 2, zo - .006, zo - gl, mat, f)
    for j in range(1, nu):
        y = u0 + ur + (ym + mr - ya - ur) * j / nu
        if y < u1 - .03:
            leiste(b, g0, y - sp / 2, g1, y + sp / 2, zu_ - .006, zu_ - gl, mat, f)


def fluegel(b, x0, x1, y0, y1, z, n=2, ny=2, glas='glas', mat='weiss', fu=.04, st=.05, sp=.022):
    """Drehflügel nebeneinander mit Sprossen, geschlossen wie sash"""
    zh = z - .085; ring(b, x0, y0, x1, y1, fu, fu, fu, fu, z, zh, mat); xa, xb, ya, yb = x0 + fu, x1 - fu, y0 + fu, y1 - fu; RE(b, xa, ya, xb, yb, zh, 'dunkel')
    for i in range(n):
        u, v = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; ring(b, u, ya, v, yb, st, st, st, st, z - .012, z - .032, mat); RE(b, u + st, ya + st, v - st, yb - st, z - .032, glas)
        for j in range(1, ny):
            y = ya + st + (yb - ya - 2 * st) * j / ny; leiste(b, u + st, y - sp / 2, v - st, y + sp / 2, z - .016, z - .032, mat)


T_G = .11   # Fenster sitzen 11 cm hinter der Wandflucht, die Laibung ist weiß gestrichen


def laibung(b, L, tiefe=T_G, mat='stuck', aus=.016):
    b.zug([(aus, .006), (0, .006), (0, -tiefe)], L, mat)


def schlussstein(b, x, y0, y1, w=.07, z=.07, mat='stuck'):
    b.flaeche([(x - w * .7, y0, z), (x + w * .7, y0, z), (x + w, y1, z), (x - w, y1, z)], mat)
    b.viereck((x - w * .7, y0, 0), (x - w * .7, y0, z), (x - w, y1, z), (x - w, y1, 0), mat)
    b.viereck((x + w * .7, y0, z), (x + w * .7, y0, 0), (x + w, y1, 0), (x + w, y1, z), mat)
    b.viereck((x - w, y1, z), (x + w, y1, z), (x + w, y1, 0), (x - w, y1, 0), mat)
    b.viereck((x - w * .7, y0, 0), (x + w * .7, y0, 0), (x + w * .7, y0, z), (x - w * .7, y0, z), mat)


# ---------- Obergeschoss ----------
WG, WS, WT, HT, WV, WR = 1.08, 1.10, 1.16, 2.30, 1.02, 1.05
rechteck = lambda w, h: bogen('gerade', -w / 2, w / 2, 0, h)


def georg(b, W, H, nx, no, nu, sturz=None, mitbank=True, **kw):
    """Georgianisches Fenster in der Ziegelwand: weiße Laibung, Schiebefenster, Steinbank, gefächerter Ziegelsturz"""
    L = rechteck(W, H); laibung(b, L); sash(b, -W / 2, W / 2, 0, H, -T_G, nx, no, nu, **kw)
    if mitbank:
        bank(b, W)
    if sturz:
        b.viereck((-W / 2 - .016, H + .016, .009), (W / 2 + .016, H + .016, .009), (W / 2 + .16, H + .27, .009), (-W / 2 - .16, H + .27, .009), sturz)   # beginnt über dem Futter: lägen beide aufeinander, flackerten sie
    b.meta['loch'] = L


def stuckfenster(b, W, H, verdachung=True, mat='stuck', **kw):
    """Fenster mit gezogenem Stuckrahmen, auf Wunsch mit gerader Verdachung auf zwei Konsolen"""
    L = rechteck(W, H); b.zug([(.15, 0), (.15, .035), (.0, .035), (0, -.12)], L, mat); sash(b, -W / 2, W / 2, 0, H, -.12, **kw)
    bank(b, W + .3, aus=.09, ueber=.04, dick=.10, mat=mat)
    if verdachung:
        b.profil([(0, H + .22), (.05, H + .22), (.14, H + .29), (.14, H + .325), (0, H + .36)], -W / 2 - .24, W / 2 + .24, mat, enden=True)
        for s in (-1, 1):
            x = s * (W / 2 + .11); kasten(b, x - .05, H + .05, 0, x + .05, H + .257, .09, mat, 'ho')
    b.meta['loch'] = L


if A:
    b = K.teil('og_sash', 'og', sitz=.80, gewicht=5, familie='georg'); georg(b, WG, 1.78, 3, 2, 2, 'bogenz178')
    # hohes Fenster des ersten Stocks: sechs über neun Scheiben, davor ein kleiner Balkon mit Eisengitter auf einer Steinplatte
    b = K.teil('og_hoch', 'og', sitz=.28, gewicht=3, familie='hoch', edel=1); georg(b, WG, 2.25, 3, 2, 3, 'bogenz225', teil=.6, mitbank=False)
    BX, BZ = WG / 2 + .2, .36
    b.profil([(0, -.10), (BZ - .02, -.085), (BZ, -.065), (BZ, -.018), (BZ - .015, -.006), (0, -.006)], -BX, BX, 'stein', enden=True)
    gitter(b, (-BX + .03, BZ - .04), (BX - .03, BZ - .04), -.006, .78, 8, holme=(.06, .98), sp=0, kappe='pq')
    for s in (-1, 1):
        gitter(b, (s * (BX - .03), 0.), (s * (BX - .03), BZ - .04), -.006, .78, 1, holme=(.06, .98), sp=0, kappe='q')
    b = K.teil('dg_sash', 'dg', sitz=.75, gewicht=3); georg(b, WG, 1.2, 3, 1, 1, 'bogenz120')   # oberstes Geschoss: niedriges Fenster, drei über drei
    b = K.teil('og_stuck', 'og', sitz=.75, gewicht=4, familie='stuck'); stuckfenster(b, WS, 1.75, nx=2, no=1, nu=1)
    b = K.teil('dg_stuck', 'dg', sitz=.75, gewicht=1); stuckfenster(b, WS, 1.2, verdachung=False, nx=2, no=1, nu=1)

    # Fenstertür hinter dem Balkon: Rahmen mit Dreiecksgiebel
    LT = rechteck(WT, HT); b = K.teil('og_tuer', 'og', loch=LT, sitz=.06, gewicht=3, familie='tuer', edel=1)
    b.zug([(.16, 0), (.16, .035), (.0, .035), (0, -.12)], LT, 'stuck'); fluegel(b, -WT / 2, WT / 2, 0, HT, -.12, 2, 4)
    GX, GY, GH = WT / 2 + .30, HT + .20, .24
    b.profil([(0, GY - .06), (.06, GY - .06), (.15, GY), (.15, GY + .035), (0, GY + .035)], -GX, GX, 'stuck', enden=True)
    b.flaeche([(-GX + .04, GY + .03, .05), (GX - .04, GY + .03, .05), (0, GY + GH + .02, .05)], 'stuck')
    umgiebel = [(-GX, GY + .035), (0, GY + GH + .035), (GX, GY + .035)]
    for (xa, ya), (xb, yb) in zip(umgiebel, umgiebel[1:]):   # schräge Gesimse des Giebels
        b.viereck((xa, ya, .15), (xb, yb, .15), (xb, yb + .065, .15), (xa, ya + .065, .15), 'stuck'); b.viereck((xa, ya + .065, .15), (xb, yb + .065, .15), (xb, yb + .065, 0), (xa, ya + .065, 0), 'stuck'); b.viereck((xa, ya, 0), (xb, yb, 0), (xb, yb, .15), (xa, ya, .15), 'stuck')
    for s in (-1, 1):
        wange(b, s * GX, GY + .035, GY + .10, 0, .15, 'stuck', s); x = s * (WT / 2 + .12); kasten(b, x - .055, HT + .02, 0, x + .055, GY - .018, .10, 'stuck', 'ho')


    # viktorianisch, roter Ziegel: große Scheiben, unten gestrichener Steinsturz mit Schlussstein, im obersten Geschoss ein flacher Ziegelbogen
    def viktfenster(b, H=1.58, sturz=True, **kw):
        L = rechteck(WV, H); laibung(b, L); sash(b, -WV / 2, WV / 2, 0, H, -T_G, **kw); bank(b, WV, aus=.07, ueber=.09, dick=.10)
        if sturz:
            kasten(b, -WV / 2 - .13, H - .004, 0, WV / 2 + .13, H + .21, .028, 'stuck', 'h'); schlussstein(b, 0, H - .012, H + .25, .075, .05)
        b.meta['loch'] = L

    def segmentfenster(b, W, H, stich, sturz, nx, no, nu, z=-T_G, **kw):
        """Schiebefenster unter flachem Bogen: der Rahmen darüber ist zum Bogen hin gefüllt"""
        L = bogen('segment', -W / 2, W / 2, 0, H, stich, n=6); laibung(b, L); sash(b, -W / 2, W / 2, 0, H, z, nx, no, nu, **kw); r = [p for p in L[2:]]; b.flaeche([(x, y, z) for x, y in r], 'weiss'); bank(b, W)
        aus = [(x * (1 + .16 / (W / 2) * 1.), y + .235) for x, y in r]
        for (p, q, p2, q2) in zip(r, r[1:], aus, aus[1:]):
            b.viereck((q[0], q[1] - .004, .010), (p[0], p[1] - .004, .010), (p2[0], p2[1], .010), (q2[0], q2[1], .010), sturz)
        b.meta['loch'] = L

    b = K.teil('og_vikt', 'og', sitz=.78, gewicht=4, familie='vikt'); viktfenster(b, nx=1, no=1, nu=1)
    b = K.teil('dg_vikt', 'dg', sitz=.80, gewicht=1); segmentfenster(b, .96, 1.30, .09, 'bogenr130', 1, 1, 1)
    # Londoner Vorstadt, gelber Ziegel: schmaler und höher, zwei über zwei Scheiben unter rotem Segmentbogen
    b = K.teil('og_gelb', 'og', sitz=.72, gewicht=4, familie='gelb'); segmentfenster(b, .94, 1.62, .11, 'bogenr162', 2, 1, 1)
    b = K.teil('eg_gelb', 'eg', art='fenster', sitz=.85, gewicht=3); segmentfenster(b, 1.0, 1.86, .12, 'bogenr190', 2, 1, 1)
    # schottisch: glatter Rahmen aus behauenem Stein in der Farbe des Hauses
    b = K.teil('og_rand', 'og', sitz=.80, gewicht=4, familie='rand'); L = rechteck(WR, 1.8)
    b.zug([(.17, 0), (.17, .022), (0, .022), (0, -.15)], L, 'steinw'); sash(b, -WR / 2, WR / 2, 0, 1.8, -.15, 2, 1, 1); bank(b, WR + .34, aus=.06, ueber=.008, dick=.12, mat='steinw'); b.meta['loch'] = L
    b = K.teil('og_rand2', 'og', sitz=.80, gewicht=1.6, familie='rand', bank=1); L = rechteck(1.95, 1.8)   # Zwillingsfenster mit Mittelpfosten
    b.zug([(.17, 0), (.17, .022), (0, .022), (0, -.15)], L, 'steinw'); bank(b, 1.95 + .34, aus=.06, ueber=.008, dick=.12, mat='steinw'); b.meta['loch'] = L
    for s in (-1, 1):
        x0, x1 = (-.975, -.11) if s < 0 else (.11, .975); sash(b, x0, x1, 0, 1.8, -.15, 1, 1, 1)
    kasten(b, -.11, 0, -.26, .11, 1.8, .0, 'steinw', 'hou')
else:
    # Irland: glatter Putzrahmen in der zweiten Hausfarbe, große Scheiben
    b = K.teil('og_irl', 'og', sitz=.72, gewicht=4, familie='irl'); L = rechteck(WR, 1.55)
    b.zug([(.16, 0), (.16, .028), (0, .028), (0, -.14)], L, 'putzfarbe'); sash(b, -WR / 2, WR / 2, 0, 1.55, -.14, 1, 1, 1); bank(b, WR + .32, aus=.07, ueber=.03, dick=.11, mat='putzfarbe'); b.meta['loch'] = L
    b = K.teil('og_irl2', 'og', sitz=.72, gewicht=2.5, familie='irl6'); L = rechteck(.96, 1.50)   # sechs Scheiben, weißer Rahmen
    b.zug([(.13, 0), (.13, .024), (0, .024), (0, -.14)], L, 'weiss'); sash(b, -.48, .48, 0, 1.50, -.14, 3, 1, 1); bank(b, .96 + .26, aus=.07, ueber=.04, dick=.10, mat='weiss'); b.meta['loch'] = L
    # höhere Stadthäuser (Backstein oder Haustein): Fenster mit Granitbank, sechs über sechs
    b = K.teil('og_haus', 'og', sitz=.72, gewicht=3, familie='haus', ab=4); L = rechteck(1.02, 1.62)
    b.zug([(.09, 0), (.09, .015), (0, .015), (0, -.12)], L, 'weiss'); sash(b, -.51, .51, 0, 1.62, -.12, 3, 2, 2); bank(b, 1.2); b.meta['loch'] = L


    # Steinpfostenfenster des Dorfs: zwei oder drei Lichter mit Bleiglas, darüber eine Tropfleiste mit herabgezogenen Enden
    def pfostenfenster(b, n, H=1.05, wl=.46, pf=.12):
        W = n * wl + (n - 1) * pf; L = rechteck(W, H); b.zug([(.13, 0), (.13, .012), (.05, .012), (0, -.05), (0, -.22)], L, 'steinw'); RE(b, -W / 2, 0, W / 2, H, -.22, 'dunkel')
        for i in range(n):
            xa = -W / 2 + i * (wl + pf); RE(b, xa, 0, xa + wl, H, -.17, 'bleiglas')
            if i:   # Pfosten mit gefasten Kanten
                p = [(xa - pf, -.21), (xa - pf + .035, -.04), (xa - .035, -.04), (xa, -.21)]
                for (x0, z0), (x1, z1) in zip(p, p[1:]):
                    b.viereck((x0, 0, z0), (x1, 0, z1), (x1, H, z1), (x0, H, z0), 'steinw')
        X, Y = W / 2 + .19, H + .125   # Verdachung sitzt auf dem Rahmen auf
        b.profil([(0, Y), (.05, Y), (.10, Y + .05), (.10, Y + .075), (0, Y + .11)], -X, X, 'steinw', enden=True)
        for s in (-1, 1):
            kasten(b, min(s * (X - .005), s * (X - .09)), Y - .20, 0, max(s * (X - .005), s * (X - .09)), Y + .03, .08, 'steinw', 'ho')
        b.meta['loch'] = [(-W / 2 - .05, -.05), (W / 2 + .05, -.05), (W / 2 + .05, H + .05), (-W / 2 - .05, H + .05)]   # bis zur Kante des Rahmens, sonst verdeckt die Wand die Fase

    for n in (2, 3):
        b = K.teil('eg_pfosten%d' % n, 'eg', art='fenster', sitz=.82, gewicht=2); pfostenfenster(b, n)

    # Holzfenster unter Eichensturz, zwei Größen
    def holzfenster(b, W, H, n, ny):
        L = rechteck(W, H); b.zug([(.0, 0), (0, -.16)], L, 'steinw'); fluegel(b, -W / 2, W / 2, 0, H, -.16, n, ny); bank(b, W, aus=.05, ueber=.08, dick=.08, mat='steinw'); kasten(b, -W / 2 - .17, H - .002, 0, W / 2 + .17, H + .17, .022, 'balkenq', 'h'); b.meta['loch'] = L

    b = K.teil('og_holz2', 'og', sitz=.62, gewicht=3, familie='holz', bis=3); holzfenster(b, .98, .98, 2, 2)
    b = K.teil('og_holz3', 'og', sitz=.62, gewicht=1.5, familie='holz', bis=3); holzfenster(b, 1.44, 1.0, 3, 2)

# ---------- Erker: drei Seiten, je ein Schiebefenster zwischen Pfeilern, ringsum laufende Gesimse mit Gehrung ----------
BE, VE, FE = 2.6, .78, .68
KE = .10   # so weit steht die Wange des Erkers gerade aus der Wand, bevor sie abknickt: Gesimse stoßen rechtwinklig an die Wand, statt dort als offene Haken auszulaufen
EP = [(-BE / 2, 0.), (-BE / 2, KE), (-FE, VE), (FE, VE), (BE / 2, KE), (BE / 2, 0.)]


def erker(b, HE, yb, yk, mat):
    for s in (-1, 1):
        wange(b, s * BE / 2, 0, HE, 0, KE, mat, s)
    for i, ((xa, za), (xb, zb)) in enumerate(zip(EP[1:-1], EP[2:-1])):
        l = math.dist((xa, za), (xb, zb)); ex, ez = (xb - xa) / l, (zb - za) / l; pw = .15
        f = lambda t, y, o, xa=xa, za=za, ex=ex, ez=ez: (xa + ex * t - ez * o, y, za + ez * t + ex * o)
        RE(b, 0, 0, l, yb, 0, mat, f); RE(b, 0, yb, pw, yk, 0, mat, f); RE(b, l - pw, yb, l, yk, 0, mat, f); RE(b, 0, yk, l, HE, 0, mat, f)
        b.viereck(f(pw, yb, 0), f(pw, yb, -.07), f(pw, yk, -.07), f(pw, yk, 0), mat); b.viereck(f(l - pw, yb, -.07), f(l - pw, yb, 0), f(l - pw, yk, 0), f(l - pw, yk, -.07), mat)
        b.viereck(f(pw, yk, -.07), f(l - pw, yk, -.07), f(l - pw, yk, 0), f(pw, yk, 0), mat); b.viereck(f(pw, yb, 0), f(l - pw, yb, 0), f(l - pw, yb, -.07), f(pw, yb, -.07), mat)
        sash(b, pw, l - pw, yb, yk, -.07, nx=2 if i == 1 else 1, no=1, nu=1, f=f)
    umlauf(b, [(0, .02), (.05, .02), (.05, .17), (0, .21)], EP, mat)                                          # Fuß; oben am zweiten Geschoss liest er sich als Gurt
    umlauf(b, [(0, yb - .10), (.07, yb - .08), (.07, yb - .01), (0, yb + .012)], EP, 'stein' if mat == 'stuck' else mat)   # Bank
    umlauf(b, [(0, yk + .02), (.035, yk + .05), (.035, yk + .10), (0, yk + .12)], EP, mat)
    umlauf(b, [(0, HE - .24), (.05, HE - .22), (.12, HE - .13), (.12, HE - .05), (0, HE - .02)], EP, mat)       # Gesims
    b.flaeche([(x, .0, z) for x, z in EP][::-1], 'dunkel'); b.flaeche([(x, HE, z) for x, z in EP], 'blei')


if A:
    b = K.teil('erker', 'erker', breite=BE); erker(b, 3.3, .95, 2.68, 'stuck')
    b = K.teil('erker_stein', 'erker', breite=BE); erker(b, 3.3, .95, 2.68, 'steinw')
    b = K.teil('erkerdach', 'erkerdach', breite=BE)   # kleines Walmdach aus Schiefer
    OD = [(-BE / 2 - .12, 0.), (-BE / 2 - .12, KE + .05), (-FE - .06, VE + .126), (FE + .06, VE + .126), (BE / 2 + .12, KE + .05), (BE / 2 + .12, 0.)]; T1, T2 = (-FE * .72, .40, 0.), (FE * .72, .40, 0.)   # First unter der Fensterbank darüber
    for p, q, t in ((OD[0], OD[1], T1), (OD[1], OD[2], T1), (OD[3], OD[4], T2), (OD[4], OD[5], T2)):
        b.flaeche([(p[0], 0, p[1]), (q[0], 0, q[1]), t], 'schieferv')
    b.viereck((OD[2][0], 0, OD[2][1]), (OD[3][0], 0, OD[3][1]), T2, T1, 'schieferv')
    for (xa, za), (xb, zb) in zip(OD, OD[1:]):
        b.viereck((xa, -.07, za), (xb, -.07, zb), (xb, 0, zb), (xa, 0, za), 'blei')
    b.flaeche([(x, -.07, z) for x, z in OD][::-1], 'blei')
    b = K.teil('erkerdach_flach', 'erkerdach', breite=BE)   # über dem Erker im Erdgeschoss: niedrige Brüstung mit Eckpfosten, dahinter Blei
    umlauf(b, [(.012, -.03), (.012, .23), (.05, .24), (.05, .30), (-.10, .31), (-.10, .08)], EP, 'stuck'); b.flaeche([(x * .93, .08, z * .9) for x, z in EP], 'blei')

# ---------- Erdgeschoss ----------
HEG = 1.85
if A:
    b = K.teil('eg_sash', 'eg', art='fenster', sitz=1.12, gewicht=4); georg(b, WG, HEG, 3, 2, 2)   # sitzt im Stuck oder im Ziegel, darum ein flacher Stucksturz mit Schlussstein statt des Ziegelfächers
    b.flaeche([(-WG / 2 - .016, HEG + .016, .012), (WG / 2 + .016, HEG + .016, .012), (WG / 2 + .14, HEG + .24, .012), (-WG / 2 - .14, HEG + .24, .012)], 'stuck'); schlussstein(b, 0, HEG - .004, HEG + .27, .075, .05)


def tuerblatt(b, y, z, mat, W=1.06, glas=None, knauf='messing'):
    """Türblatt zwischen vollen Pfosten, mit Knauf, Briefschlitz und Klopfer. y: Schwelle, W: Breite der Öffnung"""
    for s in (-1, 1):
        kasten(b, min(s * W / 2, s * TW / 2), y, z - .03, max(s * W / 2, s * TW / 2), y + TH, z + .045, 'weiss', 'huo' + ('l' if s < 0 else 'r'))
    RE(b, -TW / 2, y, TW / 2, y + TH, z, mat); kasten(b, -.12, y + 1.00, z, .12, y + 1.055, z + .012, knauf, 'hu')
    dreh(b, [(.0, 0), (.032, .02), (.032, .045), (.0, .065)], .39, z + .045, 5, knauf, y0=y + .96)
    for xa, ya, xb, yb in glas or ():
        RE(b, xa + .035, y + ya + .035, xb - .035, y + yb - .035, z + .004, 'buntglas')


def stufen(b, y, breit, n=2, tief=.30, z1=.72, gelaender=True):
    """Podest über dem Lichtgraben und Stufen zur Straße; seitlich Speergitter"""
    h = y / n; kasten(b, -breit / 2, 0, 0, breit / 2, y, z1, 'stein', 'hu')
    for i in range(1, n):
        kasten(b, -breit / 2, 0, z1 + (i - 1) * tief, breit / 2, y - i * h, z1 + i * tief, 'stein', 'hu')
    if gelaender:
        for s in (-1, 1):
            x = s * (breit / 2 - .04); gitter(b, (x, .0), (x, ZG), y, y + .98, 4); kasten(b, x - .025, 0, ZG - .025, x + .025, y + 1.02, ZG + .025, 'eisen', 'u')


def oeffnung(b, L, tiefe, prof, mat='stuck', hinten='dunkel', schwelle='stein'):
    """Türöffnung: gezogenes Gewände bis zur dunklen Rückwand, Schwelle darin"""
    b.zug(prof + [(0, -tiefe)], L[1:] + L[:1], mat, zu=False); b.scheibe(L, -tiefe, hinten); y = L[0][1]; boden(b, L[0][0] - .055, L[1][0] + .055, y, -tiefe, .0, schwelle)
    b.meta['loch'] = L


def weit(b, x):
    """Meldet dem Haussystem ein breiteres Loch als die Türöffnung: es liegt noch ganz hinter dem Gewände, aber das Speergitter setzt 13 cm daneben aus und läuft nicht mehr mit einem Stummel in Treppengeländer oder Säulen hinein"""
    m = max(p[0] for p in b.meta['loch']); b.meta['loch'] = [(p[0] * x / m, p[1]) for p in b.meta['loch']]


def oberlicht(b, x0, x1, y0, y1, z, n=3):
    RE(b, x0, y0, x1, y1, z, 'glas')
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n; leiste(b, x - .011, y0, x + .011, y1, z + .014, z, 'weiss')


if A:
    # Georgianische Haustür: Rundbogen mit Stuckband und Kämpfern, Fächeroberlicht, sechs Felder, Podest über dem Lichtgraben
    YT, WD, HD = .32, 1.06, 2.12; tuerlack('tuer_georg', SECHS, YT)
    b = K.teil('eg_tuer_georg', 'eg', art='tuer', sitz=0, gewicht=1, boden=1, balkon=1); LD = [(x, y + YT) for x, y in bogen('rund', -WD / 2, WD / 2, 0, HD, n=20)]
    oeffnung(b, LD, .30, [(.15, 0), (.15, .04), (0, .04)])
    for s in (-1, 1):
        x = s * (WD / 2 + .075); kasten(b, x - .10, YT + HD - .06, 0, x + .10, YT + HD + .04, .075, 'stuck', 'h')
    schlussstein(b, 0, YT + HD + WD / 2 - .02, YT + HD + WD / 2 + .19, .07, .085); tuerblatt(b, YT, -.26, 'tuer_georg'); kasten(b, -WD / 2, YT + TH, -.29, WD / 2, YT + TH + .07, -.19, 'weiss', 'hlr')
    RO, yo = WD / 2, YT + HD; b.scheibe([(RO * math.cos(t), yo + .05 + RO * math.sin(t)) for t in np.linspace(0, math.pi, 13)], -.275, 'glas')
    for t in (30, 60, 90, 120, 150):   # Fächersprossen des Oberlichts
        c_, s_ = math.cos(R(t)), math.sin(R(t)); p0, p1 = (.15 * c_, yo + .05 + .15 * s_), (RO * c_, yo + .05 + RO * s_)
        b.viereck((p0[0] + s_ * .012, p0[1] - c_ * .012, -.262), (p1[0] + s_ * .012, p1[1] - c_ * .012, -.262), (p1[0] - s_ * .012, p1[1] + c_ * .012, -.262), (p0[0] - s_ * .012, p0[1] + c_ * .012, -.262), 'weiss')
    b.flaeche([(.16 * math.cos(t), yo + .05 + .16 * math.sin(t), -.258) for t in np.linspace(0, math.pi, 7)], 'weiss'); stufen(b, YT, 1.56); weit(b, .63)

    # Stuckzeilen: Vorbau mit zwei dorischen Säulen und geschlossenem Gebälk; der Balkon ist darüber unterbrochen
    YP, PB, PT = .42, 1.10, 1.36; tuerlack('tuer_portikus', SECHS, YP)
    b = K.teil('eg_tuer_portikus', 'eg', art='tuer', sitz=0, gewicht=2.2, boden=1, balkon=1, breit=1); LP = rechteck(WD, 2.50); LP = [(x, y + YP) for x, y in LP]
    oeffnung(b, LP, .30, [(.14, 0), (.14, .035), (0, .035)]); tuerblatt(b, YP, -.26, 'tuer_portikus'); kasten(b, -WD / 2, YP + TH, -.29, WD / 2, YP + TH + .07, -.19, 'weiss', 'hlr'); oberlicht(b, -WD / 2, WD / 2, YP + TH + .07, YP + 2.50, -.27)
    YE = YP + 2.58
    for s in (-1, 1):
        x = s * (PB - .2); kasten(b, x - .2, 0, PT - .4, x + .2, YP, PT, 'stuck', 'u'); b.dreh([(.20, 0), (.20, .08), (.165, .12), (.142, 2.36), (.19, 2.48)], x, PT - .2, 10, 'stuck', y0=YP); kasten(b, x - .197, YP + 2.48, PT - .397, x + .197, YE, PT - .003, 'stuck', 'o'); kasten(b, x - .17, 0, 0, x + .17, YE, .07, 'stuck', 'huo')
    UM = [(-PB, 0.), (-PB, PT), (PB, PT), (PB, 0.)]; umlauf(b, [(0, YE), (0, YE + .28), (.04, YE + .29), (.11, YE + .37), (.11, YE + .43), (-.02, YE + .45)], UM, 'stuck'); boden(b, -PB - .02, PB + .02, YE + .448, 0, PT + .02, 'blei'); boden(b, -PB, PB, YE, 0, PT, 'stuck', unten=True)
    weit(b, .92)
    for s in (-1, 1):   # glatter Putz zwischen Gewände und Pfeilervorlage, hinter der das Loch endet
        x0, x1 = sorted((s * .66, s * .75)); RE(b, x0, YP - .12, x1, YE, .004, 'stuck')
    kasten(b, -PB + .4, 0, 0, PB - .4, YP, PT - .32, 'stein', 'hu'); kasten(b, -PB + .4, 0, PT - .32, PB - .4, YP * 2 / 3, PT, 'stein', 'hu'); kasten(b, -PB + .4, 0, PT, PB - .4, YP / 3, PT + .32, 'stein', 'hu')

    # niedrigere Haustür ohne Vorbau: Pfeiler und gerade Verdachung auf Konsolen. In Stuck für die Zeilen, in Stein für Schottland, mit rotem Blatt für die gelben Häuser
    def tuer_gerade(name, mat, felder, yt=.17, glas=None, ob=.36, gitterstufen=False, **kw):
        tuerlack('t_' + name, felder, yt); b = K.teil(name, 'eg', art='tuer', sitz=0, boden=1, balkon=1, **kw); H = TH + .07 + ob; L = [(x, y + yt) for x, y in rechteck(WD, H)]
        oeffnung(b, L, .30, [(.17, 0), (.17, .058), (0, .058)], mat); tuerblatt(b, yt, -.26, 't_' + name, glas=glas); kasten(b, -WD / 2, yt + TH, -.29, WD / 2, yt + TH + .07, -.19, 'weiss', 'hlr'); oberlicht(b, -WD / 2, WD / 2, yt + TH + .07, yt + H, -.27, 3)
        Y = yt + H + .13; b.profil([(0, Y), (.06, Y), (.24, Y + .07), (.24, Y + .11), (0, Y + .15)], -WD / 2 - .30, WD / 2 + .30, mat, enden=True)
        for s in (-1, 1):
            x = s * (WD / 2 + .09); kasten(b, x - .055, Y - .24, 0, x + .055, Y + .043, .17, mat, 'ho')
        if gitterstufen:
            stufen(b, yt, 1.56, 1); weit(b, .63)
        else:
            kasten(b, -WD / 2 - .17, 0, 0, WD / 2 + .17, yt, .32, 'stein', 'hu')
        return b

    tuer_gerade('eg_tuer_stuck', 'stuck', ZWEI, gewicht=1.2, ob=.30, gitterstufen=True); tuer_gerade('eg_tuer_stein', 'steinw', FUENF, gewicht=1, ob=.45); tuer_gerade('eg_tuer_gelb', 'stuck', VIER, gewicht=1, ob=.34, glas=VIER[2:])

    # Viktorianische Haustür: flacher Eingang hinter einem Bogen aus rotem Ziegel und Stuck, geflieste Wangen und Boden, bunt verglaste Felder, Lampe
    YV, VT, HV = .17, .40, 2.02; tuerlack('tuer_vikt', VIER, YV)
    b = K.teil('eg_tuer_vikt', 'eg', art='tuer', sitz=0, gewicht=1, boden=1, balkon=1); LV = [(x, y + YV) for x, y in bogen('rund', -WD / 2, WD / 2, 0, HV, n=24)]
    oeffnung(b, LV, VT, [(.14, 0), (.14, .04), (0, .04)], schwelle='mosaik')
    for s in (-1, 1):
        x = s * (WD / 2 + .07); kasten(b, x - .10, YV + HV - .08, 0, x + .10, YV + HV + .05, .08, 'stuck', 'h'); wange(b, s * (WD / 2 - .006), YV, YV + 1.13, -VT + .10, .0, 'riemchen', -s)
    schlussstein(b, 0, YV + HV + WD / 2 - .02, YV + HV + WD / 2 + .16, .07, .085); tuerblatt(b, YV, -VT + .05, 'tuer_vikt', glas=VIER[2:]); kasten(b, -WD / 2, YV + TH, -VT + .01, WD / 2, YV + TH + .07, -VT + .11, 'weiss', 'hlr')
    b.scheibe([(-WD / 2, YV + TH + .07), (WD / 2, YV + TH + .07)] + [(WD / 2 * math.cos(t), YV + HV + WD / 2 * math.sin(t)) for t in np.linspace(R(14), R(166), 11)], -VT + .03, 'buntglas')
    kasten(b, -WD / 2 - .2, 0, 0, WD / 2 + .2, YV, .32, 'stein', 'hu'); boden(b, -WD / 2, WD / 2, YV + .006, 0, .30, 'mosaik')
else:
    WD = 1.06
    # irische Haustür: breiter Putzrahmen in der zweiten Farbe, vier Felder, Oberlicht
    tuerlack('tuer_irl', VIER, .15); tuerlack('tuer_haus', SECHS, .32)
    b = K.teil('eg_tuer_irl', 'eg', art='tuer', sitz=0, gewicht=2, boden=1, balkon=1); L = [(x, y + .15) for x, y in rechteck(WD, 2.45)]
    oeffnung(b, L, .30, [(.22, 0), (.22, .035), (0, .035)], 'weiss'); tuerblatt(b, .15, -.26, 'tuer_irl'); kasten(b, -WD / 2, .15 + TH, -.29, WD / 2, .15 + TH + .07, -.19, 'weiss', 'hlr'); oberlicht(b, -WD / 2, WD / 2, .15 + TH + .07, 2.60, -.27, 2)
    b.profil([(0, 2.82), (.05, 2.82), (.13, 2.88), (.13, 2.92), (0, 2.95)], -WD / 2 - .28, WD / 2 + .28, 'weiss', enden=True); kasten(b, -WD / 2 - .22, 0, 0, WD / 2 + .22, .15, .32, 'stein', 'hu')
    # georgianische Tür der höheren Backsteinhäuser: Bogen und Fächerlicht
    b = K.teil('eg_tuer_haus', 'eg', art='tuer', sitz=0, gewicht=2, boden=1, balkon=1, ab=4); L = [(x, y + .32) for x, y in bogen('rund', -WD / 2, WD / 2, 0, 2.12, n=20)]
    oeffnung(b, L, .30, [(.15, 0), (.15, .04), (0, .04)], 'weiss'); tuerblatt(b, .32, -.26, 'tuer_haus'); kasten(b, -WD / 2, .32 + TH, -.29, WD / 2, .32 + TH + .07, -.19, 'weiss', 'hlr'); b.scheibe([(.53 * math.cos(t), 2.49 + .53 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], -.275, 'glas')
    for t in (36, 72, 108, 144):
        c_, s_ = math.cos(R(t)), math.sin(R(t)); b.viereck((s_ * .012, 2.49 - c_ * .012, -.262), (.53 * c_ + s_ * .012, 2.49 + .53 * s_ - c_ * .012, -.262), (.53 * c_ - s_ * .012, 2.49 + .53 * s_ + c_ * .012, -.262), (-s_ * .012, 2.49 + c_ * .012, -.262), 'weiss')
    stufen(b, .32, 1.5, 2, gelaender=False)

    ZM = .96   # Vorderkante der Gartenmauer
    def gartenweg(b, x):
        """Plattenweg vom Gehweg zur Haustür, links und rechts eine Trockenmauer: auch schräg gesehen führt die Öffnung in der Gartenmauer zur Tür"""
        kasten(b, -x, 0, .30, x, .035, ZM + .02, 'stein', 'hu')
        for s in (-1, 1):
            x0, x1 = sorted((s * x, s * (x + .24))); kasten(b, x0, 0, 0, x1, .55, ZM + .015, 'mauer', 'hu'); kasten(b, x0 - .02, .55, 0, x1 + .02, .625, ZM + .04, 'steinw', 'h')

    # höhere Häuser des Dorfs: dieselbe Bogentür, schmalere Stufen im Gartenweg
    b = K.teil('eg_tuer_garten', 'eg', art='tuer', sitz=0, gewicht=2, boden=1, balkon=1, ab=3); L = [(x, y + .32) for x, y in bogen('rund', -WD / 2, WD / 2, 0, 2.12, n=20)]
    oeffnung(b, L, .30, [(.15, 0), (.15, .04), (0, .04)], 'steinw'); tuerblatt(b, .32, -.26, 'tuer_haus'); kasten(b, -WD / 2, .32 + TH, -.29, WD / 2, .32 + TH + .07, -.19, 'weiss', 'hlr'); b.scheibe([(.53 * math.cos(t), 2.49 + .53 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], -.275, 'glas')
    for t in (36, 72, 108, 144):
        c_, s_ = math.cos(R(t)), math.sin(R(t)); b.viereck((s_ * .012, 2.49 - c_ * .012, -.262), (.53 * c_ + s_ * .012, 2.49 + .53 * s_ - c_ * .012, -.262), (.53 * c_ - s_ * .012, 2.49 + .53 * s_ + c_ * .012, -.262), (-s_ * .012, 2.49 + c_ * .012, -.262), 'weiss')
    kasten(b, -.62, 0, 0, .62, .32, .34, 'stein', 'hu'); kasten(b, -.62, 0, .34, .62, .16, .62, 'stein', 'hu'); gartenweg(b, .63)

    # Dorftür: Bretter mit Eisenbändern in einem gefasten Steinrahmen; einmal mit Tropfleiste, einmal unter einem Vordach aus Eiche mit Steinplatten
    WDO, HDO = .98, 1.92
    def dorftuer(name, dach, **kw):
        b = K.teil(name, 'eg', art='tuer', sitz=0, boden=1, balkon=1, **kw); L = [(x, y + .12) for x, y in rechteck(WDO, HDO)]
        oeffnung(b, L, .28, [(.15, 0), (.15, .015), (.05, .015), (0, -.05)], 'steinw'); RE(b, -WDO / 2, .12, WDO / 2, .12 + HDO, -.24, 'bretter')
        for y in (.48, 1.62):
            kasten(b, -WDO / 2 + .03, y, -.24, WDO / 2 - .2, y + .05, -.225, 'eisen', 'hl')
        dreh(b, [(.0, 0), (.03, .01), (.03, .03), (.0, .04)], .36, -.215, 5, 'eisen', y0=1.08); kasten(b, -.585, 0, 0, .585, .12, .32, 'stein', 'hu'); gartenweg(b, .59)
        if not dach:
            X, Y = WDO / 2 + .22, .12 + HDO + .16; b.profil([(0, Y), (.05, Y), (.10, Y + .05), (.10, Y + .075), (0, Y + .11)], -X, X, 'steinw', enden=True)
            for s in (-1, 1):
                kasten(b, min(s * (X - .005), s * (X - .09)), Y - .28, 0, max(s * (X - .005), s * (X - .09)), Y + .03, .08, 'steinw', 'ho')
        else:
            X, Y, G, Z = .86, 2.24, .46, .72
            for s in (-1, 1):   # Dachflächen mit Dicke, Untersicht und Ortgang
                o0, o1, u0, u1 = (s * (X + .06), Y - .03), (0., Y + G), (s * (X + .06), Y - .10), (0., Y + G - .08); q = lambda p, z: (p[0], p[1], z)
                fl = [q(o0, .0), q(o0, Z), q(o1, Z), q(o1, .0)]; b.viereck(*(fl if s < 0 else fl[::-1]), 'steindach'); fl = [q(u0, .0), q(u0, Z), q(u1, Z), q(u1, .0)]; b.viereck(*(fl[::-1] if s < 0 else fl), 'balken')
                fl = [q(u0, Z), q(u1, Z), q(o1, Z), q(o0, Z)]; b.viereck(*(fl if s < 0 else fl[::-1]), 'balkenq'); fl = [q(u0, 0.), q(u0, Z), q(o0, Z), q(o0, 0.)]; b.viereck(*(fl if s < 0 else fl[::-1]), 'steindach')
                x = s * (X - .06); kasten(b, x - .045, Y - .18, 0, x + .045, Y - .09, Z - .06, 'balkenq', 'h')   # Pfette
                p0, p1 = (x, Y - .72, .03), (x, Y - .16, Z - .14); stange(b, p0, p1, .085, 'balken', n=4); kasten(b, x - .045, Y - .85, 0, x + .045, Y - .18, .07, 'balken', 'ho')
            kasten(b, -X + .02, Y - .16, Z - .15, X - .02, Y - .07, Z - .07, 'balkenq')
        return b

    dorftuer('eg_tuer_dorf', False, gewicht=1.4, bis=3); dorftuer('eg_tuer_dach', True, gewicht=1.4, bis=3)


# ---------- Ladenfronten: füllen ihr Feld vom Gehweg bis zur Geschossgrenze ----------
# Gebacken werden vier Fronten ohne Namen, dazu einzeln die Schilder und Auslagen. Erst beim Schreiben entsteht daraus je Geschäft ein Teil (setze_laden): alle teilen sich die Bilder der Front
BS, HS, YS = 3.0, 3.7, 2.93   # Breite, Höhe, Unterkante des Schilds
PX = BS / 2 - .22             # Innenkante der Pfeiler
ZL = -.78                     # so tief reicht die dunkle Kammer hinter jeder Front
FRONT = {}                    # Name der Front: Glasflächen [(vier Ecken, Ausschnitt der Auslage)]


def kammer(b):
    """Dunkle Kammer hinter der Front: Rückwand, Wangen, Decke, Boden"""
    x = BS / 2 - .003; RE(b, -x, 0, x, HS, ZL, 'dunkel'); wange(b, -x, 0, HS, ZL, 0, 'dunkel', 1); wange(b, x, 0, HS, ZL, 0, 'dunkel', -1); boden(b, -x, x, HS, ZL, 0, 'dunkel', unten=True); boden(b, -x, x, .004, ZL, 0, 'dunkel')


def glasfeld(b, ecken, u0, v0, u1, v1):
    """Merkt ein Stück Schaufenster vor; der Ausschnitt zählt in Metern der Auslage (x von -1 bis 1, y von 0 bis 1.78)"""
    FRONT.setdefault(b.name, []).append((ecken, (u0, v0, u1, v1)))


MA = 1.28   # ein Meter Auslage auf so viel Metern Front: ein Bild reicht über die ganze Front, quer über Pfosten, Wangen und Tür läuft es ohne Sprung durch
AU, AV = lambda x: x / MA, lambda y: .27 + (y - .515) / MA


def vornglas(b, x0, x1, y0, y1, z):
    glasfeld(b, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], AU(x0), AV(y0), AU(x1), AV(y1))


def gebaelk(b, mat, wand='stuck', konsole='lack', schnitz=False):
    """Was alle Fronten oben teilen: Schildgrund, zwei Konsolen, Gesims mit Bleiabdeckung, Streifen bis zur Geschossgrenze"""
    RE(b, -BS / 2, 2.80, BS / 2, 3.44, .0, mat); boden(b, -PX, PX, 2.80, -.12, 0, mat, unten=True)
    for s in (-1, 1):   # Konsole mit geschwungenem Umriss, ringsum geschlossen
        x0, x1 = sorted((s * BS / 2, s * (PX - .005))); b.profil([(.07, 2.72), (.09, 2.90), (.20, 3.10), (.24, 3.44)], x0, x1, konsole)
        for q, um in ((x0, False), (x1, True)):
            p = [(q, 2.72, .0), (q, 2.72, .07), (q, 2.90, .09), (q, 3.10, .20), (q, 3.44, .24), (q, 3.44, .0)]; b.flaeche(p if not um else p[::-1], konsole)
        if schnitz:   # Rosette
            m = (x0 + x1) / 2; kasten(b, m - .045, 3.14, .15, m + .045, 3.23, .245, 'messing', 'h')
    b.profil([(0, 3.44), (.25, 3.44), (.33, 3.51), (.33, 3.56), (0, 3.60)], -BS / 2, BS / 2, konsole, enden=True); RE(b, -BS / 2, 3.58, BS / 2, HS, .0, wand)


def pfeiler(b, mat, sockel=.34, tief=-.12, tz=.07):
    for s in (-1, 1):
        x0, x1 = sorted((s * BS / 2, s * PX)); kasten(b, x0, sockel, tief, x1, 2.80, tz, mat, 'hou'); kasten(b, x0, 0, tief, x1, sockel, tz + .035, mat, 'hu')


def kaempfer(b, x0=-PX, x1=PX, y=2.34, n=6, z=-.05):
    """Kämpfer über Tür und Fenstern, darüber kleine Oberlichter"""
    kasten(b, x0, y, z - .07, x1, y + .08, .01, 'lack', 'hlr'); RE(b, x0, y + .08, x1, 2.80, z, 'glas')
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n; leiste(b, x - .016, y + .08, x + .016, 2.80, z + .02, z, 'lack')


def bruestung(b, x0, x1, h, mat, ohne=''):
    kasten(b, x0, 0, -.05, x1, h, -.01, mat, 'hou' + ohne); kasten(b, x0, h, -.05, x1, h + .055, .03, 'lack', 'h' + ohne)   # nur bis zur Glasebene: dahinter beginnt die Wange des Eingangs


def ladentuer(b, x0, x1, z, tuerglas=(.0, .0)):
    """Verglaste Ladentür: volle Hölzer, unten ein Feld, messingner Griff auf zwei Haltern"""
    ring(b, x0, 0, x1, 2.34, .085, .085, .72, .11, z, z - .03, 'lack'); vornglas(b, x0 + .085, x1 - .085, .72, 2.23, z - .03)
    kasten(b, x1 - .057, 1.02, z + .03, x1 - .032, 1.27, z + .05, 'messing', '')


def nische(b, x0, x1, zt, seite0='lack', seite1='lack', decke='lack', vorn=-.05):
    """Zurückgesetzter Eingang zwischen x0 und x1: Decke, Schwelle, auf Wunsch glatte Wangen. Decke und Wangen hören dort auf, wo Kämpfer und Pfeiler (12 cm tief) beginnen; vorn: Vorderkante der Wange am Schaufenster"""
    boden(b, x0, x1, .012, zt, .02, 'stein'); bis = lambda x: -.12 if abs(x) > PX - .001 else vorn
    if decke:
        boden(b, x0, x1, 2.34, zt, -.12, decke, unten=True)
    if seite0:
        wange(b, x0, 0, 2.34, zt, bis(x0), seite0, 1)
    if seite1:
        wange(b, x1, 0, 2.34, zt, bis(x1), seite1, -1)


def eckglas(b, x, y0, z0, z1, nach, mat='lack'):
    """Schaufenster knickt in den Eingang: unten Brüstung, darüber Glas"""
    wange(b, x, 0, y0, z1, z0, mat, nach); q = [(x, y0, z0), (x, y0, z1), (x, 2.34, z1), (x, 2.34, z0)]; t = (z0 - z1) * nach   # das Bild klappt an der Ecke um: hinter dem Seitenglas steht dieselbe Ware wie gleich daneben im Fenster
    glasfeld(b, q if nach > 0 else [q[1], q[0], q[3], q[2]], AU(x) if nach > 0 else AU(x - t), AV(y0), AU(x - t) if nach > 0 else AU(x), AV(2.34))


def front(name, neu=True):
    return K.teil(name, 'eg', art='laden', voll=1, breite=BS, boden=1)


ZT = -.62
if A:
    b = front('front_a'); pfeiler(b, 'lack'); gebaelk(b, 'lack'); kaempfer(b); kammer(b); DX = .40   # Tür rechts im zurückgesetzten Eingang, Holzbrüstung
    bruestung(b, -PX, DX, .52, 'lack', 'l'); vornglas(b, -PX, -.45, .575, 2.34, -.05); vornglas(b, -.41, DX, .575, 2.34, -.05); kasten(b, -.45, .575, -.08, -.41, 2.34, -.02, 'lack', 'hou'); eckglas(b, DX, .575, -.05, ZT, 1); nische(b, DX, PX, ZT, None); ladentuer(b, DX, PX, ZT)
    b = front('front_b'); pfeiler(b, 'lack'); gebaelk(b, 'lack'); kaempfer(b); kammer(b)                    # Tür in der Mitte zwischen zwei Schaufenstern, geflieste Brüstung
    for s in (-1, 1):
        x0, x1 = sorted((s * PX, s * .44)); bruestung(b, x0, x1, .46, 'fliese', 'l' if s < 0 else 'r'); vornglas(b, x0, x1, .515, 2.34, -.05); eckglas(b, s * .44, .515, -.05, ZT, -s, 'fliese')
    nische(b, -.44, .44, ZT, None, None); ladentuer(b, -.44, .44, ZT)
    b = front('front_c'); pfeiler(b, 'lack'); gebaelk(b, 'lack'); kaempfer(b); kammer(b); DX = -.36                # großes Fenster in kleinen Scheiben, Tür links
    bruestung(b, DX, PX, .74, 'lack', 'r'); vornglas(b, DX, PX, .795, 2.34, -.05); nische(b, -PX, DX, ZT); ladentuer(b, -PX, DX, ZT)
    for i in range(1, 4):
        x = DX + (PX - DX) * i / 4; leiste(b, x - .016, .795, x + .016, 2.34, -.028, -.05, 'lack')
    for y in (1.31, 1.83):
        leiste(b, DX, y - .016, PX, y + .016, -.032, -.05, 'lack')
else:
    # Irland, Holzfront: kannelierte Pfeiler, geschnitzte Konsolen, Zahnschnitt, Tür in der Mitte
    b = front('front_holz'); pfeiler(b, 'lack', .42, tz=.09); gebaelk(b, 'lack', schnitz=True); kaempfer(b, n=5); kammer(b)
    for s in (-1, 1):
        x0, x1 = sorted((s * PX, s * .44)); bruestung(b, x0, x1, .60, 'lack', 'l' if s < 0 else 'r'); kasten(b, x0 + .10, .12, -.01, x1 - .10, .50, .012, 'lack', 'h'); vornglas(b, x0, x1, .655, 2.34, -.05); eckglas(b, s * .44, .655, -.05, ZT, -s)
        for d in (-.05, .05):   # Kanneluren
            x = s * (BS / 2 - .11) + d; kasten(b, x - .022, .50, .09, x + .022, 2.62, .108, 'lack', 'h')
    nische(b, -.44, .44, ZT, None, None); ladentuer(b, -.44, .44, ZT)
    for i in range(7):
        x = -PX + .12 + i * (2 * PX - .24) / 6; kasten(b, x - .045, 3.36, 0, x + .045, 3.44, .13, 'lack', 'ho')
    # Irland, verputzte Front: Wand in der Hausfarbe, erhabene Pfeiler und Rahmen in der Ladenfarbe, zwei Fenster und Tür links
    b = front('front_putz'); gebaelk(b, 'putzfarbe', konsole='putzfarbe'); kammer(b); DX = -.40
    for s in (-1, 1):   # Quaderpfeiler
        x0, x1 = sorted((s * BS / 2, s * PX)); kasten(b, x0, 0, -.12, x1, 2.80, .02, 'putzfarbe', 'hou')
        for i in range(5):
            kasten(b, x0 + .012, .06 + i * .55, .02, x1 - .012, .52 + i * .55, .055, 'putzfarbe', 'h')
    RE(b, -PX, 2.34, PX, 2.80, .0, 'stuck'); kasten(b, DX, 0, -.12, PX, .66, .0, 'stuck', 'hour'); kasten(b, DX, .66, -.12, PX, .73, .05, 'putzfarbe', 'hr'); kasten(b, DX, 2.28, -.12, PX, 2.34, .03, 'putzfarbe', 'hr')
    for x0, x1 in ((DX, DX + .06), (.33, .50)):
        kasten(b, x0, .73, -.12, x1, 2.28, .0, 'putzfarbe', 'hou')
    vornglas(b, DX + .06, .33, .73, 2.28, -.09); vornglas(b, .50, PX, .73, 2.28, -.09)
    nische(b, -PX, DX, -.40, decke=None, vorn=-.12); boden(b, -PX, DX, 2.34, -.4, .0, 'stuck', unten=True); ladentuer(b, -PX, DX, -.40)

# Wirtshaus: geflieste Pfeiler und Brüstung (Irland: geschnitztes Holz), hohe Fenster, unten geätzt, zweiflüglige Tür
b = front('front_pub'); PM = 'fliese' if A else 'lack'; pfeiler(b, PM); gebaelk(b, 'lack', schnitz=not A); kaempfer(b, n=5); kammer(b); DX = -.32
bruestung(b, DX, PX, .84, PM, 'r'); vornglas(b, DX, .45, 1.58, 2.34, -.05); vornglas(b, .52, PX, 1.58, 2.34, -.05)
RE(b, DX, .895, PX, 1.58, -.05, 'aetzglas'); kasten(b, .45, .895, -.08, .52, 2.34, -.01, 'lack', 'hou'); leiste(b, DX, 1.56, PX, 1.60, -.03, -.05, 'lack'); nische(b, -PX, DX, -.36)
xm = (DX - PX) / 2
for x0, x1, g in ((-PX, xm, 1), (xm, DX, 0)):
    ring(b, x0, 0, x1, 2.34, .07, .07, .86, .13, -.36, -.385, 'lack'); RE(b, x0 + .07, .86, x1 - .07, 2.21, -.385, 'aetzglas'); x = x1 - .055 if g else x0 + .03; kasten(b, x, 1.0, -.335, x + .025, 1.26, -.315, 'messing', '')
for s in SCHILDER:   # Schilder und Auslagen: Brett mit Rand bzw. eine Fläche
    b = K.teil('s_' + s, 'eg'); kasten(b, -SB / 2, 0, 0, SB / 2, SHO, .06, 's_' + s, 'h')
for s in AUSLAGEN:
    b = K.teil('a_' + s, 'eg'); RE(b, -AW / 2, 0, AW / 2, AH, .02, 'a_' + s)

# ---------- Bänder ----------
if A:
    # Brüstungsgesims der georgianischen Häuser: Steinband an der Wandkrone, darüber die gemauerte Brüstung mit Abdeckstein
    b = K.teil('sims_georg', 'sims', breite=2.0); b.profil([(0, -.16), (.035, -.16), (.09, -.07), (.09, -.015), (0, .02)], 0, 2.0, 'stuck'); b.profil([(0, ATT - .04), (.05, ATT - .04), (.05, ATT + .035), (-.28, ATT + .045), (-.28, ATT - .3)], 0, 2.0, 'stein')
    # Stuckzeilen: weit ausladendes Kranzgesims auf Zahnschnitt; der Abdeckstein der Brüstung läuft für sich
    b = K.teil('sims_stuck', 'sims', breite=1.2); b.profil([(0, -.50), (.04, -.50), (.07, -.34), (.26, -.30), (.34, -.20), (.34, -.13), (0, -.04)], 0, 1.2, 'stuck')
    for i in range(4):
        x = .15 + i * .3; kasten(b, x - .07, -.44, .03, x + .07, -.295, .22, 'stuck', 'ho')
    b = K.teil('krone_deckstein', 'krone', breite=2.0, reihen=1, rundum=1); b.profil([(0, ATT - .01), (.06, ATT + .01), (.06, ATT + .085), (-.28, ATT + .095), (-.28, ATT - .04)], 0, 2.0, 'stuck')
    # gelbe Vorstadt: Gesims auf paarigen Konsolen, darunter ein rotes Ziegelband
    b = K.teil('sims_gelb', 'sims', breite=1.8); b.profil([(0, -.34), (.02, -.34), (.02, -.20), (.24, -.16), (.29, -.08), (.29, -.03), (0, .03)], 0, 1.8, 'stuck'); b.profil([(0, ATT - .04), (.05, ATT - .04), (.05, ATT + .035), (-.28, ATT + .045), (-.28, ATT - .3)], 0, 1.8, 'stein')
    for x in (.34, .56, 1.24, 1.46):
        q = [(0, -.42), (.06, -.42), (.20, -.155), (0, -.155)]; b.profil(q[:3], x - .045, x + .045, 'stuck'); b.flaeche([(x - .045, y, z) for z, y in q], 'stuck'); b.flaeche([(x + .045, y, z) for z, y in q[::-1]], 'stuck')
    b = K.teil('band_rot', 'band', breite=2.0); b.profil([(0, -.12), (.018, -.12), (.018, .10), (0, .10)], 0, 2.0, 'rotband')
b = K.teil('sims_traufe', 'sims', breite=2.0, traufe=1)   # Traufbrett und gusseiserne Rinne
b.profil([(0, -.19), (.03, -.19), (.03, -.02), (.0, -.0)], 0, 2.0, 'weiss'); b.profil([(.03, -.07), (.09, -.10), (.15, -.07), (.15, -.0), (.03, .0)], 0, 2.0, 'eisen')
b = K.teil('sims_stein', 'sims', breite=2.0, traufe=1)    # Gesimsstein, darauf die Rinne (Schottland, Dorf)
b.profil([(0, -.22), (.03, -.22), (.09, -.13), (.09, -.06), (0, -.04)], 0, 2.0, 'steinw'); b.profil([(.05, -.05), (.12, -.08), (.18, -.05), (.18, -.0), (.05, .0)], 0, 2.0, 'eisen')
if A:
    b = K.teil('band', 'band', breite=2.0); b.profil([(0, -.106), (.03, -.106), (.05, -.07), (.05, .06), (.02, .10), (0, .10)], 0, 2.0, 'stuck')   # Gurtband über dem Erdgeschoss
    # Lichtgraben: Schwelle mit schwarzem Speergitter, dahinter Steinplatten mit dem Rost über dem Kellerfenster
    b = K.teil('sockel_gitter', 'sockel', breite=2.0, boden=1); kasten(b, 0, 0, ZG - .10, 2.0, .15, ZG + .06, 'stein', 'lru'); boden(b, 0, 2.0, .03, 0, ZG - .10, 'stein'); RE(b, 0, 0, 2.0, .30, .025, 'stein'); boden(b, 0, 2.0, .30, 0, .025, 'stein')
    boden(b, .62, 1.38, .036, .06, .52, 'dunkel')
    for i in range(6):
        z = .10 + i * .076; kasten(b, .62, .036, z - .012, 1.38, .055, z + .012, 'eisen', 'hulr')
    gitter(b, (0, ZG - .02), (2.0, ZG - .02), .15, .94, 12, holme=(.07, .86)); kasten(b, .98, .15, ZG - .05, 1.02, .93, ZG + .01, 'eisen', 'u')   # niedriger als die Fensterbänke: das Haussystem unterbricht den Lauf an jeder Öffnung, die tiefer herabreicht, und übrig blieben meterlange Reststücke
    # Durchlaufender Balkon der Stuckzeilen im ersten Stock: Steinplatte auf Konsolen, Gusseisengitter
    b = K.teil('ende_balkon', 'ende', nah=1); b.profil([(0, -.134), (.664, -.134), (.704, -.10), (.704, -.016), (.684, .004), (0, .004)], -.025, .025, 'stuck', enden=True); gitter(b, (0, .03), (0, .64), 0, .98, 4, holme=(.05, .90)); kasten(b, -.022, 0, .618, .022, 1.0, .662, 'eisen', 'u')   # Abschluss an beiden Enden: Stirn der Platte, Gitter zur Wand, Eckpfosten. Ohne ihn stellte das Haussystem ein ganzes Feld quer und die Konsolen durchkreuzten sich
    b = K.teil('lauf_balkon', 'lauf', breite=2.0, ebene=[1], anteil=.8, reihe='tuer', vorn=1, ende=['ende_balkon', 'ende_balkon']); b.profil([(0, -.13), (.66, -.13), (.70, -.10), (.70, -.02), (.68, 0), (0, 0)], 0, 2.0, 'stuck'); gitter(b, (0, .64), (2.0, .64), 0, .98, 11, holme=(.05, .90))
    for x in (.5, 1.5):
        q = [(0, -.46), (.40, -.28), (.58, -.13)]; b.profil(q, x - .055, x + .055, 'stuck'); q = q + [(0, -.13)]; b.flaeche([(x - .055, y, z) for z, y in q], 'stuck'); b.flaeche([(x + .055, y, z) for z, y in q[::-1]], 'stuck')
b = K.teil('sockel_stein', 'sockel', breite=2.0, boden=1); b.profil([(0, 0), (.05, 0), (.05, .42), (.02, .46), (0, .46)], 0, 2.0, 'steinw')
if not A:
    b = K.teil('sockel_farbe', 'sockel', breite=2.0, boden=1); b.profil([(0, 0), (.024, 0), (.024, .52), (0, .54)], 0, 2.0, 'putzfarbe')   # Irland: gestrichener Sockel in der zweiten Farbe
    b = K.teil('sockel_garten', 'sockel', breite=3.0, boden=1)   # Dorf: Beet vor der Wand, davor eine niedrige Trockenmauer
    kasten(b, 0, 0, ZM - .26, 3.0, .52, ZM, 'mauer', 'u'); boden(b, 0, 3.0, .10, 0, ZM - .26, 'erde')   # auch an den Enden zu: dort sah man hinein, wo die Mauer an einer Tür oder am Nachbarhaus aufhört
    for i in range(3):   # Decksteine
        kasten(b, i + .01, .52, ZM - .28, i + .985, .59 + (i % 2) * .02, ZM + .02, 'steinw', 'u')
    b.meta['pflanzen'] = [['kasten_bunt', .72, -.10, .20, 1.05, 0], ['kugel', 1.55, .07, .38, .62, 0], ['kasten_rosa', 2.36, -.10, .20, .95, 0]]   # Kästen stecken in der Erde, nur die Blüten schauen heraus
    # Eckquader aus Putz in der zweiten Farbe: abwechselnd lang und kurz
    b = K.teil('ecke_quader', 'ecke')
    for i in range(6):
        w = .42 if i % 2 else .28; kasten(b, -.21, .02 + i * .53, 0, -.21 + w, .51 + i * .53, .045, 'putzfarbe', 'h')

# ---------- Krone: schottischer Treppengiebel über der Traufe, mit Fenster und Kamin auf der Spitze, dahinter ein kleines Querdach ----------
if A:
    BK, GW, NS, SH = 9.0, 1.7, 6, .37; b = K.teil('krone_stufen', 'krone', breite=BK, gleich=1, gewicht=1); m_ = BK / 2; spitze = NS * SH
    b.meta['kern'] = [[round(x, 3), round(y, 3)] for x, y in ((m_, 0), (m_ + GW, 0), (m_ + GW, SH), (m_ + .40, spitze), (m_ + .36, spitze + 1.4), (m_ - .36, spitze + 1.4), (m_ - .40, spitze), (m_ - GW, SH), (m_ - GW, 0))]; b.meta['kernton'] = 'wand'   # ohne den Umriss verlor der Giebel in der Ferne seinen Kamin
    for i in range(NS):
        w = GW - i * .26; kasten(b, BK / 2 - w, i * SH, -.42, BK / 2 + w, (i + 1) * SH, 0, 'steinw', 'uo' if i < NS - 1 else 'u')
        if i < NS - 1:
            for s in (-1, 1):   # Abdeckplatte jeder Stufe
                xa, xb = sorted((BK / 2 + s * (w - .27), BK / 2 + s * (w + .04))); kasten(b, xa, (i + 1) * SH, -.45, xb, (i + 1) * SH + .05, .03, 'steinw')
    LKr = [(BK / 2 - .3, .35), (BK / 2 + .3, .35), (BK / 2 + .3, 1.35), (BK / 2 - .3, 1.35)]; b.zug([(.12, .0), (.12, .025), (0, .025), (0, .004)], LKr, 'steinw'); RE(b, BK / 2 - .3, .35, BK / 2 + .3, 1.35, .004, 'glas'); leiste(b, BK / 2 - .3, .83, BK / 2 + .3, .87, .020, .004, 'weiss'); leiste(b, BK / 2 - .015, .35, BK / 2 + .015, 1.35, .014, .004, 'weiss')
    YK = NS * SH; kasten(b, BK / 2 - .36, YK, -.42, BK / 2 + .36, YK + .95, 0, 'steinw', 'u'); kasten(b, BK / 2 - .41, YK + .95, -.47, BK / 2 + .41, YK + 1.05, .05, 'steinw')
    for x in (-.2, .2):
        b.dreh([(.12, 0), (.085, .42), (.10, .48), (.0, .47)], BK / 2 + x, -.21, 6, 'ton', y0=YK + 1.05)
    for s in (-1, 1):   # das Querdach liegt dicht unter den Stufen und läuft ins Hauptdach
        q = [(BK / 2 + s * (GW + .02), .05, -.3), (BK / 2, YK - .02, -.3), (BK / 2, YK - .02, -3.6), (BK / 2 + s * (GW + .02), .05, -3.6)]; b.viereck(*(q if s < 0 else q[::-1]), 'schiefer')


# ---------- Dach ----------
def topf(b, x, z, y, h, mat='ton'):
    b.dreh([(.125, 0), (.10, h), (.0, h - .015)], x, z, 6, mat, y0=y)


def kamin(b, mat, bx, bz, h, nz, nx=1, kranz=None, fuss=-.8, topfmat='ton'):
    """Kaminkopf: Schaft, zwei auskragende Schichten, Töpfe in Reihen"""
    kranz = kranz or mat; kasten(b, -bx / 2, fuss, -bz / 2, bx / 2, h, bz / 2, mat, 'uo'); kasten(b, -bx / 2 - .045, h, -bz / 2 - .045, bx / 2 + .045, h + .09, bz / 2 + .045, kranz, 'o'); kasten(b, -bx / 2 - .09, h + .09, -bz / 2 - .09, bx / 2 + .09, h + .17, bz / 2 + .09, kranz)
    for i in range(nz):
        for j in range(nx):
            topf(b, (j + .5) * bx / nx - bx / 2, (i + .5) * bz / nz - bz / 2, h + .17, (.44, .58, .40, .64, .46, .52)[(i + j * 3) % 6] * (1 if topfmat == 'ton' else .6), topfmat)


def gaube(name, mat, W, H, dachmat, sturz, **kw):
    """Gaube mit Satteldach: Wangen, Schiebefenster oder Flügel, Dach mit Dicke und Überstand"""
    b = K.teil(name, 'dach', art='gaube', dachton=1, kern=[[-W / 2 - .14, 0], [W / 2 + .14, 0], [W / 2 + .14, H + .32], [0, H + .32 + (W / 2 + .14) * .9], [-W / 2 - .14, H + .32]], **kw); X, Y, G, Z0 = W / 2 + .14, .22 + H + .10, (W / 2 + .14) * .9, -2.95
    wange(b, -X, -.6, Y, Z0, 0, mat, -1); wange(b, X, -.6, Y, Z0, 0, mat, 1); RE(b, -X, -.6, X, .22, 0, mat); RE(b, -X, .22, -W / 2, Y, 0, mat); RE(b, W / 2, .22, X, Y, 0, mat); RE(b, -W / 2, .22 + H, W / 2, Y, 0, mat); b.flaeche([(-X, Y, 0), (X, Y, 0), (0, Y + G, 0)], mat)
    if sturz == 'sash':
        sash(b, -W / 2, W / 2, .22, .22 + H, -.0, nx=2, no=1, nu=1)
    else:
        fluegel(b, -W / 2, W / 2, .22, .22 + H, -.0, 2, 2)
    U = X + .12; YU = Y - .12 * .9
    for s in (-1, 1):
        q = [(s * U, YU + .06, .14), (0, Y + G + .06, .14), (0, Y + G + .06, Z0), (s * U, YU + .06, Z0)]; b.viereck(*(q if s < 0 else q[::-1]), dachmat); q = [(s * U, YU - .02, .14), (0, Y + G - .02, .14), (0, Y + G - .02, Z0), (s * U, YU - .02, Z0)]; b.viereck(*(q[::-1] if s < 0 else q), 'weiss' if A else 'balken')
        q = [(s * U, YU - .02, .14), (0, Y + G - .02, .14), (0, Y + G + .06, .14), (s * U, YU + .06, .14)]; b.viereck(*(q if s < 0 else q[::-1]), 'weiss' if A else 'balkenq'); wange(b, s * U, YU - .02, YU + .06, Z0, .14, 'weiss' if A else 'balkenq', s)
    return b


if A:
    b = K.teil('dach_kamin_rot', 'dach', art='kamin', brandwand=1, gewicht=2, kernton='#80594a'); kamin(b, 'rotz', .50, 1.5, 1.35, 4)          # auf der Brandwand zwischen zwei Häusern
    b = K.teil('dach_kamin_stock', 'dach', art='kamin', nur='flach', gewicht=2, kernton='#94835f'); kamin(b, 'stock', .62, 1.6, 2.05, 4, fuss=-.1)       # hinter der Brüstung der gelben Häuser
    b = K.teil('dach_kamin_stein', 'dach', art='kamin', brandwand=1, gewicht=2); b.meta['kernton'] = '#938b7e'; kamin(b, 'steinw', .56, 1.5, 1.35, 4)      # schottischer Haustein
    b = K.teil('dach_kamin_putz', 'dach', art='kamin', nur='flach', gewicht=2); b.meta['kernton'] = '#c9c1b1'; kamin(b, 'stuck', .62, 1.6, 2.05, 4, fuss=-.1)        # verputzt, für die Stuckzeilen
    gaube('dach_gaube', 'blei', .98, 1.10, 'schiefer', 'sash')
else:
    b = K.teil('dach_kamin_putz', 'dach', art='kamin', brandwand=1, gewicht=2); b.meta['kernton'] = '#c4bfb2'; kamin(b, 'stuck', .52, 1.1, 1.05, 3)
    b = K.teil('dach_kamin_stein', 'dach', art='kamin', brandwand=1, gewicht=2); b.meta['kernton'] = 'wand'; kamin(b, 'mauer', .74, 1.25, 1.2, 2, kranz='steinw', topfmat='steinw')   # breiter Block aus dem Stein des Hauses, niedrige Köpfe
    gaube('dach_gaube', 'schiefer', .98, 1.05, 'schiefer', 'sash'); gaube('dach_gaube_stein', 'steinw', .80, .86, 'steindach', 'fluegel', kernton='wand')

# ---------- Anbauten ----------
b = K.teil('anbau_laterne', 'anbau', hoehe=2.65, anteil=.05, vorn=1)   # schwarze Laterne am Wandarm
stange(b, (0, 0, 0), (0, 0, .42), .028, 'eisen'); stange(b, (0, -.24, 0), (0, 0, .36), .02, 'eisen'); kasten(b, -.05, -.28, 0, .05, .05, .02, 'eisen', 'h')
dreh(b, [(.0, -.42), (.05, -.40), (.11, -.14)], 0, .40, 6, 'glas'); dreh(b, [(.0, -.15), (.14, -.13), (.05, -.02), (.0, .05)], 0, .40, 6, 'eisen')
b = K.teil('anbau_rohr', 'anbau', platz='rand', dehnen=1, anteil=.9); b.dreh([(.038, 0), (.038, 9.9), (0, 9.91)], 0, .07, 6, 'eisen')   # gusseisernes Fallrohr
for y in (.9, 3.4, 6.0, 8.6):
    kasten(b, -.065, y, 0, .065, y + .04, .135, 'eisen', 'h')
for n_, art_ in (('anbau_blumen', 'kasten_rot'), ('anbau_blumen_b', 'kasten_bunt')):   # Blumenkasten auf der Fensterbank: hier nur die beiden Halter, Kasten und Blumen sind echte Pflanzen aus dem Flora-Paket
    b = K.teil(n_, 'anbau', platz='fenster', hoehe=.012, anteil=.12, geschosse='eg'); b.meta['pflanzen'] = [[art_, 0, .012, .01, .84, 0]]
    for x in (-.27, .27):
        kasten(b, x - .013, 0, .0, x + .013, .012, .215, 'eisen', 'hu'); kasten(b, x - .013, 0, .203, x + .013, .10, .215, 'eisen', 'u')
XA = BS / 2 - .30
b = K.teil('x_ampel', 'eg')   # Arme und Ketten der Blumenampeln an beiden Pfeilern mancher Wirtshäuser, unter den Konsolen; die Körbe hängen als echte Pflanzen daran
for s in (-1, 1):
    x = s * XA; stange(b, (x, 2.66, .06), (x, 2.66, .44), .024, 'eisen'); stange(b, (x, 2.44, .38), (x, 2.66, .38), .010, 'eisen')
b = K.teil('anbau_markise', 'anbau', platz='mitte', dehnen=1, anteil=.35, vorn=1, fern=1, an=['laden'])   # Markise unter dem Schild, Arme an den Pfeilern
MW, MZ, Y0, Y1 = PX + .02, 1.0, 2.74, 2.36
for um in (0, 1):
    for q in ([(-MW, Y1, MZ), (MW, Y1, MZ), (MW, Y0, .10), (-MW, Y0, .10)], [(-MW, Y1 - .15, MZ), (MW, Y1 - .15, MZ), (MW, Y1, MZ), (-MW, Y1, MZ)]):
        b.viereck(*(q[::-1] if um else q), 'markise')
kasten(b, -MW, Y0 - .05, .07, MW, Y0 + .04, .14, 'lack', '')
for x in (-MW + .03, MW - .03):
    stange(b, (x, 1.98, .08), (x, Y1 + .01, MZ - .02), .022, 'eisen')
if A:
    for s in SCHILDER:   # Wirtshausschild am Eisenarm: jedes Haus trägt sein eigenes Bild
        if s.startswith('pub'):
            b = K.teil('x_zeichen_' + s, 'anbau', versatz=(BS / 2 - .23, 1.62, 0.)); x = 0.   # der Versatz hebt das Schild beim Zusammensetzen über das Gesims an den Rand der Front: davor verdeckte es den Namen des Wirtshauses
            stange(b, (x, 3.04, .0), (x, 3.04, .96), .03, 'eisen'); stange(b, (x, 3.42, .0), (x, 3.06, .80), .016, 'eisen'); kasten(b, x - .05, 2.98, .0, x + .05, 3.48, .02, 'eisen', 'h'); b.viereck((x + .02, 2.18, .88), (x + .02, 2.18, .26), (x + .02, 2.95, .26), (x + .02, 2.95, .88), 'z_' + s); b.viereck((x - .02, 2.18, .26), (x - .02, 2.18, .88), (x - .02, 2.95, .88), (x - .02, 2.95, .26), 'z_' + s)
            for y0, y1 in ((2.13, 2.18), (2.95, 3.0)):
                kasten(b, x - .035, y0, .23, x + .035, y1, .91, 'eisen')
            for z0, z1 in ((.23, .26), (.88, .91)):
                kasten(b, x - .035, 2.18, z0, x + .035, 2.95, z1, 'eisen', 'ou')
    b = K.teil('anbau_plakette', 'anbau', platz='grenze', hoehe=2.0, anteil=.12, geschosse='eg', einmal=1, vorn=1); n = 36   # blaue Gedenktafel neben der Haustür
    p = [(.24 * math.cos(t), .24 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; b.flaeche([(x, y, .025) for x, y in p], 'plakette')
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        b.viereck((x0, y0, 0), (x1, y1, 0), (x1, y1, .025), (x0, y0, .025), 'blei')
b = K.teil('anbau_alarm', 'anbau', hoehe=2.45, anteil=.05, geschosse='og'); kasten(b, -.11, 0, 0, .11, .26, .07, 'plastik', 'h'); RE(b, -.07, .05, .07, .12, .076, 'eisen')
b = K.teil('anbau_schuessel', 'anbau', platz='grenze', hoehe=2.3, anteil=.08, geschosse='og', vorn=-1)   # Satellitenschüssel, nie zur Straße
stange(b, (0, 0, 0), (0, .05, .22), .035, 'eisen'); n = 20; ri = [(.26 * math.cos(t) * .92, .12 + .30 * math.sin(t), .30 + .26 * math.cos(t) * .38) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
for i in range(n):
    b.flaeche([ri[i], ri[(i + 1) % n], (.02, .12, .24)], 'plastik'); b.flaeche([ri[(i + 1) % n], ri[i], (.02, .12, .24)], 'plastik')
stange(b, (.02, -.16, .30), (.16, .10, .56), .018, 'eisen')


# ---------- Kachelbare Flächen ----------
def verwaschen(x, r):
    """Weichzeichner, der am Rand umläuft: die Kachel bleibt nahtlos"""
    n = x.shape[0]; f = np.fft.fftfreq(n); g = np.exp(-2 * (math.pi * r * n) ** 2 * (f[:, None] ** 2 + f[None, :x.shape[1]] ** 2)); return np.real(np.fft.ifft2(np.fft.fft2(x, axes=(0, 1)) * (g[:, :, None] if x.ndim == 3 else g), axes=(0, 1))).astype(np.float32)


def kachel(schluessel, tex, breite, hell=None, farbe=(1, 1, 1), orm=False, n=1024, nn=None, fugen=None, ruhig=0., bunt=1., weiss=None, relief=1., rau=0., kontrast=1.):
    """Wie Bausatz.kachel, aber unter eigenem Dateinamen (london_k_<schlüssel>) und mit Farbstich.
    fugen = (Schichthöhe, Fugenbreite, Tiefe) in Metern zieht waagrechte Nuten ins Bild und ins Relief (Stuck-Erdgeschoss); ruhig: nimmt auffallende Steine zurück, die sich sonst alle paar Meter wiederholen;
    bunt: Sättigung; weiss = (Deckkraft, Farbe): gekalkt; relief: Stärke der Normalen; rau: kleinste Rauheit; kontrast: unter 1 rücken helle Fugen und dunkle Steine zusammen"""
    if REGELN or PROBE:
        return
    def hol(karte, daten, m=n):
        p = K._tex(tex, karte)
        return lade(p, m, daten)[:, :, :3] if p else None
    lin = von_srgb(hol('color', False)); mittel = lin.reshape(-1, 3).mean(0)
    if ruhig:
        lin = lin * (mittel / np.maximum(verwaschen(lin, .035), .01)) ** ruhig
    if kontrast != 1:
        g = np.maximum(lin.mean(2, keepdims=True), .004); lin = lin * (g / g.mean()) ** (kontrast - 1)
    if bunt != 1:
        g = lin.mean(2, keepdims=True); lin = g + (lin - g) * bunt
    if hell:
        lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell
    lin = lin * np.array(farbe, np.float32)
    if weiss:
        g = lin.mean(2, keepdims=True) / lin.mean(); lin = np.array(weiss[1], np.float32) * (1 - weiss[0] + weiss[0] * np.clip(g, .3, 1.3)) * np.ones(3, np.float32)
    nm = hol('normal', True, nn or n)
    if nm is not None and relief != 1:
        v = nm * 2 - 1; v[:, :, :2] *= relief; nm = v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5
    if fugen:
        def nut(m):
            y = (np.arange(m) + .5) / m * breite
            d = np.abs((y / fugen[0] + .5) % 1 - .5) * fugen[0]            # Abstand zur nächsten Fuge
            return np.clip(1 - d / (fugen[1] / 2), 0, 1), y
        g, _ = nut(n)
        lin = lin * (1 - .5 * g ** 1.5)[:, None, None]
        if nm is not None:
            g, y = nut(nm.shape[0]); steig = np.gradient(-fugen[2] * g, y)   # Steigung der Oberfläche nach oben
            v = nm * 2 - 1; v[:, :, 1] += (-steig * 1.2)[:, None]; nm = v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5
    c = nach_srgb(np.clip(lin, 0, 1)); d = 'london_k_' + schluessel
    schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86)
    e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
    if nm is not None:
        schreibe(os.path.join(K.aus, d + '_n.webp'), nm, 92); e['n'] = d + '_n.webp'
    if orm:
        o = np.ones((n, n, 3), np.float32)
        for i, karte in enumerate(('ao', 'rough')):
            x = hol(karte, True)
            if x is not None:
                o[:, :, i] = x[:, :, 0]
        o[:, :, 1] = np.maximum(o[:, :, 1], rau); o[:, :, 2] = 0
        schreibe(os.path.join(K.aus, d + '_orm.webp'), o, 90); e['orm'] = d + '_orm.webp'
    K.kacheln[schluessel] = e


def teilt(schluessel, von, breite, n=True):
    """Kachel, die der andere Teilsatz geschrieben hat; oder dieselben Normalen zu einem anderen Bild"""
    K.kacheln[schluessel] = {'c': von + '_c.webp', 'c_k': von + '_c_k.webp', 'breite': breite, **({'n': von + '_n.webp'} if n else {})}


if not PROBE and A:
    kachel('stock', 'yellow_brick', 2.0, ruhig=.5, farbe=(1.62, 1.65, 1.30))                               # gelber Londoner Ziegel mit Ruß
    kachel('rot', 'Bricks101', 2.0, farbe=(.85, .615, .585), ruhig=.2, kontrast=1.3)             # roter Ziegel, etwas dunkler und weniger orange als im Foto
    kachel('putz', 'Plaster001', 2.0, hell=.84, nn=512, relief=.35, kontrast=.45)                          # glatter gestrichener Stuck
    kachel('rustika', 'Plaster001', 2.0, hell=.84, nn=512, relief=.35, kontrast=.45, fugen=(1 / 3, .034, .014))   # derselbe Stuck mit Bandfugen fürs Erdgeschoss
    kachel('sandstein', 'sandstone_blocks_05', 2.1, hell=.80, ruhig=.7, relief=.75, kontrast=.85)          # bossierte Sandsteinquader
    kachel('quader', 'sandstone_blocks_08', 1.5, hell=.80, ruhig=.4)             # glatte Sandsteinquader (Edinburgh New Town): Schichten von 30 cm
    kachel('schiefer', 'grey_roof_tiles_02', 1.5, orm=True, relief=.7, rau=.82)
elif not PROBE:
    kachel('kalkstein', 'yellow_stone_wall', 2.6, hell=.80, ruhig=.85, bunt=.55)                      # lagerhaftes Bruchsteinmauerwerk aus Kalkstein
    kachel('gekalkt', 'yellow_stone_wall', 2.6, hell=.80, ruhig=.85, weiss=(.20, (.80, .785, .74)), nn=512, relief=.8)   # dieselbe Mauer weiß gekalkt
    kachel('grau', 'castle_wall_slates', 2.4, hell=.55, ruhig=.8, bunt=.45, kontrast=.42, farbe=(1.03, 1., .92))                           # grauer Bruchstein
    kachel('steindach', 'roof_slates_02', 3.0, orm=True, ruhig=.6, rau=.82, relief=.8)
    teilt('putz', 'london_k_putz', 2.0); teilt('rot', 'london_k_rot', 2.0); teilt('schiefer', 'london_k_schiefer', 1.5); K.kacheln['schiefer']['orm'] = 'london_k_schiefer_orm.webp'

# ---------- Farben und Wandarten ----------
TUER_F = ['#0d0d0f', '#101a33', '#12301f', '#6d1519', '#0d0d0f', '#1d3f5e', '#3b1420', '#54707d', '#16202a', '#0d0d0f', '#5e6f5c', '#2b2d33']   # Haustüren: Schwarz, Marine, Flaschengrün, Dunkelrot, Petrol, Weinrot, Taubenblau, Salbei
LADEN_F = ['#0d0d0f', '#12301f', '#101a33', '#5a1218', '#2a2d30', '#1f3d4a', '#3b1420', '#33402a', '#c9c2b0', '#5b7280']
STOCK_F = ['#ffffff', '#f3ebe0', '#e6dccf', '#fff6e8', '#dcd2c6', '#f0e6d6']                                          # Ziegel bleiben in ihrer Farbe: nur etwas heller, dunkler, rußiger
ROT_F = ['#ffffff', '#f0ebe5', '#e2ddd6', '#faf4ea', '#d6d0c8']                                                     # neutral getönt: ein rosa Stich färbt sonst Bänder und Erker mit
WEISS_F = ['#f4e8d6', '#efe1cb', '#f7eee0', '#e9d9be', '#f2e4cf', '#ecdec8']   # wärmer, als der Anstrich gemeint ist: das Himmelslicht zieht ihn ins Grünliche (gemessen am Chester Gate)
RUSTIKA = {'name': 'rustika', 'kachel': 'rustika', 'nur': 'eg', 'abplatzen': 0, 'feucht': .3, 'algen': .08, 'flecken': .2}
ZIEGEL = lambda name, kach, farben, gew, **mehr: {'name': name, 'kachel': kach, 'abplatzen': 0, 'feucht': .3, 'algen': .06, 'flecken': .35, 'gewicht': gew, 'farben': farben, **mehr}
STUFE = {'name': 'stufe', 'kachel': 'putz', 'gewicht': 0, 'farben': ['#b9b2a5']}   # nur für Stufen und Podeste des Haussystems, sonst wären sie aus Ziegeln
FLACH = lambda kamine, farbe='#8f9299': {'form': 'flach', 'neigung': 2, 'ueberstand': 0, 'kachel': 'schiefer', 'farbe': farbe, 'kamine': kamine, 'attika': ATT}
SATTEL = lambda neigung, kachel_, farbe, kamine, ue=.2, **mehr: {'form': 'sattel', 'neigung': neigung, 'ueberstand': ue, 'kachel': kachel_, 'farbe': farbe, 'kamine': kamine, 'brandmauer': .35, 'rinne': '#23262a', **mehr}
K.regeln = {}


if PROBE:
    pruefen(K, a, SATZ)
ALLE = '_alle_%s' % NAME   # alle Teile mit ihren Angaben und Netzen, wie sie aus dem Backen kommen: Vorlage der Spielarten, wird nicht ausgeliefert
K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))   # Hohe Teile zuerst: so füllt das Regal der flachen Fernstufe seine Reihen besser


AMPELN = ('pub_reiher', 'pub_puca')
GESCHAEFTE = [(s if s.startswith('pub') else 'laden_' + s, 'front_' + f, 'a_' + (w or 'stube'), 's_' + s, (['x_zeichen_' + s] if A and s.startswith('pub') else []) + (['x_ampel'] if s in AMPELN else []), {'gewicht': g, 'vorn': 1, **({'pflanzen': [['ampel_rot', v * XA, 2.45, .38, .85, 0] for v in (-1, 1)]} if s in AMPELN else {})}) for s, (f, w, g) in LAEDEN.items()]
JS, NETZE = lade_vorlage(K, ALLE) if REGELN else backe_mit_laeden(K, ALLE, GESCHAEFTE, FRONT, ('front_', 's_', 'a_', 'x_'), YS)

# ---------- Spielarten: dieselben Teile und Bilder, andere Auswahl, Gewichte und Regeln ----------
T = lambda name, **anders: (name, anders)
ALS_EG = lambda name, sitz, gew, **mehr: T(name, rolle='eg', art='fenster', sitz=sitz, gewicht=gew, **{'familie': None, 'edel': None, 'ab': None, 'bis': None, **mehr})
LADEN = lambda *k, f=1.: [T(x if x.startswith('pub') else 'laden_' + x, gewicht=round(LAEDEN[x][2] * f, 2)) for x in k]
MARKISE = lambda *k, **mehr: T('anbau_markise', an=['laden_' + x for x in k], **mehr)

if A:
    spielart(K, JS, NETZE, 'london', [T('og_sash'), T('og_hoch'), T('dg_sash'), T('og_stuck', gewicht=1.2), T('eg_sash'), T('eg_tuer_georg', gewicht=2), T('eg_tuer_gelb', gewicht=.8), T('sims_georg'), T('band'), T('sockel_gitter'),
        T('dach_kamin_stock'), T('anbau_laterne', anteil=.04), T('anbau_rohr'), T('anbau_blumen', anteil=.1), T('anbau_alarm', anteil=.03), T('anbau_plakette')], {
        'feld': [2.15, 2.9], 'geschoss': 3.35, 'erdgeschoss': 3.8, 'rand': .5,
        'wand': ZIEGEL('stock', 'stock', STOCK_F, 3, eg='rustika', egAnteil=.6), 'waende': [ZIEGEL('stock2', 'stock', ['#cdc6bc', '#c2b6a6', '#d6cdc0'], 1, eg='rustika', egAnteil=.5), {**RUSTIKA, 'farben': WEISS_F}],
        'farben': {'wand': ['#ffffff'], 'akzent': TUER_F}, 'dach': FLACH(1.6), 'haus': {'breite': [5.4, 7.6], 'traufsprung': .35},
        'balkon': 0, 'edel': .85, 'band': .8, 'baender': 'eg', 'dg': .8, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 16, 'mitte': .1, 'wand': 2.6}, 'hof': {'fenster': .7}}, ['stock', 'rustika', 'schiefer'])

    spielart(K, JS, NETZE, 'london_stuck', [T('og_stuck'), T('og_tuer'), T('dg_stuck'), T('eg_sash'), T('eg_tuer_portikus'), T('eg_tuer_stuck'), T('sims_stuck'), T('krone_deckstein'), T('band'), T('sockel_gitter'), T('lauf_balkon'), T('ende_balkon'), T('dach_kamin_putz'),
        T('anbau_laterne', anteil=.03), T('anbau_rohr', anteil=.6), T('anbau_blumen', anteil=.08), T('anbau_plakette', anteil=.08)], {
        'feld': [2.65, 3.4], 'geschoss': 3.5, 'erdgeschoss': 3.9, 'rand': .5,
        'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .15, 'algen': .02, 'flecken': .1, 'eg': 'rustika'}, 'waende': [RUSTIKA],
        'farben': {'wand': WEISS_F + ['#f1eee4', '#e6ddd0', '#eceae0', '#efe2d6'], 'akzent': ['#0d0d0f', '#0d0d0f', '#0d0d0f', '#101a33', '#12301f', '#16202a', '#6d1519']},
        'dach': FLACH(1.3, '#9a9da3'), 'haus': {'breite': [6.5, 9.5], 'traufsprung': .2}, 'balkon': 0, 'edel': .9, 'band': .9, 'baender': 'eg', 'dg': .9, 'krone': 1, 'symmetrie': 0,
        'tueren': {'abstand': 18, 'mitte': .1, 'wand': 3.0}, 'hof': {'fenster': .7}}, ['putz', 'rustika', 'schiefer'])

    # Viktorianische Reihenhäuser aus rotem Ziegel: niedrige mit Erker über zwei Geschosse und Schieferdach; ab fünf Geschossen Mietshäuser mit georgianischen Fenstern
    spielart(K, JS, NETZE, 'london_rot', [T('og_vikt', bis=4), T('dg_vikt'), T('og_gelb', ab=5), ALS_EG('og_vikt', .95, 3), T('eg_tuer_vikt'), T('erker'), T('erkerdach'), T('sims_traufe'), T('band'), T('dach_kamin_rot'), T('dach_gaube'),
        T('anbau_rohr'), T('anbau_schuessel'), T('anbau_alarm'), T('anbau_blumen', anteil=.08)], {
        'feld': [1.95, 2.9], 'geschoss': 3.1, 'erdgeschoss': 3.45, 'rand': .32, 'wand': ZIEGEL('rot', 'rot', ROT_F, 2), 'waende': [ZIEGEL('rot2', 'rot', ['#f4eee6', '#ddd7cf', '#e8e2da'], 1), STUFE],
        'farben': {'wand': ['#ffffff'], 'akzent': TUER_F}, 'dach': SATTEL(36, 'schiefer', '#aeb2ba', 1.5, gauben={'anteil': .2, 'abstand': 5, 'hoch': .3}), 'haus': {'breite': [4.8, 6.2], 'traufsprung': .25},
        'erker': {'anteil': .85, 'von': 0, 'bis': 1, 'spalte': 'seite'}, 'balkon': 0, 'edel': 0, 'band': .35, 'dg': .8, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 13, 'mitte': 0, 'wand': 2.4}, 'hof': {'fenster': .7}}, ['rot', 'schiefer', 'putz'])

    # Londoner Vorstadt aus gelbem Ziegel: rote Segmentbögen und Bänder, Erker nur im Erdgeschoss mit eigener Brüstung, Konsolgesims, Dach hinter der Brüstung
    spielart(K, JS, NETZE, 'london_gelb', [T('og_gelb'), T('eg_gelb'), T('eg_tuer_gelb'), T('eg_tuer_vikt', gewicht=.6), T('erker'), T('erkerdach_flach'), T('sims_gelb'), T('band_rot'), T('dach_kamin_stock'),
        T('anbau_rohr'), T('anbau_schuessel'), T('anbau_alarm', anteil=.04), T('anbau_blumen_b', anteil=.1)], {
        'feld': [1.95, 2.8], 'geschoss': 3.15, 'erdgeschoss': 3.5, 'rand': .4, 'wand': ZIEGEL('stock', 'stock', STOCK_F, 2), 'waende': [ZIEGEL('stock2', 'stock', ['#efe4d2', '#e2d6c4', '#f6ecda'], 1), STUFE],
        'farben': {'wand': ['#ffffff'], 'akzent': TUER_F}, 'dach': FLACH(1.4, '#a2a5ab'), 'haus': {'breite': [5.6, 7.2], 'traufsprung': .12},
        'erker': {'anteil': .6, 'von': 0, 'bis': 0, 'spalte': 'seite'}, 'balkon': 0, 'edel': 0, 'band': .85, 'baender': 'alle', 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 14, 'mitte': 0, 'wand': 2.4}, 'hof': {'fenster': .7}}, ['stock', 'schiefer', 'putz'])

    spielart(K, JS, NETZE, 'london_laden', [T('og_sash'), T('og_vikt'), T('og_stuck'), T('og_gelb', gewicht=2.5), *LADEN(*LAEDEN), T('eg_sash', vorn=-1), T('eg_tuer_gelb', gewicht=.5), T('sims_georg'), T('dach_kamin_stock', waende=['stock', 'putz']), T('dach_kamin_rot', waende=['rot'], brandwand=None, nur='flach'),
        MARKISE('baecker', 'obst', 'blumen'), T('anbau_laterne', anteil=.04), T('anbau_rohr'), T('anbau_alarm', anteil=.08)], {
        'feld': [3.0, 3.8], 'geschoss': 3.4, 'erdgeschoss': 3.75, 'rand': .3,
        'wand': ZIEGEL('stock', 'stock', STOCK_F, 2.2, familien=['georg', 'vikt', 'stuck']),
        'waende': [ZIEGEL('rot', 'rot', ROT_F, 1.6, familien=['vikt', 'gelb']), {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .2, 'algen': .04, 'flecken': .2, 'gewicht': 1, 'farben': WEISS_F + ['#d9d2c2', '#cfd6d8', '#e6d3b8'], 'familien': ['stuck']}],
        'farben': {'wand': ['#ffffff'], 'akzent': LADEN_F}, 'dach': FLACH(1.3), 'haus': {'breite': [6.4, 10.8], 'traufsprung': 1.4}, 'balkon': 0, 'edel': 0, 'band': 0, 'dg': .4, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 22, 'mitte': 0, 'wand': 2.6}, 'hof': {'fenster': .7}}, ['stock', 'rot', 'putz', 'schiefer'])

    spielart(K, JS, NETZE, 'london_schott', [T('og_rand'), T('og_rand2'), ALS_EG('og_rand', 1.05, 4), ALS_EG('og_rand2', 1.05, 1.5), *LADEN('baecker', 'buch', 'apotheke', 'wein', 'schneider', 'pub_distel', f=.2), T('eg_tuer_stein'), T('erker_stein'), T('erkerdach'),
        T('sims_stein'), T('band'), T('sockel_stein'), T('krone_stufen'), T('dach_kamin_stein'), T('dach_gaube'), T('anbau_rohr'), T('anbau_laterne', anteil=.03), T('anbau_alarm', anteil=.03)], {
        'feld': [2.4, 3.2], 'geschoss': 3.35, 'erdgeschoss': 3.75, 'rand': .5,
        'wand': {'name': 'sandstein', 'kachel': 'sandstein', 'abplatzen': 0, 'feucht': .5, 'algen': .06, 'flecken': .3, 'laufspuren': 1, 'gewicht': 1.4}, 'waende': [{'name': 'quader', 'kachel': 'quader', 'abplatzen': 0, 'feucht': .5, 'algen': .06, 'flecken': .3, 'laufspuren': 1, 'gewicht': 1.6}],
        'farben': {'wand': ['#a3988a', '#93887a', '#b0a28d', '#857b70', '#9d9082', '#776f66', '#b5a68e', '#83665a'], 'akzent': ['#101a33', '#3b1420', '#12301f', '#0d0d0f', '#5a1218', '#1f3d4a']},
        'dach': SATTEL(40, 'schiefer', '#9da1a8', 1.8, ue=.1, gauben={'anteil': .25, 'abstand': 5.5, 'hoch': .3}), 'haus': {'breite': [8, 13], 'traufsprung': .5}, 'erker': {'anteil': .4, 'von': 0, 'bis': 2, 'spalte': 'seite'},
        'balkon': 0, 'edel': 0, 'band': .5, 'dg': 0, 'krone': .4, 'symmetrie': .2, 'tueren': {'abstand': 10, 'mitte': .2, 'wand': 2.6}, 'hof': {'fenster': .75}}, ['sandstein', 'quader', 'schiefer'])
else:
    KRAFT = ['#101a33', '#7a1418', '#12301f', '#0d0d0f', '#1f4e6b', '#5a1f3a', '#8f3f1c', '#1f5a3c', '#e8e4d6', '#2b3a72']   # kräftige Farben für Rahmen, Sockel, Ecken und Läden
    spielart(K, JS, NETZE, 'london_irland', [T('og_irl'), T('og_irl2'), T('og_haus', ab=3), ALS_EG('og_irl', .95, 3, bis=4), ALS_EG('og_haus', 1.0, 3, ab=3), *LADEN(*LAEDEN, f=1.2), T('eg_tuer_irl'), T('eg_tuer_haus', ab=3), T('sims_traufe'), T('sockel_farbe', waende=['putz']), T('ecke_quader', waende=['putz']),
        T('dach_kamin_putz', waende=['putz']), T('dach_kamin_stein', waende=['rot']), T('dach_gaube'), MARKISE('baecker', 'obst', anteil=.2), T('anbau_laterne', anteil=.03), T('anbau_blumen', anteil=.07), T('anbau_blumen_b', anteil=.07), T('anbau_rohr'), T('anbau_schuessel')], {
        'feld': [2.4, 3.3], 'geschoss': 3.05, 'erdgeschoss': 3.6, 'rand': .4,
        'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .3, 'algen': .1, 'flecken': .1, 'gewicht': 4, 'bis': 4}, 'waende': [ZIEGEL('rot', 'rot', ['#efeae3', '#e2ddd6', '#d6d0c8'], 1, ab=4, familien=['haus'])],
        'farben': {'wand': ['#e3c25f', '#c4705c', '#7ea6c0', '#8db39b', '#f4f1e8', '#e2a9b2', '#c98a4e', '#9cc3c4', '#f0e2b0', '#a58aa8', '#d8b65c', '#cbbfa2', '#5f7f9c', '#b8604c', '#a9c08c'], 'akzent': KRAFT},
        'dach': SATTEL(38, 'schiefer', '#9da1a8', 1.5, ue=.18, gauben={'anteil': .12, 'abstand': 5, 'hoch': .3}), 'haus': {'breite': [5.5, 9], 'traufsprung': .9},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .2, 'tueren': {'abstand': 9, 'mitte': .2, 'wand': 2.6}, 'hof': {'fenster': .7}}, ['putz', 'rot', 'schiefer'])

    STEIN_W = lambda name, farben, gew, **mehr: {'name': name, 'kachel': name, 'abplatzen': 0, 'feucht': .35, 'algen': .15, 'flecken': .15, 'laufspuren': .4, 'gewicht': gew, 'farben': farben, **mehr}
    spielart(K, JS, NETZE, 'london_dorf', [T('og_holz2', bis=2), T('og_holz3', bis=2), T('og_haus', ab=3), T('eg_pfosten2'), T('eg_pfosten3'), ALS_EG('og_holz3', .85, 1.2), T('eg_tuer_dorf'), T('eg_tuer_dach', bis=2), T('eg_tuer_garten', ab=3), T('sims_stein'), T('sockel_garten'), T('dach_kamin_stein'), T('dach_gaube_stein'),
        T('anbau_blumen_b', anteil=.12), T('anbau_rohr'), T('anbau_laterne', anteil=.03)], {
        'feld': [2.3, 3.3], 'geschoss': 2.75, 'erdgeschoss': 2.95, 'rand': .6,
        'wand': STEIN_W('kalkstein', ['#dbb881', '#d1af77', '#e2c18c', '#caa977', '#d8ba8b', '#ceae7a'], 3), 'waende': [STEIN_W('gekalkt', ['#ffffff', '#f6f0e2', '#fbf6ea'], 1.9, bis=2), STEIN_W('grau', ['#c9c6bd', '#b9b6ae', '#d3cdbf'], 1.5)],
        'farben': {'wand': ['#dbb881'], 'akzent': ['#3f4a3a', '#5a6a5c', '#2a3340', '#6b4a2f', '#7d8a84', '#3b1420', '#8a9a8c']},
        'dach': SATTEL(50, 'steindach', '#dad6d0', 1.4, ue=.14, ortgang=.06, dicke=.1, hochMax=5.2, brandmauer=0, gauben={'anteil': .4, 'abstand': 4.6, 'hoch': .12}), 'haus': {'breite': [6, 10], 'traufsprung': .6},
        'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': .3, 'tueren': {'abstand': 9, 'mitte': .4, 'wand': 2.6}, 'hof': {'fenster': .6}}, ['kalkstein', 'gekalkt', 'grau', 'steindach'])
