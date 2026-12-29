# Netzgiraffe: Netzstufen, Skelett, Fell mit Netzmuster, Mähne, Schwanzquaste, Wimpern, Halfter, Bewegungsplan.
# blender -b --factory-startup -P giraffe_bau.py -- [schnell]   schreibt nach public/models/tiere/giraffe*
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elefant_tier import *
import giraffe_form as E
A = args(); KOPF = 'kopf' in A; SCHNELL = 'schnell' in A or KOPF; ZIEL = os.environ.get('TIER_AUS') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'models', 'tiere')); ART = 'giraffe-kopf' if KOPF else 'giraffe'   # kopf: nur Kopf und Halsansatz, zum schnellen Prüfen
bpy.ops.wm.read_factory_settings(use_empty=True); F = E.form(); k2 = E.k2

# ---------- Knochen: Name, Eltern, (x, f, z) ----------
HZ = Zug(E.HALS, k=.09); h_ort = lambda z: (0, float(np.interp(z, HZ.C[:, 1], HZ.C[:, 0])), z); H_Z = [2.56, 2.86, 3.15, 3.43, 3.70, 3.95, 4.17]
KN = [('Becken', None, (0, -.56, 2.06)), ('Ruecken', 'Becken', (0, -.22, 2.20)), ('Brust', 'Ruecken', (0, .14, 2.34))] + [('Hals%d' % (i + 1), 'Hals%d' % i if i else 'Brust', h_ort(z)) for i, z in enumerate(H_Z)] + [('Kopf', 'Hals7', (0, *map(float, k2(.02, -.01)))), ('Kiefer', 'Kopf', (0, *map(float, k2(.12, -.055))))]
SW = [(0, -.77, 2.15), (0, -.862, 1.97), (0, -.886, 1.76), (0, -.89, 1.55), (0, -.886, 1.36)]; KN += [('Schwanz%d' % (i + 1), 'Schwanz%d' % i if i else 'Becken', p) for i, p in enumerate(SW)]
OA, OE = np.array([E.OHR_A[0], *k2(*E.OHR_A[1:])]), np.array([E.OHR_E[0], *k2(*E.OHR_E[1:])])
for e, s in (('L', 1), ('R', -1)):
    m = lambda p: (float(p[0]) * s, float(p[1]), float(p[2]))
    KN += [('Ohr' + e, 'Kopf', m(OA)), ('Ohr' + e + '1', 'Ohr' + e, m(OA * .5 + OE * .5))]
    KN += [('Schulter' + e, 'Brust', m((.11, .33, 2.72))), ('Oberarm' + e, 'Schulter' + e, m((.168, .66, 2.10))), ('Unterarm' + e, 'Oberarm' + e, m((.178, .385, 1.84))), ('Mittelhand' + e, 'Unterarm' + e, m((.166, .496, 1.00))), ('ZehenV' + e, 'Mittelhand' + e, m((.160, .498, .235)))]
    KN += [('Oberschenkel' + e, 'Becken', m((.152, -.655, 1.98))), ('Unterschenkel' + e, 'Oberschenkel' + e, m((.178, -.375, 1.66))), ('Mittelfuss' + e, 'Unterschenkel' + e, m((.172, -.800, 1.06))), ('ZehenH' + e, 'Mittelfuss' + e, m((.166, -.722, .245)))]
nr = {k[0]: i for i, k in enumerate(KN)}
def kopfraum(P): c, s = np.cos(E.KW), np.sin(E.KW); f, z = -P[:, 1] - E.KO[0], P[:, 2] - E.KO[1]; return np.abs(P[:, 0]), f * c + z * s, -f * s + z * c   # quer, a (zum Maul), h

# ---------- Gewichte ----------
V, H = Zug(E.VORN, paar=True), Zug(E.HINTEN, paar=True); SR = Rohr(E.SCHWANZ, paar=False); OHR = Eigen(E.ohr, (0, 1.05, 4.15), (.33, 1.62, 4.62))
rumpf = Zug([(-.70, 2.06, .16, .17, .22), (-.35, 2.12, .275, .42, .42), (-.10, 2.18, .325, .45, .52), (.14, 2.24, .335, .50, .52), (.34, 2.32, .290, .58, .52), (.52, 2.38, .235, .52, .46), (.66, 2.34, .175, .36, .34)], k=.06); kopf = E.kz(E.KOPF); kiefer = E.kiefer_zug(); horn = E.kr(E.HORN); OBEN = Form(F.teile, None); LID = E.auge_offen(); NUE = E.nuestern()
def seite(k):
    def f(P, nr):
        W = np.zeros((len(P), len(nr)), F32)
        for n, g in k:
            if n in nr: W[:, nr[n]] += g
            else: W[:, nr[n + 'L']] += g * (P[:, 0] >= 0); W[:, nr[n + 'R']] += g * (P[:, 0] < 0)
        return W
    return f
def kieferlage(P): return OBEN(P) - kiefer.abstand(P[:, 0], -P[:, 1], P[:, 2])   # über null: Unterkiefer, null: Lippenlinie
def kopfw(P, nr): _, a, h = kopfraum(P); wd = .0035 + .055 * stufe(-a, -E.MAUL_A, -.45); g = stufe(kieferlage(P), -wd, wd) * stufe(a, .10, .30) * stufe(-h, -.02, .02); W = np.zeros((len(P), len(nr)), F32); W[:, nr['Kiefer']] = g; W[:, nr['Kopf']] = 1 - g; return W
def ohrw(P, nr):
    p = np.stack([np.abs(P[:, 0]), -P[:, 1], P[:, 2]], 1); t = ((p - OA) @ (OE - OA)) / ((OE - OA) @ (OE - OA)); a, b = stufe(t, -.08, .12), stufe(t, .38, .68); W = np.zeros((len(P), len(nr)), F32); W[:, nr['Kopf']] = 1 - a
    for e, m in (('L', P[:, 0] >= 0), ('R', P[:, 0] < 0)): W[:, nr['Ohr' + e]] = a * (1 - b) * m; W[:, nr['Ohr' + e + '1']] = b * m
    return W
