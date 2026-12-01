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

