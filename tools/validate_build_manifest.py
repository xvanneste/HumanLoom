"""Audit B16 : le manifeste de construction couvre tout ce que le paquet embarque et décrit l'ordre.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/validate_build_manifest.py

Constat : le contrôle d'empreintes ne portait que sur six sorties, alors que le paquet embarque aussi `human_rig_hinges.npz` (poids de charnières) et `human_symmetry.json`. Critères :
  1. tout fichier `extension/data/human_*` (blend, json, npz) est couvert par une empreinte du manifeste, produit par une étape ou déclaré donnée éditée à la main ;
  2. les empreintes enregistrées sont celles des fichiers actuels (même contrôle que `build_pipeline.py --check`) ;
  3. chaque étape a un script existant, un rang d'ordre numérique et une valeur `ordre_confirme` explicite (vrai/faux) ; les étapes de la chaîne T1 (symétrisation, définition abdominale, poitrine) sont ordonnées
     et confirmées ; les entrées d'une étape sont toutes des sorties d'une étape précédente ou des entrées externes déclarées."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_pipeline  # noqa: E402

failures = []


def check(ok, text):
    print(("OK   " if ok else "ECHEC"), text)
    if not ok:
        failures.append(text)


manifest = json.loads((ROOT / "tools" / "build_manifest.json").read_text(encoding="utf-8"))
recorded = manifest["empreintes_sha256"]
shipped = sorted(f"extension/data/{p.name}" for p in (ROOT / "extension" / "data").glob("human_*") if p.is_file())
missing = [p for p in shipped if p not in recorded]
check(not missing, f"1. tout fichier extension/data/human_* est couvert par une empreinte ({len(shipped)} fichiers, manquants : {missing})")
declared = set(build_pipeline.OUTPUTS) | set(build_pipeline.HAND_EDITED)
check(not [p for p in shipped if p not in declared], "1. chacun est produit par une étape ou déclaré donnée éditée à la main")
check(build_pipeline.main(["x", "--check"]) == 0, "2. les empreintes enregistrées sont celles des fichiers actuels (build_pipeline --check)")
steps = build_pipeline.STEPS
check(all((ROOT / "tools" / s["script"]).is_file() for s in steps), "3. chaque étape a son script")
check(all(isinstance(s.get("rang"), int) and isinstance(s.get("ordre_confirme"), bool) for s in steps), "3. chaque étape a un rang numérique et un ordre_confirme explicite")
ranks = [s["rang"] for s in steps]
check(ranks == sorted(ranks) and len(set(ranks)) == len(ranks), "3. les rangs sont uniques et croissants")
t1 = [s for s in steps if s["id"] in ("symmetrize", "abs_definition", "breast")]
check([s["id"] for s in t1] == ["symmetrize", "abs_definition", "breast"] and all(s["ordre_confirme"] for s in t1), "3. la chaîne T1 (symétrisation, abdominaux, poitrine) est ordonnée et confirmée")
produced, ok = set(build_pipeline.EXTERNAL_INPUTS), True
for step in steps:
    for entry in step.get("entrees", []):
        if entry not in produced:
            ok = False
            print("  entrée sans producteur :", step["id"], entry)
    produced |= set(step["sorties"])
check(ok, "3. toute entrée d'étape est la sortie d'une étape précédente ou une entrée externe déclarée")
lf, crlf = b'{"a": 1,\n "b": 2}\n', b'{"a": 1,\r\n "b": 2}\r\n'
check(build_pipeline.digest_bytes(lf, ".json") == build_pipeline.digest_bytes(crlf, ".json"), "4. un fichier texte a la même empreinte en LF et en CRLF")
check(build_pipeline.digest_bytes(lf, ".json") != build_pipeline.digest_bytes(lf.replace(b"2", b"3"), ".json"), "4. un contenu différent donne une empreinte différente")
check(build_pipeline.digest_bytes(lf, ".blend") != build_pipeline.digest_bytes(crlf, ".blend") and build_pipeline.digest_bytes(lf, ".npz") != build_pipeline.digest_bytes(crlf, ".npz"), "4. les binaires (.blend, .npz) ne sont jamais normalisés")
print("RESULTAT", "ECHEC" if failures else "OK", len(failures), "échec(s)")
sys.exit(1 if failures else 0)
