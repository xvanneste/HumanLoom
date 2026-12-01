# 06 — Audit scientifique et validation externe

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Domaine scientifique réellement présent

HumanLoom utilise anthropométrie de stature, repères anatomiques manuels, variations artistiques des tissus/muscles, morphologie par âge et sexe, géométrie différentielle discrète, déformation de peau et quaternions, mécanique de contraintes XPBD, conventions FACS/ARKit, dentition procédurale et heuristiques de foule. Il n’implémente pas un modèle validé de masse musculaire, composition corporelle, BMI, vieillissement individuel, activité musculaire, démarche biomécanique ou population humaine probabiliste.

Une source clinique ou anatomique peut motiver un choix artistique sans en calibrer l’amplitude. La plausibilité d’un rendu est distincte de la fidélité quantitative. Les avertissements artistiques existants doivent être conservés. Aucun faux constat d’erreur scientifique n’est créé uniquement parce qu’un outil de sculpture utilise des constantes empiriques correctement annoncées.

## Faits, approximations, hypothèses et erreurs

| Statut | Élément HumanLoom | Interprétation vérifiée |
| --- | --- | --- |
| Fait externe vérifié | OMS : stature à 60/180 mois et périmètres crâniens cités | Valeurs examinées concordantes : stature F5=109,4/M5=110,0/F15=161,7/M15=169,0 cm; périmètres F5=49,9/M5=50,7 cm. |
| Fait externe vérifié | NHANES2021–2023 table 7 | 40 valeurs adultes P05/P50/P95 et 2 absences P95≥80 ans concordent avec le JSON; échantillon États-Unis, pas norme mondiale. |
| Approximation acceptable déclarée | Formes 5/15/30/75 et interpolation | Ancres artistiques; le slider stage n’est pas une échelle d’âge linéaire en années. Ne pas inventer un âge clinique pour 0,5. |
| Hypothèse à tester | Transport proportionnel des muscles/âge et masques anatomiques | Pas de validation des distributions/coefficients individuels; anthropométrie de quelques tours ne suffit pas. |
| Choix artistique | Silhouettes, amplitudes faciales, courbure fibres, poses et visèmes | Valeurs utiles au modelage mais non estimation de graisse/muscle ni identification émotionnelle objective. |
| Erreur établie | Calibrage stature à partir de pose osseuse | Mesure posée non comparable au protocole de stature debout; SCI-002 reproduit. |
| Erreur numérique | Métrique section et gradient différents | Le repos peut subir une force artificielle; ANI-013 reproduit, correction mathématique nécessaire. |
| Erreur de métrique | Volume joue depuis flux sur patch ouvert | Proxy linéarisé ne certifie pas conservation de volume tissulaire; ANI-025. |
| Erreur de convention | Convergence ARKit perdue | Deux coefficients yeux indépendants peuvent s’annuler; couverture déclarée à requalifier. |
| Limite de modèle | Dentition lactéale→permanente brutale | Rendu intermédiaire non mixte; données provisoires ne justifient pas une validité pédiatrique. |
| Limite de simulation | XPBD native et répulsion foule | Implémentation réelle mais ni matériaux/contacts universellement validés, ni simulation sociale calibrée. |

## Fiches d’incohérences scientifiques

Les fiches SCI-002, SCI-007, ANI-009, ANI-013/014, ANI-024/025 et GRM-012/014/017 du registre indiquent chacune implémentation, fichier/lignes, principe, nature du défaut ou de l’hypothèse, conséquences, méthode de correction, limites et confiance. Une correction qui rétablit un invariant numérique n’établit pas à elle seule la validité biologique. Les erreurs de protocole QA SCI-010 et GRM-013 imposent de refaire les validations avant d’accepter des conclusions anatomiques.

