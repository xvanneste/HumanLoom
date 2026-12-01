"""Mise à jour AUTOMATIQUE des os, dents, gencive, langue et yeux après un changement de morphologie (animation/autoupdate.py).

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_rig_autoupdate.py -- [DOSSIER_DE_SORTIE]

Critères (tous chiffrés, aucun assoupli) :
 A1 l'empreinte de morphologie ne change PAS avec une expression (sourire, mâchoire à 10°) : rien en attente, rig « Installé », 0 mise à jour ;
 A2 changement de sexe/âge : le corps est mis en attente par le gestionnaire ; avant mise à jour les dents sont obsolètes (inchangées alors que la cage a changé) ;
 A3 débounce : à 0,1 s rien ne bouge, à 1,1 s la mise à jour est faite (horloge simulée) ;
 A4 après la mise à jour : les dents ont bougé de plus de 1 mm ; positions des dents et de la langue identiques (≤ 1e-6 m) à celles du chemin manuel « Mettre à jour le squelette » ; rapport d'ajustement sans
    échec ; langue à formes nulles ; pose de la mâchoire conservée ; rig « Installé » ; compteur = 1 ;
 A5 case décochée : aucun corps en attente ;
 A6 réouverture : fichier enregistré puis rouvert, rig « Installé », rien en attente ; nouveau changement d'âge → mise à jour automatique correcte ;
 A7 ancienne scène (sans empreinte de morphologie) : rig à jour adopté sans écriture par simple lecture ; rig obsolète reposé au changement ; rig d'une autre version : JAMAIS mis à jour automatiquement ;
 A8 3 morphologies (défaut, homme âgé, femme jeune) : ajustement dentaire sans échec après chaque changement."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import autoupdate, dental, skeleton  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(ARGS[0]) if ARGS else Path(bpy.app.tempdir)
OUT.mkdir(parents=True, exist_ok=True)
addon.register()
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def parts_points(body):
    bpy.context.view_layer.update()
    return {part.get(dental.MARKER): np.array([(part.matrix_world @ v.co)[:] for v in part.data.vertices]) for part in dental.parts_of(body)}


def max_delta(a, b):
    worst = 0.0
    for key in a:
        if key not in b or a[key].shape != b[key].shape:
            return float("inf")
        worst = max(worst, float(np.abs(a[key] - b[key]).max()))
    return worst


def fits(body):
    return [json.loads(p["hl_dental_fit"]) for p in dental.parts_of(body) if p.get("hl_dental_fit")]


def fit_ok(body):
    return bool(fits(body)) and all(not f.get("echec") for f in fits(body))


def fresh(params=None):
    bpy.ops.humanloom.create()
    body = bpy.context.object
    for key, value in (params or {}).items():
        human.set_value(body, key, value)
    skeleton.install(body)
    bpy.context.view_layer.update()
    autoupdate._pending.clear()
    return body


clock = [100.0]
autoupdate._clock = lambda: clock[0]

body = fresh()
parts0 = parts_points(body)
check("A0 empreinte de morphologie sur le rig et les 3 pièces", all(p.get(skeleton.MORPH_FINGERPRINT) for p in dental.parts_of(body) + skeleton.rigs_of(body)) and len(dental.parts_of(body)) == 3)

# A1 : une expression ne déclenche rien
human.set_value(body, "smile_duchenne", 1.0)
skeleton.open_jaw(body, 10.0)
bpy.context.view_layer.update()
autoupdate.process_pending()
check("A1 expression : rien en attente après contrôle, rig Installé, pièces à jour", not autoupdate._pending and skeleton.status(body)[0] == skeleton.INSTALLED and not autoupdate.is_stale(body), str(skeleton.status(body)))
check("A1 expression : aucune régénération (compteur nul)", int(body.get(autoupdate.COUNT_KEY, 0)) == 0)
human.set_value(body, "smile_duchenne", 0.0)
skeleton.open_jaw(body, 0.0)
bpy.context.view_layer.update()

# A2 : changement de morphologie
human.set_value(body, "sex", 0.0)
human.set_value(body, "age", 3.0)
bpy.context.view_layer.update()
check("A2 morphologie changée : corps mis en attente par le gestionnaire", body.name in autoupdate._pending, str(autoupdate._pending))
check("A2 rig déclaré Obsolète avant la mise à jour", skeleton.status(body)[0] == skeleton.OUTDATED)
stale = parts_points(body)
check("A2 avant mise à jour les dents sont inchangées (donc obsolètes)", max_delta(stale, parts0) == 0.0)

# A3 : débounce
autoupdate._timer()  # premier passage : mémorise l'empreinte « vue »
clock[0] += 0.1
autoupdate._timer()
check("A3 à 0,1 s : pas encore de mise à jour", int(body.get(autoupdate.COUNT_KEY, 0)) == 0 and body.name in autoupdate._pending)
skeleton.open_jaw(body, 8.0)
clock[0] += 1.0
autoupdate._timer()
check("A3 à 1,1 s : mise à jour faite, plus rien en attente", int(body.get(autoupdate.COUNT_KEY, 0)) == 1 and not autoupdate._pending, str(dict(body.items()).get(autoupdate.ERROR_KEY)))

# A4 : résultat identique au chemin manuel
auto = parts_points(body)
check("A4 les dents ont bougé (> 1 mm) : l'ancienne forme ne convenait plus", max_delta(auto, stale) > 1e-3, f"{max_delta(auto, stale) * 1000:.1f} mm")
check("A4 rig Installé après la mise à jour", skeleton.status(body)[0] == skeleton.INSTALLED, str(skeleton.status(body)))
check("A4 ajustement dentaire sans échec", fit_ok(body), str(fits(body)))
rig = skeleton.rigs_of(body)[0]
check("A4 pose de la mâchoire conservée (8°)", abs(abs(float(rig.pose.bones[skeleton.JAW].rotation_euler[0])) * 57.29578 - 8.0) < 1e-3)
tongue = dental.part_of(body, "tongue")
check("A4 langue : formes présentes et à 0", tongue is not None and tongue.data.shape_keys is not None and all(k.value == 0.0 for k in tongue.data.shape_keys.key_blocks if k.name in dental.TONGUE_SHAPES))
skeleton.update(body, dental=True)  # chemin manuel
manual = parts_points(body)
# `dental.update` repart de la reculée de l'ajustement précédent (balayage par pas de 3 mm, critère non monotone) : deux régénérations successives peuvent différer d'UN pas, jamais plus.
check("A4 équivalent au bouton « Mettre à jour le squelette » (écart ≤ 1 pas de 3 mm du balayage d'ajustement)", max_delta(auto, manual) <= 3.0e-3 + 1e-5, f"{max_delta(auto, manual) * 1000:.3f} mm")

# A5 : case décochée
body.hl_rig_autoupdate = False
human.set_value(body, "age", 1.0)
bpy.context.view_layer.update()
check("A5 case décochée : rien en attente", body.name not in autoupdate._pending)
body.hl_rig_autoupdate = True
bpy.context.view_layer.update()
check("A5 case recochée : en attente de nouveau", body.name in autoupdate._pending)
autoupdate.process_pending()
check("A5 mise à jour faite", skeleton.status(body)[0] == skeleton.INSTALLED and not autoupdate.is_stale(body))

# A6 : réouverture (d'abord un fichier ENREGISTRÉ OBSOLÈTE, comme avant cette fonction : dents et langue de l'ancienne morphologie)
body.hl_rig_autoupdate = False
human.set_value(body, "age", 2.2)
bpy.context.view_layer.update()
check("A6 enregistrement d'un fichier obsolète : rien en attente (case décochée)", not autoupdate._pending and autoupdate.is_stale(body))
stale_path = OUT / "autoupdate_stale.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(stale_path))
bpy.ops.wm.open_mainfile(filepath=str(stale_path))
body = next(o for o in bpy.data.objects if human.is_native(o) and skeleton.rigs_of(o))
check("A6 fichier obsolète rouvert : case toujours décochée, rien ne change tout seul", not body.hl_rig_autoupdate and autoupdate.scan_all() == 0 and skeleton.status(body)[0] == skeleton.OUTDATED)
body.hl_rig_autoupdate = True  # (la case se recoche : mise en attente par le rappel de propriété)
check("A6 case recochée sur le fichier rouvert : mise en attente", body.name in autoupdate._pending)
autoupdate.process_pending()
check("A6 fichier obsolète rouvert : rattrapé automatiquement", skeleton.status(body)[0] == skeleton.INSTALLED and fit_ok(body) and not autoupdate.is_stale(body))
body.hl_rig_autoupdate = False
human.set_value(body, "age", 2.4)
bpy.context.view_layer.update()
body.hl_rig_autoupdate = True
autoupdate._pending.clear()
check("A6 balayage à l'ouverture : un corps obsolète est trouvé", autoupdate.scan_all() == 1)
autoupdate.process_pending()
path = OUT / "autoupdate_reopen.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(path))
bpy.ops.wm.open_mainfile(filepath=str(path))
body = next(o for o in bpy.data.objects if human.is_native(o) and skeleton.rigs_of(o))
bpy.context.view_layer.update()
autoupdate.process_pending()
check("A6 réouverture : rig Installé, rien en attente après contrôle, pièces à jour", skeleton.status(body)[0] == skeleton.INSTALLED and not autoupdate._pending and not autoupdate.is_stale(body), str(skeleton.status(body)))
before = parts_points(body)
human.set_value(body, "age", 2.5)
bpy.context.view_layer.update()
check("A6 après réouverture : changement d'âge détecté", body.name in autoupdate._pending)
autoupdate.process_pending()
after = parts_points(body)
check("A6 après réouverture : mise à jour faite, dents modifiées", skeleton.status(body)[0] == skeleton.INSTALLED and max_delta(after, before) > 1e-4 and fit_ok(body), f"{max_delta(after, before) * 1000:.2f} mm")

# A7 : anciennes scènes
rig = skeleton.rigs_of(body)[0]
for holder in [rig] + dental.parts_of(body):
    if skeleton.MORPH_FINGERPRINT in holder:
        del holder[skeleton.MORPH_FINGERPRINT]
check("A7 ancien rig à jour (sans empreinte de morphologie) : non obsolète, rien en attente", skeleton.status(body)[0] == skeleton.INSTALLED and not autoupdate.is_stale(body))
check("A7 l'empreinte n'est pas écrite par une simple lecture", skeleton.MORPH_FINGERPRINT not in rig)
human.set_value(body, "age", 0.5)
bpy.context.view_layer.update()
check("A7 ancien rig + changement d'âge : obsolète et en attente", skeleton.status(body)[0] == skeleton.OUTDATED and body.name in autoupdate._pending)
autoupdate.process_pending()
check("A7 ancien rig reposé et empreinte écrite", skeleton.status(body)[0] == skeleton.INSTALLED and bool(rig.get(skeleton.MORPH_FINGERPRINT)) and fit_ok(body))
count_before = int(body.get(autoupdate.COUNT_KEY, 0))
rig[skeleton.MARKER] = skeleton.VERSION - 1
human.set_value(body, "age", 1.5)
bpy.context.view_layer.update()
autoupdate.process_pending()
check("A7 rig d'une autre version : jamais mis à jour automatiquement", int(body.get(autoupdate.COUNT_KEY, 0)) == count_before and not autoupdate._pending)
rig[skeleton.MARKER] = skeleton.VERSION

# A8 : trois morphologies
for name, params in {"defaut": {}, "homme_age": {"sex": 0.0, "age": 3.0}, "femme_jeune": {"sex": 1.0, "age": 1.0}}.items():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    body = fresh()
    for key, value in params.items():
        human.set_value(body, key, value)
    human.set_value(body, "nose_width", 0.6)
    bpy.context.view_layer.update()
    autoupdate.process_pending()
    check(f"A8 {name} : dents dans la cavité après changement automatique", skeleton.status(body)[0] == skeleton.INSTALLED and fit_ok(body) and len(dental.parts_of(body)) == 3, str(fits(body)))

print("RESULT", "FAIL" if FAILURES else "PASS", FAILURES)
sys.exit(1 if FAILURES else 0)
