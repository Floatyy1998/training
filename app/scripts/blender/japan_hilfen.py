# Gemeinsames für die Bausätze japan.py und machiya.py: Schilderbogen, Aufdruck, Backen als EIN Netz, breitere Ränder im Atlas, neutrales Fernbild, Prüfreihe.
# Vor dem Anlegen des Bausatzes einbinden: der Import ersetzt rampe.bpy durch eine dünne Hülle (rampe.py selbst bleibt unverändert).
import bpy, math, os, random, shutil, sys
import numpy as np
import rampe
from rampe import lade, schreibe, halb, maske_halb, von_srgb, nach_srgb

_gepackt = []
RAND = 8        # Abstand der Inseln im Atlas in Punkten: darunter laufen beim Verkleinern Nachbarfarben als rote und blaue Linien herein
SCHRITT = 20.   # so weit setzt rampe.Bau._insel die Abwicklungen eines Teils auseinander
TIEFER = 1.2    # das Fernbild reicht so viel weiter hinter die Wand (Treppenschacht 1,9 m)


class _Durch:
    def __init__(s, echt): s._e = echt
    def __getattr__(s, n): return getattr(s._e, n)
class _UV(_Durch):
    def pack_islands(s, **kw):
        if not _gepackt:       # rampe versucht es bei groben Atlanten ein zweites Mal mit mehr Rand: hier stimmt der Rand schon
            _packe_atlas(round(3 / kw['margin']))
            _gepackt.append(1)
        return {'FINISHED'}
class _Obj(_Durch):
    def bake(s, **kw):
        if kw.get('use_selected_to_active') and kw.get('max_ray_distance'):
            kw['max_ray_distance'] += TIEFER
        return _backe_vereint(s._e.bake, kw)
class _Ops(_Durch):
    def __getattr__(s, n): return _UV(s._e.uv) if n == 'uv' else _Obj(s._e.object) if n == 'object' else getattr(s._e, n)
class _Bpy(_Durch):
    def __getattr__(s, n): return _Ops(s._e.ops) if n == 'ops' else getattr(s._e, n)
rampe.bpy = _Bpy(bpy)
_wand0 = rampe.Bausatz._wand
def _wand(self, b, versatz, lo, hi):
    """Boden beim Backen unter den tiefsten Punkt des Teils legen: rampe.py setzt ihn auf Höhe 0, Stufen und Podeste darunter lagen damit im Boden vergraben und wurden schwarz"""
    ob, t = _wand0(self, b, versatz, lo, hi), min(lo[1], 0)
    if ob and b.meta.get('boden') and t < -.005:
        for v in list(ob.data.vertices)[-4:]:       # die Bodenfläche entsteht zuletzt
            v.co.z = t
    return ob
rampe.Bausatz._wand = _wand


# ---------- Packen ----------
# Ein Bausatz hat hunderte schmaler Leisten. Mit 8 Punkten Abstand ringsum bestünde der Atlas zu neun Zehnteln aus Zwischenraum. Darum liegt alles aus demselben
# Material eng in einem Block (dort darf beim Verkleinern ruhig Nachbarfarbe hereinlaufen, es ist dieselbe), und nur die Blöcke und Aufdrucke halten Abstand.
def _horizont(teile, breite, hoechst=1e9):
    """Rechtecke [(Nr, [(b, h, Wahl), …])] von unten links auf die Horizontlinie setzen; gibt {Nr: (x, y, Wahl)} und die Höhe zurück oder None"""
    linie, wo, oben = [(0, 0, breite)], {}, 0
    for nr, wahl in teile:
        best = None
        for b, h, w in wahl:
            for i, (x, _, _) in enumerate(linie):
                if x + b > breite:
                    break
                y, rest, j, frei = 0, b, i, 0
                while rest > 0:
                    y = max(y, linie[j][1])
                    rest -= linie[j][2]
                    j += 1
                rest, j = b, i
                while rest > 0:
                    frei += (y - linie[j][1]) * min(rest, linie[j][2])
                    rest -= linie[j][2]
                    j += 1
                wert = (y + h) * b + frei * 3 + (y + h) * 40
                if y + h <= hoechst and (best is None or wert < best[0]):
                    best = (wert, x, y, b, h, w)
        if best is None:
            return None
        _, x, y, b, h, w = best
        wo[nr], oben, neu = (x, y, w), max(oben, y + h), []
        for lx, ly, lb in linie:
            if lx < x:
                neu.append((lx, ly, min(lb, x - lx)))
            if lx <= x < lx + lb:
                neu.append((x, y + h, b))
            if lx + lb > x + b:
                m = max(lx, x + b)
                neu.append((m, ly, lx + lb - m))
        linie = []
        for e in neu:
            if linie and linie[-1][1] == e[1]:
                linie[-1] = (linie[-1][0], e[1], linie[-1][2] + e[2])
            else:
                linie.append(e)
    return wo, oben


