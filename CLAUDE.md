# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V55 · Pirouette plus haute, plus couchée, plus aérienne

[Essayer](https://raphgh31.github.io/SILLAGE-/?sabre&v=55) · [Comparer V54 et V55, caméra fixe, vitesse réelle et ralenti, deux sens](output/comparatif-v55.mp4) · [En jeu avec le son](output/sabre-v55.mp4) · [Archive V54](versions/v54/index.html)

Retour du joueur sur la V54 : pas assez ample, pas assez haut, trop vertical. Désormais :

- **Plus haut.** Le petit bond (R3 ou L) monte à environ 76 px au lieu de 32. L'armé se tient pendant la montée (300 ms au plus) et le coup part près du sommet.
- **Plus aérien.** Pendant la bascule et la plongée, la gravité s'allège (×0,45, puis ×0,7 pendant la vrille) : le personnage plane au sommet. La plongée file vers l'avant (jusqu'à 220 px/s), soit environ 36 px parcourus. Aucun élan vers le haut n'est ajouté en vol : ce n'est pas un double saut.
- **Couchée vers le sol.** Armé déjà incliné à 14°, genoux repliés ; bascule à 48° ; plongée tête la première à 96° (le buste dépasse l'horizontale), jambes filant en arrière et vers le haut ; vrille couchée dans l'axe de la plongée, de dos puis de face (82° puis 62°), avec un anneau perpendiculaire au corps autour de la taille ; garde encore penchée à 28°.
- **Arcs.** Chaque croissant tourne autour de l'épaule et s'arrête exactement à la pointe de la lame. La chevelure file le long du corps vers l'arrière.

Réglages dans `work/pirouette.py` (poses et arcs) et `work/room.js` (SPIN_HOLD, SPIN_FLOAT, SPIN_GLIDE, bond à −470 px/s). `work/checkspiral.py` vérifie la hauteur du bond, l'avancée de la plongée et l'absence de relance en plein saut. `python verifier.py` passe entièrement. Ressenti en mouvement et sur DualSense physique à confirmer.

V55 sur main, tag v55. La pirouette (V54, rendue plus haute et plus couchée en V55) est dessinée dans work/pirouette.py, sa trajectoire réglée dans work/room.js ; tester work/checkspiral.py et work/checkfeline.py via verifier.py. Acquis V47 conservés. Réceptions sur béton plus brèves et course légèrement moins amortie. Le mixage des bruitages est documenté dans work/audio/credits.md. Volume initial de 65 % réglable sur le haut-parleur. Le dash a été simplifié en V44 : foulée explosive sur le modèle de la course, poussière et rémanences seulement (voir output/dash-v44.mp4 et la section V44 de REPRISE.md). La fin du saut sous Fury rejoint désormais la course murale sans à-coup (voir output/appui-v41.mp4). Nacre est validée. Comparer les trois Fury dans /?furies. Marée par défaut en attendant le choix. L2 ou I déclenche un dash au sol et en vol (une charge aérienne). Tester /?mur en activant Fury (R2 ou U) puis en maintenant la droite à fond. Fury dure 10 s et se recharge en 30 s. Réveil de Fury en pause. Les deux saltos restent suspendus. La sensation sur DualSense physique reste à confirmer.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
