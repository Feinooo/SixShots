# Sons du Sheriff LAST TRAIN : `audio/bundles/lasttrain/lasttrain_sheriff_sons.py`

Mono, 44,1 kHz, 16 bits. 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré dans les .wav finis, par le script.

- **Attaque** : trouvée à l'aveugle (le détecteur ne connaît pas les instants demandés, mêmes réglages partout) ; on prend la plus proche.
- **Durée** : début / sommet / fin de l'énergie dans sa bande (16 dB sous son sommet), cherchés à 40 ms autour de la fenêtre demandée.
- **Sonie** : pondération K de la norme BS.1770, sans porte. s400 = les 400 premières ms ; 100 ms, 400 ms = la plus forte fenêtre.
- **Petite enceinte** : la plus forte fenêtre de 100 ms quand on retire tout ce qui est sous 220 Hz.
- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.

**Moments** : 79 attaques sur 79 à ±10 ms, pire écart 2 ms (SL_Vide, un souffle maigre, la fonte vide). Un instant tiré au hasard tomberait juste dans 13 % des cas.

**Vapeur** : 56 bouffées et jets posés, le plus long dure 0.160 s (SL_Kill_3 ; 30 dB sous son sommet, avant l'écho). Aucun chuintement tenu.

## Niveaux

| Fichier | Durée | Crête | RMS | RMS 150 ms | Sonie | s400 | 100 ms | 400 ms | Petite enceinte | < 200 Hz | > 8 kHz | Pas couverts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `SL_Tir_Couche` | 0.60 s | -8.0 | -24.9 | -18.9 | -25.3 | -23.5 | -17.6 | -23.5 | -18.6 | 24 % | 0.01 % | 0.04 s |
| `SL_Tir_Meca` | 0.20 s | -1.0 | -18.3 | -17.1 | -18.4 | -18.4 | -17.3 | -18.4 | -18.8 | 22 % | 0.01 % | 0.03 s |
| `SL_Vide` | 0.32 s | -3.3 | -23.5 | -20.2 | -22.7 | -22.7 | -17.7 | -22.7 | -17.8 | 4 % | 0.02 % | 0.00 s |
| `SL_Sortie` | 0.85 s | -1.5 | -19.3 | -33.3 | -20.1 | -28.4 | -11.5 | -16.9 | -13.6 | 41 % | 0.01 % | 0.09 s |
| `SL_Recharge` | 2.00 s | -2.6 | -22.8 | -25.8 | -23.0 | -28.6 | -14.3 | -18.0 | -16.1 | 25 % | 0.01 % | 0.06 s |
| `SL_Inspect` | 4.80 s | -1.5 | -19.5 | -34.0 | -19.6 | -32.3 | -11.3 | -14.0 | -12.9 | 18 % | 0.01 % | 0.09 s |
| `SL_Attente_Soupape` | 1.80 s | -2.5 | -23.6 | -99.0 | -22.4 | -36.7 | -11.3 | -16.2 | -11.3 | 7 % | 0.04 % | 0.04 s |
| `SL_Attente_Gare` | 2.40 s | -2.5 | -21.5 | -99.0 | -21.8 | -99.0 | -12.1 | -14.9 | -12.1 | 2 % | 0.00 % | 0.07 s |
| `SL_Kill_1` | 0.50 s | -1.0 | -15.1 | -10.0 | -15.2 | -14.2 | -8.6 | -14.2 | -9.3 | 19 % | 0.01 % | 0.08 s |
| `SL_Kill_2` | 0.60 s | -1.0 | -14.0 | -9.0 | -13.9 | -12.1 | -8.5 | -12.1 | -8.6 | 19 % | 0.01 % | 0.10 s |
| `SL_Kill_3` | 0.70 s | -1.0 | -13.7 | -9.3 | -13.3 | -10.9 | -8.1 | -10.9 | -8.2 | 17 % | 0.01 % | 0.08 s |
| `SL_Kill_4` | 0.90 s | -1.0 | -13.9 | -8.8 | -13.4 | -9.9 | -8.0 | -9.9 | -8.2 | 17 % | 0.03 % | 0.07 s |
| `SL_Kill_5` | 1.80 s | -1.0 | -13.5 | -13.1 | -13.7 | -10.5 | -6.7 | -8.5 | -8.0 | 14 % | 0.01 % | 0.15 s |
| `SL_Finisher` | 2.30 s | -1.0 | -18.0 | -30.8 | -18.3 | -19.4 | -9.6 | -13.8 | -12.4 | 32 % | 0.02 % | 0.26 s |
| `SL_Finisher_Special` | 3.90 s | -1.0 | -17.4 | -30.6 | -17.7 | -27.6 | -10.3 | -12.0 | -10.7 | 14 % | 0.00 % | 1.04 s |

« Pas couverts » : plus longue durée d'affilée où 100-500 Hz dépasse -24 dBFS (limite du contrat : 0,6 s hors finisher).

## La série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| RMS | -15.1 | -14.0 | -13.7 | -13.9 | -13.5 |
| sonie s400 | -14.2 | -12.1 | -10.9 | -9.9 | -10.5 |
| sonie, 100 ms les plus fortes | -8.6 | -8.5 | -8.1 | -8.0 | -6.7 |
| sonie, 400 ms les plus fortes | -14.2 | -12.1 | -10.9 | -9.9 | -8.5 |
| énergie totale (pondérée K) | -18.2 | -16.1 | -14.8 | -13.9 | -11.2 |
| centre du spectre (Hz) | 799 | 881 | 999 | 1054 | 745 |
| Reckoning : s400 / 400 ms | -13.7 / -13.7 | -12.1 / -12.1 | -10.9 / -10.9 | -10.8 / -9.9 | -9.2 / -7.8 |
| Pirate : s400 / 400 ms | -12.3 / -12.3 | -11.4 / -11.4 | -10.4 / -10.4 | -9.6 / -9.6 | -9.8 / -8.6 |
| Mosquito : s400 / 400 ms | -14.1 / -14.1 | -12.6 / -12.6 | -11.3 / -11.3 | -10.7 / -10.7 | -9.5 / -9.5 |

## Pour caler et équilibrer

- **Tir** : détonation, `SL_Tir_Couche` et `SL_Tir_Meca` au même instant. La couche est déjà 8 dB sous une détonation normalisée : même Volume que la détonation.
- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).
- **Tout le reste** : même Volume que les mêmes rôles du Reckoning et du Pirate.
- Instants secondaires, pour caler bielles et fumée : plein régime de l'inspection 1.695 1.803 1.905 2.001 2.091 ; bouffées de la locomotive de NIGHT EXPRESS 1.100 1.250 1.389 1.519 1.640 1.752 1.856 1.953 2.044 2.128 2.206 2.284 2.362 2.440 2.518 2.596 2.674 2.752 2.830 2.908 2.986.