def packe(inseln, N, eng=2, rand=RAND):
    """inseln: [(Breite, Höhe, Material oder None)] in Metern. Gibt Punkte je Meter und je Insel (x, y, gedreht) in Punkten zurück"""
    bloecke = {}
    for i, (_, _, m) in enumerate(inseln):
        bloecke.setdefault(m if m is not None else ('einzeln', i), []).append(i)

    def lege(k):
        mass = lambda i, d: (math.ceil(inseln[i][d] * k), math.ceil(inseln[i][1 - d] * k), d == 1)
        teile, innen = [], {}
        for m, l in bloecke.items():
            wahl, innen[m] = [], []
            l = sorted(l, key=lambda i: (-max(inseln[i][:2]), -min(inseln[i][:2])))
            if len(l) == 1:
                wege = [([(l[0], [mass(l[0], d)])], mass(l[0], d)[0]) for d in (0, 1)]
            else:
                fl, lang = sum(inseln[i][0] * inseln[i][1] for i in l) * k * k * 1.12, max(max(inseln[i][:2]) for i in l) * k + eng + 1
                breiten = sorted({min(N - rand, round(max(lang, b))) for b in (lang, lang * 1.5, *(math.sqrt(fl) * f for f in (.6, .8, 1, 1.25, 1.6, 2.2, 3)))})
                wege = [([(i, [(b + eng, h + eng, g) for b, h, g in ((mass(i, 0), mass(i, 1)) if q == 2 else (mass(i, 0 if inseln[i][0] >= inseln[i][1] else 1),))]) for i in l], w) for w in breiten for q in (1, 2)]
            for t, w in wege:
                e = _horizont(t, w)
                if e and w + rand <= N and e[1] + rand <= N:
                    innen[m].append((e[0], w, e[1]))
                    n = len(innen[m]) - 1
                    wahl.append((w + rand, math.ceil(e[1]) + rand, (n, False)))
                    if len(l) > 1:
                        wahl.append((math.ceil(e[1]) + rand, w + rand, (n, True)))
            if not wahl:
                return None
            teile.append((m, wahl))
        teile.sort(key=lambda t: -min(b * h for b, h, _ in t[1]))
        e = _horizont(teile, N, N)
        if not e:
            return None
        lage = {}
        for m, (x, y, (n, quer)) in e[0].items():
            for i, (a, b, g) in innen[m][n][0].items():
                h = math.ceil(inseln[i][0 if g else 1] * k)   # Höhe im Block
                w = math.ceil(inseln[i][1 if g else 0] * k)
                lage[i] = (x + rand / 2 + (b if quer else a), y + rand / 2 + (a if quer else b), g != quer)
        return lage

    fl = sum(b * h for b, h, _ in inseln)
    lo, hi, gut = 0, math.sqrt(N * N / fl), None
    for _ in range(11):
        k = (lo + hi) / 2 if lo else hi * .7
        l = lege(k)
        if l:
            lo, gut = k, (k, l)
        else:
            hi = k
    return gut