| ID | Gravité | Constat | Validation |
| --- | --- | --- | --- |
| GRM-017 | P1 | La simulation actuelle de robe dépasse son seuil accepté de pénétration | Reproduit Blender 5.2 |
| SCI-002 | P1 | Le calibrage anthropométrique prend la pose courante pour une stature | Reproduit Blender 5.2 |
| SCI-010 | P1 | Les vérifications régionales utilisent des centres non évalués et un échantillon tronqué | Causes reproduites; faux verdict possible démontré |
| ANI-009 | P2 | ARKit perd les mouvements oculaires indépendants et surestime leur couverture | Reproduit par sonde indépendante Blender 5.2 |
| ANI-013 | P2 | La pénalité de section n’utilise pas la même quantité au repos et en gradient | Reproduit par sonde indépendante Blender 5.2 |
| ANI-014 | P2 | Le solveur de correctifs ne certifie ni convergence ni validité du résultat | Démontré par analyse statique |
| ANI-024 | P2 | La dentition change brutalement et ne représente pas la dentition mixte | Démontré par analyse statique |
| ANI-025 | P2 | Le flux local des joues est présenté comme un volume de tissu | Démontré par analyse statique |
| GRM-012 | P2 | Domaine numérique physique exposé plus large que le domaine justifié | Risque documenté / domaine non validé |
| GRM-014 | P2 | Proximité à la normale de face utilisée comme intérieur géométrique sans domaine garanti | Risque documenté / domaine non validé |
| SCI-007 | P4 | La génération des formes n’est pas une validation de populations humaines | Limite démontrée par les algorithmes; aucune erreur clinique revendiquée |

## Validation externe réalisée

Consultation le 25 novembre 2026. Aucune donnée du code n’a été envoyée aux services web; requêtes documentaires et URLs publiques uniquement.

