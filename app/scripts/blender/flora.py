# Pflanzen der 3D-Welt bauen. Aufruf (ein Paket je Lauf):
#   blender -b --factory-startup -P scripts/blender/flora.py -- <Paket> --lib <Materialsammlung> --out <Zielordner> --tmp <Zwischenordner> [--nur art,art] [--schau <Ordner für Probebilder>] [--zweige]
# Ergebnis im Zielordner: <Paket>.roh.glb, <Paket>.json, <Paket>_laub.png, <Paket>_laub_n.png, <Paket>_fern.png, <Paket>_fern_n.png, rinde_<Name>.png, rinde_<Name>_n.png
# Danach macht flora_pack.mjs daraus das kleine GLB und WebP-Bilder.
import sys, os, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import flora_lib as F, flora_wuchs as G, flora_arten as A, flora_form as X

a = sys.argv[sys.argv.index('--') + 1:]; pack = a[0]; opt = {a[i][2:]: (a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith('--') else '1') for i in range(1, len(a)) if a[i].startswith('--')}
lib, out, F.TMP = opt['lib'], opt['out'], opt['tmp']; os.makedirs(out, exist_ok=True); os.makedirs(F.TMP, exist_ok=True); only = opt.get('nur', '').split(',') if opt.get('nur') else None
arten = [k for k in A.PAKETE[pack]['arten'] if not only or k in only]; t0 = time.time(); F.setup(int(opt.get('spp', 96))); quellen = {}
def tex(name, f): return os.path.join(lib, 'tex', name, f)
def note(src):
    try: m = json.load(open(os.path.join(lib, 'tex', src, 'meta.json'), encoding='utf8')); quellen[src] = dict(name=src, url=m.get('quelle', ''), lizenz=m.get('lizenz', 'CC0 1.0'))
    except Exception: quellen[src] = dict(name=src, url='', lizenz='selbst erzeugt')

# 1. Rinden in handlicher Größe (zuerst: ein kleines Muster jeder Rinde kommt mit auf das Laubbild, damit ferne Bäume mit einem einzigen Material auskommen)
P = A.PAKETE[pack]; rinden = {}
def rinde(name):
    if name in rinden: return
    spec = A.RINDEN[name]; rinden[name] = dict(bild=f'rinde_{name}', kachel=spec.get('kachel', 1.2), ton=spec.get('ton', (1, 1, 1)))
    if spec.get('mal'): cc, nn = X.MALEN[spec['mal']](spec); F.save(cc, os.path.join(out, f'rinde_{name}.png')); F.save(nn, os.path.join(out, f'rinde_{name}_n.png')); quellen['rinde_' + name] = dict(name='Rinde ' + name, url='', lizenz='selbst erzeugt'); return
    note(spec['src']); w, h = spec.get('px', (512, 512))
    for f, o in (('color.jpg', ''), ('normal.jpg', '_n')):
        i = bpy.data.images.load(tex(spec['src'], f)); i.colorspace_settings.name = 'Non-Color'; i.scale(w, h); i.filepath_raw = os.path.join(out, f'rinde_{name}{o}.png'); i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
for art in arten: rinde(A.ARTEN[art]['rinde'])

# 2. Zweigkarten backen und auf ein gemeinsames Bild legen
def faerben(c, ziel):
    """Mittlere Farbe der Karte auf einen Zielwert bringen (sRGB 0 bis 255): Fotos sind sehr verschieden hell, der Wald soll aber aus einem Guss sein"""
    m = c['col'][..., 3] > .5
    if not m.any(): return
    lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - .055)
    a = lin(c['col'][..., :3]); k = lin(np.array(ziel, np.float32) / 255) / np.maximum(1e-4, a[m].mean(0)); c['col'][..., :3] = np.clip(enc(a * k), 0, 1)
atlas = F.Atlas(*P.get('laub', (2048, 2048))); zw = []
for art in arten:
    for zid in A.ARTEN[art].get('zweige', []):
        if zid not in zw: zw.append(zid)
for zid in zw:
    sp = A.ZWEIGE[zid]; t = time.time()
    if sp.get('bau'): c = X.BAU[sp['bau']](sp, zid, lib)
    else: o, cm, nm, fr = F.twig(sp, sp.get('seed', 1), lib); c = F.card(o, cm, nm, fr, sp.get('ppm', 300) * P.get('ppmk', 1), zid, sp.get('maxpx', 1024))
    if sp.get('leaf', {}).get('src'): note(sp['leaf']['src'])
    if sp.get('ziel'): faerben(c, sp['ziel'])
    if opt.get('zweige'): os.makedirs(opt['zweige'], exist_ok=True); F.save(c['col'], os.path.join(opt['zweige'], zid + '.png'))
    atlas.add(c); mm = c['col'][..., 3] > .5; print(f"ZWEIG {zid} {c['col'].shape[1]}x{c['col'].shape[0]} px, {c['w']:.2f} x {c['h']:.2f} m, gefüllt {mm.mean() * 100:.0f} %, Farbe {(c['col'][..., :3][mm].mean(0) * 255).round().astype(int).tolist() if mm.any() else '-'}, {time.time() - t:.1f} s", flush=True)
