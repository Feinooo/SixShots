# RELEVÉ DU MÉNAGE DES SKINS — mission LOBBY v4, agent MÉNAGE, 2026-12-12 (nuit)

Supprimés : 15 camos (Stock, Tan « Desert Tan », Arctic, Carbon, Heritage, Gold, Cyber, Void, Sunset, Sakura, Jade,
Damascus, Obsidian « Obsidian Ember », CandyCane « Candy Cane », Frostbite), les 27 couteaux seuls `K_*`, les couteaux
assortis de Gaia, Water Gun, RGX_Green et des 4 couleurs RGX (ils prennent le Classic). Gardés : Service, Frontier,
Marshal, Ironclad, Tactical, Gaia, RGX_Green (« RGX Cyber »), RGX_Crimson, RGX_Cobalt, RGX_Gold, RGX_Violet, WaterGun,
Wyrmfire, Hollyquill ; couteaux : Classic (= `Knife_Service`, id `C.COUTEAU_CLASSIC = "Service"`) et celui du
Hollyquill. Nouveau contenu des caisses et du passe : `docs/lobby/ECONOMIE.md` § « LOBBY v4 ». Lots :
`FORMAT_LOTS.md`. Les numéros de ligne sont ceux du 2026-12-12 ~22 h (« ≈ » : d'autres agents écrivent en même temps).

## 1. PILOTE — patchs fournis (`patchs/<Fichier>.json`, à appliquer dans cet ordre)

Tous les `old_string` ont été vérifiés présents UNE fois dans le fichier actuel, aussi après les blocs précédents
(script du MÉNAGE). Les fichiers sont en CRLF, les patchs en LF (comme l'outil Edit ; par script : comparer en LF).

| Ordre | Fichier | Blocs : but |
|---|---|---|
| 1 | `ReplicatedStorage/LobbyCommun.lua` (12) | 1 doublons LEGENDARY 2 500 / MYTHIC 5 000 ; 2 commentaire des OBJETS ; 3 objets gardés (plus de camos, plus de `couteau = true` sur Gaia / RGX / Water Gun ; Hollyquill garde le sien) ; 4 les 27 `K_*` retirés ; 5 `C.LOTS` / `C.LOT` (16 lots) ; 6 `C.CAISSES` (nouveau contenu, STARTER sans prix ni produit, accroches) ; 7 `C.chances` (skins ET lots, champ `lot`, tri par `C.entree`) ; 8 `C.PASSE` gratuit + premium ; 9 commentaire `retire` ; 10 `CAISSE_STARTER` `retire = true` ; 11 STARTER PACK sans ROOKIE (2 500 pièces + OUTLAW) ; 12 `C.estLot`, `C.entree`, `C.nomEntree` + noms des lots |
| 2 | `ServerScriptService/ArenaServer.server.lua` (10) | 1 `CONFIG.COUTEAU_BASE` = fiche du Classic recopiée à l'identique de Stock (table, aucune nouvelle variable locale) ; 2 lignes SKINS des camos supprimées ; 3 `couteauBase = true` sur Gaia + 5 RGX ; 4 idem Water Gun ; 5 table `BORDURES` retirée (une locale de moins) ; 6-7 `skin.bordure or argent` ; 8 boucle des couteaux : `sCouteau = CONFIG.COUTEAU_BASE` ; 9 couteaux seuls : `base = CONFIG.COUTEAU_BASE` ; 10 `charger` : versionSkins 2 n'ajoute plus Stock |
| 3 | `ServerScriptService/Economie.lua` (7) | 1 profil Studio « TestAncien » (skins supprimés + gardés, skin et couteau supprimés équipés, HOLLYQUILL #37) ; 2 `E.migrer` : versionSkins 3 retire les skins absents de `C.OBJET` ; 3 `E.cotes` renvoie `lot` ; 4-5 `E.ouvrir` lit `C.entree` ; 6 `E.ouvrir` donne un lot (`res.lot`) ; 7 achat Robux d'une caisse sans prix en pays restreint : `robux x 15` pièces (plus de `nil`) |
| 4 | `ServerScriptService/AdminLobby.lua` (1) | `nomObjet` = `C.nomEntree` (historique des ouvertures admin avec des lots) |
| 5 | `ClientLobby/Admin.lua` (2) | filtre KNIFE = couteaux seuls + bundle (sinon vide) ; caisse sans prix = « Only won, never sold. » (avant : « 0 coins in the shop. ») |
| 6 | `ClientLobby/Etat.lua` (1) | `Et.produitVisible` : `retire` = jamais proposé |

LobbyCommun d'abord (les autres lisent `C.entree`, `C.nomEntree`, `C.LOT`). Installer LobbyCommun + Economie +
ArenaServer + AdminLobby dans le MÊME pack (Economie appelle `C.entree`).

### Pilote — sans patch (à faire à la main)
- **Place** : retirer `ReplicatedStorage.SkinsSA` (§7). Rien d'autre à retirer : `ArenaModeles` (Sheriff_* / Knife_*)
  est refait à chaque lancement ; garder `KnifeMesh` (le Classic), `KnifeMesh_Hollyquill`, `SheriffMesh` (RGX) et les
  `SheriffMesh_<Id>` gardés.
- `ArenaJeu.client.lua` ≈ l.1977 : commentaire qui cite encore « Stock » (rien d'affiché ; facultatif).
- `blender/skins_simples/installer_skins_sa.lua` + `*/entree_installer.lua` : NE PLUS LES LANCER (recréeraient
  `SkinsSA`). Gardés dans le dépôt (sources). Proposé : une ligne d'avertissement en tête.
- Docs vivantes devenues fausses (historique, rien à supprimer ; ajouter une ligne « LOBBY v4 : supprimés pour
  l'instant ») : `docs/PASSATION_GEMINI.md` l.38 (ligne SkinsSA), l.103-111, 120, 144, 201, 236-240 ;
  `docs/skins_simples/CONTRAT.md`, `AJOUTER_UN_SKIN.md` ; `docs/lobby/CONTRAT_CAMOS_NOEL.md` ; `docs/lobby/CONTRAT_UI.md` l.122.
- **Open Cloud** : descriptions des produits (ECONOMIE.md § v4.4) ; CAISSE_STARTER hors vente si possible.
- **Traductions** (`docs/traduction/textes_source.lua` + 15 dictionnaires) : voir §8.

## 2. VITRINE (`Inventaire.lua`, `Vitrine.lua`)
- `commentObtenir` (≈ l.296-340) : la branche « Comes with the X Sheriff. » ne sert plus qu'au Hollyquill ; les
  textes « Comes with the {1} Sheriff. Battle Pass tier {#2} (Premium) » (Sakura...) et la branche `source == "offre"`
  (STARTER PACK) n'ont plus de cas. Les sources gardées : `depart`, `passe` (Frontier 3, Marshal 6, Ironclad 10,
  Tactical 15, Wyrmfire premium 50), `caisse` (Gaia : Outlaw/Bounty/Vault ; RGX et Water Gun : Bounty/Vault), `noel`.
- `IDS.couteau` (≈ l.921-924) : donne déjà Classic + Hollyquill (plus aucun `couteau = true` sauf le bundle).
- `caissesDe` : la STARTER (sans prix, pas `gagnable`) ne contient aucun skin -> jamais citée. OK.
- RGX en pastilles : `RGX_Green` + `RGX_Crimson/Cobalt/Gold/Violet` (tous `type = "sheriff"`, même rareté MYTHIC).
- Vitrine ouverte depuis le contenu d'une caisse : seulement si `not C.estLot(id)`.

## 3. MENUS (`Style`, `Panneaux`, `Hud`, `Passe`, `Boutique`, `Connexion`, `Classements`, `Classe`)
- `Boutique` carte Premium : la piste premium = 12 000 pièces + WYRMFIRE (plus de couteaux : `PREMIUM.couteaux = 0`).
- `Boutique` STARTER PACK : `liste = { 2 500 COINS, OUTLAW CRATE }` (plus d'objet) ; onglet caisses : la STARTER
  n'a plus de `produit` -> absente (normal) ; `afficherCotes` (≈ l.664) lit `C.OBJET[e.id]` : un lot doit passer par
  `C.entree` / `C.nomEntree` / `e.lot` (FORMAT_LOTS §5).
- `Passe` : gratuit 20 = BOUNTY, 25 / 35 / 44 = « 2x STARTER CRATE » (`n = 2`), 14 = 250 ; premium 5..45 = pièces
  (300 à 1 200). `decrireCarte` / `carteObjet` : lots (FORMAT_LOTS §5).
- `Style` ≈ l.918-963 : commentaires qui citent « Gold, Desert Tan », « K_Toxic » (facultatif).

## 4. OUVERTURE (`Caisses.lua`, `Ouverture.lua`)
- **STARTER sans prix et pas `gagnable`** : visible dans la rangée, aucun bouton d'achat, mais le message tombe dans
  la branche « This event is over... » (≈ `Caisses.lua` l.712-718). Ajouter avant `elseif restreint` :
  `elseif tonumber(c.prix) == nil then msg, coul = "Earn it in the Battle Pass and Daily Rewards!", OR` (nouveau texte).
- Lots : liste des chances (`e.lot`), révélation (`res.lot`, pas de NEW / DUPLICATE / EQUIP / vitrine), récapitulatif
  OPEN ALL, « Added to your crates! » pour un lot caisse (FORMAT_LOTS §4-5). `Caisses.lua` ≈ l.458-468 et
  `Ouverture.lua` ≈ l.1229-1254, 1500, 1554, 2682 lisent `C.OBJET[...]` : passer par `C.entree`.
- Doublons rendus : LEGENDARY 2 500, MYTHIC 5 000 (affichés depuis `res.pieces`, rien à coder).
- « OPEN ANOTHER » : jamais pour la STARTER (pas de prix, déjà géré ≈ l.1391).
- À vérifier : chaque caisse, un lot pièces / XP / caisse, un skin, un doublon, OPEN ALL, X2, HOLLYQUILL.

## 5. MONDE (`Monde.lua`, `Zones.lua`, `Lumiere.lua`)
- `installerSocle` (≈ l.641) saute les caisses `gagnable` : la STARTER n'en est pas (elle reste sur son socle). OK.
  Clic sur la STARTER = menu des caisses avec le message « Earn it... » (§4).
- Vitrines / carrousel par source (≈ l.825-872, 1034, 1487) : il ne reste que les 14 skins ; `couteauValide`
  (≈ l.835) déjà v4. `LobbyMonde.lua` l.34 « Open crates, win skins » : toujours vrai.

## 6. CAISSES (Blender) / LOBBY 3D
Rien à changer : la STARTER reste exposée dans le lobby (seulement plus vendue).

## 7. Objets à retirer de la place (Studio, mode Edit)
- `ReplicatedStorage.SkinsSA` (dossier entier : 14 dossiers de SurfaceAppearance des camos). Vérifié : aucune fiche
  gardée n'a de `textures`, le Classic n'en a jamais eu ; `Economie.installe` et `construireArmeMesh` ne lisent
  `SkinsSA` que pour une fiche à `textures`.
- Scan de contrôle (liste, ne supprime rien ; « Gold » peut sortir sur un objet de map sans rapport : juger) :
```lua
local noms = { Stock = 1, Tan = 1, Arctic = 1, Carbon = 1, Heritage = 1, Gold = 1, Cyber = 1, Void = 1, Sunset = 1, Sakura = 1,
	Jade = 1, Damascus = 1, Obsidian = 1, CandyCane = 1, Frostbite = 1, SkinsSA = 1 }
local res = {}
for _, racine in ipairs({ game.ReplicatedStorage, game.ServerStorage, game.Workspace, game.StarterGui, game.StarterPlayer, game.Lighting }) do
	for _, o in ipairs(racine:GetDescendants()) do
		local n = o.Name
		local base = string.match(n, "^Sheriff_(.+)$") or string.match(n, "^Knife_(.+)$") or string.match(n, "^SheriffMesh_(.+)$") or n
		if noms[base] or string.match(base, "^K_%u") then table.insert(res, o:GetFullName() .. " (" .. o.ClassName .. ")") end
	end
end
print(#res .. " objet(s) :\n" .. table.concat(res, "\n"))
```

## 8. Textes (pour la vague « traductions »)
Nouveaux (anglais) : « Coins, XP and crates », « Chance of GAIA », « Best Mythic odds » (accroches) ; proposés à
OUVERTURE : « Earn it in the Battle Pass and Daily Rewards! », « Added to your crates! ». Noms des lots = modèles
existants « {1} COINS », « +{1} XP », noms de caisses, « {#1}x {2} ».
Plus utilisés après le ménage (à garder ou retirer des dictionnaires) : « A great first crate », « Rare and Epic
skins », « Epic or better, every time », « Comes with the {1} Sheriff. Battle Pass tier {#2} » et « ... (Premium) »,
« MATCHING KNIFE », « SHERIFF + MATCHING KNIFE », « Its matching knife is in the KNIFE tab. », « + MATCHING KNIFE »,
« + {#1} knives and {#2} coins! », « Unlock {1}, {#2} knives and {#3} coins! », « Starter Crate or the Skin Shop » et
les listes « Starter Crate, Outlaw Crate... or the Skin Shop » (la STARTER n'a plus de skin).

## 9. Contrôle du couteau CLASSIC AVANT / APRÈS (Play, serveur ou client)
À lancer AVANT d'installer les patchs, puis APRÈS : l'empreinte de `Knife_Service` doit être IDENTIQUE. Avant :
Frontier..Tactical et Wyrmfire = CLASSIC, Gaia / RGX / Water Gun différents. Après : tous = CLASSIC sauf Hollyquill.
```lua
local dossier = game:GetService("ReplicatedStorage"):WaitForChild("ArenaModeles", 10)
local function rgb(c) return string.format("%d,%d,%d", math.round(c.R * 255), math.round(c.G * 255), math.round(c.B * 255)) end
local function v3(v) return string.format("%.3f,%.3f,%.3f", v.X, v.Y, v.Z) end
local function lire(o, p) local ok, v = pcall(function() return o[p] end) return ok and tostring(v) or "?" end
local function hash(s) local h = 5381 for i = 1, #s do h = (h * 33 + string.byte(s, i)) % 4294967296 end return string.format("%08x", h) end
local function empreinte(nom)
	local k = dossier and dossier:FindFirstChild(nom)
	if not k then return nil, nom .. " : INTROUVABLE", 0 end
	local h, lignes, attrs, parts = k:FindFirstChild("Handle"), {}, {}, {}
	for a, v in pairs(k:GetAttributes()) do if a ~= "Skin" then table.insert(attrs, a .. "=" .. tostring(v)) end end
	table.sort(attrs)
	table.insert(lignes, "ATTRIBUTS " .. table.concat(attrs, " ; "))
	for _, p in ipairs(k:GetDescendants()) do
		if p:IsA("BasePart") then
			local sa = p:FindFirstChildOfClass("SurfaceAppearance")
			local m = p:IsA("MeshPart")
			table.insert(parts, table.concat({ p.Name, p.ClassName, "couleur " .. rgb(p.Color), p.Material.Name,
				string.format("reflet %.3f transp %.3f", p.Reflectance, p.Transparency),
				"tex " .. (m and lire(p, "TextureID") or "-"), "mesh " .. (m and lire(p, "MeshId") or "-"),
				"SA " .. (sa and (lire(sa, "ColorMap") .. "|" .. lire(sa, "NormalMap") .. "|" .. lire(sa, "RoughnessMap") .. "|" .. lire(sa, "MetalnessMap")) or "-"),
				"taille " .. v3(p.Size), "pos " .. (h and v3(h.CFrame:ToObjectSpace(p.CFrame).Position) or "-") }, " | "))
		end
	end
	table.sort(parts)
	for _, l in ipairs(parts) do table.insert(lignes, l) end
	local texte = table.concat(lignes, "\n")
	return hash(texte), texte, #parts
end
local hC, texteC, nC = empreinte("Knife_Service")
print("CLASSIC (Knife_Service) : " .. nC .. " pièces, empreinte " .. tostring(hC) .. "\n" .. texteC)
for _, id in ipairs({ "Frontier", "Marshal", "Ironclad", "Tactical", "Wyrmfire", "Gaia", "RGX_Green", "RGX_Crimson",
	"RGX_Cobalt", "RGX_Gold", "RGX_Violet", "WaterGun", "Hollyquill" }) do
	local hk = empreinte("Knife_" .. id)
	print(string.format("Knife_%-12s %s  %s", id, tostring(hk), hk == hC and "= CLASSIC" or "différent"))
end
```
Animations, portée et finisher du Classic : rien ne change (même modèle `KnifeMesh`, mêmes attributs, finisher
« Couteau » choisi par `lancerFinisher` d'après le Profil, absent sur le Classic) ; le contrôle ci-dessus couvre les
attributs. En match : un kill au couteau Classic = coupe habituelle, portée 10,5 inchangée (CONFIG.COUTEAU non touché).

## 10. Contrôles en jeu (Luau)
Catalogue (barre de commande, Play ou Edit) :
```lua
local C = require(game.ReplicatedStorage.LobbyCommun)
for _, c in ipairs(C.CAISSES) do
	local t, n = 0, 0
	for _, e in ipairs(C.chances(c.id)) do t += e.pct; n += 1; assert(C.entree(e.id), "inconnu " .. e.id) end
	print(c.id, n .. " entrées", string.format("%.4f %%", t))
end
local function v(x, ou) if x.t == "objet" then assert(C.OBJET[x.id], ou .. " " .. x.id) elseif x.t == "caisse" then assert(C.CAISSE[x.id], ou)
	elseif x.t == "lot" then for _, y in ipairs(x.liste) do v(y, ou) end end end
for i, r in ipairs(C.PASSE.GRATUIT) do v(r, "gratuit " .. i) end
for i, r in ipairs(C.PASSE.PREMIUM) do v(r, "premium " .. i) end
for i, r in ipairs(C.CONNEXION) do v(r, "connexion " .. i) end
for _, p in ipairs(C.PRODUITS) do for _, r in ipairs(p.liste or {}) do v(r, p.cle) end end
print("passe", #C.PASSE.GRATUIT, #C.PASSE.PREMIUM, "lots", #C.LOTS, C.nomEntree("L_CRATE_Vault"), C.nomEntree("L_XP_750"))
```
Attendu : 6 caisses à 100.0000 % (Starter 8, Outlaw 5, Bounty 11, Vault 12, Noel 8, NoelX2 8 entrées), 50 / 50.
Vieux profil : Studio SANS accès API (stores en mémoire) -> en Edit `game.ServerStorage:SetAttribute("TestAncien", true)`
puis Play : aucune erreur dans la sortie ; inventaire = Service, Frontier, Marshal, Gaia, Water Gun, RGX Crimson,
Hollyquill #37 ; équipés = Service + Classic ; 2 STARTER + 1 CHRISTMAS à ouvrir ; ouvrir les deux. Puis
`game.ServerStorage:SetAttribute("TestAncien", nil)`. (Avec l'accès API : écrire ce profil dans
`SixShots_Joueurs_v2_STUDIO`, clé `J_<UserId>`, c'est le profil de test à part.)
Forcer un lot à l'ouverture (Studio) : action Test « forcer » avec un id de lot (`L_CRATE_Bounty`, `L_XP_1500`...).
