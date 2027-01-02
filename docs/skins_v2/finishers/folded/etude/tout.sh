#!/bin/bash
# Refait les planches et le film d'un finisher :  bash tout.sh <folded | fanned_out> <dossier de travail, C:/...> [images | films | blender]
# images : les quatre planches, avec l'aperçu rapide (planches.py) ; films : film.mp4 ; blender : les planches 1 à 3 refaites avec le vrai rendu (long quand le PC est chargé)
# (les FBX, fiche.json et SB_Eclat.png doivent exister : voir ../JOURNAL.md)
Q=$1; T=$2; QUOI=${3:-tout}
PY="C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
FF=${FFMPEG:-$(ls /c/Users/*/AppData/Local/Medal/recorder-*/ffmpeg7.exe 2>/dev/null | head -1)}
R=C:/Users/User/Documents/SixShots
E=$R/docs/skins_v2/finishers/folded/etude
S=$R/docs/skins_v2/finishers/$Q/etude
mkdir -p "$T/r" "$S"
"$PY" -I -B $E/../mailles.py "$T" && "$PY" -I -B $E/banc.py $Q "$T" court || exit 1
if [ $Q = folded ]; then
  FIN=1.72; A=0.12,0.28,0.42,0.65,1.08,1.3; L=0.12,0.28,0.42,0.65,1.05,1.25
  V1=0.2,0.42,0.65,1.05; V2=0.05,0.12,0.2,0.28,0.35,0.42,0.6,0.7,0.97,1.08,1.25,1.4; V3=0.2,0.35,0.65,1.05
else
  FIN=1.77; A=0.2,0.42,0.55,0.6,0.67,1.0; L=$A
  V1=0.3,0.55,0.67,1.0; V2=0.07,0.2,0.32,0.43,0.55,0.58,0.6,0.63,0.82,0.95,1.1,1.45; V3=0.32,0.55,0.65,1.0
fi
if [ $QUOI = tout ] || [ $QUOI = images ]; then
  C=""; for s in mur_droite:zoom mur_fond:cote couloir:zoom plafond:zoom en_l_air:tueur glissade:zoom deux_studs:tueur adversaire:zoom; do C="$C ${Q}_$s:$A"; done
  "$PY" -I -B $E/planches.py "$T" $S/4_cas_difficiles.jpg 6 440 $C
  "$PY" -I -B $E/planches.py "$T" $S/1_ecran_du_tueur.jpg 4 600 ${Q}_plein_air:tueur:$V1 ${Q}_plein_air:zoom:$V2 ${Q}_plein_air:zoom:$V3:nuit
  "$PY" -I -B $E/planches.py "$T" $S/2_a_40_studs.jpg 3 640 ${Q}_vu_de_loin:loin:$L
  "$PY" -I -B $E/planches.py "$T" $S/3_de_cote.jpg 3 640 ${Q}_vu_de_cote:cote:$L
fi
if [ $QUOI = blender ]; then
  bash $R/blender/bundles/lancer_blender.sh $E/etude.py -- "$T/r" 960 "$T/${Q}_plein_air.json:tueur:$V1" "$T/${Q}_plein_air.json:zoom:$V2" "$T/${Q}_plein_air.json:zoom:$V3:nuit" "$T/${Q}_vu_de_loin.json:loin:$L" "$T/${Q}_vu_de_cote.json:cote:$L"
  "$PY" -I -B $E/montage.py "$T/r" $Q
fi
if [ $QUOI = tout ] || [ $QUOI = films ]; then # l'écran du tueur, puis cadré, puis cadré quatre fois plus lent
  for v in tueur zoom; do "$PY" -I -B $E/planches.py "$T" "$T/$Q.$v.raw" film 854 ${Q}_plein_air:$v:0,$FIN,60:clair; done
  I="-f rawvideo -pix_fmt rgb24 -s 854x480 -r 60"
  "$FF" -v error -y $I -i "$T/$Q.tueur.raw" $I -i "$T/$Q.zoom.raw" -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=0.3[a];[1:v]split[b][c];[b]tpad=stop_mode=clone:stop_duration=0.3[b1];[c]setpts=4*PTS,fps=60[c1];[a][b1][c1]concat=n=3:v=1:a=0,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 23 -preset slow -movflags +faststart $S/film.mp4
  rm -f "$T/$Q.tueur.raw" "$T/$Q.zoom.raw"
fi
ls -la $S
