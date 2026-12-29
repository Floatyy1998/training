# Afrikanischer Elefant: Netzstufen, Skelett, Haut, Wimpern, Schwanzquaste, Halsband, Bewegungsplan.
# blender -b --factory-startup -P elefant_bau.py -- [schnell]   schreibt nach public/models/tiere/elefant*
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elefant_tier import *
import elefant_form as E
A = args(); KOPF = 'kopf' in A; SCHNELL = 'schnell' in A or KOPF; ZIEL = os.environ.get('TIER_AUS') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'models', 'tiere')); ART = 'elefant-kopf' if KOPF else 'elefant'   # kopf: nur Kopf, Ohren und Brust, zum schnellen Prüfen
bpy.ops.wm.read_factory_settings(use_empty=True); F = E.form()

# ---------- Knochen: Name, Eltern, (x, f, z) ----------
R_Z = [2.16, 1.96, 1.76, 1.56, 1.36, 1.16, .96, .77, .59, .42]; RZ = Zug(E.RUESSEL, k=.09); r_ort = lambda z: (0, float(np.interp(-z, -RZ.C[:, 1], RZ.C[:, 0])), z)
KN = [('Becken', None, (0, -1.0, 2.02)), ('Ruecken', 'Becken', (0, -.40, 2.12)), ('Brust', 'Ruecken', (0, .34, 2.12)), ('Hals1', 'Brust', (0, 1.06, 2.26)), ('Hals2', 'Hals1', (0, 1.26, 2.36)), ('Kopf', 'Hals2', (0, 1.44, 2.42)), ('Kiefer', 'Kopf', (0, 1.56, 2.14))]
KN += [('Ruessel%d' % (i + 1), 'Ruessel%d' % i if i else 'Kopf', r_ort(z)) for i, z in enumerate(R_Z)]
def ohr_ort(h, z): f = float(E.ohr_ansatz(np.float32(z))) - h; return (float(E.ohr_flaeche(np.float32(f), np.float32(z))), f, z)
SW = [(0, -1.40, 2.20), (0, -1.53, 1.98), (0, -1.60, 1.72), (0, -1.625, 1.45), (0, -1.63, 1.20)]; KN += [('Schwanz%d' % (i + 1), 'Schwanz%d' % i if i else 'Becken', p) for i, p in enumerate(SW)]
for e, s in (('L', 1), ('R', -1)):
    m = lambda p: (p[0] * s, p[1], p[2])
    KN += [('Ohr' + e, 'Kopf', m(ohr_ort(.02, 2.38))), ('Ohr' + e + '1', 'Ohr' + e, m(ohr_ort(.36, 2.36))), ('Ohr' + e + '2', 'Ohr' + e + '1', m(ohr_ort(.74, 2.34)))]
    KN += [('Schulter' + e, 'Brust', m((.32, .66, 2.72))), ('Oberarm' + e, 'Schulter' + e, m((.42, 1.04, 1.90))), ('Unterarm' + e, 'Oberarm' + e, m((.412, .665, 1.43))), ('Mittelhand' + e, 'Unterarm' + e, m((.392, .915, .61))), ('ZehenV' + e, 'Mittelhand' + e, m((.386, .945, .20)))]
    KN += [('Oberschenkel' + e, 'Becken', m((.37, -1.08, 1.88))), ('Unterschenkel' + e, 'Oberschenkel' + e, m((.402, -.675, 1.18))), ('Mittelfuss' + e, 'Unterschenkel' + e, m((.370, -1.075, .56))), ('ZehenH' + e, 'Mittelfuss' + e, m((.360, -1.00, .20)))]
nr = {k[0]: i for i, k in enumerate(KN)}

# ---------- Gewichte ----------
V, H = Zug(E.VORN, paar=True), Zug(E.HINTEN, paar=True); SR = Rohr(E.SCHWANZ, paar=False); OHR = Eigen(E.ohr, (0, .30, 1.52), (1.15, 1.74, 3.10))
rumpf = Zug([(-1.36, 1.93, .36, .36, .46), (-.90, 1.95, .61, .83, .77), (0, 1.95, .73, .86, .83), (.80, 2.12, .55, .87, .74), (1.12, 2.28, .47, .68, .66), (1.42, 2.44, .41, .48, .54), (1.60, 2.50, .34, .38, .46)])
kopf = [Ei((0, 1.72, 2.46), (.35, .46, .46), kipp=-12, paar=False), Rohr([(.155, 1.86, 2.28, .13, .13), (.215, 2.035, 1.755, .10, .10)])]; kiefer = E.kiefer_zug(); LID = E.auge_offen()
def seite(k):   # feste Mischung, links und rechts getrennt
    def f(P, nr):
        W = np.zeros((len(P), len(nr)), F32)
        for n, g in k:
            if n in nr: W[:, nr[n]] += g
            else: W[:, nr[n + 'L']] += g * (P[:, 0] >= 0); W[:, nr[n + 'R']] += g * (P[:, 0] < 0)
        return W
    return f
def ohrw(P, nr):
    h = E.ohr_ansatz(P[:, 2]) + P[:, 1]; a, b, c = stufe(h, -.03, .06), stufe(h, .26, .46), stufe(h, .60, .86); W = np.zeros((len(P), len(nr)), F32); W[:, nr['Kopf']] = 1 - a
    for e, m in (('L', P[:, 0] >= 0), ('R', P[:, 0] < 0)): W[:, nr['Ohr' + e]] = a * (1 - b) * m; W[:, nr['Ohr' + e + '1']] = b * (1 - c) * m; W[:, nr['Ohr' + e + '2']] = c * m
    return W
