# Weidetiere: blender -b --factory-startup -P scripts/blender/tiere_weide.py -- <kuh|schaf|ziege> [schnell]
# Kuh nach Fotos von Braunvieh, Grauvieh und Fleckvieh (gemeinfrei, iNaturalist): waagerechter Rücken mit kantigen Hüfthöckern, tiefer Bauch, Euter, Wamme,
# keilförmiger Kopf mit breiter Stirn, nacktem feuchtem Flotzmaul, waagerechten Ohren mit hellem Haar innen, zwei Klauen mit Afterklauen, Schwanz mit Quaste
# Schaf nach Fotos von Suffolk, Swaledale und weißen Bergschafen (gemeinfrei, iNaturalist): runder Wollkörper auf dünnen kurzhaarigen Beinen, nacktes Gesicht mit leicht gebogener Nase, gelbe Augen mit quer liegender Pupille
import os, sys, json, math, hashlib, pickle, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tiere_lib import *
import tiere_bein
# Große Teile gehen hier bis 15 cm weit weich ineinander über. Jedes Teil muss so weit auch mitgerechnet werden, sonst springt das Feld an seinem Kasten und die Haut reißt auf
_feld = Koerper.feld; Koerper.feld = lambda s, p, nah=.16: _feld(s, p, nah if nah is None else max(nah, .16))

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['kuh']; ART = arg[0]; SCHNELL = 'schnell' in arg
FERTIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/models/tiere')); os.makedirs(FERTIG, exist_ok=True); leeren()
# Zwischenlager wie beim Lama: ein abgebrochener Lauf macht beim nächsten Mal weiter, an ihren Platz kommen die Dateien erst zusammen am Ende
ZIEL = os.path.join(tempfile.gettempdir(), 'rampe-tiere', ART + ('-schnell' if SCHNELL else '')); os.makedirs(ZIEL, exist_ok=True)
SELBST, BIB = (open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf8').read() for f in (os.path.basename(__file__), 'tiere_lib.py')); marke = lambda *t: hashlib.md5('|'.join(t).encode()).hexdigest()
BIB += open(tiere_bein.__file__, encoding='utf8').read()
KUH = ART == 'kuh'; ZIE = ART == 'ziege'; LAENGE = .03 if KUH or ZIE else .068
def pt(p, r, b, l=.008, f=1.): return dict(p=p, r=r, b=b if b is None or isinstance(b, dict) else {b: 1.}, l=l, f=f)

# ---------- Kopfraum: x quer, a vom Genick zum Maul, h zur Stirn hin ----------
KW = 50. if KUH else 42.; KO = vek(0, 1.375, 1.085) if KUH else vek(0, .872, .440) if ZIE else vek(0, .748, .400); KA = vek(0, -math.sin(math.radians(KW)), math.cos(math.radians(KW))); KH = vek(0, math.cos(math.radians(KW)), math.sin(math.radians(KW)))
def kr(x, a, h): return tuple(float(v) for v in KO + vek(x, 0, 0) + KA * a + KH * h)
def kopfraum(p): q = p - KO; return np.abs(p[:, 0]), q @ KA, q @ KH
AUGE = dict(p=kr(.0920, .168, .046), r=.0262, blick=tuple(float(v) for v in norm(vek(.90, 0, 0) + KA * .26 + KH * .16)), knochen='Kopf', lid=(24, 26), spalt=(50, 25, 26, 12), wimpern=(.62, 1.))
if not KUH: AUGE = dict(p=kr(.0420, .080, .020), r=.0125, blick=tuple(float(v) for v in norm(vek(.93, 0, 0) + KA * .24 + KH * .16)), knochen='Kopf', lid=(24, 24), spalt=(48, 22, 23, 12), wimpern=(.5, .8))
# Zahlen, die je Art anders sind: h unter dem kein Kopf mehr ist, Beginn des Mauls, Bein oben vorn/hinten, Beinmitte vorn/hinten in z, Weite, kleinstes x, Klauenhöhe, Beinmitte in x, Halsgrenze (y, z), Schwanz ab z
E = dict(h=-.185, maul=.425, bein=(.790, .800), bz=(.40, -.60), bw=.24, bx=.080, klaue=.098, x=(.165, .175), hals=(1.1, .600), sz=-.80, g=1.) if KUH else dict(h=-.088, maul=.188, bein=(.330, .345), bz=(.222, -.270), bw=.115, bx=.040, klaue=.046, x=(.083, .085), hals=(.60, .275), sz=-.385, g=.45)
if ZIE: AUGE = dict(p=kr(.0385, .074, .0215), r=.0125, blick=tuple(float(v) for v in norm(vek(.93, 0, 0) + KA * .22 + KH * .18)), knochen='Kopf', lid=(24, 24), spalt=(48, 22, 23, 12), wimpern=(.5, .8)); E = dict(h=-.080, maul=.186, bein=(.350, .370), bz=(.220, -.285), bw=.105, bx=.036, klaue=.046, x=(.078, .081), hals=(.62, .275), sz=-.365, g=.45)

# ---------- Knochen ----------
def knochen_kuh():
    k = [('Becken', None, (0, 1.18, -.50)), ('Ruecken', 'Becken', (0, 1.20, -.12)), ('Brust', 'Ruecken', (0, 1.18, .25)), ('Hals1', 'Brust', (0, 1.11, .56)), ('Hals2', 'Hals1', (0, 1.160, .70)), ('Hals3', 'Hals2', (0, 1.215, .82)), ('Hals4', 'Hals3', (0, 1.270, .93)), ('Hals5', 'Hals4', (0, 1.325, 1.02)), ('Kopf', 'Hals5', tuple(float(v) for v in KO)), ('Kiefer', 'Kopf', kr(0, .045, -.045)),
         ('Schwanz1', 'Becken', (0, 1.335, -.79)), ('Schwanz2', 'Schwanz1', (0, 1.13, -.885)), ('Schwanz3', 'Schwanz2', (0, .82, -.900))]
    for s, x in (('L', 1), ('R', -1)):
        k += [('Ohr' + s, 'Kopf', (.098 * x, 1.401, 1.103)), ('Ohr' + s + '2', 'Ohr' + s, (.195 * x, 1.411, 1.077)),
              ('Schulter' + s, 'Brust', (.110 * x, 1.24, .36)), ('Oberarm' + s, 'Schulter' + s, (.170 * x, .945, .545)), ('Unterarm' + s, 'Oberarm' + s, (.176 * x, .775, .365)), ('Mittelhand' + s, 'Unterarm' + s, (.165 * x, .430, .400)), ('ZehenV' + s, 'Mittelhand' + s, (.165 * x, .140, .398)),
              ('Oberschenkel' + s, 'Becken', (.140 * x, 1.09, -.530)), ('Unterschenkel' + s, 'Oberschenkel' + s, (.195 * x, .815, -.395)), ('Mittelfuss' + s, 'Unterschenkel' + s, (.176 * x, .560, -.672)), ('ZehenH' + s, 'Mittelfuss' + s, (.175 * x, .140, -.622))]
    return k

def koerper_kuh():
    def beule(p, l): # Rippen, die sich flach abzeichnen, dazu weiche Unruhe unter der Haut
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; m = glatt(-.36, -.22, z) * glatt(.30, .16, z) * glatt(.76, .92, y) * glatt(1.33, 1.22, y) * (x > .15); return .0012 * m * np.sin((z + (1.1 - y) * .32) * 66) + (fbm(p, 4.5, 3, 2) - .5) * .012 * glatt(.55, .75, y) * (z < .9)
    K = Koerper(beule); d = K.dazu
    # Rumpf: gerader Rücken, tiefer Bauch, vorn schmaler
    d(Rohr([pt((0, 1.175, -.785), .150, 'Becken', f=.95), pt((0, 1.110, -.660), .255, 'Becken', f=.92), pt((0, 1.030, -.400), .348, {'Becken': .65, 'Ruecken': .35}, f=.86), pt((0, .978, -.080), .400, {'Ruecken': 1}, f=.90), pt((0, .984, .180), .396, {'Ruecken': .4, 'Brust': .6}, f=.81), pt((0, 1.020, .420), .358, 'Brust', f=.66), pt((0, 1.045, .600), .280, 'Brust', f=.60), pt((0, 1.050, .700), .185, 'Brust', f=.64)], k=.08, strich=-1, hang=.25, fein=9))
    d(Rohr([pt((0, 1.335, -.74), .040, 'Becken'), pt((0, 1.362, -.46), .044, 'Becken'), pt((0, 1.352, -.10), .036, 'Ruecken'), pt((0, 1.358, .20), .042, 'Brust'), pt((0, 1.372, .40), .052, 'Brust', f=.8), pt((0, 1.325, .58), .050, {'Brust': .6, 'Hals1': .4}, f=.8)], k=.09, strich=-1, hang=.1, fein=6))   # Rückgrat und Widerrist
    d(Ei((.196, 1.292, -.410), (.062, .048, .080), {'Becken': .8, 'Ruecken': .2}, k=.15, gier=-18, l=.008, strich=(0, -.3, -1)), 1)         # Hüfthöcker
    d(Ei((.115, 1.225, -.800), (.045, .060, .045), {'Becken': 1}, k=.07, l=.008, strich=(0, -1, -.3)), 1)                       # Sitzbeinhöcker
    d(Ei((.400, 1.215, -.255), (.105, .080, .100), None, k=.10, minus=True), 1)                                                            # Hungergrube hinter der letzten Rippe
    # Hals, seitlich flach, unten mit Wamme
    d(Rohr([pt((0, 1.060, .50), .305, 'Brust', f=.60), pt((0, 1.100, .68), .252, {'Hals1': .7, 'Hals2': .3}, f=.54), pt((0, 1.165, .82), .214, {'Hals2': .4, 'Hals3': .6}, f=.54), pt((0, 1.232, .93), .184, {'Hals3': .3, 'Hals4': .7}, f=.56), pt((0, 1.300, 1.015), .154, {'Hals5': .8, 'Kopf': .2}, f=.62), pt((0, 1.368, 1.080), .112, 'Kopf', f=.80)], k=.09, strich=-1, hang=.35, fein=7))
    d(Rohr([pt((0, .700, .48), .070, 'Brust', f=.8), pt((0, .740, .66), .095, 'Brust', f=.62), pt((0, .835, .790), .085, {'Brust': .5, 'Hals1': .5}, f=.42), pt((0, .960, .890), .065, {'Hals2': .6, 'Hals3': .4}, f=.42), pt((0, 1.085, .990), .040, 'Hals4', f=.46)], k=.07, strich=-1, hang=.7, fein=10))   # Wamme
    d(Ei((0, .735, .600), (.105, .125, .190), {'Brust': 1}, k=.11, nick=-12, l=.008, strich=(0, -.8, -.6)))   # Brustspitze: voller, runder Wulst vor den Beinen, tiefer als der Bauch
    K.vorn = len(K.teile); kopf_kuh(d)
    # Vorderbein
    d(Ei((.180, 1.130, .420), (.055, .245, .130), {'SchulterL': .7, 'Brust': .3}, k=.10, nick=-24, l=.008, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.160, 1.100, .470), .070, {'SchulterL': .8, 'OberarmL': .2}, f=.70), pt((.168, .985, .490), .110, {'SchulterL': .4, 'OberarmL': .6}, f=.72), pt((.178, .870, .435), .112, 'OberarmL', f=.74), pt((.176, .770, .385), .092, {'OberarmL': .4, 'UnterarmL': .6}, f=.80), pt((.171, .650, .392), .068, 'UnterarmL', f=.86), pt((.167, .530, .400), .052, 'UnterarmL', f=.92), pt((.165, .465, .408), .0560, {'UnterarmL': .6, 'MittelhandL': .4}, f=.98), pt((.165, .410, .409), .0530, {'UnterarmL': .3, 'MittelhandL': .7}, f=1.), pt((.165, .345, .404), .0385, 'MittelhandL', f=1.04), pt((.165, .250, .404), .0345, 'MittelhandL', f=1.08), pt((.165, .165, .402), .0465, {'MittelhandL': .7, 'ZehenVL': .3}, f=1.06), pt((.165, .120, .412), .0420, 'ZehenVL', f=1.10), pt((.165, .085, .430), .0440, 'ZehenVL', f=1.18)], k=.05, strich=1, hang=.8, fein=5), 1)
    d(Rohr([pt((.165, .400, .366), .0170, {'UnterarmL': .3, 'MittelhandL': .7}, f=1.3), pt((.165, .320, .364), .0150, 'MittelhandL', f=1.5), pt((.165, .230, .362), .0155, 'MittelhandL', f=1.5), pt((.165, .165, .366), .0200, {'MittelhandL': .7, 'ZehenVL': .3}, f=1.4)], k=.013, strich=1, hang=.8), 1)   # Beugesehne hinter dem Röhrbein
    klauen(d, .165, .436, .354, 'ZehenVL', 1.)
    # Hinterbein: breite Keule, trockenes Sprunggelenk
    d(Ei((.165, 1.030, -.520), (.095, .270, .200), {'OberschenkelL': .7, 'Becken': .3}, k=.10, nick=10, l=.008, strich=(0, -1, -.2)), 1)
    d(Ei((.140, 1.000, -.655), (.080, .270, .150), {'OberschenkelL': .75, 'Becken': .25}, k=.09, nick=-6, l=.008, strich=(0, -1, -.1)), 1)
    d(Rohr([pt((.165, 1.000, -.500), .175, 'OberschenkelL', f=.60), pt((.186, .860, -.495), .175, 'OberschenkelL', f=.56), pt((.189, .765, -.530), .128, {'OberschenkelL': .3, 'UnterschenkelL': .7}, f=.66), pt((.184, .680, -.588), .086, 'UnterschenkelL', f=.72), pt((.178, .605, -.640), .0570, 'UnterschenkelL', f=.80), pt((.176, .545, -.682), .0530, {'UnterschenkelL': .5, 'MittelfussL': .5}, f=.84), pt((.175, .480, -.688), .0460, 'MittelfussL', f=.90), pt((.175, .390, -.668), .0375, 'MittelfussL', f=1.0), pt((.175, .270, -.644), .0345, 'MittelfussL', f=1.06), pt((.175, .170, -.628), .0460, {'MittelfussL': .7, 'ZehenHL': .3}, f=1.05), pt((.175, .122, -.616), .0420, 'ZehenHL', f=1.08), pt((.175, .085, -.598), .0435, 'ZehenHL', f=1.15)], k=.05, strich=1, hang=.8, fein=5), 1)
    d(Rohr([pt((.184, .740, -.640), .0220, 'UnterschenkelL', f=.7), pt((.179, .640, -.716), .0230, 'UnterschenkelL', f=.8), pt((.176, .575, -.738), .0290, {'UnterschenkelL': .3, 'MittelfussL': .7}, f=.8), pt((.175, .510, -.722), .0270, 'MittelfussL', f=.8)], k=.035, hang=.8), 1)   # Achillessehne und Ferse
    d(Rohr([pt((.175, .490, -.722), .0200, 'MittelfussL', f=1.1), pt((.175, .390, -.708), .0155, 'MittelfussL', f=1.4), pt((.175, .270, -.686), .0150, 'MittelfussL', f=1.5), pt((.175, .172, -.664), .0200, {'MittelfussL': .7, 'ZehenHL': .3}, f=1.4)], k=.013, strich=1, hang=.8), 1)
    klauen(d, .175, -.592, -.676, 'ZehenHL', .97)
    # Euter mit vier Zitzen
    d(Ei((.054, .718, -.460), (.114, .182, .185), {'Becken': .75, 'Ruecken': .25}, k=.09, l=.003, art='euter'), 1); d(Ei((.050, .740, -.310), (.100, .135, .180), {'Becken': .45, 'Ruecken': .55}, k=.10, nick=-14, l=.003, art='euter'), 1)
    for z, y in ((-.335, .606), (-.495, .555)): d(Rohr([pt((.066, y, z), .0200, {'Becken': .6, 'Ruecken': .4}, .0005), pt((.070, y - .036, z + .002), .0135, {'Becken': .6, 'Ruecken': .4}, .0005), pt((.071, y - .066, z + .002), .0110, {'Becken': .6, 'Ruecken': .4}, .0005)], k=.012, art='euter'), 1)
    # Schwanz: Ansatz über den Sitzbeinen, dünne Rübe, unten Quaste
    d(Rohr([pt((0, 1.345, -.70), .046, 'Becken'), pt((0, 1.330, -.800), .037, {'Becken': .3, 'Schwanz1': .7}), pt((0, 1.230, -.872), .029, 'Schwanz1'), pt((0, 1.060, -.900), .0230, {'Schwanz1': .3, 'Schwanz2': .7}), pt((0, .900, -.905), .0190, 'Schwanz2'), pt((0, .740, -.902), .0165, 'Schwanz3', .012), pt((0, .620, -.898), .0190, 'Schwanz3', .020), pt((0, .500, -.892), .0060, 'Schwanz3', .020)], k=.030, strich=1, hang=.5)); K.schwanz = K.teile[-1]
    return K
