"""Audit B08 : `tools/validate_install.py` n'efface jamais un dossier qui n'est pas le sien.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_install_safety.py

Ancienne version : `shutil.rmtree(sys.argv[1])` immédiat. Le test lance le VRAI script sur un dossier TEMPORAIRE existant contenant un fichier témoin, avec un Blender volontairement introuvable (l'exécution
s'arrête juste après la préparation du dossier, sans construire ni installer quoi que ce soit). Critères :
  1. dossier existant non vide et non créé par l'outil : refus (code 2, VALIDATE_INSTALL_REFUSE), le fichier témoin et le dossier sont intacts ;
  2. racine d'un lecteur, dossier personnel, dépôt, parent du dépôt, dossier courant : refusés par la fonction de garde (le script n'est JAMAIS lancé sur eux par ce test : l'ancienne version les aurait
     effacés) ;
  3. dossier inexistant ou vide : accepté (le script va jusqu'au Blender introuvable) ;
  4. dossier créé par l'outil (marqueur) : seuls build/, res/ et probe.py sont nettoyés, un fichier étranger ajouté ensuite reste."""
import io
import os
import runpy
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "validate_install.py"
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def launch(directory):
    """Exécute validate_install.py avec un Blender introuvable ; retourne (code de sortie, sortie). Ne JAMAIS l'appeler sur un dossier qui n'est pas temporaire."""
    os.environ["BLENDER"] = str(ROOT / "n-existe-pas" / "blender.exe")
    saved = sys.argv
    sys.argv = [str(SCRIPT), str(directory)]
    buffer = io.StringIO()
    code = None
    try:
        with redirect_stdout(buffer):
            runpy.run_path(str(SCRIPT), run_name="__main__")
    except SystemExit as stop:
        code = stop.code
    except OSError:
        code = "BLENDER_INTROUVABLE"  # le script est allé jusqu'au lancement de Blender : le dossier a été accepté
    finally:
        sys.argv = saved
    return code, buffer.getvalue()


with tempfile.TemporaryDirectory() as base:
    existing = Path(base) / "travail-existant"
    existing.mkdir()
    witness = existing / "mon-travail.txt"
    witness.write_text("ne pas effacer", encoding="utf-8")
    code, output = launch(existing)
    check(code == 2 and "VALIDATE_INSTALL_REFUSE" in output and witness.exists() and witness.read_text(encoding="utf-8") == "ne pas effacer", f"1. dossier existant non dédié : refusé et intact (code {code})")

    # 2. dossiers protégés : fonction de garde seule, qui lève avant toute écriture
    sys.path.insert(0, str(ROOT / "tools"))
    import install_workdir  # noqa: E402
    for label, path in (("racine du lecteur", Path(base).anchor), ("dossier personnel", Path.home()), ("dépôt", ROOT), ("parent du dépôt", ROOT.parent), ("dossier courant", Path.cwd())):
        try:
            install_workdir.prepare(path)
            check(False, f"2. {label} : refusé")
        except install_workdir.WorkdirRefused:
            check(True, f"2. {label} : refusé")

    fresh = Path(base) / "neuf"
    code, _ = launch(fresh)
    check(code == "BLENDER_INTROUVABLE" and (fresh / "build").is_dir(), f"3. dossier inexistant : accepté ({code})")
    empty = Path(base) / "vide"
    empty.mkdir()
    code, _ = launch(empty)
    check(code == "BLENDER_INTROUVABLE" and (empty / "build").is_dir(), f"3. dossier vide : accepté ({code})")

    (fresh / "build" / "reste.zip").write_text("x", encoding="utf-8")
    stranger = fresh / "etranger.txt"
    stranger.write_text("a moi", encoding="utf-8")
    code, _ = launch(fresh)
    check(code == "BLENDER_INTROUVABLE" and not (fresh / "build" / "reste.zip").exists() and stranger.exists(), "4. dossier de l'outil : seuls build/, res/ et probe.py sont nettoyés, le fichier étranger reste")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
