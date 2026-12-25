# Relais · Vallée des Dormeurs (`?vallee`)

Notes techniques de la Vallée. Les règles générales sont dans `CLAUDE.md`, les avis de Raph dans `ETAT.md`. Le détail de chaque version est dans `CONCEPTION.md` (même dossier).

## Où en est le prototype (V17 en 320 × 180)

La direction proposée dans [DIRECTION.md](DIRECTION.md) s'appelle **La ligne muette**.
Les mains ont quitté la vallée à la demande de Raph. Le visage du Dormeur est conservé.
Les sources des anciennes statues restent en archive, hors du jeu et de la peinture.

- La voûte de l’Arche est continue d’une tour à l’autre. Sa clef répond au premier passage.
- Trois piles maçonnées au premier plan forment les plateformes du Lagon.
- Les plaques du pont endommagé relient les deux rives sous une pente de neige continue.
- Le toit d’une cabine d’ascenseur bloquée sert d’appui au col. La dernière station reprend l’Arche.
- Huit relais s’allument et sonnent une fois chacun. Les chutes conservent leur état, le retour
  au départ les éteint. La cabine reste fixe. Il n’y a aucun relais obligatoire pour finir.

Les anciennes découpes de `elements/` servent encore au calcul des collisions des falaises.
Pour la liste des plans effectivement embarqués, voir `plans/plans.json`.

## V17 · 320 × 180, au pixel (vue E, par défaut)

- **Format** : 320 × 180 tombe juste partout (×4 en 720p, ×6 en 1080p, ×8 en 1440p, ×12 en 4K). 384 × 216 et 480 × 270, non.
- **Un pixel vaut deux unités du moteur** (`scale = ½`, `wide = 640`, `VIEW = 360`). Le parcours, le saut, les vitesses et
  les collisions ne changent pas. Un seul grain partout : décor, héroïne, effets.
- **Décor** : `work/vallee/peindre320.py` repeint les huit plans (palette de 22 teintes) dans `plans320/`. `apercu320.py` assemble
  des images sans reconstruire le jeu. La roche est une seule masse taillée en éclats, qui suit le contour et traverse les
  marches. Les piles ont une maçonnerie à quatre tons, une ligne de glace et un socle noyé.
- **Rendu** : `work/brut.js` (lumières en disques pleins, lagon, neige, fanions).
- **Héroïne** : 31 px, choix de Raph. Repos dessiné à la main (`heroine_petite.py`, quatre temps). **Toutes les autres poses sont réduites par vote**
  (`brutVote`) : lisibles pour Raph. Après son retour sur les pixels parasites et les mains, `brutMains` garantit les mains, `brutNettoyer` retire
  miettes et trous, **sans toucher à la tête ni à la chevelure**, que Raph préfère dans leur premier dessin. Le repos a son propre dessin (`REPOS_31`). Protégé par `checkvallee320.py`.
- **Couleurs unies de l'héroïne** : avant la réduction, `brutUnir` simplifie la pose d'origine (une couleur par jambe, par bras et pour la cape,
  fourreau noir retiré), pour que rien ne clignote d'une pose à l'autre. Bras relevés dans `heroine_bras.py`, trois habillements : `BRUT_BRAS`
  (`manches`, `nus`, `gants`), `brutChoisirBras(nom)` pour comparer.
- **Stabilité (à ne plus casser)** : le canvas a la finesse de l'écran, les plans sont dessinés en gros pixels dans un repère
  posé au point d'écran près (`brutCadre`). Ne jamais arrondir un plan au gros pixel, ne jamais calculer une position
  à partir d'un autre plan que celui qui porte le dessin. La caméra a deux hauteurs fixes (`AVAL`, `AMONT` dans
  `peindre320.py`) reliées par la montée du pont. La lévitation passe par `brutFlotte`, jamais par le sprite.
