> Archive. Peut être périmé : l’état du projet est dans `ETAT.md`, à la racine.

# Sillage | Reprise du projet

**Salle grise · V73 du 20 décembre 2026**
Voir [CLAUDE.md](CLAUDE-V73.md) pour le relais entre sessions et la publication de la version autonome sur la branche dédiée `gh-pages`.


Lire `MESSAGE.txt`, repartir de `main` (repère `v73`), servir `output` sur le port 3000 et ouvrir `/`. Les notes V73 priment sur les versions antérieures. Attendre le choix du joueur pour la suite. Confirmer le ressenti sur DualSense physique avec lui. À chaque évolution, archiver la précédente dans `versions`, reconstruire, lancer `python verifier.py`, contrôler les poses, livrer un lien jouable et vérifier la branche et le tag après publication.

## Prototype · Vallée des Dormeurs (`?vallee`, non publié)

Première sous-zone jouable, bâtie sur les trois images de Raph (Arche, Lagon, Pont) : leurs falaises tordues, les mains, la paroi aux pins et les arbres en sont recopiés au pixel près ; les falaises et la main-pont passent au premier plan, et l'on marche sur des corniches plates juste derrière elles. Tout est peint au grain de l'héroïne ; caméra posée ; suite inventée : le col du blizzard, avec des mains générées. Trois cadrages comparables (A 640 × 360, B 720 × 405, C 960 × 540), touches 1, 2, 3 ou croix haut et bas. Il s'ouvre en B. G fige, N avance d'une image, T ralentit, H masque l'interface, E impose un facteur entier, R recommence en gardant le cadrage. Pour reprendre (Codex ou Claude Code) : [work/vallee/RELAIS.md](../../work/vallee/RELAIS.md). Conception, coupe, palette et fichiers : [work/vallee/CONCEPTION.md](../../work/vallee/CONCEPTION.md). Contrôle : `work/checkvallee.py`, inclus dans `verifier.py`. Tout le prototype est inerte sans `?vallee` ; le rendu de la salle grise est inchangé au pixel près.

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

