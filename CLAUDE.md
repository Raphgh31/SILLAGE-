# Sillage

Jeu de plateforme 2D en pixel art, visé sur PC et Steam. Raph dirige le jeu et l'image ; Claude ou Codex codent et dessinent.
Répondre en français, simplement. Commits et documents en français.

**L'état du projet est juste en dessous. Raph n'a pas à le réexpliquer : ne pas lui redemander ce qui y figure.**

@ETAT.md

## Commencer une conversation

1. Lire `ETAT.md` (chargé avec ce fichier par Claude Code ; Codex doit l'ouvrir).
2. `git fetch`, puis partir de `main`. Si une branche plus récente contient un travail non fusionné, le dire à Raph.
3. N'ouvrir que le document utile au sujet (table ci-dessous).

## Finir un sujet (sans que Raph ait à le demander)

1. Contrôles utiles au vert.
2. Mettre `ETAT.md` à jour : où on en est, ce que Raph a validé ou refusé, la suite. **Remplacer** les lignes périmées, ne pas empiler.
3. Enregistrer et pousser la branche.
4. Quand Raph a validé : fusionner dans `main`, qui doit toujours être jouable. Jamais sans son accord.

## Où trouver quoi

| Sujet | Document |
|---|---|
| Ce qu'est le jeu, par Raph | `docs/jeu.md` |
| Plan du monde (village, zones, ascension) | `docs/monde.md` |
| Premier chapitre : plan, carte, touches, comment le modifier | `docs/chapitre-1.md` |
| Premier chapitre : consigne de Raph et portées de l'héroïne | `docs/chapitre-1-consigne.md` |
| **Direction des décors**, d'après les références de Raph | `docs/direction-decors.md` |
| Suite du projet, Steam | `docs/feuille-de-route.md` |
| Vallée : technique, réglages, touches | `work/vallee/RELAIS.md` |
| Vallée : univers, « La ligne muette » | `work/vallee/DIRECTION.md`, `work/vallee/CONCEPTION.md` |
| Ennemis et barème | `docs/bestiaire.md` |
| Dash · Impacts | `docs/dash.md` · `docs/impacts.md` |
| Escalade : analyse, réglages, touches | `docs/escalade.md` |
| Version de bureau (Electron) | `bureau/README.md` |
| Sons et crédits | `work/audio/credits.md` |
| Histoire des versions V1 à V73 | `docs/archives/` (à consulter seulement en cas de besoin, souvent périmé) |

## Le code

- Sources dans `work/` : `room.js` (mouvements), `paint.js` (dessin de l'héroïne), `boss.js`, `scarab.js`, `fauche.js`, `bastion.js`,
  `vallee.js` et `brut.js` (Vallée), `chapitre.js`, `chapitre_dessin.js` et `chapitre/lieux/*.json` (premier chapitre),
  `chapitre_peint.js`, `chapitre_arche.js`, `chapitre/peindre_village.py` et `peindre_arche.py` (lieux peints), `accueil.js` et `aube.js` (menu), `vallee/*.py` (décors peints).
- `work/game.html` et `output/index.html` sont **produits** : ne jamais les modifier à la main.
- `work/assemble.py` assemble par remplacements de texte : une modification peut en casser une autre plus loin.
- `/` ouvre la salle grise (essais des mouvements et ennemis), `/?vallee` le menu, `/?vallee&jeu` la Vallée, `/?vallee&jeu&combat` l'essai de combat,
  `/?vallee&jeu&chapitre` le premier chapitre en blocs gris, `/?vallee&jeu&chapitre&peint` le Village et l'Arche peints.

```sh
python -m pip install -r requirements.txt playwright     # une fois
(cd work/vallee && python peindre320.py)                 # seulement si le décor de la Vallée change
python reconstruire.py                                   # produit output/index.html
python -m http.server 3000 --directory output            # pour jouer
python artefact.py                                       # la page de l'artefact que Raph ouvre pour juger
python verifier.py                                       # tous les contrôles
```

Un seul contrôle : servir `output`, puis depuis `work/`, `SILLAGE_URL=http://127.0.0.1:3000 python checkvallee320.py`.
Chromium : variable `CHROMIUM` s'il n'est pas trouvé.

## Règles

- **Montrer avant d'intégrer**, puis faire juger en mouvement, à vitesse réelle.
- **Petites étapes**, une à la fois, au niveau final. Attendre le retour de Raph avant la suivante.
- Ne pas refaire ce qui ne gêne pas Raph : partir d'un défaut constaté.
- Un défaut corrigé reçoit un contrôle automatique. Lancer les contrôles liés au changement ; tous avant une fusion.
- Un travail sur la Vallée ne change pas la salle grise, au pixel près.
- Dire les limites et ce qui n'a pas été vérifié.
- Ne jamais réintroduire le Bretteur (sa référence vient d'un jeu existant) ni les mains géantes de la Vallée.
- Ne pas écraser le travail d'une autre session. Pas de poussée forcée.
- Le site public vient de la branche `gh-pages`, séparée. Publier seulement à la demande de Raph.
