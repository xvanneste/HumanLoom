# FEATURE_STATUS — état des fonctionnalités de HumanLoom 1.0.0-rc.1

Candidat à tester (Blender 5.2 uniquement). Cette page remplace l'ancien état de la branche `codex/groom` (périmé : il annonçait le rig absent). Légende : **Validé** = exécuté par un test du banc (`python tools/run_tests.py`) sur un corps natif créé par l'opérateur ; **Partiel** = validé avec une limite écrite ; **Expérimental** = fourni mais NON qualifié, hors périmètre garanti ; **Non testé**. Un test vert ne vaut pas calibration clinique ni jugement visuel : les formes, le groom et le tissu restent à valider à l'œil.

| Domaine | Statut | Preuve ou limite |
|---|---|---|
| Humain natif (schéma 10) : création, annulation, façade, sauvegarde, réouverture | **Validé** | `validate_human_*`, `validate_custom_graph_preserved` (un graphe personnalisé n'est jamais remplacé sans choix), `validate_node_group_edits` |
| Morphologie, âge, corpulence, muscles, 113 entrées du groupe de nœuds | **Validé fonctionnellement** | commandes artistiques, non calibrées cliniquement ; extrêmes de corpulence à doser |
| Poitrine, cage thoracique, définition abdominale (lot T1) | **Partiel** | plage qualifiée : au plus deux réglages de poitrine au-delà de ±0,6 (au-delà : avertissement, faces pouvant se retourner) ; abdominaux discrets sur la cage féminine par défaut (cage de ~26 mm) |
| Silhouettes, hauteur directe, préréglages de personnage | **Partiel** | les préréglages n'incluent pas encore les commandes ajoutées au lot T1 |
| Squelette HumanLoom, poids, mâchoire, yeux, dents et langue | **Validé** | mise à jour automatique sans perte du travail animé de la langue (`validate_tongue_animation_update`, tout ou rien) ; correctifs de flexion coupés par défaut ; épaule levée au-delà de 135° : limite documentée |
| Duplication d'un personnage | **Validé** | bouton « Dupliquer le personnage » (squelette indépendant, `validate_duplicate_independent`) ; Maj+D du corps seul partage le squelette de l'original : le panneau avertit |
| Retargeting, bibliothèque d'animations, visage (poses, visèmes, ARKit) | **Partiel** | validé sur fixtures ; les tests sur la bibliothèque privée de l'utilisateur sont IGNORÉS sans elle ; fidélité artistique sur rigs quelconques non établie ; cache de conversion atomique |
| Vêtements, accessoires | **Validé** sur les pièces testées | tests de pose, couleur, import, transactions |
| Foule | **Partiel** | mesures d'UNE machine ; génération synchrone ; purge incomplète consignée et retentée (`validate_crowd_purge`) |
| Tissu des robes (simulation) | **Expérimental** | pénétration mesurée sous le seuil sur neuf couples, mais simulation non qualifiée à l'œil |
| Groom : 11 zones, présets, curseurs, réouverture | **Validé** | présets multizones tout ou rien, sculpture jamais écrasée sans reconstruction explicite (copie récupérable), minuteur conforme (`validate_groom_transactions`) |
| Groom : physique XPBD | **Expérimental, NON qualifié** | le test de collision `validate_groom_collision29` échoue (étirement 7,3 % pour 5 % exigés, pénétration 1,9 mm) ; hors du périmètre garanti de la bêta ; choix caché sauf case « Fonctions expérimentales » des préférences ; le banc le rapporte à part, jamais OK |
| Installation, identité du candidat | **Validé** | `validate_install` ; version unique par candidat, zip + SHA-256 publiés ensemble (`tools/publish_build.py`) ; deuxième machine non testée |
| Undo/Redo interactif (création, squelette, vêtement, duplication) | **Validé** en vraie fenêtre | `validate_undo_gui` : un Ctrl+Z revient exactement à l'état d'avant, Ctrl+Maj+Z le rétablit ; les autres opérations ne sont pas exercées |
| Autres systèmes que Windows, reconstruction des assets depuis des entrées vierges | **Non testé** | voir `docs/construction-des-assets.md` |

Voir les notes de la version candidate et l’historique des limites mesurées dans `NOTES_DE_VERSION_1.0.0-rc.1.md`, `NOTES_DE_VERSION_1.0.0-beta.md` et `AUDIT_PREPARATION.md`.
