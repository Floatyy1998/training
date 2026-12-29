# Bausatz Hochhaus: weltweit gültig, für alles ab etwa 40 m. Jedes Teil füllt sein ganzes Feld (voll=1), dahinter steht keine Wand: darum ist jedes für sich geschlossen.
# Sechs Hausarten als Fensterfamilien, je Haus wird eine gezogen und bekommt Wandart (Regel waende mit familien), Erdgeschoss und Dachaufbauten dazu:
#   glas    Vorhangfassade: getöntes Glas (Akzentfarbe des Hauses), schmale helle Pfosten; unten offene Halle, Drehtür unter einem Vordach
#   band    Fensterbänder zwischen Brüstungsbändern aus Blech in der Hausfarbe; unten Halle und Läden
#   raster  Betonraster: tiefe Stützen und Riegel, Fenster zurückgesetzt; unten Halle und Läden
#   stein   Lochfassade mit Steinverkleidung, zwei Fenster je Feld (Vorkriegsturm); unten Steinportal und Läden mit Bronzerahmen
#   deco    durchlaufende Steinpfeiler, dazwischen Fenster über dunklen Metallbrüstungen (Art déco); unten wie stein
#   wohn    Wohnturm: umlaufende Balkone mit Glasbrüstung, Fenstertüren; unten Läden und ein kleiner Hauseingang mit Pflanzkübeln
# Alle Fassadenteile einer Familie haben dieselbe Teilung (achse): übereinander wechseln nur die Jalousien, nie die Pfosten.
# Dazu: Rückseite mit Werkstattfenstern und Anlieferung, Technikgeschosse mit Lamellen, Dachtechnik je Familie.
# Aufruf: blender -b --factory-startup -P hochhaus.py -- <Texturensammlung> <Ausgabeordner>
# RAMPE_PROBE, RAMPE_NUR, RAMPE_REGELN wie bei london.py; HOCHHAUS_VORBILD=1: Hallen, Portale und Schilder neu rendern
import json, math, os, random, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from rampe import Bausatz, argumente
import laeden
from laeden import *

a = argumente()
PROBE, REGELN = os.environ.get('RAMPE_PROBE'), bool(os.environ.get('RAMPE_REGELN'))
laeden.SCHRIFT = os.path.join(a[0], 'schrift'); laeden.LEER = True
BILDER = os.path.join(os.path.dirname(os.path.abspath(a[1])), 'hochhaus_vorbild'); vorbild = lambda n: os.path.join(BILDER, n + '.png')
BF, HG, HE = 3.0, 3.7, 6.0       # Feldbreite, Geschosshöhe, Höhe des Erdgeschosses; das Haus dehnt die Teile auf sein Feld
X0, X1 = -BF / 2, BF / 2
POP, LIM = 'Poppins-SemiBold.ttf', 'Limelight-Regular.ttf'

# ---------- Läden: nur Handwerk und Ware, keine Firmennamen ----------
# Schlüssel: Wort, Schrift, Grund, Schrift, Front (m: Aluminium und Glas, d: Bronze zwischen Steinpfeilern), Auslage, Gewicht
LAEDEN = {   # zu jeder Auslage höchstens zwei Läden
    'kaffee': ('COFFEE BAR', POP, (.030, .030, .032), (.92, .88, .78), 'm', 'stube', 1), 'baecker': ('BAKERY', POP, (.50, .44, .34), (.13, .055, .03), 'm', 'brot', 1), 'apotheke': ('PHARMACY', POP, (.74, .75, .74), (.03, .22, .12), 'm', 'apotheke', 1),
    'nudel': ('NOODLES', POP, (.24, .022, .02), (.92, .86, .74), 'm', 'imbiss', 1), 'blumen': ('FLOWERS', POP, (.05, .13, .085), (.90, .88, .80), 'm', 'blumen', .9),
    'feinkost': ('DELICATESSEN', LIM, (.022, .035, .028), (.80, .57, .20), 'd', 'obst', 1), 'schneider': ('TAILOR', LIM, (.020, .020, .022), (.80, .57, .20), 'd', 'mode', 1), 'wein': ('WINE CELLAR', LIM, (.10, .016, .02), (.80, .57, .20), 'd', 'flaschen', 1),
    'bar': ('COCKTAILS', LIM, (.018, .026, .05), (.82, .60, .24), 'd', 'stube', 1),
    'sushi': ('SUSHI', POP, (.030, .030, .032), (.86, .30, .16), 'm', 'imbiss', 1), 'buch': ('BOOKS', POP, (.045, .10, .16), (.92, .88, .78), 'm', 'buch', 1), 'saft': ('JUICE BAR', POP, (.70, .42, .06), (.94, .92, .86), 'm', 'obst', .9),
    'imbiss': ('SANDWICHES', POP, (.05, .16, .12), (.92, .86, .70), 'm', 'brot', 1), 'strauss': ('FLORIST', LIM, (.018, .045, .032), (.80, .57, .20), 'd', 'blumen', .9), 'antiquar': ('BOOKSELLER', LIM, (.060, .022, .016), (.80, .57, .20), 'd', 'buch', .9),
    # Strandzeile (hochhaus_strand): Wörter, die von Tel Aviv bis Miami an der Promenade stehen
    'r_cafe': ('CAFÉ', POP, (.045, .10, .13), (.90, .88, .80), 'm', 'stube', 1.2), 'r_bar': ('BAR', POP, (.045, .045, .05), (.92, .88, .78), 'm', 'stube', 1.2), 'r_pizza': ('PIZZA', POP, (.42, .06, .03), (.92, .88, .78), 'm', 'imbiss', 1), 'r_hotel': ('HOTEL', POP, (.74, .70, .62), (.05, .16, .28), 'm', 'stube', 1),
    'r_sushi': ('SUSHI', POP, (.10, .10, .10), (.90, .88, .82), 'm', 'imbiss', .8), 'r_surf': ('SURF', POP, (.66, .62, .54), (.03, .10, .16), 'm', 'surf', .8),
    # dieselbe Zeile in Brasilien (hochhaus_strand_br)
    'b_farmacia': ('FARMÁCIA', POP, (.74, .75, .74), (.45, .04, .04), 'm', 'apotheke', 1.2), 'b_padaria': ('PADARIA', POP, (.50, .44, .34), (.13, .055, .03), 'm', 'brot', 1.1), 'b_mercado': ('MERCADO', POP, (.05, .16, .12), (.92, .88, .78), 'm', 'obst', 1), 'b_sucos': ('SUCOS', POP, (.72, .42, .05), (.94, .92, .86), 'm', 'imbiss', 1),
    'b_rest': ('RESTAURANTE', POP, (.045, .045, .05), (.92, .88, .78), 'm', 'stube', 1.3), 'b_bar': ('BOTECO', POP, (.24, .05, .025), (.92, .84, .62), 'm', 'stube', 1), 'b_sorvete': ('SORVETES', POP, (.74, .70, .62), (.05, .24, .36), 'm', 'imbiss', 1),
}
STRAND = ['strand', 'strandglas', 'strandfliese', 'hotel']   # Hausarten der Strandzeile
# je Hausart zwei oder drei davon: benachbarte Häuser führen andere Namen, und ein Haus braucht weniger verschiedene Teile
WER = {'kaffee': ['glas', 'raster'], 'blumen': ['glas', 'wohn'], 'baecker': ['band', 'wohn'], 'apotheke': ['raster', 'wohn'], 'nudel': ['band'], 'sushi': ['raster', 'glas'], 'buch': ['band', 'glas'], 'saft': ['raster', 'wohn'], 'imbiss': ['band', 'glas'],
       'feinkost': ['stein', 'deco'], 'schneider': ['stein'], 'wein': ['stein'], 'bar': ['deco'], 'strauss': ['stein', 'deco'], 'antiquar': ['deco']}
SCHRIFTBILD = 'schrift_%08x' % zlib.crc32(repr([x[:2] for x in LAEDEN.values()]).encode())   # neue Wörter, neues Bild: sonst sitzen die Zeilen eines alten Bildes auf falschen Schildern
AUSLAGEN = sorted({x[5] for x in LAEDEN.values()}); SB, SHO = 2.36, .50
NUMMERN = ('27', '64', '148', '310')
SCHICHT = HG / 6                 # Schichthöhe des Kalksteins: sechs Schichten je Geschoss
MARMOR, WAND, DUNKEL = (.62, .58, .52), (.50, .47, .42), (.05, .05, .052)


