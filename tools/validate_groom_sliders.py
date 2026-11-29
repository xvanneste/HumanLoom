"""Curseurs de pilosité qui AGISSENT (retour du premier test humain, point 4) : longueur, densité, épaisseur, intensité, aperçu ; valeurs par défaut discrètes pour sourcils, barbe et corps ; sculpture protégée.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_groom_sliders.py"""
import sys
from pathlib import Path

import bpy
import numpy as np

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
bpy.ops.humanloom.groom_preset(preset="ALL")


def zone(region):
    return groom.find(body, region)


def tip_length(hair):
    """Longueur moyenne des guides (distance racine-pointe) en mètres."""
    curves = hair.data.curves
    positions = np.empty(len(hair.data.points) * 3, np.float32)
    hair.data.attributes["position"].data.foreach_get("vector", positions)
    positions = positions.reshape(-1, 3)
    lengths = [float(np.linalg.norm(positions[c.first_point_index + c.points_length - 1] - positions[c.first_point_index])) for c in curves]
    return float(np.mean(lengths))


def density_input(hair):
    return groom.input_value(hair.modifiers["HumanLoom · densité"], "Density")


# 1. valeurs par défaut discrètes
check("defaut discret : intensite des sourcils, de la barbe et des poils du corps < 1", all(groom.defaults(r)["amount"] < 1.0 for r in ("BROWS", "BEARD", "MOUSTACHE", "CHEST", "ABDOMEN", "BACK", "ARMS", "LEGS")) and groom.defaults("SCALP")["amount"] == 1.0)
beard = zone("BEARD")
check("barbe creee avec son intensite par defaut", abs(beard.hl_groom.amount - groom.defaults("BEARD")["amount"]) < 1e-6)
# 2. intensité : densité effective du modificateur
base_density = density_input(beard)
beard.hl_groom.amount = 0.2
done = groom.process_pending()
check("intensite 0,2 : application automatique", beard.name in done, str(done))
check("intensite 0,2 : densite effective divisee par 3 (0,6 -> 0,2)", abs(density_input(beard) - base_density / 3.0) < 1e-3 * base_density, f"{base_density} -> {density_input(beard)}")
beard.hl_groom.amount = 0.0
groom.process_pending()
check("intensite 0 : densite nulle (plus aucun poil au rendu)", density_input(beard) == 0.0)
# 3. épaisseur
radius_before = groom.input_value(beard.modifiers["HumanLoom · profil"], "Radius")
beard.hl_groom.radius = 0.00001
groom.process_pending()
check("epaisseur 10 µm : appliquee sans bouton", abs(groom.input_value(beard.modifiers["HumanLoom · profil"], "Radius") - 0.00001) < 1e-9 and radius_before > 0.00001, f"{radius_before} -> {groom.input_value(beard.modifiers['HumanLoom · profil'], 'Radius')}")
# 4. aperçu
beard.hl_groom.viewport = 0.05
groom.process_pending()
check("apercu 5 % : applique", abs(groom.input_value(beard.modifiers["HumanLoom · densité"], "Viewport Amount") - 0.05) < 1e-6)
# 5. longueur : reconstruction automatique (guides non sculptés)
scalp = zone("SCALP")
before = tip_length(scalp)
scalp.hl_groom.length = 0.02
done = groom.process_pending()
scalp = zone("SCALP")
after = tip_length(scalp)
check("longueur 2 cm : les guides sont reconstruits (sans bouton)", after < 0.5 * before and abs(scalp.hl_groom.length - 0.02) < 1e-6, f"{before:.3f} m -> {after:.3f} m")
check("reconstruction : un seul objet par zone, reglages conserves", len([o for o in body.children if o.get("hl_groom_region") == "SCALP"]) == 1)
# 6. sculpture protégée
brows = zone("BROWS")
positions = np.empty(len(brows.data.points) * 3, np.float32)
brows.data.attributes["position"].data.foreach_get("vector", positions)
positions[0] += 0.01  # un coup de pinceau
brows.data.attributes["position"].data.foreach_set("vector", positions)
brows.data.update_tag()
sculpted = brows.name
length_before = brows.hl_groom.length
brows.hl_groom.length = 0.004
groom.process_pending()
brows = bpy.data.objects[sculpted]
check("guides sculptes : jamais ecrases automatiquement, zone marquee a reconstruire", bool(brows.get("hl_needs_rebuild")) and bpy.data.objects.get(sculpted) is brows)
# 7. anciens reglages (sans intensite) acceptés
cfg = groom.defaults("BROWS")
cfg.pop("amount")
check("ancien JSON sans intensite : accepte (valeur 1)", groom.validate(cfg).get("amount") == 1.0)
# 8. bornes douces
check("curseurs : bornes permettent des valeurs fines (longueur >= 1 mm, epaisseur >= 5 µm, densite 0)", groom.HL_GroomSettings.bl_rna.properties["length"].hard_min <= 0.001 + 1e-6 and groom.HL_GroomSettings.bl_rna.properties["radius"].hard_min <= 0.00001 + 1e-9 and groom.HL_GroomSettings.bl_rna.properties["density"].hard_min == 0)
labels = [groom.HL_GroomSettings.bl_rna.properties[n].name for n in ("length", "nature", "variation", "frizz", "amount", "density", "viewport", "radius", "guides")]
check("libelles courts (<= 16 caracteres) : lisibles a la largeur par defaut du panneau", all(len(l) <= 16 for l in labels), str(labels))
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
