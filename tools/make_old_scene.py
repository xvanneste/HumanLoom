"""Produit une scène « ancienne » (groupe « HL Human » à 77 entrées, rig version 2, dents) avec une ANCIENNE version de l'extension, pour tools/validate_face_old_scene.py.

  git archive 7ff9dcb extension tools | tar -x -C DOSSIER_ANCIEN
  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/make_old_scene.py -- DOSSIER_ANCIEN SCENE.blend"""
import sys
from pathlib import Path

import bpy

ARGS = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, str(Path(ARGS[0]).resolve()))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import skeleton  # noqa: E402

addon.register()
bpy.ops.humanloom.create()
body = bpy.context.object
human.set_value(body, "age", 1.0)
skeleton.install(body)
human.set_value(body, "smile_duchenne", 0.5)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(ARGS[1]).resolve()))
print("OLD_SCENE_OK", len(human.sockets()))