GRUPPEN = [([rumpf], Kette(rumpf, [('Becken', None, 0), ('Ruecken', (0, -.42, 2), .34), ('Brust', (0, .34, 2), .34), ('Hals1', (0, 1.08, 2.27), .14), ('Hals2', (0, 1.28, 2.37), .10), ('Kopf', (0, 1.46, 2.45), .09)], False), 0),
    ([Ei((.36, .72, 2.30), (.15, .28, .46), kipp=-16)], seite([('Schulter', .55), ('Brust', .45)]), .0), ([Ei((.36, -1.06, 2.10), (.18, .26, .36), kipp=-30)], seite([('Oberschenkel', .45), ('Becken', .55)]), .0),
    ([V], Kette(V, [('Schulter', None, 0), ('Oberarm', (0, .83, 1.84), .20), ('Unterarm', (0, .81, 1.42), .17), ('Mittelhand', (0, .915, .61), .10), ('ZehenV', (0, .944, .20), .055)]), .01), ([H], Kette(H, [('Oberschenkel', None, 0), ('Unterschenkel', (0, -.89, 1.17), .17), ('Mittelfuss', (0, -1.005, .55), .10), ('ZehenH', (0, -1.005, .20), .055)]), .01),
    (kopf, seite([('Kopf', 1)]), .015), ([kiefer], seite([('Kiefer', 1)]), .0), ([RZ], Kette(RZ, [('Kopf', None, 0)] + [('Ruessel%d' % (i + 1), r_ort(z), .105 - .004 * i) for i, z in enumerate(R_Z)], False), .02), ([OHR], ohrw, .03), ([SR], Kette(SR, [('Becken', None, 0)] + [('Schwanz%d' % (i + 1), p, .07) for i, p in enumerate(SW)], False), .02)]
def gew_netz(m):
    j, w = gewichte(GRUPPEN, m['p'], m['tri'], m['gr'], KN, .06, 3); k = m['art'] > 0; j[k] = 0; w[k] = 0; j[k, 0] = nr['Kopf']; w[k, 0] = 1; m['j'], m['w'] = j, w; m['c'] = np.tile(np.array([0, .5, .5, .5], F32), (len(m['p']), 1))

# ---------- Netze ----------
kopfn = lambda P: np.maximum(stufe(-P[:, 1], 1.50, 1.75), .55 * stufe(-P[:, 2], -.34, -.18))
def wichtig(P):
    f, z, x = -P[:, 1], P[:, 2], np.abs(P[:, 0]); oh = stufe(-teilweise(lambda s: E.ohr(x[s], f[s], z[s]).astype(F32), len(P)), -.012, -.002) * (f > .3); rd = stufe(E.umriss(f, z), -.075, -.030)
    au = np.linalg.norm(np.stack([x - E.AUGE[0], f - E.AUGE[1], z - E.AUGE[2]], 1), axis=1); return np.clip(np.maximum.reduce([.42 * stufe(f, 1.35, 1.6), oh * (.36 + .62 * rd), .30 * stufe(-z, -.40, -.2), .45 * stufe(-z, -2.3, -1.9) * stufe(f, 1.75, 1.9), stufe(-au, -.13, -.07), .7 * stufe(-f, 1.42, 1.5), .85 * stufe(-z, -1.66, -1.58) * stufe(f, 1.72, 1.78) * stufe(-x, -.12, -.09) * (f < 1.90)]) + .06, 0, 1).astype(F32)
def gross(c, art):
    f, z, x = -c[:, 1], c[:, 2], np.abs(c[:, 0]); au = np.linalg.norm(np.stack([x - E.AUGE[0], f - E.AUGE[1], z - E.AUGE[2]], 1), axis=1); g = 1 + 1.05 * stufe(f, 1.45, 1.75) * (x < .5) + 1.9 * (au < .15) - .25 * stufe(-z, -1.75, -1.4) * (x < .30) * (np.abs(f) < 1.3); X, F_, Z_ = x.astype(F32), f.astype(F32), z.astype(F32); am = (E.ohr(X, F_, Z_) < .012) & (E.ohr_ansatz(z) - f > .05) & (f > .3); g = np.where(am, np.where(X > E.ohr_flaeche(F_, Z_), 1.38, .92), g); return np.where(art == 1, 4.5, np.where(art == 2, 1.15, g)).astype(F32)
def bereich(c):
    f, z, x = -c[:, 1], c[:, 2], np.abs(c[:, 0]); d_o = E.ohr(c[:, 0].astype(F32), f.astype(F32), z.astype(F32)); b = np.zeros(len(c), int); b[(z < 1.42) & (f < 1.4)] = 1; b[(f > 1.52)] = 2; b[(f > 1.75) & (RZ.abstand(c[:, 0], f, z) < .03) & (z < 2.05)] = 3; b[(d_o < .012) & (E.ohr_ansatz(z) - f > .05) & (f > .3)] = 4; b[(f < -1.42)] = 5; b[np.linalg.norm(np.stack([x - E.AUGE[0], f - E.AUGE[1], z - E.AUGE[2]], 1), axis=1) < .15] = 6; return b
BL = (1, -.32, -.03); a1 = kugel((E.AUGE[0], -E.AUGE[1], E.AUGE[2]), BL, E.AUGE_R); z1 = rohrnetz(E.STOSS, 12, 13); extra = [(1, *a1), (1, *spiegel(*a1)), (2, *z1), (2, *spiegel(*z1))]
N = netze(F, E.KOPFKASTEN if KOPF else E.KASTEN, .009 if KOPF else .012 if SCHNELL else .0065, (12400, 3000, 1200) if KOPF else (20000, 8000, 2300), wichtig, extra, gross, bereich, fein=[lambda c, r=r: LID.abstand(np.abs(c[:, 0]), -c[:, 1], c[:, 2]) < r for r in (.014, .006)])
for m in N.values(): gew_netz(m)

