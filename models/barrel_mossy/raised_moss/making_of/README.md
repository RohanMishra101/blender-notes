# How the moss was made

The moss keeps the look of the first painted version, with a little more of it, raised about half a centimeter.
Run in this order, with the settings used for the final version (`<folder>` holds `dump.json` and `tri.npz`, the barrel's UVs and shape):

```
AMT=.63 PAL=4C6425,66842F,7A943B python step1_moss_map.py <folder> F
python step2_thickness.py <folder> .006
blender -b barrel.blend --python step3_moss_mesh.py -- <folder> 9000
blender -b <folder>/moss.blend --python step4_moss_textures.py -- <folder> 4C6425,66842F,7A943B
python step5_fill_gaps.py <folder>
```

- `AMT`: how little moss. The first painted version was .68, so lower means more.
- `.006`: thickness in meters.
- The three colors are the dark, middle and light green.
