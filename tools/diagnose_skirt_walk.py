"""Diagnostic de la jupe qui s'effondre sur un personnage en marche (point 6) : une jupe + t-shirt sur un personnage de foule en marche, tissu natif avec plusieurs réglages ; mesure l'écart à la jupe sans tissu (suit l'armature), la part de sommets dans le corps, l'aire de l'ourlet.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/diagnose_skirt_walk.py -- [--frames 36] [--out FICHIER.json]"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import extension as addon
from extension import cloth_sim, crowd, garments
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FRAMES = int(ARGS[ARGS.index("--frames") + 1]) if "--frames" in ARGS else 36
OUT = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else None
addon.register()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
spec = crowd.default_spec(1, 5); spec["frames"] = FRAMES; spec["behaviors"] = {"walk": 1.0}
spec["variants"] = {"outfit": [["jupe", "t_shirt"]]}
crowd.generate(bpy.context, spec)
scene.frame_start, scene.frame_end = 1, FRAMES
body = crowd.members_of(scene)[0]
skirt = next(g for g in garments.garments_of(body) if "Epinglage" in g.vertex_groups)

def series(label):
    scene.frame_set(1); bpy.context.view_layer.update()
    rows = []
    for f in range(1, FRAMES + 1):
        scene.frame_set(f); bpy.context.view_layer.update()
        rows.append(cloth_sim.positions(skirt))
    return np.array(rows)

def penetration(frame_positions, frame):
    scene.frame_set(frame); bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); m.calc_loop_triangles()
    tree = BVHTree.FromPolygons([body.matrix_world @ v.co for v in m.vertices], [t.vertices[:] for t in m.loop_triangles]); ev.to_mesh_clear()
    inside = 0
    for p in frame_positions:
        loc, n, _, d = tree.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(n) < -0.005: inside += 1
    return inside / len(frame_positions)

import math
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"; scene.render.resolution_x = scene.render.resolution_y = 520
scene.display.shading.light = "STUDIO"; scene.display.shading.color_type = "MATERIAL"
IMG = Path("G:/hl_work/point6/jupe"); IMG.mkdir(parents=True, exist_ok=True)
def shoot(label, frame):
    scene.frame_set(frame); bpy.context.view_layer.update()
    c = body.matrix_world.translation
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.8
    cam.location = (c.x + 4.0, c.y, 0.95); cam.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    scene.render.filepath = str(IMG / f"{label}_{frame}.png"); bpy.ops.render.render(write_still=True)
reference = series("sans")
for f in (12, 24, FRAMES): shoot("ref_sans_tissu", f)
configs = {"defaut": {}, "sous_pas_10": {"Substeps": 10}, "sous_pas_20_iter_30": {"Substeps": 20, "Constraint Steps": 30}, "rayon_20mm": {"Collision Radius": 0.02}, "tout": {"Substeps": 10, "Constraint Steps": 30, "Collision Radius": 0.02}}
report = {}
for name, settings in configs.items():
    cloth_sim.disable(skirt)
    cloth_sim.enable(skirt, settings)
    cloth_sim.bake(skirt, 1, FRAMES)
    data = series(name)
    for f in (12, 24, FRAMES): shoot(name, f)
    dev = np.linalg.norm(data - reference, axis=2)
    report[name] = {"ecart_moyen_mm": round(float(dev.mean()) * 1000, 1), "ecart_max_mm": round(float(dev.max()) * 1000, 1), "part_dans_le_corps_derniere_image": round(penetration(data[-1], FRAMES), 4), "etendue_verticale_min_m": round(float((data[:, :, 2].max(1) - data[:, :, 2].min(1)).min()), 3), "etendue_verticale_ref_m": round(float((reference[:, :, 2].max(1) - reference[:, :, 2].min(1)).min()), 3), "pas_max_par_image_mm": round(float(np.linalg.norm(np.diff(data, axis=0), axis=2).max()) * 1000, 1)}
    print("DIAG", name, json.dumps(report[name]), flush=True)
cloth_sim.disable(skirt)
if OUT: Path(OUT).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
