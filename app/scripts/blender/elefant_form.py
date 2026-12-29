# Körperform des Afrikanischen Elefanten (Schulter 3,0 m). Maße aus Seitenansichten abgenommen. f = vorn, z = oben
import numpy as np
from elefant_lib import *

OHR = np.array([(1.225, 2.76), (1.31, 2.52), (1.42, 2.25), (1.505, 1.98), (1.555, 1.78), (1.515, 1.645), (1.345, 1.595), (1.12, 1.67), (.90, 1.79), (.64, 1.93), (.44, 2.13), (.37, 2.40), (.46, 2.66), (.66, 2.85), (.90, 2.93), (1.10, 2.89)])
def _glatt(P, n):
    m = len(P); t = np.linspace(0, m, n, endpoint=False); i = t.astype(int); u = (t - i)[:, None]; g = lambda k: P[(i + k) % m]
    return .5 * (2 * g(0) + (g(1) - g(-1)) * u + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * u**2 + (-g(-1) + 3 * g(0) - 3 * g(1) + g(2)) * u**3)
OHR_RAND = _glatt(OHR, 90)
_m = OHR_RAND.mean(0); _w = np.arange(90) / 90 * 2 * np.pi; _r = OHR_RAND - _m; OHR_RAND = _m + _r * (1 + (.018 * np.sin(_w * 9 + .6) + .009 * np.sin(_w * 17 + 2) + .003 * np.sin(_w * 29)) * stufe(-OHR_RAND[:, 1], -2.75, -2.2))[:, None]   # Rand leicht ausgebuchtet, wie eingerissen und verheilt
def umriss(F, Z, R=OHR_RAND):
    """Abstand zum Umriss in der Ebene, innen negativ"""
    d = np.full(F.shape, 1e9, F32); s = np.ones(F.shape, F32); n = len(R)
    for i in range(n):
        a, b = R[i], R[i - 1]; e = b - a; wx, wy = F - a[0], Z - a[1]; t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wx - e[0] * t)**2 + (wy - e[1] * t)**2)
        c1, c2, c3 = Z >= a[1], Z < b[1], e[0] * wy > e[1] * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
_BREIT = None   # halbe Körperbreite über (f, z), damit das Ohr überall frei vor dem Körper steht
def breite_messen(koerper):
    global _BREIT
    f, z, x = np.arange(.24, 1.72, .02, dtype=F32), np.arange(1.42, 3.08, .02, dtype=F32), np.arange(0, .92, .01, dtype=F32); A, B, C = np.meshgrid(f, z, x, indexing='ij'); d = koerper(np.stack([C.ravel(), -A.ravel(), B.ravel()], 1)).reshape(A.shape); inn = d < 0; i = np.where(inn.any(2), len(x) - 1 - np.argmax(inn[:, :, ::-1], 2), 0); w = np.where(inn.any(2), x[i], 0).astype(F32)
    g = np.pad(w, 2, mode='edge'); w = np.max([g[a:a + w.shape[0], b:b + w.shape[1]] for a in range(5) for b in range(5)], 0)   # größter Wert der Umgebung, dann weichzeichnen: nie schmaler als der Körper
    for _ in range(3): g = np.pad(w, 2, mode='edge'); w = np.mean([g[a:a + w.shape[0], b:b + w.shape[1]] for a in range(5) for b in range(5)], 0)
    _BREIT = w.astype(F32)
def breite(F, Z):
    if _BREIT is None: return np.zeros(np.shape(F), F32)
    a, b = np.clip((F - .24) / .02, 0, _BREIT.shape[0] - 1.001), np.clip((Z - 1.42) / .02, 0, _BREIT.shape[1] - 1.001); i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; return (_BREIT[i, j] * (1 - u) + _BREIT[i + 1, j] * u) * (1 - v) + (_BREIT[i, j + 1] * (1 - u) + _BREIT[i + 1, j + 1] * u) * v
def ohr_ansatz(Z): return 1.565 - .345 * np.clip((Z - 1.95) / .93, -.35, 1.05)
def ohr_flaeche(F, Z):
    """seitliche Lage der Ohrfläche: vom Ansatz am Schädel schräg nach hinten außen, gewölbt, Falten strahlen vom Ansatz aus, Rand wellig, oben umgelegt"""
    h = np.maximum(ohr_ansatz(Z) - F, -.1); q = stufe(h, .02, .30); x = .315 + .06 * stufe(-Z, -2.5, -1.9) + .47 * h + .075 * np.sin(np.clip(h / 1.1, 0, 1) * np.pi)
    w = np.arctan2(Z - 2.35, h + .25); x = x + q * (.020 * np.sin(w * 9 + 1.3) + .012 * np.sin(w * 17 + F * 4)) * stufe(h, .1, .8) - .17 * stufe(Z, 2.55, 2.96) * q
    x = x + .09 * stufe(-Z, -2.05, -1.62) * q + .026 * np.sin(Z * 12 + 1) * stufe(h, .55, 1.05) + (.024 * np.sin(F * 13 + .5) + .010 * np.sin(F * 27)) * stufe(-Z, -2.08, -1.72) * q
    return -smin(-x, -(breite(F, Z) - .040 + .105 * stufe(h, .02, .24)), .05)   # am Ansatz im Körper, danach mit Luft davor
