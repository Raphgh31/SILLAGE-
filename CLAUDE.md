# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V51 · Réveil de Fury

[Essayer sur terrain plat](https://raphgh31.github.io/SILLAGE-/?reveil&v=51) · [Film à vitesse réelle et au quart](output/reveil-v51.mp4) · [Salle grise](https://raphgh31.github.io/SILLAGE-/?v=51) · [Archive V50](versions/v50/index.html)

R2 ou U au repos, en pleine course ou en vol. Options ou R pour réinitialiser entre deux essais. La couleur, le son et la vitesse répondent immédiatement. Le cercle lumineux accompagne le déploiement des bras. Les 10 s d’activité et 30 s de recharge restent inchangées.

La réception féline V50 est validée. En V51, seuls les talons de ses bottes ont été adoucis. Pour la suite, faire valider le réveil de Fury à taille réelle et sur DualSense physique. Le dash reste à retravailler plus tard.

V51 sur main, tag v51. Tester work/checkwake.py et work/checkfeline.py via verifier.py. Acquis V47 conservés. Réceptions sur béton plus brèves et course légèrement moins amortie. Le mixage des bruitages est documenté dans work/audio/credits.md. Volume initial de 65 % réglable sur le haut-parleur. Le dash a été simplifié en V44 : foulée explosive sur le modèle de la course, poussière et rémanences seulement (voir output/dash-v44.mp4 et la section V44 de REPRISE.md). La fin du saut sous Fury rejoint désormais la course murale sans à-coup : bras, buste, cape et cheveux convergent vers la pose 327 (voir output/appui-v41.mp4 et la section V41 de REPRISE.md). Nacre est validée. Comparer les trois Fury dans /?furies. Marée par défaut en attendant le choix. L2 ou I déclenche un dash au sol et en vol (une charge aérienne). Voir work/impulse.py, et work/filmdash.py pour le filmer pas à pas. Tester /?mur en activant Fury (R2 ou U) puis en maintenant la droite à fond. La réception passe par la paume puis la botte. Fury dure 10 s et se recharge en 30 s. Les deux saltos restent suspendus. La sensation sur DualSense physique reste à confirmer.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
