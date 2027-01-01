# Labrador für die 3D-Welt: Modell in vier Netzen, Farben (hellgelb, schokobraun, schwarz), Fellrichtung, Halsband und Bewegungsplan im gemeinsamen Tierformat (src/welt/tiere/tiere.ts).
# Ausgangsnetz des Körpers: "Dog" von Yury Misiyuk, CC BY 4.0, https://sketchfab.com/3d-models/dog-a89b49b3d9c647a8805d8d5287f47f48. Verändert: erwachsene Maße, eigener Kopf mit Ohren, Texturorte, Krallen, Farben, Fell, Skelett. Alle Bilder sind selbst gemalt.
# Aufruf: blender -b --factory-startup -P hund_labrador.py -- <Quelle.glb> <Zielordner>. Danach hund_pack.mjs für die WebP-Bilder
import os, sys, json, math, time, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import hund_labrador_form as L
import hund_labrador_kopf as K
from tiere_lib import Strichfeld
from hund_labrador_form import V, norm, stufe, glatt, kanten, normalen, lippe, MASS, WIDER, NEU, BODEN

GR = 1024; HAUT, NASE, AUGE, MUND, ZUNGE, ZAHN, KRALLE, HAARE = range(8); hexf = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
# Plätze in der Textur für die kleinen Teile (x, y, Breite, Höhe in Bildpunkten), rechts neben Kopf und Ohren
PLATZ = {NASE: (792, 728, 130, 112), AUGE: (934, 728, 82, 82), MUND: (792, 852, 96, 160), ZUNGE: (900, 852, 72, 160), ZAHN: (984, 822, 16, 16), KRALLE: (984, 850, 16, 16), HAARE: (984, 878, 16, 16)}
SCHALENHELL = dict(gelb=.10, schoko=.18, schwarz=.18)  # Die Fellschalen dunkeln zur Wurzel ab. So viel heller ist dort die Farbe, damit Kopf und Körper gleich wirken
SCHALEN = [4, 8]  # Zahl der Fellschalen bei Stufe 2 und 3. Grenze für ein Begleittier: 40.000 gezeichnete Dreiecke, siehe scripts/welt/tier-last.ts
FARBEN = [('gelb', 'Hellgelb'), ('schoko', 'Schokobraun'), ('schwarz', 'Schwarz')]
# Fell: dunkel, mittel, hell. Dazu Leder (Nase, Lider, Lippen), Iris, Krallen
TON = dict(gelb=('#cd9a70', '#e6c1a1', '#f2dccb', '#2c2524', '#3b2216', '#4a403c'), schoko=('#3a261d', '#624438', '#8f6a55', '#4a342c', '#583317', '#4a362c'), schwarz=('#161517', '#252427', '#48464c', '#19181b', '#2f1b10', '#262428'))
Z0 = .40  # so weit liegt die Mitte zwischen den Füßen hinter dem Nullpunkt der Vorlage


def rausch(P, f, saat=0):
    """Weiches Rauschen im Raum, etwa -1..1"""
    Q = P * f + saat * 17.3; i = np.floor(Q).astype(np.int64); u = Q - i; u = u * u * (3 - 2 * u); w = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): h = (i[:, 0] + a) * 374761393 + (i[:, 1] + b) * 668265263 + (i[:, 2] + c) * 2147483647 + saat * 1274126177; h = (h ^ (h >> 13)) * 1274126177; h = (h ^ (h >> 16)) & 0xffff; w = w + h / 65535 * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
    return w * 2 - 1


def ort(uv, teil): x, y, b, h = PLATZ[teil]; return np.stack([(x + uv[:, 0] * b) / GR, 1 - (y + uv[:, 1] * h) / GR], 1)


class Netz:
    """Sammelt Ecken: Lage, Normale, Texturort, Gewichte, Art, Fell (Länge, Strich) und Flächen"""
    def __init__(s): s.t = {k: [] for k in 'PNUWAF'}; s.n = 0
    def dazu(s, P, N, U, W, F, art):
        for k, v in zip('PNUWAF', (P, N, U, W, np.full(len(P), art), np.asarray(F) + s.n)): s.t[k].append(v)
        s.n += len(P)
    def fertig(s): [setattr(s, k, np.concatenate(v)) for k, v in s.t.items()]; return s


def raster(U, w, P):
    """Fläche aus einem Gitter von Punkten (u, w)"""
    F = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1) for i in range(U - 1) for j in range(w - 1)] + [(i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(U - 1) for j in range(w - 1)]; return np.array(F)


def richtig(P, F, aussen):
    """Dreiecke so drehen, dass sie im Mittel in Richtung aussen zeigen (Vektor oder je Ecke)"""
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); a = np.asarray(aussen); a = a[F].mean(1) if a.ndim == 2 else a; return F if (n * a).sum() > 0 else F[:, ::-1]


def maul(d, namen, fein):
    """Gaumen, Mundboden, Zunge und untere Zähne"""
    ix = {n: i for i, n in enumerate(namen)}; aus = []; ra = np.array([0, .035, .08, .16, .28, .42, .58, .78, 1]) if fein else np.linspace(0, 1, 5); q = np.array([-1, -.93, -.84, -.62, -.3, 0, .3, .62, .84, .93, 1]) if fein else np.linspace(-1, 1, 5)
    def an(k, h):  # Punkt auf dem Lippenrand, h: 0 vorn in der Mitte, 1 Maulwinkel, je Seite
        R = d['P'][d[k]]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]); j = int(np.argmax(R[:, 0] > 0)); s0 = s[j - 1] + (s[j] - s[j - 1]) * -R[j - 1, 0] / (R[j, 0] - R[j - 1, 0]); f = lambda t: np.stack([np.interp(t, s, R[:, i]) for i in range(3)], 1); return f(s0 * (1 - h)), f(s0 + (s[-1] - s0) * h)  # genau auf dem Lippenrand, sonst sieht man durch den Spalt
    kw = d['kiefer']
    for k, oben in (('oben', True), ('unten', False)):
        r, l = an(k, ra); m = (r + l) / 2; P = m[:, None] + q[None, :, None] * ((l - r) / 2)[:, None]; tief = (1 - np.abs(q) ** 4)[None]; vorn = stufe(0, .3, ra)[:, None]; hub = (.62 if oben else .02) * (.35 + .65 * vorn); hub = np.maximum(hub, np.clip(m[0, 1] - m[:, 1] + .12, 0, 1.1)[:, None] * stufe(0, .12, ra)[:, None]) if oben else hub; innen = np.minimum((1 - np.abs(q))[None] * np.linalg.norm((l - r) / 2, axis=1)[:, None], ra[:, None] * 3.2); P[..., 1] += tief * hub if oben else (.30 * stufe(0, .10, innen) - .30 * stufe(.14, .36, innen)) * stufe(1, .7, ra)[:, None]; P[..., 2] -= tief * .35 * (1 - vorn); uv = np.stack(np.meshgrid(ra * (.48) + (0 if oben else .5), (q + 1) / 2, indexing='ij'), -1).reshape(-1, 2)[:, ::-1]
        P = P.reshape(-1, 3); W = np.zeros((len(P), len(namen))); rr = np.repeat(ra, len(q)); w0 = float(kw[d[k][0]]); w = np.where(oben, 0, 1) * np.ones(len(P)); w = w + (w0 - w) * stufe(.78, 1, rr); W[:, ix['Kiefer']] = w; W[:, ix['Kopf']] = 1 - w; F = richtig(P, raster(len(ra), len(q), P), V(0, -1 if oben else 1, 0)); aus.append((P, normalen(P, F), ort(uv, MUND), W, F, MUND))
        if oben: dach = (P[-len(q):], uv[-len(q):], W[-len(q):])
    # Rachenwand: schließt die Öffnung zwischen Gaumen und Mundboden, sonst sieht man von vorn durch den Kopf
    PR = np.concatenate([dach[0], P[-len(q):]]); FR = richtig(PR, raster(2, len(q), PR), V(0, 0, 1)); aus.append((PR, normalen(PR, FR), ort(np.concatenate([dach[1], uv[-len(q):]]), MUND), np.concatenate([dach[2], W[-len(q):]]), FR, MUND))
    # Zunge: in der herausgestreckten Lage gebaut, dann um den tief liegenden Drehpunkt zurückgezogen. So schiebt sie sich beim Laufen allein durch Drehen des Knochens nach vorn
    # Zunge: folgt dem Mundboden, steigt über die unteren Zähne und Lippe und fällt davor ein kurzes Stück ab
    n, k = (15, 12) if fein else (7, 5); a = np.linspace(0, 2 * math.pi, k, endpoint=False); L_ = np.array([(15.4, 19.0), (16.4, 18.92), (17.0, 19.26), (17.35, 19.60), (17.65, 19.78), (17.93, 19.74), (18.18, 19.52), (18.34, 19.22)]); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L_, axis=0), axis=1))]); u = np.linspace(0, s_[-1], 200); lin = np.stack([np.interp(u, s_, L_[:, i]) for i in (0, 1)], 1); kern = np.exp(-(np.arange(-24, 25) / 10) ** 2); kern /= kern.sum(); lin = np.stack([np.convolve(np.pad(lin[:, i], 24, mode='reflect', reflect_type='odd'), kern, 'valid') for i in (0, 1)], 1); t = np.linspace(0, 1, n) ** .85; zz, yy = (np.interp(t, np.linspace(0, 1, 200), lin[:, i]) for i in (0, 1)); br = np.interp(t, [0, .5, .78, .88, .95, .985, 1], [.60, .68, .66, .60, .46, .30, .12]); di = np.interp(t, [0, .3, .6, .85, 1], [.10, .20, .16, .11, .05]); T = np.stack([0 * t, np.interp(t, np.linspace(0, 1, 200), np.gradient(lin[:, 1])), np.interp(t, np.linspace(0, 1, 200), np.gradient(lin[:, 0]))], 1); T /= np.linalg.norm(T, axis=1)[:, None]; No = np.stack([0 * t, T[:, 2], -T[:, 1]], 1)
    P = np.stack([V(0, yy[i], zz[i]) + V(math.cos(x) * br[i], 0, 0) + No[i] * (math.sin(x) * di[i] - (0 if math.sin(x) < 0 else .30 * di[i] * math.exp(-(math.cos(x) / .22) ** 2)) + .07 * math.cos(x) ** 2) for i in range(n) for x in a]); uv = np.stack([np.tile((np.cos(a) + 1) / 2, n), np.repeat(t, k)], 1); w = math.radians(-ZUNGE_AUS); q_ = P - ZUNGE_ORT; P = ZUNGE_ORT + np.stack([q_[:, 0], q_[:, 1] * math.cos(w) - q_[:, 2] * math.sin(w), q_[:, 2] * math.cos(w) + q_[:, 1] * math.sin(w)], 1)
    F = np.array([x for i in range(n - 1) for j in range(k) for x in ((i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k), (i * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k))]); mi = P.mean(0); F = F if np.einsum('ij,ij->i', P[F[:, 0]] - mi, np.cross(P[F[:, 1]] - mi, P[F[:, 2]] - mi)).sum() > 0 else F[:, ::-1]; W = np.zeros((len(P), len(namen))); W[:, ix['Zunge']] = 1;  # alle Dreiecke gleich herum: einzeln gedreht gäbe es in der Rille ein Loch
    aus.append((P, normalen(P, F), ort(uv, ZUNGE), W, F, ZUNGE))
    if fein:
        r, l = an('unten', np.array([.10, .22, .40])); W1 = np.zeros((1, len(namen))); W1[0, ix['Kiefer']] = 1
        for (x, y, z), h, b in [(p, *g) for s_ in (r, l) for p, g in zip(s_, ((.13, .05), (.26, .075), (.13, .08)))]:
            c = V(x * .86, y + .24, z - .13); P = np.array([c + V(math.cos(w) * b, 0, math.sin(w) * b) for w in np.linspace(0, 6.283, 5, endpoint=False)] + [c + V(0, h, .02)]); F = np.array([(i, (i + 1) % 5, 5) for i in range(5)]); F = richtig(P, F, P - c); aus.append((P, normalen(P, F), ort(np.full((6, 2), .5), ZAHN), np.repeat(W1, 6, 0), F, ZAHN))
    return aus
