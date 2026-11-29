"""Cycle de vie de l'aperçu de retargeting (audit ANI-023) : changement de fichier, rig supprimé, désactivation de l'extension pendant un aperçu : aucune exception, état restauré ou oublié proprement.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_preview_lifecycle.py"""
import sys
import tempfile
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import retarget_bpy, retarget_ui, skeleton, ui  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def fresh_preview():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.ops.humanloom.create()
    rig = skeleton.install(bpy.context.object, correctives=False)
    action = bpy.data.actions.new("aperçu test")
    retarget_ui._preview.start(rig, action)
    return rig, action


rig, action = fresh_preview()
check("ANI-023 depart : apercu actif", retarget_ui._preview.saved is not None and rig.animation_data.action == action)
ui._stop_thumbnail_tasks()
check("ANI-023 avant changement de fichier : apercu termine et etat restaure", retarget_ui._preview.saved is None and (rig.animation_data is None or rig.animation_data.action != action))
rig, action = fresh_preview()
bpy.data.objects.remove(rig, do_unlink=True)  # le rig disparaît pendant l'aperçu (suppression, annulation)
try:
    result = retarget_ui._preview.stop()
    ok = result is False and retarget_ui._preview.saved is None
except Exception as error:  # noqa: BLE001
    ok = False
    print("   ", type(error).__name__, error)
check("ANI-023 rig supprime pendant l'apercu : stop() sans exception", ok)
rig, action = fresh_preview()
path = str(Path(tempfile.mkdtemp(prefix="hl_prev_")) / "scene.blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)  # déclenche load_pre
check("ANI-023 rechargement du fichier : aucun apercu orphelin", retarget_ui._preview.saved is None)
try:
    rig2 = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    retarget_ui._preview.start(rig2, bpy.data.actions.new("autre"))
    retarget_ui._preview.stop()
    ok = True
except Exception as error:  # noqa: BLE001
    ok = False
    print("   ", type(error).__name__, error)
check("ANI-023 apres rechargement : un nouvel apercu demarre et s'arrete", ok)
rig, action = fresh_preview()
addon.unregister()
check("ANI-023 desactivation de l'extension pendant un apercu : etat nettoye", retarget_ui._preview.saved is None)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
