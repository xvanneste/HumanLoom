"""Audit B14 : l'XPBD expérimental est hors du périmètre accessible par défaut, et le banc ne le compte jamais comme réussi.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_experimental_scope.py

Critères : 1. la préférence « Fonctions expérimentales » existe et vaut faux par défaut ; 2. le choix de physique est caché par défaut, visible si la préférence est cochée, et une zone qui utilise DÉJÀ XPBD
garde sa valeur avec un avertissement ; 3. le lanceur classe validate_groom_collision29 EXPÉRIMENTAL (hors requis, jamais OK) et ce test impose une pénétration < 1 mm ; 4. la documentation le dit."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import bpy  # noqa: E402,F401
import extension  # noqa: E402
from extension import groom  # noqa: E402
from extension.animation import ui  # noqa: E402
import run_tests  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


prop = ui.HumanLoomAnimationPreferences.__annotations__.get("experimental")
check(prop is not None and prop.keywords.get("default") is False, "1. préférence « Fonctions expérimentales » : fausse par défaut")
check(groom.experimental_enabled() is False, "1. sans préférences chargées, les fonctions expérimentales sont désactivées")
check(groom.physics_ui_state("ANIMATION", False) == "hidden" and groom.physics_ui_state("XPBD", True) == "selector" and groom.physics_ui_state("ANIMATION", True) == "selector", "2. choix de physique caché par défaut, visible si la préférence est cochée")
check(groom.physics_ui_state("XPBD", False) == "selector_warning", "2. une zone déjà en XPBD garde sa valeur et affiche l'avertissement rouge")
check("validate_groom_collision29" in run_tests.EXPERIMENTAL and "validate_groom_collision29" not in run_tests.SKIP, "3. le lanceur classe validate_groom_collision29 EXPÉRIMENTAL (plus « requis ignoré »)")
source = (ROOT / "tools" / "run_tests.py").read_text(encoding="utf-8")
check('statut="EXPÉRIMENTAL"' in source and "Expérimentaux non qualifiés (hors total)" in source and "required_results = [row for row in summary if row[\"requis\"]]" in source, "3. le verdict affiche séparément les requis OK et les expérimentaux non qualifiés")
check("max_depth_mm']<1.0" in (ROOT / "tools" / "validate_groom_collision29.py").read_text(encoding="utf-8"), "3. le test de collision impose une pénétration < 1 mm")
docs = ROOT / "docs" / "groom.md"
if docs.is_file():
    text = docs.read_text(encoding="utf-8")
    check("Fonctions expérimentales" in text and "non qualifi" in text.lower(), "4. docs/groom.md décrit la restriction")
print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