# ---------- Haut ----------
GR = 2048 if not SCHNELL or 'fein' in A else 1024; K = karte(F, N['nah'], GR); P = K['p']; k = K['k']; Pk = P[k]; X, f_, z_ = np.abs(Pk[:, 0]), -Pk[:, 1], Pk[:, 2]
d_r = teilweise(lambda s: np.minimum(9, RZ.abstand(Pk[s, 0], f_[s], z_[s])), len(k)); d_o = teilweise(lambda s: E.ohr(Pk[s, 0], f_[s], z_[s]).astype(F32), len(k)); h_o = E.ohr_ansatz(z_) - f_
W_o = stufe(-d_o, -.035, -.004) * stufe(h_o + .12 * stufe(-z_, -2.15, -1.85), .00, .10) * (f_ > .3); W_r = stufe(-d_r, -.05, -.005) * stufe(-z_, -2.62, -2.25) * stufe(f_, 1.6, 1.8) * (1 - W_o); W_k = stufe(f_, 1.30, 1.58) * (1 - W_o) * (1 - W_r); W_b = stufe(-z_, -1.75, -1.15) * (1 - W_r) * (1 - W_k) * (1 - W_o); W_l = np.clip(1 - W_o - W_r - W_k - W_b, 0, 1)
RAND = np.zeros(len(k), F32); _i = np.nonzero(W_o > .02)[0]; RAND[_i] = teilweise(lambda s: stufe(E.umriss(f_[_i[s]], z_[_i[s]]), -.085, -.008).astype(F32), len(_i)) * stufe(h_o[_i], .15, .40)   # dünner Ohrrand
d_lid = teilweise(lambda s: LID.abstand(X[s], f_[s], z_[s]), len(k)); W_ki = stufe(-teilweise(lambda s: kiefer.abstand(Pk[s, 0], f_[s], z_[s]), len(k)), -.012, -.002) * (f_ > 1.6) * (1 - W_o) * (1 - W_r); d_n = np.full(len(k), 9., F32)
for e in E.naegel(): d_n = np.minimum(d_n, e.abstand(X, f_, z_))
W_n = stufe(-d_n, -.0045, -.001); W_u = stufe(-z_, -.02, -.006)   # Nagel, Sohle
_a = np.array([1, 1, .6]) / np.linalg.norm([1, 1, .6]); _k = np.array([[0, -_a[2], _a[1]], [_a[2], 0, -_a[0]], [-_a[1], _a[0], 0]]); _w = math.radians(47); DREH = (np.eye(3) + math.sin(_w) * _k + (1 - math.cos(_w)) * _k @ _k).astype(F32)
def rauschen2(Q, s=0): return .72 * (rauschen(Q, s) + rauschen(Q @ DREH + 31.7, s + 1))   # zwei verdrehte Gitter: Linien laufen nie im rechten Winkel
def rille(Q, b): return np.exp(-(rauschen2(Q) / b)**2)
def lagen(p):   # leicht verzogener Raum, damit keine Falte gerade läuft
    return p + .030 * np.stack([rauschen(p * 3.1, 11), rauschen(p * 3.1, 12), rauschen(p * 3.1, 13)], 1) + .007 * np.stack([rauschen(p * 13, 21), rauschen(p * 13, 22), rauschen(p * 13, 23)], 1)
S = lambda q, x, y, z, s=0: q * np.array([x, y, z], F32) + s * 7.7
C1, S1 = math.cos(.5), math.sin(.5)
def griess(q): return stufe(rauschen2(q * 84, 111), .25, .95) * (.35 + .65 * stufe(rauschen2(q * 7, 112), -.4, .5))   # kleine Risse im getrockneten Staub, 5 bis 12 mm
def striche(q, s):   # feine helle Kratzer von Zweigen
    r = np.stack([q[:, 0], q[:, 1] * C1 - q[:, 2] * S1, q[:, 1] * S1 + q[:, 2] * C1], 1); return np.exp(-(rauschen2(r * np.array([6, 26, 2.2], F32), 113 + s) / .022)**2) * stufe(rauschen2(q * 5, 114 + s), .15, .5)
def adern(p):
    ho = E.ohr_ansatz(p[:, 2]) + p[:, 1]; w = np.arctan2(p[:, 2] - 2.32, ho + .18) + .10 * rauschen(p * 4, 61) + .035 * rauschen(p * 13, 64); return ho, w, np.exp(-(rauschen2(np.stack([w * 3.4, ho * 1.3, ho * 0 + 3], 1), 62) / .095)**2) * (1 - stufe(ho, .55, .95)) + .6 * np.exp(-(rauschen2(np.stack([w * 7.5, ho * 2.2, ho * 0 + 9], 1), 63) / .125)**2) * stufe(ho, .18, .42) + .40 * np.exp(-(rauschen2(np.stack([w * 15, ho * 3.6, ho * 0 + 5], 1), 65) / .150)**2) * stufe(ho, .34, .60) * (1 - stufe(ho, .90, 1.10))
