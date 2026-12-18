# Bestiaire de Sillage

Ce bestiaire classe les ennemis selon leur **exigence** : ce qu'un ennemi demande au joueur pour être vaincu sans s'épuiser. Il sert à deux choses : ranger chaque ennemi au bon endroit du jeu et régler un nouvel ennemi avant même de le dessiner.

L'exigence se mesure, elle ne se devine pas. Chaque ennemi reçoit une note de 0 à 4 sur six critères, calculée à partir de ses réglages (préavis, nombre de menaces, points de vie…) et des capacités réelles du personnage. La somme, sur 24, donne son rang.

## Les capacités du personnage, base de toutes les mesures

| Capacité | Valeur (V58) |
| --- | --- |
| Échelles | héroïne ×1 (pixel de référence), adversaires à ×1,5 : leurs pixels valent 1,5 pixel de l'héroïne (V60) |
| Héroïne | 68 px de haut |
| Course | 316 px/s (395 px/s sous Fury) |
| Saut | 132 px de haut, environ 0,8 s en l'air |
| Dash | une charge au sol, une en vol par saut |
| Attaque | premier arc après 65 ms, second 180 ms après le deuxième appui, portée 60 puis 94 px |
| Largeur du corps | 34 px |
| Vie | 5 cœurs, 1,4 s d'invulnérabilité après un coup reçu |

Un humain réagit en 0,25 s environ. En comptant le temps de comprendre la menace, il faut au moins 0,45 s de préavis pour qu'une esquive reste possible. Aucun ennemi ne descend sous ce seuil.

## Les six critères

| Critère | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| **Préavis** : délai le plus court entre l'annonce d'une menace et son effet | 1,5 s et plus | 1 à 1,5 s | 0,7 à 1 s | 0,45 à 0,7 s | — (interdit sous 0,45 s) |
| **Marge** : place sûre la plus étroite qu'il faut atteindre | 200 px et plus | 120 à 200 px | 70 à 120 px | 40 à 70 px | moins de 40 px, ou un seul instant juste |
| **Densité** : menaces actives en même temps | 1 | 2 ou 3 | 4 à 6 | 7 à 9 | 10 et plus |
| **Mobilité** : mouvements indispensables | course | saut | saut et corniches | dash, prise ou rebond mural | Fury, course murale ou enchaînement précis |
| **Endurance** : durée d'un combat bien mené | moins de 10 s | 10 à 25 s | 25 à 45 s | 45 à 90 s | plus de 90 s |
| **Sanction** : prix d'une erreur | aucun dégât | un demi-cœur ou un recul seul | un cœur | deux cœurs ou perte d'un appui (chute, recul dans le vide) | trois cœurs et plus ou retour lointain |

Une note se lit sur la situation la plus dure de l'ennemi, pas sur sa moyenne : un seul motif à 0,7 s de préavis suffit pour noter 2 au préavis.

## Les cinq rangs

Les rangs suivent la mer, comme le nom du jeu : du vent qui ride la surface à la lame qui la retourne.

| Rang | Score | Exigence | Ce que l'ennemi demande | Essais attendus |
| --- | --- | --- | --- | --- |
| **I · Brise** | 0 à 5 | Accessible | Courir, sauter, frapper. Une menace à la fois, bien annoncée. | 1 |
| **II · Courant** | 6 à 9 | Attentive | Alterner esquive et attaque, attendre son tour. | 1 ou 2 |
| **III · Houle** | 10 à 13 | Exigeante | Lire des motifs, choisir sa place, utiliser le décor. | 3 à 6 |
| **IV · Tempête** | 14 à 17 | Très exigeante | Combiner dash, appuis muraux et Fury sous pression continue. | 6 à 15 |
| **V · Lame de fond** | 18 à 24 | Extrême | Maîtrise complète, sans temps mort. Épreuves facultatives. | 15 et plus |

### Repères de réglage par rang