[Jouer](https://raphgh31.github.io/SILLAGE-/v69.html) · [Atelier](https://raphgh31.github.io/SILLAGE-/v69.html?dash) · [Planches, films et mesures](../dash.md)

Le jeu utilise la finale. Le mode `?dash` compare la V68, trois propositions et la finale. Les poses sont dans `work/impulse.py`, le lecteur dans `work/dash.js`. Cette comparaison reste disponible dans l’archive V69.

## V68 · Bretteur retiré, Bastion en crabe

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=68) · [Passage du Bastion](https://raphgh31.github.io/SILLAGE-/?bastion&v=68) · [Gestes du Bastion, vitesse réelle puis ralenti](../../output/bastion-gestes-v68.mp4) · [Rencontre, vitesse réelle puis ralenti](../../output/bastion-v68.mp4) · V67 non archivée (elle contient le Bretteur ; voir le commit 96db5ca)

Demandes du joueur :
- le Bastion doit trotter comme un crabe très rapide, aux pattes qui s'alternent vite et se voient bien ;
- une charge et un coup de bouclier au sol plus rapides, des halos un peu plus larges et plus longs ;
- un peu moins de vie et pas d'affichage de boss : une créature croisée en chemin, avec beaucoup de vie et peu d'attaques ;
- retirer totalement le Bretteur, dont la référence appartient à un jeu existant (plagiat).

- **Bretteur.** `work/duel.js`, `duel.py`, `duel.json`, `duel.png`, `duel-planche.png`, `checkduel.py`, `references/bretteur.gif`, ses films et la planche d'échelles qui le montrait sont supprimés. Sa scène est coupée du film des coups fatals de la V67, et sa fiche retirée du bestiaire. Les outils de film du Gardien n'ont plus de mode Bretteur. L'atelier d'impacts compte quatre adversaires. La planche d'échelles prend le Bastion comme repère. Les archives `versions/v59` à `v67` et l'historique Git le contiennent encore.
- **Couloir et portes.** Le couloir de 3400 à 4600, ancienne arène, est libre, et le cadre n'y est plus tiré vers le Gardien. La porte de la terrasse du Fauche-Astre s'ouvre à la chute du Gardien, ou si le Fauche-Astre est déjà vaincu. `overlap` est déplacé dans `work/boss.js`. Si l'on tombe dans le couloir, on repart à l'entrée de l'arène.
- **Pattes de crabe** (`work/bastion_pattes.py`, appelé à la fin de `work/bastion.py`) :
  - à partir des pixels du repos et de la pose de charge, deux cycles de 6 images (trot et ruée) ;
  - chaque patte, repérée par colonnes sous la hanche, se lève (5 px) et avance (4 px), puis se pose et recule sous le corps ;
  - les pattes opposées vont deux à deux, et le déplacement est nul à la hanche, plein au pied ;
  - la carapace rebondit d'un pixel à chaque appui ;
  - les deux rangées s'ajoutent après les 72 images (numéros inchangés pour l'atelier d'impacts).
- **Rythme.**
  - Trot à 92 px/s, 50 ms par image ; ruée à 40 ms par image ; charge à 460 px/s (accélération 1600 px/s²).
  - Pilon : préavis 0,56 s (contre 0,78), pas de 12 px.
  - Halos agrandis : pilon (rayon 62, environ 88 px devant lui), poussée (30) et balayage (80).
  - Il attaque peu : observations de 1,3 à 2,1 s, recharges de 2,4 à 4,8 s, 1,2 s de pause après le pilon.
- **Créature de passage.** 19 points de vie (contre 22). Plus de jauge en haut de l'écran : une petite barre au-dessus de lui pendant 2,4 s après un coup reçu, et les cœurs de l'héroïne s'affichent autour de la rencontre.
- **Tests.** `work/checkbastion.py` vérifie en plus :
  - les pattes qui bougent nettement d'une image à l'autre, la carapace stable ;
  - le pilon lisible (au moins 0,5 s) et la charge à au moins 400 px/s ;
  - l'absence de jauge de boss et les cœurs affichés.

  `work/checkfauche.py` et `work/checkimpacts.py` sont adaptés au retrait du Bretteur. `python verifier.py` passe entièrement.

## V67 · Impacts

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=67) · [Atelier](https://raphgh31.github.io/SILLAGE-/?impacts&v=67) · [Diagnostic](https://raphgh31.github.io/SILLAGE-/?impacts=debug&v=67) · [Scarabraise](https://raphgh31.github.io/SILLAGE-/?scarabees&v=67) · [Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=67) · [Fauche-Astre](https://raphgh31.github.io/SILLAGE-/?fauche&v=67) · [Bastion](https://raphgh31.github.io/SILLAGE-/?bastion&v=67)

[Réglages, mesures et vidéos](../impacts.md) · [Archive autonome V66](../../versions/v66/index.html)

Les deux arcs du sabre conservent leurs portées. Un arc ne peut toucher une même cible qu’une fois, même si elle change de pose. La garde du Bastion absorbe trois quarts du dégât. Le cinquième blocage la brise si le Bastion survit. Le noyau pulse pendant la fenêtre de double dégât.

Le moteur appelle `impactFrame(dt)` après la lecture de la manette. Les tests de logique qui appellent `tick` directement ignorent la pause. Pour vérifier le temps réel, utiliser `work/checkimpacts.py`. Le jeu autonome embarque les effets. Les exports HD optionnels peuvent être recherchés avec `?hd` après restauration locale.

| Mouvement proposé et intégré | Comment le déclencher | Effet recherché |
| --- | --- | --- |
| Saut de chat, aussi appelé voltige | Courir vers les deux petites marches à droite du départ. | Une main prend appui et le personnage enchaîne les obstacles sans couper sa course. |
| Changement de direction glissé | Inverser le stick en pleine course. | Le pied se plante et le bassin descend. La direction répond immédiatement, puis la cape et les cheveux suivent. |
| Franchissement suspendu | Après une chute ou un rebond, pousser vers la paroi quand les mains atteignent le bord haut. | Les deux mains prennent le poids du corps, puis la jambe prend le relais. Relâcher pour rester en haut ou maintenir pour repartir. |

Le double saut a été retiré. La course analogique, les sauts vertical et en course, la prise et le rebond muraux, la glissade, la lévitation au repos et les attaques font aussi partie de la V25.

Le dépôt ne contient pas la liste complète des anciennes propositions restées sans suite. Si la conversation d’origine est accessible, la consulter pour les retrouver. Présenter séparément toute nouvelle suggestion.

## V66 · Le Bastion, créature blindée du monde du feu

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=66) · [Directement dans son passage](https://raphgh31.github.io/SILLAGE-/?bastion&v=66) · [Rencontre, vitesse réelle puis ralenti](../../output/bastion-v66.mp4) · [Gestes en jeu, vitesse réelle puis ralenti](../../output/bastion-gestes-v66.mp4) · [Planche contre relecture](../../output/bastion-relecture.mp4) · [Tailles](../../output/echelles-bastion.png) · [Bestiaire](../bestiaire.md) · [Archive V65](../../versions/v65/index.html)

Demande du joueur (cahier des charges complet) : le Bastion, ennemi lourd et défensif, d'environ 56 × 76 pixels, à partir de trois planches de 12 animations. Pince-bouclier qui réduit les dégâts de face, quatre attaques (pilon, poussée, charge, balayage) avec de petits halos blancs, garde et bris de garde, comportement selon la distance, mort qui ne disparaît pas brutalement.

- **Grille** (`work/bastion.py`) :
  - dessin agrandi d'environ ×2,37 ; au repos, 180 × 133 points, soit 76 × 56 pixels, la taille demandée ;
  - chaque pixel est lu au cœur de son bloc, sur une grille recalée image par image ;
  - découpage par taches sur toute la rangée, sous les numéros de colonne ;
  - palette de 11 couleurs en rampes : obsidienne, noyau, poussière, émeraude ;
  - aplats, stabilisation (9 % de clignotement au repos, 10 % à la marche) ;
  - chaque image posée sur la ligne de sol par le bas de son corps, rien sous le sol.
- **Comportement** (`work/bastion.js`) :
  - il observe, marche à à-coups et se tourne avec retard ;
  - pilon à mi-distance, poussée ou balayage de près, charge de loin, avec temps de récupération et peu de répétitions ;
  - préavis : poussée 0,46 s, balayage 0,47 s, charge 0,76 s, pilon 0,78 s ; la gemme de la pince s'allume ;
  - halos blancs sobres, de la couleur des arcs de l'héroïne, qui ne blessent qu'une fois par attaque et jamais pendant les préparations ;
  - poussée et charge projettent l'héroïne ; la charge, verrouillée dès sa préparation, accélère progressivement et freine dans la poussière ;
  - impact du pilon : éclats d'obsidienne, étincelles, secousse.
- **Garde.** Sous la pression (deux attaques en 1,6 s), au plus toutes les 5 s :
  - les coups de face sont bloqués (un quart de dégât, animation de blocage) ;
  - après deux blocages, il peut répondre d'un coup de bouclier ;
  - cinq blocages brisent la garde, et le noyau reste exposé 1,4 s ;
  - de dos, la garde ne protège pas.

  Noyau exposé (pilon, charge, bris) : double dégât. 22 points de vie.
- **Corps solide.** Au sol, sa carapace repousse l'héroïne, qui ne peut pas se tenir dans sa silhouette.
- **Mort.** Les pattes cèdent, la carapace se désagrège ; les débris restent environ 3 s, puis s'effacent avec des braises.
- **Passage.** De 5440 à 6280, après la terrasse du Fauche-Astre. Son mur du fond devient une porte, qui s'ouvre à la chute du Fauche-Astre ; la vue s'arrête à chaque porte fermée. Si l'on tombe, on repart à l'entrée du passage et le Fauche-Astre reste vaincu.
- **Tests.** `work/checkbastion.py`, ajouté à `verifier.py`, vérifie dans les deux sens :
  - la planche ;
  - les absences et la porte ;
  - le choix selon la distance et chaque préavis ;
  - aucun dégât en préparation et un seul coup par attaque ;
  - le balayage sauté, la poussée qui projette et la charge verrouillée ;
  - la garde sous la pression, le blocage au quart, le bris, le noyau exposé et le coup de dos ;
  - la mort et ses débris ;
  - 30 s de combat libre (garde 10 % du temps).

  `python verifier.py` passe entièrement.
- **Films** (`work/filmbastion.py`) : `relecture`, `gestes`, `rencontre` (pilote automatique, environ 22 s de combat).
- **Bestiaire.** II · Courant, 9 sur 24.

## V65 · Saut de survie du Fauche-Astre

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=65) · [Directement sur sa terrasse](https://raphgh31.github.io/SILLAGE-/?fauche&v=65) · [Saut de survie, vitesse réelle puis ralenti](../../output/faucheastre-saut-v65.mp4) · [Gestes en jeu](../../output/faucheastre-gestes-v65.mp4) · [Rencontre](../../output/faucheastre-v65.mp4) · [Archive V64](../../versions/v64/index.html)

Demande du joueur : on pouvait enchaîner presque sans fin les coups (chaque coup reçu en garde le faisait flancher, puis il se remettait en garde, et ainsi de suite). Au bout d'un certain nombre de coups, un peu moins de la moitié de sa vie, il doit s'arracher de l'enchaînement par un saut arrière cohérent, fluide et naturel.

- **Déclenchement.** Il compte les coups reçus d'affilée, avec au plus 1 s d'écart entre deux coups (`chainHits`). Au 7e, soit 7 sur 16, un peu moins de la moitié de sa vie, il bondit, au plus une fois toutes les 4 s. Un coup qu'il porte remet le compteur à zéro.
- **Saut naturel** (`faJump`, `faJumpTick`) :
  - les poses sont celles de la rangée « recul » de la planche, dans l'ordre du dessinateur ;
  - le crâne suit une vraie parabole, avec la même gravité que l'héroïne ; chaque image est posée pour que son crâne tombe sur cette trajectoire (`head` dans `faucheastre.json`), si bien que le corps reste continu d'une pose à l'autre ;
  - élan : le poids bascule en arrière (R2), le corps se ramasse (R3) et pousse, avec de la poussière ;
  - vol : jambes repliées en montée et au sommet (R4) ; dès que la chute s'amorce, les jambes se tendent vers le sol (R5) ;
  - réception : contact quand les pieds de l'image touchent le sol, poussière des deux côtés, amorti sur R5 avec une glissade qui s'éteint, puis le poids revient (R2) et la garde se reforme (R6) ;
  - une ombre au sol, comme celle de l'héroïne, rétrécit et pâlit avec la hauteur.
- **Saut de survie.** Il bondit à 400 px/s avec une poussée de 400 px/s vers le haut : environ 230 px vers l'arrière et 51 px de haut. Il est intouchable du début de l'élan à la fin de la réception. Dos au mur (moins de 200 px derrière lui), il se retourne et bondit par-dessus l'héroïne : 115 px de haut. Une fois sur deux (sept sur dix en seconde phase), il reprend la main par une charge, préavis compris.
- **Petit saut d'espacement.** Il remplace l'ancienne glissade du recul et suit le même système : 29 px de haut, sans être intouchable, sans contre-attaque. Il est limité à une fois toutes les 2 s, en garde comme après un coup reçu.
- **Tests.** `work/checkfauche.py` vérifie en plus, dans les deux sens : pas de saut après 6 coups, saut au 7e, intouchable en l'air, vrai saut en hauteur, retour au sol, au moins 150 px vers l'arrière sur la terrasse, et dos au mur par-dessus l'héroïne. `python verifier.py` passe entièrement.
- **Films.** `work/filmfauche.py saut` montre sept coups enchaînés puis le saut, et le saut par-dessus dos au mur, à vitesse réelle puis au ralenti ×4. `gestes` montre le petit saut d'espacement.

## V64 · Fauche-Astre plus dynamique

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=64) · [Directement sur sa terrasse](https://raphgh31.github.io/SILLAGE-/?fauche&v=64) · [Rencontre, vitesse réelle puis ralenti](../../output/faucheastre-v64.mp4) · [Gestes et enchaînements en jeu, vitesse réelle puis ralenti](../../output/faucheastre-gestes-v64.mp4) · [Bestiaire](../bestiaire.md) · [Archive V63](../../versions/v63/index.html)

Demande du joueur : un Fauche-Astre beaucoup plus dynamique, avec plus de charges, des coups plus rapides et plus grands, des zones de lame blanches comme celles de l'héroïne et des enchaînements plus vivants. Puis une charge plus rapide et plus « scindante ».

- **Arcs blancs** (`FA_ARCS`) :
  - un croissant plein, de la couleur des arcs de l'héroïne (#fff8ea), tracé au pixel ;
  - il se dessine pendant le coup puis s'efface par la queue ;
  - il est épais au milieu, effilé aux pointes, et plus grand que le sprite ;
  - la zone blanche est la zone qui blesse ;
  - un arc par coup : fauchage (devant lui), revers (tout autour), ascension (montant), frappe (jusqu'au sol), coupe de sortie de la charge.
- **Gestes plus vifs.** Préavis de 0,46 à 0,57 s (contre 0,48 à 0,82), toujours au-dessus des 0,45 s du bestiaire. Coups plus brefs, pas en avant plus longs (46 px au fauchage). Pauses de 0,75 s, puis 0,5 s en seconde phase. Course à 240 px/s.
- **Charge scindante.** Elle file à 980 px/s sur 380 px et dépasse l'héroïne de 110 px. Une entaille blanche effilée suit la pointe de la lame sur toute la trajectoire, reste un instant puis s'efface depuis son départ. Au freinage, un croissant vertical tranche devant lui. Elle est choisie de loin comme à mi-distance.
- **Enchaînements** (`FA_PATTERNS`) :
  - Moisson : fauchage, fauchage, revers ;
  - Ruée : charges en aller-retour ;
  - Tempête : frappe, fauchage ;
  - Ciel : ascension, frappe ;
  - Brèche : recul, charge ;
  - Éclair : charge, fauchage.

  Chaque geste garde son préavis, et la suite s'adapte à la position de l'héroïne : le revers ne part que si elle est derrière lui, sinon une frappe ou un fauchage. L'ouverture vient à la fin. En seconde phase, la ruée fait trois passages et la moisson un fauchage de plus.
- **Lame plantée.** L'ouverture après la frappe lourde passe à 1 s (0,84 s la rendait impossible à punir deux fois).
- **Tests.** `work/checkfauche.py` vérifie en plus, dans les deux sens : la ruée en aller-retour, la charge à 980 px/s et son entaille, et l'arc blanc qui blesse au-delà de la lame. `python verifier.py` passe entièrement.
- **Films** (`work/filmfauche.py`) :
  - `gestes` montre aussi Moisson et Ruée ;
  - `rencontre` est jouée par le pilote automatique, qui saute plus tôt la charge et passe par-dessus le Fauche-Astre quand il a le dos au mur. Il ne l'achève pas en 44 s.
- **Bestiaire.** 13 sur 24, en haut du rang III (Houle). L'endurance monte à 3. Son rythme est déjà celui de la Tempête : les essais diront s'il faut le reclasser.

## V63 · Fauche-Astre, duelliste du monde du feu

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=63) · [Directement sur sa terrasse](https://raphgh31.github.io/SILLAGE-/?fauche&v=63) · [Rencontre, vitesse réelle puis ralenti](../../output/faucheastre-v63.mp4) · [Ses gestes en jeu, vitesse réelle puis ralenti](../../output/faucheastre-gestes-v63.mp4) · [Planche contre relecture nette](../../output/faucheastre-relecture.mp4) · [Échelles](../../output/echelles-faucheastre.png) · [Bestiaire](../bestiaire.md) · [Archive V62](../../versions/v62/index.html)

Choix du joueur : affichage à ×1 (dessin intact, 98 px), élite de rang III, images intermédiaires. Il a demandé aussi plus d'uniformité et de netteté (aplats, contours sans pixels noirs qui traînent sur l'orange), puis la mise en ligne.

- **Mesure.** Les trois planches (`references/fauche-astre-0*.png`) sont des dessins de 768 × 512 pixels agrandis ×2 puis adoucis : un vrai pixel = 2 × 2 points (sous-pixels flous), calé sur un point pair ou impair selon la cellule. Les cellules sont espacées de 230,3 points. Au repos, le monstre mesure 56 × 98 pixels.
- **Netteté** (`work/faucheastre.py`) :
  - couleur lue sur les seuls sous-pixels nets (le mélange avec le fond est écarté) ;
  - palette de 11 couleurs en rampes à crans bien espacés : 3 gris, 3 orange, 2 crème, 3 vert ; seuils relevés sur l'histogramme des 72 images ;
  - aplats : un pixel à un cran de sa rampe rejoint l'aplat qui l'entoure, sauf le cran le plus clair du gris et du vert (liserés, losange de l'écharpe) ;
  - contours : un point sombre au bord d'une forme orange ou verte est effacé, un point sombre cerné d'orange devient orange, les traits gris enfermés dans les traînées de lame aussi ; les grains et restes d'ombre détachés du corps sont effacés (sauf les débris de la mort) ;
  - stabilisation dans le repère des pieds : 9 % de pixels qui clignotent au repos (15 % au plus), contre 21 % avant ;
  - les poses de garde de chaque animation sont recalées sur le repos, et les pieds qui flottent d'un ou deux pixels sont reposés au sol.
- **Fluidité.** La deuxième image du déséquilibre (pose à demi penchée) sert d'intermédiaire entre la garde et l'accroupi, à l'aller comme au retour. Les durées sont réglées image par image : préavis tenus, traînées brèves.
- **Comportement** (`work/fauche.js`) :
  - il danse à environ 120 px : il court vers l'héroïne si elle s'éloigne, saute en arrière si elle le colle ;
  - il répond à la position de l'héroïne : fauchage à mi-distance, frappe lourde avec onde de choc au contact, ascension contre un saut, charge de loin, revers si l'on passe derrière lui ;
  - préavis : revers 0,48 s, ascension 0,55 s, fauchage 0,59 s, frappe et charge 0,81 à 0,82 s, toujours avec le scintillement de la lame ;
  - pendant un préavis, un coup porte mais ne l'interrompt pas ; quatre points pris dans ses ouvertures le mettent à genoux 1,6 s (la lame plantée compte double) ;
  - il retient les habitudes de l'héroïne sur 8 s ;
  - sous la moitié de sa vie (16 coups), il enchaîne et ses pauses raccourcissent.
- **Terrasse.** De 4600 à 5440, après l'arène du Bretteur. Le sol libre avant l'arène du Gardien ne faisait que 214 px. L'ancien mur de 4600 devient une porte qui s'ouvre quand le Bretteur tombe ; la vue s'arrête à la porte tant qu'elle est fermée. Si l'on tombe, on repart à l'entrée de la terrasse.
- **Tests.** Le Fauche-Astre n'apparaît ni dans les modes d'essai ni dans les autres contrôles automatiques, sauf avec `?fauche`. `work/checkfauche.py`, ajouté à `verifier.py`, vérifie dans les deux sens :
  - la planche (palette, clignotement, pieds) ;
  - la porte ;
  - le choix des gestes selon la position et chaque préavis (au moins 0,45 s) ;
  - les coups portés, l'onde de choc et le saut par-dessus ;
  - le déséquilibre, la mort ;
  - 30 s de combat libre sans quitter la terrasse.

  `python verifier.py` passe entièrement.
- **Films** (`work/filmfauche.py`) :
  - `gestes` : chaque geste joué dans le jeu, à vitesse réelle puis au ralenti ×4 ;
  - `rencontre` : un combat mené par un pilote automatique jusqu'à la mort du Fauche-Astre, avec le son ;
  - `relecture` : planche d'origine contre pixels nets.
- **Bestiaire.** III · Houle, 12 sur 24. Un seul pic, le préavis du revers.

## V62 · Scarabraise plus petit et sans clignotement

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=62) · [Avant et après, vitesse réelle puis ralenti](../../output/comparatif-scarabraise-v62.mp4) · [Les sept animations, planche et jeu](../../output/scarabraise-animations-v62.mp4) · [Rencontre, vitesse réelle puis ralenti](../../output/scarabraise-v62.mp4) · [Bestiaire](../bestiaire.md) · [Archive V61](../../versions/v61/index.html)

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

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=61) · [Rencontre, vitesse réelle puis ralenti](../../output/scarabraise-v61.mp4) · [Les sept animations, planche et jeu côte à côte](../../output/scarabraise-animations-v61.mp4) · [Bestiaire](../bestiaire.md) · [Archive V60](../../versions/v60/index.html)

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

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=60) · [Combat du Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=60) · [Gardien, vitesse réelle puis ralenti](../../output/boss-v60.mp4) · [Tailles du Scarabraise](../../output/echelles-scarabraise.png) · [Archive V59](../../versions/v59/index.html)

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

