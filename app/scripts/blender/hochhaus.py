# Bausatz Hochhaus: weltweit gültig, für alles ab etwa 40 m. Jedes Obergeschossteil füllt sein ganzes Feld (voll=1), dahinter steht keine Wand.
# Sechs Hausarten als Fensterfamilien, je Haus wird eine gezogen und bekommt die passende Wandart (Regel waende mit familien):
#   glas    Vorhangfassade: getöntes Glas (Akzentfarbe des Hauses), schmale helle Pfosten, dunklere Brüstungsscheibe
#   band    Fensterbänder zwischen Brüstungsbändern aus Blech in der Hausfarbe, dunkle Pfosten
#   raster  Betonraster: tiefe Stützen und Riegel, Fenster zurückgesetzt (Bürohaus der Sechziger und Siebziger)
#   stein   Lochfassade mit Steinverkleidung, zwei Fenster je Feld (Vorkriegsturm)
#   deco    durchlaufende Steinpfeiler, dazwischen Fenster über dunklen Metallbrüstungen (Art déco)
#   wohn    Wohnturm: umlaufende Balkone mit Glasbrüstung, Fenstertüren
# Dazu: hohe Sockelgeschosse (Halle, Laden, Eingang mit Vordach, Lieferseite), Technikgeschosse mit Lamellen, Dachtechnik fürs Flachdach.
# Aufruf: blender -b --factory-startup -P hochhaus.py -- <Texturensammlung> <Ausgabeordner> [Vorschaubild.png]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rampe import Bausatz, argumente, bogen

a = argumente()
# atlas und flach je 1024: die Teile sind schlicht, das genügt; mit 2048 dauert das Backen bei besetzter Grafikkarte weit über eine halbe Stunde
# Schnellmodus (RAMPE_SCHNELL=1) halbiert die Größe: dort 2048 angeben, damit trotzdem 1024 herauskommt (dann nur ein Viertel der Proben)
G = 2048 if os.environ.get('RAMPE_SCHNELL') else 1024
K = Bausatz('hochhaus', a[0], a[1], atlas=G, flach=G)

# ---------- Materialien ----------
K.glas('glas', vorhang=.28, farbe=(.50, .53, .56), tint='akzent')        # Fassadenglas: hell gebacken, die Tönung kommt vom Haus
K.glas('bruest', vorhang=0, farbe=(.30, .32, .34), tint='akzent')        # Brüstungsscheibe: dieselbe Tönung, dunkler und ohne Einblick
K.glas('fenster', vorhang=.45)                                           # gewöhnliches Fensterglas für Stein- und Wohntürme
K.glas('schau', vorhang=0, farbe=(.05, .06, .07))                        # Schaufenster und Halle
K.glas('gelaender', vorhang=0, farbe=(.20, .25, .27))                    # Glasbrüstung der Balkone
K.farbton('alu', (.66, .68, .70), rau=.32, schmutz=.15, var=.04)
K.farbton('dunkel', (.07, .075, .08), rau=.4, schmutz=.2, var=.05)
K.farbton('paneel', (.80, .80, .80), rau=.4, tint='wand', schmutz=.25, var=.06)   # Blechpaneel in der Hausfarbe
K.farbton('bronze', (.30, .21, .12), rau=.38, schmutz=.35, var=.12)
K.farbton('blech', (.55, .57, .58), rau=.45, schmutz=.5)
K.farbton('store', (.80, .78, .72), rau=.9, schmutz=.2, var=.1)
K.foto('beton', 'Concrete034', 2.4, tint='wand', hell=.80, schmutz=.45, var=.08, streifen=.5, relief=.5, kante=.004, dichte=.6)
K.foto('stein', 'stone_tile_wall', 2.0, tint='wand', hell=.80, schmutz=.4, var=.08, streifen=.4, relief=.6, kante=.004, dichte=.7)
K.foto('granit', 'Granite002B', 1.6, tint='wand', hell=.62, schmutz=.3, var=.05, streifen=.2, relief=.2, kante=.004, rau_fest=.35, dichte=.6)
K.foto('fass', 'Wood051', 1.0, schmutz=.6, var=.12, streifen=.4, relief=.6, kante=.004, dichte=.5)
K.lack('lamelle', 'PaintedMetal012', 1.2, tint='wand', hell=.62, lamellen=.11, schmutz=.3, abrieb=0., dichte=.6)
K.eisen('eisen', rost=.15)

