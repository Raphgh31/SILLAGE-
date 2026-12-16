# Sillage · relais entre Claude Code et Codex

Répondre en français. Lire MESSAGE.txt et REPRISE.md, en donnant priorité aux notes les plus récentes. Vérifier git status et récupérer origin/main avant de travailler. Si une autre session a avancé, intégrer ses changements sans écraser ses commits, ses tags ou le travail local.

## État de départ

## V57 · Boss de la salle grise

[Jouer le combat](https://raphgh31.github.io/SILLAGE-/?boss&v=57) · [Salle complète](https://raphgh31.github.io/SILLAGE-/?v=57) · [Combat à vitesse réelle puis au ralenti](output/boss-v57.mp4) · [GIF et jeu côte à côte](output/comparatif-boss-v57.mp4) · [Archive V56](versions/v56/index.html)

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

V57 sur main (commit 83abd23) et sur gh-pages. Boss : `work/boss.js` (combat), `work/boss.py` (copie du GIF), `work/meteors.py` (pierres), test `work/checkboss.py`. Acquis conservés : V56 (pirouette suspendue, SPIN_ON=false, dessins dans work/pirouette.py), réception féline (V50-V51), dash au sol et en vol (L2 ou I), Fury (R2 ou U, 10 s, recharge 30 s) avec course murale et raccord V41, Nacre validée, trois Fury dans /?furies (Marée par défaut), bruitages avec volume à 65 %. Réveil de Fury et saltos en pause. Le dash reste à retravailler. Tags : depuis une session cloud, le proxy Git refuse la poussée des tags (HTTP 403). v54, v55, v56 et v57 manquent donc sur GitHub (seuls v48 à v53 existent) ; les créer depuis un poste local ou l'interface GitHub, sur les commits de main correspondants. Pour Chromium, `verifier.py` essaie aussi /opt/pw-browsers/chromium.

## Développement

- Lancer `python -m http.server 3000 --directory output` et ouvrir http://localhost:3000/.
- Installer `python -m pip install -r requirements.txt playwright` et disposer de Chromium (variable CHROMIUM si nécessaire).
- Modifier les sources dans work/ (room.js pour le mouvement, approach.py pour les poses, paint.js et looks.js pour les palettes). Reconstruire avec `python reconstruire.py`, puis lancer `python verifier.py`.
- Préserver les pixels, la silhouette fine et la réponse immédiate. Examiner les animations en mouvement à vitesse réelle et au ralenti, dans les deux sens. Distinguer tests simulés et essais physiques.
- Pour chaque évolution du jeu, archiver la version précédente dans versions/, actualiser les notes, tester et livrer une version jouable. Sauvegarder sur main avec un nouveau tag sans déplacer les anciens.

## GitHub Pages

La branche gh-pages est indépendante de main. Elle contient le fichier .nojekyll, le jeu index.html autonome et les aperçus des versions récentes. Pour publier une nouvelle version validée, récupérer gh-pages depuis origin, ouvrir cette branche dans un worktree séparé, y copier output/index.html à la racine, comparer les fichiers puis committer et pousser sans forcer. Vérifier le déploiement HTTPS, /?mur et /?nuancier sous le chemin du projet. Une branche poussée ne suffit pas à confirmer la mise en ligne. Le dépôt était public lors de la reprise V42. Ne pas modifier sa visibilité.
