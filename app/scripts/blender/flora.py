# Pflanzen der 3D-Welt bauen. Aufruf (ein Paket je Lauf):
#   blender -b --factory-startup -P scripts/blender/flora.py -- <Paket> --lib <Materialsammlung> --out <Zielordner> --tmp <Zwischenordner> [--nur art,art] [--karten <Ordner für die Zweigbilder>] [--ohnefern]
# Ergebnis im Zielordner: <Paket>.roh.glb (Holz beider Stufen, Plätze der Reiser, Sonderformen), <Paket>.json, <Paket>_laub.png (Zweige für nah), <Paket>_ast.png (Reiser für mittel und schwache Geräte),
# <Paket>_fern.png (Bilder aus vier Richtungen; die vier Gegenrichtungen sind gespiegelt), dazu je _n.png (Richtung der Flächen) und rinde_<Name>.png, rinde_<Name>_n.png
# Danach macht flora_pack.mjs daraus das kleine GLB und WebP-Bilder.
import sys, os, json, time, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import flora_lib as F, flora_wuchs as G, flora_reis as R, flora_arten as A, flora_form as X, flora_haus

a = sys.argv[sys.argv.index('--') + 1:]; pack = a[0]; opt = {a[i][2:]: (a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith('--') else '1') for i in range(1, len(a)) if a[i].startswith('--')}
lib, out, F.TMP = opt['lib'], opt['out'], opt['tmp']; os.makedirs(out, exist_ok=True); os.makedirs(F.TMP, exist_ok=True); only = opt.get('nur', '').split(',') if opt.get('nur') else None
P = A.PAKETE[pack]; arten = [k for k in P['arten'] if not only or k in only]; t0 = time.time(); F.setup(int(opt.get('spp', 64))); quellen = {}; schau = opt.get('karten')
if schau: os.makedirs(schau, exist_ok=True)
def tex(name, f): return os.path.join(lib, 'tex', name, f)
def note(src):
    try: m = json.load(open(os.path.join(lib, 'tex', src, 'meta.json'), encoding='utf8')); quellen[src] = dict(name=src, url=m.get('quelle', ''), lizenz=m.get('lizenz', 'CC0 1.0'))
    except Exception: quellen[src] = dict(name=src, url='', lizenz='selbst erzeugt')
rund = lambda v, n=3: [round(float(x), n) for x in v]

# 1. Rinden in handlicher Größe
rinden = {}
def rauschen(w, h, k, seed):
    """Kachelbares weiches Rauschen von 0 bis 1 mit rund k Flecken je Kachel"""
    f = np.fft.fft2(np.random.default_rng(seed).normal(size=(h, w))); q = np.hypot(np.fft.fftfreq(w)[None] * w, np.fft.fftfreq(h)[:, None] * h) / k; n = np.fft.ifft2(f * np.exp(-q * q)).real; n -= n.mean(); return np.clip(.5 + .28 * n / n.std(), 0, 1)