def ohr(X, F, Z):
    X = np.abs(X); w = np.abs(X - ohr_flaeche(F, Z)) * .86; d = umriss(F, Z); h = ohr_ansatz(Z) - F
    return smax(d + .010, w - (.032 - .018 * stufe(h, .0, .55)), .022)

AUGE = (.318, 1.885, 2.315); AUGE_R = .038
def auge_offen(): return Ei((AUGE[0] + .037, AUGE[1] + .003, AUGE[2] - .0065), (.034, .0425, .0228), kipp=-5, k=.010, minus=True)
KIEFER = [(1.38, 2.10, .25, .22, .26), (1.53, 1.94, .215, .19, .240), (1.65, 1.82, .172, .16, .195), (1.738, 1.725, .132, .120, .150), (1.795, 1.640, .098, .086, .108), (1.826, 1.578, .074, .062, .072), (1.834, 1.548, .066, .056, .054), (1.836, 1.526, .056, .048, .038), (1.836, 1.512, .038, .034, .018)]   # Unterkiefer mit hängender Unterlippe, vorn schmal und weich gerundet
def kiefer_zug(): return Zug(KIEFER, k=.07)
STOSS = [(.205, 1.985, 1.86, .066, .066), (.228, 2.07, 1.62, .064, .064), (.250, 2.22, 1.42, .058, .058), (.252, 2.42, 1.315, .047, .047), (.238, 2.60, 1.31, .032, .032), (.222, 2.72, 1.35, .010, .010)]
RUESSEL = [(1.86, 2.62, .27, .20, .30), (1.96, 2.33, .232, .22, .30), (2.05, 2.02, .205, .205, .25), (2.10, 1.75, .182, .190, .195), (2.135, 1.48, .160, .170, .165), (2.155, 1.19, .140, .150, .148), (2.155, .88, .120, .130, .130), (2.135, .62, .104, .112, .110), (2.10, .42, .090, .098, .094), (2.06, .29, .078, .084, .080), (2.035, .235, .066, .070, .064)]
VORN = [(.84, 1.95, .20, .32, .34, .42), (.80, 1.52, .190, .27, .30, .42), (.84, 1.12, .162, .20, .215, .405), (.895, .80, .148, .174, .176, .395), (.925, .56, .146, .165, .168, .390), (.935, .34, .150, .160, .165, .386), (.945, .17, .178, .192, .185, .385), (.95, .05, .203, .225, .205, .385), (.95, .0, .203, .225, .205, .385)]
HINTEN = [(-.92, 1.98, .24, .46, .44, .38), (-.90, 1.62, .245, .42, .47, .40), (-.88, 1.32, .215, .32, .40, .405), (-.90, 1.05, .178, .225, .285, .395), (-.95, .80, .152, .168, .195, .382), (-1.005, .56, .138, .148, .155, .370), (-1.015, .33, .142, .148, .152, .363), (-1.00, .15, .168, .195, .175, .360), (-.985, .04, .183, .235, .190, .360), (-.985, .0, .183, .235, .190, .360)]
SCHWANZ = [(0, -1.36, 2.24, .075, .08), (0, -1.545, 1.97, .052, .058), (0, -1.62, 1.60, .038, .044), (0, -1.635, 1.28, .028, .030), (0, -1.63, 1.02, .020, .024), (0, -1.625, .93, .010, .014)]

def naegel():
    out = []
    for (cf, cx, ra, rb), wi in (((.95, .385, .205, .228), (-62, -24, 12, 48, 82)), ((-.985, .360, .185, .238), (-50, -14, 22, 56))):
        for w in wi:
            a = np.radians(w); out.append(Ei((cx + np.sin(a) * ra * 1.0, cf + np.cos(a) * rb * 1.0, .062), (.043, .020, .052), dreh=-w, k=.010))
    return out

