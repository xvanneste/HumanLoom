# HumanLoom 1.0.0-rc.1 — procédure de test (de l'installation aux vérifications visuelles)

Version candidate à tester. Blender 5.2 uniquement. Durée : 2 à 3 h pour tout, 30 min pour le parcours minimal (phases 0 à 4).
Chaque test a un **résultat attendu** et une case à cocher. Notez tout écart dans la fiche de la phase 12.

## Phase 0 — Préparation (5 min)

1. **Ne testez pas dans votre session de travail ni dans vos scènes uniques.** Faites une copie des `.blend` que vous voulez utiliser (phase 10).
2. **Environnement Blender isolé** (recommandé : l'extension et ses préférences n'entrent pas dans votre configuration habituelle). Dans PowerShell :

```powershell
$env:BLENDER_USER_RESOURCES = "G:\hl_test_blender"; & 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
```

Tout ce que Blender installe ou configure va dans `G:\hl_test_blender`. Pour repartir de zéro : fermez Blender et supprimez ce dossier.
3. Fichier à installer : le zip `human_modeling-1.0.0-rc.1.zip` **publié avec son fichier `human_modeling-1.0.0-rc.1.zip.sha256`** (même dossier, livrés ensemble ; le numéro de version change à CHAQUE nouveau candidat : un zip du même nom ne peut donc pas être un autre contenu). **Avant d'installer, vérifiez l'empreinte** : `Get-FileHash .\human_modeling-1.0.0-rc.1.zip -Algorithm SHA256` doit afficher exactement la valeur du fichier `.sha256` ; sinon, ne l'installez pas. Pour le reconstruire vous-même : dossier `extension/`, commande `blender --command extension build`, puis `python tools/publish_build.py <zip> <dossier_de_publication>`.
4. Gardez sous la main le dossier de votre **bibliothèque d'animations** (celui qui contient `inventory.json`).

- [ ] Blender 5.2 démarre dans l'environnement isolé, sans extension HumanLoom (Préférences ▸ Extensions ▸ Installées).

## Phase 1 — Installation (5 min)

1. Préférences ▸ Extensions ▸ menu ⌄ (en haut à droite) ▸ **Installer depuis le disque…** → choisir le zip.
2. Activer **HumanLoom** si ce n'est pas automatique.
3. Dans les préférences de l'extension : **Dossier de bibliothèque** = votre dossier d'animations ; **Dossier de cache** : laisser vide.

**Attendu** : aucune erreur dans la console système (Fenêtre ▸ Basculer la console système) ; l'extension s'affiche en version **1.0.0-rc.1** ; un onglet **Humain** apparaît dans la barre latérale de la vue 3D (touche N).

- [ ] Version affichée 1.0.0-rc.1
- [ ] Onglet Humain présent
- [ ] Aucune erreur dans la console

**Test de désinstallation / réinstallation** : désactivez puis réactivez l'extension, puis redémarrez Blender. L'onglet doit revenir sans erreur.

- [ ] Désactivation / réactivation / redémarrage propres

## Phase 2 — Premier humain (10 min)

1. Scène neuve (Fichier ▸ Nouveau ▸ Général). Supprimez le cube.
2. **Ajouter ▸ Maillage ▸ Humain** (ou le bouton du panneau Humain).
3. Dans l'onglet Humain : bougez quelques curseurs du **Corps** (taille, corpulence, musculature) et du **Visage**.
4. Essayez un **préréglage** (panneau Préréglages) puis **Enregistrer le préréglage** et **Charger un préréglage**.

**Attendu** : le corps se déforme en direct, sans erreur ; le préréglage enregistré se recharge à l'identique ; sexe et âge changent la morphologie (rappel : `sex = 0` donne une morphologie féminine, comme l'étiquette « Féminine » à gauche dans l'interface).

- [ ] Création sans erreur
- [ ] Curseurs corps et visage réactifs
- [ ] Préréglage enregistré puis rechargé à l'identique
- [ ] Sexe et âge : morphologie cohérente

