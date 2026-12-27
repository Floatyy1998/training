# Bewegungen der Figuren (Stehen, Gehen, Laufen) aus den Aufnahmen der Rocketbox-Sammlung (MIT).
# Geschrieben wird je Knochen, wie er gegenüber der Ruhelage der Figur im Raum gedreht ist (Achsen wie in der Seite: y oben, z vorn).
# Daraus rechnet die Seite beim Laden die Gelenkdrehungen, gleich wie die Knochen im Modell liegen.
# Aufruf: blender -b --factory-startup -P people_moves.py -- <Figur.fbx> <aus.json> Idle=<fbx>[|Bilder je Sekunde] Walk=<fbx> Run=<fbx>
import bpy, sys, os, json, math
from mathutils import Quaternion, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_lib as L

fig, out = L.args()[:2]; items = L.args()[2:]
r4 = lambda x: round(float(x), 4)
gq = lambda q: [r4(q.x), r4(q.z), r4(-q.y), r4(q.w)]   # Drehung aus Blender (z oben) in die Achsen der Seite (y oben)
gp = lambda p: [r4(p.x), r4(p.z), r4(-p.y)]

def armature(path, anim):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, use_anim=anim, ignore_leaf_bones=False)
    return next(o for o in bpy.data.objects if o not in old and o.type == 'ARMATURE')

# Ruhelage der Figur: Drehung jedes Knochens im Raum
L.reset(); arm = armature(fig, False); bpy.context.view_layer.update()
rest = {L.bone_name(b.name): (arm.matrix_world @ b.matrix_local).to_quaternion() for b in arm.data.bones if not any(k in b.name for k in L.FACE)}
rest['Hips'] = arm.matrix_world.to_quaternion(); hips0 = arm.matrix_world.translation.copy()
res = {'hips': gp(hips0), 'clips': {}}

for it in items:
    name, spec = it.split('='); path, hz = (spec.split('|') + ['30'])[:2]; hz = float(hz)
    L.reset(); a = armature(path, True); sc = bpy.context.scene; act = a.animation_data.action; f0, f1 = act.frame_range; fps = sc.render.fps / sc.render.fps_base
    dur = (f1 - f0) / fps; n = max(2, int(round(dur * hz)) + 1); ts = [dur * i / (n - 1) for i in range(n)]
    hb = lambda nm: a.matrix_world @ a.data.bones[nm].head_local
    if name == 'Run' or 'leg' not in res: res['leg'] = r4((hb('Bip01 L Calf') - hb('Bip01 L Thigh')).length + (hb('Bip01 L Foot') - hb('Bip01 L Calf')).length)
    bones = [(L.bone_name(p.name), p) for p in a.pose.bones if L.bone_name(p.name) in rest]
    d = {nm: [] for nm, _ in bones}; d['Hips'] = []; hips = []
    for t in ts:
        f = f0 + t * fps; sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update(); mw = a.matrix_world
        for nm, p in bones: d[nm].append((mw @ p.matrix).to_quaternion() @ rest[nm].inverted())
        d['Hips'].append(mw.to_quaternion() @ rest['Hips'].inverted()); hips.append(mw.translation.copy())
    # Vorwärtsbewegung herausnehmen (vorn ist in Blender -y): die Figur läuft auf der Stelle, das Tempo der Aufnahme wird gemerkt
    v = -(hips[-1].y - hips[0].y) / dur; v = v if abs(v) > .2 else 0.; x0, y0 = hips[0].x, hips[0].y
    hips = [Vector((p.x - x0, p.y - y0 + v * t, p.z)) for p, t in zip(hips, ts)]
    # Schleife schließen: weicht das Ende vom Anfang ab, wird der Anfang angehängt
    gap = max(d[nm][0].rotation_difference(d[nm][-1]).angle for nm in d)
    if gap > .02:
        ts.append(ts[-1] + ts[1] - ts[0]); hips.append(hips[0].copy())
        for nm in d: d[nm].append(d[nm][0].copy())
    clip = {'dur': r4(ts[-1]), 'v': r4(v), 't': [r4(t) for t in ts], 'hips': [x for p in hips for x in gp(p)], 'd': {}}
    for nm, qs in d.items():
        # Vorzeichen stetig halten und Knochen, die sich nicht bewegen, auf einen Wert kürzen
        for i in range(1, len(qs)):
            if qs[i].dot(qs[i - 1]) < 0: qs[i].negate()
        still = max(qs[0].rotation_difference(q).angle for q in qs) < .004
        clip['d'][nm] = [x for q in (qs[:1] if still else qs) for x in gq(q)]
    res['clips'][name] = clip
    print('BEWEGUNG', name, 'Dauer', clip['dur'], 'Tempo', clip['v'], 'Schritte', len(ts), 'Knochen', len(d), 'bewegt', sum(1 for x in clip['d'].values() if len(x) > 4), 'Lücke am Ende', round(gap, 3), 'Becken', [round(max(getattr(p, k) for p in hips) - min(getattr(p, k) for p in hips), 3) for k in 'xyz'], 'Höhe', round(hips[0].z, 3))
json.dump(res, open(out, 'w'), separators=(',', ':'))
print('FERTIG', os.path.basename(out), round(os.path.getsize(out) / 1024), 'KB', 'Beinlänge', res['leg'], 'Becken', res['hips'])