## SL_Tir_Couche.wav

Se pose SOUS la détonation : la fonte encaisse (120 Hz et 640 Hz), un « tchouf » très court, une petite queue grave.

- RMS des 150 premières ms : **-18.9** (visé -18.9). Références : Reckoning -18.9 ; Pirate -18.9 ; Mosquito -18.9. Centre du spectre 633 Hz.
- fonte et « tchouf » (poser la détonation ici) : demandé 0.000 -> **0.000** s (+0 ms)

## SL_Tir_Meca.wav

Le levier de régulateur s'abat, les bielles font un quart de tour (0,046 et 0,078), le levier se réarme.

- RMS des 150 premières ms : **-17.1** (visé -17.1). Références : Reckoning -17.1 ; Pirate -17.1 ; Mosquito -17.1. Centre du spectre 735 Hz.
- le levier s'abat : demandé 0.000 -> **0.000** s (+0 ms)
- levier armé : demandé 0.120 -> **0.120** s (-0 ms)

## SL_Vide.wav

Le levier claque à sec ; il n'y a plus de pression : un souffle maigre.

- RMS des 150 premières ms : **-20.2** (visé -20.2). Références : Reckoning -20.2 ; Pirate -20.2 ; Mosquito -20.2. Centre du spectre 1203 Hz.
- clic sec : demandé 0.000 -> **0.000** s (+0 ms)
- un souffle maigre, la fonte vide : demandé 0.060 -> **0.062** s (+2 ms)

