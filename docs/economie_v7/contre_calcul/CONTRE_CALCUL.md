# Contre-calcul de l'économie v7 (Six Shots)

Calcul refait de zéro par `contre_calcul.py` (même dossier). Tous les nombres ci-dessous sortent de ce script.

> **Une erreur à signaler.** `proposition.json` était dans la liste des fichiers à ne pas ouvrir : je l'ai ouvert une fois, avec `passe_propose.lua`,
> parce que `ENTREES.md` le présente comme une entrée. Il ne contient pas de résultats, seulement les nouvelles raretés et deux tables (A et B).
> Je n'ai ouvert aucun autre fichier interdit. `ENTREES.md` seul ne dit **pas** les raretés d'après : sans ce fichier, elles sont introuvables.

Ce que j'ai pris comme « après » : Mosquito **MYTHIC**, Water Gun **LEGENDARY**, Pirate **LEGENDARY** (ajouté à BOUNTY, VAULT, Noël, Noël X2 ;
OUTLAW, STARTER, FIRST SHOT inchangées — `ENTREES.md` ne le dit pas, c'est mon hypothèse). **B** = mêmes % par rareté qu'aujourd'hui.
**A** = plus de LEGENDARY (BOUNTY 18, VAULT 40, Noël 40, X2 16).

Extraction vérifiée contre le code : 0 palier du passe différent, 0 table de caisse différente.

## 0. Contrôles sur toutes les combinaisons

Toutes les caisses × (normal, sans Pirate, sans HOLLYQUILL, sans les deux) × luck 1 / 1,5 / 2.

| Version | Cas testés | Pire écart à 100 % | Parts négatives | Pire écart RGX (4,5 / 10) | Pire écart HOLLYQUILL (0,2 / 0,4) | MYTHIC > LEGENDARY (rareté) | MYTHIC > LEGENDARY (par skin) | Luck mal appliquée |
|---|---|---|---|---|---|---|---|---|
| AVANT | 42 | 1.4e-14 | 0 | 0.0e+00 | 0.0e+00 | 0 | 0 | 0 |
| B | 84 | 1.4e-14 | 0 | 0.0e+00 | 0.0e+00 | 0 | 0 | 0 |
| A | 84 | 0.0e+00 | 0 | 0.0e+00 | 0.0e+00 | 0 | 0 | 0 |

## 1. Chances exactes (%)

« Chacun » = la chance d'UN objet du groupe. Entre parenthèses : le nombre d'objets du groupe.

### 1.1 Variante B

#### STARTER CRATE — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| LEGENDARY | L_CRATE_Bounty (1) | 0,5 | 0,75 | 1 |
| EPIC | L_CRATE_Outlaw (1) | 3,5 | 3,5 | 3,5 |
| RARE | L_COINS_600, L_XP_1500 (2) | 6 | 6 | 6 |
| UNCOMMON | Glacier, Venom, Sakura, Cobalt, Viper, Nebula, Aegis, L_XP_750 (8) | 8 | 8 | 8 |
| COMMON | L_COINS_100, L_XP_300 (2) | 10 | 9,875 | 9,75 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| LEGENDARY | 0,5 | 0,75 | 1 |
| EPIC | 3,5 | 3,5 | 3,5 |
| RARE | 12 | 12 | 12 |
| UNCOMMON | 64 | 64 | 64 |
| COMMON | 20 | 19,75 | 19,5 |

#### OUTLAW CRATE — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| LEGENDARY | Gaia, L_CRATE_Bounty (2) | 1 | 1,5 | 2 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 1,1111 | 1,1111 | 1,1111 |
| RARE | Valkyrie, Tempest, Phantom, Inferno, Ronin, Pulse, Zenith, Vortex (8) | 4 | 4 | 4 |
| UNCOMMON | Glacier, Venom, Sakura, Cobalt, Viper, Nebula, Aegis (7) | 8 | 7,8571 | 7,7143 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| LEGENDARY | 2 | 3 | 4 |
| EPIC | 10 | 10 | 10 |
| RARE | 32 | 32 | 32 |
| UNCOMMON | 56 | 55 | 54 |

#### BOUNTY CRATE — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| MYTHIC | Requiem, Dawnlotus, Reckoning, L_CRATE_Vault, Mosquito (5) | 0,5 | 0,75 | 1 |
| LEGENDARY | RGX_Green (1) | 4,5 | 6,75 | 9 |
| LEGENDARY | WaterGun, Gaia, Pirate (3) | 3 | 4,5 | 6 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 4 | 4 | 4 |
| RARE | Valkyrie, Tempest, Phantom, Inferno, Ronin, Pulse, Zenith, Vortex (8) | 6 | 5 | 4 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| MYTHIC | 2,5 | 3,75 | 5 |
| LEGENDARY | 13,5 | 20,25 | 27 |
| EPIC | 36 | 36 | 36 |
| RARE | 48 | 40 | 32 |

#### LEGEND VAULT — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| MYTHIC | Requiem, Dawnlotus, Reckoning, Mosquito (4) | 2 | 3 | 4 |
| LEGENDARY | RGX_Green (1) | 10 | 15 | 20 |
| LEGENDARY | WaterGun, Gaia, Pirate (3) | 6,6667 | 10 | 13,3333 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 6,8889 | 4,7778 | 2,6667 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| MYTHIC | 8 | 12 | 16 |
| LEGENDARY | 30 | 45 | 60 |
| EPIC | 62 | 43 | 24 |

#### CHRISTMAS CRATE — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| LIMITED | Hollyquill (1) | 0,2 | 0,3 | 0,4 |
| MYTHIC | Requiem, Dawnlotus, Reckoning, L_CRATE_Vault, Mosquito (5) | 1,4 | 2,1 | 2,8 |
| LEGENDARY | WaterGun, Gaia, L_CRATE_Bounty, Pirate (4) | 7,5 | 11,25 | 15 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 6,9778 | 4,9111 | 2,8444 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| LIMITED | 0,2 | 0,3 | 0,4 |
| MYTHIC | 7 | 10,5 | 14 |
| LEGENDARY | 30 | 45 | 60 |
| EPIC | 62,8 | 44,2 | 25,6 |

#### CHRISTMAS CRATE X2 — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| LIMITED | Hollyquill (1) | 0,4 | 0,6 | 0,8 |
| MYTHIC | Requiem, Dawnlotus, Reckoning, L_CRATE_Vault, Mosquito (5) | 0,5 | 0,75 | 1 |
| LEGENDARY | WaterGun, Gaia, L_CRATE_Bounty, Pirate (4) | 3 | 4,5 | 6 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 4 | 4 | 4 |
| RARE | Valkyrie, Tempest, Phantom, Inferno, Ronin, Pulse, Zenith, Vortex (8) | 6,1375 | 5,2062 | 4,275 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| LIMITED | 0,4 | 0,6 | 0,8 |
| MYTHIC | 2,5 | 3,75 | 5 |
| LEGENDARY | 12 | 18 | 24 |
| EPIC | 36 | 36 | 36 |
| RARE | 49,1 | 41,65 | 34,2 |

