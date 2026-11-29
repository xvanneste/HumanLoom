"""Mesure de l'élimination hors caméra de la foule à effectif réel (point 6 de la version 1.0) : évaluation par image sans/avec élimination, avec niveaux de détail, personnages masqués ; une exécution, une machine.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/measure_crowd_cull.py -- --n 100 [--frames 60] [--out FICHIER.json]"""
import json
from pathlib import Path
import sys
import time

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import crowd  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
N = int(ARGS[ARGS.index("--n") + 1])
FRAMES = int(ARGS[ARGS.index("--frames") + 1]) if "--frames" in ARGS else 60
OUT = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else None


def evaluation_ms(scene, frames):
    times = []
    for f in frames:
        scene.frame_set(f)
        start = time.perf_counter()
        scene.frame_set(f + 1)
        bpy.context.view_layer.update()
        times.append((time.perf_counter() - start) * 1000.0)
    return float(np.median(times)), float(max(times))


addon.register()
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
spec = crowd.default_spec(N, 12)
spec["frames"] = FRAMES
spec["zones"] = [{"kind": "sidewalk", "rect": [-12.0, 8.0, 12.0, 11.0]}, {"kind": "sidewalk", "rect": [-12.0, -11.0, 12.0, -8.0]}, {"kind": "crossing", "rect": [-1.5, -8.0, 1.5, 8.0]}]
t0 = time.perf_counter()
crowd.generate(bpy.context, spec)
generation = time.perf_counter() - t0
camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 50.0  # champ étroit (~40 degres) : une fraction seulement de l'aire est visible
camera.location = (-14.0, -9.0, 1.7)
camera.rotation_euler = (np.radians(90), 0.0, np.radians(-50))
scene.frame_start, scene.frame_end = 1, FRAMES
bpy.context.view_layer.update()
frames = (5, 20, 35, 50)
row = {"personnages": N, "generation_s": round(generation, 1), "camera": "focale 50 mm, depuis un coin de l'aire, regard vers l'aire"}
row["sans_elimination_ms_mediane_pire"] = [round(v, 1) for v in evaluation_ms(scene, frames)]
summary = crowd.cull(scene, camera)
hidden = [m for m in crowd.members_of(scene) if any(c.data_path == "hide_viewport" for c in crowd._location_curves(m).values())] if False else None
row["resultat_elimination"] = {k: (v if isinstance(v, (int, float, str)) else str(v)[:120]) for k, v in (summary or {}).items()} if isinstance(summary, dict) else str(summary)[:200]
row["avec_elimination_ms_mediane_pire"] = [round(v, 1) for v in evaluation_ms(scene, frames)]
crowd.uncull(scene)
crowd.cull(scene, camera, static_viewport=True)
row["avec_masquage_statique_ms_mediane_pire"] = [round(v, 1) for v in evaluation_ms(scene, frames)]
levels = crowd.auto_lod(scene)
row["niveaux_lod"] = {str(k): sum(1 for v in levels.values() if v == k) for k in (0, 1, 2, 3)}
row["elimination_et_lod_ms_mediane_pire"] = [round(v, 1) for v in evaluation_ms(scene, frames)]
print("CULL", json.dumps(row, ensure_ascii=False))
if OUT:
    Path(OUT).write_text(json.dumps(row, indent=1, ensure_ascii=False), encoding="utf-8")