def rinde(name):
    if name in rinden: return
    spec = A.RINDEN[name]; rinden[name] = dict(bild=f'rinde_{name}', kachel=spec.get('kachel', 1.2), ton=spec.get('ton', (1, 1, 1)))
    if spec.get('mal'): cc, nn = X.MALEN[spec['mal']](spec); F.save(cc, os.path.join(out, f'rinde_{name}.png')); F.save(nn, os.path.join(out, f'rinde_{name}_n.png')); quellen['rinde_' + name] = dict(name='Rinde ' + name, url='', lizenz='selbst erzeugt'); return
    note(spec['src']); w, h = spec.get('px', (512, 512))
    for f, o in (('color.jpg', ''), ('normal.jpg', '_n')):
        i = bpy.data.images.load(tex(spec['src'], f)); i.colorspace_settings.name = 'Non-Color'; i.scale(w, h); b = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(b); b = b.reshape(h, w, 4); bpy.data.images.remove(i)
        if not o and spec.get('ziel'):  # Fotorinde auf die Farbe der Art bringen: matt = Anteil Grau, ziel = mittlere Farbe (sRGB)
            y = b[..., :3].mean(-1, keepdims=True); b[..., :3] = b[..., :3] + (y - b[..., :3]) * spec.get('matt', 0); b[..., :3] = np.clip(b[..., :3] * (np.array(spec['ziel'], np.float32) / 255 / b[..., :3].mean((0, 1))), 0, 1)
        if not o and spec.get('glatt'): m = b[..., :3].mean((0, 1)); b[..., :3] = m + (b[..., :3] - m) * (1 - spec['glatt'])  # glatte Rinde: Hell und Dunkel des Fotos abschwächen
        if not o and spec.get('algen'):  # grüne Algenflecken und dunklere Wolken
            k, farbe = spec['algen']; m = np.clip((rauschen(w, h, 2.6, 3) * .75 + rauschen(w, h, 11, 4) * .35 - .42) * 2.6, 0, 1)[..., None] * k; b[..., :3] = b[..., :3] * (1 - m) + b[..., :3].mean(-1, keepdims=True) * np.array(farbe, np.float32) * m; b[..., :3] *= (.86 + .28 * rauschen(w, h, 5, 6))[..., None]
        if o and spec.get('relief'): b[..., :2] = .5 + (b[..., :2] - .5) * spec['relief']
        F.save(b, os.path.join(out, f'rinde_{name}{o}.png'))
for art in arten: rinde(A.ARTEN[art]['rinde'])

# 2. Zweige in wahrer Größe aufnehmen (nahe Stufe), daraus Reiser legen und auch die aufnehmen (mittlere Stufe)
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - .055)
def faktor(c, ziel):
    """Faktor je Farbe, der das Mittel der Karte auf einen Zielwert bringt (sRGB 0 bis 255): Fotos sind sehr verschieden hell, der Wald soll aber aus einem Guss sein"""
    m = c['col'][..., 3] > .5; return lin(np.array(ziel, np.float32) / 255) / np.maximum(1e-4, lin(c['col'][..., :3])[m].mean(0)) if m.any() else np.ones(3)
def tauche(c, k): c['col'][..., :3] = np.clip(enc(lin(c['col'][..., :3]) * k), 0, 1)
def weich(a, s):
    """Gaußscher Weichzeichner für ein Bild oder einen Stapel (Höhe x Breite x n), s in Bildpunkten"""
    r = int(3 * s + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); p = lambda m: np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, m); q = p(a.reshape(a.shape[0], -1)).reshape(a.shape); return np.moveaxis(p(np.moveaxis(q, 1, 0).reshape(a.shape[1], -1)).reshape((a.shape[1], a.shape[0]) + a.shape[2:]), 0, 1).astype(np.float32)
def fernfein(c):
    """Fernbild dem mittleren Netz angleichen: Löcher tief in der Krone mit dunklem Laub schließen, Laubbüschel und Rand nachschärfen, damit beim Verkleinern keine runden Kleckse bleiben"""
    C = c['col']; w = C.shape[1] // c['more']['cols']; h = C.shape[0] // c['more']['rows']; s = h / 256
    for i in range(c['more']['cols']):
        for j in range(c['more']['rows']):
            t = C[j * h:(j + 1) * h, i * w:(i + 1) * w]; a = t[..., 3]; l = lin(t[..., :3]) * a[..., None]; wa = weich(a, 6 * s); innen = np.clip((wa - .66) / .2, 0, 1); f1 = weich(l, 3 * s) / np.maximum(weich(a, 3 * s), .02)[..., None]
            b = np.maximum(a, innen * .96); l = (l + f1 * .78 * (b - a)[..., None]) / np.maximum(b, .004)[..., None]; g = weich(l * b[..., None], 1.6 * s) / np.maximum(weich(b, 1.6 * s), .02)[..., None]; l = np.clip(l + .55 * (l - g), 0, 1); b = np.clip(b + .7 * (b - weich(b, 1.3 * s)), 0, 1); t[..., :3] = np.clip(enc(l), 0, 1); t[..., 3] = b
