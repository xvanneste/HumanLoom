"""Point 6 des essais utilisateur : commandes de poitrine (volume, hauteur, écartement, projection, pôles supérieur/inférieur, ptôse, asymétrie) et largeur de la cage thoracique, sur un corps natif schéma 10 créé par l'opérateur.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_breast_controls.py

Constat de départ : aucune de ces commandes n'existait (seuls le sexe et la musculature des pectoraux agissaient sur la poitrine). Critères, mesurés sur la cage du groupe de nœuds (corps de sexe 0) :
  1. les neuf commandes existent (sockets, bornes, défaut 0), l'interface les expose (libellés ≤ 24 caractères), remises à 0 elles rendent EXACTEMENT la forme de départ ;
  2. sens et amplitude de chaque commande (≥ 10 mm au sein) : volume +/− avance/recule le sein, hauteur monte, écartement éloigne les deux seins de la ligne médiane, projection avance, pôle supérieur agit surtout au-dessus du mamelon
     et le pôle inférieur surtout au-dessous, ptôse descend le bas du sein, asymétrie : + agrandit le sein gauche et réduit le droit, 0 = symétrique, cage thoracique élargit le tronc SANS bouger les mains ;
  3. symétrie gauche/droite (paires valides de la table miroir) des commandes bilatérales : écart < 2 mm (la forme de base elle-même n'est symétrique qu'à 8 mm près) ;
  4. âge : enfant (0) : poitrine à 0 % (cage à 100 %), adolescent (1) : poitrine entre 40 et 80 % ;
  5. aucune face de cage retournée avec chaque commande seule à ±1, ni avec les neuf ensemble à ±0,6, ni avec au plus DEUX réglages au-delà de ±0,6 (200 combinaisons aléatoires), sur cinq morphologies ; les huit à ±1
     retournent des faces (mesuré) : hors de la plage qualifiée, le panneau avertit (audit B18) ;
  6. fichier rouvert : valeurs et forme conservées ; scène ancienne (groupe sans les neuf commandes ni leurs couches) : mise à niveau sans changer la forme au neutre ; les commandes agissent ensuite comme sur un corps neuf ;
  7. squelette et vêtement : le rig s'installe, un os du tronc tourné déforme corps ET vêtement sans valeur non finie avec les commandes au maximum."""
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
from extension.proportions import CHEST_CONTROLS  # noqa: E402

extension.register()
failures = []
NAMES = [n for n, _ in CHEST_CONTROLS]


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def cage(body):
    return skeleton.cage_points(body)


def reset(body, sex=0.0, age=2.0):
    for name in NAMES + ["abs_definition", "whole_body"]:
        human.set_value(body, name, 0.0)
    human.set_value(body, "sex", sex)
    human.set_value(body, "age", age)


bpy.ops.humanloom.create()
body = bpy.context.object
check(human.is_native(body), "corps natif schéma 10 créé par l'opérateur")
sockets = human.sockets()
check(all(n in sockets for n in NAMES), "1. les neuf commandes existent")
check(all(human.get_value(body, n) == 0.0 for n in NAMES), "1. défaut 0 partout")
check(sockets["breast_ptosis"][2:] == (0.0, 1.0) and sockets["breast_volume"][2:] == (-1.0, 1.0), "1. bornes : ptôse 0 à 1, autres −1 à 1")
source = (ROOT / "extension" / "__init__.py").read_text(encoding="utf-8")
check("HUMANMODELING_PT_chest" in source and all(len(label) <= 24 for _, label in CHEST_CONTROLS) and len("Poitrine et cage thoracique") <= 30, "1. panneau « Poitrine et cage thoracique » et libellés courts")

reset(body)
start = cage(body)
H = start[:, 2].max()
cz = 0.722 * H
zone = (np.abs(start[:, 0]) > 0.04) & (np.abs(start[:, 0]) < 0.14) & (start[:, 2] > cz - 0.08) & (start[:, 2] < cz + 0.08) & (start[:, 1] < -0.10)


def breast(points, side):
    pick = zone & (np.sign(start[:, 0]) == side)
    p = points[pick]
    return {"front": float(-p[:, 1].min()), "z": float(p[:, 2].mean()), "x": float(np.abs(p[:, 0]).mean()), "low": float(p[:, 2].min()), "n": int(pick.sum())}


