# Sillage · Reel Instagram « Week 1 » (v2)

| Fichier | Usage |
| --- | --- |
| `sillage-week1.mp4` | Version anglaise à publier : 1080×1920, 60 i/s, 29,0 s, musique et bruitages, −14 LUFS |
| `sillage-semaine1.mp4` | Version française, même montage et même bande-son |
| `sillage-week1-sans-musique.mp4` · `sillage-semaine1-sans-musique.mp4` | Bruitages seuls, pour poser un son tendance d'Instagram |
| `sillage-week1-bande-son.wav` | Musique seule |
| `couverture-en.png` · `couverture-fr.png` | Première image, à choisir comme couverture |
| `pipeline/` | Scripts pour refaire ou corriger le montage, et préparer la Week 2 |

## Changements de la v2

- **Pixels nets.** La capture d'écran étalait chaque pixel du jeu sur 1,875 px flous : le jeu tournait à 3 px d'appareil par pixel, puis l'enregistrement a réduit l'image de 0,625. Le personnage est désormais reconstruit sur la grille du jeu, recalée à chaque image. Chaque pixel reprend sa couleur exacte dans la palette du jeu (16 couleurs, normale ou Fury), puis il est agrandi au plus proche voisin. La taille des pixels et les cadrages ne changent pas. Le décor, fait d'aplats, reçoit un filtre de contraste qui rend ses arêtes franches. Les tenues du vote sont recapturées à l'échelle entière 2, puis agrandies exactement ×3.
- **Coupé.** La séquence « then 30 seconds to recharge » (bonds sous Fury et accroche entre deux murs) et la phrase « what she can do so far: ». Le départ de course enchaîne directement sur la première mécanique.
- **Une seule famille de polices.** Les étiquettes des mouvements et « FURY » passent en Archivo Black, comme le titre.
- **Temps de lecture.** Chaque phrase reste au moins 2,5 s à l'écran : aparté du titre de 2 à 2,5 s, « every week » de 2 à 3 s, « 10 seconds where she runs up walls » de 1,8 à 2,5 s, aparté du décor gris de 1,25 à 2 s. Les étiquettes « wall jump » et « ledge climb » restent 0,85 et 1,15 s, contre 0,67 et 0,83 s avant.
- **Durée.** 29,0 s au lieu de 30 s. Le drop tombe toujours à 16,0 s sur l'image de la transformation.

## Squelette (120 BPM, 1 temps = 0,5 s)

| Temps | Image | Texte EN · FR |
| --- | --- | --- |
| 0–4 s | Fury : sprint, paume au mur, ralenti sur la course verticale, puis bonds | **WEEK 1** of making my own video game · **SEMAINE 1** de la création de mon jeu vidéo ; aparté dès 1,5 s |
| 4–7 s | Sauts de plateforme, puis départ de course | from now on, a new devlog **every week.** · désormais, un devlog **chaque semaine.** |
| 7–14 s | 01 voltige · 02 glissade · 03 rebond mural · 04 rétablissement · 05 prise murale · 06 combo à l'épée | étiquettes numérotées |
| 14–16 s | Attente, zoom lent | but my favorite part is... · mais ma partie préférée, c'est... |
| 16–20 s | Transformation (drop), sprint, course verticale | **FURY** · 10 seconds where she runs up walls · 10 secondes où elle court sur les murs |
| 20–23 s | Course dans le décor gris | **331** frames of animation · images d'animation, avec un aparté sur le décor gris |
| 23–29 s | Les six tenues animées | help me pick her colors · aide-moi à choisir ses couleurs → comment 1 to 6 · commente de 1 à 6 → results in week 2 · résultat en semaine 2 |

## Anglais ou français : l'effet sur la visibilité