def klauen(d, x, z, za, b, g):
    """zwei Hornklauen mit Spalt, weicher Ballen dahinter, oben hinten zwei Afterklauen"""
    for s in (-1, 1):
        o = x + s * .0265 * g; m = lambda p, r, f=.80: pt(p, r * g, b, 0, f)
        d(Rohr([m((o - s * .002 * g, .086 * g, z - .014 * g), .0350, .84), m((o, .056 * g, z + .004 * g), .0385, .76), m((o, .030 * g, z + .024 * g), .0370, .74), m((o - s * .002 * g, .013 * g, z + .042 * g), .0265, .80)], k=.004 * g, art='nagel'), 1)
        d(Ei((o, .030 * g, z - .026 * g), (.0260 * g, .044 * g, .036 * g), {b: 1}, k=.022 * g, l=0, art='nagel'), 1)
        d(Ei((x + s * .0275 * g, .150 * g, za - .010 * g), (.0145 * g, .0165 * g, .0205 * g), {b: 1}, k=.005 * g, l=0, art='nagel', nick=38), 1)
def kopf_kuh(d):
    e = lambda q, r, b='Kopf', k=.03, l=.006, **o: Ei(kr(*q), r, b if isinstance(b, dict) else {b: 1.}, k=k, nick=KW + o.pop('nick', 0), l=l, strich=o.pop('strich', tuple(float(v) for v in -KA)), **o)
    t = lambda pkt, b, **o: Rohr([pt(kr(q[0], q[1], q[2]), q[3], q[5] if len(q) > 5 else b, .006, q[4]) for q in pkt], strich=-1, fein=6, **o)
    d(e((0, .020, .020), (.094, .092, .105), k=.045))                                             # Schädel
    d(e((0, -.040, .078), (.058, .038, .040), k=.040, l=.02))                                     # Stirnwulst zwischen den Hörnern
    d(t([(0, -.010, .030, .080, 1.18), (0, .070, .040, .083, 1.32), (0, .150, .036, .077, 1.40), (0, .225, .026, .067, 1.26), (0, .305, .016, .0590, 1.12), (0, .385, .008, .0580, 1.20), (0, .440, .002, .0550, 1.46), (0, .480, -.004, .0440, 1.66)], 'Kopf', k=.03, hang=.05))   # Stirn und Nasenrücken
    d(t([(0, -.015, -.080, .054, .95, {'Kopf': .6, 'Kiefer': .4}), (0, .060, -.098, .060, .90, {'Kopf': .3, 'Kiefer': .7}), (0, .140, -.090, .052, .90), (0, .230, -.070, .043, .95), (0, .320, -.055, .0370, 1.12), (0, .400, -.049, .0345, 1.45), (0, .445, -.047, .0290, 1.72), (0, .468, -.045, .0190, 1.80)], 'Kiefer', k=.03, hang=.25))   # Unterkiefer
    d(e((.062, .092, -.064), (.036, .076, .092), {'Kopf': .7, 'Kiefer': .3}, k=.045), 1)           # Kaumuskel
    d(e((.058, .285, -.012), (.022, .040, .085), k=.045), 1)                                       # Wange über den Backenzähnen
    d(e((.078, .158, .060), (.030, .030, .056), k=.050), 1)                                # Augenbogen
    d(Ei(tuple(float(v) for v in vek(*AUGE['p']) - vek(.0022, 0, 0)), (.0304, .0288, .0327), {'Kopf': 1}, k=.028, l=.003, art='lid', nick=KW, strich=tuple(float(v) for v in -KA)), 1)   # Lider
    d(e((.040, .463, -.020), (.0400, .0350, .0350), k=.026, l=.003, art='lippe'), 1)               # Oberlippe
    d(e((0, .446, -.057), (.0540, .0240, .0360), 'Kiefer', k=.018, l=.004, art='lippe'))           # Unterlippe
    d(e((0, .487, .008), (.0640, .0350, .0280), k=.022, l=0, art='nase')); d(e((.047, .486, .015), (.0290, .0270, .0250), k=.018, l=0, art='nase'), 1)   # Flotzmaul
    d(Rohr([pt(kr(.0310, .5140, .0070), .0036, None), pt(kr(.0440, .5130, .0230), .0085, None), pt(kr(.0600, .5010, .0300), .0090, None), pt(kr(.0700, .4850, .0250), .0040, None)], k=.007, minus=True, art='loch'), 1)
    d(Rohr([pt(kr(0, .5050, -.0330), .0030, None), pt(kr(.0300, .4960, -.0350), .0034, None), pt(kr(.0560, .4680, -.0350), .0034, None), pt(kr(.0640, .4200, -.0310), .0030, None), pt(kr(.0620, .3650, -.0270), .0016, None)], k=.004, minus=True, art='spalt'), 1)
    # Ohren: waagerecht zur Seite, breit und löffelförmig, Öffnung nach vorn unten
    d(Rohr([pt((.088, 1.397, 1.107), .0260, 'Kopf', .010, .85), pt((.140, 1.409, 1.092), .0400, 'OhrL', .010, .50), pt((.195, 1.411, 1.077), .0530, {'OhrL': .5, 'OhrL2': .5}, .010, .32), pt((.248, 1.399, 1.069), .0470, 'OhrL2', .010, .30), pt((.290, 1.379, 1.067), .0250, 'OhrL2', .010, .40), pt((.308, 1.367, 1.068), .0070, 'OhrL2', .010, .7)], k=.022, quer=(.16, -.24, .95), art='ohr', hang=.1), 1)
    d(Rohr([pt((.128, 1.401, 1.117), .0170, None, 0, .6), pt((.190, 1.403, 1.102), .0400, None, 0, .42), pt((.245, 1.393, 1.091), .0350, None, 0, .40), pt((.284, 1.375, 1.083), .0130, None, 0, .5)], k=.008, minus=True, quer=(.16, -.24, .95), art='innen'), 1)

GANG_KUH = dict(
    gaenge=dict(
        Schritt=dict(ab=0, v=1.2, takt=.86, stand=.64, senk=.30, versatz=[0, .24, .5, .74], hub=[.080, .060], beuge=[46, 14], rumpf=dict(hub=.010, nick=.6, roll=1.4, gier=1.3, ruecken=.4, mal=2, phase=.06), hals=4.5),
        Trab=dict(ab=2.2, v=3.4, takt=1.35, stand=.45, versatz=[0, .5, .5, 0], hub=[.15, .11], beuge=[62, 28], rumpf=dict(hub=.030, nick=.8, roll=.8, gier=1.0, ruecken=.6, mal=2, phase=.1), hals=2.6),
        Galopp=dict(ab=4.8, v=7, takt=1.8, stand=.27, versatz=[0, .46, .12, .6], hub=[.22, .18], beuge=[80, 42], rumpf=dict(hub=.040, nick=2.8, roll=1, gier=.8, ruecken=3, mal=1, phase=.35), hals=5)),
    vmax=11, taktMax=2.2, weite=.92, maul=list(kr(0, .492, -.030)), spitze=dict(vorn=[.165, 0, .496], hinten=[.175, 0, -.532]),
    hals=dict(Grasen=dict(winkel=[42, 28, 16, 8, 0, -56], maul=.02, brust=7, tief=.06, kauen=True), Schnuppern=dict(winkel=[24, 16, 8, 0, -4, -20], maul=.55, brust=2), senken=dict(winkel=[20, 10, 4, 0, 0, -14]), umsehen=70),
    posen=dict(Liegen=dict(tief=[.585, .565], vorn=[4, 16, -55, 92, 102], hinten=[0, -26, -2, -86, -86], spreiz=[4, 8], hals=[-6, -4, 0, 0, 2, 4], dauer=3.2)))
