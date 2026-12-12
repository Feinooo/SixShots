--[[
	SIX SHOTS — LOBBY : CLASSEMENTS (ModuleScript, enfant du LocalScript ClientLobby)
	v1 2026-12-11 (mission LOBBY) ; v2 2026-12-12 (mission LOBBY v2 « façon Arène », lot UI-C).
	Contrats : docs/lobby_v2/CONTRAT_UI_V2.md (§4 UI-C) + docs/lobby/CONTRAT_UI.md. Notes : docs/lobby_v2/UI_C.md.

	Panneau LEADERBOARDS (« classements », args { onglet = "KILLS" | "SERIE" | "VICTOIRES" | "SUITE" | "RANKED" (ou le
	nom affiché), mode = "NORMAL" | "RANKED" }), « juste milieu » :
	  - 5 onglets en pilules : KILLS, BEST STREAK, WINS, WIN STREAK, RANKED ;
	  - le HÉROS à gauche : le podium 1-2-3 (grosses têtes, or / argent / bronze) ;
	  - à droite, le TOP 100 qui défile (déjà chargé par le serveur : ArenaRemotes.Classements:InvokeServer(type) ->
	    { dispo, liste = { { r, n, v, u } } }), 1-2-3 en or / argent / bronze, MA ligne surlignée si j'y suis ;
	  - en bas, toujours visible, MA ligne (« #57 », ou « 100+ » avec ma valeur).
	  Le classé a ses propres stats (kills / série / victoires / suite) : un petit sélecteur NORMAL | RANKED apparaît
	  seulement quand le classé est ouvert. Onglet RANKED pendant que le classé est fermé : « RANKED », « OPENS IN » +
	  le compte à rebours, à la place d'une liste vide.
	Types du serveur : classe (RP) ; kills / classeKills ; serie / classeSerie ; victoiresTotal / classeVictoires ;
	victoires / classeSuite. Mes valeurs : etat.cl.rp / k / sm / v / sum (classé) ; attributs KillsTotal /
	MeilleureSerie / Victoires / MeilleureSuite (normal).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local joueur = Players.LocalPlayer

local M = {}

local ctx, C, S, Et, P

---------------------------------------------------------------------------
-- DA « Arène » : outils de Style v2 (UI-A) avec un secours propre si l'un manque encore
---------------------------------------------------------------------------
local POLICE = Enum.Font.FredokaOne
local ENCRE = Color3.fromRGB(22, 24, 38)
local FOND = Color3.fromRGB(26, 30, 44)
local CARTE = Color3.fromRGB(40, 46, 66)
local OR = Color3.fromRGB(255, 196, 40)
local GRIS = Color3.fromRGB(176, 184, 206)
local BLANC = Color3.new(1, 1, 1)
local COULEURS_BOUTON = { Vert = Color3.fromRGB(110, 210, 40), Bleu = Color3.fromRGB(60, 140, 255), Or = OR, Gris = Color3.fromRGB(74, 82, 108) }

local function appliquer(o, props)
	for k, v in pairs(props or {}) do o[k] = v end
	return o
end

local function essayer(f, ...)
	if type(f) ~= "function" then return nil end
	local ok, r = pcall(f, ...)
	if ok then return r end
	warn("[LOBBY] Style : " .. tostring(r))
	return nil
end

local function trait(t, ep, couleur)
	local s = t:FindFirstChildOfClass("UIStroke")
	if not s then s = S.contourTexte(t, ep or 1.5, couleur or ENCRE, 0) end
	s.Thickness = ep or 1.5
	s.Color = couleur or ENCRE
	s.Transparency = 0
	return s
end

local function txt(parent, props, ep)
	local t = S.texte(parent, props)
	t.Font = POLICE
	trait(t, ep or 1.5)
	return t
end

local function titre(parent, texte, props)
	local t = essayer(S.titre, parent, texte, props)
	if not t then
		t = S.texte(parent, { Text = texte, TextSize = 30 })
		trait(t, 2)
	end
	appliquer(t, props)
	t.Font = POLICE
	return t
end

local function panneau(parent, props)
	local f = essayer(S.panneauSombre, parent, props)
	if not f then
		f = S.cadre(parent, { BackgroundColor3 = FOND, BackgroundTransparency = 0.1 })
		S.arrondi(f, 16)
	end
	return appliquer(f, props)
end

local function bouton(genre, parent, texte, props)
	local b = essayer(S["bouton" .. genre], parent, texte, props)
	if not b then
		b = S.boutonAction(parent, texte, COULEURS_BOUTON[genre], props)
		b.Font = POLICE
		b.TextColor3 = genre == "Or" and ENCRE or BLANC
	end
	return b
end

-- barre d'onglets en pilules ; renvoie { cadre, choisir(i), badge(i, texte) }
local function onglets(parent, liste, surChoix, props)
	local o = essayer(S.onglets, parent, liste, surChoix, props)
	if type(o) == "table" and o.cadre then
		appliquer(o.cadre, props)
		return o
	end
	local f = S.cadre(parent, { BackgroundTransparency = 1 })
	appliquer(f, props)
	S.liste(f, 8, true)
	local boutons = {}
	local function choisir(i)
		for k, b in ipairs(boutons) do
			b.BackgroundColor3 = k == i and OR or CARTE
			b.TextColor3 = k == i and ENCRE or BLANC
		end
	end
	for i, nom in ipairs(liste) do
		local b = S.bouton(f, { Size = UDim2.new(1 / #liste, -8, 1, 0), Text = nom, TextSize = 15, AutoButtonColor = false, LayoutOrder = i })
		b.Font = POLICE
		S.arrondi(b, 999)
		b.Activated:Connect(function()
			choisir(i)
			surChoix(i, nom)
		end)
		boutons[i] = b
	end
	return { cadre = f, choisir = choisir, badge = function() end }
end

local function compte(s)
	local r = essayer(S.compteARebours, s)
	if type(r) == "string" then return r end
	s = math.max(0, math.floor(s))
	local j, h, m = math.floor(s / 86400), math.floor((s % 86400) / 3600), math.floor((s % 3600) / 60)
	if j >= 1 then return string.format("%dD %dH", j, h) end
	if h >= 1 then return string.format("%dH %02dM", h, m) end
	if s > 0 then return string.format("%02d:%02d", m, s % 60) end
	return "0:00"
end

-- heure unix d'ouverture du classé (Style, sinon l'état commun, sinon le catalogue)
local function heureOuvertureClasse()
	local v = tonumber(essayer(S.dateOuvertureClasse))
	if v then return v end
	v = tonumber(Et.global.classeOuverture)
	if v then return v end
	local ok, r = pcall(C.classeOuverture)
	return (ok and tonumber(r)) or 0
end

local function classeOuvert()
	return workspace:GetServerTimeNow() >= heureOuvertureClasse()
end

---------------------------------------------------------------------------
-- DONNÉES
---------------------------------------------------------------------------
local PODIUM = { Color3.fromRGB(255, 206, 40), Color3.fromRGB(214, 222, 236), Color3.fromRGB(224, 142, 76) }
local FOND_MOI = Color3.fromRGB(78, 62, 26)
local DUREE_CACHE = 45 -- (s) un classement plus vieux est redemandé

local ONGLETS = {
	{ id = "KILLS", nom = "KILLS", normal = "kills", classe = "classeKills" },
	{ id = "SERIE", nom = "BEST STREAK", normal = "serie", classe = "classeSerie" },
	{ id = "VICTOIRES", nom = "WINS", normal = "victoiresTotal", classe = "classeVictoires" },
	{ id = "SUITE", nom = "WIN STREAK", normal = "victoires", classe = "classeSuite" },
	{ id = "RANKED", nom = "RANKED", normal = "classe", classe = "classe" },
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
local onglet = "KILLS"
local mode = "NORMAL"       -- "NORMAL" ou "RANKED" (stats du classé, seulement s'il est ouvert)
local cache = {}            -- [type] = { t, dispo, liste, encours }
local demandes = {}         -- [type] = numéro de la dernière demande
local lignes = {}           -- lignes affichées
local jeton = 0             -- boucle du compte à rebours (une seule à la fois)
local etaitOuvert = nil     -- le classé était-il ouvert au dernier tour ?

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function son(nom)
	pcall(S.son, nom)
end

local function ongletDef(id)
	for i, o in ipairs(ONGLETS) do
		if o.id == id then return o, i end
	end
	return ONGLETS[1], 1
end

local function typeActuel()
	local o = ongletDef(onglet)
	if o.id == "RANKED" then return "classe" end
	return (mode == "RANKED" and classeOuvert()) and o.classe or o.normal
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

local function tete(uid, taille)
	uid = tonumber(uid)
	if uid and uid > 0 then
		return "rbxthumb://type=AvatarHeadShot&id=" .. tostring(math.floor(uid)) .. "&w=" .. taille .. "&h=" .. taille
	end
	return ""
end

-- emblème d'un rang : l'image, sinon un losange de sa couleur
local function embleme(parent, rg, taille, props)
	local id = S.img("rang_" .. tostring(rg.id))
	local o
	if id then
		o = S.image(parent, { Image = id, Size = UDim2.fromOffset(taille, taille) })
	else
		o = S.cadre(parent, { Size = UDim2.fromOffset(taille, taille), BackgroundTransparency = 1 })
		local l = S.cadre(o, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.62),
			Rotation = 45, BackgroundColor3 = rg.couleur })
		S.arrondi(l, math.max(3, math.floor(taille * 0.1)))
		S.contour(l, math.max(1.5, taille / 28), ENCRE, 0)
	end
	return appliquer(o, props)
end

---------------------------------------------------------------------------
-- LIGNES DU TOP 100
---------------------------------------------------------------------------
local function hauteurLigne()
	return S.tactile() and 48 or 44
end

-- d = { r, place (texte), nom, u, v, moi, ordre, epingle }
local function construireLigne(parent, d, typ, h)
	local f = S.cadre(parent, { Size = UDim2.new(1, d.epingle and 0 or -6, 0, h), BackgroundColor3 = d.moi and FOND_MOI or CARTE, LayoutOrder = d.ordre or 0 })
	S.arrondi(f, 12)
	if d.moi then
		local s = Instance.new("UIStroke")
		s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Thickness = 2
		s.Color = OR
		s.Parent = f
	end
	-- place : 1-2-3 en pastille or / argent / bronze
	local podium = d.r and PODIUM[d.r]
	local cellule = S.cadre(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 8, 0.5, 0), Size = UDim2.fromOffset(62, h - 12),
		BackgroundColor3 = podium or CARTE, BackgroundTransparency = podium and 0 or 1 })
	S.arrondi(cellule, 999)
	txt(cellule, { Size = UDim2.fromScale(1, 1), Text = d.place, TextSize = 19, TextColor3 = podium and BLANC or (d.moi and OR or GRIS) }, podium and 2 or 1.5)
	-- tête de l'avatar
	local tailleTete = h - 10
	local img = S.image(f, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 78, 0.5, 0), Size = UDim2.fromOffset(tailleTete, tailleTete),
		BackgroundTransparency = 0, BackgroundColor3 = FOND, ScaleType = Enum.ScaleType.Crop, Image = tete(d.u, 60) })
	S.arrondi(img, 999)
	-- nom
	local xNom = 78 + tailleTete + 10
	txt(f, { Position = UDim2.fromOffset(xNom, 0), Size = UDim2.new(1, -(xNom + (typ == "classe" and 270 or 130)), 1, 0), Text = d.nom,
		TextSize = 17, TextColor3 = d.moi and OR or BLANC, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	-- à droite : (rang du classé) + valeur
	local droite = S.cadre(f, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.new(0, 0, 1, 0),
		AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1 })
	local l = S.liste(droite, 8, true, Enum.HorizontalAlignment.Right)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	if typ == "classe" and d.v ~= nil then
		local rg = C.rangDe(d.v)
		embleme(droite, rg, h - 12, { LayoutOrder = 1 })
		txt(droite, { Size = UDim2.new(0, 0, 1, 0), AutomaticSize = Enum.AutomaticSize.X, Text = rg.texte, TextSize = 15, TextColor3 = rg.couleur, LayoutOrder = 2 })
	end
	txt(droite, { Size = UDim2.new(0, 108, 1, 0), Text = texteValeur(typ, d.v), TextSize = 20, TextColor3 = podium or BLANC,
		TextXAlignment = Enum.TextXAlignment.Right, LayoutOrder = 3 })
	return f
end

local function vider()
	for _, f in ipairs(lignes) do f:Destroy() end
	lignes = {}
end

-- ma ligne, toujours visible en bas
local function majMoi()
	if not construit then return end
	for _, ch in ipairs(U.moi:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	local typ = typeActuel()
	local e = cache[typ]
	local r, v = nil, maValeur(typ)
	if e and type(e.liste) == "table" then
		for _, x in ipairs(e.liste) do
			if type(x) == "table" and tonumber(x.u) == joueur.UserId then
				r = tonumber(x.r)
				if tonumber(x.v) then v = tonumber(x.v) end
				break
			end
		end
	end
	local place
	if r then
		place = "#" .. r
	elseif e and e.liste then
		place = (v and v > 0) and "100+" or "-"
	else
		place = "..."
	end
	construireLigne(U.moi, { r = nil, place = place, nom = "YOU  -  " .. joueur.DisplayName, u = joueur.UserId, v = v, moi = true, epingle = true },
		typ, hauteurLigne() + 4)
end

---------------------------------------------------------------------------
-- PODIUM (le héros)
---------------------------------------------------------------------------
local function majPodium(typ, liste)
	for i = 1, 3 do
		local p = U.podium[i]
		local x = liste and liste[i]
		if type(x) == "table" then
			p.tete.Image = tete(x.u, 150)
			p.nom.Text = tostring(x.n or "?")
			p.valeur.Text = texteValeur(typ, tonumber(x.v))
			p.trait.Transparency = (tonumber(x.u) == joueur.UserId) and 0 or 1
		else
			p.tete.Image = ""
			p.nom.Text = "-"
			p.valeur.Text = ""
			p.trait.Transparency = 1
		end
	end
end

local function construirePodium(parent)
	local pod = panneau(parent, { Name = "Podium", Size = UDim2.new(0.36, -8, 1, 0) })
	U.podiumCadre = pod
	U.podium = {}
	-- ordre à l'écran : 2e, 1er, 3e ; hauteurs des marches
	local places = { { rang = 2, x = 0, h = 0.24 }, { rang = 1, x = 1, h = 0.34 }, { rang = 3, x = 2, h = 0.17 } }
	for _, def in ipairs(places) do
		local col = S.cadre(pod, { Position = UDim2.new(def.x / 3, 4, 0, 10), Size = UDim2.new(1 / 3, -8, 1, -14), BackgroundTransparency = 1 })
		local l = S.liste(col, 4, false, Enum.HorizontalAlignment.Center)
		l.VerticalAlignment = Enum.VerticalAlignment.Bottom
		local coul = PODIUM[def.rang]
		-- tête (ronde, liseré de la couleur de la place)
		local cadreTete = S.cadre(col, { Size = UDim2.fromScale(def.rang == 1 and 0.86 or 0.74, 0.3), BackgroundColor3 = FOND, LayoutOrder = 1 })
		local ar = Instance.new("UIAspectRatioConstraint")
		ar.DominantAxis = Enum.DominantAxis.Width
		ar.Parent = cadreTete
		S.arrondi(cadreTete, 999)
		local st = Instance.new("UIStroke")
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Thickness = 3
		st.Color = coul
		st.Parent = cadreTete
		local img = S.image(cadreTete, { Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Crop })
		S.arrondi(img, 999)
		-- c'est moi : un anneau blanc en plus
		local moi = S.cadre(cadreTete, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 10, 1, 10),
			BackgroundTransparency = 1 })
		S.arrondi(moi, 999)
		local stMoi = Instance.new("UIStroke")
		stMoi.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stMoi.Thickness = 3
		stMoi.Color = BLANC
		stMoi.Transparency = 1
		stMoi.Parent = moi
		local nom = txt(col, { Size = UDim2.new(1, 0, 0, 22), Text = "-", TextScaled = true, LayoutOrder = 2 })
		local lt = Instance.new("UITextSizeConstraint")
		lt.MaxTextSize = 17
		lt.Parent = nom
		local valeur = txt(col, { Size = UDim2.new(1, 0, 0, 22), Text = "", TextSize = 19, TextColor3 = coul, LayoutOrder = 3 })
		-- la marche
		local marche = S.cadre(col, { Size = UDim2.new(1, 0, def.h, 0), BackgroundColor3 = coul, LayoutOrder = 4 })
		S.arrondi(marche, 12)
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Color = ColorSequence.new(BLANC, Color3.fromRGB(170, 170, 170))
		g.Parent = marche
		titre(marche, tostring(def.rang), { Size = UDim2.fromScale(1, 1), TextScaled = true })
		U.podium[def.rang] = { tete = img, nom = nom, valeur = valeur, trait = stMoi }
	end
end

---------------------------------------------------------------------------
-- AFFICHAGE
---------------------------------------------------------------------------
local function majFerme()
	if not construit then return end
	local reste = heureOuvertureClasse() - workspace:GetServerTimeNow()
	U.fermeCompte.Text = compte(reste)
end

local function afficher()
	if not construit then return end
	vider()
	U.liste.CanvasPosition = Vector2.zero
	local typ = typeActuel()
	local ferme = onglet == "RANKED" and not classeOuvert()
	U.ferme.Visible = ferme
	U.corps.Visible = not ferme
	U.info.Text = ferme and "" or (INFOS[typ] or "")
	if ferme then
		majFerme()
		return
	end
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
				table.insert(lignes, construireLigne(U.liste, {
					r = r, place = "#" .. r, nom = tostring(x.n or "?"), u = x.u, v = tonumber(x.v),
					moi = tonumber(x.u) == joueur.UserId, ordre = i,
				}, typ, h))
			end
		end
	end
	majPodium(typ, e and e.liste)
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
local function majSelecteur()
	-- NORMAL | RANKED : seulement quand le classé est ouvert (sinon ses stats sont vides) et hors de l'onglet RANKED
	local montrer = classeOuvert() and onglet ~= "RANKED"
	U.selecteur.cadre.Visible = montrer
	if not montrer and mode ~= "NORMAL" then
		mode = "NORMAL"
		pcall(U.selecteur.choisir, 1)
	end
end

-- applique l'onglet / le mode (appelée par les onglets ou à l'ouverture)
local function appliquerChoix(nouvelOnglet, nouveauMode)
	-- (une barre d'onglets peut appeler son surChoix pendant sa propre construction : on attend la fin)
	if not construit then return end
	if nouvelOnglet then onglet = ongletDef(nouvelOnglet).id end
	if nouveauMode == "NORMAL" or nouveauMode == "RANKED" then mode = nouveauMode end
	majSelecteur()
	if not (onglet == "RANKED" and not classeOuvert()) then charger(typeActuel(), false) end
	afficher()
end

-- choix venu du code : met aussi les pilules à jour
local function choisir(nouvelOnglet, nouveauMode)
	if nouvelOnglet then
		local _, i = ongletDef(nouvelOnglet)
		pcall(U.onglets.choisir, i)
	end
	if nouveauMode == "NORMAL" or nouveauMode == "RANKED" then
		pcall(U.selecteur.choisir, nouveauMode == "RANKED" and 2 or 1)
	end
	appliquerChoix(nouvelOnglet, nouveauMode)
end

---------------------------------------------------------------------------
-- CONSTRUCTION
---------------------------------------------------------------------------
local function construireFerme(parent)
	-- le classé n'est pas encore ouvert : un gros compte à rebours (il donne envie, il ne frustre pas)
	local f = panneau(parent, { Name = "Ferme", Position = UDim2.fromOffset(0, U.yCorps), Size = UDim2.new(1, 0, 1, -U.yCorps), Visible = false })
	U.ferme = f
	local bloc = S.cadre(f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -40, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 1 })
	local l = S.liste(bloc, 6, false, Enum.HorizontalAlignment.Center)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	titre(bloc, "RANKED", { Size = UDim2.new(1, 0, 0, 50), TextSize = 46, LayoutOrder = 1 })
	txt(bloc, { Size = UDim2.new(1, 0, 0, 26), Text = "OPENS IN", TextSize = 22, TextColor3 = GRIS, LayoutOrder = 2 })
	U.fermeCompte = titre(bloc, "", { Size = UDim2.new(1, 0, 0, 64), TextSize = 58, TextColor3 = OR, LayoutOrder = 3 })
	txt(bloc, { Size = UDim2.new(1, 0, 0, 24), Text = "The leaderboard starts when Ranked opens.", TextSize = 17, TextColor3 = GRIS, LayoutOrder = 4 })
	local rangs = S.cadre(bloc, { Size = UDim2.new(1, 0, 0, 52), BackgroundTransparency = 1, LayoutOrder = 5 })
	local lr = S.liste(rangs, 10, true, Enum.HorizontalAlignment.Center)
	lr.VerticalAlignment = Enum.VerticalAlignment.Center
	for i, r in ipairs(C.RANGS) do
		embleme(rangs, r, 44, { LayoutOrder = i })
	end
