# Dossier de préparation de l'audit indépendant (HumanLoom 1.0 bêta)

Ce document est écrit pour un auditeur externe. Il décrit ce qui existe, comment tout rejouer, et **liste sans l'embellir** ce qui est partiel, non mesuré ou jamais testé. Aucun résultat n'a été retouché pour « passer » : un critère modifié est signalé avec sa raison. État : **dossier de la version `1.0.0-beta` (28 nov. 2026).** Les chiffres datés viennent de `SUIVI_REPRISE.md` et des journaux de `tools/run_tests.py`.

## 1. Périmètre

- Extension Blender **5.2 uniquement** (`extension/blender_manifest.toml`), identifiant `human_modeling` conservé pour la compatibilité des installations.
- Fonctions : corps humain natif (nœuds géométriques, schéma 10), visage (commandes, poses, ARKit partiel), squelette HumanLoom (LBS + DQS), retargeting d'animations de la bibliothèque de l'utilisateur, vêtements procéduraux et importés, accessoires, foule, tissu natif expérimental (robes), groom (cheveux, pilosité).
- Hors périmètre : aucun asset tiers n'est livré (animations, vêtements) ; pas de calibration clinique ; pas d'export vers d'autres moteurs au-delà des formes cuites du visage.

## 2. Architecture (voir `CLAUDE.md`, `docs/`, `CONCEPTION_*.md`)

Corps = maillage de base + groupe « HL Human » (113 entrées) piloté par les entrées du modificateur ; façade `Object.humanloom`. Rig = deux modificateurs Armature (LBS/DQS) sur des poids stockés (`extension/data/human_rig_*.npz`). Les sous-systèmes sont dans `extension/` (un module par domaine) ; la logique pure (solveur, retargeting, simulation de foule) est testable sans scène.

## 3. Rejouer les vérifications

```powershell
$env:TEMP='G:/hl_work/tmp'; $env:TMP='G:/hl_work/tmp'
$env:HL_ANIMATION_LIBRARY='<dossier d export de votre bibliothèque>'
python tools/run_tests.py --out G:/hl_work/suite --seed-validation <dossier validation/> --timeout 3000
python tools/check_docs_consistency.py
python tools/build_pipeline.py --check
```