# ---------- Schaf ----------
def knochen_schaf():
    k = [('Becken', None, (0, .555, -.215)), ('Ruecken', 'Becken', (0, .560, -.05)), ('Brust', 'Ruecken', (0, .550, .11)), ('Hals1', 'Brust', (0, .555, .225)), ('Hals2', 'Hals1', (0, .595, .272)), ('Hals3', 'Hals2', (0, .635, .312)), ('Hals4', 'Hals3', (0, .675, .345)), ('Hals5', 'Hals4', (0, .712, .373)), ('Kopf', 'Hals5', tuple(float(v) for v in KO)), ('Kiefer', 'Kopf', kr(0, .018, -.020)),
         ('Schwanz1', 'Becken', (0, .598, -.335)), ('Schwanz2', 'Schwanz1', (0, .530, -.392)), ('Schwanz3', 'Schwanz2', (0, .440, -.402))]
    for s, x in (('L', 1), ('R', -1)):
        k += [('Ohr' + s, 'Kopf', (.046 * x, .768, .398)), ('Ohr' + s + '2', 'Ohr' + s, (.094 * x, .784, .392)),
              ('Schulter' + s, 'Brust', (.055 * x, .565, .185)), ('Oberarm' + s, 'Schulter' + s, (.085 * x, .440, .272)), ('Unterarm' + s, 'Oberarm' + s, (.088 * x, .365, .196)), ('Mittelhand' + s, 'Unterarm' + s, (.083 * x, .206, .223)), ('ZehenV' + s, 'Mittelhand' + s, (.083 * x, .064, .219)),
              ('Oberschenkel' + s, 'Becken', (.065 * x, .530, -.222)), ('Unterschenkel' + s, 'Oberschenkel' + s, (.092 * x, .405, -.162)), ('Mittelfuss' + s, 'Unterschenkel' + s, (.086 * x, .262, -.302)), ('ZehenH' + s, 'Mittelfuss' + s, (.085 * x, .064, -.274))]
    return k
def koerper_schaf():
    w = .058; K = Koerper(lambda p, l: ((fbm(p * vek(1, .6, 1), 9.5, 21, 2) - .5) * .026 + (fbm(p, 19, 3, 2) - .5) * .022 + (fbm(p, 42, 9, 2) - .5) * .010) * np.clip((l - .012) / .03, 0, 1.3)); d = K.dazu
    d(Rohr([pt((0, .528, -.330), .098, 'Becken', w, 1.04), pt((0, .508, -.262), .152, 'Becken', w), pt((0, .490, -.115), .174, {'Becken': .4, 'Ruecken': .6}, w, .96), pt((0, .478, .045), .183, {'Ruecken': .6, 'Brust': .4}, w, .94), pt((0, .486, .175), .170, 'Brust', w, .88), pt((0, .518, .258), .126, 'Brust', w, .84), pt((0, .548, .304), .066, 'Brust', w, .9)], k=.04, strich=-1, hang=.55, fein=7))
    d(Rohr([pt((0, .530, .215), .138, 'Brust', w, .86), pt((0, .588, .288), .108, {'Hals1': .6, 'Hals2': .4}, .054, .86), pt((0, .642, .334), .084, {'Hals2': .3, 'Hals3': .7}, .048, .88), pt((0, .696, .368), .066, {'Hals4': .6, 'Hals5': .4}, .034, .90), pt((0, .742, .396), .053, 'Kopf', .014, .94)], k=.045, strich=-1, hang=.5, fein=6))
    K.vorn = len(K.teile); kopf_schaf(d)
    d(Ei((.078, .505, .205), (.034, .115, .068), {'SchulterL': .7, 'Brust': .3}, k=.05, nick=-22, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.078, .490, .245), .056, {'SchulterL': .4, 'OberarmL': .6}, w, .72), pt((.086, .412, .228), .050, 'OberarmL', .052, .76), pt((.087, .362, .208), .040, {'OberarmL': .4, 'UnterarmL': .6}, .036, .82), pt((.086, .305, .212), .0295, 'UnterarmL', .013, .88), pt((.084, .245, .219), .0232, 'UnterarmL', .006, .94), pt((.083, .208, .224), .0232, {'UnterarmL': .5, 'MittelhandL': .5}, .005), pt((.083, .172, .221), .0180, 'MittelhandL', .005), pt((.083, .118, .218), .0155, 'MittelhandL', .005), pt((.083, .076, .219), .0195, {'MittelhandL': .7, 'ZehenVL': .3}, .005, 1.05), pt((.083, .054, .225), .0188, 'ZehenVL', .005, 1.10), pt((.083, .038, .233), .0195, 'ZehenVL', .004, 1.16)], k=.02, strich=1, hang=.8, fein=5), 1)
    klauen(d, .083, .236, .200, 'ZehenVL', E['g'])
    d(Ei((.072, .500, -.245), (.050, .128, .100), {'OberschenkelL': .7, 'Becken': .3}, k=.05, nick=12, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.074, .490, -.215), .088, 'OberschenkelL', w, .60), pt((.088, .412, -.208), .072, 'OberschenkelL', .056, .62), pt((.091, .350, -.238), .053, {'OberschenkelL': .3, 'UnterschenkelL': .7}, .052, .72), pt((.088, .302, -.275), .0370, 'UnterschenkelL', .034, .80), pt((.086, .262, -.306), .0262, {'UnterschenkelL': .5, 'MittelfussL': .5}, .006, .84), pt((.085, .225, -.308), .0222, 'MittelfussL', .005, .90), pt((.085, .168, -.298), .0175, 'MittelfussL', .005), pt((.085, .118, -.287), .0158, 'MittelfussL', .005), pt((.085, .076, -.278), .0195, {'MittelfussL': .7, 'ZehenHL': .3}, .005, 1.05), pt((.085, .054, -.270), .0188, 'ZehenHL', .005, 1.08), pt((.085, .038, -.262), .0193, 'ZehenHL', .004, 1.14)], k=.02, strich=1, hang=.8, fein=5), 1)
    klauen(d, .085, -.259, -.297, 'ZehenHL', E['g'] * .97)
    d(Rohr([pt((0, .610, -.300), .034, 'Becken', w), pt((0, .600, -.384), .028, {'Becken': .3, 'Schwanz1': .7}, .040), pt((0, .528, -.424), .026, {'Schwanz1': .4, 'Schwanz2': .6}, .034, 1.3), pt((0, .440, -.436), .022, {'Schwanz2': .4, 'Schwanz3': .6}, .032, 1.3), pt((0, .352, -.430), .011, 'Schwanz3', .030, 1.2)], k=.020, strich=1, hang=.5)); K.schwanz = K.teile[-1]
    return K
def kopf_schaf(d):
    zur = tuple(float(v) for v in -KA); e = lambda q, r, b='Kopf', k=.016, l=.004, **o: Ei(kr(*q), r, b if isinstance(b, dict) else {b: 1.}, k=k, nick=KW + o.pop('nick', 0), l=l, strich=o.pop('strich', zur), **o)
    t = lambda pkt, b, **o: Rohr([pt(kr(*q[:3]), q[3], q[5] if len(q) > 5 else b, .004, q[4]) for q in pkt], strich=-1, fein=6, **o)
    d(e((0, .008, .008), (.048, .048, .049), k=.024, l=.012)); d(e((0, -.022, .024), (.036, .026, .030), k=.022, l=.028, strich=(0, .2, -1)))   # Schädel, wolliger Hinterkopf
    d(t([(0, -.010, .014, .0400, 1.14), (0, .032, .022, .0420, 1.16), (0, .074, .024, .0395, 1.14), (0, .114, .023, .0345, 1.00), (0, .150, .018, .0315, 1.00), (0, .184, .009, .0282, 1.10), (0, .207, .000, .0215, 1.26)], 'Kopf', k=.016, hang=.05))   # leicht gebogener Nasenrücken
    d(t([(0, -.008, -.034, .0280, 1.02, {'Kopf': .6, 'Kiefer': .4}), (0, .032, -.043, .0300, .92, {'Kopf': .3, 'Kiefer': .7}), (0, .074, -.043, .0278, .92), (0, .114, -.037, .0244, .98), (0, .152, -.031, .0218, 1.06), (0, .184, -.028, .0192, 1.22), (0, .204, -.026, .0142, 1.34)], 'Kiefer', k=.016, hang=.25))
    d(e((.031, .042, -.024), (.018, .036, .044), {'Kopf': .7, 'Kiefer': .3}, k=.024), 1); d(e((.026, .118, -.004), (.011, .018, .036), k=.022), 1)   # Kaumuskel, Wange
    d(e((.0345, .076, .027), (.0150, .0150, .0280), k=.024), 1)                                     # Augenbogen
    d(Ei(tuple(float(v) for v in vek(*AUGE['p']) - vek(.0012, 0, 0)), (.0146, .0138, .0158), {'Kopf': 1}, k=.014, l=.002, art='lid', nick=KW, strich=zur), 1)
    d(e((.0150, .203, -.009), (.0155, .0155, .0175), k=.013, l=.002, art='lippe'), 1); d(e((0, .196, -.034), (.0215, .0110, .0160), 'Kiefer', k=.010, l=.002, art='lippe'))
    d(e((0, .216, .001), (.0170, .0110, .0100), k=.010, l=.001, art='nase'))                       # kleiner haarloser Nasenspiegel
    d(Rohr([pt(kr(.0035, .2262, -.0020), .0014, None), pt(kr(.0090, .2262, .0035), .0026, None), pt(kr(.0155, .2210, .0080), .0030, None), pt(kr(.0205, .2120, .0075), .0015, None)], k=.003, minus=True, art='loch'), 1)
    d(Rohr([pt(kr(0, .2280, -.0010), .0013, None), pt(kr(0, .2255, -.0110), .0016, None), pt(kr(0, .2200, -.0200), .0018, None)], k=.003, minus=True, art='spalt'))
    d(Rohr([pt(kr(0, .2190, -.0205), .0014, None), pt(kr(.0110, .2140, -.0220), .0017, None), pt(kr(.0200, .2000, -.0215), .0017, None), pt(kr(.0245, .1800, -.0190), .0015, None), pt(kr(.0240, .1600, -.0155), .0009, None)], k=.003, minus=True, art='spalt'), 1)
    d(Rohr([pt((.040, .765, .402), .0125, 'Kopf', .006, .82), pt((.066, .775, .398), .0165, 'OhrL', .004, .50), pt((.096, .782, .397), .0200, {'OhrL': .6, 'OhrL2': .4}, .004, .34), pt((.128, .781, .400), .0152, 'OhrL2', .004, .32), pt((.152, .775, .404), .0085, 'OhrL2', .004, .40), pt((.166, .770, .407), .0026, 'OhrL2', .003, .7)], k=.011, quer=(.10, -.22, .97), art='ohr', hang=.05), 1)
    d(Rohr([pt((.060, .771, .407), .0070, None, 0, .55), pt((.092, .779, .4055), .0140, None, 0, .42), pt((.124, .779, .4075), .0100, None, 0, .42), pt((.148, .774, .4095), .0040, None, 0, .5)], k=.004, minus=True, quer=(.10, -.22, .97), art='innen'), 1)