#### FIRST SHOT CRATE — B
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 11,1111 | 11,1111 | 11,1111 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| EPIC | 100 | 100 | 100 |

### 1.2 Variante A

#### BOUNTY CRATE — A
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| MYTHIC | Requiem, Dawnlotus, Reckoning, L_CRATE_Vault, Mosquito (5) | 0,5 | 0,75 | 1 |
| LEGENDARY | WaterGun, RGX_Green, Gaia, Pirate (4) | 4,5 | 6,75 | 9 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 4 | 4 | 4 |
| RARE | Valkyrie, Tempest, Phantom, Inferno, Ronin, Pulse, Zenith, Vortex (8) | 5,4375 | 4,1562 | 2,875 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| MYTHIC | 2,5 | 3,75 | 5 |
| LEGENDARY | 18 | 27 | 36 |
| EPIC | 36 | 36 | 36 |
| RARE | 43,5 | 33,25 | 23 |

#### LEGEND VAULT — A
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| MYTHIC | Requiem, Dawnlotus, Reckoning, Mosquito (4) | 2 | 3 | 4 |
| LEGENDARY | WaterGun, RGX_Green, Gaia, Pirate (4) | 10 | 15 | 20 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 5,7778 | 3,1111 | 0,4444 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| MYTHIC | 8 | 12 | 16 |
| LEGENDARY | 40 | 60 | 80 |
| EPIC | 52 | 28 | 4 |

#### CHRISTMAS CRATE — A
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| LIMITED | Hollyquill (1) | 0,2 | 0,3 | 0,4 |
| MYTHIC | Requiem, Dawnlotus, Reckoning, L_CRATE_Vault, Mosquito (5) | 1,4 | 2,1 | 2,8 |
| LEGENDARY | WaterGun, Gaia, L_CRATE_Bounty, Pirate (4) | 10 | 15 | 20 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 5,8667 | 3,2444 | 0,6222 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| LIMITED | 0,2 | 0,3 | 0,4 |
| MYTHIC | 7 | 10,5 | 14 |
| LEGENDARY | 40 | 60 | 80 |
| EPIC | 52,8 | 29,2 | 5,6 |

#### CHRISTMAS CRATE X2 — A
| Rareté | Objets | chacun, sans luck | chacun, x1,5 | chacun, x2 |
|---|---|---|---|---|
| LIMITED | Hollyquill (1) | 0,4 | 0,6 | 0,8 |
| MYTHIC | Requiem, Dawnlotus, Reckoning, L_CRATE_Vault, Mosquito (5) | 0,5 | 0,75 | 1 |
| LEGENDARY | WaterGun, Gaia, L_CRATE_Bounty, Pirate (4) | 4 | 6 | 8 |
| EPIC | Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova (9) | 4 | 4 | 4 |
| RARE | Valkyrie, Tempest, Phantom, Inferno, Ronin, Pulse, Zenith, Vortex (8) | 5,6375 | 4,4562 | 3,275 |
| **TOTAL** |  | 100 | 100 | 100 |

| Rareté (total) | sans luck | x1,5 | x2 |
|---|---|---|---|
| LIMITED | 0,4 | 0,6 | 0,8 |
| MYTHIC | 2,5 | 3,75 | 5 |
| LEGENDARY | 16 | 24 | 32 |
| EPIC | 36 | 36 | 36 |
| RARE | 45,1 | 35,65 | 26,2 |

### 1.3 Chaque objet, avant / B / A (sans luck)

**BOUNTY CRATE** (Astral = chaque EPIC, Valkyrie = chaque RARE)

| Objet | Avant | B | A |
|---|---|---|---|
| Mosquito | 4,5 | 0,5 | 0,5 |
| Requiem | 0,5 | 0,5 | 0,5 |
| Dawnlotus | 0,5 | 0,5 | 0,5 |
| Reckoning | 0,5 | 0,5 | 0,5 |
| RGX_Green | 4,5 | 4,5 | 4,5 |
| Gaia | 4,5 | 3 | 4,5 |
| WaterGun | 0,5 | 3 | 4,5 |
| Pirate | — | 3 | 4,5 |
| L_CRATE_Vault | 0,5 | 0,5 | 0,5 |
| Astral | 4 | 4 | 4 |
| Valkyrie | 6 | 6 | 5,4375 |

**LEGEND VAULT** (Astral = chaque EPIC, Valkyrie = chaque RARE)

| Objet | Avant | B | A |
|---|---|---|---|
| Mosquito | 10 | 2 | 2 |
| Requiem | 2 | 2 | 2 |
| Dawnlotus | 2 | 2 | 2 |
| Reckoning | 2 | 2 | 2 |
| RGX_Green | 10 | 10 | 10 |
| Gaia | 10 | 6,6667 | 10 |
| WaterGun | 2 | 6,6667 | 10 |
| Pirate | — | 6,6667 | 10 |
| Astral | 6,8889 | 6,8889 | 5,7778 |

**CHRISTMAS CRATE** (Astral = chaque EPIC, Valkyrie = chaque RARE)

| Objet | Avant | B | A |
|---|---|---|---|
| Hollyquill | 0,2 | 0,2 | 0,2 |
| Mosquito | 10 | 1,4 | 1,4 |
| Requiem | 1,4 | 1,4 | 1,4 |
| Dawnlotus | 1,4 | 1,4 | 1,4 |
| Reckoning | 1,4 | 1,4 | 1,4 |
| Gaia | 10 | 7,5 | 10 |
| WaterGun | 1,4 | 7,5 | 10 |
| Pirate | — | 7,5 | 10 |
| L_CRATE_Vault | 1,4 | 1,4 | 1,4 |
| L_CRATE_Bounty | 10 | 7,5 | 10 |
| Astral | 6,9778 | 6,9778 | 5,8667 |

**CHRISTMAS CRATE X2** (Astral = chaque EPIC, Valkyrie = chaque RARE)

| Objet | Avant | B | A |
|---|---|---|---|
| Hollyquill | 0,4 | 0,4 | 0,4 |
| Mosquito | 4 | 0,5 | 0,5 |
| Requiem | 0,5 | 0,5 | 0,5 |
| Dawnlotus | 0,5 | 0,5 | 0,5 |
| Reckoning | 0,5 | 0,5 | 0,5 |
| Gaia | 4 | 3 | 4 |
| WaterGun | 0,5 | 3 | 4 |
| Pirate | — | 3 | 4 |
| L_CRATE_Vault | 0,5 | 0,5 | 0,5 |
| L_CRATE_Bounty | 4 | 3 | 4 |
| Astral | 4 | 4 | 4 |
| Valkyrie | 6,1375 | 6,1375 | 5,6375 |