def _packe_atlas(N):
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    obs = [o for o in bpy.context.objects_in_mode_unique_data if o.type == 'MESH']
    bpy.ops.object.mode_set(mode='OBJECT')
    felder, uvs = {}, []
    for o in obs:
        me = o.data
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2)
        uvs.append(uv)
        for insel in mesh_linked_uv_islands(me):
            ls = np.concatenate([np.arange(me.polygons[p].loop_start, me.polygons[p].loop_start + me.polygons[p].loop_total) for p in insel])
            q = uv[ls]
            mi, ma = q.min(0), q.max(0)
            c = (mi + ma) / 2
            # gleiche Inseln liegen nach ordne() auf demselben Rasterplatz
            felder.setdefault((math.floor((c[0] - 14) / 12), math.floor((c[1] - 14) / 12)), []).append((len(uvs) - 1, ls, mi, ma, {me.materials[me.polygons[p].material_index].name for p in insel}))
    inseln, l = [], list(felder.values())
    for f in l:
        mats = set().union(*(e[4] for e in f))
        mi, ma = np.min([e[2] for e in f], 0), np.max([e[3] for e in f], 0)
        inseln.append((float(ma[0] - mi[0]), float(ma[1] - mi[1]), next(iter(mats)) if len(mats) == 1 and not next(iter(mats)).startswith('druck') else None))
    k, lage = packe(inseln, N)
    for i, f in enumerate(l):
        x, y, g = lage[i]
        mi = np.min([e[2] for e in f], 0)
        for oi, ls, _, _, _ in f:
            q = (uvs[oi][ls] - mi) * k
            if g:   # um 90 Grad gedreht (nicht gespiegelt)
                q = np.stack([inseln[i][1] * k - q[:, 1], q[:, 0]], 1)
            uvs[oi][ls] = (q + (x, y)) / N
    for o, uv in zip(obs, uvs):
        o.data.uv_layers.active.data.foreach_set('uv', uv.ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    print('Gepackt: %d Inseln, %.0f Punkte je Meter, wirklich belegt %.0f %%' % (len(inseln), k, 100 * sum(b * h for b, h, _ in inseln) * k * k / N / N))


# Blender backt jedes gewählte Teil einzeln und baut dafür jedes Mal die ganze Szene neu auf. Darum backen diese Bausätze Abzüge aller Teile als EIN Netz.
# Das Ergebnis ist dasselbe; nur die Ortsangabe der Materialien (Objektkoordinaten) muss mitwandern: sie liegt als Eigenschaft 'ort' an den Punkten.
def _trenne(me):
    """Je Punkt und Lichtrichtung ein eigener Punkt. Cycles kennt je Punkt nur eine Richtung; rampe trennt nur an scharfen Kanten. Zwei Flächen, die sich bloß einen Eckpunkt teilen
    (Plattensockel und sein Abschluss, Pfosten, Treppenhaus), blieben verbunden: auf der ebenen Fläche lag dann ein Verlauf, der sich je Stück wiederholte"""
    n, m = len(me.loops), len(me.vertices)
    if not n:
        return 0
    vi, no, co = np.empty(n, np.int32), np.empty(n * 3, np.float32), np.empty(m * 3, np.float32)
    me.loops.foreach_get('vertex_index', vi)
    me.corner_normals.foreach_get('vector', no)
    me.vertices.foreach_get('co', co)
    key = np.column_stack((vi, np.rint(no.reshape(-1, 3) * 100).astype(np.int32)))
    u, inv = np.unique(key, axis=0, return_inverse=True)      # nach dem Punkt sortiert: die erste Richtung behält ihn, jede weitere bekommt einen neuen
    neu = np.r_[False, u[1:, 0] == u[:-1, 0]]
    ziel = np.where(neu, m + np.cumsum(neu) - 1, u[:, 0]).astype(np.int32)
    k = int(neu.sum())
    if k:
        me.vertices.add(k)
        me.vertices.foreach_set('co', np.r_[co, co.reshape(-1, 3)[u[neu, 0]].ravel()])
        me.loops.foreach_set('vertex_index', ziel[inv.ravel()])
        for a in ('sharp_edge', 'sharp_face'):
            if a in me.attributes:
                me.attributes.remove(me.attributes[a])
        me.update(calc_edges=True)
    return k


def _eine_lage(netze):
    """Flächen, die mehrere Stücke gemeinsam haben (kopie), liegen auf denselben Bildpunkten. Beim Backen gewann das letzte Stück: unter dem Bettzeug von og_f_futon war das Geländer
    schwarz, und mit ihm das Geländer aller anderen Fenster. Hier malt nur das nackteste Stück (die wenigsten Flächen); die anderen werfen weiter Schatten, ihre Abwicklung liegt für diesen Durchgang außerhalb"""
    alle, maler, n = [], {}, 0
    for nr, me in enumerate(netze):
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get('uv', uv)
        rund = np.rint(uv.reshape(-1, 2) * 8192).astype(np.int64)
        fl = []
        for p in me.polygons:
            i = list(range(p.loop_start, p.loop_start + p.loop_total))
            k = tuple(sorted((int(rund[q, 0]), int(rund[q, 1])) for q in i))
            fl.append((k, i))
            maler[k] = min(maler.get(k, (1e9, 0)), (len(me.polygons), nr))
        alle.append((me, uv.reshape(-1, 2), fl))
    for nr, (me, uv, fl) in enumerate(alle):
        weg = [q for k, i in fl if maler[k][1] != nr for q in i]
        if weg:
            uv[weg] += 3
            me.uv_layers.active.data.foreach_set('uv', uv.ravel())
            n += len(weg)
    return n


def _backe_vereint(bake, kw):
    ctx = bpy.context
    aktiv, wahl, s2a = ctx.view_layer.objects.active, list(ctx.selected_objects), bool(kw.get('use_selected_to_active'))
    quellen = [o for o in wahl if not (s2a and o == aktiv)]
    if len(quellen) < 2:
        return bake(**kw)
    kopien = []
    for o in quellen:
        c = o.copy()
        c.data = o.data.copy()
        c.modifiers.clear()
        _trenne(c.data)
        ctx.scene.collection.objects.link(c)
        at = c.data.attributes.new('ort', 'FLOAT_VECTOR', 'POINT')
        co = np.empty(len(c.data.vertices) * 3, np.float32)
        c.data.vertices.foreach_get('co', co)
        at.data.foreach_set('vector', co)
        kopien.append(c)
    if not s2a:
        _eine_lage([c.data for c in sorted(kopien, key=lambda c: c.location.x)])
    reste = [c.data for c in kopien[1:]]
    for o in wahl:
        o.select_set(False)
    for c in kopien:
        c.select_set(True)
    ctx.view_layer.objects.active = kopien[0]
    bpy.ops.object.join()
    eins = kopien[0]
    for d in reste:
        if d.users == 0:
            bpy.data.meshes.remove(d)
    for o in quellen:
        o.hide_render = True
    um = []   # alle Materialien lesen den Ort für diesen einen Durchgang aus der Eigenschaft statt vom Objekt
    for m in bpy.data.materials:
        t = m.node_tree if m.use_nodes else None
        for n in list(t.nodes) if t else []:
            if n.bl_idname != 'ShaderNodeTexCoord' or not n.outputs['Object'].links:
                continue
            ziele, war = [l.to_socket for l in n.outputs['Object'].links], t.nodes.active
            an = t.nodes.new('ShaderNodeAttribute')
            an.attribute_type, an.attribute_name = 'GEOMETRY', 'ort'
            for z in ziele:
                t.links.new(an.outputs['Vector'], z)
            t.nodes.active = war
            um.append((t, n, an, ziele))
    if s2a:
        aktiv.select_set(True)
        ctx.view_layer.objects.active = aktiv
    else:
        ctx.view_layer.objects.active = eins
    try:
        return bake(**kw)
    finally:
        for t, n, an, ziele in um:
            war = t.nodes.active
            for z in ziele:
                t.links.new(n.outputs['Object'], z)
            t.nodes.remove(an)
            t.nodes.active = war
        d = eins.data
        bpy.data.objects.remove(eins)
        bpy.data.meshes.remove(d)
        for o in quellen:
            o.hide_render = False
        for o in wahl:
            o.select_set(True)
        ctx.view_layer.objects.active = aktiv


# ---------- Abwicklung ----------
def eben(p, o):
    """Ebene Abwicklung eines Vielecks in Metern, erste Kante waagrecht, ab Stelle o"""
    p = [np.array(q, float) for q in p]
    n = np.zeros(3)
    for i in range(len(p)):
        n += np.cross(p[i], p[(i + 1) % len(p)])
    n /= np.linalg.norm(n) or 1
    u = p[1] - p[0]
    u /= np.linalg.norm(u) or 1
    v = np.cross(n, u)
    return [(o + float((q - p[0]) @ u), float((q - p[0]) @ v)) for q in p]


def platz(b, key):
    """Platz im Atlas unter einem Namen: dieselbe Stelle für alle Teile, die ihn benutzen (gleiche Form und Farbe vorausgesetzt)"""
    d = b.__dict__.setdefault('_fest', {})
    if key not in d:
        d[key] = b._insel()
    return d[key]


def ordne(K, schmal=.22):
    """Gibt allen Flächen ohne eigene Abwicklung eine ebene und legt die Inseln auf ein Raster von 12 m. Schmale Inseln gleicher Form und Farbe (Stäbe, Rahmen, Leisten,
    Halter) bekommen im ganzen Bausatz denselben Platz, große und bedruckte nur, wenn sie in ihrem Teil auch an derselben Stelle sitzen und dort dieselbe Umgebung haben:
    der gebackene Schatten eines Schilds, Gitters oder einer Jalousie säße sonst auch in den Teilen ohne sie"""
    namen = {m['i']: n for n, m in K.mats.items()}
    erste, inseln = True, {}
    for t, b in enumerate(K.teile):
        fest = {round(o / SCHRITT): k for k, o in b.__dict__.get('_fest', {}).items()}
        for i, (idx, mi, uv) in enumerate(b.f):
            if uv is None:
                if erste:
                    erste = False   # eine Fläche bleibt für die automatische Abwicklung von rampe.py
                    continue
                uv = eben([b.v[j] for j in idx], b._insel())
            n = math.floor((sum(q[0] for q in uv) / len(uv) + SCHRITT / 2) / SCHRITT)
            inseln.setdefault(('fest', fest[n]) if n in fest else (t, n), []).append((b, i, idx, mi, [(u - n * SCHRITT, v) for u, v in uv]))
    kaesten = {}
    for t, b in enumerate(K.teile):
        v = np.array(b.v, float)
        kaesten[id(b)] = (np.array([v[list(idx)].min(0) for idx, _, _ in b.f]), np.array([v[list(idx)].max(0) for idx, _, _ in b.f]), v)

    def umgebung(l, nah=.22):
        """Was steht so dicht an dieser Insel, dass es in ihr gebackenes Bild hineinwirkt?"""
        b, eigen = l[0][0], {e[1] for e in l}
        u, o, v = kaesten[id(b)]
        i = sorted(eigen)
        lo, hi = u[i].min(0) - nah, o[i].max(0) + nah
        return tuple(sorted((b.f[j][1], tuple(sorted(tuple(np.round(v[q], 2) + 0.) for q in b.f[j][0]))) for j in np.nonzero(((o > lo) & (u < hi)).all(1))[0] if j not in eigen))
    platz, gleich, geteilt = 0, {}, 0
    for n, l in inseln.items():
        us, vs = [u for e in l for u, _ in e[4]], [v for e in l for _, v in e[4]]
        k = None
        if min(max(us) - min(us), max(vs) - min(vs)) < schmal and not any(namen[e[3]].startswith('druck') for e in l):
            k = tuple(sorted((e[3], tuple((round(u - us[0], 3), round(v - vs[0], 3)) for u, v in e[4])) for e in l))
        else:
            k = (tuple(sorted((e[3], tuple(tuple(round(float(c), 3) for c in e[0].v[j]) for j in e[2])) for e in l)), umgebung(l) if len({id(e[0]) for e in l}) == 1 else ())
        if k in gleich:
            nr, u0, v0 = gleich[k]   # die Abwicklung beginnt bei gleichen Inseln an derselben Ecke
            du, dv, geteilt = u0 - us[0], v0 - vs[0], geteilt + 1
        else:
            nr, platz = platz, platz + 1
            du = dv = 0.
            if k:
                gleich[k] = (nr, us[0], vs[0])
        for b, i, idx, mi, uv in l:
            b.f[i] = (idx, mi, [(u + du + 20 + (nr % 60) * 12, v + dv + 20 + (nr // 60) * 12) for u, v in uv])
    print('Inseln: %d, davon %d auf schon belegtem Platz' % (len(inseln), geteilt))


def bilanz(K, n=26):
    """Wer braucht wie viel Platz im Atlas? Jede Fläche zählt nur bei ihrem ersten Auftreten. RAMPE_BILANZ=1 hört danach auf."""
    namen, da, je_teil, je_mat = {m['i']: (n, m.get('dichte', 1.)) for n, m in K.mats.items()}, set(), {}, {}
    for b in K.teile:
        for idx, mi, uv in b.f:
            if uv is None:
                continue
            k = tuple(sorted((round(u, 3), round(v, 3)) for u, v in uv))
            if k in da:
                continue
            da.add(k)
            a = abs(sum(uv[i][0] * uv[(i + 1) % len(uv)][1] - uv[(i + 1) % len(uv)][0] * uv[i][1] for i in range(len(uv)))) / 2 * namen[mi][1] ** 2
            je_teil[b.name] = je_teil.get(b.name, 0) + a
            m = 'druck' if namen[mi][0].startswith('druck') else namen[mi][0]
            je_mat[m] = je_mat.get(m, 0) + a
    g = sum(je_teil.values())
    print('BILANZ %.1f m2 (mit Dichte gewichtet, Geteiltes einmal), bei 58 %% Füllung etwa %.0f Punkte je Meter' % (g, math.sqrt(.58 * 2048 * 2048 / g)))
    for t, d in (('Teile', je_teil), ('Materialien', je_mat)):
        print('BILANZ', t, ' '.join('%s %.1f' % e for e in sorted(d.items(), key=lambda e: -e[1])[:n]))
    if os.environ.get('RAMPE_BILANZ'):
        sys.stdout.flush()
        os._exit(0)


def kopie(b, name, **meta):
    """Zweites Teil mit derselben Grundform; was schon gebaut ist, teilt sich den Platz im Atlas, danach kommt Eigenes dazu"""
    for i, (idx, mi, uv) in enumerate(b.f):
        if uv is None:
            b.f[i] = (idx, mi, eben([b.v[j] for j in idx], b._insel()))
    n = b.kit.teil(name, b.rolle, **{**b.meta, **meta})
    n.v, n.f, n._platz = list(b.v), list(b.f), getattr(b, '_platz', 0)
    n._fest = dict(b.__dict__.get('_fest', {}))
    return n


def fern_hell(K, grund=.78, akzent=None, tief=1., nah=False):
    """Das Fernbild wird bei Tageslicht ohne eigene Schatten gezeigt. rampe backt dort denselben Schatten ein wie im Nahbild: tiefe Teile (Gitter, Balkone, Flure)
    würden zu schwarzen Kacheln. Hier wird die Verdunkelung auf ein neutrales Maß zurückgenommen.
    tief: über 1 fallen beschattete Stellen steiler ab (Papier und Glas hinter Gittern).
    akzent: Liste der Akzentfarben. Ihr Mittel wird dann fest eingemalt und die Farbmaske dort auf 0 gesetzt: zwischen 0 (fest) und 1 (Akzent) liegt sonst 0,5 = Wandfarbe,
    und jeder Gitterstab bekäme aus der Ferne einen gelben Saum.
    nah: nur einmalen, wo in zwei Punkten Umkreis wirklich Akzent liegt (Maske über .56). Schmale Streifen in Wandfarbe (Wandscheiben zwischen Balkonen) bleiben dann Wand"""
    pc, pf = os.path.join(K.aus, K.name + '_fc.webp'), os.path.join(K.aus, K.name + '_form.webp')
    for p in (pc, pf):                                       # Rohbilder aufheben (_roh… wird nicht eingebaut): so lässt sich das Fernbild ohne neues Backen nachstellen
        shutil.copyfile(p, os.path.join(K.aus, '_roh_' + os.path.basename(p)))
    c, form = lade(pc), lade(pf, None, True)
    ao = form[:, :, 0]
    l = von_srgb(c[:, :, :3]) / (.45 + .55 * ao)[:, :, None] * (grund + (1 - grund) * ao ** tief)[:, :, None]
    if akzent:
        b = form[:, :, 2]
        um = lambda q, r, wie: wie([np.roll(np.roll(q, i, 0), j, 1) for i in range(-r, r + 1) for j in range(-r, r + 1)], 0)
        # Echte Wand (Maske 0,5) füllt mindestens 5 x 5 Punkte. Gitterstäbe vor Papier und Glas sind hier nur ein bis zwei Punkte breit, ihre Maske liegt gemischt zwischen 0 und 1: anteilig Holz, nicht Wand
        wand = um(um((abs(b - .5) <= .07).astype(np.float32), 2, np.min), 3, np.max) > .5
        holz = (b > .62) | ((b > .05) & ~wand)
        m = np.where(holz, np.where((b > .62) & wand, np.clip((b - .5) * 2, 0, 1), np.clip(b * 1.08, 0, 1)), 0)
        if nah:                                              # Tokio: Rahmen, Geländer und Fluchttreppen sind ein bis zwei Punkte breit und kippten einzeln zwischen Schwarz und Hell, schräg gesehen wie Risse in der Wand
            holz = um((b > .56).astype(np.float32), 2, np.max) > .5
            m = np.where(holz, np.where(wand, np.clip((b - .5) * 2, 0, 1), b), 0)
        ton = np.mean([lin(h) for h in akzent], 0)
        l = l * (1 - m[:, :, None] + m[:, :, None] * ton[None, None, :])
        form = form.copy()
        form[:, :, 2] = np.where(holz, np.where(wand, np.minimum(b, .5), 0), b) if nah else np.where(holz | ~wand, 0, np.minimum(b, .5))
        schreibe(pf, form[:, :, :3], 90)
        schreibe(os.path.join(K.aus, K.name + '_form_k.webp'), maske_halb(form[:, :, :3]), 100)
    c = np.concatenate([nach_srgb(np.clip(l, 0, 1)), c[:, :, 3:4] if c.shape[2] > 3 else np.ones((*ao.shape, 1), np.float32)], 2)
    schreibe(pc, c, 90)
    schreibe(os.path.join(K.aus, K.name + '_fc_k.webp'), halb(c), 88)


def lin(h):
    """Farbe '#rrggbb' in lineare Werte"""
    return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))


# ====================================================================================================
# Schilderbogen: alles Gedruckte (Ladenschilder, Noren, Automaten, Zähler) wird einmal als Bild gemalt und später als Aufdruck
# auf einzelne Flächen der Teile gelegt. Maße in Metern.
# ====================================================================================================
class Bogen:
    def __init__(self, pfad, schriften, seite=5., px=4096):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.pfad, self.S, self.px, self.sc = pfad, seite, px, bpy.context.scene
        self.f, self.m, self.boden, self.y, self.z, self.o = {}, {}, [], 0., 0., (0., 0.)
        self.schrift = {k: bpy.data.fonts.load(p) for k, p in schriften.items()}

    def mat(self, farbe):
        if farbe not in self.m:
            m = bpy.data.materials.new('f')
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            e, o = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial')
            e.inputs[0].default_value = (*lin(farbe), 1)
            nt.links.new(e.outputs[0], o.inputs[0])
            self.m[farbe] = m
        return self.m[farbe]

    def feld(self, name, w, h, grund=None):
        """Neues Feld auf dem Bogen; danach malen alle Aufrufe in dessen Maßen (Ursprung links unten)"""
        r = .06
        # Regalböden: auf den knappsten offenen Boden, auf dem das Feld noch Platz hat; ein neuer Boden nur, wenn sonst mehr als die Hälfte leer bliebe
        passt = sorted((z for z in self.boden if z[1] >= h + r - 1e-6 and z[2] + w + r <= self.S), key=lambda z: z[1])
        oben = self.y + h + r <= self.S
        if not passt or (oben and passt[0][1] > (h + r) * 2):
            assert oben, 'Schilderbogen ist voll'
            passt = [[self.y, h + r, 0.]]
            self.boden.append(passt[0])
            self.y += h + r
        z = passt[0]
        self.o = (z[2] + r / 2, z[0] + r / 2)
        self.f[name] = (self.o[0], self.o[1], w, h)
        z[2] += w + r
        if grund:
            self.recht(-.028, -.028, w + .056, h + .056, grund)

    def _netz(self, pkt, fl, farbe):
        self.z += .0005
        me = bpy.data.meshes.new('b')
        me.from_pydata([(self.o[0] + x, self.o[1] + y, self.z) for x, y in pkt], [], fl)
        me.materials.append(self.mat(farbe))
        self.sc.collection.objects.link(bpy.data.objects.new('b', me))

    def recht(self, x, y, w, h, farbe):
        self._netz([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], [(0, 1, 2, 3)], farbe)

    def vieleck(self, p, farbe):
        self._netz(p, [tuple(range(len(p)))], farbe)

    def kreis(self, cx, cy, r, farbe, innen=0., n=40):
        p = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        if not innen:
            return self._netz(p, [tuple(range(n))], farbe)
        p += [(cx + innen * math.cos(2 * math.pi * i / n), cy + innen * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self._netz(p, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], farbe)

    def tomoe(self, cx, cy, r, farbe, n=14):
        """Mitsudomoe: drei Tropfen, die sich im Kreis jagen (Zeichen auf Traufziegeln und Festlaternen)"""
        for q in range(3):
            a0 = q * 2 * math.pi / 3
            self.kreis(cx + .42 * r * math.cos(a0), cy + .42 * r * math.sin(a0), .30 * r, farbe, n=24)
            au, inn = [], []
            for i in range(n + 1):
                t = i / n
                w = a0 - .15 + t * 2.35
                ra, dick = r * (.50 + .42 * t ** .8), r * .44 * (1 - t) ** .9
                au.append((cx + (ra + dick * .5) * math.cos(w), cy + (ra + dick * .5) * math.sin(w)))
                inn.append((cx + (ra - dick * .5) * math.cos(w), cy + (ra - dick * .5) * math.sin(w)))
            self._netz(au + inn, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], farbe)

    def text(self, s, cx, cy, h, farbe, schrift='maru', fett=0., breite=None, senkrecht=False, zeile=1.):
        c = bpy.data.curves.new('t', 'FONT')
        c.body = '\n'.join(s) if senkrecht else s
        c.font, c.size, c.align_x, c.align_y, c.space_line = self.schrift[schrift], h, 'CENTER', 'CENTER', zeile
        c.materials.append(self.mat(farbe))
        self.z += .0005
        o = bpy.data.objects.new('t', c)
        o.location = (self.o[0] + cx, self.o[1] + cy, self.z)
        self.sc.collection.objects.link(o)
        if breite:
            bpy.context.view_layer.update()
            if o.dimensions.x > breite:
                o.scale.x = breite / o.dimensions.x
        if fett:      # fett: dieselbe Schrift achtmal leicht versetzt (der Versatz der Kurve selbst reißt Löcher in manche Zeichen)
            for i in range(8):
                k = bpy.data.objects.new('t', c)
                k.location, k.scale = (o.location.x + math.cos(i * math.pi / 4) * fett * h * 1.15, o.location.y + math.sin(i * math.pi / 4) * fett * h * 1.15, self.z), o.scale
                self.sc.collection.objects.link(k)
        return o

    def render(self):
        sc = self.sc
        sc.render.engine = 'CYCLES'
        p = bpy.context.preferences.addons['cycles'].preferences
        for typ in () if os.environ.get('JAPAN_CPU') else ('OPTIX', 'CUDA'):
            try:
                p.compute_device_type = typ
                p.get_devices()
                if any(d.type == typ for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == typ
                    sc.cycles.device = 'GPU'
                    break
            except Exception:
                pass
        cam = bpy.data.objects.new('k', bpy.data.cameras.new('k'))
        cam.data.type, cam.data.ortho_scale, cam.location = 'ORTHO', self.S, (self.S / 2, self.S / 2, 20)
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.world = bpy.data.worlds.new('w')
        sc.world.use_nodes = True
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.3, .3, .3, 1)
        sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 8, False, 0
        sc.render.resolution_x = sc.render.resolution_y = self.px
        sc.view_settings.view_transform = 'Standard'
        sc.render.image_settings.file_format = 'PNG'
        sc.render.filepath = self.pfad
        bpy.ops.render.render(write_still=True)
        return self.f, self.S


class Druck:
    """Legt Felder des Schilderbogens als Material auf Rechtecke eines Teils"""
    def __init__(self, K, pfad, felder, seite):
        self.K, self.pfad, self.f, self.S, self.m = K, pfad, felder, seite, {}

    def farbe(self, k, feld, u, v):
        """Farbe des Felds; u, v = Stelle darin von 0 bis 1 (Knoten)"""
        fx, fy, fw, fh = self.f[feld]
        t = k.n('ShaderNodeTexImage', extension='EXTEND', interpolation='Cubic')
        t.image = bpy.data.images.load(self.pfad, check_existing=True)
        k.setze(t.inputs[0], k.vek(k.spanne(u, 0, 1, fx / self.S, (fx + fw) / self.S), k.spanne(v, 0, 1, fy / self.S, (fy + fh) / self.S), 0.))
        return t.outputs[0]

    def __call__(self, feld, achse, u0, u1, v0, v1, rau=.42, schmutz=.4, dichte=1.1, tex=None, breite=1., streifen=.2, falten=0.):
        """achse 'x': die Fläche liegt in der Wandebene, 'z': quer zur Wand. u0, u1 = linker und rechter Rand entlang der Achse (vertauscht = gespiegelt), v0, v1 = unten und oben.
        tex: Foto, dessen Maserung oder Gewebe durch die Farbe scheint; falten: Stoff hängt in senkrechten Falten"""
        key = (feld, achse, round(u0, 3), round(u1, 3), round(v0, 3), round(v1, 3), dichte, tex)
        if key in self.m:
            return self.m[key]
        K, name = self.K, 'druck%d' % len(self.m)
        k = K._neu(name, None, dichte)
        c = self.farbe(k, feld, k.spanne(k.x if achse == 'x' else k.z, u0, u1, 0, 1), k.spanne(k.y, v0, v1, 0, 1))
        if tex:
            m = K._mittel(tex)
            c = k.mix(1., c, k.farbmal(k.bild(K._tex(tex, 'color'), breite), tuple(float(1 / max(x, .02)) for x in m)), 'MULTIPLY')
        if falten:
            f = k.spanne(k.rauschen(3.5, 2, sx=1, sy=.08, versatz=51.), .3, .7, 1 - falten, 1 + falten * .25)
            c = k.farbmal(c, k.vek(f, f, f))
        c, r, nrm = K._altern(k, c, rau, schmutz, .04, streifen, 0, (.10, .085, .07), .002, 0, None)
        k.fertig(c, r, nrm)
        self.m[key] = name
        return name


# ====================================================================================================
# Laub: geschnittene Sträucher und Hecken als geschlossene Körper mit einem Laubbild aus einzelnen Blattfotos.
# Teile sind undurchsichtig: lose Blattkarten standen als dunkle eckige Rauten ab (Abnahme 28.12.)
# ====================================================================================================
def laubkachel(K, ziel, n=1024, breite=.5, blatt=.042, lagen=7., saat=3, ton=(.070, .135, .034), saetze=(('LeafSet003', 2, 2), ('LeafSet022', 3, 2))):
    """Kachelbares Bild dichten Laubs: Blätter aus den Fotos ausgeschnitten und in Lagen übereinander gestreut, die unteren dunkler und im Schatten der oberen.
    Gibt (Farbbild, Höhenbild) zurück. ton: mittlere Farbe der obersten Blätter (linear), breite: Kantenlänge der Kachel in Metern, blatt: Blattlänge in Metern"""
    rnd, blaetter = np.random.default_rng(saat), []
    for tex, sp, ze in saetze:
        pc, po = K._tex(tex, 'color'), K._tex(tex, 'opacity')
        if not pc or not po:
            continue
        c, o = lade(pc)[:, :, :3], lade(po, daten=True)[:, :, 0]
        st = max(1, c.shape[0] // 768)
        c, o = von_srgb(c[::st, ::st]), o[::st, ::st]
        h, w = o.shape
        for i in range(sp):
            for j in range(ze):
                ya, xa = j * h // ze, i * w // sp
                m = o[ya:(j + 1) * h // ze, xa:(i + 1) * w // sp] > .5
                if m.sum() < 400:
                    continue
                ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
                f, m = c[ya + ys[0]:ya + ys[-1] + 1, xa + xs[0]:xa + xs[-1] + 1], m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
                if f.shape[1] > f.shape[0]:      # Blatt steht längs
                    f, m = f.transpose(1, 0, 2), m.T
                blaetter.append(((f / np.maximum(f[m].mean(0), .01)).astype(np.float32), m))      # farblos auf Mittel 1: die Adern bleiben, den Ton bekommt jedes Blatt beim Streuen
    if not blaetter:
        raise RuntimeError('keine Blattfotos gefunden')
    px, ton = n / breite, np.array(ton, np.float32)
    farbe, hoch = np.empty((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    farbe[:] = ton * .14
    anz = int(lagen * breite * breite / (blatt * blatt * .42))
    for q in range(anz):
        t = q / (anz - 1)
        f, m = blaetter[int(rnd.integers(len(blaetter)))]
        L = blatt * px * rnd.uniform(.75, 1.2)
        D, w, kipp = int(L * 1.1) + 2, rnd.uniform(0, 2 * math.pi), rnd.uniform(.5, 1.)      # kipp: schräg gesehene Blätter sind schmaler
        cx, cy = rnd.uniform(0, n), rnd.uniform(0, n)
        yy, xx = np.mgrid[0:D, 0:D].astype(np.float32) - D / 2
        u, v, s = (xx * math.cos(w) + yy * math.sin(w)) / kipp, -xx * math.sin(w) + yy * math.cos(w), f.shape[0] / L
        iu, iv = np.rint(u * s + f.shape[1] / 2).astype(int), np.rint(v * s + f.shape[0] / 2).astype(int)
        ok = (iu >= 0) & (iu < f.shape[1]) & (iv >= 0) & (iv < f.shape[0])
        ok[ok] = m[iv[ok], iu[ok]]
        if not ok.any():
            continue
        ty, tx = np.rint(cy + yy[ok]).astype(int) % n, np.rint(cx + xx[ok]).astype(int) % n
        licht = (.20 + .80 * t ** 1.5) * rnd.uniform(.82, 1.15)
        tq = ton * (np.array([1.40, 1.22, .80]) if rnd.random() < .07 else np.array([rnd.uniform(.85, 1.15), 1., rnd.uniform(.8, 1.2)]))      # hier und da ein junges gelbgrünes Blatt
        farbe[(ty - 4) % n, (tx + 4) % n] *= .70      # Schatten auf die Lagen darunter, ein Stück versetzt
        rippe = 1 - np.abs(u[ok] * s / f.shape[1]) * 2      # zur Mittelrippe hin gewölbt
        farbe[ty, tx] = f[iv[ok], iu[ok]] * tq * licht
        hoch[ty, tx] = .78 * t + .22 * np.clip(rippe, 0, 1)
    farbe *= ton * .62 / np.maximum(farbe.reshape(-1, 3).mean(0), 1e-4)      # mittlere Helligkeit festlegen: gebacken kommt noch der Schatten der Form dazu
    pc, ph = os.path.join(ziel, '_laub_c.png'), os.path.join(ziel, '_laub_h.png')
    schreibe(pc, nach_srgb(farbe))
    schreibe(ph, np.repeat(hoch[:, :, None], 3, 2))
    return pc, ph


def laub(K, name, bilder, breite=.5, farbe=(1., 1., 1.), dichte=.6, rau=.62):
    """Material aus dem Laubbild von laubkachel(); farbe färbt um (heller gelbgrün für Buchs, dunkler für Kamelie)"""
    k = K._neu(name, None, dichte)
    c = k.farbmal(k.bild(bilder[0], breite), farbe)
    c = k.farbmal(c, k.vek(*[k.spanne(k.rauschen(1.6, 3, versatz=4.2), .25, .75, .80, 1.2)] * 3))      # fleckig von Trieb zu Trieb
    k.fertig(c, rau, k.relief(k.grau(k.bild(bilder[1], breite, True)), 1., .03))
    return name


def klumpen(b, cx, y0, cz, r, hoch, saat, mat, n=12, tief=1., fuss=.78, triebe=10, grob=False, boden=False):
    """Rund geschnittener Strauch (Azalee, Buchs): Kuppel mit unruhiger Oberfläche, in einem Stück abgewickelt; steht bei y0 auf dem Boden. tief: Tiefe im Verhältnis zur Breite"""
    rnd = random.Random(saat)
    ph = [rnd.uniform(0, 6.28) for _ in range(5)]
    prof = [(fuss, 0.), (1., .34), (.84, .72), (0., 1.)] if grob else [(fuss, 0.), (.93, .13), (1., .31), (.98, .49), (.90, .66), (.74, .81), (.50, .93), (0., 1.)]      # grob: kleine Pflanzen im Topf, Polster der Kiefer

    def P(j, i):
        rr, yy = prof[j]
        if rr < 1e-6:
            return (cx, y0 + hoch, cz)
        w = 2 * math.pi * (i % n) / n
        st = 1 + .10 * math.sin(3 * w + ph[0]) * math.sin(4 * yy + ph[1]) + .07 * math.sin(5 * w + ph[2] + 3 * yy) + .05 * math.sin(2 * w + ph[3])
        return (cx + rr * r * st * math.sin(w), y0 + yy * hoch * (1 + (.07 * math.sin(2 * w + ph[4]) if j else 0)), cz + rr * r * tief * st * math.cos(w))
    o, t, bw = b._insel(), 0., 2 * math.pi * r / n
    for j in range(len(prof) - 1):
        l = math.hypot((prof[j + 1][0] - prof[j][0]) * r, (prof[j + 1][1] - prof[j][1]) * hoch)
        for i in range(n):
            u0, u1 = o + i * bw, o + (i + 1) * bw
            if prof[j + 1][0] < 1e-6:
                b.flaeche([P(j, i), P(j, i + 1), P(j + 1, i)], mat, [(u0, t), (u1, t), ((u0 + u1) / 2, t + l)])
            else:
                b.viereck(P(j, i), P(j, i + 1), P(j + 1, i + 1), P(j + 1, i), mat, [(u0, t), (u1, t), (u1, t + l), (u0, t + l)])
        t += l
    if boden:       # von unten zu sehen (Polster am Ast): Unterseite schließen
        b.flaeche([P(0, i) for i in range(n)], mat)
    for q in range(triebe):       # junge Triebe stehen über die geschnittene Form hinaus: kleine Spitzen aus drei Flächen, damit der Umriss nicht glatt ist
        w, j = rnd.uniform(0, 2 * math.pi), rnd.randrange(0 if grob else 1, len(prof) - 2)
        f = rnd.random()
        rr, yy = prof[j][0] + (prof[j + 1][0] - prof[j][0]) * f, prof[j][1] + (prof[j + 1][1] - prof[j][1]) * f
        p = (cx + rr * r * .97 * math.sin(w), y0 + yy * hoch, cz + rr * r * .97 * tief * math.cos(w))
        l, g, st = r * rnd.uniform(.16, .30), r * rnd.uniform(.07, .11), .35 + yy * .9
        d = (math.sin(w) * math.cos(st), math.sin(st), math.cos(w) * math.cos(st))
        u, v = (math.cos(w), 0., -math.sin(w)), (-math.sin(w) * math.sin(st), math.cos(st), -math.cos(w) * math.sin(st))
        fuss_ = [tuple(p[k] + g * (math.cos(t_) * u[k] + math.sin(t_) * v[k]) for k in range(3)) for t_ in (0, 2.094, 4.189)]
        tip = tuple(p[k] + d[k] * l for k in range(3))
        for k in range(3):
            b.flaeche([fuss_[k], fuss_[(k + 1) % 3], tip], mat)


def heckenkoerper(b, x0, y0, z0, x1, y1, z1, saat, mat, je=.3):
    """Geschnittene Hecke: Kasten mit runder Schulter und leicht welliger Oberfläche. Mantel (vorn, oben, hinten) in einem Stück abgewickelt, die Stirnseiten eben"""
    rnd, h, zm, tz = random.Random(saat), y1 - y0, (z0 + z1) / 2, (z1 - z0) / 2
    prof = [(1., 0.), (1.03, .30), (1., .74), (.84, .93), (.42, 1.), (-.42, 1.), (-.84, .93), (-1., .74), (-1.03, .30), (-1., 0.)]      # (Tiefe, Höhe) von vorn unten über die Krone nach hinten unten
    nx = max(2, int(round((x1 - x0) / je)))
    aus = [[(rnd.uniform(-.022, .022), rnd.uniform(-.02, .02)) if 0 < j < len(prof) - 1 else (0., 0.) for j in range(len(prof))] for _ in range(nx + 1)]

    def P(i, j):
        dz, dy = aus[i][j]
        return (x0 + (x1 - x0) * i / nx, y0 + prof[j][1] * h + dy, zm + prof[j][0] * tz + (dz if prof[j][0] > 0 else -dz))
    o, t = b._insel(), 0.
    for j in range(len(prof) - 1):
        l = math.hypot((prof[j + 1][0] - prof[j][0]) * tz, (prof[j + 1][1] - prof[j][1]) * h)
        for i in range(nx):
            u0, u1 = o + (x1 - x0) * i / nx, o + (x1 - x0) * (i + 1) / nx
            b.viereck(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), mat, [(u0, t), (u1, t), (u1, t + l), (u0, t + l)])
        t += l
    b.flaeche([P(0, j) for j in range(len(prof))], mat)
    b.flaeche([P(nx, j) for j in reversed(range(len(prof)))], mat)
