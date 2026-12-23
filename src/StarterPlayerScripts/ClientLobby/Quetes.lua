--[[
	SIX SHOTS — LOBBY : QUÊTES (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-23
	Demande du user : des quêtes « pas trop cheat mais quand même sympa », et les Sheriffs communs à débloquer dedans.
	Panneau « quetes » (QUESTS), 3 onglets :
	  - DAILY et WEEKLY : 3 quêtes (texte, barre, récompense, CLAIM) + la ligne dorée « FINISH ALL 3 QUESTS » (une caisse) ; en haut à
	    droite, le compte à rebours avant les prochaines ;
	  - REVOLVERS : une carte par Sheriff COMMON (l'arme en 3D, sa quête, CLAIM). Clic sur l'arme = sa vitrine.
	+ la petite annonce « QUEST COMPLETE! » en haut de l'écran, en match comme au lobby, et la pastille du bouton QUESTS.
	Tout vient du serveur (Et.etat.q : format dans ServerScriptService.Quetes) ; catalogue : ReplicatedStorage.QuetesCommun.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Q = require(ReplicatedStorage:WaitForChild("QuetesCommun"))

local M = {}

local ctx, C, S, Et, P
local U = { pages = {}, lignes = { j = {}, s = {} }, armes = {} }
local construit = false
local enRoute = {}   -- réclamations parties au serveur (un double clic ne compte qu'une fois)
local jeton = 0      -- change à chaque ouverture / fermeture (arrête le compte à rebours et l'arme qui tourne)
local ONGLETS = { "j", "s", "a" }
local BONUS = { j = "jb", s = "sb" }
local FIN = { j = "jf", s = "sf" }
local FOND = Color3.fromRGB(26, 30, 44)
local OR = Color3.fromRGB(255, 196, 40)
local BLANC = Color3.new(1, 1, 1)

---------------------------------------------------------------------------
-- LIRE L'ÉTAT
---------------------------------------------------------------------------
local function etatQ() return type(Et.etat.q) == "table" and Et.etat.q or {} end
local function liste(cle)
	local l = etatQ()[cle]
	return type(l) == "table" and l or {}
end
local function avancement(e) return math.max(0, tonumber(e and e.n) or 0) end
local function finie(e)
	local x = e and Q.PAR_ID[e.id]
	return x ~= nil and avancement(e) >= x.but
end
local function nbFinies(cle)
	local n = 0
	for _, e in ipairs(liste(cle)) do
		if finie(e) then n += 1 end
	end
	return n
end
-- à réclamer dans un onglet
local function aReclamer(cle)
	local n = 0
	if cle == "a" then
		local a = etatQ().a
		for _, x in ipairs(Q.ARMES) do
			local v = type(a) == "table" and tonumber(a[x.arme])
			if v and v >= x.but then n += 1 end
		end
		return n
	end
	for _, e in ipairs(liste(cle)) do
		if finie(e) and not e.r then n += 1 end
	end
	if nbFinies(cle) == 3 and not etatQ()[BONUS[cle]] then n += 1 end
	return n
end

---------------------------------------------------------------------------
-- BRIQUES
---------------------------------------------------------------------------
-- barre d'avancement ; renvoie régler(fraction)
local function barre(parent, props, couleur)
	local fond = S.cadre(parent, { Name = "Barre", BackgroundColor3 = Color3.fromRGB(52, 60, 86), BackgroundTransparency = 0.1 })
	S.appliquer(fond, props)
	S.arrondi(fond, 8)
	S.contour(fond, 1.5, S.ENCRE, 0.2)
	local plein = S.cadre(fond, { Name = "Plein", Size = UDim2.fromScale(0, 1), BackgroundColor3 = couleur })
	S.arrondi(plein, 8)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(BLANC, Color3.fromRGB(190, 190, 190))
	g.Parent = plein
	return function(f)
		f = math.clamp(f, 0, 1)
		plein.Visible = f > 0
		plein.Size = UDim2.fromScale(math.max(f, 0.03), 1)
		plein.BackgroundColor3 = f >= 1 and S.THEME.vertHaut or couleur
	end
end

-- la droite d'une ligne ou d'une carte : « 7 / 15 », puis le bouton CLAIM, puis la coche. Renvoie régler(etat, texte).
local function fin(parent, props, surClaim)
	local zone = S.cadre(parent, { Name = "Fin", BackgroundTransparency = 1 })
	S.appliquer(zone, props)
	local compte = S.texte(zone, { Name = "Compte", Size = UDim2.fromScale(1, 1), Text = "", TextSize = 22 })
	S.uneLigne(compte, 22, 10)
	S.contourTexte(compte, 1.8, S.ENCRE, 0)
	-- (le bouton 3D porte sa propre échelle de survol : il remplit la zone)
	local b = S.boutonVert(zone, "CLAIM", { Name = "Claim", Size = UDim2.fromScale(1, 1), TextSize = 22, Visible = false })
	S.uneLigne(b, 22, 10)
	b:SetAttribute("SansSon", true) -- le son de la récompense part à la réponse du serveur
	b.Activated:Connect(surClaim)
	local coche = S.dessin(zone, "coche", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(38, 38), Visible = false })
	return function(etat, texte)
		compte.Visible = etat == "encours"
		if texte then compte.Text = texte end
		b.Visible = etat == "reclamer"
		coche.Visible = etat == "pris"
	end
end

local function couleurLigne(cadre, etat)
	local l = cadre:FindFirstChild("Lisere")
	if not l then return end
	local pret = etat == "reclamer"
	l.Color = pret and S.THEME.vertHaut or BLANC
	l.Transparency = pret and 0 or 0.9
	l.Thickness = pret and 2.5 or 1.5
	cadre.BackgroundTransparency = etat == "pris" and 0.55 or 0.15
end

---------------------------------------------------------------------------
-- RÉCLAMER
---------------------------------------------------------------------------
-- lignes reçues -> « 80 COINS + 100 XP » (nil s'il n'y a pas de pièces), et la première caisse
local function resume(lignes)
	local pieces, xp, caisse = 0, 0, nil
	for _, l in ipairs(type(lignes) == "table" and lignes or {}) do
		if l.t == "pieces" then pieces += tonumber(l.n) or 0
		elseif l.t == "xp" then xp += tonumber(l.n) or 0
		elseif l.t == "caisse" then caisse = caisse or l end
	end
	return pieces > 0 and (C.formater(pieces) .. " COINS + " .. C.formater(xp) .. " XP") or nil, caisse
end
local function montrerGains(lignes, titreEcran)
	local texte = resume(lignes)
	local B = ctx.modules.Boutique
	if texte then
		P.toast("YOU GOT: " .. texte, true)
	elseif B and B.ecranGains and type(lignes) == "table" then
		B.ecranGains(titreEcran, nil, lignes) -- une caisse ou un Sheriff : le grand écran
	end
end

local rafraichir
local function reclamer(groupe, quoi, id)
	local cle = groupe .. tostring(quoi)
	if enRoute[cle] then return end
	enRoute[cle] = true
	local ok, res = Et.action("Quete", groupe, quoi, id)
	enRoute[cle] = nil
	if not ok then
		P.toast(tostring(res or "Error"), false)
	else
		S.son("Reclamer")
		montrerGains(res, groupe == "a" and "NEW REVOLVER!" or "QUEST REWARD")
	end
	rafraichir()
end

---------------------------------------------------------------------------
-- PAGES DAILY / WEEKLY
---------------------------------------------------------------------------
local L_FIN, L_GAIN = 150, 150 -- largeurs : zone CLAIM, récompense

local function ligneQuete(parent, cle, i)
	local f = S.encart(parent, { Name = "Quete_" .. i, LayoutOrder = i, Size = UDim2.new(1, 0, 0.25, -9), BackgroundColor3 = FOND })
	local titre = S.texte(f, { Name = "Titre", Position = UDim2.new(0, 18, 0.12, 0), Size = UDim2.new(1, -(L_FIN + L_GAIN + 58), 0.42, 0), Text = "",
		TextSize = 22, TextXAlignment = Enum.TextXAlignment.Left })
	S.uneLigne(titre, 22, 10)
	S.contourTexte(titre, 1.8, S.ENCRE, 0)
	local regler = barre(f, { Position = UDim2.new(0, 18, 0.64, 0), Size = UDim2.new(1, -(L_FIN + L_GAIN + 66), 0, 14) }, S.THEME.bleu)
	-- récompense : la pièce et son nombre, l'XP dessous
	local gain = S.cadre(f, { Name = "Gain", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -(L_FIN + 26), 0.5, 0), Size = UDim2.new(0, L_GAIN, 0, 58),
		BackgroundTransparency = 1 })
	local haut = S.cadre(gain, { Size = UDim2.new(1, 0, 0, 34), BackgroundTransparency = 1 })
	local l = S.liste(haut, 6, true, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.icPiece(haut, 30, { LayoutOrder = 1 })
	local pieces = S.texte(haut, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 24, TextColor3 = S.THEME.piece })
	S.contourTexte(pieces, 1.8, S.ENCRE, 0)
	local xp = S.texte(gain, { Position = UDim2.fromOffset(0, 36), Size = UDim2.new(1, 0, 0, 20), Text = "", TextSize = 16, TextColor3 = Color3.fromRGB(56, 204, 255) })
	S.contourTexte(xp, 1.3, S.ENCRE, 0)
	local reglerFin = fin(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(L_FIN, S.hauteurBouton()) }, function()
		local e = liste(cle)[i]
		if e then reclamer(cle, i, e.id) end
	end)
	U.lignes[cle][i] = function()
		local e = liste(cle)[i]
		local x = e and Q.PAR_ID[e.id]
		f.Visible = x ~= nil
		if not x then return end
		local n = math.min(avancement(e), x.but)
		local etat = e.r and "pris" or (n >= x.but and "reclamer" or "encours")
		titre.Text = Q.texte(x)
		titre.TextColor3 = e.r and S.THEME.gris or BLANC
		regler(n / x.but)
		pieces.Text = C.formater(x.pieces)
		xp.Text = "+" .. C.formater(x.xp) .. " XP"
		reglerFin(etat, n .. " / " .. x.but)
		couleurLigne(f, etat)
	end
end

local function ligneBonus(parent, cle)
	local r = cle == "j" and Q.JOUR_BONUS or Q.SEMAINE_BONUS
	local cai = C.CAISSE[r.id]
	local f = S.encart(parent, { Name = "Bonus", LayoutOrder = 9, Size = UDim2.new(1, 0, 0.25, -9), BackgroundColor3 = Color3.fromRGB(74, 58, 24) })
	local titre = S.texte(f, { Name = "Titre", Position = UDim2.new(0, 18, 0.12, 0), Size = UDim2.new(1, -(L_FIN + L_GAIN + 58), 0.42, 0), Text = "FINISH ALL 3 QUESTS",
		TextSize = 22, TextColor3 = OR, TextXAlignment = Enum.TextXAlignment.Left })
	S.uneLigne(titre, 22, 10)
	S.contourTexte(titre, 1.8, S.ENCRE, 0)
	local regler = barre(f, { Position = UDim2.new(0, 18, 0.64, 0), Size = UDim2.new(1, -(L_FIN + L_GAIN + 66), 0, 14) }, OR)
	-- la caisse : clic = ses chances (règles Roblox)
	local gain = Instance.new("TextButton")
	gain.Name = "Caisse"
	gain.Text = ""
	gain.AutoButtonColor = false
	gain.BackgroundTransparency = 1
	gain.AnchorPoint = Vector2.new(1, 0.5)
	gain.Position = UDim2.new(1, -(L_FIN + 26), 0.5, 0)
	gain.Size = UDim2.new(0, L_GAIN, 0.92, 0)
	gain.Parent = f
	local img = S.img("caisse_" .. r.id)
	if img then S.image(gain, { Image = img, Position = UDim2.fromScale(0, 0), Size = UDim2.new(1, 0, 1, -20) }) end
	local nom = S.texte(gain, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 20), Text = cai and cai.nom or r.id, TextSize = 15 })
	S.uneLigne(nom, 15, 8)
	S.contourTexte(nom, 1.3, S.ENCRE, 0)
	S.survol(gain, 1.05)
	gain.Activated:Connect(function()
		S.son("clic")
		ctx.ouvrir("caisses", { caisse = r.id, cotes = true })
	end)
	local reglerFin = fin(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(L_FIN, S.hauteurBouton()) }, function()
		reclamer(cle, "bonus")
	end)
	U.lignes[cle].bonus = function()
		local n = nbFinies(cle)
		local etat = etatQ()[BONUS[cle]] and "pris" or (n >= 3 and "reclamer" or "encours")
		regler(n / 3)
		reglerFin(etat, n .. " / 3")
		couleurLigne(f, etat)
	end
