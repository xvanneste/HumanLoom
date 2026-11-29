"""Importation d'animations depuis le panneau, sans passer par les préférences (retour du premier test humain, point 8).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_animation_import_ui.py"""
import sys
import tempfile
import threading
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import ui  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


work = Path(tempfile.mkdtemp(prefix="hl_import_ui_"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add()
arm = bpy.context.object
bpy.ops.object.mode_set(mode="EDIT")
bones = arm.data.edit_bones
bones[0].name, bones[0].head, bones[0].tail = "root", (0, 0, 0), (0, 0, 0.1)
pelvis = bones.new("pelvis")
pelvis.head, pelvis.tail, pelvis.parent = (0, 0, 1), (0, 0, 1.2), bones["root"]
bpy.ops.object.mode_set(mode="POSE")
for bone in arm.pose.bones:
    bone.rotation_mode = "QUATERNION"
for frame in (1, 15, 30):
    arm.pose.bones["pelvis"].rotation_quaternion = (1 - 0.01 * frame, 0.05 * frame / 10, 0, 0)
    arm.pose.bones["pelvis"].keyframe_insert("rotation_quaternion", frame=frame)
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 30
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
source = work / "sources"
source.mkdir()
bpy.ops.export_anim.bvh(filepath=str(source / "marche.bvh"), root_transform_only=False)
check("fixture : fichier BVH exporte", (source / "marche.bvh").is_file())
default = ui.default_library_dir()
check("dossier par defaut propose (sous le profil utilisateur, sans les preferences)", default.replace("\\", "/").endswith("HumanLoom/Animations"), default)
check("l'operateur de choix du dossier existe", hasattr(bpy.ops.humanloom, "animation_set_library"))
try:
    bpy.ops.humanloom.animation_set_library(directory=str(work))
    outcome = "accepte"
except RuntimeError as error:  # rapport ERROR d'opérateur : l'extension n'est pas activée comme add-on dans ce processus (pas de préférences)
    outcome = str(error)
check("choix de dossier sans preferences d'extension : refus explicite (message), pas de traceback", outcome == "accepte" or "Préférences de l'extension introuvables" in outcome, outcome[:80])
# importation : le dossier de bibliothèque vient d'un réglage de test (OVERRIDE) ; aucune préférence de l'extension n'est lue
library = work / "ma_bibliotheque"
ui.OVERRIDE.update(library_dir=str(library), cache_dir=str(work / "cache"))
before = threading.active_count()
result = bpy.ops.humanloom.animation_import(filepath=str(source / "marche.bvh"), directory_mode=False)
check("Importer un fichier : operateur lance", result == {"FINISHED"}, str(result))
thread = ui._state["thread"]
if thread is not None:
    thread.join(timeout=300)
ui.poll_import()
check("dossier de bibliotheque cree par l'import (pas besoin de le creer a la main)", library.is_dir())
check("message d'import renseigne", "ajoutée" in ui._state["import_message"] or "Import" in ui._state["import_message"], ui._state["import_message"][:100])
check("inventaire ecrit dans la bibliotheque", any(library.iterdir()), str([p.name for p in library.iterdir()][:4]))
result = bpy.ops.humanloom.animation_import(filepath=str(source), directory_mode=True)
thread = ui._state["thread"]
if thread is not None:
    thread.join(timeout=300)
ui.poll_import()
check("Importer un dossier : operateur lance", result == {"FINISHED"})
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