def form():
    rumpf = Zug([(-1.36, 1.93, .36, .36, .46), (-1.18, 1.94, .50, .62, .60), (-.90, 1.95, .61, .83, .77), (-.50, 1.98, .69, .92, .89), (0, 1.95, .73, .86, .83), (.40, 2.02, .66, .88, .78), (.80, 2.12, .55, .87, .74), (1.12, 2.28, .47, .68, .66), (1.42, 2.44, .41, .48, .54), (1.60, 2.50, .34, .38, .46)], k=.10, cap=.45)
    grat = Zug([(-1.30, 2.30, .12, .12, .3), (-.90, 2.62, .16, .185, .3), (-.50, 2.75, .18, .175, .3), (0, 2.68, .17, .155, .3), (.45, 2.76, .17, .175, .3), (.80, 2.84, .18, .175, .3), (1.10, 2.82, .16, .155, .3), (1.40, 2.76, .15, .14, .25)], k=.16, cap=.8)
    t = [rumpf, grat,
         # Schulterblatt, Schulter, Oberarm
         Ei((.36, .72, 2.30), (.17, .32, .52), kipp=-16, k=.24), Ei((.43, 1.02, 1.92), (.17, .27, .34), kipp=-10, k=.14), Ei((.42, .60, 1.66), (.17, .26, .42), kipp=22, k=.14), Ei((0, 1.08, 1.66), (.34, .22, .28), k=.18, paar=False),
         # Hüfthöcker, Becken, Keule, Kniefalte
         Ei((.42, -.42, 2.52), (.14, .18, .15), k=.26), Ei((.36, -1.06, 2.18), (.20, .28, .34), kipp=-30, k=.26), Ei((.44, -.60, 1.46), (.12, .22, .28), kipp=30, k=.20),
         Zug(VORN, k=.13, paar=True), Zug(HINTEN, k=.13, paar=True),
         # Handwurzel und Ferse
         Ei((.392, .955, .62), (.135, .11, .13), k=.07), Ei((.372, -1.085, .56), (.10, .09, .13), k=.07),
         # Schädel: Stirn, Scheitel, Schläfe, Jochbein, Wange
         Ei((0, 1.70, 2.53), (.33, .43, .41), kipp=-12, k=.10, paar=False), Ei((.17, 1.62, 2.68), (.20, .28, .235), k=.12), Ei((0, 1.92, 2.52), (.235, .24, .30), kipp=-20, k=.12, paar=False), Ei((.235, 1.72, 2.20), (.13, .30, .26), kipp=-30, k=.12), Ei((.262, 1.865, 2.412), (.090, .145, .055), kipp=-24, k=.07), Ei((.262, 1.775, 2.36), (.072, .06, .12), kipp=18, k=.07),
         Zug(RUESSEL, k=.09),
         # Stoßzahnscheiden, Oberlippe, Unterkiefer, Unterlippe
         Rohr([(.145, 1.86, 2.28, .120, .13), (.188, 1.96, 2.00, .116, .118), (.215, 2.035, 1.755, .098, .098)], k=.09), Ei((.165, 1.88, 1.88), (.115, .14, .14), kipp=-35, k=.08), Ei((.15, 1.68, 1.98), (.13, .17, .18), kipp=-35, k=.10),
         # Schläfengrube, Grube hinter dem Auge
         Ei((.366, 1.64, 2.50), (.045, .15, .16), k=.13, minus=True), Ei((.364, 1.70, 2.20), (.035, .06, .15), kipp=-18, k=.07, minus=True),
         # Lider, Augapfelhöhle
         Ei((AUGE[0] - .004, AUGE[1], AUGE[2] + .012), (.050, .082, .064), k=.035), Ei((AUGE[0] - .010, AUGE[1] - .010, AUGE[2] - .066), (.044, .076, .032), kipp=-10, k=.035), auge_offen(), Ei(AUGE, (AUGE_R + .001,) * 3, k=.004, minus=True),
         Eigen(ohr, (0, .30, 1.52), (1.15, 1.74, 3.10), k=.045),
         Rohr(SCHWANZ, k=.09, paar=False), *naegel(),
         # Rüsselfinger und Nasenlöcher
         Ei((0, 2.10, .215), (.034, .030, .045), kipp=24, k=.03, paar=False), Ei((0, 1.985, .235), (.045, .026, .032), k=.025, paar=False), Ei((.026, 2.04, .205), (.019, .024, .075), k=.012, minus=True)]
    t[t.index(next(x for x in t if isinstance(x, Eigen)))].paar = True
    breite_messen(Form([x for x in t if not isinstance(x, Eigen)], None)); kiefer = kiefer_zug()
    def nach(X, F, Z, d):
        # Unterkiefer: hinten verschmolzen, vorn liegt die Unterlippe frei hinter den Stoßzahnscheiden, dadurch ist der Mund zu sehen
        q = np.nonzero((F > 1.0) & (F < 2.1) & (Z > 1.3) & (Z < 2.6) & (np.abs(X) < .5))[0]
        if len(q): j = kiefer.abstand(X[q], F[q], Z[q]); kv = .012 + .10 * stufe(-F[q], -1.79, -1.62); o = d[q]; hh = np.maximum(kv - np.abs(o - j), 0) / kv; d = d.copy(); d[q] = np.minimum(o, j) - hh * hh * kv * .25
        P = np.stack([X, F, Z], 1); haut = .010 * rauschen(P * 2.6) + .006 * rauschen(P * 6.1, 3)
        return smax(d + haut * stufe(Z, .15, .6), -Z, .035)
    return Form(t, nach)
MASS = 1.0
KOPFKASTEN = ((0, -2.40, .18), (1.15, -.10, 3.12))
NAH = {'kopf': ((8, -1.55, 2.2), (0, -1.55, 2.2), 2.0), 'kopfschraeg': ((5, -6.4, 2.1), (0, -1.6, 2.15), 2.2), 'kopfvorn': ((0, -8, 2.0), (0, -1.6, 2.15), 2.2), 'fuss': ((3, -4, .9), (0, 0, .35), 2.8)}
KASTEN = ((0, -2.35, -.02), (1.15, 1.80, 3.12))