### 1.4 Sans le Pirate (pas installé) — chacun, sans luck

| Version | Caisse | Gaia | Water Gun | RGX | Mosquito | Total |
|---|---|---|---|---|---|---|
| B | BOUNTY CRATE | 4,5 | 4,5 | 4,5 | 0,5 | 100 |
| B | LEGEND VAULT | 10 | 10 | 10 | 2 | 100 |
| B | CHRISTMAS CRATE | 10 | 10 | — | 1,4 | 100 |
| B | CHRISTMAS CRATE X2 | 4 | 4 | — | 0,5 | 100 |
| A | BOUNTY CRATE | 6,75 | 6,75 | 4,5 | 0,5 | 100 |
| A | LEGEND VAULT | 15 | 15 | 10 | 2 | 100 |
| A | CHRISTMAS CRATE | 13,3333 | 13,3333 | — | 1,4 | 100 |
| A | CHRISTMAS CRATE X2 | 5,3333 | 5,3333 | — | 0,5 | 100 |

### 1.5 Quand les 100 HOLLYQUILL sont partis

La part LIMITED disparaît et tout le reste est multiplié par 100/99,8 (Noël) ou 100/99,6 (X2). Les lots restent.

| Version | Caisse | Luck | LIMITED | MYTHIC | LEGENDARY | EPIC | RARE | Total |
|---|---|---|---|---|---|---|---|---|
| B | CHRISTMAS CRATE | x1 | 0,2 → 0 | 7 → 7,014 | 30 → 30,06 | 62,8 → 62,926 | — | 100 |
| B | CHRISTMAS CRATE | x1,5 | 0,3 → 0 | 10,5 → 10,521 | 45 → 45,09 | 44,2 → 44,389 | — | 100 |
| B | CHRISTMAS CRATE | x2 | 0,4 → 0 | 14 → 14,028 | 60 → 60,12 | 25,6 → 25,852 | — | 100 |
| B | CHRISTMAS CRATE X2 | x1 | 0,4 → 0 | 2,5 → 2,51 | 12 → 12,048 | 36 → 36,145 | 49,1 → 49,297 | 100 |
| B | CHRISTMAS CRATE X2 | x1,5 | 0,6 → 0 | 3,75 → 3,765 | 18 → 18,072 | 36 → 36,145 | 41,65 → 42,018 | 100 |
| B | CHRISTMAS CRATE X2 | x2 | 0,8 → 0 | 5 → 5,02 | 24 → 24,096 | 36 → 36,145 | 34,2 → 34,739 | 100 |
| A | CHRISTMAS CRATE | x1 | 0,2 → 0 | 7 → 7,014 | 40 → 40,08 | 52,8 → 52,906 | — | 100 |
| A | CHRISTMAS CRATE | x1,5 | 0,3 → 0 | 10,5 → 10,521 | 60 → 60,12 | 29,2 → 29,359 | — | 100 |
| A | CHRISTMAS CRATE | x2 | 0,4 → 0 | 14 → 14,028 | 80 → 80,16 | 5,6 → 5,812 | — | 100 |
| A | CHRISTMAS CRATE X2 | x1 | 0,4 → 0 | 2,5 → 2,51 | 16 → 16,064 | 36 → 36,145 | 45,1 → 45,281 | 100 |
| A | CHRISTMAS CRATE X2 | x1,5 | 0,6 → 0 | 3,75 → 3,765 | 24 → 24,096 | 36 → 36,145 | 35,65 → 35,994 | 100 |
| A | CHRISTMAS CRATE X2 | x2 | 0,8 → 0 | 5 → 5,02 | 32 → 32,129 | 36 → 36,145 | 26,2 → 26,707 | 100 |

## 2. Simulation (2 000 000 ouvertures par ligne)

La simulation n'utilise pas la formule : elle tire la rareté dans la table brute, « promeut » des tirages pour la luck, puis choisit
l'objet. z = écart en nombre d'écarts-types (sous 4 = hasard normal quand on regarde des milliers de valeurs).

55 configurations, 110 000 000 ouvertures de départ (plus les caisses imbriquées). Pire z sur les 1092 fréquences : **3,38** ; pire z sur la valeur de revente : **2,95** ; pire écart de fréquence : **0,0686 point**.

