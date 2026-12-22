# Sons du Sheriff « RECKONING » (le Juge du Jugement Dernier) : audio/reckoning/reckoning_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du fichier, MESURÉS dans
le .wav fini : attaque = passage à 30 % de la montée de l'enveloppe dans la bande choisie (bs.attaque, comme les autres skins) ; zones =
début / maximum / fin de l'énergie (seuil 25 %) À L'INTÉRIEUR de la fenêtre demandée, donc « fin » ne dépasse jamais cette fenêtre. « Repère interne » = pas un moment du contrat. Sonie = pondération K simplifiée
(la même que pour Wyrmfire) ; s400 = sonie des 400 premières ms ; pointe = sonie des 400 ms les plus fortes ; richesse = nombre de
tiers d'octave (200 Hz-9 kHz) à moins de 24 dB du plus fort.

## La série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| durée (s) | 0.8 | 0.9 | 1.2 | 1.5 | 2.4 |
| crête (dBFS) | -1.0 | -1.0 | -1.0 | -1.0 | -1.0 |
| RMS (dBFS) | -16.2 | -15.3 | -12.5 | -11.5 | -11.9 |
| sonie s400 | -13.3 | -11.8 | -10.4 | -10.2 | -8.7 |
| sonie, pointe | -13.3 | -11.8 | -10.4 | -9.7 | -7.4 |
| sonie du fichier | -16.2 | -15.0 | -12.2 | -11.4 | -11.6 |
| richesse (/16) | 13 | 15 | 14 | 15 | 14 |
| énergie totale (dB) | -17.2 | -15.7 | -11.8 | -9.7 | -8.1 |

Kill 4, émergence de chaque sceau (1-6 kHz, ses 10 premières ms face aux 10 ms d'avant) : +13 / +12 / +14 / +12 / +10 / +19 dB.
Kill 5 : crête / RMS sur 0-0,6 s = 7.5 dB (HQ_Kill_5 : 7,3).

## Pour caler et équilibrer
- **Tir** : lancer la détonation, RK_Tir_Couche et RK_Tir_Meca au même instant. La couche est déjà ≈ 8 dB sous une détonation
  normalisée : même Volume que la détonation. La mécanique : même Volume que WF_Tir_Meca.
- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).
- **Finishers** : même Volume que ceux du Wyrmfire et du Hollyquill.

## RK_Tir_Couche.wav
- durée 0.95 s ; crête -8.0 dBFS ; RMS -25.8 dBFS (150 premières ms -18.9) ; sonie -25.7 (s400 -22.0, pointe -22.0) ; richesse 15 ; centre 641 Hz ; < 200 Hz 21 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : 8 dB sous une détonation normalisée, comme WF / RQ / HQ_Tir_Couche (RMS150 -18,9 / -19,0 / -18,9)
- Se pose SOUS la détonation : maillet colossal et sec, éclat de lumière, pointe de cuivre très brève (ré la ré), un sceau de cire craque à 0,030, queue de salle sombre.
  - maillet colossal (poser la détonation ici) : **0.000** (demandé 0.000, écart +0 ms), crête locale -8.0 dBFS
  - le sceau de cire craque : **0.030** (demandé 0.030, écart -0 ms), crête locale -10.3 dBFS
  - queue de salle sombre : demandé 0.05 -> 0.95 s ; dans cette fenêtre (bande 80-900 Hz) : début 0.05, max 0.07, fin 0.32 s

## RK_Tir_Meca.wav
- durée 0.20 s ; crête -1.0 dBFS ; RMS -18.3 dBFS (150 premières ms -17.1) ; sonie -17.8 (s400 -17.8, pointe -17.8) ; richesse 15 ; centre 844 Hz ; < 200 Hz 28 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ_Tir_Meca (RMS150 -17,1 / -17,2 / -17,1)
- Le maillet s'abat dans l'arme, le barillet de marbre indexe ; le maillet se réarme à 0,120. Aucune détonation.
  - mécanique lourde (pierre et métal) : **0.000** (demandé 0.000, écart +0 ms), crête locale -1.0 dBFS
  - le maillet se réarme : **0.120** (demandé 0.120, écart -0 ms), crête locale -3.4 dBFS