def haut(p, s):
    q = lagen(p); wo, wr, wk, wb, wl, wn, wu = [w[s] for w in (W_o, W_r, W_k, W_b, W_l, W_n, W_u)]; x, y, z = q.T; h = np.zeros(len(p), F32); glattn = 1 - np.maximum(wn, wu * .6)
    # Flanke, Hals: lange schräge und senkrechte Falten, die sich kreuzen
    m = (wl + .6 * wk) > .01; r1 = np.stack([x, y * C1 - z * S1, y * S1 + z * C1], 1); r2 = np.stack([x, y * C1 + z * S1, -y * S1 + z * C1], 1); hals = stufe(-p[:, 1], .75, 1.2) * (1 - wk) * (1 - wo); achsel = np.exp(-((-p[:, 1] - .62) / .25)**2 - ((z - 1.55) / .30)**2) + np.exp(-((-p[:, 1] + .62) / .28)**2 - ((z - 1.45) / .35)**2)
    gf = .55 + .45 * rauschen(p * 1.7, 31); u1, u2, u3, u4 = [stufe(rauschen(p * a, b), -.35, .45) for a, b in ((3.3, 32), (3.3, 33), (6.5, 34), (6.5, 35))]; h -= (wl + .55 * wk) * (.0026 * gf * u1 * rille(S(r1, 5, 11, 2.6, 1), .075) + .0026 * u2 * rille(S(r2, 5, 11, 2.6, 2), .075) + .0019 * u3 * rille(S(r1, 11, 24, 7, 3), .12) + .0019 * u4 * rille(S(r2, 11, 24, 7, 4), .12) + .0011 * rille(S(r1, 24, 40, 15, 14), .17) + .0011 * rille(S(r2, 24, 40, 15, 15), .17))
    h -= hals * (.0048 * rille(S(q, 3, 7.5, 1.6, 5), .070) + .0024 * rille(S(q, 6, 15, 3.5, 25), .10)) + np.clip(achsel, 0, 1) * .0055 * rille(S(r1, 4, 9, 3, 6), .13)
    # Beine: Querfalten, dicht an Handwurzel, Ferse und Fessel
    gel = np.exp(-((z - .62) / .16)**2) + np.exp(-((z - .27) / .10)**2) + .6 * np.exp(-((z - 1.32) / .2)**2); h -= wb * ((.0022 + .0045 * np.clip(gel, 0, 1)) * rille(S(q, 3.2, 3.2, 13, 7), .15) + (.0016 + .0022 * np.clip(gel, 0, 1)) * rille(S(q, 7, 7, 27, 8), .19) + .0020 * rille(S(r1, 7, 9, 6, 9), .10))
    # Rüssel: Ringfalten, oben weit und tief, unten eng; Rückseite stärker
    if (wr > .01).any():
        T_, u, v, _, c = RZ.lokal(p[:, 0], -p[:, 1], p[:, 2]); l = T_ * 2.55; a = np.arctan2(u, v); v1 = .95 * rauschen(np.stack([np.cos(a) * 1.1, np.sin(a) * 1.1, l * 3.2], 1), 41) + .40 * rauschen(np.stack([np.cos(a) * 3, np.sin(a) * 3, l * 8], 1), 42) + .10 * rauschen(np.stack([np.cos(a) * 9, np.sin(a) * 9, l * 14], 1), 45); ph = 19 * l + 4.6 * l * l + v1; ung = np.stack([np.cos(a) * 2.2, np.sin(a) * 2.2, ph * .75], 1); st1 = .30 + .85 * stufe(rauschen(ung, 46), -.45, .35); p2 = ph * 1.62 + .5 * rauschen(np.stack([np.cos(a) * 3, np.sin(a) * 3, l * 6], 1), 47); t2 = np.abs(p2 - np.round(p2)); st2 = stufe(rauschen(ung * 1.3 + 9, 48), .0, .5); t = np.abs(ph - np.round(ph)); vorn = stufe(v, -.02, .08); br = .15 + .08 * rauschen(np.stack([a * 2, l * 7, l * 0], 1), 43)
        h -= wr * ((.0042 + .0024 * vorn) * (st1 * np.exp(-(t / br)**2) + .55 * st2 * np.exp(-(t2 / (br * 1.2))**2)) * stufe(T_, .10, .24) * (1 - .55 * stufe(T_, .78, .98)) + .0016 * rille(S(q, 16, 16, 34, 10), .2))
    # Stirn und Gesicht: feines Netz, Falten ums Auge
    au = p * np.stack([np.sign(p[:, 0]) + (p[:, 0] == 0), np.ones(len(p)), np.ones(len(p))], 1).astype(F32) - np.array([E.AUGE[0], -E.AUGE[1], E.AUGE[2]], F32); ra = np.linalg.norm(au, axis=1); dl = LID.abstand(np.abs(p[:, 0]), -p[:, 1], p[:, 2]) + .006 * rauschen(p * 11, 51) + .003 * rauschen(p * 31, 52); ob = stufe(au[:, 2] + .2 * au[:, 1], -.004, .008); fa = .55 + .45 * stufe(rauschen(p * 13, 53), -.4, .3); h -= wk * fa * (.0042 * np.exp(-((dl - .014) / .0028)**2) + .0036 * np.exp(-((dl - .026) / .0032)**2) + (.0030 * ob + .0036 * (1 - ob)) * np.exp(-((dl - .041) / .0040)**2) + .0030 * (1 - ob) * np.exp(-((dl - .058) / .0045)**2) + .0018 * ob * np.exp(-((dl - .060) / .0045)**2)); strahl = np.arctan2(au[:, 2], -au[:, 1] * -1); h -= wk * .0022 * stufe(dl, .035, .055) * stufe(-dl, -.16, -.08) * stufe(rauschen(p * 6, 54), -.2, .4) * rille(np.stack([strahl * 5.5, dl * 9, dl * 0 + 2], 1), .13); fx = 1 - .75 * np.exp(-(ra / .075)**4); stirn = stufe(z, 2.36, 2.56) * stufe(-p[:, 1], 1.55, 1.85); h -= wk * fx * ((.0024 - .0014 * stirn) * rille(S(q, 12, 12, 16, 11), .10) + .0013 * stirn * stufe(rauschen(p * 5.2, 57), -.25, .45) * (1 - stufe(zellen((q + .010 * np.stack([rauschen(p * 41, 58), rauschen(p * 41, 59), rauschen(p * 41, 60)], 1)) * np.array([30, 30, 40], F32), 9)[1], .0, .22)) + .0027 * stufe(rauschen(p * 4.1, 55), -.35, .3) * rille(S(r1, 6, 15, 5, 16), .085) + .0027 * stufe(rauschen(p * 4.1, 56), -.35, .3) * rille(S(r2, 6, 15, 5, 17), .085) + .0020 * rille(S(q, 25, 25, 25, 18), .13))
    nah_ = wk * (1 - stufe(ra, .22, .34)); h = np.where(h < 0, h * (1 - nah_) - nah_ * .0052 * np.tanh(-h / .0052), h).astype(F32)   # rund ums Auge keine schwarzen Risse
    # Ohr: Adern, die sich vom Ansatz verzweigen, feine Knitter am Rand
    if (wo > .01).any():
        ho, w, ad = adern(p); h += wo * (.0036 * ad - .0018 * rille(S(q, 9, 9, 9, 12), .085) - .0015 * rille(S(q, 21, 21, 21, 26), .13) - .0011 * rille(S(q, 44, 44, 44, 27), .18) - .0011 * griess(p) + .0010 * fbm(p * 40, 3, 115, .7) - .0018 * stufe(ho, .45, .95) * rille(np.stack([w * 9, ho * 2.4, ho * 0], 1), .12))
    # Risse der Hornhaut: kleine Felder mit feinen Rinnen, überall
    g1 = zellen(q * np.array([52, 52, 60], F32), 3)[1]; g2 = zellen(q * 118, 5)[1]; h += glattn * (1 - .25 * wo) * (.0011 * (stufe(g1, .0, .42) - 1) + .00016 * (stufe(g2, .0, .5) - 1))
    # Nägel: feine Längsrillen, Sohle rissig
    h -= wn * .0004 * (.5 + .5 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 160)); return h * (1 - .7 * wn)