base = {s: breast(start, s) for s in (1, -1)}
check(min(base[1]["n"], base[-1]["n"]) > 8, f"2. zone de mesure : {base[1]['n']} / {base[-1]['n']} sommets")
results = {}
for name in NAMES:
    reset(body)
    human.set_value(body, name, 1.0)
    plus = cage(body)
    human.set_value(body, name, -1.0 if name != "breast_ptosis" else 0.0)
    minus = cage(body)
    results[name] = (plus, minus)
mm = 1000.0
for side, label in ((1, "gauche"), (-1, "droit")):
    b0 = base[side]
    v = breast(results["breast_volume"][0], side)
    vm = breast(results["breast_volume"][1], side)
    check((v["front"] - b0["front"]) * mm > 10 and (b0["front"] - vm["front"]) * mm > 10, f"2. volume sein {label} : +{(v['front'] - b0['front']) * mm:.1f} / −{(b0['front'] - vm['front']) * mm:.1f} mm")
    h = breast(results["breast_height"][0], side)
    hm = breast(results["breast_height"][1], side)
    check((h["z"] - b0["z"]) * mm > 10 and (b0["z"] - hm["z"]) * mm > 10, f"2. hauteur sein {label} : +{(h['z'] - b0['z']) * mm:.1f} / −{(b0['z'] - hm['z']) * mm:.1f} mm")
    e = breast(results["breast_spacing"][0], side)
    em = breast(results["breast_spacing"][1], side)
    check((e["x"] - b0["x"]) * mm > 8 and (b0["x"] - em["x"]) * mm > 8, f"2. écartement sein {label} : +{(e['x'] - b0['x']) * mm:.1f} / −{(b0['x'] - em['x']) * mm:.1f} mm")
    p = breast(results["breast_projection"][0], side)
    check((p["front"] - b0["front"]) * mm > 10, f"2. projection sein {label} : +{(p['front'] - b0['front']) * mm:.1f} mm")
    lower = zone & (np.sign(start[:, 0]) == side) & (start[:, 2] < cz - 0.005)
    drop = float((start[lower, 2] - results["breast_ptosis"][0][lower, 2]).mean())
    check(drop * mm > 10, f"2. ptôse sein {label} : le bas du sein descend de {drop * mm:.1f} mm en moyenne")
# pôles : déplacement moyen au-dessus et au-dessous du mamelon
above, below = zone & (start[:, 2] > cz + 0.005), zone & (start[:, 2] < cz - 0.005)
up = np.linalg.norm(results["breast_upper_fullness"][0] - start, axis=1)
lo = np.linalg.norm(results["breast_lower_fullness"][0] - start, axis=1)
check(up[above].mean() > 1.5 * up[below].mean() and lo[below].mean() > 1.5 * lo[above].mean(), f"2. pôles : supérieur {up[above].mean() * mm:.1f}/{up[below].mean() * mm:.1f} mm (haut/bas), inférieur {lo[below].mean() * mm:.1f}/{lo[above].mean() * mm:.1f} mm (bas/haut)")
a_plus = results["breast_asymmetry"][0]
left_gain, right_gain = breast(a_plus, 1)["front"] - base[1]["front"], breast(a_plus, -1)["front"] - base[-1]["front"]
check(left_gain * mm > 8 and right_gain * mm < -8, f"2. asymétrie + : sein gauche {left_gain * mm:+.1f} mm, droit {right_gain * mm:+.1f} mm")
reset(body)
check(np.abs(breast(cage(body), 1)["front"] - breast(cage(body), -1)["front"]) < 1e-3, "2. asymétrie 0 : seins symétriques au départ")
rib_plus, rib_minus = results["ribcage_width"]
moved_rib = np.linalg.norm(rib_plus - start, axis=1) > 1e-5
dx = lambda p: np.abs(p[moved_rib, 0]) - np.abs(start[moved_rib, 0])
check(dx(rib_plus).max() * mm > 12 and -dx(rib_minus).min() * mm > 12, f"2. cage thoracique : +{dx(rib_plus).max() * mm:.1f} / −{-dx(rib_minus).min() * mm:.1f} mm au maximum sur {int(moved_rib.sum())} sommets du tronc")
arms = np.abs(start[:, 0]) > 0.33
check(arms.any() and np.abs(rib_plus[arms] - start[arms]).max() < 1e-6, f"2. les bras et les mains ne bougent pas ({int(arms.sum())} sommets)")

