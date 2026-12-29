# Dromedar: blender -b --factory-startup -P scripts/blender/tiere_dromedar.py -- dromedar [schnell]
# Nach gemeinfreien Fotos (iNaturalist): hoher Rücken, der in EINEN Höcker übergeht, hochgezogene Flanke, tief angesetzter Hals mit U-Bogen und Haarsaum an der Kehle,
# waagerecht getragener langer Kopf mit gewölbter Stirn, starken Augenbögen, schrägen Nasenschlitzen, gespaltener hängender Oberlippe und kleinen runden Ohren,
# lange trockene Beine mit nackten Schwielen an Brust, Ellbogen und Knien, breite weiche Sohlen mit zwei Nägeln, Schwanz mit dunkler Quaste
import os, sys, json, math, hashlib, pickle, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tiere_lib import *
import tiere_bein
# Große Teile gehen hier bis 15 cm weit weich ineinander über. Jedes Teil muss so weit auch mitgerechnet werden, sonst springt das Feld an seinem Kasten und die Haut reißt auf
_feld = Koerper.feld; Koerper.feld = lambda s, p, nah=.16: _feld(s, p, nah if nah is None else max(nah, .16))

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['dromedar']; ART = 'dromedar'; SCHNELL = 'schnell' in arg
FERTIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/models/tiere')); os.makedirs(FERTIG, exist_ok=True); leeren()
ZIEL = os.path.join(tempfile.gettempdir(), 'rampe-tiere', ART + ('-schnell' if SCHNELL else '')); os.makedirs(ZIEL, exist_ok=True)
SELBST, BIB = (open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf8').read() for f in ('tiere_dromedar.py', 'tiere_lib.py')); marke = lambda *t: hashlib.md5('|'.join(t).encode()).hexdigest()
BIB += open(tiere_bein.__file__, encoding='utf8').read()
LAENGE = .03
def pt(p, r, b, l=.008, f=1.): return dict(p=p, r=r, b=b if b is None or isinstance(b, dict) else {b: 1.}, l=l, f=f)

# ---------- Kopfraum: x quer, a vom Genick zum Maul, h zur Stirn hin ----------
KW = 11.; KO = vek(0, 1.835, 1.355); KA = vek(0, -math.sin(math.radians(KW)), math.cos(math.radians(KW))); KH = vek(0, math.cos(math.radians(KW)), math.sin(math.radians(KW)))
def kr(x, a, h): return tuple(float(v) for v in KO + vek(x, 0, 0) + KA * a + KH * h)
def kopfraum(p): q = p - KO; return np.abs(p[:, 0]), q @ KA, q @ KH
AUGE = dict(p=kr(.0630, .150, .034), r=.0225, blick=tuple(float(v) for v in norm(vek(.90, 0, 0) + KA * .30 + KH * .10)), knochen='Kopf', lid=(24, 24), spalt=(48, 22, 23, 12), wimpern=(.95, 1.45))
MAUL = .385

# ---------- Knochen ----------
def knochen():
    k = [('Becken', None, (0, 1.42, -.50)), ('Ruecken', 'Becken', (0, 1.47, -.10)), ('Brust', 'Ruecken', (0, 1.45, .30)), ('Hals1', 'Brust', (0, 1.345, .70)), ('Hals2', 'Hals1', (0, 1.290, .92)), ('Hals3', 'Hals2', (0, 1.345, 1.105)), ('Hals4', 'Hals3', (0, 1.475, 1.235)), ('Hals5', 'Hals4', (0, 1.640, 1.300)), ('Kopf', 'Hals5', tuple(float(v) for v in KO)), ('Kiefer', 'Kopf', kr(0, .040, -.055)),
         ('Schwanz1', 'Becken', (0, 1.500, -.690)), ('Schwanz2', 'Schwanz1', (0, 1.300, -.775)), ('Schwanz3', 'Schwanz2', (0, 1.080, -.790))]
    for s, x in (('L', 1), ('R', -1)):
        k += [('Ohr' + s, 'Kopf', (.060 * x, 1.892, 1.343)), ('Ohr' + s + '2', 'Ohr' + s, (.098 * x, 1.938, 1.328)),
              ('Schulter' + s, 'Brust', (.100 * x, 1.66, .42)), ('Oberarm' + s, 'Schulter' + s, (.155 * x, 1.300, .620)), ('Unterarm' + s, 'Oberarm' + s, (.163 * x, 1.090, .420)), ('Mittelhand' + s, 'Unterarm' + s, (.150 * x, .590, .462)), ('ZehenV' + s, 'Mittelhand' + s, (.150 * x, .165, .455)),
              ('Oberschenkel' + s, 'Becken', (.130 * x, 1.440, -.500)), ('Unterschenkel' + s, 'Oberschenkel' + s, (.185 * x, 1.060, -.380)), ('Mittelfuss' + s, 'Unterschenkel' + s, (.164 * x, .660, -.692)), ('ZehenH' + s, 'Mittelfuss' + s, (.160 * x, .165, -.628))]
    return k

def koerper():
    def beule(p, l): # flache Rippen, weiche Unruhe unter der Haut, wolliger Höcker
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; m = glatt(-.34, -.20, z) * glatt(.34, .20, z) * glatt(1.12, 1.24, y) * glatt(1.62, 1.50, y) * (x > .14)
        return .0035 * m * np.sin((z + (1.5 - y) * .30) * 58) + (fbm(p, 4.5, 3, 2) - .5) * .012 * glatt(.80, 1.05, y) * (z < 1.0) + (fbm(p, 16, 8, 3) - .5) * .030 * glatt(1.74, 1.92, y) * (z < .5)
    K = Koerper(beule); d = K.dazu
    # Rumpf: vorn am tiefsten, zur Flanke hochgezogen
    d(Rohr([pt((0, 1.395, -.700), .120, 'Becken', f=.92), pt((0, 1.425, -.580), .225, 'Becken', f=.84), pt((0, 1.490, -.340), .255, {'Becken': .6, 'Ruecken': .4}, f=.98), pt((0, 1.430, -.040), .338, 'Ruecken', f=.92), pt((0, 1.420, .220), .368, {'Ruecken': .4, 'Brust': .6}, f=.82), pt((0, 1.445, .440), .340, 'Brust', f=.70), pt((0, 1.455, .610), .265, 'Brust', f=.62), pt((0, 1.430, .730), .165, 'Brust', f=.66)], k=.08, strich=-1, hang=.25, fein=14))
    d(Rohr([pt((0, 1.560, -.640), .070, 'Becken', f=.8), pt((0, 1.690, -.480), .075, 'Becken', f=.9), pt((0, 1.760, -.300), .085, {'Becken': .4, 'Ruecken': .6}, .012), pt((0, 1.790, .280), .095, 'Brust', .014, .9), pt((0, 1.735, .480), .095, 'Brust', .012, .8), pt((0, 1.620, .640), .080, {'Brust': .7, 'Hals1': .3}, .012, .8)], k=.14, strich=-1, hang=.1, fein=6))   # Rückenlinie
    d(Ei((0, 1.755, .040), (.180, .215, .460), {'Ruecken': .7, 'Brust': .3}, k=.14, l=.014, strich=(0, -.4, -1))); d(Ei((0, 1.880, -.010), (.118, .205, .225), {'Ruecken': 1.}, k=.16, nick=-10, l=.024, strich=(0, .5, -1)))   # der eine Höcker
    d(Ei((.150, 1.520, -.500), (.060, .055, .080), {'Becken': 1.}, k=.13, l=.008, strich=(0, -.3, -1)), 1)              # Hüfthöcker
    d(Ei((.360, 1.330, -.330), (.110, .120, .110), None, k=.12, minus=True), 1)                                            # eingefallene Flanke
    d(Ei((0, 1.052, .445), (.090, .050, .115), {'Brust': 1.}, k=.05, l=.001, art='nagel'))                              # Schwiele unter der Brust
    # Hals: tief angesetzt, erst waagerecht nach vorn, dann steil nach oben
    d(Rohr([pt((0, 1.420, .560), .240, 'Brust', f=.62), pt((0, 1.330, .760), .176, {'Hals1': .8, 'Brust': .2}, f=.60), pt((0, 1.300, .945), .142, {'Hals1': .3, 'Hals2': .7}, f=.64), pt((0, 1.360, 1.120), .126, {'Hals2': .2, 'Hals3': .8}, f=.68), pt((0, 1.490, 1.240), .115, {'Hals3': .2, 'Hals4': .8}, f=.72), pt((0, 1.650, 1.305), .102, {'Hals4': .2, 'Hals5': .8}, f=.80), pt((0, 1.790, 1.345), .086, 'Kopf', f=.94)], k=.08, strich=-1, hang=.35, fein=16))
    K.vorn = len(K.teile); kopf_(d)
    # Vorderbein: kräftiger Unterarm, breites Knie mit Schwiele, dünne Röhre
    d(Ei((.150, 1.450, .440), (.060, .260, .130), {'SchulterL': .7, 'Brust': .3}, k=.11, nick=-22, l=.010, strich=(0, -1, -.3)), 1)
    d(Rohr([pt((.146, 1.240, .560), .118, {'SchulterL': .4, 'OberarmL': .6}, f=.66), pt((.160, 1.110, .470), .108, 'OberarmL', f=.70), pt((.162, 1.010, .438), .084, {'OberarmL': .4, 'UnterarmL': .6}, f=.80), pt((.158, .870, .448), .0660, 'UnterarmL', .006, .86), pt((.153, .730, .458), .0520, 'UnterarmL', .006, .92), pt((.150, .640, .468), .0565, {'UnterarmL': .7, 'MittelhandL': .3}, .005, 1.), pt((.150, .560, .470), .0550, {'UnterarmL': .3, 'MittelhandL': .7}, .005, 1.), pt((.150, .485, .458), .0400, 'MittelhandL', .005, 1.), pt((.150, .340, .452), .0335, 'MittelhandL', .005, 1.05), pt((.150, .220, .455), .0385, {'MittelhandL': .8, 'ZehenVL': .2}, .005, 1.06), pt((.150, .150, .470), .0420, 'ZehenVL', .005, 1.12), pt((.150, .090, .500), .0480, 'ZehenVL', .005, 1.25)], k=.035, strich=1, hang=.8, fein=5), 1)
    d(Ei((.170, 1.045, .350), (.034, .040, .036), {'OberarmL': .4, 'UnterarmL': .6}, k=.04, l=.002, art='nagel'), 1)        # Ellbogenschwiele
    sohle(d, .150, .535, 'ZehenVL', 1.)
    # Hinterbein: schmale hohe Keule, frei stehendes Knie, scharfes Sprunggelenk
    d(Ei((.140, 1.360, -.520), (.088, .270, .185), {'OberschenkelL': .7, 'Becken': .3}, k=.11, nick=10, l=.008, strich=(0, -1, -.2)), 1)
    d(Rohr([pt((.146, 1.330, -.500), .172, 'OberschenkelL', f=.58), pt((.176, 1.160, -.455), .150, 'OberschenkelL', f=.54), pt((.182, 1.035, -.462), .110, {'OberschenkelL': .3, 'UnterschenkelL': .7}, f=.62), pt((.176, .910, -.540), .0750, 'UnterschenkelL', f=.72), pt((.169, .790, -.628), .0520, 'UnterschenkelL', .006, .80), pt((.164, .690, -.700), .0520, {'UnterschenkelL': .5, 'MittelfussL': .5}, .005, .84), pt((.162, .610, -.706), .0450, 'MittelfussL', .005, .90), pt((.160, .470, -.686), .0360, 'MittelfussL', .005, 1.), pt((.160, .320, -.660), .0325, 'MittelfussL', .005, 1.04), pt((.160, .215, -.638), .0385, {'MittelfussL': .8, 'ZehenHL': .2}, .005, 1.06), pt((.160, .145, -.616), .0410, 'ZehenHL', .005, 1.10), pt((.160, .088, -.584), .0460, 'ZehenHL', .005, 1.22)], k=.035, strich=1, hang=.8, fein=5), 1)
    d(Rohr([pt((.176, .990, -.620), .0220, 'UnterschenkelL', f=.7), pt((.169, .850, -.708), .0205, 'UnterschenkelL', f=.8), pt((.164, .735, -.758), .0275, {'UnterschenkelL': .3, 'MittelfussL': .7}, f=.8), pt((.162, .650, -.744), .0250, 'MittelfussL', f=.8)], k=.035, hang=.8), 1)   # Achillessehne und Ferse
    d(Ei((.196, 1.030, -.372), (.026, .044, .030), {'OberschenkelL': .4, 'UnterschenkelL': .6}, k=.04, l=.002, art='nagel'), 1)   # Knieschwiele
    sohle(d, .160, -.548, 'ZehenHL', .92)
    d(Rohr([pt((0, 1.540, -.600), .050, 'Becken'), pt((0, 1.490, -.705), .037, {'Becken': .3, 'Schwanz1': .7}), pt((0, 1.370, -.765), .0290, 'Schwanz1'), pt((0, 1.220, -.785), .0235, {'Schwanz1': .3, 'Schwanz2': .7}), pt((0, 1.080, -.792), .0195, 'Schwanz2'), pt((0, .950, -.788), .0170, 'Schwanz3', .012), pt((0, .850, -.784), .0170, 'Schwanz3', .016), pt((0, .770, -.780), .0060, 'Schwanz3', .016)], k=.030, strich=1, hang=.5)); K.schwanz = K.teile[-1]
    return K
def sohle(d, x, z, b, g):
    """breite weiche Sohle, vorn zwischen den Zehen eingekerbt, darauf zwei kleine Nägel"""
    d(Ei((x, .040 * g, z - .022 * g), (.080 * g, .040 * g, .086 * g), {b: 1}, k=.035 * g, l=.004, strich=(0, -.4, 1)), 1)
    for s in (-1, 1):
        d(Ei((x + s * .036 * g, .037 * g, z + .036 * g), (.046 * g, .037 * g, .066 * g), {b: 1}, k=.018 * g, l=.004, strich=(0, -.4, 1), gier=s * 7), 1)
        d(Ei((x + s * .040 * g, .038 * g, z + .094 * g), (.0185 * g, .0165 * g, .0170 * g), {b: 1}, k=.006 * g, l=0, art='nagel', nick=28), 1)
    d(Rohr([pt((x, .085 * g, z + .030 * g), .0030 * g, None), pt((x, .055 * g, z + .085 * g), .0065 * g, None), pt((x, .020 * g, z + .112 * g), .0080 * g, None)], k=.010 * g, minus=True), 1)   # Kerbe zwischen den Zehen
def kopf_(d):
    zur = tuple(float(v) for v in -KA); e = lambda q, r, b='Kopf', k=.03, l=.006, **o: Ei(kr(*q), r, b if isinstance(b, dict) else {b: 1.}, k=k, nick=KW + o.pop('nick', 0), l=l, strich=o.pop('strich', zur), **o)
    t = lambda pkt, b, **o: Rohr([pt(kr(*q[:3]), q[3], q[5] if len(q) > 5 else b, .006, q[4]) for q in pkt], strich=-1, fein=6, **o)
    d(e((0, .012, .004), (.074, .080, .080), k=.04)); d(e((0, -.030, .042), (.050, .046, .044), k=.04, l=.016))   # Schädel, wolliger Hinterkopf
    d(t([(0, -.010, .020, .0700, .98), (0, .055, .034, .0730, 1.02), (0, .120, .032, .0710, 1.04), (0, .185, .012, .0620, .98), (0, .255, -.008, .0525, .92), (0, .320, -.018, .0480, .98), (0, .375, -.026, .0460, 1.10), (0, .415, -.034, .0400, 1.22), (0, .438, -.041, .0280, 1.34)], 'Kopf', k=.03, hang=.05))   # gewölbte Stirn, Sattel, breites Maul
    d(t([(0, -.010, -.062, .0480, .98, {'Kopf': .6, 'Kiefer': .4}), (0, .055, -.088, .0500, .86, {'Kopf': .3, 'Kiefer': .7}), (0, .125, -.090, .0430, .84), (0, .200, -.086, .0355, .88), (0, .275, -.082, .0310, .98), (0, .340, -.082, .0290, 1.16), (0, .385, -.083, .0265, 1.32), (0, .412, -.084, .0180, 1.40)], 'Kiefer', k=.03, hang=.25))
    d(e((.046, .075, -.058), (.028, .066, .078), {'Kopf': .7, 'Kiefer': .3}, k=.045), 1); d(e((.036, .220, -.040), (.020, .050, .050), k=.045), 1)   # Kaumuskel, Wange
    d(e((.053, .138, .064), (.025, .036, .024), k=.040), 1)                                          # starker Augenbogen
    d(Ei(tuple(float(v) for v in vek(*AUGE['p']) - vek(.0022, 0, 0)), (.0262, .0250, .0282), {'Kopf': 1}, k=.026, l=.003, art='lid', nick=KW, strich=zur), 1)
    d(e((.0215, .418, -.052), (.0255, .0330, .0340), k=.018, l=.003, art='lippe'), 1)               # gespaltene Oberlippe, hängt etwas über
    d(e((0, .402, -.094), (.0400, .0290, .0230), 'Kiefer', k=.018, l=.004, art='lippe'))            # Unterlippe
    d(e((.0270, .392, -.012), (.0170, .0320, .0170), k=.020, l=.003), 1)                             # Nasenflügel
    d(Rohr([pt(kr(.0150, .4400, -.0260), .0020, None), pt(kr(.0250, .4300, -.0130), .0042, None), pt(kr(.0360, .4080, -.0010), .0046, None), pt(kr(.0420, .3820, .0030), .0020, None)], k=.006, minus=True, art='loch'), 1)
    d(Rohr([pt(kr(0, .4500, -.0420), .0022, None), pt(kr(0, .4530, -.0600), .0030, None), pt(kr(0, .4420, -.0800), .0034, None)], k=.004, minus=True, art='spalt'))
    d(Rohr([pt(kr(0, .4460, -.0800), .0028, None), pt(kr(.0220, .4400, -.0830), .0034, None), pt(kr(.0420, .4120, -.0800), .0034, None), pt(kr(.0500, .3640, -.0700), .0030, None), pt(kr(.0480, .3060, -.0620), .0024, None), pt(kr(.0460, .2620, -.0560), .0012, None)], k=.004, minus=True, art='spalt'), 1)
    # kleine runde Ohren weit hinten, Öffnung nach vorn außen
    d(Rohr([pt((.058, 1.884, 1.345), .0230, 'Kopf', .010, .85), pt((.076, 1.908, 1.338), .0310, 'OhrL', .010, .56), pt((.094, 1.931, 1.330), .0360, {'OhrL': .5, 'OhrL2': .5}, .010, .40), pt((.109, 1.950, 1.323), .0320, 'OhrL2', .010, .38), pt((.119, 1.963, 1.318), .0190, 'OhrL2', .010, .5)], k=.018, quer=(.42, -.06, .90), art='ohr', hang=.1), 1)
    d(Rohr([pt((.080, 1.905, 1.352), .0120, None, 0, .6), pt((.098, 1.928, 1.346), .0250, None, 0, .46), pt((.111, 1.945, 1.339), .0215, None, 0, .44), pt((.119, 1.956, 1.333), .0100, None, 0, .5)], k=.007, minus=True, quer=(.42, -.06, .90), art='innen'), 1)
GANG = dict( # Passgang: beide Beine einer Seite fast zusammen, im Schritt wie im Trab
    gaenge=dict(
        Schritt=dict(ab=0, v=1.25, takt=.70, stand=.66, senk=.30, versatz=[0, .16, .5, .66], hub=[.095, .070], beuge=[44, 14], rumpf=dict(hub=.012, nick=.9, roll=2.4, gier=1.6, ruecken=.3, mal=2, phase=.06), hals=5.5),
        Trab=dict(ab=2.6, v=4.2, takt=1.10, stand=.42, versatz=[0, .06, .5, .56], hub=[.19, .14], beuge=[62, 28], rumpf=dict(hub=.040, nick=1., roll=2.6, gier=1.2, ruecken=.4, mal=2, phase=.1), hals=3.4),
        Galopp=dict(ab=6.5, v=9.5, takt=1.55, stand=.26, versatz=[0, .46, .12, .6], hub=[.28, .22], beuge=[80, 42], rumpf=dict(hub=.055, nick=3., roll=1.2, gier=.8, ruecken=3, mal=1, phase=.35), hals=6)),
    vmax=16, taktMax=2., weite=.92, maul=list(kr(0, .452, -.075)), spitze=dict(vorn=[.150, 0, .560], hinten=[.160, 0, -.525]),
    hals=dict(Grasen=dict(winkel=[34, 38, 40, 34, 14, -46], maul=.02, brust=9, tief=.08, kauen=True), Schnuppern=dict(winkel=[14, 18, 20, 14, 2, -24], maul=.70, brust=2), senken=dict(winkel=[16, 14, 10, 4, 0, -20]), umsehen=95),
    posen=dict(Liegen=dict(tief=[.900, .880], vorn=[6, 14, -76, 88, 92], hinten=[0, -24, 34, -82, -78], spreiz=[4, 7], hals=[-4, -3, 0, 0, 2, 3], dauer=4.2)))
KN, K, MASSE = knochen(), koerper(), dict(schulter=1.84, kopf=1.98, hoehe=2.12, laenge=2.75, breite=.66, hoeheGesenkt=2.10)
if 'form' in arg: sys.exit(0)

# ---------- Wo es fein sein muss, Bildteile ----------
def augweite(p): return np.linalg.norm(np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']), axis=1)
OHREN = [t for t in K.teile if t.art == 'ohr']; amohr = lambda p: (np.abs(p[:, 0]) > .066) & (p[:, 1] > 1.895) & (np.min([t.dist(p) for t in OHREN], 0) < .006)
amschwanz = lambda p, nah: (K.schwanz.dist(p) < nah) & (p[:, 2] < -.70); amkopf = lambda p: (lambda x, a, h: glatt(-.06, .02, a) * glatt(-.185, -.145, h))(*kopfraum(p))
def kopf(p):
    x, a, h = kopfraum(p); ak = amkopf(p); k = .70 * ak; k = np.maximum(k, glatt(2.75, 1.78, augweite(p) / AUGE['r'])); k = np.maximum(k, .88 * glatt(MAUL - .04, MAUL, a) * ak); k = np.maximum(k, .66 * amohr(p)); k = np.maximum(k, .74 * glatt(.20, .12, p[:, 1])); k = np.maximum(k, .32 * glatt(.95, .83, p[:, 1]) * (np.abs(p[:, 0]) > .07)); return np.maximum(np.maximum(k, .30), .34 * amschwanz(p, .02)).astype(F32)
def grob(p): return np.maximum(np.maximum(.55 * kopf(p), .75 * glatt(2.45, 1.55, augweite(p) / AUGE['r'])), .85 * amschwanz(p, .03)).astype(F32)
def stueck(c, n):
    s = (c[:, 0] < 0).astype(int); ax, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]; x, a, h = kopfraum(c); sn = n[:, 0] * np.where(c[:, 0] < 0, -1, 1); vorn = z > 0
    o = 2 + s; o = np.where(z + (y - 1.40) * .45 > .72, 6 + s, o); o = np.where((a > -.030) & (h > -.155), 8 + s, o); o = np.where(amohr(c), 10 + s + 2 * ((n @ norm(vek(0, -.1, .95))) > .10), o)
    bein = (y < np.where(vorn, 1.06, 1.05)) & (ax > .070) & (np.abs(z - np.where(vorn, .455, -.585)) < .24); o = np.where(bein, 14 + s + 2 * (sn > 0) + 4 * vorn, o); o = np.where(amschwanz(c, .012), 4 + s, o)
    o = np.where(augweite(c) < 2. * AUGE['r'], 50 + s, o); o = np.where((a > MAUL) & (h > -.155), 52, o); zeh = y < .115; o = np.where(zeh, 22 + s + 2 * (ax > np.where(vorn, .150, .160)) + 4 * vorn, o); return np.where(zeh & (n[:, 1] < -.6), 40 + s + 2 * vorn, o)
def uvfein(c): x, a, h = kopfraum(c); return np.where(augweite(c) < 2. * AUGE['r'], 1.6, np.where((a > MAUL) & (h > -.155), 1.5, 1)).astype(F32)
namen = [k[0] for k in KN]; NETZ = marke(SELBST.split('# ---------- Ab hier ' + 'nur Farbe')[0], BIB, ART); LAGER = f'{ZIEL}/netz.pkl'; ALT = None
if os.path.exists(LAGER):
    with open(LAGER, 'rb') as f_: ALT = pickle.load(f_) if pickle.load(f_) == NETZ else None
    if ALT: sag('Netz aus dem Zwischenlager')
N = ALT[0] if ALT else stufen(K, KN, LAENGE, ziele=(17000, 4600, 1700), h=.0095 if SCHNELL else .0066, fell=None, kahl=None, kopf=kopf, faktor=1.5, uvkopf=2.6, ohne=('spalt', 'loch'), stueck=stueck, uvfein=uvfein, grob=grob, gerade=lambda p: (p[:, 1] < .80) | (kopfraum(p)[1] > MAUL - .03)); spiegelauge = dict(AUGE, p=(-AUGE['p'][0], *AUGE['p'][1:]), blick=(-AUGE['blick'][0], *AUGE['blick'][1:])); FELD = augen(N, [dict(AUGE, haut=K.feld), dict(spiegelauge, haut=K.feld)], namen, hoechstens=.09)

# ---------- Bilder ----------
STRICH = None
def haar(p, freq, seed, okt, strecke):
    global STRICH
    if STRICH is None: STRICH = Strichfeld(p, stueckweise(lambda x: K.eigen(x)[1], p))
    return STRICH.fbm(p, freq, seed, okt, strecke)
LOCH = [t for t in K.teile if t.minus and t.art == 'loch']
def lochweite(p):
    d = np.full(len(p), .05, F32); x, a, h = kopfraum(p); i = np.nonzero((x < .09) & (a > MAUL - .04) & (h > -.12))[0]
    if len(i): d[i] = np.min([t.dist(p[i]) for t in LOCH], 0)
    return d
def wollig(p): return np.clip(glatt(1.66, 1.82, p[:, 1]) * glatt(.62, .42, p[:, 2]) * glatt(-.62, -.45, p[:, 2]) + .8 * glatt(.30, .42, p[:, 2]) * glatt(.66, .54, p[:, 2]) * glatt(1.38, 1.52, p[:, 1]), 0, 1)   # Höcker und Schulter tragen krauses Haar
def relief(p, n, l, arten):
    T = lambda k: arten.get(k, np.zeros(len(p), F32)); nackt = np.clip(T('nagel') + T('auge'), 0, 1); wo = wollig(p); x, a, h = kopfraum(p); hals = glatt(.60, .78, p[:, 2]) * glatt(1.24, 1.12, p[:, 2]) * (1 - amkopf(p))
    r = ((haar(p, 130, 21, 3, .80) - .5) * .0015 + (haar(p, 320, 41, 2, .80) - .5) * .0007) * (1 - nackt) * (1 - .5 * wo); r += wo * ((fbm(p, 62, 23, 3) - .5) * .0052 + (haar(p, 150, 24, 2, .55) - .5) * .0026)
    r += hals * .0030 * (np.exp(-((rauschen(np.stack([p[:, 0] * 2, p[:, 1] * 5 + p[:, 2] * 3, p[:, 2] * 15 - p[:, 1] * 8], 1), 1., 12) - .5) / .10) ** 2) - .3) * glatt(1.45, 1.28, p[:, 1])
    r += T('nagel') * (fbm(p, 60, 7, 3) - .5) * .0024; r -= amkopf(p) * .0015 * np.exp(-((rauschen(np.stack([x * 6, a * 26, h * 30], 1), 1., 31) - .5) / .09) ** 2) * glatt(.070, .035, augweite(p)) * (1 - T('auge'))
    return (r + .0014 * np.exp(-((lochweite(p) - .0040) / .0026) ** 2)).astype(F32)
GR = 512 if SCHNELL else 1024
if ALT: STRICH = ALT[2]
m = ALT[1] if ALT else karte(K, N['nah']['p'], N['nah']['n'], N['nah']['uv'], N['nah']['tri'], GR, relief, fest=N['nah']['fest'], band=N['nah']['band'], lid=N['nah']['lid'], treu=lambda p: np.where(amkopf(p) < .5, .55, -1).astype(F32))
if not ALT:
    with open(LAGER + '.neu', 'wb') as f_: pickle.dump(NETZ, f_); pickle.dump((N, m, STRICH), f_, protocol=4)
    os.replace(LAGER + '.neu', LAGER); sag('Netz im Zwischenlager')
# ---------- Ab hier nur Farbe ----------
p, l, ar = m['p'], m['l'], m['arten']; null = np.zeros(len(p), F32); T = lambda k: ar.get(k, null); X, KAa, KHh = kopfraum(p); AK = amkopf(p); LW = lochweite(p); WO = wollig(p)
speichern(f'{ZIEL}/{ART}-normal.webp', bild(m, m['nm']), 90)
rauh = .86 - .78 * glatt(.5, .8, T('auge')) - .16 * T('nagel') - .20 * T('lippe') - .12 * glatt(.007, .002, LW); xx_ = np.nonzero(m['voll'])[1]; yy_ = np.nonzero(m['voll'])[0]; rauh[((xx_ + .5) / GR > FELD[0] + FELD[2] * .965) & ((xx_ + .5) / GR < FELD[0] + FELD[2] * 1.02) & (np.abs((yy_ + .5) / GR - FELD[1] - FELD[2] * .5) < FELD[2] * .55)] = .85; speichern(f'{ZIEL}/{ART}-orm.webp', bild(m, np.stack([m['ao'], np.clip(rauh, .05, 1), null], 1)), 88)
def hex3(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32)
def mal(f, g, c): g = np.clip(g, 0, 1); return f * (1 - g[:, None]) + (hex3(c) if isinstance(c, str) else c) * g[:, None]
def fell(grund, spitze, hoecker, unten, gesicht, maul, dunkel, quaste, ohr='#c3a78c', schwiele='#5d4c40', wimper='#1a120d', rand='#1c130f', seed=1):
    """hoecker: dunkleres krauses Haar auf Höcker, Schulter und Nacken; unten: Bauch und Beine heller; dunkel: Haarsaum an der Kehle"""
    gr = fbm(p, 1.8, 100 + seed, 3); zw = haar(p, 44, 115 + seed, 3, .90); fe = haar(p, 200, 130 + seed, 3, .82); w = fbm(p, 3.4, 7 + seed, 3) - .5; y, z = p[:, 1], p[:, 2]; hoch = m['n'][:, 1]
    f = hex3(grund) + (hex3(spitze) - hex3(grund)) * np.clip(gr * .75 + (zw - .5) * .45 + (fe - .5) * .45 + .12, 0, 1)[:, None]
    f = mal(f, np.clip(WO * (.55 + .7 * fbm(p, 24, 31 + seed, 3)), 0, .9), hoecker); f = mal(f, glatt(1.80, 2.05, y + w * .1) * (z < .5) * .55, dunkel)
    f = mal(f, np.maximum(glatt(1.30, .86, y + w * .30) * .85, glatt(.05, -.55, hoch) * (y > .9) * (y < 1.5) * (z < .9) * .75), unten)
    f = mal(f, glatt(-.10, -.55, hoch * .6 + m['n'][:, 2] * -.8) * glatt(.86, .98, z) * (1 - AK) * .55, dunkel)
    f = mal(f, AK * .85, gesicht); f = mal(f, glatt(.29, .39, KAa + w * .05 + (fe - .5) * .02) * AK * .85, maul); f = mal(f, glatt(.056, .028, augweite(p) + (fe - .5) * .02) * .45 * AK, dunkel)
    f = f * (.92 + .16 * fe + .10 * (zw - .5))[:, None]; f = mal(f, WO * glatt(.55, .30, fbm(p, 62, 23, 3)) * .45, hex3(hoecker) * .55)
    f = mal(f, T('innen') * (.74 + .26 * glatt(.3, .7, haar(p, 260, 160 + seed, 2, .9))), ohr); f = mal(f, T('spalt') * .85, '#2a1c17'); f = mal(f, glatt(.0052, .0012, LW) * .70, '#3b2a22'); f = mal(f, glatt(.0008, -.0024, LW) * .92, '#140c0a')
    f = mal(f, glatt(1.40 * AUGE['r'], 1.02 * AUGE['r'], augweite(p)) * .30 * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + (fbm(p, 210, 15, 2) - .5) * .4) * (1 - T('auge')) * .92, rand)
    f = mal(f, T('nagel') * .92, hex3(schwiele) * (.72 + .55 * fbm(p, 34, 6, 3))[:, None]); f = mal(f, glatt(1.02, .86, y) * (K.schwanz.dist(p) < .02) * (z < -.72), quaste)
    knie = glatt(.062, .030, np.linalg.norm((np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(.150, .600, .522)) * vek(1, .55, 1), axis=1)); f = mal(f, knie * .60, schwiele)
    staub = glatt(.40, .03, y) * np.clip(fbm(p, 16, 77 + seed, 3) * 1.6 - .42, 0, 1) * .45; f = mal(f, staub, '#b49a78')
    return np.clip(augenbild(m, f * (.62 + .38 * m['ao'])[:, None], FELD, iris=('#120a06', '#2f1c0f'), wimper=wimper, rand=None), 0, 1)
