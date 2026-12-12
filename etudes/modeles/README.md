# Sillage · Les cinq capes entourées

Ouvrir `index.html`. Les numéros dorés indiquent les cinq dessins repris des captures. Les trois suivants combinent deux modèles chacun. La V14 reste la référence à gauche du comparateur. Sélectionner une vignette pour la comparer, puis « Jouer » pour charger dans la salle le choix de droite.

![Planche des modèles 55 à 62](Modeles.png)

| N° | Emplacement du modèle | Détail repris |
|---|---|---|
| 55 | Image 1, haut gauche | Les plis rayonnent depuis l’épaule jusqu’à une pointe à hauteur du pied. |
| 56 | Image 1, haut droite | Un pan ample se soulève côté mur et découvre la doublure prune. |
| 57 | Image 1, bas droite | Un liseré clair et oblique sépare les deux épaisseurs. |
| 58 | Image 2, haut gauche | Le pan s’affine à la taille et descend droit devant la botte. |
| 59 | Image 2, rangée du haut, troisième personnage | Le pan central clair se détache du revers sombre et d’un pli plus court. |
| 60 | 55 et 58 | Plis ouverts et pointe éclairée. |
| 61 | 56 et 57 | Doublure arrondie et liseré clair. |
| 62 | 57 et 59 | Deux longueurs et un bord clair sur le revers. |

Les captures agrandies ont été retranscrites sur la grille native en prenant l’épaule, la mèche et le pied comme repères. Les tons sont estimés et les surfaces occultées par les annotations sont reconstituées. Les 19 poses reprennent les temps du jeu. Le comparateur rejoue une trajectoire enregistrée avec la physique V14 et une caméra rapprochée. Les fichiers de la galerie à télécharger restent ceux de la V14.

Pour comparer directement la 55 à gauche et la 58 à droite, ajouter `#58-55` à l’adresse. Avec `#59`, la 59 s’affiche en mouvement à côté de la V14.

Depuis `work`, lancer `python modeles.py` pour reconstruire les essais. Pour le test, servir la V14 à la racine du port 3000 et ce dossier sous `/modeles/`, puis lancer `python test_modeles.py` avec Chromium et Playwright. Les pixels des 171 dessins chargés dans la salle sont vérifiés.
