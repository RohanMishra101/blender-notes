"""Barrel step 5: three metal bands, centered on the heights where the planks bend."""
import bpy, bmesh, math, sys
OUT = sys.argv[-1]
HEIGHT, OUTSIDE, INSIDE = .075, .02, .01                      # sticks out 2 cm, and goes 1 cm into the planks
mine = bpy.data.collections['my_barrel']; half = math.pi / 12
rings = {}
for v in bpy.data.meshes['body'].vertices: rings[round(v.co.z, 4)] = v.co.xy.length * math.cos(half)
rings = sorted(rings.items())
def side(z):                                                  # center to the middle of a flat side at this height
    for (z0, a), (z1, b) in zip(rings, rings[1:]):
        if z0 <= z <= z1: return a + (b - a)*(z - z0)/(z1 - z0)
for name, (c, _) in zip(('band_bottom', 'band_middle', 'band_top'), rings[1:4]):
    z0, z1 = c - HEIGHT/2, c + HEIGHT/2; v = []
    for z, extra in ((z0, -INSIDE), (z0, OUTSIDE), (z1, OUTSIDE), (z1, -INSIDE)):
        r = (side(z) + extra) / math.cos(half)
        v += [(r*math.cos(math.radians(-75 + 30*k)), r*math.sin(math.radians(-75 + 30*k)), z) for k in range(12)]
    f = [(i*12 + k, i*12 + (k+1) % 12, (i+1) % 4*12 + (k+1) % 12, (i+1) % 4*12 + k) for i in range(4) for k in range(12)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(bpy.data.materials['metal'])
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    mine.objects.link(bpy.data.objects.new(name, me))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
