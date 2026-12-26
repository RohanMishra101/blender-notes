"""Round tree A, step 11: colors, cracks and leaf strokes.
blender -b --factory-startup IN.blend --python step11_paint.py -- MAKING_OF_FOLDER OUT.blend    (images go to textures/ beside OUT.blend)"""
import bpy, sys, os
sys.dont_write_bytecode = True; HERE, OUT = sys.argv[sys.argv.index('--')+1:]; sys.path.insert(0, HERE); from tree_paint import paint
paint(bpy.data.objects['round_tree_a'], list(bpy.context.scene['part_names']), 2048, os.path.join(os.path.dirname(OUT), 'textures'), 'round_tree_a'); bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False)
