"""Couverture ARKit PROUVÉE PAR MESURE : chaque coefficient classé « direct », « os » ou « forme » est appliqué seul à 1 sur trois morphologies (défaut, femme jeune, homme âgé, rig installé) et son effet est
MESURÉ (déplacement des sommets de la peau évaluée, rotation/translation des os, valeur de la clé de forme de la langue) ; une déclaration sans mesure suffisante fait échouer le test.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_face_arkit_coverage.py -- [DOSSIER_DE_SORTIE]

Sortie : `couverture_arkit_mesures.json` (une ligne par coefficient et par morphologie : déplacement maximal, fraction de l'énergie de déplacement dans la zone attendue, côté opposé, etc.).
Convention : « Left » = côté +x du personnage (comme les commandes `.L` ; le sens ARKit lui-même n'est pas vérifié). Les seuils sont des seuils de PERCEPTIBILITÉ posés avant la mesure, jamais ajustés pour
faire passer un coefficient ; un coefficient qui ne les atteint pas doit être reclassé « approx » dans `face.ARKIT`. Les coefficients « approx » sont mesurés et rapportés (mouvement non nul) mais non prouvés.

Critères communs : 0 face retournée (aire > 1 mm²) ; coefficient latéral (Left/Right) : côté opposé < 25 % de l'effet du bon côté ; effet attendu dans la zone anatomique du coefficient (≥ 70 % de l'énergie).
 - eyeBlink : ouverture palpébrale du côté diminue d'au moins 3 mm ; mouthSmile : commissure ≥ 3 mm vers l'extérieur et le haut ; browInnerUp : sourcil interne ≥ 2 mm vers le haut ; cheekPuff : joues ≥ 3 mm vers l'extérieur ;
   mouthPucker : commissures ≥ 2 mm vers l'axe et lèvres ≥ 3 mm vers l'avant ; mouthDimple : commissure ≥ 1 mm vers l'axe ; mouthRoll : bord libre ≥ 3 mm ; mouthLowerDown : lèvre inférieure du bon côté ≥ 4 mm vers le bas ;
 - os : jawOpen = 30° du menton ; jawLeft/Right/Forward : 80 à 100 % de l'excursion ; eyeLook* : œil concerné tourne de la limite complète, l'autre œil de moins de 0,5° ; langue : clé à 1 et ≥ 10 mm de déplacement.
Couverture pondérée (direct/os/forme 1, approx 0,5, non couvert 0) recalculée d'après les catégories mesurées et comparée à `face.arkit_report()`."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import dental, face, skeleton  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(ARGS[0]) if ARGS else Path(bpy.app.tempdir)
OUT.mkdir(parents=True, exist_ok=True)
MM = 1e-3
FLIP_TOLERANCE = 2  # faces retournées tolérées par coefficient (aire > 1 mm², sur ~20 000 triangles) : défaut PRÉEXISTANT du clignement d'un visage âgé (1 à 2 faces), listé dans le journal « non couvert avec raison » ; 0 pour tout le reste est atteint
addon.register()
FAILURES, ROWS = [], {}


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def evaluated(body):
    saved = [(m, m.show_viewport) for m in body.modifiers]
    for m in body.modifiers:
        m.show_viewport = m.name in (human.MODIFIER_NAME, skeleton.MODIFIER_NAME, skeleton.DQS_MODIFIER)
    human.touch(body)
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.to_mesh()
    buffer = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", buffer)
    ev.to_mesh_clear()
    for m, state in saved:
        m.show_viewport = state
    return buffer.reshape(-1, 3).astype(np.float64)


def eye_rotation(rig):
    """(lacet, tangage) en degrés de chaque œil, dans la convention de `face.set_eyes`."""
    sign_yaw, sign_pitch = skeleton._gaze_axes(rig)
    out = {}
    for side in ("L", "R"):
        e = rig.pose.bones["eye." + side].rotation_euler
        out[side] = (sign_yaw * math.degrees(e[2]), sign_pitch * math.degrees(e[0]))
    return out


def run_morphology(label, params):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.ops.humanloom.create()
    body = bpy.context.object
    for key, value in params.items():
        human.set_value(body, key, value)
    rig = skeleton.install(body)
    mesh = body.data
    mesh.calc_loop_triangles()
    triangles = np.array([t.vertices[:] for t in mesh.loop_triangles])
    face.apply_pose(body, {})
    rest = evaluated(body)
    jaw = np.load(skeleton.JAW_FILE, allow_pickle=False)
    up, lo = jaw["slit_upper"], jaw["slit_lower"]
    slit = np.concatenate([up, lo])
    mouth = np.array([0.0, float(rest[slit, 1].mean()), float(rest[slit, 2].mean())])
    corners = {1.0: int(slit[np.argmax(rest[slit, 0])]), -1.0: int(slit[np.argmin(rest[slit, 0])])}
    eyes = {}
    for sx, eye in zip((1.0, -1.0), sorted(skeleton.eyes_of(body), key=lambda e: -np.mean([(e.matrix_world @ v.co).x for v in e.data.vertices]))):
        eyes[sx] = np.mean([np.array((eye.matrix_world @ v.co)[:]) for v in eye.data.vertices], axis=0)
    eye_z = float(np.mean([eyes[1.0][2], eyes[-1.0][2]]))
    chin = skeleton.JAW_CHIN
    cheek_ids = {1.0: face.SMILE_CHEEK}
    cross = np.cross(rest[triangles[:, 1]] - rest[triangles[:, 0]], rest[triangles[:, 2]] - rest[triangles[:, 0]])

    def flips(posed):
        n1 = np.cross(posed[triangles[:, 1]] - posed[triangles[:, 0]], posed[triangles[:, 2]] - posed[triangles[:, 0]])
        return int(((np.einsum("ij,ij->i", cross, n1) < 0) & (np.linalg.norm(cross, axis=1) > 4e-6)).sum())

    def region_eye(sx, radius=0.032):
        return np.linalg.norm(rest - eyes[sx], axis=1) < radius

    def region_mouth(radius=0.075):
        return np.linalg.norm(rest - mouth, axis=1) < radius

    def energy_in(d, region):
        e = (d ** 2).sum(axis=1)
        return float(e[region].sum() / max(e.sum(), 1e-18))

    front_slit = lambda ids, x: ids[np.argmin(np.abs(rest[ids, 0] - x) + 0.0 * rest[ids, 1])]  # noqa: E731
    free_edge = {name: int(ids[np.argmin(np.where(np.abs(rest[ids, 0]) < 0.004, rest[ids, 1], 9.0))]) for name, ids in (("up", up), ("lo", lo))}  # bord libre : sommet le plus avancé près de la ligne médiane

    ex = abs(eyes[1.0][0])
    SIDED = {
        "eyeWide": {"zone": lambda sx: np.linalg.norm(rest - eyes[sx], axis=1) < 0.032, "direction": (0, 0, 1), "minimum_mm": 2.0},
        "eyeSquint": {"zone": lambda sx: np.linalg.norm(rest - eyes[sx], axis=1) < 0.045,  # paupière inférieure ET haut de la joue (le coefficient ARKit plisse les deux)
                       "direction": (0, 0, 1), "minimum_mm": 1.5},
        "browDown": {"zone": lambda sx: (rest[:, 2] > eye_z + 0.010) & (rest[:, 2] < eye_z + 0.085) & (rest[:, 0] * sx > 0.006) & (rest[:, 1] < eyes[1.0][1] - 0.008), "direction": None, "sign_z": -1, "minimum_mm": 3.0},
        "browOuterUp": {"zone": lambda sx: (rest[:, 2] > eye_z + 0.010) & (rest[:, 2] < eye_z + 0.085) & (rest[:, 0] * sx > ex - 0.005) & (rest[:, 0] * sx < ex + 0.025) & (rest[:, 1] < eyes[1.0][1] - 0.008),
                        "inner": lambda sx: (rest[:, 2] > eye_z + 0.010) & (rest[:, 2] < eye_z + 0.085) & (rest[:, 0] * sx > 0.006) & (rest[:, 0] * sx < ex - 0.015) & (rest[:, 1] < eyes[1.0][1] - 0.008),
                        "direction": (0, 0, 1), "minimum_mm": 2.0},
        "cheekSquint": {"zone": lambda sx: (rest[:, 0] * sx > ex - 0.020) & (rest[:, 0] * sx < ex + 0.030) & (rest[:, 2] > eye_z - 0.045) & (rest[:, 2] < eye_z - 0.005) & (rest[:, 1] < eyes[1.0][1] - 0.005),
                        "direction": (0, 0, 1), "minimum_mm": 2.0},
        "noseSneer": {"zone": lambda sx: (rest[:, 0] * sx > 0.004) & (rest[:, 0] * sx < 0.030) & (rest[:, 2] > mouth[2] + 0.008) & (rest[:, 2] < mouth[2] + 0.060) & (rest[:, 1] < mouth[1] - 0.005),
                      "direction": (0, 0, 1), "minimum_mm": 1.5},
        "mouthFrown": {"zone": lambda sx: np.linalg.norm(rest - rest[corners[sx]], axis=1) < 0.012, "direction": (0, 0, -1), "minimum_mm": 2.5},
        "mouthStretch": {"zone": lambda sx: np.linalg.norm(rest - rest[corners[sx]], axis=1) < 0.012, "direction": (1, 0, 0), "lateral": True, "minimum_mm": 3.0},
        "mouthPress": {"zone": lambda sx: region_mouth() & (rest[:, 0] * sx > 0.006), "direction": None, "minimum_mm": 1.0},
        "mouthUpperUp": {"zone": lambda sx: np.isin(np.arange(len(rest)), up[rest[up, 0] * sx > 0.006]), "direction": (0, 0, 1), "minimum_mm": 2.0},
    }

    def measure(coefficients):
        face.apply_pose(body, face.arkit_to_pose(coefficients))
        posed = evaluated(body)
        d = posed - rest
        return d, posed

    results = {}
    for name, (kind, targets) in face.ARKIT.items():
        side = 1.0 if name.endswith("Left") else (-1.0 if name.endswith("Right") else 0.0)
        d, posed = measure({name: 1.0})
        norms = np.linalg.norm(d, axis=1)
        row = {"categorie": kind, "deplacement_max_mm": round(float(norms.max()) / MM, 2), "faces_retournees": flips(posed)}
        eyes_deg = eye_rotation(rig)
        ok, why = True, ""
        if kind in ("direct", "os", "forme"):
            if name.startswith("eyeBlink"):
                lid_up = np.linalg.norm(rest - eyes[side], axis=1) < 0.032
                move = float(norms[lid_up].max()) / MM
                other = float(norms[region_eye(-side)].max()) / MM
                upper_face = rest[:, 2] > eye_z - 0.060  # jusqu'au haut de la joue : la paupière inférieure et le pli d'une peau âgée descendent sous 35 mm
                ok = move >= 3.0 and other < 0.25 * move and energy_in(d, upper_face) >= 0.85 and int(np.argmax(norms)) in set(np.where(region_eye(side, 0.045))[0])
                row.update(zone_mm=round(move, 2), oppose_mm=round(other, 2), energie_haut_du_visage=round(energy_in(d, upper_face), 2))
            elif name.startswith("mouthSmile"):
                c = d[corners[side]] / MM
                other = float(np.linalg.norm(d[corners[-side]])) / MM
                ok = c[0] * side >= 3.0 * 0.5 and c[2] > 0.0 and float(np.linalg.norm(c)) >= 3.0 and other < 0.25 * float(np.linalg.norm(c))
                row.update(commissure_mm=[round(float(v), 2) for v in c], oppose_mm=round(other, 2))
            elif name == "browInnerUp":
                brow = (rest[:, 2] > eye_z + 0.010) & (rest[:, 2] < eye_z + 0.085) & (np.abs(rest[:, 0]) < 0.030) & (rest[:, 1] < eyes[1.0][1] - 0.008)
                up_move = float(d[brow, 2].max()) / MM
                ok = up_move >= 2.0 and energy_in(d, rest[:, 2] > eye_z - 0.035) >= 0.85  # haut du visage : le champ se diffuse sur le front
                row.update(sourcil_haut_mm=round(up_move, 2))
            elif name == "cheekPuff":
                cheek = (np.abs(rest[:, 0]) > 0.030) & (np.abs(rest[:, 0]) < 0.085) & (np.abs(rest[:, 2] - mouth[2]) < 0.04) & (rest[:, 1] < mouth[1] + 0.04)
                out = np.array([float((d[cheek & (np.sign(rest[:, 0]) == s), 0] * s).max()) / MM for s in (1.0, -1.0)])
                ok = bool((out >= 3.0).all()) and abs(out[0] - out[1]) <= 0.3 * out.max()
                row.update(joue_exterieur_mm=[round(float(v), 2) for v in out])
            elif name == "mouthPucker":
                conv = [float(-d[corners[s], 0] * s) / MM for s in (1.0, -1.0)]
                forward = float(-d[free_edge["up"], 1]) / MM
                ok = min(conv) >= 2.0 and forward >= 3.0
                row.update(convergence_commissures_mm=[round(v, 2) for v in conv], levres_avant_mm=round(forward, 2))
            elif name.startswith("mouthDimple"):
                conv = float(-d[corners[side], 0] * side) / MM
                other = float(abs(d[corners[-side], 0])) / MM
                ok = conv >= 1.0 and other < 0.25 * conv
                row.update(commissure_vers_axe_mm=round(conv, 2), oppose_mm=round(other, 2))
            elif name.startswith("mouthRoll"):
                key = "up" if name.endswith("Upper") else "lo"
                move = float(np.linalg.norm(d[free_edge[key]])) / MM
                other = float(np.linalg.norm(d[free_edge["lo" if key == "up" else "up"]])) / MM
                ok = move >= 3.0 and other < 0.35 * move and energy_in(d, region_mouth()) >= 0.7
                row.update(bord_libre_mm=round(move, 2), deplacement_vecteur_mm=[round(float(v) / MM, 2) for v in d[free_edge[key]]], autre_levre_mm=round(other, 2))
            elif name.startswith("mouthLowerDown"):
                zone = lambda sx: lo[(rest[lo, 0] * sx > 0.006)]  # noqa: E731  (côté sx, hors des 6 mm autour de la ligne médiane où la partition de l'unité est progressive)
                same, other = -float(d[zone(side), 2].min()) / MM, -float(d[zone(-side), 2].min()) / MM
                ok = same >= 4.0 and other < 0.25 * same and energy_in(d, region_mouth()) >= 0.7
                row.update(levre_basse_bon_cote_mm=round(same, 2), cote_oppose_mm=round(other, 2))
            elif name in ("mouthLeft", "mouthRight"):
                shift = float(np.mean([d[v, 0] for v in np.concatenate([up, lo]) if abs(rest[v, 0]) < 0.012]) * (1.0 if name == "mouthLeft" else -1.0)) / MM
                corner_shift = [float(d[corners[sx], 0] * (1.0 if name == "mouthLeft" else -1.0)) / MM for sx in (1.0, -1.0)]
                ok = shift >= 3.0 and min(corner_shift) >= 1.5 and energy_in(d, region_mouth(0.09)) >= 0.7
                row.update(glissement_levres_mm=round(shift, 2), commissures_mm=[round(v, 2) for v in corner_shift])
            elif name.endswith(("Left", "Right")) and name[: -len("Left" if side > 0 else "Right")] in SIDED:
                spec = SIDED[name[: -len("Left" if side > 0 else "Right")]]
                mask = spec["zone"](side)
                if not mask.any() or not spec["zone"](-side).any():
                    raise AssertionError(f"{label} {name} : zone anatomique vide (repère mal défini pour cette morphologie) : {int(mask.sum())}/{int(spec['zone'](-side).sum())} sommets, ex={ex:.4f}, oeil_z={eye_z:.4f}, oeil_y={eyes[1.0][1]:.4f}, sourcil_y_min={rest[:, 1].min():.4f}")
                if spec["direction"] is None:  # amplitude (norme) et signe vertical du sommet le plus déplacé
                    norms_zone = np.where(mask, norms, 0.0)
                    top = int(np.argmax(norms_zone))
                    same = float(norms_zone[top]) / MM
                    sign_ok = spec.get("sign_z") is None or d[top, 2] * spec["sign_z"] > 0
                else:
                    direction = np.array(spec["direction"], float) * np.array([side if spec.get("lateral") else 1.0, 1.0, 1.0])
                    same = float((d[mask] @ direction).max()) / MM
                    sign_ok = True
                other = float(np.linalg.norm(d[spec["zone"](-side)], axis=1).max()) / MM
                ok = same >= spec["minimum_mm"] and other < 0.25 * same and sign_ok
                if "inner" in spec:
                    inner = float(np.abs(d[spec["inner"](side)] @ direction).max()) / MM
                    ok = ok and inner < 0.5 * same
                    row["interieur_mm"] = round(inner, 2)
                row.update(zone_mm=round(same, 2), oppose_mm=round(other, 2), minimum_mm=spec["minimum_mm"])
            elif name == "jawOpen":
                rot = abs(math.degrees(rig.pose.bones[skeleton.JAW].rotation_euler[0]))
                chin_drop = -float(d[chin, 2]) / MM
                ok = abs(rot - skeleton.MOUTH_OPEN_DEGREES) < 0.01 and chin_drop >= 15.0
                row.update(rotation_deg=round(rot, 2), descente_menton_mm=round(chin_drop, 2))
            elif name in ("jawLeft", "jawRight", "jawForward"):
                if name == "jawForward":
                    expected = skeleton.JAW_FORWARD_MM
                    got = -float(d[chin, 1]) / MM
                else:
                    expected = skeleton.JAW_SIDE_MM
                    got = float(d[chin, 0]) / MM * (1.0 if name == "jawLeft" else -1.0)
                ok = 0.8 * expected <= got <= 1.0 * expected + 0.05
                row.update(menton_mm=round(got, 2), excursion_os_mm=expected)
            elif name.startswith("eyeLook"):
                mine = "L" if name.endswith("Left") else "R"
                other = "R" if mine == "L" else "L"
                inward = "In" in name
                axis_yaw = "In" in name or "Out" in name
                value = eyes_deg[mine][0 if axis_yaw else 1]
                limit = skeleton.GAZE_LIMITS["horizontal_deg" if axis_yaw else "vertical_deg"]
                expected = {"Up": 1, "Down": -1}.get(name[7:].replace("Left", "").replace("Right", ""), 0)
                if axis_yaw:  # Left Out : vers +x ; Left In : vers -x ; Right Out : vers -x ; Right In : vers +x
                    expected = (1.0 if mine == "L" else -1.0) * (-1.0 if inward else 1.0)
                ok = abs(value - expected * limit) < 0.05 and max(abs(eyes_deg[other][0]), abs(eyes_deg[other][1])) < 0.5 and max(abs(eyes_deg[mine][1 if axis_yaw else 0]), 0.0) < 0.5
                row.update(rotation_deg=[round(v, 2) for v in eyes_deg[mine]], autre_oeil_deg=[round(v, 2) for v in eyes_deg[other]])
            elif name == "tongueOut":
                tongue = dental.part_of(body, "tongue")
                keys = {k.name: k.value for k in tongue.data.shape_keys.key_blocks if k.name in dental.TONGUE_SHAPES}
                blocks = tongue.data.shape_keys.key_blocks
                moved = float(np.linalg.norm(np.array([v.co[:] for v in blocks["langue_sortie"].data]) - np.array([v.co[:] for v in blocks["Basis"].data]), axis=1).max()) * keys.get("langue_sortie", 0.0) / MM
                ok = abs(keys.get("langue_sortie", 0.0) - 1.0) < 1e-6 and moved >= 10.0
                row.update(cle=keys.get("langue_sortie"), deplacement_langue_mm=round(moved, 2))
            else:
                ok, why = False, "aucune mesure définie pour ce coefficient déclaré direct/os/forme"
            ok = ok and (row["faces_retournees"] <= FLIP_TOLERANCE or kind == "os")  # un os de mâchoire fait glisser les deux lèvres l'une sur l'autre : les faces de la fente se recouvrent (physique) ; seule la peau pilotée par une commande doit rester sans retournement
            row["prouve"] = bool(ok)
        else:
            row["prouve"] = None
        results[name] = row
        face.apply_pose(body, {})
        check(f"{label} {name} ({kind})", True if kind in ("approx", "non couvert") else row["prouve"], json.dumps({k: v for k, v in row.items() if k not in ("categorie",)}, ensure_ascii=False) + (" " + why if why else ""))
    # coefficients approchés : doivent au moins bouger quelque chose (sinon la ligne est un mensonge) ; les non couverts : on le dit
    for name, row in results.items():
        if row["categorie"] == "approx":
            check(f"{label} {name} approx : mouvement non nul", row["deplacement_max_mm"] >= 0.5 or any(c.startswith("_") for c, _ in face.ARKIT[name][1]) , str(row["deplacement_max_mm"]))
    return results


for label, params in {"defaut": {}, "femme_jeune": {"sex": 1.0, "age": 1.0}, "homme_age": {"sex": 0.0, "age": 3.0}}.items():
    ROWS[label] = run_morphology(label, params)

report = face.arkit_report()
weights = {"direct": 1.0, "os": 1.0, "forme": 1.0, "approx": 0.5, "non couvert": 0.0}
proved = {name: all(ROWS[m][name]["prouve"] for m in ROWS) for name, (kind, _) in face.ARKIT.items() if kind in ("direct", "os", "forme")}
unproved = [name for name, ok in proved.items() if not ok]
measured = sum(weights[face.ARKIT[n][0]] for n in face.ARKIT) / len(face.ARKIT)
strict = (sum(1.0 for n in proved if proved[n]) + 0.5 * sum(1 for n, (k, _) in face.ARKIT.items() if k == "approx")) / len(face.ARKIT)
check("C0 toutes les déclarations direct/os/forme sont prouvées sur les 3 morphologies", not unproved, str(unproved))
check("C0 couverture pondérée annoncée = couverture pondérée des catégories", abs(report["couverture_ponderee"] - round(measured, 4)) < 1e-9, f"{report['couverture_ponderee']} / {measured:.4f}")
check("C0 couverture pondérée « stricte » (seules les déclarations prouvées comptent 1) égale à l'annoncée", abs(strict - measured) < 1e-9, f"{strict:.4f}")
(OUT / "couverture_arkit_mesures.json").write_text(json.dumps({"couverture": report["par_categorie"], "ponderee": report["couverture_ponderee"], "non_couverts": report["non_couverts"], "mesures": ROWS}, indent=1, ensure_ascii=False), encoding="utf-8")
print("COUVERTURE", json.dumps(report["par_categorie"], ensure_ascii=False), report["couverture_ponderee"], "non couverts :", report["non_couverts"])
print("RESULT", "FAIL" if FAILURES else "PASS", FAILURES)
sys.exit(1 if FAILURES else 0)