## Phase 3 — Annuler / Rétablir (10 min) — priorité : jamais testé par un humain

Faites chaque opération puis **Ctrl+Z** (Annuler) puis **Ctrl+Shift+Z** (Rétablir) :

| Opération | Annuler doit… | Rétablir doit… |
|---|---|---|
| Créer un humain | supprimer l'humain | le recréer |
| Appliquer le squelette (phase 4) | retirer le squelette | le remettre |
| Ajouter un vêtement (phase 7) | retirer le vêtement | le remettre |
| Changer une couleur de vêtement | revenir à l'ancienne couleur | reprendre la nouvelle |
| Ajouter un accessoire | le retirer | le remettre |
| Générer des poils / cheveux (phase 9) | les retirer | les remettre |
| Générer une foule (phase 8) | retirer toute la foule | la remettre |

**Attendu** : un seul Ctrl+Z annule UNE opération (pas deux, pas zéro). Notez toute opération qui annule trop, pas assez, ou laisse des restes (objets orphelins dans l'Outliner ▸ Fichier de données).

- [ ] Tous les cas du tableau conformes (sinon : noter lesquels)

## Phase 4 — Squelette (15 min)

1. Sélectionnez l'humain. Panneau **Squelette du corps** → **Appliquer le squelette** (poids « stockés », puis refaire sur un autre humain avec « recalculés »).
2. Passez en **Mode pose**, tournez quelques os : coude, genou, épaule, hanche, cou, mâchoire (`jaw`).
3. Changez la morphologie (corpulence, taille). Le statut doit passer à **Obsolète** ; cliquez **Mettre à jour le squelette**.
4. Changez le **sexe** ou l'**âge** : **les dents, la gencive et la langue doivent se mettre à jour AUTOMATIQUEMENT** (environ 1 s après le dernier réglage).
5. Ouvrez la bouche (mâchoire, 10° puis 20°) : la fente de la bouche ne doit pas être une bande plate à 10° (bouche ovale).
6. **Dupliquer** l'humain avec le bouton **Dupliquer le personnage** (panneau Humain, onglet Humain de la barre latérale) : le squelette est copié aussi et la copie se pose indépendamment de l'original (tournez un os de la copie : l'original ne bouge pas). **N'utilisez pas Maj+D** sur le corps seul : Blender ne copie alors ni le squelette, ni les yeux, ni la pilosité, et la copie reste déformée par le squelette de l'original (le panneau Humain l'indique).
7. **Retirer le squelette** : armature, groupes de poids et modificateur disparaissent.

**À regarder à l'œil** : plis au coude/genou (corrects sans correctifs, c'est voulu), épaule levée vers l'avant au-delà de 135° (**limite connue**, voir phase 12), dents qui suivent la morphologie.

- [ ] Squelette appliqué (poids stockés ET recalculés)
- [ ] Mise à jour après changement de morphologie
- [ ] Dents/langue automatiques après changement de sexe/âge
- [ ] Bouche ovale à 10°
- [ ] « Dupliquer le personnage » copie le squelette, pose indépendante de la copie
- [ ] Retrait propre

## Phase 5 — Animations et retargeting (30 min)

1. Panneau **Mapping des animations** : choisir la source et appairer ; **Bibliothèque d'animations** : parcourir la galerie (les vignettes se génèrent en tâche de fond).
2. **Appliquer l'animation** sur l'humain, lire (Espace). Testez : marche, accroupi, rotation de tête, bras levés.
3. **Rythme scapulo-huméral** (activé par défaut) : levez les bras à 180° (animation « bras levés »), puis **désactivez** la case et comparez.
4. Options inactives par défaut, à comparer : **rotation du cou**, **rotation tibiale**, **Angle de port du coude** (13°). Planches de décision : `G:\hl_work\point5\planche_cou_tibia.png` et `valgus_*.png`. Activez, regardez, dites si vous les voulez ACTIVES par défaut.
5. **Changez de fichier** de bibliothèque pendant un aperçu : aucune erreur (corrigé en 1.0).
6. **Rendre l'animation indépendante de l'extension** : puis désactivez l'extension, rouvrez le fichier : l'animation doit se lire.
7. Animations dérivées (panneau dédié).