- La suite lance chaque `validate_*` / `check_*` dans un Blender 5.2 headless isolé (clone du dépôt) ; `validate_groom_collision29` est **ignoré** (travail en cours de l'utilisateur). Les tests chronométrés (p. ex. `validate_garments` G5) dépendent de la charge de la machine. Les tests d'animation nécessitent une bibliothèque d'animations de l'utilisateur (non fournie).
- Dernier résultat complet (28 nov. 2026, version `1.0.0-beta`, worktree `integration/beta`, sorties sur `G:/hl_work/suite/final`) : **121/122 requis OK** ; non requis : `validate_groom_collision29` IGNORÉ (travail en cours de l'utilisateur), `validate_controls`, `validate_presets`, `validate_surface_fix` OBSOLÈTES. `python tools/validate_install.py <dossier>` : PASS (archive de 21 730 736 octets, construite hors dépôt). Les tests chronométrés dépendent de la charge de la machine ; chaque test est rejouable seul (`--filter`).

## 4. Méthode de preuve

Chaque correction de l'audit (registre `_audit/11_REGISTRE_DES_CONSTATS.csv`, 68 constats) a un test écrit **avant** la correction et exécuté sur une copie du `HEAD` précédent (échec attendu) puis sur le code corrigé. Les contrôles négatifs sont indiqués dans les en-têtes des tests. Les jugements visuels (épaule, bouche, groom) reposent sur des planches Workbench relues ; elles ne sont pas des mesures.

## 5. Registre des limites connues (sans embellissement)

| Domaine | Limite | Source |
| --- | --- | --- |
| Épaule | Flexion sagittale > 135° : « tente » flanc/pectoral persistante. Huit approches mesurées et rejetées (A à I, dont densification locale du maillage, poids par chaleur, os d'aisselle). Seul le rythme scapulo-huméral aide. Piste NON testée : retopologie complète du buste à boucles alignées sur le pli axillaire. | `CONCEPTION_RIG_CORRECTIFS.md` §12, §16, §17 |
| Vêtements | Manche de veste : pénétration du coude de 8 à 13 mm sans passe « Dégagement » (opt-in, ~15 ms par pièce et par image). Défaut actif sur les couches extérieures rejeté (imbrication cassée au repos, 2,3 % > 2 %). | §14, §18 |
| Correctifs de flexion | Coupés par défaut ; report sur robes/importées par projection : effet jamais jugé à l'œil. | `SUIVI_REPRISE.md` |
| Tissu | Solveur XPBD natif expérimental de Blender : résultats non généralement validés ; coût par robe mesuré sur une machine. | `docs/foule.md`, `docs/groom.md` |
| Groom | Physique XPBD expérimentale ; profil validé limité (mèches de 6 cm) ; résidus natifs non exposés ; matériau Principled Hair : Cycles seulement (avertissement affiché, pas de repli EEVEE). | GRM-012, GRM-019 |
| Morphologie | Commandes artistiques ; aucune calibration clinique ni validation sur population (voir `docs/statut-scientifique-morphologie.md`). | SCI-007 |
| Visage | ARKit : couverture pondérée partielle (mouthRoll et eyeLook non couverts par des formes de peau). | `SUIVI_REPRISE.md` |
| Retargeting | Référentiels incohérents refusés, pas convertis ; la bibliothèque ne conserve pas le squelette source ; fixtures BVH/glTF/FBX avec oracle Blender : `tools/validate_import_formats_oracle.py` (lecture du noyau = pose évaluée par Blender, 0,000 mm, avec ou sans échelle/rotation d'objet) ; conversion automatique de référentiels non faite (refus). | ANI-006, ANI-028 |
| Données de scène | Un seul groupe de nœuds « HL Human » partagé par tous les corps d'un fichier (RAM et taille non mesurées). | INT-006 |
| Construction des assets | Pas d'orchestrateur de reconstruction (voir `docs/construction-des-assets.md` : pourquoi l'ordre est introuvable et ce qu'il faudrait) ; `build_human_rig.py --check` diffère des poids livrés ; ordre des étapes « à confirmer » ; seules les empreintes des sorties sont vérifiées. | INT-007, `tools/build_pipeline.py` |
| Poitrine, cage thoracique, abdominaux (lot T1) | Commandes artistiques sur une cage de ~26 mm entre sommets : abdominaux discrets sur la cage féminine ; plage de poitrine qualifiée : au plus deux réglages au-delà de ±0,6 (0 face retournée sur 929 combinaisons mesurées) ; au-delà, des faces peuvent se retourner (jusqu'à 6 avec les huit réglages à ±1) et le panneau avertit ; centre du sein compromis entre sexes ; références citées non toutes relues à la source ; asymétrie du groupe réduite à 8 mm près, pas supprimée. | `extension/CREDITS.md`, tests `validate_breast_controls`, `validate_abs_definition` |
| Constats partiels | GRM-012 (domaine physique), GRM-016 (schémas JSON de scène, datablocks partagés), ANI-023 (aperçus de retargeting), ANI-028, SCI-009 (aucun candidat brut pour la preuve numérique), INT-005 (guide, notes de version). | `SUIVI_REPRISE.md` |
| Foule (mesures) | 100 personnages : 361 s de génération, 8,3 à 13,1 Go, 167,7 ms/image avec LOD (≈ 6 i/s, pas de temps réel) ; élimination hors caméra par clés animées : aucun gain (cause mesurée : les clés de `hide_viewport` n'évitent pas l'évaluation) ; masquage statique par gestionnaire (nouveau) : 40 personnages −42 % (267,6 → 154,5 ms), 100 personnages −29 % (667,8 → 473,4 ms), 299 ms avec niveaux de détail ; une exécution par mesure, une machine. | `docs/foule.md` |
| Tissu en foule | Cuisson des proches (`bake_near`) : la jupe en paquet d'un personnage en marche était due aux réglages par défaut du tissu (5 sous-pas/15 itérations) ; corrigée par 19 sous-pas/30 itérations (planche avant/après relue, une scène de 8 personnages, non validée par l'utilisateur, coût de cuisson non remesuré) ; robes sans tissu rigides et gonflées. Mesure de robes à 100 non tentée. | `docs/foule.md` |
| Cinématique | Valgus du coude : option de pose (13°), inactive, décroissance avec la flexion non vérifiée ; PAS de squelette v4 (le repos suit le maillage). Rétroversion du bassin : bloquée (aucune loi publiée vérifiée). Rotation du cou et tibiale : inactives (mesures sans gain net/ non validées à l'œil). | `CONCEPTION_RIG_CORRECTIFS.md` §15, §19 |
| Coûts de pose des pièces | GRM-015 profilé, non optimisé : t-shirt 0,20 s, jean 0,24 s, robe longue 0,53 s, sac à main 0,58 s, parapluie 2,3 s, autres ≤ 0,3 s (une machine, une exécution) ; les gains annoncés par le constat (cache NPZ, KDTree, FK sans depsgraph) ne sont pas réalisés. | `SUIVI_REPRISE.md` |
| Constats ouverts / partiels | ANI-022 (pré-vol mémoire, annulation par API et par Échap Windows faits ; lecture réelle d'Échap jamais testée par un humain, pas de génération par lots reprenable, hash spatial et benchmarks p50/p95 non faits), ANI-023 (aperçu et import : cycle de vie testé ; pas de jetons de version des identifiants), GRM-012 (résidu XPBD lisible et mesuré ; pas de profil validé ni de seuil publié), GRM-016 (schéma des paramètres de pièces ; datablocks partagés et tenues/accessoires non faits), ANI-026 (banc ORACLE ajouté : `tools/validate_retarget_oracle.py`, action écrite puis évaluée par Blender = cinématique NumPy à 0,000 mm sur 4 modes ; ne valide PAS la fidélité sémantique du retargeting ni les fixtures FBX/BVH/glTF), SCI-008 (profilé : une mesure 28,5 ms, un ajustement 1,34 s pour 18 évaluations dont l'essentiel est la mise à jour du graphe ; aucune optimisation, non justifiée ; le chiffre « 29 reconstructions » du constat n'est pas retrouvé). |

## 6. Ce qui n'a jamais été testé

- Interface interactive réelle (clics, modales, Échap pendant une opération modale), relecture visuelle des panneaux. **Annuler/Rétablir** : sondé par `tools/probe_undo.py` (instance Blender AVEC fenêtre, ressources isolées ; `ed.undo` ne fonctionne pas en arrière-plan). Constat méthodologique : un opérateur appelé depuis Python (même un cube natif) NE pousse PAS d'étape d'annulation ; le sondage imite donc l'interface en poussant une étape (`ed.undo_push`) après chaque opérateur, puis annule et rétablit. Résultat du 29 nov. 2026 : annuler ET rétablir restaurent l'état observable (objets, armatures, maillages, pilosité, dentition, pièces, couleur de pièce, accessoires, foule) pour création d'un humain, installation du squelette, ajout d'un vêtement, couleur, accessoire, dentition lactéale, pilosité (groom), génération d'une foule de 3 ; « mise à jour du squelette » : non jugeable (aucun changement observable sur le corps par défaut). Contrôle statique : sur 90 opérateurs, les 15 sans option UNDO n'écrivent pas dans la scène (exports, rapports, état d'interface). LIMITES : l'étape d'annulation est poussée par le test, pas par un clic réel ; l'état Python hors fichier (caches de module, minuteurs) n'est pas jugé ; Échap modal non testé ; pas de test à la main.
- Lecture réelle de la touche Échap pendant « Générer la foule » (GetAsyncKeyState, Windows) et annulation modale par un humain ; masquage statique en lecture d'animation interactive. - Foule de 100 personnages en session interactive réelle (la mesure scriptée en processus isolé existe : 167,7 ms par image avec niveaux de détail, 8 à 13 Go de mémoire ; voir `docs/foule.md`) ; foule avec tissu à grande échelle ; 150/300 personnages seulement par extrapolation ou mesure ponctuelle.
- Autres versions de Blender que 5.2 ; autres systèmes que Windows ; installation depuis l'archive sur une machine vierge autre que celle de développement.
- Bandes NLA et pilotes de la conversion de l'animation par la façade (code présent, parcours non testé).
- Corps dont la cage échoue au calcul de poids par chaleur (cas de l'homme âgé, I-49 documenté).

## 7. Décisions de conception et raisons

- Corps natif par nœuds plutôt que clés de forme : paramètres sur le modificateur, groupe partagé, aucune dépendance aux anciennes clés ; l'ancien moteur reste lisible pour la migration.
- DQS + LBS en deux modificateurs : tronc et membres sans « bonbon » aux torsions, vêtements en cohérence avec le corps.
- Valeurs par défaut prudentes : correctifs de flexion, dégagement des vêtements, rotation du cou et de la tibia, XPBD du groom sont **inactifs par défaut** tant qu'ils ne sont pas validés à l'œil ou mesurés.
- Aucune donnée tierce embarquée ; références transcrites avec leurs limites (`extension/data/*.json`, `extension/CREDITS.md`).

## 8. Fichiers et assets avec provenance

- `extension/data/human_nodes.blend` (groupe + maillage + couches de forme), `human_eyes.blend`, `human_rig_*.npz`, `human_jaw_weights.npz`, `human_sockets.json` : générés par les scripts `tools/build_*` (voir `tools/build_manifest.json` pour les empreintes) ; géométrie de base d'origine : `extension/CREDITS.md`.
- Références : `physique-references.json`, `dental_reference.json`, `face_reference.json` (sources citées dans chaque fichier).
Version du manifeste : `1.0.0-beta.2`. Empreintes SHA-256 (16 premiers caractères ; complètes dans `tools/build_manifest.json`, vérifiables par `python tools/build_pipeline.py --check`) :

| Asset | SHA-256 |
| --- | --- |
| `extension/data/human_eyes.blend` | `325dab1a240042f6…` |
| `extension/data/human_jaw_weights.npz` | `db7d5d57e968a4b2…` |
| `extension/data/human_nodes.blend` | `af2cc99cdeb79b78…` |
| `extension/data/human_rig_anchors.json` | `cdc199d28ae2f8c5…` |
| `extension/data/human_rig_weights.npz` | `0233628493c03b18…` |
| `extension/data/human_sockets.json` | `216ac2016ab29601…` |

## 9. Journaux et traçabilité

`SUIVI_REPRISE.md` (journal daté de chaque lot, avec les avant/après et les limites), `_audit/pilotage/ETAT_LOTS.json` (état des lots), `CONCEPTION_*.md` (décisions et mesures), `docs/audit/` (rapports initiaux, conservés intacts).
