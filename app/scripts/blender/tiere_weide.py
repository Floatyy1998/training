# Weidetiere: blender -b --factory-startup -P scripts/blender/tiere_weide.py -- <kuh> [schnell]
# Kuh nach Fotos von Braunvieh, Grauvieh und Fleckvieh (gemeinfrei, iNaturalist): waagerechter Rücken mit kantigen Hüfthöckern, tiefer Bauch, Euter, Wamme,
# keilförmiger Kopf mit breiter Stirn, nacktem feuchtem Flotzmaul, waagerechten Ohren mit hellem Haar innen, zwei Klauen mit Afterklauen, Schwanz mit Quaste
import os, sys, json, math, hashlib, pickle, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tiere_lib import *

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['kuh']; ART = arg[0]; SCHNELL = 'schnell' in arg
FERTIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/models/tiere')); os.makedirs(FERTIG, exist_ok=True); leeren()
# Zwischenlager wie beim Lama: ein abgebrochener Lauf macht beim nächsten Mal weiter, an ihren Platz kommen die Dateien erst zusammen am Ende
ZIEL = os.path.join(tempfile.gettempdir(), 'rampe-tiere', ART + ('-schnell' if SCHNELL else '')); os.makedirs(ZIEL, exist_ok=True)
SELBST, BIB = (open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf8').read() for f in ('tiere_weide.py', 'tiere_lib.py')); marke = lambda *t: hashlib.md5('|'.join(t).encode()).hexdigest()
LAENGE = .03
def pt(p, r, b, l=.008, f=1.): return dict(p=p, r=r, b=b if b is None or isinstance(b, dict) else {b: 1.}, l=l, f=f)

# ---------- Kopfraum: x quer, a vom Genick zum Maul, h zur Stirn hin ----------
KW = 50.; KO = vek(0, 1.375, 1.085); KA = vek(0, -math.sin(math.radians(KW)), math.cos(math.radians(KW))); KH = vek(0, math.cos(math.radians(KW)), math.sin(math.radians(KW)))
def kr(x, a, h): return tuple(float(v) for v in KO + vek(x, 0, 0) + KA * a + KH * h)
def kopfraum(p): q = p - KO; return np.abs(p[:, 0]), q @ KA, q @ KH
AUGE = dict(p=kr(.0945, .168, .046), r=.0225, blick=tuple(float(v) for v in norm(vek(.90, 0, 0) + KA * .26 + KH * .16)), knochen='Kopf', lid=(22, 24), spalt=(48, 22, 23, 12), wimpern=(.62, 1.))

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
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; m = glatt(-.36, -.22, z) * glatt(.30, .16, z) * glatt(.76, .92, y) * glatt(1.33, 1.22, y) * (x > .15); return .0045 * m * np.sin((z + (1.1 - y) * .32) * 66) + (fbm(p, 4.5, 3, 2) - .5) * .012 * glatt(.55, .75, y) * (z < .9)
    K = Koerper(beule); d = K.dazu
    # Rumpf: gerader Rücken, tiefer Bauch, vorn schmaler
    d(Rohr([pt((0, 1.175, -.785), .150, 'Becken', f=.95), pt((0, 1.110, -.660), .255, 'Becken', f=.92), pt((0, 1.030, -.400), .348, {'Becken': .65, 'Ruecken': .35}, f=.86), pt((0, .978, -.080), .400, {'Ruecken': 1}, f=.90), pt((0, .984, .180), .396, {'Ruecken': .4, 'Brust': .6}, f=.81), pt((0, 1.020, .420), .358, 'Brust', f=.66), pt((0, 1.045, .600), .280, 'Brust', f=.60), pt((0, 1.050, .700), .185, 'Brust', f=.64)], k=.08, strich=-1, hang=.25, fein=9))
    d(Rohr([pt((0, 1.335, -.74), .040, 'Becken'), pt((0, 1.362, -.46), .044, 'Becken'), pt((0, 1.352, -.10), .036, 'Ruecken'), pt((0, 1.358, .20), .042, 'Brust'), pt((0, 1.372, .40), .052, 'Brust', f=.8), pt((0, 1.325, .58), .050, {'Brust': .6, 'Hals1': .4}, f=.8)], k=.09, strich=-1, hang=.1, fein=6))   # Rückgrat und Widerrist
    d(Ei((.196, 1.292, -.410), (.062, .048, .080), {'Becken': .8, 'Ruecken': .2}, k=.15, gier=-18, l=.008, strich=(0, -.3, -1)), 1)         # Hüfthöcker
    d(Ei((.115, 1.225, -.800), (.045, .060, .045), {'Becken': 1}, k=.07, l=.008, strich=(0, -1, -.3)), 1)                       # Sitzbeinhöcker
    d(Ei((.400, 1.215, -.255), (.105, .080, .100), None, k=.10, minus=True), 1)                                                            # Hungergrube hinter der letzten Rippe
    # Hals, seitlich flach, unten mit Wamme
    d(Rohr([pt((0, 1.060, .50), .305, 'Brust', f=.60), pt((0, 1.100, .68), .252, {'Hals1': .7, 'Hals2': .3}, f=.54), pt((0, 1.165, .82), .214, {'Hals2': .4, 'Hals3': .6}, f=.54), pt((0, 1.232, .93), .184, {'Hals3': .3, 'Hals4': .7}, f=.56), pt((0, 1.300, 1.015), .154, {'Hals5': .8, 'Kopf': .2}, f=.62), pt((0, 1.368, 1.080), .112, 'Kopf', f=.80)], k=.09, strich=-1, hang=.35, fein=7))
    d(Rohr([pt((0, .665, .48), .070, 'Brust', f=.8), pt((0, .715, .66), .095, 'Brust', f=.42), pt((0, .835, .790), .085, {'Brust': .5, 'Hals1': .5}, f=.28), pt((0, .960, .890), .065, {'Hals2': .6, 'Hals3': .4}, f=.26), pt((0, 1.085, .990), .040, 'Hals4', f=.32)], k=.07, strich=-1, hang=.7, fein=6))   # Wamme und Brustspitze
    K.vorn = len(K.teile); kopf_kuh(d)
    # Vorderbein
    d(Ei((.180, 1.130, .420), (.055, .245, .130), {'SchulterL': .7, 'Brust': .3}, k=.10, nick=-24, l=.008, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.168, .985, .505), .112, {'SchulterL': .4, 'OberarmL': .6}, f=.72), pt((.178, .870, .435), .112, 'OberarmL', f=.74), pt((.176, .770, .385), .092, {'OberarmL': .4, 'UnterarmL': .6}, f=.80), pt((.171, .650, .392), .068, 'UnterarmL', f=.86), pt((.167, .530, .400), .052, 'UnterarmL', f=.92), pt((.165, .455, .405), .0505, {'UnterarmL': .6, 'MittelhandL': .4}, f=.98), pt((.165, .405, .405), .0470, {'UnterarmL': .3, 'MittelhandL': .7}, f=1.), pt((.165, .345, .398), .0365, 'MittelhandL', f=1.02), pt((.165, .250, .396), .0335, 'MittelhandL', f=1.05), pt((.165, .165, .400), .0440, {'MittelhandL': .7, 'ZehenVL': .3}, f=1.06), pt((.165, .120, .412), .0420, 'ZehenVL', f=1.10), pt((.165, .085, .430), .0440, 'ZehenVL', f=1.18)], k=.05, strich=1, hang=.8, fein=5), 1)
    klauen(d, .165, .436, .354, 'ZehenVL', 1.)
    # Hinterbein: breite Keule, trockenes Sprunggelenk
    d(Ei((.165, 1.030, -.520), (.095, .270, .200), {'OberschenkelL': .7, 'Becken': .3}, k=.10, nick=10, l=.008, strich=(0, -1, -.2)), 1)
    d(Ei((.140, 1.000, -.655), (.080, .270, .150), {'OberschenkelL': .75, 'Becken': .25}, k=.09, nick=-6, l=.008, strich=(0, -1, -.1)), 1)
    d(Rohr([pt((.165, 1.000, -.500), .175, 'OberschenkelL', f=.60), pt((.186, .860, -.495), .175, 'OberschenkelL', f=.56), pt((.189, .765, -.530), .128, {'OberschenkelL': .3, 'UnterschenkelL': .7}, f=.66), pt((.184, .680, -.588), .086, 'UnterschenkelL', f=.72), pt((.178, .605, -.640), .0570, 'UnterschenkelL', f=.80), pt((.176, .545, -.682), .0530, {'UnterschenkelL': .5, 'MittelfussL': .5}, f=.84), pt((.175, .480, -.688), .0460, 'MittelfussL', f=.90), pt((.175, .390, -.672), .0375, 'MittelfussL', f=.98), pt((.175, .270, -.650), .0345, 'MittelfussL', f=1.02), pt((.175, .170, -.630), .0445, {'MittelfussL': .7, 'ZehenHL': .3}, f=1.05), pt((.175, .122, -.616), .0420, 'ZehenHL', f=1.08), pt((.175, .085, -.598), .0435, 'ZehenHL', f=1.15)], k=.05, strich=1, hang=.8, fein=5), 1)
    d(Rohr([pt((.184, .740, -.640), .0220, 'UnterschenkelL', f=.7), pt((.179, .640, -.716), .0230, 'UnterschenkelL', f=.8), pt((.176, .575, -.738), .0290, {'UnterschenkelL': .3, 'MittelfussL': .7}, f=.8), pt((.175, .510, -.722), .0270, 'MittelfussL', f=.8)], k=.035, hang=.8), 1)   # Achillessehne und Ferse
    klauen(d, .175, -.592, -.676, 'ZehenHL', .97)
    # Euter mit vier Zitzen
    d(Ei((.056, .700, -.400), (.106, .150, .200), {'Becken': .6, 'Ruecken': .4}, k=.05, l=.002, art='euter'), 1)
    for z, y in ((-.300, .575), (-.480, .568)): d(Rohr([pt((.066, y, z), .0200, {'Becken': .6, 'Ruecken': .4}, .0005), pt((.070, y - .036, z + .002), .0135, {'Becken': .6, 'Ruecken': .4}, .0005), pt((.071, y - .066, z + .002), .0110, {'Becken': .6, 'Ruecken': .4}, .0005)], k=.012, art='euter'), 1)
    # Schwanz: Ansatz über den Sitzbeinen, dünne Rübe, unten Quaste
    d(Rohr([pt((0, 1.345, -.70), .046, 'Becken'), pt((0, 1.330, -.800), .037, {'Becken': .3, 'Schwanz1': .7}), pt((0, 1.230, -.872), .029, 'Schwanz1'), pt((0, 1.060, -.900), .0230, {'Schwanz1': .3, 'Schwanz2': .7}), pt((0, .900, -.905), .0190, 'Schwanz2'), pt((0, .740, -.902), .0165, 'Schwanz3', .012), pt((0, .620, -.898), .0190, 'Schwanz3', .020), pt((0, .500, -.892), .0060, 'Schwanz3', .020)], k=.030, strich=1, hang=.5)); K.schwanz = K.teile[-1]
    return K
