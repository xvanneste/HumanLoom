"""Cuisson automatique du tissu des personnages proches (point 6 de la version 1.0) : seuls les robes des personnages proches de la caméra sont activées et cuites.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_bake_near.py"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import cloth_sim, crowd, garments  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
spec = crowd.default_spec(4, 21)
spec["frames"] = 12
spec["variants"] = {"outfit": [["robe_courte"]]}
crowd.generate(bpy.context, spec)
scene.frame_start, scene.frame_end = 1, 12
members = crowd.members_of(scene)
camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(camera)
scene.camera = camera
target = members[0].matrix_world.translation
camera.location = (target.x + 2.5, target.y, 1.7)
bpy.context.view_layer.update()
limit = 5.0
near = {m[crowd.OBJECT_KEY] for m in members if (m.matrix_world.translation - camera.matrix_world.translation).length < limit}
check("fixture : au moins un proche et un lointain", 0 < len(near) < len(members), f"{len(near)} proches / {len(members)}")
result = crowd.bake_near(scene, camera, distance_m=limit, frame_start=1, frame_end=12)
errors = result.pop(-1, [])
check("POINT6 personnages cuits = personnages proches", set(result) == near, f"{sorted(result)} vs {sorted(near)}")
check("POINT6 aucune erreur de cuisson", not errors, str(errors))
for body in members:
    for piece in garments.garments_of(body):
        if "Epinglage" in piece.vertex_groups:
            expected = body[crowd.OBJECT_KEY] in near
            check(f"POINT6 robe du personnage {body[crowd.OBJECT_KEY]} : tissu {'actif et cuit' if expected else 'inactif'}", cloth_sim.is_enabled(piece) == expected and (cloth_sim.BAKE_KEY in piece) == expected)
settings_ok = True
for body in members:
    for piece in garments.garments_of(body):
        modifier = cloth_sim._cloth_modifier(piece)
        if modifier is not None:
            group = modifier.node_group
            values = {i.name: getattr(modifier.properties.inputs, i.identifier).value for i in group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name in ("Substeps", "Constraint Steps")}
            settings_ok &= values == {"Substeps": 19, "Constraint Steps": 30}
check("POINT6 reglages de tissu des personnages en mouvement : 19 sous-pas, 30 iterations (corrige la jupe en paquet)", settings_ok)
try:
    crowd.bake_near(scene, None if scene.camera is None else camera, distance_m=limit, frame_start=5, frame_end=5)
    refused = False
except ValueError:
    refused = True
check("POINT6 plage invalide refusee", refused)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
