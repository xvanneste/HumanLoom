"""Forme de l'ouverture de la bouche VUE DE FACE (lot visage, petites ouvertures) : contour réel de la fente, mesuré par lancer de rayons à travers la cage évaluée.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/measure_mouth_shape.py -- [--out FICHIER.json] [--masks DOSSIER] [--angles 0,5,10,15,20,30] [--jaw POIDS.npz]

Méthode (mesures de NOTRE modèle, aucune valeur publiée n'est comparée ici) :
- cage évaluée (modificateurs `HL Human`, armature et DQS seulement : pas de subdivision), mâchoire tournée par l'os `jaw` (le pilote `mouth_open` suit) ;
- faces de la CAVITÉ (muqueuse comprise) : les sommets extérieurs sont atteints par remplissage depuis le sommet du crâne sans traverser les anneaux de la fente (`slit_upper`/`slit_lower`
  de `human_jaw_weights.npz` : un anneau antérieur, bord rouge de la lèvre, et un anneau de contact) ; une face est intérieure si l'un de ses sommets n'est ni extérieur ni de la fente ;
- grille de rayons parallèles (pas 0,25 mm) tirés de face (direction +y, le visage regarde vers −y) sur la région de la bouche ; un point de la grille appartient à l'OUVERTURE si le premier
  impact du rayon est une face de la cavité (on voit l'intérieur de la bouche ; dents et langue ne sont pas dans la cage) ; seule la composante connexe qui contient le centre de la fente est gardée ;
- le contour est donc la frontière entre les deux lèvres sur leur face la plus antérieure, telle qu'on la voit de face.
Grandeurs (par morphologie et par angle) :
- `largeur_mm` : étendue en x de l'ouverture ; `hauteur_centre_mm` : hauteur de l'ouverture au milieu ; `hauteur_max_mm` ;
- `rapport_quart` : hauteur à ±largeur/4 du milieu (mi-chemin des coins) / hauteur au milieu (ellipse 0,866 ; rectangle 1 ; lentille parabolique 0,75) ;
- `rectangularite` : aire / (largeur × hauteur max) (ellipse 0,785 ; rectangle 1) ;
- `pente_coin` : hauteur à 90 % de la demi-largeur / hauteur au centre (ellipse 0,44 ; rectangle 1 : un côté « carré » donne une valeur proche de 1) ;
- `descente_coin_sur_centre` : descente des sommets de la lèvre basse (anneaux de la fente) à 75-90 % de la demi-largeur des commissures, rapportée à celle du milieu (|x| < 3 mm) ;
- `largeur_commissures_mm` : 2 × |x| maximal des sommets de la fente (mesure de `measure_mouth_opening.py`) ;
- `triangles_retournes` : triangles dont la normale s'inverse par rapport au repos (toute la cage) ; `etirement_max` : rapport de longueur maximal des arêtes de plus de 3 mm au repos.
`--masks DOSSIER` écrit le masque de l'ouverture de chaque cas (PNG, blanc = ouverture)."""
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import skeleton  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(ARGS[ARGS.index("--out") + 1]) if "--out" in ARGS else None
MASKS = Path(ARGS[ARGS.index("--masks") + 1]) if "--masks" in ARGS else None
ANGLES = [float(a) for a in ARGS[ARGS.index("--angles") + 1].split(",")] if "--angles" in ARGS else [0, 5, 10, 15, 20, 30]
MORPHOLOGIES = {"defaut": {}, "homme_age": {"sex": 0.0, "age": 3.0}, "femme_jeune": {"sex": 1.0, "age": 1.0}}
STEP = 0.00025  # pas de la grille de rayons (m)
HALF_X, BELOW, ABOVE = 0.040, 0.055, 0.015  # fenêtre de la grille autour du centre de la fente (m)


def evaluated(body):
    saved = [(m, m.show_viewport) for m in body.modifiers]
    for m in body.modifiers:
        m.show_viewport = m.name in (human.MODIFIER_NAME, skeleton.MODIFIER_NAME, skeleton.DQS_MODIFIER)
    human.touch(body)
    bpy.context.view_layer.update()
    owner = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = owner.to_mesh()
    points = np.empty(len(mesh.vertices) * 3, np.float64)
    mesh.vertices.foreach_get("co", points)
    points = points.reshape(-1, 3)
    polygons = [tuple(p.vertices) for p in mesh.polygons]
    owner.to_mesh_clear()
    for m, state in saved:
        m.show_viewport = state
    return points, polygons