def zeig(c, name): m = c['col'][..., 3] > .5; F.save(c['col'], os.path.join(schau, name + '.png')) if schau else None; return f"{c['col'].shape[1]}x{c['col'].shape[0]} px, {c['w']:.2f} x {c['h']:.2f} m, gefüllt {m.mean() * 100:.0f} %, Farbe {(c['col'][..., :3][m].mean(0) * 255).round().astype(int).tolist() if m.any() else '-'}"
nah, ast = F.Atlas(*P.get('laub', (2048, 1024))), F.Atlas(*P.get('ast', (1024, 1024))); zweige = {}; reiser = {}; ton = {}; nach = []  # nach: was erst geht, wenn die bestellten Karten aufgenommen sind
def dann(f): nach.append(f); return f
def aufnehmen():
    F.entwickeln()
    for f in nach: f()
    nach.clear()
def zweig(zid):
    if zid in zweige: return
    sp = A.ZWEIGE[zid]; t = time.time(); z = zweige[zid] = F.twig(sp, sp.get('seed', 1), lib)
    if sp.get('leaf', {}).get('src'): note(sp['leaf']['src'])
    c = F.bild(z, zid, sp.get('ppm', 560) * P.get('ppmk', 1), sp.get('maxpx', 1024), 2); nah.add(c); t = time.time() - t
    @dann
    def _(): ton[zid] = faktor(c, sp['ziel']) if sp.get('ziel') else np.ones(3); tauche(c, ton[zid]); print(f'ZWEIG {zid} {zeig(c, zid)}, {t:.1f} s', flush=True)
def reis(rid):
    if rid in reiser: return
    sp = A.REISER[rid]; t = time.time()
    for z in sp['zweige']: zweig(z)
    r = reiser[rid] = (R.strang if sp.get('strang') else R.kamm if sp.get('fall') is not None else R.ballen if sp.get('hoch') else R.faecher if sp.get('breit') else R.reis)(sp, sp.get('seed', 1)); r['L'] = sp['L']; r['breit'] = sp.get('breit', .84); r['hoch'] = sp.get('hoch'); r['mitte'] = .36 if sp.get('hoch') else .45; rr = random.Random(4)
    for q in r['teile']: q['ao'] = round(q['ao'], 3) if 'ao' in q else round((.8 + .2 * min(1., max(0., q['p'].y / sp['L']))) * rr.uniform(.88, 1.), 3)
    ntz = R.netze(r, zweige); c = F.bild(ntz, rid, sp.get('ppm', 210) * P.get('astk', 1), 640, 2, (1.5, .35) if sp.get('hoch') else (.5, 1.35) if sp.get('strang') else None); ast.add(c); q = None
    if sp.get('seite'): q = F.bild(R.drehen(ntz, R.SEITE), rid + '.s', sp.get('ppm', 210) * P.get('astk', 1), 640, 2, (.35, 1.5, 'X')); ast.add(q); r['seite'] = rid + '.s'
    if sp.get('kern'): kn_ = dict(name=rid + '.n'); nah.add(kn_); r['teile'] = [dict(z=kn_['name'], p=Vector((0, 0, 0)), d=Vector((0, 1, 0)), n=Vector((0, 0, 1)), k=1., ao=1.)]  # Füllung im Inneren: auch nah nur eine Karte
    elif sp.get('stielkarte', True) and r['holz'].v: s = F.bild(dict(leaves=F.Mesh(), drawn=F.Mesh(), wood=r['holz'], src=None), rid + '.stiel', sp.get('stielppm', 260) * P.get('ppmk', 1), 640, 2); nah.add(s); r['stiel'] = rid + '.stiel'
    t = time.time() - t
    @dann
    def _():
        m = np.mean([ton[z] for z in sp['zweige']], 0); tauche(c, m); r['flaeche'] = float((c['col'][..., 3]).mean() * c['w'] * c['h'])
        if q: tauche(q, m)
        if sp.get('kern'): kn_.update(c, name=rid + '.n')
        print(f"REIS {rid} aus {len(r['teile'])} Zweigen, Laub {r['flaeche']:.2f} m², {zeig(c, rid)}, {t:.1f} s", flush=True)
