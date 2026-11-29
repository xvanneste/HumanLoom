"""Curseur de taille direct dans le panneau (retour du premier test humain, point 5) : la propriété Object.hl_height lit la taille mesurée, la règle, et suit les changements de morphologie.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_height_slider.py"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human, measurements  # noqa: E402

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


def measured():
    return measurements.measure(body, bpy.context)["height_m"]


check("propriete hl_height presente", hasattr(bpy.types.Object, "hl_height"))
check("lecture = taille mesuree", abs(body.hl_height - measured()) < 1e-4, f"{body.hl_height:.4f} vs {measured():.4f}")
body.hl_height = 1.50
check("regler 1,50 m : taille mesuree = 1,50 m", abs(measured() - 1.50) < 1e-3, f"{measured():.4f}")
check("lecture apres reglage = 1,50 m", abs(body.hl_height - 1.50) < 1e-3)
body.hl_height = 1.95
check("regler 1,95 m", abs(measured() - 1.95) < 1e-3, f"{measured():.4f}")
human.set_value(body, "age", 0.0)
bpy.context.view_layer.update()
check("changement de morphologie (5 ans) : la lecture suit la nouvelle taille", abs(body.hl_height - measured()) < 1e-3, f"{body.hl_height:.3f} vs {measured():.3f}")
body.scale = (1.0, 1.0, 1.0)
check("changement d'echelle manuel : la lecture suit", abs(body.hl_height - measured()) < 1e-3)
check("l'ancien operateur reste disponible (aucune fonction retiree)", hasattr(bpy.ops.human_modeling, "set_height"))
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
