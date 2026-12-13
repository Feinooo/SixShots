# Contrat : agent DÔME (tout ce qui est au-dessus de la tête + le ciel du lobby) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§5),
`docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), le prompt §5 et l'état des lieux §C.4 / §C.5. Le toit v4 :
`blender/lobby/monde_v4/lobby_v4.py` (section toit, `PANS`, `polygone()`), rendus `plafond.png`, `aerien.png`.
Plan v5 (quand l'agent LOBBY 3D l'a écrit) : `docs/lobby_v5/lobby3d/PLAN.md` ; d'ici là, garde l'enceinte v4 (14 pans,
mêmes caps et apothèmes) avec le **haut des murs à z = 20**.

Tes fichiers : `blender/lobby/v5_dome/` (+ `docs/lobby_v5/dome/`), scène `LV5_Dome`, préfixe `LV5_Dome_`.

## Ce que veut le user
> « Je veux que tu améliores le dôme du lobby, donc la partie toit du lobby, genre tout ce qui est décor au-dessus de
> la tête. » + le lobby doit être FERMÉ (on ne s'échappe pas par le haut).

## Ce que tu fais
- **Le dôme** et tout ce qui est au-dessus de z = 20, dans la nouvelle DA « salon d'hiver » : quand on lève les yeux,
  c'est beau (structure, lumière, ciel, vie). Idée de départ (libre à toi de faire mieux) : une grande coupole de verre
  à fines nervures graphite / champagne qui s'élève depuis le haut des murs (un anneau lumineux de raccord), un oculus
  au sommet avec un grand anneau de lumière suspendu (ou une sculpture lumineuse) qui tourne très lentement, des
  suspensions modernes, de la neige posée sur les bords extérieurs du verre. Le ciel d'hiver et la neige qui tombe
  se voient à travers le verre.
- **Ce qui vit** (animé par le code) : nomme `Anim_Dome_<Nom>` les pièces à animer, avec leur marqueur de pivot, et
  décris dans ton JSON l'axe, l'angle, la durée. Lumières : marqueurs + `lumieres` (format INTERFACES §5). L'ancienne
  cascade de rallumage des lampes au retour de match (`Lumiere_Toit_*`, Lumiere.lua) : garde des marqueurs
  `Lumiere_Toit_1..12` (ou dis à l'agent MONDE comment faire mieux).
- **Fermeture** : le dôme a une **collision continue et étanche** (aucun trou, raccord avec le haut des murs à z = 20,
  vérifié) : personne ne sort par le haut, personne ne se tient sur une nervure. Publie ces collisions dans ton JSON.
- **Le ciel du lobby** (aujourd'hui on y voit le ciel de la dernière map) : heure bleue d'hiver (DA.md). Fais une
  skybox maison : 6 images (Bk, Dn, Ft, Lf, Rt, Up) 1024 x 1024 rendues dans Blender en arrière-plan (ciel dégradé,
  étoiles discrètes, lueur chaude pâle à l'horizon, montagnes enneigées lointaines, aurore légère si c'est beau), +
  les réglages de lumière conseillés pour Roblox (Ambient, OutdoorAmbient, Brightness, ClockTime, Atmosphere,
  ColorCorrection, Bloom) dans `ciel.json`. L'agent MONDE applique le ciel au lobby et rend celui de la map en match.
  Vérifie la convention d'orientation des faces d'un objet Sky Roblox (docs) pour que l'horizon soit raccord.
- **Neige qui tombe dehors** : décris l'émetteur (zone au-dessus du dôme, couleur, taille, vitesse, quantité,
  texture si besoin) dans ton JSON (`effets`) : l'agent NOËL / MONDE l'installe.
- **Perfs** : <= 30 000 triangles, <= 25 MeshParts, verre = peu de grandes pièces, <= 6 lumières.

## Livrables (dans `blender/lobby/v5_dome/`)
`dome.py` (direct + headless), `LV5_Dome.fbx`, `dome_donnees.json` (INTERFACES §5), `ciel/` (6 PNG + `ciel.json`),
textures éventuelles, `LV5_Dome.blend`, `rendus/` (`plafond.png` = vue du joueur qui lève les yeux depuis le centre,
`plafond_bord.png` depuis un bord, `exterieur.png`, `ciel.png` = vue large du ciel seul, et avec le lobby de l'agent
LOBBY 3D quand il existe : `ensemble.png`), `verifs.txt` (étanchéité, triangles), `COMPTE_RENDU.md`.
Au moins 3 tours d'auto-critique : beau quand on lève les yeux ? moderne et cohérent avec la DA ? fermé ?
