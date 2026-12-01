# 09 — Tests et validation pratique

Audit indépendant du 25 novembre 2026. Dépôt `G:/_dev/BlenderDev/HumanLoom`, arbre de travail à `f621bcfd3bb72fc8a336d52aacb1c832cb1f1301`. Cible vérifiée : Blender 5.2.0 LTS, build `fbe6228777e7`, Windows 11. Sources conservées en lecture seule.

## Méthodologie réellement exécutée

Analyse AST/compilation syntaxique de 385 scripts, sans créer de pyc dans le source. Copie runtime/tools/docs puis processus Blender 5.2 séparés, `--background --factory-startup --offline-mode --threads 2 --python-exit-code 1`.77 scripts `validate/check` découverts : première passe 44 processus réussis,25échecs,4ignorés internes,3 historiques exclus,1installation exclue. Les 4ignorés ont besoin d’une bibliothèque d’animation externe; ils ne sont pas comptés comme passes. Les 3exclus ne sont pas supprimés.

Une deuxième copie reçoit les 21 entrées/groupes du registre SEED depuis `validation/` original en lecture seule,222 fichiers soit≈1,306 Gio. Les échecs dus à ces entrées sont rejoués; les résultats originaux restent conservés. 24 résultats de reprise consignés au moment de génération. Résultat effectif le plus récent par nom : {'PASS_PROCESSUS': 67, 'IGNORE_INTERNE': 4, 'ECHEC_PROCESSUS': 1, 'EXCLU_HISTORIQUE': 3, 'TIMEOUT': 1, 'EXCLU_EXECUTION': 1}. Aucun ratio de réussite global n’est présenté comme couverture fonctionnelle : les scopes et oracles diffèrent.

Les premiers processus de suite tournent simultanément : durées et seuils temps sous charge ne prouvent pas performance isolée. Les fichiers de sortie sont dans copies dédiées; les tests historiques peuvent y modifier leurs fixtures locales. Une reprise après interruption ne réécrit pas les résultats déjà consignés. Si une commande a été interrompue avant retour enregistré, aucun succès n’est inféré de son journal partiel.

## Résultats par script

