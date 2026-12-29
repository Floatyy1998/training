# Labrador, Teil 2: Kopf. Eigene Form, nicht aus der Vorlage: Maße nach Fotos ausgewachsener Labradore (Profil und von vorn, Augenabstand 7,6 cm, Kopflänge 26 cm).
# Die Form ist eine Abstandsfunktion aus wenigen runden Körpern, die weich ineinander laufen. Achsen und Einheit wie in Teil 1: x links, y oben, z vorn, 1 u = 2,95 cm
import numpy as np

stufe = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1))
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
smax = lambda a, b, k: -smin(-a, -b, k)
def ell(p, c, r, w=0):
    """Ellipsoid um c, um die Querachse geneigt (Grad, vorn hoch)"""
    q = p - np.array(c, dtype=float)
    if w: s, k = np.sin(np.radians(w)), np.cos(np.radians(w)); q = np.stack([q[:, 0], q[:, 1] * k - q[:, 2] * s, q[:, 2] * k + q[:, 1] * s], 1)
    r = np.array(r, dtype=float); a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / r ** 2, axis=1); return a * (a - 1) / (b + 1e-9)
def kasten(p, c, h, r, w=0):
    q = p - np.array(c, dtype=float)
    if w: s, k = np.sin(np.radians(w)), np.cos(np.radians(w)); q = np.stack([q[:, 0], q[:, 1] * k - q[:, 2] * s, q[:, 2] * k + q[:, 1] * s], 1)
    q = np.abs(q) - (np.array(h, dtype=float) - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def stab(p, a, b, ra, rb):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float); t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) - (ra + (rb - ra) * t)

AUGE = np.array([1.32, 22.05, 14.92])  # Mitte der linken Lidspalte
BLICK = np.array([.60, .15, .79]) / np.linalg.norm([.60, .15, .79])  # Richtung, in die das linke Auge aus dem Kopf schaut
LIPPE = ([14.6, 15.4, 16.3, 17.0, 17.64, 18.24, 18.75], [18.95, 18.62, 18.52, 18.70, 19.06, 19.46, 19.85])  # Unterrand der Lefzen von hinten nach vorn
def lippe(x, z):
    """Höhe des Lefzenrands: an der Seite tief, vorn unter der Nase in der Mitte hochgezogen"""
    return np.interp(z, *LIPPE) + .34 * np.exp(-(np.asarray(x) / .55) ** 2) * stufe(17.0, 17.9, z)
def fang(p):
    """Oberer Fang samt Lefzen: oben schmaler Nasenrücken, unten breit, vorn stumpf, Unterrand nach LIPPE"""
    x, y, z = p.T; T = np.interp(z, [14.0, 14.9, 15.4, 16.0, 17.0, 18.4], [22.90, 22.62, 22.40, 22.20, 22.04, 21.84]); L = lippe(x, z); wu = np.interp(z, [13.6, 14.6, 16.0, 17.2, 18.4], [1.58, 1.50, 1.36, 1.26, 1.10]); wo = np.interp(z, [14.5, 15.6, 17.0, 18.4], [1.20, 1.00, .88, .80]); w = wu + (wo - wu) * stufe(20.0, 21.9, y); u = L - .9; yc, h = (T + u) / 2, (T - u) / 2; n = 2.6
    d = ((np.abs(x) / w) ** n + (np.abs(y - yc) / h) ** n + 1e-9) ** (1 / n); d = (d - 1) * w; d = smax(d, (z - 18.72 + .30 * np.clip(20.9 - y, 0, 2.5)) * .92, .95); return smax(smax(d, L - y, .34), 13.0 - z, .6)