- **Instagram recommande selon la langue.** Un Reel est d'abord testé auprès de ses abonnés et de personnes aux intérêts proches. La langue des textes et de la légende oriente vers qui il est poussé ensuite.
- **La traduction automatique de Meta (Meta AI translations) ne change rien ici.** Elle double la voix, et le français est pris en charge depuis juillet 2026. Cette vidéo n'a pas de voix, et le texte incrusté n'est jamais traduit. Seule la légende peut l'être, par l'utilisateur, avec « Voir la traduction ».
- **L'anglais vise le plus grand public** des devlogs et du pixel art, avec plus de concurrence. Le français vise un public plus petit, plus facile à toucher au départ, et plus proche de toi pour les commentaires.
- **Conseil d'Adam Mosseri (responsable d'Instagram).** Suivre les pays d'audience dans les statistiques et investir là où l'engagement apparaît vraiment.
- **Façon de publier.** Ne pas publier les deux versions comme deux Reels normaux sur le même compte : tes abonnés verraient deux fois la même vidéo, et chacune diluerait l'autre. Publier la version de la langue choisie en Reel normal. Tester l'autre en « Trial reel » : elle est montrée uniquement à des non-abonnés, ne s'affiche pas sur ton profil, et tu compares les deux après 24 à 72 h. Ensuite, garder la langue gagnante pour toute la série, avec une légende courte dans l'autre langue en dessous.

## Légendes

**EN**

> Week 1 of making my own video game (ok… I'm actually 30 days in).
> Sillage is a 2D pixel art platformer: parkour, sword combos and Fury, 10 seconds where she runs up walls.
> From now on, a new devlog every week.
> Help me pick her colors: comment 1 to 6. Results in week 2.
>
> #indiedev #pixelart #gamedev #devlog #indiegame

**FR**

> Semaine 1 de la création de mon jeu vidéo (bon… ça fait déjà un mois).
> Sillage, c'est un jeu de plateforme 2D en pixel art : parkour, combos à l'épée et Fury, 10 secondes où elle court sur les murs.
> Désormais, un devlog chaque semaine.
> Aide-moi à choisir ses couleurs : commente de 1 à 6. Résultat en semaine 2.
>
> #jeuvideo #pixelart #gamedev #devlog #indiedev

## Conseils de publication

1. Publier le fichier natif, sans filigrane d'une autre application. Couverture : la première image.
2. Épingler un premier commentaire (« 1, 2, 3, 4, 5 or 6? » ou « 1, 2, 3, 4, 5 ou 6 ? ») et répondre dans la première heure.
3. Son tendance : publier la version « sans musique » et ajouter le son dans Instagram, volume du son original vers 60 %. Les accents de montage sont calés sur la musique d'origine.
4. Week 2 : annoncer la tenue gagnante dès la première image.

## Refaire le montage

```bash
cd promo/week1/pipeline
mkdir -p travail && cp <capture>.mp4 travail/gameplay.mp4
python3 track.py travail/gameplay.mp4 track.json                 # suivi du personnage
ffprobe -v error -select_streams v -show_entries frame=pts_time -of csv=p=0 travail/gameplay.mp4 > pts.txt
python3 -m http.server 3000 --directory ../../../output &        # puis :
node shot5.js                                                    # attente du personnage dans les 7 palettes, échelle 2
SILLAGE_LANG=en python3 render.py travail/video_en.mp4           # image (≈ 20 min la 1re fois, cache ensuite)
SILLAGE_LANG=fr python3 render.py travail/video_fr.mp4
python3 music.py travail && python3 master.py travail travail/mix.wav
ffmpeg -i travail/video_en.mp4 -i travail/mix.wav -c:v copy -c:a aac -b:a 256k sillage-week1.mp4
```

Le découpage, les textes des deux langues et les bruitages se règlent dans `edl.py`, la restauration des pixels dans `restore.py`. Dépendances : `numpy scipy pillow opencv-python-headless pyloudnorm`, ffmpeg, Playwright.

Sources : [Hootsuite, algorithme Instagram 2026](https://blog.hootsuite.com/instagram-algorithm/) · [Creatorflow, signaux cités par Adam Mosseri](https://creatorflow.so/blog/instagram-algorithm/) · [Meta, traductions IA des Reels](https://about.fb.com/news/2025/10/discover-reels-around-world-meta-ai-translation/) · [Metricool, cinq nouvelles langues dont le français](https://metricool.com/meta-ai-translations/) · [Kontentino, conseils de Mosseri pour la portée internationale](https://www.kontentino.com/q-and-a/instagram-global-reach/) · [Meta, Trial reels](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first/) · [How To Market A Game](https://howtomarketagame.com/seven-great-tips-for-marketing-your-indie-game-on-tiktok/) · [Hopper HQ, zones sûres](https://www.hopperhq.com/blog/instagram-reel-size/)
