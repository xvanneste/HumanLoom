"""Génération de foule annulable (audit ANI-022) : l'annulation entre deux personnages défait la transaction, rien ne reste ; une foule existante n'est pas touchée.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_cancel.py"""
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


def inventory():
    return {name: sorted(i.name for i in getattr(bpy.data, name)) for name in ("objects", "meshes", "collections", "actions", "armatures", "materials", "node_groups", "images")}


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
spec = crowd.default_spec(6, 4)
spec.update(rig=False, frames=20)
before = inventory()
seen = []
try:
    crowd.generate(bpy.context, spec, cancel=lambda done, total: done >= 3, progress=lambda done, total: seen.append((done, total)))
    cancelled = False
except crowd.GenerationCancelled as error:
    cancelled = True
    message = str(error)
check("ANI-022 annulation au 4e personnage : GenerationCancelled", cancelled, message if cancelled else "")
check("ANI-022 progression signalee avant chaque personnage", seen == [(0, 6), (1, 6), (2, 6), (3, 6)], str(seen))
check("ANI-022 aucune foule enregistree", crowd.KEY not in scene and not crowd.members_of(scene))
after = inventory()
check("ANI-022 inventaire inchange apres annulation", after == before, str({k: (sorted(set(after[k]) - set(before[k]))[:3]) for k in after if after[k] != before[k]}))
# une foule existante n'est pas touchee par une regeneration annulee
crowd.generate(bpy.context, dict(spec, count=3))
existing = sorted(b.name for b in crowd.members_of(scene))
snapshot = inventory()
try:
    crowd.generate(bpy.context, dict(spec, count=5), replace=True, cancel=lambda done, total: done >= 2)
except crowd.GenerationCancelled:
    pass
check("ANI-022 regeneration annulee : foule precedente intacte", sorted(b.name for b in crowd.members_of(scene)) == existing and inventory() == snapshot)
crowd.generate(bpy.context, dict(spec, count=2), replace=True)
check("ANI-022 apres annulation, une generation normale fonctionne", len(crowd.members_of(scene)) == 2)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
