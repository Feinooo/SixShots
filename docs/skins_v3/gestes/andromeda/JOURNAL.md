# JOURNAL : gestes du bundle ANDROMEDA v3 (karambit, puis Sheriff), à la vraie vitesse

Commande : `docs/skins_v3/DIRECTION_ARTISTIQUE.md` §0, §1, §4. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`. Repris de `blender/skins_v2/andromeda/gestes/` et `docs/skins_v2/gestes/andromeda/`.
Planches et films de comparaison : dossier privé `SixShots_fichiers_prives/skins_v3/gestes_andromeda/`, jamais ici.

## COUTEAU : DURÉES FIGÉES (2 janvier, 8 h 54) → `couteau/contacts.json`
Sortie 0,60 ; inspection 3,30 ; attente A 1,30 ; attente B 1,50 ; coups 0,78 / 0,78 / 0,80 (imposés). Souffles des coups : 0,045 et 0,100 s ; coupe 0,130 puis l'anneau à 0,285.

## SHERIFF : DURÉES FIGÉES (2 janvier, 9 h 04) → `sheriff/contacts.json`
Sortie 0,60 (calée à 0,40, comme tous les Sheriffs) ; inspection 3,00 ; attente « le tour » 1,30 ; attente « la griffe » 1,20. Recharge, kills, tir : instants de la v2, rien à refaire.

## Le minutage (mesuré, pas estimé)
- Le ralenti est à **35 %** de la vraie vitesse : rapport 2,857. Appariement image par image des deux vidéos : pentes 2,844 (sortie), 2,881 (début de l'inspection), 2,859 (fin), résidus 0,3 à 0,4 image.
- **85,7 images du relevé v2 = 1 seconde réelle** (`VRAI` dans `couteau/choregraphie.py`). Tous les gestes du couteau sont écrits en images du relevé puis placés dans le temps.
- L'inspection entière du relevé (images 10 à 291) à la vraie vitesse dure 3,28 s : les 3,30 s demandées, sans rien accélérer ni couper.
- La sortie v2 traînait : tour fini à 0,60 s puis 0,25 s de lenteur. v3 : tour en 0,36 s, lame calée à 0,50.
- Coups v2 : lame 0,21 s à l'écran ; vidéo 0,16 ; v3 0,12 à 0,14.

## Décisions
1. Sortie du couteau : la commande (0,60 s) est un cinquième plus vive que la vidéo (0,735 s). Mêmes instants, resserrés à 0,81. L'inspection et les coups tombent sur la vidéo (25, 11 et 15 ms d'écart au pire).
2. Le Sheriff tourne autour de l'anneau de sa crosse, l'arme de profil (main tournée de 45 degrés) : on voit la roue entière. De face, le canon passait devant l'oeil et l'arme sortait de l'écran pendant 0,1 s.
3. Pendant le tour, l'anneau glisse de la paume au doigt tendu (`PRES`, 0,53 stud sur le côté) : c'est le plus petit écart où l'arme ne traverse jamais l'avant-bras.
4. Main de la sortie et de l'attente : le profil au départ, presque droite (0,22 rad) quand l'arme passe le long du bras, sinon elle le traverse (le bras du jeu ne suit la main que pendant l'inspection).
5. Le tour part vif et s'arrête net (`ARRET` : encore 45 % de sa vitesse à l'arrivée) ; la griffe aussi (`claque`), avec un rebond de 7 degrés.
6. Cartouche tirée : chambre vide (les balles partent une par une), comme SWITCHBACK ; les six douilles sont là dès que le barillet s'ouvre.

## Tours d'autocritique (sur images)
1. Sheriff, tour de face : illisible, canon dans l'oeil. -> profil.
2. L'arme passait sous l'écran de 0,18 à 0,25 s à la sortie, et l'anneau tournait sous le poing. -> main plus haute et plus loin, anneau au bout du doigt.
3. La crosse et le barillet traversaient l'avant-bras (sortie : 15 images, attente : 9). -> décision 4, zéro image à la sortie.
4. Traînée d'étoiles coupée avant la fin (22 étoiles, toutes reprises en route) -> plus espacées quand la griffe va vite.
5. Couteau relancé en plein tour (V, V) : 617 px d'une image à l'autre -> rattrapage en 0,16 s au lieu de 0,12 ; jamais plus vite que la sortie elle-même.

## OÙ J'EN SUIS
- [x] `couteau/` : gestes, contacts, `controle.txt` (rien à voir)
- [x] `sheriff/` : module, contacts, `banc/controle.txt` (tout passe)
- [x] planches et films (dossier privé)
- [x] `NOTES.md`
- [x] dernier passage (2 janvier, 9 h 43) sur l'export du Sheriff de 9 h 34 : pivots, module et contacts inchangés, tout passe ; 13 films et 11 planches écrits ; chaque geste regardé au moins une fois, sur son film ou sur sa planche. Films du Sheriff : peinture encore provisoire de l'agent du modèle.

## Relancer
- `couteau/` : `points_modele.py <mailles.npz>` (si le FBX change), `gestes.py` (3 min), `controler.py` (2 min, avec `verif_moteur.py`) ; `minutage.py` (le rapport ralenti / réel).
- `sheriff/banc/` : `bash fait.sh <dossier> <scènes>` (recolle le module depuis `tete.lua`, écrit les gestes et les contacts, dessine), puis `banc.py` (1 min 20) ; `bras.py` : l'avant-bras seul.
- `film.py <images de la vidéo> <dossier privé> [planches] [geste ...]` : films et planches côte à côte (2 s par image).
