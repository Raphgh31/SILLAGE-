# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## Prototype · Vallée des Dormeurs (`?vallee`, non publié)

Première sous-zone jouable, bâtie sur les trois images de Raph (Arche, Lagon, Pont) : leurs falaises tordues, les mains, la paroi aux pins et les arbres en sont recopiés au pixel près ; les falaises et la main-pont passent au premier plan, et l'on marche sur des corniches plates juste derrière elles. Tout est peint au grain de l'héroïne ; caméra posée ; suite inventée : le col du blizzard, avec des mains générées. Trois cadrages comparables (A 640 × 360, B 720 × 405, C 960 × 540), touches 1, 2, 3 ou croix haut et bas. Il s'ouvre en B. G fige, N avance d'une image, T ralentit, H masque l'interface, E impose un facteur entier, R recommence en gardant le cadrage. Pour reprendre (Codex ou Claude Code) : [work/vallee/RELAIS.md](work/vallee/RELAIS.md). Conception, coupe, palette et fichiers : [work/vallee/CONCEPTION.md](work/vallee/CONCEPTION.md). Contrôle : `work/checkvallee.py`, inclus dans `verifier.py`. Tout le prototype est inerte sans `?vallee` ; le rendu de la salle grise est inchangé au pixel près.

## V73 · Freinage plus visible

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=73) · [Atelier](https://raphgh31.github.io/SILLAGE-/?dash&v=73) · [Comparatif V72 et V73](https://raphgh31.github.io/SILLAGE-/dash-v73.mp4)

Depuis le repos, les six dessins de la jambe tendue durent ensemble 200 ms au lieu de 100 ms. Le pied glisse puis reste posé avant le redressement. La poussière est un peu plus fournie et se dissipe en 240 ms au lieu de 160 ms. La portée, la vitesse du dash, les interruptions et la sortie en pleine course restent inchangées.

## V72 · Sortie du dash au sol

[Jouer](https://raphgh31.github.io/SILLAGE-/v72.html) · [Atelier](https://raphgh31.github.io/SILLAGE-/v72.html?dash) · [Comparatif V71 et V72](https://raphgh31.github.io/SILLAGE-/dash-v72.mp4)

Dans l’atelier, choisir **Repos** pour voir le dérapage, **Course** pour suivre la foulée et **Reprise** pour repartir pendant le freinage.

En pleine course, maintenir la direction conserve le raccord de la V71. Depuis le repos, si le stick est neutre à 150 ms, le personnage abaisse le bassin et tend la jambe. Au contact à 200 ms, le pied glisse sur les 8,2 derniers pixels de la portée normale en 100 ms. Le personnage se redresse ensuite et retrouve sa lévitation vers 417 ms. Dès le contact, une direction, un saut, une attaque ou un nouveau dash peuvent interrompre cette sortie. La portée totale reste de 143,8 px ou 163,8 sous Fury en terrain libre.

Les 16 dessins sont produits par `work/skid.py`. Le mouvement et les interruptions sont gérés par `work/room.js`, les essais par `work/checksprint.py`. Pour recréer le film, servir output sur le port 3000 puis exécuter `python filmsprint.py` depuis work.

## V71 · Jambes fixes pendant le dash

[Jouer](https://raphgh31.github.io/SILLAGE-/v71.html) · [Comparer les jambes à vitesse identique](https://raphgh31.github.io/SILLAGE-/v71.html?dash) · [Voir les deux versions à vitesse réelle](https://raphgh31.github.io/SILLAGE-/dash-v71.mp4)

La pose 36 de la course sert de base aux jambes pendant toute la traversée. Les bras, le manteau et les cheveux continuent leur cycle. La distance parcourue pilote la lecture des dessins. À portée égale, le dash passe de 44 à 48 pas de simulation au sol (200 ms) et de 38 à 41 en vol (171 ms). La course ordinaire conserve sa vitesse et ses dessins. L’atelier V70 reste accessible dans [l’archive](https://raphgh31.github.io/SILLAGE-/v70.html?dash).

## V70 · Le dash reprend la course rapide

[Jouer](https://raphgh31.github.io/SILLAGE-/v70.html) · [Comparer les dessins](https://raphgh31.github.io/SILLAGE-/v70.html?dash) · [Vidéo V69 et V70 à vitesse réelle](https://raphgh31.github.io/SILLAGE-/dash-v70.mp4) · [Atelier V69](https://raphgh31.github.io/SILLAGE-/v69.html?dash)

Les deux dashs reprennent les 12 poses de course 26 à 37. Le front avance de 2 pixels et les gants restent légèrement en arrière. Le cycle suit la distance réelle, avec 12,64 pixels par pose. Une course enchaînée conserve sa phase. Au sol, le dash dure 44 pas de simulation au lieu de 76 et conserve ses 143,8 pixels, ou 163,8 sous Fury. En vol, il dure 38 pas hors interruption et conserve sa portée horizontale à stick neutre depuis une vitesse horizontale nulle.

L'atelier compare les deux dessins à vitesse identique. Le film compare les vitesses des deux versions. Les sources sont dans `work/sprint.py` et `work/room.js`, les contrôles dans `work/checksprint.py` et `work/checkair.py`. Le script du film V70 est disponible dans le tag v70.

## V69 · Dash au sol et en vol

[Jouer](https://raphgh31.github.io/SILLAGE-/v69.html) · [Atelier](https://raphgh31.github.io/SILLAGE-/v69.html?dash) · [Planches, films et mesures](DASH.md)

Le jeu utilise la finale. Le mode `?dash` compare la V68, trois propositions et la finale. Les poses sont dans `work/impulse.py`, le lecteur dans `work/dash.js`. Cette comparaison reste disponible dans l’archive V69.

## État de départ

## V67 · Impacts

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=67) · [Atelier](https://raphgh31.github.io/SILLAGE-/?impacts&v=67) · [Diagnostic](https://raphgh31.github.io/SILLAGE-/?impacts=debug&v=67) · [Scarabraise](https://raphgh31.github.io/SILLAGE-/?scarabees&v=67) · [Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=67) · [Fauche-Astre](https://raphgh31.github.io/SILLAGE-/?fauche&v=67) · [Bastion](https://raphgh31.github.io/SILLAGE-/?bastion&v=67)

[Réglages, mesures et vidéos](IMPACTS.md) · [Archive autonome V66](versions/v66/index.html)

Les deux arcs du sabre conservent leurs portées. Un arc ne peut toucher une même cible qu’une fois, même si elle change de pose. La garde du Bastion absorbe trois quarts du dégât. Le cinquième blocage la brise si le Bastion survit. Le noyau pulse pendant la fenêtre de double dégât.

Les notes V67 priment. Les profils et le laboratoire sont dans `work/impacts.js`. Après tout changement, exécuter `python reconstruire.py` puis `python verifier.py`. Les notes de publication V66 ci-dessous sont historiques. Vérifier les références distantes avec Git avant de créer un tag.

## V68 · Bretteur retiré, Bastion en crabe

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=68) · [Passage du Bastion](https://raphgh31.github.io/SILLAGE-/?bastion&v=68) · [Gestes du Bastion](output/bastion-gestes-v68.mp4) · [Rencontre](output/bastion-v68.mp4) · V67 non archivée (elle contient le Bretteur ; voir le commit 96db5ca)

- **Bretteur retiré** à la demande du joueur : sa référence vient d'un jeu existant. Code, planche, données, contrôle, GIF, films et fiche sont supprimés. Ne pas le réintroduire. Les archives `versions/v59` à `v67` et l'historique Git le contiennent encore.
- **Couloir et portes.** Le couloir de 3400 à 4600 est libre. La porte de la terrasse du Fauche-Astre s'ouvre à la chute du Gardien, ou si le Fauche-Astre est déjà vaincu. `overlap` est passé dans `work/boss.js`. L'atelier d'impacts compte quatre adversaires.
- **Bastion.** Trot de crabe et ruée (`work/bastion_pattes.py`, deux rangées ajoutées après les 72 images, numéros inchangés). Marche à 92 px/s, charge à 460 px/s, pilon plus vif (préavis 0,56 s). Halos plus grands, 19 points de vie. Plus de jauge de boss : une petite barre au-dessus de lui après un coup, et les cœurs de l'héroïne s'affichent. Longues pauses : il attaque peu.

## V66 · Le Bastion

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=66) · [Son passage](https://raphgh31.github.io/SILLAGE-/?bastion&v=66) · [Rencontre](output/bastion-v66.mp4) · [Gestes](output/bastion-gestes-v66.mp4) · [Relecture](output/bastion-relecture.mp4) · [Archive V65](versions/v65/index.html)

- **Planches.** Créature blindée de 76 × 56 pixels, à ×1. Relecture sur une grille de 2,37 points : `work/bastion.py` (environ 6 min).
- **Comportement** (`work/bastion.js`) : pilon, poussée, charge, balayage, avec des halos blancs ; garde, blocage au quart, coup de bouclier, bris de garde ; noyau exposé à double dégât ; corps solide ; mort avec débris.
- **Passage.** De 5440 à 6280, derrière `BA_DOOR`, qui s'ouvre à la chute du Fauche-Astre ; `?bastion` y mène directement.
- **Contrôles et films.** `work/checkbastion.py` est dans `verifier.py` ; films : `work/filmbastion.py relecture|gestes|rencontre`.
- **Bestiaire.** II · Courant, 9 sur 24.

## V65 · Saut de survie du Fauche-Astre

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=65) · [Sur sa terrasse](https://raphgh31.github.io/SILLAGE-/?fauche&v=65) · [Saut de survie](output/faucheastre-saut-v65.mp4) · [Archive V64](versions/v64/index.html)

- **Déclenchement.** Au 7e coup reçu d'affilée (moins de 1 s d'écart), il bondit en arrière, intouchable. Dos au mur, il passe par-dessus l'héroïne.
- **Saut.** Le crâne suit une parabole (`head` dans `faucheastre.json`), avec les poses de la rangée « recul » dans l'ordre du dessinateur, une réception amortie et une ombre au sol (`faJump`, `faJumpTick` dans `work/fauche.js`).
- **Petit recul.** Il passe par le même système.
- **Film.** `work/filmfauche.py saut`.

## V64 · Fauche-Astre plus dynamique

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=64) · [Sur sa terrasse](https://raphgh31.github.io/SILLAGE-/?fauche&v=64) · [Rencontre](output/faucheastre-v64.mp4) · [Gestes](output/faucheastre-gestes-v64.mp4) · [Archive V63](versions/v63/index.html)

- **Arcs blancs** (`FA_ARCS`, couleur des arcs de l'héroïne) : ce sont les zones qui blessent.
- **Charge scindante** : 980 px/s sur 380 px, entaille blanche le long de la trajectoire, coupe de sortie.
- **Gestes plus vifs** : préavis de 0,46 à 0,57 s, pauses de 0,75 puis 0,5 s.
- **Enchaînements** (`FA_PATTERNS`) : moisson, ruée, tempête, ciel, brèche, éclair.
- **Bestiaire** : 13 sur 24, haut du rang III.

## V63 · Fauche-Astre, duelliste du monde du feu

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=63) · [Sur sa terrasse](https://raphgh31.github.io/SILLAGE-/?fauche&v=63) · [Rencontre](output/faucheastre-v63.mp4) · [Gestes](output/faucheastre-gestes-v63.mp4) · [Planche contre relecture](output/faucheastre-relecture.mp4) · [Archive V62](versions/v62/index.html)

- **Planches.** Les planches du joueur sont des dessins de 768 × 512 pixels agrandis ×2 (2 × 2 sous-pixels par pixel). Le monstre est affiché à ×1, un pixel du dessin pour un pixel de l'héroïne : 56 × 98 px.
- **Netteté** demandée par le joueur : palette de 11 couleurs en rampes, aplats, contours sans pixels noirs qui traînent sur l'orange, stabilisation (9 % de clignotement au repos). Script : `work/faucheastre.py`.
- **Comportement** (`work/fauche.js`) : duelliste qui garde ses distances et répond à la position de l'héroïne (fauchage, frappe lourde avec onde, ascension, charge, revers). Préavis de 0,48 à 0,82 s, ouvertures, déséquilibre, habitudes, seconde phase.
- **Terrasse.** Il occupe la terrasse de 4600 à 5440, après le Bretteur. Une porte s'ouvre quand le Bretteur tombe ; `?fauche` mène directement à la terrasse.
- **Contrôles et films.** `work/checkfauche.py` est dans `verifier.py`. Films : `work/filmfauche.py gestes|rencontre|relecture`. Planche d'échelles : `work/echelles.py`.
- **Bestiaire.** III · Houle, 12 sur 24.

## V62 · Scarabraise plus petit et sans clignotement

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=62) · [Avant et après, vitesse réelle puis ralenti](output/comparatif-scarabraise-v62.mp4) · [Les sept animations, planche et jeu](output/scarabraise-animations-v62.mp4) · [Rencontre, vitesse réelle puis ralenti](output/scarabraise-v62.mp4) · [Bestiaire](BESTIAIRE.md) · [Archive V61](versions/v61/index.html)

Demande du joueur : un Scarabraise un peu plus petit, et des pixels qui ne clignotent plus pendant les animations.

- **Cause du clignotement.** La planche n'est pas du pixel art exact : chaque image a des nuances légèrement différentes au même endroit du corps. Avec 17 couleurs proches (huit gris notamment), un même pixel tombait d'une image à l'autre sur un gris voisin. En V61, 41 à 50 % des pixels présents dans deux images successives changeaient de teinte sans que le dessin bouge.
- **Correction** (`work/scarabraise.py`) :
  - grille de 4,2 points au lieu de 3,5 : le corps passe de 35 × 23 à 29 × 19 pixels, soit 44 × 29 px en jeu à ×1,5 (contre 53 × 35), 43 % de la hauteur de l'héroïne ;
  - palette réduite à 11 couleurs (2 turquoise, 3 orange, 2 crème, 4 gris), donc des aplats plus francs ;
  - stabilisation dans le temps : un pixel garde la couleur de l'image précédente s'il reste dans la même famille et que la nuance mesurée n'a pas vraiment changé (boucles refermées de la dernière image vers la première) ;
  - un pixel isolé au milieu d'un aplat prend la couleur de ses voisins, les points sans voisin sont effacés.

  Résultat : 14 à 22 % de pixels qui changent, ce qui correspond au vrai mouvement (pattes, cornes, souffle).
- **Charge.** Les images 1 et 2, où le corps est encore haut, servent d'élan. La boucle tourne ensuite sur les images 3 à 6, sans à-coup.
- **Tests.** `work/checkscarab.py` mesure aussi le clignotement du repos et de la marche (moins de 30 % par image, moins de 20 % en moyenne). `work/filmscarab.py avant-apres` filme V61 et V62 côte à côte, pieds alignés ; il garde la planche V61 dans `work/scarabraise-v61.png`. `python verifier.py` passe entièrement.
- **Bestiaire.** Pas de changement de rang : I · Brise, 5 sur 24. La charge se saute un peu plus facilement (29 px de haut), mais aucune mesure ne change de case.

## V61 · Scarabraise, ennemi de base du monde du feu

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=61) · [Rencontre, vitesse réelle puis ralenti](output/scarabraise-v61.mp4) · [Les sept animations, planche et jeu côte à côte](output/scarabraise-animations-v61.mp4) · [Bestiaire](BESTIAIRE.md) · [Archive V60](versions/v60/index.html)

- **Remise sur grille.** La planche du joueur (`references/scarabraise.png`, 7 rangées de 6 images) n'est pas en pixel art exact : bords adoucis, pixels d'environ 3,5 points. `work/scarabraise.py` détoure chaque cellule et la replace sur une grille de 3,5 points, ancrée au centre de la cellule et à la ligne des pieds de sa rangée, pour que l'animation ne tremble pas. Chaque pixel prend la couleur qui domine son bloc, dans une palette commune relevée par familles : trois turquoise, quatre orange, deux crème pour la poussière et huit gris. Les points isolés sont effacés. Résultat : 35 × 23 pixels, affichés à ×1,5 (53 × 35 px), à mi-hauteur de l'héroïne.
- **Animations.**
  - Repos et marche en boucle.
  - Préparation de 1 s, avec deux bouffées de poussière ajoutées en jeu.
  - Charge en boucle, avec traits de vitesse et poussière.
  - Freinage avec glissade et poussière crème.
  - Dégâts : éclair blanc, étincelles et recul.
  - Mort : effondrement, débris, braises qui montent ajoutées en jeu, fondu.
- **Comportement.**
  - Il patrouille son rebord sans jamais le quitter.
  - Il repère l'héroïne de face sur son niveau (230 px), prépare sa charge pendant 1 s, fonce à 330 px/s jusqu'au bout de sa piste, freine et reste vulnérable 1,1 s.
  - Seules la charge et la glissade blessent (un cœur). Trois coups le brisent.
  - Quatre Scarabraises jalonnent la route de l'arène du Gardien : au sol (x 1030 à 1550), sur la marche haute, dans le couloir et en hauteur.
  - Sous le bloc bas de x = 1340, on ne peut pas sauter la charge : il faut fuir.
  - Hors des arènes, les cœurs s'affichent autour d'une rencontre. Si on tombe dans le couloir, on repart au début de la salle.
- **Tests.** Les Scarabraises n'apparaissent pas dans les modes d'essai (`?mur`, `?feline`, `?sabre`, `?salto`, `?essai`, `?boss`, `?duel`) ni dans les contrôles automatiques, sauf avec `?scarabees`. `work/checkscarab.py` vérifie dans les deux sens :
  - la planche ;
  - la patrouille ;
  - le préavis de 1 s ;
  - la charge qui blesse et s'arrête au bord ;
  - le saut ;
  - les trois coups et la mort.

  `python verifier.py` passe entièrement.
- **Bestiaire.** Le Scarabraise est classé I · Brise, avec 5 sur 24. Correction des fiches : la sanction d'un cœur vaut 2 dans le barème, et non 1 comme je l'avais noté. Le Gardien passe donc à 14 (IV · Tempête, au seuil) et le Bretteur à 13 (III · Houle). Les essais de jeu trancheront.

## V60 · Adversaires à ×1,5

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=60) · [Combat du Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=60) · [Gardien, vitesse réelle puis ralenti](output/boss-v60.mp4) · [Tailles du Scarabraise](output/echelles-scarabraise.png) · [Archive V59](versions/v59/index.html)

Choix du joueur : chaque personnage peut avoir sa propre taille de pixel, et le décor ne sera pas en pixel art. Le Gardien et le Bretteur passent à ×1,5 (options B et E de la planche d'échelles d'alors, retirée en V68).

- **Grille fine.** Le canvas compte deux points par pixel de l'héroïne. Un pixel des adversaires vaut trois points, si bien qu'à l'intérieur de chaque personnage les pixels restent strictement égaux. L'écran agrandit le canvas d'un facteur entier, avec un zoom toujours pair :
  - 720p : ×2, vue de 360 px ;
  - iPad : ×4, vue de 410 px ;
  - 1080p : ×4, vue de 270 px ;
  - 1440p : ×4, vue de 360 px ;
  - 4K : ×6, vue de 360 px.

  Réglage : `resize` dans `work/assemble.py`, `scale` vaut 2.
- **Gardien.** Il mesure 135 px. Ses pierres font 42, 60 et 87 px, et leurs effets s'écrivent avec les pixels du Gardien (`dot` à 3 points). Il flotte en x = 2800, y = −135. Les corniches hautes passent à −170 (x 2640 et 2940), les basses restent à −112. Il a 30 points de vie au lieu de 24, plus grand donc plus facile à toucher.
- **Bretteur.** Il mesure 102 px. Ses zones de coup, sa coupe (175 px), son balayage (135 px), sa ruée (66 px de haut, 260 à 520 px), son salto, son onde et ses étoiles suivent le facteur 1,5. Sa ruée se saute en partant un peu plus tôt.

`python verifier.py` passe entièrement. Les tests de duel sautent la ruée à 220 px au lieu de 150.

**Scarabraise (prochaine étape, en attente du choix de taille).** La planche `references/scarabraise.png` n'est pas sur une grille exacte : les bords sont adoucis et les pixels font environ 3,5 points. Le dessin correspond à environ 35 × 23 pixels d'origine. Comparatif dans `output/echelles-scarabraise.png` :

| Option | Échelle | Taille | Hauteur par rapport à l'héroïne |
| --- | --- | --- | --- |
| A | ×1 | 35 × 23 px | 34 %, au genou |
| B | ×1,5 | 53 × 35 px | 52 %, à la hanche |
| C | ×2 | 71 × 47 px | 69 % |
| D | ×3 | 106 × 70 px | sa taille |

Il faudra le remettre proprement sur une grille (nettoyage pixel par pixel) plutôt que le copier tel quel.

V68 sur main et sur gh-pages. Le Bretteur est retiré (référence tirée d'un jeu existant) : ne pas le réintroduire. Le couloir 3400 à 4600 mène à la terrasse du Fauche-Astre, dont la porte s'ouvre à la chute du Gardien. Bastion : `work/bastion.js`, `work/bastion.py` puis `work/bastion_pattes.py` (trot et ruée), `work/checkbastion.py`, `work/filmbastion.py`, passage 5440 à 6280 (`BA_DOOR`). Fauche-Astre : `work/fauche.js`, `work/faucheastre.py`, `work/checkfauche.py`, `work/filmfauche.py`, `work/echelles.py`, terrasse 4600 à 5440 derrière une porte (`FA_DOOR`, ouverte à la chute du Gardien). Scarabraise : `work/scarab.js`, `work/scarabraise.py` (grille 4,2, palette 11 couleurs, stabilisation), `work/checkscarab.py`, `work/filmscarab.py`. Grille fine : canvas à deux points par pixel de l'héroïne (`scale`=2), zoom d'écran pair (`resize` dans `work/assemble.py`), `VIEW` variable. Gardien à ×1,5 (BP et GS dans `work/boss.js`). Gardien à ×1 : `work/boss.js` (calque de pixels `dot`/`flushLayer`, interface `drawHud` et registre `foes`), `work/meteors.py` (28, 40, 58 px). Attaque réactive V58 : tables CUT1, GUARD, CUT2, RETURN de `work/room.js`, `work/checkattack.py`. Bestiaire : `BESTIAIRE.md`, à compléter à chaque nouvel ennemi. Acquis conservés : pirouette suspendue (SPIN_ON=false), réception féline, dash au sol et en vol (L2 ou I), Fury (R2 ou U, 10 s, recharge 30 s) avec course murale et raccord V41, Nacre validée, trois Fury dans /?furies (Marée par défaut), bruitages avec volume à 65 %. Réveil de Fury et saltos en pause. Le dash reste à retravailler. Tags : depuis une session cloud, le proxy Git refuse la poussée des tags (HTTP 403). Seuls v48 à v53 existent sur GitHub ; créer v54 (951ca0e), v55 (b927782), v56 (1f6fd92), v57 (83abd23), v58, v59, v60, v61, v62, v63, v64, v65, v66, v67 et v68 depuis un poste local ou l'interface GitHub (Releases). Pour Chromium, `verifier.py` essaie aussi /opt/pw-browsers/chromium.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
