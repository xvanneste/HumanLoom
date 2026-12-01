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
