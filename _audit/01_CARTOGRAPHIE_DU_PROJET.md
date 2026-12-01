# 01 — Cartographie du projet

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Inventaire de référence

3876 fichiers inventoriés hors `.git`, 580 suivis, 385 scripts Python analysés par AST, 44 433 lignes Python. Le produit distribué comporte 44 modules Python (12411 lignes) et l’archive construite 107 entrées. Les fichiers locaux de validation représentent l’essentiel des 14,88 Go inventoriés; ils sont distingués des sources et du paquet. Les chiffres sont ceux de l’inventaire initial, avant ajout de cet audit.

```text
HumanLoom/
├─ extension/             produit installable (schéma 10; anciens accesseurs conservés)
│  ├─ __init__.py         intégration, opérateurs morphologie, panneaux, register
│  ├─ human.py            identité, façade et ressources corps/yeux, duplication
│  ├─ proportions…        paramètres, mesures, repères et préréglages
│  ├─ groom…              courbes natives et profils analytiques
│  ├─ garments/accessories/cloth…  vêtement, attache, simulation
│  ├─ animation/          rig, visage, import, index, retarget, correctifs, NLA
│  └─ data/               2 BLEND, 3 NPZ, références JSON et vignettes
├─ tools/                 fabrication, prototypes, rendus, 77 scripts validate/check
│  ├─ data/realistic.blend référence de fabrication et ancien moteur
│  ├─ audit/              preuves/prototypes historiques, pas chargés par le produit
│  └─ unreal_export/      outils facultatifs Unreal, hors runtime Blender
├─ docs/                  guides courants et audit historique
├─ validation/            fixtures/résultats locaux ignorés par Git
├─ unreal/                étude de références, pas dépendance du paquet
└─ _audit/                livrables du présent audit uniquement
```

## Fonctionnalités réellement identifiées

| Fonction | Modules | Flux principal | État constaté |
| --- | --- | --- | --- |
| Création / duplication | human.py; __init__.py | Assets→mesh+77 sockets→façade; duplication des enfants | Natif vérifié; indépendance rig/vêtements incorrecte INT-001 |
| Morphologie, sexe, âge, silhouettes | proportions.py; body_profiles.py; age_shapes.py | Paramètres bornés→poids de formes→base réduite GN | Interpolation artistique; références stature séparées |
| Mesures et repères | measurements.py; anatomy.py; landmark_sets.py | Mesh évalué→projections/coupes→JSON/fit | Unités et topologie contrôlées; pose courante et yeux sous rig problématiques |
| Qualité géométrique / relief | geometry_quality.py; surface_fix.py; skin_relief.py | BVH→croisements stricts; displacement UV | Diagnostic limité, pas certificat de solidité ni biologie |
| Préréglages / variations | character_presets.py; __init__.py | JSON versionné + graine par commande | Morphologie conservée; expressions hors périmètre actuel |
| Cheveux / pilosité | groom.py; groom_fibers.py | 11 zones→racines/UV/barycentriques→guides→interpolation/physique | Courbes natives; XPBD expérimental; budget long lisse erroné |
| Rig / yeux / mâchoire / dents | animation/skeleton.py; dental.py | Repères/poids NPZ→os et modifiers→pièces procédurales | Nominaux testés; contraintes multi-personnages et transitions dentaires à corriger |
| Correctifs articulaires | animation/correctives.py; correctives_solver.py | Pose cible→solve numérique→shape keys/driver angle | Déformation améliorée; objectif section et transaction recalcul défectueux |
| Bibliothèque et import | animation/index.py; importer.py; import_worker.py; thumbnails.py | Fichiers locaux→worker Blender→actions/index/cache→galerie | Pas de contenu utilisateur redistribué; transaction/déduplication incomplètes |
| Mapping / retargeting / NLA | animation/mapping.py; retarget.py; retarget_bpy.py | Armature source+action→table os→transforms/IK→actions/NLA | Pipeline réel; lecture action/cadence/cache altèrent certains résultats |
| Visage / ARKit / visèmes | animation/face.py; face_ui.py | Commandes/poses→mâchoire/regard/langue→clip/bake | Artistique non calibré; perte de convergence et identité langue |
| Animations dérivées | animation/derive.py | Groupes d’os→composition/retiming/bouclage | Pas de contact physique garanti; nominal exercé |
| Foule | crowd.py; crowd_ui.py | JSON/graine→morphologies→trajectoires→NLA/LOD | Génération réelle figée; yaw, superposition, clips et régénération à sécuriser |
| Vêtements / tenues / import | garments.py; garments_ui.py | Sous-maillages/anneaux→poids→Armature/Solidify/Shrinkwrap | 19 pièces; import réel; commandes communes incompatibles avec importés |
| Accessoires / préhension | accessories.py; accessories_ui.py | Primitives→socket→parent os; pose de doigts/bras | 7 accessoires; transformation monde/local et restauration à corriger |
| Tissu | cloth_sim.py; cloth_ui.py | Assets natifs XPBD→collider→cache PACKED | Fonction expérimentalement opérationnelle; rollback/mute/dépendances liés défectueux |

