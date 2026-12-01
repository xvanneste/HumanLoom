# 12 — Rapport d’audit complet HumanLoom

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

Ce rapport autonome regroupe le diagnostic, la cartographie, tous les constats détaillés, l’analyse par domaine, les notes, les résultats et le plan. Les fichiers 00à 11et 13 permettent une lecture séparée. Les annexes `preuves/` et `COUVERTURE_FICHIERS.csv` donnent la traçabilité sans exposer de données à l’extérieur. Les limitations de preuve font partie des conclusions.

## Sommaire

1. Synthèse et évaluation
2. Cartographie
3. Constats détaillés et sécurité
4. Architecture
5. Blender
6. Algorithmes
7. Science et bibliographie
8. Performances
9. Fonctionnel et UX
10. Tests
11. Feuille de route
12. Couverture et limites



---

# 00 — Synthèse exécutive

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Avis d’ensemble

**HumanLoom est un prototype avancé prometteur, mais n’est pas encore une base fiable pour une production sans surveillance.** Le moteur natif produit effectivement des personnages, l’essentiel des parcours nominaux existe, et plusieurs choix techniques sont solides. Les combinaisons d’opérations révèlent toutefois des erreurs discrètes : dépendance de copies à l’original, caches non spécifiques à la cible, différence aperçu/rendu, perte d’animation sans extension, transformations doubles et états partiellement modifiés.

Le registre consolidé comprend **68 constats dédoublonnés par cause**, répartis 0 P0, 24 P1, 39 P2, 0 P3, 5 P4. Aucun P0 n’a été démontré; cela ne prouve pas son impossibilité. Les P1 justifient de bloquer une qualification professionnelle des parcours concernés. Les observations P4 restent des opportunités et ne sont pas comptées comme bugs.

L’audit porte sur l’état réel du code, pas sur les affirmations d’audits précédents. Le README annonce encore schéma 9/rig non livré alors que le runtime contient schéma 10, rig, visage, animation, foule, vêtements et tissu. Les tests d’un moteur historique ne valent pas automatiquement recette du produit distribué.

## Risques prioritaires

| ID | Gravité | Constat | Validation |
| --- | --- | --- | --- |
| ANI-001 | P1 | Cache de retargeting commun à des cibles et contenus incompatibles | Reproduit par sonde indépendante Blender 5.2 |
| ANI-002 | P1 | Le lecteur d’actions remplace l’évaluation Blender par une approximation non équivalente | Reproduit par sonde indépendante Blender 5.2 |
| ANI-005 | P1 | La bibliothèque d’import n’est pas une transaction sûre | Démontré par analyse statique |
| ANI-015 | P1 | La foule renomme les actions utilisateur et déclenche un repli synthétique | Reproduit par sonde indépendante Blender 5.2 |
| ANI-017 | P1 | Deux agents superposés empoisonnent la simulation par NaN | Reproduit par sonde indépendante Blender 5.2 |
| GRM-004 | P1 | Mélange d'espaces local/monde dans les accessoires | Reproduit Blender 5.2 |
| GRM-005 | P1 | Cycle de vie du tissu laisse des modifications globales du personnage | Reproduit Blender 5.2 |
| GRM-007 | P1 | Le dégagement Shrinkwrap reprojette toute la pièce et diffère entre aperçu et rendu | Reproduit Blender 5.2 |
| INT-001 | P1 | La duplication complète conserve les cibles du personnage original | Reproduit Blender 5.2 |
| SCI-002 | P1 | Le calibrage anthropométrique prend la pose courante pour une stature | Reproduit Blender 5.2 |
| SCI-010 | P1 | Les vérifications régionales utilisent des centres non évalués et un échantillon tronqué | Causes reproduites; faux verdict possible démontré |

## Points forts à conserver

- Le corps reste un objet Blender et la déformation réside dans un graphe Geometry Nodes local; la géométrie statique se rouvre sans extension et les équivalences numériques nominales sont testées.
- NumPy, `foreach_get/set`, BVH/KDTree et bases réduites sont utilisés là où ils apportent une valeur réelle; l’architecture ne nécessite pas une réécriture générale.
- JSON atomiques, rejet de valeurs non finies sur plusieurs chemins, empreintes topologiques des repères et `allow_pickle=False` sont de bons choix.
- Les références sont attribuées et les limites artistiques souvent explicites. Les chiffres OMS/NHANES vérifiés concordent; ils ne doivent pas servir à certifier le reste de l’anatomie.
- Le projet possède de vrais scripts de validation, de pannes et de réouverture, bien au-delà d’un simple linter. Leur contrat et leurs oracles doivent être renforcés.

## Réponses aux questions de décision

**Fiabilité :** suffisante pour exploration artistique contrôlée, insuffisante pour traitements répétitifs et livraisons automatiques sans recette. **Fonctionnalités :** plusieurs fonctionnent réellement, certaines interactions produisent un résultat visuellement plausible mais incorrect. **Science :** sources de stature fidèles, modèle anatomique/populationnel non validé; calibrage sous pose incorrect. **Algorithmes :** choix généralement pertinents, erreurs locales matérielles dans le temps d’animation, les caches, la pénalité de section et les entrées dégénérées. **Architecture :** conserver le moteur natif, isoler les contrats et les transactions. **Risques invisibles :** copie dépendante, cache erroné, fallback synthétique, bibliothèque incohérente et preuves de test incomplètes. **Long terme :** une nouvelle fonction peut accentuer ces couplages tant que la propriété des données reste implicite.

Le potentiel professionnel est réel. Devenir une référence demanderait d’abord la maîtrise du produit existant, puis une validation de formes sur un domaine défini et des données indépendantes autorisées. Ajouter davantage de fonctions avant cette stabilisation augmenterait surtout le coût de vérification. Les améliorations facultatives n’exigent ni nouveaux services externes ni import automatique d’assets tiers.

## Critères et notes

Les notes sont des jugements d’audit traçables, pas des mesures physiques ni des pourcentages de fonctionnalités exactes. Barème identique : 0–19 inutilisable; 20–39 fragile; 40–59 prototype exploitable sous contrôle; 60–79 base de production sous réserves; 80–89 produit maîtrisé; 90–100 références et industrialisation démontrées. Chaque note considère justesse (40 %), robustesse sur cas défavorables (30 %), vérifiabilité/reproductibilité (20 %) et clarté des contrats/limites (10 %), adaptés à la dimension. Aucune pseudo-précision par comptage des lignes.

| Dimension | Note / 100 | Poids prévu | Justification principale |
| --- | --- | --- | --- |
| Qualité du code | 59 | 8 | Fonctions réellement opérationnelles, mais contrats incomplets, noms globaux et remappages partiels (INT-001, SCI-006, ANI-008). |
| Architecture | 54 | 8 | Noyaux NumPy séparés, ressources natives; dépendances cycliques différées et propriété des IDs implicite (INT-001, INT-007). |
| Maintenabilité | 51 | 6 | Documentation de conception riche, mais doubles moteurs, étapes de fabrication dispersées et état publié périmé. |
| Robustesse | 39 | 12 | Pannes et opérations multiples non transactionnelles, entrées dégénérées et NaN reproduits (INT-008, ANI-017, GRM-005). |
| Qualité algorithmique | 54 | 10 | SVD et retarget nominal précis; lecture temporelle fausse, pénalité incohérente et absence de postvalidation du solveur. |
| Validité scientifique | NV | 10 | Transcription OMS/NHANES vérifiée; validité anatomique et statistique du générateur non établie sur jeu indépendant. Une note globale serait arbitraire. |
| Performances | 57 | 6 | Évaluation CPU mesurée et budgets existants; complexité quadratique foule, budget groom faux et duplications évitables. GPU/viewport non mesurés. |
| Qualité fonctionnelle | 48 | 10 | Fonctions nombreuses et cas nominaux vérifiés, mais combinaisons multi-personnages et persistance incomplètes. |
| Expérience utilisateur | NV | 4 | Analyse des parcours et libellés effectuée; aucune session ergonomique interactive actuelle ni étude utilisateur. Ne pas convertir la revue statique en note d’usage. |
| Sécurité | 60 | 6 | Pas de réseau produit ni pickle dans ressources inspectées; écritures JSON atomiques. Risques de bibliothèque incohérente/écrasée et transactions partielles. Pas d’audit natif des importeurs. |
| Qualité des tests | 46 | 8 | Banc substantiel et vraies assertions, mais faux oracles, cas croisés absents et verdict de lanceur non strict. |
| Documentation | 43 | 4 | Provenance, limites artistiques et recherches utiles; README/FEATURE_STATUS et version produit ne décrivent pas l’état actuel. |
| Évolutivité | 53 | 4 | Contrôles et composants extensibles, mais nouvelle fonction doit aujourd’hui connaître plusieurs représentations et noms implicites. |
| Maturité professionnelle | 38 | 4 | Prototype avancé; publication sans blocage des P1 et sans recette propre reproductible insuffisamment maîtrisée. |

Note globale conditionnelle : **50.0/100**, calcul `Σ(note × poids) / 86`. Les deux dimensions NV totalisent 14 % du poids prévu et sont exclues puis les autres poids renormalisés. Cette note ne certifie donc ni validité scientifique ni ergonomie; ne pas la présenter comme note complète sur les quatorze dimensions. Pas d’intervalle statistique inventé; variation de plusieurs points possible selon le périmètre de production retenu.

## Limites qui conditionnent cet avis

Pas d’installation de dépendances, pas d’altération de l’environnement utilisateur, pas de session Blender existante utilisée. Pas de test UI actuel d’Undo/Redo en chaîne, pas de qualification GPU/EEVEE rendue de toutes coiffures, pas de plateforme autre que Windows/Blender 5.2, pas de fuzzing exhaustif des importeurs natifs, pas de population humaine de référence 3D indépendante. Les fixtures historiques sont rejouées seulement après copie. Les scripts, commandes, journaux et exclusions figurent dans les documents 09 et 13 et `preuves/`.


---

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


---

# 02 — Audit technique et registre argumenté

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Lecture des constats

Un ID décrit une cause racine, même si plusieurs symptômes ou fonctions l’exposent. « Reproduit » signifie qu’une commande ou sonde a réellement été exécutée; « démontré statiquement » indique un flux de code suffisant sans prétendre un scénario pratique joué; « risque » conserve l’incertitude. Les cas reproduits sur fixture synthétique sont explicitement nommés. Les efforts sont des ordres de grandeur de travail d’ingénierie, validation comprise, sans engagement de calendrier. Les alternatives détaillées dans une recommandation ne sont pas des corrections déjà réalisées.

P0 : corruption/crash/sécurité critique démontrés; P1 : fonctionnalité ou résultat substantiellement faux; P2 : robustesse, précision, performance ou maintenabilité; P3 : défaut mineur; P4 : opportunité. Aucun diagnostic de vulnérabilité native ni de corruption irrécupérable n’est inventé. Les sources et lignes s’appliquent aux empreintes de l’inventaire initial.

## Sécurité et frontières de confiance

Les données importées sont fichiers utilisateur locaux (JSON, BLEND, FBX, OBJ, glTF/BVH), pas des données fiables par nature. Les JSON et NPZ inspectés évitent pickle et plusieurs validations rejettent NaN/inf, types inattendus et topologies incompatibles. Les appels subprocess produits utilisent des listes d’arguments sans shell : aucun défaut d’injection shell n’a été démontré. Le runtime n’a pas de dépendance réseau observée; l’outil Unreal HTTP est facultatif et vise localhost, hors produit distribué.

Les risques établis touchent surtout l’intégrité : suppression avant réussite, réécriture de bibliothèque sans transaction globale, confusion de cache et mutations d’autres personnages. Les imports isolés dans un autre Blender protègent la scène active d’un crash natif nominal; ils ne constituent pas un bac à sable de sécurité OS. `--offline-mode` n’est pas une preuve d’impossibilité d’accès réseau par un script arbitraire. Aucun importeur natif Blender ni dépendance compilée n’a été fuzzé ou audité au niveau binaire; aucune absence de CVE n’est certifiée. Les formats externes doivent être validés avant toute publication de nouveaux datablocks, avec limites de ressources adaptées et erreurs explicites.

Les autorisations fichiers du manifeste sont justifiées par imports/exports. Ne pas étendre les permissions réseau ou installer des paquets pour masquer les problèmes actuels : les corrections proposées fonctionnent dans les dépendances existantes. La portabilité des chemins, les collisions de noms et la cohérence des sauvegardes sont traitées par les constats concrets ci-dessous, sans liste d’alertes hypothétiques détachée du projet.

| ID | Gravité | Titre | Statut |
| --- | --- | --- | --- |
| ANI-001 | P1 | Cache de retargeting commun à des cibles et contenus incompatibles | Reproduit par sonde indépendante Blender 5.2 |
| ANI-002 | P1 | Le lecteur d’actions remplace l’évaluation Blender par une approximation non équivalente | Reproduit par sonde indépendante Blender 5.2 |
| ANI-003 | P1 | La cadence source disparaît entre lecture et application | Démontré par analyse statique |
| ANI-004 | P1 | La déduplication confond des animations de comportements différents | Reproduit par sonde indépendante Blender 5.2 |
| ANI-005 | P1 | La bibliothèque d’import n’est pas une transaction sûre | Démontré par analyse statique |
| ANI-008 | P1 | Les pièces faciales sont recherchées par nom global au lieu d’identité | Reproduit par sonde indépendante Blender 5.2 |
| ANI-012 | P1 | Recalculer les correctifs détruit l’état précédent avant validation | Démontré par analyse statique |
| ANI-015 | P1 | La foule renomme les actions utilisateur et déclenche un repli synthétique | Reproduit par sonde indépendante Blender 5.2 |
| ANI-016 | P1 | Les personnages de foule sont orientés à l’opposé du déplacement | Démontré mathématiquement; convention -Y confirmée dans le code |
| ANI-017 | P1 | Deux agents superposés empoisonnent la simulation par NaN | Reproduit par sonde indépendante Blender 5.2 |
| ANI-018 | P1 | Remplacement et régénération de foule suppriment les données avant réussite | Démontré par analyse statique |
| GRM-001 | P1 | Contrats des vêtements importés incompatibles avec les commandes communes | Reproduit Blender 5.2 sur objet synthétique conforme au contrat importé |
| GRM-002 | P1 | Matériaux partagés involontairement entre personnages | Reproduit Blender 5.2 |
| GRM-003 | P1 | Opérations de remplacement/import non transactionnelles | Démontré par analyse statique |
| GRM-004 | P1 | Mélange d'espaces local/monde dans les accessoires | Reproduit Blender 5.2 |
| GRM-005 | P1 | Cycle de vie du tissu laisse des modifications globales du personnage | Reproduit Blender 5.2 |
| GRM-007 | P1 | Le dégagement Shrinkwrap reprojette toute la pièce et diffère entre aperçu et rendu | Reproduit Blender 5.2 |
| GRM-008 | P1 | Masque de peau couverte devient obsolète après modification de tenue | Démontré par analyse statique |
| GRM-010 | P1 | Ajout/retrait d'accessoire écrase les poses existantes | Démontré par analyse statique |
| GRM-013 | P1 | Plusieurs validations de collision/contact ne prouvent pas leur intitulé | Démontré par analyse statique |
| GRM-017 | P1 | La simulation actuelle de robe dépasse son seuil accepté de pénétration | Reproduit Blender 5.2 |
| INT-001 | P1 | La duplication complète conserve les cibles du personnage original | Reproduit Blender 5.2 |
| SCI-002 | P1 | Le calibrage anthropométrique prend la pose courante pour une stature | Reproduit Blender 5.2 |
| SCI-010 | P1 | Les vérifications régionales utilisent des centres non évalués et un échantillon tronqué | Causes reproduites; faux verdict possible démontré |
| ANI-006 | P2 | Le workflow d’import exige de conserver ou réimporter séparément l’armature source | Démontré par analyse statique |
| ANI-007 | P2 | Cas dégénérés insuffisamment validés dans le noyau numérique | Démontré par analyse statique |
| ANI-009 | P2 | ARKit perd les mouvements oculaires indépendants et surestime leur couverture | Reproduit par sonde indépendante Blender 5.2 |
| ANI-010 | P2 | La capture et la restauration de pose faciale sont incomplètes | Démontré par analyse statique |
| ANI-011 | P2 | Cuire les formes faciales produit un objet sans UV ni matériaux | Démontré par analyse statique |
| ANI-013 | P2 | La pénalité de section n’utilise pas la même quantité au repos et en gradient | Reproduit par sonde indépendante Blender 5.2 |
| ANI-014 | P2 | Le solveur de correctifs ne certifie ni convergence ni validité du résultat | Démontré par analyse statique |
| ANI-019 | P2 | La régénération individuelle évite des trajectoires recalculées plutôt que les trajectoires figées | Démontré par analyse statique |
| ANI-020 | P2 | La collection et les identifiants de foule ne sont pas isolés par scène | Démontré par analyse statique |
| ANI-021 | P2 | La garantie de diversité est abandonnée silencieusement après cinquante essais | Démontré par analyse statique |
| ANI-022 | P2 | Génération de foule synchrone et calcul quadratique limitent le passage à l’échelle | Démontré par analyse statique |
| ANI-023 | P2 | Le cycle de vie des tâches et aperçus survit aux changements de données | Risque potentiel étayé par analyse statique |
| ANI-024 | P2 | La dentition change brutalement et ne représente pas la dentition mixte | Démontré par analyse statique |
| ANI-025 | P2 | Le flux local des joues est présenté comme un volume de tissu | Démontré par analyse statique |
| ANI-026 | P2 | Les tests d’animation ne couvrent pas les contrats qui échouent en usage réel | Démontré par analyse statique |
| ANI-027 | P2 | La déduplication par fichier ignore les options d’import | Démontré par analyse statique |
| ANI-028 | P2 | Les référentiels source ne sont pas normalisés uniformément | Risque géométrique démontré statiquement, effet sur fixtures réelles à mesurer |
| ANI-030 | P2 | La validation des poids ne transforme pas une différence en échec de processus | Démontré par analyse statique |
| GRM-006 | P2 | Ressources de tissu identifiées par nom plutôt que par propriétaire | Démontré par analyse statique |
| GRM-009 | P2 | La couleur affichée dans la galerie n'est pas la couleur rendue ni sérialisée | Démontré par analyse statique |
| GRM-011 | P2 | Budget groom sous-estimé pour les coiffures lisses longues | Reproduit Blender 5.2 |
| GRM-012 | P2 | Domaine numérique physique exposé plus large que le domaine justifié | Risque documenté / domaine non validé |
| GRM-014 | P2 | Proximité à la normale de face utilisée comme intérieur géométrique sans domaine garanti | Risque documenté / domaine non validé |
| GRM-016 | P2 | Les API de vêtements manquent de validation d'entrée et de préconditions de mode | Démontré par analyse statique |
| GRM-018 | P2 | Le tissu conserve des sous-groupes liés à l'installation Blender locale | Structure reproduite Blender 5.2; rupture sur autre machine non testée |
| GRM-019 | P2 | Le matériau groom ne prend en charge que Cycles sans indication dans l'interface | Démontré par analyse statique |
| INT-002 | P2 | Le garde d’unicité UUID ignore les remplacements à nombre d’objets constant | Reproduit par appel du handler Blender 5.2 |
| INT-003 | P2 | L’animation des paramètres par la façade cesse sans l’extension | Reproduit par sauvegarde et réouverture dans processus distinct |
| INT-004 | P2 | Le lanceur de tests peut sortir avec succès malgré de nouveaux échecs | Démontré statiquement; fonctions de comparaison vérifiables sans Blender |
| INT-005 | P2 | La documentation d’entrée décrit une génération et un périmètre obsolètes | Comparaison directe documentation-code |
| INT-007 | P2 | La reconstruction des assets n’a pas de pipeline unique retraçant toutes les étapes | Démontré par organisation et contrats de construction; reconstruction intégrale non exécutée |
| INT-008 | P2 | La création échouée laisse un corps partiellement initialisé dans la scène | Reproduit par injection de panne isolée Blender 5.2 |
| SCI-001 | P2 | Les formats de personnage et de mesure omettent les commandes faciales natives | Reproduit Blender 5.2 |
| SCI-003 | P2 | Le contrôle d’intersection des yeux disparaît après installation du rig | Reproduit Blender 5.2 |
| SCI-004 | P2 | Le compilateur des expressions échoue sur une addition constante avec zéro | Reproduit par extraction AST dans Blender 5.2 |
| SCI-005 | P2 | Les préréglages acceptent des échelles singulières | Validation zéro reproduite; panne aval démontrée statiquement |
| SCI-006 | P2 | Les contrôles natifs dépendent du nom éditable du modificateur | Reproduit Blender 5.2 |
| SCI-009 | P2 | Le constructeur de dépliage calcule les corrections sur un autre fichier que son entrée | Démontré statiquement |
| SCI-011 | P2 | Les rendus de corpulence réutilisent des images sans valider leur provenance | Démontré statiquement |
| ANI-029 | P4 | Le générateur livré des poids effectue un calcul maison même quand il jette son résultat | Démontré par analyse statique |
| GRM-015 | P4 | Coûts évitables dans la construction de robes et la pose d'accessoires | Analyse de complexité, gains non mesurés |
| INT-006 | P4 | Chaque création recharge un graphe géométrique identique et sa texture | Allocations reproduites; gain futur non mesuré |
| SCI-007 | P4 | La génération des formes n’est pas une validation de populations humaines | Limite démontrée par les algorithmes; aucune erreur clinique revendiquée |
| SCI-008 | P4 | Le solveur de mensurations peut reconstruire le maillage jusqu’à 29 fois | Démontré statiquement; gain non mesuré |

## ANI-001 — Cache de retargeting commun à des cibles et contenus incompatibles

**Catégorie.** Animation / cache

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/retarget.py:430–433; extension/animation/retarget_ui.py:64–94; extension/animation/retarget_bpy.py:167–178

**Implémentation et description.** La signature ne contient ni cible, ni ses matrices de repos, ni repos source, ni contenu/version/fichier de l’action. Au hit, les noms cibles remplacent le rapport sans recalcul; le premier frame est remis à 1 et le rapport mathématique initial est perdu.

**Cause racine.** Le cache identifie une intention de conversion par noms/options et non toutes ses entrées numériques.

**Preuves.** Sonde animation_probe.json/cache : avec même source/mapping/action/options, deux bassins cibles de hauteur 1 et 2 requièrent déplacements locaux 1 et 2; une seule clé 14ae 176d 29cab 95fa 014 les représente. La signature ne reçoit même pas target.

**Conditions de reproduction.** Convertir un clip pour le premier corps, changer morphologie/repos/cible et reconvertir le même clip avec les mêmes options sans effacer le cache.

**Conséquences actuelles et futures.** Mauvaise échelle, mauvaises rotations ou ordre d’os incompatible; résultat apparemment instantané mais faux. Après mise à jour de l’algorithme le cache ancien reste utilisé.

**Correction recommandée.** Hasher schéma/algorithme, source et cible canoniques (noms, parents, repos, conventions), action évaluée et slot, cadences et options. Stocker premier frame/rapport avec tableaux; valider formes, finitude et intégrité à la lecture; écriture atomique.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-002, ANI-003 et ANI-028 définissent les entrées canoniques.

**Critères de validation.** Deux cibles différentes doivent produire des clés différentes. Comparer cache et calcul pour chacune; modifier action, slot, repos et version doit invalider le cache. Conserver premier frame et rapport.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-002 — Le lecteur d’actions remplace l’évaluation Blender par une approximation non équivalente

**Catégorie.** Animation / API Blender

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/retarget_bpy.py:17–58

**Implémentation et description.** read_action interpole seulement coordonnées des clés avec np.interp, ignore interpolation CONSTANT/BEZIER, handles, modifiers et sampled_points, échelle, axis-angle, rotation_mode réel; toutes les channelbags sont fusionnées par chemin et la dernière gagne. Euler XYZ est imposé.

**Cause racine.** Un format d’échantillons simplifié est pris pour la sémantique complète d’une Action Blender.

**Preuves.** Sonde : FCurve CONSTANT clés (1,0),(3,2), frame 2 Blender=0 et HumanLoom=1. Même angles (0,4;0,7;0,2) en ZYX : écart 17,93794° avec Euler mathutils. Boucles lignes 29–37 écrasent canaux homonymes des autres slots.

**Conditions de reproduction.** Importer une action à clés espacées CONSTANT ou BEZIER, une courbe échantillonnée, un Euler ZYX ou une action à plusieurs slots contenant les mêmes noms d’os.

**Conséquences actuelles et futures.** Trajectoires/rotations altérées avant même le retargeting; les tests aller-retour passant par le même lecteur peuvent masquer cette perte.

**Correction recommandée.** Choisir explicitement le slot et évaluer FCurve.evaluate; pour contraintes, drivers, scale/inherit_scale et rotations complexes, échantillonner le depsgraph sur rig source isolé puis normaliser. Définir les formats supportés et refuser explicitement les autres.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 4–8 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Comparer la pose évaluée par Blender et les échantillons obtenus pour CONSTANT, Bézier, modifiers, sampled points, six ordres Euler, quaternion, axis-angle, scale et deux slots. L’oracle doit être indépendant du lecteur.

**Références externes.** Blender Foundation, API Python 5.2, FCurve.evaluate / sampled_points / modifiers, documentation consultée le 25-11-2026 : https://docs.blender.org/api/5.2/bpy.types.FCurve.html; Blender Foundation, API Python 5.2, ActionChannelbag.slot et fcurves, consultée le 25-11-2026 : https://docs.blender.org/api/5.2/bpy.types.ActionChannelbag.html

## ANI-003 — La cadence source disparaît entre lecture et application

**Catégorie.** Animation / temps

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/retarget_bpy.py:56–58,67–88; extension/animation/retarget_ui.py:83–94; extension/crowd.py:185–186,352–365

**Implémentation et description.** Motion.fps est lu mais le résultat est écrit une clé par frame, sans rééchantillonnage selon scene.render.fps / fps_base. La foule simule à spec.fps = 24 sans convertir vers la cadence de la scène.

**Cause racine.** Confusion entre indice d’image et temps physique; Result ne transporte pas de cadence.

**Preuves.** Aucun usage de motion.fps dans retarget() ou write_action(); frames=np.arange(...) détermine le temps. default_spec impose 24.

**Conditions de reproduction.** Appliquer une action de 61 images à 60 fps dans une scène à 24 fps; générer une foule calculée à 24 fps dans une scène à 60 fps.

**Conséquences actuelles et futures.** Un clip d’une seconde est joué en 2,5 secondes dans le premier cas. Les vitesses et contacts sont incorrects; la foule avance 2,5 fois plus vite dans le second cas.

**Correction recommandée.** Introduire un axe temps en secondes, cadence effective fps/fps_base et politique de rééchantillonnage explicite. Éviter de modifier silencieusement la cadence globale de la scène.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-001 doit inclure cadences dans la clé.

**Critères de validation.** Conserver durée en secondes et vitesse monde pour 24, 25, 30, 60 et 30000/1001 fps; tester retargeting, NLA et foule.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-004 — La déduplication confond des animations de comportements différents

**Catégorie.** Import / intégrité

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/import_worker.py:27–40,168–173; extension/animation/importer.py:177–186

**Implémentation et description.** digest ne hash que les chemins/index et coordonnées de clés arrondies à 0,001 frame et 0,0001 unité. Interpolation, handles, modifiers, samples, slots et cadence sont absents; l’action jugée doublon est retirée.

**Cause racine.** Une empreinte partielle du stockage est utilisée comme preuve d’identité fonctionnelle.

**Preuves.** La sonde obtient le même SHA1 d 0520aa 3735d 64ee 09c 5ed 275f8e1de 56861165b avec les deux clés CONSTANT puis LINEAR, alors que la valeur à frame 2 diffère (0 contre 1).

**Conditions de reproduction.** Importer deux actions ayant les mêmes coordonnées de clés mais des interpolations différentes, ou des différences sous l’arrondi ou de cadence.

**Conséquences actuelles et futures.** Une animation valide peut être omise sans erreur. L’ID same_as stocke actuellement un nom d’action alors que la liste actions des sources utilise ailleurs des IDs.

**Correction recommandée.** Définir une équivalence explicite; hash complet et versionné de la sémantique ou des poses échantillonnées à précision spécifiée, avec cadence et slot. Ne supprimer qu’après comparaison vérifiée et rapport.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-002.

**Critères de validation.** CONSTANT et LINEAR restent distincts; modifier handles, cadence, slots ou modifiers ne doit pas produire une déduplication abusive. Une identité exacte reste dédupliquée.

**Références externes.** Blender Foundation, API Python 5.2, FCurve.evaluate / sampled_points / modifiers, documentation consultée le 25-11-2026 : https://docs.blender.org/api/5.2/bpy.types.FCurve.html; Blender Foundation, API Python 5.2, ActionChannelbag.slot et fcurves, consultée le 25-11-2026 : https://docs.blender.org/api/5.2/bpy.types.ActionChannelbag.html

## ANI-005 — La bibliothèque d’import n’est pas une transaction sûre

**Catégorie.** Import / fichiers

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/importer.py:93–102,124–130,172–189; extension/animation/import_worker.py:125–126,217–225

**Implémentation et description.** Sans inventory.json, un HumanLoom_Actions.blend préexistant n’est pas protégé : le worker l’ouvre, purge ses orphelins puis le réenregistre. Le .blend est écrit directement avant l’inventaire et un échec save peut laisser entries non vides que le parent accepte; aucun verrou multi-processus.

**Cause racine.** Validation de propriété fondée sur un seul fichier facultatif et absence de commit atomique de la paire .blend/index.

**Preuves.** read_inventory retourne une bibliothèque vierge si index absent, sans examiner le .blend existant. main catch conserve result.entries après une exception de save; parent ne rejette pas errors si entries présentes.

**Conditions de reproduction.** Dossier contenant un .blend homonyme sans marqueur; panne disque durant sauvegarde ou deux sessions importent dans même dossier.

**Conséquences actuelles et futures.** Purge/modification d’une bibliothèque étrangère, index pointant sur actions non sauvegardées, mise à jour perdue entre sessions. Risque démontré, corruption/panne non provoquée.

**Correction recommandée.** Refuser tout .blend existant non explicitement possédé; verrou de bibliothèque, écrire un candidat dans dossier temporaire, vérifier réouverture et résultats puis basculer .blend/index avec journal de récupération. Aucune entrée publiée avant commit vérifié.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–6 jours

**Risque de régression.** Élevé : migration des anciennes bibliothèques et politique de reprise à tester.

**Dépendances.** Aucune.

**Critères de validation.** Une fixture contenant des datablocks orphelins doit être préservée bit à bit en cas de refus. Injecter une erreur de sauvegarde ne doit changer ni bibliothèque ni index. Deux imports concurrents doivent être sérialisés et une interruption récupérable.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-008 — Les pièces faciales sont recherchées par nom global au lieu d’identité

**Catégorie.** Visage / multi-personnages

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/face.py:214–215,226–230,411–413; extension/animation/dental.py:385–410

**Implémentation et description.** Langue et dents sont identifiées par obj.name exact. Blender suffixe les noms en doublon : le deuxième corps possède HL Langue.001, que la recherche ne trouve plus. Même cause dans la métrique de visibilité dentaire.

**Cause racine.** Le nom d’affichage global est confondu avec le rôle de la pièce, malgré le marqueur hl_dental.

**Preuves.** Deux corps, deux rigs et deux pièces marquées créés par la sonde : HL Langue et HL Langue.001; _tongue_object retourne une pièce pour le premier et None pour le second.

**Conditions de reproduction.** Créer deux personnages riggés; appliquer un visème contenant _tongue au second, ou renommer sa langue.

**Conséquences actuelles et futures.** La langue disparaît des contrôles, poses et clips NLA du deuxième personnage sans message d’erreur; la mesure de visibilité des dents peut retourner None.

**Correction recommandée.** Chercher rôle persistant/enum de pièce ou pointeur associé au corps, pas le nom. Réutiliser hl_dental comme rôle canonique stable, gérer doublons invalides explicitement.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5–1 jour

**Risque de régression.** Faible, en conservant la compatibilité des marqueurs existants.

**Dépendances.** Aucune.

**Critères de validation.** Tester deux puis plusieurs personnages, duplication, renommage et réouverture : chaque pièce doit rester ciblée correctement.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-012 — Recalculer les correctifs détruit l’état précédent avant validation

**Catégorie.** Correctifs / transaction

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/correctives.py:161–176,288–294; extension/animation/rig_ui.py:89–123

**Implémentation et description.** rebuild_steps retire les correctifs existants avant le calcul. Escape remet les données génériques plutôt que les correctifs spécifiques précédents. Le modal ne gère que StopIteration : une exception peut laisser timer, progression ou état partiels. _evaluate restaure les modifiers seulement sur le chemin nominal.

**Cause racine.** Le calcul long modifie directement les datablocks de production sans transaction complète.

**Preuves.** remove(body, armature) précède yield from. Le modal n’a pas de chemin général de nettoyage en erreur; _evaluate n’utilise pas finally pour show_viewport.