ZUNGE_AUS, ZUNGE_ORT = 16.0, V(0, 15.1, 16.4)


def augapfel(a, namen, fein):
    """Vorderer Teil des Augapfels hinter dem Lidrand. Texturort: Mitte ist die Pupille"""
    ring, seg = (7, 20) if fein else (3, 10); R = .62; n = norm(a['n'] + V(0, 0, .12)); m = a['mitte'] - a['n'] * (R + .035); e2 = norm(V(0, 1, 0) - n * n[1]); e1 = np.cross(e2, n); P = [m + n * R]; U = [(.5, .5)]; F = []
    for r in range(1, ring + 1):
        th = r / ring * math.radians(66)
        for s in range(seg): ph = s / seg * 2 * math.pi; P.append(m + R * (n * math.cos(th) + (e1 * math.cos(ph) + e2 * math.sin(ph)) * math.sin(th))); U.append((.5 + .5 * r / ring * math.cos(ph), .5 - .5 * r / ring * math.sin(ph)))
    at = lambda r, s: 1 + (r - 1) * seg + s % seg
    for s in range(seg):
        F.append((0, at(1, s), at(1, s + 1)))
        for r in range(1, ring): F += [(at(r, s), at(r + 1, s), at(r + 1, s + 1)), (at(r, s), at(r + 1, s + 1), at(r, s + 1))]
    P = np.array(P); W = np.zeros((len(P), len(namen))); W[:, namen.index('Kopf')] = 1; return P, (P - m) / R, ort(np.array(U), AUGE), W, richtig(P, np.array(F), P - m), AUGE


def tasthaare(namen):
    """Schnurrhaare als dünne, gebogene Spieße mit drei Seiten"""
    A, F, w = [], [], []
    for sx in (1, -1):
        for o, r, bo, l, unten in K.tasthaare():
            e = np.cross(r, [0, 1, 0]); e /= np.linalg.norm(e); u = np.cross(e, r); k = len(A); mi = [o - r * .04, o + r * l * .5 + bo * l * .18, o + r * l * .93 + bo * l * .80]
            for i in range(2): A += [(mi[i] + (e * math.cos(x) + u * math.sin(x)) * (.0085, .006)[i]) * (sx, 1, 1) for x in (0, 2.094, 4.189)]
            A.append(mi[2] * (sx, 1, 1)); f = [q for a in range(3) for b in ((a + 1) % 3,) for q in ((k + a, k + b, k + 3 + b), (k + a, k + 3 + b, k + 3 + a), (k + 3 + a, k + 3 + b, k + 6))]; f = np.array(f); q = np.array(A); m = (q[k:k + 6].mean(0)); f = f if (np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]) * (q[f].mean(1) - m - (q[f].mean(1) - m) @ np.outer(r * (sx, 1, 1), r * (sx, 1, 1)))).sum() > 0 else f[:, ::-1]; F.append(f); w += ['Kiefer' if unten else 'Kopf'] * 7
    A, F = np.array(A), np.concatenate(F); W = np.zeros((len(A), len(namen))); W[np.arange(len(A)), [namen.index(x) for x in w]] = 1; return A, normalen(A, F), ort(np.full((len(A), 2), .5), HAARE), W, F, HAARE


def krallen(P, W, namen):
    """Vier kleine Krallen je Pfote, an der Spitze jeder Zehe"""
    aus = []
    for vh in 'VH':
        for s, sx in (('L', 1), ('R', -1)):
            k = namen.index('Zehen' + vh + s); m = (W[:, k] > .6) & (P[:, 1] < BODEN + 1.0) & (P[:, 1] > BODEN + .22); Q = P[m]; x0, x1 = np.percentile(Q[:, 0], [2, 98]); g = np.linspace(x0, x1, 5)
            for i in range(4):
                q = Q[(Q[:, 0] >= g[i]) & (Q[:, 0] <= g[i + 1])]; o = q[q[:, 2].argmax()]; c = V((g[i] + g[i + 1]) / 2 * .6 + o[0] * .4, BODEN + max(.28, min(o[1] - BODEN, .56)), o[2] - .10); A = []
                for t, r in ((0, .13), (.5, .10)):
                    for w in np.linspace(0, 2 * math.pi, 5, endpoint=False): A.append(c + V(math.cos(w) * r * .75, math.sin(w) * r - .18 * t * t, .42 * t))
                A.append(c + V(0, -.24, .40)); A = np.array(A); F = np.array([x for j in range(5) for x in ((j, (j + 1) % 5, 5 + (j + 1) % 5), (j, 5 + (j + 1) % 5, 5 + j), (5 + j, 5 + (j + 1) % 5, 10))]); w = np.zeros((len(A), len(namen))); w[:, k] = 1; F = richtig(A, F, A - A.mean(0)); aus.append((A, normalen(A, F), ort(np.full((len(A), 2), .5), KRALLE), w, F, KRALLE))
    return aus


