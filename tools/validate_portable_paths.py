"""Audit B17 : aucun test ne dépend d'un chemin absolu de la machine de développement.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_portable_paths.py

Constat : `validate_abs_definition.py` et `validate_breast_controls.py` forçaient `G:/hl_work/tmp` et échouaient sur tout poste sans ce lecteur, avant de vérifier la sauvegarde et la migration. Critère :
aucun script `validate_*.py` / `check_*.py` ne contient de littéral de chemin commençant par une lettre de lecteur (sauf l'emplacement par défaut de Blender, toujours remplaçable par la variable
d'environnement BLENDER) ; les dossiers de travail viennent du dossier temporaire du processus (`tempfile`) ou d'un argument."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRIVE = re.compile(r"""["'](?:[rbf]*)?[A-Za-z]:[/\\]""")
ALLOWED = ("Program Files/Blender Foundation",)  # emplacement par défaut de Blender (BLENDER l'écrase)
failures = []
scanned = 0
for path in sorted((ROOT / "tools").glob("*.py")):
    if not re.fullmatch(r"(?:validate|check)_\w+", path.stem) or path.name == Path(__file__).name:
        continue
    scanned += 1
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if line.lstrip().startswith("#") or not DRIVE.search(line) or any(item in line for item in ALLOWED):
            continue
        failures.append(f"{path.name}:{number} : {line.strip()[:110]}")
for text in failures:
    print("ECHEC chemin absolu de machine :", text)
print("OK   " if not failures else "ECHEC", f"{scanned} scripts de test parcourus, {len(failures)} chemin(s) absolu(s) de machine")
print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
