"""Formats d'import (BVH, glTF, FBX) avec oracle Blender (audit ANI-028) : une armature synthétique animée est exportée, ré-importée par Blender, puis la lecture du noyau (read_action + cinématique directe) est comparée aux positions de la pose RÉELLE évaluées par Blender, y compris avec une transformation d'objet (échelle, rotation) sur l'armature importée.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_import_formats_oracle.py"""
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import retarget, retarget_bpy  # noqa: E402

addon.register()
FAILURES = []
RESULTS = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def build_source():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.object.armature_add()
    arm = bpy.context.object
    arm.name = "Source"
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.data.edit_bones
    bones[0].name, bones[0].head, bones[0].tail = "root", (0, 0, 0), (0, 0, 0.1)
    chain = [("pelvis", (0, 0, 1), (0, 0, 1.2), "root"), ("spine_01", (0, 0, 1.2), (0, 0, 1.5), "pelvis"), ("arm_l", (0.1, 0, 1.45), (0.4, 0, 1.45), "spine_01"), ("arm_lower_l", (0.4, 0, 1.45), (0.65, 0, 1.45), "arm_l"), ("head", (0, 0, 1.5), (0, 0, 1.75), "spine_01")]
    for name, head, tail, parent in chain:
        b = bones.new(name)
        b.head, b.tail, b.parent = head, tail, bones[parent]
    bpy.ops.object.mode_set(mode="POSE")
    for bone in arm.pose.bones:
        bone.rotation_mode = "QUATERNION"
    rng = np.random.default_rng(5)
    for frame in range(1, 13, 3):
        for name in ("pelvis", "spine_01", "arm_l", "arm_lower_l", "head"):
            a = np.radians(rng.uniform(-30, 30))
            axis = rng.normal(size=3)
            axis /= np.linalg.norm(axis)
            arm.pose.bones[name].rotation_quaternion = (np.cos(a / 2), *(axis * np.sin(a / 2)))
            arm.pose.bones[name].keyframe_insert("rotation_quaternion", frame=frame)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 12
    bpy.context.scene.render.fps = 30
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    return arm


work = Path(tempfile.mkdtemp(prefix="hl_fmt_"))
build_source()
bpy.ops.export_anim.bvh(filepath=str(work / "a.bvh"), root_transform_only=False)
bpy.ops.export_scene.gltf(filepath=str(work / "a.glb"), use_selection=True)
bpy.ops.export_scene.fbx(filepath=str(work / "a.fbx"), use_selection=True, bake_anim=True)
IMPORTERS = {"bvh": lambda p: bpy.ops.import_anim.bvh(filepath=p), "glb": lambda p: bpy.ops.import_scene.gltf(filepath=p), "fbx": lambda p: bpy.ops.import_scene.fbx(filepath=p)}
for ext, importer in IMPORTERS.items():
    for variant, transform in (("tel quel", None), ("echelle 0,01 et rotation 90 deg X", (0.01, 1.5707963))):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            importer(str(work / f"a.{ext}"))
        except Exception as error:  # noqa: BLE001
            check(f"ANI-028 import {ext} ({variant})", False, f"{type(error).__name__}: {str(error)[:80]}")
            continue
        armature = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
        if armature is None or armature.animation_data is None or armature.animation_data.action is None:
            check(f"ANI-028 {ext} ({variant}) : armature animee importee", False)
            continue
        if transform:
            armature.scale = (transform[0],) * 3
            armature.rotation_euler = (transform[1], 0, 0)
        bpy.context.view_layer.update()
        action = armature.animation_data.action
        try:
            rig = retarget.rig_from_armature(armature)
            motion, first = retarget_bpy.read_action(action, rig, source_object=armature)
        except ValueError as error:
            check(f"ANI-028 {ext} ({variant}) : lecture par le noyau", False, str(error)[:110])
            continue
        expected = retarget.joint_positions(rig, motion.loc, motion.quat)
        worst, scale_note = 0.0, ""
        for k in range(motion.frames):
            bpy.context.scene.frame_set(first + k)
            bpy.context.view_layer.update()
            for i, name in enumerate(rig.names):
                head = armature.pose.bones[name].head  # espace de l'armature : indépendant de la transformation de l'objet
                worst = max(worst, float(np.linalg.norm(np.array(head[:]) - expected[k, i])))
        check(f"ANI-028 {ext} ({variant}) : lecture du noyau = pose evaluee par Blender", worst < 1e-3, f"ecart max {worst * 1000:.3f} mm sur {motion.frames} images, {len(rig.names)} os")
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
