"""Audit B13 : favoris et corrections de catégorie de deux sessions ne s'écrasent pas.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_user_data_merge.py

Preuve `favoris.json` : deux instances `UserData` lisent le même `user.json` ; la première ajoute un favori, la seconde corrige une catégorie ; à la relecture la catégorie est là et les favoris sont
vides (la seconde réécrit son état périmé). Critères :
  1. favori ajouté par A puis catégorie corrigée par B (instance chargée AVANT) : le fichier contient les deux, dans les deux ordres ;
  2. deux sessions qui ajoutent chacune des favoris en alternance (fils d'exécution concurrents) : aucun favori perdu ;
  3. retirer un favori dans une session ne ressuscite pas, ni ne supprime, les changements de l'autre ;
  4. un verrou abandonné (plantage) n'empêche pas d'écrire ; un verrou tenu trop longtemps lève une erreur explicite au lieu de bloquer ou d'écraser ;
  5. un fichier illisible est toujours mis de côté (.bad) sans perte silencieuse."""
import json
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bpy  # noqa: E402,F401
import extension  # noqa: E402
from extension.animation import index  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def stored(directory):
    return json.loads((Path(directory) / "user.json").read_text(encoding="utf-8"))


with tempfile.TemporaryDirectory() as base:
    # 1. la preuve de l'auditeur, dans les deux ordres
    one = Path(base) / "un"
    first, second = index.UserData(one), index.UserData(one)
    first.toggle_favorite("a1")
    second.set_category("a2", "Marche")
    data = stored(one)
    check(data["favorites"] == ["a1"] and data["categories"] == {"a2": "Marche"}, f"1. favori puis catégorie : les deux sont conservés ({data['favorites']}, {data['categories']})")
    two = Path(base) / "deux"
    first, second = index.UserData(two), index.UserData(two)
    second.set_category("b2", "Course")
    first.toggle_favorite("b1")
    data = stored(two)
    check(data["favorites"] == ["b1"] and data["categories"] == {"b2": "Course"}, f"1. catégorie puis favori : les deux sont conservés ({data['favorites']}, {data['categories']})")

    # 2. deux sessions concurrentes
    three = Path(base) / "trois"
    sessions = [index.UserData(three), index.UserData(three)]
    errors = []

    def work(session, prefix):
        try:
            for number in range(25):
                session.toggle_favorite(f"{prefix}{number}")
        except Exception as error:  # noqa: BLE001
            errors.append(error)

    threads = [threading.Thread(target=work, args=(session, prefix)) for session, prefix in zip(sessions, "xy")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    data = stored(three)
    check(not errors and len(data["favorites"]) == 50, f"2. deux sessions concurrentes : {len(data['favorites'])}/50 favoris conservés, erreurs : {errors[:1]}")

    # 3. retrait
    four = Path(base) / "quatre"
    first, second = index.UserData(four), index.UserData(four)
    first.toggle_favorite("c1")
    second.toggle_favorite("c2")
    first.toggle_favorite("c1")  # retrait par A
    data = stored(four)
    check(data["favorites"] == ["c2"], f"3. le retrait par A garde le favori de B et ne ressuscite rien ({data['favorites']})")

    # 4. verrou abandonné / verrou tenu
    five = Path(base) / "cinq"
    session = index.UserData(five)
    five.mkdir(exist_ok=True)
    lock = five / "user.json.lock"
    lock.write_text("plantage", encoding="utf-8")
    old = time.time() - 3600
    import os
    os.utime(lock, (old, old))
    session.toggle_favorite("d1")
    check(stored(five)["favorites"] == ["d1"] and not lock.exists(), "4. un verrou abandonné depuis longtemps est ignoré et retiré")
    lock.write_text("tenu", encoding="utf-8")
    saved = getattr(index, "LOCK_TIMEOUT", None)
    index.LOCK_TIMEOUT = 0.3
    try:
        session.toggle_favorite("d2")
        check(False, "4. un verrou tenu par une autre session lève une erreur explicite")
    except OSError as error:
        check("verrou" in str(error).lower() or "lock" in str(error).lower(), f"4. un verrou tenu par une autre session lève une erreur explicite ({error})")
    finally:
        if saved is not None:
            index.LOCK_TIMEOUT = saved
        lock.unlink()
    check(stored(five)["favorites"] == ["d1"], "4. le fichier n'a pas été écrasé pendant que le verrou était tenu")

    # 5. fichier illisible
    six = Path(base) / "six"
    six.mkdir()
    (six / "user.json").write_text("{pas du json", encoding="utf-8")
    session = index.UserData(six)
    check(session.recovered and (six / "user.bad").exists(), "5. un fichier illisible est mis de côté (.bad)")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
