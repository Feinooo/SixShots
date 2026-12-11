--[[
	SIX SHOTS — LOBBY : CLASSEMENTS (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	Contrat : docs/lobby/CONTRAT_UI.md (agent E2) + ajout du pilote (stats du classé SÉPARÉES). Notes : docs/lobby/UI_E2.md.

	Panneau LEADERBOARDS (« classements », args { onglet = "RANKED" | "KILLS" | "SERIE" | "VICTOIRES" | "SUITE",
	mode = "NORMAL" | "RANKED" }) :
	  - onglets RANKED (RP, avec le rang en image), KILLS, BEST STREAK, WINS, WIN STREAK ;
	  - pour les 4 derniers, un gros sélecteur NORMAL | RANKED (les stats du classé sont à part) ;
	  - le top 100 du serveur (ArenaRemotes.Classements:InvokeServer(type) -> { dispo, liste = { { r, n, v, u } } }) :
	    place (1-2-3 or / argent / bronze), tête de l'avatar, nom, valeur ; ma ligne en évidence ;
	  - en bas, toujours visible, MA ligne : « #57 » si je suis dans la liste, sinon « 100+ » avec ma valeur.
	Types du serveur : classe (RP) ; kills / classeKills ; serie / classeSerie ; victoiresTotal / classeVictoires ;
	victoires / classeSuite (meilleure suite de victoires : « victoires » est le nom historique).
	Mes valeurs : etat.cl.rp / k / sm / v / sum (classé) ; attributs KillsTotal / MeilleureSerie / Victoires /
	MeilleureSuite (normal).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et, P, T

local NOIR = Color3.new(0, 0, 0)
local PODIUM = { Color3.fromRGB(255, 210, 40), Color3.fromRGB(210, 218, 232), Color3.fromRGB(220, 140, 74) }
local FOND_MOI = Color3.fromRGB(68, 54, 24)
local DUREE_CACHE = 45 -- (s) un classement plus vieux est redemandé

local ONGLETS = {
	{ id = "RANKED", nom = "RANKED", normal = "classe", classe = "classe" },
	{ id = "KILLS", nom = "KILLS", normal = "kills", classe = "classeKills" },
	{ id = "SERIE", nom = "BEST STREAK", normal = "serie", classe = "classeSerie" },
	{ id = "VICTOIRES", nom = "WINS", normal = "victoiresTotal", classe = "classeVictoires" },
	{ id = "SUITE", nom = "WIN STREAK", normal = "victoires", classe = "classeSuite" },
}
local INFOS = {
	classe = "Ranked Points (RP) from 1 vs 1 duels.",
	kills = "Total kills in normal matches.",
	classeKills = "Total kills in ranked duels.",
	serie = "Most kills in a row without dying.",
	classeSerie = "Most kills in a row in ranked duels.",
	victoiresTotal = "Normal matches won.",
	classeVictoires = "Ranked duels won.",
	victoires = "Most normal matches won in a row.",
	classeSuite = "Most ranked duels won in a row.",
}

local U = {}
local construit = false
local estOuvert = false
local onglet = "RANKED"
local mode = "NORMAL"       -- "NORMAL" ou "RANKED" (onglets autres que RANKED)
local cache = {}            -- [type] = { t, dispo, liste, erreur, encours }
local demandes = {}         -- [type] = numéro de la dernière demande
local lignes = {}           -- lignes affichées
local boutonsOnglets = {}   -- [id] = bouton

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function ongletDef(id)
	for _, o in ipairs(ONGLETS) do
		if o.id == id then return o end
	end
	return ONGLETS[1]
end

local function typeActuel()
	local o = ongletDef(onglet)
	if o.id == "RANKED" then return o.classe end
	return mode == "RANKED" and o.classe or o.normal
end

local function maValeur(typ)
	local cl = type(Et.etat.cl) == "table" and Et.etat.cl or {}
	local v
	if typ == "classe" then
		v = cl.rp
	elseif typ == "classeKills" then
		v = cl.k
	elseif typ == "classeSerie" then
		v = cl.sm
	elseif typ == "classeVictoires" then
		v = cl.v
	elseif typ == "classeSuite" then
		v = cl.sum
	elseif typ == "kills" then
		v = joueur:GetAttribute("KillsTotal")
	elseif typ == "serie" then
		v = joueur:GetAttribute("MeilleureSerie")
	elseif typ == "victoiresTotal" then
		v = joueur:GetAttribute("Victoires")
	elseif typ == "victoires" then
		v = joueur:GetAttribute("MeilleureSuite")
	end
	return tonumber(v)
end

local function texteValeur(typ, v)
	if v == nil then return "-" end
	if typ == "classe" then return C.formater(v) .. " RP" end
	return C.formater(v)
end

---------------------------------------------------------------------------
-- LIGNES
---------------------------------------------------------------------------
-- d = { r, place (texte), nom, u, v, moi, ordre }
local function construireLigne(parent, d, typ, h)
	local f = S.cadre(parent, { Size = UDim2.new(1, d.epingle and 0 or -8, 0, h), BackgroundColor3 = d.moi and FOND_MOI or T.carte, LayoutOrder = d.ordre or 0 })
	S.arrondi(f, 8)
	if d.moi then S.contour(f, 2, T.accent, 0) end
	-- place (1-2-3 : pastille or / argent / bronze)
	local podium = d.r and PODIUM[d.r]
	local cellule = S.cadre(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 8, 0.5, 0), Size = UDim2.fromOffset(64, h - 12),
		BackgroundColor3 = podium or T.carte2, BackgroundTransparency = podium and 0 or 1 })
	S.arrondi(cellule, 6)
	if podium then S.contour(cellule, 1.5, NOIR, 0) end
	S.texte(cellule, { Size = UDim2.fromScale(1, 1), Text = d.place, Font = S.F.titre, TextSize = 18,
		TextColor3 = podium and T.noir or (d.moi and T.accent or T.gris) })
	-- tête de l'avatar (rbxthumb : pas d'attente, pas de limite d'appels)
	local tailleTete = h - 10
	local tete = S.image(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 80, 0.5, 0), Size = UDim2.fromOffset(tailleTete, tailleTete),
		BackgroundTransparency = 0, BackgroundColor3 = T.carte2, ScaleType = Enum.ScaleType.Crop })
	S.arrondi(tete, tailleTete)
	local uid = tonumber(d.u)
	if uid and uid > 0 then
		tete.Image = "rbxthumb://type=AvatarHeadShot&id=" .. tostring(math.floor(uid)) .. "&w=60&h=60"
	end
	-- nom
	local xNom = 80 + tailleTete + 10
	S.texte(f, { Position = UDim2.fromOffset(xNom, 0), Size = UDim2.new(1, -(xNom + (typ == "classe" and 292 or 136)), 1, 0), Text = d.nom, Font = d.moi and S.F.titre or S.F.gras,
		TextSize = 17, TextColor3 = d.moi and T.accent or T.texte, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	-- à droite : (rang du classé) + valeur
	local droite = S.cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.new(0, 0, 1, 0),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local l = S.liste(droite, 8, true, Enum.HorizontalAlignment.Right)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	if typ == "classe" and d.v ~= nil then
		local rg = C.rangDe(d.v)
		local img = S.img("rang_" .. rg.id)
		if img then
			S.image(droite, { Image = img, Size = UDim2.fromOffset(h - 10, h - 10), LayoutOrder = 1 })
		else
			local los = S.cadre(droite, { Size = UDim2.fromOffset(16, 16), Rotation = 45, BackgroundColor3 = rg.couleur, LayoutOrder = 1 })
			S.contour(los, 1.5, NOIR, 0)
		end
		local tr = S.texte(droite, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = rg.texte, Font = S.F.titre, TextSize = 14,
			TextColor3 = rg.couleur, LayoutOrder = 2 })
		S.contourTexte(tr, 1.5, NOIR, 0.2)
	end
	local val = S.texte(droite, { Size = UDim2.new(0, 104, 1, 0), Text = texteValeur(typ, d.v), Font = S.F.titre, TextSize = 19,
		TextColor3 = podium or T.texte, TextXAlignment = Enum.TextXAlignment.Right, LayoutOrder = 3 })
	S.contourTexte(val, 1.5, NOIR, 0.2)
	return f
end

local function vider()
	for _, f in ipairs(lignes) do f:Destroy() end
	lignes = {}
end

local function hauteurLigne()
	return S.tactile() and 46 or 42
end

-- ma ligne, toujours visible en bas
local function majMoi()
	if not construit then return end
	for _, ch in ipairs(U.moi:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	local typ = typeActuel()
	local e = cache[typ]
	local place, r, v = nil, nil, maValeur(typ)
	if e and type(e.liste) == "table" then
		for _, x in ipairs(e.liste) do
			if type(x) == "table" and tonumber(x.u) == joueur.UserId then
				r = tonumber(x.r)
				if tonumber(x.v) then v = tonumber(x.v) end
				break
			end
		end
	end
	if r then
		place = "#" .. r
	elseif e and e.liste then
		-- pas dans le top 100 (ou pas encore classé : rien à classer)
		place = (v and v > 0) and "100+" or "-"
	else
		place = "..."
	end
	construireLigne(U.moi, { r = nil, place = place, nom = "YOU  -  " .. joueur.DisplayName, u = joueur.UserId, v = v, moi = true, epingle = true },
		typ, hauteurLigne() + 4)
end

local function afficher()
	if not construit then return end
	vider()
	U.liste.CanvasPosition = Vector2.zero
	local typ = typeActuel()
	local e = cache[typ]
	U.etat.Visible = false
	U.reessayer.Visible = false
	if not e or (e.encours and not e.liste) then
		U.etat.Text = "Loading..."
		U.etat.Visible = true
	elseif e.dispo == false then
		U.etat.Text = "Leaderboards are taking a break. Try again later!"
		U.etat.Visible = true
	elseif not e.liste then
		U.etat.Text = "Couldn't load the leaderboard."
		U.etat.Visible = true
		U.reessayer.Visible = true
	elseif #e.liste == 0 then
		U.etat.Text = "No one yet. Be the first!"
		U.etat.Visible = true
	else
		local h = hauteurLigne()
		for i, x in ipairs(e.liste) do
			if type(x) == "table" then
				local r = tonumber(x.r) or i
				local f = construireLigne(U.liste, {
					r = r, place = "#" .. r, nom = tostring(x.n or "?"), u = x.u, v = tonumber(x.v),
					moi = tonumber(x.u) == joueur.UserId, ordre = i,
				}, typ, h)
				table.insert(lignes, f)
			end
		end
	end
	majMoi()
end

---------------------------------------------------------------------------
-- CHARGEMENT
---------------------------------------------------------------------------
local function charger(typ, force)
	local e = cache[typ]
	if e and e.encours then return end
	if e and e.liste and not force and os.clock() - (e.t or 0) < DUREE_CACHE then return end
	demandes[typ] = (demandes[typ] or 0) + 1
	local numero = demandes[typ]
	cache[typ] = { encours = true, liste = e and e.liste, dispo = e and e.dispo, t = e and e.t or 0 }
	task.spawn(function()
		local dossier = ReplicatedStorage:FindFirstChild("ArenaRemotes")
		local rf = dossier and dossier:FindFirstChild("Classements")
		local ok, res = false, nil
		if rf and rf:IsA("RemoteFunction") then
			ok, res = pcall(function() return rf:InvokeServer(typ) end)
		end
		if numero ~= demandes[typ] then return end
		if ok and type(res) == "table" then
			cache[typ] = { t = os.clock(), dispo = res.dispo ~= false, liste = type(res.liste) == "table" and res.liste or {} }
		else
			local ancien = cache[typ]
			-- échec : on garde l'ancienne liste s'il y en a une ; nouvel essai possible tout de suite
			cache[typ] = { t = 0, liste = ancien and ancien.liste, dispo = ancien and ancien.dispo }
		end
		if estOuvert and typeActuel() == typ then afficher() end
	end)
end

---------------------------------------------------------------------------
-- ONGLETS ET SÉLECTEUR
---------------------------------------------------------------------------
local function majOnglets()
	for id, b in pairs(boutonsOnglets) do
		local actif = id == onglet
		b.BackgroundColor3 = actif and T.accent or T.carte2
		b.TextColor3 = actif and T.noir or T.texte
	end
	local surRanked = onglet == "RANKED"
	U.selecteur.Visible = not surRanked
	for m, e in pairs(U.modes) do
		local actif = m == mode
		e.bouton.BackgroundColor3 = actif and (m == "RANKED" and T.rouge or T.cyan) or T.carte2
		e.bouton.TextColor3 = actif and (m == "RANKED" and T.texte or T.noir) or T.gris
		e.trait.Transparency = actif and 0 or 0.3
	end
	local typ = typeActuel()
	U.info.Text = INFOS[typ] or ""
	U.info.Position = surRanked and UDim2.fromOffset(4, U.ySelecteur) or UDim2.new(0, U.largeurSelecteur + 16, 0, U.ySelecteur)
	U.info.Size = surRanked and UDim2.new(1, -8, 0, U.hSelecteur) or UDim2.new(1, -(U.largeurSelecteur + 20), 0, U.hSelecteur)
end

local function choisir(nouvelOnglet, nouveauMode)
	if nouvelOnglet then onglet = ongletDef(nouvelOnglet).id end
	if nouveauMode == "NORMAL" or nouveauMode == "RANKED" then mode = nouveauMode end
	majOnglets()
	charger(typeActuel(), false)
	afficher()
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
local function construire(contenu)
	local tactile = S.tactile()
	-- onglets
	local hO = tactile and 48 or 42
	local barre = S.cadre(contenu, { Size = UDim2.new(1, 0, 0, hO), BackgroundTransparency = 1 })
	S.liste(barre, 8, true)
	for i, o in ipairs(ONGLETS) do
		local b = S.bouton(barre, { Size = UDim2.new(0.2, -7, 1, 0), Text = o.nom, TextSize = 15, AutoButtonColor = false, LayoutOrder = i })
		S.arrondi(b, 8)
		S.contour(b, 2, NOIR, 0.1)
		S.survol(b)
		b.Activated:Connect(function()
			pcall(S.son, "clic")
			choisir(o.id, nil)
		end)
		boutonsOnglets[o.id] = b
	end
	-- sélecteur NORMAL | RANKED (gros boutons)
	local hS = tactile and 52 or 46
	U.hSelecteur, U.ySelecteur, U.largeurSelecteur = hS, hO + 10, 2 * 150 + 8
	U.selecteur = S.cadre(contenu, { Position = UDim2.fromOffset(0, U.ySelecteur), Size = UDim2.fromOffset(U.largeurSelecteur, hS), BackgroundTransparency = 1 })
	S.liste(U.selecteur, 8, true)
	U.modes = {}
	for i, m in ipairs({ "NORMAL", "RANKED" }) do
		local b = S.bouton(U.selecteur, { Size = UDim2.fromOffset(150, hS), Text = m, TextSize = 19, AutoButtonColor = false, LayoutOrder = i })
		S.arrondi(b, 10)
		local trait = S.contour(b, 2.5, NOIR, 0)
		S.survol(b)
		b.Activated:Connect(function()
			pcall(S.son, "clic")
			choisir(nil, m)
		end)
		U.modes[m] = { bouton = b, trait = trait }
	end
	-- texte d'explication (à côté du sélecteur, ou à sa place sur l'onglet RANKED)
	U.info = S.texte(contenu, { Position = UDim2.fromOffset(U.largeurSelecteur + 16, U.ySelecteur), Size = UDim2.new(1, -(U.largeurSelecteur + 20), 0, hS),
		Text = "", Font = S.F.gras, TextSize = 15, TextColor3 = T.gris, TextXAlignment = Enum.TextXAlignment.Left, TextWrapped = true })
	-- note
	local yNote = U.ySelecteur + hS + 6
	S.texte(contenu, { Position = UDim2.fromOffset(4, yNote), Size = UDim2.new(1, -8, 0, 18), Text = "Ranked and normal stats are separate.  Top 100 players.",
		Font = S.F.gras, TextSize = 13, TextColor3 = T.gris, TextTransparency = 0.25, TextXAlignment = Enum.TextXAlignment.Left })
	-- liste
	local hMoi = hauteurLigne() + 4
	local yListe = yNote + 24
	local fond = S.cadre(contenu, { Position = UDim2.fromOffset(0, yListe), Size = UDim2.new(1, 0, 1, -(yListe + hMoi + 10)), BackgroundColor3 = T.fond })
	S.arrondi(fond, 10)
	S.contour(fond, 2, NOIR, 0.3)
	U.liste = S.defilante(fond, { Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -12) })
	S.liste(U.liste, 5)
	S.marge(U.liste, 2, 4, 2, 2)
	U.etat = S.texte(fond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 30), Size = UDim2.new(1, -40, 0, 50), Text = "", Font = S.F.titre,
		TextSize = 20, TextColor3 = T.gris, TextWrapped = true, Visible = false })
	U.reessayer = S.boutonAction(fond, "TRY AGAIN", T.carte2, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 90),
		Size = UDim2.fromOffset(180, tactile and 50 or 44), TextColor3 = T.texte, TextSize = 16, Visible = false })
	U.reessayer.Activated:Connect(function()
		charger(typeActuel(), true)
		afficher()
	end)
	-- ma ligne (épinglée en bas)
	U.moi = S.cadre(contenu, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, hMoi), BackgroundTransparency = 1 })
	construit = true
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	T = S.THEME
	P.enregistrer("classements", {
		titre = "LEADERBOARDS", largeur = 960, hauteur = 740, couleur = T.accent,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function(args)
			estOuvert = true
			args = type(args) == "table" and args or {}
			local o = args.onglet
			if type(o) == "string" then
				-- accepte l'id ("SERIE") ou le nom affiché ("BEST STREAK")
				for _, def in ipairs(ONGLETS) do
					if def.id == string.upper(o) or def.nom == string.upper(o) then o = def.id end
				end
			end
			local m = type(args.mode) == "string" and string.upper(args.mode) or nil
			-- à chaque ouverture : le classement affiché est redemandé s'il date un peu
			choisir(o or onglet, m)
		end,
		fermer = function() estOuvert = false end,
	})
	-- mes valeurs changent (fin de duel, nouveau kill...) : ma ligne suit
	Et.surChange(function()
		if construit and estOuvert then majMoi() end
	end)
end

return M
