# Pferd und Esel: blender -b --factory-startup -P scripts/blender/tiere_pferd.py -- <pferd|esel> [schnell]
# Nach gemeinfreien Fotos (iNaturalist, CC0): robustes Pferd von 1,48 m, langer gerader Kopf mit runden Ganaschen und großen Nüstern, seitlich flacher tiefer Hals mit fallender Mähne,
# Widerrist, runde Kruppe, trockene Beine auf einem Huf, langer Schweif. Der Esel hat denselben Bauplan in klein: größerer Kopf, sehr lange Ohren, gerader Hals mit kurzer Stehmähne,
# weißes Maul, helle Augenringe, heller Bauch, Aalstrich mit Schulterkreuz, Schwanz nur unten mit Quaste
import os, sys, json, math, hashlib, pickle, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tiere_lib import *
import tiere_bein
# Große Teile gehen hier bis 15 cm weit weich ineinander über. Jedes Teil muss so weit auch mitgerechnet werden, sonst springt das Feld an seinem Kasten und die Haut reißt auf
_feld = Koerper.feld; Koerper.feld = lambda s, p, nah=.16: _feld(s, p, nah if nah is None else max(nah, .16))

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['pferd']; ART = arg[0]; SCHNELL = 'schnell' in arg; ESEL = ART == 'esel'
FERTIG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/models/tiere')); os.makedirs(FERTIG, exist_ok=True); leeren()
ZIEL = os.path.join(tempfile.gettempdir(), 'rampe-tiere', ART + ('-schnell' if SCHNELL else '')); os.makedirs(ZIEL, exist_ok=True)
SELBST, BIB = (open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf8').read() for f in ('tiere_pferd.py', 'tiere_lib.py')); marke = lambda *t: hashlib.md5('|'.join(t).encode()).hexdigest()
BIB += open(tiere_bein.__file__, encoding='utf8').read()
G = .77 if ESEL else 1.; GK = .90 if ESEL else 1.; LAENGE = .03; w0 = .013 if ESEL else .008   # Größe des Körpers und des Kopfs gegenüber dem Pferd, Felllänge
def pt(p, r, b, l=.008, f=1.): return dict(p=p, r=r, b=b if b is None or isinstance(b, dict) else {b: 1.}, l=l, f=f)
def pb(p, r, b, l=None, f=1.): return pt(tuple(v * G for v in p), r * G, b, w0 if l is None else l, f)
def eb(p, r, b=None, k=.03, **o): return Ei(tuple(v * G for v in p), tuple(v * G for v in r), b if b is None or isinstance(b, dict) else {b: 1.}, k=k * G, l=o.pop('l', w0), **o)

# ---------- Kopfraum: x quer, a vom Genick zum Maul, h zur Stirn hin ----------
KW = 50.; KO = vek(0, 1.330, .865) if ESEL else vek(0, 1.750, 1.100); KA = vek(0, -math.sin(math.radians(KW)), math.cos(math.radians(KW))); KH = vek(0, math.cos(math.radians(KW)), math.sin(math.radians(KW)))
def kr(x, a, h): return tuple(float(v) for v in KO + (vek(x, 0, 0) + KA * a + KH * h) * GK)
def kopfraum(p): q = (p - KO) / GK; return np.abs(p[:, 0]) / GK, q @ KA, q @ KH
AUGE = dict(p=kr(.0665, .172, .036), r=.0212 * GK, blick=tuple(float(v) for v in norm(vek(.92, 0, 0) + KA * .26 + KH * .12)), knochen='Kopf', lid=(24, 24), spalt=(48, 22, 23, 12), wimpern=(.6, 1.))
MAUL = .455

# ---------- Knochen ----------
def knochen():
    h = [(0, 1.270, .820), (0, 1.050, .700), (0, 1.110, .745), (0, 1.170, .785), (0, 1.235, .823)] if ESEL else None
    g = lambda *v: tuple(x * G for x in v); k = [('Becken', None, g(0, 1.28, -.50)), ('Ruecken', 'Becken', g(0, 1.25, -.10)), ('Brust', 'Ruecken', g(0, 1.20, .28)), ('Hals1', 'Brust', g(0, 1.20, .58)), ('Hals2', 'Hals1', g(0, 1.32, .715)), ('Hals3', 'Hals2', g(0, 1.44, .835)), ('Hals4', 'Hals3', g(0, 1.555, .935)), ('Hals5', 'Hals4', g(0, 1.660, 1.020)), ('Kopf', 'Hals5', tuple(float(v) for v in KO)), ('Kiefer', 'Kopf', kr(0, .050, -.050)),
         ('Schwanz1', 'Becken', g(0, 1.360, -.755)), ('Schwanz2', 'Schwanz1', g(0, 1.160, -.835)), ('Schwanz3', 'Schwanz2', g(0, .900, -.850))]
    for s, x in (('L', 1), ('R', -1)):
        k += [('Ohr' + s, 'Kopf', kr(.046 * x, -.040, .066)), ('Ohr' + s + '2', 'Ohr' + s, kr((.066 if ESEL else .056) * x, -.150 if ESEL else -.100, .115 if ESEL else .110)),
              ('Schulter' + s, 'Brust', g(.100 * x, 1.36, .36)), ('Oberarm' + s, 'Schulter' + s, g(.170 * x, 1.02, .610)), ('Unterarm' + s, 'Oberarm' + s, g(.170 * x, .860, .410)), ('Mittelhand' + s, 'Unterarm' + s, g(.155 * x, .470, .458)), ('ZehenV' + s, 'Mittelhand' + s, g(.150 * x, .165, .452)),
              ('Oberschenkel' + s, 'Becken', g(.140 * x, 1.220, -.520)), ('Unterschenkel' + s, 'Oberschenkel' + s, g(.190 * x, .950, -.370)), ('Mittelfuss' + s, 'Unterschenkel' + s, g(.165 * x, .560, -.705)), ('ZehenH' + s, 'Mittelfuss' + s, g(.160 * x, .165, -.632))]
    return k

def koerper():
    def beule(p, l): # flache Muskelzüge und kaum sichtbare Rippen
        x, y, z = np.abs(p[:, 0]) / G, p[:, 1] / G, p[:, 2] / G; m = glatt(-.34, -.20, z) * glatt(.28, .14, z) * glatt(.88, 1.00, y) * glatt(1.30, 1.18, y) * (x > .15)
        return (.0022 * m * np.sin((z + (1.1 - y) * .30) * 66) + (fbm(p, 4.5, 3, 2) - .5) * .010 * glatt(.60, .85, y)) * G
    K = Koerper(beule); d = K.dazu
    d(Rohr([pb((0, 1.190, -.785), .140, 'Becken', f=.86), pb((0, 1.205, -.650), .235, 'Becken', f=.94), pb((0, 1.195, -.450), .280, {'Becken': .7, 'Ruecken': .3}, f=.96), pb((0, 1.115, -.110), .306, 'Ruecken', f=.92), pb((0, 1.095, .170), .316, {'Ruecken': .4, 'Brust': .6}, f=.83), pb((0, 1.105, .410), .298, 'Brust', f=.68), pb((0, 1.105, .570), .225, 'Brust', f=.70), pb((0, 1.085, .675), .130, 'Brust', f=.86)], k=.08 * G, strich=-1, hang=.25, fein=12))
    d(Rohr([pb((0, 1.330, -.700), .060, 'Becken'), pb((0, 1.425, -.540), .058, 'Becken'), pb((0, 1.395, -.300), .046, {'Becken': .4, 'Ruecken': .6}), pb((0, 1.365, -.050), .044, 'Ruecken'), pb((0, 1.385, .170), .050, 'Brust'), pb((0, 1.420 if ESEL else 1.440, .340), .052, 'Brust', f=.70), pb((0, 1.395 if ESEL else 1.415, .500), .055, {'Brust': .6, 'Hals1': .4}, f=.68)], k=.09 * G, strich=-1, hang=.1, fein=8))   # Rückenlinie mit Widerrist
    d(eb((.100, 1.310, -.600), (.115, .150, .190), 'Becken', k=.10, nick=18, strich=(0, -.3, -1)), 1)              # runde Kruppe
    d(eb((.082, .985, .625), (.082, .125, .085), 'Brust', k=.07, strich=(0, -1, 0)), 1)                               # Brustmuskeln
    d(eb((.330, 1.180, -.400), (.075, .100, .075), None, k=.12, minus=True), 1)                                          # Flanke
    # Hals: seitlich flach und tief, oben schmaler Kamm
    d(Rohr([pb((0, 1.150, .490), .285, 'Brust', f=.52), pb((0, 1.280, .640), .216, {'Hals1': .6, 'Hals2': .4}, f=.48), pb((0, 1.415, .765), .176, {'Hals2': .3, 'Hals3': .7}, f=.48), pb((0, 1.545, .880), .145, {'Hals3': .2, 'Hals4': .8}, f=.52), pb((0, 1.655, .980), .120, {'Hals4': .2, 'Hals5': .8}, f=.60), (pt(tuple(float(v) for v in KO + vek(0, -.012, -.032)), .088 * GK, 'Kopf', w0, .76))], k=.08 * G, strich=-1, hang=.35, fein=14))
    d(Rohr([pb((0, 1.430, .470), .050, {'Brust': .6, 'Hals1': .4}, f=.7), pb((0, 1.525, .625), .036, {'Hals1': .3, 'Hals2': .7}, f=.7), pb((0, 1.630, .760), .030, 'Hals3', f=.7), pb((0, 1.730, .880), .027, 'Hals4', f=.7), pb((0, 1.785, .985), .025, 'Hals5', f=.7)], k=.07 * G, strich=-1, hang=.1, fein=6))
    K.vorn = len(K.teile); kopf_(d)
    # Vorderbein
    d(eb((.158, 1.160, .425), (.058, .255, .135), {'SchulterL': .7, 'Brust': .3}, k=.10, nick=-26, strich=(0, -1, -.3)), 1)
    d(Rohr([pb((.158, 1.030, .545), .116, {'SchulterL': .4, 'OberarmL': .6}, f=.68), pb((.172, .915, .465), .112, 'OberarmL', f=.72), pb((.172, .820, .428), .090, {'OberarmL': .4, 'UnterarmL': .6}, f=.78), pb((.165, .690, .438), .0660, 'UnterarmL', .006, .84), pb((.158, .565, .450), .0490, 'UnterarmL', .006, .90), pb((.155, .490, .458), .0500, {'UnterarmL': .6, 'MittelhandL': .4}, .005, 1.), pb((.155, .435, .456), .0465, {'UnterarmL': .3, 'MittelhandL': .7}, .005, .98), pb((.153, .370, .448), .0345, 'MittelhandL', .005, .92), pb((.151, .270, .446), .0320, 'MittelhandL', .005, .92), pb((.150, .185, .450), .0400, {'MittelhandL': .7, 'ZehenVL': .3}, .006, .96), pb((.150, .125, .472), .0330, 'ZehenVL', .006, 1.02), pb((.150, .085, .494), .0400, 'ZehenVL', .006, 1.05)], k=.030 * G, strich=1, hang=.8, fein=6), 1)
    huf(d, .150, .505, 'ZehenVL', 1.)
    # Hinterbein: breite Keule, kräftige Hose, scharfes Sprunggelenk
    d(eb((.150, 1.120, -.560), (.092, .265, .205), {'OberschenkelL': .7, 'Becken': .3}, k=.10, nick=12, strich=(0, -1, -.2)), 1)
    d(eb((.128, 1.080, -.700), (.074, .250, .125), {'OberschenkelL': .75, 'Becken': .25}, k=.09, nick=-4, strich=(0, -1, -.1)), 1)
    d(Rohr([pb((.158, 1.080, -.520), .178, 'OberschenkelL', f=.58), pb((.184, .960, -.480), .150, 'OberschenkelL', f=.58), pb((.186, .850, -.520), .112, {'OberschenkelL': .3, 'UnterschenkelL': .7}, f=.66), pb((.178, .740, -.598), .076, 'UnterschenkelL', f=.72), pb((.169, .640, -.668), .0530, 'UnterschenkelL', .006, .80), pb((.166, .570, -.708), .0520, {'UnterschenkelL': .5, 'MittelfussL': .5}, .005, .82), pb((.164, .500, -.706), .0450, 'MittelfussL', .005, .88), pb((.162, .400, -.688), .0370, 'MittelfussL', .005, .92), pb((.160, .280, -.664), .0340, 'MittelfussL', .005, .94), pb((.160, .185, -.640), .0410, {'MittelfussL': .7, 'ZehenHL': .3}, .006, .96), pb((.160, .125, -.616), .0330, 'ZehenHL', .006, 1.02), pb((.160, .085, -.594), .0395, 'ZehenHL', .006, 1.04)], k=.030 * G, strich=1, hang=.8, fein=6), 1)
    d(Rohr([pb((.176, .800, -.690), .0230, 'UnterschenkelL', f=.7), pb((.168, .690, -.752), .0225, 'UnterschenkelL', f=.8), pb((.165, .608, -.778), .0270, {'UnterschenkelL': .3, 'MittelfussL': .7}, f=.8), pb((.163, .530, -.752), .0240, 'MittelfussL', f=.8)], k=.035 * G, hang=.8), 1)   # Achillessehne und Ferse
    huf(d, .160, -.584, 'ZehenHL', .94)
    # Schwanzrübe: beim Pferd kurz unter dem langen Haar, beim Esel länger und kahl
    d(Rohr([pb((0, 1.370, -.700), .050, 'Becken'), pb((0, 1.350, -.785), .036, {'Becken': .3, 'Schwanz1': .7}), pb((0, 1.250, -.835), .0280, 'Schwanz1'), pb((0, 1.110, -.850), .0225, {'Schwanz1': .3, 'Schwanz2': .7}), pb((0, .970, -.852), .0190, 'Schwanz2'), pb((0, .860, -.850), .0170, 'Schwanz3', .012), pb((0, .770, -.846), .0090, 'Schwanz3', .014)], k=.030 * G, strich=1, hang=.5)); K.schwanz = K.teile[-1]
    return K
def huf(d, x, z, b, g):
    """ein Huf: vorn schräg wie die Fessel, unten breiter, hinten weiche Ballen"""
    s = (.80 if ESEL else 1.) * g; d(Rohr([pb((x, .078, z - .008 * g), .0400 * s, b, 0, 1.05), pb((x, .048, z + .010 * g), .0480 * s, b, 0, 1.05), pb((x, .016, z + .026 * g), .0545 * s, b, 0, 1.06)], k=.004 * G, art='nagel'), 1)
    for v in (-1, 1): d(eb((x + v * .020 * s, .030, z - .034 * g), (.0210 * s, .0320, .0240 * g), b, k=.014, l=0, art='nagel'), 1)
def kopf_(d):
    zur = tuple(float(v) for v in -KA); e = lambda q, r, b='Kopf', k=.03, l=.006, **o: Ei(kr(*q), tuple(v * GK for v in r), b if isinstance(b, dict) else {b: 1.}, k=k * GK, nick=KW + o.pop('nick', 0), l=l, strich=o.pop('strich', zur), **o)
    t = lambda pkt, b, **o: Rohr([pt(kr(*q[:3]), q[3] * GK, q[5] if len(q) > 5 else b, .006, q[4]) for q in pkt], strich=-1, fein=6, k=o.pop('k', .03) * GK, **o)
    m = lambda x, a, h, r: pt(kr(x, a, h), r * GK, None); ln = lambda *q, k=.004, art='spalt', **o: Rohr([m(*v) for v in q], k=k * GK, minus=True, art=art, **o)
    d(e((0, .020, .002), (.062, .082, .078), k=.04, l=w0))                                           # Schädel
    d(t([(0, -.010, .020, .0590, 1.00), (0, .070, .034, .0630, 1.14), (0, .145, .034, .0610, 1.24), (0, .220, .024, .0560, 1.12), (0, .300, .010, .0500, .96), (0, .380, .002, .0465, .94), (0, .450, -.004, .0455, 1.06), (0, .500, -.014, .0390, 1.18), (0, .526, -.022, .0265, 1.28)], 'Kopf', hang=.05))   # Stirn und gerader Nasenrücken
    d(t([(0, -.015, -.066, .0480, .84, {'Kopf': .6, 'Kiefer': .4}), (0, .060, -.100, .0610, .74, {'Kopf': .3, 'Kiefer': .7}), (0, .130, -.112, .0590, .68), (0, .210, -.098, .0480, .72), (0, .300, -.076, .0370, .88), (0, .380, -.066, .0315, 1.10), (0, .450, -.063, .0285, 1.28), (0, .486, -.064, .0195, 1.38)], 'Kiefer', hang=.25))
    d(e((.043, .098, -.064), (.026, .086, .084), {'Kopf': .7, 'Kiefer': .3}, k=.04), 1)               # runde Ganasche
    d(e((.050, .250, -.002), (.0085, .0085, .085), k=.034), 1)                                        # Jochleiste
    d(e((.0565, .152, .060), (.019, .016, .036), k=.036), 1)                                          # Augenbogen
    d(Ei(tuple(float(v) for v in vek(*AUGE['p']) - vek(.0022 * GK, 0, 0)), (.0246 * GK, .0232 * GK, .0266 * GK), {'Kopf': 1}, k=.024 * GK, l=.003, art='lid', nick=KW, strich=zur), 1)
    d(e((.0310, .490, .006), (.0190, .0210, .0330), k=.024, l=.003), 1)                               # Nüsternrand
    d(e((0, .514, -.034), (.0370, .0260, .0245), k=.020, l=.003, art='lippe')); d(e((0, .490, -.070), (.0310, .0190, .0300), 'Kiefer', k=.016, l=.003, art='lippe')); d(e((0, .462, -.088), (.0210, .0150, .0230), 'Kiefer', k=.022, l=.004))   # Lippen, Kinngrube
    d(ln((.0230, .5270, -.0050, .0050), (.0360, .5150, .0100, .0112), (.0480, .4930, .0205, .0120), (.0530, .4660, .0215, .0050), k=.007, art='loch'), 1)
    d(ln((0, .5400, -.0540, .0030), (.0220, .5310, -.0560, .0034), (.0380, .5000, -.0530, .0032), (.0440, .4560, -.0460, .0026), (.0430, .4180, -.0410, .0012)), 1)
    # Ohren: beim Pferd kurz und spitz, beim Esel lang mit runder Spitze
    if ESEL: o = [(.042, -.020, .052, .0270, .9), (.050, -.070, .080, .0330, .56), (.060, -.135, .110, .0375, .40), (.070, -.205, .138, .0330, .36), (.077, -.262, .158, .0230, .38), (.080, -.296, .168, .0090, .6)]; i = [(.053, -.066, .098, .0165, .62), (.063, -.129, .130, .0300, .50), (.073, -.197, .157, .0262, .46), (.079, -.250, .176, .0135, .55)]
    else: o = [(.041, -.022, .054, .0245, .9), (.048, -.054, .076, .0280, .58), (.055, -.092, .100, .0295, .44), (.060, -.130, .121, .0200, .42), (.061, -.158, .136, .0060, .7)]; i = [(.051, -.050, .092, .0150, .62), (.057, -.084, .117, .0232, .50), (.061, -.119, .136, .0145, .55)]
    kn = lambda j, n: 'Kopf' if j == 0 else 'Ohr%s' if j < n / 2 else 'Ohr%s2'; q = (.42, .10, .90); d(Rohr([pt(kr(*v[:3]), v[3] * GK, kn(j, len(o)).replace('%s', 'L'), .007, v[4]) for j, v in enumerate(o)], k=.014 * GK, quer=q, art='ohr', hang=.05), 1); d(Rohr([pt(kr(*v[:3]), v[3] * GK, None, 0, v[4]) for v in i], k=.005 * GK, minus=True, quer=q, art='innen'), 1)
f_ = 1 / math.sqrt(G)   # kleinere Tiere treten schneller
GANG = dict(
    gaenge=dict(
        Schritt=dict(ab=0, v=1.45 * math.sqrt(G), takt=.86 * f_, stand=.62, senk=.30, versatz=[0, .24, .5, .74], hub=[.095 * G, .070 * G], beuge=[50, 15], rumpf=dict(hub=.012 * G, nick=.7, roll=1.4, gier=1.2, ruecken=.4, mal=2, phase=.06), hals=5.),
        Trab=dict(ab=2.4 * math.sqrt(G), v=3.8 * math.sqrt(G), takt=1.38 * f_, stand=.42, versatz=[0, .5, .5, 0], hub=[.17 * G, .13 * G], beuge=[66, 30], rumpf=dict(hub=.036 * G, nick=.8, roll=.8, gier=.9, ruecken=.6, mal=2, phase=.1), hals=2.4),
        Galopp=dict(ab=5.6 * math.sqrt(G), v=9. * math.sqrt(G), takt=1.9 * f_, stand=.25, versatz=[0, .46, .12, .6], hub=[.27 * G, .22 * G], beuge=[84, 44], rumpf=dict(hub=.050 * G, nick=3.2, roll=1., gier=.8, ruecken=3.6, mal=1, phase=.35), hals=6)),
    vmax=16 * G, taktMax=2.4 * f_, weite=.92, maul=list(kr(0, .540, -.052)), spitze=dict(vorn=[.150 * G, 0, .545 * G], hinten=[.160 * G, 0, -.547 * G]),
    hals=dict(Grasen=dict(winkel=[52, 34, 22, 12, 0, -62], maul=.015, brust=9, tief=.07 * G, kauen=True), Schnuppern=dict(winkel=[28, 18, 10, 2, -4, -24], maul=.55 * G, brust=2), senken=dict(winkel=[22, 12, 6, 0, 0, -16]), umsehen=75),
    posen=dict(Liegen=dict(tief=[.640 * G, .625 * G], vorn=[4, 16, -84, 94, 98], hinten=[0, -26, 36, -84, -80], spreiz=[4, 8], hals=[-6, -4, 0, 0, 2, 4], dauer=3.2)))
KN, K, MASSE = knochen(), koerper(), dict(schulter=1.13, kopf=1.40, hoehe=1.62, laenge=1.75, breite=.44, hoeheGesenkt=1.18) if ESEL else dict(schulter=1.48, kopf=1.80, hoehe=1.93, laenge=2.30, breite=.58, hoeheGesenkt=1.52)
if 'form' in arg: sys.exit(0)

# ---------- Wo es fein sein muss, Bildteile ----------
def augweite(p): return np.linalg.norm(np.abs(p) * vek(1, 0, 0) + p * vek(0, 1, 1) - vek(*AUGE['p']), axis=1)
OHREN = [t for t in K.teile if t.art == 'ohr']
def amohr(p): x, a, h = kopfraum(p); return (a < -.034) & (x > .022) & (h > .060) & (np.min([t.dist(p) for t in OHREN], 0) < .006)
amschwanz = lambda p, nah: (K.schwanz.dist(p) < nah) & (p[:, 2] < -.775 * G); amkopf = lambda p: (lambda x, a, h: glatt(-.05, .02, a) * glatt(-.215, -.175, h))(*kopfraum(p))
def kopf(p):
    x, a, h = kopfraum(p); y = p[:, 1] / G; ak = amkopf(p); k = .70 * ak; k = np.maximum(k, glatt(2.75, 1.78, augweite(p) / AUGE['r'])); k = np.maximum(k, .88 * glatt(MAUL - .02, MAUL + .02, a) * ak); k = np.maximum(k, .66 * amohr(p)); k = np.maximum(k, .70 * glatt(.19, .12, y)); k = np.maximum(k, .32 * glatt(.74, .62, y) * (np.abs(p[:, 0]) > .08 * G)); return np.maximum(np.maximum(k, .30), .34 * amschwanz(p, .02)).astype(F32)
def grob(p): return np.maximum(np.maximum(.55 * kopf(p), .75 * glatt(2.45, 1.55, augweite(p) / AUGE['r'])), .60 * amschwanz(p, .03)).astype(F32)
def stueck(c, n):
    s = (c[:, 0] < 0).astype(int); ax, y, z = np.abs(c[:, 0]) / G, c[:, 1] / G, c[:, 2] / G; x, a, h = kopfraum(c); sn = n[:, 0] * np.where(c[:, 0] < 0, -1, 1); vorn = z > 0
    o = 2 + s; o = np.where(z + (y - 1.15) * .45 > .56, 6 + s, o); o = np.where((a > -.040) & (h > -.190), 8 + s, o); o = np.where(amohr(c), 10 + s + 2 * ((n @ norm(vek(0, .1, .95))) > .10), o)
    bein = (y < np.where(vorn, .840, .860)) & (ax > .070) & (np.abs(z - np.where(vorn, .455, -.600)) < .25); o = np.where(bein, 14 + s + 2 * (sn > 0) + 4 * vorn, o); o = np.where(amschwanz(c, .012), 4 + s, o)
    o = np.where(augweite(c) < 2. * AUGE['r'], 50 + s, o); o = np.where((a > MAUL) & (h > -.190), 52, o); zeh = y < .092; o = np.where(zeh, 22 + s + 2 * (ax > np.where(vorn, .150, .160)) + 4 * vorn, o); return np.where(zeh & (n[:, 1] < -.6), 40 + s + 2 * vorn, o)
def uvfein(c): x, a, h = kopfraum(c); return np.where(augweite(c) < 2. * AUGE['r'], 1.6, np.where((a > MAUL) & (h > -.190), 1.5, 1)).astype(F32)
namen = [k[0] for k in KN]; NETZ = marke(SELBST.split('# ---------- Ab hier ' + 'nur Farbe')[0], BIB, ART); LAGER = f'{ZIEL}/netz.pkl'; ALT = None
if os.path.exists(LAGER):
    with open(LAGER, 'rb') as f_: ALT = pickle.load(f_) if pickle.load(f_) == NETZ else None
    if ALT: sag('Netz aus dem Zwischenlager')
N = ALT[0] if ALT else stufen(K, KN, LAENGE, ziele=(17000, 4600, 1700), h=(.0085 if SCHNELL else .0060) * G, fell=None, kahl=None, kopf=kopf, faktor=1.5, uvkopf=2.6, ohne=('spalt', 'loch'), stueck=stueck, uvfein=uvfein, grob=grob, gerade=lambda p: (p[:, 1] < .60 * G) | (kopfraum(p)[1] > MAUL - .03)); spiegelauge = dict(AUGE, p=(-AUGE['p'][0], *AUGE['p'][1:]), blick=(-AUGE['blick'][0], *AUGE['blick'][1:])); FELD = augen(N, [dict(AUGE, haut=K.feld), dict(spiegelauge, haut=K.feld)], namen, hoechstens=.09)

# ---------- Bilder ----------
STRICH = None
def haar(p, freq, seed, okt, strecke):
    global STRICH
    if STRICH is None: STRICH = Strichfeld(p, stueckweise(lambda x: K.eigen(x)[1], p))
    return STRICH.fbm(p, freq, seed, okt, strecke)
LOCH = [t for t in K.teile if t.minus and t.art == 'loch']
def lochweite(p):
    d = np.full(len(p), .05, F32); x, a, h = kopfraum(p); i = np.nonzero((x < .09) & (a > MAUL - .04) & (h > -.08))[0]
    if len(i): d[i] = np.min([t.dist(p[i]) for t in LOCH], 0)
    return d
def relief(p, n, l, arten): # glänzendes kurzes Fell, beim Esel länger und zottiger
    T = lambda k: arten.get(k, np.zeros(len(p), F32)); nackt = np.clip(T('nagel') + T('auge'), 0, 1); x, a, h = kopfraum(p); st = 2.1 if ESEL else 1.
    r = ((haar(p, 130, 21, 3, .84) - .5) * .0010 * st + (haar(p, 330, 41, 2, .82) - .5) * .0005 * st) * (1 - nackt); r += T('nagel') * .0006 * np.sin(p[:, 1] * 620 + 4 * rauschen(p, 18, 4))
    ader = np.exp(-((rauschen(np.stack([x * 14, a * 9 + h * 4, h * 16], 1), 1., 51) - .5) / .05) ** 2); r += amkopf(p) * .0009 * ader * glatt(.16, .24, a) * glatt(.46, .40, a) * (1 - T('auge'))   # Adern unter der dünnen Haut
    r -= amkopf(p) * .0012 * np.exp(-((rauschen(np.stack([x * 6, a * 26, h * 30], 1), 1., 31) - .5) / .09) ** 2) * glatt(.062, .032, augweite(p)) * (1 - T('auge')); return (r + .0014 * np.exp(-((lochweite(p) - .0050) / .0030) ** 2)).astype(F32)
GR = 512 if SCHNELL else 1024
if ALT: STRICH = ALT[2]
m = ALT[1] if ALT else karte(K, N['nah']['p'], N['nah']['n'], N['nah']['uv'], N['nah']['tri'], GR, relief, fest=N['nah']['fest'], band=N['nah']['band'], lid=N['nah']['lid'], treu=lambda p: np.where(amkopf(p) < .5, .55, -1).astype(F32))
if not ALT:
    with open(LAGER + '.neu', 'wb') as f_: pickle.dump(NETZ, f_); pickle.dump((N, m, STRICH), f_, protocol=4)
    os.replace(LAGER + '.neu', LAGER); sag('Netz im Zwischenlager')
# ---------- Ab hier nur Farbe ----------
p, l, ar = m['p'], m['l'], m['arten']; null = np.zeros(len(p), F32); T = lambda k: ar.get(k, null); X, KAa, KHh = kopfraum(p); AK = amkopf(p); LW = lochweite(p); Y, Z, AX = p[:, 1] / G, p[:, 2] / G, np.abs(p[:, 0]) / G
speichern(f'{ZIEL}/{ART}-normal.webp', bild(m, m['nm']), 90)
rauh = (.88 if ESEL else .62) - .55 * glatt(.5, .8, T('auge')) - .16 * T('nagel') - .14 * T('lippe') - .12 * glatt(.007, .002, LW); xx_ = np.nonzero(m['voll'])[1]; yy_ = np.nonzero(m['voll'])[0]; rauh[((xx_ + .5) / GR > FELD[0] + FELD[2] * .965) & ((xx_ + .5) / GR < FELD[0] + FELD[2] * 1.02) & (np.abs((yy_ + .5) / GR - FELD[1] - FELD[2] * .5) < FELD[2] * .55)] = .85; speichern(f'{ZIEL}/{ART}-orm.webp', bild(m, np.stack([m['ao'], np.clip(rauh, .05, 1), null], 1)), 88)
def hex3(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32)
def mal(f, g, c): g = np.clip(g, 0, 1); return f * (1 - g[:, None]) + (hex3(c) if isinstance(c, str) else c) * g[:, None]
def fell(grund, spitze, beine=None, unten=None, maul=None, flecken=None, blesse=0, stiefel=(), aepfel=None, aal=None, ring=None, haut='#2a2321', ohr='#5a463a', huf='#4a4038', schweif=None, wimper='#120d0a', rand='#1a1310', seed=1):
    """beine: dunkle Beine ab dem Knie; blesse: Breite der weißen Blesse in m; stiefel: Beine mit weißer Fessel (0 bis 3, hinten links, vorn links, hinten rechts, vorn rechts); aepfel: helle Kreise beim Schimmel; aal: Aalstrich und Schulterkreuz; ring: heller Augenring und helles Maul (Esel)"""
    gr = fbm(p, 1.9, 100 + seed, 3); zw = haar(p, 44, 115 + seed, 3, .92); fe = haar(p, 210, 130 + seed, 3, .84); w = fbm(p, 3.4, 7 + seed, 3) - .5; hoch = m['n'][:, 1]; f = hex3(grund) + (hex3(spitze) - hex3(grund)) * np.clip(gr * .85 + (zw - .5) * .35 + (fe - .5) * .35 + .08 + .18 * glatt(.2, .9, hoch), 0, 1)[:, None]
    if unten: f = mal(f, np.maximum(glatt(-.05, -.60, hoch) * (Y > .66) * (Y < 1.12) * (Z < .60), .8 * glatt(.80, .60, Y) * (m['n'][:, 0] * np.sign(p[:, 0]) < .1)) * .90, unten)
    if flecken: c, menge, fr = flecken; q = p + np.stack([fbm(p, 5, 60 + seed, 2), fbm(p, 5, 61 + seed, 2), fbm(p, 5, 62 + seed, 2)], 1) * .10 + vek(.17, 0, 0) * np.sign(p[:, :1]) * seed; f = mal(f, glatt(.60 - menge * .28 - .010, .60 - menge * .28 + .010, fbm(q, fr, 55 + seed * 7, 2, .42) + (fe - .5) * .03) * (1 - AK), c)
    if aepfel: r_ = rauschen(p, 15 / G, 44 + seed); f = mal(f, glatt(.52, .70, r_) * glatt(.60, .85, Y) * (1 - AK) * .55, aepfel)
    if beine: f = mal(f, glatt(.66, .44, Y + w * .22) * .94, beine)
    for i in stiefel: li, vo = i < 2, i % 2 == 1; f = mal(f, glatt(.265, .245, Y + w * .10 + (fe - .5) * .02) * ((p[:, 0] > 0) == li) * ((Z > 0) == vo), '#ddd3c4')
    if aal: f = mal(f, glatt(.030, .014, AX + w * .02 + (fe - .5) * .01) * glatt(1.20, 1.30, Y) * (Z < .56) * glatt(.0, .4, hoch), aal); f = mal(f, glatt(.026, .012, np.abs(Z - .36 + (1.40 - Y) * .10) + w * .02 + (fe - .5) * .01) * glatt(1.04, 1.16, Y) * (AX > .02) * .85, aal)
    if maul: f = mal(f, glatt(.33 if ring else .40, .43 if ring else .50, KAa + w * .06 + (fe - .5) * .02) * AK * .92, maul)
    if ring: f = mal(f, glatt(.052, .034, augweite(p) / GK + (fe - .5) * .012 + w * .02) * AK * .85, ring)
    if blesse: br = blesse * (1 - .30 * glatt(.20, .42, KAa)) + .020 * glatt(.06, .02, np.abs(KAa - .11)); f = mal(f, glatt(br + .004, br - .004, X + (fe - .5) * .010 + (fbm(p, 9, 21 + seed, 2) - .5) * .022) * glatt(.02, .05, KAa) * (KHh > -.004) * AK, '#e9e1d5')
    f = f * (.93 + .12 * fe + .08 * (zw - .5))[:, None]
    haut_ = np.maximum(glatt(.500, .530, KAa + (fe - .5) * .01), T('lippe') * glatt(.485, .505, KAa)) * AK; f = mal(f, haut_ * .80, haut); f = mal(f, T('innen') * (.74 + .26 * glatt(.3, .7, haar(p, 260, 160 + seed, 2, .9))), ohr); f = mal(f, T('spalt') * .85, '#1f1512'); f = mal(f, glatt(.0060, .0015, LW) * .75, haut); f = mal(f, glatt(.0010, -.0030, LW) * .92, '#120b09')
    if ESEL: f = mal(f, T('ohr') * glatt(-.225, -.262, KAa + (fe - .5) * .01) * .85, '#231a15')
    f = mal(f, glatt(1.40 * AUGE['r'], 1.02 * AUGE['r'], augweite(p)) * .35 * (1 - T('auge')), rand); f = mal(f, glatt(.46, .06, m['lid'] + (fbm(p, 210, 15, 2) - .5) * .4) * (1 - T('auge')) * .92, rand)
    f = mal(f, T('nagel') * .96, hex3(huf) * (.72 + .5 * fbm(p * vek(1, 5, 1), 30, 6, 2))[:, None])
    if schweif: f = mal(f, glatt(1.34, 1.22, Y) * (K.schwanz.dist(p) < .02) * (Z < -.79), schweif)
    schmutz = glatt(.36, .02, Y) * np.clip(fbm(p, 16, 77 + seed, 3) * 1.6 - .42, 0, 1) * .45; f = mal(f, schmutz * (1 - .5 * T('nagel')), '#6a5844'); return np.clip(augenbild(m, f * (.62 + .38 * m['ao'])[:, None], FELD, iris=('#140b06', '#34200f'), wimper=wimper, rand=None), 0, 1)
# Mähne und Schweif haben eine eigene Farbe, die Haarkarten holen sie aus einem kleinen Feld im Bild (siehe unten)
FARBEN = dict(
    grau=('Grau', dict(grund='#6f665d', spitze='#9a9084', unten='#d9d0c2', maul='#e3dbcf', ring='#d6ccbd', aal='#2b231e', ohr='#c9bcab', schweif='#2b231e'), 1.6, '#2e2722'),
    braun=('Dunkelbraun', dict(grund='#35261e', spitze='#5d4636', unten='#b7a793', maul='#ded5c8', ring='#c4b09a', ohr='#a08c7a', schweif='#1d1512', seed=2), 1., '#1b1411'),
    hell=('Hellgrau', dict(grund='#b3a89b', spitze='#d3cabd', unten='#e8e1d6', maul='#efe9df', ring='#e6ddcf', aal='#6b5a4c', ohr='#ddcfbf', schweif='#7b6a5b', seed=3), .8, '#7a6a5c'),
    gescheckt=('Gescheckt', dict(grund='#ded6ca', spitze='#efe9df', flecken=('#6d6259', .52, 2.6), maul='#efe9df', ring='#e9e1d5', ohr='#cdbfae', schweif='#5c5047', seed=5), .5, '#6a5e54')) if ESEL else dict(
    braun=('Brauner', dict(grund='#5f3218', spitze='#93552b', beine='#1a1310', schweif='#15100e', stiefel=(0,), blesse=.012, maul='#3a2318'), 1.5, '#14100e'),
    fuchs=('Fuchs', dict(grund='#7d4322', spitze='#b56f3c', schweif='#a5683a', blesse=.030, stiefel=(0, 1, 2), maul='#9a6a4a', haut='#5d443b', seed=2), 1.2, '#9c6236'),
    haflinger=('Haflinger', dict(grund='#9b6636', spitze='#c98f58', beine='#c39a68', schweif='#e9dcc3', blesse=.034, unten='#c79a68', haut='#4d3a33', seed=3), 1., '#eadfc8'),
    rappe=('Rappe', dict(grund='#141111', spitze='#2e2725', schweif='#0f0c0c', seed=4), .7, '#0f0c0c'),
    schimmel=('Schimmel', dict(grund='#b7b2ab', spitze='#e4e0d9', aepfel='#ece8e1', beine='#7d7771', schweif='#d6d0c7', maul='#6b625c', haut='#3a3330', ohr='#8d847c', seed=5), .9, '#cfc9c0'),
    schecke=('Schecke', dict(grund='#e2dacd', spitze='#f3ede2', flecken=('#6b3a1e', .60, 1.7), blesse=.040, schweif='#d9cfbf', haut='#8a6a5e', huf='#8a7a66', seed=6), .6, '#dcd2c2'))
var = []
KAMM = lambda q, b=.020: glatt(b, b * .55, np.abs(q[:, 0]) / G) * glatt(-.09, .0, q[:, 2] / G - .44) * (kopfraum(q)[1] < .05)   # Streifen oben auf dem Hals, aus dem die Mähne wächst
for i, (k, (name, w, h, haarf)) in enumerate(FARBEN.items()):
    if SCHNELL and k not in ('braun', 'grau', 'fuchs'): continue
    da = f'{ZIEL}/{ART}-{k}.marke'; soll = marke(NETZ, SELBST.split('# ---------- Haar' + 'karten')[0], k)
    if not (os.path.exists(da) and open(da).read() == soll):
        b = fell(**w); wo = KAMM(p) * (m['n'][:, 1] > .15) * (1 - T('auge')) * (1 - T('innen')); b = mal(b, wo * .96, hex3(haarf) * (.80 + .40 * haar(p, 210, 9, 3, .84))[:, None]); speichern(f'{ZIEL}/{ART}-{k}.webp', bild(m, b), 86); open(da, 'w').write(soll)
    var.append(dict(id=k, name=name, farbe=f'{ART}-{k}.webp', haeufig=h, zubehoer=[])); sag('Farbe', k)
straehnen(f'{ZIEL}/{ART}-locken.webp', wellig=.45, dichte=[86, 78, 62, 40], buendel=[(.10, .52), (.06, .44), (.0, .30), (.0, .25)], lang0=.55, locke=.35, fein=[.5, .5, .5, .42])

# ---------- Haarkarten: Mähne, Stirnschopf, Schweif, Behang, Ohrsaum ----------
nah = N['nah']; W_ = (nah['j'], nah['w']); zuf = lambda r, p, a: (r.random((len(p), 3)).astype(F32) - .5) * a; art_ = lambda ar, k, p: ar.get(k, np.zeros(len(p), F32))
hr = lambda wo, richt, lang, br, n_, se, st=.30, ab=3, sp=(0, 3), auf=.004, farbe=None: haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], wo, richt, lang, br, n_, se, st, ab, spalte=sp, auf=auf, farbe=farbe)
kamm = lambda p, n, ar: KAMM(p, .024) * (n[:, 1] > .05); kfarbe = lambda q, ar: (KAMM(q, .012) > .6) & (q[:, 2] / G > .50) & (q[:, 2] / G < 1.02)
if ESEL: # kurze stehende Mähne, zottiger Kinn- und Bauchbehang, Quaste
    teile_ = [hr(kamm, lambda p, n, r: vek(0, .90, -.25) + n * .25 + zuf(r, p, .35), lambda p, r: .055 + .030 * r.random(len(p)), .030, 420, 5, .02, 2, farbe=kfarbe),
        hr(lambda p, n, ar: (lambda x, a, h: glatt(.050, .020, x) * glatt(-.050, -.020, a) * glatt(.080, .030, a) * (h > .05))(*kopfraum(p)), lambda p, n, r: KA * .8 + n * .5 + zuf(r, p, .7), lambda p, r: .040 + .035 * r.random(len(p)), .026, 60, 6, farbe=kfarbe),
        hr(lambda p, n, ar: (K.schwanz.dist(p) < .01) * (p[:, 2] / G < -.80) * glatt(1.02, .92, p[:, 1] / G), lambda p, n, r: n * .40 + vek(0, -1, 0) + zuf(r, p, .35), lambda p, r: .13 + .12 * r.random(len(p)), .030, 100, 9, ab=4),
        hr(lambda p, n, ar: (lambda x, a, h: glatt(.060, .030, x) * (h < -.09) * glatt(.0, .05, a) * glatt(.34, .22, a))(*kopfraum(p)), lambda p, n, r: n * .5 + KA * .5 + zuf(r, p, .6), lambda p, r: .018 + .020 * r.random(len(p)), .018, 120, 8)]
