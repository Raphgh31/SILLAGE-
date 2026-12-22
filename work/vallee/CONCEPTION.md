# Vallée des Dormeurs · prototype `?vallee` (V15)

## V15 · Le dernier signal

Les relais du menu prennent les tons de la nuit. Le givre souligne les consoles et les iris reprennent le losange de la couronne. Seul celui de gauche émet encore un signal pâle, toutes les neuf secondes environ. Son mouvement dépend de la même horloge que la brume. La clef et les bornes du chemin gardent leur éclat ambré.

## V14 · Les relais de la Ligne muette

Dans le menu du Lagon, les trois isolateurs de chaque tour alimentent un collecteur. Les conduites rejoignent un iris et une bobine extérieure, puis disparaissent dans les puits sous la passerelle. À droite, le capot pend et un seul voyant reste allumé. Le décor mécanique est peint une fois à l’ouverture. Le test d’accueil vérifie aussi la dérive de la brume au pied des galeries.

## V13 · Les galeries du Lagon

Le sol descend de 28 pixels sur les 540 du menu. Les galeries en retrait, les corniches et les contreforts prolongent les deux tours jusqu’à la neige. Six nappes de brume dérivent au pied des galeries à partir de trois textures mises en cache. Le réglage des animations les immobilise.

## V12 · Le chemin dans la neige

La ligne des anciennes piles se prolonge par deux rangées de bornes de plus en plus petites. Les empreintes obliquent vers la passe, sous la clef suspendue dans la couronne. Le traitement bleuté et les touches de cuivre rapprochent les tours de la palette de la traversée. Une seconde couche de cristaux se lève au ras de la neige. L’option d’animation fige aussi les feux et la poudreuse.

## V11 · Trois entrées dans la vallée

Le lettrage de Sillage reprend la clef cuivrée au sommet du A. L’Arche ouvre le jeu sur le couchant. Le Dormeur inverse la composition et déplace le foyer lumineux vers la tempe. Le Lagon cadre le titre de face entre deux tours et réfléchit la scène dans l’eau. Les trois versions partagent les mêmes commandes et changent la composition sur écran vertical. L’héroïne utilise ses poses de repos. Les cloches de la ligne ponctuent la navigation.

La pause conserve la traversée en mémoire. Revenir au titre demande confirmation. Le bouton Quitter est réservé à Electron. Les contrôles de développement restent accessibles dans le jeu.

## V10 · Du navigateur au bureau

Electron charge le même index avec le paramètre vallee. Le pivot bas repose sur une pile maçonnée. La surface de contact du Lagon passe à −114 et la ligne lointaine à −172. Les trois couronnements gardent leurs hauteurs de saut.

## V9 · La ligne muette

Voir [le carnet de direction artistique](DIRECTION.md). Le niveau utilise une ancienne ligne
de transport. Les deux mains sont retirées du rendu et de la construction du terrain.
Le pont à tôles superposées et la cabine suivent les mêmes hauteurs que les anciens appuis.
La silhouette du Dormeur, l'Arche et les piles de pierre sont conservées.

Les signaux laissent une trace lumineuse et sonore du trajet. Le temps simulé commande tous
les événements visuels, y compris l'envol des oiseaux et la réponse tardive de la tempe.
Les dégradés sont calculés une fois, puis recopiés sur la grille. Les cloches sont synthétisées
sur la sortie du jeu. Les trois fréquences des piles se répètent à l'octave basse sur le pont
et la cabine. Une huitième couche de végétation et de suspentes encadre la traversée.

## V8 · Les statues et la chaussée du Lagon

Les deux mains sont dessinées individuellement dans `statues.py`. Pour le Pont, le pouce se
détache du poignet et les doigts se chevauchent sur la rive. Au col, la paume est tournée vers
le ciel. La neige occupe son creux et le petit doigt se replie devant, en laissant visible
l’espace qui sépare la main de la falaise. Les deux manchettes reprennent l’émail des bornes.

La voûte est un demi-anneau plein. Les joints des vingt et un voussoirs suivent ses rayons.
La clef centrale est encastrée entre les deux parties de l'arc. Le contrôle parcourt sa section
de 180 à 360 degrés pour repérer toute interruption.

Les piles de la chaussée remplacent les plaques de glace. Leurs largeurs sont de 110, 116 et
94 pixels. Elles dépassent la ligne d'eau de 36, 58 et 40 pixels. Les collisions, le liseré de
neige et la pierre de couronnement utilisent les trois mêmes intervalles de `lieu.PILES`.
Le reflet des piles est peint sous la ligne d'eau. Le rendu de l'ombre de contact intervient
après le premier plan pour rester visible.

La gare du vide, l'astrolabe et l'orgue des vents sont des études indépendantes. Elles ne sont
pas embarquées dans le jeu.

## V7 · La traversée des mains

Ouvrir `index.html?vallee`. Les touches 1, 2 et 3 affichent 896 × 504, 960 × 540 ou 1088 × 612
pixels du monde. Le cadrage B est celui de départ. Le canvas a la même grille que les sprites et les
sept plans. Le navigateur agrandit la scène par un facteur entier en pixels physiques, centré avec
des bandes si nécessaire. Sur un écran trop petit pour du 1:1, la scène est réduite pour rester entière.
La touche E permet de comparer avec le remplissage de la fenêtre.

