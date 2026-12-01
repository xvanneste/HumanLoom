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