def interior_faces(rest, polygons, edges, slit_ids):
    """Faces de la cavité buccale (muqueuse comprise) : les sommets EXTÉRIEURS sont atteints par remplissage depuis le sommet du crâne sans traverser les anneaux de la fente ;
    une face est intérieure si elle a au moins un sommet ni extérieur ni de la fente. Les faces faites des seuls sommets de la fente (bourrelet des lèvres) comptent comme lèvre.
    Calculé au repos : la topologie est fixe. Retourne aussi le nombre de sommets intérieurs (contrôle : la fente doit séparer l'intérieur de l'extérieur)."""
    slit = np.zeros(len(rest), bool)
    slit[slit_ids] = True
    neighbors = [[] for _ in range(len(rest))]
    for a, b in edges:
        neighbors[a].append(b)
        neighbors[b].append(a)
    outer = np.zeros(len(rest), bool)
    seed = int(np.argmax(rest[:, 2]))
    outer[seed] = True
    stack = [seed]
    while stack:
        v = stack.pop()
        for n in neighbors[v]:
            if not outer[n] and not slit[n]:
                outer[n] = True
                stack.append(n)
    inner = ~outer & ~slit
    return np.array([bool(inner[list(poly)].any()) for poly in polygons]), int(inner.sum())


def opening_mask(points, polygons, inside, centre):
    """Masque (lignes = z décroissant, colonnes = x croissant) de l'ouverture vue de face : le premier impact du rayon est une face de la cavité (ou rien)."""
    tree = BVHTree.FromPolygons([Vector(p) for p in points], polygons, all_triangles=False)
    xs = np.arange(centre[0] - HALF_X, centre[0] + HALF_X + 1e-9, STEP)
    zs = np.arange(centre[2] + ABOVE, centre[2] - BELOW - 1e-9, -STEP)
    start_y = float(points[:, 1].min()) - 0.05
    mask = np.zeros((len(zs), len(xs)), bool)
    for j, x in enumerate(xs):
        for i, z in enumerate(zs):
            hit = tree.ray_cast(Vector((x, start_y, z)), Vector((0.0, 1.0, 0.0)))
            mask[i, j] = hit[0] is None or bool(inside[hit[2]])
    # composante connexe contenant le centre de la fente (ou le point d'ouverture le plus proche)
    ci, cj = int(round(ABOVE / STEP)), int(round(HALF_X / STEP))
    candidates = np.argwhere(mask)
    if len(candidates) == 0:
        return mask & False, xs, zs
    near = candidates[np.argmin(np.abs(candidates[:, 0] - ci) * 4 + np.abs(candidates[:, 1] - cj))]
    if abs(near[1] - cj) * STEP > 0.006 or abs(near[0] - ci) * STEP > 0.008:
        return mask & False, xs, zs
    keep = np.zeros_like(mask)
    stack = [tuple(near)]
    keep[tuple(near)] = True
    while stack:
        i, j = stack.pop()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < mask.shape[0] and 0 <= b < mask.shape[1] and mask[a, b] and not keep[a, b]:
                keep[a, b] = True
                stack.append((a, b))
    return keep, xs, zs


def shape(mask, xs):
    columns = mask.sum(0) * STEP
    present = np.where(columns > 0)[0]
    if len(present) == 0:
        return {"largeur_mm": 0.0, "hauteur_centre_mm": 0.0, "hauteur_max_mm": 0.0, "rapport_quart": None, "rectangularite": None, "pente_coin": None, "aire_mm2": 0.0}
    left, right = xs[present[0]] - STEP / 2, xs[present[-1]] + STEP / 2
    width = right - left
    middle = (left + right) / 2

    def height_at(x, span=0.0005):
        sel = np.abs(xs - x) <= span
        return float(columns[sel].mean())

    h_centre = height_at(middle)
    h_max = float(columns.max())
    quarter = (height_at(middle - width / 4) + height_at(middle + width / 4)) / 2
    corner = (height_at(middle - 0.45 * width) + height_at(middle + 0.45 * width)) / 2
    area = float(mask.sum()) * STEP * STEP
    return {"largeur_mm": round(width * 1000, 2), "hauteur_centre_mm": round(h_centre * 1000, 2), "hauteur_max_mm": round(h_max * 1000, 2),
            "rapport_quart": round(quarter / h_centre, 3) if h_centre > 0 else None, "rectangularite": round(area / (width * h_max), 3) if h_max > 0 else None,
            "pente_coin": round(corner / h_centre, 3) if h_centre > 0 else None, "aire_mm2": round(area * 1e6, 1)}