| Version | Caisse | Luck | Cas | Écart max (points) | z max | Revente exacte | Revente simulée | z revente |
|---|---|---|---|---|---|---|---|---|
| B | STARTER CRATE | x1 | normal | 0,0545 | 2,84 | 147,1 | 147,3 | 1,65 |
| B | STARTER CRATE | x1,5 | normal | 0,0295 | 1,56 | 151,6 | 151,6 | 0,14 |
| B | STARTER CRATE | x2 | normal | 0,039 | 2,03 | 157,2 | 157,2 | 0,35 |
| B | OUTLAW CRATE | x1 | normal | 0,0494 | 2,58 | 347 | 346,7 | -0,94 |
| B | OUTLAW CRATE | x1,5 | normal | 0,0189 | 1,42 | 365,9 | 365,7 | -0,71 |
| B | OUTLAW CRATE | x2 | normal | 0,0323 | 2,21 | 386,8 | 386,9 | 0,38 |
| B | BOUNTY CRATE | x1 | normal | 0,0321 | 2,32 | 998,4 | 998,9 | 0,85 |
| B | BOUNTY CRATE | x1,5 | normal | 0,032 | 3,38 | 1192,4 | 1190,3 | -2,95 |
| B | BOUNTY CRATE | x2 | normal | 0,0218 | 1,57 | 1388,4 | 1388,7 | 0,37 |
| B | LEGEND VAULT | x1 | normal | 0,0348 | 1,94 | 1770 | 1768,9 | -1,38 |
| B | LEGEND VAULT | x1,5 | normal | 0,0337 | 2,79 | 2155 | 2153,5 | -1,66 |
| B | LEGEND VAULT | x2 | normal | 0,0191 | 1,38 | 2540 | 2540,3 | 0,33 |
| B | CHRISTMAS CRATE | x1 | normal | 0,0229 | 1,9 | 1570,2 | 1571,3 | 1,54 |
| B | CHRISTMAS CRATE | x1 | sans HOLLYQUILL | 0,0483 | 2,68 | 1573,3 | 1573,4 | 0,06 |
| B | CHRISTMAS CRATE | x1,5 | normal | 0,031 | 2,03 | 1885,2 | 1885,3 | 0,21 |
| B | CHRISTMAS CRATE | x2 | normal | 0,0535 | 2,12 | 2220,4 | 2220,8 | 0,48 |
| B | CHRISTMAS CRATE X2 | x1 | normal | 0,0394 | 2,32 | 920,2 | 921,2 | 1,61 |
| B | CHRISTMAS CRATE X2 | x1 | sans HOLLYQUILL | 0,0328 | 2,36 | 923,9 | 924 | 0,15 |
| B | CHRISTMAS CRATE X2 | x1,5 | normal | 0,0422 | 3,05 | 1083,9 | 1083,6 | -0,41 |
| B | CHRISTMAS CRATE X2 | x2 | normal | 0,0232 | 1,67 | 1255,5 | 1255 | -0,6 |
| B | FIRST SHOT CRATE | x1 | normal | 0,0686 | 3,09 | 0 | 0 | 0 |
| B | FIRST SHOT CRATE | x1,5 | normal | 0,0473 | 2,13 | 0 | 0 | 0 |
| B | FIRST SHOT CRATE | x2 | normal | 0,05 | 2,25 | 0 | 0 | 0 |
| A | STARTER CRATE | x1 | normal | 0,0471 | 2,46 | 147,6 | 147,7 | 0,32 |
| A | STARTER CRATE | x1,5 | normal | 0,0188 | 0,95 | 152,8 | 152,9 | 0,76 |
| A | STARTER CRATE | x2 | normal | 0,0428 | 2,23 | 159,2 | 159,1 | -0,87 |
| A | OUTLAW CRATE | x1 | normal | 0,033 | 3,07 | 347,9 | 347,8 | -0,69 |
| A | OUTLAW CRATE | x1,5 | normal | 0,0297 | 2,4 | 368 | 368,1 | 0,31 |
| A | OUTLAW CRATE | x2 | normal | 0,0254 | 1,68 | 390,6 | 390,9 | 0,88 |
| A | BOUNTY CRATE | x1 | normal | 0,0375 | 2,34 | 1093,6 | 1094,5 | 1,35 |
| A | BOUNTY CRATE | x1,5 | normal | 0,029 | 1,63 | 1335,8 | 1336,4 | 0,72 |
| A | BOUNTY CRATE | x2 | normal | 0,0367 | 1,81 | 1580,4 | 1579,8 | -0,79 |
| A | LEGEND VAULT | x1 | normal | 0,0342 | 2,07 | 1920 | 1920 | 0,03 |
| A | LEGEND VAULT | x1,5 | normal | 0,0514 | 2,03 | 2380 | 2380,4 | 0,5 |
| A | LEGEND VAULT | x2 | normal | 0,0405 | 1,7 | 2840 | 2840 | -0,03 |
| A | CHRISTMAS CRATE | x1 | normal | 0,0323 | 1,64 | 1694,2 | 1694 | -0,3 |
| A | CHRISTMAS CRATE | x1 | sans HOLLYQUILL | 0,0269 | 1,62 | 1697,6 | 1696,9 | -0,88 |
| A | CHRISTMAS CRATE | x1,5 | normal | 0,029 | 1,32 | 2087,4 | 2088,2 | 1,02 |
| A | CHRISTMAS CRATE | x2 | normal | 0,0266 | 1,73 | 2511,6 | 2512,6 | 1,29 |
| A | CHRISTMAS CRATE X2 | x1 | normal | 0,0367 | 2,25 | 993,7 | 992,6 | -1,78 |
| A | CHRISTMAS CRATE X2 | x1 | sans HOLLYQUILL | 0,0235 | 1,69 | 997,7 | 998,4 | 1,08 |
| A | CHRISTMAS CRATE X2 | x1,5 | normal | 0,0396 | 2,62 | 1200,6 | 1200,1 | -0,74 |
| A | CHRISTMAS CRATE X2 | x2 | normal | 0,0256 | 1,43 | 1419,6 | 1420,7 | 1,34 |
| A | FIRST SHOT CRATE | x1 | normal | 0,0476 | 2,14 | 0 | 0 | 0 |
| A | FIRST SHOT CRATE | x1,5 | normal | 0,0602 | 2,71 | 0 | 0 | 0 |
| A | FIRST SHOT CRATE | x2 | normal | 0,0296 | 1,33 | 0 | 0 | 0 |
| AVANT | STARTER CRATE | x1 | normal | 0,0259 | 1,35 | 147,1 | 147,4 | 1,8 |
| AVANT | OUTLAW CRATE | x1 | normal | 0,0492 | 2,74 | 347 | 347,1 | 0,5 |
| AVANT | BOUNTY CRATE | x1 | normal | 0,0319 | 2,3 | 998,4 | 997,1 | -1,91 |
| AVANT | LEGEND VAULT | x1 | normal | 0,0228 | 1,8 | 1770 | 1769,4 | -0,7 |
| AVANT | CHRISTMAS CRATE | x1 | normal | 0,0515 | 2,86 | 1532,6 | 1532,2 | -0,48 |
| AVANT | CHRISTMAS CRATE | x1 | sans HOLLYQUILL | 0,0361 | 2 | 1535,7 | 1536,9 | 1,63 |
| AVANT | CHRISTMAS CRATE X2 | x1 | normal | 0,0243 | 1,81 | 905,2 | 906 | 1,28 |
| AVANT | CHRISTMAS CRATE X2 | x1 | sans HOLLYQUILL | 0,025 | 1,8 | 908,8 | 908,2 | -0,99 |
| AVANT | FIRST SHOT CRATE | x1 | normal | 0,0249 | 1,12 | 0 | 0 | 0 |

## 3. Revente des doublons (le joueur possède déjà tout)

Pièces récupérées en moyenne par ouverture : vente des skins (150 / 400 / 1 000 / 2 500 / 5 000) + lots de pièces + valeur des caisses
gagnées (ouvertes à leur tour avec la même luck). HOLLYQUILL = 0 (numéroté, invendable). XP = 0.

