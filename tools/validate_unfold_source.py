"""Le constructeur de dépliage calcule sur son ENTRÉE (audit SCI-009) : empreinte de l'entrée tracée dans le rapport, entrée préservée octet pour octet, entrée = sortie refusée.

  python tools/validate_unfold_source.py     (Python ; lance Blender en sous-processus)
Contrôle négatif : l'ancien constructeur n'écrivait aucune empreinte d'entrée dans son rapport."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLENDER = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
FAILURES = []


def check(label, condition, detail=""):
    print(("OK   " if condition else "ECHEC"), label, detail, flush=True)
    if not condition:
        FAILURES.append(label)


def run(*args):
    return subprocess.run([BLENDER, "--background", "--factory-startup", "--offline-mode", "--python", str(ROOT / "tools" / "build_human_unfold.py"), "--", *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3000)


directory = Path(tempfile.mkdtemp(prefix="hl_unfold_"))
source = directory / "candidat.blend"
shutil.copy(ROOT / "extension" / "data" / "human_nodes.blend", source)
digest = hashlib.sha256(source.read_bytes()).hexdigest()
same = run(source, source)
check("SCI-009 entree = sortie : refus avec le message attendu", same.returncode != 0 and "SOURCE et SORTIE doivent être deux fichiers distincts" in (same.stdout + same.stderr) and hashlib.sha256(source.read_bytes()).hexdigest() == digest)
report_path = directory / "rapport.json"
result = run(source, directory / "sortie.blend", "--report", report_path)
output = result.stdout + result.stderr
check("SCI-009 calcul lance sur l'entree (empreinte et chemin tracés)", f"CALCUL_SUR {digest} {source}" in output.replace("\\", "/").replace(str(source).replace("\\", "/"), str(source)) or f"CALCUL_SUR {digest}" in output, output[-200:])
if report_path.exists():
    report = json.loads(report_path.read_text(encoding="utf-8"))
    check("SCI-009 rapport : empreinte de l'entree", report.get("source_sha256") == digest and report.get("calcule_sur_source") is True)
else:
    # CONDITION D'ARRÊT ATTENDUE (audit B15) : l'asset livré est DÉJÀ corrigé ; le constructeur doit s'arrêter sur son contrôle « aucun croisement : rien à corriger » (AssertionError de ce message exact),
    # sans écrire de sortie. Tout autre échec (autre assertion, autre exception) est une ÉCHEC. La validation numérique du rapport (empreinte d'entrée, 0 croisement) exige l'asset BRUT d'avant correction, absent du
    # dépôt : elle n'est PAS exécutée ici (limite connue, voir docs/construction-des-assets.md), ce que cette ligne rappelle au lieu de la déclarer réussie.
    check("SCI-009 asset deja corrige : message exact et pas de sortie ecrite", "AssertionError: aucun croisement : rien à corriger" in output and not (directory / "sortie.blend").exists(), output[-200:])
    print("NOTE   rapport d'empreinte non verifie numeriquement : asset brut absent (voir docs/construction-des-assets.md)", flush=True)
check("SCI-009 entree preservee octet pour octet", hashlib.sha256(source.read_bytes()).hexdigest() == digest)
print("RESULTAT", "ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK")
sys.exit(1 if FAILURES else 0)