def strich(P, N, G):
    """Wohin das Fell liegt: am Rumpf nach hinten unten, am Hals und an den Läufen nach unten, am Kopf von der Nase weg, an Ohr und Rute zur Spitze"""
    n = len(P); g = lambda *k: sum(G.get(x, 0) for x in k) + np.zeros(n); D = np.zeros((n, 3)); a = lambda v, w: D.__iadd__(np.asarray(v, dtype=float) * w[:, None]); se = np.clip(P[:, 0] / 3.5, -1, 1); vo = stufe(5.0, 8.5, P[:, 2])
    a(np.stack([se * .12, -.22 - .7 * vo, -1 + 1.05 * vo], 1), g('Becken', 'Ruecken', 'Brust', 'SchulterL', 'SchulterR')); a([0, -1, -.5], g('OberarmL', 'OberarmR', 'OberschenkelL', 'OberschenkelR')); a([0, -1, -.16], g(*[k + x for k in ('Unterarm', 'Mittelhand', 'Unterschenkel', 'Mittelfuss') for x in 'LR'])); a([0, -.45, 1], g('ZehenVL', 'ZehenVR', 'ZehenHL', 'ZehenHR')); a(norm(V(*NEU['Hals1']) - V(*NEU['Kopf'])) + V(0, -.45, 0), g('Hals1', 'Hals2'))
    f = P[:, 2] - NEU['Kopf'][2]; a(np.stack([np.clip(P[:, 0] / 1.8, -1, 1) * .5, -.15 - .5 * stufe(4.5, 2, f), 0 * f - 1], 1), g('Kopf', 'Kiefer')); a([0, -1, .08], 2.2 * g('OhrL', 'OhrR', 'OhrL1', 'OhrR1')); R = L.rute_neu()
    for i in range(5): a(1.3 * norm(R[i + 1] - R[i]), g('Schwanz%d' % (i + 1)))
    D -= N * (D * N).sum(1)[:, None]; return D / (np.linalg.norm(D, axis=1)[:, None] + 1e-6)


def felllaenge(P, N, G, auge, hb, schalen=True):
    """Länge des Fells in Metern: am Körper kurz und dicht, an Hals, Brust, Schenkeln und Rute etwas länger, im Gesicht ganz kurz"""
    g = lambda *k: sum(G.get(x, 0) for x in k) + np.zeros(len(P)); f = P[:, 2] - NEU['Kopf'][2]; kopf = g('Kopf', 'Kiefer'); ohr = g('OhrL', 'OhrR', 'OhrL1', 'OhrR1'); rute = g(*['Schwanz%d' % i for i in range(1, 6)]); lauf = g(*[k + x for k in ('Unterarm', 'Unterschenkel') for x in 'LR']); fuss = g(*[k + x for k in ('Mittelhand', 'ZehenV', 'Mittelfuss', 'ZehenH') for x in 'LR']); hals = g('Hals1', 'Hals2')
    l = np.full(len(P), .0108); l += (.0122 - l) * hals; l = l + .0012 * stufe(6.0, 8.0, P[:, 2]) * stufe(17, 13, P[:, 1]) * (1 - kopf); l = l + .0016 * g('OberschenkelL', 'OberschenkelR') * stufe(-.2, -.7, N[:, 2]); l += (.0126 - l) * rute; l = np.minimum(l, .0127); l += (.0078 + .002 * stufe(0, -.7, N[:, 2]) - l) * lauf; l += (.0048 - l) * fuss
    l += (.0075 - .0048 * stufe(1.8, 5.0, f) - l) * kopf; l += (.0068 - l) * np.clip(ohr, 0, 1); d = lidabstand(P, auge); l *= .22 + .78 * stufe(.08, .75, d); l = np.where(d < .05, 0, l)
    h = P[:, 1] - lippe(P[:, 0], P[:, 2]); l = l * np.where((kopf > .5) & (P[:, 2] > L.ECKE), .35 + .65 * stufe(.06, .45, np.abs(h)), 1); l = np.where(nasenfeld(P) > .15, 0, l); l = np.where((P[:, 1] < BODEN + .16) & (N[:, 1] < -.4), 0, l)
    if schalen: l = np.where(np.clip(ohr, 0, 1) > .5, l, l * stufe(.0046, .0072, l))
    q = (P - hb['mitte']) @ hb['achse']; return np.where(np.linalg.norm(P - hb['mitte'], axis=1) < hb['radius'] * 1.9, l * (.20 + .80 * stufe(hb['hoehe'] * .52, hb['hoehe'] * .5 + .62, np.abs(q))), l)


seite = lambda P: np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
def nasenfeld(P):
    """1 auf dem Nasenspiegel, am Rand schnell auf 0"""
    return stufe(.13, .05, K.nase(seite(P))) * (P[:, 2] > 17.2)
nasenloch = lambda P: stufe(.10, -.02, K.loch(seite(P)))


def lidabstand(P, auge):
    """Abstand zum nächsten Lidrand"""
    aus = np.full(len(P), 9.0)
    for a in auge:
        nah = np.linalg.norm(P - a['mitte'], axis=1) < 1.6; R = a['randP']; R = np.concatenate([R * (1 - t) + np.roll(R, -1, 0) * t for t in (0, .25, .5, .75)]); aus[nah] = np.minimum(aus[nah], np.sqrt(((P[nah][:, None] - R[None]) ** 2).sum(-1)).min(1))
    return aus


def verkleinern(o, ziel, schutz):
    tri = len(o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, ziel / tri); m.use_collapse_triangulate = True; m.use_symmetry = True; m.symmetry_axis = 'X'
    if schutz: m.vertex_group = 'schutz'; m.invert_vertex_group = True; m.vertex_group_factor = schutz
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); return me


def lesen(me, namen):
    """Ecken mit Texturort (an Nähten doppelt), Gewichten und Flächen"""
    me.calc_loop_triangles(); n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); lo = np.empty_like(T); me.loop_triangles.foreach_get('loops', lo); U = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2)[lo]; W = np.zeros((n, len(namen) + 1))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W = W[:, :len(namen)]; W /= W.sum(1, keepdims=True) + 1e-9; F = T.reshape(-1, 3); N = normalen(P, F); key, inv = np.unique(np.concatenate([T[:, None], np.round(U * 65536).astype(int)], 1), axis=0, return_inverse=True); return P[key[:, 0]], N[key[:, 0]], key[:, 1:] / 65536, W[key[:, 0]], inv.reshape(-1, 3)