def klauen(d, x, z, za, b, g):
    """zwei Hornklauen mit Spalt, weicher Ballen dahinter, oben hinten zwei Afterklauen"""
    for s in (-1, 1):
        o = x + s * .0265 * g; m = lambda p, r, f=.80: pt(p, r * g, b, 0, f)
        d(Rohr([m((o - s * .002, .086, z - .014), .0350, .84), m((o, .056, z + .004), .0385, .76), m((o, .030, z + .024), .0370, .74), m((o - s * .002, .013, z + .042), .0265, .80)], k=.004, art='nagel'), 1)
        d(Ei((o, .030, z - .026), (.0260 * g, .044, .036 * g), {b: 1}, k=.022, l=0, art='nagel'), 1)
        d(Ei((x + s * .026, .152, za), (.0125, .0190, .0130), {b: 1}, k=.006, l=0, art='nagel', nick=-20), 1)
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
    d(Ei(tuple(float(v) for v in vek(*AUGE['p']) - vek(.0022, 0, 0)), (.0262, .0248, .0282), {'Kopf': 1}, k=.026, l=.003, art='lid', nick=KW, strich=tuple(float(v) for v in -KA)), 1)   # Lider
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
    posen=dict(Liegen=dict(tief=[.590, .560], vorn=[4, 16, -82, 92, 98], hinten=[0, -26, 36, -84, -80], spreiz=[5, 9], hals=[-6, -4, 0, 0, 2, 4], dauer=3.2)))