FARBEN = dict(
    sand=('Sandfarben', dict(grund='#a9855c', spitze='#cfae84', hoecker='#94683f', unten='#d3b891', gesicht='#b89a75', maul='#cbb698', dunkel='#6f4a2c', quaste='#4a3122'), 1.6, []),
    fuchs=('Rotbraun', dict(grund='#8c5a31', spitze='#b98550', hoecker='#70411f', unten='#b98d5e', gesicht='#8f6741', maul='#a88a69', dunkel='#4b2c18', quaste='#2f1d13', seed=2), 1.2, []),
    creme=('Hellbeige', dict(grund='#cbb491', spitze='#e9d9bd', hoecker='#bb9c73', unten='#e6d8bf', gesicht='#d8c6a8', maul='#cdbda3', dunkel='#94744f', quaste='#7a5d42', ohr='#d9bfa6', seed=3), .9, []),
    dunkel=('Dunkelbraun', dict(grund='#4d3626', spitze='#75563d', hoecker='#38241a', unten='#7d6048', gesicht='#4f392a', maul='#6d574a', dunkel='#241712', quaste='#1a110d', ohr='#7d6250', seed=4), .5, []))
var = []
for i, (k, (name, w, h, z)) in enumerate(FARBEN.items()):
    if SCHNELL and k not in ('sand', 'fuchs'): continue
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haar' + 'karten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll): speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, fell(**w)), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', haeufig=h, zubehoer=z)); sag('Farbe', k)
straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=1.3, dichte=[70, 62, 46, 40], buendel=[(.24, .72), (.14, .56), (.0, .32), (.0, .25)], lang0=.45, locke=1.7, fein=[.6, .6, .6, .42])