def schatten(P, N, F, n=72):
    """Wie frei jede Ecke liegt: Strahlen nach außen, 1 = ganz frei"""
    baum = BVHTree.FromPolygons(P.tolist(), F.tolist()); R = np.random.default_rng(2); r = R.normal(size=(n, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; aus = np.ones(len(P))
    for i, (p, no) in enumerate(zip(P, N)):
        q = r * np.sign(r @ no)[:, None]; g = q @ no; t = 0
        for v, w in zip(q, g):
            h = baum.ray_cast((p + no * .03).tolist(), v.tolist(), 5.0)[3]; t += w * (1 if h is None else min(1, h / 5.0) ** .7)
        aus[i] = t / g.sum()
    return aus


def bilder(ziel, t, l, S, ao):
    """Malt Farben, Normalen und Rauheit. Alle Muster entstehen im Raum und folgen dem Haarstrich, Kopf und Körper benutzen dieselbe Fellfarbe und dieselbe Haarbreite"""
    P, N, U, W, A, F = t.P, t.N, t.U, t.W, t.A, t.F; links = (A[F[:, 0]] != HAUT) | (P[F].mean(1)[:, 0] > 0); F = F[links]; bi = np.full((GR, GR), -1, int); ba = np.zeros((GR, GR, 3), np.float32); px = np.stack([U[:, 0], 1 - U[:, 1]], 1) * GR - .5
    for i, f in enumerate(F):
        a, b, c = px[f]; x0, y0 = np.maximum(0, np.floor(np.minimum(np.minimum(a, b), c)).astype(int)); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, min(GR, x1)), np.arange(y0, min(GR, y1))); u = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d; e = .5 / max(1, abs(d) ** .5); m = (u >= -e) & (v >= -e) & (u + v <= 1 + e); m &= (bi[Y, X] < 0) | ((u >= 0) & (v >= 0) & (u + v <= 1)); bi[Y[m], X[m]] = i; ba[Y[m], X[m]] = np.stack([1 - u - v, u, v], -1)[m]
    j, i = np.nonzero(bi >= 0); f = F[bi[j, i]]; w = ba[j, i].astype(float); mix = lambda A_: (A_[f] * w[..., None]).sum(1); p, n = mix(P), mix(N); n /= np.linalg.norm(n, axis=1)[:, None]; a = A[f[:, 0]]; G = {k: mix(W[:, q:q + 1])[:, 0] for q, k in enumerate(t.namen)}; fl, ao, sr = mix(l[:, None])[:, 0], mix(ao[:, None])[:, 0], mix(S); haut = a == HAUT; uv = mix(U); innen = np.zeros((GR, GR)); innen[j[haut], i[haut]] = 1
    e1, e2 = P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]; d1, d2 = U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); Tg = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]; Bg = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]; ortho = lambda v: (lambda q: q / (np.linalg.norm(q, axis=1)[:, None] + 1e-12))(v - n * (v * n).sum(1)[:, None]); Tn, Bn = ortho(Tg), ortho(Bg)
    g = lambda *k: sum(G.get(x, 0) for x in k) + np.zeros(len(p)); kopf, ohr, hals, rute = g('Kopf', 'Kiefer'), np.clip(g('OhrL', 'OhrR', 'OhrL1', 'OhrR1'), 0, 1), g('Hals1', 'Hals2'), g(*['Schwanz%d' % k for k in range(1, 6)]); lauf = np.clip(g(*[k + x for k in ('Unterarm', 'Mittelhand', 'ZehenV', 'Unterschenkel', 'Mittelfuss', 'ZehenH') for x in 'LR']), 0, 1); ps = seite(p); ax, y, z = ps.T; gesicht = haut * kopf * (1 - ohr); auf = G['Kiefer'] > .5
    # Haare: Rauschen, das dem Strich folgt. Am Kopf dreht sich der Strich schneller, deshalb dort kleinere Zellen
    q = np.flatnonzero(haut); Q = (p[q] * MASS).astype(np.float32); D = sr[q].astype(np.float32); km = np.clip(kopf + ohr, 0, 1)[q].astype(np.float32); felder = [(Strichfeld(Q[k], D[k], ze), k, ge) for ze, k, ge in ((.045, np.flatnonzero(km < .98), 1 - km), (.018, np.flatnonzero(km > .02), km))]
    def haare(freq, saat, okt, strecke):
        aus = np.zeros(len(Q))
        for fe, k, ge in felder: aus[k] += ge[k] * (fe.fbm(Q[k], freq, saat, okt, strecke) - .5)
        aus /= np.sqrt((1 - km) ** 2 + km ** 2); r = np.zeros(len(p)); r[q] = np.clip((aus - aus.mean()) / (2 * aus.std()), -1.4, 1.4); return r
    f1, f2, bu = haare(620, 1, 1, .92), haare(230, 2, 1, .80), haare(52, 3, 2, .78); fa = np.clip(.86 * f1 + .20 * f2, -1, 1)
    HA = np.zeros((GR, GR)); HA[j, i] = fa * .5; mitten = lambda k: (np.roll(innen, 1, k) * np.roll(innen, -1, k))[j, i]; gx, gy = (np.roll(HA, -1, 1) - np.roll(HA, 1, 1))[j, i] * mitten(1), (np.roll(HA, -1, 0) - np.roll(HA, 1, 0))[j, i] * mitten(0)  # am Rand einer Texturinsel gibt es keinen Nachbarn, sonst entsteht dort eine sichtbare Naht
    r1, r2 = rausch(p, .28, 1), rausch(p, .8, 2); wob = r1 * .6 + r2 * .4; nf = nasenfeld(p); nl = np.clip(nasenloch(p), 0, 1) * (a == NASE); ballen = haut * stufe(BODEN + .30, BODEN + .12, p[:, 1]) * stufe(-.2, -.7, n[:, 1])
    # Dunkle Haut an Nase, Lippen, Maulwinkel und Augen: läuft weich ins Fell aus, vom Haar aufgelöst
    kern = lambda d, s, h=1.4: np.exp(-(np.maximum(0, d) / s) ** h); na = np.maximum(0, K.nase(ps)); h = p[:, 1] - lippe(p[:, 0], p[:, 2]); hl = np.where(auf, np.maximum(0, -h), np.abs(h)); vorn = np.exp(-(ax / .84) ** 4) * stufe(16.7, 17.9, z) * stufe(21.0, 20.5, y) * stufe(18.7, 19.4, y); lang = stufe(L.ECKE - .45, L.ECKE + .4, z); eck = np.exp(-((ax - 1.10) ** 2 + (y - 18.72) ** 2 + (z - 15.72) ** 2) / .36 ** 2); kinn = auf * stufe(15.8, 17.3, z)
    pig = 1 - (1 - .78 * vorn) * (1 - .80 * kern(na, .30)) * (1 - .80 * lang * kern(hl, .17)) * (1 - .30 * lang * kern(hl, .55)) * (1 - .62 * eck) * (1 - .72 * kinn); pig = np.clip(pig * (1 + .28 * fa + .12 * bu) + .10 * vorn * r2, 0, 1) * np.maximum(gesicht, a == NASE); lip = gesicht * lang * stufe(.06, .02, hl)
    T_, _ = K.tupfen(); dt = np.full(len(p), 9.); q = np.flatnonzero(gesicht * (z > 15.4) > .3); dt[q] = np.sqrt(((ps[q][:, None] - T_[None]) ** 2).sum(-1)).min(1); tupf = gesicht * (.50 * np.exp(-(dt / .040) ** 2) + .16 * np.exp(-(dt / .11) ** 2)) * np.clip(1 + .35 * rausch(p, 2.3, 11), .4, 1.3)
    dl = lidabstand(p, t.auge); lid = haut * stufe(.09, .02, dl); inn = np.exp(-((ax - .93) ** 2 + (y - 21.86) ** 2 + (z - 15.36) ** 2) / .20 ** 2); um = np.clip(.80 * kern(dl, .12) + (.36 * kern(dl, .36) + .30 * inn) * (1 + .45 * fa + .25 * bu), 0, 1) * gesicht
    fa_ = K.falten(p) * gesicht + 0; falte = np.clip(-fa_ / .045, -.5, 1); hoehe = -.9 * nl - .10 * (a == NASE) * stufe(.035, .0, ax) * (p[:, 1] < 21.15) + .05 * (a == NASE) * rausch(p, 17, 5) + .03 * (a == ZUNGE) * rausch(p, 14, 6) + 9 * fa_
    knick = haut * ohr * np.exp(-((y - 22.62 + .35 * (z - 11.6)) / .30) ** 2) * stufe(12.9, 12.3, z); hoehe = hoehe - .16 * knick - .10 * haut * ohr * np.sin(z * 3.1 + y * .9) * stufe(22.4, 21.4, y)  # Ohr: Knick am Ansatz, die Fläche ist leicht gewellt
    HB = np.zeros((GR, GR)); HB[j, i] = hoehe; hx, hy = (np.roll(HB, -1, 1) - np.roll(HB, 1, 1))[j, i], (np.roll(HB, -1, 0) - np.roll(HB, 1, 0))[j, i]; hx, hy = [np.where(haut, x * m, x) for x, m in ((hx, mitten(1)), (hy, mitten(0)))]
    k = .13 * np.clip(fl / .003, 0, 1) * haut; nt = np.stack([-(gx * k + hx * 1.6), gy * k + hy * 1.6, np.ones(len(p))], 1); nt /= np.linalg.norm(nt, axis=1)[:, None]
    def rand(M, m):
        B = M.copy(); m = m.copy()
        for _ in range(12):
            su, zz = np.zeros_like(B), np.zeros((GR, GR))
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): r = np.roll(m, (dy, dx), (0, 1)); su += np.roll(B, (dy, dx), (0, 1)) * r[..., None]; zz += r
            q = ~m & (zz > 0); B[q] = su[q] / zz[q][:, None]; m = m | q
        B[~m] = M[bi >= 0].mean(0); return B
    def png(name, C): M = np.zeros((GR, GR, 3)); M[j, i] = C; schreib_png(os.path.join(ziel, name + '.png'), (np.clip(rand(M, bi >= 0), 0, 1) * 255 + .5).astype(np.uint8))
    mq = np.clip((uv[:, 0] * GR - PLATZ[MUND][0]) / PLATZ[MUND][2], 0, .999)  # im Maul: 0 bis .48 Gaumen, .5 bis .98 Mundboden, je von vorn nach hinten
    png('hund_labrador-normal', nt * .5 + .5); rau = .74 - .08 * fa + .08 * bu; rau += (.62 - rau) * np.maximum(lip, lid); rau += (.70 - rau) * ballen; rau = np.where(a == NASE, .74 + (.56 + .10 * rausch(p, 9, 3) - .74) * nf, rau); xa, ya, ba_, ha_ = PLATZ[AUGE]; ra = 2 * np.hypot((uv[:, 0] * GR - xa) / ba_ - .5, ((1 - uv[:, 1]) * GR - ya) / ha_ - .5); rau = np.where(a == AUGE, .10 + .60 * stufe(.34, .52, ra), rau)  # nur die Hornhaut spiegelt, am Rand gäbe die Sonne sonst einen zerhackten Fleck
    rau = np.where(a == MUND, .85, np.where(a == ZUNGE, .50, rau)); rau = np.where((a == ZAHN) | (a == KRALLE) | (a == HAARE), .45, rau); aus = np.clip(.30 + .78 * ao, 0, 1); aus = np.where(a == AUGE, 1, np.where(a == MUND, .10 + .55 * stufe(.30, .0, np.minimum(mq % .5, 1)), np.where(a == ZUNGE, .6, np.where(a == HAARE, 1, aus)))); png('hund_labrador-orm', np.stack([aus, rau, 0 * rau], 1))
    for v, _ in FARBEN:
        dk, mi, he, leder, iris, kr = (hexf(x) for x in TON[v]); hellgelb = v == 'gelb'; q = lambda c0, c1, m: c0 * (1 - np.clip(m, 0, 1)[:, None]) + c1 * np.clip(m, 0, 1)[:, None]; c = np.tile(mi, (len(p), 1))
        unten = np.clip(stufe(12.5, 9.0, p[:, 1] + wob) * (1 - lauf) * (1 - kopf) + stufe(.1, -.7, n[:, 1]) * (1 - lauf) * (1 - kopf) * .7 + rute * stufe(.2, -.5, n[:, 1]) + lauf * stufe(.0, -.6, n[:, 2]) * .7 + g('OberschenkelL', 'OberschenkelR') * stufe(-.1, -.7, n[:, 2]) * .8, 0, 1); oben = np.clip(stufe(14.5, 17.5, p[:, 1] + wob * 1.4) * (1 - kopf) * (1 - hals) * .5 + hals * stufe(.2, .8, n[:, 1]) * .35 + kopf * stufe(.3, .9, n[:, 1]) * stufe(15.0, 12.3, z) * .30, 0, 1)
        if hellgelb: c = q(c, he, unten * .50); c = q(c, dk, oben); c = q(c, he, gesicht * stufe(13.4, 15.6, z) * .34)
        else: glanz = stufe(.12, 1.0, n[:, 1] + .12 * r2) ** 1.25 * (1 - .4 * ohr) * (1 - .5 * gesicht); c = q(c, dk, unten * .45); c = q(c, he, glanz * np.clip(.72 + .14 * fa, 0, 1)); c = q(c, he, gesicht * (stufe(14.2, 16.0, z) * stufe(20.8, 21.8, y) * .45 + np.exp(-((ax - 1.0) ** 2 + (y - 22.85) ** 2 + (z - 14.7) ** 2) / .30 ** 2) * .35))  # Glanz auf Rücken, Nasenrücken und Brauen
        c = q(c, dk, gesicht * .30 * np.exp(-(p[:, 0] / .20) ** 2) * stufe(12.0, 13.2, z) * stufe(16.4, 14.8, z) * (n[:, 1] > .1)); om = ohr * stufe(23.3, 20.6, y + .5 * r2); fleck = .5 + .32 * rausch(p, 1.25, 7) + .22 * rausch(p, 2.9, 8); c = q(c, hexf('#a05b35') if hellgelb else dk, om * (.42 + .50 * fleck if hellgelb else .35 + 0 * om)); c = c * (1 + (.06 if hellgelb else .12) * wob)[:, None]
        c = c * (1 + ({'gelb': .075, 'schoko': .11}.get(v, .14) * (1 - .35 * gesicht) * fa + {'gelb': .012, 'schoko': .04}.get(v, .05) * bu) * np.clip(fl / .0025, 0, 1))[:, None] * (1 - .07 * np.maximum(falte, 0))[:, None] * (1 - .07 * knick)[:, None] * (1 + SCHALENHELL[v] * stufe(.0045, .0095, fl))[:, None]
        c = q(c, leder * 1.45, pig * (.80 if hellgelb else .45)); c = q(c, leder * 1.1, um * (.92 if hellgelb else .70)); c = q(c, leder * .9, tupf * (.80 if hellgelb else .60)); innenohr = haut * ohr * (p[:, 0] * n[:, 0] < 0) * stufe(.1, .5, np.abs(n[:, 0])); c = q(c, c * .55 + hexf('#a9786a') * .45 * (1 if hellgelb else .55), innenohr * .6)
        c = q(c, leder * .62, lid * .95); c = q(c, leder * 1.1, lip * .80); c = q(c, hexf('#2b2322'), ballen * .9); le = leder * (1.45 if hellgelb else 1.25) * (1 + .18 * rausch(p, 13, 4))[:, None] * (1 - .92 * nl)[:, None]; c = np.where((a == NASE)[:, None], q(c, le, stufe(.05, .75, nf)), c)
        m = a == MUND
        if m.any(): x, y_, b, h_ = PLATZ[MUND]; qx = (uv[m][:, 0] * GR - x) / b; c[m] = q(np.tile(hexf('#8a4a46'), (m.sum(), 1)), hexf('#1d1213'), stufe(.18, .46, qx % .5)); c[m] = q(c[m], leder * 1.3, stufe(.10, .0, qx % .5) * .6)
        m = a == ZUNGE
        if m.any(): x, y_, b, h_ = PLATZ[ZUNGE]; qx, qy = (uv[m][:, 0] * GR - x) / b, ((1 - uv[m][:, 1]) * GR - y_) / h_; c[m] = q(np.tile(hexf('#cf7f86'), (m.sum(), 1)), hexf('#a04c56'), stufe(.10, .0, np.abs(qx - .5)) * .5 + stufe(.6, 0, qy) * .6) * (1 + .06 * rausch(p[m], 9, 8))[:, None]
        c = np.where((a == ZAHN)[:, None], hexf('#e4dac3'), c); c = np.where((a == KRALLE)[:, None], kr, c); c = np.where((a == HAARE)[:, None], hexf(dict(gelb='#cfc3b2', schoko='#5a4336').get(v, '#3b393e')), c); m = a == AUGE
        if m.any():
            x, y_, b, h_ = PLATZ[AUGE]; qx, qy = ((uv[m][:, 0] * GR - x) / b) * 2 - 1, 1 - (((1 - uv[m][:, 1]) * GR - y_) / h_) * 2; qx, qy = qx * 1.55, qy * 1.55; r = np.hypot(qx, qy); ph = np.arctan2(qy, qx); ir = iris * (.78 + .55 * stufe(.66, .36, r) * stufe(.5, -.6, qy) + .10 * np.sin(ph * 23) + .07 * np.sin(ph * 41 + 2))[:, None]; e = q(np.tile(hexf('#1a1110'), (m.sum(), 1)), ir, stufe(.76, .64, r)); e = q(e, np.array([.012, .010, .010]), stufe(.40, .33, r)); e = e * (1 - .72 * stufe(.10, .46, qy))[:, None]; e = q(e, np.array([.90, .93, 1.0]), .80 * stufe(.115, .045, np.hypot(qx + .15, qy - .17))); e = q(e, np.array([.55, .62, .72]), .16 * stufe(.26, .06, np.hypot((qx - .12) / 1.7, qy + .26))); c[m] = e
        png(f'hund_labrador-{v}', c / np.maximum(1, c.max(1) / .985)[:, None])  # heller als Weiß geht nicht: alle drei Farben zusammen senken, sonst kippt der Ton ins Grüne


