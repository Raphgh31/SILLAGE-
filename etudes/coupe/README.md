# Sillage · Recherches de coupe sur la V14

Ouvrir `index.html`. Le bouton **Originaux** montre la lévitation, la course et les dessins du saut. Le sélecteur **Maintien** donne aussi accès à la prise et au parcours complet. Choisir une vignette, comparer deux dessins et lancer celui de droite avec **Jouer**. Une adresse terminée par `#41` ouvre directement la comparaison de la 41 avec la V14.

![Les trois mouvements de référence et les huit propositions](Coupes.png)

## Ce qui change

Dans les poses 8, 26, 30 et 34, le bleu de la taille sépare le haut violet de la cuisse. Le tissu montre un revers sombre distinct au repos et une large surface claire en course. Sur le mur, la mèche occupe déjà une partie du dos. Le nouveau dessin rétablit le bleu de la taille et répartit les deux violets autour de la mèche. La jambe, les bras et les cheveux reprennent les sources de la pose murale. Le pan peut passer devant la botte ou derrière la jambe. Aucune modification du délai de rebond, de la caméra en jeu ni de la physique.

| Coupe | Décision graphique |
|---|---|
| 39 · Paroi | Pan presque vertical dans le peu d’espace qui reste entre le dos et le mur. |
| 40 · En suspens | Revers relevé derrière le bras, comme dans la pose de repos. |
| 41 · Revers | Grand pli sombre encadré par le bleu et la mèche. La pointe claire quitte le mur en passant sur la botte. |
| 42 · Course | Pan plus horizontal, clair, porté par la vitesse d’arrivée. |
| 43 · En biais | La jambe masque le milieu du pan, qui ressort sous le genou. |
| 44 · Pli haut | Le tissu se replie au-dessus du mollet et laisse tout l’appui visible. |
| 45 · Sous le vent | La botte passe au premier plan sur un pan étalé plus bas. |
| 46 · Décroché | Pointe plus verticale qui se détache du pied avec un revers étroit. |

La lecture du parcours reprend une simulation de la V14 échantillonnée à 60 images par seconde. Elle utilise un cadrage rapproché et un décor simplifié pour comparer les silhouettes. La salle jouable garde la caméra de la V14. Le lecteur de planches affiche les poses sélectionnées, les fichiers téléchargeables du jeu conservent la V14.

## Reproduire

Depuis `work`, lancer `python coupe.py` avec Pillow, NumPy, Playwright et Chromium. Le script compose l’étude à partir du jeu V14 et de l’atlas. Pour les vérifications, servir le jeu V14 à la racine du port 3000 et le présent dossier sous `/coupe/`, puis exécuter `python test_coupe.py`. Le test compare les 19 poses des neuf choix avec les pixels chargés en jeu.