| Rang | Préavis minimal | Densité maximale | Points de vie | Pause entre deux attaques |
| --- | --- | --- | --- | --- |
| I · Brise | 1,5 s | 1 | 1 à 3 coups | longue, l'ennemi attend |
| II · Courant | 1 s | 3 | 4 à 10 coups | au moins 2 s |
| III · Houle | 0,7 s | 7 | 15 à 30 coups | 1,5 à 3 s |
| IV · Tempête | 0,5 s | 9 | 30 à 50 coups | moins de 1,5 s |
| V · Lame de fond | 0,45 s | libre | libre | aucune |

### Règles de cohérence

1. **Tout s'annonce.** Chaque menace a une forme, un son ou une marque au sol avant de toucher. Une menace invisible n'est jamais une question d'exigence, c'est une erreur.
2. **Deux pics au plus avant la Tempête.** Jusqu'au rang III, un ennemi ne prend 3 que dans deux critères au plus. Un ennemi rapide (préavis court) laisse de la place, un ennemi dense laisse du temps.
3. **Une phase, au plus un rang de plus.** Quand un boss change de phase, la phase suivante est notée à part et ne monte que d'un rang.
4. **Les ennemis ordinaires d'une zone restent sous leur boss**, d'un rang au moins. Le boss vérifie ce que la zone a appris.
5. **Une nouvelle capacité s'apprend dans un rang inférieur.** Un boss de Tempête qui exige la prise murale vient après un ennemi de Courant ou de Houle qui l'enseigne sans danger.
6. **Le jeu tranche.** La note fixe une intention ; le nombre d'essais réellement constaté la confirme. Si un ennemi de Houle demande quinze essais, on le règle ou on le reclasse.

## Fiches

### Le Gardien des météores · rang IV, Tempête (au seuil) · 14 sur 24

*Nom provisoire, à choisir. Prototype V57, attaque du personnage revue en V58, affiché à ×1,5 en V60 : 135 px de haut, pierres de 42, 60 et 87 px, 30 points de vie. Première arène de la salle grise, `/?boss`.*

Le boss flotte au-dessus de l'arène, bras croisés. Deux secondes après être apparu à l'écran, il ouvre les mains et fait tomber des météorites, puis se transforme et déclenche une seconde pluie. Il se frappe au sabre depuis la corniche haute de gauche, face au torse, ou depuis la corniche centrale, sous la cape.

| Critère | Note | Mesure |
| --- | --- | --- |
| Préavis | 2 | 0,75 s au plus court (une pierre visant une corniche haute), 1 à 1,3 s au sol, 1,45 s et plus pour le grand bloc |
| Marge | 2 | brèche d'environ 170 px dans le rideau, 150 px dans la tenaille avant la dernière pierre ; entre deux impacts voisins, 47 px seulement |
| Densité | 3 | 8 pierres simultanées dans le rideau (9 en seconde phase) |
| Mobilité | 2 | sauter l'onde de choc, monter sur les corniches pour frapper |
| Endurance | 3 | 30 coups à donner, environ 45 à 90 s de combat |
| Sanction | 2 | un cœur sur cinq (barème : un cœur = 2), recul, 1,4 s d'invulnérabilité ; on recommence à l'entrée de l'arène |
| **Total** | **14** | seuil du rang IV. Corrigé en V61 : la sanction avait été notée 1 au lieu de 2. Les essais de jeu diront s'il faut l'adoucir d'un point pour revenir en Houle (règle 6) |

Ses trois points forts (densité, endurance, sanction) restent compatibles avec la Tempête. Sous la moitié de sa vie, ses vagues sont plus fournies et ses pauses passent de 2,9 à 1,9 s : la seconde phase reste en Houle, à la limite de la Tempête.