def halsband(P, F, W, B, namen):
    """Band um den Hals mit Ring oben und Marke unten, liegt auf dem Fell. Alpha 1 in der Farbe heißt: Farbe wird vom Nutzer gewählt"""
    c, ax = L.hals_ort(); e1 = V(1, 0, 0); e2 = np.cross(ax, e1); e2 = e2 if e2[1] > 0 else -e2; n = 36; hb = .66; d = .10; baum = BVHTree.FromPolygons(P.tolist(), F.tolist()); w = np.linspace(0, 2 * math.pi, n, endpoint=False); R = np.stack([np.cos(w), np.sin(w)], 1) @ np.array([e1, e2]); r = np.zeros((3, n))
    for k, a in enumerate((-.4, 0, .4)):
        for i in range(n): o = c + ax * a * hb; h = baum.ray_cast((o + R[i] * 9).tolist(), (-R[i]).tolist(), 9); r[k, i] = 9 - h[3] if h[3] else 2.5
    r = (r + np.roll(r, 1, 1) + np.roll(r, -1, 1)) / 3 + .13; teile = dict(P=[], N=[], F=[], C=[])
    def dazu(p, no, f, col): o = sum(len(x) for x in teile['P']); teile['P'].append(np.asarray(p)); teile['N'].append(np.asarray(no)); teile['F'].append(np.asarray(f) + o); teile['C'].append(np.tile(np.array(col, dtype=float), (len(p), 1)))
    kreis = lambda a, b: np.array([c + R[i] * (np.interp(a, (-.4, 0, .4), r[:, i]) + b * d) + ax * a * hb for i in range(n)]); prof = [(-.5, 0, None), (-.5, 1, None), (0, 1.25, None), (.5, 1, None), (.5, 0, None)]
    for k in range(4):
        p = np.concatenate([kreis(*prof[k][:2]), kreis(*prof[k + 1][:2])]); f = np.array([q for i in range(n) for q in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]); no = np.tile(R, (2, 1)) if k in (1, 2) else np.tile(-ax if k == 0 else ax, (2 * n, 1)); dazu(p, no, richtig(p, f, no), (.5, .5, .5, 1) if k in (1, 2) else (.34, .34, .34, 1))
    metall = (.62, .62, .64, 0); io, iu = int(np.argmax(R[:, 1])), int(np.argmin(R[:, 1])); rm = r[1]
    def reif(m, a, b, rr, dr, seg=14, sg=6):
        q = np.cross(a, b); p, no, f = [], [], []
        for i in range(seg):
            x = i / seg * 2 * math.pi; rd = a * math.cos(x) + b * math.sin(x)
            for j in range(sg): y = j / sg * 2 * math.pi; nn = rd * math.cos(y) + q * math.sin(y); p.append(m + rd * rr + nn * dr); no.append(nn); f += [(i * sg + j, ((i + 1) % seg) * sg + j, ((i + 1) % seg) * sg + (j + 1) % sg), (i * sg + j, ((i + 1) % seg) * sg + (j + 1) % sg, i * sg + (j + 1) % sg)]
        dazu(p, no, richtig(np.array(p), np.array(f), np.array(no)), metall)
    rr = .30; ring = c + R[io] * (rm[io] + d + .10); reif(ring, ax, e1, rr, .05); ab = V(0, -1, 0); un = c + R[iu] * (rm[iu] + d + .05); reif(un + ab * .12, ab, norm(V(0, .1, 1)), .13, .035, 10, 5); no = norm(V(0, .16, 1)); hg = norm(ab - no * (ab @ no)); mk = un + ab * .20 + hg * .34; seg = 16; kr = [mk] + [mk + (e1 * math.cos(x) + hg * math.sin(x)) * .33 for x in np.linspace(0, 2 * math.pi, seg, endpoint=False)]; kr = np.array(kr)
    for s_ in (1, -1): p = kr + no * s_ * .045; f = np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]); dazu(p, np.tile(no * s_, (len(p), 1)), richtig(p, f, no * s_), (.74, .70, .58, 0))
    p = np.concatenate([kr[1:] + no * .045, kr[1:] - no * .045]); f = np.array([q for i in range(seg) for q in ((i, (i + 1) % seg, seg + (i + 1) % seg), (i, seg + (i + 1) % seg, seg + i))]); q = np.tile((kr[1:] - mk) / .33, (2, 1)); dazu(p, q, richtig(p, f, q), (.62, .58, .48, 0))  # Kante der Marke, sonst wäre sie von der Seite unsichtbar dünn
    T = {k: np.concatenate(v) for k, v in teile.items()}; fest = ((P - c) ** 2).sum(1); G = np.array([W[(((P - (c + (q - c) * .9)) ** 2).sum(1)).argmin()] for q in T['P']]); G = glatt(G, T['F'], 4); _, iv = np.unique(np.round(T['P'], 4), axis=0, return_inverse=True); iv = iv.ravel(); G = np.stack([np.bincount(iv, G[:, q]) / np.bincount(iv) for q in range(G.shape[1])], 1)[iv]; m = np.linalg.norm(T['P'] - ring, axis=1) < .6;  # gleiche Stellen bewegen sich gleich, sonst klafft das Band
    G[m] = G[np.linalg.norm(T["P"][:n] - (ring - R[io] * .2), axis=1).argmin()]; m = np.linalg.norm(T['P'] - mk, axis=1) < .62; G[m] = G[np.linalg.norm(T['P'][:4 * 2 * n] - un, axis=1).argmin()]
    return dict(mitte=c, achse=ax, radius=float(r.max()), hoehe=hb, ring=ring + R[io] * .06, W=G, **T)


