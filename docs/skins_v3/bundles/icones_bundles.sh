#!/bin/bash
# Icônes 512 x 512 des produits « bundle » : le Sheriff et son couteau sur un fond à la couleur de la rareté.
# usage : bash icones_bundles.sh <ffmpeg>
FF="$1"; cd "$(dirname "$0")/../../.." || exit 1
S=docs/skins_v3/bundles/icones
fait() { # nom, r g b, sheriff, couteau, écart (px) entre les deux si elles se cachent
	local e=${7:-0}
	"$FF" -v error -y -f lavfi -i "color=c=black:s=512x512,format=rgb24,geq=r='clip($2*(1.05-hypot(X-256\,Y-230)/430)\,14\,255)':g='clip($3*(1.05-hypot(X-256\,Y-230)/430)\,15\,255)':b='clip($4*(1.05-hypot(X-256\,Y-230)/430)\,26\,255)'" -i "$5" -i "$6" \
		-filter_complex "[1]scale=368:368,split[a][a2];[a2]lutrgb=r=0:g=0:b=0,colorchannelmixer=aa=0.5,gblur=8[oa];[2]scale=304:304,split[b][b2];[b2]lutrgb=r=0:g=0:b=0,colorchannelmixer=aa=0.5,gblur=8[ob];[0][oa]overlay=$((32-e/2)):$((14-e))[x];[x][a]overlay=$((26-e/2)):$((6-e))[y];[y][ob]overlay=$((183+e/2)):$((196+e))[z];[z][b]overlay=$((177+e/2)):$((188+e))" -frames:v 1 -update 1 "$S/$1.png"
}
fait Switchback 150 112 30 blender/skins_v2/switchback/sheriff/Switchback_Icone.png blender/skins_v2/switchback/couteau/Switchback_Icone.png
fait Blackthorn 104 58 168 blender/skins_v3/blackthorn/sheriff/Blackthorn_Icone.png blender/skins_v3/blackthorn/couteau/Blackthorn_Icone.png
[ -f blender/skins_v3/andromeda/sheriff/Andromeda_Icone.png ] && fait Andromeda 168 44 74 blender/skins_v3/andromeda/sheriff/Andromeda_Icone.png blender/skins_v3/andromeda/couteau/Andromeda_Icone.png 26
ls -la "$S"