## V59 · Grille unique et Bretteur

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=59) · [Combat du Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=59) · [Gardien à ×1, vitesse réelle puis ralenti](../../output/boss-v59.mp4) · [GIF et jeu : Gardien](../../output/comparatif-gardien-v59.mp4) · [Bestiaire](../bestiaire.md) · [Archive V58](../../versions/v58/index.html)

**Grille unique.** Demande du joueur : un jeu construit entièrement en pixels égaux. Le canvas a désormais la résolution du jeu (un pixel = un pixel de jeu). L'écran l'agrandit d'un facteur entier, au plus proche voisin (×2 en 720p, ×3 en 1080p, ×4 sur iPad). La hauteur de vue varie ainsi de 360 à 480 pixels selon l'écran, au lieu de 464 fixes. Dégradés, effets, rotations et traits du quadrillage tombent tous sur la même grille, et la caméra se cale sur des pixels entiers. Réglage : `resize` dans `work/assemble.py`, `VIEW` devient variable.

**Gardien à ×1.** Il mesure 89 px au lieu de 178. Les météorites sont regénérées à 28, 40 et 58 px de diamètre, à l'échelle du boss. Traînées, impacts, étincelles et marques s'écrivent pixel par pixel dans un calque à la résolution du jeu (`dot` et `flushLayer` dans `work/boss.js`). L'arène est réajustée :
- boss à x = 2800 et y = −160 ;
- corniches basses à −112, assez hautes pour passer dessous debout ;
- corniches hautes à −190 ;
- rideau de 9 pierres.

Les cœurs et la jauge sont dessinés au pixel.

**Bretteur.** Copie au pixel près des 79 images de `references/bretteur.gif` (`work/duel.py`). Il mesure 67 px, comme l'héroïne. Le fond du GIF, qui s'éclaircit vers le sol, est repeint ligne par ligne derrière lui : écart moyen de 0,7/255 dans le comparatif. La salle s'étend jusqu'au mur à x = 4600. Une herse ferme la seconde arène quand il salue (images 72 à 78). `/?duel` place l'héroïne à l'entrée.

- **Gestes tirés du GIF :** coupe céleste (3 à 11), balayage tournant (12 à 21), concentration (22 à 35), ruée (36 à 50), salto (51 à 61), frappe au sol avec flash (62 à 71) et retour en garde (72 à 78). Ils s'orientent vers l'héroïne par effet miroir.
- **Ruée.** Dans le GIF, elle reste sur place. En jeu, elle traverse 200 à 470 px en 0,72 s et finit derrière l'héroïne. Sa zone de contact (44 px de haut) se franchit d'un saut.
- **Salto.** Il retombe là où se trouvait l'héroïne, annoncé par une ombre au sol. La frappe envoie une onde de poussière des deux côtés.
- **Duel.**
  - En garde, il pare les coups de face, et deux parades déclenchent sa riposte.
  - La pointe de sa lame scintille 0,45 à 0,5 s avant chaque geste, et il feinte parfois.
  - Ses choix sont pondérés selon la distance, avec une pénalité quand il répète le même geste.
  - Quatre coups rapides le font chanceler (au plus une fois toutes les 7 s). Sinon, trois coups déclenchent un balayage.
- **Points de vie et seconde phase.** Il a 28 points de vie. Sous 14, il joue une fois sur trois l'animation entière dans l'ordre du GIF. Ses pauses raccourcissent et sa coupe fait tomber six étoiles.
- **Coups reçus.** Silhouette blanche, recul d'un pixel et étincelles. Les zones de coup sont relevées image par image dans le GIF.

**Bestiaire.** Le Bretteur est classé III · Houle, 12 sur 24 (13 en seconde phase), à côté du Gardien (13). Il est exigeant surtout par la lecture (feintes, parade), ce que la note ne mesure qu'en partie : les essais de jeu trancheront.

Contrôles : `work/checkduel.py` et `work/checkboss.py` dans `python verifier.py`, qui passe entièrement. Films : `work/filmboss.py` (`ARENE=duel` pour le duel) et `work/filmcompare.py [duel]`. Les tests simulés sont faits. Restent à confirmer avec le joueur : le ressenti sur DualSense physique, la difficulté réelle des deux combats et le cadrage plus serré en 720p.

