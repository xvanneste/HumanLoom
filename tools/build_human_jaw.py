"""Génère `extension/data/human_jaw_weights.npz` : poids de la mâchoire (os `jaw`) sur la cage native, par RÈGLE GÉOMÉTRIQUE (pas de donnée publiée).

  blender --background --factory-startup --offline-mode --python tools/build_human_jaw.py

Règle (calculée une fois sur la cage du corps par défaut ; la topologie est fixe, les poids valent pour toute morphologie) :
- plan d'occlusion : hauteur de la fente labiale à chaque |x| (paires de sommets lèvre haute / lèvre basse proches et non voisins) ; tout ce qui est SOUS ce plan suit la mâchoire, tout ce
  qui est au-dessus reste sur la tête. Rampe étroite (1 mm) près de la fente pour que les deux lèvres se séparent franchement, large (8 mm) ailleurs (joues, cavité) ;
- estompage vers l'arrière (peau devant l'oreille seulement) et vers le bas (sous le menton, jusqu'à 65 mm sous le gnathion) ;
- les sommets de la fente reçoivent exactement 0 (haut) et 1 (bas) au milieu ; l'écart des deux lèvres décroît comme (1 - (x/x_o)²)^0,75 et s'annule au début du joint des commissures (x_o), où les deux lèvres valent CORNER (0,5) ;
  les sommets du joint des commissures (appariés vers le haut et vers le bas) reçoivent la moyenne des deux lèvres (version 3 du rig, CONCEPTION_F0_BOUCHE.md §10).
Réglages d'essai (variables d'environnement) : HL_JAW_CORNER, HL_JAW_POWER, HL_JAW_OPEN_MARGIN, HL_JAW_SMOOTH, HL_JAW_OUT (fichier de sortie) ; sans elles, le fichier livré est reproduit.
Tous les paramètres numériques ci-dessous sont PROVISOIRES et propres à ce modèle : aucune valeur n'est tirée d'une publication (D-35 : « non vérifié »)."""
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension.animation import skeleton  # noqa: E402

import os  # noqa: E402
OUT = Path(os.environ["HL_JAW_OUT"]) if os.environ.get("HL_JAW_OUT") else ROOT / "extension" / "data" / "human_jaw_weights.npz"
WIDE = os.environ.get("HL_JAW_WIDE", "1") == "1"  # estompage large (menton 150 mm, oreille 75 mm) : essai conjoint avec des poids du cou lissés
addon.register()
bpy.ops.humanloom.create()
body = bpy.context.object
P = skeleton.cage_points(body)
mesh = body.data
n = len(P)
neighbors = [set() for _ in range(n)]
for e in mesh.edges:
    a, b = e.vertices
    neighbors[a].add(b)
    neighbors[b].add(a)
top = P[:, 2].max()
slit_ref = (P[skeleton.JAW_SLIT[0], 2] + P[skeleton.JAW_SLIT[1], 2]) / 2
chin_z = P[skeleton.JAW_CHIN, 2]
j = skeleton.joints(P, skeleton.load_anchors())
hinge_y = float(j["jaw_hinge"][1])
# paires de la fente (lèvre haute, lèvre basse)
zone = np.where((np.abs(P[:, 0]) < 0.07) & (P[:, 1] < -0.10) & (P[:, 2] < top - 0.16) & (P[:, 2] > top - 0.20))[0]
D = np.linalg.norm(P[zone][:, None, :] - P[zone][None, :, :], axis=2)
pairs = []
for a, b in zip(*np.where(np.triu(D < 0.0035, 1))):
    u, v = zone[a], zone[b]
    if v in neighbors[u] or (neighbors[u] & neighbors[v]):
        continue
    pairs.append((u, v) if P[u, 2] > P[v, 2] else (v, u))
assert len(pairs) > 50, len(pairs)
upper = {a for a, _ in pairs}
lower = {b for _, b in pairs}
slit_vertices = np.array(sorted(upper | lower))
mid_x = np.array([abs(P[a, 0] + P[b, 0]) / 2 for a, b in pairs])
mid_z = np.array([(P[a, 2] + P[b, 2]) / 2 for a, b in pairs])
order = np.argsort(mid_x)
# hauteur de fente en fonction de |x| : médiane par intervalles de 4 mm, interpolée
edges = np.arange(0, mid_x.max() + 0.004, 0.004)
centers, heights = [], []
for lo, hi in zip(edges[:-1], edges[1:]):
    sel = (mid_x >= lo) & (mid_x < hi)
    if sel.any():
        centers.append((lo + hi) / 2)
        heights.append(float(np.median(mid_z[sel])))


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


s = np.interp(np.abs(P[:, 0]), centers, heights)
d_slit = np.min(np.linalg.norm(P[:, None, :] - P[slit_vertices][None, :, :], axis=2), axis=1)
ramp = 0.001 + 0.007 * smooth((d_slit - 0.004) / 0.012)
corner_x = float(np.abs(P[slit_vertices, 0]).max())  # commissure : au-delà, la peau des joues relie les deux lèvres ; une rampe large évite le « rail » tendu entre elles
lateral = smooth((np.abs(P[:, 0]) - (corner_x - 0.014)) / 0.024)  # transition progressive : l'ouverture doit être ovale, pas rectangulaire
ramp = ramp * (1 - lateral) + 0.022 * lateral
w = smooth(0.5 + (s - P[:, 2]) / (2 * ramp))
if WIDE:
    w *= 1.0 - smooth((P[:, 1] - (hinge_y - 0.035)) / 0.075)
    w *= smooth((P[:, 2] - (chin_z - 0.150)) / 0.130)