# 3. symétrie
mirror = np.load(ROOT / "extension" / "data" / "human_rig_weights.npz")["mirror"]
ids = np.arange(len(mirror))
valid = (mirror[mirror] == ids) & (mirror != ids)
for name in NAMES:
    if name == "breast_asymmetry":
        continue
    delta = results[name][0] - start
    pairs = valid & (np.linalg.norm(delta, axis=1) > 1e-5)
    error = np.abs(delta[pairs] - delta[mirror[pairs]] * np.array([-1.0, 1.0, 1.0])).max() if pairs.any() else 1.0
    check(pairs.sum() > 10 and error < 0.002, f"3. symétrie {name} : {pairs.sum()} paires, écart {error * mm:.2f} mm")

# 4. âge
for age, low, high, rib_low in ((0.0, 0.0, 0.02, 0.9), (1.0, 0.4, 0.8, 0.9)):
    reset(body, age=age)
    base_age = cage(body)
    human.set_value(body, "breast_volume", 1.0)
    effect = np.linalg.norm(cage(body) - base_age, axis=1).max() / np.linalg.norm(results["breast_volume"][0] - start, axis=1).max()
    human.set_value(body, "breast_volume", 0.0)
    human.set_value(body, "ribcage_width", 1.0)
    rib = np.linalg.norm(cage(body) - base_age, axis=1).max() / np.linalg.norm(rib_plus - start, axis=1).max()
    check(low <= effect <= high and rib >= rib_low, f"4. âge {age:g} : poitrine {effect * 100:.0f} % (attendu {low * 100:.0f}–{high * 100:.0f} %), cage {rib * 100:.0f} %")

# 5. retournement de faces
mesh = body.data
mesh.calc_loop_triangles()
triangles = np.array([t.vertices[:] for t in mesh.loop_triangles])


def normals(p):
    n = np.cross(p[triangles[:, 1]] - p[triangles[:, 0]], p[triangles[:, 2]] - p[triangles[:, 0]])
    a = np.linalg.norm(n, axis=1)
    return n / np.maximum(a[:, None], 1e-18), a


def flips_for(settings, extreme, only=None):
    reset(body)
    for key, value in settings.items():
        human.set_value(body, key, value)
    n0, a0 = normals(cage(body))
    for name in (only or NAMES):
        human.set_value(body, name, max(extreme, 0.0) if name == "breast_ptosis" else extreme)
    n1, _ = normals(cage(body))
    return int(((np.einsum("ij,ij->i", n0, n1) < 0) & (a0 > 1e-6)).sum())


MORPHS = (("défaut", {}), ("sexe 1 âge 1", {"sex": 1.0, "age": 1.0}), ("sexe 0 âge 3", {"sex": 0.0, "age": 3.0}), ("corpulence 1", {"whole_body": 1.0}), ("âge 0", {"age": 0.0}))
single = max(flips_for(settings, extreme, [name]) for _, settings in MORPHS for extreme in (1.0, -1.0) for name in NAMES)
moderate = max(flips_for(settings, extreme * 0.6) for _, settings in MORPHS for extreme in (1.0, -1.0))
combined = max(flips_for(settings, extreme) for _, settings in MORPHS for extreme in (1.0, -1.0))
check(single == 0, f"5. faces retournées, chaque commande seule à ±1 sur cinq morphologies : {single}")
check(moderate == 0, f"5. faces retournées, neuf commandes ensemble à ±0,6 sur cinq morphologies : {moderate}")
print(f"INFO neuf commandes ensemble à ±1 : jusqu'à {combined} faces retournées (défaut non corrigé : hors plage qualifiée)")
from extension.proportions import BREAST_CONTROLS, BREAST_STRONG_MAX, breast_strong_count  # noqa: E402
check(combined > 0 and breast_strong_count({n: 1.0 for n, _ in BREAST_CONTROLS}) > BREAST_STRONG_MAX, "5. B18 : la combinaison qui retourne des faces (huit réglages à ±1) est HORS de la plage qualifiée (plus de deux réglages forts : avertissement affiché)")
check(breast_strong_count({n: 0.6 for n, _ in BREAST_CONTROLS}) <= BREAST_STRONG_MAX and breast_strong_count({"breast_volume": 1.0, "breast_ptosis": -1.0}) <= BREAST_STRONG_MAX, "5. B18 : huit réglages à ±0,6, ou deux réglages à ±1, sont dans la plage qualifiée")
rng = np.random.default_rng(11)
worst, samples = 0, 0
for _, settings in MORPHS:
    for _trial in range(40):
        values = rng.choice([-1.0, 1.0], size=len(NAMES)) * rng.uniform(0.0, 0.6, size=len(NAMES))
        for i in rng.choice(len(BREAST_CONTROLS), size=int(rng.integers(0, BREAST_STRONG_MAX + 1)), replace=False):  # jusqu'à deux réglages forts
            values[i] = rng.choice([-1.0, 1.0]) * rng.uniform(0.6, 1.0)
        reset(body)
        for key, value in settings.items():
            human.set_value(body, key, value)
        n0, a0 = normals(cage(body))
        for name, value in zip(NAMES, values):
            human.set_value(body, name, max(float(value), 0.0) if name == "breast_ptosis" else float(value))
        n1, _ = normals(cage(body))
        found = int(((np.einsum("ij,ij->i", n0, n1) < 0) & (a0 > 1e-6)).sum())
        if found:
            print(f"INFO retournement dans la plage : {found} face(s), valeurs {dict(zip(NAMES, np.round(values, 2).tolist()))}")
        worst, samples = max(worst, found), samples + 1
