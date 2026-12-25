"""Barrel step 7: a bolt on the front of each band, and at the back a lapped band end with two bolts."""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
OUT = sys.argv[-1]
mine = bpy.data.collections['my_barrel']; half = math.pi / 12
JOINT_THICK, SINK = .012, .004                                # metal parts go 4 mm into what they sit on
def finish(me):
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()

steel = bpy.data.materials['metal'].copy(); steel.name = 'metal_light'; steel.diffuse_color = (.17, .18, .2, 1)
next(n for n in steel.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.17, .18, .2, 1)
# One bolt mesh, used by all nine bolts: edit one and all of them change. Its Z axis points out of the metal.
v = [(r*math.cos(math.radians(60*i + 30)), r*math.sin(math.radians(60*i + 30)), h) for r, h in ((.021, -SINK), (.021, .009), (.012, .016)) for i in range(6)]
f = [tuple(range(6)), tuple(range(12, 18))] + [(l*6 + i, l*6 + (i+1) % 6, l*6 + 6 + (i+1) % 6, l*6 + 6 + i) for l in (0, 1) for i in range(6)]
bolt = bpy.data.meshes.new('bolt'); bolt.from_pydata(v, [], f); bolt.materials.append(steel); finish(bolt)

for pos in ('top', 'middle', 'bottom'):
    vs = [q.co for q in bpy.data.objects['band_' + pos].data.vertices]
    z0, z1 = min(q.z for q in vs), max(q.z for q in vs); c, h = (z0 + z1)/2, z1 - z0
    r0, r1 = (max(q.xy.length for q in vs if abs(q.z - z) < 1e-4)*math.cos(half) for z in (z0, z1))
    lean = (r1 - r0)/h                                        # the band's face leans with the barrel's curve
    def on_face(d, t, x, z, out=0): return d*(r0 + (z - z0)*lean) + t*x + Vector((0, 0, z)) + (d - Vector((0, 0, lean))).normalized()*out
    def add_bolt(name, d, t, x, out):
        n = (d - Vector((0, 0, lean))).normalized(); o = bpy.data.objects.new(name, bolt); mine.objects.link(o)
        o.matrix_world = Matrix.Translation(on_face(d, t, x, c, out)) @ Matrix((t, n.cross(t), n)).transposed().to_4x4()
    front, back = Vector((0, -1, 0)), Vector((0, 1, 0))
    add_bolt(f'bolt_{pos}_front', front, Vector((1, 0, 0)), 0, 0)
    t = Vector((-1, 0, 0)); w = (r0 + r1)/2*math.tan(half)*.94; k = h/2 - .004
    shape = ((-w, -k), (w*.86, -k), (w, -h/4), (w, h/4), (w*.86, k), (-w, k))
    v = [on_face(back, t, x, c + z, out) for out in (-SINK, JOINT_THICK) for x, z in shape]
    me = bpy.data.meshes.new('joint_' + pos); me.from_pydata(v, [], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i+1) % 6, 6 + (i+1) % 6, 6 + i) for i in range(6)])
    me.materials.append(bpy.data.materials['metal']); finish(me); mine.objects.link(bpy.data.objects.new(me.name, me))
    for i, x in enumerate((-.045, .045)): add_bolt(f'bolt_{pos}_back_{i+1}', back, t, x, JOINT_THICK)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
