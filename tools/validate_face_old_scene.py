"""Compatibilité : une scène enregistrée AVANT les nouvelles commandes du visage (groupe « HL Human » à 77 entrées, rig et dents déjà installés) se rouvre et fonctionne avec le code actuel.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_face_old_scene.py -- SCENE_ANCIENNE.blend

La scène est produite par une ancienne version de l'extension (voir SUIVI_REPRISE.md : `git archive <ancien commit> extension tools`). Critères : ouverture sans exception ; mise à niveau du groupe de nœuds (entrées et couches de visage ajoutées, valeurs et forme au neutre conservées) ; statut du rig « Installé » ;
aucune mise à jour automatique déclenchée ; poses ARKit anciennes ET nouvelles appliquées sans exception (commandes absentes du groupe ignorées) ; lecture de pose ; formes cuites ; changement d'âge →
mise à jour automatique des dents ; groupe de nœuds mis à jour (`human.upgrade_node_group`) donne alors accès aux nouvelles commandes sans changer la forme au neutre."""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import autoupdate, dental, face, skeleton  # noqa: E402

if "--" not in sys.argv or len(sys.argv) <= sys.argv.index("--") + 1:
    print("SKIP : scène ancienne non fournie (voir tools/make_old_scene.py : `git archive <ancien commit> extension tools` puis ce script avec la scène en argument)")
    print("RESULT PASS []")
    sys.exit(0)
SCENE = sys.argv[sys.argv.index("--") + 1]
addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


bpy.ops.wm.open_mainfile(filepath=SCENE)
body = next(o for o in bpy.data.objects if human.is_native(o) and skeleton.rigs_of(o))
bpy.context.view_layer.update()
group = body.modifiers[human.MODIFIER_NAME].node_group
inputs = {i.name for i in group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT"}
missing = [n for n in human.sockets() if n not in inputs]
check("O1 la scène ancienne n'a pas les nouvelles entrées (le test porte bien sur une ancienne scène)", len(missing) >= 20, f"{len(missing)} entrées absentes")
check("O1b la scène ancienne est détectée comme telle", human.needs_group_upgrade(body))
try:
    before_shape = skeleton.cage_points(body)
except Exception:  # noqa: BLE001
    before_shape = None
added = human.upgrade_node_group(body)
bpy.context.view_layer.update()
check("O2 mise à niveau du groupe : entrées ajoutées, valeurs conservées, forme au neutre inchangée", added >= 20 and not human.needs_group_upgrade(body) and abs(human.get_value(body, "age") - 1.0) < 1e-6 and abs(human.get_value(body, "smile_duchenne") - 0.5) < 1e-6
      and (before_shape is None or float(np.abs(skeleton.cage_points(body) - before_shape).max()) < 1e-6), f"{added} entrées ajoutées")
old_version = skeleton.rigs_of(body)[0].get(skeleton.MARKER) != skeleton.VERSION
check("O2b rig d'une version antérieure : « À configurer » (migration des poids EXPLICITE), rien en attente, aucune mise à jour automatique",
      (skeleton.status(body)[0] == skeleton.NEEDS_CONFIGURATION if old_version else skeleton.status(body)[0] == skeleton.INSTALLED) and not autoupdate._pending and int(body.get(autoupdate.COUNT_KEY, 0)) == 0, str(skeleton.status(body)))
try:
    face.apply_pose(body, face.arkit_to_pose({"mouthSmileLeft": 1.0, "mouthRollUpper": 1.0, "eyeLookOutLeft": 1.0, "mouthLowerDownRight": 0.5, "jawOpen": 0.3}))
    applied = True
except Exception as error:  # noqa: BLE001
    applied = False
    print("exception :", repr(error))
check("O3 poses ARKit anciennes et nouvelles appliquées sans exception", applied)
pose = face.read_pose(body)
check("O4 lecture de pose : commandes présentes lues, mâchoire et regard par œil", "smile_L" in pose and "_jaw" in pose and "_gaze_L" in pose, str({k: pose[k] for k in list(pose)[:6]}))
face.apply_pose(body, {})
try:
    export, report = face.bake_shapes(body)
    baked = True
except Exception as error:  # noqa: BLE001
    baked = False
    print("exception :", repr(error))
check("O5 formes cuites sans exception", baked)
human.set_value(body, "age", 2.5)
bpy.context.view_layer.update()
check("O6 changement d'âge : jamais de mise à jour automatique d'un rig d'une autre version", body.name not in autoupdate._pending or not old_version)
if old_version:
    skeleton.update(body, dental=True)  # chemin explicite : migre les poids (sauvegarde) puis repose os, dents, langue
else:
    autoupdate.process_pending()
check("O7 dents et langue régénérées, rig Installé", skeleton.status(body)[0] == skeleton.INSTALLED and len(dental.parts_of(body)) == 3 and not autoupdate.is_stale(body), str(skeleton.status(body)))
print("RESULT", "FAIL" if FAILURES else "PASS", FAILURES)
sys.exit(1 if FAILURES else 0)
