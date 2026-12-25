# Direction des décors

Tirée des sept références données par Raph le 24 décembre 2026. **Elles valent surtout pour les ruines et le reste du monde**, a-t-il précisé
le même jour. Le Village a donc ses propres règles, juste en dessous.

## Le Village : le chaud contre le froid

**Dosage** : la deuxième version était « un tout petit peu trop » chaleureuse. Ne pas dépasser les réglages actuels.
Demandes de Raph : un peu plus grand et complexe, surtout plus chaleureux, toujours original, et **posé au sol, pas sur pilotis**.

- **Un cœur** : le Grand Poêle, une chambre de pression des anciens remplie de braises. Ses tuyaux de cuivre relient toutes les maisons et guident l'œil.
- **La terre est pleine**, coupée devant nous : pavés, pierres, racines, et des caves éclairées où l'on vit.
- **Chaque matière a sa raison** (`MATIERES`) : la pierre porte, les planches montent, la tôle et les voitures viennent des ruines, la brique est réservée au feu.
  Rien n'est neuf : planches inégales, peinture écaillée, réparations clouées, toiles trouées et recousues (`planches`, `rapiecer`, `bache`).
- **Tout se tient** : une conduite part du poêle, un potelet la porte ; une cave est sous sa maison, avec trappe et échelle ; une voiture garde le vert et la bande rouge de la ligne ;
  un marchand est derrière son comptoir ; rien ne verdit dehors.
- **Rien n'est coupé net** : partout où la terre s'arrête, un mur de pierre la retient, face droite côté jour, pierres engagées dans le sol (`culee`).
  Les couches de terre suivent la distance au jour le plus proche (`distance`), donc sans couture d'une marche à l'autre.
- **Ce qui porte et ce qui est du fond ne se confondent pas** : aucun rebord plat ni trait clair sur un décor où l'on ne marche pas.
- **Un seul modèle par chose** : `cabine`, `cheminee`, `tole`, `solin`, `voussoirs`, `chevalet`. Une cheminée part de dessous le toit et reçoit sa feuille de plomb ;
  une voiture repose sur ses patins ; une conduite finit sur une platine.
- **Une grande place dense** : cinq métiers serrés autour d'une halle et d'un feu, des façades derrière sur leur propre plan (`bourg`), un beffroi pour repère.
  Règles tirées des deux planches de marchés de Raph (`/mnt/project-files/references/village/`) : une silhouette et une couleur de toit par bâtiment,
  murs clairs à pans de bois, grandes toiles qui pèsent, étals pleins. La foule est faite des silhouettes provisoires.
- **Pas de trait noir** : un contour est la matière qu'il borde, en plus sombre, et plus clair encore contre le ciel (`adoucir`). Demande de Raph, vérifiée par `checkpeint.py`.
- **La lumière est peinte dans la matière**, en quatre paliers francs autour de chaque foyer (`eclairer`).
- **La neige fond près du poêle.** Un trait de pierre tiède y remplace le trait de neige sur l'appui.
- **La vie** : passants, baigneurs, chat, vapeur, linge, guirlandes.
- **Deux mondes derrière la rue**, à ne pas confondre (Raph, 24 décembre 2026) :
  - *le village* (`arriere`, `hameau`) : vivant, fini, original. Barques retournées, fonds de cuve, voitures de la ligne posées sur un mur, linge, fenêtres allumées.
    La neige naît du toit : `chape`, `versant`, `fleche`, `bombe`. Rien ne flotte au-dessus.
  - *les anciens* (`ruines`, `cite`) : imposants, complexes, enneigés, muets. Une seule langue (`vestige`) : étages plus larges en haut, vides en losange, anneaux, arcades.
- **Le géant** (`geant`), tout au fond : une seule masse bleu d'air, presque sans détail, sauf quatre reliefs très fouillés et éloignés (arcades, escalier, roue, veilleurs) qui donnent l'échelle, et des câbles d'un point à peine visibles ; pas de traits verticaux isolés, d'après `references/village/brume-geants.jpg`. Le cadre lui coupe la tête,
  la brume lui mange les pieds. Son vide a la forme du signe gravé sur l'arche. Une seule lueur y vit.
- **Pas de saturation** : mesurée sur la place, elle ne venait pas des couleurs (26 % de saturation, contre plus de 50 % dans les références de marchés)
  mais du **détail au même contraste à toutes les profondeurs**. Donc : seul le plan où l'on marche a le plein contraste ; les façades derrière gardent
  environ la moitié de leurs écarts (`bourg` dans `ecrire`) ; du ciel entre elles ; la foule par petits groupes ; la terre peu éclairée.
- **La tour-relais** (`tour_relais`) : un pied large comme trois maisons, un portail scellé au signe des anciens, des contreforts, une frise de veilleurs. Les gens n'y ont accroché
  qu'une échelle et la cabane du veilleur. Sa ceinture à hauteur des toits n'a ni neige ni trait clair. Le beffroi de la place (`beffroi`) reste pâle, un pas derrière les étals.
- **L'arche est le monument du village** : vue en entier (cadrage « La porte, en entier »), elle encadre le géant. La draisine à voile du quai a remplacé la télécabine.
- Le lointain reste pâle et froid : c'est lui qui fait paraître le village chaud. En passant la porte, on quitte cette chaleur.