**Conditions de reproduction.** Partir de correctifs personnalisés recalculés, lancer un nouveau calcul puis annuler; injecter une exception dans solve ou supprimer le corps pendant le modal.

**Conséquences actuelles et futures.** Perte des correctifs spécifiques, état d’affichage ou clé temporaire incorrects, progression persistante. Escape ne peut interrompre le traitement d’un angle avant le prochain yield.

**Correction recommandée.** Calculer sur une copie ou sauvegarder tout l’état, puis valider et committer. Restaurer l’état initial en cas d’annulation ou d’erreur; centraliser le nettoyage du timer, de la barre de statut, des modifiers et des clés temporaires.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–5 jours

**Risque de régression.** Élevé : interactions Undo, drivers et vêtements.

**Dépendances.** ANI-013 et ANI-014 définissent les critères avant commit.

**Critères de validation.** À chaque étape, annulation ou erreur doit préserver clés, drivers, géométrie et état UI. Aucun timer résiduel; un changement de fichier annule proprement.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-015 — La foule renomme les actions utilisateur et déclenche un repli synthétique

**Catégorie.** Foule / intégrité animation

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/crowd.py:266–281

**Implémentation et description.** Le clip est pris directement dans bpy.data.actions puis renommé foule_ID_behavior. Les membres suivants recherchent l’ancien nom et basculent silencieusement vers un clip synthétique.

**Cause racine.** L’action de bibliothèque et l’instance de foule ne sont pas séparées.

**Preuves.** La sonde appelle make_clip avec UserLibraryWalk : le nom devient foule_000_walk et le nom initial n’existe plus.

**Conditions de reproduction.** Générer plusieurs marcheurs avec spec.clips.walk = [UserLibraryWalk].

**Conséquences actuelles et futures.** Action utilisateur renommée globalement, références par nom cassées et animations choisies remplacées sur les membres suivants.

**Correction recommandée.** Conserver l’action partagée en lecture seule et nommer piste/bande, ou copier l’action si nécessaire. Vérifier rig et slot; signaler un clip manquant explicitement.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5–1 jour

**Risque de régression.** Faible.

**Dépendances.** Aucune.

**Critères de validation.** Nom et contenu de l’action source intacts; tous les membres attendus utilisent le bon clip; un clip absent déclenche un diagnostic explicite.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-016 — Les personnages de foule sont orientés à l’opposé du déplacement

**Catégorie.** Foule / coordonnées

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Démontré mathématiquement; convention -Y confirmée dans le code

**Fichiers et lignes.** extension/crowd.py:352–365; extension/animation/skeleton.py:54

**Implémentation et description.** Le modèle déclare son avant en -Y. Pour un cap de zéro vers +X, yaw = -π/2 transforme ce vecteur en -X; l’offset correct est +π/2.

**Cause racine.** Erreur de signe dans la conversion du cap vers la rotation autour de Z.

**Preuves.** Calcul exact : Rz(-π/2) · (0,-1,0) = (-1,0,0), enregistré dans animation_probe.json. La convention -Y est déclarée dans skeleton.FORWARD et confirmée par les outils de vue de face.

**Conditions de reproduction.** Créer une trajectoire rectiligne vers +X et comparer le vecteur avant transformé du corps à sa vitesse.

**Conséquences actuelles et futures.** Selon la convention géométrique déclarée, le personnage est orienté à l’opposé de sa marche; les orientations de discussion sont également inversées.

**Correction recommandée.** Utiliser yaw + π/2 et centraliser la convention avant. Vérifier géométriquement puis visuellement avant de changer les clips existants.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5 jour

**Risque de régression.** Faible; revoir tout clip ayant compensé le signe erroné.

**Dépendances.** Aucune.

**Critères de validation.** Pour les caps 0, π/2, π et -π/2, le produit scalaire avant monde · direction de vitesse doit être positif. Ajouter une inspection sur un vrai corps HumanLoom.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-017 — Deux agents superposés empoisonnent la simulation par NaN

**Catégorie.** Foule / robustesse

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/crowd.py:74–77,183–237; extension/crowd_ui.py:23–26

**Implémentation et description.** Seule la diagonale des distances est protégée. Si deux départs coïncident, diff/dist calcule 0/0 hors diagonale. Les NaN se propagent dans la somme des répulsions. Le Spec ne valide pas globalement cadence, poids, rectangles et nombres finis.

**Cause racine.** Absence de gestion déterministe des coïncidences et de contrat d’entrée.

**Preuves.** Deux membres au départ [0,0], chemin [2,0] et avoidance=True : toutes les positions des deux frames calculées sont NaN.

**Conditions de reproduction.** Faire démarrer deux agents au même point, utiliser une zone ponctuelle ou une spécification dégénérée.

**Conséquences actuelles et futures.** Transformations non finies et rendu indéfini; l’échec peut survenir après suppression de la foule précédente.

**Correction recommandée.** Valider le Spec avant mutation. Définir une direction de séparation stable par identifiants/graine lorsque la distance est nulle, puis vérifier la finitude avant création des courbes.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–2 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-018 sécurise les échecs.

**Critères de validation.** Deux à N départs identiques, cadence nulle, poids nuls/négatifs/NaN et rectangles invalides : résultat fini déterministe ou refus précis sans modifier la scène.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-018 — Remplacement et régénération de foule suppriment les données avant réussite

**Catégorie.** Foule / transaction

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/crowd.py:379–395,449–471; extension/crowd_ui.py:23–28,60–62

**Implémentation et description.** generate(replace=True) supprime la foule avant tirage et simulation. regenerate_member supprime l’ancien corps avant construction du nouveau. Un échec de variant, rig ou écriture laisse des objets partiels et un registre ancien ou absent. _drop_template n’est pas dans un finally.

**Cause racine.** La reconstruction n’utilise ni candidat séparé ni commit avec rollback.

**Preuves.** clear à la ligne 385 précède simulate à la ligne 387; _remove_tree à 466 précède _make_body à 467; le JSON de scène est écrit seulement après construction.

**Conditions de reproduction.** Faire lever une exception dans un applicateur de variant au milieu du traitement, ou fournir un Spec invalide pendant une régénération.

**Conséquences actuelles et futures.** Perte d’anciens personnages et incohérence entre objets, actions et JSON. Retourner CANCELLED ne constitue pas un rollback automatique.

**Correction recommandée.** Valider puis construire dans une collection temporaire, vérifier et échanger seulement sur succès. Journaliser les créations et restaurer l’état initial sur erreur; nettoyer le gabarit en finally.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–5 jours

**Risque de régression.** Élevé : liens partagés, objets enfants, Undo et scènes multiples.

**Dépendances.** Aucune.

**Critères de validation.** Injecter une erreur à chaque membre et variant : anciens objets, actions et JSON restent inchangés; aucun résidu; sélection et collection active restaurées.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-001 — Contrats des vêtements importés incompatibles avec les commandes communes

**Catégorie.** fonctionnel, architecture, robustesse

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Reproduit Blender 5.2 sur objet synthétique conforme au contrat importé

**Fichiers et lignes.** extension/garments.py:498; extension/garments.py:511; extension/garments.py:553; extension/garments.py:655; extension/garments_ui.py:137; extension/garments_ui.py:184

**Implémentation et description.** un import est marqué hl_garment=import_<nom>, mais outfit_of indexe systématiquement GARMENTS[o[MARKER]]; ce registre ne contient que les 19 pièces procédurales. Enregistrer une tenue après import lève donc KeyError. La commande globale d'ajustement appelle aussi update_garment sur ces objets, dont sommets_du_corps=[] : np.array([]) est flottant et ne peut indexer points[used] dans apply_cuts. Les pièces Surface Deform ont pourtant leur propre stratégie d'ajustement.

**Cause racine.** Un unique marqueur hl_garment recouvre des objets dont les contrats diffèrent; les services supposent tous une clé procédurale et une correspondance de sommets non vide.

**Preuves.** integration_probe.json/imported_dispatch : KeyError('import_audit') à outfit_of, IndexError('arrays used as indices must be of integer (or boolean) type') à update. Objet synthétique conforme au schéma importé, pas import de fichier externe dans cette sonde. Lecture fichiers 655,553,511/apply_cuts182 confirme la cause.

**Conditions de reproduction.** importer une chemise valide puis Enregistrer la tenue ou Ajuster les pièces. Les tests actuels séparent imports et tenues, donc ne couvrent pas le flux mixte.

**Conséquences actuelles et futures.** fonctions publiques incompatibles dans le parcours normal; états partiellement ajustés avant erreur si plusieurs pièces; futur ajout de types fragile.

**Correction recommandée.** schéma discriminé kind=procedural/dress/imported, stratégie explicite de sérialisation et de mise à jour; pour importés sauvegarder une référence locale vérifiée et paramètres de liaison, ou les exclure avec message explicite tant qu'ils ne peuvent être restaurés. Valider avant de modifier les pièces.

**Alternatives.** garder deux inventaires et commandes distinctes, avec un orchestrateur de tenue capable d'annoncer les limites.

**Effort estimé.** 2–4 jours

**Risque de régression.** moyenne (tenues existantes)

**Dépendances.** GRM-003 transaction

**Critères de validation.** tenue mixte enregistrée/rechargée ou refusée clairement sans changement; update mixte sans exception, mêmes objets importés et liaison valide.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-002 — Matériaux partagés involontairement entre personnages

**Catégorie.** état, Blender, fonctionnel

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/garments.py:259; extension/garments.py:538; extension/accessories.py:350

**Implémentation et description.** bpy.data.materials.get('HL '+key) or new(...) reprend le même datablock pour chaque personnage, puis écrase Base Color et diffuse_color. Ajouter sur B la même pièce avec une couleur différente recolore A. set_color modifie aussi tous les utilisateurs du matériau.

**Cause racine.** Recherche des matériaux par nom global stable, puis mutation sans copie par propriétaire.

**Preuves.** integration_probe.json/material_independence : original_before=[1,0,0,1], original_after=[0,0,1,1], material_is_shared=true après création de la chemise du second personnage. Le chemin accessoires est statiquement identique.

**Conditions de reproduction.** deux corps, même chemise; couleur rouge sur A puis bleue sur B, comparer identités des matériaux et Base Color de A. Accessoires identiques.

**Conséquences actuelles et futures.** variabilité de foule incohérente, apparence d'un personnage modifiée par un autre; données JSON couleur de A ne décrivent plus son rendu.

**Correction recommandée.** matériau détenu par pièce/personnage avec identifiant de propriétaire, ou copie à la première mutation; cache partagé uniquement pour des matériaux déclarés immuables.

**Alternatives.** partage intentionnel explicite activable. Effort : 0,5–1 jour. Régression : faible à moyenne (mémoire augmente). Dépendance : GRM-009. Validation : modifier B conserve shader, viewport et JSON de A; retrait ne supprime pas matériau utilisateur partagé.

**Effort estimé.** 0,5–1 jour

**Risque de régression.** faible à moyenne (mémoire augmente)

**Dépendances.** GRM-009

**Critères de validation.** modifier B conserve shader, viewport et JSON de A; retrait ne supprime pas matériau utilisateur partagé.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-003 — Opérations de remplacement/import non transactionnelles

**Catégorie.** robustesse, perte de données utilisateur

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/garments.py:505; extension/garments.py:559; extension/garments.py:571; extension/garments.py:642

**Implémentation et description.** apply_outfit détruit toute tenue avant validation de toutes les pièces; update_garment détruit une robe avant reconstruction. L'import crée tous les objets du fichier, ne garde que les MESH dans la liste, supprime seulement le MESH courant s'il échoue puis lève. Aucun rollback des autres MESH déjà créés, objets non MESH (armatures/caméras/lumières), matériaux et objets déjà ajustés. Les échecs ultérieurs de poids/bind ne sont pas nettoyés. La docstring promet « rien n'est laissé à moitié », ce qui est faux pour un fichier multiobjet.

**Cause racine.** Destruction de l’ancien état avant validation/construction complète et absence de journal des datablocks créés par import.

**Preuves.** Lecture garments.py:505–506 supprime avant add;559–562 supprime toute tenue avant liste de construction;642–649 ne supprime que le mesh fautif parmi ceux que _read_objects a déjà tous créés.

**Conditions de reproduction.** BLEND de deux meshes dont le second est trop éloigné, accompagné d'une caméra; ou tenue contenant une pièce valide puis une clé inconnue; ou exception de reconstruction après suppression de robe.

**Conséquences actuelles et futures.** anciens réglages/sculptures/modificateurs/cache perdus, scène polluée malgré CANCELLED; Undo ne remplace pas un rollback fiable après exception.

**Correction recommandée.** prévalidation complète, construire dans une collection temporaire, tenir le différentiel de TOUS datablocks créés, lier/échanger seulement après succès, supprimer les seuls datablocks détenus en rollback. Préserver monde, sélection et actif dans finally.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 3–5 jours; risque de régression moyen

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-001 et GRM-005

**Critères de validation.** injecter une erreur à chaque étape et comparer empreinte scène avant/après; multi-MESH + armature + lumière; aucune suppression de données antérieures.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-004 — Mélange d'espaces local/monde dans les accessoires

**Catégorie.** géométrie, Blender, mathématique

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/accessories.py:187; extension/accessories.py:205; extension/accessories.py:341; extension/accessories.py:376; extension/accessories.py:491; extension/accessories.py:521

**Implémentation et description.** _hand_frame transforme les os par armature.matrix_world et renvoie un repère monde. La branche main de socket_frame le renvoie directement. Pourtant add_accessory applique ensuite body.matrix_world @ frame dans matrix_parent_inverse; la transformation du corps est ainsi appliquée deux fois. Pour le dos, z 0 est monde alors que la bande recherche dans la cage locale; une translation Z suffisante rend la bande vide et argmax échoue. ear_target produit une cible locale comparée à l'origine monde de la main dans pose_phone_ear.

**Cause racine.** Les repères monde des os sont traités comme locaux au corps et transformés de nouveau; les recherches anatomiques mélangent aussi les deux espaces.

**Preuves.** integration_probe.json/accessory_translation : translation corps=[2,0,0], déplacement téléphone=[4,~0,~0] au lieu de[2,0,0]. Transformations monde dans _hand_frame191 puis body.matrix_world appliquée 376.

**Conditions de reproduction.** déplacer le corps de +2 m X avant ajout du téléphone; tester rotation et échelle non uniformes; déplacer de +2 m Z avant sac à dos; pose téléphone sur corps translaté.

**Conséquences actuelles et futures.** objets éloignés de la main, erreurs de pose, crash Python sur un personnage pourtant parfaitement valide; tous les tests accessoires restent proches de l'identité.

**Correction recommandée.** convention explicite par fonction (*_body_local, *_world); fabriquer géométrie et socket dans le repère corps, convertir une fois vers monde, puis une fois en repère de parent os. Convertir toutes les positions de l'optimiseur dans le même repère. Pour normales, employer l'inverse transposée si nécessaire.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 2–3 jours; régression moyenne sur personnages à l'origine

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** tests transforms

**Critères de validation.** invariance par translation/rotation/échelle appliquée et non appliquée, accessoires créés avant/après transformation au même emplacement relatif.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-005 — Cycle de vie du tissu laisse des modifications globales du personnage

**Catégorie.** état, Blender, robustesse

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/cloth_sim.py:58; extension/cloth_sim.py:77; extension/cloth_sim.py:100; extension/garments.py:491; extension/garments.py:505

**Implémentation et description.** activer un tissu mute toutes les clés correctives du corps et de ses enfants avant même le chargement des assets; aucune restauration si _groups ou un socket échoue. disable remet tout à mute=False, sans sauvegarder quels correctifs l'utilisateur avait déjà mutés. remove_garment ne passe jamais par cloth_sim.disable; retirer la dernière robe simulée laisse Collider, lien de collection et correctifs mutés. Reconstruction/remplacement réutilisent cette suppression incomplète.

**Cause racine.** La gestion du mute des correctifs et du Collider est répartie hors du cycle de retrait des vêtements, sans snapshot ni rollback.

**Preuves.** integration_probe.json/cloth_lifecycle :38 correctifs, premier initialement mute=True, après disable tous False; après retrait robe Collider encore présent et 38 correctifs mutés. enable mute avant _groups 77–78.

**Conditions de reproduction.** activer tissu, retirer robe via panneau Vêtements, contrôler key.mute et Collider. Autre cas : muter volontairement une corrective, activer/désactiver tissu; l'état initial est perdu. Échec d'asset simulé après mute.

**Conséquences actuelles et futures.** géométrie articulée dégradée même après suppression du tissu, état utilisateur écrasé, reproduction difficile après sauvegarde. La désactivation systématique des correctifs est un contournement d'un conflit collider non résolu (commentaire reconnaît cause non élucidée et pénétration 138–197 mm avec correctifs); ce comportement doit être exposé à l'utilisateur, pas enfoui dans un backend.

**Correction recommandée.** propriétaire/session de simulation, snapshots des mutes et des liens/modificateurs réellement ajoutés; compteur de pièces actives; cleanup central commun au retrait, remplacement et disable; rollback sur échec; recherche de cause de conflit avec le graphe évalué avant de retirer définitivement le contournement.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 2–4 jours plus diagnostic collider 2–5 jours; risque moyen

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** matrices 0/1/2 robes, échec enable, retrait direct, remplacement tenue, mutes mixtes, save/reopen, aucune mutation résiduelle après dernier retrait.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-007 — Le dégagement Shrinkwrap reprojette toute la pièce et diffère entre aperçu et rendu

**Catégorie.** Blender, algorithmique, rendu, fonctionnel

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/garments.py:349; extension/garments.py:357; extension/garments.py:359; extension/garments.py:532

**Implémentation et description.** wrap_mode='OUTSIDE_SURFACE' projette tous les sommets vers la surface extérieure, contrairement à OUTSIDE, qui préserve les sommets déjà dehors. L'intention annoncée « repousse les sommets qui pénètrent » ne correspond pas au mode choisi. Solidify est avant Shrinkwrap : les deux peaux peuvent être ramenées vers le même offset, compromettant l'épaisseur. Seul show_viewport=False est initialisé ; show_render n'est pas synchronisé comme il l'est dans set_clearance.

**Cause racine.** Le mode OUTSIDE_SURFACE est confondu avec une contrainte unilatérale de dégagement; seul show_viewport est initialisé à False.

**Preuves.** integration_probe.json/shrinkwrap_flags : show_viewport=false,show_render=true,wrap_mode=OUTSIDE_SURFACE. Manuel Blender 5.2 confirme projection des points déjà dehors dans ce mode, contrairement à OUTSIDE. Perte effective d’épaisseur à quantifier.

**Conditions de reproduction.** pièce avec sommets déjà à 10 mm, offset wrap 6 mm, activer dégagement; comparer positions et épaisseur avant/après; comparer vrais graphes VIEWPORT/RENDER au défaut.

**Conséquences actuelles et futures.** vêtements collés davantage au corps, couches comprimées, rendu différent de l'aperçu et coût imprévu.

**Correction recommandée.** tester OUTSIDE et ordre Armature → dégagement → Solidify ; synchroniser explicitement show_viewport/show_render; mesurer distance signée, épaisseur et intersections par couche sur géométrie évaluée.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 1–2 jours; régression moyenne (rendus précédents changent)

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-013 tests

**Critères de validation.** points déjà au-delà de clearance conservés, peau intérieure maintenue dehors, épaisseur respectée, parité aperçu/rendu.

**Références externes.** https://docs.blender.org/manual/en/5.2/modeling/modifiers/deform/shrinkwrap.html

## GRM-008 — Masque de peau couverte devient obsolète après modification de tenue

**Catégorie.** fonctionnel, état, UX

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/garments.py:491; extension/garments.py:559; extension/garments.py:682; extension/garments_ui.py:119

**Implémentation et description.** l'union des sommets couverts est un snapshot calculé uniquement lors de hide_covered_skin(True). Ajouter/retirer/remplacer une pièce n'invalide ni ne recalcule le groupe Masque peau couverte.

**Cause racine.** La couverture peau est calculée uniquement à la commande d’options et n’est pas invalidée par les mutations de tenue.

**Preuves.** Lecture garments.py 491–495/559–562 : aucun appel hide_covered_skin ni invalidation;689–699 écrit le snapshot uniquement à commande explicite.

**Conditions de reproduction.** t-shirt, masquer peau, retirer t-shirt; peau du torse reste masquée. Recharger une tenue différente laisse l'ancienne couverture jusqu'à réapplication manuelle.

**Conséquences actuelles et futures.** trous visibles, dépendance cachée à l'ordre des actions. Le masque modifie aussi la topologie évaluée du corps cible des attaches/shrinkwrap/collisions; cela exige des tests croisés, non couverts actuellement.

**Correction recommandée.** état hide_skin_enabled et recalcul dans le service de transaction de tenue; séparer surface de collision/attache complète et peau visible si le masque affecte les cibles.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 0,5–1,5 jour; régression moyenne pour interactions groom

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** toute combinaison ajout/retrait/tenue/couverture, restauration complète corps nu, groom et colliders encore corrects.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-010 — Ajout/retrait d'accessoire écrase les poses existantes

**Catégorie.** animation, robustesse, UX

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/accessories.py:245; extension/accessories.py:388; extension/accessories.py:402; extension/accessories.py:419; extension/accessories.py:447; extension/accessories.py:480

**Implémentation et description.** _grip appelle apply_grasp puis release_grasp (zéro), sans snapshot des poses utilisateur; _flexion_sign change rotation_mode en XYZ avant toute sauvegarde, puis ne restaure pas le mode; les rotateurs assignent des Euler absolus. L'ajout du parapluie cherche et impose coude/poignet, son retrait finit par reset_hand qui remet même l'épaule à zéro. Aucun mécanisme de restauration de pose préexistante ni couche additive. Plusieurs objets tenus de même main sont autorisés mais se disputent la même préhension.

**Cause racine.** Les sondes et préhensions mutent les os et modes de rotation absolus sans restauration des poses initiales.

**Preuves.** Lecture _grip 249–256 pose puis met les doigts à zéro, _flexion_sign405 change rotation_mode sans le restaurer, remove_accessory398 appelle reset_hand qui met trois os à zéro.

**Conditions de reproduction.** poser bras/épaule/doigts arbitrairement, ajouter puis retirer parapluie/sac; comparer modes et matrices de pose initiaux. Sur rig animé, tester images voisines et action quaternion.

**Conséquences actuelles et futures.** travail d'animation écrasé dans pose courante, orientation modifiée lors d'un simple ajout, réévaluation des FCurves imprévisible si changement rotation_mode. Les tests ne vérifient que retour au zéro.

**Correction recommandée.** commande de pose distincte et explicitement nommée; snapshot mode/quaternion/Euler/matrices avant sondes et restauration finally; préhension additive ou action dédiée, ownership clair de la main, conflits d'accessoires détectés.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 2–4 jours; régression moyenne

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** aller-retour sur pose non neutre et animation, identités de matrices et modes; deux objets même socket refusés ou arbitrés explicitement.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-013 — Plusieurs validations de collision/contact ne prouvent pas leur intitulé

**Catégorie.** tests, documentation, qualité scientifique

**Gravité.** P1

**Confiance.** Très élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** tools/validate_garments.py:100; tools/validate_garments.py:206; tools/validate_garments.py:315; tools/validate_accessories.py:125; tools/validate_groom_collision29.py:40; tools/validate_cloth_sim.py:178; tools/measure_cloth.py:131; tools/measure_cloth_gn.py:152

**Implémentation et description.** G3 vérifie l'ordre de constantes de décalage et >100 indices communs; le calcul gap est une expression morte ... if False else None, aucune intersection de surfaces/couches. G4b affecte ok=True tout en annonçant le critère profondeur « NON atteint »; l'information est textuellement honnête, mais ne doit pas être comptée comme un contrôle réussi. A4 vérifie uniquement distance des bouts d'os à centre poignée <7 cm, pas les surfaces des doigts ni collisions; la docstring prétend pourtant absence d'interpénétration. CONTACT29 mesure profondeur libre et compte guides pénétrants, mais n'asserte aucun seuil de collision : seuls finitude et étirement<5% gouvernent le succès.

**Cause racine.** Plusieurs contrôles vérifient des paramètres/métriques de proximité ou du rejeu de cache au lieu du résultat promis; INFO et PASS sont confondus.

**Preuves.** validate_garments.py 104: gap if False;105 ne vérifie que constantes;206:ok=True malgré profondeur NON atteinte;315–316:INFO perf ok=True même si budget non atteint. validate_accessories125:distance os→centre poignée<7 cm. validate_groom_collision29.py 40:aucun seuil profondeur. validate_cloth_sim178–180:deux run sans cache vidé;measure_cloth.py 131 free_bake_all if False;measure_cloth_gn152 seconde lecture sans purge.

**Conditions de reproduction.** Voir preuve et critères de validation; pas de reproduction runtime additionnelle déclarée.

**Conséquences actuelles et futures.** faux sentiment de couverture, régressions d'intersections acceptées; collision invisible entre points ou hors frames échantillonnées; scores trompeurs.

**Correction recommandée.** séparer STATISTIQUE/INFO/PASS/FAIL; assertions géométriques indépendantes, intersections triangle-triangle et distance signée robuste sur surfaces évaluées (pas seulement sommets), contacts segmentaires groom, frames et transforms couvrants; conservation des exclusions explicitement justifiées. Le seuil de 15 mm tissu est un choix artistique utilisateur, jamais une tolérance physique publiée.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 3–6 jours; risque de régression produit faible, nombreux tests peuvent devenir rouges à juste titre

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-004,007,008,012

**Critères de validation.** injecter un vêtement intersectant et une poignée traversant un doigt; les tests doivent échouer; un critère non atteint n'est jamais compté PASS.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-017 — La simulation actuelle de robe dépasse son seuil accepté de pénétration

**Catégorie.** fonctionnel, physique numérique

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/cloth_sim.py:21; extension/cloth_sim.py:67; extension/garments.py:374; tools/validate_cloth_sim.py:164; CONCEPTION_V4.md:90

**Implémentation et description.** tests/validate_cloth_sim.log, Blender 5.2.0LTS hash fbe 6228777e7, S2b FAIL : défaut/marche, profondeur jupe 16,6 mm contre seuil 15 mm; femme jeune/marche 10,7 mm et corsage 7,7 mm. S1 vingt pièces/morphologies passe, S2a finitude/stabilité passe, S3 reproductibilité bit exacte passe, S4 réouverture aux images 8/20/40 écart 0 passe, S5 opérateurs passe. La mesure historique 9,5 mm du document n'est pas retrouvée sur cet arbre et environnement.

**Cause racine.** Le montage/réglage courant ne couvre pas le contact défaut/marche; la cause numérique précise de la pénétration n’a pas été établie.

**Preuves.** tests/validate_cloth_sim.log : Blender 5.2.0LTS hash fbe 6228777e7, S2b FAIL, défaut/marche jupe 16,6 mm>15 mm;corsage pire 7,7 mm. S1/S2a/S3-rejeu/S4/S5 passent;S4 écarts 0 aux images 8/20/40. Cause du différentiel historique 9,5 mm non établie;durées concurrentes non benchmarks. Le rejeu séquentiel sans autre tâche audit (tests_solo/validate_cloth_sim.log) échoue également sur S2b; les autres S1/S2a/S3/S4/S5 passent, sans que S3 prouve deux recalculs indépendants.

**Conditions de reproduction.** script existant validate_cloth_sim.py, snapshot identique,40 frames, background factory-startup offline threads 2. Le test tourne en parallèle d'autres vérifications; ses durées ne sont pas qualifiées de benchmarks.

**Conséquences actuelles et futures.** critère fonctionnel artistique utilisateur non satisfait, tissu peut traverser les jambes; fonctionnalité expérimentale ne suffit pas à rendre ce défaut acceptable automatiquement.

**Correction recommandée.** isoler première frame/zone de contact, vérifier collider évalué et rayon, contacts de segments/faces et convergence; préserver baseline et ajuster montage/géométrie/solveur sur justification. Ne pas augmenter le seuil pour obtenir vert. Le seuil 15 mm est une tolérance artistique et non une limite biomécanique.

**Alternatives.** désactiver simulation pour plans incompatibles et utiliser pose/retouche explicite, comme limitation transitoire visible. Effort : diagnostic 1–3 jours, correction à estimer après cause; régression moyenne à élevée. Dépendances : GRM-005/012/013/014. Validation : scénario défaut/marche <=15 mm et toute matrice actuelle toujours satisfaite, course/saut ajoutés si annoncés; vraie surface évaluée en rendu et cache relu.

**Effort estimé.** diagnostic 1–3 jours, correction à estimer après cause; régression moyenne à élevée

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-005/012/013/014

**Critères de validation.** scénario défaut/marche <=15 mm et toute matrice actuelle toujours satisfaite, course/saut ajoutés si annoncés; vraie surface évaluée en rendu et cache relu.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## INT-001 — La duplication complète conserve les cibles du personnage original

**Catégorie.** Intégration / Blender / persistance

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/human.py:323; extension/human.py:336; extension/human.py:348; extension/human.py:350; extension/animation/correctives.py:357

**Implémentation et description.** duplicate_human copie récursivement les objets mais ne remappe pas toutes les références internes. Il retargete les pilotes du corps Object et certaines clés des enfants vers body, puis uniquement les modificateurs Armature du corps. Les pilotes de correctifs du Key du corps et du vêtement pointent encore vers l’armature originale; Armature et Shrinkwrap du vêtement copié restent liés à l’original.

**Cause racine.** Copie d’une hiérarchie traitée comme copie d’objets, sans fermeture du graphe de dépendances et sans second passage global de remappage.

**Preuves.** integration_probe.json : copie Humain.001 et HL Rig.001; chemise copiée Armature=HL Rig, Shrinkwrap=Humain; Key du corps copié et de la chemise ont des pilotes visant HL Rig. Les groupes et actions partagés doivent faire l’objet d’une politique explicite.

**Conditions de reproduction.** Créer humain natif, installer squelette, ajouter chemise, duplicate_human; inspecter les pointeurs des modifiers et les IDs des driver targets des Key. Animer ensuite uniquement le rig original pour confirmer les influences croisées.

**Conséquences actuelles et futures.** Personnages présentés comme indépendants déformés par un autre personnage, rendu divergent et suppression de l’original qui casse la copie. La copie existe visuellement, ce qui rend le défaut discret.

**Correction recommandée.** Construire old→new pour tous IDs possédés, puis remapper Object, Key, drivers, contraintes, modifiers, surfaces Curves et pointeurs RNA selon une politique de propriété; conserver séparément les références externes autorisées. Valider le graphe avant de publier la copie et nettoyer les seuls IDs créés en cas d’échec.

**Alternatives.** Utiliser temporairement une duplication via collection préparée avec remappage Blender, puis contrôler les références restantes; ne pas faire un user_remap global qui modifierait les autres personnages.

**Effort estimé.** 3–6 jours

**Risque de régression.** Élevé (rig, yeux, vêtements et animation)

**Dépendances.** Contrat de propriété des datablocks, tests multi-personnages

**Critères de validation.** Changer exclusivement chaque rig, chaque morphologie et chaque matériau; aucune influence sur l’autre. Supprimer original dans copie jetable puis sauvegarder/rouvrir et vérifier zéro pointeur invalide. Tester correctifs, robes, vêtements importés, groom, accessoires et NLA.

