--[[
	SIX SHOTS — LOBBY : STYLE (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	La même DA que les menus du jeu (ArenaMenu) : fond bleu nuit, cartes, jaune or, contours noirs nets,
	GothamBlack. Outils de construction d'interface, couleurs de rareté, sons, images, aperçus 3D des armes.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local joueur = Players.LocalPlayer

local S = {}

S.THEME = {
	fond = Color3.fromRGB(18, 22, 34),
	carte = Color3.fromRGB(27, 33, 50),
	carte2 = Color3.fromRGB(40, 48, 72),
	accent = Color3.fromRGB(255, 202, 24),
	cyan = Color3.fromRGB(56, 204, 255),
	orange = Color3.fromRGB(255, 132, 0),
	texte = Color3.fromRGB(248, 250, 255),
	gris = Color3.fromRGB(164, 176, 202),
	vert = Color3.fromRGB(40, 225, 105),
	rouge = Color3.fromRGB(255, 56, 72),
	noir = Color3.fromRGB(10, 12, 18),
	violet = Color3.fromRGB(150, 80, 255),
	premium = Color3.fromRGB(255, 196, 60),
	piece = Color3.fromRGB(255, 206, 40),
}
S.F = { titre = Enum.Font.GothamBlack, gras = Enum.Font.GothamBold, normal = Enum.Font.GothamMedium }

-- écran tactile (téléphone / tablette) : boutons plus gros
function S.tactile()
	local ok, pref = pcall(function() return UserInputService.PreferredInput end)
	if ok and pref then return pref == Enum.PreferredInput.Touch end
	return UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
function S.cadre(parent, props)
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = S.THEME.carte
	for k, v in pairs(props or {}) do f[k] = v end
	f.Parent = parent
	return f
end
function S.texte(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.TextColor3 = S.THEME.texte
	t.Font = S.F.gras
	t.TextSize = 16
	for k, v in pairs(props or {}) do t[k] = v end
	t.Parent = parent
	return t
end
function S.bouton(parent, props)
	local b = Instance.new("TextButton")
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.carte2
	b.TextColor3 = S.THEME.texte
	b.Font = S.F.titre
	b.TextSize = 18
	b.AutoButtonColor = true
	for k, v in pairs(props or {}) do b[k] = v end
	b.Parent = parent
	return b
end
function S.image(parent, props)
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency = 1
	i.ScaleType = Enum.ScaleType.Fit
	for k, v in pairs(props or {}) do i[k] = v end
	i.Parent = parent
	return i
end
function S.arrondi(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r or 8)
	c.Parent = o
	return o
end
function S.contour(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 2
	s.Color = couleur or Color3.new(0, 0, 0)
	s.Transparency = transparence or 0.15
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
function S.contourTexte(o, ep, couleur, transparence)
	local s = Instance.new("UIStroke")
	s.Thickness = ep or 2
	s.Color = couleur or Color3.new(0, 0, 0)
	s.Transparency = transparence or 0
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = o
	return s
end
function S.marge(o, haut, droite, bas, gauche)
	local p = Instance.new("UIPadding")
	p.PaddingTop = UDim.new(0, haut or 0)
	p.PaddingRight = UDim.new(0, droite or haut or 0)
	p.PaddingBottom = UDim.new(0, bas or haut or 0)
	p.PaddingLeft = UDim.new(0, gauche or droite or haut or 0)
	p.Parent = o
	return p
end
function S.liste(parent, ecart, horizontal, alignement)
	local l = Instance.new("UIListLayout")
	l.Padding = UDim.new(0, ecart or 6)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	if horizontal then l.FillDirection = Enum.FillDirection.Horizontal end
	if alignement then l.HorizontalAlignment = alignement end
	l.Parent = parent
	return l
end
function S.grille(parent, taille, ecart)
	local g = Instance.new("UIGridLayout")
	g.CellSize = taille
	g.CellPadding = ecart or UDim2.fromOffset(10, 10)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.Parent = parent
	return g
end
-- zone qui défile (verticale par défaut) ; le contenu se dimensionne tout seul (AutomaticCanvasSize)
function S.defilante(parent, props, horizontal)
	local s = Instance.new("ScrollingFrame")
	s.BackgroundTransparency = 1
	s.BorderSizePixel = 0
	s.ScrollBarThickness = S.tactile() and 0 or 6
	s.ScrollBarImageColor3 = S.THEME.gris
	s.CanvasSize = UDim2.new()
	s.AutomaticCanvasSize = horizontal and Enum.AutomaticSize.X or Enum.AutomaticSize.Y
	s.ScrollingDirection = horizontal and Enum.ScrollingDirection.X or Enum.ScrollingDirection.Y
	s.ElasticBehavior = Enum.ElasticBehavior.WhenScrollable
	for k, v in pairs(props or {}) do s[k] = v end
	s.Parent = parent
	return s
end
-- petit grossissement au survol + enfoncement au clic
function S.survol(b, zoom)
	local ech = Instance.new("UIScale")
	ech.Parent = b
	local ti = TweenInfo.new(0.11, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	b.MouseEnter:Connect(function() TweenService:Create(ech, ti, { Scale = zoom or 1.04 }):Play() end)
	b.MouseLeave:Connect(function() TweenService:Create(ech, ti, { Scale = 1 }):Play() end)
	b.MouseButton1Down:Connect(function() TweenService:Create(ech, TweenInfo.new(0.06), { Scale = 0.96 }):Play() end)
	b.MouseButton1Up:Connect(function() TweenService:Create(ech, ti, { Scale = 1 }):Play() end)
	return ech
end
-- gros bouton « d'action » (jaune par défaut) avec contour noir, son et survol
function S.boutonAction(parent, texte, couleur, props)
	local b = S.bouton(parent, { Text = texte, BackgroundColor3 = couleur or S.THEME.accent, TextColor3 = S.THEME.noir, AutoButtonColor = false, TextSize = 18 })
	for k, v in pairs(props or {}) do b[k] = v end
	S.arrondi(b, 10)
	S.contour(b, 2.5, Color3.new(0, 0, 0), 0)
	S.survol(b)
	b.Activated:Connect(function() S.son("clic") end)
	return b
end
function S.tween(o, duree, props, style, sens)
	local t = TweenService:Create(o, TweenInfo.new(duree, style or Enum.EasingStyle.Quad, sens or Enum.EasingDirection.Out), props)
	t:Play()
	return t
end
S.formater = C.formater

---------------------------------------------------------------------------
-- RARETÉS
---------------------------------------------------------------------------
function S.couleurRarete(id)
	local r = C.RARETE[id or ""]
	return r and r.couleur or S.THEME.gris
end
-- dégradé qui défile (LIMITED) ou couleur unie ; renvoie l'UIGradient s'il y en a un
function S.peindreRarete(objet, id, propriete)
	local r = C.RARETE[id or ""]
	propriete = propriete or "BackgroundColor3"
	if r and r.degrade then
		objet[propriete] = Color3.new(1, 1, 1)
		local g = Instance.new("UIGradient")
		local n = #r.degrade
		local points = {}
		for i = 0, n do table.insert(points, ColorSequenceKeypoint.new(i / n, r.degrade[(i % n) + 1])) end
		g.Color = ColorSequence.new(points)
		g.Parent = objet
		task.spawn(function()
			while g.Parent do
				g.Offset = Vector2.new(((os.clock() * 0.25) % 2) - 1, 0)
				task.wait(1 / 30)
			end
		end)
		return g
	end
	objet[propriete] = r and r.couleur or S.THEME.gris
	return nil
end
-- pastille « EPIC » (texte de la rareté sur sa couleur)
function S.pastilleRarete(parent, id, props)
	local r = C.RARETE[id or ""] or C.RARETES[1]
	local f = S.cadre(parent, { Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X })
	for k, v in pairs(props or {}) do f[k] = v end
	S.arrondi(f, 6)
	S.peindreRarete(f, r.id)
	S.marge(f, 0, 8, 0, 8)
	local t = S.texte(f, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = r.nom, Font = S.F.titre, TextSize = 12, TextColor3 = Color3.new(1, 1, 1) })
	S.contourTexte(t, 1.5, Color3.new(0, 0, 0), 0.1)
	return f
end

---------------------------------------------------------------------------
-- IMAGES (envoyées sur Roblox par le pilote ; vide = pas encore : dessin de secours)
---------------------------------------------------------------------------
-- icônes du lobby (blender/lobby/icones, envoyées le 2026-12-11) ; caisse_* = icônes des caisses 3D (blender/lobby/caisses)
S.IMAGES = {
	piece = "rbxassetid://98898174432560", pieces_1 = "rbxassetid://80051302926316", pieces_2 = "rbxassetid://80441816546409", pieces_3 = "rbxassetid://94572158506145", pieces_4 = "rbxassetid://138655490534230", pieces_5 = "rbxassetid://135627676111691",
	caisse_Starter = "rbxassetid://78675706169151", caisse_Outlaw = "rbxassetid://137796783400353",
	caisse_Bounty = "rbxassetid://116962748203790", caisse_Vault = "rbxassetid://133853048503671",
	caisse_Noel = "rbxassetid://115689873934298",
	rang_IRON = "rbxassetid://118732757537544", rang_BRONZE = "rbxassetid://96141139942655", rang_SILVER = "rbxassetid://126136258905002", rang_GOLD = "rbxassetid://75171132172601", rang_PLATINUM = "rbxassetid://118809059487970", rang_DIAMOND = "rbxassetid://90571312914108", rang_SIXSHOOTER = "rbxassetid://132264967055524",
	passe_premium = "rbxassetid://139918989137217", passe_gratuit = "rbxassetid://139719736119500", saut_1 = "rbxassetid://118246844339861", saut_10 = "rbxassetid://122128579433672", starter_pack = "rbxassetid://114679042741693", x2_pieces = "rbxassetid://107489774976773",
	cadeau = "rbxassetid://136457847952410", cadeau_gros = "rbxassetid://79569198554932", mode_normal = "rbxassetid://97300830098782", mode_classe = "rbxassetid://133493233317171",
}
function S.img(nom)
	local id = S.IMAGES[nom]
	return (id and id ~= "") and id or nil
end
-- pièce du jeu (image, ou rond doré de secours)
function S.icPiece(parent, taille, props)
	local id = S.img("piece")
	local o
	if id then
		o = S.image(parent, { Image = id, Size = UDim2.fromOffset(taille, taille) })
	else
		o = S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundColor3 = S.THEME.piece })
		S.arrondi(o, taille)
		S.contour(o, math.max(1, taille / 10), Color3.fromRGB(206, 104, 24), 0)
	end
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end

---------------------------------------------------------------------------
-- SONS : faits maison (audio/lobby, envoyés par le pilote) ; vide = petit clic de secours
---------------------------------------------------------------------------
S.SONS = {
	clic = "rbxassetid://9114770858", achat = "rbxassetid://138309872562566",
	-- 26 sons faits maison (audio/lobby_sons.py, envoyés le 2026-12-11). Leur force relative est DANS les fichiers :
	-- tous se jouent au même volume (0,6 x volume des effets). Instants à caler : audio/lobby/SONS.md
	Achat = "rbxassetid://124459017765415", Caisse_Secousse = "rbxassetid://85809407228370",
	Caisse_Ouverture = "rbxassetid://127673792760827", Revele_Standard = "rbxassetid://77658621419797",
	Revele_Uncommon = "rbxassetid://129836422395883", Revele_Rare = "rbxassetid://89331348324647",
	Revele_Epic = "rbxassetid://74564886798744", Revele_Legendary = "rbxassetid://101382256939928",
	Revele_Mythic = "rbxassetid://140084106261968", Revele_Limited = "rbxassetid://84237513404078",
	Doublon = "rbxassetid://97247162088853", Refus = "rbxassetid://103384293678957",
	Reclamer = "rbxassetid://86920374040496", Palier = "rbxassetid://132522902649702",
	Jour = "rbxassetid://117361437078614", Jour10 = "rbxassetid://130414999813729",
	Classe_Trouve = "rbxassetid://128537420605432", Classe_Monte = "rbxassetid://136457768249783",
	Classe_Descend = "rbxassetid://107813572451081", Classe_Victoire = "rbxassetid://118104823324268",
	Classe_Defaite = "rbxassetid://130696286973294", Manche = "rbxassetid://122418215710571",
	Portail = "rbxassetid://98192184202553", Ouvrir = "rbxassetid://114158328105858",
	Fermer = "rbxassetid://79450548307240", Roulette_Tic = "rbxassetid://121126265116304",
}
-- volumes à part (les 2 sons de secours) ; les autres : 0,6
local VOLUMES = { clic = 0.2, achat = 0.34 }
local modeles = {}
local function volumeEffets()
	local ok, reg = pcall(function()
		return game:GetService("HttpService"):JSONDecode(joueur:GetAttribute("ReglagesActifs") or "{}")
	end)
	return (ok and type(reg) == "table" and tonumber(reg.volEffets)) or 0.8
end
-- joue un son du lobby ; renvoie le Sound (ou nil)
function S.son(nom, vitesse, volume)
	local id = S.SONS[nom]
	if not id or id == "" then
		if nom == "clic" or nom == "achat" then return nil end
		-- secours : un clic ou le son d'achat
		id = (nom == "Achat" or nom == "Reclamer" or string.sub(nom, 1, 6) == "Revele") and S.SONS.achat or S.SONS.clic
	end
	local vol = volumeEffets() * (volume or VOLUMES[nom] or 0.6)
	if vol <= 0.005 then return nil end
	local m = modeles[id]
	if not m then
		m = Instance.new("Sound")
		m.SoundId = id
		modeles[id] = m
	end
	local s = m:Clone()
	s.Volume = vol
	s.PlaybackSpeed = vitesse or 1
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 8)
	return s
end
function S.precharger()
	local liste = {}
	for _, id in pairs(S.SONS) do
		if id ~= "" then
			local s = Instance.new("Sound")
			s.SoundId = id
			modeles[id] = s
			table.insert(liste, s)
		end
	end
	for _, id in pairs(S.IMAGES) do
		if id ~= "" then
			local i = Instance.new("ImageLabel")
			i.Image = id
			table.insert(liste, i)
		end
	end
	task.spawn(function() pcall(function() ContentProvider:PreloadAsync(liste) end) end)
end

---------------------------------------------------------------------------
-- APERÇU 3D d'une arme dans un ViewportFrame (le même modèle que dans la main : ArenaModeles)
-- genre = "Sheriff" ou "Knife" ; id = id du skin (couteau : id de skin de Sheriff, « K_... », ou le Classic)
-- angle = rotation en degrés autour de l'axe vertical (pour faire tourner : rappeler S.tournerApercu)
---------------------------------------------------------------------------
local dossierModeles = ReplicatedStorage:WaitForChild("ArenaModeles")
local METALLIQUES = { [Enum.Material.Metal] = true, [Enum.Material.Foil] = true, [Enum.Material.DiamondPlate] = true, [Enum.Material.CorrodedMetal] = true }
function S.modeleArme(genre, id)
	return dossierModeles:FindFirstChild(genre .. "_" .. tostring(id))
end
function S.apercuArme(vp, genre, id, opts)
	opts = opts or {}
	vp:ClearAllChildren()
	vp.BackgroundTransparency = opts.fond and 0 or 1
	vp.Ambient = Color3.fromRGB(170, 170, 180)
	vp.LightColor = Color3.fromRGB(255, 255, 255)
	vp.LightDirection = Vector3.new(-0.4, -1, -0.6)
	local source = S.modeleArme(genre, id)
	if not source then return nil end
	local m = Instance.new("Model")
	local plusGrande, volMax = nil, 0
	for _, p in ipairs(source:GetDescendants()) do
		if p:IsA("BasePart") and p.Transparency < 0.95 then
			local c = p:Clone()
			for _, ch in ipairs(c:GetChildren()) do
				if not (ch:IsA("SurfaceAppearance") or ch:IsA("DataModelMesh") or ch:IsA("Decal")) then ch:Destroy() end
			end
			-- une ViewportFrame n'a pas de reflets : la texture MÉTALLIQUE du RGX y sort presque noire (Gold, Desert Tan...
			-- se ressemblaient tous). Pour le Sheriff, on montre alors la couleur de la pièce (celle du camo).
			local sa = genre == "Sheriff" and METALLIQUES[c.Material] and c:FindFirstChildOfClass("SurfaceAppearance")
			if sa then
				local ok, carte = pcall(function() return sa.MetalnessMap end)
				if not ok or carte ~= "" then
					sa:Destroy()
					c.Material = Enum.Material.SmoothPlastic
				end
			end
			c.Anchored = true
			c.Parent = m
			local vol = c.Size.X * c.Size.Y * c.Size.Z
			if vol > volMax then plusGrande, volMax = c, vol end
		end
	end
	if not plusGrande then return nil end
	local poignee = source:FindFirstChild("Handle")
	m.WorldPivot = (poignee and poignee:IsA("BasePart")) and poignee.CFrame or plusGrande.CFrame
	-- repère : canon / lame à DROITE, dessus en HAUT, vu de profil
	local cf, taille = m:GetBoundingBox()
	local droite, haut = cf.LookVector, cf.UpVector
	local regard = haut:Cross(droite)
	m.Parent = vp
	local cam = Instance.new("Camera")
	cam.FieldOfView = 26
	cam.Parent = vp
	vp.CurrentCamera = cam
	local inc = math.rad(genre == "Knife" and 20 or 8)
	local rayon = math.max(taille.X, taille.Y, taille.Z) * 0.5
	local d = rayon / math.tan(math.rad(cam.FieldOfView / 2)) * (opts.recul or 1.12)
	local centre = cf.Position
	local base = CFrame.fromMatrix(centre, droite, haut) * CFrame.Angles(0, 0, -inc)
	local etat = { modele = m, cam = cam, centre = centre, base = base, regard = regard, d = d, haut = haut }
	function etat.placer(angleDeg)
		local rot = CFrame.fromAxisAngle(haut, math.rad(angleDeg or 0))
		local dir = rot:VectorToWorldSpace(-regard)
		cam.CFrame = CFrame.lookAt(centre + dir * d, centre, haut)
	end
	etat.placer(opts.angle or 0)
	return etat
end

return S
