# État de Sillage

Dernière mise à jour : 26 décembre 2026. Ce fichier décrit le présent. L'histoire est dans Git et dans `docs/archives/`.

## Où on en est

- **Salle grise (V73)** : l'héroïne court, saute, glisse, attaque, grimpe et dispose de Fury. Quatre ennemis : Scarabraise,
  Bastion, Fauche-Astre, Gardien des météores.
- **Vallée des Dormeurs (V18)** : première zone, une traversée d'environ 20 secondes, sans ennemi. Pause et réglages.
  Image de 320 × 180, décor peint au pixel, défilement stable.
- **Premier chapitre en blocs gris** (`/?vallee&jeu&chapitre`) : construit en entier, douze lieux du village à la première station et au seuil de la Ville,
  avec retour, raccourcis et quinze butins à atteindre. Image de 384 × 216, adaptée à l'écran. Plan, carte et touches : `docs/chapitre-1.md`.
- **Décor du premier monde** (`/?vallee&jeu&chapitre&peint`) : le Village est peint et animé d'après les sept références de Raph,
  puis agrandi, réchauffé et posé au sol à sa demande. **Neuvième version acceptée** (« parfait », 25 décembre 2026). **L'Arche** : deuxième version (pont de 9 s dans la brume, vrai vide) « très bien ». Finitions demandées ensuite : chaussée continue, Conduit, clef pendue, tour-relais et beffroi refaits, **pas encore jugées**. Les dix autres lieux restent gris. Règles : `docs/direction-decors.md`.
- **Bastion « Tôle de la ligne »** (`/?vallee&jeu&chapitre&peint`, `&lieu=rive` pour commencer devant lui) : **dans le jeu** à la demande de Raph (26 décembre), sur la rive de l'Arche, à la place de la machine provisoire. Treize gestes, câbles animés, vrai combat.
  Raph l'a choisi parmi six palettes. Barème à juger par lui : elle 7 points de vie, lui 13, charge 2, autres coups 1. À sa demande : charge dès qu'on s'éloigne trop, garde après deux coups, puis coup de bouclier vers le haut. Détail dans `docs/bestiaire.md`.
- **Escalade** (`/?vallee&jeu&chapitre&escalade`) : posture « Cambrée », saut long et façons de récupérer (Second souffle, Rebords, Glissade) **validés** ; il n'a pas dit laquelle garder. **À juger : énergie deux fois plus vite dépensée (un mur de onze fois sa taille, tout juste) petit anneau vert uni, et glissade de trois à quatre fois sa taille quand elle est à bout sur un mur.** Détail : `docs/escalade.md`. **Dash retiré** à sa demande, à confirmer par lui : `?avecdash` le rend. Le Col des câbles est resserré pour passer sans.
- **Menu « aube »** : provisoirement terminé, animé, avec un seul choix à la fois entre deux losanges. `/?vallee&chapitre` l'ouvre devant le chapitre. Détail dans `work/vallee/RELAIS.md`.
- **PC** : le dernier paquet Windows assemblé est la V14, jamais essayé sur un vrai PC. **Pas encore fait** : sauvegarde de partie, passage d'une zone à l'autre, éditeur de niveaux.
- **Pour juger** : Raph ne veut plus de fichier à télécharger. Artefact « S1LLAGE », jeu seul bord à bord : `claude.ai/artifact/C6P2i5xoKqdNV9k59DMLjn` (`#pont` pour partir du pont, `#bastion` devant le Bastion), refait avec `artefact.py`.
- **Site en ligne** : `raphgh31.github.io/SILLAGE-/` ouvre le jeu actuel (menu « aube » avec le titre « S1LLAGE », puis Vallée V18, publiés le 23 décembre 2026), `?salle` la salle grise.
  L'ancienne page V73 est à `v73.html`. Mise à jour à la main avec `lien.py`, à la demande de Raph.

## Validé par Raph

