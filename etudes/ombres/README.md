# Sillage · La cape 28 en lumière

Ouvrir `index.html` dans Chrome ou Edge. Choisir une vignette pour la comparer à la V13. Le bouton Jouer charge celle de droite dans la salle. Le bouton Capes ramène au comparateur.

![Comparaison des six rendus](Ombres.png)

La silhouette et la cadence des 19 poses restent celles de la V13. Le tableau compte les pixels de tissu des lignes 54 à 64 sur la première pose de maintien (137), entre la taille et la jambe. Les trois tons proviennent de la palette existante.

| Essai | Violet sombre | Violet intermédiaire | Lilas clair |
|---|---:|---:|---:|
| 28 · Référence | 74 | 0 | 34 |
| 34 · Revers fin | 31 | 0 | 77 |
| 35 · Ombre douce | 0 | 42 | 66 |
| 36 · Bord violet | 11 | 0 | 97 |
| 37 · Pli sous la mèche | 0 | 15 | 93 |
| 38 · Plein jour | 0 | 0 | 108 |

Depuis `work`, lancer `python ombres.py` pour reconstruire le comparateur. Pour reproduire les tests, servir la V13 à la racine du port 3000 et ce dossier sous `/ombres/`, puis lancer `python test_ombres.py`. Le test compare les 114 dessins chargés en jeu aux pixels attendus et exporte la planche.
