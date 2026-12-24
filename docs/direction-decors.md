# Direction des décors

Tirée des sept références données par Raph le 24 décembre 2026. Elle vaut pour tout le premier monde.
Premier lieu peint selon ces règles : le Village, en attente de son avis.

## Ce que montrent les références

- **Une seule famille de teinte**, et un accent minuscule. Le reste est affaire de clair et de sombre.
- **Le vide clair occupe la moitié de l'image ou plus.** Le presque noir reste rare, entre 7 et 21 %.
- **La profondeur vient de l'écart de valeur entre les plans.** Chaque plan est plus pâle que celui de devant et son pied se perd dans la brume.
- **Deux ou trois tons plats par plan**, plus quelques traits de reflet interrompus. L'intérieur des masses est calme.
- **Le détail est sur les bords** : antennes, dalles rongées, tuyaux, fils qui pendent, trous qui laissent voir le ciel.
- **Les masses géantes sont coupées par le cadre**, penchées ou pendues d'en haut. La figure humaine est minuscule.
- **Le sol est une lame noire**, avec du vide et des étais dessous, jamais un bloc plein.
- **Presque rien ne bouge** : oiseaux, poussière, un rayon pâle.

## Les règles pour peindre

1. Dix plans au plus, du ciel au premier plan noir. Leurs tons sont dans `TONS`, leur glissement dans `PLANS` (`work/chapitre/peindre_village.py`).
2. Accents du Village : ambre pour le feu et les fenêtres habitées, rouge éteint pour les étoffes. Rien d'autre.
3. Le trait clair est réservé à ce qui porte l'héroïne, exactement sur l'appui. Un décor qui ne porte pas ne le reçoit pas.
4. Les formes gardent le pixel net. Seuls l'air, les lueurs et les rayons sont lisses.
5. Un seul vent, vers la gauche, pour la neige, les fumées et les étoffes.
6. Chaque lieu garde un grand repère, visible de loin (la Couronne au Village).
7. Peindre pour 480 × 270, juger en 384 × 216, puis en mouvement.
8. Les blocs gris décident des appuis. La peinture ne déplace rien.

## Comment c'est fait

`peindre_village.py` peint les plans dans `work/chapitre/peint/`. `work/chapitre_peint.js` les empile et anime l'air entre eux.
Adresse : `/?vallee&jeu&chapitre&peint`. Sans `peint`, le chapitre reste en blocs gris. `work/checkpeint.py` le contrôle.

```sh
(cd work && python chapitre/peindre_village.py) && python reconstruire.py
```

## Limites

- Seul le Village est peint : la promenade s'arrête après la porte.
- Les habitants sont des silhouettes provisoires, sans rôle.
- Sans carte graphique, une image en 1080p demande environ 34 ms, contre 10 en blocs gris. Jamais mesuré sur le PC de Raph.
