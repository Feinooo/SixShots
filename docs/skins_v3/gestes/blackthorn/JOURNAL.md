# JOURNAL : gestes du bundle BLACKTHORN (couteau, puis Sheriff)

Commande : `docs/skins_v3/DIRECTION_ARTISTIQUE.md` §0, §2, §4. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`. Méthode reprise de `blender/skins_v2/andromeda/gestes/` (couteau d'une pièce, main en bloc) et `docs/skins_v2/gestes/switchback/` (Sheriff).
Planches et films de comparaison : dossier privé `SixShots_fichiers_prives/skins_v3/gestes_blackthorn/`, jamais ici.

## DURÉES FIGÉES : COUTEAU (2027-01-02)
`couteau/contacts.json` est sûr, l'atelier des sons peut partir. Sortie 0,67 s ; inspection 3,00 ; attente A 1,20 ; attente B 1,30 ; coups 0,78 (imposé) ; coupe 0,80 (imposé), `KT_Coupe` 0,46 s lancé à 0,34 s ; meule des kills 0,24 / 0,30 / 0,37 / 0,45 / 0,55 s.

## DURÉES FIGÉES : SHERIFF (2027-01-02)
`sheriff/contacts.json` est sûr, l'atelier des sons peut partir. Sortie 0,60 s (calée à 0,40, comme tous les Sheriffs ; la baïonnette claque ouverte à 0,30, fermée à 0,50) ; inspection 2,80 ; attente A 1,20 (un tour autour de l'index) ; attente B 1,20 (quatre crans) ; recharge 2,00 (imposée ; claque ouverte à 1,50, fermée à 1,70) ; kills : meule 0,18 / 0,22 / 0,27 / 0,33 / 0,40 s, CLAC à 0,20 / 0,24 / 0,29 / 0,35 / 0,42 s ; `ST_Tir_Meca` 0,20 ; `ST_Vide` 0,32.

## OÙ J'EN SUIS
- [x] vidéo lue image par image (60 par seconde), repères pointés en grand : `couteau/releve/reperes.txt`
- [x] trajectoires 3D du couteau (`couteau/releve/resoudre.py`), vérifiées en posant le contour sur les images (`superposer.py`) : écart moyen 5 à 8 px sur une image de 1280
- [x] gestes du couteau composés (`couteau/choregraphie.py` -> `gestes.py` -> `AnimsBlackthorn.lua`), contrôles au vert (`controle.txt`), vrai moteur d'accord avec le simulateur
- [x] couteau : film et planches côte à côte avec la vidéo (dossier privé), vraie peinture (`couteau/rendu.py`, `comparer.py ... peint=1`)
- [x] Sheriff : module, contacts, banc (`sheriff/banc/` : `gestes.py` écrit, `banc.py` prouve, `chocs.py` cherche les collisions, `rendu.py` et `planches.py` montrent)
- [x] Sheriff : planches (`sheriff/planches/`), film (dossier privé, `sheriff/banc/film.py`) ; `banc.py` TOUT PASSE, `chocs.py` zéro collision
- [x] NOTES.md (ce que le pilote branche)
- [ ] jamais vu dans Studio ; sons jamais écoutés avec les gestes ; force de la braise à régler en jeu

## Ce que dit la vidéo (images à 60 par seconde depuis le début de l'extrait)
- Sortie (2e lecture) 153 -> 196 : manche en haut et bec en haut à droite (face -w), la main se retourne vers 166-169 (le bout du pommeau passe face à nous), la lame jaillit en haut à gauche vue par le dos (170-178), se couche à plat (180-196).
- Repos : lame à gauche, pointe un peu plus haut, TRANCHANT EN HAUT, dents en bas, face +w.
- Inspection : 258 -> 272 la lame monte et passe par-dessus, 272 -> 284 elle bascule vers nous, 284 -> 300 prise inversée, 300 -> 342 le bras tourne, pose A (342-404), 404 -> 450 pose B (480), puis la vidéo REFAIT A et B ; sortie 713 -> 760. L'image 715 vaut la pose B : on y raccorde directement.
- Coup 1 : la lame traverse l'écran 870 -> 881 (elle sort en bas à gauche). Coup 2 : 1014 -> 1018 elle jaillit d'en bas à gauche, le poing s'arrête au centre jusqu'à 1027, repart en bas à droite, hors de l'écran vers 1039.

## Décisions (couteau)
- Six articulations à la prise (`PlaceX/Y/Z`, `Couche`, `Penche`, `Tour`), axe = attribut `AxePivot` (0,0,0) : les noms conseillés par l'agent du modèle (Avance, Bascule, Roulis, Pivot) ne suffisaient pas à suivre la vidéo au degré près.
- Poing = bloc sans doigts. Prise inversée (poses A, B, début de la sortie) : le manche s'enfonce dans le bloc, lame et garde restent dehors (`pris`).
- Coup 2 : pointe relevée de 10 degrés et main reculée de 0,32 stud sur le manche, sinon le bloc cachait la lame. Tout le reste : moins de 1 degré d'écart avec la vidéo.
- Le couteau est à droite dans la vidéo, plus au centre chez nous : coups décalés de 110 à 150 px vers la droite pour frapper au réticule, dans la fenêtre où le jeu touche.

## Décisions (Sheriff)
- Sortie à 0,60 s : seul `bloque` (0,40) retarde le tir ; la main fait jusque-là le trajet des autres premium. Ouverte plus tôt (0,06 à 0,20), la baïonnette claquait cachée derrière le canon.
- Baïonnette : angle multiplié par 0 dès la moitié de la visée. Tour de l'attente A penché à -45 degrés : à +45 le canon passait par le réticule.
- Étincelles d'un CLAC déjà dispersées à la naissance : parties du même point, elles dessinaient une flèche. Point chaud en trait le long du fil : rond, il faisait une boule.
- Braise : l'acier s'assombrit autour (`sombre` 0,75), sinon le rouge tourne au rose en plein soleil.

## Pièges
- Le FBX du couteau a été refait après les premiers réglages (garde plus fine, plus de sommets) : `points_modele.py`, puis `gestes.py`. Le seuil « on le verrait entrer » de `controler.py` est devenu 4 % des points hors manche (il était fixe, 12), vérifié en image.
- Images de la vidéo : image n du relevé = image n + 1 de ffmpeg.
- `simuler.py` `rot_vers` : un tour presque nul donnait NaN (corrigé). Forge : ne jamais s'arrêter sur une force nulle à la première image.
- Commandes : `bash py.sh gestes.py`, `bash py.sh controler.py`, `bash py.sh comparer.py <images> <sortie> <geste> ...` (BLACK_MAILLES = le npz écrit par `points_modele.py`).