KN = knochen_kuh(); K = koerper_kuh(); MASSE = dict(schulter=1.42, kopf=1.48, hoehe=1.52, laenge=2.30, breite=.74, hoeheGesenkt=1.44); GANG = GANG_KUH
if 'form' in arg: sys.exit(0)

# ---------- Wo es fein sein muss, Bildteile ----------
def augweite(p): return np.linalg.norm(np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']), axis=1)
OHREN = [t for t in K.teile if t.art == 'ohr']; amohr = lambda p: (np.abs(p[:, 0]) > .112) & (p[:, 1] > 1.32) & (np.min([t.dist(p) for t in OHREN], 0) < .006)
amschwanz = lambda p, nah: (K.schwanz.dist(p) < nah) & (p[:, 2] < -.80); amkopf = lambda p: (lambda x, a, h: glatt(-.06, .02, a) * glatt(-.215, -.165, h))(*kopfraum(p))
ameuter = lambda p: (np.abs(p[:, 0]) < .175) & (p[:, 1] < .775) & (p[:, 2] < -.225) & (p[:, 2] > -.625) & (p[:, 1] > .50) & (np.min([t.dist(p) for t in K.teile if t.art == 'euter'], 0) < .012)
def kopf(p):
    x, a, h = kopfraum(p); ak = amkopf(p); k = .70 * ak; k = np.maximum(k, glatt(.062, .040, augweite(p))); k = np.maximum(k, .88 * glatt(.42, .455, a) * ak); k = np.maximum(k, .66 * amohr(p)); k = np.maximum(k, .74 * glatt(.20, .13, p[:, 1])); k = np.maximum(k, .32 * glatt(.72, .60, p[:, 1]) * (np.abs(p[:, 0]) > .09)); k = np.maximum(k, .34 * amschwanz(p, .02)); return np.maximum(k, .45 * ameuter(p)).astype(F32)
def grob(p): return np.maximum(np.maximum(.55 * kopf(p), .75 * glatt(.055, .035, augweite(p))), .85 * amschwanz(p, .03)).astype(F32)
def stueck(c, n):
    s = (c[:, 0] < 0).astype(int); ax, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]; x, a, h = kopfraum(c); sn = n[:, 0] * np.where(c[:, 0] < 0, -1, 1); vorn = z > 0
    o = 2 + s; o = np.where(z + (y - 1.1) * .45 > .600, 6 + s, o); o = np.where((a > -.045) & (h > -.185), 8 + s, o); o = np.where(amohr(c), 10 + s + 2 * ((n @ norm(vek(0, -.24, .95))) > .10), o)
    bein = (y < np.where(vorn, .790, .800)) & (ax > .080) & ((np.abs(z - np.where(vorn, .40, -.60)) < .24)); o = np.where(bein, 14 + s + 2 * (sn > 0) + 4 * vorn, o); o = np.where(ameuter(c), 48 + s, o); o = np.where(amschwanz(c, .012), 4 + s, o)
    o = np.where(augweite(c) < 2.0 * AUGE['r'], 50 + s, o); o = np.where((a > .425) & (h > -.185), 52, o); zeh = y < .098; o = np.where(zeh, 22 + s + 2 * (ax > np.where(vorn, .165, .175)) + 4 * vorn + 8 * (sn > 0), o); return np.where(zeh & (n[:, 1] < -.6), 40 + s + 2 * vorn, o)
