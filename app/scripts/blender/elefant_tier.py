# Gemeinsamer Bau für Giraffe und Elefant: aus der fertigen Form (elefant_form, giraffe_form) werden Netzstufen, Gewichte, UV, Bilder, Haarkarten und GLB.
# Nutzt die Werkzeuge aus tiere_lib.py (Ausdünnen, UV, Bilder speichern, GLB). Formen rechnen in Blender-Achsen, das GLB braucht +y oben, +z vorn.
import sys, os, math, time, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import tiere_lib as T
from elefant_lib import *
sag = T.sag
def G(P): P = np.asarray(P, F32); return np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)   # Blender -> glTF
def B(P): P = np.asarray(P, F32); return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)   # glTF -> Blender
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
# ---------- Zwischenstände ----------
# Ein Bau darf Blender nur etwa 15 Minuten am Stück belegen. Mit TIER_ZWISCHEN (Ordner) merkt er sich jeden teuren Schritt, hört rechtzeitig mit Code 7 auf und macht beim nächsten Start dort weiter
_ZW, _T0, _PAUSE = os.environ.get('TIER_ZWISCHEN'), time.time(), float(os.environ.get('TIER_PAUSE', 780)); _lauf = None   # _lauf: der Schritt, der gerade rechnet: [Name, fertige Blöcke, Zähler]
# RECHNEN: läuft ohne Blender als reines Python (Oberfläche, Muster, Falten, Schatten, Farbe), zwei Threads. Netz, Bilder speichern und GLB bleiben bei Blender
RECHNEN = os.environ.get('TIER_RECHNEN') == '1'; NUR_NETZ = os.environ.get('TIER_NUR_NETZ') == '1'
if RECHNEN: from concurrent.futures import ThreadPoolExecutor; _POOL = ThreadPoolExecutor(2)
if _ZW and not RECHNEN and os.path.exists(_ZW + '/rechnet'): print('TIER wartet: der Rechenlauf ohne Blender ist noch nicht fertig', flush=True); os._exit(7)   # Platz sofort wieder freigeben
def _weg(name, was): p = f'{_ZW}/{name}.pkl'; pickle.dump(was, open(p + '.neu', 'wb'), protocol=4); os.replace(p + '.neu', p)
def _pause(wo): sag('PAUSE', wo); sys.stdout.flush(); os._exit(7)
def merke(name, f):
    """Ergebnis von f() aufheben oder das aufgehobene nehmen. f darf nichts nebenbei verändern"""
    global _lauf
    if not _ZW: return f()
    p, h = f'{_ZW}/{name}.pkl', f'{_ZW}/{name}.halb.pkl'
    if os.path.exists(p): sag('übernommen', name); return pickle.load(open(p, 'rb'))
    if name == 'netze' and RECHNEN: raise RuntimeError('Das Netz muss vorher Blender bauen')
    if NUR_NETZ and name != 'netze': _pause('Netz fertig, der Rest wird ohne Blender gerechnet')
    if not RECHNEN and time.time() - _T0 > _PAUSE * .55: _pause('vor ' + name)
    _lauf = [name, pickle.load(open(h, 'rb')) if os.path.exists(h) else {}, 0]; r = f(); _lauf = None; _weg(name, r)
    if os.path.exists(h): os.remove(h)
    return r
def gerechnet():
    """Ende des Rechenlaufs: alles Weitere braucht Blender"""
    if RECHNEN: sag('gerechnet'); sys.stdout.flush(); os._exit(0)
def teilweise(f, n, block=300000):
    out, nr = [], None
    if _lauf: nr = _lauf[2]; _lauf[2] += 1
    if RECHNEN:   # zwei kleine Blöcke zugleich, der Speicher bleibt klein
        block = 100000; orte = list(range(0, n, block)); alt = _lauf[1] if nr is not None else {}; out = []
        for i in range(0, len(orte), 2):
            paar = [a for a in orte[i:i + 2] if (nr, block, a) not in alt]; neu = dict(zip(paar, _POOL.map(lambda a: f(slice(a, min(n, a + block))), paar)))
            for a in orte[i:i + 2]:
                out.append(neu[a] if a in neu else alt[nr, block, a])
                if nr is not None: alt[nr, block, a] = out[-1]
        return tuple(np.concatenate(x) for x in zip(*out)) if isinstance(out[0], tuple) else np.concatenate(out)
    for a in range(0, n, block):
        if nr is not None and (nr, block, a) in _lauf[1]: out.append(_lauf[1][nr, block, a]); continue
        out.append(f(slice(a, min(n, a + block))))
        if nr is not None:
            _lauf[1][nr, block, a] = out[-1]
            if time.time() - _T0 > _PAUSE: _weg(_lauf[0] + '.halb', _lauf[1]); _pause('in ' + _lauf[0])
    return tuple(np.concatenate(x) for x in zip(*out)) if isinstance(out[0], tuple) else np.concatenate(out)

