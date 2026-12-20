# Vallée des Dormeurs · prototype `?vallee`

Première sous-zone jouable de Sillage, avec trois cadrages comparables à tout moment.
Point d'entrée : `index.html?vallee` (options : `&vue=A|B|C`, `&capture`, `&entier`, `&volumes`).

## Deux compositions comparées

| | La paume | La colonnade (retenue) |
| --- | --- | --- |
| Idée | La main est dans le plan de jeu : on court dans sa paume. | La main est au loin, dans le lac ; ses doigts prolongent une colonnade. |
| Silhouette de l'héroïne | Mauve sur mauve, peu lisible. | Toujours sur le ciel, le lac ou la pierre claire. |
| Plaisir du mouvement | Paume plate, peu de relief. | Strates, fûts, tablier d'arche, gué : relief varié. |
| Révélation | Immédiate, le secret est éventé. | Progressive, par la parallaxe : la digue glisse et dévoile la paume. |
| Trois cadrages | Main trop petite face à l'héroïne. | Main fixe dans le monde, environ un tiers de la vue B au belvédère. |

## Intention

Une grève froide au matin, un lac immobile, des ruines dont on ne sait plus qui les a bâties.
À distance, quatre colonnes enneigées sur une digue. En grimpant sur les fûts brisés du parvis, on voit
la digue glisser plus vite que le fond et découvrir une paume, un pouce : une main. Au belvédère, après
l'arche, le soleil se couche derrière l'index. Le lieu pousse vers l'est (pin plié par le vent, poudreuse,
volée d'oiseaux, empreintes) et s'ouvre sur un col.

- **Motif architectural** : le rythme des phalanges. Colonnade de la digue au pas des doigts (31 px), fûts
  du parvis en quatre hauteurs comme quatre doigts (petit, moyen, grand, moyen), intrados de l'arche qui
  reprend le creux d'une paume, même bandeau de neige sur la pierre taillée et sur la peau minérale.
- **Moment le plus fort** : le belvédère (x = 2950). L'arche à gauche, le pin, la main entière à droite,
  le soleil crème mangé par l'index.
- **Secret** : une arête calme de la chaîne (plan `chaine`, u = 560 à 900) peut se lire comme un profil
  couché ; rien ne la désigne.

## Palette

Ciel en six bandes, du rose froid `#ee98b0` à l'abricot `#fbd3c3` ; soleil `#fdeaa8`. Lointains lavande
(`#ecd0e3`, `#d3c9ec`). Lac rose `#e2a9c3` à `#b085b6`. Main `#b994c1` (ombre `#9d7db4`, liseré `#d4b3d3`).
Plan de jeu : schiste cobalt `#2a3584` à `#1a215a`, pierre taillée violette `#574f94`, neige `#f5f2fb`
et `#bdb5e2`. Turquoise réservé à la lèvre de glace des berges et aux glaçons sous la clef de l'arche.
Les cheveux crème de l'héroïne restent la valeur la plus claire après le soleil ; la neige est froide.

## Trajet et coupe (pixels de l'héroïne, y vers le bas, voir `plans/coupe.png`)

| x | Élément | Dessus | Rôle |
| --- | --- | --- | --- |
| < 40 | Falaise en gradins (200 à 330 px) | −200 | Limite gauche, hors de portée |
| 40 à 700 | Grève, roseaux | 0 | Départ à 150, élan : 660 px |
| 700 à 1060 | Strate | −56 | Voltige en course |
| 1060 à 1200 | Anse | eau | Saut de 140 px, reprise sur la rive |
| 1200 à 1640 | Strates | −56, −112 | Voltige |
| 1640 à 2380 | Parvis dallé, 4 fûts de 84 px | −112 ; −168, −212, −232, −200 | Sauts de fût en fût, sol sûr dessous |
| 2380 à 2760 | Culées et tablier de l'arche | −224 | Course au-dessus du chenal |
| 2760 à 3120 | Belvédère, pin plié | −224 | Arrêt, la main |
| 3120 à 3360 | Marches rongées | −168, −112, −56 | Descente ; voltiges au retour |
| 3360 à 4160 | Rive et gué (pierres de 120 et 140 px) | 0, −16, −40 | Sauts de 120 px sur l'eau |
| 4160 à 4540 | Grève de sortie, empreintes, entrée du col | 0, −56 | Voltige |
| > 4660 | Le col | −112 | Sortie : fondu bref, retour au départ |

Toutes les marches font exactement 56 px : le moteur déclenche alors la voltige en course, à l'aller comme
au retour. Les vides sont franchissables par un saut bref (180 px) comme par un saut complet (249 px) pris
au bord. Aucun saut à l'aveugle : la réception suivante est dans la vue A, même au sommet d'un saut.

## Plans

| Plan | Parallaxe x / y | Contenu |
| --- | --- | --- |
| `ciel` | 0,03 / 0,02 | Bandes, soleil, traînées |
| `loin` | 0,08 / 0,05 | Lointains en aplat |
| `chaine` | 0,16 / 0,10 | Chaîne lavande, l'arête couchée |
| `lac` | 0,40 / 0,30 | Lac, reflets, la main, fragments d'autres dormeurs |
| `digue` | 0,72 / 0,34 | Môle ajouré, colonnade, tambour couché, col |
| `jeu` | 1 / 1 | Terrain (bord visible = collision), arche, eau, pin, roseaux |

La parallaxe verticale des plans lointains est plus faible : la digue garde la paume cachée quand on grimpe.
Animé par le jeu : tirets brisés sous le soleil, poudreuse sur deux crêtes, volée qui quitte les doigts quand
on atteint l'arche (le dernier oisillon bat plus vite), reflet interrompu de l'héroïne dans l'eau du plan de jeu.

## Fichiers

- `work/vallee/lieu.py` : géométrie, eaux, points de reprise, plans (source unique).
- `work/vallee/peindre.py` : peinture des plans par code (`python vallee/peindre.py [plan…]`).
- `work/vallee/paquet.py` : rassemble lieu, plans et images pour `build.py`.
- `work/vallee.js` : prototype (cadrages, caméra, rendu, eau, oiseaux, commandes de comparaison).
- `work/paint.js` : `drawHeroine`, `renderHud`, `renderHints` extraits de `render` (rendu de la salle grise inchangé, vérifié au pixel).
- `work/checkvallee.py` (dans `verifier.py`), `work/vallee/captures.py`.

Reconstruire : depuis `work`, `python vallee/lieu.py && python vallee/peindre.py`, puis `python reconstruire.py`
à la racine. Retirer le prototype : supprimer `vallee.js`, `vallee/`, `checkvallee.py`, la ligne
`/*@vallee.js@*/` et son remplacement dans `assemble.py`, le bloc « vallée » de `build.py` et la ligne de
`verifier.py`.
