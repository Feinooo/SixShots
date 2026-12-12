--[[
	SIX SHOTS — LOBBY : PANNEAU ADMIN (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-12, mission LOBBY v3
	Demande du user : « un panneau admin, genre give de gold, buy n'importe quelle boîte, donner n'importe quoi à
	n'importe qui, etc. ». Pour les ADMINS seulement (attribut « Admin » posé par le serveur : Studio, ou
	CONFIG.ADMIN.IDS ; le MODE_TESTEUR ne rend pas admin). Ce module n'est qu'un écran : le serveur
	(ServerScriptService.AdminLobby, RemoteFunction ArenaRemotes.AdminPanneau) vérifie et fait TOUT.

	  - CIBLE (colonne de gauche) : ME, EVERYONE, un joueur du serveur (avatar, nom, pièces, palier), ou un joueur HORS
	    LIGNE par son UserId (ses cadeaux attendent dans sa boîte aux lettres jusqu'à sa prochaine connexion).
	  - PLAYER : pièces (+ / -), XP, palier, passe premium, remise à zéro des récompenses du passe, récompense du jour
	    (jour suivant / jour choisi), RP du classé.
	  - CRATES : donner n'importe quelle caisse (1 ou 5) ; OPEN FREE = ouvrir soi-même n'importe quelle caisse gratuitement
	    (vrai tirage : l'ouverture complète se joue avec Ouverture.jouer).
	  - ITEMS : donner / retirer n'importe quel objet du catalogue (skins de Sheriff, couteaux, bundle). HOLLYQUILL = copie admin
	    HORS des 100 (pas de numéro, confirmation) ; WYRMFIRE = « Only from Battle Pass tier 50. Give anyway? ».
	  - MATCH : GOD MODE (invincible : toi seulement, RemoteEvent ArenaRemotes.Admin), lancer maintenant, finir, map
	    suivante, pause des bots (état PAUSED / ACTIVE, le match en cours seulement), message à tout le serveur,
	    TEST TOOLS (2026-12-12, LOBBY v4 : ce que faisaient les touches F3 à F8 de l'ancien texte jaune d'ArenaJeu,
	    supprimé) : mannequin là où tu vises, mannequin protégé, retirer les mannequins, debug des balles, balles au
	    ralenti (RemoteEvent ArenaRemotes.AdminTest, vérifié par le serveur).
	  - INFO : HOLLYQUILL restants, Noël, MODE_TESTEUR, ouverture du classé, historique des actions (tous les admins).
	Ouverture : touche F2 (2026-12-12, demande du user ; elle libère aussi la souris en match ; avant, F2 = invincible,
	devenu le bouton GOD MODE) ou le bouton rouge ADMIN en haut à gauche (à droite des boutons Roblox), au lobby et en
	match. Le panneau est dans son propre ScreenGui (au-dessus des menus et du vote).
	Pour TOUS les joueurs : le bandeau « ANNOUNCEMENT » quand un admin écrit à tout le serveur.
	Textes du panneau : anglais, réservés aux admins, pas traduits (sauf « ANNOUNCEMENT », vu de tous).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local joueur = Players.LocalPlayer

local M = {}
local ctx, C, S, Et, P
local rf             -- RemoteFunction ArenaRemotes.AdminPanneau
local guiPanneau     -- ScreenGui à l'échelle des menus : panneau, confirmations, bandeau d'annonce (pour tous)
local guiBouton      -- ScreenGui SANS échelle : le bouton ADMIN (taille réelle, assez gros au doigt)
local U = {}         -- objets de l'interface
local etat = {
	ouvert = false, construit = false, occupe = false, jeton = 0,
	cible = "moi",     -- "moi" | "tous" | UserId d'un joueur du serveur (nombre) | "hl" (hors ligne : etat.hl)
	hl = nil,          -- UserId du joueur hors ligne choisi
	boite = nil,       -- réponse « boite » : { u, nom, n, liste, ici }
	donnees = nil,     -- dernière réponse « infos »
	objet = nil, filtre = 1, onglet = 1, angle = 0,
}
local H = 42         -- hauteur des boutons (50 au doigt)
local BLANC = Color3.new(1, 1, 1)
local ROUGE_ADMIN = Color3.fromRGB(255, 90, 100)
local forceSouris = false -- en match : c'est nous qui avons libéré la souris (attribut UIOuverte)
local boutonsMode = {}    -- { { b, modes = { un, tous, hl } } } : boutons permis seulement pour certaines cibles
local warnVus = {}

local rafraichir, majTout, fermer, ouvrir, choisirCible, majBoite, choisirObjet, majObjet -- (définies plus bas)

---------------------------------------------------------------------------
-- OUTILS D'INTERFACE (DA d'Arène : Style)
---------------------------------------------------------------------------
local function sur(f, nom)
	local ok, err = pcall(f)
	if not ok and not warnVus[nom] then
		warnVus[nom] = true
		warn("[ADMIN] " .. nom .. " : " .. tostring(err))
	end
end

-- texte blanc à contour sombre
local function lbl(parent, props)
	local t = S.texte(parent, props)
	S.contourTexte(t, 1.5, S.ENCRE, 0)
	return t
end

-- petite explication grise (passe à la ligne)
local function note(parent, texte, ordre)
	return S.texte(parent, { Name = "Note", LayoutOrder = ordre or 9, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y,
		Text = texte or "", TextSize = 15, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = S.THEME.gris })
end

-- bouton 3D ; f(bouton) au clic (pas si grisé ni pendant une demande au serveur) ; modes = cibles permises
local function bouton(parent, texte, couleur, f, props, modes)
	local p = { Size = UDim2.fromOffset(0, H), AutomaticSize = Enum.AutomaticSize.X, TextSize = H >= 50 and 19 or 17 }
	for k, v in pairs(props or {}) do p[k] = v end
	local b = S.boutonAction(parent, texte, couleur, p)
	if p.AutomaticSize == Enum.AutomaticSize.X then S.marge(b, 0, 14, 0, 14) end
	if f then
		b.Activated:Connect(function()
			if S.estDesactive(b) or etat.occupe then return end
			f(b)
		end)
	end
	if modes then table.insert(boutonsMode, { b = b, modes = modes }) end
	return b
end

-- champ de saisie
local function champ(parent, indice, largeur, props)
	local tb = Instance.new("TextBox")
	tb.Name = "Champ"
	tb.Size = UDim2.fromOffset(largeur or 140, H)
	tb.BackgroundColor3 = S.THEME.pilule
	tb.BackgroundTransparency = 0.05
	tb.BorderSizePixel = 0
	tb.Font = S.POLICE
	tb.TextSize = 18
	tb.TextColor3 = BLANC
	tb.PlaceholderText = indice or ""
	tb.PlaceholderColor3 = S.THEME.gris
	tb.Text = ""
	tb.ClearTextOnFocus = false
	tb.TextXAlignment = Enum.TextXAlignment.Left
	S.arrondi(tb, 10)
	S.contour(tb, 1.5, BLANC, 0.75)
	S.marge(tb, 0, 10, 0, 10)
	for k, v in pairs(props or {}) do tb[k] = v end
	tb.Parent = parent
	return tb
end

-- nombre entier tapé (« 2,500 », « -500 ») ou nil
local function lireEntier(tb)
	local s = (string.gsub(tb.Text or "", "[%s,]", ""))
	if #s > 12 or not string.match(s, "^%-?%d+$") then return nil end
	return tonumber(s)
end

-- carte d'une rubrique : titre (à gauche) et valeur actuelle (à droite), puis une rangée de commandes qui passe à la
-- ligne. Renvoie la carte, la rangée, le texte de la valeur.
local function rubrique(parent, titre, ordre, couleurTitre)
	local c = S.panneauSombre(parent, { Name = "Rubrique", LayoutOrder = ordre, Size = UDim2.new(1, -10, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y, BackgroundColor3 = S.THEME.carte, BackgroundTransparency = 0.2 })
	S.marge(c, 10, 14, 12, 14)
	S.liste(c, 8)
	local tete = S.cadre(c, { Name = "Tete", LayoutOrder = 1, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 26) })
	lbl(tete, { Name = "Titre", Size = UDim2.new(0.55, 0, 1, 0), Text = titre, TextSize = 21, TextColor3 = couleurTitre or BLANC,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local valeur = lbl(tete, { Name = "Valeur", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.new(0.45, 0, 1, 0),
		Text = "", TextSize = 18, TextColor3 = S.THEME.accent, TextXAlignment = Enum.TextXAlignment.Right, TextTruncate = Enum.TextTruncate.AtEnd })
	local rangee = S.cadre(c, { Name = "Rangee", LayoutOrder = 2, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 0),
		AutomaticSize = Enum.AutomaticSize.Y })
	local l = S.liste(rangee, 8, true)
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	pcall(function() l.Wraps = true end) -- les boutons passent à la ligne sur un petit écran
	return c, rangee, valeur
end

-- page qui défile, avec des rubriques les unes sous les autres
local function defil(page)
	local sc = S.defilante(page, { Size = UDim2.fromScale(1, 1) })
	S.liste(sc, 10)
	S.marge(sc, 2, 10, 10, 2)
	return sc
end

local function couleurHex(h)
	local ok, c = pcall(Color3.fromHex, tostring(h or ""))
	return ok and c or S.THEME.bleu
end
local function cartesAdmin()
	local ok, l = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("CartesAdmin") or "[]") end)
	return (ok and type(l) == "table") and l or {}
end
local function dateUTC(t)
	return tonumber(t) and os.date("!%Y-%m-%d %H:%M UTC", tonumber(t)) or "?"
end
-- le grand objectif du passe (WYRMFIRE) : seulement au palier 50 premium
local function passeSeulement(id)
	local obj = C.PASSE and C.PASSE.OBJECTIF
	return (obj ~= nil and obj.id == id) or id == "Wyrmfire"
end
local function contient(r, id)
	if type(r) ~= "table" then return false end
	if r.t == "objet" then return r.id == id end
	if r.t == "lot" then
		for _, x in ipairs(r.liste or {}) do
			if contient(x, id) then return true end
		end
	end
	return false
end
-- d'où vient un objet (affiché dans ITEMS)
local function sourceTexte(o)
	if o.source == "depart" then return "Starting skin (everyone has it)." end
	if o.source == "passe" then
		for n, r in ipairs(C.PASSE.GRATUIT) do
			if contient(r, o.id) then return "Battle Pass tier " .. n .. " (free)." end
		end
		for n, r in ipairs(C.PASSE.PREMIUM) do
			if contient(r, o.id) then return "Battle Pass tier " .. n .. " (premium)." end
		end
		return "Battle Pass."
	end
	if o.source == "caisse" or o.source == "noel" then
		local noms = {}
		for _, c in ipairs(C.CAISSES) do
			if not c.x2 then
				for _, x in ipairs(c.objets) do
					if x == o.id then table.insert(noms, c.nom) end
				end
			end
		end
		return "In: " .. (#noms > 0 and table.concat(noms, ", ") or "?") .. "."
	end
	if o.source == "offre" then return "Starter Pack (Robux offer)." end
	return ""
end

---------------------------------------------------------------------------
-- SERVEUR
---------------------------------------------------------------------------
-- ligne d'état en bas du panneau (ok = true : vert ; false : rouge + son de refus ; nil : gris)
local function statut(texte, ok)
	if not U.statut then return end
	U.statut.Text = texte or ""
	U.statut.TextColor3 = (ok == true and S.THEME.vertHaut) or (ok == false and Color3.fromRGB(255, 150, 155)) or S.THEME.gris
	if ok == false then S.son("Refus") elseif ok == true then S.son("Reclamer", 1.3, 0.25) end
end

local function appeler(action, ...)
	if not rf then return false, "Admin panel not connected yet, try again in a moment" end
	local args = table.pack(...)
	local ok, a, b = pcall(function() return rf:InvokeServer(action, table.unpack(args, 1, args.n)) end)
	if not ok then return false, "Connection problem" end
	return a, b
end

-- une demande au serveur à la fois ; le résultat s'écrit dans la ligne d'état, puis tout se rafraîchit
local function agir(action, ...)
	if etat.occupe then return false end
	etat.occupe = true
	statut("Working...", nil)
	local ok, res = appeler(action, ...)
	etat.occupe = false
	if type(res) == "string" then statut(res, ok == true) else statut(ok and "Done" or "Error", ok == true) end
	task.spawn(rafraichir)
	return ok == true, res
end

---------------------------------------------------------------------------
-- CIBLE
---------------------------------------------------------------------------
local function modeCible()
	if etat.cible == "tous" then return "tous" end
	if etat.cible == "hl" then return "hl" end
	return "un"
end
-- ce que le serveur attend : "moi" | "tous" | UserId | "hl<UserId>"
local function cibleServeur()
	if etat.cible == "hl" then return "hl" .. tostring(etat.hl) end
	return etat.cible
end
local function infoJoueur(uid)
	local d = etat.donnees
	for _, j in ipairs(d and d.joueurs or {}) do
		if j.u == uid then return j end
	end
	return nil
end
local function nbJoueurs()
	local d = etat.donnees
	return (d and d.joueurs) and #d.joueurs or #Players:GetPlayers()
end
local function texteCible()
	local m = modeCible()
	if etat.cible == "moi" then return "YOU (" .. joueur.DisplayName .. ")" end
	if m == "tous" then return "EVERYONE (" .. nbJoueurs() .. " players)" end
	if m == "hl" then return "OFFLINE  " .. tostring(etat.boite and etat.boite.nom or "?") .. "  #" .. tostring(etat.hl) end
	local j = infoJoueur(etat.cible)
	return j and (j.dn .. "  @" .. j.n) or ("#" .. tostring(etat.cible))
end
-- détail de la cible (un joueur de ce serveur) dans la dernière réponse, s'il correspond à la cible actuelle
local function cibleDetail()
	local d = etat.donnees
	local cd = d and d.cible
	if not cd then return nil end
	if etat.cible == "moi" then return (cd.u == joueur.UserId) and cd or nil end
	if type(etat.cible) == "number" then return (cd.u == etat.cible) and cd or nil end
	return nil
end

---------------------------------------------------------------------------
-- CONFIRMATION (dans le ScreenGui du panneau : celle de Panneaux serait cachée dessous)
---------------------------------------------------------------------------
local function confirmer(titre, texte, libelleOui, surOui)
	if U.confirmation and U.confirmation.Parent then U.confirmation:Destroy() end
	local tactile = S.tactile()
	local fond = Instance.new("TextButton")
	fond.Name = "ConfirmationAdmin"
	fond.Text = ""
	fond.AutoButtonColor = false
	fond.BorderSizePixel = 0
	fond.BackgroundColor3 = Color3.fromRGB(8, 10, 20)
	fond.BackgroundTransparency = 0.35
	fond.Size = UDim2.fromScale(1, 1)
	fond.ZIndex = 50
	fond.Parent = guiPanneau
	local boite = S.panneauSombre(fond, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(tactile and 620 or 580, tactile and 300 or 280), BackgroundTransparency = 0.02, ZIndex = 51, Active = true })
	S.contour(boite, 3, S.THEME.dore, 0)
	local ech = Instance.new("UIScale")
	ech.Scale = 0.92
	ech.Parent = boite
	S.tween(ech, 0.18, { Scale = 1 }, Enum.EasingStyle.Back)
	S.titre(boite, titre or "", { Position = UDim2.fromOffset(22, 16), Size = UDim2.new(1, -44, 0, 38), TextSize = 28, ZIndex = 52 })
	S.texte(boite, { Position = UDim2.fromOffset(22, 62), Size = UDim2.new(1, -44, 1, -152), Text = texte or "", TextSize = 19,
		TextWrapped = true, TextColor3 = S.THEME.gris, ZIndex = 52 })
	local hB = tactile and 56 or 50
	local non = S.boutonGris(boite, "CANCEL", { Position = UDim2.new(0, 22, 1, -(hB + 18)), Size = UDim2.new(0.5, -28, 0, hB), TextSize = 20, ZIndex = 52 })
	local oui = S.boutonVert(boite, libelleOui or "YES", { Position = UDim2.new(0.5, 6, 1, -(hB + 18)), Size = UDim2.new(0.5, -28, 0, hB), TextSize = 20, ZIndex = 52 })
	local fini = false
	local function fermerC()
		if fini then return end
		fini = true
		fond:Destroy()
	end
	fond.Activated:Connect(fermerC)
	non.Activated:Connect(fermerC)
	oui.Activated:Connect(function()
		if fini then return end
		fermerC()
		if surOui then surOui() end
	end)
	U.confirmation = fond
end

-- donne quelque chose à la cible actuelle (EVERYONE : on demande d'abord)
local function envoyer(quoi, a, b)
	local cible = cibleServeur()
	local function go()
		local ok = agir("donner", quoi, cible, a, b)
		if ok and cible ~= "tous" and type(cible) == "string" and string.sub(cible, 1, 2) == "hl" then
			task.delay(1.2, majBoite) -- le nombre de cadeaux qui attendent
		end
	end
	if cible == "tous" then
		confirmer("EVERYONE?", "Do this for all " .. nbJoueurs() .. " players on this server?", "YES, EVERYONE", go)
	else
		go()
	end
end

---------------------------------------------------------------------------
-- SOURIS EN MATCH : ArenaJeu bloque la souris au centre sauf si l'attribut UIOuverte est vrai
---------------------------------------------------------------------------
local function voileArenaMenu()
	local pg = joueur:FindFirstChildOfClass("PlayerGui")
	local g = pg and pg:FindFirstChild("ArenaMenu")
	local v = g and g:FindFirstChild("VoileModal")
	return v ~= nil and v.Visible == true
end
local function majSouris()
	if etat.ouvert and not ctx.dansLobby() then
		forceSouris = true
		if joueur:GetAttribute("UIOuverte") ~= true then joueur:SetAttribute("UIOuverte", true) end
	elseif forceSouris then
		forceSouris = false
		if not ctx.dansLobby() then joueur:SetAttribute("UIOuverte", voileArenaMenu()) end
	end
end

---------------------------------------------------------------------------
-- MISES À JOUR DE L'ÉCRAN
---------------------------------------------------------------------------
local function ligneJoueur(u)
	local tactile = S.tactile()
	local b = Instance.new("TextButton")
	b.Name = "Joueur_" .. tostring(u)
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.carte
	b.Size = UDim2.new(1, -4, 0, tactile and 62 or 56)
	S.arrondi(b, 12)
	local bord = S.contour(b, 2, BLANC, 0.88)
	local av = S.image(b, { Name = "Avatar", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 6, 0.5, 0), Size = UDim2.fromOffset(44, 44),
		BackgroundTransparency = 0, BackgroundColor3 = S.THEME.carte2, Image = "rbxthumb://type=AvatarHeadShot&id=" .. tostring(u) .. "&w=48&h=48" })
	S.arrondi(av, 22)
	local nom = lbl(b, { Name = "Nom", Position = UDim2.new(0, 58, 0.5, -21), Size = UDim2.new(1, -64, 0, 22), Text = "", TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local sous = S.texte(b, { Name = "Sous", Position = UDim2.new(0, 58, 0.5, 2), Size = UDim2.new(1, -64, 0, 18), Text = "", TextSize = 13,
		TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.survol(b, 1.02)
	b.Activated:Connect(function()
		S.son("clic")
		choisirCible(u)
	end)
	b.Parent = U.listeJoueurs
	return { cadre = b, bord = bord, nom = nom, sous = sous }
end

local function majCibles()
	local d = etat.donnees
	local vus = {}
	for i, j in ipairs(d and d.joueurs or {}) do
		vus[j.u] = true
		local l = U.lignes[j.u] or ligneJoueur(j.u)
		U.lignes[j.u] = l
		local moi = j.u == joueur.UserId
		l.cadre.LayoutOrder = moi and 0 or i
		l.nom.Text = tostring(j.dn) .. (moi and "  (YOU)" or "") .. (j.admin and "  [ADMIN]" or "")
		l.sous.Text = "@" .. tostring(j.n) .. "  -  " .. (j.p and (C.formater(j.p) .. " coins  -  T" .. tostring(j.niv)) or "loading...")
			.. (j.arene and "  -  IN MATCH" or "") .. ((j.p and not j.ok) and "  -  NOT SAVED" or "")
		local choisi = (etat.cible == j.u) or (etat.cible == "moi" and moi)
		l.bord.Color = choisi and S.THEME.bleu or BLANC
		l.bord.Thickness = choisi and 3 or 2
		l.bord.Transparency = choisi and 0 or 0.88
	end
	for u, l in pairs(U.lignes) do
		if not vus[u] then
			l.cadre:Destroy()
			U.lignes[u] = nil
		end
	end
	-- le joueur choisi a quitté le serveur
	if type(etat.cible) == "number" and d and not vus[etat.cible] then
		etat.cible = "moi"
		statut("The player left the server: target = you", false)
	end
	U.bMoi.BackgroundColor3 = (etat.cible == "moi") and S.THEME.bleu or S.THEME.grisBouton
	U.bTous.BackgroundColor3 = (etat.cible == "tous") and S.THEME.violet or S.THEME.grisBouton
	U.cibleTitre.Text = texteCible()
end

local function majJoueur()
	if not U.vPieces then return end
	local cd = cibleDetail()
	local m = modeCible()
	U.vPieces.Text = (cd and cd.p) and (C.formater(cd.p) .. " COINS") or ""
	U.vXp.Text = (cd and cd.niv) and ("TIER " .. cd.niv .. "  -  " .. C.formater(cd.xp or 0) .. " / " .. C.formater(cd.xpMax or 0) .. " XP") or ""
	U.vPalier.Text = (cd and cd.niv) and ("TIER " .. cd.niv .. " / " .. C.PASSE.PALIERS_MAX) or ""
	U.vPremium.Text = cd and (cd.prem and "ON" or "OFF") or ""
	U.vJour.Text = (cd and cd.jour) and ("LAST DAY GIVEN: " .. cd.jour .. " / " .. #C.CONNEXION) or ""
	U.vRp.Text = (cd and cd.rp) and (C.formater(cd.rp) .. " RP  -  " .. C.rangDe(cd.rp).texte) or ""
	local aide
	if m == "tous" then
		aide = "EVERYONE: coins, XP, premium, crates and items. Each player gets a message."
	elseif m == "hl" then
		aide = "OFFLINE PLAYER: coins, XP, tier, premium, crates, items and RP wait in their mailbox and are given at their next join."
	elseif etat.cible == "moi" then
		aide = "You are the target. Everything is saved like normal progress."
	else
		aide = "The player gets a message for each gift (coins, XP, crates, items, premium)."
	end
	if cd and not cd.ok then aide ..= "  WARNING: their data did not load, nothing can be changed for them." end
	U.aide.Text = aide
	U.rBoite.Visible = m == "hl"
	if m == "hl" then
		local b = etat.boite
		U.vBoite.Text = b and (tostring(b.n) .. " WAITING") or ""
		local liste = (b and type(b.liste) == "table") and b.liste or {}
		U.nBoite.Text = b and ((#liste > 0 and table.concat(liste, "\n") or "No gift waiting.")
			.. (b.ici and ("\n(" .. tostring(b.nom) .. " is on this server right now: gifts are given right away.)") or "")) or ""
		S.desactiver(U.bVider, not (b and tonumber(b.n) and b.n > 0))
	end
end

local function majCaisses()
	if not U.vCaisses then return end
	local cd = cibleDetail()
	for id, v in pairs(U.vCaisses) do
		local n = (cd and type(cd.cai) == "table" and tonumber(cd.cai[id])) or 0
		v.Text = cd and ("TARGET HAS " .. n) or ""
	end
end

majObjet = function()
	if not U.nomObjet then return end
	local id = etat.objet
	local o = id and C.OBJET[id]
	local cd = cibleDetail()
	local inv = {}
	for _, x in ipairs(cd and cd.inv or {}) do inv[x] = true end
	-- ligne choisie + marques « OWNED » de la cible
	for oid, l in pairs(U.lignesObjets) do
		local choisi = oid == id
		l.bord.Transparency = choisi and 0 or 0.9
		l.bord.Thickness = choisi and 3 or 2
		l.possede.Visible = inv[oid] == true
	end
	if not o then
		U.nomObjet.Text = "PICK AN ITEM"
		U.infoObjet.Text = "Pick a Sheriff skin, a knife or the bundle in the list."
		S.desactiver(U.bDonnerObjet, true)
		S.desactiver(U.bRetirerObjet, true)
		return
	end
	U.nomObjet.Text = string.upper(o.nom)
	if U.pastillesDe ~= id then
		-- pastilles refaites seulement quand l'objet change (celle de LIMITED anime un dégradé)
		U.pastillesDe = id
		for _, ch in ipairs(U.rareteObjet:GetChildren()) do
			if ch:IsA("GuiObject") then ch:Destroy() end
		end
		S.pastilleRarete(U.rareteObjet, o.rarete, { LayoutOrder = 1 })
		local genre = S.pastilleRarete(U.rareteObjet, "STANDARD", { LayoutOrder = 2 })
		local tg = genre:FindFirstChildOfClass("TextLabel")
		if tg then tg.Text = (o.type == "couteau") and "KNIFE" or (o.bundle and "SHERIFF + KNIFE" or "SHERIFF") end
	end
	local lignes = { sourceTexte(o) }
	local installe = Et.installe(id)
	if not installe then table.insert(lignes, "NOT INSTALLED in this game: it can't be given.") end
	local inf = etat.donnees and etat.donnees.infos
	if o.limite then
		table.insert(lignes, "ADMIN COPY: it does NOT count in the " .. tostring(inf and inf.hlMax or C.NOEL.LIMITE)
			.. " numbered copies (no number, the counter doesn't move). Asks you to confirm.")
	elseif passeSeulement(id) then
		table.insert(lignes, "Only from Battle Pass tier 50 (premium). Giving it asks you to confirm.")
	end
	local m = modeCible()
	if cd then table.insert(lignes, inv[id] and "The target OWNS it." or "The target doesn't have it.") end
	U.infoObjet.Text = table.concat(lignes, "\n")
	local donnable = installe and not (cd and inv[id])
	S.desactiver(U.bDonnerObjet, not donnable)
	local retirable = m == "un" and cd ~= nil and inv[id] == true and o.source ~= "depart" and id ~= C.COUTEAU_CLASSIC
	S.desactiver(U.bRetirerObjet, not retirable)
end

local function majHistorique(liste)
	liste = type(liste) == "table" and liste or {}
	local cle = liste[1] and (#liste .. "|" .. tostring(liste[1].t) .. "|" .. tostring(liste[1].quoi)) or "vide"
	if cle == U.cleHisto then return end
	U.cleHisto = cle
	for _, ch in ipairs(U.histo:GetChildren()) do
		if ch:IsA("GuiObject") then ch:Destroy() end
	end
	U.vHisto.Text = (#liste == 0) and "NOTHING YET" or (#liste .. " LAST ACTIONS")
	for i, e in ipairs(liste) do
		S.texte(U.histo, { LayoutOrder = i, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, TextWrapped = true,
			TextXAlignment = Enum.TextXAlignment.Left, TextSize = 15, TextColor3 = (i == 1) and BLANC or S.THEME.gris,
			Text = os.date("%H:%M", tonumber(e.t) or 0) .. "   " .. tostring(e.qui) .. "   " .. tostring(e.quoi) .. "   ->   " .. tostring(e.cible) })
	end
end

local function majInfos()
	local d = etat.donnees
	if not U.vHolly or not d or type(d.infos) ~= "table" then return end
	local inf = d.infos
	U.vHolly.Text = (inf.hl == 0) and "SOLD OUT" or (C.formater(inf.hl) .. " / " .. C.formater(inf.hlMax))
	U.vNoel.Text = inf.noel and "ON" or "OFF"
	U.vNoel.TextColor3 = inf.noel and S.THEME.vertHaut or S.THEME.gris
	U.nNoel.Text = inf.noel and ("Christmas Crate on sale until " .. dateUTC(inf.finNoel) .. ". Day 10 of the daily rewards = the Christmas gift.")
		or "The event is over: the Christmas Crate is no longer sold."
	U.vTesteur.Text = inf.testeur and "ON" or "OFF"
	U.vTesteur.TextColor3 = inf.testeur and S.THEME.orange or S.THEME.vertHaut
	U.nTesteur.Text = inf.testeur and "Every player can equip every skin and pick the map (nothing is saved as owned). Set MODE_TESTEUR to false for the real release."
		or "Normal game: players only equip what they own."
	local t = tonumber(inf.classe)
	U.vClasse.Text = (not t) and "?" or ((workspace:GetServerTimeNow() >= t) and "OPEN" or ("OPENS " .. dateUTC(t)))
	U.vServeur.Text = tostring(#(d.joueurs or {})) .. " PLAYER(S)"
	U.nServeur.Text = (inf.studio and "STUDIO: test save profiles (your real save is not touched). " or "")
		.. (inf.boite and "Offline gifts: ready." or "Offline gifts: DataStore not available.")
	majHistorique(d.historique)
end

local NOMS_ETATS = { Attente = "WAITING FOR PLAYERS", Vote = "MAP VOTE", Match = "MATCH", Fin = "END OF MATCH" }
local function majDieu()
	if not U.vDieu then return end
	local on = joueur:GetAttribute("Invincible") == true
	U.vDieu.Text = on and "ON" or "OFF"
	U.vDieu.TextColor3 = on and S.THEME.dore or S.THEME.gris
	U.bDieuOn.Visible = not on
	U.bDieuOff.Visible = on
end

local function dansArene()
	return joueur:GetAttribute("EnArene") == true
end

local function majManche()
	majDieu()
	if not U.vManche then return end
	local e = ReplicatedStorage:GetAttribute("Etat") or "Attente"
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local carte = tostring(ReplicatedStorage:GetAttribute("Carte") or "")
	local t = NOMS_ETATS[e] or tostring(e)
	if e == "Match" and carte ~= "" then t ..= "  -  " .. carte end
	if fin > 0 and (e == "Match" or e == "Vote" or e == "Fin") then
		t ..= "  -  " .. S.compteARebours(math.max(0, fin - workspace:GetServerTimeNow()))
	end
	U.vManche.Text = t
	local prets = tonumber(ReplicatedStorage:GetAttribute("NbPrets")) or 0
	local aide = ""
	if e == "Attente" then
		aide = "START NOW: if nobody is ready, you join and the match starts without a vote."
	elseif e == "Vote" then
		aide = "START NOW: ends the vote right away."
	end
	U.nManche.Text = "Players ready: " .. prets .. ".  " .. aide
	S.desactiver(U.bLancer, not (e == "Attente" or e == "Vote"))
	S.desactiver(U.bFinir, e ~= "Match")
	-- bots : l'état se voit d'un coup d'œil
	local pause = ReplicatedStorage:GetAttribute("BotsEnPause") == true
	U.vBots.Text = pause and "PAUSED" or "ACTIVE"
	U.vBots.TextColor3 = pause and S.THEME.rouge or S.THEME.vertHaut
	U.bPause.Visible = not pause
	U.bReprendre.Visible = pause
	S.desactiver(U.bPause, e ~= "Match")
	-- map suivante
	local m = etat.donnees and etat.donnees.manche
	local function nomCarte(id)
		if not id then return nil end
		for _, c in ipairs(cartesAdmin()) do
			if type(c) == "table" and c.id == id then return string.upper(tostring(c.nom or id)) end
		end
		return tostring(id)
	end
	local nomC, nomP = nomCarte(m and m.choix), nomCarte(m and m.prochaine)
	U.vCarte.Text = (nomC and ("STARTING: " .. nomC)) or (nomP and ("NEXT: " .. nomP)) or "VOTE"
	U.nonBranche.Text = (m and not m.branche) and "Match tools are not connected yet (the pilot writes the serveur hooks in ArenaServer). Bot pause works." or ""
	U.nonBranche.Visible = U.nonBranche.Text ~= ""
	-- (2026-12-12, LOBBY v4) outils de test (ex-touches F3 à F8)
	if U.vTest then
		local debugOn = joueur:GetAttribute("DebugBalles") == true
		local ralentiOn = (tonumber(ReplicatedStorage:GetAttribute("TempsBalles")) or 1) < 1
		U.vTest.Text = (debugOn and "DEBUG ON" or "DEBUG OFF") .. "  -  " .. (ralentiOn and "SLOW ON" or "SLOW OFF")
		U.bDebug.Text = debugOn and "BULLET DEBUG: ON" or "BULLET DEBUG: OFF"
		U.bRalenti.Text = ralentiOn and "SLOW BULLETS: ON" or "SLOW BULLETS: OFF"
		S.desactiver(U.bMannequin, e ~= "Match" or not dansArene())
		S.desactiver(U.bMannequinP, e ~= "Match" or not dansArene())
	end
end

local function majDispo()
	local m = modeCible()
	for _, e in ipairs(boutonsMode) do S.desactiver(e.b, not e.modes[m]) end
	local lobby = ctx.dansLobby()
	for _, b in ipairs(U.boutonsOuvrir or {}) do S.desactiver(b, not lobby) end
end

majTout = function()
	if not etat.construit then return end
	sur(majCibles, "cibles")
	sur(majJoueur, "joueur")
	sur(majCaisses, "caisses")
	sur(majObjet, "objet")
	sur(majInfos, "infos")
	sur(majManche, "manche")
	sur(majDispo, "dispo")
end

---------------------------------------------------------------------------
-- ACTIONS DE L'ÉCRAN
---------------------------------------------------------------------------
choisirCible = function(c)
	if c == joueur.UserId then c = "moi" end
	etat.cible = c
	if c ~= "hl" then etat.hl, etat.boite = nil, nil end
	majTout()
	task.spawn(rafraichir)
end

-- joueur hors ligne : son UserId tapé à gauche
local function choisirHorsLigne()
	local s = (string.gsub(U.tbHl.Text or "", "%s", ""))
	if #s > 16 or not string.match(s, "^%d+$") then
		statut("Type a Roblox User ID (numbers only)", false)
		return
	end
	local uid = tonumber(s)
	local studio = etat.donnees and etat.donnees.infos and etat.donnees.infos.studio
	if uid == joueur.UserId and not studio then
		choisirCible("moi")
		return
	end
	local ok, r = agir("boite", uid)
	if not ok or type(r) ~= "table" then return end
	etat.hl, etat.boite = uid, r
	etat.cible = "hl"
	statut(r.ici and (tostring(r.nom) .. " is on this server: gifts are given right away")
		or (tostring(r.nom) .. " (offline): " .. tostring(r.n) .. " gift(s) waiting"), true)
	majTout()
end

majBoite = function()
	if etat.cible ~= "hl" or not etat.hl then return end
	local uid = etat.hl
	local ok, r = appeler("boite", uid)
	if ok and type(r) == "table" and etat.hl == uid then
		etat.boite = r
		majTout()
	end
end

-- OPEN FREE : le serveur tire pour de vrai, puis l'ouverture complète se joue (même animation qu'une vraie)
local function ouvrirGratuit(id, n)
	if not ctx.dansLobby() then
		statut("Go back to the lobby to open crates", false)
		return
	end
	local Ou = ctx.modules and ctx.modules.Ouverture
	if not (Ou and Ou.jouer) then
		statut("The crate opening is not loaded", false)
		return
	end
	local ok, res = agir("ouvrir", id, n)
	if not ok or type(res) ~= "table" or #res == 0 then return end
	statut("Opened " .. #res .. " crate(s) for free", true)
	fermer() -- l'ouverture se joue dans les menus du lobby, sous ce panneau
	local okLot = false
	if #res > 1 and type(Ou.jouerLot) == "function" then
		okLot = pcall(Ou.jouerLot, res, { mode = "gratuite" })
	end
	if not okLot then
		for _, r in ipairs(res) do Ou.jouer(r, { mode = "gratuite" }) end -- elles passent l'une après l'autre
	end
end

local function filtrerObjets()
	if not U.lignesObjets then return end
	local q = string.lower((string.gsub(U.recherche and U.recherche.Text or "", "^%s+", "")))
	q = (string.gsub(q, "%s+$", ""))
	for _, l in pairs(U.lignesObjets) do
		local o = l.objet
		local okType = etat.filtre == 1 or (etat.filtre == 2 and o.type == "sheriff") or (etat.filtre == 3 and (o.type == "couteau" or o.bundle == true))
		local okTexte = q == "" or string.find(string.lower(o.nom), q, 1, true) ~= nil or string.find(string.lower(o.id), q, 1, true) ~= nil
		l.cadre.Visible = okType and okTexte
	end
end

choisirObjet = function(id)
	local o = C.OBJET[id]
	if not o then return end
	etat.objet = id
	etat.angle = 0
	U.apercu = S.apercuArme(U.vpObjet, o.type == "couteau" and "Knife" or "Sheriff", id, { angle = 18 })
	sur(majObjet, "objet")
end

local function donnerObjet()
	local id = etat.objet
	local o = id and C.OBJET[id]
	if not o then return end
	local nom = string.upper(o.nom)
	if o.limite then
		local inf = etat.donnees and etat.donnees.infos
		confirmer(nom, "Admin copy: it does NOT count in the " .. tostring(inf and inf.hlMax or C.NOEL.LIMITE) .. " numbered "
			.. nom .. " copies (no number). Give it to " .. texteCible() .. "?", "GIVE", function()
			envoyer("objet", id, true)
		end)
	elseif passeSeulement(id) then
		confirmer(nom, "Only from Battle Pass tier 50. Give anyway?", "GIVE ANYWAY", function() envoyer("objet", id, true) end)
	else
		envoyer("objet", id, false)
	end
end

local function retirerObjet()
	local id = etat.objet
	local o = id and C.OBJET[id]
	if not o then return end
	confirmer("REMOVE?", "Remove " .. string.upper(o.nom) .. " from " .. texteCible() .. "?", "REMOVE", function() envoyer("retirer", id) end)
end

---------------------------------------------------------------------------
-- CONSTRUCTION DU PANNEAU (une seule fois, à la 1re ouverture)
---------------------------------------------------------------------------
local TOUTES = { un = true, tous = true, hl = true }
local UN_HL = { un = true, hl = true }
local UN = { un = true }

local function pageJoueur(page)
	local sc = defil(page)
	U.aide = note(sc, "", 0)
	-- boîte aux lettres (joueur hors ligne)
	local cB, rB, vB = rubrique(sc, "OFFLINE MAILBOX", 1, S.THEME.cyan)
	U.rBoite, U.vBoite = cB, vB
	cB.Visible = false
	U.bVider = bouton(rB, "CANCEL WAITING GIFTS", S.THEME.rouge, function()
		confirmer("CANCEL GIFTS?", "Cancel every gift waiting for this offline player?", "CANCEL THEM", function()
			if agir("boiteVider", etat.hl) then task.delay(1.2, majBoite) end
		end)
	end, { LayoutOrder = 1 })
	U.nBoite = note(cB, "", 3)
	-- PIÈCES
	local c1, r1, v1 = rubrique(sc, "COINS", 2, S.THEME.piece)
	U.vPieces = v1
	for i, n in ipairs({ -1000, 100, 1000, 10000 }) do
		bouton(r1, (n > 0 and "+" or "") .. C.formater(n), n > 0 and S.THEME.vertHaut or S.THEME.rouge, function() envoyer("pieces", n) end, { LayoutOrder = i })
	end
	local tb1 = champ(r1, "amount: 2500 or -500", 220, { LayoutOrder = 10 })
	bouton(r1, "GIVE", S.THEME.bleu, function()
		local n = lireEntier(tb1)
		if not n or n == 0 then statut("Type an amount, like 2500 (or -500 to take)", false) return end
		envoyer("pieces", n)
	end, { LayoutOrder = 11 })
	note(c1, "Up to 1,000,000 at a time. A negative amount takes coins (never below 0).", 3)
	-- XP
	local _, r2, v2 = rubrique(sc, "XP (BATTLE PASS)", 3, S.THEME.cyan)
	U.vXp = v2
	for i, n in ipairs({ 500, 2500, 10000 }) do
		bouton(r2, "+" .. C.formater(n) .. " XP", S.THEME.vertHaut, function() envoyer("xp", n) end, { LayoutOrder = i })
	end
	local tb2 = champ(r2, "XP", 130, { LayoutOrder = 10 })
	bouton(r2, "GIVE", S.THEME.bleu, function()
		local n = lireEntier(tb2)
		if not n or n <= 0 then statut("Type an amount of XP, like 1500", false) return end
		envoyer("xp", n)
	end, { LayoutOrder = 11 })
	-- PALIER
	local c3, r3, v3 = rubrique(sc, "TIER", 4, S.THEME.violet)
	U.vPalier = v3
	local tb3 = champ(r3, "1 to " .. C.PASSE.PALIERS_MAX, 110, { LayoutOrder = 1 })
	bouton(r3, "SET TIER", S.THEME.bleu, function()
		local n = lireEntier(tb3)
		if not n or n < 1 or n > C.PASSE.PALIERS_MAX then statut("Tier: from 1 to " .. C.PASSE.PALIERS_MAX, false) return end
		envoyer("palier", n)
	end, { LayoutOrder = 2 }, UN_HL)
	bouton(r3, "TIER 1", S.THEME.grisBouton, function() envoyer("palier", 1) end, { LayoutOrder = 3 }, UN_HL)
	bouton(r3, "TIER " .. C.PASSE.PALIERS_MAX, S.THEME.dore, function() envoyer("palier", C.PASSE.PALIERS_MAX) end, { LayoutOrder = 4 }, UN_HL)
	note(c3, "Sets the tier and puts the XP bar at 0. The rewards of the tiers reached can then be claimed in the Battle Pass.", 3)
	-- PREMIUM
	local _, r4, v4 = rubrique(sc, "PREMIUM PASS", 5, S.THEME.dore)
	U.vPremium = v4
	bouton(r4, "PREMIUM ON", S.THEME.dore, function() envoyer("premium", true) end, { LayoutOrder = 1 })
	bouton(r4, "PREMIUM OFF", S.THEME.grisBouton, function() envoyer("premium", false) end, { LayoutOrder = 2 })
	-- RÉCOMPENSES DU PASSE
	local c5, r5 = rubrique(sc, "BATTLE PASS REWARDS", 6)
	bouton(r5, "RESET CLAIMED REWARDS", S.THEME.rouge, function()
		confirmer("RESET REWARDS?", "Every Battle Pass reward " .. texteCible() .. " already claimed can be claimed again.", "RESET", function()
			envoyer("resetPasse")
		end)
	end, { LayoutOrder = 1 }, UN)
	note(c5, "Useful to test the Battle Pass again. The tier and the items already owned stay.", 3)
	-- RÉCOMPENSES DU JOUR
	local c6, r6, v6 = rubrique(sc, "DAILY REWARDS", 7, S.THEME.rouge)
	U.vJour = v6
	bouton(r6, "NEXT DAY", S.THEME.vertHaut, function() envoyer("jourSuivant") end, { LayoutOrder = 1 }, UN)
	local tb6 = champ(r6, "day 1 to " .. #C.CONNEXION, 130, { LayoutOrder = 2 })
	bouton(r6, "GIVE THIS DAY", S.THEME.bleu, function()
		local n = lireEntier(tb6)
		if not n or n < 1 or n > #C.CONNEXION then statut("Day: from 1 to " .. #C.CONNEXION, false) return end
		envoyer("jour", n)
	end, { LayoutOrder = 3 }, UN)
	note(c6, "Gives that day's reward right now, like coming back the next day (the DAILY REWARDS screen shows it). Day 10 during Christmas = the Christmas gift.", 3)
	-- CLASSÉ
	local c7, r7, v7 = rubrique(sc, "RANKED RP", 8, S.THEME.violet)
	U.vRp = v7
	local tb7 = champ(r7, "0 to 10,000", 130, { LayoutOrder = 1 })
	bouton(r7, "SET RP", S.THEME.bleu, function()
		local n = lireEntier(tb7)
		if not n or n < 0 or n > 10000 then statut("RP: from 0 to 10,000", false) return end
		envoyer("rp", n)
	end, { LayoutOrder = 2 }, UN_HL)
	for i, r in ipairs(C.RANGS) do
		bouton(r7, r.nom, r.couleur, function() envoyer("rp", r.min) end, { LayoutOrder = 10 + i, TextSize = 15 }, UN_HL)
	end
	note(c7, "A rank button sets the RP to the start of that rank. The RANKED leaderboard follows (not from Studio).", 3)
end

local function pageCaisses(page)
	local sc = defil(page)
	note(sc, "GIVE = to the target.  OPEN FREE = you open it now, with the real odds, and the crate opening plays. A HOLLYQUILL that drops here does NOT count in the 100.", 0)
	U.vCaisses = {}
	U.boutonsOuvrir = {}
	for i, c in ipairs(C.CAISSES) do
		local carte, rangee, valeur = rubrique(sc, c.nom, i, c.couleur)
		U.vCaisses[c.id] = valeur
		local img = S.img("caisse_" .. tostring(c.base or c.id))
		if img then S.image(rangee, { Name = "Image", LayoutOrder = 0, Image = img, Size = UDim2.fromOffset(H + 10, H + 10) }) end
		bouton(rangee, "GIVE 1", S.THEME.vertHaut, function() envoyer("caisse", c.id, 1) end, { LayoutOrder = 1 })
		bouton(rangee, "GIVE 5", S.THEME.vertHaut, function() envoyer("caisse", c.id, 5) end, { LayoutOrder = 2 })
		S.cadre(rangee, { Name = "Espace", LayoutOrder = 3, Size = UDim2.fromOffset(12, H), BackgroundTransparency = 1 })
		table.insert(U.boutonsOuvrir, bouton(rangee, "OPEN FREE", S.THEME.dore, function() ouvrirGratuit(c.id, 1) end, { LayoutOrder = 4 }))
		table.insert(U.boutonsOuvrir, bouton(rangee, "OPEN 5 FREE", S.THEME.dore, function() ouvrirGratuit(c.id, 5) end, { LayoutOrder = 5 }))
		local info = (c.x2 and "2X HOLLYQUILL CHANCE.  " or "")
			.. ((c.gagnable or not c.prix) and "Only won, never sold." or (C.formater(c.prix) .. " coins in the shop."))
			.. (c.evenement == "noel" and "  Christmas event." or "")
		note(carte, info, 3)
	end
end

local function ligneObjet(parent, o, i)
	local tactile = S.tactile()
	local b = Instance.new("TextButton")
	b.Name = "Objet_" .. o.id
	b.Text = ""
	b.AutoButtonColor = false
	b.BorderSizePixel = 0
	b.BackgroundColor3 = S.THEME.carte
	b.LayoutOrder = i
	b.Size = UDim2.new(1, -6, 0, tactile and 50 or 44)
	S.arrondi(b, 10)
	local bord = S.contour(b, 2, BLANC, 0.9)
	local barre = S.cadre(b, { Name = "Rarete", Position = UDim2.fromOffset(6, 6), Size = UDim2.new(0, 7, 1, -12) })
	S.arrondi(barre, 3)
	S.peindreRarete(barre, o.rarete)
	lbl(b, { Name = "Nom", Position = UDim2.fromOffset(22, 0), Size = UDim2.new(1, -190, 1, 0), Text = string.upper(o.nom), TextSize = 17,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	local r = C.RARETE[o.rarete]
	local genre = (o.type == "couteau") and "KNIFE" or (o.bundle and "BUNDLE" or "SHERIFF")
	S.texte(b, { Name = "Genre", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -10, 1, -4), Size = UDim2.fromOffset(170, 16),
		Text = genre .. "  -  " .. (r and r.nom or tostring(o.rarete)), TextSize = 13, TextColor3 = S.couleurRarete(o.rarete),
		TextXAlignment = Enum.TextXAlignment.Right })
	local possede = S.texte(b, { Name = "Possede", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 4), Size = UDim2.fromOffset(170, 14),
		Text = "OWNED", TextSize = 12, TextColor3 = S.THEME.vertHaut, TextXAlignment = Enum.TextXAlignment.Right, Visible = false })
	S.survol(b, 1.02)
	b.Activated:Connect(function()
		S.son("clic")
		choisirObjet(o.id)
	end)
	b.Parent = parent
	return { cadre = b, bord = bord, possede = possede, objet = o }
end

local function pageObjets(page)
	local tactile = S.tactile()
	local hO = tactile and 46 or 40
	local gauche = S.cadre(page, { Name = "Liste", BackgroundTransparency = 1, Size = UDim2.new(0.56, -6, 1, 0) })
	local droite = S.panneauSombre(page, { Name = "Detail", Position = UDim2.new(0.56, 6, 0, 0), Size = UDim2.new(0.44, -6, 1, 0),
		BackgroundColor3 = S.THEME.carte, BackgroundTransparency = 0.2 })
	U.filtre = S.onglets(gauche, { "ALL", "SHERIFF", "KNIFE" }, function(i)
		etat.filtre = i
		filtrerObjets()
	end, { Size = UDim2.new(1, 0, 0, hO) })
	U.recherche = champ(gauche, "search a skin", 0, { Position = UDim2.fromOffset(0, hO + 8), Size = UDim2.new(1, -10, 0, H) })
	U.recherche:GetPropertyChangedSignal("Text"):Connect(filtrerObjets)
	local liste = S.defilante(gauche, { Name = "Objets", Position = UDim2.fromOffset(0, hO + H + 16), Size = UDim2.new(1, 0, 1, -(hO + H + 16)) })
	S.liste(liste, 5)
	S.marge(liste, 2, 8, 2, 2)
	U.lignesObjets = {}
	for i, o in ipairs(C.OBJETS) do U.lignesObjets[o.id] = ligneObjet(liste, o, i) end
	-- détail de l'objet choisi (aperçu 3D qui tourne)
	S.marge(droite, 12, 12, 12, 12)
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Apercu"
	vp.BackgroundTransparency = 1
	vp.Size = UDim2.new(1, 0, 0.38, 0)
	vp.Parent = droite
	U.vpObjet = vp
	U.nomObjet = S.titre(droite, "PICK AN ITEM", { Position = UDim2.new(0, 0, 0.38, 4), Size = UDim2.new(1, 0, 0, 32), TextSize = 26,
		TextTruncate = Enum.TextTruncate.AtEnd })
	U.rareteObjet = S.cadre(droite, { Name = "Pastilles", Position = UDim2.new(0, 0, 0.38, 42), Size = UDim2.new(1, 0, 0, 24), BackgroundTransparency = 1 })
	S.liste(U.rareteObjet, 6, true, Enum.HorizontalAlignment.Center)
	U.infoObjet = S.texte(droite, { Name = "Info", Position = UDim2.new(0, 0, 0.38, 74), Size = UDim2.new(1, 0, 0.62, -(74 + H + 10)), Text = "",
		TextSize = 15, TextWrapped = true, TextColor3 = S.THEME.gris, TextYAlignment = Enum.TextYAlignment.Top, TextXAlignment = Enum.TextXAlignment.Left })
	U.bDonnerObjet = bouton(droite, "GIVE", S.THEME.vertHaut, donnerObjet, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(0.5, -5, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	U.bRetirerObjet = bouton(droite, "REMOVE", S.THEME.rouge, retirerObjet, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1, 1),
		Size = UDim2.new(0.5, -5, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	U.filtre.choisir(1)
end

local function pageManche(page)
	local sc = defil(page)
	U.nonBranche = note(sc, "", 0)
	-- la manche
	-- (2026-12-12) invincibilité de l'admin (avant : touche F2, devenue la touche du panneau)
	local c0, r0, v0 = rubrique(sc, "GOD MODE (YOU)", 0, S.THEME.dore)
	U.vDieu = v0
	local function dieu(on)
		local re = ReplicatedStorage:FindFirstChild("ArenaRemotes") and ReplicatedStorage.ArenaRemotes:FindFirstChild("Admin")
		if not re then statut("Not connected to the server", false) return end
		re:FireServer(on)
		statut(on and "God mode ON: you take no damage" or "God mode OFF", true)
	end
	U.bDieuOn = bouton(r0, "GOD MODE ON", S.THEME.dore, function() dieu(true) end, { LayoutOrder = 1 })
	U.bDieuOff = bouton(r0, "GOD MODE OFF", S.THEME.grisBouton, function() dieu(false) end, { LayoutOrder = 2 })
	note(c0, "Invincible: you take no damage (bullets, knife, barrels). Only for you. In Studio it starts ON.", 3)
	local c1, r1, v1 = rubrique(sc, "MATCH", 1, S.THEME.vertHaut)
	U.vManche = v1
	U.bLancer = bouton(r1, "START NOW", S.THEME.vertHaut, function() agir("manche", "lancer") end, { LayoutOrder = 1 })
	U.bFinir = bouton(r1, "END MATCH", S.THEME.rouge, function()
		confirmer("END THE MATCH?", "The match ends now for everyone. Scores and rewards are given like a normal end.", "END MATCH", function()
			agir("manche", "finir")
		end)
	end, { LayoutOrder = 2 })
	U.nManche = note(c1, "", 3)
	-- bots
	local c2, r2, v2 = rubrique(sc, "BOTS", 2, S.THEME.orange)
	U.vBots = v2
	U.bPause = bouton(r2, "PAUSE BOTS", S.THEME.orange, function() agir("manche", "pause", true) end, { LayoutOrder = 1 })
	U.bReprendre = bouton(r2, "RESUME BOTS", S.THEME.vertHaut, function() agir("manche", "pause", false) end, { LayoutOrder = 2, Visible = false })
	note(c2, "Paused bots stand still and don't shoot. The pause only lasts for the current match: the bots move again at the next match.", 3)
	-- (2026-12-12, LOBBY v4) outils de test : ce que faisaient les touches F3 à F8 de l'ancien texte admin jaune
	local cT, rT, vT = rubrique(sc, "TEST TOOLS", 3, S.THEME.violet)
	U.vTest = vT
	local function test(action, regard)
		local re = ReplicatedStorage:FindFirstChild("ArenaRemotes") and ReplicatedStorage.ArenaRemotes:FindFirstChild("AdminTest")
		if not re then statut("Not connected to the server", false) return false end
		re:FireServer(action, regard)
		return true
	end
	local function mannequin(protege)
		local cam = workspace.CurrentCamera
		if not cam then return end
		if test(protege and "mannequinProtege" or "mannequin", cam.CFrame.LookVector) then
			statut(protege and "Shielded dummy placed where you aim" or "Dummy placed where you aim", true)
		end
	end
	U.bMannequin = bouton(rT, "DUMMY", S.THEME.vertHaut, function() mannequin(false) end, { LayoutOrder = 1 })
	U.bMannequinP = bouton(rT, "SHIELDED DUMMY", S.THEME.bleu, function() mannequin(true) end, { LayoutOrder = 2 })
	bouton(rT, "REMOVE DUMMIES", S.THEME.rouge, function()
		if test("retirer") then statut("Dummies removed", true) end
	end, { LayoutOrder = 3 })
	U.bDebug = bouton(rT, "BULLET DEBUG: OFF", S.THEME.grisBouton, function()
		if test("debug") then statut("Bullet debug switched", true) end
		task.delay(0.3, function() sur(majManche, "manche") end)
	end, { LayoutOrder = 4 })
	U.bRalenti = bouton(rT, "SLOW BULLETS: OFF", S.THEME.grisBouton, function()
		if test("ralenti") then statut("Slow bullets switched", true) end
		task.delay(0.3, function() sur(majManche, "manche") end)
	end, { LayoutOrder = 5 })
	note(cT, "DUMMY: a standing dummy where you aim (in a match only; SHIELDED = can't be hurt, to look at it). BULLET DEBUG: draws the bullet paths (client and server). SLOW BULLETS: bullets fly 10x slower, for everyone.", 3)
	-- map suivante
	local c3, r3, v3 = rubrique(sc, "NEXT MAP", 4, S.THEME.cyan)
	U.vCarte = v3
	for i, m in ipairs(cartesAdmin()) do
		if type(m) == "table" and type(m.id) == "string" then
			bouton(r3, tostring(m.nom or m.id), couleurHex(m.couleur), function() agir("manche", "carte", m.id) end, { LayoutOrder = i })
		end
	end
	bouton(r3, "BACK TO VOTE", S.THEME.grisBouton, function() agir("manche", "carte", "") end, { LayoutOrder = 99 })
	note(c3, "During the vote: the match starts right away on that map. Otherwise: the next match skips the vote and uses that map.", 3)
	-- message à tout le serveur
	local c4, r4 = rubrique(sc, "MESSAGE TO EVERYONE", 5, S.THEME.dore)
	U.tbMessage = champ(r4, "Type a message (150 letters max)", 470, { LayoutOrder = 1 })
	bouton(r4, "SEND", S.THEME.bleu, function()
		local t = U.tbMessage.Text or ""
		if string.match(t, "^%s*$") then statut("Write a message first", false) return end
		if agir("message", t) then U.tbMessage.Text = "" end
	end, { LayoutOrder = 2 })
	note(c4, "Shown in big to every player on this server, in the lobby and in matches (checked by the Roblox text filter).", 3)
end

local function pageInfos(page)
	local sc = defil(page)
	local c1, _, v1 = rubrique(sc, "HOLLYQUILL LEFT", 1, C.RARETE.LIMITED and C.RARETE.LIMITED.couleur or S.THEME.rouge)
	U.vHolly = v1
	note(c1, "Numbered copies left in the whole game (all servers). Admin gifts and OPEN FREE drops don't use them.", 3)
	local c2, _, v2 = rubrique(sc, "CHRISTMAS EVENT", 2, S.THEME.rouge)
	U.vNoel = v2
	U.nNoel = note(c2, "", 3)
	local c3, _, v3 = rubrique(sc, "TESTER MODE (MODE_TESTEUR)", 3, S.THEME.orange)
	U.vTesteur = v3
	U.nTesteur = note(c3, "", 3)
	local c4, _, v4 = rubrique(sc, "RANKED", 4, S.THEME.violet)
	U.vClasse = v4
	note(c4, "Admins can join Ranked before it opens (tests).", 3)
	local c5, _, v5 = rubrique(sc, "SERVER", 5)
	U.vServeur = v5
	U.nServeur = note(c5, "", 3)
	local c6, _, v6 = rubrique(sc, "HISTORY (ALL ADMINS, THIS SERVER)", 6, S.THEME.cyan)
	U.vHisto = v6
	U.histo = S.cadre(c6, { Name = "Lignes", LayoutOrder = 3, BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y })
	S.liste(U.histo, 4)
end

local function construireTete(cadre)
	S.titre(cadre, "ADMIN PANEL", { Position = UDim2.fromOffset(22, 12), Size = UDim2.fromOffset(230, 40), TextSize = 30,
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(255, 130, 135) })
	local pil = S.pill(cadre, { Name = "Cible", Position = UDim2.fromOffset(262, 14), Size = UDim2.fromOffset(0, 38) })
	S.texte(pil, { LayoutOrder = 1, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "TARGET:", TextSize = 16, TextColor3 = S.THEME.gris })
	U.cibleTitre = lbl(pil, { LayoutOrder = 2, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X, Text = "", TextSize = 19,
		TextColor3 = S.THEME.accent, TextTruncate = Enum.TextTruncate.AtEnd })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(560, 30)
	lim.Parent = U.cibleTitre
	local taille = S.tactile() and 50 or 44
	local x = S.boutonRond(cadre, "X", S.THEME.rouge, { Name = "Fermer", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0, 10),
		Size = UDim2.fromOffset(taille, taille), TextSize = 24 })
	x:SetAttribute("SansSon", true) -- fermer() joue « Fermer »
	x.Activated:Connect(function() fermer() end)
end

local function construireGauche(cadre)
	local g = S.cadre(cadre, { Name = "Cibles", Position = UDim2.fromOffset(16, 66), Size = UDim2.new(0, 272, 1, -(66 + 54)), BackgroundTransparency = 1 })
	lbl(g, { Size = UDim2.new(1, 0, 0, 22), Text = "TARGET", TextSize = 18, TextXAlignment = Enum.TextXAlignment.Left })
	U.bMoi = bouton(g, "ME", S.THEME.bleu, function() choisirCible("moi") end,
		{ Position = UDim2.fromOffset(0, 28), Size = UDim2.new(0.5, -4, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	U.bTous = bouton(g, "EVERYONE", S.THEME.grisBouton, function() choisirCible("tous") end,
		{ Position = UDim2.new(0.5, 4, 0, 28), Size = UDim2.new(0.5, -4, 0, H), AutomaticSize = Enum.AutomaticSize.None })
	local hBas = 22 + 6 + H
	U.listeJoueurs = S.defilante(g, { Name = "Joueurs", Position = UDim2.fromOffset(0, 36 + H), Size = UDim2.new(1, 0, 1, -(36 + H + hBas + 10)) })
	S.liste(U.listeJoueurs, 6)
	S.marge(U.listeJoueurs, 2, 6, 2, 2)
	U.lignes = {}
	local bas = S.cadre(g, { Name = "HorsLigne", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, hBas), BackgroundTransparency = 1 })
	S.texte(bas, { Size = UDim2.new(1, 0, 0, 22), Text = "OFFLINE PLAYER (USER ID)", TextSize = 15, TextColor3 = S.THEME.gris, TextXAlignment = Enum.TextXAlignment.Left })
	U.tbHl = champ(bas, "User ID", 0, { Position = UDim2.fromOffset(0, 28), Size = UDim2.new(1, -88, 0, H) })
	bouton(bas, "SET", S.THEME.bleu, choisirHorsLigne, { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 0, 0, 28), Size = UDim2.fromOffset(80, H),
		AutomaticSize = Enum.AutomaticSize.None })
end

local ONGLETS = { "PLAYER", "CRATES", "ITEMS", "MATCH", "INFO" }
local function construireDroite(cadre)
	local d = S.cadre(cadre, { Name = "Droite", Position = UDim2.fromOffset(304, 66), Size = UDim2.new(1, -320, 1, -(66 + 54)), BackgroundTransparency = 1 })
	local hO = S.tactile() and 46 or 40
	U.pages = {}
	for i = 1, #ONGLETS do
		U.pages[i] = S.cadre(d, { Name = "Page_" .. ONGLETS[i], Position = UDim2.fromOffset(0, hO + 10), Size = UDim2.new(1, 0, 1, -(hO + 10)),
			BackgroundTransparency = 1, Visible = i == 1 })
	end
	U.onglets = S.onglets(d, ONGLETS, function(i)
		etat.onglet = i
		for k, p in ipairs(U.pages) do p.Visible = (k == i) end
		majTout()
	end, { Size = UDim2.new(1, 0, 0, hO) })
	local pages = { pageJoueur, pageCaisses, pageObjets, pageManche, pageInfos }
	for i, f in ipairs(pages) do
		local ok, err = pcall(f, U.pages[i])
		if not ok then warn("[ADMIN] page " .. ONGLETS[i] .. " : " .. tostring(err)) end
	end
	U.onglets.choisir(1)
end

local function construirePanneau()
	local tactile = S.tactile()
	H = tactile and 50 or 42
	local cadre = S.cadre(guiPanneau, { Name = "PanneauAdmin", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = tactile and UDim2.fromScale(0.96, 0.94) or UDim2.fromScale(0.82, 0.88), BackgroundColor3 = S.THEME.panneau,
		BackgroundTransparency = 0.03, Visible = false, Active = true, ZIndex = 5 })
	local lim = Instance.new("UISizeConstraint")
	lim.MaxSize = Vector2.new(1120, 720)
	lim.Parent = cadre
	S.arrondi(cadre, S.RAYON.panneau)
	S.contour(cadre, 3, ROUGE_ADMIN, 0.15) -- liseré rouge : c'est l'outil admin, pas un menu du jeu
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = ColorSequence.new(BLANC, Color3.fromRGB(196, 198, 210))
	g.Parent = cadre
	U.ech = Instance.new("UIScale")
	U.ech.Parent = cadre
	U.cadre = cadre
	construireTete(cadre)
	construireGauche(cadre)
	construireDroite(cadre)
	U.statut = S.texte(cadre, { Name = "Statut", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 22, 1, -10), Size = UDim2.new(1, -44, 0, 34),
		Text = "Pick a target on the left, then what to give.", TextSize = 18, TextColor3 = S.THEME.gris,
		TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
	S.contourTexte(U.statut, 1.5, S.ENCRE, 0)
end

---------------------------------------------------------------------------
-- OUVRIR / FERMER / RAFRAÎCHIR
---------------------------------------------------------------------------
rafraichir = function()
	if not rf or not etat.construit or not etat.ouvert then return end
	local cible = cibleServeur()
	local ok, res = appeler("infos", cible)
	if not ok or type(res) ~= "table" then return end
	if cibleServeur() ~= cible then return end -- la cible a changé pendant la demande : la suivante suivra
	etat.donnees = res
	majTout()
end

local connRotation = nil
fermer = function()
	if not etat.ouvert then return end
	etat.ouvert = false
	etat.jeton += 1
	if U.cadre then U.cadre.Visible = false end
	if U.confirmation and U.confirmation.Parent then U.confirmation:Destroy() end
	if connRotation then
		connRotation:Disconnect()
		connRotation = nil
	end
	S.son("Fermer")
	majSouris()
end

ouvrir = function()
	if etat.ouvert or joueur:GetAttribute("Admin") ~= true then return end
	if not etat.construit then
		local ok, err = pcall(construirePanneau)
		if not ok then
			warn("[ADMIN] panneau : " .. tostring(err))
			if U.cadre then U.cadre:Destroy() end
			U.cadre = nil
			return
		end
		etat.construit = true
	end
	etat.ouvert = true
	U.cadre.Visible = true
	U.ech.Scale = 0.95
	S.tween(U.ech, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
	S.son("Ouvrir")
	majSouris()
	majTout()
	if not rf then statut("Connecting to the server...", nil) end
	etat.jeton += 1
	local mon = etat.jeton
	-- infos toutes les 2 s, chrono de la manche toutes les 0,5 s (tant que le panneau est ouvert)
	task.spawn(function()
		while etat.ouvert and etat.jeton == mon do
			rafraichir()
			for _ = 1, 4 do
				if not (etat.ouvert and etat.jeton == mon) then return end
				sur(majManche, "manche")
				task.wait(0.5)
			end
		end
	end)
	-- l'aperçu 3D de l'objet choisi tourne doucement
	connRotation = RunService.RenderStepped:Connect(function(dt)
		if etat.onglet ~= 3 or not U.apercu then return end
		etat.angle = (etat.angle + dt * 30) % 360
		U.apercu.placer(18 + etat.angle)
	end)
end

---------------------------------------------------------------------------
-- BANDEAU « ANNOUNCEMENT » (pour TOUS les joueurs : message d'un admin, déjà filtré par le serveur)
---------------------------------------------------------------------------
local function montrerAnnonce(t)
	if type(t) ~= "table" or type(t.texte) ~= "string" or not guiPanneau then return end
	if U.annonce and U.annonce.Parent then U.annonce:Destroy() end
	local y = ctx.dansLobby() and 200 or 256 -- sous les pilules du haut (lobby) / sous le classement du haut (match)
	local b = S.panneauSombre(guiPanneau, { Name = "AnnonceAdmin", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -180),
		Size = UDim2.fromOffset(760, 0), AutomaticSize = Enum.AutomaticSize.Y, BackgroundTransparency = 0.04, ZIndex = 60 })
	S.contour(b, 3, S.THEME.dore, 0)
	S.marge(b, 12, 22, 14, 22)
	S.liste(b, 6, false, Enum.HorizontalAlignment.Center)
	lbl(b, { Name = "Titre", LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 24), Text = "ANNOUNCEMENT", TextSize = 20, TextColor3 = S.THEME.dore, ZIndex = 61 })
	lbl(b, { Name = "Message", LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 0), AutomaticSize = Enum.AutomaticSize.Y, Text = t.texte, TextSize = 24,
		TextWrapped = true, ZIndex = 61 })
	U.annonce = b
	S.tween(b, 0.4, { Position = UDim2.new(0.5, 0, 0, y) }, Enum.EasingStyle.Back)
	S.son("Reclamer", 1.1, 0.4)
	task.delay(7, function()
		if not b.Parent then return end
		S.tween(b, 0.3, { Position = UDim2.new(0.5, 0, 0, -180) }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		task.delay(0.32, function()
			if b.Parent then b:Destroy() end
		end)
	end)
end

---------------------------------------------------------------------------
-- SCREENGUIS ET BOUTON ADMIN
---------------------------------------------------------------------------
local function creerGuiPanneau()
	guiPanneau = Instance.new("ScreenGui")
	guiPanneau.Name = "ArenaAdminPanneau"
	guiPanneau.ResetOnSpawn = false
	guiPanneau.IgnoreGuiInset = true
	guiPanneau.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	guiPanneau.DisplayOrder = 56 -- au-dessus des menus du lobby (6), du vote (10) et du texte admin d'ArenaJeu (50)
	-- même échelle que les menus du lobby (petit écran = un peu plus petit, jamais illisible)
	local ech = Instance.new("UIScale")
	ech.Parent = guiPanneau
	local function majEchelle()
		local cam = workspace.CurrentCamera
		if not cam then return end
		local vs = cam.ViewportSize
		ech.Scale = math.clamp(math.min(vs.Y / 900, vs.X / 1450), 0.62, 1.1)
	end
	local connCam = nil
	local function suivreCamera()
		if connCam then connCam:Disconnect() end
		local cam = workspace.CurrentCamera
		connCam = cam and cam:GetPropertyChangedSignal("ViewportSize"):Connect(majEchelle) or nil
		majEchelle()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(suivreCamera)
	suivreCamera()
	guiPanneau.Parent = joueur:WaitForChild("PlayerGui")
end

local function creerBouton()
	if guiBouton then return end
	guiBouton = Instance.new("ScreenGui")
	guiBouton.Name = "ArenaAdminBouton"
	guiBouton.ResetOnSpawn = false
	guiBouton.IgnoreGuiInset = true
	-- (2026-12-12, LOBBY v4) sous les menus du lobby (6) : un menu ouvert le recouvre au lieu d'avoir le bouton par-dessus
	-- son titre ; reste au-dessus du HUD du match (1). Le panneau admin, lui, reste tout en haut (56).
	guiBouton.DisplayOrder = 4
	guiBouton.Parent = joueur:WaitForChild("PlayerGui")
	local clavier = UserInputService.KeyboardEnabled
	local largeur = clavier and 128 or 100
	local b = S.boutonAction(guiBouton, clavier and "ADMIN  F2" or "ADMIN", S.THEME.rouge, { Name = "BoutonAdmin", Size = UDim2.fromOffset(largeur, 44), TextSize = 19 })
	b:SetAttribute("SansSon", true) -- ouvrir / fermer jouent leur son
	b.Activated:Connect(function()
		if etat.ouvert then fermer() else ouvrir() end
	end)
	U.bouton = b
	-- dans la barre du haut, juste à droite des boutons Roblox (GuiService.TopbarInset = la place libre de la barre) ;
	-- secours : en haut à gauche, sous les boutons Roblox (l'ancien texte admin d'ArenaJeu n'existe plus)
	local function placer()
		local r = GuiService.TopbarInset
		if r.Width >= 140 and r.Height >= 30 then
			local h = math.clamp(r.Height - 8, 36, 48)
			b.Size = UDim2.fromOffset(largeur, h)
			b.Position = UDim2.fromOffset(r.Min.X + 8, r.Min.Y + math.floor((r.Height - h) / 2))
		else
			b.Size = UDim2.fromOffset(largeur, 44)
			b.Position = UDim2.fromOffset(14, 58)
		end
	end
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(placer)
	placer()
	-- (2026-12-12, LOBBY v4) la vitrine d'armes (attribut local « VitrineOuverte ») montre une scène 3D plein écran : le
	-- bouton passait par-dessus son titre -> caché tant qu'elle est ouverte (F2 marche toujours)
	local function majVitrine() guiBouton.Enabled = joueur:GetAttribute("VitrineOuverte") ~= true end
	joueur:GetAttributeChangedSignal("VitrineOuverte"):Connect(majVitrine)
	majVitrine()
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	C, S, Et, P = ctx.C, ctx.S, ctx.Et, ctx.P
	creerGuiPanneau()
	-- bandeau des messages d'admin : pour tout le monde (sans bloquer le chargement des autres menus)
	task.spawn(function()
		local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
		local re = remotes:WaitForChild("AdminAnnonce", 60)
		if re then
			re.OnClientEvent:Connect(function(t)
				local ok, err = pcall(montrerAnnonce, t)
				if not ok then warn("[ADMIN] annonce : " .. tostring(err)) end
			end)
		end
	end)
	-- bouton ADMIN : seulement si le serveur nous a donné l'attribut « Admin »
	local function majAdmin()
		local admin = joueur:GetAttribute("Admin") == true
		if admin then
			creerBouton()
			if not rf then
				task.spawn(function()
					local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
					local f = remotes:WaitForChild("AdminPanneau", 60)
					if f and not rf then
						rf = f
						if etat.ouvert then
							statut("Connected", nil)
							task.spawn(rafraichir)
						end
					end
				end)
			end
		end
		if U.bouton then U.bouton.Visible = admin end
		if not admin then fermer() end
	end
	joueur:GetAttributeChangedSignal("Admin"):Connect(majAdmin)
	majAdmin()
	-- (2026-12-12) touche F2 = ouvrir / fermer le panneau (pas en tapant dans une case ; mais F2 ferme toujours)
	UserInputService.InputBegan:Connect(function(input, gpe)
		if input.KeyCode ~= Enum.KeyCode.F2 or joueur:GetAttribute("Admin") ~= true then return end
		if etat.ouvert then
			fermer()
		elseif not gpe then
			ouvrir()
		end
	end)
	joueur:GetAttributeChangedSignal("Invincible"):Connect(majDieu)
	-- en match, un autre menu qui se ferme remet UIOuverte à false : on la garde vraie tant que le panneau est ouvert
	joueur:GetAttributeChangedSignal("UIOuverte"):Connect(function()
		if forceSouris and etat.ouvert and not ctx.dansLobby() and joueur:GetAttribute("UIOuverte") ~= true then
			task.defer(majSouris)
		end
	end)
	ctx.surMode(function(enLobby)
		if not enLobby then
			-- le match commence : le panneau se ferme (il se rouvre en match avec le bouton ADMIN)
			if etat.ouvert then fermer() end
		elseif forceSouris then
			forceSouris = false
			joueur:SetAttribute("UIOuverte", P.ouvert() ~= nil)
		end
		if etat.construit then sur(majDispo, "dispo") end
	end)
end

return M