for name, r in rinden.items():
    a = F.load(os.path.join(out, f'rinde_{name}.png')); h, w = a.shape[:2]; k = max(1, h // 128); b = a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 4).mean((1, 3))[:128, :64].copy(); b[..., :3] *= np.array(r['ton']) ** (1 / 2.2); b[..., 3] = 1
    nn = np.zeros(b.shape[:2] + (3,), np.float32); nn[...] = (.5, .5, 1.); atlas.add(dict(name='rinde:' + name, col=b.astype(np.float32), nor=nn, w=.5, h=1., pivot=.5))
col, nor, cards = atlas.build(); laub = os.path.join(out, pack + '_laub.png'); F.save(col, laub); F.save(nor, os.path.join(out, pack + '_laub_n.png')); print(f'ATLAS Laub zu {atlas.used * 100:.0f} % voll', flush=True)
if opt.get('zweige') and not opt.get('schau'): sys.exit(0)

# 3. Pflanzen wachsen lassen, Fernbilder aufnehmen
fern = F.Atlas(*P.get('fern', (2048, 2048)), gap=4); nodes = []; mats = ['laub']; pfl = []; leafmat = F.mat_tex('laub', laub, alpha=True); leafn = F.mat_normal('laub_n', attr='bn', alpha_from_color=laub); schau = []; nahrinden = []
for art in arten:
    S = A.ARTEN[art]; rn = S['rinde']; rp = os.path.join(out, f'rinde_{rn}.png'); tile = rinden[rn]['kachel']; sw = cards['rinde:' + rn]['uv']; klein = S.get('klein'); ton = S.get('ton', (1, 1, 1))
    for v in range(S.get('var', 2)):
        t = time.time(); seed = S.get('seed', 11) * 100 + v; name = f'{art}.{v}'; Sv = dict(S, twig=dict(S['twig'], **S['vartwig'][v % len(S['vartwig'])])) if S.get('vartwig') else S
        if S.get('bau'): pl = X.BAU[S['bau']](Sv, seed, cards, tile)
        else: tr = G.Tree(Sv, seed); print('  Wuchs', tr.info, flush=True); pl = dict(nah=(tr.wood(0, tile), tr.leaves(0, cards, S.get('bend', .12), S.get('mix', .62))), mittel=None if klein else (tr.wood(1, tile), tr.leaves(1, cards, 0, S.get('mix', .62))), r=tr.bounds()[0], h=tr.bounds()[1])
        if klein: pl['mittel'] = None
        pts = pl['nah'][0].p + pl['nah'][1].p; pl['r'] = max(math.hypot(p[0], p[1]) for p in pts); pl['h'] = max(p[2] for p in pts)  # echte Maße aus dem Netz
        nw, nl = pl['nah']; far = S.get('fern', True) and v < S.get('fernvar', 1); objs = []; cm = []; nm = []
        if far or opt.get('schau'):  # Blender-Objekte, solange die Rinde noch ihre eigenen Bildkoordinaten hat
            if nw.tris(): objs.append(F.bobj(nw, name + '_holz')); cm.append([F.mat_tex('r_' + name, rp, tone=rinden[rn]['ton'])]); nm.append([F.mat_normal('rn_' + name, attr='bn')])
            if nl.tris(): objs.append(F.bobj(nl, name + '_laub')); cm.append([leafmat if tuple(ton) == (1, 1, 1) else F.mat_tex('l_' + name, laub, alpha=True, tone=ton)]); nm.append([leafn])
        e = dict(art=art, name=S['name'], var=v, h=round(pl['h'], 2), r=round(pl['r'], 2), nah=name + '.n', rinde=None, wind=S.get('wind', (.012, .06, .03)), ton=ton, glanz=S.get('glanz', .5))
        if S.get('weit'): e['weit'] = S['weit']
        if far: fern.add(F.impostor(objs, cm, nm, pl['r'], pl['h'], S.get('fernpx') or 4 * round(min(224, max(112, pl['h'] * 10)) * P.get('fernk', 1) / 4), name)); e['fern'] = name
        for o, m in zip(objs, cm):
            o.data.materials.clear(); o.data.materials.append(m[0])
            if opt.get('schau'): schau.append((o, len(pfl))); o.hide_render = True  # sonst stünde diese Pflanze mit auf den Fernbildern der nächsten
            else: bpy.data.objects.remove(o)
        if pl.get('mittel'):  # Baum: nah mit eigener Rinde, mittel in einem Stück mit dem Rindenmuster aus dem Laubbild
            mi = 0
            if nw.tris():
                if 'rinde_' + rn not in mats: mats.append('rinde_' + rn); nahrinden.append(rn)
                mi = mats.index('rinde_' + rn); e['rinde'] = rn
            mw, ml = pl['mittel']; m1 = mw.patch(sw).join(ml); nodes.append(dict(name=name + '.n', prims=[(mi, nw), (0, nl)])); nodes.append(dict(name=name + '.m', prims=[(0, m1)])); e['mittel'] = name + '.m'; e['tris'] = [nw.tris() + nl.tris(), m1.tris()]
        else: n1 = nw.patch(sw).join(nl); nodes.append(dict(name=name + '.n', prims=[(0, n1)])); e['tris'] = [n1.tris()]
        pfl.append(e); print(f"PFLANZE {name} {e['h']} m hoch, Krone {e['r']} m, Dreiecke {e['tris']}, {time.time() - t:.1f} s", flush=True)

# 4. Ausgabe
fc, fn, finfo = None, None, {}
while fern.items:  # passt es nicht, wird das Bild höher (und das Protokoll sagt es, damit man die Bildgröße der Fernbilder anpassen kann)
    try: fc, fn, finfo = fern.build(); break
    except RuntimeError as err: print('ATLAS Fern zu klein, doppelte Höhe:', err, flush=True); fern.H *= 2
if fc is not None: F.save(fc, os.path.join(out, pack + '_fern.png')); F.save(fn, os.path.join(out, pack + '_fern_n.png')); print(f'ATLAS Fern zu {fern.used * 100:.0f} % voll', flush=True)
for e in pfl:
    if 'fern' in e: q = finfo[e['fern']]; e['fern'] = dict(uv=[round(x, 5) for x in q['uv']], w=q['w'], h=q['h'], cols=q['cols'], rows=q['rows'])
F.write_glb(os.path.join(out, pack + '.roh.glb'), nodes, mats)
json.dump(dict(paket=pack, name=P['name'], laub=pack + '_laub', fern=pack + '_fern' if fc is not None else None, rinden={k: rinden[k] for k in nahrinden}, karten={k: dict(w=v['w'], h=v['h'], pivot=v['pivot'], uv=[round(x, 5) for x in v['uv']]) for k, v in cards.items()}, pflanzen=pfl, quellen=sorted(quellen.values(), key=lambda q: q['name'])), open(os.path.join(out, pack + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(f'FERTIG {pack}: {len(pfl)} Pflanzen in {time.time() - t0:.0f} s', flush=True)

# 5. Probebilder: je Art ein Bild aus Augenhöhe, die Formen nebeneinander
if opt.get('schau'):
    os.makedirs(opt['schau'], exist_ok=True); gm = bpy.data.meshes.new('boden'); gm.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('boden', gm); bpy.context.scene.collection.objects.link(go)
    m = bpy.data.materials.new('boden'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.13, .19, .06, 1); gm.materials.append(m); lm = F.mat_tex('laub_schau', laub, alpha=True, translucent=.35)
    for o, i in schau:
        o.hide_render = True
        if o.name.endswith('_laub'): o.data.materials.clear(); o.data.materials.append(lm)
    for art in arten:
        mine = [(o, i) for o, i in schau if pfl[i]['art'] == art]; x = 0; rm = max(pfl[i]['r'] for _, i in mine); hm = max(pfl[i]['h'] for _, i in mine); seen = []
        for o, i in mine:
            if i not in seen: seen.append(i)
            o.location.x = seen.index(i) * (rm * 2 + min(1.5, rm)); o.hide_render = False
        w = (len(seen) - 1) * (rm * 2 + min(1.5, rm)); dist = max(hm * 1.05, (w + rm * 2) * .78) + min(4, hm * 1.5); ey = min(1.7, max(.45, hm * .8))
        F.preview(os.path.join(opt['schau'], f'{pack}_{art}.png'), (w / 2 + dist * .25, -dist, ey), (w / 2, 0, hm * .46), res=(1400, 800))
        if opt['schau'].endswith('+') or opt.get('unten'): F.preview(os.path.join(opt['schau'], f'{pack}_{art}_unten.png'), (rm * .55, -rm * .7, 1.7), (0, 0, hm * .6), res=(1100, 800))
        for o, i in mine: o.hide_render = True
