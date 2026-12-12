# LOBBY v3 — 3D (agent LOBBY 3D, 2026-12-12)

1. **Fait** : la v2 améliorée, même plan. **Toit ouvrant** : tambour blanc à fenêtres cintrées posé sur l'enceinte, sous-face BLANCHE, 14 fermes bleues, 12 lampes, anneau orange autour d'une ouverture de 46 studs au-dessus de la place, 2 volets orange coulissés sur 2 rails gris (fente de ciel de 29 x 46). Reste clair : même au soleil bas, la vue d'apparition change à peine.
2. **PLAY** = un barillet orange géant dressé (le passage = la chambre centrale, 4 chambres lumineuses, cannelures), 2 cartouches géantes, écran d'état sur la couronne. **RANKED** = même famille, violet + or, toujours fermé par sa grille d'or ronde (pièces « Grille »).
3. **SETTINGS et DAILY REWARDS retirés** (géométrie, enseignes, marqueurs). À leur place : un PODIUM des champions (1-2-3, coupe géante, étoiles) et une FONTAINE avec un revolver d'or en volume qui verse un filet d'eau.
4. **INVENTORY** : plus d'armes au mur. Vitrine ronde (scène à 2 étages, rambarde d'or, soleil de rayons, barre de lumière, anneau d'or) : `Presentoir_Arme` au centre dans l'alcôve, `Presentoir_Couteau` (gauche) et `Presentoir_Collection` (droite) devant. Il y a la place pour un Sheriff agrandi 2,2 fois qui tourne.
5. **4 ronds** incrustés (Ø 7,6, relief 0) devant SHOP, INVENTORY, BATTLE PASS, CRATES. Socles des caisses à étages (tambour cannelé, liseré néon de la couleur de la caisse). Bord de la place en **pente douce** (16°, 32 rampes WedgePart).
6. **Chiffres** : 72 MeshParts (max 75), 60 914 triangles (max 120 000 ; plus grosse pièce 5 424), 133 collisions (max 260), 73 marqueurs, 0 face superposée. 12/12 apparitions, 7/7 zones et 4/4 ronds atteints à pied, 0 passage < 4 studs. Toit hors d'atteinte (16,8 studs de marge) et au-dessus de la caméra au zoom maxi (5 studs de marge).
7. **Fichiers** (tous dans `blender/lobby/monde_v3/`) : `lobby_v3.py`, `lobby_v3_rendus.py`, `lobby_v3_verifs.py`, `Map_Lobby_v3.fbx`, `lobby_donnees.json`, `lobby_installer_gen.py` -> `lobby_installer.lua`, `verifs.txt`, `rendus/*.png`. Aussi construit en direct dans la scène Blender `LV3_Lobby`.
8. **À installer** : insérer `Map_Lobby_v3.fbx` dans ServerStorage sous le nom `Map_Lobby_v3`, lancer `lobby_installer.lua` (mode Edit) -> `ServerStorage.MapLobby_v3` (Visuel / Collisions / Marqueurs), puis renommer en `MapLobby`. **Aucune nouvelle texture** (images de GRIDLOCK déjà en ligne).
9. **Ailleurs (pilote)** :
   - `Presentoir_Arme` MANQUAIT dans les marqueurs de la v2 (le présentoir n'a jamais rien montré) : il y est maintenant.
   - Plus de `Marqueur_Zone_Recompenses` / `_Reglages` ni d'enseignes Reglages / Recompenses : retirer ces zones de `LobbyMonde.lua` (M.ZONES).
   - Couleurs : le rond du SHOP est rose et celui du BATTLE PASS cyan, comme leurs stands (dans `M.ZONES`, Boutique est vert et Passe doré). À harmoniser côté code si on veut.
   - Nouvelles clés JSON : `ronds`, `vortex`, `ecrans_portails`, `presentoirs`, `puits_lumiere`, `lumieres_toit`, `toit`.
10. **Textes nouveaux** : aucun dans la 3D. Seuls les textes des rendus sont provisoires (« MATCH LIVE ON SANDBAR - 2:31 », « JUMP IN! » : l'écran d'état est écrit par le code MONDE).
11. **À vérifier en jeu** :
    - le sens des rampes (côté haut vers le centre) ;
    - les ombres du toit (`Secteur = Toit`) et la lumière des `Lumiere_Toit_*` (le rendu est optimiste : lampes Cycles) ;
    - le bas des disques vortex passe sous le sol (il est caché ; attribut `SousLeSol`) ;
    - la caméra contre les fermes ;
    - le Sheriff agrandi dans l'alcôve ;
    - un coin ouvert de 2,5 studs entre la tour PLAY et le barillet RANKED.
