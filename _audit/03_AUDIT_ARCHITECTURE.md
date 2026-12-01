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

