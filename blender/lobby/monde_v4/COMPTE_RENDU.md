# LOBBY v4 — agent LOBBY 3D (2026-12-12, nuit)

**Fait** : la v3 (même plan, mêmes zones, mêmes couleurs) montée d'un cran, et le **portail PLAY à deux états**. Construit en direct dans la scène `LV4_Lobby` du Blender du user (préfixe `LV4_`), exporté en arrière-plan. Contrôles et rendus relus (3 tours d'autocritique : lames bleues qui se confondaient avec la tour -> acier ; faces superposées -> 0 ; vues recadrées).
- **Portail PLAY** : un **diaphragme à 6 lames** en spirale au fond du barillet (blanches devant, acier derrière, nervure en relief). Fermé = l'ouverture est bouchée (contrôlé : 0 trou). Ouvert = chaque lame tourne de **+50°** autour de son pivot et rentre dans le barillet et la tour (contrôlé sur toute la course). Les **4 chambres** = le **voyant** (`Portail_Jouer_Voyant`, néon). Vortex **derrière** les lames, barrière invisible au niveau des lames, seuil d'entrée **devant** (on peut l'atteindre fermé : message du code ; ouvert : on rejoint).
- **Finitions** : lambris + cimaise blanche à filet d'or + étoiles sur la corniche (tout le tour), rivets d'or (PLAY, RANKED, chambres), socles de caisses = barillets chargés de 6 balles + pied d'or + 2e liseré, vitrine de l'inventaire en **colonnes de verre** à cœur lumineux, soleil qui tourne, coupe du podium qui tourne, **tapis rouge** au podium, **7 étoiles de shérif** incrustées au sol, 2 **cactus en pot** sur le comptoir du SHOP, Noël : **guirlande à ampoules** au-dessus des caisses, **2 sucres d'orge**, étoile du sapin qui tourne (tout le Noël a `Secteur = Noel`).
- **Moins de MeshParts** : les 18 panneaux = 1 seul `Fond_Panneaux` (les Part-marqueurs du même nom restent, le code dessine dessus comme avant) ; enceinte + tambour dans « Centre ».

**Fichiers** (`blender/lobby/monde_v4/`) : `Map_Lobby_v4.fbx`, `lobby_donnees.json`, `lobby_installer.lua` (+ `lobby_installer_gen.py`), `lobby_v4.py` (plan + construction), `lobby_v4_rendus.py`, `lobby_v4_verifs.py`, `verifs.txt`, `rendus/*.png`. **Aucune texture neuve** (images GRIDLOCK déjà en ligne). **Aucun patch** (rien touché hors de mon dossier). **Aucun texte affiché nouveau** dans le modèle.

**Budget** : 61 MeshParts (max 80), 88 720 triangles (max 130 000), plus grosse pièce 7 812 (Blanc_Centre) (max 15 000), 133 collisions (max 260), 84 marqueurs (les 73 de la v3 sont tous là). 12/12 apparitions, 7/7 zones, 4/4 ronds, 0 passage < 4 studs, 0 face superposée.

**Pour le pilote** : 1) envoyer `Map_Lobby_v4.fbx`, l'insérer dans ServerStorage sous le nom `Map_Lobby_v4` ; 2) lancer `lobby_installer.lua` en mode Edit -> `ServerStorage.MapLobby_v4` (Visuel / Collisions / Marqueurs) ; 3) le mettre à la place du lobby v3 comme d'habitude.
Attributs posés par l'installeur : `Marqueur_Pivot_Lame_1..6` -> `Lame`, `OuvertureAxe` = (0,1,0) (axe Y du marqueur = vers la place), `OuvertureAngle` = 50, `OuvertureDuree` = 0.9, `OuvertureDecalage` = 0 (choix : les 6 lames bougent ENSEMBLE, comme un vrai diaphragme ; c'est la seule course contrôlée sans chevauchement ; une cascade n'est pas vérifiée). `Marqueur_Pivot_Soleil_Inventaire` / `_Coupe_Podium` / `_Etoile_Sapin` -> `Piece`, `Axe` (0,1,0), `Angle` 360, `Deplacement` (0,0,0), `Duree` 40 / 16 / 7, `VaEtVient` false (= tour complet en boucle), `Phase` 0 (+ `Secteur = Noel` pour le sapin). `Lumiere_Portail_Jouer` = place d'une petite lampe dans la chambre.

**À vérifier en jeu** : lames fermées hors match, ouvertes en match (sans dépasser du barillet) ; barrière solide hors match ; voyant rouge / vert ; on entre bien dans le seuil fermé (message) et ouvert (on rejoint) ; colonnes de verre lisibles ; ombres du toit. Essai des lames (barre de commande, en Play côté serveur ou en Edit) :
```lua
local L = workspace:FindFirstChild("MapLobby_v4", true) or game.ServerStorage.MapLobby_v4
for i = 1, 6 do
	local mk = L.Marqueurs["Marqueur_Pivot_Lame_" .. i]
	local lame = L:FindFirstChild(mk:GetAttribute("Lame"), true)
	local rel = mk.CFrame:ToObjectSpace(lame.CFrame)
	lame.CFrame = mk.CFrame * CFrame.fromAxisAngle(mk:GetAttribute("OuvertureAxe"), math.rad(mk:GetAttribute("OuvertureAngle"))) * rel
end
```
