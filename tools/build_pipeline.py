"""Manifeste de construction des assets livrés (audit INT-007) : étapes connues, entrées/sorties et empreintes SHA-256 des SORTIES LIVRÉES ; vérification hors ligne, sans Blender.

  python tools/build_pipeline.py --list      affiche les étapes et les scripts
  python tools/build_pipeline.py --check     vérifie que chaque script existe et que les assets livrés ont l'empreinte enregistrée
  python tools/build_pipeline.py --record    enregistre les empreintes actuelles dans tools/build_manifest.json (après une régénération voulue)

LIMITE ASSUMÉE : ce n'est PAS un orchestrateur de reconstruction. L'ordre exact des étapes qui ont produit `human_nodes.blend` n'est pas retrouvable de façon certaine à partir du dépôt (l'étape « build_human_rig.py --check » diffère déjà des poids livrés : os des yeux et de la mâchoire ajoutés par d'autres scripts) ;
l'ordre ci-dessous est celui des dépendances de fichiers déclarées dans les en-têtes des scripts ; `ordre_confirme` est faux pour les étapes historiques (« à confirmer ») et vrai pour la chaîne du lot T1."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "tools" / "build_manifest.json"
# `rang` : ordre d'exécution RETENU ; `ordre_confirme` : vrai si cet ordre est établi (chaîne du lot T1, produite et vérifiée dans cette séquence), faux s'il reste « à confirmer » (étapes historiques dont
# l'enchaînement exact n'est pas consigné, voir docs/construction-des-assets.md). Une étape non confirmée ne doit pas être présentée comme reproductible.
EXTERNAL_INPUTS = ("tools/data/realistic.blend",)  # ancien moteur, hors paquet : entrée externe déclarée
STEPS = [
    {"id": "nodes", "rang": 1, "ordre_confirme": False, "script": "build_human_nodes.py", "sorties": ["extension/data/human_nodes.blend"], "ordre": "à confirmer", "note": "long ; groupe « HL Human » de base"},
    {"id": "unfold", "rang": 2, "ordre_confirme": False, "script": "build_human_unfold.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend"], "ordre": "à confirmer", "note": "couche de dépliage ; refuse de s'appliquer deux fois"},
    {"id": "face_layers", "rang": 3, "ordre_confirme": False, "script": "build_face_layers.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "à confirmer"},
    {"id": "face_expr", "rang": 4, "ordre_confirme": False, "script": "build_face_expr.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "à confirmer"},
    {"id": "face_smile", "rang": 5, "ordre_confirme": False, "script": "build_face_smile.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "à confirmer"},
    {"id": "sockets", "rang": 6, "ordre_confirme": False, "script": "build_human_sockets.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_sockets.json"], "ordre": "après chaque régénération du groupe"},
    {"id": "eyes", "rang": 7, "ordre_confirme": False, "script": "build_human_eyes.py", "entrees": ["tools/data/realistic.blend"], "sorties": ["extension/data/human_eyes.blend"]},
    {"id": "rig", "rang": 8, "ordre_confirme": False, "script": "build_human_rig.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_rig_anchors.json", "extension/data/human_rig_weights.npz"], "note": "--check diffère du livré (os des yeux/mâchoire)"},
    {"id": "jaw", "rang": 9, "ordre_confirme": False, "script": "build_human_jaw.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_jaw_weights.npz"]},
    {"id": "hinges", "rang": 10, "ordre_confirme": False, "script": "build_hinge_correctives.py", "entrees": ["extension/data/human_nodes.blend", "extension/data/human_rig_weights.npz"], "sorties": ["extension/data/human_rig_hinges.npz"],
     "ordre": "à confirmer", "note": "poids des correctifs de charnière (coude, genou) calculés pour le corps par défaut ; à régénérer après toute modification de la forme par défaut (non refait pour le lot T1)"},
    # Chaîne du lot T1 (essais utilisateur) : chaque étape travaille sur une COPIE de la sortie de la précédente (voir docs/construction-des-assets.md).
    {"id": "symmetrize", "rang": 11, "ordre_confirme": True, "script": "build_symmetrize_layers.py", "entrees": ["extension/data/human_nodes.blend", "extension/data/human_rig_weights.npz"], "sorties": ["extension/data/human_nodes.blend"], "ordre": "T1 : 1re étape, option --thorax",
     "note": "symétrise les couches du corps (tronc haut) ; la table miroir vient des poids du rig"},
    {"id": "abs_definition", "rang": 12, "ordre_confirme": True, "script": "build_abs_definition.py", "entrees": ["extension/data/human_nodes.blend"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "T1 : 2e étape"},
    {"id": "breast", "rang": 13, "ordre_confirme": True, "script": "build_breast_controls.py", "entrees": ["extension/data/human_nodes.blend", "extension/data/human_rig_weights.npz"], "sorties": ["extension/data/human_nodes.blend", "extension/data/human_sockets.json"], "ordre": "T1 : 3e étape"},
]
# Données livrées ÉDITÉES À LA MAIN (aucun script ne les produit) ; leur empreinte est suivie et leur contenu est vérifié par les tests nommés.
HAND_EDITED = {"extension/data/human_symmetry.json": "contrat de symétrie (bornes, zones) ; vérifié par validate_human_nodes et validate_silhouettes"}
OUTPUTS = sorted({s for step in STEPS for s in step["sorties"]} | set(HAND_EDITED))


TEXT_SUFFIXES = {".json", ".py", ".md", ".toml", ".txt"}  # hachés après normalisation CRLF -> LF ; .blend et .npz restent binaires


def digest_bytes(data, suffix):
    """Empreinte SHA-256 d'un contenu. Les fichiers TEXTE sont normalisés en fins de ligne LF avant le hachage : le dépôt impose `eol=lf` (.gitattributes), un arbre de travail Windows ou `autocrlf` les
    écrit en CRLF, et l'empreinte ne doit pas dépendre de ce réglage local (audit : le contrôle échouait dans tout clone propre)."""
    if suffix.lower() in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def digest(path):
    return digest_bytes((ROOT / path).read_bytes(), Path(path).suffix)


def main(argv):
    action = argv[1] if len(argv) > 1 else "--list"
    if action == "--list":
        for step in STEPS:
            print(f"{step['id']:12} {step['script']:28} -> {', '.join(step['sorties'])}  [{step.get('ordre', '')}]")
        return 0
    if action == "--record":
        MANIFEST.write_text(json.dumps({"etapes": STEPS, "donnees_editees_a_la_main": HAND_EDITED, "entrees_externes": list(EXTERNAL_INPUTS), "empreintes_sha256": {p: digest(p) for p in OUTPUTS}}, indent=1, ensure_ascii=False), encoding="utf-8")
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
