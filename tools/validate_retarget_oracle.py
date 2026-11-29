"""Banc ORACLE du retargeting (audit ANI-026) : le résultat est écrit dans une action Blender, évalué par le graphe de dépendances de Blender (pose réelle de l'armature) et comparé à la cinématique directe NumPy du noyau ; le composant testé n'est pas son propre oracle.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_retarget_oracle.py"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import retarget, retarget_bpy, skeleton  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.ops.humanloom.create()
body = bpy.context.object
rig_object = skeleton.install(body, correctives=False)
rig = retarget.rig_from_armature(rig_object)
names = rig.names
mapping = {n: n for n in names}
rng = np.random.default_rng(11)
frames = 8
loc = np.zeros((frames, len(names), 3))
quat = np.zeros((frames, len(names), 4))
quat[..., 0] = 1.0
animated = [n for n in names if n.startswith(("spine", "arm_", "leg_", "head", "neck", "clavicle", "hand", "foot"))]
for n in animated:
    i = rig.index[n]
    axis = rng.normal(size=(frames, 3))
    axis /= np.linalg.norm(axis, axis=1, keepdims=True)
    angle = np.radians(rng.uniform(-35, 35, size=frames))
    quat[:, i, 0] = np.cos(angle / 2)
    quat[:, i, 1:] = axis * np.sin(angle / 2)[:, None]
loc[:, rig.index["pelvis"]] = rng.uniform(-0.05, 0.05, size=(frames, 3))
motion = retarget.Motion(loc, quat, 30.0)
for label, mode, options in (("absolu", retarget.ABSOLUTE, {}), ("absolu+IK", retarget.ABSOLUTE_IK, {}), ("delta", retarget.DELTA, {}), ("cou et tibia actifs", retarget.ABSOLUTE, {"neck_twist": 1.0, "tibial_rotation": 20.0})):
    result = retarget.retarget(rig, rig, mapping, motion, retarget.Options(pose_mode=mode, clavicle_mode="source", **options))
    expected = retarget.joint_positions(rig, result.loc, result.quat)
    action = retarget_bpy.write_action(rig_object, result, f"oracle {label}")
    retarget_bpy.replace_action(rig_object, action)
    worst = 0.0
    for frame in range(frames):
        bpy.context.scene.frame_set(1 + frame)
        bpy.context.view_layer.update()
        for i, name in enumerate(names):
            head = rig_object.matrix_world @ rig_object.pose.bones[name].head
            worst = max(worst, float(np.linalg.norm(np.array(head[:]) - expected[frame, i])))
    check(f"ANI-026 oracle Blender = cinematique du noyau ({label})", worst < 5e-4, f"ecart max {worst * 1000:.3f} mm")
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