## Flux de données et points d’entrée

```mermaid
flowchart TD
 UI[Menu Ajouter et panneaux Humain] --> OP[Opérateurs Blender]
 OP --> H[HumanLoomProperties et accesseurs human]
 H --> GN[Entrées du modificateur HL Human]
 AS[human_nodes.blend + sockets JSON] --> GN
 GN --> M[Maillage évalué]
 EY[human_eyes.blend et drivers] --> M
 M --> QA[Mesures, coupes et diagnostic]
 M --> R[Rig, poids et correctifs]
 R --> W[Vêtements et accessoires]
 R --> A[Retargeting et visage]
 M --> G[Groom et attache UV]
 W --> P[Cloth Dynamics et collider]
 LIB[Fichiers utilisateur locaux] --> WORK[Workers Blender séparés]
 WORK --> INDEX[Actions, inventaire et cache]
 INDEX --> A
 A --> NLA[Actions et NLA]
 NLA --> M
 CROWD[Graine + spécification foule] --> H
 CROWD --> NLA
 QA --> JSON[Rapports et préréglages JSON]
```

`extension.register/unregister` est le point d’activation. `humanloom.create` est l’entrée du produit courant; `human_modeling.create` charge l’ancien moteur seulement si `tools/data/realistic.blend` existe, donc pas dans l’archive distribuée. Cette différence est voulue mais insuffisamment reflétée dans le README. Les callbacks de façade écrivent les sockets; les drivers oculaires lisent des chemins natifs. Le handler depsgraph maintient les UUID mais son optimisation par cardinal est insuffisante.

Dépendances runtime : `bpy`, `bmesh`, `mathutils`, `bpy_extras`, NumPy fourni avec Blender, bibliothèque standard Python; pas de téléchargement nécessaire au fonctionnement examiné. Les assets de dynamique sont recherchés dans l’installation Blender 5.2; deux sous-groupes restent liés. Pillow/PDF et Unreal concernent seulement des outils facultatifs. Aucun `pyproject`, verrou de dépendances ou CI versionnée n’a été identifié dans cet état. Cela ne justifie pas d’ajouter un gestionnaire de paquets au runtime Blender.

## Modules et responsabilités