# ---------- Bewegungsplan ----------
def rute_boden(R, basis, kipp):
    """Rute, die im Sitzen und Liegen am Boden ausläuft: Winkel je Knochen, angehoben ist positiv"""
    aus, y, summe = [], basis, 0
    for i in range(5): a, b = R[i], R[i + 1]; l = float(np.linalg.norm(b - a)); ruhe = math.degrees(math.asin((b[1] - a[1]) / l)); soll = max(-58, math.degrees(math.asin(max(-1, min(1, (.034 - y) / l))))); y += l * math.sin(math.radians(soll)); w = soll - ruhe - kipp - summe; aus.append([round(w, 1), 0, 0]); summe += w
    return aus


def posen(J, P, H, R):
    """Sitzen und Liegen aus der Geometrie: Winkel so, dass Ferse, Ellbogen und Pfoten genau auf dem Boden liegen. Winkel gegenüber der Ruhelage, nach hinten positiv"""
    ph = lambda a, b: math.atan2(b[2] - a[2], a[1] - b[1]); ln = lambda a, b: math.hypot(a[1] - b[1], a[2] - b[2]); g = math.degrees; vz = [J[k] for k in ('Oberarm', 'Unterarm', 'Mittelhand', 'ZehenV')]; hz = [J[k] for k in ('Oberschenkel', 'Unterschenkel', 'Mittelfuss', 'ZehenH')]; rad = vz[0][2] - hz[0][2]; tiefst = lambda z: P[np.argsort(np.abs(P[:, 2] - z))[:60]][:, 1].min(); bv, bh = tiefst(vz[1][2] - .02), tiefst(hz[0][2] + .25 * H)
    def hinten(tief, kipp, vor):
        hy = hz[0][1] - tief; fer = np.array([.034, vor]); a, b = ln(hz[0], hz[1]), ln(hz[1], hz[2]); d = np.array([hy, 0]) - fer; D = float(np.linalg.norm(d)); D2 = min(max(D, abs(a - b) * 1.03), (a + b) * .995); c = (D2 * D2 + b * b - a * a) / (2 * D2 * b); w = math.acos(max(-1, min(1, c))); dr = d / D; kn = fer + b * np.array([dr[0] * math.cos(w) - dr[1] * math.sin(w), dr[1] * math.cos(w) + dr[0] * math.sin(w)]); f = [math.atan2(kn[1], hy - kn[0]), math.atan2(fer[1] - kn[1], kn[0] - fer[0]), math.radians(86)]; return [0] + [round(g(ph(hz[i], hz[i + 1]) - f[i]) - kipp, 1) for i in range(3)] + [round(-kipp, 1)]
    ts = hz[0][1] - .215 * H; ks = g(math.atan2(-ts, rad)); tv = min(bv - .012, vz[1][1] - .035); tl = min(bh - .014, hz[0][1] - .20 * H); kl = g(math.atan2(tv - tl, rad)); ey = vz[0][1] - tv; oa = ln(vz[0], vz[1]); f0 = -math.acos(max(-1, min(1, (ey - .042) / oa))); ell = ey - oa * math.cos(f0); f1 = math.pi / 2 - math.asin(max(-.5, min(.5, (ell - .032) / ln(vz[1], vz[2])))); sitz = rute_boden(R, R[0][1] - ts - math.sin(math.radians(-ks)) * (hz[0][2] - R[0][2]), ks); lieg = rute_boden(R, R[0][1] - tl, kl)
    return dict(Sitzen=dict(tief=[0, round(ts, 3)], hinten=hinten(ts, ks, .05 * H), spreiz=[0, 9], hals=[0, 2, 5], dauer=1.0), Liegen=dict(tief=[round(tv, 3), round(tl, 3)], vorn=[0, round(g(ph(vz[0], vz[1]) - f0) - kl, 1), round(g(ph(vz[1], vz[2]) - f1) - kl, 1), round(g(ph(vz[2], vz[3]) - math.radians(92)) - kl, 1), round(-kl, 1)], hinten=hinten(tl, kl, -.02 * H), spreiz=[3, 13], hals=[-10, -6, 8], dauer=1.8)), sitz, lieg