## RK_Vide.wav
- durée 0.35 s ; crête -3.6 dBFS ; RMS -23.8 dBFS (150 premières ms -20.2) ; sonie -23.1 (s400 -23.1, pointe -23.1) ; richesse 15 ; centre 1083 Hz ; < 200 Hz 10 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ_Vide (RMS150 -20,2 / -20,2 / -19,7)
- Le maillet frappe à vide (bois sec, étouffé), petite chaîne.
  - le maillet frappe à vide : **0.000** (demandé 0.000, écart +0 ms), crête locale -3.6 dBFS
  - petite chaîne : **0.080** (demandé 0.080, écart +0 ms), crête locale -11.0 dBFS

## RK_Sortie.wav
- durée 0.85 s ; crête -3.5 dBFS ; RMS -20.4 dBFS (150 premières ms -23.6) ; sonie -19.8 (s400 -21.1, pointe -17.9) ; richesse 16 ; centre 970 Hz ; < 200 Hz 20 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ_Sortie (sonie -19,9 / -19,8 / -19,6)
- Étoffe lourde et lame qui glisse, les deux plateaux tombent au bout de leurs chaînes, calée, maillet armé, l'œil s'ouvre, une trompette lointaine.
  - l'arme monte (étoffe + lame) : demandé 0.00 -> 0.28 s ; dans cette fenêtre (bande 150-5000 Hz) : début 0.02, max 0.21, fin 0.28 s ; 0,10 s après la fin demandée : -1 dB (tout ce qui sonne)
  - plateau 1 au bout de sa chaîne : **0.301** (demandé 0.300, écart +1 ms), crête locale -10.9 dBFS
  - plateau 2 : **0.360** (demandé 0.360, écart -0 ms), crête locale -7.3 dBFS
  - calée en main (choc plein, pierre) : **0.400** (demandé 0.400, écart -0 ms), crête locale -3.5 dBFS
  - maillet armé : **0.500** (demandé 0.500, écart -0 ms), crête locale -5.3 dBFS
  - l'œil s'ouvre : la pierre se décolle : **0.532** (demandé 0.540, écart -8 ms), crête locale -12.3 dBFS
  - l'œil s'ouvre (pierre + lumière) : demandé 0.54 -> 0.70 s ; dans cette fenêtre (bande 900-7000 Hz) : début 0.54, max 0.68, fin 0.70 s ; 0,10 s après la fin demandée : -21 dB (tout ce qui sonne)
  - trompette lointaine (dans le mélange, la mesure hésite avec les grains de pierre ; trompette isolée : 30 % de sa montée à 0,619, 50 % à 0,623) : **0.619** (demandé 0.620, écart -1 ms), crête locale -12.8 dBFS

## RK_Recharge.wav
- durée 2.00 s ; crête -2.0 dBFS ; RMS -23.0 dBFS (150 premières ms -24.8) ; sonie -22.6 (s400 -25.6, pointe -18.0) ; richesse 16 ; centre 864 Hz ; < 200 Hz 25 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ_Recharge (sonie -22,8 / -22,6 / -22,5)
- Loquet de pierre, douilles en poussière de marbre, six sceaux apposés (ré mi fa sol la si, de plus en plus sûrs), CLAC, chaînes, maillet armé, souffle de lumière.
  - loquet de pierre : **0.100** (demandé 0.100, écart -0 ms), crête locale -6.4 dBFS
  - les douilles tombent en poussière : **0.360** (demandé 0.360, écart -0 ms), crête locale -11.1 dBFS
  - poussière de marbre : demandé 0.36 -> 0.65 s ; dans cette fenêtre (bande 1500-7000 Hz) : début 0.36, max 0.40, fin 0.49 s ; 0,10 s après la fin demandée : -71 dB (tout ce qui sonne)
  - sceau 1 apposé : **0.800** (demandé 0.800, écart -0 ms), crête locale -4.1 dBFS
  - sceau 2 apposé : **0.900** (demandé 0.900, écart -0 ms), crête locale -4.3 dBFS
  - sceau 3 apposé : **1.000** (demandé 1.000, écart -0 ms), crête locale -4.9 dBFS
  - sceau 4 apposé : **1.100** (demandé 1.100, écart -0 ms), crête locale -4.6 dBFS
  - sceau 5 apposé : **1.200** (demandé 1.200, écart -0 ms), crête locale -2.0 dBFS
  - sceau 6 apposé : **1.300** (demandé 1.300, écart -0 ms), crête locale -4.2 dBFS
  - CLAC du barillet : **1.360** (demandé 1.360, écart -0 ms), crête locale -2.9 dBFS
  - la balance se remet d'aplomb (chaînes) : **1.500** (demandé 1.500, écart +0 ms), crête locale -12.5 dBFS
  - chaînes : demandé 1.50 -> 1.72 s ; dans cette fenêtre (bande 2000- Hz) : début 1.50, max 1.51, fin 1.71 s ; 0,10 s après la fin demandée : -11 dB (tout ce qui sonne)
  - maillet armé : **1.800** (demandé 1.800, écart -0 ms), crête locale -7.3 dBFS
  - souffle de lumière « prêt » : **1.886** (demandé 1.880, écart +6 ms), crête locale -13.6 dBFS

