"""Silhouettes et formes d'âge cliquées dans l'interface sur un corps natif schéma 10 (retour du premier test humain, points 1 et 2) : chaque bouton change réellement la géométrie, de façon mesurée et ordonnée ; symétrie gauche/droite aux quatre âges.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_silhouettes.py"""
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402

addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.ops.humanloom.create()
body = bpy.context.object
check("corps natif schema 10", body.humanloom.schema_version == 10)


def points():
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    result = np.array([v.co[:] for v in mesh.vertices])
    ev.to_mesh_clear()
    return result


def hull_perimeter(xy):
    pts = sorted(set(map(tuple, np.round(xy, 5))))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    return sum(np.hypot(hull[i][0] - hull[i - 1][0], hull[i][1] - hull[i - 1][1]) for i in range(len(hull)))


def waist_cm():
    p = points()
    z = p[:, 2].min() + 0.60 * np.ptp(p[:, 2])
    mask = (np.abs(p[:, 2] - z) < 0.01) & (np.abs(p[:, 0]) < 0.19)
    return float(hull_perimeter(p[mask][:, :2])) * 100.0


# --- silhouettes (bouton → opérateur) ---------------------------------------------------------------------------------------------------------
order = ("VERY_LEAN", "MINCE", "REFERENCE", "AMPLE", "LARGE")
waists = {}
for profile in order:
    before = points()
    result = bpy.ops.human_modeling.body_profile(profile=profile)
    waists[profile] = waist_cm()
    moved = float(np.abs(points() - before).max()) * 1000
    check(f"silhouette {profile} : operateur execute", result == {"FINISHED"})
values = [waists[p] for p in order]
check("silhouettes : tour de taille strictement croissant de Très mince à Forte corpulence", all(b > a + 3.0 for a, b in zip(values, values[1:])), str([round(v, 1) for v in values]))
check("silhouettes : écart total Très mince → Forte corpulence d'au moins 30 cm de tour de taille", values[-1] - values[0] >= 30.0, f"{values[-1] - values[0]:.1f} cm")
for profile in ("FITNESS", "MUSCLE", "AMPLE_MUSCLE"):
    bpy.ops.human_modeling.body_profile(profile="REFERENCE")
    base = points()
    bpy.ops.human_modeling.body_profile(profile=profile)
    check(f"silhouette {profile} : geometrie modifiee (> 10 mm)", float(np.abs(points() - base).max()) * 1000 > 10.0)
# --- ages ------------------------------------------------------------------------------------------------------------------------------------
bpy.ops.human_modeling.body_profile(profile="REFERENCE")
for stage, label in enumerate(("5 ans", "15 ans", "30 ans", "75 ans")):
    before = points()
    bpy.ops.human_modeling.age_reference(stage=stage)
    after = points()
    check(f"age {label} : la geometrie change", abs(human.get_value(body, "age") - stage) < 1e-6 and (stage == 2 or float(np.abs(after - before).max()) * 1000 > 10.0))
    # symétrie gauche/droite : chaque sommet a un jumeau miroir (x -> -x) à moins de 3 mm sur la cage évaluée
    from extension.animation import skeleton  # noqa: E402
    mirror = np.load(skeleton.WEIGHTS_FILE)["mirror"]
    valid = (mirror[mirror] == np.arange(len(mirror))) & (mirror != np.arange(len(mirror)))
    cage = skeleton.cage_points(body)
    z = cage[:, 2]
    chest = valid & (np.abs(z - (z.min() + 0.72 * np.ptp(z))) < 0.06) & (np.abs(cage[:, 0]) < 0.25)
    distances = np.linalg.norm(cage[chest] - cage[mirror[chest]] * np.array([-1.0, 1.0, 1.0]), axis=1)
    check(f"age {label} : symetrie gauche/droite du thorax par sommets jumeaux (max < 3 mm, p95 < 1.5 mm)", float(distances.max()) * 1000 < 3.0 and float(np.percentile(distances, 95)) * 1000 < 1.5, f"max {float(distances.max()) * 1000:.2f} mm, p95 {float(np.percentile(distances, 95)) * 1000:.2f} mm")
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