def plan(pfad, B, st, lmax, hb, dichte, m):
    H = WIDER; g = H / .6; w = math.sqrt(g); n = st['nah']; r = lambda x, k=3: round(float(x), k); P = m(n.P) + n.N * n.l[:, None] * .6; J = {k: B[k + ('L' if k + 'L' in B else '')][0] for k in ('Oberarm', 'Unterarm', 'Mittelhand', 'ZehenV', 'Oberschenkel', 'Unterschenkel', 'Mittelfuss', 'ZehenH')}; R = [m(np.array([x]))[0] for x in L.rute_neu()]; kopf = n.W[:, n.namen.index('Kopf')] > .6; rumpf = n.W[:, [n.namen.index(k) for k in ('Becken', 'Ruecken', 'Brust')]].sum(1) > .6; po, sitz, lieg = posen(J, m(n.P)[rumpf], H, R); steht = lambda *q: [[x, 0, 0] for x in q]; ohr = lambda s, x: dict(knochen=['Ohr' + s, 'Ohr' + s + '1'], weich=.55, schwing=dict(winkel=[1.5, 0, 1.5 * x], takt=.35, welle=.6), zucken=dict(winkel=[0, 0, 7 * x], alle=9, dauer=.3))
    sp = lambda k: [r(m(np.array([NEU['Spitze' + k]]))[0][0]), 0, r(m(np.array([NEU['Spitze' + k]]))[0][2])]
    gang = dict(gaenge=dict(
        Schritt=dict(ab=0, v=r(1.25 * w), takt=r(1.35 / w), stand=.62, versatz=[0, .23, .5, .73], hub=[r(.060 * g), r(.050 * g)], beuge=[34, 22], rumpf=dict(hub=r(.007 * g), nick=.8, roll=2.0, gier=2.2, ruecken=1.2, mal=2), hals=2.5),
        Trab=dict(ab=r(2.0 * w), v=r(3.0 * w), takt=r(2.15 / w), stand=.42, versatz=[0, .5, .5, 0], hub=[r(.085 * g), r(.070 * g)], beuge=[52, 36], rumpf=dict(hub=r(.018 * g), nick=.8, roll=1.2, gier=1.6, ruecken=1, mal=2), hals=1.2),
        Galopp=dict(ab=r(4.7 * w), v=r(8.0 * w), takt=r(2.5 / w), stand=.27, versatz=[0, .44, .11, .55], hub=[r(.13 * g), r(.12 * g)], beuge=[70, 52], rumpf=dict(hub=r(.045 * g), nick=6, roll=1.5, gier=1.5, ruecken=12, mal=1), hals=6)),
        vmax=12, taktMax=r(3.3 / w), weite=1.0, standMin=.075, hals=dict(Schnuppern=dict(winkel=[40, 34, 18], maul=.025, tief=r(.06 * g)), senken=dict(winkel=[22, 16, -20]), umsehen=48), posen=po,
        ketten=[dict(knochen=['Schwanz%d' % i for i in range(1, 6)], weich=.40, ruhe=steht(0, 0, 0, 0, 0), schwing=dict(winkel=[1, 9, 0], takt=1.7, welle=.55), bei=dict(Trab=steht(24, 14, 8, 4, 2), Galopp=steht(30, 14, 6, 2, 0), Sitzen=sitz, Liegen=lieg)), ohr('L', 1), ohr('R', -1),
                # Maul: im Stehen und Gehen zu, im Trab ein Stück offen, die Zunge liegt über den unteren Zähnen
                dict(knochen=['Kiefer'], weich=.05, ruhe=[[.4, 0, 0]], schwing=dict(winkel=[.4, 0, 0], takt=2.4), bei=dict(Schritt=[[.8, 0, 0]], Trab=[[7, 0, 0]], Galopp=[[12, 0, 0]])), dict(knochen=['Zunge'], weich=.05, ruhe=[[0, 0, 0]], schwing=dict(winkel=[.2, 0, 0], takt=2.4), bei=dict(Trab=[[16, 0, 0]], Galopp=[[16, 0, 0]]))],
        maul=[0, r(m(np.array([[0, 20.3, 18.6]]))[0][1]), r(m(np.array([[0, 20.3, 18.7]]))[0][2])], spitze=dict(vorn=sp('V'), hinten=sp('H')), musse=dict(Stehen=4, Umsehen=3, Schnuppern=2.2))
    kn = 'Hals2'; tri = lambda k: len(st[k].F)
    json.dump(dict(art='hund_labrador', name='Labrador', glb='hund_labrador.glb', masse=dict(breite=r(2 * np.abs(P[:, 0]).max()), laenge=r(np.ptp(P[:, 2])), hoehe=r(P[:, 1].max()), schulter=r(H), kopf=r(P[kopf, 1].max()), hoeheGesenkt=r(H * 1.08)), stufen=[tri('nah'), tri('mittel'), tri('fern')], varianten=[dict(id=a, name=b, farbe=f'hund_labrador-{a}.webp') for a, b in FARBEN], texturen=dict(normal='hund_labrador-normal.webp', orm='hund_labrador-orm.webp'), halb=True, fell=dict(laenge=lmax, dichte=r(1 / (.115 * dichte), 1), schichten=SCHALEN, schwer=.10, wolle=.12),
        gang=gang, gaenge={k: dict(dauer=r(1 / v['takt']), v=v['v']) for k, v in gang['gaenge'].items()}, anker=dict(halsband=dict(knochen=kn, versatz=[r(x, 4) for x in m(hb['ring'][None])[0] - B[kn][0]])), zubehoer=dict(halsband='Halsband'),
        quellen=['Ausgangsmodell: „Dog“ von Yury Misiyuk (Tim0), https://sketchfab.com/3d-models/dog-a89b49b3d9c647a8805d8d5287f47f48, Lizenz CC BY 4.0, https://creativecommons.org/licenses/by/4.0/', 'Von uns verändert: erwachsene Maße, eigener Kopf mit Ohren, Krallen, alle Bilder und Farben, Fell, Halsband, Skelett und Bewegung (scripts/blender/hund_labrador.py)']), open(pfad, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def schreib_png(pfad, M):
    h, w, k = M.shape; roh = np.concatenate([np.zeros((h, 1), np.uint8), M.reshape(h, w * k)], 1).tobytes(); st = lambda a, b: struct.pack('>I', len(b)) + a + b + struct.pack('>I', zlib.crc32(a + b)); open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if k == 3 else 6, 0, 0, 0)) + st(b'IDAT', zlib.compress(roh, 6)) + st(b'IEND', b''))


