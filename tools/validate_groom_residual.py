"""Résidu du solveur XPBD du groom (audit GRM-012) : la sortie native « Residual Error » est lisible, finie, et décroît quand les itérations augmentent.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_groom_residual.py"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import groom  # noqa: E402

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
scene = bpy.context.scene


def residual(iterations, physics="XPBD"):
    for obj in [o for o in body.children if o.type == "CURVES"]:
        groom.discard(obj)
    cfg = groom.defaults("SCALP")
    cfg.update(physics=physics, substeps=19, iterations=iterations, guides=40)
    hair = groom.build(body, "SCALP", cfg)
    scene.frame_set(1)
    scene.frame_set(6)
    bpy.context.view_layer.update()
    return groom.residual_error(hair), hair


low, hair = residual(16)
high, _ = residual(1024)
check("GRM-012 residu lisible et fini (XPBD)", low is not None and low >= 0.0 and high is not None, f"{low} / {high}")
check("GRM-012 residu plus faible avec plus d'iterations (16 -> 1024)", low is not None and high is not None and high < 0.5 * low, f"{low} -> {high}")
none, _ = residual(1024, "ANIMATION")
check("GRM-012 mode suivi du corps : aucun residu", none is None, str(none))
check("GRM-012 operateur de lecture present", hasattr(bpy.ops.humanloom, "groom_residual"))
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