GRUPPEN = [([rumpf], Kette(rumpf, [('Becken', None, 0), ('Ruecken', (0, -.24, 2.15), .22), ('Brust', (0, .10, 2.23), .22)], False), 0),
    ([Ei((.165, .43, 2.42), (.06, .17, .38), kipp=-14)], seite([('Schulter', .60), ('Brust', .40)]), .0), ([Ei((.15, -.58, 2.05), (.08, .18, .26), kipp=-20)], seite([('Oberschenkel', .5), ('Becken', .5)]), .0),
    ([HZ], Kette(HZ, [('Brust', None, 0)] + [('Hals%d' % (i + 1), h_ort(z), .14 - .006 * i) for i, z in enumerate(H_Z)] + [('Kopf', (0, *k2(.0, -.01)), .05)], False), .005),
    ([V], Kette(V, [('Schulter', None, 0), ('Oberarm', (0, .50, 2.12), .16), ('Unterarm', (0, .478, 1.80), .12), ('Mittelhand', (0, .496, 1.00), .055), ('ZehenV', (0, .498, .235), .035)]), .008), ([H], Kette(H, [('Oberschenkel', None, 0), ('Unterschenkel', (0, -.55, 1.66), .14), ('Mittelfuss', (0, -.745, 1.05), .06), ('ZehenH', (0, -.722, .245), .035)]), .008),
    ([kopf, kiefer], kopfw, .004), ([horn], seite([('Kopf', 1)]), .012), ([OHR], ohrw, .012), ([SR], Kette(SR, [('Becken', None, 0)] + [('Schwanz%d' % (i + 1), p, .06) for i, p in enumerate(SW)], False), .012)]
def gew_netz(m):
    j, w = gewichte(GRUPPEN, m['p'], m['tri'], m['gr'], KN, .030, 2); k = m['art'] > 0; j[k] = 0; w[k] = 0; j[k, 0] = nr['Kopf']; w[k, 0] = 1; m['j'], m['w'] = j, w; m['c'] = np.tile(np.array([0, .5, .5, .5], F32), (len(m['p']), 1))

# ---------- Netze ----------
def wichtig(P):
    x, a, h = kopfraum(P); z = P[:, 2]; au = np.linalg.norm(np.stack([x - E.AUGE_K[0], a - E.AUGE_K[1], h - E.AUGE_K[2]], 1), axis=1); kf = stufe(z, 3.75, 3.95) * stufe(a, -.10, .02); return np.clip(np.maximum.reduce([.42 * kf, .66 * kf * stufe(a, .50, .56), .98 * stufe(-abstand(NUE, P), -.022, -.006) * kf, stufe(-au, -.090, -.052) * kf, .62 * (z > 4.2) * stufe(x, .06, .10) * stufe(-a, -.14, -.05), .34 * stufe(-z, -.34, -.16), .22 * stufe(-z, -1.35, -1.1), .5 * stufe(P[:, 1], .80, .86) * (z > 1.1)]) + .05, 0, 1).astype(F32)
def gross(c, art): x, a, h = kopfraum(c); g = 1 + 1.7 * stufe(c[:, 2], 3.75, 4.0) * stufe(a, -.10, .02) + 1.6 * (np.linalg.norm(np.stack([x - E.AUGE_K[0], a - E.AUGE_K[1], h - E.AUGE_K[2]], 1), axis=1) < .085) - .30 * (x < .16) * (np.abs(c[:, 1]) < .5) * (c[:, 2] < 1.80) * (c[:, 2] > 1.5); return np.where(art == 1, 4.5, g).astype(F32)
def bereich(c): x, a, h = kopfraum(c); z = c[:, 2]; b = np.zeros(len(c), int); b[z + -.55 * c[:, 1] > 3.0] = 1; b[z > 3.55] = 2; b[(z > 3.75) & (a > .0)] = 3; b[(z < 1.62)] = 4; b[(z < .75)] = 5; b[(c[:, 1] > .79) & (z > 1.15) & (x < .08)] = 6; b[np.linalg.norm(np.stack([x - E.AUGE_K[0], a - E.AUGE_K[1], h - E.AUGE_K[2]], 1), axis=1) < .085] = 7; return b
AO = (E.AUGE[0], -E.AUGE[1], E.AUGE[2]); fr, up = k2(1, 0)[0] - E.KO[0], k2(1, 0)[1] - E.KO[1]; BL = (1, -.34 * fr, .34 * up + .02); a1 = kugel(AO, BL, E.AUGE_R); extra = [(1, *a1), (1, *spiegel(*a1))]
N = netze(F, E.KOPFKASTEN if KOPF else E.KASTEN, .0035 if KOPF else .008 if SCHNELL else .0045, (9500, 2400, 900) if KOPF else (18000, 7000, 1450), wichtig, extra, gross, bereich, faktor=1.5)
for m in N.values(): gew_netz(m)

# ---------- Bereiche ----------
GR = 1024 if SCHNELL else 2048; K = karte(F, N['nah'], GR); P = K['p']; k = K['k']; Pk, Nk = P[k], K['n'][k]; art = K['art']; X, f_, z_ = np.abs(Pk[:, 0]), -Pk[:, 1], Pk[:, 2]; _, ka, kh = kopfraum(Pk)
d_ohr = teilweise(lambda s: E.ohr(Pk[s, 0], f_[s], z_[s]).astype(F32), len(k)); d_horn = teilweise(lambda s: horn.abstand(X[s], f_[s], z_[s]), len(k))
MZ = Zug(E.MAEHNE); mt, mu, mv, _, mc = MZ.lokal(Pk[:, 0], f_, z_)
W_ohr = stufe(-d_ohr, -.006, -.0005) * (z_ > 4.15); W_kopf = stufe(z_, 3.6, 3.9) * stufe(ka, -.07, .03) * (1 - W_ohr); W_horn = stufe(-d_horn, -.012, -.002) * (z_ > 4.2) * stufe(kh, .13, .165); W_mae = stufe(-X, -.021, -.013) * stufe(mv, .046, .060) * (f_ > .36) * (z_ > 2.85) * (1 - stufe(ka, -.02, .02) * W_kopf)
# Ohrmuschel innen: Fläche, die zur Öffnung zeigt
T_ = nrm(OE - OA); OF = np.array([.35, .90, -.05]); OF = nrm(OF - (OF @ T_) * T_); W_innen = W_ohr * stufe((np.stack([np.sign(Pk[:, 0]) * Nk[:, 0], -Nk[:, 1], Nk[:, 2]], 1) @ OF.astype(F32)), .22, .60)
W_huf = stufe(-z_, -.100, -.088); W_sohle = stufe(-z_, -.012, -.004) * stufe(-Nk[:, 2], .3, .8); W_schwanz = stufe(-f_, .80, .83) * (z_ > 1.1) * (X < .08)
d_nue = teilweise(lambda s: abstand(NUE, Pk[s]), len(k)); W_nuest = stufe(-d_nue, -.0062, -.0026); d_lid = teilweise(lambda s: LID.abstand(X[s], f_[s], z_[s]), len(k)); d_lipp = teilweise(lambda s: kieferlage(Pk[s]), len(k)); o_s, o_q = [x.astype(F32) for x in E.ohr_lage(X, f_, z_)[:2]]

