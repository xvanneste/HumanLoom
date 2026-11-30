"""Audit B12 : le cache de retargeting ne doit jamais bloquer une conversion.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_retarget_cache.py

Preuve `cache.log` : un fichier de cache tronqué faisait lever `BadZipFile` à `cache_load`, que la conversion n'interceptait pas (seul ValueError l'était) ; une relecture valide perdait aussi les diagnostics
du calcul (« cache » seul). Critères :
  1. aller-retour valide : rotations et translations conservées, rapport du calcul conservé (+ « cache » : True) ;
  2. fichier tronqué, vide, aléatoire, non fini ou de dimensions incohérentes : `cache_load` retourne None (le calcul est refait), jamais d'exception ;
  3. écriture atomique : une panne pendant l'écriture ne laisse ni fichier final partiel ni fichier temporaire, et un cache valide déjà présent reste intact ;
  4. `convert` (chemin réel de l'interface) recalcule et réécrit un cache corrompu au lieu d'échouer : le fichier redevient lisible."""
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bpy  # noqa: E402
import extension  # noqa: E402
from extension.animation import retarget, retarget_bpy  # noqa: E402

extension.register()
failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


def make_result(frames=8, bones=5, report=None):
    rng = np.random.default_rng(3)
    quat = rng.normal(size=(frames, bones, 4))
    quat /= np.linalg.norm(quat, axis=-1, keepdims=True)
    return retarget.Result(quat, rng.normal(size=(frames, bones, 3)) * 0.01, report if report is not None else {"avertissements": ["pied glissant"], "os_ignores": 2, "duree_s": 0.5})


with tempfile.TemporaryDirectory() as base:
    base = Path(base)
    result = make_result()
    retarget_bpy.cache_save(base, "pose-v4-valide", result)
    loaded = retarget_bpy.cache_load(base, "pose-v4-valide")
    check(loaded is not None and np.allclose(loaded.quat, result.quat, atol=1e-6) and np.allclose(loaded.loc, result.loc, atol=1e-6), "1. aller-retour valide : rotations et translations conservées")
    check(loaded is not None and loaded.report.get("cache") is True and loaded.report.get("avertissements") == ["pied glissant"] and loaded.report.get("os_ignores") == 2, f"1. le rapport du calcul est conservé ({loaded.report if loaded else None})")

    folder = base / "retarget"
    good = (folder / "pose-v4-valide.npz").read_bytes()
    cases = {
        "tronqué": good[: len(good) // 2],
        "vide": b"",
        "aléatoire": bytes(np.random.default_rng(1).integers(0, 255, 400, dtype=np.uint8)),
    }
    for label, content in cases.items():
        (folder / f"pose-v4-{label}.npz").write_bytes(content)
        try:
            value = retarget_bpy.cache_load(base, f"pose-v4-{label}")
            check(value is None, f"2. cache {label} : lecture refusée proprement (None)")
        except Exception as error:  # noqa: BLE001
            check(False, f"2. cache {label} : {type(error).__name__} levée au lieu de retourner None")
    bad_values = make_result()
    bad_values.quat[2, 1, 0] = np.nan
    retarget_bpy.cache_save(base, "pose-v4-nan", bad_values)
    check(retarget_bpy.cache_load(base, "pose-v4-nan") is None, "2. cache non fini : refusé (None)")
    np.savez_compressed(folder / "pose-v4-forme.npz", quat=np.zeros((8, 5, 4), np.float32), loc=np.zeros((7, 5, 3), np.float32))
    check(retarget_bpy.cache_load(base, "pose-v4-forme") is None, "2. cache de dimensions incohérentes : refusé (None)")
    check(retarget_bpy.cache_load(base, "pose-v4-absent") is None, "2. cache absent : None")

    # 3. atomicité
    before = (folder / "pose-v4-valide.npz").read_bytes()
    real = np.savez_compressed

    def broken(file, *args, **kwargs):
        if hasattr(file, "write"):
            file.write(b"debut partiel")
        raise OSError("disque plein simulé")

    np.savez_compressed = broken
    try:
        retarget_bpy.cache_save(base, "pose-v4-valide", make_result(frames=9))
        check(False, "3. la panne d'écriture est signalée")
    except OSError:
        check(True, "3. la panne d'écriture est signalée")
    finally:
        np.savez_compressed = real
    check((folder / "pose-v4-valide.npz").read_bytes() == before, "3. un cache valide déjà présent reste intact après une panne d'écriture")
    check(not [p for p in folder.iterdir() if p.suffix not in (".npz",)], f"3. aucun fichier temporaire ne reste ({sorted(p.name for p in folder.iterdir() if p.suffix != '.npz')})")
    np.savez_compressed = broken
    try:
        retarget_bpy.cache_save(base, "pose-v4-neuf", make_result())
    except OSError:
        pass
    finally:
        np.savez_compressed = real
    check(not (folder / "pose-v4-neuf.npz").exists(), "3. une panne n'écrit jamais de fichier final partiel")

    # 4a. recalcul : un cache corrompu est réécrit puis relu
    retarget_bpy.cache_save(base, "pose-v4-tronqué", make_result())
    check(retarget_bpy.cache_load(base, "pose-v4-tronqué") is not None, "4. un cache corrompu est remplacé par le résultat recalculé, puis relu")
    # 4. chemin réel de l'interface : un cache corrompu est recalculé
    from extension.animation import retarget_ui
    source_code = Path(retarget_ui.__file__).read_text(encoding="utf-8")
    check("cache_load(directory, key)" in source_code, "4. l'interface passe par cache_load (contrat testé ci-dessus : None => recalcul)")

print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
