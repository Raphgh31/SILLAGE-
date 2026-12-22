> Archive. Peut être périmé : l’état du projet est dans `ETAT.md`, à la racine.

# Sillage · Priorités après la première version PC

> La suite du projet est décrite dans [la feuille de route](../feuille-de-route.md) (proposition du 22 décembre 2026, à valider par Raph).
> Le document ci-dessous garde le détail de la version PC.

**Point V15.** Le menu du Lagon enneigé, les réglages et la pause sont intégrés. La validation sur un vrai PC Windows reste le prochain jalon. Voir [le relais](RELAIS-SILLAGE-V15.md) pour le détail des essais réalisés et les limites de chaque version.

## 1. Garder un prototype jouable à chaque modification

**Réalisé en V10.** Le navigateur et Electron utilisent le même fichier assemblé. La version PC s’ouvre sur la Vallée, conserve l’affichage et le volume, et fonctionne sans serveur de jeu. Le niveau du Lagon a baissé et une pile soutient le pivot gauche du pont. La salle de test reste disponible dans la version web sans paramètre.

**Contrôles effectués.** La suite du dépôt passe. Sous Electron Linux, la traversée fonctionne dans les deux sens sans chute, les trois captures de référence concordent pixel par pixel avec Chromium, le clavier et le contexte audio répondent. La fenêtre passe de 1280 × 720 à 1920 × 1080 et retrouve son état après fermeture. La machine de test utilise un écran virtuel, sans sortie audio physique. Le bac à sable Chromium a dû être désactivé pour ce test Linux isolé. Le paquet Windows conserve l’isolation et n’ouvre aucun port de débogage.

## 2. Valider Windows avant de produire d’autres zones

**Prochain jalon.** Tester le ZIP extrait sur un vrai PC Windows 10 ou 11 x64 avec une manette et du son. L’exécutable de développement est non signé. Ne pas désactiver les protections de Windows. Si le système le bloque, relever le message exact.

- Lancer hors connexion. Vérifier la lisibilité de l’interface et les touches F11, Échap et Alt + Entrée.
- Traverser la Vallée au clavier puis à la manette. Débrancher et reconnecter la manette, changer de fenêtre, vérifier qu’aucun déplacement ne reste bloqué.
- Écouter les trois piles et les deux pivots. Couper le son, rouvrir le jeu et vérifier le réglage.
- Refaire le trajet à 100 %, 125 % et 150 % de mise à l’échelle. Relever les ralentissements et la configuration du PC. Viser 60 images par seconde sur la configuration minimale à définir.
- Mesurer la mémoire et le temps par image sur plusieurs boucles, en particulier lors des reflets et du dash. Le temps simulé des tests ne mesure pas les performances du PC.

## 3. Construire la première boucle de jeu persistante

La V11 ajoute l’accueil et la pause. Prévoir ensuite la personnalisation des commandes puis un deuxième lieu relié par la station. Le choix du premier point de reprise durable dépend de cette transition. Distinguer une chute, une mort, une reprise de partie et un redémarrage volontaire. Versionner le format de sauvegarde et tester une interruption pendant l’écriture, un fichier corrompu et une migration. La fermeture conserve les réglages et le paysage de l’accueil.

## 4. Préparer la production des niveaux

Séparer progressivement simulation, rendu et données de chaque zone. Garder la grille, les tests de déplacements et les captures de référence. Mesurer le coût du chargement et du déchargement de deux zones avant de choisir le format d’export et de développer un éditeur. Éprouver le jeu sur une courte séquence avec exploration, combat, retour et découverte d’un raccourci.

## 5. Préparer la diffusion

Tenir dès maintenant un inventaire des sources, droits et crédits, notamment les sons et les éléments générés par IA. Avant une démo publique, vérifier l’identité du jeu, le nom, les licences, la signature éventuelle du binaire et les conditions Steamworks alors en vigueur. N’engager les formalités ou frais qu’après décision du propriétaire. Tester une branche privée avant publication. Steam Cloud et les succès pourront suivre une fois le format des sauvegardes et la progression stabilisés.