- **Première version du Village peint : « c'est très bien »** (24 décembre 2026), mais à rendre un peu plus grand, plus complexe, plus chaleureux et posé au sol.
  Deuxième version : « c'est beaucoup mieux », un tout petit peu trop chaleureuse ; il a demandé des planches, des tissus abîmés et de la cohérence.
  Troisième version : « c'est très bien, l'ensemble y est » ; place aux petits détails : coupes nettes, mur du fond confondu avec un appui,
  cabines mal calées, cheminées, télécabine, arches. La neige est « plutôt bien réalisée ».
  Après la quatrième : deux planches de marchés en référence, une place dense, des bâtiments plus clairs et distincts, des contours moins noirs.
  Cinquième : « c'est beaucoup mieux ». L'arche a « un très beau design ». Télécabine supprimée à sa demande.
  Sixième : « c'est bien ». Pont effrité à supprimer, brume au fond, place trop saturée. Septième : « c'est très bien ». Huitième (géant, corps de l'héroïne, habitants) : « c'est bien pour tout sauf » la tête et la chevelure de l'héroïne, remises comme avant : « parfait ».
  Ses sept références valent surtout pour le reste du monde (ruines, etc.).
- **Premier chapitre en blocs gris : « Ton squelette de début de monde est très bon. »**
- **Jeu en 384 × 216, menu en 320 × 180** (24 décembre 2026, comparés sur écran), adaptés à chaque écran en pixels entiers.
- **Héroïne à 31 px : « parfait »** (24 décembre 2026), hauteur des villageois. Seul le dessin a changé,
  pas le corps ni les mouvements. Les animations se lisent bien : **ne pas redessiner la course** sans défaut constaté.
- Bâtiments de la V16, surtout la tour-relais et le dernier de la planche. Certains lui paraissaient un peu incohérents.
- Dormeur de la V18 : front réduit, nez naturel, tête plus humaine et un peu féminine. **Ne plus le redessiner.**
- **Menu « aube », provisoirement terminé : « vraiment pas mal ». Ne plus y toucher sans demande.** Soleil « auréole », voyageuse de dos,
  titre (police « Fil », trait « Reflet »), un mot à la fois dans la corniche, losanges qui s'allument du côté poussé.
  Cape **« même forme, unie »**, « parfaite », choisie parmi six (`work/vallee/etudes320/capes.png`), 30 % plus rapide.
  Titre **« S1LLAGE »**, version E choisie sur image : 1 intermédiaire, mot réduit de 5 %, plus loin de la roche. Publié à sa demande.
  Vitesses jugées sur une vidéo exacte ; oiseaux 30 % plus vite ensuite (`VOL` dans `aube.js`), pas encore revus par lui.
- Principes de ses références : vide très clair, premier plan noir, repère minuscule, masses coupées par le cadre, détails sur les contours.
- Une seule référence, `main`, et des documents courts. Lien de jeu fixe à l'adresse racine du site, pour tout le jeu.
- Dépôt laissé public : le passer en privé couperait le lien de jeu. À revoir si des vues apparaissent.

## Refusé par Raph

- Dalle mince sans support à la fin de l'Arche ; gros bloc gris du Conduit et tour du village trop simples. Sols de secours sous les sauts ; passage trop rapide d'un lieu à l'autre. Village sur pilotis : il doit être au sol. Pont effrité derrière le Grand Poêle ; télécabine.
- Brume dessinée au gros pixel : trop lourde. Elle doit être légère, douce et transparente. Bâtiments trop chargés en relief et en ombres.
- Dessin trop net qui ne fait pas pixel ; roche en motifs coupés à chaque marche ; piliers d'un seul ton.
- Décor ou lévitation qui tremble : défaut revenu souvent, protégé par `checkvallee320.py`.
- **Ennemis au thème du feu** (les quatre actuels) : pas en accord avec l'univers. Ne pas les faire entrer dans la Vallée tels quels.
- Tête et chevelure de l'héroïne redessinées, surtout le front : garder l'ancien dessin. Bras simplifiés (manches, nus, gants unis). Mains géantes, Bretteur. Dans le fond du menu : Dormeur et ligne électrique.

## En attente

- **Avis de Raph sur les finitions du 25 décembre** (tour, Conduit, pont) **et sur l'héroïne nettoyée** : ancien dessin gardé à sa demande, sans le fourreau noir, vide comblé entre jambe arrière et fesses. Puis son accord pour peindre le Lagon, et pour fusionner dans `main`.
- **Essai de combat** (`/?vallee&jeu&combat`, `work/essai_combat.js`) : blocs gris, machine neutre aux règles du Scarabraise. Mis de côté :
  Raph veut d'abord construire le monde. Pas urgent à juger.
- **Nom du jeu** : « Sillage » est déjà pris (BD de Delcourt, petit jeu Steam). Raph a fait publier « S1LLAGE » (menu et onglet) ;
  les documents, la salle grise et la version PC disent encore « Sillage ». Marques (INPI, EUIPO) non vérifiées.
- Avis de Raph, en jouant, sur le défilement stable et la lévitation corrigée. **Paysages Lagon, Dormeur et Arche** : retirés du menu, fichiers gardés (`lagon.js`, `menu320`). Raph n'a pas dit s'il faut les supprimer.
- **Description du jeu** : première version de Raph reçue, dans `docs/jeu.md`. Exploration de ruines, butin revendu au village, monde unique,
  environ 10 h. Fin « Ce qu'elle a vendu » retenue **provisoirement**. Reste à définir par lui : le prix de la mort, la téléportation, l'histoire ancienne.
- **Moteur** : on garde le moteur actuel. Les essais de Raph avec Godot et ses connecteurs l'ont déçu. La question reste ouverte ;
  s'il le souhaite, un petit essai sans connecteur, maintenant que ses deux pages sont là.

## Suite proposée

**Plan du monde accueilli par « parfait »** le 23 décembre 2026 (`docs/monde.md`). Rappel de Raph : le jeu est **uniquement en 2D**.

0. **Décors du premier monde**, lancés par Raph le 24 décembre 2026 : finir l'héroïne, puis peindre le Lagon, un lieu à la fois, selon `docs/direction-decors.md`.
1. Retours de Raph en jouant, lieu par lieu : rebonds du Puits, grands sauts du Col, levier de l'Atelier. On corrige dans `work/chapitre/lieux/`.
2. Lien public du chapitre, s'il le demande.
3. Rangement du code en modules, jeu identique. Puis la boucle : butin, marchands, argent, médecin, combat, sauvegarde.
4. Éditeur de niveaux.

Détail dans `docs/feuille-de-route.md`.

## Défauts connus

- Chapitre 1 : parcouru par un joueur automatique seulement. Durée humaine, manette et téléphone non vérifiés. Machines sans combat, butins non ramassables.
- Village peint : trois fois plus lourd à dessiner que les blocs gris sans carte graphique. Habitants encore sans rôle.
- Menu : jamais essayé sur un vrai téléphone ni avec une vraie manette (manette simulée seulement).
- Hors repos, les poses de l'héroïne sont réduites puis nettoyées automatiquement depuis l'ancien sprite, pas redessinées une à une.
- Bastion de la ligne : jamais essayé à la manette ni au téléphone, sans son propre. Les trois autres ennemis gardent l'ancienne taille.
- Performances mesurées sans carte graphique seulement, jamais sur le PC de Raph.
