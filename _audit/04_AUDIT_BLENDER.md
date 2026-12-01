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

