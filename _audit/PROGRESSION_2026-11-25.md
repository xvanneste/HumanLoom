# Audit indépendant HumanLoom — journal de progression

Référence initiale : f621bcf, arbre de travail inclus. Le précédent `_audit/PROGRESSION.md` est préservé. Sources non modifiées. Snapshot des seuls `extension/`, `tools/`, `docs/` dans un espace autorisé ; vérifications exécutées sur ce snapshot et sorties temporaires dédiées.

Plan : 1 inventaire/hachages/AST/Git ; 2 revue intégrale du runtime répartie en trois domaines spécialisés et intégration ; 3 revue des constructeurs, tests, ressources et documentation ; 4 sondes contradictoires Blender 5.2 et tests existants isolés ; 5 vérification bibliographique primaire ; 6 passe transversale et dédoublonnage ; 7 registre, notes, feuille de route et contrôle des 14 livrables.

Inventaire : 3 876 fichiers hors `.git`, 580 suivis, 385 Python analysés syntaxiquement hors artefacts validation/générés Unreal, 44 433 lignes. Aucune erreur de syntaxe détectée ; cela ne démontre pas l'exécution ni la justesse. 14,88 Go locaux, majoritairement preuves/artefacts historiques. Copie de travail runtime/outils/docs faite sans installer de dépendances. Git utilisé avec `-c safe.directory` ponctuel, aucune configuration globale modifiée.

Validation : Blender 5.2.0 LTS fbe6228777e7 disponible. Suite lancée dans processus distincts factory-startup offline, 2 threads chacun. Les durées de suite en parallèle ne sont pas des benchmarks. Tests historiques sans entrée nécessaire distingués des régressions du produit. Pas de session Blender utilisateur utilisée.

Terminé : analyses spécialisées morphologie/science, groom/vêtements, animation/foule ; revue contradictoire d’intégration, documentation, industrialisation et lanceur de tests. Les rapports et registres sont consolidés dans les 14 livrables numérotés.

Résultat : 68 constats (24 P1, 39 P2, 5 P4), aucun P0 démontré. 44 modules runtime / 12 411 lignes. 77 scripts de recette découverts : après 24 reprises avec fixtures et 6 relectures séquentielles correctement préparées, 67 PASS processus, 1 échec de critère tissu (16,6 mm > 15 mm), 1 timeout groom collision (240 s), 4 ignorés faute de bibliothèque externe, 3 historiques exclus et 1 installation non exécutée. Les premiers échecs d’entrées/sorties du banc sont conservés et ne sont pas des bugs produit.

Sondes indépendantes : intégration, science/renommage/protocole, animation, groom/budget, dépendances tissu, ressources, portabilité animée et panne de création. Résultats JSON et logs joints. Banc CPU final sans tâche d’audit concurrente : médianes 11,51 ms cage, 49,74 ms Subsurf1, 104,52 ms Subsurf2 ; ce ne sont pas des FPS de viewport. Les deux premières tentatives du script de banc avaient des erreurs d’appel propres au harnais, corrigées avant mesure finale ; elles ne sont pas des défauts HumanLoom.

Contrôle d’intégrité : 694 empreintes initiales revérifiées sans changement ni fichier manquant; HEAD reste f621bcfd3bb72fc8a336d52aacb1c832cb1f1301. Seuls rapports/preuves ajoutés dans `_audit`. Le journal préexistant PROGRESSION.md est conservé. Aucune dépendance installée ni environnement utilisateur modifié.

Limites : revue visuelle des milliers de ressources non exhaustive, pas de session UI/Undo actuelle, pas de certification clinique/populationnelle, pas d’audit natif des importeurs ni portabilité toutes plateformes. Le document13 et le CSV de couverture détaillent les méthodes et exclusions fichier par fichier. Note conditionnelle 50,0/100 sur 86 % des poids; validité scientifique globale et UX interactive indiquées NV.