- **Contrôle** : `work/checkvallee320.py` (palette, appuis, matière lisible, zoom entier, grain, traversée, défilement à pas constant, hauteur fixe en saut, lévitation).
- Touches 1 à 5 : A, B, C (V15), D (V16), E (V17). Le réglage du menu repart sur E.
- **Limites connues** : l'héroïne occupe encore environ un cinquième de la hauteur de l'image .

## V16 · Essai en 640 × 360 (vue D, remplacée par la V17)

Raph a retenu l'image de jeu 640 × 360 et trouvait le rendu V15 trop net pour du pixel art. La vue D
s'ouvre par défaut ; A, B et C (touches 1, 2, 3) gardent la V15 pour comparer. Touche 4 : vue D.

- `trame.py` : une toile de numéros de couleur, palette fixe de 22 teintes. Brume, neige et distance
  déplacent les numéros sur la rampe froide : aucun dégradé, aucune demi-transparence dans les plans.
- `peindre640.py` : les huit plans, écrits dans `plans640/`. Appuis et collisions viennent de `lieu.py`,
  inchangés. Le pont, la cabine, les piles et la station V15 sont ramenés à la palette.
- La caméra suit le relief lissé (`rail` dans `plans640/plans.json`), jamais le saut.
- `batir.py` : l'atelier des bâtiments. Les tours-relais, l'usine, l'Arche, le viaduc et les ruines du fond en viennent.
- `etudes640.py` : études séparées du jeu (`etudes640/`). La gare, le premier relais, la cité couchée et la
  Veilleuse n'entrent pas dans le jeu avant l'accord de Raph.
- Contrôle : `checkvallee640.py`. Reconstruire : `python vallee/peindre640.py` depuis `work/`, puis `python reconstruire.py`.
- Reste à reprendre : le visage du Dormeur, encore peu lisible ; les plis des falaises, un peu réguliers ;
  le menu, toujours peint en 960 × 540.

### Retour de Raph sur la V16 (traité en V17)

- Bâtiments très appréciés, surtout la tour-relais et la Veilleuse ou le premier relais ; certains restent un peu incohérents.
- **À reprendre ensuite : la roche.** Les plis ressemblent à des motifs nets, coupés à chaque changement de niveau ;
  on ne voit pas les pixels. La matière doit rappeler les références et passer d'un niveau à l'autre.
- **À reprendre ensuite : les piliers.** Trop d'aplats de même couleur, et ils sortent bizarrement de l'eau.
- **En cours : l'héroïne plus petite.** `heroine_petite.py` redessine la pose de base en 46 et 37 px (69 aujourd'hui),
  mêmes couleurs. Bras simplifiés à la demande de Raph (coude franc, gant uni, main de 2 px, arme courte) :
  la lisibilité passe avant la fidélité à l'original. Rien n'est branché dans le jeu avant le choix de Raph.

## V15 · Le dernier signal

Les relais du menu prennent les tons de la nuit. Le givre souligne les consoles et les iris reprennent le losange de la couronne. Seul celui de gauche émet encore un signal pâle, toutes les neuf secondes environ. Son mouvement dépend de la même horloge que la brume. La clef et les bornes du chemin gardent leur éclat ambré.

## V14 · Les relais de la Ligne muette

Dans le menu du Lagon, les trois isolateurs de chaque tour alimentent un collecteur. Les conduites rejoignent un iris et une bobine extérieure, puis disparaissent dans les puits sous la passerelle. À droite, le capot pend et un seul voyant reste allumé. Le décor mécanique est peint une fois à l’ouverture. Le test d’accueil vérifie aussi la dérive de la brume au pied des galeries.

## V13 · Les galeries du Lagon

Le sol descend de 28 pixels sur les 540 du menu. Les galeries en retrait, les corniches et les contreforts prolongent les deux tours jusqu’à la neige. Six nappes de brume dérivent au pied des galeries à partir de trois textures mises en cache. Le réglage des animations les immobilise.

## V12 · Le Lagon enneigé

