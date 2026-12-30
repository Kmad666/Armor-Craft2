# Armor Craft: fresh start

Rebuilt from the ground up. Step 1 is the figure the armour will be made for: a heroically proportioned man, 1.90 m tall.

- `model/hero.glb`: game model, about 120k triangles. `model/hero.blend`: full-detail sculpt. `model/hero.json`: measurements and joint positions.
- `index.html`: 3D viewer (serve the folder with any static web server).
- `figure/recipe.py`: proportions, every one a number. `figure/sculpt.py`: muscle definition, drawn as brush strokes. `figure/build.py`: pose.

## Rebuild

    pip install bpy numpy scipy pillow
    git clone --depth 1 https://github.com/makehumancommunity/makehuman
    python3 figure/export.py model          # or: python3 figure/preview.py test full upper face

## Credit

The base anatomy, shape targets and skeleton are from the [MakeHuman](https://github.com/makehumancommunity/makehuman) assets, released as CC0 (public domain).

The previous project is on `main`.
