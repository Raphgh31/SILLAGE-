# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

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

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=60) · [Combat du Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=60) · [Duel du Bretteur](https://raphgh31.github.io/SILLAGE-/?duel&v=60) · [Gardien, vitesse réelle puis ralenti](output/boss-v60.mp4) · [Duel, vitesse réelle puis ralenti](output/duel-v60.mp4) · [Échelles des adversaires](output/echelles-ennemis.png) · [Tailles du Scarabraise](output/echelles-scarabraise.png) · [Archive V59](versions/v59/index.html)

Choix du joueur : chaque personnage peut avoir sa propre taille de pixel, et le décor ne sera pas en pixel art. Le Gardien et le Bretteur passent à ×1,5 (options B et E de `output/echelles-ennemis.png`).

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

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=59) · [Combat du Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=59) · [Duel du Bretteur](https://raphgh31.github.io/SILLAGE-/?duel&v=59) · [Duel, vitesse réelle puis ralenti](output/duel-v59.mp4) · [Gardien à ×1, vitesse réelle puis ralenti](output/boss-v59.mp4) · [GIF et jeu : Bretteur](output/comparatif-bretteur-v59.mp4) · [GIF et jeu : Gardien](output/comparatif-gardien-v59.mp4) · [Bestiaire](BESTIAIRE.md) · [Archive V58](versions/v58/index.html)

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

V61 sur main et sur gh-pages. Scarabraise : `work/scarab.js`, `work/scarabraise.py`, `work/checkscarab.py`, `work/filmscarab.py`. Grille fine : canvas à deux points par pixel de l'héroïne (`scale`=2), zoom d'écran pair (`resize` dans `work/assemble.py`), `VIEW` variable. Adversaires à ×1,5 (BP et GS dans `work/boss.js`, DS dans `work/duel.js`). Gardien à ×1 : `work/boss.js` (calque de pixels `dot`/`flushLayer`, interface `drawHud` et registre `foes`), `work/meteors.py` (28, 40, 58 px). Bretteur : `work/duel.js`, `work/duel.py`, `work/checkduel.py`, seconde arène 3400 à 4600 avec herse. Attaque réactive V58 : tables CUT1, GUARD, CUT2, RETURN de `work/room.js`, `work/checkattack.py`. Bestiaire : `BESTIAIRE.md`, à compléter à chaque nouvel ennemi. Acquis conservés : pirouette suspendue (SPIN_ON=false), réception féline, dash au sol et en vol (L2 ou I), Fury (R2 ou U, 10 s, recharge 30 s) avec course murale et raccord V41, Nacre validée, trois Fury dans /?furies (Marée par défaut), bruitages avec volume à 65 %. Réveil de Fury et saltos en pause. Le dash reste à retravailler. Tags : depuis une session cloud, le proxy Git refuse la poussée des tags (HTTP 403). Seuls v48 à v53 existent sur GitHub ; créer v54 (951ca0e), v55 (b927782), v56 (1f6fd92), v57 (83abd23), v58, v59, v60 et v61 depuis un poste local ou l'interface GitHub (Releases). Pour Chromium, `verifier.py` essaie aussi /opt/pw-browsers/chromium.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