def schreib_glb(pfad, netze, B):
    """GLB von Hand: ein Skelett, je Netz ein Knoten mit Haut"""
    bin_, bv, ac = bytearray(), [], []
    def puffer(a, ziel, typ, ct, gross=False, norm_=False):
        while len(bin_) % 4: bin_.append(0)
        r = a.tobytes(); bv.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(r), **({'target': ziel} if ziel else {})}); bin_.extend(r); d = {'bufferView': len(bv) - 1, 'componentType': ct, 'count': len(a) if typ != 'SCALAR' else a.size, 'type': typ}
        if gross: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        if norm_: d['normalized'] = True
        ac.append(d); return len(ac) - 1
    namen = list(B); nodes = []
    for n in namen: p, e = B[n]; nodes.append({'name': n, 'translation': [float(x) for x in (p - (B[e][0] if e else 0))], 'children': [namen.index(k) for k in namen if B[k][1] == n]})
    for k in nodes:
        if not k['children']: del k['children']
    inv = np.tile(np.eye(4, dtype=np.float32), (len(namen), 1, 1))
    for i, n in enumerate(namen): inv[i, 3, :3] = -B[n][0]
    ib = puffer(inv, None, 'MAT4', 5126); meshes = []
    for m in netze:
        W = m['W']; q = np.argsort(-W, 1)[:, :4].copy(); w = np.take_along_axis(W, q, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); q[w8 == 0] = 0; U = m['U'].copy(); U[:, 1] = 1 - U[:, 1]
        at = {'POSITION': puffer(m['P'].astype(np.float32), 34962, 'VEC3', 5126, True), 'NORMAL': puffer(m['N'].astype(np.float32), 34962, 'VEC3', 5126), 'TEXCOORD_0': puffer((np.clip(U, 0, 1) * 65535 + .5).astype(np.uint16), 34962, 'VEC2', 5123, False, True), 'JOINTS_0': puffer(q.astype(np.uint8), 34962, 'VEC4', 5121), 'WEIGHTS_0': puffer(w8.astype(np.uint8), 34962, 'VEC4', 5121, False, True), 'COLOR_0': puffer((np.clip(m['C'], 0, 1) * 255 + .5).astype(np.uint8), 34962, 'VEC4', 5121, False, True)}
        meshes.append({'name': m['name'], 'primitives': [{'attributes': at, 'indices': puffer(m['F'].astype(np.uint16).ravel(), 34963, 'SCALAR', 5123), 'material': 0}]}); nodes.append({'name': m['name'], 'mesh': len(meshes) - 1, 'skin': 0})
    nk = len(namen); js = {'asset': {'version': '2.0', 'generator': 'scripts/blender/hund_labrador.py', 'copyright': 'Ausgangsmodell „Dog“ von Yury Misiyuk, CC BY 4.0, veraendert'.replace('„', '"').replace('“', '"')}, 'scene': 0, 'scenes': [{'nodes': [0] + list(range(nk, len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': [{'name': 'tier'}], 'skins': [{'joints': list(range(nk)), 'inverseBindMatrices': ib, 'skeleton': 0}], 'buffers': [{'byteLength': len(bin_)}], 'bufferViews': bv, 'accessors': ac}
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = bytes(bin_) + b'\0' * (-len(bin_) % 4); open(pfad, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)


def bauen(quelle, ziel):
    t0 = time.time(); os.makedirs(ziel, exist_ok=True); sag = lambda *a: print(' ', *a, round(time.time() - t0), 's', flush=True); d = L.form(quelle); P, F, U = d['P'], d['F'], d['U']; m = lambda Q: (np.asarray(Q, dtype=float) + V(0, -BODEN, Z0)) * MASS
    # Knochen: zum Körper kommen Kiefer, Zunge und Ohren dazu
    B = {n: (a, e) for n, a, _, e in d['B']}; B['Kiefer'] = (V(0, 20.4, 12.6), 'Kopf'); B['Zunge'] = (ZUNGE_ORT, 'Kiefer')
    for s, sx in (('L', 1), ('R', -1)): q = (d['wo'] > .5) & (P[:, 0] * sx > 0); o, u = P[q][P[q][:, 1].argmax()], P[q][P[q][:, 1].argmin()]; w1 = V(1.95 * sx, 22.9, 11.1); B['Ohr' + s] = (w1, 'Kopf'); B['Ohr' + s + '1'] = (w1 + (u - w1) * .5, 'Ohr' + s)
    namen = list(B); ix = {n: i for i, n in enumerate(namen)}; W = np.zeros((len(P), len(namen))); W[:, :len(d['B'])] = d['W']; W[:, ix['Kopf']] -= np.minimum(W[:, ix['Kopf']], d['kiefer']); W[:, ix['Kiefer']] = d['kiefer']
    for s, sx in (('L', 1), ('R', -1)): q = np.where(P[:, 0] * sx > 0, d['wo'], 0) * .97; o, u = B['Ohr' + s][0], B['Ohr' + s + '1'][0]; t = stufe(o[1] - .2, u[1] - .5, P[:, 1]); W *= (1 - q)[:, None]; W[:, ix['Ohr' + s]] += q * (1 - t); W[:, ix['Ohr' + s + '1']] += q * t
    W /= W.sum(1, keepdims=True); hb = halsband(P, F, W, B, namen); sag('Form', len(P), len(F))
    for a in d['auge']: a['randP'] = P[a['rand']].copy()
    # Lidrand nach innen rollen, eigener Texturplatz für den Nasenspiegel
    na = (nasenfeld(P)[F] > .001).any(1); q = P[F[na]]; wi = np.arctan2(q[..., 1] - 20.6, q[..., 2] - 17.45); uv = np.stack([q[..., 0] / 2.1 + .5, 1 - (wi + .25) / 2.1], -1); U[na] = ort(np.clip(uv.reshape(-1, 2), .01, .99), NASE).reshape(-1, 3, 2); art = np.where(na, NASE, HAUT)
    for a in d['auge']:
        R = P[a['rand']]; k = len(R); I = a['mitte'] + (R - a['mitte']) * .84 - a['n'] * .30; o = len(P); P = np.concatenate([P, I]); W = np.concatenate([W, W[a['rand']]]); f = np.array([x for i in range(k) for x in ((a['rand'][i], a['rand'][(i + 1) % k], o + (i + 1) % k), (a['rand'][i], o + (i + 1) % k, o + i))]); nn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); q = a['mitte'] - P[f].mean(1); q -= np.outer(q @ a['n'], a['n']); f = f if (nn * q).sum() > 0 else f[:, ::-1]; F = np.concatenate([F, f]); U = np.concatenate([U, np.tile(ort(np.array([[.5, .95]]), AUGE), (len(f), 3, 1))]); art = np.concatenate([art, np.full(len(f), HAUT)])
    N = normalen(P, F); G = {n: W[:, i] for n, i in ix.items()}; ao = schatten(P, N, F); sag('Schatten'); auge = d['auge']
    def zug(t, haut_n):  # Fell und Strich je Ecke
        G = {n: t.W[:, i] for n, i in ix.items()}; t.namen, t.auge = namen, auge; t.l = np.where(t.A == HAUT, felllaenge(t.P, t.N, G, auge, hb), 0); t.l0 = np.where(t.A == HAUT, felllaenge(t.P, t.N, G, auge, hb, False), 0); t.S = strich(t.P, t.N, G); return t
    def klein(t, fein):
        for x in [augapfel(a, namen, fein > 0) for a in auge] + (maul(d, namen, True) if fein else maul(d, namen, False)[:3]) + (krallen(P, W, namen) if fein else []) + ([tasthaare(namen)] if fein > 1 else []): t.dazu(*x)
        return t.fertig()
    # feinstes Netz nur zum Malen
    key, inv = np.unique(np.concatenate([F.reshape(-1, 1), np.round(U.reshape(-1, 2) * 65536).astype(int)], 1), axis=0, return_inverse=True); v = key[:, 0]; t = Netz(); fa = np.zeros(len(v), int); fa[inv.reshape(-1, 3)[art == NASE].ravel()] = NASE; t.dazu(P[v], N[v], key[:, 1:] / 65536, W[v], inv.reshape(-1, 3), 0); t.t['A'][0] = fa; klein(t, 2); zug(t, len(v)); aov = np.ones(len(t.P)); aov[:len(v)] = ao[v]; bilder(ziel, t, t.l0, t.S, aov); sag('Bilder')
    A3 = m(P)[F]; f3 = np.linalg.norm(np.cross(A3[:, 1] - A3[:, 0], A3[:, 2] - A3[:, 0]), axis=1); d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; f2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]); k = (art == HAUT) & (U[..., 1].min(1) > 1 - L.FELD[1] / GR); dichte = math.sqrt(f2[k].sum() / f3[k].sum()); sag('Textur', round(dichte, 3), 'je m')
    me = bpy.data.meshes.new('haut'); me.from_pydata(L.zu_b(P).tolist(), [], F.tolist()); uvl = me.uv_layers.new(name='u'); uvl.data.foreach_set('uv', U.ravel()); o = bpy.data.objects.new('haut', me); bpy.context.scene.collection.objects.link(o)
    for n, i in ix.items():
        g = o.vertex_groups.new(name=n)
        for q in np.flatnonzero(W[:, i] > .004): g.add([int(q)], float(W[q, i]), 'REPLACE')
    g = o.vertex_groups.new(name='schutz'); ohr_ = sum(W[:, ix['Ohr' + x]] for x in ('L', 'R', 'L1', 'R1')); schutz = np.clip(np.maximum(np.maximum(stufe(.50, .15, lidabstand(P, auge)), stufe(.40, .20, K.nase(seite(P))) * (P[:, 2] > 17)), ohr_ * .35) + np.maximum(0, (P[:, 2] > L.ECKE) * stufe(.30, .05, np.abs(P[:, 1] - lippe(P[:, 0], P[:, 2]))) * .8) + sum(W[:, ix['Zehen' + x]] for x in ('VL', 'VR', 'HL', 'HR')) * .5, 0, 1); [g.add([i], float(s), 'REPLACE') for i, s in enumerate(schutz) if s > .01]; st = {}
    for name, ziel_n, fein, sch in (('nah', 10300, 2, .8), ('mittel', 5000, 1, .9), ('fern', 2950, 0, .15), ('fell', 4600, 0, .3)):
        p, n, u, w, f = lesen(verkleinern(o, ziel_n, sch), namen); x, y, b, h = PLATZ[NASE]; ar = np.where((u[:, 0] * GR > x - 1) & (u[:, 0] * GR < x + b + 1) & ((1 - u[:, 1]) * GR > y - 1) & ((1 - u[:, 1]) * GR < y + h + 1), NASE, HAUT); t = Netz(); t.dazu(p, n, u, w, f, 0); t.t['A'][0] = ar; klein(t, fein)
        if name == 'fern': t.W[:, ix['Kopf']] += t.W[:, ix['Kiefer']] + t.W[:, ix['Zunge']]; t.W[:, [ix['Kiefer'], ix['Zunge']]] = 0  # fern bleibt das Maul zu, ein offener Spalt aus so wenigen Dreiecken bekäme Löcher
        st[name] = zug(t, len(p))
    lmax = round(float(max(t.l.max() for t in st.values())), 4); netze = [dict(name=k, P=m(t.P), N=t.N, U=t.U, W=t.W, F=t.F, C=np.concatenate([np.clip(t.l / lmax, 0, 1)[:, None], t.S * .92 * .5 + .5], 1)) for k, t in st.items()]; netze.append(dict(name='zub_halsband', P=m(hb['P']), N=hb['N'], U=np.zeros((len(hb['P']), 2)), W=hb['W'], F=hb['F'], C=hb['C'])); Bm = {n: (m(p), e) for n, (p, e) in B.items()}
    schreib_glb(os.path.join(ziel, 'hund_labrador.glb'), netze, Bm); plan(os.path.join(ziel, 'hund_labrador.json'), Bm, st, lmax, hb, dichte, m); sag('FERTIG', {k['name']: len(k['F']) for k in netze}, 'Fell bis', lmax)


if __name__ == '__main__': a = sys.argv[sys.argv.index('--') + 1:]; bauen(a[0], a[1])
