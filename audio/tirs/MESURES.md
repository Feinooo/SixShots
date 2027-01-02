# Mesures des tirs

Écrit par `mesures.py` (définitions en tête de ce fichier). 44 sons, contrat : docs/skins_v2/CONTRAT_TIRS.md.

- Contrat : **les 44 tirs passent**.
- Sonie (300 ms, pondération K) : de -14.6 à -14.0 LUFS ; le Water Gun est à -12.3 (son jet tient plus longtemps) : pour l'égaler dans le jeu, monter ces tirs d'environ 1.7 dB.
- Plus proche voisin : 5.2 au minimum, 5.6 en médiane. Repère, le même tir refait avec un autre hasard : 2.6 en médiane (Service 1.8, Ironclad 2.6, Solaris 2.0, Kitsune 2.7, Requiem 1.9, Wyrmfire 2.4, Tempest 2.6, Inferno 4.4, Frontier 5.7).
  Les tirs de feu et de poudre (Inferno, Frontier) bougent plus d'un tirage à l'autre, parce que leurs bouffées tombent au hasard : leur distance est moins sûre.
- Les dix paires les plus proches : Kitsune / Seraph 5.2, Nebula / Wyrmfire 5.3, Frostwyrm / Hollyquill 5.3, Frontier / Plasma 5.4, Gaia / Kitsune 5.4, Dawnlotus / Reckoning 5.4, LastTrain / Plasma 5.4, Mosquito / Nova 5.4, Service / Zenith 5.5, Aegis / Ironclad 5.5.
- Seuils ajoutés aux exigences du contrat : énergie au-dessus de 10 kHz après 30 ms sous -30 dB (Water Gun : -23 dB), grave 60-180 Hz au-dessus de -11 dB, note seule sous 0,55, coup au moins 2,5 dB au-dessus de la suite.

