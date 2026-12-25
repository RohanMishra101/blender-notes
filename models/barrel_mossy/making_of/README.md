# How the mossy barrel was made

It is the finished barrel with another set of images. The moss and rust are painted into the images, so there are no extra triangles.
The scripts are in `models/barrel/making_of`:

```
python step10_paint.py <folder> F
blender -b barrel.blend --python step12_even_uvs.py -- <folder> <folder>/even.blend
blender -b <folder>/even.blend --python step11_bake.py -- <folder> F mossy
```

A version with real, raised moss is kept in `../raised_moss`.
