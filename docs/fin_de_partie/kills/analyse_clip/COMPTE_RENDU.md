# COMPTE RENDU - décalage au kill, mesuré sur le clip en ligne

Clip : `C:\Medal\Clips\Roblox\MedalTVRoblox20261218191156377.mp4` (30 s, 1280x720, vrai serveur, skin HOLLYQUILL, map GRIDLOCK ; lobby 0-12 s, match dès 12 s ; 6 kills de 16,3 s à 24,9 s, mort du joueur à 25,63 s).
Tous les temps = temps du clip en secondes (pts de l'image). « n949 » = image n° 949 du clip. « Retard » = retard sur T0, la 1re image du tir.

## 1. Réponse en 6 lignes
- **Le retour de TIR est immédiat** (flash, recul, munitions, croix de touché, chiffre 100 / 667 : 0 à 2 images après T0). C'est local (le client décide du touché, confirmé par le code `afficherToucheLocal`).
- **Tout le retour de KILL arrive d'un bloc, dans UNE SEULE image** : ligne « Éliminé », classement (portraits + « +1 », couronne), fil des kills, « +10 XP », bulle/arbre du finisher, 1res pièces, coup d'arme (« kill punch »), et le son de kill suit (même instant dans le son). Rien n'est échelonné entre eux (le seul écart : l'arbre de Noël du K6, 2 images après).
- **Retard de ce bloc sur le tir : 150 / 150 / 150 / 184 / 167 / 183 ms** (moyenne 164, écart-type 15). **Côté son : 129 ms entre le son du tir et le son du kill** (108 à 144), 198 ms entre T0 et le son du kill (192 à 212, très régulier). C'est un aller-retour réseau quasi constant (ping estimé 80-100 ms, non affiché), pas un retard volontaire.
- **Saccade : chaque 1re image de kill est une image LONGUE de 33 à 50 ms** (6 sur 6 ; hors fenêtres de kill seulement 4,3 % des images le sont : probabilité de hasard < 1e-7). Tout le travail du kill tombe dans la même image. Cette image arrive en moyenne 35 ms APRÈS le son du kill (le son part à l'heure, l'écran est servi avec 1-3 images de retard).
- **Le plus en retard** : les pièces au compteur (1re pièce créditée 800-850 ms après l'image du kill, +10 à 1,5 s : c'est le vol des pièces jusqu'au HUD, par conception). Hors pièces : l'arbre de Noël du K6 (+34 ms après le reste).
- Dans ce clip il n'y a AUCUN touché non létal (les 6 touchés tuent) ; les 5 tirs manqués n'ont aucun retour.

## 2. Méthode et précision
- Images : pts Medal (cadence variable, 1734 images ; 4,0 % d'images de 33 ms ou plus = images sautées par la capture). Résolution temporelle : ±1 image (17 ms). Quand l'image du kill suit une image longue, l'arrivée réelle est quelque part entre `t - durée` et `t` (indiqué).
- Tir (T0) = 1re image où le compteur de munitions baisse (vérifié image par image) ; le flash/recul/croix suit à +0 ou +17 ms.
- Son : piste « All Audio » (identique à la piste « RobloxPlayerBeta »), recalée sur l'horloge du conteneur. Attaque du tir = montée de l'enveloppe large bande (1 ms) ; attaque du son de kill = montée dans les graves (60-250 Hz) + début de la note du carillon, vérifiée au spectrogramme pour K1 et K2.
- **Décalage son/image de l'enregistrement : le son du tir arrive 74 ms (écart-type 9) après le flash, sur les 11 tirs du clip** (56 à 88 ms pour les 6 kills). C'est le décalage de la chaîne de capture/sortie audio ; il s'applique à tous les sons locaux. Pour comparer un son à une image, soustraire ~70 ms.
- Détection des éléments d'écran : zones fixes du HUD (classement, fil des kills, ligne « Éliminé », XP, compteur de pièces) + contrôle visuel de toutes les images clés.

## 3. Tableau résumé (6 kills)

| Kill | Victime | T0 tir (s) | Image kill (s) | Retard image kill | Durée de cette image | Son tir (s) | Son kill (s) | Son tir -> son kill | T0 -> son kill |
|---|---|---|---|---|---|---|---|---|---|
| K1 | aiden620 (corps 100) | 16,133 | 16,283 (n949) | **150 ms** | 33 ms | 16,197 | 16,325 | 128 ms | 192 ms |
| K2 | Txss (corps 100) | 19,017 | 19,167 (n1112) | **150 ms** | 33 ms | 19,073 | 19,213 | 140 ms | 196 ms |
| K3 | xMarcox6 (corps 100) | 20,833 | 20,983 (n1210) | **150 ms** | 50 ms | 20,921 | 21,029 | 108 ms | 196 ms |
| K4 | Sxfia (tête 667) | 21,633 | 21,817 (n1253) | **184 ms** | 50 ms | 21,701 | 21,845 | 144 ms | 212 ms |
| K5 | OliveKoala (tête 667) | 23,850 | 24,017 (n1377) | **167 ms** | 33 ms | 23,919 | 24,047 | 128 ms | 197 ms |
| K6 | kiwinina00 (tête 667) | 24,750 | 24,933 (n1429) | **183 ms** | 50 ms | 24,817 | 24,943 | 126 ms | 193 ms |
| moyenne | | | | **164 ms** (±15) | | | | **129 ms** (±12) | **198 ms** (±7) |

Régularité : image du kill 150-184 ms (un écart de 1 à 2 images de 17 ms) ; sons 108-144 ms. Pas de dérive, pas de valeur aberrante : un aller-retour serveur quasi constant (tick 60 Hz du serveur + replication + quantification en images). Les 3 têtes (667) sont à +28 ms des 3 corps côté image, mais pas côté son (133 contre 125 ms) : l'écart vient de la longueur de l'image longue (50 contre 33 ms), pas d'un chemin serveur plus lent.

## 4. Un tableau par kill

Lecture : « retard » = temps de l'élément moins T0 (image du tir). `+-` : arrivée possible entre deux temps (image longue juste avant).

### K1 - aiden620, tir au corps (100), 1er kill (Hollyquill, bulle) - captures 1, 2
| Élément | Image | Temps (s) | Retard |
|---|---|---|---|
| Tir : compteur 2/6 -> 1/6 (T0) | n941 | 16,133 | 0 |
| Flash de bouche + recul + croix rouge + chiffre « 100 » | n942 | 16,150 | +17 ms |
| Impact visible sur la cible | n942 | 16,150 | +17 ms (croix + chiffre, la cible ne change pas encore) |
| Son du tir | | 16,197 | +64 ms (décalage d'enregistrement) |
| Image longue (réponse serveur arrivée) | n949 (dt 33 ms) | 16,250-16,283 | +117 à +150 ms |
| Ligne « Éliminé aiden620 » + « +10 XP » | n949 | 16,283 | **+150 ms** |
| Classement : portraits, « +1 », couronne, « TU PRENDS LA TÊTE » | n949 | 16,283 | **+150 ms** |
| Fil des kills (haut droite) : « feino_placard -> aiden620 » | n949 | 16,283 | **+150 ms** |
| Début de la mort / finisher (bulle de neige) | n949 | 16,283 | **+150 ms** |
| Pièces (jaillissent de la victime) | n949-n950 | 16,283-16,300 | +150 à +167 ms |
| Coup d'arme du kill (l'arme saute de +44 px) | n949 | 16,283 | +150 ms |
| Son du kill (carillon + choc grave) | | 16,325 | +192 ms (128 ms après le son du tir) |
| 1re pièce créditée au compteur (+1, 11,031,595) | n994 | 17,100 | +967 ms (+817 après l'image du kill) |
| « +10 » complet au compteur | | ~17,75 | ~+1,6 s (+1,47 s après l'image du kill) |

### K2 - Txss, tir au corps (100), 2e kill - capture 6 (spectrogramme)
| Élément | Image | Temps (s) | Retard |
|---|---|---|---|
| Tir : compteur 6/6 -> 5/6 (T0) + lueur au canon | n1104 | 19,017 | 0 |
| Flash + recul + croix | n1105 | 19,033 | +17 ms |
| Chiffre « 100 » | n1106 | 19,050 | +33 ms |
| Son du tir | | 19,073 | +56 ms |
| Image longue | n1112 (dt 33) | 19,133-19,167 | +117 à +150 ms |
| Éliminé / classement (2) / fil / XP / bulle / 1res pièces / coup d'arme | n1112 | 19,167 | **+150 ms** (tout dans la même image) |
| Son du kill | | 19,213 | +196 ms (140 après le son du tir) |
| 1re pièce créditée | | 19,983 | +966 ms (+817 après le kill) |

### K3 - xMarcox6, tir au corps (100), 3e kill
| Élément | Image | Temps (s) | Retard |
|---|---|---|---|
| Tir (T0) + flash + croix + chiffre 100 | n1205 | 20,833 | 0 (chiffre peut-être n1206, +17) |
| Son du tir | | 20,921 | +88 ms |
| Image longue | n1210 (dt 50) | 20,933-20,983 | +100 à +150 ms |
| Éliminé / classement (3) / fil / XP / bulle / pièces / coup d'arme | n1210 | 20,983 | **+150 ms** |
| Son du kill | | 21,029 | +196 ms (108 après le son du tir) |
| 1re pièce créditée | | 21,833 | +1000 ms (+850 après le kill) |

### K4 - Sxfia, tir à la tête (667), 4e kill - capture 5
| Élément | Image | Temps (s) | Retard |
|---|---|---|---|
| Tir (T0) : compteur 3/6 -> 2/6, croix jaune de tête + chiffre « 667 » | n1246 | 21,633 | 0 (chiffre plein format n1247, +17) |
| Flash de bouche | n1247 | 21,650 | +17 ms |
| Impact sur la cible | | | rien de visible : barre de vie **toujours pleine** de n1246 à n1252 |
| Son du tir | | 21,701 | +68 ms |
| Image longue | n1253 (dt 50) | 21,767-21,817 | +134 à +184 ms |
| Éliminé + « HEADSHOT » / classement (4) / fil / XP / bulle / pièces / coup d'arme | n1253 | 21,817 | **+184 ms** (la barre de vie passe jaune dans la même image) |
| Son du kill | | 21,845 | +212 ms (144 après le son du tir) |

### K5 - OliveKoala, tir à la tête (667), 5e kill, cible lointaine
| Élément | Image | Temps (s) | Retard |
|---|---|---|---|
| Tir (T0) : 2/6 -> 1/6, croix jaune + « 667 » (l'image du tir arrive après une image de 50 ms) | n1368 | 23,850 | 0 |
| Flash | n1369 | 23,867 | +17 ms |
| Son du tir | | 23,919 | +69 ms |
| Image longue | n1377 (dt 33) | 23,983-24,017 | +133 à +167 ms |
| Éliminé / classement (5) / fil / XP / bulle | n1377 | 24,017 | **+167 ms** |
| Son du kill | | 24,047 | +197 ms (128 après le son du tir) |
| 1re pièce créditée | | 24,817 | +967 ms (+800 après le kill) |
| Coup d'arme / pièces à l'apparition | | | non mesurables (cible lointaine, arme au repos) |

### K6 - kiwinina00 (derrière un mur), tir à la tête (667), 6e kill, finisher « arbre de Noël » - capture 3
| Élément | Image | Temps (s) | Retard |
|---|---|---|---|
| Tir (T0) : dernière balle 1/6 -> 0/6, croix jaune + « 667 » | n1420 | 24,750 | 0 |
| Son du tir | | 24,817 | +67 ms |
| Image longue | n1429 (dt 50) | 24,883-24,933 | +133 à +183 ms |
| Éliminé / classement (6) / fil / XP / **coup d'arme + caméra qui saute (+97 px)** | n1429 | 24,933 | **+183 ms** |
| Son du kill | | 24,943 | +193 ms (126 après le son du tir) |
| **Arbre de Noël (finisher) apparaît** | n1431 | 24,967 | **+217 ms (+34 ms après le reste)** |

## 5. Tirs qui ne tuent pas
- Les 5 tirs manqués (14,067 / 14,717 / 15,200 / 15,633 / 20,383 s ; images n821, n857, n886, n912, n1183) : compteur, flash et recul normaux, **aucun** retour de touché (ni croix, ni chiffre, ni son de touché), ni plus tard. Les 4 premiers visent aiden620 (icône de bouclier de protection visible à côté du nom sur le 1er) ; aucune réaction.
- Son du tir sur ces 5 tirs : +79, +71, +79, +82, +80 à +90 ms après le flash (décalage d'enregistrement, cf. §2).
- **Aucun touché non létal dans le clip** : impossible de dire si un touché sans kill est aussi en retard. Le code dit que non (touché décidé par l'écran du tireur, croix + chiffre + son dans l'image du tir ; le serveur ne rejoue que le kill) ; les 6 kills le confirment (croix et chiffre à 0 à +33 ms, bien avant la réponse). À vérifier dans un autre clip contenant un touché qui ne tue pas.
- Observation sur les têtes : la croix (jaune) et le chiffre 667 sont affichés tout de suite, mais **la barre de vie de la cible reste pleine jusqu'à la réponse du serveur** (K4 : 7 images pleines, puis jaune + bulle). Le tireur voit « 667 » sur un ennemi qui garde toute sa vie pendant ~150 ms.

## 6. Saccade au kill (captures 3 et 4)
- Durée des images (pts), `dt` de la 1re image du kill : K1 33, K2 33, K3 50, K4 50, K5 33, K6 50 ms (nominal 16,7). Les images de tir n'ont pas de saccade (sauf coïncidences).
- Fréquence des images ≥ 33 ms : 4,3 % en match hors fenêtres de kill (6,5 % sur 12,6-26 s kills compris), 0,8 % au lobby ; **6 sur 6 à l'image du kill**. Temps perdu par seconde : 45 ms/s hors kill, 115 ms/s dans la fenêtre [-3, +40 images] d'un kill.
- Aucune image doublée/figée (hors chargement de map à 12,1-12,5 s), aucun trou audio (zéros > 3 ms) autour des kills.
- Lecture : sur cette image se cumulent écran « Éliminé », classement, entrée du fil des kills, XP, finisher (modèle + particules), pièces, coup d'arme/caméra, son. L'image dure 33 à 50 ms au lieu de 17, et arrive en moyenne 35 ms (10 à 57) après l'instant « réel » du kill donné par le son. C'est ce que l'œil perçoit comme un à-coup au kill.
- Coup d'arme du kill (`S.recul`/`killPunch`) mesuré : l'arme saute de 44 / 57 / 90 / 52 / ~0 / 97 px en UNE image (K1-K6) : effet voulu, mais il tombe sur l'image longue.

## 7. Autres constats
- Ping : **non affiché** dans le clip (HUD, console F9). Estimation : 129 ms (son tir -> son kill) moins ~30-50 ms de boucle client/serveur (envoi réseau, tick 60 Hz, replication) = **ping réel d'environ 80-100 ms**.
- Console F9 ouverte à 28-30 s : 8 erreurs « Maximum event re-entrancy depth exceeded ... AbsoluteSizeChanged ... ClientLobby.BoutiqueDeco ligne 461 » (horodatées 19:08:58 -> 19:09:12, donc AVANT le clip) et 2 avertissements « Infinite yield possible on PlayerModule » ; mémoire client 2600 MB. Rien ne prouve un lien avec la saccade au kill, à surveiller.
- Mort du joueur : bannière « ÉLIMINÉ PAR nuggetcookie9 » + coupure sur la caméra du tueur à n1466 (25,633 s), image normale (17 ms), pas de saccade.
- Les 6 kills sont tous au finisher Hollyquill (bulle de neige K1-K5, arbre K6) : aucun ragdoll standard dans le clip.

## 8. Conclusion
Le « décalage au kill » n'est pas plusieurs retards mais UN retard et UNE saccade : (1) le serveur confirme le kill ~130 ms après le son du tir (150-184 ms à l'écran), et pendant ce temps le tireur n'a que le retour local (croix, chiffre, flash) ; (2) quand la réponse arrive, TOUT le décor du kill est déclenché dans la même image, qui dure 33-50 ms au lieu de 17 (à-coup visible) et passe après le son du kill. Le retard est régulier (un aller-retour constant ±15 ms), il ne dérive pas et ne change pas d'un élément à l'autre.
Pistes (non faites, hors mission, pour le pilote) : (a) déclencher localement, dès le tir, ce que l'écran sait déjà (le client connaît le touché et les dégâts 100 / 667 : son de kill, ligne « Éliminé », bulle du finisher...) et laisser le serveur réconcilier, ce qui supprime les ~130-160 ms perçus tout en respectant « kills instantanés » ; (b) étaler le travail de l'image du kill sur 2-3 images (UI, finisher, pièces, son) et pré-créer à l'avance les modèles/particules du finisher, les pièces et les lignes du fil/« Éliminé » pour supprimer l'image longue ; (c) mettre un affichage du ping (Stats.Network) en mode testeur pour relier les mesures au vrai ping du joueur.

## 9. Captures (hors dépôt)
Dossier : `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\`
1. `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\1_K1_tir_puis_kill_chronologie.png` - K1 : tir, retour local, 3 images sans rien, puis la réponse (+150 ms).
2. `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\2_K1_tout_arrive_dans_la_meme_image_n948_n949.png` - K1 : classement, fil des kills, ligne Éliminé + XP, bulle : avant (n948) / après (n949).
3. `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\3_K6_tir_tete_puis_kill_arbre.png` - K6 : tir à la tête, image longue de 50 ms, coup d'arme/caméra, arbre de Noël 2 images après.
4. `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\4_duree_des_images_autour_des_kills.png` - durée de chaque image de 13 à 26 s : chaque kill (ligne rouge) tombe sur une image longue.
5. `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\5_K4_tir_tete_puis_kill.png` - K4 : croix jaune + 667 immédiats, barre de vie pleine pendant 7 images, puis la réponse (+184 ms).
6. `C:\Users\User\AppData\Local\Temp\claude\s\580407864742\scratchpad\clip1\captures\6_K2_spectrogramme_tir_et_son_de_kill.png` - K2 : spectrogramme avec image du tir, son du tir, image du kill, son du kill.

Mesures brutes : `mesures_kills.csv` (même dossier que ce compte rendu).
Outils de mesure (hors dépôt) : `...\scratchpad\sheet.py`, `board.py`, `aud.py`, `stft.py`, `hud.py`, `dts.py`.
