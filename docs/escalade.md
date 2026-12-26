# Escalade

À l'essai depuis le 26 décembre 2026. Première version, sur quatre pentes lisses : « très bien ». Deuxième, à juger par Raph, d'après ses demandes : dévers, plus de murs doux, cape qui tombe droit, relief naturel tiré au hasard.
**Y jouer** : `/?vallee&jeu&chapitre&escalade`. Une montagne différente à chaque ouverture ; `N` en tire une autre, `&graine=12` redonne toujours la même.
Pousser vers le mur ou ↑ : grimper · ↓ : redescendre, ou repasser le rebord depuis le haut · Espace : sauter du mur · direction opposée : lâcher.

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

## Réglages

| Angle du mur | Une prise à l'autre (`ESC_ALLURE`) |
|---|---|
| 70° | 0,44 s |
| 90°, vertical | 0,58 s |
| 105° | 0,74 s |
| 120°, dévers | 0,95 s |

Entre deux lignes, la durée suit l'angle réel, prise après prise. Une montagne entière prend une minute environ.

- **Corps et cape** : `work/escalade_corps.js`. Plus de planche d'images : l'héroïne est dessinée sur place, au pixel, dix images par prise, d'après le relief exact.
  Une main ou un pied posé ne bouge pas d'un pixel. Sa tête reste celle que Raph préfère.
- **Règles et montagne** : `work/escalade.js`. `ESC_FACES` donne les hauteurs, `escFace` les angles (de 70° à 120° environ), `escRoche` la roche et la neige.
- Contrôle : `work/checkescalade.py` (quarante montagnes, membres, appuis, aplomb de la cape, montée entière). Page à jouer : `python artefact.py escalade`.

## Pas encore fait

Mur à gauche, énergie, vraies parois dans le chapitre. Les murs gris du chapitre gardent l'accroche et le rebond actuels. Jamais essayé à la manette.