| Test | Passe retenue | État processus | Qualification | Secondes | Fin de journal abrégée |
| --- | --- | --- | --- | --- | --- |
| check_delivery18 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 7.072 | ; Blender quit;  |
| check_groom_continuity25 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 72.73 | ; Blender quit;  |
| check_nature21 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 9.546 | ; Blender quit;  |
| check_review_scenes23 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 4.618 | ; Blender quit;  |
| validate_accessories | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 53.464 | RESULT PASS; Unable to remove directory;  |
| validate_age_dimensions | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 31.204 | ; Blender quit;  |
| validate_age_eye_fit | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.926 | ; Blender quit;  |
| validate_age_geometry | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.723 | ; Blender quit;  |
| validate_age_transitions | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 20.671 | ; Blender quit;  |
| validate_anatomy | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 43.351 | ; Blender quit;  |
| validate_animation_derived | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.49 | OK  L7_operateur_et_panneau {"piste_nla_ajoutee": true, "memes_actions_refusees": true}; RESULT PASS;  |
| validate_animation_derived_library | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.321 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_import | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 35.068 | RESULT PASS; Unable to remove directory;  |
| validate_animation_index | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.403 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_mapping | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 3.645 | OK  M12_dictionnaire_generique pas de nom de rig tiers dans le moteur (le préfixe de convention Mixamo-like est un jeton générique); RESULT PASS;  |
| validate_animation_mapping_library | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.602 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_mapping_ui | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.839 | OK  U7_desenregistrement ; RESULT PASS;  |
| validate_animation_retarget | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.884 | OK  N2_remplacement ; RESULT PASS;  |
| validate_animation_retarget_library | initiale | IGNORE_INTERNE | IGNORE_INTERNE | 2.283 | Blender 5.2.0 LTS (hash fbe 6228777e7 built 2026-07-14 01:35:40); RESULT IGNORÉ : aucune bibliothèque (--library DOSSIER ou variable HL_ANIMATION_LIBRARY);  |
| validate_animation_retarget_ui | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 7.706 | OK  R8_desenregistrement ; RESULT PASS;  |
| validate_animation_rigs_a5 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.43 | OK  A4_aucun_nom_de_tiers_dans_le_moteur "mapping.py et retarget.py"; RESULT PASS;  |
| validate_animation_ui | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 6.64 | OK  U10_desenregistrement ; RESULT PASS;  |
| validate_atlas14_measurements | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 16.682 | ; Blender quit;  |
| validate_atlas14_reopen | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.292 | ; Blender quit;  |
| validate_body_mass_neutral | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 12.391 | ; Blender quit;  |
| validate_cloth_sim | isolée | ECHEC_PROCESSUS | Assertion/critère non satisfait : interprétation dans le journal | 94.871 | RESULT FAIL S2b_penetration_<=_15_mm; Unable to remove directory;  |
| validate_controls | initiale | EXCLU_HISTORIQUE | EXCLU_HISTORIQUE | — |  |
| validate_correctives | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 174.148 | RESULT PASS; Unable to remove directory;  |
| validate_crowd | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 66.265 | RESULT PASS; Unable to remove directory;  |
| validate_delivery12_reopen | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.659 | ; Blender quit;  |
| validate_delivery13_reopen | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.959 | ; Blender quit;  |
| validate_dense_hair20 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 40.522 | ; Blender quit;  |
| validate_dental | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 26.83 | RESULT PASS; Unable to remove directory;  |
| validate_extended_body | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 77.107 | ; Blender quit;  |
| validate_eyelids_native | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 4.26 | OK  P1_zero_croisement_sur_la_cage_native {'cas': 11, 'en_echec': []}; RESULT PASS;  |
| validate_face_pilot | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 17.375 | OK  F8_sourire_duchenne_commande_unique {"equivalence_composantes_m": 0.0, "seuils": "angle 30-60 deg, ouverture <= -2 mm, net/brut <= 0.25, retournees <= 3, progressif = smoothstep +-0.02", "mesures" |
| validate_face_poses | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 18.026 | OK  P8_operateurs_et_panneau_galerie {"apply": true, "inconnue": true, "favori": true, "melange": true, "clip": true, "clip_fin": true, "retrait": true, "cuisson": true, "rapport": true, "vignettes":  |
| validate_garments | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 53.444 | RESULT PASS; Unable to remove directory;  |
| validate_garments_import | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 6.16 | OK  I5_operateur_d_import {"importes": 1}; RESULT PASS;  |
| validate_gaze | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.013 | OK  G8_paupieres_suivent_le_regard {"bas": {"blink_L": 0.2571, "blink_R": 0.2571, "eye_wide": 0.0}, "haut": {"blink_L": 0.0, "blink_R": 0.0, "eye_wide": 0.2571}, "droit": {"blink_L": 0.0, "blink_R": 0 |
| validate_geometry_quality | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 6.183 | ; Blender quit;  |
| validate_global_physique | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 50.281 | ; Blender quit;  |
| validate_groom25 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 205.31 | ; Blender quit;  |
| validate_groom28 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 38.93 | ; Blender quit;  |
| validate_groom_collision29 | avec fixtures | TIMEOUT | TIMEOUT | 240.256 | CONTACT29 {'frame': 2, 'max_stretch': 0.0034518430370844566, 'root_motion_mm': 0.027577571827820127, 'mean_tip_z_mm': -8.852480910718441, 'max_depth_mm': 0.0030409206118742205, 'penetrating_guides': 0 |
| validate_groom_quality26 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 58.448 | ; Blender quit;  |
| validate_groom_reopen25 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 17.568 | ; Blender quit;  |
| validate_groom_workflow25 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 18.343 | ; Blender quit;  |
| validate_hair20 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 36.292 | ; Blender quit;  |
| validate_human_amplitudes | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 77.122 | ; Blender quit;  |
| validate_human_native | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 8.988 | ; Blender quit;  |
| validate_human_nodes | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 25.502 | ; Blender quit;  |
| validate_human_ported | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 10.61 | ; Blender quit;  |
| validate_human_rig | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 44.118 | RESULT PASS; Unable to remove directory;  |
| validate_install | initiale | EXCLU_EXECUTION | EXCLU_EXECUTION | — |  |
| validate_landmark_sets | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 7.588 | ; Blender quit;  |
| validate_mass_render_surface | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 60.114 | ; Blender quit;  |
| validate_mass_transitions | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 22.706 | ; Blender quit;  |
| validate_measurements | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 8.988 | ; Blender quit;  |
| validate_model | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 38.593 | ; <instantane-audit>\tools\validate_model.py:89: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0;   ch |
| validate_modeling_batch | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 66.384 | ; Blender quit;  |
| validate_modeling_workflow | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 17.711 | ; Blender quit;  |
| validate_muscle_workflow | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 23.038 | ; Blender quit;  |
| validate_musculature | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 44.785 | ; Blender quit;  |
| validate_nature21 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 2.82 | ; Blender quit;  |
| validate_physics_profile22 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 8.475 | ; Blender quit;  |
| validate_physics_rest21 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 14.901 | ; Blender quit;  |
| validate_presets | initiale | EXCLU_HISTORIQUE | EXCLU_HISTORIQUE | — |  |
| validate_quickwins_step1 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 5.731 | ; Blender quit;  |
| validate_regional_compat18 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 5.941 | ; Blender quit;  |
| validate_regional_muscles18 | initiale | PASS_PROCESSUS | PASS_PROCESSUS | 125.751 | ; Blender quit;  |
| validate_regional_upgrade18 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 17.388 | ; Blender quit;  |
| validate_relief_render_surface | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 105.161 | ; Blender quit;  |
| validate_skin_relief | isolée | PASS_PROCESSUS | PASS_PROCESSUS | 33.847 | ; Blender quit;  |
| validate_surface_atlas15 | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 3.762 | ; Blender quit;  |
| validate_surface_atlas15_ages | avec fixtures | PASS_PROCESSUS | PASS_PROCESSUS | 6.554 | ; Blender quit;  |
| validate_surface_fix | initiale | EXCLU_HISTORIQUE | EXCLU_HISTORIQUE | — |  |

## Sondes indépendantes

| Sonde / preuve | Question et résultat |
| --- | --- |
| integration_probe.py/json/log | Références copie→original, couleur partagée, import dispatch KO, translation téléphone× 2, cloth mutes non restaurés, UUID cardinal;3cycles register stables. |
| science_probe.py/json/log | Expressions hors JSON, scale 0 accepté, yeux non détectés sous rig, projection stature/calibrage, compilateur 1+0. |
| science_second_probe.py/json/log | Centres oculaires pédiatriques non évalués, tête exclue seuil 1,3 m, sample 200/201, coupe analytique exacte. |
| science_rename_probe.py/json/log | Renommage modificateur : façade affiche 0 et écriture ignorée. |
| animation_probe.py/json/log | FCurve CONSTANT vs linéaire, Euler ZYX, cache cible, digest, overlapNaN, action renommée, langue 2e personnage, ARKit convergence et gradient section au repos. |
| groom_probe.py/json/log | 20 guides 45 cm :2280 points vs 240budgétés, ratio 9,5; approximation de collision repos, fibres pures finies. |
| cloth_dependencies_probe.py/json/log | Parcours récursif des groupes :2sous-groupes liés à installation, pas disparition réellement testée sur autre poste. |
| resource_probe.py/json/log | Inventaire NPZ finitude/dtypes, graphe courant, allocations 5créations et orphelins après suppression objets jetables. |
| portability_probe.py/json/log et reopen | Save/reopen sans extension : mouvement façade attendu 14 mm devient 0; réouverture statique distincte et nominale correcte. |
| failure_probe.py/json/log | Injection chemin yeux inexistant en mémoire : erreur et corps incomplet restant; aucun asset modifié. |

## Qualité et lacunes des tests

Les tests de géométrie possèdent de vraies fixtures de croisement, séparation, coplanarité, NaN et budget. Ceux de repères injectent des erreurs et vérifient restauration/topologie, bons points à préserver. L’équivalence native au moteur précédent est précise sur les états exécutés; elle n’est pas un oracle de plausibilité anatomique. Un lecteur et écrivain qui partagent la même approximation peuvent réussir un aller-retour tout en étant incompatibles avec Blender.

Priorités : P0/P1 de registre doivent devenir tests adverses indépendants; un cache doit être testé en changeant cible/repos/action à clés identiques; un duplicateur doit être testé sur personnage habillé et animé; une simulation doit être recalculée dans deux processus neufs pour revendiquer reproductibilité. La distance au point le plus proche avec signe de normale n’est pas un oracle universel d’intérieur. Les tests paupières doivent utiliser centres évalués et paires complètes avant filtrage. Les seuils doivent être fixés par besoin mesuré et versionnés; les modifier pour un nouveau rendu ne valide pas la nouvelle erreur.

`tools/run_tests.py` compare des régressions mais peut retourner 0pour de nouveaux échecs (INT-004). Ajouter statuts séparés PASS/FAIL/SKIP/BLOCKED et préconditions déclarées, un code de sortie strict, JUnit/JSON et un lot minimal depuis clone neuf. Les fixtures de compatibilité synthétiques ne doivent pas être décrites comme vrais anciens fichiers; compléter avec archives autorisées et empreintes. Contrôler statique et animation, frames/subframes, mode, unités, parents, noms modifiés, Undo et perte de référence.

## Stratégie de validation cible

1. Unités pures : vecteurs/quaternions/IK/temps/cache avec oracles analytiques, échelles extrêmes et valeurs non finies.
2. Intégration Blender : création/duplication/remplacement/import/save-reopen sur usine vierge, panne injectée à chaque étape.
3. Mesures/science : primitives analytiques et protocoles anthropométriques explicites; séparation données d’ajustement et de validation.
4. Scénarios transversaux : deux personnages, deux scènes, vêtement importé+robe simulée+correctifs+regard, puis copie/suppression/Undo.
5. Performance contrôlée : échauffement/répétitions/p 95 et coûts séparés, seuils adaptés au matériel/documentés.
6. Distribution : manifeste/build, création depuis archive sans tools, références externes contrôlées, cycle activation/désactivation réel en configuration temporaire autorisée.

L’installation effective via préférences Blender n’a pas été exécutée afin de respecter l’absence de modification de l’environnement; le paquet a été construit/inspecté et toutes ses ressources runtime sont présentes. Aucun test n’est qualifié d’exécuté sur la seule base d’une ancienne documentation.
