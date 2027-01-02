# Sons de BLACKTHORN (couteau KT_, Sheriff ST_) : `audio/skins_v3/blackthorn/blackthorn_sons.py`

Mono, 44,1 kHz, 16 bits, 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré, par le script, dans les .wav finis.

- **Sonie** : pondération K de la norme BS.1770, sans porte. m100, m400 = la plus forte fenêtre de 100 ou 400 ms.
- **Mesuré** : attaque trouvée par un détecteur qui ne connaît pas les instants demandés (mêmes réglages partout), la plus proche ; pour un souffle, le sommet de son enveloppe.
- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS. **Raie** : la plus longue durée où une seule note domine tout le reste de 10 dB (le test
  « casserole »). **Acuité** : 1 rond, 2 clair, 3 perçant.
- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.

**Moments** : 104 attaques sur 105 à ±10 ms, pire écart 17 ms (KT_Kill_1, ting) ; 14 sommets de souffle sur 18 à ±20 ms. Un instant tiré au hasard tomberait juste dans 18 % des cas.
- Pas retrouvé seul : `KT_Kill_1`, ting à 0.265 s.

## Niveaux

| Fichier | Durée | Crête | Sonie | m100 | m400 | Centre | < 200 Hz | 2,5-5 kHz | > 8 kHz | Pas | Raie | Acuité | Volume conseillé |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KT_Sortie` | 0.72 s | -1.5 | -20.7 | -14.1 | -18.3 | 771 Hz | 32 % | 5 % | 0.0 % | 0.07 s | 0.00 s | 0.92 | **0.72** |
| `KT_Inspect` | 3.02 s | -1.5 | -24.4 | -15.0 | -18.5 | 808 Hz | 24 % | 3 % | 0.0 % | 0.06 s | 0.00 s | 0.89 | **0.67** |
| `KT_Attente_A` | 1.20 s | -1.5 | -23.6 | -14.8 | -19.1 | 804 Hz | 21 % | 2 % | 0.0 % | 0.06 s | 0.00 s | 0.92 | **0.22** |
| `KT_Attente_B` | 1.30 s | -1.5 | -29.0 | -23.1 | -24.9 | 1533 Hz | 11 % | 16 % | 0.1 % | 0.00 s | 0.00 s | 1.16 | **0.57** |
| `KT_Coupe` | 0.46 s | -1.5 | -19.9 | -15.2 | -19.3 | 748 Hz | 28 % | 3 % | 0.0 % | 0.07 s | 0.00 s | 0.91 | **0.82** |
| `KT_Swish_1` | 0.34 s | -3.0 | -21.0 | -15.7 | -21.7 | 903 Hz | 0 % | 1 % | 0.5 % | 0.05 s | 0.00 s | 1.69 | **0.66** |
| `KT_Swish_2` | 0.34 s | -3.0 | -19.1 | -13.9 | -19.8 | 618 Hz | 7 % | 1 % | 0.2 % | 0.11 s | 0.00 s | 1.35 | **0.53** |
| `KT_Prise` | 0.22 s | -1.5 | -17.5 | -14.0 | -20.1 | 602 Hz | 39 % | 2 % | 0.0 % | 0.04 s | 0.00 s | 0.96 | **0.45** |
| `KT_Tour` | 0.42 s | -1.5 | -17.8 | -13.6 | -17.6 | 734 Hz | 17 % | 2 % | 0.0 % | 0.07 s | 0.00 s | 0.93 | **0.43** |
| `KT_Dents` | 0.30 s | -1.5 | -22.5 | -19.9 | -23.8 | 1773 Hz | 3 % | 20 % | 0.2 % | 0.00 s | 0.00 s | 1.58 | **0.44** |
| `KT_Kill_1` | 0.55 s | -5.3 | -19.5 | -12.6 | -18.1 | 662 Hz | 8 % | 1 % | 0.0 % | 0.05 s | 0.08 s | 0.83 | **0.85** |
| `KT_Kill_2` | 0.62 s | -4.0 | -18.8 | -13.7 | -16.9 | 1148 Hz | 13 % | 7 % | 0.0 % | 0.06 s | 0.00 s | 0.96 | **0.85** |
| `KT_Kill_3` | 0.75 s | -5.0 | -18.6 | -12.4 | -15.9 | 999 Hz | 15 % | 6 % | 0.0 % | 0.11 s | 0.00 s | 0.95 | **0.85** |
| `KT_Kill_4` | 0.85 s | -5.0 | -18.4 | -13.0 | -15.2 | 1282 Hz | 13 % | 10 % | 0.0 % | 0.11 s | 0.00 s | 0.99 | **0.85** |
| `KT_Kill_5` | 1.30 s | -5.0 | -19.0 | -13.0 | -14.6 | 1210 Hz | 14 % | 9 % | 0.0 % | 0.11 s | 0.00 s | 1.05 | **0.85** |
| `KT_Finisher` | 1.60 s | -5.0 | -18.9 | -11.8 | -14.0 | 574 Hz | 33 % | 1 % | 0.0 % | 0.24 s | 0.00 s | 0.84 | **1.00** |
| `ST_Tir_Meca` | 0.20 s | -2.7 | -19.1 | -16.7 | -22.1 | 930 Hz | 22 % | 8 % | 0.0 % | 0.04 s | 0.00 s | 0.95 | **1.00** |
| `ST_Vide` | 0.32 s | -3.0 | -23.0 | -18.1 | -23.9 | 788 Hz | 34 % | 7 % | 0.0 % | 0.03 s | 0.00 s | 0.79 | **0.60** |
| `ST_Sortie` | 0.66 s | -1.5 | -19.4 | -14.8 | -17.2 | 778 Hz | 30 % | 7 % | 0.0 % | 0.07 s | 0.00 s | 0.98 | **0.95** |
| `ST_Inspect` | 2.80 s | -1.5 | -23.9 | -14.8 | -18.7 | 787 Hz | 26 % | 4 % | 0.0 % | 0.07 s | 0.00 s | 1.00 | **0.95** |
| `ST_Attente_A` | 1.20 s | -3.0 | -21.4 | -14.6 | -17.0 | 812 Hz | 30 % | 4 % | 0.0 % | 0.07 s | 0.00 s | 1.35 | **0.75** |
| `ST_Attente_B` | 1.20 s | -2.0 | -22.7 | -14.4 | -19.2 | 1122 Hz | 19 % | 9 % | 0.0 % | 0.07 s | 0.00 s | 1.13 | **1.00** |
| `ST_Recharge` | 2.00 s | -2.3 | -23.0 | -16.0 | -18.1 | 783 Hz | 27 % | 4 % | 0.0 % | 0.07 s | 0.00 s | 0.87 | **1.00** |
| `ST_Kill_1` | 0.60 s | -1.8 | -15.6 | -9.1 | -13.9 | 595 Hz | 29 % | 2 % | 0.0 % | 0.07 s | 0.13 s | 0.84 | **1.25** |
| `ST_Kill_2` | 0.68 s | -1.6 | -15.0 | -9.1 | -12.7 | 757 Hz | 26 % | 3 % | 0.0 % | 0.06 s | 0.06 s | 0.87 | **1.25** |
| `ST_Kill_3` | 0.80 s | -1.6 | -14.8 | -9.3 | -11.8 | 868 Hz | 29 % | 4 % | 0.0 % | 0.12 s | 0.07 s | 0.86 | **1.25** |
| `ST_Kill_4` | 0.95 s | -3.1 | -15.0 | -9.2 | -11.4 | 953 Hz | 23 % | 5 % | 0.0 % | 0.11 s | 0.10 s | 1.12 | **1.25** |
| `ST_Kill_5` | 1.40 s | -2.9 | -14.8 | -9.7 | -10.4 | 918 Hz | 29 % | 5 % | 0.0 % | 0.11 s | 0.00 s | 1.15 | **1.25** |
| `ST_Finisher` | 1.70 s | -4.5 | -18.1 | -11.6 | -13.4 | 595 Hz | 12 % | 0 % | 0.0 % | 0.47 s | 0.00 s | 0.96 | **0.85** |

## Ce qu'il faut brancher

| Fichier | Rôle | Durée | Volume (réglage 0,8 du jeu compté à part) | Lancement |
|---|---|---|---|---|
| `KT_Sortie.wav` | La main se retourne, la lame jaillit, CALE : elle est bloquée dans le poing. | 0.72 s | **0.72** | 0,000 s du geste |
| `KT_Inspect.wav` | Il bascule en prise inversée, CALE ; la main glisse, une lumière sur le fil ; un tour, CALE. | 3.02 s | **0.67** | 0,000 s du geste |
| `KT_Attente_A.wav` | La lame tourne dans la paume et se recale. | 1.20 s | **0.22** | 0,000 s du geste |
| `KT_Attente_B.wav` | Le pouce teste les dents, une par une. | 1.30 s | **0.57** | 0,000 s du geste |
| `KT_Coupe.wav` | La coupe après un coup : la lame jaillit, elle est bloquée dans le poing. | 0.46 s | **0.82** | 0,340 s après le clic, par-dessus la fin de KT_Swish_1 |
| `KT_Swish_1.wav` | Premier coup : lourd et rond, les dents du dos hachent l'air. | 0.34 s | **0.66** | 0,030 s du coup 1 |
| `KT_Swish_2.wav` | L'estoc : plus grave, et le poing s'arrête sec. | 0.34 s | **0.53** | 0,050 s du coup 2 |
| `KT_Prise.wav` | Isolé : la main se referme sur le manche. | 0.22 s | **0.45** | au contact (facultatif : aucun geste ne s'en sert) |
| `KT_Tour.wav` | Isolé : un tour dans la paume, et la main se referme. | 0.42 s | **0.43** | au contact (facultatif : aucun geste ne s'en sert) |
| `KT_Dents.wav` | Isolé : le pouce sur cinq dents. | 0.30 s | **0.44** | au contact (facultatif : aucun geste ne s'en sert) |
| `KT_Kill_1.wav` | Un coup de marteau (ré), le biseau touche la meule. | 0.55 s | **0.85** | 0,000 s du kill, avec le son de kill commun |
| `KT_Kill_2.wav` | Une note plus haut (fa), la meule plus longtemps. | 0.62 s | **0.85** | 0,000 s du kill, avec le son de kill commun |
| `KT_Kill_3.wav` | Deux coups (ré, sol), la meule. | 0.75 s | **0.85** | 0,000 s du kill, avec le son de kill commun |
| `KT_Kill_4.wav` | Deux coups (fa, la), une longue gerbe. | 0.85 s | **0.85** | 0,000 s du kill, avec le son de kill commun |
| `KT_Kill_5.wav` | Trois coups (ré, la, ré), la meule d'un bout à l'autre du biseau, et la forge s'allume. | 1.30 s | **0.85** | 0,000 s du kill, avec le son de kill commun |
| `KT_Finisher.wav` | PLANTED : il tombe du ciel, se plante, pouf de poussière et de copeaux, la lame vibre, il s'enfonce. | 1.60 s | **1.00** | 0,000 s du finisher PLANTED |
| `ST_Tir_Meca.wav` | Le chien s'abat, le barillet indexe, la baïonnette retombe (très bas) ; le chien se réarme. | 0.20 s | **1.00** | 0,000 s du tir |
| `ST_Vide.wav` | Un clic sec, la baïonnette frémit pour rien. | 0.32 s | **0.60** | 0,000 s du clic à vide |
| `ST_Sortie.wav` | La baïonnette claque ouverte, CALE, elle se recouche, le chien. | 0.66 s | **0.95** | 0,000 s du geste |
| `ST_Inspect.wav` | La baïonnette claque, une lumière sur le canon, une sur son fil, six crans du barillet, elle se recouche, CALE. | 2.80 s | **0.95** | 0,000 s du geste |
| `ST_Attente_A.wav` | Un tour autour de l'index, la baïonnette claque, CALE, elle se recouche. | 1.20 s | **0.75** | 0,000 s du geste |
| `ST_Attente_B.wav` | Quatre crans de cliquet, une lumière, la baïonnette se recouche. | 1.20 s | **1.00** | 0,000 s du geste |
| `ST_Recharge.wav` | Loquet, six douilles, six cartouches, FERMÉ, la baïonnette claque et se recouche, le chien. | 2.00 s | **1.00** | 0,000 s de la recharge |
| `ST_Kill_1.wav` | Un coup sourd (bois, acier, ré), la meule, la baïonnette se recouche : clac. | 0.60 s | **1.25** | 0,000 s du kill |
| `ST_Kill_2.wav` | Une note plus haut, la meule plus longtemps, clac. | 0.68 s | **1.25** | 0,000 s du kill |
| `ST_Kill_3.wav` | Deux coups, la meule, clac. | 0.80 s | **1.25** | 0,000 s du kill |
| `ST_Kill_4.wav` | Deux coups, une longue gerbe, clac. | 0.95 s | **1.25** | 0,000 s du kill |
| `ST_Kill_5.wav` | Trois coups, tout le biseau sur la meule, il rougit, la baïonnette claque. | 1.40 s | **1.25** | 0,000 s du kill |
| `ST_Finisher.wav` | ROPED IN : la corde part, quatre tours de corde, le noeud claque, la toupie, pop, les boucles vides retombent. | 1.70 s | **0.85** | 0,000 s du finisher ROPED IN |

## Couteau : la signature par-dessus le son de kill commun (volume 0.85 pour les cinq, réglage 0,8)

| Rang | Sonie du kill commun (400 ms) | Sonie de la signature | Écart | Crête de la somme | Le dernier coup de marteau ressort de |
|---|---|---|---|---|---|
| 1 | -12.0 | -21.4 | -9.4 dB | 0.6 | 49 dB |
| 2 | -12.0 | -20.2 | -8.2 dB | 0.6 | 44 dB |
| 3 | -12.0 | -19.2 | -7.2 dB | 0.6 | 45 dB |
| 4 | -12.0 | -18.5 | -6.5 dB | 0.6 | 43 dB |
| 5 | -12.0 | -17.9 | -5.9 dB | 0.6 | 15 dB |

## Sheriff : la série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| sonie des 400 premières ms | -13.9 | -12.7 | -11.8 | -11.4 | -10.4 |
| 400 ms les plus fortes | -13.9 | -12.7 | -11.8 | -11.4 | -10.4 |
| énergie totale | -17.9 | -16.6 | -15.7 | -15.3 | -13.4 |
| centre du spectre (Hz) | 595 | 757 | 868 | 953 | 918 |

## Kill et finisher ensemble, aux volumes conseillés (réglage 0,8) : crête en dBFS

| Rang | `ST_Kill` + `ST_Finisher` | `KT_Kill` + `KT_Finisher` | les mêmes + le kill commun du couteau | dont après 0,12 s |
|---|---|---|---|---|
| 1 | -1.0 (à 0.000 s) | -3.9 | 0.6 (à 0.052 s) | 0.6 |
| 2 | -1.2 (à 0.002 s) | -3.1 | 0.6 (à 0.052 s) | -0.2 |
| 3 | -0.7 (à 0.266 s) | -2.8 | 0.6 (à 0.223 s) | 0.6 |
| 4 | -0.3 (à 0.353 s) | -2.6 | 0.6 (à 0.052 s) | -0.0 |
| 5 | -0.3 (à 0.354 s) | -2.4 | 0.6 (à 0.052 s) | 0.4 |

Le kill commun du couteau (déjà dans le jeu, volume 1,5) fait 0.6 dBFS de crête à lui tout seul, à 0,050 s.

## Pour brancher

- **Un fichier par geste, lancé à 0,000 s** du geste, du kill ou du finisher ; seuls les deux souffles partent plus tard (tableau du haut).
- **Finishers** : `VOLUME` = 1.00 pour `KT_Finisher`, 0.85 pour `ST_Finisher` (les deux modules ont 1.15). Plus fort, la somme avec le kill dépasse 0 dB.
- **Attente B du Sheriff** : `attenteB` = 1.00 dans la table VOL (le module a 0.70) : ce sont quatre petits crans, ils se perdraient.
- **Kills du Sheriff** : le coup de la balle est DANS `ST_Kill_n`. `ST_Finisher` ne le refait pas : un finisher joué sans son kill commencerait presque en silence.
- **Étincelles de la série** (secondes après le kill). Couteau : elles peuvent partir tout de suite, le son de la meule finit avec elles (0,24 à 0,55 s) ; le marteau tombe à 0,140 (puis 0,195 dès le rang 3, et 0,270 au 5), la gerbe suit la zone « meule » de chaque rang. Sheriff : la meule part dès 0,015
  aux rangs 1 et 2, à 0,090 aux 3 et 4, à 0,160 au 5, et finit juste avant le clac de la baïonnette qui se recouche (0,20 / 0,24 / 0,29 / 0,35 / 0,42). Les instants exacts sont plus bas et dans contacts.json.
- **Tir** : `../tir/Tir_Blackthorn.wav`, avec `../tir/reglages_tir.json`. `ST_Tir_Meca` passe par-dessus, comme pour les autres Sheriffs.

## Moments

### KT_Sortie

La main se retourne, la lame jaillit, CALE : elle est bloquée dans le poing.

- air1 (souffle, sommet) : 0.067 -> **0.061** s
- paume : 0.205 -> **0.205** s (-0 ms)
- air2 (souffle, sommet) : 0.290 -> **0.316** s
- lame : 0.307 -> **0.307** s (-0 ms)
- CALE : 0.390 -> **0.390** s (-0 ms)
- pose : 0.600 -> **0.600** s (+0 ms)

### KT_Inspect

Il bascule en prise inversée, CALE ; la main glisse, une lumière sur le fil ; un tour, CALE.

- air1 (souffle, sommet) : 0.235 -> **0.223** s
- tour1 : 0.20 à 0.45 s -> 0.15 à 0.43, sommet 0.35
- paume1 : 0.597 -> **0.597** s (+0 ms)
- CALE1 : 0.744 -> **0.744** s (-0 ms)
- pose1 : 1.195 -> **1.194** s (-1 ms)
- glisse : 1.51 à 1.94 s -> 1.55 à 1.99, sommet 1.66
- fil : posé à 1.864 s (sous plus fort que lui)
- paume2 : 2.298 -> **2.297** s (-1 ms)
- tour2 : 2.40 à 2.71 s -> 2.47 à 2.68, sommet 2.56
- air2 (souffle, sommet) : 2.587 -> **2.594** s
- CALE2 : 2.806 -> **2.807** s (+1 ms)
- pose2 : 2.900 -> **2.900** s (-0 ms)

### KT_Attente_A

La lame tourne dans la paume et se recale.

- poignet (souffle, sommet) : 0.180 -> **0.171** s
- tour : 0.20 à 0.66 s -> 0.36 à 0.71, sommet 0.69
- CALE : 0.680 -> **0.680** s (+0 ms)

### KT_Attente_B

Le pouce teste les dents, une par une.

- pose1 : 0.280 -> **0.280** s (-0 ms)
- dent1 : 0.400 -> **0.400** s (-1 ms)
- dent2 : 0.520 -> **0.519** s (-1 ms)
- dent3 : 0.640 -> **0.639** s (-1 ms)
- dent4 : 0.760 -> **0.759** s (-1 ms)
- pose2 : 1.120 -> **1.120** s (-0 ms)

### KT_Coupe

La coupe après un coup : la lame jaillit, elle est bloquée dans le poing.

- air1 (souffle, sommet) : 0.050 -> **0.092** s
- air2 (souffle, sommet) : 0.160 -> **0.180** s
- lame : 0.170 -> **0.170** s (-0 ms)
- CALE : 0.260 -> **0.259** s (-1 ms)

### KT_Swish_1

Premier coup : lourd et rond, les dents du dos hachent l'air.

- sommet (souffle, sommet) : 0.060 -> **0.056** s

### KT_Swish_2

L'estoc : plus grave, et le poing s'arrête sec.

- sommet (souffle, sommet) : 0.060 -> **0.058** s
- arret : 0.080 -> **0.080** s (-0 ms)

### KT_Prise

Isolé : la main se referme sur le manche.

- prise : 0.000 -> **0.000** s (+0 ms)

### KT_Tour

Isolé : un tour dans la paume, et la main se referme.

- tour : 0.01 à 0.24 s -> 0.08 à 0.29, sommet 0.26
- prise : 0.250 -> **0.250** s (-0 ms)

### KT_Dents

Isolé : le pouce sur cinq dents.

- dents 1 : 0.000 -> **0.001** s (+0 ms)
- dents 2 : 0.042 -> **0.042** s (-1 ms)
- dents 3 : 0.080 -> **0.080** s (-1 ms)
- dents 4 : 0.114 -> **0.114** s (-1 ms)
- dents 5 : 0.145 -> **0.144** s (-1 ms)

### KT_Kill_1

Un coup de marteau (ré), le biseau touche la meule.

- marteau : 0.140 -> **0.140** s (-1 ms)
- meule : 0.15 à 0.27 s -> 0.13 à 0.29, sommet 0.15
- ting : 0.265 -> **0.248** s (-17 ms)

### KT_Kill_2

Une note plus haut (fa), la meule plus longtemps.

- marteau : 0.140 -> **0.140** s (-1 ms)
- meule : 0.15 à 0.32 s -> 0.13 à 0.37, sommet 0.15
- ting : 0.320 -> **0.320** s (-0 ms)

### KT_Kill_3

Deux coups (ré, sol), la meule.

- marteau 1 : 0.140 -> **0.139** s (-1 ms)
- marteau 2 : 0.195 -> **0.195** s (-0 ms)
- meule : 0.20 à 0.39 s -> 0.15 à 0.44, sommet 0.20
- ting : 0.390 -> **0.389** s (-1 ms)

### KT_Kill_4

Deux coups (fa, la), une longue gerbe.

- marteau 1 : 0.140 -> **0.140** s (-1 ms)
- marteau 2 : 0.195 -> **0.195** s (-0 ms)
- meule : 0.20 à 0.47 s -> 0.15 à 0.52, sommet 0.20
- ting : 0.470 -> **0.469** s (-1 ms)

### KT_Kill_5

Trois coups (ré, la, ré), la meule d'un bout à l'autre du biseau, et la forge s'allume.

- marteau 1 : 0.140 -> **0.139** s (-1 ms)
- marteau 2 : 0.195 -> **0.195** s (-0 ms)
- marteau 3 : 0.270 -> **0.270** s (+0 ms)
- meule : 0.28 à 0.57 s -> 0.23 à 0.62, sommet 0.28
- ting : 0.570 -> **0.570** s (-0 ms)
- forge : 0.28 à 1.08 s -> 0.23 à 0.70, sommet 0.28

### KT_Finisher

PLANTED : il tombe du ciel, se plante, pouf de poussière et de copeaux, la lame vibre, il s'enfonce.

- tombe : 0.02 à 0.21 s -> 0.12 à 0.26, sommet 0.26
- PLANTE : 0.220 -> **0.220** s (-0 ms)
- POUF : 0.400 -> **0.401** s (+1 ms)
- vibre : 0.42 à 1.09 s -> 0.37 à 1.14, sommet 0.49
- reflet : posé à 0.700 s (sous plus fort que lui)
- enfonce : 1.10 à 1.42 s -> 1.12 à 1.39, sommet 1.26

### ST_Tir_Meca

Le chien s'abat, le barillet indexe, la baïonnette retombe (très bas) ; le chien se réarme.

- chien : 0.000 -> **0.000** s (+0 ms)
- lame : posé à 0.055 s (sous plus fort que lui)
- arme : 0.120 -> **0.120** s (-0 ms)

### ST_Vide

Un clic sec, la baïonnette frémit pour rien.

- clic : 0.000 -> **0.000** s (+0 ms)
- lame : 0.060 -> **0.059** s (-1 ms)

### ST_Sortie

La baïonnette claque ouverte, CALE, elle se recouche, le chien.

- air (souffle, sommet) : 0.240 -> **0.218** s
- BAION : 0.300 -> **0.300** s (-0 ms)
- CALE : 0.400 -> **0.399** s (-1 ms)
- baion : 0.500 -> **0.499** s (-1 ms)
- chien : 0.540 -> **0.540** s (-0 ms)

### ST_Inspect

La baïonnette claque, une lumière sur le canon, une sur son fil, six crans du barillet, elle se recouche, CALE.

- air1 (souffle, sommet) : 0.150 -> **0.141** s
- BAION : 0.440 -> **0.440** s (-1 ms)
- fil1 : posé à 0.600 s (sous plus fort que lui)
- air2 (souffle, sommet) : 0.830 -> **0.825** s
- fil2 : posé à 1.140 s (sous plus fort que lui)
- air3 (souffle, sommet) : 1.430 -> **1.420** s
- crans 1 : 1.580 -> **1.580** s (-0 ms)
- crans 2 : 1.625 -> **1.625** s (-0 ms)
- crans 3 : 1.680 -> **1.680** s (-0 ms)
- crans 4 : 1.750 -> **1.750** s (-0 ms)
- crans 5 : 1.840 -> **1.840** s (-0 ms)
- crans 6 : 1.960 -> **1.960** s (-0 ms)
- air4 (souffle, sommet) : 2.100 -> **2.093** s
- baion : 2.260 -> **2.259** s (-1 ms)
- CALE : 2.500 -> **2.499** s (-1 ms)

### ST_Attente_A

Un tour autour de l'index, la baïonnette claque, CALE, elle se recouche.

- air (souffle, sommet) : 0.200 -> **0.189** s
- tour : 0.20 à 0.60 s -> 0.32 à 0.65, sommet 0.48
- BAION : 0.470 -> **0.469** s (-1 ms)
- CALE : 0.600 -> **0.599** s (-1 ms)
- baion : 0.770 -> **0.769** s (-1 ms)

### ST_Attente_B

Quatre crans de cliquet, une lumière, la baïonnette se recouche.

- dent1 : 0.240 -> **0.239** s (-1 ms)
- dent2 : 0.330 -> **0.330** s (-1 ms)
- dent3 : 0.420 -> **0.419** s (-1 ms)
- dent4 : 0.510 -> **0.509** s (-1 ms)
- fil : posé à 0.650 s (sous plus fort que lui)
- baion : 0.940 -> **0.940** s (-0 ms)

### ST_Recharge

Loquet, six douilles, six cartouches, FERMÉ, la baïonnette claque et se recouche, le chien.

- loquet : 0.100 -> **0.100** s (-1 ms)
- douilles 1 : 0.360 -> **0.360** s (-0 ms)
- douilles 2 : 0.402 -> **0.402** s (-1 ms)
- douilles 3 : 0.449 -> **0.449** s (-0 ms)
- douilles 4 : 0.497 -> **0.497** s (-0 ms)
- douilles 5 : 0.551 -> **0.550** s (-1 ms)
- douilles 6 : 0.600 -> **0.600** s (-0 ms)
- cartouches 1 : 0.800 -> **0.800** s (-0 ms)
- cartouches 2 : 0.900 -> **0.899** s (-1 ms)
- cartouches 3 : 1.000 -> **1.000** s (-0 ms)
- cartouches 4 : 1.100 -> **1.099** s (-1 ms)
- cartouches 5 : 1.200 -> **1.200** s (-0 ms)
- cartouches 6 : 1.300 -> **1.300** s (-0 ms)
- FERME : 1.360 -> **1.359** s (-1 ms)
- BAION : 1.500 -> **1.499** s (-1 ms)
- baion : 1.700 -> **1.699** s (-1 ms)
- chien : 1.800 -> **1.800** s (-0 ms)

### ST_Kill_1

Un coup sourd (bois, acier, ré), la meule, la baïonnette se recouche : clac.

- KILL : 0.000 -> **0.000** s (+0 ms)
- meule : 0.01 à 0.17 s -> 0.00 à 0.22, sommet 0.04
- baion : 0.200 -> **0.199** s (-1 ms)

### ST_Kill_2

Une note plus haut, la meule plus longtemps, clac.

- KILL : 0.000 -> **0.000** s (+0 ms)
- meule : 0.01 à 0.21 s -> 0.00 à 0.26, sommet 0.02
- baion : 0.240 -> **0.239** s (-1 ms)

### ST_Kill_3

Deux coups, la meule, clac.

- KILL : 0.000 -> **0.000** s (+0 ms)
- marteau : 0.080 -> **0.080** s (-0 ms)
- meule : 0.09 à 0.27 s -> 0.04 à 0.31, sommet 0.09
- baion : 0.290 -> **0.289** s (-1 ms)

### ST_Kill_4

Deux coups, une longue gerbe, clac.

- KILL : 0.000 -> **0.000** s (+0 ms)
- marteau : 0.075 -> **0.075** s (+0 ms)
- meule : 0.09 à 0.33 s -> 0.04 à 0.37, sommet 0.10
- baion : 0.350 -> **0.349** s (-1 ms)

### ST_Kill_5

Trois coups, tout le biseau sur la meule, il rougit, la baïonnette claque.

- KILL : 0.000 -> **0.000** s (+0 ms)
- marteau 1 : 0.075 -> **0.075** s (+0 ms)
- marteau 2 : 0.150 -> **0.150** s (-0 ms)
- meule : 0.16 à 0.40 s -> 0.11 à 0.44, sommet 0.16
- BAION : 0.420 -> **0.420** s (-0 ms)
- forge : 0.03 à 1.08 s -> 0.00 à 0.69, sommet 0.16

### ST_Finisher

ROPED IN : la corde part, quatre tours de corde, le noeud claque, la toupie, pop, les boucles vides retombent.

- tours 1 (souffle, sommet) : 0.125 -> **0.114** s
- tours 2 (souffle, sommet) : 0.200 -> **0.194** s
- tours 3 (souffle, sommet) : 0.275 -> **0.269** s
- NOEUD : 0.350 -> **0.350** s (-0 ms)
- toupie : 0.36 à 0.69 s -> 0.34 à 0.74, sommet 0.71
- POP : 0.700 -> **0.700** s (+0 ms)
- boucles 1 : 0.920 -> **0.920** s (+0 ms)
- boucles 2 : 0.980 -> **0.981** s (+1 ms)
- boucles 3 : 1.040 -> **1.041** s (+1 ms)
- boucles 4 : 1.100 -> **1.101** s (+1 ms)
