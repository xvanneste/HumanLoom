# Statut scientifique des formes de morphologie (audit SCI-007)

Les commandes de morphologie, d'âge et de corpulence de HumanLoom sont des **commandes artistiques**. Ce document sépare ce qui est transcrit, ce qui est protocolé, ce qui est ajusté et ce qui a été vérifié sur des données indépendantes. Il ne prétend à aucune calibration clinique.

| Niveau | Contenu | Statut |
| --- | --- | --- |
| **1. Références transcrites** | Valeurs publiées recopiées dans `extension/data/*.json` : OMS / NHANES (stature, masse, circonférences de référence), repères anatomiques ouverts (OpenStax), amplitudes dentaires publiées (Alsahli 2025, dents maxillaires antérieures adultes). Sources et populations listées dans `physique-references.json` et `dental_reference.json`. | Transcrites avec leurs limites (par exemple NHANES DXA : 8 à 59 ans, donc aucune base pour 5 ou 75 ans). |
| **2. Protocole de validation** | Aucun protocole d'étalonnage n'est défini : ni domaine (âge, population, posture), ni mesure d'erreur par sous-groupe, ni critère d'acceptation. | **Non fait.** À définir avant toute calibration (voir « Pour calibrer »). |
| **3. Modèle ajusté** | Les formes combinent des références artistiques (MakeHuman/Studio), des amplitudes de surface et des ajustements de quelques circonférences. Quatre formes d'âge (5, 15, 30, 75 ans) sont **interpolées** : `age_shapes.metadata` indique `Reference shape interpolation; not a validated chronological growth trajectory`. | Artistique. Aucun coefficient de population ajusté (`physique-references.json` : `no fitted population coefficients`). |
| **4. Généralisation** | Aucune erreur n'est mesurée sur un jeu indépendant : la covariance des dimensions, la diversité et la masse de tissu ne sont pas comparées à une base longitudinale. | **Non fait : aucun jeu de données autorisé et indépendant n'est disponible dans ce dépôt.** |

## Ce que cela autorise et interdit

- Autorisé : utiliser les commandes pour créer des personnages crédibles et variés, lire les rapports de mesure comme des **indicateurs de la forme produite** (et les écarts à une référence comme des repères).
- Interdit : présenter un personnage comme représentatif d'une population, un percentile comme un individu réel, ou une trajectoire d'âge comme une croissance mesurée. Un personnage de percentiles marginaux n'est pas un individu plausible : la covariance n'est pas modélisée.

## Pour calibrer (travail futur, hors de cette version)

1. Définir le domaine : âge, sexe, population, posture, instrument de mesure.
2. Obtenir un jeu **autorisé** de mesures corporelles, distinct de celui utilisé pour doser les champs de forme (jamais réutilisé pour l'ajustement).
3. Comparer dimensions et surfaces par sous-groupe, avec incertitude, et vérifier la covariance (pas seulement les marginales).
4. Rapporter séparément : références transcrites, validité du protocole, modèle ajusté, généralisation.

Ces étapes ne sont **pas** réalisées : le constat SCI-007 est traité par la documentation de ce statut (NON_APPLICABLE pour la calibration faute de données autorisées), pas par une validation.
