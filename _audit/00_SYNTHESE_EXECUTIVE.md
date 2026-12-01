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