**Références externes.** [Blender 5.2, Object / datablocks](https://docs.blender.org/api/5.2/bpy.types.Object.html)

## SCI-002 — Le calibrage anthropométrique prend la pose courante pour une stature

**Catégorie.** Scientifique / fonctionnel

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/measurements.py:45; extension/__init__.py:544; extension/__init__.py:728

**Implémentation et description.** measure() utilise tout le maillage évalué, y compris armature et correctifs de pose. Son étendue sur Z local devient la projection de la silhouette posée. Les opérateurs de stature comparent cette projection à une mesure debout de population et appliquent une échelle uniforme au corps.

**Cause racine.** Absence de séparation entre mesure géométrique évaluée en pose et protocole de stature au repos.

**Preuves.** science_probe.json : humain neutre 1.6383725856430829 m; après rotation X de root à 90°, 0.30572327971458435 m. Pour revenir à la même référence, le facteur calculé est 5.359005003389427. La formule de calibrage est directement présente aux lignes 547 et 731.

**Conditions de reproduction.** Créer humain, skeleton.install; mesurer; tourner root de pi/2; réévaluer; appliquer stature source ou percentile.

**Conséquences actuelles et futures.** Un clic peut agrandir fortement un personnage animé; les écarts à NHANES deviennent sans signification anthropométrique. La mesure de boîte elle-même est correcte pour la projection annoncée; c’est son emploi comme stature sans précondition qui est fautif.

**Correction recommandée.** Ajouter mesure morphologique indépendante de la pose (évaluation temporaire à repos, restaurée transactionnellement, ou copie d’évaluation sans déformation de pose) et étiquette distincte pour l’étendue en pose. Refuser calibrage en présence de rig animé tant que cette séparation n’est pas réalisée. Enregistrer le protocole et les limites de posture A.

**Alternatives.** Voir recommandation.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré

**Dépendances.** Aucune

**Critères de validation.** Même calibrage à plusieurs frames/poses donne même échelle morphologique; pose/action/constraints restaurées exactement après succès et exception; référence repos traitée en unités et parent transformés.

**Références externes.** [NCHS/NHANES, Anthropometry Procedures Manual, mai 2021, §3.4.3](https://stacks.cdc.gov/view/cdc/127207/cdc_127207_DS1.pdf)

## SCI-010 — Les vérifications régionales utilisent des centres non évalués et un échantillon tronqué

**Catégorie.** Qualité des tests / géométrie

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Causes reproduites; faux verdict possible démontré

**Fichiers et lignes.** tools/validate_eyelids_native.py:48; tools/validate_eyelids_native.py:52; tools/build_human_unfold.py:47; extension/geometry_quality.py:53

**Implémentation et description.** Le test paupières calcule les croisements sur cage évaluée mais leurs distances à des centres eye.data.vertices non évalués. Aux âges jeunes, le centre utilisé reste celui de la base adulte. La recherche se limite aussi à sample_triangle_pairs, liste plafonnée aux 200 premières paires. Le constructeur de réparation filtre la tête par z>1.3 m, excluant tout enfant de stature 1.1 m.

**Cause racine.** Des informations de présentation/échantillonnage du diagnostic sont utilisées comme protocole complet de sélection régionale, sans contrat d’espace et d’état évalué.

**Preuves.** science_second_probe.json : âge 0, centre brut gauche z=1.5344361 m, centre évalué z=.9930278 m, écart=.541613 m contre rayon test .03 m. Enfant max_z=1.09399998<1.3. Fixture indépendante : 201 paires réellement détectées, sample 200 et paire[400,401] absente. Le compteur total intersections est exact pour cette fixture; sa liste échantillonnée ne doit pas devenir exhaustive.

**Conditions de reproduction.** Faire varier âge 0 puis comparer centres bruts/évalués; créer 201 croisements disjoints dont le dernier seul dans région cible; exécuter sélection régionale actuelle. Sonde ne prétend pas avoir découvert une collision pédiatrique effective.

**Conséquences actuelles et futures.** Un PASS paupières peut ignorer une orbite jeune entière; réparation/validation peut omettre des croisements situés au-delà de l’échantillon. Les historiques PASS de ces scripts doivent être requalifiés selon leur réel périmètre.

**Correction recommandée.** Utiliser géométrie évaluée des yeux et exprimer corps/yeux dans le même espace. Fournir une API de paires complètes ou un filtre régional avant troncature; ne tronquer que la sortie de rapport. Identifier tête par domaine/repères dimensionnels relatifs à l’âge. Affirmer PASS uniquement sur données effectivement exhaustives pour la région.

**Alternatives.** Voir recommandation.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré : des tests précédemment verts peuvent enfin signaler des défauts

**Dépendances.** SCI-003 et SCI-009 pour intégrer le diagnostic réparé

**Critères de validation.** Fixtures injectant un défaut à proximité de chaque œil pour chaque ancre et transition âge, et >200 paires globales avec défaut régional tardif; chaque défaut doit échouer. Vérification indépendante, pas test miroir du même filtre.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-006 — Le workflow d’import exige de conserver ou réimporter séparément l’armature source

**Catégorie.** Import / fonctionnalité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/import_worker.py:156–175,185,217–222; extension/animation/mapping_ui.py:18–19,35–37; extension/animation/retarget_ui.py:57–65

**Implémentation et description.** Les armatures importées FBX, BVH ou glTF servent aux métadonnées puis tous les nouveaux objets sont supprimés et les datablocks orphelins purgés. La bibliothèque conserve les actions, sans leur référentiel de repos. Le mapping exige une armature source présente dans la scène. Le guide utilisateur décrit cette étape manuelle; c’est une limitation de workflow documentée, pas une perte cachée de fonctionnalité promise.

**Cause racine.** Le stockage des courbes et celui du squelette qui leur donne un sens sont séparés.

**Preuves.** Le worker retire les objets absents de before_objects puis purge les orphelins; seuls hauteur et nombre d’os sont conservés. Le guide utilisateur demande de disposer de l’armature source pour le mapping.

**Conditions de reproduction.** Dans une scène vierge, importer un BVH via la galerie puis tenter le mapping sans importer séparément son armature.

**Conséquences actuelles et futures.** Travail manuel et risque de choisir un squelette homonyme incompatible. Les courbes seules ne permettent pas de reconstruire les matrices de repos.

**Correction recommandée.** Conserver un squelette source minimal par signature, lié à chaque action/slot, et proposer son chargement explicite. À défaut, rendre la nécessité de l’import manuel visible au point de blocage et contrôler sa compatibilité.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–5 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-001, ANI-002 et ANI-028.

**Critères de validation.** Tester le parcours scène vierge → import → choix de la source compatible → application. Deux rigs homonymes de repos différents doivent être distingués.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-007 — Cas dégénérés insuffisamment validés dans le noyau numérique

**Catégorie.** Algorithmique / stabilité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/retarget.py:32–36,80–83,136–147,295–301,325–340,375–395; extension/animation/mapping.py:243–259

**Implémentation et description.** La hauteur du bassin source peut être nulle; une stature nulle, un quaternion nul, une vitesse non positive ou un segment nul ne sont pas rejetés au début. arc_rotations divise par 1 + c avant de traiter les antiparallèles. Une cible IK confondue avec l’épaule ou un pôle aligné n’a pas de repli directionnel suffisamment défini.

**Cause racine.** Les contrats numériques des données sont implicites.

**Preuves.** La division par la hauteur est directe à retarget.py:300; normalized divise par stature. Les vecteurs unitaires IK et de pôle peuvent rester nuls.

**Conditions de reproduction.** Fournir un bassin source à z = 0, un poignet exactement sur l’épaule, un quaternion nul ou un squelette plat.

**Conséquences actuelles et futures.** NaN, rotations arbitraires, avertissements numériques ou exceptions sans diagnostic fonctionnel. Les sources Blender valides courantes réduisent la fréquence, sans supprimer le cas.

**Correction recommandée.** Valider dimensions, finitude, ordre/acyclicité, normes et unités. Retourner erreurs explicites pour géométrie dégénérée; choisir échelle par segments fiables; traiter antiparallèles avant division et conserver pôle précédent ou axe orthogonal déterministe.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Tester squelettes plats/vides, bassin à zéro, bras replié colinéaire, quaternion nul et options invalides; aucun NaN ni mutation partielle.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-009 — ARKit perd les mouvements oculaires indépendants et surestime leur couverture

**Catégorie.** Visage / conformité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/face.py:53–56,81–98,120–126,232–233

**Implémentation et description.** Les huit coefficients du regard sont ramenés à un yaw/pitch commun. Une convergence bilatérale s’annule. Ils sont pourtant tous classés comme couverts par des os, avec un poids de 1 dans le score.

**Cause racine.** Le modèle de pose à deux angles ne peut pas exprimer tous les mouvements annoncés; le score repose sur la présence de noms.

**Preuves.** arkit_to_pose({eyeLookInLeft: 1, eyeLookInRight: 1}) retourne _gaze = [0, 0]. La documentation Apple distingue les mouvements de chaque œil.

**Conditions de reproduction.** Fournir une convergence bilatérale ou un mouvement vertical d’un seul œil.

**Conséquences actuelles et futures.** Expression du regard incorrecte et métrique de compatibilité trompeuse; pas une erreur de la documentation Apple.

**Correction recommandée.** Exprimer yaw et pitch par œil, ou un modèle incluant la vergence avec limites explicites. Publier une couverture par capacité testée plutôt qu’une pondération non calibrée.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Activer séparément les huit coefficients, puis tester convergence et divergence bilatérales; comparer les axes des os aux résultats attendus. Marquer les capacités absentes comme approximatives ou non couvertes.

**Références externes.** Apple, ARFaceAnchor.BlendShapeLocation, documentation consultée le 25-11-2026 (date de publication non fournie) : https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation

## ANI-010 — La capture et la restauration de pose faciale sont incomplètes

**Catégorie.** Visage / état

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/face.py:181–195,218–235,338–371; extension/animation/skeleton.py:622–641,656–674

**Implémentation et description.** read_pose annonce le regard mais ne l’enregistre pas. L’angle de mâchoire est lu dans rotation_euler[0], même en mode QUATERNION. build_clip restaure cette pose partielle; open_jaw et _gaze_axes imposent XYZ sans restaurer le mode initial. build_clip ne sauvegarde pas non plus le slot de l’action précédente.

**Cause racine.** Une pose artistique partielle est utilisée comme snapshot de travail.

**Preuves.** Aucune branche de read_pose ne lit le regard. previous ne conserve que les actions; la restauration via apply_pose ne restaure ni quaternion, ni modes, ni contraintes.

**Conditions de reproduction.** Orienter les yeux puis créer un clip facial; utiliser une mâchoire animée en quaternion ou une action avec plusieurs slots avant la création.

**Conséquences actuelles et futures.** L’état final peut différer de l’état initial. Des courbes de quaternion peuvent cesser d’agir sur un os passé en mode XYZ; une pose sauvegardée perd le regard.

**Correction recommandée.** Séparer FacePose sérialisable et snapshot complet. Capturer transformations, modes, contraintes, actions et slots, puis restaurer en finally. Extraire l’angle depuis la rotation locale évaluée.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–3 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Comparer avant/après actions, slots, modes, transformations et regard. Vérifier également l’aller-retour sauvegarde/chargement de pose.

**Références externes.** Blender Foundation, API Python 5.2, ActionChannelbag.slot et fcurves, consultée le 25-11-2026 : https://docs.blender.org/api/5.2/bpy.types.ActionChannelbag.html

## ANI-011 — Cuire les formes faciales produit un objet sans UV ni matériaux

**Catégorie.** Export / fidélité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/face.py:259–269,299–305; extension/animation/face_ui.py:124–138

**Implémentation et description.** bake_shapes construit unmesh neuf depuis coordonnées/polygones puis copie groupes de sommets, sans UV, attributs, indices matériaux ni slots matériaux. Le libellé export ne précise pas cette perte.

**Cause racine.** Reconstruction géométrique utilisée au lieu d’une copie de topologie et attributs.

**Preuves.** Le nouveau mesh reçoit from_pydata, shape_key_add et groupes de sommets; aucune copie de uv_layers, materials ou attributes.

**Conditions de reproduction.** Cuire un corps doté d’UV et de son matériau de peau, puis comparer l’objet exporté à la source.

**Conséquences actuelles et futures.** Les formes peuvent rester géométriquement utilisables, mais le personnage perd son apparence et ses données nécessaires au texturage.

**Correction recommandée.** Copier la topologie et les données compatibles du mesh source, remplacer les coordonnées et les clés, puis transférer les attributs évalués nécessaires. Documenter toute limite volontaire.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–2 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Comparer UV, ordre des loops, slots de matériaux, indices de faces et attributs compatibles. Ajouter un rendu et un export glTF avec réimport.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-013 — La pénalité de section n’utilise pas la même quantité au repos et en gradient

**Catégorie.** Correctifs / mathématiques

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/correctives_solver.py:8–12,70–78; tools/rig_solver.py:58–66; tools/rig_metrics.py:17–21

**Implémentation et description.** section_area au carré vaut λ1·λ2, tandis que section_grad utilise e 2 = λ1·λ2 + λ1·λ3 + λ2·λ3. Une tranche d’épaisseur non nulle possède λ3 > 0 : le repos lui-même a alors un résidu et un gradient non nuls. Cette covariance n’est pas non plus une aire de contour polygonal absolue.

**Cause racine.** Un invariant de covariance 3D remplace un produit de deux variances sans adapter la référence de repos.

**Preuves.** Sonde à six points symétriques : référence au carré = 0,4444444; e 2 = 0,5833333; norme du gradient au repos = 0,2484804. Le biais est plus faible pour une tranche presque plane.

**Conditions de reproduction.** Construire une sélection ayant trois variances non nulles; sections = [(selection, section_area(rest))]; appeler section_grad(rest, zeros).

**Conséquences actuelles et futures.** L’optimisation poursuit une quantité différente de celle mesurée. L’importance du biais sur l’asset livré reste à quantifier.

**Correction recommandée.** Utiliser le même invariant au repos et dans le gradient, ou projeter sur un plan puis dériver une aire 2D définie. Vérifier le gradient par différences finies et l’invariance rigide.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré à élevé : les correctifs précalculés doivent être régénérés.

**Dépendances.** ANI-012 protège la régénération.

**Critères de validation.** Gradient nul au repos, accord analytique/différences finies, invariance rotation/translation et comportement connu sous changement d’échelle. Comparer les assets après régénération.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-014 — Le solveur de correctifs ne certifie ni convergence ni validité du résultat

**Catégorie.** Correctifs / robustesse numérique

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/correctives_solver.py:31–43,80–112; extension/animation/correctives.py:237–268,293

**Implémentation et description.** Le solveur exécute 400 itérations Adam à pas empirique et retourne les positions sans critère de convergence, finitude, réduction d’énergie ou absence d’intersections. Une arête de longueur de repos nulle entraîne une division par zéro; un tableau pairs vide a une forme incompatible. Le pseudo-inverse régularisé ne contrôle pas son conditionnement.

**Cause racine.** Un solveur artistique à budget fixe est exposé sans rapport de réussite numérique.

**Preuves.** solve retourne directement x. generate compare des résidus d’encodage sommet par sommet, sans accepter ou refuser la validité géométrique globale.

**Conditions de reproduction.** Tester une arête nulle, une région sans triangles adjacents, des morphologies extrêmes et plusieurs échelles; varier pas et budget.

**Conséquences actuelles et futures.** Cibles potentiellement non finies ou invalides et absence de preuve de convergence. Le comportement dépend de constantes dimensionnées pour des mètres.

**Correction recommandée.** Valider les préconditions et publier énergie, résidus, conditionnement et motif d’arrêt. Borner les déplacements et conserver l’ancien résultat si les critères géométriques échouent.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–5 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-013.

**Critères de validation.** Tester gradients, arêtes nulles, sélection vide et échelles 0,1 / 1 / 10; n’accepter que des résultats finis satisfaisant des critères documentés.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-019 — La régénération individuelle évite des trajectoires recalculées plutôt que les trajectoires figées

**Catégorie.** Foule / cohérence

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/crowd.py:449–471

**Implémentation et description.** simulate(spec, [planned] + others) recalcule les trajectoires de tous les voisins avec le nouveau membre, mais seule la trajectoire du nouveau est écrite. Les voisins réels conservent leurs courbes figées, qui peuvent donc différer de celles utilisées pour l’évitement.

**Cause racine.** Le plan de départ est utilisé à la place de la trajectoire réellement enregistrée dans la scène.

**Preuves.** others est passé à simulate; seul positions[:,0] est consommé par _animate. Les courbes des autres objets ne sont ni lues ni mises à jour.

**Conditions de reproduction.** Régénérer un agent central dans un flux dense; répéter après modification manuelle de la trajectoire d’un voisin.

**Conséquences actuelles et futures.** Le nouveau membre peut traverser les voisins réels tout en ayant évité leurs versions recalculées.

**Correction recommandée.** Échantillonner les trajectoires figées des voisins et les traiter comme obstacles cinématiques pendant le calcul du nouveau membre. Sinon, proposer une régénération collective explicite.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-017.

**Critères de validation.** Les courbes des voisins restent identiques et les distances sont mesurées sur la scène réelle avant/après, y compris après édition manuelle.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-020 — La collection et les identifiants de foule ne sont pas isolés par scène

**Catégorie.** Foule / Blender multi-scènes

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/crowd.py:298–307,379–395,441–446

**Implémentation et description.** La collection est recherchée par un nom global dans bpy.data.collections. Si elle existe dans une autre scène, elle n’est pas liée à la scène courante; des objets peuvent être placés dans la première scène alors que le JSON est enregistré dans la seconde.

**Cause racine.** La propriété de la collection est déduite d’un nom global au lieu d’une relation explicite avec la scène.

**Preuves.** _collection retourne une collection existante sans vérifier son lien à scene.collection. members_of et clear parcourent seulement scene.objects.

**Conditions de reproduction.** Créer une foule en scène A puis une autre en scène B indépendante dans le même fichier.

**Conséquences actuelles et futures.** Foule invisible en B, pollution de A et nettoyage de B incapable de retrouver les objets créés.

**Correction recommandée.** Identifier la collection par UUID de scène/foule et vérifier ses liens. Gérer explicitement les collections partagées.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–2 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Générer et effacer en B doit laisser A inchangée; tester renommage de collection et duplication de scène.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-021 — La garantie de diversité est abandonnée silencieusement après cinquante essais

**Catégorie.** Foule / UX

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/crowd.py:90–101; docs/foule.md:9

**Implémentation et description.** Après cinquante candidats refusés, sample_member retourne tout de même le dernier, même s’il viole min_distance. Des plages constantes ou un espace trop restreint rendent cette contrainte impossible.

**Cause racine.** Le rejet borné n’a pas de résultat explicite indiquant une contrainte non satisfaite.

**Preuves.** Aucun else ni refus après for range(50); le membre est construit dans tous les cas.

**Conditions de reproduction.** Mettre toutes les plages à [constante,constante], count >= 2 et min_distance > 0.

**Conséquences actuelles et futures.** Clones possibles malgré la promesse documentaire. Le coût répète les conversions de vecteurs pour chaque candidat et chaque voisin.

**Correction recommandée.** Distinguer contrainte obligatoire et objectif; retourner un refus ou un avertissement structuré. Précalculer les vecteurs des membres existants.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5–1 jour

**Risque de régression.** Faible.

**Dépendances.** Aucune.

**Critères de validation.** Des plages constantes produisent un refus ou un avertissement, jamais une garantie de diversité fausse; le cas nominal mesure la distance obtenue.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-022 — Génération de foule synchrone et calcul quadratique limitent le passage à l’échelle

**Catégorie.** Performance / UX

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/crowd.py:90–126,203–228,310–349,379–395; extension/crowd_ui.py:12–14,23–26

**Implémentation et description.** La génération autorisée par l’UI jusqu’à 300 personnages et 3000 images s’exécute dans execute, sur le thread principal. La simulation alloue plusieurs tables N² à chaque image; la construction appelle Blender par personnage sans progression ni annulation.

**Cause racine.** Calcul, construction des datablocks et évaluations sont mêlés dans une opération synchrone sans budget.

**Preuves.** Mesure NumPy seule sur 120 images, trois répétitions : médianes pour N = 10/50/150/300 : 0,02524/0,08395/0,34186/1,07609 s. D’autres processus d’audit étaient actifs : charge concurrente non contrôlée, mesure indicative et pas référence isolée. Le benchmark n’inclut ni construction Blender, ni rendu, ni pic mémoire.

**Conditions de reproduction.** Lancer une grande foule depuis l’UI; pour la partie numérique, reprendre animation_probe.py avec 120 images et graine 6.

**Conséquences actuelles et futures.** Interface non réactive et allocations croissantes. Les évaluations du graphe peuvent coûter davantage que la simulation elle-même.

**Correction recommandée.** Ajouter préflight de ressources, étapes modales bornées et annulation transactionnelle. Évaluer hash spatial des voisins, cache des vecteurs de diversité, construction en lots et LOD dès création. Aucun accès bpy depuis un thread.

**Alternatives.** Limiter explicitement l’effectif et documenter ce budget. Un index spatial ajoute du coût d’entretien et peut modifier l’ordre des interactions.

**Effort estimé.** 5–10 jours

**Risque de régression.** Modéré : l’ordre des voisins peut modifier les trajectoires.

**Dépendances.** ANI-018 avant introduction du modal.

**Critères de validation.** Séparer benchmarks numériques et intégration; mesurer p 50/p 95, pic mémoire et annulation sur 10/50/150/300 personnages, en charge contrôlée. Comparer les résultats avant/après sans annoncer de gain non mesuré.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-023 — Le cycle de vie des tâches et aperçus survit aux changements de données

**Catégorie.** Blender / lifecycle

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Risque potentiel étayé par analyse statique

**Fichiers et lignes.** extension/animation/ui.py:228–249,276–279,369–385; extension/animation/retarget_ui.py:216–233,292–300; extension/animation/retarget_bpy.py:118–145

**Implémentation et description.** unregister ne désenregistre pas les timers poll_import et poll_thumbnails et ne signale pas l’annulation des workers. Preview conserve une référence RNA au rig jusqu’à STOP, sans traitement des changements de fichier ou d’Undo. La suppression du rig invalide cette référence.

**Cause racine.** États globaux et tâches sans propriétaire de cycle de vie ni lien à la scène/session.

**Preuves.** Timers enregistrés sans timers.unregister correspondant. Preview.saved conserve le rig et des noms d’os, ensuite utilisés directement.

**Conditions de reproduction.** Lancer import ou vignettes puis désactiver l’extension; lancer un aperçu puis ouvrir un fichier, supprimer le rig ou faire Undo avant STOP.

**Conséquences actuelles et futures.** Callbacks après désenregistrement, aperçu non restaurable, worker encore actif et messages obsolètes. Aucun crash n’a été provoqué; le risque de références invalides est documenté par Blender.

**Correction recommandée.** Gérer les jobs avec annulation et jetons de version, retirer les timers avant unregister, terminer les aperçus avant load/undo et vérifier la validité des IDs à chaque étape.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Désactivation et changement de fichier pendant chaque étape : aucune exception de callback, aucun timer orphelin et restauration ou annulation explicite.

**Références externes.** Blender Foundation, API5.2, Troubleshooting Errors & Crashes, consultée 25-11-2026 : https://docs.blender.org/api/5.2/info_gotchas_crashes.html

## ANI-024 — La dentition change brutalement et ne représente pas la dentition mixte

**Catégorie.** Anatomie / âges

**Gravité.** P2

**Confiance.** Élevé pour le saut; moyen pour toute interprétation chronologique non promise.

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/dental.py:42–69; extension/data/dental_reference.json:174–199

**Implémentation et description.** Jusqu’au stage 0,5, toutes les dents sont lactéales (20 dents, dimensions antérieures adultes multipliées par 0,8). Juste au-dessus, les 28 dents permanentes et leurs dimensions adultes apparaissent ensemble. Il n’y a ni dentition mixte ni éruption par dent. Ces paramètres sont déclarés artistiques et provisoires.

**Cause racine.** Un interrupteur topologique binaire remplace un processus de remplacement progressif.

**Preuves.** tooth_table sélectionne primary au seuil 0,5 puis choisit une liste globale. L’ADA décrit des éruptions permanentes échelonnées. Le projet n’attribue pas de chronologie clinique validée aux stades intermédiaires.

**Conditions de reproduction.** Comparer les sorties à stage 0,5 et 0,500001; faire varier continûment le stage enfant/adolescent.

**Conséquences actuelles et futures.** Saut du nombre et de la taille des dents; impossibilité de représenter la dentition mixte. Il s’agit d’une limite anatomique et d’une discontinuité fonctionnelle, sans prétendre qu’une garantie clinique existait.

**Correction recommandée.** Exposer un choix de dentition indépendant et explicite, ou ajouter des états par dent avec références d’éruption et dimensions lactéales. Conserver une option adulte sans dents de sagesse comme choix artistique valide.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–7 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Rendre le changement topologique explicite et les états mixtes représentables. Documenter populations, incertitudes et limites; ne pas convertir les stades en âges exacts sans calibration.

**Références externes.** American Dental Association, Permanent Tooth Development, ©2012 : https://www.ada.org/-/media/project/ada-organization/ada/ada-org/files/resources/public-programs/give-kids-a-smile/ada_primary_permanent_toothdev_eng.pdf

## ANI-025 — Le flux local des joues est présenté comme un volume de tissu

**Catégorie.** Science / métriques géométriques

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/face.py:433–470

**Implémentation et description.** smile_metrics somme (déplacement · normale) × aire sur un patch ouvert de rayon 35 mm, avec normales au repos, puis publie joue_volume_net_cm3. C’est un flux normal de premier ordre, pas une mesure exacte de volume de tissu fermé.

**Cause racine.** L’intégrale sur un patch ouvert est interprétée comme une variation de volume sans domaine matériel fermé.

**Preuves.** Le masque local ouvert est défini à 457, le flux à 464 et les noms de volume à 470. Le théorème de divergence nécessite une surface fermée; les faces complémentaires et le mouvement de frontière ne sont pas pris en compte.

**Conditions de reproduction.** Appliquer une translation rigide à un patch dont la normale moyenne est non nulle : le flux peut être non nul alors que le volume matériel reste constant.

**Conséquences actuelles et futures.** Une métrique de déplacement peut être interprétée à tort comme preuve de conservation ou de gonflement du tissu.

**Correction recommandée.** Renommer la sortie comme flux normal intégré et limiter l’interprétation. Si une mesure de conservation est requise, suivre un volume fermé ou un domaine volumique et calculer volume/Jacobien avec invariance rigide.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5 jour pour terminologie; 3–8 jours pour vraie métrique

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Vérifier invariance à translation/rotation et facteur k³ sous mise à l’échelle isotrope. Comparer le proxy à une métrique indépendante avant toute affirmation biomécanique.

**Références externes.** MIT, cours 18.02, notes automne 2021, §18.4–18.5, surface fermée et théorème de divergence : https://math.mit.edu/~poonen/02/notes.pdf

## ANI-026 — Les tests d’animation ne couvrent pas les contrats qui échouent en usage réel

**Catégorie.** Tests / qualité de validation

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** tools/validate_animation_retarget.py:136–150; tools/validate_animation_retarget_library.py:139–140,164–165; tools/validate_face_poses.py:71–82,113; tools/validate_crowd.py:6,75–78

**Implémentation et description.** Les aller-retour partagent le lecteur et les mathématiques du système. Le test de cache varie options/action/mapping mais jamais cible, repos ou contenu. Le test ARKit vérifie seulement le regard vers le haut bilatéral; la foule utilise des clips synthétiques et des départs distincts. La métrique foot_slide exclut les frames à vitesse de glissement élevée, puis une absence d’intervalle vaut zéro dans le test.

**Cause racine.** Tests nominaux autocohérents sans oracle indépendant aux frontières entre composants.

**Preuves.** Les sondes ANI-001, 002, 008, 009, 015 et 017 échouent sur des cas courts absents des assertions existantes. retarget.py:414–427 définit le contact via vitesse sous seuil; validate_animation_retarget_library transforme une liste vide en dérive nulle.

**Conditions de reproduction.** Comparer le banc nominal aux sondes indépendantes et évaluer un pied glissant rapidement près du sol.

**Conséquences actuelles et futures.** Une suite verte peut surestimer compatibilité, fidélité ou robustesse; la métrique de glissement peut produire un faux négatif.

**Correction recommandée.** Ajouter oracle Blender évalué, fixtures multi-personnages/slots/cadences/cache, injections d’erreurs I/O et tests des modes/modal. Définir les contacts du pied indépendamment de la dérive cible, par annotations ou source.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 4–8 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Ajouter les tests avec chaque correction, sans attendre une phase finale.

**Critères de validation.** Chaque bug reproduit doit posséder un test qui échoue sur l’instantané audité et passe après correction. Le composant testé ne doit pas être son unique oracle.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-027 — La déduplication par fichier ignore les options d’import

**Catégorie.** Import / fonctionnel

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/importer.py:118–121,152–156,180–181

**Implémentation et description.** Un fichier est marqué entièrement importé par SHA256 même si name_filter ou limit n’en a chargé qu’une partie. L’import suivant, non filtré, est déclaré inchangé. Une autre cadence ou catégorie ne change pas non plus cette décision.

**Cause racine.** La granularité de la déduplication par fichier ne correspond pas aux options qui limitent ou modifient l’import.

**Preuves.** La présence de code dans imported_sources est testée avant de créer le job avec limit et name_filter. L’état enregistré ne contient pas ces options.

**Conditions de reproduction.** Importer un .blend de dix actions avec limit = 1 puis le réimporter sans limite.

**Conséquences actuelles et futures.** Les neuf actions restantes ne sont pas ajoutées par le flux normal; le rapport annonce inchangé malgré une demande plus complète.

**Correction recommandée.** Mémoriser l’état par action/signature et distinguer fichier inspecté partiellement ou complètement. Permettre de compléter l’import et traiter explicitement les options qui modifient le contenu.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–2 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-004.

**Critères de validation.** Import partiel puis complet : dix actions présentes, aucun doublon. Tester changements de filtre, cadence et catégorie.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-028 — Les référentiels source ne sont pas normalisés uniformément

**Catégorie.** Animation / géométrie

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Risque géométrique démontré statiquement, effet sur fixtures réelles à mesurer

**Fichiers et lignes.** extension/animation/mapping.py:90–98,243–261; extension/animation/retarget.py:198–203,234–258,300

**Implémentation et description.** Le mapping lit têtes et queues dans le repère monde avec matrix_world. rig_from_armature utilise les matrices locales des os sans matrix_world. Les conventions Z haut / -Y avant et les hypothèses d’échelle ne sont pas normalisées dans un contrat commun.

**Cause racine.** Le mapping et le transfert des mouvements ne consomment pas le même référentiel explicite.

**Preuves.** mapping.from_armature applique matrix @ v; retarget.rig_from_armature lit seulement b.matrix_local. Le contrat numérique ne reçoit pas le transform d’objet.

**Conditions de reproduction.** Utiliser une source tournée de 90° au niveau objet ou un FBX portant une orientation dans matrix_world; comparer transfert à la source évaluée.

**Conséquences actuelles et futures.** Appariement géométrique et transfert d’orientation peuvent décrire des repères distincts. La gravité réelle dépend du type de source et doit être mesurée sur fixtures.

**Correction recommandée.** Définir CanonicalRig avec conversion explicite vers le repère canonique, unités et transforms globaux séparés du clip local. Refuser shear ou échelle négative s’ils ne sont pas supportés.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–5 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Tester transformations d’objet, axes et unités sur fixtures FBX, BVH et glTF avec oracle depsgraph. Démontrer les invariances attendues.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-030 — La validation des poids ne transforme pas une différence en échec de processus

**Catégorie.** Tests / industrialisation

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** tools/build_human_rig.py:252–257

**Implémentation et description.** --check affiche si ancres et poids sont identiques, sans lever d’erreur ni retourner un code non nul lorsque la comparaison est fausse.

**Cause racine.** Une comparaison informative peut être prise à tort pour un contrôle bloquant.

**Preuves.** La branche CHECK se termine après print, sans assertion ni sys.exit conditionnel.

**Conditions de reproduction.** Dans une copie temporaire, modifier un poids puis lancer --check et examiner le code de retour.

**Conséquences actuelles et futures.** Une automatisation peut comptabiliser comme réussi un contrôle dont la sortie indique False.

**Correction recommandée.** Retourner le code 1 et un rapport structuré en cas de différence, avec tolérances numériques justifiées et politique de stabilité entre builds Blender.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5 jour

**Risque de régression.** Faible.

**Dépendances.** Aucune.

**Critères de validation.** Fixture identique : code 0. Un poids ou une ancre modifiés : code 1 et diagnostic localisé.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-006 — Ressources de tissu identifiées par nom plutôt que par propriétaire

**Catégorie.** Blender, intégrité scène

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/cloth_sim.py:25; extension/cloth_sim.py:45; extension/cloth_sim.py:80; extension/cloth_sim.py:109

**Implémentation et description.** tout groupe local nommé Cloth Dynamics (Experimental)/Collider est accepté comme natif; toute collection nommée HL Colliders est réutilisée et reçoit hide_render=True; tout modificateur du corps nommé Collider est supposé géré par HumanLoom puis supprimé en disable. Un nom n'est pas une preuve d'origine ni de type. La collection est globale à bpy.data et n'est reliée à la scène que lors de sa création, donc une seconde scène peut réutiliser une collection non liée.

**Cause racine.** Les noms globaux de modificateurs, collections et groupes sont utilisés comme preuve de propriété et de signature.

**Preuves.** Lecture _groups 25–38,_collider_collection45–51,enable 80–88 et disable 110–112. Valeur collection hide_render confirmée par sonde; aucune disparition du corps au rendu démontrée ni affirmée.

**Conditions de reproduction.** créer au préalable une collection HL Colliders contenant des objets utilisateur; ou un modificateur nommé Collider d'un autre type; activer/désactiver le tissu. Deux scènes indépendantes avec robes.

**Conséquences actuelles et futures.** modificateur utilisateur supprimé, collection utilisateur cachée au rendu, interactions entre personnages/scènes et coût collision inutile. Le fait que le corps lui-même soit lié à la collection cachée demande une sonde RENDER pour vérifier sa visibilité : ne pas présenter la disparition du corps comme reproduite.

**Correction recommandée.** marqueurs propriétaire et version d'asset, validation de signature des interfaces, références par pointeur/propriété plutôt que nom seul; collection dédiée par scène ou personnage et unlink du corps au dernier retrait. Ne modifier que les ressources détenues.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 1–2 jours; régression moyenne pour anciennes scènes

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** noms homonymes, deux scènes, liens conservés pour données utilisateur, vraie visibilité RENDER du corps.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-009 — La couleur affichée dans la galerie n'est pas la couleur rendue ni sérialisée

**Catégorie.** UX, cohérence données

**Gravité.** P2

**Confiance.** Très élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/garments_ui.py:232; extension/garments.py:538; extension/garments.py:554

**Implémentation et description.** le widget édite uniquement material.diffuse_color. Avec nœuds activés, le rendu utilise Principled BSDF Base Color, modifié ailleurs par set_color; le JSON params utilisé pour sauvegarder une tenue n'est pas mis à jour par ce widget.

**Cause racine.** Trois sources d’état couleur (diffuse_color, entrée shader et JSON de pièce) sont modifiées par des chemins séparés.

**Preuves.** Lecture garments_ui.py 232 édite material.diffuse_color seul;outfit_of554–555 lit JSON paramètres;Base Color est affecté seulement par set_color545–546 et création.

**Conditions de reproduction.** changer la couleur via galerie, inspecter shader Base Color et outfit_of; enregistrer/recharger. La couleur choisie est perdue, et le matériau peut être partagé (GRM-002).

**Conséquences actuelles et futures.** Limites de domaine, charge ou intégrité de résultat décrites dans la preuve.

**Correction recommandée.** propriété de pièce source unique avec callback explicite passant par set_color, ou lecture de la vraie entrée shader lors de sérialisation et UI adaptée. Exposer alpha seulement s'il est réellement géré.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 0,5–1 jour; régression faible

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-002

**Critères de validation.** interface, viewport matériau, vrai rendu et roundtrip tenue concordent numériquement.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-011 — Budget groom sous-estimé pour les coiffures lisses longues

**Catégorie.** performances, robustesse

**Gravité.** P2

**Confiance.** Très élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/groom.py:191; extension/groom.py:345; extension/groom_fibers.py:15

**Implémentation et description.** le budget initial utilise len(fiber(length,nature)), mais pour SCALP non UPRIGHT et nature<0,35, make_positions remplace l'échantillonnage par steps=max(len(local),int(length/.004)+2). À nature=0 et longueur=0,45 m, fibre compte 12 points, coiffage final 114. L'estimation peut donc être inférieure d'un facteur 9,5 au nombre réel de points; ce rapport est un calcul exact du chemin, pas une mesure de temps ou mémoire.

**Cause racine.** L’estimateur utilise la résolution de la fibre analytique avant le rééchantillonnage plus dense du coiffage.

**Preuves.** groom_probe.json/safe_small_build :20 guides 45 cm/nature 0/variation 0/density 0 produisent 2280 points pour 240estimés, facteur 9,5. Aire mesurée 0,054339 m²; projection arithmétique à densité 8M donne 5,2168M estimés et 49,5595M à résolution réelle. Aucun build dense exécuté; aucun gain mémoire/temps mesuré.

**Conditions de reproduction.** appeler build SCALP nature 0 length 0.45 density près du seuil, comparer budget calculé aux longueurs réellement produites; éviter un cas massif en test initial.

**Conséquences actuelles et futures.** budget 40 M/12 M franchi malgré acceptation, pauses ou OOM selon densité; correction ultérieure appearance utilise max points réel mais arrive trop tard.

**Correction recommandée.** estimer la résolution finale commune avant construction ou construire guides puis calculer budget réel AVANT ajout de l'interpolation/évaluation, avec marge sur surface évaluée, nombre de personnages et facteur de densité; limiter par zone et scène. Conserver la précision de courbure.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 0,5–1 jour; régression faible

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** budget estimé >= points réellement produits pour grille length/nature/style et résolution surfacique; refus sans changement d'ancien groom; mémoire/temps mesurés séparément.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-012 — Domaine numérique physique exposé plus large que le domaine justifié

**Catégorie.** numérique, science, UX

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Risque documenté / domaine non validé

**Fichiers et lignes.** extension/groom.py:234; extension/groom.py:303; extension/groom.py:430; tools/hair_physics22.py:8; docs/groom.md:32

**Implémentation et description.** l'interface accepte Substeps jusqu'à 32, itérations jusqu'à 32768 et toutes fibres/coiffures, alors que le profil intégré et ses cas couverts restent limités. Le manuel 5.2 recommande de rester sous 20 sous-pas à cause d'erreurs d'arrondi dues à l'inverse du carré du pas; augmenter automatiquement ces valeurs ne garantit pas convergence. La documentation du projet décrit honnêtement le caractère expérimental, mais le contrôle de domaine n'est pas dans l'application et les erreurs résiduelles natives ne sont ni lues ni affichées.

**Cause racine.** Les bornes UI exposent un domaine physique large sans garde de domaine ni retour du résidu; le profil historique limité n’est pas repris dans le produit.

**Preuves.** groom.py 234 autorise 32sous-pas; manuel Hair Dynamics 5.2 recommande<20 à cause des erreurs numériques. hair_physics22.py historique valide uniquement 6 cm/8ou 24 points/turn<=.15rad; produit ne reprend pas ces gardes. Documentation groom reconnaît absence de validation générale.

**Conditions de reproduction.** Voir preuve et critères de validation; pas de reproduction runtime additionnelle déclarée.

**Conséquences actuelles et futures.** Limites de domaine, charge ou intégrité de résultat décrites dans la preuve.

**Correction recommandée.** profils validés avec domaine géométrique et tests (longueur, courbure, contact, mouvements), afficher résidu/étirement/racines et avertissement ciblé hors domaine; sous-pas conseillés <=19, expérimentation supérieure explicite; tests de convergence et référence numérique, pas une loi Young→Bendiness improvisée.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 2–5 jours; risque faible à moyen

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** grille taux d'erreur, convergence, collisions, export/replay, tout profil affiché comme validé a les preuves associées.

**Références externes.** [Blender Foundation, Hair Dynamics, manuel 5.2, consulté le 25 novembre 2026](https://docs.blender.org/manual/id/5.2/modeling/geometry_nodes/simulation/hair_dynamics.html); [Miles Macklin, Matthias Müller, Nuttapong Chentanez, XPBD: Position-Based Simulation of Compliant Constrained Dynamics, 10 octobre 2016](https://mmacklin.com/xpbd.pdf) — DOI 10.1145/2994258.2994272

## GRM-014 — Proximité à la normale de face utilisée comme intérieur géométrique sans domaine garanti

**Catégorie.** algorithmique, précision

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Risque documenté / domaine non validé

**Fichiers et lignes.** extension/garments.py:594; extension/garments.py:609; extension/garments.py:614; extension/garments.py:428; tools/validate_cloth_sim.py:123

**Implémentation et description.** (p-nearest_point).dot(nearest_face_normal)<0 est un test local à la face la plus proche, valable dans un voisinage régulier et orienté. Il n'est pas un prédicat d'intérieur général pour maillage ouvert/non-manifold, auto-intersecté, normal incohérente, ou près d'arêtes/concavités. Le corps et les zones d'aisselle peuvent déjà s'auto-intersecter. fit_report ne re-mesure ni les faces traversantes ni le résultat final après projection; le seuil moyen 0,1 m peut masquer quelques sommets très éloignés, et >=20% intérieur est rejeté après avoir déjà modifié l'import.

**Cause racine.** Le signe de la normale locale du triangle le plus proche est assimilé à un prédicat d’intérieur général et sert aussi d’oracle aux tests.

**Preuves.** fit_report606–629 :signe normal nearest face, déplacement puis statut sur statistiques AVANT ajustement;aucune intersection de faces ni mesure après. Même oracle dans principaux tests. groom_probe diagnostic repos 45 cm :2/20 guides>0,5 mm,max 2,536 mm (normales locales,segments<=2 mm,zone racine 2 mm exclue), à traiter comme approximation.

**Conditions de reproduction.** Voir preuve et critères de validation; pas de reproduction runtime additionnelle déclarée.

**Conséquences actuelles et futures.** faux intérieurs/extérieurs, statut ok pour faces traversant le corps, corrections sur mauvais voisin; répétition du même oracle dans code et tests ne valide pas indépendamment sa justesse.

**Correction recommandée.** vérifier topologie et orientation; pseudo-normales d'arête/sommet pour distance signée ou winding number pour surface fermée, intersections et distances segmentaires/facettes; rapport avant/après avec max/quantiles/localisation, seuils dépendant de la fonction de pièce; indéterminé explicite pour surface non qualifiée.

**Alternatives.** maintenir critère rapide comme diagnostic approximatif documenté, validation exacte à la demande. Effort : 3–6 jours; risque moyen, coût supplémentaire à mesurer, conserver mode rapide pour aperçu. Validation : références analytiques sphère/cube concave, maillage ouvert et normals inversées, triangle qui traverse le corps sans sommet intérieur.

**Effort estimé.** 3–6 jours; risque moyen, coût supplémentaire à mesurer, conserver mode rapide pour aperçu

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** références analytiques sphère/cube concave, maillage ouvert et normals inversées, triangle qui traverse le corps sans sommet intérieur.

**Références externes.** [Alec Jacobson, Ladislav Kavan, Olga Sorkine-Hornung, Robust Inside-Outside Segmentation using Generalized Winding Numbers, ACM TOG 32(4), article 33, juillet 2013](https://doi.org/10.1145/2461912.2461916) — DOI 10.1145/2461912.2461916

## GRM-016 — Les API de vêtements manquent de validation d'entrée et de préconditions de mode

**Catégorie.** robustesse, Blender

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/garments.py:291; extension/garments.py:633; extension/garments_ui.py:50; extension/garments_ui.py:90; extension/cloth_ui.py:21; extension/accessories_ui.py:20

**Implémentation et description.** les API acceptent couleur/decalage sans contrôle de finitude ni bornes; paramètres JSON dans scène sont chargés sans validation de schéma/type/topologie. Plusieurs poll ne restreignent pas context.mode=='OBJECT', alors que import/modifier_apply/bmesh et suppression peuvent nécessiter des états précis. Les execute capturent seulement ValueError, parfois RuntimeError; IndexError/KeyError/StopIteration de ressources ou états modifiés exposent des tracebacks et laissent des effets partiels.

**Cause racine.** Validation de paramètres et préconditions de mode dispersées dans UI; les API et données de scène ne sont pas protégées par un contrat uniforme.

**Preuves.** add_garment291–294 convertit offset sans finitude/borne;fit/import et tenues lisent JSON sans schéma;poll vêtement et tissu ne vérifient pas OBJECT;captures UI ValueError seules laissent KeyError/IndexError/StopIteration et états partiels.

**Conditions de reproduction.** décalage NaN via API, tenue JSON altérée, contexte Edit Mode au moment import/update/cloth, modificateur renommé. L'UI limite certaines entrées mais les operators Python, données .blend et presets contournent ces bornes.

**Conséquences actuelles et futures.** Limites de domaine, charge ou intégrité de résultat décrites dans la preuve.

**Correction recommandée.** dataclasses/schémas validés et garde topologie au niveau domaine, poll explicite et messages, temp_override lorsque pertinent; exceptions typées backend et rollback avant traduction UI; ne jamais masquer une exception inattendue par un fallback « succès ».

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 1–3 jours; risque faible à moyen

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-003

**Critères de validation.** suite entrées invalides/types/NaN/inf/modes/datablocks partagés ou non éditables sans mutation de scène.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-018 — Le tissu conserve des sous-groupes liés à l'installation Blender locale

**Catégorie.** Blender, distribution, portabilité

**Gravité.** P2

**Confiance.** Très élevé

**Statut de validation.** Structure reproduite Blender 5.2; rupture sur autre machine non testée

**Fichiers et lignes.** extension/cloth_sim.py:25; extension/cloth_sim.py:78; extension/groom.py:36

**Implémentation et description.** cloth_dependencies_probe.py/json/log, exécution isolée Blender 5.2.0LTS threads 2, après activation d'une robe : racines Cloth Dynamics/Collider locales, mais deux groupes descendants restent liés. Edge Length référence C:/Program Files/Blender Foundation/Blender 5.2/5.2/datafiles/assets/nœuds/geometry_nodes_essentials.blend et Curve Segment référence procedural_hair_node_assets.blend au même emplacement. Le parcours inspecte récursivement les vrais node_tree.library, pas seulement la présence générale d'une bibliothèque dans bpy.data.

**Cause racine.** Append link=False ne rend pas nécessairement locaux les sous-groupes liés à d’autres bibliothèques; le parcours récursif de localité utilisé pour groom n’est pas appliqué au tissu.

**Preuves.** cloth_dependencies_probe.json : fermeture transitive Cloth Dynamics/Collider contient deux groupes liés, Edge Length à geometry_nodes_essentials.blend et Curve Segment à procedural_hair_node_assets.blend, chemins absolus C:/Program Files/Blender Foundation/Blender 5.2/5.2/datafiles/assets/nœuds/. Racines locales. Rupture sur autre installation non exécutée.

**Conditions de reproduction.** créer corps et rig, robe_mi_longue, cloth_sim.enable, parcourir node_tree des modificateurs Tissu et Collider; script fourni. Aucun fichier d'installation n'est retiré ni renommé pendant l'audit.

**Conséquences actuelles et futures.** portabilité non garantie si chemin d'installation/OS change ou assets changent de version; la promesse « groupes locaux » est incomplète. Une réouverture sur la même machine ne prouve pas l'autonomie du fichier.

**Correction recommandée.** rendre récursivement locaux les groupes descendants avec mémo par pointeur, puis valider absence de liens externes dans la fermeture transitive des deux modificateurs; versionner/hash des assets natifs utilisés.

**Alternatives.** re-résolution contrôlée des bibliothèques depuis Blender courant avec vérification stricte de version/signature, moins autonome. Effort :0,5–1 jour; risque de régression faible à moyen, taille fichier augmente. Dépendances :GRM-006. Validation : fermeture transitive sans bibliothèque; save/reopen sur deuxième installation d'un chemin différent ou machine de test, positions/cache conservés. Ne jamais renommer l'installation utilisateur pour ce test.

**Effort estimé.** À estimer après diagnostic

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** fermeture transitive sans bibliothèque; save/reopen sur deuxième installation d'un chemin différent ou machine de test, positions/cache conservés. Ne jamais renommer l'installation utilisateur pour ce test.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-019 — Le matériau groom ne prend en charge que Cycles sans indication dans l'interface

**Catégorie.** Blender, compatibilité rendu, UX

**Gravité.** P2

**Confiance.** Très élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/groom.py:266; extension/groom.py:269; extension/groom.py:600; tools/render_groom25.py:26; tools/render_groom28.py:18

**Implémentation et description.** le seul shader créé est ShaderNodeBsdfHairPrincipled. Le [manuel EEVEE5.2, Supported Nodes](https://docs.blender.org/manual/en/5.2/render/eevee/limitations/nodes_support.html) le classe explicitement non pris en charge; le [manuel Principled Hair 5.2](https://docs.blender.org/manual/pt/5.2/render/shader_nodes/shader/hair_principled.html) l'annonce spécifique à Cycles. Tous les rendus groom inspectés forcent Cycles; ils ne valident donc pas EEVEE ou Material Preview. Le panneau ne signale pas ce domaine de rendu.

**Cause racine.** Le matériau groom ne contient que le shader Principled Hair propre à Cycles; aucun adaptateur ni diagnostic de moteur n’est fourni.

**Preuves.** groom.py 269 crée uniquement ShaderNodeBsdfHairPrincipled; manuel 5.2 Supported Nodes EEVEE le classe Not supported et HairPrincipled annonce Cycles Only. Tous rendus groom lus forcent Cycles. Image EEVEE non exécutée ni apparence supposée.

**Conditions de reproduction.** créer groom dans scène EEVEE puis vraie image rendue et Material Preview; comparer à Cycles sous même lumière en tenant compte de modèles différents. L'apparence exacte de l'échec reste à observer et n'est pas inventée ici.

**Conséquences actuelles et futures.** rendu groom non pris en charge dans un moteur courant de Blender, incompréhension sur densité/couleur; aucune identité inter-moteurs ne peut être promise.

**Correction recommandée.** soit afficher clairement Cycles requis dans UI/docs et avertir lors création/usage EEVEE, soit fournir matériau d'aperçu/dérivé compatible avec ses propres limites. Ne pas changer silencieusement le moteur de la scène utilisateur.

**Alternatives.** matériau artistique Principled BSDF pour aperçu, matériau Hair pour Cycles via stratégie contrôlée. Effort :0,5jour pour indication;1–3jours pour aperçu+tests; risque faible, précision apparence inter-moteurs différente par nature. Dépendances :GRM-009 pour source état couleur. Validation : cas EEVEE/MaterialPreview/Cycles publiés avec limite claire, aucun changement de scène non sollicité.

**Effort estimé.** À estimer après diagnostic

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** cas EEVEE/MaterialPreview/Cycles publiés avec limite claire, aucun changement de scène non sollicité.

**Références externes.** https://docs.blender.org/manual/en/5.2/render/eevee/limitations/nodes_support.html; https://docs.blender.org/manual/pt/5.2/render/shader_nodes/shader/hair_principled.html

## INT-002 — Le garde d’unicité UUID ignore les remplacements à nombre d’objets constant

**Catégorie.** Gestion des identifiants / état

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par appel du handler Blender 5.2

**Fichiers et lignes.** extension/human.py:441; extension/human.py:460

**Implémentation et description.** Le handler ne recherche les UUID dupliqués que si len(bpy.data.objects) change. Suppression d’un objet et duplication d’un corps avant la prochaine passe, ou chargement d’un fichier avec même nombre d’objets, conservent le compte et peuvent conserver des UUID égaux.

**Cause racine.** Le cardinal d’une collection est utilisé comme version de son contenu.

**Preuves.** integration_probe.json uuid_same_count_replacement : same_count=true et same_uuid_after_handler=true. ensure_unique_uuid corrige lorsqu’appelé directement; son activation conditionnelle est fautive.

**Conditions de reproduction.** Fixer le compteur sur l’état courant, supprimer un objet, copier un corps et lier la copie, appeler _on_depsgraph; les deux UUID restent identiques.

**Conséquences actuelles et futures.** Identifiants annoncés uniques non garantis, caches ou futures relations UUID ambiguës. Aucune corruption de géométrie établie par ce seul défaut.

**Correction recommandée.** Réparer à load_post et undo_post; inspecter les updates pertinents ou une empreinte de membres, avec programmation différée bornée. Réserver un identifiant nouveau dans l’opérateur de duplication et vérifier lors des opérations qui en dépendent.

**Alternatives.** Scanner seulement les corps et non tous les objets, avec throttle mesuré.

**Effort estimé.** 0.5–1.5 jours

**Risque de régression.** Modéré (Undo et fichiers liés)

**Dépendances.** Politique d’identité des overrides et objets liés

**Critères de validation.** Même cardinal, chargement autre fichier, Undo/Redo et duplication liée; unicité déterministe, aucun remplacement d’ID du premier personnage sans raison.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## INT-003 — L’animation des paramètres par la façade cesse sans l’extension

**Catégorie.** Blender / portabilité des scènes

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par sauvegarde et réouverture dans processus distinct

**Fichiers et lignes.** extension/human.py:203; tools/validate_human_native.py:135; tools/validate_human_native.py:214

**Implémentation et description.** Les entrées Geometry Nodes sont natives et les valeurs statiques portables. Mais les courbes ajoutées via l’interface façade ciblent humanloom.shoulders etc., chemin RNA absent lorsque l’extension est désactivée. La validation actuelle de réouverture compare uniquement un état statique après animation_data_clear.

**Cause racine.** Confusion entre portabilité du graphe natif et portabilité des chemins d’animation d’une propriété enregistrée par Python.

**Preuves.** portability_probe.json : mouvement attendu de 14.000013 mm sur 1→11, mouvement rouvert sans extension 0 mm, erreur frame 11=14.000013 mm; has_facade=false, addon_loaded=false, returncode=0.

**Conditions de reproduction.** Insérer deux clés sur humanloom.shoulders, sauvegarder à frame 1; rouvrir --factory-startup sans enregistrer extension; comparer frame 11.

**Conséquences actuelles et futures.** Scène géométriquement lisible mais animation morphologique silencieusement figée sur poste de rendu dépourvu d’extension. Les actions osseuses ordinaires ne sont pas invalidées par ce constat.

**Correction recommandée.** Proposer cuisson/migration des FCurves de façade vers chemins natifs de sockets stables pour livraison, ou rendre l’extension explicitement nécessaire à ces animations. Ne pas prétendre que la persistance statique prouve la lecture animée. Éviter doubles courbes en compétition.

**Alternatives.** Clés directement sur le modificateur, en conservant façade UI comme lecture/écriture; exporter une copie de livraison cuite.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré à élevé (actions, NLA et interpolation)

**Dépendances.** Identifiants de sockets et SCI-006

**Critères de validation.** Save/reopen sans extension à plusieurs frames/subframes; égalité des coordonnées et de l’interpolation, y compris NLA et drivers. Vérifier les deux versions du contrat de fichier.

**Références externes.** [Blender 5.2 API FCurve](https://docs.blender.org/api/5.2/bpy.types.FCurve.html)

## INT-004 — Le lanceur de tests peut sortir avec succès malgré de nouveaux échecs

**Catégorie.** Tests / industrialisation

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré statiquement; fonctions de comparaison vérifiables sans Blender

**Fichiers et lignes.** tools/run_tests.py:143; tools/run_tests.py:177; tools/run_tests.py:194; tools/run_tests.py:227; tools/run_tests.py:230; tools/validate_install.py:16

**Implémentation et description.** Le code de sortie final dépend seulement des régressions par rapport aux tests déjà OK dans une baseline. Un nouveau test échoué ou l’absence du fichier baseline laisse regressions vide et le processus finit avec code 0. validate_install est en outre découvert avec les scripts Blender alors que son contrat est Python ordinaire avec dossier en argv[1]. Le retry fichier/dossier confond défaut du test et défaut de préparation.

**Cause racine.** Contrat historique de comparaison aux anciennes preuves utilisé comme verdict de qualité général; registre de contrats incomplet.

**Preuves.** compare : nouveaux_tests séparé de regressions, branche absence de référence=>{}; sys.exit(1 if report.get('regressions') else 0). validate_install.py:1,16-18 attend sys.argv[1], mais la commande assemblée reçoit argv de Blender et aucun contrat dédié.

**Conditions de reproduction.** Appeler compare avec baseline vide et nouveau statut ÉCHEC; aucune régression. Exécuter sans baseline valide dans un clone contenant un nouveau test qui échoue. Ne pas exécuter validate_install avec argv Blender sur l’environnement utilisateur.

**Conséquences actuelles et futures.** Une automatisation peut afficher vert alors que les nouvelles fonctions échouent. Les assertions présentes ne suffisent pas si leur résultat n’est pas bloquant.

**Correction recommandée.** Séparer exécution, qualification et comparaison; tout échec de test requis doit rendre exit!=0. Déclarer pour chaque test runtime Python/Blender, arguments, entrées, sorties, timeout, statut obligatoire/historique. JUnit ou JSON de résultats final avec statut infrastructure distinct.

**Alternatives.** Conserver mode --compare-only explicitement nommé, ajouter mode --strict par défaut pour livraison.

**Effort estimé.** 1–3 jours

**Risque de régression.** Faible (changement du sens du code de sortie à annoncer)

**Dépendances.** Fixtures minimales versionnées et séparation historique/produit

**Critères de validation.** Cas baseline absente, test nouveau KO, test disparu requis, ignoré et timeout : verdict non vert; suite sélectionnée entièrement verte=>0. validate_install lancé avec Python sur copie/config temporaire seulement.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## INT-005 — La documentation d’entrée décrit une génération et un périmètre obsolètes

**Catégorie.** Documentation / distribution / UX

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Comparaison directe documentation-code

**Fichiers et lignes.** README.md:3; README.md:9; README.md:57; CLAUDE.md:35; FEATURE_STATUS.md:3; docs/guide-utilisateur.md:65; extension/human.py:26; extension/blender_manifest.toml:3; extension/animation/derive.py:80; extension/crowd.py:499

**Implémentation et description.** README annonce schéma 9, extension/data/realistic.blend et rig non livré; runtime crée schéma 10 depuis human_nodes/human_eyes et fournit rig, dents, retargeting, foule, vêtements et tissu. Plusieurs limitations du guide vêtements/téléphone sont périmées. La version 0.15.2 est identique après de nombreuses évolutions fonctionnelles. Des contrats internes sont aussi périmés : feather est accepté mais non utilisé dans derive.layer; une docstring LOD évoque restore_lod absent du module, alors que la voie documentée est la régénération.

**Cause racine.** Documents historiques et état du produit courant mélangés, sans autorité de version ni vérification automatique des ressources livrées.

**Preuves.** Asset realistic absent de extension/data et présent sous tools/data; body SCHEMA_VERSION=10, 77 sockets et 7053 nœuds mesurés. Git f 621bcf comporte correctifs rig et historique récent fonctionnalités. Build package 0.15.2 comprend moteur natif.

**Conditions de reproduction.** Suivre README depuis archive : rechercher asset indiqué et statut rig, comparer création du menu et manifeste.

**Conséquences actuelles et futures.** Mauvaise installation/reprise, attentes faussées et tests historiques pris pour validation actuelle. Les nouvelles fonctionnalités sont difficiles à découvrir; provenance des états mal traçable.

**Correction recommandée.** Un README courant et guide alignés sur manifeste/contrats; déplacer ou marquer explicitement les états historiques avec commit/version. Générer inventaire ressources/sockets/opérateurs lors de release. Versionner changements fonctionnels et schéma de données indépendamment.

**Alternatives.** Un fichier état produit généré lié depuis chaque document historique.

**Effort estimé.** 1–2 jours puis discipline de release

**Risque de régression.** Faible

**Dépendances.** Décision de périmètre officiellement supporté

**Critères de validation.** Installation depuis archive sans tools; chaque chemin README existe; statut rig/face/foule/vêtements correct; liens/versions contrôlés automatiquement.

**Références externes.** [Blender 5.2, création des extensions](https://docs.blender.org/manual/en/5.2/advanced/extensions/getting_started.html)

## INT-007 — La reconstruction des assets n’a pas de pipeline unique retraçant toutes les étapes

**Catégorie.** Architecture / reproductibilité / industrialisation

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par organisation et contrats de construction; reconstruction intégrale non exécutée

**Fichiers et lignes.** tools/build_human_nodes.py:1; tools/build_human_unfold.py:1; tools/build_face_layers.py:1; tools/build_face_expr.py:1; tools/build_face_smile.py:1; tools/build_human_sockets.py:1; tools/build_human_eyes.py:1

**Implémentation et description.** Le produit dépend d’un graphe binaire enrichi successivement par divers scripts, de JSON sockets et de NPZ rig; le constructeur de base seul ne reproduit pas les 77 sockets et toutes les couches livrées. Aucun orchestrateur de construction versionné avec ordre, paramètres, empreintes d’entrées et sorties attendues n’est identifié. Plusieurs outils dérivent de références historiques locales.

**Cause racine.** Pipeline d’expérimentation incrémentale devenu chaîne de fabrication sans manifeste de fabrication du produit courant.

**Preuves.** Constructeurs acceptent source/sortie pour certains, écrivent directement assets pour d’autres; build_human_nodes décrit uniquement géométrie/base, scripts visage et dépliage ajoutent couches/sockets ensuite; tools/data/realistic.blend est une entrée binaire substantielle. La présence de scripts ne prouve pas la reproductibilité de l’état livré.

**Conditions de reproduction.** Sur clone neuf sans validation/, tenter de retrouver une seule commande documentée produisant tous assets de extension/data avec les mêmes contrôles et critères numériques. Le build de l’archive réussit mais empaquette simplement les assets existants.

**Conséquences actuelles et futures.** Refaire un asset peut perdre des couches récentes, casser indices/poids/sockets et rendre la correction suivante difficile à livrer. Dépendance à connaissance implicite de l’agent précédent.

**Correction recommandée.** Manifeste de build avec DAG des étapes, paramètres et sources autorisées; écritures dans staging, validateurs intermédiaires, comparaison numérique au golden puis promotion atomique. Empreintes/topologie/version dans assets, pas besoin d’obtenir des blend octet-identiques si IDs/order varient sans effet.

**Alternatives.** Conserver assets binaires comme source d’autorité avec migrations explicites, mais documenter alors provenance, garanties et opérations supportées plutôt que promettre régénération complète.

**Effort estimé.** 4–8 jours hors données externes manquantes

**Risque de régression.** Modéré

**Dépendances.** SCI-004 et correction du constructeur dépliage, décisions de provenance

**Critères de validation.** Clone neuf, Blender 5.2 spécifié, commande unique offline vers staging; sockets/poids/topologie concordants, erreurs numériques bornées, aucun accès nécessaire à validation privée non déclarée.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## INT-008 — La création échouée laisse un corps partiellement initialisé dans la scène

**Catégorie.** Robustesse / transactions Blender

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par injection de panne isolée Blender 5.2

**Fichiers et lignes.** extension/human.py:272; extension/human.py:290; extension/human.py:397

**Implémentation et description.** Le corps est lié et marqué is_human avant le chargement des yeux et du relief. Une erreur lors de cette seconde phase est signalée mais aucun rollback des IDs déjà créés ne suit.

**Cause racine.** Publication progressive des datablocks avant validation de toutes les ressources requises.

**Preuves.** failure_probe.json : EYES_PATH remplacé uniquement en mémoire par chemin inexistant; opérateur signale erreur et un objet Humain reste dans la scène, human.is_native vrai sans yeux. Aucun asset du plugin modifié.

**Conditions de reproduction.** Dans processus jetable, enregistrer extension; injecter chemin des yeux absent puis appeler humanloom.create et comparer inventaire objets avant/après.

**Conséquences actuelles et futures.** Personnage incomplet traité comme valide, répétitions qui accumulent des objets et ressources; pas de dommage à des objets préexistants démontré.

**Correction recommandée.** Valider ressources et schémas avant liaison publique; suivre IDs créés dans une transaction, les retirer uniquement en cas de panne; publier marqueur valide après corps+yeux+relief entièrement construits.

**Alternatives.** Staging collection invisible puis promotion, en nettoyant les seuls IDs possédés si validation échoue.

**Effort estimé.** 1–2 jours

**Risque de régression.** Modéré

**Dépendances.** Politique de propriété des datablocks

**Critères de validation.** Panne à chaque étape, inventaire et état préexistant identiques après erreur; succès crée un corps complet; aucune purge globale.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-001 — Les formats de personnage et de mesure omettent les commandes faciales natives

**Catégorie.** Persistance / reproductibilité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/character_presets.py:41; extension/character_presets.py:76; extension/character_presets.py:97; extension/measurements.py:119; extension/proportions.py:72

**Implémentation et description.** Le registre CONTROLS/NATIVE_CONTROLS inclut les réglages de modélisation mais omet FACE_COMMANDS. Le format personnage refuse les clés faciales comme inconnues; capture ne les exporte pas. Le rapport de mesure ne donne pas non plus ces commandes, bien qu’elles changent les distances faciales et la géométrie.

**Cause racine.** Le contrat de sérialisation du schéma 9 a été conservé après ajout des sockets schéma 10 et des expressions.

**Preuves.** science_probe.json : smile_duchenne socket présent, exported=false; valeur 0.8 capturée puis réimportée après mise à zéro reste 0.0. Ceci ne prouve pas une promesse de sauvegarde du rig : il s’agit bien d’une limite de portée des préréglages de modélisation.

**Conditions de reproduction.** Créer un humain natif, smile_duchenne=.8, capture, remettre sourire=0 puis apply(payload).

**Conséquences actuelles et futures.** Une apparence expressive ne peut pas être reconstruite depuis ces JSON; un rapport numérique facial manque de paramètres déterminants. Le .blend peut conserver l’état : aucune perte .blend démontrée.

**Correction recommandée.** Versionner les formats, décrire leur périmètre explicitement dans UI/docs; offrir un champ facial_commands distinct, facultatif et borné selon sockets. Rapports : inclure tous les inputs, pose/frame et modifiers influents. Ne pas mélanger rotation mâchoire pilotée et commande dérivée mouth_open.

**Alternatives.** Voir recommandation.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré

**Dépendances.** Contrat de paramètres natifs, interaction avec état d’animation

**Critères de validation.** Aller-retour de chaque commande sans rig, puis avec rig et paupières pilotées; rétrolecture version 1; comparaison géométrique et mesures après restauration.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-003 — Le contrôle d’intersection des yeux disparaît après installation du rig

**Catégorie.** Blender / validation géométrique

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/geometry_quality.py:113; extension/animation/skeleton.py:351; extension/human.py:193

**Implémentation et description.** eye_fit() recherche les yeux uniquement parmi body.children, avec un critère de clés de forme. skeleton.attach_eyes() les reparente aux os de l’armature. Le rapport retourne alors no_separate_eyes alors que les pointeurs eye_left/right sont valides.

**Cause racine.** Le diagnostic conserve l’ancienne représentation de la hiérarchie au lieu du contrat de pointeurs natifs.

**Preuves.** science_probe.json : deux yeux avant rig; zéro enfant direct après rig; eye_fit={status:no_separate_eyes, eyes:[]}.

**Conditions de reproduction.** Créer humain puis skeleton.install et geometry_quality.eye_fit(body, context).

**Conséquences actuelles et futures.** Angles du regard/pose du crâne non couverts; faux sentiment d’absence de géométrie oculaire et contrôle omis précisément sur le personnage animé.

**Correction recommandée.** Pour humain natif utiliser humanloom.eye_left/right ou skeleton.eyes_of; vérifier type, pointeur doublonné et transformation évaluée. Conserver détection hiérarchique uniquement pour ancien format avec statut explicite.

**Alternatives.** Voir recommandation.

**Effort estimé.** 0.5–1 jour

**Risque de régression.** Faible

**Dépendances.** Aucune

**Critères de validation.** Rapport avec deux yeux avant/après installation et retrait rig, regard extrême, objet renommé et sauvegarde/rechargement.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-004 — Le compilateur des expressions échoue sur une addition constante avec zéro

**Catégorie.** Algorithmique / outillage de construction

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par extraction AST dans Blender 5.2

**Fichiers et lignes.** tools/build_human_nodes.py:135; tools/build_human_nodes.py:148; tools/build_human_nodes.py:156

**Implémentation et description.** La simplification des deux constantes construit un dictionnaire contenant les quatre résultats arithmétiques avant de choisir l’opération. Python calcule a/b même si l’expression à compiler est a+b, a-b ou a*b. Tout second opérande nul cause ZeroDivisionError. De plus, tout appel autre que abs/max est interprété comme min sans liste blanche.

**Cause racine.** Dispatch par valeurs déjà évaluées; validation incomplète de l’AST.

**Preuves.** science_probe.json : compile_expression(ast.parse(1+0),{}) -> ZeroDivisionError ligne 148; 1+2 ->3. Le fichier de construction n’a pas été exécuté : seule la fonction pure extraite est testée. Aucun défaut du .blend livré n’en est déduit.

**Conditions de reproduction.** Exécuter la fonction extraite sur 1+0, 1*0, abs(-2), puis appel non supporté.

**Conséquences actuelles et futures.** Une évolution légitime d’expression peut empêcher le build; une fonction non supportée peut être compilée avec une autre signification.

**Correction recommandée.** Dispatch par opérateurs/fonctions non exécutés (operator.add/sub/mul/truediv), n’évaluer que celui sélectionné; autoriser explicitement abs/min/max avec arité valide; rejeter toute autre construction.

**Alternatives.** Voir recommandation.

**Effort estimé.** 0.5–1 jour

**Risque de régression.** Faible

**Dépendances.** Aucune

**Critères de validation.** Table d’expressions indépendantes, opérandes nuls, divisions invalides explicitement rejetées, opérateurs et appels inconnus rejetés; comparaison compilateur/nœuds sur domaine paramétrique.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-005 — Les préréglages acceptent des échelles singulières

**Catégorie.** Robustesse / validation des entrées

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Validation zéro reproduite; panne aval démontrée statiquement

**Fichiers et lignes.** extension/character_presets.py:70; extension/character_presets.py:104; extension/anatomy.py:168; extension/measurements.py:66

**Implémentation et description.** validate autorise toute échelle finie dont zéro; assign la pose directement. measure rejette ensuite l’axe de longueur zéro; local_report tente matrix.inverted() sur transformation singulière. Une interpolation entre échelles de signes opposés peut aussi passer par zéro.

**Cause racine.** Validation de finitude sans invariant de transformation inversible ni contrat explicite de miroir.

**Preuves.** science_probe.json : payload scale=[0,1,1] validé comme [0.0,1.0,1.0]. Lignes 168 anatomy et test axis.length mesures montrent les consommateurs incompatibles.

**Conditions de reproduction.** Importer préréglage bien formé avec scale=[0,1,1], puis mesure/anatomie.

**Conséquences actuelles et futures.** Personnage aplati, outils de mesure inopérants, possibilité d’exception de matrice singulière. Aucun écrasement de géométrie de base démontré.

**Correction recommandée.** Définir si échelle négative est supportée. Rejeter zéro et voisinage numériquement singulier, contrôler conditionnement de matrice monde avant inversion et lors du blending; signaler sans mutation. Prévoir une option miroir explicite si utile.

**Alternatives.** Voir recommandation.

**Effort estimé.** 0.5–1.5 jours

**Risque de régression.** Faible

**Dépendances.** Aucune

**Critères de validation.** Zéro et quasi-zéro refusés sans mutation; facteur interpolé entre signes opposés traité; rotations/échelles positives non uniformes et unités conservées.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-006 — Les contrôles natifs dépendent du nom éditable du modificateur

**Catégorie.** Architecture / Blender

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/human.py:63; extension/human.py:165; extension/human.py:175

**Implémentation et description.** modifier_of utilise obj.modifiers.get("HL Human"). Un renommage Blender ordinaire laisse is_human vrai mais rend _getter=0 et _setter sans effet. La façade semble fonctionner sans pilote de géométrie accessible.

**Cause racine.** Identification d’un composant de données par son libellé utilisateur; fallback silencieux dans accesseurs.

**Preuves.** science_rename_probe.json : après renommage, is_native=true, getter=.0 alors que socket=.4000000059604645; setter demandé .9 laisse socket=.4000000059604645. Sonde science_rename_probe.json : valeur socket 0.40000000596 avant/après écriture façade 0.8, getter façade 0 après renommage; is_native reste vrai.

**Conditions de reproduction.** Renommer le modificateur HL Human puis manipuler un curseur natif.

**Conséquences actuelles et futures.** Affichage mensonger des valeurs et commandes perdues; erreurs difficiles à diagnostiquer. Renommer ailleurs peut aussi casser les chemins de drivers, à traiter conjointement.

**Correction recommandée.** Identifier le modificateur par type et marqueur/groupe attendu avec unicité contrôlée; diagnostic invalid_state explicite si absent. Prévoir réparation conservant les chemins animés et test de renommage.

**Alternatives.** Voir recommandation.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré

**Dépendances.** Contrat de sockets et animation/drivers

**Critères de validation.** Renommage, suppression, doublon et remplacement par groupe incompatible détectés clairement; aucune commande muette; valeurs conservées après réparation.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-009 — Le constructeur de dépliage calcule les corrections sur un autre fichier que son entrée

**Catégorie.** Construction des assets / reproductibilité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré statiquement

**Fichiers et lignes.** tools/build_human_unfold.py:33; tools/build_human_unfold.py:100

**Implémentation et description.** SOURCE est l’argument du candidat à réparer. Pourtant la première phase fait bpy.ops.humanloom.create(), chargeant human.NODES_PATH de l’extension courante, et calcule ses couches sur cette géométrie. SOURCE est ouvert seulement après le calcul pour y ajouter les couches. Le résultat n’est correct que si SOURCE et l’asset courant ont précisément la même déformation initiale.

**Cause racine.** Dépendance implicite au paquet courant dans un traitement présenté comme source→copie corrigée.

**Preuves.** Séquence explicite : create ligne 33, boucle SEXES/AGES et corrections jusqu’aux métadonnées union, puis SOURCE chargé ligne 100. Aucun human.NODES_PATH=SOURCE ni objet évalué depuis SOURCE avant la boucle.

**Conditions de reproduction.** Donner SOURCE un candidat ayant une autre déformation de tête, sur la même topologie; le constructeur calcule toujours à partir de la ressource courante. Non exécuté pour éviter une construction lourde à écriture.

**Conséquences actuelles et futures.** Correction du mauvais état initial; résidus ou nouvelles déformations possibles, provenance technique invalide sur candidat différent. Aucun nouveau défaut du fichier livré n’est prouvé par ce constat.

**Correction recommandée.** Évaluer explicitement groupe et maillage chargés depuis SOURCE, vérifier topologie/sockets et empreinte; comparer forme/source avant calcul. Exiger chemins SOURCE et OUT distincts si la garantie copie non destructive est conservée. Tracer empreinte de l’entrée dans le rapport et la sortie.

**Alternatives.** Voir recommandation.

**Effort estimé.** 1–2 jours

**Risque de régression.** Faible à modéré

**Dépendances.** Aucune

**Critères de validation.** Deux candidats distincts donnent des corrections calculées chacun sur leur géométrie; source préservée bit à bit; résultat vérifié sur entrée exacte et sous interpolation.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-011 — Les rendus de corpulence réutilisent des images sans valider leur provenance

**Catégorie.** Outillage / intégrité des preuves visuelles

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré statiquement

**Fichiers et lignes.** tools/render_corpulence24.py:70; tools/render_corpulence24.py:73; tools/assemble_corpulence24.py:7

**Implémentation et description.** Le script recalcule mesures et JSON à chaque exécution mais saute le rendu si le nom PNG existe. Après évolution du code/asset/réglage, les mêmes noms peuvent donc pointer vers des images anciennes accompagnées de nouvelles mesures. L’assembleur vérifie la taille, pas leur empreinte de génération.

**Cause racine.** Cache de sortie invalidé uniquement par existence du chemin.

**Preuves.** if not path.exists(): bpy.ops.render.render(write_still=True) puis réécriture comparaisons.json avec état courant; aucun hash asset/commit/paramètres/caméra lié à l’image.

**Conditions de reproduction.** Générer planches; modifier un paramètre/asset sur copie; relancer même dossier : JSON actualisé et PNG inchangé. Non exécuté : conclusion découle du branchement.

**Conséquences actuelles et futures.** Une revue visuelle peut porter sur une géométrie différente des mesures annoncées. Aucun résultat existant n’est déclaré faux sans vérifier sa provenance.

**Correction recommandée.** Dossier immuable par révision de source et profil, manifeste liant SHA256 asset/code/réglages/caméra/Blender aux images, ou option force-rendu explicite et comparaison du manifeste avant réutilisation. Indiquer périmètre historique des planches.

**Alternatives.** Voir recommandation.

**Effort estimé.** 0.5–1 jour

**Risque de régression.** Faible

**Dépendances.** Aucune

**Critères de validation.** Changer asset/réglage/caméra force régénération ou refus explicite; paramètres identiques réutilisables; manifeste et hash PNG accompagnent JSON.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-029 — Le générateur livré des poids effectue un calcul maison même quand il jette son résultat

**Catégorie.** Performance / outils

**Gravité.** P4

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** tools/build_human_rig.py:166–204,211–244

**Implémentation et description.** Les 400 itérations de diffusion maison sont calculées avant le test METHOD == blender. Dans cette branche par défaut, full est ensuite remis à zéro et remplacé par les poids natifs.

**Cause racine.** Deux méthodes expérimentales sont enchaînées au lieu d’être placées dans des branches distinctes.

**Preuves.** W est calculé puis full[:] = 0 dans la branche utilisant la liaison Blender.

**Conditions de reproduction.** Profiler la construction avec METHOD = blender dans une copie temporaire.

**Conséquences actuelles et futures.** Temps et allocations offline inutiles; aucun défaut de résultat runtime démontré. Le gain potentiel n’a pas été mesuré.

**Correction recommandée.** Réserver la diffusion maison à la branche heat et partager seulement le post-traitement. Conserver les deux méthodes pour les comparaisons de recherche.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5 jour

**Risque de régression.** Faible.

**Dépendances.** Aucune.

**Critères de validation.** Poids identiques avant/après pour chaque méthode; profilage montrant le temps évité avant d’annoncer un gain.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## GRM-015 — Coûts évitables dans la construction de robes et la pose d'accessoires

**Catégorie.** performances, opportunité

**Gravité.** P4

**Confiance.** Élevé

**Statut de validation.** Analyse de complexité, gains non mesurés

**Fichiers et lignes.** extension/garments.py:88; extension/garments.py:449; extension/accessories.py:402; extension/accessories.py:458; extension/accessories.py:520; extension/groom.py:67

**Implémentation et description.** chargement NPZ répété pour chaque pièce; jupe cherche le sommet le plus proche par balayage complet N pour chacun des~1104 sommets (O(N× 1104), allocations Nx 3 répétées). KDTree peut garder des candidats hors bras. Parapluie exécute 126 mises à jour depsgraph pour recherche d'orientation; pose téléphone~2000 mises à jour pour recherche aléatoire, plus sondes de doigts. Ce sont des mutations de scène au lieu d'une cinématique calculée hors bpy. Aire masque parcourt toutes les memberships à chaque budget, puis se répète à l'application globale; mise en poids par vertex est aussi coûteuse.

**Cause racine.** Rechargements et balayages géométriques complets sont répétés; des recherches cinématiques pures forcent des centaines de mises à jour bpy.

**Preuves.** garments 449–450 crée un tableau distance pour chaque sommet jupe contre tous candidats;_weights 88–90 rouvre NPZ par pièce. accessories 458–465 grille126view_layer.update;pose_phone_ear534–545 effectue 4× 500evaluations avec update 520. Aucun gain mesuré.

**Conditions de reproduction.** Voir preuve et critères de validation; pas de reproduction runtime additionnelle déclarée.

**Conséquences actuelles et futures.** Limites de domaine, charge ou intégrité de résultat décrites dans la preuve.

**Correction recommandée.** cache lecture seule des poids avec validation d'empreinte topologie, KDTree de cage par transaction, FK NumPy/mathutils séparée pour optimiser sans depsgraph puis appliquer meilleure solution; grouper récupérations/écritures via foreach_get/foreach_set/BMesh; cache de géométrie explicitement invalidé par morphologie/topologie/masque, pas cache global opaque.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 2–5 jours ciblés; risque moyen (équivalence des poses à vérifier)

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** benchmark reproducible morphologies et plusieurs pièces, même résultat à tolérance définie; inclure coût build et depsgraph séparément.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## INT-006 — Chaque création recharge un graphe géométrique identique et sa texture

**Catégorie.** Performances / ressources / opportunité

**Gravité.** P4

**Confiance.** Élevé

**Statut de validation.** Allocations reproduites; gain futur non mesuré

**Fichiers et lignes.** extension/human.py:210; extension/human.py:272; extension/human.py:290; extension/human.py:326

**Implémentation et description.** load_nodes append un nouveau groupe et maillage à chaque création, tandis que la duplication partage déjà le groupe. Le graphe livré comporte 7053 nœuds et 10074 liens. Cinq créations produisent cinq groupes, cinq textures et des images supplémentaires; les paramètres étant sur les modifiers, un groupe immuable partagé serait possible.

**Cause racine.** Chargement d’assets sans politique explicite de mutualisation par version/empreinte.

**Preuves.** resource_probe.json : après créations 1..5 node_groups=1,2,3,4,5; textures=1..5; images=3..7. Après suppression des objets les datablocks restent orphelins comme dans Blender ordinaire : ce n’est pas une preuve de fuite Python ni une justification de purger globalement les données utilisateur.

**Conditions de reproduction.** Processus factory, créer cinq personnages puis compter groupes/textures/images. Comparer à la duplication qui partage node_group.

**Conséquences actuelles et futures.** Temps de chargement et mémoire/fichier plus grands pour scènes multi-personnages créées individuellement. Bénéfice exact de mutualisation à mesurer; besoin éventuel d’édition séparée des nœuds à préserver.

**Correction recommandée.** Cache par empreinte/version pour node_group et image immuables; maillage cage propre lorsque nécessaire; option rendre les nœuds indépendants avant édition. Nettoyage ciblé des IDs créés lors d’un échec; aucun orphans_purge global sur scène utilisateur.

**Alternatives.** Créer le premier personnage puis utiliser duplication contrôlée (après INT-001) pour production de séries.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré (édition partagée et sauvegarde)

**Dépendances.** INT-001, politique de propriété des assets

**Critères de validation.** Comparer création 1/10/100, RAM et taille blend; paramètres et déformations indépendants; modifier un groupe rendu single-user n’affecte pas les autres; état identique à<1e-6m.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-007 — La génération des formes n’est pas une validation de populations humaines

**Catégorie.** Scientifique / amélioration du modèle

**Gravité.** P4

**Confiance.** Élevé

**Statut de validation.** Limite démontrée par les algorithmes; aucune erreur clinique revendiquée

**Fichiers et lignes.** tools/experimental_growth_field.py:74; tools/build_age_control_transport.py:35; tools/derive_anthropometric_profiles14.py:23; tools/regional_muscle_fields18.py:30; extension/data/physique-references.json:3; extension/age_shapes.py:16

**Implémentation et description.** Les formes combinent des références artistiques MakeHuman/Studio, des amplitudes de surface et des ajustements de quelques circonférences. Les quatre stades 5/15/30/75 sont interpolés; la trajectoire, covariance des dimensions, diversité et masse de tissu ne sont pas ajustées à une base longitudinale. Les avertissements actuels sont honnêtes : l’absence de calibration n’est pas une erreur pour une commande artistique.

**Cause racine.** Objectif de modélisation artistique, distinct d’un modèle probabiliste/anatomique validé.

**Preuves.** Coefficients enfant .4 muscles, retrait yeux .002 m/rayon .92, exponents .8/.28 et amplitude vieillissement codés comme choix artistiques; population ANSUR limitée militaires adultes, normalisation linéaire stature explicitement assumée; aucun jeu de validation clinique dans le domaine analysé.

**Conditions de reproduction.** Comparer prétention éventuelle de fidélité aux données de validation indépendantes; ne pas déduire exactitude biologique d’un rendu ou d’une stature médiane.

**Conséquences actuelles et futures.** Résultats utilisables comme personnages artistiques, validité clinique et trajectoires d’âge non établies. Une note scientifique unique sans séparer exactitude des données et validation du modèle serait trompeuse.

**Correction recommandée.** Préserver les mentions artistiques. Définir un domaine (âge/population/posture) et un protocole avant calibration avancée; comparer dimensions et surfaces à un jeu autorisé distinct, quantifier erreurs par sous-groupe et incertitude; vérifier covariance sans constituer un individu artificiel de percentiles marginaux. S’inspirer de la méthode de validation de modèles appris, sans importer leurs assets/licences par défaut.

**Alternatives.** Voir recommandation.

**Effort estimé.** 2–8 semaines pour premier protocole/données autorisées; calibration complète non chiffrable sans périmètre

**Risque de régression.** Faible si protocole seul; élevé si remplacement des formes

**Dépendances.** Aucune

**Critères de validation.** Rapport séparant références transcrites, validité du protocole, modèle ajusté et généralisation; erreurs sur jeu indépendant jamais utilisé pour doser les champs.

**Références externes.** [Velemínská J., Kožejová Jaklová L., Kočandrlová K., Hoffmannová E., Koudelová J., Suchá B., Dupej J. (2022), Scientific Reports 12:21821](https://doi.org/10.1038/s41598-022-26376-8) — DOI 10.1038/s 41598-022-26376-8; [Loper M., Mahmood N., Romero J., Pons-Moll G., Black M. (2015), SMPL: A Skinned Multi-Person Linear Model, ACM TOG 34(6)](https://smpl.is.tue.mpg.de/)

## SCI-008 — Le solveur de mensurations peut reconstruire le maillage jusqu’à 29 fois

**Catégorie.** Performances / algorithmique

**Gravité.** P4

**Confiance.** Élevé

**Statut de validation.** Démontré statiquement; gain non mesuré

**Fichiers et lignes.** extension/anatomy.py:164; extension/anatomy.py:226; extension/anatomy.py:233; extension/anatomy.py:242

**Implémentation et description.** fit effectue cinq évaluations de contrôle puis jusqu’à vingt-quatre dichotomies. Chaque mesure appelle local_report : évaluation, copie de toutes les coordonnées, triangulation et parcours de l’ensemble des triangles pour une seule coupe.

**Cause racine.** Réutilisation de l’API de rapport complet dans la boucle d’optimisation sans chemin numérique spécialisé.

**Preuves.** Nombre d’itérations explicite, pas de benchmark attribué à ce constat. Les cinq échantillons contrôlent la monotonie grossière mais ne la prouvent pas entre les points.

**Conditions de reproduction.** Fitter une section sur maillage dense; profiler extraction/triangulation/coupe et comparer la répétition à topologie stable.

**Conséquences actuelles et futures.** Blocage possible du thread UI durant solve; coût augmente avec subdivision. La restauration sur échec est un bon comportement à conserver.

**Correction recommandée.** Profilage avant optimisation; mettre en cache topologie/indices avec invalidation explicite, spécialiser une coupe, réduire le bracket selon échantillons et garder critère résiduel. Conserver évaluation des positions à chaque changement. Ne pas promettre convergence globale depuis cinq mesures.

**Alternatives.** Voir recommandation.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré

**Dépendances.** Aucune

**Critères de validation.** Banc maillages cage/subdivision avec mêmes solutions à 1e-5m; temps médian/p 95 en charge contrôlée; test non monotone et échec restauré.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.



---

# 03 — Architecture actuelle et architecture cible

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Évaluation

La séparation existante entre calcul NumPy (retarget, mapping, solveur), adaptation Blender et panneaux est utile et mérite d’être conservée. Les contrôles sont déjà centralisés partiellement; la géométrie native limite la dépendance d’une scène à Python. Le système n’est donc pas à jeter. Les défauts systémiques sont les contrats implicites : identité par nom, propriété des datablocks, espaces de coordonnées, représentation d’une pose, empreinte d’un calcul et transaction de plusieurs mutations.

`__init__.py` rassemble plus d’un millier de lignes, propriétés, UI et opérations historiques; `groom.py` mélange construction, matériaux, configuration et UI. `human.py` sert à la fois de façade, chargeur, identité et duplicateur. Ce volume n’est pas seul une preuve de mauvaise conception : les défauts concrets INT-001, GRM-001 et ANI-001 démontrent les contrats manquants. Les imports différés brisent plusieurs cycles d’import effectifs; une dépendance cyclique du graphe de modules n’est pas automatiquement une panne de chargement. Les cycles d’enregistrement ont passé la sonde.

L’état est réparti entre inputs Geometry Nodes, PropertyGroups façade, ID-properties JSON, shape keys de correctifs, pointeurs parentaux, actions/NLA, états de module `_state`, fichiers d’index/cache et compteurs globaux. Aucun composant ne définit aujourd’hui une transaction de personnage complet. Les modules fonctionnent individuellement mais n’ont pas toujours la même définition d’un humain, de ses yeux ou de ses vêtements.

## Cible proposée et bénéfices vérifiables

```text
extension/
  contracts/       ParameterSpec, CharacterState, SpaceContext, AssetRevision
  domain/          fonctions numériques pures, référence scientifique/protocole
  blender/         accès RNA, géométrie évaluée, remappage IDs, unités/espaces
  services/        create/duplicate/outfit/import/retarget avec transactions
  resources/      manifeste et chargement/cache des assets immuables
  ui/             propriétés et opérateurs minces, états invalides explicites
  validation/     contrats de tests livrables (fixtures minimales autorisées)
tools/
  build_assets.py  orchestration hors ligne vers staging
  tests/          contrats d’entrées/sorties déclarés; archives à part
```

Cette organisation est une direction d’extraction graduelle, pas une migration de fichiers imposée en une fois. Conserver les IDs d’extension et chemins de propriétés publics compatibles; adapter par wrappers si nécessaire. Ne pas retirer un moteur ou renommer un socket sans décision de compatibilité.

```mermaid
flowchart LR
 U[UI : commande et paramètres] --> S[Service transactionnel]
 S --> C[Contrats validés : identité, espace, révision]
 S --> D[Calcul pur NumPy]
 S --> B[Adaptateur Blender]
 B --> X[Datablocks possédés et références explicites]
 R[Manifeste ressources versionné] --> S
 V[Validation indépendante] --> D
 V --> S
```

1. **ParameterSpec unique.** Identifiant stable, portée morphologie/expression/pose, bornes, défaut, unité, socket et version. Bénéfice : corriger SCI-001 et réduire divergence UI/export/rapport. Les coefficients artistiques restent séparés des données de population.
2. **CharacterState + inventaire de propriété.** Pointeurs corps/rig/yeux/pièces/groom, IDs possédés et partagés déclarés. Bénéfice : duplication vérifiable et suppression ciblée sans toucher d’autres scènes ni ressources utilisateur.
3. **SpaceContext et MeasurementContext.** Local corps, local rig, monde, unités et état évalué explicites. Bénéfice : supprimer doubles transformations et distinguer stature de référence d’une projection posée.
4. **Transactions.** Prévalider, construire en staging, vérifier, publier puis supprimer ancien état; journal de rollback des seules mutations possédées. Bénéfice : réparer INT-008, GRM-003/005, ANI-005/012/018. Aucun `orphans_purge` global sur scène utilisateur.
5. **Empreinte de calcul.** Action complète, slots, cadence, repos source/cible, options, algorithme et version de schéma dans clé de cache. Bénéfice : résultat déterminé par ses entrées réelles, cache interchangeable après effacement.
6. **Ressources et fabrication.** Assets binaires conservés, DAG de build reproductible, tests numériques avant promotion. Bénéfice : ne pas perdre des couches ajoutées par des scripts successifs. Pas de réécriture complète du graphe natif tant que précision et coût restent acceptables.

## Migration et dette à retirer

Commencer par introduire les contrats dans les fichiers actuels et les utiliser sur les chemins défectueux. Extraire ensuite seulement les services qui possèdent plusieurs effets de bord. Archiver explicitement les prototypes hors import runtime; conserver leur provenance. Ne pas généraliser un framework de commandes, un conteneur d’injection ou une couche abstraite autour de chaque appel bpy : aucune preuve n’en justifie le coût ici.

Critère de réussite architectural : une nouvelle commande faciale doit être exposée, bornée, sérialisée et mesurable à partir d’une définition, sans modifier plusieurs listes divergentes. Une nouvelle pièce doit déclarer son mode d’ajustement et de propriété; les commandes communes doivent savoir si elle est procédurale, importée ou simulée. Une copie doit fermer son graphe d’IDs internes. Ces critères sont plus utiles qu’un objectif arbitraire de longueur de module.
| ID | Gravité | Constat | Validation |
| --- | --- | --- | --- |
| ANI-001 | P1 | Cache de retargeting commun à des cibles et contenus incompatibles | Reproduit par sonde indépendante Blender 5.2 |
| GRM-001 | P1 | Contrats des vêtements importés incompatibles avec les commandes communes | Reproduit Blender 5.2 sur objet synthétique conforme au contrat importé |
| GRM-003 | P1 | Opérations de remplacement/import non transactionnelles | Démontré par analyse statique |
| INT-001 | P1 | La duplication complète conserve les cibles du personnage original | Reproduit Blender 5.2 |
| ANI-020 | P2 | La collection et les identifiants de foule ne sont pas isolés par scène | Démontré par analyse statique |
| ANI-023 | P2 | Le cycle de vie des tâches et aperçus survit aux changements de données | Risque potentiel étayé par analyse statique |
| GRM-006 | P2 | Ressources de tissu identifiées par nom plutôt que par propriétaire | Démontré par analyse statique |
| INT-002 | P2 | Le garde d’unicité UUID ignore les remplacements à nombre d’objets constant | Reproduit par appel du handler Blender 5.2 |
| INT-007 | P2 | La reconstruction des assets n’a pas de pipeline unique retraçant toutes les étapes | Démontré par organisation et contrats de construction; reconstruction intégrale non exécutée |
| SCI-006 | P2 | Les contrôles natifs dépendent du nom éditable du modificateur | Reproduit Blender 5.2 |



---

# 04 — Audit Blender et API

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Conformité observée

La borne 5.2≤version<5.3 du manifeste correspond à la cible exclusive annoncée. Aucune compatibilité 3.6/4.4/5.0/5.3 n’est revendiquée ni testée. La validation native du manifeste et la construction du paquet réussissent; cela vérifie le packaging, pas tous les usages du runtime. Aucune installation persistante ni préférence utilisateur n’a été modifiée.

Les patterns `evaluated_get`/`to_mesh` avec `finally: to_mesh_clear` dans mesures et diagnostic sont bons. Le maillage temporaire appartient à l’objet évalué : il ne doit pas être conservé comme datablock principal. BMesh utilisé sur de petites structures est libéré dans les chemins nominaux; les références d’EditMesh ne doivent pas survivre à un changement de mode. La présence de code propre sur un chemin ne dispense pas d’un `finally` là où un modifier est temporairement désactivé, notamment dans correctifs.

Les actions 5.2 sont traitées via layers/strips/channelbags, choix adapté; leur fusion aveugle et l’interpolation externe restent incorrectes. L’API native `FCurve.evaluate(frame)` est le minimum pour respecter interpolation et modifiers d’une courbe; pour contraintes, NLA et rigs complexes, évaluer une armature source isolée dans le depsgraph reste nécessaire. [API FCurve 5.2](https://docs.blender.org/api/5.2/bpy.types.FCurve.html), [Object 5.2](https://docs.blender.org/api/5.2/bpy.types.Object.html).

## Contexte, modes, propriétés et cycle de vie

Les opérateurs morphologiques portent généralement REGISTER/UNDO et un poll Object Mode. Cette présence ne démontre pas qu’une annulation restaure un import multiobjet ou un cache externe. Certains opérateurs de pièces acceptent des états/modes insuffisamment filtrés; leur service doit d’abord vérifier corps, rig, topologie, editabilité et contexte puis modifier. Préserver sélection/objet actif/frame/modes après opération, y compris erreur, si le changement n’est pas l’objectif explicite.

Trois cycles register/unregister ont réussi dans la sonde d’intégration avec un seul handler depsgraph avant/après. La branche de panne d’enregistrement partiel n’a pas été injectée. Les timers d’import/miniatures et références d’aperçu n’ont pas de nettoyage complet lors de désactivation/load/Undo/suppression; c’est un risque étayé, pas un crash constaté. Les fils de travail réalisent principalement I/O et sous-processus, pas de manipulation directe du maillage par thread Python : conserver ce choix. Les callbacks qui mutent les données demandent une coordination avec le rendu; aucune sûreté générale des handlers ne découle d’un cycle d’enregistrement réussi. [Handlers 5.2](https://docs.blender.org/api/5.2/bpy.app.handlers.html).

`Object.humanloom` est une façade getter/setter, ses valeurs réelles vivent dans les sockets du modifier. Elle doit signaler un état invalide si le modifier manque; renvoyer 0 et ignorer l’écriture masque l’erreur. Les UUID demandent validation au chargement et après Undo, pas uniquement variation du nombre d’objets. Les objets liés et overrides nécessitent une recette séparée; aucune écriture sur ID en lecture seule ne doit être supposée valide.

## Géométrie, espaces, unités et modificateurs

Les mesures convertissent la scène en mètres et prennent l’axe local vertical transformé; des tests de rotation/échelle non uniforme et unité centimètre existent et passent sur leur cas. La pose osseuse agit néanmoins avant la mesure : calibrage anthropométrique en pose reste faux. Les accessoires mélangent socket en monde et nouvelle multiplication par matrix_world. Les refs de duplication sont incomplètement remappées, y compris shape-key drivers.

Les couches de déformation GN sont retirées avant subdivision, optimisation utile à garder. Les correctifs articulaires sont des shape keys sur la cage avant déformation; leur relation au collider est délicate et l’arrêt forcé pendant tissu reste un contournement expérimental dont le cycle de vie doit être réversible. Le Shrinkwrap des vêtements est désactivé au viewport mais activé au rendu, et OUTSIDE_SURFACE projette toute la surface; il ne se limite pas à repousser les points intérieurs. [Manuel Shrinkwrap 5.2](https://docs.blender.org/manual/en/5.2/modeling/modifiers/deform/shrinkwrap.html).

## Datablocks, mémoire et portabilité

La création charge localement les ressources corps/yeux. Cinq créations entraînent cinq groupes de 7053 nœuds et textures; mutualiser les données immuables est une opportunité à mesurer. La rétention de meshes après suppression d’objets est le comportement ordinaire de Blender et ne prouve pas une fuite Python. Le nettoyage doit rester ciblé et respecter les fake users et références réelles.

La portabilité statique du corps a été exercée. L’animation de façade ne se rejoue pas sans extension (INT-003), et le tissu conserve deux sous-groupes liés à des chemins d’installation. Ne pas promettre portabilité complète depuis une réouverture sur la même machine. `Cloth Dynamics (Experimental)` et XPBD ne doivent pas être vendus comme simulation biomécanique calibrée. Le matériau Principled Hair est Cycles seulement dans cette version; EEVEE nécessite un shader/prévisualisation adaptés ou une limite clairement affichée.

## Recette Blender encore nécessaire

Undo/Redo interactif en chaîne, F9, interruption modale, changement de fichier pendant workers, suppression de cibles en aperçu, scènes multiples, bibliothèques liées/overrides et rendu sur autre installation 5.2. Exécuter ces recettes sur copies dédiées; ne pas reprendre comme acquis les captures de 2026-11-21. Les avertissements de l’API sur références libérées justifient ces tests ciblés, sans déclarer un crash non reproduit. [Erreurs et crashes 5.2](https://docs.blender.org/api/5.2/info_gotchas_crashes.html).
| ID | Gravité | Constat | Validation |
| --- | --- | --- | --- |
| ANI-002 | P1 | Le lecteur d’actions remplace l’évaluation Blender par une approximation non équivalente | Reproduit par sonde indépendante Blender 5.2 |
| GRM-004 | P1 | Mélange d'espaces local/monde dans les accessoires | Reproduit Blender 5.2 |
| GRM-005 | P1 | Cycle de vie du tissu laisse des modifications globales du personnage | Reproduit Blender 5.2 |
| GRM-007 | P1 | Le dégagement Shrinkwrap reprojette toute la pièce et diffère entre aperçu et rendu | Reproduit Blender 5.2 |
| INT-001 | P1 | La duplication complète conserve les cibles du personnage original | Reproduit Blender 5.2 |
| ANI-023 | P2 | Le cycle de vie des tâches et aperçus survit aux changements de données | Risque potentiel étayé par analyse statique |
| GRM-018 | P2 | Le tissu conserve des sous-groupes liés à l'installation Blender locale | Structure reproduite Blender 5.2; rupture sur autre machine non testée |
| GRM-019 | P2 | Le matériau groom ne prend en charge que Cycles sans indication dans l'interface | Démontré par analyse statique |
| INT-002 | P2 | Le garde d’unicité UUID ignore les remplacements à nombre d’objets constant | Reproduit par appel du handler Blender 5.2 |
| INT-003 | P2 | L’animation des paramètres par la façade cesse sans l’extension | Reproduit par sauvegarde et réouverture dans processus distinct |
| INT-008 | P2 | La création échouée laisse un corps partiellement initialisé dans la scène | Reproduit par injection de panne isolée Blender 5.2 |
| SCI-003 | P2 | Le contrôle d’intersection des yeux disparaît après installation du rig | Reproduit Blender 5.2 |
| SCI-006 | P2 | Les contrôles natifs dépendent du nom éditable du modificateur | Reproduit Blender 5.2 |



---

# 05 — Audit algorithmique et numérique

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Méthode et conclusion

Un résultat plausible visuellement n’est pas un oracle numérique. Les modèles de surface sont adaptés à des contrôles artistiques, les bases réduites GN reproduisent précisément leur référence sur les cas exécutés, mais plusieurs chaînes d’animation et de validation changent les quantités calculées. Les erreurs avérées sont détaillées dans le registre technique; les approximations et coûts ci-dessous ne sont pas automatiquement des bugs.

| Famille | Méthode / hypothèses | Complexité et précision | Diagnostic / alternative ciblée |
| --- | --- | --- | --- |
| Corps natif | Combinaison de champs/shape keys compilés, SVD locale et CSE | Build SVD hors ligne; évaluation O(NR); précision dépend résidu et poids | Conserver base réduite; borner erreur sur paramètres combinés, pas seulement tolérance singulière. |
| Âge et sexe | Fonctions chapeau linéaires aux ancres 0,1,2,3 et grille sexe | O(NR), continu mais dérivée discontinue aux ancres | Art génératif; pas une courbe biologique longitudinale. Spline possible uniquement si contrainte et validation justifient. |
| Champs tissus/muscles | Masques spatiaux, gaussiennes, smoothstep, atlas surfacique | O(N) par champ; pas de conservation volumique ni injectivité globale garantie | Évaluer Jacobien, croisements et propriétés de surface sous combinaisons; ne pas appeler amplitude masse corporelle. |
| Coupes et mensurations | Intersection triangles/plan, raccord par arêtes indexées, contour fermé | O(T+K) par mesure; dichotomie jusqu 29 évaluations | Cas polygonal analytique validé; optimiser extraction, garder validation et rollback. |
| Intersections | BVH large phase, segments-triangles transverses, adjacences exclues | Coût O(TlogT+C), pire quadratique; sortie échantillonnée 200 | Ne détecte pas contacts coplanaires/coquilles emboîtées; ne pas réutiliser sample comme ensemble complet. |
| Cheveux | Échantillonnage racines pondéré par aire, barycentriques et UV; hélice analytique | Construction O(GP); interpolation O(DAP); erreurs de corde de discrétisation | Formule de fibre pure finie vérifiée; budget doit compter points réellement produits. |
| Rig et déformation | Repères→os, poids stockés, LBS et DQS par zone | O(VI), mélange DQS évite certaines pertes de volume | Pas modèle musculaire biomécanique; valider tous parents/poids et transformations, torsions et pose extrême. |
| Correctifs | Objectif empirique, Adam, pénalités arêtes/angles/section, pseudo-inverse régularisé | Coût itérations×(V+E+contraintes);400 itérations ne prouvent pas convergence | Rendre objectif/gradient cohérents, contrôles résidu/NaN/énergie, validation hors entraînement et publication transactionnelle. |
| Retargeting | Changement de base repos, absolu/delta, IK deux os, quaternions continus | O(FB); nlerp vitesse, échantillonnage temps explicite requis | Respecter FCurve/NLA, FPS et slots; cache complet. SLERP si erreur temporelle nlerp visible et mesurée. |
| Mapping | Noms, structure et géométrie normalisée, scores de confiance | Noms rapides, recherches géométriques selon candidats | Score heuristique non probabilité; conflits doivent bloquer et mapping manuel rester possible. |
| Foule | Tirages bornés, répulsion/distance, trajectoires échantillonnées | Évitement O(FN²), mémoire paires O(N²) et trajectoires O(FN) | Gérer overlaps et limites; grille spatiale pour grandes foules, pas promesse de modèle social validé. |
| Vêtements | Sous-maillage+offset normal, poids repris, robes en anneaux et projection | BVH/nearest O(VlogT); plus-proche exhaustif robe peut être O(Vrobe×Vcorps) | Suffisant pour vêtement schématique; pas patron couture ni collision globale garantie. KDTree sous tolérance mesurée. |
| Accessoires | Primitives, repères d’os, recherche de pose téléphone | Recherche itérative/évaluations bpy répétées | Résoudre dans un espace unique, limiter recalcul et restaurer pose. Aucun gain non mesuré annoncé. |
| XPBD | Solveurs natifs Blender et paramètres empiriques | Coût sous-pas×itérations×contraintes; stabilité dépend système et pas de temps | Pas d’équivalence automatique paramètres matériels; tests convergence/énergie/contact avant élargissement domaine. |

## Cas de référence indépendants à conserver dans la recette

- Coupe d’un prisme à 96côtés, rayon 0,3 m : périmètre exact `2×96×0,3×sin(pi/96)`; erreur observée 2,22e-16m. Ce n’est pas un protocole clinique de ruban.
- FCurve CONSTANT avec clés(1,0),(3,2) : à frame 2, Blender retourne 0, lecteur actuel 1. Euler ZYX doit correspondre à `mathutils.Euler(...,'ZYX')`, et non XYZ.
- Même clip sur cibles de bassin de hauteur 1 et 2 : translation attendue différente, clés de cache différentes; modifier interpolation à clés identiques doit modifier digest.
- Une tranche 3D au repos doit donner résidu et gradient nuls pour la même métrique de section. Le code utilise actuellement deux expressions différentes.
- Deux piétons au même départ : positions finies et séparation déterministe, jamais 0/0.
- Une rigidité ou un volume mesuré doit rester invariant sous translation/rotation rigide lorsque son intitulé le suppose. Un flux sur patch ouvert ne satisfait pas cette propriété en général.
- Référentiel identique translaté de 2 m : chaque pièce/accessoire doit se translater de 2 m. Un maillage dégénéré et une transformation singulière doivent être refusés sans mutation.

## Algorithmes : pertinence, complexité, limites

| Méthode | Justesse/périmètre | Coût et risques |
|---|---|---|
| Compilation AST et SVD locale | Décomposition M=UΣVᵀ puis sommes des poids : fond mathématique adapté à la compression linéaire; signe SVD fixé pour déterminisme. SCI-004 invalide certaines expressions constantes. | SVD hors ligne coûteuse en mémoire; seuil relatif sur singularité ne garantit pas seul une borne géométrique dans toutes les combinaisons. Les tests d’équivalence sont nécessaires, mais comparaison à ancien moteur ne valide pas l’anatomie. |
| Pondérations chapeaux âge | Partition de l’unité pour stade [0,3]; interpolation C0 des formes, pas trajectoire biologique. | O(nombre couches×sommets) à l’évaluation; dérivée d’âge discontinue aux ancres, acceptable pour slider de modélisation, à documenter si animé. |
| Champs gaussiens, dômes et masques smoothstep | Outils de sculpture paramétrique raisonnables. Les amplitudes/proportions ne sont pas des masses/forces. | O(N) par champ; effets combinés non garantis injectifs. Contrôle finitude, intersections et surface sous combinaisons nécessaire. |
| Croissance monotone | z strictement croissant, échelles x/y positives; la transformation continue décrite est injective à z donné et x déterminé. | Cela ne garantit pas absence d’intersection du maillage triangulé ni validité des tissus, ce qui est correctement écrit. Les constantes rayons/exposants sont artistiques. |
| Atlas et axes de membres | Distance géodésique sur graphe de faces puis centres surfaciques de sections; pertinent pour masques, pas localisation osseuse. | Dijkstra O((F+E)logF), BVH/KDTree; coordonnées de repères manuels, voisinage euclidien peut rapprocher tissus distincts mais régularisation ambiante vise explicitement l’aisselle. |
| Ajustement ANSUR | Sélection d’une ligne individuelle cohérente, meilleure que concaténer percentiles marginaux; Newton par différences finies et moindres carrés bornés. | Normalisation stature linéaire, pose A et enveloppe convexe sont approximations déclarées. Pas d’identification de graisse ou muscles depuis tour de taille. |
| Coupe maillage | Identités des arêtes joignent les triangles sans arrondi de coordonnées; décalage de plan documenté; contour fermé strict. | O(T+K) par coupe, coordonnées et topologie complètes recopiées; singularité monde non anticipée si échelle importée nulle. |
| Dichotomie mensurations | Bracket et restauration sur exception sont solides; monotonie vérifiée en cinq points seulement. | Jusqu’à 29 évaluations; tolérance absolue 1e-5m (ratio pour pelvis) technique, pas précision anthropométrique certifiée. |
| Diagnostic intersections | Segment-triangle transverse, BVH broad phase et filtres explicites cohérents. | Les faces partageant un sommet, contacts coplanaires, coquilles imbriquées sont exclus et correctement annoncés : zéro croisement ne certifie donc ni maillage injectif ni anatomie. Pas de faux constat de bug sur ce périmètre déclaré. |
| Miroir de repères | Réflexion x puis plus proche sommet sur base neutre; statut mirrored_review prudent. | O(N) par paire, trois paires seulement; tolérance .003×stature artistique, revue visuelle requise. |

## Détail complémentaire des méthodes et critères numériques

| Élément significatif | Hypothèses, précision et convergence | Complexité et alternatives rattachées au projet |
|---|---|---|
| Champs `deformations`, `expanded_fields`, `muscle_fields`, `body_mass_fields` | Les paramètres sont des amplitudes de sculpture, unités de la base native en mètres; plusieurs centres utilisent z/stature sans retrancher le sol, donc hypothèse de base debout alignée à z=0. Les champs n’ont pas vocation à s’appliquer à un scan arbitrairement orienté. Masques compacts protègent certaines régions; les gaussiennes seules ont des queues non nulles. | O(N×C) hors ligne et O(N×nombre couches actives) en GN. Conserver noms et compatibilité; normaliser explicitement le référentiel d’entrée dans les constructeurs pour rendre leurs préconditions vérifiables. |
| Enveloppe `global_physique_fields.envelope` | 32 pas Euler explicites d’un champ continu défini autour des axes locaux; bornes de recul médial par tanh. Une intégration numérique finie n’est pas le flot exact; pas de borne d’erreur ni preuve globale de Jacobien positif sous toutes les combinaisons. Cela n’invalide pas le choix artistique mais exclut une garantie d’injectivité implicite. | O(32N); alternative comparer 16/32/64 pas sur mêmes formes et contraintes d’intersection, mesurer convergence avant d’alléger. Aucun gain mesuré dans cet audit. |
| Lissage Taubin pondéré et régularisation ambiante | Les paires .45/−.47 atténuent la contraction d’un Laplacien; masque spatial et graphe irrégulier ne garantissent pas conservation exacte de volume. `regularize_ambient` moyenne 64 voisins euclidiens par gaussienne et conserve support initial, choix adapté au raccord d’aisselle mais susceptible de transporter entre surfaces anatomiquement distinctes. | O(iterations×E) pour graphe, O(NlogN+64NCiterations) et mémoire O(64N) pour voisinage ambiant. Reprendre voisinages entre champs d’une même topologie/forme; contrôler volume et distances au lieu de supposer conservation. |
| `experimental_growth_field.monotone` | Nœuds z ordonnés, valeurs croissantes requises. Hermite à dérivées positives plafonnées par 3 fois chaque pente adjacente : la construction protège la monotonie par intervalle. La sonde de 2001 points est contrôle de construction, pas preuve de validité anatomique. Hors domaine, t est tronqué aux extrémités : pas extrapolation. | O(NlogK) avec K petit; validateurs utiles : reproduction exacte des nœuds, dérivée analytique non négative, tests sur intervalles très inégaux; données non finies et nœuds répétés à rejeter explicitement si API devient générique. |
| Rayons de profondeur, grilles et interpolation bilinéaire | Rayons émis dans ±Y, profil sx(z), sy(x,z,signe y), lissage grille 150× 65; ratios positifs bornés, transition de tête empirique. L’orientation et la pose de référence sont des préconditions. Des hits absents réutilisent un rapport de base artistique, explicitement hors calibration. | Préparation environ 2× 150× 65 rayons BVH, interpolation O(Nlog 150). Contrôler cartes de validité des rayons et taux de fallback dans rapport pour rendre leur effet visible; ne pas traiter un fallback comme une observation. |
| Correspondance ancienne KDTree et prototype triangle/BVH | 24 voisins spatiaux ou projection sur triangle, inverse de frame et transport du résidu. La proximité ne résout pas la correspondance anatomique (main/tronc proches); le prototype le reconnaît et est hors génération installable. Test identité excellent mais insuffisant pour déformation non triviale. Aire<1e−12 rejetée dans variante triangle; conditionnement des triangles minces non borné au-delà de l’aire. | KDTree O(NslogNs+NtlogNs) avec voisinage 24; BVH de projection puis matrices 3× 3 partriangle. Alternative correspondances sémantiques contraintes et transferts par repères; garder prototype clairement isolé, pas de réutilisation par inadvertance. |
| ANSUR : sélection et normalisation | Médianes/MAD× 1.4826 décrivent un centre robuste, pas un estimateur complet de densité; plancher .004 évite explosion des faibles dispersions. Sélection d’un individu minimise un coût pondéré avec contrainte de tours ordonnés. Allométrie linéaire par stature et tranche militaire 25–39 ans explicitement limitées. | O(nombre sujets×dimensions) plus tris; pas de modèle d’incertitude ni covariance appris. Validation indépendante sur autres individus nécessaire avant toute généralisation. |
| Ajustement `atlas_fit14.fit` | Log-échelles interpolées par Hermite préservant la forme, mises à jour Newton par Jacobien différentié à .004, lstsq et pas bornés ±.1, coefficients±.4. Arrêt cible 0.2% ou 12 itérations. Le rapport conserve le résidu même sans convergence; le constructeur écrit alors le candidat. Il faut un gate séparé explicite avant promotion (la validation actuelle 1.5% est technique, pas clinique). | Environ 4mesures de trois coupes paritération. Surfaces cubiques et activation de masques rendent le Jacobien nonlinéaire. Alternative trust-region/bracket de coût et rejet si résidu non fini, zéro ou hors contrat. Aucun solveur externe à installer nécessaire pour un premier contrôle. |
| Repères barycentriques et axes | Coordonnées barycentriques de projection sur triangle, invariantes sous déformation affine du triangle; topologie fixe indispensable. Surface centroid par formule d’aire et axes moindres carrés sur trois sections, région choisie par Dijkstra. Le centre de section est un outil géométrique, pas un centre de rotation articulaire. | Calcul barycentrique 3× 2 et graphe O(FlogF); partition recomputée deux fois dans `regional_muscle_fields18.fields` via derive puis region_labels : opportunité précise de réutilisation, gain non mesuré. Choisir un axe de frame peu parallèle au segment pour éviter dégénérescence si ces fonctions sont généralisées. |
| Compilation SVD | Pour un groupe de couches de matrice D et poids w, erreur 2-norme après troncature ≤||w||₂σ(r+1). Les facteurs d’âge/amplification multiplient cette borne; la somme sur groupes accumule les erreurs. Un seuilσ relatif 1e−5 n’est donc pas une tolérance universelle en mètres. Le signe des vecteurs est fixé; des sous-espaces de singularités répétées restent libres numériquement. | SVD dense horsligne, mémoire matrice K× 3N et facteurs; calcul GN partagé de sous-expressions et Switch paresseux réduisent le coût courant. Prochaine amélioration : rapport de borne/erreur géométrique finale et oracle figé accepté, pas seulement identité d’octetsSVD ou équivalence à une implémentation antérieure. |
| Dépliage Laplacien de tête | Lissage local àλ=.5 jusqu’à 60pas; aucune fonction énergie ni gradient de collision, arrêt dès premier état sans croisement échantillonné. Grille sexe×âge puis interpolation bilinéaire en chapeaux n’assure pas absence de collision entre nœuds. Petites faces protégées parretour au neutre si possible. SCI009/010 invalident certains cas de construction/contrôle; corriger avant redosage artistique. | Jusqu’à 35 configurations× 60BVH; coût horsligne justifiable si correction fiable. Alternative énergie de distances signées/barrières locales, puis contrôle continu/adaptatif autour des cas limites; conserver correction réversible et déplacement maximal publié. |
| Relief peau, textureUV 2048 | Rasterisation barycentrique de chaque triangle UV dans sonrectangle; champs gaussiens de plis, masque orbital, texture Non-Color et milieu .5 cohérents pour Displace. Triangle UV quasi dégénéré sauté, pixels hors plage restent .5; cela n’établit pas un modèle de rides physiologique. Force=max(0,âge−2)×.002×(1+amount), donc inactif àâge≤2, coefficient technique enunités locales. | Pixels RGBA float 32 NumPy seuls=64 MiB; pic réel non mesuré et supérieur avec données Blender/temporaires. Prévoir comptage trianglesUVsautés, atlas/UDIM explicitement refusés ou documentés, résolution déterminée par densité et erreur géométrique après évaluation. |
| Intersection et qualités locales | Test Möller–Trumbore transverse à tolérances relatives determinant puis barycentriques 1e−7; BVH réduit candidats. Exclut contacts dans bande tolérance et adjacence, budgets explicites. Les composantes union-find sont cohérentes; arêtes nonmanifold par nombre de boucles est diagnostic d’incidence, pas preuve de 2-manifold aux sommets ni orientation globale. | Coût BVH proche O(TlogT+K), pirecas K quadratique et mémoire de toutes les paires; budget sur T ne borne pas K. Poursuivre avec budget candidats/mémoire, détection locale de plis adjacents et orientation de cellules seulement si besoin de certification d’export. Zéro sur détecteur actuel conserve son sens limité. |
| Mesures affines et unités | Longueurs monde multipliées par scene.scale_length; transformé de direction locale puis projection tient compte de matrice linéaire complète, y compris non-uniformité et cisaillement. Une coupe XYlocale sous cisaillement reste une coupe oblique enmonde; le périmètre transforme correctement ses segments. Cela reste un protocole géométrique, et SCI002 sépare son usage normatif. | foreach_get vectorisé évite bouclesRNA; une acquisition évaluée peut servir à plusieurs mesures d’un même rapport. Ajouter contexte d’évaluation version/frame/modifiers au lieu d’affirmer reproductibilité depuis seuls contrôles. |



---

# 06 — Audit scientifique et validation externe

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Domaine scientifique réellement présent

HumanLoom utilise anthropométrie de stature, repères anatomiques manuels, variations artistiques des tissus/muscles, morphologie par âge et sexe, géométrie différentielle discrète, déformation de peau et quaternions, mécanique de contraintes XPBD, conventions FACS/ARKit, dentition procédurale et heuristiques de foule. Il n’implémente pas un modèle validé de masse musculaire, composition corporelle, BMI, vieillissement individuel, activité musculaire, démarche biomécanique ou population humaine probabiliste.

Une source clinique ou anatomique peut motiver un choix artistique sans en calibrer l’amplitude. La plausibilité d’un rendu est distincte de la fidélité quantitative. Les avertissements artistiques existants doivent être conservés. Aucun faux constat d’erreur scientifique n’est créé uniquement parce qu’un outil de sculpture utilise des constantes empiriques correctement annoncées.

## Faits, approximations, hypothèses et erreurs

| Statut | Élément HumanLoom | Interprétation vérifiée |
| --- | --- | --- |
| Fait externe vérifié | OMS : stature à 60/180 mois et périmètres crâniens cités | Valeurs examinées concordantes : stature F5=109,4/M5=110,0/F15=161,7/M15=169,0 cm; périmètres F5=49,9/M5=50,7 cm. |
| Fait externe vérifié | NHANES2021–2023 table 7 | 40 valeurs adultes P05/P50/P95 et 2 absences P95≥80 ans concordent avec le JSON; échantillon États-Unis, pas norme mondiale. |
| Approximation acceptable déclarée | Formes 5/15/30/75 et interpolation | Ancres artistiques; le slider stage n’est pas une échelle d’âge linéaire en années. Ne pas inventer un âge clinique pour 0,5. |
| Hypothèse à tester | Transport proportionnel des muscles/âge et masques anatomiques | Pas de validation des distributions/coefficients individuels; anthropométrie de quelques tours ne suffit pas. |
| Choix artistique | Silhouettes, amplitudes faciales, courbure fibres, poses et visèmes | Valeurs utiles au modelage mais non estimation de graisse/muscle ni identification émotionnelle objective. |
| Erreur établie | Calibrage stature à partir de pose osseuse | Mesure posée non comparable au protocole de stature debout; SCI-002 reproduit. |
| Erreur numérique | Métrique section et gradient différents | Le repos peut subir une force artificielle; ANI-013 reproduit, correction mathématique nécessaire. |
| Erreur de métrique | Volume joue depuis flux sur patch ouvert | Proxy linéarisé ne certifie pas conservation de volume tissulaire; ANI-025. |
| Erreur de convention | Convergence ARKit perdue | Deux coefficients yeux indépendants peuvent s’annuler; couverture déclarée à requalifier. |
| Limite de modèle | Dentition lactéale→permanente brutale | Rendu intermédiaire non mixte; données provisoires ne justifient pas une validité pédiatrique. |
| Limite de simulation | XPBD native et répulsion foule | Implémentation réelle mais ni matériaux/contacts universellement validés, ni simulation sociale calibrée. |

## Fiches d’incohérences scientifiques

Les fiches SCI-002, SCI-007, ANI-009, ANI-013/014, ANI-024/025 et GRM-012/014/017 du registre indiquent chacune implémentation, fichier/lignes, principe, nature du défaut ou de l’hypothèse, conséquences, méthode de correction, limites et confiance. Une correction qui rétablit un invariant numérique n’établit pas à elle seule la validité biologique. Les erreurs de protocole QA SCI-010 et GRM-013 imposent de refaire les validations avant d’accepter des conclusions anatomiques.

| ID | Gravité | Constat | Validation |
| --- | --- | --- | --- |
| GRM-017 | P1 | La simulation actuelle de robe dépasse son seuil accepté de pénétration | Reproduit Blender 5.2 |
| SCI-002 | P1 | Le calibrage anthropométrique prend la pose courante pour une stature | Reproduit Blender 5.2 |
| SCI-010 | P1 | Les vérifications régionales utilisent des centres non évalués et un échantillon tronqué | Causes reproduites; faux verdict possible démontré |
| ANI-009 | P2 | ARKit perd les mouvements oculaires indépendants et surestime leur couverture | Reproduit par sonde indépendante Blender 5.2 |
| ANI-013 | P2 | La pénalité de section n’utilise pas la même quantité au repos et en gradient | Reproduit par sonde indépendante Blender 5.2 |
| ANI-014 | P2 | Le solveur de correctifs ne certifie ni convergence ni validité du résultat | Démontré par analyse statique |
| ANI-024 | P2 | La dentition change brutalement et ne représente pas la dentition mixte | Démontré par analyse statique |
| ANI-025 | P2 | Le flux local des joues est présenté comme un volume de tissu | Démontré par analyse statique |
| GRM-012 | P2 | Domaine numérique physique exposé plus large que le domaine justifié | Risque documenté / domaine non validé |
| GRM-014 | P2 | Proximité à la normale de face utilisée comme intérieur géométrique sans domaine garanti | Risque documenté / domaine non validé |
| SCI-007 | P4 | La génération des formes n’est pas une validation de populations humaines | Limite démontrée par les algorithmes; aucune erreur clinique revendiquée |

## Validation externe réalisée

Consultation le 25 novembre 2026. Aucune donnée du code n’a été envoyée aux services web; requêtes documentaires et URLs publiques uniquement.

- Fryar C.D., Gu Q., Afful J., Carroll M.D., Ogden C.L., 25 juin 2025. NCHS, Anthropometric Reference Data for Children and Adults: United States, August 2021–August 2023. DOI 10.15620/cdc/174595. Les 40 valeurs publiées de P05/P50/P95 des sept classes adultes, ainsi que les deux absences P95 après 80 ans, concordent avec le JSON. [Table 7](https://stacks.cdc.gov/view/cdc/174595/cdc_174595_DS1.pdf). Ce contrôle valide la transcription, pas les formes.
- OMS, tables 2006 de stature et périmètre crânien 0–5 ans; référence 2007 stature 5–19 ans. Valeurs stature examinées : F5=109.4, M5=110.0, F15=161.7, M15=169.0 cm; périmètres crâniens F5=49.9 et M5=50.7 cm. URLs officielles dans les JSON, ouvertes lors de l’audit; pas de population régionale supplémentaire inférée. [Tables OMS stature](https://www.who.int/tools/child-growth-standards/standards/length-height-for-age).
- NCHS/NHANES, mai 2021, Anthropometry Procedures Manual §3.4.3 : protocole debout pertinent à SCI-002. [Manuel](https://stacks.cdc.gov/view/cdc/127207/cdc_127207_DS1.pdf).
- Velemínská et al., 17 décembre 2022, Scientific Reports 12:21821, DOI 10.1038/s 41598-022-26376-8. Tendances de vieillissement facial qualitativement compatibles avec les indices utilisés; ni coefficients ni exactitude individuelle de HumanLoom n’en découlent. [Article primaire](https://doi.org/10.1038/s41598-022-26376-8).
- Loper et al. (2015), SMPL, ACM TOG 34(6) : modèle corps appris et protocole quantitatif de comparaison, utile comme méthode de validation et non recommandation de redistribution de son asset. [Site des auteurs](https://smpl.is.tue.mpg.de/).

Les accès directs PMC/PubMed ont parfois renvoyé reCAPTCHA ou une page vide. Une recherche complémentaire a fourni des extraits primaires indexés (méthodes/résultats et notices) de Ng 2016, Zheng 2023, Rask-Andersen 2019 et du corrigendum Janssen 2014 : voir complément ci-dessous. Cela reste distinct de la relecture intégrale de chaque article; ne pas dire bibliographie intégralement validée. Pas de calibration clinique indépendante, pas de jugement d’identité/population sur images. Aucun accès ou installation MPFB effectué. Les constructeurs nécessitant des entrées de validation historiques n’ont pas été exécutés.


## Complément bibliographique externe vérifié

Ces sources ont été ouvertes/recherchées le 25novembre 2026. Les pages primaires indexées, et non des synthèses secondaires, ont été utilisées. Aucun coefficient des équations n’est recommandé comme amplitude de déformation.

| Référence primaire | Éléments effectivement contrôlés et implication |
|---|---|
| Ng B.K., Hinton B.J., Fan B., Kanaya A.M., Shepherd J.A. (2016), Clinical anthropometrics and body composition from 3Dwhole-body surface scans, European Journal of Clinical Nutrition 70:1265–1270, publication enligne 22juin 2016. DOI[10.1038/ejcn.2016.109](https://doi.org/10.1038/ejcn.2016.109), [PMC5466169](https://pmc.ncbi.nlm.nih.gov/articles/PMC5466169/). | Méthodes/résultats indexés lus :39 participants calibration et 37validation; le comparateur de validation est BIA non contrôlée, pas DXA externe. Justifie segmentation et besoin de protocole, pas inversion univoque composition→surface. Le JSON du projet ne copie pas ces équations. |
| Zheng Y., Long Z., Zhang X., Hahn J.K. (2023),3DBody shape for regional and appendicular body composition estimation, Proc.SPIE12464:124642C, enligne 3avril 2023. DOI[10.1117/12.2653964](https://doi.org/10.1117/12.2653964), [notice primaire](https://pubmed.ncbi.nlm.nih.gov/37456532/). | Dataset méthodes indexées :161 personnes,60hommes/101femmes,18–56 ans, cinq régions et DXA. L’abstract distingue masse maigre de masse musculaire et l’utilise comme approximation. La séparation conceptuelle du projet est pertinente; ces données ne calibrent pas ses amplitudes enfants/seniors. |
| Rask-Andersen M., Karlsson T., Ek W.E., Johansson Å. (2019), Genome-wide association study of body fat distribution identifies adiposity loci and sex-specific genetic effects, NatureCommunications 10:339,21janvier 2019. DOI[10.1038/s 41467-018-08000-4](https://doi.org/10.1038/s41467-018-08000-4), [notice primaire](https://pubmed.ncbi.nlm.nih.gov/30664634/). | Nombre 362499 et compartiments bras/jambes/tronc confirmés surabstract et discussion indexés. La mesure est estimée parimpédance segmentale. Cela soutient distinction quantité/répartition et variabilité, sans fournir de coefficient de géométrie HumanLoom. |
| Janssen I., Heymsfield S.B., Wang Z.M., Ross R. (2000), Skeletal muscle mass and distribution in 468men and women aged 18–88yr, Journal of Applied Physiology 89:81–88. DOI[10.1152/jappl.2000.89.1.81](https://doi.org/10.1152/jappl.2000.89.1.81). Corrigendum 15mai 2014,116:1342, DOI[10.1152/japplphysiol.zdg-1052-corr.2014](https://journals.physiology.org/doi/full/10.1152/japplphysiol.zdg-1052-corr.2014). | Notice et corrigendum lus viaindex primaire. Le correctif inverse l’attribution hommes/femmes de certaines régressions enfigure 4. Le dépôt avertit de l’erratum et ne transpose pas ces nombres; comportement prudent à conserver. |
| NCHS, DXX_J, documentation NHANES2017–2018 publiée mars 2020. [Documentation officielle](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXX_J.htm). | Éligibilité 8–59 ans, compartiments gras/maigre/contenuminéral confirmés. Les exclusions et limites de table excluent certaines morphologies extrêmes. La réserve du projet concernant 5et 75 ans est correcte. |
| OpenStax, Anatomy and Physiology 2e, §11.5 et §8.1. [Muscles du membre supérieur](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs). | Organisation de ceinture, bras et muscles de surface examinée dans source. Pertinent pour nommer des domaines et repères; ne fournit ni les masques ni les millimètres du générateur. Les rayons manuels et centres surfaciques restent des approximations à revue anatomique. |

Le document RECHERCHE_PEAU décrit des propositions non implémentées : il ne faut donc pas auditer un futur HL Skin comme s’il existait. La texture de plis Displace est effectivement présente, mais n’est pas un BSSRDF spectral ou un modèle biophysique de peau. De même, le recours documentaire à STAR ouSMPL ne valide pas paranalogie la compression SVD locale des contrôles HumanLoom; leur validation surscans et leurs correctifs appris répondent à un autre protocole. La méthode de compression actuelle doit se justifier par ses propres erreurs géométriques et son coût.

## Justesse scientifique et bonnes implémentations à préserver

- Le noyau hélicoïdal `groom_fibers.py:6-24` est une intégration analytique d'un repère de tige à courbure/torsion constantes. La longueur continue est bien le paramètre d'arc; la ligne polygonale l'approche par cordes, avec borne de rotation de segment~0,2rad dans le domaine validé. Les choix κ=900 nature² et τ=κ(2,25−2nature) sont empiriques artistiques et le texte le reconnaît. Ils ne doivent pas être vendus comme loi biologique. La renormalisation des guides après coiffage impose la longueur polygonale souhaitée; elle peut néanmoins invalider une distance de dégagement déjà projetée, d'où test collision après toute la chaîne.
- Le réglage nature indépendant du diamètre, de la couleur et des origines des personnes est une séparation saine. [Lasisi et al., 1 juin 2021, Scientific Reports 11:11535, DOI10.1038/s 41598-021-90409-x](https://doi.org/10.1038/s41598-021-90409-x) fournit des méthodes de phénotypage quantitatif; il ne démontre pas les fonctions κ(nature)/τ(nature) choisies dans HumanLoom.
- La densité artistique 180 cheveux/cm² et la conversion × 10000 vers m² sont cohérentes dimensionnellement. [Hu, Tu, Yang, 10 mai 2022, Clin Cosmet Investig Dermatol 15:843–849, DOI10.2147/CCID.S365670, PMID35592733](https://pubmed.ncbi.nlm.nih.gov/35592733/) montre que région et méthode modifient la mesure; l'étude porte sur adultes chinois. La doc groom reconnaît déjà ces limites. Il s'agit d'un ordre de grandeur plausible, pas d'une population universelle ni d'une calibration de masque anatomique.
- XPBD est pertinent pour des tiges et tissus interactifs. Le choix des groupes natifs limite la maintenance d'un solveur personnalisé; documentation explicite du mode suivi sans gravité et du caractère expérimental est une bonne pratique. Les coefficients Bendiness ne sont pas présentés comme Young en Pa : préserver cette distinction.
- Échantillonnage des guides par aire×poids, coordonnées barycentriques uniformes dans le triangle par repli du carré, RNG local avec graine et gardes NaN/inf sont de bons choix. Les masques canoniques métriques restent artistiques, pas des modèles d'implantation anatomique individuels. Les masques peints et les guides sculptés sont conservés hors reconstruction explicite.
- Matériaux groom indépendants, cleanup des ressources détenues, prévalidation JSON complète avant création, refus de remplacer des couches existantes et rollback des nouvelles couches sont plus solides que les équivalents vêtements : réutiliser ces principes, pas toute la monolithe.
- Le test groom qualité vérifie réellement deux dependency graphs VIEWPORT/RENDER et conserve la sculpture; c'est une validation de comportement plus forte qu'une assertion sur le curseur. Les tests de reopen et de cache emballé sont utiles même si leurs fixtures externes limitent reproductibilité.


## Science et limites de validation externe

La source de dimensions antérieures existe : Ahmad Alsahli, Mohammad Qali, Jagan Kumar Baskaradoss, Dana AlOuda, Mubarak Alsaeed, 19 novembre 2025, *Maxillary Anterior Teeth Dimensions: A Biometric Analysis in a Kuwaiti Population*, Clinical, Cosmetic and Investigational Dentistry 17:539–548, DOI10.2147/CCIDE.S551820, https://pmc.ncbi.nlm.nih.gov/articles/PMC12640573/ . Les tables 2/3 consultées correspondent aux nombres JSON (par exemple centrale homme 8,94× 10,36 mm/femme 8,77× 9,57 mm). Population 126adultes koweïtiens, mesure clinique couronne sur modèles résine : aucune validation des enfants, molaires, gencives, langue ou géométrie complète n’en découle. Le résumé et table 2 donnent effectivement des écarts-types divergents; le JSON signale correctement cela. Ne pas transformer moyenne par sexe en prédicteur individuel clinique; conserver provenance et limites.

Le pivot mandibulaire JAW_HINGE(0,55;0,30), limites regard 45°/35°, amplitudes linguales et couplage paupière 0,30 sont explicitement provisoires. Aucun diagnostic d’erreur scientifique n’est déduit de leur seule nature empirique : ce sont des choix artistiques. La mâchoire est une charnière simple, pas modèle TMJ à translation; adapter la promesse fonctionnelle, puis calibrer si exigence biomécanique. L’interpolation sexuelle est un morph artistique entre références, pas loi physiologique.

ARKit est validé contre documentation officielle Apple, ce qui établit bien le sens gauche/droite du sujet et des coefficients distincts par œil; la conversion actuelle échoue à les préserver (ANI-009). Les visèmes sont des poses artistiques, leur liste de mémoire ne constitue pas conformité certifiée MPEG-4. Aucun texte de norme non accessible n’a été fabriqué. FACS décrit des unités d’action; les intensités artistiques 0–1 ne deviennent pas intensités mesurées FACS ni preuve d’émotion ressentie. La géométrie sourire doit être contrôlée, sans interprétation clinique.

Les aires PCA sont des proxys de moments et pas des surfaces de section exactes; une densité de maillage différente change les moments. Les plis nouveaux et les tests de normales détectent des défauts locaux, pas toutes les intersections de triangles. Le solveur minimise une énergie graphique empirique; aucune simulation de matériaux, masses/forces ou conservation de volume complète n’est implémentée dans ce domaine. Le flux local des joues ne prouve pas conservation tissulaire (ANI-025).


## Incohérences et limites : fiches argumentées

## GRM-017 — La simulation actuelle de robe dépasse son seuil accepté de pénétration

**Catégorie.** fonctionnel, physique numérique

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/cloth_sim.py:21; extension/cloth_sim.py:67; extension/garments.py:374; tools/validate_cloth_sim.py:164; CONCEPTION_V4.md:90

**Implémentation et description.** tests/validate_cloth_sim.log, Blender 5.2.0LTS hash fbe 6228777e7, S2b FAIL : défaut/marche, profondeur jupe 16,6 mm contre seuil 15 mm; femme jeune/marche 10,7 mm et corsage 7,7 mm. S1 vingt pièces/morphologies passe, S2a finitude/stabilité passe, S3 reproductibilité bit exacte passe, S4 réouverture aux images 8/20/40 écart 0 passe, S5 opérateurs passe. La mesure historique 9,5 mm du document n'est pas retrouvée sur cet arbre et environnement.

**Cause racine.** Le montage/réglage courant ne couvre pas le contact défaut/marche; la cause numérique précise de la pénétration n’a pas été établie.

**Preuves.** tests/validate_cloth_sim.log : Blender 5.2.0LTS hash fbe 6228777e7, S2b FAIL, défaut/marche jupe 16,6 mm>15 mm;corsage pire 7,7 mm. S1/S2a/S3-rejeu/S4/S5 passent;S4 écarts 0 aux images 8/20/40. Cause du différentiel historique 9,5 mm non établie;durées concurrentes non benchmarks. Le rejeu séquentiel sans autre tâche audit (tests_solo/validate_cloth_sim.log) échoue également sur S2b; les autres S1/S2a/S3/S4/S5 passent, sans que S3 prouve deux recalculs indépendants.

**Conditions de reproduction.** script existant validate_cloth_sim.py, snapshot identique,40 frames, background factory-startup offline threads 2. Le test tourne en parallèle d'autres vérifications; ses durées ne sont pas qualifiées de benchmarks.

**Conséquences actuelles et futures.** critère fonctionnel artistique utilisateur non satisfait, tissu peut traverser les jambes; fonctionnalité expérimentale ne suffit pas à rendre ce défaut acceptable automatiquement.

**Correction recommandée.** isoler première frame/zone de contact, vérifier collider évalué et rayon, contacts de segments/faces et convergence; préserver baseline et ajuster montage/géométrie/solveur sur justification. Ne pas augmenter le seuil pour obtenir vert. Le seuil 15 mm est une tolérance artistique et non une limite biomécanique.

**Alternatives.** désactiver simulation pour plans incompatibles et utiliser pose/retouche explicite, comme limitation transitoire visible. Effort : diagnostic 1–3 jours, correction à estimer après cause; régression moyenne à élevée. Dépendances : GRM-005/012/013/014. Validation : scénario défaut/marche <=15 mm et toute matrice actuelle toujours satisfaite, course/saut ajoutés si annoncés; vraie surface évaluée en rendu et cache relu.

**Effort estimé.** diagnostic 1–3 jours, correction à estimer après cause; régression moyenne à élevée

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** GRM-005/012/013/014

**Critères de validation.** scénario défaut/marche <=15 mm et toute matrice actuelle toujours satisfaite, course/saut ajoutés si annoncés; vraie surface évaluée en rendu et cache relu.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## SCI-002 — Le calibrage anthropométrique prend la pose courante pour une stature

**Catégorie.** Scientifique / fonctionnel

**Gravité.** P1

**Confiance.** Élevé

**Statut de validation.** Reproduit Blender 5.2

**Fichiers et lignes.** extension/measurements.py:45; extension/__init__.py:544; extension/__init__.py:728

**Implémentation et description.** measure() utilise tout le maillage évalué, y compris armature et correctifs de pose. Son étendue sur Z local devient la projection de la silhouette posée. Les opérateurs de stature comparent cette projection à une mesure debout de population et appliquent une échelle uniforme au corps.

**Cause racine.** Absence de séparation entre mesure géométrique évaluée en pose et protocole de stature au repos.

**Preuves.** science_probe.json : humain neutre 1.6383725856430829 m; après rotation X de root à 90°, 0.30572327971458435 m. Pour revenir à la même référence, le facteur calculé est 5.359005003389427. La formule de calibrage est directement présente aux lignes 547 et 731.

**Conditions de reproduction.** Créer humain, skeleton.install; mesurer; tourner root de pi/2; réévaluer; appliquer stature source ou percentile.

**Conséquences actuelles et futures.** Un clic peut agrandir fortement un personnage animé; les écarts à NHANES deviennent sans signification anthropométrique. La mesure de boîte elle-même est correcte pour la projection annoncée; c’est son emploi comme stature sans précondition qui est fautif.

**Correction recommandée.** Ajouter mesure morphologique indépendante de la pose (évaluation temporaire à repos, restaurée transactionnellement, ou copie d’évaluation sans déformation de pose) et étiquette distincte pour l’étendue en pose. Refuser calibrage en présence de rig animé tant que cette séparation n’est pas réalisée. Enregistrer le protocole et les limites de posture A.

**Alternatives.** Voir recommandation.

**Effort estimé.** 2–4 jours

**Risque de régression.** Modéré

**Dépendances.** Aucune

**Critères de validation.** Même calibrage à plusieurs frames/poses donne même échelle morphologique; pose/action/constraints restaurées exactement après succès et exception; référence repos traitée en unités et parent transformés.

**Références externes.** [NCHS/NHANES, Anthropometry Procedures Manual, mai 2021, §3.4.3](https://stacks.cdc.gov/view/cdc/127207/cdc_127207_DS1.pdf)

## ANI-009 — ARKit perd les mouvements oculaires indépendants et surestime leur couverture

**Catégorie.** Visage / conformité

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/face.py:53–56,81–98,120–126,232–233

**Implémentation et description.** Les huit coefficients du regard sont ramenés à un yaw/pitch commun. Une convergence bilatérale s’annule. Ils sont pourtant tous classés comme couverts par des os, avec un poids de 1 dans le score.

**Cause racine.** Le modèle de pose à deux angles ne peut pas exprimer tous les mouvements annoncés; le score repose sur la présence de noms.

**Preuves.** arkit_to_pose({eyeLookInLeft: 1, eyeLookInRight: 1}) retourne _gaze = [0, 0]. La documentation Apple distingue les mouvements de chaque œil.

**Conditions de reproduction.** Fournir une convergence bilatérale ou un mouvement vertical d’un seul œil.

**Conséquences actuelles et futures.** Expression du regard incorrecte et métrique de compatibilité trompeuse; pas une erreur de la documentation Apple.

**Correction recommandée.** Exprimer yaw et pitch par œil, ou un modèle incluant la vergence avec limites explicites. Publier une couverture par capacité testée plutôt qu’une pondération non calibrée.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Activer séparément les huit coefficients, puis tester convergence et divergence bilatérales; comparer les axes des os aux résultats attendus. Marquer les capacités absentes comme approximatives ou non couvertes.

**Références externes.** Apple, ARFaceAnchor.BlendShapeLocation, documentation consultée le 25-11-2026 (date de publication non fournie) : https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation

## ANI-013 — La pénalité de section n’utilise pas la même quantité au repos et en gradient

**Catégorie.** Correctifs / mathématiques

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Reproduit par sonde indépendante Blender 5.2

**Fichiers et lignes.** extension/animation/correctives_solver.py:8–12,70–78; tools/rig_solver.py:58–66; tools/rig_metrics.py:17–21

**Implémentation et description.** section_area au carré vaut λ1·λ2, tandis que section_grad utilise e 2 = λ1·λ2 + λ1·λ3 + λ2·λ3. Une tranche d’épaisseur non nulle possède λ3 > 0 : le repos lui-même a alors un résidu et un gradient non nuls. Cette covariance n’est pas non plus une aire de contour polygonal absolue.

**Cause racine.** Un invariant de covariance 3D remplace un produit de deux variances sans adapter la référence de repos.

**Preuves.** Sonde à six points symétriques : référence au carré = 0,4444444; e 2 = 0,5833333; norme du gradient au repos = 0,2484804. Le biais est plus faible pour une tranche presque plane.

**Conditions de reproduction.** Construire une sélection ayant trois variances non nulles; sections = [(selection, section_area(rest))]; appeler section_grad(rest, zeros).

**Conséquences actuelles et futures.** L’optimisation poursuit une quantité différente de celle mesurée. L’importance du biais sur l’asset livré reste à quantifier.

**Correction recommandée.** Utiliser le même invariant au repos et dans le gradient, ou projeter sur un plan puis dériver une aire 2D définie. Vérifier le gradient par différences finies et l’invariance rigide.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 1–3 jours

**Risque de régression.** Modéré à élevé : les correctifs précalculés doivent être régénérés.

**Dépendances.** ANI-012 protège la régénération.

**Critères de validation.** Gradient nul au repos, accord analytique/différences finies, invariance rotation/translation et comportement connu sous changement d’échelle. Comparer les assets après régénération.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-014 — Le solveur de correctifs ne certifie ni convergence ni validité du résultat

**Catégorie.** Correctifs / robustesse numérique

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/correctives_solver.py:31–43,80–112; extension/animation/correctives.py:237–268,293

**Implémentation et description.** Le solveur exécute 400 itérations Adam à pas empirique et retourne les positions sans critère de convergence, finitude, réduction d’énergie ou absence d’intersections. Une arête de longueur de repos nulle entraîne une division par zéro; un tableau pairs vide a une forme incompatible. Le pseudo-inverse régularisé ne contrôle pas son conditionnement.

**Cause racine.** Un solveur artistique à budget fixe est exposé sans rapport de réussite numérique.

**Preuves.** solve retourne directement x. generate compare des résidus d’encodage sommet par sommet, sans accepter ou refuser la validité géométrique globale.

**Conditions de reproduction.** Tester une arête nulle, une région sans triangles adjacents, des morphologies extrêmes et plusieurs échelles; varier pas et budget.

**Conséquences actuelles et futures.** Cibles potentiellement non finies ou invalides et absence de preuve de convergence. Le comportement dépend de constantes dimensionnées pour des mètres.

**Correction recommandée.** Valider les préconditions et publier énergie, résidus, conditionnement et motif d’arrêt. Borner les déplacements et conserver l’ancien résultat si les critères géométriques échouent.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–5 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** ANI-013.

**Critères de validation.** Tester gradients, arêtes nulles, sélection vide et échelles 0,1 / 1 / 10; n’accepter que des résultats finis satisfaisant des critères documentés.

**Références externes.** Sans référence externe nécessaire : preuve issue du code ou de la sonde.

## ANI-024 — La dentition change brutalement et ne représente pas la dentition mixte

**Catégorie.** Anatomie / âges

**Gravité.** P2

**Confiance.** Élevé pour le saut; moyen pour toute interprétation chronologique non promise.

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/dental.py:42–69; extension/data/dental_reference.json:174–199

**Implémentation et description.** Jusqu’au stage 0,5, toutes les dents sont lactéales (20 dents, dimensions antérieures adultes multipliées par 0,8). Juste au-dessus, les 28 dents permanentes et leurs dimensions adultes apparaissent ensemble. Il n’y a ni dentition mixte ni éruption par dent. Ces paramètres sont déclarés artistiques et provisoires.

**Cause racine.** Un interrupteur topologique binaire remplace un processus de remplacement progressif.

**Preuves.** tooth_table sélectionne primary au seuil 0,5 puis choisit une liste globale. L’ADA décrit des éruptions permanentes échelonnées. Le projet n’attribue pas de chronologie clinique validée aux stades intermédiaires.

**Conditions de reproduction.** Comparer les sorties à stage 0,5 et 0,500001; faire varier continûment le stage enfant/adolescent.

**Conséquences actuelles et futures.** Saut du nombre et de la taille des dents; impossibilité de représenter la dentition mixte. Il s’agit d’une limite anatomique et d’une discontinuité fonctionnelle, sans prétendre qu’une garantie clinique existait.

**Correction recommandée.** Exposer un choix de dentition indépendant et explicite, ou ajouter des états par dent avec références d’éruption et dimensions lactéales. Conserver une option adulte sans dents de sagesse comme choix artistique valide.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 3–7 jours

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Rendre le changement topologique explicite et les états mixtes représentables. Documenter populations, incertitudes et limites; ne pas convertir les stades en âges exacts sans calibration.

**Références externes.** American Dental Association, Permanent Tooth Development, ©2012 : https://www.ada.org/-/media/project/ada-organization/ada/ada-org/files/resources/public-programs/give-kids-a-smile/ada_primary_permanent_toothdev_eng.pdf

## ANI-025 — Le flux local des joues est présenté comme un volume de tissu

**Catégorie.** Science / métriques géométriques

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Démontré par analyse statique

**Fichiers et lignes.** extension/animation/face.py:433–470

**Implémentation et description.** smile_metrics somme (déplacement · normale) × aire sur un patch ouvert de rayon 35 mm, avec normales au repos, puis publie joue_volume_net_cm3. C’est un flux normal de premier ordre, pas une mesure exacte de volume de tissu fermé.

**Cause racine.** L’intégrale sur un patch ouvert est interprétée comme une variation de volume sans domaine matériel fermé.

**Preuves.** Le masque local ouvert est défini à 457, le flux à 464 et les noms de volume à 470. Le théorème de divergence nécessite une surface fermée; les faces complémentaires et le mouvement de frontière ne sont pas pris en compte.

**Conditions de reproduction.** Appliquer une translation rigide à un patch dont la normale moyenne est non nulle : le flux peut être non nul alors que le volume matériel reste constant.

**Conséquences actuelles et futures.** Une métrique de déplacement peut être interprétée à tort comme preuve de conservation ou de gonflement du tissu.

**Correction recommandée.** Renommer la sortie comme flux normal intégré et limiter l’interprétation. Si une mesure de conservation est requise, suivre un volume fermé ou un domaine volumique et calculer volume/Jacobien avec invariance rigide.

**Alternatives.** Aucune alternative plus sûre identifiée à coût inférieur.

**Effort estimé.** 0,5 jour pour terminologie; 3–8 jours pour vraie métrique

**Risque de régression.** Modéré : protéger par les cas de non-régression décrits.

**Dépendances.** Aucune.

**Critères de validation.** Vérifier invariance à translation/rotation et facteur k³ sous mise à l’échelle isotrope. Comparer le proxy à une métrique indépendante avant toute affirmation biomécanique.

**Références externes.** MIT, cours 18.02, notes automne 2021, §18.4–18.5, surface fermée et théorème de divergence : https://math.mit.edu/~poonen/02/notes.pdf

## GRM-012 — Domaine numérique physique exposé plus large que le domaine justifié

**Catégorie.** numérique, science, UX

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Risque documenté / domaine non validé

**Fichiers et lignes.** extension/groom.py:234; extension/groom.py:303; extension/groom.py:430; tools/hair_physics22.py:8; docs/groom.md:32

**Implémentation et description.** l'interface accepte Substeps jusqu'à 32, itérations jusqu'à 32768 et toutes fibres/coiffures, alors que le profil intégré et ses cas couverts restent limités. Le manuel 5.2 recommande de rester sous 20 sous-pas à cause d'erreurs d'arrondi dues à l'inverse du carré du pas; augmenter automatiquement ces valeurs ne garantit pas convergence. La documentation du projet décrit honnêtement le caractère expérimental, mais le contrôle de domaine n'est pas dans l'application et les erreurs résiduelles natives ne sont ni lues ni affichées.

**Cause racine.** Les bornes UI exposent un domaine physique large sans garde de domaine ni retour du résidu; le profil historique limité n’est pas repris dans le produit.

**Preuves.** groom.py 234 autorise 32sous-pas; manuel Hair Dynamics 5.2 recommande<20 à cause des erreurs numériques. hair_physics22.py historique valide uniquement 6 cm/8ou 24 points/turn<=.15rad; produit ne reprend pas ces gardes. Documentation groom reconnaît absence de validation générale.

**Conditions de reproduction.** Voir preuve et critères de validation; pas de reproduction runtime additionnelle déclarée.

**Conséquences actuelles et futures.** Limites de domaine, charge ou intégrité de résultat décrites dans la preuve.

**Correction recommandée.** profils validés avec domaine géométrique et tests (longueur, courbure, contact, mouvements), afficher résidu/étirement/racines et avertissement ciblé hors domaine; sous-pas conseillés <=19, expérimentation supérieure explicite; tests de convergence et référence numérique, pas une loi Young→Bendiness improvisée.

**Alternatives.** Voir recommandation; éviter une refonte complète.

**Effort estimé.** 2–5 jours; risque faible à moyen

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** grille taux d'erreur, convergence, collisions, export/replay, tout profil affiché comme validé a les preuves associées.

**Références externes.** [Blender Foundation, Hair Dynamics, manuel 5.2, consulté le 25 novembre 2026](https://docs.blender.org/manual/id/5.2/modeling/geometry_nodes/simulation/hair_dynamics.html); [Miles Macklin, Matthias Müller, Nuttapong Chentanez, XPBD: Position-Based Simulation of Compliant Constrained Dynamics, 10 octobre 2016](https://mmacklin.com/xpbd.pdf) — DOI 10.1145/2994258.2994272

## GRM-014 — Proximité à la normale de face utilisée comme intérieur géométrique sans domaine garanti

**Catégorie.** algorithmique, précision

**Gravité.** P2

**Confiance.** Élevé

**Statut de validation.** Risque documenté / domaine non validé

**Fichiers et lignes.** extension/garments.py:594; extension/garments.py:609; extension/garments.py:614; extension/garments.py:428; tools/validate_cloth_sim.py:123

**Implémentation et description.** (p-nearest_point).dot(nearest_face_normal)<0 est un test local à la face la plus proche, valable dans un voisinage régulier et orienté. Il n'est pas un prédicat d'intérieur général pour maillage ouvert/non-manifold, auto-intersecté, normal incohérente, ou près d'arêtes/concavités. Le corps et les zones d'aisselle peuvent déjà s'auto-intersecter. fit_report ne re-mesure ni les faces traversantes ni le résultat final après projection; le seuil moyen 0,1 m peut masquer quelques sommets très éloignés, et >=20% intérieur est rejeté après avoir déjà modifié l'import.

**Cause racine.** Le signe de la normale locale du triangle le plus proche est assimilé à un prédicat d’intérieur général et sert aussi d’oracle aux tests.

**Preuves.** fit_report606–629 :signe normal nearest face, déplacement puis statut sur statistiques AVANT ajustement;aucune intersection de faces ni mesure après. Même oracle dans principaux tests. groom_probe diagnostic repos 45 cm :2/20 guides>0,5 mm,max 2,536 mm (normales locales,segments<=2 mm,zone racine 2 mm exclue), à traiter comme approximation.

**Conditions de reproduction.** Voir preuve et critères de validation; pas de reproduction runtime additionnelle déclarée.

**Conséquences actuelles et futures.** faux intérieurs/extérieurs, statut ok pour faces traversant le corps, corrections sur mauvais voisin; répétition du même oracle dans code et tests ne valide pas indépendamment sa justesse.

**Correction recommandée.** vérifier topologie et orientation; pseudo-normales d'arête/sommet pour distance signée ou winding number pour surface fermée, intersections et distances segmentaires/facettes; rapport avant/après avec max/quantiles/localisation, seuils dépendant de la fonction de pièce; indéterminé explicite pour surface non qualifiée.

**Alternatives.** maintenir critère rapide comme diagnostic approximatif documenté, validation exacte à la demande. Effort : 3–6 jours; risque moyen, coût supplémentaire à mesurer, conserver mode rapide pour aperçu. Validation : références analytiques sphère/cube concave, maillage ouvert et normals inversées, triangle qui traverse le corps sans sommet intérieur.

**Effort estimé.** 3–6 jours; risque moyen, coût supplémentaire à mesurer, conserver mode rapide pour aperçu

**Risque de régression.** Modéré; tests croisés nécessaires

**Dépendances.** Contrats de données et tests indépendants

**Critères de validation.** références analytiques sphère/cube concave, maillage ouvert et normals inversées, triangle qui traverse le corps sans sommet intérieur.

**Références externes.** [Alec Jacobson, Ladislav Kavan, Olga Sorkine-Hornung, Robust Inside-Outside Segmentation using Generalized Winding Numbers, ACM TOG 32(4), article 33, juillet 2013](https://doi.org/10.1145/2461912.2461916) — DOI 10.1145/2461912.2461916

## SCI-007 — La génération des formes n’est pas une validation de populations humaines

**Catégorie.** Scientifique / amélioration du modèle

**Gravité.** P4

**Confiance.** Élevé

**Statut de validation.** Limite démontrée par les algorithmes; aucune erreur clinique revendiquée

**Fichiers et lignes.** tools/experimental_growth_field.py:74; tools/build_age_control_transport.py:35; tools/derive_anthropometric_profiles14.py:23; tools/regional_muscle_fields18.py:30; extension/data/physique-references.json:3; extension/age_shapes.py:16

**Implémentation et description.** Les formes combinent des références artistiques MakeHuman/Studio, des amplitudes de surface et des ajustements de quelques circonférences. Les quatre stades 5/15/30/75 sont interpolés; la trajectoire, covariance des dimensions, diversité et masse de tissu ne sont pas ajustées à une base longitudinale. Les avertissements actuels sont honnêtes : l’absence de calibration n’est pas une erreur pour une commande artistique.

**Cause racine.** Objectif de modélisation artistique, distinct d’un modèle probabiliste/anatomique validé.

**Preuves.** Coefficients enfant .4 muscles, retrait yeux .002 m/rayon .92, exponents .8/.28 et amplitude vieillissement codés comme choix artistiques; population ANSUR limitée militaires adultes, normalisation linéaire stature explicitement assumée; aucun jeu de validation clinique dans le domaine analysé.

**Conditions de reproduction.** Comparer prétention éventuelle de fidélité aux données de validation indépendantes; ne pas déduire exactitude biologique d’un rendu ou d’une stature médiane.

**Conséquences actuelles et futures.** Résultats utilisables comme personnages artistiques, validité clinique et trajectoires d’âge non établies. Une note scientifique unique sans séparer exactitude des données et validation du modèle serait trompeuse.

**Correction recommandée.** Préserver les mentions artistiques. Définir un domaine (âge/population/posture) et un protocole avant calibration avancée; comparer dimensions et surfaces à un jeu autorisé distinct, quantifier erreurs par sous-groupe et incertitude; vérifier covariance sans constituer un individu artificiel de percentiles marginaux. S’inspirer de la méthode de validation de modèles appris, sans importer leurs assets/licences par défaut.

**Alternatives.** Voir recommandation.

**Effort estimé.** 2–8 semaines pour premier protocole/données autorisées; calibration complète non chiffrable sans périmètre

**Risque de régression.** Faible si protocole seul; élevé si remplacement des formes

**Dépendances.** Aucune

**Critères de validation.** Rapport séparant références transcrites, validité du protocole, modèle ajusté et généralisation; erreurs sur jeu indépendant jamais utilisé pour doser les champs.

**Références externes.** [Velemínská J., Kožejová Jaklová L., Kočandrlová K., Hoffmannová E., Koudelová J., Suchá B., Dupej J. (2022), Scientific Reports 12:21821](https://doi.org/10.1038/s41598-022-26376-8) — DOI 10.1038/s 41598-022-26376-8; [Loper M., Mahmood N., Romero J., Pons-Moll G., Black M. (2015), SMPL: A Skinned Multi-Person Linear Model, ACM TOG 34(6)](https://smpl.is.tue.mpg.de/)

## Comparateurs utiles et limites de transfert

MPFB documente une topologie stable, des joint-cubes, helpers de vêtements et sous-rigs; cela illustre l’intérêt d’un contrat de repères/attaches explicite. CharMorph expose le choix de partage des matériaux et des modes de fitting : HumanLoom devrait rendre ce partage intentionnel au lieu de couplage silencieux. Ces comparateurs ne sont ni installés ni exécutés ici; aucune supériorité chiffrée n’est inventée. [MPFB, basemesh et helpers](https://static.makehumancommunity.org/mpfb/docs/assets/concept_basemesh_and_helpers.html), [MPFB, sous-rigs](https://static.makehumancommunity.org/mpfb/docs/rigging_mesh_assets.html), [CharMorph, options de matériaux](https://github.com/Upliner/CharMorph/blob/master/library.py), [CharMorph, fitting](https://github.com/Upliner/CharMorph/blob/master/assets.py).

SMPL sert de comparateur méthodologique : modèle ajusté et évalué sur données de corps, sans qu’il faille reprendre son asset, ses conditions d’usage ou son architecture dans HumanLoom. Ne pas confondre vraisemblance statistique et validité d’un individu. Pour une future calibration : définir population, âge, posture et unités, séparer entraînement/validation, reporter erreur par sous-groupe et incertitude, documenter droits et biais d’échantillonnage.

## Ce qui n’a pas été validé extérieurement

Toute la bibliographie historique n’a pas été relue intégralement. Les accès bloqués à un article sont explicités dans la note scientifique; aucune référence inaccessible ne sert de preuve unique. Les sources ouvertes servent aux principes décrits, pas à confirmer les coefficients privés du code. Pas de scan 3D indépendant, pas d’expertise clinique instrumentée, pas de mesure de propriétés de cheveux/tissu d’échantillons réels. Validité scientifique globale : **non vérifiable en l’état**, exactitude de plusieurs références transcrites : vérifiée. Aucune donnée privée ni code n’a été envoyé au web.


---

# 07 — Performances et optimisations

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Périmètre des mesures

Windows 11, Intel Family 6 Model 165 Stepping 5,20processeurs logiques; Blender 5.2.0LTS fbe 6228777e7, Python 3.13.13, NumPy 2.3.4. Le nom commercial exact du CPU et RAM totale n’ont pas été obtenus (requêtes CIM refusées); aucune valeur n’est inventée. Les tests de suite étaient parallèles, deux processus Blender à 2 threads : leurs durées ne sont pas des benchmarks comparables. La session Blender de l’utilisateur et les charges système externes n’ont pas été arrêtées. Un banc « isolé » signifie absence d’autre tâche d’audit concurrente, pas machine dédiée certifiée au repos.

Le graphe courant compte 7053 nœuds/10074 liens. Le test de référence `validate_human_nodes` a mesuré 16,8 ms cage et 63,8 ms Subsurf 1 dans la première suite, avec lecture to_mesh incluse. Ces chiffres sont une observation sous charge; les ratios au moteur historique ne constituent pas un gain causal isolé. Les bornes de budgets mémoire doivent être calculées avant allocation, notamment pour le groom dont le nombre de points réel est sous-estimé× 9,5 dans la sonde longue/lisse.

## Banc complémentaire reproductible

Résultats bruts et échantillons : `preuves/benchmark.json`; protocole/script joints. Première création : 398.4 ms (une mesure, pas médiane). Corps des défauts de sockets (`sex=0`, `age=2`), épaules alternées−0,3/+0,3; cinq échauffements puis trente mesures. Le coût inclut écriture du paramètre, update/depsgraph, to_mesh, extraction foreach_get et libération. Ces mesures CPU ne sont pas des FPS du viewport.

| Cas | Sommets du corps évalué | Médiane ms | p 95 ms | Coordonnées finies |
| --- | --- | --- | --- | --- |
| native_cage | 10582 | 11.51 | 12.87 | True |
| native_subsurf1 | 42342 | 49.74 | 52.27 | True |
| native_subsurf2 | 169362 | 104.52 | 107.96 | True |
| rig_subsurf1 | 42342 | 57.31 | 62.61 | True |
| rig_shirt_clearance_off | 42342 | 56.91 | 60.35 | True |
| rig_shirt_clearance_on | 42342 | 73.17 | 78.28 | True |

Les variantes vêtement changent le coût du depsgraph; la géométrie extraite demeure celle du corps. Une seule chemise, aucun rendu. Les résultats ne mesurent pas le coût de l’évaluation de toutes pièces et fibres d’une scène complète.

| Agents | Frames simulées | Répétitions après échauffement | Médiane secondes | Résultat fini |
| --- | --- | --- | --- | --- |
| 10 | 120 | 3 | 0.01635 | True |
| 50 | 120 | 3 | 0.05414 | True |
| 150 | 120 | 3 | 0.22544 | True |
| 300 | 120 | 3 | 0.72399 | True |

Le banc foule utilise le tirage et planificateur natifs, seed 6 et 120 frames; la proportion de comportements est celle du défaut. Aucun datablock de foule, animation NLA ni rendu créé pour ce tableau. Il diffère du banc agent de piétons tous marcheurs : ne pas comparer leurs durées comme un gain.

| Optimisation rattachée au projet | Bénéfice attendu | Coût / compromis / risque | Validation requise |
| --- | --- | --- | --- |
| INT-006 : partager graphe/image immuables | Moins de chargements et mémoire sur plusieurs créations; gain non mesuré | 1–3 j; rendre single-user avant édition; risque partage involontaire | N=1/10/100; RAM/fichier/déformation identique et indépendance. |
| SCI-008 : chemin de coupe spécialisé | Éviter topologie/rapport complet jusqu 29 fois | 1–3 j; invalider sur topologie/modifiers; conserver positions réévaluées | Résidu≤1e-5m et temps médian/p 95. |
| GRM-011 : budget exact points/curves | Prévenir allocations massives et blocage | 0,5–1 j; aucune réduction silencieuse de précision | Test limite sans allouer 50millions de points. |
| GRM-015 : KDTree robe / pré-calculs téléphone | Réduire recherche exhaustive ou évaluation bpy répétée | 1–4 j; tolérance de nearest conservée, frames/poses identiques | Comparer indices exacts, RMS/max et temps, y compris égalités. |
| ANI-022 : voisinage spatial foule | Passer O(N²) à coût local si densité bornée | 3–5 j; conserver contacts symétriques; pire cas dense demeure coûteux | Trajectoires/distance minimale sur graines fixes et collisions adverses. |
| ANI-029 : ne pas calculer poids jetés | Retirer 400 itérations inutiles branche native | 0,5 j; aucun changement de résultat prévu | Empreintes/poids identiques; temps build mesuré avant/après. |
| UI mensurations : cache par révision | Réduire calcul évalué à chaque redraw | 1–3 j; invalidation difficile avec pose, frame, parent et modifiers | Plusieurs vues et Undo; aucun affichage de mesure périmée. |
| Cache retarget corrigé ANI-001 | Réutiliser uniquement résultats sémantiquement identiques | 2–4 j; empreinte plus coûteuse mais nécessaire | Calcul sans cache=avec cache sous toutes variations d’entrée. |

## Règles de décision

Profiler d’abord les étapes séparément : I/O asset, construction datablocks, extraction mesh, calcul NumPy, depsgraph, subdivision et rendu. Rapporter jeux de données, échauffement, répétitions, médiane/p 95 et coût de préparation. Vérifier égalité des résultats avant d’annoncer une accélération. Ne pas réduire précision SVD, résolution des fibres ou itérations physiques pour atteindre une latence sans rapport d’erreur et domaine validé. Les gains du tableau sont attendus, jamais présentés comme obtenus.

Le blocage principal de l’UI est structurel : créations, fitting et foule sont synchrones; le déplacement des appels bpy vers un thread Python serait une mauvaise correction. Utiliser découpage modal/timer sur thread principal ou calcul pur dans un worker, avec annulation et publication transactionnelle. Les sous-processus d’import existants sont un bon modèle pour les tâches autonomes longues.


---

# 08 — Audit fonctionnel et expérience utilisateur

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Recette fonctionnelle par famille

| Fonction | Vérification concrète / portée | Amélioration utile |
| --- | --- | --- |
| Création / duplication | Natif vérifié; indépendance rig/vêtements incorrecte INT-001 | Montrer état complet/invalidé et garantir copie réellement indépendante. |
| Morphologie, sexe, âge, silhouettes | Interpolation artistique; références stature séparées | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Mesures et repères | Unités et topologie contrôlées; pose courante et yeux sous rig problématiques | Distinguer mesure posée, stature morphologique, source et précision technique. |
| Qualité géométrique / relief | Diagnostic limité, pas certificat de solidité ni biologie | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Préréglages / variations | Morphologie conservée; expressions hors périmètre actuel | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Cheveux / pilosité | Courbes natives; XPBD expérimental; budget long lisse erroné | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Rig / yeux / mâchoire / dents | Nominaux testés; contraintes multi-personnages et transitions dentaires à corriger | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Correctifs articulaires | Déformation améliorée; objectif section et transaction recalcul défectueux | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Bibliothèque et import | Pas de contenu utilisateur redistribué; transaction/déduplication incomplètes | Afficher import partiel et récupération du squelette source; transaction locale. |
| Mapping / retargeting / NLA | Pipeline réel; lecture action/cadence/cache altèrent certains résultats | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Visage / ARKit / visèmes | Artistique non calibré; perte de convergence et identité langue | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Animations dérivées | Pas de contact physique garanti; nominal exercé | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Foule | Génération réelle figée; yaw, superposition, clips et régénération à sécuriser | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Vêtements / tenues / import | 19 pièces; import réel; commandes communes incompatibles avec importés | Actions contextuelles selon type de pièce; conserver tenue lors d’échec. |
| Accessoires / préhension | 7 accessoires; transformation monde/local et restauration à corriger | Rendre limites, préconditions et dépendances visibles au moment où elles influencent le résultat. |
| Tissu | Fonction expérimentalement opérationnelle; rollback/mute/dépendances liés défectueux | État expérimental, cache valide/périmé, restauration des choix de correctifs. |

## Problèmes UX directement rattachés au code

Des commandes peuvent sembler agir tout en retournant 0 ou en conservant un état ancien (modifier renommé, cache retarget non spécifique, yeux ignorés). Leur correction passe d’abord par les contrats, pas par de nouvelles infobulles. Les préréglages de modélisation et poses faciales doivent afficher clairement leur portée : une exportation nommée personnage ne doit pas suggérer qu’elle capture toutes les animations et accessoires.

Les imports et remplacements doivent prévisualiser ou préparer le résultat avant de retirer des données. Une robe simulée supprimée doit remettre exactement les états initiaux; désactiver tous les correctifs peut être un compromis temporaire affiché, mais ne doit pas devenir une modification persistante cachée. Une pose automatique de préhension doit mémoriser l’état des doigts/bras et proposer restauration exacte. Les couleurs de galerie doivent piloter la même valeur que shader et fichier de tenue.

Les curseurs actuels sex/age/silhouette sont des contrôles de modèle. Ne pas afficher une estimation clinique de sexe biologique, d’âge réel, de masse ou de composition corporelle depuis ces valeurs. Afficher les références de population seulement dans le contexte de mesure correct. Les scores de mapping/ARKit et diversité doivent dire ce qu’ils mesurent; une heuristique n’est pas une confiance statistique étalonnée.

Pour les traitements longs : progression, annulation, résultat partiel récupérable et message précis. Exemples utiles : « animation convertie à 30fps vers 24fps, durée conservée », «3pièces créées, import refusé sans modifier la tenue », «état de mesure : repos morphologique, référence NHANES table 7 ». Éviter d’exposer l’implémentation technique dans l’usage normal sauf lorsqu’elle explique une limite qui affecte une décision.

## Valeurs par défaut et domaines

Les défauts nominaux sont globalement conservateurs et plusieurs bornes valident float 32. Les limites de champ ne suffisent pas : vitesse/fps, posture, échelle inversible, nombre de points réel, présence de rig et comportement sous combinaisons doivent être validés ensemble. Les bornes de coiffure/XPBD dépassent le petit domaine réellement éprouvé; proposer profils validés et signaler expérimental pour le reste. Les LOD irréversibles doivent rester explicitement régénérables, jamais présentés comme bascule réversible.

## Vérifications ergonomiques non réalisées

Pas de manipulation actuelle par souris de tous les panneaux, pas de revue accessibilité/lecteur écran, pas de test de préférence utilisateur ni de comparaison visuelle systématique des 107 fichiers du paquet. Les anciens PNG sont des ressources et preuves historiques, pas une session UX de cet audit. Les opérateurs appelés en arrière-plan et les faux layouts de tests vérifient certaines conditions, pas la lisibilité réelle. Note UX : NV. Recette future : écran étroit, échelle 1/1,5/2, sélection corps/œil/vêtement/rig, modes Edit/Object, fichier lié, erreur d’import, annulation longue et scènes multiples.


---

# 09 — Tests et validation pratique

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Méthodologie réellement exécutée

Analyse AST/compilation syntaxique de 385 scripts, sans créer de pyc dans le source. Copie runtime/tools/docs puis processus Blender 5.2 séparés, `--background --factory-startup --offline-mode --threads 2 --python-exit-code 1`.77 scripts `validate/check` découverts : première passe 44 processus réussis,25échecs,4ignorés internes,3 historiques exclus,1installation exclue. Les 4ignorés ont besoin d’une bibliothèque d’animation externe; ils ne sont pas comptés comme passes. Les 3exclus ne sont pas supprimés.

Une deuxième copie reçoit les 21 entrées/groupes du registre SEED depuis `validation/` original en lecture seule,222 fichiers soit≈1,306 Gio. Les échecs dus à ces entrées sont rejoués; les résultats originaux restent conservés. 24 résultats de reprise consignés au moment de génération. Résultat effectif le plus récent par nom : {'PASS_PROCESSUS': 67, 'IGNORE_INTERNE': 4, 'ECHEC_PROCESSUS': 1, 'EXCLU_HISTORIQUE': 3, 'TIMEOUT': 1, 'EXCLU_EXECUTION': 1}. Aucun ratio de réussite global n’est présenté comme couverture fonctionnelle : les scopes et oracles diffèrent.

Les premiers processus de suite tournent simultanément : durées et seuils temps sous charge ne prouvent pas performance isolée. Les fichiers de sortie sont dans copies dédiées; les tests historiques peuvent y modifier leurs fixtures locales. Une reprise après interruption ne réécrit pas les résultats déjà consignés. Si une commande a été interrompue avant retour enregistré, aucun succès n’est inféré de son journal partiel.

## Résultats par script

| Test | Passe retenue | État processus | Qualification | Secondes | Fin de journal abrégée |
| --- | --- | --- | --- | --- | --- |
| check_delivery18 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 7.072 | ; Blender quit;  |
| check_groom_continuity25 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 72.73 | ; Blender quit;  |
| check_nature21 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 9.546 | ; Blender quit;  |
| check_review_scenes23 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 4.618 | ; Blender quit;  |
| validate_accessories | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 53.464 | RESULT PASS; Unable to remove directory;  |
| validate_age_dimensions | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 31.204 | ; Blender quit;  |
| validate_age_eye_fit | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.926 | ; Blender quit;  |
| validate_age_geometry | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.723 | ; Blender quit;  |
| validate_age_transitions | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 20.671 | ; Blender quit;  |
| validate_anatomy | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 43.351 | ; Blender quit;  |
| validate_animation_derived | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.49 | OK  L7_operateur_et_panneau {"piste_nla_ajoutee": true, "memes_actions_refusees": true}; RESULT PASS;  |
| validate_animation_derived_library | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.321 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_import | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 35.068 | RESULT PASS; Unable to remove directory;  |
| validate_animation_index | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.403 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_mapping | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 3.645 | OK  M12_dictionnaire_generique pas de nom de rig tiers dans le moteur (le préfixe de convention Mixamo-like est un jeton générique); RESULT PASS;  |
| validate_animation_mapping_library | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.602 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_mapping_ui | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.839 | OK  U7_desenregistrement ; RESULT PASS;  |
| validate_animation_retarget | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.884 | OK  N2_remplacement ; RESULT PASS;  |
| validate_animation_retarget_library | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.283 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_retarget_ui | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 7.706 | OK  R8_desenregistrement ; RESULT PASS;  |
| validate_animation_rigs_a5 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.43 | OK  A4_aucun_nom_de_tiers_dans_le_moteur "mapping.py et retarget.py"; RESULT PASS;  |
| validate_animation_ui | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 6.64 | OK  U10_desenregistrement ; RESULT PASS;  |
| validate_atlas14_measurements | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 16.682 | ; Blender quit;  |
| validate_atlas14_reopen | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.292 | ; Blender quit;  |
| validate_body_mass_neutral | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 12.391 | ; Blender quit;  |
| validate_cloth_sim | isolée | ECHEC_PROCESSUS | Assertion/critère non satisfait : interprétation dans le journal | 94.871 | RESULT FAIL S2b_penetration_<=_15_mm; Unable to remove directory;  |
| validate_controls | initiale | EXCLU_HISTORIQUE | EXCLU_HISTORIQUE | — |  |
| validate_correctives | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 174.148 | RESULT PASS; Unable to remove directory;  |
| validate_crowd | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 66.265 | RESULT PASS; Unable to remove directory;  |
| validate_delivery12_reopen | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.659 | ; Blender quit;  |
| validate_delivery13_reopen | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.959 | ; Blender quit;  |
| validate_dense_hair20 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 40.522 | ; Blender quit;  |
| validate_dental | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 26.83 | RESULT PASS; Unable to remove directory;  |
| validate_extended_body | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 77.107 | ; Blender quit;  |
| validate_eyelids_native | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.26 | OK  P1_zero_croisement_sur_la_cage_native {'cas': 11, 'en_echec': []}; RESULT PASS;  |
| validate_face_pilot | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 17.375 | OK  F8_sourire_duchenne_commande_unique {"equivalence_composantes_m": 0.0, "seuils": "angle 30-60 deg, ouverture <= -2 mm, net/brut <= 0.25, retournees <= 3, progressif = smoothstep +-0.02", "mesures" |
| validate_face_poses | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 18.026 | OK  P8_operateurs_et_panneau_galerie {"apply": true, "inconnue": true, "favori": true, "melange": true, "clip": true, "clip_fin": true, "retrait": true, "cuisson": true, "rapport": true, "vignettes":  |
| validate_garments | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 53.444 | RESULT PASS; Unable to remove directory;  |
| validate_garments_import | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 6.16 | OK  I5_operateur_d_import {"importes": 1}; RESULT PASS;  |
| validate_gaze | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.013 | OK  G8_paupieres_suivent_le_regard {"bas": {"blink_L": 0.2571, "blink_R": 0.2571, "eye_wide": 0.0}, "haut": {"blink_L": 0.0, "blink_R": 0.0, "eye_wide": 0.2571}, "droit": {"blink_L": 0.0, "blink_R": 0 |
| validate_geometry_quality | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 6.183 | ; Blender quit;  |
| validate_global_physique | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 50.281 | ; Blender quit;  |
| validate_groom25 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 205.31 | ; Blender quit;  |
| validate_groom28 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 38.93 | ; Blender quit;  |
| validate_groom_collision29 | avec fixtures | TIMEOUT | TIMEOUT | 240.256 | CONTACT29 {'frame': 2, 'max_stretch': 0.0034518430370844566, 'root_motion_mm': 0.027577571827820127, 'mean_tip_z_mm': -8.852480910718441, 'max_depth_mm': 0.0030409206118742205, 'penetrating_guides': 0 |
| validate_groom_quality26 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 58.448 | ; Blender quit;  |
| validate_groom_reopen25 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 17.568 | ; Blender quit;  |
| validate_groom_workflow25 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 18.343 | ; Blender quit;  |
| validate_hair20 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 36.292 | ; Blender quit;  |
| validate_human_amplitudes | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 77.122 | ; Blender quit;  |
| validate_human_native | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 8.988 | ; Blender quit;  |
| validate_human_nodes | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 25.502 | ; Blender quit;  |
| validate_human_ported | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 10.61 | ; Blender quit;  |
| validate_human_rig | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 44.118 | RESULT PASS; Unable to remove directory;  |
| validate_install | initiale | EXCLU_EXECUTION | EXCLU_EXECUTION | — |  |
| validate_landmark_sets | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 7.588 | ; Blender quit;  |
| validate_mass_render_surface | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 60.114 | ; Blender quit;  |
| validate_mass_transitions | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 22.706 | ; Blender quit;  |
| validate_measurements | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 8.988 | ; Blender quit;  |
| validate_model | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 38.593 | ; <instantane-audit>\tools\validate_model.py:89: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0;   ch |
| validate_modeling_batch | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 66.384 | ; Blender quit;  |
| validate_modeling_workflow | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 17.711 | ; Blender quit;  |
| validate_muscle_workflow | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 23.038 | ; Blender quit;  |
| validate_musculature | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 44.785 | ; Blender quit;  |
| validate_nature21 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 2.82 | ; Blender quit;  |
| validate_physics_profile22 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 8.475 | ; Blender quit;  |
| validate_physics_rest21 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 14.901 | ; Blender quit;  |
| validate_presets | initiale | EXCLU_HISTORIQUE | EXCLU_HISTORIQUE | — |  |
| validate_quickwins_step1 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.731 | ; Blender quit;  |
| validate_regional_compat18 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 5.941 | ; Blender quit;  |
| validate_regional_muscles18 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 125.751 | ; Blender quit;  |
| validate_regional_upgrade18 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 17.388 | ; Blender quit;  |
| validate_relief_render_surface | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 105.161 | ; Blender quit;  |
| validate_skin_relief | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 33.847 | ; Blender quit;  |
| validate_surface_atlas15 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 3.762 | ; Blender quit;  |
| validate_surface_atlas15_ages | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.554 | ; Blender quit;  |
| validate_surface_fix | initiale | EXCLU_HISTORIQUE | EXCLU_HISTORIQUE | — |  |

## Sondes indépendantes

| Sonde / preuve | Question et résultat |
| --- | --- |
| integration_probe.py/json/log | Références copie→original, couleur partagée, import dispatch KO, translation téléphone× 2, cloth mutes non restaurés, UUID cardinal;3cycles register stables. |
| science_probe.py/json/log | Expressions hors JSON, scale 0 accepté, yeux non détectés sous rig, projection stature/calibrage, compilateur 1+0. |
| science_second_probe.py/json/log | Centres oculaires pédiatriques non évalués, tête exclue seuil 1,3 m, sample 200/201, coupe analytique exacte. |
| science_rename_probe.py/json/log | Renommage modificateur : façade affiche 0 et écriture ignorée. |
| animation_probe.py/json/log | FCurve CONSTANT vs linéaire, Euler ZYX, cache cible, digest, overlapNaN, action renommée, langue 2e personnage, ARKit convergence et gradient section au repos. |
| groom_probe.py/json/log | 20 guides 45 cm :2280 points vs 240budgétés, ratio 9,5; approximation de collision repos, fibres pures finies. |
| cloth_dependencies_probe.py/json/log | Parcours récursif des groupes :2sous-groupes liés à installation, pas disparition réellement testée sur autre poste. |
| resource_probe.py/json/log | Inventaire NPZ finitude/dtypes, graphe courant, allocations 5créations et orphelins après suppression objets jetables. |
| portability_probe.py/json/log et reopen | Save/reopen sans extension : mouvement façade attendu 14 mm devient 0; réouverture statique distincte et nominale correcte. |
| failure_probe.py/json/log | Injection chemin yeux inexistant en mémoire : erreur et corps incomplet restant; aucun asset modifié. |

## Qualité et lacunes des tests

Les tests de géométrie possèdent de vraies fixtures de croisement, séparation, coplanarité, NaN et budget. Ceux de repères injectent des erreurs et vérifient restauration/topologie, bons points à préserver. L’équivalence native au moteur précédent est précise sur les états exécutés; elle n’est pas un oracle de plausibilité anatomique. Un lecteur et écrivain qui partagent la même approximation peuvent réussir un aller-retour tout en étant incompatibles avec Blender.

Priorités : P0/P1 de registre doivent devenir tests adverses indépendants; un cache doit être testé en changeant cible/repos/action à clés identiques; un duplicateur doit être testé sur personnage habillé et animé; une simulation doit être recalculée dans deux processus neufs pour revendiquer reproductibilité. La distance au point le plus proche avec signe de normale n’est pas un oracle universel d’intérieur. Les tests paupières doivent utiliser centres évalués et paires complètes avant filtrage. Les seuils doivent être fixés par besoin mesuré et versionnés; les modifier pour un nouveau rendu ne valide pas la nouvelle erreur.

`tools/run_tests.py` compare des régressions mais peut retourner 0pour de nouveaux échecs (INT-004). Ajouter statuts séparés PASS/FAIL/SKIP/BLOCKED et préconditions déclarées, un code de sortie strict, JUnit/JSON et un lot minimal depuis clone neuf. Les fixtures de compatibilité synthétiques ne doivent pas être décrites comme vrais anciens fichiers; compléter avec archives autorisées et empreintes. Contrôler statique et animation, frames/subframes, mode, unités, parents, noms modifiés, Undo et perte de référence.

## Stratégie de validation cible

1. Unités pures : vecteurs/quaternions/IK/temps/cache avec oracles analytiques, échelles extrêmes et valeurs non finies.
2. Intégration Blender : création/duplication/remplacement/import/save-reopen sur usine vierge, panne injectée à chaque étape.
3. Mesures/science : primitives analytiques et protocoles anthropométriques explicites; séparation données d’ajustement et de validation.
4. Scénarios transversaux : deux personnages, deux scènes, vêtement importé+robe simulée+correctifs+regard, puis copie/suppression/Undo.
5. Performance contrôlée : échauffement/répétitions/p 95 et coûts séparés, seuils adaptés au matériel/documentés.
6. Distribution : manifeste/build, création depuis archive sans tools, références externes contrôlées, cycle activation/désactivation réel en configuration temporaire autorisée.

L’installation effective via préférences Blender n’a pas été exécutée afin de respecter l’absence de modification de l’environnement; le paquet a été construit/inspecté et toutes ses ressources runtime sont présentes. Aucun test n’est qualifié d’exécuté sur la seule base d’une ancienne documentation.


---

# 10 — Plan d’amélioration priorisé

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Dépendances et ordre recommandé

La fiabilité des oracles précède l’acceptation des corrections. Phase 6 tests/industrialisation commence donc dès phase 1 et accompagne chaque phase; elle n’est pas repoussée en fin de développement. Les efforts du registre se chevauchent et ne doivent pas être additionnés comme devis. Prévoir des tranches de livraison revues et des critères de sortie, pas un calendrier fixe sans charge d’équipe connue.

| Phase | Périmètre et IDs principaux | Dépendances | Critère de sortie / valeur |
| --- | --- | --- | --- |
| 1 — Sécurisation et corrections prioritaires | INT-001/008; ANI-005/012/018; GRM-003/005/008/010; INT-004 et oracles SCI-010/GRM-013 | Inventaire propriété IDs, fixtures minimales, tests adverses | Aucune perte/altération hors périmètre; rollback exact; copies indépendantes; verdict de recette strict. |
| 2 — Fonctionnel, mathématiques et science | ANI-001/002/003/004/007/009/013/014/015/016/017; SCI-002/003/005; GRM-001/004/007/017 | Phase 1 pour publication sûre et oracle corrigé | Temps/conventions/cache corrects, aucune NaN, calibrage indépendant de pose, rendu et viewport cohérents. |
| 3 — Architecture | ParameterSpec/CharacterState/SpaceContext; INT-002/007; SCI-001/006; ANI-020/023; GRM-006/009 | Cas défectueux des phases 1/2 servent de contrats | Nouveaux paramètres et pièces sans listes divergentes; identité et tâches explicites; build staging traçable. |
| 4 — Performance | INT-006; SCI-008; GRM-011/015; ANI-022/029 | Référence correcte gelée et banc reproductible | Gains mesurés par étape, résultats équivalents; aucun coût déplacé en précision cachée. |
| 5 — Qualité et UX | États invalides, profils éprouvés, progression/annulation, couleurs, portée présets/poses; ANI-008/010/011/021/024; GRM-019 | Contrats stables | Parcours utilisateur cohérent, limites au bon endroit, tests interactifs et restauration de sélection/pose. |
| 6 — Tests, documentation et industrialisation | INT-004/005/007; SCI-009/010/011; ANI-026/030; GRM-013/018; packaging | Commence phase 1 et finalise avant release | Clone neuf→assets/paquet/recette; documentation courante; compatibilité/persistance/EEVEE et export explicitement qualifiés. |
| 7 — Avancé facultatif | SCI-007; calibration anatomique/statistique autorisée, biomécanique ciblée, matériaux physiques éprouvés | Produit stable, protocole/données/droits/périmètre définis | Erreurs et biais documentés sur jeu indépendant; bénéfice utilisateur mesuré avant élargissement. |

## Corrections rapides à impact élevé

Corriger le signe de cap de foule et l’action utilisateur renommée; protéger chevauchement/fps/vitesse; ajouter état invalide de modificateur; dispatcher correctement les vêtements importés; aligner show_render/show_viewport et mode Shrinkwrap; rendre shader/couleur/JSON cohérents; mettre à jour README. Chacune demande un test indépendant ciblé, pas un test qui recopie la même formule. Les modifications de cap ou de shader doivent être revues sur scènes déjà enregistrées pour éviter double correction des anciens fichiers.

## Changements structurants

Le remappage complet de copie, les transactions de remplacement, les clés de cache sémantiques et le manifeste de fabrication sont structurants. Les traiter avant un nouveau lot fonctionnel. Préserver les IDs publics et fournir migrations explicites si formats changent. Le correctif mathématique du solveur exige revalidation hors entraînement des clés générées, pas simple mise à jour d’un chiffre de score.

## Améliorations facultatives

Partager groupes immuables, grille spatiale de foule, chemin de coupe spécialisé, profils matériels XPBD, jeux de morphologies de référence et éventuel modèle statistique. Ne pas imposer ces changements s’ils n’améliorent pas un objectif mesurable. Ne pas remplacer le moteur GN précis par préférence architecturale ni reprendre un modèle tiers sans examiner données et droits.

## Release gate recommandé

Tous P1 de parcours annoncé résolus ou fonctionnalité clairement hors support et inaccessible accidentellement; tests des défauts reproduits passés; pas de régression de coordonnées/mesures nominales; save/reopen statique et animé; copie multi-personnages et scènes multiples; import et panne sans état partiel; paquet autonome et documentation alignée. Références scientifiques transcrites et validation de modèle restent deux gates différents. Aucun chiffre global ne remplace cette recette.

## Traçabilité des travaux

Le CSV11 contient effort, risque, dépendances, recommandations et critères pour chaque ID; il constitue le backlog technique. Le rapport 02 porte les preuves détaillées. Un correctif ne ferme un ID qu’après validation du critère, pas parce qu’il compile ou paraît visuellement satisfaisant.


---

# 13 — Couverture, exclusions et intégrité

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Périmètre et traçabilité

Les 3876 fichiers hors métadonnées `.git` ont une ligne dans `COUVERTURE_FICHIERS.csv` : chemin, suivi, taille, SHA256 initial lorsque applicable, méthode et limite. Les fichiers Git pack/objets ne sont pas décompilés : historique et état du dépôt ont été consultés en lecture seule. Les fichiers du présent audit sont ajoutés après l’inventaire et n’entrent pas artificiellement dans le dénominateur.

Les 44 modules Python du runtime ont fait l’objet d’une revue sémantique spécialisée; l’intégration a été recoupée par l’auditeur principal.385 scripts hors artefacts de validation/génération Unreal ont été parsés et compilés en mémoire,0 erreur de syntaxe. Revue sémantique ciblée ou complète des constructeurs, tests, diagnostics et prototypes : degré exact dans le CSV et notes spécialisées. Une lecture ciblée n’est pas décrite comme revue exhaustive ligne à ligne. Les détails visuels des ressources et toutes les branches d’exécution ne sont pas exhaustivement validés.

L’exhaustivité porte sur l’inventaire, les domaines fonctionnels et l’analyse des chemins produit pertinents. Elle ne signifie pas preuve d’absence de tout bug ni exécution de chaque permutation. Les archives de prototypes sans rôle dans le runtime ont surtout été examinées pour leurs hypothèses, effets de bord et valeur comme preuve; les sorties anciennes restent historiques. Cette réserve est essentielle pour ne pas transformer la taille du dépôt en garantie fictive.

## Méthodes utilisées

Inventaire récursif, empreintes, syntaxe/AST/imports/effets de bord, lecture code et documentation, historique 40 commits, comparaison du paquet avec arbre runtime, exécution background usine, injections de panne sur copies/variables en mémoire, oracles analytiques, comparaison Blender-native, sauvegarde et réouverture en processus distincts, recherche web primaire sans source privée transmis. Les trois sous-audits sont consolidés et leurs constats matériellement recoupés; leurs rapports ne sont pas acceptés comme preuves seuls.

## Ressources et fonctionnalités couvertes

| Fonctionnalité | Périmètre de preuve | Limites |
| --- | --- | --- |
| Création / duplication | Assets→mesh+77 sockets→façade; duplication des enfants | Natif vérifié; indépendance rig/vêtements incorrecte INT-001 |
| Morphologie, sexe, âge, silhouettes | Paramètres bornés→poids de formes→base réduite GN | Interpolation artistique; références stature séparées |
| Mesures et repères | Mesh évalué→projections/coupes→JSON/fit | Unités et topologie contrôlées; pose courante et yeux sous rig problématiques |
| Qualité géométrique / relief | BVH→croisements stricts; displacement UV | Diagnostic limité, pas certificat de solidité ni biologie |
| Préréglages / variations | JSON versionné + graine par commande | Morphologie conservée; expressions hors périmètre actuel |
| Cheveux / pilosité | 11 zones→racines/UV/barycentriques→guides→interpolation/physique | Courbes natives; XPBD expérimental; budget long lisse erroné |
| Rig / yeux / mâchoire / dents | Repères/poids NPZ→os et modifiers→pièces procédurales | Nominaux testés; contraintes multi-personnages et transitions dentaires à corriger |
| Correctifs articulaires | Pose cible→solve numérique→shape keys/driver angle | Déformation améliorée; objectif section et transaction recalcul défectueux |
| Bibliothèque et import | Fichiers locaux→worker Blender→actions/index/cache→galerie | Pas de contenu utilisateur redistribué; transaction/déduplication incomplètes |
| Mapping / retargeting / NLA | Armature source+action→table os→transforms/IK→actions/NLA | Pipeline réel; lecture action/cadence/cache altèrent certains résultats |
| Visage / ARKit / visèmes | Commandes/poses→mâchoire/regard/langue→clip/bake | Artistique non calibré; perte de convergence et identité langue |
| Animations dérivées | Groupes d’os→composition/retiming/bouclage | Pas de contact physique garanti; nominal exercé |
| Foule | JSON/graine→morphologies→trajectoires→NLA/LOD | Génération réelle figée; yaw, superposition, clips et régénération à sécuriser |
| Vêtements / tenues / import | Sous-maillages/anneaux→poids→Armature/Solidify/Shrinkwrap | 19 pièces; import réel; commandes communes incompatibles avec importés |
| Accessoires / préhension | Primitives→socket→parent os; pose de doigts/bras | 7 accessoires; transformation monde/local et restauration à corriger |
| Tissu | Assets natifs XPBD→collider→cache PACKED | Fonction expérimentalement opérationnelle; rollback/mute/dépendances liés défectueux |

## Exclusions et raisons

- Session Blender utilisateur : jamais utilisée, pour préserver données et réglages. Aucune autre version installée manipulée.
- Installation persistante et dépendances : non faites, conformément à la demande. Packaging vérifié sans modifier l’environnement.
- Importeurs natifs FBX/glTF/OBJ, moteur Blender, bibliothèques compilées NumPy : utilisés comme dépendances, pas audités au niveau binaire; pas d’avis de vulnérabilité certifié.
- Projet Unreal : configuration/scripts et rôle documentaire examinés, aucun éditeur ou serveur lancé; contenus générés et assets tiers non réexportés. Pas nécessaire au fonctionnement du paquet Blender.
- PNG/JPG/PDF/BLEND historiques : inventoriés, empreintes quand suivis; certaines fixtures sont rejouées sur copie. Pas de revue image par image de milliers d’artefacts, ni authentification de tous anciens rapports.
- Quatre suites bibliothèque réelle sans données d’animation accessibles via leur contrat par défaut : ignorées explicitement, jamais PASS. Trois tests legacy exclus par le registre existant : conservés et statut visible; décision historique non assimilée à qualité actuelle.
- Anatomie clinique/population, convergence matérielle XPBD universelle, comportement de toutes les morphologies et scènes complexes : absence de données indépendantes suffisantes. Étapes requises détaillées dans 06/09/10.
- UX interactive, Undo/Redo en chaîne, liens/overrides et autres plateformes : non exercés actuellement, recette future explicite.

## Préservation du dépôt

Le journal préexistant `_audit/PROGRESSION.md` n’est pas écrasé. Aucun code, ressource, fichier de configuration, historique Git ou modification locale n’a été modifié par l’audit. Aucune commande destructive n’a visé le dépôt. Les scripts existants qui suppriment des données ne tournent que dans des copies/processus jetables; aucun nettoyage global des données utilisateur. Le contrôle final des empreintes et de l’état Git est consigné dans `preuves/integrite_finale.json`; si le fichier indique une différence, celle-ci doit être explicitement expliquée avant acceptation du bilan.

Aucun code source ni contenu privé envoyé à un service externe. Les recherches web portent sur notions/URLs publiques et ne téléversent aucune ressource locale. Les incertitudes sont conservées dans les statuts du registre.

## Conditions de reprise reproductible

Les scripts de sonde dans `preuves/` utilisent un dossier `snapshot` voisin contenant copies de `extension/`, `tools/` et `docs/`. Recréer ce snapshot à partir des empreintes de référence, sans modifier le dépôt; lancer Blender 5.2 avec les options du document 09. Le journal des suites donne les commandes absolues originales; adapter seulement le chemin de travail sur une nouvelle machine et noter cette adaptation. Les preuves ne contiennent pas les 14,88 Go d’artefacts ni les fichiers d’animation privés. Reconstituer les fixtures historiques depuis leurs sources autorisées ou marquer BLOCKED, jamais inventer un passage.
