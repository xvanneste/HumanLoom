"""Poitrine (neuf commandes) et largeur de la cage thoracique, ajoutées APRÈS les commandes existantes du groupe « HL Human » (lot T1, point 6).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/build_breast_controls.py -- <human_nodes_entree.blend> <human_nodes_sortie.blend> <human_sockets_sortie.json> [--report r.json]

Commandes (un déplacement par commande, couche `b<n>` calculée sur la cage PAR DÉFAUT, positif = sens du nom) :
  breast_volume          volume : déplacement le long de la normale (±22 mm au centre) ;
  breast_height          hauteur de position du sein sur le thorax (±25 mm) ;
  breast_spacing         écartement des seins (distance inter-mamelonnaire, ±20 mm par sein) ;
  breast_projection      projection : avancée du sein, plus concentrée que le volume (±20 mm) ;
  breast_upper_fullness  plénitude du pôle supérieur (au-dessus du mamelon, ±18 mm) ;
  breast_lower_fullness  plénitude du pôle inférieur (au-dessous du mamelon, ±18 mm) ;
  breast_ptosis          ptôse (0 à 1) : le tissu descend (−30 mm), le pôle inférieur s'avance (6 mm), le pôle supérieur se creuse (6 mm) ;
  breast_asymmetry       asymétrie facultative (−1 à 1) : + agrandit le sein gauche (+x) et réduit le droit de la même quantité ; 0 = symétrique (défaut) ;
  ribcage_width          largeur de la cage thoracique (±18 mm de chaque côté), pondérée par les poids du squelette (tronc seulement : les bras ne bougent pas).
Zone du sein : gaussienne centrée à |x| = 80 mm et 0,722 de la stature (niveau du mamelon mesuré sur la cage par défaut, x = 65 mm ; 99 mm pour la cage « femme » : le centre est un compromis entre sexes),
rayons 85 mm (x) et 75 mm (z), face avant seulement. Dans le groupe, chaque effet est multiplié par une courbe d'âge (poitrine : enfant 0, adolescent 0,6, adulte 1, senior 0,9 ; cage thoracique : constante 1).
Références (règles de morphologie ; aucune donnée tierce embarquée ; amplitudes artistiques NON calibrées cliniquement, voir `extension/CREDITS.md`) :
  - ligne mamelonnaire : distance fourchette sternale-mamelon ~20 cm et distance inter-mamelonnaire ~20-23 cm chez des femmes adultes (études d'anthropométrie du sein, PMC6908378, PMC6756646) ; hauteur du mamelon ~0,72 de la stature (cage par défaut) ;
  - rapport pôle supérieur/pôle inférieur proche de 45:55 et mamelon orienté vers le haut (~20°) : Mallucci et Branford, J Plast Reconstr Aesthet Surg 2012 (lu via des sources secondaires, original non relu) ;
  - ptôse : position du mamelon par rapport au sillon sous-mammaire, grades de Regnault, Clin Plast Surg 1976;3(2):193-203 (résumés lus, original non relu).
Aucune face ne doit se retourner (aire > 1 mm²) à ±1 sur les cages d'essai : l'amplitude de la commande est réduite tant que c'est le cas."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ARGS = sys.argv[sys.argv.index("--") + 1:]
SOURCE, OUT, SOCKETS_OUT = Path(ARGS[0]).resolve(), Path(ARGS[1]).resolve(), Path(ARGS[2]).resolve()
REPORT = Path(ARGS[ARGS.index("--report") + 1]).resolve() if "--report" in ARGS else None

import extension as addon  # noqa: E402
from extension import human as human_module  # noqa: E402
from extension.animation import skeleton  # noqa: E402

MM = 1e-3
CENTER_X, CENTER_Z_FRACTION, RADIUS_X, RADIUS_Z = 0.080, 0.722, 0.085, 0.075
BREAST_AGE = ((0.0, 0.0), (1 / 3, 0.6), (2 / 3, 1.0), (1.0, 0.9))
FLAT_AGE = ((0.0, 1.0), (1.0, 1.0))
COMMANDS = (  # nom, minimum, maximum, courbe d'âge
    ("breast_volume", -1.0, 1.0, BREAST_AGE), ("breast_height", -1.0, 1.0, BREAST_AGE), ("breast_spacing", -1.0, 1.0, BREAST_AGE), ("breast_projection", -1.0, 1.0, BREAST_AGE),
    ("breast_upper_fullness", -1.0, 1.0, BREAST_AGE), ("breast_lower_fullness", -1.0, 1.0, BREAST_AGE), ("breast_ptosis", 0.0, 1.0, BREAST_AGE), ("breast_asymmetry", -1.0, 1.0, BREAST_AGE),
    ("ribcage_width", -1.0, 1.0, FLAT_AGE),
)

addon.register()
bpy.ops.humanloom.create()
body = bpy.context.object
skeleton.install(body)
mesh_body = body.data
mesh_body.calc_loop_triangles()
triangles = np.array([t.vertices[:] for t in mesh_body.loop_triangles])
P = skeleton.cage_points(body)
count = len(P)
DEFAULTS = {k: human_module.get_value(body, k) for k in ("sex", "age")}
CAGES = [P]
for _params in ({"sex": 1.0, "age": 1.0}, {"sex": 0.0, "age": 3.0}, {"sex": 0.0, "age": 2.0}):
    for _k, _v in _params.items():
        human_module.set_value(body, _k, _v)
    CAGES.append(skeleton.cage_points(body))
for _k, _v in DEFAULTS.items():
    human_module.set_value(body, _k, _v)
HEIGHT = float(P[:, 2].max())
rig = np.load(ROOT / "extension" / "data" / "human_rig_weights.npz", allow_pickle=False)
trunk_bones = [i for i, n in enumerate(rig["names"]) if str(n).startswith(("spine", "pelvis"))]
TRUNK = np.where(np.isin(rig["idx"], trunk_bones), rig["w"], 0.0).sum(axis=1)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def geometry(points):
    n = np.cross(points[triangles[:, 1]] - points[triangles[:, 0]], points[triangles[:, 2]] - points[triangles[:, 0]])
    a = np.linalg.norm(n, axis=1)
    return n / np.maximum(a[:, None], 1e-18), a


GEOMETRY = [geometry(cage) for cage in CAGES]


def flips(delta):
    worst = 0
    for cage, (n0, a0) in zip(CAGES, GEOMETRY):
        n1, _ = geometry(cage + delta)
        worst = max(worst, int(((np.einsum("ij,ij->i", n0, n1) < 0) & (a0 > 1e-6)).sum()))
    return worst


def vertex_normals(points):
    n, a = geometry(points)
    out = np.zeros((count, 3))
    for k in range(3):
        np.add.at(out, triangles[:, k], n * a[:, None])
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-18)[:, None]


N = vertex_normals(P)
x, y, z = P[:, 0], P[:, 1], P[:, 2]
cz = CENTER_Z_FRACTION * HEIGHT
front = smooth((-N[:, 1] - 0.15) / 0.4) * (y < 0.0) * TRUNK.clip(0, 1)
gauss = np.exp(-(((np.abs(x) - CENTER_X) / RADIUS_X) ** 2 + ((z - cz) / RADIUS_Z) ** 2))
LEFT, RIGHT = smooth(x / 0.02), smooth(-x / 0.02)
w = gauss * front
w_narrow = np.exp(-1.8 * (((np.abs(x) - CENTER_X) / RADIUS_X) ** 2 + ((z - cz) / RADIUS_Z) ** 2)) * front
upper = smooth((z - cz + 0.01) / 0.04)
sign_x = np.sign(x) * smooth(np.abs(x) / 0.02)
zeros = np.zeros(count)
layers = {
    "breast_volume": N * (0.022 * w)[:, None],
    "breast_height": np.stack([zeros, zeros, 0.025 * w], axis=1),
    "breast_spacing": np.stack([0.020 * sign_x * w, zeros, zeros], axis=1),
    "breast_projection": np.stack([zeros, -0.020 * w_narrow, zeros], axis=1),
    "breast_upper_fullness": N * (0.018 * w * upper)[:, None],
    "breast_lower_fullness": N * (0.018 * w * (1.0 - upper))[:, None],
    "breast_ptosis": np.stack([zeros, -0.006 * w * (1.0 - upper), -0.030 * w * (0.4 + 0.6 * (1.0 - upper))], axis=1) + N * (-0.006 * w * upper)[:, None],
    "breast_asymmetry": N * (0.020 * (w * LEFT - w * RIGHT))[:, None],
    "ribcage_width": np.stack([0.018 * sign_x * TRUNK.clip(0, 1) * smooth((z - 0.66 * HEIGHT) / 0.04) * (1.0 - smooth((z - 0.80 * HEIGHT) / 0.04)) * smooth((np.abs(x) - 0.10) / 0.06), zeros, zeros], axis=1),
}
report = {}
for name, lo, hi, _ in COMMANDS:
    layer = layers[name]
    retained = 1.0
    while max(flips(layer * retained), flips(-layer * retained) if lo < 0 else 0) > 0 and retained > 0.2:
        retained *= 0.9
    layers[name] = (layer * retained).astype(np.float32)
    moved = np.linalg.norm(layers[name], axis=1)
    report[name] = {"minimum": lo, "maximum": hi, "retournees": max(flips(layers[name]), flips(-layers[name]) if lo < 0 else 0), "facteur_de_reduction": round(retained, 3), "sommets": int((moved > 1e-6).sum()),
                    "deplacement_max_mm": round(float(moved.max()) * 1000, 2), "source": "artistique : aucune donnée clinique (non vérifié) ; références dans l'en-tête de tools/build_breast_controls.py"}
    print("PILOTE", name, json.dumps({k: v for k, v in report[name].items() if k != "source"}, ensure_ascii=False))

# --- édition d'une copie du groupe ---------------------------------------------------------------------------------------------------------------
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for datablock in list(bpy.data.meshes) + list(bpy.data.node_groups):
    if datablock.name.startswith("HL Human"):
        (bpy.data.meshes if isinstance(datablock, bpy.types.Mesh) else bpy.data.node_groups).remove(datablock)
with bpy.data.libraries.load(str(SOURCE), link=False) as (_, blocks):
    blocks.node_groups = ["HL Human"]
    blocks.meshes = ["HL Human Base"]
group, mesh = blocks.node_groups[0], blocks.meshes[0]
assert group.name == "HL Human" and mesh.name == "HL Human Base"
assert "hl_breast_controls" not in group and "abs_definition" in {i.name for i in group.interface.items_tree if i.item_type == "SOCKET"}, "poitrine déjà présente ou définition abdominale absente"
first = max(int(k[1:]) for k in mesh.attributes.keys() if k.startswith("b") and k[1:].isdigit()) + 1
group_in = next(n for n in group.nodes if n.bl_idname == "NodeGroupInput")
set_position = next(n for n in group.nodes if n.bl_idname == "GeometryNodeSetPosition")
offset_link = next(l for l in group.links if l.to_node == set_position and l.to_socket.identifier == set_position.inputs["Offset"].identifier)
total = offset_link.from_socket
group.links.remove(offset_link)


def age_curve(points_spec):
    curve = group.nodes.new("ShaderNodeFloatCurve")
    scale = group.nodes.new("ShaderNodeMath")
    scale.operation, scale.use_clamp = "MULTIPLY", True
    scale.inputs[1].default_value = 1.0 / 3.0
    group.links.new(group_in.outputs["age"], scale.inputs[0])
    group.links.new(scale.outputs[0], curve.inputs["Value"])
    curve.inputs["Factor"].default_value = 1.0
    points = curve.mapping.curves[0].points
    points[0].location = points_spec[0]
    points[1].location = points_spec[-1]
    for location in points_spec[1:-1]:
        points.new(*location)
    for point in points:
        point.handle_type = "VECTOR"
    curve.mapping.update()
    return curve.outputs[0]


curves = {id(spec): age_curve(spec) for spec in (BREAST_AGE, FLAT_AGE)}
sockets = json.loads((ROOT / "extension" / "data" / "human_sockets.json").read_text(encoding="utf-8"))
for offset, (name, lo, hi, spec) in enumerate(COMMANDS):
    item = group.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")
    item.default_value, item.min_value, item.max_value = 0.0, lo, hi
    layer_name = f"b{first + offset}"
    attribute = mesh.attributes.new(layer_name, "FLOAT_VECTOR", "POINT")
    attribute.data.foreach_set("vector", layers[name].ravel())
    named = group.nodes.new("GeometryNodeInputNamedAttribute")
    named.data_type = "FLOAT_VECTOR"
    named.inputs["Name"].default_value = layer_name
    product = group.nodes.new("ShaderNodeMath")
    product.operation = "MULTIPLY"
    group.links.new(group_in.outputs[name], product.inputs[0])
    group.links.new(curves[id(spec)], product.inputs[1])
    scale_node = group.nodes.new("ShaderNodeVectorMath")
    scale_node.operation = "SCALE"
    group.links.new(named.outputs["Attribute"], scale_node.inputs[0])
    group.links.new(product.outputs[0], scale_node.inputs[3])
    add = group.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    group.links.new(total, add.inputs[0])
    group.links.new(scale_node.outputs[0], add.inputs[1])
    total = add.outputs[0]
    identifier = next(i.identifier for i in group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name == name)
    sockets[name] = [identifier, 0.0, lo, hi]
    report[name]["couche"] = layer_name
group.links.new(total, set_position.inputs["Offset"])
mesh["hl_breast_layers"] = json.dumps({n: report[n]["couche"] for n, *_ in COMMANDS})
group["hl_breast_controls"] = 1
group.use_fake_user = True
mesh.use_fake_user = True
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.data.libraries.write(str(OUT), {group, mesh}, compress=True)
SOCKETS_OUT.write_text(json.dumps(sockets, indent=1, ensure_ascii=False), encoding="utf-8")
if REPORT:
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
print("BREAST_CONTROLS_OK", len(COMMANDS), "commandes", OUT.stat().st_size, "octets")