sag('Bildpunkt in mm: Auge', K['texel'](k[d_lid < .05]), 'Kopf', K['texel'](k[W_k > .5]), 'Ohr', K['texel'](k[W_o > .5]), 'Leib', K['texel'](k[W_l > .5])); neigen(K, haut, pixel=2.); sag('Falten'); ao = schatten(F, K); hh = K['h'][k]; tief = np.clip((-hh - .0018) / .0080, 0, 1)**1.2; art = K['art']
sichern(f'{ZIEL}/{ART}-normal.webp', gemerkt('bild-normal', lambda: bild(K, normalbild(K))), 86); null = np.zeros(len(P), F32)
rau = null + .90; rau[k] = .93 - .10 * W_o - .30 * W_n + .04 * tief; _q = P[art == 1]; _d = nrm(_q * np.stack([np.where(_q[:, 0] >= 0, 1, -1), np.ones(len(_q)), np.ones(len(_q))], 1) - np.array([E.AUGE[0], -E.AUGE[1], E.AUGE[2]], F32)); _a = np.arccos(np.clip(_d @ nrm(np.array(BL, F32)), -1, 1)); rau[art == 1] = .06 + .45 * stufe(_a, .80, 1.15); ao[art == 1] = .75 - .70 * stufe(_a, .70, 1.10); rau[art == 2] = .56; ao[k] *= 1 - .22 * tief
_S = np.array([(a, -b, c) for a, b, c, _, _ in E.STOSS], F32); _t = np.linspace(0, len(_S) - 1, 90); _S = np.stack([np.interp(_t, np.arange(len(_S)), _S[:, i]) for i in range(3)], 1).astype(F32); _T = np.gradient(_S, axis=0); _T /= np.linalg.norm(_T, axis=1)[:, None]
def zahnlage(q):
    """Lage auf dem Stoßzahn: Anteil der Länge und Winkel um die Achse"""
    q = q * np.array([1, 1, 1], F32); q[:, 0] = np.abs(q[:, 0]); i = np.argmin(((q[:, None] - _S[None])**2).sum(2), 1); o = q - _S[i]; v = np.cross(_T[i], np.array([1, 0, 0], F32)); return (i / 89).astype(F32), np.arctan2(o[:, 0], (o * v).sum(1)).astype(F32)
