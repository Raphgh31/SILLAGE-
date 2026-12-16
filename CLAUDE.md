# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V58 · Attaque réactive et bestiaire

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=58) · [Combat du boss](https://raphgh31.github.io/SILLAGE-/?boss&v=58) · [Attaque V57 et V58 côte à côte, vitesse réelle puis ralenti, deux sens](output/comparatif-attaque-v58.mp4) · [Bestiaire](BESTIAIRE.md) · [Archive V57](versions/v57/index.html)

Retour du joueur : l'attaque partait avec une latence et un petit pas vers l'avant, ce qui la rendait difficile à placer en plein combat. Les 26 dessins d'origine sont conservés, seuls leur minutage et le déplacement changent (`work/room.js`, tables CUT1, GUARD, CUT2 et RETURN) :

- **Départ immédiat.** La course et la pirouette d'ouverture du film (poses 0 à 9, 400 ms) sont retirées. L'attaque part de la garde (pose 10, 30 ms) et de l'appel (pose 11, 35 ms). Le premier arc (pose 12) sort après 65 ms au lieu de 480 ms.
- **Pas d'avancée avant le coup.** Moins de 4 px avant l'arc. La poussée a lieu pendant l'arc et totalise environ 20 px pour un coup seul, contre 110 px auparavant.
- **Enchaînement.** Un deuxième appui, à tout moment du premier coup, de la garde ou du retour, lance le second arc (pose 19). Pressé pendant le premier arc, il sort 180 ms après l'appui. Un troisième appui, après le second arc, relance un premier coup.
- **Récupération annulable.** Saut et dash dès la fin de l'arc. Pousser le stick pendant le retour en garde relance la course. Un coup seul dure 0,51 s au lieu de 0,96 s.

Le premier arc atteint désormais le boss depuis le bord de la corniche haute de gauche, sans prendre d'élan. `work/checkattack.py` mesure ces délais dans les deux sens et entre dans `python verifier.py`, qui passe entièrement. Le test d'enchaînement de `checkv4.py` place le second appui à 417 ms au lieu de 625 ms. Les planches (Attaques) montrent toujours la séquence d'origine du film.

**Bestiaire** (`BESTIAIRE.md`). Les ennemis sont classés selon six critères notés de 0 à 4 : préavis, marge, densité, mobilité requise, endurance et sanction. Le total sur 24 donne cinq rangs, de Brise à Lame de fond, avec des repères de réglage et des règles de cohérence. Le boss y figure sous un nom provisoire, Gardien des météores. Il est classé III · Houle, avec 13 sur 24 : exigeant.

V58 sur main et sur gh-pages. Attaque réactive : `work/room.js` (tables CUT1, GUARD, CUT2, RETURN), contrôle `work/checkattack.py`. Bestiaire : `BESTIAIRE.md` (six critères, cinq rangs), à compléter à chaque nouvel ennemi. Boss V57 : `work/boss.js`, `work/boss.py`, `work/meteors.py`, `work/checkboss.py` (détails dans REPRISE.md). Acquis conservés : pirouette suspendue (SPIN_ON=false), réception féline (V50-V51), dash au sol et en vol (L2 ou I), Fury (R2 ou U, 10 s, recharge 30 s) avec course murale et raccord V41, Nacre validée, trois Fury dans /?furies (Marée par défaut), bruitages avec volume à 65 %. Réveil de Fury et saltos en pause. Le dash reste à retravailler. Tags : depuis une session cloud, le proxy Git refuse la poussée des tags (HTTP 403). Seuls v48 à v53 existent sur GitHub ; créer v54 (951ca0e), v55 (b927782), v56 (1f6fd92), v57 (83abd23) et v58 depuis un poste local ou l'interface GitHub (Releases). Pour Chromium, `verifier.py` essaie aussi /opt/pw-browsers/chromium.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
