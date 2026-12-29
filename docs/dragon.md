# Le dragon

Dessiné par Raph, transposé en pixels puis animé (29 décembre 2026). Pas encore dans le jeu : son rôle reste à choisir.

- **Fichiers** : `work/dragon/dragon.png` (pose fixe), `work/dragon/vol.png` (vol sur place, 24 images de 252 × 236, 50 ms chacune, 1,2 s par battement).
- **Sources** : `squelette.py` (os, courbes du battement, ailes en trois dimensions), `dragon.py` (formes, couleurs, dessin).
  Refaire les images : `python work/dragon/dragon.py` (demande numpy, scipy et Pillow).

## Validé par Raph

- Le vol, « excellent » : ne plus toucher au rythme. L'œil « Givre », « parfait ». Les ailes allongées, plus ouvertes en haut du battement.
- Les cornes totalement noires, le dos doux mais pas plat, les pattes du fond plus sombres que les proches.

## Règles

- Garder les formes et les proportions du dessin de Raph, jamais un dragon « classique ».
- Pas de trait noir : un contour est la matière qu'il borde, à peine plus sombre dessous, un peu plus claire dessus.
- La patte avant du fond reste collée sous le cou ; les pattes proches sont éclairées avec le tronc, d'un seul relief.
- Le pied arrière proche est fin, dans la continuité de la cuisse, sans reflet clair ni cerne entre les deux.
- Au plus haut du battement, l'aile frôle le bord de l'écran : relever un peu la caméra quand il est là.
