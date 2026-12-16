# Bestiaire de Sillage

Ce bestiaire classe les ennemis selon leur **exigence** : ce qu'un ennemi demande au joueur pour être vaincu sans s'épuiser. Il sert à deux choses : ranger chaque ennemi au bon endroit du jeu et régler un nouvel ennemi avant même de le dessiner.

L'exigence se mesure, elle ne se devine pas. Chaque ennemi reçoit une note de 0 à 4 sur six critères, calculée à partir de ses réglages (préavis, nombre de menaces, points de vie…) et des capacités réelles du personnage. La somme, sur 24, donne son rang.

## Les capacités du personnage, base de toutes les mesures

| Capacité | Valeur (V58) |
| --- | --- |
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

### Le Gardien des météores · rang III, Houle · 13 sur 24

*Nom provisoire, à choisir. Prototype V57, attaque du personnage revue en V58. Arène de la salle grise, `/?boss`.*

Le boss flotte au-dessus de l'arène, bras croisés. Deux secondes après être apparu à l'écran, il ouvre les mains et fait tomber des météorites, puis se transforme et déclenche une seconde pluie. Il se frappe au sabre depuis la corniche haute de gauche, face au torse, ou depuis la corniche centrale, sous la cape.

| Critère | Note | Mesure |
| --- | --- | --- |
| Préavis | 2 | 0,75 s au plus court (une pierre visant une corniche haute), 1 à 1,3 s au sol, 1,45 s et plus pour le grand bloc |
| Marge | 2 | environ 70 px entre deux impacts voisins d'un rideau, 150 px dans la tenaille avant la dernière pierre |
| Densité | 3 | 7 pierres simultanées dans le rideau |
| Mobilité | 2 | sauter l'onde de choc, monter sur les corniches pour frapper |
| Endurance | 3 | 24 coups à donner, environ 45 à 90 s de combat |
| Sanction | 1 | un cœur sur cinq, recul, 1,4 s d'invulnérabilité ; on recommence à l'entrée de l'arène |
| **Total** | **13** | haut du rang III : exigeant, comme ressenti |

Les deux pics (densité et endurance) respectent la règle 2. Sous la moitié de sa vie, ses vagues sont plus fournies et ses pauses passent de 2,9 à 1,9 s : la seconde phase reste en Houle, à la limite de la Tempête.

| Motif | Quand | Préavis | Réponse attendue |
| --- | --- | --- | --- |
| Rideau | mains ouvertes | 1,2 à 1,35 s | rejoindre la brèche, à environ 240 px |
| Traque | mains ouvertes | 0,75 à 1 s, toutes les 0,3 s | ne pas s'arrêter de courir |
| Tenaille | mains ouvertes | 1 s | rester au centre, puis s'écarter de la dernière pierre |
| Grand bloc | transformation | 1,45 s et plus | s'éloigner, puis sauter l'onde de choc |
| Averse | transformation | 0,95 à 1,25 s | se faufiler, jamais deux pierres voisines à la fois |

**Pour le rendre plus accessible** (vers II) : 18 coups au lieu de 24, un rideau de cinq pierres, pas de traque sur les corniches.
**Pour une version Tempête** (variante tardive ou facultative) : préavis de 0,6 s, tenaille suivie d'une traque sans pause, deux cœurs par grand bloc.

Fichiers : `work/boss.js` (combat), `work/boss.py` (copie du GIF), `work/meteors.py` (pierres), `work/checkboss.py` (contrôles).

## Places à prendre

Pistes pour remplir les rangs autour du Gardien, à valider avec les planches de référence :

- **I · Brise.** Un ennemi lent qui avance vers le joueur et tombe en un ou deux coups. Il apprend la portée de l'attaque.
- **II · Courant.** Un tireur posté qui annonce son tir une seconde à l'avance et reste vulnérable après. Il apprend l'alternance esquive et attaque, utile contre la Traque.
- **III · Houle.** Le Gardien des météores.
- **IV · Tempête.** Un adversaire qui pare de face et oblige à passer derrière lui au dash ou par un rebond mural.
- **V · Lame de fond.** Le Gardien en épreuve facultative, ses deux pluies enchaînées sans pause.

Pour classer un nouvel ennemi : relever ses six mesures, noter chaque critère, vérifier les règles de cohérence, puis ajouter sa fiche dans l'ordre des rangs.
