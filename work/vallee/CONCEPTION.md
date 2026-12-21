# Vallée des Dormeurs · prototype `?vallee` (V4)

Première sous-zone jouable de Sillage, d'après les trois images de Raph (`references/vallee/` :
Arche, Lagon, Pont), avec trois cadrages comparables à tout moment (A 640 × 360, B 720 × 405,
C 960 × 540). Point d'entrée : `index.html?vallee` (options : `&vue=A|B|C`, `&capture`, `&entier`,
`&volumes`). La V1 (colonnade) et la V2 (mains posées sur l'ancien parcours) restent dans l'historique Git.

## Ce que la V4 change (retours de Raph du 21 décembre)

- **Deux sols.** Les falaises tordues recopiées des images (et la main-pont entière) passent au
  **premier plan** (plan `avant`, peint après l'héroïne, sans collision). On marche sur des **corniches
  plates** placées juste au-dessus d'elles, derrière (`lieu.CORNICHES`) : leur dessus est calculé à 4 px
  au-dessus du plus haut relief peint devant, donc les pieds restent toujours visibles (contrôlé).
- **Corniches** : la falaise la plus plate du Pont, chaque colonne recalée au même niveau, tuilée (une
  tuile sur deux en miroir) entre ses deux faces. Sur la main : trois **congères** plates posées derrière
  l'arête de neige de l'avant-bras, en marches à sauter (22 à 64 px).
- **Eau** : une seule eau, celle du lac, descend jusqu'au bas de l'écran (plus d'aplat dans le plan de
  jeu). Banquise pâle sur l'horizon, rides claires tassées par la perspective, plaques dérivantes au bord
  clair et liseré bleu ciel, reflet sombre et brisé de la main (relevé sur le Lagon), lac gelé de l'Arche
  qui s'ouvre en fuyant vers l'horizon, avec glace mince, liseré et ombre au bord.

| Corniche | x | Dessus |
| --- | --- | --- |
| Falaise du départ | −20 à 168 | −212 |
| Fond du vallon | 168 à 412 | −142 |
| Marche aux stalactites, corniche du Lagon | 412 à 736 | −166 |
| (eau et trois plaques de glace) | 736 à 1346 | −128 |
| Falaise à l'arbre tordu | 1346 à 1566 | −216 |
| (gouffre) | 1566 à 1608 | — |
| Au pied des doigts | 1608 à 1698 | −220 |
| Congères sur la main | 1698 à 2120 | −274, −296, −332 (sortie à 2040) |

## Ce que la V3 change (retour de Raph : « le parcours doit changer lui aussi »)

- **Le sol est celui des images.** Chaque falaise, rive, plaque de glace et la main-pont est découpée au
  pixel près dans son image (`extraire.py`, fonction `piece`) et posée à sa place, agrandie ×2 au plus
  proche. Les trois tableaux se suivent : l'Arche, puis le Lagon, puis le Pont. Les fûts de la V2 sont
  retirés du parcours : ils n'existent pas dans les références.
- **Collision = dessin.** Le dessus de chaque pièce est la collision, colonne de 2 px par colonne. Les
  herbes, stalactites et tiges (couleur chaude, ou trait de moins de 3 pixels) ne comptent pas comme sol
  (`lieu.masque_sol`). Seuls les creux d'une ou deux colonnes et les jours sous la neige sont bouchés
  (`lieu.adoucir`) ; les vraies marches de l'image restent et se sautent.
- **L'héroïne retirée des images.** Là où elle était assise (Lagon) ou debout (Arche, Pont), la neige est
  recomposée à partir des colonnes voisines.
- **Le monde commence et finit avec les images** : la caméra ne montre rien à gauche du bord gauche de
  l'Arche, ni à droite du bord droit du Pont (`lieu.CAMERA`). À gauche, la paroi lavande aux trois pins
  est recopiée de l'Arche (`FONDS`) ; à droite, on sort par le haut de l'avant-bras (fondu, retour au départ).
- **Plafond moteur** : dans la vallée, seul un vrai dessous de rocher arrête un saut (`overhead` ne voit
  plus la neige qui monte à côté des pieds) ; on peut sauter au pied d'une marche.
- **Lac** : plus proche (parallaxe 0,8) pour que la main du Lagon ait quitté le cadre au Pont ; lac gelé
  sous l'Arche, eau libre dès le Lagon ; reflets des plaques adoucis.
- **Gardé de la V2** : grain des références (1 pixel dessiné = 2 pixels de l'héroïne), montagnes,
  caméra sur rail (hauteur selon x seulement), pas sur la neige (8 px), ciel du matin (fondu entre la
  caméra à 1150 et 1650).

## Trajet (pixels de l'héroïne, y vers le bas)

| x | Tableau | Dessus | Rôle |
| --- | --- | --- | --- |
| −20 | Bord gauche de l'Arche | — | Mur invisible au bord de l'image, paroi aux pins derrière |
| −20 à 166 | Arche · falaise du départ | −202 | Départ (110, −202) |
| 166 à 416 | Pente puis fond du vallon | −130 à −110 | On saute du rebord, on traverse le vallon |
| 416 à 490 | Marche aux stalactites (20 px) | −148 à −156 | À sauter |
| 490 à 736 | Lagon · la rive, corniche puis replat | −156 à −94 | Corniche à −150, saut vers le replat |
| 736 à 1340 | Lagon · eau et trois plaques de glace | −128 | Sauts ; chute = reprise sur le dernier appui |
| 1340 à 1566 | Pont · falaise à l'arbre tordu | −210 à −176 | Bosse de neige à sauter |
| 1566 à 1608 | Gouffre | — | Saut |
| 1608 à 2080 | Pont · les doigts puis le dos de la main | −240 à −328 | On monte l'avant-bras en marchant |
| 2040 | Haut de l'avant-bras | −324 | Sortie (fondu, retour au départ) |

## Fichiers

- `work/vallee/grille.py`, `extraire.py` : références sur grille, éléments découpés.
- `work/vallee/lieu.py` : géométrie, vides, rail de la caméra, plans (source unique).
- `work/vallee/peindre.py` : peinture des plans (`python vallee/peindre.py [plan…]`).
- `work/vallee/paquet.py` : rassemble le tout pour `build.py`.
- `work/vallee.js` : cadrages, rail, pas sur la neige, reprise, rendu, oiseaux, commandes de comparaison.
- `work/paint.js` : `drawHeroine`, `renderHud`, `renderHints` extraits de `render` (salle grise inchangée).
- `work/checkvallee.py` (dans `verifier.py`), `work/vallee/captures.py` (séries A, B, C et comparaisons).

Reconstruire : depuis `work`, `python vallee/grille.py && python vallee/extraire.py && python vallee/peindre.py`, puis `python reconstruire.py` à la racine. Retirer le prototype : supprimer
`vallee.js`, `vallee/`, `checkvallee.py`, la ligne `/*@vallee.js@*/` et son remplacement dans
`assemble.py`, le bloc « vallée » de `build.py` et la ligne de `verifier.py`.