## SL_Sortie.wav

Les roues cliquettent et arrivent, CHOC de fonte, bouffée, frein, levier armé, les roues s'arrêtent.

- sonie : **-20.1** (visé -20.1). Références : Reckoning -20.1 ; Pirate -20.3 ; Mosquito -20.1. Centre du spectre 462 Hz.
- roues lancées (8 rayons) : demandé 0.05 -> 0.38 s ; mesuré 0.14 -> 0.42 s, sommet à 0.41
- calée en main : CHOC de fonte : demandé 0.400 -> **0.399** s (-1 ms)
- bouffée (20 ms après le choc, qui la couvre) : posé à 0.420 s, pas mesurable à part
- frein doux : demandé 0.50 -> 0.66 s ; mesuré 0.46 -> 0.67 s, sommet à 0.60
- levier armé : demandé 0.588 -> **0.588** s (+0 ms)
- les roues s'arrêtent : demandé 0.660 -> **0.660** s (-0 ms)

## SL_Recharge.wav

Loquet et charnière, six douilles lourdes sur la tôle, six pelletées (la fonte répond ré mi fa dièse la si ré, le feu grandit), la porte CLAQUE et coupe le feu net, deux « tchouf », levier.

- sonie : **-23.0** (visé -23.0). Références : Reckoning -22.9 ; Pirate -23.1 ; Mosquito -23.0. Centre du spectre 709 Hz.
- loquet, le barillet bascule : demandé 0.100 -> **0.100** s (+0 ms)
- douille 1 : demandé 0.360 -> **0.360** s (-0 ms)
- douille 2 : demandé 0.404 -> **0.404** s (+0 ms)
- douille 3 : demandé 0.452 -> **0.452** s (-0 ms)
- douille 4 : demandé 0.497 -> **0.497** s (-0 ms)
- douille 5 : demandé 0.551 -> **0.551** s (-0 ms)
- douille 6 : demandé 0.600 -> **0.600** s (-0 ms)
- pelletée 1 : demandé 0.800 -> **0.800** s (+0 ms)
- pelletée 2 : demandé 0.900 -> **0.900** s (+0 ms)
- pelletée 3 : demandé 1.000 -> **1.000** s (-0 ms)
- pelletée 4 : demandé 1.100 -> **1.100** s (-0 ms)
- pelletée 5 : demandé 1.200 -> **1.200** s (+0 ms)
- pelletée 6 : demandé 1.300 -> **1.300** s (-0 ms)
- CLAC de la porte du foyer : demandé 1.360 -> **1.359** s (-1 ms)
- tchouf 1 : demandé 1.420 -> **1.422** s (+2 ms)
- tchouf 2 : demandé 1.600 -> **1.600** s (-0 ms)
- levier armé : demandé 1.800 -> **1.800** s (+0 ms)

## SL_Inspect.wav

On lève, les rails s'allument, cinq « tchouf » qui se serrent, plein régime à quatre temps, frein, le tour, la paume, le levier, le jet, calée.

- sonie : **-19.6** (visé -19.6). Références : Reckoning -19.4 ; Pirate -19.3 ; Mosquito -19.3. Centre du spectre 750 Hz.
- on lève (sommet du souffle) : demandé 0.200 -> **0.199** s (-1 ms)
- les rails s'allument : demandé 0.500 -> **0.500** s (-0 ms)
- tchouf 1 : demandé 0.700 -> **0.702** s (+2 ms)
- tchouf 2 : demandé 1.000 -> **1.001** s (+1 ms)
- tchouf 3 : demandé 1.240 -> **1.241** s (+1 ms)
- tchouf 4 : demandé 1.420 -> **1.421** s (+1 ms)
- tchouf 5 : demandé 1.570 -> **1.571** s (+1 ms)
- plein régime : demandé 1.57 -> 2.20 s ; mesuré 1.56 -> 2.24 s, sommet à 1.58
- le frein mord : demandé 2.200 -> **2.200** s (+0 ms)
- les roues s'arrêtent : demandé 2.600 -> **2.600** s (-0 ms)
- souffle du tour : demandé 2.80 -> 3.40 s ; mesuré 2.83 -> 3.44 s, sommet à 3.41
- dans la paume : demandé 3.400 -> **3.400** s (-0 ms)
- levier : demandé 3.650 -> **3.650** s (+0 ms)
- jet de vapeur : demandé 3.700 -> **3.700** s (+0 ms)
- CALÉE : demandé 4.350 -> **4.349** s (-0 ms)