| Motif | Quand | Préavis | Réponse attendue |
| --- | --- | --- | --- |
| Rideau | mains ouvertes | 1,2 à 1,35 s | rejoindre la brèche, à environ 240 px |
| Traque | mains ouvertes | 0,75 à 1 s, toutes les 0,3 s | ne pas s'arrêter de courir |
| Tenaille | mains ouvertes | 1 s | rester au centre, puis s'écarter de la dernière pierre |
| Grand bloc | transformation | 1,45 s et plus | s'éloigner, puis sauter l'onde de choc |
| Averse | transformation | 0,95 à 1,25 s | se faufiler, jamais deux pierres voisines à la fois |

Sous la nouvelle grille, la frappe se donne depuis le bord de la corniche haute de gauche (face au torse) ou depuis la corniche centrale, sous la cape.

**Pour le rendre plus accessible** (vers II) : 18 coups au lieu de 24, un rideau de cinq pierres, pas de traque sur les corniches.
**Pour une version Tempête** (variante tardive ou facultative) : préavis de 0,6 s, tenaille suivie d'une traque sans pause, deux cœurs par grand bloc.

Fichiers : `work/boss.js` (combat), `work/boss.py` (copie du GIF), `work/meteors.py` (pierres), `work/checkboss.py` (contrôles).

### Le Bretteur · rang III, Houle · 13 sur 24 (14 en seconde phase)

*Nom provisoire, à choisir. Prototype V59, copie au pixel près des 79 images du GIF, affichée à ×1,5 en V60 : 102 px de haut, une fois et demie l'héroïne. Seconde arène de la salle grise, `/?duel`.*

Un duel au sol. Une herse ferme l'arène quand il salue d'une levée de sabre. En garde, il pare tout coup venu de face : l'héroïne recule d'un pas, et deux parades d'affilée déclenchent sa riposte. On le touche pendant ses gestes et surtout pendant ses retours en garde. Avant chaque coup, la pointe de sa lame scintille (0,45 à 0,5 s). Parfois elle scintille pour rien : c'est une feinte.

| Critère | Note | Mesure |
| --- | --- | --- |
| Préavis | 3 | scintillement de 0,45 s avant la riposte, 0,5 s avant la coupe et le salto ; concentration de 0,84 s avant la ruée ; ombre d'arrivée pendant tout le salto (0,77 s) |
| Marge | 2 | la coupe porte à 175 px devant lui, le balayage à 135 px de chaque côté ; la ruée (66 px de haut) se franchit d'un saut lancé tôt |
| Densité | 1 | lui seul, plus l'onde de la frappe ; six étoiles filantes en seconde phase (note 2) |
| Mobilité | 2 | saut au bon moment (ruée, onde au sol), recul hors de portée, retour au contact |
| Endurance | 3 | 28 coups à donner, environ trois par ouverture, 60 à 90 s de combat |
| Sanction | 2 | un cœur sur cinq (barème : un cœur = 2), recul, 1,4 s d'invulnérabilité ; on recommence à l'entrée de son arène |
| **Total** | **13** | haut du rang III : exigeant par la lecture plus que par la quantité. Corrigé en V61 : la sanction avait été notée 1 au lieu de 2 |

Ce qui fait sa difficulté n'apparaît qu'en partie dans la note : il faut lire ses feintes et respecter sa parade. Les essais de jeu diront s'il doit monter d'un rang (règle 6).

| Geste | Images du GIF | Préavis | Réponse attendue |
| --- | --- | --- | --- |
| Salut | 72 à 78 | — | se placer |
| Coupe céleste | 3 à 11 | 0,5 s | reculer hors de portée (175 px), puis frapper pendant le retour |
| Balayage tournant | 12 à 21 | 0,45 s | s'écarter de 135 px, frapper quand il se relève |
| Concentration puis ruée | 22 à 35, puis 36 à 50 | 0,84 s | sauter tôt au passage ; elle traverse 260 à 520 px en 0,72 s |
| Salto puis frappe au sol | 51 à 61, puis 62 à 71 | 0,5 s et ombre d'arrivée | quitter l'ombre, sauter l'onde, frapper pendant le retour |
| Feinte | 2 (scintillement) | 0,55 s | ne pas frapper sa garde |
| Chancellement | 22 et 23 | — | après quatre coups en moins de 1,8 s (une fois toutes les 7 s) ; sinon, trois coups déclenchent un balayage |