end

local function construire(contenu)
	local tactile = S.tactile()
	local hO = tactile and 48 or 42
	-- onglets (gauche) + sélecteur NORMAL | RANKED (droite)
	local noms = {}
	for _, o in ipairs(ONGLETS) do table.insert(noms, o.nom) end
	U.onglets = onglets(contenu, noms, function(i)
		son("clic")
		appliquerChoix(ONGLETS[i] and ONGLETS[i].id or nil, nil)
	end, { Size = UDim2.new(1, -230, 0, hO), Position = UDim2.fromOffset(0, 0) })
	U.selecteur = onglets(contenu, { "NORMAL", "RANKED" }, function(i)
		son("clic")
		appliquerChoix(nil, i == 2 and "RANKED" or "NORMAL")
	end, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(220, hO) })
	-- une ligne d'explication
	U.info = txt(contenu, { Position = UDim2.fromOffset(6, hO + 6), Size = UDim2.new(1, -12, 0, 22), Text = "", TextSize = 15, TextColor3 = GRIS,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd }, 1)
	U.yCorps = hO + 34
	-- corps : podium + top 100 + ma ligne
	local corps = S.cadre(contenu, { Name = "Corps", Position = UDim2.fromOffset(0, U.yCorps), Size = UDim2.new(1, 0, 1, -U.yCorps), BackgroundTransparency = 1 })
	U.corps = corps
	construirePodium(corps)
	local droite = S.cadre(corps, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.64, -8, 1, 0), BackgroundTransparency = 1 })
	local hMoi = hauteurLigne() + 4
	local fond = panneau(droite, { Size = UDim2.new(1, 0, 1, -(hMoi + 8)) })
	U.liste = S.defilante(fond, { Position = UDim2.fromOffset(8, 8), Size = UDim2.new(1, -16, 1, -16) })
	S.liste(U.liste, 5)
	S.marge(U.liste, 2, 4, 2, 2)
	U.etat = txt(fond, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 34), Size = UDim2.new(1, -40, 0, 54), Text = "",
		TextSize = 20, TextColor3 = GRIS, TextWrapped = true, Visible = false })
	U.reessayer = bouton("Gris", fond, "TRY AGAIN", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 98),
		Size = UDim2.fromOffset(180, tactile and 52 or 46) })
	U.reessayer.Visible = false
	U.reessayer.Activated:Connect(function()
		charger(typeActuel(), true)
		afficher()
	end)
	U.moi = S.cadre(droite, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, hMoi), BackgroundTransparency = 1 })
	construireFerme(contenu)
	construit = true
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
local function surOuvrir(args)
	estOuvert = true
	args = type(args) == "table" and args or {}
	local o = args.onglet
	if type(o) == "string" then
		-- accepte l'id (« SERIE ») ou le nom affiché (« BEST STREAK »)
		local trouve = nil
		for _, def in ipairs(ONGLETS) do
			if def.id == string.upper(o) or def.nom == string.upper(o) then trouve = def.id end
		end
		o = trouve
	end
	local m = type(args.mode) == "string" and string.upper(args.mode) or nil
	etaitOuvert = classeOuvert()
	choisir(o or onglet, m)
	-- chaque seconde : le compte à rebours ; à l'heure d'ouverture, le classement apparaît sans recharger
	jeton += 1
	local monJeton = jeton
	task.spawn(function()
		while estOuvert and monJeton == jeton do
			local ouvert = classeOuvert()
			if ouvert ~= etaitOuvert then
				etaitOuvert = ouvert
				appliquerChoix(nil, nil)
			elseif U.ferme.Visible then
				majFerme()
			end
			task.wait(1)
		end
	end)
end

function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	POLICE = S.POLICE or POLICE
	ENCRE = S.ENCRE or ENCRE
	P.enregistrer("classements", {
		titre = "LEADERBOARDS", icone = "menu_classements", largeur = 1080, hauteur = 700, couleur = OR,
		construire = function(contenu) construire(contenu) end,
		ouvrir = function(args)
			if construit then surOuvrir(args) end
		end,
		fermer = function()
			estOuvert = false
			jeton += 1
		end,
	})
	-- mes valeurs changent (fin de duel, nouveau kill...) : ma ligne suit
	Et.surChange(function()
		if construit and estOuvert and U.corps.Visible then majMoi() end
	end)
end

return M
