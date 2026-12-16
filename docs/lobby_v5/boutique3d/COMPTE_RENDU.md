# BOUTIQUE 3D (LOBBY v5) : compte rendu

**Fait** : une vitrine de boutique chic dans le pan Boutique (cap 104), dans l'emprise du PLAN v2 (u -12,5..9,8,
w -7..6, z 0..15). Portail graphite 22 x 15, filet or, niche voûtée en chêne, écran des offres, vedette qui tourne dans un
anneau, étagères avec de vraies caisses et de vrais revolvers, garde-corps de verre. Rendus : `blender/lobby/v5_boutique/rendus/`
(face, trois_quarts, vedette, de_loin). L'enseigne SHOP au-dessus est celle du LOBBY 3D (montrée en provisoire sur les rendus).
**Fichiers** (tous dans `blender/lobby/v5_boutique/` sauf le module) :
- `LV5_Boutique.fbx` + `boutique_donnees.json` (10 MeshParts, 14 884 triangles, 4 lumières, 0 texture : familles seulement) ;
- `boutique.py` (construction, relançable) ; `boutique_rendus.py` (rendus, arrière-plan) ; `LV5_Boutique.blend` (ma scène) ;
- `src/StarterPlayerScripts/ClientLobby/LobbyBoutique3D.lua` (Monde l'appelle déjà : `PIECES` de Monde.lua) ;
- patch `docs/lobby_v5/boutique3d/patchs/Monde.json` (une ligne : `outils.ouvrir`, pour qu'un clic sur l'écran ouvre la boutique).
**Pour le pilote** : insérer le FBX (`Import_Boutique`) et lancer l'installeur avec le JSON ; appliquer le patch Monde (facultatif).
Rien à envoyer d'autre (pas d'image, pas de son). Pour LOBBY 3D : creuser la niche (clé `niche` du JSON : u0 -11,04,
u1 8,36, z 0..13,3, prof 7,0, repère du PLAN) dans son mur ET sa collision ; `Rond_Boutique` à w = 10,5 (la lumière or vise là).
**Choix faits (sans question)** :
- Plus de plaque SHOP à moi ni de marqueur `Enseigne_Boutique` (PLAN v2 : c'est le LOBBY 3D) ; donc plus de patch LobbyMonde.
- Collisions (règle du lobby fermé) : 2 montants + linteau jusqu'à z 16 (1 stud de plus que le visuel, hors d'atteinte),
  garde-corps (dessus 3,25), vitre invisible du garde-corps jusqu'au linteau : personne n'entre dans la niche.
- Écran : les vraies offres, lues dans `C.PRODUITS` / `C.CAISSES` et filtrées par `Etat.produitVisible` (Noël, VIP, LUCK,
  couleurs, pièces, autres caisses, Premium, Starter Pack, 2X Coins). VIP, LUCK et couleurs apparaissent seuls dès que
  les patchs ÉCONOMIE sont appliqués. Pays restreint : ni caisse ni luck, ni à l'écran ni sur les étagères.
- Vedette : caisse de Noël, sinon une autre caisse, sinon une couleur, sinon une grosse pièce. Étagères : caisses à gauche,
  couleurs à droite (sinon les beaux skins des caisses en vente : Hollyquill, RGX Cyber, Water Gun, Gaia).
- Police Montserrat (repli Gotham). Attribut des marqueurs : `Stand = "Boutique"` (Monde lit `Piece` sur les pivots).
**Textes nouveaux (anglais exact)** : `Your VIP title, seen by everyone` ; `Better odds for LEGENDARY and MYTHIC` ;
`Yours forever`. Repris d'ailleurs : `Get {1} first` (ÉCONOMIE), `WINTER 2026`, `NEW!`, `BEST VALUE`, `ONE TIME ONLY`,
`R$ {#1}`, `{1} COINS`, les noms des produits et des caisses et leurs accroches.

**À vérifier en Play** :
1. La vitrine est dans le mur, sans trou vers dehors ; on ne peut ni entrer dans la niche ni grimper sur le portail.
2. L'écran change d'offre toutes les 5,5 s (glisse, reflet, points) ; les prix sont les bons ; les textes sont traduits.
3. La caisse vedette tourne et flotte dans l'anneau (qui tourne en toupie) ; caisses et revolvers sur les étagères, à
   l'endroit (canon à droite, flanc vers la place) ; si une caisse est de dos : tourner de 180° dans `poser`.
4. Barre de commande (client), `Et = require(game.Players.LocalPlayer.PlayerScripts.ClientLobby.Etat)` :
   `Et.action("Test", "restreint")` -> plus de caisse ni de luck ; `Et.action("Test", "vip", true)`
   -> la diapo VIP disparaît. En match : plus rien ne bouge ; au retour : tout repart.
5. Clic sur l'écran (après le patch) : la boutique s'ouvre au bon onglet. Si le clic ne passe pas, mettre `CanQuery = false`
   sur la collision `vitre_invisible`.
6. Perfs : 10 MeshParts, 5 émetteurs, rien n'est animé à plus de 170 studs de la caméra.