La caméra ne dépend plus de la vitesse ou de la direction. Le centre suit x sauf aux deux limites
du niveau. Une seule hauteur permet de voir le lagon et le sommet du saut au col. Les cadrages ont
été élargis pour couvrir cette amplitude sans correction verticale.

Les points de `lieu.PROFILS` définissent le dos de la main et la paume. Une interpolation cubique
produit les altitudes communes à la peinture et aux collisions. La neige moulée rejoint la roche
à −220 et −334. Les vrais vides entre les rochers restent à sauter. `checkvallee.py` vérifie les
deux sens de marche sans quitter le sol sur chacune des mains.

Le dash (I) conserve ses phases d'accélération et de freinage. Depuis le repos et à direction neutre,
il parcourt 287,6 pixels au sol et environ 210 en l'air. Sous Fury, ces portées passent à 327,6 et 246,1.
Les changements sont activés exclusivement dans `valleeInit`.

## V6 · Les carillons du col

La référence de cette passe est le GIF de blizzard fourni par Raph. Les quatre lieux partagent
le même ciel froid. Les couronnes blanches se retrouvent dans la brèche de l'Arche, derrière
le carillon noyé, autour du Dormeur et au-dessus de la sortie. Les fanions donnent le sens du vent.

La géométrie et les hauteurs de la V5 restent fixes. Le peintre travaille à un pixel par pixel
de l'héroïne. Les versants lointains se séparent par la densité de brume et le défilement.
La pente locale règle la lumière et le givre des dalles. Sur les mains, le rayon varie le long
de chaque doigt et les articulations passent les unes devant les autres.

Le Lagon reflète le décor déjà composé avant de dessiner le sol et l'héroïne. Sa surface est
plus éloignée que les plaques, dont la ligne physique reste à y = −120. Les animations dépendent
du temps de simulation pour conserver les commandes de gel, de ralenti et de pas à pas.

Pour régénérer les sept plans, lancer `python work/vallee/peindre.py`, puis `python reconstruire.py`
et `python verifier.py` à la racine. Le reste de ce document retrace les versions antérieures.

## Ce que la V5 change (retours de Raph du 21 décembre, après la vidéo)

- **Un seul grain : celui de l'héroïne.** Tout le décor est peint au pixel de l'héroïne. Les recopies des
  images passent par Scale2x (les escaliers des diagonales s'adoucissent, couleurs et aplats inchangés)
  puis par un affinage des traits de deux pixels nés de l'agrandissement (`vallee/fin.py`). Les plans
  peints par code calculent leurs formes au demi-pixel de grille (`Plan` de `peindre.py`) : trames,
  rides, étoiles et liserés sont au pixel fin.
- **Eau plus basse** : l'horizon (lac, montagnes, ciel) descend de 18 pixels de grille (`DESCENTE`) ;
  il tombe vers 60 à 70 % de la hauteur, comme dans les images.
- **Caméra posée** : fenêtre centrale de 6 % de la largeur où l'héroïne bouge sans entraîner le cadre ;
  regard vers l'avant seulement après 0,45 s de course dans un sens, qui vient et part lentement ; rien ne
  bouge au saut, au demi-tour ni à l'attaque (contrôlé) ; hauteur par paliers (un par grand tableau),
  rejoints en douceur. Le moteur ne touche plus la hauteur de la caméra pendant son pas.
- **Parallaxe propre** : le lac défile par rangées comme un sol en perspective (0,10 à l'horizon, comme
  la chaîne, jusqu'à 1,0 au bas de l'écran, en racine de la profondeur) ; la main du Lagon et son reflet
  forment un plan rigide qui glisse à la vitesse de l'eau où elle baigne (`mainlac`).
- **Neige sur la main-pont** : le dos de la main est couvert de terrasses de neige plates, chacune assez
  courte pour que la neige reste mince ; dessinées au premier plan, elles épousent la main, ont des bouts
  arrondis, une lèvre au-dessus de chaque marche, un contact ombré et des grumeaux sur la peau.
- **Le col du blizzard** (x 2080 à 3740), seconde sous-zone d'après la référence en blizzard : corniches
  de roche sombre striée de neige (coups de pinceau courbes), rochers tordus au premier plan dont le pied
  se noie dans la congère, aiguilles dans le brouillard, une main géante et une tête de géant couchée au
  loin, un poing de pierre, neige qui tombe (trois profondeurs), ciel de brouillard en fondu. On y saute
  de gouffre en gouffre ; une main de pierre tendue vers le ciel porte une corniche de neige dans sa paume.
- **Mains générées** (`vallee/mains.py`) : capsules (phalanges, pouce, avant-bras) et paume, peau presque
  plate marbrée, bande d'ombre du côté opposé à la lumière, liseré froid de deux pixels, dessous sombre,
  neige seulement là où elle tient (bonnets sur les bouts), veine turquoise. Planche de comparaison avec
  les mains des images : à reprendre encore (poses plus vivantes, doigts qui se chevauchent).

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
