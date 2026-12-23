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
- Lagon enneigé comme menu principal.
- Une seule référence, `main`, et des documents courts.
- Lien de jeu fixe à l'adresse racine du site, pour essayer le jeu en général et non la seule Vallée.
- Dépôt laissé public : le passer en privé couperait le lien de jeu. À revoir si des vues apparaissent.

## Refusé par Raph

- Brume dessinée au gros pixel : trop lourde. Elle doit être légère, douce et transparente. Bâtiments trop chargés en relief et en ombres.
- Dessin trop net qui ne fait pas pixel ; roche en motifs coupés à chaque marche ; piliers d'un seul ton.
- Décor ou lévitation qui tremble : défaut revenu souvent, protégé par `checkvallee320.py`.
- Mains géantes, Bretteur.

## En attente

- **Menu, étude hors du jeu, à intégrer** (`work/vallee/immensite.py`, `voyageuse.py`, `titre.py` ; `work/vallee/etudes320/menu.png`).
  Validé : aube, soleil « auréole », bâtiments, voyageuse de dos, **titre fini** (police « Fil » lisse, soleil dans le A,
  éclat d'anneau dans le G, trait entre moyen et fort, bout du E derrière l'immeuble penché). Refusé dans ce fond : Dormeur, Ligne électrique.
  Trait « Reflet » sous le titre : retenu (effilé, le soleil du A s'y reflète).
  **Sous-menu, piste demandée par Raph** (`enseigne.py`, images `enseigne*.png`) : un seul choix à la fois, en grand et centré dans la
  corniche noire, défilé au joystick : « c'est bien ». Demandé ensuite : des minuscules, et de chaque côté un losange à petits côtés vers
  le mot et grands côtés effilés vers l'extérieur, loin du bord et du vide (`marges`).
  Losange retenu en **contour seul**, un peu plus épais, légèrement incurvé, avec un peu de lumière. **À choisir** : sa version parmi six
  (`enseigne-losanges.png`), et l'écriture (« Jouer » en minuscules utilisé, pas encore confirmé).
  Essais précédents, sans avis de Raph (`menus.py`, `menu-*.png`) : étages de la tour, choix gravés dans la roche, cadran dans l'anneau du soleil.
  Puis intégrer et animer (cape, cheveux, brume, neige).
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

- Menu : seul Le Lagon est au format du jeu. Les tableaux Le Dormeur et L'Arche gardent l'ancien décor et l'ancien visage.
- Hors repos, les poses de l'héroïne sont réduites automatiquement depuis l'ancien sprite.
- Taille des ennemis pas encore adaptée au nouveau format.
- Performances mesurées sans carte graphique seulement, jamais sur le PC de Raph.
