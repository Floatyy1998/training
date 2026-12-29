# Labrador, Teil 1: Körper. Ausgangsnetz: "Dog" von Yury Misiyuk, CC BY 4.0, https://sketchfab.com/3d-models/dog-a89b49b3d9c647a8805d8d5287f47f48
# Das Vorbild ist ein Welpe. Hier wird daraus ein erwachsener Hund: längere Läufe, schmalerer Rumpf, dicke Rute. Der Kopf des Welpen fällt weg, ab dem Halsband sitzt der eigene Kopf aus Teil 2.
# Maße der Quelle in ihrer eigenen Einheit (u), Achsen schon wie in der Welt: x links, y oben, z vorn
import math
import bpy, numpy as np
import hund_labrador_kopf as K
from hund_labrador_kopf import lippe, ECKE

V = lambda x, y, z: np.array([x, y, z], dtype=float)
norm = lambda v: v / (np.linalg.norm(v) + 1e-12)
stufe = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1))
zu_b = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
WIDER, BODEN = .57, -1.0  # Widerristhöhe in Metern. BODEN: Höhe des Bodens in u, die Läufe wurden nach unten verlängert
HOCH = 18.35 - BODEN
MASS = WIDER / HOCH


def lade(pfad):
    """Liest das fremde Netz und verschmilzt doppelte Ecken. Texturorte bleiben je Dreiecksecke"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=pfad); o = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]; m = o.data; M = np.array(o.matrix_world); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; v = np.stack([-v[:, 1], v[:, 2], -v[:, 0]], 1)
    m.calc_loop_triangles(); n = len(m.loop_triangles) * 3; T = np.empty(n, int); m.loop_triangles.foreach_get('vertices', T); L = np.empty(n, int); m.loop_triangles.foreach_get('loops', L); uv = np.empty(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', uv); U = uv.reshape(-1, 2)[L].reshape(-1, 3, 2)
    _, ix, inv = np.unique((v * 2e3).round().astype(int), axis=0, return_index=True, return_inverse=True); P = v[ix]; F = inv.ravel()[T.reshape(-1, 3)]; g = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    P[:, 1] -= P[:, 1].min(); return P, F[g], U[g]


def kanten(F): E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); return np.unique(np.sort(E, 1), axis=0)
def glatt(W, F, n, a=.6):
    """Werte je Ecke über die Nachbarn verteilen"""
    E = kanten(F); E = np.concatenate([E, E[:, ::-1]]); k = np.bincount(E[:, 0], minlength=len(W)).reshape(-1, *[1] * (W.ndim - 1)) + 1e-9
    for _ in range(n): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); W = W * (1 - a) + S / k * a
    return W


def weg(P, F, start):
    """Kürzester Weg über die Oberfläche ab den Startecken"""
    import heapq; N = [[] for _ in P]
    for p, q in kanten(F): d = float(np.linalg.norm(P[p] - P[q])); N[p].append((q, d)); N[q].append((p, d))
    D = np.full(len(P), 1e9); D[start] = 0; h = [(0, s) for s in start]; heapq.heapify(h)
    while h:
        d, p = heapq.heappop(h)
        if d > D[p]: continue
        for q, l in N[p]:
            if d + l < D[q]: D[q] = d + l; heapq.heappush(h, (d + l, q))
    return D


# Gelenke: vorher (abgelesen am Vorbild) und nachher (Maße eines erwachsenen Labradors)
ALT = dict(Becken=(0, 14.6, -6.6), Ruecken=(0, 14.9, -2.2), Brust=(0, 14.3, 2.2), Hals1=(0, 14.6, 7.3), Hals2=(0, 17.7, 9.7), Kopf=(0, 20.9, 11.7), Nase=(0, 20.9, 19.9),
           Schulter=(1.7, 14.6, 5.6), Oberarm=(2.5, 11.1, 8.1), Unterarm=(2.75, 7.9, 4.75), Mittelhand=(2.75, 3.3, 6.4), ZehenV=(2.75, 1.3, 7.1), SpitzeV=(2.75, .7, 9.0),
           Oberschenkel=(1.8, 13.2, -7.2), Unterschenkel=(2.6, 8.8, -5.5), Mittelfuss=(2.5, 5.6, -10.6), ZehenH=(2.5, 1.3, -9.7), SpitzeH=(2.5, .7, -7.7))
NEU = dict(Becken=(0, 16.05, -6.7), Ruecken=(0, 17.35, -2.3), Brust=(0, 16.75, 2.1), Hals1=(0, 16.8, 6.9), Hals2=(0, 19.2, 8.9), Kopf=(0, 21.6, 10.8), Nase=(0, 21.5, 10.8 + 8.2 * .74),
           Schulter=(1.6, 16.6, 5.4), Oberarm=(2.3, 12.9, 7.4), Unterarm=(2.4, 9.1, 4.3), Mittelhand=(2.25, 3.0, 4.95), ZehenV=(2.25, .42, 5.35), SpitzeV=(2.28, -.32, 7.0),
           Oberschenkel=(1.7, 14.6, -7.3), Unterschenkel=(2.4, 9.3, -5.0), Mittelfuss=(2.2, 4.55, -10.2), ZehenH=(2.2, .40, -9.6), SpitzeH=(2.23, -.32, -7.9))
KETTE = [('Becken', 'Ruecken', None), ('Ruecken', 'Brust', 'Becken'), ('Brust', 'Hals1', 'Ruecken'), ('Hals1', 'Hals2', 'Brust'), ('Hals2', 'Kopf', 'Hals1'), ('Kopf', 'Nase', 'Hals2')]
BEIN = [('Schulter', 'Oberarm', 'Brust'), ('Oberarm', 'Unterarm', 'Schulter'), ('Unterarm', 'Mittelhand', 'Oberarm'), ('Mittelhand', 'ZehenV', 'Unterarm'), ('ZehenV', 'SpitzeV', 'Mittelhand'), ('Oberschenkel', 'Unterschenkel', 'Becken'), ('Unterschenkel', 'Mittelfuss', 'Oberschenkel'), ('Mittelfuss', 'ZehenH', 'Unterschenkel'), ('ZehenH', 'SpitzeH', 'Mittelfuss')]
# Dicke quer zum Knochen: in der Breite (x) und in der Tiefe
DICK = dict(Becken=(.93, .98), Ruecken=(.94, .90), Brust=(.93, .85), Hals1=(.95, .93), Hals2=(.92, .92), Kopf=(.76, .74), Schulter=(.93, 1), Oberarm=(.93, 1), Unterarm=(.86, .86), Mittelhand=(.82, .82), ZehenV=(.80, .82), Oberschenkel=(.95, 1.02), Unterschenkel=(.90, .90), Mittelfuss=(.84, .80), ZehenH=(.78, .80))
RUTE_ALT = [V(0, 16.1, -8.7), V(0, 17.0, -10.5), V(0, 18.1, -12.0), V(0, 19.3, -13.4), V(0, 20.5, -14.7), V(0, 21.85, -16.1)]
def rute_neu():
    p = [V(0, 17.05, -8.75)]
    for w, l in ((20, 2.3), (38, 2.3), (46, 2.3), (40, 2.2), (26, 2.1)): p.append(p[-1] + l * V(0, -math.sin(math.radians(w)), -math.cos(math.radians(w))))
    return p


def knochen(J, rute):
    """Liste (Name, Anfang, Ende, Eltern)"""
    B = [(a, V(*J[a]), V(*J[b]), e) for a, b, e in KETTE]
    for s, sx in (('L', 1), ('R', -1)):
        m = V(sx, 1, 1)
        for a, b, e in BEIN: B.append((a + s, V(*J[a]) * m, V(*J[b]) * m, e + s if e not in ('Brust', 'Becken') else e))
    for i in range(5): B.append(('Schwanz%d' % (i + 1), rute[i], rute[i + 1], 'Schwanz%d' % i if i else 'Becken'))
    return B


def waerme(P, F, B):
    """Gewichte wie Wärme, die vom Knochen durch den Körper fließt (Blender)"""
    me = bpy.data.meshes.new('w'); me.from_pydata(zu_b(P).tolist(), [], F.tolist()); o = bpy.data.objects.new('w', me); sc = bpy.context.scene; sc.collection.objects.link(o); ar = bpy.data.armatures.new('a'); ao = bpy.data.objects.new('a', ar); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for n, a, b, _ in B: e = ar.edit_bones.new(n); e.head, e.tail = zu_b(a[None])[0], zu_b(b[None])[0]
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); W = np.zeros((len(P), len(B))); ix = {g.index: [b[0] for b in B].index(g.name) for g in o.vertex_groups}
    for v in me.vertices:
        for g in v.groups: W[v.index, ix[g.group]] = g.weight
    leer = W.sum(1) < 1e-4; print('  ohne Gewicht', int(leer.sum()), flush=True)
    if leer.any():
        voll = np.flatnonzero(~leer)
        for i in np.flatnonzero(leer): W[i] = W[voll[((P[voll] - P[i]) ** 2).sum(1).argmin()]]
    bpy.data.objects.remove(o); bpy.data.objects.remove(ao); return W / W.sum(1, keepdims=True)


def drehung(a, b):
    a, b = norm(a), norm(b); v = np.cross(a, b); c = float(a @ b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def umbau(P, W, B0, B1):
    """Jeder Knochen nimmt sein Stück Körper mit an die neue Stelle, an den Gelenken weich gemischt"""
    Q = np.zeros_like(P)
    for i, ((n, a0, b0, _), (_, a1, b1, _)) in enumerate(zip(B0, B1)):
        t = norm(b0 - a0); k = np.linalg.norm(b1 - a1) / np.linalg.norm(b0 - a0); x = norm(V(1, 0, 0) - t * t[0]); y = np.cross(t, x); name = n[:-1] if n[-1] in 'LR' else n
        if n.startswith('Schwanz'): j = int(n[7:]); d = 1.76 - .05 * j; bx, by = d, d * .94
        else: bx, by = DICK[name]
        q = P - a0; l = np.outer(q @ t * k, t) + np.outer(q @ x * bx, x) + np.outer(q @ y * by, y); Q += W[:, i:i + 1] * (a1 + l @ drehung(b0 - a0, b1 - a1).T)
    return Q


def laeufe(Q, W, namen):
    """Läufe unterhalb von Ellbogen und Knie schlanker, mit sichtbarem Handgelenk und schmaler Fessel: Dicke rund um die Achse nach Höhe"""
    Q = Q.copy(); g = lambda k: W[:, namen.index(k)]
    for s, sx in (('L', 1), ('R', -1)):
        for w, ax, ho, di in ((g('Unterarm' + s) + g('Mittelhand' + s) + g('ZehenV' + s), ('Unterarm', 'Mittelhand', 'ZehenV'), [.0, .8, 1.5, 2.3, 3.1, 3.9, 5.0, 7.0, 9.0], [1, .96, .80, .78, .88, .75, .75, .84, 1]), (g('Mittelfuss' + s) + g('ZehenH' + s) + g('Unterschenkel' + s) * stufe(7.5, 5.5, Q[:, 1]), ('Unterschenkel', 'Mittelfuss', 'ZehenH'), [.0, .8, 1.5, 3.0, 4.4, 5.4, 7.0], [1, .97, .84, .82, .94, .86, 1])):
            J = np.array([NEU[a] for a in ax][::-1], dtype=float) * V(sx, 1, 1); c = np.stack([np.interp(Q[:, 1], J[:, 1], J[:, i]) for i in (0, 2)], 1); f = 1 + (np.interp(Q[:, 1], ho, di) - 1) * np.clip(w, 0, 1); Q[:, [0, 2]] = c + (Q[:, [0, 2]] - c) * f[:, None]
    return Q


def normalen(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, F[:, i], n)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)


def kappen(P, F, U, W, c, ax):
    """Schneidet alles jenseits der Ebene (c, ax) ab. Rückgabe zusätzlich: Ecken der Schnittkante"""
    g = (P - c) @ ax; g[np.abs(g) < .06] = 0; P = P - ((P - c) @ ax * (g == 0))[:, None] * ax; teil = {}; NP, NW, F2, U2 = [], [], [], []
    def mitte(i, j):
        k = (min(i, j), max(i, j))
        if k not in teil: t = g[k[0]] / (g[k[0]] - g[k[1]]); teil[k] = len(P) + len(NP); NP.append(P[k[0]] * (1 - t) + P[k[1]] * t); NW.append(W[k[0]] * (1 - t) + W[k[1]] * t)
        return teil[k]
    for f, u in zip(F.tolist(), U):
        q = g[f]
        if (q <= 0).all(): F2.append(f); U2.append(u); continue
        if (q >= 0).all(): continue
        r, ru = [], []
        for i in range(3):
            j = (i + 1) % 3
            if q[i] <= 0: r.append(f[i]); ru.append(u[i])
            if q[i] * q[j] < 0: t = q[i] / (q[i] - q[j]); r.append(mitte(f[i], f[j])); ru.append(u[i] * (1 - t) + u[j] * t)
        for i in range(1, len(r) - 1): F2.append([r[0], r[i], r[i + 1]]); U2.append(np.array([ru[0], ru[i], ru[i + 1]]))
    P, W, F, U = np.concatenate([P, np.array(NP)]), np.concatenate([W, np.array(NW)]), np.array(F2), np.array(U2)
    # nur den Rumpf behalten, lose Reste (Ohrspitzen) fallen weg
    n = np.arange(len(P)); E = kanten(F)
    while True:
        m = n.copy(); np.minimum.at(m, E[:, 0], n[E[:, 1]]); np.minimum.at(m, E[:, 1], n[E[:, 0]])
        if (m == n).all(): break
        n = m
    gross = np.bincount(n[F[:, 0]]).argmax(); k = n[F[:, 0]] == gross; F, U = F[k], U[k]; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); es = set(map(tuple, E.tolist())); rand = dict((a, b) for a, b in es if (b, a) not in es and abs((P[a] - c) @ ax) < 1e-6); r = [next(iter(rand))]
    while rand[r[-1]] != r[0]: r.append(rand[r[-1]])
    print('  Halsrand', len(r), 'von', len(rand), flush=True); return P, F, U, W, np.array(r)


# ---------- Texturorte für den Körper ----------
FELD = (1024, 712)  # so viel Platz in der Textur bekommt der Körper (oben), darunter liegen Kopf, Ohren und kleine Teile
def kuerzester(P, F, N, start, ziel, nach):
    """Weg über die Kanten, der möglichst dort läuft, wo die Haut in Richtung nach zeigt. Dort liegt später die Naht"""
    import heapq; nb = {}; zz = set(ziel)
    for p, q in kanten(F): d = float(np.linalg.norm(P[p] - P[q])) * (1 + 6 * (1 - float((N[p] + N[q]) @ nach) / 2)); nb.setdefault(p, []).append((q, d)); nb.setdefault(q, []).append((p, d))
    D = {s: 0. for s in start}; vor = {}; h = [(0., s) for s in start]; heapq.heapify(h)
    while h:
        d, p = heapq.heappop(h)
        if d > D[p]: continue
        if p in zz:
            w = [p]
            while p in vor: p = vor[p]; w.append(p)
            return w
        for q, l in nb.get(p, ()):
            if d + l < D.get(q, 1e9): D[q] = d + l; vor[q] = p; heapq.heappush(h, (d + l, q))
    raise ValueError('kein Weg für die Naht')
def texturorte(P, F, W, namen):
    """Eigene Abwicklung: linke Hälfte in wenigen großen Stücken, überall gleich fein, die rechte Hälfte benutzt dieselben Orte gespiegelt. So dehnt sich kein Haar"""
    from mathutils.kdtree import KDTree
    baum = KDTree(len(P)); [baum.insert(p.tolist(), i) for i, p in enumerate(P)]; baum.balance(); sp = np.array([baum.find((-p[0], p[1], p[2]))[1] for p in P]); weit = np.linalg.norm(P[sp] * V(-1, 1, 1) - P, axis=1); N = normalen(P, F); li = P[F].mean(1)[:, 0] > 0; G = W[F].mean(1); g = lambda *k: G[:, [namen.index(x) for x in k]].sum(1); mi = P[F].mean(1); fn = N[F].mean(1)
    teil = np.zeros(len(F), int); teil[g('UnterarmL', 'MittelhandL', 'ZehenVL') > .5] = 1; teil[g('UnterschenkelL', 'MittelfussL', 'ZehenHL') > .5] = 2; teil[g(*['Schwanz%d' % i for i in range(1, 6)]) > .5] = 3; so = (mi[:, 1] < BODEN + .5) & (fn[:, 1] < -.6); teil[so & (teil == 1)] = 4; teil[so & (teil == 2)] = 5
    print('  Spiegelung: weiteste Abweichung', round(float(weit.max()), 3), 'u, ohne Gegenstück', int((weit > .15).sum()), 'Stücke', np.bincount(teil[li]).tolist(), flush=True)
    F1, T1 = F[li], teil[li]; Q, FQ, her, naht = [], np.zeros_like(F1), [], set()
    for t in range(6):
        k = T1 == t; v, inv = np.unique(F1[k], return_inverse=True); o = len(her); FQ[k] = inv.reshape(-1, 3) + o; her += v.tolist()
        if t in (1, 2):  # Lauf ist ein Schlauch: innen auftrennen
            E = np.concatenate([F1[k][:, [0, 1]], F1[k][:, [1, 2]], F1[k][:, [2, 0]]]); es = set(map(tuple, E.tolist())); rand = {x for a, b in es if (b, a) not in es for x in (a, b)}; lage = {x: P[x, 1] for x in rand}; tief = [x for x in rand if lage[x] < BODEN + 1.6]; hoch = [x for x in rand if lage[x] > BODEN + 3.5]; w = kuerzester(P, F1[k], N, hoch, tief, norm(V(-1, 0, -.35))); w = np.searchsorted(v, w) + o; naht |= {tuple(sorted(x)) for x in zip(w[:-1].tolist(), w[1:].tolist())}
    her = np.array(her); me = bpy.data.meshes.new('uv'); me.from_pydata(zu_b(P[her]).tolist(), [], FQ.tolist()); me.uv_layers.new(name='u'); o = bpy.data.objects.new('uv', me); bpy.context.scene.collection.objects.link(o)
    for e in me.edges: e.use_seam = tuple(sorted(e.vertices)) in naht
    [x.select_set(False) for x in bpy.context.selected_objects]; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', fill_holes=False, no_flip=True, iterations=80, margin=.001); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); U1 = uv.reshape(-1, 3, 2); bpy.data.objects.remove(o)
    kreuz = lambda a: np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])).sum() / 2; stk = []
    for t in range(6): k = T1 == t; a = U1[k]; fl = np.linalg.norm(np.cross(P[F1[k][:, 1]] - P[F1[k][:, 0]], P[F1[k][:, 2]] - P[F1[k][:, 0]]), axis=1).sum() / 2; stk.append((a - a.reshape(-1, 2).mean(0)) * math.sqrt(fl / kreuz(a)))  # in u, also echte Größe
    ort, m = packen(stk); U = np.zeros((len(F), 3, 2))
    for t in range(6): U1[T1 == t] = ort[t]
    U[li] = np.stack([U1[..., 0] / 1024, 1 - U1[..., 1] / 1024], -1); je = {}
    for f, u in zip(F1.tolist(), U[li]):  # rechte Seite: gleiche Dreiecke gespiegelt suchen
        je[tuple(sorted(f))] = dict(zip(f, u))
    fehlt = 0
    for i in np.flatnonzero(~li):
        s = sp[F[i]].tolist(); q = je.get(tuple(sorted(s)))
        if q is None: fehlt += 1; q = {}; c = P[s].mean(0); j = int(((mi[li] - c) ** 2).sum(1).argmin()); a = P[F1[j]]; T = np.linalg.lstsq(np.concatenate([a.T, np.ones((1, 3))]), np.concatenate([P[s].T, np.ones((1, 3))]), rcond=None)[0].T; q = {v_: t_ @ U[li][j] for v_, t_ in zip(s, T)}
        U[i] = [q[x] for x in s]
    print('  Textur Körper', round(m, 2), 'Bildpunkte je u, rechts ohne gleiches Dreieck', fehlt, 'von', int((~li).sum()), flush=True); return U
def packen(stk, zelle=8, luft=1):
    """Legt die Stücke gedreht und so groß wie möglich ins Feld. Rückgabe: Orte in Bildpunkten, Bildpunkte je Einheit"""
    B, H = FELD[0] // zelle, FELD[1] // zelle; wahl = np.stack(np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9)), -1).reshape(-1, 2); wahl = wahl[wahl.sum(1) <= 1.001]; bary = np.concatenate([1 - wahl.sum(1, keepdims=True), wahl], 1); folge = sorted(range(len(stk)), key=lambda i: -np.ptp(stk[i].reshape(-1, 2), axis=0).prod()); dreh = lambda a, w: a @ np.array([[math.cos(w), math.sin(w)], [-math.sin(w), math.cos(w)]])
    def versuch(m):
        frei = np.zeros((H, B)); aus = {}
        for i in folge:
            best = None
            for w in np.arange(24) / 24 * 2 * math.pi:
                a = dreh(stk[i], w) * m; a = a - a.reshape(-1, 2).min(0); z = np.floor(np.einsum('kb,fbd->fkd', bary, a).reshape(-1, 2) / zelle).astype(int); h, b = z[:, 1].max() + 1 + 2 * luft, z[:, 0].max() + 1 + 2 * luft
                if h > H or b > B: continue
                M = np.zeros((h, b))
                for dy in range(2 * luft + 1):
                    for dx in range(2 * luft + 1): M[z[:, 1] + dy, z[:, 0] + dx] = 1
                k = np.fft.irfft2(np.fft.rfft2(frei, (2 * H, 2 * B)) * np.conj(np.fft.rfft2(M, (2 * H, 2 * B))), (2 * H, 2 * B))[:H - h + 1, :B - b + 1]; j = np.argwhere(k < .5)
                if not len(j): continue
                p = j[(j[:, 1] * 1.0 + j[:, 0] * 1.2 + .3 * (j[:, 1] + b)).argmin()]; wert = max(p[1] + b, 0) + .4 * (p[0] + h)
                if best is None or wert < best[0]: best = (wert, p, M, a)
            if best is None: return None
            _, p, M, a = best; frei[p[0]:p[0] + M.shape[0], p[1]:p[1] + M.shape[1]] += M; aus[i] = a + (np.array([p[1], p[0]]) + luft) * zelle
        return aus
    lo, hi, gut = 4., 60., None
    for _ in range(9):
        m = (lo + hi) / 2; r = versuch(m)
        if r: lo, gut = m, (r, m)
        else: hi = m
    return gut


# ---------- Augen ----------
def augen(P, F, U, frei_):
    """Schneidet je Seite die Lidspalte aus, formt den Rand mandelförmig und gibt Mitte, Blickrichtung und Rand zurück. Das Oberlid steht etwas vor"""
    P = P.copy(); aus = []; weg_ = np.zeros(len(F), bool); BL = K.BLICK; start = K.AUGE + BL * 1.2; t = 0.
    for _ in range(80): t += float(K.oben((start - BL * t)[None])[0]) * .7
    for sx in (1, -1):
        m = V(sx, 1, 1); mi, n = (start - BL * t) * m, BL * m; e2 = norm(V(0, 1, 0) - n * n[1]); e1 = np.cross(e2, n); q = P - mi; nah = frei_ & ((q @ e1 / .39) ** 2 + (q @ e2 / .22) ** 2 < 1) & (np.abs(q @ n) < .5); lo = nah[F].all(1); weg_ |= lo; loch = F[lo]; E = np.concatenate([loch[:, [0, 1]], loch[:, [1, 2]], loch[:, [2, 0]]]).tolist(); es = set(map(tuple, E)); rand = dict((a, b) for a, b in E if (b, a) not in es); k = [next(iter(rand))]
        while rand[k[-1]] != k[0]: k.append(rand[k[-1]])
        k = np.array(k); R = P[k]; q = R - mi; w = np.arctan2(q @ e2 / .15, q @ e1 / .39); zy, au = np.sin(w), np.cos(w) * sx  # au: 1 am äußeren Lidwinkel
        ziel = mi + e1 * (.415 * np.cos(w))[:, None] + e2 * (np.where(zy > 0, .200, .160) * np.sign(zy) * np.abs(zy) ** 1.1 - .085 * au)[:, None] + n * (.075 * np.maximum(zy, 0) - .03 - .10 * au ** 2 * (au > 0) - .05 * au ** 2 * (au < 0))[:, None]
        # Verschiebung des Rands weich in die Umgebung auslaufen lassen
        D = np.zeros_like(P); D[k] = ziel - R; fest = np.zeros(len(P), bool); fest[k] = True; dist = np.linalg.norm(P - mi, axis=1); frei = (dist < .8) & ~fest; E = kanten(F[~weg_]); E = E[(dist[E] < 1.2).all(1)]; E = np.concatenate([E, E[:, ::-1]]); z = np.bincount(E[:, 0], minlength=len(P))[:, None] + 1e-9
        for _ in range(60): S = np.zeros_like(D); np.add.at(S, E[:, 0], D[E[:, 1]]); D[frei] = (S / z)[frei]
        P += D; aus.append(dict(mitte=mi, n=n, e1=e1, e2=e2, rand=k, sx=sx)); print('  Lidrand', len(k), 'Punkte', flush=True)
    return P, F[~weg_], U[~weg_], aus


# ---------- Maul ----------
def schnitt(P, F, U, felder, bereich, g):
    """Trennt den Unterkiefer dort ab, wo g das Vorzeichen wechselt (Fuge zwischen Lefze und Unterkiefer). felder: weitere Werte je Ecke, die mitwandern"""
    g = np.where(bereich, g, 9.0); E = kanten(F); a, b = E.T
    # Ecken dicht an der Linie genau darauf setzen, das vermeidet Splitter
    for _ in range(2):
        q = (g[a] * g[b] < 0) & (np.abs(g[a]) < 5) & (np.abs(g[b]) < 5); t = np.abs(g[a]) / (np.abs(g[a]) + np.abs(g[b]) + 1e-12); zz = P[a, 2] * (1 - t) + P[b, 2] * t; q &= zz > ECKE
        for i in np.flatnonzero(q):
            j, k = (a[i], b[i]) if t[i] < .28 else (b[i], a[i]) if t[i] > .72 else (-1, -1)
            if j >= 0 and g[j] != 0 and g[k] != 0: tt = abs(g[j]) / (abs(g[j]) + abs(g[k])); P[j] = P[j] * (1 - tt) + P[k] * tt; g[j] = 0
    teil = {}; NP, NF = [], {k: [] for k in felder}; n0 = len(P)
    def mitte(i, j):
        k = (min(i, j), max(i, j))
        if k not in teil:
            t = abs(g[i]) / (abs(g[i]) + abs(g[j])); teil[k] = (n0 + len(NP), k[0] == i, t); NP.append(P[i] * (1 - t) + P[j] * t)
            for f in felder: NF[f].append(felder[f][i] * (1 - t) + felder[f][j] * t)
        o, vor, t = teil[k]; return o, (t if vor == (k[0] == i) else 1 - t)
    schneide = lambda i, j: g[i] * g[j] < 0 and abs(g[i]) < 5 and abs(g[j]) < 5 and (P[i, 2] * abs(g[j]) + P[j, 2] * abs(g[i])) / (abs(g[i]) + abs(g[j])) > ECKE
    F2, U2 = [], []
    for f, u in zip(F.tolist(), U):
        c = [schneide(f[i], f[(i + 1) % 3]) for i in range(3)]
        if not any(c): F2.append(f); U2.append(u); continue
        ring, ru = [], []
        for i in range(3):
            j = (i + 1) % 3; ring.append(f[i]); ru.append(u[i])
            if c[i]: m, t = mitte(f[i], f[j]); ring.append(m); ru.append(u[i] * (1 - t) + u[j] * t)
        k = next(i for i in range(len(ring)) if ring[i] >= n0)  # von einem Schnittpunkt aus auffächern
        if len(ring) == 5:  # zwei Schnitte: Spitze abtrennen, Rest als Viereck
            s = [i for i in range(5) if ring[i] >= n0]; i, j = s; i, j = (i, j) if j - i == 2 else (j, i); sp = (i + 1) % 5; v = [(j + 1) % 5, (j + 2) % 5]; T = [(i, sp, j), (j, v[0], v[1]), (j, v[1], i)]
        else: T = [(k, (k + 1) % 4, (k + 2) % 4), (k, (k + 2) % 4, (k + 3) % 4)]
        for t in T: F2.append([ring[i] for i in t]); U2.append(np.array([ru[i] for i in t]))
    P = np.concatenate([P, np.array(NP)]); g = np.concatenate([g, np.zeros(len(NP))]); felder = {k: np.concatenate([v, np.array(NF[k])]) for k, v in felder.items()}; F, U = np.array(F2), np.array(U2)
    null = (g == 0) & (P[:, 2] > ECKE); gm = np.where(np.abs(g[F]) < 5, g[F], 0).sum(1); unten = (gm < 0) & (np.abs(g[F]) < 5).all(1); oben = (gm > 0) & (np.abs(g[F]) < 5).all(1)
    ku = lambda M: set(tuple(sorted(e)) for t in M.tolist() for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if null[e[0]] and null[e[1]]); linie = ku(F[unten]) & ku(F[oben]); nb = {}
    for i, j in linie: nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
    # längster zusammenhängender Zug von Maulwinkel zu Maulwinkel
    enden = [i for i in nb if len(nb[i]) == 1]; best = []
    for e in enden:
        z = [e]; vor = None
        while True:
            w = [k for k in nb[z[-1]] if k != vor and k not in z]
            if not w: break
            vor = z[-1]; z.append(w[0])
        if len(z) > len(best): best = z
    if P[best[0], 0] > 0: best = best[::-1]
    inn = best[1:-1]; neu = {i: len(P) + n for n, i in enumerate(inn)}; P = np.concatenate([P, P[inn]]); felder = {k: np.concatenate([v, v[inn]]) for k, v in felder.items()}; F[unten] = [[neu.get(i, i) for i in t] for t in F[unten].tolist()]
    return P, F, U, felder, np.array(best), np.array([best[0]] + [neu[i] for i in inn] + [best[-1]]), unten


def kiefer(P, F, oben, unten_l, unten):
    """Wie stark jede Ecke dem Unterkiefer folgt: vorn ganz, zum Maulwinkel weich auslaufend. Ober- und Unterlippe sind getrennt, deshalb vermischt sich nichts"""
    n = len(P); w = np.zeros(n); fest = np.ones(n, bool); u = np.zeros(n, bool); u[np.unique(F[unten])] = True; o = np.zeros(n, bool); o[oben[1:-1]] = True; f0 = NEU['Kopf'][2]; h = P[:, 1] - lippe(P[:, 0], P[:, 2]); w[u & (P[:, 2] > ECKE + .7)] = 1; zone = (P[:, 2] > f0 + 1.0) & (h < 1.1) & (P[:, 2] < ECKE + .75); zone |= u & (P[:, 2] <= ECKE + .75); fest[zone] = False; fest[o & (P[:, 2] > ECKE + .55)] = True
    E = kanten(F); E = np.concatenate([E, E[:, ::-1]]); z = np.bincount(E[:, 0], minlength=n) + 1e-9
    for _ in range(400): S = np.bincount(E[:, 0], w[E[:, 1]], minlength=n) / z; w = np.where(fest, w, S)
    return w


def form(pfad):
    """Baut den erwachsenen Hund. Rückgabe: Ecken in u, Dreiecke, Texturorte, Gewichte ohne Ohren und Kiefer, Knochenliste, Ohranteil"""
    P, F, U = lade(pfad); s = []
    for sx in (1, -1): c = np.flatnonzero((P[:, 0] * sx > 2.75) & (P[:, 2] > 12) & (P[:, 2] < 16.5) & (P[:, 1] > 16) & (P[:, 1] < 19.7)); s.append(int(c[P[c, 1].argmin()]))
    D = weg(P, F, s); wo = stufe(5.6, 3.4, D); B0, B1 = knochen(ALT, RUTE_ALT), knochen(NEU, rute_neu()); W = waerme(P, F, B0); n = [b[0] for b in B0]; ik = n.index('Kopf')
    # Ohren und Fang gehören ganz zum Kopf
    vorn = np.maximum(stufe(12.6, 14.2, P[:, 2]) * (P[:, 1] > 16), wo); W *= 1 - vorn[:, None]; W[:, ik] += vorn; W = glatt(W, F, 6); W /= W.sum(1, keepdims=True)
    Q = laeufe(umbau(P, W, B0, B1), W, n); Q = glatt(Q, F, 1, .25); Q[:, 1] += BODEN - Q[:, 1].min(); c, ax = hals_ort(); k = (wo[F] < .5).all(1); Q, F, U, W, rand = kappen(Q, F[k], U[k], W, c, ax); U = texturorte(Q, F, W, n)
    # Kopf und Ohren ansetzen
    n0 = len(Q); KP, KF, KU, KW = K.netz(Q[rand], W[rand], c, ax, ik); ziel = np.concatenate([rand, n0 + np.arange(len(KP))]); Q = np.concatenate([Q, KP]); F = np.concatenate([F, ziel[KF]]); U = np.concatenate([U, KU]); W = np.concatenate([W, KW]); neu = np.zeros(len(Q), bool); neu[n0:] = True; wo = np.zeros(len(Q))
    Q, F, U, auge = augen(Q, F, U, neu); g = K.unten(Q) - K.oben(Q); Q, F, U, fe, oben, unten_l, unten = schnitt(Q, F, U, dict(W=W, wo=wo), neu & (Q[:, 2] > ECKE - 1.2) & (Q[:, 1] < 20.6), g); kw = kiefer(Q, F, oben, unten_l, unten); print('  Lippe', len(oben), 'Punkte, Kiefer', int((kw > .5).sum()), flush=True); W, wo = fe['W'], fe['wo']
    for sx in (1, -1): p, f, u, t = K.ohr(sx); F = np.concatenate([F, f + len(Q)]); U = np.concatenate([U, u]); Q = np.concatenate([Q, p]); w = np.zeros((len(p), W.shape[1])); w[:, ik] = 1; W = np.concatenate([W, w]); wo = np.concatenate([wo, stufe(.03, .28, t)]); kw = np.concatenate([kw, np.zeros(len(p))])
    # unbenutzte Ecken entfernen
    nutzt = np.zeros(len(Q), bool); nutzt[F.ravel()] = True; neu = np.cumsum(nutzt) - 1
    for a in auge: a['rand'] = neu[a['rand']]
    return dict(P=Q[nutzt], F=neu[F], U=U, W=W[nutzt], B=B1, wo=wo[nutzt], kiefer=kw[nutzt], auge=auge, oben=neu[oben], unten=neu[unten_l])


def hals_ort():
    """Mitte und Richtung des Halsbands. Genau dort beginnt auch der neue Kopf"""
    h1, h2 = V(*NEU['Hals1']), V(*NEU['Hals2']); return h1 + (h2 - h1) * 1.12, norm(norm(V(*NEU['Kopf']) - h1) + V(0, .10, .22))