En seconde phase (14 coups restants), il joue une fois sur trois l'animation entière du GIF, dans l'ordre : coupe, balayage, concentration, ruée, salto, frappe et retour. Après une ruée, il enchaîne toujours salto et frappe, et la coupe fait tomber six étoiles. Ses pauses passent de 0,75 à 0,45 s.

**Pour le rendre plus accessible** (vers II) : pas de feinte, préavis de 0,6 s, 20 coups.
**Pour une version Tempête** : enchaînement complet une fois sur deux, préavis de 0,45 s partout, parade aussi de dos.

Fichiers : `work/duel.js` (combat), `work/duel.py` (copie du GIF, zones de coup relevées image par image), `work/checkduel.py` (contrôles).

La V67 conserve les rangs et les PV. [Profils et situations de test](IMPACTS.md).

### Le Fauche-Astre · rang III, Houle (haut du rang) · 13 sur 24

*Duelliste du monde du feu, V63, rendu plus offensif en V64, saut de survie en V65. Trois planches du joueur (`references/fauche-astre-0*.png`). Ce sont des dessins de 768 × 512 pixels agrandis ×2, relus pixel par pixel par `work/faucheastre.py`. Il est affiché à ×1, un pixel du dessin pour un pixel de l'héroïne : 56 × 98 px au repos, presque la taille du Bretteur. Il se trouve sur la terrasse qui suit l'arène du Bretteur (4600 à 5440). La porte de la terrasse s'ouvre quand le Bretteur tombe ; `/?fauche` y mène directement.*

Il garde ses distances : il court vers l'héroïne si elle s'éloigne et saute en arrière si elle le colle. Il lit sa position et répond par un geste, toujours annoncé par le scintillement de sa lame :
- fauchage à mi-distance ;
- frappe lourde au contact ;
- ascension contre un saut ;
- charge, de loin comme à mi-distance ;
- revers si l'on passe derrière lui.

V64 : ses coups tracent de grands arcs blancs, comme ceux de l'héroïne. La zone blanche est la zone qui blesse, bien au-delà de la lame dessinée. Sa charge file à 980 px/s sur 380 px et laisse une entaille blanche sur toute sa trajectoire ; au freinage, un croissant vertical tranche devant lui.

Il enchaîne souvent ses gestes :

| Enchaînement | Gestes |
| --- | --- |
| Moisson | fauchage, fauchage, revers (un fauchage de plus en seconde phase) |
| Ruée | charges en aller-retour (trois en seconde phase) |
| Tempête | frappe lourde puis fauchage |
| Ciel | ascension puis frappe lourde |
| Brèche | saut arrière puis charge |
| Éclair | charge puis fauchage |

Chaque geste d'un enchaînement garde son préavis. L'ouverture ne vient qu'à la fin.

Pendant un préavis, un coup porte mais ne l'interrompt pas. Quatre points d'équilibre pris dans ses ouvertures le mettent à genoux 1,6 s ; la lame plantée de la frappe lourde compte double.

**Saut de survie (V65).** Au septième coup reçu d'affilée (moins d'une seconde entre deux coups, un peu moins de la moitié de sa vie), il bondit en arrière, hors d'atteinte : environ 230 px, 51 px de haut. Dos au mur, il se retourne et passe par-dessus l'héroïne. Il n'en fait pas plus d'un toutes les 4 s. Une fois sur deux (sept sur dix en seconde phase), il reprend la main par une charge en retombant. Son petit recul d'espacement est désormais un vrai saut, lui aussi : 29 px de haut, et il se punit.

