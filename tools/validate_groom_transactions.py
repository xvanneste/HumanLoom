"""Audit B09, B10, B11 : transactions du groom.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_groom_transactions.py

B09 (preuve `groom-transaction.py`) : un préréglage multizone (Long = cheveux + sourcils manquants) dont la 2e zone échoue supprimait la coiffure existante ET la nouvelle. Critères : avec une panne injectée à
CHAQUE rang du lot, la scène retrouve exactement son état initial (même objet cheveux, même sculpture, mêmes données de guides, aucun objet ni bloc de données en plus, aucune zone « en attente ») ;
sans panne le préréglage remplace et ajoute normalement.
B10 (preuve `groom-sculpte.py`) : une zone d'une ancienne bêta (sans `hl_guides_hash`) sculptée à la main était remplacée par le minuteur après un simple réglage de longueur, sans trace. Critères : zone sculptée
sans empreinte ou avec empreinte différente = jamais reconstruite automatiquement (même objet, sculpture intacte, `hl_needs_rebuild`) ; la reconstruction EXPLICITE garde une copie récupérable des guides
(bloc de données de sauvegarde, utilisateur factice, avec la sculpture) ; une zone non sculptée n'en laisse pas.
B11 : le rappel enregistré auprès du minuteur Blender retourne None (ou un nombre), jamais une liste."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension  # noqa: E402
from extension import groom  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def inventory():
    return (sorted(o.name for o in bpy.data.objects), sorted(h.name for h in bpy.data.hair_curves), sorted(g.name for g in bpy.data.node_groups), sorted(m.name for m in bpy.data.materials))


def body_state(body):
    return (
        tuple(group.name for group in body.vertex_groups),
        body.vertex_groups.active_index,
        tuple((modifier.name, modifier.node_group if modifier.type == "NODES" else None) for modifier in body.modifiers),
    )


def reject_at_interpolation(operator, rank=1, **kwargs):
    original = groom.add_interpolation
    calls = 0

    def failing(hair, region):
        nonlocal calls
        calls += 1
        if calls == rank:
            raise ValueError(f"interpolation interrompue au rang {rank}")
        return original(hair, region)

    with patch.object(groom, "add_interpolation", side_effect=failing):
        try:
            result = operator(**kwargs)
        except RuntimeError as error:
            check(f"interpolation interrompue au rang {rank}" in str(error), "Erreur d'interpolation signalée")
            result = {"CANCELLED"}
    check(calls == rank and result == {"CANCELLED"}, f"Échec au rang {rank}, opération annulée")


def first_point(hair):
    return tuple(round(c, 6) for c in hair.data.curves[0].points[-1].position)


def sculpt(hair, dx=0.031):
    hair.data.curves[0].points[-1].position.x += dx
    hair["temoin_artiste"] = True


bpy.ops.humanloom.create()
body = bpy.context.object
painted = body.vertex_groups.new(name="masque utilisateur")
painted.add([0], 0.4, "REPLACE")
body.vertex_groups.active_index = painted.index
original_body, original_inventory = body_state(body), inventory()

reject_at_interpolation(bpy.ops.humanloom.groom_build)
check(body_state(body) == original_body and inventory() == original_inventory,
      "Premier groom : le corps et les blocs de données retrouvent leur état initial")
check(abs(painted.weight(0) - 0.4) < 1e-6, "Premier groom : le masque utilisateur est intact")

reject_at_interpolation(bpy.ops.humanloom.groom_preset, rank=2, preset="SHORT")
check(body_state(body) == original_body and inventory() == original_inventory,
      "Préréglage multizone : le corps et les blocs de données retrouvent leur état initial")

with TemporaryDirectory() as directory:
    filepath = Path(directory) / "groom.json"
    regions = {region: groom.defaults(region) for region in ("SCALP", "BROWS")}
    filepath.write_text(json.dumps({"format": groom.FORMAT, "version": groom.SCHEMA, "layers": regions}), encoding="utf-8")
    reject_at_interpolation(bpy.ops.humanloom.groom_import, rank=2, filepath=str(filepath))
    check(body_state(body) == original_body and inventory() == original_inventory,
          "Import multizone : le corps et les blocs de données retrouvent leur état initial")
    check(bpy.ops.humanloom.groom_import(filepath=str(filepath)) == {"FINISHED"}
          and all(groom.find(body, region) for region in regions), "Import multizone : la relance réussit")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.humanloom.create()
body = bpy.context.object
config = groom.defaults("SCALP")
config.update(guides=24, length=0.055)
hair = groom.build(body, "SCALP", config)
sculpt(hair)
uid, tip, data_name = hair.session_uid, first_point(hair), hair.data.name
before = inventory()
before_body = body_state(body)

reject_at_interpolation(bpy.ops.humanloom.groom_build)
check(body_state(body) == before_body and inventory() == before and first_point(hair) == tip,
      "Reconstruction : le corps et les guides sculptés sont intacts")

# ---------------------------------------------------------------- B09
original = groom.build
for rank in (1, 2):
    calls = [0]

    def failing(body_, region, cfg, *args, _rank=rank, **kwargs):
        calls[0] += 1
        if calls[0] == _rank:
            raise OSError(f"panne injectée au rang {_rank} ({region})")
        return original(body_, region, cfg, *args, **kwargs)

    groom.build = failing
    try:
        result = bpy.ops.humanloom.groom_preset(preset="LONG", replace=True)
    except RuntimeError:
        result = {"CANCELLED"}
    finally:
        groom.build = original
    current = groom.find(body, "SCALP")
    check("CANCELLED" in result, f"B09 rang {rank} : le préréglage est refusé ({result})")
    check(current is not None and current.session_uid == uid and current.get("temoin_artiste") and first_point(current) == tip, f"B09 rang {rank} : la coiffure d'origine et sa sculpture sont intactes")
    check(inventory() == before, f"B09 rang {rank} : aucun objet ni bloc de données en plus ou en moins")
    check(not [o for o in body.children if o.get("hl_staged")], f"B09 rang {rank} : aucune zone « en attente » ne reste")

result = bpy.ops.humanloom.groom_preset(preset="LONG", replace=True)
new = groom.find(body, "SCALP")
check("FINISHED" in result and new is not None and new.session_uid != uid and abs(new.hl_groom.length - 0.30) < 1e-6, "B09 sans panne : la coiffure Long remplace l'ancienne")
check(groom.find(body, "BROWS") is not None and not [o for o in body.children if o.get("hl_staged")], "B09 sans panne : les sourcils sont ajoutés, rien n'est resté en attente")
check(new.get("hl_backup") is not None and bpy.data.hair_curves.get(new["hl_backup"]) is not None, f"B10 : le remplacement d'une zone sculptée garde une sauvegarde récupérable ({new.get('hl_backup')})")
backup = bpy.data.hair_curves.get(new.get("hl_backup", ""))
check(backup is not None and backup.use_fake_user and tuple(round(c, 6) for c in backup.curves[0].points[-1].position) == tip, "B10 : la sauvegarde porte la sculpture de l'artiste et un utilisateur factice")

# ---------------------------------------------------------------- B10
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.humanloom.create()
body = bpy.context.object
hair = groom.build(body, "SCALP", config)
sculpt(hair)
del hair["hl_guides_hash"]  # zone d'une ancienne bêta : pas d'empreinte
uid, tip = hair.session_uid, first_point(hair)
hair.hl_groom.length = 0.30
groom.process_pending()
current = groom.find(body, "SCALP")
check(current is not None and current.session_uid == uid and current.get("temoin_artiste") and first_point(current) == tip, "B10 : sans empreinte, le réglage de longueur ne remplace pas la zone sculptée")
check(bool(current.get("hl_needs_rebuild")), "B10 : la zone est marquée « à reconstruire » (reconstruction explicite demandée)")
count = len(bpy.data.hair_curves)
bpy.ops.humanloom.groom_build()
rebuilt = groom.find(body, "SCALP")
check(rebuilt.session_uid != uid and abs(rebuilt.hl_groom.length - 0.30) < 1e-6, "B10 : la reconstruction explicite applique la longueur")
saved = bpy.data.hair_curves.get(rebuilt.get("hl_backup", ""))
check(saved is not None and saved.use_fake_user and len(bpy.data.hair_curves) == count + 1 and tuple(round(c, 6) for c in saved.curves[0].points[-1].position) == tip,
      "B10 : la reconstruction explicite garde une copie récupérable de la sculpture")
# zone intacte : pas de sauvegarde superflue
clean = groom.build(body, "BROWS", groom.defaults("BROWS"))
before_hairs = len(bpy.data.hair_curves)
clean.hl_groom.length = 0.012
groom.process_pending()
check(len(bpy.data.hair_curves) == before_hairs and not groom.find(body, "BROWS").get("hl_backup"), "B10 : une zone non sculptée est reconstruite sans laisser de sauvegarde")

# ---------------------------------------------------------------- B11
hair = groom.find(body, "SCALP")
hair.hl_groom.frizz = 0.4
registered = [fn for fn in (getattr(groom, "_timer", None), groom.process_pending) if fn is not None and bpy.app.timers.is_registered(fn)]
check(len(registered) == 1, f"B11 : un seul rappel est enregistré auprès du minuteur ({[f.__name__ for f in registered]})")
if registered:
    value = registered[0]()
    check(value is None or isinstance(value, float), f"B11 : le rappel du minuteur retourne None ou un nombre (retour : {type(value).__name__})")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
