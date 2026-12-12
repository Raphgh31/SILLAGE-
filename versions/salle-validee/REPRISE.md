# Sillage | Reprise du projet

**Version validée du 12 décembre 2026** · Salle grise, main stabilisée, saut et appui mural.

## Commencer

1. Décompresser le dossier complet. Pour jouer tout de suite, ouvrir `output/index.html` dans Chrome ou Edge. Les graphismes et les planches sont intégrés au fichier.
2. Pour travailler avec la manette, servir le dossier `output` depuis la racine du projet avec `python -m http.server 3000 --directory output`. Ouvrir http://localhost:3000/ et appuyer sur un bouton de la manette, onglet actif. En environnement Cloud, utiliser l’aperçu du port 3000 de la nouvelle session.
3. Lire `work/lire.txt` pour retrouver le découpage des vidéos et les timings. Voir `references/Salle-grise.png` pour contrôler l’apparence au départ. Le bouton Planches ou la touche P ouvre le lecteur image par image.

## Direction et décisions validées

Le joueur cherche une sensation de vitesse immédiate, des appuis lisibles et un mouvement fluide, même pendant les transitions. Conserver la silhouette fine, sportive et élancée, les cheveux roses et le vêtement violet. Le personnage est environ 22 % plus petit à l’écran que dans le premier décor. Le fond actuel reste volontairement gris avec uniquement des murs et des blocs pour observer le mouvement.

- À gauche du départ, passer sous le bloc puis sauter contre le mur. Appuyer à chaque contact pour alterner les rebonds, même avec le stick au neutre. À droite, deux marches, une ligne droite, un passage bas, une deuxième ascension et des plateformes en hauteur. Si la glissade finit sous le passage, continuer à avancer pour sortir.
- Le repos debout a été écarté. La pose de référence correspond à la pose 8 de l’atlas, indices à partir de zéro. Lévitation très basse sur 2,4 s, à environ 6 à 11 pixels du sol dans les coordonnées du jeu. Main droite et avant-bras solidaires. Conserver le léger flottement des mèches, du vêtement et des jambes.
- Course à 316 pixels du jeu par seconde, boucle de 12 poses de 40 ms. Ne pas désynchroniser la foulée et le déplacement. Glissade proportionnelle à l’appui, entre 0,48 et 1,6 s, redressement compris. Attaque de 26 poses en 1,04 s.
- Les 12 poses de saut et les 6 poses d’appui mural sont des adaptations créées pour la salle. Le saut varie selon la durée d’appui. La marche reste une piste pour plus tard. Attendre la prochaine demande avant de choisir la suite.
- Le décor au coucher du soleil est conservé dans `work/sunset/index.html` avec ses calques. C’est une ancienne version jouable. La salle grise contient les commandes et les mécaniques les plus récentes.

| Action | DualSense | Clavier |
| --- | --- | --- |
| Courir | Stick gauche ou croix directionnelle | ← → ou Q D |
| Saut et rebond | Triangle ou L1 | Espace ou ↑ |
| Enchaînement | Carré ou Rond | J ou O |
| Glissade | Croix ou R1 maintenu | K ou Maj |
| Revenir au départ | Options | R |

Le jeu comprend des commandes tactiles. Les essais ont couvert le clavier, le tactile émulé et une manette simulée. La sensation sur DualSense physique reste à confirmer par le joueur.

## Sources graphiques

Les deux MOV fournis par le joueur sont inclus dans `references`. Le premier, `01-original.mov`, contient 594 images à 24 i/s au ralenti ×0,1. Le second, `02-arcs.mov`, fournit le cadrage large qui complète les arcs blancs des attaques. Le jeu utilise des poses de 40 ms pour retrouver la vitesse naturelle. Le lecteur Source conserve le minutage original et permet la lecture ×10. La compression vidéo limite l’exactitude des couleurs retrouvées.

`work/atlas.png` contient 113 cellules utilisées ou conservées, indexées de 0 à 112, sur 7 colonnes de 160 × 112. L’ancrage est (66, 94). `work/data.json` donne les séquences. `output/Planches.zip` regroupe les poses PNG, les planches et la correspondance avec les images du film. `work/baseline` contient les 63 poses de base et les données de reconstruction. Garder les pixels nets et le lissage désactivé.

Les 40 PNG du second cadrage sont dans `output/arcs`. Pour retrouver les 594 PNG HD du premier cadrage et activer les liens HD du serveur, exécuter `python restaurer_hd.py` depuis la racine avec FFmpeg et Pillow installés. Prévoir environ 520 Mo d’espace libre pour `output/hd` et `output/Images.zip`. Ce traitement est facultatif pour jouer ou modifier le jeu.

## Modifier puis tester

Le jeu utilise JavaScript et Canvas 2D. Pour reconstruire, utiliser Python 3 avec les dépendances de `requirements.txt`. Aucune compilation n’est nécessaire pour ouvrir la version fournie.

- `work/room.js` règle la géométrie, les collisions, la physique, les états, les changements de pose et la caméra. Le sol est à y = 0, les valeurs négatives vont vers le haut. Simulation par pas de 1/240 s au maximum.
- `work/paint.js` dessine la salle et le personnage. `work/room.css` règle l’interface. `work/assemble.py` reprend le modèle `work/sunset/game.html` et applique les changements de commandes, d’interface et de galerie. Toute modification directe de `work/game.html` ou de `output/index.html` sera écrasée lors de la reconstruction.
- `work/hover.py` anime le repos. `work/air.py` définit le saut et l’appui mural. `work/publish.py` produit le maintien de glissade, l’atlas et les exports. `work/plate.py` dessine la planche et `work/build.py` intègre les ressources dans le HTML.
- À la racine, lancer `python -m pip install -r requirements.txt` si nécessaire. Puis `python reconstruire.py` pour les modifications du jeu, ou `python reconstruire.py --animations` pour régénérer aussi les sprites et les planches.
- Pour les essais automatisés sous Linux, servir cette copie sur le port 3000, installer Playwright pour Python et disposer de Chromium dans `/usr/bin/chromium`. Depuis `work`, lancer `python roomtest.py` puis `python checksroom.py`. Vérifier notamment les deux montées, les glissades courtes et longues, les arcs blancs, la stabilité de la main et le retour au départ.

Pour reprendre dans une autre conversation, joindre l’archive et compléter le texte de `MESSAGE.txt` avec la prochaine demande.