GANG_SCHAF = dict(
    gaenge=dict(
        Schritt=dict(ab=0, v=.95, takt=1.32, stand=.64, senk=.30, versatz=[0, .24, .5, .74], hub=[.045, .034], beuge=[48, 14], rumpf=dict(hub=.006, nick=.7, roll=1.3, gier=1.3, ruecken=.4, mal=2, phase=.06), hals=3.4),
        Trab=dict(ab=1.7, v=2.5, takt=2.1, stand=.44, versatz=[0, .5, .5, 0], hub=[.075, .060], beuge=[60, 28], rumpf=dict(hub=.018, nick=.8, roll=.8, gier=1.0, ruecken=.6, mal=2, phase=.1), hals=2.2),
        Galopp=dict(ab=3.4, v=5.5, takt=2.7, stand=.26, versatz=[0, .46, .12, .6], hub=[.12, .10], beuge=[80, 42], rumpf=dict(hub=.030, nick=3, roll=1, gier=.8, ruecken=5, mal=1, phase=.35), hals=5)),
    vmax=9, taktMax=3.2, weite=.92, maul=list(kr(0, .222, -.014)), spitze=dict(vorn=[.083, 0, .263], hinten=[.085, 0, -.233]),
    hals=dict(Grasen=dict(winkel=[44, 32, 20, 8, 0, -50], maul=.012, brust=8, tief=.03, kauen=True), Schnuppern=dict(winkel=[24, 16, 8, 0, -4, -20], maul=.30, brust=2), senken=dict(winkel=[20, 10, 4, 0, 0, -14]), umsehen=85),
    posen=dict(Liegen=dict(tief=[.235, .230], vorn=[4, 16, -80, 90, 96], hinten=[0, -26, 36, -82, -80], spreiz=[4, 8], hals=[-4, -3, 0, 0, 2, 4], dauer=2.4)))
# ---------- Ziege ----------
def knochen_ziege():
    k = [('Becken', None, (0, .590, -.235)), ('Ruecken', 'Becken', (0, .600, -.06)), ('Brust', 'Ruecken', (0, .590, .11)), ('Hals1', 'Brust', (0, .600, .220)), ('Hals2', 'Hals1', (0, .665, .280)), ('Hals3', 'Hals2', (0, .728, .328)), ('Hals4', 'Hals3', (0, .786, .368)), ('Hals5', 'Hals4', (0, .834, .404)), ('Kopf', 'Hals5', tuple(float(v) for v in KO)), ('Kiefer', 'Kopf', kr(0, .018, -.020)),
         ('Schwanz1', 'Becken', (0, .645, -.340)), ('Schwanz2', 'Schwanz1', (0, .690, -.382)), ('Schwanz3', 'Schwanz2', (0, .738, -.402))]
    for s, x in (('L', 1), ('R', -1)):
        k += [('Ohr' + s, 'Kopf', (.042 * x, .890, .436)), ('Ohr' + s + '2', 'Ohr' + s, (.094 * x, .906, .430)),
              ('Schulter' + s, 'Brust', (.050 * x, .600, .185)), ('Oberarm' + s, 'Schulter' + s, (.080 * x, .475, .272)), ('Unterarm' + s, 'Oberarm' + s, (.084 * x, .400, .196)), ('Mittelhand' + s, 'Unterarm' + s, (.078 * x, .224, .223)), ('ZehenV' + s, 'Mittelhand' + s, (.078 * x, .064, .219)),
              ('Oberschenkel' + s, 'Becken', (.060 * x, .565, -.237)), ('Unterschenkel' + s, 'Oberschenkel' + s, (.087 * x, .432, -.172)), ('Mittelfuss' + s, 'Unterschenkel' + s, (.082 * x, .287, -.318)), ('ZehenH' + s, 'Mittelfuss' + s, (.081 * x, .064, -.287))]
    return k
def koerper_ziege():
    w = .012; K = Koerper(lambda p, l: ((fbm(p, 22, 3, 2) - .5) * .0045) * np.clip((l - .006) / .008, 0, 1.2)); d = K.dazu
    # schmaler Rumpf mit tiefem Bauch, eckige Hüfte, leichter Widerrist
    d(Rohr([pt((0, .600, -.318), .062, 'Becken', w), pt((0, .572, -.250), .110, 'Becken', w, .94), pt((0, .528, -.115), .151, {'Becken': .4, 'Ruecken': .6}, w, .90), pt((0, .512, .030), .164, {'Ruecken': .7, 'Brust': .3}, w, .84), pt((0, .528, .150), .150, 'Brust', w, .78), pt((0, .562, .245), .112, 'Brust', w, .74), pt((0, .588, .305), .062, 'Brust', w, .8)], k=.04, strich=-1, hang=.40, fein=7))
    d(Rohr([pt((0, .652, -.330), .026, 'Becken', w), pt((0, .690, -.225), .024, 'Becken', w), pt((0, .682, -.08), .020, 'Ruecken', w), pt((0, .684, .06), .022, 'Brust', w), pt((0, .705, .165), .026, 'Brust', w, .8), pt((0, .690, .235), .028, {'Brust': .5, 'Hals1': .5}, w, .8)], k=.05, strich=-1, hang=.2, fein=5))
    d(Ei((.062, .655, -.205), (.022, .026, .032), {'Becken': 1.}, k=.045, l=w, strich=(0, -.4, -1)), 1)   # Hüfthöcker
    d(Rohr([pt((0, .582, .215), .104, 'Brust', w, .70), pt((0, .655, .285), .080, {'Hals1': .6, 'Hals2': .4}, w, .70), pt((0, .726, .335), .066, {'Hals2': .3, 'Hals3': .7}, w, .74), pt((0, .794, .378), .056, {'Hals4': .6, 'Hals5': .4}, w, .80), pt((0, .858, .416), .047, 'Kopf', .009, .92)], k=.040, strich=-1, hang=.4, fein=6))
    K.vorn = len(K.teile); kopf_ziege(d)
    d(Ei((.066, .555, .200), (.030, .108, .060), {'SchulterL': .7, 'Brust': .3}, k=.045, nick=-22, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.068, .545, .245), .050, {'SchulterL': .4, 'OberarmL': .6}, w, .70), pt((.079, .465, .234), .043, 'OberarmL', w, .74), pt((.083, .400, .208), .0345, {'OberarmL': .4, 'UnterarmL': .6}, .009, .82), pt((.081, .330, .213), .0262, 'UnterarmL', .006, .88), pt((.079, .264, .220), .0208, 'UnterarmL', .005, .94), pt((.078, .226, .224), .0216, {'UnterarmL': .5, 'MittelhandL': .5}, .005), pt((.078, .186, .221), .0158, 'MittelhandL', .005), pt((.078, .124, .218), .0138, 'MittelhandL', .005), pt((.078, .078, .219), .0176, {'MittelhandL': .7, 'ZehenVL': .3}, .005, 1.05), pt((.078, .054, .225), .0174, 'ZehenVL', .005, 1.10), pt((.078, .038, .233), .0184, 'ZehenVL', .004, 1.16)], k=.02, strich=1, hang=.8, fein=5), 1)
    klauen(d, .078, .236, .200, 'ZehenVL', E['g'] * .95)
    d(Ei((.060, .560, -.250), (.040, .116, .086), {'OberschenkelL': .7, 'Becken': .3}, k=.045, nick=12, l=w, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.064, .548, -.225), .078, 'OberschenkelL', w, .56), pt((.081, .455, -.216), .062, 'OberschenkelL', w, .58), pt((.086, .385, -.248), .0420, {'OberschenkelL': .3, 'UnterschenkelL': .7}, .010, .66), pt((.084, .330, -.288), .0285, 'UnterschenkelL', .007, .76), pt((.082, .288, -.321), .0238, {'UnterschenkelL': .5, 'MittelfussL': .5}, .005, .84), pt((.081, .248, -.322), .0196, 'MittelfussL', .005, .90), pt((.081, .184, -.311), .0152, 'MittelfussL', .005), pt((.081, .124, -.299), .0138, 'MittelfussL', .005), pt((.081, .078, -.290), .0176, {'MittelfussL': .7, 'ZehenHL': .3}, .005, 1.05), pt((.081, .054, -.282), .0172, 'ZehenHL', .005, 1.08), pt((.081, .038, -.274), .0180, 'ZehenHL', .004, 1.14)], k=.02, strich=1, hang=.8, fein=5), 1)
    klauen(d, .081, -.271, -.309, 'ZehenHL', E['g'] * .93)
    d(Rohr([pt((0, .636, -.316), .021, 'Becken', w), pt((0, .664, -.352), .0130, {'Becken': .3, 'Schwanz1': .7}, .010), pt((0, .698, -.374), .0105, {'Schwanz1': .4, 'Schwanz2': .6}, .010, 1.2), pt((0, .732, -.386), .0085, {'Schwanz2': .4, 'Schwanz3': .6}, .010, 1.2), pt((0, .758, -.388), .0045, 'Schwanz3', .010)], k=.018, strich=1, hang=.2)); K.schwanz = K.teile[-1]   # kurzer Schwanz, steht hoch
    return K
def kopf_ziege(d):
    zur = tuple(float(v) for v in -KA); e = lambda q, r, b='Kopf', k=.016, l=.004, **o: Ei(kr(*q), r, b if isinstance(b, dict) else {b: 1.}, k=k, nick=KW + o.pop('nick', 0), l=l, strich=o.pop('strich', zur), **o)
    t = lambda pkt, b, **o: Rohr([pt(kr(*q[:3]), q[3], q[5] if len(q) > 5 else b, .004, q[4]) for q in pkt], strich=-1, fein=6, **o)
    d(e((0, .008, .006), (.041, .042, .046), k=.022, l=.008)); d(e((0, .034, .040), (.028, .030, .016), k=.022))   # Schädel, gewölbte Stirn
    d(t([(0, -.008, .010, .0360, 1.08), (0, .032, .022, .0380, 1.10), (0, .072, .026, .0350, 1.06), (0, .110, .018, .0300, .94), (0, .146, .010, .0268, .92), (0, .180, .004, .0245, 1.04), (0, .206, -.002, .0195, 1.24)], 'Kopf', k=.016, hang=.05))   # gerader Nasenrücken
    d(t([(0, -.006, -.030, .0250, 1.00, {'Kopf': .6, 'Kiefer': .4}), (0, .032, -.040, .0268, .90, {'Kopf': .3, 'Kiefer': .7}), (0, .072, -.038, .0240, .88), (0, .112, -.034, .0206, .94), (0, .150, -.030, .0188, 1.02), (0, .184, -.028, .0170, 1.20), (0, .204, -.026, .0126, 1.32)], 'Kiefer', k=.016, hang=.25))
    d(e((.027, .038, -.022), (.016, .034, .040), {'Kopf': .7, 'Kiefer': .3}, k=.024), 1); d(e((.022, .112, -.004), (.010, .018, .032), k=.022), 1)
    d(e((.0320, .070, .029), (.0145, .0150, .0220), k=.022), 1)
    d(Ei(tuple(float(v) for v in vek(*AUGE['p']) - vek(.0012, 0, 0)), (.0146, .0138, .0158), {'Kopf': 1}, k=.014, l=.002, art='lid', nick=KW, strich=zur), 1)
    d(e((.0135, .201, -.009), (.0142, .0150, .0165), k=.013, l=.002, art='lippe'), 1); d(e((0, .195, -.033), (.0195, .0108, .0145), 'Kiefer', k=.010, l=.002, art='lippe'))
    d(e((0, .214, .000), (.0165, .0108, .0100), k=.010, l=.001, art='nase'))
    d(e((0, .165, -.050), (.0085, .0140, .0120), 'Kiefer', k=.014, l=.004))                          # Ansatz des Barts
    d(Rohr([pt(kr(.0035, .2242, -.0025), .0014, None), pt(kr(.0088, .2242, .0030), .0026, None), pt(kr(.0150, .2190, .0072), .0030, None), pt(kr(.0198, .2105, .0068), .0015, None)], k=.003, minus=True, art='loch'), 1)
    d(Rohr([pt(kr(0, .2262, -.0015), .0013, None), pt(kr(0, .2236, -.0110), .0016, None), pt(kr(0, .2182, -.0200), .0018, None)], k=.003, minus=True, art='spalt'))
    d(Rohr([pt(kr(0, .2172, -.0205), .0014, None), pt(kr(.0110, .2122, -.0220), .0017, None), pt(kr(.0196, .1985, -.0215), .0017, None), pt(kr(.0236, .1790, -.0192), .0015, None), pt(kr(.0230, .1590, -.0160), .0009, None)], k=.003, minus=True, art='spalt'), 1)
    # Ohren: lang und spitz, waagerecht, etwas nach vorn gedreht
    d(Rohr([pt((.036, .886, .440), .0120, 'Kopf', .006, .82), pt((.064, .898, .436), .0170, 'OhrL', .004, .50), pt((.098, .908, .434), .0215, {'OhrL': .6, 'OhrL2': .4}, .004, .32), pt((.132, .908, .437), .0170, 'OhrL2', .004, .30), pt((.158, .902, .441), .0095, 'OhrL2', .004, .38), pt((.174, .897, .444), .0026, 'OhrL2', .003, .7)], k=.011, quer=(.10, -.22, .97), art='ohr', hang=.05), 1)
    d(Rohr([pt((.058, .893, .446), .0070, None, 0, .55), pt((.094, .905, .4425), .0152, None, 0, .42), pt((.128, .906, .4445), .0112, None, 0, .42), pt((.153, .901, .4465), .0040, None, 0, .5)], k=.004, minus=True, quer=(.10, -.22, .97), art='innen'), 1)