def uvfein(c): x, a, h = kopfraum(c); return np.where(augweite(c) < 2.0 * AUGE['r'], 1.6, np.where((a > .425) & (h > -.185), 1.5, 1)).astype(F32)
namen = [k[0] for k in KN]; NETZ = marke(SELBST.split('# ---------- Ab hier ' + 'nur Farbe')[0], BIB, ART); LAGER = f'{ZIEL}/netz.pkl'; ALT = None
if os.path.exists(LAGER):
    with open(LAGER, 'rb') as f_: ALT = pickle.load(f_) if pickle.load(f_) == NETZ else None
    if ALT: sag('Netz aus dem Zwischenlager')
N = ALT[0] if ALT else stufen(K, KN, LAENGE, ziele=(11500, 3600, 1400), h=.009 if SCHNELL else .0062, kopf=kopf, faktor=1.5, uvkopf=2.6, ohne=('spalt', 'loch'), stueck=stueck, uvfein=uvfein, grob=grob, gerade=lambda p: (p[:, 1] < .60) | (kopfraum(p)[1] > .40)); spiegelauge = dict(AUGE, p=(-AUGE['p'][0], *AUGE['p'][1:]), blick=(-AUGE['blick'][0], *AUGE['blick'][1:])); FELD = augen(N, [dict(AUGE, haut=K.feld), dict(spiegelauge, haut=K.feld)], namen, hoechstens=.09)

