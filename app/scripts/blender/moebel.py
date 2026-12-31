# Straßenmöbel für die 3D-Welt: Laternen, Bänke, Räder, Autos, Masten, Marktstände und mehr, siehe moebel_stuecke.py und moebel_autos.py.
# Alle Stücke teilen sich ein Bild (moebel.webp: Rot, Grün, Blau feste Farbe. Deckkraft 1 heißt nur feste Farbe, darunter kommt (1 - Deckkraft) / .75 mal die eigene Farbe des Stücks dazu. So verliert keine feste Farbe beim Packen ihren Wert)
# und ein Wertebild (moebel.w.webp: Rot Schatten in Ecken, Grün Rauheit, Blau Metall). Je Stück drei Fassungen: nah, mittel, fern.
# Ergebnis: moebel.bin (Netze, je Punkt 16 Byte), moebel.json (Verzeichnis, Quellen), moebel.webp, moebel.w.webp. Die kleinen Größen für Stufe 0 und 1 (.k, .wk, .m, .wm) macht danach scripts/moebel-klein.mjs.
# Am Ende läuft von selbst scripts/moebel-raeder.mjs (Radmerkmal zum Drehen, Unterboden, runde ferne Räder)
# Aufruf: blender -b --factory-startup -P moebel.py -- <lib/tex> <Zielordner> [Ordner für Vorschaubilder] [Name,Name nur diese] [Buch: moebel, strasse, kutsche] [Figuren] [models/leben] [Tafelbilder]
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moebel_lib as B
from moebel_lib import *
import moebel_stuecke as ST, moebel_autos as AU, moebel_boote as BO
ST.STUECKE.update(BO.STUECKE)
for n in ('topf', 'kasten', 'auslage', 'stand', 'kisten', 'cafe', 'cafe_schirm'): ST.STUECKE.pop(n, None)   # kommen aus moebel_ware.py mit eigenem Bild (public/models/moebel/ware.*)
if len(L.args()) > 4 and L.args()[4] != 'moebel': import moebel_strasse as MS; MS.start(L.args()); ST.STUECKE.clear(); BO.STUECKE.clear(); (None if L.args()[4] == 'verkehr' else AU.AUTOS.clear() if isinstance(AU.AUTOS, dict) else AU.AUTOS.__delitem__(slice(None))); (lambda V: ST.STUECKE.update(V.buch()))(__import__('moebel_verkehr')) if L.args()[4] == 'verkehr' else ST.STUECKE.update(MS.buch(L.args()[4]))   # eigenes Buch: Mopeds, Schilder, Markisen, Kutsche

A = L.args(); B.TEX, OUT = A[0], A[1]; SCHAU = A[2] if len(A) > 2 else None; NUR = A[3].split(',') if len(A) > 3 and A[3] else None; BUCH = A[4] if len(A) > 4 else 'moebel'
L.reset(); sc = bpy.context.scene; L.gpu(); sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; os.makedirs(OUT, exist_ok=True)
welt = bpy.data.worlds.new('w'); sc.world = welt; welt.use_nodes = True
def boden(z=0): me = bpy.data.meshes.new('boden'); me.from_pydata([(-9, -9, z), (9, -9, z), (9, 9, z), (-9, 9, z)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('boden', me); sc.collection.objects.link(o); return o
grund = boden(); FERN = 128
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, 1) ** (1 / 2.4) - .055)
glatt = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))

