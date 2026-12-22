# État de Sillage

Dernière mise à jour : 22 décembre 2026. Ce fichier décrit le présent. L'histoire est dans Git et dans `docs/archives/`.

## Où on en est

- **Salle grise (V73)** : l'héroïne court, saute, glisse, dashe, attaque, grimpe et dispose de Fury. Quatre ennemis : Scarabraise,
  Bastion, Fauche-Astre, Gardien des météores.
- **Vallée des Dormeurs (V17)** : première zone, une traversée d'environ 20 secondes, sans ennemi. Menu, pause et réglages.
  Image de 320 × 180, décor peint au pixel, défilement stable.
- **PC** : le dernier paquet Windows assemblé est la V14, jamais essayé sur un vrai PC.
- **Pas encore fait** : sauvegarde de partie, passage d'une zone à l'autre, éditeur de niveaux.
- **Site en ligne** : il montre la V73. La Vallée n'y est pas publiée.

## Validé par Raph

- Format 320 × 180 et rendu « brut, centré sur le pixel ».
- Héroïne à 35 px. Les animations se lisent bien : **ne pas redessiner la course** sans défaut constaté.
- Bâtiments de la V16, surtout la tour-relais et le dernier de la planche. Certains lui paraissaient un peu incohérents.
- Lagon enneigé comme menu principal. Visage du Dormeur conservé.
- Une seule référence, `main`, et des documents courts.
- Dépôt laissé public : le passer en privé couperait le lien de jeu. À revoir si des vues apparaissent.

## Refusé par Raph

- Dessin trop net qui ne fait pas pixel ; roche en motifs coupés à chaque marche ; piliers d'un seul ton.
- Décor ou lévitation qui tremble : défaut revenu souvent, protégé par `checkvallee320.py`.
- Mains géantes, Bretteur.

## En attente

- **Avis de Raph, en jouant**, sur le défilement stable et la lévitation corrigée.
- **Description du jeu entier en deux pages** : Raph l'écrit lui-même et l'enverra. Ne pas l'écrire à sa place. La ranger dans `docs/jeu.md`.
- **Moteur** : on garde le moteur actuel. Les essais de Raph avec Godot et ses connecteurs l'ont déçu. La question reste ouverte ;
  s'il le souhaite, un petit essai sans connecteur après ses deux pages.
- **Lien de jeu fixe** pour la Vallée : page prête (`python lien.py`), montrée à Raph, **pas publiée**. Elle ira à l'adresse
  `raphgh31.github.io/SILLAGE-/vallee/`, à côté de la V73 qui ne change pas. Attendre son accord.

## Suite proposée

1. Publier le lien de jeu fixe, si Raph est d'accord.
2. Rangement du code : des modules à la place des remplacements de texte, jeu identique.
3. Deux pages de Raph, puis éditeur de niveaux.

Détail dans `docs/feuille-de-route.md`.

## Défauts connus

- Menu encore en 960 × 540. Visage du Dormeur peu lisible.
- Hors repos, les poses de l'héroïne sont réduites automatiquement depuis l'ancien sprite.
- Taille des ennemis pas encore adaptée au nouveau format.
- Performances mesurées sans carte graphique seulement, jamais sur le PC de Raph.