## RK_Inspect.wav
- durée 4.20 s ; crête -2.6 dBFS ; RMS -19.3 dBFS (150 premières ms -23.1) ; sonie -19.0 (s400 -19.9, pointe -14.3) ; richesse 15 ; centre 771 Hz ; < 200 Hz 11 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / WG / HQ_Inspect (sonie -18,9 / -19,0 / -18,7)
- Étoffe et chaînes, la balance oscille (4 tintements qui ralentissent), l'œil s'ouvre (pierre + chœur ré-la-mi), on tourne, la lumière court le long de la lame (trompettes très douces), deux petits coups de maillet, l'œil se ferme, calée.
  - on lève l'arme (étoffe, chaînes) : demandé 0.00 -> 0.45 s ; dans cette fenêtre (bande 150-5000 Hz) : début 0.03, max 0.16, fin 0.45 s ; 0,10 s après la fin demandée : -5 dB (tout ce qui sonne)
  - tintement de chaîne 1 : **0.550** (demandé 0.550, écart -0 ms), crête locale -6.4 dBFS
  - tintement de chaîne 2 : **0.740** (demandé 0.740, écart +0 ms), crête locale -6.7 dBFS
  - tintement de chaîne 3 : **0.980** (demandé 0.980, écart +0 ms), crête locale -8.5 dBFS
  - tintement de chaîne 4 : **1.280** (demandé 1.280, écart -0 ms), crête locale -10.5 dBFS
  - l'œil s'ouvre (pierre) : **1.400** (demandé 1.400, écart -0 ms), crête locale -11.6 dBFS
  - pierre : demandé 1.40 -> 1.70 s ; dans cette fenêtre (bande 900-3000 Hz) : début 1.40, max 1.44, fin 1.70 s ; 0,10 s après la fin demandée : -6 dB (tout ce qui sonne)
  - accord de chœur qui s'ouvre : demandé 1.40 -> 2.35 s ; dans cette fenêtre (bande 200-800 Hz) : début 1.41, max 1.77, fin 2.35 s ; 0,10 s après la fin demandée : -17 dB (tout ce qui sonne)
  - on tourne l'arme : demandé 2.05 -> 2.40 s ; dans cette fenêtre (bande 200-3000 Hz) : début 2.05, max 2.23, fin 2.40 s ; 0,10 s après la fin demandée : -14 dB (tout ce qui sonne)
  - la lumière court le long de la lame : demandé 2.50 -> 2.90 s ; dans cette fenêtre (bande 2500-7000 Hz) : début 2.62, max 2.77, fin 2.90 s ; 0,10 s après la fin demandée : -13 dB (tout ce qui sonne)
  - petit coup de maillet 1 : **3.200** (demandé 3.200, écart -0 ms), crête locale -3.0 dBFS
  - petit coup de maillet 2 : **3.380** (demandé 3.380, écart -0 ms), crête locale -2.6 dBFS
  - l'œil se ferme (la pierre glisse) : **3.601** (demandé 3.600, écart +1 ms), crête locale -11.3 dBFS
  - l'œil est clos (tac) : **3.800** (demandé 3.800, écart -0 ms), crête locale -8.2 dBFS
  - calée en main : **3.950** (demandé 3.950, écart +0 ms), crête locale -3.1 dBFS

