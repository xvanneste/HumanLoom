# HumanLoom 1.0.0-beta - notes de version (28 nov. 2026)

Version à TESTER, pas une version finale : plusieurs fonctions sont documentées comme partielles ou non validées à l'œil (voir « Limites connues » et `AUDIT_PREPARATION.md`). Blender 5.2 exclusivement ; identifiant d'extension `human_modeling` conservé (mises à jour des installations et scènes existantes).

## Nouveautés depuis 0.16.0
- **Visage** : mise à jour AUTOMATIQUE des os, des dents, de la gencive, de la langue et des yeux après un changement de morphologie (sexe, âge, contrôles) ; couverture ARKit mesurée à 0,9615 (lèvres roulées, côtés, glissement de la bouche, regard par œil) ; bouche ovale aux petites ouvertures (poids de mâchoire, **squelette version 3**) ; choix explicite de dentition (automatique, adulte, lactéale, mixte) ; commandes faciales enregistrées dans les préréglages de personnage (champ facultatif `facial_commands`) et dans les rapports de mesure.
- **Vêtements** : dégagement de flexion propre à chaque pièce (clés « HLG », coude de la veste et genou du jean corrigés par mesure) ; correctifs de flexion du corps reportés par projection sur les robes et les pièces importées en mode « pose » ; classification d'intérieur robuste (parité de rayons) et rapport d'ajustement enrichi ; validation des couleurs et décalages.
- **Foule** : pré-vol de mémoire avant génération, régénération d'un personnage avec voisins figés, collection de foule marquée (renommage sans orphelin), cuisson du tissu des personnages proches (`crowd.bake_near`, explicite), mesures réelles à 100 personnages (`docs/foule.md`).
- **Retargeting** : validation des entrées dégénérées (squelettes, quaternions nuls, options), refus des référentiels incohérents (échelle, symétrie, axe vertical), message « armature source requise », option **angle de port du coude** (inactive).
- **Robustesse du corps** : création transactionnelle (un échec ne laisse rien), diagnostic et réparation du modificateur « HL Human » renommé, contrôle des yeux après installation du rig, groupe de nœuds partagé entre les corps d'un fichier, conversion de l'animation de la façade `humanloom.*` en chemins natifs (lisible sans l'extension).
- **Groom** : avertissements de domaine (XPBD expérimental, sous-pas > 19, longueur hors profil vérifié) et de moteur de rendu (Cycles requis).
- **Outillage et audit** : `tools/build_pipeline.py` (empreintes des assets), `tools/check_docs_consistency.py`, manifeste de rendu signé, solveur de correctifs avec rapport de convergence, `AUDIT_PREPARATION.md` (dossier d'audit externe).

## Ajouts de fin de bêta (29 nov. 2026)
- **Foule** : le bouton « Masquer hors caméra » masque désormais STATIQUEMENT image par image (gestionnaire d'image) : −42 % de temps d'évaluation à 40 personnages, −29 % à 100 (les anciennes clés animées n'apportaient aucun gain) ; génération annulable (API `cancel`/`progress`, et en maintenant Échap sous Windows pendant « Générer la foule » : la lecture réelle de la touche n'a pas été testée par un humain) ; cuisson du tissu des proches avec 19 sous-pas / 30 itérations (corrige la jupe qui s'effondrait sur un personnage en marche ; planche relue, non validée par l'utilisateur).
- **Groom** : bouton « Lire le résidu du solveur » (sortie native `Residual Error` copiée dans un attribut) ; grille de mesures dans `docs/groom.md`.
- **Retargeting** : aperçu terminé proprement avant un changement de fichier ou une désactivation ; bancs ORACLE (action écrite puis évaluée par Blender = cinématique du noyau ; BVH/glTF/FBX réimportés avec et sans transformation d'objet : 0,000 mm).
- **Vêtements** : validation de schéma des paramètres de pièces lus dans la scène.
- **Annuler/Rétablir** : sondé par script avec une fenêtre (`tools/probe_undo.py`) : annuler et rétablir restaurent l'état pour création, squelette, vêtement, couleur, accessoire, dentition, pilosité, foule ; non testé par un clic réel.
- **Construction des assets** : `docs/construction-des-assets.md` explique pourquoi l'ordre des étapes n'est pas retrouvable et ce qu'il faudrait.

## Migration depuis 0.16.0 (et antérieur)
- **Squelette** : version 1 ou 2 → **version 3** : le panneau Squelette signale *À configurer* ou *Obsolète* ; utilisez **Mettre à jour le squelette** (poids sauvegardés d'abord ; `skeleton.restore_weights_backup` pour revenir en arrière).
- **Anciens groupes de nœuds « HL Human »** : mis à niveau à l'ouverture (`human.upgrade_node_group`, test sur ancienne scène).
- **Retargetings déjà faits** : non rejoués.
- **Animation par la façade** : bouton « Rendre l'animation indépendante de l'extension » (conversion en chemins natifs).
- **Préréglages de personnage** : le format reste en version 1 ; le bloc `facial_commands` est facultatif (absent = visage inchangé).
- **Foule** : une foule existante n'est pas modifiée ; les nouvelles options sont explicites.
- Retour arrière général : revenir à l'archive 0.16.0 ; les fichiers enregistrés avec le squelette version 3 ne sont pas lisibles comme version 2 sans « Mettre à jour le squelette » sous l'ancienne version (non testé).

## Limites connues (liste détaillée : `AUDIT_PREPARATION.md` §5 et §6)
- **Épaule levée vers l'avant au-delà de 135°** : la « tente » du flanc persiste ; neuf approches mesurées et rejetées (densification de l'aisselle, os d'aisselle, poids, mélange, déformation non linéaire) ; seule piste restante non testée : retopologie complète du buste.
- **Veste/coude** : correction par clés HLG, passe « Dégagement » encore opt-in ; au-delà de 136° de flexion jusqu'à 5,8 mm de pénétration ; validation visuelle par l'utilisateur demandée avant d'automatiser le calcul à l'ajout d'une pièce.
- **Foule** : 100 personnages ≈ 3 images/s avec masquage statique et niveaux de détail (299 ms par image), 8 à 13 Go ; tissu cuit sur personnage en marche : défaut corrigé par les réglages mais NON validé par l'utilisateur ; opérateur modal Échap non testé par un humain.
- **Tissu et groom** : solveurs XPBD natifs expérimentaux de Blender 5.2, non généralement validés.
- **Morphologie** : commandes artistiques, aucune calibration clinique (`docs/statut-scientifique-morphologie.md`).
- Non fait : rétroversion du bassin (aucune loi publiée vérifiée), reconstruction automatique des assets (seules les empreintes sont vérifiées) ; interface testée seulement par script (clics, Annuler, Échap modal jamais testés).