# ---------- Haarkarten: Höckerschopf, Nacken, Kehlbart, Schulter, Quaste, Ohrsaum ----------
nah = N['nah']; W_ = (nah['j'], nah['w']); zuf = lambda r, p, a: (r.random((len(p), 3)).astype(F32) - .5) * a; art_ = lambda ar, k, p: ar.get(k, np.zeros(len(p), F32))
hr = lambda wo, richt, lang, br, n_, se, st=.30, ab=3, sp=(0, 3), auf=.004: haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], wo, richt, lang, br, n_, se, st, ab, spalte=sp, auf=auf)
schopf = hr(lambda p, n, ar: glatt(1.90, 2.02, p[:, 1]) * (np.abs(p[:, 2]) < .26), lambda p, n, r: n * .55 + vek(0, .55, -.60) + zuf(r, p, .9), lambda p, r: .050 + .055 * r.random(len(p)), .032, 200, 5)
decken = hr(lambda p, n, ar: glatt(1.70, 1.80, p[:, 1]) * glatt(2.00, 1.92, p[:, 1]) * (p[:, 2] < .56) * (p[:, 2] > -.42), lambda p, n, r: n * .30 + vek(0, -.55, -.60) + zuf(r, p, .8), lambda p, r: .035 + .035 * r.random(len(p)), .030, 260, 6)
nacken = hr(lambda p, n, ar: glatt(.034, .014, np.abs(p[:, 0])) * (n[:, 2] < .1) * (n[:, 1] > -.1) * (p[:, 2] > .74) * (p[:, 1] > 1.44) * (kopfraum(p)[1] < .03), lambda p, n, r: n * .55 + vek(0, -.35, -.35) + zuf(r, p, .8), lambda p, r: .035 + .040 * r.random(len(p)), .024, 130, 7)
bart = hr(lambda p, n, ar: glatt(.050, .020, np.abs(p[:, 0])) * (n[:, 1] < .25) * (n[:, 2] > .05) * (p[:, 2] > .98) * (p[:, 1] < 1.70) * (kopfraum(p)[2] < -.12), lambda p, n, r: n * .40 + vek(0, -1, -.10) + zuf(r, p, .5), lambda p, r: .050 + .060 * r.random(len(p)), .026, 150, 8)
quast = hr(lambda p, n, ar: (K.schwanz.dist(p) < .01) * (p[:, 2] < -.74) * glatt(1.06, .92, p[:, 1]), lambda p, n, r: n * .45 + vek(0, -1, 0) + zuf(r, p, .4), lambda p, r: .14 + .13 * r.random(len(p)), .032, 110, 9, ab=4)
saum = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: glatt(.02, .10, art_(ar, 'innen', p)) * glatt(.75, .35, art_(ar, 'innen', p)) * amohr(p), lambda p, n, r: n * .45 + np.stack([np.sign(p[:, 0]) * .45, np.full(len(p), .50, F32), np.full(len(p), .35, F32)], 1) + zuf(r, p, .7), lambda p, r: .016 + .018 * r.random(len(p)) ** 1.4, .010, 130, 11, .18, 2, spalte=(3, 4))
N['locken'] = zusammen(schopf, decken, nacken, bart, quast, saum)

