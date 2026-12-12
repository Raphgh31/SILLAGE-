# Sillage | Reprise du projet

**Salle grise · V14 du 12 décembre 2026**

Jouer dans `output/index.html`. La salle validée, la V1, la V2, la V3, la V4, la V5, la V6, la V7, la V8, la V9, la V10, la V11, la V12 et la V13 restent jouables dans les sous-dossiers de `versions`.

- Saut vertical depuis le repos, avec Triangle ou L1. Les poses 4 à 10 de la V2 ont été retirées selon la numérotation du lecteur. Les 3 premières puis les poses 11 à 24 sont conservées au pixel près. Les 11 poses en vol occupent les indices 113 à 123 de l’atlas et les 6 poses de réception les indices 124 à 129. La réception reste interruptible pendant ses 160 ms.
- Saut en course à 316 px/s. Les 12 dessins restent identiques. Les poses 3 à 7 du lecteur occupent 198 ms sur 828 ms pour un saut long de référence. Les poses plus ramassées gagnent du temps avant et après l’extension. Les rebonds muraux gardent les 12 poses et le rythme uniforme de la salle validée.
- Les durées de référence dans `work/vertical.py` et `work/publish.py` alimentent le lecteur, la planche et le jeu. En jeu, la vitesse verticale détermine la progression. Appuyer sur P en vol ouvre le lecteur sur l’image affichée.
- Le choix du saut est figé au départ. Depuis le repos, direction et saut simultanés donnent le saut vertical. Pour le saut en course, engager la course avant de sauter.

- Le stick gauche a une zone morte de 15 %. Au-delà, la vitesse augmente progressivement de 246,5 à 316 px/s et la cadence suit la distance parcourue. À vitesse intermédiaire, le saut garde ses 12 dessins et passe moins de temps en extension. À fond, le rythme de la V3 est conservé.
- Dès le contact, le personnage regarde vers le prochain saut. Les poses 130 à 136 amortissent l’appui sur deux pixels. La paume mesure trois pixels de large et les doigts restent contre la paroi. La V13 reprend exactement la variante 28 du comparateur (branche `etudes/capes-murales-v12`, commit `517c106`). Le pan violet de la pose 8 au repos est tourné à 90° sans étirement. La V14 conserve sa silhouette et son mouvement. La fonction soft_lining applique le violet intermédiaire de la variante 35 (branche `etudes/ombres-v13`) avec une ombre légèrement plus fine. Au maintien, 38 pixels sur les lignes 54 à 64 portent cette teinte contre 42 pour la 35. La pointe s’arrête à la ligne 72 au maintien, un pixel au-dessus du bas de la botte. Seules les quatre dernières lignes du pan se décalent progressivement d’un pixel sur 12 temps de 100 ms (137 puis 143 à 153). La prise conserve les 7 poses de 48 ms. La jambe conserve la variante n° 5 de la deuxième planche d’essai, dérivée de la pose de course 30 en miroir. Garder la cuisse beige uniforme, le petit espace au pli du genou et la botte affinée. La cuisse rejoint la hanche sous la cape et le pied est réorienté vers le mur. Les anciens dessins 107 à 112 restent archivés hors de la séquence. Le corps reste stable pendant la prise.
- L’appui au sol dépend des pieds (6 px de chaque côté), la prise murale de la présence du mur entre la paume et le pied. Le personnage reste immobile 1,4 s au maximum. Il peut rebondir ou lâcher plus tôt en poussant vers le vide. La chute utilise les poses compactes et la paroi lâchée ne peut pas être reprise avant un rebond ou un atterrissage. Le saut peut être anticipé de 75 ms ou déclenché dans les 62,5 ms après le bord et les 50 ms après la perte du mur.
- Une pression donne un seul coup de 960 ms, avec cinq poses de retour (138 à 142). Une seconde pression dans les 760 premières ms enchaîne les deux coups. Maintenir le bouton ne répète pas la frappe.