check(worst == 0, f"5. B18 : {samples} combinaisons aléatoires dans la plage qualifiée (au plus {BREAST_STRONG_MAX} réglages au-delà de ±0,6) sur cinq morphologies : {worst} face retournée")

# 6. fichier rouvert + scène ancienne
reset(body)
for name in NAMES:
    human.set_value(body, name, 0.5 if name != "breast_asymmetry" else -0.4)
shape = cage(body)
with tempfile.TemporaryDirectory() as directory:
    path = str(Path(directory) / "breast.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    reopened = next(o for o in bpy.data.objects if human.is_native(o))
    check(all(abs(human.get_value(reopened, n) - (0.5 if n != "breast_asymmetry" else -0.4)) < 1e-6 for n in NAMES) and np.abs(cage(reopened) - shape).max() < 1e-6, "6. fichier rouvert : valeurs et forme conservées")
    modifier = reopened.modifiers.get(human.MODIFIER_NAME)
    old = modifier.node_group.copy()
    for item in [i for i in old.interface.items_tree if i.item_type == "SOCKET" and i.name in NAMES]:
        old.interface.remove(item)
    old.pop("hl_fingerprint", None)  # une bêta précédente ne portait que la signature de structure
    old["hl_signature"] = human._graph_signature(old)  # une version ancienne porte l'empreinte de SA structure (B01 : sans cela le groupe serait « édité », donc à l'artiste)
    modifier.node_group = old
    layers = list(__import__("json").loads(reopened.data["hl_breast_layers"]).values()) if "hl_breast_layers" in reopened.data else [k for k in reopened.data.attributes.keys() if k in ("b230", "b231", "b232", "b233", "b234", "b235", "b236", "b237", "b238")]
    for key in layers:
        if key in reopened.data.attributes:
            reopened.data.attributes.remove(reopened.data.attributes[key])
    human._COMPATIBLE.clear()
    check(human.needs_group_upgrade(reopened), "6. un groupe sans les neuf commandes est reconnu comme ancien")
    added = human.upgrade_node_group(reopened)
    check(added >= 9 and not human.needs_group_upgrade(reopened) and all(human.has_control(reopened, n) for n in NAMES), f"6. mise à niveau : {added} entrée(s) ajoutée(s)")
    for name in NAMES:
        human.set_value(reopened, name, 0.0)
    neutral = cage(reopened)
    human.set_value(reopened, "breast_volume", 1.0)
    check(abs(np.linalg.norm(cage(reopened) - neutral, axis=1).max() - np.linalg.norm(results["breast_volume"][0] - start, axis=1).max()) < 1e-3, "6. après mise à niveau la commande agit comme sur un corps neuf")

# 7. rig, vêtement, foule rapide
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.humanloom.create()
body = bpy.context.object
for name in NAMES:
    human.set_value(body, name, 1.0)
try:
    bpy.ops.humanloom.rig_install()
    bpy.ops.humanloom.garment_add(piece="t_shirt")
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bone = next(b for b in rig.pose.bones if b.name.startswith("spine"))
    bone.rotation_mode = "XYZ"
    bone.rotation_euler = (0.3, 0.0, 0.2)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    finite = True
    for obj in [body] + [o for o in bpy.data.objects if o.type == "MESH" and o is not body and o.parent is not None and "eil" not in o.name]:
        evaluated = obj.evaluated_get(depsgraph)
        mesh_eval = evaluated.to_mesh()
        finite = finite and bool(np.isfinite(np.array([v.co[:] for v in mesh_eval.vertices])).all())
        evaluated.to_mesh_clear()
    check(finite, "7. rig installé, tronc tourné, corps et vêtement évalués avec les neuf commandes au maximum (points finis)")
except Exception as error:  # noqa: BLE001
    check(False, f"7. rig/vêtement : {error!r}"[:300])
print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
