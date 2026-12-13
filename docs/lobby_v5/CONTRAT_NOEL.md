# Contrat : agent NOËL (la déco de Noël du lobby) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§5),
`docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), le prompt §6, l'état des lieux §C.7 (le Noël v4 : sapin, socle rouge
de la CHRISTMAS CRATE, cadeaux, sucres d'orge, guirlandes, écran HOLLYQUILL ; secteur « Noel » ; code
`blender/lobby/monde_v4/lobby_v4.py`, `src/StarterPlayerScripts/ClientLobby/Monde.lua`). Plan v5 :
`docs/lobby_v5/lobby3d/PLAN.md` (quand il existe : emplacement du sapin, du socle de la CHRISTMAS CRATE, des murs
libres) ; d'ici là, pars du plan v4 (sapin au nord-ouest près des caisses, socle Noël à côté).

Tes fichiers : `blender/lobby/v5_noel/`, `docs/lobby_v5/noel/`, scène `LV5_Noel` (préfixe `LV5_Noel_`), le module
client NEUF `src/StarterPlayerScripts/ClientLobby/LobbyNoel.lua`.

## Ce que veut le user
> « Fais plus de déco de Noël dans le lobby. Mais pour le lobby, fais quelque chose de moderne, vraiment. »
Prompt §6 : le lobby doit vraiment **sentir Noël** (événement jusqu'au 6 janvier 2027), dans la nouvelle DA moderne :
lumières, neige, sapin, guirlandes, cadeaux... **beau et festif, pas chargé**. Tout ce qui est Noël reste **facile à
retirer** après les fêtes.

## Ce que tu fais
- Un **grand sapin moderne** (pièce forte : stylisé, élégant, plein de petites lumières blanc chaud qui scintillent,
  quelques boules rouge velours / or / verre, une étoile ou un astre lumineux au sommet ; jusqu'à ~22 de haut, le dôme
  est au-dessus), des **cadeaux** élégants au pied, des **guirlandes de lumières** blanc chaud (le long du haut des
  murs, autour des stands importants, en rideaux lumineux), des **couronnes** modernes, un peu de **neige** (au sol par
  endroits, sur les rebords) et l'ambiance autour du socle de la CHRISTMAS CRATE (le socle lui-même = agent LOBBY 3D ;
  coordonne par PLAN.md). Moderne : formes nettes, lumière, matières (verre, velours, or brossé), PAS de cartoon.
- **Ce qui vit** (module `LobbyNoel.lua`, INTERFACES §5) : scintillement doux des guirlandes et du sapin (peu coûteux :
  quelques Neon / PointLights animés en couleur ou transparence, pas des centaines de lumières), neige qui tombe dehors
  (au-dessus du dôme : coordonne avec l'agent DÔME qui décrit l'émetteur dans son JSON, ou fais-le toi-même), un léger
  tintement de clochettes de temps en temps près du sapin (fait maison ou Creator Store, facultatif). Arrêté en match.
- **Tout ce qui est à toi porte `secteur = "Noel"`** dans ton JSON (le code le retire après `C.NOEL.FIN`, comme
  aujourd'hui avec le secteur « Noel ») ; le module ne fait rien après la fin de l'événement (`LobbyCommun.C.noelActif()`).
- **Collision** : le sapin et les cadeaux ne servent pas de marches (prompt §5) ; tout dans ton JSON.
- Perfs : <= 15 MeshParts, <= 20 000 triangles, <= 6 lumières, <= 6 émetteurs.

## Livrables
`blender/lobby/v5_noel/` : `noel.py`, `LV5_Noel.fbx`, `noel_donnees.json`, textures, `LV5_Noel.blend`, `rendus/`
(`sapin.png`, `ambiance_1..3.png` avec le lobby de l'agent LOBBY 3D quand il existe, `nuit.png`) ;
`ClientLobby/LobbyNoel.lua` ; `docs/lobby_v5/noel/COMPTE_RENDU.md`. Auto-critique (3 tours) : ça sent Noël ?
moderne et élégant ? pas chargé ?