def halle(art, b):
    """Eingangshalle hinter dem Glas, 3 x 5,1 m im Ausschnitt: Rückwand, Boden, Lichtdecke laufen über alle drei Bilder gleich weiter"""
    b.kasten(-9, -.2, -4.6, 9, 6, -4.5, WAND, streu=0.); b.kasten(-9, -.2, -4.6, 9, 0, 1, (.30, .29, .28), rau=.18, streu=0.); b.kasten(-9, 4.7, -4.6, 9, 4.8, 1, (.66, .65, .62), streu=0.)
    for z in (-3.9, -2.6, -1.3, .0):   # Lichtbänder quer zur Decke: sie laufen von Bild zu Bild durch, längs gelegte ergäben über die ganze Halle ein Zickzack
        b.kasten(-9, 4.68, z - .05, 9, 4.70, z + .05, (1, .93, .80), licht=5.)
    for i in range(-6, 7):   # Fugen in der Rückwand
        b.kasten(i * 1.5 + .745, 0, -4.5, i * 1.5 + .755, 4.7, -4.49, (.20, .18, .16))
    def zweige(x, z, saat, n, y0, y1, r, l):   # Topfpflanze aus schmalen Blättern
        q = random.Random(saat)
        for i in range(n):
            w, h = q.uniform(0, 6.28), q.uniform(y0, y1); b.kugel(x + r * math.cos(w) * (.5 + .5 * (h - y0) / (y1 - y0)), h, z + r * math.sin(w), l, l * .12, l * .24, (.05, .15, .04), dreh=(q.uniform(-20, 20), q.uniform(0, 360), q.uniform(-55, 55)))
    if art == 'halle_a':     # Holzwand mit Lichtstreifen über die ganze Breite: das häufige Bild. Es enthält nur, was in einer Halle wirklich in Reihe steht; Bild und Tresen standen sonst sechsmal nebeneinander
        b.kasten(-9, 0, -4.49, 9, 3.6, -4.40, (.27, .15, .07), streu=0.); b.kasten(-9, 3.6, -4.49, 9, 3.66, -4.30, DUNKEL); b.kasten(-9, 3.66, -4.45, 9, 3.69, -4.35, (1, .86, .62), licht=5.)
        for i in range(-20, 21):
            b.kasten(i * .15 - .005, 0, -4.40, i * .15 + .005, 3.6, -4.37, (.12, .06, .03))
        b.kasten(-9, 0, -4.36, 9, .16, -4.33, (.10, .09, .085)); b.kasten(-9, .36, -4.0, 9, .46, -3.45, (.34, .30, .25), streu=0.)   # niedrige Polsterbank die Wand entlang
        for i in range(-3, 4):
            b.kasten(i * 1.5 - .75, 0, -3.95, i * 1.5 - .70, .36, -3.5, DUNKEL)
        for x in (-2.25, -.75, .75, 2.25):
            b.walze(x, 2.75, -2.8, .20, .30, (1, .86, .64), oben=.75, licht=1.6); b.walze(x, 3.05, -2.8, .008, 1.65, DUNKEL)
    elif art == 'halle_b':   # Sitzgruppe mit Palme
        for x in (-.95, .55):
            b.kasten(x - .42, .12, -2.6, x + .42, .42, -1.8, (.24, .20, .16)); b.kasten(x - .42, .42, -2.6, x + .42, .86, -2.38, (.24, .20, .16)); b.kasten(x - .48, .12, -2.6, x - .38, .62, -1.8, (.20, .165, .13)); b.kasten(x + .38, .12, -2.6, x + .48, .62, -1.8, (.20, .165, .13))
        b.walze(-.2, .30, -1.6, .34, .04, (.45, .30, .16)); b.walze(-.2, 0, -1.6, .03, .30, DUNKEL); b.walze(1.28, 0, -2.9, .30, .55, (.55, .54, .52), oben=1.15)
        z = random.Random(5)
        for i in range(46):
            w, h = z.uniform(0, 6.28), z.uniform(1.1, 2.6); b.kugel(1.28 + .42 * math.cos(w) * (h - .7) / 1.4, h, -2.9 + .42 * math.sin(w), .30, .035, .07, (.05, .15, .04), dreh=(z.uniform(-20, 20), z.uniform(0, 360), z.uniform(-55, 55)))
        b.walze(1.28, .5, -2.9, .03, 1.2, (.16, .10, .05)); b.kasten(-1.45, 1.2, -4.45, .45, 3.0, -4.42, (.14, .20, .24), streu=0.); b.kasten(-1.2, 1.5, -4.42, -.3, 2.6, -4.41, (.55, .50, .40)); b.kasten(-.2, 1.9, -4.42, .2, 2.8, -4.41, (.50, .22, .08))
    elif art == 'halle_d':   # Strandhotel: weiße Wand mit türkisem Streifen, heller Boden, lange weiße Polsterbank, Palmen im gleichen Abstand; ohne Einzelstück, das sich von Feld zu Feld wiederholte
        b.kasten(-9, 0, -4.49, 9, 4.7, -4.40, (.82, .81, .77), streu=0.); b.kasten(-9, 2.55, -4.40, 9, 2.85, -4.38, (.16, .42, .42), streu=0.); b.kasten(-9, 0, -4.6, 9, .012, 1, (.66, .63, .56), rau=.25, streu=0.)
        b.kasten(-9, .14, -3.95, 9, .44, -3.15, (.74, .73, .69), streu=0.); b.kasten(-9, .44, -4.05, 9, .86, -3.85, (.74, .73, .69), streu=0.); b.kasten(-9, 0, -3.9, 9, .14, -3.25, DUNKEL)
        for x in (-2.55, -1.5, -.45, .6, 1.65, 2.7):
            b.kasten(x - .22, .46, -3.86, x + .22, .84, -3.72, (.18, .40, .42) if round(x * 10) % 2 else (.70, .52, .30))
        for x in (-2.25, .75):
            b.walze(x, .40, -2.2, .38, .04, (.62, .46, .28)); b.walze(x, 0, -2.2, .03, .40, DUNKEL)
        for i, x in enumerate((-3.75, -.75, 2.25)):   # je Feld eine Palme, an derselben Stelle; halle_e und halle_f zeigen in denselben Raum, damit das Bild nicht in jedem Feld wiederkehrt
            b.walze(x, 0, -2.9, .27, .50, (.80, .79, .76), oben=1.15); b.walze(x, .45, -2.9, .03, 1.1, (.16, .10, .05)); zweige(x, -2.9, 5, 48, 1.1, 2.6, .40, .30)
    elif art in 'halle_e halle_f':   # derselbe helle Raum mit Empfang (e) oder Sesseln vor einem Bild (f)
        b.kasten(-9, 0, -4.49, 9, 4.7, -4.40, (.82, .81, .77), streu=0.); b.kasten(-9, 2.55, -4.40, 9, 2.85, -4.38, (.16, .42, .42), streu=0.); b.kasten(-9, 0, -4.6, 9, .012, 1, (.66, .63, .56), rau=.25, streu=0.)
        if art == 'halle_e':
            b.kasten(-1.25, 0, -3.5, 1.15, 1.02, -2.9, (.46, .32, .19), streu=0.); b.kasten(-1.32, 1.02, -3.56, 1.22, 1.08, -2.82, (.80, .79, .76), rau=.2, streu=0.)
            for i in range(12):
                b.kasten(-1.20 + i * .2, .06, -2.9, -1.19 + i * .2, .98, -2.89, (.28, .18, .10))
            b.kasten(.35, 1.08, -3.35, .72, 1.34, -3.31, DUNKEL); b.walze(-.85, 1.08, -3.2, .07, .20, (.12, .34, .36), oben=1.2); zweige(-.85, -3.2, 3, 26, 1.3, 1.75, .16, .20)
            for x in (-.8, 0., .8):
                b.walze(x, 2.15, -3.1, .17, .22, (1, .88, .66), oben=.7, licht=1.6); b.walze(x, 2.37, -3.1, .008, 2.3, DUNKEL)
            for i in range(4):
                b.kasten(-.98 + i * .5, 1.45, -4.40, -.62 + i * .5, 2.25, -4.37, (.62, .46, .30), streu=0.)
        else:
            b.kasten(-.95, 1.05, -4.40, .75, 2.30, -4.36, (.30, .22, .15), streu=0.); b.kasten(-.90, 1.10, -4.36, .70, 2.25, -4.35, (.52, .66, .68), streu=0.); b.kasten(-.90, 1.10, -4.35, .70, 1.45, -4.345, (.74, .64, .46), streu=0.); b.kasten(-.90, 1.45, -4.35, .70, 1.72, -4.345, (.10, .34, .42), streu=0.)
            for x in (-1.0, .35):
                b.kasten(x - .34, .16, -3.0, x + .34, .40, -2.35, (.70, .52, .30), streu=0.); b.kasten(x - .34, .40, -3.05, x + .34, .92, -2.90, (.70, .52, .30), streu=0.)
                for s in (-1, 1):
                    b.kasten(x + s * .36 - .04, .0, -3.0, x + s * .36 + .04, .60, -2.35, (.34, .23, .14), streu=0.)
            b.walze(-.32, .34, -2.2, .24, .03, (.80, .79, .76)); b.walze(-.32, 0, -2.2, .025, .34, DUNKEL); b.walze(1.12, 0, -3.3, .02, 1.55, DUNKEL); b.walze(1.12, 1.5, -3.3, .19, .28, (1, .86, .64), oben=.7, licht=1.6)
    else:                    # Aufzüge
        b.kasten(-1.9, 0, -4.49, 1.9, 3.3, -4.42, MARMOR, rau=.25, streu=0.)
        for x in (-.95, .0, .95):
            b.kasten(x - .40, 0, -4.42, x + .40, 2.35, -4.38, DUNKEL); b.kasten(x - .33, 0, -4.38, x - .006, 2.27, -4.36, (.50, .47, .42), rau=.25); b.kasten(x + .006, 0, -4.38, x + .33, 2.27, -4.36, (.50, .47, .42), rau=.25); b.kasten(x - .10, 2.48, -4.42, x + .10, 2.58, -4.40, (1, .72, .30), licht=3.)
        for x, saat in ((-1.42, 7), (1.42, 11)):
            b.walze(x, 0, -3.9, .20, .45, (.10, .10, .10), oben=1.1); b.walze(x, .4, -3.9, .02, .8, (.16, .10, .05)); zweige(x, -3.9, saat, 40, .62, 1.75, .30, .24)
    b.licht(0, 4.5, -2., 3., 160, (1, .90, .76), (0, .5, -3.4)); b.licht(0, 4.2, 1.0, 3., 40, (1, .97, .92), (0, 1., -4))


def portal(b):
    """Bronzetüren des Steinturms, 2,1 x 3,4 m: zwei verglaste Flügel, darüber ein Gitter aus Strahlen"""
    g, d, l = (.40, .25, .10), (.16, .095, .04), (.95, .70, .38); b.kasten(-1.2, -.1, -.6, 1.2, 3.6, -.55, (.20, .13, .07), streu=0.)
    for s in (-1, 1):
        x0, x1 = sorted((s * .03, s * .99)); b.kasten(x0, 0, -.06, x1, .55, 0, d, rau=.3)
        for x in (x0, x1 - .10):
            b.kasten(x, 0, -.06, x + .10, 2.32, .02, g, rau=.3)
        for y0, y1 in ((.0, .16), (.50, .60), (2.20, 2.32)):
            b.kasten(x0, y0, -.06, x1, y1, .02, g, rau=.3)
        for i in range(1, 6):
            x = x0 + .10 + (x1 - x0 - .2) * i / 6; b.kasten(x - .008, .60, -.03, x + .008, 2.20, .0, g, rau=.3)
        for y in (1.0, 1.4, 1.8):
            b.kasten(x0 + .1, y - .01, -.02, x1 - .1, y + .01, .0, g, rau=.3)
        b.walze(s * .12, .95, .06, .018, .55, (.62, .46, .20), rau=.2); b.vieleck([(x0 + .2, .28), ((x0 + x1) / 2, .20), (x1 - .2, .28), ((x0 + x1) / 2, .42)], .005, (.55, .38, .15))
    b.kasten(-1.05, 2.32, -.06, 1.05, 2.44, .06, g, rau=.3); b.kasten(-1.05, 3.30, -.06, 1.05, 3.4, .06, g, rau=.3)
    for s in (-1, 1):
        b.kasten(s * 1.02 - .03, 0, -.06, s * 1.02 + .03, 3.4, .06, g, rau=.3)
    for i in range(13):
        w = R(i * 15); r1 = min(.98 / max(abs(math.cos(w)), .01), .85 / max(math.sin(w), .01)); p = (math.cos(w), math.sin(w)); n = (-p[1] * .012, p[0] * .012)
        b.vieleck([(p[0] * .2 + n[0], 2.45 + p[1] * .2 + n[1]), (p[0] * .2 - n[0], 2.45 + p[1] * .2 - n[1]), (p[0] * r1 - n[0], 2.45 + p[1] * r1 - n[1]), (p[0] * r1 + n[0], 2.45 + p[1] * r1 + n[1])], .01, (.55, .38, .15))
    b.vieleck([(.24 * math.cos(R(t)), 2.44 + .24 * math.sin(R(t))) for t in range(0, 181, 15)], .02, (.62, .46, .20))
    b.kasten(-.9, .3, -.5, .9, 3.2, -.49, l, licht=.35); b.licht(0, 2.8, .9, 1.4, 30, (1, .85, .62), (0, 1.4, 0)); b.licht(0, 1.5, 3., 2.5, 60, (1, 1, 1), (0, 1.5, 0))


def vorbilder():
    os.makedirs(BILDER, exist_ok=True); neu = os.environ.get('HOCHHAUS_VORBILD'); fehlt = lambda n: neu or not os.path.exists(vorbild(n))
    if fehlt(SCHRIFTBILD):
        b = Buehne()
        for i, x in enumerate(LAEDEN.values()):
            b.text(x[0], 0, i + .5, 0, 4.3, .56, (1, 1, 1), x[1], licht=1., sperren=1.16)
        b.bild(vorbild(SCHRIFTBILD), 4.72, len(LAEDEN), 220, welt=0., proben=16)
    if fehlt('nummern'):
        b = Buehne()
        for i, x in enumerate(NUMMERN):
            b.text(x, 0, i + .5, 0, 1.8, .74, (1, 1, 1), POP, licht=1.)
        b.bild(vorbild('nummern'), 2., len(NUMMERN), 160, welt=0., proben=16)
    for s in AUSLAGEN:
        if fehlt(s):
            b = Buehne(); auslage(s, b); b.bild(vorbild(s), AW, AH, 420, tiefe=3.2, welt=.30)
    for s in ('halle_a', 'halle_b', 'halle_c', 'halle_d', 'halle_e', 'halle_f'):
        if fehlt(s):
            b = Buehne(); halle(s, b); b.bild(vorbild(s), 3., 5.1, 260, tiefe=6.5, welt=.35)
    if fehlt('portal'):
        b = Buehne(); portal(b); b.bild(vorbild('portal'), 2.1, 3.4, 360, welt=.5)


if not REGELN and PROBE != '2':
    vorbilder()
K = Bausatz('hochhaus', a[0], a[1], flach=1408); fluchten(K)
K.quellen['Schriften'] = {'id': 'Poppins, Limelight', 'quelle': 'https://github.com/google/fonts', 'lizenz': 'SIL Open Font License 1.1 (nur gerenderte Wörter in den Bildern)'}