## V58 · Attaque réactive et bestiaire

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=58) · [Combat du boss](https://raphgh31.github.io/SILLAGE-/?boss&v=58) · [Attaque V57 et V58 côte à côte, vitesse réelle puis ralenti, deux sens](../../output/comparatif-attaque-v58.mp4) · [Bestiaire](../bestiaire.md) · [Archive V57](../../versions/v57/index.html)

Retour du joueur : l'attaque partait avec une latence et un petit pas vers l'avant, ce qui la rendait difficile à placer en plein combat. Les 26 dessins d'origine sont conservés, seuls leur minutage et le déplacement changent (`work/room.js`, tables CUT1, GUARD, CUT2 et RETURN) :

- **Départ immédiat.** La course et la pirouette d'ouverture du film (poses 0 à 9, 400 ms) sont retirées. L'attaque part de la garde (pose 10, 30 ms) et de l'appel (pose 11, 35 ms). Le premier arc (pose 12) sort après 65 ms au lieu de 480 ms.
- **Pas d'avancée avant le coup.** Moins de 4 px avant l'arc. La poussée a lieu pendant l'arc et totalise environ 20 px pour un coup seul, contre 110 px auparavant.
- **Enchaînement.** Un deuxième appui, à tout moment du premier coup, de la garde ou du retour, lance le second arc (pose 19). Pressé pendant le premier arc, il sort 180 ms après l'appui. Un troisième appui, après le second arc, relance un premier coup.
- **Récupération annulable.** Saut et dash dès la fin de l'arc. Pousser le stick pendant le retour en garde relance la course. Un coup seul dure 0,51 s au lieu de 0,96 s.

Le premier arc atteint désormais le boss depuis le bord de la corniche haute de gauche, sans prendre d'élan. `work/checkattack.py` mesure ces délais dans les deux sens et entre dans `python verifier.py`, qui passe entièrement. Le test d'enchaînement de `checkv4.py` place le second appui à 417 ms au lieu de 625 ms. Les planches (Attaques) montrent toujours la séquence d'origine du film.

**Bestiaire** (`BESTIAIRE.md`). Les ennemis sont classés selon six critères notés de 0 à 4 : préavis, marge, densité, mobilité requise, endurance et sanction. Le total sur 24 donne cinq rangs, de Brise à Lame de fond, avec des repères de réglage et des règles de cohérence. Le boss y figure sous un nom provisoire, Gardien des météores. Il est classé III · Houle, avec 13 sur 24 : exigeant.

## V57 · Boss de la salle grise

[Jouer le combat](https://raphgh31.github.io/SILLAGE-/?boss&v=57) · [Salle complète](https://raphgh31.github.io/SILLAGE-/?v=57) · [Combat à vitesse réelle puis au ralenti](../../output/boss-v57.mp4) · [GIF et jeu côte à côte](../../output/comparatif-boss-v57.mp4) · [Archive V56](../../versions/v56/index.html)

La salle grise s'ouvre à droite sur l'arène du boss : le mur passe de x = 2280 à x = 3400 et cinq corniches plus claires sont ajoutées. `/?boss` place le personnage à l'entrée de l'arène.

- **Copie du GIF.** Les 77 images de `references/boss.gif` sont ramenées à leurs pixels d'origine : le GIF est agrandi trois fois, chaque bloc de 3 × 3 redevient un pixel, ce qui annule le tramage des noirs. En jeu, un pixel du boss vaut deux pixels du jeu. Le boss est peint devant le gris exact du GIF (89, 89, 89), si bien que les halos, les orbes et les flammes restent identiques. Le flash des images 29 à 32 est rendu par un voile plein écran de la teinte et de l'opacité mesurées. L'écart reste sous 5,4/255 sur toutes les images (`work/checkboss.py`), avec 2,4 en moyenne dans le comparatif. Le sol et le reflet du GIF ne sont pas repris. Une lévitation lente de ±1 pixel d'origine est ajoutée.
- **Déroulé.** Le boss attend bras croisés. Deux secondes après son apparition à l'écran, il joue l'animation entière (77 × 60 ms, soit 4,62 s). L'ouverture des mains (image 3) lance la première pluie de pierres, la transformation (image 34) la seconde. Après une pause de 2,9 s (1,9 s sous la moitié de sa vie), il recommence tant qu'on le voit. Sinon, il revient au repos et attend de nouveau 2 s.
- **Motifs.** Ils suivent un cycle de trois :
  - **Rideau.** Sept chutes simultanées, avec une seule brèche à environ 240 px du joueur.
  - **Traque.** Cinq pierres visent tour à tour sa position.
  - **Tenaille.** Deux colonnes avancent depuis les bords et s'arrêtent avant le joueur, puis une pierre tombe sur sa place.
  - **Seconde vague.** Elle alterne le **Grand bloc** (gros rocher, préavis long, onde de choc au sol à sauter) et l'**Averse** (petites pierres éparses, jamais deux voisines à la fois).

  Chaque impact est annoncé au sol par une marque qui s'intensifie, de 0,75 à 1,7 s à l'avance. Sous la moitié de sa vie, les vagues sont plus fournies.
- **Météorites** (`work/meteors.py`). Quatre styles de la planche sont repris :
  - **A, magmatique :** plaques et fissures de lave ;
  - **C, runique :** ardoise, glyphe et liseré turquoise ;
  - **D, cristalline :** couronne de cristaux qui traîne derrière la chute ;
  - **B, anneau :** réservé aux grosses pierres.

  Le vortex E n'est pas repris. Il y a trois tailles (18, 26 et 38 pixels d'origine, soit 36 à 76 px de jeu) et deux variantes par taille. Chaque roche a douze dessins de rotation en 3D, avec la lumière fixe en haut à gauche, et la palette est relevée sur la planche. Les chutes sont inclinées de 7° à 26°, des deux côtés, avec des vitesses de rotation variées. Traînée incandescente, étincelles et éclats détachés accompagnent la chute. L'impact enchaîne un éclair, une couronne de flammes, des braises, de la fumée, des fissures au sol et des débris qui rebondissent.
- **Combat.**
  - **Le boss.** On le frappe au sabre depuis la corniche haute de gauche, face au torse, ou depuis la corniche centrale, sous la cape. Prendre de l'élan en retrait : l'attaque avance d'environ 60 px avant le premier coup. Il a 24 points de vie et perd un point par coup. Touché, il devient une silhouette blanche pendant 70 ms, comme dans les images blanches du GIF, recule d'un pixel et projette les étincelles cyan des images 69 à 76.
  - **Le joueur.** Il a 5 cœurs. Touché, il recule et clignote, invulnérable pendant 1,4 s. Sans cœur, il revient à l'entrée de l'arène et le combat recommence.
  - **Défaite du boss.** Il clignote en blanc, déclenche un flash puis disparaît. R ou Options relance tout.
- **Sons.** Ils sont synthétisés en Web Audio : grondement, crépitements, flash, sifflement des chutes, impacts, onde de choc, coup porté et coup reçu. Ils suivent le volume du haut-parleur.

Fichiers :
- `work/boss.py` produit `boss.png` et `boss.json` à partir du GIF ;
- `work/meteors.py` produit `meteors.png` et `meteors.json` ;
- `work/boss.js` gère le combat, les dessins et les sons ;
- les planches de contrôle sont `work/boss-planche.png` et `work/meteors-planche.png` ;
- `work/filmboss.py` et `work/filmcompare.py` refont les films ;
- `work/checkboss.py` entre dans `python verifier.py`, qui passe entièrement.

Le personnage, ses poses et ses commandes ne changent pas. À confirmer avec le joueur : le placement du boss et des corniches, la difficulté des motifs et le ressenti sur DualSense physique. Le portrait mobile est trop étroit pour voir le boss en entier.

## V56 · Pirouette au sabre suspendue

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=56) · [Rejouer la pirouette V55](../../versions/v55/index.html?sabre) · [Comparatif V54 et V55](../../output/comparatif-v55.mp4)

À la demande du joueur, la pirouette au sabre (V52 à V55) est retirée du jeu pour l'instant : elle ne montait toujours pas assez haut à son goût et restait difficile à lire. R3, L, le bouton tactile ↻ et l'attaque en vol (Carré, Rond, J ou O) ne déclenchent plus rien, comme avant la V52. L'indication « L / R3 Pirouette » et le bouton ↻ sont masqués. Les attaques au sol sont inchangées.

Rien n'est effacé : les six dessins restent dans Planches → Pirouette, `work/pirouette.py` (poses et arcs) et les réglages de trajectoire de `work/room.js` (SPIN_HOLD, SPIN_FLOAT, SPIN_GLIDE, bond à −470 px/s) sont conservés. Pour la réactiver, passer `SPIN_ON` à `true` dans `work/room.js`, retirer `style="display:none"` des deux lignes « spin » de `work/assemble.py` et reprendre le test `versions/v55/checkspiral.py`. `work/checkspiral.py` vérifie désormais la suspension. `python verifier.py` passe entièrement.

Pistes notées si la pirouette revient : un vrai bond plus haut (plus de 100 px), un dessin de face et de dos plutôt qu'un dessin retourné, et des arcs plus simples pour que le tour se lise d'un coup d'œil.

## V55 · Pirouette plus haute, plus couchée, plus aérienne

[Essayer](../../versions/v55/index.html?sabre) · [Comparer V54 et V55, caméra fixe, vitesse réelle et ralenti, deux sens](../../output/comparatif-v55.mp4) · [En jeu avec le son](../../output/sabre-v55.mp4) · [Archive V54](../../versions/v54/index.html)

Retour du joueur sur la V54 : pas assez ample, pas assez haut, trop vertical. Désormais :