Le Lagon est désormais le premier tableau. `work/lagon.js` peint le sol enneigé, les bornes, les étendards et la couronne pour le menu uniquement. Le parcours et les reflets du Lagon jouable restent inchangés. La nouvelle préférence locale `sillage.paysageHiver` remplace celle de la V11 au premier démarrage. Les trois paysages restent accessibles.

## V11 · Accueil et pause

`?vallee` ouvre le menu. `?vallee&jeu`, `&capture` et `&volumes` permettent de lancer directement les essais. L’accueil dans `work/accueil.js` utilise ses propres horloge et canvas. Le moteur de jeu s’arrête pendant les menus. Le test `work/checkaccueil.py` couvre les trois paysages, le clavier, le tactile, une manette simulée et la reprise.

Échap ou Start ouvre la pause. Pour sortir du gel de diagnostic, appuyer sur G. Les flèches horizontales font défiler les tableaux ou modifient un réglage. Le son, le paysage, le cadrage choisi dans les réglages et l’animation sont mémorisés localement. Aucune sauvegarde de progression sur disque.

## V10 · Version de bureau

Voir [les priorités](../../docs/archives/PRIORITES-V15.md) et [la construction du paquet](../../bureau/README.md). Le pivot gauche repose sur une pile. Le plan de contact de l’eau descend de 6 pixels et son horizon de 10 pixels.

## Réglages V9

- `lieu.PROFILS` décrit la neige du tablier et du toit de la cabine. La semelle est pleine
  sur au moins 20 pixels sous le contact et le pont se traverse sans sauter dans les deux sens.
- La lisière défile 19 % plus vite que le sol. Garder les capsules et les câbles hors de la zone
  de course. Les coordonnées des lumières sont exprimées dans le plan de leur support.
- `V_RELAIS` dans `vallee.js` associe abscisse et fréquence. Le déclenchement se fait à 55 pixels
  horizontalement pour inclure le passage en saut et en dash. Le moteur sonore utilise la sortie
  commune. Ni le mode muet ni le pas à pas ne déclenchent de cloche.

## Réglages conservés

- `lieu.PILES` donne les limites et la hauteur des trois piles. Le plan `avant` porte leur
  dessin. Une chute ramène sur le dernier appui sûr. Les piles ne permettent pas de prise murale.
- Le cadre suit horizontalement l'héroïne. Sa hauteur reste fixe, même pendant le dash.
- Le cadrage B affiche 960 × 540 pixels et remplit un écran 1920 × 1080 au facteur 2.
- La portée du dash est doublée au sol et en l'air uniquement dans la Vallée.

## Lien de jeu fixe

`https://raphgh31.github.io/SILLAGE-/` est l'adresse unique pour essayer le jeu, quelle que soit la zone. `lien.py`, à la racine,
tire de `output/index.html` la page `site/index.html`, qui ouvre le menu sans `?vallee`. `?salle` y ouvre la salle grise.
L'ancienne page V73 reste à `v73.html`. Contrôle : `work/checklien.py`. **Publier seulement à la demande de Raph**, depuis la racine :

```
python reconstruire.py && python lien.py
git fetch origin gh-pages && git worktree add --detach ../pages origin/gh-pages
cp site/index.html ../pages/index.html
git -C ../pages add index.html && git -C ../pages commit -m "Jeu : mise à jour du lien fixe"
git -C ../pages push origin HEAD:gh-pages && git worktree remove ../pages
```

## V18 · Le Dormeur et le menu

- `dormeur.py` : la tête, en vraies proportions (repères en tête du fichier), volumes éclairés puis ramenés à la palette.
- `menu320.py` peint les couches fixes du Lagon (`menu320/`) ; `lagon.js` pose entre elles six voiles de brume transparents,
  les lueurs et la neige. Réglages : `voiles` (hauteur sur les côtés et au centre, fondu, force, vent).
- Tours : grandes dalles d'un seul ton, machines seulement dans les failles, brides et consoles aux extrémités.
- Repeindre : `python vallee/menu320.py` depuis `work/`, puis `python reconstruire.py`. Contrôle : `checkaccueil.py`.