def karte(kid):
    """Eigene Form (Palmwedel, Gras, Blumen): dasselbe Bild fein für nah und grob für mittel"""
    if kid in ton: return
    sp = A.KARTEN[kid]; ton[kid] = None
    for at, k in ((nah, 1.), (ast, sp.get('grob', .55))):
        if at is nah and sp.get('nurast'): continue
        c = X.BAU[sp['bau']](dict(sp, ppm=sp.get('ppm', 300) * k), kid, lib) if sp.get('bau') else F.bild(F.twig(sp, sp.get('seed', 1), lib), kid, sp.get('ppm', 300) * k, 1600)
        if sp.get('leaf', {}).get('src'): note(sp['leaf']['src'])
        at.add(c)
        @dann
        def _(c=c):
            if sp.get('ziel'): tauche(c, faktor(c, sp['ziel']))
            print(f'KARTE {kid} {zeig(c, kid)}', flush=True)
for art in arten:
    for i in A.ARTEN[art].get('reiser', []): reis(i)
    for i in A.ARTEN[art].get('karten', []): karte(i)
aufnehmen(); print(f'Karten nach {time.time() - t0:.0f} s', flush=True)
bilder = {}
for name, at in (('laub', nah), ('ast', ast)):
    if not at.items: bilder[name] = {}; continue
    while True:
        try: col, nor, bilder[name] = at.build(); break
        except RuntimeError as err: print(f'ATLAS {name} zu klein, doppelte Höhe:', err, flush=True); at.H *= 2
    F.save(col, os.path.join(out, f'{pack}_{name}.png')); F.save(nor, os.path.join(out, f'{pack}_{name}_n.png')); print(f'ATLAS {name} {at.W}x{at.H} zu {at.used * 100:.0f} % voll', flush=True)

# 3. Pflanzen wachsen lassen, Fernbilder aufnehmen
fern = F.Atlas(*P.get('fern', (2048, 2048)), gap=8); nodes = []; mats = ['laub', 'ast']; pfl = []; ids = list(reiser); laubbild = os.path.join(out, pack + '_laub.png')
if not nah.items: laubbild = os.path.join(out, pack + '_ast.png')
leafn = F.mat_normal('laub_n', attr='bn', alpha_from_color=laubbild)
def stoff(rn):
    if 'rinde_' + rn not in mats: mats.append('rinde_' + rn)
    return mats.index('rinde_' + rn)
