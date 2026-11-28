"""Lèvres : roulement des lèvres vers l'intérieur et abaissement de la lèvre inférieure PAR CÔTÉ (ARKit mouthRollUpper/Lower, mouthLowerDownLeft/Right), couches ajoutées APRÈS les commandes existantes
du groupe « HL Human », sur la cage PAR DÉFAUT du corps (règles géométriques de ce projet, aucun visage tiers).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/build_face_lips.py -- <human_nodes_entree.blend> <human_nodes_sortie.blend> <human_sockets_sortie.json> [--report r.json]

Nouvelles commandes :
  lip_roll_upper     la lèvre supérieure roule vers l'intérieur : la partie rouge (vermillon) tourne autour de la jonction peau/vermillon (axe x, 8 mm au-dessus de la fente) de 60° au plus vers l'arrière
                     (le bord libre recule de ~7 mm et remonte de ~4 mm : le rouge disparaît derrière la peau), pleine sur ±10 mm autour de la ligne médiane, nulle aux commissures ;
  lip_roll_lower     idem pour la lèvre inférieure (axe à 8 mm sous la fente, le bord libre recule et descend) ;
  lower_lip_down_L/R la couche de `lower_lip_depress` (AU16) répartie sur le côté gauche (+x) ou droit (-x) par une fonction de x (lissée sur ±6 mm autour de la ligne médiane) :
                     L + R = `lower_lip_depress` exactement (partition de l'unité).
Amplitudes PROVISOIRES (non vérifié) : aucune publication lue ; 60° et 8 mm sont des choix de modélisation. Chaque roulement est réduit tant qu'une face se retourne ; échelle d'âge appliquée comme aux autres commandes."""
import json
import math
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

ROLL_DEGREES = 60.0
PIVOT_MM = 8.0  # distance entre la fente et la jonction peau/vermillon (axe de roulement)

addon.register()
bpy.ops.humanloom.create()
body = bpy.context.object
rig = skeleton.install(body)
mesh_body = body.data
mesh_body.calc_loop_triangles()
triangles = np.array([t.vertices[:] for t in mesh_body.loop_triangles])
edges = np.array([e.vertices[:] for e in mesh_body.edges])
P = skeleton.cage_points(body)
count = len(P)
DEFAULTS = {k: human_module.get_value(body, k) for k in ("sex", "age")}
CAGES = [P]  # les couches sont calculées sur la cage par défaut mais appliquées à toutes les morphologies : aucune face ne doit se retourner sur les trois
for _params in ({"sex": 1.0, "age": 1.0}, {"sex": 0.0, "age": 3.0}):
    for _k, _v in _params.items():
        human_module.set_value(body, _k, _v)
    CAGES.append(skeleton.cage_points(body))
for _k, _v in DEFAULTS.items():
    human_module.set_value(body, _k, _v)
P = CAGES[0]
jaw = np.load(skeleton.JAW_FILE, allow_pickle=False)
slit_ids = np.concatenate([jaw["slit_upper"], jaw["slit_lower"]])
slit_y, slit_z = float(P[slit_ids, 1].mean()), float(P[slit_ids, 2].mean())
MM = 1e-3


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def geometry(points):
    n = np.cross(points[triangles[:, 1]] - points[triangles[:, 0]], points[triangles[:, 2]] - points[triangles[:, 0]])
    a = np.linalg.norm(n, axis=1)
    return n / np.maximum(a[:, None], 1e-18), a


GEOMETRY = [geometry(cage) for cage in CAGES]


def flips(delta):
    """Plus grand nombre de faces retournées (aire > 1 mm²) sur les trois cages (défaut, femme jeune, homme âgé)."""
    worst = 0
    for cage, (n0, a0) in zip(CAGES, GEOMETRY):
        n1, _ = geometry(cage + delta)
        worst = max(worst, int(((np.einsum("ij,ij->i", n0, n1) < 0) & (a0 > 2e-6)).sum()))
    return worst


src_ = np.concatenate([edges[:, 0], edges[:, 1]])
dst_ = np.concatenate([edges[:, 1], edges[:, 0]])
degree_ = np.bincount(src_, minlength=count).astype(float)


def smooth_field(field, iterations):
    field = field.copy()
    for _ in range(iterations):
        total = np.zeros_like(field)
        np.add.at(total, src_, field[dst_])
        field = 0.5 * field + 0.5 * total / np.maximum(degree_, 1)[:, None]
    return field