## L'Arche : les premières ruines

Première version, 25 décembre 2026 : « plutôt très bien ». Deuxième version le même jour, « très bien » : long pont, vrai vide. Finitions ensuite. Demande : retrouver devant ces ruines la sensation des sept références, avec un rendu réfléchi, travaillé et cohérent.

- **Une idée** : une enfilade d'arches, chacune plus grande que la précédente, toutes tournées vers la Couronne. Elles glissent les unes sur les autres pendant la marche
  et **s'emboîtent à un seul endroit**, devant la terrasse (`AXE`). Là, le jour s'ouvre un peu.
- **Une chaussée au-dessus de la brume** : lame sombre, courtes arcades, piles qui se perdent. On voit le vide sous les pieds (références 3 et 5).
- **Une seule famille**, gris bleuté. Le presque noir est sous les pieds et au bord du cadre. L'ambre ne signale que ce que les anciens ont laissé allumé.
- **Tout se tient** : la clef de l'Arche est tombée et pend à sa chaîne, c'est le linteau où l'on grimpe ; les claveaux du lointain pendent à leurs fers ; le Conduit est un puits rond, nervuré, tenu par quatre haubans, grillé dessous.
- **Un volume rond se dit par ses nervures**, resserrées vers les bords, et par ses cercles qui bombent (vus d'en dessous). Un grand aplat rectangulaire paraît inachevé.
- **La chaussée ne s'amincit jamais** : chaque travée a son arc et ses piles (contrôlé par `checkpeint.py`).
- **Un signe commun** : le losange de l'arche du Village revient sur les clefs, les piles, la frise de la terrasse et la lanterne de la machine.
- **Le pont** (voulu par Raph) : 8 à 10 s en courant. Le Village et ses trois dernières maisons se perdent dans la brume, du plus loin au plus proche ; au milieu, tout est blanc,
  avec deux stèles pour seul repère ; vers les trois quarts, les ruines naissent, les plus proches d'abord (`MILIEU`, `NAIT`). On ne voit jamais les deux mondes à la fois.
- **Rien ne rattrape une chute** : la brèche est un vrai vide, court et lisible. Pas de sol de secours, il gâchait l'ambiance.
- **Presque rien ne bouge** : herbes couchées, neige arrachée au bord, grains qui tombent encore de l'Arche, oiseaux, la ronde de la machine.

## Ce que montrent les références

- **Une seule famille de teinte**, et un accent minuscule. Le reste est affaire de clair et de sombre.
- **Le vide clair occupe la moitié de l'image ou plus.** Le presque noir reste rare, entre 7 et 21 %.
- **La profondeur vient de l'écart de valeur entre les plans.** Chaque plan est plus pâle que celui de devant et son pied se perd dans la brume.
- **Deux ou trois tons plats par plan**, plus quelques traits de reflet interrompus. L'intérieur des masses est calme.
- **Le détail est sur les bords** : antennes, dalles rongées, tuyaux, fils qui pendent, trous qui laissent voir le ciel.
- **Les masses géantes sont coupées par le cadre**, penchées ou pendues d'en haut. La figure humaine est minuscule.
- **Le sol est une lame noire**, avec du vide et des étais dessous, jamais un bloc plein.
- **Presque rien ne bouge** : oiseaux, poussière, un rayon pâle.

## Les règles pour peindre le reste du monde

1. Douze plans au plus, du ciel au premier plan noir. Leurs tons sont dans `TONS`, leur glissement dans `PLANS` (`work/chapitre/peindre_village.py`).
2. Hors du Village, un seul accent, minuscule. L'ambre y signale une présence, il doit rester rare.
3. Le trait clair est réservé à ce qui porte l'héroïne, exactement sur l'appui. Un décor qui ne porte pas ne le reçoit pas.
4. Les formes gardent le pixel net. Seuls l'air, les lueurs et les rayons sont lisses.
5. Un seul vent, vers la gauche, pour la neige, les fumées et les étoffes.
6. Chaque lieu garde un grand repère, visible de loin (la Couronne au Village).
7. Au Village aussi : règles 1, 3 à 6, et la suite. Peindre pour 480 × 270, juger en 384 × 216, puis en mouvement.
8. Les blocs gris décident des appuis. La peinture ne déplace rien.

## Comment c'est fait

`peindre_village.py` et `peindre_arche.py` peignent les plans dans `work/chapitre/peint/`. `work/chapitre_peint.js` les empile et anime l'air entre eux ; `work/chapitre_arche.js` fait de même pour l'Arche.
Adresse : `/?vallee&jeu&chapitre&peint`. Sans `peint`, le chapitre reste en blocs gris. `work/checkpeint.py` le contrôle.

```sh
(cd work && python chapitre/peindre_village.py && python chapitre/peindre_arche.py) && python reconstruire.py
```

## Limites

- Le Village et l'Arche sont peints : la promenade s'arrête sous le Conduit, avant le Lagon. La machine de l'Arche fait sa ronde, sans combat.
- Les habitants sont des silhouettes sobres, sans rôle ; chacun a deux ou trois détails à lui (`gens`).
- Sans carte graphique, une image en 1080p demandait environ 33 ms (quatrième version ; la sixième n'est pas plus lente), contre 11 en blocs gris. Jamais mesuré sur le PC de Raph.
