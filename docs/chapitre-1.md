# Premier chapitre · le plan

Construit en blocs gris le 23 décembre 2026 d'après [la consigne](chapitre-1-consigne.md). Noms provisoires.
**Raph, le jour même : « Ton squelette de début de monde est très bon. »**
Carte : [chapitre-1-carte.png](chapitre-1-carte.png), dessinée à partir des données du jeu.

**Y jouer** : `/?vallee&jeu&chapitre`. Commencer à un lieu : ajouter `&lieu=puits` (noms des lieux ci-dessous).
Touches propres au mode : ↓ ou S pour agir (levier, station) et, maintenue, pour regarder en bas ; N pour les noms ;
V pour les repères de conception ; R pour reprendre au dernier relais. Les autres touches sont celles de la Vallée.

**Village agrandi le 24 décembre 2026**, à la demande de Raph (« un peu plus grand et complexe ») : 1 400 unités de plus vers l'ouest,
puis 960 au milieu pour la grande place du marché, entre l'arbre et la pesée. Les autres lieux sont les mêmes, décalés d'autant. Le réveil se fait maintenant dans la hutte, tout à l'ouest.

**Pont allongé le 25 décembre 2026**, à la demande de Raph : 2 360 unités de plus entre le Village et l'Arche, 8 à 10 secondes de course. Tout ce qui suit est décalé d'autant ;
en haut, une « voie haute » en trois tronçons relie le Col à la tour. Le fond du fossé de l'Arche est retiré : c'est un vide, la chambre se rejoint en s'y laissant tomber.

## Le format de l'image

**384 × 216, choisi par Raph** le 23 décembre 2026 : l'héroïne lui paraissait grosse en 320 × 180. On voit plus de monde. Elle mesure 31 pixels depuis le 24 décembre.
Aucune taille fixe entre 320 × 180 et 640 × 360 ne tombe juste sur tous les écrans. L'image s'adapte donc : pixels toujours entiers, écran rempli,
et un peu plus ou un peu moins de décor sur les bords (384 × 216 en 1080p et 4K, 366 × 206 en 1440p, 427 × 240 en 720p).
Elle ne montre jamais moins que 320 × 190 ni plus que 480 × 270 : **peindre les décors pour 480 × 270**, juger la lisibilité en 320 × 190.
Règle dans `chTailler` (`work/chapitre.js`). Le menu suit la même règle en visant 320 × 180 (`CH_MENU`), choix de Raph. La Vallée peinte reste en 320 × 180 pour l'instant.

## Le parcours

On part du village vers la droite, au fond de la Vallée. Le Puits fait monter. On revient alors vers la gauche, au-dessus de ce qu'on a
déjà traversé, jusqu'à la tour-relais que l'on voyait depuis le village. À son sommet, la station ramène chez soi.

```
              Station ── Seuil de la Ville
                 │
              Tour-relais ── Col des câbles ── Atelier ── Balcon du Dormeur
                                                  │             │
                                               Conduit        Puits
                                                  │             │
Village ───────────────────────────────────── Arche ─ Lagon ─ Pont couché
```

