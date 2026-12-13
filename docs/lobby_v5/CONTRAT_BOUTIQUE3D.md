# Contrat : agent BOUTIQUE 3D (le coin boutique du lobby) — LOBBY v5

Lis d'abord : `docs/lobby_v5/COMMUN.md`, `docs/lobby_v5/DA.md`, `docs/lobby_v5/INTERFACES.md` (§3 luck, §4 VIP, §5
pièces), `docs/lobby_v2/REGLES_BLENDER.md` (OBLIGATOIRE), le prompt §13, l'état des lieux §C.6 (la niche v4 :
`blender/lobby/monde_v4/lobby_v4.py`, rendus `details_3.png`, `oeil_est.png`) et §F.2 (le menu SHOP). Plan v5 :
`docs/lobby_v5/lobby3d/PLAN.md` (quand il existe) ; d'ici là, la boutique garde son pan v4 (cap 104, apothème 48,
est ; emprise ~22 de large ; une niche peut entrer de 7 dans le mur et la boutique avancer de ~6 vers la place ;
hauteur jusqu'à 18). Le rond au sol `Rond_Boutique` (ouvre le menu SHOP quand on marche dessus) reste devant
(code : `Zones.lua`).

Tes fichiers : `blender/lobby/v5_boutique/`, `docs/lobby_v5/boutique3d/`, scène `LV5_Boutique` (préfixe
`LV5_Boutique_`), le module client NEUF `src/StarterPlayerScripts/ClientLobby/LobbyBoutique3D.lua`.

## Ce que veut le user
> « Je veux aussi que la boutique dans le lobby, au visuel, soit beaucoup plus attractive. »
Prompt §13 : elle doit **donner envie** : mise en avant, belles images, vie, brillance, hiérarchie claire. Elle
accueille les nouveautés (luck, VIP, couleurs à 10 Robux). Aujourd'hui : une niche rose immobile, sans lumière, sans
vie.

## Ce que tu fais
- Une boutique moderne et désirable dans la DA « salon d'hiver » : vitrine lumineuse, présentoirs en verre, une
  pièce vedette bien éclairée qui tourne (un hologramme ou un écran qui fait défiler les offres : luck, VIP, caisses,
  pièces, une couleur RGX), une grande enseigne SHOP lumineuse (police moderne), des reflets, un peu de brillance qui
  bouge (balayage de lumière sur le verre, étincelles discrètes), une hiérarchie claire (une offre vedette, le reste
  autour). Pas de faux prix ni de fausse promesse en 3D : les textes viennent du code et disent vrai.
- **Ce qui vit** : ton module `LobbyBoutique3D.lua` (INTERFACES §5) : rotation de la vedette, écran qui fait défiler
  les offres (SurfaceGui : images et noms des vraies offres lues dans `LobbyCommun.C.PRODUITS` / `C.CAISSES`, prix en
  Robux venant des mêmes tables ; textes en anglais, traduits par le jeu ; aucune offre aléatoire montrée à un joueur
  des pays restreints : utilise `Etat.produitVisible`), balayage de lumière, petites étincelles. Arrêté en match.
- Les caisses 3D existent déjà (`ReplicatedStorage.LobbyCaisses.<Id>`, modèles) et les armes aussi
  (`ReplicatedStorage.ArenaModeles.Sheriff_<id>`) : tu peux en poser des copies sur tes présentoirs depuis ton module
  (ancrées, sans collision, sans script).
- **Collision** : comptoir et présentoirs ne servent pas de marche pour monter haut (prompt §5) ; tout dans ton JSON.
- Perfs : <= 15 MeshParts, <= 20 000 triangles, <= 4 lumières, <= 6 émetteurs.

## Livrables
`blender/lobby/v5_boutique/` : `boutique.py`, `LV5_Boutique.fbx`, `boutique_donnees.json`, textures, `LV5_Boutique.blend`,
`rendus/` (`face.png`, `trois_quarts.png`, `vedette.png`, `de_loin.png` vu depuis les apparitions : donne-t-elle
envie de loin ?) ; `ClientLobby/LobbyBoutique3D.lua` ; `docs/lobby_v5/boutique3d/COMPTE_RENDU.md` (+ liste de
contrôle en Play, textes nouveaux).
