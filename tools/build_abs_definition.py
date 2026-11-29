"""Définition abdominale : sillons du grand droit de l'abdomen (« tablettes »), ajoutés APRÈS les commandes existantes du groupe « HL Human ».

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/build_abs_definition.py -- <human_nodes_entree.blend> <human_nodes_sortie.blend> <human_sockets_sortie.json> [--report r.json]

Nouvelle commande `abs_definition` (0 à 1, défaut 0 : aucun changement pour les corps existants). Couche `b<n>` de déplacements le long de la normale de la cage PAR DÉFAUT (profondeur positive = vers l'extérieur). Le maillage du ventre est grossier (~26 mm entre sommets) : le motif est posé SUR les sommets
(un sillon plus fin que le maillage ne se verrait pas) : ligne blanche (colonne médiane), trois intersections tendineuses transverses (rangée la plus proche de 0,700 / 0,655 / 0,612 de la stature : xiphoïde, milieu, ombilic ;
l'ombilic est à ~0,61 de la stature, Drillis et Contini 1966), lignes semi-lunaires (colonnes extérieures, 70 % de la profondeur), ventres du grand droit gonflés (colonnes intermédiaires).
Amplitude à 1 : sillon de 8 mm aux sommets (~4 mm après la surface de subdivision), ventre de 3,5 mm (choix de modélisation, NON calibré sur des mesures cliniques). Limite : la finesse est celle de la cage.
Dans le groupe, l'effet est multiplié par :
  - une courbe d'âge (enfant 0, adolescent 0,5, adulte 1, senior 0,3) : les « tablettes » n'existent pas chez l'enfant ;
  - un atténuateur de graisse : 1 − 0,6·max(corpulence globale,0) − 0,6·max(couverture régionale,0) − 0,8·max(graisse de l'abdomen,0), borné à [0, 1] : les abdominaux se voient quand la graisse est faible, comme dans la réalité ;
Aucune face ne doit se retourner sur les trois cages d'essai (défaut, femme jeune, homme âgé) : l'amplitude est réduite tant que c'est le cas."""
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
GROOVE_MM, BELLY_MM = 8.0, 3.5
COLUMN_MM = 0.0265
TRANSVERSE_GAIN = 1.4  # les intersections sont plus profondes que la ligne blanche (une rangée isolée de sommets perd de sa profondeur à la subdivision)
INSCRIPTIONS = (0.700, 0.655, 0.612)  # fraction de la stature
TOP, BOTTOM = 0.735, 0.560
AGE_POINTS = ((0.0, 0.0), (1 / 3, 0.5), (2 / 3, 1.0), (1.0, 0.3))  # (âge / 3, facteur)
FAT_WEIGHTS = (("whole_body", 0.6), ("adiposity", 0.6), ("fat_abdomen", 0.8))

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
for _params in ({"sex": 1.0, "age": 1.0}, {"sex": 0.0, "age": 3.0}):
    for _k, _v in _params.items():
        human_module.set_value(body, _k, _v)
    CAGES.append(skeleton.cage_points(body))
for _k, _v in DEFAULTS.items():
    human_module.set_value(body, _k, _v)
HEIGHT = float(P[:, 2].max())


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
        worst = max(worst, int(((np.einsum("ij,ij->i", n0, n1) < 0) & (a0 > 2e-6)).sum()))
    return worst


def vertex_normals(points):
    n, a = geometry(points)
    out = np.zeros((count, 3))
    for k in range(3):
        np.add.at(out, triangles[:, k], n * a[:, None])
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-18)[:, None]


N = vertex_normals(P)
x, z = P[:, 0], P[:, 2]
front = (-N[:, 1] > 0.3) * (np.abs(x) < 0.075) * (P[:, 1] < 0.0)
# Le maillage du ventre est grossier (~26 mm entre sommets) : un sillon plus fin que le maillage ne se voit pas. Le motif est donc posé SUR les sommets : colonne médiane (ligne blanche), colonnes
# de part et d'autre (ventres), colonnes extérieures (lignes semi-lunaires), et pour chaque intersection transverse la rangée de sommets la plus proche du niveau visé, colonne par colonne.
zone = front.astype(bool) & (z > BOTTOM * HEIGHT) & (z < TOP * HEIGHT)
column = np.round(x / COLUMN_MM).astype(int)
groove = np.zeros(count)
belly = np.zeros(count)
groove[zone & (column == 0)] = 1.0  # ligne blanche
groove[zone & (np.abs(column) == 2)] = 0.7  # ligne semi-lunaire
belly[zone & (np.abs(column) == 1)] = 1.0
for c in (-1, 0, 1):
    ids = np.where(zone & (column == c))[0]
    for fraction in INSCRIPTIONS:
        target = fraction * HEIGHT
        nearest = ids[np.argmin(np.abs(z[ids] - target))]
        row = ids[np.abs(z[ids] - z[nearest]) < 0.011]
        groove[row] = TRANSVERSE_GAIN
        belly[row] = 0.0