adjacency = [[] for _ in range(count)]
for _a, _b in edges:
    adjacency[_a].append(_b)
    adjacency[_b].append(_a)
LIP_LABEL = np.zeros(count, int)  # +1 : lèvre supérieure, -1 : inférieure (parcours en largeur depuis chaque bord de la fente, 10 pas ; les deux bords sont coïncidents au repos, la TOPOLOGIE les sépare)
_frontier = {int(v): 1 for v in jaw["slit_upper"]}
_frontier.update({int(v): -1 for v in jaw["slit_lower"] if int(v) not in _frontier})
for _v, _l in _frontier.items():
    LIP_LABEL[_v] = _l
_current = list(_frontier)
for _ in range(10):
    _next = []
    for _v in _current:
        for _n in adjacency[_v]:
            if LIP_LABEL[_n] == 0:
                LIP_LABEL[_n] = LIP_LABEL[_v]
                _next.append(_n)
    _current = _next


def roll_field(upper, degrees):
    """Rotation d'angle pondéré autour de l'axe x passant par la jonction peau/vermillon (voir l'en-tête)."""
    sign = 1.0 if upper else -1.0  # +1 : lèvre supérieure (le bord libre est SOUS l'axe), -1 : inférieure (AU-DESSUS)
    dz_slit = P[:, 2] - slit_z
    axis_z = slit_z + sign * PIVOT_MM * MM
    near = (np.abs(P[:, 0]) < 0.004) & (np.abs(dz_slit - sign * PIVOT_MM * MM) < 0.003) & (P[:, 1] < slit_y + 0.004)
    axis_y = float(P[near, 1].min()) if near.any() else slit_y - 0.012  # face avant de la lèvre à la jonction
    # poids : hauteur (dans la partie rouge et la muqueuse jusqu'à 4 mm de l'axe, fondu jusqu'à l'axe + 2 mm), largeur (plein sur ±10 mm, nul à ±28 mm), profondeur (muqueuse jusqu'à 12 mm derrière la fente)
    height = sign * (axis_z - P[:, 2])  # distance sous l'axe (haute) ou au-dessus (basse) : > 0 dans la lèvre
    w_z = smooth((height + 6.0 * MM) / (14.0 * MM)) * (height > -6.0 * MM)  # flexion progressive (une charnière rigide de 4 mm replie les faces sur elles-mêmes)
    w_x = 1.0 - smooth((np.abs(P[:, 0]) - 0.010) / 0.018)
    w_y = 1.0 - smooth((P[:, 1] - (slit_y + 0.004)) / 0.012)
    own = dz_slit * sign  # hauteur au-dessus (haute) ou au-dessous (basse) de la fente : positive du côté de la lèvre concernée
    side = (own > -0.002) & (own < PIVOT_MM * MM + 0.010)  # uniquement la lèvre elle-même (hauteur limitée de part et d'autre de la fente)
    weight = w_z * w_x * w_y * side * (LIP_LABEL == (1 if upper else -1))
    angle = math.radians(degrees) * weight
    dy, dz = P[:, 1] - axis_y, P[:, 2] - axis_z
    c, s = np.cos(angle), np.sin(angle)
    if upper:
        new_dy, new_dz = dy * c - dz * s, dy * s + dz * c
    else:
        new_dy, new_dz = dy * c + dz * s, -dy * s + dz * c
    field = np.zeros((count, 3))
    field[:, 1] = new_dy - dy
    field[:, 2] = new_dz - dz
    return field * (weight > 0)[:, None]


