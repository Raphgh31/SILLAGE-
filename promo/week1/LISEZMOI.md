# Sillage · Reel Instagram « Week 1 »

| Fichier | Usage |
| --- | --- |
| `sillage-week1.mp4` | Version à publier : 1080×1920, 60 i/s, 30,0 s, musique originale et bruitages, −14 LUFS |
| `sillage-week1-sans-musique.mp4` | Même montage avec les bruitages seuls, pour poser un son tendance d'Instagram par-dessus |
| `sillage-week1-bande-son.wav` | Musique seule, sans bruitages |
| `couverture.png` | Première image (« WEEK 1 »), à choisir comme couverture |
| `pipeline/` | Scripts pour refaire ou corriger le montage, et préparer la Week 2 |

Toutes les images viennent de la capture de gameplay du 13 décembre 2026, sauf la séquence de vote, filmée dans le jeu avec `?palette=1` à `?palette=6`. La musique est composée et synthétisée pour cette vidéo, sans échantillon externe : aucun risque de droits d'auteur.

## Ce que dit la recherche, et ce qui en découle

- **La première seconde décide.** Le spectateur swipe s'il n'accroche pas tout de suite. La vidéo s'ouvre donc en pleine action, sur l'image la plus forte du jeu : Fury lancée contre le mur, en plan serré. Le titre est lisible dès la première image, et un impact sonore tombe sur la première frame.
- **Signaux de classement cités par Instagram : durée de visionnage, partages en message privé, likes par vue.** D'où un rythme en promesse puis récompense : l'accroche montre la course verticale, la vidéo y revient au drop après une montée de tension. Le format fait 30 s, avec une coupe tous les 1 à 2 temps dans la partie mécaniques.
- **Beaucoup de vues se font sans le son.** Tout se comprend à l'écrit : phrases courtes, gros corps, ombre nette pour rester lisible sur le gris.
- **La boucle compte.** La fin enchaîne sur le début : petite aspiration sonore, puis impact à la première image.
- **Pour les devlogs, l'authenticité marche mieux que le vernis.** Le décor en blocs gris est assumé à l'écran (« the world is still grey boxes. for now. ») et le chiffre réel est montré : 331 images d'animation.
- **Les commentaires aident la diffusion.** La fin pose une vraie question, déjà en attente dans le projet : le choix de la tenue parmi les six du nuancier. Le résultat est promis pour la Week 2, ce qui donne une raison de s'abonner et l'accroche de l'épisode suivant.
- **Zones sûres.** Aucun texte au-dessus de y = 230 ni sous y = 1580. Les vignettes s'arrêtent à x = 920 pour laisser la colonne des boutons à droite.

## Squelette (120 BPM, 1 temps = 0,5 s)

| Temps | Image | Texte | Son |
| --- | --- | --- | --- |
| 0–2,5 s | Fury : sprint, paume au mur, ralenti ×0,5 sur la course verticale | **WEEK 1** of making my own video game | Impact + crash, groove déjà lancé |
| 2,5–4 s | Fury : rebord puis bonds | (ok, I started a month ago) | |
| 4–6 s | Sauts de plateforme | from now on, a new devlog every week. | Couplet filtré |
| 6–7 s | Départ de course | what she can do so far: | |
| 7–14 s | 01 Cat vault · 02 Slide · 03 Wall jump · 04 Ledge climb · 05 Wall grab · 06 Sword combo (ralenti) | Étiquettes pixel numérotées | Groove plein, bruitages du jeu |
| 14–16 s | Attente, zoom lent de ×1,35 à ×2,3 | but my favorite part is... | Montée : roulement, riser, silence de 1/8 de temps |
| 16 s | Transformation (image source 33,200 s), flash blanc | **FURY** | **Drop** sur l'image exacte |
| 16–19 s | Sprint et course verticale | 10 seconds where she runs up walls | Mélodie principale |
| 19–22 s | Bonds puis accroche au mur (ralenti) | then 30 seconds to recharge. | |
| 22–24 s | Course dans le décor gris | **331** frames of animation · (the world is still grey boxes. for now.) | Respiration |
| 24–30 s | Six tenues animées, numérotées | help me pick her colors · comment 1 to 6 · results in week 2 · logo SILLAGE | Une note par vignette, en gamme |

## Fabrication

