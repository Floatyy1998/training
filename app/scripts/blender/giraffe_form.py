# Körperform der Netzgiraffe (Hornspitzen 4,9 m). Maße aus Seitenansichten abgenommen. f = vorn, z = oben
import numpy as np
from elefant_lib import *

# Kopf in eigenen Achsen: a = vom Hinterhaupt zum Maul, h = nach oben. Lage und Neigung am Hals
KO, KW = np.array([1.40, 4.33]), np.radians(-33)
def k2(a, h): return KO[0] + a * np.cos(KW) - h * np.sin(KW), KO[1] + a * np.sin(KW) + h * np.cos(KW)
def kz(l, **k): return Zug([(*k2(a, (o + u) / 2), b, (o - u) / 2, (o - u) / 2) for a, o, u, b in l], **k)   # Stützen: a, Oberkante, Unterkante, halbe Breite
def ke(x, a, h, r, kipp=0, **k): f, z = k2(a, h); return Ei((x, f, z), r, kipp=np.degrees(KW) + kipp, **k)
def kr(l, **k): return Rohr([(x, *k2(a, h), p, q) for x, a, h, p, q in l], **k)

# Kopf nach einer Seitenaufnahme abgemessen: hohe Stirn, tiefer Kieferwinkel, schmale Nase, volle Oberlippe, kurze Maulspalte
AUGE_K = (.096, .232, .030); AUGE_R = .036
AUGE = (AUGE_K[0], *k2(*AUGE_K[1:]))
KOPF = [(-.03, .040, -.120, .072), (.03, .072, -.150, .086), (.08, .118, -.168, .097), (.15, .146, -.172, .104), (.22, .158, -.168, .102), (.285, .156, -.154, .083), (.34, .136, -.136, .070), (.40, .110, -.112, .063), (.48, .087, -.070, .056), (.55, .073, -.040, .057), (.61, .064, -.034, .060), (.655, .040, -.034, .056), (.690, .012, -.026, .042)]
KIEFER = [(.24, -.05, -.158, .070), (.34, -.055, -.140, .062), (.42, -.040, -.114, .046), (.50, -.022, -.082, .042), (.56, -.012, -.070, .043), (.61, -.008, -.077, .047), (.645, -.008, -.072, .043), (.672, -.012, -.056, .028)]   # Unterkiefer mit Unterlippe
def spalt(a): return -.034 + .004 * stufe(a, .60, .68) - .006 * np.exp(-((a - .60) / .025)**2)   # Höhe der Maulspalte
MAUL_A = .572   # Mundwinkel
HORN = [(.052, .108, .128, .044, .050), (.057, .080, .180, .0315, .035), (.063, .049, .226, .0265, .0285), (.068, .025, .258, .0285, .0300), (.070, .015, .276, .0270, .0280), (.0705, .010, .287, .0205, .0215), (.0708, .008, .293, .0110, .0115)]
OHR_A, OHR_E = np.array([.074, .034, .004]), np.array([.250, -.040, .056])
HALS = [(.40, 2.36, .25, .44, .40), (.62, 2.66, .20, .33, .35), (.82, 3.00, .152, .235, .265), (1.00, 3.38, .122, .175, .195), (1.16, 3.76, .104, .143, .155), (1.30, 4.10, .094, .122, .130), (1.40, 4.31, .088, .108, .112)]
VORN = [(.50, 2.30, .115, .22, .22, .175), (.50, 1.98, .100, .165, .175, .180), (.475, 1.66, .083, .112, .118, .178), (.480, 1.32, .066, .080, .085, .172), (.492, 1.10, .064, .072, .074, .168), (.496, 1.00, .064, .074, .070, .166), (.492, .88, .052, .056, .058, .164), (.490, .62, .044, .046, .052, .162), (.492, .36, .047, .049, .058, .160), (.498, .235, .056, .060, .064, .160), (.530, .150, .054, .056, .058, .160), (.555, .090, .066, .078, .070, .160), (.570, .035, .073, .104, .084, .160), (.572, .0, .074, .110, .086, .160)]
HINTEN = [(-.56, 2.10, .13, .30, .28, .15), (-.55, 1.82, .125, .25, .27, .17), (-.55, 1.55, .100, .165, .200, .180), (-.62, 1.32, .076, .100, .125, .178), (-.71, 1.12, .062, .074, .090, .174), (-.745, 1.03, .059, .072, .082, .172), (-.745, .90, .049, .056, .062, .170), (-.735, .64, .043, .047, .052, .168), (-.73, .38, .046, .050, .058, .166), (-.722, .245, .055, .061, .063, .166), (-.692, .155, .053, .056, .058, .166), (-.668, .092, .064, .078, .070, .166), (-.655, .035, .071, .104, .082, .166), (-.653, .0, .072, .108, .084, .166)]
# Stehmähne vom Genick bis zum Widerrist: fester Kern, die Haare kommen als Karten dazu
MAEHNE = [(.40, 2.905, .010, .020, .05), (.50, 2.965, .012, .088, .05), (.68, 3.10, .013, .094, .05), (.86, 3.345, .013, .092, .05), (.97, 3.56, .013, .090, .05), (1.07, 3.78, .012, .086, .05), (1.17, 4.00, .012, .080, .05), (1.225, 4.135, .0115, .068, .05), (1.27, 4.235, .011, .055, .05), (1.31, 4.315, .010, .040, .05), (1.345, 4.365, .009, .026, .05), (1.375, 4.392, .008, .012, .05)]   # läuft am Genick flach aus: Oberkante gemessen mit profil.py, kein Buckel mehr
SCHWANZ = [(0, -.74, 2.20, .048, .055), (0, -.845, 2.05, .034, .040), (0, -.885, 1.80, .021, .024), (0, -.89, 1.50, .015, .017), (0, -.885, 1.28, .013, .014), (0, -.88, 1.20, .006, .007)]