else:
    w *= 1.0 - smooth((P[:, 1] - (hinge_y - 0.010)) / 0.030)  # estompage vers l'oreille (élargi à 75 mm : la torsion du cou à 45° retournait 190 triangles, R6)
    w *= smooth((P[:, 2] - (chin_z - 0.065)) / 0.055)  # sous le menton : 65 mm (à 100 et 150 mm la torsion du cou à 45°, R6, retournait 190 triangles)
# les sommets de la fente : 0 / 1 au milieu des lèvres ; les commissures sont retenues par le modiolus (nœud où s'insèrent l'orbiculaire, le buccinateur et les muscles de l'angle de la
# bouche) et ne suivent la mâchoire qu'en partie (CORNER) : les deux lèvres convergent vers CORNER aux coins, l'ouverture est une amande, pas un rectangle.
# Version 3 du rig (correction « bouche carrée » aux petites ouvertures, voir CONCEPTION_F0_BOUCHE.md §10) :
# - les sommets appariés VERS LE HAUT ET VERS LE BAS (joint des commissures, 19-29 mm de l'axe sur le corps par défaut : bourrelet des lèvres qui relie les deux lèvres près du coin) étaient
#   rangés avec la lèvre basse (poids ≈ 0,8) : ils tiraient la lèvre haute vers le bas et formaient deux parois verticales de part et d'autre de l'ouverture. Ils reçoivent maintenant la
#   moyenne des deux lèvres, et l'ouverture s'annule là où le joint commence : le joint reste fermé (une marge de 3 mm au-delà laissait un saut de poids de 0,26 sur 2 mm qui retournait
#   des triangles du bourrelet de la lèvre basse à 30°) ;
# - l'écart des lèvres suit e(x) = (1 - (x / x_ouverture)^2)^POWER (POWER = 0,75 : entre l'ellipse 0,5 et la parabole 1 ; la parabole donnait des coins trop pointus) au lieu de
#   sqrt(1 - (x / x_coin)^2), x_ouverture = début du joint + OPEN_MARGIN (0) ;
# - les commissures suivent toujours la mâchoire à CORNER = 0,5 (valeur de modélisation NON VÉRIFIÉE : aucune mesure publiée lue). 0,40 et 0,45 ont été essayés (coins plus
#   « ancrés », forme et triangles retournés équivalents) mais réduisent les dents basses visibles au rire (validate_face_poses P7, homme âgé : 22,4 % -> 14,9 % à 0,45, seuil 15 %).
CORNER = float(os.environ.get("HL_JAW_CORNER", "0.5"))
POWER = float(os.environ.get("HL_JAW_POWER", "0.75"))
OPEN_MARGIN = float(os.environ.get("HL_JAW_OPEN_MARGIN", "0.0"))
SMOOTH_ITERATIONS = int(os.environ.get("HL_JAW_SMOOTH", "60"))
UPPER_FOLLOW = 0.0  # essayé à 0,12 : la lèvre haute DESCEND avec la mâchoire et recouvre les dents (exposition 3,3 -> -0,6 mm à 20°) : à 0, elle reste en place au milieu
joint = upper & lower
open_x = min(abs(float(P[v, 0])) for v in joint) + OPEN_MARGIN if joint else corner_x
opening = np.clip(1.0 - (np.abs(P[:, 0]) / open_x) ** 2, 0.0, 1.0) ** POWER
for v in upper - joint:
    w[v] = CORNER - (CORNER - UPPER_FOLLOW) * opening[v]
for v in lower - joint:
    w[v] = CORNER + (1.0 - CORNER) * opening[v]
for v in joint:
    w[v] = CORNER + (1.0 - 2.0 * CORNER + UPPER_FOLLOW) * opening[v] / 2.0
# la peau voisine de la fente est lissée (graphe du maillage, sommets de la fente fixes) pour que le profil de l'ouverture se propage aux lèvres et aux joues sans arête tendue
slit_set = upper | lower
region = [v for v in range(n) if d_slit[v] < 0.03 and v not in slit_set]
for _ in range(SMOOTH_ITERATIONS):
    updated = w.copy()
    for v in region:
        near = [w[u] for u in neighbors[v]]
        updated[v] = 0.5 * w[v] + 0.5 * (sum(near) / len(near))
    w = updated
keep = np.where(w > 0.002)[0]
OUT.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(OUT, idx=keep.astype(np.int32), w=w[keep].astype(np.float32), slit_upper=np.array(sorted(upper), np.int32), slit_lower=np.array(sorted(lower), np.int32),
                    source=np.array("règle géométrique de tools/build_human_jaw.py ; paramètres provisoires, non vérifiés dans la littérature"))
print("JAW_OK sommets", len(keep), "joint des commissures", len(joint), "demi-ouverture mm", round(open_x * 1000, 1), "coin", CORNER, "puissance", POWER, "paires de fente", len(pairs), "poids 1:", int((w > 0.999).sum()), "hauteur de fente (mm sous le sommet)", round((np.interp(0, centers, heights) - top) * 1000, 1))
