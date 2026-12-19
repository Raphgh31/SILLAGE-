# Sillage · Reel Instagram « Évolution »

Vidéo hors série (pas un épisode Week) : l'évolution du jeu de la V1 à la V67, sur un même geste (course, saut, réception), filmée directement dans chaque version jouable du dépôt. Version anglaise seulement.

| Fichier | Usage |
| --- | --- |
| `sillage-evolution.mp4` | Reel à publier : 1080×1920, 60 i/s, 21,0 s, musique et bruitages, −14 LUFS |
| `sillage-evolution-sans-musique.mp4` | Bruitages seuls, pour poser un son tendance d'Instagram |
| `sillage-evolution-bande-son.wav` | Musique seule (sans bruitages) |
| `couverture.png` | Couverture : V1 et V67 côte à côte, « 67 versions of my game » |
| `planche-controle.png` | Une image sur dix de la vidéo finale |
| `pipeline/` | Tout ce qu'il faut pour refaire la vidéo (`sh pipeline/fabriquer.sh <dépôt> <dossier>`) |

## Squelette (120 BPM, 1 temps = 30 images)

| Temps | Image | Texte |
| --- | --- | --- |
| 0–3 s | V1 : course et deux sauts | **day 1** of my game |
| 3–8 s | Une version par seconde, coupe sur chaque décollage : V21 salto · V38 première Fury · V42 Nacre · V44 dash · V55 pirouette au sabre | compteur « v21 »… qui défile entre deux versions |
| 8–13 s | Les ennemis, à la version où ils sont arrivés : V57 Gardien des météores · V60 Bretteur · V62 Scarabraise · V63 Fauche-Astre · V66 Bastion. L'héroïne saute au-dessus de chaque attaque | compteur en haut à droite |
| 13–16 s | Drop : V67, Fury s'allume pile sur le temps, saut, dash, deux fois | **v67** today |
| 16–18,5 s | V1 et V67 côte à côte, même saut au même instant | day 1 · today |
| 18,5–21 s | V67 en course, logo | follow to join **the adventure** |

La fin boucle sur le début : même foulée, même position du fond et accord de mi qui retombe sur le la du début. Le Reel se relance sans couture visible, ce qui allonge le temps de visionnage.

## Ce qui a guidé les choix

- **Une ligne de temps commune.** Toutes les prises de l'héroïne seule suivent la même chorégraphie, à l'image près. À chaque coupe, elle garde sa foulée et sa place, et seule la version change : c'est l'effet de métamorphose. Le fond est recalé quand Fury ou le dash ont changé la vitesse (`pipeline/calage.py`).
- **Seulement des étapes visibles.** Mesure au pixel : sur la course et le saut, l'image ne change que 5 fois en 67 passages d'une version à la suivante (V3, V39, V42, V59, V60). Les versions sans changement visible sont écartées, de même que les doublons proches (V39 miel et corail, voisine de la Fury de la V38 ; V43, premier dash ; V52, première pirouette).
- **Un compteur honnête.** Il ne défile que sur des versions dont la course est identique au pixel près à la prise affichée : V2 à V20, V22 à V37, V45 à V54. La V59 n'apparaît jamais : l'héroïne y était deux fois plus petite (grille corrigée en V60), et le Bretteur est donc montré en V60.
- **Pixels nets.** Fenêtre de 1200×928 : `scale` vaut 2 dans toutes les versions. Un pixel de l'héroïne vaut donc 2 points du canvas, agrandis ×3 au plus proche voisin, soit 6 pixels de vidéo, dans tous les plans. Le sol est à la même hauteur partout.
- **Textes.** Archivo Black, Archivo 800 et Archivo 800 italique, ombre portée nette prune, or miel `#F2C46D`. Tout est entre y = 232 et y = 1580 et à gauche de x = 920. Les phrases restent au moins 2,5 s à l'écran, le compteur seul change plus vite.
- **Photosensibilité.** Le Gardien clignote en blanc environ 8 fois par seconde quand il se met en colère. Ce passage est coupé : le plan commence juste après, sur la pluie de météores, et ne garde qu'un seul éclair (son passage en seconde phase).

