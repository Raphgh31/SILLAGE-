# Escalade

À l'essai depuis le 26 décembre 2026. Première version, sur quatre pentes lisses : « très bien ». Deuxième, à juger par Raph, d'après ses demandes : dévers, plus de murs doux, cape qui tombe droit, relief naturel tiré au hasard. Troisième : trois postures comparées, **« Cambrée est la meilleure »**. Quatrième, à juger : plus rapide encore, et le saut.
**Y jouer** : `/?vallee&jeu&chapitre&escalade`. Une montagne différente à chaque ouverture ; `N` en tire une autre, `&graine=12` redonne toujours la même.
Pousser vers le mur ou ↑ : grimper · ↓ : redescendre, ou repasser le rebord depuis le haut · **Espace (bouton ↑ au téléphone) : sauter vers la prise la plus haute à sa portée** · direction opposée : lâcher, avec Espace pour s'élancer loin du mur.

Concept de Raph : **plus le mur est pentu, plus l'escalade est lente et coûte de l'énergie**, et grimper doit être agréable, comme dans *Breath of the Wild*.
La jauge d'énergie viendra plus tard ; rien ne la simule.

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

## Saut (`escSaut`, `escBondir`)

Trois temps, 0,69 s en tout (`ESC_ELAN`, `ESC_PRIS`, `ESC_POSE`) : elle se tasse bras tendus ; elle pousse des deux jambes, un bras lancé en avant ; ce bras attrape la prise, elle se balance dessous, puis ramène l'autre main et les pieds.
Première version jugée très bien pour l'animation, mais artificielle : vitesse presque constante, pieds qui s'arrêtaient en l'air puis repartaient, une demi-seconde sans rien d'autre. Désormais la détente part d'un coup et ne fait que ralentir (`escFuse`), la caméra aussi,
et les pieds n'ont qu'un mouvement : ils traînent, reviennent sur leur lancée et se posent l'un après l'autre.
Le bras lancé est toujours celui qui est proche de nous. Portée (`ESC_PORTEE`) : jusqu'à 6 prises sur un mur raide, 5 puis 4 quand le dévers s'accentue ; une de moins si la parité l'exige.
Si le rebord est à portée, elle l'attrape. Trop près de lui pour sauter, elle finit la montée d'elle-même. Un appui pendant un geste attend au plus 0,22 s.
Tout en sautant, une montagne prend environ deux fois moins de temps : c'est ce que l'énergie devra équilibrer.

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

**Ensuite (Raph)** : l'énergie, dès que le saut est validé. Plus c'est raide, plus grimper en coûte ; le saut en consomme davantage.

Mur à gauche, énergie, vraies parois dans le chapitre. Les murs gris du chapitre gardent l'accroche et le rebond actuels. Jamais essayé à la manette.
