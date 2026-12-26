# Escalade

À l'essai depuis le 26 décembre 2026, à juger par Raph. **Y jouer** : `/?vallee&jeu&chapitre&escalade`, une petite montagne grise à quatre parois.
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
| Mur couché : poids sur les pieds. Mur droit : pendue aux bras | la posture change avec la pente, pas seulement la vitesse |

Limite : les sites de planches d'animation étaient bloqués. L'analyse vient de textes et de principes connus, pas d'images relevées dans ces jeux.

## Réglages

| Pente | Une prise à l'autre (`ESC_ALLURE`) | Vitesse le long du mur |
|---|---|---|
| 50° | 0,32 s | 49 unités/s |
| 63° | 0,40 s | 34 |
| 74° | 0,48 s | 30 |
| 90° | 0,58 s | 24 |

L'héroïne mesure 62 unités et court à 316. Par pente : 20 images de grimpe, 16 d'attente, 7 pour saisir le mur, 18 pour passer le rebord.

- Images : `work/vallee/escalade.py`, puis `cd work && python vallee/escalade.py planche.png` pour les refaire et les relire agrandies.
- Règles et montagne d'essai : `work/escalade.js`. Contrôle : `work/checkescalade.py`. Page à jouer : `python artefact.py escalade`.
- Les images sont peintes par rapport aux prises : un appui posé ne bouge pas d'un pixel. Une pente nouvelle s'ajoute dans `PENTES` (pas entiers) et `ESC_ALLURE`.

## Pas encore fait

Mur à gauche, surplomb, énergie, vraies parois dans le chapitre. Les murs gris du chapitre gardent l'accroche et le rebond actuels.