Il retient les habitudes de l'héroïne sur huit secondes : s'il la voit sauter, il prépare l'ascension ; si elle reste loin, il charge ; si elle se colle, il frappe ou recule. Ses pauses durent 0,75 s, puis 0,5 s sous la moitié de sa vie.

| Critère | Note | Mesure |
| --- | --- | --- |
| Préavis | 3 | revers 0,46 s ; ascension 0,47 s ; fauchage 0,48 s ; charge 0,56 s ; frappe 0,57 s |
| Marge | 2 | l'arc du fauchage porte à environ 100 px devant lui, pas compris, et monte au-dessus de sa tête ; la charge (380 px) se saute en partant tôt |
| Densité | 1 | lui, ses arcs, l'onde de choc de la frappe et l'entaille de la charge, jamais plus de trois à la fois |
| Mobilité | 2 | sauter les charges successives et l'onde, reculer hors des arcs, revenir dans l'ouverture |
| Endurance | 3 | 16 coups ; plus de 45 s de combat, car les ouvertures n'arrivent qu'en fin d'enchaînement et le saut de survie coupe les longues séries |
| Sanction | 2 | un cœur, recul ; on recommence à l'entrée de la terrasse |
| **Total** | **13** | haut du rang III. Deux pics (préavis, endurance), le maximum de la règle 2 ; sous le Gardien (IV), comme le veut la règle 4 |

Son rythme (pauses sous 1,5 s, enchaînements) est déjà celui de la Tempête. Seuls ses préavis et sa vie le gardent en Houle. Les essais de jeu diront s'il faut le reclasser (règle 6).

| Geste | Images | Préavis | Réponse attendue | Ouverture (geste seul) |
| --- | --- | --- | --- | --- |
| Fauchage | fauchage 1 à 6, arc blanc | 0,48 s | reculer hors de l'arc | 0,29 s |
| Frappe lourde | frappe 1 à 6, arc et onde au sol | 0,57 s | s'écarter, sauter l'onde | 1 s, lame plantée |
| Ascension | ascension 1 à 6, arc montant | 0,47 s | ne pas lui tomber dessus | 0,38 s, accroupi |
| Charge | charge 1 à 6, entaille, coupe de sortie | 0,56 s | la sauter tôt | 0,32 s après le freinage |
| Revers | revers 2 à 6, arc tournant | 0,46 s | frapper deux fois puis partir | 0,24 s |
| Déséquilibre | déséquilibre 1 à 6 | — | frapper librement | 1,6 s à genoux |

Fluidité : la deuxième image du déséquilibre, une pose à demi penchée, sert d'intermédiaire entre la garde et l'accroupi, à l'aller comme au retour. Les pas en avant, la charge et le saut arrière sont portés par le jeu.

**Pour le rendre plus accessible** (vers II) : 10 coups, aucun préavis sous 0,7 s, pas d'enchaînement, arcs réduits à la lame.
**Pour une version Tempête** : enchaînements sans pause, pauses de 0,4 s, revers sans délai.

Fichiers :
- `work/fauche.js` : comportement, arcs, entaille, enchaînements ;
- `work/faucheastre.py` : relecture, netteté, stabilisation, zones de contact ;
- `work/checkfauche.py` : contrôles ;
- `work/filmfauche.py` : films ;
- `work/echelles.py` : planche d'échelles.

En V67, le Fauche-Astre conserve la mémoire du dernier arc à travers ses changements de pose. La rupture de posture suspend le jeu 50 ms. Sa mort dissipe ses ondes et arcs actifs.

### Le Bastion · rang II, Courant (haut du rang) · 9 sur 24

En V67, un blocage à 0,25 PV déclenche la mort avant toute riposte. Quand toutes les attaques proches sont en recharge, il observe pendant 0,3 s.