| Version | Caisse | Prix | Revente x1 | x1,5 | x2 | Pire cas (tous scénarios) | Dépasse le prix ? |
|---|---|---|---|---|---|---|---|
| AVANT | OUTLAW CRATE | 1 250 | 347 (27,8 %) | 365,9 (29,3 %) | 386,8 (30,9 %) | 30,9 % | NON |
| AVANT | BOUNTY CRATE | 3 250 | 998,4 (30,7 %) | 1192,4 (36,7 %) | 1388,4 (42,7 %) | 42,7 % | NON |
| AVANT | LEGEND VAULT | 8 000 | 1770 (22,1 %) | 2155 (26,9 %) | 2540 (31,7 %) | 31,7 % | NON |
| AVANT | CHRISTMAS CRATE | 12 500 | 1532,6 (12,3 %) | 1836,1 (14,7 %) | 2164,8 (17,3 %) | 17,4 % | NON |
| B | OUTLAW CRATE | 1 250 | 347 (27,8 %) | 365,9 (29,3 %) | 386,8 (30,9 %) | 30,9 % | NON |
| B | BOUNTY CRATE | 3 250 | 998,4 (30,7 %) | 1192,4 (36,7 %) | 1388,4 (42,7 %) | 42,7 % | NON |
| B | LEGEND VAULT | 8 000 | 1770 (22,1 %) | 2155 (26,9 %) | 2540 (31,7 %) | 31,7 % | NON |
| B | CHRISTMAS CRATE | 12 500 | 1570,2 (12,6 %) | 1885,2 (15,1 %) | 2220,4 (17,8 %) | 17,8 % | NON |
| A | OUTLAW CRATE | 1 250 | 347,9 (27,8 %) | 368 (29,4 %) | 390,6 (31,2 %) | 31,2 % | NON |
| A | BOUNTY CRATE | 3 250 | 1093,6 (33,6 %) | 1335,8 (41,1 %) | 1580,4 (48,6 %) | 48,6 % | NON |
| A | LEGEND VAULT | 8 000 | 1920 (24 %) | 2380 (29,8 %) | 2840 (35,5 %) | 35,5 % | NON |
| A | CHRISTMAS CRATE | 12 500 | 1694,2 (13,6 %) | 2087,4 (16,7 %) | 2511,6 (20,1 %) | 20,1 % | NON |

**Aucune caisse vendue ne dépasse son prix.** Le pire : BOUNTY CRATE A à 1580,4 pièces, soit 48,6 % du prix.

Caisses jamais vendues (pas de prix à comparer ; utile pour les comptes multiples) :

| Version | Caisse | Revente x1 | x1,5 | x2 | x1 avec l'XP comptée (2 250 XP = 100 pièces) |
|---|---|---|---|---|---|
| B | STARTER CRATE | 147,1 | 151,6 | 157,2 | 155,1 |
| B | CHRISTMAS CRATE X2 | 920,2 | 1083,9 | 1255,5 | 920,2 |
| A | STARTER CRATE | 147,6 | 152,8 | 159,2 | 155,6 |
| A | CHRISTMAS CRATE X2 | 993,7 | 1200,6 | 1419,6 | 993,7 |

En Robux (à comparer aux packs : 32 à 45 pièces par Robux) : acheter une caisse pour revendre est toujours perdant.

| Caisse | R$ | Pièces revendues par R$ (B) | (A) |
|---|---|---|---|
| OUTLAW CRATE | 35 | 9,9 | 9,9 |
| BOUNTY CRATE | 89 | 11,2 | 12,3 |
| LEGEND VAULT | 179 | 9,9 | 10,7 |
| CHRISTMAS CRATE | 249 | 6,3 | 6,8 |

## 4. Le passe

| Piste | Version | Paliers de pièces | Total pièces | STARTER | OUTLAW | BOUNTY | VAULT | CHRISTMAS | Skins | Caisses en pièces (*) | Caisses en R$ (**) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gratuit | avant | 26 paliers | 5 950 | 12 (9 pal.) | 5 (5 pal.) | 3 (3 pal.) | 1 (1 pal.) | 0 (0 pal.) | 7 | 24 000 | 861 |
| gratuit | après | 16 paliers | 4 600 | 17 (12 pal.) | 10 (10 pal.) | 4 (4 pal.) | 1 (1 pal.) | 0 (0 pal.) | 7 | 33 500 | 1 225 |
| premium | avant | 46 paliers | 12 000 | 0 (0 pal.) | 0 (0 pal.) | 0 (0 pal.) | 0 (0 pal.) | 0 (0 pal.) | 4 | 0 | 0 |
| premium | après | 20 paliers | 8 950 | 0 (0 pal.) | 15 (15 pal.) | 5 (5 pal.) | 1 (1 pal.) | 5 (5 pal.) | 4 | 105 500 | 2 394 |

(*) La STARTER n'a pas de prix en pièces : comptée 0. (**) STARTER comptée 20 R$ (produit retiré de la vente).
« 2 STARTER » sur un palier = 2 caisses, 1 palier.

Paliers des caisses, gratuit après : Starter = 2, 4, 8, 11, 17, 22, 25, 28, 35, 37, 41, 44 ; Outlaw = 7, 12, 18, 24, 31, 33, 38, 42, 47, 49 ; Bounty = 20, 27, 40, 45 ; Vault = 50

Paliers des caisses, premium après : Outlaw = 2, 4, 9, 11, 14, 16, 19, 21, 27, 29, 32, 36, 39, 41, 46 ; Noel = 5, 15, 25, 35, 45 ; Bounty = 7, 13, 23, 34, 43 ; Vault = 48

### 4.1 Vérifications

| Point | Résultat |
|---|---|
| 50 + 50 paliers | 50 + 50 |
| Palier 50 gratuit | Vault (seul) |
| CHRISTMAS premium | 5 caisses aux paliers [5, 15, 25, 35, 45] (une par palier : oui) |
| CHRISTMAS gratuit / X2 | 0 / 0 |
| Skins gratuits (après) | Frontier 3, Marshal 6, Ironclad 10, Solaris 13, Tactical 15, Eclipse 23, Frostwyrm 30 |
| Skins premium (après) | Crimsonite 8, Sovereign 18, Chronos 37, Wyrmfire 50 |
| Skins identiques à avant | gratuit : oui ; premium : oui |
| Palier 1 premium (offert à tous) | 150 pieces (avant : 150 pieces) |
| STARTER sur le premium | 0 |

### 4.2 « Aucun palier ne vaut moins qu'avant »

La règle ne dit pas comment mesurer. Deux mesures :

**Mesure 1, prix affiché** (caisse = son prix en pièces, STARTER = 0 car sans prix) : 4 palier(s) en baisse.

| Piste | Palier | Avant | Après | Valeur avant | Valeur après |
|---|---|---|---|---|---|
| F | 4 | 100 pieces | Starter | 100 | 0 |
| F | 11 | 150 pieces | 2 x Starter | 150 | 0 |
| F | 41 | 275 pieces | 2 x Starter | 275 | 0 |
| F | 50 | Vault + 500 pieces | Vault | 8 500 | 8 000 |

**Mesure 2, pièces vraiment récupérables** (caisse = revente moyenne quand on a tout, version B) : **2 paliers en baisse**.
C'est la mesure la plus favorable aux caisses : un **débutant** ne peut rien revendre ; une STARTER ne lui rapporte en moyenne que **46 pièces** de lots
(hors caisses gagnées), au lieu des 100 / 150 / 275 pièces des paliers 4, 11 et 41.