# ---------- Zusatzteile ----------
def kugel(ort, blick, r, ringe=7, seiten=20, offen=100):
    """Vordere Augenkappe, Pol in Blickrichtung (Blender-Achsen)"""
    b = nrm(np.array(blick, float)); s = nrm(np.cross(b, [0, 0, 1])); o = np.cross(s, b); V = [np.array(ort) + b * r]; F = []
    for i in range(1, ringe + 1):
        a = math.radians(offen) * i / ringe
        for j in range(seiten): t = 2 * math.pi * j / seiten; V.append(np.array(ort) + r * (b * math.cos(a) + (s * math.cos(t) + o * math.sin(t)) * math.sin(a)))
    ix = lambda i, j: 1 + (i - 1) * seiten + j % seiten
    for j in range(seiten): F.append((0, ix(1, j), ix(1, j + 1)))
    for i in range(1, ringe):
        for j in range(seiten): F += [(ix(i, j), ix(i + 1, j), ix(i + 1, j + 1)), (ix(i, j), ix(i + 1, j + 1), ix(i, j + 1))]
    return richtig(np.array(V), np.array(F), np.array(ort))
def richtig(V, F, mitte):
    c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); d = (n * (c - mitte)).sum(1) < 0; F[d] = F[d][:, ::-1]; return V, F
def rohrnetz(P, seiten=12, n=14):
    """Glattes Rohr mit runder Spitze. P: (x, f, z, Dicke a, Dicke b)"""
    P = np.asarray(P, float); C = spline(P[:, [1, 2, 0, 3, 4]], n); C = np.stack([C[:, 2], -C[:, 0], C[:, 1], C[:, 3]], 1); D = nrm(np.gradient(C[:, :3], axis=0)); V, F = [], []
    u = nrm(np.cross(D[0], [1, 0, 0]))
    for i in range(n):
        u = nrm(u - D[i] * (u @ D[i])); v = np.cross(D[i], u)
        for j in range(seiten): t = 2 * math.pi * j / seiten; V.append(C[i, :3] + (u * math.cos(t) + v * math.sin(t)) * C[i, 3])
    V.append(C[-1, :3] + D[-1] * C[-1, 3] * .9); e = len(V) - 1
    for i in range(n - 1):
        for j in range(seiten): a, b, c, d = i * seiten + j, i * seiten + (j + 1) % seiten, (i + 1) * seiten + j, (i + 1) * seiten + (j + 1) % seiten; F += [(a, c, d), (a, d, b)]
    for j in range(seiten): F.append(((n - 1) * seiten + j, e, (n - 1) * seiten + (j + 1) % seiten))
    V, F = np.array(V), np.array(F); q = V[F].mean(1); i = np.argmin(((q[:, None] - C[None, :, :3])**2).sum(2), 1); m = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); d = (m * (q - C[i, :3])).sum(1) < 0; F[d] = F[d][:, ::-1]; return V, F
def spiegel(V, F): W = V.copy(); W[:, 0] *= -1; return W, F[:, ::-1].copy()

# ---------- Gewichte ----------
class Kette:
    """Knochen entlang eines Zugs. gelenke: [(Knochen, Lage (x, f, z) oder None für den Anfang, halbe Breite des Übergangs in m)]"""
    def __init__(s, zug, gelenke, seite=True, weich=1.): s.z, s.g, s.seite, s.weich = zug, gelenke, seite, weich; s.C = zug.C; isr = isinstance(zug, Rohr); s.P = s.C[:, [1, 2]] if isr else s.C[:, [0, 1]]; s.len = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))])
    def __call__(s, P, nr):
        X, F, Z = P[:, 0], -P[:, 1], P[:, 2]; T = s.z.lokal(X, F, Z)[0]; l = np.interp(T * (len(s.P) - 1), np.arange(len(s.P)), s.len); W = np.zeros((len(P), len(nr)), F32); rest = np.ones(len(P), F32); namen = [g[0] for g in s.g]; w = []
        for i, (k, o, b) in enumerate(s.g):
            if i == 0: w.append(np.ones(len(P), F32)); continue
            j = o if np.isscalar(o) else s.len[np.argmin(((s.P - np.array(o[1:]))**2).sum(1))]; w.append(stufe(l, j - b, j + b).astype(F32))
        for i, k in enumerate(namen):
            g = w[i] * (1 - w[i + 1] if i + 1 < len(w) else 1) if i else (1 - w[1] if len(w) > 1 else w[0])
            if s.seite: W[:, nr[k + 'L']] += g * (X >= 0); W[:, nr[k + 'R']] += g * (X < 0)
            else: W[:, nr[k]] += g
        return W
def abstand(teile, P):
    d = np.full(len(P), 9., F32); X, F, Z = P[:, 0], -P[:, 1], P[:, 2]
    for t in teile: d = np.minimum(d, t.abstand(X, F, Z))
    return d