def oben(P):
    """Schädel, Wangen, oberer Fang mit Lefzen und Nase"""
    p = P.copy(); p[:, 0] = np.sqrt(P[:, 0] ** 2 + 1e-4); x, y, z = p.T
    d = ell(p, (0, 22.25, 12.0), (2.30, 2.10, 2.85), 0)                                         # Hirnschädel
    d = smax(d, y - np.interp(z, [9.5, 10.9, 12.3, 13.4, 14.2], [22.80, 23.55, 23.75, 23.64, 23.32]) + .10 * x ** 2, .7)     # oben flach
    d = smin(d, ell(p, (0, 22.40, 10.35), (.95, .66, .9)), .6)                                   # Hinterhaupt
    d = smin(d, ell(p, (1.32, 20.95, 12.7), (1.02, 1.45, 1.70)), .7)                              # Kaumuskel, Backe
    d = smin(d, ell(p, (.72, 22.40, 13.35), (1.10, 1.05, 1.15), -18), .7)                         # Stirn beidseits der Furche
    d = smin(d, ell(p, (1.26, 22.58, 13.98), (.62, .40, .62), -20), .7)                          # Augenbraue
    d = smin(d, ell(p, (.94, 20.85, 14.3), (.78, 1.15, 1.55)), .95)                              # unter dem Auge
    d = smin(d, fang(p), .5)
    d = smin(d, ell(p, AUGE - BLICK * .40, (.50, .40, .50)), .22)                                # Lider wölben sich über den Augapfel
    d = smin(d, stab(p, (1.45, 23.0, 11.8), (1.85, 22.15, 10.1), .34, .34), .5)                  # Wulst, aus dem das Ohr kommt
    d = smin(d, ell(p, (.55, 20.45, 17.75), (.62, .62, .62)), .45)                               # Schnurrhaarkissen
    d = d + .09 * np.exp(-(x / .30) ** 2) * stufe(11.8, 13.4, z) * stufe(16.2, 14.8, z) * (y > 21)  # Stirnfurche
    d = d + .07 * np.exp(-((x - .95) / .24) ** 2 - ((y - 21.98) / .20) ** 2 - ((z - 15.30) / .34) ** 2)    # innerer Augenwinkel
    d = d - .8 * falten(p) - .05 * np.exp(-((y - 19.55) / .55) ** 2 - ((z - 15.9) / .55) ** 2)                 # Falten, Lefze hängt etwas über
    d = d + .07 * np.exp(-(x / .06) ** 2) * stufe(17.9, 18.2, z) * stufe(21.0, 20.8, y) * stufe(19.9, 20.3, y)          # Rinne unter der Nase
    return nuestern(p, smin(d, nase(p), .10))
def nase(p):
    """Nasenspiegel: vorn flach, oben breiter als unten, mit Flügeln"""
    x, y, z = p.T; q = p.copy(); q[:, 0] = x / (1 + .26 * np.clip((y - 21.25) / .5, -1, .4)); d = kasten(q, (0, 21.30, 18.22), (.66, .56, .56), .34, -6); return smin(d, ell(p, (.44, 21.22, 18.42), (.30, .36, .34)), .15)