## RK_Attente_Balance.wav
- durée 2.20 s ; crête -2.0 dBFS ; RMS -21.7 dBFS (150 premières ms -32.8) ; sonie -20.4 (s400 -18.2, pointe -17.8) ; richesse 16 ; centre 1667 Hz ; < 200 Hz 12 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF_Attente_Croc et RQ_Attente_Lame (sonie -20,5 / -20,7)
- Chaînes, le plateau bute (métal mat), elle repart, elle retrouve son aplomb.
  - la balance penche (chaînes) : **0.300** (demandé 0.300, écart -0 ms), crête locale -3.8 dBFS
  - le plateau bute : **0.850** (demandé 0.850, écart -0 ms), crête locale -2.0 dBFS
  - elle repart de l'autre côté : **1.300** (demandé 1.300, écart -0 ms), crête locale -4.8 dBFS
  - aplomb : **1.750** (demandé 1.750, écart +0 ms), crête locale -3.9 dBFS

## RK_Attente_Oeil.wav
- durée 2.40 s ; crête -3.7 dBFS ; RMS -19.6 dBFS (150 premières ms -89.8) ; sonie -19.8 (s400 -19.5, pointe -15.6) ; richesse 14 ; centre 439 Hz ; < 200 Hz 29 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF_Attente_Fume et RQ_Attente_Appel (sonie -19,5 / -19,6)
- Pierre qui s'entrouvre, trois regards (glissements très courts), souffle de chœur (ré la mi fa), tac.
  - l'œil s'entrouvre (pierre) : **0.250** (demandé 0.250, écart +0 ms), crête locale -9.0 dBFS
  - regard 1 (gauche) : **0.600** (demandé 0.600, écart -0 ms), crête locale -7.8 dBFS
  - regard 2 (droite) : **1.050** (demandé 1.050, écart -0 ms), crête locale -10.2 dBFS
  - regard 3 (vers nous) : **1.500** (demandé 1.500, écart +0 ms), crête locale -5.1 dBFS
  - souffle de chœur : demandé 1.50 -> 1.95 s ; dans cette fenêtre (bande 200-800 Hz) : début 1.50, max 1.94, fin 1.95 s ; 0,10 s après la fin demandée : -6 dB (tout ce qui sonne)
  - il se referme (tac) : **2.050** (demandé 2.050, écart -0 ms), crête locale -3.7 dBFS

## RK_Kill_1.wav
- durée 0.80 s ; crête -1.0 dBFS ; RMS -16.2 dBFS (150 premières ms -10.7) ; sonie -16.2 (s400 -13.3, pointe -13.3) ; richesse 13 ; centre 543 Hz ; < 200 Hz 19 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : s400 : WF -11,2 ; RQ -11,7 ; HQ -13,5
- Silence dans la salle : un coup de maillet, la salle répond puis retient son souffle.
  - LE coup de maillet : **0.000** (demandé 0.000, écart +0 ms), crête locale -1.0 dBFS

## RK_Kill_2.wav
- durée 0.90 s ; crête -1.0 dBFS ; RMS -15.3 dBFS (150 premières ms -12.0) ; sonie -15.0 (s400 -11.8, pointe -11.8) ; richesse 15 ; centre 817 Hz ; < 200 Hz 14 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : s400 : WF -10,1 ; RQ -10,1 ; HQ -11,3
- L'accusation : deux coups (le second plus gros), la balance tinte.
  - coup 1 : **0.000** (demandé 0.000, écart +0 ms), crête locale -1.0 dBFS
  - coup 2 : **0.140** (demandé 0.140, écart -0 ms), crête locale -1.0 dBFS
  - la balance tinte : **0.200** (demandé 0.200, écart +0 ms) [repère interne], crête locale -2.5 dBFS

## RK_Kill_3.wav
- durée 1.20 s ; crête -1.0 dBFS ; RMS -12.5 dBFS (150 premières ms -10.2) ; sonie -12.2 (s400 -10.4, pointe -10.4) ; richesse 14 ; centre 781 Hz ; < 200 Hz 15 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : s400 : WF -9,4 ; RQ -9,4 ; HQ -9,1
- La balance penche : maillet, plateau qui tombe, premières trompettes (ré-la puis mi-si, une marche plus haut : une question).
  - maillet : **0.000** (demandé 0.000, écart +0 ms), crête locale -1.0 dBFS
  - le plateau tombe : **0.160** (demandé 0.160, écart -0 ms), crête locale -1.0 dBFS
  - trompettes, note 1 : **0.282** (demandé 0.260, écart +22 ms) [repère interne], crête locale -4.3 dBFS
  - trompettes, note 2 : **0.478** (demandé 0.480, écart -2 ms) [repère interne], crête locale -6.0 dBFS

