# Remplacements dans les fichiers existants (textures_v7)

Chaque « AVANT » est copié tel quel du disque le 2026-12-23 et n'y existe qu'une fois. À appliquer bloc par bloc (Studio est parfois plus
récent que le disque : ne jamais pousser un fichier entier). Après tous les blocs, les 7 fichiers compilent (vérifié avec
`luau-compile` sur des copies ; pas essayé dans Studio).

Avant tout : créer le ModuleScript **`ReplicatedStorage.PretChargement`** (`code/PretChargement.lua`). `ArenaJeu` (ClientJeu), `Style`,
`Finishers`, `Economie` : **rien à changer**, donc aucune variable locale de plus dans ClientJeu.

## 1. `src/ReplicatedFirst/ChargementLangue.client.lua`

### 1.1 réglages de durée

AVANT

```lua
local DUREE_MAX = 11   -- filet de sécurité : ne bloque jamais le joueur
```

APRÈS

```lua
local DUREE_MAX = 11   -- filet de sécurité des étapes 1 à 4 (jeu, modèles, profil, langue)
-- (2026-12-23, textures_v7) étape des ARMES : elle peut durer plus longtemps, parce que la barre avance pour de vrai (une arme
-- prête = un cran). Jamais plus que MAX s au total depuis le lancement, ni plus que FIGEE s sans qu'une arme arrive ; le bouton
-- SKIP apparaît après PASSER s.
local ARMES = { MAX = 24, FIGEE = 8, PASSER = 9 }
```

### 1.2 texte nouveau (anglais ; à traduire dans les 15 autres langues, même clé)

Tant qu'une langue n'a pas sa clé `passer`, le code affiche le mot anglais.

AVANT

```lua
		labelAstuce = "TIP",
```

APRÈS

```lua
		labelAstuce = "TIP",
		passer = "SKIP",
```

### 1.3 variables de l'écran

AVANT

```lua
local barrePlein, refletBarre, lblEtape, lblPct, lblAstuce, lblCompteur
```

APRÈS

```lua
local barrePlein, refletBarre, lblEtape, lblPct, lblAstuce, lblCompteur, boutonPasser
local passer = false -- (2026-12-23) SKIP : le joueur entre tout de suite, ses armes finissent d'arriver au lobby
```

### 1.4 le bouton SKIP (caché ; juste avant la rotation des astuces)

AVANT

```lua
	-- Rotation douce des astuces si le chargement dure
```

APRÈS

```lua
	-- (2026-12-23, textures_v7) SKIP, en bas à droite, hors du contenu réduit sur téléphone (assez gros pour le pouce)
	boutonPasser = Instance.new("TextButton")
	boutonPasser.Name = "Passer"
	boutonPasser.AnchorPoint = Vector2.new(1, 1)
	boutonPasser.Position = UDim2.new(1, -44, 1, -56)
	boutonPasser.Size = UDim2.fromOffset(136, 46)
	boutonPasser.BackgroundColor3 = c3(28, 34, 56)
	boutonPasser.BackgroundTransparency = 0.15
	boutonPasser.BorderSizePixel = 0
	boutonPasser.Font = POLICE
	boutonPasser.Text = pack.passer or TEXTES.en.passer
	boutonPasser.TextColor3 = CHAMPAGNE
	boutonPasser.TextSize = 18
	boutonPasser.ZIndex = 12
	boutonPasser.Visible = false
	boutonPasser.Parent = fond
	coin(boutonPasser, UDim.new(1, 0))
	bord(boutonPasser, 1.8, CHAMPAGNE, 0.4)
	boutonPasser.Activated:Connect(function() passer = true end)

	-- Rotation douce des astuces si le chargement dure
```

### 1.5 les étapes 1 à 5

Le texte de l'étape reprend « LOADING REVOLVERS... » (déjà traduit) suivi du compte, par exemple « 7 / 12 » : rien à traduire.

AVANT