FALTEN = (([(21.30, 15.60), (20.60, 15.28), (19.80, 15.02), (19.05, 15.14)], .85), ([(21.62, 14.30), (21.05, 13.86), (20.25, 13.66)], .45), ([(20.25, 14.52), (19.50, 14.42), (18.95, 14.66)], .35))  # Lefzenfalte, Backenfalte, kleine Falte über dem Maulwinkel: Punkte (y, z), Stärke
def falten(P):
    """Hautfalten: Höhe in u, in der Falte unter null, daneben ein kleiner Wulst. An der Kehle zwei lose Längsfalten"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; aus = np.zeros(len(P)); q = np.stack([y, z], 1)
    for L, s in FALTEN:
        L = np.array(L); L = np.stack([np.interp(np.linspace(0, len(L) - 1, 13), np.arange(len(L)), L[:, i]) for i in (0, 1)], 1); D = np.full(len(P), 9.); T = np.zeros(len(P))
        for i in range(12): a, b = L[i], L[i + 1]; t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(q - a - t[:, None] * (b - a), axis=1); m = d < D; D = np.where(m, d, D); T = np.where(m, (i + t) / 12, T)
        aus += s * (np.where(D < 1.1, .40 * np.exp(-((D - .34) / .18) ** 2) - np.exp(-(D / .15) ** 2), 0)) * stufe(0, .2, T) * stufe(1, .75, T) * stufe(.55, .85, x)
    k = stufe(13.8, 12.8, z) * stufe(9.6, 10.8, z) * stufe(19.7, 19.0, y); return .045 * aus + .05 * k * (np.exp(-((x - .62) / .20) ** 2) - np.exp(-((x - .28) / .16) ** 2) - .6 * np.exp(-((x - 1.02) / .16) ** 2))
def loch(p):
    """Abstand zum Nasenloch: vorn rund, nach außen und unten in den seitlichen Schlitz auslaufend"""
    return smin(ell(p, (.29, 21.27, 18.86), (.15, .17, .36)), stab(p, (.34, 21.17, 18.80), (.72, 21.05, 18.42), .075, .045), .06)
def nuestern(p, d):
    return smax(d, -loch(p), .05)
def unten(P):
    """Unterkiefer, schmaler als die Lefzen"""
    p = P.copy(); p[:, 0] = np.sqrt(P[:, 0] ** 2 + 1e-4); x, y, z = p.T; w = np.interp(z, [13.0, 15.5, 17.0, 18.2], [1.55, 1.16, .92, .70]); T = 20.35; B = np.interp(z, [12.5, 14.0, 15.5, 16.6, 17.4, 18.0], [17.80, 18.10, 18.32, 18.50, 18.80, 19.25]); yc, h = (T + B) / 2, (T - B) / 2; n = 2.3; d = ((np.abs(x) / w) ** n + (np.abs(y - yc) / h) ** n + 1e-9) ** (1 / n)
    return smax(smax((d - 1) * w, z - 18.0, .6), 12.4 - z, .8)
def hals(P): return stab(P, (0, 20.5, 11.2), (0, 17.6, 8.6), 1.95, 2.6) - .9 * falten(P)
def alles(P):
    """Außenhaut bei geschlossenem Maul. Hinter dem Maulwinkel gehen Backe und Unterkiefer weich ineinander über"""
    k = .03 + .75 * stufe(16.3, 14.9, P[:, 2]); return smin(smin(oben(P), unten(P), k), hals(P), 1.2)


# ---------- Netz ----------
KOPF_UV, OHR_A, OHR_I = (8, 728, 506, 288), (526, 728, 122, 288), (660, 728, 118, 288)  # freie Plätze in der Textur: Kopfhälfte, Ohr außen, Ohr innen (x, y, Breite, Höhe)
ECKE = 15.7  # Maulwinkel (z)
def tex(t, w, platz): x, y, b, h = platz; return np.stack([(x + t * b) / 1024, 1 - (y + w * h) / 1024], -1)
def verteilt(a, b, n, dichte):
    """n Stellen zwischen a und b, enger dort, wo dichte groß ist"""
    x = np.linspace(a, b, 2000); c = np.concatenate([[0], np.cumsum((dichte(x[1:]) + dichte(x[:-1])) / 2)]); return np.interp(np.linspace(0, c[-1], n), c, x)
def treffer(C, D, weit=5.0):
    """Abstand ab C entlang D bis zur Außenhaut, von außen kommend"""
    r = np.full(len(C), weit); an = np.ones(len(C), bool)
    for _ in range(120):
        i = np.flatnonzero(an)
        if not len(i): break
        d = alles(C[i] + D[i] * r[i, None]); r[i] -= np.clip(d, -.05, .5) * .6; an[i[np.abs(d) < .002]] = False
    return r
def netz(rand, RW, c, ax, kopf):
    """Kopf als Gitter: Ringe vom Halsrand (Punkte rand mit Gewichten RW in der Ebene c, ax) bis zum Fang, vorn ein Fächer zur Nasenspitze. Rückgabe: Ecken ohne Halsrand, Dreiecke (Halsrand zuerst), Texturorte, Gewichte"""
    halb = verteilt(0, np.pi, 53, lambda w: 1 + 1.3 * np.exp(-((w - 1.02) / .30) ** 2) + .5 * np.exp(-((w - 2.45) / .30) ** 2)); W = np.concatenate([halb, 2 * np.pi - halb[-2:0:-1]]); M = len(W)
    weg = np.array([c, (0, 20.55, 10.3), (0, 20.95, 11.6), (0, 20.95, 13.0), (0, 20.75, 15.0), (0, 20.55, 16.9)]); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(weg, axis=0), axis=1))]); s = verteilt(0, l[-1], 68, lambda x: 1 + 1.7 * np.exp(-((x - np.interp(14.9, weg[:, 2], l)) / .75) ** 2))[1:]
    C = np.stack([np.interp(s, l, weg[:, i]) for i in range(3)], 1); k0 = np.arctan2(ax[1], ax[2]); k = k0 * (1 - stufe(0, 4.3, s)); n = np.stack([0 * k, np.sin(k), np.cos(k)], 1); th = verteilt(0, np.pi / 2, 30, lambda x: 1 + 0 * x)[1:-1]
    C = np.concatenate([C, np.repeat(weg[-1:], len(th), 0)]); e2 = np.stack([0 * k, np.cos(k), -np.sin(k)], 1); e2 = np.concatenate([e2, np.repeat([[0, 1, 0]], len(th), 0)]); nn = np.concatenate([0 * k, np.sin(th)]); q = np.concatenate([0 * k + 1, np.cos(th)]); K = len(C)
    D = (np.sin(W)[None, :, None] * np.array([1., 0, 0]) + np.cos(W)[None, :, None] * e2[:, None]) * q[:, None, None] + nn[:, None, None] * np.array([0, 0, 1.]); r = treffer(np.repeat(C, M, 0), D.reshape(-1, 3)).reshape(K, M)
    # Übergang zum Hals: Der Ring wächst aus der vorhandenen Schnittkante heraus
    q0 = rand - c; f1 = np.array([1., 0, 0]); f2 = np.cross(ax, f1); w0 = np.arctan2(q0 @ f1, q0 @ f2) % (2 * np.pi); o = np.argsort(w0); w0, r0 = w0[o], np.linalg.norm(q0, axis=1)[o]; per = lambda v: np.array([np.interp(W, np.concatenate([[w0[-1] - 2 * np.pi], w0, [w0[0] + 2 * np.pi]]), np.concatenate([[u[-1]], u, [u[0]]])) for u in np.atleast_2d(v)]); rl = per(r0)[0]; t = stufe(0, 2.6, s)[:, None]; r[:len(s)] = rl * (1 - t) + r[:len(s)] * t
    P = (C[:, None] + D * r[..., None]).reshape(-1, 3); spitze = weg[-1] + np.array([0, 0, 1.]) * treffer(weg[-1:], np.array([[0, 0, 1.]]))[0]; P = np.concatenate([P, spitze[None]]); G = per(RW[o].T).T; G = np.repeat(G[None], K, 0); t = np.concatenate([stufe(.2, 3.2, s), np.ones(len(th))])[:, None, None]; G = G * (1 - t); G[..., kopf] += t[..., 0]; G = np.concatenate([G.reshape(-1, RW.shape[1]), np.eye(RW.shape[1])[kopf][None]])
    # Texturort: Länge entlang des Kopfs, im Gesicht mehr Platz als am Hals. Beide Hälften teilen sich das Bild
    st = np.linalg.norm(np.diff(np.concatenate([[c], C + 1.6 * D[:, 0]]), axis=0), axis=1) * np.interp(C[:, 2], [10.5, 13.5], [.55, 1.15]); T = np.cumsum(st); T = (T / (T[-1] + .1)); wv = np.minimum(W, 2 * np.pi - W) / np.pi; UE = tex(np.repeat(T, M), np.tile(wv, K), KOPF_UV); nr = len(rand); F, U = [], []; at = lambda i, j: nr + i * M + j % M
    for i in range(K - 1):
        for j in range(M):
            a, b, d, e = at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j); F += [(a, e, d), (a, d, b)] if (j < M // 2) else [(a, e, b), (e, d, b)]
    F = np.array(F); U = UE[F - nr]; sp = nr + K * M; fa = np.array([(at(K - 1, j), sp, at(K - 1, j + 1)) for j in range(M)]); us = np.stack([UE[fa[:, 0] - nr], tex(np.ones(M), (wv + np.roll(wv, -1)) / 2, KOPF_UV), UE[fa[:, 2] - nr]], 1); F, U = np.concatenate([F, fa]), np.concatenate([U, us])
    # Reißverschluss zwischen Schnittkante und erstem Ring, beide nach Winkel sortiert
    Z, ZU, a, b = [], [], 0, 0; wo = np.concatenate([w0, w0[:1] + 2 * np.pi]); wr = np.concatenate([W, [2 * np.pi]]); start = int(np.argmin(np.abs(w0))); u0 = lambda w: tex(0., min(w, 2 * np.pi - w) / np.pi, KOPF_UV)
    while a < nr or b < M:
        nimm = b >= M or (a < nr and wo[a + 1] <= wr[b + 1]); v0, v1 = o[a % nr], nr + b % M; wa, wb = wo[a], wr[b]
        if nimm: Z.append((v0, v1, o[(a + 1) % nr])); ZU.append((u0(wa % (2 * np.pi)), UE[b % M], u0(wo[a + 1] % (2 * np.pi)))); a += 1
        else: Z.append((v0, v1, nr + (b + 1) % M)); ZU.append((u0(wa % (2 * np.pi)), UE[b % M], UE[(b + 1) % M])); b += 1
    F = np.concatenate([np.array(Z), F]); U = np.concatenate([np.array(ZU), U]); PA = np.concatenate([rand, P]); m = np.cross(PA[F[:, 1]] - PA[F[:, 0]], PA[F[:, 2]] - PA[F[:, 0]]); mi = PA[F].mean(1); mw = np.stack([0 * mi[:, 0], np.interp(mi[:, 2], weg[:, 2], weg[:, 1]), np.minimum(mi[:, 2], weg[-1, 2])], 1); falsch = (m * (mi - mw)).sum() < 0
    if falsch: F, U = F[:, ::-1], U[:, ::-1]
    return P, F, U, G


# Ohr: Stützpunkte des linken Ohrs, Zeilen von der Wurzel zur Spitze, Spalten von der Vorderkante zur Hinterkante. Vorn liegt es an der Backe an, hinten steht es ab
OHR = np.array([[(1.10, 23.10, 12.1), (1.30, 23.15, 11.3), (1.50, 22.80, 10.5), (1.6, 22.25, 9.9)],
                [(1.75, 23.05, 12.5), (2.30, 23.40, 11.5), (2.60, 22.95, 10.4), (2.55, 22.10, 9.65)],
                [(2.30, 22.35, 13.0), (2.78, 22.30, 11.8), (3.12, 21.75, 10.5), (3.25, 21.00, 9.60)],
                [(2.40, 21.05, 13.5), (2.98, 20.90, 12.2), (3.52, 20.45, 10.9), (3.98, 19.95, 10.0)],
                [(2.40, 19.80, 13.75), (2.78, 19.55, 13.0), (3.08, 19.36, 12.3), (3.36, 19.24, 11.65)],
                [(2.44, 18.55, 13.60), (2.47, 18.44, 13.48), (2.51, 18.42, 13.34), (2.57, 18.50, 13.18)]])
OHR[1:] = np.array([12.35 * 0, 23.1, 12.35]) * np.array([0, 1, 1]) + (OHR[1:] - np.array([0, 23.1, 12.35])) * np.array([1, .90, .90]); OHR[2:4, 3, 2] += .28; OHR[4, 2:, 2] += (.16, .36); OHR[4, 2:, 1] += (-.05, -.10)  # Hinterkante schräg zur Spitze
def ohr(sx, n=17, m=13):
    """Dünner Lappen aus zwei Blättern mit gemeinsamem Rand. Rückgabe: Ecken, Dreiecke, Texturorte, Anteil Wurzel zu Spitze"""
    def spline(A, t):  # Catmull-Rom entlang der ersten Achse
        A = np.concatenate([2 * A[:1] - A[1:2], A, 2 * A[-1:] - A[-2:-1]]); x = t * (len(A) - 3); i = np.minimum(x.astype(int), len(A) - 4); u = (x - i).reshape(-1, *[1] * (A.ndim - 1)); a, b, c, d = A[i], A[i + 1], A[i + 2], A[i + 3]; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    t, w = np.linspace(0, 1, n), .5 - .5 * np.cos(np.linspace(0, np.pi, m)) * .97; w = (w - w[0]) / (w[-1] - w[0]); G = spline(OHR, t); G = spline(G.transpose(1, 0, 2), w).transpose(1, 0, 2); d = oben(G.reshape(-1, 3)).reshape(n, m); soll = .13 * stufe(.1, .3, t)[:, None]; G[..., 0] += (np.maximum(0, soll - d) + np.maximum(-.45, np.minimum(0, .09 - d)) * stufe(.42, .0, w)[None] * stufe(.98, .62, t)[:, None]) * np.maximum(stufe(.12, .3, t)[:, None], stufe(.03, .12, t)[:, None] * stufe(.42, .0, w)[None])  # vorn an die Backe gelegt
    N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N = N if N[n // 2, m // 2, 0] > 0 else -N; rand = np.zeros((n, m), bool); rand[-1] = rand[:, 0] = rand[:, -1] = True; di = .10 * np.sqrt(np.clip(1 - np.abs(2 * w - 1) ** 3, 0, 1))[None] * np.sqrt(np.clip(1 - (t[:, None]) ** 6, 0, 1)); A, I = G + N * di[..., None] * .6, G - N * di[..., None] * .4
    P = [A.reshape(-1, 3)]; ii = np.arange(n * m).reshape(n, m).copy(); frei = ~rand; ii[frei] = n * m + np.arange(frei.sum()); P = np.concatenate([A.reshape(-1, 3), I[frei]]); ia = np.arange(n * m).reshape(n, m); T, B = np.meshgrid(t, w, indexing='ij'); ua, ui = tex(B, T, OHR_A), tex(B, T, OHR_I); F, U = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            for x in ((0, 1, 2), (0, 2, 3)): F.append([ia[q[y]] for y in x]); U.append([ua[q[y]] for y in x]); F.append([ii[q[y]] for y in x[::-1]]); U.append([ui[q[y]] for y in x[::-1]])
    F, U = np.array(F), np.array(U); m0 = np.cross(P[F[0::2][:, 1]] - P[F[0::2][:, 0]], P[F[0::2][:, 2]] - P[F[0::2][:, 0]]); F, U = (F, U) if m0[:, 0].sum() > 0 else (F[:, ::-1], U[:, ::-1]); Tl = np.concatenate([T.ravel(), T[frei]])
    if sx < 0: P = P * np.array([-1, 1, 1]); F, U = F[:, ::-1], U[:, ::-1]
    return P, F, U, Tl


# ---------- Tasthaare ----------
def tupfen():
    """Wurzeln der Schnurrhaare auf der linken Lefze, in fünf Reihen. Rückgabe: Punkte, Außenrichtung"""
    q = [(20.72 - .29 * j - .035 * i, 17.80 - .07 * abs(j - 2) - .36 * i) for j, n in enumerate((3, 4, 5, 5, 4)) for i in range(n)]; q = np.array(q) + np.random.default_rng(9).normal(size=(len(q), 2)) * .045; C = np.array([(0, y, z) for y, z in q]); D = np.array([(1, 0, .30)] * len(q)) / np.hypot(1, .30); return aussen(C + D * treffer(C, D)[:, None])
def aussen(P):
    N = np.stack([alles(P + e) - alles(P - e) for e in np.eye(3) * .02], 1); return P, N / np.linalg.norm(N, axis=1)[:, None]
def tasthaare():
    """Feine Haare an der linken Lefze: Liste (Wurzel, Richtung, Bogen, Länge, am Unterkiefer)"""
    P, N = tupfen(); aus = []; R = np.random.default_rng(4)
    for k, (p, n) in enumerate(zip(P, N)):
        if k not in (2, 5, 6, 9, 11, 14, 16, 19, 20): continue  # die übrigen sind zu kurz, um aufzufallen
        w = n * .75 + np.array([.25, -.20, -.10]) + R.normal(size=3) * .10; aus.append((p, w / np.linalg.norm(w), np.array([.02, -.30, -.28]), .85 + .30 * (18 - p[2]) + .35 * R.random(), False))
    return aus


# ---------- schnelle Vorschau, ohne Blender ----------
def ansicht(f, grad, n=400, mitte=(0, 20.6, 14.2), breit=10.5, hoch=0, nick=0):
    a, e = np.radians(grad), np.radians(hoch); v = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); o = np.cross(v, r); g = (np.arange(n) + .5) / n - .5; X, Y = np.meshgrid(g, -g); ni = np.radians(nick); X, Y = X * np.cos(ni) - Y * np.sin(ni), Y * np.cos(ni) + X * np.sin(ni); P = np.array(mitte) + v * 9 + (r * X[..., None] + o * Y[..., None]).reshape(-1, 3) * breit; t = np.zeros(len(P)); an = np.ones(len(P), bool)
    for _ in range(70):
        i = np.flatnonzero(an)
        if not len(i): break
        d = f(P[i] - v * t[i, None]); t[i] += d * .75; an[i[(d < .004) | (t[i] > 18)]] = False
    Q = P - v * t[:, None]; tr = t < 17.5; N = np.zeros_like(Q); h = .015
    for k in range(3): E = np.zeros(3); E[k] = h; N[tr, k] = f(Q[tr] + E) - f(Q[tr] - E)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; L1, L2 = v * .55 + o * .75 - r * .45, v * .3 + r * .9; L1, L2 = L1 / np.linalg.norm(L1), L2 / np.linalg.norm(L2); c = .16 + .72 * np.clip(N @ L1, 0, 1) + .16 * np.clip(N @ L2, 0, 1); return np.where(tr, c, 1).reshape(n, n), Q.reshape(n, n, 3), tr.reshape(n, n)
def png(pfad, B):
    import struct, zlib; B = (np.clip(B, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8); h, w = B.shape[:2]; B = np.stack([B] * 3, -1) if B.ndim == 2 else B; roh = b''.join(b'\0' + B[i].tobytes() for i in range(h)); k = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + k(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + k(b'IDAT', zlib.compress(roh)) + k(b'IEND', b''))
def farbe(c, Q, tr):
    """Augen und Nase andeuten, damit sich die Vorschau beurteilen lässt"""
    B = np.stack([c * .95, c * .85, c * .66], -1); q = Q.copy(); q[..., 0] = np.abs(q[..., 0]); na = (nase(q.reshape(-1, 3)).reshape(c.shape) < .03) & tr; B[na] = (c[:, :, None] * np.array([.22, .16, .15]))[na]; d = (q - AUGE) / np.array([.34, .15, .5]); au = (np.linalg.norm(d, axis=-1) < 1) & tr; B[au] = .03; return B
if __name__ == '__main__':
    import sys; T = []
    for g, h, w in ((0, 18, 0), (-22, 16, 0), (-90, 0, 14)): c, Q, tr = ansicht(alles, g, hoch=h, nick=w); T.append(farbe(c, Q, tr))
    png(sys.argv[1], np.concatenate(T, 1))
