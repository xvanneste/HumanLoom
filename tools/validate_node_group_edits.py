"""Audit B04 et B05 : le groupe de nœuds partagé « HL Human » et son diagnostic.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_node_group_edits.py

B04 (sonde `sondes-memoire.py`) : modifier la constante d'un nœud Math (0 -> 0,375) laissait la signature du groupe identique ; un nouvel humain réutilisait alors le groupe MODIFIÉ et héritait d'une
déformation propre à un autre. Critères : une constante, une courbe (Float Curve), le défaut d'une entrée ou un lien modifiés à topologie fixe empêchent la réutilisation du groupe ; le nouvel humain
reçoit un groupe identique à celui du fichier d'assets ; sans modification, deux humains partagent toujours le même groupe (pas de copie de 7 000 nœuds par humain).
B05 : après le retrait d'une entrée d'un groupe dont la compatibilité avait déjà été évaluée, le statut n'est plus « ok » ; lire ou écrire un réglage lève `HumanStateError` explicite (jamais
AttributeError) ; l'état est signalé par `group_state`."""
import sys
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension  # noqa: E402
from extension import human  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


fingerprint = getattr(human, "_graph_fingerprint", human._graph_signature)  # (repli : permet de rejouer ce test sur un ancien code pour établir la reproduction)
group_state = getattr(human, "group_state", lambda o: human.modifier_status(o)[0])


def group_of(obj):
    return obj.modifiers[human.MODIFIER_NAME].node_group


def fresh_fingerprint():
    with bpy.data.libraries.load(str(human.NODES_PATH), link=False) as (_, target):
        target.node_groups = [human.GROUP_NAME]
    group = target.node_groups[0]
    value = fingerprint(group)
    bpy.data.node_groups.remove(group)
    return value


reference = fresh_fingerprint()
bpy.ops.humanloom.create()
first = bpy.context.object
bpy.ops.humanloom.create()
second = bpy.context.object
check(group_of(first) == group_of(second), "B04 : sans modification, deux humains partagent le même groupe de nœuds")
check(fingerprint(group_of(first)) == reference, "B04 : l'empreinte du groupe partagé est celle du fichier d'assets")
started = time.perf_counter()
fingerprint(group_of(first))
print(f"INFO empreinte complète : {time.perf_counter() - started:.2f} s")

shared = group_of(first)
math_node = next(n for n in shared.nodes if n.bl_idname == "ShaderNodeMath" and not n.inputs[1].is_linked)
curve_node = next((n for n in shared.nodes if n.bl_idname == "ShaderNodeFloatCurve"), None)
cases = [("constante d'un nœud Math", lambda: setattr(math_node.inputs[1], "default_value", math_node.inputs[1].default_value + 0.375), lambda: setattr(math_node.inputs[1], "default_value", math_node.inputs[1].default_value - 0.375))]
if curve_node is not None:
    point = curve_node.mapping.curves[0].points[1] if len(curve_node.mapping.curves[0].points) > 1 else curve_node.mapping.curves[0].points[0]
    original = point.location[1]
    cases.append(("point d'une courbe", lambda: setattr(point, "location", (point.location[0], original + 0.2)), lambda: setattr(point, "location", (point.location[0], original))))
age_item = next(i for i in shared.interface.items_tree if i.item_type == "SOCKET" and i.name == "age" and i.in_out == "INPUT")
cases.append(("défaut d'une entrée", lambda: setattr(age_item, "default_value", age_item.default_value + 0.25), lambda: setattr(age_item, "default_value", age_item.default_value - 0.25)))
for label, edit, undo in cases:
    edit()
    check(human.shared_group() is None, f"B04 : {label} modifié(e) à topologie fixe : le groupe n'est plus réutilisable")
    count = len(bpy.data.node_groups)
    bpy.ops.humanloom.create()
    newcomer = bpy.context.object
    check(group_of(newcomer) != shared and fingerprint(group_of(newcomer)) == reference, f"B04 : {label} : le nouvel humain reçoit un groupe conforme au fichier d'assets")
    undo()
    check(fingerprint(shared) == reference, f"B04 : {label} : l'empreinte revient à celle des assets quand l'édition est annulée")
    for extra in [g for g in bpy.data.node_groups if g != shared and g.users == 1 and g == group_of(newcomer)]:
        newcomer.modifiers[human.MODIFIER_NAME].node_group = shared
        bpy.data.node_groups.remove(extra)
    check(len(bpy.data.node_groups) <= count, "B04 : aucun groupe superflu laissé par ce cas")

# B05
body = second
check(human.modifier_status(body)[0] == "ok" and abs(human.get_value(body, "age", -1.0) - 2.0) < 1e-6, "B05 : départ : état ok, âge lisible")
group = group_of(body)
group.interface.remove(next(i for i in group.interface.items_tree if i.item_type == "SOCKET" and i.name == "age"))
status = human.modifier_status(body)[0]
check(status != "ok", f"B05 : après retrait de l'entrée « age », le statut n'est plus « ok » ({status})")
check(group_state(body) in ("old", "custom"), f"B05 : l'état est signalé ({group_state(body)})")
for action, call in (("lecture", lambda: human.get_value(body, "age")), ("écriture", lambda: human.set_value(body, "age", 1.0))):
    try:
        call()
        check(False, f"B05 : la {action} d'un réglage d'un groupe incompatible est refusée")
    except human.HumanStateError:
        check(True, f"B05 : la {action} lève HumanStateError explicite")
    except Exception as error:  # noqa: BLE001
        check(False, f"B05 : la {action} lève {type(error).__name__} au lieu de HumanStateError")
check(body.humanloom.age == 0.0, "B05 : la façade (lecture d'interface) ne lève pas d'exception")

# B05 bis : remplacement d'une entrée par une autre (même nombre d'éléments)
import time  # noqa: E402
bpy.ops.humanloom.create()
swap = bpy.context.object
copy = group_of(swap).copy()
swap.modifiers[human.MODIFIER_NAME].node_group = copy
check(human.modifier_status(swap)[0] == "ok", "B05 bis : départ : groupe copié valide")
copy.interface.remove(next(i for i in copy.interface.items_tree if i.item_type == "SOCKET" and i.name == "age"))
copy.interface.new_socket(name="autre", in_out="INPUT", socket_type="NodeSocketFloat")
time.sleep(human.RECHECK_SECONDS + 0.1)
check(human.modifier_status(swap)[0] != "ok", "B05 bis : une entrée remplacée par une autre (même nombre d'éléments) est détectée au contrôle suivant")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
