"""Création de plusieurs humains : le groupe de nœuds « HL Human » intact est partagé (audit INT-006), les corps restent indépendants, le fichier reste portable.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_shared_group.py"""
import sys
import tempfile
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def points(body):
    evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    result = np.array([v.co[:] for v in mesh.vertices])
    evaluated.to_mesh_clear()
    return result


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
times, bodies = [], []
for index in range(5):
    started = time.perf_counter()
    bpy.ops.humanloom.create()
    times.append(time.perf_counter() - started)
    bodies.append(bpy.context.object)
groups = [g for g in bpy.data.node_groups if g.name.startswith("HL Human")]
check("INT-006 cinq creations : un seul groupe HL Human", len(groups) == 1, str([g.name for g in groups]))
meshes = {b.data.name for b in bodies}
check("INT-006 maillages de base distincts (un par corps)", len(meshes) == 5)
check("INT-006 creations suivantes plus rapides que la premiere", min(times[1:]) < times[0], str([round(t, 2) for t in times]))
initial = {name: human.get_value(bodies[2], name) for name in ("age", "sex")}
human.set_value(bodies[0], "age", 3.0)
human.set_value(bodies[1], "sex", 1.0)
bpy.context.view_layer.update()
check("INT-006 parametres independants", abs(human.get_value(bodies[2], "age") - initial["age"]) < 1e-6 and abs(human.get_value(bodies[2], "sex") - initial["sex"]) < 1e-6 and abs(human.get_value(bodies[0], "age") - 3.0) < 1e-6 and abs(human.get_value(bodies[1], "sex") - 1.0) < 1e-6)
default = points(bodies[2])
human.set_value(bodies[0], "shoulders", 1.0)
bpy.context.view_layer.update()
check("INT-006 deformations independantes (< 1e-6 m)", float(np.abs(points(bodies[2]) - default).max()) < 1e-6)
# groupe modifié : plus partagé
group = groups[0]
group.nodes.new("NodeFrame")
bpy.ops.humanloom.create()
newest = bpy.context.object
check("INT-006 groupe edite : la creation suivante n'herite pas de l'edition", newest.modifiers["HL Human"].node_group is not group)
group.nodes.remove(group.nodes[-1])
bpy.ops.humanloom.create()
check("INT-006 groupe restaure : partage de nouveau", bpy.context.object.modifiers["HL Human"].node_group is group or len([g for g in bpy.data.node_groups if g.name.startswith("HL Human")]) <= 2)
path = str(Path(tempfile.mkdtemp(prefix="hl_shared_")) / "cinq.blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
survivors = [o for o in bpy.data.objects if o.modifiers.get("HL Human") is not None]
check("INT-006 fichier rouvert : corps conserves et groupe partage", len(survivors) >= 5 and len({o.modifiers["HL Human"].node_group.name for o in survivors}) <= 2, str(len(survivors)))
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