## RK_Kill_4.wav
- durée 1.50 s ; crête -1.0 dBFS ; RMS -11.5 dBFS (150 premières ms -8.0) ; sonie -11.4 (s400 -10.2, pointe -9.7) ; richesse 15 ; centre 607 Hz ; < 200 Hz 19 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : s400 : WF -8,7 ; RQ -8,6 ; HQ -7,4
- Les sceaux se brisent : maillet, six craquements qui accélèrent, trois marches de trompettes (ré, fa, sol majeur), chœur qui enfle.
  - maillet : **0.000** (demandé 0.000, écart +0 ms), crête locale -1.4 dBFS
  - sceau 1 : **0.100** (demandé 0.100, écart +0 ms), crête locale -1.0 dBFS
  - sceau 2 : **0.236** (demandé 0.230, écart +6 ms), crête locale -1.4 dBFS
  - sceau 3 : **0.345** (demandé 0.345, écart -0 ms), crête locale -1.0 dBFS
  - sceau 4 : **0.450** (demandé 0.450, écart -0 ms), crête locale -1.6 dBFS
  - sceau 5 : **0.540** (demandé 0.540, écart -0 ms), crête locale -1.0 dBFS
  - sceau 6 : **0.620** (demandé 0.620, écart -0 ms), crête locale -1.2 dBFS
  - trompettes, note 1 : **0.131** (demandé 0.120, écart +11 ms) [repère interne], crête locale -3.3 dBFS
  - trompettes, note 2 : **0.373** (demandé 0.360, écart +13 ms) [repère interne], crête locale -5.3 dBFS
  - trompettes, note 3 : **0.622** (demandé 0.620, écart +2 ms) [repère interne], crête locale -1.4 dBFS
  - chœur qui enfle : demandé 0.08 -> 1.50 s ; dans cette fenêtre (bande 200-420 Hz) : début 0.08, max 0.56, fin 1.25 s

## RK_Kill_5.wav
- durée 2.40 s ; crête -1.0 dBFS ; RMS -11.9 dBFS (150 premières ms -9.0) ; sonie -11.6 (s400 -8.7, pointe -7.4) ; richesse 14 ; centre 716 Hz ; < 200 Hz 13 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : s400 : WF -7,6 ; RQ -7,5 ; HQ -6,4
- LA SENTENCE en trois temps : LE coup (maillet colossal, 50 ms), presque un vide, puis cuivres et chœur s'ouvrent en ré majeur de 0,12 à 0,55 (la terre répond au sommet) et retombent dans la salle ; feuilles d'or.
  - LA SENTENCE : le coup : **0.000** (demandé 0.000, écart +0 ms), crête locale -1.0 dBFS
  - presque un vide (poussière, salle) : demandé 0.07 -> 0.12 s ; dans cette fenêtre (bande pleine) : début 0.06, max 0.06, fin 0.12 s ; 0,10 s après la fin demandée : +7 dB (tout ce qui sonne)
  - l'accord s'ouvre jusqu'à son sommet, puis retombe : demandé 0.12 -> 2.40 s ; dans cette fenêtre (bande 200-6000 Hz) : début 0.15, max 0.36, fin 1.53 s

