#!/bin/sh
# Fabrique le Reel « Évolution » de A à Z.  usage : sh fabriquer.sh /chemin/du/depot dossier_de_travail
# (le dépôt doit contenir versions/ et output/index.html ; Chromium : variable CHROMIUM)
set -e
REPO=$1; W=$2; P=$(dirname "$0")
mkdir -p "$W/captures" "$W/son"
python3 "$P/capture.py" "$REPO" "$W/captures"
python3 "$P/render.py" "$W/captures" "$W/image.mp4"
python3 "$P/render.py" "$W/captures" x --events "$W/son/evenements.json"
python3 "$P/music.py" "$W/son/evenements.json" "$W/son"
python3 "$P/master.py" "$W/son" "$W/son/mix.wav" --ceiling -1.7
python3 "$P/master.py" "$W/son" "$W/son/bruitages.wav" --no-music --ceiling -1.8
python3 "$P/master.py" "$W/son" "$W/sillage-evolution-bande-son.wav" --music-only
for k in "mix:sillage-evolution" "bruitages:sillage-evolution-sans-musique"; do
  ffmpeg -v error -y -i "$W/image.mp4" -i "$W/son/${k%%:*}.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 \
    -shortest -movflags +faststart "$W/${k##*:}.mp4"
done
python3 "$P/verifier.py" "$W/sillage-evolution.mp4" "$W/planche.png"
python3 "$P/verifier.py" "$W/sillage-evolution-sans-musique.mp4" "$W/planche-sans-musique.png" | tail -1