## Comment c'est filmé

- Chaque `index.html` autonome (`versions/<v>/`, `output/index.html` pour la V67) est ouvert en fichier local avec Playwright et le Chromium préinstallé. La boucle temps réel est coupée (`requestAnimationFrame = () => 0`), puis le jeu avance par `tick(1/240)`, quatre pas par image. Le clavier est simulé (`keys`, `jumpPress()`, `pressAir()`, `startSpin()`, `activateFury()`).
- Prises de l'héroïne seule : sol prolongé, obstacles retirés (`blocks.splice(1)`), caméra calée sur l'héroïne (`cam = px`, `base = 0`).
- Ennemis : mode de chaque arène (`?boss`, `?duel`, `?scarabees`, `?fauche`, `?bastion`), caméra fixe cadrant l'héroïne et l'ennemi. `Math.random` est remplacé par un générateur à graine, pour que l'IA fasse la même chose à chaque capture. Le Scarabraise est retourné face à l'héroïne (sinon il patrouille dans l'autre sens et ne charge pas), et l'héroïne est rapprochée du Bretteur (sinon il reste hors champ).
- Musique et bruitages synthétisés en Python, sans échantillon (`pipeline/music.py`, instruments repris de Week 2). Les bruitages de l'héroïne suivent les appels réels à `fx()` relevés pendant la capture. Ceux des ennemis sont placés à l'œil sur les planches (`ENEMY_FX` dans `render.py`). Mastering avec `master.py` : −14 LUFS, plafonds −1,7 dBTP (mix) et −1,8 dBTP (bruitages seuls) avant l'AAC, qui remonte les crêtes d'environ 0,5 dB.

## Vérifications faites

- Décodage complet des deux vidéos : 1 260 images, 21,0 s, H.264 + AAC 48 kHz.
- Son mesuré sur les fichiers finaux (ebur128) : −14,0 LUFS, crête vraie −1,7 dBFS (avec musique) ; −14,5 LUFS, −1,5 dBFS (bruitages seuls).
- Écart d'image à image (`pipeline/verifier.py`) : aucun saut hors des coupes voulues, sauf l'éclair unique du Gardien (images 515 à 530), qui vient du jeu.
- Raccords mesurés dans les relevés de capture : même pose et même pas de fond à chaque coupe de la partie « versions », et à la boucle.
- Planches de contrôle image par image regardées (cadrage, textes, compteur).

**Non vérifiable ici :** l'écoute (équilibre musique et bruitages, rendu sur haut-parleur de téléphone), la lecture sur un vrai téléphone avec l'interface d'Instagram par-dessus, et le ressenti du rythme à vitesse réelle.

## Légende (EN)

> 67 versions of my game, one jump.
> From day 1 to today: saltos, Fury, a dash, a sword spin… and now enemies.
> Which version was your favorite? Comment the number.
>
> #indiedev #pixelart #gamedev #devlog #indiegame

## Conseils de publication

- **Couverture** : `couverture.png` (choisir « Ajouter depuis la pellicule »), pour que la grille du profil montre l'avant-après.
- **Accroche** : la première image porte déjà « day 1 of my game ». Ne pas ajouter de titre Instagram par-dessus.
- **Commentaire épinglé** : relancer la question (« Which version should come back? Comment the number »). Les réponses chiffrées sont faciles à écrire et font monter les commentaires.
- **Son** : publier la version avec musique. Pour suivre une tendance, prendre `sillage-evolution-sans-musique.mp4` et poser un son tendance à faible volume : les bruitages restent synchronisés.
- **Boucle** : ne pas couper la fin dans l'éditeur d'Instagram, le raccord de boucle est calculé à l'image près.
- Publier à une heure où l'audience est active (voir les statistiques du compte), et répondre aux premiers commentaires dans la première heure.