def farbe(grund, hell, staub, rosa, nagel='#a3937c', s=0):
    q = Pk; n = K['n'][k]; g = fbm(q * 1.6, 4, 70 + s) * .5 + .5; f1 = fbm(q * 9, 3, 80 + s) * .5 + .5; g = g - .75 * W_o * (g - .5); f = misch(grund, hell, np.clip(g * .75 + f1 * .35 - .05, 0, 1)); f = f * (1 + .065 * rauschen(q * 48, 90 + s) * (1 - W_n) + .075 * rauschen(q * 190, 91 + s))[:, None]
    f = mal(f, np.clip(W_o * (.12 * f1 + RAND * (.55 + .5 * f1)), 0, 1) * rosa[1], rosa[0]); f = mal(f, W_r * stufe(-z_, -1.2, -.3) * stufe(rauschen(q * 11, 95 + s), .15, .7) * .30 * rosa[1], rosa[0])
    oben = stufe(n[:, 2], -.15, .75); st = np.clip(oben * (.45 + .75 * g) + .30 * stufe(-z_, -.75, -.05) * (.4 + f1) + .22 * W_k * f1 + .16 * g, 0, 1) * staub[1]; f = mal(f, st * (1 - .30 * tief) * (1 - W_n * .5), staub[0])
    f = f * (1 - .36 * tief)[:, None]; ad = adern(q)[2]; f = mal(f, W_o * .07 * stufe(fbm(q * 4.2 + 3, 3, 116 + s), .0, .45), rosa[0]); f = f * (1 + W_o * (.13 * fbm(q * 5.5, 4, 102 + s, .6) + .05 * fbm(q * 38, 3, 103 + s, .7) + .06 * np.clip(ad, 0, 1) + .10 * striche(q, s) - .115 * griess(q)))[:, None]; f = mal(f, W_n * .85, misch(nagel, '#6d604f', stufe(rauschen(q * np.array([70, 70, 9], F32), 97), -.2, .8))); f = mal(f, W_u, '#4a4038')
    au = q * np.stack([np.where(q[:, 0] >= 0, 1, -1), np.ones(len(q)), np.ones(len(q))], 1).astype(F32) - np.array([E.AUGE[0], -E.AUGE[1], E.AUGE[2]], F32); ra = np.linalg.norm(au, axis=1); f = mal(f, (1 - stufe(d_lid, .001, .0055)) * .88, '#221a16'); f = mal(f, (1 - stufe(d_lid, .006, .050)) * .38, '#4a3e36'); f = mal(f, W_ki * stufe(-(z_ + .55 * (1.86 - f_)), -1.78, -1.66) * .30, rosa[0])
    # dunkle Schwanzspitze
    f = mal(f, stufe(-f_, 1.50, 1.58) * stufe(-z_, -1.12, -1.0), '#15110f')
    out = np.zeros((len(P), 3), F32); out[k] = f; m, c = auge(K, 1, (E.AUGE[0], -E.AUGE[1], E.AUGE[2]), BL, ('#1a0d07', '#4c2a14'), quer=1.15, weit=.52, r=E.AUGE_R, rand=(.96, 1.14), glanz=.95, punkt=(.24, .14), gr=1.25); out[m] = c
    m = np.nonzero(art == 2)[0]; q = P[m]; l, a = zahnlage(q); laengs = np.stack([np.cos(a) * 3.2, np.sin(a) * 3.2, l * 2.4], 1).astype(F32); c = misch('#a08c6c', '#e0d6c1', np.clip(stufe(l, .04, .46) + .22 * fbm(q * 7, 3, 99), 0, 1)); c = c * (1 - .16 * stufe(rauschen(laengs, 98), .0, .6) - .10 * np.exp(-(rauschen(laengs * 2.3 + 5, 99) / .09)**2) * stufe(rauschen(q * 3, 100), -.3, .4))[:, None]; c = mal(c, (1 - stufe(l, .02, .30)) * stufe(rauschen(q * 13, 101), -.3, .4) * .55, '#6b5741'); c = mal(c, (1 - stufe(l, .0, .07)) * .6, '#4e4034'); out[m] = c
    return np.clip(out * (.72 + .28 * ao)[:, None], 0, 1)
FARBEN = [('staub', 'Staubgrau', dict(grund='#87827b', hell='#aaa399', staub=('#aca092', .58), rosa=('#a87f72', .50)), 1.3), ('schiefer', 'Schiefergrau', dict(grund='#66635f', hell='#8c8781', staub=('#a08f79', .36), rosa=('#8d7168', .45), s=3), 1.), ('ocker', 'Roter Staub', dict(grund='#806757', hell='#a88670', staub=('#b87550', .78), rosa=('#a5786a', .4), s=6), .5)]
var = []
for i, name, w, h in FARBEN[:1 if SCHNELL else 9]: sichern(f'{ZIEL}/{ART}-{i}.webp', gemerkt('farbe-' + i, lambda: bild(K, farbe(**w))), 84); var.append(dict(id=i, name=name, farbe=f'{ART}-{i}.webp', haeufig=h)); sag('Farbe', i)
sichern(f'{ZIEL}/{ART}-orm.webp', gemerkt('bild-orm', lambda: bild(K, np.stack([ao, np.clip(rau, .04, 1), null], 1))), 82, 1024); gerechnet()   # Schatten und Rauheit sind weich, halbe Größe reicht

# ---------- Haare: Schwanzquaste, Wimpern ---------- Spalten im Haarbild: 0 und 1 Quaste, 2 einzelne Borsten, 3 Wimpern
haarbild(f'{ZIEL}/{ART}-locken.webp', [dict(anzahl=18, dick=2.4, kurz=.55, wellig=.5, schief=.10), dict(anzahl=14, dick=2.4, kurz=.50, wellig=.6, schief=.12), dict(anzahl=2, dick=4.5, kurz=.60, wellig=.6, streu=.6, schief=.16), dict(anzahl=4, dick=5.0, kurz=.45, wellig=.2, streu=.70, spitz=.25, schief=.12)]); nah = N['nah']; i = np.argmin(nah['p'][:, 2] + 9 * (nah['p'][:, 1] < 1.5)); dunkel = nah['uv'][i]; kinn = nah['uv'][np.argmin(((nah['p'] - np.array([.05, -1.70, 1.62], F32))**2).sum(1))]; r = np.random.default_rng(4); L = []
for a in range(0 if KOPF else 34): # Quaste: Borsten vorn und hinten an der Schwanzspitze
    z = .93 + .20 * r.random(); y = 1.628; s = r.random() * math.pi; e = 1 if a % 2 else -1; L.append(((r.normal() * .006, z, -(y + e * .010)), (r.normal() * .10, -1, -e * .16), (math.cos(s), 0, math.sin(s)), .030 + .02 * r.random(), .26 + .16 * r.random(), (0, -.3, 0), int(r.integers(2)), dunkel, ([nr['Schwanz5'], 0, 0, 0], [1, 0, 0, 0]), 2))