# ---------- Bilder ----------
STRICH = None
def haar(p, freq, seed, okt, strecke):
    global STRICH
    if STRICH is None: STRICH = Strichfeld(p, stueckweise(lambda x: K.eigen(x)[1], p))
    return STRICH.fbm(p, freq, seed, okt, strecke)
LOCH = [t for t in K.teile if t.minus and t.art == 'loch']
def lochweite(p):
    d = np.full(len(p), .05, F32); x, a, h = kopfraum(p); i = np.nonzero((x < .11) & (a > .43) & (h > -.10))[0]
    if len(i): d[i] = np.min([t.dist(p[i]) for t in LOCH], 0)
    return d
def relief(p, n, l, arten):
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
p, l, ar = m['p'], m['l'], m['arten']; null = np.zeros(len(p), F32); T = lambda k: ar.get(k, null); X, KAa, KHh = kopfraum(p); AK = amkopf(p); LW = lochweite(p)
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
    f = mal(f, T('euter') * .94, hex3(euter) * (.90 + .20 * fbm(p, 14, 5 + seed, 3))[:, None]); f = mal(f, T('nagel') * .96, hex3('#4a4038') * (.72 + .5 * fbm(p * vek(1, 5, 1), 30, 6, 2))[:, None])
    if quaste: f = mal(f, glatt(.98, .80, y) * (K.schwanz.dist(p) < .02) * (z < -.82), quaste)
    schmutz = glatt(.42, .04, y) * np.clip(fbm(p, 16, 77 + seed, 3) * 1.6 - .42, 0, 1) * .55 + .16 * glatt(.80, .55, y) * (fbm(p, 9, 78, 2) > .6); f = mal(f, schmutz * (1 - .5 * T('nagel')), '#5d4c3b')
    return np.clip(augenbild(m, f * (.62 + .38 * m['ao'])[:, None], FELD, iris=('#120a06', '#2c1a0e'), wimper=wimper, rand=None), 0, 1)
fell = fell_kuh; FARBEN = dict(
    braunvieh=('Braunvieh', dict(grund='#7d6e60', spitze='#a89a8a', vorn='#65574c', unten='#c9bca9', beine='#a3968a', ring='#e2d9ca', nase='#2a2625', quaste='#3a2a20', euter='#c9a08e', augenfleck='#4f443c'), 1.2, ['hoerner', 'ohrmarken']),
    grauvieh=('Grauvieh', dict(grund='#5b5049', spitze='#81756a', vorn='#423a36', unten='#b5a896', beine='#4a413c', ring='#e2d8c8', nase='#262221', quaste='#211a17', euter='#bf9684', augenfleck='#2f2926', seed=3), .8, ['ohrmarken']),
    fleckvieh=('Fleckvieh', dict(grund='#e4dac9', spitze='#f5eee2', flecken=('#9a5c36', .66, 1.55), weiss='#f1e9dc', beine='#ece3d5', nase='#cf9d8c', quaste='#e6dccb', ohr='#e8d5bb', wimper='#a58a72', rand='#6b4a3f', seed=2), 1.4, ['hoerner', 'ohrmarken']),
    rotbunt=('Rotbunt', dict(grund='#e6ddce', spitze='#f6efe4', flecken=('#6a3320', .60, 1.75), gesicht='#5f2d1c', blesse='#f1e9dd', beine='#e9e0d2', nase='#c99383', quaste='#e8dfd0', ohr='#b08d72', seed=5), .8, ['ohrmarken']),
    schwarzbunt=('Schwarzbunt', dict(grund='#e6e0d5', spitze='#f7f2e9', flecken=('#1d1a1a', .58, 1.70), gesicht='#1c1919', blesse='#f1ebe1', beine='#ebe5da', nase='#5a4643', quaste='#eae3d7', ohr='#8f8073', seed=8), 1., ['ohrmarken']),
    rot=('Rotbraun', dict(grund='#7d4322', spitze='#ab6838', unten='#c08a5c', ring='#c99f77', nase='#b98472', quaste='#6b391d', ohr='#cfa67f', augenfleck='#c0915f', seed=6), .7, ['hoerner', 'ohrmarken']),
    schwarz=('Schwarz', dict(grund='#171414', spitze='#322b28', nase='#1b1817', quaste='#15110f', ohr='#4a3d34', euter='#6a5148', seed=9), .5, ['ohrmarken']))