# ---------- Zubehör: Satteldecke mit Rauten und Troddeln, Wollhalfter ----------
lin = lambda h: tuple(float(x) ** 2.2 for x in hex3(h)); GARN = {k: lin(v) for k, v in dict(r='#a8301f', o='#c8641f', g='#d8a13a', d='#3a1518', w='#e2d3b4', b='#28465e').items()}
def ring(c, rx, ry, nick, n=16): a = np.linspace(0, 2 * math.pi, n, endpoint=False); s, co = math.sin(math.radians(nick)), math.cos(math.radians(nick)); return [(c[0] + rx * math.cos(t), c[1] + ry * math.sin(t) * co, c[2] + ry * math.sin(t) * s) for t in a]
def decke(nz=30, nt=44, vorn=.40, hinten=-.36, tief=1.20, ab=.016):
    """Tuch über dem Höcker: Strahlen von der Körpermitte nach außen auf die Haut gezogen, je Feld eine Farbe, unten Fransen"""
    Z = np.linspace(hinten, vorn, nz + 1); V = np.zeros((nz + 1, nt + 1, 3), F32)
    for i, z in enumerate(Z): # Winkel so wählen, dass der Rand auf beiden Seiten gleich tief hängt
        w = np.linspace(-1, 1, 161) * math.radians(118); o = np.stack([np.sin(w), np.cos(w), np.zeros(161)], 1).astype(F32); t = np.full(161, .95, F32); mitte = vek(0, 1.42, z)
        for _ in range(60): t = np.maximum(t - np.clip(K.feld(mitte + o * t[:, None]) - ab, -.05, .05) * .8, .05)
        q = mitte + o * t[:, None]; j = np.nonzero(q[:, 1] > tief)[0]; q = q[j[0]:j[-1] + 1]; weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); u = np.linspace(0, weg[-1], nt + 1); V[i] = np.stack([np.interp(u, weg, q[:, a]) for a in range(3)], 1)
    for _ in range(6): V[1:-1] = V[1:-1] * .5 + (V[2:] + V[:-2]) * .25   # Tuch hängt glatt über Mulden, liegt aber nie im Fell
    F = V.reshape(-1, 3); F = F + K.gradient(F) * np.maximum(ab - K.feld(F), 0)[:, None]; V = F.reshape(V.shape); P_, Nn, C, I = [], [], [], []
    def farbe(i, j):
        r = min(i, nz - 1 - i, j, nt - 1 - j)
        if r == 0: return 'd', 'd', '/'
        if r == 1: return ('g', 'o', '/') if (i + j) % 2 else ('o', 'g', '\\')
        if r == 2: return 'd', 'd', '/'
        a, b = (i - 3) % 6, (j - 3) % 6; m_ = abs(a - 2.5) + abs(b - 2.5); q = '/' if (a < 3) != (b < 3) else '\\'
        return ('w', 'w', q) if m_ < 1.5 else ('b', 'b', q) if m_ < 2.5 else ('o', 'r', q) if m_ < 3.5 else ('r', 'r', q)
    for i in range(nz):
        for j in range(nt):
            c1, c2, q = farbe(i, j); e = [V[i, j], V[i, j + 1], V[i + 1, j], V[i + 1, j + 1]]
            for t_, c in ((((0, 1, 2), c1), ((1, 3, 2), c2)) if q == '/' else (((0, 1, 3), c1), ((0, 3, 2), c2))): I.append((len(P_), len(P_) + 1, len(P_) + 2)); P_ += [e[x] for x in t_]; C += [(*GARN[c], 0)] * 3
    P_ = np.array(P_, F32); Nn = K.gradient(P_); r = np.random.default_rng(4); T_, TN, TC, TI = [], [], [], []
    for kante in (0, nt): # Troddeln am unteren Rand
        for i in range(nz * 2):
            f = i / 2; a = V[int(f), kante] * (1 - f % 1) + V[min(int(f) + 1, nz), kante] * (f % 1); o = np.array([np.sign(a[0]) * .012, 0, 0], F32); la = .085 + .030 * r.random(); c = GARN[('r', 'g', 'o', 'd')[i % 4]]; b = len(T_)
            for h_, w_ in ((.006, .008), (-la * .4, .010), (-la, .006)): T_ += [a + o + vek(0, h_, -w_), a + o + vek(0, h_, w_)]; TN += [vek(np.sign(a[0]), .1, 0)] * 2; TC += [(*[x * (.7 if h_ > 0 else 1.) for x in c], 0)] * 2
            TI += [(b, b + 1, b + 2), (b + 1, b + 3, b + 2), (b + 2, b + 3, b + 4), (b + 3, b + 5, b + 4)]
    n0 = len(P_); V_ = np.concatenate([P_, np.array(T_, F32)]); N_ = np.concatenate([Nn, np.array(TN, F32)]); I_ = np.array(I + [tuple(x + n0 for x in t) for t in TI], int); C_ = np.concatenate([np.array(C, F32), np.array(TC, F32)])
    fn = np.cross(V_[I_[:, 1]] - V_[I_[:, 0]], V_[I_[:, 2]] - V_[I_[:, 0]]); dreh = (fn * N_[I_[:, 0]]).sum(1) < 0; I_[dreh] = I_[dreh][:, ::-1]; ix, w = gewichte(K, V_, namen); return dict(p=V_, n=N_, uv=np.zeros((len(V_), 2), F32), tri=I_, j=ix, w=w, c=C_)