def ohr_lage(X, F, Z):
    """Ohr als hohle Blattform: Achse von A nach E, quer gewölbt, Öffnung nach vorn"""
    X = np.abs(X); A = np.array([OHR_A[0], *k2(*OHR_A[1:])]); E = np.array([OHR_E[0], *k2(*OHR_E[1:])]); T = E - A; L = np.linalg.norm(T); T /= L; N = np.array([.35, .90, -.05]); N -= (N @ T) * T; N /= np.linalg.norm(N); B = np.cross(N, T)
    p = np.stack([X - A[0], F - A[1], Z - A[2]], -1); t, b, n = p @ T, p @ B, p @ N; s = np.clip(t / L, 0, 1); br = .043 * np.sqrt(np.clip(np.sin(np.pi * np.clip(.13 + .87 * s, 0, 1)**.82), 0, 1)) + .004
    return s, b / br, t, b, n, br, L
def ohr(X, F, Z):
    s, q, t, b, n, br, L = ohr_lage(X, F, Z); q = np.clip(q, -1.3, 1.3); hohl = -(.032 * (1 - s) + .008) * (1 - q * q) ; aussen = np.maximum(np.abs(b) - br, np.maximum(t - L, -t - .02))
    return smax(aussen, np.abs(n - hohl) * .85 - (.0110 - .0035 * s), .009)