```lua
-- 1) Jeu chargé
definirEtape(1, 0.18)
if not game:IsLoaded() then
	local fait = false
	task.spawn(function()
		game.Loaded:Wait()
		fait = true
	end)
	while not fait and joueur.Parent and reste() > 4 do task.wait(0.05) end
end

-- 2) Modèles d'armes & remotes serveur
definirEtape(2, 0.36)
while joueur.Parent and reste() > 3 do
	if ReplicatedStorage:FindFirstChild("ArenaModeles") and ReplicatedStorage:FindFirstChild("ArenaRemotes") then break end
	task.wait(0.08)
end

-- 3) Profil joueur (attribut Lobby publié par Economie)
definirEtape(3, 0.54)
while joueur.Parent and reste() > 2 do
	if type(joueur:GetAttribute("Lobby")) == "string" then break end
	task.wait(0.08)
end

-- 4) Langue prête (ClientTraduction)
definirEtape(4, 0.72)
while joueur.Parent and reste() > 1 do
	if joueur:GetAttribute("LangueOk") == true then break end
	task.wait(0.08)
end

-- 5) Préchargement rapide des icônes clés + personnage présent (plafonné à 1,5 s)
definirEtape(5, 0.88)
local finPreload = os.clock() + math.min(1.5, math.max(0.2, reste()))
pcall(function()
	local finiPre = false
	task.spawn(function()
		local assets = {
			"rbxassetid://98898174432560", "rbxassetid://86081016959862",
			"rbxassetid://138506160660989", "rbxassetid://78761315215422",
			"rbxassetid://122615505532161", "rbxassetid://87040500288405",
		}
		pcall(function() ContentProvider:PreloadAsync(assets) end)
		finiPre = true
	end)
	while not finiPre and joueur.Parent and os.clock() < finPreload do
		task.wait(0.05)
	end
end)
```

APRÈS

```lua
-- 1) Jeu chargé
definirEtape(1, 0.10)
if not game:IsLoaded() then
	local fait = false
	task.spawn(function()
		game.Loaded:Wait()
		fait = true
	end)
	while not fait and joueur.Parent and reste() > 4 do task.wait(0.05) end
end

-- 2) Modèles d'armes & remotes serveur
definirEtape(2, 0.16)
while joueur.Parent and reste() > 3 do
	if ReplicatedStorage:FindFirstChild("ArenaModeles") and ReplicatedStorage:FindFirstChild("ArenaRemotes") then break end
	task.wait(0.08)
end
-- (2026-12-23, textures_v7) la file des armes démarre tout de suite, sans retarder les étapes suivantes
local Pret = nil
task.spawn(function()
	local m = ReplicatedStorage:WaitForChild("PretChargement", 8)
	local ok, r = pcall(function() return m and require(m) end)
	if ok and type(r) == "table" then
		r.couvrir(true)
		r.demarrer()
		Pret = r
	else
		warn("[CHARGEMENT] PretChargement : " .. tostring(r or "module absent"))
	end
end)
-- les images clés de l'interface, en même temps que le reste
task.spawn(function()
	local assets = {}
	for _, id in ipairs({ "rbxassetid://98898174432560", "rbxassetid://86081016959862", "rbxassetid://138506160660989",
		"rbxassetid://78761315215422", "rbxassetid://122615505532161", "rbxassetid://87040500288405" }) do
		local i = Instance.new("ImageLabel")
		i.Image = id
		table.insert(assets, i)
	end
	pcall(function() ContentProvider:PreloadAsync(assets) end)
end)

-- 3) Profil joueur (attribut Lobby publié par Economie) : il dit quelle arme il a en main et lesquelles il possède
definirEtape(3, 0.22)
while joueur.Parent and reste() > 2 do
	if type(joueur:GetAttribute("Lobby")) == "string" then break end
	task.wait(0.08)
end
local total = 0
if Pret then
	local ok, n = pcall(Pret.preparerEcran)
	if ok then total = n end
end

-- 4) Langue prête (ClientTraduction)
definirEtape(4, 0.28)
while joueur.Parent and reste() > 1 do
	if joueur:GetAttribute("LangueOk") == true then break end
	task.wait(0.08)
end

-- 5) SES ARMES : une par une, celle qu'il a en main d'abord (PretChargement). La barre suit le vrai compte.
if Pret and total == 0 then
	local ok, n = pcall(Pret.preparerEcran) -- (module arrivé après le profil)
	if ok then total = n end
end
local faitAvant, bougeA = 0, os.clock()
while joueur.Parent and total > 0 and not passer do
	local ok, fait = pcall(Pret.progression)
	if not ok then break end
	if fait > faitAvant then faitAvant, bougeA = fait, os.clock() end
	definirEtape(2, 0.28 + 0.68 * fait / total)
	if lblEtape then lblEtape.Text = lblEtape.Text .. "  " .. fait .. " / " .. total end
	local t = os.clock()
	if fait >= total or t - debut > ARMES.MAX or t - bougeA > ARMES.FIGEE then break end
	if boutonPasser and t - debut > ARMES.PASSER then boutonPasser.Visible = true end
	task.wait(0.1)
end
if boutonPasser then boutonPasser.Visible = false end
```

