"""Pré-vol de ressources de la foule (audit ANI-022, partie « préflight ») : refus avant toute création si la mémoire estimée dépasse la mémoire libre.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_preflight.py"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import crowd  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


estimate = crowd.estimate_resources(100)
check("ANI-022 estimation a 100 personnages", abs(estimate["memoire_mo"] - 8300) < 100 and abs(estimate["duree_s"] - 360) < 10, str(estimate))
free = crowd.available_memory_mb()
check("ANI-022 memoire libre lisible sur cette machine", free is None or free > 0, str(free))
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
original = crowd.available_memory_mb
crowd.available_memory_mb = lambda: 2000.0
before = len(bpy.data.objects)
try:
    crowd.generate(bpy.context, dict(crowd.default_spec(100, 1), rig=False, frames=30))
    refused = False
except ValueError as error:
    refused = "Mémoire insuffisante" in str(error)
check("ANI-022 effectif trop grand pour la memoire libre : refus avant creation", refused and len(bpy.data.objects) == before)
crowd.available_memory_mb = lambda: 2000.0
try:
    crowd.preflight(dict(crowd.default_spec(100, 1), ignore_preflight=True))
    passed = True
except ValueError:
    passed = False
check("ANI-022 depassement explicite autorise", passed)
crowd.available_memory_mb = original
small = crowd.default_spec(3, 1)
small.update(rig=False, frames=20)
crowd.generate(bpy.context, small, replace=True)
check("ANI-022 petit effectif : generation normale", len(crowd.members_of(bpy.context.scene)) == 3)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
