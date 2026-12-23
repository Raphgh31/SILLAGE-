# État de Sillage

Dernière mise à jour : 23 décembre 2026. Ce fichier décrit le présent. L'histoire est dans Git et dans `docs/archives/`.

## Où on en est

- **Salle grise (V73)** : l'héroïne court, saute, glisse, dashe, attaque, grimpe et dispose de Fury. Quatre ennemis : Scarabraise,
  Bastion, Fauche-Astre, Gardien des météores.
- **Vallée des Dormeurs (V18)** : première zone, une traversée d'environ 20 secondes, sans ennemi. Pause et réglages.
  Image de 320 × 180, décor peint au pixel, défilement stable.
- **Menu « aube »** : provisoirement terminé, animé, avec un seul choix à la fois entre deux losanges. Détail dans `work/vallee/RELAIS.md`.
- **PC** : le dernier paquet Windows assemblé est la V14, jamais essayé sur un vrai PC.
- **Pas encore fait** : sauvegarde de partie, passage d'une zone à l'autre, éditeur de niveaux.
- **Site en ligne** : `raphgh31.github.io/SILLAGE-/` ouvre le jeu actuel (menu « aube » avec le titre « S1LLAGE », puis Vallée V18, publiés le 23 décembre 2026), `?salle` la salle grise.
  L'ancienne page V73 est à `v73.html`. Mise à jour à la main avec `lien.py`, à la demande de Raph.

## Validé par Raph

- Format 320 × 180 et rendu « brut, centré sur le pixel ».
- Héroïne à 35 px. Les animations se lisent bien : **ne pas redessiner la course** sans défaut constaté.
- Bâtiments de la V16, surtout la tour-relais et le dernier de la planche. Certains lui paraissaient un peu incohérents.
- Dormeur de la V18 : front réduit, nez naturel, tête plus humaine et un peu féminine. **Ne plus le redessiner.**
- **Menu « aube », provisoirement terminé : « vraiment pas mal ». Ne plus y toucher sans demande.** Soleil « auréole », voyageuse de dos,
  titre (police « Fil », trait « Reflet »), un mot à la fois dans la corniche, losanges qui s'allument du côté poussé.
  Cape **« même forme, unie »**, « parfaite », choisie parmi six (`work/vallee/etudes320/capes.png`), 30 % plus rapide.
  Titre **« S1LLAGE »**, version E choisie sur image : 1 intermédiaire, mot réduit de 5 %, plus loin de la roche. Publié à sa demande.
  Vitesses jugées sur une vidéo exacte ; oiseaux 30 % plus vite ensuite (`VOL` dans `aube.js`), pas encore revus par lui.
- Principes tirés de ses références : vide très clair et premier plan noir, repère minuscule, masses coupées par le cadre,
  détails sur les contours seulement, composition penchée, sol absent.
- Une seule référence, `main`, et des documents courts.
- Lien de jeu fixe à l'adresse racine du site, pour essayer le jeu en général et non la seule Vallée.
- Dépôt laissé public : le passer en privé couperait le lien de jeu. À revoir si des vues apparaissent.

## Refusé par Raph

- Brume dessinée au gros pixel : trop lourde. Elle doit être légère, douce et transparente. Bâtiments trop chargés en relief et en ombres.
- Dessin trop net qui ne fait pas pixel ; roche en motifs coupés à chaque marche ; piliers d'un seul ton.
- Décor ou lévitation qui tremble : défaut revenu souvent, protégé par `checkvallee320.py`.
- **Ennemis au thème du feu** (les quatre actuels) : pas en accord avec l'univers. Ne pas les faire entrer dans la Vallée tels quels.
- Mains géantes, Bretteur. Dans le fond du menu : Dormeur et ligne électrique.

## En attente

- **Essai de combat** (`/?vallee&jeu&combat`, `work/essai_combat.js`) : blocs gris, machine neutre aux règles du Scarabraise. Mis de côté :
  Raph veut d'abord le plan du monde. Pas urgent à juger.
- **Nom du jeu** : « Sillage » est déjà pris (BD de Delcourt, petit jeu Steam). Raph a fait publier « S1LLAGE » (menu et onglet) ;
  les documents, la salle grise et la version PC disent encore « Sillage ». Marques (INPI, EUIPO) non vérifiées.
- **Paysages Lagon, Dormeur et Arche** : retirés du menu, fichiers gardés (`lagon.js`, `menu320`). Raph n'a pas dit s'il faut les supprimer.
- **Avis de Raph, en jouant**, sur le défilement stable et la lévitation corrigée.
- **Description du jeu** : première version de Raph reçue, dans `docs/jeu.md`. Exploration de ruines, butin revendu au village, monde unique,
  environ 10 h. Fin « Ce qu'elle a vendu » retenue **provisoirement**. Reste à définir par lui : le prix de la mort, la téléportation, l'histoire ancienne.
- **Moteur** : on garde le moteur actuel. Les essais de Raph avec Godot et ses connecteurs l'ont déçu. La question reste ouverte ;
  s'il le souhaite, un petit essai sans connecteur, maintenant que ses deux pages sont là.

## Suite proposée

Ordre corrigé par Raph le 23 décembre 2026 : **le plan du monde en gros d'abord**, le combat ensuite.

1. Plan du monde en gros : proposition dans `docs/monde.md`, avec sa carte. **Voulu par Raph** : village en bas, ruines de plus en plus hautes,
   neige et froid croissants, longue ascension. Le reste attend son avis.
2. Choisir dans ce plan le morceau de 10 à 15 minutes à construire en premier (à confirmer par Raph).
3. Rangement du code : des modules à la place des remplacements de texte, jeu identique.
4. Ce morceau en blocs gris : butin, marchand, argent, médecin, combat, sauvegarde. Puis éditeur de niveaux et décor.

Détail dans `docs/feuille-de-route.md`.

## Défauts connus

- Menu : jamais essayé sur un vrai téléphone ni avec une vraie manette (manette simulée seulement).
- Hors repos, les poses de l'héroïne sont réduites automatiquement depuis l'ancien sprite.
- Taille des ennemis pas encore adaptée au nouveau format.
- Performances mesurées sans carte graphique seulement, jamais sur le PC de Raph.