| Lieu (`&lieu=`) | L'idée | Gestes | Danger | Récompense | Ce qu'il prépare |
|---|---|---|---|---|---|
| Village (`village`) | une place creusée autour du Grand Poêle, puis trois terrasses vers la sortie | courir, descendre, premiers sauts sur les toits | aucun | le banc du toit, d'où l'on voit la Couronne ; les bains ; le toit de l'auberge | la tour qu'on gravira |
| Arche (`arche`) | un long pont dans la brume, puis les premières ruines | brèche, rebord, glissade facultative | une machine de rang I, un vide court | une chambre sous la rive | la grille du Conduit, au-dessus de la tête |
| Lagon (`lagon`) | choisir le rythme de ses sauts | sauter au-dessus de l'eau | l'eau | la nacelle, vue en passant | les piles du viaduc, une vanne noyée |
| Pont couché (`pont`) | un tablier tombé, dessus ou dessous | sauter en montant, glisser | le gouffre, une machine | la passerelle de service | le Puits à l'horizon |
| Puits (`puits`) | un ascenseur aux cabines coincées | rebondir entre deux murs | retomber d'un palier | la niche de la cabine haute | la porte des Galeries |
| Balcon (`balcon`) | sortir à l'air devant un visage immense | marcher, regarder | une machine, tout au bout | monter à hauteur de paupière | les Dormeurs, une trappe à la nuque |
| Atelier (`atelier`) | le seul lieu couvert, où tout se décide | combat avec corniches, glissade puis saut | une machine de rang II | le pont roulant, la cave du laminoir | le levier du Conduit |
| Conduit (`conduit`) | le raccourci vers l'Arche | descendre ou remonter de rebord en rebord | aucun | une cabine de guet | les allers-retours |
| Col (`col`) | le vide, le vent, voler un peu | sauter puis dasher | le grand vide, deux machines | la cabine haute | la tour, enfin entière |
| Tour-relais (`tour`) | l'épreuve : tout ce qu'on a appris, à la verticale | glisser, rebondir, s'accrocher | retomber d'un étage | une bobine intacte | la gaine de service |
| Station (`station`) | une gare froide qu'on rallume seule | marcher, rallumer | aucun | la chaleur, la reprise, le retour | la Ville, au bout du quai |
| Seuil (`seuil`) | voir la suite sans y entrer | monter les gradins | le froid, plus tard | un dernier recoin | la Ville en gradins |

Chaque geste est d'abord appris sans risque, puis repris au-dessus du vide, puis mêlé aux autres dans la Tour.
Quinze butins, un à trois par lieu, tous hors du chemin principal.

## Liens et raccourcis

- **Conduit** : fermé tant qu'on n'a pas tiré le levier de l'Atelier. Il pose la question du jeu : redescendre vendre, ou continuer avec un sac plein.
- **Gaine de la Tour** : s'ouvre du haut, évite de refaire l'épreuve.
- **Station** : une fois rallumée, elle emmène au quai du village, et le quai ramène à la station.
- **Passages montrés mais fermés**, dont l'usage reste à définir par Raph : porte au pied de la tour (Village), vanne noyée (Lagon),
  porte des Galeries (Puits), trappe de la nuque (Balcon), grille de la Ville (Seuil).

## Relu contre `jeu.md` et `monde.md`

- **Butin, marchands, retour au village** : les emplacements sont là, avec leurs trajets. Ramasser, vendre et payer ne marchent pas encore.
- **Parts (40 % exploration, 30 % voltige, 30 % combat)** : l'exploration et la voltige se jugent déjà. Les machines sont des silhouettes sans combat ;
  leurs arènes ont la place et les corniches prévues.
- **Durée (1 h 15 visée pour la Vallée)** : le joueur automatique court d'un bout à l'autre en 2 min 15, sans détour ni hésitation, et revient en 1 min 50.
  Estimation, non mesurée : 10 à 20 minutes pour une première découverte des blocs gris. Le reste devra venir des combats, des allers-retours et de la fouille.
  Si cela ne suffit pas, il faudra agrandir ou ajouter des lieux.
- **Mort** : une chute ramène au dernier appui sûr. Le médecin et le prix de la mort restent à définir par Raph.

## Changer quelque chose

Un fichier par lieu dans `work/chapitre/lieux/` : sols, décors, éléments, ennemis, trajets, et la raison de chacun. Positions en unités (2 unités = 1 pixel),
comptées depuis l'`origine` du lieu. Puis :

```sh
python reconstruire.py                              # le jeu
(cd work && python chapitre/carte.py)               # la carte
python work/chapitre/filmchapitre.py film.mp4       # la vidéo
python verifier.py                                  # tous les contrôles, dont checkchapitre.py
```

Portées à respecter : [la consigne](chapitre-1-consigne.md). S'y ajoute ceci, constaté en construisant : un rebord ne s'attrape que s'il fait au moins
68 de large et 32 d'épaisseur, et il faut environ 30 de recul pour ne pas s'y cogner la tête.

La caméra (`chCamera`, dans `work/chapitre.js`) suit les appuis, pas les sauts : immobile verticalement pendant un saut sur sol plat,
elle ne monte en l'air que dans les rebonds de mur en mur.
