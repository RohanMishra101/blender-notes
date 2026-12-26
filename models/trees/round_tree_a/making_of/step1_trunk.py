"""Round tree A, step 1: the trunk, taken from the approved drawing, with the drawings placed around it as pictures.
blender -b --factory-startup --python step1_trunk.py -- TREE_FOLDER OUT.blend"""
import bpy, bmesh, math, os, sys
sys.dont_write_bytecode = True
ROOT, OUT = [os.path.abspath(p) for p in sys.argv[-2:]]; sys.path.insert(0, os.path.join(ROOT, 'making_of')); from design import build
V, F, part, tone, marks, names = build()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'METERS'; q = math.pi/2
def coll(name, parent, color): c = bpy.data.collections.new(name); parent.children.link(c); c.color_tag = color; return c
mine = coll('round_tree_a', sc.collection, 'COLOR_04'); ref = coll('references', sc.collection, 'COLOR_05')
# The straight drawings show 5 m of space around the middle of the tree, so at this size they are exactly real size.
SHOWN = 5.0; CX, CY, H = float(V[:, 0].max()+V[:, 0].min())/2, float(V[:, 1].max()+V[:, 1].min())/2, float(V[:, 2].max())
for k, loc, rot in (('front', (CX, 4, H/2), (q, 0, 0)), ('back', (CX, -4, H/2), (q, 0, 2*q)), ('right', (-4, CY, H/2), (q, 0, q)), ('left', (4, CY, H/2), (q, 0, -q)), ('top', (CX, CY, -.05), (0, 0, 0))):
    e = bpy.data.objects.new('ref_'+k, None); ref.objects.link(e); e.empty_display_type = 'IMAGE'; e.data = bpy.data.images.load(os.path.join(ROOT, 'references', f'round_tree_a_{k}.jpg'))
    e.empty_display_size = SHOWN; e.empty_image_offset = (-.5, -.5); e.location = loc; e.rotation_euler = rot; e.hide_select = True; e.empty_image_side = 'FRONT'; e.show_empty_image_perspective = False; e.show_empty_image_only_axis_aligned = True
wood = bpy.data.materials.new('wood'); b = next(x for x in wood.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.19, .075, .04, 1); b.inputs['Roughness'].default_value = .85; wood.diffuse_color = (.19, .075, .04, 1)
# four rings of 7 points: wide foot, then it narrows quickly, then slowly
fs = [f for f, p in zip(F, part) if names[p] == 'trunk']; bm = bmesh.new(); vs = {i: bm.verts.new(V[i]) for f in fs for i in f}
for f in fs: bm.faces.new([vs[i] for i in f])
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('trunk'); bm.to_mesh(me); bm.free(); me.shade_flat(); me.materials.append(wood)
o = bpy.data.objects.new('trunk', me); mine.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
rings = {}
for v in me.vertices: rings.setdefault(min((0, .35, 1.1, 2.3), key=lambda z: abs(z-v.co.z)), []).append(v.co)
for z, c in sorted(rings.items()): print('RING', z, len(c), [round(max(p[a] for p in c)-min(p[a] for p in c), 2) for a in (0, 1)])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
for im in bpy.data.images:
    if im.filepath: im.filepath = bpy.path.relpath(os.path.join(ROOT, 'references', os.path.basename(im.filepath)), start=ROOT)
bpy.ops.wm.save_mainfile()