GANG_ZIEGE = dict(
    gaenge=dict(Schritt=dict(GANG_SCHAF['gaenge']['Schritt'], v=1.05), **{k_: v_ for k_, v_ in GANG_SCHAF['gaenge'].items() if k_ != 'Schritt'}), **{k_: v_ for k_, v_ in GANG_SCHAF.items() if k_ not in ('gaenge', 'spitze', 'hals', 'posen', 'maul')},
    maul=list(kr(0, .220, -.014)), spitze=dict(vorn=[.078, 0, .263], hinten=[.081, 0, -.245]), hals=dict(GANG_SCHAF['hals'], Grasen=dict(winkel=[56, 40, 26, 14, 0, -58], maul=.012, brust=9, tief=.04, kauen=True)), posen=GANG_SCHAF['posen'])
KN, K, GANG, MASSE = (knochen_ziege(), koerper_ziege(), GANG_ZIEGE, dict(schulter=.70, kopf=.93, hoehe=1.06, laenge=1.10, breite=.34, hoeheGesenkt=.76)) if ZIE else (knochen_kuh(), koerper_kuh(), GANG_KUH, dict(schulter=1.42, kopf=1.48, hoehe=1.52, laenge=2.30, breite=.74, hoeheGesenkt=1.44)) if KUH else (knochen_schaf(), koerper_schaf(), GANG_SCHAF, dict(schulter=.70, kopf=.80, hoehe=.84, laenge=1.12, breite=.42, hoeheGesenkt=.74))
if 'form' in arg: sys.exit(0)

# ---------- Wo es fein sein muss, Bildteile ----------
def augweite(p): return np.linalg.norm(np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']), axis=1)
OHREN = [t for t in K.teile if t.art == 'ohr']; amohr = lambda p: (np.abs(p[:, 0]) > (.112 if KUH else .052)) & (p[:, 1] > (1.32 if KUH else .86 if ZIE else .74)) & (np.min([t.dist(p) for t in OHREN], 0) < .006)
amschwanz = lambda p, nah: (K.schwanz.dist(p) < nah) & (p[:, 2] < E['sz']); amkopf = lambda p: (lambda x, a, h: glatt(-.06, .02, a) * glatt(-.215, -.165, h) if KUH else glatt(-.030, .012, a) * glatt(-.100, -.078, h))(*kopfraum(p))
ameuter = lambda p: np.zeros(len(p), bool) if not KUH else (np.abs(p[:, 0]) < .175) & (p[:, 1] < .775) & (p[:, 2] < -.225) & (p[:, 2] > -.625) & (p[:, 1] > .50) & (np.min([t.dist(p) for t in K.teile if t.art == 'euter'], 0) < .012)
def kopf(p):
    x, a, h = kopfraum(p); ak = amkopf(p); k = .70 * ak; k = np.maximum(k, glatt(2.75, 1.78, augweite(p) / AUGE['r'])); k = np.maximum(k, .88 * glatt(E['maul'] - .01, E['maul'] + .03, a) * ak); k = np.maximum(k, .66 * amohr(p)); k = np.maximum(k, .74 * glatt(2.04 * E['klaue'], 1.33 * E['klaue'], p[:, 1])); k = np.maximum(k, .32 * glatt(E['bein'][0] - .07 * E['g'], E['bein'][0] - .19 * E['g'], p[:, 1]) * (np.abs(p[:, 0]) > E['bx'])); k = np.maximum(k, .34 * amschwanz(p, .02)); k = np.maximum(k, .30 if KUH else .24 if ZIE else .12)
    if KUH: k = np.maximum(k, .56 * glatt(.42, .54, p[:, 2]) * glatt(1.14, 1.04, p[:, 1]) * glatt(.58, .62, p[:, 1]) * glatt(.13, .08, np.abs(p[:, 0])) * (p[:, 2] < 1.06))
    return np.maximum(k, .45 * ameuter(p)).astype(F32)
def grob(p): return np.maximum(np.maximum(.55 * kopf(p), .75 * glatt(2.45, 1.55, augweite(p) / AUGE['r'])), .85 * amschwanz(p, .03)).astype(F32)
def stueck(c, n):
    s = (c[:, 0] < 0).astype(int); ax, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]; x, a, h = kopfraum(c); sn = n[:, 0] * np.where(c[:, 0] < 0, -1, 1); vorn = z > 0
    o = 2 + s; o = np.where(z + (y - E['hals'][0]) * .45 > E['hals'][1], 6 + s, o); o = np.where((a > (-.045 if KUH else -.012)) & (h > E['h']), 8 + s, o); o = np.where(amohr(c), 10 + s + 2 * ((n @ norm(vek(0, -.24, .95))) > .10), o)
    bein = (y < np.where(vorn, *E['bein'])) & (ax > E['bx']) & ((np.abs(z - np.where(vorn, *E['bz'])) < E['bw'])); o = np.where(bein, 14 + s + 2 * (sn > 0) + 4 * vorn, o); o = np.where(ameuter(c), 48 + s, o); o = np.where(amschwanz(c, .012), 4 + s, o)
    o = np.where(augweite(c) < 2.0 * AUGE['r'], 50 + s, o); o = np.where((a > E['maul']) & (h > E['h']), 52, o); zeh = y < E['klaue']; o = np.where(zeh, 22 + s + 2 * (ax > np.where(vorn, *E['x'])) + 4 * vorn + 8 * (sn > 0), o); return np.where(zeh & (n[:, 1] < -.6), 40 + s + 2 * vorn, o)
def uvfein(c): x, a, h = kopfraum(c); return np.where(augweite(c) < 2.0 * AUGE['r'], 1.6, np.where((a > E['maul']) & (h > E['h']), 1.5, 1)).astype(F32)
def kahl(p): # rund ums Auge und am Maul liegen keine Fellschichten
    w = np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']); d = np.linalg.norm(w, axis=1); r = AUGE['r']; _, a, h = kopfraum(p); return np.maximum(glatt(3.0 * r, 2.2 * r, d) * glatt(.22, .52, (w @ norm(vek(*AUGE['blick']))) / np.maximum(d, 1e-6)), glatt(E['maul'] - .030, E['maul'] + .004, a) * (h > E['h']))
WOLLE = None if KUH or ZIE else (900, 460, 130, amohr, [(520, lambda p: ~amschwanz(p, .0004) & (p[:, 2] < .285)), (210, lambda p: p[:, 2] > .245), (70, lambda p: amschwanz(p, .006))])
namen = [k[0] for k in KN]; NETZ = marke(SELBST.split('# ---------- Ab hier ' + 'nur Farbe')[0], BIB, ART); LAGER = f'{ZIEL}/netz.pkl'; ALT = None
if os.path.exists(LAGER):
    with open(LAGER, 'rb') as f_: ALT = pickle.load(f_) if pickle.load(f_) == NETZ else None
    if ALT: sag('Netz aus dem Zwischenlager')
N = ALT[0] if ALT else stufen(K, KN, LAENGE, ziele=(17500, 4600, 1700) if KUH else (11000, 3100, 1300) if ZIE else (7600, 2700, 1200), h=(.009 if SCHNELL else .0062) if KUH else (.0042 if SCHNELL else .0032), fell=WOLLE, kahl=None if KUH or ZIE else kahl, kopf=kopf, faktor=1.5, uvkopf=2.6, ohne=('spalt', 'loch'), stueck=stueck, uvfein=uvfein, grob=grob, gerade=lambda p: (p[:, 1] < (.60 if KUH else .30)) | (kopfraum(p)[1] > E['maul'] - .025)); spiegelauge = dict(AUGE, p=(-AUGE['p'][0], *AUGE['p'][1:]), blick=(-AUGE['blick'][0], *AUGE['blick'][1:])); FELD = augen(N, [dict(AUGE, haut=K.feld), dict(spiegelauge, haut=K.feld)], namen, hoechstens=.09)

# ---------- Bilder ----------
STRICH = None
def haar(p, freq, seed, okt, strecke):
    global STRICH
    if STRICH is None: STRICH = Strichfeld(p, stueckweise(lambda x: K.eigen(x)[1], p))
    return STRICH.fbm(p, freq, seed, okt, strecke)
LOCH = [t for t in K.teile if t.minus and t.art == 'loch']
def lochweite(p):
    d = np.full(len(p), .05, F32); x, a, h = kopfraum(p); i = np.nonzero((x < .11) & (a > E['maul'] + .005) & (h > -.10))[0]
    if len(i): d[i] = np.min([t.dist(p[i]) for t in LOCH], 0)
    return d
def relief_schaf(p, n, l, arten):
    T = lambda k: arten.get(k, np.zeros(len(p), F32)); w = glatt(.010, .030, l); nackt = np.clip(T('nase') + T('nagel') + T('auge'), 0, 1); lo = lochweite(p)
    return ((haar(p, 120, 21, 3, .62) - .5) * .0034 * w + (haar(p, 330, 41, 2, .62) - .5) * .0016 * w + ((haar(p, 260, 5, 2, .75) - .5) * .0005 + (haar(p, 480, 6, 1, .7) - .5) * .0002) * (1 - w) * (1 - nackt) + T('nagel') * .0004 * np.sin(p[:, 1] * 1100 + 4 * rauschen(p, 36, 4)) + .0006 * np.exp(-((lo - .0022) / .0014) ** 2)).astype(F32)
def relief(p, n, l, arten):
    if not KUH: return relief_schaf(p, n, l, arten)
    T = lambda k: arten.get(k, np.zeros(len(p), F32)); nackt = np.clip(T('nase') + T('nagel') + T('euter') + T('auge'), 0, 1); x, a, h = kopfraum(p); hals = glatt(.52, .66, p[:, 2]) * glatt(1.10, 1.00, p[:, 2]) * (1 - amkopf(p))
    r = ((haar(p, 120, 21, 3, .82) - .5) * .0016 + (haar(p, 300, 41, 2, .80) - .5) * .0007) * (1 - nackt); r += hals * .0045 * (np.exp(-((rauschen(np.stack([p[:, 0] * 2, p[:, 1] * 5 + p[:, 2] * 3, p[:, 2] * 17 - p[:, 1] * 9], 1), 1., 12) - .5) / .10) ** 2) - .3) * glatt(1.25, 1.05, p[:, 1])   # Hautfalten am Hals und an der Wamme
    r += T('nase') * (fbm(p, 170, 7, 2) - .5) * .0016; r += T('nagel') * .0009 * np.sin(p[:, 1] * 520 + 4 * rauschen(p, 18, 4)); r += T('euter') * (np.exp(-((rauschen(p, 13, 9) - .5) / .06) ** 2) * .0022 + (fbm(p, 60, 8, 2) - .5) * .0012)
    r -= amkopf(p) * .0016 * np.exp(-((rauschen(np.stack([x * 6, a * 26, h * 30], 1), 1., 31) - .5) / .09) ** 2) * glatt(.070, .035, augweite(p)) * (1 - T('auge')); return (r - .0020 * np.exp(-((lochweite(p) - .0045) / .0030) ** 2) * -1).astype(F32)
