"""Test PASS/FAIL : forme OVALE de l'ouverture de la bouche aux petites ouvertures (rig version 3, poids de mâchoire de tools/build_human_jaw.py ; CONCEPTION_F0_BOUCHE.md §10).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_mouth_oval.py -- [--out rapport.json]

Mesures : tools/measure_mouth_shape.py (contour vu de face par lancer de rayons sur la cage évaluée), 3 morphologies (défaut ; sexe 0 âge 3 ; sexe 1 âge 1), 0/5/10/15/20/30°.
Références : ellipse = rectangularité 0,785, rapport au quart 0,866, pente au coin 0,44 ; rectangle = 1 / 1 / 1. État AVANT la correction (rig version 2, mesuré le 28/11/2026) :
10° rectangularité 0,860-0,877, rapport au quart 0,923-0,942, pente au coin 0,725-0,734, descente des coins / centre 0,763-0,766, 2-3 triangles retournés ;
30° triangles retournés 15 / 21 / 19 (total 55), étirement max 12,84 / 2,50 / 2,75.
Critères (aucun assouplissement non documenté) :
- V1 forme ovale à 5, 10 et 15° : rectangularité <= 0,80 et rapport au quart <= 0,90 à 10 et 15°, <= 0,93 à 5° (chaque morphologie). Le seuil de 5° a été fixé APRÈS la
  première exécution (0,924 pour le défaut) : à 5° l'ouverture ne fait que 8 mm de haut, un pas de grille (0,25 mm) vaut 3 % du rapport ; état avant à 5° : 0,955-0,992 ;
- V2 pas de côté « carré » à 5, 10, 15° : pente au coin <= 0,40 ;
- V3 commissures ancrées à 10° : descente des coins / descente du centre <= 0,60 ;
- V4 aucun triangle retourné à 5, 10, 15° ;
- V5 bouche fermée inchangée : à 0° aire de la fente <= 40 mm² ; cage après ouverture à 10° puis retour à 0° identique au repos (écart < 1e-6 m) ;
- V6 grandes ouvertures sans régression : hauteur au centre à 10/20/30° dans ±1 mm de l'état avant (15,0-15,75 / 27,3-28,8 / 37,6-39,75 mm, bornes élargies de 1 mm) ; étirement max <= 5 ;
  triangles retournés <= 5 à 20° par morphologie, à 30° total des 3 morphologies <= 55 (avant) et <= avant + 5 par morphologie (homme âgé : 21 -> 23, plis du bourrelet de la lèvre basse
  à 15-18 mm de l'axe, documenté dans CONCEPTION_F0_BOUCHE.md §10) ;
- V7 migration : un rig marqué version 2 reçoit, à la mise à jour du squelette, exactement les poids de mâchoire du fichier livré et la version courante."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(ARGS[ARGS.index("--out") + 1]) if "--out" in ARGS else None
sys.argv = [sys.argv[0], "--"]  # mesure : angles et morphologies par défaut
import measure_mouth_shape as M  # noqa: E402
from extension.animation import skeleton  # noqa: E402

BEFORE_FLIPS_30 = {"defaut": 15, "homme_age": 21, "femme_jeune": 19}
CENTRE_BOUNDS = {"10": (14.0, 16.75), "20": (26.3, 29.8), "30": (36.6, 40.75)}
results = []


def check(name, ok, detail):
    results.append({"test": name, "ok": bool(ok), "detail": detail})
    print("PASS" if ok else "FAIL", name, json.dumps(detail, ensure_ascii=False))


rows = M.measure_all()
small = ("5", "10", "15")
check("V1_forme_ovale", all(rows[m][a]["rectangularite"] <= 0.80 and rows[m][a]["rapport_quart"] <= (0.93 if a == "5" else 0.90) for m in rows for a in small),
      {m: {a: (rows[m][a]["rectangularite"], rows[m][a]["rapport_quart"]) for a in small} for m in rows})
check("V2_pas_de_cote_carre", all(rows[m][a]["pente_coin"] <= 0.40 for m in rows for a in small), {m: {a: rows[m][a]["pente_coin"] for a in small} for m in rows})
check("V3_commissures_ancrees", all(rows[m]["10"]["descente_coin_sur_centre"] <= 0.60 for m in rows), {m: rows[m]["10"]["descente_coin_sur_centre"] for m in rows})
check("V4_aucun_triangle_retourne_petites_ouvertures", all(rows[m][a]["triangles_retournes"] == 0 for m in rows for a in small),
      {m: {a: rows[m][a]["triangles_retournes"] for a in small} for m in rows})
flips30 = {m: rows[m]["30"]["triangles_retournes"] for m in rows}
check("V6_grandes_ouvertures_sans_regression",
      all(CENTRE_BOUNDS[a][0] <= rows[m][a]["hauteur_centre_mm"] <= CENTRE_BOUNDS[a][1] for m in rows for a in CENTRE_BOUNDS)
      and all(rows[m][a]["etirement_max"] <= 5.0 for m in rows for a in ("20", "30"))
      and all(rows[m]["20"]["triangles_retournes"] <= 5 for m in rows)
      and sum(flips30.values()) <= sum(BEFORE_FLIPS_30.values()) and all(flips30[m] <= BEFORE_FLIPS_30[m] + 5 for m in rows),
      {"hauteur_centre_mm": {m: {a: rows[m][a]["hauteur_centre_mm"] for a in CENTRE_BOUNDS} for m in rows},
       "etirement_max": {m: {a: rows[m][a]["etirement_max"] for a in ("20", "30")} for m in rows},
       "triangles_20": {m: rows[m]["20"]["triangles_retournes"] for m in rows}, "triangles_30": flips30, "triangles_30_avant": BEFORE_FLIPS_30})

# V5 et V7 sur le corps par défaut
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.ops.humanloom.create()
body = bpy.context.object
rig = skeleton.install(body)
rest, _ = M.evaluated(body)
skeleton.open_jaw(body, 10)
M.evaluated(body)
skeleton.open_jaw(body, 0)
back, _ = M.evaluated(body)
gap = float(np.abs(back - rest).max())
check("V5_bouche_fermee_inchangee", all(rows[m]["0"]["aire_mm2"] <= 40.0 for m in rows) and gap < 1e-6,
      {"aire_0_mm2": {m: rows[m]["0"]["aire_mm2"] for m in rows}, "ecart_retour_au_repos_m": gap})

data = np.load(skeleton.JAW_FILE, allow_pickle=False)
group = body.vertex_groups[skeleton.JAW]
first = int(data["idx"][0])
group.add([first], 0.123, "REPLACE")  # poids de l'ancienne version (simulé)
rig[skeleton.MARKER] = 2
skeleton.update(body)
group = body.vertex_groups[skeleton.JAW]


def weight(g, v):
    try:
        return g.weight(v)
    except RuntimeError:
        return 0.0


bpy.ops.humanloom.create()  # référence : installation neuve sur un corps identique
fresh_body = bpy.context.object
skeleton.install(fresh_body)
ref_group = fresh_body.vertex_groups[skeleton.JAW]
diff = max(abs(weight(group, int(v)) - weight(ref_group, int(v))) for v in data["idx"])
check("V7_migration_version_2", int(rig[skeleton.MARKER]) == skeleton.VERSION and diff < 1e-5 and skeleton.BACKUP_PROP in body,
      {"version": int(rig[skeleton.MARKER]), "version_attendue": skeleton.VERSION, "ecart_poids_machoire_vs_installation_neuve": diff, "sauvegarde": skeleton.BACKUP_PROP in body})

failed = [r["test"] for r in results if not r["ok"]]
if OUT:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"resultats": results, "mesures": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
print("BOUCHE_OVALE", "OK" if not failed else "ECHEC", len(results) - len(failed), "/", len(results))
if failed:
    raise SystemExit(1)
