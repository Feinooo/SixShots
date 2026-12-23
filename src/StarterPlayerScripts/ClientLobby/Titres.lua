--[[
	SIX SHOTS — LOBBY : MES TITRES (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23
	Demande du user : « un endroit où l'on peut équiper les titres qu'on a, ou les déséquiper si on le veut ». C'est l'onglet TITLES de
	l'inventaire (Inventaire.lua appelle M.construire puis M.maj) :
	  - à gauche, comment les autres le voient : ses plaques (les vraies, TitreVIP.plaque), son badge, son pseudo, son tag du chat ;
	  - à droite, une ligne par titre : OWNER ou ADMIN (seulement s'il l'est), VIP (sinon où l'avoir), badges « VIP SEASON n », avec
	    WEAR IT / TAKE OFF. Plusieurs titres peuvent être mis en même temps ; un seul badge à la fois.
	Le serveur garde le choix (actions Titre et Badge) ; tout se lit dans les attributs du joueur et dans Et.
]]

local Players = game:GetService("Players")

local M = {}
local joueur = Players.LocalPlayer
local ctx, C, S, Et, P
local U = {}
local BLANC = Color3.new(1, 1, 1)
local GRIS = Color3.fromRGB(176, 186, 210)
local CHAMPAGNE = Color3.fromRGB(236, 206, 146)
local COULEUR = { OWNER = Color3.fromRGB(255, 90, 107), ADMIN = Color3.fromRGB(143, 196, 255), VIP = Color3.fromRGB(242, 207, 126) }
local TEXTES = { OWNER = "The creator of the game", ADMIN = "Helps the creator run the game", VIP = "Yours until the season ends" }

local function ligne(parent, txt, props, max, couleur)
	local t = S.texte(parent, { Text = txt, TextSize = max, TextColor3 = couleur or BLANC, TextXAlignment = Enum.TextXAlignment.Left })
	for k, v in pairs(props) do t[k] = v end
	S.uneLigne(t, max, 9)
	S.contourTexte(t, max >= 20 and 2 or 1.3, S.ENCRE, 0)
	return t
end

local function badge(parent, n, props)
	local id = C.BADGES_VIP[n]
	if not id then return S.dessin(parent, "gemme", props, CHAMPAGNE) end
	local i = S.image(parent, { Image = "rbxassetid://" .. id, ScaleType = Enum.ScaleType.Fit })
	for k, v in pairs(props) do i[k] = v end
	return i
end

-- la liste des lignes : { genre = "titre" | "badge", id | n, aMoi, mis }
local function lignes()
	local l, aMoi = {}, C.titresPossedes(joueur)
	for _, id in ipairs(C.TITRES) do
		local possede = table.find(aMoi, id) ~= nil
		if possede or id == "VIP" then
			table.insert(l, { genre = "titre", id = id, aMoi = possede, mis = possede and not C.titreCache(joueur, id) })
		end
	end
	local badges, porte = Et.badges(), tonumber(joueur:GetAttribute("BadgeSaison"))
	for _, n in ipairs(badges) do table.insert(l, { genre = "badge", n = n, aMoi = true, mis = porte == n }) end
	local t = workspace:GetServerTimeNow()
	local s = C.saisonActuelle(t) or C.saisonProchaine(t)
	if s and not table.find(badges, s.n) then table.insert(l, { genre = "badge", n = s.n, aMoi = false, mis = false }) end
	return l
end

local function changer(e, b)
	if U.occupe then return end
	U.occupe = true
	S.desactiver(b, true, "...")
	task.spawn(function()
		local ok, msg
		if e.genre == "titre" then ok, msg = Et.action("Titre", e.id, not e.mis) else ok, msg = Et.action("Badge", not e.mis and e.n) end
		U.occupe = false
		if not ok then P.toast(tostring(msg or "Error"), false) end
		U.cle = nil
		M.maj()
	end)
end

local function construireLigne(e, ordre)
	local h, hB = U.tel and 78 or 92, S.hauteurBouton()
	local f = S.panneauSombre(U.liste, { Name = "Ligne" .. (e.id or e.n), LayoutOrder = ordre, Size = UDim2.new(1, 0, 0, h) })
	if e.mis then S.contour(f, 2.5, S.THEME.dore, 0).ApplyStrokeMode = Enum.ApplyStrokeMode.Border end
	local vue = S.cadre(f, { Name = "Vue", Size = UDim2.new(0, 168, 1, 0), BackgroundTransparency = 1 })
	local nom, quoi, couleur
	if e.genre == "titre" then
		ctx.modules.TitreVIP.plaque(vue, e.id, U.tel and 38 or 42, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5) })
		nom, couleur = e.id, COULEUR[e.id]
		quoi = e.aMoi and TEXTES[e.id] or "Comes with the season VIP, in the shop"
	else
		local b = badge(vue, e.n, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(h - 14, h - 14) })
		if not e.aMoi and b:IsA("ImageLabel") then b.ImageTransparency = 0.45 end
		nom, couleur = C.nomBadge(e.n), CHAMPAGNE
		quoi = e.aMoi and "Yours forever!" or "For everyone who had the VIP this season"
	end
	local lB = 134
	ligne(f, nom, { Position = UDim2.new(0, 176, 0.5, -28), Size = UDim2.new(1, -(176 + lB + 26), 0, 28) }, 24, couleur)
	ligne(f, quoi, { Position = UDim2.new(0, 176, 0.5, 4), Size = UDim2.new(1, -(176 + lB + 26), 0, 20) }, 16, GRIS)
	local place = { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(lB, hB), TextSize = 19 }
	if e.aMoi then
		local b = e.mis and S.boutonGris(f, "TAKE OFF", place) or S.boutonVert(f, "WEAR IT", place)
		S.uneLigne(b, 19, 9)
		b.Activated:Connect(function() changer(e, b) end)
	elseif e.genre == "titre" then
		local b = S.boutonOr(f, "GET VIP", place)
		S.uneLigne(b, 19, 9)
		b.Activated:Connect(function() ctx.ouvrir("boutique", { onglet = "vip" }) end)
	else
		S.dessin(f, "cadenas", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -(14 + lB / 2), 0.5, 0), Size = UDim2.fromOffset(34, 34) })
	end
