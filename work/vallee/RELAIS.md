# Relais · Vallée des Dormeurs (`?vallee`)

À lire par Codex ou Claude Code avant de toucher au prototype de la vallée. Répondre en français ;
commits et documents en français. Le détail de chaque version est dans `CONCEPTION.md` (même dossier).

## Où en est le prototype (V6, branche `prototype-vallee`)

La V6 reprend le parcours de la V5 et redessine toute la vallée d'après l'ambiance du GIF
`IMG_8376.gif` de Raph. Aucun fichier externe n'est nécessaire pour reconstruire les plans.
La palette va de l'ardoise à la neige blanche. Les bornes rouges jalonnent les sauts.

- L'Arche porte des pendeloques au-dessus du vallon.
- Au Lagon, les reflets du carillon et des montagnes bougent avec la caméra.
- Le Pont passe devant le visage endormi. On marche sur le dos de la main.
- Au col, le viaduc, la main tendue et le seuil blanc conduisent à la sortie.

Les anciennes découpes de `elements/` servent encore au calcul des collisions de la V5.
Le dessin de la V6 en est indépendant. Pour la liste des plans effectivement embarqués,
voir `plans/plans.json`. Les anciens PNG non référencés ne sont pas chargés.

## Lancer, reconstruire, contrôler

```
cd work
python vallee/grille.py && python vallee/extraire.py   # seulement si les références changent
python vallee/peindre.py                               # peint les plans (vallee/plans/*.png)
cd .. && python reconstruire.py                        # assemble output/index.html
python -m http.server 3000 --directory output          # puis http://127.0.0.1:3000/?vallee
cd work && SILLAGE_URL=http://127.0.0.1:3000 python checkvallee.py   # contrôles de la vallée (depuis work)
SILLAGE_URL=http://127.0.0.1:3000 python vallee/captures.py          # captures A, B, C et comparaisons
cd .. && python verifier.py                            # tout le jeu, vallée comprise (sert output seul)
```

Touches : 1, 2, 3 cadrages A, B, C ; G fige ; N image suivante ; T ralenti ; H sans interface ;
E facteur entier ; R recommence. Manette : croix haut et bas, pavé tactile, Create.

## Fichiers

- `work/vallee/lieu.py` conserve le parcours, les corniches, les vides, le rail et les vitesses de parallaxe.
- `work/vallee/peindre.py` dessine les sept plans, y compris les deux mains de pierre.
- `work/vallee.js` anime les reflets, la brume, la neige, les corneilles et les fanions.
- `work/checkvallee.py` contrôle la traversée, les appuis peints, le gel du décor et les cadrages.

## À valider avec Raph

Examiner la traversée à vitesse réelle avant publication, en particulier la lisibilité des sauts
sur les plaques et sur la paume. Le skill de dessin envisagé en V5 reste à écrire.

## Règles

- Ne rien changer au jeu hors `?vallee` : la salle grise doit rester identique au pixel près
  (`verifier.py` le contrôle).
- Garder `checkvallee.py` au vert ; ajouter un contrôle pour toute règle nouvelle.
- Planche ou capture avant intégration ; montrer à Raph à vitesse réelle avant de publier.
- Ne jamais pousser sur `main` sans l'accord de Raph.
