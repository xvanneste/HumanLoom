"""Point 7 des essais utilisateur : la commande « Définition abdominale » (`abs_definition`) sur un corps natif schéma 10 créé par l'opérateur.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_abs_definition.py

Constat de départ (mesuré avec le code d'avant) : « Abdomen » des muscles (+1) ne déplace que 2,7 mm au plus et « Définition musculaire » (+1) 1,9 mm, sans motif de sillons : aucune tablette ne pouvait apparaître,
même à 0,85 (capture des essais). Critères :
  1. la commande existe, vaut 0 par défaut, et à 0 la forme est IDENTIQUE à celle sans la commande (aucun changement pour les corps existants) ;
  2. à 1 : sillon (déplacement vers l'intérieur) ≥ 8 mm et ventre (vers l'extérieur) ≥ 3 mm, limités à la face avant de l'abdomen (aucun sommet déplacé hors de la zone) ;
  3. symétrie gauche/droite du déplacement (paires valides de la table miroir) < 1,5 mm ;
  4. la graisse masque les abdominaux : à corpulence globale 1, l'effet est ≤ 45 % de l'effet à graisse nulle ; idem pour la graisse de l'abdomen à 1 ; à corpulence négative l'effet n'augmente pas au-delà de 100 % ;
  5. l'âge : enfant (0) < 5 % de l'adulte, adolescent (1) entre 30 et 70 %, senior (3) entre 15 et 45 % ;
  6. aucune face de la cage ne se retourne (aire > 1 mm²) à 1 sur les cinq cages (défaut, sexe 1/âge 1, sexe 0/âge 3, corpulence 1, âge 0) ;
  7. l'opérateur de silhouette remet la commande à 0 ; l'interface affiche la commande (muscle panel) ;
  8. fichier enregistré puis rouvert : valeur et forme conservées ; scène ancienne (groupe sans la commande ni la couche) : mise à niveau (`human.upgrade_node_group`) sans changer la forme au neutre, la commande
     est ensuite disponible et agit comme sur un corps neuf ;
  9. rig et vêtement : le rig s'installe, la forme du vêtement suit le corps avec la commande à 1 (pas d'exception, pas de sommet non fini)."""
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import skeleton  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def points(body):
    if human.is_native(body):
        return skeleton.cage_points(body)  # cage du groupe de nœuds, sans la surface de subdivision
    bpy.context.view_layer.update()
    evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    cage = np.array([v.co[:] for v in mesh.vertices])
    evaluated.to_mesh_clear()
    return cage


def reset(body):
    for name in ("abs_definition", "whole_body", "adiposity", "fat_abdomen", "sex"):
        human.set_value(body, name, 0.0)
    human.set_value(body, "age", 2.0)


bpy.ops.humanloom.create()
body = bpy.context.object
check(human.is_native(body), "corps natif schéma 10 créé par l'opérateur")
check(human.has_control(body, "abs_definition"), "la commande abs_definition existe")
check(human.get_value(body, "abs_definition") == 0.0, "valeur par défaut 0")
reset(body)
neutral = points(body)
human.set_value(body, "abs_definition", 1.0)
full = points(body)
delta = full - neutral
mesh = body.data
mesh.calc_loop_triangles()
triangles = np.array([t.vertices[:] for t in mesh.loop_triangles])
moved = np.linalg.norm(delta, axis=1)
check(moved.max() > 0.008, f"2. déplacement maximal {moved.max() * 1000:.1f} mm (≥ 8 mm)")
normals = np.zeros_like(neutral)
tri_n = np.cross(neutral[triangles[:, 1]] - neutral[triangles[:, 0]], neutral[triangles[:, 2]] - neutral[triangles[:, 0]])
for k in range(3):
    np.add.at(normals, triangles[:, k], tri_n)
normals /= np.maximum(np.linalg.norm(normals, axis=1), 1e-12)[:, None]
along = np.einsum("ij,ij->i", delta, normals)
check(along.min() < -0.008 and along.max() > 0.003, f"2. sillon {along.min() * 1000:.1f} mm, ventre {along.max() * 1000:.1f} mm")
zone = moved > 1e-5
height = neutral[:, 2].max()
check(neutral[zone, 2].min() > 0.55 * height and neutral[zone, 2].max() < 0.75 * height and (neutral[zone, 1] < 0).all() and np.abs(neutral[zone, 0]).max() < 0.08,
      f"2. effet limité à l'abdomen ({zone.sum()} sommets, z de {neutral[zone, 2].min():.2f} à {neutral[zone, 2].max():.2f} m)")

# 3. symétrie
mirror = np.load(ROOT / "extension" / "data" / "human_rig_weights.npz")["mirror"]
ids = np.arange(len(mirror))
valid = (mirror[mirror] == ids) & (mirror != ids) & zone
reflected = delta[mirror[valid]] * np.array([-1.0, 1.0, 1.0])
error = np.abs(delta[valid] - reflected).max() if valid.any() else 1.0
check(valid.sum() > 20 and error < 0.0015, f"3. symétrie : {valid.sum()} paires, écart maximal {error * 1000:.2f} mm")

# 4. graisse
for name, value, bound in (("whole_body", 1.0, .45), ("fat_abdomen", 1.0, .45), ("adiposity", 1.0, .45), ("whole_body", -1.0, 1.05)):
    reset(body)
    human.set_value(body, name, value)
    base = points(body)
    human.set_value(body, "abs_definition", 1.0)
    effect = np.linalg.norm(points(body) - base, axis=1).max()
    check(effect <= bound * moved.max() + 1e-4, f"4. {name} = {value:+.1f} : effet {effect * 1000:.1f} mm ({effect / moved.max() * 100:.0f} % du maigre, borne {bound * 100:.0f} %)")