# ---------- Materialien ----------
FEIN = (.09, .088, .085)   # feiner grauer Staub statt Erde
K.farbton('alu', (.50, .51, .52), rau=.34, schmutz=.15, var=.04, dichte=.35)
K.farbton('dunkel', (.045, .048, .052), rau=.4, schmutz=.1, var=.05, dichte=.3)
K.farbton('kammer', (.012, .012, .013), rau=.8, schmutz=0, var=0, dichte=.1)
K.farbton('bronze', (.17, .105, .05), rau=.36, schmutz=.35, var=.14, dichte=.55)
K.farbton('blech', (.42, .43, .44), rau=.5, schmutz=.35, var=.08, dichte=.4)
K.farbton('decke', (.62, .62, .60), rau=.85, schmutz=.2, var=.05, dichte=.35)            # Untersichten: grauweißer Anstrich, nicht die Hausfarbe
K.foto('putz', 'Plaster001', 2.0, tint='wand', hell=.90, schmutz=.08, var=.03, streifen=.08, relief=.3, kante=0, dreck=FEIN, dichte=.44)   # Strandzeile: weiß gestrichener Putz, dasselbe Foto wie die Kachel putz
K.farbton('untersicht', (.84, .84, .82), rau=.85, schmutz=.08, var=.03, dichte=.3); K.farbton('tuch', (.80, .78, .71), rau=.9, schmutz=.1, var=.04, dichte=.4)   # weiße Balkondecken, Markisentuch
K.foto('beton', 'Concrete034', 2.4, tint='wand', hell=.80, schmutz=.4, var=.07, streifen=.35, relief=.5, kante=0, dreck=FEIN, dichte=.44)


def quader(name, dichte):
    """Glatter Kalkstein wie an den Türmen der zwanziger Jahre: gleich hohe Schichten, lange Blöcke, jeder einen Hauch heller oder dunkler. Die Stoßfugen liegen so, dass keine in einem Pfeiler steht (Mitten bei 0 und 1,5 m):
    das Foto eines Bruchsteinverbands riss dort, wo zwei halbe Pfeiler zusammentreffen, senkrecht auf"""
    k = K._neu(name, 'wand', dichte); t = 'Concrete034'; m = K._mittel(t); foto = k.farbmal(k.bild(K._tex(t, 'color'), 2.4), tuple(float(.80 / max(x, .02)) for x in m))
    lage = k.plus(k.math('DIVIDE', k.y, SCHICHT), 40.); reihe = k.math('FLOOR', lage); stoss = k.math('SUBTRACT', k.math('DIVIDE', k.plus(k.x, 29.5), 1.5), k.mal(k.math('MODULO', reihe, 2.), 1 / 3))
    ab = lambda v, mass: k.mal(k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', v), .5))), mass); fuge = k.spanne(k.math('MINIMUM', ab(lage, SCHICHT), ab(stoss, 1.5)), .009, .018, 1, 0)
    w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', stoss), reihe, 0.)); f = k.mal(k.spanne(w.outputs['Value'], 0, 1, .94, 1.06), k.spanne(fuge, 0, 1, 1., .66))
    c, r, nrm = K._altern(k, k.farbmal(foto, k.vek(f, f, f)), .82, .35, .06, .3, 0, FEIN, 0, 0, None); k.fertig(c, r, k.relief(k.math('SUBTRACT', 1., fuge), .5, .006, nrm))


quader('stein', .60)
K.foto('granit', 'Granite002B', .5, tint=None, hell=.20, schmutz=.2, var=.04, streifen=.1, relief=0, kante=0, rau_fest=.3, dreck=FEIN, dichte=.7)        # Kanten bricht hier nichts: ein Bildpunkt ist breiter als jede Fase und bekäme nur Rauschen. Polierter dunkler Granit, Körner unter einem Zentimeter
K.foto('granithell', 'Granite002B', .5, tint=None, hell=.34, schmutz=.2, var=.04, streifen=.1, relief=0, kante=0, rau_fest=.35, dreck=FEIN, dichte=.6)
K.foto('fass', 'Wood051', 1.0, farbe=(.62, .55, .48), schmutz=.6, var=.12, streifen=.4, relief=.6, kante=.004, dichte=.32)
K.foto('holz', 'Wood051', 1.0, farbe=(.80, .66, .50), schmutz=.2, var=.06, streifen=0, relief=.4, kante=.003, dichte=.6)


def lamellen(name, tint, hell, teilung, dichte):
    """Schräg stehende Lamellen, jede mit dunkler Fuge darunter. Ohne Foto: dessen Lackflecken kehrten in jedem Feld wieder"""
    k = K._neu(name, tint, dichte); q = k.math('FRACT', k.math('DIVIDE', k.y, teilung)); h = k.spanne(q, .22, .95); fuge = k.spanne(q, .12, .24, 1, 0)
    c, r, nrm = K._altern(k, k.mix(fuge, k.mix(h, (hell * .78,) * 3, (hell,) * 3), (hell * .14,) * 3), .45, .10, .03, .10, 0, FEIN, 0, 0, None); k.fertig(c, r, k.relief(h, .9, .03, nrm))


lamellen('lamelle', 'wand', .55, .12, .5); lamellen('dachlamelle', None, .36, .16, .28)
K.farbton('dachblech', (.42, .43, .43), rau=.55, schmutz=.4, var=.08, dichte=.24)       # Dachaufbauten sieht man nur von weitem: wenig Platz im Bogen
K.eisen('eisen', rost=.12)


def paneel(name, fugen_y=(), fugen_x=()):
    """Blechpaneel in der Hausfarbe mit Schattenfugen an festen Stellen: in allen Teilen gleich, darum laufen sie über die ganze Fassade durch"""
    k = K._neu(name, 'wand', .5); c = k.mix(k.spanne(k.rauschen(.7, 2, versatz=2.2), .3, .7), (.74, .74, .74), (.80, .80, .80)); linie = None
    for v, orte in ((k.y, fugen_y), (k.x, fugen_x)):
        for o in orte:
            f = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', v, o)), .009, .016, 1, 0); linie = f if linie is None else k.math('MAXIMUM', linie, f)
    if linie is not None:
        c = k.mix(linie, c, (.10, .10, .10))
    c, r, nrm = K._altern(k, c, .42, .2, .03, .12, 0, FEIN, 0, 0, None); k.fertig(c, r, nrm)   # die Fuge nur als Farbe: ein Bildpunkt breit ergäbe sie als Relief helle Striche auf dunklem Blech


paneel('paneel'); paneel('paneel_band', (.52,), (X0, X1)); paneel('paneel_sims', (HE - .4,), (X0, X1))


def stegblech():
    """Dunkle Metallbrüstung des Art déco: stehende Stege und ein Rahmen, als Relief gebacken"""
    k = K._neu('steg', None, .6); q = k.math('FRACT', k.math('DIVIDE', k.plus(k.math('ABSOLUTE', k.x), .055), .245)); steg = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', q, .5)), .10, .16, 1, 0)
    rand = k.math('MAXIMUM', k.spanne(k.y, .10, .12, 1, 0), k.spanne(k.y, 1.03, 1.05)); h = k.math('MAXIMUM', steg, rand)
    c, r, nrm = K._altern(k, k.mix(h, (.075, .048, .026), (.17, .105, .05)), .38, .3, .12, .15, 0, FEIN, 0, 0, None); k.fertig(c, r, k.relief(h, .9, .03, nrm))


stegblech()


def scheibe(name, farbe, tint='akzent', store=(), rahmen=(), rb=.05, sprossen=(), rahmenfarbe=(.035, .036, .04), vorhang=0., dichte=.4, stoff=(.36, .345, .31), breit=.24, spiegel=1., rau=.06):
    """Fensterglas einer Fassade. store: heruntergelassene Lamellenjalousien (x0, x1, y unten, y oben) hinter dem Glas, darum getönt und gespiegelt wie die Scheibe; rahmen: Rechtecke (x0, y0, x1, y1), die einen gemalten Rahmen
    bekommen; sprossen: ('x' oder 'y', Ort, x0, y0, x1, y1)"""
    k = K._neu(name, tint, dichte); c = k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), farbe, tuple(x * 1.35 for x in farbe)); zwischen = lambda v, p, q: k.mal(k.math('GREATER_THAN', v, p), k.math('LESS_THAN', v, q))
    if vorhang:   # helle Gardinen zu beiden Seiten einer Scheibe
        falten = k.spanne(k.rauschen(11, 2, sx=1, sy=.03, versatz=6.6), .3, .7, .6, 1.)
        for x0, y0, x1, y1 in rahmen:
            w = (x1 - x0) * breit; da = k.math('MAXIMUM', zwischen(k.x, x0, x0 + w), zwischen(k.x, x1 - w * .8, x1)); c = k.mix(k.mal(da, vorhang), c, k.farbmal(stoff, k.vek(falten, falten, falten)))
    for x0, x1, y0, y1 in store:
        lam = k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.y, .055)), .5)), .28, .42, 1., .55); hell = tuple(min(.50, x * 1.0 + .17) for x in farbe)
        c = k.mix(k.mal(zwischen(k.x, x0, x1), zwischen(k.y, y0, y1)), c, k.farbmal(hell, k.vek(lam, lam, lam)))
    holz = None
    for x0, y0, x1, y1 in rahmen:
        d = k.math('MAXIMUM', k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.x, (x0 + x1) / 2)), (x1 - x0) / 2), k.math('SUBTRACT', k.math('ABSOLUTE', k.math('SUBTRACT', k.y, (y0 + y1) / 2)), (y1 - y0) / 2))
        f = k.mal(k.spanne(d, -rb - .004, -rb), k.math('LESS_THAN', d, .002)); holz = f if holz is None else k.math('MAXIMUM', holz, f)
    for achse, o, x0, y0, x1, y1 in sprossen:
        f = k.mal(k.spanne(k.math('ABSOLUTE', k.math('SUBTRACT', k.x if achse == 'x' else k.y, o)), rb * .5, rb * .42), k.mal(zwischen(k.x, x0, x1), zwischen(k.y, y0, y1))); holz = f if holz is None else k.math('MAXIMUM', holz, f)
    if holz is None:
        return k.fertig(c, rau, None, glas=spiegel)
    k.fertig(k.mix(holz, c, rahmenfarbe), k.spanne(holz, 0, 1, rau, .45), None, glas=k.mal(k.math('SUBTRACT', 1., holz), spiegel))


GLAS_F, BRUEST_F, KLAR = (.36, .385, .41), (.20, .215, .23), (.035, .042, .048)
def email(name, farbe):
    """Brüstungsglas mit Farbe auf der Rückseite: matt gerechnet, sonst spiegelte es wie das Fenster darüber und die Bänder verschwanden in der Ferne"""
    k = K._neu(name, 'akzent', .25); k.fertig(k.mix(k.spanne(k.rauschen(.8, 2, versatz=4.4), .3, .7), farbe, tuple(x * 1.12 for x in farbe)), .34, None)


email('bruest', (.42, .45, .48))
for n, store in (('a', ()), ('b', ((X0, 0., 2.45, HG),)), ('c', ((0., X1, 1.55, HG),))):
    scheibe('glas_' + n, GLAS_F, store=store)
for n, store in (('a', ()), ('b', ((X0, 0., 2.35, HG),)), ('c', ((0., X1, 1.75, HG),))):
    scheibe('band_' + n, GLAS_F, store=store); scheibe('raster_' + n, GLAS_F, store=store)
SF = [(-1.25, .95, -.25, 2.95), (.25, .95, 1.25, 2.95)]; DF = [(X0 + .32, 1.15, -.2, HG), (.2, 1.15, X1 - .32, HG)]
for n, st, vo in (('a', (), .5), ('b', ((-1.2, -.3, 2.0, 2.9),), .0), ('c', ((.3, 1.2, 1.5, 2.9),), .5)):
    scheibe('stein_f' + n, KLAR, None, store=st, rahmen=SF, sprossen=[('y', 1.95, x0, y0, x1, y1) for x0, y0, x1, y1 in SF], vorhang=vo, dichte=.55)
