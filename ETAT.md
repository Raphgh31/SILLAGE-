# État de Sillage

Dernière mise à jour : 23 décembre 2026. Ce fichier décrit le présent. L'histoire est dans Git et dans `docs/archives/`.

## Où on en est

- **Salle grise (V73)** : l'héroïne court, saute, glisse, dashe, attaque, grimpe et dispose de Fury. Quatre ennemis : Scarabraise,
  Bastion, Fauche-Astre, Gardien des météores.
- **Vallée des Dormeurs (V18)** : première zone, une traversée d'environ 20 secondes, sans ennemi. Menu, pause et réglages.
  Image de 320 × 180, décor peint au pixel, défilement stable.
- **PC** : le dernier paquet Windows assemblé est la V14, jamais essayé sur un vrai PC.
- **Pas encore fait** : sauvegarde de partie, passage d'une zone à l'autre, éditeur de niveaux.
- **Site en ligne** : `raphgh31.github.io/SILLAGE-/` ouvre le jeu actuel (menu puis Vallée V17, la V18 n'est pas publiée), `?salle` la salle grise.
  L'ancienne page V73 est à `v73.html`. Mise à jour à la main avec `lien.py`, à la demande de Raph.

## Validé par Raph

- Format 320 × 180 et rendu « brut, centré sur le pixel ».
- Héroïne à 35 px. Les animations se lisent bien : **ne pas redessiner la course** sans défaut constaté.
- Bâtiments de la V16, surtout la tour-relais et le dernier de la planche. Certains lui paraissaient un peu incohérents.
- Dormeur de la V18 : front réduit, nez naturel, tête plus humaine et un peu féminine. **Ne plus le redessiner.**
- Lagon enneigé comme menu principal, jusqu'au nouveau menu « aube ».
- Une seule référence, `main`, et des documents courts.
- Lien de jeu fixe à l'adresse racine du site, pour essayer le jeu en général et non la seule Vallée.
- Dépôt laissé public : le passer en privé couperait le lien de jeu. À revoir si des vues apparaissent.

## Refusé par Raph

- Brume dessinée au gros pixel : trop lourde. Elle doit être légère, douce et transparente. Bâtiments trop chargés en relief et en ombres.
- Dessin trop net qui ne fait pas pixel ; roche en motifs coupés à chaque marche ; piliers d'un seul ton.
- Décor ou lévitation qui tremble : défaut revenu souvent, protégé par `checkvallee320.py`.
- Mains géantes, Bretteur.

## En attente

- **Nouveau menu animé, dans le jeu sur la branche** (ni fusionné, ni publié) : avis de Raph attendu, en mouvement.
  Validé avant l'animation : aube, soleil « auréole », bâtiments, voyageuse de dos, **titre fini** (police « Fil », trait « Reflet »),
  un seul mot à la fois dans la corniche entre deux losanges, losange n° 2 qui s'allume et avance du côté poussé.
  Refusé dans ce fond : Dormeur, Ligne électrique.
  Retour de Raph : « c'est bien », mais trop rapide et trop d'oiseaux dans un vol. Sa vidéo était accélérée environ 8 fois par l'outil de
  tournage : vitesses du jeu inchangées, vol de gauche réduit de 11 à 6. **À choisir** : vitesse actuelle (A) ou 40 % plus lente (B).
  Filmer le menu en imposant l'instant à `aubeMenu`, jamais avec l'horloge simulée de Playwright.
  À juger encore : place des réglages et des crédits ; version téléphone.
  Conséquence à confirmer : gauche/droite servant aux choix, les paysages Lagon, Dormeur et Arche ne sont plus dans le menu (fichiers gardés).
  Principes tirés de ses références : vide très clair et premier plan noir, repère minuscule, masses coupées par le cadre,
  détails sur les contours seulement, composition penchée, sol absent.
- **Avis de Raph, en jouant**, sur le défilement stable et la lévitation corrigée.
- **Description du jeu entier en deux pages** : Raph l'écrit lui-même et l'enverra. Ne pas l'écrire à sa place. La ranger dans `docs/jeu.md`.
- **Moteur** : on garde le moteur actuel. Les essais de Raph avec Godot et ses connecteurs l'ont déçu. La question reste ouverte ;
  s'il le souhaite, un petit essai sans connecteur après ses deux pages.

## Suite proposée

1. Rangement du code : des modules à la place des remplacements de texte, jeu identique.
2. Deux pages de Raph, puis éditeur de niveaux.

Détail dans `docs/feuille-de-route.md`.

## Défauts connus

- Menu : jamais essayé sur un vrai téléphone ni avec une vraie manette (manette simulée seulement).
- Hors repos, les poses de l'héroïne sont réduites automatiquement depuis l'ancien sprite.
- Taille des ennemis pas encore adaptée au nouveau format.
- Performances mesurées sans carte graphique seulement, jamais sur le PC de Raph.