## RK_Finisher.wav
- durée 3.00 s ; crête -1.1 dBFS ; RMS -17.4 dBFS (150 premières ms -20.9) ; sonie -17.5 (s400 -21.3, pointe -12.4) ; richesse 15 ; centre 553 Hz ; < 200 Hz 26 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / WG / HQ_Finisher (sonie -17,7 / -17,4 / -17,0)
- THE WEIGHING : coup sec, la balance sort du sol, elle hésite deux fois, le plateau tombe, l'œil s'ouvre, le maillet tombe du ciel, SENTENCE en ré majeur, feuilles d'or.
  - coup sec : **0.000** (demandé 0.000, écart +0 ms), crête locale -6.3 dBFS
  - la balance sort du sol (pierre) : **0.147** (demandé 0.150, écart -3 ms), crête locale -13.4 dBFS
  - pierre + chaînes : demandé 0.15 -> 0.60 s ; dans cette fenêtre (bande 300-5000 Hz) : début 0.15, max 0.15, fin 0.60 s ; 0,10 s après la fin demandée : -5 dB (tout ce qui sonne)
  - elle penche (1) : **0.750** (demandé 0.750, écart -0 ms), crête locale -11.7 dBFS
  - elle penche (2) : **1.000** (demandé 1.000, écart -0 ms), crête locale -9.0 dBFS
  - LE PLATEAU TOMBE : **1.250** (demandé 1.250, écart -0 ms), crête locale -2.8 dBFS
  - l'œil s'ouvre (pierre) : **1.306** (demandé 1.300, écart +6 ms), crête locale -6.9 dBFS
  - le maillet tombe (souffle descendant) : demandé 1.55 -> 1.75 s ; dans cette fenêtre (bande 300-4000 Hz) : début 1.60, max 1.75, fin 1.75 s ; 0,10 s après la fin demandée : -4 dB (tout ce qui sonne)
  - SENTENCE : **1.750** (demandé 1.750, écart -0 ms), crête locale -1.1 dBFS
  - feuilles d'or, queue : demandé 1.80 -> 3.00 s ; dans cette fenêtre (bande 2500-8000 Hz) : début 1.80, max 2.09, fin 2.61 s

## RK_Finisher_Special.wav
- durée 4.20 s ; crête -1.0 dBFS ; RMS -16.7 dBFS (150 premières ms -17.6) ; sonie -16.6 (s400 -21.0, pointe -10.6) ; richesse 15 ; centre 658 Hz ; < 200 Hz 25 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / HQ_Finisher_Special (sonie -16,5 / -16,2)
- DAY OF RECKONING : grondement, le Juge se dresse (pierre, chœur grave), six sceaux et six trompettes (ré mi fa sol la si), il lève le maillet, VRAI SILENCE, SENTENCE, queue lumineuse, l'œil se ferme.
  - grondement, le ciel s'ouvre : **0.000** (demandé 0.000, écart +0 ms), crête locale -11.3 dBFS
  - le Juge se dresse (pierre) : **0.300** (demandé 0.300, écart +0 ms), crête locale -20.5 dBFS
  - pierre colossale : demandé 0.30 -> 1.10 s ; dans cette fenêtre (bande 100-900 Hz) : début 0.30, max 0.98, fin 1.10 s ; 0,10 s après la fin demandée : -1 dB (tout ce qui sonne)
  - sceau 1 : **0.600** (demandé 0.600, écart -0 ms), crête locale -13.2 dBFS
  - sceau 2 : **0.800** (demandé 0.800, écart -0 ms), crête locale -9.9 dBFS
  - sceau 3 : **1.000** (demandé 1.000, écart -0 ms), crête locale -7.2 dBFS
  - sceau 4 : **1.180** (demandé 1.180, écart -0 ms), crête locale -11.5 dBFS
  - sceau 5 : **1.340** (demandé 1.340, écart +0 ms), crête locale -11.1 dBFS
  - sceau 6 : **1.480** (demandé 1.480, écart -0 ms), crête locale -8.3 dBFS
  - il lève le maillet (souffle qui monte) : demandé 1.60 -> 2.05 s ; dans cette fenêtre (bande 300-4000 Hz) : début 1.60, max 1.91, fin 2.05 s ; 0,10 s après la fin demandée : -99 dB (tout ce qui sonne)
  - SENTENCE : **2.250** (demandé 2.250, écart -0 ms), crête locale -1.0 dBFS
  - queue lumineuse : demandé 2.30 -> 4.20 s ; dans cette fenêtre (bande 600-8000 Hz) : début 2.30, max 2.72, fin 3.36 s
  - l'œil de pierre se ferme (glisse) : **3.500** (demandé 3.500, écart +0 ms), crête locale -14.1 dBFS
  - l'œil est clos (tac) : **3.800** (demandé 3.800, écart -0 ms), crête locale -13.8 dBFS
  - vrai silence 2.10 -> 2.25 s : crête **< -96 dBFS** (demandé ≤ -45 dBFS)