depth = (-GROOVE_MM * groove + BELLY_MM * belly * (1.0 - np.minimum(groove, 1.0))) * MM * front
delta = (N * depth[:, None]).astype(np.float64)
retained = 1.0
while flips(delta * retained) > 0 and retained > 0.2:
    retained *= 0.9
delta = (delta * retained).astype(np.float32)
moved = np.linalg.norm(delta, axis=1)
report = {"abs_definition": {"retournees": flips(delta), "facteur_de_reduction": round(retained, 3), "sommets": int((moved > 1e-6).sum()), "deplacement_max_mm": round(float(moved.max()) * 1000, 2),
                             "sillon_mm": round(GROOVE_MM * retained, 2), "ventre_mm": round(BELLY_MM * retained, 2), "stature_m": round(HEIGHT, 3),
                             "source": "artistique : aucune donnée clinique (non vérifié) ; niveaux en fraction de la stature (Drillis et Contini, 1966, ombilic ~0,61)"}}
print("PILOTE abs_definition", json.dumps(report["abs_definition"], ensure_ascii=False))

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
assert "hl_abs_definition" not in group, "définition abdominale déjà présente"
indices = [int(k[1:]) for k in mesh.attributes.keys() if k.startswith("b") and k[1:].isdigit()]
layer_name = f"b{max(indices) + 1}"
group_in = next(n for n in group.nodes if n.bl_idname == "NodeGroupInput")
set_position = next(n for n in group.nodes if n.bl_idname == "GeometryNodeSetPosition")
offset_link = next(l for l in group.links if l.to_node == set_position and l.to_socket.identifier == set_position.inputs["Offset"].identifier)
total = offset_link.from_socket
group.links.remove(offset_link)

item = group.interface.new_socket("abs_definition", in_out="INPUT", socket_type="NodeSocketFloat")
item.default_value, item.min_value, item.max_value = 0.0, 0.0, 1.0
attribute = mesh.attributes.new(layer_name, "FLOAT_VECTOR", "POINT")
attribute.data.foreach_set("vector", delta.ravel())


def math(operation, a=None, b=None, value_a=None, value_b=None, clamp=False):
    node = group.nodes.new("ShaderNodeMath")
    node.operation = operation
    node.use_clamp = clamp
    for index, (link, value) in enumerate(((a, value_a), (b, value_b))):
        if link is not None:
            group.links.new(link, node.inputs[index])
        elif value is not None:
            node.inputs[index].default_value = value
    return node.outputs[0]


fat = None
for socket_name, weight in FAT_WEIGHTS:
    term = math("MULTIPLY", math("MAXIMUM", group_in.outputs[socket_name], value_b=0.0), value_b=weight)
    fat = term if fat is None else math("ADD", fat, term)
fat_factor = math("SUBTRACT", value_a=1.0, b=fat, clamp=True)
curve = group.nodes.new("ShaderNodeFloatCurve")
group.links.new(math("MULTIPLY", group_in.outputs["age"], value_b=1.0 / 3.0, clamp=True), curve.inputs["Value"])
curve.inputs["Factor"].default_value = 1.0
points = curve.mapping.curves[0].points
points[0].location = AGE_POINTS[0]
points[1].location = AGE_POINTS[-1]
for location in AGE_POINTS[1:-1]:
    points.new(*location)
for point in points:
    point.handle_type = "VECTOR"
curve.mapping.update()
intensity = math("MULTIPLY", math("MULTIPLY", group_in.outputs["abs_definition"], fat_factor), curve.outputs[0])

named = group.nodes.new("GeometryNodeInputNamedAttribute")
named.data_type = "FLOAT_VECTOR"
named.inputs["Name"].default_value = layer_name
scale_node = group.nodes.new("ShaderNodeVectorMath")
scale_node.operation = "SCALE"
group.links.new(named.outputs["Attribute"], scale_node.inputs[0])
group.links.new(intensity, scale_node.inputs[3])
add = group.nodes.new("ShaderNodeVectorMath")
add.operation = "ADD"
group.links.new(total, add.inputs[0])
group.links.new(scale_node.outputs[0], add.inputs[1])
group.links.new(add.outputs[0], set_position.inputs["Offset"])
sockets = json.loads((ROOT / "extension" / "data" / "human_sockets.json").read_text(encoding="utf-8"))
identifier = next(i.identifier for i in group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name == "abs_definition")
sockets["abs_definition"] = [identifier, 0.0, 0.0, 1.0]
mesh["hl_abs_layer"] = layer_name
group["hl_abs_definition"] = 1
group.use_fake_user = True
mesh.use_fake_user = True
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.data.libraries.write(str(OUT), {group, mesh}, compress=True)
SOCKETS_OUT.write_text(json.dumps(sockets, indent=1, ensure_ascii=False), encoding="utf-8")
if REPORT:
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
print("ABS_DEFINITION_OK", layer_name, OUT.stat().st_size, "octets")
