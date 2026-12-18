# JOURNAL - analyse image par image du clip en ligne (décalage au kill)

Session : sous-agent « analyse du clip », 2026-12-18. Aucun fichier du jeu touché (ni src/, ni Studio, ni git). Le clip n'est PAS dans le dépôt.

## Entrées
- Clip : `C:\Medal\Clips\Roblox\MedalTVRoblox20261218191156377.mp4` (30,26 s, 1280x720, HEVC, 1734 images, cadence variable 57,3 i/s en moyenne).
- Dossier de travail (hors dépôt) : `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\` (captures dans `...\clip1\captures\`).

## Étapes faites
1. Lu le contrat commun. Créé ce dossier.
2. `ffmpeg showinfo` : temps (pts) des 1734 images -> `pts.txt`. Cadence réelle : 1664 images à 16,7 ms, 59 à 33,3 ms, 8 à 50 ms, 2 à 66,7 ms (= images sautées).
3. Audio : pistes 0 (All Audio) et 1 (RobloxPlayerBeta) identiques ; extraites en mono 48 kHz recalées sur l'horloge du conteneur (`aresample=async=1:first_pts=0`, la piste démarre à 15 ms). Silence numérique complet avant 14,14 s, aucun trou (zéros > 3 ms) autour des kills.
4. Vidéo décodée en 640x360 (rawvideo, une image par entrée de `pts.txt`) ; recadrages pleine résolution à la demande (`sheet.py`/`board.py` dans le scratchpad, planches étiquetées avec le pts réel de chaque image).
5. Repéré les 11 tirs (compteur de munitions + flash) et les 6 kills (apparition simultanée de la ligne « Éliminé », du classement, du fil des kills, du +XP, de la bulle du finisher). Contrôle visuel image par image de chaque kill (planches 640 px, tous les cadres).
6. Mesuré les sons : attaque du tir et attaque du son de kill (enveloppe 1 ms + STFT 2 ms par bandes, spectrogrammes zoomés pour K1 et K2). Calibré le décalage audio/image sur les 11 tirs.
7. Mesuré la durée de chaque image autour des kills (pts) : chaque 1re image de kill est une image longue (33-50 ms).
8. Lu (lecture seule) `ArenaJeu.client.lua` (tir local `afficherToucheLocal`, `S.reactionTouche`, `jouerSonKill`) et `ArenaServer.server.lua` (`infliger`, `R.Touche/R.Kill/R.KillFeed/R.Finisher`) pour interpréter ce que montre le clip.
9. Captures clés (6) dans `clip1\captures\` ; `COMPTE_RENDU.md` et `mesures_kills.csv` écrits.

## Reste / non fait
- Aucun tir qui touche SANS tuer dans ce clip (les 6 touchés = 6 kills) : le retard d'un touché non létal n'est pas mesurable ici.
- Ping non affiché dans le clip ; estimé à partir des retards (voir compte rendu).
- Pas de correctif proposé en code (mission = mesure). Pistes dans la conclusion.