# --- mise en forme des couches -----------------------------------------------------------------------------------------------------------------------
layers, report = {}, {}
for name, upper in (("lip_roll_upper", True), ("lip_roll_lower", False)):
    degrees = ROLL_DEGREES
    delta = smooth_field(roll_field(upper, degrees), 2)
    retained = 1.0
    for _i, (cage, (n0_, a0_)) in enumerate(zip(CAGES, GEOMETRY)):  # diagnostic : où se retournent les faces à pleine amplitude
        n1_, _ = geometry(cage + delta)
        bad_ = np.where((np.einsum("ij,ij->i", n0_, n1_) < 0) & (a0_ > 2e-6))[0]
        if len(bad_):
            print("  RETOURNEES", name, "cage", _i, len(bad_), [((cage[triangles[t]].mean(0) * 1000 - np.array([0, slit_y * 1000, slit_z * 1000])).round(1).tolist(), int(LIP_LABEL[triangles[t][0]])) for t in bad_[:5]])
    while flips(delta * retained) > 0 and retained > 0.2:
        retained *= 0.9
    delta = delta * retained
    layers[name] = delta.astype(np.float32)
    moved = np.linalg.norm(delta, axis=1)
    slit_part = slit_ids[(P[slit_ids, 2] > slit_z) == upper]
    free_edge = delta[slit_part].mean(axis=0)
    report[name] = {"angle_degres": round(degrees * retained, 1), "facteur_de_reduction": round(retained, 3), "retournees": flips(delta), "sommets": int((moved > 1e-6).sum()),
                    "deplacement_max_mm": round(float(moved.max()) * 1000, 2), "bord_libre_recul_mm": round(float(free_edge[1]) * 1000, 2), "bord_libre_vertical_mm": round(float(free_edge[2]) * 1000, 2),
                    "source": f"artistique : aucune donnée lue (non vérifié) ; roulement de {degrees:.0f}° autour de la jonction peau/vermillon à {PIVOT_MM:.0f} mm de la fente"}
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
existing = sorted((k for k in mesh.attributes.keys() if k.startswith("b_f")), key=lambda k: int(k[3:]))
base_index = int(existing[-1][3:]) + 1
face_info = json.loads(mesh["hl_face_layers"]) if "hl_face_layers" in mesh else {}
assert "lower_lip_depress" in face_info and "lip_roll_upper" not in face_info and "brow_up" in face_info, "couches des lèvres déjà présentes ou lower_lip_depress absente"
# Partitions de l'unité : la couche d'une commande bilatérale existante est répartie sur le côté gauche (+x) ou droit (-x) par une fonction de x lissée sur ±6 mm autour de la ligne médiane ; L + R = couche d'origine EXACTEMENT
# (sauf `brow_outer_up_*`, partition pondérée vers l'extérieur du sourcil). ARKit demande un coefficient par côté : une commande par côté est la seule façon de les couvrir « directement ».
def layer_of(command):
    values = np.empty(count * 3, np.float32)
    mesh.attributes[face_info[command]["couche"]].data.foreach_get("vector", values)
    return values.reshape(-1, 3).astype(np.float64)


w_left = smooth((P[:, 0] + 0.006) / 0.012)
PARTITIONS = (("lower_lip_down", "lower_lip_depress", "AU16"), ("eye_wide", "eye_wide", "AU5"), ("eye_squint", "eye_squint", "AU7"), ("brow_down", "brow_down", "AU4"), ("nose_wrinkle", "nose_wrinkle", "AU9"),
              ("mouth_down", "mouth_down", "AU15"), ("lip_stretch", "lip_stretch", "AU20"), ("lips_press", "lips_press", "AU24"), ("upper_lip_raise", "upper_lip_raise", "AU10"), ("cheek_raise", "cheek_raise", "AU6"),
              ("brow_outer_up", "brow_up", "AU2"))
for stem, source, au in PARTITIONS:
    source_layer = layer_of(source)
    outer = smooth((np.abs(P[:, 0]) - 0.018) / 0.020) if stem == "brow_outer_up" else 1.0  # sourcil : plus on s'éloigne de la ligne médiane, plus la couche agit (queue du sourcil)
    for side, weight in (("L", w_left), ("R", 1.0 - w_left)):
        name = f"{stem}_{side}"
        delta = source_layer * (weight * outer)[:, None]
        layers[name] = delta.astype(np.float32)
        moved = np.linalg.norm(delta, axis=1)
        report[name] = {"retournees": flips(delta), "sommets": int((moved > 1e-6).sum()), "deplacement_max_mm": round(float(moved.max()) * 1000, 2),
                        "source": f"artistique : partition de la couche {source} (aucune donnée lue, non vérifié) ; {au} d'un seul côté"}
        print("PILOTE", name, json.dumps({k: v for k, v in report[name].items() if k != "source"}, ensure_ascii=False))
    if stem != "brow_outer_up":
        assert float(np.abs(layers[f"{stem}_L"] + layers[f"{stem}_R"] - source_layer.astype(np.float32)).max()) < 1e-6