### 1.6 étape 6 : les 6 balles se posent même après un long chargement

AVANT

```lua
while joueur.Parent and ballesChargees < 6 and (os.clock() - debut) < DUREE_MAX do
```

APRÈS

```lua
local finBalles = os.clock() + 1.5
while joueur.Parent and ballesChargees < 6 and os.clock() < finBalles do
```

### 1.7 fin de l'écran : les vues redeviennent minuscules AVANT le fondu, le reste du catalogue part en fond

AVANT

```lua
-- Annonce aux scripts du lobby que l'écran de chargement s'efface
```

APRÈS

```lua
if Pret then pcall(Pret.couvrir, false) end

-- Annonce aux scripts du lobby que l'écran de chargement s'efface
```

## 2. `src/ReplicatedStorage/CouleursSkins.lua`

### 2.1 habiller : la crosse prend la teinte de la crosse en attendant

AVANT

```lua
					d.Color = p.corps -- (le temps que sa texture arrive : sa couleur dominante, pas une arme grise)
```

APRÈS

```lua
					-- (le temps que sa texture arrive : ses couleurs dominantes, pas une arme grise)
					d.Color = string.find(d.Name, "Crosse", 1, true) and p.crosse or p.corps
```

### 2.2 modele : un crochet pour le secours (PretChargement.SECOURS_IMAGE)

AVANT

```lua
function X.modele(genre, id)
	local dossier = ReplicatedStorage:FindFirstChild("ArenaModeles")
	if not dossier or id == nil then return nil end
	local cle = tostring(genre) .. "_" .. tostring(id)
	local p = X.PAR_ID[id]
	if not p then return dossier:FindFirstChild(cle) end
	for i, e in ipairs(montes) do
		if e.cle == cle then
			table.remove(montes, i)
			table.insert(montes, e)
			return e.modele
		end
	end
	local base = dossier:FindFirstChild(genre .. "_" .. p.base)
	if not base then return nil end
	local m = base:Clone()
	m.Name = cle
	if genre ~= "Knife" or p.lame then X.habiller(m, id, genre) end
	if RunService:IsClient() then m.Parent = dossier end
	table.insert(montes, { cle = cle, modele = m })
	if #montes > MAX_MODELES then table.remove(montes, 1).modele:Destroy() end
	return m
end
```

APRÈS

```lua
local function modele(genre, id)
	local dossier = ReplicatedStorage:FindFirstChild("ArenaModeles")
	if not dossier or id == nil then return nil end
	local cle = tostring(genre) .. "_" .. tostring(id)
	local p = X.PAR_ID[id]
	if not p then return dossier:FindFirstChild(cle) end
	for i, e in ipairs(montes) do
		if e.cle == cle then
			table.remove(montes, i)
			table.insert(montes, e)
			return e.modele
		end
	end
	local base = dossier:FindFirstChild(genre .. "_" .. p.base)
	if not base then return nil end
	local m = base:Clone()
	m.Name = cle
	if genre ~= "Knife" or p.lame then X.habiller(m, id, genre) end
	if RunService:IsClient() then m.Parent = dossier end
	table.insert(montes, { cle = cle, modele = m })
	if #montes > MAX_MODELES then table.remove(montes, 1).modele:Destroy() end
	return m
end
-- X.apres(modele, genre, id) : posé par PretChargement chez le client (secours d'une texture refusée par Roblox)
function X.modele(genre, id)
	local m = modele(genre, id)
	if m and X.apres then X.apres(m, genre, id) end
	return m
end
```

### 2.3 chauffer : remplacé par PretChargement (à supprimer)

AVANT