**Attendu** : pas de glissement de pieds visible, pas d'os retourné, pas d'erreur ; les options inactives donnent les différences décrites.

- [ ] Application et lecture sans erreur
- [ ] Rythme scapulo-huméral : différence visible, désactivable
- [ ] Cou / tibia / angle du coude : décision notée (actif par défaut : oui / non)
- [ ] Changement de fichier pendant un aperçu : OK
- [ ] Animation lisible sans l'extension

## Phase 6 — Visage (20 min)

1. Panneau **Poses du visage** : expressions, visèmes, regard, langue.
2. Commandes **ARKit** : testez surtout `mouthDimple`, `mouthLowerDown`, `mouthRoll` (haut/bas) et les yeux indépendants.
3. Exportez en ARKit si vous avez un usage (optionnel).

**Attendu** : pas de lèvres qui traversent les dents ; couverture ARKit mesurée annoncée dans les notes de version (certaines commandes restent non couvertes : voir `AUDIT_PREPARATION.md`).

- [ ] Expressions et visèmes corrects
- [ ] Commandes ARKit : lesquelles semblent fausses ?

## Phase 7 — Vêtements, accessoires, robes (30 min)

1. Panneau **Vêtements** : ajoutez une veste, un t-shirt, un jean, une robe depuis la galerie. Changez les couleurs.
2. **Coude de la veste** : pliez le bras à 90°, 110°, 135°. Cherchez une pénétration du bras dans la manche. Activez la passe **Dégagement** (opt-in) et recomparez. **C'est le point à valider à l'œil.**
3. Accessoires (panneau **Accessoires**) : lunettes, etc. ; déplacez-les, changez de morphologie.
4. Robe : panneau **Tissu (robes)** → simulez, puis **cuisez**. Testez sur un personnage immobile ET en marche (la jupe en marche était effondrée, corrigée par de nouveaux réglages : à confirmer).
5. Genou/coude avec une robe ou une pièce importée : les correctifs HLC sont reportés par projection (désactivés par défaut).

- [ ] Vêtements ajoutés, couleurs OK
- [ ] Veste au coude : pénétration acceptable ? (noter les angles)
- [ ] Accessoires suivent le corps
- [ ] Robe : tissu stable immobile ET en marche

## Phase 8 — Foule (30 min)

1. Panneau **Foule** : générez **10** personnages, puis **50**. Observez le temps et la mémoire (Gestionnaire des tâches Windows).
2. **Annuler la génération** : lancez 100 personnages et **maintenez Échap** pendant la génération (Windows). Attendu : annulation, rien de conservé, barre de progression visible. **Jamais testé par un humain.**
3. Le **pré-vol mémoire** doit refuser une génération trop grosse pour votre mémoire libre (message explicite) avant de créer quoi que ce soit.
4. **Masquer hors caméra** (masquage statique) : placez une caméra, cliquez, lancez la lecture : le nombre d'images par seconde doit monter. Si vous déplacez la caméra, il faut recliquer (résultat figé).
5. **Niveaux de détail (LOD)** et **cuisson des robes proches** (`bake_near` : uniquement sur demande).
6. Enregistrez, fermez, rouvrez : le masquage doit rester actif.

**Attendu (mesuré)** : 100 personnages ≈ 3 images/s avec masquage statique + LOD, 8 à 13 Go de mémoire, génération ≈ 6 min. **Ce n'est PAS temps réel** : c'est connu.

- [ ] 10 et 50 personnages : OK
- [ ] Échap annule proprement
- [ ] Pré-vol mémoire refuse correctement
- [ ] Masquage statique : gain visible, persiste après réouverture

## Phase 9 — Cheveux et poils (groom) (20 min)

