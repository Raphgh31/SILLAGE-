# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V56 · Pirouette au sabre suspendue

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=56) · [Rejouer la pirouette V55](versions/v55/index.html?sabre) · [Comparatif V54 et V55](output/comparatif-v55.mp4)

À la demande du joueur, la pirouette au sabre (V52 à V55) est retirée du jeu pour l'instant : elle ne montait toujours pas assez haut à son goût et restait difficile à lire. R3, L, le bouton tactile ↻ et l'attaque en vol (Carré, Rond, J ou O) ne déclenchent plus rien, comme avant la V52. L'indication « L / R3 Pirouette » et le bouton ↻ sont masqués. Les attaques au sol sont inchangées.

Rien n'est effacé : les six dessins restent dans Planches → Pirouette, `work/pirouette.py` (poses et arcs) et les réglages de trajectoire de `work/room.js` (SPIN_HOLD, SPIN_FLOAT, SPIN_GLIDE, bond à −470 px/s) sont conservés. Pour la réactiver, passer `SPIN_ON` à `true` dans `work/room.js`, retirer `style="display:none"` des deux lignes « spin » de `work/assemble.py` et reprendre le test `versions/v55/checkspiral.py`. `work/checkspiral.py` vérifie désormais la suspension. `python verifier.py` passe entièrement.

Pistes notées si la pirouette revient : un vrai bond plus haut (plus de 100 px), un dessin de face et de dos plutôt qu'un dessin retourné, et des arcs plus simples pour que le tour se lise d'un coup d'œil.

V56 sur main, tag v56. Pirouette suspendue (SPIN_ON=false dans work/room.js), dessins dans work/pirouette.py et planche conservés ; work/checkspiral.py vérifie la suspension, work/checkfeline.py la réception, via verifier.py. Acquis V47 conservés. Réceptions sur béton plus brèves et course légèrement moins amortie. Le mixage des bruitages est documenté dans work/audio/credits.md. Volume initial de 65 % réglable sur le haut-parleur. Le dash a été simplifié en V44 : foulée explosive sur le modèle de la course, poussière et rémanences seulement (voir output/dash-v44.mp4 et la section V44 de REPRISE.md). La fin du saut sous Fury rejoint désormais la course murale sans à-coup (voir output/appui-v41.mp4). Nacre est validée. Comparer les trois Fury dans /?furies. Marée par défaut en attendant le choix. L2 ou I déclenche un dash au sol et en vol (une charge aérienne). Tester /?mur en activant Fury (R2 ou U) puis en maintenant la droite à fond. Fury dure 10 s et se recharge en 30 s. Réveil de Fury en pause. Les deux saltos restent suspendus. La sensation sur DualSense physique reste à confirmer.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
