"""Symétrise les couches de forme « corps » du groupe « HL Human » (retour du premier test humain : poitrine asymétrique à 15 ans, ventre déséquilibré avec l'adiposité).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/build_symmetrize_layers.py -- <human_nodes_entree.blend> <human_nodes_sortie.blend> [--report rapport.json]

Principe : chaque couche de sommets `b<n>` (attribut POINT vectoriel du maillage « HL Human Base ») est remplacée par la moyenne de elle-même et de sa copie miroir (x → −x, sommet jumeau donné par le tableau `mirror` de `human_rig_weights.npz`) QUAND elle est symétrique par conception : rapport (98e centile de l'écart miroir / 98e centile de l'amplitude, sur les sommets appariables) strictement inférieur à 0,7. Les couches GAUCHE/DROITE (rapport voisin de 1 : sourire, clignement…), les couches de visage `b_f*`, de dépliage `b_u*` et la couche d'asymétrie faciale VOULUE (`ASYMMETRIC`) ne sont pas touchées.
L'entrée n'est jamais modifiée ; le maillage de base EST symétrisé aussi (les couches par défaut compensaient son asymétrie de 7 mm : les symétriser seules la fait réapparaître)."""
import json
import re
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:]
SOURCE, OUT = Path(ARGS[0]).resolve(), Path(ARGS[1]).resolve()
REPORT = Path(ARGS[ARGS.index("--report") + 1]) if "--report" in ARGS else None
THRESHOLD = 0.7
ASYMMETRIC = {"b197"}  # couche de la commande « facial_asymmetry » (corrélation 0,995 mesurée) : antisymétrique voulue
if SOURCE == OUT:
    raise SystemExit("SOURCE et SORTIE doivent être distincts.")
mirror = np.load(ROOT / "extension" / "data" / "human_rig_weights.npz")["mirror"]
flip = np.array([-1.0, 1.0, 1.0])
# Le tableau miroir n'est pas partout une involution (mir[mir[i]] != i pour certains sommets de la ligne médiane) : seuls les sommets dont le jumeau est RÉCIPROQUE et proche (< 8 mm du miroir au repos) sont symétrisés ; les autres restent tels quels.
_FIRST = {"mask": None}
for datablock in list(bpy.data.meshes) + list(bpy.data.node_groups):
    if datablock.name.startswith("HL Human"):
        (bpy.data.meshes if isinstance(datablock, bpy.types.Mesh) else bpy.data.node_groups).remove(datablock)
with bpy.data.libraries.load(str(SOURCE), link=False) as (_, target):
    target.node_groups = ["HL Human"]
    target.meshes = ["HL Human Base"]
group, mesh = target.node_groups[0], target.meshes[0]
count = len(mesh.vertices)
_co = np.empty(count * 3)
mesh.vertices.foreach_get("co", _co)
_base = _co.reshape(-1, 3)
VALID = (mirror[mirror] == np.arange(count)) & (np.linalg.norm(_base - _base[mirror] * flip, axis=1) < 0.008) & (mirror != np.arange(count))
if "--thorax" in ARGS:
    # Zone limitée au tronc haut (retour du premier test humain : poitrine asymétrique) : symétriser tout le corps déplaçait aussi les bras, les jambes et le bassin de quelques millimètres, et les marges serrées
    # des tests de vêtements (G3, G4, D2b : 0,51 % pour 0,5 %, 2,09 % pour 2 %) ne tenaient plus. Sommets du tronc (os spine*) au-dessus de 0,62 de la stature seulement.
    _rig = np.load(ROOT / "extension" / "data" / "human_rig_weights.npz", allow_pickle=False)
    _trunk_bones = [i for i, n in enumerate(_rig["names"]) if str(n).startswith("spine")]
    _trunk = np.where(np.isin(_rig["idx"], _trunk_bones), _rig["w"], 0.0).sum(axis=1)
    VALID &= (_trunk > 0.5) & (_base[:, 2] > 0.62 * _base[:, 2].max())
SELF = mirror == np.arange(count)
print("SYMETRIE sommets appariables", int(VALID.sum()), "sur", count, "; auto-miroir", int(SELF.sum()))


def symmetrize(array):
    """Moyenne avec le miroir pour les sommets appariables ; auto-miroir : composante x annulée (x = 0 sur le plan médian) ; autres : inchangés."""
    out = array.copy()
    out[VALID] = 0.5 * (array[VALID] + array[mirror[VALID]] * flip)
    return out


def asymmetry(array):
    return np.linalg.norm(array[VALID] - array[mirror[VALID]] * flip, axis=1)
changed, kept, before_after = [], [], []
for attribute in mesh.attributes:
    if not re.fullmatch(r"b\d+", attribute.name) or attribute.data_type != "FLOAT_VECTOR" or attribute.domain != "POINT":
        continue
    values = np.empty(count * 3)
    attribute.data.foreach_get("vector", values)
    layer = values.reshape(-1, 3)
    amplitude = float(np.percentile(np.linalg.norm(layer[VALID], axis=1), 98))
    if amplitude < 1e-7 or attribute.name in ASYMMETRIC:
        kept.append(attribute.name)
        continue
    ratio = float(np.percentile(asymmetry(layer), 98)) / amplitude
    if ratio >= THRESHOLD or ratio == 0.0:
        kept.append(attribute.name)
        continue
    symmetric = symmetrize(layer)
    after = float(asymmetry(symmetric).max())
    attribute.data.foreach_set("vector", symmetric.astype(np.float32).ravel())
    changed.append(attribute.name)
    before_after.append({"couche": attribute.name, "rapport_avant": round(ratio, 3), "ecart_miroir_apres_mm": round(after * 1000, 4), "amplitude_mm": round(amplitude * 1000, 2)})
# maillage de base : les couches par défaut de l'asset COMPENSAIENT l'asymétrie du maillage (écart cage 2 mm à l'âge 0 pour 7 mm de maillage de base) ; symétriser les couches seules la fait réapparaître (mesuré) : le maillage de base est donc symétrisé avec elles
co = np.empty(count * 3)
mesh.vertices.foreach_get("co", co)
base = co.reshape(-1, 3)
base_asym_before = float(asymmetry(base).max())
sym_base = symmetrize(base)
mesh.vertices.foreach_set("co", sym_base.astype(np.float32).ravel())
mesh.update()
group["hl_symmetrized_layers"] = len(changed)
group.use_fake_user = True
mesh.use_fake_user = True
OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.data.libraries.write(str(OUT), {group, mesh}, compress=True)
report = {"maillage_de_base_ecart_miroir_avant_mm": round(base_asym_before * 1000, 2), "couches_symetrisees": len(changed), "couches_conservees": len(kept), "seuil": THRESHOLD, "details": before_after[:400]}
if REPORT:
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
print("SYMETRIE", json.dumps({k: v for k, v in report.items() if k != "details"}))
