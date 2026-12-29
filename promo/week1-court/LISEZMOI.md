# Sillage · Reel Instagram « Week 1 », version courte (anglais)

| Fichier | Usage |
| --- | --- |
| `sillage-week1-court.mp4` | Version à publier : 1080×1920, 60 i/s, 19,5 s, musique et bruitages, −14 LUFS |
| `sillage-week1-court-sans-musique.mp4` | Bruitages seuls, pour poser un son tendance d'Instagram |
| `couverture.png` | Première image, à choisir comme couverture |
| `pipeline/` | Scripts pour refaire ou corriger le montage |

## Ce qui change par rapport à la v2 (29 s)

- **Une seule source, sans restauration.** Tout vient de l'enregistrement d'écran du 14 décembre (téléphone, 788×1216, 60 i/s). Un pixel du jeu y occupe 4,5 pixels nets. Chaque image est agrandie au plus proche voisin, puis réduite par moyenne de zone : les bords restent francs, sans halo ni lissage.
- **Moins zoomé.** 7,5 pixels de sortie par pixel de jeu pour presque tous les plans, 7,9 pour l'accroche et 7,8 pour le rebond mural (bulle hors champ). La v2 montait de 9 à 12 pendant l'accroche et Fury.
- **Caméra fixe.** Chaque plan garde un cadre immobile, sans suivi, sans zoom et sans secousse. Seul le dernier plan se rapproche lentement du personnage. Le cadre retenu est celui qui gêne le moins sur la durée du plan : tête sous le texte, pieds au-dessus des boutons, personnage toujours entier.
- **La bulle du téléphone n'apparaît jamais.** `track.py` repère la bulle claire, la bulle sombre qui glisse depuis le bord gauche et l'écran voilé de bleu. `render.py` vérifie à chaque image qu'aucune trace n'entre dans le cadre, à 0,3 s près.
- **Coupé.** La séquence Fury (absente de l'enregistrement) et son annonce « but my favorite part is… », ainsi que le vote des couleurs : la tenue Nacre est choisie et les vignettes n'étaient pas des enregistrements. La fin devient un appel à commenter.
- **Durée.** 19,5 s au lieu de 29 s. Le drop tombe à 14,0 s sur le compteur d'images. L'aparté « (ok, I started a month ago) » reste 2,75 s, chaque étiquette de 1,75 à 2,25 s.
- **Rebond mural seulement.** L'attente au pied du mur est coupée : le personnage arrive contre la paroi (47,8 s) et le plan enchaîne sur le bond par-dessus (48,45 s). L'étiquette « wall grab » est retirée.
- **Compteur mis à jour.** 595 images d'animation dans la V44 : 331 dans l'atlas, 112 pour le saut vers le mur et 152 pour le dash au sol et en vol.

## Squelette (120 BPM, 1 temps = 0,5 s)

| Temps | Image (source) | Texte |
| --- | --- | --- |
| 0–3,5 s | Deux sauts de chat, ralenti ×0,4 sur chaque main posée (51,95–54,43 s) | **WEEK 1** of making my own video game · aparté de 0,75 à 3,5 s : (ok, I started a month ago) |
| 3,5–6 s | Bond et réception (17,6 s), puis course et petit bond (49,55 s) | from now on, a new devlog **every week.** |
| 6–14 s | 01 glissade · 02 rebond mural · 03 rétablissement · 04 combo à l'épée (ralenti ×0,5) | étiquettes numérotées, 1,75 à 2,25 s chacune |
| 14–17 s | Drop : course et bond au ralenti ×0,5 (22,95 s) | **595** frames of animation · (the world is still grey boxes. for now.) |
| 17–19,5 s | Lévitation au repos, ralenti ×0,75, lent rapprochement | what should she learn **next?** · comment **below** · logo |

## Légende

> Week 1 of making my own video game (ok… I'm actually 30 days in).
> Sillage is a 2D pixel art platformer: parkour, sword combos and a lot of hand-made frames.
> From now on, a new devlog every week.
> What should she learn next? Tell me in the comments.
>
> #indiedev #pixelart #gamedev #devlog #indiegame

## Conseils de publication

1. Publier le fichier natif, sans filigrane d'une autre application. Couverture : la première image.
2. Épingler un premier commentaire, par exemple « Wall run? Double dash? Something else? », et répondre dans la première heure.
3. Son tendance : publier la version « sans musique » et ajouter le son dans Instagram, volume du son original vers 60 %. Les accents du montage sont calés sur la musique d'origine.
4. La vidéo est courte et la dernière image enchaîne sur l'accroche : elle se regarde volontiers en boucle, ce qui compte dans le temps de visionnage.

## Refaire le montage

```bash
cd promo/week1-court/pipeline
mkdir -p travail && cp <capture>.mp4 travail/gameplay.mp4
python3 track.py travail/gameplay.mp4 track.json      # suivi du personnage et repérage de la bulle
python3 edl.py                                        # découpage, textes et bruitages
python3 render.py travail/video_en.mp4                # image (≈ 6 min)
python3 music.py travail && python3 master.py travail travail/mix.wav
python3 master.py travail travail/sfx.wav --no-music
ffmpeg -i travail/video_en.mp4 -i travail/mix.wav -c:v copy -c:a aac -b:a 256k sillage-week1-court.mp4
```

Les plans, les textes et les bruitages se règlent dans `edl.py`. Dépendances : `numpy scipy pillow pyloudnorm`, ffmpeg.