else: # lange Mähne: fällt größtenteils nach rechts, ein Teil nach links, dazu Stirnschopf, Schweif und etwas Kötenbehang
    seite = lambda r, p, t: np.where(r.random(len(p)) < t, -1., 1.).astype(F32)
    def fallen(t): return lambda p, n, r: np.stack([seite(r, p, t) * 1.05, np.full(len(p), .10, F32), np.full(len(p), -.10, F32)], 1) + n * .30 + zuf(r, p, .35)
    teile_ = [hr(kamm, fallen(.97), lambda p, r: .20 + .17 * r.random(len(p)), .052, 330, 5, .62, 6, (0, 2), .005, kfarbe), hr(kamm, fallen(.45), lambda p, r: .10 + .10 * r.random(len(p)), .036, 170, 6, .60, 4, (0, 3), .005, kfarbe),
        hr(lambda p, n, ar: (lambda x, a, h: glatt(.036, .014, x) * glatt(-.050, -.020, a) * glatt(.045, .010, a) * (h > .055))(*kopfraum(p)), lambda p, n, r: KA * .9 + n * .35 + np.stack([p[:, 0] * 6, np.zeros(len(p), F32), np.zeros(len(p), F32)], 1) + zuf(r, p, .35), lambda p, r: .15 + .11 * r.random(len(p)), .036, 60, 7, .16, 6, (0, 2), .004, kfarbe),
        hr(lambda p, n, ar: (K.schwanz.dist(p) < .01) * (p[:, 2] < -.785) * glatt(1.36, 1.28, p[:, 1]), lambda p, n, r: n * .45 + vek(0, -.7, -.22) + zuf(r, p, .30), lambda p, r: .42 + .26 * r.random(len(p)), .056, 210, 9, .40, 7, (0, 2)),
        hr(lambda p, n, ar: (p[:, 1] > .13) * (p[:, 1] < .24) * (n[:, 2] < -.35), lambda p, n, r: n * .40 + vek(0, -1, -.1) + zuf(r, p, .35), lambda p, r: .035 + .025 * r.random(len(p)), .022, 130, 8, .1, 2)]
