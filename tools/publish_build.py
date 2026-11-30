"""Publication d'un candidat : le zip ET son empreinte SHA-256 ensemble, sans jamais écraser un autre contenu (audit B06).

  python tools/publish_build.py <zip construit> <dossier de publication>

Constat de l'audit : la procédure désignait un ancien zip de même nom et de même version que le candidat courant (deux contenus différents sous `human_modeling-1.0.0-beta.zip`). Règles :
  - le numéro de version du manifeste (`extension/blender_manifest.toml`) change à CHAQUE nouveau candidat ; le nom du zip la contient ;
  - le zip est copié dans le dossier de publication avec `<nom>.sha256` (format `sha256sum` : « <empreinte> *<nom> ») ; les deux sont écrits ensemble ou pas du tout ;
  - si un zip du même nom existe déjà avec un AUTRE contenu, la publication est refusée (`BuildExists`) : il faut incrémenter la version ; un contenu identique est accepté (publication idempotente) ;
  - le nom du zip doit correspondre à la version du manifeste (`BuildMismatch` sinon), pour qu'un zip ne puisse pas être publié sous la version d'un autre candidat."""
import hashlib
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BuildExists(Exception):
    pass


class BuildMismatch(Exception):
    pass


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def manifest_version(root=ROOT):
    text = (Path(root) / "extension" / "blender_manifest.toml").read_text(encoding="utf-8")
    return re.search(r'^version\s*=\s*"([^"]+)"', text, re.M).group(1)


def publish(package, destination, root=ROOT, check_version=True):
    """Copie `package` dans `destination` avec son fichier .sha256. Retourne (chemin du zip, empreinte)."""
    package, destination = Path(package), Path(destination)
    if check_version:
        expected = f"human_modeling-{manifest_version(root)}.zip"
        if package.name != expected:
            raise BuildMismatch(f"{package.name} ne correspond pas à la version du manifeste ({expected}) : reconstruisez le candidat après avoir incrémenté la version")
    digest = sha256(package)
    destination.mkdir(parents=True, exist_ok=True)
    target, checksum = destination / package.name, destination / (package.name + ".sha256")
    if target.exists() and sha256(target) != digest:
        raise BuildExists(f"{target} existe déjà avec un autre contenu : incrémentez la version du manifeste pour publier un nouveau candidat")
    if not target.exists():
        temporary = destination / (package.name + ".partiel")
        shutil.copyfile(package, temporary)
        temporary.replace(target)
    checksum.write_text(f"{digest} *{package.name}\n", encoding="utf-8")
    return target, digest


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    try:
        target, digest = publish(argv[1], argv[2])
    except (BuildExists, BuildMismatch) as error:
        print("PUBLICATION REFUSEE :", error)
        return 1
    print(f"PUBLIE {target}\nSHA-256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
