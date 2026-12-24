# Sillage · Feuille de route vers Steam

Proposition du 22 décembre 2026. Raph a retenu : une seule référence (`main`), des documents courts, le moteur actuel pour l'instant.

## État réel

**Solide** : les mouvements (réglés sur plus de 70 versions), 21 contrôles automatiques, une direction artistique qui se précise,
une première zone jouable, un essai de version PC.

**Fragile** :

- Le jeu est assemblé par une centaine de remplacements de texte sur un ancien fichier (`work/assemble.py`). Toucher une ligne
  peut en casser une autre, loin de là.
- Mouvements, combat, décor et menus partagent un même fichier d'environ 6 000 lignes, sans frontières.
- Un niveau est un script Python. Raph ne peut pas en déplacer une corniche lui-même.
- Le dépôt garde environ 540 Mo d'anciennes versions et de fichiers produits (`versions/`, `output/`).
- Il n'y a ni sauvegarde de partie, ni passage d'une zone à l'autre.

## Décision 1 · Le moteur

**On garde le moteur actuel pour l'instant.** Les essais de Raph avec Godot et ses connecteurs ont donné des résultats en dessous
de ce que les assistants font en écrivant directement les fichiers. À prévoir en échange : ranger le code, brancher un éditeur
de niveaux, et un travail Steam un peu plus long (Electron).

La question reste ouverte. Si Raph veut trancher : la même Vallée dans Godot, **sans connecteur**, comparée manette en main,
après sa description du jeu. Si ce n'est pas au moins aussi bon, on n'y revient plus.

## Décision 2 · Le constructeur de niveaux

**Oui à l'idée, non à la fabrication d'un éditeur complet.** Un éditeur maison demanderait des mois et son propre entretien.
Prendre un éditeur existant (LDtk avec le moteur actuel) et n'ajouter que ce qui est propre à Sillage :

1. une petite boîte de pièces : corniche, pile, gouffre, relais, ennemi, porte, point de reprise ;
2. un bouton « habiller » : nos générateurs lisent les blocs posés et peignent roche, neige et brume autour ;
3. un contrôle « est-ce franchissable ? » qui compare chaque saut aux capacités de l'héroïne.

Raph pose des blocs gris et joue tout de suite. Le décor ne vient qu'une fois la zone amusante à parcourir.

## Ordre de travail

Chaque étape se termine par quelque chose que Raph peut essayer.

1. **Décrire le jeu en deux pages.** Première version de Raph reçue le 23 décembre 2026, dans `docs/jeu.md`. À compléter.
2. **Un lien de jeu fixe**, toujours à jour, pour juger sans télécharger de fichier.
3. **Ranger le code** : des modules séparés à la place des remplacements de texte, jeu identique.
   Puis sortir les anciennes versions du dépôt de travail, sans rien perdre.
4. **Règles d'image écrites.** 384 × 216 en jeu, 320 × 180 au menu, palette, taille de l'héroïne et des ennemis, stabilité du défilement.
5. **Héroïne et ennemis au nouveau format.** Corriger les défauts constatés en jeu, un par un.
6. **Éditeur et boîte de pièces** (décision 2), éprouvés en refaisant la Vallée avec.
7. **Tranche verticale : 10 à 15 minutes au niveau final.** Deux zones reliées, un ennemi, un boss, sauvegarde, menu, sons.
   C'est l'étape qui dit si le jeu vaut la peine d'être terminé, et combien de temps prendra le reste.
8. **Faire jouer cinq à dix personnes** sans les aider. Corriger avant d'agrandir.
9. **Page Steam et démo**, puis production des autres zones.
10. **Finitions et sortie.** Commandes modifiables, langues, Steam Deck, succès, sauvegarde en ligne.

## Règles valables dès maintenant

- Pas de deuxième zone avant la description du jeu et l'éditeur.
- Un défaut corrigé reçoit un contrôle automatique qui l'empêche de revenir.
- Blocs gris d'abord, décor ensuite. Planche d'abord, intégration ensuite.
- Tenir un registre des droits : chaque son, police, image de référence, et ce qui a été produit avec une IA.

## Steam, ce qu'il faut savoir

- 100 $ par jeu, récupérables à partir de 1 000 $ de revenus bruts ajustés.
- Un délai entre ce paiement et la sortie (21 jours d'après la documentation consultée), une page « Prochainement »
  visible au moins deux semaines, et des vérifications de Valve (prévoir au moins 7 jours ouvrés chacune).
- Le questionnaire de contenu demande de déclarer l'usage d'IA.
- Vérifier que le nom « Sillage » est libre avant d'ouvrir la page. Ne rien payer avant l'étape 8.

Conditions relevées le 22 décembre 2026, à relire sur Steamworks avant toute démarche.