saum = haare(K, nah['p'], nah['n'], nah['uv'], W_, nah['tri'], lambda p, n, ar: glatt(.02, .10, art_(ar, 'innen', p)) * glatt(.75, .35, art_(ar, 'innen', p)) * amohr(p), lambda p, n, r: n * .45 + np.stack([np.sign(p[:, 0]) * .30, np.full(len(p), .60, F32), np.full(len(p), .30, F32)], 1) + zuf(r, p, .6), lambda p, r: (.014 + .018 * r.random(len(p)) ** 1.4) * (1.5 if ESEL else 1.), .010, 150, 11, .15, 2, spalte=(3, 4))
N['locken'] = zusammen(*teile_, saum); sag('Haarkarten', sum(len(t['tri']) for t in teile_) + len(saum['tri']))

# ---------- Zubehör: Stallhalfter ----------
lin = lambda h: tuple(float(x) ** 2.2 for x in hex3(h)); LEDER = lin('#5a2f1a') if not ESEL else lin('#7a3b22')
def ring(c, rx, ry, nick, n=16): a = np.linspace(0, 2 * math.pi, n, endpoint=False); s, co = math.sin(math.radians(nick)), math.cos(math.radians(nick)); return [(c[0] + rx * math.cos(t), c[1] + ry * math.sin(t) * co, c[2] + ry * math.sin(t) * s) for t in a]
gurt = lambda weg, zu, breite=.024, **k: riemen(K, weg, breite * GK, LEDER, namen, zu=zu, fein=3, abstand=.005, dick=.004, band=0, flach=.3, straff=10, **k)
NR = ring(kr(0, .345, -.034), .070 * GK, .090 * GK, KW + 2, 14); GR_ = [kr(.072, .060, -.120), kr(.078, .015, -.060), kr(.070, -.012, .020), kr(.036, -.030, .070), kr(-.036, -.030, .070), kr(-.070, -.012, .020), kr(-.078, .015, -.060), kr(-.072, .060, -.120), kr(0, .075, -.175)]
N['zub_halfter'] = zusammen(gurt(NR, True), gurt(GR_, True), *[gurt([kr(.060 * s, .340, -.040), kr(.066 * s, .240, -.052), kr(.072 * s, .150, -.070), kr(.076 * s, .055, -.085)], False) for s in (1, -1)])