BF, HG = 3.0, 3.7          # Feldbreite und Geschosshöhe der Teile; das Haus dehnt sie auf sein Feld
X0, X1 = -BF / 2, BF / 2


def platte(b, x0, y0, x1, y1, z, mat):
    b.viereck((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)


def pfosten(b, xs, y0, y1, z0, z1, mat, breit=.06):
    """Halbe Pfosten an den Feldrändern (zwei Nachbarfelder ergeben einen ganzen) und ganze an den Stellen xs"""
    b.quader(X0, y0, z0, X0 + breit / 2, y1, z1, mat, ohne='hlou')
    b.quader(X1 - breit / 2, y0, z0, X1, y1, z1, mat, ohne='hrou')
    for x in xs:
        b.quader(x - breit / 2, y0, z0, x + breit / 2, y1, z1, mat, ohne='hou')


def fenster(b, x0, x1, y0, y1, tiefe, stein, glas='fenster', nx=1, ny=2):
    """Fenster in einer Steinwand: Laibung, dunkler Rahmen, Glas"""
    L = bogen('gerade', x0, x1, y0, y1)
    b.laibung(L, tiefe, stein)
    b.fenster(L, tiefe, 'dunkel', glas, nx=nx, ny=ny, rb=.05, sb=.035)


# ---------- glas: Vorhangfassade ----------
def vorhang(name, gewicht, teilung, store=None):
    b = K.teil(name, 'og', voll=1, breite=BF, familie='glas', gewicht=gewicht)
    platte(b, X0, 0, X1, .95, -.03, 'bruest')
    platte(b, X0, .95, X1, HG, -.03, 'glas')
    pfosten(b, teilung, 0, HG, -.03, .09, 'alu')
    b.quader(X0, .92, -.03, X1, .98, .04, 'alu', ohne='hlr')            # Riegel über der Brüstung
    if store:                                                           # heruntergelassener Sonnenschutz hinter einer Scheibe
        platte(b, store[0], HG - store[2], store[1], HG, -.024, 'store')


vorhang('glas_a', 6, [0])
vorhang('glas_b', 3, [0], (X0 + .03, -.03, 1.3))
vorhang('glas_c', 3, [0], (.03, X1 - .03, 2.1))
vorhang('glas_d', 2, [-.5, .5])

# ---------- band: Fensterband zwischen Brüstungsbändern ----------
def band(name, gewicht, teilung, store=None):
    b = K.teil(name, 'og', voll=1, breite=BF, familie='band', gewicht=gewicht)
    b.quader(X0, 0, -.1, X1, 1.05, .06, 'paneel', ohne='hlru')           # Brüstung mit Fensterbank
    b.quader(X0, HG - .4, -.1, X1, HG, .06, 'paneel', ohne='hlro')       # Sturzband
    platte(b, X0, 1.05, X1, HG - .4, -.1, 'glas')
    pfosten(b, teilung, 1.05, HG - .4, -.1, .0, 'dunkel', .07)
    b.quader(X0, .5, .06, X1, .53, .075, 'dunkel', ohne='hlr')           # Schattenfuge im Paneel
    if store:
        platte(b, store[0], HG - .4 - store[2], store[1], HG - .4, -.094, 'store')


band('band_a', 4, [0])
band('band_b', 2, [-.5, .5], (-.47, .47, 1.0))
band('band_c', 2, [0], (X0 + .04, -.04, 1.6))

# ---------- raster: Betonraster ----------
def raster(name, gewicht, teilung, blende=False, store=None):
    b = K.teil(name, 'og', voll=1, breite=BF, familie='raster', gewicht=gewicht)
    b.quader(X0, 0, 0, X0 + .28, HG, .45, 'beton', ohne='hlou')          # halbe Stützen
    b.quader(X1 - .28, 0, 0, X1, HG, .45, 'beton', ohne='hrou')
    b.quader(X0 + .28, HG - .7, 0, X1 - .28, HG, .45, 'beton', ohne='hlro')   # Riegel
    b.quader(X0 + .28, 0, -.08, X1 - .28, .85, .12, 'beton', ohne='hlru')     # Brüstung
    platte(b, X0 + .28, .85, X1 - .28, HG - .7, -.08, 'glas')
    for x in teilung:
        b.quader(x - .035, .85, -.08, x + .035, HG - .7, -.02, 'dunkel', ohne='hou')
    if blende:                                                          # Sonnenblende aus Beton
        b.quader(X0 + .28, 2.42, 0, X1 - .28, 2.5, .45, 'beton', ohne='hlr')
    if store:
        platte(b, store[0], HG - .7 - store[2], store[1], HG - .7, -.074, 'store')


raster('raster_a', 2.5, [0])
raster('raster_b', 1.2, [-.4, .4], store=(-.36, .36, .9))
raster('raster_c', 1.3, [0], store=(X0 + .3, -.04, 1.4))

# ---------- stein: Lochfassade mit Steinverkleidung ----------
def lochfeld(name, gewicht, store=False):
    b = K.teil(name, 'og', voll=1, breite=BF, familie='stein', gewicht=gewicht)
    y0, y1 = .95, 2.95
    for xa, xb in ((X0, -1.25), (-.25, .25), (1.25, X1)):                # Pfeiler
        platte(b, xa, y0, xb, y1, 0, 'stein')
    platte(b, X0, 0, X1, y0, 0, 'stein')
    platte(b, X0, y1, X1, HG, 0, 'stein')
    for xa, xb in ((-1.25, -.25), (.25, 1.25)):
        fenster(b, xa, xb, y0, y1, .2, 'stein')
        b.quader(xa - .06, y0 - .09, 0, xb + .06, y0, .07, 'stein', ohne='h')   # Fensterbank
    if store:
        platte(b, -1.2, 2.0, -.3, y1 - .05, -.2, 'store')


lochfeld('stein_a', 3)
lochfeld('stein_b', 1, True)

# ---------- deco: durchlaufende Pfeiler, Metallbrüstungen ----------
def deco(name, gewicht, store=False):
    b = K.teil(name, 'og', voll=1, breite=BF, familie='deco', gewicht=gewicht)
    y0, y1 = 1.15, HG - .0
    for xa, xb, o in ((X0, X0 + .32, 'hlou'), (-.2, .2, 'hou'), (X1 - .32, X1, 'hrou')):   # Pfeiler treten vor und laufen durch
        b.quader(xa, 0, -.12, xb, HG, .16, 'stein', ohne=o)
    for xa, xb in ((X0 + .32, -.2), (.2, X1 - .32)):
        platte(b, xa, 0, xb, y0, -.04, 'bronze')                         # Brüstungsfeld
        b.quader(xa, y0 - .06, -.12, xb, y0, .0, 'bronze', ohne='hlr')    # Kante über der Brüstung
        for i in (1, 2, 3):                                             # drei Stege als Schmuck
            x = xa + (xb - xa) * i / 4
            b.quader(x - .025, .12, -.04, x + .025, y0 - .12, .0, 'bronze', ohne='hou')
        L = bogen('gerade', xa, xb, y0, y1)
        b.fenster(L, .12, 'dunkel', 'fenster', nx=1, ny=2, rb=.05, sb=.035)
    if store:
        platte(b, .25, 2.6, X1 - .37, y1, -.12, 'store')


deco('deco_a', 3)
deco('deco_b', 1, True)

# ---------- wohn: Balkone rundum ----------
def wohn(name, gewicht, tuer, fen, schirm=False):
    b = K.teil(name, 'og', voll=1, breite=BF, familie='wohn', gewicht=gewicht)
    T = 1.35                                                            # Ausladung des Balkons
    b.quader(X0, 0, 0, X1, .16, T, 'beton', ohne='h')                    # Platte
    for z in (T - .03,):
        b.viereck((X0, .2, z), (X1, .2, z), (X1, 1.2, z), (X0, 1.2, z), 'gelaender')     # Glasbrüstung, von beiden Seiten zu sehen
        b.viereck((X1, .2, z - .01), (X0, .2, z - .01), (X0, 1.2, z - .01), (X1, 1.2, z - .01), 'gelaender')
    b.quader(X0, 1.2, T - .06, X1, 1.25, T, 'alu', ohne='lr')            # Handlauf
    y0, yt, yf = .16, 2.5, 1.05
    kanten = sorted({X0, X1, tuer[0], tuer[1], fen[0], fen[1]})
    for xa, xb in zip(kanten, kanten[1:]):                              # Wand um die Öffnungen
        in_t, in_f = tuer[0] <= xa and xb <= tuer[1], fen[0] <= xa and xb <= fen[1]
        if in_t:
            platte(b, xa, yt, xb, HG, 0, 'beton')
        elif in_f:
            platte(b, xa, y0, xb, yf, 0, 'beton')
            platte(b, xa, yt, xb, HG, 0, 'beton')
        else:
            platte(b, xa, y0, xb, HG, 0, 'beton')
    fenster(b, tuer[0], tuer[1], y0, yt, .14, 'beton', nx=2 if tuer[1] - tuer[0] > 1.3 else 1, ny=1)
    fenster(b, fen[0], fen[1], yf, yt, .14, 'beton', nx=1, ny=1)
    if schirm:                                                          # Sichtschutz zwischen zwei Wohnungen
        b.quader(X0, .16, 0, X0 + .05, 2.9, T - .05, 'paneel', ohne='hu')


wohn('wohn_a', 2, (-1.15, -.2), (.35, 1.2))
wohn('wohn_b', 2, (.2, 1.15), (-1.2, -.35))
wohn('wohn_c', 1, (-1.2, .5), (.8, 1.25), schirm=True)

# ---------- Technikgeschoss: Lamellenband ----------
b = K.teil('og_technik', 'og', art='technik', voll=1, breite=BF, gewicht=1)
platte(b, X0, .3, X1, HG - .3, -.05, 'lamelle')
b.quader(X0, 0, -.05, X1, .3, .04, 'paneel', ohne='hlru')
b.quader(X0, HG - .3, -.05, X1, HG, .04, 'paneel', ohne='hlro')
pfosten(b, [], .3, HG - .3, -.05, .04, 'alu', .08)

# ---------- Sockelgeschoss: 6 m hoch, wird auf die Erdgeschosshöhe des Hauses gedehnt ----------
HE = 6.0


def sockel(name, art, gewicht):
    b = K.teil(name, 'eg', art=art, voll=1, breite=BF, gewicht=gewicht, boden=1)
    b.quader(X0, 0, -.2, X0 + .3, HE - .8, .12, 'granit', ohne='hlou')   # halbe Pfeiler
    b.quader(X1 - .3, 0, -.2, X1, HE - .8, .12, 'granit', ohne='hrou')
    b.quader(X0, HE - .8, -.2, X1, HE, .12, 'granit', ohne='hlro')       # Gebälk über dem Sockel
    b.quader(X0, HE - .86, .12, X1, HE - .8, .16, 'alu', ohne='hlr')
    return b


b = sockel('eg_halle', 'laden', 3)                                       # Hallenverglasung über die ganze Höhe
platte(b, X0 + .3, .12, X1 - .3, HE - .8, -.2, 'schau')
b.quader(X0 + .3, 0, -.2, X1 - .3, .12, -.14, 'granit', ohne='hlru')
b.quader(-.035, .12, -.2, .035, HE - .8, -.12, 'alu', ohne='hou')
b.quader(X0 + .3, 3.0, -.2, X1 - .3, 3.07, -.12, 'alu', ohne='hlr')

b = sockel('eg_laden', 'laden', 2)                                       # Laden mit Schriftband, darüber Oberlicht
b.quader(X0 + .3, 0, -.2, X1 - .3, .5, -.12, 'granit', ohne='hlru')
platte(b, X0 + .3, .5, X1 - .3, 3.3, -.2, 'schau')
b.quader(X0 + .3, 3.3, -.2, X1 - .3, 4.0, -.06, 'dunkel', ohne='hlr')
platte(b, X0 + .3, 4.0, X1 - .3, HE - .8, -.2, 'schau')
for x in (-.6, .6):
    b.quader(x - .03, .5, -.2, x + .03, 3.3, -.13, 'alu', ohne='hou')
b.quader(-.03, 4.0, -.2, .03, HE - .8, -.13, 'alu', ohne='hou')

b = sockel('eg_eingang', 'tuer', 1)                                      # zurückgesetzte Glastüren unter einem Vordach
TZ, TH = -.8, 2.7
platte(b, X0 + .3, 0, X1 - .3, TH, TZ, 'schau')
b.viereck((X0 + .3, 0, -.2), (X0 + .3, 0, TZ), (X0 + .3, TH, TZ), (X0 + .3, TH, -.2), 'granit')     # Laibung links und rechts
b.viereck((X1 - .3, 0, TZ), (X1 - .3, 0, -.2), (X1 - .3, TH, -.2), (X1 - .3, TH, TZ), 'granit')
b.viereck((X0 + .3, TH, TZ), (X1 - .3, TH, TZ), (X1 - .3, TH, -.2), (X0 + .3, TH, -.2), 'granit')   # Untersicht
for x in (X0 + .3, -.03, X1 - .36):
    b.quader(x, 0, TZ, x + .06, TH, TZ + .06, 'alu', ohne='hou')
b.quader(X0 + .3, 2.15, TZ, X1 - .3, 2.21, TZ + .06, 'alu', ohne='hlr')
for x in (-.25, .19):                                                   # Griffstangen
    b.quader(x, .95, TZ + .06, x + .06, 1.25, TZ + .1, 'alu', ohne='h')
platte(b, X0 + .3, TH, X1 - .3, HE - .8, -.2, 'schau')
b.quader(-.03, TH, -.2, .03, HE - .8, -.13, 'alu', ohne='hou')
b.quader(X0 + .1, 2.95, .12, X1 - .1, 3.1, 2.1, 'dunkel', ohne='h')      # Vordach
for x in (X0 + .5, X1 - .5):                                            # Zugstangen
    b.stab((x, 3.1, 1.9), (x, 4.6, .12), .03, 'alu')

b = sockel('eg_liefer', 'fenster', .6)                                   # Lieferseite: Wand mit Lüftungsgitter und Stahltür
platte(b, X0 + .3, 0, X1 - .3, HE - .8, -.06, 'beton')
b.quader(-.2, 3.0, -.06, 1.0, 4.3, -.02, 'lamelle', ohne='h')
b.quader(-.95, 0, -.06, .0, 2.15, -.03, 'blech', ohne='hu')
b.quader(-.12, 1.0, -.03, -.08, 1.12, .0, 'alu', ohne='h')

# ---------- Dachtechnik: nur aufs Flachdach ----------
b = K.teil('dach_kuehl', 'dach', nur='flach', gewicht=3)                 # Rückkühler
b.quader(-1.6, 0, -1.3, 1.6, 2.4, 1.3, 'lamelle', ohne='u')
b.dreh([(1.0, 2.4), (1.0, 2.9), (.9, 2.9), (.0, 2.7)], 0, 0, 10, 'blech')
b = K.teil('dach_haus', 'dach', nur='flach', gewicht=2)                  # Technikhaus
b.quader(-3.0, 0, -2.0, 3.0, 3.4, 2.0, 'paneel', ohne='u')
for z, o in ((2.0, 'h'), (-2.04, 'v')):
    b.quader(-2.3, 1.2, z, 2.3, 2.7, z + .04, 'lamelle', ohne=o)
b.quader(-3.1, 3.4, -2.1, 3.1, 3.5, 2.1, 'blech', ohne='u')
b = K.teil('dach_mast', 'dach', nur='flach', gewicht=1)                  # Antennenmast
b.quader(-.6, 0, -.6, .6, .5, .6, 'blech', ohne='u')
b.stab((0, .5, 0), (0, 9, 0), .22, 'eisen')
b.stab((0, 9, 0), (0, 15, 0), .09, 'eisen')
for y in (5.5, 7.2, 8.6):
    b.stab((-.8, y, 0), (.8, y, 0), .06, 'eisen')
    b.stab((0, y - .3, -.7), (0, y - .3, .7), .06, 'eisen')
b = K.teil('dach_tank', 'dach', nur='flach', gewicht=1)                  # Wassertank aus Holz auf Stahlbeinen
b.dreh([(1.6, 1.6), (1.6, 4.6), (.0, 5.5)], 0, 0, 12, 'fass')
for y in (2.2, 3.2, 4.2):
    b.dreh([(1.62, y), (1.62, y + .07)], 0, 0, 12, 'eisen')
for x, z in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
    b.stab((x, 0, z), (x, 1.6, z), .12, 'eisen')
b = K.teil('dach_kran', 'dach', nur='flach', gewicht=1)                  # Fassadenbefahranlage
b.quader(-1.1, .25, -.7, 1.1, 1.5, .7, 'blech', ohne='u')
b.quader(-1.3, 0, -.9, 1.3, .25, .9, 'dunkel', ohne='u')
b.stab((0, 1.5, 0), (3.2, 3.4, 0), .16, 'blech')
b.stab((3.2, 3.4, 0), (3.2, 1.2, 0), .04, 'eisen')

# ---------- Kachelbare Flächen: Ecken, Brüstungen, Brandwände; je Hausart eine Wandart ----------
K.kachel('metall', 'MetalPlates009', 4.0, hell=.80)
K.kachel('beton', 'Concrete036', 2.2, hell=.80)
K.kachel('stein', 'stone_tile_wall', 2.0, hell=.80)
K.kachel('dach', 'bitumen', 5.0, orm=True)

K.regeln = {
    'feld': [2.8, 3.4], 'geschoss': 3.7, 'erdgeschoss': 6.0, 'rand': .35,
    'wand': {'name': 'metall', 'kachel': 'metall', 'abplatzen': 0, 'feucht': .15, 'algen': 0, 'flecken': .2, 'gewicht': 1, 'familien': ['glas', 'band'],
             'farben': ['#2b3036', '#4a5058', '#8c9299', '#c9cdd1', '#1c1f23', '#e4e6e8']},
    'waende': [
        {'name': 'beton', 'kachel': 'beton', 'abplatzen': 0, 'feucht': .5, 'algen': .1, 'flecken': .6, 'gewicht': 1, 'familien': ['raster', 'wohn'],
         'farben': ['#d8d4cc', '#bdb8ae', '#e6e1d6', '#8f8a82', '#cfc3b0', '#6f6b66', '#b79f8c']},
        {'name': 'stein', 'kachel': 'stein', 'abplatzen': 0, 'feucht': .4, 'algen': 0, 'flecken': .45, 'gewicht': 1, 'familien': ['stein', 'deco'],
         'farben': ['#d9cfba', '#c8bca4', '#b5aa98', '#e2dccf', '#8c8072', '#a8674c', '#6e675f']},
    ],
    # Akzent = Glastönung: blau, blaugrün, bronze, grau, schwarz, silberblau, grün
    'farben': {'wand': ['#8c9299'], 'akzent': ['#3d6a8a', '#3f6e66', '#7a5c3e', '#56606a', '#20262c', '#8aa2b4', '#2f5a4a', '#4c7ea6']},
    'dach': {'form': 'flach', 'neigung': 0, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#9a9792', 'kamine': 3.4, 'attika': 1.4},
    'balkon': 0, 'edel': 0, 'band': 0, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 26, 'mitte': .7, 'wand': 6},
    'hof': {'fenster': 1},
    'staffel': {'ab': 45, 'anteil': .75, 'einzug': [2.5, 6], 'stufen': 2, 'hoehe': [.12, .4]},
    'technik': {'jede': 16}, 'streuung': .1, 'glas': {'spiegel': .8, 'ton': .7},
}
K.fertig(a[2] if len(a) > 2 else None)