def kiefer_zug(): return kz(KIEFER, k=.03, cap=.7)
def auge_offen(): return ke(AUGE_K[0] + .034, AUGE_K[1] + .002, AUGE_K[2] - .0070, (.030, .0430, .0182), kipp=17, k=.008, minus=True)
def nuestern(): return [ke(.040, .594, .057, (.0140, .0265, .0090), kipp=-24, k=.008, minus=True), ke(.028, .608, .044, (.012, .017, .0080), kipp=-28, k=.006, minus=True)]
def form():
    rumpf = Zug([(-.70, 2.06, .16, .17, .22), (-.55, 2.07, .235, .32, .31), (-.35, 2.12, .275, .42, .42), (-.10, 2.18, .325, .45, .52), (.14, 2.24, .335, .50, .52), (.34, 2.32, .290, .58, .52), (.52, 2.38, .235, .52, .46), (.66, 2.34, .175, .36, .34), (.76, 2.30, .11, .20, .22)], k=.06, cap=.7)
    grat = Zug([(-.62, 2.33, .05, .055, .12), (-.44, 2.45, .065, .075, .15), (-.20, 2.53, .07, .075, .15), (.04, 2.61, .07, .075, .15), (.22, 2.76, .065, .085, .15), (.34, 2.86, .06, .080, .15), (.50, 2.94, .055, .070, .15)], k=.10)
    t = [rumpf, grat, Zug(HALS, k=.09),
         # Halsmuskeln und Nackenband
         Rohr([(.055, .55, 2.62, .11, .15), (.060, .80, 3.05, .070, .10), (.050, 1.02, 3.50, .050, .070), (.040, 1.22, 3.96, .040, .055)], k=.09), Zug([(.36, 2.88, .035, .05, .1), (.62, 3.03, .040, .05, .1), (.86, 3.34, .035, .045, .1), (1.06, 3.76, .030, .040, .1), (1.24, 4.18, .030, .035, .1)], k=.07),
         Zug(MAEHNE, k=.022),
         # Schulterblatt, Bug, Oberarm, Brustbein
         Ei((.165, .43, 2.42), (.080, .20, .42), kipp=-14, k=.17), Ei((.165, .62, 2.12), (.085, .15, .21), kipp=-10, k=.17), Ei((.175, .44, 1.96), (.075, .17, .24), kipp=28, k=.15), Ei((.0, .60, 2.04), (.15, .14, .24), k=.18, paar=False),
         # Hüfthöcker, Kruppe, Keule, Kniefalte
         Ei((.195, -.30, 2.345), (.060, .11, .08), k=.17), Ei((.14, -.58, 2.20), (.11, .20, .20), kipp=-25, k=.18), Ei((.165, -.60, 1.84), (.095, .23, .36), kipp=-8, k=.17), Ei((.165, -.38, 1.72), (.075, .14, .20), kipp=30, k=.17),
         Zug(VORN, k=.09, paar=True), Zug(HINTEN, k=.09, paar=True),
         # Vorderfußwurzel, Fersenhöcker, Sehnen
         Ei((.166, .528, 1.02), (.052, .042, .085), k=.03), Ei((.172, -.812, 1.075), (.026, .030, .075), kipp=12, k=.035), Ei((.166, .443, .97), (.026, .024, .05), k=.03), Ei((.160, .438, .215), (.034, .020, .026), k=.02), Ei((.166, -.782, .225), (.034, .020, .026), k=.02),
         Rohr(SCHWANZ, k=.05, paar=False),
         # Kopf: Schädel, Gesicht, Maul
         kz(KOPF, k=.05, cap=.6),
         # Stirnhöcker, Brauenwulst, Jochbein, Kaumuskel, Nasenrücken
         ke(.0, .262, .126, (.040, .046, .034), k=.06, paar=False), ke(.0, .190, .100, (.086, .100, .044), k=.06, paar=False), ke(.092, .206, .078, (.032, .060, .026), kipp=14, k=.055), ke(.060, .320, -.010, (.021, .135, .030), kipp=2, k=.07), ke(.062, .140, -.080, (.036, .095, .080), kipp=8, k=.06),
         ke(.0, .47, .062, (.032, .13, .026), k=.04, paar=False),
         # Oberlippe: vorn rund und voll, Nüsternwulst
         ke(.0, .655, .002, (.050, .036, .034), k=.03, paar=False), ke(.028, .640, -.012, (.032, .040, .024), k=.025), ke(.034, .592, .046, (.024, .046, .026), kipp=-8, k=.022),
         *nuestern(),
         kr(HORN, k=.040), Rohr([(.060, *k2(.050, -.012), .032, .036), (.098, *k2(.024, .010), .020, .024)], k=.045),
         ke(.041, .500, -.006, (.0205, .036, .026), k=.022),   # Delle hinter dem Mundwinkel füllen
         # Lider: Wulst, darin die mandelförmige Öffnung, dahinter die Höhle für den Augapfel
         ke(AUGE_K[0] - .002, AUGE_K[1], AUGE_K[2] + .006, (.0405, .058, .046), kipp=10, k=.022), auge_offen(), ke(*AUGE_K, (AUGE_R + .0008,) * 3, k=.003, minus=True)]
    kiefer = kiefer_zug()
    e = Eigen(ohr, (0, 1.05, 4.15), (.33, 1.62, 4.62), k=.018); e.paar = True; t.append(e)
    def nach(X, F, Z, d):
        # Zehenspalt der Hufe, flache Sohle
        P = np.stack([X, F, Z], 1); sp = np.where(F > 0, .160, .166); fz = np.where(F > 0, .60, -.625); g = np.maximum(np.abs(np.abs(X) - sp) - .0045 * stufe(-Z, -.13, -.02), 0) + 1.0 * np.maximum(Z - .11, 0) + .8 * np.maximum(fz - F, 0)
        d = smax(d, .006 - g, .012)
        # Unterkiefer: hinten weich mit dem Kopf verschmolzen, vor dem Mundwinkel nur noch angelegt, so entsteht die Lippenlinie von selbst
        c, sn = np.cos(KW), np.sin(KW); a, h = (F - KO[0]) * c + (Z - KO[1]) * sn, -(F - KO[0]) * sn + (Z - KO[1]) * c; q = np.nonzero((a > .12) & (a < .80) & (h > -.26) & (h < .06) & (Z > 3.5) & (np.abs(X) < .2))[0]
        if len(q):
            j, aq = kiefer.abstand(X[q], F[q], Z[q]), a[q]; kv = .0055 + .055 * stufe(-aq, -MAUL_A - .004, -MAUL_A + .075); o = d[q]; hh = np.maximum(kv - np.abs(o - j), 0) / kv; d = d.copy(); d[q] = np.minimum(o, j) - hh * hh * kv * .25
        return smax(d + .004 * rauschen(P * 5.) * stufe(Z, .5, 1.2), -Z, .02)
    return Form(t, nach)
MASS = 1.075   # Endgröße: Hornspitzen 4,9 m, Schulter 3,2 m
KASTEN = ((0, -2.12, -.02), (.36, .95, 4.72))
KOPFKASTEN = ((0, -2.16, 3.70), (.36, -1.0, 4.74))
NAH = {'kopf': ((6, -1.70, 4.28), (0, -1.70, 4.28), .98), 'kopfvorn': ((0, -7, 3.6), (0, -1.70, 4.25), .98), 'kopfschraeg': ((3.6, -5, 3.9), (0, -1.68, 4.26), .98), 'fuss': ((3, -3, .7), (0, 0, .3), 1.8)}
