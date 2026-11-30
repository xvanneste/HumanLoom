"""Audit B02/B03 : la mise à jour du rig (changement d'âge) ne doit jamais détruire le travail animé de la langue, et une régénération dentaire échouée ne doit rien retirer.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_tongue_animation_update.py

Reproduction de l'auditeur (preuve `scene-temoin.py`, constat B02) : création d'un humain par l'opérateur, rig, clé sur `langue_pointe_haut` (0,45 à l'image 6), changement d'âge 2 -> 3 puis
rafraîchissement automatique : la valeur retombait à 0, la langue n'avait plus d'action, l'ancienne action disparaissait du fichier enregistré. Critères (cycle complet : création, animation,
changement d'âge, sauvegarde, réouverture) :
  1. après le changement d'âge, la langue est NOUVELLE (régénérée à la nouvelle morphologie) mais garde sa valeur, son action, sa fente et ses clés ;
  2. une piste NLA et un pilote posés sur la langue sont transférés ;
  3. l'action n'a pas été dupliquée ni laissée orpheline (un seul bloc, nom d'origine) ;
  4. enregistré puis rouvert : l'action, la clé et la valeur sont toujours là ;
  5. B03 : une panne pendant la régénération (à chacune des trois pièces) laisse les trois pièces d'origine, avec leur animation, et le mode de dentition d'avant ;
  6. aucun objet ni maillage résiduel après une panne."""
import sys
import tempfile
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import autoupdate, dental, skeleton  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def tongue(body):
    return dental.part_of(body, "tongue")


bpy.ops.humanloom.create()
body = bpy.context.object
skeleton.install(body, correctives=False)
check(len(dental.parts_of(body)) == 3, "trois pièces dentaires après l'installation du rig")
old_parts = {p.name for p in dental.parts_of(body)}
old_tongue_uid = tongue(body).session_uid
keys = tongue(body).data.shape_keys
key = keys.key_blocks["langue_pointe_haut"]
key.value = 0.45
key.keyframe_insert(data_path="value", frame=6)
action_name = keys.animation_data.action.name
# autre travail de l'artiste : valeur posée à la main sur une autre forme, piste NLA, pilote
keys.key_blocks["langue_sortie"].value = 0.3
track = keys.animation_data.nla_tracks.new()
track.name = "Piste artiste"
fc = keys.driver_add('key_blocks["langue_etroite"].value')
fc.driver.type = "SCRIPTED"
fc.driver.expression = "0.25"
# la piste porte une bande réelle : on réutilise l'action principale comme bande (valable pour NLA)
strip = track.strips.new("Bande artiste", 1, keys.animation_data.action)
check(strip is not None, "une bande NLA est posée sur la langue")

human.set_value(body, "age", 3.0)
bpy.context.view_layer.update()
check(autoupdate.refresh(body), "la mise à jour automatique s'exécute au changement d'âge")
new_tongue = tongue(body)
check(new_tongue.session_uid != old_tongue_uid, "la langue a été régénérée (nouvel objet)")
keys = new_tongue.data.shape_keys
animation = keys.animation_data
check(animation is not None and animation.action is not None and animation.action.name == action_name, f"1. l'action d'origine est conservée ({animation.action.name if animation and animation.action else None})")
bpy.context.scene.frame_set(6)
check(abs(keys.key_blocks["langue_pointe_haut"].value - 0.45) < 1e-4, f"1. à l'image 6 la langue vaut 0,45 : {keys.key_blocks['langue_pointe_haut'].value:.3f}")
check(abs(keys.key_blocks["langue_sortie"].value - 0.3) < 1e-5, f"1. la valeur posée à la main (0,3) est conservée : {keys.key_blocks['langue_sortie'].value:.3f}")
check(animation is not None and any(t.name == "Piste artiste" and len(t.strips) == 1 for t in animation.nla_tracks), "2. la piste NLA est transférée avec sa bande")
check(animation is not None and any(d.data_path == 'key_blocks["langue_etroite"].value' for d in animation.drivers), "2. le pilote est transféré")
check(len([a for a in bpy.data.actions if a.name.startswith(action_name)]) == 1, "3. une seule action d'origine, sans doublon")
check(not [o for o in bpy.data.objects if o.name.endswith(".ancien")] and not [m for m in bpy.data.meshes if m.name.endswith(".ancien")], "3. aucun objet ni maillage résiduel de l'ancienne langue")

# 4. cycle de fichier
with tempfile.TemporaryDirectory() as directory:
    path = str(Path(directory) / "langue.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    reopened = next(o for o in bpy.data.objects if human.is_native(o))
    keys = tongue(reopened).data.shape_keys
    animation = keys.animation_data
    check(animation is not None and animation.action is not None and animation.action.name == action_name, "4. fichier rouvert : l'action de la langue est toujours là")
    check(any(fc.data_path == 'key_blocks["langue_pointe_haut"].value' and any(round(p.co[0]) == 6 and abs(p.co[1] - 0.45) < 1e-5 for p in fc.keyframe_points) for fc in (bpy.data.actions[action_name].layers[0].strips[0].channelbags[0].fcurves if action_name in bpy.data.actions else [])),
          "4. fichier rouvert : la clé (image 6, 0,45) est toujours là")
    check(abs(keys.key_blocks["langue_sortie"].value - 0.3) < 1e-5, "4. fichier rouvert : la valeur posée à la main est conservée")
    body = reopened

    # 5. B03 : panne pendant la régénération, à chacune des trois pièces
    before = {p.name: p.session_uid for p in dental.parts_of(body)}
    objects_before, meshes_before = {o.name for o in bpy.data.objects}, {m.name for m in bpy.data.meshes}
    original = dental._make_object
    for rank in (1, 2, 3):
        calls = [0]

        def broken(*args, _rank=rank, **kwargs):
            calls[0] += 1
            if calls[0] == _rank:
                raise RuntimeError(f"panne injectée à la pièce {_rank}")
            return original(*args, **kwargs)

        dental._make_object = broken
        mode_before = body.get(dental.DENTITION_KEY)
        try:
            human.set_value(body, "age", 1.0)
            try:
                dental.update(body, skeleton.rigs_of(body)[0])
                check(False, f"5. la panne injectée à la pièce {rank} est signalée")
            except RuntimeError:
                check(True, f"5. la panne injectée à la pièce {rank} est signalée")
        finally:
            dental._make_object = original
        parts = {p.name: p.session_uid for p in dental.parts_of(body)}
        check(len(parts) == 3 and set(parts) == set(before), f"5. panne rang {rank} : les trois pièces d'origine sont toujours là ({sorted(parts)})")
        check(body.get(dental.DENTITION_KEY) == mode_before, f"5. panne rang {rank} : mode de dentition inchangé")
        t_keys = tongue(body).data.shape_keys
        check(t_keys.animation_data is not None and t_keys.animation_data.action is not None, f"5. panne rang {rank} : l'animation de la langue est toujours là")
        check({o.name for o in bpy.data.objects} == objects_before and {m.name for m in bpy.data.meshes} == meshes_before, f"6. panne rang {rank} : aucun objet ni maillage résiduel")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