# ---------- Netzmuster: unregelmäßige Vielecke um gestreute Mittelpunkte auf der Haut ----------
def abst(P, N=None):   # gewünschter Abstand der Mittelpunkte
    z, f = P[:, 2], -P[:, 1]; _, a, h = kopfraum(P); kf = stufe(z, 3.6, 3.9) * stufe(a, -.10, .06); hals = stufe(z, 2.75, 3.1) * (1 - kf); r = .285 + 0 * z; r = r - .06 * stufe(-z, -2.0, -1.65) - .095 * stufe(-z, -1.62, -1.15) - .035 * stufe(-z, -1.0, -.5); r = r * (1 - hals) + hals * (.255 - .085 * stufe(z, 3.1, 4.1)); return r * (1 - kf) + kf * (.092 - .026 * stufe(a, .1, .35))
rs = np.random.default_rng(12); na = N['nah']; tr = na['tri'][na['triart'] == 0]; fl = np.linalg.norm(np.cross(na['p'][tr[:, 1]] - na['p'][tr[:, 0]], na['p'][tr[:, 2]] - na['p'][tr[:, 0]]), axis=1); c = rs.choice(len(tr), 60000, p=fl / fl.sum()); b = rs.random((60000, 2)); b = np.where((b.sum(1) > 1)[:, None], 1 - b, b); b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1).astype(F32); SP = (na['p'][tr[c]] * b[..., None]).sum(1); SN = nrm((na['n'][tr[c]] * b[..., None]).sum(1)); SR_ = abst(SP); cap = 4000; MP, MN, MR = np.zeros((cap, 3), F32), np.zeros((cap, 3), F32), np.zeros(cap, F32); nm = 0
def abstq(p, n, q, m, r): d = p - q; return (d * d).sum(-1) + (.55 * r * np.clip(1 - (n * m).sum(-1), 0, 2))**2   # Punkte auf der anderen Körperseite zählen als weiter weg
for i in range(len(SP)):
    if nm:
        if (abstq(SP[i], SN[i], MP[:nm], MN[:nm], SR_[i]) < (.80 * .5 * (SR_[i] + MR[:nm]))**2).any(): continue
    MP[nm], MN[nm], MR[nm] = SP[i], SN[i], SR_[i]; nm += 1
MP, MN, MR = MP[:nm], MN[:nm], MR[:nm]; sag('Flecken', nm)
def muster(s, saat=0):
    p, n = Pk[s], Nk[s]; r = abst(p); q = p + (r[:, None] * .085) * np.stack([rauschen(p * 11, 1 + saat), rauschen(p * 11, 2), rauschen(p * 11, 3)], 1) + (r[:, None] * .030) * np.stack([rauschen(p * 34, 4), rauschen(p * 34, 5), rauschen(p * 34, 6)], 1); out = []
    for a in range(0, len(q), 20000):
        qq, nn, rr = q[a:a + 20000], n[a:a + 20000], r[a:a + 20000]; D = (qq * qq).sum(1)[:, None] + (MP * MP).sum(1)[None] - 2 * qq @ MP.T + (.55 * rr[:, None] * np.clip(1 - nn @ MN.T, 0, 2))**2; ix = np.argpartition(D, 5, 1)[:, :6]; d = np.take_along_axis(D, ix, 1); o = np.argsort(d, 1); ix = np.take_along_axis(ix, o, 1); d = np.take_along_axis(d, o, 1); S = MP[ix]; L = np.maximum(np.linalg.norm(S[:, 1:] - S[:, :1], axis=2), 1e-3); bd = (d[:, 1:] - d[:, :1]) / (2 * L); kk = (rr * .060)[:, None]; g = -kk[:, 0] * np.log(np.exp(-bd / kk).sum(1)); out.append(np.stack([g, ix[:, 0].astype(F32), np.sqrt(np.maximum(d[:, 0], 0)) / rr], 1))
    return np.concatenate(out)
sag('Bildpunkt in mm: Kopf', K['texel'](k[W_kopf > .5]), 'Rumpf', K['texel'](k[W_kopf < .01])); M = merke('muster', lambda: teilweise(lambda s: muster(s), len(k))); rand, idn, mitte = M.T; idn = idn.astype(int); sag('Netzmuster')

