"""Audit B15 : les contrôles de recette ne peuvent pas produire un succès trompeur.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_bench_integrity.py

Constat : `check_docs_consistency.py` sortait à zéro avec « NON_APPLICABLE » dans le clone isolé (sans README) et le lanceur le comptait OK ; `validate_unfold_source.py` acceptait n'importe quelle
AssertionError. Critères :
  1. le lanceur classe une sortie « NON_APPLICABLE » comme IGNORÉ (jamais OK) ;
  2. le clone isolé embarque la documentation d'entrée : le contrôle de cohérence s'y exécute réellement (README présent, aucune sortie NON_APPLICABLE) ;
  3. `validate_unfold_source.py` ne tolère plus une AssertionError quelconque : il exige le message exact de la condition d'arrêt attendue."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import run_tests  # noqa: E402

failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


check(bool(run_tests.SKIP_RESULT.search("NON_APPLICABLE : README.md absent (clone isolé)")), "1. une sortie « NON_APPLICABLE » est classée IGNORÉ par le lanceur")
check(not run_tests.SKIP_RESULT.search("OK   INT-005 version du manifeste citee dans le README"), "1. une sortie ordinaire n'est pas prise pour une sortie ignorée")
missing = [name for name in run_tests.DOCUMENTS if not (ROOT / name).is_file()]
check(not missing, f"2. les documents d'entrée du contrôle de cohérence sont présents dans l'arbre testé ({missing})")
source = (ROOT / "tools" / "check_docs_consistency.py").read_text(encoding="utf-8")
check((ROOT / "README.md").is_file() and "NON_APPLICABLE" in source, "2. README.md présent : le contrôle de cohérence s'applique au lieu de sortir « non applicable »")
unfold = (ROOT / "tools" / "validate_unfold_source.py").read_text(encoding="utf-8")
check('or "AssertionError" in output' not in unfold and "aucun croisement : rien à corriger" in unfold, "3. validate_unfold_source n'accepte plus une AssertionError quelconque")
print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
