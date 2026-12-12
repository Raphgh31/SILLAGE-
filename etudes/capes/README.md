# Sillage · Étude de la cape murale

Ouvrir `index.html` dans Chrome ou Edge, ou servir ce dossier depuis la racine avec `python -m http.server 3000 --directory etudes/capes`. Choisir une vignette, comparer deux dessins, puis jouer avec celui de droite. Le bouton Capes ramène au comparateur. La pose 00 conserve le dessin V12. Les exports de la galerie d’origine restent ceux de la V12.

## Raccords 28 à 33

![Chaque pose source et son adaptation murale](Raccords.png)

Les poses d’origine sont fixes à gauche de chaque vignette. Le maintien mural s’anime à droite. Cliquer sur « Maintien seul » pour inclure la prise. Cliquer sur une vignette pour ouvrir le face-à-face avec la V12, puis sur Jouer pour essayer le dessin de droite. Le bouton Archives donne accès aux essais 00 à 27.

| Essai | Origine dans l’atlas | Dernière ligne de tissu au maintien |
| --- | --- | --- |
| 00 | Mural V12 | 79 |
| 28 | Repos 8 | 72 |
| 29 | Course 30 | 74 |
| 30 | Course 34 | 74 |
| 31 | Fin de frappe 25 | 73 |
| 32 | Retournement 15 | 74 |
| 33 | Départ 26 | 74 |

La semelle s’arrête à la ligne 73. Les extraits de 18 à 24 colonnes sont tournés de 90° sans mise à l’échelle. Les 31 et 33 sont aussi réfléchis. Les autres couleurs que les deux violets du pan sont exclues. Le raccord sous la mèche et la cheville auparavant cachée sont adaptés au dessin mural. Les pixels visibles du personnage hors tissu restent ceux de la V12. Les 12 temps du maintien comprennent des poses répétées. La pointe se décale horizontalement d’un pixel au maximum sur les quatre dernières lignes, progressivement.

## Archives

[Études 01 à 15](Capes.png) · [Études 16 à 27 et première série](Envol.png)

Les hypothèses ci-dessous concernent la première série.

## Ce que montrent les autres mouvements

- **Course et saut en course** — La pointe prolonge la direction du mouvement. La séparation entre le violet clair et le revers reste lisible sur une silhouette très basse. Les 04 et 12 conservent cet élan avec deux longueurs différentes.
- **Repos et saut vertical** — Le revers occupe une grande surface sous les cheveux. Le contour se recourbe pendant la suspension. Les 02 et 11 reprennent ce rapport entre l’ombre et le pan clair. Les 01, 03 et 13 donnent plus de poids au tombé vertical.
- **Glissade, maintien et relance** — Le tissu change de courbure quand le corps se redresse. Les 05, 06, 07 et 14 explorent ce retard à la pointe. Un ourlet très relevé suggère davantage de vent.
- **Attaques, reprise et retour du premier coup** — Les changements de direction font passer le revers devant le pan clair. La 15 inscrit ce retournement dans un pli. Les 08 à 10 expérimentent une séparation des pans plus marquée que dans la source.
- **Mur** — Les anciennes poses 107 à 112 étendaient le tissu dans le vide avec une autre orientation du personnage. Les études partent des poses 130 à 137 puis 143 à 153. La main, la jambe, le visage et les cheveux visibles sont conservés. Une partie de la botte peut réapparaître sous les pans plus étroits.

La lecture en boucle présente les 19 dessins complets pour comparer les raccords. Dans la salle, la durée maximale de 1,4 s et les interruptions de la V12 restent actives. Pour essayer les transitions, courir à gauche sous le bloc et sauter contre le mur, puis rebondir avec Triangle ou L1.

## Reproduction

Depuis `work`, lancer `python capes.py`. Le script vérifie les pixels de référence contre l’atlas et construit une page autonome à partir de la V12. Serveur actif sur le port 3000, lancer `python test_capes.py` pour reconstruire la planche et tester chaque sélection avec Chromium et Playwright. Aucune écriture dans le jeu principal.