```lua
-- la texture d'une couleur n'arrive que quand on la voit : ContentProvider n'y peut rien (Roblox la livre en un paquet à part). On
-- la montre donc 15 s dans une vue de 4 pixels, invisible à l'œil : l'arme équipée a ses couleurs dès sa première sortie
local chauffes = {}
function X.chauffer(id)
	local p = X.PAR_ID[id]
	if not p or chauffes[id] or not RunService:IsClient() then return end
	local textures = ReplicatedStorage:FindFirstChild("SkinsSA")
	textures = textures and textures:FindFirstChild(id)
	local armes = ReplicatedStorage:FindFirstChild("ArenaModeles")
	local base = armes and armes:FindFirstChild("Sheriff_" .. p.base)
	local ecran = game:GetService("Players").LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not (textures and base and ecran) then return end
	chauffes[id] = true
	local forme
	for _, d in ipairs(base:GetDescendants()) do
		if d:IsA("MeshPart") and d:FindFirstChildOfClass("SurfaceAppearance") then forme = d break end
	end
	if not forme then return end
	local g = Instance.new("ScreenGui")
	g.Name, g.DisplayOrder, g.ResetOnSpawn = "CouleursChauffe", -50, false
	for i, sa in ipairs(textures:GetChildren()) do
		local vue = Instance.new("ViewportFrame")
		vue.Size, vue.Position = UDim2.fromOffset(4, 4), UDim2.fromOffset((i - 1) * 6, 0)
		vue.BackgroundTransparency, vue.ImageTransparency = 1, 0.98
		local cam = Instance.new("Camera")
		cam.CFrame = CFrame.new(0, 0, 3)
		cam.Parent, vue.CurrentCamera = vue, cam
		local piece = forme:Clone()
		piece:ClearAllChildren()
		piece.Anchored, piece.CFrame, piece.Size = true, CFrame.new(), piece.Size * (2 / piece.Size.Magnitude)
		sa:Clone().Parent = piece
		piece.Parent = vue
		vue.Parent = g
	end
	g.Parent = ecran
	task.delay(15, g.Destroy, g)
end
```

APRÈS

*(rien : supprimer ces lignes)*

### 2.4 veiller : démarre la file, au cas où l'écran de chargement ne l'a pas fait

AVANT

```lua
		X.chauffer(id)
```

APRÈS

*(rien : supprimer ces lignes)*

### 2.5 veiller : la suite

AVANT

```lua
	local moi = game:GetService("Players").LocalPlayer
	local function equipee()
```

APRÈS

```lua
	local moi = game:GetService("Players").LocalPlayer
	-- (2026-12-23, textures_v7) toutes les textures d'armes : ce module les fait arriver d'avance, dans le bon ordre
	task.spawn(function()
		local m = ReplicatedStorage:WaitForChild("PretChargement", 20)
		local ok, r = pcall(function() return m and require(m) end)
		if ok and type(r) == "table" then r.demarrer() else warn("[SIX SHOTS] PretChargement : " .. tostring(r or "module absent")) end
	end)
	local function equipee()
```

## 3. `src/ServerScriptService/ArenaServer.server.lua`

### 3.1 construireArmeMesh : les gabarits (une seule SurfaceAppearance par arme) et la teinte d'attente

Vérifier que ce passage est bien le premier de la fonction `construireArmeMesh` (il n'existe qu'une fois sur le disque).

AVANT

```lua
	local h = pieceArme(outil, "Handle", Vector3.new(0.25, 0.25, 0.25), CFrame.new(), skin.crosse, Enum.Material.SmoothPlastic)
	h.Transparency = 1
	local b = skin.bordure or Color3.fromRGB(196, 198, 204)
```

APRÈS

```lua
	-- (2026-12-23, textures_v7) JAMAIS BLANCHE. ReplicatedStorage.GabaritsSA.<modèle source> (docs/textures_v7/code/edit_gabarits.lua,
	-- mode Edit) : une SurfaceAppearance par texture, que toutes les pièces de l'arme partagent (un seul paquet à télécharger). Sans
	-- gabarit, rien ne change. La teinte d'attente se voit sous la texture tant qu'elle n'est pas arrivée.
	local gabarits = ReplicatedStorage:FindFirstChild("GabaritsSA")
	gabarits = gabarits and gabarits:FindFirstChild(source.Name)
	local function poserGabarit(c, sa)
		local ok, uri = pcall(function() return sa.ColorMapContent.Uri end)
		for _, g in ipairs(ok and gabarits and gabarits:GetChildren() or {}) do
			if g:GetAttribute("Carte") == uri then
				sa:Destroy()
				g:Clone().Parent = c
				return
			end
		end
	end
	local function teinteAttente(nom)
		if nomOutil == "Knife" then return Color3.fromRGB(150, 154, 162) end
		return string.find(nom, "Crosse", 1, true) and skin.crosse or skin.corps
	end
	local h = pieceArme(outil, "Handle", Vector3.new(0.25, 0.25, 0.25), CFrame.new(), skin.crosse, Enum.Material.SmoothPlastic)
	h.Transparency = 1
	local b = skin.bordure or Color3.fromRGB(196, 198, 204)
```

