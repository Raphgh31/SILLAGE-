# Escalade

À l'essai depuis le 26 décembre 2026. Première version, sur quatre pentes lisses : « très bien ». Deuxième, à juger par Raph, d'après ses demandes : dévers, plus de murs doux, cape qui tombe droit, relief naturel tiré au hasard. Troisième : trois postures comparées, **« Cambrée est la meilleure »**. Quatrième : plus rapide encore, et le saut, « très bien pour la vitesse et l'animation ». Cinquième : saut plus long et trois façons de retrouver l'énergie, « très bien ». Sixième, à juger : énergie deux fois plus vite dépensée, petit anneau vert.
**Y jouer** : `/?vallee&jeu&chapitre&escalade`. Une montagne différente à chaque ouverture ; `N` en tire une autre, `&graine=12` redonne toujours la même.
Pousser vers le mur ou ↑ : grimper · ↓ : redescendre, ou repasser le rebord depuis le haut · **Espace (bouton ↑ au téléphone) : sauter vers la prise la plus haute à sa portée** · direction opposée : lâcher, avec Espace pour s'élancer loin du mur.

Concept de Raph : **plus le mur est pentu, plus l'escalade est lente et coûte de l'énergie**, et grimper doit être agréable, comme dans *Breath of the Wild*.
Sa règle pour l'énergie : **elle ne doit jamais peser ni forcer à s'arrêter toutes les trente secondes**.

## Ce que l'analyse a donné

| Observé | Dans le jeu |
|---|---|
| Un vrai grimpeur alterne la main d'un côté et le pied de l'autre | chaque geste associe une main et le pied opposé |
| Ce sont les jambes qui soulèvent, les bras tiennent | le pied monte d'abord, le corps ne s'élève que pendant la poussée |
| Le bassin s'écarte pour laisser passer le genou, puis revient au mur | visible surtout à la verticale |
| Le poids se lit dans les pauses | elle se tasse d'un pixel à chaque prise, cape et cheveux finissent après elle |
| *Celeste* : grimper et tenir coûtent un effort différent | une attente à part, où elle respire, distincte de la montée |
| Mur droit : poids sur les pieds. Dévers : le bassin pend sous les mains | la posture change avec l'angle, pas seulement la vitesse |
| Une étoffe ne connaît que la pesanteur | cape et cheveux tombent vers le sol, jamais le long du mur ; en dévers, ils pendent dans le vide |

Limite : les sites de planches d'animation étaient bloqués. L'analyse vient de textes et de principes connus, pas d'images relevées dans ces jeux.

## Posture (`ESC_POSTURE`)

« Cambrée », choisie par Raph devant « Danseuse » et « Suspendue » (gardées dans Git) : bassin contre la roche, reins creusés, buste ouvert, regard vers le haut.
Ce qui la rendait bossue avant : tête plus grosse que celle de la course, pas de cou, cheveux et cape en paquet sur le dos, jambes toujours pliées. Ne pas y revenir.

## Gestes quand la pente change (`ESC_GESTES`)

- **Le dévers commence** (`elan`) : ses pieds quittent la roche, ses jambes se balancent dans le vide, puis retrouvent le mur.
- **Le mur redevient facile** (`delie`) : elle laisse tomber un bras, le secoue deux fois, puis le lance vers la prise suivante.

Le geste allonge la prise où il se joue. Ailleurs, l'écart des prises et le rythme varient un peu.

## À bout : le bras qui pend (`escBrasMort`)

Elle garde sa posture de grimpe, un peu relâchée : le buste s'écarte de la roche de deux pixels (demande de Raph) et le corps garde les formes des autres animations. Le bras qui tient et la poitrine ont un rien de volume en plus, un pixel au plus (`ESC_MORT`, dosage comparé sur planche ; au-delà, elle devient carrée). Seul le bras droit quitte la roche, tombe un peu plié le long d'elle, se balance de moins en moins, puis une petite secousse détend la main. Tête basse, puis elle regarde vers le haut avant de dévaler.
Refusé par Raph : une première version où elle s'écartait du mur, trop exagérée, au bras trop long et au corps trop plat et fin. **Rester simple, naturel et léger.**
Elle s'arrête toujours sur une prise paire, où c'est la main gauche qui est en haut.

## Saut (`escSaut`, `escBondir`)