*Créature blindée du monde du feu, V66. Trois planches du joueur (`references/bastion-0*.png`), relues sur une grille de 2,37 points par pixel par `work/bastion.py`. Il mesure 76 × 56 pixels au repos, affiché à ×1 : moins haut que l'héroïne, nettement plus petit que le Fauche-Astre. Il occupe le passage qui suit la terrasse du Fauche-Astre (5440 à 6280), derrière une porte qui s'ouvre à la chute du Fauche-Astre ; `/?bastion` y mène directement.*

Lourd et défensif, ce n'est pas un Scarabraise plus lent. Il observe, s'approche pas à pas (marche à à-coups, 44 px/s) et se tourne avec un temps de retard. Il choisit son attaque selon la distance :
- **pilon** à mi-distance ;
- **poussée** ou **balayage** de près ;
- **charge** de loin.

Il ne répète pas volontiers la même attaque, et chacune a son temps de récupération.

Sous une pression soutenue (deux attaques de l'héroïne en 1,6 s), il se met parfois en garde, au plus toutes les 5 s, pour 1,3 à 2,1 s :
- la pince-bouclier descend devant le noyau ;
- les coups de face sont bloqués : un quart de dégât, animation de blocage, l'héroïne est repoussée ;
- après deux blocages, il peut répondre d'un coup de bouclier ;
- cinq blocages brisent la garde : la pince s'affaisse, le noyau est exposé 1,4 s ;
- de dos, la garde ne protège pas.

Après le pilon, la charge ou un bris de garde, son noyau exposé prend double dégât. Son corps massif repousse l'héroïne au sol ; on peut toujours le franchir d'un saut.

| Critère | Note | Mesure |
| --- | --- | --- |
| Préavis | 3 | poussée 0,46 s ; balayage 0,47 s ; charge 0,76 s ; pilon 0,78 s |
| Marge | 2 | le halo du pilon porte à environ 66 px devant lui ; la charge (360 px) et le balayage (bas) se sautent |
| Densité | 0 | lui seul, une menace à la fois |
| Mobilité | 1 | sauter le balayage et la charge, le contourner |
| Endurance | 1 | 22 points de vie, double dégât sur le noyau exposé ; une vingtaine de secondes |
| Sanction | 2 | un cœur ; la poussée et la charge projettent l'héroïne plus loin |
| **Total** | **9** | haut du rang II : il apprend à attendre son tour et à punir une ouverture, avant les duellistes de Houle |

| Geste | Images | Préavis | Réponse attendue | Ouverture |
| --- | --- | --- | --- | --- |
| Pilon | pilon 1 à 5, puis ouverture 2 à 6 | 0,78 s, gemme qui s'allume | reculer hors du halo | 0,89 s, noyau exposé |
| Poussée | poussée 1 à 6 | 0,46 s | ne pas rester collée | 0,19 s |
| Charge | charge 1 à 6 | 0,76 s, direction verrouillée | la sauter | 0,48 s après le freinage, noyau exposé |
| Balayage | balayage 1 à 6 | 0,47 s | sauter | 0,21 s |
| Garde | garde 1 à 6, blocage 1 à 6 | — | le contourner, ou briser la garde | — |
| Bris de garde | bris 1 à 6 | — | frapper le noyau | 1,4 s |
| Mort | mort 1 à 6 | — | — | les débris restent environ 3 s, puis s'effacent avec des braises |

**Pour le rendre plus accessible** (vers I) : pas de charge, 14 points de vie, garde plus rare.
**Pour une version Houle** : garde plus fréquente avec coup de bouclier systématique, pilon suivi d'une charge.

Fichiers :
- `work/bastion.js` : comportement ;
- `work/bastion.py` : relecture et grille ;
- `work/checkbastion.py` : contrôles ;
- `work/filmbastion.py` : films ;
- `work/echelles.py bastion` : planche de tailles.

### Le Scarabraise · rang I, Brise · 5 sur 24 (6 quand deux sont en vue)

*Ennemi de base du monde du feu, prototype V61, redessiné plus petit et plus net en V62. Planche du joueur (`references/scarabraise.png`) remise sur une grille de 4,2 points : corps de 29 × 19 pixels, affiché à ×1,5 (44 × 29 px), sous la hanche de l'héroïne (43 % de sa hauteur, contre 53 × 35 px en V61). Palette de 11 couleurs, teintes stabilisées d'une image à l'autre pour qu'aucun pixel ne clignote. Quatre sur la route de l'arène du Gardien ; `/?scarabees` pour les voir en test automatique.*

Il patrouille son rebord sans jamais le quitter. S'il voit l'héroïne de face sur son niveau (230 px), il se tourne vers elle, gratte le sol et prépare sa charge pendant 1 s, puis fonce à 330 px/s jusqu'au bout de sa piste. Il freine dans la poussière et reste vulnérable 1,1 s. Seules la charge et la glissade du freinage blessent ; on peut le croiser à pied quand il marche. Trois coups au sabre le brisent en braises.

| Critère | Note | Mesure |
| --- | --- | --- |
| Préavis | 1 | 1 s de préparation (six images de 150 ms et une pause) avec deux bouffées de poussière |
| Marge | 1 | la charge balaie sa piste ; on l'évite en sautant (29 px de haut, plus facile qu'en V61) ou en quittant son rebord. Sous un plafond bas, il faut fuir |
| Densité | 0 | seul ; 1 quand deux sont en vue dans le couloir |
| Mobilité | 1 | un saut au bon moment |
| Endurance | 0 | 3 coups, quelques secondes |
| Sanction | 2 | un cœur, recul |
| **Total** | **5** | rang I : il apprend à lire une préparation et à punir un freinage |