var = []
for i, (k, (name, w, h, z)) in enumerate(FARBEN.items()):
    if SCHNELL and k not in ('braunvieh', 'fleckvieh', 'schwarzbunt'): continue
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haar' + 'karten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll): speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, fell(**w)), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', haeufig=h, zubehoer=z)); sag('Farbe', k)
straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=.8, dichte=[70, 62, 46, 40], buendel=[(.20, .70), (.12, .55), (.0, .30), (.0, .25)], lang0=.45, locke=1.1, fein=[.6, .6, .6, .42])

# ---------- Haarkarten: Schwanzquaste, Stirnschopf, Saum am Ohr ----------
nah = N['nah']; W_ = (nah['j'], nah['w']); zuf = lambda r, p, a: (r.random((len(p), 3)).astype(F32) - .5) * a; art_ = lambda ar, k, p: ar.get(k, np.zeros(len(p), F32))
quast = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: (K.schwanz.dist(p) < .01) * (p[:, 2] < -.86) * glatt(.86, .74, p[:, 1]) * (p[:, 1] > .50), lambda p, n, r: n * .40 + vek(0, -1, 0) + zuf(r, p, .35), lambda p, r: .16 + .12 * r.random(len(p)), .030, 110, 5, .30, 4, spalte=(0, 3), auf=.004)
schopf = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: (lambda x, a, h: glatt(.062, .040, x) * glatt(-.085, -.060, a) * glatt(.045, .010, a) * (h > .06) * (n[:, 1] > .1))(*kopfraum(p)), lambda p, n, r: KA * .75 + n * .35 + np.stack([p[:, 0] * 5, np.zeros(len(p), F32), np.zeros(len(p), F32)], 1) + zuf(r, p, .7), lambda p, r: .055 + .045 * r.random(len(p)), .020, 120, 7, .30, 3, spalte=(0, 3), auf=.004)
saum = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: glatt(.02, .10, art_(ar, 'innen', p)) * glatt(.75, .35, art_(ar, 'innen', p)) * amohr(p), lambda p, n, r: n * .45 + np.stack([np.sign(p[:, 0]) * .75, np.full(len(p), -.25, F32), np.full(len(p), .35, F32)], 1) + zuf(r, p, .7), lambda p, r: .022 + .026 * r.random(len(p)) ** 1.4, .014, 190, 11, .18, 2, spalte=(3, 4))
N['locken'] = zusammen(quast, schopf, saum)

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
hoerner = [schlauch([(s * x, y, z) for x, y, z in ((.066, 1.427, 1.117), (.118, 1.457, 1.117), (.178, 1.481, 1.137), (.220, 1.525, 1.171), (.222, 1.577, 1.183))], (.0300, .0270, .0220, .0150, .0050), hornfarbe, 'Kopf') for s in (1, -1)]; N['zub_hoerner'] = zusammen(*hoerner)
def tafel(m_, u, v, b, farbe, dick=.0016): # Ohrmarke: flaches Schild mit abgeschrägten Ecken
    n_ = norm(np.cross(u, v)); e = [(-.7, 1), (.7, 1), (1, .6), (1, -1), (-1, -1), (-1, .6)]; P, Nn, C, I = [], [], [], []
    for s in (1, -1): o = len(P); P += [m_ + u * x + v * y + n_ * dick * s for x, y in e]; Nn += [n_ * s] * 6; C += [(*farbe, 0)] * 6; I += [(o, o + i, o + i + 1)[::s] for i in range(1, 5)]
    return starr(P, Nn, C, I, b)