# ---------- Feine Oberfläche ----------
AX = np.array([0, -math.cos(E.KW), math.sin(E.KW)], F32); HA = nrm(np.array([0, -.42, 1.0], F32)); RI = [('kopf', AX), ('hals', HA), ('rumpf', nrm(np.array([0, .82, -.58], F32))), ('bein', np.array([0, 0, 1], F32))]; w_kopf = np.maximum(W_kopf, W_ohr); w_hals = stufe(z_ + .55 * f_, 2.75, 3.05) * (1 - w_kopf); w_bein = stufe(-z_, -1.75, -1.35) * (1 - w_kopf); w_rumpf = np.clip(1 - w_kopf - w_hals - w_bein, 0, 1); WR = [w_kopf, w_hals, w_rumpf, w_bein]
# Haarstrich: am Kopf vom Maul nach hinten, an der Wange schräg nach unten, um das Auge herum nach außen, am Ohr zur Spitze, an den Hörnern nach oben. Das Muster folgt ihm überall (Strichfeld aus tiere_lib)
sz_ = np.where(Pk[:, 0] >= 0, 1, -1).astype(F32); HR = np.zeros((len(k), 3), F32)
for (_, d), w in zip(RI, WR): HR += w[:, None] * d
ho_ = np.array([0, math.sin(E.KW), math.cos(E.KW)], F32); vom = Pk - np.stack([sz_ * E.AUGE[0], np.full(len(k), -E.AUGE[1], F32), np.full(len(k), E.AUGE[2], F32)], 1); ab_ = np.linalg.norm(vom, axis=1); kd = -AX * 1.0 + np.outer(stufe(-kh, -.03, .10) * .55 - stufe(kh, .09, .16) * .35, -ho_) + nrm(vom) * (1.6 * np.exp(-(ab_ / .062)**2))[:, None]
T3 = nrm(OE - OA).astype(F32); od = np.stack([sz_ * T3[0], np.full(len(k), -T3[1], F32), np.full(len(k), T3[2], F32)], 1); HR = HR * (1 - w_kopf[:, None]) + nrm(kd) * w_kopf[:, None]; HR = HR * (1 - W_ohr[:, None]) + od * W_ohr[:, None]; HR = HR * (1 - W_horn[:, None]) + ho_ * W_horn[:, None]; HR = nrm(HR - Nk * (HR * Nk).sum(1, keepdims=True)); FELD = T.Strichfeld(Pk, HR, .035)
def strich(p, s, fr, saat, streck=.86, okt=2): return ((FELD.fbm(p, fr, saat, okt, min(.97, streck + .06)) - .5) * 2.6).astype(F32)
def rille(Q, b): return np.exp(-(rauschen(Q) / b)**2)
def haut(p, s):
    q = p + .02 * np.stack([rauschen(p * 4, 11), rauschen(p * 4, 12), rauschen(p * 4, 13)], 1); y, z = p[:, 1], p[:, 2]; huf, inn, kf, wb = W_huf[s], W_innen[s], W_kopf[s], w_bein[s]; h = .00050 * strich(p, s, 170, 21, .70) * (1 - huf) * (1 - .6 * inn) * (1 - .82 * kf) + .00032 * strich(p, s, 260, 22, .78, 1) * (1 - huf) * (1 - .25 * kf); a, hh = ka[s], kh[s]; x = np.abs(p[:, 0])
    # Hautfalten: Achsel, Leiste, Halsansatz, Ellbogen; Adern an Kopf und Beinen
    ach = np.exp(-((-y - .34) / .10)**2 - ((z - 1.72) / .14)**2) + np.exp(-((-y + .30) / .12)**2 - ((z - 1.72) / .16)**2) + .55 * np.exp(-((-y - .62) / .10)**2 - ((z - 2.30) / .20)**2); h -= np.clip(ach, 0, 1) * .0032 * rille(q * np.array([5, 13, 3.5], F32), .13); h -= w_hals[s] * .0006 * stufe(rauschen(p * 3, 31), 0, .5) * rille(q * np.array([4, 4, 11], F32) + 5, .26)
    h += kf * stufe(a, .24, .32) * .0006 * np.exp(-(rauschen(np.stack([a * 5, hh * 14, x * 3], 1), 41) / .14)**2) * stufe(-a, -.55, -.48); h += wb * .0013 * np.exp(-(rauschen(np.stack([p[:, 0] * 16, y * 16, z * 2.4], 1), 42) / .09)**2) * stufe(z, .25, .4)
    dl = LID.abstand(x, -p[:, 1], z); ob = stufe(hh - E.AUGE_K[2] - .25 * (a - E.AUGE_K[1]), -.006, .010); h -= kf * ob * (.0030 * np.exp(-((dl - .0125) / .0022)**2) + .0016 * np.exp(-((dl - .021) / .0025)**2) + .0010 * np.exp(-((dl - .030) / .003)**2)); h -= kf * (1 - ob) * .0014 * np.exp(-((dl - .011) / .0025)**2); h -= kf * stufe(a, .52, .58) * .0005 * rille(p * 70, .22)
    h -= huf * (.0007 * (.5 + .5 * np.sin(z * 330 + 1.5 * rauschen(p * 14, 43))) + .0005 * rille(np.stack([p[:, 0] * 90, y * 90, z * 9], 1), .3)); h += .0022 * np.exp(-((z - .100) / .008)**2); h += inn * .0003 * strich(p, s, 60, 25); return h
neigen(K, haut); sag('Feines Relief'); ao = schatten(F, K, weiten=(.008, .02, .05, .11, .22)); W_nuest = np.maximum(W_nuest, stufe(-d_nue, -.011, -.005) * stufe(-ao[k], -.72, -.50)); sichern(f'{ZIEL}/{ART}-normal.webp', gemerkt('bild-normal', lambda: bild(K, normalbild(K))), 86); null = np.zeros(len(P), F32)
rau = null + .90; W_rand = W_kopf * stufe(-d_lid, -.0070, -.0030); W_lipp = W_kopf * stufe(ka, E.MAUL_A - .004, E.MAUL_A + .034) * np.exp(-(d_lipp / .0032)**2) * stufe(-kh, -.02, .0); rau[k] = .90 - .38 * W_huf - .25 * W_lipp - .20 * W_nuest - .22 * W_rand + .05 * W_innen; _d = nrm(P[art == 1] * np.stack([np.where(P[art == 1][:, 0] >= 0, 1, -1), np.ones((art == 1).sum()), np.ones((art == 1).sum())], 1) - np.array(AO, F32)); _a = np.arccos(np.clip(_d @ nrm(np.array(BL, F32)), -1, 1)); rau[art == 1] = .05 + .45 * stufe(_a, .80, 1.15); ao[art == 1] = .70 - .66 * stufe(_a, .70, 1.10)   # der Rand des Augapfels liegt im Schatten der Lider und spiegelt nicht