for art in arten:
    S = A.ARTEN[art]; rn = S['rinde']; rp = os.path.join(out, f'rinde_{rn}.png'); tile = rinden[rn]['kachel']; tn = S.get('ton', (1, 1, 1))
    for v in range(S.get('var', 2)):
        t = time.time(); seed = S.get('seed', 11) * 100 + v; name = f'{art}.{v}'; Sv = dict(S, twig=dict(S['twig'], **S['vartwig'][v % len(S['vartwig'])])) if S.get('vartwig') else dict(S, **S['formen'][v % len(S['formen'])]) if S.get('formen') else S; mix = S.get('mix', .6); prims = {}; pts = None
        if S.get('bau'): pl = X.BAU[S['bau']](Sv, seed, bilder, tile, reiser)
        else: tr = G.Tree(Sv, seed); print('  Wuchs', tr.info, flush=True); tr.fertig(reiser, Sv.get('zahl', 1200)); pl = dict(nah=(tr.wood(0, tile), G.Geo()), mittel=(tr.wood(1, tile), G.Geo()), plaetze=tr.cd, holz=tr.knochen())
        pz = pl.get('plaetze'); nw, nl = pl['nah']; mw, ml = pl['mittel'] or (G.Geo(), G.Geo()); laubnetz = R.entfalten(pz, reiser, bilder['laub'], 0, mix) if pz else nl
        pp = nw.p + laubnetz.p or mw.p + ml.p; r_ = float(np.quantile([math.hypot(p[0], p[1]) for p in pp], .998)); h_ = pl.get('hoch') or max(p[2] for p in pp)
        e = dict(art=art, name=S['name'], var=v, h=round(h_, 2), r=round(r_, 2), nah=name + '.n', mittel=name + '.m', rinde=rn, wind=S.get('wind', (.012, .06, .03)), ton=tn, mix=mix)
        for f in ('weit', 'oben', 'wurzel'):
            if S.get(f) is not None: e[f] = S[f]
        if Sv.get('wuchs'): e['wuchs'] = Sv['wuchs']  # frei: Einzelbaum mit tiefer Krone, stand: im Wald hochgeschossen
        if S.get('fern', True) and v < S.get('fernvar', 1) and not opt.get('ohnefern'):
            objs, cm, nm = [], [], []
            if nw.tris(): objs.append(F.bobj(nw, name + '_holz')); cm.append([F.mat_tex('r_' + name, rp, tone=[t * .72 for t in rinden[rn]['ton']], attr='ao')]); nm.append([F.mat_normal('rn_' + name, attr='bn')])
            if laubnetz.tris(): objs.append(F.bobj(laubnetz, name + '_laub')); cm.append([F.mat_tex('l_' + name, laubbild, alpha=True, tone=tn, weich=True)]); nm.append([leafn])
            c, zusammen = F.impostor(objs, cm, nm, r_, h_, S.get('fernpx') or 8 * round(min(256, max(112, h_ * 15)) * P.get('fernk', 1) / 8), name); fern.add(c); e['fern'] = name
            @dann
            def _(c=c, zusammen=zusammen, name=name, S=S):
                zusammen(); m_ = c['col'][..., 3] > .35
                if S.get('oben'):  # Kiefern: oben am Stamm und an den Ästen heller und rötlicher, wie im Browser
                    k_ = c['col'][..., :3]; u_ = np.clip((np.arange(len(k_)) / len(k_) - .32) / .3, 0, 1)[:, None, None] * S['oben']; b_ = np.clip((k_[..., :1] - k_[..., 1:2] * 1.02) / .04, 0, 1); k_[:] = np.clip(enc(lin(k_) * (1 + u_ * b_ * (np.array([1.88, 1.41, .87], np.float32) - 1))), 0, 1)
                l_ = lin(c['col'][..., :3]); g_ = l_[m_].mean(); c['col'][..., :3] = np.clip(enc(l_ * (np.maximum(l_.mean(-1, keepdims=True), 1e-4) / g_) ** .32), 0, 1); fernfein(c)  # etwas mehr Hell und Dunkel, wie es am Netz die Schatten machen
                if schau: F.save(c['col'], os.path.join(schau, name + '.fern.png'))
            for o in objs: bpy.data.objects.remove(o)
        for key, w, l, mi in (('.n', nw, nl, 0), ('.m', mw, ml, 1)):
            if pl.get('holz'): e['nah' if key == '.n' else 'mittel'] = None; continue
            q = [(stoff(rn), w)] if w.tris() else []
            if l.tris(): q.append((mi, l))
            if q: nodes.append(dict(name=name + key, prims=q))
            else: e['nah' if key == '.n' else 'mittel'] = None
        if pl.get('holz'): stoff(rn); nodes.append(dict(name=name + '.h', linien=pl['holz'])); e['holz'] = name + '.h'
        if pz: nodes.append(dict(name=name + '.p', punkte=[(c['p'], c['d'], c['n'], c['aus'], c['k'], ids.index(c['id']), min(1., c['sw']), c['ao']) for c in pz])); e['plaetze'] = name + '.p'
        z = sum(len(reiser[c['id']]['teile']) for c in pz) if pz else 0; e['tris'] = [nw.tris() + nl.tris() + (laubnetz.tris() if pz else 0), mw.tris() + ml.tris() + (len(pz) * 2 if pz else 0)]
        pfl.append(e); lv = {}
        if pl.get('holz') and not S.get('bau'):
            for b in tr.br: g_ = G.Geo(); r0 = b['rad'][min(1, b['level'])]; G.tube(g_, b['pts'], b['rad'], G.seiten(r0, 0, b['level'] == 0), tile, lambda k: (0, 0, 0, 0), keep=G.weit(r0, 0, b['level'] == 0, len(b['pts']))) if r0 >= Sv.get('wood', {}).get('min', .008) else None; k_ = (b['level'], round(math.log2(max(r0, .004) / .004))); lv[k_] = lv.get(k_, 0) + g_.tris()
            print('  Holz je Ordnung und Dicke', sorted(lv.items()), flush=True)
        print(f"PFLANZE {name} {e['h']} m hoch, Krone {e['r']} m, {len(pz) if pz else 0} Reiser, {z} Zweige, Holz {nw.tris()}/{mw.tris()}, Dreiecke {e['tris']}, {time.time() - t:.1f} s", flush=True)