def orte(ob, w, h):
    """Ort jedes Bildpunkts am Stück"""
    m = bpy.data.materials.get('ort')
    if not m: m = bpy.data.materials.new('ort'); m.use_nodes = True; nt = m.node_tree; g = nt.nodes.new('ShaderNodeNewGeometry'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'ADD'; v.inputs[1].default_value = (12, 12, 12); b = nt.nodes['Principled BSDF']; nt.links.new(g.outputs['Position'], v.inputs[0]); nt.links.new(v.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    alt = [s.material for s in ob.material_slots]
    for s in ob.material_slots: s.material = m
    P = backe(ob, 'EMIT', w, h) - 12
    for s, a in zip(ob.material_slots, alt): s.material = a
    return P
def nachmalen(name, P, col, val):
    """Was sich nicht aus Material und Form ergibt: Auslage des Automaten, Streifen der Palina, Algenrand, Spirale im Heu, Aushang"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    if name == 'automat':
        an = (y < -.293) & (y > -.345) & (np.abs(x) < .452) & (z > .895) & (z < 1.735); rng = np.random.default_rng(4); a = np.zeros(x.shape + (3,), np.float32) + (.62, .64, .66); a *= (.72 + .28 * glatt(.9, 1.72, z))[..., None]   # oben sitzt die Lampe
        for reihe in range(3):
            z0 = .97 + .255 * reihe
            for sp in range(10):
                x0 = -.395 + .0878 * sp; c = [(.5, .03, .03), (.02, .12, .4), (.05, .3, .1), (.7, .45, .03), (.55, .55, .55), (.02, .02, .02), (.35, .12, .02), (.05, .35, .5)][int(rng.random() * 8)]; hoch = .16 if rng.random() < .6 else .115; d = np.abs(x - x0); a *= (1 - .3 * np.exp(-((x - x0 - .012) / .036) ** 2) * ((z > z0 - .005) & (z < z0 + hoch + .012)))[..., None]; halb = np.where(z < z0 + hoch * .72, .03, .03 - .02 * glatt(z0 + hoch * .72, z0 + hoch * .95, z)); f = (d < halb) & (z > z0) & (z < z0 + hoch); sh = 1.15 - .75 * (d / .03) ** 2; a[f] = (np.array(c) * sh[..., None])[f]; e = f & (z > z0 + hoch * .3) & (z < z0 + hoch * .55); a[e] = (np.array((.7, .7, .68)) * sh[..., None] * (.6 if rng.random() < .5 else 1))[e]
                q = (np.abs(x - x0) < .026) & (np.abs(z - z0 + .025) < .01); a[q] = (.05, .25, .5) if rng.random() < .7 else (.55, .06, .04)
            a[(np.abs(z - z0 + .045) < .006)] = (.12, .12, .12)
        col[an] = a[an]; val[an] = (0, .12, 0); unten = (y < -.352) & (y > -.366) & (z < .7) & (z < .34 + .2 * np.sin((x + .5) * 3.3)); col[unten] *= .42
    if name == 'palina': s = ((np.arctan2(y, x) / (2 * PI) + z * 1.15) % 1) < .5; m = (z < 2.45) & s; val[m, 0] = 1; g = 1 - glatt(.0, .35, z); col[:] = col * (1 - g[..., None] * .85) + np.array((.03, .035, .015)) * g[..., None] * .85; val[..., 0] *= 1 - g
    if name == 'bricola': g = glatt(.75, .3, z); col[:] = col * (1 - .75 * g[..., None]) + np.array((.02, .025, .012)) * .75 * g[..., None]; w = glatt(1.95, 2.02, z); col[:] = col * (1 + .25 * w[..., None])
    if name == 'heuballen': r = np.hypot(y, z - .64); th = np.arctan2(z - .64, y); s = .5 + .5 * np.sin((r * 34 - th) * 1.0); m = (np.abs(x) > .575); col[m] = (col * (.62 + .45 * s[..., None]))[m]
    if name == 'haltestelle': m = (y < -.0) * 0 + (y > .5) & (y < .56) & (x > .89) & (x < 1.51) & (z > .84) & (z < 1.76); zeile = (np.floor((z - .84) / .028) % 2 == 0) & (np.abs(((x - .89) % .155) - .0775) < .055) & (z < 1.6); kopf = z > 1.64; col[m & zeile] = (.3, .3, .32); col[m & kopf] = (.04, .13, .3)
    if name == 'tafel':   # Fächer mit roter Sonne über Wellen, dazu Pflaumenblüten
        m = (np.abs(x) < .392) & (z > -1.442) & (z < -.278) & (np.abs(y) > .012); a = np.zeros(x.shape + (3,), np.float32) + (.40, .016, .014); x_ = x * np.where(y > 0, -1, 1)
        for reihe in range(7):   # Wellen: Halbkreise in versetzten Reihen, unten zuletzt
            zz = -1.12 - .055 * reihe; q = ((x_ + .07 * (reihe % 2) + 7) % .14) - .07; d = np.hypot(q, z - zz); w = (z >= zz) & (d < .07) | (z < zz) & (z > zz - .06); a[w] = (.70, .68, .60); a[w & (np.abs((d / .07 * 3) % 1 - .5) > .2) & (z >= zz)] = (.02, .07, .24)
        px, pz = x_, z + 1.06; r = np.hypot(px, pz); th = np.degrees(np.arctan2(pz, px)); f = (r > .1) & (r < .375) & (th > 18) & (th < 162); falte = .8 + .2 * np.sign(np.sin(np.radians(th * 22))); a[f] = (np.array((.74, .48, .10)) * falte[..., None])[f]; a[f & (r > .355)] = (.72, .70, .62); a[(np.hypot(px, pz - .24) < .082) & f] = (.50, .02, .015); a[(r <= .1) & (th > 18) & (th < 162) & (r > .015) & (np.abs((th % 24) - 12) < 6)] = (.10, .045, .02)
        for bx, bz, g in ((-.27, -.42, .075), (.25, -.40, .06), (.31, -.55, .042), (-.12, -.36, .045), (-.33, -.60, .04)):
            u, v = x_ - bx, z - bz; rr = np.hypot(u, v); w = np.arctan2(v, u); blatt = rr < g * (.62 + .38 * np.abs(np.cos(2.5 * w))); a[blatt] = (.80, .50, .55); a[rr < g * .2] = (.72, .45, .06)
        col[m] = a[m]; val[m, 0] = 0
    if name == 'briefkasten': m = (y < -.156) & (np.abs(x) < .13) & (z > .86) & (z < 1.04); col[m & (np.floor(z / .02) % 2 == 0) & (np.abs(x) < .1)] = (.4, .4, .4)

    if BUCH != 'moebel':   # Straßenstaub an Fahrzeugen und Ware, Regenläufer an Schildern und Markisen
        q = AU.rausch(x + y * .7, z, .3, 13); s = AU.rausch((x + y * .7) * 9, z * .5, .3, 17); hs = name.startswith(('schild', 'hoch', 'markise', 'plane')); D = .05 * q + .16 * np.clip(s - .45, 0, 1) if hs else np.clip(1 - z / .5, 0, 1) ** 1.5 * (.08 + .42 * q) + .03 * q; val[..., 1] = np.clip(val[..., 1] + D * .5, 0, 1); return D
    if name in BO.STUECKE: return BO.nachmalen(name, x, y, z, col, val, AU.rausch)
    # Straßenschmutz: unten am stärksten, dazu Schlieren von oben
    if name in ('automat', 'schaltkasten', 'briefkasten', 'hydrant', 'poller', 'amsterdammer', 'eimer', 'haltestelle', 'laterne_mast', 'laterne_alt', 'laterne_krone'):
        q = AU.rausch(x + y * .7, z, .3, 13); s = AU.rausch((x + y * .7) * 9, z * .5, .3, 17); hoch = .5 if name in ('automat', 'schaltkasten') else .3; D = np.clip(1 - z / hoch, 0, 1) ** 1.6 * (.12 + .6 * q) + (.03 + .22 * np.clip(s - .5, 0, 1) if name in ('automat', 'schaltkasten') else .04 * q); val[..., 1] = np.clip(val[..., 1] + D * .6, 0, 1); return D
    return None

namen = [n for n in ST.STUECKE if not NUR or n in NUR]; autos = [n for n in AU.AUTOS if not NUR or n in NUR]
# Platz im gemeinsamen Bild: hohe Felder zuerst, zeilenweise
GR_AUTO = sys.modules['moebel_verkehr'].GROESSE if BUCH == 'verkehr' else dict(auto_klein=1024, auto_kombi=1024, auto_hoch=1024)
F = [(n, ST.STUECKE[n][1], ST.STUECKE[n][2]) for n in namen] + [(n, GR_AUTO.get(n, 768), GR_AUTO.get(n, 768)) for n in autos] + [(n + '.fern', FERN, FERN) for n in namen]; F.sort(key=lambda f: (-f[2], -f[1])); BW = 4096 if not NUR else 2048; platz = {}; x = y = zh = 0
offen = []   # Lücken neben niedrigeren Feldern derselben Zeile: x, y, Breite, Höhe
for n, w, h in F:
    l = next((q for q in offen if q[2] >= w and q[3] >= h), None)
    if l: platz[n] = (l[0], l[1], w, h); offen.remove(l); offen += [q for q in ([l[0] + w, l[1], l[2] - w, h], [l[0], l[1] + h, l[2], l[3] - h]) if q[2] > 0 and q[3] > 0]; continue
    if x + w > BW: offen.append([x, y, BW - x, zh]) if BW > x else None; x = 0; y += zh; zh = 0
    if not zh: zh = h
    platz[n] = (x, y, w, h); offen += [[x, y + h, w, zh - h]] if zh > h else []; x += w
BH = int(math.ceil((y + zh) / 128) * 128); farbe = np.zeros((BH, BW, 4), np.float32); farbe[..., 3] = 1; werte = np.zeros((BH, BW, 3), np.float32); werte[..., 1] = .8; print('BILD', BW, BH, flush=True); netze = {}; schau = []
def lege(n, col, val, ao, staub=None):
    if not all(np.isfinite(q).all() for q in (col, val, ao)): raise SystemExit('FEHLER Bild von ' + n + ' enthält ungültige Zahlen')
    if float(col.max()) < .004 and float(val[..., 0].max()) < .5 or n in autos and float(val[..., 0].max()) < .5: raise SystemExit('FEHLER Bild von ' + n + ' ist leer')
    x, y, w, h = platz[n]; a = np.clip(ao[..., :1], 0, 1); c = np.clip(col, 0, 1) * (.74 + .26 * a); m = np.clip(val[..., :1], 0, 1); d = np.zeros_like(m) if staub is None else np.clip(staub, 0, .8)[..., None]; farbe[y:y + h, x:x + w, :3] = np.clip(srgb(c * (1 - m) * (1 - d) + np.array(AU.DRECK, np.float32) * d * (.6 + .4 * a)), 0, 1); farbe[y:y + h, x:x + w, 3:] = 1 - .75 * np.clip((c @ np.array((.2126, .7152, .0722), np.float32))[..., None], 0, 1) * m * (1 - d); werte[y:y + h, x:x + w, 0:1] = a; werte[y:y + h, x:x + w, 1:] = np.clip(val[..., 1:], 0, 1)
def uvum(ob, n):
    x, y, w, h = platz[n]; me = ob.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); uv[:, 0] = (x + uv[:, 0] * w) / BW; uv[:, 1] = (y + (1 - uv[:, 1]) * h) / BH; me.uv_layers.active.data.foreach_set('uv', uv.ravel())
def licht(n, wasser): grund.location.z = -30 if wasser else -.002; sc.cycles.samples = n

for n in namen:
    plan, w, h, teil = ST.STUECKE[n]; fass = []
    for fein in (True, False):
        ob = plan(fein).fertig(); ob.name = n
        if BUCH != 'moebel' and not fein and (nt_ := sum(len(p.vertices) - 2 for p in ob.data.polygons)) > (GR := 2200 if BUCH == 'kutsche' else 720 if BUCH == 'verkehr' else 460 if BUCH == 'moped' and not n.startswith(('mo_korb', 'mo_zwei', 'mo_kasten')) else 340): nur(ob); mo = ob.modifiers.new('d', 'DECIMATE'); mo.ratio = GR / nt_; mo.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); ob.data.attributes['orig'].data.foreach_set('value', np.zeros(len(ob.data.polygons), np.int32))   # nach dem Vereinfachen gibt es keine gleichen Teile mehr
        feld = n if fein else n + '.fern'; bw, bh = (w, h) if fein else (FERN, FERN); o = entfalte(ob, bw, bh, .004 if fein else .02)
        licht(1, False); col = backe(ob, 'DIFFUSE', bw, bh); val = backe(ob, 'EMIT', bw, bh); P = orte(ob, bw, bh); licht(64 if fein else 32, n in ('bricola', 'palina') or n in BO.STUECKE); ao = backe(ob, 'AO', bw, bh, 1); staub = nachmalen(n, P, col, val); lege(feld, col, val, ao, staub); uebertrage(ob, o); uvum(ob, feld); fass.append(ob); ob.hide_render = True
    q0 = fass[0 if teil else 1]; ob = q0.copy(); ob.data = q0.data.copy(); sc.collection.objects.link(ob); nur(ob)   # teil 0: Schilder und Markisen aus losen Flächen gingen beim Vereinfachen kaputt, dort gilt die ferne Fassung schon in der Mitte
    mo = ob.modifiers.new('d', 'DECIMATE'); mo.ratio = teil or 1; mo.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); ob.hide_render = True; netze[n] = [fass[0], ob, fass[1]]; print('STUECK', n, [sum(len(p.vertices) - 2 for p in q.data.polygons) for q in netze[n]], flush=True)
for n in autos:
    N = platz[n][2]; obs = [AU.bau(n, k) for k in range(3)]; ob = obs[0]; col, val, staub = AU.male(n, N); halb = ob.copy(); halb.scale.x = -1; sc.collection.objects.link(halb); 
    for q in obs[1:]: q.hide_render = True
    licht(64, False); ao = backe(ob, 'AO', N, N, 1); ao = sys.modules['moebel_verkehr'].hell(n, ao) if BUCH == 'verkehr' else ao; lege(n, col, val, ao, staub); bpy.data.objects.remove(halb)
    for q in obs:   # zweite Hälfte spiegeln, sie teilt sich das Bild
        bm = bmesh.new(); bm.from_mesh(q.data); g = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:]); vs = [e for e in g['geom'] if isinstance(e, bmesh.types.BMVert)]; fs = [e for e in g['geom'] if isinstance(e, bmesh.types.BMFace)]
        for v in vs: v.co.x *= -1
        bmesh.ops.reverse_faces(bm, faces=fs); bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-4], dist=1e-4); bm.to_mesh(q.data); bm.free(); BUCH == 'verkehr' and sys.modules['moebel_verkehr'].zusatz(n, q, obs.index(q)); q.data.set_sharp_from_angle(angle=math.radians(40)); uvum(q, n); q.hide_render = True
    netze[n] = obs; print('AUTO', n, [sum(len(p.vertices) - 2 for p in q.data.polygons) for q in obs], flush=True)

# ---------- Schreiben ----------
daten = bytearray(); buch = {}
for n, obs in netze.items():
    e = []
    for ob in obs:
        P, Nn, uv = netzdaten(ob); lo, hi = P.min(0), P.max(0); sp = np.maximum(hi - lo, 1e-6); q = np.zeros((len(P), 8), np.uint16); q[:, :3] = np.round((P - lo) / sp * 65535); q[:, 4:6] = np.round(np.clip(uv, 0, 1) * 65535); nn = np.zeros((len(P), 4), np.int8); nn[:, :3] = np.round(np.clip(Nn, -1, 1) * 127); q[:, 6:8] = nn.view(np.uint16).reshape(-1, 2); u, ix = np.unique(q, axis=0, return_inverse=True); ix = ix.reshape(-1).astype(np.uint16); assert len(u) < 65536
        v0 = len(daten); daten += u.tobytes(); i0 = len(daten); daten += ix.tobytes(); daten += b'\0' * (-len(daten) % 4); e.append(dict(v=v0, n=len(u), i=i0, m=len(ix), lo=[round(float(a), 4) for a in lo], hi=[round(float(a), 4) for a in hi]))
    buch[n] = e
# Erst alles unter einem anderen Namen schreiben, dann umbenennen, das Verzeichnis zuletzt: Wer die Welt gerade offen hat, bekommt nie eine halbe Datei
neben = lambda n: os.path.join(OUT, 'neu-' + n)
with open(neben(BUCH + '.bin'), 'wb') as d: d.write(daten)
L.write_webp(farbe, neben(BUCH + '.webp'), 86); L.write_webp(L.resize(werte, BW // 2, BH // 2), neben(BUCH + '.w.webp'), 84)
with open(neben(BUCH + '.json'), 'w', encoding='utf-8') as d: json.dump(dict(bytes=len(daten), gebaut='scripts/blender/moebel.py', lizenz='eigene Modelle; Texturen CC0 1.0' + ('; Menschen: Microsoft Rocketbox, MIT (siehe ../rocketbox-LICENSE.txt)' if BUCH in ('strasse', 'kutsche', 'moped') else ''), bild=[BW, BH], texturen=B.QUELLEN, netze=buch), d, ensure_ascii=False, separators=(',', ':'))
for n in (BUCH + e for e in ('.webp', '.w.webp', '.bin', '.json')): os.replace(neben(n), os.path.join(OUT, n))
# Räder zum Drehen, Unterboden, runde ferne Räder: gehört zum Bau dazu, ohne das stehen in der Welt alle Räder still. Scheitert es, scheitert der Bau
if BUCH in ('moebel', 'verkehr', 'moped'): import subprocess; subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'moebel-raeder.mjs'), os.path.abspath(OUT), BUCH], check=True)
print('FERTIG', len(daten), 'Byte Netze,', sum(e[0]['m'] for e in buch.values()) // 3, 'Dreiecke nah', flush=True)

# ---------- Vorschau ----------
if SCHAU:
    os.makedirs(SCHAU, exist_ok=True); grund.location.z = 0; pm = bpy.data.materials.new('schau'); pm.use_nodes = True; nt = pm.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(OUT, BUCH + '.webp')); v = nt.nodes.new('ShaderNodeTexImage'); v.image = bpy.data.images.load(os.path.join(OUT, BUCH + '.w.webp')); v.image.colorspace_settings.name = 'Non-Color'; s = nt.nodes.new('ShaderNodeSeparateColor'); mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; ad = nt.nodes.new('ShaderNodeMixRGB'); ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; aa = nt.nodes.new('ShaderNodeMixRGB'); aa.blend_type = 'MULTIPLY'; aa.inputs[0].default_value = .5; um = nt.nodes.new('ShaderNodeMath'); um.operation = 'SUBTRACT'; um.inputs[0].default_value = 1; ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 1 / .75; t.image.alpha_mode = 'CHANNEL_PACKED'; oi = nt.nodes.new('ShaderNodeObjectInfo')
    for a, c in ((v.outputs[0], s.inputs[0]), (t.outputs[1], um.inputs[1]), (um.outputs[0], ml.inputs[0]), (ml.outputs[0], mx.inputs[1]), (oi.outputs['Color'], mx.inputs[2]), (t.outputs[0], ad.inputs[1]), (mx.outputs[0], ad.inputs[2]), (ad.outputs[0], aa.inputs[1]), (s.outputs[0], aa.inputs[2]), (aa.outputs[0], b.inputs['Base Color']), (s.outputs[1], b.inputs['Roughness']), (s.outputs[2], b.inputs['Metallic'])): nt.links.new(a, c)
    uvm = nt.nodes.new('ShaderNodeUVMap'); ma = nt.nodes.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1, -1, 1); ma.inputs['Location'].default_value = (0, 1, 0); nt.links.new(uvm.outputs[0], ma.inputs[0]); nt.links.new(ma.outputs[0], t.inputs[0]); nt.links.new(ma.outputs[0], v.inputs[0])
    gm = bpy.data.materials.new('grund'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.32, .31, .3, 1); grund.data.materials.append(gm); grund.scale = (9, 9, 1)
    sky = welt.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'HOSEK_WILKIE' if 'HOSEK_WILKIE' in sky.bl_rna.properties['sky_type'].enum_items.keys() else sky.sky_type; sky.sun_direction = (.45, -.6, .66); welt.node_tree.links.new(sky.outputs[0], welt.node_tree.nodes['Background'].inputs[0]); welt.node_tree.nodes['Background'].inputs[1].default_value = .8
    so = bpy.data.objects.new('sonne', bpy.data.lights.new('sonne', 'SUN')); so.data.energy = 3.2; so.data.angle = .01; so.rotation_euler = Vector((.45, -.6, .66)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so); cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); sc.collection.objects.link(cam); sc.camera = cam; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1800, 900; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .5
    T0 = dict(hocker=(.02, .12, .5), lampions=(.55, .015, .01), zweige=(.55, .015, .01), laterne_krone=(.047, .018, .016), amsterdammer=(.078, .012, .013), haengelampe=(.023, .026, .027), lastenrad=(.024, .026, .03), rad_frei=(.009, .009, .01), laterne_alt=(.03, .06, .045), eimer=(.05, .09, .07), poller=(.03, .032, .035), bank=(.32, .19, .1), auto_klein=(.35, .02, .02), auto_kombi=(.3, .33, .36), auto_stufe=(.03, .06, .15), auto_hoch=(.09, .13, .1), boot_offen=(.03, .09, .22), boot_plane=(.35, .05, .03), boot_ruder=(.03, .07, .05), hausboot=(.1, .16, .13), transporter=(.9, .9, .9), kei=(.75, .8, .72), roller=(.5, .05, .04), rad=(.02, .05, .12), topf=(.7, .04, .06), kasten=(1, 1, 1), cafe=(.45, .04, .03), cafe_schirm=(.82, .76, .62), briefkasten=(.85, .5, .01), automat=(.75, .75, .75), stand=(.5, .05, .03), palina=(.05, .12, .4), hydrant=(.6, .04, .03))
    alle = namen + autos; gr = [['laterne_alt', 'laterne_krone', 'laterne_mast', 'laterne_holz', 'mast_beton', 'mast_trafo', 'mast_knaeuel', 'mast_holz', 'mast_dose'], ['bank', 'bank_stein', 'eimer', 'poller', 'amsterdammer', 'briefkasten', 'topf', 'kasten', 'tonkrug'], ['rad', 'rad_frei', 'lastenrad', 'roller', 'buegel', 'hydrant', 'schaltkasten', 'automat', 'kisten'], ['hocker', 'auslage', 'cafe', 'cafe_schirm', 'stand', 'haltestelle'], ['bricola', 'palina', 'brunnen', 'trog', 'wegkreuz', 'heuballen'], autos, list(BO.STUECKE), ['haengelampe', 'lampions', 'zweige', 'tafel']]
    if BUCH != 'moebel': gr = MS.GRUPPEN; T0.update(MS.TON)
    for gi, g in enumerate(gr):
        g = [n for n in g if n in alle]
        if not g: continue
        for fern in ((0, 1, 2) if gi in (2, 5) and not NUR or BUCH in ('kutsche', 'moped') else (0,)):
            x = 0; hoch = 0; zeig = []
            for n in g: ob = netze[n][fern].copy(); ob.data = ob.data.copy(); ob.data.materials.clear(); ob.data.materials.append(pm); ob.color = (*T0.get(n, (1, 1, 1)), 1); sc.collection.objects.link(ob); ob.hide_render = False; ob.hide_set(False); b0 = [min(v.co[k] for v in ob.data.vertices) for k in range(3)]; b1 = [max(v.co[k] for v in ob.data.vertices) for k in range(3)]; dr = math.radians(35 if n not in ('laterne_mast', 'automat', 'haltestelle', 'stand') else 20); br = (b1[0] - b0[0]) * math.cos(dr) + (b1[1] - b0[1]) * math.sin(dr); ob.rotation_euler.z = dr; x += br / 2 + .25; auf = 1. - b0[2] if n in ('haengelampe', 'lampions', 'zweige', 'tafel') else 0; b1[2] += auf; ob.location = (x, 0, auf); x += br / 2 + .15; hoch = max(hoch, b1[2]); zeig.append(ob)
            for ob in zeig: me = ob.data; me.uv_layers.active.data; 
            cam.data.lens = 50; ab = max(x * 50 / 36, hoch * 2 * 50 / 36) * 1.08; cam.location = (x / 2, -ab, max(1.6, hoch * .55)); cam.rotation_euler = (Vector((x / 2, 0, hoch * .45)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(SCHAU, f'gruppe{gi}_{fern}.png'); bpy.ops.render.render(write_still=True)
            for ob in zeig: bpy.data.objects.remove(ob)
print('ALLES FERTIG', flush=True)
