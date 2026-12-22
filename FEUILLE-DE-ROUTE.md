# Sillage · Feuille de route vers Steam

Proposition du 22 décembre 2026, **à valider par Raph**. Rien de ce qui suit n'est commencé.

## État réel

**Solide** : les mouvements (réglés sur plus de 70 versions), 21 contrôles automatiques, une direction artistique qui se précise,
une première zone jouable, un essai de version PC.

**Fragile** :

- Le jeu est assemblé par une centaine de remplacements de texte sur un ancien fichier (`work/assemble.py`). Toucher une ligne
  peut en casser une autre, loin de là.
- Mouvements, combat, décor et menus partagent un même fichier d'environ 6 000 lignes, sans frontières.
- Un niveau est un script Python. Raph ne peut pas en déplacer une corniche lui-même.
- Le dépôt garde environ 540 Mo d'anciennes versions et de fichiers produits (`versions/`, `output/`).
- Les règles sont réparties entre une dizaine de documents, parfois périmés.
- Il n'y a ni sauvegarde de partie, ni passage d'une zone à l'autre, ni document qui dise ce qu'est le jeu entier.

## Décision 1 · Le moteur (à prendre avant toute nouvelle zone)

| | Garder le moteur actuel | Passer à Godot 4 |
|---|---|---|
| Mouvements | déjà bons | à réécrire puis à comparer |
| Éditeur de niveaux | à brancher (LDtk) | inclus |
| Manette, sauvegarde, écrans, sons | à écrire et à entretenir | en grande partie fournis |
| Steam et Steam Deck | par Electron, ponts plus fragiles | par GodotSteam, voie courante |
| Dessins, palette, générateurs Python, sons | gardés | gardés |

**Recommandation : Godot, après un essai court qui peut échouer.** Une seule zone existe : changer coûte le moins cher maintenant.
L'essai porte seulement la course, le saut, le dash et la Vallée actuelle. Le jeu actuel sert de référence : mêmes touches,
mêmes trajectoires, comparées par des mesures, puis manette en main par Raph. Si la sensation n'est pas retrouvée,
on garde le moteur actuel et on le range (étape 2 bis).

## Décision 2 · Le constructeur de niveaux

**Oui à l'idée, non à la fabrication d'un éditeur complet.** Un éditeur maison demanderait des mois et son propre entretien.
Prendre un éditeur existant (celui de Godot, ou LDtk) et n'ajouter que ce qui est propre à Sillage :

1. une petite boîte de pièces : corniche, pile, gouffre, relais, ennemi, porte, point de reprise ;
2. un bouton « habiller » : nos générateurs lisent les blocs posés et peignent roche, neige et brume autour ;
3. un contrôle « est-ce franchissable ? » qui compare chaque saut aux capacités de l'héroïne.

Raph pose des blocs gris et joue tout de suite. Le décor ne vient qu'une fois la zone amusante à parcourir.

## Ordre de travail

Chaque étape se termine par quelque chose que Raph peut essayer.

1. **Cadrer le jeu (deux pages).** Genre, durée visée, nombre de zones, capacités, ennemis, début et fin. Ce qu'on ne fera pas.
2. **Essai Godot**, puis décision 1. *2 bis, si l'on reste : séparer le code en modules et supprimer les remplacements de texte.*
3. **Ranger.** Un dossier par rôle (code, niveaux, images, sons, outils, documents). Anciennes versions archivées hors du
   dépôt de travail, sans rien perdre. Un seul document d'entrée. `main` toujours jouable, une branche par sujet.
4. **Règles d'image écrites.** 320 × 180, palette, taille de l'héroïne et des ennemis, stabilité du défilement.
5. **Héroïne définitive.** Course, saut, dash, attaques redessinés à 35 px, un mouvement à la fois.
6. **Éditeur et boîte de pièces** (décision 2), éprouvés en refaisant la Vallée avec.
7. **Tranche verticale : 10 à 15 minutes au niveau final.** Deux zones reliées, un ennemi, un boss, sauvegarde, menu, sons.
   C'est l'étape qui dit si le jeu vaut la peine d'être terminé, et combien de temps prendra le reste.
8. **Faire jouer cinq à dix personnes** sans les aider. Corriger avant d'agrandir.
9. **Page Steam et démo**, puis production des autres zones.
10. **Finitions et sortie.** Commandes modifiables, langues, Steam Deck, succès, sauvegarde en ligne.

## Règles valables dès maintenant

- Pas de deuxième zone avant la décision 1.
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