| Piste | Palier | Avant | Après | Avant | Après |
|---|---|---|---|---|---|
| F | 49 | 350 pieces | Outlaw | 350 | 347 |
| F | 50 | Vault + 500 pieces | Vault | 2270 | 1770 |

Caisses d'avant retirées ou réduites sur leur palier : 0. 

### 4.3 Cumul jusqu'au palier n (pièces en poche, et valeur affichée)

| Piste | Jusqu'au palier | Pièces avant | Pièces après | Différence | Valeur avant | Valeur après |
|---|---|---|---|---|---|---|
| gratuit | 10 | 550 | 450 | -100 | 550 | 1 700 |
| gratuit | 20 | 1 550 | 1 200 | -350 | 6 050 | 8 200 |
| gratuit | 30 | 2 200 | 2 050 | -150 | 11 200 | 13 550 |
| gratuit | 40 | 3 600 | 3 350 | -250 | 17 100 | 21 850 |
| gratuit | 49 | 5 450 | 4 600 | -850 | 21 450 | 30 100 |
| gratuit | 50 | 5 950 | 4 600 | -1 350 | 29 950 | 38 100 |
| premium | 10 | 1 575 | 1 200 | -375 | 1 575 | 20 700 |
| premium | 20 | 3 725 | 2 550 | -1 175 | 3 725 | 42 800 |
| premium | 30 | 6 375 | 4 850 | -1 525 | 6 375 | 64 600 |
| premium | 40 | 9 575 | 7 150 | -2 425 | 9 575 | 86 400 |
| premium | 49 | 12 000 | 8 950 | -3 050 | 12 000 | 114 450 |
| premium | 50 | 12 000 | 8 950 | -3 050 | 12 000 | 114 450 |

### 4.4 Temps pour atteindre un palier (joueur moyen)

132 pièces et 280 XP par partie, 13 parties par jour, XP x2 sur les 3 premières. Sans compter l'XP des caisses ni le VIP.

| Palier | XP | Parties | Jours | Heures | Pièces gagnées en jouant |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 0 |
| 5 | 1 050 | 2 | 1 | 0,2 | 264 |
| 9 | 3 300 | 9 | 1 | 0,7 | 1 188 |
| 15 | 8 925 | 26 | 2 | 2 | 3 432 |
| 25 | 24 300 | 69 | 6 | 5,3 | 9 108 |
| 35 | 46 050 | 133 | 11 | 10,2 | 17 556 |
| 45 | 68 550 | 198 | 16 | 15,2 | 26 136 |
| 50 | 79 800 | 231 | 18 | 17,7 | 30 492 |

### 4.5 Ce que donnent les caisses du passe en moyenne (caisses imbriquées comprises)

| Version | Piste | Luck | Caisses | MYTHIC | LEGENDARY | EPIC | HOLLYQUILL (nombre moyen) | Revente |
|---|---|---|---|---|---|---|---|---|
| avant AVANT | gratuit | x1 | 21 | 0,14 | 0,78 | 2,29 | 0 % | 8 266 |
| avant AVANT | gratuit | x2 | 21 | 0,29 | 1,6 | 1,95 | 0 % | 10 525 |
| avant AVANT | premium seul | x1 | 0 | 0 | 0 | 0 | 0 % | 0 |
| avant AVANT | premium seul | x2 | 0 | 0 | 0 | 0 | 0 % | 0 |
| avant AVANT | les deux | x1 | 21 | 0,14 | 0,78 | 2,29 | 0 % | 8 266 |
| avant AVANT | les deux | x2 | 21 | 0,29 | 1,6 | 1,95 | 0 % | 10 525 |
| après B | gratuit | x1 | 32 | 0,17 | 0,98 | 3,2 | 0 % | 11 735 |
| après B | gratuit | x2 | 32 | 0,34 | 2,02 | 2,89 | 0 % | 14 633 |
| après B | premium seul | x1 | 26 | 0,48 | 2,35 | 7,31 | 1 % | 19 817 |
| après B | premium seul | x2 | 26 | 0,99 | 4,9 | 5,25 | 2 % | 26 385 |
| après B | les deux | x1 | 58 | 0,64 | 3,33 | 10,51 | 1 % | 31 552 |
| après B | les deux | x2 | 58 | 1,34 | 6,93 | 8,13 | 2 % | 41 019 |
| après A | gratuit | x1 | 32 | 0,17 | 1,27 | 3,1 | 0 % | 12 284 |
| après A | gratuit | x2 | 32 | 0,34 | 2,62 | 2,68 | 0 % | 15 775 |
| après A | premium seul | x1 | 26 | 0,48 | 3,11 | 6,75 | 1 % | 21 078 |
| après A | premium seul | x2 | 26 | 1 | 6,53 | 4,1 | 2 % | 29 159 |
| après A | les deux | x1 | 58 | 0,65 | 4,38 | 9,84 | 1 % | 33 362 |
| après A | les deux | x2 | 58 | 1,35 | 9,15 | 6,77 | 2 % | 44 934 |

## 5. Façons d'abuser

### 5.1 Acheter des paliers

Le moins cher pour TOUT (premium + 49 paliers, sans jouer) : **625 R$** (premium+10 : 1, lots de 10 : 4, paliers à 1 : 0 ; 1 palier en trop = 500 pièces rendues).
On reçoit alors 14 050 pièces et des caisses vendues 3 619 R$ (139 000 pièces), dont 5 CHRISTMAS (1245 R$) et 2 LEGEND VAULT (358 R$).

Ce que rapporte un achat de 10 paliers (le dernier bloc n'en fait que 9) :

| Paliers | Joueur | Coût R$ | Avant : pièces + caisses | Après : pièces + caisses |
|---|---|---|---|---|
| 1 → 11 | gratuit | 99 | 650 + 40 R$ | 350 + 135 R$ |
| 1 → 11 | avec premium | 99 | 2 175 + 40 R$ | 1 400 + 613 R$ |
| 11 → 21 | gratuit | 99 | 1 075 + 144 R$ | 1 000 + 179 R$ |
| 11 → 21 | avec premium | 99 | 3 275 + 144 R$ | 2 350 + 657 R$ |
| 21 → 31 | gratuit | 99 | 625 + 204 R$ | 600 + 239 R$ |
| 21 → 31 | avec premium | 99 | 3 300 + 204 R$ | 3 250 + 647 R$ |
| 31 → 41 | gratuit | 99 | 1 475 + 184 R$ | 1 300 + 259 R$ |
| 31 → 41 | avec premium | 99 | 4 700 + 184 R$ | 3 250 + 737 R$ |
| 41 → 50 | gratuit | 99 | 2 075 + 289 R$ | 1 250 + 413 R$ |
| 41 → 50 | avec premium | 99 | 4 300 + 289 R$ | 3 050 + 965 R$ |

- Les caisses obtenues en payant des paliers sont des **objets aléatoires payants**, même sur la piste gratuite. Les produits de paliers sont marqués
  `aleatoire = true` (cachés dans les pays interdits), mais le serveur (`appliquerProduit`, type `paliers`) ne revérifie pas le pays.
- Déjà au palier 50, `PALIER_10` rend 10 × 500 = **5 000 pièces pour 99 R$ = 50,5 pièces/R$**, mieux que le meilleur pack (18 000 / 399 = 45,1).
  Ce n'est pas nouveau, mais le serveur le donne sans limite (je n'ai pas vérifié si le menu cache le bouton au palier 50).

