# Compte rendu : sons du Sheriff LAST TRAIN

1. Livré : 15 `.wav` (mono, 44,1 kHz, 16 bits, durées du contrat), 15 `.png`, `lasttrain_sheriff_sons.py` (tout se refait en 35 s environ, à l'identique), `SONS.md`, `contacts.json`.
2. **Personne ne les a écoutés** : tout est réglé sur mesures et spectrogrammes, en sept passes de corrections.
3. Moments : 79 attaques sur 79 à ±10 ms, trouvées à l'aveugle, pire écart 2 ms. Confettis et bouffée de la sortie : posés, couverts par le choc d'avant, pas mesurables à part.
4. Niveaux : tir, sortie, recharge, inspection, finishers à 0,5 dB au plus du Reckoning. Attentes plus douces : soupape 2,0 dB sous lui (1,4 sous le Pirate), gare 1,5 dB sous lui.
5. Kills (400 ms les plus fortes) : -14,2 / -12,1 / -10,9 / -9,9 / -8,5. Reckoning : -13,7 / -12,1 / -10,9 / -9,9 / -7,8.
6. Même atelier que le couteau : bouffée, fonte, cliquet, rail, cloche, sifflet et passage du train sont ses fonctions, importées telles quelles.
7. Vapeur : la plus longue bouffée dure 0,16 s. Bande des pas (100-500 Hz) couverte 0,15 s au plus hors finishers (1,04 s dans NIGHT EXPRESS).
8. Petites enceintes : sans rien sous 220 Hz, le tampon et le coup de fonte du 5e kill perdent environ 2 dB, le choc de la sortie 2 dB ; ils restent les plus forts.
9. Ajouts de ma part : un dernier sifflet minuscule à 2,46 s dans NIGHT EXPRESS ; l'étoile reprend la note haute du sifflet, une octave plus haut ; si mineur, sol, la, puis ré majeur à bord.
10. Point faible : bielles des kills 3 et 4 (la 1 760 Hz, ré 2 350 Hz) assez pures en fin de note ; si c'est trop « ding », baisser `bielle accordée` dans `kill`.
11. Point faible : le coup de fonte du 5e kill arrive à 0,31 s : ses 400 premières ms sont 0,6 dB sous celles du kill 4. Le sifflet y prend l'essentiel de l'énergie.
12. Point faible : Finisher et Finisher_Special ont une couleur proche du Reckoning (3 dB d'écart moyen) ; leur déroulé, lui, est très différent.
13. Pas vérifié : la couche du tir sous la vraie détonation, et l'effet de la compression de Roblox.
14. À écouter d'abord : SL_Finisher (tampon 0,62, CLAC 1,25), SL_Recharge (pelletées), SL_Kill_5, SL_Tir_Couche avec la détonation, puis SL_Finisher_Special.