### 3.2 construireArmeMesh : pose sur chaque pièce

AVANT

```lua
				saSkin:Clone().Parent = c
			end
			local loc = repere:ToObjectSpace(p.CFrame)
```

APRÈS

```lua
				saSkin:Clone().Parent = c
			end
			local saPiece = c:FindFirstChildOfClass("SurfaceAppearance")
			if saPiece and not saSkin then poserGabarit(c, saPiece) end
			local loc = repere:ToObjectSpace(p.CFrame)
```

### 3.3 construireArmeMesh : la teinte d'attente des modèles « CouleursFixes »

AVANT

```lua
				if string.sub(n, 1, 8) == "Ampoule_" then c.Material = Enum.Material.Neon end
```

APRÈS

```lua
				if string.sub(n, 1, 8) == "Ampoule_" then c.Material = Enum.Material.Neon end
				-- (2026-12-23, textures_v7) pièce texturée : elle est blanche dans le modèle, donc blanche tant que sa texture n'est pas là
				if saPiece then c.Color = teinteAttente(n) end
```

## 4. `src/StarterPlayerScripts/ClientLobby/Inventaire.lua`

### 4.1 le module

AVANT

```lua
local tourne = { angle = 25, glisse = false, x = 0, conn = nil, etat = nil, cle = nil } -- rotation du héros
```

APRÈS

```lua
local tourne = { angle = 25, glisse = false, x = 0, conn = nil, etat = nil, cle = nil } -- rotation du héros
local Pret = require(ReplicatedStorage:WaitForChild("PretChargement")) -- (2026-12-23, textures_v7) textures d'avance
```

### 4.2 majHeros : la vue change quand la texture est là (0,35 s au plus), l'ancienne arme reste en attendant

AVANT

```lua
		tourne.angle = 25
		tourne.etat = S.apercuArme(U.vp, genreModele(genre), id, { recul = 1.04, angle = tourne.angle })
		U.vpSecours.Visible = tourne.etat == nil
		U.vpSecours.Text = string.upper(nomObjet(genre, id))
```

APRÈS

```lua
		-- (2026-12-23, textures_v7) texture pas encore là : elle passe devant toutes les autres, et l'arme d'avant reste 0,35 s au
		-- plus ; ensuite la nouvelle arrive dans sa teinte de base. On clique vite : seule la dernière choisie est montrée.
		local modele = genreModele(genre)
		local function montrer()
			if tourne.cle ~= cle then return end
			tourne.angle = 25
			tourne.etat = S.apercuArme(U.vp, modele, id, { recul = 1.04, angle = tourne.angle })
			U.vpSecours.Visible = tourne.etat == nil
			U.vpSecours.Text = string.upper(nomObjet(genre, id))
			-- (LOBBY v5) l'arme choisie arrive avec un petit rebond (on voit que le clic l'a choisie) ; S.apercuArme vide la
			-- vue (ClearAllChildren) : l'échelle se refait à chaque fois
			local ech = Instance.new("UIScale")
			ech.Scale = 0.9
			ech.Parent = U.vp
			S.tween(ech, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
		end
		if tourne.etat == nil or Pret.pret(modele, id) then
			Pret.demander(modele, id, 1)
			montrer()
		else
			task.spawn(function()
				Pret.attendre(modele, id, 0.35)
				montrer()
			end)
		end
		if modele == "Sheriff" then Pret.famille(id) end -- (ses couleurs : le prochain clic, sans doute)
```

### 4.3 majHeros : le rebond est maintenant dans montrer() (à supprimer ici)

AVANT