m1 = nah['art'] == 1; lidt = nah['uv'][m1][int(np.argmin(np.abs(nah['n'][m1][:, 0])))]   # Farbe vom dunklen Rand des Augapfels
for s in (1, -1): # Wimpern
    for a in range(15):
        t = (a - 7 + .7 * (r.random() - .5)) / 7.4; w = math.radians(-5); la, lh = .0385 * t, .0219 * math.sqrt(max(0, 1 - t * t * .92)); p = F.auf(np.array([[E.AUGE[0] + .045, -(E.AUGE[1] + .002 + la * math.cos(w) - lh * math.sin(w)), E.AUGE[2] - .0065 + la * math.sin(w) + lh * math.cos(w)]], F32), 8, weit=.02)[0]; o = np.array([p[0] * s, p[2] - .0030, -p[1]]) - np.array([s, 0, 0]) * .0065   # Wurzeln stecken im Lid
        L.append((o, (.90 * s, -.10 + .16 * r.normal(), .30 * t + .16 * r.normal()), (.10 * s * r.normal(), .15 * r.normal(), 1), .008 + .003 * r.random(), (.036 + .026 * r.random()) * (1 - .25 * t * t), (-.10 * s, -1.25, 0), 3, lidt, ([nr['Kopf'], 0, 0, 0], [1, 0, 0, 0]), 4))
    for a in range(7):   # einzelne Borsten an Unterlippe und Kinn, verstreut
        f = 1.66 + .17 * r.random(); x = .015 + .055 * r.random(); p = F.auf(np.array([[x * s, -f, float(np.interp(f, [1.64, 1.83], [1.68, 1.53]))]], F32), 10, weit=.05)[0]; L.append(((p[0], p[2], -p[1]), (.5 * s + .35 * r.normal(), -1, .1 + .45 * r.normal()), (r.normal(), 0, r.normal()), .009, .016 + .024 * r.random(), (.2 * r.normal(), -.25, .2 * r.normal()), 2, kinn, ([nr['Kiefer'], 0, 0, 0], [1, 0, 0, 0]), 2))
N['locken'] = karten(L)

# ---------- Halsseil ---------- (heißt im Modell weiter halsband): loses Hanfseil um den Hals, wie es Pfleger benutzen
_ohr = np.array([nr[k] for k in nr if k.startswith('Ohr')]); _q = N['nah']; _frei = np.nonzero((np.isin(_q['j'], _ohr) * _q['w']).sum(1) < .02)[0]   # nie an den Ohren befestigt
def gew_hals(V):
    q = _q['p'][_frei]; ix = _frei[np.concatenate([np.argmin(((V[a:a + 200, None] - q[None])**2).sum(2), 1) for a in range(0, len(V), 200)])]; return _q['j'][ix], _q['w'][ix]
nur_hals = Form([t for t in F.teile if not isinstance(t, Eigen)], F.nach); SEILR = .019; a = np.linspace(0, 2 * math.pi, 64, endpoint=False); q = np.stack([.48 * np.sin(a), -(1.12 - .10 * np.cos(a)), 2.24 + .62 * np.cos(a)], 1); q = nur_hals.auf(q, 8, h=.006, weit=.05).astype(float)
for _ in range(14): q = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) * .5; nn = nur_hals.normale(q, .010)[0]; q = q + nn * np.maximum(-nur_hals(q), 0)[:, None]
zo, zu_ = float(q[:, 2].max()), float(q[:, 2].min()); lo = np.clip((zo - .42 * (zo - zu_) - q[:, 2]) / (.58 * (zo - zu_)), 0, 1)**1.5; q[:, 2] -= .17 * lo; q[:, 1] -= .035 * lo; q = gleich(q, 92)   # unten hängt es eine Handbreit und mehr durch
def ohne_ohr(m): o = (np.isin(m['j'], _ohr) * m['w']).sum(1) > .02; return dict(p=m['p'], tri=m['tri'][~o[m['tri']].any(1)])
_ohne = [ohne_ohr(N[k]) for k in ('nah', 'mittel', 'fern')]; am_ohr = lambda q: E.ohr(*[q[:, i].astype(F32) * s for i, s in ((0, 1), (1, -1), (2, 1))])
for r in range(6):   # überall aufliegen, aber unter den Ohrlappen durch: dort zählt der Abstand zum Ohr mehr als der zur Haut
    nn = nur_hals.normale(q, .012)[0].astype(float); aus = np.maximum(hoch_ueber(q, nn, _ohne, .05), -nur_hals(q)); q = q + nn * np.maximum(aus + SEILR + .003, 0)[:, None]; q = q - nn * np.clip(SEILR + .003 - am_ohr(q), 0, .02)[:, None]
    if r < 5: q = q * .5 + (np.roll(q, 1, 0) + np.roll(q, -1, 0)) * .25
