"""Audit B01 : un groupe de nœuds PERSONNALISÉ de l'artiste sous le modificateur canonique « HL Human » ne doit jamais disparaître à l'ouverture, ni être remplacé sans son choix.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_custom_graph_preserved.py

Reproduction de l'auditeur (`scene-temoin.py`) : l'artiste remplace le groupe du modificateur « HL Human » par son graphe « Deformation artiste » (deux entrées géométrie) ; à l'ouverture, le minuteur de
chargement (`autoupdate._scan_timer`) le prenait pour un groupe ancien et le remplaçait, le graphe disparaissait du fichier. Critères :
  1. après l'ouverture et le rappel de chargement, le groupe de l'artiste est toujours là, utilisé par le modificateur, avec ses nœuds ; et il survit à une sauvegarde puis à une réouverture ;
  2. l'état est signalé comme ambigu (`human.group_state` = « custom ») : la mise à niveau n'est PAS faite en silence, une lecture de réglage lève `HumanStateError` explicite (pas d'AttributeError) ;
  3. la mise à niveau explicite (`upgrade_node_group(obj, confirm_custom=True)`) conserve le graphe de l'artiste (utilisateur factice, nom récupérable) et rend l'humain pilotable ;
  4. un groupe ancien RECONNU (copie du groupe livré dont des entrées manquent) reste mis à niveau en silence à l'ouverture (aucune régression) ;
  5. une panne pendant la mise à niveau restitue exactement l'état initial (même groupe, aucun groupe ni maillage résiduel)."""
import sys
import tempfile
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import autoupdate  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def custom_present():
    return any(g.get("audit_temoin") for g in bpy.data.node_groups)


def custom_group():
    group = bpy.data.node_groups.new("Deformation artiste", "GeometryNodeTree")
    group["audit_temoin"] = True
    group.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    group.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    one, two = group.nodes.new("NodeGroupInput"), group.nodes.new("NodeGroupOutput")
    group.links.new(one.outputs[0], two.inputs[0])
    return group


bpy.ops.humanloom.create()
artist = bpy.context.object
artist.name = "Audit-Artiste"
artist.modifiers[human.MODIFIER_NAME].node_group = custom_group()
nodes_before = len(artist.modifiers[human.MODIFIER_NAME].node_group.nodes)

