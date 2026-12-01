# HumanLoom 1.0.0-rc.1

Version candidate de HumanLoom pour Blender 5.2.

## Correctifs depuis la bêta.2

- Le squelette et les animations utilisent le nom réel du modificateur HumanLoom. Le panneau affiche un diagnostic si le modificateur est absent. La conversion préserve les actions partagées entre personnages.
- La galerie d’animations trouve son dossier de cache par défaut après une installation. Un retargeting en échec préserve l’action active.
- La mise à jour des vêtements conserve les clés de dégagement et leurs pilotes. Les vêtements importés en mode pose s’adaptent à une nouvelle morphologie par réimportation. Leur retrait se fait pièce par pièce.
- L’import glTF limite l’accès aux ressources locales au dossier source. Le bouton **Mesurer au repos** lance le calcul des mesures.
- Le groom restaure le personnage après l’échec d’une modification.

## Installation

Dans Blender 5.2, ouvre **Édition → Préférences → Extensions**, puis choisis **Installer depuis le disque** et sélectionne `human_modeling-1.0.0-rc.1.zip`. Le fichier `.sha256` accompagne le ZIP.

## Validation

Les tests ciblés couvrent l’installation, la cuisson après renommage, le retargeting, l’import, le squelette et le dégagement des vêtements en foule. La recette manuelle et la suite complète, avec la bibliothèque d’animations de référence, restent à rejouer avant la qualification de la 1.0 stable. La physique XPBD des cheveux reste expérimentale.
