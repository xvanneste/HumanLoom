"""Point 9 des essais utilisateur : parcours « Foule rapide » (nombre, zone, qualité) et reste de la foule dans un sous-panneau replié « Avancé ».

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_quick.py

Critères : le panneau principal ne montre que nombre, zone, qualité et le bouton de génération ; le sous-panneau « Avancé » est replié par défaut et porte la graine et la génération complète ; aucune fonction retirée
(tous les opérateurs de foule existent encore) ; l'opérateur rapide produit exactement la foule du spec (nombre, zone, images, niveaux de détail), déterministe (même graine = mêmes personnages) ; les valeurs par défaut sont
les défauts sûrs de `crowd.default_spec` ; avec une foule existante, les opérateurs avancés (niveaux de détail, masquage, régénérer un personnage) sont dans « Avancé » ; libellés courts (≤ 24 caractères)."""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension  # noqa: E402
from extension import crowd, crowd_ui  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


scene = bpy.context.scene
check((scene.hl_crowd_count, scene.hl_crowd_zone, scene.hl_crowd_quality, scene.hl_crowd_seed) == (20, 24.0, "STANDARD", 1), "valeurs par défaut sûres (20 personnages, zone 24 m, qualité Standard, graine 1)")
check("DEFAULT_CLOSED" in crowd_ui.HUMANLOOM_PT_crowd_advanced.bl_options and crowd_ui.HUMANLOOM_PT_crowd_advanced.bl_parent_id == crowd_ui.HUMANLOOM_PT_crowd.bl_idname, "« Avancé » est un sous-panneau replié")
for name in ("crowd_generate", "crowd_regenerate_member", "crowd_regenerate_all", "crowd_lod", "crowd_cull", "crowd_uncull", "crowd_clear", "crowd_quick"):
    check(hasattr(bpy.ops.humanloom, name), f"opérateur humanloom.{name} présent (aucune fonction retirée)")
labels = [crowd_ui.HUMANLOOM_PT_crowd.bl_label, crowd_ui.HUMANLOOM_PT_crowd_advanced.bl_label, crowd_ui.HUMANLOOM_OT_crowd_quick.bl_label, "Personnages", "Zone (m)", "Qualité", "Graine"]
check(all(len(label) <= 24 for label in labels), "libellés ≤ 24 caractères")

spec = crowd_ui.quick_spec(8, 30.0, "APERCU", 5)
check(spec["count"] == 8 and spec["area"] == [-15.0, -15.0, 15.0, 15.0] and spec["frames"] == 120 and spec["lod"]["near_m"] == 6.0 and spec["seed"] == 5, "quick_spec : nombre, zone, images et niveaux de détail du spec")
reference = crowd.default_spec(8, 5)
others = {k for k in reference if k not in ("area", "frames", "lod")}
check(all(spec[k] == reference[k] for k in others), "tout le reste du spec garde les défauts sûrs")

scene.hl_crowd_count, scene.hl_crowd_zone, scene.hl_crowd_quality, scene.hl_crowd_seed = 4, 20.0, "APERCU", 7
result = bpy.ops.humanloom.crowd_quick()
check(result == {"FINISHED"}, f"l'opérateur rapide génère la foule ({result})")
loaded = crowd.load(scene)
check(loaded is not None and len(loaded[1]) == 4 and loaded[0]["area"] == [-10.0, -10.0, 10.0, 10.0] and loaded[0]["frames"] == 120 and loaded[0]["seed"] == 7, "la foule enregistrée suit les réglages rapides")
signature = [(m["id"], m["behavior"]) for m in loaded[1]]
bpy.ops.humanloom.crowd_clear()
bpy.ops.humanloom.crowd_quick()
check([(m["id"], m["behavior"]) for m in crowd.load(scene)[1]] == signature, "même graine : mêmes personnages (aucun tirage caché)")
check(not bpy.ops.humanloom.crowd_quick.poll(), "avec une foule existante, la génération rapide est refusée")
print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