# déplacement latéral de la bouche (ARKit mouthLeft/mouthRight) : les lèvres et la peau voisine glissent de 6 mm vers le côté (fondu gaussien de 28 mm de rayon autour de la fente, devant le plan de la fente)
for side, sign in (("L", 1.0), ("R", -1.0)):
    around = np.exp(-(np.linalg.norm(P - np.array([0.0, slit_y, slit_z]), axis=1) / 0.028) ** 2) * (P[:, 1] < slit_y + 0.004) * (1.0 - smooth((slit_z - 0.012 - P[:, 2]) / 0.008))
    delta = smooth_field(np.stack([sign * 0.006 * around, np.zeros(count), np.zeros(count)], axis=1), 4)
    name = f"mouth_shift_{side}"
    layers[name] = delta.astype(np.float32)
    report[name] = {"retournees": flips(delta), "sommets": int((np.linalg.norm(delta, axis=1) > 1e-6).sum()), "deplacement_max_mm": round(float(np.abs(delta[:, 0]).max()) * 1000, 2), "source": "artistique : aucune donnée lue (non vérifié) ; bouche déplacée de côté (mouthLeft/Right)"}
    print("PILOTE", name, json.dumps({k: v for k, v in report[name].items() if k != "source"}, ensure_ascii=False))

group_in = next(n for n in group.nodes if n.bl_idname == "NodeGroupInput")
set_position = next(n for n in group.nodes if n.bl_idname == "GeometryNodeSetPosition")
offset_link = next(l for l in group.links if l.to_node == set_position and l.to_socket.identifier == set_position.inputs["Offset"].identifier)
total = offset_link.from_socket
group.links.remove(offset_link)
reference_scale = next(n for n in group.nodes if n.bl_idname == "ShaderNodeVectorMath" and n.operation == "SCALE" and n.inputs[0].is_linked
                       and n.inputs[0].links[0].from_node.bl_idname == "GeometryNodeInputNamedAttribute" and n.inputs[0].links[0].from_node.inputs["Name"].default_value == "b_f1")
age_factor = reference_scale.inputs[3].links[0].from_node.inputs[1].links[0].from_socket  # facteur d'échelle selon l'âge (build_face_scale.py)
sockets = json.loads((ROOT / "extension" / "data" / "human_sockets.json").read_text(encoding="utf-8"))
for n, (name, layer) in enumerate(layers.items(), start=base_index):
    item = group.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")
    item.default_value, item.min_value, item.max_value = 0.0, 0.0, 1.0
    attribute = mesh.attributes.new(f"b_f{n}", "FLOAT_VECTOR", "POINT")
    attribute.data.foreach_set("vector", layer.ravel())
    named = group.nodes.new("GeometryNodeInputNamedAttribute")
    named.data_type = "FLOAT_VECTOR"
    named.inputs["Name"].default_value = f"b_f{n}"
    scale_node = group.nodes.new("ShaderNodeVectorMath")
    scale_node.operation = "SCALE"
    group.links.new(named.outputs["Attribute"], scale_node.inputs[0])
    product = group.nodes.new("ShaderNodeMath")
    product.operation = "MULTIPLY"
    group.links.new(group_in.outputs[name], product.inputs[0])
    group.links.new(age_factor, product.inputs[1])
    group.links.new(product.outputs[0], scale_node.inputs[3])
    add = group.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    group.links.new(total, add.inputs[0])
    group.links.new(scale_node.outputs[0], add.inputs[1])
    total = add.outputs[0]
    identifier = next(i.identifier for i in group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name == name)
    sockets[name] = [identifier, 0.0, 0.0, 1.0]
    face_info[name] = {"couche": f"b_f{n}", "source": report[name]["source"], "amplitude_retenue_mm": report[name]["deplacement_max_mm"], "amplitude_visee_mm": report[name]["deplacement_max_mm"]}
group.links.new(total, set_position.inputs["Offset"])

mesh["hl_face_layers"] = json.dumps(face_info, ensure_ascii=False)
group["hl_face_lips"] = 1
group.use_fake_user = True
mesh.use_fake_user = True
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.data.libraries.write(str(OUT), {group, mesh}, compress=True)
SOCKETS_OUT.write_text(json.dumps(sockets, indent=1, ensure_ascii=False), encoding="utf-8")
if REPORT:
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
print("FACE_LIPS_OK", len(layers), "commandes", OUT.stat().st_size, "octets")