- Fryar C.D., Gu Q., Afful J., Carroll M.D., Ogden C.L., 25 juin 2025. NCHS, Anthropometric Reference Data for Children and Adults: United States, August 2021–August 2023. DOI 10.15620/cdc/174595. Les 40 valeurs publiées de P05/P50/P95 des sept classes adultes, ainsi que les deux absences P95 après 80 ans, concordent avec le JSON. [Table 7](https://stacks.cdc.gov/view/cdc/174595/cdc_174595_DS1.pdf). Ce contrôle valide la transcription, pas les formes.
- OMS, tables 2006 de stature et périmètre crânien 0–5 ans; référence 2007 stature 5–19 ans. Valeurs stature examinées : F5=109.4, M5=110.0, F15=161.7, M15=169.0 cm; périmètres crâniens F5=49.9 et M5=50.7 cm. URLs officielles dans les JSON, ouvertes lors de l’audit; pas de population régionale supplémentaire inférée. [Tables OMS stature](https://www.who.int/tools/child-growth-standards/standards/length-height-for-age).
- NCHS/NHANES, mai 2021, Anthropometry Procedures Manual §3.4.3 : protocole debout pertinent à SCI-002. [Manuel](https://stacks.cdc.gov/view/cdc/127207/cdc_127207_DS1.pdf).
- Velemínská et al., 17 décembre 2022, Scientific Reports 12:21821, DOI 10.1038/s 41598-022-26376-8. Tendances de vieillissement facial qualitativement compatibles avec les indices utilisés; ni coefficients ni exactitude individuelle de HumanLoom n’en découlent. [Article primaire](https://doi.org/10.1038/s41598-022-26376-8).
- Loper et al. (2015), SMPL, ACM TOG 34(6) : modèle corps appris et protocole quantitatif de comparaison, utile comme méthode de validation et non recommandation de redistribution de son asset. [Site des auteurs](https://smpl.is.tue.mpg.de/).

Les accès directs PMC/PubMed ont parfois renvoyé reCAPTCHA ou une page vide. Une recherche complémentaire a fourni des extraits primaires indexés (méthodes/résultats et notices) de Ng 2016, Zheng 2023, Rask-Andersen 2019 et du corrigendum Janssen 2014 : voir complément ci-dessous. Cela reste distinct de la relecture intégrale de chaque article; ne pas dire bibliographie intégralement validée. Pas de calibration clinique indépendante, pas de jugement d’identité/population sur images. Aucun accès ou installation MPFB effectué. Les constructeurs nécessitant des entrées de validation historiques n’ont pas été exécutés.


## Complément bibliographique externe vérifié

Ces sources ont été ouvertes/recherchées le 25novembre 2026. Les pages primaires indexées, et non des synthèses secondaires, ont été utilisées. Aucun coefficient des équations n’est recommandé comme amplitude de déformation.

| Référence primaire | Éléments effectivement contrôlés et implication |
|---|---|
| Ng B.K., Hinton B.J., Fan B., Kanaya A.M., Shepherd J.A. (2016), Clinical anthropometrics and body composition from 3Dwhole-body surface scans, European Journal of Clinical Nutrition 70:1265–1270, publication enligne 22juin 2016. DOI[10.1038/ejcn.2016.109](https://doi.org/10.1038/ejcn.2016.109), [PMC5466169](https://pmc.ncbi.nlm.nih.gov/articles/PMC5466169/). | Méthodes/résultats indexés lus :39 participants calibration et 37validation; le comparateur de validation est BIA non contrôlée, pas DXA externe. Justifie segmentation et besoin de protocole, pas inversion univoque composition→surface. Le JSON du projet ne copie pas ces équations. |
| Zheng Y., Long Z., Zhang X., Hahn J.K. (2023),3DBody shape for regional and appendicular body composition estimation, Proc.SPIE12464:124642C, enligne 3avril 2023. DOI[10.1117/12.2653964](https://doi.org/10.1117/12.2653964), [notice primaire](https://pubmed.ncbi.nlm.nih.gov/37456532/). | Dataset méthodes indexées :161 personnes,60hommes/101femmes,18–56 ans, cinq régions et DXA. L’abstract distingue masse maigre de masse musculaire et l’utilise comme approximation. La séparation conceptuelle du projet est pertinente; ces données ne calibrent pas ses amplitudes enfants/seniors. |
| Rask-Andersen M., Karlsson T., Ek W.E., Johansson Å. (2019), Genome-wide association study of body fat distribution identifies adiposity loci and sex-specific genetic effects, NatureCommunications 10:339,21janvier 2019. DOI[10.1038/s 41467-018-08000-4](https://doi.org/10.1038/s41467-018-08000-4), [notice primaire](https://pubmed.ncbi.nlm.nih.gov/30664634/). | Nombre 362499 et compartiments bras/jambes/tronc confirmés surabstract et discussion indexés. La mesure est estimée parimpédance segmentale. Cela soutient distinction quantité/répartition et variabilité, sans fournir de coefficient de géométrie HumanLoom. |
| Janssen I., Heymsfield S.B., Wang Z.M., Ross R. (2000), Skeletal muscle mass and distribution in 468men and women aged 18–88yr, Journal of Applied Physiology 89:81–88. DOI[10.1152/jappl.2000.89.1.81](https://doi.org/10.1152/jappl.2000.89.1.81). Corrigendum 15mai 2014,116:1342, DOI[10.1152/japplphysiol.zdg-1052-corr.2014](https://journals.physiology.org/doi/full/10.1152/japplphysiol.zdg-1052-corr.2014). | Notice et corrigendum lus viaindex primaire. Le correctif inverse l’attribution hommes/femmes de certaines régressions enfigure 4. Le dépôt avertit de l’erratum et ne transpose pas ces nombres; comportement prudent à conserver. |
| NCHS, DXX_J, documentation NHANES2017–2018 publiée mars 2020. [Documentation officielle](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXX_J.htm). | Éligibilité 8–59 ans, compartiments gras/maigre/contenuminéral confirmés. Les exclusions et limites de table excluent certaines morphologies extrêmes. La réserve du projet concernant 5et 75 ans est correcte. |
| OpenStax, Anatomy and Physiology 2e, §11.5 et §8.1. [Muscles du membre supérieur](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs). | Organisation de ceinture, bras et muscles de surface examinée dans source. Pertinent pour nommer des domaines et repères; ne fournit ni les masques ni les millimètres du générateur. Les rayons manuels et centres surfaciques restent des approximations à revue anatomique. |

Le document RECHERCHE_PEAU décrit des propositions non implémentées : il ne faut donc pas auditer un futur HL Skin comme s’il existait. La texture de plis Displace est effectivement présente, mais n’est pas un BSSRDF spectral ou un modèle biophysique de peau. De même, le recours documentaire à STAR ouSMPL ne valide pas paranalogie la compression SVD locale des contrôles HumanLoom; leur validation surscans et leurs correctifs appris répondent à un autre protocole. La méthode de compression actuelle doit se justifier par ses propres erreurs géométriques et son coût.

## Justesse scientifique et bonnes implémentations à préserver

- Le noyau hélicoïdal `groom_fibers.py:6-24` est une intégration analytique d'un repère de tige à courbure/torsion constantes. La longueur continue est bien le paramètre d'arc; la ligne polygonale l'approche par cordes, avec borne de rotation de segment~0,2rad dans le domaine validé. Les choix κ=900 nature² et τ=κ(2,25−2nature) sont empiriques artistiques et le texte le reconnaît. Ils ne doivent pas être vendus comme loi biologique. La renormalisation des guides après coiffage impose la longueur polygonale souhaitée; elle peut néanmoins invalider une distance de dégagement déjà projetée, d'où test collision après toute la chaîne.
- Le réglage nature indépendant du diamètre, de la couleur et des origines des personnes est une séparation saine. [Lasisi et al., 1 juin 2021, Scientific Reports 11:11535, DOI10.1038/s 41598-021-90409-x](https://doi.org/10.1038/s41598-021-90409-x) fournit des méthodes de phénotypage quantitatif; il ne démontre pas les fonctions κ(nature)/τ(nature) choisies dans HumanLoom.
- La densité artistique 180 cheveux/cm² et la conversion × 10000 vers m² sont cohérentes dimensionnellement. [Hu, Tu, Yang, 10 mai 2022, Clin Cosmet Investig Dermatol 15:843–849, DOI10.2147/CCID.S365670, PMID35592733](https://pubmed.ncbi.nlm.nih.gov/35592733/) montre que région et méthode modifient la mesure; l'étude porte sur adultes chinois. La doc groom reconnaît déjà ces limites. Il s'agit d'un ordre de grandeur plausible, pas d'une population universelle ni d'une calibration de masque anatomique.
- XPBD est pertinent pour des tiges et tissus interactifs. Le choix des groupes natifs limite la maintenance d'un solveur personnalisé; documentation explicite du mode suivi sans gravité et du caractère expérimental est une bonne pratique. Les coefficients Bendiness ne sont pas présentés comme Young en Pa : préserver cette distinction.
- Échantillonnage des guides par aire×poids, coordonnées barycentriques uniformes dans le triangle par repli du carré, RNG local avec graine et gardes NaN/inf sont de bons choix. Les masques canoniques métriques restent artistiques, pas des modèles d'implantation anatomique individuels. Les masques peints et les guides sculptés sont conservés hors reconstruction explicite.
- Matériaux groom indépendants, cleanup des ressources détenues, prévalidation JSON complète avant création, refus de remplacer des couches existantes et rollback des nouvelles couches sont plus solides que les équivalents vêtements : réutiliser ces principes, pas toute la monolithe.
- Le test groom qualité vérifie réellement deux dependency graphs VIEWPORT/RENDER et conserve la sculpture; c'est une validation de comportement plus forte qu'une assertion sur le curseur. Les tests de reopen et de cache emballé sont utiles même si leurs fixtures externes limitent reproductibilité.


## Science et limites de validation externe

La source de dimensions antérieures existe : Ahmad Alsahli, Mohammad Qali, Jagan Kumar Baskaradoss, Dana AlOuda, Mubarak Alsaeed, 19 novembre 2025, *Maxillary Anterior Teeth Dimensions: A Biometric Analysis in a Kuwaiti Population*, Clinical, Cosmetic and Investigational Dentistry 17:539–548, DOI10.2147/CCIDE.S551820, https://pmc.ncbi.nlm.nih.gov/articles/PMC12640573/ . Les tables 2/3 consultées correspondent aux nombres JSON (par exemple centrale homme 8,94× 10,36 mm/femme 8,77× 9,57 mm). Population 126adultes koweïtiens, mesure clinique couronne sur modèles résine : aucune validation des enfants, molaires, gencives, langue ou géométrie complète n’en découle. Le résumé et table 2 donnent effectivement des écarts-types divergents; le JSON signale correctement cela. Ne pas transformer moyenne par sexe en prédicteur individuel clinique; conserver provenance et limites.

Le pivot mandibulaire JAW_HINGE(0,55;0,30), limites regard 45°/35°, amplitudes linguales et couplage paupière 0,30 sont explicitement provisoires. Aucun diagnostic d’erreur scientifique n’est déduit de leur seule nature empirique : ce sont des choix artistiques. La mâchoire est une charnière simple, pas modèle TMJ à translation; adapter la promesse fonctionnelle, puis calibrer si exigence biomécanique. L’interpolation sexuelle est un morph artistique entre références, pas loi physiologique.

ARKit est validé contre documentation officielle Apple, ce qui établit bien le sens gauche/droite du sujet et des coefficients distincts par œil; la conversion actuelle échoue à les préserver (ANI-009). Les visèmes sont des poses artistiques, leur liste de mémoire ne constitue pas conformité certifiée MPEG-4. Aucun texte de norme non accessible n’a été fabriqué. FACS décrit des unités d’action; les intensités artistiques 0–1 ne deviennent pas intensités mesurées FACS ni preuve d’émotion ressentie. La géométrie sourire doit être contrôlée, sans interprétation clinique.

Les aires PCA sont des proxys de moments et pas des surfaces de section exactes; une densité de maillage différente change les moments. Les plis nouveaux et les tests de normales détectent des défauts locaux, pas toutes les intersections de triangles. Le solveur minimise une énergie graphique empirique; aucune simulation de matériaux, masses/forces ou conservation de volume complète n’est implémentée dans ce domaine. Le flux local des joues ne prouve pas conservation tissulaire (ANI-025).


## Incohérences et limites : fiches argumentées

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

## Comparateurs utiles et limites de transfert

MPFB documente une topologie stable, des joint-cubes, helpers de vêtements et sous-rigs; cela illustre l’intérêt d’un contrat de repères/attaches explicite. CharMorph expose le choix de partage des matériaux et des modes de fitting : HumanLoom devrait rendre ce partage intentionnel au lieu de couplage silencieux. Ces comparateurs ne sont ni installés ni exécutés ici; aucune supériorité chiffrée n’est inventée. [MPFB, basemesh et helpers](https://static.makehumancommunity.org/mpfb/docs/assets/concept_basemesh_and_helpers.html), [MPFB, sous-rigs](https://static.makehumancommunity.org/mpfb/docs/rigging_mesh_assets.html), [CharMorph, options de matériaux](https://github.com/Upliner/CharMorph/blob/master/library.py), [CharMorph, fitting](https://github.com/Upliner/CharMorph/blob/master/assets.py).

SMPL sert de comparateur méthodologique : modèle ajusté et évalué sur données de corps, sans qu’il faille reprendre son asset, ses conditions d’usage ou son architecture dans HumanLoom. Ne pas confondre vraisemblance statistique et validité d’un individu. Pour une future calibration : définir population, âge, posture et unités, séparer entraînement/validation, reporter erreur par sous-groupe et incertitude, documenter droits et biais d’échantillonnage.

## Ce qui n’a pas été validé extérieurement

Toute la bibliographie historique n’a pas été relue intégralement. Les accès bloqués à un article sont explicités dans la note scientifique; aucune référence inaccessible ne sert de preuve unique. Les sources ouvertes servent aux principes décrits, pas à confirmer les coefficients privés du code. Pas de scan 3D indépendant, pas d’expertise clinique instrumentée, pas de mesure de propriétés de cheveux/tissu d’échantillons réels. Validité scientifique globale : **non vérifiable en l’état**, exactitude de plusieurs références transcrites : vérifiée. Aucune donnée privée ni code n’a été envoyé au web.
