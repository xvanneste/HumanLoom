"""Profilage ciblé de l'élimination hors caméra (point 6) : où va le temps quand 35 % des personnages sont masqués ? Compare, sur le MÊME ensemble de personnages : tous visibles ; clés de visibilité (cull) ; masquage STATIQUE du même ensemble ; masquage statique + animation retirée sur les masqués.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/profile_crowd_cull.py -- --n 40 [--out FICHIER.json]"""
import json, sys, time
from pathlib import Path
import bpy, numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import extension as addon
from extension import crowd
ARGS = sys.argv[sys.argv.index("--") + 1:]
N = int(ARGS[ARGS.index("--n") + 1]); OUT = ARGS[ARGS.index("--out") + 1] if "--out" in ARGS else None
FRAMES = 40
def ms(scene, frames=(5, 12, 20, 28)):
    t = []
    for f in frames:
        scene.frame_set(f); s = time.perf_counter(); scene.frame_set(f + 1); bpy.context.view_layer.update(); t.append((time.perf_counter() - s) * 1000)
    return round(float(np.median(t)), 1)
addon.register()
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
spec = crowd.default_spec(N, 12); spec["frames"] = FRAMES
spec["zones"] = [{"kind": "sidewalk", "rect": [-12.0, 8.0, 12.0, 11.0]}, {"kind": "sidewalk", "rect": [-12.0, -11.0, 12.0, -8.0]}, {"kind": "crossing", "rect": [-1.5, -8.0, 1.5, 8.0]}]
crowd.generate(bpy.context, spec)
scene.frame_start, scene.frame_end = 1, FRAMES
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.lens = 50.0; cam.location = (-14.0, -9.0, 1.7); cam.rotation_euler = (np.radians(90), 0, np.radians(-50))
bpy.context.view_layer.update()
row = {"personnages": N}
row["tous_visibles_ms"] = ms(scene)
crowd.cull(scene, cam)
bodies = crowd.members_of(scene)
def hidden_set():
    out = set()
    for b in bodies:
        curves = [c for c in crowd._location_curves(b).values()]
        ad = b.animation_data
        # un personnage est « souvent masqué » si une clé de visibilité existe sur lui
        if ad and ad.action:
            from bpy_extras.anim_utils import action_get_channelbag_for_slot
            bag = action_get_channelbag_for_slot(ad.action, ad.action_slot)
            if bag and any(c.data_path == "hide_viewport" and any(p.co.y > 0.5 for p in c.keyframe_points) for c in bag.fcurves): out.add(b.name)
    return out
masked = hidden_set()
row["personnages_avec_cles_masquees"] = len(masked)
row["avec_cles_de_visibilite_ms"] = ms(scene)
crowd.uncull(scene)
crowd.cull(scene, cam, static_viewport=True)
row['gestionnaire_statique_ms'] = ms(scene)
crowd.uncull(scene)
family = lambda b: [b, *b.children_recursive]
for b in bodies:
    if b.name in masked:
        for o in family(b): o.hide_viewport = True
row["masquage_statique_meme_ensemble_ms"] = ms(scene)
for b in bodies:
    if b.name in masked:
        for o in family(b):
            if o.animation_data: o.animation_data_clear()
row["masquage_statique_sans_animation_ms"] = ms(scene)
print("PROFIL", json.dumps(row, ensure_ascii=False))
if OUT: Path(OUT).write_text(json.dumps(row, indent=1, ensure_ascii=False), encoding="utf-8")
