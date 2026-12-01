# Audit final de la version 1.0.0-beta.2

Ce document est la synthèse de clôture de la bêta `1.0.0-beta.2`. Il dit ce qui a été audité, ce qui a été corrigé, comment c'est vérifié et ce qui ne l'est pas. Il ne remplace pas les rapports détaillés cités plus bas.

## 1. Ce que contient la branche `beta`

| Élément | Emplacement |
|---|---|
| Code de l'extension | `extension/` (version `1.0.0-beta.2`, `extension/blender_manifest.toml`) |
| Outils et tests | `tools/` (banc : `python tools/run_tests.py`) |
| Procédure de test humain | `PROCEDURE_TEST_BETA.md` |
| Notes de version | `NOTES_DE_VERSION_1.0.0-beta.md` |
| État des fonctions | `FEATURE_STATUS.md` |
| Préparation de l'audit final par une IA de pointe | `AUDIT_PREPARATION.md` |
| Audit initial (68 constats, 25/11/2026) | `_audit/` (rapports `00` à `13`, registre `11_REGISTRE_DES_CONSTATS.csv`) |
| Audit indépendant de `f27dd8b` | `docs/audit/audit-independant-f27dd8b/` (rapport HTML et Word) |
| Mesures et rapports initiaux, conservés intacts | `docs/audit/` |

Non versionnés, volontairement : les journaux de preuves de `_audit/preuves/`, les prompts d'orchestration de `_audit/pilotage/` et les journaux de preuves de l'audit indépendant. Ils contiennent des chemins locaux et le nom d'utilisateur de la machine d'audit. Ils restent sur le disque du poste de développement. Les deux chemins locaux qui figuraient dans `_audit/09_AUDIT_TESTS.md` et `_audit/12_RAPPORT_AUDIT_COMPLET.md` ont été remplacés par `<instantane-audit>` ; rien d'autre n'a été modifié dans ces rapports.

`AUDIT_PREPARATION.md` cite aussi `_audit/pilotage/ETAT_LOTS.json` : ce fichier n'est pas dans la branche pour la raison ci-dessus.

## 2. Historique de cette version

1. **Premier test humain** (rapport du 29/11/2026, 9 points) : corrigé dans `f27dd8b` (silhouettes et âges plus nets, thorax symétrisé, préréglage de pilosité qui remplace avec bouton Retirer, intensité par zone, curseur de taille direct, définition des abdominaux, poitrine en 9 réglages, largeur de cage, import d'animations par bouton, Foule rapide).
2. **Audit indépendant de `f27dd8b`** : verdict **NO GO, 57,8 / 100**. Rapport dans `docs/audit/audit-independant-f27dd8b/`.
3. **Corrections de l'audit** dans `341cf14`, chacune reproduite par un test **avant** la correction :

| Constat | Correction |
|---|---|
| B01, B02 | Un graphe de nœuds personnalisé et l'animation de la langue sont préservés lors d'une mise à jour |
| B03 | Mise à jour de la dentition « tout ou rien », avec transfert de l'action, des emplacements, de l'NLA et des pilotes |
| B04, B05 | Signature complète du groupe de nœuds ; états `ok` / `ancien` / `personnalisé` ; mise à niveau explicite par un bouton |
| B06 | Numéro de version changé à chaque candidat ; publication du zip avec son empreinte SHA-256, sans jamais écraser un contenu différent |
| B07 | Duplication d'un humain indépendante de l'original |
| B08 | Installation bornée à un dossier dédié |
| B09, B10 | Préréglages de cheveux transactionnels ; coiffure sculptée protégée |
| B11 à B13 | Rappel de minuterie, cache de retargeting atomique, fusion des favoris verrouillés |
| B14 | XPBD restreint aux fonctions expérimentales (masqué par défaut) |
| B15 à B17 | Banc de test fiabilisé ; les tests expérimentaux sont comptés à part |
| B18 | Borne sur les réglages de poitrine extrêmes |
| ANI-018 | Purge de foule |

Une correction de fond s'y ajoute : les empreintes de fichiers sont insensibles aux fins de ligne (le hash d'un fichier changeait entre une copie CRLF et un blob LF).

## 3. Vérification de la bêta.2

- **Suite complète** exécutée depuis un **clone propre** du commit `341cf14` (aucun fichier de l'arbre de travail du développeur), avec la bibliothèque d'animations privée : `Verdict strict : OK (143/143 requis OK)`.
- **Hors total** (expérimental, non qualifié) : `validate_groom_collision29` en échec. C'est attendu : voir les limites.
- `python tools/build_pipeline.py --check` et `python tools/check_docs_consistency.py` : `RESULTAT tout OK`.
- **Installation** : le zip se construit, s'installe et s'active dans un Blender 5.2 isolé (`tools/validate_install.py`).
- **Livrable** : `human_modeling-1.0.0-beta.2.zip`, 21 763 924 octets, SHA-256 `99225fae48b98929dfb747178dab6fe56238aa79f4d3f12c6dbe142993480f5f`. Le contenu de `extension/` est identique entre `341cf14` et la branche `beta` : seuls des documents ont été ajoutés après.

## 4. Limites connues (non corrigées, non cachées)

- **Cheveux XPBD** : la collision n'est pas qualifiée (échec à l'image 4, 7,34 % pour un seuil de 5 %). La fonction est réservée au mode expérimental.
- **Un seul poste, un seul système** : rien n'a été testé sur une autre machine.
- **Parcours humains** : les vrais clics et Échap dans Foule rapide, ainsi qu'Annuler/Rétablir à la main, n'ont pas été testés par une personne. Les cas « rien ne se passe » sur les silhouettes et les âges n'ont pas été reproduits.
- **Version du groupe de nœuds** : la détection « version connue » est un contrôle de structure, pas une preuve.
- **Foule** : pas de temps réel (100 personnages en 361 s).
- **Anatomie** : épaule limitée au-delà de 135° ; rétroversion pelvienne bloquée ; les options de valgus, de cou et de tibia sont inactives. `sexe = 0` donne une morphologie féminine.
- **Poitrine** : le cumul de plusieurs réglages extrêmes est borné (au plus 2 réglages au-delà de ±0,6), pas supprimé.
- **Abdominaux** : définition discrète sur la cage féminine par défaut.
- **Reconstruction des assets** depuis des entrées vierges : non démontrée.
- **Quatre tests** exigent la bibliothèque d'animations privée et ne se rejouent pas sans elle.
- Les préréglages de cheveux sont des points de départ artistiques, le rig n'est pas livré, les formes restent en revue : voir `README.md`.

## 5. Suite

La production du court-métrage « Paris Golden Hour » ne commence qu'après validation du plan par le propriétaire du projet. L'audit final par une IA de pointe suivra `AUDIT_PREPARATION.md`.