GANG['ketten'] = [dict(knochen=['Schwanz1', 'Schwanz2', 'Schwanz3'], schwing=dict(winkel=[3, 8, 0], takt=.16, welle=.8), weich=.7, zucken=dict(winkel=[6, 34, 0], alle=5, dauer=1.), bei=dict(Trab=[[14, 0, 0], [8, 0, 0], [2, 0, 0]], Galopp=[[32, 0, 0], [18, 0, 0], [6, 0, 0]]))] + [
    dict(knochen=['Ohr' + e, 'Ohr' + e + '2'], schwing=dict(winkel=[2, 4 * s, 3 * s], takt=.12, welle=.3), zucken=dict(winkel=[10, 26 * s, 10 * s], alle=3.5, dauer=.32), bei=dict(Galopp=[[-26, 0, 0], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))]
GANG['musse'] = dict(Stehen=4, Umsehen=2, Grasen=6, Liegen=.3, Schnuppern=1); QU = ['Eigene Modellierung (scripts/blender/tiere_pferd.py), keine fremden Dateien; Maße nach gemeinfreien Fotos (iNaturalist, CC0)']
glb(f'{ZIEL}/{ART}.glb', N, KN)
plan = dict(art=ART, name='Esel' if ESEL else 'Pferd', glb=f'{ART}.glb', masse=MASSE, stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, rauh=.88 if ESEL else .62, gang=GANG, gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, zubehoer=dict(halfter='Halfter'), quellen=QU)
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':')))
for f in sorted(os.listdir(ZIEL), key=lambda f: f.endswith('.json')):
    if f.endswith(('.webp', '.glb', '.json')): shutil.copyfile(f'{ZIEL}/{f}', f'{FERTIG}/{f}')
sag('fertig')
