# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V53 · Pirouette plongeante

[Essayer](https://raphgh31.github.io/SILLAGE-/?sabre&v=53) · [Comparer V52 et V53](output/comparatif-v53.mp4) · [En jeu avec le son](output/sabre-v53.mp4) · [Les deux sens et les sauts](output/pirouette-v53.mp4) · [Archive V52](versions/v52/index.html)

Au départ, la pointe de la botte repliée rejoint le genou de la jambe tendue. Pendant le premier arc blanc, le bassin remonte, le regard plonge et les épaules passent sous les hanches. Le dessin suivant amorce le redressement. Les six poses durent toujours 364 ms. R3 ou L pour le petit bond, Carré, Rond, J ou O en vol.

R3 (clic du stick droit), L ou ↻ lance la pirouette avec un petit bond. Dans un saut, Carré, Rond, J ou O déclenche aussi le geste sans déplacer le sommet du saut. Au sol ces commandes gardent les deux attaques d’origine. Planches → Pirouette donne accès aux six dessins. Valider d’abord le tour à distance et à vitesse réelle avec le joueur. La DualSense physique reste à confirmer.

Les gestes du réveil de Fury sont en pause et archivés en V51. Fury retrouve son activation de V50. La réception féline validée conserve les talons adoucis en V51. Le dash reste à reprendre plus tard.

V53 sur main, tag v53. Tester work/checkspiral.py et work/checkfeline.py via verifier.py. Acquis V47 conservés. Réceptions sur béton plus brèves et course légèrement moins amortie. Le mixage des bruitages est documenté dans work/audio/credits.md. Volume initial de 65 % réglable sur le haut-parleur. Le dash a été simplifié en V44 : foulée explosive sur le modèle de la course, poussière et rémanences seulement (voir output/dash-v44.mp4 et la section V44 de REPRISE.md). La fin du saut sous Fury rejoint désormais la course murale sans à-coup : bras, buste, cape et cheveux convergent vers la pose 327 (voir output/appui-v41.mp4 et la section V41 de REPRISE.md). Nacre est validée. Comparer les trois Fury dans /?furies. Marée par défaut en attendant le choix. L2 ou I déclenche un dash au sol et en vol (une charge aérienne). Voir work/impulse.py, et work/filmdash.py pour le filmer pas à pas. Tester /?mur en activant Fury (R2 ou U) puis en maintenant la droite à fond. La réception passe par la paume puis la botte. Fury dure 10 s et se recharge en 30 s. Les deux saltos restent suspendus. La sensation sur DualSense physique reste à confirmer.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
