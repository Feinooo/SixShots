# LOBBY v5 : interfaces communes (fixées par le pilote ; tout le monde les respecte)

## 1. Les raretés (FAIT par le pilote au début de la mission, dans `LobbyCommun.C.RARETES`)
Même nombre de rangs qu'avant (1..8) : les tables « par rang » (ouverture des caisses) restent valables. Les ids
changent (aucune rareté n'est sauvegardée chez un joueur : pas de migration).

| Rang | id | Nom affiché | Couleur (RGB) | Était |
|---|---|---|---|---|
| 1 | `COMMON` | COMMON | gris argent 160, 168, 182 | STANDARD |
| 2 | `RARE` | RARE | vert 60, 205, 95 | UNCOMMON |
| 3 | `VERY_RARE` | VERY RARE | bleu 50, 135, 255 | RARE |
| 4 | `EPIC` | EPIC | violet 165, 85, 255 | EPIC |
| 5 | `LEGENDARY` | LEGENDARY | or orangé 255, 170, 30 | LEGENDARY |
| 6 | `MYTHIC` | MYTHIC | rouge 255, 45, 70 | MYTHIC (était vert néon) |
| 7 | `LIMITED` | LIMITED | nacre 255, 238, 205 + dégradé rouge / or / vert sapin ; mention « WINTER 2026 » | LIMITED |
| 8 | `SEASON1` | SEASON 1 | rose 255, 70, 200 + dégradé cyan / rose / or | SEASON1 |

- Toujours passer par `C.RARETE[id]` (couleur, nom, rang, degrade) et les aides de `Style.lua` (couleurRarete,
  peindreRarete, pastilleRarete) : **aucune couleur ni aucun nom de rareté écrit en dur ailleurs**.
- `C.NOEL.MARQUE = "WINTER 2026"` : un Hollyquill numéroté affiche « WINTER 2026  #37 / 100 ».
- Le badge de la CHRISTMAS CRATE (ex-« VERY RARE », devenu ambigu) affiche « WINTER 2026 ».
- Rareté des skins : COMMON Service, Frontier ; RARE Marshal, Ironclad ; VERY RARE Tactical ; LEGENDARY Gaia ; MYTHIC
  RGX Cyber (et ses couleurs), Water Gun ; SEASON 1 Wyrmfire ; LIMITED Hollyquill. Les lots gardent leur rang.

## 2. Les couleurs de skin à 10 Robux (« variantes »)
Une **couleur** d'un skin (ex. RGX Crimson, couleur du RGX Cyber) est un objet de `C.OBJETS` avec :
- `base = "<id du skin de base>"` (ex. `base = "RGX_Green"`), `source = "couleur"`, même `rarete` que sa base ;
- `produit = "COULEUR_<id>"` : la clé d'un produit Robux de `C.PRODUITS` de `type = "couleur"`, `objet = "<id>"`,
  `robux = 10`, `unique = true` (jamais `aleatoire`) ; son ID Roblox dans `C.ID_PRODUITS`.
- Aides dans `LobbyCommun` (écrites par l'agent ÉCONOMIE) : `C.baseDe(id)` (id de base ou nil), `C.couleursDe(baseId)`
  (liste ordonnée des couleurs d'un skin), `C.estCouleur(id)`, `C.peutAcheterCouleur(possede, id)` (possede(id) ->
  bool ; vrai seulement si on a la base et pas déjà la couleur).
- Règles : une couleur ne s'obtient QUE par son produit à 10 Robux (plus dans les caisses, le passe, les offres, le
  skin shop ; l'admin peut toujours en donner pour tester). **Il faut posséder la base** pour l'acheter (le client ne
  propose jamais l'achat sans la base et le serveur refuse de lancer l'invite d'achat ; si un reçu arrive quand même,
  il livre la couleur : on ne vole jamais un achat) et pour l'**équiper**. On peut en voir l'**aperçu** sans rien
  posséder. Les joueurs qui ont déjà une couleur la gardent.
- Possession : comme avant, `d.skins[id] = true`. Ajouter une couleur plus tard = une ligne dans `C.OBJETS`, une
  dans `C.PRODUITS`, le produit Roblox créé, le modèle `ArenaModeles.Sheriff_<id>`, la ligne SKINS du serveur.
- Côté client : `Et.acheter("COULEUR_<id>")` (Etat.lua) lance l'achat ; `Et.produitVisible` le montre partout.

## 3. La luck (chance des caisses)
- Données joueur : `d.luck = { perm = <multiplicateur permanent ou nil>, temp = <multiplicateur>, fin = <os.time() de
  fin> }`. Luck active = `C.luckActive(d.luck, maintenant)` = le **plus fort** des deux (permanent, ou temporaire si
  `fin > maintenant`) ; jamais d'empilement ; plafond `C.LUCK.MAX`.
- Effet (formule unique, `C.chances(caisseId, indispo, luck)`) : les raretés de rang >= `C.LUCK.RANG_MIN` (LEGENDARY
  et au-dessus) ont leur part multipliée par la luck ; la rareté la plus commune de la caisse absorbe la différence ; la
  somme reste 100 %. Les chances affichées sont TOUJOURS celles de ce calcul avec la luck du joueur (règle Roblox :
  « les nouvelles chances doivent s'afficher quand la luck est active »).
- Publié au client dans l'attribut `Lobby` (JSON) du joueur : `luck = { m = <luck active>, fin = <fin du temporaire ou
  nil>, perm = <permanent ou nil> }`.
- Achats : produits Robux de `type = "luck"` (`mult`, `duree` en secondes ou `perm = true`), **`aleatoire = true`**
  (une luck achetée est un « objet qui modifie une probabilité » : règles des objets aléatoires payants, cachée et
  refusée dans les pays restreints). Le détail (formules, prix) : contrat ÉCONOMIE, à valider par le user.
- S'applique à TOUTES les ouvertures (achetées, gagnées, OPEN FREE, OPEN ALL). L'admin peut en donner.

## 4. Le VIP
- Un **game pass** `VIP` (`C.PRODUITS` : `cle = "VIP"`, `type = "gamepass"`). Le serveur vérifie la possession à
  l'arrivée et à l'achat (comme 2X COINS). Attribut joueur `VIP = true` (lu par tous les clients) + `vip = true` dans
  l'attribut `Lobby`.
- Au lobby : un titre **VIP** vraiment stylé au-dessus du pseudo, vu par tout le monde. En match : rien qui aide à
  gagner (pas de titre par-dessus la barre de vie du match). Un tag VIP dans le chat est permis.

## 5. Le format des pièces du lobby 3D (agents LOBBY 3D, DÔME, FONTAINE, PODIUM, BOUTIQUE 3D, NOËL)
- **Même repère pour tous** : celui du lobby. Blender : x = est, y = nord, z = haut, origine = centre du dessus du sol
  de la place (z = 0 = le sol), 1 unité = 1 stud. Roblox = (x, z, -y). L'enceinte garde le plan de la v4 (14 pans,
  mêmes caps et apothèmes que `PANS` dans `blender/lobby/monde_v4/lobby_v4.py`) sauf si l'agent LOBBY 3D en décide
  autrement et le publie dans `docs/lobby_v5/lobby3d/PLAN.md`.
- **Hauteur du haut des murs : 20 studs** (z = 20). Tout ce qui est au-dessus (dôme, toit, ciel) = agent DÔME. Tout ce
  qui est au sol et sur les murs jusqu'à 20 = agent LOBBY 3D, sauf les pièces maîtresses.
- Chaque pièce = son FBX exporté **avec la même origine que le lobby** (les objets sont déjà à leur place), plus un
  `<piece>_donnees.json` :
  ```
  { "piece": "Fontaine", "fbx": "LV5_Fontaine.fbx",
    "objets": { "<nom de l'objet>": { "famille": "ivoire", "attributs": { ... }, "secteur": "Noel" (option) } },
    "collisions": [ { "t": "box"|"cyl"|"wedge", "c": [x,y,z], "s": [sx,sy,sz], "r": [rx,ry,rz] } ],   -- repère ROBLOX, degrés
    "marqueurs": [ { "nom": "...", "pos": [x,y,z], "regard": [x,y,z], "taille": [sx,sy,sz], "attributs": { ... } } ],
    "lumieres": [ { "type": "PointLight"|"SpotLight"|"SurfaceLight", "marqueur": "<nom>", "couleur": [r,g,b],
                    "portee": n, "luminosite": n, "angle": n, "face": "Front" } ],
    "textures": { "<famille ou objet>": { "couleur": "<png>", "normale": "<png>", "rugosite": "<png>", "metal": "<png>" } } }
  ```
  Familles = celles de `docs/lobby_v5/DA.md` (+ `neon_<zone>` pour une lumière de repère). Les objets visuels n'ont
  AUCUNE collision (CanCollide = false) ; toutes les collisions sont dans `collisions` (des Parts invisibles simples).
  Un marqueur = une Part invisible (position + regard). Un objet que le code anime s'appelle `Anim_<Piece>_<Nom>` (et
  son pivot est un marqueur `Marqueur_Pivot_<Piece>_<Nom>`).
- L'agent LOBBY 3D écrit l'installeur commun (`lobby_installer_gen.py` -> `lobby_installer.lua`) qui monte TOUTES les
  pièces : le pilote insère chaque FBX dans `ServerStorage` (`Import_<Piece>`), lance l'installeur, qui range tout dans
  `ServerStorage.MapLobby_v5` (`Visuel/<Piece>`, `Collisions`, `Marqueurs`), applique familles, textures, lumières,
  attributs. La v4 reste `ServerStorage.MapLobby` jusqu'à ce que la v5 soit vérifiée en Play.
- Chaque pièce qui vit (eau, lumières qui scintillent, avatars, écrans) a son module client
  `ClientLobby/Lobby<Piece>.lua` : `M.demarrer(lobby: Model, outils)` (appelé par Monde.lua quand le lobby est là ;
  `outils` = { Style, Etat, C } ; retourne rien) et `M.arreter()` (tout nettoyer : connexions, effets, sons). Il ne lit
  QUE ses marqueurs et ses pièces (`lobby:FindFirstChild(nom, true)`), ne touche à rien d'autre, coupe tout ce qui coûte
  quand le joueur est en match (attribut joueur `EnArene`) et le reprend au retour.
- Budget total (PC et téléphone) : <= 130 MeshParts, aucune pièce > 15 000 triangles, <= 160 000 triangles en tout,
  <= 300 collisions, textures 1024 max. Par pièce maîtresse : <= 15 MeshParts et <= 20 000 triangles (dôme : 30 000),
  <= 6 lumières, <= 8 émetteurs de particules.
