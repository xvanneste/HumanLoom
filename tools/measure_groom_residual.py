"""Résidu d'erreur du solveur XPBD du groom en fonction des sous-pas et des itérations (audit GRM-012) : lit la sortie native « Residual Error » copiée dans `hl_residual` ; une machine, une exécution.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/measure_groom_residual.py -- [--out FICHIER.json]"""
import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import groom  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else None
addon.register()
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.ops.humanloom.create()
body = bpy.context.object
scene = bpy.context.scene
rows = []
for region, length in (("BROWS", 0.009), ("SCALP", 0.055)):
    for substeps in (1, 8, 19, 32):
        for iterations in (16, 128, 1024):
            for obj in [o for o in body.children if o.type == "CURVES"]:
                groom.discard(obj)
            cfg = groom.defaults(region)
            cfg.update(physics="XPBD", substeps=substeps, iterations=iterations, guides=40, length=length)
            hair = groom.build(body, region, cfg)
            scene.frame_set(1)
            values = []
            for frame in (2, 6, 12):
                scene.frame_set(frame)
                bpy.context.view_layer.update()
                values.append(groom.residual_error(hair))
            rows.append({"zone": region, "sous_pas": substeps, "iterations": iterations, "residu_images_2_6_12": values})
            print("RESIDU", json.dumps(rows[-1]), flush=True)
if OUT:
    Path(OUT).write_text(json.dumps(rows, indent=1), encoding="utf-8")