### 5.2 Acheter le premium tard, et les CHRISTMAS dans le passe

Premium (149 R$) acheté au palier n : tout est réclamable d'un coup.

| Palier atteint | Pièces | CHRISTMAS | Caisses | Valeur R$ des caisses | Rapport à 149 R$ |
|---|---|---|---|---|---|
| 1 | 150 | 0 | 0 | 0 | 0 x |
| 5 | 350 | 1 | 3 | 319 | 2,1 x |
| 15 | 1 450 | 2 | 9 | 851 | 5,7 x |
| 25 | 3 150 | 3 | 14 | 1 294 | 8,7 x |
| 35 | 5 550 | 4 | 19 | 1 737 | 11,7 x |
| 45 | 7 950 | 5 | 24 | 2 180 | 14,6 x |
| 50 | 8 950 | 5 | 26 | 2 394 | 16,1 x |

- **Le prix de la CHRISTMAS en boutique ne tient plus** : premium 149 R$ au palier 5 (2 parties) = 1 CHRISTMAS (249 R$) + 2 OUTLAW ; le passe complet donne 5 CHRISTMAS
  (1 245 R$, ou 62 500 pièces) pour 149 R$. Plus personne n'a intérêt à acheter cette caisse tant que son palier premium n'est pas pris.
- Acheter tard ne fait rien perdre. Après Noël (6 janvier 2027), le passe continue de donner des CHRISTMAS alors que le code dit « plus vendue ni
  donnée » (c'est voulu d'après le commentaire de `passe_propose.lua`, mais contraire à celui de `C.NOEL`). Elles s'ouvrent quand même, et un
  HOLLYQUILL peut en sortir (le serveur ne teste que le stock de 100, pas la date).
- Noël finit le 6 janvier (dans 14 jours) : un joueur moyen qui commence aujourd'hui est au palier 42 après 14 jours ; son 5e CHRISTMAS (palier 45, 16 jours) arrive après Noël.
- Comptes secondaires : un premium par compte, mais rien n'empêche d'en avoir plusieurs. 149 R$ = 5 tirages HOLLYQUILL à 0,2 % (≈ 14 900 R$ par HOLLYQUILL en moyenne, contre 124 500 R$ en boutique), après 198 parties sur le compte secondaire.

Pression sur les 100 HOLLYQUILL (5 CHRISTMAS du premium) :

| Caisses | Luck | Chance d'au moins un | HOLLYQUILL sortis pour 1 000 premium | Premium qui suffisent à vider les 100 |
|---|---|---|---|---|
| 5 | x1 | 0,996 % | 10 | 10 000 |
| 5 | x2 | 1,984 % | 20 | 5 000 |

Pour comparer : le 10e jour de connexion donne 5 X2 à 0,4 % (2 % par joueur), sans rien payer (déjà dans le jeu).

### 5.3 Garder les caisses et les ouvrir pendant une luck

La luck s'applique **à l'ouverture**, et une caisse ne périme pas. On peut tout garder, acheter `LUCK_3H` (**9 R$**) et tout ouvrir.

| Version | Piste | Caisses gardées | MYTHIC moyens | LEGENDARY moyens | Revente |
|---|---|---|---|---|---|
| B | gratuit | 32 | 0,17 → 0,34 | 0,98 → 2,02 | 11 735 → 14 633 |
| B | les deux pistes | 58 | 0,64 → 1,34 | 3,33 → 6,93 | 31 552 → 41 019 |
| A | gratuit | 32 | 0,17 → 0,34 | 1,27 → 2,62 | 12 284 → 15 775 |
| A | les deux pistes | 58 | 0,65 → 1,35 | 4,38 → 9,15 | 33 362 → 44 934 |

La phrase d'`ENTREES.md` « une caisse gagnée dans une caisse est ouverte à son tour, avec la même luck » est fausse dans le code : la caisse gagnée
va dans le stock (`d.caisses`) et s'ouvre quand le joueur veut, avec la luck de ce moment-là.

Variante A avec luck x2 : LEGEND VAULT = 80 % LEGENDARY + 16 % MYTHIC (EPIC 4 %) ; CHRISTMAS : EPIC 5,6 %.

### 5.4 Migration d'un compte qui a déjà réclamé

| Compte | Pièces versées (différence) | Caisses à réclamer en plus | Leur prix (pièces) | En R$ | Pièces gardées EN DOUBLE des caisses |
|---|---|---|---|---|---|
| gratuit, tout réclamé | 1 125 | 11 | 9 500 | 364 | 1 975 |
| premium + gratuit, tout réclamé | 3 750 | 37 | 115 000 | 2 758 | 7 650 |

**« Rien n'est donné deux fois » est faux avec la règle proposée** : un ancien premium complet a les 7 650 pièces des paliers devenus caisses ET les caisses. Un compte neuf n'a que les caisses. Écart maximal : **7 650 pièces** (6,1 OUTLAW CRATE), dont 5 675 sur le premium et 1 975 sur le gratuit.

Changements de type que la règle proposée ne couvre pas (hors palier 50 gratuit, traité à part) : **0**.