```lua
		-- (LOBBY v5) l'arme choisie arrive avec un petit rebond (on voit que le clic l'a choisie) ; S.apercuArme vide la
		-- vue (ClearAllChildren) : l'échelle se refait à chaque fois
		local ech = Instance.new("UIScale")
		ech.Scale = 0.9
		ech.Parent = U.vp
		S.tween(ech, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
	end
```

APRÈS

```lua
	end
```

## 5. `src/StarterPlayerScripts/ClientLobby/Vitrine.lua`

### 5.1 le module

AVANT

```lua
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins")) -- (2026-12-23) couleurs à 10 Robux
```

APRÈS

```lua
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins")) -- (2026-12-23) couleurs à 10 Robux
local Pret = require(ReplicatedStorage:WaitForChild("PretChargement")) -- (2026-12-23, textures_v7) textures d'avance
```

### 5.2 changer d'arme dans la vitrine : l'ancienne reste 0,35 s au plus

AVANT

```lua
		if avant == "fps" then fondu(changer) else changer() end
```

APRÈS

```lua
		if arme ~= "couteau" then Pret.famille(id) end
		if avant == "fps" then
			Pret.demander(genreModele(arme), id, 1)
			fondu(changer)
		elseif Pret.pret(genreModele(arme), id) then
			changer()
		else
			task.spawn(function()
				Pret.attendre(genreModele(arme), id, 0.35)
				changer()
			end)
		end
```

### 5.3 première arme de la vitrine

AVANT

```lua
	ORIGINE = origineProche()
	construireScene()
	chargerPlateau()
```

APRÈS

```lua
	ORIGINE = origineProche()
	construireScene()
	Pret.demander(genreModele(V.arme), V.id, 1)
	if V.arme ~= "couteau" then Pret.famille(V.id) end
	chargerPlateau()
```

## 6. `src/StarterPlayerScripts/ClientLobby/Ouverture.lua`

### 6.1 l'objet gagné se charge pendant l'animation

AVANT

```lua
function M.jouer(res, opts)
	if type(res) ~= "table" or type(res.id) ~= "string" then return end
```

APRÈS

```lua
-- (2026-12-23, textures_v7) le serveur a dit ce qui est gagné : sa texture arrive pendant que la caisse s'ouvre
local function charger3D(id)
	local ok, Pret = pcall(function() return require(game:GetService("ReplicatedStorage").PretChargement) end)
	local o = C.OBJET[id]
	if not ok or not o then return end -- (pièces, XP : pas d'arme)
	if o.type ~= "couteau" then Pret.demander("Sheriff", id, 1) end
	if o.type == "couteau" or o.bundle then Pret.demander("Knife", id, 1) end
end

function M.jouer(res, opts)
	if type(res) ~= "table" or type(res.id) ~= "string" then return end
	charger3D(res.id)
```

### 6.2 les objets d'un lot (OPEN ALL)

AVANT

```lua
			table.insert(propre, res)
			if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
```

APRÈS

```lua
			table.insert(propre, res)
			charger3D(res.id)
			if tonumber(res.numero) then mesNumeros[tonumber(res.numero)] = true end
```

## 7. `src/StarterPlayerScripts/ClientLobby/LobbyBoutique3D.lua`

### 7.1 les étagères (une nouvelle couleur toutes les 9 s) : l'arme change quand sa texture est là, sinon l'ancienne reste

AVANT

```lua
local function majObjets()
	local voulus = choix()
	for nom, s in pairs(E.slots) do
		local v = voulus[nom]
		local cle = v and (v.genre .. ":" .. tostring(v.id)) or ""
		if s.cle ~= cle then
```

APRÈS

```lua
local Pret = require(ReplicatedStorage:WaitForChild("PretChargement")) -- (2026-12-23, textures_v7) textures d'avance

local function majObjets()
	local voulus = choix()
	for nom, s in pairs(E.slots) do
		local v = voulus[nom]
		local cle = v and (v.genre .. ":" .. tostring(v.id)) or ""
		-- (2026-12-23, textures_v7) texture pas encore là, ou refusée par Roblox : l'arme d'avant reste sur l'étagère
		local attend = s.modele ~= nil and s.cle ~= cle and v ~= nil and v.genre == "arme" and not Pret.pret("Sheriff", v.id)
		if attend then Pret.demander("Sheriff", v.id, 3) end
		if s.cle ~= cle and not attend then
```