## Prochaine étape · Personnage et animations

- Préserver les 154 dessins de la V14 comme référence. Le repère Git `v14` identifie cette version. La V13 reste jouable dans `versions/v13/index.html`. Conserver les changements de chaque étape dans Git.
- Pour chaque retouche de pose, partir du dessin d’origine le plus proche. Contrôler la silhouette à la taille du jeu, puis en gros plan sans interpolation. Présenter les variantes numérotées sur une seule planche pour faciliter le choix.
- Vérifier les deux orientations, le contact des mains et des pieds, les raccords de la cape et des cheveux, puis la transition vers la pose suivante. Garder la prise murale fixe et la jambe de la V8 et la cape 28 avec son ombre V14 sans autre demande.
- Garder un jeu prêt à lancer après chaque modification. Reconstruire les exports depuis les sources, tester et vérifier les différences avant de valider la version suivante.

## Commencer

1. Ouvrir la branche `main` du [dépôt privé Raphgh31/SILLAGE-](https://github.com/Raphgh31/SILLAGE-). Pour jouer tout de suite, ouvrir `output/index.html` dans Chrome ou Edge. Les graphismes et les planches sont intégrés au fichier.
2. Pour travailler avec la manette, servir le dossier `output` depuis la racine du projet avec `python -m http.server 3000 --directory output`. Ouvrir http://localhost:3000/ et appuyer sur un bouton de la manette, onglet actif. En environnement Cloud, utiliser l’aperçu du port 3000 de la nouvelle session.
3. Lire `work/lire.txt` pour retrouver le découpage des vidéos et les timings. Voir `references/Salle-grise.png` pour contrôler l’apparence au départ. Le bouton Planches ou la touche P ouvre le lecteur image par image.

## Direction et décisions validées

Le joueur cherche une sensation de vitesse immédiate, des appuis lisibles et un mouvement fluide, même pendant les transitions. Conserver la silhouette fine, sportive et élancée, les cheveux roses et le vêtement violet. Le personnage est environ 22 % plus petit à l’écran que dans le premier décor. Le fond actuel reste volontairement gris avec uniquement des murs et des blocs pour observer le mouvement.

- À gauche du départ, passer sous le bloc puis sauter contre le mur. Appuyer à chaque contact pour alterner les rebonds, même avec le stick au neutre. À droite, deux marches, une ligne droite, un passage bas, une deuxième ascension et des plateformes en hauteur. Si la glissade finit sous le passage, continuer à avancer pour sortir.
- Le repos debout a été écarté. La pose de référence correspond à la pose 8 de l’atlas, indices à partir de zéro. Lévitation très basse sur 2,4 s, à environ 6 à 11 pixels du sol dans les coordonnées du jeu. Main droite et avant-bras solidaires. Conserver le léger flottement des mèches, du vêtement et des jambes.
- Course analogique jusqu’à 316 pixels du jeu par seconde, boucle de 12 poses de 40 ms. Ne pas désynchroniser la foulée et le déplacement. Glissade proportionnelle à l’appui, entre 0,48 et 1,2 s, redressement compris. Double attaque de 26 poses en 1,04 s.
- Les 12 poses de saut en course et les 19 poses d’appui mural sont des adaptations créées pour la salle. Le saut varie selon la durée d’appui. La marche reste une piste pour plus tard. Attendre la prochaine demande avant de choisir la suite.
- Le décor au coucher du soleil est conservé dans `work/sunset/index.html` avec ses calques. C’est une ancienne version jouable. La salle grise contient les commandes et les mécaniques les plus récentes.

| Action | DualSense | Clavier |
| --- | --- | --- |
| Courir | Stick gauche ou croix directionnelle | ← → ou Q D |
| Saut et rebond | Triangle ou L1 | Espace ou ↑ |
| Attaque et enchaînement | Carré ou Rond | J ou O |
| Glissade | Croix ou R1 maintenu | K ou Maj |
| Revenir au départ | Options | R |

Le jeu comprend des commandes tactiles. Les essais ont couvert le clavier, le tactile émulé et une manette simulée. La sensation sur DualSense physique reste à confirmer par le joueur.

## Sources graphiques

Les deux MOV fournis par le joueur sont inclus dans `references`. Le premier, `01-original.mov`, contient 594 images à 24 i/s au ralenti ×0,1. Le second, `02-arcs.mov`, fournit le cadrage large qui complète les arcs blancs des attaques. Le jeu utilise des poses de 40 ms pour retrouver la vitesse naturelle. Le lecteur Source conserve le minutage original et permet la lecture ×10. La compression vidéo limite l’exactitude des couleurs retrouvées.

`work/atlas.png` contient 154 cellules utilisées ou conservées, indexées de 0 à 153, sur 7 colonnes de 160 × 112. L’ancrage est (66, 94). `work/data.json` donne les séquences. `output/Planches.zip` regroupe les poses PNG, les planches et la correspondance avec les images du film. `work/baseline` contient les 63 poses de base et les données de reconstruction. Garder les pixels nets et le lissage désactivé.

Les 40 PNG du second cadrage sont dans `output/arcs`. Pour retrouver les 594 PNG HD du premier cadrage et activer les liens HD du serveur, exécuter `python restaurer_hd.py` depuis la racine avec FFmpeg et Pillow installés. Prévoir environ 520 Mo d’espace libre pour `output/hd` et `output/Images.zip`. Ce traitement est facultatif pour jouer ou modifier le jeu.

## Modifier puis tester

Le jeu utilise JavaScript et Canvas 2D. Pour reconstruire, utiliser Python 3 avec les dépendances de `requirements.txt`. Aucune compilation n’est nécessaire pour ouvrir la version fournie.

- `work/room.js` règle la géométrie, les collisions, la physique, les états, les changements de pose et la caméra. Le sol est à y = 0, les valeurs négatives vont vers le haut. Simulation par pas de 1/240 s au maximum.
- `work/paint.js` dessine la salle et le personnage. `work/room.css` règle l’interface. `work/assemble.py` reprend le modèle `work/sunset/game.html` et applique les changements de commandes, d’interface et de galerie. Toute modification directe de `work/game.html` ou de `output/index.html` sera écrasée lors de la reconstruction.
- `work/hover.py` anime le repos. `work/air.py` définit le saut et l’impact mural. `work/follow.py` produit l’appui mural direct et le retour du premier coup. `work/publish.py` produit le maintien de glissade, l’atlas et les exports. `work/plate.py` dessine la planche et `work/build.py` intègre les ressources dans le HTML.
- À la racine, lancer `python -m pip install -r requirements.txt` si nécessaire. Puis `python reconstruire.py` pour les modifications du jeu, ou `python reconstruire.py --animations` pour régénérer aussi les sprites et les planches.
- Pour tous les essais sous Linux, utiliser `python verifier.py` après installation de Playwright et Chromium. Pour lancer les tests individuellement, servir cette copie sur le port 3000, installer Playwright pour Python et disposer de Chromium dans `/usr/bin/chromium`. Depuis `work`, lancer `python roomtest.py` puis `python checksroom.py` et `python checkv4.py`. Pour comparer les trajectoires des neuf scénarios et les 113 poses à la référence, lancer aussi `python checkjump.py ../versions/salle-validee/index.html ../versions/salle-validee/atlas.png`. Vérifier notamment les deux montées, les glissades courtes et longues, les arcs blancs, la stabilité de la main et le retour au départ.

Pour reprendre dans une autre conversation, donner accès au dépôt, sélectionner la branche `main` et compléter le texte de `MESSAGE.txt` avec la prochaine demande. Une copie Git autonome se restaure avec `git clone Sillage.bundle Sillage`.
