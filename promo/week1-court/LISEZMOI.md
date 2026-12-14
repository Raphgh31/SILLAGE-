# Sillage · Reel Instagram « Week 1 », version courte (anglais)

| Fichier | Usage |
| --- | --- |
| `sillage-week1-court.mp4` | Version à publier : 1080×1920, 60 i/s, 18,0 s, musique et bruitages, −14 LUFS |
| `sillage-week1-court-sans-musique.mp4` | Bruitages seuls, pour poser un son tendance d'Instagram |
| `couverture.png` | Première image, à choisir comme couverture |
| `pipeline/` | Scripts pour refaire ou corriger le montage |

## Ce qui change par rapport à la v2 (29 s)

- **Une seule source, sans restauration.** Tout vient de l'enregistrement d'écran du 14 décembre (téléphone, 788×1216, 60 i/s). Un pixel du jeu y occupe 4,5 pixels nets. Chaque image est agrandie au plus proche voisin, puis réduite par moyenne de zone : les bords restent francs, sans halo ni lissage.
- **Moins zoomé.** Environ 7,2 pixels de sortie par pixel de jeu, soit la hauteur complète de la capture. La v2 montait de 9 à 12 pendant l'accroche et Fury. Un seul plan se resserre à 8,4 pour laisser la bulle hors champ.
- **La bulle du téléphone n'apparaît jamais.** `track.py` repère la bulle claire, la bulle sombre qui glisse depuis le bord gauche et l'écran voilé de bleu. `render.py` vérifie à chaque image qu'aucune trace n'entre dans le cadre, à 0,3 s près.
- **Cadrage tenu sous le texte.** La caméra garde la tête du personnage sous les phrases affichées et les pieds au-dessus de la zone des boutons d'Instagram. Elle ne se rapproche que si c'est indispensable.
- **Coupé.** La séquence Fury (absente de l'enregistrement) et son annonce « but my favorite part is… », ainsi que le vote des couleurs : la tenue Nacre est choisie et les vignettes n'étaient pas des enregistrements. La fin devient un appel à commenter.
- **Durée.** 18,0 s au lieu de 29 s. Le drop tombe à 12,0 s sur le compteur d'images.
- **Compteur mis à jour.** 595 images d'animation dans la V44 : 331 dans l'atlas, 112 pour le saut vers le mur et 152 pour le dash au sol et en vol.

## Squelette (120 BPM, 1 temps = 0,5 s)

| Temps | Image (source) | Texte |
| --- | --- | --- |
| 0–3 s | Deux sauts de chat, ralenti ×0,5 sur la main posée (52,45–55,1 s) | **WEEK 1** of making my own video game · aparté dès 0,75 s : (ok, I started a month ago) |
| 3–5,5 s | Bond et réception (17,65 s), puis saut depuis un bloc et course (49,35 s) | from now on, a new devlog **every week.** |
| 5,5–12 s | 01 glissade · 02 prise murale · 03 rebond mural · 04 rétablissement · 05 combo à l'épée (ralenti ×0,5) | étiquettes numérotées, 1 à 1,5 s chacune |
| 12–15 s | Drop : course et bond au ralenti ×0,5 (22,95 s) | **595** frames of animation · (the world is still grey boxes. for now.) |
| 15–18 s | Lévitation au repos, ralenti ×0,75, lent rapprochement | what should she learn **next?** · comment **below** · logo |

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
