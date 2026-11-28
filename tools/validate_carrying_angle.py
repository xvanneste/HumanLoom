"""Angle de port du coude (point 5 de la version 1.0) : valgus appliqué en pose par le retargeting, option inactive par défaut.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_carrying_angle.py"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import retarget, skeleton  # noqa: E402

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
names = [n for n in rig.names]
mapping = {n: n for n in names}
frames = 3
loc = np.zeros((frames, len(names), 3))
quat = np.zeros((frames, len(names), 4))
quat[..., 0] = 1.0
motion = retarget.Motion(loc, quat, 30.0)


def wrist_offsets(angle, flex_deg=0.0):
    m = retarget.Motion(loc.copy(), quat.copy(), 30.0)
    if flex_deg:
        for side in (".L", ".R"):
            i = rig.index["arm_lower" + side]
            m.quat[:, i] = (math.cos(math.radians(flex_deg) / 2), math.sin(math.radians(-flex_deg) / 2), 0, 0)
    result = retarget.retarget(rig, rig, mapping, m, retarget.Options(pose_mode=retarget.ABSOLUTE, clavicle_mode="source", carrying_angle=angle))
    rotations = retarget.forward_kinematics(rig, result.loc, result.quat)
    out = {}
    for side in (".L", ".R"):
        elbow = rotations[0, rig.index["arm_lower" + side], :3, 3]
        hand = rotations[0, rig.index["hand" + side], :3, 3]
        out[side] = hand - elbow
    return out, result


check("POINT5 option inactive par defaut", retarget.Options().carrying_angle == 0.0)
base, base_result = wrist_offsets(0.0)
valgus, result = wrist_offsets(13.0)
for side in (".L", ".R"):
    sign = 1.0 if rig.rest[rig.index["arm_lower" + side]][0, 3] > 0 else -1.0
    delta = (valgus[side] - base[side]) * 1000
    length = np.linalg.norm(base[side]) * 1000
    angle = math.degrees(math.atan2(np.linalg.norm(np.cross(base[side], valgus[side])), base[side] @ valgus[side]))
    check(f"POINT5 {side} : la main s'ecarte de {angle:.1f} deg (attendu 13)", abs(angle - 13.0) < 0.5, f"deplacement {np.linalg.norm(delta):.0f} mm sur {length:.0f} mm")
    check(f"POINT5 {side} : ecart lateral vers l'exterieur", delta[0] * sign > 0 and abs(delta[0]) > 2 * abs(delta[1]), f"dx {delta[0]:.1f} dy {delta[1]:.1f} dz {delta[2]:.1f} mm")
flexed, _ = wrist_offsets(13.0, 90.0)
reference, _ = wrist_offsets(0.0, 90.0)
gap = max(float(np.linalg.norm(flexed[s] - reference[s])) * 1000 for s in (".L", ".R"))
check("POINT5 flexion a 90 deg : valgus nul (choix documente, non verifie)", gap < 1.0, f"{gap:.2f} mm")
check("POINT5 rapport", "angle_de_port" in result.report and set(result.report["angle_de_port"]) == {".L", ".R"})
try:
    retarget.retarget(rig, rig, mapping, motion, retarget.Options(carrying_angle=45.0))
    refused = False
except ValueError:
    refused = True
check("POINT5 valeur hors bornes refusee", refused)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