GR = 512 if SCHNELL else 1024
if ALT: STRICH = ALT[2]
m = ALT[1] if ALT else karte(K, N['nah']['p'], N['nah']['n'], N['nah']['uv'], N['nah']['tri'], GR, relief, fest=N['nah']['fest'], band=N['nah']['band'], lid=N['nah']['lid'], treu=lambda p: np.where(amkopf(p) < .5, .55, -1).astype(F32))
if not ALT:
    with open(LAGER + '.neu', 'wb') as f_: pickle.dump(NETZ, f_); pickle.dump((N, m, STRICH), f_, protocol=4)
    os.replace(LAGER + '.neu', LAGER); sag('Netz im Zwischenlager')
# ---------- Ab hier nur Farbe ----------
p, l, ar = m['p'], m['l'], m['arten']; null = np.zeros(len(p), F32); T = lambda k: ar.get(k, null); X, KAa, KHh = kopfraum(p); AK = amkopf(p); LW = lochweite(p); SK = 1. if KUH else 2.1
speichern(f'{ZIEL}/{ART}-normal.webp', bild(m, m['nm']), 90)
rauh = .82 - .74 * glatt(.5, .8, T('auge')) - .42 * T('nase') - .36 * T('nagel') - .22 * T('lippe') - .12 * T('euter') - .12 * glatt(.008, .002, LW); xx_ = np.nonzero(m['voll'])[1]; yy_ = np.nonzero(m['voll'])[0]; rauh[((xx_ + .5) / GR > FELD[0] + FELD[2] * .965) & ((xx_ + .5) / GR < FELD[0] + FELD[2] * 1.02) & (np.abs((yy_ + .5) / GR - FELD[1] - FELD[2] * .5) < FELD[2] * .55)] = .85; speichern(f'{ZIEL}/{ART}-orm.webp', bild(m, np.stack([m['ao'], np.clip(rauh, .05, 1), null], 1)), 88)
def hex3(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32)
def mal(f, g, c): g = np.clip(g, 0, 1); return f * (1 - g[:, None]) + (hex3(c) if isinstance(c, str) else c) * g[:, None]
def fell_kuh(grund, spitze, vorn=None, unten=None, beine=None, gesicht=None, flecken=None, blesse=None, weiss=None, ring=None, nase='#2b2625', euter='#d2a08c', quaste=None, augenfleck=None, wimper='#0d0a09', ohr='#d9c9ae', seed=1, rand='#1d1613'):
    """Fellfarbe. vorn: dunklerer Vorderkörper; unten: heller Bauch; flecken: (Farbe, Menge, Größe); blesse: weißer Streif im Gesicht; weiss: ganzer Kopf hell; ring: heller Rand ums Maul"""
    gr = fbm(p, 1.7, 100 + seed, 3); zw = haar(p, 40, 115 + seed, 3, .92); fe = haar(p, 190, 130 + seed, 3, .82); f = hex3(grund) + (hex3(spitze) - hex3(grund)) * np.clip(gr * .75 + (zw - .5) * .55 + (fe - .5) * .50 + .12, 0, 1)[:, None]; w = (fbm(p, 3.2, 7 + seed, 3) - .5); y, z = p[:, 1], p[:, 2]; hoch = m['n'][:, 1]
    if vorn: f = mal(f, glatt(.15, .75, z + w * .5) * (1 - .35 * AK) * .80, vorn)
    if unten: f = mal(f, np.maximum(glatt(.95, .66, y + w * .25) * glatt(.25, -.55, hoch) * (y > .55), glatt(.1, -.5, m['n'][:, 0] * np.sign(p[:, 0])) * (y < .95)) * .85, unten)
    if beine: f = mal(f, glatt(.70, .40, y + w * .35) * .92, beine)
    if flecken: # große, zusammenhängende Platten mit haarigem Rand
        c, menge, fr = flecken; q = p + np.stack([fbm(p, 5, 60 + seed, 2), fbm(p, 5, 61 + seed, 2), fbm(p, 5, 62 + seed, 2)], 1) * .12 + vek(.13, 0, 0) * np.sign(p[:, :1]) * seed; v = fbm(q, fr, 55 + seed * 7, 2, .42) + glatt(.72, 1.15, y) * .14 - glatt(.70, .45, y) * .30 - .20 * glatt(.80, .62, y) * (np.abs(p[:, 0]) < .12) + .10 * glatt(.62, .85, z); f = mal(f, glatt(.61 - menge * .30 - .012, .61 - menge * .30 + .012, v + (fe - .5) * .030 + (zw - .5) * .02), c)
    if gesicht: f = mal(f, AK, gesicht)
    if weiss: f = mal(f, glatt(-.02, .05, KAa + (fe - .5) * .03 + w * .06) * AK * (1 - T('ohr') * .9), weiss)
    if blesse: f = mal(f, glatt(.052, .036, X * (1 - .35 * glatt(.32, .44, KAa)) + (fe - .5) * .012 + w * .05 + (fbm(p, 9, 21 + seed, 2) - .5) * .055) * glatt(-.02, .05, KAa) * (KHh > -.03) * AK, blesse); f = mal(f, glatt(.36, .42, KAa + w * .05) * AK, blesse)
    if ring: f = mal(f, glatt(.345, .405, KAa + (fe - .5) * .03) * AK, ring)
    if augenfleck: f = mal(f, glatt(.062, .030, augweite(p) + (fe - .5) * .02) * .80 * AK, augenfleck)
    f = f * (.93 + .14 * fe + .10 * (zw - .5))[:, None]
    f = mal(f, T('innen') * (.74 + .26 * glatt(.3, .7, haar(p, 260, 160 + seed, 2, .9))), ohr); f = mal(f, T('innen') * glatt(.45, .2, haar(p, 200, 161 + seed, 2, .9)) * .22, '#a87f70')
    # Flotzmaul mit feinem Pflaster, Lippenrand, Nüstern
    fl = np.maximum(T('nase') * glatt(.30, .70, T('nase')), glatt(.458, .476, KAa + (fe - .5) * .008) * glatt(-.040, -.030, KHh) * glatt(.085, .070, X)) * AK; f = mal(f, fl, hex3(nase) * (.84 + .32 * fbm(p, 120, 9 + seed, 2))[:, None]); f = mal(f, T('lippe') * glatt(.462, .485, KAa) * .75, nase); f = mal(f, np.clip(T('spalt') * .85, 0, 1), '#2a1c19'); f = mal(f, glatt(.0060, .0015, LW) * .70, '#3a2521'); f = mal(f, glatt(.0010, -.0030, LW) * .92, '#140c0a')
    f = mal(f, glatt(1.40 * AUGE['r'], 1.02 * AUGE['r'], augweite(p)) * .30 * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + (fbm(p, 210, 15, 2) - .5) * .4) * (1 - T('auge')) * .92, rand)
    f = mal(f, glatt(0, .85, T('euter')) * .72, hex3(euter) * (.90 + .20 * fbm(p, 14, 5 + seed, 3))[:, None]); f = mal(f, T('nagel') * .96, hex3('#4a4038') * (.72 + .5 * fbm(p * vek(1, 5, 1), 30, 6, 2))[:, None])
    if quaste: f = mal(f, glatt(.98, .80, y) * (K.schwanz.dist(p) < .02) * (z < -.82), quaste)
    schmutz = glatt(.42, .04, y) * np.clip(fbm(p, 16, 77 + seed, 3) * 1.6 - .42, 0, 1) * .55 + .16 * glatt(.80, .55, y) * (fbm(p, 9, 78, 2) > .6); f = mal(f, schmutz * (1 - .5 * T('nagel')), '#5d4c3b')
    return np.clip(augenbild(m, f * (.62 + .38 * m['ao'])[:, None], FELD, iris=('#120a06', '#2c1a0e'), wimper=wimper, rand=None), 0, 1)