# 4. Ausgabe
aufnehmen(); fc, finfo = None, {}
while fern.items:  # passt es nicht, wird das Bild höher (und das Protokoll sagt es, damit man die Bildgröße der Fernbilder anpassen kann)
    try: fc, fn, finfo = fern.build(); break
    except RuntimeError as err: print('ATLAS Fern zu klein, doppelte Höhe:', err, flush=True); fern.H *= 2
if fc is not None: F.save(fc, os.path.join(out, pack + '_fern.png')); F.save(fn, os.path.join(out, pack + '_fern_n.png')); print(f'ATLAS Fern {fern.W}x{fern.H} zu {fern.used * 100:.0f} % voll', flush=True)
for e in pfl:
    if 'fern' in e: q = finfo[e['fern']]; e['fern'] = dict(uv=[round(x, 5) for x in q['uv']], w=q['w'], h=q['h'], cols=q['cols'], rows=q['rows'])
F.write_glb(os.path.join(out, pack + '.roh.glb'), nodes, mats); kk = {n: dict(uv=rund(v['uv'], 5), r=v['r']) for n, v in bilder['laub'].items()}; kn = list(kk)
json.dump(dict(paket=pack, name=P['name'], **(dict(fernton=A.FERNTON[pack]) if pack in A.FERNTON else {}), laub=pack + '_laub' if nah.items else None, ast=pack + '_ast' if ast.items else None, fern=pack + '_fern' if fc is not None else None, rinden={k: rinden[k] for k in rinden if 'rinde_' + k in mats},
    karten=[kk[n] for n in kn], reiser=[dict(name=i, uv=rund(bilder['ast'][i]['uv'], 5), r=bilder['ast'][i]['r'], stiel=kn.index(q['stiel']) if q.get('stiel') else -1, **(dict(seite=dict(uv=rund(bilder['ast'][q['seite']]['uv'], 5), r=bilder['ast'][q['seite']]['r'])) if q.get('seite') else {}), teile=[[kn.index(t['z']), *rund(t['p']), *rund(t['d']), *rund(t['n']), round(t['k'], 3), t['ao']] for t in q['teile']]) for i, q in reiser.items()],
    pflanzen=pfl, quellen=sorted(quellen.values(), key=lambda q: q['name'])), open(os.path.join(out, pack + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(f'FERTIG {pack}: {len(pfl)} Pflanzen in {time.time() - t0:.0f} s', flush=True)
