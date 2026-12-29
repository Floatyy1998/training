# Schnelle Ansichten der Form (ohne Texturen): blender -b --factory-startup -P elefant_schau.py -- <elefant|giraffe> <Ordner> <Voxel in m> [Ansichten]
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, importlib, math
from elefant_lib import *
from mathutils import Vector
art, out, v = args()[:3]; views = args()[3].split(',') if len(args()) > 3 else ['seite', 'vorn', 'schraeg', 'hinten']; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); M = importlib.import_module(art + '_form'); t = time.time(); f = M.form(); kopf = all(a.startswith('kopf') for a in views) and hasattr(M, 'KOPFKASTEN'); P, Q = gitter(f, *(M.KOPFKASTEN if kopf else M.KASTEN), float(v)); print('Netz', len(P), len(Q), round(time.time() - t, 1), 's')
ob = netz('k', P, Q); ob.data.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); n = np.zeros(len(Q) * 3); ob.data.polygons.foreach_get('normal', n); c = np.zeros(len(Q) * 3); ob.data.polygons.foreach_get('center', c)
print('Hülle', P.min(0).round(3), P.max(0).round(3)); vol = (n.reshape(-1, 3) * c.reshape(-1, 3)).sum(); print('Normalen', 'außen' if vol > 0 else 'INNEN')
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; ob.color = (.62, .58, .54, 1); sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = False; sc.display.render_aa = '8'
for e in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=M.AUGE_R, location=(M.AUGE[0] * e, -M.AUGE[1], M.AUGE[2])); bpy.context.object.color = (.05, .03, .02, 1); bpy.ops.object.shade_smooth()
w = bpy.data.worlds.new('w'); sc.world = w; sh.background_type = 'WORLD'; w.color = (.35, .38, .42); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
H = 3.1 if art == 'elefant' else 4.8; K = {'seite': ((9 * 1.6, 0, H * .5), (0, 0, H * .5), H * 1.75), 'vorn': ((0, -14, H * .55), (0, 0, H * .5), H * 1.3), 'schraeg': ((8, -10, H * .75), (0, 0, H * .5), H * 1.6), 'hinten': ((-6, 11, H * .7), (0, 0, H * .5), H * 1.5), 'oben': ((0, -.01, 14), (0, 0, 0), H * 1.8)}
if hasattr(M, 'NAH'): K.update(M.NAH)
for a in views:
    p, z, s = K[a]; cam.location = p; cam.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.type = 'ORTHO'; cam.data.ortho_scale = s; sc.render.resolution_x, sc.render.resolution_y = 1100, 900; sc.render.filepath = f'{out}/{art}-{a}.png'; bpy.ops.render.render(write_still=True)
print('FERTIG', round(time.time() - t, 1), 's')