## Menu « aube » (remplace le Lagon et les deux autres paysages)

- `immensite.py`, `voyageuse.py`, `titre.py` : l'image fixe. `calques.py` la découpe en plans dans `aube/`, `police.py` fabrique `aube/fil.ttf`.
- `work/aube.js` anime entre ces plans : brumes, trois vols d'oiseaux et une ronde autour de la tour, neige, cape, cheveux, câbles,
  lanterne, nuages du soleil, balises, fenêtres, miettes de roche. Un seul vent (`rafale`, `souffle`). Le décor lui-même ne bouge pas.
- `work/accueil.js` : un mot à la fois entre deux losanges. Haut et bas changent une valeur ; valider prend le volume en main.
- **Format** : 320 × 180 (`CH_MENU`), adapté à chaque écran (`chTailler`, `cadrer`). Le dessin d'origine de 320 × 180 est au centre, inchangé ;
  `MARGE` et `autour` (`immensite.py`) peignent ce qui l'entoure, jusqu'à 480 × 270. Tout se compte depuis le coin du cadre d'origine.
- Un point peint par point d'écran, 3 par pixel sur machine lente (plus de 30 ms par image). Téléphone tenu droit : le cadre d'origine seul.
- Repeindre, depuis `work/vallee` : `python police.py && python calques.py`, puis `python reconstruire.py` à la racine. Contrôle : `checkaccueil.py`.
- `lagon.js`, `menu320.py` et `menu320/` ne sont plus dans le jeu ; gardés jusqu'à l'accord de Raph.
- Filmer le menu : imposer l'instant à `aubeMenu`. L'horloge simulée de Playwright l'a accéléré 8 fois sans prévenir.

## Lancer, reconstruire, contrôler

```
cd work
python vallee/grille.py && python vallee/extraire.py   # seulement si les références changent
python vallee/lieu.py && python vallee/peindre.py     # peint les plans (vallee/plans/*.png)
cd .. && python reconstruire.py                        # assemble output/index.html
python -m http.server 3000 --directory output          # puis http://127.0.0.1:3000/?vallee
cd work && SILLAGE_URL=http://127.0.0.1:3000 python checkvallee.py   # contrôles de la vallée (depuis work)
SILLAGE_URL=http://127.0.0.1:3000 python vallee/captures.py          # captures A, B, C et comparaisons
cd .. && python verifier.py                            # tout le jeu, vallée comprise (sert output seul)
```

Touches : 1, 2, 3 cadrages A, B, C ; G fige ; N image suivante ; T ralenti ; H sans interface ;
I dash, E bascule entre facteur entier et remplissage, R recommence. Manette : croix haut et bas, pavé tactile, Create.

## Fichiers

- `work/vallee/lieu.py` conserve le parcours, les corniches, les vides, la hauteur du cadre et les vitesses de parallaxe.
- `work/vallee/peindre.py` dessine les huit plans.
- `work/vallee/ligne.py` dessine les machines, la gare, les bannières et la lisière.
- `work/vallee.js` anime les reflets, la brume, la neige, les corneilles et les fanions.
- `work/checkvallee.py` contrôle la traversée, les appuis peints, la voûte, les pentes, le dash, le gel du décor, les cadrages et la grille physique.

Les trois études hors jeu se régénèrent avec `python work/vallee/etudes.py planche.png` à la racine.

## À valider avec Raph

Examiner la traversée à vitesse réelle avant publication, en particulier la lisibilité des sauts
sur les piles et sur le toit de la cabine, ainsi que l’écho entre le pivot et le Dormeur. Le skill de dessin envisagé en V5 reste à écrire.

## Règles

- Ne rien changer au jeu hors `?vallee` : la salle grise doit rester identique au pixel près
  (`verifier.py` le contrôle).
- Garder `checkvallee.py` au vert ; ajouter un contrôle pour toute règle nouvelle.
- Planche ou capture avant intégration ; montrer à Raph à vitesse réelle avant de publier.
- Ne jamais pousser sur `main` sans l'accord de Raph.