for n, st in (('a', ()), ('b', ((.22, X1 - .34, 2.5, HG),)), ('c', ((X0 + .34, -.22, 1.9, HG),))):
    scheibe('deco_f' + n, KLAR, None, store=st, rahmen=DF, sprossen=[('y', 2.42, x0, y0, x1, y1) for x0, y0, x1, y1 in DF], dichte=.55)
WOHN = {'a': ((-1.15, -.2), (.35, 1.2)), 'b': ((.2, 1.15), (-1.2, -.35)), 'c': ((-1.2, .5), (.8, 1.25))}
for n, (t, f) in WOHN.items():
    scheibe('wohn_f' + n, KLAR, None, rahmen=[(t[0], .16, t[1], 2.5), (f[0], 1.05, f[1], 2.5)], sprossen=[('x', (t[0] + t[1]) / 2, t[0], .16, t[1], 2.5)] if t[1] - t[0] > 1.3 else (), vorhang=.8, dichte=.55)
STRANDF = {'strand_ft': [(-1.2, .16, 1.2, 2.55)], 'hotel_f': [(-1.2, .45, 1.2, 2.75)], 'strand_fs': [(-1.1, 1.0, -.1, 2.45), (.45, 1.0, 1.15, 2.45)]}   # Strandzeile: Schiebetür, Hotelfenster, Seitenfenster; weiße Rahmen
for n, r in STRANDF.items():   # an der Promenade hängt hinter fast jeder Scheibe eine weiße Gardine: dunkle Fenster machten aus weißen Häusern graubraune
    scheibe(n, (.10, .125, .14), None, rahmen=r, sprossen=[('x', (x0 + x1) / 2, x0, y0, x1, y1) for x0, y0, x1, y1 in r if x1 - x0 > .8], rahmenfarbe=(.80, .80, .78), vorhang=.95, dichte=.55, stoff=(.72, .71, .67), breit=.33)
scheibe('schau', (.045, .052, .056), None, dichte=.35); scheibe('gelaender', (.13, .16, .165), None, dichte=.25); scheibe('gelaender_hell', (.44, .48, .49), None, dichte=.25)


def mosaik(name, mass=.15):
    """Kleine Fliesen in der Akzentfarbe des Hauses, jede einen Hauch heller oder dunkler: die farbigen Brüstungsfelder an der Avenida Atlântica"""
    k = K._neu(name, 'akzent', .5); u, v = k.math('DIVIDE', k.plus(k.x, 30.), mass), k.math('DIVIDE', k.plus(k.y, 30.), mass); w = k.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); k.setze(w.inputs['Vector'], k.vek(k.math('FLOOR', u), k.math('FLOOR', v), 0.))
    ab = lambda q: k.math('SUBTRACT', .5, k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', q), .5))); fuge = k.spanne(k.math('MINIMUM', ab(u), ab(v)), .04, .10, 1, 0); f = k.mal(k.spanne(w.outputs['Value'], 0, 1, .74, .90), k.spanne(fuge, 0, 1, 1., .82)); k.fertig(k.vek(f, f, f), .32)


mosaik('fliese')
RH = [(-1.2, .95, 1.2, 3.35)]   # Fenster der Seiten und Rückseiten: getönt wie die Büros darüber, nicht als heller Milchglasfleck
scheibe('hof', (.050, .058, .064), None, store=((-1.2, -.4, 2.0, 3.35), (.4, 1.2, 2.55, 3.35)), rahmen=RH, sprossen=[('x', x, *RH[0]) for x in (-.4, .4)] + [('y', 2.55, *RH[0])], dichte=.5, spiegel=0., rau=.16)   # Folienglas: in Augenhöhe stehen gegenüber Häuser, der gespiegelte Himmel machte daraus weiße Milchglasscheiben


def bildflaeche(name, datei, w, h, y0=0., hell=.62, glas=.07, dichte=1.):
    """Ein gestelltes Bild, von vorn auf die Flächen geworfen, Mitte unten im Ursprung. Nur wenig Glas: die Scheiben der Türme spiegeln so stark, dass Laden und Halle sonst im Himmel verschwinden"""
    k = K._neu(name, None, dichte); t = k.n('ShaderNodeTexImage', extension='EXTEND'); t.image = bpy.data.images.load(vorbild(datei), check_existing=True)
    k.setze(t.inputs[0], k.vek(k.math('DIVIDE', k.plus(k.x, w / 2), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h), 0.)); k.fertig(k.farbmal(t.outputs[0], (hell, hell, hell)), .08 if glas else .5, None, glas=glas)


def leuchtschrift(name, datei, zeile, n, w, h, grund, schrift, x0=0., y0=0., dichte=1.):
    """Schild mit aufgesetzten Buchstaben"""
    k = K._neu(name, None, dichte); u, v = k.math('DIVIDE', k.plus(k.x, w / 2 - x0), w), k.math('DIVIDE', k.math('SUBTRACT', k.y, y0), h)
    def wort(dv):
        t = k.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(vorbild(datei), check_existing=True); q = k.plus(v, dv); k.setze(t.inputs[0], k.vek(u, k.math('DIVIDE', k.plus(q, zeile), n), 0.)); return k.mal(k.grau(t.outputs[0]), k.mal(k.spanne(q, .01, .03), k.spanne(q, .99, .97)))
    s = wort(0); c = k.mix(s, k.mix(k.mal(wort(.045), .7), grund, tuple(x * .3 for x in grund)), schrift); k.fertig(c, k.spanne(s, 0, 1, .38, .5), k.relief(s, .8, .012, k.rund(.003)[0]))


for i, (s, x) in enumerate(LAEDEN.items()):
    leuchtschrift('s_' + s, SCHRIFTBILD, i, len(LAEDEN), SB, SHO, x[2], x[3], dichte=1.15)
for s in AUSLAGEN:
    bildflaeche('a_' + s, s, AW, AH, hell=.50, dichte=1.15)
for s in 'abcdef':
    bildflaeche('halle_' + s, 'halle_' + s, 3., 5.1, y0=.1, hell=.62, dichte=.8)
bildflaeche('portal', 'portal', 2.1, 3.4, y0=.0, hell=.70, dichte=.9)


def lichtdecke():
    """Untersicht der Vordächer: weiße Platten mit runden Einbauleuchten"""
    k = K._neu('lichtdecke', None, .6); p, q = k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.plus(k.x, 9.), .75)), .5), k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', k.z, .75)), .5); r = k.math('SQRT', k.plus(k.mal(p, p), k.mal(q, q)))
    k.fertig(k.mix(k.spanne(r, .10, .12, 1, 0), k.mix(k.spanne(k.math('MAXIMUM', k.math('ABSOLUTE', p), k.math('ABSOLUTE', q)), .485, .495), (.60, .60, .58), (.25, .25, .25)), (.98, .92, .78)), .5, None)


lichtdecke()

# ---------- Obergeschosse ----------
def feld(name, fam, gew, achse=None, **kw):
    return K.teil(name, 'og', voll=1, breite=BF, familie=fam, gewicht=gew, achse=achse or fam, **kw)


def deckel(b, z0, z1, unten=True, oben=True):
    """Schließt die Fuge zum Geschoss darüber und darunter: von unten sieht man nicht hinter das Glas"""
    if oben:
        boden(b, X0, X1, HG, z0, z1, 'dunkel', unten=True)
    if unten:
        boden(b, X0, X1, .012, z0, z1, 'dunkel')               # etwas über der Geschossgrenze: genau darauf flimmerte sie gegen die Oberseite des Erdgeschosses


MODERN, STEIN = ['glas', 'band', 'raster', 'wohn'], ['stein', 'deco']


def halbe(b, w, y0, y1, z0, z1, mat, aussen=True):
    """Halbe Pfosten an beiden Feldrändern: zwei Nachbarfelder ergeben einen ganzen. Vorn, innen und (für die Hausecke) außen geschlossen"""
    for s in (-1, 1):
        xa, xb = sorted((s * BF / 2, s * (BF / 2 - w))); kasten(b, xa, y0, z0, xb, y1, z1, mat, 'hou' + ('l' if s < 0 else 'r'))
    if aussen:
        enden(b, y0, y1, z0, z1, mat)


def enden(b, y0, y1, z0, z1, mat):
    """Außenseiten an beiden Feldrändern, an der Wandebene geteilt: beim Backen steckt der hintere Teil in der Wand und wird schwarz. In einem Stück gebacken zog sich das Schwarz bis nach vorn und stand an jeder Hausecke als dunkler Strich"""
    for s in (-1, 1):
        for p, q in ((z0, min(z1, 0.)), (max(z0, 0.), z1)):
            if q > p + .001:
                wange(b, s * BF / 2, y0, y1, p, q, mat, s)


def riegel(b, y0, y1, z0, z1, mat, ohne='', x0=X0, x1=X1):
    kasten(b, x0, y0, z0, x1, y1, z1, mat, 'h' + ohne)


# Jede Familie hat einen Rahmen (f_...), der einmal gebacken wird, und drei Verglasungen (g_...), die sich nur in Jalousien und Gardinen unterscheiden; zusammengesetzt wird beim Schreiben wie bei den Läden
FRONT, OBEN = {}, []