# ---------- Farbe ----------
def farbe(netz, fleck, dunkel, gesicht='#aa8167', bein='#e9e1d3', maul='#b28a69', s=0):
    q = Pk; zuf = np.random.default_rng(30 + s).random((len(MP), 3)).astype(F32); g = fbm(q * 2.1, 3, 60 + s) * .5 + .5; haar = strich(q, slice(None), 135, 61, .72); haar2 = strich(q, slice(None), 260, 62, .80, 1); haar = haar * (1 - .80 * W_kopf) + .55 * W_kopf * strich(q, slice(None), 230, 64, .74, 1) + .35 * W_kopf * strich(q, slice(None), 380, 65, .78, 1); hell = misch(netz, bein, stufe(-z_, -1.25, -.75)); hell = hell * (.94 + .10 * g)[:, None]
    # Flecken: jeder mit eigenem Ton, innen satter, Rand scharf mit einzelnen Haaren darüber
    ton = zuf[idn, 0]; fl = misch(fleck, dunkel, np.clip(ton * .75 + .30 * g + .18 * stufe(-mitte, -.5, -.05) - .12, 0, 1)); br = abst(q) * .027 + .0025; br = br * (1 + .30 * rauschen(q * 7, 63)); ein = stufe(rand + .0016 * haar + .0010 * haar2, br - .0022, br + .0022)
    # Beine nach unten hell, Bauch und Innenseiten blasser, Kopf mit kleinen Flecken nur an Wange und Stirn
    vb = f_ > 0; stark = 1 - .97 * stufe(-z_, np.where(vb, -1.25, -1.30), np.where(vb, -.62, -.72)); innen = stufe(-np.sign(Pk[:, 0]) * Nk[:, 0], .25, .8) * stufe(-z_, -1.95, -1.6); stark = stark * (1 - .55 * innen) * (1 - .62 * stufe(-Nk[:, 2], .55, .95) * (z_ > 1.45) * (z_ < 1.95)); kfl = W_kopf * stufe(ka, -.03, .07); wang = stufe(kh, -.215, -.165); _, ca, ch = kopfraum(MP); weg = (LID.abstand(np.abs(MP[:, 0]), -MP[:, 1], MP[:, 2]) < .040) | (ca > .455) | (zuf[:, 1] > .76); einw = stufe(rand + .0014 * haar + .0010 * rauschen(q * 60, 84), .0085 + wang * (.0015 + .010 * (zuf[idn, 2] > .55)), .0125 + wang * (.0025 + .012 * (zuf[idn, 2] > .55))) * np.where(weg[idn], 1 - wang, 1); stark = stark * (1 - kfl); f = mal(hell, ein * stark, fl)
    # Gesicht: Wangen und Augenumgebung cremeweiß, Stirn und Nasenrücken braun mit weichem, unregelmäßigem Rand, an der Wange kleine Flecken, Maul gelbbraun
    n1, n2 = rauschen(q * 17, 81), rauschen(q * 46, 82); creme = misch(netz, '#e8ddcc', np.clip(.35 + .4 * g + .25 * n1, 0, 1)); gr = np.interp(ka, [.0, .08, .16, .23, .30, .36, .45, .53, .62], [.075, .080, .088, .098, .062, .030, .028, .044, .070]).astype(F32) + .015 * n1 + .007 * n2; br_ = stufe(kh - gr, -.016, .016) * stufe(ka, -.02, .05)
    braun = misch(gesicht, dunkel, np.clip(.30 + .35 * n1 + .22 * n2 + .20 * haar + .35 * np.exp(-((ka - .27) / .07)**2) * stufe(kh, .10, .15), 0, 1)); dl = d_lid; frei = stufe(dl, .012, .024) * (1 - br_); weich = fbm(q * 7.5, 3, 85 + s); creme = mal(creme, np.clip(.16 + .95 * weich, 0, .42) * stufe(kh, -.19, -.10), gesicht); creme = mal(creme, .34 * np.exp(-((dl - .020) / .016)**2) * stufe(-(kh - E.AUGE_K[2]), -.01, .02), gesicht); ge = mal(creme, einw * frei * .90, misch(fl, gesicht, stufe(ka, .30, .46) * .5)); ge = mal(ge, br_ * .92, braun)
    ge = mal(ge, .30 * stufe(ka, .30, .42) * stufe(-ka, -.56, -.46) * np.clip(.5 + .8 * n1, 0, 1), gesicht); wm = stufe(ka + .010 * n1, .535, .600); ge = mal(ge, wm * .86, misch(maul, gesicht, np.clip(.30 + .45 * n2 + .3 * n1, 0, 1))); ge = mal(ge, .42 * stufe(ka, .560, .600) * stufe(-X, -.030, -.012) * stufe(kh, .030, .055), '#5a4b43')   # graue Stelle zwischen den Nüstern
    ge = mal(ge, .34 * np.exp(-((d_nue - .009) / .005)**2), '#ecdcc4'); unter = stufe(d_lipp, -.002, .002) * stufe(ka, .55, .585); ge = mal(ge, unter * (.62 - .35 * stufe(-kh, .058, .074)), '#7c5236'); punkt = stufe(-zellen(q * 118, 8)[0], -.24, -.12) * wm * stufe(ka, .605, .635) * stufe(-kh, -.040, -.015) * (1 - unter * .4); ge = mal(ge, punkt * .55, '#33241b'); f = mal(f, kfl, ge)
    f = f * (1 + (.085 * haar + .075 * haar2) * (1 - .55 * kfl))[:, None]
    # Ohren: außen hellbraun, Rand dunkler, innen weiches cremeweißes Haar in Längsrichtung, nur tief am Ansatz dunkel. Hörner braun mit dunkler, kurzer Haarkappe
    rq = np.clip(np.abs(o_q), 0, 1.2); oq = np.stack([X, f_, z_], 1); laeng = oq - np.outer(oq @ T_.astype(F32) * .95, T_.astype(F32)); fl_o = .7 * fbm(laeng * 260, 2, 83) + .5 * fbm(laeng * 90, 2, 86); of = misch('#d9bd94', gesicht, np.clip(.45 + .35 * fl_o + .3 * stufe(-o_s, -.45, -.05), 0, 1)); f = mal(f, W_ohr * (1 - W_innen) * .92, of); oi = misch('#cfb692', '#f7ead2', np.clip(.58 + .55 * fl_o, 0, 1)); oi = mal(oi, .90 * stufe(-(o_s + .62 * rq + .06 * fl_o), -.98, -.42), misch('#2c201a', '#5d4738', np.clip(.35 + .5 * fl_o, 0, 1))); f = mal(f, W_innen, oi); f = mal(f, W_ohr * stufe(rq, .80, .98) * stufe(o_s, .10, .30) * .80, misch('#7a4d30', '#9b6a44', np.clip(.5 + .5 * fl_o, 0, 1)))
    hs = stufe(kh + .006 * n2 + .005 * n1, .236, .262); f = mal(f, W_horn * (1 - hs) * .95, misch(dunkel, gesicht, np.clip(.62 + .5 * haar + .25 * n1, 0, 1))); f = mal(f, W_horn * hs * .92, misch('#1d1512', '#3b2d26', np.clip(.35 + .6 * haar2 + .3 * haar, 0, 1)))
    # Mähne, Schwanz, Hufe
    f = mal(f, W_mae * .92, misch('#6c4e40', '#9c745d', np.clip(.5 + .20 * haar + .35 * (zuf[idn, 1] - .5), 0, 1))); f = mal(f, stufe(-X, -.050, -.020) * stufe(kh, .02, .05) * stufe(ka, -.15, -.09) * stufe(-ka, -.11, -.06) * (1 - W_ohr) * (1 - W_mae) * .9, misch(dunkel, gesicht, np.clip(.45 + .4 * haar + .3 * n1, 0, 1))); f = mal(f, W_schwanz * stufe(-z_, -1.42, -1.26), '#120d0b'); hu = misch('#3a2e26', '#6b5746', np.clip(.45 + .5 * rauschen(q * np.array([26, 26, 5], F32), 71) + .25 * rauschen(q * np.array([5, 5, 60], F32), 72), 0, 1)); f = mal(f, W_huf, hu); f = mal(f, W_sohle, '#4d4034'); f = mal(f, stufe(-z_, -.128, -.105) * (1 - W_huf) * .35, '#8d7458')
    # Augenlider, Nüstern, Lippen
    oben_ = stufe(kh - E.AUGE_K[2] - .25 * (ka - E.AUGE_K[1]), -.006, .010); f = mal(f, W_kopf * (1 - stufe(dl + .0016 * n2 + .0010 * n1, .0012 + .0022 * oben_, .0052 + .0036 * oben_)) * .94, '#1b120e'); f = mal(f, W_kopf * .42 * (1 - stufe(dl, .008, .022)), '#6a4a36'); trae = np.exp(-((kh - E.AUGE_K[2] + .012 - .30 * (ka - E.AUGE_K[1] - .040)) / .0045)**2) * stufe(ka, E.AUGE_K[1] + .030, E.AUGE_K[1] + .040) * stufe(-ka, -E.AUGE_K[1] - .066, -E.AUGE_K[1] - .046); f = mal(f, W_kopf * trae * .55, '#3a261b'); f = mal(f, W_kopf * oben_ * .45 * np.exp(-((dl - .0125) / .0020)**2), '#4a3224')
    f = mal(f, W_nuest * .94, '#1c120e'); f = mal(f, W_lipp * .78, '#3a241b')
    staub = np.clip(stufe(-z_, -.55, -.08) * (.30 + .55 * g), 0, 1) * .45; f = mal(f, staub * (1 - .5 * W_huf), '#a48a66'); out = np.zeros((len(P), 3), F32); out[k] = f; m, c = auge(K, 1, AO, BL, ('#221108', '#4a2a16'), quer=2.0, weit=.60, r=E.AUGE_R, rand=(.98, 1.18), glanz=.75, punkt=(.20, .20)); out[m] = c; return np.clip(out * (.70 + .30 * ao)[:, None], 0, 1)