def gewichte(gruppen, P, tri, gr, knochen, weich, runden):
    """gruppen: [(Teile, Funktion(P, nr) -> n x Knochen, Vorrang in m)]. Nahe Teile teilen sich eine Ecke weich, danach über die Kanten geglättet"""
    nr = {k[0]: i for i, k in enumerate(knochen)}; D = np.stack([np.maximum(abstand(t, P), -.6 * weich) - v for t, _, v in gruppen]); w = np.exp(-(D - D.min(0)) / weich * 2.2); w /= w.sum(0); W = np.zeros((len(P), len(nr)), F32)
    for i, (_, f, _) in enumerate(gruppen): W += w[i][:, None] * f(P, nr)
    m = gr.max() + 1; V = np.zeros((m, W.shape[1]), F32); V[gr] = W; e = np.concatenate([gr[tri[:, [0, 1]]], gr[tri[:, [1, 2]]], gr[tri[:, [2, 0]]]]); e = np.unique(np.sort(e, 1), axis=0); c = np.bincount(e.ravel(), minlength=m).astype(F32)[:, None]
    for _ in range(runden): S = np.zeros_like(V); np.add.at(S, e[:, 0], V[e[:, 1]]); np.add.at(S, e[:, 1], V[e[:, 0]]); V = V * .5 + S / np.maximum(c, 1) * .5
    W = V[gr]; ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); return ix.astype(np.uint8), w

# ---------- Netze ----------
def flaechen(o, attr=False):
    me = o.data; n = len(me.polygons); a = np.zeros(n, int); me.polygons.foreach_get('material_index', a); return a
def abwickeln(o, bereich, gross, rand=.0018, winkel=66):
    """UV je Körperteil (bereich: Nummer je Fläche), damit keine Insel zu lang wird und das Bild gut gefüllt ist. gross: Feinheit je Fläche"""
    me = o.data; aktiv(o); n = len(me.polygons)
    if not me.uv_layers: me.uv_layers.new(name='uv')
    for b in np.unique(bereich):
        me.polygons.foreach_set('select', bereich == b); me.edges.foreach_set('select', np.zeros(len(me.edges), bool)); me.vertices.foreach_set('select', np.zeros(len(me.vertices), bool)); me.update()
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', bereich == b); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(winkel), island_margin=rand, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, F32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float); nl = np.empty(n, int); me.polygons.foreach_get('loop_total', nl); ls = np.empty(n, int); me.polygons.foreach_get('loop_start', ls); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); ar = np.empty(n, F32); me.polygons.foreach_get('area', ar); eltern = list(range(n))
    def wurzel(a):
        while eltern[a] != a: eltern[a] = eltern[eltern[a]]; a = eltern[a]
        return a
    kante = {}
    for f in range(n):
        for q in range(nl[f]):
            a, b = ls[f] + q, ls[f] + (q + 1) % nl[f]; k = (bereich[f],) + tuple(sorted(((vi[a], round(uv[a, 0], 5), round(uv[a, 1], 5)), (vi[b], round(uv[b, 0], 5), round(uv[b, 1], 5)))))
            if k in kante: eltern[wurzel(f)] = wurzel(kante[k])
            else: kante[k] = f
    w = np.array([wurzel(f) for f in range(n)]); x0 = 0.
    for r in np.unique(w):   # jede Insel auf ihre echte Größe mal Feinheit bringen und vorerst nebeneinander legen
        fs = np.nonzero(w == r)[0]; li = np.concatenate([np.arange(ls[f], ls[f] + nl[f]) for f in fs]); fl = 0.
        for f in fs: p = uv[ls[f]:ls[f] + nl[f]]; q = np.roll(p, -1, 0); fl += abs((p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum()) / 2
        g = float((gross[fs] * ar[fs]).sum() / max(ar[fs].sum(), 1e-9)); s = math.sqrt(ar[fs].sum() / max(fl, 1e-12)) * g; p = uv[li] * s; p -= p.min(0); p[:, 0] += x0; x0 += np.ptp(p[:, 0]) + .01; uv[li] = p
    me.uv_layers.active.data.foreach_set('uv', (uv * .02).astype(F32).ravel()); me.polygons.foreach_set('select', np.ones(n, bool)); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=rand); bpy.ops.object.mode_set(mode='OBJECT'); sag('Inseln', len(np.unique(w)))
def entfalten(o, q, form, runden=14):
    """Beim Ausdünnen umgeklappte Dreiecke (dünner Ohrrand) glätten: ihre Ecken zur Mitte der Nachbarn ziehen und wieder auf die Oberfläche legen"""
    o.data.calc_loop_triangles(); t = np.zeros(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); q = q.astype(F32); k1, k2 = np.concatenate([t[:, 0], t[:, 1], t[:, 2]]), np.concatenate([t[:, 1], t[:, 2], t[:, 0]]); erst = None
    for i in range(runden):
        nt = nrm(np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])); m = (q[t[:, 0]] + q[t[:, 1]] + q[t[:, 2]]) / 3; b = np.nonzero((nt * form.normale(m, .003)[0]).sum(1) < .15)[0]; tief = form(m[b]) > -.05; b = b[tief]; erst = len(b) if erst is None else erst
        if not len(b): break
        v = np.unique(t[b]); su, an = np.zeros((len(q), 3)), np.zeros(len(q)); np.add.at(su, k1, q[k2]); np.add.at(an, k1, 1); np.add.at(su, k2, q[k1]); np.add.at(an, k2, 1); q[v] = form.auf(.4 * q[v] + .6 * (su[v] / np.maximum(an[v], 1)[:, None]).astype(F32), 2, weit=.006)
    sag('umgeklappt', erst, 'nach', i, 'Runden noch', len(b)); return q