## SL_Attente_Soupape.wav

La fonte se dilate (tic... tic.. tic.tic), l'acier chante à peine, PSCHIT de 0,18 s, tout retombe.

- sonie : **-22.4** (visé -22.4). Références : Reckoning -20.4 ; Pirate -21.0 ; Mosquito -21.1. Centre du spectre 1482 Hz.
- la pression monte : demandé 0.30 -> 0.90 s ; mesuré 0.30 -> 0.94 s, sommet à 0.91
- PSCHIT : demandé 0.900 -> **0.900** s (-0 ms)
- tout retombe : demandé 1.150 -> **1.149** s (-0 ms)

## SL_Attente_Gare.wav

Un « pouf » très doux, une cloche au fond de la vallée, deux crans de roue (en arrière, en avant).

- sonie : **-21.8** (visé -21.8). Références : Reckoning -20.3 ; Pirate -21.3 ; Mosquito -21.2. Centre du spectre 766 Hz.
- le rond de vapeur sort : demandé 0.400 -> **0.401** s (+1 ms)
- cloche de gare, loin : demandé 0.450 -> **0.452** s (+2 ms)
- cran de roue 1 : demandé 1.200 -> **1.200** s (-0 ms)
- cran de roue 2 : demandé 1.550 -> **1.550** s (-0 ms)

## SL_Kill_1.wav

Un coup de fonte, une bouffée, la bielle tinte (ré).

- s400 : **-14.2** (visé -14.2). Références : Reckoning -13.7 ; Pirate -12.3 ; Mosquito -14.1. Centre du spectre 799 Hz.
- tchouf : demandé 0.000 -> **0.000** s (+0 ms)

## SL_Kill_2.wav

Deux bouffées qui montent (ré, fa dièse).

- s400 : **-12.1** (visé -12.1). Références : Reckoning -12.1 ; Pirate -11.4 ; Mosquito -12.6. Centre du spectre 881 Hz.
- tchouf 1 : demandé 0.000 -> **0.000** s (+0 ms)
- tchouf 2 : demandé 0.115 -> **0.115** s (+0 ms)

## SL_Kill_3.wav

Trois bouffées qui montent (ré, fa dièse, la).

- s400 : **-10.9** (visé -10.9). Références : Reckoning -10.9 ; Pirate -10.4 ; Mosquito -11.3. Centre du spectre 999 Hz.
- tchouf 1 : demandé 0.000 -> **0.000** s (+0 ms)
- tchouf 2 : demandé 0.110 -> **0.110** s (-0 ms)
- tchouf 3 : demandé 0.205 -> **0.205** s (+0 ms)

## SL_Kill_4.wav

Quatre bouffées qui montent (ré, fa dièse, la, ré).

- s400 : **-9.9** (visé -9.9). Références : Reckoning -10.8 ; Pirate -9.6 ; Mosquito -10.7. Centre du spectre 1054 Hz.
- tchouf 1 : demandé 0.000 -> **0.000** s (+0 ms)
- tchouf 2 : demandé 0.105 -> **0.105** s (-0 ms)
- tchouf 3 : demandé 0.195 -> **0.195** s (-0 ms)
- tchouf 4 : demandé 0.270 -> **0.270** s (+0 ms)

## SL_Kill_5.wav

Les quatre, d'un trait, LE COUP DE FONTE, et le sifflet, court, tout près.

