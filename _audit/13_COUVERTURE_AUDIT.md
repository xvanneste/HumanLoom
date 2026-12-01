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
