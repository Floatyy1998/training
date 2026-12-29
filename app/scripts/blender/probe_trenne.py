# Prüft rampe.trenne: neue Punkte müssen alle Werte ihres Vorbilds tragen, Werte je Ecke und je Fläche bleiben.
# Aufruf:  blender -b --factory-startup -P probe_trenne.py
import os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rampe

bpy.ops.mesh.primitive_cube_add(size=2)
me = bpy.context.object.data
co = np.empty(24, np.float32)
me.vertices.foreach_get('co', co)
me.vertices.foreach_set('co', co + 5)          # kein Ort ist null: ein verlorener Wert fällt auf
me.update()
for p in me.polygons:
    p.use_smooth = False
ort = lambda: np.array([v.co for v in me.vertices], np.float32)
an = lambda: np.array([l.vertex_index for l in me.loops])
co, vi = ort(), an()
zahl = np.rint(co @ [1, 10, 100]).astype(np.int32)                   # je Punkt eine eigene ganze Zahl
me.attributes.new('lokal', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co.ravel())
me.attributes.new('nummer', 'INT', 'POINT').data.foreach_set('value', zahl)
me.attributes.new('ton', 'BYTE_COLOR', 'POINT').data.foreach_set('color', np.column_stack((co > 5, np.ones(8))).astype(np.float32).ravel())
me.attributes.new('schalter', 'BOOLEAN', 'POINT').data.foreach_set('value', co[:, 0] > 5)
me.attributes.new('ecke', 'FLOAT', 'CORNER').data.foreach_set('value', np.arange(24, dtype=np.float32))
me.attributes.new('flaeche', 'INT', 'FACE').data.foreach_set('value', np.arange(6, dtype=np.int32) + 1)
k = rampe.trenne(me)
co, vi = ort(), an()
A = {n: me.attributes[n].data for n in ('lokal', 'nummer', 'ton', 'schalter', 'ecke', 'flaeche')}
soll = np.rint(co @ [1, 10, 100]).astype(int)
fehler = {
    'lokal': sum(np.abs(np.array(A['lokal'][v].vector) - co[v]).max() > 1e-4 for v in vi),
    'nummer': sum(A['nummer'][v].value != soll[v] for v in vi),
    'ton': sum(np.abs(np.array(A['ton'][v].color)[:3] - (co[v] > 5)).max() > .01 for v in vi),
    'schalter': sum(A['schalter'][v].value != (co[v, 0] > 5) for v in vi),
    'ecke': sum(A['ecke'][i].value != i for i in range(24)),
    'flaeche': sum(A['flaeche'][i].value != i + 1 for i in range(6)),
}
gut = k == 16 and len(me.vertices) == 24 and not any(fehler.values())
print('PROBE', 'gut' if gut else 'FALSCH', 'neue Punkte', k, 'von 24 Ecken falsch:', {n: int(v) for n, v in fehler.items()})
sys.exit(0 if gut else 1)
