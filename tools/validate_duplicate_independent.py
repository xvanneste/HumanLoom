"""Audit B07 et B06 : duplication d'un personnage animé et identité du candidat distribué.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_duplicate_independent.py

B07 (sonde `sondes-memoire.py`) : la procédure demandait Maj+D ; Maj+D du corps seul laisse le modificateur Armature de la copie sur le squelette de l'ORIGINAL. Critères :
  1. « Dupliquer le personnage » (`humanloom.duplicate`) donne un squelette distinct : tourner un os de la copie déforme la copie et laisse l'original (pose et maillage évalué) inchangé, et inversement ;
  2. une copie Maj+D du corps seul est reconnue : `human.shared_rig_owner` désigne l'original (le panneau Humain l'affiche), alors que la copie « Dupliquer le personnage » n'a aucun propriétaire étranger ;
  3. la procédure et le guide ne demandent plus Maj+D comme moyen de dupliquer un personnage et nomment le bouton.
B06 : la procédure n'indique plus de chemin ni d'empreinte figés ; elle renvoie au zip de la version du manifeste publié avec son .sha256 ; `tools/publish_build.py` écrit le zip et l'empreinte ensemble,
refuse d'écraser un autre contenu sous le même nom et un nom qui ne correspond pas à la version."""
import re
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import extension  # noqa: E402
from extension import human  # noqa: E402
from extension.animation import skeleton  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def evaluated(body):
    bpy.context.view_layer.update()
    mesh = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    points = np.array([v.co[:] for v in mesh.vertices])
    body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    return points


def bend(rig, bone="upper_arm.L"):
    pose = rig.pose.bones.get(bone) or next(b for b in rig.pose.bones if "arm" in b.name.lower() or "thigh" in b.name.lower())
    pose.rotation_mode = "XYZ"
    pose.rotation_euler = (0.9, 0.0, 0.0)
    return pose


bpy.ops.humanloom.create()
original = bpy.context.object
skeleton.install(original, correctives=False)
rig_original = skeleton.rigs_of(original)[0]

# 1. Dupliquer le personnage
copy = human.duplicate_human(bpy.context, original, select=True)
rigs = skeleton.rigs_of(copy)
check(len(rigs) == 1 and rigs[0] != rig_original, "1. « Dupliquer le personnage » : la copie porte son propre squelette")
check(human.shared_rig_owner(copy) is None and human.shared_rig_owner(original) is None, "2. la copie « Dupliquer le personnage » n'a pas de squelette étranger")
before_original, before_copy = evaluated(original), evaluated(copy)
bend(rigs[0])
bpy.context.view_layer.update()
after_original, after_copy = evaluated(original), evaluated(copy)
check(np.abs(after_copy - before_copy).max() > 0.01, "1. tourner un os de la copie déforme la copie")
check(np.abs(after_original - before_original).max() < 1e-6, "1. ... et laisse l'original (maillage évalué) inchangé")
check(all(abs(b.rotation_euler[0]) < 1e-9 for b in rig_original.pose.bones), "1. ... et la pose de l'original est inchangée")
for b in rigs[0].pose.bones:
    b.rotation_euler = (0, 0, 0)
bend(rig_original)
bpy.context.view_layer.update()
check(np.abs(evaluated(copy) - before_copy).max() < 1e-6, "1. inversement, poser l'original ne déforme pas la copie")

# 2. Maj+D du corps seul
for obj in bpy.data.objects:
    obj.select_set(False)
original.select_set(True)
bpy.context.view_layer.objects.active = original
bpy.ops.object.duplicate()
shifted = bpy.context.object
owner = human.shared_rig_owner(shifted)
check(owner == original, f"2. une copie Maj+D du corps seul est reconnue : squelette de « {owner.name if owner else None} »")

# 3. documents
procedure = (ROOT / "PROCEDURE_TEST_BETA.md").read_text(encoding="utf-8") if (ROOT / "PROCEDURE_TEST_BETA.md").is_file() else None
guide = (ROOT / "docs" / "guide-utilisateur.md").read_text(encoding="utf-8") if (ROOT / "docs" / "guide-utilisateur.md").is_file() else None
if procedure is None:
    print("INFO documents absents du clone isolé : contrôles 3 et B06 de la procédure non applicables ici (ils s'exécutent depuis le dépôt)")
else:
    instruction = [line for line in procedure.splitlines() if re.search(r"Maj\s*\+\s*D", line) and not re.search(r"N'utilisez pas|n'utilisez pas|ne copie", line)]
    check(not instruction, f"3. la procédure ne demande plus Maj+D ({len(instruction)} ligne(s) restante(s))")
    check("Dupliquer le personnage" in procedure, "3. la procédure nomme le bouton « Dupliquer le personnage »")
    check(guide is not None and "Dupliquer le personnage" in guide and not [l for l in guide.splitlines() if re.search(r"Maj\s*\+\s*D", l) and "n'utilisez pas" not in l.lower()], "3. le guide nomme le bouton et ne demande pas Maj+D")
    version = re.search(r'^version\s*=\s*"([^"]+)"', (ROOT / "extension" / "blender_manifest.toml").read_text(encoding="utf-8"), re.M).group(1)
    check(f"human_modeling-{version}.zip" in procedure and f"human_modeling-{version}.zip.sha256" in procedure, f"B06 : la procédure désigne le zip de la version du manifeste ({version}) et son fichier .sha256")
    check("install_final" not in procedure and not re.search(r"\b[0-9a-f]{64}\b", procedure) and "hl_work" not in procedure.split("## Phase 1")[0], "B06 : la procédure ne fige ni ancien dossier de build ni empreinte")

# B06 : outil de publication
import publish_build  # noqa: E402

with tempfile.TemporaryDirectory() as base:
    base = Path(base)
    version = publish_build.manifest_version()
    package = base / "src" / f"human_modeling-{version}.zip"
    package.parent.mkdir()
    package.write_bytes(b"contenu A")
    out = base / "publie"
    target, digest = publish_build.publish(package, out)
    check(target.is_file() and (out / (package.name + ".sha256")).read_text(encoding="utf-8").startswith(digest) and digest == publish_build.sha256(target), "B06 : le zip et son .sha256 sont publiés ensemble, empreinte exacte")
    publish_build.publish(package, out)
    check(True, "B06 : republier le même contenu est accepté (idempotent)")
    package.write_bytes(b"contenu B")
    try:
        publish_build.publish(package, out)
        check(False, "B06 : un autre contenu sous le même nom est refusé")
    except publish_build.BuildExists:
        check(True, "B06 : un autre contenu sous le même nom est refusé")
    check(publish_build.sha256(out / package.name) == digest, "B06 : le zip publié n'a pas été écrasé")
    wrong = base / "src" / "human_modeling-0.0.1.zip"
    wrong.write_bytes(b"x")
    try:
        publish_build.publish(wrong, out)
        check(False, "B06 : un zip dont le nom ne correspond pas à la version du manifeste est refusé")
    except publish_build.BuildMismatch:
        check(True, "B06 : un zip dont le nom ne correspond pas à la version du manifeste est refusé")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
