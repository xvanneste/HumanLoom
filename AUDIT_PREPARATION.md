# Dossier de préparation de l'audit indépendant (HumanLoom 1.0 bêta)

Ce document est écrit pour un auditeur externe. Il décrit ce qui existe, comment tout rejouer, et **liste sans l'embellir** ce qui est partiel, non mesuré ou jamais testé. Aucun résultat n'a été retouché pour « passer » : un critère modifié est signalé avec sa raison. État : **brouillon en cours de construction** (les rubriques marquées « À COMPLÉTER » dépendent des derniers lots). Les chiffres datés viennent de `SUIVI_REPRISE.md` et des journaux de `tools/run_tests.py`.

## 1. Périmètre

- Extension Blender **5.2 uniquement** (`extension/blender_manifest.toml`), identifiant `human_modeling` conservé pour la compatibilité des installations.
- Fonctions : corps humain natif (nœuds géométriques, schéma 10), visage (commandes, poses, ARKit partiel), squelette HumanLoom (LBS + DQS), retargeting d'animations de la bibliothèque de l'utilisateur, vêtements procéduraux et importés, accessoires, foule, tissu natif expérimental (robes), groom (cheveux, pilosité).
- Hors périmètre : aucun asset tiers n'est livré (animations, vêtements) ; pas de calibration clinique ; pas d'export vers d'autres moteurs au-delà des formes cuites du visage.

## 2. Architecture (voir `CLAUDE.md`, `docs/`, `CONCEPTION_*.md`)

Corps = maillage de base + groupe « HL Human » (77 entrées) piloté par les entrées du modificateur ; façade `Object.humanloom`. Rig = deux modificateurs Armature (LBS/DQS) sur des poids stockés (`extension/data/human_rig_*.npz`). Les sous-systèmes sont dans `extension/` (un module par domaine) ; la logique pure (solveur, retargeting, simulation de foule) est testable sans scène.

## 3. Rejouer les vérifications

```powershell
$env:TEMP='G:/hl_work/tmp'; $env:TMP='G:/hl_work/tmp'
$env:HL_ANIMATION_LIBRARY='<dossier d export de votre bibliothèque>'
python tools/run_tests.py --out G:/hl_work/suite --seed-validation <dossier validation/> --timeout 3000
python tools/check_docs_consistency.py
python tools/build_pipeline.py --check
```

- La suite lance chaque `validate_*` / `check_*` dans un Blender 5.2 headless isolé (clone du dépôt) ; `validate_groom_collision29` est **ignoré** (travail en cours de l'utilisateur). Les tests chronométrés (p. ex. `validate_garments` G5) dépendent de la charge de la machine. Les tests d'animation nécessitent une bibliothèque d'animations de l'utilisateur (non fournie).
- Dernier résultat complet connu : 102/104 requis OK (copie figée, 28 nov. 2026), les deux écarts étant expliqués dans `SUIVI_REPRISE.md` (README absent du clone isolé ; test groom ignoré). **À COMPLÉTER** : résultat de la suite finale de la 1.0 bêta.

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
| Retargeting | Référentiels incohérents refusés, pas convertis ; la bibliothèque ne conserve pas le squelette source ; aucune fixture FBX/BVH/glTF avec oracle depsgraph. | ANI-006, ANI-028 |
| Données de scène | Un seul groupe de nœuds « HL Human » partagé par tous les corps d'un fichier (RAM et taille non mesurées). | INT-006 |
| Construction des assets | Pas d'orchestrateur de reconstruction ; `build_human_rig.py --check` diffère des poids livrés ; ordre des étapes « à confirmer » ; seules les empreintes des sorties sont vérifiées. | INT-007, `tools/build_pipeline.py` |
| Constats partiels | GRM-012 (domaine physique), GRM-016 (schémas JSON de scène, datablocks partagés), ANI-023 (aperçus de retargeting), ANI-028, SCI-009 (aucun candidat brut pour la preuve numérique), INT-005 (guide, notes de version). | `SUIVI_REPRISE.md` |
| Constats ouverts | ANI-022 (échelle de la foule), ANI-026 (tests oracle d'animation), GRM-015 (coûts des robes/accessoires), SCI-008 (solveur de mensurations) : **À COMPLÉTER**. | registre |

## 6. Ce qui n'a jamais été testé

- Interface interactive réelle (clics, modales, Échap pendant une opération modale), Annuler/Rétablir (Undo/Redo) sur les opérateurs créés, relecture visuelle des panneaux.
- Foule de 100 personnages en session interactive réelle (la mesure scriptée en processus isolé existe : 167,7 ms par image avec niveaux de détail, 8 à 13 Go de mémoire ; voir `docs/foule.md`) ; foule avec tissu à grande échelle ; 150/300 personnages seulement par extrapolation ou mesure ponctuelle.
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
- **À COMPLÉTER** : tableau final des empreintes SHA-256 et de la version à l'issue du lot H.

## 9. Journaux et traçabilité

`SUIVI_REPRISE.md` (journal daté de chaque lot, avec les avant/après et les limites), `_audit/pilotage/ETAT_LOTS.json` (état des lots), `CONCEPTION_*.md` (décisions et mesures), `docs/audit/` (rapports initiaux, conservés intacts).