| Tir | Durée s | Sonie | Téléphone | Crête dBFS | à ms | Montée µs | Punch dB | Coup dB | 60-180 Hz dB | -20 dB à s | 2,5-5 kHz s | > 10 kHz dB | Note seule | Bandes % | Voisins |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Service | 0.52 | -14.0 | -15.1 | -1.00 | 0.1 | 45 | 13.0 | 4.7 | -5.0 | 0.18 | 0.085 | -33 | 0.10 | 35 7 27 28 3 | Zenith 5.5, Glacier 6.7 |
| Frontier | 0.92 | -14.0 | -15.6 | -1.00 | 0.2 | 45 | 13.0 | 4.1 | -5.8 | 0.43 | 0.026 | -44 | 0.21 | 38 15 38 8 1 | Plasma 5.4, Inferno 5.6 |
| Marshal | 0.47 | -14.6 | -15.8 | -1.00 | 2.0 | 45 | 13.6 | 7.2 | -8.2 | 0.13 | 0.024 | -47 | 0.39 | 19 41 26 13 1 | Ironclad 6.2, Eclipse 8.0 |
| Ironclad | 0.78 | -14.0 | -15.0 | -1.00 | 2.6 | 454 | 13.0 | 3.7 | -6.9 | 0.21 | 0.029 | -45 | 0.35 | 25 16 45 13 1 | Aegis 5.5, Marshal 6.2 |
| Tactical | 0.46 | -14.0 | -14.8 | -1.00 | 0.2 | 91 | 13.0 | 3.8 | -6.9 | 0.15 | 0.016 | -33 | 0.43 | 23 8 56 12 1 | Glacier 8.7, Service 8.9 |
| Sovereign | 0.82 | -14.0 | -14.9 | -1.00 | 0.1 | 45 | 13.0 | 3.7 | -7.4 | 0.32 | 0.016 | -50 | 0.42 | 20 13 61 5 0 | Requiem 5.6, Obsidian 6.4 |
| Glacier | 0.66 | -14.0 | -15.5 | -1.00 | 2.1 | 45 | 13.0 | 3.7 | -6.6 | 0.22 | 0.030 | -38 | 0.34 | 24 29 13 30 3 | Tempest 6.2, Service 6.7 |
| Venom | 0.70 | -14.0 | -14.8 | -1.00 | 0.1 | 45 | 13.0 | 3.5 | -6.6 | 0.36 | 0.017 | -38 | 0.21 | 23 15 50 12 0 | Tempest 7.2, Dawnlotus 7.3 |
| Solaris | 0.78 | -14.0 | -15.1 | -1.00 | 0.2 | 45 | 13.0 | 3.6 | -4.9 | 0.28 | 0.083 | -41 | 0.13 | 37 10 26 26 1 | Frostwyrm 5.8, Hollyquill 6.4 |
| Crimsonite | 0.66 | -14.0 | -14.6 | -1.00 | 0.1 | 23 | 13.0 | 3.7 | -7.8 | 0.25 | 0.027 | -38 | 0.28 | 18 12 50 19 2 | Zenith 5.7, Hollyquill 6.3 |
| Sakura | 0.68 | -14.0 | -14.8 | -1.00 | 0.1 | 45 | 13.0 | 5.0 | -8.8 | 0.29 | 0.047 | -57 | 0.35 | 17 28 43 12 1 | Plasma 6.2, Hollyquill 6.5 |
| Cobalt | 0.74 | -14.0 | -14.7 | -1.00 | 0.1 | 45 | 13.0 | 4.5 | -8.5 | 0.42 | 0.016 | -48 | 0.46 | 14 34 46 6 1 | Requiem 6.3, Sovereign 6.5 |
| Viper | 0.64 | -14.6 | -15.6 | -1.00 | 0.1 | 45 | 13.6 | 5.8 | -3.7 | 0.38 | 0.026 | -45 | 0.27 | 37 4 22 33 4 | Kitsune 7.5, Seraph 7.7 |
| Nebula | 0.86 | -14.0 | -15.3 | -1.00 | 0.3 | 113 | 13.0 | 2.8 | -6.5 | 0.42 | 0.023 | -46 | 0.23 | 44 11 35 10 0 | Wyrmfire 5.3, Dawnlotus 5.5 |
| Aegis | 0.66 | -14.6 | -16.3 | -1.00 | 0.1 | 23 | 13.6 | 4.6 | -5.0 | 0.24 | 0.067 | -45 | 0.29 | 37 22 24 16 1 | Ironclad 5.5, Sovereign 6.8 |
| Valkyrie | 0.76 | -14.0 | -14.6 | -1.00 | 0.6 | 23 | 13.0 | 3.9 | -6.3 | 0.36 | 0.020 | -52 | 0.25 | 22 5 55 15 2 | Ronin 5.9, Mosquito 6.5 |
| Tempest | 1.00 | -14.0 | -15.2 | -1.00 | 0.1 | 23 | 13.0 | 3.2 | -7.1 | 0.43 | 0.066 | -30 | 0.19 | 38 14 21 22 4 | Glacier 6.2, Zenith 6.5 |
| Phantom | 0.72 | -14.0 | -16.5 | -1.00 | 2.4 | 68 | 13.0 | 3.8 | -5.5 | 0.35 | 0.021 | -46 | 0.37 | 37 31 19 12 2 | Obsidian 6.9, Frontier 7.0 |
| Inferno | 0.84 | -14.0 | -16.2 | -1.00 | 0.1 | 45 | 13.0 | 3.5 | -4.4 | 0.41 | 0.023 | -42 | 0.26 | 50 19 23 7 1 | LastTrain 5.5, Frontier 5.6 |
| Chronos | 0.80 | -14.6 | -16.2 | -1.00 | 0.8 | 771 | 13.6 | 4.2 | -5.2 | 0.33 | 0.034 | -40 | 0.41 | 42 11 21 22 3 | Hollyquill 7.7, Plasma 8.0 |
| Ronin | 0.74 | -14.0 | -14.7 | -1.00 | 1.6 | 45 | 13.0 | 3.7 | -6.4 | 0.33 | 0.045 | -41 | 0.31 | 25 11 39 23 2 | Valkyrie 5.9, Dawnlotus 6.0 |
| Pulse | 0.52 | -14.6 | -15.9 | -1.00 | 0.1 | 45 | 13.6 | 5.2 | -5.0 | 0.19 | 0.027 | -33 | 0.26 | 38 7 34 19 2 | Service 7.7, Zenith 8.4 |
| Eclipse | 0.96 | -14.0 | -18.1 | -1.00 | 0.8 | 23 | 13.0 | 4.7 | -4.9 | 0.39 | 0.019 | -57 | 0.38 | 43 38 12 5 2 | Requiem 6.0, Ironclad 7.2 |
| Zenith | 0.70 | -14.0 | -14.7 | -1.00 | 0.1 | 45 | 13.0 | 4.7 | -6.7 | 0.22 | 0.054 | -39 | 0.19 | 24 9 43 21 2 | Service 5.5, Crimsonite 5.7 |
| Vortex | 0.86 | -14.6 | -15.7 | -1.00 | 0.1 | 45 | 13.6 | 4.1 | -6.7 | 0.36 | 0.028 | -49 | 0.29 | 26 23 38 11 2 | Requiem 5.6, Inferno 5.6 |
| Astral | 0.96 | -14.0 | -14.4 | -1.00 | 1.4 | 45 | 13.0 | 4.3 | -8.9 | 0.39 | 0.028 | -52 | 0.36 | 14 20 45 20 1 | Requiem 6.0, Obsidian 6.1 |
| Obsidian | 0.86 | -14.0 | -15.0 | -1.00 | 0.1 | 23 | 13.0 | 3.7 | -7.3 | 0.33 | 0.028 | -49 | 0.39 | 28 12 49 10 1 | Mosquito 5.8, Plasma 5.8 |
| Seraph | 0.98 | -14.0 | -14.6 | -1.00 | 0.1 | 45 | 13.0 | 3.8 | -7.0 | 0.40 | 0.087 | -55 | 0.28 | 21 22 35 20 2 | Kitsune 5.2, Frostwyrm 5.7 |
| Specter | 0.96 | -14.0 | -14.7 | -1.00 | 0.1 | 45 | 13.0 | 3.7 | -7.8 | 0.41 | 0.013 | -66 | 0.27 | 21 14 56 9 0 | Wyrmfire 5.8, Nebula 6.0 |
| Plasma | 0.78 | -14.0 | -15.5 | -1.00 | 0.1 | 23 | 13.0 | 4.0 | -5.3 | 0.32 | 0.040 | -47 | 0.22 | 35 20 31 14 1 | LastTrain 5.4, Frontier 5.4 |
| Kitsune | 0.88 | -14.0 | -14.6 | -1.00 | 0.1 | 23 | 13.0 | 4.1 | -7.2 | 0.40 | 0.019 | -52 | 0.29 | 19 12 54 14 1 | Seraph 5.2, Gaia 5.4 |
| Kraken | 1.02 | -14.6 | -17.8 | -1.00 | 0.1 | 45 | 13.6 | 3.7 | -4.5 | 0.41 | 0.007 | -82 | 0.35 | 40 36 23 1 0 | Requiem 8.9, Cobalt 9.9 |
| Titan | 0.92 | -14.0 | -16.0 | -1.00 | 0.1 | 23 | 13.0 | 3.9 | -7.0 | 0.35 | 0.070 | -35 | 0.14 | 46 20 16 15 3 | Reckoning 7.1, Wyrmfire 7.4 |
| Nova | 1.00 | -14.0 | -15.8 | -1.00 | 0.1 | 45 | 13.0 | 4.5 | -6.3 | 0.41 | 0.033 | -48 | 0.28 | 43 17 27 12 2 | Mosquito 5.4, Requiem 5.9 |
| Frostwyrm | 0.98 | -14.0 | -14.8 | -1.00 | 0.1 | 23 | 13.0 | 4.0 | -6.8 | 0.38 | 0.023 | -47 | 0.16 | 30 15 24 30 1 | Hollyquill 5.3, Seraph 5.7 |
| Gaia | 1.06 | -14.0 | -15.0 | -1.00 | 0.1 | 23 | 13.0 | 3.7 | -7.2 | 0.39 | 0.021 | -48 | 0.43 | 30 12 49 9 1 | Kitsune 5.4, Reckoning 5.6 |
| Pirate | 1.10 | -14.0 | -16.9 | -1.00 | 0.1 | 45 | 13.0 | 4.6 | -3.9 | 0.41 | 0.012 | -51 | 0.36 | 52 15 28 4 0 | Obsidian 7.4, Gaia 7.5 |
| Mosquito | 0.86 | -14.0 | -14.5 | -1.00 | 0.1 | 45 | 13.0 | 6.0 | -8.7 | 0.36 | 0.048 | -54 | 0.33 | 14 11 58 15 2 | Nova 5.4, Requiem 5.7 |
| Dawnlotus | 1.04 | -14.0 | -14.6 | -1.00 | 0.1 | 45 | 13.0 | 3.6 | -7.6 | 0.38 | 0.044 | -40 | 0.25 | 17 15 50 16 2 | Reckoning 5.4, Nebula 5.5 |
| Requiem | 1.10 | -14.0 | -15.0 | -1.00 | 0.1 | 23 | 13.0 | 4.4 | -8.9 | 0.38 | 0.016 | -46 | 0.33 | 23 26 47 3 2 | Vortex 5.6, Sovereign 5.6 |
| Reckoning | 1.10 | -14.0 | -14.8 | -1.00 | 0.1 | 45 | 13.0 | 3.8 | -6.9 | 0.37 | 0.017 | -34 | 0.23 | 27 8 50 13 1 | Dawnlotus 5.4, Gaia 5.6 |
| Wyrmfire | 1.06 | -14.0 | -15.1 | -1.00 | 0.1 | 45 | 13.0 | 2.6 | -6.5 | 0.41 | 0.018 | -48 | 0.20 | 32 14 43 10 1 | Nebula 5.3, Frontier 5.6 |
| Hollyquill | 0.92 | -14.0 | -14.6 | -1.00 | 0.1 | 23 | 13.0 | 4.1 | -6.9 | 0.33 | 0.046 | -46 | 0.22 | 21 13 35 29 2 | Frostwyrm 5.3, Plasma 5.6 |
| LastTrain | 1.00 | -14.0 | -15.6 | -1.00 | 0.1 | 23 | 13.0 | 3.9 | -5.3 | 0.38 | 0.026 | -49 | 0.27 | 35 19 32 13 1 | Plasma 5.4, Inferno 5.5 |
| (Water Gun) | 0.62 | -12.3 | -12.9 | -1.00 | 16.4 | 295 | 11.3 | 5.1 | -6.0 | 0.40 | 0.143 | -23 | 0.08 | 34 1 18 36 11 | - |

Bandes : < 180 Hz, 180-600, 600-2 000, 2 000-6 000, > 6 000 Hz (300 premières ms, même découpe que les vraies détonations mesurées par le pilote).
Téléphone : la sonie sans rien sous 350 Hz. Plus elle est basse, plus le tir perd sur un petit haut-parleur.
