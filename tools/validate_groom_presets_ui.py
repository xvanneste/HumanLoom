"""Préréglages de pilosité par l'opérateur de l'interface (retour du premier test humain, point 3) : remplacer, ajouter, retirer (zone, cheveux, barbe, corps, tout), changer de coiffure.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_groom_presets_ui.py"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import groom  # noqa: E402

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


def zones():
    return sorted(o["hl_groom_region"] for o in body.children if o.type == "CURVES" and o.get("hl_groom_region"))


def length(region):
    return groom.find(body, region).hl_groom.length


bpy.ops.humanloom.groom_preset(preset="SHORT")
check("Court : cheveux + sourcils crees", zones() == ["BROWS", "SCALP"], str(zones()))
short = length("SCALP")
bpy.ops.humanloom.groom_preset(preset="LONG")
check("Long (mode remplacer) : la coiffure CHANGE (longueur 5,5 cm -> 30 cm), toujours une seule zone cheveux", zones() == ["BROWS", "SCALP"] and abs(length("SCALP") - 0.30) < 1e-4 and length("SCALP") > short, f"{short} -> {length('SCALP')}")
bpy.ops.humanloom.groom_preset(preset="CURLY")
check("Boucle : la coiffure change encore (nature 0,5)", abs(groom.find(body, "SCALP").hl_groom.nature - 0.5) < 1e-4)
bpy.ops.humanloom.groom_preset(preset="SHORT", replace=False)
check("Court en mode ajouter : rien ne change (boucle conservee)", abs(groom.find(body, "SCALP").hl_groom.nature - 0.5) < 1e-4)
bpy.ops.humanloom.groom_clear(group="SCALP")
check("Chauve : cheveux retires, sourcils conserves", zones() == ["BROWS"], str(zones()))
bpy.ops.humanloom.groom_preset(preset="STUBBLE")
check("Barbe courte : barbe + moustache", zones() == ["BEARD", "BROWS", "MOUSTACHE"], str(zones()))
bpy.ops.humanloom.groom_clear(group="BEARD")
check("Sans barbe : barbe et moustache retirees", zones() == ["BROWS"], str(zones()))
bpy.ops.humanloom.groom_preset(preset="ALL")
check("Pilosite adulte : 11 zones", len(zones()) == 11, str(zones()))
bpy.ops.humanloom.groom_clear(group="BODY")
check("Sans poils du corps : il reste cheveux, sourcils, barbe, moustache", zones() == ["BEARD", "BROWS", "MOUSTACHE", "SCALP"], str(zones()))
body.hl_groom_region = "BROWS"
bpy.ops.humanloom.groom_clear(group="ACTIVE")
check("Zone active (sourcils) retiree", "BROWS" not in zones())
bpy.ops.humanloom.groom_clear(group="ALL")
check("Tout retirer : plus aucune zone ni objet de pilosite", zones() == [] and not [o for o in bpy.data.objects if o.type == "CURVES"])
bpy.ops.humanloom.groom_clear(group="ALL")
check("Retirer sans rien a retirer : sans erreur", True)
bpy.ops.humanloom.groom_preset(preset="LONG")
check("Reconstruire apres tout retirer", "SCALP" in zones())
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
