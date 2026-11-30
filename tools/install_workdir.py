"""Préparation sûre du dossier de travail de `validate_install.py` (audit B08).

Ancienne version : `shutil.rmtree(sys.argv[1])` sans contrôle, donc tout dossier existant passé par erreur (le dépôt, un dossier personnel, un lecteur) était effacé. Règles :
  - le dossier n'existe pas, ou est VIDE, ou porte le marqueur `MARKER` posé par une exécution précédente de ce même outil : sinon l'exécution est REFUSÉE (`WorkdirRefused`), rien n'est touché ;
  - ne sont jamais acceptés : la racine d'un lecteur, le dossier personnel, le dépôt et ses parents, le dossier de travail courant et ses parents ;
  - le nettoyage ne retire que ce que l'outil crée lui-même (`OWNED`), jamais le dossier entier ni d'autres fichiers qui s'y trouveraient."""
import shutil
from pathlib import Path

MARKER = ".humanloom-validate-install"
OWNED = ("build", "res", "probe.py")
REPOSITORY = Path(__file__).resolve().parents[1]


class WorkdirRefused(Exception):
    pass


def _forbidden(path):
    protected = [Path.home().resolve(), Path.cwd().resolve(), REPOSITORY]
    if path == Path(path.anchor):
        return "racine d'un lecteur"
    for item in protected:
        if path == item or path in item.parents:
            return f"dossier protégé ou parent d'un dossier protégé ({item})"
    return None


def prepare(argument):
    """Valide le dossier, retire les restes d'une exécution précédente de CET outil, crée `build/` et `res/`, pose le marqueur. Retourne le chemin résolu."""
    work = Path(argument).resolve()
    reason = _forbidden(work)
    if reason:
        raise WorkdirRefused(f"dossier refusé : {work} ({reason})")
    if work.exists():
        if not work.is_dir():
            raise WorkdirRefused(f"dossier refusé : {work} n'est pas un dossier")
        content = [child for child in work.iterdir()]
        if content and not (work / MARKER).exists():
            raise WorkdirRefused(f"dossier refusé : {work} existe, n'est pas vide et n'a pas été créé par validate_install (marqueur {MARKER} absent) ; indiquez un dossier neuf")
        for name in OWNED:
            target = work / name
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists():
                target.unlink()
    work.mkdir(parents=True, exist_ok=True)
    (work / "build").mkdir()
    (work / "res").mkdir()
    (work / MARKER).write_text("dossier de travail de tools/validate_install.py : seuls build/, res/ et probe.py sont nettoyés\n", encoding="utf-8")
    return work
