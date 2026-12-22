> Archive. Peut être périmé : l’état du projet est dans `ETAT.md`, à la racine.

# SILLAGE · Relais pour la prochaine conversation

État de la Vallée des Dormeurs au 22 décembre 2026. Raph développe un jeu de plateforme 2D original en pixel art avec une sortie PC sur Steam en ligne de mire. Répondre en français.

## 1. Retrouver la bonne version avant toute modification

Le développement de la Vallée se poursuit sur [prototype-vallee](https://github.com/Raphgh31/SILLAGE-/tree/prototype-vallee). Le code de la V15 correspond au commit `e3d5b27`. Vérifier `git status -sb` et les dernières modifications de cette branche. Préserver les travaux plus récents. Le dépôt contient les sources, les plans, les tests et le jeu assemblé. Aucun complément Git nécessaire.

Lire [les priorités](PRIORITES-V15.md) et [le relais technique](../../work/vallee/RELAIS.md). Pour les intentions et les détails, voir [la direction artistique](../../work/vallee/DIRECTION.md), [la conception](../../work/vallee/CONCEPTION.md) et [le guide Electron](../../bureau/README.md). La V73 de la salle grise et la V15 de la Vallée suivent deux numérotations distinctes.

[Dernier menu proposé](../vallee/Lagon-Accueil-V15.png) · [Comparaison V14 et V15](../vallee/Comparaison-Lagon-V15.png). Raph a choisi le Lagon. Son avis sur les derniers ajustements de la V15 reste à recueillir.

## 2. Les cinq priorités établies, dans l’ordre

La référence est `PRIORITES.md`. Les points suivants en précisent l’avancement à la V15.

**1 — Maintenir un prototype jouable à chaque modification. Socle en place, contrôle continu.** Le jeu utilise JavaScript, Canvas et des outils Python. Electron est intégré depuis la V10. Navigateur et application PC partagent le même fichier assemblé. Aucun changement de moteur requis pour viser Steam. Sur Linux, la V10 a été contrôlée sous Electron avec écran virtuel, sans écoute physique du son. La suite complète a réussi en V13. Pour les V14 et V15, les contrôles ciblés du menu et les essais dans Chromium ont réussi. Relancer la suite complète avant le prochain paquet.

**2 — Valider Windows avant de produire d’autres zones. Prochain jalon ouvert.** Le dernier paquet Windows assemblé était la V14. Les sources et le menu sont en V15. Construire la V15 à jour et tester le ZIP entièrement extrait, hors connexion, sur un vrai PC Windows 10 ou 11 x64 avec manette et sortie audio. L’application de développement est non signée. En cas de blocage, relever le message sans désactiver les protections. Demander l’intervention de Raph si ce matériel reste inaccessible.

- Vérifier le lancement, la lisibilité à 100, 125 et 150 %, F11, Alt + Entrée, Échap et la reprise.
- Parcourir la Vallée au clavier puis à la manette dans les deux sens. Débrancher et reconnecter la manette, changer de fenêtre, surveiller les commandes bloquées.
- Écouter les trois piles et les deux pivots. Couper le son, rouvrir le jeu, vérifier les réglages.
- Relever la configuration, les temps par image et la mémoire sur plusieurs boucles, notamment pendant le dash et les reflets. Viser 60 images/s. La configuration minimale reste à définir.

**3 — Construire une première boucle de jeu persistante. Partiellement fait.** Accueil, pause, reprise immédiate et réglages mémorisés existent. Prochain travail prévu sur les commandes personnalisables. Après validation Windows, relier un deuxième lieu par la station, puis définir le point de reprise durable. Distinguer chute, mort, reprise et redémarrage volontaire. Versionner la sauvegarde et tester interruption d’écriture, corruption et migration. Aujourd’hui, fermer le jeu ne conserve pas la progression.

**4 — Préparer la production des niveaux.** Séparer progressivement simulation, rendu et données. Garder la grille, les tests de déplacement et les captures de référence. Mesurer le coût du passage entre deux zones avant de choisir un format ou de créer un éditeur. Éprouver une courte séquence complète avec exploration, combat, retour et découverte d’un raccourci.

**5 — Préparer la diffusion et les tâches hors développement.** Commencer dès maintenant l’inventaire des sources, droits, crédits, sons et contenus générés par IA. Les crédits audio existants sont dans `work/audio/credits.md`. Avant une démo publique, vérifier identité, disponibilité du nom, licences, signature éventuelle et conditions Steamworks à jour. Raph décide des démarches, frais et publications. Prévoir un test sur branche Steam privée. Steam Cloud et succès viendront après stabilisation des sauvegardes et de la progression. La diffusion Steam reste un objectif.

## 3. Ce que Raph veut préserver

**La Ligne muette.** Une voyageuse traverse une ancienne ligne de transport sous la neige. Des relais s’éveillent après son passage. Les constructions doivent laisser deviner une technologie avancée disparue. Chaque câble, appui et machine doit avoir une raison d’être. Soigner la logique des charges, la profondeur des façades et les raccords avec le sol. Les références Hollow Knight et Silksong ont servi à étudier les silhouettes, le vide, la lumière et la narration par le décor. Le monde doit garder sa propre identité.

**Menu.** Parmi trois essais, Raph a retenu le Lagon. L’Arche et le Dormeur restent sélectionnables. L’eau du menu a été remplacée par un chemin enneigé, puis le sol a été abaissé pour laisser plus de place aux tours. Brume basse en nappes, neige, deux tours en retrait, arcades et contreforts. Le dernier retour de Raph demandait des détails plus froids, mystérieux et fins. La V15 remplace le cuivre dominant par des métaux bleu nuit, des iris gravés et des fentes de lumière. L’iris gauche pulse environ toutes les neuf secondes. Les lanternes et la clef gardent un accent ambré. Préserver la lisibilité du titre et des choix. Le décor du menu est distinct du niveau.

**Vallée jouable.** Les mains géantes ont été abandonnées à la demande de Raph. Garder le visage du Dormeur. L’Arche est soutenue, le Lagon conserve son eau abaissée et trois piles de pierre franches au premier plan. Le pivot gauche du pont repose sur une pile. Les plaques métalliques enneigées se traversent sans saut dans les deux sens. Le toit de la cabine fixe sert d’appui au col. Les huit relais lumineux et sonores sont facultatifs. Une chute ramène au dernier appui sûr et préserve les relais, un retour au départ les éteint.

**Caméra et mouvement.** Suivi horizontal, hauteur fixe même en dash, grille de pixels régulière. Cadrage B de 960 × 540, facteur entier 2 en 1920 × 1080. Dash doublé au sol et en l’air uniquement dans la Vallée. À revoir à vitesse réelle avec Raph avant publication, notamment la lecture des sauts sur les piles et la cabine, ainsi que l’écho entre le pivot et le Dormeur.

## 4. Travailler sans perdre les acquis

- Menu et pause dans `work/accueil.js`, peinture du menu enneigé dans `work/lagon.js`. Jeu dans `work/vallee.js`. Parcours dans `work/vallee/lieu.py`, huit plans dans `peindre.py`, machines et gare dans `ligne.py`. Conserver les anciennes découpes utilisées pour les collisions. Modifier les sources puis reconstruire.
- Serveur du dépôt sur un port libre. `/?vallee` ouvre le menu, `/?vallee&jeu` lance le parcours. La racine sans paramètre ouvre la salle grise, à préserver au pixel près.
- Échap ou Start pour la pause. Flèches horizontales pour le paysage. En jeu, 1/2/3 pour les cadrages, G pour figer, N pour avancer d’une image, T pour ralentir, H pour masquer l’interface, I pour le dash, E pour l’affichage et R pour recommencer.
- Depuis la racine, avec Python 3.11 ou supérieur et les dépendances du dépôt, régénérer les plans uniquement si le décor jouable a changé. Utiliser un dossier de sortie neuf pour Electron.

```sh
(cd work && python vallee/lieu.py && python vallee/peindre.py)
python reconstruire.py
python verifier.py
python bureau/assembler.py win32 Sillage-V15-Windows-x64
```

Pour tester localement, lancer séparément `python -m http.server 3001 --directory output` puis ouvrir `http://127.0.0.1:3001/?vallee`. Tests ciblés dans `work/checkaccueil.py` et `work/checkvallee.py` avec la variable SILLAGE_URL pointant vers le serveur. Ajouter un contrôle pour chaque nouvelle règle.

**Méthode préférée.** Raph veut un travail autonome et soigné. Comparer plusieurs variantes si utile, examiner une capture avant intégration, vérifier en mouvement et fournir un lien directement jouable avec un avant/après lorsque pertinent. Signaler les limites des tests. Documents et commits en français. Ne rien modifier hors de la Vallée pour une retouche de celle-ci. Ne jamais pousser sur main sans l’accord de Raph.