- **Cadrage.** Le personnage est suivi automatiquement (pixels saturés), avec une caméra lissée et calée sur l'horodatage réel de chaque image. La capture est à cadence variable, environ 42 i/s, et ce calage évite que le décor tremble. Pour garder les pixels nets, l'agrandissement passe par ×4 au plus proche voisin puis une réduction par moyenne.
- **Ralentis.** Uniquement à ×0,5, pour garder une cadence régulière sans images inventées.
- **Bruitages.** Mêmes recettes que la fonction `fx()` du jeu : appui, glissade, fendant, en bruit filtré. Ils sont ralentis quand l'image l'est, et posés uniquement sur les actions qui comptent. Pas de bruits de pas, pour ne pas encombrer.
- **Mixage.** Mesuré plutôt qu'écouté : loudness par piste, équilibre spectral, détection de clics, compression de bus 3,7 dB au maximum, limiteur, **−14,0 LUFS et −1,2 dBTP**. Le niveau des bruitages a été vérifié évènement par évènement.
- **Typographie.** Archivo Black et Archivo (titres et phrases), Silkscreen (étiquettes, en écho au logo pixel). Les couleurs d'accent sont prises dans le sprite : or miel des cheveux, corail de la cape, prune du contour.

## Légende proposée

**EN (recommandée, pour suivre l'anglais de la vidéo)**

> Week 1 of making my own video game (ok… I'm actually 30 days in).
> Sillage is a 2D pixel art platformer: parkour, sword combos and Fury, 10 seconds where she runs up walls.
> From now on, a new devlog every week.
> Help me pick her colors: comment 1 to 6. Results in week 2.
>
> #indiedev #pixelart #gamedev #devlog #indiegame

**FR**

> Semaine 1 de la création de mon jeu vidéo (bon… ça fait déjà un mois).
> Sillage, c'est un jeu de plateforme 2D en pixel art : parkour, combos à l'épée et Fury, 10 secondes où elle court sur les murs.
> À partir de maintenant, un devlog chaque semaine.
> Aide-moi à choisir ses couleurs : commente de 1 à 6. Résultat en semaine 2.

## Conseils de publication

1. Publier le fichier natif, sans filigrane d'une autre application. Choisir la première image comme couverture : le recadrage 3:4 de la grille du profil garde « WEEK 1 ».
2. Épingler soi-même un premier commentaire (« 1, 2, 3, 4, 5 or 6? ») et répondre aux commentaires dans la première heure.
3. Pour viser des personnes qui ne te suivent pas encore, l'option « Trial reel » (essai) d'Instagram montre d'abord la vidéo à des non-abonnés.
4. Pour utiliser un son tendance, publier `sillage-week1-sans-musique.mp4` et ajouter le son dans Instagram, volume du son original vers 60 %. Les accents de montage sont calés sur la musique d'origine : un autre morceau perdra une partie de la synchronisation.
5. Week 2 : annoncer le vote gagnant en accroche, avec la tenue choisie dès la première image.

## Refaire le montage

```bash
cd promo/week1/pipeline
mkdir -p travail && cp <capture>.mp4 travail/gameplay.mp4
python3 track.py travail/gameplay.mp4 track.json                 # suivi du personnage
ffprobe -v error -select_streams v -show_entries frame=pts_time -of csv=p=0 travail/gameplay.mp4 > pts.txt
python3 -m http.server 3000 --directory ../../../output &        # puis :
node shot4.js                                                    # attente du personnage dans les 7 palettes
python3 render.py travail/video.mp4                              # image (≈ 4 min 30)
python3 music.py travail && python3 master.py travail travail/mix.wav
ffmpeg -i travail/video.mp4 -i travail/mix.wav -c:v copy -c:a aac -b:a 256k sillage-week1.mp4
```

Le découpage (plans, vitesses, zooms, textes, bruitages) se règle entièrement dans `edl.py`. Le reste suit. Dépendances : `numpy scipy pillow pyloudnorm`, ffmpeg, Playwright.

Sources consultées : [Hootsuite, algorithme Instagram 2026](https://blog.hootsuite.com/instagram-algorithm/) · [Creatorflow, signaux cités par Adam Mosseri](https://creatorflow.so/blog/instagram-algorithm/) · [How To Market A Game, conseils TikTok pour jeux indés](https://howtomarketagame.com/seven-great-tips-for-marketing-your-indie-game-on-tiktok/) · [Presskit.gg, TikTok pour développeurs indés](https://presskit.gg/field-guides/tiktok-indie-game-marketing) · [Script2Shorts, stratégie de devlog](https://script2shorts.app/blog/game-devlog-content-strategy) · [Hopper HQ, zones sûres des Reels](https://www.hopperhq.com/blog/instagram-reel-size/)