gelb = lin('#d9a92c'); N['zub_ohrmarken'] = zusammen(*[tafel(vek(.205 * s, 1.370, 1.108), vek(.024 * s, .002, -.003), vek(0, .026, -.004), f'Ohr{e}2', gelb) for s, e in ((1, 'L'), (-1, 'R'))])
def ring(c, rx, ry, nick, n=16): a = np.linspace(0, 2 * math.pi, n, endpoint=False); s, co = math.sin(math.radians(nick)), math.cos(math.radians(nick)); return [(c[0] + rx * math.cos(t), c[1] + ry * math.sin(t) * co, c[2] + ry * math.sin(t) * s) for t in a]
riem = riemen(K, ring((0, 1.165, .860), .14, .24, -36, 16), .058, lin('#4a2f1d'), namen, fein=5, abstand=.006, dick=.006, band=0, flach=.3, straff=10); tief_ = riem['p'][np.argmin(riem['p'][:, 1])]
def glocke(o): # Schelle aus Blech, unten breiter, oben Bügel
    P, Nn, C, I = [], [], [], []; prof = [(.004, .030), (.022, .030), (.034, .024), (.046, -.010), (.056, -.052), (.062, -.082), (.058, -.083), (.050, -.050), (.030, .010)]; n = 16; br = [np.array(lin(x)) for x in ('#8d6a34', '#c09a55', '#5a4322')]
    for i, (r, y) in enumerate(prof):
        for j in range(n): w = 2 * math.pi * j / n; q = vek(math.cos(w), 0, math.sin(w) * .72); a, b = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]; P.append(np.array(o) + q * r + vek(0, y, 0)); Nn.append(norm(q * (a[1] - b[1]) + vek(0, b[0] - a[0], 0))); C.append((*(br[2] if i > 5 else br[0] + (br[1] - br[0]) * (.5 + .5 * math.sin(j * 2.1 + i))), 0))
        if i: a, c = (i - 1) * n, i * n; I += [x for j in range(n) for x in ((a + j, a + (j + 1) % n, c + j), (a + (j + 1) % n, c + (j + 1) % n, c + j))]
    return starr(P, Nn, C, I, 'Hals3')
N['zub_glocke'] = zusammen(riem, glocke(tief_ + vek(0, -.040, .004)), schlauch([tuple(tief_ + vek(x, y, .004)) for x, y in ((-.022, -.014), (-.016, .010), (.016, .010), (.022, -.014))], (.005,) * 4, lambda t: lin('#4b4036'), 'Hals3', 6, 3))

GANG['ketten'] = [dict(knochen=['Schwanz1', 'Schwanz2', 'Schwanz3'], schwing=dict(winkel=[2, 7, 0], takt=.20, welle=.7), weich=.6, zucken=dict(winkel=[8, 42, 0], alle=5, dauer=.9), bei=dict(Galopp=[[-30, 0, 0], [-20, 0, 0], [-8, 0, 0]]))] + [
    dict(knochen=['Ohr' + e, 'Ohr' + e + '2'], schwing=dict(winkel=[2, 4 * s, 3 * s], takt=.13, welle=.3), zucken=dict(winkel=[12, 26 * s, 12 * s], alle=3.5, dauer=.34), bei=dict(Grasen=[[0, -10 * s, -8 * s], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))]
GANG['musse'] = dict(Stehen=4, Umsehen=2, Grasen=8, Schnuppern=1); QU = ['Eigene Modellierung (scripts/blender/tiere_weide.py), keine fremden Dateien; Maße nach gemeinfreien Fotos (iNaturalist, CC0)']
glb(f'{ZIEL}/{ART}.glb', N, KN)
plan = dict(art=ART, name='Kuh', glb=f'{ART}.glb', masse=MASSE, stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, rauh=.9, gang=GANG, gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, zubehoer=dict(hoerner='Hörner', ohrmarken='Ohrmarken', glocke='Glocke am Lederriemen'), quellen=QU)
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
for f in sorted(os.listdir(ZIEL), key=lambda f: f.endswith('.json')):
    if f.endswith(('.webp', '.glb', '.json')): shutil.copyfile(f'{ZIEL}/{f}', f'{FERTIG}/{f}')
sag('fertig')