def write_mask(mask, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w = mask.shape
    pixels = np.ones((h, w, 4), np.float32)
    pixels[..., :3] = mask[::-1, :, None] * 1.0  # les images Blender commencent en bas
    image = bpy.data.images.new(path.stem, w, h, alpha=False)
    image.pixels = pixels.ravel().tolist()
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


def measure_all():
    addon.register()
    data = np.load(skeleton.JAW_FILE, allow_pickle=False)
    upper_ids, lower_ids = data["slit_upper"], data["slit_lower"]
    slit_ids = np.concatenate([upper_ids, lower_ids])
    rows = {}
    for label, values in MORPHOLOGIES.items():
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.ops.humanloom.create()
        body = bpy.context.object
        for name, value in values.items():
            human.set_value(body, name, value)
        rig = skeleton.install(body)
        pose = rig.pose.bones[skeleton.JAW]
        pose.rotation_mode = "XYZ"
        rest, polygons = evaluated(body)
        edges = np.array([e.vertices[:] for e in body.data.edges])
        triangles = np.array([p[:3] for p in polygons] + [(p[0], p[2], p[3]) for p in polygons if len(p) == 4])
        normals = lambda P: np.cross(P[triangles[:, 1]] - P[triangles[:, 0]], P[triangles[:, 2]] - P[triangles[:, 0]])
        lengths = lambda P: np.linalg.norm(P[edges[:, 0]] - P[edges[:, 1]], axis=1)
        long_edges = lengths(rest) >= 0.003
        centre = rest[slit_ids].mean(0)
        centre[0] = 0.0
        inside, inner_count = interior_faces(rest, polygons, edges, slit_ids)
        print("CAVITE", label, "faces de la cavité", int(inside.sum()), "sommets intérieurs", inner_count, "sur", len(rest))
        assert 0 < inner_count < 2000, "la fente ne sépare pas l'intérieur de la bouche de l'extérieur"
        corner_x = float(np.abs(rest[slit_ids, 0]).max())
        mid_lower = lower_ids[np.abs(rest[lower_ids, 0]) < 0.003]
        side_lower = lower_ids[(np.abs(rest[lower_ids, 0]) > 0.75 * corner_x) & (np.abs(rest[lower_ids, 0]) < 0.9 * corner_x)]
        result = {}
        for angle in ANGLES:
            skeleton.open_jaw(body, angle)
            points, _ = evaluated(body)
            mask, xs, zs = opening_mask(points, polygons, inside, centre)
            row = shape(mask, xs)
            drop_mid = float((rest[mid_lower, 2] - points[mid_lower, 2]).mean())
            drop_side = float((rest[side_lower, 2] - points[side_lower, 2]).mean())
            row["descente_centre_mm"] = round(drop_mid * 1000, 2)
            row["descente_coin_sur_centre"] = round(drop_side / drop_mid, 3) if drop_mid > 1e-5 else None
            row["largeur_commissures_mm"] = round(float(2 * np.abs(points[slit_ids, 0]).max()) * 1000, 2)
            row["triangles_retournes"] = int(((normals(rest) * normals(points)).sum(1) < 0).sum())
            row["etirement_max"] = round(float(np.max(lengths(points)[long_edges] / lengths(rest)[long_edges])), 2)
            result[f"{angle:g}"] = row
            print("FORME", label, f"{angle:g}°", json.dumps(row, ensure_ascii=False))
            if MASKS is not None:
                write_mask(mask, MASKS / f"masque_{label}_{angle:g}.png")
        skeleton.open_jaw(body, 0)
        rows[label] = result
    return rows


if __name__ == "__main__":
    if "--jaw" in ARGS:  # essai d'un autre fichier de poids de mâchoire (prototypes)
        skeleton.JAW_FILE = Path(ARGS[ARGS.index("--jaw") + 1])
    rows = measure_all()
    if OUT:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    print("MESURE_FORME_OK")