FARBEN = [('netz', 'Netzgiraffe', dict(netz='#e5d8c0', fleck='#865239', dunkel='#603827'), 1.3), ('dunkel', 'Dunkle Netzgiraffe', dict(netz='#d8cab2', fleck='#6a4132', dunkel='#44291f', gesicht='#8c634b', s=3), .8), ('hell', 'Helle Netzgiraffe', dict(netz='#ebdfc6', fleck='#b07d59', dunkel='#8f6142', gesicht='#b88c6a', s=6), .7)]
var = []
for i, name, w, h in FARBEN[:1 if SCHNELL else 9]: sichern(f'{ZIEL}/{ART}-{i}.webp', gemerkt('farbe-' + i, lambda: bild(K, farbe(**w))), 86); var.append(dict(id=i, name=name, farbe=f'{ART}-{i}.webp', haeufig=h)); sag('Farbe', i)
sichern(f'{ZIEL}/{ART}-orm.webp', gemerkt('bild-orm', lambda: bild(K, np.stack([ao, np.clip(rau, .04, 1), null], 1))), 82, 1024); gerechnet()   # Schatten und Rauheit sind weich, halbe Größe reicht

# ---------- Haare: Mähne, Quaste, Wimpern, Hornspitzen ----------
haarbild(f'{ZIEL}/{ART}-locken.webp', [dict(anzahl=70, dick=2.2, kurz=.42, wellig=.35, schief=.10, unten=1.10, oben=.05), dict(anzahl=56, dick=2.2, kurz=.34, wellig=.5, schief=.16, unten=1.10, oben=.02), dict(anzahl=20, dick=2.2, kurz=.55, wellig=.8, spitz=.35, schief=.10), dict(anzahl=11, dick=2.2, kurz=.62, wellig=.1, streu=.86, schief=.05)]); nah = N['nah']; np_, nuv = nah['p'], nah['uv']; r = np.random.default_rng(4); L = []; leibp = nah['art'] == 0
def naechst(p): return int(np.argmin(((np_ - np.array(p, F32))**2).sum(1) + (~leibp) * 9))
_mv = MZ.lokal(np_[:, 0], -np_[:, 1], np_[:, 2])[2]; mix = np.nonzero(leibp & (np.abs(np_[:, 0]) < .012) & (_mv > .064) & (np_[:, 2] > 2.9))[0]   # Ecken oben auf dem Mähnenkamm: von dort kommt die Haarfarbe
C = MZ.C; D = nrm(np.gradient(C[:, :2], axis=0)); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))]); n = int(l[-1] / .0044)
for a in range(n):
    t = l[-1] * (a + r.random()) / n
    if l[-1] - t < .006: continue
    i = min(len(C) - 1, int(np.searchsorted(l, t))); f, z, _, o = C[i, :4]; tg = D[i]; no = np.array([-tg[1], tg[0]]); v = max(o - .040, -.006); wz = (f + no[0] * v, z + no[1] * v); lang = .062 * float(np.clip(min(t / .22, (l[-1] - t) / .16 + .16), .16, 1))**.8 * (.78 + .36 * r.random()); s = r.normal() * .14; ix = int(mix[np.argmin(((np_[mix] - np.array((0, -(f + no[0] * o), z + no[1] * o), F32))**2).sum(1))]); x = (a % 3 - 1) * .0070
    L.append(((x, wz[1], wz[0]), (x * 7 + r.normal() * .05, no[1] - .22 * tg[1], no[0] - .22 * tg[0]), (s, tg[1], tg[0]), .030 + .012 * r.random(), .036 + lang, (0, 0, 0), r.integers(2), nuv[ix], (nah['j'][ix], nah['w'][ix]), 1))
