"""Paramètres de pièces lus dans la scène : validation de schéma (audit GRM-016).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_garment_params.py"""
import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import garments  # noqa: E402
from extension.animation import skeleton  # noqa: E402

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
skeleton.install(body, correctives=False)
piece = garments.add_garment(body, "t_shirt")
good = piece[garments.PARAMS]
check("GRM-016 parametres valides acceptes", isinstance(garments.params_of(piece), dict))
cases = {"absent": None, "pas du JSON": "{pas du json", "pas un objet": "[1, 2]", "couleur incomplete": json.dumps({"couleur": [0.5, 0.5]}), "couleur NaN": '{"couleur": [NaN, 0, 0]}', "decalage texte": json.dumps({"decalage_mm": "grand"}),
         "sommets invalides": json.dumps({"sommets_du_corps": [1, -2]}), "sommets flottants": json.dumps({"sommets_du_corps": [1.5]})}
for label, value in cases.items():
    if value is None:
        del piece[garments.PARAMS]
    else:
        piece[garments.PARAMS] = value
    try:
        garments.params_of(piece)
        outcome = "aucune erreur"
    except ValueError:
        outcome = "ok"
    except Exception as error:  # noqa: BLE001
        outcome = type(error).__name__
    check(f"GRM-016 {label} : ValueError explicite", outcome == "ok", outcome)
piece[garments.PARAMS] = good
try:
    garments.set_color(piece, (0.1, 0.2, 0.3))
    ok = True
except Exception:  # noqa: BLE001
    ok = False
check("GRM-016 parametres restaures : set_color fonctionne", ok)
piece[garments.PARAMS] = "{pas du json"
before = garments.color_of(piece)
try:
    garments.set_color(piece, (0.9, 0.9, 0.9))
    refused = False
except ValueError:
    refused = True
check("GRM-016 JSON corrompu : set_color refuse sans muter le materiau", refused and garments.color_of(piece) == before)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