N['zub_decke'] = decke()
gurt = lambda weg, zu, breite=.026, farbe=GARN['r'], **k: riemen(K, weg, breite, farbe, namen, zu=zu, fein=3, abstand=.007, dick=.005, band=0, flach=.3, straff=10, **k)
NR = ring(kr(0, .262, -.052), .075, .105, KW + 2, 14); GR_ = [kr(.062, .030, -.070), kr(.082, .004, -.010), kr(.066, -.020, .050), kr(0, -.030, .098), kr(-.066, -.020, .050), kr(-.082, .004, -.010), kr(-.062, .030, -.070), kr(0, .050, -.150)]
N['zub_halfter'] = zusammen(gurt(NR, True), gurt(GR_, True), *[gurt([kr(.056 * s, .255, -.045), kr(.064 * s, .170, -.052), kr(.074 * s, .085, -.050), kr(.078 * s, .016, -.040)], False, farbe=GARN['g']) for s in (1, -1)])

GANG['ketten'] = [dict(knochen=['Schwanz1', 'Schwanz2', 'Schwanz3'], schwing=dict(winkel=[2, 6, 0], takt=.18, welle=.7), weich=.6, zucken=dict(winkel=[8, 36, 0], alle=6, dauer=.9), bei=dict(Galopp=[[26, 0, 0], [16, 0, 0], [6, 0, 0]]))] + [
    dict(knochen=['Ohr' + e, 'Ohr' + e + '2'], schwing=dict(winkel=[2, 4 * s, 3 * s], takt=.12, welle=.3), zucken=dict(winkel=[10, 22 * s, 10 * s], alle=4, dauer=.32), bei=dict(Galopp=[[-20, 0, 0], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))]
GANG['musse'] = dict(Stehen=5, Umsehen=3, Grasen=3, Schnuppern=1); QU = ['Eigene Modellierung (scripts/blender/tiere_dromedar.py), keine fremden Dateien; Maße nach gemeinfreien Fotos (iNaturalist, CC0)']
glb(f'{ZIEL}/{ART}.glb', N, KN)
plan = dict(art=ART, name='Dromedar', glb=f'{ART}.glb', masse=MASSE, stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, rauh=.92, gang=GANG, gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, zubehoer=dict(decke='Satteldecke', halfter='Halfter'), quellen=QU)
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
for f in sorted(os.listdir(ZIEL), key=lambda f: f.endswith('.json')):
    if f.endswith(('.webp', '.glb', '.json')): shutil.copyfile(f'{ZIEL}/{f}', f'{FERTIG}/{f}')
sag('fertig')
