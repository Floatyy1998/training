# Prüft rampe.stirnen_aufhellen: das Ende einer Stufe wird höchstens so dunkel wie 0,75-mal der Tritt, große und hohe Flächen bleiben.
# Aufruf:  blender -b --factory-startup -P probe_stirn.py
import os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe

N = 256


def quader(b, t, h, unten):
    """Quader, jede Fläche mit eigenem Feld im Bild; gibt Netz und die Felder je Fläche zurück"""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    me = o.data
    for v in me.vertices:
        v.co = (v.co.x * b, v.co.y * t, unten + (v.co.z + .5) * h)
    me.update()
    felder = []
    for p in me.polygons:
        x, y = (p.index % 3) * 80 + 8, (p.index // 3) * 80 + 8
        for l, (u, v) in zip(p.loop_indices, ((0, 0), (64, 0), (64, 64), (0, 64))):
            me.uv_layers.active.data[l].uv = ((x + u) / N, (y + v) / N)
        felder.append((p.normal.copy(), p.area, slice(y + 1, y + 63), slice(x + 1, x + 63)))
    return o, felder


farbe = lambda ao: .45 + .55 * ao
gut = True
for name, masse, erwartet in (('Schwelle', (1.1, .35, .15, 0), 2), ('Wandstück', (1.1, .35, 1.8, 0), 0), ('Sims oben', (1.1, .35, .15, 2.5), 0)):
    o, felder = quader(*masse)
    ao = np.zeros((N, N, 4), np.float32)
    for n, _, y, x in felder:
        ao[y, x, 3] = 1
        ao[y, x, :3] = .95 if n.z > .9 else np.linspace(.1, .3, 62)[None, :, None]
    vor = ao.copy()
    zahl = rampe.stirnen_aufhellen(ao, [o])
    for n, fl, y, x in felder:
        klein = erwartet and abs(n.z) < .3 and fl < .1
        wert = farbe(ao[y, x, 0]).min() / farbe(.95)
        if klein:
            gut &= wert >= .749 and ao[y, x, 0].max() > ao[y, x, 0].min() + .05      # hell genug, Verlauf noch da
        else:
            gut &= np.array_equal(ao[y, x], vor[y, x])
        if abs(n.x) > .9 and n.x > 0:
            print('PROBE', name, 'Stirn zu Tritt vorher %.2f nachher %.2f' % (farbe(vor[y, x, 0]).min() / farbe(.95), wert))
    gut &= zahl == erwartet
print('PROBE', 'gut' if gut else 'FALSCH')
sys.exit(0 if gut else 1)
