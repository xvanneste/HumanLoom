"""Opérateur « Générer la foule » annulable par Échap (audit ANI-022) : la lecture de la touche est simulée ; l'annulation ne laisse rien.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_escape.py

La lecture réelle de la touche (GetAsyncKeyState) n'est pas exercée ici : un humain doit maintenir Échap pendant une génération (voir AUDIT_PREPARATION.md)."""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import crowd, crowd_ui  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
before = (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.collections))
calls = {"n": 0}


def fake_escape():
    calls["n"] += 1
    return calls["n"] >= 3


original = crowd_ui.escape_pressed
crowd_ui.escape_pressed = fake_escape
try:
    result = bpy.ops.humanloom.crowd_generate(count=6, seed=2, frames=24)
    outcome = result
except RuntimeError as error:  # un rapport WARNING d'opérateur ne lève pas ; ERROR oui
    outcome = str(error)
finally:
    crowd_ui.escape_pressed = original
check("ANI-022 Echap simule : operateur annule", outcome == {"CANCELLED"}, str(outcome))
check("ANI-022 aucune foule ni objet conserves", crowd.KEY not in scene and (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.collections)) == before)
check("ANI-022 la touche est lue entre les personnages", calls["n"] >= 3, str(calls["n"]))
result = bpy.ops.humanloom.crowd_generate(count=3, seed=2, frames=24)
check("ANI-022 sans Echap : generation normale", result == {"FINISHED"} and len(crowd.members_of(scene)) == 3)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
