"""Planche d'expressions du visage (ARKit ou commandes), rendu ombré Workbench, vue de face (zoom bouche ou visage entier) et profil, sur une morphologie.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/render_face_arkit_board.py -- DOSSIER_DE_SORTIE --morph defaut|femme_jeune|homme_age --poses poses.json
          [--size 300] [--zoom mouth|face] [--profile] [--tag avant]

`poses.json` : {"etiquette": {"arkit": {"coefficient": valeur, ...}}  ou  {"pose": {commande: valeur, "_jaw": degrés, ...}}, ...} ; la première pose est rendue à part (neutre recommandé).
Sortie : `<tag>_<morphologie>_<etiquette>_face.png` (et `_profil.png` avec --profile). Assemblage : tools/assemble_face_arkit_board.py (Pillow, Python ordinaire).
Lecture seule sur l'extension."""
import json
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
from extension.animation import dental, face, skeleton  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(ARGS[0])
MORPH = ARGS[ARGS.index("--morph") + 1]
POSES = json.loads(Path(ARGS[ARGS.index("--poses") + 1]).read_text(encoding="utf-8-sig"))
SIZE = int(ARGS[ARGS.index("--size") + 1]) if "--size" in ARGS else 300
ZOOM = ARGS[ARGS.index("--zoom") + 1] if "--zoom" in ARGS else "mouth"
PROFILE = "--profile" in ARGS
TAG = ARGS[ARGS.index("--tag") + 1] if "--tag" in ARGS else "apres"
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
bpy.context.view_layer.update()

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = scene.render.resolution_y = SIZE
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_cavity = False
scene.world = scene.world or bpy.data.worlds.new("w")
scene.world.color = (1, 1, 1)
camera_data = bpy.data.cameras.new("cam")
camera_data.type = "ORTHO"
camera = bpy.data.objects.new("cam", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera

points = skeleton.cage_points(body)
jaw = np.load(skeleton.JAW_FILE, allow_pickle=False)
slit = np.concatenate([jaw["slit_upper"], jaw["slit_lower"]])
mouth = np.array([0.0, float(points[slit, 1].mean()), float(points[slit, 2].mean())])
head_top = float(points[:, 2].max())
face_centre = np.array([0.0, mouth[1], 0.5 * (mouth[2] + (head_top - 0.11))])
centre, scale = (mouth + np.array([0.0, 0.0, -0.005]), 0.16) if ZOOM == "mouth" else (face_centre, 0.27)
camera_data.ortho_scale = scale


def shoot(label, view):
    direction = Vector((0.0, -1.0, 0.0)) if view == "face" else Vector((1.0, 0.0, 0.0))
    camera.location = Vector(centre) + direction * 3.0
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{TAG}_{MORPH}_{label}_{view}.png")
    bpy.ops.render.render(write_still=True)


for label, spec in POSES.items():
    pose = face.arkit_to_pose(spec["arkit"]) if "arkit" in spec else dict(spec["pose"])
    face.apply_pose(body, {"_gaze": [0.0, 0.0], "_gaze_L": [0.0, 0.0], "_gaze_R": [0.0, 0.0], **pose})  # le regard est remis droit entre deux poses (une clé absente ne touche pas aux yeux)
    bpy.context.view_layer.update()
    shoot(label, "face")
    if PROFILE:
        shoot(label, "profil")
face.apply_pose(body, {})
print("PLANCHE", MORPH, TAG, len(POSES), "ok")
