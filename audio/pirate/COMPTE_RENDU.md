# Compte rendu : sons du Sheriff « CURSED TREASURE »

1. Livré : 14 sons `.wav` (mono 44,1 kHz 16 bits), une image par son, `pirate_sons.py` qui refait tout à l'identique, `SONS.md` (instants mesurés).
2. **Personne ne les a écoutés** : tout est réglé par mesures et sur les spectrogrammes, en sept tours de corrections.
3. Moments : 57 attaques du contrat sur 57 à ±10 ms, pire écart 4 ms (un instant au hasard tomberait juste dans 45 % des cas).
4. Niveaux : gestes et tir à 0,3 dB au plus du Mosquito, du Reckoning et du Dawnlotus (attentes : 1,0 dB au plus). Crêtes ≤ -1 dBFS.
5. Kills 1 à 5 (sonie des 400 premières ms) : -13,7 / -12,2 / -10,8 / -10,3 / -8,8, soit 0,1 à 0,4 dB sous le Reckoning. Finisher : -17,8, 0,3 dB dessous.
6. La montée tient en RMS, sonie et surface sonore ; seule exception, la crête du kill 4 (-1,9) reste 0,1 dB sous celle du kill 3.
7. Finisher : silence de 2,12 à 2,19 s à -70 dBFS, puis le couvercle, 2,3 à 3,5 dB (sonie) au-dessus de l'éclatement de 1,60 s.
8. Pas des joueurs : bande 100-500 Hz masquée 0,50 s au plus (kill 5 ; limite 0,6 s). Presque rien au-dessus de 9 kHz.
9. Point faible : l'écart de couleur avec le Dawnlotus (2,5 dB) et le Reckoning (3,2 dB) est mince sur le Finisher ; le déroulé, lui, est différent.
10. Point faible : l'Attente_Navire est grave (centre 378 Hz, 27 % sous 200 Hz) : les grincements risquent de se perdre sur téléphone.
11. Point faible : kills 1 et 2 à 3,8 et 2,4 dB sous le Water Gun, plus fort que tous les autres skins (calés, eux, sur la même échelle).
12. À écouter en premier : Kill_1 (rond et mat, pas « caisse »), Kill_5 (pièces distinctes ?), grincements, Tir_Couche sous la vraie détonation.

## Kills 1 à 5, V2 (2026-12-23)

Le user : « les sons de kill, j'aime pas trop ». Seuls les 5 kills sont refaits (les 9 autres sons n'ont pas changé).

- V1 : grave et mate (centre 713 à 989 Hz, presque rien au-dessus de 2 kHz), bois, volets et souffle par-dessus.
- V2 : un petit canon sec, le même à chaque kill, puis des pièces d'or claires qui montent d'un cran par kill.
- Mesures (sonie des 400 premières ms) : -11,8 / -11,0 / -10,2 / -9,4 / -9,3 ; centre 1 087 / 1 200 / 1 394 / 1 522 / 1 229 Hz ; crête
  -1,0 dBFS ; bande des pas masquée 0,30 s au plus (V1 : 0,50 s).
- Ids : `ReplicatedStorage.AnimsPirate`, `M.SONS.kills` (ceux de la V1 y sont gardés en commentaire). **Pas écoutés par Claude.**
