# Sillage · Impacts V67

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=67) · [Atelier](https://raphgh31.github.io/SILLAGE-/?impacts&v=67) · [Diagnostic](https://raphgh31.github.io/SILLAGE-/?impacts=debug&v=67) · [Scarabraise](https://raphgh31.github.io/SILLAGE-/?scarabees&v=67) · [Gardien](https://raphgh31.github.io/SILLAGE-/?boss&v=67) · [Bretteur](https://raphgh31.github.io/SILLAGE-/?duel&v=67) · [Fauche-Astre](https://raphgh31.github.io/SILLAGE-/?fauche&v=67) · [Bastion](https://raphgh31.github.io/SILLAGE-/?bastion&v=67)

## En pratique

Le menu **Impacts** se replie en cliquant sur son titre. Choisir un adversaire puis une situation. **Rejouer** réinitialise la scène. **Libre** laisse la main. Le bouton **+1 image** met en pause puis avance de 1/60 s, gel compris. Le sélecteur propose la vitesse normale, ½ et ¼. La vie infinie concerne l’héroïne. Les réglages de l’atelier ne sont pas sauvegardés.

En diagnostic, le blanc délimite le sabre, le vert les corps, le jaune une garde, le rouge un danger et le violet un contact récent. Le bandeau indique le dernier événement, ses dégâts, le gel restant et l’invulnérabilité. Les cadres sont des aides de lecture. Le masque du Gardien suit les pixels de chaque pose et les croissants utilisent leur géométrie propre.

En jeu normal, les paramètres d’URL `secousse`, `flash`, `particules` et `vibration` vont de 0 à 1. [Exemple de confort](https://raphgh31.github.io/SILLAGE-/?secousse=0&flash=0&particules=0.3&vibration=0&v=67). Ils modulent les retours d’impact. Les signaux d’attaque, les tracés de lame et les animations originales restent visibles. Ajouter `hd` pour rechercher les exports facultatifs si les fichiers ont été restaurés sur le serveur.

## Films du moteur

[V66 / V67](output/comparatif-impacts-v67.mp4) · [Ralenti ×¼](output/ralenti-impacts-v67.mp4) · [Sabre](output/sabre-impacts-v67.mp4) · [Blessures](output/blessures-impacts-v67.mp4) · [Bastion](output/bastion-impacts-v67.mp4) · [Fauche-Astre](output/fauche-impacts-v67.mp4) · [Coups fatals](output/fatals-impacts-v67.mp4)

Chaque plan utilise le canevas de jeu à 960 × 640, les commandes d’attaque et les pas du moteur. Les scènes préparent les distances, le compteur de garde, la posture ou les derniers PV. Les films de mort montrent le contact fatal et le début de la chute. Les deux comparatifs recadrent les mêmes séquences, V66 à gauche et V67 à droite. Le comparatif à vitesse réelle utilise la piste V67. Le ralenti est muet. Les films individuels utilisent le mixage hors ligne du moteur. Aucun effet de combat n’est ajouté au montage.

## Diagnostic initial

La référence est `804cb89`. Dans la V66, `faPlay` et `startMove` effaçaient le registre des touches. Deux arcs contre le Fauche-Astre pouvaient retirer trois PV, vérifié dans la capture. Le même scénario en retire deux en V67. `strikeBastion` quittait la branche de garde avant la mort et `baDecide` pouvait retenir une attaque de poids nul. La simulation partageait les secousses aléatoires avec le générateur des décisions ennemies.

- `room.js` lance les attaques. Chaque lancement reçoit un numéro, puis chaque coupe sa clé. `slashBox` conserve les poses 12–13 et 19–20. `strikeBoss`, `strikeDuel`, `scarabTick`, `strikeFauche` et `strikeBastion` gardent les conditions propres aux adversaires.
- `contact` vérifie le chevauchement et l’obstacle horizontal au niveau de la touche. `onSurface` cherche un pixel opaque dans cette intersection et conserve le contact de boîte en dernier recours. `blade` borne les dégâts aux PV restants. Les portes et les réactions restent dans les machines d’états existantes.
- `hurtPlayer` conserve le recul, la perte d’appui et les 1,4 s d’invulnérabilité. Les dégâts reçus interrompent le sabre. Les dangers du Gardien, du Bretteur, du Fauche-Astre et du Bastion sont retirés à leur mort.
- `feedback` lance le son, la vibration disponible et le gel. `impactFrame` consomme le gel avant de poursuivre par pas de 1/240 s au maximum. Les gels concurrents prennent le maximum. Les entrées d’action sont mémorisées pendant le gel. Le saut garde son tampon existant. Les contacts graphiques expirent après 360 ms de simulation, avec un plafond de 12.
- `kick` amortit la secousse sur la grille. `drawHits` dessine les filets, éclats et ponctuations avant l’interface. `bossSound` utilise le bus existant avec bruit filtré et oscillateurs. Les moteurs standard du navigateur sont sollicités au plus une fois par intervalle de 88 ms de simulation.

## Paramètres

Durées en ms, amplitude nominale en pixels de jeu, moteurs de 0 à 1, fréquence de départ en Hz avant variation. L’arrondi à la grille et le plafond de trois pixels s’appliquent après combinaison. La durée de vibration vaut le gel plus 28 ms, plafonnée à 110 ms. Le vide garde seulement le souffle existant. La matière ou l’issue du contact peut primer sur le profil du deuxième arc.

| Profil | Gel | Caméra | Faible | Fort | Hz | Éclats | Couleur |
|---|---:|---:|---:|---:|---:|---:|---|
| vide | 0 | 0 | 0 | 0 | 0 | 0 | #fff |
| léger | 13 | .5 | .16 | .03 | 360 | 4 | #ffb151 |
| sabre | 26 | 1 | .28 | .13 | 260 | 6 | #ffe4ae |
| revers | 34 | 1.4 | .4 | .21 | 210 | 8 | #fff2ce |
| armure | 22 | 1 | .32 | .18 | 128 | 5 | #ffa358 |
| parade | 16 | .8 | .42 | .07 | 880 | 6 | #cce8ff |
| bloc | 18 | 1 | .46 | .12 | 620 | 7 | #ffd182 |
| noyau | 44 | 2 | .34 | .46 | 176 | 9 | #fff697 |
| bris | 59 | 2.6 | .6 | .54 | 110 | 14 | #ffc450 |
| blessure | 41 | 2 | .32 | .48 | 145 | 7 | #ff8793 |
| rupture | 50 | 2 | .48 | .41 | 226 | 10 | #ffe7a4 |
| poussée | 36 | 1.8 | .46 | .25 | 195 | 5 | #ffb875 |
| ascension | 40 | 1.7 | .34 | .37 | 310 | 6 | #ffd7bc |
| charge | 47 | 2.4 | .23 | .58 | 106 | 8 | #ffac80 |
| sol | 30 | 1.8 | .12 | .4 | 86 | 9 | #ebc8a9 |
| projectile | 12 | .7 | .21 | .08 | 185 | 4 | #ffc083 |
| mort | 55 | 2 | .48 | .48 | 134 | 11 | #ffcc7c |
| final | 79 | 3 | .54 | .67 | 93 | 15 | #fff1c0 |

## Vérifications et mesures

Chromium 156 sous Linux, jeu autonome servi en HTTP. Les scripts de `verifier.py` couvrent les anciennes poses et trajectoires, les rebonds, l’esquive, le franchissement, les dashs, Fury, les attaques, les cinq rencontres et l’audio. Le contrôle complémentaire `work/checkimpacts.py` appelle la vraie boucle temporelle. Il teste notamment les points suivants.

- Un dégât et une mort par adversaire à 30, 60, 120 et 144 Hz simulés. Le rendu est appelé lors de ces essais et la caméra est contrôlée. La comparaison visuelle des effets est faite sur des images extraites des captures.
- Premier coup, revers saisi pendant le gel, mouvement, Fury, vide, obstacle, limites de portée, deux sens et deux cibles.
- Blocage à 0,25 PV, cinquième blocage, dos, noyau, tous les coups en recharge, pilon, perte d’appui et septième coup du Fauche-Astre.
- Dégât pendant l’attaque et en vol, recul près de la porte, invulnérabilité, mort simultanée lors d’une charge de Scarabraise, réapparition et suppression des zones résiduelles.
- Pause et pas unique, changement de visibilité simulé, manette absente et actionneur simulé, jeu muet, effets désactivés, 80 événements au même instant, expiration et 180 secondes de simulation.

### Coût du rendu et de la simulation

`work/benchimpacts.py` alterne les deux versions dans Chromium. Chaque série simule 120 images de 1/60 s à 960 × 640 face au Bastion avec les mêmes deux appuis. Les deux versions laissent 20 PV. Temps CPU du fil principal du moteur de rendu via CDP ThreadTime, hors première chauffe de chaque version. Les suspensions du jeu consomment du temps simulé sans attente active.

| Version | Trois séries en ms par image | Médiane |
|---|---|---:|
| V66 | 9,247 / 9,573 / 7,287 | 9,247 |
| V67 | 6,911 / 7,383 / 7,914 | 7,383 |

Ces mesures concernent un scénario court en environnement partagé. Elles ne mesurent ni la présentation GPU ni la cadence réelle d’un écran. Le gel réduit aussi le nombre de pas physiques exécutés pendant les mêmes deux secondes.

Six séries de 30 scènes avec remise à zéro et ramasse-miettes forcé ont laissé 450 nœuds DOM et 98 écouteurs à chaque relevé. Le tas JavaScript utilisé passe de 2,92 à 3,03 Mo. Cette mesure courte ne suffit pas à exclure une fuite lente.

### Limites

Les sprites et les déplacements validés restent la base des réactions. L’étoffe, la lame et les plaques ne sont pas articulées séparément. La prise de dégâts de l’héroïne reste fondée sur sa boîte et le côté de la source. Le contact graphique du sabre affine les boîtes existantes, sans rendre toutes les collisions exactes au pixel. Les trajectoires rapides reposent sur les petits pas physiques. Le diagnostic ne représente pas toutes les trajectoires futures. Les effets anciens comme les poussières de marche ne sont pas tous commandés par le curseur de particules. Les fréquences, événements de visibilité et vibrations ont été simulés. Aucun essai de manette physique ni écoute comparative sur matériel audio de référence.

### Refaire les captures

Servir la racine du dépôt avec `python -m http.server 3011 --bind 127.0.0.1`, puis dans un autre terminal, à la racine, avec Chromium, Playwright et FFmpeg installés.

```sh
python work/benchimpacts.py
python work/filmimpacts.py 66 fauche-double bastion-bris bastion-coeur scarabees-double
python work/filmimpacts.py 67 bastion-coeur bastion-bloc bastion-bris fauche-double scarabees-double fauche-rupture fauche-saut bastion-recu fauche-recu boss-mort duel-mort scarabees-mort fauche-mort bastion-mort
python work/montageimpacts.py
```

Les 17 scripts de `python verifier.py` ont réussi après reconstruction. Les 113 poses originales et les trajectoires vérifiées par la suite restent conformes. Les six MP4 sonores ont des crêtes décodées entre −4,1 et −0,8 dBFS. Les deux comparatifs ont chacun 480 images.
