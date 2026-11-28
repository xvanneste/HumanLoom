"""Manifeste de construction des assets livrés (audit INT-007) : étapes connues, entrées/sorties et empreintes SHA-256 des SORTIES LIVRÉES ; vérification hors ligne, sans Blender.

  python tools/build_pipeline.py --list      affiche les étapes et les scripts
  python tools/build_pipeline.py --check     vérifie que chaque script existe et que les assets livrés ont l'empreinte enregistrée
  python tools/build_pipeline.py --record    enregistre les empreintes actuelles dans tools/build_manifest.json (après une régénération voulue)

LIMITE ASSUMÉE : ce n'est PAS un orchestrateur de reconstruction. L'ordre exact des étapes qui ont produit `human_nodes.blend` n'est pas retrouvable de façon certaine à partir du dépôt (l'étape « build_human_rig.py --check » diffère déjà des poids livrés : os des yeux et de la mâchoire ajoutés par d'autres scripts) ;
l'ordre ci-dessous est celui des dépendances de fichiers déclarées dans les en-têtes des scripts, marqué « à confirmer »."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "tools" / "build_manifest.json"
STEPS = [
    {"id": "nodes", "script": "build_human_nodes.py", "sorties": ["extension/data/human_nodes.blend"], "ordre": "à confirmer", "note": "long ; groupe « HL Human » de base"},
    {"id": "unfold", "script": "build_human_unfold.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend"], "ordre": "à confirmer", "note": "couche de dépliage ; refuse de s'appliquer deux fois"},
    {"id": "face_layers", "script": "build_face_layers.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "à confirmer"},
    {"id": "face_expr", "script": "build_face_expr.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "à confirmer"},
    {"id": "face_smile", "script": "build_face_smile.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "à confirmer"},
    {"id": "sockets", "script": "build_human_sockets.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_sockets.json"], "ordre": "après chaque régénération du groupe"},
    {"id": "eyes", "script": "build_human_eyes.py", "entrees": ["tools/data/realistic.blend"], "sorties": ["extension/data/human_eyes.blend"]},
    {"id": "rig", "script": "build_human_rig.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_rig_anchors.json", "extension/data/human_rig_weights.npz"], "note": "--check diffère du livré (os des yeux/mâchoire)"},
    {"id": "jaw", "script": "build_human_jaw.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_jaw_weights.npz"]},
]
OUTPUTS = sorted({s for step in STEPS for s in step["sorties"]})


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main(argv):
    action = argv[1] if len(argv) > 1 else "--list"
    if action == "--list":
        for step in STEPS:
            print(f"{step['id']:12} {step['script']:28} -> {', '.join(step['sorties'])}  [{step.get('ordre', '')}]")
        return 0
    if action == "--record":
        MANIFEST.write_text(json.dumps({"etapes": STEPS, "empreintes_sha256": {p: digest(p) for p in OUTPUTS}}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("enregistré :", MANIFEST)
        return 0
    if action == "--check":
        if not MANIFEST.is_file():
            print("ECHEC : manifeste absent (lancer --record)")
            return 1
        recorded = json.loads(MANIFEST.read_text(encoding="utf-8"))["empreintes_sha256"]
        problems = [f"script absent : {s['script']}" for s in STEPS if not (ROOT / "tools" / s["script"]).is_file()]
        for path in OUTPUTS:
            if not (ROOT / path).is_file():
                problems.append(f"asset absent : {path}")
            elif recorded.get(path) != digest(path):
                problems.append(f"empreinte différente : {path}")
        for problem in problems:
            print("ECHEC", problem)
        print("RESULTAT", "ECHECS" if problems else "tout OK")
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