end

-- à gauche : comme les autres le voient
local function majApercu()
	for _, o in ipairs(U.rangee:GetChildren()) do
		if o:IsA("GuiObject") then o:Destroy() end
	end
	local montres = C.titresMontres(joueur)
	local h = #montres > 1 and (U.tel and 34 or 40) or (U.tel and 40 or 50)
	for i, id in ipairs(montres) do ctx.modules.TitreVIP.plaque(U.rangee, id, h, { LayoutOrder = i }) end
	if U.badge then U.badge:Destroy() U.badge = nil end
	local n = tonumber(joueur:GetAttribute("BadgeSaison"))
	if n then U.badge = badge(U.nomLigne, n, { LayoutOrder = 1, Size = UDim2.fromOffset(38, 38) }) end
	local tag = ""
	for _, id in ipairs(montres) do tag ..= string.format('<font color="#%s">[%s]</font> ', COULEUR[id]:ToHex(), id) end
	U.chat.Text = tag .. joueur.DisplayName .. ": gg!"
end

function M.construire(zone, contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	U.tel = S.Ecran.telephone()
	U.racine = zone
	local g = S.panneauSombre(zone, { Name = "Apercu", Size = UDim2.new(0.4, -8, 1, 0) })
	ligne(g, "How others see you in the lobby", { Position = UDim2.fromOffset(14, 12), Size = UDim2.new(1, -28, 0, 22), TextXAlignment = Enum.TextXAlignment.Center }, 17, GRIS)
	U.rangee = S.cadre(g, { Name = "Plaques", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0.3, 0), Size = UDim2.new(1, -20, 0, 56), BackgroundTransparency = 1, ZIndex = 3 })
	local lr = S.liste(U.rangee, 10, true, Enum.HorizontalAlignment.Center)
	lr.VerticalAlignment = Enum.VerticalAlignment.Center
	U.nomLigne = S.cadre(g, { Name = "Pseudo", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.3, 4), Size = UDim2.new(1, -20, 0, 40), BackgroundTransparency = 1, ZIndex = 3 })
	local ln = S.liste(U.nomLigne, 6, true, Enum.HorizontalAlignment.Center)
	ln.VerticalAlignment = Enum.VerticalAlignment.Center
	local nom = S.texte(U.nomLigne, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 32), AutomaticSize = Enum.AutomaticSize.X, Text = joueur.DisplayName, TextSize = 26, ZIndex = 3 })
	nom.AutoLocalize = false
	nom:SetAttribute("SansTraduction", true)
	S.contourTexte(nom, 2, S.ENCRE, 0)
	-- sa tête dans un rond clair (un avatar tout noir se voit aussi)
	local zt = S.cadre(g, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.3, 54), Size = UDim2.new(0.9, 0, 0.7, -(54 + 66)), BackgroundTransparency = 1, ZIndex = 2 })
	local tete = S.image(zt, { Name = "Tete", Image = "rbxthumb://type=AvatarHeadShot&id=" .. math.max(1, joueur.UserId) .. "&w=420&h=420", AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Fit, ZIndex = 2 })
	tete.BackgroundTransparency = 0
	tete.BackgroundColor3 = Color3.fromRGB(104, 118, 156)
	S.arrondi(tete, 1000)
	S.contour(tete, 3, CHAMPAGNE, 0).ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	Instance.new("UIAspectRatioConstraint").Parent = tete
	local chat = S.cadre(g, { Name = "Chat", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = UDim2.new(1, -24, 0, 38), BackgroundColor3 = Color3.fromRGB(12, 14, 22),
		BackgroundTransparency = 0.2, ZIndex = 3 })
	S.arrondi(chat, 10)
	U.chat = ligne(chat, "", { Position = UDim2.fromOffset(12, 0), Size = UDim2.new(1, -24, 1, 0), RichText = true, ZIndex = 4 }, 17)
	U.chat.AutoLocalize = false
	U.chat:SetAttribute("SansTraduction", true)
	local d = S.cadre(zone, { Name = "Liste", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.6, -8, 1, 0), BackgroundTransparency = 1 })
	ligne(d, "Wear one, several or none. They show above your head and in the chat.", { Position = UDim2.fromOffset(4, 0), Size = UDim2.new(1, -8, 0, 24) }, 17, GRIS)
	U.liste = S.defilante(d, { Position = UDim2.fromOffset(0, 30), Size = UDim2.new(1, 0, 1, -30) })
	S.marge(U.liste, 4, 10, 8, 4)
	S.liste(U.liste, 10)
	for _, a in ipairs({ "Titre", "VIP", "TitresCaches", "BadgeSaison" }) do
		joueur:GetAttributeChangedSignal(a):Connect(function()
			if U.racine.Visible and not U.occupe then M.maj() end
		end)
	end
end

-- refait seulement ce qui a changé (une clé résume l'écran)
function M.maj()
	if not U.racine then return end
	local l, cle = lignes(), {}
	for _, e in ipairs(l) do table.insert(cle, (e.id or e.n) .. tostring(e.aMoi) .. tostring(e.mis)) end
	cle = table.concat(cle, "|")
	if U.cle == cle then return end
	U.cle = cle
	for _, o in ipairs(U.liste:GetChildren()) do
		if o:IsA("GuiObject") then o:Destroy() end
	end
	for i, e in ipairs(l) do construireLigne(e, i) end
	majApercu()
end

return M
