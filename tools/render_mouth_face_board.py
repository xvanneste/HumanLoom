"""Vues de face de la bouche (lot visage, petites ouvertures) : mâchoire à 0/5/10/15/20/30°, rendu ombré Workbench (cage subdivisée, dents, gencives et langue), pour une morphologie.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/render_mouth_face_board.py -- DOSSIER_DE_SORTIE --morph defaut|femme_jeune|homme_age [--tag avant] [--jaw POIDS.npz] [--size 360]

Sortie : `<tag>_<morph>_<angle>.png`. Lecture seule sur l'extension (`--jaw` remplace le fichier de poids de mâchoire EN MÉMOIRE, pour comparer un essai à l'état livré).
Assemblage : tools/assemble_mouth_face_board.py (Pillow)."""
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import skeleton  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(ARGS[0])
MORPH = ARGS[ARGS.index("--morph") + 1]
TAG = ARGS[ARGS.index("--tag") + 1] if "--tag" in ARGS else "apres"
SIZE = int(ARGS[ARGS.index("--size") + 1]) if "--size" in ARGS else 360
if "--jaw" in ARGS:
    skeleton.JAW_FILE = Path(ARGS[ARGS.index("--jaw") + 1])
ANGLES = (0, 5, 10, 15, 20, 30)
MORPHS = {"defaut": {}, "femme_jeune": {"sex": 1.0, "age": 1.0}, "homme_age": {"sex": 0.0, "age": 3.0}}
OUT.mkdir(parents=True, exist_ok=True)
addon.register()
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.ops.humanloom.create()
body = bpy.context.object
for name, value in MORPHS[MORPH].items():
    human.set_value(body, name, value)
rig = skeleton.install(body)
slit = np.load(skeleton.JAW_FILE, allow_pickle=False)
points = skeleton.cage_points(body)
ids = np.concatenate([slit["slit_upper"], slit["slit_lower"]])
centre = body.matrix_world @ Vector(points[ids].mean(0).tolist())

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = SIZE
scene.render.resolution_y = int(SIZE * 0.75)
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "OBJECT"
scene.display.shading.show_cavity = False
body.color = (0.78, 0.66, 0.58, 1.0)
scene.world = scene.world or bpy.data.worlds.new("w")
scene.world.color = (1, 1, 1)
camera_data = bpy.data.cameras.new("cam")
camera_data.type = "ORTHO"
camera_data.ortho_scale = 0.11
camera = bpy.data.objects.new("cam", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = (centre.x, centre.y - 1.0, centre.z - 0.012)
camera.rotation_euler = (math.radians(90.0), 0.0, 0.0)  # regarde vers +y (le visage regarde vers −y)
for angle in ANGLES:
    skeleton.open_jaw(body, angle)
    human.touch(body)
    bpy.context.view_layer.update()
    scene.render.filepath = str(OUT / f"{TAG}_{MORPH}_{angle}.png")
    bpy.ops.render.render(write_still=True)
skeleton.open_jaw(body, 0)
print("VUES_BOUCHE", TAG, MORPH, "ok")