q = E.HORN[-1]; kappe = nuv[naechst((q[0], -k2(q[1], q[2] + .02)[0], k2(q[1], q[2] + .02)[1]))]; dunkel = kappe   # Quaste so schwarz wie die Hornspitzen
for a in range(0 if KOPF else 56): z = 1.20 + .22 * r.random(); y = .884; s = r.random() * math.pi; w = r.random() * 6.28; L.append(((math.cos(w) * .010, z, -(y + math.sin(w) * .010)), (math.cos(w) * .13, -1, -math.sin(w) * .13), (math.cos(s), 0, math.sin(s)), .034 + .02 * r.random(), .36 + .26 * r.random(), (0, -.4, 0), 2, dunkel, ([nr['Schwanz5'], 0, 0, 0], [1, 0, 0, 0]), 3))
kv = np.array([0, up, fr]); ko = np.array([0, fr, -up])   # Kopfachsen in glTF: zum Maul, nach oben
for s in (1, -1):
    # Wimpern: am oberen Lidrand entlang, nach außen und leicht nach unten, dann aufwärts gebogen. Kurz genug, dass sie das Auge nicht verdecken
    for a in range(9):
        t = (a - 4) / 4; w = math.radians(17 + math.degrees(E.KW)); la, lh = .0390 * t, .0172 * math.sqrt(max(0, 1 - t * t * .92)); av, ah = la * math.cos(math.radians(17)) - lh * math.sin(math.radians(17)), la * math.sin(math.radians(17)) + lh * math.cos(math.radians(17)); q = np.array([[E.AUGE_K[0] + .045, *k2(E.AUGE_K[1] + .002 + av, E.AUGE_K[2] - .0070 + ah)]]); p = F.auf(np.array([[q[0, 0], -q[0, 1], q[0, 2]]], F32), 8, weit=.02)[0]; o = np.array([p[0] * s, p[2], -p[1]]) - np.array([s, 0, 0]) * .002
        L.append((o, np.array([.88 * s, 0, 0]) + kv * .42 * t - ko * .34, kv, .017, .039 - .009 * t * t, (0, .15, 0), 3, kappe, ([nr['Kopf'], 0, 0, 0], [1, 0, 0, 0]), 3))
    # Tasthaare an Kinn und Lippe: einzeln verstreut, fein, hell und verschieden lang
    hk = nuv[naechst((.050 * s, -k2(.40, -.045)[0], k2(.40, -.045)[1]))]
    for _ in range(9):
        a = .585 + .075 * r.random(); x = .006 + .034 * r.random(); h = -.076 + .014 * r.random(); p = F.auf(np.array([[x * s, -k2(a, h)[0], k2(a, h)[1]]], F32), 8, weit=.03)[0]; o = np.array([p[0], p[2], -p[1]])
        L.append((o, np.array([(.35 + .3 * r.normal()) * s, 0, 0]) - ko * .8 + kv * (.25 + .35 * r.normal()), kv + np.array([.6 * r.normal(), 0, 0]), .0032 + .0016 * r.random(), .012 + .020 * r.random()**1.5, (0, -.35, 0), 2, hk, ([nr['Kiefer'], 0, 0, 0], [1, 0, 0, 0]), 2))
    # Weiches Haar in der Ohrmuschel, vom Rand schräg nach innen und zur Spitze
    ON = OF; OB = np.cross(ON, T_); ol = float(np.linalg.norm(OE - OA)); hc = nuv[int(np.argmin(((np_ - np.array([OA[0] + T_[0] * ol * .86 + OB[0] * .004, -(OA[1] + T_[1] * ol * .86 + OB[1] * .004), OA[2] + T_[2] * ol * .86 + OB[2] * .004], F32))**2).sum(1) + 9 * (~leibp) + .02 * (nah['n'] @ np.array([-ON[0], ON[1], -ON[2]]))))]
    gl = lambda v: np.array([v[0] * s, v[2], v[1]])
    for a in range(0):   # gemalte Haare reichen, Karten wirkten wie Federn
        e = 1 if a % 2 else -1; t = .26 + .052 * (a // 2 * 2 + .5 * (a % 2)); br = .043 * math.sqrt(max(0, math.sin(math.pi * (.13 + .87 * t)**.82))) + .004; q = .80 * e; tief = -(.032 * (1 - t) + .008) * (1 - q * q) + .009; o = OA + T_ * ol * t + OB * br * q + ON * tief; d = T_ * .8 - OB * e * (.75 - .5 * t) + ON * .30; L.append((gl(o), gl(d), gl(T_ * .5 + OB * e * .5), .020, .030 * (1.1 - .5 * t), gl(-ON * .35), 2, hc, ([nr['Ohr' + ('L' if s > 0 else 'R') + ('1' if t > .5 else '')], 0, 0, 0], [1, 0, 0, 0]), 2))
    # Hornspitzen: weicher dunkler Haarschopf, die Haare sitzen unregelmäßig verstreut rund um die Kuppe
    for a in range(74):
        w = a * 2.39996 + r.normal() * .3; hoch = ((a + .5) / 74)**.8; tief = -.040 + .044 * hoch; rad = float(np.interp(tief, [-.040, -.018, -.007, .0, .004], [.0272, .0262, .0205, .0110, .002])); q = E.HORN[-1]; f, z = k2(q[1] - tief * .40, q[2] + tief); aus = kv * math.cos(w) + np.array([math.sin(w), 0, 0]); neig = .30 * (1 - hoch) + .10 * r.normal()
        L.append((np.array([q[0] * s, z, f]) + aus * (rad - .002) - ko * .003, ko - kv * .30 + aus * neig, kv * -math.sin(w) + np.array([math.cos(w), 0, 0]), .015 + .006 * r.random(), (.017 + .009 * r.random()) * (1 - .25 * hoch), aus * -.35 * (1 - hoch), 2 if a % 3 else 1, kappe, ([nr['Kopf'], 0, 0, 0], [1, 0, 0, 0]), 1))
N['locken'] = karten(L)

# ---------- Halfter ----------
def gew_naechst(V): ix = [naechst(v) for v in V]; return nah['j'][ix], nah['w'][ix]
KF = lambda l: [(x, -k2(a, h)[0], k2(a, h)[1]) for x, a, h in l]; ohne = Form([t for t in F.teile if not isinstance(t, Eigen) and not t.minus] + [E.kiefer_zug()], None); w = np.linspace(0, 2 * math.pi, 16, endpoint=False); LE = (.150, .066, .030); ME = (.80, .66, .34); hk = dict(abstand=.0045, fein=3, glaetten=3)
nase = riemen(ohne, KF([(.074 * math.sin(t), .425 + .016 * math.cos(t), -.004 + .110 * math.cos(t)) for t in w]), .026, .0042, LE, 0, gew_naechst, **hk); BW = [(.066, .425, -.012), (.074, .34, -.052), (.096, .22, -.090), (.104, .12, -.086), (.100, .045, -.060), (.092, -.015, -.010), (.066, -.052, .045), (.032, -.066, .075)]; backe = riemen(ohne, KF(BW + [(0, -.070, .086)] + [(-x, a, h) for x, a, h in BW[::-1]]), .024, .0042, LE, 0, gew_naechst, zu=False, **hk)
kehle = riemen(ohne, KF([(.104, .125, -.086), (.090, .105, -.135), (.056, .092, -.178), (0, .086, -.196), (-.056, .092, -.178), (-.090, .105, -.135), (-.104, .125, -.086)]), .020, .0042, LE, 0, gew_naechst, zu=False, **hk); km = fest(KN, ('Kiefer', 1)); kk = fest(KN, ('Kopf', 1))
nv = nase['p']; ux = nv[np.abs(nv[:, 0]) < .012]; u = ux[np.argmin((-ux[:, 1] - E.KO[0]) * -np.sin(E.KW) + (ux[:, 2] - E.KO[1]) * np.cos(E.KW))]; runter = np.array([0, up * 0 + 0., -1.]); ring = tuple(np.array([0, u[1], u[2] - .0205])); seit = [nv[np.argmin(np.abs(nv[:, 2] - k2(.425, -.012)[1]) + 9 * (nv[:, 0] * s < .03))] for s in (1, -1)]
N['zub_halfter'] = T.zusammen(nase, backe, kehle, reif(ring, (1, 0, 0), .021, .0036, ME, km, 14, 5), reif((0, u[1], u[2] + .001), (0, 1, 0), .0085, .0030, ME, km, 9, 4), *[reif(tuple(p + np.array([.0025 * s, 0, 0])), (1, 0, 0), .020, .0032, ME, kk, 12, 4) for p, s in zip(seit, (1, -1))])
raus(f'{ZIEL}/{ART}.glb', N, KN, E.MASS)

# ---------- Bewegungsplan und JSON ----------
a = N['nah']['p']; lo, hi = a.min(0), a.max(0); ruh = {k[0]: k[2] for k in KN}; m = E.MASS
def spitze(vorn):
    if KOPF: return [0, 0, 0]
    q = a[(a[:, 2] < .02) & (a[:, 0] > 0) & ((a[:, 1] < 0) == vorn)]; return [round((.160 if vorn else .166) * m, 3), 0, round(float((-q[:, 1]).max() - .012) * m, 3)]
GANG = dict(
    gaenge=dict(Schritt=dict(ab=0, v=1.6, takt=.58, stand=.66, versatz=[0, .13, .5, .63], hub=[.17, .15], beuge=[42, 14], rumpf=dict(hub=.022, nick=.8, roll=1.3, gier=1.2, ruecken=.3, mal=2, phase=.06), hals=4.2),
        Galopp=dict(ab=4.2, v=11, takt=1.45, stand=.28, versatz=[0, .50, .10, .62], hub=[.30, .24], beuge=[70, 34], rumpf=dict(hub=.070, nick=4.2, roll=.8, gier=.6, ruecken=3.5, mal=1, phase=.35), hals=9)),
    vmax=15.5, taktMax=1.9, weite=.75,
    hals=dict(Grasen=dict(winkel=[-3, -3, -3, -2, -2, -2, -4, -20], kauen=True), Schnuppern=dict(winkel=[10, 8, 7, 6, 5, 4, 2, -16], brust=1), senken=dict(winkel=[16, 12, 9, 7, 5, 3, 0, -34], brust=2), umsehen=70),
    ketten=[dict(knochen=['Schwanz%d' % (i + 1) for i in range(5)], schwing=dict(winkel=[1.5, 0, 6], takt=.24, welle=.55), weich=.5, zucken=dict(winkel=[4, 0, 24], alle=5, dauer=.9), bei=dict(Galopp=[[26, 0, 0], [18, 0, 0], [8, 0, 0], [2, 0, 0], [0, 0, 0]]))] + [
        dict(knochen=['Ohr' + e, 'Ohr' + e + '1'], schwing=dict(winkel=[2, 6 * s, 3], takt=.13, welle=.3), zucken=dict(winkel=[10, 30 * s, 10 * s], alle=4, dauer=.35), bei=dict(Galopp=[[-14, 24 * s, -10 * s], [0, 0, 0]], Umsehen=[[0, -16 * s, 8 * s], [0, 0, 0]])) for e, s in (('L', 1), ('R', -1))],
    maul=[0, round(float(k2(.64, -.04)[1]) * m, 3), round(float(k2(.64, -.04)[0]) * m, 3)], spitze=dict(vorn=spitze(True), hinten=spitze(False)), musse=dict(Stehen=5, Umsehen=5, Grasen=5, Schnuppern=1))
ank = lambda p, k: dict(knochen=k, versatz=[round((p[0] - ruh[k][0]) * m, 3), round((p[2] - ruh[k][2]) * m, 3), round((-p[1] - ruh[k][1]) * m, 3)])
plan = dict(art=ART, name='Giraffe', glb=f'{ART}.glb', masse=dict(breite=round(float(hi[0] - lo[0]) * m, 2), laenge=round(float(hi[1] - lo[1]) * m, 2), hoehe=round(float(hi[2]) * m, 2), schulter=round(3.02 * m, 2), kopf=round(4.45 * m, 2), hoeheGesenkt=3.6), stufen=[len(N[k]['tri']) for k in ('nah', 'mittel', 'fern')], varianten=var, texturen=dict(normal=f'{ART}-normal.webp', orm=f'{ART}-orm.webp', locken=f'{ART}-locken.webp'), halb=True, rauh=.9, gang=GANG,
    gaenge={k: dict(dauer=round(1 / g['takt'], 2), v=g['v']) for k, g in GANG['gaenge'].items()}, anker=dict(halfter=ank((0, ring[1], ring[2] - .020), 'Kiefer')), zubehoer=dict(halfter='Halfter'), quellen=['Eigene Modellierung (scripts/blender/giraffe_form.py, giraffe_bau.py), keine fremden Dateien'])
open(f'{ZIEL}/{ART}.json', 'w', encoding='utf8').write(json.dumps(plan, ensure_ascii=False, separators=(',', ':'))); sag('fertig', {k: len(v['tri']) for k, v in N.items()})
