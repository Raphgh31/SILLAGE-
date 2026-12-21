# Relais · Vallée des Dormeurs (`?vallee`)

À lire par Codex ou Claude Code avant de toucher au prototype de la vallée. Répondre en français ;
commits et documents en français. Le détail de chaque version est dans `CONCEPTION.md` (même dossier).

## Où en est le prototype (V5, branche `prototype-vallee`)

Première sous-zone jouable de Sillage, entrée par `index.html?vallee` (le jeu sans `?vallee` est
inchangé au pixel près). Le niveau suit trois images de Raph (`references/vallee/` : Arche, Lagon, Pont),
puis une zone inventée d'après une référence en blizzard : le col.

- **Sol** : les falaises tordues des images et la main-pont sont recopiées au pixel près et passent au
  premier plan, sans collision. On marche sur des corniches plates juste derrière elles (`lieu.CORNICHES`),
  calculées au-dessus de tout relief peint devant (les pieds restent visibles ; contrôlé).
- **Grain** : tout le décor est au pixel de l'héroïne (Scale2x + affinage pour les recopies, `fin.py`).
- **Caméra posée** : fenêtre centrale, regard vers l'avant lent, hauteur par paliers (`lieu.RAIL`).
- **Parallaxe** : le lac défile par rangées (perspective) ; la main du Lagon est un plan rigide.
- **Col du blizzard** (x 2080 à 3740) : roche sombre striée de neige, brouillard, géants, neige qui tombe,
  une main de pierre dont la paume porte une corniche. Mains générées par `mains.py`.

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

- `work/vallee/lieu.py` : géométrie (pièces, corniches, vides, rail, plans). Source unique du jeu et du peintre.
- `work/vallee/peindre.py` : peinture de tous les plans (ciel, lointains, chaîne, lac, brume, aiguilles,
  jeu, premier plan).
- `work/vallee/fin.py` : Scale2x et affinage des traits. `work/vallee/mains.py` : générateur de mains.
- `work/vallee/extraire.py`, `grille.py` : références remises sur leur grille, éléments découpés.
- `work/vallee.js` : cadrages, caméra, défilement par rangées, brouillard, neige, rendu, commandes.
- `work/checkvallee.py` : traversée dans les deux sens par un petit robot, chute, sortie, caméra, cadrages,
  gel, manette, parallaxe, fenêtres, pieds visibles au-dessus du premier plan.

## Ce qui reste à faire (là où une aide est la bienvenue)

1. **Mains générées** (`mains.py`) : encore en dessous des mains des images. Poses plus vivantes, doigts
   qui se chevauchent et se replient, paume en volume, neige plus généreuse. Comparer avec la planche
   (référence à gauche, générée à droite) avant de les mettre en jeu.
2. **Roche du col** : formes encore en blocs ; viser les grands volumes arrondis et les longues traînées
   de neige de la référence en blizzard.
3. **Passage du ciel rose au brouillard** : un moment où les deux se mêlent mal.
4. **Grand soleil du Lagon** et petit soleil du Pont, pas encore repris.
5. Écrire ensuite un skill qui apprend à dessiner ce type de paysage (méthodes dans `CONCEPTION.md`).

## Règles

- Ne rien changer au jeu hors `?vallee` : la salle grise doit rester identique au pixel près
  (`verifier.py` le contrôle).
- Garder `checkvallee.py` au vert ; ajouter un contrôle pour toute règle nouvelle.
- Planche ou capture avant intégration ; montrer à Raph à vitesse réelle avant de publier.
- Ne jamais pousser sur `main` sans l'accord de Raph.