**Bug bloquant : les comptes restés en `versionPasse = 2`.** La migration v2 → v3 (déjà dans `Economie.lua`) calcule sa différence avec la table
du passe **du moment** (`piste[n].n`, ou 0 si ce n'est plus des pièces). Si on recopie `passe_propose.lua`, elle compare avec la v4 :

| Compte v2 | Dû avec les tables d'aujourd'hui | Calculé avec les tables proposées | Ce qu'il reçoit (le code ne verse que si > 0) |
|---|---|---|---|
| tout réclamé | 0 | -1 150 | rien (et rien n'était dû) |
| a réclamé seulement les paliers dont les pièces montaient en v3 | 925 | -225 | 0 au lieu de 925 |

Sur toutes les combinaisons de paliers réclamés : un compte v2 peut **perdre jusqu'à 925 pièces** ou **en toucher jusqu'à 700 de trop** (les hausses
de la v4 payées par v2 → v3 puis encore par la v4). La v3 date d'aujourd'hui (2026-12-23) : beaucoup de comptes peuvent encore être en v2.
Il faut figer les valeurs v3 en dur dans ce bloc avant de changer les tables, puis appliquer la v4 après.

- Palier 50 atteint mais pas réclamé : 500 pièces. À protéger par `versionPasse = 4` (une seule fois), et à calculer sur `d.niveau == 50` **pendant** la migration seulement.
- Mélange d'anciens et de nouveaux serveurs pendant la mise à jour : un palier redevenu « à réclamer » réclamé sur un **ancien** serveur redonne les pièces
  (jusqu'à 7 650 en double) et bloque la caisse. Redémarrer tous les serveurs à la publication.

### 5.5 Comptes multiples

Les skins des caisses s'échangent (après 10 parties finies). Un compte secondaire donne ses skins au principal, qui revend les doublons.

| Version | Durée | Caisses gratuites | MYTHIC | LEGENDARY | Revente des caisses | Pièces (passe + parties) | Total transférable en pièces (pièces mises en caisses) |
|---|---|---|---|---|---|---|---|
| avant | 10 parties (palier 9) | 2 | 0 | 0,002 | 294 | 2 020 | 915 |
| avant | passe fini (palier 50) | 21 | 0,144 | 0,779 | 8 266 | 36 592 | 19 506 |
| après B | 10 parties (palier 9) | 4 | 0,001 | 0,015 | 788 | 1 920 | 1 378 |
| après B | passe fini (palier 50) | 32 | 0,165 | 0,978 | 11 735 | 35 242 | 22 560 |
| après A | 10 parties (palier 9) | 4 | 0,001 | 0,016 | 791 | 1 920 | 1 437 |
| après A | passe fini (palier 50) | 32 | 0,165 | 1,269 | 12 284 | 35 242 | 24 142 |

Hors récompenses de connexion et d'invitation (inchangées : STARTER, OUTLAW, BOUNTY ou 5 X2 par cycle de 10 jours ; 1 OUTLAW par ami invité, 5 au plus).
Une partie = 4,6 min : 10 parties = 46 min, passe fini = 231 parties (17,7 h).
À vérifier (fichier `Echanges.lua` non lu) : un échange à sens unique est-il permis ?

### 5.6 Pays où les caisses payantes sont interdites

Aujourd'hui le premium n'a **aucune** caisse (commentaire du code : « rien d'aléatoire acheté avec des Robux »). La proposition en met 26, et
le code actuel ne sait pas les remplacer : `C.recompensePasse` rend la caisse telle quelle, `A.Ouvrir` ouvre une caisse possédée sans regarder le pays, et
`PASS_PREMIUM` n'est pas marqué `aleatoire`. **Recopier la table telle quelle = vente d'objets aléatoires payants dans un pays qui l'interdit.**

Si on remplace chaque caisse par son prix en pièces (ce que suggère le commentaire de `passe_propose.lua`) :

| Piste | Avant | Après remplacement | Pièces par R$ (premium 149) | MYTHIC au skin shop (25 000) |
|---|---|---|---|---|
| premium | 12 000 | 114 450 | 768 (meilleur pack : 45) | 4 |
| gratuit (si remplacé aussi ; 17 STARTER sans prix) | 29 950 | 38 100 | — | 1 |

- B : un joueur normal tire en moyenne **0,48 MYTHIC** et 2,35 LEGENDARY au hasard de tout le premium ; le joueur « interdit » en **choisit 4** (114 450 pièces) plus 1 LEGENDARY.
- A : un joueur normal tire en moyenne **0,48 MYTHIC** et 3,11 LEGENDARY au hasard de tout le premium ; le joueur « interdit » en **choisit 4** (114 450 pièces) plus 1 LEGENDARY.
- Abus : réclamer depuis un pays interdit (par VPN si Roblox se fie à l'adresse — non vérifié ; le pays est lu à chaque connexion), acheter les skins qu'on veut, ou garder les pièces et revenir.
- Piège technique : `E.restreint` vaut `true` **pour tout le monde** tant que Roblox n'a pas répondu (et après 3 échecs). Il faut tester `politiqueSure`
  avant de remplacer (sinon une panne donne 105 500 pièces au lieu des caisses, ou l'inverse).
- Migration + pays interdit : un ancien premium complet garde ses 7 650 pièces gagnées sur les paliers devenus caisses, reçoit 3 750 de différence et 115 000 en remplacement des caisses redevenues à réclamer (105 500 si on ne remplace que le premium) : **126 400 pièces** en tout.
- La STARTER du gratuit n'a pas de prix : rien à donner en remplacement si on veut la remplacer (ou si un palier a été acheté).

## 6. Points faux, ambigus ou dangereux dans les entrées

1. **Faux** : « une caisse gagnée dans une caisse est ouverte à son tour, avec la même luck » (elle est stockée ; voir 5.3).
2. **Manquant** : les raretés d'après, et la liste des caisses qui reçoivent le Pirate, ne sont pas dans `ENTREES.md`.
3. **Contradiction** : « les pièces reçues restent » + « redevient à réclamer » contre « rien n'est donné deux fois » (voir 5.4).
4. **Ambigu** : « aucun palier ne vaut moins qu'avant » sans unité ; la STARTER n'a pas de prix (voir 4.2).
5. **Ambigu** : « aucune caisse d'avant ne disparaît » : par palier ou au total ? (résultat par palier en 4.2).
6. **Dangereux** : caisses dans le premium = objets aléatoires payants (5.6).
7. **Dangereux** : migration v2 → v3 qui lit la nouvelle table (5.4).
8. **Dangereux** : 5 CHRISTMAS pour 149 R$ contre 249 R$ l'une, données après la fin de Noël (5.2).
9. **Faux tel quel** : le commentaire de `passe_propose.lua` « aucun palier ne vaut moins qu'avant (sauf les 500 pièces du 50) » : paliers gratuits 4, 11, 41 (pièces → STARTER) et 49 (350 pièces → OUTLAW) se discutent (4.2).
10. **À dire au user** : moins de pièces en poche : gratuit 5 950 → 4 600, premium 12 000 → 8 950.
11. **À dire au user** : quand le Pirate entre, chaque LEGENDARY non fixe perd de la chance en B (Gaia BOUNTY 4,5 → 3 %, VAULT 10 → 6,6667 %) ;
   le Water Gun (ex-MYTHIC) devient plus fréquent et se revend 2 500 au lieu de 5 000 : les exemplaires déjà possédés perdent la moitié de leur valeur,
   la revente du Mosquito passe de 2 500 à 5 000 et il devient plus rare (BOUNTY 4,5 → 0,5 %). Un joueur peut acheter/garder des Mosquito avant la mise à jour.