def fell_schaf(wolle='#cfc4b0', spitze='#efe7d8', tief='#a8977c', kopf='#e8dfd0', beine=None, maul=None, augenfleck=None, nase='#3a302d', ohr='#c9a596', gespraenkelt=None, kappe=False, wimper='#4a3a30', rand='#2a1f1b', seed=1):
    """Wolle in Locken mit gelblichem Grund, Gesicht und Beine kurzhaarig in eigener Farbe. maul: heller Fleck am Maul, augenfleck: helle Ringe um die Augen (Swaledale)"""
    y, z = p[:, 1], p[:, 2]; wo = glatt(.008, .024, l); fe = haar(p, 260, 130 + seed, 3, .75); zw = haar(p, 46, 115 + seed, 2, .7); gr = fbm(p, 4.2, 100 + seed, 3); w = fbm(p, 9, 7 + seed, 3) - .5; hoch = m['n'][:, 1]
    f = hex3(wolle) + (hex3(spitze) - hex3(wolle)) * np.clip(gr * .8 + (zw - .5) * .5 + (fe - .5) * .5 + .15, 0, 1)[:, None]; f = mal(f, np.clip(.50 * glatt(.2, -.6, hoch) + .30 * glatt(.60, .75, fbm(p, 11, 31 + seed, 3)), 0, .7), tief)
    k_ = hex3(kopf) * (.80 + .34 * fe + .10 * (fbm(p, 14, 33 + seed, 2) - .5))[:, None]; b_ = hex3(beine or kopf) * (.80 + .34 * fe)[:, None]; kopfm = glatt(.42, .56, y); kurz = k_ * kopfm[:, None] + b_ * (1 - kopfm[:, None])
    if gespraenkelt: kurz = mal(kurz, (1 - kopfm) * glatt(.50, .56, fbm(p, 22, 44 + seed, 3)), gespraenkelt)
    f = f * wo[:, None] + kurz * (1 - wo[:, None])
    if kappe: _, a_, h_ = kopfraum(p); f = mal(f, glatt(-.046, -.026, a_ + w * .02) * glatt(-.075, -.045, h_) * (y > .60), k_)   # Kopf bis hinter die Ohren dunkel
    if maul: f = mal(f, glatt(.108, .150, KAa + w * .05 + (fe - .5) * .012) * AK * (1 - wo), maul)
    if augenfleck: f = mal(f, glatt(.0100, .0045, np.abs(augweite(p) + w * .030 + (fe - .5) * .010 - .0365)) * glatt(.86, .58, np.abs((np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p'])) @ KA) / np.maximum(augweite(p), 1e-5) + w * .7) * AK, augenfleck)   # nur über und unter dem Auge
    f = mal(f, T('innen') * .85, ohr); f = mal(f, T('innen') * glatt(.4, .7, haar(p, 420, 160 + seed, 2, .9)) * .45, spitze)
    f = mal(f, np.clip(T('nase') * 1.2, 0, 1) * glatt(.206, .214, KAa), nase); f = mal(f, np.clip(T('spalt') * .85, 0, 1), '#2a1c19'); f = mal(f, glatt(.0032, .0008, LW) * .75, nase); f = mal(f, glatt(.0006, -.0014, LW) * .92, '#140c0a')
    f = mal(f, glatt(1.40 * AUGE['r'], 1.02 * AUGE['r'], augweite(p)) * .35 * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + (fbm(p, 380, 15, 2) - .5) * .4) * (1 - T('auge')) * .92, rand)
    f = mal(f, T('nagel') * .96, hex3('#40372f') * (.72 + .5 * fbm(p * vek(1, 5, 1), 60, 6, 2))[:, None]); schmutz = glatt(.24, .02, y) * np.clip(fbm(p, 30, 77 + seed, 3) * 1.6 - .42, 0, 1) * .45; f = mal(f, schmutz * (1 - .5 * T('nagel')), '#5d4c3b')
    return np.clip(augenbild(m, f * (.62 + .38 * m['ao'])[:, None], FELD, iris=('#6e4c1e', '#c1924a'), wimper=wimper, rand=None, quer=2.6), 0, 1)
fell = fell_kuh; FARBEN = dict(
    braunvieh=('Braunvieh', dict(grund='#7d6e60', spitze='#a89a8a', vorn='#65574c', unten='#c9bca9', beine='#a3968a', ring='#e2d9ca', nase='#2a2625', quaste='#3a2a20', euter='#c9a08e', augenfleck='#4f443c'), 1.2, ['hoerner', 'ohrmarken']),
    grauvieh=('Grauvieh', dict(grund='#5b5049', spitze='#81756a', vorn='#423a36', unten='#b5a896', beine='#4a413c', ring='#e2d8c8', nase='#262221', quaste='#211a17', euter='#bf9684', augenfleck='#2f2926', seed=3), .8, ['ohrmarken']),
    fleckvieh=('Fleckvieh', dict(grund='#e4dac9', spitze='#f5eee2', flecken=('#83502f', .66, 1.55), weiss='#f1e9dc', beine='#ece3d5', nase='#cf9d8c', quaste='#e6dccb', ohr='#e8d5bb', wimper='#a58a72', rand='#6b4a3f', seed=2), 1.4, ['hoerner', 'ohrmarken']),
    rotbunt=('Rotbunt', dict(grund='#e6ddce', spitze='#f6efe4', flecken=('#6a3320', .60, 1.75), gesicht='#5f2d1c', blesse='#f1e9dd', beine='#e9e0d2', nase='#c99383', quaste='#e8dfd0', ohr='#b08d72', seed=5), .8, ['ohrmarken']),
    schwarzbunt=('Schwarzbunt', dict(grund='#e6e0d5', spitze='#f7f2e9', flecken=('#1d1a1a', .58, 1.70), gesicht='#1c1919', blesse='#f1ebe1', beine='#ebe5da', nase='#5a4643', quaste='#eae3d7', ohr='#8f8073', seed=8), 1., ['ohrmarken']),
    rot=('Rotbraun', dict(grund='#7d4322', spitze='#ab6838', unten='#c08a5c', ring='#c99f77', nase='#b98472', quaste='#6b391d', ohr='#cfa67f', augenfleck='#c0915f', seed=6), .7, ['hoerner', 'ohrmarken']),
    schwarz=('Schwarz', dict(grund='#171414', spitze='#322b28', nase='#1b1817', quaste='#15110f', ohr='#4a3d34', euter='#6a5148', seed=9), .5, ['ohrmarken']))
def fell_ziege(grund, spitze, aal=None, beine=None, maske=None, streif=None, bauch=None, flecken=None, nase='#2b2422', ohr='#c9a893', horn=None, wimper='#1a1412', rand='#1a1412', seed=1):
    """Kurzes, leicht strähniges Fell. aal: dunkler Strich auf dem Rücken, maske: dunkles Gesicht, streif: helle Streifen vom Horn zum Maul (Gämsfarbe), flecken: (Farbe, Menge)"""
    y, z = p[:, 1], p[:, 2]; fe = haar(p, 330, 130 + seed, 3, .82); zw = haar(p, 80, 115 + seed, 3, .9); gr = fbm(p, 3.4, 100 + seed, 3); w = fbm(p, 9, 7 + seed, 3) - .5; hoch = m['n'][:, 1]; ax = np.abs(p[:, 0]); koerp = (1 - AK)
    f = hex3(grund) + (hex3(spitze) - hex3(grund)) * np.clip(gr * .7 + (zw - .5) * .7 + (fe - .5) * .55 + .15, 0, 1)[:, None]
    if bauch: f = mal(f, glatt(.25, -.55, hoch) * (y > .33) * (y < .62) * koerp * .85, bauch)
    if beine: f = mal(f, glatt(.36, .26, y + w * .10) * .95, beine)
    if flecken: c, menge = flecken; q = p + vek(.31, 0, 0) * np.sign(p[:, :1]) * seed; f = mal(f, glatt(.60 - menge * .25 - .010, .60 - menge * .25 + .010, fbm(q, 4.2, 55 + seed * 7, 2, .42) + (fe - .5) * .04), c)
    if aal: f = mal(f, glatt(.024, .010, ax + w * .02 + (fe - .5) * .008) * glatt(.62, .67, y) * (z < .36) * glatt(.1, .5, hoch + .25), aal)
    if maske: f = mal(f, glatt(-.01, .04, KAa + w * .04) * AK * (1 - .4 * T('ohr')), maske)
    if streif: f = mal(f, glatt(.0085, .0040, np.abs(X - (.030 - .055 * np.clip(KAa, 0, .19) * .55) + (fe - .5) * .006 + w * .010)) * glatt(-.01, .02, KAa) * glatt(.200, .180, KAa) * (KHh > .000) * AK, streif); f = mal(f, glatt(.176, .192, KAa + (fe - .5) * .01) * AK, streif)
    f = f * (.90 + .18 * fe + .12 * (zw - .5))[:, None]
    f = mal(f, T('innen') * .85, ohr); f = mal(f, T('innen') * glatt(.4, .7, haar(p, 420, 160 + seed, 2, .9)) * .45, spitze)
    f = mal(f, np.clip(T('nase') * 1.2, 0, 1) * glatt(.204, .212, KAa), nase); f = mal(f, np.clip(T('spalt') * .85, 0, 1), '#2a1c19'); f = mal(f, glatt(.0032, .0008, LW) * .75, nase); f = mal(f, glatt(.0006, -.0014, LW) * .92, '#140c0a')
    f = mal(f, glatt(1.40 * AUGE['r'], 1.02 * AUGE['r'], augweite(p)) * .35 * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + (fbm(p, 380, 15, 2) - .5) * .4) * (1 - T('auge')) * .92, rand)
    f = mal(f, T('nagel') * .96, hex3('#40372f') * (.72 + .5 * fbm(p * vek(1, 5, 1), 60, 6, 2))[:, None]); schmutz = glatt(.24, .02, y) * np.clip(fbm(p, 30, 77 + seed, 3) * 1.6 - .42, 0, 1) * .45; f = mal(f, schmutz * (1 - .5 * T('nagel')), '#5d4c3b')
    return np.clip(augenbild(m, f * (.62 + .38 * m['ao'])[:, None], FELD, iris=('#8a6220', '#d8ab55'), wimper=wimper, rand=None, quer=2.8), 0, 1)
if ZIE: fell = fell_ziege; FARBEN = dict(
    weiss=('Weiß', dict(grund='#d9cfbd', spitze='#f3ece0', nase='#a98276', ohr='#d9b3a2', wimper='#b9a48c', rand='#5a4038'), 1.2, ['hoerner']),
    gems=('Gämsfarben', dict(grund='#7a4d2c', spitze='#a87446', aal='#1d1613', beine='#1f1815', maske='#2a1d17', streif='#b98a5d', bauch='#33251d', nase='#1a1412', seed=2), 1.2, ['hoerner']),
    gescheckt=('Schwarz-weiß', dict(grund='#e2dacb', spitze='#f5efe4', flecken=('#1c1917', .46), beine='#e6dfd2', maske='#1f1b19', streif='#e2d6c2', nase='#2a2321', seed=5), 1., ['hoerner']),
    rotbraun=('Rotbraun', dict(grund='#57291a', spitze='#8a4a2c', aal='#2a1510', bauch='#3a1c13', nase='#2a1a16', ohr='#8a5a48', seed=3), 1., ['hoerner']),
    grau=('Grau', dict(grund='#5d5853', spitze='#a19a90', aal='#24211f', beine='#2a2624', maske='#3a3532', streif='#b9b1a5', nase='#211c1a', seed=4), .7, ['hoerner']))
elif not KUH: fell = fell_schaf; FARBEN = dict(
    weiss=('Weiß', dict(kopf='#e9e1d3', nase='#3b302d'), 1.4, ['ohrmarken']), bergschaf=('Bergschaf', dict(wolle='#c6b594', spitze='#e9dcc2', tief='#9c8763', kopf='#e2d4ba', nase='#8a6a5e', seed=2), .9, []),
    schwarzkopf=('Schwarzkopf', dict(wolle='#cdbfa6', spitze='#eee4d2', kopf='#231e1c', beine='#26201e', kappe=True, nase='#141110', ohr='#4a3a35', wimper='#0d0a09', rand='#0d0a09', seed=3), 1.2, ['ohrmarken']),
    swaledale=('Swaledale', dict(wolle='#c4bbab', spitze='#e9e2d5', kopf='#1b1817', beine='#d8cfc0', gespraenkelt='#2b2523', kappe=True, maul='#dcd5c9', augenfleck='#d9d2c6', nase='#2a2422', ohr='#8a6f66', wimper='#1a1412', rand='#14100f', seed=4), 1., ['hoerner', 'ohrmarken']),
    braun=('Braun', dict(wolle='#3a2820', spitze='#6b4d3b', tief='#2a1c16', kopf='#241a16', nase='#141010', ohr='#4a3630', seed=5), .45, []))
var = []
for i, (k, (name, w, h, z)) in enumerate(FARBEN.items()):
    if SCHNELL and k not in ('braunvieh', 'fleckvieh', 'schwarzbunt', 'weiss', 'schwarzkopf', 'swaledale', 'gems', 'gescheckt'): continue
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haar' + 'karten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll): speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, fell(**w)), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', haeufig=h, zubehoer=z)); sag('Farbe', k)
straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=.7, dichte=[84, 74, 56, 40], buendel=[(.10, .60), (.06, .48), (.0, .30), (.0, .25)], lang0=.42, locke=.8, fein=[.46, .46, .46, .42]) if KUH else straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=2.2, dichte=[74, 66, 52, 40], buendel=[(.30, .75), (.20, .60), (.05, .35), (.0, .25)], lang0=.5, locke=1.2 if ZIE else 3.2, fein=[.6, .6, .6, .42])

