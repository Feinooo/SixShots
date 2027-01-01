# Compte rendu : sons du Sheriff BIG CATCH

1. Livré : 14 sons `SB_*` (.wav mono 44,1 kHz 16 bits + .png), `sheriff_bigcatch_sons.py` (refait tout à l'identique, environ 20 s), `SONS.md`, `contacts.json`.
2. **Personne ne les a écoutés** : réglés sur mesures et spectrogrammes, en six tours de corrections.
3. Moments : 71 attaques sur 71 à ±10 ms, pire écart 4 ms (un instant au hasard tomberait juste 15 fois sur 100).
4. La famille : dent du moulinet, arrêt du bois et de l'anneau, paume et gouttes sont les fonctions du couteau, importées telles quelles.
5. La signature : le pop monte de 190 à 420 Hz en 45 ms (mesuré dans le fichier), creux, puis la mâchoire à 0,090. Il revient dans la sortie, l'inspection, les kills ; à vide il part à l'envers.
6. Tir : 8 dB sous une détonation (RMS 150 ms -18,9, comme le Pirate et le Mosquito).
7. Kills 1 à 5 (sonie des 400 premières ms) : -13,6 / -12,5 / -11,3 / -10,4 / -9,5, au niveau du Mosquito (à 0,5 dB près), 0,8 à 1,3 dB sous le Pirate pour les 1 à 4.
8. Pas des joueurs : bande 100-500 Hz masquée 0,13 s au plus hors finisher (limite 0,6 s), 0,2 s dans le finisher.
9. Point faible : la vraie détonation n'est pas dans le dépôt. Sous une détonation simulée le pop passe comme la couche du Pirate ; en jeu, c'est à l'oreille de trancher.
10. Point faible : sur un téléphone le pop perd environ 6 dB (il vit entre 180 et 420 Hz) ; ses harmoniques le portent, mais il y sera plus petit.
11. Point faible : sortie, inspection et attentes ont la même pointe que le Pirate mais plus de silence entre les chocs : sonie moyenne 1 à 5 dB plus basse.
12. Point faible : les kills sont serrés au limiteur (7 à 9 dB sur les pointes) pour tenir ce niveau en 0,5 s ; s'ils sonnent durs, baisser `CIBLES`.
13. À écouter en premier : `SB_Tir_Couche` sous la vraie détonation (dix tirs de suite), `SB_Kill_1`, puis `SB_Finisher` (le CLAC, les deux coups du dedans, le rot).