def verfeinern(o, wahl):
    """gewählte Flächen einmal teilen, damit dort runde Linien rund bleiben (Lidrand)"""
    me = o.data; aktiv(o); n = len(me.polygons); c = np.zeros(n * 3, F32); me.polygons.foreach_get('center', c); w = wahl(c.reshape(-1, 3)); null = lambda k: np.zeros(k, bool)
    me.vertices.foreach_set('select', null(len(me.vertices))); me.edges.foreach_set('select', null(len(me.edges))); me.polygons.foreach_set('select', null(n)); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', w); me.update()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=1); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY', ngon_method='BEAUTY'); bpy.ops.object.mode_set(mode='OBJECT'); sag('verfeinert', int(w.sum()), 'Flächen, jetzt', len(me.polygons))
def netze(*a, **b): return merke('netze', lambda: _netze(*a, **b))
def _netze(form, kasten, voxel, ziele, wichtig, extra, gross, bereich, faktor=1.3, winkel=66, fein=()):
    """Feines Netz ausdünnen, Augen und Zähne anhängen (Werkstoffnummer = Art), eine UV für alles, dann die gröberen Stufen. Alles in Blender-Achsen"""
    P, Q = gitter(form, *kasten, voxel); sag('Gitter', len(P)); o = netz('leib', P, Q); T.ausduennen(o, ziele[0], wichtig(P), faktor)
    for w in fein: verfeinern(o, w); T.setz_xyz(o, form.auf(T.feld_xyz(o), 3, weit=.015))
    q = T.feld_xyz(o); q = form.auf(q, 3, weit=.015); q = entfalten(o, q, form); T.setz_xyz(o, q); d = form(q); sag('nah', len(o.data.polygons), 'Lage vorher höchstens', round(float(np.abs(d).max()) * 1000, 1), 'mm daneben')
    for i in range(1 + max([e[0] for e in extra], default=0)): o.data.materials.append(bpy.data.materials.new('art%d' % i))
    teile = [o]
    for art, V, F in extra: x = netz('extra', V, F); [x.data.materials.append(m) for m in o.data.materials]; x.data.polygons.foreach_set('material_index', np.full(len(F), art)); teile.append(x)
    aktiv(o); [x.select_set(True) for x in teile]; bpy.ops.object.join()
    c = np.zeros(len(o.data.polygons) * 3, F32); o.data.polygons.foreach_get('center', c); c = c.reshape(-1, 3); m = flaechen(o); abwickeln(o, np.where(m > 0, 90 + m, bereich(c)), gross(c, m), winkel=winkel); sag('UV'); out = {}
    for i, name in enumerate(('nah', 'mittel', 'fern')):
        if i: T.ausduennen(o, ziele[i], wichtig(T.feld_xyz(o)), faktor * .7)
        out[name] = auslesen(o, form); sag(name, len(out[name]['tri']), 'Dreiecke', len(out[name]['p']), 'Ecken')
    return out
def auslesen(o, form):
    p, uv, tri, gr = T.ecken(o); o.data.calc_loop_triangles(); m = np.zeros(len(o.data.loop_triangles), int); o.data.loop_triangles.foreach_get('material_index', m); ng = T.normalen(p, tri, gr); art = np.zeros(len(p), int); art[tri.ravel()] = np.repeat(m, 3); n = ng.copy(); k = art == 0; n[k] = form.normale(p[k], .004)[0]; schlecht = (n * ng).sum(1) < .35; n[schlecht] = ng[schlecht]; return dict(p=p, n=n.astype(F32), uv=uv, tri=tri, gr=gr, art=art, triart=m)

# ---------- Bilder ----------
def karte(form, N, groesse):
    K = merke('karte', lambda: _karte(form, N, groesse))
    if os.environ.get('TIER_FENSTER'):   # Probe: nur ein Ausschnitt des Bildes (x, y, breit, hoch)
        x, y, b, h = map(int, os.environ['TIER_FENSTER'].split(',')); m = np.zeros((groesse, groesse), bool); m[y:y + h, x:x + b] = True; w = m[K['voll']]; K = {n: (v & m if n == 'voll' else v[w] if n in ('tx', 'p', 'n', 'ng', 'tu', 'tv', 'art') else v) for n, v in K.items()}; K['k'] = np.nonzero(K['art'] == 0)[0]
    K['texel'] = lambda m: round(float(np.sqrt(np.median(K['tx'][m]))) / groesse * 1000, 2); return K