- **Plus haut.** Le petit bond (R3 ou L) monte à environ 76 px au lieu de 32. L'armé se tient pendant la montée (300 ms au plus) et le coup part près du sommet.
- **Plus aérien.** Pendant la bascule et la plongée, la gravité s'allège (×0,45, puis ×0,7 pendant la vrille) : le personnage plane au sommet. La plongée file vers l'avant (jusqu'à 220 px/s), soit environ 36 px parcourus. Aucun élan vers le haut n'est ajouté en vol : ce n'est pas un double saut.
- **Couchée vers le sol.** Armé déjà incliné à 14°, genoux repliés ; bascule à 48° ; plongée tête la première à 96° (le buste dépasse l'horizontale), jambes filant en arrière et vers le haut ; vrille couchée dans l'axe de la plongée, de dos puis de face (82° puis 62°), avec un anneau perpendiculaire au corps autour de la taille ; garde encore penchée à 28°.
- **Arcs.** Chaque croissant tourne autour de l'épaule et s'arrête exactement à la pointe de la lame. La chevelure file le long du corps vers l'arrière.

Réglages dans `work/pirouette.py` (poses et arcs) et `work/room.js` (SPIN_HOLD, SPIN_FLOAT, SPIN_GLIDE, bond à −470 px/s). `work/checkspiral.py` vérifie la hauteur du bond, l'avancée de la plongée et l'absence de relance en plein saut. `python verifier.py` passe entièrement. Ressenti en mouvement et sur DualSense physique à confirmer.

## V54 · Pirouette au sabre redessinée sur la référence

[Essayer](../../versions/v54/index.html?sabre) · [Comparer V53 et V54, vitesse réelle et ralenti, deux sens](../../output/comparatif-v54.mp4) · [En jeu avec le son](../../output/sabre-v54.mp4) · [Archive V53](../../versions/v53/index.html)

Les six dessins suivent les quatre temps de la première ligne de la planche, retournés pour attaquer vers l'avant (la V53 tranchait vers l'arrière) :

- **Armé (80 ms).** Genou proche remonté, jambe éloignée tendue vers le bas, sabre levé au-dessus de la tête, lame pointée vers l'arrière et passant derrière la chevelure.
- **Bascule (40 ms).** Le buste part à 30° vers l'avant, la lame passe à la verticale au-dessus de la tête. Un croissant blanc part de l'arrière et passe au-dessus.
- **Plongée (64 ms).** Buste penché à 58°, regard vers le bas, genoux repliés, bras libre rejeté en arrière. Le grand croissant tranche en diagonale devant, du haut vers le bas.
- **Tour (42 + 48 ms).** Passage de dos (dessin retourné), bras ouverts, puis retour face à droite. Un anneau blanc horizontal à hauteur de taille ferme le tour.
- **Garde (90 ms).** Redressée, genou proche levé, sabre ramené contre la poitrine, pointe vers l'avant, avec une traîne horizontale qui s'efface.

Le corps passe par l'outil de dessin du salto arrière (`salto.draw`), avec les jambes de la réception validée (`feline.landing_leg`) et les visages et chevelures qu'il échantillonne dans les dessins d'origine. Le sabre est une lame blanche de deux pixels, longue de 25 (l'arme d'origine en fait une vingtaine), avec la garde sombre. Les arcs sont des croissants pleins du même blanc que l'attaque d'origine. Tout est réglé dans `work/pirouette.py` ; `work/spiral.py` (V53) est conservé dans `versions/v53`. Les commandes, la physique et la durée totale (364 ms) ne changent pas. `python verifier.py` passe entièrement. Ressenti en mouvement à taille réelle et sur DualSense physique à confirmer.

## V53 · Pirouette plongeante

[Essayer](https://raphgh31.github.io/SILLAGE-/?sabre&v=53) · [Comparer V52 et V53](../../output/comparatif-v53.mp4) · [En jeu avec le son](../../output/sabre-v53.mp4) · [Les deux sens et les sauts](../../output/pirouette-v53.mp4) · [Archive V52](../../versions/v52/index.html)

Au départ, la pointe de la botte repliée rejoint le genou de la jambe tendue. Pendant le premier arc blanc, le bassin remonte, le regard plonge et les épaules passent sous les hanches. Le dessin suivant amorce le redressement. Les six poses durent toujours 364 ms. R3 ou L pour le petit bond, Carré, Rond, J ou O en vol.

Retouches limitées aux trois premiers dessins de work/spiral.py. Les durées partagées entre le jeu et les planches dans work/room.js sont de 82, 68, 42, 55, 47 et 70 ms. Contrôler la lisibilité à taille réelle. La réception féline reste validée et les réveils de Fury restent en pause.

## V52 · Pirouette au sabre

[Essayer sur terrain plat](https://raphgh31.github.io/SILLAGE-/?sabre&v=52) · [Extrait avec le son du jeu](../../output/sabre-v52.mp4) · [Comparatif à vitesse réelle et au quart](../../output/pirouette-v52.mp4) · [Archive V51](../../versions/v51/index.html)

R3 (clic du stick droit), L ou ↻ lance la pirouette avec un petit bond. Dans un saut, Carré, Rond, J ou O déclenche aussi le geste sans déplacer le sommet du saut. Au sol ces commandes gardent les deux attaques d’origine. Planches → Pirouette donne accès aux six dessins. Valider d’abord le tour à distance et à vitesse réelle avec le joueur. La DualSense physique reste à confirmer.

Les gestes du réveil de Fury sont en pause et archivés en V51. Fury retrouve son activation de V50. La réception féline validée conserve les talons adoucis en V51. Le dash reste à reprendre plus tard.

La première ligne de la référence du joueur comporte quatre silhouettes principales. Deux dessins de liaison prolongent le tour. work/spiral.py reprend les têtes des poses 8, 11, 15 et 16, les profils de jambes de la réception et le blanc de l’index 11. Durées de 82, 56, 39, 55, 49 et 83 ms. Le son slash accompagne le premier blanc. work/room.js partage spinMS avec le lecteur. Le dash interrompt la rotation, les contacts de mur et de sol reprennent la priorité. work/checkspiral.py teste les entrées, les trajectoires et le lecteur. Pour refaire le film avec bruitages, lancer python work/filmspiral.py avec le serveur actif. Les scripts awakening.py et checkwake.py sont conservés hors du circuit de construction et des tests de cette version.

## V51 · Réveil de Fury

[Essayer sur terrain plat](https://raphgh31.github.io/SILLAGE-/?reveil&v=51) · [Film à vitesse réelle et au quart](../../output/reveil-v51.mp4) · [Salle grise](https://raphgh31.github.io/SILLAGE-/?v=51) · [Archive V50](../../versions/v50/index.html)

R2 ou U au repos, en pleine course ou en vol. Options ou R pour réinitialiser entre deux essais. La couleur, le son et la vitesse répondent immédiatement. Le cercle lumineux accompagne le déploiement des bras. Les 10 s d’activité et 30 s de recharge restent inchangées.

La réception féline V50 est validée. En V51, seuls les talons de ses bottes ont été adoucis. Pour la suite, faire valider le réveil de Fury à taille réelle et sur DualSense physique. Le dash reste à retravailler plus tard.

work/awakening.py conserve les jambes de la pose source et dessine le haut du corps. Les cellules suivent la planche féline, après une case libre. Les 37 images du repos sont suivies de 12 foulées × 11 phases et 23 poses de vol × 12 phases. wakePose dans work/room.js substitue uniquement le dessin affiché par work/paint.js. Les actions prioritaires reprennent immédiatement leur pose. work/checkwake.py vérifie R2 simulé dans les deux sens et les interruptions.

## V50 · Genou au sol et bottes redessinées

[Tester](https://raphgh31.github.io/SILLAGE-/?feline&v=50) · [Comparer V49 et V50](../../output/comparatif-v50.mp4) · [Film avec Fury](../../output/feline-v50.mp4) · [Archive V49](../../versions/v49/index.html)

Options ou R répète la chute. Au neutre, le genou arrière vient au sol, la cheville revient de deux pixels. Le dessin des cuisses, des mollets et des bottes est propre à la réception et à la relance (landing_leg dans work/feline.py). Le test work/checkfeline.py contrôle les quatre contacts pendant la pose basse. Les autres animations, le rythme et les commandes restent inchangés. Faire valider la silhouette à taille réelle. Le dash reste à reprendre plus tard.

## V49 · Réception féline plus ramassée

[Essayer](https://raphgh31.github.io/SILLAGE-/?feline&v=49) · [Film](../../output/feline-v49.mp4) · [Comparer V48 et V49](../../output/comparatif-v49.mp4) · [Archive V48](../../versions/v48/index.html)

Options ou R répète la chute. Vérifier surtout la silhouette à distance. Dans work/feline.py, la cheville arrière revient de cinq pixels au point bas, le genou se plie davantage et les jambes gardent plus de volume à l’appui. Les premières poses de chute sont conservées. Même durée, mêmes commandes, dash à retravailler plus tard.

## V48 · Réception féline

[Essayer la chute](https://raphgh31.github.io/SILLAGE-/?feline&v=48) · [Salle grise](https://raphgh31.github.io/SILLAGE-/?v=48) · [Film à vitesse réelle et au quart](../../output/feline-v48.mp4) · [Archive V47](../../versions/v47/index.html)

Options ou R répète la chute de 425 px dans la salle d’essai. Laisser le stick au neutre pour le retour en lévitation ou maintenir une direction pour repartir en sprint. R2 ou U pendant la chute active Fury. Première proposition à faire valider par le joueur. Le dash reste inchangé et sera retravaillé plus tard.

La vitesse verticale à l’impact doit atteindre 720 px/s. Les sauts ordinaires gardent leur réception. Les 55 poses de work/feline.py sont ajoutées à la planche d’impulsion après les deux séries de 76 poses. La préparation occupe les 65 derniers pixels. La sortie dure 37 intervalles de 1/60 s au neutre, 13 en course et 20 % de moins sous Fury. work/room.js conserve le mouvement physique et work/paint.js corrige l’appui entre les poses. work/checkfeline.py contrôle les deux sens et les interruptions avec une manette simulée.

## V47 · Réceptions de saut et course sur béton

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=47) · [Comparer deux sauts et huit pas, V46 puis V47 à 5 s](../../output/appuis-v47.wav) · [Rejouer la V46](../../versions/v46/index.html)

Les deux réceptions passent de 290 à 166 ms. Un premier contact de semelle sur béton est suivi d’un appui plus discret après 23 ou 26 ms. Le grave conserve le poids de la chute. La vitesse verticale module toujours l’intensité du contact. Le même son accompagne la fin du franchissement à volume réduit.

Les quatre prises de course conservent leur durée et leur niveau de référence, avec un peu moins de cuir. Les 15 autres sons sont inchangés. Voir [les prises et les crédits](../../work/audio/credits.md) et le script de mixage `work/audio/mix.py`.

## V46 · Pas sur sol dur

[Jouer](../../versions/v46/index.html) · [Comparer les pas de la V45 puis de la V46](../../output/pas-v46.wav) · [Rejouer la V45](../../versions/v45/index.html)

Seuls les quatre pas au sol changent. La semelle sur béton remplace le froissement de tissu. Une couche de cuir adoucit le contact. Chaque prise dure 132 ms au lieu de 214 ms. Le niveau moyen de la course reste proche de celui de la V45. Les 17 autres sons de la banque PCM, le réglage de volume et les déclenchements sont conservés.

Le comparatif utilise le moteur Web Audio de chaque version avec la même cadence et le volume par défaut. La V46 commence à 4 secondes. Voir les [crédits des enregistrements et les adaptations](../../work/audio/credits.md).

## V45 · Bruitages de mouvement

[Jouer](../../versions/v45/index.html) · [Voir et entendre le parcours](../../output/son-v45.mp4) · [Écouter le mix seul](../../output/bruitages-v45.wav) · [Rejouer la V44](../../versions/v44/index.html)

Survoler le haut-parleur pour régler le volume des bruitages (65 % par défaut). Le clic coupe ou rétablit le son. Le navigateur mémorise le volume et la sourdine si le stockage local est disponible. Si le navigateur bloque le son à la manette, cliquer une fois dans la salle ou utiliser le clavier.

Quatre appuis de tissu et de cuir alternent au sol. Le mur a quatre prises distinctes. La réception dépend de la vitesse verticale juste avant le contact. Un intervalle de 140 ms évite de doubler un appui rapproché avec un son de course. Le saut, les mains, le freinage, le dash, la glissade, les attaques et le déclenchement de Fury ont été traités sans boucle continue. Aucun réglage de mouvement de la V44 ne change.

Les [prises CC0 et les instructions de mixage](../../work/audio/credits.md) accompagnent la banque PCM dans `work/audio/`. `work/sound.js` joue les échantillons par Web Audio. `work/room.js` déclenche les contacts. `python verifier.py` contrôle également le rendu audio dans Chromium, le volume, la coupure du son et les principaux événements. Définir EXPORT_AUDIO avec un chemin WAV absolu pour exporter les douze secondes du test.

## V44 · Un dash plus simple, naturel et reconnaissable

[Jouer](../../versions/v44/index.html) · [Comparer V43 et V44 à vitesse réelle et au ralenti, dans les deux sens, au sol, en vol et sous Fury](../../output/dash-v44.mp4) · [Rejouer la V43](../../versions/v43/index.html)

Le dash devient une foulée explosive, sur le modèle de la course dessinée à la main. La V43 couchait le buste à l'horizontale, bras tendu vers l'avant, jambes écartées, et empilait quatre effets. Désormais :

- **Départ ramassé (0 à 9).** Les genoux plient, le bassin descend de 13 px et les bras se chargent vers l'arrière. En vol, les deux genoux remontent sous le buste.
- **Poussée (9 à 23).** La jambe d'appui se tend vers l'arrière, pied fixé au sol comme en V43. Le genou avant monte.
- **Glisse tenue (23 à 44).** Buste penché à 56°, bassin bas, jambe arrière tendue presque à l'horizontale, genou avant haut, poing avant serré, bras arrière tiré. La cape part à l'horizontale à hauteur d'épaule, comme dans la course, et les cheveux filent droit derrière. Un léger flottement de la cape et des mèches à l'image 33 évite la pose figée.
- **Freinage (44 à 76).** Le buste se redresse, le pied avant se plante sur les 12 derniers pixels (inchangé) et les bras reviennent. En vol, la fin rejoint la pose de saut selon la vitesse de chute, comme avant.
- **Effets.** Il reste deux signatures : la poussière au départ et au freinage du dash au sol, et des rémanences unies, une toutes les 7 images de la glisse (16 à 44), qui pâlissent en 130 ms. Les croissants d'air, les lignes de souffle et les traînées de vitesse sont retirés.

La durée (317 ms), la trajectoire, la distance (144 px, 164 px sous Fury), les commandes et la physique ne changent pas. Les 8 poses clés de `work/impulse.py` donnent toujours 76 poses au sol et 76 en vol. `python verifier.py` passe entièrement. `work/filmdash.py` filme le dash pas à pas pour la comparaison. Le ressenti sur DualSense physique reste à confirmer.

## V43 · Dash au sol et en vol

[Jouer](../../versions/v43/index.html) · [Voir le dash à vitesse réelle et au ralenti](../../output/dash-v43.mp4) · [Rejouer la V42](../../versions/v42/index.html)

L2, I ou le bouton tactile » déclenche un dash dans la direction du stick ou celle du regard au neutre. Maintenir une direction pour repartir en course. Le saut interrompt le dash au sol. En franchissant un bord pendant le dash, le personnage poursuit le mouvement en vol et récupère sa charge à l’atterrissage. Une pression maintenue ne relance pas le dash. Le dash ne confère pas d’invulnérabilité.

Au sol, l’appui arrière charge la poussée. La jambe avant absorbe le freinage sur les 12 derniers pixels. Un dash sans interruption au neutre dure 317 ms pour environ 144 px, ou 164 px sous Fury. Le dash aérien conserve la gravité et le freinage de chute de la V42. Nacre, les trois Fury, les appuis muraux et la suspension des saltos sont conservés.

Le lecteur P sépare Dash au sol et Dash en vol, 76 poses chacun. Les angles et les appuis sont dans `work/impulse.py`, les trajectoires dans `work/room.js`, les croissants d’air, poussières, lignes et trois rémanences dans `work/paint.js`. Les contrôles dans `work/checkair.py` complètent `python verifier.py`. Essai sur DualSense physique à confirmer.

## V42 · Nacre, trois Fury et impulsion aérienne

[Jouer](../../versions/v42/index.html) · [Comparer les Fury](https://raphgh31.github.io/SILLAGE-/?furies) · [Voir le geste](../../output/impulsion-v42.mp4) · [Rejouer la V41](../../versions/v41/index.html?mur)

Nacre et Pétrole est la tenue choisie. La cape conserve ses teintes sous Fury avec un reflet d’un pixel au bord. Marée (turquoise) est la proposition active par défaut. Solstice (or) et Boréale (lilas) restent jouables via `?fury=2` et `?fury=3`. Les effets suivent la pose et la direction. Le nuancier antérieur reste disponible dans `?nuancier`. R2 ou U active Fury pendant 10 s avec 30 s de recharge.

En vol, presser L2 ou I, ou toucher » sur mobile. Le stick choisit le sens au départ, avec la direction du regard au neutre. Une impulsion par passage en l’air, récupérée au sol. Elle fonctionne aussi sans Fury. La chute ralentit sans inversion de la vitesse verticale. L’impulsion s’interrompt au contact et ne remplace ni le rebond ni la prise du rebord. Les saltos restent suspendus.

Les 11 clés de `work/impulse.py` donnent 76 poses dans Planches → Impulsion. Le jeu adapte la fin du geste à la vitesse de chute. `work/room.js` pilote la physique, `work/paint.js` le souffle et la lumière, `work/looks.js` le comparateur. `python verifier.py` inclut les essais L2 simulés et les contrôles de collision de `work/checkair.py`. Ressenti à confirmer sur DualSense physique.

## V41 · Raccord naturel avec la course murale

[Essayer face au mur](../../versions/v41/index.html?mur) · [Comparer V40 et V41 à vitesse réelle et au ralenti, dans les deux sens](../../output/appui-v41.mp4) · [Rejouer la V40](../../versions/v40/index.html?mur)

Seule la fin du saut sous Fury change, pour rejoindre sans à-coup la première foulée verticale (pose 327). Jusqu’ici, la dernière pose du saut et la première pose murale ne concordaient pas : les bras s’inversaient d’une image à l’autre, la cape large devenait d’un coup une bande étroite et le buste se redressait par saccade. Désormais :

- **Les bras.** Après l’appui, la paume tire vers le bas et le bras arrière passe derrière la hanche au lieu de remonter au-dessus de la tête. Le bras avant monte devant le visage, comme dans la course murale.
- **Le buste et la jambe libre.** Le buste se redresse jusqu’à environ 37° en arrière, ce qui correspond à la course murale. La jambe libre pend, genou vers la paroi.
- **La cape.** Elle se resserre et s’allonge progressivement à partir de la 86e image, jusqu’à la bande étroite de la course murale.
- **Les cheveux.** À l’impact, ils se soulèvent brièvement sous l’effet de l’inertie, puis retombent le long du dos.

Les poses clés 64 à 112 de `work/approach.py` ont été réajustées en comparant pixel par pixel la dernière image du saut à la pose 327. Le drapé de la cape passe par un paramètre facultatif `drape` de `work/salto.py`. Sa valeur par défaut laisse les 37 dessins du salto identiques. Le minutage (467 ms), la trajectoire, la paume fixée de 60 à 92 et la botte fixée dès 65 ne changent pas, et `python verifier.py` passe entièrement. À confirmer sur DualSense physique.

## V40 · Saut, réception sur la paume et sprint

[Essayer face au mur](../../versions/v40/index.html?mur) · [Comparer six tenues](../../output/index.html?nuancier) · [Voir le mouvement à vitesse réelle et au ralenti](../../output/appui-v40.mp4) · [Rejouer la V39](../../versions/v39/index.html?mur)

Activer Fury avec R2 ou U et maintenir la direction du mur à fond avec au moins 86 px de piste. La dernière foulée se plie pendant 75 ms. Le saut de 175 ms atteint son sommet avant le contact. La paume se fixe, le coude plie sous le poids, puis la botte prend le relais et le buste se redresse. Le sprint vertical commence à 467 ms. Un saut demandé pendant le vol déclenche le rebond dès le contact. Les deux saltos restent suspendus. Fury dure 10 s et se recharge en 30 s.

Les 19 poses clés de `work/approach.py` donnent 112 images à 240 Hz. La montée physique de 48 px est gérée dans `work/room.js`. Les contrôles de `work/checkclimb.py` suivent aussi la paume et la botte sur la feuille de sprites. À confirmer sur DualSense physique.

La V39 reste la tenue par défaut en attendant le choix du joueur. Les liens `?mur&palette=1` à `?mur&palette=6` essaient dans l’ordre Nacre et Pétrole, Abricot et Indigo, Glycine et Aubergine, Cuivre et Encre, Glacier et Prune, Minuit et Safran. Les six variantes ne modifient ni les pixels source ni la palette active de Fury.

## V39 · Or miel et corail

[Essayer face au mur](../../versions/v39/index.html?mur) · [Comparer à la V38](../../versions/v38/index.html?mur)

La palette de base reprend les tons de Fury en plus sourd, sans particules. La cape passe au corail, les cheveux à l’or miel, les bottes au brun prune. Les 16 couleurs du sprite sont adaptées dans `work/paint.js`. Les dessins et la transparence des 331 poses de référence sont conservés. Le lecteur Source et les exports d’origine gardent leurs couleurs de référence. R2 ou U éclaircit les tons et déclenche les filaments et les braises. Durée de 10 s et recharge de 30 s. Les deux saltos restent suspendus.

Sous Fury, maintenir le stick à fond vers un mur haut avec au moins 86 px de piste. Le saut commence à environ 72 px du contact et fait gagner 60 px. Les 17 clés de `work/approach.py` pilotent le bassin, les deux jambes, le buste et le mouvement des cheveux et de la cape. `work/build.py` ajoute une feuille distincte de 64 poses à la version autonome. Le lecteur P les présente dans Course murale avant la première foulée verticale.

La botte prend appui après 44 pas à 240 Hz (183 ms) puis reste fixe pendant les 20 derniers pas (83 ms). Avant le contact, relâcher interrompt le saut et une demande de rebond est mémorisée. Dès le contact, relâcher donne une prise et sauter déclenche le rebond. Le premier déplacement depuis le repos compte pour l’élan des deux côtés. Vérifier la réaction et le ressenti sur DualSense physique.

## V38 · Fury et premier appui

[Essayer face au mur](../../versions/v38/index.html?mur) · [Comparer à la V37](../../versions/v37/index.html?mur)

Appuyer sur R2 ou U et maintenir à fond vers la droite. Options ou R pour recommencer. Fury est prête au départ, dure 10 s puis se recharge en 30 s. La vitesse passe de 316 à 395 px/s. Les cheveux dorés, la cape corail, les deux filets lumineux et les braises disparaissent à la fin de Fury. Le rendu applique la palette à la volée dans `work/paint.js`. Les 331 cellules originales sont intactes.

Avec 86 px de piste au minimum, le saut d’allègement commence à 64 px du contact et monte de 46 px en 225 ms. Dans `work/room.js`, `hopFrames` combine la poussée, le genou relevé et le premier appui. La rotation démarre après la poussée. Relâcher avant le contact interrompt la montée. Un saut demandé pendant le raccord déclenche un rebond au contact.

Les saltos avant et arrière sont suspendus. Les planches restent disponibles avec P et les deux mouvements sont jouables en V37. Les essais de régression réactivent uniquement les séquences archivées dans leur navigateur de test.

## V37 · Du sol au mur sous Fury

[Départ face au mur](../../versions/v37/index.html?mur) · [Comparer avec la V36](../../versions/v36/index.html?mur)

Activer Fury avec R2 ou U et maintenir à fond vers la droite. Options ou R pour recommencer. Le petit saut démarre à environ 40 px du point de contact et monte de 26 px en 150 ms. Il faut toujours 86 px de piste au total. Le corps pivote autour du bassin pendant la foulée, puis reprend le cycle mural à la même phase. Un saut demandé pendant le raccord déclenche un rebond au contact. Relâcher avant le contact interrompt la montée.

## V36 · Fury

Appuyer une fois sur R2, U ou le bouton Fury. La jauge orange indique les 10 secondes actives et la jauge grise se remplit pendant les 12 secondes de recharge. La vitesse maximale passe de 316 à 395 px/s. Le saut en course gagne 25 % de portée à pleine vitesse sur terrain libre et les franchissements sont accélérés. La voltige sur les petites marches reste disponible hors Fury.

Seule Fury débloque la course verticale. Maintenir à fond vers un mur haut après 86 px d’élan au sol. Les poses 319 à 330 reprennent les poses 26 à 37 pivotées d’un quart de tour dans `work/wallrun.py`. Le cycle continue depuis la foulée au sol. Relâcher pour s’accrocher ou sauter pour rebondir. La montée se termine par un franchissement si le rebord est libre ou une prise murale sous un plafond ou à la fin de Fury. Les réglages sont dans `work/room.js`.

[Essayer Fury face au mur](../../output/index.html?mur) · [V35](../../versions/v35/index.html)

## V35 · Course murale

Maintenir la direction vers un grand mur après 86 px de course rapide au sol. Deux appuis font gagner 72 px en 420 ms. Les 30 poses de `work/wallrun.py` occupent les cellules 319 à 348. La paroi doit mesurer au moins 114 px et le passage doit être libre. Il faut reprendre de l’élan au sol pour recommencer.

Relâcher le stick pour s’accrocher, pousser vers le vide pour lâcher ou sauter pour rebondir pendant la montée. Si le rebord est à portée, le personnage se hisse. Sur le terrain d’essai, maintenir à droite à fond dès le départ. Options ou R pour réessayer.

[Terrain face au mur](../../output/index.html?mur) · [V34](../../versions/v34/index.html)

## V34 · Réception du salto arrière

Les poses 54 à 56 préparent le bras. Les 12 dessins de réception (57 à 68) de LAND dans `work/backflip.py` abaissent le genou arrière et plantent la main devant la botte. Les doigts restent au point (83, 93) sur les poses 60 à 63. Deux éclats de poussière accompagnent le contact. La réception garde ses 210 ms, la course peut reprendre après 50 ms et la riposte dès le premier contact.

[Terrain dégagé](../../output/index.html?salto) · [Comparer les réceptions](../../output/salto-v34.html) · [V33](../../versions/v33/index.html)

## V33 · Regard et jambes du salto arrière

Les poses 11 à 61 évoluent. La tête pivote vers l’arrière avant les épaules, puis revient vers la réception. Les deux jambes s’affinent et se rapprochent en flexion au sommet et à la descente. Les courbes LOOK et LINES de `work/backflip.py` pilotent ces changements. Le rythme, la trajectoire et les commandes de la V32 sont conservés.

[Terrain dégagé](../../output/index.html?salto) · [Comparateur en gros plan](../../output/salto-v33.html) · [V32](../../versions/v32/index.html)

## V32 · Préparation et vol du salto arrière

Les 68 dessins (251 à 318) de `work/backflip.py` comprennent 14 poses de préparation, 42 en vol et 12 à la réception. La flexion commence dès la pression de L2 ou I. Décollage à 240 ms, sommet à 650 ms, contact à 1 060 ms, fin à 1 270 ms. La hauteur de 120 px, le recul maximal de 208 px et la fenêtre d’esquive de 60 à 420 ms sont conservés. Une attaque anticipée de 100 ms repart au contact.

[Terrain dégagé](../../output/index.html?salto) · [Comparateur avec boucle de décollage](../../output/salto-v32.html) · [V31](../../versions/v31/index.html)

## V31 · Amplitude du salto arrière

Les 40 dessins de la V30 sont conservés. Le salto monte de 120 px avec un recul maximal de 208 px, réduit à proximité des obstacles. Départ à 100 ms, sommet à 420 ms, contact à 740 ms et fin à 890 ms. La fenêtre d’esquive reste de 60 à 420 ms.

[Essayer sur la ligne droite](../../output/index.html?salto) avec L2 ou I. Options ou R replace le personnage à 790 px dans ce mode. [Comparer à la V30](../../output/salto-v31.html) ou [rejouer la V30](../../versions/v30/index.html).

## V30 · Salto arrière plus aérien

Les dessins de la V29 sont identiques. Les 40 poses durent 830 ms. Décollage à 100 ms, sommet à 390 ms et contact à 680 ms. La parabole monte de 64 px sur un recul maximal de 112 px. Les poses en vol durent de 18 à 27 ms avec le maximum au sommet. Dans `work/backflip.py`, TIMES pilote les dessins et PLAY pilote la lecture. La fenêtre d’esquive reste de 60 à 420 ms. La riposte se prépare dans les 100 ms avant le contact.

[Comparer les deux rythmes](../../output/salto-v30.html) ou [rejouer la V29](../../versions/v29/index.html).

## V29 · Fin du salto arrière

Les poses 1 à 14 de la V28 restent identiques. Les poses 15 à 40 (atlas 265 à 290) décalent les flexions des deux genoux, ouvrent les bras et amènent le pied arrière au sol avant le pied libre. Le bassin descend sur cet appui puis remonte vers la lévitation. Les 680 ms, la trajectoire, les commandes et la riposte de la V28 sont conservées.

[Comparer les deux versions](../../output/salto-v29.html) avec « Dès la pose 13 » ou [rejouer la V28](../../versions/v28/index.html).

## V28 · Salto arrière en trois temps

Les 40 poses 251 à 290 forment une esquive de 680 ms. Les bras partent en arrière pendant la flexion, puis un genou se lève et la jambe d’appui finit la poussée. La rotation ralentit au sommet puis accélère avant la réception. La trajectoire reste parabolique sur 54 px de hauteur et 112 px de recul maximal. Décollage à 100 ms, sommet à 320 ms, contact à 540 ms. Fenêtre d’esquive de 60 à 420 ms. L2 ou I au sol.

[Comparateur synchronisé](../../output/salto-v28.html) généré par `work/compare27.py` depuis les atlas. [V27 jouable](../../versions/v27/index.html).

## V27 · Ligne des jambes du salto arrière

Les 34 poses 251 à 284 utilisent des jambes de 30,5 pixels entre la hanche et la cheville (28 en V26). Les genoux se plient en décalé, les pointes suivent les tibias, les bottes sont affinées et une mèche se détache. Les angles des jambes et les appuis sont réglés dans `work/backflip.py`, les contours dans `work/salto.py`. Les commandes, la durée de 680 ms, la trajectoire et la fenêtre d’esquive restent identiques.

[Comparer les deux mouvements](../../output/salto-v27.html) ou [rejouer la V26](../../versions/v26/index.html). Pour recréer le comparateur avec l’atlas de la V27, lancer `python compare27.py` dans `work`.

## V26 · Esquive arrière

Au sol, presser L2 seul, I ou le bouton tactile d’esquive. L’orientation est conservée. En terrain dégagé, le recul atteint 112 px et le bassin monte d’environ 54 px. La distance diminue devant un obstacle. Le départ est refusé sous un plafond trop bas ou avec moins de 12 px de recul. Une sortie de plateforme se prolonge en chute.

Les 34 poses de `work/backflip.py` (251 à 284) durent 680 ms. Impulsion à 60 ms, réception à 540 ms. Une attaque pressée dans les 100 ms avant le contact repart dès la réception. La fonction `evading()` expose la fenêtre de 60 à 420 ms au futur système de combat. La salle ne contient pas encore d’ennemi. Le salto avant est inchangé. Le lecteur P ouvre le mouvement sur la pose affichée.

La V25 est conservée dans `versions/v25`. Les contrôles de `work/checkback.py` comparent les 251 premières cellules et vérifient les deux orientations de 30 à 240 Hz.

## Historique des versions

Jouer dans `output/index.html`. La salle validée, la V1, la V2, la V3, la V4, la V5, la V6, la V7, la V8, la V9, la V10, la V11, la V12, la V13, la V14, la V15, la V16, la V17, la V18, la V19, la V20, la V21, la V22, la V23, la V24, la V25, la V26, la V27, la V28, la V29, la V30, la V31, la V32, la V33, la V34, la V35, la V36, la V37, la V38, la V39, la V40 et les versions suivantes jusqu’à la V60 restent jouables dans les sous-dossiers de `versions`.

- V25 · Le saut de chat (voltige) reste automatique en course sur les marches de 56 px. Sur un rebord haut atteint de justesse, pousser vers la paroi déclenche la suspension à deux mains. Les 24 poses de work/mantle.py (227 à 250) durent 464 ms. Le personnage se redresse à 34 px du bord. Le mode ?essai place une plateforme haute à droite du départ.
- V24 · Inverser le stick après au moins 75 ms de course. Un passage au neutre de 55 ms maximum est toléré. Le virage glissé de work/turn.py comporte 12 poses (215 à 226) sur 210 ms. La direction change immédiatement et le saut ou la glissade peuvent interrompre le pivot.
- V23 · Après une chute ou un rebond, maintenir le stick vers la paroi lorsque les mains arrivent au rebord. La voltige démarre à la neuvième pose si le dessus est libre. Au neutre, la prise reste disponible pendant 1,4 s. Sauter permet de rebondir.
- V22 · Maintenir la direction vers les marches de droite. En course à 52 px ou moins du bord, la voltige prend la priorité sur le saut ordinaire pour une marche de 56 px de haut, large d’au moins 70 px et dégagée. Les 24 poses (191 à 214) de `work/vault.py` durent 466 ms. Les doigts restent au coin pendant les poses 6 à 15 (222 ms). Le bassin suit la trajectoire TRACK, le rendu recale la paume pendant la poussée. Maintenir pour repartir en course ou relâcher pour s’arrêter en haut. L’anticipation du saut suivant dure 75 ms. Les rebonds sur les grands murs restent inchangés.
- V21 · Le salto remplace visuellement le saut ordinaire avec une probabilité indépendante de 25 % à chaque départ, y compris pendant le délai de grâce au bord. La course utilise ses six poses d’entrée. Le saut classique et le salto partagent la même impulsion, la même gravité, la direction et la réception. Le double saut est retiré. Les rebonds muraux et l’anticipation de réception restent disponibles.
- V20 · Les 31 dessins du salto et les 6 départs en course conservent la courbe de la V19 avec une masse centrale affinée. Deux mèches de longueurs différentes se détachent selon la rotation et la courbure. La palette, le minutage et la physique restent identiques.
- V19 · La rotation du salto utilise 18 poses clés et 13 dessins intermédiaires calculés avant la rastérisation. Le bras ramène les jambes, les genoux se replient puis se déplient en décalé. Pour un saut en course, les dessins 185 à 190 remplacent les six premiers. Les deux séquences se rejoignent au dessin 160. La sortie accélère légèrement lors d’une chute précoce. La trajectoire reste celle de la V18.
- V18 · Sur les 18 poses du salto, une seule mèche arrondie suit la rotation avec un retard progressif. Les paramètres FLOW de `work/salto.py` pilotent la courbure et la longueur, en conservant les deux roses de la V17. Durées et physique inchangées.
- `work/salto.py` définit 31 poses (154 à 184) sur 550 ms, avec le visage de la pose 30, des articulations et des courbes de cape et de cheveux propres au tour. La rotation garde son sens initial pendant les corrections au stick. P ouvre le lecteur sur la pose courante. L’ouverture des jambes est anticipée si la plateforme approche.
- Saut vertical depuis le repos, avec Triangle ou L1. Les poses 4 à 10 de la V2 ont été retirées selon la numérotation du lecteur. Les 3 premières puis les poses 11 à 24 sont conservées au pixel près. Les 11 poses en vol occupent les indices 113 à 123 de l’atlas et les 6 poses de réception les indices 124 à 129. La réception reste interruptible pendant ses 160 ms.
- Saut en course à 316 px/s. Les 12 dessins restent identiques. Les poses 3 à 7 du lecteur occupent 198 ms sur 828 ms pour un saut long de référence. Les poses plus ramassées gagnent du temps avant et après l’extension. Les rebonds muraux gardent les 12 poses et le rythme uniforme de la salle validée.
- Les durées de référence dans `work/vertical.py` et `work/publish.py` alimentent le lecteur, la planche et le jeu. En jeu, la vitesse verticale détermine la progression. Appuyer sur P en vol ouvre le lecteur sur l’image affichée.
- Le choix du saut est figé au départ. Depuis le repos, direction et saut simultanés donnent le saut vertical. Pour le saut en course, engager la course avant de sauter.

- Le stick gauche a une zone morte de 15 %. Au-delà, la vitesse augmente progressivement de 246,5 à 316 px/s et la cadence suit la distance parcourue. À vitesse intermédiaire, le saut garde ses 12 dessins et passe moins de temps en extension. À fond, le rythme de la V3 est conservé.
- Dès le contact, le personnage regarde vers le prochain saut. Les poses 130 à 136 amortissent l’appui sur deux pixels. La paume mesure trois pixels de large et les doigts restent contre la paroi. La V15 adopte la cape 59 « Deux pans » du comparateur `etudes/capes-references` (commit `fb23fd0`). Le dessin dans `work/follow.py` garde la mèche au premier plan et les deux pans devant la jambe. La V16 ajoute un pixel en haut de la chevelure, un au niveau du cou et un en largeur côté bras libre. La pose au maintien mesure 36 × 50 pixels. Les deux pans sont allongés de deux pixels. La palette murale de `work/hover.py` éclaircit davantage le tissu que le trait de séparation. Au maintien, les deux pans se décalent d’un pixel sur 12 temps de 100 ms (137 puis 143 à 153). Le pan court atteint son déplacement maximal deux images avant le pan long. La prise conserve les 7 poses de 48 ms. La jambe conserve la variante n° 5 de la deuxième planche d’essai, dérivée de la pose de course 30 en miroir. Garder la cuisse beige uniforme, le petit espace au pli du genou et la botte affinée. La cuisse rejoint la hanche sous la cape et le pied est réorienté vers le mur. Les anciens dessins 107 à 112 restent archivés hors de la séquence. Le corps reste stable pendant la prise.
- L’appui au sol dépend des pieds (6 px de chaque côté), la prise murale de la présence du mur entre la paume et le pied. Le personnage reste immobile 1,4 s au maximum. Il peut rebondir ou lâcher plus tôt en poussant vers le vide. La chute utilise les poses compactes et la paroi lâchée ne peut pas être reprise avant un rebond ou un atterrissage. Le saut peut être anticipé de 75 ms ou déclenché dans les 62,5 ms après le bord et les 50 ms après la perte du mur.
- Une pression donne un seul coup de 960 ms, avec cinq poses de retour (138 à 142). Une seconde pression dans les 760 premières ms enchaîne les deux coups. Maintenir le bouton ne répète pas la frappe.

## Prochaine étape · Personnage et animations

- Préserver les 251 dessins de la V25 comme référence. Le repère Git `v25` identifie cette version. La V24 reste jouable dans `versions/v24/index.html`. Conserver les changements de chaque étape dans Git.
- Pour chaque retouche de pose, partir du dessin d’origine le plus proche. Contrôler la silhouette à la taille du jeu, puis en gros plan sans interpolation. Présenter les variantes numérotées sur une seule planche pour faciliter le choix.
- Vérifier les deux orientations, le contact des mains et des pieds, les raccords de la cape et des cheveux, puis la transition vers la pose suivante. Conserver la prise fixe, la jambe de la V8 et la cape 59 de la V16 sans autre demande.
- Garder un jeu prêt à lancer après chaque modification. Reconstruire les exports depuis les sources, tester et vérifier les différences avant de valider la version suivante.

## Commencer

1. Ouvrir la branche `main` du [dépôt privé Raphgh31/SILLAGE-](https://github.com/Raphgh31/SILLAGE-). Pour jouer tout de suite, ouvrir `output/index.html` dans Chrome ou Edge. Les graphismes et les planches sont intégrés au fichier.
2. Pour travailler avec la manette, servir le dossier `output` depuis la racine du projet avec `python -m http.server 3000 --directory output`. Ouvrir http://localhost:3000/ et appuyer sur un bouton de la manette, onglet actif. En environnement Cloud, utiliser l’aperçu du port 3000 de la nouvelle session.
3. Lire `work/lire.txt` pour retrouver le découpage des vidéos et les timings. Voir `references/Salle-grise.png` pour contrôler l’apparence au départ. Le bouton Planches ou la touche P ouvre le lecteur image par image.

## Direction et décisions validées

Le joueur cherche une sensation de vitesse immédiate, des appuis lisibles et un mouvement fluide, même pendant les transitions. Conserver la silhouette fine, sportive et élancée, les proportions et les détails des dessins d’origine avec la palette de la V39. Le personnage est environ 22 % plus petit à l’écran que dans le premier décor. Le fond actuel reste volontairement gris avec uniquement des murs et des blocs pour observer le mouvement.

- À gauche du départ, passer sous le bloc puis sauter contre le mur. Appuyer à chaque contact pour alterner les rebonds, même avec le stick au neutre. À droite, deux marches, une ligne droite, un passage bas, une deuxième ascension et des plateformes en hauteur. Si la glissade finit sous le passage, continuer à avancer pour sortir.
- Le repos debout a été écarté. La pose de référence correspond à la pose 8 de l’atlas, indices à partir de zéro. Lévitation très basse sur 2,4 s, à environ 6 à 11 pixels du sol dans les coordonnées du jeu. Main droite et avant-bras solidaires. Conserver le léger flottement des mèches, du vêtement et des jambes.
- Course analogique jusqu’à 316 pixels du jeu par seconde, boucle de 12 poses de 40 ms. Ne pas désynchroniser la foulée et le déplacement. Glissade proportionnelle à l’appui, entre 0,48 et 1,2 s, redressement compris. Double attaque de 26 poses en 1,04 s.
- Les 12 poses de saut en course et les 19 poses d’appui mural sont des adaptations créées pour la salle. Le saut varie selon la durée d’appui. La marche reste une piste pour plus tard. Attendre la prochaine demande avant de choisir la suite.
- Le décor au coucher du soleil est conservé dans `work/sunset/index.html` avec ses calques. C’est une ancienne version jouable. La salle grise contient les commandes et les mécaniques les plus récentes.

| Action | DualSense | Clavier |
| --- | --- | --- |
| Courir | Stick gauche ou croix directionnelle | ← → ou Q D |
| Fury | R2 | U |
| Course murale sous Fury | Maintenir le stick à fond vers le mur avec élan | Maintenir ← ou → avec élan |
| Voltige | Maintenir le stick vers la marche | Maintenir la direction vers la marche |
| Saut et rebond | Triangle ou L1 | Espace ou ↑ |
| Attaque et enchaînement | Carré ou Rond | J ou O |
| Glissade | Croix ou R1 maintenu | K ou Maj |
| Revenir au départ | Options | R |

Le jeu comprend des commandes tactiles. Les essais ont couvert le clavier, le tactile émulé et une manette simulée. La sensation sur DualSense physique reste à confirmer par le joueur.

## Sources graphiques

Les deux MOV fournis par le joueur sont inclus dans `references`. Le premier, `01-original.mov`, contient 594 images à 24 i/s au ralenti ×0,1. Le second, `02-arcs.mov`, fournit le cadrage large qui complète les arcs blancs des attaques. Le jeu utilise des poses de 40 ms pour retrouver la vitesse naturelle. Le lecteur Source conserve le minutage original et permet la lecture ×10. La compression vidéo limite l’exactitude des couleurs retrouvées.

`work/atlas.png` contient 331 cellules utilisées ou conservées, indexées de 0 à 330, sur 7 colonnes de 160 × 112. L’ancrage est (66, 94). `work/data.json` donne les séquences. `output/Planches.zip` regroupe les poses PNG, les planches et la correspondance avec les images du film. `work/baseline` contient les 63 poses de base et les données de reconstruction. Garder les pixels nets et le lissage désactivé.

Les 40 PNG du second cadrage sont dans `output/arcs`. Pour retrouver les 594 PNG HD du premier cadrage et activer les liens HD du serveur, exécuter `python restaurer_hd.py` depuis la racine avec FFmpeg et Pillow installés. Prévoir environ 520 Mo d’espace libre pour `output/hd` et `output/Images.zip`. Ce traitement est facultatif pour jouer ou modifier le jeu.

## Modifier puis tester

Le jeu utilise JavaScript et Canvas 2D. Pour reconstruire, utiliser Python 3 avec les dépendances de `requirements.txt`. Aucune compilation n’est nécessaire pour ouvrir la version fournie.

- `work/room.js` règle la géométrie, les collisions, la physique, les états, les changements de pose et la caméra. Le sol est à y = 0, les valeurs négatives vont vers le haut. Simulation par pas de 1/240 s au maximum.
- `work/paint.js` dessine la salle et le personnage. `work/room.css` règle l’interface. `work/assemble.py` reprend le modèle `work/sunset/game.html` et applique les changements de commandes, d’interface et de galerie. Toute modification directe de `work/game.html` ou de `output/index.html` sera écrasée lors de la reconstruction.
- `work/hover.py` anime le repos. `work/air.py` définit le saut et l’impact mural. `work/follow.py` produit l’appui mural direct et le retour du premier coup. `work/publish.py` produit le maintien de glissade, l’atlas et les exports. `work/plate.py` dessine la planche et `work/build.py` intègre les ressources dans le HTML.
- À la racine, lancer `python -m pip install -r requirements.txt` si nécessaire. Puis `python reconstruire.py` pour les modifications du jeu, ou `python reconstruire.py --animations` pour régénérer aussi les sprites et les planches.
- Pour tous les essais sous Linux, utiliser `python verifier.py` après installation de Playwright et Chromium. Pour lancer les tests individuellement, servir cette copie sur le port 3000, installer Playwright pour Python et disposer de Chromium dans `/usr/bin/chromium`. Depuis `work`, lancer `python roomtest.py` puis `python checksroom.py` et `python checkv4.py`. Pour comparer les trajectoires des neuf scénarios et les 113 poses à la référence, lancer aussi `python checkjump.py ../versions/salle-validee/index.html ../versions/salle-validee/atlas.png`. Vérifier notamment les deux montées, les glissades courtes et longues, les arcs blancs, la stabilité de la main et le retour au départ.

Pour reprendre dans une autre conversation, donner accès au dépôt, sélectionner la branche `main` et compléter le texte de `MESSAGE.txt` avec la prochaine demande. Une copie Git autonome se restaure avec `git clone Sillage.bundle Sillage`.