- sonie, 400 ms les plus fortes : **-8.5** (visé -8.5). Références : Reckoning -7.8 ; Pirate -8.6 ; Mosquito -9.5. Centre du spectre 745 Hz.
- tchouf 1 : demandé 0.000 -> **0.000** s (+0 ms)
- tchouf 2 : demandé 0.090 -> **0.090** s (-0 ms)
- tchouf 3 : demandé 0.168 -> **0.168** s (+0 ms)
- tchouf 4 : demandé 0.234 -> **0.234** s (+0 ms)
- LE COUP DE FONTE : demandé 0.310 -> **0.310** s (-0 ms)
- sifflet : la vapeur part à 0.350 s ; sa note est là (6 dB sous son plein) à **0.446** s

## SL_Finisher.wav

ONE WAY TICKET : le distributeur s'arme, trois « tac » qui montent, le coup de tampon, un silence, le ressort, CLAC, confettis, cloche, un train passe sans qu'on le voie.

- sonie : **-18.3** (visé -18.3). Références : Reckoning -18.1 ; Pirate -18.3 ; Mosquito -18.4. Centre du spectre 642 Hz.
- tac du distributeur 1 : demandé 0.180 -> **0.180** s (-0 ms)
- tac du distributeur 2 : demandé 0.320 -> **0.320** s (-0 ms)
- tac du distributeur 3 : demandé 0.460 -> **0.460** s (+0 ms)
- COUP DE TAMPON : demandé 0.620 -> **0.620** s (-0 ms)
- le ressort de la pince se bande : demandé 1.05 -> 1.20 s ; mesuré 1.05 -> 1.20 s, sommet à 1.16
- CLAC de la pince : demandé 1.250 -> **1.250** s (-0 ms)
- confettis (dans la queue du CLAC) : posé à 1.280 s, pas mesurable à part
- cloche de gare : demandé 1.400 -> **1.401** s (+1 ms)
- le train invisible : demandé 1.45 -> 1.95 s ; mesuré 1.41 -> 1.99 s, sommet à 1.69

## SL_Finisher_Special.wav

NIGHT EXPRESS : douze traverses montent deux octaves pendant que les rails chantent, le sifflet loin puis plus près, la locomotive tourne deux fois, ding ding, elle s'affine vers le ciel, silence, l'étoile.

- sonie : **-17.7** (visé -17.7). Références : Reckoning -17.2 ; Mosquito -17.6. Centre du spectre 653 Hz.
- traverse 1 : demandé 0.250 -> **0.250** s (-0 ms)
- traverse 2 : demandé 0.323 -> **0.323** s (+0 ms)
- traverse 3 : demandé 0.391 -> **0.391** s (-0 ms)
- traverse 4 : demandé 0.456 -> **0.457** s (+1 ms)
- traverse 5 : demandé 0.520 -> **0.521** s (+1 ms)
- traverse 6 : demandé 0.584 -> **0.584** s (-0 ms)
- traverse 7 : demandé 0.646 -> **0.646** s (-0 ms)
- traverse 8 : demandé 0.708 -> **0.708** s (-0 ms)
- traverse 9 : demandé 0.769 -> **0.769** s (+0 ms)
- traverse 10 : demandé 0.830 -> **0.830** s (+0 ms)
- traverse 11 : demandé 0.890 -> **0.890** s (+0 ms)
- traverse 12 : demandé 0.950 -> **0.951** s (+1 ms)
- sifflet : la vapeur part 1 à 0.900 s ; sa note est là (6 dB sous son plein) à **0.962** s
- sifflet : la vapeur part 2 à 1.110 s ; sa note est là (6 dB sous son plein) à **1.166** s
- elle monte en tournant : demandé 1.10 -> 2.00 s ; mesuré 1.06 -> 2.04 s, sommet à 1.65
- ding 1 : demandé 2.000 -> **2.000** s (-0 ms)
- ding 2 : demandé 2.120 -> **2.122** s (+2 ms)
- elle s'éloigne : demandé 2.00 -> 3.10 s ; mesuré 1.96 -> 2.66 s, sommet à 2.05
- L'ÉTOILE : demandé 3.150 -> **3.151** s (+1 ms)