Trois temps, 0,78 s en tout (`ESC_ELAN`, `ESC_PRIS`, `ESC_POSE`) : elle se tasse bras tendus ; elle pousse des deux jambes, un bras lancé en avant ; ce bras attrape la prise, elle se balance dessous, puis ramène l'autre main et les pieds.
Première version jugée très bien pour l'animation, mais artificielle : vitesse presque constante, pieds qui s'arrêtaient en l'air puis repartaient, une demi-seconde sans rien d'autre. Désormais la détente part d'un coup et ne fait que ralentir (`escFuse`), la caméra aussi,
et les pieds n'ont qu'un mouvement : ils traînent, reviennent sur leur lancée et se posent l'un après l'autre.
Le bras lancé est toujours celui qui est proche de nous. Portée (`ESC_PORTEE`) : jusqu'à 9 prises (56 px) sur un mur raide, 8 puis 7 quand le dévers s'accentue ; une de moins si la parité l'exige. C'est 1,5 à 1,9 fois la version précédente (6, 5 et 4), à la demande de Raph, avec un écart plus petit entre mur et dévers. Elle se ramasse davantage avant, s'étire davantage après.
Si le rebord est à portée, elle l'attrape. Trop près de lui pour sauter, elle finit la montée d'elle-même. Un appui pendant un geste attend au plus 0,22 s.
Tout en sautant, une montagne prendrait deux fois et demie moins de temps ; l'énergie l'empêche.

## Énergie (`work/energie.js`)

Dans l'essai d'escalade seulement. Un petit anneau vert uni de neuf pixels derrière son épaule, qui se consume ; absent quand tout est plein, à peine visible quand il est vide.
Une première version coûtait deux fois moins : « on peut juste l'ignorer » (Raph, 26 décembre 2026). Son repère : **une jauge pleine suffit tout juste pour un mur de dix à douze fois sa taille, et pas si elle saute**. L'escalade se compte donc en distance.

| Geste | Une jauge pleine permet |
|---|---|
| Courir | 45 s |
| Sauter | 20 sauts |
| Grimper à 70° / 90° / 105° / 120° | 17,5 / 13,5 / 10,5 / 7,5 fois sa taille |
| Sauter en escalade, mêmes angles | 6 / 5 / 4 / 3 sauts : une fois et demie le prix de la même distance grimpée |

Le dernier mur de la montagne fait onze fois sa taille : jauge pleine au pied, elle arrive en haut avec 5 à 9 % ; en sautant, elle est à bout vers sept à neuf fois sa taille.

Descendre et se tenir ne coûtent rien. À bout au sol, elle court un peu moins vite, rien d'autre. À bout sur un mur, elle ne peut plus monter et rien ne revient : son bras droit pend et se secoue, comme le font les grimpeurs, l'autre bras tendu à la roche (`escBrasMort`) ; **après trois secondes sans bouger, elle dévale trois à quatre fois sa taille** (demande de Raph), puis se rattrape, hors d'un dévers si possible, ou au sol s'il est plus près (`escDevaler`, `escDevale`). Elle reprend alors haleine deux fois plus vite et regrimpe à partir de 55 %, en quatre secondes au plus. En trois secondes, on peut encore descendre ou lâcher.

S'arrêter au sol remplit la jauge en trois secondes. Pour ne pas couper le rythme, trois façons de la retrouver en mouvement, **à choisir par Raph** avec les boutons de la page :

- **Second souffle** (recommandé) : 65 % de ce que coûte l'escalade revient tout seul, en courant, dès que l'effort cesse. Le reste ne revient qu'à l'arrêt : une vraie fatigue, lente.
- **Rebords** : passer le haut d'un mur rend 40 % d'un coup.
- **Glissade** : glisser fait reprendre haleine, environ 17 % par glissade.

Mesuré sur une montagne entière sans jamais s'arrêter d'elle-même : elle est à bout sur le dernier mur avec le second souffle, y arrive de justesse avec les rebords, et bien plus tôt si elle ne glisse jamais.
Autres pistes, non faites : saut lancé pile quand la main touche, moins cher ; niches dans les longs murs ; sources de chaleur du monde (Grand Poêle, bouches tièdes) qui remplissent au passage.

## Réglages

| Angle du mur | Une prise à l'autre (`ESC_ALLURE`) |
|---|---|
| 70° | 0,31 s |
| 90°, vertical | 0,41 s |
| 105° | 0,505 s |
| 120°, dévers | 0,64 s |

Quatrième version, demande de Raph : 10 % plus rapide partout, 15 % en dévers. Entre deux lignes, la durée suit l'angle réel, prise après prise, à quelques centièmes près au hasard. Une montagne entière prend une minute environ.

- **Corps et cape** : `work/escalade_corps.js`. Plus de planche d'images : l'héroïne est dessinée sur place, au pixel, dix images par prise, d'après le relief exact.
  Une main ou un pied posé ne bouge pas d'un pixel. Sa tête reste celle que Raph préfère.
- **Règles et montagne** : `work/escalade.js`. `ESC_FACES` donne les hauteurs, `escFace` les angles (de 70° à 120° environ), `escRoche` la roche et la neige.
- Contrôle : `work/checkescalade.py` (quarante montagnes, membres, appuis, aplomb de la cape, montée entière). Page à jouer : `python artefact.py escalade`.

## Pas encore fait

Énergie dans le reste du jeu, une fois la façon de récupérer choisie. Mur à gauche, vraies parois dans le chapitre. Les murs gris du chapitre gardent l'accroche et le rebond actuels. Jamais essayé à la manette.