# ---------- Haarkarten: Schwanzquaste, Stirnschopf, Saum am Ohr ----------
nah = N['nah']; W_ = (nah['j'], nah['w']); zuf = lambda r, p, a: (r.random((len(p), 3)).astype(F32) - .5) * a; art_ = lambda ar, k, p: ar.get(k, np.zeros(len(p), F32))
if KUH: quast = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: (K.schwanz.dist(p) < .01) * (p[:, 2] < -.86) * glatt(.86, .74, p[:, 1]) * (p[:, 1] > .50), lambda p, n, r: n * .26 + vek(0, -1, 0) + zuf(r, p, .24), lambda p, r: .11 + .19 * r.random(len(p)) ** 1.3, .021, 190, 5, .42, 5, spalte=(0, 3), auf=.004)
if KUH: schopf = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: (lambda x, a, h: glatt(.062, .040, x) * glatt(-.085, -.060, a) * glatt(.045, .010, a) * (h > .06) * (n[:, 1] > .1))(*kopfraum(p)), lambda p, n, r: KA * .75 + n * .35 + np.stack([p[:, 0] * 5, np.zeros(len(p), F32), np.zeros(len(p), F32)], 1) + zuf(r, p, .7), lambda p, r: .055 + .045 * r.random(len(p)), .020, 120, 7, .30, 3, spalte=(0, 3), auf=.004)
saum = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: glatt(.02, .10, art_(ar, 'innen', p)) * glatt(.75, .35, art_(ar, 'innen', p)) * amohr(p), lambda p, n, r: n * .45 + np.stack([np.sign(p[:, 0]) * .75, np.full(len(p), -.25, F32), np.full(len(p), .35, F32)], 1) + zuf(r, p, .7), lambda p, r: (.022 + .026 * r.random(len(p)) ** 1.4) * (1 if KUH else .45), .014 if KUH else .0065, 190 if KUH else 90, 11, .18, 2, spalte=(3, 4))
if ZIE: # Bart, Schwanz, längeres Haar an Rücken, Brust und Hosen
    hr = lambda wo, richt, lang, br, n_, se, st=.30, ab=3: haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], wo, richt, lang, br, n_, se, st, ab, spalte=(0, 3), auf=.002)
    bart = hr(lambda p, n, ar: (lambda x, a, h: glatt(.0125, .0060, x) * glatt(.138, .150, a) * glatt(.186, .176, a) * (h < -.040))(*kopfraum(p)), lambda p, n, r: n * .15 + vek(0, -1, -.10) + zuf(r, p, .28), lambda p, r: .060 + .070 * r.random(len(p)), .013, 46, 5)
    wedel = hr(lambda p, n, ar: (K.schwanz.dist(p) < .004) * (p[:, 1] > .665), lambda p, n, r: n * .55 + vek(0, .75, -.45) + zuf(r, p, .4), lambda p, r: .035 + .040 * r.random(len(p)), .012, 60, 6)
    ruecken = hr(lambda p, n, ar: glatt(.030, .012, np.abs(p[:, 0])) * (n[:, 1] > .6) * (p[:, 2] < .30) * (p[:, 2] > -.30), lambda p, n, r: n * .30 + vek(0, .10, -1) + np.stack([np.sign(p[:, 0]) * .6, np.zeros(len(p), F32), np.zeros(len(p), F32)], 1) + zuf(r, p, .4), lambda p, r: .035 + .030 * r.random(len(p)), .015, 110, 7)
    franse = hr(lambda p, n, ar: np.maximum(glatt(-.1, -.6, n[:, 1]) * (p[:, 1] > .33) * (p[:, 1] < .56) * (np.abs(p[:, 0]) < .10), .5 * (p[:, 2] < -.26) * (p[:, 1] > .36) * (p[:, 1] < .56)), lambda p, n, r: n * .25 + vek(0, -1, -.25) + zuf(r, p, .35), lambda p, r: .030 + .035 * r.random(len(p)), .015, 150, 8)
N['locken'] = zusammen(quast, schopf, saum) if KUH else zusammen(bart, wedel, ruecken, franse, saum) if ZIE else zusammen(locken(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], 460, lambda p, n, l: np.clip((l - .018) / .03, 0, 1) * (.30 + .60 * np.clip(-n[:, 1] * 1.2 + .25, 0, 1)), breite=(.012, .024), lang=1.25), saum)

# ---------- Zubehör: Hörner, Ohrmarken, Glocke am Lederriemen ----------
lin = lambda h: tuple(float(x) ** 2.2 for x in hex3(h))
def starr(P, Nn, C, I, b): n = len(P); j = np.zeros((n, 4), np.uint8); j[:, 0] = namen.index(b); w = np.zeros((n, 4), F32); w[:, 0] = 1; return dict(p=np.array(P, F32), n=norm(np.array(Nn, F32)), uv=np.zeros((n, 2), F32), tri=np.array(I, int), j=j, w=w, c=np.array(C, F32))
def schlauch(weg, dick, farbe, b, n=10, fein=5):
    q = Rohr([pt(a, r, None) for a, r in zip(weg, dick)], fein=fein); P, Nn, C, I = [], [], [], []; u = None
    for i in range(len(q.P)):
        t = norm(q.P[min(i + 1, len(q.P) - 1)] - q.P[max(i - 1, 0)]); u = norm(np.cross(t, vek(0, 0, 1))) if u is None else norm(u - t * (u @ t)); v = np.cross(t, u)
        for j in range(n): w = 2 * math.pi * j / n; o = u * math.cos(w) + v * math.sin(w); P.append(q.P[i] + o * q.R[i]); Nn.append(o); C.append((*farbe(i / (len(q.P) - 1)), 0))
        if i: a, c = (i - 1) * n, i * n; I += [x for j in range(n) for x in ((a + j, a + (j + 1) % n, c + j), (a + (j + 1) % n, c + (j + 1) % n, c + j))]
    P.append(q.P[-1] + t * q.R[-1]); Nn.append(t); C.append((*farbe(1), 0)); e = (len(q.P) - 1) * n; I += [(e + j, e + (j + 1) % n, len(P) - 1) for j in range(n)]; return starr(P, Nn, C, I, b)
def hornfarbe(t): a, b, c = np.array(lin('#8f8270')), np.array(lin('#d8c9ab')), np.array(lin('#2e2723')); g = (.93 + .07 * math.sin(t * 60)) if t < .45 else 1; return tuple(float(x) * g for x in (a + (b - a) * min(1, t * 4)) * (1 - max(0, min(1, (t - .62) / .3))) + c * max(0, min(1, (t - .62) / .3)))
hoerner = [schlauch([(s * x, y, z) for x, y, z in ((.066, 1.427, 1.117), (.118, 1.457, 1.117), (.178, 1.481, 1.137), (.220, 1.525, 1.171), (.222, 1.577, 1.183))], (.0300, .0270, .0220, .0150, .0050), hornfarbe, 'Kopf') for s in (1, -1)]; N['zub_hoerner'] = zusammen(*hoerner) if KUH else zusammen(*[schlauch([kr(s * x, a, h) for x, a, h in ((.0180, .012, .034), (.0195, .004, .058), (.0240, -.016, .092), (.0310, -.050, .124), (.0410, -.096, .140), (.0530, -.142, .138), (.0610, -.172, .126))], (.0140, .0136, .0122, .0102, .0078, .0048, .0018), lambda t: tuple(x * (.88 + .12 * math.sin(t * 110)) for x in hornfarbe(min(1, t * .9 + .02))), 'Kopf', 10, 6) for s in (1, -1)]) if ZIE else zusammen(*[schlauch([(s * x, y, z) for x, y, z in ((.024, .782, .398), (.048, .803, .374), (.077, .797, .346), (.099, .764, .334), (.110, .722, .348), (.114, .694, .382), (.117, .698, .414), (.124, .716, .428))], (.0150, .0155, .0145, .0130, .0112, .0088, .0060, .0025), lambda t: tuple(x * (.86 + .14 * math.sin(t * 130)) for x in hornfarbe(t * .8)), 'Kopf', 10, 6) for s in (1, -1)])
def tafel(m_, u, v, b, farbe, dick=.0016): # Ohrmarke: flaches Schild mit abgeschrägten Ecken
    n_ = norm(np.cross(u, v)); e = [(-.7, 1), (.7, 1), (1, .6), (1, -1), (-1, -1), (-1, .6)]; P, Nn, C, I = [], [], [], []
    for s in (1, -1): o = len(P); P += [m_ + u * x + v * y + n_ * dick * s for x, y in e]; Nn += [n_ * s] * 6; C += [(*farbe, 0)] * 6; I += [(o, o + i, o + i + 1)[::s] for i in range(1, 5)]
    return starr(P, Nn, C, I, b)
gelb = lin('#d9a92c'); N['zub_ohrmarken'] = zusammen(*[(tafel(vek(.205 * s, 1.370, 1.108), vek(.024 * s, .002, -.003), vek(0, .026, -.004), f'Ohr{e}2', gelb) if KUH else tafel(vek(.082 * s, .890, .4465), vek(.0085 * s, .001, -.001), vek(0, .014, -.002), f'Ohr{e}', gelb, .0009) if ZIE else tafel(vek(.080 * s, .766, .410), vek(.0085 * s, .001, -.001), vek(0, .014, -.002), f'Ohr{e}', gelb, .0009)) for s, e in ((1, 'L'), (-1, 'R'))])
def ring(c, rx, ry, nick, n=16): a = np.linspace(0, 2 * math.pi, n, endpoint=False); s, co = math.sin(math.radians(nick)), math.cos(math.radians(nick)); return [(c[0] + rx * math.cos(t), c[1] + ry * math.sin(t) * co, c[2] + ry * math.sin(t) * s) for t in a]
if KUH: riem = riemen(K, ring((0, 1.165, .860), .14, .24, -36, 16), .058, lin('#4a2f1d'), namen, fein=5, abstand=.006, dick=.006, band=0, flach=.3, straff=10); tief_ = riem['p'][np.argmin(riem['p'][:, 1])]
def glocke(o): # Schelle aus Blech, unten breiter, oben Bügel
    P, Nn, C, I = [], [], [], []; prof = [(.004, .030), (.022, .030), (.034, .024), (.046, -.010), (.056, -.052), (.062, -.082), (.058, -.083), (.050, -.050), (.030, .010)]; n = 16; br = [np.array(lin(x)) for x in ('#8d6a34', '#c09a55', '#5a4322')]
    for i, (r, y) in enumerate(prof):
        for j in range(n): w = 2 * math.pi * j / n; q = vek(math.cos(w), 0, math.sin(w) * .72); a, b = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]; P.append(np.array(o) + q * r + vek(0, y, 0)); Nn.append(norm(q * (a[1] - b[1]) + vek(0, b[0] - a[0], 0))); C.append((*(br[2] if i > 5 else br[0] + (br[1] - br[0]) * (.5 + .5 * math.sin(j * 2.1 + i))), 0))
        if i: a, c = (i - 1) * n, i * n; I += [x for j in range(n) for x in ((a + j, a + (j + 1) % n, c + j), (a + (j + 1) % n, c + (j + 1) % n, c + j))]
    return starr(P, Nn, C, I, 'Hals3')
if KUH: N['zub_glocke'] = zusammen(riem, glocke(tief_ + vek(0, -.040, .004)), schlauch([tuple(tief_ + vek(x, y, .004)) for x, y in ((-.022, -.014), (-.016, .010), (.016, .010), (.022, -.014))], (.005,) * 4, lambda t: lin('#4b4036'), 'Hals3', 6, 3))

GANG['ketten'] = [dict(knochen=['Schwanz1', 'Schwanz2', 'Schwanz3'], schwing=dict(winkel=[2, 7, 0], takt=.20, welle=.7), weich=.6, zucken=dict(winkel=[8, 42, 0], alle=5, dauer=.9), bei=dict(Galopp=[[30, 0, 0], [18, 0, 0], [6, 0, 0]]))] + [
    dict(knochen=['Ohr' + e, 'Ohr' + e + '2'], schwing=dict(winkel=[2, 4 * s, 3 * s], takt=.13, welle=.3), zucken=dict(winkel=[12, 26 * s, 12 * s], alle=3.5, dauer=.34), bei=dict(Grasen=[[0, -10 * s, -8 * s], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))]
GANG['musse'] = dict(Stehen=4, Umsehen=2, Grasen=8, Schnuppern=1); QU = ['Eigene Modellierung (scripts/blender/tiere_weide.py), keine fremden Dateien; Maße nach gemeinfreien Fotos (iNaturalist, CC0)']
glb(f'{ZIEL}/{ART}.glb', N, KN)
plan = dict(art=ART, name='Kuh' if KUH else 'Ziege' if ZIE else 'Schaf', glb=f'{ART}.glb', masse=MASSE, stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, rauh=.9 if KUH else .97, **({} if KUH or ZIE else dict(fell=dict(laenge=LAENGE, dichte=15, schichten=[7, 13], schwer=.10, wolle=.9, kraus=.8))), gang=GANG, gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, zubehoer=dict(hoerner='Hörner', ohrmarken='Ohrmarken', **(dict(glocke='Glocke am Lederriemen') if KUH else {})), quellen=QU)
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
for f in sorted(os.listdir(ZIEL), key=lambda f: f.endswith('.json')):
    if f.endswith(('.webp', '.glb', '.json')): shutil.copyfile(f'{ZIEL}/{f}', f'{FERTIG}/{f}')
sag('fertig')