def fenster_in(b, x0, y0, x1, y1, z):
    """Hier kommt eine Verglasung hin, an derselben Stelle ausgeschnitten, an der sie gebacken ist"""
    FRONT.setdefault(b.name, []).append(([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (x0, y0, x1, y1)))


def verglasung(fam, x0, y0, x1, y1, gewicht, mat=None):
    for n, g in zip('ab', (6, 3)):   # zwei Fassungen: jede weitere kostet in jedem Häuserblock zwei Zeichenaufrufe
        b = K.teil('g_%s_%s' % (fam, n), 'og'); RE(b, x0, y0, x1, y1, .02, (mat or fam + '_') + n); OBEN.append(('%s_%s' % (fam, n), 'f_' + fam, b.name, None, [], {'gewicht': round(g * gewicht, 2)}))


if 1:   # die sechs Hausarten; wohn folgt weiter unten
    b = feld('f_glas', 'glas', 1); RE(b, X0, 0, X1, .92, -.04, 'bruest'); fenster_in(b, X0, .92, X1, HG, -.04); verglasung('glas', X0, .92, X1, HG, 1); halbe(b, .045, 0, HG, -.04, .10, 'paneel'); kasten(b, -.045, 0, -.04, .045, HG, .10, 'paneel', 'hou'); riegel(b, .875, .965, -.04, .02, 'paneel', 'lr'); deckel(b, -.04, 0)   # Pfosten in der Hausfarbe: die halbe Fernmaske verbreitert farbiges Glas um einen Punkt und fraß Pfosten aus blankem Aluminium auf
    b = feld('f_band', 'band', 1); riegel(b, 0, 1.05, -.12, 0, 'paneel_band', 'ulr'); riegel(b, HG - .4, HG, -.12, 0, 'paneel_band', 'olr'); fenster_in(b, X0, 1.05, X1, HG - .4, -.12); verglasung('band', X0, 1.05, X1, HG - .4, .7); halbe(b, .055, 1.05, HG - .4, -.12, .0, 'paneel'); kasten(b, -.035, 1.05, -.12, .035, HG - .4, .0, 'paneel', 'hou')   # Pfosten in der Hausfarbe: schräg gesehen verdecken sie das Glas, und dunkle machten aus einem weißen Turm einen schwarz gestreiften
    b = feld('f_raster', 'raster', 1); halbe(b, .28, 0, HG, -.10, .41, 'beton'); xa, xb = X0 + .28, X1 - .28   # Stützen, Riegel, Brüstung; der Fuß der Stützen ist unten geschlossen
    for x in (X0, xb):
        boden(b, x, x + .28, 0, -.10, .41, 'beton', unten=True); boden(b, x, x + .28, HG, -.10, .41, 'beton')
    riegel(b, HG - .62, HG, -.10, .41, 'beton', 'lr', xa, xb); riegel(b, 0, .85, -.10, .14, 'beton', 'lr', xa, xb); fenster_in(b, xa, .85, xb, HG - .62, -.10); verglasung('raster', xa, .85, xb, HG - .62, .6); kasten(b, -.035, .85, -.10, .035, HG - .62, -.02, 'dunkel', 'hou')
    b = feld('f_stein', 'stein', 1); verglasung('stein', SF[0][0], SF[0][1], SF[1][2], SF[1][3], .5, 'stein_f')                  # zwei Fenster je Feld: Laibung, gemalter Rahmen mit Relief, Steinbank
    for xa, xb in ((X0, -1.25), (-.25, .25), (1.25, X1)):
        RE(b, xa, .95, xb, 2.95, 0, 'stein')
    RE(b, X0, 0, X1, .95, 0, 'stein'); RE(b, X0, 2.95, X1, HG, 0, 'stein')
    for x0, y0, x1, y1 in SF:
        b.zug([(0, 0), (0, -.20)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'stein'); fenster_in(b, x0, y0, x1, y1, -.20); kasten(b, x0 - .06, y0 - .09, 0, x1 + .06, y0 + .004, .07, 'stein', 'h')
    b = feld('f_deco', 'deco', 1); verglasung('deco', DF[0][0], DF[0][1], DF[1][2], DF[1][3], .5, 'deco_f'); halbe(b, .32, 0, HG, -.14, .16, 'stein'); kasten(b, -.2, 0, -.14, .2, HG, .16, 'stein', 'hu')
    for x0, x1 in ((X0, X0 + .32), (X1 - .32, X1)):
        boden(b, x0, x1, 0, -.14, .16, 'stein', unten=True); boden(b, x0, x1, HG, -.14, .16, 'stein')
    boden(b, -.2, .2, 0, -.14, .16, 'stein', unten=True)
    for x0, y0, x1, y1 in DF:                               # Metallbrüstung, die Stege sind gebacken; darüber das Fenster
        fenster_in(b, x0, y0, x1, y1, -.14); kasten(b, x0, 0, -.14, x1, y0, -.02, 'steg', 'hlr')

TB, XB = 1.35, 1.40   # Ausladung und halbe Breite der Balkone; jeder steht für sich, darum ist er auch an der Hausecke zu
for n, (t, f) in WOHN.items():                             # jede Achse zieht einmal: Balkone und glatte Fenster stehen in Reihen übereinander
    b = feld('wohn_' + n, 'wohn', {'a': 2, 'b': 2, 'c': 1}[n], 'wohn_' + n, **({'korb': [-XB, 0, XB, 1.22, TB]} if n != 'b' else {}))   # korb: Balkon als einfacher Körper in der Ferne und weit oben
    if n != 'b':
        kasten(b, -XB, 0, 0, XB, .16, TB, 'beton', 'hu'); boden(b, -XB, XB, 0, 0, TB, 'decke', unten=True); kasten(b, -XB, .16, TB - .05, XB, 1.18, TB - .03, 'gelaender', 'uo'); kasten(b, -XB, 1.18, TB - .06, XB, 1.22, TB - .02, 'alu', '')
        for x in (-XB, XB - .02):
            kasten(b, x, .16, 0, x + .02, 1.18, TB - .05, 'gelaender', 'vhu')
    else:                                                   # französisches Fenster mit einer Glasscheibe davor
        kasten(b, t[0] - .04, .2, .05, t[1] + .04, 1.18, .07, 'gelaender', ''); RE(b, min(t[0], f[0]), 0, max(t[1], f[1]), .16, 0, 'beton')
    l, r = sorted((t, f)); yl, yr = (.16 if l == t else 1.05), (.16 if r == t else 1.05); L, Q = [(l[0], yl), (l[1], yl), (l[1], 2.5), (l[0], 2.5)], [(r[0], yr), (r[1], yr), (r[1], 2.5), (r[0], 2.5)]
    RE(b, X0, 0, l[0], 2.5, 0, 'beton'); RE(b, l[1], .16, r[0], 2.5, 0, 'beton'); RE(b, r[1], 0, X1, 2.5, 0, 'beton'); RE(b, X0, 2.5, X1, HG, 0, 'beton'); RE(b, f[0], .16, f[1], 1.05, 0, 'beton')
    for q in (L, Q):
        b.zug([(0, 0), (0, -.14)], q, 'beton'); RE(b, q[0][0], q[0][1], q[1][0], q[2][1], -.14, 'wohn_f' + n)

# Strandzeile (Copacabana): weiße und beige Wohn- und Hotelblöcke. Zur Straße Balkone über die ganze Hausbreite, an den Seiten glatte Wände mit Fenstern und Klimageräten
def wand_mit(b, oeff, glas):
    """Wand mit rechteckigen Öffnungen samt Laibung und Glas; oeff von links nach rechts"""
    x = X0
    for x0, y0, x1, y1 in oeff:
        RE(b, x, 0, x0, HG, 0, 'putz'); RE(b, x0, 0, x1, y0, 0, 'putz'); RE(b, x0, y1, x1, HG, 0, 'putz'); b.zug([(0, 0), (0, -.14)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'putz'); RE(b, x0, y0, x1, y1, -.14, glas); x = x1
    RE(b, x, 0, X1, HG, 0, 'putz')


for n, fam in (('strand_a', 'strand'), ('strand_b', 'strandglas'), ('strand_c', 'strandfliese')):
    b = feld(n, fam, 1, vorn=1, korb=[X0, 0, X1, 1.2, TB], kernton='#dcd9d1'); wand_mit(b, STRANDF['strand_ft'], 'strand_ft'); kasten(b, X0, 0, 0, X1, .16, TB, 'putz', 'hu'); boden(b, X0, X1, 0, 0, TB, 'untersicht', unten=True)
    if fam != 'strandglas':                                     # verputzte Brüstung mit Abdeckung
        kasten(b, X0, .16, TB - .12, X1, 1.10, TB, 'fliese' if fam == 'strandfliese' else 'putz', 'uo'); kasten(b, X0, 1.10, TB - .15, X1, 1.16, TB + .03, 'putz', '')
        for x in (X0, X1 - .06):                           # niedrige Wange: schließt den Balkon am Hausende
            kasten(b, x, .16, 0, x + .06, 1.10, TB - .12, 'putz', 'huv')
    else:                                                   # Glasbrüstung zwischen durchlaufenden Wandscheiben
        for x in (X0, X1 - .09):
            kasten(b, x, .16, 0, x + .09, HG, TB - .06, 'putz', 'hu')
        kasten(b, X0 + .09, .16, TB - .11, X1 - .09, 1.14, TB - .09, 'gelaender_hell', 'uolr'); kasten(b, X0 + .09, 1.14, TB - .125, X1 - .09, 1.19, TB - .075, 'alu', 'lr')
b = feld('hotel_a', 'hotel', 1, vorn=1); wand_mit(b, STRANDF['hotel_f'], 'hotel_f')   # Hotel: Raster aus Scheiben und Deckenband, davor ein Glasgeländer
halbe(b, .13, 0, HG - .40, 0, .42, 'putz'); kasten(b, X0, HG - .40, 0, X1, HG, .42, 'putz', 'h'); kasten(b, X0 + .13, .45, .34, X1 - .13, 1.20, .36, 'gelaender_hell', 'uolr'); kasten(b, X0 + .13, 1.20, .325, X1 - .13, 1.25, .375, 'alu', 'lr'); kasten(b, X0 + .13, 0, 0, X1 - .13, .45, .37, 'putz', 'hulr')
for n, g in (('s', 3), ('k', 1)):                           # Seiten; an jedem vierten Feld hängt ein Klimagerät
    b = feld('strand_' + n, 'strand', g, vorn=-1); wand_mit(b, STRANDF['strand_fs'], 'strand_fs')
    for x0, y0, x1, y1 in STRANDF['strand_fs']:
        kasten(b, x0 - .05, y0 - .07, 0, x1 + .05, y0 + .004, .06, 'putz', 'h')
    if n == 'k':
        kasten(b, .50, .44, 0, 1.12, .84, .30, 'dachblech', 'h')

b = K.teil('og_technik', 'og', art='technik', voll=1, breite=BF, gewicht=1)   # Technikgeschoss: Lamellenband
RE(b, X0, .3, X1, HG - .3, -.10, 'lamelle'); riegel(b, 0, .3, -.10, 0, 'paneel', 'ulr'); riegel(b, HG - .3, HG, -.10, 0, 'paneel', 'olr'); wange(b, X0, .3, HG - .3, -.10, 0, 'alu', 1); wange(b, X1, .3, HG - .3, -.10, 0, 'alu', -1)

# Dachkante: Blende der Brüstung; sie deckt zugleich die Köpfe der Pfosten und Stützen
b = K.teil('sims_metall', 'sims', breite=BF, familien=['glas', 'band']); b.profil([(0, -.10), (.13, -.10), (.13, 1.33), (-.27, 1.36), (-.27, 1.0)], 0, BF, 'paneel_sims')
b = K.teil('sims_beton', 'sims', breite=BF, familien=['raster', 'wohn']); b.profil([(0, -.05), (.44, -.05), (.44, .32), (0, .36)], 0, BF, 'beton')
b = K.teil('sims_putz', 'sims', breite=BF, familien=STRAND); b.profil([(0, -.05), (.44, -.05), (.44, .32), (0, .36)], 0, BF, 'putz')
b = K.teil('sims_stein', 'sims', breite=BF, familien=STEIN); b.profil([(0, -.70), (.18, -.70), (.18, -.56), (.24, -.50), (.24, -.28), (.40, -.08), (.44, .0), (.44, .14), (0, .22)], 0, BF, 'stein')

# Gesims über dem Erdgeschoss: darauf stehen die Stützen des Rasters und die Steinpfeiler, sonst endeten sie in der Luft. Alle Läufe bleiben unter 45 cm Tiefe: tiefere hören schon vor der Ecke auf
b = K.teil('band_beton', 'band', breite=BF, familien=['raster']); b.profil([(0, -.36), (.44, -.36), (.44, .02), (0, .05)], 0, BF, 'beton')
b = K.teil('sockel_stein', 'sockel', breite=1.2, boden=1, familien=STEIN); kasten(b, -.6, 0, 0, .6, .95, .20, 'granit', 'hu')   # füllt nur die freien Streifen neben der Hausecke: ohne ihn stand dort ein heller Pfosten bis zum Gehweg
b = K.teil('sockel_beton', 'sockel', breite=1.2, boden=1, familien=['raster', 'wohn', *STRAND]); kasten(b, -.6, 0, 0, .6, .6, .03, 'granit', 'hu')
b = K.teil('band_stein', 'band', breite=BF, familien=STEIN); b.profil([(0, -.42), (.24, -.42), (.24, -.30), (.32, -.20), (.38, -.18), (.38, -.03), (0, .06)], 0, BF, 'stein')

# ---------- Erdgeschoss, 6 m hoch, wird auf das Erdgeschoss des Hauses gedehnt ----------
ZG_ = -.22



def eg(name, art, gewicht=1, **kw):
    return K.teil(name, 'eg', art=art, voll=1, breite=BF, gewicht=gewicht, boden=1, **kw)


def gebaelk(b, mat, y=HE - .8, z=.12, ohne=''):
    """Band über dem Erdgeschoss: vorn, unten, oben und an den Hausecken geschlossen"""
    kasten(b, X0, y, ZG_, X1, HE, z, mat, 'hlr' + ohne); enden(b, y, HE, ZG_, z, 'paneel' if mat.startswith('paneel') else mat)


def hallenbild(b, x0, y0, x1, y1, z, z1=None):
    """Ausschnitt aus dem Bild der Halle, das hinter dem Glas liegt"""
    FRONT.setdefault(b.name, []).append(([(x0, y0, z), (x1, y0, z if z1 is None else z1), (x1, y1, z if z1 is None else z1), (x0, y1, z)], (x0, y0, x1, y1)))


def kapitell(b):
    """Schmales Band über den Pfeilern des Steinturms. Seine Stirn beginnt erst vor dem Pfeiler (z = .16): dahinter lag sie in derselben Ebene wie dessen Außenseite und flimmerte"""
    riegel(b, HE - .92, HE - .8, .0, .28, 'stein', 'olr')
    for s in (-1, 1):
        wange(b, s * BF / 2, HE - .92, HE - .8, .16, .28, 'stein', s)


def halle_vorn(b, tuer=False):
    """Hallenverglasung: durchgehendes Glas mit schmalen Pfosten, dahinter Empfang, Sitzgruppe oder Aufzüge"""
    gebaelk(b, 'paneel_sims', ohne='u'); riegel(b, 0, .10, ZG_, .02, 'granit'); hallenbild(b, X0, .10, X1, HE - .8, ZG_); halbe(b, .045, .10, HE - .8, ZG_, .04, 'alu')
    if not tuer:
        kasten(b, -.03, .10, ZG_, .03, HE - .8, -.06, 'alu', 'hou')
    riegel(b, 3.02, 3.10, ZG_, -.08, 'alu', 'lr', X0 + .045, X1 - .045); boden(b, X0, X1, HE - .8, ZG_, .12, 'lichtdecke', unten=True)


b = eg('f_halle', 'halle', 1, familien=MODERN); halle_vorn(b)
for s in 'abcdef':
    b = K.teil('p_halle_' + s, 'eg'); RE(b, X0, .10, X1, HE - .8, .02, 'halle_' + s)
    if s != 'c':                                            # die Aufzüge liegen hinter der Drehtür
        OBEN.append(('eg_halle_' + s, 'f_halle', b.name, None, [], {'gewicht': {'a': 2.4, 'b': .8, 'd': 1., 'e': .8, 'f': 1.}[s], **({'familien': STRAND} if s in 'def' else {})}))

# Drehtür unter einem weit ausladenden Vordach ohne Zugstangen
b = eg('f_tuer_glas', 'tuer', 1, familien=['glas', 'band', 'raster']); OBEN.append(('eg_tuer_glas', 'f_tuer_glas', 'p_halle_c', None, [], {})); halle_vorn(b, True); RD, n, YD = 1.02, 10, 2.55
P = [(RD * math.sin(t), ZG_ + RD * math.cos(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n + 1)]
for i, ((xa, za), (xb, zb)) in enumerate(zip(P, P[1:])):
    hallenbild(b, xa, .10, xb, YD, za, zb); b.viereck((xa, .03, za), (xb, .03, zb), (xb, .10, zb), (xa, .10, za), 'alu'); b.viereck((xa, YD, za), (xb, YD, zb), (xb, YD + .57, zb), (xa, YD + .57, za), 'alu')
    if i in (0, 3, 5, 7):
        stange(b, (xa, .03, za + .01), (xa, YD, za + .01), .055, 'alu', n=4)
b.flaeche([(x, YD + .57, z) for x, z in P], 'alu'); b.flaeche([(x, .03, z) for x, z in P[::-1]], 'granithell')
kasten(b, -.03, 1.0, ZG_ + RD - .02, .03, 1.06, ZG_ + RD + .05, 'alu', 'h')
kasten(b, X0 + .06, 3.12, -.1, X1 - .06, 3.40, 2.5, 'dunkel', 'hu'); boden(b, X0 + .06, X1 - .06, 3.12, -.1, 2.5, 'lichtdecke', unten=True)
kasten(b, X0 + .05, 0, .02, X1 - .05, .03, 2.0, 'granithell', 'hu')

# Portal des Steinturms: abgetrepptes Gewände, Bronzetüren mit Strahlengitter, zwei Wandlampen, Bronzedach
def steinpfeiler(b, tief=ZG_, w=.32):
    halbe(b, w, .95, HE - .8, tief, .16, 'stein')
    for s in (-1, 1):
        xa, xb = sorted((s * BF / 2, s * (BF / 2 - w))); kasten(b, xa, 0, tief, xb, .95, .20, 'granit', 'hu')


b = eg('eg_tuer_stein', 'tuer', 1, familien=STEIN); gebaelk(b, 'stein', z=.20); kapitell(b); boden(b, X0, X1, HE - .8, .2, .28, 'stein'); steinpfeiler(b); L = [(-1.05, .0), (1.05, .0), (1.05, 3.4), (-1.05, 3.4)]
b.zug([(.135, 0), (.135, -.02), (.07, -.02), (.07, -.24), (.0, -.24), (.0, -.62)], L[1:] + L[:1], 'stein', zu=False); RE(b, -1.05, 0, 1.05, 3.4, -.62, 'portal'); kasten(b, -1.178, 0, -.62, 1.178, .02, .06, 'granithell', 'hu')
RE(b, -1.18, 3.534, 1.18, HE - .8, .0, 'stein'); kasten(b, -1.25, 3.62, 0, 1.25, 3.84, 1.7, 'bronze', 'hu'); boden(b, -1.25, 1.25, 3.62, 0, 1.7, 'lichtdecke', unten=True)
kasten(b, -.75, 4.15, 0, .75, 5.0, .05, 'bronze', 'h')
for s in (-1, 1):
    x = s * 1.34; kasten(b, x - .05, 2.5, .16, x + .05, 2.6, .30, 'bronze', 'h'); dreh(b, [(0, 0), (.09, .0), (.10, .5), (0, .56)], x, .30, 6, 'lampe' if 'lampe' in K.mats else 'alu', y0=2.42)

# Halle des Steinturms: hohes Bronzefenster zwischen den Pfeilern, damit nicht jedes Feld ein Laden ist
b = eg('f_halle_stein', 'halle', 1, familien=STEIN); OBEN.extend((('eg_halle_stein', 'f_halle_stein', 'p_halle_a', None, [], {'gewicht': 2.4}), ('eg_halle_stein_b', 'f_halle_stein', 'p_halle_b', None, [], {'gewicht': .8}))); gebaelk(b, 'stein', z=.20); kapitell(b); boden(b, X0, X1, HE - .8, .2, .28, 'stein'); steinpfeiler(b); XA = X0 + .32
riegel(b, 0, .85, ZG_, .04, 'granit', 'lr', XA, -XA); hallenbild(b, XA, .85, -XA, HE - .8, ZG_); riegel(b, .85, .93, ZG_, -.06, 'bronze', 'lru', XA, -XA); riegel(b, 3.55, 3.68, ZG_, -.06, 'bronze', 'lr', XA, -XA)
for x in (XA + .03, -.41, .41, -XA - .03):
    kasten(b, x - .03, .93, ZG_, x + .03, HE - .8, -.09, 'bronze', 'hou')

# Hauseingang des Wohnturms: Nische mit Holz, Glastür, schmales Vordach, zwei Pflanzkübel
b = eg('f_tuer_wohn', 'tuer', 1, familien=['wohn']); OBEN.append(('eg_tuer_wohn', 'f_tuer_wohn', 'p_halle_c', None, [], {})); gebaelk(b, 'beton'); XN, ZN, YN = 1.12, -.95, 2.85; RE(b, X0, 0, -XN, HE - .8, 0, 'beton'); RE(b, XN, 0, X1, HE - .8, 0, 'beton'); RE(b, -XN, YN, XN, HE - .8, 0, 'beton')
wange(b, -XN, 0, YN, ZN, 0, 'holz', 1); wange(b, XN, 0, YN, ZN, 0, 'holz', -1); boden(b, -XN, XN, YN, ZN, 0, 'holz', unten=True); kasten(b, -XN, 0, ZN, XN, .02, .04, 'granithell', 'hu'); hallenbild(b, -XN, .12, XN, YN, ZN); RE(b, -XN, 0, XN, .12, ZN, 'dunkel')
for x in (-XN + .03, -.10, .95, XN - .03):
    kasten(b, x - .03, .02, ZN, x + .03, YN, ZN + .06, 'dunkel', 'hou')
kasten(b, -XN, 2.25, ZN, XN, 2.32, ZN + .055, 'dunkel', 'hlr'); kasten(b, .82, .95, ZN + .06, .86, 1.45, ZN + .10, 'alu', ''); kasten(b, -1.42, 3.0, 0, 1.42, 3.14, 1.6, 'dunkel', 'hu'); boden(b, -1.42, 1.42, 3.0, 0, 1.6, 'lichtdecke', unten=True)
hallenbild(b, -.9, 3.9, .9, 4.9, .012); b.zug([(.05, 0), (.05, .03), (0, .03), (0, .012)], [(-.9, 3.9), (.9, 3.9), (.9, 4.9), (-.9, 4.9)], 'dunkel')
for x in (-.3, .3):                                         # Oberlicht des Treppenhauses, dreigeteilt
    kasten(b, x - .02, 3.9, .012, x + .02, 4.9, .03, 'dunkel', 'hou')
for s in (-1, 1):
    x = s * 1.22; kasten(b, x - .24, 0, .12, x + .24, .55, .60, 'granit', 'u'); boden(b, x - .21, x + .21, .57, .15, .57, 'dunkel')
b.meta['pflanzen'] = [['kugel', s * 1.22, .555, .36, .78, 40 * s] for s in (-1, 1)]   # die Buchskugeln kommen als echte Pflanzen aus dem Flora-Paket (hauspflanzen.ts)

# Läden: zwei Fronten, Schilder und Auslagen einzeln gebacken, das Geschäft entsteht beim Schreiben
def glasfeld(b, x0, x1, y0, y1, z, u0=None, u1=None, m=1.32):
    """Schaufenster; ein Meter Auslage auf m Metern Glas"""
    u0 = max(-AW / 2, x0 / m) if u0 is None else u0; FRONT.setdefault(b.name, []).append(([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (u0, 0., min(AW / 2, u0 + (x1 - x0) / m), min(AH, (y1 - y0) / m))))


YS = {}
b = eg('front_m', 'laden', familien=MODERN); gebaelk(b, 'paneel_sims'); halbe(b, .16, 0, HE - .8, ZG_, .12, 'granithell'); XA, XT = X0 + .16, .42; YS['front_m'] = 3.06      # Aluminium: links Schaufenster, rechts die Tür, Leuchtschild, darüber Oberlicht
riegel(b, 0, .34, ZG_, -.02, 'granit', 'l', XA, XT); glasfeld(b, XA, XT, .34, 2.66, ZG_ + .02); kasten(b, XT, 0, ZG_, -XA, .02, .10, 'granithell', 'hu'); glasfeld(b, XT + .12, -XA - .06, .55, 2.36, ZG_ + .02, u0=.45)
RE(b, XT, 0, -XA, .55, ZG_ + .02, 'dunkel'); RE(b, XT, .55, XT + .12, 2.66, ZG_ + .02, 'dunkel'); RE(b, -XA - .06, .55, -XA, 2.66, ZG_ + .02, 'dunkel'); RE(b, XT + .12, 2.36, -XA - .06, 2.66, ZG_ + .02, 'dunkel'); kasten(b, XT + .16, .95, ZG_ + .02, XT + .20, 1.45, ZG_ + .07, 'alu', 'h')
kasten(b, XT - .05, 0, ZG_, XT + .05, 2.66, -.08, 'alu', 'hou'); kasten(b, (XA + XT) / 2 - .025, .34, ZG_, (XA + XT) / 2 + .025, 2.66, -.12, 'alu', 'hou'); kasten(b, XA, 2.66, ZG_, -XA, 2.76, -.04, 'alu', 'hlr')
kasten(b, XA, 2.76, ZG_, -XA, 3.86, .06, 'dunkel', 'hlr'); RE(b, XA, 3.86, -XA, HE - .8, ZG_, 'schau'); kasten(b, -.03, 3.86, ZG_, .03, HE - .8, -.10, 'alu', 'hou')
b = eg('front_d', 'laden', familien=STEIN); gebaelk(b, 'stein', z=.20); kapitell(b); boden(b, X0, X1, HE - .8, .2, .28, 'stein'); steinpfeiler(b); XA, XT = X0 + .32, .34; YS['front_d'] = 2.98   # Bronze zwischen Steinpfeilern
riegel(b, 0, .50, ZG_, .02, 'granit', 'l', XA, XT); glasfeld(b, XA + .05, XT - .05, .55, 2.55, ZG_ + .02, m=1.13); kasten(b, XT, 0, ZG_, -XA, .02, .10, 'granithell', 'hu'); glasfeld(b, XT + .16, -XA - .10, .62, 2.30, ZG_ + .02, u0=.50, m=1.13)
for x0, y0, x1, y1 in ((XA, .50, XA + .05, 2.62), (XT - .05, .50, XT, 2.62), (XA + .05, .50, XT - .05, .55), (XA + .05, 2.55, XT - .05, 2.62), (XT, 0, -XA, .62), (XT, .62, XT + .16, 2.62), (-XA - .10, .62, -XA, 2.62), (XT + .16, 2.30, -XA - .10, 2.62)):
    RE(b, x0, y0, x1, y1, ZG_ + .05, 'bronze')
for x0, y0, x1, y1 in ((XA + .05, .55, XT - .05, 2.55), (XT + .16, .62, -XA - .10, 2.30)):   # Falz zwischen Rahmen und Glas
    b.zug([(0, ZG_ + .05), (0, ZG_ + .02)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'bronze')
kasten(b, XT - .04, 0, ZG_, XT + .04, 2.62, -.04, 'bronze', 'hou'); kasten(b, XT + .19, .95, ZG_ + .05, XT + .23, 1.40, ZG_ + .10, 'messing' if 'messing' in K.mats else 'alu', 'h'); kasten(b, XA, 2.62, ZG_, -XA, 2.78, .04, 'bronze', 'hlr')
kasten(b, XA, 2.78, ZG_, -XA, 3.68, .0, 'dunkel', 'hlr'); kasten(b, XA, 3.68, ZG_, -XA, 3.80, .04, 'bronze', 'hlr'); RE(b, XA, 3.80, -XA, HE - .8, ZG_, 'schau')
for x in (XA + .02, -.4, .4, -XA - .02):
    kasten(b, x - .025, 3.80, ZG_, x + .025, HE - .8, -.10, 'bronze', 'hou')
for s in LAEDEN:
    b = K.teil('s_' + s, 'eg'); kasten(b, -SB / 2, 0, 0, SB / 2, SHO, .10, 's_' + s, 'h')
for s in AUSLAGEN:
    b = K.teil('a_' + s, 'eg'); RE(b, -AW / 2, 0, AW / 2, AH, .02, 'a_' + s)

# Markise der Strandlokale: helles Tuch unter dem Schild, ringsum geschlossen
b = K.teil('anbau_tuch', 'anbau', platz='mitte', dehnen=1, anteil=.8, vorn=1, fern=1, an=['laden_r_bar', 'laden_r_cafe', 'laden_r_pizza', 'laden_b_rest', 'laden_b_bar', 'laden_b_sucos']); XM = 1.30; Q = [(.02, 3.0), (1.45, 2.56), (1.45, 2.34), (1.42, 2.34), (1.42, 2.52), (.02, 2.95)]
for (z0, y0), (z1, y1) in zip(Q, Q[1:]):
    b.viereck((-XM, y0, z0), (-XM, y1, z1), (XM, y1, z1), (XM, y0, z0), 'tuch')
for s in (-1, 1):
    for i0, i1, i2, i3 in ((0, 5, 4, 1), (1, 4, 3, 2)):
        q = [(s * XM, Q[i][1], Q[i][0]) for i in (i0, i1, i2, i3)]; b.viereck(*(q if s < 0 else q[::-1]), 'tuch')
for x in (-XM + .06, XM - .06):
    stange(b, (x, 2.40, .0), (x, 2.50, 1.40), .03, 'alu', n=4)

# Seiten, Rückseite und Hof: raumhohe Öffnung zwischen Pfeilern, unten getöntes Glas, darüber ein Lamellenfeld der Haustechnik; dazwischen Anlieferung mit Stahltor, Tür und echtem Lamellengitter
b = eg('eg_rueck', 'fenster', 2, vorn=-1); gebaelk(b, 'beton', z=.06); kasten(b, X0, 0, 0, X1, .6, .03, 'granit', 'hu'); (xa, ya, xb, yb), yc = RH[0], 4.75
RE(b, X0, .6, X1, ya, 0, 'beton'); RE(b, X0, yc, X1, HE - .8, 0, 'beton'); RE(b, X0, ya, xa, yc, 0, 'beton'); RE(b, xb, ya, X1, yc, 0, 'beton'); b.zug([(0, 0), (0, -.20)], [(xa, ya), (xb, ya), (xb, yc), (xa, yc)], 'beton')
RE(b, xa, ya, xb, yb, -.20, 'hof'); kasten(b, xa, yb, -.20, xb, yb + .10, -.10, 'dunkel', 'hlr'); RE(b, xa, yb + .10, xb, yc, -.20, 'lamelle'); kasten(b, -.025, yb + .10, -.20, .025, yc, -.14, 'dunkel', 'hou'); kasten(b, xa - .06, ya - .09, 0, xb + .06, ya + .004, .06, 'granithell', 'h')
b = eg('eg_liefer', 'fenster', .25, vorn=-1, familien=['band', 'stein']); gebaelk(b, 'beton', z=.06)
for x0, y0, x1, y1 in ((X0, 0, -1.25, HE - .8), (-.15, 0, .35, 2.2), (1.3, 0, X1, 2.2), (-1.25, 3.0, X1, 3.4), (-.15, 2.2, X1, 3.0), (-1.25, 4.4, X1, HE - .8), (-1.25, 3.4, -.9, 4.4), (.9, 3.4, X1, 4.4)):
    RE(b, x0, y0, x1, y1, 0, 'beton')
for x0, x1, y1, m in ((-1.25, -.15, 3.0, 'lamelle'), (.35, 1.3, 2.2, 'blech')):   # Rolltor und Stahltür
    b.zug([(0, 0), (0, -.14)], [(x1, 0), (x1, y1), (x0, y1), (x0, 0)], 'beton', zu=False); RE(b, x0, 0, x1, y1, -.14, m); kasten(b, x0, 0, -.14, x1, .02, .05, 'granithell', 'hu')
kasten(b, .42, .98, -.14, .56, 1.04, -.08, 'alu', 'h'); kasten(b, .70, 2.42, 0, .95, 2.56, .16, 'dunkel', 'h'); b.zug([(0, 0), (0, -.16)], [(-.9, 3.4), (.9, 3.4), (.9, 4.4), (-.9, 4.4)], 'dunkel'); RE(b, -.9, 3.4, .9, 4.4, -.16, 'kammer')
for i in range(8):                                          # Lamellen, schräg nach außen
    y = 3.42 + i * .122; b.viereck((-.9, y, -.01), (.9, y, -.01), (.9, y + .12, -.10), (-.9, y + .12, -.10), 'blech')

# Hausnummern: eigene Schilder, damit das Haussystem im Umkreis von 25 m keine zweimal hängt
for fam, tuer, x, y, z, h in (('glas', 'eg_tuer_glas', 1.0, 3.14, 2.503, .24), ('stein', 'eg_tuer_stein', 0., 4.25, .053, .62), ('wohn', 'eg_tuer_wohn', 1.31, 2.05, .012, .24)):
    for i, nr in enumerate(NUMMERN):
        m = 'nr_%s_%d' % (fam, i); leuchtschrift(m, 'nummern', i, len(NUMMERN), h * 2, h, {'glas': (.045, .048, .052), 'stein': (.17, .105, .05), 'wohn': (.045, .048, .052)}[fam], (.86, .84, .78) if fam != 'stein' else (.80, .57, .20), x0=x, y0=y, dichte=1.1)
        b = K.teil('anbau_%s_nr_%s' % (fam, nr), 'anbau', platz='mitte', geschosse='eg', dehnen=1, einmal=1, an=[tuer], anteil=1, vorn=0, beiLaden=0); w = {'glas': .36, 'stein': .55, 'wohn': .17}[fam]; RE(b, x - w, y, x + w, y + h, z, m)

# ---------- Dach: je Hausart nur ein Aufbau, der sich wiederholt (jeder weitere kostet in jedem Häuserblock zwei Zeichenaufrufe); Wassertank nur auf den Steintürmen ----------
b = K.teil('dach_aufzug', 'dach', nur='flach', art='aufzug', gewicht=3, kernton='#868a8c', kernglas=[-1.67, 2.07, .35, 3.0], familien=['raster', 'wohn', *STEIN])   # Aufzugshaus, dahinter ein Lüftungskanal mit Hauben
kasten(b, -2.3, -.05, -1.7, 2.3, 3.6, 1.7, 'dachblech', 'ou'); kasten(b, -2.42, 3.6, -1.82, 2.42, 3.78, 1.82, 'dachblech', ''); kasten(b, -1.9, 2.2, 1.7, .4, 3.2, 1.74, 'dachlamelle', 'h'); kasten(b, .9, 0, 1.7, 1.8, 2.1, 1.75, 'dachblech', 'hu'); kasten(b, 1.62, 1.0, 1.75, 1.70, 1.10, 1.80, 'dunkel', 'h'); kasten(b, -1.6, 2.2, -1.74, 1.6, 3.2, -1.7, 'dachlamelle', 'v')
b = K.teil('dach_kuehl', 'dach', nur='flach', art='kuehler', gewicht=3, kernton='#77797a', familien=['glas', 'band'], kern=[[-2.97, 0], [2.97, 0], [2.97, 2.1], [-2.97, 2.1]])     # drei Rückkühler auf einem Rahmen
kasten(b, -3.1, .25, -1.0, 3.1, .42, 1.0, 'dunkel', '')
for x in (-2.05, 0, 2.05):
    kasten(b, x - .92, .42, -.95, x + .92, 2.1, .95, 'dachlamelle', 'u'); b.dreh([(.72, 2.1), (.72, 2.32), (0, 2.26)], x, 0, 8, 'dachblech')
for x, z in ((-2.9, -.8), (2.9, -.8), (2.9, .8), (-2.9, .8)):
    stange(b, (x, -.05, z), (x, .26, z), .14, 'eisen', n=4)
b = next(t for t in K.teile if t.name == 'dach_aufzug')
kasten(b, -2.6, .35, -3.05, 2.6, .95, -2.35, 'dachblech', ''); kasten(b, 1.9, .95, -3.05, 2.6, 1.7, -2.35, 'dachblech', 'u'); kasten(b, 1.75, 1.7, -3.2, 2.75, 1.85, -2.2, 'dachblech', '')
for x in (-2.2, 1.8):
    kasten(b, x - .05, -.05, -3.03, x + .05, .35, -2.37, 'eisen', 'ou')

b = K.teil('dach_tank', 'dach', nur='flach', art='tank', gewicht=1.6, familien=STEIN, kernton='#6f6256')            # Wassertank aus Holz auf Stahlbeinen
dreh(b, [(0, 1.6), (1.6, 1.6), (1.6, 4.6), (.0, 5.5)], 0, 0, 12, 'fass')
for x, z in ((-1., -1.), (1., -1.), (1., 1.), (-1., 1.)):
    stange(b, (x, -.05, z), (x, 1.6, z), .14, 'eisen', n=4)
for (xa, za), (xb, zb) in (((-1., -1.), (1., -1.)), ((1., -1.), (1., 1.)), ((1., 1.), (-1., 1.)), ((-1., 1.), (-1., -1.))):
    stange(b, (xa, .1, za), (xb, 1.5, zb), .05, 'eisen')

if PROBE:
    if PROBE == '1':   # im Probebild sitzen Verglasung und Auslage schon in ihren Fronten
        for t in K.teile:
            for ecken, _ in FRONT.get(t.name, ()):
                n = t.name[2:]; t.viereck(*ecken, 'halle_c' if 'halle' in n or 'tuer' in n else 'a_stube' if t.name.startswith('front') else {'stein': 'stein_fa', 'deco': 'deco_fa'}.get(n, n + '_a'))
    pruefen(K, a, 'h')

# ---------- Kachelbare Flächen: Ecken, Brüstungen, Brandwände; je Hausart eine Wandart ----------
if not REGELN:
    def kachel(name, tex, breite, hell, n=1024, nn=1024, orm=False, bunt=1.):
        from rampe import lade, von_srgb, nach_srgb
        lin = von_srgb(lade(K._tex(tex, 'color'), n)[:, :, :3]); g = lin.mean(2, keepdims=True); lin = g + (lin - g) * bunt; lin = lin / np.maximum(lin.reshape(-1, 3).mean(0), .02) * hell; c = nach_srgb(np.clip(lin, 0, 1)); d = 'hochhaus_k_' + name
        schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86); e = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': breite}
        schreibe(os.path.join(K.aus, d + '_n.webp'), lade(K._tex(tex, 'normal'), nn, True)[:, :, :3], 90); e['n'] = d + '_n.webp'; K.kacheln[name] = e
    def steinkachel(n=1024):
        """Dieselben Kalksteinschichten wie im Material quader, als kachelbares Bild für Hausecken und Brandwände: sechs Schichten auf einem Geschoss, die Stoßfugen im Wechsel versetzt"""
        from rampe import lade, von_srgb, nach_srgb
        t = 'Concrete034'; lin = von_srgb(lade(K._tex(t, 'color'), n)[:, :, :3]); g = lin.mean(2, keepdims=True); lin = (g + (lin - g) * .6) / np.maximum(lin.reshape(-1, 3).mean(0), .02) * .68   # die gebackenen Pfeiler daneben tragen Schmutz und Schatten: mit .80 stand der Eckstreifen als heller Pfosten da
        z = np.random.default_rng(7); u, v = np.meshgrid((np.arange(n) + .5) / n * 2, (np.arange(n) + .5) / n * 6); r = np.floor(v).astype(int); us = (u + (r % 2) * .5) % 2; s = np.floor(us).astype(int)
        ab = np.minimum((.5 - np.abs(v % 1 - .5)) * HG / 6, (.5 - np.abs(us % 1 - .5)) * HG / 2); tief = np.clip((ab - .003) / .005, 0, 1); lin = lin * (z.uniform(.94, 1.06, (6, 2))[r, s] * (.62 + .38 * tief))[:, :, None]
        nx, ny = (np.roll(tief, -1, 1) - np.roll(tief, 1, 1)) * -.45, (np.roll(tief, -1, 0) - np.roll(tief, 1, 0)) * -.45; nn = lade(K._tex(t, 'normal'), n, True)[:, :, :3] * 2 - 1; nn = nn + np.stack((nx, ny, nx * 0), 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        d = 'hochhaus_k_stein'; c = nach_srgb(np.clip(lin, 0, 1)); schreibe(os.path.join(K.aus, d + '_c.webp'), c, 88); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 86); schreibe(os.path.join(K.aus, d + '_n.webp'), nn / 2 + .5, 90)
        K.kacheln['stein'] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': HG, 'n': d + '_n.webp'}
    def metallkachel(n=1024):
        """Blechkassetten für Ecken und Brandwände der Glastürme: je Geschoss ein Brüstungsband und darüber hohe Tafeln, drei je Breite, mit offenen Schattenfugen. Das Foto MetalPlates009 allein sah auf großen Flächen aus wie gestapelte Kisten"""
        from rampe import nach_srgb
        z = np.random.default_rng(11); u, v = np.meshgrid((np.arange(n) + .5) / n * 3, (np.arange(n) + .5) / n * HG); s = np.floor(u).astype(int); r = (v > .95).astype(int)
        ax = (.5 - np.abs(u % 1 - .5)) * HG / 3; ay = np.minimum(np.abs(v - .95), np.minimum(v, HG - v)); ab = np.minimum(ax, ay); tief = np.clip((ab - .007) / .006, 0, 1); kante = np.exp(-np.maximum(ab - .013, 0) / .05)
        lin = z.uniform(.965, 1.035, (2, 3))[r, s] * (.20 + .80 * tief) * (1 - .05 * kante); lin = np.clip(lin / lin.mean() * .80, 0, .97)[:, :, None] * np.ones(3)
        beule = lambda w: .012 * np.sin(w * 2 * np.pi)   # Blech liegt nie ganz eben: jede Tafel spiegelt den Himmel ein wenig anders
        nx = (np.roll(tief, -1, 1) - np.roll(tief, 1, 1)) * -.45 + beule(u % 1) + z.uniform(-.008, .008, (2, 3))[r, s]; ny = (np.roll(tief, -1, 0) - np.roll(tief, 1, 0)) * -.45 + z.uniform(-.008, .008, (2, 3))[r, s]
        nn = np.stack((nx, ny, np.ones_like(nx)), 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); d = 'hochhaus_k_metall'; c = nach_srgb(lin)
        schreibe(os.path.join(K.aus, d + '_c.webp'), c, 90); schreibe(os.path.join(K.aus, d + '_c_k.webp'), halb(c), 88); schreibe(os.path.join(K.aus, d + '_n.webp'), nn / 2 + .5, 92)
        K.kacheln['metall'] = {'c': d + '_c.webp', 'c_k': d + '_c_k.webp', 'breite': HG, 'n': d + '_n.webp'}
    metallkachel(); kachel('beton', 'Concrete034', 2.4, .69, bunt=.45)   # dasselbe Foto wie im Material beton: sonst hebt sich der Randstreifen an der Hausecke ab
    steinkachel(); kachel('dach', 'Gravel022', 1.6, .42, bunt=.35)

    kachel('putz', 'Plaster001', 2.0, .90, nn=512, bunt=.5)   # Strandzeile

K.teile.sort(key=lambda t: -(t.grenzen()[1][1] - t.grenzen()[0][1]))
GESCHAEFTE = OBEN + [('laden_' + s, 'front_' + x[4], 'a_' + x[5], 's_' + s, [], {'gewicht': x[6], 'vorn': 1, 'familien': WER.get(s, STRAND)}) for s, x in LAEDEN.items()]; ALLE = '_alle_hochhaus'
JS, NETZE = lade_vorlage(K, ALLE) if REGELN else backe_mit_laeden(K, ALLE, GESCHAEFTE, FRONT, ('front_', 's_', 'a_', 'f_', 'g_', 'p_'), YS)

REGELSATZ = {
    'feld': [2.8, 3.4], 'geschoss': 3.7, 'erdgeschoss': 6.0, 'rand': .35,
    'wand': {'name': 'metall', 'kachel': 'metall', 'abplatzen': 0, 'feucht': .1, 'algen': 0, 'flecken': .05, 'rau': .5, 'gewicht': 1, 'familien': ['glas', 'band'], 'farben': ['#2b3036', '#4a5058', '#8c9299', '#b9bdc1', '#1c1f23', '#d3d5d6']},
    'waende': [
        {'name': 'beton', 'kachel': 'beton', 'abplatzen': 0, 'feucht': .25, 'algen': 0, 'flecken': .12, 'laufspuren': .3, 'gewicht': 1, 'familien': ['raster', 'wohn'], 'farben': ['#d2cfc8', '#bdb9b1', '#dedad1', '#99958e', '#c4bbad', '#7d7a75', '#b3a08f']},
        {'name': 'stein', 'kachel': 'stein', 'abplatzen': 0, 'feucht': .25, 'algen': 0, 'flecken': .12, 'laufspuren': .35, 'gewicht': 1, 'familien': ['stein', 'deco'], 'farben': ['#d9cfba', '#cabfa9', '#bab09f', '#ddd7ca', '#9c9184', '#b08a72', '#c9b79a']},
    ],
    # Akzent = Glastönung: graublau, graugrün, bronze, grau, fast schwarz, silberblau
    'farben': {'wand': ['#8c9299'], 'akzent': ['#5b7080', '#5f716b', '#6e6253', '#5c646b', '#343b41', '#7b8b96', '#4c5c66', '#66767c']},
    'dach': {'form': 'flach', 'neigung': 0, 'ueberstand': 0, 'kachel': 'dach', 'farbe': '#c9c8c4', 'jeQm': .007, 'attika': 1.3},
    'balkon': 0, 'edel': 0, 'band': 1, 'dg': 0, 'krone': 0, 'symmetrie': 0, 'tueren': {'abstand': 26, 'mitte': .7, 'wand': 6}, 'hof': {'fenster': 1},
    'staffel': {'ab': 45, 'anteil': .75, 'einzug': [2.5, 6], 'stufen': 2, 'hoehe': [.12, .4]}, 'technik': {'jede': 16}, 'streuung': .07, 'glas': {'spiegel': .75, 'ton': .6},
}
NUR_STRAND = lambda n: n.startswith(('strand_', 'hotel_', 'laden_r_', 'laden_b_', 'sims_putz', 'anbau_tuch', 'eg_halle_d', 'eg_halle_e', 'eg_halle_f'))
spielart(K, JS, NETZE, 'hochhaus', [(t['name'], {}) for t in JS['teile'] if not NUR_STRAND(t['name'])], REGELSATZ, ['metall', 'beton', 'stein', 'dach'])

# Strandzeile: 10 bis 13 Geschosse, weiß und beige verputzt, je Haus eine Balkonart
JEDER = {'familien': None}; PUTZ = ['#ffffff', '#fdfdfd', '#fffefa', '#f4f6f7', '#fefcf6', '#fbf8f0', '#ffffff', '#f0f3f4', '#fcf8ee', '#f9f5eb', '#fbf5f0', '#f7f2e6']   # das Haussystem gibt dem Nachbarn die entfernteste Farbe der Liste: ein einziger brauner Ton stünde darum an jedem zweiten Haus. Im Schatten wirkt schon ein sattes Creme senfgelb
FLIESEN = ['#8fbdb7', '#86a7c6', '#d3aea2', '#dccdaa', '#a9c9b6', '#c3d3dc']
for ART, SCHILDER in (('hochhaus_strand', ('r_',)), ('hochhaus_strand_br', ('b_', 'r_surf', 'r_pizza'))):   # dieselben Häuser, in Brasilien mit portugiesischen Schildern
  spielart(K, JS, NETZE, ART, [('strand_a', {}), ('strand_b', {}), ('strand_c', {}), ('hotel_a', {}), *[(n, {'familie': f, 'achse': f + '_s'}) for f in STRAND for n in ('strand_s', 'strand_k')], *[('laden_' + s, {}) for s in LAEDEN if s.startswith(SCHILDER)],
    ('eg_tuer_wohn', JEDER), ('eg_tuer_glas', {'familien': ['hotel']}), ('eg_halle_d', JEDER), ('eg_halle_e', JEDER), ('eg_halle_f', JEDER), ('eg_rueck', JEDER), ('eg_liefer', JEDER), ('sims_putz', {}), ('anbau_tuch', {}), ('dach_aufzug', JEDER), ('sockel_beton', JEDER),
    *[(t['name'], {}) for t in JS['teile'] if t['name'].startswith('anbau_wohn_nr_')]], {
    **REGELSATZ, 'feld': [2.9, 3.5], 'geschoss': 3.3, 'erdgeschoss': 5.2, 'wand': {'name': 'putz', 'kachel': 'putz', 'abplatzen': 0, 'feucht': .08, 'algen': 0, 'flecken': .04, 'laufspuren': .15, 'gewicht': 1, 'farben': PUTZ}, 'waende': [],
    'farben': {'wand': PUTZ, 'akzent': FLIESEN}, 'dach': {**REGELSATZ['dach'], 'attika': 1.1}, 'band': 0, 'tueren': {'abstand': 22, 'mitte': .5, 'wand': 6},
    'haus': {'breite': [12, 28], 'traufsprung': 3.4}, 'staffel': None, 'technik': None, 'streuung': 0}, ['putz', 'dach'])