with tempfile.TemporaryDirectory() as directory:
    path = str(Path(directory) / "artiste.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    check(custom_present(), "départ : le graphe de l'artiste est dans le fichier rouvert")
    autoupdate._scan_timer()  # même rappel que le minuteur enregistré par `load_post`
    obj = bpy.data.objects["Audit-Artiste"]
    modifier = obj.modifiers[human.MODIFIER_NAME]
    check(custom_present() and modifier.node_group is not None and modifier.node_group.get("audit_temoin") is True and len(modifier.node_group.nodes) == nodes_before,
          "1. après l'ouverture et le rappel de chargement, le graphe de l'artiste est toujours le groupe du modificateur")
    check(human.group_state(obj) == "custom", f"2. l'état est signalé « custom » : {human.group_state(obj)!r}")
    try:
        human.get_value(obj, "age")
        check(False, "2. la lecture d'un réglage lève une erreur explicite")
    except human.HumanStateError:
        check(True, "2. la lecture d'un réglage lève HumanStateError (pas d'AttributeError)")
    except Exception as error:  # noqa: BLE001
        check(False, f"2. erreur inattendue {error!r}")
    path2 = str(Path(directory) / "apres.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path2)
    bpy.ops.wm.open_mainfile(filepath=path2)
    autoupdate._scan_timer()
    check(custom_present(), "1. enregistré puis rouvert : le graphe de l'artiste est toujours dans le fichier")

    # 5. panne pendant la mise à niveau explicite : état initial restitué
    obj = bpy.data.objects["Audit-Artiste"]
    group_before = obj.modifiers[human.MODIFIER_NAME].node_group
    groups_before = sorted(g.name for g in bpy.data.node_groups)
    meshes_before = sorted(m.name for m in bpy.data.meshes)
    obj.data.attributes.remove(obj.data.attributes["b229"])  # une couche manque : la mise à niveau doit la recopier (et c'est là que la panne est injectée)
    attributes_before = sorted(a.name for a in obj.data.attributes)
    real_numpy = human.np

    class Broken:
        float32 = real_numpy.float32

        def __getattr__(self, name):
            raise RuntimeError("panne injectée pendant la copie des couches")

    human.np = Broken()
    try:
        human.upgrade_node_group(obj, confirm_custom=True)
        check(False, "5. la panne injectée est signalée")
    except RuntimeError:
        check(True, "5. la panne injectée est signalée")
    finally:
        human.np = real_numpy
    check(sorted(a.name for a in obj.data.attributes) == attributes_before, "5. aucune couche partiellement copiée ne reste")
    modifier = obj.modifiers[human.MODIFIER_NAME]
    check(modifier.node_group == group_before and group_before.name == "Deformation artiste", "5. le modificateur utilise toujours le groupe de l'artiste, sous son nom")
    check(sorted(g.name for g in bpy.data.node_groups) == groups_before and sorted(m.name for m in bpy.data.meshes) == meshes_before, "5. aucun groupe ni maillage résiduel après la panne")

    # 3. mise à niveau explicite : le graphe de l'artiste est conservé
    added = human.upgrade_node_group(obj, confirm_custom=True)
    check(added > 0 and human.group_state(obj) == "ok", f"3. mise à niveau explicite : {added} entrée(s), état {human.group_state(obj)!r}")
    kept = [g for g in bpy.data.node_groups if g.get("audit_temoin")]
    check(len(kept) == 1 and kept[0].use_fake_user, "3. le graphe de l'artiste est conservé (utilisateur factice) sous un nom récupérable")
    human.set_value(obj, "age", 1.0)
    check(abs(human.get_value(obj, "age") - 1.0) < 1e-6, "3. l'humain redevient pilotable")

# 4. groupe ancien reconnu : mis à niveau en silence
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.humanloom.create()
old_body = bpy.context.object
human.set_value(old_body, "age", 1.0)
modifier = old_body.modifiers[human.MODIFIER_NAME]
old = modifier.node_group.copy()  # copie du groupe livré
old.name = human.GROUP_NAME
old.interface.remove(next(i for i in old.interface.items_tree if i.item_type == "SOCKET" and i.name == "abs_definition"))
old.pop("hl_fingerprint", None)  # une bêta précédente ne portait que la signature de structure
old["hl_signature"] = human._graph_signature(old)  # une version ancienne porte l'empreinte de SA structure
modifier.node_group = old
human._COMPATIBLE.clear()
check(human.group_state(old_body) == "old", f"4. une copie du groupe livré à laquelle manque une entrée est reconnue « old » : {human.group_state(old_body)!r}")
autoupdate._scan_timer()
check(human.group_state(old_body) == "ok" and abs(human.get_value(old_body, "age") - 1.0) < 1e-6, "4. la mise à niveau silencieuse d'un groupe ancien reconnu fonctionne et conserve les valeurs")

# 4b. le même groupe ancien ÉDITÉ depuis son chargement (nœud ajouté) n'est plus reconnu : il appartient à l'artiste
edited = modifier.node_group.copy()
edited.name = human.GROUP_NAME
edited.nodes.new("GeometryNodeInputPosition")
edited.interface.remove(next(i for i in edited.interface.items_tree if i.item_type == "SOCKET" and i.name == "abs_definition"))
modifier.node_group = edited
human._COMPATIBLE.clear()
check(human.group_state(old_body) == "custom", f"4b. un groupe ancien édité depuis son chargement est « custom » : {human.group_state(old_body)!r}")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
