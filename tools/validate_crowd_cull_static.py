"""Masquage statique par gestionnaire d'image (point 6) : mêmes états de visibilité que les clés animées, aucune clé `hide_viewport`, nettoyage par `uncull`, rechargement du fichier.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_cull_static.py"""
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import crowd  # noqa: E402
from bpy_extras.anim_utils import action_get_channelbag_for_slot  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
spec = crowd.default_spec(8, 3)
spec.update(rig=False, frames=40)
crowd.generate(bpy.context, spec)
scene.frame_start, scene.frame_end = 1, 40
camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 60.0
camera.location = (-9.0, -6.0, 1.7)
camera.rotation_euler = (np.radians(90), 0.0, np.radians(-55))
bpy.context.view_layer.update()
bodies = crowd.members_of(scene)


def states():
    rows = []
    for frame in range(1, 41):
        scene.frame_set(frame)
        rows.append([bool(b.hide_viewport) for b in bodies])
    return np.array(rows)


def viewport_curves():
    count = 0
    for b in bodies:
        for obj in crowd._body_family(b):
            ad = obj.animation_data
            if ad and ad.action:
                bag = action_get_channelbag_for_slot(ad.action, ad.action_slot)
                if bag:
                    count += sum(1 for c in bag.fcurves if c.data_path == "hide_viewport")
    return count


crowd.cull(scene, camera)
keyed = states()
check("fixture : une partie masquee, une partie visible", 0 < keyed.mean() < 1, f"{keyed.mean():.2f}")
check("cles : courbes hide_viewport presentes", viewport_curves() > 0)
crowd.uncull(scene)
summary = crowd.cull(scene, camera, static_viewport=True)
static = states()
check("STATIQUE : aucune courbe hide_viewport", viewport_curves() == 0, str(viewport_curves()))
check("STATIQUE : table dans la scene et gestionnaire installe", crowd.CULL_STATIC_KEY in scene and crowd._static_cull_handler in bpy.app.handlers.frame_change_pre)
check("STATIQUE : memes etats de visibilite que les cles, image par image", bool((static == keyed).all()), f"{int((static != keyed).sum())} ecarts / {static.size}")
check("STATIQUE : hide_render garde ses cles (rendu)", any(c.data_path == "hide_render" for b in bodies for c in action_get_channelbag_for_slot(b.animation_data.action, b.animation_data.action_slot).fcurves) )
path = str(Path(tempfile.mkdtemp(prefix="hl_cullstat_")) / "foule.blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
scene = bpy.context.scene
bodies = crowd.members_of(scene)
check("rechargement : gestionnaire toujours actif", crowd._static_cull_handler in bpy.app.handlers.frame_change_pre)
reloaded = states()
check("rechargement : memes etats", bool((reloaded == keyed).all()))
removed = crowd.uncull(scene)
scene.frame_set(10)
check("uncull : table retiree et tout visible", crowd.CULL_STATIC_KEY not in scene and not any(b.hide_viewport for b in bodies))
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