| Fichier | Lignes | Domaine | Fonctions/méthodes AST | Classes AST |
| --- | --- | --- | --- | --- |
| extension/__init__.py | 1230 | Morphologie / mesures / intégration | 83 | 36 |
| extension/accessories.py | 557 | Groom / vêtements / accessoires | 27 | 1 |
| extension/accessories_ui.py | 119 | Groom / vêtements / accessoires | 12 | 4 |
| extension/age_shapes.py | 41 | Morphologie / mesures / intégration | 2 | 0 |
| extension/anatomy.py | 256 | Morphologie / mesures / intégration | 8 | 0 |
| extension/body_profiles.py | 17 | Morphologie / mesures / intégration | 0 | 0 |
| extension/character_presets.py | 176 | Morphologie / mesures / intégration | 8 | 0 |
| extension/cloth_sim.py | 174 | Groom / vêtements / accessoires | 12 | 0 |
| extension/cloth_ui.py | 127 | Groom / vêtements / accessoires | 13 | 6 |
| extension/crowd.py | 561 | Morphologie / mesures / intégration | 29 | 0 |
| extension/crowd_ui.py | 136 | Morphologie / mesures / intégration | 16 | 6 |
| extension/garments.py | 706 | Groom / vêtements / accessoires | 29 | 0 |
| extension/garments_ui.py | 264 | Groom / vêtements / accessoires | 23 | 8 |
| extension/geometry_quality.py | 145 | Morphologie / mesures / intégration | 7 | 0 |
| extension/groom.py | 659 | Groom / vêtements / accessoires | 49 | 12 |
| extension/groom_fibers.py | 24 | Groom / vêtements / accessoires | 1 | 0 |
| extension/human.py | 481 | Morphologie / mesures / intégration | 39 | 4 |
| extension/landmark_sets.py | 152 | Morphologie / mesures / intégration | 7 | 0 |
| extension/measurements.py | 143 | Morphologie / mesures / intégration | 4 | 0 |
| extension/muscle_upgrade.py | 48 | Morphologie / mesures / intégration | 4 | 0 |
| extension/proportions.py | 205 | Morphologie / mesures / intégration | 4 | 0 |
| extension/skin_relief.py | 61 | Morphologie / mesures / intégration | 2 | 0 |
| extension/surface_fix.py | 88 | Morphologie / mesures / intégration | 2 | 0 |
| extension/animation/__init__.py | 4 | Animation / rig / visage | 0 | 0 |
| extension/animation/correctives.py | 396 | Animation / rig / visage | 21 | 0 |
| extension/animation/correctives_solver.py | 112 | Animation / rig / visage | 7 | 1 |
| extension/animation/dental.py | 522 | Animation / rig / visage | 25 | 0 |
| extension/animation/derive.py | 152 | Animation / rig / visage | 10 | 0 |
| extension/animation/derive_ui.py | 100 | Animation / rig / visage | 9 | 2 |
| extension/animation/face.py | 477 | Animation / rig / visage | 24 | 0 |
| extension/animation/face_ui.py | 269 | Animation / rig / visage | 24 | 9 |
| extension/animation/import_worker.py | 231 | Animation / rig / visage | 9 | 0 |
| extension/animation/importer.py | 190 | Animation / rig / visage | 9 | 0 |
| extension/animation/index.py | 394 | Animation / rig / visage | 32 | 2 |
| extension/animation/mapping.py | 450 | Animation / rig / visage | 26 | 3 |
| extension/animation/mapping_ui.py | 209 | Animation / rig / visage | 15 | 7 |
| extension/animation/retarget.py | 433 | Animation / rig / visage | 22 | 4 |
| extension/animation/retarget_bpy.py | 178 | Animation / rig / visage | 12 | 1 |
| extension/animation/retarget_ui.py | 300 | Animation / rig / visage | 16 | 4 |
| extension/animation/rig_ui.py | 256 | Animation / rig / visage | 25 | 9 |
| extension/animation/skeleton.py | 867 | Animation / rig / visage | 48 | 2 |
| extension/animation/thumbnail_worker.py | 73 | Animation / rig / visage | 1 | 0 |
| extension/animation/thumbnails.py | 43 | Animation / rig / visage | 4 | 0 |
| extension/animation/ui.py | 385 | Animation / rig / visage | 23 | 10 |

## Ressources et provenance

`human_nodes.blend` :18 694 723 octets, 7 053 nœuds,10 074 liens,10 582 sommets cage,10 590 polygones,293 attributs sur maillage source. Les 278 Named Attribute ne doivent pas être confondus avec le nombre de bases de déformation utilisé par un test particulier. `human_eyes.blend` :1 026 977 octets. Les 3 NPZ jaw/weights/hinges sont inspectés sans pickle; toutes les valeurs numériques examinées sont finies, ce qui ne démontre pas leur validité anatomique. Le JSON de sockets porte 77 commandes natives. `resource_probe.json` donne dimensions/dtypes détaillés.

La provenance déclarée Blender Studio CC0 et les références MPFB/anatomiques sont conservées dans CREDITS; leur statut de licence ne vaut pas validation scientifique des dérivés. La distribution inspectée n’inclut aucun fichier d’animation tiers. L’étude Unreal est auxiliaire; aucun serveur Unreal ni service distant n’a été activé pour cet audit.

## Historique Git et écart des annonces

Les 40 derniers commits ont été lus. Les ajouts visage, retargeting, foule, vêtement et correctifs sont très récents; le commit audité f 621bcf suit f 33b 5db et 238433f. Huit outils locaux non suivis existaient au départ, plus le journal `_audit/PROGRESSION.md`; tous sont préservés. L’ancien journal cible 6cbfa 80 et ne constitue pas le bilan actuel. Les diffs d’état et empreintes permettent de distinguer code audité et anciens rapports. L’historique ne prouve ni qualité ni faute d’un auteur ou d’un agent.
