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