end

local function pageSerie(parent, cle)
	local page = S.cadre(parent, { Name = "Page_" .. cle, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	S.marge(page, 3, 3, 3, 3)
	S.liste(page, 12)
	for i = 1, 3 do ligneQuete(page, cle, i) end
	ligneBonus(page, cle)
	return page
end

---------------------------------------------------------------------------
-- PAGE REVOLVERS
---------------------------------------------------------------------------
local function carteArme(parent, x, ordre)
	local o = C.OBJET[x.arme]
	local f = S.encart(parent, { Name = "Arme_" .. x.arme, LayoutOrder = ordre, BackgroundColor3 = FOND })
	local vue = Instance.new("TextButton")
	vue.Name = "Vue"
	vue.Text = ""
	vue.AutoButtonColor = false
	vue.BackgroundTransparency = 1
	vue.Position = UDim2.fromScale(0.02, 0.06)
	vue.Size = UDim2.fromScale(0.4, 0.88)
	vue.Parent = f
	local vp = Instance.new("ViewportFrame")
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Parent = vue
	local apercu = S.apercuArme(vp, "Sheriff", x.arme, { angle = 18, recul = 1.0 })
	S.survol(vue, 1.05)
	vue.Activated:Connect(function()
		S.son("clic")
		S.vitrine(ctx, x.arme, "quetes")
	end)
	local d = S.cadre(f, { Name = "Infos", Position = UDim2.fromScale(0.44, 0), Size = UDim2.fromScale(0.53, 1), BackgroundTransparency = 1 })
	local nom = S.texte(d, { Position = UDim2.fromScale(0, 0.07), Size = UDim2.fromScale(1, 0.2), Text = string.upper(o and o.nom or x.arme), TextSize = 26,
		TextXAlignment = Enum.TextXAlignment.Left })
	S.uneLigne(nom, 26, 12)
	S.contourTexte(nom, 2, S.ENCRE, 0)
	local texte = S.texte(d, { Position = UDim2.fromScale(0, 0.28), Size = UDim2.fromScale(1, 0.18), Text = Q.texte(x), TextSize = 18, TextColor3 = S.THEME.gris,
		TextXAlignment = Enum.TextXAlignment.Left })
	S.uneLigne(texte, 18, 9)
	S.contourTexte(texte, 1.3, S.ENCRE, 0)
	local regler = barre(d, { Position = UDim2.fromScale(0, 0.5), Size = UDim2.new(1, 0, 0, 14) }, S.THEME.bleu)
	local reglerFin = fin(d, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 0.95), Size = UDim2.new(1, 0, 0, S.hauteurBouton()) }, function()
		reclamer("a", x.arme)
	end)
	table.insert(U.armes, { cadre = f, apercu = apercu, maj = function()
		local a = etatQ().a
		local v = type(a) == "table" and tonumber(a[x.arme]) or nil
		f.Visible = v ~= nil
		if not v then return end
		local aLui = v < 0
		local n = aLui and x.but or math.min(v, x.but)
		local etat = aLui and "pris" or (n >= x.but and "reclamer" or "encours")
		regler(n / x.but)
		reglerFin(etat, n .. " / " .. x.but)
		couleurLigne(f, etat)
		f.BackgroundTransparency = 0.15 -- (l'arme gagnée reste bien visible)
	end })
end

local function pageArmes(parent)
	local page = S.cadre(parent, { Name = "Page_a", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	U.noteArmes = S.sousTexte(page, "", { Size = UDim2.new(1, 0, 0, 24), TextSize = 17 })
	S.uneLigne(U.noteArmes, 17, 9)
	local zone = S.cadre(page, { Position = UDim2.fromOffset(0, 32), Size = UDim2.new(1, 0, 1, -32), BackgroundTransparency = 1 })
	S.marge(zone, 3, 3, 3, 3)
	local g = S.grille(zone, UDim2.new(0.5, -7, 0.5, -7), UDim2.fromOffset(14, 14))
	g.HorizontalAlignment = Enum.HorizontalAlignment.Center
	for i, x in ipairs(Q.ARMES) do
		if C.OBJET[x.arme] and Et.installe(x.arme) then carteArme(zone, x, i) end
	end
	return page
end

---------------------------------------------------------------------------
-- PANNEAU
---------------------------------------------------------------------------
local function majCompte()
	local cle = ONGLETS[U.onglets.actif() or 1]
	local t = tonumber(etatQ()[FIN[cle] or ""])
	U.prochaines.Visible = t ~= nil
	if t then U.compte.Text = S.compteARebours(math.max(0, t - workspace:GetServerTimeNow())) end
end

rafraichir = function()
	if not construit then return end
	for _, cle in ipairs({ "j", "s" }) do
		for _, maj in pairs(U.lignes[cle]) do maj() end
	end
	for _, c in ipairs(U.armes) do c.maj() end
	U.noteArmes.Text = type(etatQ().a) == "table" and "Each quest unlocks a revolver for good. No time limit!"
		or "Choose your first revolver to start these quests."
	for i, cle in ipairs(ONGLETS) do
		local n = aReclamer(cle)
		U.onglets.badge(i, n > 0 and n or nil)
	end
	majCompte()
end

local function construire(contenu)
	local hO = S.tactile() and 46 or 40
	local corps = S.cadre(contenu, { Name = "Corps", Position = UDim2.fromOffset(0, hO + 14), Size = UDim2.new(1, 0, 1, -(hO + 14)), BackgroundTransparency = 1 })
	U.pages.j, U.pages.s, U.pages.a = pageSerie(corps, "j"), pageSerie(corps, "s"), pageArmes(corps)
	U.prochaines = S.cadre(contenu, { Name = "Prochaines", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(0, hO),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local l = S.liste(U.prochaines, 10, true, Enum.HorizontalAlignment.Right)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	local t = S.texte(U.prochaines, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 24), AutomaticSize = Enum.AutomaticSize.X, Text = "NEW QUESTS IN", TextSize = 17, TextColor3 = S.THEME.gris })
	S.contourTexte(t, 1.3, S.ENCRE, 0)
	U.compte = S.texte(U.prochaines, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 28), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 22, TextColor3 = OR })
	S.contourTexte(U.compte, 1.8, S.ENCRE, 0)
	U.onglets = S.onglets(contenu, { "DAILY", "WEEKLY", "REVOLVERS" }, function(i)
		for k, cle in ipairs(ONGLETS) do U.pages[cle].Visible = k == i end
		if construit then majCompte() end
	end)
	construit = true
end

-- onglet à montrer en ouvrant : celui demandé, sinon celui où il y a quelque chose à réclamer, sinon le dernier vu
local function ongletDepart(args)
	local voulu = type(args) == "table" and args.onglet
	for i, cle in ipairs(ONGLETS) do
		if cle == voulu then return i end
	end
	for i, cle in ipairs(ONGLETS) do
		if aReclamer(cle) > 0 then return i end
	end
	return U.onglets.actif() or 1
end

-- tant que le panneau est ouvert : le compte à rebours, et les armes qui tournent doucement
local function animer()
	jeton += 1
	local mon = jeton
	task.spawn(function()
		while jeton == mon do
			majCompte()
			task.wait(1)
		end
	end)
	local angle = 18
	local conn
	conn = RunService.Heartbeat:Connect(function(dt)
		if jeton ~= mon then conn:Disconnect() return end
		if not U.pages.a.Visible then return end
		angle = (angle + dt * 24) % 360
		for _, c in ipairs(U.armes) do
			if c.apercu and c.cadre.Visible then c.apercu.placer(angle) end
		end
	end)
end

---------------------------------------------------------------------------
-- ANNONCE « QUEST COMPLETE! » (en match et au lobby) : jamais cliquable, une à la fois
---------------------------------------------------------------------------
local attente, enCours = {}, false
local pasAvant = 0 -- (le LEVEL UP du match passe d'abord : même endroit de l'écran)
-- hauteur : sous les pièces au lobby ; en match, juste sous les portraits du classement (ArenaJeu)
local function hauteur()
	local hud = ctx.gui.Parent and ctx.gui.Parent:FindFirstChild("ArenaHUD")
	local haut = hud and hud:FindFirstChild("TopLeaderboardHUD")
	if ctx.dansLobby() or not (haut and haut.Visible) then return 120 end
	local e = ctx.gui:FindFirstChildOfClass("UIScale")
	local y = haut.AbsolutePosition.Y + haut.AbsoluteSize.Y - ctx.gui.AbsolutePosition.Y
	return y / (e and e.Scale > 0 and e.Scale or 1) + 10
end
-- mort (écran ELIMINATED) ou palier en train de s'afficher : l'annonce attend
local function gene()
	if os.clock() < pasAvant then return true end
	if ctx.dansLobby() then return false end
	local perso = Players.LocalPlayer.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	return not (hum and hum.Health > 0)
end
local function uneAnnonce(a)
	task.wait(0.3)
	local t0 = os.clock()
	while gene() and os.clock() - t0 < 12 do task.wait(0.2) end
	local y = hauteur()
	local tel = S.Ecran.telephone()
	local h = tel and 48 or 56
	-- (CanvasGroup : tout s'efface ensemble)
	local g = Instance.new("CanvasGroup")
	g.Name = "AnnonceQuete"
	g.AnchorPoint = Vector2.new(0.5, 0)
	g.Position = UDim2.new(0.5, 0, 0, y - 16)
	g.Size = UDim2.fromOffset(0, h)
	g.AutomaticSize = Enum.AutomaticSize.X
	g.BackgroundColor3 = Color3.fromRGB(16, 18, 30)
	g.BackgroundTransparency = 0.12
	g.BorderSizePixel = 0
	g.GroupTransparency = 1
	g.ZIndex = 84
	S.arrondi(g, 14)
	S.marge(g, 0, 20, 0, 10)
	local l = S.liste(g, 10, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	S.iconeMenu(g, "menu_quetes", { LayoutOrder = 1, Size = UDim2.fromOffset(h - 10, h - 10) })
	local d = S.cadre(g, { LayoutOrder = 2, Size = UDim2.fromOffset(0, h), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local lt = S.liste(d, 0)
	lt.VerticalAlignment = Enum.VerticalAlignment.Center
	local t1 = S.texte(d, { LayoutOrder = 1, Size = UDim2.fromOffset(0, tel and 18 or 22), AutomaticSize = Enum.AutomaticSize.X, Text = a[1], TextSize = tel and 16 or 19, TextColor3 = OR,
		TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(t1, 1.4, S.ENCRE, 0)
	local t2 = S.texte(d, { LayoutOrder = 2, Size = UDim2.fromOffset(0, tel and 18 or 20), AutomaticSize = Enum.AutomaticSize.X, Text = a[2], TextSize = tel and 14 or 17,
		TextXAlignment = Enum.TextXAlignment.Left })
	S.contourTexte(t2, 1.3, S.ENCRE, 0)
	g.Parent = ctx.gui
	S.tween(g, 0.22, { GroupTransparency = 0, Position = UDim2.new(0.5, 0, 0, y) })
	S.son("Reclamer", 1.15, 0.6)
	t0 = os.clock()
	while os.clock() - t0 < 2.8 and not gene() do task.wait(0.1) end
	S.tween(g, 0.3, { GroupTransparency = 1 })
	task.wait(0.34)
	g:Destroy()
end
local function annoncer(titre, texte)
	table.insert(attente, { titre, texte })
	if enCours then return end
	enCours = true
	task.spawn(function()
		while attente[1] do
			local ok, err = pcall(uneAnnonce, table.remove(attente, 1))
			if not ok then warn("[LOBBY] annonce de quête : " .. tostring(err)) end
		end
		enCours = false
	end)
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	P.enregistrer("quetes", {
		titre = "QUESTS", icone = "menu_quetes", largeur = 1080, hauteur = 680, couleur = Color3.fromRGB(196, 118, 58),
		construire = construire,
		ouvrir = function(args)
			if not construit then return end
			rafraichir()
			U.onglets.choisir(ongletDepart(args))
			animer()
		end,
		fermer = function() jeton += 1 end,
	})
	Et.surChange(function()
		local n = aReclamer("j") + aReclamer("s") + aReclamer("a")
		local Hud = ctx.modules.Hud
		if Hud and Hud.pastille then Hud.pastille("quetes", n > 0 and n or nil) end
		if construit and P.ouvert() == "quetes" then rafraichir() end
	end)
	Et.surEvt("palier", function() pasAvant = os.clock() + 2 end)
	Et.surEvt("quete", function(t)
		if t.g == "a" then
			local o = C.OBJET[t.id or ""]
			annoncer("NEW REVOLVER READY!", o and string.upper(o.nom) or "")
		elseif t.g == "jb" or t.g == "sb" then
			annoncer("ALL 3 QUESTS DONE!", C.texteRecompense(t.g == "jb" and Q.JOUR_BONUS or Q.SEMAINE_BONUS))
		elseif Q.PAR_ID[t.id or ""] then
			annoncer("QUEST COMPLETE!", Q.texte(Q.PAR_ID[t.id]))
		end
	end)
	-- le jour (ou la semaine) a changé : les quêtes finies et oubliées ont été payées
	Et.surEvt("quetesPayees", function(t)
		local texte, caisse = resume(t.lignes)
		if texte then annoncer("YOUR FINISHED QUESTS WERE PAID!", texte) end
		if caisse then annoncer("YOUR FINISHED QUESTS WERE PAID!", C.texteRecompense(caisse)) end
	end)
end

return M