def _karte(form, N, groesse):
    """Lage, feine Normale und Art jedes Bildpunkts"""
    P, n0, uv, tri = N['p'], N['n'], N['uv'], N['tri']; D, W = T.rastern(uv, tri, groesse); voll = D >= 0; t = tri[D[voll]]; b = np.clip(W[voll], 0, 1); b /= b.sum(1, keepdims=True); p = (P[t] * b[..., None]).sum(1).astype(F32); n = nrm((n0[t] * b[..., None]).sum(1)).astype(F32); art = N['triart'][D[voll]]; q = p.copy(); fein = n.copy(); k = np.nonzero(art == 0)[0]; sag('Karte', groesse, len(p), 'Punkte, gefüllt', round(len(p) / groesse**2 * 100), '%')
    q[k] = teilweise(lambda s: form.auf(p[k[s]], 2, weit=.02), len(k)); fein[k] = teilweise(lambda s: form.normale(q[k[s]], .002)[0], len(k)); falsch = k[((fein[k] * n[k]).sum(1) < .25) | (np.linalg.norm(q[k] - p[k], axis=1) > .03)]; q[falsch] = p[falsch]; fein[falsch] = n[falsch]; sag('Oberfläche, nicht passend', len(falsch))
    c = (fein * n).sum(1); steil = np.nonzero(c < .55)[0]; fein[steil] = .55 * n[steil] + .835 * nrm(fein[steil] - c[steil, None] * n[steil])   # nie steiler als 57 Grad zum Netz, sonst werden Kanten schwarz
    A, C, E = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]; ua, uc, ue = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]; e1, e2 = C - A, E - A; d1, d2 = uc - ua, ue - ua; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]; tu = ((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det)[D[voll]]; tv = ((e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det)[D[voll]]
    tu = nrm(tu - n * (tu * n).sum(1, keepdims=True)); tv = nrm(tv - n * (tv * n).sum(1, keepdims=True)); return dict(voll=voll, tx=(np.linalg.norm(np.cross(e1, e2), axis=1) / np.maximum(np.abs(det[:, 0]), 1e-12))[D[voll]].astype(F32), p=q, n=fein, ng=n, tu=tu, tv=tv, art=art, k=k, groesse=groesse)
def schatten(form, K, **b): return merke('schatten', lambda: _schatten(form, K, **b))
def _schatten(form, K, weiten=(.015, .04, .10, .22, .42), staerke=1.1):
    k = K['k']; ao = np.zeros(len(K['p']), F32); q, n = K['p'][k], K['n'][k]; ges = 0; a = 0
    for i, h in enumerate(weiten): w = .66**i; d = teilweise(lambda s: form(q[s] + n[s] * h), len(k)); a = a + w * np.clip((h - d) / h, 0, 1); ges += w
    ao[k] = np.clip(a / ges * staerke, 0, .93); return 1 - ao
def neigen(K, hoehe, e=.0016, pixel=0.):
    """pixel > 0: Neigung über so viele Bildpunkte messen (mittig). Sonst werden Falten, die schmaler sind als ein Bildpunkt, zu gestrichelten Linien"""
    K['nf'], K['h'] = merke('neigen', lambda: _neigen(K, hoehe, e, pixel)); return K['h']
def _neigen(K, hoehe, e, pixel=0.):
    """Feine Normale aus einer Höhenfunktion hoehe(P, s) (s = Ausschnitt der Körperpunkte)"""
    k = K['k']; q, n = K['p'][k], K['n'][k]; tx = nrm(np.cross(n, np.where(np.abs(n[:, 2:3]) < .9, np.array([0, 0, 1], F32), np.array([1, 0, 0], F32)))); ty = np.cross(n, tx)
    def f(s): h0 = hoehe(q[s], s); hx = hoehe(q[s] + tx[s] * e, s); hy = hoehe(q[s] + ty[s] * e, s); return h0, nrm(n[s] - tx[s] * ((hx - h0) / e)[:, None] - ty[s] * ((hy - h0) / e)[:, None])
    if pixel:
        E = np.clip(np.sqrt(K['tx'][k]) / K['groesse'] * pixel, .0010, .0090).astype(F32)[:, None] * .5
        def f(s): a = E[s]; hx = hoehe(q[s] + tx[s] * a, s) - hoehe(q[s] - tx[s] * a, s); hy = hoehe(q[s] + ty[s] * a, s) - hoehe(q[s] - ty[s] * a, s); return hoehe(q[s], s), nrm(n[s] - tx[s] * (hx[:, None] / (2 * a)) - ty[s] * (hy[:, None] / (2 * a)))
    h, m = teilweise(f, len(k)); fein = K['n'].copy(); fein[k] = m; H = np.zeros(len(K['p']), F32); H[k] = h; return fein, H
def normalbild(K): nm = np.stack([(K['nf'] * K['tu']).sum(1), -(K['nf'] * K['tv']).sum(1), np.maximum((K['nf'] * K['ng']).sum(1), .42)], 1); return nrm(nm) * .5 + .5
def bild(K, w, rand=20): b = np.zeros((K['groesse'], K['groesse'], w.shape[1]), F32); b[K['voll']] = w; return T.fuellen(b, K['voll'], rand)
def gemerkt(name, f):
    """Fertiges Bild (0..1) als 16-Bit-Zahlen aufheben"""
    return merke(name, lambda: (np.clip(f(), 0, 1) * 65535 + .5).astype(np.uint16)).astype(F32) / 65535
def kleiner(b, n):
    k = b.shape[0] // n; return b if k < 2 else b.reshape(n, k, n, k, -1).mean((1, 3))
def sichern(pfad, b, q, voll=2048):
    """Bild in voller Größe und dazu die kleine Fassung (.h, höchstens 512) für schwache Geräte: hält Stufe 0 unter 6 MB"""
    if RECHNEN: return
    T.speichern(pfad, kleiner(b, min(voll, b.shape[0])), q, halb=False); T.speichern(pfad.replace('.webp', '.h.webp'), kleiner(b, 512), q, halb=False)
def hexf(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F32)
def mal(f, g, c): return f * (1 - g[:, None]) + (hexf(c) if isinstance(c, str) else c) * g[:, None]
def misch(a, b, g): a, b = [hexf(x) if isinstance(x, str) else x for x in (a, b)]; return a * (1 - g[:, None]) + b * g[:, None]
def auge(K, art, ort, blick, iris, pupille='#060505', weit=.56, quer=2.6, lid='#1a1310', r=.027, glanz=.85, rand=(.84, .98), punkt=(.20, .33), gr=1.):
    """Augapfel malen: dunkle Iris mit Strahlen, liegende Pupille, dunkler Rand. Gibt (Maske, Farbe) der Augenpunkte zurück"""
    m = np.nonzero(K['art'] == art)[0]; p = K['p'][m]; s = np.where(p[:, 0] >= 0, 1, -1).astype(F32)[:, None]; q = p * np.concatenate([s, np.ones_like(s), np.ones_like(s)], 1); d = nrm(q - np.array(ort, F32)); b = nrm(np.array(blick, F32)); se = nrm(np.cross(b, np.array([0, 0, 1], F32))); ob = np.cross(se, b); a = np.arccos(np.clip(d @ b, -1, 1)); u, v = d @ se, d @ ob; w = np.arctan2(v, u); f = np.tile(hexf(lid), (len(m), 1))
    st = .5 + .5 * np.sin(w * 37 + 3 * np.sin(w * 9)) * np.clip(a * 2, 0, 1); ir = misch(iris[0], iris[1], np.clip(st * .6 + .4 * stufe(a, .25, .75), 0, 1)); g = stufe(-a, -rand[1], -rand[0]); f = mal(f, g, ir); f = mal(f, stufe(-np.sqrt(u * u + quer * v * v), -weit * .62, -weit * .52), pupille); f = mal(f, stufe(a, rand[0] - .12, rand[1] - .06) * .75 * g, '#0c0807')
    # Himmel im Auge: oben ein weicher bläulicher Schein, ein Glanzpunkt vorn oben, unten warmer Widerschein vom Boden
    f = mal(f, g * .05 * stufe(v, .05, .55) * stufe(-a, -1.0, -.6), '#8fa3b4'); f = mal(f, g * .16 * np.exp(-((v + .48) / .16)**2 - (u / .45)**2), '#8a6038'); f = mal(f, glanz * stufe(-np.sqrt(((u - punkt[0]) / 1.25)**2 + (v - punkt[1])**2), -.150 * gr, -.060 * gr), '#f3f6f8'); f = mal(f, glanz * .40 * stufe(-np.sqrt((u + .26)**2 + (v + .20)**2), -.085, -.03), '#c9d3da'); return m, f

# ---------- Haarkarten ----------
def haarbild(pfad, spalten, breite=512, hoehe=512, seed=5):
    """Vier Sorten Haar nebeneinander, Wurzel oben. Je Spalte: anzahl, dick (in Bildpunkten), kurz (kürzeste Länge 0..1), wellig, streu (Breite an der Wurzel), spitz (Zusammenlaufen)"""
    r = np.random.default_rng(seed); a = np.zeros((hoehe, breite), F32); h = np.zeros((hoehe, breite), F32); cw = breite / len(spalten); v = np.arange(hoehe) / (hoehe - 1)
    for s, c in enumerate(spalten):
        for i in range(c['anzahl']):
            x0 = (s + .5 + (((i + r.random()) / c['anzahl']) - .5) * c.get('streu', .9)) * cw; lang = c['kurz'] + (.985 - c['kurz']) * r.random(); m = (s + .5) * cw; f = 1 + 2 * r.random(); ph = r.random() * 6.28; hell = .42 + .58 * r.random(); x = x0 + (m - x0) * c.get('spitz', 0) * v**1.4 + c.get('schief', .06) * cw * r.normal() * v**1.3 + np.sin(v * 6.28 * f + ph) * cw * .03 * c.get('wellig', .3) * v; w = c['dick'] * (.75 + .5 * r.random()) * np.clip(1 - (v / lang)**4, 0, 1)**.6
            for dx in range(-int(c['dick']) - 3, int(c['dick']) + 4):
                xi = np.round(x + dx).astype(int); ein = (xi >= int(s * cw) + 2) & (xi < int((s + 1) * cw) - 2) & (v < lang); d = np.abs(xi - x); al = np.clip(w - d + .5, 0, 1); q = ein & (al > 0); yy, xx = np.arange(hoehe)[q], xi[q]; sh = hell * (1 - .35 * (d[q] / np.maximum(w[q], .5))**2) * (c.get('unten', .70) + (c.get('oben', 1.) - c.get('unten', .70)) * v[q]); neu = al[q] > a[yy, xx] * .7; h[yy[neu], xx[neu]] = sh[neu]; a[yy, xx] = np.maximum(a[yy, xx], al[q])
    b = np.repeat(np.where(a > 0, h, h[a > 0].mean())[..., None], 3, 2); T.speichern(pfad, np.concatenate([b, a[..., None]], 2), 90)
def karten(liste, seed=1):
    """liste: [(Wurzel, Richtung, Seite, Breite, Länge, Hang, Spalte, uv2, Knochen (j, w))], alles in glTF-Achsen und Metern der Form"""
    V, N, U, U2, I, J, W = [], [], [], [], [], [], []
    for o, d, s, br, la, hang, sp, u2, (j, w), teile in liste:
        q = np.array(o, float); d = nrm(np.array(d, float)); s = nrm(np.array(s, float)); base = len(V)
        for i in range(teile + 1):
            v = i / teile; n = nrm(np.cross(s, d))
            for e in (-1, 1): V.append(q + s * e * br * .5 * (1 - .25 * v)); N.append(nrm(n + s * e * .35 + np.array([0, .35, 0]))); U.append(((sp + .5 + .48 * e) / 4, .01 + .98 * v)); U2.append(u2); J.append(j); W.append(w)
            q = q + d * la / teile; d = nrm(d + np.array(hang) / teile)
        for i in range(teile): a = base + i * 2; I += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
    V = np.array(V, F32); return dict(p=V, n=np.array(N, F32), uv=np.array(U, F32), uv2=np.array(U2, F32), tri=np.array(I, int), j=np.array(J, np.uint8), w=np.array(W, F32), c=np.tile(np.array([0, .5, .5, .5], F32), (len(V), 1)))

# ---------- Riemen ----------
def riemen(form, pfad, breite, dick, farbe, band, gew, abstand=.006, fein=6, zu=True, naht=True, glaetten=6):
    """Lederriemen, der auf der Haut liegt. pfad in Blender-Achsen; gew(P) -> (j, w)"""
    P = np.array(pfad, float); n = len(P); m = n if zu else n - 1; t = np.linspace(0, m, m * fein, endpoint=not zu); g = lambda k: P[k % n] if zu else P[np.clip(k, 0, n - 1)]; i = np.floor(t).astype(int); f = (t - i)[:, None]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); q = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3); q = form.auf(q, 6, h=.006, weit=.05).astype(float)
    # straff ziehen: kleine Mulden überspannt der Riemen
    for _ in range(glaetten):
        r = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
        if not zu: r[0], r[-1] = q[0], q[-1]
        q = r; dd = form(q); nn, gg = form.normale(q, .006); q = q + nn * np.maximum(-dd, 0)[:, None]
    nn = form.normale(q, .012)[0]; tg = nrm(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if zu else nrm(np.gradient(q, axis=0)); s = nrm(np.cross(tg, nn)); nn = np.cross(s, tg); prof = [(-.5, -.8, .55), (-.5, .7, .7), (-.44, 1, .86), (0, 1.1, 1.), (.44, 1, .86), (.5, .7, .7), (.5, -.8, .55)]; V, N, C, I = [], [], [], []; L = len(q); kp = len(prof)
    for a in range(L):
        for u, h, c in prof: V.append(q[a] + s[a] * u * breite + nn[a] * (abstand + h * dick)); N.append(nrm(nn[a] * (1 if abs(u) < .49 else .2) + s[a] * u * 1.4)); C.append((*[x * c for x in farbe], band))
    for a in range(L if zu else L - 1):
        b = (a + 1) % L
        for k in range(kp - 1): e, f1, g1, h1 = a * kp + k, a * kp + k + 1, b * kp + k, b * kp + k + 1; I += [(e, g1, f1), (f1, g1, h1)]
    return bunt(V, N, C, I, gew)
def hoch_ueber(q, n, netze, weit=.05):
    """Wie weit ragt eines der Netze an der Stelle q in Richtung n nach außen (Meter)? Damit nichts durch grobe Stufen verschwindet"""
    aus = np.zeros(len(q)) - weit
    for m in netze:
        A, B, C_ = [m['p'][m['tri'][:, i]].astype(float) for i in range(3)]; e1, e2 = B - A, C_ - A
        for i in range(len(q)):
            h = np.cross(n[i], e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-12, 1e-12, a); s = q[i] - A; u = (s * h).sum(1) / a; r = np.cross(s, e1); v = (r @ n[i]) / a; d = (e2 * r).sum(1) / a; ok = (u >= -1e-3) & (v >= -1e-3) & (u + v <= 1.001) & (np.abs(d) < weit)
            if ok.any(): aus[i] = max(aus[i], d[ok].max())
    return aus
def seil(q, r, farbe, gew, zu=True, seiten=6, start=0.):
    """Gedrehtes Seil aus drei Litzen: Der Querschnitt hat drei Buckel und dreht sich von Ring zu Ring weiter"""
    q = np.array(q, float); L = len(q); tg = nrm(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if zu else nrm(np.gradient(q, axis=0)); u = np.zeros_like(q); u[0] = nrm(np.cross(tg[0], [.31, .2, 1.])); V, N, C, I = [], [], [], []
    for a in range(1, L): u[a] = nrm(u[a - 1] - tg[a] * (u[a - 1] @ tg[a]))
    rest = 0.
    if zu: e = nrm(u[-1] - tg[0] * (u[-1] @ tg[0])); rest = math.atan2(float(np.cross(u[0], e) @ tg[0]), float(u[0] @ e))   # Rahmen schließt sich wieder
    dreh = round(L * (math.pi / seiten) / (2 * math.pi / 3)) * (2 * math.pi / 3) / L if zu else math.pi / seiten
    for a in range(L):
        v = np.cross(tg[a], u[a])
        for k in range(seiten): w = start + 2 * math.pi * k / seiten + dreh * a - rest * a / L; o = u[a] * math.cos(w) + v * math.sin(w); b = k % 2 == 0; V.append(q[a] + o * r * (1.08 if b else .74)); N.append(o); c = (1.10 if b else .42) * (.88 + .24 * ((a * 7 + k * 3) % 5) / 4); C.append((*[x * c for x in farbe], 0))
    for a in range(L if zu else L - 1):
        b = (a + 1) % L; ver = round((start + dreh * L - rest - start) / (2 * math.pi / seiten)) if zu and b == 0 else 0
        for k in range(seiten): a1, a2, b1, b2 = a * seiten + k, a * seiten + (k + 1) % seiten, b * seiten + (k + ver) % seiten, b * seiten + (k + 1 + ver) % seiten; I += [(a1, b1, a2), (a2, b1, b2)]
    return bunt(V, N, C, I, gew)
def gleich(q, n):
    """Geschlossenen Weg in n gleich lange Stücke teilen"""
    q = np.vstack([q, q[:1]]); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t = np.linspace(0, l[-1], n, endpoint=False); return np.stack([np.interp(t, l, q[:, i]) for i in range(3)], 1)
def bunt(V, N, C, I, gew):
    V, N, I = np.array(V, F32), np.array(N, F32), np.array(I, int); fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); d = (fn * N[I[:, 0]]).sum(1) < 0; I[d] = I[d][:, ::-1]; j, w = gew(V); return dict(p=V, n=N, uv=np.zeros((len(V), 2), F32), tri=I, j=j, w=w, c=np.array(C, F32))
def reif(ort, achse, r, d, farbe, gew, n=16, m=6):
    """Metallring. achse: Richtung durch das Loch (Blender-Achsen)"""
    a = nrm(np.array(achse, float)); u = nrm(np.cross(a, [.3, .1, 1])); v = np.cross(a, u); V, N, C, I = [], [], [], []
    for i in range(n):
        t = 2 * math.pi * i / n; e = u * math.cos(t) + v * math.sin(t)
        for k in range(m): w = 2 * math.pi * k / m; q = e * math.cos(w) + a * math.sin(w); V.append(np.array(ort) + e * r + q * d); N.append(q); C.append((*[x * (.7 + .5 * max(0, q[2])) for x in farbe], 0))
    for i in range(n):
        for k in range(m): a1, b1, c1, d1 = i * m + k, i * m + (k + 1) % m, (i + 1) % n * m + k, (i + 1) % n * m + (k + 1) % m; I += [(a1, c1, b1), (b1, c1, d1)]
    return bunt(V, N, C, I, gew)
def fest(knochen, *b):
    nr = [k[0] for k in knochen]; ix = [nr.index(x) for x, _ in b]; g = [x for _, x in b]
    def f(P): j = np.zeros((len(P), 4), np.uint8); w = np.zeros((len(P), 4), F32); j[:, :len(ix)] = ix; w[:, :len(ix)] = g; return j, w
    return f

def raus(pfad, N, knochen, mass):
    """Alles in glTF-Achsen und Endgröße schreiben"""
    out = {}
    for k, m in N.items():
        g = k == 'locken'; out[k] = dict(p=(m['p'] if g else G(m['p'])) * mass, n=m['n'] if g else G(m['n']), uv=m['uv'], tri=m['tri'], j=m['j'], w=m['w'], c=m['c'])
        if 'uv2' in m: out[k]['uv2'] = m['uv2']
    T.glb(pfad, out, [(n, e, (float(p[0]) * mass, float(p[2]) * mass, float(p[1]) * mass)) for n, e, p in knochen])   # Knochen in (x, f, z)