1. Panneau **Groom** : générez cheveux, sourcils, barbe, poils du corps (11 régions).
2. Densité d'aperçu vs rendu ; physique « suit le corps » vs XPBD (expérimental).
3. Bouton **Lire le résidu du solveur** (XPBD) : donne un nombre, **pas un critère de réalisme**.
4. Exportez / importez les réglages JSON d'une région.

**Attendu** : régions indépendantes, pas de crash ; la physique XPBD est expérimentale (non validée).

- [ ] 11 régions générées
- [ ] Physique « suit le corps » stable
- [ ] Export/import JSON des réglages

## Phase 10 — Anciennes scènes (migration) (20 min) — IMPORTANT

1. **Copiez** un ancien `.blend` (fait avec 0.16.0 ou plus ancien) dans `G:\hl_test_blender\scenes\` et ouvrez la COPIE.
2. Vérifiez : le corps s'ouvre (anciens groupes de nœuds « HL Human » mis à niveau automatiquement), le panneau Squelette signale **À configurer** ou **Obsolète** si le rig est ancien → **Mettre à jour le squelette** (poids sauvegardés d'abord).
3. Enregistrez, fermez, rouvrez : état identique.
4. **Ne testez pas le retour en arrière** (1.0 → 0.16.0 : non testé, voir notes).

- [ ] Ancienne scène ouverte sans erreur
- [ ] Mise à jour du squelette OK
- [ ] Enregistrer / rouvrir : identique

## Phase 11 — Rendu et export (optionnel, 15 min)

Rendu Cycles/EEVEE d'un humain + vêtement + cheveux ; export FBX ou glTF si vous en avez l'usage.

- [ ] Rendu sans erreur ni objet manquant

## Phase 12 — Fiche de résultat

À remplir et à me renvoyer (copier-coller ici) :

```
Version : 1.0.0-rc.1 (SHA-256 du zip : ........)          Date :            Machine / GPU / RAM :
Phases réussies :
Phases avec problème : (phase, étape, ce que vous avez vu, capture d'écran si possible)
Annuler/Rétablir : tout OK / cas qui posent problème :
Échap pendant la génération de foule : OK / non
Veste au coude : acceptable / pénétration à partir de ___°
Jupe en marche : OK / effondrée
Angle du coude, rotation du cou, rotation tibiale : actifs par défaut ? oui / non (par option)
Bouche à 10° : OK / bande plate
Épaule levée > 135° : tente visible ? (limite connue)
Performances foule (10 / 50 / 100) :
Erreurs dans la console système :
```

## Limites connues (ne pas les compter comme nouvelles anomalies)

- **Épaule levée vers l'avant au-delà de 135°** : la « tente » du flanc persiste (neuf approches mesurées et rejetées).
- **Foule** : pas de temps réel à 100 personnages ; tissu en marche non validé par vous.
- **Rétroversion du bassin** : non implémentée (aucune loi publiée vérifiée).
- **Tissu et cheveux XPBD** : solveurs expérimentaux de Blender 5.2.
- **Morphologie** : commandes artistiques, pas de calibration clinique (`docs/statut-scientifique-morphologie.md`).
- **Reconstruction automatique des assets** : non disponible ; seules les empreintes des assets livrés sont vérifiées.
- Voir les notes de la version candidate dans `NOTES_DE_VERSION_1.0.0-rc.1.md` et les limites dans `AUDIT_PREPARATION.md`.

## Vérifications automatiques (optionnel, pour un développeur)

```powershell
python tools/validate_install.py G:/hl_work/install_test
```

(construit le paquet, l'installe dans un dossier isolé, vérifie que l'extension s'enregistre ; ne touche pas à votre Blender. Résultat attendu : `VALIDATE_INSTALL_PASS`.)

Suite complète : `python tools/run_tests.py --out <dossier hors dépôt> --seed-validation validation --timeout 3000` avec la variable `HL_ANIMATION_LIBRARY` pointant vers le dossier d'export des animations. Résultat de référence : 121/122 requis OK (seul `validate_groom_collision29` ignoré).