HANF = (.434, .300, .145); i = int(np.argmin(q[:, 2])); u = q[i]; vorn_ = np.array(sorted([tuple(o) for o in q if o[2] < 2.05 and abs(o[0]) < .5])); SEIL_F, SEIL = [float(np.interp(.29, vorn_[:, 0], vorn_[:, k])) for k in (1, 2)]; sag('Halsseil: unten', np.round(u, 3), 'bei 29 cm seitlich', round(SEIL_F, 3), round(SEIL, 3), 'Abstand zur Haut unten', round(float(nur_hals(u[None])[0]), 3), 'kleinster', round(float(nur_hals(q).min()), 3), 'zum Ohr', round(float(am_ohr(q).min()), 3))
teile = [seil(q, SEILR, HANF, gew_hals)] + [reif(tuple(u + np.array([dx, 0, 0])), (1, .25 * s, .1), SEILR * 1.25, SEILR * .62, HANF, gew_hals, 8, 5) for dx, s in ((-.024, 1), (0, -1), (.024, 1))]
for s, l in ((1, .15), (-1, .11)): v = np.linspace(0, 1, 6)[:, None]; teile.append(seil(u + np.array([.030 * s, 0, 0]) * (1 + .6 * v) - np.array([0, .012 * s, l + .01]) * v, SEILR * .92, HANF, gew_hals, zu=False))
N['zub_halsband'] = T.zusammen(*teile)
raus(f'{ZIEL}/{ART}.glb', N, KN, E.MASS)

# ---------- Bewegungsplan und JSON ----------
a = N['nah']['p']; lo, hi = a.min(0), a.max(0); ruh = {k[0]: k[2] for k in KN}; m = E.MASS
def spitze(z, vorn):
    if KOPF: return [0, 0, 0]
    q = a[(a[:, 2] < .03) & (a[:, 0] > 0) & ((a[:, 1] < 0) == vorn)]; return [round(float(z), 3), 0, round(float((-q[:, 1]).max() - .02), 3)]
RN = ['Ruessel%d' % (i + 1) for i in range(10)]; nullen = lambda n: [[0, 0, 0]] * n
GANG = dict(
    gaenge=dict(Schritt=dict(ab=0, v=1.35, takt=.60, stand=.70, versatz=[0, .25, .5, .75], hub=[.17, .13], beuge=[44, 20], rumpf=dict(hub=.022, nick=.5, roll=1.5, gier=1.3, ruecken=.25, mal=2, phase=.06), hals=2.4)),
    vmax=6.8, taktMax=1.25, weite=.76, standMin=.26,
    hals=dict(Grasen=dict(winkel=[4, 6, 12], brust=1, kauen=True), Schnuppern=dict(winkel=[-2, -4, -10], brust=0), senken=dict(winkel=[8, 8, 6], brust=2), umsehen=55),
    ketten=[
        dict(knochen=RN, ruhe=[[-5, 0, 0], [-4, 0, 0], [-2, 0, 0], [1, 0, 0], [4, 0, 0], [7, 0, 0], [10, 0, 0], [15, 0, 0], [21, 0, 0], [26, 0, 0]], schwing=dict(winkel=[2.6, 3.4, 0], takt=.16, welle=.42), weich=.42, zucken=dict(winkel=[-4, 4, 0], alle=11, dauer=2.2),
             bei=dict(Schritt=[[w, 0, 0] for w in (-13, -9, -5, -1, 2, 5, 8, 11, 15, 18)], Grasen=[[6, 0, 0], [5, 0, 0], [3, 0, 0], [0, 0, 0], [-4, 0, 0], [-10, 0, 0], [-16, 0, 0], [-20, 0, 0], [-24, 0, 0], [-26, 0, 0]], Schnuppern=[[-16, 0, 0], [-18, 0, 0], [-16, 0, 0], [-12, 0, 0], [-6, 0, 0], [2, 0, 0], [8, 0, 0], [12, 0, 0], [14, 0, 0], [14, 0, 0]], Umsehen=[[-4, 0, 0], [-3, 0, 0], [-2, 0, 0], [0, 0, 0], [-4, 0, 0], [-10, 0, 0], [-14, 0, 0], [-16, 0, 0], [-14, 0, 0], [-10, 0, 0]])),
        dict(knochen=['Schwanz%d' % (i + 1) for i in range(5)], schwing=dict(winkel=[1.5, 0, 5], takt=.28, welle=.5), weich=.45, zucken=dict(winkel=[3, 0, 15], alle=6, dauer=1.0))] + [
        dict(knochen=['Ohr' + e, 'Ohr' + e + '1', 'Ohr' + e + '2'], ruhe=[[0, -6 * s, 0], [0, -2 * s, 0], [0, 0, 0]], schwing=dict(winkel=[0, 6 * s, 0], takt=.20, welle=.75), weich=.30, zucken=dict(winkel=[0, 0, 0], alle=9, dauer=.9), bei=dict(Umsehen=[[0, -26 * s, 0], [0, -8 * s, 0], [0, -4 * s, 0]], Schnuppern=[[0, -18 * s, 0], [0, -5 * s, 0], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))],
    sohle=.38, maul=[0, 1.66, 2.0], spitze=dict(vorn=spitze(.386, True), hinten=spitze(.360, False)), musse=dict(Stehen=5, Umsehen=3, Grasen=5, Schnuppern=2))
ank = lambda p, k: dict(knochen=k, versatz=[round((p[0] - ruh[k][0]) * m, 3), round((p[2] - ruh[k][2]) * m, 3), round((-p[1] - ruh[k][1]) * m, 3)])
plan = dict(art=ART, name='Elefant', glb=f'{ART}.glb', masse=dict(breite=round(float(hi[0] - lo[0]) * m, 2), laenge=round(float(hi[1] - lo[1]) * m, 2), hoehe=round(float(hi[2]) * m, 2), schulter=2.99, kopf=2.95, hoeheGesenkt=2.9), stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, rauh=.95, gang=GANG,
    gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, anker=dict(halsband=ank((0, SEIL_F, SEIL - .2 / E.MASS), 'Hals1')), zubehoer=dict(halsband='Halsseil'), quellen=['Eigene Modellierung (scripts/blender/elefant_form.py, elefant_bau.py), keine fremden Dateien'])
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':'))); sag('fertig', {k: len(v['tri']) for k, v in N.items()})
