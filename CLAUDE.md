# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V54 · Pirouette au sabre redessinée sur la référence

[Essayer](https://raphgh31.github.io/SILLAGE-/?sabre&v=54) · [Comparer V53 et V54, vitesse réelle et ralenti, deux sens](output/comparatif-v54.mp4) · [En jeu avec le son](output/sabre-v54.mp4) · [Archive V53](versions/v53/index.html)

Les six dessins suivent les quatre temps de la première ligne de la planche, retournés pour attaquer vers l'avant (la V53 tranchait vers l'arrière) :

- **Armé (80 ms).** Genou proche remonté, jambe éloignée tendue vers le bas, sabre levé au-dessus de la tête, lame pointée vers l'arrière et passant derrière la chevelure.
- **Bascule (40 ms).** Le buste part à 30° vers l'avant, la lame passe à la verticale au-dessus de la tête. Un croissant blanc part de l'arrière et passe au-dessus.
- **Plongée (64 ms).** Buste penché à 58°, regard vers le bas, genoux repliés, bras libre rejeté en arrière. Le grand croissant tranche en diagonale devant, du haut vers le bas.
- **Tour (42 + 48 ms).** Passage de dos (dessin retourné), bras ouverts, puis retour face à droite. Un anneau blanc horizontal à hauteur de taille ferme le tour.
- **Garde (90 ms).** Redressée, genou proche levé, sabre ramené contre la poitrine, pointe vers l'avant, avec une traîne horizontale qui s'efface.

Le corps passe par l'outil de dessin du salto arrière (`salto.draw`), avec les jambes de la réception validée (`feline.landing_leg`) et les visages et chevelures qu'il échantillonne dans les dessins d'origine. Le sabre est une lame blanche de deux pixels, longue de 25 (l'arme d'origine en fait une vingtaine), avec la garde sombre. Les arcs sont des croissants pleins du même blanc que l'attaque d'origine. Tout est réglé dans `work/pirouette.py` ; `work/spiral.py` (V53) est conservé dans `versions/v53`. Les commandes, la physique et la durée totale (364 ms) ne changent pas. `python verifier.py` passe entièrement. Ressenti en mouvement à taille réelle et sur DualSense physique à confirmer.

V54 sur main, tag v54. La pirouette de V54 est dessinée dans work/pirouette.py ; tester work/checkspiral.py et work/checkfeline.py via verifier.py. Acquis V47 conservés. Réceptions sur béton plus brèves et course légèrement moins amortie. Le mixage des bruitages est documenté dans work/audio/credits.md. Volume initial de 65 % réglable sur le haut-parleur. Le dash a été simplifié en V44 : foulée explosive sur le modèle de la course, poussière et rémanences seulement (voir output/dash-v44.mp4 et la section V44 de REPRISE.md). La fin du saut sous Fury rejoint désormais la course murale sans à-coup (voir output/appui-v41.mp4). Nacre est validée. Comparer les trois Fury dans /?furies. Marée par défaut en attendant le choix. L2 ou I déclenche un dash au sol et en vol (une charge aérienne). Tester /?mur en activant Fury (R2 ou U) puis en maintenant la droite à fond. Fury dure 10 s et se recharge en 30 s. Réveil de Fury en pause. Les deux saltos restent suspendus. La sensation sur DualSense physique reste à confirmer.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
