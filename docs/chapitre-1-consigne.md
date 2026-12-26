# Consigne : le premier chapitre en blocs gris

Écrite le 23 décembre 2026 à la demande de Raph, pour une conversation neuve partant de `main`.

## Le but

Construire **tout le premier chapitre de S1LLAGE en blocs gris**, jouable du début à la fin : le squelette sur lequel on posera ensuite
le décor, les ennemis, les marchands et l'histoire. Raph doit pouvoir le parcourir et juger le monde sans qu'aucun dessin ne l'aide ni ne le trompe.
Si un endroit est ennuyeux, confus ou injuste en gris, il le restera une fois peint.

**Rien n'est là par hasard** : pour chaque plateforme, vide, bâtiment ou recoin, on sait dire à quoi il sert. Sinon, on l'enlève.

Le jeu est **uniquement en 2D, vu de côté**. Tout se lit dans ce plan : pas de rue qui part vers le fond, pas de chemin derrière un bâtiment,
pas de perspective. La profondeur ne vient que des plans de décor, qui ne se touchent pas.

## Le chapitre

Du bas vers le haut :

1. **Le Village**, tout en bas. Hutte du médecin (on s'y réveille après une défaite), marchands (les acheteurs principaux), armes, vêtements,
   fournitures, habitants, sortie vers la Vallée. L'emplacement d'où l'on voit la Couronne au loin. Petit, chaud, agréable à retraverser dix fois.
2. **La Vallée des Dormeurs en entier**, une longue montée : premières ruines, premières pièces, le Dormeur, des détours, un passage difficile en fin de parcours.
3. **La première station**, but du chapitre : elle réchauffe, sert de reprise et ramène au village.
4. **Le seuil de la Ville en gradins** : on voit la suite, on ne peut pas encore y entrer. Le chapitre finit là.

La traversée peinte actuelle (`/?vallee&jeu`, 20 secondes) reste intacte à son adresse. Ses cinq temps (Arche, Lagon, Pont, cabine, seuil) sont une bonne matière à reprendre en gris.

Ordre de grandeur : une quarantaine à une soixantaine d'écrans utiles, retours et détours compris. Ne pas allonger pour remplir.
Le plan du monde vise environ 1 h 15 dans la Vallée, combats et retours compris : donner une estimation honnête, présentée comme telle.

## À lire avant de concevoir

`docs/jeu.md` (le jeu par Raph), `docs/monde.md` et sa carte, `work/vallee/DIRECTION.md`, `docs/bestiaire.md` (barème), `work/vallee/RELAIS.md`.
Dans le code : `work/vallee.js` (blocs, vides, dernier appui sûr, caméra), `work/brut.js` (affichage), `work/room.js` (mouvements),
`work/essai_combat.js` (bon modèle de mode isolé en blocs gris), `work/vallee/parcours.py` (joueur automatique).

## Ce que l'héroïne sait faire

Mesuré dans le moteur, réglages de la Vallée, en unités du moteur (**2 unités = 1 pixel de l'image** ; un écran fait 640 × 360 unités).
Les portées sont données de centre à centre, en partant du tout dernier bord : ce sont des **maximums, pas des tailles à donner aux vides**.

| Geste | Maximum mesuré |
|---|---|
| Course | 316 par seconde (395 sous Fury) |
| Hauteur d'un saut | 132 |
| Rebord atteint en un saut, en s'y accrochant | 180 |
| Saut en longueur, arrivée au même niveau | 261 (326 sous Fury) |
| Saut en longueur, arrivée 80 plus haut / 100 plus bas | 213 / 305 |
| Saut puis dash en vol, même niveau (dash retiré le 26 décembre 2026) | 475 |
| Saut puis dash, arrivée 80 plus haut / 100 plus bas | 436 / 508 |
| Monter entre deux murs par rebonds | écart de 60 à 260 ; limite vers 300 ; impossible à 340 |
| Passage debout / en glissade | 78 de haut / 34 de haut |

Un seul mur ne se remonte pas en sautant dessus à répétition. La prise tient 1,4 s. Le corps fait 34 de large et 76 de haut.
Le franchissement d'une marche ne se déclenche que si elle fait **exactement 56** de haut et au moins 70 de large ; en dessous de 8, elle se monte en marchant.
Une grille de 8 unités convient à ces cotes et à un futur éditeur de niveaux.

Le chemin principal doit garder de la marge sur ces valeurs, surtout au début. Les passages proches du maximum vont aux détours facultatifs et à l'épreuve finale.
Le chemin principal n'exige jamais Fury.

## Comment le concevoir

- **Un fil clair.** On monte vers la station. Depuis n'importe quel endroit, le joueur devine où aller, et voit parfois où il ira plus tard.
- **Chaque lieu a une idée**, un nom provisoire et une silhouette différente. Deux lieux voisins ne se jouent pas pareil.
- **Apprendre en jouant.** Chaque geste arrive d'abord sans danger, puis avec un vide, puis combiné. Aucun texte d'explication.
  L'épreuve finale ne demande que des gestes déjà appris.
- **Le rythme** voulu par Raph, en ordre d'idée : 40 % d'exploration, 30 % de voltige, 30 % de combat, avec de vrais moments calmes où l'on regarde.
- **Des détours qui valent le coup.** Un recoin contient quelque chose, ou montre quelque chose. Le butin est d'autant meilleur que le détour est risqué.
- **Des raccourcis qui s'ouvrent depuis le haut** : le trajet village-ruines raccourcit à mesure qu'on progresse. Le choix « redescendre vendre ou continuer chargée » doit exister dans la forme même du niveau.
- **Le retour compte autant que l'aller.** Tout le chemin principal se fait dans les deux sens. Aucun endroit ne coince la joueuse ou le joueur.
- **La suite est prévue.** Quelques passages visibles et fermés, réservés à plus tard. Noter l'emplacement et l'intérêt ; laisser le moyen de les ouvrir « à définir par Raph » s'il n'est pas dans les documents.
- **Les combats ont leur terrain** : largeur, hauteur libre, échappatoires, corniches, selon le rang prévu (I, puis II au plus). Jamais une arène posée sur un simple couloir.

## Ce qu'on voit

Uniquement des **gris**, l'héroïne actuelle exceptée. Les familles se reconnaissent sans légende, par la valeur, le contour et la trame :

- le **sol et les murs** qui portent, les plus lisibles, avec un bord supérieur net ;
- les **vides et dangers** ;
- les **futurs décors**, en grandes formes simplifiées qui ne portent pas : maisons, tours, arches, pylônes, câbles, Dormeur, arbres, au bon endroit et à la bonne taille. Un bâtiment est une silhouette, pas une boîte au hasard ;
- les **éléments d'usage** : marchand, médecin, butin, levier, porte, station, reprise ;
- les **ennemis prévus**, simples silhouettes neutres et inoffensives, avec leur zone de ronde et leur rang ;
- le **fond lointain**, très clair, avec la Couronne.

Chaque élément porte un nom court. Une touche affiche ou cache les noms, une autre les repères de conception (trajets, zones de combat, cadres de caméra). Noms cachés, l'image reste propre.
Un décor ne doit jamais ressembler à une plateforme, ni une plateforme à un décor.

## Ce qui marche, ce qui est seulement placé

**Marche vraiment** : les déplacements, les chutes avec retour au dernier appui sûr, les portes, leviers, raccourcis et mécanismes nécessaires au parcours, la station qui s'allume et ramène au village, une reprise au dernier repère.
**Seulement placé et nommé** : marchands, médecin, butin, ennemis, dialogues, froid.
**Hors sujet** : argent, inventaire, sauvegarde sur disque, combat, sons nouveaux, décor peint, dessins d'ennemis, éditeur, changement des mouvements.

## Technique

- Un mode à part, `/?vallee&jeu&chapitre`, inerte sans son mot. La salle grise reste identique au pixel près ; la Vallée peinte, l'essai de combat et le menu ne changent pas.
- **Le niveau est une donnée, pas du code** : un fichier lisible par lieu, avec géométrie, décors, éléments, liens entre lieux et intention. Changer une plateforme ne demande pas de toucher au moteur. Le même fichier produit le jeu, la carte et les contrôles.
- `work/game.html` et `output/index.html` sont produits : passer par `work/assemble.py` et `reconstruire.py`. Dans la Vallée, les blocs sont relus depuis `VDATA.lieu.blocs` à chaque pas : c'est là qu'il faut agir, pas dans `blocks`.
- **La caméra** est le point délicat. Elle suit aujourd'hui une hauteur fixée d'avance selon x, ce qui ne suffit plus quand on monte et qu'on repasse au-dessus de soi. Le tremblement du décor est le défaut que Raph a le plus souvent refusé : plans posés au pixel, aucun mouvement vertical pendant un saut sur sol plat, et la zone d'arrivée toujours visible avant un saut ou une descente.

## Déroulé

1. Écrire le plan dans `docs/chapitre-1.md` : le parcours, chaque lieu en quelques lignes (idée, gestes, danger, récompense, ce qu'il prépare), les liens et les raccourcis. Relire ce plan contre `docs/jeu.md` et corriger ses faiblesses avant de construire.
2. Construire un premier lieu complet, caméra comprise, et le vérifier en mouvement. Puis tous les autres.
3. Produire la carte du chapitre entier à partir des données, la montrer à Raph dès qu'elle est parlante, **et continuer sans attendre**.
4. Rejouer l'ensemble, retirer ce qui ne sert pas, corriger, recommencer jusqu'à ce que les preuves ci-dessous tiennent.

Pour ce travail, Raph demande le chapitre complet : la règle « une petite étape, puis attendre » du `CLAUDE.md` ne s'applique pas entre les lieux.
Trancher soi-même les détails et les noter. Ne s'arrêter que si une décision change l'histoire ou le périmètre.
Enregistrer et pousser la branche à chaque lieu terminé.

## C'est fini quand

- Un joueur automatique passant par les vraies commandes va du village à la station, puis revient, sans tricher ni se téléporter.
- Chaque détour et chaque butin est atteint de la même façon, et l'on peut en repartir.
- Un contrôle vérifie que tout saut du chemin principal garde sa marge, que rien n'enferme l'héroïne, qu'aucun élément ne flotte ou ne chevauche un autre par erreur, et que tout élément a un nom et une raison.
- Un contrôle vérifie la stabilité de la caméra dans les montées, les descentes et les changements de lieu.
- Chaque lieu a été **regardé** en image, noms cachés puis affichés, et les défauts vus ont été corrigés.
- Tous les contrôles existants sont verts (`python verifier.py`), et les nouveaux y sont ajoutés.

## À remettre à Raph

La carte annotée, une vidéo du parcours à vitesse réelle, l'adresse du mode et les touches. En français simple et court : ce qui est construit, les choix faits à sa place,
ce qui n'a pas été vérifié, et trois endroits précis où son avis compte le plus. Mettre `ETAT.md` à jour.
Demander son accord avant de fusionner dans `main` ou de publier sur le lien public.
