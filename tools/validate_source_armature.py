"""Armature source du retargeting (audit ANI-006) : nécessité signalée au point de blocage, compatibilité contrôlée, deux armatures homonymes de repos différents distinguées.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_source_armature.py"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import retarget, retarget_bpy, retarget_ui  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def armature(name, pelvis_height):
    bpy.ops.object.armature_add()
    obj = bpy.context.object
    obj.name = name
    bpy.ops.object.mode_set(mode="EDIT")
    bones = obj.data.edit_bones
    bones[0].name, bones[0].head, bones[0].tail = "root", (0, 0, 0), (0, 0, 0.1)
    pelvis = bones.new("pelvis")
    pelvis.head, pelvis.tail, pelvis.parent = (0, 0, pelvis_height), (0, 0, pelvis_height + 0.2), bones["root"]
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


bpy.ops.wm.read_factory_settings(use_empty=True)
wm = bpy.context.window_manager
message = retarget_ui.source_requirement_message(wm) if hasattr(retarget_ui, "source_requirement_message") else None
check("ANI-006 aucune source choisie : message de blocage explicite", bool(message) and "armature source" in message.lower() and "pas le squelette" in message.lower(), str(message)[:90])
source = armature("Source", 1.0)
other = armature("Homonyme", 1.1)
rig = retarget.rig_from_armature(source)
check("ANI-006 source compatible acceptee", retarget_bpy._source_bones(source, rig) is not None)
try:
    retarget_bpy._source_bones(other, rig)
    refused = False
except ValueError as error:
    refused = "repos" in str(error)
check("ANI-006 armature homonyme de repos different : refus explicite", refused)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
