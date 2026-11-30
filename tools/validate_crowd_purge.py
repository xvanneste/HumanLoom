"""Audit ANI-018 (résiduel P1) : purge de foule incomplète après publication, avec un bloc utilisé hors de la foule.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_crowd_purge.py

Constat : l'opération de foule est publiée, puis la purge des anciens blocs peut échouer (`CleanupError`) ; l'ancien code ne gardait aucune trace des restes et ne les retentait jamais. Critères (régénération avec
remplacement, un objet EXTERNE à la foule utilise l'action d'un membre) :
  1. retrait groupé en panne mais retraits individuels possibles : tout est purgé, aucune erreur, le bloc externe est intact ;
  2. retraits en panne (groupé ET individuels) : `CleanupError` explicite ; la nouvelle foule est complète et enregistrée ; le bloc utilisé hors de la foule est intact ; les restes sont CONSIGNÉS sur la scène
     (`pending_purge` > 0) ;
  3. panne résolue : `purge_pending` retire les restes (0 restant, enregistrement effacé), sans toucher au bloc externe ni à la nouvelle foule ; une nouvelle génération retente aussi automatiquement les restes ;
  4. un reste redevenu utilisé hors de la foule n'est jamais supprimé."""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import crowd  # noqa: E402

addon.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def spec(seed):
    value = crowd.default_spec(3, seed)
    value["rig"] = False
    value["frames"] = 30
    return value


def fresh_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)


def external_user(scene):
    """Objet hors de la foule qui utilise l'action du premier membre."""
    member = crowd.members_of(scene)[0]
    action = member.animation_data.action
    outsider = bpy.data.objects.new("Externe", None)
    scene.collection.objects.link(outsider)
    outsider.animation_data_create().action = action
    return outsider, action


original_batch, original_one = crowd._batch_remove, crowd._remove_one


def fail_batch(ids):
    raise RuntimeError("retrait groupé en panne (simulé)")


def fail_one(kind, item):
    raise RuntimeError("retrait individuel en panne (simulé)")


scene = bpy.context.scene
for scenario in ("1 groupé en panne", "2 tout en panne"):
    fresh_scene()
    scene.pop(crowd.PENDING_PURGE_KEY, None)
    crowd.generate(bpy.context, spec(11), replace=True)
    outsider, action = external_user(scene)
    old_names = {o.name for o in crowd.members_of(scene)}
    crowd._batch_remove = fail_batch
    if scenario.startswith("2"):
        crowd._remove_one = fail_one
    raised = None
    try:
        crowd.generate(bpy.context, spec(12), replace=True)
    except crowd.CleanupError as error:
        raised = error
    finally:
        crowd._batch_remove, crowd._remove_one = original_batch, original_one
    members = crowd.members_of(scene)
    new_names = {o.name for o in members}
    if scenario.startswith("1"):
        check(raised is None, "1. retrait groupé en panne, retraits individuels possibles : aucune erreur")
        check(crowd.pending_purge(scene) == 0 and len(members) == 3, "1. tout est purgé, la nouvelle foule est complète")
        check(outsider.animation_data.action == action and action.name in bpy.data.actions, "1. le bloc utilisé hors de la foule est intact")
    else:
        check(raised is not None and "purge incomplète" in str(raised), f"2. CleanupError explicite ({raised})")
        check(len(members) == 3 and scene.get(crowd.KEY) and all(o.name in bpy.context.scene.objects for o in members), "2. la nouvelle foule est complète et enregistrée")
        check(outsider.animation_data.action == action and action.name in bpy.data.actions, "2. le bloc utilisé hors de la foule est intact")
        check(crowd.pending_purge(scene) > 0, f"2. les restes sont consignés sur la scène ({crowd.pending_purge(scene)})")
        leftovers = [n for n in old_names if n in bpy.data.objects and n not in new_names]
        print(f"INFO restes d'objets avant la reprise : {len(leftovers)}")
        remaining = crowd.purge_pending(scene)
        check(remaining == 0 and crowd.pending_purge(scene) == 0 and crowd.PENDING_PURGE_KEY not in scene, f"3. purge_pending retire les restes ({remaining} restant)")
        check(outsider.animation_data.action == action and action.name in bpy.data.actions and len(crowd.members_of(scene)) == 3, "3. ... sans toucher au bloc externe ni à la nouvelle foule")

# 3 bis : nouvelle génération qui retente automatiquement les restes ; 4 : un reste redevenu utilisé n'est pas supprimé
fresh_scene()
scene.pop(crowd.PENDING_PURGE_KEY, None)
crowd.generate(bpy.context, spec(21), replace=True)
spare = bpy.data.meshes.new("Reste de foule")
crowd._record_pending([["meshes", spare.name]])
user = bpy.data.objects.new("Utilisateur", spare)
scene.collection.objects.link(user)
check(crowd.purge_pending(scene) == 0 and "Reste de foule" in bpy.data.meshes, "4. un reste redevenu utilisé hors de la foule n'est pas supprimé")
bpy.data.objects.remove(user, do_unlink=True)
crowd._record_pending([["meshes", spare.name]])
crowd.generate(bpy.context, spec(22), replace=True)
check("Reste de foule" not in bpy.data.meshes and crowd.pending_purge(scene) == 0, "3. une nouvelle génération retente les restes consignés")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