| Animation | Images | Durée | Rôle |
| --- | --- | --- | --- |
| Repos | 6 | 150 ms | respiration, cornes qui se lèvent |
| Marche | 6 | 105 ms | patrouille à 34 px/s |
| Préparation | 6 | 150 ms, puis 100 ms tenue | l'annonce de la charge, poussière aux images 4 et 6 |
| Charge | 2 d'élan, puis 4 en boucle | 55 ms | traits de vitesse, poussière ; la boucle tourne sur les images 3 à 6 (corps bas) |
| Freinage | 6 | 80 ms | glissade de 30 à 60 px, poussière crème |
| Dégâts | 6 | 55 ms | éclair blanc, étincelles, recul |
| Mort | 6 | 95 ms | effondrement, débris, braises, fondu de 1,4 s |

Le rang ne bouge pas en V62 : la créature rapetisse, mais aucune mesure ne change de case (la charge reste à sauter, le préavis à 1 s, un cœur de sanction). Elle reste l'ennemi d'entrée du monde du feu.

Fichiers : `work/scarab.js` (comportement), `work/scarabraise.py` (remise sur grille et stabilisation), `work/checkscarab.py` (contrôles, dont le taux de clignotement), `work/filmscarab.py` (films, dont `avant-apres`).

## Places à prendre

Pistes pour remplir les rangs autour du Gardien, à valider avec les planches de référence :

- **I · Brise.** Le Scarabraise. D'autres petites bêtes du feu pourront l'accompagner : un ennemi lent qui avance vers le joueur et tombe en un ou deux coups, pour apprendre la portée de l'attaque.
- **II · Courant.** Le Bastion. Un tireur posté qui annonce son tir une seconde à l'avance et reste vulnérable après. Il apprend l'alternance esquive et attaque, utile contre la Traque.
- **III · Houle.** Le Bretteur, le Fauche-Astre.
- **IV · Tempête.** Le Gardien des météores, au seuil. Un adversaire qui pare de face comme de dos et oblige à le déborder par un rebond mural, ou le Bretteur dans sa version Tempête.
- **V · Lame de fond.** Le Gardien en épreuve facultative, ses deux pluies enchaînées sans pause.

Pour classer un nouvel ennemi : relever ses six mesures, noter chaque critère, vérifier les règles de cohérence, puis ajouter sa fiche dans l'ordre des rangs.
