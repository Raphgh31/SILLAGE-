# Sillage · Le dash

**Retiré du jeu à la demande de Raph le 26 décembre 2026, à confirmer par lui.** Rien n'est effacé : `?avecdash` le rend (constante `DASH` dans `work/room.js`). Le Col des câbles a été resserré pour se passer de lui.

## V73 · Freinage plus visible

[Jouer](https://raphgh31.github.io/SILLAGE-/?v=73) · [Atelier](https://raphgh31.github.io/SILLAGE-/?dash&v=73) · [Comparatif V72 et V73](https://raphgh31.github.io/SILLAGE-/dash-v73.mp4)

Depuis le repos, les six dessins de la jambe tendue durent ensemble 200 ms au lieu de 100 ms. Le pied glisse puis reste posé avant le redressement. La poussière est un peu plus fournie et se dissipe en 240 ms au lieu de 160 ms. La portée, la vitesse du dash, les interruptions et la sortie en pleine course restent inchangées.

## V72 · Sortie du dash au sol

[Jouer](https://raphgh31.github.io/SILLAGE-/v72.html) · [Atelier](https://raphgh31.github.io/SILLAGE-/v72.html?dash) · [Comparatif V71 et V72](https://raphgh31.github.io/SILLAGE-/dash-v72.mp4)

Dans l’atelier, choisir **Repos** pour voir le dérapage, **Course** pour suivre la foulée et **Reprise** pour repartir pendant le freinage.

En pleine course, maintenir la direction conserve le raccord de la V71. Depuis le repos, si le stick est neutre à 150 ms, le personnage abaisse le bassin et tend la jambe. Au contact à 200 ms, le pied glisse sur les 8,2 derniers pixels de la portée normale en 100 ms. Le personnage se redresse ensuite et retrouve sa lévitation vers 417 ms. Dès le contact, une direction, un saut, une attaque ou un nouveau dash peuvent interrompre cette sortie. La portée totale reste de 143,8 px ou 163,8 sous Fury en terrain libre.

Les 16 dessins sont produits par `work/skid.py`. Le mouvement et les interruptions sont gérés par `work/room.js`, les essais par `work/checksprint.py`. Pour recréer le film, servir output sur le port 3000 puis exécuter `python filmsprint.py` depuis work.

## V71 · Jambes fixes pendant le dash

[Jouer](https://raphgh31.github.io/SILLAGE-/v71.html) · [Comparer les jambes à vitesse identique](https://raphgh31.github.io/SILLAGE-/v71.html?dash) · [Voir les deux versions à vitesse réelle](https://raphgh31.github.io/SILLAGE-/dash-v71.mp4)

La pose 36 de la course sert de base aux jambes pendant toute la traversée. Les bras, le manteau et les cheveux continuent leur cycle. La distance parcourue pilote la lecture des dessins. À portée égale, le dash passe de 44 à 48 pas de simulation au sol (200 ms) et de 38 à 41 en vol (171 ms). La course ordinaire conserve sa vitesse et ses dessins. L’atelier V70 reste accessible dans [l’archive](https://raphgh31.github.io/SILLAGE-/v70.html?dash).

## V70 · Le dash reprend la course rapide

[Jouer](https://raphgh31.github.io/SILLAGE-/v70.html) · [Comparer les dessins](https://raphgh31.github.io/SILLAGE-/v70.html?dash) · [Vidéo V69 et V70 à vitesse réelle](https://raphgh31.github.io/SILLAGE-/dash-v70.mp4) · [Atelier V69](https://raphgh31.github.io/SILLAGE-/v69.html?dash)

Les deux dashs reprennent les 12 poses de course 26 à 37. Le front avance de 2 pixels et les gants restent légèrement en arrière. Le cycle suit la distance réelle, avec 12,64 pixels par pose. Une course enchaînée conserve sa phase. Au sol, le dash dure 44 pas de simulation au lieu de 76 et conserve ses 143,8 pixels, ou 163,8 sous Fury. En vol, il dure 38 pas hors interruption et conserve sa portée horizontale à stick neutre depuis une vitesse horizontale nulle.

L'atelier compare les deux dessins à vitesse identique. Le film compare les vitesses des deux versions. Les sources sont dans `work/sprint.py` et `work/room.js`, les contrôles dans `work/checksprint.py` et `work/checkair.py`. Le script du film V70 est disponible dans le tag v70.

## Archive V69

[Jouer](https://raphgh31.github.io/SILLAGE-/v69.html) · [Comparer dans le moteur](https://raphgh31.github.io/SILLAGE-/v69.html?dash) · [Archive autonome V68](../versions/v68/index.html)

Commencer par **Temps réel**, puis sélectionner **V69 · Finale** et **Course**. Couper les effets pour examiner le geste. Le curseur et les boutons ±1 avancent par pas de 1/240 s. La grille mesure 16 pixels du monde. Le bassin laisse une trace rouge, les chevilles une trace bleue et une verte. Le jaune indique les intervalles d'appui prévus sur terrain plat. La vitesse horizontale est signée.

## Ce qui change à distance

Sur les 19 images environ que dure le mouvement à 60 Hz, la V68 consacrait une grande partie de la lecture à un aller-retour du buste de 18° à 56° puis 10°. Le pied arrière quittait sa contrainte de sol en une seule image du moteur. L'œil suivait cette cassure et la remontée des épaules.

Le buste se stabilise maintenant autour de 31° pendant la traversée. La poussée vient de la jambe arrière, la jambe libre se replie puis vient chercher le sol. Les mèches terminent leur mouvement après le bassin. En vol, les jambes restent libres et la chute a sa propre entrée. La [revue biomécanique du départ de sprint](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684547/) décrit le rôle de la hanche et de la jambe arrière dans la poussée. La durée et les proportions restent celles de Sillage.

A projette davantage le genou et les bras. B rassemble les jambes pendant la suspension. C allonge la jambe avant et retient les épaules. La finale resserre la foulée, maintient la tête et pose le pied avant à partir du pas 56. La marche partage le départ de base. La course, le changement de direction, la réception, la sortie d'attaque et la chute disposent de dessins de raccord sur les 17 premiers pas.

Deux rémanences bleues, ou teintées sous Fury, conservent les positions réellement traversées. Avec une seule, la trace se confond souvent avec le manteau. Avec cinq, elle masque davantage les jambes. Au pic de vitesse, le corps garde 65 % de son opacité. La poussière part de la chaussure au sol. Le souffle est raccourci et le freinage reste silencieux si la course continue dans le même sens. Aucun arrêt sur image ni secousse supplémentaire.

## Planches

[V68](../output/dash69-v68.png) · [Sol](../output/dash69-sol.png) · [Air](../output/dash69-air.png) · [A, B et C](../output/dash69-abc.png) · [Silhouettes](../output/dash69-silhouettes.png)

## Films du moteur à 60 images par seconde

[Avant et après](../output/dash69-comparaison.mp4) · [Ralenti au quart](../output/dash69-ralenti.mp4) · [Trois propositions](../output/dash69-abc.mp4) · [Sans effets](../output/dash69-sans.mp4) · [Avec effets et Fury](../output/dash69-avec.mp4)

[Marche et reprise de course](../output/dash69-course.mp4) · [Freinage et retournements](../output/dash69-freinage.mp4) · [Montée et chute](../output/dash69-air.mp4) · [Cheveux et manteau](../output/dash69-cheveux.mp4) · [Fauche-Astre et Bastion](../output/dash69-combat.mp4)

Les films sont muets. Les sons sont dans le jeu. La comparaison emploie les dessins de la V68 avec la simulation commune de l'atelier. Pour retrouver aussi la chronologie exacte de ses effets, utiliser l'archive V68.

## Mesures

Déplacement maximal entre deux pas consécutifs, en pixels locaux avant arrondi, sur les 76 dessins de base. Le cou sert de repère pour la tête.

| Repère | V68 sol | V69 sol | V68 air | V69 air |
|---|---:|---:|---:|---:|
| Bassin | 1,23 | 0,50 | 1,46 | 0,12 |
| Cheville arrière | 15,55 | 2,56 | 7,85 | 1,55 |
| Genou arrière | 12,41 | 2,45 | 6,36 | 1,08 |
| Cou | 1,60 | 0,60 | 2,17 | 0,32 |

Sur sol plat, le point de cheville reste à moins de 0,011 px horizontalement et à 1 px verticalement sur les pas 0–17 et 56–75, dans les deux sens, Fury comprise. Le contrôle porte sur le squelette. Les contours des chaussures dépendent aussi de l'arrondi et les collisions peuvent interrompre l'appui. Portée à l'arrêt de 143,8 px ou 163,8 sous Fury. La sortie anticipée en course reste possible au pas 62.

Depuis la racine, lancer `python reconstruire.py`, puis `python verifier.py`. Pour les captures, servir le dossier output sur le port 3000 puis exécuter `python filmdash69.py` depuis work avec Chromium et FFmpeg. Les commandes ont été simulées. Le ressenti sur DualSense physique reste à confirmer.