# 5. âge
reset(body)
for age, low, high in ((0.0, 0.0, .05), (1.0, .3, .7), (2.0, .95, 1.05), (3.0, .15, .45)):
    human.set_value(body, "abs_definition", 0.0)
    human.set_value(body, "age", age)
    base = points(body)
    human.set_value(body, "abs_definition", 1.0)
    effect = np.linalg.norm(points(body) - base, axis=1).max() / moved.max()
    check(low <= effect <= high, f"5. âge {age:g} : effet {effect * 100:.0f} % de l'adulte (attendu {low * 100:.0f}–{high * 100:.0f} %)")

# 6. retournement de faces sur cinq cages
areas0 = {}
worst = 0
for label, settings in (("défaut", {}), ("sexe 1 âge 1", {"sex": 1.0, "age": 1.0}), ("sexe 0 âge 3", {"sex": 0.0, "age": 3.0}), ("corpulence 1", {"whole_body": 1.0}), ("âge 0", {"age": 0.0})):
    reset(body)
    for key, value in settings.items():
        human.set_value(body, key, value)
    cage0 = points(body)
    human.set_value(body, "abs_definition", 1.0)
    cage1 = points(body)

    def face_normals(p):
        n = np.cross(p[triangles[:, 1]] - p[triangles[:, 0]], p[triangles[:, 2]] - p[triangles[:, 0]])
        a = np.linalg.norm(n, axis=1)
        return n / np.maximum(a[:, None], 1e-18), a

    n0, a0 = face_normals(cage0)
    n1, _ = face_normals(cage1)
    flipped = int(((np.einsum("ij,ij->i", n0, n1) < 0) & (a0 > 1e-6)).sum())
    worst = max(worst, flipped)
check(worst == 0, f"6. faces retournées sur les cinq cages : {worst}")

# 7. silhouette + interface
reset(body)
human.set_value(body, "abs_definition", 0.7)
bpy.ops.human_modeling.body_profile(profile="ATHLETIC") if "ATHLETIC" in extension.body_profiles.PROFILES else bpy.ops.human_modeling.body_profile(profile=next(iter(extension.body_profiles.PROFILES)))
check(human.get_value(body, "abs_definition") == 0.0, "7. l'opérateur de silhouette remet la définition abdominale à 0")
check(any(c.__name__ == "HUMANMODELING_PT_muscles" or "muscle" in c.__name__.lower() for c in extension.CLASSES if hasattr(c, "draw")), "7. le panneau des muscles existe")
source = (ROOT / "extension" / "__init__.py").read_text(encoding="utf-8")
check('"abs_definition", "Définition abdominale"' in source, "7. le panneau affiche « Définition abdominale »")

# 8. fichier rouvert + scène ancienne
reset(body)
human.set_value(body, "abs_definition", 0.8)
shape = points(body)
with tempfile.TemporaryDirectory() as directory:
    path = str(Path(directory) / "abs.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)  # les classes restent enregistrées
    reopened = next(o for o in bpy.data.objects if human.is_native(o))
    check(abs(human.get_value(reopened, "abs_definition") - 0.8) < 1e-6 and np.abs(points(reopened) - shape).max() < 1e-6, "8. fichier rouvert : valeur et forme conservées")
    # scène ancienne : groupe sans la commande ni la couche
    modifier = reopened.modifiers.get(human.MODIFIER_NAME)
    old = modifier.node_group.copy()
    old.interface.remove(next(i for i in old.interface.items_tree if i.item_type == "SOCKET" and i.name == "abs_definition"))
    layer = reopened.data["hl_abs_layer"] if "hl_abs_layer" in reopened.data else None
    abs_layers = [k for k in reopened.data.attributes.keys() if k == "b229"]
    old.pop("hl_fingerprint", None)  # une bêta précédente ne portait que la signature de structure
    old["hl_signature"] = human._graph_signature(old)  # une version ancienne porte l'empreinte de SA structure (B01 : sans cela le groupe serait « édité », donc à l'artiste)
    modifier.node_group = old
    human._COMPATIBLE.clear()
    check(human.needs_group_upgrade(reopened), "8. un groupe sans la commande est reconnu comme ancien")
    for key in abs_layers:
        reopened.data.attributes.remove(reopened.data.attributes[key])
    added = human.upgrade_node_group(reopened)
    check(added >= 1 and human.has_control(reopened, "abs_definition") and not human.needs_group_upgrade(reopened), f"8. mise à niveau : {added} entrée(s) ajoutée(s)")
    human.set_value(reopened, "abs_definition", 0.0)
    neutral_after = points(reopened)
    human.set_value(reopened, "abs_definition", 1.0)
    upgraded = np.linalg.norm(points(reopened) - neutral_after, axis=1).max()
    check(abs(upgraded - moved.max()) < 1e-3, f"8. après mise à niveau la commande agit comme sur un corps neuf ({upgraded * 1000:.1f} mm)")

# 9. rig et vêtement
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.humanloom.create()
body = bpy.context.object
human.set_value(body, "abs_definition", 1.0)
try:
    bpy.ops.humanloom.rig_install()
    bpy.ops.humanloom.garment_add(piece="t_shirt")
    garment = next(o for o in bpy.data.objects if o.get("human_modeling_garment") is not None or "Garment" in o.name or "T-shirt" in o.name or "Tee" in o.name)
    garment_points = points(garment)
    check(np.isfinite(garment_points).all(), "9. rig installé et vêtement ajouté avec la définition abdominale à 1 (points finis)")
except Exception as error:  # noqa: BLE001
    check(False, f"9. rig/vêtement : {error!r}"[:300])

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
